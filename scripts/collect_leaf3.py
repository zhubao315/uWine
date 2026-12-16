#!/usr/bin/env python3
"""Pass 3 leaf-image hunt for grapes still missing a leaf slot.

Broader multilingual Commons searches (leaf/Blatt/feuille/hoja/foglia).
Same acceptance rules as pass 2, plus: file title must contain a leaf
word AND (where possible) the variety epithet. Merges into
data/seed/grape-images.json without overwriting existing slots.
Run: python3 scripts/collect_leaf3.py
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
UA = "uWine/0.0.4 (grape leaf pass 3)"
FREE_PREFIXES = ("CC BY-SA", "CC BY ", "CC BY 2", "CC BY 3", "CC BY 4", "CC0", "Public domain")
LEAF_WORDS = ("leaf", "blatt", "feuille", "hoja", "foglia", "folha")


def fetch(params: dict) -> dict:
    url = COMMONS_API + "?" + urllib.parse.urlencode(params)
    delay = 8.0
    for attempt in range(5):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code == 429 and attempt < 4:
                time.sleep(delay)
                delay *= 2
                continue
            raise
    raise RuntimeError("unreachable")


def strip_html(text: str) -> str:
    clean = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", clean).strip()[:300]


def accepted(page: dict, en_name: str) -> dict | None:
    title = page.get("title") or ""
    title_low = title.lower()
    if not any(w in title_low for w in LEAF_WORDS):
        return None
    if "muscat" in title_low and "muscat" not in en_name.lower():
        return None
    metas = page.get("imageinfo") or []
    if not metas:
        return None
    meta = metas[0]
    for u in (meta.get("thumburl") or "", meta.get("url") or ""):
        if u.split("?")[0].lower().endswith((".pdf", ".svg", ".djvu")):
            return None
    if not meta.get("thumburl"):
        return None
    ext = meta.get("extmetadata") or {}
    lic = ((ext.get("LicenseShortName") or {}).get("value") or "").strip()
    if not any(lic.startswith(p) or lic == p for p in FREE_PREFIXES):
        return None
    return {
        "thumb_url": meta["thumburl"],
        "page_url": meta.get("descriptionurl"),
        "license": lic,
        "credit": strip_html(((ext.get("Artist") or {}).get("value") or "")) or "Wikimedia Commons contributors",
        "file_title": title,
    }


def main() -> int:
    grapes = []
    for fname in ("grapes.json", "grapes-new.json"):
        grapes.extend(json.loads((ROOT / "data" / "seed" / fname).read_text(encoding="utf-8"))["varieties"])
    images_path = ROOT / "data" / "seed" / "grape-images.json"
    images = json.loads(images_path.read_text(encoding="utf-8")) if images_path.exists() else {}

    filled = 0
    for g in grapes:
        if "leaf" in images.get(g["id"], {}):
            continue
        en = g["en"]
        epithet = en.split()[0]
        queries = [
            f"{en} leaf",
            f"Vitis vinifera {en} Blatt",
            f"feuille de vigne {en}",
            f"{epithet} grapevine leaf",
            f"hoja de vid {en}",
        ]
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
                print(f"ERR {g['id']} q={q!r}: {exc}")
                continue
            for p in (data.get("query") or {}).get("pages", []):
                cand = accepted(p, en)
                if cand:
                    # prefer titles that also carry the epithet or 'vinifera'
                    t = cand["file_title"].lower()
                    if epithet.lower() in t or "vinifera" in t:
                        found = cand
                        break
                    found = found or cand
            if found and epithet.lower() in found["file_title"].lower():
                break
            time.sleep(1.2)
        if found:
            images.setdefault(g["id"], {})["leaf"] = found
            filled += 1
            print(f"FILLED {g['id']}.leaf: {found['file_title'][:65]} ({found['license']})")
        else:
            print(f"MISS {g['id']}.leaf")
        time.sleep(1.2)

    images_path.write_text(json.dumps(images, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with_leaf = sum(1 for v in images.values() if "leaf" in v)
    print(f"\nFilled {filled}. Leaf coverage now {with_leaf}/{len(grapes)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
