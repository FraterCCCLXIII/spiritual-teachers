#!/usr/bin/env python3
"""Scrape spiritual teacher profiles from spiritualteachers.org (teachers only)."""

import re
import time
import json
import urllib.request
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://www.spiritualteachers.org"
TODAY = "2026-06-01"
USER_AGENT = "SpiritualTeachersBot/1.0 (research/educational)"

# Curated teacher slugs from spiritualteachers.org ratings + category pages.
# Format: slug -> (display_name, id_override or None, folder_override or None)
TEACHERS = {
    "alfred-pulyan": ("Alfred Pulyan", "alfred-pulyan", None),
    "arian-mateo-self-help-enlightenment-or-both": ("Arian Mateo", "arian-mateo", None),
    "art-ticknor": ("Art Ticknor", "art-ticknor", None),
    "bernadette-roberts": ("Bernadette Roberts", "bernadette-roberts", "christian-mysticism"),
    "bob-cergol": ("Bob Cergol", "bob-cergol", None),
    "bob-fergeson": ("Bob Fergeson", "bob-fergeson", None),
    "david-deida-sex-god": ("David Deida", "david-deida", None),
    "david-hawkins": ("David Hawkins", "david-hawkins", None),
    "douglas-harding": ("Douglas Harding", "douglas-harding", None),
    "eddie-traversa": ("Eddie Traversa", "eddie-traversa", None),
    "franklin-merrell-wolff": ("Franklin Merrell-Wolff", "franklin-merrell-wolff", None),
    "gary-weber": ("Gary Weber", "gary-weber", None),
    "hubert-benoit": ("Hubert Benoit", "hubert-benoit", None),
    "jed-mckenna": ("Jed McKenna", "jed-mckenna", None),
    "john-davis-ii": ("John Davis II", "john-davis-ii", None),
    "john-wren-lewis": ("John Wren-Lewis", "john-wren-lewis", None),
    "joseph-sadony": ("Joseph Sadony", "joseph-sadony", None),
    "lama-ole-nydahl": ("Lama Ole Nydahl", "lama-ole-nydahl", "buddhist/tibetan"),
    "linda-clair": ("Linda Clair", "linda-clair", None),
    "melvyn-wartella": ("Melvyn Wartella", "melvyn-wartella", None),
    "metta-zetty": ("Metta Zetty", "metta-zetty", None),
    "mother-meera": ("Mother Meera", "mother-meera", None),
    "nick-roach": ("Nick Roach", "nick-roach", None),
    "p-d-ouspensky": ("P.D. Ouspensky", "pd-ouspensky", None),
    "paul-brunton": ("Paul Brunton", "paul-brunton", None),
    "paul-hedderman": ("Paul Hedderman", "paul-hedderman", None),
    "paul-rezendes-non-experience-of-awakening": ("Paul Rezendes", "paul-rezendes", None),
    "peace-pilgrim": ("Peace Pilgrim", "peace-pilgrim", None),
    "richard-moss": ("Richard Moss", "richard-moss", None),
    "richard-rose-spiritual-teacher": ("Richard Rose", "richard-rose", None),
    "shantung-zuber-iii": ("Shantung Zuber III", "shantung-zuber-iii", None),
    "supreme-master-ching-hai": ("Supreme Master Ching Hai", "supreme-master-ching-hai", "other-traditions"),
    "suzanne-segal": ("Suzanne Segal", "suzanne-segal", None),
    "swami-premodaya": ("Swami Premodaya", "swami-premodaya", None),
    "the-finders": ("The Finders", "the-finders", None),
    "u-g-krishnamurti": ("U.G. Krishnamurti", "ug-krishnamurti", None),
    "vernon-howard": ("Vernon Howard", "vernon-howard", None),
    "wolfgang-bernard": ("Wolfgang Bernard", "wolfgang-bernard", None),
    # Historical Zen masters (combined article on site; individual profiles)
    "bassui-huang-po-foyan": None,  # handled separately
}

# Additional historical figures from combined article
EXTRA_TEACHERS = {
    "bassui": ("Bassui Tokushō", "bassui", "buddhist/zen"),
    "foyan": ("Foyan Qingyuan", "foyan-qingyuan", "buddhist/zen"),
}


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def extract_body_and_rating(html: str) -> tuple[str, str]:
    content_m = re.search(
        r'class="entry-content"[^>]*>(.*)',
        html,
        re.DOTALL | re.IGNORECASE,
    )
    raw = content_m.group(1) if content_m else ""
    # Trim at entry footer / comments
    raw = re.split(r'<footer class="entry-footer|<div id="comments"', raw, maxsplit=1)[0]
    raw = re.sub(r"<script[^>]*>.*?</script>", "", raw, flags=re.DOTALL | re.IGNORECASE)
    raw = re.sub(r"<style[^>]*>.*?</style>", "", raw, flags=re.DOTALL | re.IGNORECASE)
    raw = re.sub(r'<div class="wp-block-yet-another-stars-rating.*?</div>\s*</div>', "", raw, flags=re.DOTALL | re.IGNORECASE)
    raw = re.sub(r"Click to rate this teacher!.*?\]", "", raw, flags=re.DOTALL)
    raw = re.sub(r"<br\s*/?>", "\n", raw, flags=re.IGNORECASE)
    raw = re.sub(r"</p>\s*<p[^>]*>", "\n\n", raw, flags=re.IGNORECASE)
    raw = re.sub(r"<[^>]+>", "", raw)
    raw = raw.replace("&#8217;", "'").replace("&#8220;", '"').replace("&#8221;", '"').replace("&amp;", "&")
    raw = re.sub(r"\[Total:.*?\]", "", raw)
    raw = re.sub(r"Continue reading.*", "", raw)
    raw = re.sub(r"\s+\n", "\n", raw)
    raw = re.sub(r"\n{3,}", "\n\n", raw)
    body = raw.strip()

    rating_m = re.search(r"category-(\d)-star", html)
    rating = rating_m.group(1) if rating_m else ""
    return body, rating


def existing_teachers() -> tuple[set[str], set[str]]:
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


def is_duplicate(name: str, id_: str, existing_ids: set, existing_names: set) -> bool:
    if id_ in existing_ids:
        return True
    if name.lower() in existing_names:
        return True
    # Known existing profile ids (same person, different source)
    known = {
        "adyashanti", "eckhart-tolle", "isaac-shapiro", "karl-renz",
        "j-krishnamurti", "ken-wilber", "michael-singer", "michael-a-singer",
        "john-de-ruiter", "andrew-cohen", "bentinho-massaro", "pamela-wilson",
        "rupert-spira", "sailor-bob-adamson", "ramana-maharshi",
        "nisargadatta-maharaj", "gangaji", "mooji", "tony-parsons",
        "loch-kelly", "jeff-foster", "huangbo-xiyun",
    }
    return id_ in known


def guess_folder(name: str, body: str, override: str | None) -> tuple[str, str, str]:
    if override:
        if override == "christian-mysticism":
            return override, "Christian Mysticism", "Contemporary Christian mysticism"
        if override == "buddhist/tibetan":
            return override, "Buddhism", "Tibetan / Vajrayana"
        if override == "buddhist/zen":
            return override, "Buddhism", "Zen"
        if override == "other-traditions":
            return override, "Other Traditions", "Independent"
        return override, "Contemporary Nondual", "Independent / Western"

    text = (name + " " + body[:2500]).lower()
    if any(w in text for w in ["zen", "zazen", "koan", "roshi", "dharma transmission", "soto", "rinzai"]):
        return "buddhist/zen", "Buddhism", "Zen"
    if any(w in text for w in ["tibetan", "karmapa", "vajrayana", "diamond way"]):
        return "buddhist/tibetan", "Buddhism", "Tibetan / Vajrayana"
    if any(w in text for w in ["christian", "mystic", "contemplative prayer"]):
        return "christian-mysticism", "Christian Mysticism", "Contemporary"
    if any(w in text for w in ["advaita", "satsang", "self-inquiry", "nondual", "maharaj", "ramana"]):
        return "contemporary-nondual", "Contemporary Nondual", "Neo-Advaita / Nonduality"
    if any(w in text for w in ["theosophy", "ouspensky", "gnostic"]):
        return "other-traditions", "Other Traditions", "Esoteric / Perennial"
    return "contemporary-nondual", "Contemporary Nondual", "Independent / Western"


def yaml_quote(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def make_page(name, id_, body, url, rating, folder, tradition, sub_tradition) -> str:
    paras = [p.strip() for p in body.split("\n\n") if p.strip() and len(p.strip()) > 40]
    bio = paras[0] if paras else f"{name} is profiled on SpiritualTeachers.org."
    if len(bio) > 1200:
        bio = bio[:1197].rsplit(" ", 1)[0] + "..."

    excerpt = bio[:140].rsplit(" ", 1)[0] + "..." if len(bio) > 140 else bio
    rating_note = f"{rating}-star rating on SpiritualTeachers.org" if rating else "Profiled on SpiritualTeachers.org"

    lines = [
        "---",
        f"id: {id_}",
        f"name: {name}",
        "known_also_as: []",
        'photo_url: ""',
        "born: null",
        "died: null",
        "status: living",
        f"primary_tradition: {tradition}",
        f"sub_tradition: {sub_tradition}",
        "core_teachings:",
        f"  - {yaml_quote(rating_note)}",
        f"  - {yaml_quote(excerpt)}",
        'approach: "Talks, writing, satsang, online"',
        "teaching_style: [writing, online, talks, satsang]",
        "key_concepts: []",
        "languages_spoken: [English]",
        "languages_taught_in: [English]",
        f"website: {yaml_quote(url)}",
        "online_teachings: true",
        "tags:",
        "  - spiritualteachers-org",
        "  - contemporary-nondual",
        "era: contemporary",
        "nondual_emphasis: moderate",
        f"docusaurus_category: {folder if '/' not in folder else folder}",
        "profile_completeness: partial",
        f"last_updated: {yaml_quote(TODAY)}",
        "sources:",
        f"  - {yaml_quote(url)}",
        f"  - {yaml_quote('https://www.spiritualteachers.org/ratings-of-spiritual-teachers/')}",
        "---",
        "",
        f"# {name}",
        "",
        bio,
        "",
        f"Profile and review on [SpiritualTeachers.org]({url})"
        + (f" ({rating}-star rating)." if rating else "."),
    ]
    return "\n".join(lines) + "\n"


def create_teacher(slug, name, id_, folder_override, existing_ids, existing_names, body_override=None, rating_override=""):
    if is_duplicate(name, id_, existing_ids, existing_names):
        return None

    url = f"{BASE}/{slug}/"
    try:
        html = fetch(url)
        time.sleep(0.5)
    except Exception as e:
        print(f"  ERROR fetching {slug}: {e}")
        return None

    body, rating = extract_body_and_rating(html)
    if body_override:
        body = body_override
    if rating_override:
        rating = rating_override

    folder, tradition, sub = guess_folder(name, body, folder_override)
    path = ROOT / folder / f"{id_}.md"
    if path.exists():
        return None

    content = make_page(name, id_, body, url, rating, folder, tradition, sub)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    existing_ids.add(id_)
    existing_names.add(name.lower())
    return f"{folder}/{id_}.md"


def main():
    existing_ids, existing_names = existing_teachers()
    created = []
    skipped = []

    for slug, meta in TEACHERS.items():
        if meta is None:
            continue
        name, id_, folder = meta
        if is_duplicate(name, id_, existing_ids, existing_names):
            skipped.append(name)
            continue
        result = create_teacher(slug, name, id_, folder, existing_ids, existing_names)
        if result:
            created.append(result)
            print(f"  + {name} -> {result}")
        else:
            skipped.append(name)

    # Bassui & Foyan from combined article
    try:
        html = fetch(f"{BASE}/bassui-huang-po-foyan/")
        body, rating = extract_body_and_rating(html)
        time.sleep(0.5)
        for key, (name, id_, folder) in EXTRA_TEACHERS.items():
            if is_duplicate(name, id_, existing_ids, existing_names):
                skipped.append(name)
                continue
            path = ROOT / folder / f"{id_}.md"
            if path.exists():
                skipped.append(name)
                continue
            trad, sub = "Buddhism", "Zen / Chan"
            content = make_page(
                name, id_, body, f"{BASE}/bassui-huang-po-foyan/",
                rating or "5", folder, trad, sub
            )
            path.write_text(content, encoding="utf-8")
            existing_ids.add(id_)
            created.append(f"{folder}/{id_}.md")
            print(f"  + {name} -> {folder}/{id_}.md")
    except Exception as e:
        print(f"  ERROR bassui/foyan: {e}")

    report = {"created": created, "skipped": skipped, "created_count": len(created)}
    (ROOT / "scripts" / "spiritualteachers-org-scrape-report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    print(f"\nCreated {len(created)} teacher pages, skipped {len(skipped)} existing duplicates")


if __name__ == "__main__":
    main()
