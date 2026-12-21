"""Image accessibility audit for the built site (R57, 2026-12-21).

Parses every built HTML page and checks image semantics:

    <img>   alt attribute present; empty alt only when explicitly decorative
            (aria-hidden / role=presentation); no generic or filename-like alt.
    <svg>   role="img" needs a non-empty aria-label or a resolvable
            aria-labelledby; otherwise it must be aria-hidden (decorative).
    <input type="image"> must carry alt.

Usage:
    python3 scripts/a11y_image_audit.py --dist apps/site/dist          # JSON
    python3 scripts/a11y_image_audit.py --dist apps/site/dist --write  # docs/visual/ALT_AUDIT.md
    python3 scripts/a11y_image_audit.py --dist apps/site/dist --check  # exit 1 on any issue
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DIST = ROOT / "apps" / "site" / "dist"
REPORT_PATH = ROOT / "docs" / "visual" / "ALT_AUDIT.md"

GENERIC_ALT = {
    "image", "img", "photo", "picture", "graphic", "figure",
    "图片", "图像", "照片", "示意图", "配图", "图",
}
FILENAME_ALT = re.compile(r"\.(jpg|jpeg|png|webp|gif|svg)$", re.I)


class ImageCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.images: list[dict[str, Any]] = []
        self.svgs: list[dict[str, Any]] = []
        self.inputs: list[dict[str, Any]] = []
        self.ids: set[str] = set()
        self.labels: int = 0
        self.anchors: list[dict[str, Any]] = []
        self.anchor_issues: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: (v or "") for k, v in attrs}
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a":
            self.anchors.append({"attrs": a, "text": [], "named_img": False})
        elif tag == "img":
            self.images.append(a)
            if self.anchors and (a.get("alt") or "").strip():
                self.anchors[-1]["named_img"] = True
        elif tag == "svg":
            self.svgs.append(a)
        elif tag == "input" and a.get("type") == "image":
            self.inputs.append(a)
        elif tag in {"title", "desc"}:
            self.labels += 1

    def handle_data(self, data: str) -> None:
        for anchor in self.anchors:
            anchor["text"].append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag != "a" or not self.anchors:
            return
        anchor = self.anchors.pop()
        a = anchor["attrs"]
        text = "".join(anchor["text"]).strip()
        if not (a.get("aria-label") or a.get("title") or text or anchor["named_img"]):
            self.anchor_issues.append(f"link without accessible name: href={a.get('href', '')[:80]}")


def audit_file(path: Path, label: str | None = None) -> list[str]:
    parser = ImageCollector()
    parser.feed(path.read_text(encoding="utf-8", errors="ignore"))
    issues: list[str] = []
    rel = label or path.name
    issues += [f"{rel}: {msg}" for msg in parser.anchor_issues]
    for img in parser.images:
        alt = img.get("alt")
        decorative = img.get("aria-hidden") == "true" or img.get("role") in {"presentation", "none"}
        if alt is None:
            issues.append(f"{rel}: <img> without alt: {img.get('src', '')[:80]}")
            continue
        if alt == "" and not decorative:
            issues.append(f"{rel}: empty alt without aria-hidden/role=presentation: {img.get('src', '')[:80]}")
        if alt and alt.strip().lower() in GENERIC_ALT:
            issues.append(f"{rel}: generic alt {alt!r}: {img.get('src', '')[:60]}")
        if alt and FILENAME_ALT.search(alt.strip()):
            issues.append(f"{rel}: filename-like alt {alt!r}")
        if len(alt.strip()) == 1 and not decorative:
            issues.append(f"{rel}: one-character alt {alt!r}")
        if decorative and alt:
            issues.append(f"{rel}: aria-hidden image with non-empty alt {alt!r}")
        if img.get("fetchpriority") == "high" and img.get("loading") == "lazy":
            issues.append(f"{rel}: LCP image marked lazy: {img.get('src', '')[:60]}")
    for svg in parser.svgs:
        if svg.get("role") == "img":
            label = svg.get("aria-label", "").strip()
            labelledby = svg.get("aria-labelledby", "").split()
            if not label and not (labelledby and all(i in parser.ids for i in labelledby)):
                issues.append(f"{rel}: role=img SVG without a resolvable name")
        elif svg.get("aria-hidden") != "true":
            issues.append(f"{rel}: SVG neither role=img nor aria-hidden")
    for inp in parser.inputs:
        if not inp.get("alt"):
            issues.append(f"{rel}: <input type=image> without alt")
    return issues


def audit(dist: Path = DEFAULT_DIST) -> dict[str, Any]:
    pages = sorted(dist.rglob("*.html"))
    issues: list[str] = []
    for page in pages:
        issues += audit_file(page, str(page.relative_to(dist)))
    kinds = Counter(i.split(": ", 1)[1].split(":", 1)[0].strip() for i in issues)
    return {"pages": len(pages), "issues": issues, "kind_counts": dict(kinds)}


def render_report(result: dict[str, Any]) -> str:
    lines = [
        "# 图片无障碍审计（alt / SVG 名称）",
        "",
        "> 由 `scripts/a11y_image_audit.py` 对真实构建产物生成；CI 在构建后执行 `--check`，有问题即失败。",
        "",
        f"- 页面数：**{result['pages']}**",
        f"- 问题数：**{len(result['issues'])}**",
        "",
        "## 规则",
        "",
        "- `<img>` 必须有 `alt`；空 alt 仅允许用于显式装饰图（`aria-hidden` 或 `role=presentation`）。",
        "- alt 不得是通用词（image/图片/示意图…）、文件名或单字。",
        "- `role=\"img\"` 的 SVG 必须有非空 `aria-label` 或可解析的 `aria-labelledby`；否则必须 `aria-hidden=\"true\"`。",
        "- `<input type=\"image\">` 必须有 alt。",
        "",
        "## 问题清单",
        "",
    ]
    if result["issues"]:
        lines += [f"- {issue}" for issue in result["issues"][:200]]
        if len(result["issues"]) > 200:
            lines.append(f"- …共 {len(result['issues'])} 条")
    else:
        lines.append("无。所有图片都有可解释的替代文本或明确的装饰标记。")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=DEFAULT_DIST)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    if not args.dist.exists():
        print(f"missing build output: {args.dist}", file=sys.stderr)
        return 2
    result = audit(args.dist)
    report = render_report(result)
    if args.write:
        REPORT_PATH.write_text(report, encoding="utf-8")
        print(f"wrote {REPORT_PATH.relative_to(ROOT)}")
    if args.check:
        actual = REPORT_PATH.read_text(encoding="utf-8") if REPORT_PATH.exists() else ""
        if actual != report:
            print(f"STALE: {REPORT_PATH.relative_to(ROOT)} — run --write", file=sys.stderr)
            return 1
        if result["issues"]:
            for issue in result["issues"][:20]:
                print(f"A11Y: {issue}", file=sys.stderr)
            return 1
        print(f"OK: {result['pages']} pages, every image has a name or is explicitly decorative")
    if not args.write and not args.check:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
