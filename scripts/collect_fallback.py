#!/usr/bin/env python3
"""Fallback coordinate pass: geographic place articles for wine regions
whose wine article carries no coordinates. City/place coordinates are
recorded verbatim from Wikipedia pageprops coordinates; the curated
dataset labels them as approximate region centroids (pending verification).
Output: data/raw/wikidata-fallback.json
"""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = "https://en.wikipedia.org/w/api.php"
UA = "uWine/0.0.2 (wine-region collection; via GitHub repo)"

FALLBACK = {
    "bordeaux": "Bordeaux", "rhone": "Lyon", "loire": "Nantes",
    "champagne": "Reims", "alsace": "Strasbourg", "languedoc": "Montpellier",
    "provence": "Marseille", "beaujolais": "Villefranche-sur-Saône",
    "piedmont": "Turin", "veneto": "Verona", "sicily": "Palermo",
    "puglia": "Bari", "rioja": "Logroño", "rias-baixas": "Pontevedra",
    "alentejo": "Évora", "madeira": "Funchal", "vinho-verde": "Porto",
    "mosel": "Trier", "rheingau": "Wiesbaden", "pfalz": "Neustadt an der Weinstraße",
    "baden": "Freiburg im Breisgau", "burgenland": "Eisenstadt",
    "sonoma": "Santa Rosa, California", "margaret-river": "Margaret River, Western Australia",
    "coonawarra": "Coonawarra, South Australia", "marlborough": "Blenheim, New Zealand",
    "central-otago": "Alexandra, New Zealand", "hawkes-bay": "Napier, New Zealand",
    "maipo": "Santiago", "colchagua": "Santa Cruz, Chile",
    "casablanca": "Casablanca, Chile", "elqui": "La Serena",
    "mendoza": "Mendoza, Argentina", "stellenbosch": "Stellenbosch",
    "constantia": "Constantia, Cape Town", "santorini": "Santorini",
    "ningxia": "Yinchuan", "shandong-wine": "Penglai District",
    "hebei-wine": "Changli County", "yunnan-wine": "Shangri-La City",
    "xinjiang-wine": "Shihezi", "koshu": "Kōfu",
}


def main() -> int:
    titles = list(FALLBACK.values())
    records = []
    by_title = {}
    for i in range(0, len(titles), 50):
        batch = titles[i : i + 50]
        params = {
            "action": "query", "format": "json", "formatversion": "2",
            "prop": "coordinates|pageprops", "colimit": "max", "titles": "|".join(batch),
        }
        url = API + "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310
            data = json.loads(resp.read().decode("utf-8"))
        for page in (data.get("query") or {}).get("pages", []):
            by_title[page.get("title")] = page
        for n in (data.get("query") or {}).get("normalized", []):
            if n.get("to") in by_title and n.get("from") not in by_title:
                by_title[n.get("from")] = by_title[n.get("to")]
    for key, title in FALLBACK.items():
        page = by_title.get(title) or {}
        coords = (page.get("coordinates") or [{}])[0] if page.get("coordinates") else {}
        rec = {
            "key": key, "place_title": title,
            "resolved_title": page.get("title"),
            "qid": (page.get("pageprops") or {}).get("wikibase_item"),
            "coordinate": [round(float(coords["lon"]), 4), round(float(coords["lat"]), 4)] if "lon" in coords else None,
            "note": "Place-article coordinate used as approximate region centroid.",
        }
        records.append(rec)
        print(f"{'OK  ' if rec['coordinate'] else 'MISS'} {key:16s} {rec['resolved_title']} {rec['coordinate']}")
    dest = ROOT / "data" / "raw" / "wikidata-fallback.json"
    dest.write_text(json.dumps({"source": "wikipedia place articles", "count": len(records), "records": records}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {dest.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
