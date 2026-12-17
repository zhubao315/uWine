#!/usr/bin/env python3
"""Annotate knowledge-article data points with an explicit provenance status.

Some R45 data points cite a descriptive label ("UC Davis Filtration Efficiency
Trials") that does not correspond to any entry in the article's own reference
list, and no URL or document number exists. Rather than presenting those as
verified citations, this script marks each data point so the rendered page can
disclose its traceability honestly.

Statuses written into `data_points[].provenance`:
  cited        — source label matches a reference listed in the same article
  institution  — a plausible institutional source but no matching reference entry
  unverified   — no matching reference and no locatable document

Usage:
    python3 scripts/annotate_data_provenance.py            # dry-run report
    python3 scripts/annotate_data_provenance.py --apply    # write changes
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

KDIR = Path(__file__).resolve().parent.parent / "data" / "seed" / "knowledge"

# Tokens too generic to establish a match on their own.
STOPWORDS = {
    "study", "studies", "trial", "trials", "report", "reports", "guide",
    "guidelines", "manual", "data", "research", "survey", "standards",
    "department", "national", "university", "institute", "international",
}


def reference_blob(article: dict) -> str:
    parts = []
    for r in article.get("references") or []:
        parts.append(str(r.get("source", "")))
        parts.append(str(r.get("title", "")))
        parts.append(str(r.get("url", "")))
    return " ".join(parts).lower()


def classify(source_label: str, ref_blob: str) -> str:
    if not source_label.strip():
        return "unverified"

    label = source_label.lower()
    tokens = [t for t in re.split(r"[^a-z0-9]+", label) if len(t) > 4 and t not in STOPWORDS]

    # A distinctive token shared with a listed reference counts as cited.
    if any(t in ref_blob for t in tokens):
        return "cited"

    # Institutional names that are real bodies but without a specific document.
    institutions = (
        "oiv", "awri", "uc davis", "wine australia", "inrae", "wset",
        "comité champagne", "comite champagne", "eu ", "usda", "ipcc",
        "burgundy wine board", "vqa",
    )
    if any(inst in label for inst in institutions):
        return "institution"

    return "unverified"


def main() -> int:
    apply = "--apply" in sys.argv
    counts: dict[str, int] = {"cited": 0, "institution": 0, "unverified": 0}
    changed_files = 0
    per_article: list[tuple[str, dict[str, int]]] = []

    for path in sorted(KDIR.glob("*.json")):
        raw = path.read_text(encoding="utf-8")
        article = json.loads(raw)
        blob = reference_blob(article)
        local: dict[str, int] = {}
        touched = False

        for dp in article.get("data_points") or []:
            status = classify(dp.get("source") or "", blob)
            counts[status] += 1
            local[status] = local.get(status, 0) + 1
            if dp.get("provenance") != status:
                dp["provenance"] = status
                touched = True

        if touched:
            changed_files += 1
            per_article.append((article.get("id", path.stem), local))
            if apply:
                path.write_text(
                    json.dumps(article, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )

    print(f"Scanned {len(list(KDIR.glob('*.json')))} articles.")
    print("\nProvenance distribution across all data points:")
    total = sum(counts.values())
    for k, v in counts.items():
        pct = (v * 100 // max(total, 1))
        print(f"  {k:12s} {v:3d}  ({pct}%)")

    if per_article:
        print("\nPer-article breakdown:")
        for aid, local in per_article:
            parts = ", ".join(f"{k}={v}" for k, v in sorted(local.items()))
            print(f"  {aid}: {parts}")

    if apply:
        print(f"\nApplied to {changed_files} files.")
    else:
        print("\nDry-run only. Re-run with --apply to write.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())