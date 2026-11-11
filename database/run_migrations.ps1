<#
.SYNOPSIS
    Apply Mentora migrations in filename order with ON_ERROR_STOP.
.EXAMPLE
    .\database\run_migrations.ps1 -DatabaseUrl "postgresql://postgres:pw@127.0.0.1:5432/postgres"
.EXAMPLE
    $env:SUPABASE_DB_URL = "postgresql://postgres..."; .\database\run_migrations.ps1
#>
[CmdletBinding()]
param(
    [string]$DatabaseUrl = $env:DATABASE_URL
)

$ErrorActionPreference = "Stop"
$migrationsDir = Join-Path $PSScriptRoot "migrations"
$files = Get-ChildItem -Path $migrationsDir -Filter *.sql | Sort-Object Name

if (-not $files) {
    throw "No migration files found in $migrationsDir"
}
if (-not $DatabaseUrl) {
    throw "Provide -DatabaseUrl or set DATABASE_URL."
}
if (-not (Get-Command psql -ErrorAction SilentlyContinue)) {
    throw "psql was not found on PATH. Install PostgreSQL 16 client tools."
}

foreach ($file in $files) {
    Write-Host "Applying $($file.Name) ..."
    & psql $DatabaseUrl -v ON_ERROR_STOP=1 --no-psqlrc -q -f $file.FullName
    if ($LASTEXITCODE -ne 0) {
        throw "Migration failed: $($file.Name) (exit code $LASTEXITCODE)"
    }
}

Write-Host "Applied $($files.Count) migration file(s) with zero errors."
