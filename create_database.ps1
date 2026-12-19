# One-time setup: creates the expensedb database and the expenses table.
# You will be asked for the postgres superuser password (the one set in the PostgreSQL installer).
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$psql = 'C:\Program Files\PostgreSQL\18\bin\psql.exe'

& $psql -U postgres -h localhost -p 5432 -d postgres -f (Join-Path $here 'data\create_expensedb.sql')
if ($LASTEXITCODE -eq 0) { Write-Host "`nexpensedb is ready." -ForegroundColor Green }
else { Write-Host "`nSetup failed (exit $LASTEXITCODE)." -ForegroundColor Red }
