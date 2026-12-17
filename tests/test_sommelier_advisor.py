"""Tests for the AI Sommelier advisory layer (serving, pairing, poetry, routing)."""
import unittest

from pipelines.sommelier.advisor import (
    PAIRING_PRINCIPLES,
    SERVING_TEXT,
    TASTING_FRAMEWORK,
    build_advice_payload,
    classify_intent,
    compact_serving,
    pairing_advice,
    poetic_lines,
    serving_advice,
)


CABERNET = {
    "id": "cabernet-sauvignon",
    "name_zh": "赤霞珠",
    "name_en": "Cabernet Sauvignon",
    "type": "grape",
    "color": "red",
    "body": "full",
    "tannin": "high",
    "acidity": "medium",
    "sweetness": "dry",
    "aroma": ["黑加仑", "雪松", "青椒（未全熟）"],
    "food_pairings": ["red_meat", "game", "aged_cheese"],
}

PINOT = {
    "id": "pinot-noir",
    "name_zh": "黑皮诺",
    "name_en": "Pinot Noir",
    "type": "grape",
    "color": "red",
    "body": "light",
    "tannin": "low",
    "acidity": "high",
    "sweetness": "dry",
    "aroma": ["樱桃", "草莓", "蘑菇"],
    "food_pairings": ["poultry", "vegetarian", "mushroom"],
}

CHARDONNAY = {
    "id": "chardonnay",
    "name_zh": "霞多丽",
    "name_en": "Chardonnay",
    "type": "grape",
    "color": "white",
    "body": "full",
    "tannin": "low",
    "acidity": "medium",
    "sweetness": "dry",
    "aroma": ["柑橘", "白花", "奶油"],
    "food_pairings": ["white_fish", "creamy_sauce", "poultry"],
}

SAUTERNES = {
    "id": "appellation-sauternes",
    "name_zh": "苏玳",
    "name_en": "Sauternes",
    "type": "appellation",
    "color": "white",
    "body": "full",
    "tannin": "low",
    "acidity": "high",
    "sweetness": "sweet",
    "styles": ["贵腐甜酒"],
    "aroma": [],
    "food_pairings": [],
}

PORTO = {
    "id": "appellation-porto",
    "name_zh": "波特酒产区",
    "name_en": "Porto",
    "type": "appellation",
    "color": None,
    "body": None,
    "tannin": None,
    "acidity": None,
    "sweetness": "dry",
    "styles": ["深色甜润与陈年坚果香"],
    "aroma": [],
    "food_pairings": [],
}


class TestServingAdvice(unittest.TestCase):
    def test_full_tannic_red_temp_and_decant(self):
        code = compact_serving(CABERNET)
        self.assertEqual(code["t"], [16, 18])
        self.assertEqual(code["g"], "red_full")
        self.assertEqual(code["d"], "red_high")
        adv = serving_advice(CABERNET)
        self.assertEqual(adv["temperature"]["label"], "16–18°C")
        self.assertEqual(adv["glass"]["name"], "波尔多杯")
        self.assertTrue(adv["decant"]["needed"])
        self.assertEqual(adv["decant"]["minutes"], [45, 90])

    def test_light_red_no_decant(self):
        adv = serving_advice(PINOT)
        self.assertEqual(adv["temperature"]["label"], "13–15°C")
        self.assertFalse(adv["decant"]["needed"])
        self.assertIn("勃艮第", adv["glass"]["name"])

    def test_full_white_warmer_than_light_white(self):
        adv = serving_advice(CHARDONNAY)
        self.assertEqual(adv["temperature"]["label"], "10–13°C")
        self.assertIn("大肚", adv["glass"]["name"])
        self.assertFalse(adv["decant"]["needed"])

    def test_sweet_wine_cold_small_glass(self):
        adv = serving_advice(SAUTERNES)
        self.assertEqual(adv["temperature"]["label"], "6–8°C")
        self.assertIn("甜酒杯", adv["glass"]["name"])

    def test_fortified_falls_back_to_state(self):
        adv = serving_advice(PORTO)
        self.assertEqual(adv["temperature"]["label"], "13–16°C")
        self.assertIn("雪莉杯", adv["glass"]["name"])
        self.assertIsNone(adv["decant"]["needed"])

    def test_unknown_structure_is_generic_not_invented(self):
        adv = serving_advice({"id": "x", "color": None, "body": None, "tannin": None})
        self.assertEqual(adv["temperature"]["label"], "12–16°C")
        self.assertEqual(adv["glass"]["name"], "通用品酒杯")

    def test_decant_never_claims_vintage_formula(self):
        adv = serving_advice(CABERNET)
        self.assertIn("瓶中状态", adv["decant"]["reason"])
        self.assertEqual(adv["scope"], "style")

    def test_serving_text_codes_are_all_used_and_parse(self):
        for group in ("glass", "decant"):
            for key, value in SERVING_TEXT[group].items():
                self.assertIn("|", value, f"{group}.{key} must be 'text|why'")
        for key, value in SERVING_TEXT["after"].items():
            self.assertTrue(value)


class TestPairingAdvice(unittest.TestCase):
    def test_cabernet_with_red_meat_is_best(self):
        res = pairing_advice("red_meat", CABERNET)
        self.assertEqual(res["fit"], "best")
        self.assertTrue(any("单宁" in r for r in res["reasons"]))

    def test_high_tannin_with_spicy_flags_conflict(self):
        res = pairing_advice("spicy", CABERNET)
        self.assertIn(res["fit"], ("avoid", "good"))
        self.assertTrue(any("辣" in c or "单宁" in c for c in res["conflicts"]))

    def test_dry_wine_with_dessert_flags_conflict(self):
        res = pairing_advice("dessert", CABERNET)
        self.assertEqual(res["fit"], "avoid")
        self.assertTrue(any("干型" in c for c in res["conflicts"]))

    def test_high_tannin_with_shellfish_is_avoid(self):
        res = pairing_advice("shellfish", CABERNET)
        self.assertEqual(res["fit"], "avoid")

    def test_unknown_food_is_unknown(self):
        res = pairing_advice("not-a-food", CABERNET)
        self.assertEqual(res["fit"], "unknown")

    def test_unknown_candidate_is_not_scored(self):
        res = pairing_advice("red_meat", {"id": "x", "color": None})
        self.assertEqual(res["fit"], "unknown")
        self.assertTrue(any("无法" in r for r in res["reasons"]))

    def test_every_food_principle_has_required_fields(self):
        for key, p in PAIRING_PRINCIPLES.items():
            for field in ("label", "wants", "why", "avoid", "examples"):
                self.assertIn(field, p, f"{key} missing {field}")
            self.assertTrue(p["why"], f"{key} needs a chemistry rationale")


class TestTastingFramework(unittest.TestCase):
    def test_four_sections_with_fields(self):
        self.assertEqual(
            list(TASTING_FRAMEWORK), ["visual", "aroma", "palate", "conclusion"]
        )
        for section in TASTING_FRAMEWORK.values():
            self.assertTrue(section["fields"])
            self.assertTrue(section["note"])
            for field in section["fields"]:
                self.assertTrue(field["options"])

    def test_palate_has_required_structural_dimensions(self):
        keys = {f["key"] for f in TASTING_FRAMEWORK["palate"]["fields"]}
        for expected in ("sweetness", "acidity", "tannin", "body", "finish"):
            self.assertIn(expected, keys)


class TestPoetry(unittest.TestCase):
    def test_grounded_in_real_aroma_and_structure(self):
        lines = poetic_lines(CABERNET)
        text = " ".join(lines["paragraph"])
        self.assertIn("黑加仑", text)
        self.assertIn("饱满", text)
        self.assertIn("赤霞珠", text)
        self.assertIn("典型表达", text)

    def test_no_cliche_words(self):
        clauses = ("灵魂", "岁月", "时光", "诗和远方", "治愈", "宿命")
        for c in (CABERNET, PINOT, CHARDONNAY, SAUTERNES, PORTO):
            text = " ".join(poetic_lines(c)["paragraph"]) + poetic_lines(c)["one_line"]
            for word in clauses:
                self.assertNotIn(word, text)

    def test_unknown_candidate_still_honest(self):
        lines = poetic_lines({"id": "x", "name_zh": "测试"})
        self.assertTrue(lines["paragraph"])
        self.assertIn("典型表达", lines["paragraph"][-1])

    def test_scope_note_declares_not_tasting_conclusion(self):
        lines = poetic_lines(PINOT)
        self.assertIn("不是对该瓶酒的品鉴结论", lines["scope_note"])


class TestIntentRouting(unittest.TestCase):
    def test_food_request_routes_to_pairing_with_food(self):
        res = classify_intent("今晚吃牛排，配什么酒")
        self.assertEqual(res["mode"], "pairing")
        self.assertEqual(res["prefs"].get("food"), "red_meat")

    def test_service_request_routes_to_service(self):
        res = classify_intent("这瓶酒需要醒多久？")
        self.assertEqual(res["mode"], "service")

    def test_poetry_request_routes_to_poetry(self):
        res = classify_intent("给这款酒写一段酒评")
        self.assertEqual(res["mode"], "poetry")

    def test_tasting_request_routes_to_tasting(self):
        res = classify_intent("我想记录一次品鉴笔记")
        self.assertEqual(res["mode"], "tasting")

    def test_recommendation_extracts_prefills(self):
        res = classify_intent("推荐一款清爽的白葡萄酒，适合海鲜")
        self.assertEqual(res["mode"], "pairing")  # 海鲜 triggers pairing keywords
        self.assertEqual(res["prefs"].get("color"), "white")
        self.assertEqual(res["prefs"].get("acidity"), "high")
        res2 = classify_intent("推荐一款饱满的红葡萄酒")
        self.assertEqual(res2["mode"], "recommend")
        self.assertEqual(res2["prefs"].get("color"), "red")
        self.assertEqual(res2["prefs"].get("body"), "full")

    def test_budget_mention_is_disclosed_not_ignored(self):
        res = classify_intent("预算 200 元推荐一款红酒")
        self.assertTrue(any("价格" in n for n in res["notes"]))
        self.assertIn("未接入大语言模型", res["disclosure"])


class TestPayload(unittest.TestCase):
    def test_payload_compacts_and_covers_all_candidates(self):
        cands = [CABERNET, PINOT, CHARDONNAY, SAUTERNES, PORTO]
        payload = build_advice_payload(cands)
        self.assertEqual(set(payload["serving"]), {c["id"] for c in cands})
        self.assertEqual(set(payload["poetry"]), {c["id"] for c in cands})
        self.assertIn("serving_text", payload)
        self.assertIn("pairing_principles", payload)
        self.assertIn("tasting_framework", payload)
        self.assertIn("label_checklist", payload)
        # compact serving is short codes, not full text
        self.assertLessEqual(set(payload["serving"]["cabernet-sauvignon"]), {"t", "tc", "g", "d", "s"})

    def test_no_pending_verification_markers_in_payload(self):
        import json
        payload = build_advice_payload([CABERNET, PINOT])
        blob = json.dumps(payload, ensure_ascii=False)
        self.assertNotIn("待核验", blob)
        self.assertNotIn("待核实", blob)


if __name__ == "__main__":
    unittest.main()
