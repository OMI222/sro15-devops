Set-Location "$PSScriptRoot\.."

$backup = Get-ChildItem backups -Filter "*.dump" |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1

if (-not $backup) {
    Write-Host "Backup not found!" -ForegroundColor Red
    exit 1
}

docker compose cp "$($backup.FullName)" db:/tmp/restore.dump

if ($LASTEXITCODE -ne 0) { exit 1 }

docker compose exec -T db dropdb -U requests_user --if-exists requests_restore

if ($LASTEXITCODE -ne 0) { exit 1 }

docker compose exec -T db createdb -U requests_user requests_restore

if ($LASTEXITCODE -ne 0) { exit 1 }

docker compose exec -T db pg_restore -U requests_user -d requests_restore --exit-on-error /tmp/restore.dump

if ($LASTEXITCODE -ne 0) { exit 1 }

docker compose exec -T db rm /tmp/restore.dump

Write-Host "Database restored successfully!" -ForegroundColor Green