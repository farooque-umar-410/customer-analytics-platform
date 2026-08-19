# Set error preference and locate binaries
$gitExe = "$env:LOCALAPPDATA\Programs\Git\cmd\git.exe"
$ghExe = "C:\Program Files\GitHub CLI\gh.exe"

Set-Location -Path $PSScriptRoot

Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "GitHub Repository Creation and 1-Click Push (PowerShell)" -ForegroundColor Cyan
Write-Host "========================================================`n" -ForegroundColor Cyan

# 1. Check Login
Write-Host "[1/3] Checking GitHub login status..." -ForegroundColor Yellow
& "$ghExe" auth status
if ($LASTEXITCODE -ne 0) {
    Write-Host "`nOpening browser for GitHub authentication..." -ForegroundColor Green
    & "$ghExe" auth login --web -h github.com -p https -w
}

# 2. Create and push repository
Write-Host "`n[2/3] Creating and pushing to GitHub..." -ForegroundColor Yellow
& "$ghExe" repo create customer-analytics-platform --public --source=. --remote=origin --push
if ($LASTEXITCODE -ne 0) {
    & "$gitExe" push -u origin main
}

# 3. Output URL
Write-Host "`n[3/3] Fetching repository URL..." -ForegroundColor Yellow
$repoUrl = & "$ghExe" repo view --json url -q .url

Write-Host "`n========================================================" -ForegroundColor Cyan
Write-Host "SUCCESS! Your repository is live on GitHub:" -ForegroundColor Green
Write-Host $repoUrl -ForegroundColor White
Write-Host "`nDeploy to Vercel in 1 click:" -ForegroundColor Green
Write-Host "https://vercel.com/new/import?s=$repoUrl" -ForegroundColor White
Write-Host "========================================================`n" -ForegroundColor Cyan

Read-Host "Press Enter to exit"
