param(
    [ValidateSet("en", "hi")]
    [string]$VoiceLanguage = "en",
    [string]$MicDevice = "1",
    [ValidateSet("direct", "auto")]
    [string]$WakeMode = "direct"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Launcher = Join-Path $Root "launch_jarvis_best.ps1"
$TaskName = "Jarvis Best HUD"
$WakeTaskName = "Jarvis Best HUD Wake"
$Arguments = "-NoProfile -ExecutionPolicy Bypass -File `"$Launcher`" -VoiceLanguage $VoiceLanguage -MicDevice $MicDevice -WakeMode $WakeMode"

$Startup = [Environment]::GetFolderPath("Startup")
$StartupCmd = Join-Path $Startup "Jarvis Best HUD.cmd"
$Cmd = "@echo off`r`ncd /d `"$Root`"`r`npowershell.exe $Arguments`r`n"
Set-Content -LiteralPath $StartupCmd -Value $Cmd -Encoding ASCII

Write-Host "Installed Jarvis user autostart:"
Write-Host "- Startup launcher: $StartupCmd"
Write-Host "- Jarvis greets on login/startup."
Write-Host "- If Jarvis is already running, it greets on laptop resume/unlock."
