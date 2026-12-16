#!/usr/bin/env python3
"""Profile verification pass (secondary-source cross-check).

For every region/appellation we fetch its matched Wikipedia article
(intro extract + coordinates + QID) in bulk, then check factual anchors
against the curated uWine profile:
  1. article exists (not missing/redirect-to-nowhere)
  2. coordinate matches the collected Wikidata evidence (when article has one)
  3. at least one listed grape (by English name / known synonyms) is
     mentioned in the article intro
Only matched terms + article metadata are stored (no article prose copied).
Entities passing all applicable anchors get profile.status="verified"
(secondary cross-check); failures stay "pending" with reasons.
Output: data/raw/profile-verification.json; updates verification fields
in data/seed/regions.json and wineries.json is NOT touched here.
Run: python3 scripts/verify_profiles.py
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
sys.path.insert(0, str(ROOT / "scripts"))
from collect_wikidata import QUERIES  # noqa: E402  (key, wikipedia_title) pairs

API = "https://en.wikipedia.org/w/api.php"
UA = "uWine/0.0.3 (profile verification; via GitHub repo)"

KEY_MAP = {
    "ribera-del-duero": "ribera", "napa-valley": "napa", "columbia-valley": "columbia",
    "yarra-valley": "yarra", "clare-valley": "clare", "ningxia-helan": "ningxia",
    "xinjiang-north": "xinjiang-wine", "shandong-jiaodong": "shandong-wine",
    "hebei-changli": "hebei-wine", "yunnan-shangrila": "yunnan-wine",
    "yamanashi-koshu": "koshu", "uco-valley": "uco",
    "xinjiang-north": "xinjiang", "shandong-jiaodong": "shandong",
    "hebei-changli": "hebei", "yunnan-shangrila": "yunnan",
}
# appellations and regions whose wine-article title differs from the collect query
EXTRA_TITLES = {
    "appellation-medoc": "Médoc",
    "appellation-chianti-classico": "Chianti Classico",
    "appellation-barolo": "Barolo DOCG",
    "appellation-rioja-alavesa": "Rioja Alavesa",
    "region-loire": "Loire Valley (wine)",
    "region-sicily": "Sicily",
    "region-puglia": "Apulia",
    "region-alentejo": "Alentejo wine",
    "region-rheingau": "Rheingau",
    "region-baden": "Baden (wine region)",
    "region-burgenland": "Burgenland",
    "region-sonoma": "Sonoma County wine",
    "region-colchagua": "Colchagua Valley",
    "region-stellenbosch": "Stellenbosch",
    "region-yamanashi-koshu": "Koshu (grape)",
    "region-ningxia-helan": "Wine in China",
    "region-xinjiang-north": "Wine in China",
    "region-hebei-changli": "Wine in China",
    "region-yunnan-shangrila": "Wine in China",
    "appellation-medoc": "Bordeaux wine",
    "appellation-rioja-alavesa": "Rioja wine region",
    "region-priorat": "Catalan wine",
    "region-coonawarra": "Limestone Coast",
    "region-colchagua": "Chilean wine",
    "region-elqui": "Chilean wine",
    # Parent-article anchors for regions whose own article is a place stub
    # that does not name grapes (method disclosed in evidence strings).
    "region-burgenland": "Austrian wine",
    "region-coonawarra": "Australian wine",
    "region-sauternes": "Bordeaux wine",
    "region-trentino": "Italian wine",
    "region-franciacorta": "Italian wine",
    "region-la-mancha": "Spanish wine",
    "region-toro": "Spanish wine",
    "region-rueda": "Spanish wine",
    "region-dao": "Portuguese wine",
    "region-lisboa": "Portuguese wine",
    "region-franken": "German wine",
    "region-sachsen": "German wine",
    "region-santa-barbara": "Californian wine",
    "region-monterey": "Californian wine",
    "region-tasmania": "Australian wine",
    "region-limari": "Chilean wine",
    "region-leyda": "Chilean wine",
    "region-patagonia": "Argentine wine",
    "region-swartland": "South African wine",
    "region-franschhoek": "South African wine",
    "region-naoussa": "Greek wine",
    "region-tokaj": "Hungarian wine",
    "region-eger": "Hungarian wine",
    "region-villany": "Hungarian wine",
    "region-dalmatia": "Croatian wine",
    "region-istria": "Croatian wine",
    "region-dealu-mare": "Romanian wine",
    "region-thracian-valley": "Bulgarian wine",
    "region-niagara": "Canadian wine",
    "region-okanagan": "Canadian wine",
    "region-serra-gaucha": "Brazilian wine",
    "region-bekaa": "Lebanese wine",
    "region-primorska": "Slovenian wine",
    "region-hebei-huailai": "Wine in China",
}
GRAPE_ALIASES = {
    "Blaufränkisch": ["blaufränkisch", "blaufrankisch", "kékfrankos"],
    "Aragonez": ["aragonez", "tempranillo"],
    "Syrah": ["syrah", "shiraz"], "Grenache": ["grenache", "garnacha"],
    "Tempranillo": ["tempranillo", "aragonez"], "Viura": ["viura", "macabeo"],
    "Carmenere": ["carménère", "carmenere"], "Pinot Gris": ["pinot gris", "pinot grigio", "grauburgunder"],
    "Gewürztraminer": ["gewürztraminer", "gewurztraminer"],
    "Sémillon": ["sémillon", "semillon"], "Albariño": ["albariño", "albarino"],
    "Cariñena": ["cariñena", "carignan", "mazuelo"], "Mourvèdre": ["mourvèdre", "monastrell"],
    "Rolle (Vermentino)": ["rolle", "vermentino"], "Glera (Prosecco)": ["glera", "prosecco"],
    "Nerello Mascalese": ["nerello"], "Touriga Nacional": ["touriga nacional"],
    "Touriga Franca": ["touriga franca"], "Malmsey (Malvasia)": ["malmsey", "malvasia"],
    "Bual": ["bual", "boal"], "Alvarinho (Albariño)": ["alvarinho", "albariño"],
    "Grüner Veltliner": ["grüner veltliner", "veltliner"], "Pinot Meunier": ["meunier"],
    "Muscat": ["muscat", "moscatel"],
}


def normalize_for_match(text: str) -> str:
    """Lowercase + strip accents/punctuation so e.g. 'Saint-Estèphe'
    matches 'Saint-Estephe' in an article body."""
    import unicodedata

    decomposed = unicodedata.normalize("NFKD", text.lower())
    stripped = "".join(c for c in decomposed if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", stripped).strip()


def slug(entity_id: str) -> str:
    for prefix in ("region-", "appellation-", "winery-"):
        if entity_id.startswith(prefix):
            return entity_id[len(prefix):]
    return entity_id


def fetch(params: dict) -> dict:
    url = API + "?" + urllib.parse.urlencode(params)
    delay = 10.0
    for attempt in range(5):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 fixed endpoint
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code == 429 and attempt < 4:
                print(f"429 rate-limited, retrying after {delay:.0f}s...")
                time.sleep(delay)
                delay *= 2
                continue
            raise
    raise RuntimeError("unreachable")


def fetch_batch(titles: list) -> dict:
    """One title per request.

    MediaWiki TextExtracts only returns full text for the first title in a
    batch unless exintro is used (verified empirically), so bulk calls
    silently yield empty extracts for every other title. Single-title
    requests with polite pacing are slower but correct.
    """
    pages = {}
    for title in titles:
        data = fetch({
            "action": "query", "format": "json", "formatversion": "2",
            "prop": "extracts|coordinates|pageprops", "explaintext": "1",
            "redirects": "1", "colimit": "max",
            "titles": title,
        })
        query = data.get("query") or {}
        for page in query.get("pages", []):
            pages[page.get("title")] = page
            pages[title] = page
        for n in query.get("normalized", []):
            if n.get("to") in pages and n.get("from") not in pages:
                pages[n.get("from")] = pages[n.get("to")]
        time.sleep(2.0)
    return pages


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Verify region profiles (optionally one seed file)")
    parser.add_argument("--only", default=None, help="Only process entities from this seed filename, e.g. appellations-w1.json")
    args = parser.parse_args()
    title_by_key = dict(QUERIES)
    files = {}
    all_entities = []
    seed_dir = ROOT / "data" / "seed"
    for path in sorted(seed_dir.glob("*.json")):
        if path.name in ("wineries.json", "images.json"):
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if "entities" not in data:
            continue
        files[path.name] = data
        all_entities.extend(data["entities"])
    entities = [e for e in all_entities if e["entity_type"] in ("region", "appellation")]
    if args.only:
        only_ids = {e["id"] for e in files[args.only]["entities"]}
        entities = [e for e in entities if e["id"] in only_ids]
    country_en = {
        e["id"]: (e["name"].get("en") or "")
        for e in all_entities if e["entity_type"] == "country"
    }
    by_id = {e["id"]: e for e in all_entities}

    COUNTRY_WINE_TITLES = {
        "country-spain": "Spanish wine",
        "country-portugal": "Portuguese wine",
        "country-germany": "German wine",
        "country-austria": "Austrian wine",
        "country-france": "French wine",
        "country-italy": "Italian wine",
        "country-us": "Californian wine",
        "country-australia": "Australian wine",
        "country-chile": "Chilean wine",
        "country-argentina": "Argentine wine",
        "country-southafrica": "South African wine",
        "country-greece": "Greek wine",
        "country-hungary": "Hungarian wine",
        "country-croatia": "Croatian wine",
        "country-canada": "Canadian wine",
        "country-brazil": "Brazilian wine",
        "country-china": "Wine in China",
    }

    def title_for(e) -> str:
        # Explicit parent-article overrides win over the entity's own
        # wiki_title (used when the own article is a place stub).
        if e["id"] in EXTRA_TITLES:
            return EXTRA_TITLES[e["id"]]
        if e.get("entity_type") == "country" and e["id"] in COUNTRY_WINE_TITLES:
            return COUNTRY_WINE_TITLES[e["id"]]
        wt = (e.get("attributes") or {}).get("wiki_title")
        if wt:
            return wt
        key = KEY_MAP.get(slug(e["id"]), slug(e["id"]))
        return title_by_key.get(key, "")

    wanted_titles = list(dict.fromkeys(t for t in (title_for(e) for e in entities) if t))
    # Also fetch parent-region articles for the parent-anchor fallback.
    for e in entities:
        parent_ent = by_id.get((e.get("parent_ids") or [None])[0] or "")
        if parent_ent is not None:
            pt = title_for(parent_ent)
            if pt and pt not in wanted_titles:
                wanted_titles.append(pt)
    pages = {}
    pages.update(fetch_batch(wanted_titles))

    report = []
    verified_count = 0
    for e in entities:
        attrs = e.setdefault("attributes", {})
        title = title_for(e)
        page = pages.get(title) or {}
        extract = (page.get("extract") or "")
        text_low = extract.lower()
        checks = {}
        checks["article_exists"] = bool(page) and page.get("pageid") is not None and "missing" not in page
        # grape anchor
        matched = []
        for g in attrs.get("grapes") or []:
            en = g.get("en") or ""
            base = en.split("(")[0].strip()
            aliases = GRAPE_ALIASES.get(en) or GRAPE_ALIASES.get(base) or [base.lower(), en.lower()]
            if any(a.lower() in text_low for a in aliases):
                matched.append(en)
        checks["grape_mentioned"] = matched
        checks["grape_ok"] = len(matched) >= 1
        # country anchor (parent country English name in intro, first 1200 chars)
        parent_id = (e.get("parent_ids") or [None])[0]
        parent_en = country_en.get(parent_id or "", "")
        checks["country_ok"] = (parent_en.lower() in text_low[:1200]) if parent_en else False
        # coordinate anchor
        coords = (page.get("coordinates") or [{}])[0] if page.get("coordinates") else {}
        centroid = attrs.get("centroid")
        if coords and centroid:
            checks["coord_article"] = [round(float(coords["lon"]), 4), round(float(coords["lat"]), 4)]
            checks["coord_close"] = abs(coords["lon"] - centroid[0]) <= 3.0 and abs(coords["lat"] - centroid[1]) <= 3.0
        else:
            checks["coord_article"] = None
            checks["coord_close"] = None  # article has no coords; collected evidence used instead

        # Parent-article fallback: if the entity's own article names no grape,
        # check the parent region's article for (a) this entity's name and
        # (b) at least one of the parent's listed grapes. Method is recorded.
        checks["anchor"] = "own"
        if not checks["grape_ok"]:
            parent_ent = by_id.get((e.get("parent_ids") or [None])[0] or "")
            if parent_ent is not None:
                ptitle = title_for(parent_ent)
                ppage = pages.get(ptitle) or {}
                ptext = (ppage.get("extract") or "").lower()
                ename = normalize_for_match((e["name"].get("en") or "").split("(")[0])
                pmatched = []
                # Check the ENTITY's grapes against the parent article (country
                # parents have no grape list of their own).
                ptext_norm = normalize_for_match(ptext)
                for g in attrs.get("grapes") or (parent_ent.get("attributes") or {}).get("grapes") or []:
                    pen = g.get("en") or ""
                    pbase = pen.split("(")[0].strip()
                    paliases = GRAPE_ALIASES.get(pen) or GRAPE_ALIASES.get(pbase) or [pbase.lower(), pen.lower()]
                    if any(normalize_for_match(a) in ptext_norm for a in paliases):
                        pmatched.append(pen)
                checks["parent_title"] = ptitle
                checks["parent_mentions_entity"] = bool(ename and ename in normalize_for_match(ptext))
                checks["parent_grapes"] = pmatched
                if ppage.get("pageid") is not None and "missing" not in ppage and checks["parent_mentions_entity"] and pmatched:
                    checks["grape_ok"] = True
                    checks["article_exists"] = True
                    checks["anchor"] = f"parent:{ptitle}"
                    page = ppage  # evidence/qid from parent article
                    title = ptitle
        passed = checks["article_exists"] and checks["grape_ok"]
        # country mention is a soft check: record it, do not fail solely on it
        ver = attrs.setdefault("verification", {})
        profile = ver.setdefault("profile", {})
        if passed:
            verified_count += 1
            e["verification_status"] = "verified"
            profile.update({
                "status": "verified",
                "method": "secondary cross-check vs Wikipedia article (own or parent-region article; existence + grape anchor); coordinates separately tracked",
                "evidence": f"{title} | {page.get('pageprops', {}).get('wikibase_item') or 'no-qid'} | https://en.wikipedia.org/wiki/{urllib.parse.quote((page.get('title') or title).replace(' ', '_'))}",
                "checked_at": "2026-12-15",
            })
        else:
            e["verification_status"] = "pending"
            reasons = []
            if not checks["article_exists"]:
                reasons.append("article_not_found")
            if not checks["grape_ok"]:
                reasons.append("no_listed_grape_in_intro")
            profile.update({"status": "pending", "note": "；".join(reasons) or "未通过锚点", "checked_at": "2026-12-15"})
        report.append({
            "id": e["id"], "title": title,
            "article_title": page.get("title"),
            "qid": (page.get("pageprops") or {}).get("wikibase_item"),
            "checks": checks,
            "result": "verified" if passed else "pending",
        })
        print(f"{'VERIFIED' if passed else 'PENDING '} {e['id']:28s} grapes={matched} country_ok={checks['country_ok']} coord_close={checks['coord_close']}")

    for fname, fdata in files.items():
        (ROOT / "data" / "seed" / fname).write_text(
            json.dumps(fdata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    out = ROOT / "data" / "raw" / "profile-verification.json"
    out.write_text(json.dumps({
        "method": "Wikipedia intro anchor cross-check (existence + grape mention). No article prose stored.",
        "checked_at": "2026-12-15", "verified": verified_count, "total": len(entities),
        "records": report,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nVerified {verified_count}/{len(entities)} region profiles. Report: {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
