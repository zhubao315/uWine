"""R13 sommelier recommendation explainability UX acceptance tests (2026-12-18).

Covers:
- Per-candidate reasons exist and are honest (structure-match phrasing, no
  quality/price claims).
- Live re-rank feedback: after submit, changing a preference select re-ranks
  results via useMemo AND surfaces an explicit status line (no silent update).
- submittedPrefs snapshot is set on every explicit-submit path (button,
  intent routing, presets) and cleared on reset.
- Empty state exists as honest fallback (data-load failure / empty pool).
"""

import re
import unittest
from pathlib import Path

SITE_SRC = Path(__file__).resolve().parents[1] / "apps" / "site" / "src"
APP = SITE_SRC / "components" / "SommelierApp.tsx"


class ReasonsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = APP.read_text(encoding="utf-8")

    def test_reasons_function_exists(self):
        self.assertIn("function reasons(", self.src)

    def test_reasons_are_structure_based(self):
        # Reasons must reference preference dimensions (body/tannin/acidity/food),
        # never quality or price claims.
        m = re.search(r"function reasons\(.*?\n}", self.src, re.S)
        self.assertIsNotNone(m, "reasons() function not found")
        body = m.group(0)
        for dim in ("body", "tannin", "acidity", "food"):
            self.assertIn(dim, body, f"reasons() ignores preference dimension {dim}")
        for forbidden in ("品质", "价格", "评分", "获奖"):
            self.assertNotIn(forbidden, body, f"reasons() contains quality claim: {forbidden}")

    def test_reasons_fallback_is_honest(self):
        # When no preference matches, the fallback must not invent a reason.
        self.assertIn("基于结构特征的综合匹配", self.src)

    def test_scoring_disclosure_present(self):
        # The scoring weights disclosure (30/20/15/10/25) must stay visible.
        self.assertIn("酒体 30% · 单宁 20% · 酸度 15% · 甜度 10% · 食物搭配 25%", self.src)


class LiveRankFeedbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = APP.read_text(encoding="utf-8")

    def test_submitted_prefs_snapshot_state(self):
        self.assertIn("submittedPrefs", self.src)
        self.assertIn("useState<Prefs | null>(null)", self.src)

    def test_snapshot_set_on_all_submit_paths(self):
        # Every setSubmitted(true) must be paired with setSubmittedPrefs(...)
        # so the staleness comparison has a baseline.
        submits = [m.start() for m in re.finditer(r"setSubmitted\(true\)", self.src)]
        self.assertGreaterEqual(len(submits), 3, "expected ≥3 explicit submit paths")
        for pos in submits:
            window = self.src[max(0, pos - 200) : pos + 200]
            self.assertIn(
                "setSubmittedPrefs",
                window,
                f"setSubmitted(true) at offset {pos} lacks setSubmittedPrefs pairing",
            )

    def test_reset_clears_snapshot(self):
        m = re.search(r"setSubmitted\(false\)", self.src)
        self.assertIsNotNone(m)
        window = self.src[m.start() - 200 : m.start() + 200]
        self.assertIn("setSubmittedPrefs(null)", window)

    def test_status_line_exists_and_is_honest(self):
        # The re-rank indicator must state the truth: results update live.
        self.assertIn("已按新偏好实时重排", self.src)
        self.assertIn('role="status"', self.src)

    def test_status_line_compares_snapshots(self):
        self.assertIn(
            "JSON.stringify(submittedPrefs) !== JSON.stringify(prefs)",
            self.src,
        )


class EmptyStateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = APP.read_text(encoding="utf-8")

    def test_empty_state_message_exists(self):
        self.assertIn("没有匹配的候选，请放宽条件", self.src)

    def test_color_filter_has_fallback(self):
        # The engine soft-ranks; color is the only hard filter and it falls
        # back to the full pool when the filtered set is empty (no dead end).
        self.assertRegex(
            self.src,
            r"const filtered = candidates\.filter\(\(c\) => c\.color === prefs\.color\);\s*"
            r"if \(filtered\.length\) pool = filtered;",
        )


class ExplainabilityCopyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = APP.read_text(encoding="utf-8")

    def test_pairing_fit_reasons_exist(self):
        # The pairing mode explains fit per candidate (best/good/avoid + reasons).
        self.assertIn("pairingFit", self.src)
        self.assertIn("该候选缺少结构数据，无法做出有依据的搭配判断。", self.src)

    def test_serving_explanations_carry_reasons(self):
        # Serving advice shows WHY (glassWhy / decant why), not just WHAT.
        self.assertIn("杯型理由", self.src)
        self.assertIn("醒酒说明", self.src)


if __name__ == "__main__":
    unittest.main()
