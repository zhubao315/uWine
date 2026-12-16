"""Deterministic signal generation from verified records.

Hard gates:
- Synthetic input -> S1 only, status pending.
- Price anomaly requires >=2 comparable observations (matched wine, vintage,
  market, currency, bottle size, tax/shipping flags, offer type), all verified,
  spread >20%. It yields an S3 data-anomaly candidate with a risk note.
  It NEVER yields S4 automatically and never uses investment language.
- Award/score facts never imply consumer demand.
"""
from __future__ import annotations

from collections import defaultdict

from ..runtime import stable_hash
from ..verification.checker import cap_tier, verify_record

_COMPARE_KEYS = (
    "wine_id", "vintage_id", "market", "currency", "bottle_size_ml",
    "tax_included", "shipping_included", "offer_type",
)


def comparable_price_groups(observations):
    groups = defaultdict(list)
    for obs in observations:
        key = tuple(obs.get(k) for k in _COMPARE_KEYS)
        if any(v is None for v in key):
            continue
        groups[key].append(obs)
    return {k: v for k, v in groups.items() if len(v) >= 2}


def _views(record):
    caveat = record.get("caveat") or "信号须给出证据与适用范围；相关性不等于商业机会。"
    return {
        "enthusiast": {"insight": record.get("enthusiast_insight") or record.get("fact", ""), "caveat": caveat},
        "merchant": {"insight": record.get("merchant_insight") or "评估客户需求、采购渠道与库存风险。", "caveat": caveat},
        "winery": {"insight": record.get("winery_insight") or "评估品牌传播与渠道合作机会。", "caveat": caveat},
    }


def build_candidates(records, *, sources, evidence_by_id=None):
    candidates = []
    for rec in records:
        kind = rec.get("kind") or rec.get("signal_type") or "other"
        if kind == "price_observation":
            continue
        verdict = verify_record(rec, sources=sources, evidence_by_id=evidence_by_id)
        requested = "S2" if kind in ("market_signal", "trade_signal") else "S1"
        tier = cap_tier(requested, verdict.max_tier)
        title = rec.get("title") or rec.get("fact") or "未命名信号"
        # Include the record's own stable identity when present so that two
        # distinct records sharing title/kind/time/source cannot collide
        # into one signal_id (idempotence is preserved: same record -> same id).
        fingerprint = stable_hash({
            "title": title, "kind": kind,
            "event_time": rec.get("event_time"), "source_id": rec.get("source_id"),
            "record_id": rec.get("item_id") or rec.get("record_id") or rec.get("id"),
        })
        stype = kind if (kind.endswith("_event") or kind.endswith("_signal")) else "other"
        candidates.append({
            "signal_id": f"sig-cand-{fingerprint}",
            "signal_type": stype,
            "tier": tier,
            "title": title,
            "status": verdict.status,
            "importance": rec.get("importance", "medium"),
            "event_time": rec.get("event_time", "pending"),
            "published_at": rec.get("published_at", "1970-01-01T00:00:00Z"),
            "sources": [rec["source_id"]] if rec.get("source_id") else [],
            "evidence": list(rec.get("evidence") or []),
            "confidence": {
                "level": verdict.confidence,
                "reason": "；".join(verdict.issues) or "核验通过",
            },
            "audiences": _views(rec),
            "commercial_disclosure": rec.get("commercial_disclosure"),
            "risk_note": (rec.get("risk_note") or (verdict.issues[0] if verdict.issues else None)),
            "updated_at": rec.get("published_at", "1970-01-01T00:00:00Z"),
            "sample": verdict.max_tier == "S1" and verdict.status == "pending",
        })
    return candidates


def price_anomaly_candidates(observations):
    out = []
    for key, group in comparable_price_groups(observations).items():
        if any(o.get("verification_status") != "verified" for o in group):
            continue
        prices = [float(o["price"]) for o in group]
        lo, hi = min(prices), max(prices)
        if lo <= 0 or (hi - lo) / lo <= 0.20:
            continue
        fingerprint = stable_hash({"price_group": list(key), "n": len(group)})
        spread = ((hi - lo) / lo) * 100
        out.append({
            "signal_id": f"sig-cand-price-{fingerprint}",
            "signal_type": "price_signal",
            "tier": "S3",
            "title": "可比口径下出现价格差异（数据异常，需进一步核验）",
            "status": "pending",
            "importance": "medium",
            "event_time": max(str(o.get("observed_at", ""))[:10] for o in group),
            "published_at": max(str(o.get("observed_at", "")) for o in group),
            "sources": sorted({o["source_id"] for o in group}),
            "evidence": [],
            "confidence": {"level": "medium", "reason": f"{len(group)} 条可比报价，价差 {spread:.1f}%"},
            "audiences": {
                "enthusiast": {"insight": "请在购买前核实年份、规格、含税与渠道信息。", "caveat": "低价不必然代表高性价比。"},
                "merchant": {"insight": "复核渠道报价、库存与毛利后再决策。", "caveat": "未核验，勿据此采购。"},
                "winery": {"insight": "关注渠道价格一致性与品牌传播。", "caveat": "价格观察不等于需求变化。"},
            },
            "commercial_disclosure": None,
            "risk_note": "S3 数据异常：需要进一步核验；不得表述为投资类机会。",
            "sample": False,
        })
    return out
