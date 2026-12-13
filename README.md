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
  unity-scene-hierarchy/
    SKILL.md
    references/
  unity-serialized-data/
    SKILL.md
    references/
  unity-tags-layers/
    SKILL.md
    references/
  unity-prefabs/
    SKILL.md
    references/
  unity-visual-first/
    SKILL.md
    references/
```

When someone asks an agent to build something and it produces a scene nobody can edit, the missing piece is almost always [`unity-visual-first`](skills/unity-visual-first/SKILL.md). Install that one first.

The full catalog, and the anatomy every skill follows, lives in [INDEX.md](INDEX.md).

## Status

Early development. Five skills are complete and the template is settled; the rest are being written one at a time.

| Skill | Status |
|-------|--------|
| `unity-scene-hierarchy` | available |
| `unity-serialized-data` | available |
| `unity-tags-layers` | available |
| `unity-prefabs` | available |
| `unity-visual-first` | available |
| project structure and folder conventions | planned |
| C# conventions and script architecture | planned |
| MCP workflow: when to drive Unity from the agent | planned |
| editor scripting: windows, drawers, ScriptableObjects | planned |
| asset import pipeline | planned |
| debugging and console triage | planned |
| performance and draw calls | planned |

## Installation

Until the first release, clone the repository and copy the skills you want into your agent's skills directory:

```bash
git clone https://github.com/Josue-rg/unity-agent-skills.git

# Claude Code / agents that use ~/.claude/skills
cp -r unity-agent-skills/skills/unity-scene-hierarchy ~/.claude/skills/

# opencode
cp -r unity-agent-skills/skills/unity-scene-hierarchy ~/.config/opencode/skills/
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

