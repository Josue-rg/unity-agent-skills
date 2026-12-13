#!/usr/bin/env python3
"""Validate the skill pack.

Checks that every SKILL.md is well formed, that every reference exists, that
every skill name mentioned in backticks is either a real folder or declared in
INDEX.md, and that nothing grew past the size limit.

Exit code 1 on any error, so it can gate a pull request.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
INDEX = ROOT / "INDEX.md"

REQUIRED_KEYS = {"name", "description"}
ALLOWED_KEYS = REQUIRED_KEYS | {"license", "allowed-tools", "metadata"}
ALLOWED_CATEGORIES = {
    "contract",
    "editor-scenes",
    "data-inspector",
    "project-assets",
    "script-architecture",
    "worlds",
    "physics",
    "rendering",
    "animation-audio",
}
MAX_DESCRIPTION = 1024
MAX_SKILL_LINES = 500

DECLARED: set[str] = set()
errors: list[str] = []
warnings: list[str] = []


def fail(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def frontmatter(text: str) -> tuple[dict[str, str], list[str], str]:
    """Return top-level keys, indented child keys of `metadata`, and the body."""
    if not text.startswith("---"):
        return {}, [], text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, [], text

    block = text[3:end]
    body = text[end + 4 :]
    top: dict[str, str] = {}
    metadata: list[str] = []

    for line in block.splitlines():
        if not line.strip():
            continue
        if line.startswith((" ", "\t")):
            metadata.append(line.strip())
            continue
        key, _, value = line.partition(":")
        top[key.strip()] = value.strip()
    return top, metadata, body


def declared_names() -> set[str]:
    names = {p.name for p in SKILLS.iterdir() if p.is_dir()}
    if INDEX.exists():
        names |= set(re.findall(r"`(unity-[a-z0-9-]+)`", INDEX.read_text(encoding="utf-8")))
    return names


def check_skill(folder: Path, declared: set[str]) -> None:
    skill = folder / "SKILL.md"
    rel = skill.relative_to(ROOT)

    if not skill.exists():
        fail(f"{folder.name}: missing SKILL.md")
        return

    text = skill.read_text(encoding="utf-8")
    top, metadata, body = frontmatter(text)

    if not text.startswith("---"):
        fail(f"{rel}: missing frontmatter")

    for key in REQUIRED_KEYS - top.keys():
        fail(f"{rel}: missing `{key}` in frontmatter")

    for key in top.keys() - ALLOWED_KEYS:
        fail(f"{rel}: unknown frontmatter key `{key}`")

    name = top.get("name", "")
    if name and name != folder.name:
        fail(f"{rel}: name `{name}` does not match folder `{folder.name}`")

    description = top.get("description", "")
    if len(description) > MAX_DESCRIPTION:
        fail(f"{rel}: description is {len(description)} chars (max {MAX_DESCRIPTION})")
    if "Use when" not in description:
        fail(f"{rel}: description has no `Use when` trigger")

    if not any(m.startswith("category:") for m in metadata):
        fail(f"{rel}: missing `metadata.category`")
    else:
        category = next(m.split(":", 1)[1].strip() for m in metadata if m.startswith("category:"))
        if category not in ALLOWED_CATEGORIES:
            fail(f"{rel}: unknown category `{category}`")

    lines = text.count("\n") + 1
    if lines > MAX_SKILL_LINES:
        fail(f"{rel}: {lines} lines (max {MAX_SKILL_LINES})")

    if text.count("```") % 2:
        fail(f"{rel}: unbalanced code fences")

    for ref in set(re.findall(r"references/([\w\-]+\.md)", text)):
        if not (folder / "references" / ref).exists():
            fail(f"{rel}: broken reference -> references/{ref}")

    for mentioned in set(re.findall(r"`(unity-[a-z0-9-]+)`", text)):
        if mentioned not in declared:
            fail(f"{rel}: mentions `{mentioned}`, which is neither a skill nor declared in INDEX.md")


def check_references(folder: Path) -> None:
    refs = folder / "references"
    if not refs.exists():
        return
    for md in refs.glob("*.md"):
        text = md.read_text(encoding="utf-8")
        if text.count("```") % 2:
            fail(f"{md.relative_to(ROOT)}: unbalanced code fences")
        for mentioned in set(re.findall(r"`(unity-[a-z0-9-]+)`", text)):
            if mentioned not in DECLARED:
                fail(f"{md.relative_to(ROOT)}: mentions `{mentioned}`, which is not declared")


def main() -> int:
    global DECLARED
    if not SKILLS.exists():
        print("skills/ not found", file=sys.stderr)
        return 1

    DECLARED = declared_names()

    folders = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    for folder in folders:
        check_skill(folder, DECLARED)
        check_references(folder)

    for md in (ROOT / "README.md", INDEX):
        if not md.exists():
            fail(f"{md.name}: missing")
            continue
        for link in re.findall(r"\]\((skills/[\w\-/]+\.md)\)", md.read_text(encoding="utf-8")):
            if not (ROOT / link).exists():
                fail(f"{md.name}: broken link -> {link}")

    print(f"skills checked: {len(folders)}")

    for msg in warnings:
        print(f"WARN  {msg}")
    for msg in errors:
        print(f"ERROR {msg}")

    if errors:
        print(f"\n{len(errors)} error(s)")
        return 1

    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
