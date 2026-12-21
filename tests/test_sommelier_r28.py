"""R28 acceptance tests: six capability entries + recommendation explanation.

Covers the four explanation fields required by the brief — data source,
rules, confidence, gaps — plus the honest separation between delivered local
rules and the planned (unconfigured) model-dialogue capability lane.
"""
import json
import re
import unittest
from pathlib import Path

import yaml

from pipelines.sommelier import advisor
from pipelines.sommelier.recommendation import (
    EXPLANATION_META,
    SCORING_DIMENSIONS,
    SCORING_WEIGHTS,
    build_recommendation_explanation,
    calculate_composite_score,
    load_wine_database,
    recommend_wines,
    resolve_weights,
)

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "apps" / "site" / "src" / "components" / "SommelierApp.tsx"
PAGE = ROOT / "apps" / "site" / "src" / "pages" / "sommelier" / "index.astro"
TS_EXPLAIN = ROOT / "apps" / "site" / "src" / "lib" / "sommelier-explain.ts"
ADVICE_JSON = ROOT / "data" / "seed" / "sommelier-advice.json"
CANDIDATES_JSON = ROOT / "data" / "seed" / "sommelier-candidates.json"
FEATURE_YAML = ROOT / "docs" / "product" / "feature-status.yaml"
FEATURE_TS = ROOT / "apps" / "site" / "src" / "lib" / "feature-status.generated.ts"
PLAN_DOC = ROOT / "docs" / "sommelier" / "AI_SOMMELIER_PLAN.md"


def synthetic(**overrides):
    base = {
        "id": "test-wine",
        "type": "grape",
        "color": "red",
        "body": "full",
        "tannin": "high",
        "acidity": "medium",
        "sweetness": "dry",
        "food_pairings": ["red_meat"],
    }
    base.update(overrides)
    return base


class TestExplanationMetadata(unittest.TestCase):
    def test_scoring_weights_sum_to_one(self):
        self.assertAlmostEqual(sum(SCORING_WEIGHTS.values()), 1.0, places=9)
        self.assertEqual(
            SCORING_WEIGHTS,
            {
                "body_match": 0.30,
                "tannin_match": 0.20,
                "acidity_match": 0.15,
                "sweetness_match": 0.10,
                "food_pairing": 0.25,
            },
        )

    def test_scoring_dimensions_cover_five_weighted_dimensions(self):
        keys = [d["key"] for d in SCORING_DIMENSIONS]
        self.assertEqual(
            keys,
            ["body_match", "tannin_match", "acidity_match", "sweetness_match", "food_pairing"],
        )
        for dim in SCORING_DIMENSIONS:
            for field in ("key", "label", "field", "pref_key"):
                self.assertTrue(dim[field], dim)
            self.assertIn(dim["key"], SCORING_WEIGHTS)

    def test_explanation_meta_dimensions_mirror_weights(self):
        dims = EXPLANATION_META["dimensions"]
        self.assertEqual(len(dims), 5)
        for dim in dims:
            self.assertEqual(dim["weight"], SCORING_WEIGHTS[dim["key"]])
        self.assertEqual([d["label"] for d in dims], ["酒体", "单宁", "酸度", "甜度", "食物搭配"])

    def test_confidence_meta_discloses_formula_and_thresholds(self):
        conf = EXPLANATION_META["confidence"]
        self.assertIn("0.6", conf["formula"])
        self.assertIn("0.4", conf["formula"])
        self.assertEqual(conf["thresholds"], {"high": 0.80, "medium": 0.65})
        self.assertEqual(conf["labels"], {"high": "高", "medium": "中", "low": "低"})
        self.assertIn("不是酒款品质评分", conf["disclosure"])
        self.assertIn("不是统计概率", conf["disclosure"])

    def test_data_sources_grape_and_appellation_metadata(self):
        sources = EXPLANATION_META["data_sources"]
        self.assertEqual(set(sources.keys()), {"grape", "appellation"})
        for kind, source in sources.items():
            self.assertTrue(source["label"], kind)
            self.assertTrue(source["path"], kind)
            self.assertTrue(source["fields"], kind)
        self.assertIn("葡萄品种", sources["grape"]["label"])
        self.assertIn("产区", sources["appellation"]["label"])
        self.assertIn("appellations", sources["appellation"]["path"])

    def test_global_gaps_disclose_limits(self):
        gaps = EXPLANATION_META["global_gaps"]
        self.assertEqual(len(gaps), 3)
        joined = " ".join(gaps)
        self.assertIn("具体酒款", joined)
        self.assertIn("未接入大语言模型", joined)
        self.assertIn("不代表酒款品质", joined)

    def test_status_labels_cover_all_explanation_statuses(self):
        labels = EXPLANATION_META["status_labels"]
        for status in ("matched", "partial", "mismatch", "neutral-unselected", "neutral-missing"):
            self.assertIn(status, labels)
            self.assertTrue(labels[status])
        self.assertIn("缺口", labels["neutral-missing"])

    def test_source_caveat_disclaims_bottle_level_claims(self):
        caveat = EXPLANATION_META["source_caveat"]
        for word in ("不含具体酒款", "年份", "价格", "评分", "奖项"):
            self.assertIn(word, caveat)


class TestExplanationBehavior(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = {w["id"]: w for w in load_wine_database()}
        cls.caber = cls.db["cabernet-sauvignon"]
        cls.pauillac = cls.db["appellation-pauillac"]
        cls.rutherglen = cls.db["appellation-rutherglen"]

    def test_grape_explanation_has_all_four_fields(self):
        exp = build_recommendation_explanation(
            self.caber, {"body": "full", "tannin": "high", "food_pairing": "red_meat"}
        )
        self.assertEqual(
            set(exp.keys()),
            {"data_source", "rules", "confidence", "gaps", "global_gaps"},
        )
        self.assertEqual(exp["data_source"]["kind"], "grape")
        self.assertEqual(len(exp["rules"]), 5)
        self.assertTrue(exp["gaps"])
        self.assertTrue(exp["global_gaps"])

    def test_exact_grape_fixture_cabernet(self):
        exp = build_recommendation_explanation(
            self.caber, {"body": "full", "tannin": "high", "food_pairing": "red_meat"}
        )
        self.assertEqual(exp["confidence"]["level"], "high")
        self.assertEqual(exp["confidence"]["label"], "高")
        self.assertEqual(exp["confidence"]["score"], 0.84)
        self.assertEqual(
            exp["confidence"]["basis"],
            "数据完整度 5/5 · 已选偏好 3/5 · 置信度 0.84",
        )
        self.assertEqual(
            [r["status"] for r in exp["rules"]],
            ["matched", "matched", "neutral-unselected", "neutral-unselected", "matched"],
        )
        self.assertEqual(
            exp["rules"][0]["text"],
            "酒体：饱满，匹配偏好「饱满」，得分 1.00 × 权重 30%",
        )
        self.assertEqual(
            exp["rules"][4]["text"],
            "食物搭配：陈年奶酪、野味、红肉，匹配偏好「红肉」，得分 1.00 × 权重 25%",
        )
        self.assertEqual(
            exp["gaps"],
            [
                "酸度：未选择偏好，该维度按中性 0.50 处理。",
                "甜度：未选择偏好，该维度按中性 0.50 处理。",
            ],
        )

    def test_appellation_explanation_uses_appellation_source(self):
        exp = build_recommendation_explanation(
            self.pauillac, {"body": "full", "tannin": "high", "food_pairing": "red_meat"}
        )
        self.assertEqual(exp["data_source"]["kind"], "appellation")
        self.assertIn("产区", exp["data_source"]["label"])
        self.assertEqual(exp["data_source"]["path"], "data/seed/appellations-*.json")
        self.assertIn("attributes.styles", exp["data_source"]["fields"])
        self.assertEqual(exp["confidence"]["score"], 0.84)

    def test_unknown_candidate_type_falls_back_to_grape_source(self):
        exp = build_recommendation_explanation(
            {"id": "x", "type": "region", "body": "full"}, {"body": "full"}
        )
        self.assertEqual(exp["data_source"]["kind"], "grape")

    def test_unselected_dimensions_neutral_and_listed_as_gaps(self):
        exp = build_recommendation_explanation(self.caber, {})
        for rule in exp["rules"]:
            self.assertEqual(rule["status"], "neutral-unselected")
            self.assertEqual(rule["score"], 0.5)
            self.assertIsNone(rule["preferred"])
            self.assertIn("按中性 0.50", rule["text"])
        self.assertEqual(len(exp["gaps"]), 5)
        self.assertEqual(exp["confidence"]["level"], "low")
        self.assertEqual(exp["confidence"]["score"], 0.6)
        self.assertEqual(exp["confidence"]["selected_dimensions"], 0)
        self.assertEqual(exp["confidence"]["known_dimensions"], 5)

    def test_missing_candidate_fields_are_neutral_missing_gaps(self):
        exp = build_recommendation_explanation(
            self.rutherglen,
            {"body": "full", "tannin": "high", "acidity": "high", "food_pairing": "red_meat"},
        )
        statuses = {r["dimension"]: r for r in exp["rules"]}
        for dim in ("body_match", "tannin_match", "acidity_match", "food_pairing"):
            self.assertEqual(statuses[dim]["status"], "neutral-missing")
            self.assertEqual(statuses[dim]["score"], 0.5)
            self.assertIsNone(statuses[dim]["actual"])
            self.assertIn("数据缺口", statuses[dim]["text"])
        self.assertEqual(statuses["sweetness_match"]["status"], "neutral-unselected")
        self.assertEqual(exp["confidence"]["known_dimensions"], 1)
        self.assertEqual(exp["confidence"]["selected_dimensions"], 4)
        self.assertEqual(exp["confidence"]["score"], 0.44)
        self.assertEqual(exp["confidence"]["label"], "低")
        self.assertTrue(any("候选缺少数据（缺口）" in g for g in exp["gaps"]))
        self.assertTrue(any("未选择偏好" in g for g in exp["gaps"]))

    def test_partial_match_scoring_and_text(self):
        exp = build_recommendation_explanation(
            synthetic(body="medium"), {"body": "full"}
        )
        rule = exp["rules"][0]
        self.assertEqual(rule["status"], "partial")
        self.assertEqual(rule["score"], 0.5)
        self.assertIn("部分接近", rule["text"])
        self.assertIn("得分 0.50 × 权重 30%", rule["text"])
        self.assertEqual(exp["confidence"]["level"], "medium")
        self.assertEqual(exp["confidence"]["label"], "中")
        self.assertEqual(exp["confidence"]["score"], 0.68)

    def test_mismatch_scoring_and_text(self):
        exp = build_recommendation_explanation(
            synthetic(body="light"), {"body": "full"}
        )
        rule = exp["rules"][0]
        self.assertEqual(rule["status"], "mismatch")
        self.assertEqual(rule["score"], 0)
        self.assertIn("不一致", rule["text"])
        self.assertIn("得分 0.00 × 权重 30%", rule["text"])

    def test_exact_match_text_uses_chinese_value_labels(self):
        exp = build_recommendation_explanation(
            synthetic(body="medium"), {"body": "medium"}
        )
        rule = exp["rules"][0]
        self.assertEqual(rule["status"], "matched")
        self.assertEqual(rule["score"], 1.0)
        self.assertEqual(
            rule["text"],
            "酒体：中等，匹配偏好「中等」，得分 1.00 × 权重 30%",
        )

    def test_sweetness_partial_and_mismatch_scores(self):
        mismatch = build_recommendation_explanation(
            synthetic(sweetness="dry"), {"sweetness": "sweet"}
        )["rules"][3]
        self.assertEqual((mismatch["status"], mismatch["score"]), ("mismatch", 0.3))
        self.assertIn("干型", mismatch["text"])
        self.assertIn("甜型", mismatch["text"])

        partial = build_recommendation_explanation(
            synthetic(sweetness="off-dry"), {"sweetness": "dry"}
        )["rules"][3]
        self.assertEqual((partial["status"], partial["score"]), ("partial", 0.7))

        matched = build_recommendation_explanation(
            synthetic(sweetness="dry"), {"sweetness": "dry"}
        )["rules"][3]
        self.assertEqual((matched["status"], matched["score"]), ("matched", 1.0))

    def test_food_pairing_exact_related_and_mismatch_scores(self):
        exact = build_recommendation_explanation(
            synthetic(food_pairings=["red_meat"]), {"food_pairing": "red_meat"}
        )["rules"][4]
        self.assertEqual((exact["status"], exact["score"]), ("matched", 1.0))
        self.assertIn("匹配偏好「红肉」", exact["text"])

        related = build_recommendation_explanation(
            synthetic(food_pairings=["seafood"]), {"food_pairing": "white_fish"}
        )["rules"][4]
        self.assertEqual((related["status"], related["score"]), ("partial", 0.8))
        self.assertIn("部分接近", related["text"])

        mismatch = build_recommendation_explanation(
            synthetic(food_pairings=["dessert"]), {"food_pairing": "red_meat"}
        )["rules"][4]
        self.assertEqual((mismatch["status"], mismatch["score"]), ("mismatch", 0.3))

    def test_food_pairing_empty_list_is_missing_gap(self):
        exp = build_recommendation_explanation(
            synthetic(food_pairings=[]), {"food_pairing": "red_meat"}
        )
        rule = exp["rules"][4]
        self.assertEqual(rule["status"], "neutral-missing")
        self.assertEqual(rule["score"], 0.5)
        self.assertIsNone(rule["actual"])
        self.assertTrue(
            any(
                gap.startswith("食物搭配：") and "候选缺少数据（缺口）" in gap
                for gap in exp["gaps"]
            ),
            exp["gaps"],
        )

    def test_confidence_high_medium_low_boundaries(self):
        full = synthetic()
        cases = [
            ({}, 0.6, "low"),
            ({"body": "full"}, 0.68, "medium"),
            ({"body": "full", "tannin": "high"}, 0.76, "medium"),
            ({"body": "full", "tannin": "high", "acidity": "medium"}, 0.84, "high"),
            (
                {
                    "body": "full",
                    "tannin": "high",
                    "acidity": "medium",
                    "sweetness": "dry",
                    "food_pairing": "red_meat",
                },
                1.0,
                "high",
            ),
        ]
        for prefs, expected_score, expected_level in cases:
            with self.subTest(prefs=prefs):
                conf = build_recommendation_explanation(full, prefs)["confidence"]
                self.assertEqual(conf["score"], expected_score)
                self.assertEqual(conf["level"], expected_level)

        # One missing field lowers the base to 0.6*0.8 = 0.48.
        missing = synthetic(body=None)
        boundary_cases = [
            ({}, 0.48, "low"),
            ({"body": "full"}, 0.56, "low"),
            ({"body": "full", "tannin": "high"}, 0.64, "low"),
            ({"body": "full", "tannin": "high", "acidity": "medium"}, 0.72, "medium"),
            (
                {"body": "full", "tannin": "high", "acidity": "medium", "sweetness": "dry"},
                0.8,
                "high",
            ),
        ]
        for prefs, expected_score, expected_level in boundary_cases:
            with self.subTest(missing_prefs=prefs):
                conf = build_recommendation_explanation(missing, prefs)["confidence"]
                self.assertEqual(conf["score"], expected_score)
                self.assertEqual(conf["level"], expected_level)

    def test_confidence_counters_and_formula_disclosure(self):
        conf = build_recommendation_explanation(
            self.rutherglen,
            {"body": "full", "tannin": "high", "acidity": "high", "sweetness": "sweet"},
        )["confidence"]
        self.assertEqual(conf["known_dimensions"], 1)
        self.assertEqual(conf["selected_dimensions"], 4)
        self.assertEqual(conf["total_dimensions"], 5)
        self.assertEqual(conf["score"], 0.44)
        self.assertEqual(conf["label"], "低")
        self.assertIn("数据完整度 1/5", conf["basis"])
        self.assertIn("已选偏好 4/5", conf["basis"])
        self.assertIn("不是酒款品质评分", conf["disclosure"])
        self.assertIn("不是统计概率", conf["disclosure"])

    def test_custom_weights_echoed_in_rule_and_text(self):
        weights = {
            "body_match": 0.5,
            "tannin_match": 0.125,
            "acidity_match": 0.125,
            "sweetness_match": 0.125,
            "food_pairing": 0.125,
        }
        exp = build_recommendation_explanation(
            synthetic(), {"body": "full"}, weights=weights
        )
        self.assertEqual(exp["rules"][0]["weight"], 0.5)
        self.assertIn("权重 50%", exp["rules"][0]["text"])
        self.assertEqual(exp["confidence"]["score"], 0.68)
        self.assertEqual(SCORING_WEIGHTS["body_match"], 0.3)

    def test_resolve_weights_returns_safe_copy(self):
        copied = resolve_weights()
        copied["body_match"] = 0.9
        self.assertEqual(SCORING_WEIGHTS["body_match"], 0.3)
        self.assertIsNot(resolve_weights(), SCORING_WEIGHTS)

    def test_explanation_weighted_sum_matches_composite_score(self):
        fixtures = [
            (self.caber, {"body": "full", "tannin": "high", "food_pairing": "red_meat"}),
            (self.pauillac, {"body": "medium", "acidity": "high"}),
            (self.rutherglen, {"body": "full", "tannin": "high", "acidity": "high"}),
            (synthetic(body="light"), {"body": "full"}),
            (synthetic(food_pairings=[]), {"food_pairing": "red_meat"}),
        ]
        for wine, prefs in fixtures:
            with self.subTest(wine=wine["id"], prefs=prefs):
                exp = build_recommendation_explanation(wine, prefs)
                weighted = round(
                    sum(r["score"] * r["weight"] for r in exp["rules"]), 3
                )
                self.assertEqual(weighted, calculate_composite_score(wine, prefs))

    def test_all_candidates_have_five_rules_and_complete_gap_accounting(self):
        prefs = {
            "body": "full",
            "tannin": "high",
            "acidity": "medium",
            "sweetness": "dry",
            "food_pairing": "red_meat",
        }
        self.assertEqual(len(self.db), 247)
        for wid, wine in self.db.items():
            with self.subTest(wine=wid):
                exp = build_recommendation_explanation(wine, prefs)
                self.assertEqual(len(exp["rules"]), 5)
                self.assertEqual(len(exp["global_gaps"]), 3)
                statuses = [r["status"] for r in exp["rules"]]
                non_neutral = [
                    s for s in statuses if s in ("matched", "partial", "mismatch")
                ]
                neutral = [
                    s for s in statuses if s in ("neutral-unselected", "neutral-missing")
                ]
                # Every neutral dimension is accounted for as an explicit gap.
                self.assertEqual(len(exp["gaps"]), len(neutral), wid)
                self.assertEqual(len(non_neutral) + len(neutral), 5, wid)
                for rule in exp["rules"]:
                    self.assertIn(rule["status"], EXPLANATION_META["status_labels"])
                    self.assertTrue(rule["text"])
                    self.assertNotIn("None", rule["text"])

    def test_explanation_never_fabricates_bottle_level_claims(self):
        scoped = [
            "最佳适饮期",
            "帕克满分",
            "98 分",
            "¥",
            "元/瓶",
        ]
        for wid in ("cabernet-sauvignon", "appellation-pauillac", "appellation-rutherglen"):
            exp = build_recommendation_explanation(self.db[wid], {"body": "full"})
            blob = json.dumps(exp, ensure_ascii=False)
            for phrase in scoped:
                self.assertNotIn(phrase, blob, f"{wid}: {phrase}")

    def test_recommend_wines_attaches_explanation_matching_standalone(self):
        prefs = {"body": "full", "tannin": "high", "food_pairing": "red_meat"}
        recs = recommend_wines(prefs, top_n=3, color="red")
        self.assertEqual(
            [r["wine"]["id"] for r in recs],
            ["cabernet-sauvignon", "nebbiolo", "syrah"],
        )
        self.assertEqual([r["score"] for r in recs], [0.875, 0.875, 0.875])
        for rec in recs:
            self.assertIn("explanation", rec)
            self.assertEqual(
                rec["explanation"],
                build_recommendation_explanation(rec["wine"], prefs),
            )

    def test_recommend_wines_explanation_respects_custom_weights(self):
        weights = {
            "body_match": 0.5,
            "tannin_match": 0.125,
            "acidity_match": 0.125,
            "sweetness_match": 0.125,
            "food_pairing": 0.125,
        }
        recs = recommend_wines({"body": "full"}, top_n=2, weights=weights)
        self.assertEqual(len(recs), 2)
        for rec in recs:
            self.assertEqual(rec["explanation"]["rules"][0]["weight"], 0.5)
            self.assertIn("权重 50%", rec["explanation"]["rules"][0]["text"])


class TestCapabilitiesAndExports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.advice = json.loads(ADVICE_JSON.read_text(encoding="utf-8"))
        cls.candidates = json.loads(CANDIDATES_JSON.read_text(encoding="utf-8"))

    def test_six_capabilities_exported_with_required_fields(self):
        caps = advisor.SOMMELIER_CAPABILITIES
        self.assertEqual(len(caps), 6)
        self.assertEqual(len({c["id"] for c in caps}), 6)
        required = {
            "id", "label", "summary", "status", "status_label", "engine",
            "engine_label", "availability", "modes", "features", "limits",
        }
        for cap in caps:
            self.assertEqual(set(cap.keys()), required, cap["id"])
            self.assertTrue(cap["label"] and cap["summary"] and cap["status_label"])
            self.assertTrue(cap["features"] and cap["limits"])

    def test_five_delivered_one_planned_model_dialogue(self):
        caps = advisor.SOMMELIER_CAPABILITIES
        delivered = [c for c in caps if c["status"] == "delivered"]
        planned = [c for c in caps if c["status"] == "planned"]
        self.assertEqual(len(delivered), 5)
        self.assertEqual(len(planned), 1)
        model = planned[0]
        self.assertEqual(model["id"], "model-dialogue")
        self.assertIn("规划中", model["status_label"])
        self.assertIn("模型对话", model["status_label"])
        self.assertEqual(model["availability"], "当前不可用")
        self.assertEqual(model["engine"], "model")
        self.assertEqual(model["modes"], [])
        limits = " ".join(model["limits"])
        self.assertIn("模型服务配置", limits)
        self.assertIn("密钥管理", limits)
        self.assertIn("OCR", " ".join(model["features"]))
        self.assertNotIn("已交付", model["status_label"])

    def test_delivered_capabilities_cover_all_eight_modes(self):
        delivered = [c for c in advisor.SOMMELIER_CAPABILITIES if c["status"] == "delivered"]
        modes = [m for c in delivered for m in c["modes"]]
        self.assertEqual(
            set(modes),
            {"recommend", "pairing", "service", "tasting", "poetry", "cellar", "label", "academy"},
        )
        self.assertEqual(len(modes), len(set(modes)))
        for cap in delivered:
            self.assertIn(cap["engine"], {"rules", "local"})
            self.assertTrue(cap["engine_label"])
            self.assertTrue(cap["status_label"].startswith("已交付"))
            self.assertTrue(cap["modes"])
            self.assertEqual(cap["availability"], "离线可用" if cap["engine"] == "rules" else "本机可用")

    def test_advice_payload_exports_capabilities_and_explanation_meta(self):
        self.assertEqual(self.advice["capabilities"], advisor.SOMMELIER_CAPABILITIES)
        self.assertEqual(
            self.advice["recommendation_explanation"], EXPLANATION_META
        )
        self.assertEqual(len(self.advice["recommendation_explanation"]["dimensions"]), 5)
        self.assertEqual(self.advice["version"], 1)

    def test_build_advice_payload_includes_r28_fields(self):
        payload = advisor.build_advice_payload(
            [{"id": "x", "name_zh": "X", "name_en": "X", "type": "grape"}]
        )
        self.assertEqual(payload["capabilities"], advisor.SOMMELIER_CAPABILITIES)
        self.assertEqual(payload["recommendation_explanation"], EXPLANATION_META)

    def test_capability_modes_map_to_real_client_modes(self):
        app = APP.read_text(encoding="utf-8")
        modes = set(re.findall(r"\{ id: '([a-z]+)', label:", app))
        self.assertEqual(
            modes,
            {"recommend", "pairing", "service", "tasting", "poetry", "cellar", "label", "academy"},
        )
        exported_modes = {
            m for c in advisor.SOMMELIER_CAPABILITIES for m in c["modes"]
        }
        self.assertEqual(exported_modes, modes)
        self.assertEqual(
            sum(len(c["modes"]) for c in advisor.SOMMELIER_CAPABILITIES),
            len(modes),
        )


class TestWebAndDocsSync(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = APP.read_text(encoding="utf-8")
        cls.page = PAGE.read_text(encoding="utf-8")
        cls.ts_explain = TS_EXPLAIN.read_text(encoding="utf-8")
        cls.plan = PLAN_DOC.read_text(encoding="utf-8")
        cls.matrix = yaml.safe_load(FEATURE_YAML.read_text(encoding="utf-8"))
        cls.feature_ts = FEATURE_TS.read_text(encoding="utf-8")

    def test_app_source_exposes_six_capabilities_and_explanation_fields(self):
        for needle in (
            "advice.capabilities",
            "六大能力入口",
            "status_label",
            "cap.engine_label",
            "规划中能力",
            "buildRecommendationExplanation",
            "advice.recommendation_explanation",
            "推荐解释：数据来源 / 规则 / 置信度 / 缺口",
            "explanation.data_source",
            "explanation.rules",
            "explanation.confidence",
            "explanation.gaps",
            "explanation.global_gaps",
        ):
            self.assertIn(needle, self.app, needle)

    def test_app_source_does_not_hardcode_capability_status(self):
        # The six capability statuses come from the exported advice payload, not
        # a hand-typed second source in TypeScript.
        self.assertNotIn("model-dialogue", self.app)
        self.assertNotIn("SOMMELIER_CAPABILITIES", self.app)
        self.assertIn("cap.status === 'delivered'", self.app)

    def test_page_source_frames_six_capabilities_and_explanation(self):
        for needle in (
            "六大能力入口",
            "已交付 · 本地规则引擎与本机能力",
            "规划中 · 模型对话",
            "deliveredCapabilities",
            "plannedCapabilities",
            "推荐解释字段",
            "数据来源",
            "规则",
            "置信度",
            "缺口",
            "未接入大语言模型",
        ):
            self.assertIn(needle, self.page, needle)

    def test_ts_explain_mirror_contains_required_fields_and_labels(self):
        for needle in (
            "data_source",
            "rules",
            "confidence",
            "gaps",
            "global_gaps",
            "status_labels",
            "0.6 * (knownCount / total) + 0.4 * (selectedCount / total)",
            "neutral-unselected",
            "neutral-missing",
            "matched",
            "partial",
            "mismatch",
        ):
            self.assertIn(needle, self.ts_explain, needle)

    def test_data_mirror_payload_matches_seed_for_r28(self):
        mirror = ROOT / "apps" / "site" / "public" / "data" / "sommelier-advice.json"
        self.assertEqual(
            ADVICE_JSON.read_bytes(), mirror.read_bytes(),
            "sommelier-advice.json mirror drifted from seed",
        )

    def test_feature_status_r28_entries_and_honesty(self):
        cross = self.matrix["cross_cutting"]["ai_sommelier"]["features"]
        by_id = {f["id"]: f for f in cross}
        for fid in ("recommendation-explanation", "six-capability-entries"):
            self.assertIn(fid, by_id)
            self.assertEqual(by_id[fid]["status"], "completed")
            self.assertTrue(by_id[fid]["verified"])
        self.assertEqual(by_id["real-llm-chat"]["status"], "not-configured")
        self.assertFalse(by_id["real-llm-chat"]["verified"])
        self.assertIn("247", " ".join(by_id["recommendation-engine"]["limitations"]))
        raw = FEATURE_YAML.read_text(encoding="utf-8")
        self.assertNotIn("172 个候选", raw)
        self.assertEqual(self.matrix["last_updated"], "2026-12-21")

    def test_feature_status_generated_ts_synced(self):
        for fid in ("recommendation-explanation", "six-capability-entries"):
            self.assertIn(f'"id": "{fid}"', self.feature_ts)
        self.assertIn("247 个候选：108 品种 + 139 产区", self.feature_ts)

    def test_plan_docs_synced_with_r28(self):
        for needle in (
            "六大能力入口",
            "247 项（108 葡萄品种 + 139 产区）",
            "数据来源",
            "规则",
            "置信度",
            "缺口",
            "规划中 · 模型对话",
            "0.6 × (有数据维度 / 5) + 0.4 × (已选偏好 / 5)",
            "2.0",
        ):
            self.assertIn(needle, self.plan, needle)

    def test_no_new_forbidden_network_or_key_strings_in_app(self):
        for forbidden in ("XMLHttpRequest", "FormData(", "input type=\"file\"",
                          "openai", "apiKey", "API_KEY"):
            self.assertNotIn(forbidden, self.app)
        for match in re.finditer(r"fetch\(([^)]*)\)", self.app):
            self.assertIn("data/sommelier-", match.group(1))

    def test_wcag_opacity_floor_not_broken_in_r28_sources(self):
        for name, text in (("SommelierApp.tsx", self.app), ("index.astro", self.page)):
            for match in re.finditer(r"text-ink/(\d+)", text):
                self.assertGreaterEqual(
                    int(match.group(1)), 72, f"{name}: text-ink/{match.group(1)} too faint"
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
