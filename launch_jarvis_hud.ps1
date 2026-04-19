param(
    [ValidateSet("en", "hi")]
    [string]$VoiceLanguage = "en",
    [string]$MicDevice = "1",
    [ValidateSet("direct", "auto")]
    [string]$WakeMode = "direct",
    [string]$Python = "C:\Users\KIIT\AppData\Local\Programs\Python\Python313\python.exe"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

$env:JARVIS_VOSK_LANG = $VoiceLanguage
$env:JARVIS_PYTHON = $Python
$env:PYTHONDONTWRITEBYTECODE = "1"
if (-not $env:JARVIS_BRAIN_PROVIDER) { $env:JARVIS_BRAIN_PROVIDER = "auto" }
if (-not $env:JARVIS_STT_PROVIDER) { $env:JARVIS_STT_PROVIDER = "auto" }
if (-not $env:JARVIS_TTS_PROVIDER) { $env:JARVIS_TTS_PROVIDER = "auto" }
$env:JARVIS_MIC_DEVICE = $MicDevice
$env:JARVIS_WAKE_MODE = $WakeMode
$env:JARVIS_VAD_AGGRESSIVENESS = "1"
$env:JARVIS_SILENCE_SECONDS = "0.85"
$env:JARVIS_SPEECH_LEVEL_THRESHOLD = "0.024"
$env:JARVIS_VAD_MIN_LEVEL = "0.010"
$env:JARVIS_LISTEN_COOLDOWN_SECONDS = "0.9"

if (-not (Test-Path "jarvis\electron_hud\node_modules\electron")) {
    Push-Location "jarvis\electron_hud"
    npm install
    Pop-Location
}

Push-Location "jarvis\electron_hud"
npm start
Pop-Location
