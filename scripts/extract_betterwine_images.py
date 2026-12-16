#!/usr/bin/env python3
"""Extract BetterWine deck/PDF imagery into site assets (web-sized JPEGs).

Sources (user-provided, /data/BetterWine):
- PPTX decks: Donnafugata, El Coto （雄鹿堡）, Spain Duero/Rueda masterclass
  -> selected slides' raster photos.
- Single/multi-page PDFs rendered with Ghostscript: Thörle wine sheets (15),
  Vineland Canada (p1-2), Domaine Boudau (p1, p4), Cono Sur (p1),
  Misty Cove (p1), Val des Pins (p3/p11/p13/p14).
Person-portrait pages are deliberately excluded from galleries.
Run: python3 scripts/extract_betterwine_images.py
"""
from __future__ import annotations

import io
import json
import re
import subprocess
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = Path("/data/BetterWine")
PUBLIC = ROOT / "apps" / "site" / "public" / "assets"

PPTX_JOBS = [
    ("Donnafugata-资料中文.pptx", "donnafugata", [3, 10, 13, 16, 18, 21]),
    ("雄鹿堡.pptx", "el-coto", [4, 6, 11, 19, 21]),
    ("西班牙精品葡萄酒入门讲座 杜埃罗河岸和卢埃达(1).pptx", "duero-rueda", [17, 18, 22, 23]),
]

PDF_JOBS = [
    ("加拿大威兰德酒庄.pdf", "vineland", [(1, 1), (2, 2)]),
    ("法国宝豆酒庄.pdf", "boudau", [(1, 1), (4, 4)]),
    ("【丰德酒业】柯诺苏2019.03.pdf", "cono-sur", [(1, 1)]),
    ("雾湾酒庄介绍-中文版.pdf", "misty-cove", [(1, 1)]),
    ("南法/VP酒庄.pdf", "val-des-pins", [(3, 3), (11, 11), (13, 13), (14, 14)]),
]

THORLE_FILES = [
    "地狱园干型雷司令.pdf", "地狱园雷司令贵腐逐串精选.pdf", "地狱园雷司令逐串精选.pdf",
    "地狱园黑皮诺.pdf", "城堡山园施埃博逐串精选.pdf", "预言园干型雷司令.pdf",
    "预言园黑皮诺.pdf", "村级干型雷司令.pdf", "村级黑皮诺.pdf", "酒庄级半干雷司令.pdf",
    "酒庄级干型雷司令.pdf", "酒庄级干型霞多丽.pdf", "酒庄级黑皮诺.pdf",
    "珍藏干型霞多丽.pdf", "雷司令晚收.pdf",
]


def slug(name: str) -> str:
    return re.sub(r"[^0-9A-Za-z]+", "-", Path(name).stem).strip("-").lower()[:40]


def save_jpeg(img: Image.Image, out: Path, max_px: int = 1200) -> int:
    img = img.convert("RGB")
    if max(img.size) > max_px:
        img.thumbnail((max_px, max_px))
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "JPEG", quality=82, optimize=True)
    return out.stat().st_size


def pptx_job(fname: str, out_slug: str, slides: list[int], manifest: dict) -> None:
    z = zipfile.ZipFile(SRC / fname)
    names = set(z.namelist())
    entries = []
    for sn in slides:
        rel = f"ppt/slides/_rels/slide{sn}.xml.rels"
        if rel not in names:
            continue
        targets = [t for t in re.findall(r'Target="([^"]+)"', z.read(rel).decode("utf-8", "ignore")) if "media/" in t]
        for idx, target in enumerate(targets):
            name = target.rsplit("/", 1)[-1]
            path = f"ppt/media/{name}"
            if path not in names or not name.lower().endswith((".jpg", ".jpeg", ".png")):
                continue
            raw = z.read(path)
            if len(raw) < 8000:
                continue
            try:
                img = Image.open(io.BytesIO(raw))
            except Exception:
                continue
            out_name = f"slide{sn}-{idx}-{name.rsplit('.', 1)[0]}.jpg"
            size = save_jpeg(img, PUBLIC / out_slug / out_name)
            entries.append({"file": f"/assets/{out_slug}/{out_name}", "slide": sn, "source_media": name, "bytes": size})
            print(f"{out_slug} slide{sn} {name} -> {out_name} ({size//1024}KB)")
    manifest[out_slug] = entries


def gs_render(pdf: Path, first: int, last: int) -> list[Path]:
    tmp = Path("/tmp/bw-render-run")
    tmp.mkdir(parents=True, exist_ok=True)
    for old in tmp.glob("page-*.jpg"):
        old.unlink()
    subprocess.run(
        ["gs", "-dNOPAUSE", "-dBATCH", "-sDEVICE=jpeg", "-r110",
         f"-dFirstPage={first}", f"-dLastPage={last}",
         "-sOutputFile=" + str(tmp / "page-%d.jpg"), str(pdf)],
        check=True, capture_output=True, timeout=300,
    )
    return sorted(tmp.glob("page-*.jpg"))


def pdf_job(fname: str, out_slug: str, pages: list[tuple[int, int]], manifest: dict) -> None:
    entries = []
    for first, last in pages:
        for i, rendered in enumerate(gs_render(SRC / fname, first, last)):
            out_name = f"page{first + i}.jpg"
            size = save_jpeg(Image.open(rendered), PUBLIC / out_slug / out_name)
            entries.append({"file": f"/assets/{out_slug}/{out_name}", "page": first + i, "bytes": size})
            print(f"{out_slug} p{first+i} -> {out_name} ({size//1024}KB)")
    manifest[out_slug] = entries


def thorle_jobs(manifest: dict) -> None:
    entries = []
    for i, fname in enumerate(THORLE_FILES, start=1):
        rendered = gs_render(SRC / "德国" / fname, 1, 1)
        if not rendered:
            continue
        out_name = f"sheet-{i:02d}.jpg"
        size = save_jpeg(Image.open(rendered[0]), PUBLIC / "thorle" / out_name, max_px=1000)
        entries.append({"file": f"/assets/thorle/{out_name}", "source": fname, "bytes": size})
        print(f"thorle {fname} -> {out_name} ({size//1024}KB)")
    manifest["thorle"] = entries


def main() -> int:
    manifest: dict = {}
    for fname, out_slug, slides in PPTX_JOBS:
        pptx_job(fname, out_slug, slides, manifest)
    for fname, out_slug, pages in PDF_JOBS:
        pdf_job(fname, out_slug, pages, manifest)
    thorle_jobs(manifest)
    out = ROOT / "data" / "seed" / "betterwine-media.json"
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total = sum(len(v) for v in manifest.values())
    print(f"Manifest: {out.relative_to(ROOT)} ({total} images)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
