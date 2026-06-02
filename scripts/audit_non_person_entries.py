#!/usr/bin/env python3
"""Audit teacher profiles that are not spiritual teachers (people, orgs, films, etc.)."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_FILES = {"index.md", "TAXONOMY.md", "README.md"}

PURE_STUB = re.compile(
    r"^(.+?)\s*[—–-]\s*spiritual teacher documented on Wikipedia\.?\s*$",
    re.I | re.S,
)

SPIRITUAL_NAME = re.compile(
    r"\b(swami|guru|maharaj|maharishi|rinpoche|lama|baba|ma\b|mata|"
    r"anand|amritanand|yogananda|ramana|nisargadatta|osho|sai baba|"
    r"paramahansa|shankaracharya|shankara|aurobindo|krishnamurti|"
    r"chidananda|chinmayananda|vivekananda|ramakrishna|rumi|"
    r"thich nhat hanh|dalai lama|poonja|gangaji|mooji|sadhguru|"
    r"roshi|zen master|transmission|tertön|terton)\b",
    re.I,
)

NAME_RULES: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(
            r"\b(university|college|institute|hospital|foundation|medical college|"
            r"open university|engineering college|khalsa college|"
            r"school of biotechnology|school of law|school of professional|"
            r"business school|tricentenary university|"
            r"indraprastha university|children's foundation|college ground|"
            r"centre for disease|government college|career academy|"
            r"sevak jatha|sikh academy)\b",
            re.I,
        ),
        "organization",
    ),
    (
        re.compile(
            r"\b(temple|gurdwara|monastery|bhawan|ashram|stadium|refinery|"
            r"polytechnic|power plant|thermal power| marg|airport|"
            r"district|magazine|journal|quarterly)\b|"
            r"^mountain path$|"
            r"\bnankana sahib district\b|"
            r"\b(granth sahib|japji sahib|^sikh gurus$)\b|"
            r"\((politician|musician|actor|film|band|album|singer|organization|actress|"
            r"militant|ethologist)\)|"
            r"\b Gita$|^ashtavakra gita$|^geshe$|^karmapa$|^drikungpa$|^ghostnet$|"
            r"^black crown$|^freedom in exile$|^arunachala$|^hasan abdal$|^datun sahib$|"
            r"^mandi gobindgarh$|bibliography of|divine light mission|"
            r"fossil fuel|treaty initiative|escape from china|center for peace|"
            r"character petition|khön clan|how to see yourself|millennium|"
            r"beyond religion|ancient wisdom|"
            r"^inner world$|"
            r"^gobind (pura|sagar)$|"
            r": rise of |^lord of the|^beyond our|^nanak shah fakir|"
            r"^gagan mein thaal|sahibzaade|guru gobind singh (stadium|refinery|polytechnic|marg|super)",
            re.I,
        ),
        "institution-or-media",
    ),
    (re.compile(r"^i am that i am$", re.I), "concept"),
    (
        re.compile(
            r"^(self[- ]enquiry|yoga vasishtha|tripura rahasya|shivarahasya purana|"
            r"dakshinamurti stotra|advaita bodha deepika|janamsakhis|"
            r"ajātivāda|ajativada)$",
            re.I,
        ),
        "text-or-practice",
    ),
    (re.compile(r"^(terma|tertön|terton|rinpoche)$", re.I), "concept-disambiguation"),
    (re.compile(r"\(\d{4} film\)", re.I), "film"),
]

POLITICIAN_BIO = re.compile(
    r"\b(is an? (indian |american |british |canadian |mongolian |thai )?politician|"
    r"indian politician|mongolian politician|member of (the )?punjab legislative|"
    r"member of parliament|\bmp\b|\bmla\b|legislative assembly|"
    r"state committee member of the communist|"
    r"communist party of india|bharatiya janata party|bharatiya janta party|"
    r"representing .{0,40} assembly constituency|"
    r"cabinet minister|minister of state|prime minister of|"
    r"first lady|lieutenant governor|field marshal|"
    r"law-giver, politician|regent\) from|"
    r"vice chairman of the chinese|people's republic of china|"
    r"vice-chairman of the .{0,60} board|"
    r"appointed by the .{0,30} government|"
    r"country's first prime minister)\b",
    re.I,
)

FILM_PRIMARY = re.compile(
    r"^(?:.+?\s+)?(?:is a|was a)\s+\d{4}\b.{0,40}\b(?:film|movie)\b|"
    r"^\w.+?\s+is a \d{4} indian .{0,30}film",
    re.I,
)

FILM_BIO = re.compile(
    r"\b(animated film|feature film|documentary film|historical drama film|"
    r"film was released|directed and produced by|punjabi-language animated|"
    r"sequel to the \d{4} film|studio album|debut studio album|"
    r"released an album|playback singer)\b",
    re.I,
)

ACADEMIC_ADMIN_BIO = re.compile(
    r"\b(is an engineer and professor|vice[- ]chancellor of|"
    r"founding vice[- ]chancellor of|president of the (south asian )?university|"
    r"is an Indian academic|university administrator|"
    r"agricultural scientist|political scientist and historian|"
    r"academic and academic administrator)\b",
    re.I,
)

TEXT_BIO = re.compile(
    r"\b(classical vedanta text|vedanta text in the form|"
    r"is a \d{4} book by|book by the 14th dalai lama|"
    r"lists bibliographical material|was an organization founded)\b",
    re.I,
)

LINEAGE_TITLE_BIO = re.compile(
    r"\b(tulku lineage of|form a lineage of tulku|"
    r"is the head of the drikung|is the oldest among the major incarnating lineages)\b",
    re.I,
)

BIOGRAPHER_BIO = re.compile(
    r"\bis an English writer\. He has written on the life\b",
    re.I,
)

# Filename/slug patterns from manual index review (books, events, places, orgs)
BAD_SLUG = re.compile(
    r"(petition|treaty|initiative|bibliography|beyond-religion|freedom-in-exile|"
    r"black-crown|clan-of|escape-from|center-for|ancient-wisdom|fossil-fuel|"
    r"how-to-see|ghostnet|millennium|divine-light-mission|ashtavakra-gita|"
    r"arunachala|mandi-gobind|hasan-abdal|datun-sahib|mountain-path|nanded-airport|"
    r"nankana-sahib|inner-world|elan-vital|ethics-for|non-proliferation|"
    r"character-petition|bibliography-of|gobind-pura|gobind-sagar|"
    r"^karmapa$|^geshe$|drikungpa|nenang-pawo|navi-rawat|amrita-rawat|"
    r"kuldip-kular|david-godman|arthur-osborne|ajaib-singh-brar|"
    r"baldev-singh-dhillon|bhura-singh-ghuman|harish-puri|harmeet-singh|"
    r"j-s-grewal|r-k-mittal|tania$|john-crook|joshua-newton|d-p-singh)",
    re.I,
)

ORG_BIO = re.compile(
    r"\b(is a (private |all women\'s )?(university|college|institute|hospital|foundation)|"
    r"was founded as|school was established|is a school located|"
    r"is a (hindu |buddhist |sikh )?temple|gurdwara |business school|"
    r"career academy|government college|animated |"
    r"central holy (religious )?scripture|holy religious scripture|"
    r"is one of the main sports venues|is used mostly for cricket|"
    r"is a road |expressway |highway |"
    r"offers (bba|btech|phd)|affiliated to guru gobind|"
    r"located at awadh bhawan|spread over \d+ acre|main campus of the|"
    r"is a city|is a town|district headquarters|"
    r"is a district within|eponymous district|seat of the district|"
    r"had a population of \d|serving the city of|"
    r"\(IATA:|ICAO:|domestic airport|international airport|"
    r"quarterly magazine|English-language .{0,40}magazine|"
    r"the magazine was created|published since \d{4}|"
    r"spiritual masters or sources of learning of sikhism, who established|"
    r"residential area|reservoir situated|"
    r"fundamental philosophical doctrine|"
    r"organizations that support the work of)\b",
    re.I,
)

# Places misfiled as teachers (e.g. Nankana Sahib city — not Guru Nanak)
PLACE_NAME = re.compile(
    r"^(nankana sahib|nanded airport|mountain path)$",
    re.I,
)

ENTERTAINER_BIO = re.compile(
    r"\b(is an? (english |american |indian |british )?(actress|actor|singer|musician)|"
    r"indian playback singer|british musician|rock band|recording artist)\b",
    re.I,
)

SELF_ENQUIRY = re.compile(r"self[- ]enquiry", re.I)


def parse_profile(md: Path) -> tuple[str, str, str]:
    text = md.read_text(encoding="utf-8", errors="replace")
    name_m = re.search(r"^name:\s*(.+?)\s*$", text, re.MULTILINE)
    name = name_m.group(1).strip().strip('"') if name_m else ""
    body = text.split("---", 2)[-1] if text.count("---") >= 2 else ""
    paras = [p.strip() for p in body.split("\n\n") if p.strip() and not p.startswith("#")]
    bio = paras[0][:1200] if paras else ""
    return name, bio, text


def classify(name: str, bio: str, text: str, slug: str = "") -> list[str]:
    reasons: list[str] = []
    lead = bio[:600]
    is_stub = bool(PURE_STUB.match(bio.strip()))

    for pattern, label in NAME_RULES:
        if pattern.search(name):
            reasons.append(label)

    if SELF_ENQUIRY.search(name) and "ramana" in name.lower():
        reasons.append("text-or-practice")

    if POLITICIAN_BIO.search(lead) or POLITICIAN_BIO.search(bio):
        reasons.append("politician")

    if FILM_PRIMARY.match(bio) or (FILM_BIO.search(lead) and FILM_BIO.search(bio[:200])):
        reasons.append("film")
    elif FILM_BIO.search(lead) and (
        "sahibzaade" in name.lower() or "nanak shah fakir" in name.lower()
    ):
        reasons.append("film")

    if PLACE_NAME.search(name.strip()):
        reasons.append("institution-or-media")

    if ORG_BIO.search(lead) or ORG_BIO.search(bio[:400]):
        reasons.append("org-bio")

    if ENTERTAINER_BIO.search(lead) or re.search(
        r"\(musician\)|\(actor\)|\(singer\)", name, re.I
    ):
        reasons.append("entertainer")

    if ACADEMIC_ADMIN_BIO.search(lead) or ACADEMIC_ADMIN_BIO.search(bio[:400]):
        reasons.append("academic-admin")

    if TEXT_BIO.search(lead) or re.search(
        r"^(ashtavakra gita|bhagavad gita|yoga vasishtha)\b", name, re.I
    ):
        reasons.append("text-or-practice")

    if LINEAGE_TITLE_BIO.search(lead):
        reasons.append("lineage-title")

    if BIOGRAPHER_BIO.search(lead):
        reasons.append("biographer")

    if slug and BAD_SLUG.search(slug):
        reasons.append("institution-or-media")

    if re.search(r"\(actress\)", name, re.I):
        reasons.append("entertainer")

    if FILM_BIO.search(lead) and re.search(r"^inner world$", name, re.I):
        reasons.append("film")

    if is_stub and slug and BAD_SLUG.search(slug) and not SPIRITUAL_NAME.search(name):
        reasons.append("mislabeled-stub")

    if is_stub and not SPIRITUAL_NAME.search(name):
        if "organization" in reasons or "institution-or-media" in reasons:
            reasons.append("mislabeled-stub")
        elif "text-or-practice" in reasons or "concept" in reasons:
            reasons.append("mislabeled-stub")
        elif re.search(
            r"^(emma watson|george harrison|sting|taapsee|guneet monga|steven seagal|"
            r"gaurav gogoi|ashok mittal|irfaan ali|gurtej sandhu|satinder satti|"
            r"kidar sharma|prab gill|sonia mann|surjit patar|sting)",
            name,
            re.I,
        ):
            reasons.append("mislabeled-stub")

    if is_stub and POLITICIAN_BIO.search(bio):
        reasons.append("politician")

    if ORG_BIO.search(bio) and is_stub:
        reasons.append("org-bio")

    return sorted(set(reasons))


def should_remove(name: str, bio: str, reasons: list[str]) -> bool:
    if not reasons:
        return False
    hard = {
        "organization",
        "institution-or-media",
        "concept",
        "text-or-practice",
        "concept-disambiguation",
        "politician",
        "film",
        "entertainer",
        "academic-admin",
        "lineage-title",
        "biographer",
        "mislabeled-stub",
    }
    if hard & set(reasons):
        # Pure Wikipedia placeholder stubs need a second signal (bad slug/name/bio).
        if reasons == ["mislabeled-stub"]:
            return False
        return True
    if "org-bio" in reasons and (
        "organization" in reasons
        or "institution-or-media" in reasons
        or PLACE_NAME.search(name.strip())
        or PURE_STUB.match(bio.strip())
    ):
        return True
    if "org-bio" in reasons and re.search(
        r"\b(airport|magazine|district|city in the)\b", bio, re.I
    ):
        return True
    return False


def collect_non_person_entries() -> list[dict]:
    entries = []
    for md in sorted(ROOT.rglob("*.md")):
        if md.name in SKIP_FILES or "scripts" in md.parts:
            continue
        head = md.read_text(encoding="utf-8", errors="replace")[:400]
        if not re.search(r"^id:\s", head, re.MULTILINE):
            continue
        name, bio, text = parse_profile(md)
        reasons = classify(name, bio, text, md.stem)
        if not should_remove(name, bio, reasons):
            continue
        entries.append(
            {
                "path": str(md.relative_to(ROOT)),
                "name": name,
                "reasons": reasons,
                "wikipedia_import": "wikipedia-import" in text,
            }
        )
    return entries


def main() -> None:
    entries = collect_non_person_entries()
    report = ROOT / "scripts" / "non-person-audit-report.json"
    report.write_text(json.dumps(entries, indent=2), encoding="utf-8")
    print(f"Flagged {len(entries)} entries -> {report.relative_to(ROOT)}")
    by_reason: dict[str, int] = {}
    for e in entries:
        for r in e["reasons"]:
            by_reason[r] = by_reason.get(r, 0) + 1
    for reason, count in sorted(by_reason.items(), key=lambda x: -x[1]):
        print(f"  {reason}: {count}")


if __name__ == "__main__":
    main()
