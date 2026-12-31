@echo off
setlocal
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0student\Course.ps1" -Action Setup
set "course_exit=%errorlevel%"
if not "%~1"=="--no-pause" pause
exit /b %course_exit%
