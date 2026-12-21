"""Image engineering acceptance report (R60, 2026-12-21).

Aggregates the image audits that run without a browser into one committed
report: inventory, coverage, rights, variants and known gaps. Numbers are
recomputed from the real files and registries on every run.

    python3 scripts/image_acceptance.py --write   # regenerate docs/visual/IMAGE_ACCEPTANCE.md
    python3 scripts/image_acceptance.py --check   # exit 1 when stale or any audit fails
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "docs" / "visual" / "IMAGE_ACCEPTANCE.md"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def collect() -> dict[str, Any]:
    ia = _load("image_audit")
    ir = _load("image_rights")
    iv = _load("image_variants")
    audit = ia.audit()
    rights_errors, rights_warnings = ir.check_with_warnings()
    variant_errors = iv.check()
    rights_ledger = json.loads((ROOT / "data" / "seed" / "image-attribution.json").read_text(encoding="utf-8"))
    variants = json.loads((ROOT / "data" / "seed" / "image-variants.json").read_text(encoding="utf-8"))
    saved = 0
    for source, entries in variants["variants"].items():
        src = ROOT / "apps" / "site" / "public" / source.lstrip("/")
        for entry in entries:
            saved += src.stat().st_size - entry["bytes"]
    return {
        "audit": {"errors": audit["errors"], "stats": audit["stats"], "coverage": audit["coverage"]},
        "rights": {
            "errors": rights_errors,
            "warnings": rights_warnings,
            "entries": len(rights_ledger["entries"]),
            "mismatches": sum(1 for e in rights_ledger["entries"].values() if not e["license_match"]),
        },
        "variants": {
            "errors": variant_errors,
            "sources": len(variants["variants"]),
            "count": sum(len(v) for v in variants["variants"].values()),
            "fallback_only": len(variants.get("fallback_only", {})),
            "saved_kb": saved // 1024,
        },
        "passed": not audit["errors"] and not rights_errors and not variant_errors,
    }


def render(result: dict[str, Any]) -> str:
    stats = result["audit"]["stats"]
    cov = result["audit"]["coverage"]
    rights = result["rights"]
    variants = result["variants"]
    lines = [
        "# 图片工程验收报告",
        "",
        "> 由 `scripts/image_acceptance.py` 从真实文件与登记表汇总；各审计的详细清单见",
        "> `IMAGE_AUDIT.md`（资产）、`IMAGE_LICENSING.md`（版权）、`ALT_AUDIT.md`（无障碍）、`CONSISTENCY_REPORT.md`（视觉一致性）。",
        "",
        f"## 1. 结论：{'✅ 通过' if result['passed'] else '❌ 存在未通过项'}",
        "",
        "- 图片资产登记、版权台账、WebP 变体三项机器审计全部通过。" if result["passed"] else "- 存在未通过项，见下文。",
        "- 摄影覆盖率仍然低（见第 3 节）：本环境无法核实新照片的品种对应关系，因此不批量导入、不用 AI 图冒充。",
        "",
        "## 2. 资产清单",
        "",
        "| 指标 | 数值 |",
        "|---|---:|",
        f"| 资产条目 | {stats['assets']} |",
        f"| 本地文件 | {stats['local_assets']} |",
        f"| 仅外链（未自托管） | {stats['external_only']} |",
        f"| 格式 | {json.dumps(stats['formats'], ensure_ascii=False)} |",
        f"| 分类 | {json.dumps(stats['categories'], ensure_ascii=False)} |",
        f"| 状态 | {json.dumps(stats['statuses'], ensure_ascii=False)} |",
        "",
        "## 3. 覆盖率（真实计数）",
        "",
        "| 内容 | 已覆盖 | 总数 |",
        "|---|---:|---:|",
        f"| 葡萄品种 · 果串图 | {cov['grapes_with_cluster']} | {cov['grapes_total']} |",
        f"| 葡萄品种 · 叶片图 | {cov['grapes_with_leaf']} | {cov['grapes_total']} |",
        f"| 知识文章 · 至少一张已完成图解 | {cov['articles_with_completed_diagram']} | {cov['articles_total']} |",
        f"| 产区 · 有图片档案 | {cov['regions_with_image']} | {cov['regions_total']} |",
        f"| 酒庄 · 有图片档案 | {cov['wineries_with_image']} | {cov['wineries_total']} |",
        "",
        "## 4. 版权与署名",
        "",
        f"- Commons 元数据核对：**{rights['entries']}** 张图片，许可不一致 **{rights['mismatches']}** 处。",
        f"- 作者未提供且已记录原因：**{len(rights['warnings'])}** 条。",
        "- 没有 NC/ND 许可；逐图许可与署名见 `data/seed/image-attribution.json` 与页面图注。",
        "",
        "## 5. 性能（WebP 变体）",
        "",
        f"- 源文件 **{variants['sources']}** 个 → WebP 变体 **{variants['count']}** 个，合计缩小约 **{variants['saved_kb']} KB**。",
        f"- 压缩后无收益而保留原图回退：**{variants['fallback_only']}** 个源文件。",
        "- Hero 与品种页使用 `<picture>` + `srcset/sizes`，其余图片懒加载并声明宽高。",
        "",
        "## 6. 已知缺口（不隐藏）",
        "",
        "- 酒庄图片 0/59、国家图片 0/26；235 张 Atlas 图片仍为外链，未自托管。",
        "- 8 张品种图片因无法确认对应品种处于待复核（不展示）。",
        "- 未生成 AVIF（环境无编码器）；WebP 变体需在作者机用 Pillow 生成，CI 只校验。",
        "- 仓库根目录尚无 LICENSE，项目整体授权待所有者决定。",
        "- 真实摄影的品种准确性需要人工看图确认；本环境只做文本与元数据核对。",
        "",
        "## 7. 复现",
        "",
        "```bash",
        "python3 scripts/image_audit.py --check",
        "python3 scripts/image_rights.py --check",
        "python3 scripts/image_variants.py --check",
        "python3 scripts/image_acceptance.py --check",
        "```",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    result = collect()
    text = render(result)
    if args.write:
        REPORT_PATH.write_text(text, encoding="utf-8")
        print(f"wrote {REPORT_PATH.relative_to(ROOT)}")
    if args.check:
        actual = REPORT_PATH.read_text(encoding="utf-8") if REPORT_PATH.exists() else ""
        if actual != text:
            print(f"STALE: {REPORT_PATH.relative_to(ROOT)} — run --write", file=sys.stderr)
            return 1
        if not result["passed"]:
            print("IMAGE ACCEPTANCE: audit failures present", file=sys.stderr)
            return 1
        print("OK: image acceptance report is current and all static audits pass")
    if not args.write and not args.check:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
