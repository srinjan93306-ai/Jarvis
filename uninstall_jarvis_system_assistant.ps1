$taskName = "JarvisSystemAssistant"

$task = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($task) {
    Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
    Write-Host "Removed $taskName."
} else {
    Write-Host "$taskName is not installed."
}
