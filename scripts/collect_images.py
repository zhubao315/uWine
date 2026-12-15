#!/usr/bin/env python3
"""Collect licensed lead images for Atlas entities from Wikipedia.

For each entity's wiki_title we fetch the article lead image
(prop=pageimages) in batches, then batch-fetch imageinfo
(license + artist) for the underlying Commons files. Only freely
licensed images (CC BY / CC BY-SA / CC0 / public domain) are kept;
non-free (fair-use) images are excluded. Hotlinking upload.wikimedia.org
thumbnails with on-page attribution is the delivery mechanism.

Output: data/seed/images.json  {entity_id: {thumb_url, page_url, license, credit}}
Run: python3 scripts/collect_images.py
"""
from __future__ import annotations

import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from collect_wikidata import QUERIES  # noqa: E402

API = "https://en.wikipedia.org/w/api.php"
UA = "uWine/0.0.4 (licensed image collection)"
FREE_PREFIXES = ("CC BY-SA", "CC BY ", "CC BY 2", "CC BY 3", "CC BY 4", "CC0", "Public domain")


def fetch(params: dict) -> dict:
    url = API + "?" + urllib.parse.urlencode(params)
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
    clean = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", html.unescape(clean)).strip()[:300]


def load_entities():
    ents = []
    for path in sorted((ROOT / "data" / "seed").glob("*.json")):
        if path.name in ("wineries.json", "images.json"):
            continue
        ents.extend(json.loads(path.read_text(encoding="utf-8"))["entities"])
    return ents


KEY_MAP = {
    "ribera-del-duero": "ribera", "napa-valley": "napa", "columbia-valley": "columbia",
    "yarra-valley": "yarra", "clare-valley": "clare", "ningxia-helan": "ningxia",
    "xinjiang-north": "xinjiang", "shandong-jiaodong": "shandong",
    "hebei-changli": "hebei", "yunnan-shangrila": "yunnan",
    "yamanashi-koshu": "koshu", "uco-valley": "uco",
}


def slug(entity_id: str) -> str:
    for prefix in ("region-", "appellation-", "winery-"):
        if entity_id.startswith(prefix):
            return entity_id[len(prefix) :]
    return entity_id


def title_for(e, title_by_key) -> str:
    wt = (e.get("attributes") or {}).get("wiki_title")
    if wt:
        return wt
    key = KEY_MAP.get(slug(e["id"]), slug(e["id"]))
    return title_by_key.get(key, "")


def file_title_from_thumb(thumb_url: str) -> str | None:
    # Scaled: .../thumb/<h1>/<h2>/<Filename>/900px-<Filename>
    # Unscaled (current API behaviour): .../<h1>/<h2>/<Filename>?utm_...
    m = re.search(r"/thumb/(?:[^/]+/){2}([^/]+)/", thumb_url)
    if m:
        return ("File:" + urllib.parse.unquote(m.group(1)))
    path = urllib.parse.urlparse(thumb_url).path
    name = path.rsplit("/", 1)[-1]
    return ("File:" + urllib.parse.unquote(name)) if name else None


def main() -> int:
    title_by_key = dict(QUERIES)
    entities = [e for e in load_entities() if e["entity_type"] in ("region", "appellation")]
    title_by_entity = {}
    titles = []
    for e in entities:
        t = title_for(e, title_by_key)
        if t:
            title_by_entity[e["id"]] = t
            if t not in titles:
                titles.append(t)
    print(f"{len(entities)} entities, {len(titles)} unique titles")

    # 1) pageimages in batches
    page_by_title = {}
    for i in range(0, len(titles), 40):
        batch = titles[i : i + 40]
        data = fetch({
            "action": "query", "format": "json", "formatversion": "2",
            "prop": "pageimages|pageprops", "piprop": "thumbnail|original",
            "pithumbsize": "900", "redirects": "1", "colimit": "max",
            "titles": "|".join(batch),
        })
        q = data.get("query") or {}
        for p in q.get("pages", []):
            if p.get("thumbnail", {}).get("source"):
                page_by_title[p["title"]] = p
                for t in batch:
                    page_by_title.setdefault(t, p)
        for n in q.get("normalized", []):
            if n.get("to") in page_by_title and n.get("from") not in page_by_title:
                page_by_title[n.get("from")] = page_by_title[n.get("to")]
        for r in q.get("redirects", []):
            if r.get("to") in page_by_title and r.get("from") not in page_by_title:
                page_by_title[r.get("from")] = page_by_title[r.get("to")]
        time.sleep(2.0)
    print(f"pages with lead images: {len(page_by_title)}")

    # 2) imageinfo (license/artist) for underlying files, batched
    file_titles = sorted({
        ft for p in page_by_title.values()
        if (ft := file_title_from_thumb(p["thumbnail"]["source"]))
    })
    info = {}
    for i in range(0, len(file_titles), 40):
        batch = file_titles[i : i + 40]
        data = fetch({
            "action": "query", "format": "json", "formatversion": "2",
            "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": "900",
            "titles": "|".join(batch),
        })
        for p in (data.get("query") or {}).get("pages", []):
            iis = p.get("imageinfo") or []
            if iis:
                info[p["title"].replace("_", " ")] = iis[0]
        time.sleep(2.0)
    print(f"imageinfo resolved: {len(info)} files")

    images = {}
    skipped_license = 0
    for eid, title in title_by_entity.items():
        page = page_by_title.get(title)
        if not page:
            continue
        ft = file_title_from_thumb(page["thumbnail"]["source"])
        meta = info.get((ft or "").replace("_", " ")) if ft else None
        if not meta:
            continue
        ext = meta.get("extmetadata") or {}
        license_name = ((ext.get("LicenseShortName") or {}).get("value") or "").strip()
        if not any(license_name.startswith(p) or license_name == p for p in FREE_PREFIXES):
            skipped_license += 1
            continue
        artist = strip_html(((ext.get("Artist") or {}).get("value") or ""))
        images[eid] = {
            "thumb_url": meta.get("thumburl") or page["thumbnail"]["source"],
            "page_url": meta.get("descriptionurl"),
            "license": license_name,
            "credit": artist or "Wikimedia Commons contributors",
            "source_page": "https://en.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_")),
        }
    out = ROOT / "data" / "seed" / "images.json"
    out.write_text(json.dumps(images, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)}: {len(images)} licensed images (skipped {skipped_license} non-free/unresolved)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
