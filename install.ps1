# Installs every skill into an agent's skills folder.
#   .\install.ps1                          -> ~/.claude/skills
#   .\install.ps1 -Target C:\path\to\skills
param(
    [string]$Target = (Join-Path $env:USERPROFILE ".claude\skills")
)

$source = Join-Path $PSScriptRoot "skills"
if (-not (Test-Path $source)) {
    Write-Error "skills/ not found next to install.ps1"
    exit 1
}

New-Item -ItemType Directory -Force -Path $Target | Out-Null

$installed = 0
Get-ChildItem $source -Directory | ForEach-Object {
    Copy-Item -Recurse -Force $_.FullName $Target
    $installed++
}

Write-Host "Installed $installed skills into $Target"
