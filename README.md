# LLMs for HEC-RAS Users

## Student download

Download [**HEC-RAS-Course.zip**](https://github.com/aaronjnichols/llms-for-hecras-users/releases/download/course-v0.2.0/HEC-RAS-Course.zip).
Extract it and follow the
[student instructions](student/README.md). The GitHub **Code > Download ZIP**
option gives you the instructor files and omits the model inputs.

Use **HEC-RAS 7.0.1** to match the videos. You can also use **7.0.2**.
If both versions are installed in their standard folders, the launcher selects 7.0.1.
Read the [Davis comparison](docs/HEC_RAS_VERSION_CHECK.md) before you compare
pipe speeds and peak times with Lesson 04 Part 2.

| Model | Baseline | Course use |
| --- | --- | --- |
| Critical Creek | `p01`, `g01`, `f01` | Run in Lesson 00. Read the steady results in Lesson 04. Change Manning's n in Lesson 05. |
| Davis Storm System | `p02`, `g02`, `u01` | Run in Lesson 00. Use the pipe results in Lesson 04 and working copies in Lesson 05. |
| Blue Nob Canyon | `data/BlueNobCanyon/gis/outlet.shp` | Build a model from the outlet point in Lesson 07. |

Students generate the plan results locally. The download contains no lesson solutions.

## Instructor workspace

This repository is the working home for a student-facing add-on module to Ben Cary and Chris
Goodell's HEC-RAS On-Demand course. The module uses ChatGPT and the Codex app to help HEC-RAS
users inspect model artifacts, build small Python tools, and carry out evidence-backed agentic
workflows.

The course is Windows-first because HEC-RAS is a Windows application. Course code is Python,
and Streamlit is the default choice when an exercise needs a user interface.

## Instructor environment

- 64-bit CPython 3.13.15 (course exercises accept Python 3.13.x)
- Exact direct dependency versions in `requirements.txt`
- RAS Commander plus HDF, tabular, vector GIS, raster, plotting, and Excel libraries
- Streamlit for simple browser interfaces
- `pytest` for tests and Ruff for formatting/linting
- No LLM APIs, SDKs, API keys, model IDs, or API billing

ChatGPT and Codex are the course's working environments. Python programs created in the course
remain ordinary local tools; they do not call an LLM service themselves.

See [docs/TECHNICAL_BASELINE.md](docs/TECHNICAL_BASELINE.md) for package choices and the update
policy.

## Build the student ZIP

Use the full USACE examples in `data/` and the instructor environment in `.venv/`.
On the first build, supply the path to the Blue Nob Canyon outlet.

```powershell
.\.venv\Scripts\python.exe -m instructor.build_student --outlet "C:\_llms_for_hecras_users\RAS_Models\BlueNobCanyon\gis\outlet.shp"
```

The builder creates `student/data/` and `dist/HEC-RAS-Course.zip` locally.
Git excludes both. The two root CMD shortcuts now call `student/Course.ps1`
and use `student/.venv/`. Use the [release checklist](docs/COURSE_SETUP.md)
before you distribute the ZIP. The earlier Beaver Creek release stays available
for reference.

## Repository layout

| Path | Purpose |
| --- | --- |
| `data/` | Complete USACE source models. Keep these files unchanged |
| `student/` | Student instructions, launcher, pinned libraries and local input selections |
| `instructor/` | Builder for the student download |
| `docs/` | Course-wide technical decisions and supporting notes |
| `scripts/` | Earlier package tools, course utilities and the full example runner |
| `tests/` | Automated checks for the setup and runner code |
| `.agents/skills/` | Repo-scoped Codex skills for repeatable student workflows |
| `work/` | Disposable model copies; generated locally and not committed |
| `outputs/` | What the agent makes in each lesson, including the scripts it writes; not committed |

## Safety boundary

Files under `data/` are source evidence, not a scratch area. Exercises that change model inputs
or launch HEC-RAS must first make a complete disposable copy under `work/`. Generated results
belong under `outputs/`. Full rules for both humans and Codex are in [AGENTS.md](AGENTS.md).
