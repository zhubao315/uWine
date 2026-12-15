#!/usr/bin/env python3
"""Collect coordinates for regions-more.json wiki_titles (bulk, 2 requests).

Output: data/raw/wikidata-more.json keyed by article title, used as
coordinate evidence by scripts/verify_regions.py.
Run: python3 scripts/collect_more.py
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = "https://en.wikipedia.org/w/api.php"
UA = "uWine/0.0.3 (region expansion collection)"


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


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Collect coordinates for a seed file's wiki_titles")
    parser.add_argument("--seed", default="regions-more.json")
    parser.add_argument("--out", default="wikidata-more.json")
    args = parser.parse_args()
    data = json.loads((ROOT / "data" / "seed" / args.seed).read_text(encoding="utf-8"))
    titles = []
    for e in data["entities"]:
        wt = (e.get("attributes") or {}).get("wiki_title")
        if wt and wt not in titles:
            titles.append(wt)
    records = []
    by_title = {}
    for i in range(0, len(titles), 40):
        batch = titles[i : i + 40]
        resp = fetch({
            "action": "query", "format": "json", "formatversion": "2",
            "prop": "coordinates|pageprops", "colimit": "max", "redirects": "1",
            "titles": "|".join(batch),
        })
        q = resp.get("query") or {}
        for p in q.get("pages", []):
            by_title[p.get("title")] = p
        for n in q.get("normalized", []):
            if n.get("to") in by_title and n.get("from") not in by_title:
                by_title[n.get("from")] = by_title[n.get("to")]
        for r in q.get("redirects", []):
            if r.get("to") in by_title and r.get("from") not in by_title:
                by_title[r.get("from")] = by_title[r.get("to")]
        time.sleep(3.0)
    for t in titles:
        p = by_title.get(t) or {}
        coords = (p.get("coordinates") or [{}])[0] if p.get("coordinates") else {}
        records.append({
            "title": t,
            "resolved_title": p.get("title"),
            "qid": (p.get("pageprops") or {}).get("wikibase_item"),
            "coordinate": [round(float(coords["lon"]), 4), round(float(coords["lat"]), 4)] if "lon" in coords else None,
            "missing": "missing" in p,
        })
        print(f"{'OK  ' if records[-1]['coordinate'] else 'MISS'} {t} -> {records[-1]['resolved_title']} {records[-1]['coordinate']}")
    # Apply collected coordinates back into the seed file (article coords win
    # over manual approximations; manual ones stay untouched).
    by_title = {r["title"]: r for r in records}
    updated = 0
    for ent in data.get("entities", []):
        wt = (ent.get("attributes") or {}).get("wiki_title")
        rec = by_title.get(wt) if wt else None
        if rec and rec.get("coordinate"):
            ent["attributes"]["centroid"] = rec["coordinate"]
            ent["attributes"]["centroid_source"] = "wikidata:article"
            ent["attributes"]["qid"] = rec.get("qid")
            updated += 1
    if updated:
        (ROOT / "data" / "seed" / args.seed).write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Updated centroids in seed file: {updated}")

    out = ROOT / "data" / "raw" / args.out
    out.write_text(json.dumps({
        "source": "wikipedia/wikidata bulk pageprops",
        "license": "coordinates CC0 (Wikidata). No article prose stored.",
        "count": len(records),
        "with_coordinates": sum(1 for r in records if r.get("coordinate")),
        "records": records,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
