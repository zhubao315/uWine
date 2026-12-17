#!/usr/bin/env python3
"""Purge fabricated event_at values written by the earlier extractor versions.

Two extractor revisions produced timestamps that appear nowhere in the source
text:

1. Seasonal keywords ("vintage", "harvest") were mapped to a synthesised
   mid-season date.
2. Relative references ("this week's") were converted into an exact datetime
   inherited from published_at, down to the second.

Both violate the project's no-fabrication rule. This script clears those values
and re-derives event_at with the corrected extractor, which returns null unless
an explicit date is present in the text.

Usage:
    python3 scripts/purge_fabricated_event_times.py [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from pipelines.event_time import extract_event_time  # noqa: E402

INTEL_DIR = REPO_ROOT / "data" / "intelligence"

# Confidence markers produced by the buggy revisions. Anything carrying one of
# these is suspect; a genuine explicit-date extraction reports "high".
FABRICATED_MARKERS = {"medium", "low", "inferred"}


def rederive(item: dict) -> tuple[str, bool]:
    """Return (action, changed) for a single item."""
    from datetime import datetime

    conf = item.get("event_at_confidence")
    had_value = item.get("event_at") is not None

    # Items with no event_at field at all predate Round 5 — leave them alone;
    # the next collect run adds the field naturally.
    if "event_at" not in item:
        return ("skip-no-field", False)

    needs_recheck = had_value and conf in FABRICATED_MARKERS

    if not needs_recheck:
        return ("keep", False)

    text = " ".join(
        filter(None, [
            item.get("title") or "",
            item.get("summary_excerpt") or "",
        ])
    )

    new_dt = None
    new_conf = None
    pub = item.get("published_at")
    if pub:
        try:
            pub_dt = datetime.fromisoformat(pub.replace("Z", "+00:00")).replace(tzinfo=None)
            new_dt, new_conf = extract_event_time(text, pub_dt)
        except (ValueError, TypeError):
            pass

    item["event_at"] = new_dt.isoformat() + "Z" if new_dt else None
    item["event_at_confidence"] = new_conf

    return ("rederived", True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true",
                        help="Report what would change without writing")
    args = parser.parse_args()

    files = sorted(INTEL_DIR.glob("daily/*.json"))
    for name in ("latest.json", "graded-latest.json"):
        p = INTEL_DIR / name
        if p.exists():
            files.append(p)

    total_purged = 0
    for path in files:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, OSError) as exc:
            print(f"⚠️  skip {path.name}: {exc}")
            continue

        items = data.get("items") if isinstance(data, dict) else data
        if not isinstance(items, list):
            continue

        changed = 0
        for item in items:
            action, did_change = rederive(item)
            if did_change:
                changed += 1

        total_purged += changed
        status = "would fix" if args.dry_run else "fixed"
        print(f"{path.name}: {changed} fabricated value(s) {status}")

        if changed and not args.dry_run:
            path.write_text(
                json.dumps(data, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )

    verb = "Would purge" if args.dry_run else "Purged"
    print(f"\n{verb} {total_purged} fabricated event_at value(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())