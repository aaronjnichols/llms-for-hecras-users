# LLMs for HEC-RAS Users

On the [course page](https://github.com/aaronjnichols/llms-for-hecras-users),
select **Code → Download ZIP** or [download the course ZIP](https://github.com/aaronjnichols/llms-for-hecras-users/archive/refs/heads/main.zip).
The ZIP includes the model inputs. You do not need Git or a GitHub account.

## Lesson 00 • Run the two course models

Use 64-bit Windows 10 or 11 and standard 64-bit Python 3.13 with the Windows
Python launcher (`py.exe`). You need internet access to install the Python libraries.

## Select your HEC-RAS version

Use **HEC-RAS 7.0.1** to match the recordings. **7.0.2** also works.
You only need one version. On the [USACE download page](https://www.hec.usace.army.mil/software/hec-ras/download.aspx),
select the Windows setup package. Look under **Archived Versions** for 7.0.1.
Open the version you intend to use. Complete its first-use steps and close it.

If both versions are in their standard folders, the launcher selects **7.0.1**.
To select 7.0.2, add this option to each Setup, Check and Run command.

```powershell
-RasExe "C:\Program Files (x86)\HEC\HEC-RAS\7.0.2\Ras.exe"
```

Check the version in the first line of the launcher output. Use the same
version for all runs that you compare.

## 1. Prepare the course folder

Select **Extract All** on the downloaded ZIP. Use a short local path outside
OneDrive. Open the extracted folder that contains `Course.ps1` and `data`.
For a GitHub download, this folder is `llms-for-hecras-users-main`. In the File Explorer
address bar, type `powershell` and press Enter.

Run this command. It creates a local Python environment and checks the model inputs.
It does not start HEC-RAS.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Course.ps1 -Action Setup
```

Wait for `Setup complete`. The execution policy option applies to this command only.
If HEC-RAS is in a different folder, add `-RasExe "D:\HEC\7.0.1\Ras.exe"` to
each command. Use the path on your computer.

## 2. Compute the plans

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Course.ps1 -Action Run
```

Each run makes new copies in `work`. Wait for `Models complete`. Open the
`FIRST_RUN_RESULTS.txt` file at the path in the window. Check for `PASS`.
Keep this file and both work folders for Lessons 04 and 05.

| Project in the work folder | Plan | Check in HEC-RAS |
| --- | --- | --- |
| `Critical Creek\CRITCREK.prj` | `p01` Existing Conditions | Open the profile output table. Select `100 yr`. Check the water surface and channel velocity. Keep `CRITCREK.O01` with the project. |
| `Davis\DavisStormSystem.prj` | `p02` Full System ROM with Pump | Review the computation messages, volume accounting and pipe results. |

Use the working project paths in the results file. Close the projects without
saving changes. The checks confirm that the expected results are available.
You must still review the hydraulic results.

## When you follow the recordings

- Lesson 04 Part 1 shows **Beaver Creek**. The ZIP uses **Critical Creek**.
  Use the `100 yr` profile and its 12 cross sections for the same exercise.
  The station names and values will differ. To use the example in the video,
  download the separate [Beaver Creek inputs](https://github.com/aaronjnichols/llms-for-hecras-users/releases/tag/model-inputs-v0.1.1)
  and compute plan 01 in a separate working folder.
- Lesson 04 Part 2 uses **Davis**. The same five pipes had the highest speeds
  in both versions. Some speeds and times changed. For example, Pipe 2
  reached 5.59 ft/s after 4 h 20 min in 7.0.1 and 6.66 ft/s after 3 h 30 min
  in 7.0.2. These values come from the largest absolute value of `Vel US`
  and `Vel DS` in `DavisStormSystem.p02.hdf`, under
  `DSS Hydrograph Output/Unsteady Time Series/Pipe Networks/Davis/Pipes`.
  Check your version in `FIRST_RUN_RESULTS.txt` before you compare numbers.
- Lesson 05 uses **Critical Creek**. The baseline water surface and channel
  velocity matched across versions at all 12 sections for the `100 yr` profile.

## If a step stops

Read `course.log` in the new folder under `outputs`. Keep the log and the work
folder. Send the log to your instructor. To check setup again without installing
packages or running a model, use `-Action Check` in place of `-Action Run`.

## Lesson 07 • Blue Nob Canyon

Start with `data\BlueNobCanyon\gis\outlet.shp`. Copy the entire `gis` folder to
`work\lesson07_blue_nob\gis`. Keep all five files together. Check the point
against the terrain and aerial imagery before you select the watershed outlet.
You will build the model from this starting point in Lesson 07.

## Model sources

Critical Creek and Davis are course selections from the [USACE HEC-RAS example projects](https://www.hec.usace.army.mil/software/hec-ras/download.aspx).
Critical Creek includes only `p01`, `g01` and `f01`. The project index omits the
second plan and its inputs. Davis includes `p02`, `g02`, `u01` and the required
map and terrain files. The Mapper file omits links to files outside this selection.
The plan, geometry and flow inputs are unchanged. Keep the supplied HDF files.
They contain input data. Your run creates `CRITCREK.p01.hdf` and
`DavisStormSystem.p02.hdf`.
