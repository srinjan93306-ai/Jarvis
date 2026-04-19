$port = if ($env:JARVIS_PORT) { [int]$env:JARVIS_PORT } else { 7860 }
$response = Invoke-WebRequest -Uri "http://127.0.0.1:$port/" -UseBasicParsing -TimeoutSec 10

if ($response.StatusCode -ne 200) {
    Write-Error "Jarvis returned status $($response.StatusCode)"
    exit 1
}

$content = $response.Content
if ($content -match "JARVIS" -and $content -match "Start Listening" -and $content -match "Live Transcript" -and $content -match "Jarvis Reply") {
    Write-Host "Jarvis is healthy at http://127.0.0.1:$port"
    exit 0
}

Write-Error "Jarvis responded, but the expected UI markers were not found."
exit 1
