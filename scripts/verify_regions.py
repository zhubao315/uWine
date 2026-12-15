#!/usr/bin/env python3
"""Field-level verification pass for Atlas entities.

Coordinates: an entity's centroid is marked `verified` ONLY if it matches
(within 0.01 deg) a coordinate actually collected into
data/raw/wikidata-regions.json or data/raw/wikidata-fallback.json.
Everything else stays `manual-approx` / unverified. Profiles remain
`pending` (not yet checked against each appellation authority) - this
script never upgrades profile status.
Run: python3 scripts/verify_regions.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# entity slug -> raw collection key (wine article first, then place fallback)
KEY_MAP = {
    "ribera-del-duero": ["ribera"],
    "napa-valley": ["napa"],
    "columbia-valley": ["columbia"],
    "yarra-valley": ["yarra"],
    "clare-valley": ["clare"],
    "ningxia-helan": ["ningxia"],
    "xinjiang-north": ["xinjiang-wine"],
    "shandong-jiaodong": ["shandong-wine"],
    "hebei-changli": ["hebei-wine"],
    "yunnan-shangrila": ["yunnan-wine"],
    "yamanashi-koshu": ["koshu"],
    "uco-valley": ["uco"],
    "elqui": ["elqui"],  # fallback missed; manual Vicuña coord -> stays unverified
}


def slug(entity_id: str) -> str:
    for prefix in ("region-", "appellation-", "winery-"):
        if entity_id.startswith(prefix):
            return entity_id[len(prefix):]
    return entity_id


def load_coords() -> dict:
    coords = {}
    for fname in ("wikidata-regions.json", "wikidata-fallback.json"):
        path = ROOT / "data" / "raw" / fname
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        for rec in data.get("records", []):
            if rec.get("coordinate"):
                coords[rec["key"]] = (rec["coordinate"], fname)
    return coords


def main() -> int:
    collected = load_coords()
    # wine-article coords take precedence where both exist (they were loaded first,
    # place fallback overwrote some keys only when the wine article had none to begin
    # with in practice because keys differ; keep first-seen by reloading in order below)
    collected = {}
    for fname in ("wikidata-regions.json", "wikidata-fallback.json"):
        path = ROOT / "data" / "raw" / fname
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        for rec in data.get("records", []):
            if rec.get("coordinate") and rec["key"] not in collected:
                collected[rec["key"]] = (rec["coordinate"], fname)

    # Title-keyed evidence from expansion collections (wikidata-more.json, wikidata-w*.json).
    title_coords: dict = {}
    title_evidence_file: dict = {}
    for more_path in sorted((ROOT / "data" / "raw").glob("wikidata-w*.json")) + (
        [ROOT / "data" / "raw" / "wikidata-more.json"] if (ROOT / "data" / "raw" / "wikidata-more.json").exists() else []
    ):
        more = json.loads(more_path.read_text(encoding="utf-8"))
        for rec in more.get("records", []):
            if rec.get("coordinate") and rec.get("title"):
                title_coords[rec["title"]] = rec["coordinate"]
                title_evidence_file[rec["title"]] = more_path.name
                if rec.get("resolved_title"):
                    title_coords[rec["resolved_title"]] = rec["coordinate"]
                    title_evidence_file[rec["resolved_title"]] = more_path.name

    total = verified = 0
    seed_files = sorted(
        p.name for p in (ROOT / "data" / "seed").glob("*.json")
        if p.name not in ("images.json",)
    )
    for fname in seed_files:
        path = ROOT / "data" / "seed" / fname
        data = json.loads(path.read_text(encoding="utf-8"))
        for ent in data.get("entities", []):
            if ent.get("entity_type") == "country":
                continue
            attrs = ent.setdefault("attributes", {})
            centroid = attrs.get("centroid")
            keys = KEY_MAP.get(slug(ent["id"]), [slug(ent["id"])])
            status, evidence = "unverified", None
            if centroid:
                for key in keys:
                    if key in collected:
                        raw_coord, raw_file = collected[key]
                        if abs(raw_coord[0] - centroid[0]) <= 0.01 and abs(raw_coord[1] - centroid[1]) <= 0.01:
                            status, evidence = "verified", f"data/raw/{raw_file} key={key}"
                            break
                if status != "verified":
                    wt = attrs.get("wiki_title")
                    if wt and wt in title_coords:
                        raw_coord = title_coords[wt]
                        if abs(raw_coord[0] - centroid[0]) <= 0.01 and abs(raw_coord[1] - centroid[1]) <= 0.01:
                            status, evidence = "verified", f"data/raw/{title_evidence_file.get(wt, 'wikidata-more.json')} title={wt}"
            existing_profile = (attrs.get("verification") or {}).get("profile")
            profile = existing_profile or {
                "status": "pending",
                "note": "档案摘要待各产区官方来源逐条复核后升级；坐标核验不等于档案核验。",
            }
            attrs["verification"] = {
                "coordinates": {
                    "status": status,
                    "source": "src-wikidata" if evidence else attrs.get("centroid_source", "manual-approx"),
                    "evidence": evidence,
                },
                "profile": profile,
            }
            total += 1
            verified += 1 if status == "verified" else 0
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Checked {total} entities: {verified} coordinates verified, {total - verified} approximate/unverified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
