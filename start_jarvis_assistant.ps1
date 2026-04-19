param(
    [switch]$OpenBrowser,
    [switch]$NoWait
)

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$pythonExe = "C:\Users\KIIT\AppData\Local\Programs\Python\Python313\python.exe"
$depsPath = Join-Path $projectRoot ".deps"
$port = if ($env:JARVIS_PORT) { [int]$env:JARVIS_PORT } else { 7870 }
$url = "http://127.0.0.1:$port/"
$logPath = Join-Path $projectRoot "outputs\jarvis_assistant.log"
$errPath = Join-Path $projectRoot "outputs\jarvis_assistant.err"

if (-not (Test-Path $pythonExe)) {
    Write-Error "Python interpreter not found at $pythonExe"
    exit 1
}

if (-not (Test-Path $depsPath)) {
    Write-Error "Local dependency folder .deps not found."
    exit 1
}

New-Item -ItemType Directory -Force -Path (Join-Path $projectRoot "outputs") | Out-Null

$env:PYTHONPATH = $depsPath
$env:JARVIS_PORT = "$port"
if (-not $env:LLM_PROVIDER) { $env:LLM_PROVIDER = "ollama" }
if (-not $env:OLLAMA_MODEL) { $env:OLLAMA_MODEL = "gpt-oss:20b" }

$existing = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue |
    Select-Object -ExpandProperty OwningProcess -Unique

if (-not $existing) {
    Start-Process `
        -FilePath $pythonExe `
        -ArgumentList "app.py" `
        -WorkingDirectory $projectRoot `
        -WindowStyle Minimized `
        -RedirectStandardOutput $logPath `
        -RedirectStandardError $errPath
}

if ($OpenBrowser) {
    Start-Sleep -Milliseconds 800
    $edge = Get-Command msedge.exe -ErrorAction SilentlyContinue
    $chrome = Get-Command chrome.exe -ErrorAction SilentlyContinue
    if ($edge) {
        Start-Process -FilePath $edge.Source -ArgumentList "--app=$url", "--new-window"
    } elseif ($chrome) {
        Start-Process -FilePath $chrome.Source -ArgumentList "--app=$url", "--new-window"
    } else {
        Start-Process $url
    }
}

if ($NoWait) {
    Write-Host "Jarvis assistant is starting at $url"
    exit 0
}

for ($attempt = 0; $attempt -lt 8; $attempt += 1) {
    try {
        $response = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 2
        if ($response.StatusCode -eq 200) {
            Write-Host "Jarvis assistant is running at $url"
            exit 0
        }
    } catch {
        Start-Sleep -Milliseconds 500
    }
}

Write-Error "Jarvis did not become ready at $url. Check $errPath"
exit 1
