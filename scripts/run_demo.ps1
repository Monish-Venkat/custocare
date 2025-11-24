# Run demo script using Python from backend virtual environment

$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptPath
$backendPath = Join-Path $projectRoot "backend"
$venvActivate = Join-Path $backendPath "env\Scripts\Activate.ps1"
$demoScript = Join-Path $scriptPath "demo.py"

Write-Host "Activating virtual environment..." -ForegroundColor Cyan
& $venvActivate

Write-Host "Running demo script..." -ForegroundColor Cyan
python $demoScript

Read-Host "Press Enter to exit"

