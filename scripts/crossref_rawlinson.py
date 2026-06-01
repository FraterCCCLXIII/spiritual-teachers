#!/usr/bin/env python3
"""Cross-reference Andrew Rawlinson's Book of Enlightened Masters with project profiles."""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-06-01"
RAWLINSON_TAG = "rawlinson-enlightened-masters"
RAWLINSON_SOURCE = "https://archive.org/details/bookofenlightene00rawl"
RAWLINSON_BOOK = "Andrew Rawlinson, The Book of Enlightened Masters (1997)"

# Directory + appendix entries from WorldCat TOC (OCLC 36900790), expanded where grouped.
RAWLINSON_ENTRIES: list[dict[str, object]] = [
    {"name": "Abhayananda / Marie Louise", "section": "directory", "slug": "swami-abhayananda-marie-louise", "aliases": ["abhayananda", "marie louise"]},
    {"name": "Abhishiktananda", "section": "directory", "aliases": ["henri le saux", "swami abhishiktananda"]},
    {"name": "Agueli", "section": "directory", "aliases": ["ivan agueli", "abdul hadi"]},
    {"name": "Ahkon Norbu Lhamo", "section": "directory", "aliases": ["catherine burroughs"]},
    {"name": "Robert Aitken", "section": "directory", "slug": "robert-aitken", "aliases": ["aitken", "robert baker aitken"]},
    {"name": "Ananda Maitreya", "section": "directory", "aliases": ["balangoda ananda maitreya"]},
    {"name": "Arya sangha", "section": "directory", "kind": "group"},
    {"name": "Sri Aurobindo", "section": "directory", "slug": "sri-aurobindo", "aliases": ["aurobindo"]},
    {"name": "Swami Bhaktipada", "section": "directory", "aliases": ["bhaktipada", "kirtananda", "swami kirtananda"]},
    {"name": "Helena Blavatsky", "section": "directory", "aliases": ["blavatsky", "madame blavatsky"]},
    {"name": "Paul Carus", "section": "directory", "aliases": ["carus"]},
    {"name": "Swami Chetanananda", "section": "directory", "aliases": ["chetanananda"]},
    {"name": "Chicoine", "section": "directory", "slug": "gb-chicoine", "aliases": ["gary chicoine", "g b chicoine"]},
    {"name": "Chögyam Trungpa", "section": "directory", "slug": "chogyam-trungpa", "aliases": ["chogyam", "trungpa"]},
    {"name": "Chris and Emma", "section": "directory", "kind": "group"},
    {"name": "Daya Mata", "section": "directory", "aliases": ["faye wright"]},
    {"name": "Devamata and Daya", "section": "directory", "kind": "group"},
    {"name": "Devyashrams", "section": "directory", "kind": "group"},
    {"name": "Dharmapata", "section": "directory"},
    {"name": "Dharmapali", "section": "directory", "slug": "ven-dharmapali"},
    {"name": "Karlfried Graf Dürckheim", "section": "directory", "aliases": ["durckheim", "dürckheim"]},
    {"name": "Ecumenical sangha", "section": "directory", "kind": "group"},
    {"name": "Enomiya-Lassalle", "section": "directory", "aliases": ["hugo enomiya-lassalle", "christian zen"]},
    {"name": "René Guénon", "section": "directory", "aliases": ["guenon", "guénon"]},
    {"name": "George Gurdjieff", "section": "directory", "aliases": ["gurdjieff"]},
    {"name": "P.D. Ouspensky", "section": "directory", "slug": "pd-ouspensky", "aliases": ["ouspensky"]},
    {"name": "Madame Ouspensky", "section": "directory", "aliases": ["ouspensky, madame"]},
    {"name": "Maurice Nicoll", "section": "directory", "aliases": ["nicoll"]},
    {"name": "Colin de Ropp", "section": "directory", "aliases": ["de ropp"]},
    {"name": "Alfred Orage", "section": "directory", "aliases": ["orage"]},
    {"name": "John G. Bennett", "section": "directory", "aliases": ["heap", "john g bennett"]},
    {"name": "Jeanne de Salzmann", "section": "directory", "aliases": ["de salzmann"]},
    {"name": "Hansadutta", "section": "directory", "aliases": ["hansadutta swami"]},
    {"name": "Harada-Yasutani-Yamada lineage", "section": "directory", "kind": "group"},
    {"name": "Hare Krishna gurus", "section": "directory", "kind": "group"},
    {"name": "Jae Jah Noh", "section": "directory"},
    {"name": "Jampa Thaye", "section": "directory", "aliases": ["lama jampa thaye"]},
    {"name": "Jayatirtha", "section": "directory", "aliases": ["jayatirtha dasa"]},
    {"name": "John-Roger", "section": "directory", "slug": "john-roger", "aliases": ["john roger higginbotham", "msia", "roger hinkins"]},
    {"name": "Kapilavaddho", "section": "directory", "aliases": ["kapilavaddho bhikkhu"]},
    {"name": "Karuna Dharma", "section": "directory", "aliases": ["rev karuna dharma"]},
    {"name": "Hazrat Inayat Khan", "section": "directory", "slug": "hazrat-inayat-khan", "aliases": ["inayat khan"]},
    {"name": "Klevnick", "section": "directory", "slug": "linda-klevnick", "aliases": ["linda klevnick"]},
    {"name": "Krishna Prem", "section": "directory", "aliases": ["ronald nixon"]},
    {"name": "Kriyananda (Higgins)", "section": "directory", "aliases": ["kriyananda higgins"]},
    {"name": "Kriyananda (Walters)", "section": "directory", "slug": "kriyananda", "aliases": ["swami kriyananda", "donald walters"]},
    {"name": "Lee Lozowick", "section": "directory", "slug": "lee-lozowick", "aliases": ["lozowick"]},
    {"name": "MacDonough", "section": "directory", "slug": "daino-macdonough", "aliases": ["daino macdonough"]},
    {"name": "MacKie", "section": "directory", "slug": "james-mackie"},
    {"name": "Maclaren", "section": "directory", "slug": "leon-maclaren"},
    {"name": "Taizan Maezumi", "section": "directory", "slug": "taizan-maezumi", "aliases": ["maezumi"]},
    {"name": "Mahendranath", "section": "directory", "aliases": ["dadaji", "guru mahendranath"]},
    {"name": "Meher Baba", "section": "directory", "slug": "meher-baba"},
    {"name": "Miao Kwang Sudharma", "section": "directory"},
    {"name": "Nanavira Thera", "section": "directory", "slug": "nanavira-thera", "aliases": ["nanavira"]},
    {"name": "Patrizia Norelli-Bachelet", "section": "directory", "aliases": ["norelli-bachelet"]},
    {"name": "Nyanatiloka", "section": "directory", "aliases": ["nyanatiloka mahathera", "anton gueth"]},
    {"name": "Ole Nydahl", "section": "directory", "slug": "ole-nydahl", "aliases": ["nydahl", "lama ole nydahl"]},
    {"name": "Henry Steel Olcott", "section": "directory", "aliases": ["olcott"]},
    {"name": "Ösel Tendzin", "section": "directory", "slug": "osel-tendzin", "aliases": ["osel tendzin", "thomas rich"]},
    {"name": "Pema Chödrön", "section": "directory", "aliases": ["pema chodron", "deirdre blomfield-brown"]},
    {"name": "Prabhasa Dharma", "section": "directory"},
    {"name": "A.C. Bhaktivedanta Swami Prabhupada", "section": "directory", "slug": "a-c-bhaktivedanta-swami-prabhupada", "aliases": ["prabhupada"]},
    {"name": "Rajarsi Janakananda", "section": "directory", "aliases": ["james j lynn"]},
    {"name": "Ramana Maharshi", "section": "directory", "slug": "ramana-maharshi", "aliases": ["ramana maharishi"]},
    {"name": "Salanave", "section": "directory", "slug": "miriam-salanave", "aliases": ["miriam salanave"]},
    {"name": "Sangharakshita", "section": "directory", "slug": "sangharakshita", "aliases": ["dennis lingwood"]},
    {"name": "Satchakrananda", "section": "directory"},
    {"name": "Schloegl", "section": "directory", "slug": "irmgard-schloegl", "aliases": ["frederick schloegl", "irmgard schloegl"]},
    {"name": "Frithjof Schuon", "section": "directory", "aliases": ["schuon"]},
    {"name": "Shankar Das", "section": "directory"},
    {"name": "Shunyata", "section": "directory", "aliases": ["alfred sorensen"]},
    {"name": "Siddhaswarupananda", "section": "directory", "aliases": ["siddhaswarupa"]},
    {"name": "Soyen Shaku", "section": "directory", "aliases": ["shaku soyen"]},
    {"name": "Subramuniyaswami", "section": "directory", "aliases": ["sivaya subramuniyaswami", "gurudeva"]},
    {"name": "Sufi movement and Sufi order", "section": "directory", "kind": "group"},
    {"name": "Ajahn Sumedho", "section": "directory", "slug": "ajahn-sumedho", "aliases": ["sumedho"]},
    {"name": "Teundroup", "section": "directory", "slug": "lama-denis-teundroup", "aliases": ["denis teundroup"]},
    {"name": "Tulkus", "section": "directory", "kind": "group"},
    {"name": "Tundra Wind", "section": "directory"},
    {"name": "Alice Coltrane / Turiyasangitananda", "section": "directory", "aliases": ["turiyasangitananda", "alice coltrane"]},
    {"name": "Irmgard Tweedie", "section": "directory", "aliases": ["tweedie"]},
    {"name": "Paul Twitchell", "section": "directory", "aliases": ["twitchell", "eckankar"]},
    {"name": "Vipassana sangha", "section": "directory", "kind": "group"},
    {"name": "S.N. Goenka", "section": "directory", "slug": "sn-goenka", "aliases": ["goenka", "satya narayan goenka"]},
    {"name": "Swami Vivekananda", "section": "directory", "slug": "swami-vivekananda", "aliases": ["vivekananda"]},
    {"name": "Paramahansa Yogananda", "section": "directory", "slug": "paramahansa-yogananda", "aliases": ["yogananda"]},
    {"name": "Yogeshwar Muni", "section": "directory"},
    {"name": "Dhyani Ywahoo", "section": "directory", "aliases": ["ywahoo"]},
    {"name": "Adi Da Samraj", "section": "directory", "slug": "adi-da", "aliases": ["da free john", "franklin jones"]},
    {"name": "Joya Santanya", "section": "directory", "aliases": ["joya"]},
    # Appendix mini-biographies
    {"name": "Abhayananda / Haines", "section": "appendix", "slug": "swami-abhayananda-haines", "aliases": ["haines", "brit haines"]},
    {"name": "Omraam Mikhaël Aïvanhov", "section": "appendix", "aliases": ["aivanhov"]},
    {"name": "Atulananda", "section": "appendix", "slug": "swami-atulananda", "aliases": ["c j heijbel"]},
    {"name": "Titus Burckhardt", "section": "appendix", "aliases": ["burckhardt"]},
    {"name": "Wolfgang Dahlke", "section": "appendix", "aliases": ["dahlke"]},
    {"name": "Alexandra David-Néel", "section": "directory", "aliases": ["david-neel", "david-neel"]},
    {"name": "Walter Evans-Wentz", "section": "appendix", "aliases": ["evans-wentz"]},
    {"name": "Wallace D. Wattles", "section": "appendix", "aliases": ["goddard"]},
    {"name": "Christmas Humphreys", "section": "appendix", "aliases": ["humphreys"]},
    {"name": "J. Krishnamurti", "section": "appendix", "slug": "j-krishnamurti", "aliases": ["krishnamurti"]},
    {"name": "Lobsang Rampa", "section": "appendix", "aliases": ["t lobsang rampa"]},
    {"name": "Lokanatha", "section": "appendix", "aliases": ["lokanatha mahathera"]},
    {"name": "Sister Nivedita", "section": "appendix", "aliases": ["nivedita", "margaret noble"]},
    {"name": "William Walker Atkinson / Ramacharaka", "section": "appendix", "slug": "william-walker-atkinson", "aliases": ["ramacharaka", "atkinson", "yogi ramacharaka"]},
    {"name": "Swami Sivananda", "section": "appendix", "slug": "swami-sivananda", "aliases": ["sivananda"]},
    {"name": "Uppalavanna", "section": "appendix", "aliases": ["uppalavanna bhikkhuni"]},
]


def normalize_name(value: str) -> str:
    value = unicodedata.normalize("NFKD", value)
    value = value.encode("ascii", "ignore").decode("ascii")
    value = value.lower()
    value = re.sub(r"[^a-z0-9\s-]", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    return value


def yaml_quote(value: str) -> str:
    if re.search(r'[:#\[\]{}&*!|>\'"%@`]', value) or value.startswith(("-", " ")):
        return json.dumps(value)
    return value


def build_indexes() -> tuple[dict[str, Path], dict[str, str], dict[str, set[str]]]:
    by_id: dict[str, Path] = {}
    by_name: dict[str, str] = {}
    alias_index: dict[str, set[str]] = {}

    for md in ROOT.rglob("*.md"):
        if md.name in ("index.md", "TAXONOMY.md", "README.md"):
            continue
        if md.name.startswith("book-of-"):
            continue
        text = md.read_text(encoding="utf-8", errors="replace")
        id_m = re.search(r"^id:\s*(.+?)\s*$", text, re.MULTILINE)
        name_m = re.search(r"^name:\s*(.+?)\s*$", text, re.MULTILINE)
        if not id_m:
            continue
        tid = id_m.group(1).strip().strip('"')
        by_id[tid] = md
        names = {normalize_name(tid.replace("-", " "))}
        if name_m:
            names.add(normalize_name(name_m.group(1).strip().strip('"')))
        aka_m = re.search(r"^known_also_as:\s*\[(.*)\]\s*$", text, re.MULTILINE)
        if aka_m:
            for part in re.findall(r'"([^"]+)"', aka_m.group(1)):
                names.add(normalize_name(part))
        for n in names:
            by_name.setdefault(n, tid)
            alias_index.setdefault(n, set()).add(tid)
    return by_id, by_name, alias_index


def resolve_slug(entry: dict[str, object], by_id: dict[str, Path], by_name: dict[str, str]) -> str | None:
    if slug := entry.get("slug"):
        return slug if slug in by_id else None
    candidates = [normalize_name(str(entry["name"]))]
    candidates.extend(normalize_name(a) for a in entry.get("aliases", []))
    for candidate in candidates:
        if candidate in by_name:
            return by_name[candidate]
    return None


def add_source_to_file(path: Path, source: str, tag: str) -> bool:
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
        else:
            text = re.sub(
                r"^(last_updated: .+)$",
                rf"sources:\n  - {yaml_quote(source)}\n\\1",
                text,
                count=1,
                flags=re.MULTILINE,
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


def main() -> None:
    by_id, by_name, _ = build_indexes()
    matched: list[dict[str, str]] = []
    unmatched: list[dict[str, str]] = []
    groups: list[dict[str, str]] = []
    updated_files: list[str] = []

    for entry in RAWLINSON_ENTRIES:
        if entry.get("kind") == "group":
            groups.append({"name": str(entry["name"]), "section": str(entry["section"])})
            continue
        slug = resolve_slug(entry, by_id, by_name)
        record = {
            "rawlinson_name": str(entry["name"]),
            "section": str(entry["section"]),
            "matched_slug": slug or "",
            "matched_path": str(by_id[slug].relative_to(ROOT)) if slug else "",
        }
        if slug:
            matched.append(record)
            if add_source_to_file(by_id[slug], RAWLINSON_SOURCE, RAWLINSON_TAG):
                updated_files.append(record["matched_path"])
        else:
            unmatched.append(record)

    report = {
        "source": RAWLINSON_BOOK,
        "generated": TODAY,
        "summary": {
            "directory_and_appendix_entries": len(RAWLINSON_ENTRIES),
            "individual_entries": len(RAWLINSON_ENTRIES) - len(groups),
            "group_entries": len(groups),
            "matched_in_project": len(matched),
            "unmatched": len(unmatched),
            "profiles_updated": len(updated_files),
        },
        "matched": matched,
        "unmatched": unmatched,
        "groups": groups,
        "updated_files": sorted(updated_files),
    }

    out_json = ROOT / "scripts" / "rawlinson-crossref-report.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(json.dumps(report["summary"], indent=2))
    print(f"Report written to {out_json.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
