Set-Location "$PSScriptRoot\.."

Write-Host "Starting deployment..." -ForegroundColor Cyan

docker compose config --quiet
if ($LASTEXITCODE -ne 0) { exit 1 }

docker compose up -d --build
if ($LASTEXITCODE -ne 0) { exit 1 }

docker compose ps

Write-Host "Deployment completed." -ForegroundColor Green