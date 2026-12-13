# Sample Unity project

Scripts from the skills, compiled against a real Unity install.

## Version

| | |
|---|---|
| Unity | **6000.6.0f1** |
| Packages added | `com.unity.ugui` 2.0.0 (the UI audit needs it) |

The project is not committed: it is generated in a temp folder so the repository
stays small and reviewable. Reproduce it in one command:

```powershell
# Create a throwaway project
& "$env:ProgramFiles\Unity\Hub\Editor\6000.6.0f1\Editor\Unity.exe" `
  -batchmode -quit -nographics -createProject "$env:TEMP\UnitySkillSample" -logFile create.log

# Copy the scripts and audits
Copy-Item .\samples\Scripts\*.cs "$env:TEMP\UnitySkillSample\Assets\Scripts\" -Force
Copy-Item .\tools\unity-audits\* "$env:TEMP\UnitySkillSample\Assets\Editor\UnityAgentSkills\" -Force

# Compile
& "$env:ProgramFiles\Unity\Hub\Editor\6000.6.0f1\Editor\Unity.exe" `
  -batchmode -quit -nographics -projectPath "$env:TEMP\UnitySkillSample" -logFile compile.log

Select-String compile.log -Pattern "error CS"   # must be empty
```

## What compiles

| File | From |
|---|---|
| `Scripts/PlayerMotor.cs` | `unity-physics-movement` — character movement |
| `Scripts/SfxPool.cs` | `unity-audio` — pooled one-shots |
| `Scripts/SpawnPoint.cs` | `unity-worldbuilding` — spawn marker with gizmos |
| `Scripts/SafeAreaFitter.cs` | `unity-ui-ugui` — safe area |
| `Scripts/SceneLoader.cs` | `unity-scene-loading` — additive loading |
| `tools/unity-audits/*.cs` | the four audit scripts |

## What the compile caught

- **`UIAudit.cs` did not compile without `com.unity.ugui`.** Fixed with an
  assembly definition that sets `UGUI_PRESENT` only when the package exists, so the
  audit folder compiles in any project.

That is the whole point of this folder: a snippet that looks right and does not
compile is worse than no snippet.

## What is not compiled

Snippets in `Editor/` recipes, shader snippets and code that depends on
project-specific types (`HealthSettings`, `WeaponDefinition`, …) stay illustrative.
They are marked as such where they appear.

## Adding a snippet

1. Put a self-contained version in `samples/Scripts/`.
2. Run the commands above.
3. If it needs a package, either add it or guard it behind a version define.
