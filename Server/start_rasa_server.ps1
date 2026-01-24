# Start Rasa Server with Specific Model
# Run this from the Server directory

param(
    [string]$ModelName = ""
)

Write-Host "Starting Rasa NLU Server..." -ForegroundColor Green

# Navigate to Intent-Entity-Recognition directory
Set-Location -Path "..\Intent-Entity-Recognition"

# Activate venv if exists
if (Test-Path "venv\Scripts\Activate.ps1") {
    & .\venv\Scripts\Activate.ps1
    Write-Host "Virtual environment activated" -ForegroundColor Cyan
}

# Determine which model to use
if ($ModelName -eq "") {
    # Load from .env file if exists
    $envFile = "..\Server\.env"
    if (Test-Path $envFile) {
        Get-Content $envFile | ForEach-Object {
            if ($_ -match "^RASA_MODEL_NAME=(.+)$") {
                $ModelName = $matches[1]
            }
        }
    }
}

# Build the command
if ($ModelName -ne "" -and $ModelName -ne "latest") {
    $modelPath = "models\$ModelName"
    if (Test-Path $modelPath) {
        Write-Host "Using specific model: $ModelName" -ForegroundColor Yellow
        $command = "rasa run --enable-api --cors `"*`" --port 5005 --model `"$modelPath`""
    } else {
        Write-Host "Model not found: $modelPath" -ForegroundColor Red
        Write-Host "Using latest model instead..." -ForegroundColor Yellow
        $command = "rasa run --enable-api --cors `"*`" --port 5005"
    }
} else {
    Write-Host "Using latest model (auto-detect)" -ForegroundColor Yellow
    $command = "rasa run --enable-api --cors `"*`" --port 5005"
}

Write-Host "`nRunning: $command" -ForegroundColor Green
Write-Host "`nPress Ctrl+C to stop the server" -ForegroundColor Cyan
Write-Host ("=" * 60) -ForegroundColor Gray

Invoke-Expression $command
