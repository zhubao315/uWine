#!/usr/bin/env python3
"""Secondary-source verification for grape variety profiles.

For each variety: fetch its Wikipedia article (single-title requests,
full extract), then check anchors:
  1. article exists
  2. English name appears in article body (beyond title)
  3. for varieties with documented DNA parentage, BOTH parent tokens
     appear in the article (PARENT_TOKENS below; only well-documented
     crosses are listed — others pass on anchors 1+2)
Pass -> verification_status="verified" (secondary cross-check; OIV/VIVC
remains the primary-source upgrade path, noted in evidence).
Fail -> stays "pending" with reasons. Writes data/raw/grape-verification.json.
Run: python3 scripts/verify_grapes.py
"""
from __future__ import annotations

import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = "https://en.wikipedia.org/w/api.php"
UA = "uWine/0.0.4 (grape verification)"

PARENT_TOKENS = {
    "cabernet-sauvignon": ["cabernet franc", "sauvignon blanc"],
    "chardonnay": ["pinot noir", "gouais"],
    "syrah": ["mondeuse", "dureza"],
    "pinot-gris": ["pinot noir"],
    "pinot-noir": ["pinot"],
}


def fetch(title: str) -> dict:
    params = {
        "action": "query", "format": "json", "formatversion": "2",
        "prop": "extracts|pageprops", "explaintext": "1", "redirects": "1",
        "titles": title,
    }
    url = API + "?" + urllib.parse.urlencode(params)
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


def main() -> int:
    files = {}
    all_grapes = []
    for fname in ("grapes.json", "grapes-new.json", "grapes-sicily.json", "grapes-betterwine.json"):
        data = json.loads((ROOT / "data" / "seed" / fname).read_text(encoding="utf-8"))
        files[fname] = data
        for g in data["varieties"]:
            g["_file"] = fname
            all_grapes.append(g)

    report = []
    verified = 0
    for g in all_grapes:
        title = g.get("wiki_title") or g["en"]
        try:
            data = fetch(title)
            pages = (data.get("query") or {}).get("pages", [])
            page = pages[0] if pages else {}
        except Exception as exc:  # noqa: BLE001
            page = {}
            print(f"ERR {g['id']}: {exc}")
        extract = (page.get("extract") or "")
        text_low = extract.lower()
        exists = bool(page) and page.get("pageid") is not None and "missing" not in page
        en_present = g["en"].lower() in text_low
        tokens = PARENT_TOKENS.get(g["id"], [])
        parents_ok = all(t in text_low for t in tokens) if tokens else True
        passed = exists and en_present and parents_ok
        reasons = []
        if not exists:
            reasons.append("article_not_found")
        if not en_present:
            reasons.append("english_name_not_in_body")
        if tokens and not parents_ok:
            reasons.append("parent_tokens_missing:" + ",".join(t for t in tokens if t not in text_low))
        if passed:
            verified += 1
            g["verification_status"] = "verified"
            g["verification_evidence"] = (
                f"Wikipedia《{page.get('title')}》全文锚点核验（存在+英文名"
                + ("+亲本词条" if tokens else "")
                + f"）2026-12-16；OIV/VIVC 一手复核为后续升级路径"
            )
        else:
            g["verification_status"] = "pending"
            g["verification_evidence"] = "未通过：" + "；".join(reasons)
        report.append({
            "id": g["id"], "title_used": title,
            "article_title": page.get("title"),
            "qid": (page.get("pageprops") or {}).get("wikibase_item"),
            "english_name_in_body": en_present,
            "parent_tokens": tokens,
            "result": "verified" if passed else "pending",
            "reasons": reasons,
        })
        print(f"{'VERIFIED' if passed else 'PENDING '} {g['id']:22s} parents_ok={parents_ok}")
        time.sleep(1.5)

    for fname, data in files.items():
        for g in data["varieties"]:
            g.pop("_file", None)
        (ROOT / "data" / "seed" / fname).write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    out = ROOT / "data" / "raw" / "grape-verification.json"
    out.write_text(json.dumps({
        "method": "Wikipedia full-text anchor check (existence + English name + documented parent tokens). No article prose stored.",
        "checked_at": "2026-12-16", "verified": verified, "total": len(all_grapes),
        "records": report,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nVerified {verified}/{len(all_grapes)}. Report: {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
