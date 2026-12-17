#!/usr/bin/env python3
"""Repair knowledge article JSON files with raw control characters inside strings.

The R45 batch writer emitted literal newlines/tabs inside the `body` string value,
which is invalid JSON. This script re-escapes those control characters in place.

Usage:
    python3 scripts/repair_knowledge_json.py            # dry-run report
    python3 scripts/repair_knowledge_json.py --apply    # write fixes
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

KNOWLEDGE_DIR = Path(__file__).resolve().parent.parent / "data" / "seed" / "knowledge"


VALID_ESCAPES = set('"\\/bfnrtu')


def fix_invalid_escapes(raw: str) -> tuple[str, int]:
    """Escape backslashes that precede a character which cannot start an escape.

    The R45 writer sometimes emitted a lone `\\` (e.g. right after a code-fence),
    producing sequences like ``\\<newline>`` that JSON rejects. Doubling those
    backslashes makes them literal, which is what the author intended.
    """
    out: list[str] = []
    fixed = 0
    i = 0
    n = len(raw)
    while i < n:
        ch = raw[i]
        if ch == "\\" and i + 1 < n:
            nxt = raw[i + 1]
            if nxt in VALID_ESCAPES:
                out.append(ch)
                out.append(nxt)
                i += 2
                continue
            # invalid escape -> double the backslash
            out.append("\\\\")
            fixed += 1
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out), fixed


def repair_text(raw: str) -> tuple[str, int]:
    """Escape raw control characters that appear inside JSON string values.

    Strategy: walk the text tracking whether we are inside a string. When a raw
    newline/tab/CR is found inside a string, replace it with its escape sequence.
    Structural newlines (between tokens) are left alone.
    """
    out: list[str] = []
    in_string = False
    escapes = 0
    i = 0
    n = len(raw)

    while i < n:
        ch = raw[i]

        if in_string:
            if ch == "\\":
                # keep escape sequence intact
                out.append(ch)
                if i + 1 < n:
                    out.append(raw[i + 1])
                    i += 2
                    continue
                i += 1
                continue
            if ch == '"':
                in_string = False
                out.append(ch)
                i += 1
                continue
            if ch == "\n":
                out.append("\\n")
                escapes += 1
                i += 1
                continue
            if ch == "\r":
                # normalise CRLF inside strings
                out.append("\\n" if i + 1 < n and raw[i + 1] == "\n" else "")
                if i + 1 < n and raw[i + 1] == "\n":
                    i += 1
                escapes += 1
                i += 1
                continue
            if ch == "\t":
                out.append("\\t")
                escapes += 1
                i += 1
                continue
            out.append(ch)
            i += 1
            continue

        # outside string
        if ch == '"':
            in_string = True
        out.append(ch)
        i += 1

    return "".join(out), escapes


def main() -> int:
    apply = "--apply" in sys.argv
    files = sorted(KNOWLEDGE_DIR.glob("*.json"))
    fixed, broken_ok, already_good = [], [], []

    for path in files:
        raw = path.read_text(encoding="utf-8")
        try:
            json.loads(raw)
            already_good.append(path.name)
            continue
        except json.JSONDecodeError:
            pass

        # Order matters: invalid escapes must be neutralised BEFORE we decide
        # which backslashes are part of a valid escape sequence.
        repaired, esc2 = fix_invalid_escapes(raw)
        repaired, count = repair_text(repaired)
        count += esc2
        try:
            data = json.loads(repaired)
        except json.JSONDecodeError as exc:
            broken_ok.append((path.name, str(exc)))
            continue

        # Re-serialise canonically so the file is stable and diffable.
        canonical = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        if apply:
            path.write_text(canonical, encoding="utf-8")
        fixed.append((path.name, count))

    print(f"Scanned {len(files)} knowledge JSON files.")
    print(f"  already valid : {len(already_good)}")
    print(f"  repairable    : {len(fixed)}")
    if broken_ok:
        print(f"  STILL BROKEN  : {len(broken_ok)}")

    if fixed:
        print("\nRepairable files (raw control chars escaped):")
        for name, count in fixed:
            print(f"  {name:16s} ~{count} escapes")

    if broken_ok:
        print("\nCould not auto-repair:")
        for name, err in broken_ok:
            print(f"  {name}: {err}")

    if apply and fixed:
        print(f"\nApplied fixes to {len(fixed)} files.")
    elif fixed:
        print("\nDry-run only. Re-run with --apply to write.")

    return 1 if broken_ok else 0


if __name__ == "__main__":
    raise SystemExit(main())