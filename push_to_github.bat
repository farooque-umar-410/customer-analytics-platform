@echo off
setlocal enabledelayedexpansion

cd /d "%~dp0"

echo ========================================================
echo GitHub Repository Creation & 1-Click Push Launcher
echo ========================================================
echo.

:: Ensure gh is in PATH
set "PATH=%LOCALAPPDATA%\Programs\Git\cmd;%ProgramFiles%\GitHub CLI;%PATH%"

where gh >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] GitHub CLI (gh) was not detected.
    echo Please install it or check your PATH.
    pause
    exit /b 1
)

echo [1/3] Checking GitHub Authentication...
gh auth status >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo You are not logged into GitHub yet.
    echo A browser window will now open for you to log into GitHub.
    echo.
    gh auth login --web -h github.com -p https -w
)

echo.
echo [2/3] Creating and pushing to GitHub repository 'customer-analytics-platform'...
gh repo create customer-analytics-platform --public --source=. --remote=origin --push

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo If repository already exists, pushing directly...
    git push -u origin main
)

echo.
echo [3/3] Fetching repository URL...
for /f "tokens=*" %%i in ('gh repo view --json url -q .url') do set REPO_URL=%%i

echo.
echo ========================================================
echo SUCCESS! Your code is now hosted on GitHub:
echo !REPO_URL!
echo ========================================================
echo.
echo You can now deploy this to Vercel in 1-click by visiting:
echo https://vercel.com/new/import?s=!REPO_URL!
echo.
pause
