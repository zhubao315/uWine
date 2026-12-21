"""Image rights verification ledger (R58, 2026-12-21).

Cross-checks the license/credit recorded in data/seed against the Wikimedia
Commons metadata for every registered image (one batched API call per 20
files). Results are written to data/seed/image-attribution.json so later
checks work fully offline.

    python3 scripts/image_rights.py --write   # needs network (Commons API)
    python3 scripts/image_rights.py --check   # stdlib only, no network

--check verifies: every Commons-registered image has a ledger entry, recorded
and Commons licenses agree after normalization, no non-commercial or
no-derivatives license is present, and every entry names an artist (or an
explicit unknown reason).
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT / "data" / "seed" / "images.json"
GRAPE_IMAGES = ROOT / "data" / "seed" / "grape-images.json"
LEDGER = ROOT / "data" / "seed" / "image-attribution.json"
API = "https://commons.wikimedia.org/w/api.php"
BATCH = 20
TAG = re.compile(r"<[^>]+>")
USER = re.compile(r"User:([^\"'&<>]+)")
ALLOWED_PREFIXES = ("cc by", "cc by-sa", "cc0", "public domain", "pd")
FORBIDDEN = re.compile(r"\b(nc|nd)\b|non-?commercial|no-?deriv", re.I)


def commons_title(url: str) -> str | None:
    if "File:" not in (url or ""):
        return None
    title = urllib.parse.unquote(url.split("File:", 1)[1])
    return "File:" + title.replace("_", " ")


def clean(value: str) -> str:
    return html.unescape(TAG.sub("", value or "")).strip()


def normalize_license(value: str) -> str:
    v = (value or "").strip().lower().replace("_", " ")
    if "public domain" in v or v.startswith("pd") or v in {"cc0", "cc-0"}:
        return "public domain"
    return re.sub(r"\s+", " ", v)


def registered_sources() -> dict[str, dict[str, Any]]:
    """Commons title -> recorded license/credit + where it is recorded."""
    out: dict[str, dict[str, Any]] = {}
    for entity, rec in json.loads(IMAGES.read_text(encoding="utf-8")).items():
        title = commons_title(rec.get("page_url", ""))
        if title:
            out[title] = {"license": rec.get("license", ""), "credit": rec.get("credit", ""), "recorded_in": f"images.json:{entity}"}
    for grape, parts in json.loads(GRAPE_IMAGES.read_text(encoding="utf-8")).items():
        for kind in ("cluster", "leaf"):
            rec = parts.get(kind) or {}
            title = rec.get("file_title") or commons_title(rec.get("page_url", ""))
            if title:
                title = title if title.startswith("File:") else "File:" + title
                out[title] = {"license": rec.get("license", ""), "credit": rec.get("credit", ""), "recorded_in": f"grape-images.json:{grape}:{kind}"}
    return out


def fetch_metadata(titles: list[str]) -> dict[str, dict[str, Any]]:
    meta: dict[str, dict[str, Any]] = {}
    for i in range(0, len(titles), BATCH):
        batch = titles[i : i + BATCH]
        query = urllib.parse.urlencode(
            {"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "extmetadata", "titles": "|".join(batch)}
        )
        request = urllib.request.Request(f"{API}?{query}", headers={"User-Agent": "uWine-image-rights/1.0 (https://zhubao315.github.io/uWine/)"})
        with urllib.request.urlopen(request, timeout=40) as response:  # noqa: S310 - fixed https API
            payload = json.loads(response.read().decode("utf-8"))
        pages = (payload.get("query") or {}).get("pages") or {}
        normalized = {n["to"]: n["from"] for n in (payload.get("query") or {}).get("normalized") or []}
        for page in pages.values():
            title = page.get("title", "")
            original = normalized.get(title, title)
            info = (page.get("imageinfo") or [{}])[0].get("extmetadata") or {}
            artist_raw = (info.get("Artist") or {}).get("value", "")
            user_match = USER.search(artist_raw)
            meta[original] = {
                "commons_title": title,
                "license": clean((info.get("LicenseShortName") or {}).get("value", "")),
                "artist": clean(artist_raw),
                "artist_user": urllib.parse.unquote(user_match.group(1)) if user_match else None,
                "credit": clean((info.get("Credit") or {}).get("value", "")),
            }
    return meta


def collect() -> dict[str, Any]:
    sources = registered_sources()
    meta = fetch_metadata(sorted(sources))
    entries: dict[str, Any] = {}
    for title, recorded in sorted(sources.items()):
        found = meta.get(title) or {}
        recorded_norm = normalize_license(recorded["license"])
        commons_norm = normalize_license(found.get("license", ""))
        entries[title] = {
            "recorded_in": recorded["recorded_in"],
            "recorded_license": recorded["license"],
            "recorded_credit": recorded["credit"],
            "commons_license": found.get("license", ""),
            "artist": found.get("artist", ""),
            "artist_user": found.get("artist_user"),
            "artist_unknown_reason": None if (found.get("artist_user") or found.get("artist")) else "Commons extmetadata 未提供作者，只能署名来源页面",
            "license_match": recorded_norm == commons_norm,
            "commons_page": "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_")),
        }
    payload = {
        "meta": {
            "version": 1,
            "generated_by": "scripts/image_rights.py --write",
            "generated_at": "2026-12-21",
            "source": "Wikimedia Commons API (extmetadata)",
            "entries": len(entries),
            "note": "逐图核对记录许可与 Commons 元数据；不下载图片，不改动原图。",
        },
        "entries": entries,
    }
    LEDGER.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def check(ledger: dict[str, Any] | None = None) -> list[str]:
    return check_with_warnings(ledger)[0]


def check_with_warnings(ledger: dict[str, Any] | None = None) -> tuple[list[str], list[str]]:
    ledger = ledger or json.loads(LEDGER.read_text(encoding="utf-8"))
    entries = ledger.get("entries", {})
    sources = registered_sources()
    errors: list[str] = []
    warnings: list[str] = []
    for title in sorted(sources):
        entry = entries.get(title)
        if not entry:
            errors.append(f"no ledger entry for {title}")
            continue
        if not entry.get("license_match"):
            errors.append(f"license mismatch for {title}: recorded {entry.get('recorded_license')!r} vs Commons {entry.get('commons_license')!r}")
        license_value = entry.get("commons_license", "")
        if FORBIDDEN.search(license_value):
            errors.append(f"non-commercial/no-derivatives license: {title} {license_value}")
        elif not normalize_license(license_value).startswith(ALLOWED_PREFIXES):
            errors.append(f"unknown license: {title} {license_value!r}")
        if not (entry.get("artist_user") or entry.get("artist")):
            if entry.get("artist_unknown_reason"):
                warnings.append(f"attribution incomplete: {title} ({entry['artist_unknown_reason']})")
            else:
                errors.append(f"no artist recorded for {title}")
    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    if args.write:
        payload = collect()
        mismatches = sum(1 for e in payload["entries"].values() if not e["license_match"])
        print(f"wrote {LEDGER.relative_to(ROOT)} ({payload['meta']['entries']} entries, {mismatches} license mismatches)")
    if args.check:
        errors, warnings = check_with_warnings()
        for warning in warnings:
            print(f"RIGHTS WARNING: {warning}", file=sys.stderr)
        if errors:
            for err in errors[:20]:
                print(f"RIGHTS: {err}", file=sys.stderr)
            return 1
        ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
        print(f"OK: {len(ledger['entries'])} images rights-verified against Commons metadata")
    if not args.write and not args.check:
        print(json.dumps(json.loads(LEDGER.read_text(encoding="utf-8"))["meta"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
