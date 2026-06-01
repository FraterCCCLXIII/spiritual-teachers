#!/usr/bin/env python3
"""Add Mandalas Life-only teachers and rebuild geographic Dzogchen index."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-06-01"
SOURCE_MANDALA = "https://mandalas.life/list/list-of-well-known-dzogchen-teachers/"
SOURCE_REDDIT = "https://www.reddit.com/r/streamentry/comments/dzogchen-teachers-list-2019/"
TAG = "dzogchen-teachers-list"
TIBETAN = ROOT / "buddhist" / "tibetan"

# slug -> primary region per Mandalas Life geographic lists
REGIONS: dict[str, str] = {
    # India
    "dungse-rigdzin-dorje": "India",
    "rigdzin-dorjee-rinpoche": "India",
    "sridhar-rana": "India",
    "geshe-dangsong-namgyal": "India",
    # Nepal
    "chokyi-nyima-rinpoche": "Nepal",
    "tsoknyi-rinpoche": "Nepal",
    "yongey-mingyur-rinpoche": "Nepal",
    "khandro-rinpoche": "Nepal",
    "tsikey-chokling-rinpoche": "Nepal",
    "tenzin-wangyal-rinpoche": "Nepal",
    "traga-rinpoche": "Nepal",
    "garchen-rinpoche": "Nepal",
    "dodrupchen-rinpoche": "Nepal",
    "chongtul-rinpoche": "Nepal",
    "khyentse-yangsi": "Nepal",
    "ngawang-jigdral-rinpoche": "Nepal",
    # Bhutan
    "alak-zenkar-rinpoche": "Bhutan",
    "gangteng-tulku": "Bhutan",
    "latri-nyima-dakpa": "Bhutan",
    "lhalung-sungtrul": "Bhutan",
    "chaphur-rinpoche": "Bhutan",
    "khemsar-rinpoche": "Bhutan",
    "shechen-rabjam": "Bhutan",
    "sangye-nyenpa": "Bhutan",
    "lopon-jigme-thutop-namgyal": "Bhutan",
    "karma-lhundup": "Bhutan",
    "katok-moktsa": "Bhutan",
    "tulku-yeshe-gyatso-rinpoche": "Bhutan",
    "kyabje-namkhai-nyingpo-rinpoche": "Bhutan",
    "lama-namdrol-zangpo": "Bhutan",
    "lama-jigme-tenzin-yonphula": "Bhutan",
    "dungzin-garab-dorje": "Bhutan",
    "dungsey-garab-dorje-rinpoche": "Bhutan",
    # Tibet / China
    "tulku-dakpa": "Tibet",
    "tulku-sang-ngag": "Tibet",
    "khenpo-namdrol-rinpoche": "Tibet",
    "gyatrul-rinpoche": "Tibet",
    "traktung-yeshe-dorje": "Tibet",
    "tulku-thadral": "Tibet",
    "orgyen-jigme-rinpoche": "Tibet",
    "jigme-tromge": "Tibet",
    "dudjom-pema-zhepa": "Tibet",
    "third-bardor-tulku-rinpoche": "Tibet",
    "menri-lopon-trinley-nyima": "Tibet",
    "lachen-gomchen-rinpoche": "Tibet/Sikkim",
    # United States
    "lama-lena": "United States",
    "tulku-thondup": "United States",
    "surya-das": "United States",
    "tsultrim-allione": "United States",
    "pema-khandro": "United States",
    "erik-pema-kunsang": "United States",
    "daniel-brown": "United States",
    "jim-valby": "United States",
    "james-low": "United States",
    "khenchen-tenpa-yungdrung": "United States",
    "elias-capriles": "United States",
    "lopon-ogyan-tenzin": "United States",
    "geshe-yongdong": "United States",
    "yogi-prabodha-jnana": "United States",
    "yogini-abhaya-devi": "United States",
    "lama-justin-von-bujdoss": "United States",
    "lama-tempa-dukte": "United States",
    "tulku-yeshi-rinpoche": "United States",
}

NEW_TEACHERS = [
    {
        "slug": "lama-justin-von-bujdoss",
        "name": "Lama Justin von Bujdoss",
        "known_also_as": ["Lama Justin"],
        "status": "living",
        "nationality": "American",
        "current_location": "Buckland, Massachusetts, USA",
        "website": "https://www.yangtiyoga.org/",
        "teacher": "Nida Chenagtsang; Karma Kamtsang lineage",
        "school": "Karma Kagyu / Yuthok Nyingthik ngakpa",
        "sub_tradition": "Tibetan / Vajrayana / Dzogchen",
        "core_teachings": [
            "Yangti yoga and dark retreat",
            "Tantric Buddhism for modern Western life",
            "Buddhist chaplaincy and end-of-life care",
        ],
        "bio": (
            "Lama Justin von Bujdoss is an American Buddhist teacher, chaplain, and founder of the "
            "Yangti Yoga Retreat Center in Buckland, Massachusetts, dedicated to dark retreat (yangti yoga). "
            "Ordained as a repa in the Karma Kamtsang tradition in 2011 and as a ngakpa in the Yuthok Nyingthik "
            "tradition in 2023, he is authorized to teach by Nida Chenagtsang. From 2012 to 2017 he was resident "
            "lama at the New York Tsurphu Goshir Dharma Center. He served as Staff Chaplain for the NYC Department "
            "of Correction (2016–2022) and as chaplain for Hart Island (2018–2024), and teaches Buddhist end-of-life "
            "care and dharma worldwide."
        ),
        "tags": ["dark-retreat", "chaplaincy", "ngakpa"],
    },
    {
        "slug": "lama-tempa-dukte",
        "name": "Lama Tempa Dukte",
        "known_also_as": ["Genyen Tempa Dukte Lama", "Tempa Lama"],
        "status": "living",
        "nationality": "Nepali-American",
        "birth_place": "Humla Valley, Nepal",
        "current_location": "Pittsburgh, Pennsylvania, USA",
        "website": "https://www.olmoling.org/",
        "teacher": "33rd Menri Trizin",
        "school": "Yungdrung Bön",
        "sub_tradition": "Tibetan / Bön / Dzogchen",
        "core_teachings": [
            "Bön meditation and healing",
            "Contemplative care",
            "Preservation of Humla cultural heritage",
        ],
        "bio": (
            "Genyen Tempa Dukte Lama is an ordained Tibetan Bön lama, teacher, author, and founder of Olmo Ling "
            "Bon Center and Publications in Pittsburgh, PA. Born in Nepal's Humla Valley, he began monastic training "
            "at age six at Menri Monastery in India under H.H. the 33rd Menri Trizin. He teaches Bön meditation, "
            "healing, and contemplative care across the U.S., Mexico, Canada, and Europe, and leads humanitarian "
            "projects preserving the Bon tradition and cultural heritage of Humla."
        ),
        "tags": ["bon", "healing"],
    },
    {
        "slug": "tulku-yeshi-rinpoche",
        "name": "Tulku Yeshi Rinpoche",
        "known_also_as": ["Tulku Choeying Yeshi Rinpoche"],
        "status": "living",
        "nationality": "Tibetan-American",
        "current_location": "Seattle, Washington, USA",
        "website": "https://www.tulkuyeshi.com/",
        "teacher": "Forty-five masters across all five Tibetan schools",
        "school": "Nyingma / ecumenical",
        "sub_tradition": "Tibetan / Vajrayana / Dzogchen",
        "core_teachings": [
            "Dzogchen empowerments and teachings",
            "Chöd practice",
            "Tibetan medicine, poetry, and astrology",
        ],
        "bio": (
            "Tulku Choeying Yeshi Rinpoche is a Dzogchen master, poet, author, healer, and astrologer, recognized "
            "as the reincarnation of Dzogchen Gyaltsab Thodo Rinpoche. He received teachings from forty-five masters "
            "representing all five schools of Tibetan Buddhism and traditional Tibetan medicine. He founded the "
            "Heruka Institute in Seattle and fourteen branch centers worldwide, and has authored fifteen books on "
            "Tibetan Buddhism translated into Tibetan, English, Chinese, Vietnamese, Spanish, and Japanese."
        ),
        "tags": ["chod", "poetry", "healing"],
    },
    {
        "slug": "lachen-gomchen-rinpoche",
        "name": "Lachen Gomchen Rinpoche",
        "known_also_as": ["Ngawang Kunzang Rinchen"],
        "status": "deceased",
        "born": "1867",
        "died": "1947",
        "nationality": "Sikkimese",
        "birth_place": "Namok, Sikkim",
        "current_location": "Lachen Monastery, Sikkim (deceased)",
        "school": "Nyingma",
        "sub_tradition": "Tibetan / Vajrayana / Dzogchen",
        "core_teachings": [
            "Nyingma Dzogchen at Lachen Monastery",
            "Early transmission of Tibetan Buddhism to Western explorers",
        ],
        "bio": (
            "Lachen Gomchen Rinpoché (1867–1947), born in Namok, Sikkim, was a prominent Nyingma lama and abbot of "
            "Lachen Monastery, also known as Ngawang Kunzang Rinchen. He became the spiritual teacher of Alexandra "
            "David-Néel in 1915 and was esteemed by Western explorers and scholars including Marco Pallis (1936) and "
            "Anagarika Govinda (1937). His teachings significantly influenced the early spread of Tibetan Buddhism in "
            "the West."
        ),
        "tags": ["historical", "sikkim"],
        "dharma_transmission": True,
    },
]


def yaml_quote(value: str) -> str:
    if re.search(r'[:#\[\]{}&*!|>\'"%@`]', value) or value.startswith(("-", " ")):
        return json.dumps(value)
    return value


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
    dharma = entry.get("dharma_transmission", True)
    tags = list(dict.fromkeys(["dzogchen", "tibetan", "vajrayana", TAG, *entry.get("tags", [])]))
    region = REGIONS.get(slug, "")
    if region:
        tags.append(f"region-{region.lower().replace('/', '-').replace(' ', '-')}")

    born_line = f'born: "{born}"' if born else "born: null"
    died_line = "died: null" if status == "living" else (f'died: "{died}"' if died else 'died: ""')
    alias_line = ""
    if aliases:
        items = ", ".join(yaml_quote(a) for a in aliases)
        alias_line = f"known_also_as: [{items}]\n"
    teachings_block = "core_teachings:\n" + "\n".join(f"  - {yaml_quote(t)}" for t in teachings) + "\n"
    tags_block = "tags:\n" + "\n".join(f"  - {t}" for t in tags) + "\n"
    website_line = f"website: {yaml_quote(website)}\n" if website else 'website: ""\n'
    region_line = f"teaching_region: {yaml_quote(region)}\n" if region else ""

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
{region_line}primary_tradition: Buddhism
sub_tradition: {yaml_quote(sub)}
school: {yaml_quote(school)}
lineage_chain: []
teacher: {yaml_quote(teacher)}
dharma_transmission: {"true" if dharma else "false"}
{teachings_block}approach: Retreats, teachings, and online programs
teaching_style: [retreat, online]
key_concepts:
  - Dzogchen
  - Rigpa
languages_spoken: [Tibetan, English]
languages_taught_in: [English, Tibetan]
{website_line}online_teachings: true
{tags_block}era: contemporary
nondual_emphasis: high
docusaurus_category: buddhist/tibetan
profile_completeness: full
last_updated: "{TODAY}"
sources:
  - {yaml_quote(SOURCE_MANDALA)}
  - {yaml_quote(SOURCE_REDDIT)}
---

# {name}

{bio}

Featured on [Mandalas Life — List of well-known Dzogchen Teachers]({SOURCE_MANDALA}).
"""


def parse_fm(text: str) -> dict:
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not m:
        return {}
    data = {}
    for line in m.group(1).split("\n"):
        kv = re.match(r"^(\w+):\s*(.*)$", line)
        if kv:
            key, val = kv.group(1), kv.group(2).strip()
            if val.startswith('"') and val.endswith('"'):
                val = val[1:-1]
            data[key] = val
    return data


def patch_region(path: Path, region: str) -> bool:
    text = path.read_text(encoding="utf-8")
    tag = f"region-{region.lower().replace('/', '-').replace(' ', '-')}"
    changed = False
    if f"teaching_region: {yaml_quote(region)}" not in text and f'teaching_region: "{region}"' not in text:
        if re.search(r"^current_location:", text, re.M):
            text = re.sub(
                r"^(current_location: .+)$",
                rf"\1\nteaching_region: {yaml_quote(region)}",
                text,
                count=1,
                flags=re.M,
            )
            changed = True
    if tag not in text:
        if re.search(r"^tags:\s*\n", text, re.M):
            text = re.sub(r"^(tags:\s*\n(?:  - .+\n)+)", rf"\1  - {tag}\n", text, count=1, flags=re.M)
            changed = True
    if changed:
        text = re.sub(r'^last_updated: "[^"]*"', f'last_updated: "{TODAY}"', text, count=1, flags=re.M)
        path.write_text(text, encoding="utf-8")
    return changed


def build_geographic_index() -> str:
    by_region: dict[str, list[tuple[str, str, str, str]]] = {
        "India": [],
        "Nepal": [],
        "Bhutan": [],
        "Tibet / China": [],
        "United States": [],
        "Other / International": [],
    }
    all_teachers = []
    for md in sorted(TIBETAN.glob("*.md")):
        if md.name in ("index.md", "dzogchen-teachers-list.md"):
            continue
        text = md.read_text(encoding="utf-8")
        if TAG not in text:
            continue
        fm = parse_fm(text)
        name = fm.get("name", md.stem)
        status = fm.get("status", "living")
        loc = fm.get("current_location") or fm.get("teaching_region", "")
        slug = fm.get("id", md.stem)
        all_teachers.append((name, slug, status, loc))
        region = fm.get("teaching_region", "")
        if not region:
            region = REGIONS.get(slug, "Other / International")
        if region == "Tibet":
            region = "Tibet / China"
        if region == "Bhutan/Tibet":
            region = "Bhutan"
        bucket = region if region in by_region else "Other / International"
        by_region[bucket].append((name, slug, status, loc))

    living = [t for t in all_teachers if t[2] == "living"]
    deceased = [t for t in all_teachers if t[2] != "living"]

    intro = """Dzogchen — often called the "Great Perfection" — is a profound teaching and meditation practice within Tibetan Buddhism. It emphasizes direct realization of one's true nature (rigpa), beyond conceptual frameworks. Considered the pinnacle of spiritual attainment, Dzogchen teaches that intrinsic wisdom can be awakened through specific practices under the guidance of a qualified master."""

    content = f"""---
id: dzogchen-teachers-list
title: "Living Dzogchen Teachers"
description: "Curated list of Dzogchen teachers from Mandalas Life and r/streamentry (2019), organized by region."
last_updated: "{TODAY}"
---

# List of Well-Known Dzogchen Teachers

**{len(all_teachers)} teachers** &nbsp;|&nbsp; 🟢 **{len(living)} living** &nbsp;|&nbsp; ⚫ **{len(deceased)} deceased**

Sources: [Mandalas Life]({SOURCE_MANDALA}) · [Reddit r/streamentry 2019]({SOURCE_REDDIT})

---

## Introduction to Dzogchen Teachings

{intro}

---

## Teachers by Region

"""
    region_order = ["India", "Nepal", "Bhutan", "Tibet / China", "United States", "Other / International"]
    for region in region_order:
        items = sorted(by_region[region], key=lambda x: x[0].lower())
        if not items:
            continue
        content += f"### Dzogchen Teachers in {region}\n\n"
        content += "| Name | Location | Profile |\n|------|----------|--------|\n"
        for name, slug, _, loc in items:
            loc_s = loc or "—"
            content += f"| {name} | {loc_s} | [{name}](./{slug}.md) |\n"
        content += "\n"

    content += f"""---

## All Teachers Alphabetically

| Name | Status | Location | Profile |
|------|--------|----------|---------|
"""
    for name, slug, status, loc in sorted(all_teachers, key=lambda x: x[0].lower()):
        icon = "🟢" if status == "living" else "⚫"
        loc_s = loc or "—"
        content += f"| {name} | {icon} | {loc_s} | [{name}](./{slug}.md) |\n"

    content += f"""
---

## Sources

- [List of well-known Dzogchen Teachers — Mandalas Life]({SOURCE_MANDALA})
- [List of Living Dzogchen Teachers | 2019 — r/streamentry]({SOURCE_REDDIT})
"""
    return content


def main() -> None:
    created = []
    for entry in NEW_TEACHERS:
        path = TIBETAN / f"{entry['slug']}.md"
        path.write_text(make_profile(entry), encoding="utf-8")
        created.append(entry["slug"])

    patched = 0
    for md in TIBETAN.glob("*.md"):
        if md.name == "index.md":
            continue
        text = md.read_text(encoding="utf-8")
        if TAG not in text:
            continue
        fm = parse_fm(text)
        slug = fm.get("id", md.stem)
        region = REGIONS.get(slug)
        if region and patch_region(md, region):
            patched += 1

    index_path = TIBETAN / "dzogchen-teachers-list.md"
    index_path.write_text(build_geographic_index(), encoding="utf-8")

    # Enrich a few key profiles with fuller Mandalas bios
    enrichments = {
        "lama-lena": {
            "current_location": "San Francisco, USA / worldwide",
            "website": "https://lamalenateachings.org/",
            "bio": (
                "Lama Lena (Yeshe Kaytup) is a teacher of Direct Mind Perception Meditation (Dzogchen and Mahamudra) "
                "and a lineage holder of several traditions. Her informal style is precise and direct; students worldwide "
                "revere her for sharing profound teachings with clarity, poetry, and humor. Beginning in 1972 she studied "
                "with Lama Thubten Yeshe in Nepal, then spent seven years in retreat at Tso Pema under Ven. Wangdor Rinpoche, "
                "traveling extensively as his main translator. At the request of Zigar Choktrul Rinpoche and Wangdor Rinpoche, "
                "she teaches and translates from the lineages she holds, with monthly Q&A sessions online."
            ),
        },
        "dzigar-kongtrul-rinpoche": {
            "website": "https://www.mangalashribhuti.org/",
            "bio": (
                "Dzigar Kongtrul Rinpoche (Jigme Namgyel) is founder of Mangala Shri Bhuti (MSB), rooted in the Longchen "
                "Nyingtik and Khyen-Kong-Chok-Sum lineages of Jamgon Kongtrul Lodro Thaye and the 19th-century rimé movement. "
                "Prolific author of *It's Up to You*, *Training in Tenderness*, *Peaceful Heart*, and other works on "
                "self-reflection, tsewa (radical openness of heart), and compassionate warriorship."
            ),
        },
    }
    for slug, updates in enrichments.items():
        path = TIBETAN / f"{slug}.md"
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        if updates.get("website"):
            text = re.sub(r'^website: .*$', f'website: {yaml_quote(updates["website"])}', text, count=1, flags=re.M)
        if updates.get("current_location"):
            text = re.sub(
                r'^current_location: .*$',
                f'current_location: {yaml_quote(updates["current_location"])}',
                text,
                count=1,
                flags=re.M,
            )
        if updates.get("bio"):
            fm_end = text.find("\n---", 4)
            body = text[fm_end + 5 :]
            name_m = re.search(r"^name: (.+)$", text, re.M)
            name = name_m.group(1).strip().strip('"') if name_m else slug
            body = f"\n# {name}\n\n{updates['bio']}\n\nFeatured on [Mandalas Life — List of well-known Dzogchen Teachers]({SOURCE_MANDALA}).\n"
            text = text[: fm_end + 5] + body
        text = re.sub(r'^last_updated: "[^"]*"', f'last_updated: "{TODAY}"', text, count=1, flags=re.M)
        path.write_text(text, encoding="utf-8")

    report = {"created": created, "region_patched": patched, "total_in_index": len(list(TIBETAN.glob("*.md")))}
    out = ROOT / "scripts" / "dzogchen-mandalas-update-report.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
