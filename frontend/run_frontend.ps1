<#
.SYNOPSIS
    Starts the KYCC Streamlit Frontend
.DESCRIPTION
    This script installs dependencies (if needed) and launches the Streamlit frontend
#>

param(
    [switch]$SkipInstall
)

$ErrorActionPreference = "Stop"
$FrontendPath = $PSScriptRoot

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "   KYCC Streamlit Frontend Launcher   " -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Change to frontend directory
Set-Location $FrontendPath
Write-Host "Working directory: $FrontendPath" -ForegroundColor Gray

# Find Python executable
$pythonCmd = $null

# Try common Python paths
$pythonPaths = @(
    "python",
    "python3",
    "$env:LOCALAPPDATA\Python\bin\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe"
)

foreach ($path in $pythonPaths) {
    try {
        $null = & $path --version 2>$null
        if ($LASTEXITCODE -eq 0) {
            $pythonCmd = $path
            break
        }
    } catch {
        continue
    }
}

if (-not $pythonCmd) {
    Write-Host "ERROR: Python not found. Please install Python 3.11+" -ForegroundColor Red
    exit 1
}

Write-Host "Using Python: $pythonCmd" -ForegroundColor Green

# Install dependencies if not skipping
if (-not $SkipInstall) {
    Write-Host ""
    Write-Host "Installing dependencies..." -ForegroundColor Yellow
    & $pythonCmd -m pip install -q streamlit requests pandas plotly networkx pyvis streamlit-agraph python-dotenv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Warning: Some packages may not have installed correctly" -ForegroundColor Yellow
    }
}

# Check if backend is running
Write-Host ""
Write-Host "Checking backend status..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -TimeoutSec 3 -ErrorAction SilentlyContinue
    Write-Host "Backend is running" -ForegroundColor Green
} catch {
    Write-Host "WARNING: Backend does not appear to be running on port 8000" -ForegroundColor Yellow
    Write-Host "Start the backend first for full functionality" -ForegroundColor Yellow
}

# Start Streamlit
Write-Host ""
Write-Host "Starting Streamlit frontend..." -ForegroundColor Cyan
Write-Host "The app will open in your browser at http://localhost:8501" -ForegroundColor Gray
Write-Host ""

& $pythonCmd -m streamlit run app.py --server.port 8501
