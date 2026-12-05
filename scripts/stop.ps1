Set-Location "$PSScriptRoot\.."

Write-Host "Stopping infrastructure..." -ForegroundColor Yellow

docker compose down