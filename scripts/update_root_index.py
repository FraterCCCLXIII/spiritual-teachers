#!/usr/bin/env python3
"""Update root index.md summary counts from category indexes."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-06-01"


def count_teachers(folder: Path) -> tuple[int, int, int]:
    living = historical = 0
    for md in folder.glob("*.md"):
        if md.name == "index.md":
            continue
        text = md.read_text(encoding="utf-8")
        status = re.search(r"^status:\s*(\w+)", text, re.MULTILINE)
        died = re.search(r"^died:\s*(.+)$", text, re.MULTILINE)
        if status and status.group(1) == "deceased":
            historical += 1
        elif died and died.group(1).strip() not in ("null", ""):
            historical += 1
        else:
            living += 1
    return living + historical, living, historical


def main():
    categories = [
        ("advaita-vedanta", "Advaita Vedanta & Hindu Nondual"),
        ("buddhist/theravada", "Buddhism — Theravada"),
        ("buddhist/zen", "Buddhism — Zen & Chan (Western)"),
        ("buddhist/tibetan", "Buddhism — Tibetan & Vajrayana"),
        ("buddhist/mahayana", "Buddhism — Mahayana"),
        ("contemporary-nondual", "Contemporary Nondual (Western)"),
        ("taoism", "Taoism"),
        ("sufism", "Sufism"),
        ("christian-mysticism", "Christian Mysticism"),
        ("other-traditions", "Other Traditions"),
        ("new-age", "New Age"),
        ("spiritual-influencers", "Spiritual Influencers"),
    ]

    total = living_total = historical_total = 0
    browse_lines = []
    for rel, title in categories:
        folder = ROOT / rel
        if not folder.exists():
            continue
        t, l, h = count_teachers(folder)
        total += t
        living_total += l
        historical_total += h
        browse_lines.append(
            f"- [{title}](./{rel}/index.md) — **{t}** teachers ({l} living)"
        )

    index_path = ROOT / "index.md"
    content = index_path.read_text(encoding="utf-8")

    content = re.sub(
        r'description: "[^"]*"',
        f'description: "Comprehensive database of {total} spiritual teachers — nondual, Buddhist, Zen, Sufi, Christian Mysticism and more."',
        content,
        count=1,
    )
    content = re.sub(
        r'last_updated: "[^"]*"',
        f'last_updated: "{TODAY}"',
        content,
        count=1,
    )
    content = re.sub(
        r"\*\*\d+ teachers\*\* documented.*?historical\*\*",
        f"**{total} teachers** documented &nbsp;|&nbsp; 🟢 **{living_total} living** &nbsp;|&nbsp; ⚫ **{historical_total} deceased**",
        content,
        count=1,
    )

    browse_section = "## Browse by Tradition\n\n" + "\n".join(browse_lines) + "\n"
    content = re.sub(
        r"## Browse by Tradition\n\n.*?(?=\n---\n)",
        browse_section + "\n---\n",
        content,
        flags=re.DOTALL,
    )

    index_path.write_text(content, encoding="utf-8")
    print(f"Root index updated: {total} teachers ({living_total} living, {historical_total} historical)")


if __name__ == "__main__":
    main()
