"""Visual consistency audit (R59, 2026-12-21).

Source-level scan for drift away from the design tokens:

    * text-ink/<N> with N < 72            (below the WCAG AA floor used since R23)
    * raw Tailwind palette colours        (bg-rose-*, text-gray-*, ...)
    * arbitrary hex colour classes        (bg-[#123456])
    * inline style hex colours            (style="color:#123456")
    * duplicate ids / multiple h1 in one page source

Rendered DOM checks (one h1, duplicate ids, horizontal overflow, JS errors) are
done by the Playwright pass documented in the round report. This script is the
fast, deterministic half.

Usage:
    python3 scripts/visual_consistency.py               # JSON
    python3 scripts/visual_consistency.py --write       # docs/visual/CONSISTENCY_REPORT.md
    python3 scripts/visual_consistency.py --check       # exit 1 on any finding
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
SRC = ROOT / "apps" / "site" / "src"
REPORT_PATH = ROOT / "docs" / "visual" / "CONSISTENCY_REPORT.md"

PALETTE = re.compile(
    r"\b(?:bg|text|border|fill|stroke|from|to|via|ring|outline|decoration|divide)-(?:rose|red|gray|grey|zinc|neutral|stone|amber|yellow|lime|emerald|teal|cyan|blue|indigo|violet|purple|fuchsia|pink|orange)(?:-\d{2,3})?(?:/\d+)?\b"
)
INK_OPACITY = re.compile(r"text-ink/(\d+)")
ARBITRARY_HEX = re.compile(r"\[#[0-9a-fA-F]{3,6}\]")
INLINE_HEX = re.compile(r"style=(?:\"[^\"]*\"|\{`[^`]*`\})")
HEX = re.compile(r"#[0-9a-fA-F]{3,6}\b")
ID = re.compile(r'\bid="([^"]+)"')
H1 = re.compile(r"<h1\b")

# Explicit, reviewable exceptions. Each one must state why the rule cannot
# apply; anything not listed here fails --check.
ALLOWLIST: dict[str, dict[str, str]] = {
    "apps/site/src/components/AtlasMap.tsx": {
        "inline-hex": "MapLibre canvas paint expressions need literal colours; they mirror the brand tokens and cannot read Tailwind classes.",
    },
}


def source_files() -> list[Path]:
    out: list[Path] = []
    for pattern in ("**/*.astro", "**/*.tsx", "**/*.ts"):
        out += [p for p in SRC.glob(pattern) if p.is_file() and "generated" not in p.name]
    return sorted(set(out))


def audit() -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    for path in source_files():
        rel = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
        text = path.read_text(encoding="utf-8")
        lines = text.splitlines()
        for lineno, line in enumerate(lines, 1):
            for m in INK_OPACITY.finditer(line):
                if int(m.group(1)) < 72:
                    findings.append({"kind": "sub-aa-opacity", "file": rel, "line": lineno, "detail": m.group(0)})
            for m in PALETTE.finditer(line):
                # Status colours on danger/success tokens are fine; raw palette is not.
                findings.append({"kind": "raw-palette", "file": rel, "line": lineno, "detail": m.group(0)})
            for m in ARBITRARY_HEX.finditer(line):
                findings.append({"kind": "arbitrary-hex", "file": rel, "line": lineno, "detail": m.group(0)})
            for style in INLINE_HEX.finditer(line):
                for hexv in HEX.findall(style.group(0)):
                    findings.append({"kind": "inline-hex", "file": rel, "line": lineno, "detail": hexv})
        ids = ID.findall(text)
        for dup in sorted({i for i in ids if ids.count(i) > 1}):
            findings.append({"kind": "duplicate-id", "file": rel, "detail": dup})
        h1s = len(H1.findall(text))
        if h1s > 1:
            findings.append({"kind": "multiple-h1", "file": rel, "detail": str(h1s)})
    allowed: list[dict[str, Any]] = []
    kept: list[dict[str, Any]] = []
    for finding in findings:
        rule = ALLOWLIST.get(finding["file"], {})
        if finding["kind"] in rule:
            allowed.append({**finding, "reason": rule[finding["kind"]]})
        else:
            kept.append(finding)
    counts = Counter(f["kind"] for f in kept)
    return {
        "files_scanned": len(source_files()),
        "findings": kept,
        "allowed": allowed,
        "allowlist_reasons": {f: dict(r) for f, r in ALLOWLIST.items()},
        "counts": dict(counts),
    }


def render_report(result: dict[str, Any]) -> str:
    lines = [
        "# 视觉一致性报告",
        "",
        "> 由 `scripts/visual_consistency.py` 扫描源码生成；CI 执行 `--check`。",
        "> 渲染层面的检查（唯一 h1、重复 id、横向溢出、JS 错误）由 Playwright 全站检查记录在轮次日志。",
        "",
        f"- 扫描文件：**{result['files_scanned']}**",
        f"- 问题：**{len(result['findings'])}**",
        "",
        "| 类型 | 数量 |",
        "|---|---:|",
    ]
    for kind, count in sorted(result["counts"].items()):
        lines.append(f"| `{kind}` | {count} |")
    lines += ["", "## 已登记例外", ""]
    if result.get("allowed"):
        for item in result["allowed"]:
            lines.append(f"- `{item['kind']}` {item['file']} — {item['reason']}")
    else:
        lines.append("无。")
    lines += ["", "## 问题清单", ""]
    if result["findings"]:
        for f in result["findings"][:300]:
            lines.append(f"- `{f['kind']}` {f['file']}{':' + str(f['line']) if f.get('line') else ''} — {f['detail']}")
    else:
        lines.append("无。所有页面源码使用设计令牌，无低于 AA 的文字透明度、无原始调色板类名、无重复 id 或多重 h1。")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    result = audit()
    report = render_report(result)
    if args.write:
        REPORT_PATH.write_text(report, encoding="utf-8")
        print(f"wrote {REPORT_PATH.relative_to(ROOT)}")
    if args.check:
        actual = REPORT_PATH.read_text(encoding="utf-8") if REPORT_PATH.exists() else ""
        if actual != report:
            print(f"STALE: {REPORT_PATH.relative_to(ROOT)} — run --write", file=sys.stderr)
            return 1
        if result["findings"]:
            for f in result["findings"][:20]:
                print(f"VISUAL: {f['kind']} {f['file']} {f['detail']}", file=sys.stderr)
            return 1
        print(f"OK: {result['files_scanned']} source files, no visual drift")
    if not args.write and not args.check:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
