#!/usr/bin/env python3
"""Process the local BetterWine archive (BaiduNetdisk mirror) into
website-usable assets + a catalogue manifest.

Source (read-only): /home/hermes/BaiduNetdisk/Zhu_Bao/BetterWine
Outputs (repo):
  data/assets/betterwine/manifest.json          (every file, classified)
  data/assets/betterwine/transcripts/{slug}.txt (Jumilla subtitle docx texts)
  apps/site/public/assets/betterwine-jumilla/{slug}/poster.jpg (video frames)
  docs/data-governance/betterwine-catalog.md    (human-readable catalogue)

Rules: .part files are incomplete downloads (registered, never processed).
Price sheets and PII-bearing images are internal-only (never published).
PDF/PPTX full text is NOT republished; only bibliographic metadata + snippets.
Requires: pypdf (pip --target pylibs) + imageio-ffmpeg binary (see /app tmp
pylibs in the original run; override FFMPEG env var).
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import unescape

ROOT = Path(__file__).resolve().parents[1]
SRC = Path(os.environ.get("BETTERWINE_SRC", "/home/hermes/BaiduNetdisk/Zhu_Bao/BetterWine"))
PYLIBS = Path(os.environ.get("PYLIBS", "/app/.hermes/tmp/opencode/pylibs"))
if PYLIBS.exists():
    sys.path.insert(0, str(PYLIBS))
FFMPEG = os.environ.get(
    "FFMPEG",
    str(PYLIBS / "imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2"),
)

OUT_MANIFEST = ROOT / "data/assets/betterwine/manifest.json"
OUT_TRANSCRIPTS = ROOT / "data/assets/betterwine/transcripts"
OUT_POSTERS = ROOT / "apps/site/public/assets/betterwine-jumilla"
OUT_CATALOG = ROOT / "docs/data-governance/betterwine-catalog.md"
OUT_FACTS = Path("/app/.hermes/tmp/opencode/betterwine-facts.json")

JUMILLA_WINERIES = [
    # (num, slug, en, zh)
    (1, "bleda", "Bodegas Bleda", "布莱达酒庄"),
    (2, "silvano-garcia", "Bodegas Silvano García", "西尔瓦诺·加西亚酒庄"),
    (3, "salzillo", "Bodegas Salzillo", "萨尔西罗酒庄"),
    (4, "pio-del-ramo", "Bodegas Pío del Ramo", "比奥拉莫酒庄"),
    (5, "delampa", "Bodegas Delampa", "德兰帕酒庄"),
    (6, None, None, None),
    (7, None, None, None),
    (8, None, None, None),
    (9, None, None, None),
    (10, "parajes-del-valle", "Parajes del Valle", "山谷之地酒庄"),
    (11, "cerron", "Bodegas Cerrón", "塞隆酒庄"),
    (12, "alceno", "Bodegas Alceño", "阿尔塞尼奥酒庄"),
    (13, "garcia-carrion", "J. García Carrión", "加西亚·卡里翁酒庄"),
    (14, "vina-elena", "Bodegas Viña Elena", "维娜·埃琳娜酒庄"),
    (15, "torrecastillo", "Bodegas Torrecastillo", "托雷卡斯蒂略酒庄"),
    (16, "esencia", "Esencia Wines", "埃森西亚精华酒庄"),
    (17, "carchelo", "Bodegas Carchelo", "卡尔切洛酒庄"),
    (18, "sierra-norte", "Bodegas Sierra Norte", "北塞拉酒庄"),
    (19, "asensio-carcelen", "Viñedos y Bodegas Asensio Carcelén", "阿森西奥·卡塞伦酒庄"),
    (20, "luzon", "Bodegas Luzón", "鲁颂酒庄"),
]
GRAPE_KEYWORDS = [
    ("Monastrell", ["monastrell", "莫纳斯特雷尔"]),
    ("Syrah", ["syrah", "西拉"]),
    ("Garnacha", ["garnacha", "歌海娜"]),
    ("Tempranillo", ["tempranillo", "丹魄"]),
    ("Cabernet Sauvignon", ["cabernet sauvignon", "赤霞珠"]),
    ("Merlot", ["merlot", "梅洛"]),
    ("Petit Verdot", ["petit verdot", "小维多"]),
    ("Macabeo", ["macabeo", "玛卡贝奥"]),
    ("Airén", ["airén", "艾伦"]),
    ("Chardonnay", ["chardonnay", "霞多丽"]),
]

# Manual classification for files by exact filename (viewed/known content).
MANUAL = {
    "微信图片_20210617160341.jpg": ("internal-price-sheet", "Finca Abril 酒款价格/技术单页长图（2021）"),
    "微信图片_20210617160425.jpg": ("internal-price-sheet", "Eguren Ugarte 酒款价格单页长图（2021）"),
    "李晶 20211115.jpg": ("internal-price-sheet", "圣焱恒达意大利酒价格表（2021-11）"),
    "李晶 20211115_20211226_173058.jpg": ("internal-price-sheet", "圣焱恒达价格表另一裁切版（与上一份同源）"),
    "微信图片_20210630093958.jpg": ("internal-pii", "MÉDIVINUM 名片照片（含私人电话/邮箱，禁止公开）"),
}


def md5_of(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def docx_text(path: Path) -> str:
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", "ignore")
    xml = xml.replace("</w:p>", "\n")
    txt = re.sub(r"<[^>]+>", "", xml)
    return re.sub(r"\n{2,}", "\n", unescape(txt)).strip()


def pptx_snippet(path: Path, limit=600) -> str:
    texts = []
    with zipfile.ZipFile(path) as z:
        for name in sorted(z.namelist()):
            if re.match(r"ppt/slides/slide\d+\.xml", name):
                xml = z.read(name).decode("utf-8", "ignore")
                texts.append(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", xml)))
                if sum(len(t) for t in texts) > limit:
                    break
    return " ".join(texts)[:limit]


def pdf_info(path: Path):
    from pypdf import PdfReader

    r = PdfReader(str(path))
    meta = r.metadata or {}
    snippet = ""
    try:
        snippet = (r.pages[0].extract_text() or "")[:500]
    except Exception:
        pass
    return {
        "pages": len(r.pages),
        "pdf_title": (meta.get("/Title") or "").strip() or None,
        "snippet": re.sub(r"\s+", " ", snippet),
    }


def probe_video(path: Path):
    out = subprocess.run(
        [FFMPEG, "-hide_banner", "-i", str(path)],
        capture_output=True, text=True, timeout=120,
    )
    err = out.stderr
    dur = None
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", err)
    if m:
        dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    res = re.search(r"(\d{3,4})x(\d{3,4})", err)
    return {"duration_sec": round(dur, 1) if dur else None,
            "resolution": f"{res.group(1)}x{res.group(2)}" if res else None}


def make_poster(path: Path, dest: Path, duration_sec):
    dest.parent.mkdir(parents=True, exist_ok=True)
    at = max(5.0, (duration_sec or 60) * 0.25)
    subprocess.run(
        [FFMPEG, "-hide_banner", "-loglevel", "error", "-ss", f"{at:.1f}",
         "-i", str(path), "-frames:v", "1", "-vf", "scale=960:-2", "-q:v", "3", str(dest)],
        check=True, timeout=300,
    )
    return dest.exists()


def classify(rel: str, name: str) -> tuple[str, str, str]:
    """Return (collection, website_use, note)."""
    if name in MANUAL:
        kind, note = MANUAL[name]
        return kind, "internal-only", note
    low = name.lower()
    if "价格" in name or "报价" in name or "经销价" in name:
        return "price-list", "internal-only", "经销价格表（时效性，禁止公开）"
    if "威士忌" in name or "奶酪" in name:
        return "off-topic", "archive-only", "非葡萄酒主题，仅归档"
    if "胡米亚" in rel and "JUMILLA" in rel.upper():
        return "jumilla-video", "poster+transcript+link", "胡米亚产区酒庄带字幕视频"
    if rel.startswith("德国/"):
        return "germany-tech-sheet", "bibliographic", "德国酒庄酒款技术单页（已集成 winery-thorle）"
    if rel.startswith("南法/"):
        return "south-france", "bibliographic", "南法来源资料"
    if low.endswith((".pptx",)) or name.endswith(".pdf"):
        return "course-or-brochure", "bibliographic", "课程/酒庄册：只登记书目与主题，不发布全文"
    return "misc", "review", "待人工复核用途"


def main():
    files = sorted(p for p in SRC.rglob("*") if p.is_file())
    entries = []
    transcripts = {}

    # jumilla folder -> slug resolution
    by_num = {n: s for n, s, _e, _z in JUMILLA_WINERIES if s}

    def jumilla_slug(rel: str):
        # Segment-wise: "16-20" is a range folder, not winery 16.
        for seg in rel.split("/"):
            m = re.match(r"^(\d+)\s*-\s*(.*)$", seg)
            if m and not m.group(2)[:1].isdigit():
                slug = by_num.get(int(m.group(1)))
                if slug:
                    return slug
        if "DO Jumilla Ecologica" in rel:
            return "jumilla-region"
        return None

    for p in files:
        rel = str(p.relative_to(SRC))
        ext = p.suffix.lower().lstrip(".")
        entry = {
            "source_path": rel,
            "filename": p.name,
            "ext": ext,
            "size_mb": round(p.stat().st_size / 1e6, 2),
            "status": "incomplete-part" if str(p).endswith(".part") else "complete",
        }
        collection, use, note = classify(rel, p.name)
        entry.update({"collection": collection, "website_use": use, "note": note})
        if p.stat().st_size < 60_000_000 and not str(p).endswith(".part"):
            try:
                entry["md5"] = md5_of(p)
            except Exception as e:
                entry["md5_error"] = str(e)
        try:
            if ext == "pdf" and entry["status"] == "complete":
                entry.update(pdf_info(p))
            elif ext == "pptx":
                entry["snippet"] = pptx_snippet(p)
            elif ext == "docx":
                txt = docx_text(p)
                entry["text_chars"] = len(txt)
                slug = jumilla_slug(rel)
                if slug:
                    OUT_TRANSCRIPTS.mkdir(parents=True, exist_ok=True)
                    (OUT_TRANSCRIPTS / f"{slug}.txt").write_text(txt, encoding="utf-8")
                    entry["transcript"] = f"data/assets/betterwine/transcripts/{slug}.txt"
                    hits = {g: sum(txt.lower().count(k) for k in kws) for g, kws in GRAPE_KEYWORDS}
                    transcripts[slug] = {"grapes_mentioned": {g: c for g, c in hits.items() if c},
                                         "chars": len(txt), "head": txt[:1200]}
            elif ext in ("jpg", "jpeg"):
                from PIL import Image
                with Image.open(p) as im:
                    entry["dimensions"] = f"{im.width}x{im.height}"
            elif ext in ("mov", "mp4") and entry["status"] == "complete":
                probe = probe_video(p)
                entry.update(probe)
                slug = jumilla_slug(rel)
                if slug and probe.get("duration_sec"):
                    dest = OUT_POSTERS / slug / "poster.jpg"
                    if make_poster(p, dest, probe["duration_sec"]):
                        entry["poster"] = f"/assets/betterwine-jumilla/{slug}/poster.jpg"
        except Exception as e:
            entry["extract_error"] = f"{type(e).__name__}: {e}"
        entries.append(entry)
        print(f"[{len(entries):3d}] {entry['status']:18s} {rel[:80]}")

    # duplicate groups by md5
    by_md5 = {}
    for e in entries:
        if e.get("md5"):
            by_md5.setdefault(e["md5"], []).append(e["source_path"])
    dup_groups = {k: v for k, v in by_md5.items() if len(v) > 1}
    for e in entries:
        if e.get("md5") in dup_groups:
            e["duplicate_of"] = [x for x in dup_groups[e["md5"]] if x != e["source_path"]]

    missing = [
        {"num": n, "slug": s, "en": en, "zh": zh}
        for n, s, en, zh in JUMILLA_WINERIES if s is None
    ]
    manifest = {
        "source_root": str(SRC),
        "generated_note": "Regenerate with scripts/process_betterwine.py after downloads complete.",
        "total_files": len(entries),
        "complete": sum(1 for e in entries if e["status"] == "complete"),
        "incomplete_part": sum(1 for e in entries if e["status"] != "complete"),
        "duplicate_groups": dup_groups,
        "jumilla_missing_download": missing,
        "entries": entries,
    }
    OUT_MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    OUT_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    OUT_FACTS.write_text(json.dumps(transcripts, ensure_ascii=False, indent=1), encoding="utf-8")

    # Human-readable catalogue (inventory only; no full texts republished)
    lines = [
        "# BetterWine 归档资料编目（BaiduNetdisk/Zhu_Bao）",
        "",
        f"> 来源（只读）：`{SRC}` · 共 {len(entries)} 个文件（完整 "
        f"{manifest['complete']} / 未下完 .part {manifest['incomplete_part']}）· "
        "再下载完成后重跑 `scripts/process_betterwine.py` 更新。",
        "> 权利规则：视频海报（单帧）与字幕转录为本站素材；PDF/PPTX 仅登记书目不发布全文；"
        "价格表与含个人信息图片内部保管禁止公开。",
        "",
        "## 按收藏分区",
        "",
    ]
    from collections import Counter
    for coll, cnt in Counter(e["collection"] for e in entries).most_common():
        lines.append(f"- `{coll}`：{cnt} 个")
    lines += ["", "## 未下完（.part，待下载完成后重跑脚本）", ""]
    for e in entries:
        if e["status"] != "complete":
            lines.append(f"- `{e['source_path']}`（{e['size_mb']} MB）")
    lines += ["", "## 尚未下载到（胡米亚酒庄编号缺口）", ""]
    for m in missing:
        lines.append(f"- 编号 {m['num']}：目录不存在，名称待下载后确认")
    lines += [
        "",
        "## 逐文件清单",
        "",
        "| # | 文件（相对路径） | MB | 状态 | 收藏分区 | 网站用途 | 备注 |",
        "|---|---|---|---|---|---|---|",
    ]
    for i, e in enumerate(entries, 1):
        note = (e.get("note") or "").replace("|", "/")
        dup = f"；重复副本：{'; '.join(e['duplicate_of'])}" if e.get("duplicate_of") else ""
        lines.append(
            f"| {i} | `{e['source_path']}` | {e['size_mb']} | {e['status']} | {e['collection']} | {e['website_use']} | {note}{dup} |"
        )
    OUT_CATALOG.parent.mkdir(parents=True, exist_ok=True)
    OUT_CATALOG.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("manifest:", OUT_MANIFEST)
    print("catalog:", OUT_CATALOG)
    print("facts:", OUT_FACTS)


if __name__ == "__main__":
    main()
