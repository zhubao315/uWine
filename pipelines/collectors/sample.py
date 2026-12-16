"""Sample collector: reads local raw fixtures (data/raw/sample-*.json).

Real collectors must write the same shape: raw records with source_id,
captured_at and a short verbatim quote. No network access in v0.0.1.

Scope discipline (fixed 2026-12-16 after CI dry-run failure):
data/raw/ also holds verification dumps (wikidata-*.json coordinate rows,
*-verification.json reports) which are NOT pipeline input records. The
loader therefore reads only sample-*.json fixture files, and within them
only items that carry the pipeline record shape (a dict with source_id).
Treating dump rows as records produced hundreds of all-empty-field
candidates whose fingerprints collided (325 records / 189 unique IDs).
"""
from __future__ import annotations

import json
from pathlib import Path


def load_sample_records(raw_dir: Path) -> list:
    records: list = []
    if not raw_dir.exists():
        return records
    for path in sorted(raw_dir.glob("sample-*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data if isinstance(data, list) else data.get("records", [])
        for item in items:
            if not isinstance(item, dict) or not item.get("source_id"):
                continue
            rec = dict(item)
            rec.setdefault("_raw_file", path.name)
            records.append(rec)
    return records
