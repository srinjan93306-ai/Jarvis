$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$pythonExe = "C:\Users\KIIT\AppData\Local\Programs\Python\Python313\python.exe"
$depsPath = Join-Path $projectRoot ".deps"
$port = if ($env:JARVIS_PORT) { [int]$env:JARVIS_PORT } else { 7860 }

if (-not (Test-Path $pythonExe)) {
    Write-Error "Python interpreter not found at $pythonExe"
    exit 1
}

if (-not (Test-Path $depsPath)) {
    Write-Error "Local dependency folder .deps not found. Reinstall the runtime dependencies first."
    exit 1
}

Set-Location $projectRoot
$env:PYTHONPATH = $depsPath

$existing = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue |
    Select-Object -ExpandProperty OwningProcess -Unique

if ($existing) {
    Write-Host "Port $port is already in use by PID(s): $($existing -join ', ')"
    Write-Host "Open http://127.0.0.1:$port if Jarvis is already running."
    exit 0
}

Write-Host "Launching Jarvis at http://127.0.0.1:$port"
& $pythonExe app.py
