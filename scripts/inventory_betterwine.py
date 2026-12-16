#!/usr/bin/env python3
"""Inventory /data/BetterWine: extract text samples, classify, manifest.

Outputs:
- docs/qa/betterwine-inventory.json (manifest: no full texts, no prices)
- /tmp/betterwine-text/<slug>.txt (extracted text for processing; NOT committed)
Price lists are classified and skipped for text extraction by design.
Run: python3 scripts/inventory_betterwine.py
"""
from __future__ import annotations

import html
import json
import re
import zipfile
from pathlib import Path

SRC = Path("/data/BetterWine")
OUT_TXT = Path("/tmp/betterwine-text")
ROOT = Path(__file__).resolve().parents[1]

PRICE_WORDS = ("价格", "报价", "经销价", "价表", "价v")
OFFTOPIC_WORDS = ("威士忌", "奶酪", "whisky", "cheese")

CATEGORY_RULES = [
    ("price-excluded", PRICE_WORDS),
    ("off-topic", OFFTOPIC_WORDS),
    ("winery", ("酒庄", "酒廠", "酒厂", "庄园", "画册", "简介")),
    ("region-masterclass", ("产区", "里奥哈", "Rioja", "西西里", "Sicilia", "贺兰山", "阿根廷", "马尔贝克", "杜埃罗", "卢埃达", "南法", "MASTERCLASS", "大师班")),
    ("winemaking-tech", ("Seminar", "Tech", "酿造", "工艺", "讲义", "峰会")),
]


def classify(name: str, sample: str) -> str:
    hay = name + " " + sample[:2000]
    for cat, words in CATEGORY_RULES:
        if any(w.lower() in hay.lower() for w in words):
            return cat
    return "unknown"


def pptx_texts(path: Path) -> tuple[int, str]:
    z = zipfile.ZipFile(path)
    slides = sorted(
        [n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)],
        key=lambda s: int(re.search(r"\d+", s).group()),
    )
    chunks = []
    for s in slides:
        x = z.read(s).decode("utf-8", "ignore")
        ts = [html.unescape(t).strip() for t in re.findall(r"<a:t>([^<]*)</a:t>", x) if t.strip()]
        chunks.append(f"\n===== {s} =====\n" + " | ".join(ts))
    return len(slides), "\n".join(chunks)


def pdf_sample(path: Path, pages: int = 8) -> tuple[int, str]:
    import pdfplumber

    parts = []
    with pdfplumber.open(path) as pdf:
        total = len(pdf.pages)
        for page in pdf.pages[:pages]:
            try:
                parts.append(page.extract_text() or "")
            except Exception:
                parts.append("")
    return total, "\n".join(parts)


def slugify(name: str) -> str:
    s = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff]+", "-", Path(name).stem).strip("-")
    return s[:60] or "file"


def main() -> int:
    OUT_TXT.mkdir(parents=True, exist_ok=True)
    manifest = []
    for path in sorted(SRC.rglob("*")):
        if not path.is_file():
            continue
        rel = str(path.relative_to(SRC))
        ext = path.suffix.lower().lstrip(".")
        entry: dict = {"file": rel, "ext": ext, "bytes": path.stat().st_size}
        is_price = any(w in rel for w in PRICE_WORDS)
        try:
            if ext == "pptx":
                count, text = pptx_texts(path)
                entry["pages"] = count
            elif ext == "pdf":
                count, text = pdf_sample(path)
                entry["pages"] = count
            elif ext in ("jpg", "jpeg", "png"):
                from PIL import Image

                with Image.open(path) as im:
                    entry["dimensions"] = list(im.size)
                text = ""
            else:
                text = ""
        except Exception as exc:  # noqa: BLE001
            entry["error"] = f"{type(exc).__name__}: {exc}"
            text = ""
        sample = "" if is_price else text[:4000]
        entry["category"] = classify(rel, sample)
        entry["text_chars"] = 0 if is_price else len(text)
        if text and not is_price:
            txt_path = OUT_TXT / f"{slugify(rel)}.txt"
            txt_path.write_text(text, encoding="utf-8")
            entry["text_file"] = str(txt_path)
        manifest.append(entry)
        print(f"{entry['category']:18s} {rel} pages={entry.get('pages')} chars={entry['text_chars']}")

    out = ROOT / "docs" / "qa" / "betterwine-inventory.json"
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nManifest: {out.relative_to(ROOT)} ({len(manifest)} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
