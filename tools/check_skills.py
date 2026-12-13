#!/usr/bin/env python3
"""Validate the skill pack.

Checks structure, frontmatter, references, routing, the delivery contract and
cross-surface drift between README, INDEX, docs and the skills themselves.
Exits 1 on any error so it can gate a pull request.

    python tools/check_skills.py
    python tools/check_skills.py --self-test
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_KEYS = {"name", "description"}
ALLOWED_KEYS = REQUIRED_KEYS | {"license", "allowed-tools", "compatibility", "metadata"}
REQUIRED_SECTIONS = {
    "Purpose",
    "When this applies",
    "When it does not apply",
    "Delivery",
    "Verification before delivery",
    "Anti-patterns",
    "References",
}
DELIVERY_FIELDS = ("Created/changed", "Location", "How to edit", "Still manual")
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SKILL_MENTION_RE = re.compile(r"`(unity-[a-z0-9-]+)`")
MAX_DESCRIPTION = 1024
MAX_SKILL_LINES = 300
MAX_REFERENCE_LINES = 250


def parse_frontmatter(text: str):
    if not text.startswith("---"):
        return None, [], text
    end = text.find("\n---", 3)
    if end == -1:
        return None, [], text
    block, body = text[3:end], text[end + 4 :]
    top: dict[str, str] = {}
    children: list[str] = []
    for line in block.splitlines():
        if not line.strip():
            continue
        if line.startswith((" ", "\t")):
            children.append(line.strip())
            continue
        key, _, value = line.partition(":")
        top[key.strip()] = value.strip()
    return top, children, body


def load_index(root: Path):
    index = root / "INDEX.md"
    if not index.exists():
        return set(), set(), ""
    text = index.read_text(encoding="utf-8")
    planned = set()
    for line in text.splitlines():
        if line.rstrip().endswith("| planned |"):
            m = SKILL_MENTION_RE.search(line)
            if m:
                planned.add(m.group(1))
    categories = set(re.findall(r"\|\s*`([a-z][a-z-]*)`\s*\|\s*$", text, re.M))
    return planned, categories, text


def check_evals(root: Path) -> list[str]:
    """The eval matrix must be reconstructible from its own data."""
    evals = root / "evals"
    prompts_path = evals / "trigger-prompts.json"
    results_path = evals / "trigger-results.json"
    if not prompts_path.exists() or not results_path.exists():
        return []

    try:
        data = json.loads(prompts_path.read_text(encoding="utf-8"))
        results = json.loads(results_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"evals: invalid JSON ({exc})"]

    errors: list[str] = []
    prompts = data.get("prompts", [])
    ids = [prompt.get("id") for prompt in prompts]
    if len(ids) != len(set(ids)):
        errors.append("evals/trigger-prompts.json: duplicate prompt ids")

    # A prompt can be a positive for one skill and a near-miss for another, so the
    # role lives only in `matrix`. Per-prompt role fields contradict it.
    stale = [prompt.get("id") for prompt in prompts if "kind" in prompt or "skill" in prompt]
    if stale:
        errors.append(f"evals: prompts {sorted(stale)} carry role fields; roles live in `matrix`")
    known = set(ids)

    assigned: list[int] = []
    for skill, roles in data.get("matrix", {}).items():
        positives = roles.get("positives", [])
        negatives = roles.get("negatives", [])
        if len(positives) != 3:
            errors.append(f"evals: {skill} has {len(positives)} positives (expected 3)")
        if len(negatives) != 2:
            errors.append(f"evals: {skill} has {len(negatives)} negatives (expected 2)")
        assigned += positives + negatives

    if len(assigned) != len(set(assigned)):
        errors.append("evals: a prompt has more than one matrix role")

    not_in_matrix = set(data.get("notInMatrix", []))
    missing = known - set(assigned) - not_in_matrix
    if missing:
        errors.append(f"evals: prompts without a role: {sorted(missing)}")
    unknown = (set(assigned) | not_in_matrix) - known
    if unknown:
        errors.append(f"evals: ids that do not exist: {sorted(unknown)}")

    observed = results.get("observed", [])
    if {entry.get("id") for entry in observed} != known:
        errors.append("evals/trigger-results.json: observed ids do not match the prompts")
    correct = sum(1 for entry in observed if entry.get("ok"))
    score = results.get("score", {})
    if score.get("correct") != correct or score.get("total") != len(observed):
        errors.append("evals/trigger-results.json: score does not match the observations")

    return errors


def run(root: Path) -> list[str]:
    skills_dir = root / "skills"
    errors: list[str] = []

    if not skills_dir.exists():
        return [f"{root}: skills/ not found"]

    folders = sorted(p for p in skills_dir.iterdir() if p.is_dir())
    available = {p.name for p in folders}
    planned, index_categories, index_text = load_index(root)

    for folder in folders:
        skill = folder / "SKILL.md"
        rel = skill.relative_to(root)

        if not skill.exists():
            errors.append(f"{folder.name}: missing SKILL.md")
            continue

        text = skill.read_text(encoding="utf-8")
        lines = text.splitlines()
        top, children, _ = parse_frontmatter(text)

        if top is None:
            errors.append(f"{rel}: missing or malformed frontmatter")
            top = {}

        for key in REQUIRED_KEYS - top.keys():
            errors.append(f"{rel}: missing `{key}`")

        for key in top.keys() - ALLOWED_KEYS:
            errors.append(f"{rel}: unknown frontmatter key `{key}`")

        name = top.get("name", "")
        if name and not NAME_RE.match(name):
            errors.append(f"{rel}: name `{name}` is not lowercase-kebab")
        if name and not 3 <= len(name) <= 64:
            errors.append(f"{rel}: name `{name}` length {len(name)}")
        if name and name != folder.name:
            errors.append(f"{rel}: name `{name}` does not match folder `{folder.name}`")

        description = top.get("description", "")
        if len(description) > MAX_DESCRIPTION:
            errors.append(f"{rel}: description {len(description)} chars (max {MAX_DESCRIPTION})")
        if "Use when" not in description:
            errors.append(f"{rel}: description has no `Use when` trigger")

        category = next((m.split(":", 1)[1].strip() for m in children if m.startswith("category:")), None)
        if category is None:
            errors.append(f"{rel}: missing `metadata.category`")
        elif index_categories and category not in index_categories:
            errors.append(f"{rel}: category `{category}` is not in the INDEX chapter table")

        if len(lines) > MAX_SKILL_LINES:
            errors.append(f"{rel}: {len(lines)} lines (max {MAX_SKILL_LINES})")

        if text.count("```") % 2:
            errors.append(f"{rel}: unbalanced code fences")

        headings = {line[3:].strip() for line in lines if line.startswith("## ")}
        for section in sorted(REQUIRED_SECTIONS - headings):
            errors.append(f"{rel}: missing section `## {section}`")

        delivery = re.search(r"(?s)## Delivery\n(.*?)(?=\n## |\Z)", text)
        if delivery:
            for field in DELIVERY_FIELDS:
                if field not in delivery.group(1):
                    errors.append(f"{rel}: delivery is missing `{field}`")

        referenced = set(re.findall(r"references/([\w\-]+\.md)", text))
        for ref in sorted(referenced):
            if not (folder / "references" / ref).exists():
                errors.append(f"{rel}: broken reference -> references/{ref}")

        refs_dir = folder / "references"
        if refs_dir.exists():
            for md in sorted(refs_dir.glob("*.md")):
                if md.name not in referenced:
                    errors.append(f"{md.relative_to(root)}: orphan reference (not linked from SKILL.md)")
                if len(md.read_text(encoding="utf-8").splitlines()) > MAX_REFERENCE_LINES:
                    errors.append(f"{md.relative_to(root)}: longer than {MAX_REFERENCE_LINES} lines")

        for md in [skill, *sorted(refs_dir.glob("*.md"))] if refs_dir.exists() else [skill]:
            body = md.read_text(encoding="utf-8")
            if body.count("```") % 2:
                errors.append(f"{md.relative_to(root)}: unbalanced code fences")
            for m in SKILL_MENTION_RE.finditer(body):
                mentioned = m.group(1)
                if mentioned in available:
                    continue
                if mentioned not in planned:
                    errors.append(f"{md.relative_to(root)}: mentions `{mentioned}`, not a skill or planned in INDEX")
                    continue
                if "(planned)" not in body[m.end() : m.end() + 20]:
                    errors.append(f"{md.relative_to(root)}: planned `{mentioned}` without `(planned)` marker")

    # Cross-surface: an available skill must be linked in INDEX, mentioned in the
    # public docs, and never described as planned.
    readme = (root / "README.md").read_text(encoding="utf-8") if (root / "README.md").exists() else ""
    docs_path = root / "docs" / "index.md"
    docs = docs_path.read_text(encoding="utf-8") if docs_path.exists() else ""

    surfaces = [root / name for name in ("README.md", "INDEX.md", "AGENTS.md", "SYMPTOMS.md")]
    surfaces.append(docs_path)

    for name in sorted(available):
        if f"skills/{name}/SKILL.md" not in index_text:
            errors.append(f"INDEX.md: available skill `{name}` is not linked")
        if name not in readme and name not in docs:
            errors.append(f"README.md: available skill `{name}` is not mentioned")

        marked_planned = re.compile(rf"`{re.escape(name)}`\s*\(planned\)")
        for path in [p for p in surfaces if p.exists()] + sorted((root / "skills").rglob("*.md")):
            if marked_planned.search(path.read_text(encoding="utf-8")):
                errors.append(f"{path.relative_to(root)}: available skill `{name}` marked `(planned)`")

    for md_name in ("README.md", "INDEX.md"):
        md = root / md_name
        if not md.exists():
            errors.append(f"{md_name}: missing")
            continue
        for link in re.findall(r"\]\((skills/[\w\-/]+\.md)\)", md.read_text(encoding="utf-8")):
            if not (root / link).exists():
                errors.append(f"{md_name}: broken link -> {link}")

    errors.extend(check_evals(root))
    return errors


BASE = """---
name: {name}
metadata:
  category: physics
{extra}description: Does a thing. Use when testing.
---

## Purpose

Test.

## When this applies

Always.

## When it does not apply

Never.

## Delivery

1. **Created/changed** — x
2. **Location** — x
3. **How to edit** — x
4. **Still manual** — x

## Verification before delivery

- [ ] ok

## Anti-patterns

None.

## References

| File | Read when |
|---|---|
| `references/detail.md` | Always |
"""


def _build(root: Path, **options) -> Path:
    """Create one isolated fixture project."""
    name = options.get("name", "unity-fixture")
    folder = root / "skills" / name
    (folder / "references").mkdir(parents=True)

    text = BASE.format(name=name, extra=options.get("extra", ""))
    if options.get("compat"):
        text = text.replace("description:", "compatibility: Unity 2022.3+\ndescription:")
    if not options.get("delivery", True):
        text = text.replace("4. **Still manual** — x\n", "")
    if options.get("body_extra"):
        text = text.replace("Test.", "Test.\n\n" + options["body_extra"], 1)
    if options.get("long_skill"):
        text = text.replace("Test.", "Test.\n" + ("- filler\n" * 400), 1)
    (folder / "SKILL.md").write_text(text, encoding="utf-8")

    detail = "# Detail\n"
    if options.get("long_reference"):
        detail += "filler\n" * 300
    (folder / "references" / "detail.md").write_text(detail, encoding="utf-8")
    if options.get("orphan"):
        (folder / "references" / "orphan.md").write_text("# Orphan\n", encoding="utf-8")

    index = "| # | Chapter | `metadata.category` |\n|---|---|---|\n| 6 | Physics | `physics` |\n\n"
    if options.get("index_link", True):
        index += f"| [`{name}`](skills/{name}/SKILL.md) | x | **available** |\n"
    index += "| `unity-ghost` | x | planned |\n"
    (root / "INDEX.md").write_text(index, encoding="utf-8")

    readme = "# Fixture\n\n"
    if options.get("readme_mentions", True):
        readme += f"{name}\n"
    if options.get("readme_planned"):
        readme += f"`{name}` (planned)\n"
    (root / "README.md").write_text(readme, encoding="utf-8")
    return root


def self_test() -> int:
    cases = [
        ("valid", {}, None),
        ("planned mention without marker", {"body_extra": "Mentions `unity-ghost` here."}, "without `(planned)` marker"),
        ("missing delivery field", {"delivery": False}, "delivery is missing"),
        ("invalid name", {"name": "Unity_Bad Name"}, "not lowercase-kebab"),
        ("orphan reference", {"orphan": True}, "orphan reference"),
        ("available skill marked planned", {"readme_planned": True}, "marked `(planned)`"),
        ("index missing link", {"index_link": False}, "is not linked"),
        ("readme missing mention", {"readme_mentions": False}, "is not mentioned"),
        ("skill too long", {"long_skill": True}, "lines (max"),
        ("reference too long", {"long_reference": True}, "longer than"),
        ("compatibility accepted", {"compat": True}, None),
    ]

    failures = []
    for label, options, expected in cases:
        with tempfile.TemporaryDirectory() as tmp:
            root = _build(Path(tmp), **options)
            found = run(root)
            if expected is None:
                if found:
                    failures.append(f"{label}: expected pass, got {found}")
            elif not any(expected in error for error in found):
                failures.append(f"{label}: expected an error containing {expected!r}, got {found}")

    for failure in failures:
        print(f"FAIL  {failure}")
    if failures:
        return 1
    print(f"self-test ok ({len(cases)} cases)")
    return 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(self_test())

    errors = run(ROOT)
    count = len([p for p in (ROOT / "skills").iterdir() if p.is_dir()])
    print(f"skills checked: {count}")
    for error in errors:
        print(f"ERROR {error}")
    if errors:
        print(f"\n{len(errors)} error(s)")
        sys.exit(1)
    print("ok")
