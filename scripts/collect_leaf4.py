#!/usr/bin/env python3
"""Leaf pass 4: targeted multilingual Commons searches for remaining grapes."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from collect_leaf3 import accepted, fetch  # noqa: E402

QUERIES = {
    "chenin-blanc": ["Chenin Blanc Blatt", "Chenin feuille de vigne", "Chenin Blanc vine leaf"],
    "gewurztraminer": ["Gewürztraminer Blatt", "Gewuerztraminer leaf", "Gewürztraminer Weinblatt"],
    "albarino": ["Albariño hoja", "Alvarinho folha", "Albariño vine leaf"],
    "assyrtiko": ["Assyrtiko leaf", "Assyrtiko vine", "Santorini Assyrtiko leaves"],
    "nerello-mascalese": ["Nerello Mascalese foglia", "Nerello leaf", "Nerello Mascalese Blatt"],
    "mencia": ["Mencía hoja", "Mencia Blatt", "Mencía vine leaf"],
    "carmenere": ["Carmenere leaf", "Carménère feuille", "Carmenere Weinblatt"],
}


def main() -> int:
    grapes = []
    for fname in ("grapes.json", "grapes-new.json"):
        grapes.extend(json.loads((ROOT / "data" / "seed" / fname).read_text(encoding="utf-8"))["varieties"])
    by_id = {g["id"]: g for g in grapes}
    images_path = ROOT / "data" / "seed" / "grape-images.json"
    images = json.loads(images_path.read_text(encoding="utf-8"))

    filled = 0
    for gid, queries in QUERIES.items():
        if "leaf" in images.get(gid, {}):
            continue
        en = by_id[gid]["en"]
        found = None
        for q in queries:
            try:
                data = fetch({
                    "action": "query", "format": "json", "formatversion": "2",
                    "generator": "search", "gsrsearch": q, "gsrnamespace": "6",
                    "gsrlimit": "8", "prop": "imageinfo",
                    "iiprop": "url|extmetadata", "iiurlwidth": "900",
                })
            except Exception as exc:  # noqa: BLE001
                print(f"ERR {gid} q={q!r}: {exc}")
                continue
            for p in (data.get("query") or {}).get("pages", []):
                cand = accepted(p, en)
                if cand:
                    found = cand
                    break
            if found:
                break
            time.sleep(1.2)
        if found:
            images.setdefault(gid, {})["leaf"] = found
            filled += 1
            print(f"FILLED {gid}.leaf: {found['file_title'][:65]} ({found['license']})")
        else:
            print(f"MISS {gid}.leaf")
        time.sleep(1.2)

    images_path.write_text(json.dumps(images, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with_leaf = sum(1 for v in images.values() if "leaf" in v)
    print(f"\nFilled {filled}. Leaf coverage now {with_leaf}/24.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
