"""Image asset audit and unified manifest (R42, 2026-12-21).

Reconciles every image source in the repository into one derived manifest:

    apps/site/public/images/**            local files (hash, size, dimensions)
    data/seed/knowledge/*.json             diagrams (alt/title/status per article)
    data/seed/grape-images.json            variety cluster/leaf photos
    data/seed/images.json                 region/winery external photos
    data/seed/images-registry.json        diagram planning catalog

The existing registries stay the sources of truth; this script only derives a
unified view and verifies them. It never downloads or generates an image.

Hard errors (exit 1): unregistered local file, registered file missing from
disk, duplicate ids, a byte-identical image published as several different
entities, missing license/credit/source, missing alt for knowledge diagrams,
entity ids that do not exist, unreadable image headers, rasters over the hard
size limit.

Usage:
    python3 scripts/image_audit.py             # print summary JSON
    python3 scripts/image_audit.py --write     # regenerate docs/visual/image-manifest.json + IMAGE_AUDIT.md
    python3 scripts/image_audit.py --check     # exit 1 on hard errors or stale generated files
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
SITE = ROOT / "apps" / "site"
LOCAL_ROOT = SITE / "public"
MANIFEST_PATH = ROOT / "docs" / "visual" / "image-manifest.json"
REPORT_PATH = ROOT / "docs" / "visual" / "IMAGE_AUDIT.md"

HARD_MAX_BYTES = 1_500_000
SOFT_MAX_BYTES = 250_000
ALLOWED_CATEGORIES = {"hero", "editorial", "scientific", "infographic", "data-visual", "product-ui"}
ALLOWED_STATUS = {"completed", "recorded", "pending_review", "planned", "rejected"}


# --------------------------------------------------------------------------
# Image header parsing (stdlib only)
# --------------------------------------------------------------------------

def _jpeg_size(data: bytes) -> tuple[int, int] | None:
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        if marker in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        i += 2 + length
    return None


def _png_size(data: bytes) -> tuple[int, int] | None:
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def _webp_size(data: bytes) -> tuple[int, int] | None:
    if len(data) < 30 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        return None
    kind = data[12:16]
    if kind == b"VP8X":
        width = 1 + int.from_bytes(data[24:27], "little")
        height = 1 + int.from_bytes(data[27:30], "little")
        return width, height
    if kind == b"VP8 ":
        width, height = struct.unpack("<HH", data[26:30])
        return width & 0x3FFF, height & 0x3FFF
    return None


SVG_DIM = re.compile(r'(?:width|height)="([0-9.]+)(?:px)?"')


def image_info(path: Path) -> dict[str, Any]:
    """Format, pixel size and byte size from the file header (no PIL)."""
    data = path.read_bytes()
    suffix = path.suffix.lower()
    size = None
    if suffix in {".jpg", ".jpeg"}:
        fmt = "jpeg"
        size = _jpeg_size(data)
    elif suffix == ".png":
        fmt = "png"
        size = _png_size(data)
    elif suffix == ".webp":
        fmt = "webp"
        size = _webp_size(data)
    elif suffix == ".svg":
        fmt = "svg"
        text = data.decode("utf-8", errors="ignore")
        view = re.search(r'viewBox="[0-9.\\s-]*?([0-9.]+)\\s+([0-9.]+)"', text)
        dims = SVG_DIM.findall(text[:400])
        if view:
            size = (float(view.group(1)), float(view.group(2)))
        elif len(dims) >= 2:
            size = (float(dims[0]), float(dims[1]))
    else:
        fmt = suffix.lstrip(".")
    return {
        "format": fmt,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "width": int(size[0]) if size else None,
        "height": int(size[1]) if size else None,
    }


# --------------------------------------------------------------------------
# Loading sources
# --------------------------------------------------------------------------

def _read_json(rel: str) -> Any:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def _grapes() -> dict[str, dict[str, Any]]:
    from pipelines.grape_coverage import load_grapes

    return {g["id"]: g for g in load_grapes()}


def _regions_and_wineries() -> tuple[dict[str, dict], dict[str, dict]]:
    regions: dict[str, dict] = {}
    for pattern in ("regions*.json", "appellations*.json"):
        for path in sorted((ROOT / "data" / "seed").glob(pattern)):
            data = json.loads(path.read_text(encoding="utf-8"))
            for entity in data.get("entities", []):
                regions[entity["id"]] = entity
    wineries: dict[str, dict] = {}
    for path in sorted((ROOT / "data" / "seed").glob("wineries*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for entity in data.get("entities", []):
            wineries[entity["id"]] = entity
    return regions, wineries


def _knowledge() -> list[dict[str, Any]]:
    return [_read_json(f"data/seed/knowledge/{p.name}") for p in sorted((ROOT / "data" / "seed" / "knowledge").glob("*.json"))]


def build_assets() -> dict[str, Any]:
    assets: list[dict[str, Any]] = []
    grapes = _grapes()
    regions, wineries = _regions_and_wineries()
    knowledge = _knowledge()
    grape_images = _read_json("data/seed/grape-images.json")
    region_images = _read_json("data/seed/images.json")
    catalog = _read_json("data/seed/images-registry.json").get("images", [])

    def add(asset: dict[str, Any]) -> None:
        asset.setdefault("entity_ids", [])
        asset.setdefault("external_url", None)
        asset.setdefault("file", None)
        assets.append(asset)

    # 1. Knowledge diagrams (the real registry for the 24 SVG files).
    for article in knowledge:
        for diagram in article.get("diagrams") or []:
            src = diagram.get("src")
            if not src:
                continue
            add(
                {
                    "id": f"knowledge-{article['id']}-{diagram.get('id')}",
                    "file": src.lstrip("/"),
                    "title": diagram.get("title_zh") or diagram.get("id"),
                    "alt": diagram.get("alt"),
                    "category": "scientific",
                    "entity_ids": [f"article:{article['id']}"],
                    "source": "原创 SVG（uWine Knowledge Team）",
                    "author": "uWine Knowledge Team",
                    "license": "CC BY-SA 4.0",
                    "credit": "uWine Knowledge Team",
                    "usage": "editorial",
                    "status": "completed" if diagram.get("status") == "completed" else "planned",
                    "catalog_ids": [],
                }
            )

    # 2. Grape variety photos (local copy preferred, external thumb as source).
    for grape_id, entry in grape_images.items():
        for kind, label in (("cluster", "果串"), ("leaf", "叶片")):
            image = entry.get(kind)
            if not image:
                continue
            status = "pending_review" if image.get("status") == "pending_review" else "recorded"
            add(
                {
                    "id": f"grape-{grape_id}-{kind}",
                    "file": (image.get("local_url") or "").lstrip("/") or None,
                    "external_url": image.get("thumb_url"),
                    "title": f"{grapes.get(grape_id, {}).get('zh', grape_id)} {label}图",
                    "alt": f"{grapes.get(grape_id, {}).get('zh', grape_id)}葡萄{label}",
                    "category": "editorial",
                    "entity_ids": [f"grape:{grape_id}"],
                    "source": image.get("page_url"),
                    "author": image.get("credit"),
                    "license": image.get("license"),
                    "credit": image.get("credit"),
                    "usage": "editorial",
                    "status": status,
                    "review_note": image.get("review_note"),
                    "catalog_ids": [],
                }
            )

    # 3. Hero: local file whose license lives in images.json under the region key.
    hero_source = region_images.get("appellation-saint-emilion", {})
    add(
        {
            "id": "hero-home",
            "file": "images/hero/saint-emilion.jpg",
            "title": "首页主视觉：圣埃美隆葡萄园",
            "alt": "圣埃美隆产区航拍",
            "category": "hero",
            "entity_ids": ["region:appellation-saint-emilion"],
            "source": hero_source.get("page_url"),
            "author": hero_source.get("credit"),
            "license": hero_source.get("license"),
            "credit": hero_source.get("credit"),
            "usage": "brand",
            "status": "recorded",
            "catalog_ids": [],
        }
    )

    # 4. Region / winery external photography (not self-hosted).
    for entity_id, image in region_images.items():
        kind = "winery" if entity_id in wineries else "region"
        add(
            {
                "id": f"atlas-image-{entity_id}",
                "external_url": image.get("thumb_url"),
                "title": f"{kind} 图片：{entity_id}",
                "alt": f"{(regions.get(entity_id) or wineries.get(entity_id) or {}).get('name', {}).get('zh', entity_id)} 产区/酒庄图景",
                "category": "editorial",
                "entity_ids": [f"{kind}:{entity_id}"],
                "source": image.get("page_url"),
                "author": image.get("credit"),
                "license": image.get("license"),
                "credit": image.get("credit"),
                "usage": "editorial",
                "status": "recorded",
                "catalog_ids": [],
            }
        )

    # 5. Diagram planning catalog: merge by file when it points at an existing
    #    asset, otherwise record a planned (no file) entry as an explicit gap.
    by_file = {a["file"]: a for a in assets if a.get("file")}
    by_id = {a["id"]: a for a in assets}
    for entry in catalog:
        file_path = (entry.get("file_path") or "").lstrip("/")
        if file_path and file_path in by_file:
            by_file[file_path]["catalog_ids"].append(entry["id"])
            continue
        if entry["id"] in by_id:
            continue
        add(
            {
                "id": f"catalog-{entry['id']}",
                "file": file_path or None,
                "title": entry.get("title_zh"),
                "alt": entry.get("alt_text"),
                "category": "scientific",
                "entity_ids": [f"article:{a}" for a in entry.get("related_articles") or []],
                "source": entry.get("source"),
                "author": entry.get("author"),
                "license": entry.get("license"),
                "credit": entry.get("author"),
                "usage": "editorial",
                "status": "planned" if not file_path else "recorded",
                "catalog_ids": [entry["id"]],
            }
        )

    # 5b. Pre-generated WebP variants (R56): same rights/status as their source,
    # linked through variant_of so they never count as separate entities.
    variants_path = ROOT / "data" / "seed" / "image-variants.json"
    if variants_path.exists():
        variants_doc = json.loads(variants_path.read_text(encoding="utf-8"))
        source_by_file: dict[str, dict[str, Any]] = {}
        for asset in assets:
            if asset.get("file"):
                source_by_file.setdefault(asset["file"], asset)
        for source, entries in (variants_doc.get("variants") or {}).items():
            origin = source_by_file.get(source.lstrip("/"))
            if origin is None:
                continue
            for entry in entries:
                add(
                    {
                        **{
                            key: origin.get(key)
                            for key in ("title", "alt", "category", "entity_ids", "source", "author", "license", "credit", "usage", "status")
                        },
                        "id": f"{origin['id']}-webp-{entry['width']}",
                        "file": entry["file"].lstrip("/"),
                        "variant_of": origin["id"],
                        "catalog_ids": [],
                    }
                )

    # Attach technical facts for every local file.
    for asset in assets:
        if not asset.get("file"):
            continue
        path = LOCAL_ROOT / asset["file"]
        if path.is_file():
            asset.update(image_info(path))

    return {
        "assets": assets,
        "grapes": grapes,
        "regions": regions,
        "wineries": wineries,
        "knowledge": knowledge,
    }


# --------------------------------------------------------------------------
# Audit
# --------------------------------------------------------------------------

def audit(data: dict[str, Any] | None = None) -> dict[str, Any]:
    data = data or build_assets()
    assets = data["assets"]
    errors: list[str] = []
    warnings: list[str] = []

    ids = [a["id"] for a in assets]
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        errors.append(f"duplicate asset id: {dup}")

    local_files = {
        str(p.relative_to(LOCAL_ROOT))
        for p in (LOCAL_ROOT / "images").rglob("*")
        if p.is_file()
    }
    registered = {a["file"] for a in assets if a.get("file")}
    for missing in sorted(registered - local_files):
        errors.append(f"registered file missing on disk: {missing}")
    for orphan in sorted(local_files - registered):
        errors.append(f"local file not registered: {orphan}")

    for asset in assets:
        aid = asset["id"]
        if asset.get("status") not in ALLOWED_STATUS:
            errors.append(f"{aid}: unknown status {asset.get('status')!r}")
        if asset.get("category") not in ALLOWED_CATEGORIES:
            errors.append(f"{aid}: unknown category {asset.get('category')!r}")
        if not asset.get("source"):
            errors.append(f"{aid}: missing source")
        if not asset.get("license"):
            errors.append(f"{aid}: missing license")
        if not asset.get("credit"):
            errors.append(f"{aid}: missing credit")
        if asset.get("status") == "completed" and not asset.get("alt"):
            errors.append(f"{aid}: completed knowledge diagram without alt")
        if asset.get("file") and asset.get("format") in {"jpeg", "png", "webp"} and not asset.get("width"):
            errors.append(f"{aid}: unreadable raster header")
        if asset.get("bytes") and asset["bytes"] > HARD_MAX_BYTES:
            errors.append(f"{aid}: {asset['bytes']} bytes exceeds hard limit {HARD_MAX_BYTES}")
        elif asset.get("bytes") and asset["bytes"] > SOFT_MAX_BYTES:
            warnings.append(f"{aid}: {asset['bytes']} bytes above the soft limit {SOFT_MAX_BYTES}")
        for entity in asset.get("entity_ids") or []:
            kind, _, eid = entity.partition(":")
            valid = (
                (kind == "grape" and eid in data["grapes"])
                or (kind in {"region", "winery"} and eid in (data["regions"] | data["wineries"]))
                or (kind == "article" and any(a["id"] == eid for a in data["knowledge"]))
            )
            if not valid:
                errors.append(f"{aid}: unknown entity {entity}")
        if not asset.get("file") and asset.get("status") in {"completed", "recorded"}:
            warnings.append(f"{aid}: external-only image (not self-hosted)")

    # A byte-identical file published under different entities is a content
    # error: one photo cannot honestly be two varieties.
    by_hash: dict[str, list[dict[str, Any]]] = {}
    for asset in assets:
        if asset.get("file") and asset.get("sha256") and asset.get("status") in {"completed", "recorded"} and not asset.get("variant_of"):
            by_hash.setdefault(asset["sha256"], []).append(asset)
    for sha, group in by_hash.items():
        if len(group) > 1:
            names = ", ".join(a["id"] for a in group)
            errors.append(f"identical image published as different entities: {names}")

    for asset in assets:
        if asset.get("status") == "pending_review":
            warnings.append(f"{asset['id']}: pending review ({asset.get('review_note', '')})")

    # Coverage
    grapes = data["grapes"]
    usable = {"cluster": set(), "leaf": set()}
    for asset in assets:
        if asset.get("status") not in {"completed", "recorded"}:
            continue
        # Grape ids contain hyphens, so the kind must come from the id suffix
        # and the variety from the registered entity id (never by splitting).
        for entity in asset.get("entity_ids") or []:
            if not entity.startswith("grape:"):
                continue
            gid = entity.split(":", 1)[1]
            if asset["id"].endswith("-cluster"):
                usable["cluster"].add(gid)
            elif asset["id"].endswith("-leaf"):
                usable["leaf"].add(gid)
    articles_with_diagram = {
        a["id"]
        for a in data["knowledge"]
        if any((d.get("status") == "completed") for d in a.get("diagrams") or [])
    }
    region_keys = set(data["regions"])
    winery_keys = set(data["wineries"])
    atlas_covered = {
        a["entity_ids"][0].split(":", 1)[1]
        for a in assets
        if a["id"].startswith("atlas-image-") and a.get("entity_ids")
    }
    coverage = {
        "grapes_total": len(grapes),
        "grapes_with_cluster": len(usable["cluster"]),
        "grapes_with_leaf": len(usable["leaf"]),
        "articles_total": len(data["knowledge"]),
        "articles_with_completed_diagram": len(articles_with_diagram),
        "regions_total": len(region_keys),
        "regions_with_image": len(atlas_covered & region_keys),
        "wineries_total": len(winery_keys),
        "wineries_with_image": len(atlas_covered & winery_keys),
    }

    formats = Counter(a.get("format") for a in assets if a.get("file"))
    licenses = Counter(a.get("license") for a in assets)
    categories = Counter(a.get("category") for a in assets)
    statuses = Counter(a.get("status") for a in assets)
    return {
        "assets": assets,
        "errors": errors,
        "warnings": warnings,
        "coverage": coverage,
        "stats": {
            "assets": len(assets),
            "local_assets": sum(1 for a in assets if a.get("file")),
            "external_only": sum(1 for a in assets if not a.get("file")),
            "formats": dict(formats),
            "categories": dict(categories),
            "statuses": dict(statuses),
            "licenses": dict(licenses),
        },
    }


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------

MANIFEST_FIELDS = (
    "id", "file", "external_url", "title", "alt", "category", "entity_ids",
    "source", "author", "license", "credit", "usage", "status", "format",
    "width", "height", "bytes", "sha256", "variant_of", "catalog_ids",
)


def manifest_payload(result: dict[str, Any]) -> dict[str, Any]:
    return {
        "meta": {
            "generated_by": "scripts/image_audit.py",
            "note": "派生清单：来源、许可与署名以 data/seed 中的原始登记为准；本文件不得手工编辑。",
            "assets": len(result["assets"]),
        },
        "assets": [{k: a.get(k) for k in MANIFEST_FIELDS if a.get(k) not in (None, [], "")} for a in result["assets"]],
    }


def render_report(result: dict[str, Any]) -> str:
    cov = result["coverage"]
    stats = result["stats"]
    lines = [
        "# uWine 图片资产审计",
        "",
        "> 由 `scripts/image_audit.py` 从真实文件与既有登记表生成；硬错误会让 CI 失败，警告逐条列出。",
        "> 统一清单：`docs/visual/image-manifest.json`（派生文件，不手工编辑）。",
        "",
        f"- 资产条目：**{stats['assets']}**（本地 {stats['local_assets']} · 仅外链 {stats['external_only']}）",
        f"- 格式：{json.dumps(stats['formats'], ensure_ascii=False)}",
        f"- 状态：{json.dumps(stats['statuses'], ensure_ascii=False)}",
        f"- 分类：{json.dumps(stats['categories'], ensure_ascii=False)}",
        f"- 许可：{json.dumps(stats['licenses'], ensure_ascii=False)}",
        f"- 硬错误：**{len(result['errors'])}** · 警告：**{len(result['warnings'])}**",
        "",
        "## 1. 覆盖率",
        "",
        "| 指标 | 已覆盖 | 总数 |",
        "|---|---:|---:|",
        f"| 葡萄品种 · 果串图 | {cov['grapes_with_cluster']} | {cov['grapes_total']} |",
        f"| 葡萄品种 · 叶片图 | {cov['grapes_with_leaf']} | {cov['grapes_total']} |",
        f"| 知识文章 · 至少一张已完成图解 | {cov['articles_with_completed_diagram']} | {cov['articles_total']} |",
        f"| 产区 · 有图片档案 | {cov['regions_with_image']} | {cov['regions_total']} |",
        f"| 酒庄 · 有图片档案 | {cov['wineries_with_image']} | {cov['wineries_total']} |",
        "",
        "## 2. 硬错误",
        "",
    ]
    if result["errors"]:
        lines += [f"- {e}" for e in result["errors"]]
    else:
        lines.append("无。")
    lines += ["", "## 3. 警告（按类型汇总，最多列 30 条）", ""]
    groups = Counter(re.sub(r"^[^:]+: ", "", w).split(" (")[0] for w in result["warnings"])
    for reason, count in groups.most_common():
        lines.append(f"- {reason} × {count}")
    if result["warnings"]:
        lines += ["", "<details><summary>逐条警告</summary>", ""]
        lines += [f"- {w}" for w in result["warnings"][:30]]
        if len(result["warnings"]) > 30:
            lines.append(f"- …共 {len(result['warnings'])} 条")
        lines += ["", "</details>"]
    lines.append("")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    result = audit()
    manifest_text = json.dumps(manifest_payload(result), ensure_ascii=False, indent=2) + "\n"
    report_text = render_report(result)
    if args.write:
        MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
        MANIFEST_PATH.write_text(manifest_text, encoding="utf-8")
        REPORT_PATH.write_text(report_text, encoding="utf-8")
        print(f"wrote {MANIFEST_PATH.relative_to(ROOT)} and {REPORT_PATH.relative_to(ROOT)}")
    if args.check:
        for path, expected in ((MANIFEST_PATH, manifest_text), (REPORT_PATH, report_text)):
            actual = path.read_text(encoding="utf-8") if path.exists() else ""
            if actual != expected:
                print(f"STALE: {path.relative_to(ROOT)} — run --write", file=sys.stderr)
                return 1
        if result["errors"]:
            for err in result["errors"][:20]:
                print(f"IMAGE: {err}", file=sys.stderr)
            return 1
        print(f"OK: {len(result['assets'])} image assets audited, no hard errors")
    if not args.write and not args.check:
        print(json.dumps({"errors": result["errors"], "warnings": len(result["warnings"]), "coverage": result["coverage"], "stats": result["stats"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
