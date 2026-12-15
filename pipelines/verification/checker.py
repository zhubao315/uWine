"""Fact-checking rules applied before signal generation.

1. Source must exist in the registry; unknown source -> pending.
2. Synthetic/local source can never be "verified" and caps tier at S1.
3. Evidence must exist and be verified for any S4 claim.
4. Forbidden marketing phrases fail the record outright.
"""
from __future__ import annotations

from dataclasses import dataclass, field

FORBIDDEN_PHRASES = (
    "抄底", "套利", "投资机会", "必喝", "闭眼入", "封神", "天花板",
    "值得囤", "红酒护心", "白藜芦醇抗衰", "适量有益",
    "arbitrage opportunity", "guaranteed profit",
)

_TIER_ORDER = {"S1": 1, "S2": 2, "S3": 3, "S4": 4}


@dataclass
class VerificationResult:
    status: str
    confidence: str
    max_tier: str
    issues: list = field(default_factory=list)


def cap_tier(requested: str, maximum: str) -> str:
    return requested if _TIER_ORDER.get(requested, 1) <= _TIER_ORDER.get(maximum, 1) else maximum


def find_forbidden(text: str) -> list:
    low = text.lower()
    return [p for p in FORBIDDEN_PHRASES if p.lower() in low]


def verify_record(record, *, sources, evidence_by_id=None):
    issues: list = []
    source_id = record.get("source_id") or ""
    source = sources.get(source_id)
    if source is None:
        return VerificationResult("pending", "low", "S1", [f"unknown_source:{source_id or '(missing)'}"])

    haystack = " ".join(str(record.get(k, "")) for k in ("title", "fact", "insight", "narrative", "notes"))
    bad = find_forbidden(haystack)
    if bad:
        return VerificationResult("disputed", "low", "S1", [f"forbidden_phrase:{p}" for p in bad])

    authority = source.get("authority_level", "pending")
    status = record.get("verification_status", "pending")
    is_synthetic = source_id == "src-synthetic-sample" or str(record.get("id", "")).endswith("-example")

    if is_synthetic:
        issues.append("synthetic_sample_cannot_be_verified")
        return VerificationResult("pending", "low", "S1", issues)

    if status != "verified":
        issues.append("record_not_verified")
        return VerificationResult("pending", "low", "S2" if authority == "A" else "S1", issues)

    if authority not in ("A", "B"):
        issues.append(f"source_authority_{authority}_insufficient_for_s4")
        return VerificationResult("verified", "medium", "S2", issues)

    evidence_ids = record.get("evidence") or []
    ev_ok = bool(evidence_by_id) and all(
        (evidence_by_id.get(eid) or {}).get("verification_status") == "verified" for eid in evidence_ids
    )
    if len(evidence_ids) >= 2 and ev_ok:
        return VerificationResult("verified", "high", "S4", issues)
    issues.append("s4_requires_two_verified_evidence_items")
    return VerificationResult("verified", "medium", "S3", issues)
