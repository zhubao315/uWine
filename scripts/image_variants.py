"""WebP variant generation and validation (R56, 2026-12-21).

Generates optimized WebP variants for every raster image under
apps/site/public/images and records them in data/seed/image-variants.json.
GitHub Pages serves static files, so variants are pre-generated at author time
and committed; the site build only reads the manifest.

    python3 scripts/image_variants.py --write   # needs Pillow (author machine)
    python3 scripts/image_variants.py --check   # stdlib only, used in CI

--check verifies: every raster has at least one variant, every variant exists,
is a real WebP, is smaller than its source and has the recorded width.
No image is ever downloaded or replaced; the original stays the fallback.
"""

from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "apps" / "site" / "public"
MANIFEST = ROOT / "data" / "seed" / "image-variants.json"

# Author-time targets. Widths are source widths we actually display at.
TARGETS = [
    {"glob": "images/hero/*.jpg", "widths": [480, 960], "quality": 70},
    {"glob": "images/grapes/*.jpg", "widths": [700], "quality": 72},
]


def load_manifest(path: Path = MANIFEST) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def webp_info(path: Path) -> tuple[int, int] | None:
    data = path.read_bytes()[:30]
    if len(data) < 30 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        return None
    if data[12:16] == b"VP8X":
        return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
    if data[12:16] == b"VP8 ":
        w, h = struct.unpack("<HH", data[26:30])
        return w & 0x3FFF, h & 0x3FFF
    return None


def raster_files() -> list[Path]:
    return sorted(p for p in (PUBLIC / "images").rglob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png"})


def check(manifest: dict[str, Any] | None = None) -> list[str]:
    manifest = manifest or load_manifest()
    variants = manifest.get("variants", {})
    fallback = manifest.get("fallback_only", {})
    errors: list[str] = []
    for path in raster_files():
        rel = "/" + str(path.relative_to(PUBLIC))
        entries = variants.get(rel)
        if not entries:
            if fallback.get(rel):
                continue
            errors.append(f"no WebP variant registered for {rel}")
            continue
        for entry in entries:
            out = PUBLIC / entry["file"].lstrip("/")
            if not out.exists():
                errors.append(f"missing variant file {entry['file']}")
                continue
            info = webp_info(out)
            if not info:
                errors.append(f"not a WebP file: {entry['file']}")
                continue
            if info[0] != entry["width"]:
                errors.append(f"width mismatch for {entry['file']}: {info[0]} != {entry['width']}")
            if out.stat().st_size >= path.stat().st_size:
                errors.append(f"variant not smaller than source: {entry['file']}")
    for source in variants:
        if not (PUBLIC / source.lstrip("/")).exists():
            errors.append(f"manifest references missing source {source}")
    return errors


def generate() -> dict[str, Any]:
    try:
        from PIL import Image
    except ImportError as exc:  # pragma: no cover - author machine only
        raise SystemExit("Pillow is required to generate variants: pip install Pillow") from exc

    variants: dict[str, list[dict[str, Any]]] = {}
    fallback_only: dict[str, str] = {}
    for target in TARGETS:
        for path in sorted(PUBLIC.glob(target["glob"])):
            rel = "/" + str(path.relative_to(PUBLIC))
            image = Image.open(path).convert("RGB")
            entries: list[dict[str, Any]] = []
            for width in target["widths"]:
                width = min(width, image.width)
                height = round(image.height * width / image.width)
                resized = image.resize((width, height), Image.LANCZOS)
                stem = path.stem
                out_rel = f"/{path.parent.relative_to(PUBLIC).as_posix()}/{stem}-{width}w.webp"
                out = PUBLIC / out_rel.lstrip("/")
                resized.save(out, format="WEBP", quality=target["quality"], method=6)
                if out.stat().st_size >= path.stat().st_size:
                    out.unlink()
                    fallback_only[rel] = "WebP 压缩后不小于原 JPG，保留原图回退"
                    continue
                entries.append(
                    {
                        "file": out_rel,
                        "format": "webp",
                        "width": width,
                        "height": height,
                        "bytes": out.stat().st_size,
                    }
                )
            variants[rel] = entries
    payload = {
        "meta": {
            "version": 1,
            "generated_by": "scripts/image_variants.py",
            "generated_at": "2026-12-21",
            "note": "预生成 WebP 变体：GitHub Pages 为静态托管，构建期不转换图片。原图保留为回退。",
        },
        "variants": variants,
        "fallback_only": fallback_only,
    }
    MANIFEST.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    if args.write:
        payload = generate()
        print(f"wrote {MANIFEST.relative_to(ROOT)} ({len(payload['variants'])} sources)")
    if args.check:
        errors = check()
        if errors:
            for err in errors[:20]:
                print(f"IMAGE VARIANT: {err}", file=sys.stderr)
            return 1
        manifest = load_manifest()
        total = sum(len(v) for v in manifest["variants"].values())
        saved = 0
        for source, entries in manifest["variants"].items():
            src_bytes = (PUBLIC / source.lstrip("/")).stat().st_size
            for entry in entries:
                saved += src_bytes - entry["bytes"]
        print(f"OK: {len(manifest['variants'])} sources, {total} WebP variants, ~{saved // 1024} KB smaller than their sources")
    if not args.write and not args.check:
        print(json.dumps(load_manifest()["meta"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
