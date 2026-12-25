"""uWine pipeline CLI: validate | run | report | collect | radar-quality.

Usage:
  python3 -m pipelines.cli validate
  python3 -m pipelines.cli run [--dry-run]
  python3 -m pipelines.cli report [--dry-run]
  python3 -m pipelines.cli collect [--dry-run] [--date YYYY-MM-DD]
  python3 -m pipelines.cli radar-quality [--fix|--check] [--json]

Dependencies: PyYAML and jsonschema (pip install pyyaml jsonschema).
No network, no API keys.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pipelines.collectors.sample import load_sample_records  # noqa: E402
from pipelines.entity_resolution.resolver import Resolver  # noqa: E402
from pipelines.normalizers.normalize import normalize_record  # noqa: E402
from pipelines.reports.weekly import render_weekly_report  # noqa: E402
from pipelines.runtime import Bookmark, run_batch  # noqa: E402
from pipelines.signals.rules import build_candidates, price_anomaly_candidates  # noqa: E402
from pipelines.verification.checker import find_forbidden  # noqa: E402


def _load_registry() -> dict:
    try:
        import yaml
    except ImportError as exc:
        raise SystemExit("PyYAML is required: pip install pyyaml jsonschema") from exc
    path = ROOT / "data" / "sources" / "registry.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))  # safe_load only
    # YAML parses unquoted dates into date objects; normalise to ISO strings for schema validation.
    import datetime as _dt

    def _stringify(obj):
        if isinstance(obj, (_dt.date, _dt.datetime)):
            return obj.isoformat()
        if isinstance(obj, dict):
            return {k: _stringify(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [_stringify(v) for v in obj]
        return obj

    data = _stringify(data)
    sources = {s["source_id"]: s for s in data.get("sources", [])}
    return {"raw": data, "by_id": sources}


def _schema(name: str):
    try:
        import jsonschema
    except ImportError as exc:
        raise SystemExit("jsonschema is required: pip install pyyaml jsonschema") from exc
    path = ROOT / "schemas" / name
    return jsonschema.validators.validator_for(json.loads(path.read_text(encoding="utf-8")))


def _validate_instance(validator_cls, schema_path: Path, instance, label: str, errors: list):
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = validator_cls(schema)
    for err in sorted(validator.iter_errors(instance), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in err.path) or "(root)"
        errors.append(f"{label}: {loc}: {err.message}")


def cmd_validate(_args) -> int:
    errors: list = []
    validator_cls = _schema("source.schema.json")

    # 1) Source registry
    reg = _load_registry()
    for src in reg["raw"].get("sources", []):
        _validate_instance(validator_cls, ROOT / "schemas" / "source.schema.json", src, f"source {src.get('source_id')}", errors)
    ids = [s.get("source_id") for s in reg["raw"].get("sources", [])]
    if len(ids) != len(set(ids)):
        errors.append("registry: duplicate source_id")

    # 2) Examples against schemas
    ex = ROOT / "data" / "examples"
    checks = [
        ("signal.schema.json", ex / "signal-example.json", "signal-example"),
        ("evidence.schema.json", ex / "evidence-example.json", "evidence-example"),
        ("price-observation.schema.json", ex / "price-observation-example.json", "price-example"),
    ]
    loaded: dict = {}
    for schema_name, path, label in checks:
        if not path.exists():
            errors.append(f"{label}: missing file")
            continue
        instance = json.loads(path.read_text(encoding="utf-8"))
        loaded[label] = instance
        _validate_instance(validator_cls, ROOT / "schemas" / schema_name, instance, label, errors)

    # 3) Governance: synthetic signals must stay pending/low, no forbidden claims
    sig = loaded.get("signal-example") or {}
    if sig.get("status") == "verified":
        errors.append("signal-example: synthetic sample must not be verified")
    if (sig.get("confidence") or {}).get("level") == "high":
        errors.append("signal-example: synthetic sample must not claim high confidence")
    blob = json.dumps(loaded, ensure_ascii=False)
    bad = find_forbidden(blob)
    # 例外：治理说明本身提到禁用词时只允许出现在风险提示语境中；样例数据中不应出现
    if bad:
        errors.append(f"examples: forbidden phrases present: {bad}")

    # 4) 12 Variables Framework structure
    var_path = ROOT / "data" / "curated" / "variables.json"
    variables = json.loads(var_path.read_text(encoding="utf-8"))
    items = variables.get("variables", [])
    if variables.get("meta", {}).get("note_count") != 12 or len(items) != 12:
        errors.append(f"variables: expected 12 variables, found {len(items)}")
    chapters = sorted(v.get("chapter") for v in items)
    if chapters != list(range(1, 13)):
        errors.append(f"variables: chapters must be 1..12, got {chapters}")
    vids = [v.get("id") for v in items]
    if len(vids) != len(set(vids)):
        errors.append("variables: duplicate variable id")
    required = ("id", "chapter", "zh", "en", "concept", "control", "definition", "plain", "source_note", "status")
    for v in items:
        for f in required:
            if not v.get(f):
                errors.append(f"variables {v.get('id')}: missing {f}")
        if v.get("status") != "sourced":
            errors.append(f"variables {v.get('id')}: status must be 'sourced'")

    # 5) Seed entities (Atlas regions/appellations + wineries)
    seed_names = sorted(p.name for p in (ROOT / "data" / "seed").glob("*.json"))
    for seed_name in seed_names:
        seed_path = ROOT / "data" / "seed" / seed_name
        if seed_path.exists():
            for ent in json.loads(seed_path.read_text(encoding="utf-8")).get("entities", []):
                _validate_instance(validator_cls, ROOT / "schemas" / "entities" / "wine-graph.schema.json", ent, f"seed {ent.get('id')}", errors)

    # 6) Curated library lane (data/content/*.json + .body.md sidecars)
    content_dir = ROOT / "data" / "content"
    if content_dir.exists():
        content_validator = _schema("content.schema.json")
        for cpath in sorted(content_dir.glob("*.json")):
            item = json.loads(cpath.read_text(encoding="utf-8"))
            cid = item.get("id", cpath.stem)
            _validate_instance(content_validator, ROOT / "schemas" / "content.schema.json", item, f"content {cid}", errors)
            # Grade discipline: A demands explicit multi-source verification; B requires an
            # official/professional source_type; C/D/E are the honest band for lecture notes,
            # community shares and OCR material.
            grade = item.get("quality_grade")
            stype = item.get("source_type")
            vnote = item.get("verification_notes") or ""
            if grade == "A" and "多源" not in vnote and "交叉核验" not in vnote:
                errors.append(f"content {cid}: grade A requires explicit multi-source verification note")
            if grade == "B" and stype not in ("official", "professional_media"):
                errors.append(f"content {cid}: grade B requires official/professional source_type, got {stype!r}")
            body_path = content_dir / f"{cid}.body.md"
            if not body_path.exists():
                errors.append(f"content {cid}: missing body sidecar {cid}.body.md")
            else:
                body = body_path.read_text(encoding="utf-8")
                # No prices, no contact info in public library bodies.
                for pat, label in (
                    (r"1[3-9]\d{9}", "CN mobile number"),
                    (r"[\w.+-]+@[\w-]+\.[\w.]+", "email address"),
                    (r"[¥￥]\s*\d", "price symbol"),
                ):
                    m = re.search(pat, body)
                    if m:
                        errors.append(f"content {cid}: forbidden pattern ({label}) in body: {m.group(0)!r}")
            # Sidecar bodies must not be empty.
            if body_path.exists() and len(body_path.read_text(encoding="utf-8").strip()) < 50:
                errors.append(f"content {cid}: body sidecar too short (<50 chars)")

    # 7) Daily intelligence output (when present)
    latest_path = ROOT / "data" / "intelligence" / "latest.json"
    if latest_path.exists():
        latest = json.loads(latest_path.read_text(encoding="utf-8"))
        for item in latest.get("items", []):
            _validate_instance(
                validator_cls,
                ROOT / "schemas" / "intelligence-item.schema.json",
                item,
                f"intel {item.get('item_id')}",
                errors,
            )
            if item.get("status") != "pending":
                errors.append(f"intel {item.get('item_id')}: collected items must stay pending")

    if errors:
        print("VALIDATION FAILED")
        for e in errors:
            print(f" - {e}")
        return 1
    print(f"OK: {len(reg['by_id'])} sources, signal/evidence/price examples, 12 variables, seed entities valid.")
    return 0


def _process_records(records):
    reg = _load_registry()
    ev_path = ROOT / "data" / "examples" / "evidence-example.json"
    evidence_by_id = {}
    if ev_path.exists():
        ev = json.loads(ev_path.read_text(encoding="utf-8"))
        evidence_by_id[ev["evidence_id"]] = ev
    resolver = Resolver()
    normalized, pending = [], []
    for rec in records:
        clean = normalize_record(rec)
        resolved, pend = resolver.resolve_record(clean)
        pending.extend(pend)
        normalized.append(resolved)
    fact_records = [r for r in normalized if r.get("kind") != "price_observation"]
    price_obs = [r for r in normalized if r.get("kind") == "price_observation"]
    candidates = build_candidates(fact_records, sources=reg["by_id"], evidence_by_id=evidence_by_id)
    candidates += price_anomaly_candidates(price_obs)
    return candidates, pending


def cmd_run(args) -> int:
    records = load_sample_records(ROOT / "data" / "raw")
    if not records:
        print("No raw records found in data/raw/. Nothing to do.")
        return 0
    bookmark_path = ROOT / "pipelines" / "state" / "bookmark.json"
    bookmark = Bookmark.load(bookmark_path) if not args.dry_run else Bookmark()

    def processor(batch):
        cands, _pending = _process_records(batch)
        return cands

    summary = run_batch(
        records,
        bookmark=bookmark,
        bookmark_path=bookmark_path,
        id_field="signal_id",
        processor=processor,
        commit=not args.dry_run,
    )
    all_candidates, pending = _process_records(records)
    print(json.dumps({**summary, "candidates_total": len(all_candidates), "pending_entities": pending}, ensure_ascii=False, indent=2))
    if args.dry_run:
        print("(dry-run: no files written, bookmark not advanced)")
        print(json.dumps(all_candidates, ensure_ascii=False, indent=2))
    else:
        out = ROOT / "data" / "candidates" / "signals.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(all_candidates, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {out.relative_to(ROOT)}")
    return 0


def cmd_collect(args) -> int:
    from pipelines.intelligence import collect
    from pipelines.intelligence_grading import grade_all_items, generate_daily_digest
    from pipelines.intelligence_verification import verify_all_items, generate_verification_report
    from pipelines.intelligence_trends import load_recent_items, generate_trend_report

    reg = _load_registry()
    result = collect(reg["by_id"], dry_run=args.dry_run, today=args.date)
    
    # Grade and verify items if not dry-run and we have items
    graded_count = 0
    verified_count = 0
    digest_path = None
    verification_report_path = None
    trend_report_path = None
    
    if not args.dry_run and result.get("items"):
        # Verify first
        verified_items = verify_all_items(result["items"])
        
        # Then grade
        graded_items = grade_all_items(verified_items)
        
        # Write graded version
        graded_path = ROOT / "data" / "intelligence" / "graded-latest.json"
        graded_path.write_text(
            json.dumps(graded_items, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8"
        )
        graded_count = len(graded_items)
        verified_count = len(verified_items)
        
        # Generate daily digest
        digest = generate_daily_digest(graded_items, top_n=10)
        digest_path = ROOT / "data" / "intelligence" / "daily-digest.json"
        digest_path.write_text(
            json.dumps(digest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8"
        )
        
        # Generate verification report
        verification_report = generate_verification_report(verified_items)
        verification_report_path = ROOT / "data" / "intelligence" / "verification-report.json"
        verification_report_path.write_text(
            json.dumps(verification_report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8"
        )
        
        # Generate trend report (last 7 days)
        recent_items = load_recent_items(days=7)
        trend_report = generate_trend_report(recent_items, days=7)
        trend_report_path = ROOT / "data" / "intelligence" / "trend-report.json"
        trend_report_path.write_text(
            json.dumps(trend_report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8"
        )

    # Keep every derived report in sync with the collected window. A stale
    # governance/quality/relation report previously caused CI to reject the
    # entire run (test_relations_r32.test_committed_report_is_current).
    if not args.dry_run:
        import subprocess
        for cmd in (
            [sys.executable, str(ROOT / "scripts" / "governance_check.py"), "--write"],
            [sys.executable, str(ROOT / "pipelines" / "relation_report.py"), "--write"],
        ):
            subprocess.run(cmd, check=True)

    print(json.dumps(
        {
            "date": result["date"],
            "new_items": result["new_items"],
            "graded_items": graded_count,
            "verified_items": verified_count,
            "dry_run": result["dry_run"],
            "sources": [
                {"source_id": s["source_id"], "ok": s["ok"], "fetched": s["fetched"], "kept": s["kept"], "error": s["error"]}
                for s in result["sources"]
            ],
        },
        ensure_ascii=False,
        indent=2,
    ))
    if args.dry_run:
        for item in result["items"][:10]:
            print(f"- [{item['source_id']}] {item['title']} ({item['published_at']})")
    elif graded_count > 0:
        print(f"\n✅ Verified {verified_count} items → {graded_path.relative_to(ROOT)}")
        print(f"📊 Graded {graded_count} items → {graded_path.relative_to(ROOT)}")
        print(f"📰 Daily digest → {digest_path.relative_to(ROOT)}")
        print(f"🔍 Verification report → {verification_report_path.relative_to(ROOT)}")
        print(f"📈 Trend report → {trend_report_path.relative_to(ROOT)}")
    return 0


def cmd_report(args) -> int:
    cand_path = ROOT / "data" / "candidates" / "signals.json"
    if cand_path.exists():
        signals = json.loads(cand_path.read_text(encoding="utf-8"))
    else:
        ex = ROOT / "data" / "examples" / "signal-example.json"
        signals = [json.loads(ex.read_text(encoding="utf-8"))] if ex.exists() else []
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    text = render_weekly_report(signals, generated_at=now)
    if args.dry_run:
        print(text)
    else:
        out = ROOT / "docs" / "radar" / "weekly-sample-report.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"Wrote {out.relative_to(ROOT)} ({len(signals)} signals)")
    return 0


def cmd_radar_quality(args) -> int:
    """Inspect (and optionally clean) collected intelligence quality.

    - default: recompute data/intelligence/quality-report.json + docs/radar/quality-report.md
    - --fix: remove stale/duplicate leads from stored archives, regenerate
      derived reports, then write the quality report with a cleanup record
    - --check: recompute only; exit 1 when any quality gate fails
    """
    from pipelines.radar_quality import (
        INTEL_DIR,
        build_quality_report,
        clean_intelligence,
        read_cleanup_log,
        write_quality_report,
    )

    if args.fix:
        previous_cleanup = read_cleanup_log()
        cleanup = clean_intelligence()
        latest_path = INTEL_DIR / "latest.json"
        data = json.loads(latest_path.read_text(encoding="utf-8"))
        items = data.get("items") or []
        # Keep derived reports in sync with the cleaned latest window.
        from pipelines.intelligence_grading import grade_all_items, generate_daily_digest
        from pipelines.intelligence_trends import generate_trend_report, load_recent_items
        from pipelines.intelligence_verification import generate_verification_report, verify_all_items

        verified = verify_all_items(items)
        graded = grade_all_items(verified)
        (INTEL_DIR / "graded-latest.json").write_text(
            json.dumps(graded, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (INTEL_DIR / "daily-digest.json").write_text(
            json.dumps(generate_daily_digest(graded, top_n=10), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        (INTEL_DIR / "verification-report.json").write_text(
            json.dumps(generate_verification_report(verified), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        (INTEL_DIR / "trend-report.json").write_text(
            json.dumps(generate_trend_report(load_recent_items(days=7), days=7), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        changed = bool(cleanup.get("files_touched")) or any(
            cleanup.get(k, 0) for k in ("removed_stale", "removed_invalid_date", "removed_duplicates")
        )
        # A no-op re-run must not erase the record of the previous cleanup.
        recorded_cleanup = cleanup if changed else (previous_cleanup or cleanup)
        report = build_quality_report(
            items,
            latest_generated_at=data.get("generated_at"),
            window_days=int(data.get("window_days") or 7),
            cleanup=recorded_cleanup,
        )
        write_quality_report(report)
    elif args.check:
        latest_path = INTEL_DIR / "latest.json"
        data = json.loads(latest_path.read_text(encoding="utf-8"))
        report = build_quality_report(
            data.get("items") or [],
            latest_generated_at=data.get("generated_at"),
            window_days=int(data.get("window_days") or 7),
            cleanup=read_cleanup_log(),
        )
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            print(json.dumps({"passed": report["passed"], "checks": report["checks"],
                              "totals": report["totals"]}, ensure_ascii=False, indent=2))
        return 0 if report["passed"] else 1
    else:
        from pipelines.radar_quality import write_report_for_latest
        report = write_report_for_latest()

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(json.dumps({
            "passed": report["passed"],
            "checks": report["checks"],
            "totals": report["totals"],
            "dates": {k: report["dates"][k] for k in ("valid", "missing", "invalid", "future", "outside_window")},
            "duplicates": {k: report["duplicates"][k] for k in ("group_count", "url_groups", "title_groups", "near_title_groups")},
            "summaries": {k: report["summaries"][k] for k in ("complete", "incomplete", "completion_rate")},
            "report": "data/intelligence/quality-report.json + docs/radar/quality-report.md",
        }, ensure_ascii=False, indent=2))
        if report.get("cleanup"):
            c = report["cleanup"]
            print(f"cleanup: stale={c['removed_stale']} invalid_date={c['removed_invalid_date']} "
                  f"duplicates={c['removed_duplicates']} files={len(c['files_touched'])}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="uwine-pipeline", description="uWine intelligence pipeline")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate", help="validate data against schemas and governance rules")
    p_run = sub.add_parser("run", help="process raw sample records into candidate signals")
    p_run.add_argument("--dry-run", action="store_true")
    p_rep = sub.add_parser("report", help="render the weekly Radar sample report")
    p_rep.add_argument("--dry-run", action="store_true")
    p_col = sub.add_parser("collect", help="collect daily intelligence from configured RSS sources")
    p_col.add_argument("--dry-run", action="store_true")
    p_col.add_argument("--date", default=None, help="archive date YYYY-MM-DD (default: today UTC)")
    p_rq = sub.add_parser("radar-quality", help="inspect / clean collected intelligence quality (dedupe, dates, summaries)")
    p_rq.add_argument("--fix", action="store_true", help="remove stale/invalid/duplicate leads from stored archives")
    p_rq.add_argument("--check", action="store_true", help="recompute only; exit 1 when a quality gate fails")
    p_rq.add_argument("--json", action="store_true", help="print the full JSON report")
    args = parser.parse_args(argv)
    if args.command == "validate":
        return cmd_validate(args)
    if args.command == "run":
        return cmd_run(args)
    if args.command == "report":
        return cmd_report(args)
    if args.command == "collect":
        return cmd_collect(args)
    if args.command == "radar-quality":
        return cmd_radar_quality(args)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
