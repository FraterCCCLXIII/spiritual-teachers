#!/usr/bin/env python3
"""Print index entries whose core-teaching blurbs look like non-teacher Wikipedia articles."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SIGNAL = re.compile(
    r"(academic|agricultural scientist|political scientist|vice[- ]chancellor|"
    r"classical vedanta text|quarterly magazine|domestic airport|residential area|"
    r"reservoir situated|book by the|was an organization|bibliography of|"
    r"lists bibliographical|khalistan liberation|playback singer|"
    r"cyber espionage|petition|treaty initiative|escape from china|"
    r"tulku lineage of the gyalwa|form a lineage of tulku|"
    r"head of the drikung|is an english writer\. he has written)",
    re.I,
)

ENTRY = re.compile(
    r"^### \[(.+?)\]\(\./(.+?)\.md\)\n\*\*Core teachings:\*\* (.+)$",
    re.M,
)


def main() -> None:
    hits = []
    for index in sorted(ROOT.rglob("index.md")):
        if "scripts" in index.parts:
            continue
        text = index.read_text(encoding="utf-8", errors="replace")
        for name, slug, blurb in ENTRY.findall(text):
            if SIGNAL.search(blurb):
                hits.append((str(index.relative_to(ROOT)), name, slug, blurb[:100]))

    print(f"Index lines that may need review: {len(hits)}\n")
    for path, name, slug, blurb in hits:
        print(f"{path}")
        print(f"  {name} ({slug})")
        print(f"  {blurb}...")
        print()


if __name__ == "__main__":
    main()
