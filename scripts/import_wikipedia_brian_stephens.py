#!/usr/bin/env python3
"""Import Wikipedia scrape candidates and Brian Stephens enlightened list."""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-06-01"
WIKI_SCRAPE = ROOT / "scripts" / "wikipedia-teachers-scrape.json"
BRIAN_STEPHENS_MD = Path(
    "/Users/paulbloch/.cursor/projects/Users-paulbloch-Documents-Claude-Projects-Spiritual-Teachers/uploads/list-of-enlightened-people-7.md"
)
BRIAN_STEPHENS_URL = "https://briandstephens.com/list-of-enlightened-people/"
BRIAN_STEPHENS_TAG = "brian-stephens-enlightened-list"

FOLLOW_CATEGORY_SUBSTRINGS = (
    "spiritual teacher",
    "nondual",
    "advaita",
    "neo-advaita",
    "guru",
    "mystic",
    "sant mat",
    "yoga guru",
    "buddhist spiritual",
    "zen buddhist spiritual",
    "lamas",
    "geshes",
    "tertön",
    "terton",
    "yogis",
    "ramana maharshi",
    "prem rawat",
    "guru gobind",
    "guru nanak",
    "dalai lama",
    "panchen lama",
    "kagyu",
    "nyingma",
    "gelug",
    "sakya",
    "tibetan buddhist",
    "sikh guru",
    "dzogchen",
    "kadampa",
    "karmapa",
    "jebtsundamba",
    "taktra",
    "shamarpa",
    "rinpoche",
)

SKIP_NAME_PATTERNS = (
    r"\(band\)",
    r"\(film\)",
    r"\(album\)",
    r"\(book\)",
    r"\(religion\)",
    r"controversy",
    r"questions for",
    r"^list of ",
    r"^category:",
    r" memorial",
    r"^108$",
    r"disambiguation",
    r" theologian",
    r"^the ",
    r" albums$",
    r"^comparison ",
    r"^index of ",
    r"^i am that i am$",
    r"\buniversity\b",
    r"\bcollege\b",
    r"\binstitute\b",
    r"\bhospital\b",
    r"\bfoundation\b",
    r"\bmonastery\b",
    r"\bground$",
    r"^rinpoche$",
    r"^terma",
    r"^tertön",
    r"^self[- ]enquiry",
    r"purana$",
    r"rahasya$",
    r"^sri ramana ashram$",
    r"^succession of",
    r"^shadow network",
    r"^sacred journeys",
    r"^techniques of knowledge",
    r"^teachings of prem rawat",
    r"\btemple\b",
    r"\bgurdwara\b",
    r"career academy",
    r"government college",
    r"sahibzaade",
    r"\(politician\)",
    r"nanak shah fakir",
    r"^gagan mein thaal",
    r"\bstadium\b",
    r"\brefinery\b",
    r"\bpolytechnic\b",
    r"power plant",
    r"thermal power",
    r"\bmarg$",
    r"granth sahib",
    r"japji sahib",
    r"^sikh gurus$",
    r"guru gobind singh (stadium|refinery|polytechnic|marg|super)",
    r"\bairport\b",
    r"^mountain path$",
    r"nankana sahib district",
    r"^nankana sahib$",
    r"\bdistrict$",
    r"\bmagazine\b",
    r"\bquarterly\b",
    r"\(organization\)",
    r"\(singer\)",
    r"^inner world$",
    r"^gobind pura$",
    r"^gobind sagar$",
    r"^ajativada$",
    r"^ajātivāda$",
    r"residential area",
    r"reservoir",
    r"studio album",
    r"playback singer",
    r"philosophical doctrine",
    r"\(actress\)",
    r"\(militant\)",
    r"\(ethologist\)",
    r"ashtavakra gita",
    r"^arunachala$",
    r"^geshe$",
    r"^karmapa$",
    r"^drikungpa$",
    r"ghostnet",
    r"freedom in exile",
    r"black crown",
    r"petition",
    r"escape from",
    r"bibliography of",
    r"divine light mission",
    r"how to see yourself",
    r"nenang pawo",
    r"khön clan",
    r"fossil fuel",
    r"^tania$",
    r"^navi rawat$",
    r"^amrita rawat$",
    r"agricultural scientist",
    r"political scientist",
)

SKIP_FOUND_VIA_SUBSTRINGS = (
    "albums",
    "theologian",
    "theologians",
    "cultural depictions",
    "births",
    "deaths",
    "hidden categories",
    "wikipedia ",
    "commons category",
    "disambiguation",
    "memorial",
    "scholar",
    "scholars",
    "by century",
    "century english",
)


def is_valid_wikipedia_candidate(name: str, found_via: list[str]) -> bool:
    if any(re.search(p, name, re.I) for p in SKIP_NAME_PATTERNS):
        return False
    cats = " ".join(found_via).lower()
    if not any(s in cats for s in FOLLOW_CATEGORY_SUBSTRINGS):
        return False
    if any(s in cats for s in SKIP_FOUND_VIA_SUBSTRINGS):
        strong = sum(1 for s in FOLLOW_CATEGORY_SUBSTRINGS[:24] if s in cats)
        if strong == 0:
            return False
    return True


LIVING_HINT_CATEGORIES = (
    "neo-advaita",
    "nonduality teachers",
    "modern yoga guru",
    "modern indian yoga guru",
    "prem rawat",
    "american spiritual teachers",
    "british spiritual teachers",
)

BRIAN_STEPHENS_ALIASES: dict[str, str | None] = {
    "anandamayi ma": "anandamayi-ma",
    "aurobindo": "sri-aurobindo",
    "babaji": "mahavatar-babaji",
    "buddha": "siddhartha-gautama",
    "dalai lama": "dalai-lama-14",
    "eckhart tolle": "eckhart-tolle",
    "hafiz": "hafiz",
    "hazrat babajan": "hazrat-babajan",
    "jesus christ": "jesus-christ",
    "krishna": "lord-krishna",
    "lahiri mahasaya": "lahiri-mahasaya",
    "lakshmana swamy": "lakshmana-swamy",
    "mathru sri sarada": "mathru-sri-sarada",
    "meher baba": "meher-baba",
    "mirra alfassa": "mirra-alfassa",
    "mother mary": "mother-mary",
    "mother meera": "mother-meera",
    "muruganar": "muruganar",
    "narayan maharaj": "narayan-maharaj",
    "nisargadatta": "nisargadatta-maharaj",
    "papaji": "hwl-poonja",
    "paramahansa yogananda": "paramahansa-yogananda",
    "rama": "lord-rama",
    "ramakrishna": "sri-ramakrishna",
    "ramana maharshi": "ramana-maharshi",
    "rumi": "rumi",
    "sai baba of shirdi": "shirdi-sai-baba",
    "saint anne": "saint-anne",
    "adi shankara": "adi-shankaracharya",
    "siddharameshwar": "siddharameshwar-maharaj",
    "tajuddin baba": "tajuddin-baba",
    "trailanga swami": "trailanga-swami",
    "upasni maharaj": "upasni-maharaj",
    "sri yukteswar": "sri-yukteswar",
    "vivekananda": "swami-vivekananda",
}

BRIAN_STEPHENS_FOLDERS: dict[str, tuple[str, str]] = {
    "hafiz": ("sufism", "Persian Sufi poetry"),
    "rumi": ("sufism", "Sufi mystic poetry"),
    "jesus christ": ("christian-mysticism", "Christianity"),
    "mother mary": ("christian-mysticism", "Christianity"),
    "saint anne": ("christian-mysticism", "Christianity"),
    "buddha": ("buddhist/theravada", "Theravada Buddhism"),
    "dalai lama": ("buddhist/tibetan", "Tibetan Buddhism"),
    "eckhart tolle": ("contemporary-nondual", "Contemporary nondual"),
    "mother meera": ("contemporary-nondual", "Contemplative / Avatar"),
}


def yaml_quote(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def normalize_name(name: str) -> str:
    s = unicodedata.normalize("NFKD", name)
    s = s.encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s.lower())
    return s.strip()


def slugify(name: str) -> str:
    s = unicodedata.normalize("NFKD", name)
    s = s.encode("ascii", "ignore").decode("ascii")
    s = s.lower()
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.sub(r"[''.]", "", s)
    s = re.sub(r"[^a-z0-9]+", "-", s)
    slug = s.strip("-")
    return slug or "teacher"


def tradition_label(folder: str) -> str:
    mapping = {
        "advaita-vedanta": "Advaita Vedanta",
        "contemporary-nondual": "Contemporary Nondual",
        "buddhist/zen": "Buddhism — Zen",
        "buddhist/tibetan": "Buddhism — Tibetan",
        "buddhist/theravada": "Buddhism — Theravada",
        "buddhist/mahayana": "Buddhism — Mahayana",
        "buddhist/chan": "Buddhism — Chan",
        "sufism": "Sufism",
        "christian-mysticism": "Christian Mysticism",
        "taoism": "Taoism",
        "other-traditions": "Other Traditions",
        "new-age": "New Age",
        "spiritual-influencers": "Spiritual Influencers",
    }
    return mapping.get(folder, folder.replace("-", " ").replace("/", " — ").title())


def classify_wikipedia(found_via: list[str], wiki_categories: list[str], name: str) -> tuple[str, str]:
    cats = " ".join(found_via + wiki_categories).lower()
    name_lower = name.lower()

    if "sikh guru" in cats or re.match(r"^guru (nanak|gobind|amar|ram|arjan|tegh|har|har krishan|teg|gobind)", name_lower):
        return "other-traditions", "Sikhism"
    if "dalai lama" in cats or "panchen lama" in cats:
        return "buddhist/tibetan", "Tibetan Buddhism — Dalai/Panchen Lama"
    if any(x in cats for x in (" lama", "lamas", "geshe", "tertön", "terton", "tibetan buddhist", "dzogchen", "kagyu", "nyingma", "gelug", "sakya", "kadampa", "rimé", "russian lama", "mongolian lama", "bhutanese lama", "karmapa", "jebtsundamba", "shamarpa", "rinpoche", "taktra")):
        return "buddhist/tibetan", "Tibetan Buddhism"
    if "zen buddhist" in cats:
        return "buddhist/zen", "Zen Buddhism"
    if "thai buddhist" in cats:
        return "buddhist/theravada", "Theravada Buddhism"
    if "english buddhist" in cats or "american buddhist" in cats or "british buddhist" in cats:
        if "zen" in cats:
            return "buddhist/zen", "Zen Buddhism"
        return "buddhist/mahayana", "Buddhism"
    if "buddhist spiritual" in cats:
        return "buddhist/mahayana", "Buddhism"
    if "neo-advaita" in cats or "nonduality teachers" in cats:
        return "contemporary-nondual", "Neo-Advaita / Nonduality"
    if "sant mat" in cats or "advait mat" in cats:
        return "other-traditions", "Sant Mat"
    if "ramana maharshi" in cats:
        return "advaita-vedanta", "Ramana Maharshi lineage"
    if "prem rawat" in cats:
        return "new-age", "Prem Rawat / Knowledge"
    if any(x in cats for x in ("yoga guru", "yogis", "hindu spiritual", "modern yoga", "modern indian yoga")):
        return "advaita-vedanta", "Hindu / Yoga Guru"
    if "guru" in cats or "gurus" in cats:
        return "advaita-vedanta", "Guru tradition"
    return "other-traditions", "Spiritual teacher"


def infer_status(found_via: list[str], name: str, source: str) -> str:
    if source == "brian-stephens":
        living_names = {"eckhart tolle", "dalai lama", "mother meera"}
        if normalize_name(name) in living_names:
            return "living"
        return "deceased"
    cats = " ".join(found_via).lower()
    if re.search(r"\d+-century", cats):
        return "deceased"
    if any(h in cats for h in LIVING_HINT_CATEGORIES):
        return "living"
    if re.search(r"\b(\d+)(st|nd|rd|th)\b", name.lower()):
        return "deceased"
    if re.search(r"\b(1[0-9]{3}|20[0-1][0-9])\b", name):
        return "deceased"
    return "unknown"


def build_indexes() -> tuple[dict[str, Path], dict[str, str], dict[str, Path]]:
    by_id: dict[str, Path] = {}
    by_name: dict[str, str] = {}
    by_slug: dict[str, Path] = {}
    for md in ROOT.rglob("*.md"):
        if md.name in ("index.md", "TAXONOMY.md", "README.md"):
            continue
        text = md.read_text(encoding="utf-8", errors="replace")
        id_m = re.search(r"^id:\s*(.+?)\s*$", text, re.MULTILINE)
        name_m = re.search(r"^name:\s*(.+?)\s*$", text, re.MULTILINE)
        if id_m:
            tid = id_m.group(1).strip().strip('"')
            by_id[tid] = md
            by_slug[tid] = md
        if name_m:
            name = name_m.group(1).strip().strip('"')
            by_name[normalize_name(name)] = id_m.group(1).strip().strip('"') if id_m else md.stem
    return by_id, by_name, by_slug


def add_source_to_file(path: Path, source: str, tag: str | None = None) -> bool:
    text = path.read_text(encoding="utf-8")
    changed = False
    if source not in text:
        if re.search(r"^sources:\s*\n", text, re.MULTILINE):
            text = re.sub(
                r"^(sources:\s*\n(?:  - .+\n)*)",
                lambda m: m.group(1) + f"  - {yaml_quote(source)}\n",
                text,
                count=1,
                flags=re.MULTILINE,
            )
        elif re.search(r"^profile_completeness:", text, re.MULTILINE):
            text = re.sub(
                r"^(profile_completeness: .+)$",
                f"sources:\n  - {yaml_quote(source)}\n\\1",
                text,
                count=1,
                flags=re.MULTILINE,
            )
        elif re.search(r"^last_updated:", text, re.MULTILINE):
            text = re.sub(
                r"^(last_updated: .+)$",
                f"sources:\n  - {yaml_quote(source)}\n\\1",
                text,
                count=1,
                flags=re.MULTILINE,
            )
        else:
            text = re.sub(
                r"^(---\s*\n.*?)(^---\s*$)",
                rf"\1sources:\n  - {yaml_quote(source)}\n\2",
                text,
                count=1,
                flags=re.MULTILINE | re.DOTALL,
            )
        changed = True
    if tag and f"  - {tag}" not in text and tag not in text:
        if re.search(r"^tags:\s*\n", text, re.MULTILINE):
            text = re.sub(r"^(tags:\s*\n(?:  - .+\n)+)", rf"\1  - {tag}\n", text, count=1, flags=re.MULTILINE)
        elif re.search(r"^tags:\s*\[", text, re.MULTILINE):
            text = re.sub(r"^tags:\s*\[(.*)\]", rf"tags: [\1, {tag}]", text, count=1, flags=re.MULTILINE)
        else:
            text = re.sub(
                r"^(docusaurus_category: .+)$",
                rf"\1\ntags: [{tag}]",
                text,
                count=1,
                flags=re.MULTILINE,
            )
        changed = True
    if changed:
        text = re.sub(r'^last_updated: "[^"]*"', f'last_updated: "{TODAY}"', text, count=1, flags=re.MULTILINE)
        path.write_text(text, encoding="utf-8")
    return changed


def unique_slug(base: str, by_slug: dict[str, Path]) -> str:
    if base not in by_slug:
        return base
    n = 2
    while f"{base}-{n}" in by_slug:
        n += 1
    return f"{base}-{n}"


def make_page(
    *,
    slug: str,
    name: str,
    folder: str,
    sub_tradition: str,
    bio: str,
    status: str,
    sources: list[str],
    tags: list[str],
    wikipedia_url: str = "",
) -> str:
    died = "null" if status == "living" else '""'
    website = wikipedia_url or ""
    website_line = f"website: {yaml_quote(website)}\n" if website else 'website: ""\n'
    tag_line = ", ".join(dict.fromkeys(tags))
    source_lines = "\n".join(f"  - {yaml_quote(s)}" for s in sources if s)
    bio_short = bio[:500] if bio else f"{name} — spiritual teacher."
    bio_line = yaml_quote(bio_short[:120])

    return f"""---
id: {slug}
name: {yaml_quote(name)}
known_also_as: []
photo_url: ""
born: null
died: {died}
status: {status}
nationality: ""
birth_place: ""
current_location: ""
primary_tradition: {yaml_quote(tradition_label(folder))}
sub_tradition: {yaml_quote(sub_tradition)}
school: ""
lineage_chain: []
teacher: ""
dharma_transmission: false
core_teachings:
  - {bio_line}
approach: ""
teaching_style: []
key_concepts: []
languages_spoken: []
languages_taught_in: []
{website_line}online_teachings: false
tags: [{tag_line}]
era: unknown
nondual_emphasis: contextual
profile_type: teacher
docusaurus_category: {folder}
profile_completeness: stub
last_updated: "{TODAY}"
sources:
{source_lines}
---

# {name}

{bio_short}
"""


def parse_brian_stephens(path: Path) -> list[dict]:
    if not path.exists():
        alt = ROOT / "uploads" / "list-of-enlightened-people-7.md"
        path = alt if alt.exists() else path
    text = path.read_text(encoding="utf-8", errors="replace")

    list_match = re.search(
        r"## \*\*LIST OF ENLIGHTENED PEOPLE\*\*\s*\n\n(.*?)\n\n---",
        text,
        re.DOTALL,
    )
    if not list_match:
        raise RuntimeError(f"Could not parse Brian Stephens list from {path}")

    names = [n.strip() for n in re.findall(r"^\* (.+)$", list_match.group(1), re.MULTILINE)]
    bios: dict[str, str] = {}
    for m in re.finditer(r"^### (.+?)\s*\n\n(.+?)(?=\n---|\n### |\Z)", text, re.MULTILINE | re.DOTALL):
        section_name = m.group(1).strip()
        body = m.group(2).strip()
        para = re.sub(r"\s+", " ", body.split("\n\n")[0])
        bios[normalize_name(section_name)] = para

    entries = []
    for name in names:
        key = normalize_name(name)
        folder, sub = BRIAN_STEPHENS_FOLDERS.get(key, ("advaita-vedanta", "Hindu / Advaita lineage"))
        entries.append(
            {
                "name": name,
                "slug": BRIAN_STEPHENS_ALIASES.get(key) or slugify(name),
                "folder": folder,
                "sub_tradition": sub,
                "bio": bios.get(key, f"{name} — listed on Brian Stephens' enlightened masters list."),
                "status": infer_status([], name, "brian-stephens"),
                "existing_id": BRIAN_STEPHENS_ALIASES.get(key),
            }
        )
    return entries


def import_wikipedia(
    *,
    by_id: dict[str, Path],
    by_name: dict[str, str],
    by_slug: dict[str, Path],
    limit: int | None,
) -> dict:
    data = json.loads(WIKI_SCRAPE.read_text(encoding="utf-8"))
    report = {"created": [], "tagged": [], "skipped": [], "errors": []}

    candidates = [
        t for t in data["teachers"]
        if is_valid_wikipedia_candidate(t["name"], t.get("found_via", []))
    ]
    if limit:
        candidates = candidates[:limit]

    for t in candidates:
        name = t["name"]
        norm = normalize_name(name)
        slug = slugify(name)
        wiki_url = t.get("wikipedia_url", "")

        if norm in by_name:
            path = by_id.get(by_name[norm])
            if path and add_source_to_file(path, wiki_url, "wikipedia-import"):
                report["tagged"].append({"id": by_name[norm], "name": name})
            else:
                report["skipped"].append({"name": name, "reason": "exists by name"})
            continue

        if slug in by_id:
            report["skipped"].append({"name": name, "reason": f"slug exists: {slug}"})
            continue

        slug = unique_slug(slug, by_slug)
        folder, sub = classify_wikipedia(t.get("found_via", []), t.get("wikipedia_categories", []), name)
        bio = t.get("extract") or f"{name} — spiritual teacher documented on Wikipedia."
        status = infer_status(t.get("found_via", []), name, "wikipedia")
        tags = ["wikipedia-import", folder.split("/")[-1].replace("-", "")]
        sources = [wiki_url] if wiki_url else []

        out_dir = ROOT / folder
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"{slug}.md"
        out_path.write_text(
            make_page(
                slug=slug,
                name=name,
                folder=folder,
                sub_tradition=sub,
                bio=bio,
                status=status,
                sources=sources,
                tags=tags,
                wikipedia_url=wiki_url,
            ),
            encoding="utf-8",
        )
        by_id[slug] = out_path
        by_slug[slug] = out_path
        by_name[norm] = slug
        report["created"].append({"id": slug, "name": name, "folder": folder})

    return report


def import_brian_stephens(
    *,
    by_id: dict[str, Path],
    by_name: dict[str, str],
    by_slug: dict[str, Path],
) -> dict:
    entries = parse_brian_stephens(BRIAN_STEPHENS_MD)
    report = {"created": [], "tagged": [], "skipped": [], "errors": []}

    for entry in entries:
        name = entry["name"]
        norm = normalize_name(name)
        slug = entry["slug"]
        existing_id = entry.get("existing_id")

        target_id = None
        if existing_id and existing_id in by_id:
            target_id = existing_id
        elif norm in by_name:
            target_id = by_name[norm]
        elif slug in by_id:
            target_id = slug

        if target_id:
            path = by_id[target_id]
            if add_source_to_file(path, BRIAN_STEPHENS_URL, BRIAN_STEPHENS_TAG):
                report["tagged"].append({"id": target_id, "name": name})
            else:
                report["skipped"].append({"name": name, "reason": "already sourced"})
            continue

        slug = unique_slug(slug, by_slug)
        out_dir = ROOT / entry["folder"]
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"{slug}.md"
        out_path.write_text(
            make_page(
                slug=slug,
                name=name,
                folder=entry["folder"],
                sub_tradition=entry["sub_tradition"],
                bio=entry["bio"],
                status=entry["status"],
                sources=[BRIAN_STEPHENS_URL],
                tags=[BRIAN_STEPHENS_TAG, "enlightened-masters"],
            ),
            encoding="utf-8",
        )
        by_id[slug] = out_path
        by_slug[slug] = out_path
        by_name[norm] = slug
        report["created"].append({"id": slug, "name": name, "folder": entry["folder"]})

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wikipedia-only", action="store_true")
    parser.add_argument("--brian-only", action="store_true")
    parser.add_argument("--limit", type=int, default=0, help="Limit Wikipedia imports (0 = all)")
    args = parser.parse_args()

    by_id, by_name, by_slug = build_indexes()
    combined = {"wikipedia": {}, "brian_stephens": {}}

    if not args.brian_only:
        combined["wikipedia"] = import_wikipedia(
            by_id=by_id,
            by_name=by_name,
            by_slug=by_slug,
            limit=args.limit or None,
        )
    if not args.wikipedia_only:
        combined["brian_stephens"] = import_brian_stephens(
            by_id=by_id,
            by_name=by_name,
            by_slug=by_slug,
        )

    report_path = ROOT / "scripts" / "wikipedia-brian-import-report.json"
    report_path.write_text(json.dumps(combined, indent=2), encoding="utf-8")

    for key, rep in combined.items():
        if not rep:
            continue
        print(
            f"{key}: created={len(rep['created'])} tagged={len(rep['tagged'])} "
            f"skipped={len(rep['skipped'])} errors={len(rep['errors'])}"
        )
    print(f"Report: {report_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
