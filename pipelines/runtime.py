"""Idempotent runtime with bookmark, retry, alert and second integrity check.

Contract (distilled from the uLife timed-agent eight-step protocol):
- read incrementally from a bookmark cursor, never re-scans silently
- failures are explicit: a failed run must NOT advance the bookmark
- deterministic IDs -> re-runs are idempotent
- output is integrity-checked a second time before state is committed
- receipt is written before the bookmark advances
"""
from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable, TypeVar

T = TypeVar("T")


def stable_hash(payload: Any) -> str:
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


@dataclass
class Bookmark:
    cursor: int = 0
    processed_ids: list = field(default_factory=list)
    last_run_at: str | None = None
    failure_count: int = 0

    @classmethod
    def load(cls, path: Path) -> "Bookmark":
        if not path.exists():
            return cls()
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls(
            cursor=int(data.get("cursor", 0)),
            processed_ids=list(data.get("processed_ids", [])),
            last_run_at=data.get("last_run_at"),
            failure_count=int(data.get("failure_count", 0)),
        )

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.__dict__, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def with_retry(fn: Callable[[], T], *, attempts: int = 3, delay: float = 0.1) -> T:
    """Retry; raise the last error explicitly (never swallow)."""
    if attempts < 1:
        raise ValueError("attempts must be >= 1")
    last: BaseException | None = None
    for i in range(attempts):
        try:
            return fn()
        except BaseException as exc:
            last = exc
            if i < attempts - 1:
                time.sleep(delay * (2**i))
    assert last is not None
    raise last


def integrity_check(records: Iterable[dict], id_field: str) -> dict:
    """Second-pass check: unique IDs, required ID present, serialisable."""
    ids: list = []
    seen: set = set()
    duplicates: list = []
    missing: list = []
    for idx, rec in enumerate(records):
        rid = rec.get(id_field)
        if not rid:
            missing.append(idx)
            continue
        if rid in seen:
            duplicates.append(str(rid))
        seen.add(rid)
        ids.append(str(rid))
        json.dumps(rec, ensure_ascii=False)
    return {
        "count": len(ids),
        "unique": len(seen),
        "duplicates": sorted(set(duplicates)),
        "missing_id_indexes": missing,
        "ok": bool(ids) and not duplicates and not missing,
    }


def run_batch(records, *, bookmark, bookmark_path, id_field, processor, max_records=500, commit=True):
    """Process records after the bookmark cursor.

    Bookmark advances ONLY after processor + integrity check succeed and,
    for real runs, after a receipt file is written. On failure the bookmark
    file is left untouched (explicit alert via raised exception).
    """
    if max_records < 1:
        raise ValueError("max_records must be >= 1")
    pending = records[bookmark.cursor : bookmark.cursor + max_records]
    if not pending:
        return {"processed": 0, "committed": False, "reason": "nothing_new", "cursor": bookmark.cursor}

    def _work():
        out = processor(pending)
        check = integrity_check(out, id_field)
        if not check["ok"]:
            raise ValueError(f"integrity check failed: {check}")
        return out

    try:
        result = with_retry(_work)
    except BaseException:
        bookmark.failure_count += 1
        raise

    report = {
        "processed": len(pending),
        "output": len(result),
        "committed": False,
        "cursor_before": bookmark.cursor,
        "cursor_after": bookmark.cursor + len(pending),
    }
    if commit:
        receipt_path = bookmark_path.with_suffix(".receipt.json")
        receipt_path.parent.mkdir(parents=True, exist_ok=True)
        receipt_path.write_text(
            json.dumps({**report, "ids": [r.get(id_field) for r in result]}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        bookmark.cursor = bookmark.cursor + len(pending)
        bookmark.processed_ids = sorted(set(bookmark.processed_ids) | {str(r.get(id_field)) for r in result})
        bookmark.failure_count = 0
        bookmark.save(bookmark_path)
        report["committed"] = True
    return report
