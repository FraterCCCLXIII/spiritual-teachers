#!/usr/bin/env python3
"""Import unmatched Rawlinson directory teachers into the corpus."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-06-01"
REPORT = Path(__file__).resolve().parent / "rawlinson-crossref-report.json"
RAWLINSON_TAG = "rawlinson-enlightened-masters"
RAWLINSON_SOURCES = [
    "https://archive.org/details/bookofenlightene00rawl",
    "Andrew Rawlinson, The Book of Enlightened Masters (1997), Open Court",
]

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_teachers import slugify, yaml_escape  # noqa: E402
from rawlinson_missing_profiles import PROFILES  # noqa: E402


def make_page(
    *,
    id_: str,
    name: str,
    folder: str,
    primary_tradition: str,
    sub_tradition: str,
    website: str = "",
    core_teachings: list[str],
    bio: str,
    known_also_as: list[str] | None = None,
    born: str | None = None,
    died: str | None = None,
    status: str = "living",
    birth_place: str = "",
    nationality: str = "",
    associated_centers: list[dict] | None = None,
    lineage_chain: list[str] | None = None,
    teacher: str = "",
    influenced_by: list[str] | None = None,
    tags: list[str] | None = None,
    docusaurus_category: str = "",
    nondual_emphasis: str = "moderate",
    profile_completeness: str = "partial",
    sources: list[str] | None = None,
    books: list[dict] | None = None,
    dharma_transmission: bool | None = None,
    era: str = "contemporary",
) -> str:
    if not docusaurus_category:
        docusaurus_category = folder
    if not tags:
        tags = [t for t in folder.split("/") if t]
    if RAWLINSON_TAG not in tags:
        tags = [*tags, RAWLINSON_TAG]
    if not sources:
        sources = list(RAWLINSON_SOURCES)

    aliases = known_also_as or []
    lines = [
        "---",
        f"id: {id_}",
        f"name: {name}",
        "known_also_as:",
    ]
    if aliases:
        for a in aliases:
            lines.append(f"  - {yaml_escape(a)}")
    else:
        lines.append("  []")
    lines.extend([
        'photo_url: ""',
        f"born: {born if born else 'null'}",
        f"died: {died if died else 'null'}",
        f"status: {status}",
    ])
    if nationality:
        lines.append(f"nationality: {nationality}")
    if birth_place:
        lines.append(f"birth_place: {yaml_escape(birth_place)}")
    if associated_centers:
        lines.append("associated_centers:")
        for c in associated_centers:
            lines.append(f"  - name: {yaml_escape(c['name'])}")
            if c.get("location"):
                lines.append(f"    location: {yaml_escape(c['location'])}")
    lines.extend([
        f"primary_tradition: {primary_tradition}",
        f"sub_tradition: {sub_tradition}",
    ])
    if lineage_chain:
        lines.append("lineage_chain:")
        for item in lineage_chain:
            lines.append(f"  - {yaml_escape(item)}")
    if teacher:
        lines.append(f"teacher: {yaml_escape(teacher)}")
    if dharma_transmission is not None:
        lines.append(f"dharma_transmission: {'true' if dharma_transmission else 'false'}")
    lines.append("core_teachings:")
    for t in core_teachings:
        lines.append(f"  - {yaml_escape(t)}")
    lines.append('approach: "Talks, meetings, writing, retreats"')
    lines.append("teaching_style: [talk, dialogue, writing, retreat]")
    lines.append("key_concepts: []")
    lines.append("languages_spoken: [English]")
    lines.append("languages_taught_in: [English]")
    if website:
        lines.append(f"website: {yaml_escape(website)}")
    lines.append("online_teachings: true")
    if books:
        lines.append("books:")
        for b in books:
            lines.append(f"  - title: {yaml_escape(b['title'])}")
            if b.get("year"):
                lines.append(f"    year: {b['year']}")
    if influenced_by:
        lines.append("influenced_by:")
        for inf in influenced_by:
            lines.append(f"  - {yaml_escape(inf)}")
    lines.append("tags:")
    for tag in tags:
        lines.append(f"  - {tag}")
    lines.append(f"era: {era}")
    lines.append(f"nondual_emphasis: {nondual_emphasis}")
    lines.append(f"docusaurus_category: {docusaurus_category}")
    lines.append(f"profile_completeness: {profile_completeness}")
    lines.append(f"last_updated: {yaml_escape(TODAY)}")
    lines.append("sources:")
    for s in sources:
        lines.append(f"  - {yaml_escape(s)}")
    lines.extend(["---", "", f"# {name}", "", bio])
    return "\n".join(lines) + "\n"


NEW_SUBFOLDERS = {
    "other-traditions/fourth-way": {
        "label": "Fourth Way",
        "position": 1,
        "title": "Fourth Way",
        "description": "Gurdjieff–Ouspensky lineage and related Western esoteric schools",
        "blurb": (
            "Western teachers in the Fourth Way tradition inaugurated by George Gurdjieff "
            "and systematized by P.D. Ouspensky—self-observation, conscious labor, and "
            "the possibility of awakening within ordinary life."
        ),
    },
    "other-traditions/traditionalism": {
        "label": "Traditionalism",
        "position": 2,
        "title": "Traditionalism",
        "description": "Perennialist and traditionalist teachers (Guénon, Schuon, Burckhardt)",
        "blurb": (
            "Figures associated with the perennial philosophy and traditionalism—"
            "affirming transcendent unity behind authentic religious forms while "
            "critiquing modern spiritual eclecticism."
        ),
    },
    "other-traditions/theosophy": {
        "label": "Theosophy",
        "position": 3,
        "title": "Theosophy",
        "description": "Theosophical Society founders and related Western esoteric movements",
        "blurb": (
            "Western esoteric teachers linked to the Theosophical movement and its "
            "influence on modern spirituality, Eastern-Western dialogue, and the "
            "emergence of Western teachers in Eastern traditions."
        ),
    },
}


def ensure_subfolder(folder: str) -> None:
    if folder not in NEW_SUBFOLDERS:
        return
    meta = NEW_SUBFOLDERS[folder]
    path = ROOT / folder
    path.mkdir(parents=True, exist_ok=True)
    cat = path / "_category_.json"
    if not cat.exists():
        slug = folder.replace("/", "--")
        cat.write_text(
            json.dumps(
                {
                    "label": meta["label"],
                    "position": meta["position"],
                    "link": {"type": "doc", "id": f"{slug}-index"},
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    idx = path / "index.md"
    if not idx.exists():
        slug = folder.replace("/", "--")
        idx.write_text(
            f"""---
id: {slug}-index
title: "{meta['title']}"
description: "{meta['description']}"
last_updated: "{TODAY}"
---

# {meta['title']}

{meta['blurb']}

---
""",
            encoding="utf-8",
        )


def main() -> None:
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    unmatched_names = [e["rawlinson_name"] for e in report["unmatched"]]
    created: list[str] = []
    skipped: list[str] = []

    for raw_name in unmatched_names:
        if raw_name not in PROFILES:
            skipped.append(f"{raw_name} (no profile data)")
            continue
        p = PROFILES[raw_name]
        folder = p["folder"]
        id_ = p.get("id_") or slugify(p["name"])
        path = ROOT / folder / f"{id_}.md"
        if path.exists():
            skipped.append(str(path.relative_to(ROOT)))
            continue
        ensure_subfolder(folder)
        path.parent.mkdir(parents=True, exist_ok=True)
        bio = "\n\n".join(p["bio"])
        content = make_page(
            id_=id_,
            name=p["name"],
            folder=folder,
            primary_tradition=p["primary_tradition"],
            sub_tradition=p["sub_tradition"],
            website=p.get("website", ""),
            core_teachings=p["core_teachings"],
            bio=bio,
            known_also_as=p.get("known_also_as"),
            born=p.get("born"),
            died=p.get("died"),
            status=p.get("status", "living"),
            birth_place=p.get("birth_place", ""),
            nationality=p.get("nationality", ""),
            associated_centers=p.get("associated_centers"),
            lineage_chain=p.get("lineage_chain"),
            teacher=p.get("teacher", ""),
            influenced_by=p.get("influenced_by"),
            tags=p.get("tags"),
            docusaurus_category=p.get("docusaurus_category", folder),
            nondual_emphasis=p.get("nondual_emphasis", "moderate"),
            profile_completeness=p.get("profile_completeness", "partial"),
            sources=p.get("sources"),
            books=p.get("books"),
            dharma_transmission=p.get("dharma_transmission"),
            era=p.get("era", "contemporary" if p.get("status") != "deceased" else "modern"),
        )
        path.write_text(content, encoding="utf-8")
        created.append(str(path.relative_to(ROOT)))

    print(f"Created {len(created)} profiles")
    for c in created:
        print(f"  + {c}")
    print(f"\nSkipped {len(skipped)}")
    for s in skipped:
        print(f"  - {s}")


if __name__ == "__main__":
    main()
