$ErrorActionPreference = "Stop"

$projectRoot = $PSScriptRoot
$pythonExe = Join-Path $projectRoot ".venv\Scripts\python.exe"
$appFile = Join-Path $projectRoot "app.py"
$logDirectory = Join-Path $env:LOCALAPPDATA "Stockroom"
$logFile = Join-Path $logDirectory "app.log"

if (-not (Test-Path -LiteralPath $pythonExe)) {
    throw "Python was not found at $pythonExe. Recreate the project's .venv first."
}

if (-not (Test-Path -LiteralPath $appFile)) {
    throw "The Flask entry point was not found at $appFile."
}

New-Item -ItemType Directory -Path $logDirectory -Force | Out-Null
Set-Location -LiteralPath $projectRoot
Add-Content -LiteralPath $logFile -Value "[$(Get-Date -Format o)] Starting Stockroom."

& $pythonExe $appFile *>> $logFile
$exitCode = $LASTEXITCODE

Add-Content -LiteralPath $logFile -Value "[$(Get-Date -Format o)] Stockroom stopped with exit code $exitCode."
exit $exitCode
