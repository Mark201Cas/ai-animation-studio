# One-time setup on Windows. Run from the repo folder:  powershell -ExecutionPolicy Bypass -File .\setup.ps1
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot

Write-Host "Creating the Python environment for the engine..."
python -m venv "$root\engine\.venv"
& "$root\engine\.venv\Scripts\python.exe" -m pip install --upgrade pip
& "$root\engine\.venv\Scripts\python.exe" -m pip install -r "$root\engine\requirements-dev.txt"

Write-Host "Installing the dashboard packages..."
Push-Location "$root\dashboard"
npm install
Pop-Location

Write-Host "Done. Start the studio with  .\start-studio.ps1"
