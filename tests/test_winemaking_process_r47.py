"""R47 acceptance tests: winemaking process diagrams (red, rosé, fortified)
and the derived winemaking gallery."""
import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "apps" / "site" / "public" / "images" / "knowledge"
KNOWLEDGE = ROOT / "data" / "seed" / "knowledge"
WINEMAKING = ROOT / "data" / "seed" / "winemaking.json"
MODULE = ROOT / "apps" / "site" / "src" / "pages" / "knowledge" / "winemaking" / "index.astro"
DIST = ROOT / "apps" / "site" / "dist"

NEW_FILES = {
    "red-winemaking-process.svg": "Red Wine Production",
    "rose-winemaking-process.svg": "Rosé Production",
    "fortified-wine-process.svg": "Fortified Wine Production",
}


class TestNewProcessDiagrams(unittest.TestCase):
    def test_valid_svg_with_title_desc(self):
        for name, english in NEW_FILES.items():
            path = PUBLIC / name
            self.assertTrue(path.is_file(), name)
            root = ET.parse(path).getroot()
            self.assertEqual((root.get("width"), root.get("height")), ("800", "600"), name)
            titles = [el.text or "" for el in root.iter() if el.tag.endswith("title")]
            descs = [el.text or "" for el in root.iter() if el.tag.endswith("desc")]
            self.assertIn(english, titles[0], name)
            self.assertTrue(descs and descs[0].strip(), name)

    def test_bilingual_labels(self):
        for name in NEW_FILES:
            text = (PUBLIC / name).read_text(encoding="utf-8")
            self.assertRegex(text, r"[\u4e00-\u9fff]", name)
            self.assertRegex(text, r"[A-Za-z]{3,}", name)

    def test_no_fabricated_measurements_or_yields(self):
        for name in NEW_FILES:
            text = (PUBLIC / name).read_text(encoding="utf-8")
            self.assertNotRegex(text, r"\d+\s*(g/L|g/l|°Brix|% v/v|% vol|天|days)", name)

    def test_honesty_notes(self):
        red = (PUBLIC / "red-winemaking-process.svg").read_text(encoding="utf-8")
        self.assertIn("不代表任一酒庄的标准操作", red)
        rose = (PUBLIC / "rose-winemaking-process.svg").read_text(encoding="utf-8")
        self.assertIn("以产区法规为准", rose)
        fortified = (PUBLIC / "fortified-wine-process.svg").read_text(encoding="utf-8")
        self.assertIn("非实测", fortified)
        self.assertIn("不给出任何数值", fortified)


class TestRegistration(unittest.TestCase):
    def test_articles_reference_new_diagrams(self):
        wm002 = json.loads((KNOWLEDGE / "WM-002.json").read_text(encoding="utf-8"))
        srcs = {d.get("src") for d in wm002["diagrams"]}
        self.assertIn("/images/knowledge/red-winemaking-process.svg", srcs)
        self.assertIn("/images/knowledge/rose-winemaking-process.svg", srcs)
        wm007 = json.loads((KNOWLEDGE / "WM-007.json").read_text(encoding="utf-8"))
        self.assertTrue(any(d.get("src") == "/images/knowledge/fortified-wine-process.svg" and d.get("status") == "completed" for d in wm007["diagrams"]))

    def test_every_registered_process_file_exists(self):
        for path in KNOWLEDGE.glob("WM-*.json"):
            data = json.loads(path.read_text(encoding="utf-8"))
            for diagram in data.get("diagrams") or []:
                src = diagram.get("src")
                if src:
                    self.assertTrue((ROOT / "apps" / "site" / "public" / src.lstrip("/")).is_file(), src)

    def test_style_flows_cover_fortified(self):
        data = json.loads(WINEMAKING.read_text(encoding="utf-8"))
        styles = [f["style_zh"] for f in data["flows"]]
        self.assertIn("强化葡萄酒", styles)
        self.assertEqual(len(styles), 7)
        ids = [f["id"] for f in data["flows"]]
        self.assertEqual(len(ids), len(set(ids)))


class TestModuleGallery(unittest.TestCase):
    def setUp(self):
        self.source = MODULE.read_text(encoding="utf-8")

    def test_gallery_is_derived(self):
        self.assertIn("diagramGallery", self.source)
        self.assertIn("articles.flatMap", self.source)
        self.assertIn("d.status === 'completed' && d.src", self.source)
        self.assertIn("不伪造配图", self.source)

    def test_built_gallery_has_fifteen_figures(self):
        if not DIST.exists():
            self.skipTest("site build not present")
        html = (DIST / "knowledge" / "winemaking" / "index.html").read_text(encoding="utf-8")
        gallery = html.split('id="diagrams-heading"', 1)[1]
        figures = re.findall(r"<figure class=\"rounded-lg border border-sun bg-white/70 p-3\">", gallery)
        self.assertEqual(len(figures), 15)
        for src in re.findall(r'<img src="([^"]+)"', gallery):
            self.assertTrue((DIST / src.split("/uWine/", 1)[1]).is_file(), src)
        self.assertIn("强化葡萄酒", html)


if __name__ == "__main__":
    unittest.main()
