"""Deterministic, side-effect-free normalization."""
from __future__ import annotations

import re
import unicodedata
from datetime import datetime, timezone
from typing import Any

_WS = re.compile(r"\s+")
_ID_OK = re.compile(r"[^a-z0-9_-]+")


def normalize_text(value):
    if value is None:
        return ""
    text = unicodedata.normalize("NFKC", str(value))
    return _WS.sub(" ", text).strip()


def slugify_id(value: str) -> str:
    text = normalize_text(value).lower()
    slug = _ID_OK.sub("-", text).strip("-")
    return slug or "unnamed"


def parse_datetime(value):
    if not value:
        return None
    text = str(value).strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def normalize_record(record: dict) -> dict:
    out: dict = {}
    for key, value in record.items():
        if isinstance(value, str):
            out[key] = normalize_text(value)
        elif isinstance(value, list):
            out[key] = [normalize_text(v) if isinstance(v, str) else v for v in value]
        elif isinstance(value, dict):
            out[key] = {k: (normalize_text(v) if isinstance(v, str) else v) for k, v in value.items()}
        else:
            out[key] = value
    for id_key in ("id", "source_id", "wine_id", "winery_id", "region_id", "vintage_id", "merchant_id"):
        if isinstance(out.get(id_key), str) and out[id_key]:
            prefix = "src-" if id_key == "source_id" else ""
            val = out[id_key]
            if prefix and not val.startswith(prefix):
                val = prefix + val
            out[id_key] = slugify_id(val)
    for ts_key in ("published_at", "observed_at", "captured_at"):
        if ts_key in out and isinstance(out[ts_key], str) and "T" in out[ts_key]:
            parsed = parse_datetime(out[ts_key])
            if parsed:
                out[ts_key] = parsed
    return out
