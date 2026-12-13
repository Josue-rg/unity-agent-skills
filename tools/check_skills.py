#!/usr/bin/env python3
"""Validate the skill pack.

Checks structure, frontmatter, references, routing and the delivery contract.
Exits 1 on any error so it can gate a pull request.

    python tools/check_skills.py
    python tools/check_skills.py --self-test
"""

from __future__ import annotations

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
MAX_SKILL_LINES = 500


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
        return set(), set(), set(), ""
    text = index.read_text(encoding="utf-8")
    planned = set()
    for line in text.splitlines():
        if line.rstrip().endswith("| planned |"):
            m = SKILL_MENTION_RE.search(line)
            if m:
                planned.add(m.group(1))
    categories = set(re.findall(r"\|\s*`([a-z][a-z-]*)`\s*\|\s*$", text, re.M))
    return planned, categories, text


def run(root: Path) -> list[str]:
    skills_dir = root / "skills"
    errors: list[str] = []

    if not skills_dir.exists():
        return [f"{root}: skills/ not found"]

    folders = sorted(p for p in skills_dir.iterdir() if p.is_dir())
    available = {p.name for p in folders}
    planned, index_categories, _ = load_index(root)
    declared = available | planned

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

    for md_name in ("README.md", "INDEX.md"):
        md = root / md_name
        if not md.exists():
            errors.append(f"{md_name}: missing")
            continue
        for link in re.findall(r"\]\((skills/[\w\-/]+\.md)\)", md.read_text(encoding="utf-8")):
            if not (root / link).exists():
                errors.append(f"{md_name}: broken link -> {link}")

    return errors


def self_test() -> int:
    """Build throwaway fixtures and assert each check fires."""
    base = """---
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

    cases = [
        ("valid", {}, False),
        ("planned unmarked", {"extra": "Mentions `unity-ghost` here.\n"}, True),
        ("missing delivery", {"override": "delivery"}, True),
        ("invalid name", {"name": "Unity_Bad Name"}, True),
        ("orphan reference", {"orphan": True}, True),
    ]

    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "skills").mkdir()
        (root / "INDEX.md").write_text(
            "| # | Chapter | `metadata.category` |\n|---|---|---|\n| 6 | Physics | `physics` |\n\n"
            "| `unity-ghost` | x | planned |\n",
            encoding="utf-8",
        )
        (root / "README.md").write_text("# Fixture\n", encoding="utf-8")

        for label, options, should_fail in cases:
            folder = root / "skills" / ("unity-bad-name" if "name" in options else "unity-fixture")
            if folder.exists():
                import shutil

                shutil.rmtree(folder)
            (folder / "references").mkdir(parents=True)
            (folder / "references" / "detail.md").write_text("# Detail\n", encoding="utf-8")

            text = base.format(
                name=options.get("name", folder.name),
                extra=options.get("extra", ""),
            )
            if options.get("orphan"):
                (folder / "references" / "orphan.md").write_text("# Orphan\n", encoding="utf-8")
            if options.get("override") == "delivery":
                text = text.split("## Delivery")[0] + text.split("## Verification")[1]
                text = text.replace("\n- [ ] ok", "")
                text = "## Verification before delivery\n\n- [ ] ok\n\n## Anti-patterns\n\nNone.\n\n## References\n"
            if "compatibility" in options:
                text = text.replace("description:", "compatibility: Unity 2022.3+\ndescription:")

            (folder / "SKILL.md").write_text(text, encoding="utf-8")
            found = run(root)
            failed = bool(found)
            if failed != should_fail:
                failures.append(f"{label}: expected fail={should_fail}, got {found}")

        # compatibility must be accepted
        folder = root / "skills" / "unity-compat"
        (folder / "references").mkdir(parents=True)
        (folder / "references" / "detail.md").write_text("# Detail\n", encoding="utf-8")
        (folder / "SKILL.md").write_text(
            base.format(name="unity-compat", extra="compatibility: Unity 2022.3+\n"),
            encoding="utf-8",
        )
        found = [e for e in run(root) if "unity-compat" in e]
        if found:
            failures.append(f"compatibility rejected: {found}")

    for failure in failures:
        print(f"FAIL  {failure}")
    if failures:
        return 1
    print("self-test ok")
    return 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(self_test())

    errors = run(ROOT)
    print(f"skills checked: {len([p for p in (ROOT / 'skills').iterdir() if p.is_dir()])}")
    for error in errors:
        print(f"ERROR {error}")
    if errors:
        print(f"\n{len(errors)} error(s)")
        sys.exit(1)
    print("ok")
