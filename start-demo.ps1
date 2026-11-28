# Start the whole Blackout Mode demo on Windows + WSL with one command:
#   right-click > "Run with PowerShell", or:  powershell -ExecutionPolicy Bypass -File start-demo.ps1
#
# 1. Opens a window that runs ~/start-demo.sh inside WSL (both llama-servers) and then stays open.
#    Keep that window open: WSL shuts down shortly after its last window closes, and the models with it.
# 2. Waits until :8080 (fine-tuned) and :8081 (untrained) answer.
# 3. Opens a window with the demo server (app/server.py) and then the browser on http://127.0.0.1:8000.
# Works with Wi-Fi off: everything talks over 127.0.0.1.

$ErrorActionPreference = "Stop"
$repo = $PSScriptRoot

function Test-Port($port) {
    try { Invoke-RestMethod "http://127.0.0.1:$port/health" -TimeoutSec 2 | Out-Null; return $true } catch { return $false }
}

if ((Test-Port 8080) -and (Test-Port 8081)) {
    Write-Host "Models already running on 8080 and 8081."
} else {
    Write-Host "Starting the models in WSL (a window opens; keep it open)..."
    # "exec bash" keeps the WSL window, and so WSL itself, alive after the script returns.
    Start-Process wsl.exe -ArgumentList @("-e", "bash", "-lc", "~/start-demo.sh; echo; echo 'Keep this window open during the demo.'; exec bash")
    $deadline = (Get-Date).AddMinutes(3)
    while (-not ((Test-Port 8080) -and (Test-Port 8081))) {
        if ((Get-Date) -gt $deadline) { throw "Models did not come up within 3 minutes. Check the WSL window and ~/demo-logs/." }
        Start-Sleep -Seconds 2
    }
    Write-Host "Models ready on 8080 and 8081."
}

try {
    Invoke-WebRequest "http://127.0.0.1:8000/" -UseBasicParsing -TimeoutSec 2 | Out-Null
    Write-Host "Demo server already running on 8000."
} catch {
    Write-Host "Starting the demo server (a window opens; keep it open)..."
    Start-Process powershell -ArgumentList @("-NoExit", "-Command", "Set-Location '$repo'; python app/server.py")
    Start-Sleep -Seconds 2
}

Start-Process "http://127.0.0.1:8000/"
Write-Host "Demo open at http://127.0.0.1:8000/"
