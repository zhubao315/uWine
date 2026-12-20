"""R10 accessibility audit acceptance tests (2026-12-18).

Covers:
- All knowledge diagrams carry alt text (the 14 missing alts were fixed in seed data).
- WCAG AA contrast math for the design tokens actually in use (ink opacity
  steps on white/ivory/parchment, vine-dark links, white-on-vine-dark buttons).
- Global focus-visible rule exists.
- Interactive components carry aria instrumentation (GrapeExplorer/SommelierApp/AtlasMap).
"""

import json
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SEED = REPO / "data" / "seed"
SITE_SRC = REPO / "apps" / "site" / "src"


def _hex_to_rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def _composite(fg, bg, alpha):
    return tuple(round(alpha * f + (1 - alpha) * b) for f, b in zip(fg, bg))


def _luminance(rgb):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = [ch(c) for c in rgb]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(rgb1, rgb2):
    l1, l2 = _luminance(rgb1), _luminance(rgb2)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


class DiagramAltTests(unittest.TestCase):
    def test_all_completed_diagrams_have_alt(self):
        missing = []
        for f in sorted(SEED.glob("knowledge/*.json")):
            d = json.loads(f.read_text(encoding="utf-8"))
            for g in d.get("diagrams", []):
                if g.get("src") and g.get("status") == "completed" and not g.get("alt"):
                    missing.append(f"{f.name}:{g.get('src')}")
        self.assertEqual(missing, [], f"diagrams without alt: {missing}")


class ContrastTests(unittest.TestCase):
    """WCAG AA: normal text ≥ 4.5, large text ≥ 3.0."""

    # R23 (2026-12-20) V1.0 palette + dark scheme, mirroring :root tokens
    # in src/styles/global.css. Keys map to token roles, not literal names.
    LIGHT = {
        "surface": (252, 249, 242),
        "ivory": (244, 240, 231),
        "parchment": (234, 228, 215),
    }
    LIGHT_TEXT = {"ink": (35, 50, 44), "vine-dark": (36, 60, 50), "sun": (182, 155, 100), "focus": (116, 93, 52)}
    DARK = {
        "surface": (34, 45, 40),
        "ivory": (20, 27, 24),
        "parchment": (27, 36, 32),
    }
    DARK_TEXT = {"ink": (236, 231, 219), "vine-dark": (163, 196, 178), "sun": (107, 87, 50), "focus": (216, 192, 140)}

    def _check_opacity(self, text, backgrounds, label):
        ink = text["ink"]
        for alpha in (0.72, 0.75, 0.80):
            for name, bg in backgrounds.items():
                fg = _composite(ink, bg, alpha)
                ratio = _contrast(fg, bg)
                self.assertGreaterEqual(
                    ratio, 4.5, f"{label} ink/{int(alpha * 100)} on {name}: {ratio:.2f} < 4.5"
                )

    def _check_links_and_fills(self, text, backgrounds, label):
        for bg_name, bg in backgrounds.items():
            ratio = _contrast(text["vine-dark"], bg)
            self.assertGreaterEqual(ratio, 4.5, f"{label} vine-dark on {bg_name}: {ratio:.2f}")
        # body text on brand fills (ink on sun, and the flipped pair in dark)
        ink_on_sun = _contrast(text["ink"], text["sun"])
        self.assertGreaterEqual(ink_on_sun, 4.5, f"{label} ink on sun: {ink_on_sun:.2f}")
        # text-ivory / text-white on vine-dark buttons: roles invert with scheme
        for fg_name, fg in (("ivory", backgrounds["ivory"]), ("surface", backgrounds["surface"])):
            ratio = _contrast(fg, text["vine-dark"])
            self.assertGreaterEqual(ratio, 4.5, f"{label} {fg_name} on vine-dark: {ratio:.2f}")

    def test_light_scheme_tokens_pass_aa(self):
        self._check_opacity(self.LIGHT_TEXT, self.LIGHT, "light")
        self._check_links_and_fills(self.LIGHT_TEXT, self.LIGHT, "light")

    def test_dark_scheme_tokens_pass_aa(self):
        self._check_opacity(self.DARK_TEXT, self.DARK, "dark")
        self._check_links_and_fills(self.DARK_TEXT, self.DARK, "dark")

    def test_focus_ring_contrast(self):
        self.assertGreaterEqual(_contrast(self.LIGHT_TEXT["focus"], self.LIGHT["ivory"]), 3.0)
        self.assertGreaterEqual(_contrast(self.LIGHT_TEXT["focus"], self.LIGHT["parchment"]), 3.0)
        self.assertGreaterEqual(_contrast(self.DARK_TEXT["focus"], self.DARK["ivory"]), 3.0)
        self.assertGreaterEqual(_contrast(self.DARK_TEXT["focus"], self.DARK["parchment"]), 3.0)

    def test_css_declares_light_and_dark_token_sets(self):
        css = (SITE_SRC / "styles" / "global.css").read_text(encoding="utf-8")
        self.assertIn("--c-ivory: 244 240 231", css)
        self.assertIn("prefers-color-scheme: dark", css)
        self.assertIn("--c-focus: 216 192 140", css)
        self.assertNotIn("#f8f9fa", css.lower(), "legacy cool-white hex must be gone")
        self.assertNotIn("#f2b544", css.lower(), "legacy yellow accent must be gone")

    def test_tailwind_tokens_are_variable_backed(self):
        cfg = (SITE_SRC.parent / "tailwind.config.mjs").read_text(encoding="utf-8")
        for pair in ("token('ivory')", "token('parchment')", "token('ink')", "token('vine-dark')", "token('sun')", "token('terracotta')", "token('slate')"):
            self.assertIn(pair, cfg, f"tailwind config missing {pair}")


class FocusVisibleTests(unittest.TestCase):
    def test_global_focus_rule_exists(self):
        css = (SITE_SRC / "styles" / "global.css").read_text(encoding="utf-8")
        self.assertIn(":focus-visible", css)
        self.assertIn("outline", css)


class ComponentAriaTests(unittest.TestCase):
    def test_grape_explorer_has_group_label(self):
        src = (SITE_SRC / "components" / "GrapeExplorer.tsx").read_text(encoding="utf-8")
        self.assertIn('aria-label="品种筛选器"', src)
        self.assertIn('role="group"', src)

    def test_atlas_map_has_keyboard_guidance(self):
        src = (SITE_SRC / "components" / "AtlasMap.tsx").read_text(encoding="utf-8")
        self.assertIn("Tab", src)  # keyboard traversal guidance
        self.assertIn('aria-live="polite"', src)

    def test_sommelier_app_form_controls_labeled(self):
        src = (SITE_SRC / "components" / "SommelierApp.tsx").read_text(encoding="utf-8")
        # Every select/input should be inside a <label> wrapper — spot-check the
        # preference grid pattern (label > span + control)
        self.assertGreaterEqual(src.count("<label"), 10)
        self.assertIn('aria-label', src)


if __name__ == "__main__":
    unittest.main()
