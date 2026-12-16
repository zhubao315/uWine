#!/usr/bin/env python3
"""Generate outlined uWine lockups with the bottle mark (V1c final).
Wordmark/tagline are fontTools-outlined paths (DejaVu stand-ins, OFL/free;
re-outline from the licensed brand serif once frozen)."""
import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

OUT = os.path.dirname(os.path.abspath(__file__))
SERIF_BOLD = "/usr/share/fonts/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/dejavu/DejaVuSans.ttf"

BOTTLE_PATH = "M27.5 3 h9 v4.5 h-1.8 v18 c4.2 1.2 7.9 3.4 10.3 6.7 1.8 2.4 2.5 5.3 2.5 8.8 V50 a7 7 0 0 1 -7 7 H23.5 a7 7 0 0 1 -7 -7 V41 c0 -3.5 0.7 -6.4 2.5 -8.8 2.4 -3.3 6.1 -5.5 10.3 -6.7 V8 h-1.8 Z"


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
    parts, x = [], 0.0
    for ch in text:
        d, adv = glyph_path(font, ch)
        if d:
            parts.append((d, x * scale))
        x += adv + tracking
    return parts, x * scale, scale


def build(fname, ink, bottle_fill, row_fill, tag_color):
    wm, wm_w, wm_scale = text_paths(SERIF_BOLD, "uWine", 40)
    baseline, x0 = 47.0, 80.0
    frags = [
        f'<path transform="translate({x0+dx:.2f} {baseline:.2f}) scale({wm_scale:.5f} {-wm_scale:.5f})" d="{d}" fill="{ink}"/>'
        for d, dx in wm
    ]
    tg, _tg_w, tg_scale = text_paths(SANS, "WINE INTELLIGENCE", 11, tracking=140)
    tag_y = 63.0
    frags += [
        f'<path transform="translate({x0+2+dx:.2f} {tag_y:.2f}) scale({tg_scale:.5f} {-tg_scale:.5f})" d="{d}" fill="{tag_color}"/>'
        for d, dx in tg
    ]
    width = int(x0 + wm_w + 4)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 72" role="img" aria-label="uWine lockup (outlined)">
  <title>uWine lockup — bottle mark</title>
  <desc>Wordmark/tagline outlined (DejaVu stand-ins pending licensed serif). Bottle mark: V1c final.</desc>
  <defs><clipPath id="lk-clip"><path d="{BOTTLE_PATH}"/></clipPath></defs>
  <path d="{BOTTLE_PATH}" fill="{bottle_fill}"/>
  <rect x="26" y="2" width="12" height="13" fill="#F2B544" clip-path="url(#lk-clip)"/>
  <rect x="21" y="44.4" width="22" height="2.4" rx="1.2" fill="{row_fill}"/>
  <rect x="24.5" y="50" width="15" height="2.4" rx="1.2" fill="{row_fill}" opacity="0.85"/>
  <path d="M25.5 44.4 A6.5 6.5 0 0 1 38.5 44.4 Z" fill="#F2B544"/>
{chr(10).join('  ' + f for f in frags)}
</svg>
"""
    open(os.path.join(OUT, fname), "w").write(svg)
    print(fname, "width", width)


build("lockup.svg", ink="#263A34", bottle_fill="#4F8066", row_fill="#FFF8EC", tag_color="#4F8066")
build("lockup-reversed.svg", ink="#FFF8EC", bottle_fill="#FFF8EC", row_fill="#263A34", tag_color="#F2B544")
print("done")
