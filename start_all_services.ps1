param(
    [string]$ModelPath = "",
    [switch]$InstallFrontendDeps,
    [int]$RasaStartupTimeoutSec = 120
)

$ErrorActionPreference = "Stop"

function Get-EscapedPath {
    param([string]$PathValue)
    return $PathValue.Replace("'", "''")
}

function Find-ActivateScript {
    param([string[]]$Candidates)
    foreach ($candidate in $Candidates) {
        if (Test-Path $candidate) {
            return (Resolve-Path $candidate).Path
        }
    }
    return $null
}

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$intentDir = Join-Path $projectRoot "Intent-Entity-Recognition"
$serverDir = Join-Path $projectRoot "Server"
$frontendDir = Join-Path $projectRoot "frontend"
$modelsDir = Join-Path $intentDir "models"

if (-not (Test-Path $intentDir)) { throw "Missing directory: $intentDir" }
if (-not (Test-Path $serverDir)) { throw "Missing directory: $serverDir" }
if (-not (Test-Path $frontendDir)) { throw "Missing directory: $frontendDir" }

$activateScript = Find-ActivateScript -Candidates @(
    (Join-Path $intentDir ".venv\Scripts\Activate.ps1"),
    (Join-Path $projectRoot ".venv\Scripts\Activate.ps1"),
    (Join-Path $serverDir ".venv\Scripts\Activate.ps1")
)

$resolvedModel = $null
if ($ModelPath -and $ModelPath.Trim().Length -gt 0) {
    $candidateModel = $ModelPath
    if (-not [System.IO.Path]::IsPathRooted($candidateModel)) {
        $candidateModel = Join-Path $intentDir $candidateModel
    }
    if (-not (Test-Path $candidateModel)) {
        throw "Model not found: $candidateModel"
    }
    $resolvedModel = (Resolve-Path $candidateModel).Path
} else {
    if (Test-Path $modelsDir) {
        $latestModel = Get-ChildItem -Path $modelsDir -Filter "*.tar.gz" -File |
            Sort-Object LastWriteTime -Descending |
            Select-Object -First 1
        if ($latestModel) {
            $resolvedModel = $latestModel.FullName
        }
    }
}

if (-not $resolvedModel) {
    throw "No Rasa model found. Train a model first or pass -ModelPath." 
}

$escapedIntentDir = Get-EscapedPath $intentDir
$escapedServerDir = Get-EscapedPath $serverDir
$escapedFrontendDir = Get-EscapedPath $frontendDir
$escapedModel = Get-EscapedPath $resolvedModel
$escapedActivate = if ($activateScript) { Get-EscapedPath $activateScript } else { $null }

$activateCommand = ""
if ($escapedActivate) {
    $activateCommand = "if (Test-Path '$escapedActivate') { & '$escapedActivate' }`n"
}

$rasaCmd = @"
Set-Location '$escapedIntentDir'
$activateCommand
rasa run --enable-api --cors "*" --port 5005 --model "$escapedModel"
"@

$backendCmd = @"
Set-Location '$escapedServerDir'
$activateCommand
python .\run.py
"@

$frontendCmd = @"
Set-Location '$escapedFrontendDir'
if ($InstallFrontendDeps) {
    npm install
}
npm run dev
"@

Write-Host "Project root: $projectRoot" -ForegroundColor Cyan
Write-Host "Using model: $resolvedModel" -ForegroundColor Cyan
if ($activateScript) {
    Write-Host "Python venv: $activateScript" -ForegroundColor Cyan
} else {
    Write-Host "Python venv: not found (using system Python)" -ForegroundColor Yellow
}

Start-Process powershell -ArgumentList "-NoExit", "-Command", "`$Host.UI.RawUI.WindowTitle='Rasa NLU (5005)'; $rasaCmd"

# Wait for Rasa to be ready before launching services that depend on it.
$rasaReady = $false
$deadline = (Get-Date).AddSeconds($RasaStartupTimeoutSec)
Write-Host "Waiting for Rasa on http://localhost:5005/status (timeout: $RasaStartupTimeoutSec sec)..." -ForegroundColor Yellow

while ((Get-Date) -lt $deadline) {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:5005/status" -UseBasicParsing -TimeoutSec 3
        if ($response.StatusCode -eq 200) {
            $rasaReady = $true
            break
        }
    }
    catch {
        # Rasa may still be loading model; keep polling.
    }
    Start-Sleep -Seconds 2
}

if (-not $rasaReady) {
    throw "Rasa did not become ready within $RasaStartupTimeoutSec seconds. Check the Rasa window for errors."
}

Write-Host "Rasa is ready. Launching backend and frontend..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "`$Host.UI.RawUI.WindowTitle='Backend API (5000)'; $backendCmd"
Start-Sleep -Seconds 1
Start-Process powershell -ArgumentList "-NoExit", "-Command", "`$Host.UI.RawUI.WindowTitle='Frontend UI (5173)'; $frontendCmd"

Write-Host "Opened 3 terminal windows:" -ForegroundColor Green
Write-Host "  1) Rasa NLU on port 5005" -ForegroundColor Green
Write-Host "  2) Backend API on port 5000" -ForegroundColor Green
Write-Host "  3) Frontend on port 5173" -ForegroundColor Green
Write-Host "" 
Write-Host "Frontend URL: http://localhost:5173" -ForegroundColor Magenta
