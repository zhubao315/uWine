"""Secret scan for the public repository (R38, 2026-12-21).

Walks the working tree (skipping .git, node_modules, dist, caches) and looks
for credential-shaped strings: provider tokens, private keys and generic
secret assignments. Matches are masked before printing so the scanner itself
never leaks a secret into CI logs.

Usage:
    python3 scripts/security_scan.py            # JSON report
    python3 scripts/security_scan.py --check    # exit 1 when anything is found
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "node_modules", "dist", ".astro", "__pycache__", ".pytest_cache", ".venv", "venv"}
SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".woff", ".woff2", ".ttf", ".ico", ".zip", ".gz"}
MAX_BYTES = 2_000_000

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("github-token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("openai-key", re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{20,}\b")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    (
        "generic-secret",
        re.compile(r"(?i)\b(?:api[_-]?key|secret|token|password)\b\s*[:=]\s*[\"'][A-Za-z0-9_\-./+]{16,}[\"']"),
    ),
]


def iter_files(root: Path = ROOT) -> list[Path]:
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if path.suffix.lower() in SKIP_SUFFIXES:
            continue
        try:
            if path.stat().st_size > MAX_BYTES:
                continue
        except OSError:
            continue
        files.append(path)
    return files


def mask(value: str) -> str:
    return f"{value[:4]}…({len(value)} chars)"


def scan_file(path: Path) -> list[dict[str, Any]]:
    try:
        text = path.read_text(encoding="utf-8", errors="strict")
    except (UnicodeDecodeError, OSError):
        return []
    hits: list[dict[str, Any]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for kind, pattern in PATTERNS:
            for match in pattern.finditer(line):
                hits.append({"file": str(path), "line": lineno, "kind": kind, "match": mask(match.group(0))})
    return hits


def scan(root: Path = ROOT) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []
    for path in iter_files(root):
        for hit in scan_file(path):
            hit["file"] = str(Path(hit["file"]).relative_to(root))
            hits.append(hit)
    return hits


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    hits = scan(args.root)
    if args.check:
        if hits:
            for hit in hits:
                print(f"SECRET? {hit['file']}:{hit['line']} {hit['kind']} {hit['match']}", file=sys.stderr)
            return 1
        print(f"OK: no credential-shaped strings in {len(iter_files(args.root))} files")
    else:
        print(json.dumps({"hits": hits}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
