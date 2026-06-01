#!/usr/bin/env python3
"""Import Sanbo Zen International teachers with photos."""

from __future__ import annotations

import json
import re
import time
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
SOURCE_URL = "https://sanbo-zen-international.org/en/teachers/"
BASE = "https://sanbo-zen-international.org"
TODAY = "2026-06-01"
USER_AGENT = "SpiritualTeachersBot/1.0 (research/educational)"
FOLDER = ROOT / "buddhist" / "zen"
IMAGE_DIR = ROOT / "static" / "img" / "teachers" / "sanbo-zen"
RANKS = {"Zen Masters", "Associate Zen Masters", "Zen Teachers"}

SLUG_OVERRIDES = {
    "Masamichi Yamada": "masamichi-yamada",
    "David R. Loy": "david-loy",
    "Teresa (Nenates) Albert": "teresa-albert",
    "Anton (Toni) Maier": "anton-maier",
    "Mervyn M. Lander": "mervyn-lander",
    "Cecilie M. Lander": "cecilie-lander",
    "Pièrre Philippon": "pierre-philippon",
    "Katharina Shepherd-Kobel": "katharina-shepherd-kobel",
    "Maria Reis-Habito": "maria-reis-habito",
    "LiYea Yang Bretz": "liyea-yang-bretz",
    "Wah Keong Boey": "wah-keong-boey",
    "Angeles Martinez-Paredes": "angeles-martinez-paredes",
    "Kathleen Pruit": "kathleen-pruit",
    "Marlis Müting": "marlis-muting",
    "Dagmar Höhr": "dagmar-hohr",
    "Hannelore Müller": "hannelore-muller",
    "Gerhard Schütte": "gerhard-schutte",
}


def fetch_html(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8", errors="replace")


def slugify(name: str) -> str:
    if name in SLUG_OVERRIDES:
        return SLUG_OVERRIDES[name]
    s = name.lower()
    s = re.sub(r"\([^)]*\)", "", s)
    s = s.replace("ü", "u").replace("ö", "o").replace("ä", "a").replace("è", "e").replace("é", "e")
    s = re.sub(r"[''.]", "", s)
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def yaml_quote(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def parse_appointments(raw) -> list[str]:
    if isinstance(raw, list):
        return raw
    if isinstance(raw, str) and raw.strip():
        return [raw.strip()]
    return []


def parse_card(card, rank: str | None) -> dict | None:
    img = card.select_one("img")
    if not img:
        return None
    src = img.get("src", "")
    if "teachers-photo" not in src and "master-ryoun" not in src:
        return None

    if card.select_one(".teacher-name-main"):
        en = card.select_one(".teacher-name-main").get_text(strip=True)
        ja = card.select_one(".teacher-name-sub")
        ja = ja.get_text(strip=True) if ja else ""
        en = re.sub(r"^Abbot\s+", "", en)
        dl = card.select_one("dl.teacher-info-description-list")
        bio_el = card.select_one(".card-content p")
    else:
        en = card.select_one(".master-name").get_text(strip=True)
        ja_el = card.select_one(".master-sub-name")
        ja = ja_el.get_text(strip=True) if ja_el else ""
        dl = card.select_one("dl.master-info-description-list")
        bio_el = card.select_one(".master-info-body p")
        rank = rank or "Zen Masters"

    fields: dict[str, str | list[str]] = {}
    if dl:
        for dt in dl.find_all("dt"):
            dd = dt.find_next_sibling("dd")
            key = dt.get_text(strip=True)
            if not dd:
                continue
            if key == "Appointment year":
                ps = dd.find_all("p")
                fields[key] = [p.get_text(" ", strip=True) for p in ps] if ps else [dd.get_text(" ", strip=True)]
            else:
                fields[key] = dd.get_text(" ", strip=True)

    centers = []
    for a in card.select(".teacher-related-site"):
        text_el = a.select_one(".teacher-related-site-text")
        if text_el:
            centers.append({"name": text_el.get_text(strip=True), "url": a.get("href", "")})

    return {
        "name_en": en,
        "name_ja": ja,
        "rank": rank,
        "dharma_name": fields.get("Teacher name", ""),
        "countries": fields.get("Country of main activity", ""),
        "appointments": parse_appointments(fields.get("Appointment year", [])),
        "centers": centers,
        "bio": bio_el.get_text(" ", strip=True) if bio_el else "",
        "image": BASE + src if src.startswith("/") else src,
    }


def scrape_teachers(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    teachers: list[dict] = []
    current_rank: str | None = None

    master = soup.select_one(".master-profile-card")
    if master:
        parsed = parse_card(master, "Zen Masters")
        if parsed:
            teachers.append(parsed)

    for section in soup.select(".js-view-switch-section, section.base-child-section"):
        heading = section.find("h3")
        if heading and heading.get_text(strip=True) in RANKS:
            current_rank = heading.get_text(strip=True)
        for card in section.select(".teacher-list-card"):
            parsed = parse_card(card, current_rank)
            if parsed:
                teachers.append(parsed)

    return teachers


def download_image(url: str, dest: Path) -> bool:
    if dest.exists() and dest.stat().st_size > 0:
        return True
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=60) as resp:
            dest.write_bytes(resp.read())
        time.sleep(0.2)
        return True
    except Exception as exc:
        print(f"  image fail {dest.name}: {exc}")
        return False


def infer_nationality(countries: str) -> str:
    c = countries.lower()
    if "usa" in c or "united states" in c:
        if "," in countries:
            return "International"
        return "American"
    if "germany" in c and "," not in countries:
        return "German"
    if "japan" in c and "," not in countries:
        return "Japanese"
    if "uk" in c or "britain" in c:
        return "British"
    if "france" in c:
        return "French"
    if "canada" in c and "," not in countries:
        return "Canadian"
    if "australia" in c and "," not in countries:
        return "Australian"
    if "philippines" in c and "," not in countries:
        return "Filipino"
    if "spain" in c and "," not in countries:
        return "Spanish"
    if "switzerland" in c:
        return "Swiss"
    if "sweden" in c:
        return "Swedish"
    if "singapore" in c:
        return "Singaporean"
    if "austria" in c:
        return "Austrian"
    return ""


def build_bio(teacher: dict) -> str:
    if teacher["bio"]:
        return teacher["bio"]
    name = teacher["name_en"]
    rank = (teacher.get("rank") or "Zen Teacher").lower()
    dharma = teacher.get("dharma_name") or ""
    countries = teacher.get("countries") or "international centers"
    parts = [
        f"{name} is a {rank} in the Sanbo Zen tradition (Sanbo Kyodan lineage descended from Yamada Koun Roshi)."
    ]
    if dharma:
        parts.append(f"Dharma name: {dharma}.")
    parts.append(f"Primary countries of activity: {countries}.")
    if teacher.get("centers"):
        parts.append(f"Associated with {teacher['centers'][0]['name']}.")
    return " ".join(parts)


def make_page(teacher: dict, slug: str, photo_path: str, existing_text: str | None = None) -> str:
    name = teacher["name_en"]
    rank = teacher.get("rank") or "Zen Teacher"
    dharma = teacher.get("dharma_name", "")
    countries = teacher.get("countries", "")
    appointments = teacher.get("appointments", [])
    centers = teacher.get("centers", [])
    nationality = infer_nationality(countries)
    website = centers[0]["url"] if centers else ""
    dharma_transmission = rank in ("Zen Masters", "Associate Zen Masters")

    known_also = []
    if dharma:
        known_also.append(dharma)
    if teacher.get("name_ja"):
        known_also.append(teacher["name_ja"])
    if rank == "Zen Masters" and "Yamada" in name:
        known_also.extend(["Yamada Ryoun Roshi", "Ryoun Roshi"])

    core = [f"Sanbo Zen {rank}"]
    if dharma:
        core.append(f"Dharma name: {dharma}")
    if appointments:
        core.append("; ".join(appointments[:2]))

    associated = []
    for c in centers:
        associated.append({"name": c["name"], "location": countries, "url": c.get("url", "")})

    lines = [
        "---",
        f"id: {slug}",
        f"name: {name}",
    ]
    if known_also:
        lines.append("known_also_as:")
        for item in known_also[:5]:
            lines.append(f"  - {yaml_quote(item)}")
    else:
        lines.append("known_also_as: []")
    if teacher.get("name_ja"):
        lines.append("name_other_scripts:")
        lines.append(f"  - {yaml_quote(teacher['name_ja'])}")
    lines.extend([
        f"photo_url: {yaml_quote(photo_path)}",
        "born: null",
        "died: null",
        "status: living",
    ])
    if nationality:
        lines.append(f"nationality: {nationality}")
    if associated:
        lines.append("associated_centers:")
        for c in associated[:3]:
            lines.append(f"  - name: {yaml_quote(c['name'])}")
            if c.get("location"):
                lines.append(f"    location: {yaml_quote(c['location'])}")
    lines.extend([
        "primary_tradition: Buddhism",
        "sub_tradition: Zen / Sanbo Zen",
        "school: Sanbo Zen (Sanbo Kyodan)",
        "lineage_chain:",
        "  - Shakyamuni Buddha",
        "  - Haku'un Yasutani",
        "  - Yamada Koun Roshi",
        f"  - {name}",
        "teacher: Yamada Koun Roshi",
        f"dharma_transmission: {'true' if dharma_transmission else 'false'}",
        "core_teachings:",
    ])
    for item in core[:4]:
        lines.append(f"  - {yaml_quote(item)}")
    lines.extend([
        'approach: "Koan introspection, sesshin, zazen, sanzen"',
        "teaching_style: [koan, sesshin, zazen, sanzen]",
        "key_concepts:",
        "  - Kensho",
        "  - Koan study",
        "  - Sanbo Zen",
        "languages_spoken: [English]",
        "languages_taught_in: [English, Japanese, German, French, Spanish]",
    ])
    if website:
        lines.append(f"website: {yaml_quote(website)}")
    else:
        lines.append('website: "https://sanbo-zen-international.org/en/teachers/"')
    lines.extend([
        "online_teachings: true",
        "tags:",
        "  - buddhism",
        "  - zen",
        "  - sanbo-zen",
        "  - contemporary",
        "era: contemporary",
        "nondual_emphasis: high",
        "docusaurus_category: buddhist/zen",
        "profile_completeness: partial",
        f"last_updated: {yaml_quote(TODAY)}",
        "sources:",
        f"  - {yaml_quote(SOURCE_URL)}",
        "---",
        "",
        f"# {name}",
        "",
        f"![{name}]({photo_path})",
        "",
    ])

    if existing_text:
        # Preserve rich existing body after first heading block when updating
        body = re.sub(r"^#\s+.+\n+(?:!\[[^\]]*\]\([^)]+\)\n+)?", "", existing_text, count=1, flags=re.MULTILINE)
        body = body.strip()
        if body:
            lines.append(body)
            lines.append("")
            return "\n".join(lines)

    lines.append(build_bio(teacher))
    lines.extend([
        "",
        f"Profile on [Sanbo Zen International]({SOURCE_URL}).",
        "",
    ])
    return "\n".join(lines)


def update_photo_in_existing(path: Path, photo_path: str, name: str) -> bool:
    text = path.read_text(encoding="utf-8")
    original = text

    if re.search(r'^photo_url:\s*""\s*$', text, re.MULTILINE):
        text = re.sub(r'^photo_url:\s*""\s*$', f'photo_url: "{photo_path}"', text, count=1, flags=re.MULTILINE)
    else:
        text = re.sub(r'^photo_url:\s*".*?"\s*$', f'photo_url: "{photo_path}"', text, count=1, flags=re.MULTILINE)

    if f"]({photo_path})" not in text:
        text = re.sub(
            rf"^(# {re.escape(name)}\n\n)",
            rf"\1![{name}]({photo_path})\n\n",
            text,
            count=1,
            flags=re.MULTILINE,
        )

    if text != original:
        path.write_text(text, encoding="utf-8")
        return True
    return False


def main() -> None:
    print("Fetching Sanbo Zen teachers...", flush=True)
    html = fetch_html(SOURCE_URL)
    teachers = scrape_teachers(html)
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)

    created, updated, skipped = [], [], []
    report = {"teachers": [], "created": [], "updated": [], "skipped": []}

    for teacher in teachers:
        slug = slugify(teacher["name_en"])
        ext = Path(teacher["image"]).suffix or ".webp"
        image_file = IMAGE_DIR / f"{slug}{ext}"
        photo_path = f"/img/teachers/sanbo-zen/{slug}{ext}"
        path = FOLDER / f"{slug}.md"

        ok = download_image(teacher["image"], image_file)
        if not ok and "00_non.webp" in teacher["image"]:
            print(f"  no photo for {teacher['name_en']}, using placeholder skip")

        existing = path.read_text(encoding="utf-8") if path.exists() else None
        if existing:
            if update_photo_in_existing(path, photo_path, teacher["name_en"]):
                updated.append(slug)
                print(f"  ~ updated {slug}")
            else:
                skipped.append(slug)
            continue

        content = make_page(teacher, slug, photo_path)
        path.write_text(content, encoding="utf-8")
        created.append(slug)
        print(f"  + {teacher['name_en']} -> {slug}")

        report["teachers"].append(
            {
                "name": teacher["name_en"],
                "slug": slug,
                "rank": teacher.get("rank"),
                "photo": photo_path,
                "image_source": teacher["image"],
            }
        )

    report["created"] = created
    report["updated"] = updated
    report["skipped"] = skipped
    out = ROOT / "scripts" / "sanbo-zen-import-report.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nCreated {len(created)}, updated {len(updated)}, skipped {len(skipped)}")
    print(f"Report: {out}")


if __name__ == "__main__":
    main()
