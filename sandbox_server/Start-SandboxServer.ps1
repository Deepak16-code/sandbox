$ErrorActionPreference = "Stop"

$ServerRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvPython = Join-Path $ServerRoot ".venv\Scripts\python.exe"

Set-Location $ServerRoot

Write-Host "[SERVER-SETUP] Cloud laptop sandbox server folder: $ServerRoot"

if (-not (Test-Path $VenvPython)) {
    Write-Host "[SERVER-SETUP] Creating Python virtual environment..."
    python -m venv .venv
}

Write-Host "[SERVER-SETUP] Installing server dependencies..."
& $VenvPython -m pip install --upgrade pip
& $VenvPython -m pip install -r requirements.txt

Write-Host "[SERVER-SETUP] Starting FastAPI sandbox server on port 8000..."
Write-Host "[SERVER-SETUP] Keep this PowerShell window open."
& $VenvPython -m uvicorn main:app --host 0.0.0.0 --port 8000
