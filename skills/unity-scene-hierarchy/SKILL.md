---
name: unity-scene-hierarchy
description: Organizes Unity scenes, Hierarchy containers, parent/child transforms, static flags, Tags, Layers, Prefabs and Prefab Variants so the result stays clean and hand-editable in the Editor. Use when creating or restructuring a scene, cleaning up a messy Hierarchy, choosing between a base Prefab, a Prefab Variant or a plain scene object, or adjusting Tags, Layers, the collision matrix or static flags.
---

# Scenes, Hierarchy and Prefabs

## Purpose

Leave scenes and Prefabs that another person can open, understand and adjust without reading a script: containers that mean something, predictable transforms, controlled overrides and correct static state.

One rule outranks all others: **if it cannot be edited by hand in the Inspector, it is built wrong.** A system generated in `Awake()` is harder to debug than one assembled in the scene, even if it saves hierarchy.

## When this applies

- Creating a new scene, or restructuring an existing one.
- Cleaning a Hierarchy with loose objects, duplicated names or meaningless containers.
- Deciding whether something belongs in the scene, as a Prefab, or as a Prefab Variant.
- Adjusting Tags, Layers, the collision matrix or static flags.
- Preparing objects so someone else can edit them later.

## When it does not apply

| If the job is… | Use |
|---|---|
| Moving folders or files in the Project | `unity-project-structure` |
| Materials, textures, model import settings | `unity-asset-pipeline` |
| Gameplay logic inside a component | `unity-code-style` |
| Designing an `EditorWindow` or a `PropertyDrawer` | `unity-editor-scripting` |

## The key decision: scene object, Prefab or Variant

| The object… | Correct form | Why |
|---|---|---|
| Repeats across scenes, or several times in one | **Prefab** | Single source of truth |
| Already exists as a Prefab and only a value or a child changes | **Prefab Variant** | Inherits from the base without duplicating it |
| Is unique to this scene (lights, spawn points, level triggers) | **Scene object** | A Prefab here only adds indirection |
| Is two copies that live only here | Copy in the scene | Prefab only if it gets reused |
| Is configuration without a transform (stats, tables, dialogue) | **ScriptableObject** | Needs no hierarchy |

Hard rule: **do not turn something into a Prefab "just in case"**. A Prefab with a single instance and no overrides is dead indirection.

Nesting rule: **at most 2 levels** of Prefab inside Prefab. Beyond that, overrides stop being readable and nobody knows where a value comes from.

## Default layout

Gameplay scene:

```
── ENVIRONMENT ────────  static geometry, lights, NavMesh
── DYNAMIC ────────────  props that move, physics, effects
── GAMEPLAY ───────────  Spawns, Interactables, Triggers, Enemies
── SYSTEMS ────────────  GameManager / AudioManager (only without a Bootstrap scene)
── UI ─────────────────  Canvas, EventSystem
── POST ───────────────  post-processing volume, reflection probes
```

Bootstrap scene, loaded once, with its managers marked `DontDestroyOnLoad`:

```
── MANAGERS ───────────  GameManager, AudioManager, SaveManager
── PERSISTENT UI ──────  pause, fade, notifications canvases
```

Naming rules: descriptive names in `Title Case`, or `UPPERCASE` for containers. **Never** suffixes like `(1)`, `New`, `Copy`, `GameObject`. An `Enemy (3)` in the Hierarchy is a naming bug, not a detail.

Full templates, scene by scene: `references/scene-templates.md`.

## Hierarchy rules

1. **Nothing loose at the root** except the setup container. If an object sits at the root, someone failed to decide where it belongs.
2. **Reset the transform when parenting**: `localPosition = (0,0,0)`, `localRotation = identity`, `localScale = (1,1,1)`. Exception: when the local offset is part of the design (a grip, a sight).
3. **Never non-uniform scale on a parent.** It skews children, colliders and normals. Scale the mesh, not the container.
4. **Containers at the origin, no scale, no rotation.** A rotated container is a trap for the next person.
5. **Static and dynamic objects in separate containers.** What moves cannot share a parent with what gets baked.
6. **One parent, one reason.** If you cannot name why a container exists, it should not.
7. **Maximum depth 4–5 levels.** Beyond that nobody finds anything, in the Project or the Hierarchy.
8. **Do not build hierarchy from code** (`Instantiate` in `Awake`, `new GameObject`) when the structure is fixed. It hides the design and breaks hand editing.

## Tags

| Use a Tag for… | Do not use a Tag for… |
|---|---|
| Point identifiers: `Player`, `MainCamera`, `Respawn` | Categories: `Enemy`, `Weapon`, `Interactable` |
| Rare, unique lookups (`CompareTag` in one place) | States: `IsDead`, `IsOpen` |
| APIs that require one | Factions, types, anything that grows |

For categories and states, use **components, interfaces or ScriptableObjects**. A new Tag is debt: it cannot be renamed without breaking references in code.

## Layers

Layers are for **physics, raycasts and culling**. Nothing else.

| A new Layer is justified if… | Example |
|---|---|
| It needs different collisions than everything else | `PlayerHitbox`, `EnemyHitbox` |
| A raycast must ignore it | `IgnoreRaycast`, `Water` |
| A camera must see or hide it | `MinimapOnly` |
| A trigger must only react to certain objects | `Interactable` |

If you add a Layer or change the **collision matrix**, say so explicitly in the delivery: it is project configuration, it affects every scene, and it does not show up in the scene diff.

## Static flags

Marking everything `Static` "so it optimizes" is a frequent and expensive mistake. Every flag has a cost and a condition.

| Flag | Enable only if… |
|---|---|
| `BatchingStatic` | The mesh never moves and shares a material with others (costs extra memory) |
| `ContributeGI` | It must contribute to or receive baked lighting |
| `OccluderStatic` | It is large geometry that hides other objects (occlusion) |
| `OccludeeStatic` | It can be hidden by occluders |
| `NavigationStatic` | It must be baked into the NavMesh |
| `OffMeshLinkGeneration` | It must generate automatic NavMesh links |
| `ReflectionProbeStatic` | It must appear in baked reflection probes |

An object that moves **cannot** carry static flags: the result is ghost geometry in the bake. `LightmapStatic` no longer exists as such; its current equivalent is `ContributeGI`.

Per-flag detail and how to set them from code: `references/static-flags-and-layers.md`.

## Prefabs and overrides

A **base Prefab** is created from scratch. A **Prefab Variant** is created from an instance of another Prefab and keeps the inheritance.

**Where you edit, and what it implies:**

| You edit… | It affects… | Risk |
|---|---|---|
| Prefab Mode (double-click the asset) | Every instance | None; this is the correct place for structural changes |
| An instance in the scene | Only that instance | Creates a local override that `Revert` discards |
| A Prefab Variant | Instances of the Variant | The base stays untouched |

Rules:

1. **Structural changes → Prefab Mode.** Never "fix this instance and then apply".
2. **Overrides for per-instance values only**: position, unique references, one different colour. If the override is structural, it belongs in the Prefab.
3. **`Apply` pushes instance changes into the asset** and affects every instance. `Revert` discards them. Before `Apply`, confirm you are not overwriting a deliberate override on another instance.
4. **Always report the level of the change**: base Prefab, Variant, scene override, or plain scene object.

Full decision tree, `Apply`/`Revert` semantics and `PrefabUtility` recipes: `references/prefabs-and-overrides.md`.

## Safe editing from Editor scripts

When you modify scenes or Prefabs from code:

- `Undo.RegisterCreatedObjectUndo` / `Undo.RecordObject` on every change, or the user loses `Ctrl+Z`.
- `PrefabUtility.InstantiatePrefab` instead of `Object.Instantiate`, to keep the link to the asset.
- `PrefabUtility.EditPrefabContentsScope` to edit Prefabs without opening them by hand.
- `EditorSceneManager.MarkSceneDirty` and save the scene when done.
- **Never leave temporary objects** in the scene: if you created a helper, delete it in the same block.

Ready-to-paste recipes: `references/editor-api.md`.

## Verification before delivery

Read the resulting hierarchy and check:

- [ ] No loose objects at the root outside the setup container.
- [ ] No names containing `(1)`, `Copy`, `New`, `GameObject`.
- [ ] No parent container has non-uniform scale or rotation.
- [ ] Newly parented children have a reset local transform.
- [ ] Static and dynamic objects live in separate containers.
- [ ] Every Prefab instance is **connected** (not broken, no missing asset).
- [ ] No Prefabs nested deeper than 2 levels.
- [ ] Moving objects carry no static flags.
- [ ] The scene is saved and free of temporary objects.

## Delivery

Short, verifiable summary, always in this order:

1. **What was created or changed**: containers, GameObjects, Prefabs, Variants.
2. **Project settings touched**: Tags, Layers, collision matrix, static flags. If nothing was touched, say so.
3. **Where each change lives**: base Prefab, Variant, scene override or plain scene object.
4. **What is left pending** for manual editing (for example: "assign the `Canvas` reference in the Inspector").

## Anti-patterns

| Anti-pattern | Why it hurts | Do this instead |
|---|---|---|
| Everything at the root | Impossible to tell what belongs to what | One container per function |
| `--- SEPARATOR ---` objects with logic | Clutter in the Hierarchy and in the build | Real containers, empty, with no components |
| Scaling the parent to "make it bigger" | Skews children, colliders and normals | Scale the mesh, or adjust each child |
| Instantiating Prefabs and editing them in the scene | Invisible overrides that get lost | Prefab Mode or a Prefab Variant |
| Marking everything `Static` | Batching memory, broken bakes | Flag by flag, justified |
| A new Tag per enemy type | Debt that cannot be renamed | Component or ScriptableObject |
| Building the scene in `Awake()` | Not editable, not debuggable | Assemble it in the Editor |
| Blind `Apply` on a shared Prefab | Overwrites other instances' settings | Review overrides before applying |

## References

| File | Read it when… |
|---|---|
| `references/scene-templates.md` | You need the full hierarchy for a specific scene type |
| `references/prefabs-and-overrides.md` | You must choose between Prefab, Variant or instance, or resolve overrides |
| `references/static-flags-and-layers.md` | Static flags, Layers, Tags or the collision matrix are involved |
| `references/editor-api.md` | You are about to modify scenes or Prefabs from code |
