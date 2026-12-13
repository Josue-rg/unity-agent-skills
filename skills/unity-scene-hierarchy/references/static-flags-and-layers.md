# Static flags, Layers and Tags

Reference for `unity-scene-hierarchy`. Everything here is **project configuration**: it affects every scene and does not appear in a single scene's diff.

---

## 1. Static flags, one by one

`Static` is not a single switch. Each flag enables a different system.

| Flag | What it enables | Cost | Enable if… |
|---|---|---|---|
| `BatchingStatic` | Combines meshes into one draw call | Extra build memory | The mesh never moves and shares a material |
| `ContributeGI` | Contributes to and receives baked light (lightmaps, light probes) | Bake time | It must be affected by baked lights |
| `OccluderStatic` | Can hide other objects (occlusion) | Occlusion memory and CPU | It is large, opaque geometry |
| `OccludeeStatic` | Can be hidden | Occlusion memory | It is small or medium visible geometry |
| `NavigationStatic` | Baked into the NavMesh | NavMesh bake time | Agents walk on or around it |
| `OffMeshLinkGeneration` | Generates automatic links between surfaces | NavMesh bake | There are navigable jumps or drops |
| `ReflectionProbeStatic` | Appears in baked reflection probes | Cubemap memory | It reflects in probe-lit surfaces |

**Never enable static flags on anything that moves, rotates, scales, or is enabled/disabled at runtime.** The result is ghost geometry: the bake includes it where it was, then it moves.

Naming history: `LightmapStatic` → `ContributeGI` (Unity 2019.2+). If you see `LightmapStatic` in an example, it is outdated.

---

## 2. Setting flags from code

```csharp
using UnityEditor;
using UnityEngine;

static void MarkStatic(GameObject go)
{
    GameObjectUtility.SetStaticEditorFlags(go,
        StaticEditorFlags.BatchingStatic |
        StaticEditorFlags.ContributeGI |
        StaticEditorFlags.OccludeeStatic);

    EditorUtility.SetDirty(go);
}
```

Reading what is already set:

```csharp
var flags = GameObjectUtility.GetStaticEditorFlags(go);
bool bakes = (flags & StaticEditorFlags.ContributeGI) != 0;
```

On a Prefab instance, changing flags creates an **override**. If the change must apply to every instance, do it in Prefab Mode.

---

## 3. Layers

### When to create one

Only if it meets at least one condition:

- It needs different collisions than everything else.
- A raycast must ignore it.
- A camera must see or hide it.
- A trigger must only react to it.

If it meets none, it is not a Layer, it is a component.

### Constraints

- Indices `0–7` are reserved by Unity. User Layers start at `8`.
- 32 Layers total. They run out fast: plan them.
- The `Default` Layer on a new object is almost always a classification mistake.

### Naming convention

| Prefix | Use | Example |
|---|---|---|
| `Player_` | Player entities | `Player_Hitbox` |
| `Enemy_` | Enemy entities | `Enemy_Hitbox` |
| `World_` | Geometry | `World_Static` |
| `FX_` | Effects, particles | `FX_Transparent` |
| `UI_` | Interface | `UI_Overlay` |

---

## 4. Collision matrix

Lives in `Project Settings → Physics` (3D) and `Physics 2D`. It defines which Layers collide with which.

- It is global: one change affects every scene.
- Removing a collision silently breaks existing triggers.
- `Physics.IgnoreLayerCollision(a, b, true)` at runtime does **not** persist: it only applies to that session. Never use it as configuration.

If you change the matrix, report the exact Layer pair and the reason:

```
Collision matrix: Player_Hitbox × Player_Hitbox disabled (prevent player self-collision)
```

---

## 5. Tags

### Rules

- A Tag is a single, point identifier: `Player`, `MainCamera`, `Respawn`.
- Never for categories (`Enemy`, `Weapon`) or states (`IsDead`).
- Renaming a Tag breaks references in code and scenes. Adding is cheap; removing is expensive.
- `CompareTag("X")` is faster than `gameObject.tag == "X"`.

### Creating a Tag from code

```csharp
using UnityEditor;
using UnityEngine;

static void AddTag(string tag)
{
    var asset = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset")[0];
    var so = new SerializedObject(asset);
    var tags = so.FindProperty("tags");

    for (int i = 0; i < tags.arraySize; i++)
        if (tags.GetArrayElementAtIndex(i).stringValue == tag) return;

    tags.InsertArrayElementAtIndex(tags.arraySize);
    tags.GetArrayElementAtIndex(tags.arraySize - 1).stringValue = tag;
    so.ApplyModifiedProperties();
}
```

### Creating a Layer from code

```csharp
static void AddLayer(string layer)
{
    var asset = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset")[0];
    var so = new SerializedObject(asset);
    var layers = so.FindProperty("layers");

    for (int i = 8; i < layers.arraySize; i++)
    {
        var sp = layers.GetArrayElementAtIndex(i);
        if (!string.IsNullOrEmpty(sp.stringValue)) continue;

        sp.stringValue = layer;
        so.ApplyModifiedProperties();
        return;
    }

    Debug.LogError("No free Layers left (maximum 32).");
}
```

---

## 6. Assigning Tag and Layer

```csharp
go.tag = "Player";                              // the Tag must exist first
go.layer = LayerMask.NameToLayer("Player_Hitbox");
```

`LayerMask.NameToLayer` returns `-1` when the Layer does not exist. **Check the `-1`**: assigning `-1` throws or leaves the object on an invalid Layer.

```csharp
int layer = LayerMask.NameToLayer("Player_Hitbox");
if (layer < 0) { Debug.LogError("Layer Player_Hitbox does not exist"); return; }
go.layer = layer;
```

---

## 7. Checklist

- [ ] Every new Layer has a physics, raycast or culling reason.
- [ ] Free indices remain before adding more Layers.
- [ ] The collision matrix was reviewed after adding or removing Layers.
- [ ] No new Tag duplicates a category that a component already solves.
- [ ] Static flags only sit on objects that never move.
