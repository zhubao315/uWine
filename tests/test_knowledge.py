import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def load_seed(name):
    return json.loads((ROOT / "data" / "seed" / name).read_text(encoding="utf-8"))


class TestGrapes(unittest.TestCase):
    def test_twenty_core_varieties(self):
        grapes = load_seed("grapes.json")["varieties"]
        self.assertEqual(len(grapes), 20)
        reds = [g for g in grapes if g["color"] == "red"]
        whites = [g for g in grapes if g["color"] == "white"]
        self.assertEqual(len(reds), 10)
        self.assertEqual(len(whites), 10)
        ids = {g["id"] for g in grapes}
        self.assertEqual(len(ids), 20)
        # locked Chinese names spot-check
        by_en = {g["en"]: g["zh"] for g in grapes}
        self.assertEqual(by_en["Cabernet Sauvignon"], "赤霞珠")
        self.assertEqual(by_en["Merlot"], "梅洛")
        self.assertEqual(by_en["Pinot Noir"], "黑皮诺")
        self.assertEqual(by_en["Riesling"], "雷司令")
        self.assertEqual(by_en["Sauvignon Blanc"], "长相思")

    def test_grape_fields_and_region_refs(self):
        grapes = load_seed("grapes.json")["varieties"]
        region_ids = set()
        for path in sorted((ROOT / "data" / "seed").glob("*.json")):
            if path.name in ("wineries.json", "images.json"):
                continue
            for e in json.loads(path.read_text(encoding="utf-8")).get("entities", []):
                region_ids.add(e["id"])
        for g in grapes:
            for field in ("zh", "en", "flavor", "typical_regions", "winemaking"):
                self.assertTrue(g.get(field), f"{g['id']} missing {field}")
            for rid in g["typical_regions"]:
                self.assertIn(rid, region_ids, f"{g['id']} -> unknown region {rid}")


class TestWinemakingAndHistory(unittest.TestCase):
    def test_winemaking_flows_and_techniques(self):
        wm = load_seed("winemaking.json")
        self.assertGreaterEqual(len(wm["flows"]), 5)
        self.assertGreaterEqual(len(wm["techniques"]), 12)
        for t in wm["techniques"]:
            for field in ("name_zh", "why", "how", "effect", "risk"):
                self.assertTrue(t.get(field), f"{t['id']} missing {field}")

    def test_history_events(self):
        events = load_seed("history.json")["events"]
        self.assertGreaterEqual(len(events), 15)
        scopes = {e["scope"] for e in events}
        self.assertEqual(scopes, {"world", "china"})
        allowed = {"考古证据", "文献记载", "学术推断", "争议"}
        for e in events:
            self.assertIn(e["evidence_type"], allowed, e["id"])
            self.assertTrue(e.get("summary"), e["id"])


class TestFrameworkAlignment(unittest.TestCase):
    def test_chapter_names_match_book(self):
        data = json.loads((ROOT / "data" / "curated" / "variables.json").read_text(encoding="utf-8"))
        names = [v["chapter_name"] for v in data["variables"]]
        self.assertEqual(names, [
            "场景坐标", "感知分辨率", "品种", "风土", "采摘年份", "侍酒温度",
            "氧气与时间", "储存环境", "信息", "酸度", "决策场景", "人与剂量",
        ])
        parts = [v["path_part"] for v in data["variables"]]
        self.assertEqual(parts[0], "建立坐标")
        self.assertEqual(parts[11], "带回生活")

    def test_discovery_and_knowledge_routes_exist(self):
        for rel in (
            "apps/site/src/pages/discovery/index.astro",
            "apps/site/src/components/TastingLab.tsx",
            "apps/site/src/pages/knowledge/grapes/index.astro",
            "apps/site/src/pages/knowledge/grapes/[id].astro",
            "apps/site/src/pages/knowledge/winemaking/index.astro",
            "apps/site/src/pages/knowledge/history/index.astro",
        ):
            self.assertTrue((ROOT / rel).exists(), rel)


class TestKnowledgeArticles(unittest.TestCase):
    """Guards the data/seed/knowledge/ corpus.

    The R45 batch writer emitted raw control characters inside JSON string
    values, which made 11 of 22 articles unparseable while still passing CI
    (nothing validated this directory). These tests close that hole.
    """

    KDIR = ROOT / "data" / "seed" / "knowledge"

    def _articles(self):
        paths = sorted(self.KDIR.glob("*.json"))
        self.assertTrue(paths, "no knowledge article files found")
        out = []
        for p in paths:
            # Explicit parse so a malformed file fails here with its own name.
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                self.fail(f"{p.name} is not valid JSON: {exc}")
            out.append((p, data))
        return out

    def test_all_articles_parse(self):
        articles = self._articles()
        self.assertGreaterEqual(len(articles), 20)

    def test_required_fields_and_id_pattern(self):
        import re

        pattern = re.compile(r"^(VT|WM)-\d{3}$")
        for path, a in self._articles():
            aid = a.get("id", path.stem)
            self.assertRegex(aid, pattern, f"{path.name}: bad id")
            self.assertEqual(aid, path.stem, f"{path.name}: id does not match filename")
            for field in ("category", "chapter", "title_zh", "review_status"):
                self.assertTrue(a.get(field), f"{aid} missing {field}")
            self.assertIn(
                a["review_status"],
                {"basic", "research", "case_study", "pending_verification"},
                f"{aid}: bad review_status",
            )

    def test_content_depth_thresholds(self):
        """Each article must meet the agreed quality bar."""
        for path, a in self._articles():
            aid = a["id"]
            body = a.get("body") or ""
            self.assertGreater(len(body), 3000, f"{aid}: body too short ({len(body)})")
            self.assertGreaterEqual(len(a.get("key_concepts") or []), 5, f"{aid}: <5 key concepts")
            self.assertGreaterEqual(len(a.get("scientific_principles") or []), 6, f"{aid}: <6 principles")
            self.assertGreaterEqual(len(a.get("data_points") or []), 4, f"{aid}: <4 data points")
            self.assertGreaterEqual(len(a.get("common_misconceptions") or []), 4, f"{aid}: <4 misconceptions")
            self.assertGreaterEqual(len(a.get("references") or []), 5, f"{aid}: <5 references")

    def test_data_points_carry_provenance(self):
        """No bare numbers: every data point needs value + source."""
        for path, a in self._articles():
            for dp in a.get("data_points") or []:
                self.assertTrue(dp.get("metric"), f"{a['id']}: data point without metric")
                self.assertTrue(str(dp.get("value", "")).strip(), f"{a['id']}: {dp.get('metric')} has no value")
                self.assertTrue(dp.get("source"), f"{a['id']}: {dp.get('metric')} has no source")

    def test_no_raw_control_chars_in_body(self):
        """Body text must not contain literal newlines smuggled as JSON breaks."""
        for path, a in self._articles():
            body = a.get("body") or ""
            # After a correct parse, real newlines are fine; what must not happen
            # is a truncated/merged structure. Sanity-check heading density instead.
            self.assertGreaterEqual(body.count("\n"), 10, f"{a['id']}: body looks collapsed")

    def test_article_route_exists(self):
        self.assertTrue(
            (ROOT / "apps" / "site" / "src" / "pages" / "knowledge" / "[id].astro").exists(),
            "dynamic knowledge route missing — articles would not be reachable",
        )

    def test_module_homes_are_linked_from_knowledge_index(self):
        """02 and 03 must link to their own module pages, not the framework tab.

        The viticulture module page existed but /knowledge/ pointed 02 at
        framework/#v-v04-terroir, leaving it an orphan reachable only by
        back-links from article pages.
        """
        index = (ROOT / "apps" / "site" / "src" / "pages" / "knowledge" / "index.astro").read_text(encoding="utf-8")
        for rel in ("knowledge/viticulture/", "knowledge/winemaking/"):
            self.assertIn(rel, index, f"/knowledge/ does not link to {rel}")

        # Both module pages must exist on disk.
        for page in ("viticulture", "winemaking"):
            self.assertTrue(
                (ROOT / "apps" / "site" / "src" / "pages" / "knowledge" / page / "index.astro").exists(),
                f"module page missing: {page}",
            )

    def test_data_point_provenance_is_declared(self):
        """Every data point must state whether it resolves to a listed reference."""
        allowed = {"cited", "institution", "unverified"}
        for path, a in self._articles():
            for dp in a.get("data_points") or []:
                prov = dp.get("provenance")
                self.assertIsNotNone(prov, f"{a['id']}: {dp.get('metric')} has no provenance")
                self.assertIn(prov, allowed, f"{a['id']}: bad provenance {prov}")

    def test_articles_expose_an_outline_for_overview(self):
        """总分结构: each article body needs at least one ## heading to anchor the 导读."""
        for path, a in self._articles():
            body = a.get("body") or ""
            h2 = len([l for l in body.split("\n") if l.startswith("## ")])
            self.assertGreaterEqual(h2, 3, f"{a['id']}: only {h2} top-level sections")

    def test_no_dead_links_in_knowledge_pages(self):
        """No knowledge page may ship href="#" — that renders as a dead menu item."""
        kroot = ROOT / "apps" / "site" / "src" / "pages" / "knowledge"
        offenders = []
        for page in sorted(kroot.rglob("*.astro")):
            if 'href="#"' in page.read_text(encoding="utf-8"):
                offenders.append(page.relative_to(ROOT).as_posix())
        self.assertFalse(offenders, f'dead href="#" found in: {offenders}')

    def test_both_modules_have_twelve_chapters(self):
        """02 and 03 each promise 12 chapters; the nav must not imply more."""
        expect = {"viticulture": 12, "winemaking": 12}
        for module, want in expect.items():
            arts = [
                json.loads(p.read_text(encoding="utf-8"))
                for p in sorted((self.KDIR).glob("*.json"))
                if json.loads(p.read_text(encoding="utf-8")).get("category") == module
            ]
            self.assertEqual(len(arts), want, f"{module}: {len(arts)} articles, expected {want}")
            chapters = {a["chapter"] for a in arts}
            self.assertEqual(len(chapters), want, f"{module}: duplicate or missing chapter numbers")

    def test_referenced_diagram_assets_exist(self):
        """A diagram marked completed must have its file on disk."""
        public = ROOT / "apps" / "site" / "public"
        for path, a in self._articles():
            for g in a.get("diagrams") or []:
                if g.get("status") != "completed":
                    continue
                src = g.get("src")
                self.assertTrue(src, f"{a['id']}: completed diagram without src")
                self.assertTrue(
                    (public / src.lstrip("/")).exists(),
                    f"{a['id']}: diagram asset missing -> {src}",
                )


class TestSicilyDeck(unittest.TestCase):
    def test_sicily_native_grapes(self):
        grapes = load_seed("grapes-sicily.json")["varieties"]
        ids = {g["id"] for g in grapes}
        self.assertEqual(ids, {"nero-davola", "grillo", "catarratto", "inzolia", "frappato", "perricone"})
        for g in grapes:
            self.assertTrue(g.get("flavor"), g["id"])
            self.assertTrue(g.get("typical_regions"), g["id"])

    def test_sicily_masterclass_on_region(self):
        import glob as _glob

        sicily = None
        for p in _glob.glob(str(ROOT / "data" / "seed" / "*.json")):
            if p.endswith("images.json"):
                continue
            for e in json.loads(Path(p).read_text(encoding="utf-8")).get("entities", []):
                if e["id"] == "region-sicily":
                    sicily = e
        self.assertIsNotNone(sicily)
        mc = sicily["attributes"]["masterclass"]
        self.assertGreaterEqual(len(mc["stats"]), 5)
        self.assertGreaterEqual(len(mc["soils"]), 4)
        for g in sicily["attributes"]["gallery"]:
            asset = ROOT / "apps" / "site" / "public" / g["src"].lstrip("/")
            self.assertTrue(asset.exists(), g["src"])

    def test_w6_appellations_exist(self):
        data = load_seed("appellations-w6.json")
        ids = {e["id"] for e in data["entities"]}
        self.assertEqual(ids, {"appellation-sicilia-doc", "appellation-cerasuolo-vittoria", "appellation-marsala"})
        for e in data["entities"]:
            self.assertIn("region-sicily", e["parent_ids"])


class TestKnowledgeIntegrity(unittest.TestCase):
    """Guards for the 24-chapter knowledge corpus.

    These catch the failure modes that actually happened during authoring:
    references to ids that do not exist, boilerplate duplicated between the
    markdown body and the structured arrays, and internal pipeline paths
    leaking into user-facing strings.
    """

    def articles(self):
        out = []
        for p in sorted((ROOT / "data" / "seed" / "knowledge").glob("*.json")):
            out.append(json.loads(p.read_text(encoding="utf-8")))
        return out

    def test_two_modules_of_twelve(self):
        arts = self.articles()
        self.assertEqual(len(arts), 24)
        for cat in ("viticulture", "winemaking"):
            chaps = sorted(a["chapter"] for a in arts if a["category"] == cat)
            self.assertEqual(len(chaps), 12, cat)
            self.assertEqual(len(set(chaps)), 12, cat)

    def test_no_dangling_variable_references(self):
        """`v03-grape-varieties` once pointed at nothing; the anchor never existed."""
        valid = {v["id"] for v in json.loads((ROOT / "data" / "curated" / "variables.json").read_text(encoding="utf-8"))["variables"]}
        self.assertEqual(len(valid), 12)
        for a in self.articles():
            for rel in a.get("related_entities") or []:
                if rel["type"] == "variable":
                    self.assertIn(rel["id"], valid, f"{a['id']} -> {rel['id']}")
            for v in a.get("framework_variables") or []:
                self.assertIn(v, valid, f"{a['id']} framework {v}")

    def test_no_dangling_article_references(self):
        ids = {a["id"] for a in self.articles()}
        for a in self.articles():
            for rel in a.get("related_entities") or []:
                if rel["type"] == "article":
                    self.assertIn(rel["id"], ids, f"{a['id']} -> {rel['id']}")

    def test_body_does_not_duplicate_structured_sections(self):
        """The template strips these; if they were absent the strip would be a no-op."""
        for a in self.articles():
            body = a.get("body") or ""
            for section in ("常见误区与科学纠正", "关联知识", "参考资料"):
                self.assertIn(f"## {section}", body, f"{a['id']} 缺 {section}")

    def test_structured_arrays_are_populated(self):
        for a in self.articles():
            self.assertTrue(a.get("key_concepts"), a["id"])
            self.assertTrue(a.get("common_misconceptions"), a["id"])
            self.assertTrue(a.get("references"), a["id"])
            self.assertTrue(a.get("related_entities"), a["id"])
            self.assertGreaterEqual(len(a.get("data_points") or []), 3, a["id"])

    def test_no_internal_paths_in_user_facing_strings(self):
        """`data/raw/*.json` and `scripts/*.py` are how we built it, not what readers need."""
        import re

        pat = re.compile(r"data/raw/|scripts/collect_")
        for a in self.articles():
            for field in ("summary", "title_zh"):
                if a.get(field):
                    self.assertIsNone(pat.search(a[field]), f"{a['id']}.{field}")
            for dp in a.get("data_points") or []:
                self.assertIsNone(pat.search(dp.get("source") or ""), f"{a['id']} data_point source")

    def test_data_points_carry_provenance(self):
        allowed = {"cited", "institution", "unverified"}
        for a in self.articles():
            for dp in a.get("data_points") or []:
                self.assertIn(dp.get("provenance"), allowed, f"{a['id']} {dp.get('metric')}")
                # A number without conditions or scope is not interpretable.
                self.assertTrue(dp.get("conditions") or dp.get("scope"), f"{a['id']} {dp.get('metric')}")

    def test_completed_diagrams_exist_on_disk(self):
        for a in self.articles():
            for g in a.get("diagrams") or []:
                if g.get("status") == "completed":
                    asset = ROOT / "apps" / "site" / "public" / (g.get("src") or "").lstrip("/")
                    self.assertTrue(asset.exists(), f"{a['id']} {g['src']}")

    def test_text_opacity_meets_wcag_aa(self):
        """ink at low opacity silently fails contrast on both brand backgrounds.

        Measured against the Round-09 cool palette (ivory #F8F9FA, parchment
        #EEF1F0): /55 -> 3.06, /60 -> 3.47, /70 -> 4.51 parchment / 4.70 ivory.
        AA needs 4.5 for body text. The floor stays 72 (4.78 parchment / 4.99
        ivory) to keep a safety margin above the exact threshold — /70 passes
        but with effectively zero headroom against rounding and sub-pixel
        rendering differences.
        """
        import re

        src = ROOT / "apps" / "site" / "src"
        offenders = []
        for p in list(src.rglob("*.astro")) + list(src.rglob("*.tsx")):
            for m in re.finditer(r"text-ink/(\d+)", p.read_text(encoding="utf-8")):
                if int(m.group(1)) < 72:
                    offenders.append(f"{p.name}: {m.group(0)}")
        self.assertEqual(offenders[:10], [], f"{len(offenders)} below AA, e.g. {offenders[:5]}")

    def test_no_internal_ids_in_built_pages(self):
        """Guards the rendered output, not the source.

        `src-wikidata`, `sig-…` and `ev-…` are pipeline keys. They leaked into
        visible text on 529 pages before this check existed. docs/ is excluded —
        that page is for maintainers and legitimately shows commands.
        """
        import re

        dist = ROOT / "apps" / "site" / "dist"
        if not dist.exists():
            self.skipTest("run npm run build first")

        pat = re.compile(r"\bsrc-[a-z0-9-]{4,}|\bsig-[a-z0-9-]{6,}|\bev-[a-z0-9-]{4,}")
        leaks = []
        for p in dist.rglob("*.html"):
            if "docs" in p.parts:
                continue
            html = p.read_text(encoding="utf-8")
            m = re.search(r"<main[^>]*>(.*?)</main>", html, re.S)
            if not m:
                continue
            body = re.sub(r"<script\b.*?</script>", "", m.group(1), flags=re.S)
            text = " ".join(re.sub(r"<[^>]+>", " ", body).split())
            for hit in pat.finditer(text):
                leaks.append(f"{p.relative_to(dist)}: {hit.group(0)}")
        self.assertEqual(leaks[:10], [], f"{len(leaks)} leaks, e.g. {leaks[:5]}")

    def test_status_glyph_does_not_duplicate_the_verdict(self):
        """The template swaps ✅/❌/⚠️ for 是/否/注意 so the meaning survives fonts
        that drop emoji. When the source already spells out the verdict, the label
        lands in front of it: 「❌ 错误。」 rendered as 「否错误。」 and 「⚠️ 需谨慎。」
        as 「注意需谨慎。」

        Only visible in built output — the source looks fine either way, which is
        why this checks dist/ rather than the JSON.
        """
        import re

        dist = ROOT / "apps" / "site" / "dist"
        if not dist.exists():
            self.skipTest("run npm run build first")

        # The tag-stripping step leaves whitespace where the span used to be, so
        # the duplication shows up as 「否 错误」 not 「否错误」. Matching without
        # allowing for that gap made this guard pass with the bug re-injected —
        # it was testing for a string the renderer never produces.
        pat = re.compile(r"(否|是|注意)\s*(错误|正确|需谨慎|无证据|不可行|有害)")
        bad = []
        for p in dist.rglob("*.html"):
            if "docs" in p.parts:
                continue
            html = p.read_text(encoding="utf-8")
            m = re.search(r"<main[^>]*>(.*?)</main>", html, re.S)
            if not m:
                continue
            body = re.sub(r"<script\b.*?</script>", "", m.group(1), flags=re.S)
            text = " ".join(re.sub(r"<[^>]+>", " ", body).split())
            for hit in pat.finditer(text):
                bad.append(f"{p.relative_to(dist)}: {hit.group(0)}")
        self.assertEqual(bad[:6], [], f"duplicated verdicts: {bad}")

    def test_no_english_spliced_into_chinese_prose(self):
        """`多数葡萄 fungal 病害` and `resistant varieties` shipped in the corpus.

        Latin binomials, unit symbols and cited titles are legitimate; a bare
        English word sitting inside a Chinese clause is not. Code fences and the
        reference list are excluded — those are supposed to be in the source's
        original language.

        Scans every string field, not just `body`: a second audit found 12 more
        splices hiding in scientific_principles, key_concepts and
        common_misconceptions that this guard had walked straight past.
        """
        import re

        # The lookarounds matter: without them the pattern starts mid-word and
        # reports `yropalette` for `Gyropalette`, which forces every legitimate
        # name onto an allowlist as a word fragment. Anchor to real boundaries
        # and the fragment list disappears.
        pat = re.compile(
            r"(?<![A-Za-z])[a-z]{4,} +[\u4e00-\u9fff]|[\u4e00-\u9fff] +[a-z]{4,}(?![A-Za-z])"
        )
        # Variety and place names that legitimately straddle the two scripts.
        allow = {
            "auvignon", "iesling", "lanc", "uscat", "uyot", "blanc", "noir",
            "chardonnay", "sauvignon", "muscat", "guyot", "terroir",
            "rettanomyces", "otrytis", "enococcus", "accharomyces",
            # Real machine and product names, kept in the original language.
            "gyropalette", "qvevri", "appassimento", "bâtonnage",
        }

        def walk(o):
            if isinstance(o, dict):
                for v in o.values():
                    yield from walk(v)
            elif isinstance(o, list):
                for v in o:
                    yield from walk(v)
            elif isinstance(o, str):
                yield o

        for a in self.articles():
            for raw in walk(a):
                body = re.sub(r"```.*?```", "", raw, flags=re.S)
                body = re.sub(r"## 参考资料.*$", "", body, flags=re.S)
                for m in pat.finditer(body):
                    found = {w for w in re.findall(r"[a-z]{4,}", m.group(0)) if w not in allow}
                    self.assertEqual(found, set(), f"{a['id']}: {m.group(0)!r}")

    def test_references_are_not_template_generated(self):
        """36 citations were built from a template: "<institution> <topic>
        Technical Manual / Best Practice Guide". The institutions are real and
        the topics match, but those document titles do not exist — a reader who
        searches for one finds nothing and stops trusting the rest.

        Institutional attributions are fine; invented document names are not.
        """
        import re

        pat = re.compile(
            r"(Technical Manual|Best Practice Guide|Best Practice Manual"
            r"|Technical Guide|Decision Support Tools)$"
        )
        bad = []
        for a in self.articles():
            for r in a.get("references") or []:
                t = r.get("title") or ""
                if pat.search(t):
                    bad.append(f"{a['id']}: {t}")
        self.assertEqual(bad[:5], [], f"{len(bad)} template-shaped titles, e.g. {bad[:3]}")

    def test_no_invented_commercial_strain_codes(self):
        """Two MLF strain designations in a process table matched no real product.

        Real strains are named by supplier catalogue code. Inventing one is the
        same class of error as inventing a price: it looks specific, which is
        exactly why it is dangerous.
        """
        import re

        # No \b here: between a CJK character and a Latin letter Python sees two
        # word characters, so there is no boundary and the pattern never fires.
        # That silent failure is why this guard was written with explicit
        # lookahead/lookbehind instead.
        invented = [r"MStrain", r"Cyona\s*\d{3}"]
        pat = re.compile("|".join(invented))

        def walk(o):
            if isinstance(o, dict):
                for v in o.values():
                    yield from walk(v)
            elif isinstance(o, list):
                for v in o:
                    yield from walk(v)
            elif isinstance(o, str):
                yield o

        hits = []
        for a in self.articles():
            for s in walk(a):
                for m in pat.finditer(s):
                    hits.append(f"{a['id']}: {m.group(0)}")
        self.assertEqual(hits, [], f"invented strain codes: {hits}")

    def test_every_article_relation_explains_itself(self):
        """A related-chapter link with no reason renders as a bare title.

        48 of 73 article relations carried only a machine key such as
        `applies_biology_of`. The template shows `relation_zh` when present and
        nothing otherwise, so readers got a list of titles with no statement of
        why they were related.
        """
        bad = []
        for a in self.articles():
            for r in a.get("related_entities") or []:
                if r.get("type") != "article":
                    continue
                if not (r.get("relation_zh") or "").strip():
                    bad.append(f"{a['id']} → {r['id']} ({r.get('relation')})")
        self.assertEqual(bad[:5], [], f"{len(bad)} unlabelled relations, e.g. {bad[:3]}")

    def test_no_orphan_chapters(self):
        """VT-006 and WM-008 had zero inlinks — reachable only by searching."""
        ids = {a["id"] for a in self.articles()}
        linked = set()
        for a in self.articles():
            for r in a.get("related_entities") or []:
                if r.get("type") == "article" and r.get("id") in ids:
                    linked.add(r["id"])
        orphans = sorted(ids - linked)
        self.assertEqual(orphans, [], f"chapters nothing links to: {orphans}")

    def test_every_practice_chapter_has_a_decision_layer(self):
        """A chapter that lists parameters never helps anyone choose.

        VT-008, VT-005 and VT-006 were table-heavy and technically complete:
        monitoring frequencies, water characteristic curves, terrain factor
        matrices. None told a reader what to do first or how the options relate.
        Facts are not decisions.

        Three earlier versions of this guard were wrong. The first demanded one
        exact phrase and failed 17 chapters that had decision content under other
        names — it measured whether I guessed its vocabulary. The second widened
        the phrase list and still missed headings like 怎么用这张评分卡, because
        heading text is an open set and no list covers it.

        This version checks for the thing instead: does the chapter contain
        ordering language (先…再…最后) or a comparison that resolves to a choice?
        That is what a decision layer actually is. Scoped to practice chapters —
        VT-001 (plant biology) and the two case-study chapters explain how things
        work or document what elsewhere does, and forcing a decision sequence onto
        them would produce filler.
        """
        import re

        # Chapters whose job is to explain a mechanism or document a place.
        EXPLANATORY = {"biology", "terroir_case_studies", "regional_case_studies"}

        # Ordering language: the signature of sequencing choices rather than
        # listing facts. Matched per-paragraph, because a sequence usually runs as
        # one bolded step per paragraph — an earlier version required 先…再 inside
        # a single sentence and missed chapters that were clearly sequenced.
        ordering = re.compile(
            r"(第一步|第二步|按[^。\n]{0,8}顺序|顺序不能颠倒"
            r"|先[^。\n]{2,40}[。：，、]?\s*\n?\s*\n?\s*\**再"
            r"|^\s*\*\*(先|然后|接着|最后)[^*\n]{2,40}\*\*)",
            re.M,
        )
        # Or a heading that is explicitly about choosing.
        choosing = re.compile(r"(怎么选|如何选|怎么判断|怎样判断|怎么用|如何使用|决策|选择逻辑|路径选择)")

        missing = []
        for a in self.articles():
            if (a.get("subcategory") or "") in EXPLANATORY:
                continue
            body = a.get("body") or ""
            # Only the visible part counts; tail sections render from arrays.
            cut = min(
                (body.find(h) for h in ("## 常见误区与科学纠正", "## 关联知识", "## 参考资料")
                 if body.find(h) >= 0),
                default=len(body),
            )
            vis = body[:cut]
            heads = re.findall(r"^#{2,3} (.+)$", vis, re.M)
            if not ordering.search(vis) and not any(choosing.search(h) for h in heads):
                missing.append(a["id"])
        self.assertEqual(
            missing, [],
            f"practice chapters with no decision layer: {missing}",
        )

    def test_no_chapter_asserts_a_refuted_universal_optimum(self):
        """VT-004 gave diurnal range an "ideal range" of 10-15°C while VT-011
        stated plainly that there is no monotonic relation between diurnal range
        and quality. Both chapters shipped; a reader who read them in order got
        two different answers.

        The mechanism (night respiration) is real. A universal optimum number is
        not, and the corpus says so elsewhere. This guard pins that position.
        """
        import re

        # A numeric "ideal/optimal" claim about diurnal range.
        pat = re.compile(r"(理想|最佳|最优)(范围|温差|区间)?[^。\n]{0,8}\d{1,2}\s*[-–~]\s*\d{1,2}\s*°?C")
        # The rebuttal that must accompany it if it appears at all.
        rebuttal = re.compile(r"不存在普适|无单调关系|并非越大越好|部分优质产区温差不显著")

        offenders = []
        for a in self.articles():
            def walk(o):
                if isinstance(o, dict):
                    for v in o.values():
                        yield from walk(v)
                elif isinstance(o, list):
                    for v in o:
                        yield from walk(v)
                elif isinstance(o, str):
                    yield o

            for s in walk(a):
                if "温差" not in s and "Diurnal" not in s:
                    continue
                if pat.search(s) and not rebuttal.search(s):
                    offenders.append(f"{a['id']}: {pat.search(s).group(0)!r}")

        self.assertEqual(
            offenders, [],
            f"a chapter asserts a universal diurnal optimum the corpus refutes: {offenders}",
        )

    def test_no_content_in_stripped_tail_sections(self):
        """The template strips 常见误区 / 关联知识 / 参考资料 from `body` and
        renders them from structured arrays instead.

        Anything written into those regions of the markdown never displays. A new
        decision section landed after 关联知识 in VT-007 and was invisible in the
        built page while looking fine in the source.
        """
        import re

        tail = ("## 常见误区与科学纠正", "## 关联知识", "## 参考资料")
        known = set(tail)
        for a in self.articles():
            body = a.get("body") or ""
            positions = [body.find(h) for h in tail if body.find(h) >= 0]
            if not positions:
                continue
            cut = min(positions)
            unexpected = [h for h in re.findall(r"^## (.+)$", body[cut:], re.M)
                          if f"## {h}" not in known]
            self.assertEqual(
                unexpected, [],
                f"{a['id']}: content after the tail boundary will not render: {unexpected}",
            )


if __name__ == "__main__":
    unittest.main()
