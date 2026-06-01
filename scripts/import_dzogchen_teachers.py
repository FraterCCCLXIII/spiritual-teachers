#!/usr/bin/env python3
"""Import living Dzogchen teachers from Reddit r/streamentry 2019 list + Mandalas Life bios."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-06-01"
SOURCE_REDDIT = "https://www.reddit.com/r/streamentry/comments/dzogchen-teachers-list-2019/"
SOURCE_MANDALA = "https://mandalas.life/list/list-of-well-known-dzogchen-teachers/"
TAG = "dzogchen-teachers-list"
DATA_FILE = Path(__file__).with_name("dzogchen_teachers.json")


def yaml_quote(value: str) -> str:
    if re.search(r'[:#\[\]{}&*!|>\'"%@`]', value) or value.startswith(("-", " ")):
        return json.dumps(value)
    return value


def build_indexes() -> dict[str, Path]:
    by_id: dict[str, Path] = {}
    for md in ROOT.rglob("*.md"):
        if md.name in ("index.md", "TAXONOMY.md", "README.md") or md.name.startswith("book-of-"):
            continue
        text = md.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"^id:\s*(.+?)\s*$", text, re.MULTILINE)
        if m:
            by_id[m.group(1).strip().strip('"')] = md
    return by_id


def parse_completeness(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    m = re.search(r"^profile_completeness:\s*(\S+)", text, re.MULTILINE)
    return m.group(1) if m else "stub"


def make_profile(entry: dict) -> str:
    slug = entry["slug"]
    name = entry["name"]
    aliases = entry.get("known_also_as", [])
    born = entry.get("born")
    died = entry.get("died")
    status = entry.get("status", "living")
    nationality = entry.get("nationality", "")
    birth_place = entry.get("birth_place", "")
    location = entry.get("current_location", "")
    sub = entry.get("sub_tradition", "Tibetan / Vajrayana / Dzogchen")
    school = entry.get("school", "")
    teacher = entry.get("teacher", "")
    teachings = entry.get("core_teachings", [])
    bio = entry.get("bio", "")
    website = entry.get("website", "")
    youtube = entry.get("youtube", "")
    online = entry.get("online_teachings", True)
    tags = list(dict.fromkeys(["dzogchen", "tibetan", "vajrayana", TAG, *entry.get("tags", [])]))
    sources = list(dict.fromkeys([SOURCE_MANDALA, SOURCE_REDDIT, *entry.get("sources", [])]))
    completeness = entry.get("profile_completeness", "full")
    dharma = entry.get("dharma_transmission", True)
    centers = entry.get("associated_centers", [])

    born_line = f'born: "{born}"' if born else "born: null"
    died_line = "died: null" if status == "living" else (f'died: "{died}"' if died else 'died: ""')
    alias_line = ""
    if aliases:
        items = ", ".join(yaml_quote(a) for a in aliases)
        alias_line = f"known_also_as: [{items}]\n"

    centers_block = ""
    if centers:
        centers_block = "associated_centers:\n" + "\n".join(
            f'  - name: {yaml_quote(c["name"])}\n    location: {yaml_quote(c["location"])}'
            for c in centers
        ) + "\n"

    teachings_block = "core_teachings:\n" + "\n".join(f"  - {yaml_quote(t)}" for t in teachings) + "\n"
    tags_block = "tags:\n" + "\n".join(f"  - {t}" for t in tags) + "\n"
    sources_block = "sources:\n" + "\n".join(f"  - {yaml_quote(s)}" for s in sources if s) + "\n"
    website_line = f"website: {yaml_quote(website)}\n" if website else 'website: ""\n'
    youtube_line = f"youtube: {yaml_quote(youtube)}\n" if youtube else ""

    return f"""---
id: {slug}
name: {yaml_quote(name)}
{alias_line}photo_url: ""
{born_line}
{died_line}
status: {status}
nationality: {yaml_quote(nationality)}
birth_place: {yaml_quote(birth_place)}
current_location: {yaml_quote(location)}
{centers_block}primary_tradition: Buddhism
sub_tradition: {yaml_quote(sub)}
school: {yaml_quote(school)}
lineage_chain: []
teacher: {yaml_quote(teacher)}
dharma_transmission: {"true" if dharma else "false"}
{teachings_block}approach: {yaml_quote(entry.get("approach", "Retreats, teachings, and online programs"))}
teaching_style: [{", ".join(entry.get("teaching_style", ["retreat", "online"]))}]
key_concepts:
  - Dzogchen
  - Rigpa
languages_spoken: {entry.get("languages_spoken", ["Tibetan", "English"])}
languages_taught_in: {entry.get("languages_taught_in", ["English", "Tibetan"])}
{website_line}{youtube_line}online_teachings: {"true" if online else "false"}
{tags_block}era: contemporary
nondual_emphasis: high
docusaurus_category: buddhist/tibetan
profile_completeness: {completeness}
last_updated: "{TODAY}"
{sources_block}---

# {name}

{bio}

Featured on the [List of Living Dzogchen Teachers (2019)]({SOURCE_REDDIT}) and [Mandalas Life Dzogchen Teachers]({SOURCE_MANDALA}).
"""


def add_tag_to_existing(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    changed = False
    for src in (SOURCE_MANDALA, SOURCE_REDDIT):
        if src not in text:
            if re.search(r"^sources:\s*\n", text, re.MULTILINE):
                text = re.sub(
                    r"^(sources:\s*\n(?:  - .+\n)*)",
                    lambda m: m.group(1) + f"  - {yaml_quote(src)}\n",
                    text,
                    count=1,
                    flags=re.MULTILINE,
                )
            changed = True
    if TAG not in text:
        if re.search(r"^tags:\s*\n", text, re.MULTILINE):
            text = re.sub(r"^(tags:\s*\n(?:  - .+\n)+)", rf"\1  - {TAG}\n", text, count=1, flags=re.MULTILINE)
        elif re.search(r"^tags:\s*\[", text, re.MULTILINE):
            text = re.sub(r"^tags:\s*\[(.*)\]", rf"tags: [\1, {TAG}]", text, count=1, flags=re.MULTILINE)
        changed = True
    if changed:
        text = re.sub(r'^last_updated: "[^"]*"', f'last_updated: "{TODAY}"', text, count=1, flags=re.MULTILINE)
        path.write_text(text, encoding="utf-8")
    return changed


def main() -> None:
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    by_id = build_indexes()
    report: dict[str, list] = {"created": [], "updated": [], "tagged_only": [], "skipped_full": []}

    for entry in data["teachers"]:
        slug = entry["slug"]
        update_slug = entry.get("update_slug")
        existing = by_id.get(update_slug) if update_slug else by_id.get(slug)

        if existing and parse_completeness(existing) == "full":
            if add_tag_to_existing(existing):
                report["tagged_only"].append({"slug": update_slug or slug, "reason": "full profile tagged"})
            else:
                report["skipped_full"].append(update_slug or slug)
            continue

        if existing:
            out_path = existing
            # Preserve stable id when enriching an existing stub
            text = existing.read_text(encoding="utf-8")
            id_m = re.search(r"^id:\s*(.+?)\s*$", text, re.MULTILINE)
            if id_m:
                entry = dict(entry)
                entry["slug"] = id_m.group(1).strip().strip('"')
        else:
            out_path = ROOT / "buddhist" / "tibetan" / f"{slug}.md"

        out_path.parent.mkdir(parents=True, exist_ok=True)
        content = make_profile(entry)
        is_new = not out_path.exists()
        out_path.write_text(content, encoding="utf-8")
        by_id[entry["slug"]] = out_path
        if is_new:
            report["created"].append(slug)
        else:
            report["updated"].append(update_slug or slug)

    report_path = ROOT / "scripts" / "dzogchen-teachers-import-report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: len(v) for k, v in report.items()}, indent=2))
    print(f"Report: {report_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
