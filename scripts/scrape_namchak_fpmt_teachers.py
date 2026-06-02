#!/usr/bin/env python3
"""Scrape teachers from Namchak and FPMT teacher pages."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import date
from html import unescape
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = Path(__file__).with_name("namchak-fpmt-teachers-scrape.json")
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"

SOURCES = {
    "namchak": "https://www.namchak.org/about/teachers/",
    "fpmt_spiritual_director": "https://fpmt.org/teachers/spiritual-director/",
    "fpmt_resident": "https://fpmt.org/teachers/resident/",
}

COUNTRY_HEADERS = {
    "Australia", "Canada", "Colombia", "France", "Germany", "India", "Italy",
    "Malaysia", "Mongolia", "Nepal", "Netherlands", "New Zealand", "Russia",
    "Singapore", "Spain", "Sweden", "Taiwan", "United Kingdom", "United States",
}

FPMT_FOUNDERS = [
    {
        "name": "Lama Thubten Yeshe",
        "slug": "lama-thubten-yeshe",
        "url": "https://fpmt.org/teachers/yeshe/",
        "bio_url": "https://fpmt.org/teachers/yeshe/jointbio/",
        "role": "FPMT Founder",
    },
    {
        "name": "Lama Thubten Zopa Rinpoche",
        "slug": "thubten-zopa-rinpoche",
        "url": "https://fpmt.org/teachers/zopa/",
        "bio_url": "https://fpmt.org/teachers/yeshe/jointbio/",
        "role": "FPMT Founder / Spiritual Director",
    },
    {
        "name": "Tenzin Gyatso, 14th Dalai Lama",
        "slug": "dalai-lama",
        "url": "https://fpmt.org/teachers/hhdl/",
        "bio_url": "https://fpmt.org/teachers/hhdl/",
        "role": "Inspiration & Guide of FPMT",
    },
]


def fetch(url: str) -> str:
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=45)
    resp.raise_for_status()
    return resp.text


def clean_text(text: str) -> str:
    text = unescape(text or "")
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def strip_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    return clean_text(soup.get_text("\n", strip=True))


def best_image_url(urls: list[str]) -> str:
    cleaned: list[str] = []
    for url in urls:
        url = url.split()[0].strip()
        if not url or url.startswith("data:"):
            continue
        if any(x in url.lower() for x in (".pdf", "icon-scroll", "logo")):
            continue
        if not url.startswith("http"):
            url = urljoin("https://fpmt.org/", url)
        cleaned.append(url)
    if not cleaned:
        return ""
    # Prefer full-size over thumbnail dimensions in filename
    cleaned.sort(key=lambda u: ("150x" in u or "121x" in u or "100x" in u, len(u)))
    return cleaned[0]


def slugify(name: str) -> str:
    s = name.lower()
    s = re.sub(r"^(geshe|ven\.|venerable|khen rinpoche|gyumed khensur rinpoche)\s+", "", s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


NAMCHAK_IMAGE_BY_SLUG = {
    "gochen-tulku-sangak-rinpoche": "Gochen-Tulku-Sangak-Rinpoche.jpg",
    "lama-tsomo": "Lama-Tsomo.jpg",
    "khen-rinpoche": "Khen-Rinpoche.jpg",
    "aaron-stern": "Aaron-Stern.jpg",
    "justin-kirkwood": "Justin-Kirkwood.jpg",
    "dorlop-choenyi-sangmo": "Dorlop-Choenyi-Sangmo.jpg",
    "jetsunma-jamyang-yeshe-palmo": "Jetsunma-Jamyang-Yeshe-Palmo.jpg",
    "lama-chonyi": "Lama-Chonyi.jpg",
    "eliza": "Eliza-Bishop.jpg",
}


def namchak_upload_markdown() -> Path | None:
    candidates = [
        Path("/Users/paulbloch/.cursor/projects/Users-paulbloch-Documents-Claude-Projects-Spiritual-Teachers/uploads/teachers-0.md"),
        ROOT / "uploads" / "teachers-0.md",
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


def parse_namchak_markdown_bios(text: str) -> dict[str, dict]:
    bios: dict[str, dict] = {}
    sections = re.split(r"\n####\s+", text)
    for section in sections[1:]:
        lines = section.strip().splitlines()
        if not lines:
            continue
        name = lines[0].strip()
        body_lines: list[str] = []
        role = ""
        for line in lines[1:]:
            if line.strip().lower() == "scroll":
                break
            if not role and line.strip() and not line.startswith("Tulku") and not line.startswith("Lama ") and len(line) < 120:
                if any(k in line for k in ("Teacher", "Scholar", "Director", "Translator", "Yoga", "Founder")):
                    role = line.strip()
                    continue
            if line.strip():
                body_lines.append(line.strip())
        paras: list[str] = []
        current: list[str] = []
        for line in body_lines:
            if not line:
                if current:
                    paras.append(" ".join(current))
                    current = []
            else:
                current.append(line)
        if current:
            paras.append(" ".join(current))
        bios[name.lower()] = {
            "role": role,
            "bio": "\n\n".join(paras),
            "bio_paragraphs": paras,
        }
    return bios


def fetch_namchak_wp_html() -> str:
    resp = requests.get(
        "https://www.namchak.org/wp-json/wp/v2/pages?slug=teachers",
        headers={"User-Agent": USER_AGENT},
        timeout=45,
    )
    resp.raise_for_status()
    pages = resp.json()
    if not pages:
        raise RuntimeError("Namchak teachers page not found via WP API")
    return pages[0]["content"]["rendered"]


def parse_namchak() -> list[dict]:
    html = fetch_namchak_wp_html()
    soup = BeautifulSoup(html, "html.parser")

    cards: list[dict] = []
    for block in soup.find_all(string=re.compile(r"Guide Slug \[will be hidden\]")):
        slug_m = re.search(r"Guide Slug \[will be hidden\] = (\S+)", str(block))
        slug = slug_m.group(1) if slug_m else ""
        card_root = block.find_parent()
        h3 = None
        for _ in range(12):
            if card_root is None:
                break
            h3 = card_root.find("h3")
            if h3:
                break
            card_root = card_root.parent
        name = clean_text(h3.get_text()) if h3 else slug.replace("-", " ").title()
        role = ""
        if h3:
            role_el = h3.find_next(["p", "div", "span"])
            if role_el:
                role = clean_text(role_el.get_text())
        img = ""
        if card_root:
            for img_el in card_root.find_all("img"):
                src = img_el.get("src") or ""
                if "wp-content/uploads" in src and "icon" not in src:
                    img = src
                    break
        if not img and slug in NAMCHAK_IMAGE_BY_SLUG:
            img = f"https://www.namchak.org/wp-content/uploads/2025/12/{NAMCHAK_IMAGE_BY_SLUG[slug]}"
        cards.append({"slug": slug, "name": name, "role": role, "photo_url": img})

    bios: dict[str, dict] = {}
    upload = namchak_upload_markdown()
    if upload:
        bios = parse_namchak_markdown_bios(upload.read_text(encoding="utf-8"))
    else:
        for h4 in soup.find_all(["h4", "h3"]):
            name = clean_text(h4.get_text())
            if name.lower().startswith("teachers of"):
                continue
            paras: list[str] = []
            for sib in h4.next_siblings:
                if getattr(sib, "name", None) in {"h3", "h4"}:
                    break
                txt = clean_text(getattr(sib, "get_text", lambda *a, **k: str(sib))("\n", strip=True))
                if txt and txt.lower() not in {"scroll", name.lower()}:
                    paras.append(txt)
            if paras:
                bios[name.lower()] = {"bio": "\n\n".join(paras), "bio_paragraphs": paras, "role": ""}

    # Regex fallback on rendered HTML for bios
    if not bios:
        for m in re.finditer(
            r"<h4[^>]*>(?P<name>[^<]+)</h4>(?P<body>.*?)(?=<h4|$)",
            html,
            re.S | re.I,
        ):
            name = clean_text(m.group("name"))
            body = strip_html(m.group("body"))
            paras = [p.strip() for p in re.split(r"\n{2,}", body) if len(p.strip()) > 40]
            if paras:
                bios[name.lower()] = {"bio": "\n\n".join(paras), "bio_paragraphs": paras, "role": ""}

    teachers: list[dict] = []
    for card in cards:
        bio_entry = bios.get(card["name"].lower(), {})
        if not bio_entry:
            for key, val in bios.items():
                if key.split()[0] in card["name"].lower() or card["name"].lower().split()[0] in key:
                    bio_entry = val
                    break
        teachers.append({
            "source": "namchak",
            "source_url": SOURCES["namchak"],
            "slug": card["slug"],
            "name": card["name"],
            "role": bio_entry.get("role") or card["role"],
            "organization": "Namchak Foundation / Namchak Retreat Ranch",
            "school": "Namchak lineage (Nyingma / Vajrayana)",
            "photo_url": card["photo_url"],
            "bio": bio_entry.get("bio", ""),
            "bio_paragraphs": bio_entry.get("bio_paragraphs", []),
            "website": "https://www.namchak.org/",
        })
    return teachers


def fpmt_main_content(soup: BeautifulSoup) -> BeautifulSoup | None:
    for sel in (".entry-content", "article .post-content", "#content article", "article"):
        node = soup.select_one(sel)
        if node and len(node.get_text(strip=True)) > 400:
            return node
    return soup.body


def parse_fpmt_page(url: str, name: str, slug: str, role: str) -> dict:
    html = fetch(url)
    soup = BeautifulSoup(html, "html.parser")
    content = fpmt_main_content(soup)
    imgs: list[str] = []
    if content:
        for img in content.find_all("img"):
            src = img.get("src") or ""
            if "wp-content/uploads/teachers" in src:
                imgs.append(src)
    if not imgs:
        for img in soup.find_all("img"):
            src = img.get("src") or ""
            if "wp-content/uploads/teachers" in src:
                imgs.append(src)

    bio = strip_html(str(content)) if content else ""
    # Trim nav noise from top
    for marker in ("# Founders", "Founders", "His Holiness the Dalai Lama"):
        idx = bio.find(marker)
        if idx > 200:
            bio = bio[idx:]
            break
    bio = re.sub(r"(DONATE|MENU|MENUMENU|Tagged:.*$)", "", bio, flags=re.I).strip()

    return {
        "source": "fpmt_spiritual_director",
        "source_url": url,
        "slug": slug,
        "name": name,
        "role": role,
        "organization": "Foundation for the Preservation of the Mahayana Tradition (FPMT)",
        "school": "Gelug / Mahayana (FPMT)",
        "photo_url": best_image_url(imgs),
        "bio": bio[:12000],
        "bio_paragraphs": [p.strip() for p in re.split(r"\n{2,}", bio) if len(p.strip()) > 40],
        "website": url,
    }


def parse_fpmt_joint_bio() -> str:
    html = fetch("https://fpmt.org/teachers/yeshe/jointbio/")
    soup = BeautifulSoup(html, "html.parser")
    content = fpmt_main_content(soup)
    if not content:
        return ""
    text = content.get_text("\n\n", strip=True)
    # Remove repeated menu blocks
    chunks = [c.strip() for c in text.split("\n\n") if len(c.strip()) > 80]
    filtered = []
    for c in chunks:
        if any(x in c for x in ("DONATE", "Willkommen", "Bienvenidos", "FPMT Homepage")):
            continue
        filtered.append(c)
    return "\n\n".join(filtered[:40])


def parse_fpmt_resident() -> list[dict]:
    html = fetch(SOURCES["fpmt_resident"])
    soup = BeautifulSoup(html, "html.parser")
    teachers: list[dict] = []
    current_country = ""

    for row in soup.find_all("tr"):
        cells = row.find_all("td")
        if not cells:
            continue
        for cell in cells:
            text = clean_text(cell.get_text(" | ", strip=True))
            if text in COUNTRY_HEADERS:
                current_country = text
                continue
            if not text or text.endswith("|") and len(text) < 20:
                continue

            imgs = [img.get("src", "") for img in cell.find_all("img")]
            links = [a.get("href", "") for a in cell.find_all("a", href=True)]
            bio_pdf = next((urljoin("https://fpmt.org/", l) for l in links if l.lower().endswith(".pdf")), "")

            center_links = [
                urljoin("https://fpmt.org/", l)
                for l in links
                if "centers" in l or "oseling.com" in l or "tsechenling.org" in l or "maitripa.org" in l or "centromunigyana" in l or "nagarjuna" in l or "tsummonastery" in l
            ]
            center_url = center_links[0] if center_links else ""
            center_name = ""
            if " | " in text:
                name_part, center_part = text.split(" | ", 1)
                center_name = center_part.strip(" |")
            else:
                name_part = text

            name = clean_text(re.sub(r"\s+\|\s*$", "", name_part))
            if not name or name in COUNTRY_HEADERS or name.rstrip("|").strip() in COUNTRY_HEADERS:
                continue
            if re.fullmatch(r"[A-Za-z ]+\|", name):
                continue

            teachers.append({
                "source": "fpmt_resident",
                "source_url": SOURCES["fpmt_resident"],
                "slug": slugify(name),
                "name": name,
                "role": "FPMT Resident Teacher",
                "organization": "FPMT",
                "school": "Gelug / FPMT",
                "country": current_country,
                "center": center_name,
                "center_url": center_url,
                "photo_url": best_image_url(imgs),
                "bio_pdf": bio_pdf,
                "bio": "",
                "bio_paragraphs": [],
                "website": center_url or SOURCES["fpmt_resident"],
            })
    return teachers


def enrich_resident_pdf_bios(teachers: list[dict]) -> None:
    for t in teachers:
        pdf = t.get("bio_pdf")
        if not pdf:
            continue
        try:
            # pdftotext if available
            result = subprocess.run(
                ["pdftotext", "-layout", "-", "-"],
                input=fetch(pdf).encode("latin-1", errors="ignore"),
                capture_output=True,
                timeout=30,
                check=False,
            )
            if result.returncode == 0 and result.stdout:
                bio = result.stdout.decode("utf-8", errors="replace").strip()
                if len(bio) > 100:
                    t["bio"] = bio[:12000]
                    t["bio_paragraphs"] = [p.strip() for p in re.split(r"\n{2,}", bio) if len(p.strip()) > 40]
        except (FileNotFoundError, OSError):
            pass


def dedupe_teachers(teachers: list[dict]) -> list[dict]:
    seen: set[tuple[str, ...]] = set()
    out: list[dict] = []
    for t in teachers:
        if t["source"] == "fpmt_resident":
            key = (t["source"], t.get("slug") or t["name"].lower(), t.get("center", ""))
        else:
            key = (t["source"], t.get("slug") or t["name"].lower())
        if key in seen:
            continue
        seen.add(key)
        out.append(t)
    return out


def main() -> None:
    print("Scraping Namchak teachers...")
    namchak = parse_namchak()
    print(f"  {len(namchak)} teachers")

    print("Scraping FPMT spiritual directors / founders...")
    joint_bio = parse_fpmt_joint_bio()
    fpmt_sd: list[dict] = []
    for entry in FPMT_FOUNDERS:
        teacher = parse_fpmt_page(entry["url"], entry["name"], entry["slug"], entry["role"])
        if joint_bio and entry["slug"] in {"lama-thubten-yeshe", "thubten-zopa-rinpoche"}:
            teacher["bio"] = joint_bio
            teacher["bio_paragraphs"] = [p.strip() for p in re.split(r"\n{2,}", joint_bio) if len(p.strip()) > 40]
            teacher["bio_source"] = entry["bio_url"]
        fpmt_sd.append(teacher)
    print(f"  {len(fpmt_sd)} teachers")

    print("Scraping FPMT resident teachers...")
    fpmt_res = parse_fpmt_resident()
    enrich_resident_pdf_bios(fpmt_res)
    print(f"  {len(fpmt_res)} teachers")

    all_teachers = dedupe_teachers(namchak + fpmt_sd + fpmt_res)
    payload = {
        "scraped_at": date.today().isoformat(),
        "sources": SOURCES,
        "counts": {
            "namchak": len(namchak),
            "fpmt_spiritual_director": len(fpmt_sd),
            "fpmt_resident": len(fpmt_res),
            "total": len(all_teachers),
            "total_raw": len(namchak) + len(fpmt_sd) + len(fpmt_res),
        },
        "notes": [
            "Namchak content fetched via WordPress REST API (public HTML is JS-rendered).",
            "FPMT spiritual-director page has no public registered-teacher roster; founders/HHDL scraped from subpages.",
            "FPMT resident bios are mostly center listings; PDF bios included when linked.",
        ],
        "teachers": all_teachers,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(payload["counts"], indent=2))
    print(f"Wrote {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
