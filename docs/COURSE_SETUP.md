# Lesson 00 • Student ZIP checklist

Give students [the setup instructions](../student/README.md) in `HEC-RAS-Course.zip`.
The ZIP contains `README.md`, `AGENTS.md`, `Course.ps1`, `requirements.txt` and
`data/`. The student runs Setup once and Run when ready to compute. Each Run
creates new folders under `work/` and `outputs/`.

## Build on the instructor computer

Use the instructor `.venv`, HEC-RAS 7.0.1 or 7.0.2 and the complete USACE examples in
`data/Example_Projects_7_0/`. The source folders are `Applications Guide/Example 1 - Critical Creek`
and `Pipes/Davis`.

```powershell
.\.venv\Scripts\python.exe -m instructor.build_student --outlet "C:\_llms_for_hecras_users\RAS_Models\BlueNobCanyon\gis\outlet.shp"
```

Use the path to the original outlet on the instructor computer. Later builds can
omit `--outlet` to reuse the checked student copy. The builder includes only the
`.shp`, `.shx`, `.dbf`, `.prj` and `.cpg` files in `data/BlueNobCanyon/gis/`.
Lesson 00 checks these files and runs only Critical Creek and Davis.

The builder verifies complete copies under `work/lesson00_build_*/`. It saves
the original file hashes there. It uses RAS Commander to remove the `p02`,
`g02` and `f02` entries from the Critical Creek copy. It checks the remaining
project lines and compares the original plan, geometry and flow file hashes.
For Davis it removes unused Mapper links and checks every input against the
[v0.1.1 Davis hashes](model_inputs_release.json). The builder does not compute plans.

| Student folder | Plan | Geometry | Flow |
| --- | --- | --- | --- |
| `data/Critical Creek` | `CRITCREK.p01` | `CRITCREK.g01` | `CRITCREK.F01` |
| `data/Davis` | `DavisStormSystem.p02` | `DavisStormSystem.g02` | `DavisStormSystem.u01` |

The first build creates `student/data/`. Later builds stop if these inputs
differ. Inspect differences before changing the input list or its SHA-256 in
`student/Course.ps1`. The builder writes `dist/HEC-RAS-Course.zip` from a fixed
file list. The student package excludes lesson scripts, previous runs, the
instructor environment and the completed Blue Nob Canyon model.

## Update only the launcher or instructions

Extract a previous verified student ZIP to a new folder under `work/`.
Keep a copy of the previous ZIP before you build. Use the path to the
extracted `data` folder. The builder checks the input list and all file
hashes against the manifest pinned in `student/Course.ps1`. This command
does not use the models in your local `student/data/` folder.

```powershell
.\.venv\Scripts\python.exe -m instructor.build_student --inputs-from ".\work\lesson00_previous\HEC-RAS-Course\data"
```

See the [version comparison](HEC_RAS_VERSION_CHECK.md) for the differences
students can expect when they follow the Davis video.

## Before release

1. Extract the ZIP to a new local folder. Use a clean Windows x64 account with
   Python 3.13, the Python launcher and HEC-RAS 7.0.1 or 7.0.2. Complete
   the first-use steps in each version you test.
2. Follow the student README. Check that Setup creates a separate environment.
   Check that `pip check` passes and Setup creates no plan results.
3. Use Run. Check `FIRST_RUN_RESULTS.txt` and `course.log`. The time limit is
   900 seconds per plan. Confirm both plan HDFs are new and in the listed work
   folders. Keep the logs and record the elapsed times.
4. Repeat with the other release. Use `-RasExe` to select the exact executable.
   Check that the HDF version matches the version in `FIRST_RUN_RESULTS.txt`.
   Open both work projects. Check the `100 yr` profile in Critical Creek.
   Check the full Davis simulation window, pipe time series, messages and
   volume accounting. Review warnings and missing data. Check both Lesson 04
   examples and the Lesson 05 baseline before recording.
5. Record the ZIP version, byte count, SHA-256 and test evidence for the release.
   Attach the tested ZIP as a named release asset. Keep earlier releases unchanged.

Historical [Beaver Creek records](COURSE_SETUP_INSTRUCTOR.md) apply to the
previous setup. They do not verify this ZIP.
