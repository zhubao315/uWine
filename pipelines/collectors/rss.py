"""RSS/Atom collector (stdlib only).

Parses feed-provided metadata only: title, link, publication date and a
short excerpt from the feed's own description/summary field (truncated).
No article fetching, no images, no full-text copying. One failing source
never fails the whole run; errors are returned for explicit reporting.
"""
from __future__ import annotations

import html
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any

UA = "uWine/0.0.4 (daily wine intelligence; via GitHub repo)"
ATOM = "{http://www.w3.org/2005/Atom}"
MEDIA = "{http://search.yahoo.com/mrss/}"


def fetch_url(url: str, *, timeout: float = 15.0) -> bytes:
    """Fetch one feed with bounded retry (fails fast so one bad host cannot stall a batch)."""
    delay = 1.5
    last_exc: Exception | None = None
    for attempt in range(2):
        req = urllib.request.Request(
            url,
            headers={"User-Agent": UA, "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml;q=0.9, */*;q=0.5"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (configured feed URLs)
                return resp.read()
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
            last_exc = exc
            if attempt == 0:
                time.sleep(delay)
    assert last_exc is not None
    raise last_exc


def _clean(text: str | None, *, limit: int = 280) -> str:
    if not text:
        return ""
    clean = re.sub(r"<[^>]+>", " ", html.unescape(text))
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean[:limit]


def _parse_rfc822(value: str | None) -> str | None:
    if not value:
        return None
    try:
        dt = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return parse_iso(value)
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(value: str | None) -> str | None:
    if not value:
        return None
    text = value.strip()
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_feed(xml_bytes: bytes, *, source_id: str, publisher_default: str = "") -> list[dict[str, Any]]:
    """Parse RSS 2.0 or Atom bytes into normalised item dicts.

    Each item: title, url, published_at (ISO Z or None), excerpt (<=280 chars),
    publisher (feed source element if present, else publisher_default).
    Items without a title or URL are skipped.
    """
    # Real-world feeds embed HTML entities (&eacute; etc.) that strict XML
    # parsers reject; resolve named entities before parsing.
    text = xml_bytes.decode("utf-8", errors="ignore") if isinstance(xml_bytes, (bytes, bytearray)) else str(xml_bytes)
    text = re.sub(
        r"&([A-Za-z][A-Za-z0-9]+);",
        lambda m: html.unescape(m.group(0)) if m.group(1) not in {"amp", "lt", "gt", "quot", "apos"} else m.group(0),
        text,
    )
    root = ET.fromstring(text)
    items: list[dict[str, Any]] = []

    if root.tag == ATOM + "feed":
        for entry in root.findall(ATOM + "entry"):
            title = _clean(entry.findtext(ATOM + "title"), limit=300)
            link_el = entry.find(f"{ATOM}link[@rel='alternate']") or entry.find(ATOM + "link")
            url = (link_el.get("href") if link_el is not None else "") or ""
            published = entry.findtext(ATOM + "published") or entry.findtext(ATOM + "updated")
            summary = entry.findtext(ATOM + "summary") or entry.findtext(ATOM + "content")
            author = entry.findtext(f"{ATOM}author/{ATOM}name") or ""
            if title and url:
                items.append({
                    "title": title,
                    "url": url.strip(),
                    "published_at": parse_iso(published),
                    "excerpt": _clean(summary),
                    "publisher": _clean(author, limit=120) or publisher_default,
                })
        return items

    # RSS 2.0 (also tolerates RDF-ish channel/item layouts)
    for item in root.iter("item"):
        title = _clean(item.findtext("title"), limit=300)
        url = (item.findtext("link") or item.findtext("guid") or "").strip()
        published = item.findtext("pubDate") or item.findtext("date") or item.findtext(f"{{http://purl.org/dc/elements/1.1/}}date")
        description = item.findtext("description") or ""
        # Google News carries <source url="...">Publisher</source> per item.
        source_el = item.find("source")
        publisher = (source_el.text.strip() if source_el is not None and source_el.text else "") or publisher_default
        if title and url:
            items.append({
                "title": title,
                "url": url,
                "published_at": _parse_rfc822(published),
                "excerpt": _clean(description),
                "publisher": _clean(publisher, limit=120),
            })
    return items


def canonical_url(url: str) -> str:
    """Normalise for dedupe: drop tracking params/fragment, lowercase host."""
    parts = urllib.parse.urlsplit(url.strip())
    query = urllib.parse.parse_qsl(parts.query, keep_blank_values=False)
    kept = [
        (k, v) for k, v in query
        if not k.lower().startswith(("utm_", "fbclid", "gclid", "mc_eid", "ref"))
    ]
    path = parts.path.rstrip("/") or "/"
    return urllib.parse.urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, urllib.parse.urlencode(sorted(kept)), ""))
