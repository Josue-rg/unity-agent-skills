# Skill index

Catalog of what exists and what is missing. Each skill is a folder under `skills/` with a `SKILL.md` and, when it needs depth, a `references/` folder.

## Available

| Skill | What it solves | It activates when |
|---|---|---|
| [`unity-scene-hierarchy`](skills/unity-scene-hierarchy/SKILL.md) | Scenes, Hierarchy containers, Prefabs, Prefab Variants, Tags, Layers and static flags | You create or restructure a scene, clean up a Hierarchy, choose between Prefab and Variant, or adjust Layers and flags |
| [`unity-serialized-data`](skills/unity-serialized-data/SKILL.md) | Serialized fields, Inspector attributes, validation, and ScriptableObject configuration assets | You add or review serialized fields, design an Inspector, create stats or tables, or move hardcoded values into configuration |
| [`unity-tags-layers`](skills/unity-tags-layers/SKILL.md) | Tags, Layers, collision matrix, raycast masks and camera culling masks | A collision or raycast misbehaves, you add a Tag or Layer, or you set up hitboxes, triggers or camera filters |
| [`unity-prefabs`](skills/unity-prefabs/SKILL.md) | Prefab architecture: base Prefabs, Variants, nested Prefabs, overrides, Apply/Revert and Prefab Mode | You create or edit a Prefab or Variant, resolve overrides, flatten nesting, or recover a Missing Prefab |
| [`unity-visual-first`](skills/unity-visual-first/SKILL.md) | Keeps generated work visible and hand-editable: visible-first decisions, runtime generation rules, safe Editor edits and change reports | Anything is generated or modified from a prompt and someone will review, present or edit it later |

## Being defined

The rest of the plan is still being scoped. A skill qualifies only if it is a narrow job, has a clear default answer, fixes something the agent currently gets wrong, and can be verified with a checklist.

## Anatomy of a skill

Every skill follows the same structure, so the agent reads them all the same way:

```
skills/<name>/
├── SKILL.md            ← frontmatter + decisions + verification
└── references/         ← depth, opened only when needed
```

`SKILL.md`:

1. **Frontmatter**: `name` (slug, matching the folder) and `description` (what it does **and** when it activates).
2. **Purpose**: two or three lines. The rule that outranks the others.
3. **When it applies / when it does not**: prevents overlap with other skills.
4. **Key decision**: the table that resolves 80% of cases.
5. **Rules**: numbered, verifiable, with a clear default.
6. **Verification**: a checklist the agent can actually check before handing off.
7. **Delivery**: the format of the final summary.
8. **Anti-patterns**: what not to do, and what breaks.
9. **References**: which file to open, and in which case.

Style rules:

- `SKILL.md` under ~300 lines. If it grows, something moves to `references/`.
- No theory: a skill decides, it does not teach.
- Tables and checklists before paragraphs.
- One default. Alternatives are mentioned, not offered.
