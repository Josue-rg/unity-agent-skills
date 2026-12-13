# Unity audit scripts

Read-only Editor checks for the mechanical parts of each skill's verification
checklist. They report in the Console and **never modify the project**.

## Install

Copy this folder into your project:

```
Assets/Editor/UnityAgentSkills/
├── HierarchyAudit.cs
├── PrefabAudit.cs
├── LayersAudit.cs
└── UIAudit.cs
```

Any folder named `Editor` keeps them out of the build. The `.asmdef` sets `UGUI_PRESENT` only when `com.unity.ugui` exists, so `UIAudit.cs` compiles in projects without uGUI instead of breaking the build.

## Menus

| Menu | Audits | Used by |
|---|---|---|
| `Tools > Audit > Hierarchy` | Loose root objects, non-uniform parent scale, generated names, static flags on dynamic bodies | `unity-scene-hierarchy` |
| `Tools > Audit > Prefabs` | Missing scripts, missing Prefab assets, nesting deeper than 2 | `unity-prefabs` |
| `Tools > Audit > Selected Prefab Root Transform` | Root position, rotation and scale of the selected Prefab | `unity-prefabs` |
| `Tools > Audit > Layers` | User layer count, duplicates, the reserved index 31 | `unity-tags-layers` |
| `Tools > Audit > UI` | EventSystem count, Canvases without a scaler, decorative Raycast Targets | `unity-ui-ugui` |

## Rules

- Reports only: no `Undo`, no writes, no asset changes. Run them on any scene.
- They run against the **active scene** (Unity's `SceneManager.GetActiveScene`), so
  with additive loading set the level active first.
- `Prefabs` walks `GetComponentsInChildren<MonoBehaviour>(true)` to catch missing
  scripts, which appear as `null` entries.
- `UI` counts `EventSystem` objects across the loaded scenes, which is how the
  duplicate-singleton bug shows up.

## Heuristics that are deliberately lenient

| Check | Behaviour |
|---|---|
| Free layers | Counted in the header only. A project with free slots logs "Nothing to report" |
| `CanvasScaler` | Only required on **root** canvases. Nested canvases usually inherit the scaler |
| Raycast Target | Reported as a review hint, not an issue: a modal backdrop is supposed to block clicks |
| Generated names | `(1)`, `(Clone)` and ` Copy` are flagged; other naming conventions are project-specific |
| Static flags on dynamic bodies | Only when the object has a non-kinematic `Rigidbody` |

The audits are a smoke test for structure, not a style linter. A clean run means the
mechanical checklist passed, not that the work is correct.
