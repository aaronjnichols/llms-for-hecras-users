# Course instructions

Use short, clear instructions for engineers. Use ASD-STE100 Simplified Technical English.

- Use `.venv\Scripts\python.exe` in this folder. Use the libraries in
  `requirements.txt`. Do not install other packages.
- Read `README.md` for the project names and plans. Never change or run files in
  `data/`. Before any model change or run, copy the complete project folder to a
  new folder under `work/lessonNN_<name>/`. Verify the copy.
- Run HEC-RAS only when the user asks. Use `Course.ps1 -Action Run` for the two
  Lesson 00 baselines. Report the HEC-RAS version, messages and result paths.
- For existing results, read the most recent successful
  `outputs/lesson00_*/FIRST_RUN_RESULTS.txt`. Report which run you used. Keep the
  baseline copies unchanged. Open HDF files read-only.
- Use RAS Commander to read model data, change inputs and compute plans. If it
  cannot supply a required item, explain why you read the file directly.
- Write lesson scripts in Python. Use pandas or openpyxl for Excel. Save scripts
  and their files directly in `outputs/lessonNN/`. Do not edit `Course.ps1`.
- Ask if the quantity, location, profile or time is unclear. For each result,
  give the file, dataset and units. State what you checked and what remains
  unchecked. A completed run alone does not establish engineering validity.
