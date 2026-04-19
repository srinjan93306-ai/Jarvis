param(
    [ValidateSet("ui", "text", "voice", "vision")]
    [string]$Mode = "ui",
    [ValidateSet("en", "hi")]
    [string]$VoiceLanguage = "en",
    [string]$Python = "C:\Users\KIIT\AppData\Local\Programs\Python\Python313\python.exe"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

$env:JARVIS_VOSK_LANG = $VoiceLanguage

switch ($Mode) {
    "ui" { & $Python run_jarvis_ui.py }
    "text" { & $Python run_jarvis_local.py }
    "voice" { & $Python run_jarvis_voice_local.py }
    "vision" { & $Python run_jarvis_vision.py }
}

