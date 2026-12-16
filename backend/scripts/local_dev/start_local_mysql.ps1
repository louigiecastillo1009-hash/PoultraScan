# Runs an ISOLATED MySQL for local testing in THIS terminal (keep it open; Ctrl+C stops it).
#   127.0.0.1:3307, data in backend/research_local/local_mysql/data (git-ignored), database "poultryscan_local".
# It never touches the remote database named in backend/.env. Root has an empty password and is reachable from this machine only.
$ErrorActionPreference = "Stop"
$backend = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$mysql = (Get-ChildItem "C:\laragon\bin\mysql" -Directory | Sort-Object Name -Descending | Select-Object -First 1).FullName
$data = Join-Path $backend "research_local\local_mysql\data"
if (-not (Test-Path (Join-Path $data "mysql"))) {
  & "$mysql\bin\mysqld.exe" --no-defaults --initialize-insecure --basedir="$mysql" --datadir="$data" --console | Out-Null
}
& "$mysql\bin\mysqld.exe" --no-defaults --basedir="$mysql" --datadir="$data" --port=3307 --bind-address=127.0.0.1 --mysqlx=OFF --console
