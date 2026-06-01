#!/usr/bin/env python3
"""Refresh bios for pages sourced from spiritualteachers.org."""

import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

import importlib.util
spec = importlib.util.spec_from_file_location("scraper", ROOT / "scripts" / "scrape_spiritualteachers_org.py")
scraper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scraper)


def main():
    updated = 0
    for md in ROOT.rglob("*.md"):
        if md.name in ("index.md", "TAXONOMY.md", "README.md"):
            continue
        text = md.read_text(encoding="utf-8")
        if "spiritualteachers-org" not in text and "spiritualteachers.org" not in text:
            continue
        src = re.search(r'https://www\.spiritualteachers\.org/[^"\s]+', text)
        if not src:
            continue
        url = src.group(0)
        name_m = re.search(r"^name:\s*(.+?)\s*$", text, re.MULTILINE)
        id_m = re.search(r"^id:\s*(.+?)\s*$", text, re.MULTILINE)
        if not name_m:
            continue
        name = name_m.group(1).strip()
        try:
            html = scraper.fetch(url)
            body, rating = scraper.extract_body_and_rating(html)
            time.sleep(0.4)
        except Exception as e:
            print(f"skip {md.name}: {e}")
            continue
        if len(body) < 80:
            continue
        paras = [p.strip() for p in body.split("\n\n") if p.strip() and len(p.strip()) > 40]
        bio = paras[0] if paras else body[:1200]
        if len(bio) > 1200:
            bio = bio[:1197].rsplit(" ", 1)[0] + "..."

        # Replace markdown body
        m = re.match(r"(---\n.*?\n---\n\n)(# .*\n\n)(.*?)(\n\nProfile and review on.*)?$", text, re.DOTALL)
        if not m:
            continue
        footer = f"\n\nProfile and review on [SpiritualTeachers.org]({url})"
        if rating:
            footer += f" ({rating}-star rating)."
        else:
            footer += "."
        new_text = m.group(1) + f"# {name}\n\n" + bio + footer + "\n"
        md.write_text(new_text, encoding="utf-8")
        updated += 1
        print(f"updated {md.relative_to(ROOT)}")

    print(f"\nUpdated {updated} pages")


if __name__ == "__main__":
    main()
