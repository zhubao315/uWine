#!/usr/bin/env python3
"""Collect wine-region coordinates in bulk from Wikipedia/Wikidata.

Strategy (rate-limit friendly): one MediaWiki API request per 50 titles
(action=query&prop=coordinates|pageprops&titles=...). Coordinates and the
linked Wikidata item (QID) are recorded verbatim; misses are recorded as
misses. Output: data/raw/wikidata-regions.json (collection evidence).

Licenses: Wikipedia text CC BY-SA (we do NOT copy article text here, only
coordinates/QIDs/titles). Wikidata data CC0.
Usage: python3 scripts/collect_wikidata.py
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = "https://en.wikipedia.org/w/api.php"
UA = "uWine/0.0.2 (wine-region collection; via GitHub repo)"

# (search_key, wikipedia_title)
QUERIES = [
    ("bordeaux", "Bordeaux wine"), ("burgundy", "Burgundy wine"),
    ("rhone", "Rhône wine"), ("loire", "Loire Valley wine region"),
    ("champagne", "Champagne (wine region)"), ("alsace", "Alsace wine"),
    ("languedoc", "Languedoc-Roussillon wine"), ("provence", "Provence wine"),
    ("jura", "Jura wine"), ("beaujolais", "Beaujolais wine"),
    ("tuscany", "Tuscan wine"), ("piedmont", "Piedmont wine"),
    ("veneto", "Veneto wine"), ("sicily", "Sicily wine"),
    ("puglia", "Puglia wine"), ("friuli", "Friuli-Venezia Giulia wine"),
    ("rioja", "Rioja wine region"), ("ribera", "Ribera del Duero"),
    ("priorat", "Priorat"), ("rias-baixas", "Rías Baixas"),
    ("douro", "Douro DOC"), ("alentejo", "Alentejo wine region"),
    ("madeira", "Madeira wine"), ("vinho-verde", "Vinho Verde"),
    ("mosel", "Mosel wine"), ("rheingau", "Rheingau wine region"),
    ("pfalz", "Palatinate wine region"), ("baden", "Baden wine region"),
    ("wachau", "Wachau"), ("burgenland", "Burgenland wine region"),
    ("napa", "Napa Valley AVA"), ("sonoma", "Sonoma County wine region"),
    ("columbia", "Columbia Valley AVA"), ("willamette", "Willamette Valley AVA"),
    ("finger-lakes", "Finger Lakes AVA"),
    ("barossa", "Barossa Valley"), ("margaret-river", "Margaret River wine region"),
    ("yarra", "Yarra Valley"), ("coonawarra", "Coonawarra"),
    ("clare", "Clare Valley wine region"),
    ("marlborough", "Marlborough wine region"),
    ("central-otago", "Central Otago wine region"),
    ("hawkes-bay", "Hawke's Bay wine region"),
    ("maipo", "Maipo Valley"), ("colchagua", "Colchagua Valley"),
    ("casablanca", "Casablanca Valley"), ("elqui", "Elqui Valley"),
    ("mendoza", "Mendoza wine region"), ("uco", "Uco Valley"),
    ("stellenbosch", "Stellenbosch wine region"), ("constantia", "Constantia (wine)"),
    ("santorini", "Santorini (wine)"),
    ("ningxia", "Helan Mountain"), ("xinjiang", "Xinjiang"),
    ("shandong", "Shandong"), ("hebei", "Hebei"), ("yunnan", "Yunnan"),
    ("koshu", "Koshu grape"),
]


def fetch(params: dict) -> dict:
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 fixed endpoint
        return json.loads(resp.read().decode("utf-8"))


def fetch_batch(titles: list) -> dict:
    data = fetch({
        "action": "query", "format": "json", "formatversion": "2",
        "prop": "coordinates|pageprops", "colimit": "max",
        "titles": "|".join(titles),
    })
    return data


def main() -> int:
    by_title = {}
    titles = [t for _, t in QUERIES]
    for i in range(0, len(titles), 50):
        batch = titles[i : i + 50]
        data = fetch_batch(batch)
        for page in (data.get("query") or {}).get("pages", []):
            by_title[page.get("title")] = page
        normalized = {n.get("from"): n.get("to") for n in (data.get("query") or {}).get("normalized", [])}
        for frm, to in normalized.items():
            if to in by_title and frm not in by_title:
                by_title[frm] = by_title[to]
        time.sleep(1.0)

    records = []
    for key, title in QUERIES:
        page = by_title.get(title) or {}
        coords = (page.get("coordinates") or [{}])[0] if page.get("coordinates") else {}
        records.append({
            "key": key,
            "query_title": title,
            "resolved": bool(page) and page.get("pageid") is not None and "missing" not in page,
            "wikipedia_title": page.get("title"),
            "qid": (page.get("pageprops") or {}).get("wikibase_item"),
            "coordinate": [round(float(coords["lon"]), 4), round(float(coords["lat"]), 4)] if "lon" in coords else None,
            "wikipedia_url": "https://en.wikipedia.org/wiki/" + urllib.parse.quote((page.get("title") or title).replace(" ", "_")),
        })
        r = records[-1]
        print(f"{'OK  ' if r['coordinate'] else 'MISS'} {key:16s} {r['wikipedia_title']} coord={r['coordinate']} qid={r['qid']}")

    dest = ROOT / "data" / "raw" / "wikidata-regions.json"
    dest.write_text(json.dumps({
        "source": "wikipedia/wikidata",
        "license": "coordinates CC0 (Wikidata); titles CC BY-SA (Wikipedia). No article text copied.",
        "count": len(records),
        "with_coordinates": sum(1 for r in records if r.get("coordinate")),
        "records": records,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nWrote {dest.relative_to(ROOT)}: {len(records)} queries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
