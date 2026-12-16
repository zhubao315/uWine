#!/usr/bin/env python3
"""Second-pass grape imagery: fill missing cluster/leaf slots.

Targeted Commons searches per missing slot with several query variants.
Only freely licensed images with usable thumbnails are accepted.
Merges into data/seed/grape-images.json (never overwrites existing slots).
Run: python3 scripts/collect_grape_images2.py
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
UA = "uWine/0.0.4 (grape imagery pass 2)"
FREE_PREFIXES = ("CC BY-SA", "CC BY ", "CC BY 2", "CC BY 3", "CC BY 4", "CC0", "Public domain")
MAP_WORDS = ("map", "chart", "diagram", "acreage", "production", "distribution")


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


def search_images(query: str, limit: int = 6) -> list[dict]:
    data = fetch({
        "action": "query", "format": "json", "formatversion": "2",
        "generator": "search", "gsrsearch": query, "gsrnamespace": "6",
        "gsrlimit": str(limit), "prop": "imageinfo",
        "iiprop": "url|extmetadata", "iiurlwidth": "900",
    })
    pages = (data.get("query") or {}).get("pages", [])
    return [p for p in pages if p.get("imageinfo")]


def to_entry(page: dict, slot: str = "", en_name: str = "") -> dict | None:
    meta = (page.get("imageinfo") or [None])[0]
    if not meta or not meta.get("thumburl"):
        return None
    for candidate_url in (meta.get("thumburl") or "", meta.get("url") or ""):
        if candidate_url.split("?")[0].lower().endswith((".pdf", ".svg", ".djvu")):
            return None
    title_low = (page.get("title") or "").lower()
    if slot == "leaf" and not any(w in title_low for w in ("leaf", "blatt", "feuille", "hoja", "foglia")):
        return None
    # Reject hybrid-name files (e.g. "Riesling Muscat leaf" is not Riesling).
    if "muscat" in title_low and "muscat" not in en_name.lower():
        return None
    if slot == "cluster" and any(w in title_low for w in ("map", "chart", "diagram", "survey", "protection")):
        return None
    ext = meta.get("extmetadata") or {}
    lic = ((ext.get("LicenseShortName") or {}).get("value") or "").strip()
    if not any(lic.startswith(p) or lic == p for p in FREE_PREFIXES):
        return None
    title = page.get("title") or ""
    if any(w in title.lower() for w in MAP_WORDS):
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
        gid, en = g["id"], g["en"]
        entry = images.setdefault(gid, {})
        jobs = []
        if "cluster" not in entry:
            jobs.append(("cluster", [f"{en} grapes", f"{en} bunch", f"{en} vineyard"]))
        if "leaf" not in entry:
            jobs.append(("leaf", [f"{en} leaf", f"Vitis vinifera {en} leaf", f"{en} vine leaves"]))
        for slot, queries in jobs:
            found = None
            for q in queries:
                try:
                    pages = search_images(q)
                except Exception as exc:  # noqa: BLE001
                    print(f"ERR {gid} {slot} q={q!r}: {exc}")
                    continue
                for p in pages:
                    cand = to_entry(p, slot, en)
                    if cand:
                        # slot sanity: leaf searches should look leaf-ish when possible
                        found = cand
                        break
                if found:
                    break
                time.sleep(1.2)
            if found:
                entry[slot] = found
                filled += 1
                print(f"FILLED {gid}.{slot}: {found['file_title'][:60]} ({found['license']})")
            time.sleep(1.2)
        if not entry:
            images.pop(gid, None)

    images_path.write_text(json.dumps(images, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with_cluster = sum(1 for v in images.values() if "cluster" in v)
    with_leaf = sum(1 for v in images.values() if "leaf" in v)
    print(f"\nFilled {filled} slots. Total grapes with images: {len(images)} (cluster={with_cluster}, leaf={with_leaf})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
