# AGENTS.md

Instructions for coding agents that read `AGENTS.md` instead of `SKILL.md`
(Cursor, Codex, and anything with an `AGENTS.md` convention).

## What this repository is

14 Markdown skills that teach an agent how to build Unity projects properly.
They are not code, not a plugin and not an MCP server. Each one is a set of
decisions, rules and a verification checklist you apply while working.

## How to load them

1. **Always start with `skills/unity-visual-first/SKILL.md`.** It is the contract:
   keep work visible and editable in the Editor, use safe Editor APIs, report
   changes with their location.
2. Then read the skill for the domain. Do not read all fourteen.\n\nIf the request is a symptom ("it falls through the floor", "everything is pink"), start from [SYMPTOMS.md](SYMPTOMS.md) instead of guessing the domain.

| Task | Skill |
|---|---|
| Scene containers, transforms, static flags | `skills/unity-scene-hierarchy/` |
| Bootstrap, additive loading, persistent objects | `skills/unity-scene-loading/` |
| Prefabs, Variants, overrides, Apply/Revert | `skills/unity-prefabs/` |
| Serialized fields, Inspector, ScriptableObjects | `skills/unity-serialized-data/` |
| Folders, `.meta`, git, assemblies | `skills/unity-project-structure/` |
| Script structure, events, lifecycle, allocations | `skills/unity-script-architecture/` |
| Tilemaps, terrain, ProBuilder, modular kits | `skills/unity-worldbuilding/` |
| Tags, Layers, collision matrix, masks | `skills/unity-tags-layers/` |
| Rigidbody, CharacterController, tunneling, jitter | `skills/unity-physics-movement/` |
| Render pipeline, materials, batching, post-processing | `skills/unity-rendering/` |
| Canvas, anchors, layouts, screens, tabs | `skills/unity-ui-ugui/` |
| Animator, blend trees, root motion, events | `skills/unity-animation/` |
| AudioSources, mixers, snapshots, pooling | `skills/unity-audio/` |

## How to read one

Every `SKILL.md` has the same shape:

```
Purpose → When this applies → When it does not apply → decision table
→ Rules → Delivery → Verification → Anti-patterns → References
```

- **`When it does not apply`** is routing. If your task matches a row, follow that
  skill instead of forcing this one.
- **`References/`** is depth. Open a file only when the `SKILL.md` says to.
- **`Delivery`** is the report format: created/changed, location, how to edit,
  still manual. Use it when you finish a task.

## Non-negotiables

- Build structure in the Editor, not in `Awake()`.
- Never move assets outside Unity: the `.meta` carries the GUID.
- Do not touch systems you were not asked to change.
- Report every change with its exact location (`Assets/` path, scene, Prefab level).

## Validating a change

```bash
python tools/check_skills.py
```

See [INDEX.md](INDEX.md) for the chapter map and [CONTRIBUTING.md](CONTRIBUTING.md)
for the rules a new skill must pass.
