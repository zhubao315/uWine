#!/usr/bin/env python3
"""Check internal links in the built static site (dist/).

External URLs and same-page anchors are skipped. A link is valid if it
resolves to a file, a directory index, or a .html sibling inside dist/.
Exit code 1 with a printed list when any internal link is broken.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

HREF_RE = re.compile(r'(?:href|src)="([^"]+)"')


def resolve(dist: Path, link: str) -> bool:
    parsed = urlparse(link)
    path = unquote(parsed.path)
    if not path or path.startswith("//"):
        return True
    if path == "/":
        return (dist / "index.html").exists()
    rel = path.lstrip("/")
    # GitHub Pages project sites prepend /<repo-name>/; accept links both
    # with and without that base prefix by also trying the stripped path.
    rels = [rel]
    if "/" in rel:
        rels.append(rel.split("/", 1)[1])
    for r in rels:
        if not r:
            if (dist / "index.html").exists():
                return True
            continue
        candidates = [dist / r, dist / r / "index.html", dist / (r + ".html")]
        if any(c.exists() for c in candidates):
            return True
    return False


def main(argv=None) -> int:
    dist = Path(argv[1]) if argv and len(argv) > 1 else Path("apps/site/dist")
    if not dist.exists():
        print(f"dist not found: {dist} (build the site first)")
        return 2
    broken: list = []
    checked = 0
    for html in sorted(dist.rglob("*.html")):
        text = html.read_text(encoding="utf-8", errors="ignore")
        for link in HREF_RE.findall(text):
            if link.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:")):
                continue
            checked += 1
            if not resolve(dist, link):
                broken.append(f"{html.relative_to(dist)} -> {link}")
    if broken:
        print(f"BROKEN internal links ({len(broken)} of {checked} checked):")
        for item in broken:
            print(f" - {item}")
        return 1
    print(f"OK: {checked} internal links checked, none broken.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
