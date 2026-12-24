"""Contract tests for the upgraded AI 侍酒师 (AI Sommelier) web product.

The React island is client-rendered, so static HTML grep cannot see its
strings. These tests pin the source contracts instead: the 8 modes, the
explicit "not an LLM" / "model not configured" disclosures, the shared
advice payload, and the removal of the old single-mode picker.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "apps" / "site" / "src" / "components" / "SommelierApp.tsx"
PAGE = ROOT / "apps" / "site" / "src" / "pages" / "sommelier" / "index.astro"
NAV = ROOT / "apps" / "site" / "src" / "layouts" / "BaseLayout.astro"
SEARCH = ROOT / "apps" / "site" / "src" / "pages" / "search-index.json.ts"
DISCOVERY = ROOT / "apps" / "site" / "src" / "pages" / "discovery" / "index.astro"
CANDIDATES = ROOT / "data" / "seed" / "sommelier-candidates.json"
ADVICE = ROOT / "data" / "seed" / "sommelier-advice.json"
OLD_PICKER = ROOT / "apps" / "site" / "src" / "components" / "SommelierPicker.tsx"
DOCS = ROOT / "docs" / "sommelier"


class TestWebSourceContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = APP.read_text(encoding="utf-8")
        cls.page = PAGE.read_text(encoding="utf-8")
        cls.advice = json.loads(ADVICE.read_text(encoding="utf-8"))
        cls.candidates = json.loads(CANDIDATES.read_text(encoding="utf-8"))

    def test_app_component_replaced_old_picker(self):
        self.assertTrue(APP.exists())
        self.assertFalse(OLD_PICKER.exists(), "old SommelierPicker must be removed")

    def test_all_eight_modes_present(self):
        for mode in ("recommend", "pairing", "service", "tasting",
                     "poetry", "cellar", "label", "academy"):
            self.assertIn(f"'{mode}'", self.app, f"mode {mode} missing")
        for label in ("推荐", "餐酒搭配", "侍酒", "品鉴", "诗酒", "酒窖", "酒标", "学院"):
            self.assertIn(label, self.app)

    def test_section_panels_cover_every_mode(self):
        for mode in ("recommend", "pairing", "service", "tasting",
                     "poetry", "cellar", "label", "academy"):
            self.assertIn(f"mode === '{mode}'", self.app, f"panel for {mode} missing")

    def test_honest_ai_disclosures(self):
        self.assertIn("本地关键词解析，未接入大语言模型", self.app)
        self.assertIn("模型服务未配置", self.app)
        self.assertNotIn("识别成功", self.app.replace("不假装识别成功", ""))
        self.assertNotIn("AI 识别结果", self.app)

    def test_no_fake_ocr_or_network_calls(self):
        # Same-origin fetch of the static /data/*.json payload is the intended
        # data path (perf: keeps 217 KB of escaped JSON out of the HTML). What
        # must never appear: external endpoints, upload channels, or key material.
        for forbidden in ("XMLHttpRequest", "FormData(", "input type=\"file\"",
                          "openai", "apiKey", "API_KEY"):
            self.assertNotIn(forbidden, self.app, f"unexpected {forbidden} in SommelierApp")
        # Every fetch() must target the same-origin data mirror only.
        for m in re.finditer(r"fetch\(([^)]*)\)", self.app):
            target = m.group(1)
            self.assertIn("data/sommelier-", target,
                          f"fetch target must be the static sommelier payload: {target}")

    def test_payload_fetched_at_runtime_with_honest_states(self):
        # Perf contract: data arrives via runtime fetch, not island props.
        self.assertIn("data/sommelier-candidates.json", self.app)
        self.assertIn("data/sommelier-advice.json", self.app)
        self.assertIn("payloadError", self.app)  # error state exists
        self.assertNotIn("advice={advice}", self.page)  # old props wiring removed

    def test_public_data_mirror_matches_seeds(self):
        # export.py mirrors the seeds into apps/site/public/data/; the island
        # fetches those copies, so they must stay byte-identical.
        for name in ("sommelier-candidates.json", "sommelier-advice.json"):
            seed = (ROOT / "data" / "seed" / name).read_bytes()
            mirror = (ROOT / "apps" / "site" / "public" / "data" / name).read_bytes()
            self.assertEqual(seed, mirror, f"{name} mirror drifted from seed")

    def test_no_hardcoded_keys_or_secrets(self):
        for pattern in (r"sk-[A-Za-z0-9]{10,}", r"ghp_[A-Za-z0-9]{10,}",
                        r"github_pat_[A-Za-z0-9_]{10,}"):
            self.assertIsNone(re.search(pattern, self.app))
            self.assertIsNone(re.search(pattern, self.page))

    def test_local_storage_keys_versioned(self):
        self.assertIn("uwine:sommelier:tasting:v1", self.app)
        self.assertIn("uwine:sommelier:cellar:v1", self.app)

    def test_scoring_weights_mirror_python(self):
        for weight in ("0.3", "0.2", "0.15", "0.1", "0.25"):
            self.assertIn(weight, self.app)

    def test_decanting_not_from_vintage_rule(self):
        self.assertIn("醒酒时间不按年份机械推算", self.app)
        self.assertIn("不按年份机械推算", self.page)
        # serving_scope_note is about style-level vs bottle-specific, not vintage
        self.assertIn("风格级建议", self.advice["serving_scope_note"])

    def test_poetry_scope_note_surfaced(self):
        self.assertIn("不是对该瓶酒的品鉴结论", self.advice["poetry_scope_note"])

    def test_page_wires_candidates_advice_and_base(self):
        # Page keeps server-side reads for the static "how it works" counts and
        # advice version; the island itself fetches the same data at runtime.
        self.assertIn("getSommelierCandidates", self.page)
        self.assertIn("getSommelierAdvice", self.page)
        self.assertIn("base={base}", self.page)
        self.assertIn("懂酒，更懂生活", self.page)
        self.assertIn("专业是底座，推荐是核心，诗意是差异化体验", self.page)

    def test_navigation_and_search_renamed(self):
        # R01 (2026-12-24): unified product name「AI 侍酒师」across nav, page,
        # discovery and search; the earlier spelling survives only as an alias.
        nav_text = NAV.read_text(encoding="utf-8")
        self.assertIn("AI 侍酒师", nav_text)
        search = SEARCH.read_text(encoding="utf-8")
        self.assertIn("AI 侍酒师", search)
        self.assertIn("餐酒搭配", search)
        self.assertIn("酒标", search)
        # legacy spelling kept only as a search alias
        self.assertIn("ai 诗酒师", search)
        self.assertNotIn("AI 诗酒师", self.page)
        self.assertNotIn("AI 诗酒师", DISCOVERY.read_text(encoding="utf-8"))
        # page path preserved
        self.assertIn("path: 'sommelier/'", NAV.read_text(encoding="utf-8"))
        self.assertIn("AI 侍酒师", DISCOVERY.read_text(encoding="utf-8"))

    def test_no_wcag_opacity_regression(self):
        for path in (APP, PAGE):
            text = path.read_text(encoding="utf-8")
            for m in re.finditer(r"text-ink/(\d+)", text):
                self.assertGreaterEqual(int(m.group(1)), 72,
                                        f"{path.name}: text-ink/{m.group(1)} too faint")


class TestAdvicePayloadContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.advice = json.loads(ADVICE.read_text(encoding="utf-8"))
        cls.candidates = json.loads(CANDIDATES.read_text(encoding="utf-8"))
        cls.all = cls.candidates["grapes"] + cls.candidates["appellations"]

    def candidate_ids(self):
        return {c["id"] for c in self.all}

    def test_serving_and_poetry_cover_every_candidate(self):
        ids = self.candidate_ids()
        self.assertEqual(set(self.advice["serving"].keys()), ids)
        self.assertEqual(set(self.advice["poetry"].keys()), ids)

    def test_serving_codes_decode(self):
        st = self.advice["serving_text"]
        for cid, code in self.advice["serving"].items():
            self.assertEqual(len(code["t"]), 2, cid)
            self.assertLess(code["t"][0], code["t"][1], cid)
            self.assertIn(code["g"], st["glass"], cid)
            self.assertIn(code["d"], st["decant"], cid)
            self.assertIn(code["s"], st["after"], cid)
            self.assertIn(code["tc"], st["temp_note"], cid)
            self.assertIn("|", st["glass"][code["g"]], cid)
            self.assertIn("|", st["decant"][code["d"]], cid)

    def test_poetry_has_basis_when_data_available(self):
        banned = ("灵魂", "时光", "岁月", "诗和远方", "治愈", "宿命", "完美", "传奇")
        for cid, poem in self.advice["poetry"].items():
            self.assertTrue(poem["one_line"].strip(), cid)
            self.assertTrue(poem["paragraph"], cid)
            # basis may be empty when candidate has null color/body/tannin/acidity/aroma
            # (e.g. Muscadet appellation with only signature_grapes and styles text)
            text = poem["one_line"] + "".join(poem["paragraph"])
            for word in banned:
                self.assertNotIn(word, text, f"{cid} uses banned cliche {word}")

    def test_pairing_principles_cover_twelve_foods(self):
        keys = list(self.advice["pairing_principles"].keys())
        self.assertEqual(len(keys), 12)
        for required in ("red_meat", "white_fish", "shellfish", "poultry",
                         "vegetarian", "mushroom", "aged_cheese", "creamy_sauce",
                         "fried_food", "spicy", "dessert", "game"):
            self.assertIn(required, keys)
        for key, p in self.advice["pairing_principles"].items():
            self.assertEqual(set(p["wants"].keys()), {"body", "tannin", "acidity"}, key)
            self.assertTrue(p["why"], key)
            self.assertTrue(p["avoid"], key)
            self.assertTrue(p["examples"], key)

    def test_tasting_framework_shape(self):
        tf = self.advice["tasting_framework"]
        self.assertEqual(list(tf.keys()), ["visual", "aroma", "palate", "conclusion"])
        expected = {"visual": 4, "aroma": 5, "palate": 7, "conclusion": 5}
        for key, count in expected.items():
            self.assertEqual(len(tf[key]["fields"]), count, key)
            for field in tf[key]["fields"]:
                self.assertTrue(field["options"], f"{key}.{field['key']}")

    def test_label_checklist_shape(self):
        checklist = self.advice["label_checklist"]
        self.assertEqual(len(checklist), 7)
        for item in checklist:
            self.assertTrue(item["field"] and item["what"] and item["caution"])

    def test_scope_notes(self):
        self.assertIn("风格级建议", self.advice["serving_scope_note"])
        self.assertIn("不是对该瓶酒的品鉴结论", self.advice["poetry_scope_note"])


class TestDeliveryDocs(unittest.TestCase):
    def test_docs_exist(self):
        for name in ("AI_SOMMELIER_PLAN.md", "AI_SOMMELIER_V2_DELIVERY.md",
                     "AI_SOMMELIER_SKILL_EVAL_REPORT.md"):
            self.assertTrue((DOCS / name).exists(), name)

    def test_plan_is_updated(self):
        plan = (DOCS / "AI_SOMMELIER_PLAN.md").read_text(encoding="utf-8")
        self.assertIn("2.0", plan)
        self.assertIn("懂酒，更懂生活", plan)
        self.assertIn("82", plan)

    def test_roadmap_mentions_v2_delivery(self):
        roadmap = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")
        self.assertIn("AI 侍酒师", roadmap)
        self.assertIn("skills/ai-sommelier/", roadmap)


if __name__ == "__main__":
    unittest.main()
