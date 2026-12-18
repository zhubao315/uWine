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

    BACKGROUNDS = {
        "white": (255, 255, 255),
        "ivory": _hex_to_rgb("F8F9FA"),
        "parchment": _hex_to_rgb("EEF1F0"),
    }

    def test_ink_opacity_steps_pass_aa(self):
        ink = _hex_to_rgb("263A34")
        for alpha in (0.72, 0.75, 0.78, 0.80, 0.85):
            for name, bg in self.BACKGROUNDS.items():
                fg = _composite(ink, bg, alpha)
                ratio = _contrast(fg, bg)
                self.assertGreaterEqual(
                    ratio, 4.5, f"ink/{int(alpha * 100)} on {name}: {ratio:.2f} < 4.5"
                )

    def test_vine_dark_links_pass_aa(self):
        vine_dark = _hex_to_rgb("3E6350")
        for name in ("white", "ivory"):
            ratio = _contrast(vine_dark, self.BACKGROUNDS[name])
            self.assertGreaterEqual(ratio, 4.5, f"vine-dark on {name}: {ratio:.2f}")

    def test_white_on_vine_dark_buttons_pass_aa(self):
        vine_dark = _hex_to_rgb("3E6350")
        ratio = _contrast((255, 255, 255), vine_dark)
        self.assertGreaterEqual(ratio, 4.5, f"white on vine-dark: {ratio:.2f}")

    def test_ink_on_sun_passes_aa(self):
        # sun (#F2B544) is used as a background with ink text (badges, chips)
        ratio = _contrast(_hex_to_rgb("263A34"), _hex_to_rgb("F2B544"))
        self.assertGreaterEqual(ratio, 4.5, f"ink on sun: {ratio:.2f}")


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
