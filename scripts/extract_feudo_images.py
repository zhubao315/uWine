#!/usr/bin/env python3
"""Extract Feudo Arancio PPT photography into the site asset folder.

Source: user-provided brand dinner deck
(/data/BetterWine/2_1_橙色庄园FEUDO ARANCIO 2022 01 wine dinner.pptx).
Only raster photos from selected slides are copied (resized to <=1200px,
JPEG q82); vector/.emf and tiny icons are skipped. Attribution note is
carried on the winery page ("品牌演示素材，用户提供").
Run: python3 scripts/extract_feudo_images.py [slides...]
"""
from __future__ import annotations

import io
import json
import re
import sys
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PPT = Path("/data/BetterWine/2_1_橙色庄园FEUDO ARANCIO 2022 01 wine dinner.pptx")
OUT_DIR = ROOT / "apps" / "site" / "public" / "assets" / "feudo-arancio"
SLIDES = [int(x) for x in sys.argv[1:]] or [5, 6, 7, 9, 16, 19]


def main() -> int:
    z = zipfile.ZipFile(PPT)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for sn in SLIDES:
        rels = z.read(f"ppt/slides/_rels/slide{sn}.xml.rels").decode("utf-8", "ignore")
        targets = [t for t in re.findall(r'Target="([^"]+)"', rels) if "media/" in t]
        entries = []
        for idx, target in enumerate(targets):
            media = "ppt/" + target.split("media/")[-1].join(["media/", ""]) if False else None
            name = target.rsplit("/", 1)[-1]
            path = f"ppt/media/{name}"
            if path not in z.namelist():
                continue
            if not name.lower().endswith((".jpg", ".jpeg", ".png")):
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
            entries.append({
                "file": f"/assets/feudo-arancio/{out_name}",
                "source_media": name,
                "slide": sn,
                "width": w,
                "height": h,
                "bytes": out_path.stat().st_size,
            })
            print(f"slide{sn} {name} {w}x{h} -> {out_name} ({out_path.stat().st_size//1024}KB)")
        manifest[str(sn)] = entries
    (ROOT / "data" / "seed" / "feudo-media.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Manifest: data/seed/feudo-media.json ({sum(len(v) for v in manifest.values())} images)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
