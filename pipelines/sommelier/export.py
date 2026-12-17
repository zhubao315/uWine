"""Export the sommelier candidate database to static JSON for the site.

Run: python3 -m pipelines.sommelier.export

Writes data/seed/sommelier-candidates.json — a compact, frontend-friendly
snapshot of every recommendable wine (grapes + appellations) with the
normalized structure attributes the recommendation engine scores on. The
Astro sommelier page loads this and runs the same scoring rules client-side,
so no backend is required.
"""
from __future__ import annotations

import json
from pathlib import Path

from pipelines.sommelier.recommendation import (
    build_grape_profiles,
    build_appellation_profiles,
)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "seed" / "sommelier-candidates.json"


def export() -> int:
    """Write the candidate snapshot; returns count exported."""
    grapes = build_grape_profiles()
    appellations = build_appellation_profiles()

    # Compact fields the frontend needs for scoring + display.
    def slim(profile: dict) -> dict:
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

    payload = {
        "version": 1,
        "generated_from": "pipelines/sommelier/recommendation.py",
        "count": len(grapes) + len(appellations),
        "grapes": [slim(g) for g in grapes],
        "appellations": [slim(a) for a in appellations],
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload["count"]


if __name__ == "__main__":
    n = export()
    print(f"Exported {n} candidates → {OUT.relative_to(ROOT)}")