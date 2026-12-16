#!/usr/bin/env python3
"""Collect REAL grape imagery from Wikimedia (lead image + leaf photo).

- cluster slot: English Wikipedia lead image for the variety article
  (skipped if the file looks like a map/chart by filename).
- leaf slot: Wikimedia Commons search "<En> vine leaf", first freely
  licensed image with a usable thumbnail.
Only CC BY / CC BY-SA / CC0 / public-domain files are kept; every entry
records license + credit + source page. No AI-generated imagery.
Output: data/seed/grape-images.json
Run: python3 scripts/collect_grape_images.py
"""
from __future__ import annotations

import html
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EN_API = "https://en.wikipedia.org/w/api.php"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
UA = "uWine/0.0.4 (grape imagery collection)"
FREE_PREFIXES = ("CC BY-SA", "CC BY ", "CC BY 2", "CC BY 3", "CC BY 4", "CC0", "Public domain")
MAP_WORDS = ("map", "chart", "diagram", "graph", "production", "acreage", "distribution")


def fetch(api: str, params: dict) -> dict:
    url = api + "?" + urllib.parse.urlencode(params)
    delay = 10.0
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
    clean = re.sub(r"<[^>]+>", " ", html.unescape(text or ""))
    return re.sub(r"\s+", " ", clean).strip()[:300]


def load_grapes() -> list[dict]:
    grapes = []
    for fname in ("grapes.json", "grapes-new.json", "grapes-sicily.json", "grapes-betterwine.json"):
        path = ROOT / "data" / "seed" / fname
        if path.exists():
            grapes.extend(json.loads(path.read_text(encoding="utf-8"))["varieties"])
    return grapes


def imageinfo_for(file_titles: list[str]) -> dict:
    """Batch imageinfo -> {normalized file title: meta}."""
    out = {}
    for i in range(0, len(file_titles), 40):
        batch = file_titles[i : i + 40]
        data = fetch(COMMONS_API, {
            "action": "query", "format": "json", "formatversion": "2",
            "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": "900",
            "titles": "|".join(batch),
        })
        for p in (data.get("query") or {}).get("pages", []):
            iis = p.get("imageinfo") or []
            if iis:
                out[p["title"].replace("_", " ")] = iis[0]
        time.sleep(2.0)
    return out


def norm_file_title(url: str) -> str | None:
    path = urllib.parse.urlparse(url).path
    name = path.rsplit("/", 1)[-1]
    name = re.sub(r"^\d+px-", "", urllib.parse.unquote(name))
    return ("File:" + name) if name else None


def is_map_like(title: str) -> bool:
    low = title.lower()
    return any(w in low for w in MAP_WORDS)


def meta_to_entry(meta: dict, file_title: str) -> dict | None:
    ext = meta.get("extmetadata") or {}
    lic = ((ext.get("LicenseShortName") or {}).get("value") or "").strip()
    if not any(lic.startswith(p) or lic == p for p in FREE_PREFIXES):
        return None
    return {
        "thumb_url": meta.get("thumburl") or meta.get("url"),
        "page_url": meta.get("descriptionurl"),
        "license": lic,
        "credit": strip_html(((ext.get("Artist") or {}).get("value") or "")) or "Wikimedia Commons contributors",
        "file_title": file_title,
    }


def main() -> int:
    grapes = load_grapes()
    title_by_grape = {g["id"]: g.get("wiki_title", "") for g in grapes}
    en_by_grape = {g["id"]: g.get("en", "") for g in grapes}

    # --- cluster/lead images via en.wikipedia pageimages (1 batch) ---
    lead_file: dict[str, str] = {}
    titles = [t for t in title_by_grape.values() if t]
    data = fetch(EN_API, {
        "action": "query", "format": "json", "formatversion": "2",
        "prop": "pageimages|pageprops", "piprop": "thumbnail|original",
        "pithumbsize": "900", "redirects": "1", "colimit": "max",
        "titles": "|".join(titles),
    })
    q = data.get("query") or {}
    page_by_title = {}
    for p in q.get("pages", []):
        if p.get("thumbnail", {}).get("source"):
            page_by_title[p["title"]] = p
    for gid, title in title_by_grape.items():
        page = page_by_title.get(title)
        if not page:
            # try resolved/redirect target by suffix match is overkill; skip
            continue
        ft = norm_file_title(page["thumbnail"]["source"])
        if ft and not is_map_like(ft):
            lead_file[gid] = ft
    for n in q.get("normalized", []):
        pass  # normalised titles already keyed by final title above via pages

    # --- leaf images via Commons search (one query per grape) ---
    leaf_file: dict[str, str] = {}
    for gid, en in en_by_grape.items():
        try:
            sdata = fetch(COMMONS_API, {
                "action": "query", "format": "json", "formatversion": "2",
                "generator": "search", "gsrsearch": f"{en} vine leaf",
                "gsrnamespace": "6", "gsrlimit": "5",
                "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": "900",
            })
        except Exception as exc:  # noqa: BLE001
            print(f"leaf search failed {gid}: {exc}")
            continue
        for p in (sdata.get("query") or {}).get("pages", []):
            iis = p.get("imageinfo") or []
            if not iis:
                continue
            meta = iis[0]
            lic = (((meta.get("extmetadata") or {}).get("LicenseShortName") or {}).get("value") or "").strip()
            if any(lic.startswith(x) or lic == x for x in FREE_PREFIXES) and meta.get("thumburl"):
                leaf_file[gid] = p["title"]
                break
        time.sleep(1.5)

    all_files = sorted(set(list(lead_file.values()) + list(leaf_file.values())))
    info = imageinfo_for([f.replace(" ", "_") for f in all_files]) if all_files else {}

    images: dict[str, Any] = {}
    for gid in title_by_grape:
        entry = {}
        for slot, fmap in (("cluster", lead_file), ("leaf", leaf_file)):
            ft = fmap.get(gid)
            if not ft:
                continue
            meta = info.get(ft.replace("_", " "))
            if not meta:
                continue
            converted = meta_to_entry(meta, ft)
            if converted:
                entry[slot] = converted
        if entry:
            images[gid] = entry
    out = ROOT / "data" / "seed" / "grape-images.json"
    out.write_text(json.dumps(images, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with_cluster = sum(1 for v in images.values() if "cluster" in v)
    with_leaf = sum(1 for v in images.values() if "leaf" in v)
    print(f"Wrote {out.relative_to(ROOT)}: {len(images)} grapes with images (cluster={with_cluster}, leaf={with_leaf})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
