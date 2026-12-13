# Creates a throwaway Unity project, copies the samples and compiles them.
#   .\samples\install-sample.ps1
#   .\samples\install-sample.ps1 -UnityVersion 6000.6.0f1 -ProjectPath C:\temp\Sample
param(
    [string]$UnityVersion = "6000.6.0f1",
    [string]$ProjectPath = (Join-Path $env:TEMP "UnitySkillSample")
)

$unity = Join-Path ${env:ProgramFiles} "Unity\Hub\Editor\$UnityVersion\Editor\Unity.exe"
if (-not (Test-Path $unity)) {
    throw "Unity $UnityVersion not found at $unity. Pass -UnityVersion with an installed one."
}

$repo = Split-Path $PSScriptRoot -Parent

function Wait-ForFile([string]$path, [int]$seconds, [string]$what) {
    for ($i = 0; $i -lt $seconds; $i += 2) {
        if (Test-Path $path) { return $true }
        Start-Sleep -Seconds 2
    }
    throw "Timed out waiting for $what ($path)."
}

if (-not (Test-Path (Join-Path $ProjectPath "ProjectSettings\ProjectVersion.txt"))) {
    Write-Host "Creating project at $ProjectPath ..."
    & $unity -batchmode -quit -nographics -createProject $ProjectPath -logFile "$env:TEMP\unity-create.log" | Out-Null
    $null = Wait-ForFile (Join-Path $ProjectPath "ProjectSettings\ProjectVersion.txt") 300 "project creation"
}

$scripts = Join-Path $ProjectPath "Assets\Scripts"
$editor = Join-Path $ProjectPath "Assets\Editor\UnityAgentSkills"
$samplesEditor = Join-Path $ProjectPath "Assets\Editor\Samples"
New-Item -ItemType Directory -Force -Path $scripts, $editor, $samplesEditor | Out-Null

Copy-Item (Join-Path $repo "samples\Scripts\*.cs") $scripts -Force
Copy-Item (Join-Path $repo "tools\unity-audits\*.cs") $editor -Force
Copy-Item (Join-Path $repo "tools\unity-audits\*.asmdef") $editor -Force
Copy-Item (Join-Path $repo "samples\Editor\*.cs") $samplesEditor -Force

# The UI audit needs com.unity.ugui; without it the asmdef skips that file.
$manifestPath = Join-Path $ProjectPath "Packages\manifest.json"
$manifest = Get-Content $manifestPath -Raw
$manifestJson = $manifest | ConvertFrom-Json
if (-not $manifestJson.dependencies.PSObject.Properties.Name.Contains('com.unity.ugui')) {
    $manifestJson.dependencies | Add-Member -NotePropertyName 'com.unity.ugui' -NotePropertyValue '2.0.0'
    $serialized = $manifestJson | ConvertTo-Json -Depth 20
    [System.IO.File]::WriteAllText($manifestPath, $serialized, (New-Object System.Text.UTF8Encoding($false)))

    $written = (Get-Content $manifestPath -Raw | ConvertFrom-Json)
    if (-not $written.dependencies.'com.unity.ugui') {
        throw "Could not add com.unity.ugui to manifest.json; the UI audit would be skipped silently."
    }
}

$lock = Join-Path $ProjectPath "Temp\UnityLockfile"
if (Test-Path $lock) { Remove-Item $lock -Force }

$log = Join-Path $env:TEMP "unity-compile.log"
Write-Host "Compiling ..."
& $unity -batchmode -quit -nographics -projectPath $ProjectPath -logFile $log | Out-Null
$null = Wait-ForFile $log 60 "compile log"

for ($i = 0; $i -lt 60; $i++) {
    $content = Get-Content $log -Raw -ErrorAction SilentlyContinue
    if ($content -match "Exiting batchmode|Aborting batchmode") { break }
    Start-Sleep -Seconds 5
}

$errors = Select-String -Path $log -Pattern "error CS"
if ($errors) {
    $errors | ForEach-Object { Write-Host $_.Line -ForegroundColor Red }
    Write-Host "Compilation failed." -ForegroundColor Red
    exit 1
}

Write-Host "Compiled with no errors. Log: $log"
exit 0
