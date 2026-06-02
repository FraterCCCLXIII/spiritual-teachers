#!/usr/bin/env python3
"""Scrape Rabten Choeling transmission lineage from rabten.eu."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import date
from html import unescape
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = Path(__file__).with_name("rabten-transmission-scrape.json")
BASE = "https://www.rabten.eu/"
SOURCE = "https://www.rabten.eu/Transmission_en.htm"
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
TODAY = date.today().isoformat()

TEACHERS = [
    {
        "name": "Je Tsongkhapa",
        "slug": "je-tsongkhapa",
        "page_path": "geden/index_en.htm",
        "role": "Founder of the Gelug tradition",
        "status": "deceased",
        "born": "1357",
        "died": "1419",
    },
    {
        "name": "Kyabje Trijang Rinpoche",
        "slug": "trijang-lobsang-yeshe-tenzin-gyatso",
        "page_path": "TrijangDorjeChang_en.htm",
        "role": "3rd Trijang Rinpoche; Junior Tutor of H.H. Dalai Lama",
        "known_also_as": ["Kyabje Trijang Dorje Chang", "Trijang Lobsang Yeshe Tenzin Gyatso"],
        "status": "deceased",
        "born": "1901",
        "died": "1981",
    },
    {
        "name": "Geshe Rabten Rinpoche",
        "slug": "geshe-rabten",
        "page_path": "GesheRabten_en.htm",
        "role": "Founder of Rabten monasteries in Europe",
        "known_also_as": ["Geshe Rabten", "Kyabje Geshe Rabten Rinpoche"],
        "status": "deceased",
        "died": "1986",
    },
    {
        "name": "Gonsar Tulku Rinpoche",
        "slug": "gonsar-tulku-rinpoche",
        "page_path": "GonsarRinpoche_en.htm",
        "role": "Director of Rabten Choeling; disciple of Geshe Rabten",
        "status": "living",
        "born": "1949",
    },
    {
        "name": "Rabten Tulku Rinpoche",
        "slug": "rabten-tulku-rinpoche",
        "page_path": "RabtenRinpoche_en.htm",
        "role": "Incarnation of Geshe Rabten Rinpoche",
        "known_also_as": ["Kelsang Tsering"],
        "status": "living",
        "born": "1988",
    },
]

IMAGE_BY_PAGE = {
    "TrijangDorjeChang_en.htm": "images/Trijang Dorje Chang.PNG",
    "GesheRabten_en.htm": "images/Geshe Rabten Rinpoche.PNG",
    "GonsarRinpoche_en.htm": "images/Gonsar Rinpoche.PNG",
    "RabtenRinpoche_en.htm": "images/Rabten Rinpoche.PNG",
}


def decode_response(resp: requests.Response) -> str:
    raw = resp.content
    for enc in ("utf-8", "iso-8859-1", "cp1252"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        text = raw.decode("utf-8", errors="replace")
    # Fix common UTF-8-as-Latin1 mojibake from legacy pages
    if "â" in text or "Ã" in text:
        try:
            text = text.encode("latin-1").decode("utf-8")
        except (UnicodeDecodeError, UnicodeEncodeError):
            pass
    return text


def fetch(url: str) -> str:
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=45)
    resp.raise_for_status()
    return decode_response(resp)


def parse_intro() -> dict:
    html = fetch(SOURCE)
    soup = BeautifulSoup(html, "html.parser")
    content = soup.select_one("#contentText")
    paras = [p.get_text(" ", strip=True) for p in content.find_all("p")] if content else []
    img = soup.select_one("#content img")
    photo = urljoin(BASE, img["src"]) if img and img.get("src") else ""
    return {
        "intro": "\n\n".join(paras),
        "intro_paragraphs": paras,
        "photo_url": photo,
    }


def parse_teacher_page(path: str) -> dict:
    url = urljoin(BASE, path)
    try:
        html = fetch(url)
    except requests.HTTPError:
        return {"bio": "", "bio_paragraphs": [], "photo_url": "", "page_url": url, "page_missing": True}
    if "404" in html and "PAGE NOT FOUND" in html:
        return {"bio": "", "bio_paragraphs": [], "photo_url": "", "page_url": url, "page_missing": True}

    soup = BeautifulSoup(html, "html.parser")
    content = soup.select_one("#contentText")
    paras = [p.get_text(" ", strip=True) for p in content.find_all("p")] if content else []
    photo = ""
    if path in IMAGE_BY_PAGE:
        photo = urljoin(BASE, IMAGE_BY_PAGE[path])
    else:
        for img in soup.find_all("img"):
            src = img.get("src", "")
            if src and "geden.png" not in src and "Field of Merit" not in src:
                photo = urljoin(BASE, src)
                break
    return {
        "bio": "\n\n".join(paras),
        "bio_paragraphs": paras,
        "photo_url": photo,
        "page_url": url,
        "page_missing": False,
    }


def main() -> None:
    intro = parse_intro()
    teachers: list[dict] = []
    for meta in TEACHERS:
        page = parse_teacher_page(meta["page_path"])
        bio = page["bio"]
        if meta["slug"] == "je-tsongkhapa" and not bio:
            bio = (
                "Je Tsongkhapa (1357–1419), known as the Jewel Ornament of the Sages of the Land of Snow, "
                "was the founder of the Gelug tradition. He appears in the Rabten Choeling transmission "
                "lineage as the source of the New Kadampa teachings continued through Trijang Rinpoche, "
                "Geshe Rabten, Gonsar Rinpoche, and Rabten Tulku Rinpoche."
            )
            page["bio_paragraphs"] = [bio]
        teachers.append({
            "source": "rabten_transmission",
            "source_url": SOURCE,
            "slug": meta["slug"],
            "name": meta["name"],
            "known_also_as": meta.get("known_also_as", []),
            "role": meta["role"],
            "organization": "Rabten Choeling / Rabten.eu",
            "school": "Gelug",
            "status": meta["status"],
            "born": meta.get("born", ""),
            "died": meta.get("died", ""),
            "photo_url": page.get("photo_url") or "",
            "bio": bio,
            "bio_paragraphs": page.get("bio_paragraphs", []),
            "website": page.get("page_url") or SOURCE,
            "lineage_intro": intro["intro"] if meta == TEACHERS[0] else "",
            "page_missing": page.get("page_missing", False),
        })

    payload = {
        "scraped_at": TODAY,
        "source": SOURCE,
        "lineage_intro": intro,
        "counts": {"teachers": len(teachers)},
        "notes": [
            "Je Tsongkhapa subpage (geden/index_en.htm) returns 404; bio synthesized from lineage page.",
            "Kyabje Trijang page includes incarnation lineage narrative ending with 3rd Trijang Dorje Chang.",
        ],
        "teachers": teachers,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(payload["counts"], indent=2))
    print(f"Wrote {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
