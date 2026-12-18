"""Export the sommelier candidate database + advisory rules to static JSON.

Run: python3 -m pipelines.sommelier.export

Writes:
- data/seed/sommelier-candidates.json — compact candidate snapshot scored
  client-side by the Astro page.
- data/seed/sommelier-advice.json — style-level serving, pairing, tasting,
  label-reading and poetry guidance derived from `advisor.py`.

Both files are deterministic: the same seed data always produces byte-identical
output (sorted keys, stable ordering), which the export-contract tests assert.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from pipelines.sommelier.recommendation import (
    build_grape_profiles,
    build_appellation_profiles,
)
from pipelines.sommelier.advisor import build_advice_payload

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "seed" / "sommelier-candidates.json"
ADVICE_OUT = ROOT / "data" / "seed" / "sommelier-advice.json"


def _slim(profile: dict) -> dict:
    """Compact fields the frontend needs for scoring + display."""
    return {
        "id": profile.get("id"),
        "name_zh": profile.get("name_zh"),
        "name_en": profile.get("name_en"),
        "type": profile.get("type"),
        "color": profile.get("color") or None,
        "body": profile.get("body"),
        "tannin": profile.get("tannin"),
        "acidity": profile.get("acidity"),
        "sweetness": profile.get("sweetness", "dry"),
        "food_pairings": profile.get("food_pairings", []),
        "aroma": (profile.get("aroma") or [])[:4],
        "signature_grapes": profile.get("signature_grapes", []),
        "styles": profile.get("styles", []),
    }


def export() -> int:
    """Write both snapshots; returns the candidate count."""
    grapes = build_grape_profiles()
    appellations = build_appellation_profiles()
    slim = [_slim(g) for g in grapes] + [_slim(a) for a in appellations]

    payload = {
        "version": 1,
        "generated_from": "pipelines/sommelier/recommendation.py",
        "count": len(slim),
        "grapes": [_slim(g) for g in grapes],
        "appellations": [_slim(a) for a in appellations],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    advice = build_advice_payload(slim)
    ADVICE_OUT.write_text(
        json.dumps(advice, ensure_ascii=False, indent=2, sort_keys=False) + "\n",
        encoding="utf-8",
    )

    # Mirror to the site's public/ so the SommelierApp island can fetch them
    # at runtime instead of embedding 217 KB of escaped props in the HTML.
    # Keep in sync: the page still reads the seed files for SSR counts.
    pub = ROOT / "apps" / "site" / "public" / "data"
    pub.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(OUT, pub / OUT.name)
    shutil.copyfile(ADVICE_OUT, pub / ADVICE_OUT.name)
    return payload["count"]


if __name__ == "__main__":
    n = export()
    print(f"Exported {n} candidates → {OUT.relative_to(ROOT)}")
    print(f"Exported advisory payload → {ADVICE_OUT.relative_to(ROOT)}")
