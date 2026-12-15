"""Sample collector: reads local raw fixtures (data/raw/*.json).

Real collectors must write the same shape: raw records with source_id,
captured_at and a short verbatim quote. No network access in v0.0.1.
"""
from __future__ import annotations

import json
from pathlib import Path


def load_sample_records(raw_dir: Path) -> list:
    records: list = []
    if not raw_dir.exists():
        return records
    for path in sorted(raw_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data if isinstance(data, list) else data.get("records", [])
        for item in items:
            rec = dict(item)
            rec.setdefault("_raw_file", path.name)
            records.append(rec)
    return records
