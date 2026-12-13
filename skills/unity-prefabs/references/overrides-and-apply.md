# Overrides, Apply and Revert

Reference for `unity-prefabs`. This is where manual work gets lost, so the rules are strict.

---

## 1. What an override is

A stored difference between an instance and its source asset.

| Kind | Stored as | Example |
|---|---|---|
| Property | `PropertyModification` | `_health = 150`, position, colour |
| Added object | Added child or component | A shield, an extra `BoxCollider` |
| Removed object | Removed child or component | A Variant without the tail |
| Name | `m_Name` modification | `Enemy_Grunt (2)` renamed to `Boss` |

Structural overrides (added/removed objects) are what turn a clean instance into an unmaintainable one.

---

## 2. Listing overrides before touching anything

```csharp
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

static void ReportOverrides(GameObject instanceRoot)
{
    if (!PrefabUtility.HasPrefabInstanceAnyOverrides(instanceRoot, false))
    {
        Debug.Log($"{instanceRoot.name}: no overrides.");
        return;
    }

    List<ObjectOverride> objectOverrides =
        PrefabUtility.GetObjectOverrides(instanceRoot, true);

    foreach (var o in objectOverrides)
        Debug.Log($"Override on {o.instanceObject.name} -> {o.coupledPrefabObject?.name}", o.instanceObject);
}
```

This is the step that precedes any `Apply All`. If the list contains things you did not intend to publish — a position, a name, a temporary collider — stop.

---

## 3. Apply and Revert, exactly

| API | Scope | Goes to |
|---|---|---|
| `PrefabUtility.ApplyPrefabInstance(root, InteractionMode.AutomatedAction)` | Everything | The asset that `root` comes from |
| `PrefabUtility.RevertPrefabInstance(root, InteractionMode.AutomatedAction)` | Everything | Discards all overrides |
| `PrefabUtility.ApplyObjectOverride(obj, assetPath, ...)` | One object | That object's asset |
| `PrefabUtility.RevertObjectOverride(obj, ...)` | One object | Discards overrides on it |

`InteractionMode.AutomatedAction` skips the confirmation dialog. `UserAction` asks. In a script that edits assets, prefer `UserAction` unless the script is fully deterministic.

### Where `Apply All` writes

| Instance of | Writes into | Then affects |
|---|---|---|
| Base Prefab | The base asset | Every instance and every Variant |
| Variant | The Variant asset | Instances of that Variant only |
| Nested child Prefab | That child's asset | Every parent containing it |

The middle row is the safe one. The first and third are project-wide changes disguised as a button.

---

## 4. The position trap

`Apply All` applies **all** property modifications, including the transform of the root.

Sequence that breaks a scene:

1. Instance A is at `(0, 0, 0)` in `Level_01`.
2. Someone moves instance B to `(12, 0, 4)` in `Level_02`.
3. `Apply All` on B.
4. The asset now has position `(12, 0, 4)`, so A moves too.

The position of a Prefab instance is scene data. It should never be applied unless the asset's origin is genuinely wrong.

Prevention: apply property by property, or `Revert` the transform component before applying.

---

## 5. Structural overrides

| Action | On a base instance | On a Variant instance | Verdict |
|---|---|---|---|
| Add a child | Allowed, creates a structural override | Allowed, becomes part of the Variant | Only for Variants |
| Remove a child | Allowed, fragile | Allowed | Only for Variants |
| Add a component | Allowed, fragile | Allowed | Only for Variants |
| Remove a component | Breaks other scripts that expect it | Allowed | Only for Variants |

Why the base instance is fragile: any future change to the base structure can conflict with the exception. Unity will keep both and the result is often a duplicated child or a component that reappears.

Rule: **if the change is structural and permanent, it belongs in a Variant or in the base.**

---

## 6. Nested resolution order

When an instance sits inside another Prefab, an override can be stored at more than one level. The innermost wins:

```
Base asset
  └── Parent Prefab (override here beats the base)
        └── Scene instance (override here beats everything)
```

Practical consequences:

- An override applied on the child asset is inherited by every parent.
- An override applied on the parent instance affects only that parent's instances.
- An override applied on a scene instance affects only that scene.

If a value "does not apply" somewhere, look one level up.

---

## 7. Revert is destructive

`Revert All` deletes every override on the instance, including names and references the designer set by hand. There is no confirmation beyond the dialog and no undo entry for a whole-instance revert beyond `Ctrl+Z` within the same session.

Before reverting, list the overrides (section 2) and confirm the user knows which manual work disappears.

---

## 8. Registering changes written by code

When a script modifies a component on a Prefab instance, Unity does not always record the result as an override. Do it explicitly:

```csharp
using UnityEditor;
using UnityEngine;

static void SetInstanceValue(MyComponent component, float value)
{
    Undo.RecordObject(component, "Set value");
    component.value = value;
    PrefabUtility.RecordPrefabInstancePropertyModifications(component);
    EditorUtility.SetDirty(component);
}
```

`RecordPrefabInstancePropertyModifications` tells the Prefab system that the current state is a deliberate override. Without it the change can disappear on `Revert`, fail to appear in the override list, or not survive a save.
