#!/usr/bin/env python3
"""Import Rabten transmission lineage scrape into teacher profiles."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-06-01"
DATA_FILE = Path(__file__).with_name("rabten-transmission-scrape.json")
OUT_DIR = ROOT / "buddhist" / "tibetan"
LIST_TAG = "rabten-transmission-list"

sys.path.insert(0, str(Path(__file__).parent))
from import_dzogchen_teachers import build_indexes, make_profile, yaml_quote  # noqa: E402


def entry_to_profile(entry: dict) -> dict:
    paras = entry.get("bio_paragraphs") or [entry.get("bio", "")]
    return {
        "slug": entry["slug"],
        "name": entry["name"],
        "known_also_as": entry.get("known_also_as", []),
        "born": entry.get("born") or "",
        "died": entry.get("died") or "",
        "status": entry.get("status", "living"),
        "nationality": "Tibetan",
        "current_location": "Europe / International" if entry["status"] == "living" else "Tibet / India",
        "website": entry.get("website") or entry.get("source_url", ""),
        "sub_tradition": "Tibetan / Vajrayana / Gelug",
        "school": "Gelug",
        "teacher": entry.get("role", ""),
        "bio": entry.get("bio", ""),
        "core_teachings": paras[:8],
        "tags": ["site-scrape", "tibetan", "gelug", "rabten", LIST_TAG],
        "profile_completeness": "full" if len(entry.get("bio", "")) > 300 else "partial",
        "sources": [entry.get("source_url", ""), entry.get("website", ""), entry.get("photo_url", "")],
        "photo_url": entry.get("photo_url", ""),
    }


def tailor(content: str, entry: dict) -> str:
    content = re.sub(r"  - dzogchen-teachers-list\n", f"  - {LIST_TAG}\n", content)
    content = re.sub(r"  - dzogchen\n", "  - gelug\n", content)
    content = content.replace("Dzogchen", "Gelug")
    content = content.replace("Rigpa", "Lamrim")
    photo = entry.get("photo_url", "")
    if photo:
        content = re.sub(r"^photo_url:.*$", f"photo_url: {yaml_quote(photo)}", content, count=1, flags=re.MULTILINE)
    if entry.get("known_also_as"):
        aliases = ", ".join(yaml_quote(a) for a in entry["known_also_as"])
        if "known_also_as:" not in content:
            content = re.sub(
                r"^(name: .+\n)",
                rf"\1known_also_as: [{aliases}]\n",
                content,
                count=1,
                flags=re.MULTILINE,
            )
    footer = f"\n\nSource: [Rabten Choeling transmission lineage]({entry.get('source_url')})."
    if footer.strip() not in content:
        content = content.rstrip() + footer + "\n"
    return content


def is_stub(text: str) -> bool:
    return "profile_completeness: stub" in text or "wikipedia-import" in text


def enrich(path: Path, entry: dict, profile: dict) -> bool:
    text = path.read_text(encoding="utf-8")
    original = text
    if entry.get("photo_url") and re.search(r'^photo_url:\s*""', text, re.MULTILINE):
        text = re.sub(r'^photo_url:\s*""', f"photo_url: {yaml_quote(entry['photo_url'])}", text, count=1, flags=re.MULTILINE)
    for field, key in (("born", "born"), ("died", "died"), ("status", "status")):
        val = profile.get(key) or entry.get(key)
        if val and re.search(rf"^{field}:\s*(null|unknown|\"\"|$)", text, re.MULTILINE):
            text = re.sub(rf"^{field}:.*$", f'{field}: {yaml_quote(str(val)) if field != "status" else val}', text, count=1, flags=re.MULTILINE)
    if len(entry.get("bio", "")) > 400 and is_stub(text):
        return False  # caller should replace stub
    for tag in profile.get("tags", []):
        if tag not in text:
            text = re.sub(r"^(tags:\s*\n(?:  - .+\n)+)", rf"\1  - {tag}\n", text, count=1, flags=re.MULTILINE)
    text = re.sub(r'^last_updated: "[^"]*"', f'last_updated: "{TODAY}"', text, count=1, flags=re.MULTILINE)
    if text != original:
        path.write_text(text, encoding="utf-8")
        return True
    return False


def write_list(data: dict) -> None:
    intro = data.get("lineage_intro", {})
    lines = [
        "---",
        f"id: {LIST_TAG}",
        'title: "Rabten Transmission Lineage"',
        'description: "Gelug lineage teachers from Rabten Choeling (rabten.eu)."',
        f'last_updated: "{TODAY}"',
        "---",
        "",
        "# The Continuation of Buddha's Teachings",
        "",
        "Lineage roster from [Rabten Choeling](https://www.rabten.eu/Transmission_en.htm).",
        "",
    ]
    if intro.get("intro"):
        lines.extend([intro["intro"], "", "---", ""])
    lines.extend([
        "| Name | Role | Born | Photo | Profile |",
        "|------|------|------|-------|---------|",
    ])
    for t in data["teachers"]:
        photo = t.get("photo_url", "")
        photo_cell = f"[photo]({photo})" if photo else "—"
        born = t.get("born") or "—"
        status = " ⚫" if t.get("status") == "deceased" else ""
        lines.append(
            f"| {t['name']}{status} | {t.get('role', '')} | {born} | {photo_cell} | [{t['name']}](./{t['slug']}.md) |"
        )
    (OUT_DIR / f"{LIST_TAG}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    by_id = build_indexes()
    report = {"created": [], "replaced_stub": [], "enriched": [], "unchanged": []}

    for entry in data["teachers"]:
        profile = entry_to_profile(entry)
        slug = profile["slug"]
        path = OUT_DIR / f"{slug}.md"
        existing = by_id.get(slug) or (path if path.exists() else None)

        if existing and existing.exists():
            text = existing.read_text(encoding="utf-8")
            should_refresh = len(entry.get("bio", "")) > 200 and (
                is_stub(text) or "â" in text or "Ã" in text or LIST_TAG not in text
            )
            if should_refresh:
                content = tailor(make_profile(profile), entry)
                existing.write_text(content, encoding="utf-8")
                if is_stub(text):
                    report["replaced_stub"].append(slug)
                else:
                    report["enriched"].append(slug)
                continue
            if enrich(existing, entry, profile):
                report["enriched"].append(slug)
            else:
                report["unchanged"].append(slug)
            continue

        content = tailor(make_profile(profile), entry)
        path.write_text(content, encoding="utf-8")
        report["created"].append(slug)

    write_list(data)
    report_path = ROOT / "scripts" / "rabten-transmission-import-report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: len(v) for k, v in report.items()}, indent=2))

    subprocess.run([sys.executable, str(ROOT / "scripts" / "update_indexes.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "update_root_index.py")], check=True)


if __name__ == "__main__":
    main()
