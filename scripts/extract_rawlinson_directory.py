#!/usr/bin/env python3
"""Extract teacher directory entries from decrypted Rawlinson PDF text."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE_DIR = ROOT / "source" / "rawlinson"
TXT = SOURCE_DIR / "book-of-enlightened-masters.txt"
OUT_JSON = ROOT / "scripts" / "rawlinson-directory.json"
OUT_MD = ROOT / "scripts" / "rawlinson-directory.md"

APPENDIX_NOISE = re.compile(
    r"\b(?:see|ser|sre|scx)\b.*\b(?:appendix|appenprx)\b.*",
    re.IGNORECASE,
)
PAREN_NOTE = re.compile(r"\s*[\(\[].*?[\)\]]\s*")
TRAILING_NOTE = re.compile(r"\s*[.—–-]\s*(?:see|ser).*$", re.IGNORECASE)


def find_part_two_start(text: str) -> int:
    chapter = text.find("CHAPTER 3")
    search_from = chapter if chapter != -1 else 10_000
    match = re.search(r"\nPART II\s*\n", text[search_from:])
    if not match:
        match = re.search(r"\nPART II\b", text[search_from:])
    if not match:
        raise ValueError("Could not locate Part II in extracted text")
    return search_from + match.start()


def find_appendix_start(text: str, after: int) -> int:
    match = re.search(r"\nAPPENDIX 1\s*\n", text[after:])
    if not match:
        raise ValueError("Could not locate Appendix 1 in extracted text")
    return after + match.start()


def find_index_start(text: str, after: int) -> int:
    match = re.search(r"\nINDEX\s*\n", text[after:])
    return after + match.start() if match else len(text)


def clean_entry(raw: str) -> str:
    line = re.sub(r"\s+", " ", raw).strip(" .")
    line = APPENDIX_NOISE.sub("", line)
    line = TRAILING_NOTE.sub("", line)
    line = PAREN_NOTE.sub("", line).strip(" .")
    return line


def normalize_key(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def parse_pipe_entry(line: str) -> str | None:
    if "|" not in line:
        return None
    left, right = line.split("|", 1)
    left = clean_entry(left)
    right = clean_entry(right)
    if not left or len(left) < 3:
        return None
    alpha = sum(ch.isalpha() for ch in left)
    if alpha < max(4, len(left) * 0.4):
        return None
    if left.lower() in {"part", "part ii", "library", "lbrary", "s"}:
        return None
    if right:
        return f"{left} / {right}"
    return left


def parse_heading_line(line: str) -> str | None:
    line = clean_entry(line)
    if not line or len(line) > 140:
        return None
    if "|" in line:
        return parse_pipe_entry(line)
    if re.search(r"[.!?]", line):
        return None
    if re.fullmatch(r"\d+", line):
        return None
    if line.isupper() and 2 <= len(line.split()) <= 10:
        return line.title()
    if re.match(r"^THE [A-Z .'-]+ LEGACY\b", line):
        return clean_entry(line.replace(".", " / ", 1))
    return None


def extract_entries(section: str) -> list[str]:
    entries: list[str] = []
    seen: set[str] = set()
    for raw in section.splitlines():
        candidate = parse_heading_line(raw)
        if not candidate:
            continue
        key = normalize_key(candidate)
        if not key or key in seen:
            continue
        seen.add(key)
        entries.append(candidate)
    return entries


def main() -> None:
    if not TXT.exists():
        raise SystemExit(f"Missing extracted text: {TXT}. Run decrypt_rawlinson_lcpdf.py first.")

    text = TXT.read_text(encoding="utf-8", errors="replace")
    part_two = find_part_two_start(text)
    appendix = find_appendix_start(text, part_two)
    index_start = find_index_start(text, appendix)

    directory_section = text[part_two:appendix]
    appendix_section = text[appendix:index_start]
    directory_entries = extract_entries(directory_section)
    appendix_entries = extract_entries(appendix_section)

    payload = {
        "source": "Andrew Rawlinson, The Book of Enlightened Masters (1997)",
        "extracted_from": str(TXT.relative_to(ROOT)),
        "directory_entry_count": len(directory_entries),
        "appendix_entry_count": len(appendix_entries),
        "directory_entries": directory_entries,
        "appendix_entries": appendix_entries,
        "entries": directory_entries + appendix_entries,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    lines = [
        "# Rawlinson directory extract",
        "",
        f"Extracted **{len(directory_entries)}** directory entries and **{len(appendix_entries)}** appendix entries.",
        "",
        "## Directory (Part II)",
        "",
    ]
    lines.extend(f"- {name}" for name in directory_entries)
    lines.extend(["", "## Appendix 1", ""])
    lines.extend(f"- {name}" for name in appendix_entries)
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "directory": len(directory_entries),
                "appendix": len(appendix_entries),
                "total": len(payload["entries"]),
                "json": str(OUT_JSON),
                "md": str(OUT_MD),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
