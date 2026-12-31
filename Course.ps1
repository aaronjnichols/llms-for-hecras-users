[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidateSet('Setup', 'Check', 'Run')]
    [string]$Action,
    [string]$RasExe
)

$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
$runId = (Get-Date -Format 'yyyyMMdd_HHmmss') + '_' + [guid]::NewGuid().ToString('N').Substring(0,8)
$prefix = if ($Action -eq 'Run') { 'lesson00' } else { $Action.ToLowerInvariant() }
$out = Join-Path $PSScriptRoot "outputs\${prefix}_$runId"
$log = Join-Path $out 'course.log'
$summary = Join-Path $out 'FIRST_RUN_RESULTS.txt'
$oldPipConfig = $env:PIP_CONFIG_FILE

function Invoke-CoursePython {
    # Windows PowerShell transcripts can omit output from native programs.
    # Keep warnings in the log and use the Python exit code to detect failure.
    $ErrorActionPreference = 'Continue'
    $global:LASTEXITCODE = 1
    & $python -I @args 2>&1 | ForEach-Object { Write-Host $_ }
    if ($LASTEXITCODE -ne 0) { throw 'Python stopped.' }
}

function Confirm-CoursePython {
    & $python -I -c "import sys, sysconfig; sys.exit(0 if sys.prefix != sys.base_prefix and sys.implementation.name == 'cpython' and sys.version_info[:2] == (3,13) and sysconfig.get_platform() == 'win-amd64' and not sysconfig.get_config_var('Py_GIL_DISABLED') else 1)"
    if ($LASTEXITCODE -ne 0) { throw 'Use standard 64-bit CPython 3.13 in the course environment.' }
    if (-not (Select-String -LiteralPath '.venv\pyvenv.cfg' -Pattern '^include-system-site-packages\s*=\s*false\s*$' -Quiet)) {
        throw 'Use a separate course environment. Extract a fresh copy.'
    }
}

# The only Python code supplied to students checks setup and runs the two baselines.
$runner = @'
import hashlib
import importlib
import shutil
import sys
from importlib.metadata import version
from pathlib import Path
from unittest.mock import patch

import h5py
import numpy as np
from ras_commander import HdfResultsPlan, RasCmdr, init_ras_project
from ras_commander.RasBco import BcoMonitor
from ras_commander.RasTcu import RasTcu

MODELS = [('Critical Creek', 'CRITCREK', '01'), ('Davis', 'DavisStormSystem', '02')]

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def check_inputs(folder, manifest):
    roots = {path.split('/', 1)[0] for path in manifest}
    items = {p.relative_to(folder).as_posix(): digest(p)
             for name in roots for p in (folder / name).rglob('*') if p.is_file()}
    if items != manifest:
        bad = sorted(k for k in items.keys() | manifest.keys() if items.get(k) != manifest.get(k))
        raise ValueError(f'Missing, extra or changed model files: {bad}')

def check_result(path, number, release):
    messages = HdfResultsPlan.get_compute_messages(path)
    print(messages)
    if 'Complete Process' not in messages or any(
        term in messages.lower() for term in ('aborted', 'unstable', 'fatal', 'error loading', 'error determining')
    ):
        raise ValueError(f'Check the computation messages for {path}')
    # Verify exact HDF metadata and raw pipe arrays outside the steady results API.
    with h5py.File(path, 'r') as hdf:
        plan = hdf['Plan Data/Plan Information'].attrs['Plan Filename'].decode().strip()
        engine = hdf.attrs['File Version'].decode().split()
        if plan != path.stem or engine[:2] != ['HEC-RAS', release]:
            raise ValueError(f'Unexpected plan or HEC-RAS version in {path}')
        if hdf.attrs['Units System'] != b'US Customary':
            raise ValueError(f'Unexpected units in {path}')
        if number == '02':
            group = hdf['Results/Unsteady/Output/Output Blocks/DSS Hydrograph Output/Unsteady Time Series']
            stamps = group['Time Date Stamp']
            if (len(stamps) != 217 or stamps[0] != b'10JAN2000 12:00:00'
                    or stamps[-1] != b'12JAN2000 00:00:00'
                    or not np.allclose(group['Time'][:], np.arange(217) / 144)):
                raise ValueError('Incomplete Davis time series. Check the DSS output interval.')
            network = group['Pipe Networks/Davis']
            inlet = network['Nodes/Top + Side Inlet Flow']
            if inlet.shape != (217, 133) or inlet.attrs['Units'] != b'cfs' or not np.isfinite(inlet[:]).all():
                raise ValueError(f'Check {inlet.name}')
            for end in ('US', 'DS'):
                velocity = network['Pipes/Vel ' + end]
                if (velocity.shape != (217, 132) or velocity.attrs['Units'] != b'ft/s'
                        or not np.isfinite(velocity[:]).any()):
                    raise ValueError(f'Check {velocity.name}')
    if number == '01':
        table = HdfResultsPlan.get_steady_results(path)
        if (HdfResultsPlan.get_steady_profile_names(path) != ['100 yr'] or len(table) != 12
                or not np.isfinite(table[['wsel', 'velocity', 'hydraulic_depth']]).all().all()):
            raise ValueError('Check Critical Creek cross sections and profile.')
    else:
        print('Davis volume accounting')
        print(HdfResultsPlan.get_volume_accounting(path).to_string(index=False))

def compute(project, number, ras):
    # RAS Commander 0.123.0 removes .O01 after a steady run. HEC-RAS
    # needs that file for the native profile plot and output table.
    # Keep only the fresh output from this copy. Leave all pre-run cleanup intact.
    legacy = project.with_suffix('.O01')
    saved = None
    module = importlib.import_module('ras_commander.RasCmdr')
    finalize = module.finalize_plan_execution_artifacts

    def capture(plan, **kwargs):
        nonlocal saved
        if number == '01' and kwargs['output_format'] == 'hdf' and legacy.is_file():
            saved = legacy.read_bytes()
        return finalize(plan, **kwargs)

    with patch.object(module, 'finalize_plan_execution_artifacts', capture):
        success = RasCmdr.compute_plan(
            number, ras_object=ras, verify=True, force_rerun=True,
            max_runtime=900, dialog_watchdog=True
        )
    if success and number == '01':
        if saved and not legacy.exists():
            with legacy.open('xb') as stream:
                stream.write(saved)
        if not legacy.is_file() or not legacy.stat().st_size:
            raise ValueError(f'Missing native profile results in {legacy}')
        print(f'Native profile results: {legacy}')
    return success

def main(action, exe, out, release):
    if release not in ('7.0.1', '7.0.2'):
        raise ValueError('Use HEC-RAS 7.0.2 or 7.0.1.')
    for line in Path('requirements.txt').read_text().splitlines():
        if line.strip() and not line.startswith('#'):
            package, pin = line.split('==')
            if version(package) != pin:
                raise ValueError(f'Run Setup to install {line}')
    for module in ('geopandas', 'rasterio', 'matplotlib', 'openpyxl', 'psutil', 'win32api'):
        importlib.import_module(module)
    data = Path.cwd() / 'data'
    if digest(data / 'inputs.sha256') != '97736813a80103ac6f711bd9fc62042b97e06d93e8052d21d2c1320f9dbd3677':
        raise ValueError('The model input list changed. Extract a fresh copy.')
    manifest = {}
    for line in (data / 'inputs.sha256').read_text().splitlines():
        checksum, name = line.split('  ', 1)
        manifest[name] = checksum
    check_inputs(data, manifest)
    print('Checked both source models, the Blue Nob Canyon outlet and all package versions.')
    if RasTcu.status(ras_version=exe).accepted is not True:
        print(f'Open HEC-RAS {release} and complete the first-use steps for this Windows account.')
        if action.lower() == 'run':
            raise RuntimeError('Complete the HEC-RAS first-use steps before you run the models.')
    if action.lower() != 'run':
        return
    work = Path.cwd() / 'work' / out.name
    work.mkdir(parents=True)
    for name, _, _ in MODELS:
        shutil.copytree(data / name, work / name)
    baseline_folders = {name for name, _, _ in MODELS}
    check_inputs(work, {path: value for path, value in manifest.items()
                        if path.split('/', 1)[0] in baseline_folders})
    # Keep the original Write Detailed setting in both plans.
    BcoMonitor.enable_detailed_logging = staticmethod(lambda path: True)
    lines = ['PASS', f'HEC-RAS {release}', str(out / 'course.log'), str(exe)]
    try:
        for name, stem, number in MODELS:
            project = work / name / (stem + '.prj')
            result = project.with_suffix(f'.p{number}.hdf')
            print(f'Computing {project} plan {number}', flush=True)
            ras = init_ras_project(project, exe, ras_object='new', hide_intro=True,
                                   load_results_summary=False, accept_tcu=False)
            if result.exists() or not compute(project, number, ras):
                raise RuntimeError(f'Could not verify {result}')
            check_result(result, number, release)
            lines.extend(['', name, str(project), str(result), 'SHA-256 ' + digest(result)])
    finally:
        check_inputs(data, manifest)
    (out / 'FIRST_RUN_RESULTS.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], Path(sys.argv[3]), sys.argv[4])
'@

Push-Location -LiteralPath $PSScriptRoot
try {
    [void][IO.Directory]::CreateDirectory($out)
    Start-Transcript -LiteralPath $log | Out-Null
    if (-not (Test-Path -LiteralPath 'data\inputs.sha256')) {
        throw 'The model inputs are missing. Select Code > Download ZIP on the course page and extract all files.'
    }
    $versions = [ordered]@{'7.0.1' = '7.00.0001'; '7.0.2' = '7.00.0002'}
    if (-not $PSBoundParameters.ContainsKey('RasExe')) {
        foreach ($version in $versions.Keys) {
            $candidate = Join-Path ${env:ProgramFiles(x86)} "HEC\HEC-RAS\$version\Ras.exe"
            if (Test-Path -LiteralPath $candidate -PathType Leaf) {
                $RasExe = $candidate
                break
            }
        }
    }
    if (-not $RasExe -or -not (Test-Path -LiteralPath $RasExe -PathType Leaf)) {
        throw 'Cannot find HEC-RAS 7.0.2 or 7.0.1. Use -RasExe with the full path to Ras.exe.'
    }
    $engine = Get-Item -LiteralPath $RasExe
    $info = $engine.VersionInfo
    $release = $info.FileDescription -replace '^HEC-RAS ', ''
    if ($engine.Name -ne 'Ras.exe' -or -not $versions.Contains($release) -or
        $info.FileDescription -ne "HEC-RAS $release" -or
        $info.CompanyName -ne 'Hydrologic Engineering Center' -or
        $info.FileVersion -ne $versions[$release] -or $info.ProductVersion -ne $versions[$release]) {
        throw 'Use the official HEC-RAS 7.0.2 or 7.0.1 executable.'
    }
    Write-Host "HEC-RAS $release  $($engine.FullName)"
    if ($Action -eq 'Setup' -and -not (Test-Path -LiteralPath '.venv')) {
        if (-not (Get-Command py.exe -ErrorAction SilentlyContinue)) {
            throw 'Install Python 3.13 x64 with the Windows Python launcher.'
        }
        & py.exe -3.13 -I -m venv .venv
        if ($LASTEXITCODE -ne 0) { throw 'Cannot create the course environment. Check Python 3.13.' }
    }
    if (-not (Test-Path -LiteralPath $python)) { throw 'Run Setup first.' }
    Confirm-CoursePython
    $env:PIP_CONFIG_FILE = 'nul'
    if ($Action -eq 'Setup') {
        Invoke-CoursePython -m pip --isolated --require-virtualenv install --only-binary=:all: --no-deps -r requirements.txt
    }
    Invoke-CoursePython -m pip --isolated check
    Invoke-CoursePython -X utf8 -u -c $runner $Action $engine.FullName $out $release
    if ($Action -eq 'Run') {
        Write-Host "Models complete. Read $summary"
    } else {
        Write-Host "$Action complete. Use -Action Run to compute both plans."
    }
} catch {
    if ($Action -eq 'Run') {
        Set-Content -LiteralPath $summary -Value @('FAIL', $_.Exception.Message, $log) -Encoding UTF8
    }
    Write-Host "STOP. $($_.Exception.Message) Log file $log"
    exit 1
} finally {
    $env:PIP_CONFIG_FILE = $oldPipConfig
    Stop-Transcript -ErrorAction SilentlyContinue | Out-Null
    Pop-Location
}
