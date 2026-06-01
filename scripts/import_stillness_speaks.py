#!/usr/bin/env python3
"""Import and cross-reference Stillness Speaks teachers (stillnessspeaks.com/teachers/)."""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-06-01"
SOURCE_URL = "https://www.stillnessspeaks.com/teachers/"
STILLNESS_TAG = "stillness-speaks"

# (stillness_name, slug, folder, sub_tradition, bio, website, status, extra_aliases)
# slug=None means create new profile using slugified stillness_name
Existing = tuple[str, str | None, list[str]]
New = tuple[str, str, str, str, str, str, str, list[str]]

STILLNESS_TEACHERS: list[dict[str, object]] = [
    {"name": "Ramana Maharshi", "slug": "ramana-maharshi", "aliases": []},
    {"name": "Bob Thurman", "slug": "robert-thurman", "aliases": ["Bob Thurman"], "create": True,
     "folder": "buddhist/tibetan", "sub_tradition": "Tibetan Buddhism",
     "bio": "First Westerner ordained by the Dalai Lama; leading American expert on Tibetan Buddhism.",
     "website": "https://bobthurman.com/", "status": "living"},
    {"name": "Rumi", "slug": "rumi", "aliases": []},
    {"name": "David Loy", "slug": "david-loy", "aliases": []},
    {"name": "Nisargadatta Maharaj", "slug": "nisargadatta-maharaj", "aliases": []},
    {"name": "Gautama Buddha", "slug": "siddhartha-gautama", "aliases": ["Gautama Buddha", "Shakyamuni Buddha"]},
    {"name": "Stan Grof", "slug": "stanislav-grof", "aliases": ["Stan Grof"]},
    {"name": "Henry Shukman", "slug": "henry-shukman", "aliases": []},
    {"name": "Atmananda Krishna Menon", "slug": "atmananda-krishna-menon", "aliases": []},
    {"name": "H.H. Dalai Lama", "slug": "dalai-lama", "aliases": ["Dalai Lama", "Tenzin Gyatso"]},
    {"name": "Peter Russell", "slug": "peter-russell", "aliases": [], "create": True,
     "folder": "contemporary-nondual", "sub_tradition": "Science & Consciousness",
     "bio": "Mathematician, physicist, and author exploring the intersection of science and consciousness.",
     "website": "https://www.peterussell.com/", "status": "living"},
    {"name": "Thích Nhất Hạnh", "slug": "thich-nhat-hanh", "aliases": ["Thich Nhat Hanh"]},
    {"name": "Swami Lakshmanjoo", "slug": "swami-lakshmanjoo", "aliases": [], "create": True,
     "folder": "advaita-vedanta", "sub_tradition": "Kashmir Shaivism",
     "bio": "Last master in an unbroken chain of Kashmir Shaivism; dedicated his life to its oral tradition.",
     "website": "https://www.lakshmanjoo.org/", "status": "deceased"},
    {"name": "Joan Halifax", "slug": "joan-halifax", "aliases": []},
    {"name": "Papaji", "slug": "hwl-poonja", "aliases": ["H.W.L. Poonja", "Poonjaji"]},
    {"name": "Ryoun Yamada", "slug": "masamichi-yamada", "aliases": ["Masamichi Yamada", "Ryoun Yamada", "Ryoun Roshi"]},
    {"name": "Eckhart Tolle", "slug": "eckhart-tolle", "aliases": []},
    {"name": "Adyashanti", "slug": "adyashanti", "aliases": []},
    {"name": "Wei Wu Wei", "slug": "wei-wu-wei", "aliases": []},
    {"name": "Paul Hedderman", "slug": "paul-hedderman", "aliases": []},
    {"name": "Alan Watts", "slug": "alan-watts", "aliases": []},
    {"name": "Gangaji", "slug": "gangaji", "aliases": []},
    {"name": "Pamela Wilson", "slug": "pamela-wilson", "aliases": []},
    {"name": "Greg Goode", "slug": "greg-goode", "aliases": []},
    {"name": "Steven Harrison", "slug": "steven-harrison", "aliases": [], "create": True,
     "folder": "contemporary-nondual", "sub_tradition": "Independent / Western",
     "bio": "Author of Doing Nothing; international speaker on consciousness, relationship, and alternative education.",
     "website": "https://www.doingnothing.com/", "status": "living"},
    {"name": "Francis Lucille", "slug": "francis-lucille", "aliases": []},
    {"name": "Robert Adams", "slug": "robert-adams", "aliases": []},
    {"name": "Ellen Emmet", "slug": "ellen-emmet", "aliases": [], "create": True,
     "folder": "contemporary-nondual", "sub_tradition": "Direct Path / Yoga",
     "bio": "Brings yoga, dance, and movement into the investigation of one's true nature.",
     "website": "https://www.ellenemmet.com/", "status": "living"},
    {"name": "Peter Dziuban", "slug": "peter-dziuban", "aliases": [], "create": True,
     "folder": "contemporary-nondual", "sub_tradition": "Consciousness / Nonduality",
     "bio": "Author of Consciousness Is All; lecturer on awareness, consciousness, and spirituality.",
     "website": "https://www.consciousnessisall.com/", "status": "living"},
    {"name": "Rupert Spira", "slug": "rupert-spira", "aliases": []},
    {"name": "Mooji", "slug": "mooji", "aliases": []},
    {"name": "Jean Klein", "slug": "jean-klein", "aliases": []},
    {"name": "Elias Amidon", "slug": "elias-amidon", "aliases": [], "create": True,
     "folder": "sufism", "sub_tradition": "Sufi Way",
     "bio": "Spiritual director (Pir) of the Sufi Way since 2004; architect, professor, and peace activist.",
     "website": "https://www.sufiway.org/", "status": "living"},
    {"name": "Kazuaki Tanahashi", "slug": "kazuaki-tanahashi", "aliases": [], "create": True,
     "folder": "buddhist/zen", "sub_tradition": "Zen / Calligraphy",
     "bio": "Zen teacher, calligrapher, and translator of Dogen and other Buddhist texts.",
     "website": "https://www.brushmind.net/", "status": "living"},
    {"name": "Jeff Foster", "slug": "jeff-foster", "aliases": []},
    {"name": "Richard Rohr", "slug": "richard-rohr", "aliases": []},
    {"name": "Amoda Maa", "slug": "amoda-maa", "aliases": []},
    {"name": "John D. Dunne", "slug": "john-d-dunne", "aliases": ["John Dunne"], "create": True,
     "folder": "buddhist/mahayana", "sub_tradition": "Buddhist philosophy / Contemplative science",
     "bio": "Scholar of Buddhist philosophy and contemplative practice in dialogue with cognitive science.",
     "website": "https://philosophy.nd.edu/people/john-d-dunne/", "status": "living"},
    {"name": "Shinzen Young", "slug": "shinzen-young", "aliases": []},
    {"name": "Joan Tollifson", "slug": "joan-tollifson", "aliases": []},
    {"name": "Robert Rabbin", "slug": "robert-rabbin", "aliases": [], "create": True,
     "folder": "contemporary-nondual", "sub_tradition": "Independent / Western",
     "bio": "Passionate teacher, storyteller, and lifelong lover of truth.",
     "website": "https://robertrabbin.com/", "status": "deceased"},
    {"name": "Richard Davidson", "slug": "richard-davidson", "aliases": [], "create": True,
     "folder": "spiritual-influencers", "sub_tradition": "Contemplative neuroscience",
     "bio": "Neuroscientist popularizing happiness and compassion as trainable skills.",
     "website": "https://centerhealthyminds.org/", "status": "living"},
    {"name": "Scott Kiloby", "slug": "scott-kiloby", "aliases": []},
    {"name": "David Eagleman", "slug": "david-eagleman", "aliases": [], "create": True,
     "folder": "spiritual-influencers", "sub_tradition": "Neuroscience / Consciousness",
     "bio": "Neuroscientist known for work on brain plasticity, time perception, and sensory substitution.",
     "website": "https://www.eagleman.com/", "status": "living"},
    {"name": "Llewellyn Vaughan-Lee", "slug": "llewellyn-vaughan-lee", "aliases": []},
    {"name": "Evan Thompson", "slug": "evan-thompson", "aliases": [], "create": True,
     "folder": "buddhist/mahayana", "sub_tradition": "Buddhist philosophy / Cognitive science",
     "bio": "Philosopher integrating subjective experience and scientific understanding in pursuit of truth.",
     "website": "https://evanthompson.net/", "status": "living"},
    {"name": "Hakuun Yasutani", "slug": "hakuun-yasutani", "aliases": [], "create": True,
     "folder": "buddhist/zen", "sub_tradition": "Zen / Sanbo Kyodan",
     "bio": "Founder of the Sanbo Kyodan school; emphasized kensho as the start of real Zen practice.",
     "website": "", "status": "deceased"},
    {"name": "A. H. Almaas", "slug": "hameed-ali", "aliases": ["Hameed Ali", "Almaas"]},
    {"name": "Stanley Sobottka", "slug": "stanley-sobottka", "aliases": [], "create": True,
     "folder": "other-traditions", "sub_tradition": "Consciousness & Physics",
     "bio": "Professor Emeritus in Physics at UVA; focused on the relationship between consciousness and physics.",
     "website": "https://faculty.virginia.edu/consciousness/", "status": "deceased"},
]


def yaml_quote(value: str) -> str:
    if re.search(r'[:#\[\]{}&*!|>\'"%@`]', value) or value.startswith(("-", " ")):
        return json.dumps(value)
    return value


def tradition_label(folder: str) -> str:
    labels = {
        "advaita-vedanta": "Advaita Vedanta",
        "buddhist/zen": "Buddhism",
        "buddhist/tibetan": "Buddhism",
        "buddhist/theravada": "Buddhism",
        "buddhist/mahayana": "Buddhism",
        "contemporary-nondual": "Contemporary Nondual",
        "sufism": "Sufism",
        "taoism": "Taoism",
        "christian-mysticism": "Christian Mysticism",
        "other-traditions": "Other Traditions",
        "new-age": "New Age",
        "spiritual-influencers": "Spiritual Influences",
    }
    return labels.get(folder, folder.replace("/", " / ").title())


def category_tag(folder: str) -> str:
    if folder.startswith("buddhist/"):
        return "buddhism"
    if folder == "spiritual-influencers":
        return "spiritual-influencer"
    return folder.split("/")[-1]


def build_indexes() -> dict[str, Path]:
    by_id: dict[str, Path] = {}
    for md in ROOT.rglob("*.md"):
        if md.name in ("index.md", "TAXONOMY.md", "README.md") or md.name.startswith("book-of-"):
            continue
        text = md.read_text(encoding="utf-8", errors="replace")
        id_m = re.search(r"^id:\s*(.+?)\s*$", text, re.MULTILINE)
        if id_m:
            by_id[id_m.group(1).strip().strip('"')] = md
    return by_id


def add_source_and_tag(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    changed = False
    if SOURCE_URL not in text:
        if re.search(r"^sources:\s*\n", text, re.MULTILINE):
            text = re.sub(
                r"^(sources:\s*\n(?:  - .+\n)*)",
                lambda m: m.group(1) + f"  - {yaml_quote(SOURCE_URL)}\n",
                text,
                count=1,
                flags=re.MULTILINE,
            )
        else:
            text = re.sub(
                r"^(last_updated: .+)$",
                rf"sources:\n  - {yaml_quote(SOURCE_URL)}\n\\1",
                text,
                count=1,
                flags=re.MULTILINE,
            )
        changed = True
    if STILLNESS_TAG not in text:
        if re.search(r"^tags:\s*\n", text, re.MULTILINE):
            text = re.sub(r"^(tags:\s*\n(?:  - .+\n)+)", rf"\1  - {STILLNESS_TAG}\n", text, count=1, flags=re.MULTILINE)
        elif re.search(r"^tags:\s*\[", text, re.MULTILINE):
            text = re.sub(r"^tags:\s*\[(.*)\]", rf"tags: [\1, {STILLNESS_TAG}]", text, count=1, flags=re.MULTILINE)
        else:
            text = re.sub(
                r"^(docusaurus_category: .+)$",
                rf"\1\ntags: [{STILLNESS_TAG}]",
                text,
                count=1,
                flags=re.MULTILINE,
            )
        changed = True
    if changed:
        text = re.sub(r'^last_updated: "[^"]*"', f'last_updated: "{TODAY}"', text, count=1, flags=re.MULTILINE)
        path.write_text(text, encoding="utf-8")
    return changed


def add_aliases(path: Path, aliases: list[str]) -> bool:
    if not aliases:
        return False
    text = path.read_text(encoding="utf-8")
    existing: list[str] = []
    inline = re.search(r"^known_also_as:\s*\[(.*)\]\s*$", text, re.MULTILINE)
    block = re.search(r"^known_also_as:\s*\n(?:  - .+\n)+", text, re.MULTILINE)
    if inline:
        existing = re.findall(r'"([^"]+)"', inline.group(1))
    elif block:
        existing = re.findall(r'^  - "(.+)"', block.group(0), re.MULTILINE)
    new_aliases = [a for a in aliases if a not in existing]
    if not new_aliases:
        return False
    combined = existing + new_aliases
    if inline:
        items = ", ".join(yaml_quote(a) for a in combined)
        replacement = f"known_also_as: [{items}]"
        text = text[: inline.start()] + replacement + text[inline.end() :]
    elif block:
        replacement = "known_also_as:\n" + "\n".join(f"  - {yaml_quote(a)}" for a in combined) + "\n"
        text = text[: block.start()] + replacement + text[block.end() :]
    else:
        name_m = re.search(r"^name: .+$", text, re.MULTILINE)
        if not name_m:
            return False
        items = ", ".join(yaml_quote(a) for a in combined)
        insertion = f"\nknown_also_as: [{items}]"
        text = text[: name_m.end()] + insertion + text[name_m.end() :]
    text = re.sub(r'^last_updated: "[^"]*"', f'last_updated: "{TODAY}"', text, count=1, flags=re.MULTILINE)
    path.write_text(text, encoding="utf-8")
    return True


def make_stub(entry: dict[str, object]) -> str:
    slug = str(entry["slug"])
    name = str(entry["name"])
    folder = str(entry["folder"])
    sub = str(entry["sub_tradition"])
    bio = str(entry["bio"])
    website = str(entry.get("website", ""))
    status = str(entry.get("status", "living"))
    tag = category_tag(folder)
    tradition = tradition_label(folder)
    docusaurus = folder
    died = "null" if status == "living" else '""'
    website_line = f"website: {yaml_quote(website)}\n" if website else 'website: ""\n'
    nondual = "high" if folder == "contemporary-nondual" else "contextual"
    return f"""---
id: {slug}
name: {yaml_quote(name)}
known_also_as: []
photo_url: ""
born: null
died: {died}
status: {status}
primary_tradition: {yaml_quote(tradition)}
sub_tradition: {yaml_quote(sub)}
core_teachings:
  - {yaml_quote(bio)}
approach: ""
teaching_style: []
key_concepts: []
languages_spoken: [English]
languages_taught_in: [English]
{website_line}online_teachings: true
tags:
  - {STILLNESS_TAG}
  - {tag}
era: contemporary
nondual_emphasis: {nondual}
docusaurus_category: {docusaurus}
profile_completeness: stub
last_updated: "{TODAY}"
sources:
  - {yaml_quote(SOURCE_URL)}
---

# {name}

{bio}

Featured on [Stillness Speaks]({SOURCE_URL}).
"""


def main() -> None:
    by_id = build_indexes()
    report: dict[str, object] = {
        "source": SOURCE_URL,
        "generated": TODAY,
        "matched": [],
        "created": [],
        "missing": [],
        "aliases_added": [],
        "tagged": [],
    }

    for entry in STILLNESS_TEACHERS:
        slug = str(entry["slug"])
        aliases = list(entry.get("aliases", []))

        if entry.get("create") and slug not in by_id:
            folder = str(entry["folder"])
            out_dir = ROOT / folder
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path = out_dir / f"{slug}.md"
            out_path.write_text(make_stub(entry), encoding="utf-8")
            by_id[slug] = out_path
            report["created"].append({"stillness_name": entry["name"], "slug": slug, "path": str(out_path.relative_to(ROOT))})

        path = by_id.get(slug)
        if not path:
            report["missing"].append({"stillness_name": entry["name"], "expected_slug": slug})
            continue

        report["matched"].append({
            "stillness_name": entry["name"],
            "slug": slug,
            "path": str(path.relative_to(ROOT)),
        })
        if add_aliases(path, aliases):
            report["aliases_added"].append({"slug": slug, "aliases": aliases})
        if add_source_and_tag(path):
            report["tagged"].append(str(path.relative_to(ROOT)))

    summary = {
        "stillness_teachers": len(STILLNESS_TEACHERS),
        "matched": len(report["matched"]),
        "created": len(report["created"]),
        "missing": len(report["missing"]),
        "profiles_tagged": len(report["tagged"]),
        "aliases_updated": len(report["aliases_added"]),
    }
    report["summary"] = summary

    out_json = ROOT / "scripts" / "stillness-speaks-crossref-report.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"Report: {out_json.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
