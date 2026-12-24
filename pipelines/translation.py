"""Enhanced Chinese translation + professional analysis for collected news items.

Provider: MyMemory free MT API (no key required for low volume).
Failures are soft: untranslated items keep their original title and get a
Chinese template summary from the excerpt/entities, flagged via the
absence of title_zh — the site always labels this honestly.

Enhanced summary generation includes:
- Content summary (from translated title + excerpt)
- uWine professional analysis (context, significance, key takeaways)
- Structured insights based on metadata and entity analysis

No LLM calls, no invented facts; the analysis is template-based extractive
intelligence that contextualizes the news within wine industry knowledge.
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Callable

API = "https://api.mymemory.translated.net/get"
UA = "uWine/0.0.4 (news translation; via GitHub repo)"

# Source credibility for analysis context
SOURCE_CONTEXT = {
    "src-decanter": "国际权威葡萄酒媒体，以盲品评分和深度产区报道著称",
    "src-jancis-robinson": "葡萄酒大师（MW）意见领袖，评论以严谨和专业见长",
    "src-winefolly": "葡萄酒教育平台，内容面向爱好者和初学者",
    "src-oiv": "国际葡萄与葡萄酒组织官方发布，代表行业政策方向",
    "src-google-news-ningxia": "宁夏产区新闻聚合，反映中国贺兰山东麓动态",
    "src-google-news-china-wine": "中国葡萄酒行业新闻源",
}

# Entity type analysis templates
ENTITY_ANALYSIS = {
    "region": "产区动态",
    "country": "国家级市场趋势",
    "grape": "品种相关进展",
    "winery": "酒庄层面新闻",
    "appellation": "法定产区制度变化",
}


def mymemory_translate(text: str, *, source_lang: str = "en", timeout: float = 20.0) -> str | None:
    """Translate text using MyMemory API."""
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


def _analyze_entity_types(entities: list[dict[str, Any]]) -> dict[str, int]:
    """Count entity types for analysis context."""
    type_counts: dict[str, int] = {}
    for ent in entities:
        ent_id = ent.get("id", "")
        if ent_id.startswith("region-"):
            etype = "region"
        elif ent_id.startswith("country-"):
            etype = "country"
        elif ent_id.startswith("grape-"):
            etype = "grape"
        elif ent_id.startswith("winery-"):
            etype = "winery"
        else:
            etype = "other"
        type_counts[etype] = type_counts.get(etype, 0) + 1
    return type_counts


def _generate_uwine_analysis(item: dict[str, Any]) -> str:
    """Generate professional analysis based on metadata and entities."""
    analysis_parts = []
    
    # Source context
    source_id = item.get("source_id", "")
    source_context = SOURCE_CONTEXT.get(source_id)
    if source_context:
        analysis_parts.append(f"来源背景：{source_context}。")
    elif source_id.startswith("src-gnews-"):
        analysis_parts.append("来源背景：定向主题新闻线索，属于发现层信息，引用前需核对原始报道。")
    elif item.get("publisher"):
        analysis_parts.append(f"来源背景：{item['publisher']} 发布的行业报道线索，引用前需核对原文。")
    
    # Entity-based analysis
    entities = item.get("entities", [])
    if entities:
        entity_names = [e.get("name_zh", "") for e in entities[:3] if e.get("name_zh")]
        type_counts = _analyze_entity_types(entities)
        
        if "region" in type_counts or "appellation" in type_counts:
            analysis_parts.append(f"涉及产区：{', '.join(entity_names)}。建议关注该产区的最新法规和市场动态。")
        elif "country" in type_counts:
            analysis_parts.append(f"涉及国家：{', '.join(entity_names)}。这可能反映国家级市场趋势或政策变化。")
        elif "grape" in type_counts:
            analysis_parts.append(f"涉及品种：{', '.join(entity_names)}。品种层面的进展可能影响多个产区。")
    
    # Recency context
    published_at = item.get("published_at", "")
    if published_at:
        from datetime import datetime, timezone
        try:
            pub_dt = datetime.fromisoformat(published_at.replace("Z", "+00:00"))
            now = datetime.now(timezone.utc)
            age_days = (now - pub_dt).days
            
            if age_days <= 1:
                analysis_parts.append("时效性：今日发布，建议优先关注。")
            elif age_days <= 7:
                analysis_parts.append(f"时效性：{age_days} 天内发布，仍具参考价值。")
        except Exception:
            pass
    
    # Content type inference (basic)
    title = item.get("title", "").lower()
    if any(kw in title for kw in ["report", "研究", "survey", "数据"]):
        analysis_parts.append("内容类型：研究报告或数据分析，适合深度阅读。")
    elif any(kw in title for kw in ["guide", "指南", "how to", "如何"]):
        analysis_parts.append("内容类型：实用指南，适合操作参考。")
    elif any(kw in title for kw in ["interview", "问答", "专访"]):
        analysis_parts.append("内容类型：人物访谈或问答，提供行业视角。")
    
    if not analysis_parts:
        analysis_parts.append("本条目为行业新闻线索，建议结合原文了解更多细节。")
    
    return " ".join(analysis_parts)


def make_summary(item: dict[str, Any]) -> str:
    """Enhanced Chinese summary with uWine professional analysis."""
    title = item.get("title_zh") or item.get("title") or ""
    excerpt = item.get("excerpt_zh") or item.get("summary_excerpt") or ""
    publisher = item.get("publisher") or item.get("source_id") or ""
    
    # Part 1: Content summary (bounded so both sections always fit schema max 450)
    head = f"【内容摘要】据{publisher}报道：{title}" if publisher else f"【内容摘要】{title}"
    head = head[:150].rstrip("。；，、 ") + "…" if len(head) > 150 else head
    parts = [head]

    if excerpt and excerpt.strip().lower() not in title.lower():
        snippet = excerpt.strip()
        if len(snippet) > 120:
            snippet = snippet[:120].rstrip("。；，、 ") + "…"
        parts.append(snippet)

    # Metadata context
    tail = []
    if item.get("published_at"):
        tail.append(f"发布时间 {item['published_at'][:10]}")
    entities = [e.get("name_zh", "") for e in item.get("entities") or [] if e.get("name_zh")]
    if entities:
        tail.append("涉及 " + "、".join(entities[:3]))
    if tail:
        parts.append("（" + " · ".join(tail) + "）")

    part1 = "\n".join(parts)[:250].rstrip()

    # Part 2: uWine professional analysis
    uwine_analysis = _generate_uwine_analysis(item)
    part2 = ("【uWine 专业分析】" + uwine_analysis)[:196].rstrip()
    return f"{part1}\n\n{part2}"


def enrich_items(
    items: list[dict[str, Any]],
    *,
    translate_fn: Callable[[str], str | None] | None = None,
) -> int:
    """Fill title_zh/excerpt_zh/summary_zh in place. Returns enriched count.

    Chinese-language items skip MT entirely. English items go through
    translate_fn (defaults to MyMemory en->zh-CN) with polite pacing.
    """
    default_fn = translate_fn is None
    fn = translate_fn or (lambda t: mymemory_translate(t, source_lang="en"))
    enriched = 0

    # Collect unique strings needing MT, then translate concurrently so a
    # 500-item batch does not take minutes of serial network latency.
    pending_texts: set[str] = set()
    for item in items:
        if item.get("title_zh") and item.get("summary_zh"):
            continue
        if item.get("language") == "zh":
            continue
        for key in ("title", "summary_excerpt"):
            text = (item.get(key) or "").strip()
            if text and not (item.get("title_zh") if key == "title" else item.get("excerpt_zh")):
                pending_texts.add(text[:450])

    def safe_translate(text: str) -> str | None:
        try:
            result = fn(text)
        except Exception:  # noqa: BLE001 - MT is best-effort, never fatal
            return None
        if default_fn:
            time.sleep(0.05)
        return result

    cache: dict[str, str | None] = {}
    if pending_texts:
        workers = 8 if default_fn else 1
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for text, result in zip(sorted(pending_texts), pool.map(safe_translate, sorted(pending_texts))):
                cache[text] = result

    for item in items:
        if item.get("title_zh") and item.get("summary_zh"):
            continue
        is_zh = (item.get("language") == "zh")
        if is_zh:
            item.setdefault("title_zh", item.get("title", ""))
            if item.get("summary_excerpt"):
                item.setdefault("excerpt_zh", item["summary_excerpt"])
        else:
            translated_title = cache.get((item.get("title") or "").strip()[:450])
            # MT is best-effort and free-tier quota is finite at 100x volume.
            # When unavailable, keep the original title as title_zh (the site
            # hides the "原文标题" line when they are identical); never invent
            # a translation.
            item["title_zh"] = translated_title or item.get("title", "")
            translated_excerpt = cache.get((item.get("summary_excerpt") or "").strip()[:450])
            if translated_excerpt:
                item["excerpt_zh"] = translated_excerpt

        # Generate enhanced summary with uWine analysis
        item["summary_zh"] = make_summary(item)
        enriched += 1

    return enriched
