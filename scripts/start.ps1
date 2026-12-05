Set-Location "$PSScriptRoot\.."

Write-Host "Starting infrastructure..." -ForegroundColor Cyan

docker compose up -d --build

if ($LASTEXITCODE -ne 0) {
    exit 1
}

docker compose ps