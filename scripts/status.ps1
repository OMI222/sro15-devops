Set-Location "$PSScriptRoot\.."

Write-Host "Container status:" -ForegroundColor Cyan
docker compose ps

Write-Host "Resource usage:" -ForegroundColor Cyan
docker stats --no-stream requests-api requests-db

Write-Host "Application logs:" -ForegroundColor Cyan
docker compose logs --tail 20