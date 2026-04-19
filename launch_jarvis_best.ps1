param(
    [ValidateSet("en", "hi")]
    [string]$VoiceLanguage = "en",
    [string]$MicDevice = "1",
    [ValidateSet("direct", "auto")]
    [string]$WakeMode = "direct"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

if (-not $env:OPENAI_MODEL) { $env:OPENAI_MODEL = "gpt-5.4" }
if (-not $env:JARVIS_BRAIN_PROVIDER) { $env:JARVIS_BRAIN_PROVIDER = "auto" }
if (-not $env:JARVIS_MODEL) { $env:JARVIS_MODEL = "gpt-oss:20b" }
if (-not $env:JARVIS_FAST_MODEL) { $env:JARVIS_FAST_MODEL = "mistral:latest" }
if (-not $env:JARVIS_STT_PROVIDER) { $env:JARVIS_STT_PROVIDER = "auto" }
if (-not $env:JARVIS_TTS_PROVIDER) { $env:JARVIS_TTS_PROVIDER = "auto" }
if (-not $env:JARVIS_OLLAMA_TIMEOUT) { $env:JARVIS_OLLAMA_TIMEOUT = "90" }

.\launch_jarvis_hud.ps1 -VoiceLanguage $VoiceLanguage -MicDevice $MicDevice -WakeMode $WakeMode
