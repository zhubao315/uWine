"""JavaScript / CSS budget audit for the built site (R35, 2026-12-21).

Measures the real build output (apps/site/dist) and enforces size budgets plus
lazy-loading rules:

    * every JS chunk stays under its budget (total, largest, React runtime,
      each island);
    * CSS stays under budget;
    * heavy islands appear only on the page that owns them (TastingLab only on
      /discovery/, SommelierApp only on /sommelier/, ...);
    * MapLibre is never referenced by any page: AtlasMap imports it
      dynamically, so the map engine stays out of the initial payload.

Usage:
    python3 scripts/js_budget.py --dist apps/site/dist          # print JSON
    python3 scripts/js_budget.py --dist apps/site/dist --write  # regenerate docs/performance/JS_BUDGET.md
    python3 scripts/js_budget.py --dist apps/site/dist --check  # exit 1 on budget / lazy-load regression
    python3 scripts/js_budget.py --dist apps/site/dist --check-report  # also fail when the report is stale
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DIST = ROOT / "apps" / "site" / "dist"
BUDGET_PATH = ROOT / "docs" / "performance" / "js-budget.json"
REPORT_PATH = ROOT / "docs" / "performance" / "JS_BUDGET.md"

# Islands that must only load on their owning page(s). Keys are chunk name
# prefixes; values are allowed page paths relative to dist (empty = never
# allowed as an initial island, e.g. the dynamically imported map engine).
ISLAND_OWNERS = {
    "maplibre-gl": set(),
    "SommelierApp": {"sommelier/index.html"},
    "TastingLab": {"discovery/index.html"},
    "RadarExplorer": {"radar/index.html"},
    "GrapeExplorer": {"knowledge/grapes/index.html"},
    "VariableExplorer": {"framework/index.html"},
    "UserProfileSetup": {"sommelier/index.html"},
}


def kb(n: int) -> float:
    return round(n / 1024, 1)


def load_budgets(path: Path = BUDGET_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _chunks(dist: Path) -> list[Path]:
    astro = dist / "_astro"
    return sorted(astro.glob("*.js")) if astro.exists() else []


def _find(chunks: list[Path], prefix: str) -> Path | None:
    for chunk in chunks:
        if chunk.name.startswith(f"{prefix}."):
            return chunk
    return None


def measure(dist: Path = DEFAULT_DIST) -> dict[str, Any]:
    chunks = _chunks(dist)
    js_total = sum(p.stat().st_size for p in chunks)
    css_total = sum(p.stat().st_size for p in (dist / "_astro").glob("*.css")) if (dist / "_astro").exists() else 0
    largest = max(chunks, key=lambda p: p.stat().st_size, default=None)
    per_chunk = {p.name.split(".")[0]: kb(p.stat().st_size) for p in chunks}

    pages: dict[str, list[str]] = {}
    html_files = sorted(dist.rglob("*.html")) if dist.exists() else []
    for page in html_files:
        rel = str(page.relative_to(dist)).replace("\\", "/")
        refs = set()
        text = page.read_text(encoding="utf-8", errors="ignore")
        for url in re.findall(r'component-url="([^"]+)"', text) + re.findall(r'<script[^>]+src="([^"]+)"', text):
            name = url.rsplit("/", 1)[-1].split(".")[0]
            refs.add(name)
        pages[rel] = sorted(refs)

    violations: list[str] = []
    for prefix, owners in ISLAND_OWNERS.items():
        for page, refs in pages.items():
            if prefix in refs and page not in owners:
                violations.append(f"{prefix} loaded on {page} (allowed: {sorted(owners) or 'never'})")

    return {
        "dist": str(dist.relative_to(ROOT)) if dist.is_relative_to(ROOT) else str(dist),
        "js_total_kb": kb(js_total),
        "css_total_kb": kb(css_total),
        "largest_chunk": largest.name.split(".")[0] if largest else "",
        "largest_chunk_kb": kb(largest.stat().st_size) if largest else 0.0,
        "per_chunk_kb": per_chunk,
        "chunk_count": len(chunks),
        "page_count": len(html_files),
        "island_violations": violations,
    }


def evaluate(measured: dict[str, Any], budgets: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    def add(name: str, current: float, budget: float, note: str = "") -> None:
        rows.append({"name": name, "current_kb": current, "budget_kb": budget, "ok": current <= budget, "note": note})

    add("JS 总量", measured["js_total_kb"], budgets["total_js_kb"])
    add("CSS 总量", measured["css_total_kb"], budgets["css_kb"])
    add(
        f"最大单块（{measured['largest_chunk']}）",
        measured["largest_chunk_kb"],
        budgets["largest_chunk_kb"],
        "MapLibre 懒加载，不进入首屏",
    )
    for prefix, budget in budgets["per_chunk_kb"].items():
        current = measured["per_chunk_kb"].get(prefix)
        rows.append(
            {
                "name": f"岛/块 {prefix}",
                "current_kb": current if current is not None else 0.0,
                "budget_kb": budget,
                "ok": current is not None and current <= budget,
                "note": "" if current is not None else "构建产物中未找到",
            }
        )
    for violation in measured["island_violations"]:
        rows.append({"name": "按需加载", "current_kb": 0, "budget_kb": 0, "ok": False, "note": violation})
    return rows


def render_report(measured: dict[str, Any], budgets: dict[str, Any], rows: list[dict[str, Any]]) -> str:
    lines = [
        "# uWine JS / CSS 体积预算",
        "",
        "> 由 `scripts/js_budget.py` 对真实构建产物（`apps/site/dist`）测量生成；CI 构建后执行 `--check`（预算 + 按需加载规则），`--check-report` 额外校验本报告是否过期。",
        "> 预算单位 KB（1024 字节）。超预算或重岛出现在错误页面即失败，不做静默豁免。",
        "",
        f"- 测量页面数：{measured['page_count']} · JS 块数：{measured['chunk_count']}",
        f"- 基线日期：{budgets.get('updated', '')}",
        "",
        "## 1. 预算与实测",
        "",
        "| 指标 | 实测 KB | 预算 KB | 结果 | 说明 |",
        "|---|---:|---:|---|---|",
    ]
    for row in rows:
        status = "✅" if row["ok"] else "❌"
        lines.append(f"| {row['name']} | {row['current_kb']} | {row['budget_kb']} | {status} | {row['note']} |")
    lines += [
        "",
        "## 2. 按需加载规则",
        "",
        "| 岛/块 | 允许页面 |",
        "|---|---|",
    ]
    for prefix, owners in ISLAND_OWNERS.items():
        lines.append(f"| `{prefix}` | {'、'.join(f'`{o}`' for o in sorted(owners)) if owners else '任何页面都不得直接加载（仅动态 import）'} |")
    lines += [
        "",
        "## 3. 各 JS 块",
        "",
        "| 块 | KB |",
        "|---|---:|",
    ]
    for name, size in sorted(measured["per_chunk_kb"].items(), key=lambda kv: -kv[1]):
        lines.append(f"| `{name}` | {size} |")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=DEFAULT_DIST)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--check-report", action="store_true", help="also require JS_BUDGET.md to be current")
    args = parser.parse_args(argv)
    if not args.dist.exists():
        print(f"missing build output: {args.dist} (run the site build first)", file=sys.stderr)
        return 2
    budgets = load_budgets()
    measured = measure(args.dist)
    rows = evaluate(measured, budgets)
    failed = [r for r in rows if not r["ok"]]
    if args.write:
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        REPORT_PATH.write_text(render_report(measured, budgets, rows), encoding="utf-8")
        print(f"wrote {REPORT_PATH.relative_to(ROOT)}")
    if args.check or args.check_report:
        if args.check_report:
            expected = render_report(measured, budgets, rows)
            actual = REPORT_PATH.read_text(encoding="utf-8") if REPORT_PATH.exists() else ""
            if expected != actual:
                print(f"STALE: {REPORT_PATH.relative_to(ROOT)} — run --write", file=sys.stderr)
                return 1
        if failed:
            for row in failed:
                print(f"OVER BUDGET: {row['name']} {row['current_kb']} KB > {row['budget_kb']} KB {row['note']}", file=sys.stderr)
            return 1
        print(f"OK: JS {measured['js_total_kb']} KB / CSS {measured['css_total_kb']} KB within budget")
    if not args.write and not args.check and not args.check_report:
        print(json.dumps({"measured": measured, "rows": rows}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
