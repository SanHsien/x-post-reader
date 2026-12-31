#requires -Version 7.0
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $repoRoot

function Invoke-Step {
    param([Parameter(Mandatory)][string]$Label, [Parameter(Mandatory)][scriptblock]$Body)
    Write-Host "==> $Label"
    & $Body
    if ($LASTEXITCODE -ne 0) { throw "$Label failed with exit code $LASTEXITCODE" }
}

Invoke-Step 'Fork and unit tests' { python -m unittest discover -s tests_fork -v }
Invoke-Step 'Maintenance links' { python tools/check_links.py }
Invoke-Step 'Divergence registry' { python tools/check_divergence.py }
Invoke-Step 'CLI help smoke' { python scripts/xpost.py --help }

Write-Host 'DEV CHECK PASSED' -ForegroundColor Green
