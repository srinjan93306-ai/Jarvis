param(
    [string]$Python = "C:\Users\KIIT\AppData\Local\Programs\Python\Python313\python.exe",
    [switch]$SkipModels
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

Write-Host "Installing free local Python packages into .deps..."
& $Python -m pip install --target .deps opencv-python vosk sounddevice pyautogui pyttsx3 sympy

if (-not $SkipModels) {
    New-Item -ItemType Directory -Force models\downloads, models\vosk | Out-Null

    $models = @(
        @{
            Name = "English"
            Url = "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip"
            Zip = "models\downloads\vosk-model-small-en-us-0.15.zip"
            Target = "models\vosk\en"
        },
        @{
            Name = "Hindi"
            Url = "https://alphacephei.com/vosk/models/vosk-model-small-hi-0.22.zip"
            Zip = "models\downloads\vosk-model-small-hi-0.22.zip"
            Target = "models\vosk\hi"
        }
    )

    foreach ($model in $models) {
        if (Test-Path $model.Target) {
            Write-Host "$($model.Name) Vosk model already exists: $($model.Target)"
            continue
        }
        Write-Host "Downloading $($model.Name) Vosk model..."
        Invoke-WebRequest -Uri $model.Url -OutFile $model.Zip
        $temp = "models\downloads\extract_$($model.Name)"
        if (Test-Path $temp) {
            Remove-Item -LiteralPath $temp -Recurse -Force
        }
        Expand-Archive -LiteralPath $model.Zip -DestinationPath $temp -Force
        $extracted = Get-ChildItem -LiteralPath $temp -Directory | Select-Object -First 1
        New-Item -ItemType Directory -Force (Split-Path -Parent $model.Target) | Out-Null
        Move-Item -LiteralPath $extracted.FullName -Destination $model.Target
        Write-Host "Installed $($model.Name) Vosk model: $($model.Target)"
    }

    Write-Host "Pulling faster Ollama model mistral if missing..."
    ollama pull mistral
}

Write-Host "Jarvis install finished."

