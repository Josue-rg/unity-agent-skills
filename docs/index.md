---
layout: default
title: Unity Agent Skills
---

**The MCP gives the agent hands in Unity. These skills give it judgment.**

14 skills that teach AI coding agents — Claude Code, Cursor, opencode, Codex — how to build Unity projects the way a senior developer would.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/Josue-rg/unity-agent-skills/blob/main/LICENSE)
[![Skills](https://img.shields.io/badge/skills-14-brightgreen.svg)](https://github.com/Josue-rg/unity-agent-skills)
[![Works with](https://img.shields.io/badge/works%20with-Claude%20Code%20%7C%20Cursor%20%7C%20opencode%20%7C%20Codex-black.svg)](https://github.com/Josue-rg/unity-agent-skills)

[Source repository](https://github.com/Josue-rg/unity-agent-skills) · [Index](https://github.com/Josue-rg/unity-agent-skills/blob/main/INDEX.md) · [License](https://github.com/Josue-rg/unity-agent-skills/blob/main/LICENSE)

---

## The problem

Point an AI agent at Unity and it will happily give you a level built inside `Awake()`, forty unrelated classes in one folder, `GameObject.Find` inside `Update`, and a 900-line `MonoBehaviour` that handles input, movement, UI and saving.

It is not lazy. It just has no standard to follow.

These skills are the standard.

---

## Install

Copy the whole folder: the skills route to each other, and installing one leaves its routes dead.

```bash
git clone https://github.com/Josue-rg/unity-agent-skills.git

# Claude Code
cp -r unity-agent-skills/skills/* ~/.claude/skills/

# opencode
cp -r unity-agent-skills/skills/* ~/.config/opencode/skills/
```

Start with **unity-visual-first**: it is the contract the other thirteen assume — keep work visible and editable in the Editor instead of hidden in code.

---

## The pack

### 0 · The contract

| Skill | What it solves |
|---|---|
| [unity-visual-first](https://github.com/Josue-rg/unity-agent-skills/blob/main/skills/unity-visual-first/SKILL.md) | Visible-first decisions, runtime generation rules, change reports |

### 1 · Editor, Hierarchy & Scenes

| Skill | What it solves |
|---|---|
| [unity-scene-hierarchy](https://github.com/Josue-rg/unity-agent-skills/blob/main/skills/unity-scene-hierarchy/SKILL.md) | Containers, transforms, naming, static flags |
| [unity-prefabs](https://github.com/Josue-rg/unity-agent-skills/blob/main/skills/unity-prefabs/SKILL.md) | Prefabs, Variants, nesting, overrides, Apply/Revert |
| [unity-scene-loading](https://github.com/Josue-rg/unity-agent-skills/blob/main/skills/unity-scene-loading/SKILL.md) | Bootstrap, additive loading, persistent vs per-level objects |

### 2 · Inspector, Data & ScriptableObjects

| Skill | What it solves |
|---|---|
| [unity-serialized-data](https://github.com/Josue-rg/unity-agent-skills/blob/main/skills/unity-serialized-data/SKILL.md) | `[SerializeField]`, attributes, validation, config vs state |

### 3 · Project Organization & Assets

| Skill | What it solves |
|---|---|
| [unity-project-structure](https://github.com/Josue-rg/unity-agent-skills/blob/main/skills/unity-project-structure/SKILL.md) | Folders, `.meta` GUIDs, git and LFS, naming, assemblies |

### 4 · C# Script Architecture

| Skill | What it solves |
|---|---|
| [unity-script-architecture](https://github.com/Josue-rg/unity-agent-skills/blob/main/skills/unity-script-architecture/SKILL.md) | Responsibility split, events, lifecycle, allocation-free loops |

### 5 · Maps & Worlds

| Skill | What it solves |
|---|---|
| [unity-worldbuilding](https://github.com/Josue-rg/unity-agent-skills/blob/main/skills/unity-worldbuilding/SKILL.md) | Tilemaps, Terrain, ProBuilder, modular kits, spawns and zones |

### 6 · Physics, Collisions & Movement

| Skill | What it solves |
|---|---|
| [unity-tags-layers](https://github.com/Josue-rg/unity-agent-skills/blob/main/skills/unity-tags-layers/SKILL.md) | Tags, Layers, collision matrix, raycast and culling masks |
| [unity-physics-movement](https://github.com/Josue-rg/unity-agent-skills/blob/main/skills/unity-physics-movement/SKILL.md) | Body choice, movement APIs, tunneling, jitter, character controllers |

### 7 · Rendering, Materials, Lighting & UI

| Skill | What it solves |
|---|---|
| [unity-rendering](https://github.com/Josue-rg/unity-agent-skills/blob/main/skills/unity-rendering/SKILL.md) | Pipeline detection, materials, batching, post-processing |
| [unity-ui-ugui](https://github.com/Josue-rg/unity-agent-skills/blob/main/skills/unity-ui-ugui/SKILL.md) | Anchors, Canvas Scaler, layouts, screens and tabs |

### 8 · Animation & Audio

| Skill | What it solves |
|---|---|
| [unity-animation](https://github.com/Josue-rg/unity-agent-skills/blob/main/skills/unity-animation/SKILL.md) | Animator Controllers, Blend Trees, root motion, events |
| [unity-audio](https://github.com/Josue-rg/unity-agent-skills/blob/main/skills/unity-audio/SKILL.md) | Sources, spatial audio, mixers, snapshots, pooling |

---

## How a skill is built

```
skills/<name>/
├── SKILL.md        decisions, rules, verification checklist
└── references/     depth, opened only when the task needs it
```

Each `SKILL.md` is under 300 lines and follows the same shape: purpose, when it applies, when it does **not**, a decision table, rules, a verification checklist, delivery format and anti-patterns.

The `references/` files are read only when needed, so the agent keeps its context small and its answers consistent.

---

## Why it works

1. **One domain, one main decision.** If the skill bundles two unrelated jobs, it is two skills.
2. **Decisions, not theory.** Tables and defaults, not explanations.
3. **Verification.** Every skill ends with a checklist the agent can actually check.
4. **Routing instead of overlap.** Each skill declares when it does *not* apply and which skill takes over.
5. **Agent-agnostic.** Plain Markdown, no vendor lock-in.

---

## Contributing

Issues and pull requests are welcome. Read [INDEX.md](https://github.com/Josue-rg/unity-agent-skills/blob/main/INDEX.md) first: it defines the chapters and the five rules a new skill must pass.

---

## License

MIT. Use it, fork it, ship it.
