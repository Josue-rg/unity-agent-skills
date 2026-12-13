# Sample Unity project

Scripts from the skills, compiled against a real Unity install.

## Version and packages

| | |
|---|---|
| Unity | **6000.6.0f1** (a Unity 6 / 6000.x editor; tested on this exact version) |
| Added package | `com.unity.ugui` 2.0.0 — needed by the UI audit |
| Input | legacy Input Manager for `PlayerMotor`; the code is guarded, see below |

The project is not committed: it is generated in a temp folder so the repository
stays small. Reproduce it with one script:

```powershell
.\samples\install-sample.ps1
# or
.\samples\install-sample.ps1 -UnityVersion 6000.6.0f1 -ProjectPath C:\temp\UnitySkillSample
```

The script creates the project if it is missing, creates the destination folders,
copies the samples and the audits, adds `com.unity.ugui` when absent (and fails if it cannot), and compiles
in batch mode. It exits non-zero on `error CS`.

## What compiles

| File | From |
|---|---|
| `Scripts/PlayerMotor.cs` | `unity-physics-movement` — character movement |
| `Scripts/SfxPool.cs` | `unity-audio` — pooled one-shots |
| `Scripts/SpawnPoint.cs` | `unity-worldbuilding` — spawn marker with gizmos |
| `Scripts/SafeAreaFitter.cs` | `unity-ui-ugui` — safe area |
| `Scripts/SceneLoader.cs` | `unity-scene-loading` — additive loading with failure paths |
| `Editor/PrefabOverrideReport.cs` | `unity-prefabs` — listing overrides before Apply All |
| `tools/unity-audits/*.cs` | the four audit scripts |

## What the compile caught

- **`UIAudit.cs` did not compile without `com.unity.ugui`.** Fixed with an asmdef
  that sets `UGUI_PRESENT` only when the package exists.
- **The Prefab override recipe used an API in the wrong way.** The verified form
  (`GetPropertyModifications` with one argument, null-checked, default overrides
  filtered) now lives in both the skill and `Editor/PrefabOverrideReport.cs`.

That is the point of this folder: a snippet that looks right and does not compile
is worse than no snippet.

## Input backends

`PlayerMotor` reads input behind `#if ENABLE_LEGACY_INPUT_MANAGER`, so it compiles
in any project. On a project that only uses the new Input System, the movement is
fed zero input; wire an `InputAction` where the guard is.

## What is not compiled

Editor recipes that depend on project-specific types (`HealthSettings`,
`WeaponDefinition`, …), shader snippets and pseudo-code stay illustrative. They are
marked as such where they appear.

## Adding a snippet

1. Put a self-contained version in `samples/Scripts/` (or `samples/Editor/`).
2. Run `install-sample.ps1`.
3. If it needs a package, add it in the script or guard it behind a version define.
