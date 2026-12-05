Set-Location "$PSScriptRoot\.."

Write-Host "Container status:"
docker compose ps

Write-Host "Resource usage:"
docker compose stats --no-stream

Write-Host "Application logs:"
docker compose logs --tail 20