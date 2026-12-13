# Unity Agent Skills

> **The MCP gives the agent hands in Unity. These skills give it judgment.**

A pack of focused skills that teach AI coding agents — Claude Code, Cursor, opencode, Codex, and anything that reads `SKILL.md` — how to build Unity projects the way a senior Unity developer would.

Not a plugin. Not an MCP server. Skills are plain Markdown instructions, so they work with any agent that can read a file.

---

## The problem

Point an AI agent at Unity and it will happily give you:

- A single `Assets/Scripts/` folder with 40 unrelated classes in it
- `GameObject.Find` inside `Update`
- A 900-line `MonoBehaviour` that does input, movement, UI and save data
- Binary assets committed without `.meta` discipline
- A scene rebuilt from scratch on every run, with no prefabs

The agent isn't lazy — it just has no standard to follow. These skills are that standard.

## How it works

Each skill is one narrow job, with a short `SKILL.md` at the top and deeper material in `references/`. The agent reads the short file every time, and only digs into the references when the task actually needs them. That keeps context small and answers consistent.

```
skills/
  unity-project-structure/     folders, .meta files, .gitignore, asmdef
  unity-code-style/            C# conventions, SOLID, patterns, serialization
  unity-mcp-workflow/          when and how to drive Unity through MCP
  unity-scene-composition/     GameObjects, prefabs, hierarchies, materials
  unity-editor-scripting/      EditorWindow, menus, PropertyDrawer, ScriptableObject
  unity-asset-pipeline/        model import, scale, materials, textures
  unity-debugging/             compile errors, console, Play Mode, MCP failures
  unity-performance/           draw calls, batching, profiling
```

## Status

Early development. The repository structure and naming are settled; skills are being written one at a time, in the order above.

| # | Skill | Status |
|---|-------|--------|
| 1 | `unity-project-structure` | planned |
| 2 | `unity-code-style` | planned |
| 3 | `unity-mcp-workflow` | planned |
| 4 | `unity-scene-composition` | planned |
| 5 | `unity-editor-scripting` | planned |
| 6 | `unity-asset-pipeline` | planned |
| 7 | `unity-debugging` | planned |
| 8 | `unity-performance` | planned |

## Installation

Until the first release, clone the repository and copy the skills you want into your agent's skills directory:

```bash
git clone https://github.com/Josue-rg/unity-agent-skills.git

# Claude Code / agents that use ~/.claude/skills
cp -r unity-agent-skills/skills/unity-project-structure ~/.claude/skills/

# opencode
cp -r unity-agent-skills/skills/unity-project-structure ~/.config/opencode/skills/
```

## Principles behind this repo

1. **One skill, one job.** If the description needs an "and", it's two skills.
2. **Progressive disclosure.** Short entry file, deep references loaded on demand.
3. **Opinionated, not exhaustive.** A default that works beats five options.
4. **Verify before writing.** Inspect the project before generating files into it.
5. **Agent-agnostic.** Plain Markdown. No vendor lock-in.

## Contributing

Issues and PRs are welcome. If you want to add a skill, open an issue describing the exact job it does before writing it — scope creep is the main failure mode here.

## License

[MIT](LICENSE)
