# LLMs for HEC-RAS Users

On the [course page](https://github.com/aaronjnichols/llms-for-hecras-users),
select **Code → Download ZIP** or [download the course ZIP](https://github.com/aaronjnichols/llms-for-hecras-users/archive/refs/heads/main.zip).
The ZIP includes the model inputs. You do not need Git or a GitHub account.

## Lesson 00 • Run the two course models

Use 64-bit Windows 10 or 11. Connect to the internet for the first run.
The course command sets up Python and runs both models. You can start
without Python or the Windows Python launcher.

### 1. Prepare HEC-RAS

Use **HEC-RAS 7.0.1** to match the recordings. **7.0.2** also works.
You only need one version. On the [USACE download page](https://www.hec.usace.army.mil/software/hec-ras/download.aspx),
select the Windows setup package. Look under **Archived Versions** for 7.0.1.
Open the version you intend to use. Complete its first-use steps and close it.
Use the same Windows account for HEC-RAS and the course command.

### 2. Open the course folder

Select **Extract All** on the downloaded ZIP. Use a short local path outside
OneDrive. Open the extracted folder that contains `Course.ps1` and `data`.
For a GitHub download, this folder is `llms-for-hecras-users-main`. In the File Explorer
address bar, type `powershell` and press Enter.

### 3. Run both plans

Copy this command into PowerShell. Press Enter.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Course.ps1
```

Wait for **PASS. Models complete.** The first run can take several minutes.
Keep the PowerShell window open. The execution policy option applies only
to this command.

The script uses an available 64-bit Python 3.13. If necessary, it downloads
Python 3.13.17 from NuGet and verifies the file before extraction. It keeps
this copy in the course folder. It creates `.venv` and installs the packages
in `requirements.txt`. It checks HEC-RAS and the model inputs. Then it copies
both projects to `work`, verifies the copies, runs the plans and checks the results.

If both HEC-RAS versions are installed in their standard folders, the script
selects 7.0.1. To select 7.0.2, add
`-RasExe "C:\Program Files (x86)\HEC\HEC-RAS\7.0.2\Ras.exe"` to the command.
For a different folder, use the full path to your `Ras.exe`.
Use the same HEC-RAS version for all runs that you compare.

### 4. Check the results

Open `FIRST_RUN_RESULTS.txt` at the path in the window. Check for `PASS`.
Keep this file and both work folders for Lessons 04 and 05.
Each new run uses the course environment and makes new project copies.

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

Read the message above `STOP`. Open `course.log` at the path in the window.

- If the first-use check stops, open the HEC-RAS version shown in the message.
  Complete the first-use steps and close HEC-RAS.
- If a download stops, check your connection. The first run can require access
  to `api.nuget.org`, `pypi.org` and `files.pythonhosted.org`.
- If you moved the course folder after setup, extract the ZIP to a new folder.
  Keep your previous results.

After you correct the problem, repeat the command in step 3.
If the problem continues, send the log to your instructor.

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
