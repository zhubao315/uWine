#!/usr/bin/env python3
"""Generate outlined uWine lockups (wordmark + tagline as vector paths)."""
import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

OUT = "/data/obsidian/hermes/.runtime/uwine/docs/brand/final"
os.makedirs(OUT, exist_ok=True)

def glyph_path(font, ch):
    cmap = font.getBestCmap()
    gs = font.getGlyphSet()
    pen = SVGPathPen(gs)
    g = gs[cmap[ord(ch)]]
    g.draw(pen)
    return pen.getCommands(), g.width

def text_paths(fontfile, text, pixel_size, tracking=0.0):
    font = TTFont(fontfile)
    upm = font["head"].unitsPerEm
    scale = pixel_size / upm
    parts = []
    x = 0.0
    for ch in text:
        d, adv = glyph_path(font, ch)
        if d:
            parts.append((d, x * scale))
        x += adv + tracking
    return parts, x * scale, scale

SERIF_BOLD = "/usr/share/fonts/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/dejavu/DejaVuSans.ttf"

mark_group = """<g id="mark">
    <line x1="8" y1="36" x2="56" y2="36" stroke="{horizon}" stroke-width="4" stroke-linecap="round"/>
    <path d="M21 36 A11 11 0 0 1 43 36 Z" fill="{sun}"/>
    <path d="M15 16 V39 a17 17 0 0 0 34 0 V16" fill="none" stroke="{u}" stroke-width="7" stroke-linecap="round"/>
  </g>"""

def build(fname, ink, u_color, horizon_color, sun_color, tag_color=None, with_tagline=True):
    tag_color = tag_color or u_color
    wm, wm_w, wm_scale = text_paths(SERIF_BOLD, "uWine", 40)
    baseline = 47.0
    x0 = 80.0
    frags = []
    for d, dx in wm:
        frags.append(f'<path transform="translate({x0+dx:.2f} {baseline:.2f}) scale({wm_scale:.5f} {-wm_scale:.5f})" d="{d}" fill="{ink}"/>')
    tag = []
    tag_y = 0.0
    if with_tagline:
        tg, tg_w, tg_scale = text_paths(SANS, "WINE INTELLIGENCE", 11, tracking=140)
        tag_y = 63.0
        for d, dx in tg:
            tag.append(f'<path transform="translate({x0+2+dx:.2f} {tag_y:.2f}) scale({tg_scale:.5f} {-tg_scale:.5f})" d="{d}" fill="{tag_color}"/>')
    width = int(x0 + wm_w + 4)
    height = 72
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="uWine lockup (outlined)">
  <title>uWine — Wine Intelligence</title>
  <desc>Wordmark and tagline are outlined vector paths (DejaVu Serif Bold / DejaVu Sans, free-licensed stand-ins until the licensed brand serif is frozen in Round 04; re-outline then). Mark: u + Sunrise (concept A).</desc>
  {mark_group.format(horizon=horizon_color, sun=sun_color, u=u_color)}
{chr(10).join('  '+f for f in frags)}
{chr(10).join('  '+f for f in tag)}
</svg>
"""
    open(os.path.join(OUT, fname), "w").write(svg)
    print(fname, "width", width, "wordmark_w", round(wm_w, 1))

build("lockup.svg", ink="#263A34", u_color="#4F8066", horizon_color="#263A34", sun_color="#F2B544")
build("lockup-reversed.svg", ink="#FFF8EC", u_color="#FFF8EC", horizon_color="#FFF8EC", sun_color="#F2B544", tag_color="#F2B544")
print("done")
