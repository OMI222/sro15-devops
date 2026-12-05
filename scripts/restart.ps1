Set-Location "$PSScriptRoot\.."

Write-Host "Restarting infrastructure..." -ForegroundColor Cyan

docker compose restart
docker compose ps