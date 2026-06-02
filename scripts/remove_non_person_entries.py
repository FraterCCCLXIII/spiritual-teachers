#!/usr/bin/env python3
"""Remove non-person entries identified by audit_non_person_entries.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "scripts" / "non-person-audit-report.json"


def main() -> None:
    dry_run = "--dry-run" in sys.argv
    if not REPORT.exists():
        print("Run scripts/audit_non_person_entries.py first.")
        sys.exit(1)

    entries = json.loads(REPORT.read_text(encoding="utf-8"))
    removed = []
    for entry in entries:
        path = ROOT / entry["path"]
        if not path.exists():
            continue
        if dry_run:
            print(f"would remove: {entry['path']} ({', '.join(entry['reasons'])})")
        else:
            path.unlink()
            removed.append(entry["path"])

    print(f"{'Would remove' if dry_run else 'Removed'} {len(removed) if not dry_run else len(entries)} files")

    if not dry_run and removed:
        subprocess.run([sys.executable, str(ROOT / "scripts" / "update_indexes.py")], check=True)
        subprocess.run([sys.executable, str(ROOT / "scripts" / "update_root_index.py")], check=True)
        print("Regenerated category indexes and master index.")


if __name__ == "__main__":
    main()
