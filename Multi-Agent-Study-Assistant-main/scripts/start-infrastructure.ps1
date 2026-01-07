# Multi-Agent Study Assistant - Infrastructure Startup Script
# PowerShell script for Windows

param(
    [switch]$Build,
    [switch]$Detach,
    [switch]$Logs,
    [switch]$Stop,
    [switch]$Restart,
    [switch]$Status
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)

function Write-Header {
    param([string]$Message)
    Write-Host ""
    Write-Host "=" * 60 -ForegroundColor Cyan
    Write-Host $Message -ForegroundColor Yellow
    Write-Host "=" * 60 -ForegroundColor Cyan
    Write-Host ""
}

function Test-DockerRunning {
    try {
        docker info | Out-Null
        return $true
    }
    catch {
        return $false
    }
}

function Start-Infrastructure {
    Write-Header "Starting Multi-Agent Study Assistant Infrastructure"

    # Check Docker
    if (-not (Test-DockerRunning)) {
        Write-Host "ERROR: Docker is not running. Please start Docker Desktop first." -ForegroundColor Red
        exit 1
    }

    # Check .env file
    $envFile = Join-Path $ProjectRoot ".env"
    if (-not (Test-Path $envFile)) {
        Write-Host "WARNING: .env file not found. Copying from .env.example..." -ForegroundColor Yellow
        $envExample = Join-Path $ProjectRoot ".env.example"
        if (Test-Path $envExample) {
            Copy-Item $envExample $envFile
            Write-Host "Created .env file. Please update it with your API keys." -ForegroundColor Yellow
        }
        else {
            Write-Host "ERROR: .env.example not found!" -ForegroundColor Red
            exit 1
        }
    }

    # Build if requested
    $composeArgs = @("up")
    if ($Build) {
        $composeArgs += "--build"
    }
    if ($Detach) {
        $composeArgs += "-d"
    }

    Write-Host "Starting Docker Compose..." -ForegroundColor Green
    Push-Location $ProjectRoot
    try {
        & docker-compose @composeArgs
    }
    finally {
        Pop-Location
    }
}

function Stop-Infrastructure {
    Write-Header "Stopping Infrastructure"
    Push-Location $ProjectRoot
    try {
        & docker-compose down
    }
    finally {
        Pop-Location
    }
}

function Show-Logs {
    Write-Header "Showing Logs"
    Push-Location $ProjectRoot
    try {
        & docker-compose logs -f
    }
    finally {
        Pop-Location
    }
}

function Show-Status {
    Write-Header "Infrastructure Status"
    Push-Location $ProjectRoot
    try {
        & docker-compose ps
    }
    finally {
        Pop-Location
    }

    Write-Host ""
    Write-Host "Service URLs:" -ForegroundColor Cyan
    Write-Host "  - Streamlit App: http://localhost:8501" -ForegroundColor White
    Write-Host "  - n8n Workflow:  http://localhost:5678" -ForegroundColor White
    Write-Host "  - ChromaDB API:  http://localhost:8000" -ForegroundColor White
}

function Restart-Infrastructure {
    Stop-Infrastructure
    Start-Sleep -Seconds 2
    Start-Infrastructure
}

# Main execution
if ($Stop) {
    Stop-Infrastructure
}
elseif ($Logs) {
    Show-Logs
}
elseif ($Status) {
    Show-Status
}
elseif ($Restart) {
    Restart-Infrastructure
}
else {
    Start-Infrastructure
    if ($Detach) {
        Write-Host ""
        Write-Host "Infrastructure started in background." -ForegroundColor Green
        Show-Status
    }
}
