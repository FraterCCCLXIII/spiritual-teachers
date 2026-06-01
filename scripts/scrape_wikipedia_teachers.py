#!/usr/bin/env python3
"""Scrape spiritual teacher names from Wikipedia category pages (recursive)."""

from __future__ import annotations

import argparse
import json
import re
import time
import urllib.parse
import urllib.request
from html import unescape
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
USER_AGENT = "SpiritualTeachersBot/1.0 (research/educational; contact: local project)"

SEED_TITLES = [
    "Category:Nonduality teachers",
    "Category:Neo-Advaita teachers",
    "Category:Gurus",
    "A. H. Almaas",
    "Category:Spiritual teachers by nationality",
]

# Pages that appear in guru/teacher categories but are not individual teachers.
SKIP_TITLES = {
    "Guru",
    "Godman (India)",
    "Jangam",
    "Spiritual teacher",
    "Nonduality",
    "Neo-Advaita",
}

SKIP_TITLE_SUBSTRINGS = (
    "memorial to ",
    "memorials to ",
)

SKIP_PREFIXES = (
    "List of ",
    "Category:",
    "Template:",
    "File:",
    "Portal:",
    "Wikipedia:",
)


def fetch_html(url: str, retries: int = 5) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml",
        },
    )
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 503) and attempt < retries - 1:
                wait = min(2 ** attempt * 3, 45)
                print(f"  HTTP {exc.code}, waiting {wait}s...", flush=True)
                time.sleep(wait)
                continue
            raise
    raise RuntimeError("fetch_html exhausted retries")


def wiki_url(title: str) -> str:
    return f"https://en.wikipedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'), safe='')}"


def parse_category_html(html: str) -> tuple[list[str], list[str]]:
    soup = BeautifulSoup(html, "lxml")
    subcats: list[str] = []
    pages: list[str] = []

    subcat_div = soup.find("div", id="mw-subcategories")
    if subcat_div:
        for a in subcat_div.select('a[href^="/wiki/Category:"]'):
            title = unescape(a.get("title") or a.text.strip())
            if title.startswith("Category:"):
                subcats.append(title)

    pages_div = soup.find("div", id="mw-pages")
    if pages_div:
        for a in pages_div.select('a[href^="/wiki/"]'):
            href = a.get("href", "")
            if href.startswith("/wiki/Category:"):
                continue
            if ":" in href.split("/wiki/", 1)[-1]:
                continue  # skip File:, Template:, etc.
            title = unescape(a.text.strip())
            if title:
                pages.append(title)

    return subcats, pages


def category_members(category_title: str) -> tuple[list[str], list[str]]:
    """Return (subcategories, pages) for a category via HTML parsing."""
    subcats: list[str] = []
    pages: list[str] = []
    url = wiki_url(category_title)

    while url:
        html = fetch_html(url)
        batch_subcats, batch_pages = parse_category_html(html)
        subcats.extend(batch_subcats)
        pages.extend(batch_pages)

        soup = BeautifulSoup(html, "lxml")
        next_link = soup.select_one(".mw-category-group + p a, a[title='Next page']")
        # Wikipedia pagination: look for "next page" in category
        next_a = None
        for a in soup.select("a"):
            if a.text.strip().lower() == "next page":
                next_a = a
                break
        if next_a and next_a.get("href"):
            url = "https://en.wikipedia.org" + next_a["href"]
            time.sleep(1.0)
        else:
            url = None

    return subcats, pages


def is_teacher_page(title: str) -> bool:
    if title in SKIP_TITLES:
        return False
    if any(title.startswith(p) for p in SKIP_PREFIXES):
        return False
    lower = title.lower()
    if any(s in lower for s in SKIP_TITLE_SUBSTRINGS):
        return False
    if title.endswith(" (disambiguation)"):
        return False
    return True


SKIP_CATEGORY_SUBSTRINGS = (
    "cultural depictions",
    "family members",
    "granth sahib",
    "hidden categories",
    "wikipedia ",
    "articles needing",
    "all articles",
    "commons category",
    "disambiguation",
    "stubs",
    "births",
    "deaths",
    "theologian",
    "memorial",
    "memorials",
    "scholar",
    "scholars",
    "by century",
    "century",
    "puerto rican",
    "african-american theolog",
)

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
)


def should_follow_subcategory(title: str) -> bool:
    if not title.startswith("Category:"):
        return False
    lower = title.lower()
    if any(s in lower for s in SKIP_CATEGORY_SUBSTRINGS):
        return False
    return any(s in lower for s in FOLLOW_CATEGORY_SUBSTRINGS)


def crawl_categories(seed_titles: list[str]) -> tuple[dict[str, set[str]], set[str], dict[str, str]]:
    """
    Recursively crawl category tree.
    Returns (pages_by_category, all_pages, page_urls).
    """
    visited_categories: set[str] = set()
    queue: list[tuple[str, str]] = []  # (category, source_seed)
    pages_by_category: dict[str, set[str]] = {}
    all_pages: set[str] = set()
    page_sources: dict[str, set[str]] = {}

    for seed in seed_titles:
        if seed.startswith("Category:"):
            queue.append((seed, seed))
        elif is_teacher_page(seed):
            all_pages.add(seed)
            page_sources.setdefault(seed, set()).add(f"seed:{seed}")

    while queue:
        category, origin = queue.pop(0)
        if category in visited_categories:
            continue
        visited_categories.add(category)

        try:
            subcats, pages = category_members(category)
        except Exception as exc:
            print(f"  ERROR {category}: {exc}")
            continue

        pages_by_category.setdefault(category, set()).update(pages)

        for page in pages:
            if not is_teacher_page(page):
                continue
            all_pages.add(page)
            page_sources.setdefault(page, set()).add(category)

        for subcat in subcats:
            if subcat not in visited_categories and should_follow_subcategory(subcat):
                queue.append((subcat, origin))

        print(f"  {category}: {len(pages)} pages, {len(subcats)} subcats", flush=True)
        time.sleep(1.0)

    page_urls = {title: wiki_url(title) for title in all_pages}
    return pages_by_category, all_pages, page_urls, page_sources, visited_categories


def fetch_page_extract(title: str) -> dict:
    """Fetch intro extract from article HTML."""
    try:
        html = fetch_html(wiki_url(title), retries=3)
    except Exception:
        return {"extract": "", "categories": [], "wikidata_id": ""}

    soup = BeautifulSoup(html, "lxml")
    content = soup.find("div", id="mw-content-text")
    extract = ""
    if content:
        p = content.find("p")
        if p:
            extract = p.get_text(" ", strip=True)[:500]

    categories = []
    for a in soup.select('a[href^="/wiki/Category:"]'):
        cat = unescape(a.text.strip())
        if cat and not cat.startswith("Category:Hidden"):
            categories.append(cat.replace("Category:", ""))

    wikidata_id = ""
    wikidata_link = soup.select_one('a[href*="wikidata.org/wiki/Q"]')
    if wikidata_link and wikidata_link.get("href"):
        m = re.search(r"/wiki/(Q\d+)", wikidata_link["href"])
        if m:
            wikidata_id = m.group(1)

    return {"extract": extract, "categories": categories[:20], "wikidata_id": wikidata_id}


def fetch_page_extracts(titles: list[str]) -> dict[str, dict]:
    """Fetch intro extracts one page at a time (HTML, polite pacing)."""
    results: dict[str, dict] = {}
    total = len(titles)

    for i, title in enumerate(titles, start=1):
        results[title] = fetch_page_extract(title)
        if i % 25 == 0 or i == total:
            print(f"  Extract {i}/{total}", flush=True)
        time.sleep(1.0)

    return results


def existing_project_teachers() -> tuple[set[str], set[str]]:
    ids, names = set(), set()
    for md in ROOT.rglob("*.md"):
        if md.name in ("index.md", "TAXONOMY.md", "README.md"):
            continue
        text = md.read_text(encoding="utf-8", errors="replace")
        id_m = re.search(r"^id:\s*(.+?)\s*$", text, re.MULTILINE)
        name_m = re.search(r"^name:\s*(.+?)\s*$", text, re.MULTILINE)
        if id_m:
            ids.add(id_m.group(1).strip())
        if name_m:
            names.add(name_m.group(1).strip().lower())
    return ids, names


def slugify(name: str) -> str:
    s = name.lower()
    s = re.sub(r"[''.]", "", s)
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def build_report(
    *,
    all_pages: set[str],
    page_urls: dict[str, str],
    page_sources: dict[str, set[str]],
    visited_categories: set[str],
    pages_by_category: dict[str, set[str]],
    page_details: dict[str, dict],
) -> dict:
    existing_ids, existing_names = existing_project_teachers()

    teachers = []
    for title in sorted(all_pages):
        slug = slugify(title)
        details = page_details.get(title, {})
        in_project = slug in existing_ids or title.lower() in existing_names
        teachers.append(
            {
                "name": title,
                "slug": slug,
                "wikipedia_url": page_urls[title],
                "found_via": sorted(page_sources.get(title, [])),
                "extract": details.get("extract", ""),
                "wikipedia_categories": details.get("categories", []),
                "wikidata_id": details.get("wikidata_id", ""),
                "in_project": in_project,
            }
        )

    return {
        "scraped_at": "2026-06-01",
        "seed_urls": [
            f"https://en.wikipedia.org/wiki/{urllib.parse.quote(s.replace(' ', '_'), safe='')}"
            for s in SEED_TITLES
        ],
        "categories_visited": sorted(visited_categories),
        "category_page_counts": {k: len(v) for k, v in sorted(pages_by_category.items())},
        "total_teachers": len(teachers),
        "in_project_count": sum(1 for t in teachers if t["in_project"]),
        "not_in_project_count": sum(1 for t in teachers if not t["in_project"]),
        "teachers": teachers,
    }


def write_outputs(report: dict) -> None:
    out_path = ROOT / "scripts" / "wikipedia-teachers-scrape.json"
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    teachers = report["teachers"]
    md_path = ROOT / "scripts" / "wikipedia-teachers-scrape.md"
    lines = [
        "# Wikipedia Spiritual Teachers Scrape",
        "",
        f"Scraped **{len(teachers)}** teachers from {len(report['categories_visited'])} categories.",
        f"- Already in project: **{report['in_project_count']}**",
        f"- Not yet in project: **{report['not_in_project_count']}**",
        "",
        "## Seed pages",
        "",
    ]
    for url in report["seed_urls"]:
        lines.append(f"- {url}")
    lines.extend(["", "## Teachers", ""])
    for t in teachers:
        status = "✓" if t["in_project"] else "·"
        lines.append(f"- {status} [{t['name']}]({t['wikipedia_url']})")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"\nWrote {out_path}", flush=True)
    print(f"Wrote {md_path}", flush=True)
    print(
        f"Total: {len(teachers)} | In project: {report['in_project_count']} | New: {report['not_in_project_count']}",
        flush=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--no-extracts",
        action="store_true",
        help="Skip fetching Wikipedia intro extracts (faster, avoids rate limits)",
    )
    args = parser.parse_args()

    print("Crawling Wikipedia categories...", flush=True)
    pages_by_category, all_pages, page_urls, page_sources, visited_categories = crawl_categories(
        SEED_TITLES
    )

    print(f"  Categories visited: {len(visited_categories)}", flush=True)
    print(f"  Teacher pages found: {len(all_pages)}", flush=True)

    page_details: dict[str, dict] = {}
    if not args.no_extracts:
        print("Fetching page extracts...", flush=True)
        page_details = fetch_page_extracts(sorted(all_pages))
    else:
        print("Skipping extracts (--no-extracts)", flush=True)

    report = build_report(
        all_pages=all_pages,
        page_urls=page_urls,
        page_sources=page_sources,
        visited_categories=visited_categories,
        pages_by_category=pages_by_category,
        page_details=page_details,
    )
    write_outputs(report)


if __name__ == "__main__":
    main()
