# Lesson 00 and Lesson 04 version check

The course recordings use HEC-RAS 7.0.1. We ran each baseline twice with
7.0.1 and twice with 7.0.2 on the same Windows computer. We used Python
3.13.5 and RAS Commander 0.123.0. Each run started with a new copy of the
same checked inputs. The SHA-256 of `data/inputs.sha256` was
`97736813a80103ac6f711bd9fc62042b97e06d93e8052d21d2c1320f9dbd3677`.

All eight plan computations completed. Each version reproduced its own results
for all the values checked. The two versions gave different results for some
Davis locations and times. Use the same version for a comparison of model changes.

## Lesson 04 Part 2

The five fastest pipes had the same rank in both versions. For each pipe,
we used the largest absolute velocity at either end over all saved times.
Elapsed time starts at noon on January 10, 2000.

| Pipe | 7.0.1 speed (ft/s) | Hours and minutes | 7.0.2 speed (ft/s) | Hours and minutes |
| --- | ---: | ---: | ---: | ---: |
| 3 | 7.35 | 03:10 | 7.36 | 03:10 |
| 2 | 5.59 | 04:20 | 6.66 | 03:30 |
| 13 | 5.43 | 27:10 | 6.15 | 27:00 |
| 132 | 4.14 | 26:00 | 4.14 | 26:00 |
| 27 | 4.02 | 08:10 | 4.02 | 08:10 |

The results are in `DavisStormSystem.p02.hdf` under
`Results/Unsteady/Output/Output Blocks/DSS Hydrograph Output/Unsteady Time Series`.
We used `Pipe Networks/Davis/Pipes/Vel US`, `Vel DS` and the block's
`Time Date Stamp`. The velocity arrays matched Base Output in both initial runs.
We mapped names through `Geometry/Pipe Networks/Davis/Conduit Indices` and
`Geometry/Pipe Conduits/Attributes`. Pipe 14 had no saved end velocities.
We excluded it from the ranking.

## Baseline checks

- Critical Creek p01. For the `100 yr` profile, all 12 cross sections matched
  exactly for water surface (ft), energy grade (ft), flow (cfs), channel
  velocity (ft/s) and channel hydraulic depth (ft). The source was
  `CRITCREK.p01.hdf`, under
  `Results/Steady/Output/Output Blocks/Base Output/Steady Profiles/Cross Sections`.
  We used `Water Surface`, `Energy Grade`, `Flow` and the `Additional Variables`
  datasets `Velocity Channel` and `Hydraulic Depth Channel`.
- Davis p02. The DSS series had 217 samples at 10-minute intervals through
  midnight on January 12, 2000. We compared 133 node columns and 132 pipe
  columns. The peak pump flow rounded to 67.77 cfs in both runs. At 23:30
  on January 11, pump flow was 30.99 cfs in 7.0.1 and 0.00 cfs in 7.0.2.
  See `Pumping Stations/Pump Station #1/Structure Variables`, Flow column.
- The largest paired node water level difference was 0.781 ft at
  `P12-DI011` at 15:50 on January 10. See `Pipe Networks/Davis/Nodes/Water Surface`.
  We mapped names with `Geometry/Pipe Networks/Davis/Node Indices` and
  `Geometry/Pipe Nodes/Attributes`. Node `O13-DI020` had no water levels in
  either version. The largest difference in `Nodes/Top + Side Inlet Flow`
  was 0.00954 cfs or less. The same 38 node columns had zero inlet flow
  throughout the initial runs.
- The volume accounting error was 0.12960% for 7.0.1 and 0.12996% for
  7.0.2. See `Results/Unsteady/Summary/Volume Accounting`, attribute
  `Error Percent`, in the Davis plan HDF.
- Both versions computed new hydraulic property tables in the working
  Davis geometry HDF. The plan, geometry and flow text files stayed unchanged.
  RAS Commander reported no Mapper file or coordinate system for Critical
  Creek and no optional Froude number or minimum channel elevation fields.
  These items are outside this comparison. The repeat runs retained
  `CRITCREK.O01` for the native profile viewer.

## Student ZIP check

The ZIP contains 29 files. All 25 entries under `data/` matched the previous
ZIP byte for byte. Only `Course.ps1` and `README.md` changed. The ZIP size
is 1,414,620 bytes. The SHA-256 of `HEC-RAS-Course.zip` is
`86dab94b0d664e9dbaa7c93cba35a54740ea269205217252a3064ea2bbf113dc`.

We extracted the ZIP and ran `Course.ps1 -Action Check`. With both versions
installed, the launcher selected 7.0.1. It accepted 7.0.2 with `-RasExe`
and rejected 6.7 Beta 5. Only the order of automatic version selection
changed in the launcher after the repeat model runs.

The runs used an existing Python environment with the student package versions.
We checked HDF results and compared the pipe ranking with the recording.
We did not verify every native display, run all later lessons, test a new
Windows account, or establish the cause of the Davis differences.
