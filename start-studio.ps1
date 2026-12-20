# Starts the engine and the dashboard in two windows, then opens the browser.
$root = $PSScriptRoot
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\engine'; .\.venv\Scripts\python.exe -m uvicorn studio_engine.app:app --port 8000"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\dashboard'; npm run dev"
Start-Sleep -Seconds 4
Start-Process "http://localhost:5173"
