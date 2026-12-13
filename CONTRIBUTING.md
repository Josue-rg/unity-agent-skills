# Contributing

Thanks for taking the time. This pack is deliberately small and opinionated; the
hard part is not writing a skill, it is deciding whether one should exist.

## Before writing a skill

Open an issue describing **the job** it does. A new skill must pass all five:

1. **One domain, one main decision.** If it bundles two unrelated jobs, it is two skills.
2. **A default answer.** Five valid options with no recommendation is an article, not a skill.
3. **It fixes something agents get wrong today.** Otherwise it is noise.
4. **Verifiable.** There is a checklist that says when the work is done.
5. **No conflicting rules.** If another skill already rules on it, either this one wins
   and the other is trimmed, or this one is dropped.

## Anatomy

```
skills/<name>/
├── SKILL.md        decisions, rules, verification, delivery, anti-patterns
└── references/     depth, opened only when the task needs it
```

`SKILL.md` must contain these sections, in this order:

1. `## Purpose`
2. `## When this applies`
3. `## When it does not apply` — with routing to the skill that takes over
4. The decision table or tree that resolves most cases
5. `## Rules` (recommended, not required by the validator) (recommended; not required by the validator)
6. `## Delivery` — the four fields: created/changed, location, how to edit, still manual
7. `## Verification before delivery`
8. `## Anti-patterns`
9. `## References`

Frontmatter:

```yaml
---
name: unity-kebab-case          # must equal the folder name
metadata:
  category: physics             # one of the nine chapters in INDEX.md
description: What it does. Use when …    # one trigger sentence, under 1024 chars
---
```

Rules of style:

- English only.
- Under 300 lines (the validator enforces it). If it grows, move depth to `references/`.
- Tables and checklists before paragraphs.
- One default. Alternatives are mentioned, not offered.
- No duplicate rules across skills. Route instead.

## Before opening a PR

```bash
python tools/check_skills.py
python tools/check_skills.py --self-test
```

The validator checks frontmatter, names, categories, sections, delivery fields,
broken and orphan references, planned markers, fences and size. CI runs both.

## Pull requests

- One skill or one issue per PR.
- Conventional commit messages (`feat(skill):`, `fix:`, `docs:`).
- Say which issue it closes.
- If a change alters an existing rule, say which skill it overrides and why.

## What we will push back on

- A skill that is a topic rather than a job ("Unity best practices").
- Rules with no default.
- Duplicated guidance across two skills.
- Snippets that were never compiled or reviewed against a real project.
