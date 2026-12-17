@echo off
setlocal

set "SCRIPT_DIR=%~dp0"
set "PY_SCRIPT=%SCRIPT_DIR%export_wifi.py"

if not exist "%PY_SCRIPT%" exit /b 1

where pythonw >nul 2>&1
if %errorlevel% equ 0 (
    pythonw.exe "%PY_SCRIPT%"
) else (
    python.exe "%PY_SCRIPT%"
)

exit /b 0