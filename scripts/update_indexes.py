#!/usr/bin/env python3
"""Regenerate category index.md files from teacher frontmatter."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-06-01"


def parse_frontmatter(text: str) -> dict:
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not m:
        return {}
    data = {}
    block = m.group(1)
    for line in block.split("\n"):
        if line.startswith("  - ") or line.startswith("    "):
            continue
        kv = re.match(r"^(\w+):\s*(.*)$", line)
        if kv:
            key, val = kv.group(1), kv.group(2).strip()
            if val.startswith("[") and val.endswith("]"):
                items = re.findall(r'"([^"]*)"', val)
                if not items:
                    items = [x.strip() for x in val[1:-1].split(",") if x.strip()]
                data[key] = items
            elif val in ("null", "true", "false"):
                data[key] = None if val == "null" else val == "true"
            elif val.startswith('"') and val.endswith('"'):
                data[key] = val[1:-1]
            else:
                data[key] = val

    ct = re.search(
        r"^core_teachings:\s*\n((?:  - .+\n)+)",
        block,
        re.MULTILINE,
    )
    if ct:
        data["core_teachings"] = [
            t.strip().strip('"')
            for t in re.findall(r"^  - (.+)$", ct.group(1), re.MULTILINE)
        ][:2]
    return data


def teacher_entry(filename: str, data: dict) -> str:
    name = data.get("name", filename)
    born = data.get("born")
    died = data.get("died")
    status = data.get("status", "living")
    nationality = data.get("nationality", "")
    website = data.get("website", "")
    teachings = data.get("core_teachings", [])
    if isinstance(teachings, list):
        teachings_str = "; ".join(teachings[:2])
    else:
        teachings_str = str(teachings)

    lines = [f"### [{name}](./{filename})"]
    if status == "living" or status is True or died in (None, "null", ""):
        if born and born not in (None, "null"):
            year = str(born)[:4] if len(str(born)) >= 4 else born
            lines.append(f"**Born:** {year}  ")
    else:
        if born and died:
            lines.append(f"**Born/Died:** {str(born)[:4]}–{str(died)[:4]}  ")
    if nationality:
        lines.append(f"**Nationality:** {nationality}  ")
    if website:
        lines.append(f"**Website:** [{website}]({website})  ")
    if teachings_str:
        lines.append(f"**Core teachings:** {teachings_str}  ")
    return "\n".join(lines)


def build_index(folder: Path, index_id: str, title: str) -> str:
    teachers = []
    for md in sorted(folder.glob("*.md")):
        if md.name == "index.md":
            continue
        data = parse_frontmatter(md.read_text(encoding="utf-8"))
        if not data.get("name"):
            continue
        status = data.get("status", "living")
        teachers.append((data.get("name", ""), md.name, data, status))

    living = [
        t for t in teachers
        if t[3] not in ("deceased", False)
        and t[2].get("died") in (None, "null", "")
    ]
    historical = [t for t in teachers if t not in living]

    total = len(teachers)
    header = f"""---
id: {index_id}
title: "{title}"
description: "{total} teachers"
last_updated: "{TODAY}"
---

# {title}

**{total} teachers** &nbsp;|&nbsp; 🟢 {len(living)} living &nbsp;|&nbsp; ⚫ {len(historical)} historical

---

## Living Teachers

"""
    body = header
    for _, fname, data, _ in sorted(living, key=lambda x: x[0].lower()):
        body += teacher_entry(fname, data) + "\n\n"

    if historical:
        body += "---\n\n## Historical Teachers\n\n"
        for _, fname, data, _ in sorted(historical, key=lambda x: x[0].lower()):
            name = data.get("name", "")
            died = data.get("died")
            born = data.get("born")
            suffix = ""
            if born or died:
                b = str(born)[:4] if born and born != "null" else "?"
                d = str(died)[:4] if died and died != "null" else "?"
                suffix = f" ({b}–{d})"
            entry = teacher_entry(fname, data)
            entry = entry.replace(f"### [{name}]", f"### [{name}]{suffix}", 1)
            body += entry + "\n\n"

    return body


def main():
    configs = [
        (ROOT / "contemporary-nondual", "contemporary-nondual-index", "Contemporary Nondual (Western)"),
        (ROOT / "buddhist" / "zen", "buddhist--zen-index", "Buddhism — Zen & Chan (Western)"),
        (ROOT / "buddhist" / "tibetan", "buddhist--tibetan-index", "Buddhism — Tibetan & Vajrayana"),
        (ROOT / "buddhist" / "theravada", "buddhist--theravada-index", "Buddhism — Theravada"),
        (ROOT / "buddhist" / "mahayana", "buddhist--mahayana-index", "Buddhism — Mahayana"),
        (ROOT / "advaita-vedanta", "advaita-vedanta-index", "Advaita Vedanta"),
        (ROOT / "sufism", "sufism-index", "Sufism"),
        (ROOT / "christian-mysticism", "christian-mysticism-index", "Christian Mysticism"),
        (ROOT / "taoism", "taoism-index", "Taoism"),
        (ROOT / "other-traditions", "other-traditions-index", "Other Traditions"),
        (ROOT / "other-traditions" / "fourth-way", "other-traditions--fourth-way-index", "Fourth Way (Gurdjieff)"),
        (ROOT / "other-traditions" / "traditionalism", "other-traditions--traditionalism-index", "Traditionalism / Perennialism"),
        (ROOT / "other-traditions" / "theosophy", "other-traditions--theosophy-index", "Theosophy & Western Esoteric Revival"),
        (ROOT / "new-age", "new-age-index", "New Age"),
        (ROOT / "spiritual-influencers", "spiritual-influencers-index", "Spiritual Influencers"),
    ]
    for folder, idx_id, title in configs:
        if not folder.exists():
            continue
        content = build_index(folder, idx_id, title)
        (folder / "index.md").write_text(content, encoding="utf-8")
        count = len(list(folder.glob("*.md"))) - 1
        print(f"Updated {folder.relative_to(ROOT)}/index.md ({count} teachers)")


if __name__ == "__main__":
    main()
