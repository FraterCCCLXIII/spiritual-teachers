#!/usr/bin/env python3
"""Import scraped Namchak and FPMT teachers into Spiritual Teachers profiles."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-06-01"
DATA_FILE = Path(__file__).with_name("namchak-fpmt-teachers-scrape.json")
OUT_DIR = ROOT / "buddhist" / "tibetan"

sys.path.insert(0, str(Path(__file__).parent))
from import_dzogchen_teachers import build_indexes, make_profile, yaml_quote  # noqa: E402

SLUG_MAP = {
    "Gochen Tulku Sangak Rinpoche": "gochen-tulku-sangak-rinpoche",
    "Namchak Khen Rinpoche": "namchak-khen-rinpoche",
    "Lama Thubten Yeshe": "lama-thubten-yeshe",
    "Lama Thubten Zopa Rinpoche": "thubten-zopa-rinpoche",
    "Tenzin Gyatso, 14th Dalai Lama": "dalai-lama",
    "Khen Rinpoche Geshe Thubten Chonyi": "geshe-thubten-chonyi",
    "Gyumed Khensur Rinpoche Lobsang Jampa": "gyumed-khensur-lobsang-jampa",
    "Yangsi Rinpoche": "yangsi-rinpoche",
}

TAG_BY_SOURCE = {
    "namchak": "namchak-teachers-list",
    "fpmt_spiritual_director": "fpmt-teachers-list",
    "fpmt_resident": "fpmt-resident-teachers-list",
}


def resident_slug(entry: dict) -> str:
    base = SLUG_MAP.get(entry["name"]) or entry["slug"]
    if entry["source"] != "fpmt_resident":
        return base
    center = entry.get("center", "")
    if not center:
        return base
    center_bit = re.sub(r"[^a-z0-9]+", "-", center.lower()).strip("-")[:40]
    return f"{base}--{center_bit}" if center_bit else base


def entry_to_profile(entry: dict) -> dict:
    slug = resident_slug(entry)
    name = entry["name"]
    bio = entry.get("bio") or f"{name}. {entry.get('role', '')} at {entry.get('organization', '')}."
    paras = entry.get("bio_paragraphs") or [bio[:500]]
    tags = ["tibetan", "vajrayana", TAG_BY_SOURCE[entry["source"]], "site-scrape"]
    if entry["source"] == "namchak":
        tags.append("nyingma")
    if "fpmt" in entry["source"]:
        tags.append("gelug")
        tags.append("fpmt")

    centers = []
    if entry.get("center"):
        centers.append({"name": entry["center"], "location": entry.get("country", "")})

    location = entry.get("country") or ""
    if entry["source"] == "namchak":
        location = "Montana, USA / International"

    return {
        "slug": slug,
        "name": name,
        "born": "",
        "status": "living" if entry["source"] != "fpmt_spiritual_director" or slug != "lama-thubten-yeshe" else "deceased",
        "died": "1984" if slug == "lama-thubten-yeshe" else "",
        "nationality": "Tibetan" if "Geshe" in name or "Rinpoche" in name else "",
        "current_location": location,
        "associated_centers": centers,
        "website": entry.get("website") or entry.get("center_url") or entry.get("source_url", ""),
        "sub_tradition": entry.get("school", "Tibetan Buddhism"),
        "school": entry.get("school", ""),
        "bio": bio[:12000],
        "core_teachings": paras[:6] if paras else [entry.get("role", "")],
        "tags": tags,
        "profile_completeness": "full" if len(bio) > 200 else "partial",
        "sources": [entry.get("source_url", ""), entry.get("bio_pdf", ""), entry.get("photo_url", "")],
        "photo_url": entry.get("photo_url", ""),
        "teacher": entry.get("role", ""),
    }


def tailor_profile_content(content: str, entry: dict) -> str:
    list_tag = TAG_BY_SOURCE[entry["source"]]
    content = re.sub(r"  - dzogchen-teachers-list\n", f"  - {list_tag}\n", content)
    content = re.sub(r"  - dzogchen\n", "  - site-scrape\n", content)
    content = content.replace("List of Living Dzogchen Teachers", f"Official {entry.get('organization', entry['source'])} roster")
    photo = entry.get("photo_url", "")
    if photo:
        content = re.sub(r'^photo_url:.*$', f"photo_url: {yaml_quote(photo)}", content, count=1, flags=re.MULTILINE)
    role = entry.get("role", "")
    if role:
        if re.search(r"^teacher:", content, re.MULTILINE):
            content = re.sub(r"^teacher:.*$", f"teacher: {yaml_quote(role)}", content, count=1, flags=re.MULTILINE)
    footer = f"\n\nSource: [{entry.get('organization', entry['source'])}]({entry.get('source_url', '')})."
    if footer.strip() not in content:
        content = content.rstrip() + footer + "\n"
    return content


def ensure_tag(text: str, tag: str) -> str:
    if tag in text:
        return text
    if re.search(r"^tags:\s*\n", text, re.MULTILINE):
        return re.sub(r"^(tags:\s*\n(?:  - .+\n)+)", rf"\1  - {tag}\n", text, count=1, flags=re.MULTILINE)
    return text


def enrich_existing(path: Path, entry: dict, profile: dict) -> bool:
    text = path.read_text(encoding="utf-8")
    original = text
    photo = entry.get("photo_url", "")
    if photo and re.search(r'^photo_url:\s*""', text, re.MULTILINE):
        text = re.sub(r'^photo_url:\s*""', f"photo_url: {yaml_quote(photo)}", text, count=1, flags=re.MULTILINE)
    for tag in profile.get("tags", []):
        text = ensure_tag(text, tag)
    text = re.sub(r'^last_updated: "[^"]*"', f'last_updated: "{TODAY}"', text, count=1, flags=re.MULTILINE)
    if text != original:
        path.write_text(text, encoding="utf-8")
        return True
    return False


def write_list_pages(teachers: list[dict]) -> None:
    groups = {
        "namchak": ("Namchak Teachers", "namchak-teachers-list"),
        "fpmt_spiritual_director": ("FPMT Founders & Spiritual Directors", "fpmt-teachers-list"),
        "fpmt_resident": ("FPMT Resident Teachers", "fpmt-resident-teachers-list"),
    }
    for source, (title, list_id) in groups.items():
        rows = [t for t in teachers if t["source"] == source]
        if not rows:
            continue
        lines = [
            "---",
            f"id: {list_id}",
            f'title: "{title}"',
            f'description: "Teachers scraped from {source.replace("_", " ")}."',
            f'last_updated: "{TODAY}"',
            "---",
            "",
            f"# {title}",
            "",
            f"**{len(rows)} teachers** scraped from official organization pages.",
            "",
            "| Name | Role / Center | Photo | Profile |",
            "|------|-------------|-------|---------|",
        ]
        for t in sorted(rows, key=lambda x: x["name"]):
            slug = resident_slug(t)
            photo = t.get("photo_url", "")
            photo_cell = f"[photo]({photo})" if photo else "—"
            meta = t.get("role", "")
            if t.get("center"):
                meta = f"{meta} · {t['center']}"
            lines.append(f"| {t['name']} | {meta} | {photo_cell} | [{t['name']}](./{slug}.md) |")
        (OUT_DIR / f"{list_id}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    by_id = build_indexes()
    report = {"created": [], "enriched": [], "skipped": []}

    for entry in data["teachers"]:
        profile = entry_to_profile(entry)
        slug = profile["slug"]
        path = OUT_DIR / f"{slug}.md"
        existing = by_id.get(slug)

        if existing and existing.exists():
            if enrich_existing(existing, entry, profile):
                report["enriched"].append(slug)
            else:
                report["skipped"].append(slug)
            continue

        if path.exists() and slug not in by_id:
            existing = path

        if existing and existing.exists() and existing.read_text(encoding="utf-8").count("---") >= 2:
            front = existing.read_text(encoding="utf-8").split("---", 2)[1]
            if "profile_completeness: full" in front and len(entry.get("bio", "")) < 300:
                if enrich_existing(existing, entry, profile):
                    report["enriched"].append(slug)
                else:
                    report["skipped"].append(slug)
                continue

        content = tailor_profile_content(make_profile(profile), entry)
        path.write_text(content, encoding="utf-8")
        by_id[slug] = path
        report["created"].append(slug)

    write_list_pages(data["teachers"])

    report_path = ROOT / "scripts" / "namchak-fpmt-import-report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: len(v) for k, v in report.items()}, indent=2))

    subprocess.run([sys.executable, str(ROOT / "scripts" / "update_indexes.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "update_root_index.py")], check=True)


if __name__ == "__main__":
    main()
