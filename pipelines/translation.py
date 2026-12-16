"""Chinese translation + summary generation for collected news items.

Provider: MyMemory free MT API (no key required for low volume).
Failures are soft: untranslated items keep their original title and get a
Chinese template summary from the excerpt/entities, flagged via the
absence of title_zh — the site always labels this honestly.

Summary generation is template-based (extractive): translated title +
translated excerpt + publisher/date/entities context. No LLM calls, no
invented facts; the summary never asserts beyond the source headline.
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from typing import Any, Callable

API = "https://api.mymemory.translated.net/get"
UA = "uWine/0.0.4 (news translation; via GitHub repo)"


def mymemory_translate(text: str, *, source_lang: str = "en", timeout: float = 20.0) -> str | None:
    text = (text or "").strip()
    if not text:
        return None
    params = urllib.parse.urlencode({"q": text[:450], "langpair": f"{source_lang}|zh-CN"})
    url = f"{API}?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 fixed endpoint
            data = json.loads(resp.read().decode("utf-8"))
    except Exception:  # noqa: BLE001 - translation is best-effort, never fatal
        return None
    translated = ((data.get("responseData") or {}).get("translatedText") or "").strip()
    if not translated or str(data.get("responseStatus")) != "200":
        return None
    # MyMemory sometimes echoes the source on failure/quota exhaustion.
    if translated.lower() == text.lower():
        return None
    return translated


def make_summary(item: dict[str, Any]) -> str:
    """Template Chinese summary from (translated) title/excerpt + metadata."""
    title = item.get("title_zh") or item.get("title") or ""
    excerpt = item.get("excerpt_zh") or item.get("summary_excerpt") or ""
    publisher = item.get("publisher") or item.get("source_id") or ""
    entities = [e.get("name_zh", "") for e in item.get("entities") or [] if e.get("name_zh")]
    parts: list[str] = []
    parts.append(f"据{publisher}报道：{title}" if publisher else title)
    if excerpt and excerpt.strip().lower() not in title.lower():
        snippet = excerpt.strip()
        if len(snippet) > 170:
            snippet = snippet[:170].rstrip("。；，、 ") + "…"
        parts.append(snippet)
    tail = []
    if item.get("published_at"):
        tail.append(f"发布时间为 {item['published_at'][:10]}")
    if entities:
        tail.append("涉及" + "、".join(entities[:3]))
    if tail:
        parts.append("该条目" + "，".join(tail) + "，详情请以原文为准（待核验线索）。")
    else:
        parts.append("该条目为采集线索，详情请以原文为准（待核验）。")
    summary = "".join(parts)
    return summary[:420]


def enrich_items(
    items: list[dict[str, Any]],
    *,
    translate_fn: Callable[[str], str | None] | None = None,
) -> int:
    """Fill title_zh/excerpt_zh/summary_zh in place. Returns enriched count.

    Chinese-language items skip MT entirely. English items go through
    translate_fn (defaults to MyMemory en->zh-CN) with polite pacing.
    """
    fn = translate_fn or (lambda t: mymemory_translate(t, source_lang="en"))
    enriched = 0
    cache: dict[str, str | None] = {}

    def cached(text: str) -> str | None:
        if text not in cache:
            cache[text] = fn(text)
            time.sleep(0.35)
        return cache[text]

    for item in items:
        if item.get("title_zh") and item.get("summary_zh"):
            continue
        is_zh = (item.get("language") == "zh")
        if is_zh:
            item.setdefault("title_zh", item.get("title", ""))
            if item.get("summary_excerpt"):
                item.setdefault("excerpt_zh", item["summary_excerpt"])
        else:
            translated_title = cached(item.get("title", ""))
            if translated_title:
                item["title_zh"] = translated_title
            excerpt = item.get("summary_excerpt") or ""
            if excerpt:
                translated_excerpt = cached(excerpt)
                if translated_excerpt:
                    item["excerpt_zh"] = translated_excerpt
        item["summary_zh"] = make_summary(item)
        enriched += 1
    return enriched
