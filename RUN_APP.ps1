
# RUN_APP.ps1
# This script starts both the Backend API and a local server for the Frontend.

Write-Host "--- Starting Water Quality System ---" -ForegroundColor Cyan

# 1. Kill existing python processes to avoid port conflicts
try {
    Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force
    Write-Host "[Info] Cleared existing Python processes."
} catch {
    # Ignore errors if no process is found
}
Start-Sleep -Seconds 1

# 2. Start Backend in a new window
Write-Host "[Step 1] Launching Backend API on port 8080..." -ForegroundColor Green
$backendCommand = "$env:PYTHONPATH='.'; python water-quality-classification/app/main.py"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCommand

# 3. Start Frontend server in the current window (using port 3000)
Write-Host "[Step 2] Launching Frontend on http://localhost:3000 ..." -ForegroundColor Magenta
Write-Host "NOTE: Press Ctrl+C in this window to stop the frontend."
Set-Location water-quality-classification/frontend
python -m http.server 3000
