"""R46 acceptance tests: viticulture scientific diagrams (growth cycle,
root-soil structure, ripening curves) and the module gallery."""
import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "apps" / "site" / "public" / "images" / "knowledge"
KNOWLEDGE = ROOT / "data" / "seed" / "knowledge"
CATALOG = ROOT / "data" / "seed" / "images-registry.json"
MODULE = ROOT / "apps" / "site" / "src" / "pages" / "knowledge" / "viticulture" / "index.astro"
MANIFEST = ROOT / "docs" / "visual" / "image-manifest.json"
DIST = ROOT / "apps" / "site" / "dist"

NEW_FILES = {
    "annual-growth-cycle.svg": "Annual Growth Cycle",
    "root-soil-structure.svg": "Root–Soil Structure",
    "ripening-sugar-acid.svg": "Ripening Curves",
}


class TestNewDiagrams(unittest.TestCase):
    def test_files_are_valid_svg_with_title_and_desc(self):
        for name, english in NEW_FILES.items():
            path = PUBLIC / name
            self.assertTrue(path.is_file(), name)
            tree = ET.parse(path)
            root = tree.getroot()
            self.assertEqual(root.get("width"), "800", name)
            self.assertEqual(root.get("height"), "600", name)
            self.assertEqual(root.get("role"), "img", name)
            titles = [el.text or "" for el in root.iter() if el.tag.endswith("title")]
            descs = [el.text or "" for el in root.iter() if el.tag.endswith("desc")]
            self.assertTrue(titles and titles[0].strip(), name)
            self.assertTrue(descs and descs[0].strip(), name)
            self.assertIn(english, titles[0], name)

    def test_labels_are_bilingual(self):
        for name in NEW_FILES:
            text = (PUBLIC / name).read_text(encoding="utf-8")
            self.assertRegex(text, r"[A-Za-z]{3,}", name)
            self.assertRegex(text, r"[\u4e00-\u9fff]", name)

    def test_no_fabricated_measurements(self):
        ripening = (PUBLIC / "ripening-sugar-acid.svg").read_text(encoding="utf-8")
        self.assertIn("示意", ripening)
        self.assertIn("非实测数据", ripening)
        self.assertNotRegex(ripening, r"\d+\s*(g/L|g/l|°Brix|Brix|pH\s*=)")
        cycle = (PUBLIC / "annual-growth-cycle.svg").read_text(encoding="utf-8")
        self.assertIn("北半球示意", cycle)
        soil = (PUBLIC / "root-soil-structure.svg").read_text(encoding="utf-8")
        self.assertIn("不是某地块的实测采样", soil)


class TestRegistration(unittest.TestCase):
    def test_articles_reference_the_new_figures(self):
        vt003 = json.loads((KNOWLEDGE / "VT-003.json").read_text(encoding="utf-8"))
        self.assertTrue(any(d.get("src") == "/images/knowledge/annual-growth-cycle.svg" and d.get("status") == "completed" for d in vt003["diagrams"]))
        vt005 = json.loads((KNOWLEDGE / "VT-005.json").read_text(encoding="utf-8"))
        root = next(d for d in vt005["diagrams"] if d.get("id") == "VT-011")
        self.assertEqual(root["src"], "/images/knowledge/root-soil-structure.svg")
        self.assertEqual(root["status"], "completed")
        self.assertTrue(root.get("alt"))
        vt010 = json.loads((KNOWLEDGE / "VT-010.json").read_text(encoding="utf-8"))
        rip = next(d for d in vt010["diagrams"] if d.get("id") == "VT-008")
        self.assertEqual(rip["src"], "/images/knowledge/ripening-sugar-acid.svg")
        self.assertEqual(rip["status"], "completed")
        self.assertTrue(rip.get("caption"))

    def test_catalog_is_complete(self):
        catalog = json.loads(CATALOG.read_text(encoding="utf-8"))["images"]
        self.assertEqual(len(catalog), 12)
        for entry in catalog:
            self.assertTrue(entry.get("file_path"), entry["id"])
            self.assertEqual(entry.get("status"), "completed", entry["id"])
            rel = entry["file_path"].lstrip("/")
            self.assertTrue((ROOT / "apps" / "site" / "public" / rel).is_file(), entry["id"])

    def test_manifest_knows_the_new_assets(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        ids = {a["id"] for a in manifest["assets"]}
        self.assertIn("knowledge-VT-003-DIAG-ANNUAL-GROWTH-CYCLE", ids)
        self.assertIn("knowledge-VT-005-VT-011", ids)
        self.assertIn("knowledge-VT-010-VT-008", ids)


class TestModuleGallery(unittest.TestCase):
    def setUp(self):
        self.source = MODULE.read_text(encoding="utf-8")

    def test_gallery_is_derived_not_hand_listed(self):
        self.assertIn("diagramGallery", self.source)
        self.assertIn("ordered.flatMap", self.source)
        self.assertIn("d.status === 'completed' && d.src", self.source)
        self.assertIn("diagrams-heading", self.source)

    def test_gallery_images_are_lazy_with_dimensions_and_alt(self):
        self.assertIn('loading="lazy"', self.source)
        self.assertIn('width="800" height="600"', self.source)
        self.assertIn("alt={d.alt}", self.source)

    def test_built_gallery_has_fifteen_figures(self):
        if not DIST.exists():
            self.skipTest("site build not present")
        html = (DIST / "knowledge" / "viticulture" / "index.html").read_text(encoding="utf-8")
        gallery = html.split('id="diagrams-heading"', 1)[1]
        figures = re.findall(r"<figure class=\"rounded-lg border border-sun bg-white/70 p-3\">", gallery)
        self.assertEqual(len(figures), 15)
        srcs = re.findall(r'<img src="([^"]+)"', gallery)
        self.assertEqual(len(srcs), 15)
        for src in srcs:
            rel = src.split("/uWine/", 1)[1]
            self.assertTrue((DIST / rel).is_file(), src)


if __name__ == "__main__":
    unittest.main()
