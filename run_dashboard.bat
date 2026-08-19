@echo off
setlocal enabledelayedexpansion

:: Change directory to where the script is located
cd /d "%~dp0"

echo ======================================================
echo Customer Growth & Analytics Dashboard Launcher
echo ======================================================
echo.

:: Detect Python executable
set "PY_CMD=python"

where python >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
        set "PY_CMD=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    ) else if exist "%ProgramFiles%\Python312\python.exe" (
        set "PY_CMD=%ProgramFiles%\Python312\python.exe"
    ) else (
        echo [ERROR] Python was not found in PATH or standard installation directories.
        echo Please ensure Python is installed and added to PATH.
        echo.
        pause
        exit /b 1
    )
)

echo Using Python: !PY_CMD!
echo Running analytics pipeline...
echo.

"!PY_CMD!" run_pipeline.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ======================================================
    echo Pipeline finished successfully!
    echo Opening Executive Dashboard in your default browser...
    echo ======================================================
    if exist "reports\executive_dashboard.html" (
        start "" "reports\executive_dashboard.html"
    ) else (
        echo [WARNING] reports\executive_dashboard.html was not found.
    )
) else (
    echo.
    echo [ERROR] Pipeline execution encountered an issue. See details above.
)

echo.
echo Press any key to close this window...
pause >nul
