"""Check the student ZIP without installing packages or computing any model."""

import shutil
from importlib.metadata import distribution
from types import SimpleNamespace
from zipfile import ZipFile

import geopandas as gpd
import pytest
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

from instructor.build_student import NAME, ROOT_FILES, STUDENT, build_zip, file_hashes


@pytest.fixture
def course(tmp_path):
    if not (STUDENT / "data/inputs.sha256").is_file():
        pytest.skip("Build the student inputs first")
    archive = tmp_path / "course.zip"
    build_zip(STUDENT, archive)
    with ZipFile(archive) as package:
        package.extractall(tmp_path)
    return tmp_path / NAME


def runner(course):
    text = (course / "Course.ps1").read_text(encoding="utf-8")
    code = text.split("$runner = @'\n", 1)[1].split("\n'@", 1)[0]
    namespace = {"__name__": "student_test"}
    exec(compile(code, "Course.ps1", "exec"), namespace)
    return namespace


def test_input_only(course):
    assert {p.name for p in course.iterdir()} == {*ROOT_FILES, "data"}
    data = course / "data"
    assert file_hashes(data) == file_hashes(STUDENT / "data")
    assert sorted(p.name for p in data.rglob("*.p[0-9][0-9]")) == [
        "CRITCREK.p01",
        "DavisStormSystem.p02",
    ]
    assert not list(data.rglob("*.p[0-9][0-9].hdf"))
    assert not list(course.rglob("*.py"))
    for folder, stem, number, geom, flow in (
        ("Critical Creek", "CRITCREK", "01", "g01", "f01"),
        ("Davis", "DavisStormSystem", "02", "g02", "u01"),
    ):
        project = (data / folder / f"{stem}.prj").read_text().splitlines()
        plan = (data / folder / f"{stem}.p{number}").read_text().splitlines()
        assert f"Current Plan=p{number}" in project
        assert [s for s in project if s.startswith("Plan File=")] == [f"Plan File=p{number}"]
        assert f"Geom File={geom}" in plan and f"Flow File={flow}" in plan


def test_blue_nob_outlet_only(course):
    folder = course / "data/BlueNobCanyon"
    assert set(file_hashes(folder)) == {
        f"gis/outlet.{ext}" for ext in ("shp", "shx", "dbf", "prj", "cpg")
    }
    outlet = gpd.read_file(folder / "gis/outlet.shp")
    assert outlet.crs.to_epsg() == 2868
    assert outlet.geom_type.tolist() == ["Point"]
    assert outlet.is_valid.all() and not outlet.is_empty.any()


def test_student_pins_cover_dependencies():
    lines = (STUDENT / "requirements.txt").read_text().splitlines()
    pins = {
        canonicalize_name(line.split("==")[0]): line.split("==")[1]
        for line in lines
        if line and not line.startswith("#")
    }
    assert not {"streamlit", "pytest", "ruff", "plotly"} & pins.keys()
    for name, pin in pins.items():
        dist = distribution(name)
        assert dist.version == pin
        for item in dist.requires or []:
            dep = Requirement(item)
            if not dep.marker or dep.marker.evaluate():
                assert pins[canonicalize_name(dep.name)] in dep.specifier


def test_run_uses_clean_copies_and_stops_at_failure(course, monkeypatch):
    code = runner(course)
    monkeypatch.chdir(course)
    output = course / "outputs/lesson00_test"
    output.mkdir(parents=True)
    original = file_hashes(course / "data")
    calls = []

    def simulate(number, ras_object, **kwargs):
        assert ras_object.is_relative_to(course / "work/lesson00_test")
        assert kwargs["verify"] and kwargs["force_rerun"] and kwargs["max_runtime"] == 900
        calls.append(number)
        return False

    code["RasTcu"] = SimpleNamespace(status=lambda **kw: SimpleNamespace(accepted=True))
    code["init_ras_project"] = lambda project, *args, **kw: project
    code["RasCmdr"] = SimpleNamespace(compute_plan=simulate)
    code["BcoMonitor"] = SimpleNamespace()
    with pytest.raises(RuntimeError, match="Could not verify"):
        code["main"]("Run", "unused", output, "7.0.1")
    assert calls == ["01"]
    assert not (course / "work/lesson00_test/BlueNobCanyon").exists()
    assert file_hashes(course / "data") == original
    assert not (output / "FIRST_RUN_RESULTS.txt").exists()


def test_changed_inputs_stop_before_run(course, monkeypatch):
    code = runner(course)
    monkeypatch.chdir(course)
    work = course / "work/test"
    shutil.copytree(course / "data", work)
    (work / "Davis/DavisStormSystem.p02.hdf").write_bytes(b"old result")
    manifest = {
        name: value
        for name, value in file_hashes(course / "data").items()
        if name != "inputs.sha256"
    }
    with pytest.raises(ValueError, match="old|extra"):
        code["check_inputs"](work, manifest)


def test_rebuild_only_uses_checked_inputs(course, tmp_path):
    destination = tmp_path / "rebuild.zip"
    build_zip(STUDENT, destination, data=course / "data")
    assert destination.read_bytes() == (tmp_path / "course.zip").read_bytes()
    (course / "data/Davis/extra.txt").write_text("extra")
    with pytest.raises(ValueError, match="extra.txt"):
        build_zip(STUDENT, destination, data=course / "data")


@pytest.mark.parametrize("release", ["7.0.1", "7.0.2"])
def test_wrong_hdf_version_stops_run(course, release):
    import h5py
    import numpy as np

    code = runner(course)
    code["HdfResultsPlan"] = SimpleNamespace(get_compute_messages=lambda path: "Complete Process")
    result = course / "CRITCREK.p01.hdf"
    other = "7.0.1" if release == "7.0.2" else "7.0.2"
    with h5py.File(result, "w") as hdf:
        hdf.create_group("Plan Data/Plan Information").attrs["Plan Filename"] = np.bytes_(result.stem)
        hdf.attrs["File Version"] = np.bytes_(f"HEC-RAS {other} test")
    with pytest.raises(ValueError, match="HEC-RAS version"):
        code["check_result"](result, "01", release)
