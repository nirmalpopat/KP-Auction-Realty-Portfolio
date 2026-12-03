# ==============================================================================
# KP Auction Realty - Daily Instagram Automation Runner (PowerShell)
# Publishes top verified upcoming auction properties to Instagram.
# Can be scheduled in Windows Task Scheduler or run on demand.
# ==============================================================================

param (
    [int]$Limit = 5,
    [switch]$DryRun,
    [switch]$Force
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendDir = Join-Path $ScriptDir "..\backend"

Set-Location $BackendDir

$ArgsList = @("manage.py", "post_daily_instagram", "--limit", $Limit)
if ($DryRun) { $ArgsList += "--dry-run" }
if ($Force) { $ArgsList += "--force" }

Write-Host "🚀 [KP Instagram Automation] Running: python $($ArgsList -join ' ')" -ForegroundColor Cyan
python @ArgsList
