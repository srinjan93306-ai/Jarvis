$ErrorActionPreference = "SilentlyContinue"
schtasks.exe /Delete /TN "Jarvis Best HUD" /F | Out-Host
schtasks.exe /Delete /TN "Jarvis Best HUD Wake" /F | Out-Host
$Startup = [Environment]::GetFolderPath("Startup")
$StartupCmd = Join-Path $Startup "Jarvis Best HUD.cmd"
Remove-Item -LiteralPath $StartupCmd -Force
Write-Host "Removed Jarvis autostart entries."
