@echo off
setlocal enabledelayedexpansion

cd /d "%~dp0"

echo ========================================================
echo GitHub Repository Creation and 1-Click Push
echo ========================================================
echo.

:: Locate git.exe
set "GIT_EXE=git"
if exist "%LOCALAPPDATA%\Programs\Git\cmd\git.exe" (
    set "GIT_EXE=%LOCALAPPDATA%\Programs\Git\cmd\git.exe"
) else if exist "C:\Program Files\Git\cmd\git.exe" (
    set "GIT_EXE=C:\Program Files\Git\cmd\git.exe"
)

:: Locate gh.exe
set "GH_EXE=gh"
if exist "C:\Program Files\GitHub CLI\gh.exe" (
    set "GH_EXE=C:\Program Files\GitHub CLI\gh.exe"
) else if exist "%LOCALAPPDATA%\Programs\GitHub CLI\gh.exe" (
    set "GH_EXE=%LOCALAPPDATA%\Programs\GitHub CLI\gh.exe"
)

echo [DEBUG] Git path: "!GIT_EXE!"
echo [DEBUG] GitHub CLI path: "!GH_EXE!"
echo.

echo [1/3] Checking GitHub Login Status...
"!GH_EXE!" auth status >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ------------------------------------------------------------
    echo You are not logged into GitHub yet.
    echo A one-time code will appear below.
    echo Press ENTER when prompted to open the GitHub login page.
    echo ------------------------------------------------------------
    echo.
    "!GH_EXE!" auth login --web -h github.com -p https -w
) else (
    echo [OK] Already logged into GitHub!
)

echo.
echo [2/3] Creating and pushing repository 'customer-analytics-platform'...
"!GH_EXE!" repo create customer-analytics-platform --public --source=. --remote=origin --push

if %ERRORLEVEL% NEQ 0 (
    echo [INFO] Pushing latest changes directly with Git...
    "!GIT_EXE!" push -u origin main
)

echo.
echo [3/3] Fetching repository URL...
for /f "delims=" %%i in ('"!GH_EXE!" repo view --json url -q .url 2^>nul') do set "REPO_URL=%%i"

echo.
echo ========================================================
if defined REPO_URL (
    echo SUCCESS! Your repository is live on GitHub:
    echo !REPO_URL!
    echo.
    echo Deploy to Vercel in 1 click:
    echo https://vercel.com/new/import?s=!REPO_URL!
) else (
    echo Repository check complete. Please check the logs above.
)
echo ========================================================
echo.
echo Press any key to exit...
pause >nul
