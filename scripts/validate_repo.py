#!/usr/bin/env python3
"""Validate the public ChatPCBA plugin repository without external packages."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SEMVER = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")


def load_object(relative: str, errors: list[str]) -> dict:
    path = ROOT / relative
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{relative}: {exc}")
        return {}
    if not isinstance(value, dict):
        errors.append(f"{relative}: root must be an object")
        return {}
    return value


def validate_skill(skill_dir: Path, errors: list[str]) -> None:
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file():
        errors.append(f"{skill_dir.relative_to(ROOT)}: missing SKILL.md")
        return
    text = skill_file.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        errors.append(f"{skill_file.relative_to(ROOT)}: missing YAML frontmatter")
        return
    end = text.find("\n---", 4)
    if end < 0:
        errors.append(f"{skill_file.relative_to(ROOT)}: unclosed YAML frontmatter")
        return
    frontmatter = text[4:end]
    for field in ("name", "description"):
        if not re.search(rf"(?m)^{field}:\s*\S", frontmatter):
            errors.append(f"{skill_file.relative_to(ROOT)}: missing {field}")


def main() -> int:
    errors: list[str] = []
    portable = load_object("plugin.json", errors)
    codex = load_object(".codex-plugin/plugin.json", errors)
    portable_mcp = load_object("mcp.json", errors)
    codex_mcp = load_object(".mcp.json", errors)

    for key in ("name", "version"):
        if portable.get(key) != codex.get(key):
            errors.append(f"plugin manifests disagree on {key}")
    if not SEMVER.fullmatch(str(codex.get("version", ""))):
        errors.append("plugin version is not valid semantic versioning")
    if portable_mcp.get("mcpServers") != codex_mcp.get("mcpServers"):
        errors.append("mcp.json and .mcp.json must declare identical servers")

    skills_root = ROOT / "skills"
    skill_dirs = sorted(path for path in skills_root.iterdir() if path.is_dir())
    if len(skill_dirs) != 11:
        errors.append(f"expected 11 skills, found {len(skill_dirs)}")
    for skill_dir in skill_dirs:
        validate_skill(skill_dir, errors)
        if not (skill_dir / "LICENSE").is_file():
            errors.append(f"{skill_dir.relative_to(ROOT)}: missing LICENSE")

    todo_marker = "[" + "TODO:"
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".md", ".json", ".py", ".mjs", ".yaml", ".yml"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if todo_marker in text:
            errors.append(f"{path.relative_to(ROOT)}: unresolved TODO placeholder")

    if errors:
        print("ChatPCBA validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"ChatPCBA validation passed: 11 skills, version {codex['version']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
