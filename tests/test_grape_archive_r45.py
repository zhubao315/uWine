"""R45 acceptance tests: grape variety image archive and review queue."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
EXPLORER = SITE / "components" / "GrapeExplorer.tsx"
PAGE = SITE / "pages" / "knowledge" / "grapes" / "index.astro"
GRAPE_IMAGES = ROOT / "data" / "seed" / "grape-images.json"
DIST = ROOT / "apps" / "site" / "dist"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TestGrapeImageArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.images = json.loads(GRAPE_IMAGES.read_text(encoding="utf-8"))
        cls.page = read(PAGE)
        cls.explorer = read(EXPLORER)

    def test_counts_are_computed_from_data_not_hardcoded(self):
        for token in ("clusterImageCount", "leafImageCount", "pendingRows", "pendingVarieties", "noImageCount"):
            self.assertIn(token, self.page)
        # No literal count in the coverage labels.
        self.assertNotRegex(self.page, r"果串图片（可展示）[^\n]*\d+ / 108")

    def test_real_registry_counts(self):
        entries = list(self.images.values())
        cluster = [e for e in entries if e.get("cluster") and e["cluster"].get("status") != "pending_review"]
        leaf = [e for e in entries if e.get("leaf") and e["leaf"].get("status") != "pending_review"]
        pending = [
            gid
            for gid, e in self.images.items()
            if (e.get("cluster") or {}).get("status") == "pending_review"
            or (e.get("leaf") or {}).get("status") == "pending_review"
        ]
        self.assertEqual(len(entries), 35)
        self.assertEqual(len(cluster), 32)
        self.assertEqual(len(leaf), 18)
        self.assertEqual(len(set(pending)), 8)
        self.assertEqual(len(self.images), 35)

    def test_review_queue_lists_sources_and_reasons(self):
        self.assertIn("image-review-heading", self.page)
        self.assertIn("图片复核队列", self.page)
        self.assertIn("r.source", self.page)
        self.assertIn("r.note", self.page)
        self.assertIn('rel="noopener noreferrer"', self.page)

    def test_explorer_never_renders_pending_images(self):
        self.assertIn("entry.status !== 'pending_review'", self.explorer)
        self.assertIn("图片待复核", self.explorer)
        self.assertIn("不用通用图代替", self.explorer)

    def test_explorer_image_filter_is_honest(self):
        for label in ("全部图片状态", "有果串图", "仅有叶片图", "图片待复核", "尚无已核图片"):
            self.assertIn(label, self.explorer)
        # A pending image is filtered by its own rule even when another image is usable.
        self.assertIn("imageState === 'pending'", self.explorer)

    def test_placeholder_is_inline_svg_not_a_fake_photo(self):
        self.assertIn("尚无已核图片", self.explorer)
        self.assertNotRegex(self.explorer, r"placeholder[^\"']*\.(jpg|jpeg|png|webp)")
        self.assertIn("<svg", self.explorer)

    def test_alt_text_names_the_part(self):
        self.assertIn("${g.zh}${imgKind === 'leaf' ? '叶片' : '果串'}", self.explorer)

    def test_built_page_shows_queue_and_placeholders(self):
        if not DIST.exists():
            self.skipTest("site build not present")
        html = (DIST / "knowledge" / "grapes" / "index.html").read_text(encoding="utf-8")
        self.assertIn("图片复核队列", html)
        self.assertIn("尚无已核图片", html)
        self.assertIn("32 / 108", html)
        self.assertIn("18 / 108", html)


if __name__ == "__main__":
    unittest.main()
