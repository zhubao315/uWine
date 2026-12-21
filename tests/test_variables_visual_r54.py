"""R54 acceptance tests: 12 Variables original diagrams."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "apps" / "site" / "src"
LIB = SITE / "lib" / "variables-visual.ts"
GLYPH = SITE / "components" / "variables" / "VariableGlyph.astro"
MASTER = SITE / "components" / "variables" / "VariableMasterDiagram.astro"
EXPERIMENT = SITE / "components" / "variables" / "ControlledExperimentDiagram.astro"
MATRIX = SITE / "components" / "variables" / "WineComparisonMatrix.astro"
PAGE = SITE / "pages" / "framework" / "index.astro"
EXPLORER = SITE / "components" / "VariableExplorer.tsx"
NODE_TEST = ROOT / "apps" / "site" / "tests" / "variables-visual.test.ts"
DIST = ROOT / "apps" / "site" / "dist"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TestVariableVisualSources(unittest.TestCase):
    def setUp(self):
        self.lib = read(LIB)
        self.master = read(MASTER)
        self.page = read(PAGE)

    def test_files_exist(self):
        for path in (LIB, GLYPH, MASTER, EXPERIMENT, MATRIX, PAGE, NODE_TEST):
            self.assertTrue(path.is_file(), path)

    def test_encoding_is_unique_and_deterministic(self):
        self.assertIn("GLYPH_SHAPES", self.lib)
        self.assertIn("GLYPH_PATTERNS", self.lib)
        self.assertIn("index % GLYPH_SHAPES.length", self.lib)
        self.assertIn("Math.floor(index / GLYPH_SHAPES.length)", self.lib)
        self.assertIn("combo: `${shape}-${pattern}`", self.lib)

    def test_no_invented_relationship_graph(self):
        self.assertIn("RELATION_NOTE", self.lib)
        self.assertIn("未给出变量之间的因果权重", self.lib)
        self.assertIn("不画推断关系", self.lib)
        # No fabricated edge/weight data.
        self.assertNotRegex(self.lib, r"weight\s*:\s*[0-9]")
        self.assertNotIn("edges", self.lib)

    def test_control_layers_report_unassigned(self):
        self.assertIn("未分层", self.lib)
        self.assertIn("未标注层级", self.lib)

    def test_glyph_component_is_data_driven(self):
        glyph = read(GLYPH)
        for shape in ("circle", "triangle", "square", "diamond"):
            self.assertIn(f"{shape}:", glyph)
        for pattern in ("solid", "ring", "dotted"):
            self.assertIn(f"pattern === '{pattern}'", glyph)
        self.assertIn('aria-hidden="true"', glyph)
        self.assertNotIn("单宁", glyph)
        self.assertNotIn("风土", glyph)

    def test_master_diagram_uses_real_groups(self):
        self.assertIn("pathGroups(variables)", self.master)
        self.assertIn("controlBreakdown(variables", self.master)
        self.assertIn("<VariableGlyph", self.master)
        self.assertIn("href={`#v-${v.id}`}", self.master)
        self.assertIn("data-path-group", self.master)

    def test_experiment_diagram_is_bounded(self):
        experiment = read(EXPERIMENT)
        self.assertIn("experimentSteps(example)", experiment)
        self.assertIn("part === '改变体验'", experiment)
        self.assertIn("不是已完成的实验结果", experiment)
        self.assertIn("没有任何虚构的对照数据", experiment)

    def test_comparison_matrix_has_no_sample_data(self):
        matrix = read(MATRIX)
        self.assertIn("comparisonRows(variables)", matrix)
        self.assertIn("待记录", matrix)
        self.assertIn("空白不是零分", matrix)
        self.assertNotRegex(matrix, r"\d+\s*/\s*10")

    def test_page_wires_diagrams_and_explorer_codes(self):
        self.assertIn("<VariableMasterDiagram", self.page)
        self.assertIn("<ControlledExperimentDiagram", self.page)
        self.assertIn("<WineComparisonMatrix", self.page)
        self.assertIn("getVariableFrameworkMeta", self.page)
        self.assertIn("variableCode(v).code", read(EXPLORER))

    def test_no_network_calls(self):
        for source in (self.lib, self.master):
            for forbidden in ("fetch(", "XMLHttpRequest", "apiKey", "API_KEY"):
                self.assertNotIn(forbidden, source)

    def test_node_tests_cover_encoding_and_groups(self):
        node = read(NODE_TEST)
        for token in ("unique shape × pattern", "cycles four shapes", "3/2/3/4", "未分层"):
            self.assertIn(token, node)


class TestBuiltFrameworkPage(unittest.TestCase):
    def test_built_diagrams(self):
        if not DIST.exists():
            self.skipTest("site build not present")
        html = (DIST / "framework" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r'data-path-group="', html)), 4)
        self.assertGreaterEqual(len(re.findall(r'data-variable-glyph="', html)), 13)
        self.assertIn("data-experiment-diagram", html)
        self.assertIn("data-comparison-matrix", html)
        self.assertGreaterEqual(html.count("待记录"), 24)


if __name__ == "__main__":
    unittest.main()
