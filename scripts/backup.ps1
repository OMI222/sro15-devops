Set-Location "$PSScriptRoot\.."

New-Item -ItemType Directory -Force backups | Out-Null

$timestamp = Get-Date -Format "yyyy-MM-dd_HH-mm-ss"
$file = "backup_$timestamp.dump"

docker compose exec -T db pg_dump -U requests_user -d requests_db -Fc -f /tmp/backup.dump

if ($LASTEXITCODE -ne 0) {
    Write-Host "Backup failed!" -ForegroundColor Red
    exit 1
}

docker compose cp db:/tmp/backup.dump "backups/$file"

if ($LASTEXITCODE -ne 0) {
    exit 1
}

docker compose exec -T db rm /tmp/backup.dump

Write-Host "Backup created: backups/$file" -ForegroundColor Green