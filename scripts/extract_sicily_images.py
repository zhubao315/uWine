#!/usr/bin/env python3
"""Extract Sicily masterclass deck photography into site assets.

Source: user-provided 《西西里大师班ppt 北京.pptx》 (Wines of Sicilia DOC
educational deck). Selected slides only; resized to <=1200px JPEG.
Run: python3 scripts/extract_sicily_images.py
"""
from __future__ import annotations

import io
import json
import re
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PPT = Path("/data/BetterWine/西西里大师班ppt 北京.pptx")
OUT_DIR = ROOT / "apps" / "site" / "public" / "assets" / "sicily-masterclass"
SLIDES = [1, 3, 5, 10, 13, 18]


def main() -> int:
    z = zipfile.ZipFile(PPT)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for sn in SLIDES:
        rels = z.read(f"ppt/slides/_rels/slide{sn}.xml.rels").decode("utf-8", "ignore")
        targets = [t for t in re.findall(r'Target="([^"]+)"', rels) if "media/" in t]
        entries = []
        for idx, target in enumerate(targets):
            name = target.rsplit("/", 1)[-1]
            path = f"ppt/media/{name}"
            if path not in z.namelist() or not name.lower().endswith((".jpg", ".jpeg", ".png")):
                continue
            raw = z.read(path)
            if len(raw) < 8000:
                continue
            try:
                img = Image.open(io.BytesIO(raw)).convert("RGB")
            except Exception:
                continue
            w, h = img.size
            if max(w, h) > 1200:
                img.thumbnail((1200, 1200))
            out_name = f"slide{sn}-{idx}-{name.rsplit('.',1)[0]}.jpg"
            out_path = OUT_DIR / out_name
            img.save(out_path, "JPEG", quality=82, optimize=True)
            entries.append({"file": f"/assets/sicily-masterclass/{out_name}", "source_media": name, "slide": sn, "width": w, "height": h})
            print(f"slide{sn} {name} {w}x{h} -> {out_name}")
        manifest[str(sn)] = entries
    (ROOT / "data" / "seed" / "sicily-media.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Manifest: data/seed/sicily-media.json ({sum(len(v) for v in manifest.values())} images)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
