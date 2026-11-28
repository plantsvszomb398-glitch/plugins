# Steam Studio Library Hub - build and install
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Get-Command bun -ErrorAction SilentlyContinue)) {
    Write-Host "Installing Bun..."
    Invoke-RestMethod "https://bun.sh/install.ps1" | Invoke-Expression
    $bunDir = Join-Path $env:USERPROFILE ".bun\bin"
    if (Test-Path $bunDir) { $env:Path = "$bunDir;$env:Path" }
}
if (-not (Get-Command bun -ErrorAction SilentlyContinue)) {
    throw "Bun was not found after installation. Open a new PowerShell window and run this script again."
}

Write-Host "Installing plugin dependencies..."
bun install
if ($LASTEXITCODE -ne 0) { throw "bun install failed." }

Write-Host "Building and installing Steam Studio Library Hub..."
bun run build
if ($LASTEXITCODE -ne 0) { throw "Plugin build failed." }

Write-Host "Build/install command completed."
