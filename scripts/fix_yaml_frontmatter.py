#!/usr/bin/env python3
"""Validate and fix YAML frontmatter in teacher markdown files."""

import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyyaml", "-q"])
    import yaml

ROOT = Path(__file__).resolve().parent.parent
SKIP = {"node_modules", "build", ".docusaurus", "scripts", "src", "static"}


def needs_quoting(value: str) -> bool:
    if not value or value.startswith('"') and value.endswith('"'):
        return False
    return any(c in value for c in ':"\'#[]{}&*!|>@%`—–')


def quote_yaml_scalar(value: str) -> str:
    value = value.strip()
    if value.startswith('"') and value.endswith('"'):
        return value
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def fix_list_section(block: str, key: str) -> str:
    pattern = rf"(^{re.escape(key)}:\s*\n(?:  - .+\n)+)"
    match = re.search(pattern, block, re.MULTILINE)
    if not match:
        return block
    section = match.group(1)
    lines = section.split("\n")
    fixed_lines = [lines[0]]
    for line in lines[1:]:
        if line.startswith("  - "):
            item = line[4:]
            if needs_quoting(item):
                fixed_lines.append(f"  - {quote_yaml_scalar(item)}")
            else:
                fixed_lines.append(line)
        elif line.strip():
            fixed_lines.append(line)
    return block.replace(section, "\n".join(fixed_lines) + "\n", 1)


def fix_scalar_lines(block: str) -> str:
    lines = block.split("\n")
    fixed = []
    for line in lines:
        m = re.match(r"^(\w+):\s*(.+)$", line)
        if m and not line.startswith("  "):
            key, val = m.group(1), m.group(2).strip()
            if val and val not in ("null", "true", "false") and not val.startswith("[") and needs_quoting(val):
                fixed.append(f"{key}: {quote_yaml_scalar(val)}")
                continue
        fixed.append(line)
    return "\n".join(fixed)


def fix_file(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^(---\s*\n)(.*?)(\n---\s*\n)", text, re.DOTALL)
    if not m:
        return False
    prefix, block, suffix = m.group(1), m.group(2), m.group(3)
    try:
        yaml.safe_load(block)
        return False
    except yaml.YAMLError:
        pass

    new_block = block
    for key in (
        "core_teachings",
        "key_concepts",
        "lineage_chain",
        "influenced_by",
        "influences",
        "contemporaries",
        "notable_students",
        "sources",
    ):
        new_block = fix_list_section(new_block, key)
    new_block = fix_scalar_lines(new_block)

    try:
        yaml.safe_load(new_block)
    except yaml.YAMLError as e:
        print(f"STILL BROKEN: {path}: {e}")
        return False

    path.write_text(prefix + new_block + suffix + text[m.end():], encoding="utf-8")
    print(f"FIXED: {path.relative_to(ROOT)}")
    return True


def main():
    fixed = 0
    broken = 0
    for md in ROOT.rglob("*.md"):
        if any(part in SKIP for part in md.parts):
            continue
        m = re.match(r"^---\s*\n", md.read_text(encoding="utf-8"))
        if not m:
            continue
        block = re.match(r"^---\s*\n(.*?)\n---", md.read_text(encoding="utf-8"), re.DOTALL)
        if not block:
            continue
        try:
            yaml.safe_load(block.group(1))
        except yaml.YAMLError:
            if fix_file(md):
                fixed += 1
            else:
                broken += 1
    print(f"\nFixed {fixed} files, {broken} still broken")


if __name__ == "__main__":
    main()
