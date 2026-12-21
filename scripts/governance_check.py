"""Data governance audit (R36, 2026-12-21).

Four checks over the real repository data:

1. Schema registry: every schema file is registered, parses as JSON Schema,
   carries a semantic version and the registry is internally consistent.
2. Data dictionary: top-level fields of every registered schema, generated
   from the schema itself (never hand-maintained).
3. Source & license registry: every source has a known license status and an
   explicit allowed-use list; every source id referenced by seed/content data
   is registered.
4. Fact / inference layering: enum vocabularies are closed, coordinates always
   declare their source, verified entities always cite sources, knowledge data
   points declare provenance, and no private contact details leak into data.

Usage:
    python3 scripts/governance_check.py             # print summary JSON
    python3 scripts/governance_check.py --write     # regenerate docs/governance/GOVERNANCE_REPORT.md
    python3 scripts/governance_check.py --check     # exit 1 on any governance error or stale report
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas"
SCHEMA_REGISTRY = ROOT / "docs" / "governance" / "schema-registry.json"
REGISTRY = ROOT / "data" / "sources" / "registry.yaml"
REPORT_PATH = ROOT / "docs" / "governance" / "GOVERNANCE_REPORT.md"

SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_HINT = re.compile(r"(手机|电话|微信|whatsapp)\s*[：:]\s*[+＋]?[\d\s-]{6,}", re.I)

ALLOWED = {
    "license_status": {"open", "restricted", "licensed", "pending"},
    "verification_status": {"verified", "pending", "disputed", "retracted"},
    "review_status": {"basic", "research", "case_study", "pending_verification"},
    "quality_grade": {"A", "B", "C", "D"},
    "provenance": {"cited", "institution", "unverified"},
    "allowed_use": {"fact", "summary", "link", "price_observation"},
}


def load_schema_registry() -> dict[str, Any]:
    return json.loads(SCHEMA_REGISTRY.read_text(encoding="utf-8"))


def load_sources() -> list[dict[str, Any]]:
    import datetime as dt

    import yaml

    data = yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))

    # YAML turns unquoted dates into date/datetime objects; the registry schema
    # (and every consumer) expects ISO strings.
    def stringify(obj: Any) -> Any:
        if isinstance(obj, (dt.date, dt.datetime)):
            return obj.isoformat()
        if isinstance(obj, dict):
            return {k: stringify(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [stringify(v) for v in obj]
        return obj

    return stringify(data.get("sources", []))


def load_seed_entities() -> list[dict[str, Any]]:
    entities: list[dict[str, Any]] = []
    for path in sorted((ROOT / "data" / "seed").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            entities.extend(data.get("entities", []) or [])
    return entities


def load_content_items() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for path in sorted((ROOT / "data" / "content").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            items.append(data)
    return items


def load_knowledge() -> list[dict[str, Any]]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "data" / "seed" / "knowledge").glob("*.json"))]


def _validator(schema: dict[str, Any]):
    import jsonschema

    return jsonschema.validators.validator_for(schema)(schema)


def _errors_of(schema: dict[str, Any], instance: Any, label: str) -> list[str]:
    out = []
    for err in sorted(_validator(schema).iter_errors(instance), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in err.path) or "(root)"
        out.append(f"{label}: {loc}: {err.message}")
    return out


def schema_audit() -> dict[str, Any]:
    import jsonschema

    registry = load_schema_registry()
    errors: list[str] = []
    rows: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    seen_paths: set[str] = set()
    for entry in registry.get("schemas", []):
        path = ROOT / entry["path"]
        if entry["id"] in seen_ids:
            errors.append(f"schema registry: duplicate id {entry['id']}")
        if entry["path"] in seen_paths:
            errors.append(f"schema registry: duplicate path {entry['path']}")
        seen_ids.add(entry["id"])
        seen_paths.add(entry["path"])
        if not path.exists():
            errors.append(f"schema registry: missing file {entry['path']}")
            continue
        if not SEMVER.match(entry.get("version", "")):
            errors.append(f"schema registry: bad version for {entry['id']}: {entry.get('version')}")
        try:
            schema = json.loads(path.read_text(encoding="utf-8"))
            jsonschema.validators.validator_for(schema).check_schema(schema)
        except Exception as exc:  # noqa: BLE001 - report any schema problem as data
            errors.append(f"schema {entry['id']}: {exc}")
            continue
        rows.append(
            {
                "id": entry["id"],
                "path": entry["path"],
                "version": entry["version"],
                "status": entry.get("status", ""),
                "title": schema.get("title", ""),
                "consumer": entry.get("consumer", ""),
            }
        )
    unregistered = sorted(
        str(p.relative_to(ROOT)) for p in SCHEMA_DIR.rglob("*.json") if str(p.relative_to(ROOT)) not in seen_paths
    )
    for path in unregistered:
        errors.append(f"schema registry: unregistered schema {path}")
    return {"rows": rows, "errors": errors, "registry_version": registry.get("version")}


def instance_audit() -> dict[str, Any]:
    errors: list[str] = []
    checked: Counter[str] = Counter()
    sources = load_sources()
    source_schema = json.loads((SCHEMA_DIR / "source.schema.json").read_text(encoding="utf-8"))
    for src in sources:
        errors += _errors_of(source_schema, src, f"source {src.get('source_id')}")
        checked["sources"] += 1

    content_schema = json.loads((SCHEMA_DIR / "content.schema.json").read_text(encoding="utf-8"))
    for item in load_content_items():
        errors += _errors_of(content_schema, item, f"content {item.get('id')}")
        checked["content"] += 1

    knowledge_schema = json.loads((SCHEMA_DIR / "knowledge-article.json").read_text(encoding="utf-8"))
    for article in load_knowledge():
        errors += _errors_of(knowledge_schema, article, f"knowledge {article.get('id')}")
        checked["knowledge"] += 1

    latest = ROOT / "data" / "intelligence" / "latest.json"
    intel_schema = json.loads((SCHEMA_DIR / "intelligence-item.schema.json").read_text(encoding="utf-8"))
    if latest.exists():
        for item in json.loads(latest.read_text(encoding="utf-8")).get("items", []):
            errors += _errors_of(intel_schema, item, f"intel {item.get('item_id')}")
            checked["intel"] += 1
    return {"checked": dict(checked), "errors": errors}


def source_audit() -> dict[str, Any]:
    errors: list[str] = []
    sources = load_sources()
    ids = {s.get("source_id") for s in sources}
    rows = []
    for src in sources:
        sid = src.get("source_id")
        license_status = src.get("license_status")
        uses = src.get("allowed_use") or []
        if license_status not in ALLOWED["license_status"]:
            errors.append(f"source {sid}: unknown license_status {license_status!r}")
        if not uses:
            errors.append(f"source {sid}: allowed_use is empty")
        for use in uses:
            if use not in ALLOWED["allowed_use"]:
                errors.append(f"source {sid}: unknown allowed_use {use!r}")
        rows.append(
            {
                "source_id": sid,
                "name": src.get("name", ""),
                "type": src.get("type", ""),
                "authority": src.get("authority_level", ""),
                "license": license_status,
                "allowed_use": ", ".join(uses),
            }
        )
    referenced: set[str] = set()
    for entity in load_seed_entities():
        referenced.update(entity.get("source_ids") or [])
    for item in load_content_items():
        referenced.update(item.get("source_ids") or [])
    for sid in sorted(referenced - ids):
        errors.append(f"referenced source not in registry: {sid}")
    return {"rows": rows, "referenced": len(referenced), "registered": len(ids), "errors": errors}


def feature_matrix_audit() -> dict[str, Any]:
    """Audit docs/product/feature-status.yaml for honest, well-formed claims."""
    import yaml

    path = ROOT / "docs" / "product" / "feature-status.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    module_statuses = {"live", "partial", "placeholder", "planned", "deprecated"}
    feature_statuses = {
        "completed", "in-progress", "broken", "planned", "deprecated",
        "not-planned", "local-rules-only", "not-configured",
    }
    errors: list[str] = []
    ids: list[str] = []
    status_counts: Counter[str] = Counter()
    verified = 0
    modules = dict(data.get("modules") or {})
    # Cross-cutting groups only carry features; the generator wraps them with
    # the same module defaults, so audit the wrapped shape.
    for group, block in (data.get("cross_cutting") or {}).items():
        modules[f"cross_{group}"] = {
            "status": "live",
            "maturity": 7.0,
            "features": block.get("features", []),
        }
    for module_id, module in modules.items():
        if module.get("status") not in module_statuses:
            errors.append(f"feature matrix {module_id}: unknown module status {module.get('status')!r}")
        maturity = module.get("maturity")
        if not isinstance(maturity, (int, float)) or not 0 <= maturity <= 10:
            errors.append(f"feature matrix {module_id}: maturity out of range {maturity!r}")
        for feature in module.get("features") or []:
            fid = feature.get("id")
            ids.append(fid)
            status = feature.get("status")
            status_counts[status] += 1
            for key in ("id", "name", "status", "verified", "limitations", "next_steps"):
                if key not in feature:
                    errors.append(f"feature matrix {fid}: missing {key}")
            if status not in feature_statuses:
                errors.append(f"feature matrix {fid}: unknown status {status!r}")
            if not isinstance(feature.get("verified"), bool):
                errors.append(f"feature matrix {fid}: verified must be boolean")
            if feature.get("verified") and status not in {"completed", "local-rules-only"}:
                errors.append(f"feature matrix {fid}: verified=true but status={status!r}")
            if status == "planned":
                if feature.get("verified"):
                    errors.append(f"feature matrix {fid}: planned feature must not be verified")
                if not feature.get("next_steps"):
                    errors.append(f"feature matrix {fid}: planned feature needs next_steps")
            if status in {"broken", "deprecated"} and not feature.get("limitations"):
                errors.append(f"feature matrix {fid}: {status} feature needs limitations")
            if feature.get("verified"):
                verified += 1
    dupes = sorted({x for x in ids if ids.count(x) > 1})
    if dupes:
        errors.append(f"feature matrix: duplicate feature ids {dupes}")
    return {
        "modules": len(modules),
        "features": len(ids),
        "verified": verified,
        "status_counts": dict(sorted(status_counts.items())),
        "errors": errors,
    }


def layering_audit() -> dict[str, Any]:
    errors: list[str] = []
    stats: Counter[str] = Counter()
    entities = load_seed_entities()
    for entity in entities:
        eid = entity.get("id")
        vstatus = entity.get("verification_status")
        lstatus = entity.get("license_status")
        if vstatus not in ALLOWED["verification_status"]:
            errors.append(f"entity {eid}: unknown verification_status {vstatus!r}")
        if lstatus not in ALLOWED["license_status"]:
            errors.append(f"entity {eid}: unknown license_status {lstatus!r}")
        if vstatus == "verified" and not (entity.get("source_ids") or []):
            errors.append(f"entity {eid}: verified without source_ids")
        centroid = (entity.get("attributes") or {}).get("centroid")
        centroid_source = (entity.get("attributes") or {}).get("centroid_source")
        if centroid:
            stats["entities_with_centroid"] += 1
            if not centroid_source:
                errors.append(f"entity {eid}: centroid without centroid_source")
            elif str(centroid_source).startswith("manual-approx"):
                stats["manual_approx_centroid"] += 1
            if vstatus == "verified" and str(centroid_source or "").startswith("manual-approx"):
                stats["verified_but_approx_centroid"] += 1
        stats[f"entity_{vstatus}"] += 1

    for article in load_knowledge():
        aid = article.get("id")
        if article.get("review_status") not in ALLOWED["review_status"]:
            errors.append(f"knowledge {aid}: unknown review_status {article.get('review_status')!r}")
        for point in article.get("data_points") or []:
            prov = point.get("provenance")
            if prov not in ALLOWED["provenance"]:
                errors.append(f"knowledge {aid}: data point without valid provenance: {point.get('metric')!r} -> {prov!r}")
            stats[f"datapoint_{prov}"] += 1

    for item in load_content_items():
        cid = item.get("id")
        if item.get("quality_grade") not in ALLOWED["quality_grade"]:
            errors.append(f"content {cid}: unknown quality_grade {item.get('quality_grade')!r}")
        if item.get("license_status") not in ALLOWED["license_status"]:
            errors.append(f"content {cid}: unknown license_status {item.get('license_status')!r}")

    contacts: list[str] = []
    for path in list((ROOT / "data" / "seed").rglob("*.json")) + list((ROOT / "data" / "content").rglob("*.json")):
        text = path.read_text(encoding="utf-8")
        for match in EMAIL.findall(text):
            contacts.append(f"{path.relative_to(ROOT)}: email {match}")
        for match in PHONE_HINT.findall(text):
            contacts.append(f"{path.relative_to(ROOT)}: phone-like {match[0]}")
    errors += [f"private contact detail: {c}" for c in contacts]

    return {"stats": dict(stats), "errors": errors, "contact_hits": contacts}


def data_dictionary(schema_audit_result: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for row in schema_audit_result["rows"]:
        schema = json.loads((ROOT / row["path"]).read_text(encoding="utf-8"))
        props = schema.get("properties") or {}
        fields = []
        for name, spec in props.items():
            if not isinstance(spec, dict):
                continue
            typ = spec.get("type")
            if isinstance(typ, list):
                typ = " | ".join(str(t) for t in typ)
            fields.append(
                {
                    "name": name,
                    "type": typ or ("$ref" if "$ref" in spec else ""),
                    "required": name in (schema.get("required") or []),
                    "description": spec.get("description", ""),
                }
            )
        out.append({"id": row["id"], "version": row["version"], "fields": fields})
    return out


def collect() -> dict[str, Any]:
    schemas = schema_audit()
    instances = instance_audit()
    sources = source_audit()
    layering = layering_audit()
    features = feature_matrix_audit()
    errors = schemas["errors"] + instances["errors"] + sources["errors"] + layering["errors"] + features["errors"]
    return {
        "schemas": schemas,
        "instances": instances,
        "sources": sources,
        "layering": layering,
        "features": features,
        "dictionary": data_dictionary(schemas),
        "errors": errors,
        "passed": not errors,
    }


def render_report(result: dict[str, Any]) -> str:
    lines = [
        "# uWine 数据治理报告",
        "",
        "> 由 `scripts/governance_check.py` 从真实仓库数据生成；`--check` 在报告过期或存在治理错误时失败。",
        "> Schema 版本登记见 `docs/governance/schema-registry.json`；本报告同时充当数据字典。",
        "",
        f"- 结果：{'✅ 通过' if result['passed'] else '❌ 存在 ' + str(len(result['errors'])) + ' 项问题'}",
        f"- Schema 登记：{len(result['schemas']['rows'])} 个 · 实例校验：{result['instances']['checked']}",
        f"- 来源登记：{result['sources']['registered']} 个；种子/资料数据引用其中 {result['sources']['referenced']} 个",
        f"- 功能矩阵：{result['features']['modules']} 个模块 · {result['features']['features']} 项功能 · {result['features']['verified']} 项 verified",
        "",
        "## 1. Schema 版本登记",
        "",
        "| Schema | 版本 | 状态 | 文件 | 消费者 |",
        "|---|---|---|---|---|",
    ]
    for row in result["schemas"]["rows"]:
        lines.append(f"| `{row['id']}` | {row['version']} | {row['status']} | `{row['path']}` | {row['consumer']} |")
    lines += ["", "## 2. 数据字典（Schema 顶层字段）", ""]
    for doc in result["dictionary"]:
        lines.append(f"### `{doc['id']}` v{doc['version']}")
        lines.append("")
        lines.append("| 字段 | 类型 | 必填 | 说明 |")
        lines.append("|---|---|---|---|")
        for field in doc["fields"]:
            req = "是" if field["required"] else ""
            lines.append(f"| `{field['name']}` | {field['type']} | {req} | {field['description']} |")
        lines.append("")
    lines += [
        "## 3. 来源与许可登记",
        "",
        "| source_id | 名称 | 类型 | 权威等级 | 许可状态 | 允许用途 |",
        "|---|---|---|---|---|---|",
    ]
    for row in result["sources"]["rows"]:
        lines.append(f"| `{row['source_id']}` | {row['name']} | {row['type']} | {row['authority']} | {row['license']} | {row['allowed_use']} |")
    lines += [
        "",
        "许可状态取值：open / restricted / licensed / pending；允许用途取值：fact / summary / link / price_observation。",
        "",
        "## 4. 事实-推断分层",
        "",
        "| 指标 | 数量 |",
        "|---|---:|",
    ]
    for key, value in sorted(result["layering"]["stats"].items()):
        lines.append(f"| `{key}` | {value} |")
    lines += [
        "",
        "- `verified` 实体必须有 `source_ids`；坐标必须声明 `centroid_source`，`manual-approx` 前缀即近似坐标（Atlas 页对含 caveat 字段降级展示）。",
        "- 知识数据点必须声明 `provenance`（cited / institution / unverified），UI 对非 cited 值显示来源等级标签。",
        "- 许可状态与核验状态正交：许可受限不等于已核验，核验通过也不改变使用许可。",
        "- 私有联系方式（邮箱 / 电话 / 微信）不得进入公开数据；命中即失败。",
        "",
        "## 5. 功能矩阵诚实标注",
        "",
        "| 指标 | 数量 |",
        "|---|---:|",
        f"| 模块 | {result['features']['modules']} |",
        f"| 功能 | {result['features']['features']} |",
        f"| verified=true | {result['features']['verified']} |",
        "",
        "| 状态 | 数量 |",
        "|---|---:|",
    ]
    for status, count in result["features"]["status_counts"].items():
        lines.append(f"| `{status}` | {count} |")
    lines += [
        "",
        "- 规则：`verified=true` 只允许出现在 `completed` / `local-rules-only`；`planned` 必须 `verified=false` 且有 next_steps；`broken`/`deprecated` 必须写 limitations。",
        "- 生成物 `feature-status.generated.ts` 由 `scripts/generate_feature_status.py --check` 在 CI 验证是否为最新。",
        "",
        "## 6. 问题清单",
        "",
    ]
    if result["errors"]:
        for err in result["errors"]:
            lines.append(f"- {err}")
    else:
        lines.append("无。所有 Schema、实例、来源许可与分层规则均通过。")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    result = collect()
    if args.write:
        REPORT_PATH.write_text(render_report(result), encoding="utf-8")
        print(f"wrote {REPORT_PATH.relative_to(ROOT)}")
    if args.check:
        expected = render_report(result)
        actual = REPORT_PATH.read_text(encoding="utf-8") if REPORT_PATH.exists() else ""
        if expected != actual:
            print(f"STALE: {REPORT_PATH.relative_to(ROOT)} — run --write", file=sys.stderr)
            return 1
        if not result["passed"]:
            for err in result["errors"][:20]:
                print(f"GOVERNANCE: {err}", file=sys.stderr)
            return 1
        print("OK: governance report is current and all checks pass")
    if not args.write and not args.check:
        print(json.dumps({"passed": result["passed"], "errors": result["errors"], "stats": result["layering"]["stats"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
