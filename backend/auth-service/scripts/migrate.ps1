# Apply all pending Aerich migrations (Windows / PowerShell).
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
$env:PYTHONPATH = if ($env:PYTHONPATH) { $env:PYTHONPATH } else { "." }

Write-Host "==> Upgrading auth_db schema..."
aerich upgrade
Write-Host "==> Migration upgrade complete."
