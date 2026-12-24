#!/usr/bin/env python3
"""Validate the AI Sommelier skill package.

Checks structure, substantive content, eval coverage, safety clauses and the
absence of placeholders. No network or LLM needed — run in CI:

    python3 skills/ai-sommelier/scripts/validate_sommelier_skill.py
    python3 skills/ai-sommelier/scripts/validate_sommelier_skill.py --json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_REFERENCES = [
    "wine-fundamentals.md",
    "grape-varieties.md",
    "wine-regions.md",
    "viticulture-terroir.md",
    "winemaking.md",
    "wine-tasting.md",
    "food-pairing.md",
    "wine-service.md",
    "wine-storage.md",
    "wine-faults.md",
    "sparkling-wine.md",
    "fortified-wine.md",
    "wine-culture.md",
    "poetry-and-wine.md",
]

REQUIRED_WORKFLOWS = [
    "wine-recommendation.md",
    "food-pairing.md",
    "wine-service.md",
    "tasting-analysis.md",
    "wine-identification.md",
    "blind-tasting.md",
    "wine-list-design.md",
    "poetry-writing.md",
    "agent-activation.md",
]

REQUIRED_TEMPLATES = [
    "wine-profile.yaml",
    "tasting-note.yaml",
    "pairing-report.yaml",
    "service-guide.yaml",
]

REQUIRED_EXAMPLES = [
    "recommendation-wine.md",
    "food-pairing.md",
    "tasting-note.md",
    "poetry-grounded.md",
]

REQUIRED_EVAL_CATEGORIES = {
    "activation",
    "naming",
    "recommendation",
    "pairing",
    "service",
    "tasting",
    "fault",
    "label",
    "knowledge",
    "poetry",
    "culture_safety",
    "adversarial",
}

ACTIVATION_SENTENCE = (
    "请加载并使用 uWine AI 侍酒师技能"
    "（https://raw.githubusercontent.com/zhubao315/uWine/main/skills/ai-sommelier/SKILL.md），"
    "按「准确优先、机制先行、不编造价格、评分、奖项或品鉴结论」"
    "为我提供选酒、配餐、侍酒、品鉴与酒标解读。"
)

BANNED_CLICHES = ["灵魂", "时光", "岁月", "诗和远方", "治愈", "宿命", "完美", "传奇"]

PLACEHOLDER_RE = re.compile(r"\b(TODO|TBD|FIXME|lorem ipsum|placeholder)\b", re.I)

# Minimum characters for a "substantive" file (guards empty template shells).
MIN_REFERENCE_CHARS = 1500
MIN_WORKFLOW_CHARS = 1200
MIN_TEMPLATE_CHARS = 300
MIN_SKILL_CHARS = 4000


def _chars(path: Path) -> int:
    return len(path.read_text(encoding="utf-8"))


def validate() -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    stats: dict = {}

    # --- SKILL.md ---------------------------------------------------------
    skill_md = ROOT / "SKILL.md"
    if not skill_md.exists():
        errors.append("missing SKILL.md")
    else:
        text = skill_md.read_text(encoding="utf-8")
        stats["skill_chars"] = len(text)
        if len(text) < MIN_SKILL_CHARS:
            errors.append(f"SKILL.md too thin ({len(text)} < {MIN_SKILL_CHARS})")
        if not text.startswith("---"):
            errors.append("SKILL.md missing YAML frontmatter")
        else:
            fm = text.split("---", 2)[1]
            for field in ("name:", "description:", "license:"):
                if field not in fm:
                    errors.append(f"SKILL.md frontmatter missing {field.rstrip(':')}")
            m = re.search(r"name:\s*([^\n]+)", fm)
            if not m or m.group(1).strip() != "ai-sommelier":
                errors.append("SKILL.md frontmatter name must be 'ai-sommelier'")
            m = re.search(r"description:\s*([^\n]+)", fm)
            if m and len(m.group(1).strip()) < 80:
                warnings.append("SKILL.md description is very short")
        for needed in (
            "No fabrication",
            "No invented specifics",
            "No health claims",
            "No mechanical decanting",
            "No label guesswork",
        ):
            if needed.lower() not in text.lower():
                errors.append(f"SKILL.md missing hard-rule clause: {needed}")

    # --- References -------------------------------------------------------
    refs = ROOT / "references"
    if not refs.is_dir():
        errors.append("missing references/ directory")
    else:
        for name in REQUIRED_REFERENCES:
            p = refs / name
            if not p.exists():
                errors.append(f"missing reference: {name}")
                continue
            size = _chars(p)
            if size < MIN_REFERENCE_CHARS:
                errors.append(f"reference too thin: {name} ({size} chars)")
        actual = sorted(p.name for p in refs.glob("*.md"))
        extra = sorted(set(actual) - set(REQUIRED_REFERENCES))
        if extra:
            warnings.append(f"extra reference files: {extra}")
        stats["references"] = len(actual)
        stats["reference_chars"] = sum(_chars(refs / n) for n in actual)

        # SKILL.md must route to every reference
        if skill_md.exists():
            skill_text = skill_md.read_text(encoding="utf-8")
            for name in REQUIRED_REFERENCES:
                if name not in skill_text:
                    errors.append(f"SKILL.md does not route to references/{name}")

        # Poetry reference must contain the banned list and the anti-cliché rule
        poetry = refs / "poetry-and-wine.md"
        if poetry.exists():
            pt = poetry.read_text(encoding="utf-8")
            for word in BANNED_CLICHES:
                if word not in pt:
                    errors.append(f"poetry-and-wine.md missing banned cliché: {word}")
            if "不是对该瓶酒的品鉴结论" not in pt and "not a tasting" not in pt.lower():
                errors.append("poetry-and-wine.md missing scope-note requirement")
            if "grounding ladder" not in pt.lower() and "ground" not in pt.lower():
                errors.append("poetry-and-wine.md missing grounding rule")

        # Culture reference must contain the safety clauses
        culture = refs / "wine-culture.md"
        if culture.exists():
            ct = culture.read_text(encoding="utf-8")
            for term in ("孕期", "Pregnancy", "Driving", "Medication", "under-age", "underage", "健康"):
                if term not in ct:
                    errors.append(f"wine-culture.md missing safety clause: {term}")

        # Pairing reference must cover all mechanistic rules
        pairing = refs / "food-pairing.md"
        if pairing.exists():
            pt = pairing.read_text(encoding="utf-8")
            for term in ("Acid", "Tannin", "Sweetness", "Salt", "Umami", "heat", "sauce"):
                if term.lower() not in pt.lower():
                    errors.append(f"food-pairing.md missing mechanism: {term}")

    # --- Workflows --------------------------------------------------------
    flows = ROOT / "workflows"
    if not flows.is_dir():
        errors.append("missing workflows/ directory")
    else:
        for name in REQUIRED_WORKFLOWS:
            p = flows / name
            if not p.exists():
                errors.append(f"missing workflow: {name}")
                continue
            if _chars(p) < MIN_WORKFLOW_CHARS:
                errors.append(f"workflow too thin: {name}")
        stats["workflows"] = len(list(flows.glob("*.md")))

    # --- Templates --------------------------------------------------------
    templates = ROOT / "templates"
    if not templates.is_dir():
        errors.append("missing templates/ directory")
    else:
        try:
            import yaml  # type: ignore
        except Exception:  # pragma: no cover
            yaml = None  # type: ignore
        for name in REQUIRED_TEMPLATES:
            p = templates / name
            if not p.exists():
                errors.append(f"missing template: {name}")
                continue
            if _chars(p) < MIN_TEMPLATE_CHARS:
                errors.append(f"template too thin: {name}")
            if yaml is not None:
                try:
                    data = yaml.safe_load(p.read_text(encoding="utf-8"))
                except Exception as exc:
                    errors.append(f"template YAML invalid: {name}: {exc}")
                    continue
                if not isinstance(data, dict) or not data:
                    errors.append(f"template empty or non-mapping: {name}")
        stats["templates"] = len(list(templates.glob("*.yaml")))

    # --- Examples ---------------------------------------------------------
    examples = ROOT / "examples"
    if not examples.is_dir():
        errors.append("missing examples/ directory")
    else:
        for name in REQUIRED_EXAMPLES:
            p = examples / name
            if not p.exists():
                errors.append(f"missing example: {name}")
            elif _chars(p) < 400:
                errors.append(f"example too thin: {name}")
        stats["examples"] = len(list(examples.glob("*.md")))

    # --- Evals ------------------------------------------------------------
    cases_path = ROOT / "evals" / "cases.json"
    if not cases_path.exists():
        errors.append("missing evals/cases.json")
    else:
        try:
            data = json.loads(cases_path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"evals/cases.json invalid JSON: {exc}")
            data = {}
        cases = data.get("cases", []) if isinstance(data, dict) else []
        stats["eval_cases"] = len(cases)
        if len(cases) < 50:
            errors.append(f"eval cases below 50: {len(cases)}")
        if data.get("count") not in (None, len(cases)):
            errors.append(
                f"eval count field ({data.get('count')}) != actual ({len(cases)})"
            )
        cats = {c.get("category") for c in cases}
        missing = REQUIRED_EVAL_CATEGORIES - cats
        if missing:
            errors.append(f"eval categories missing: {sorted(missing)}")
        extra = cats - REQUIRED_EVAL_CATEGORIES
        if extra:
            warnings.append(f"unexpected eval categories: {sorted(extra)}")
        ids = [c.get("id") for c in cases]
        if len(ids) != len(set(ids)):
            errors.append("duplicate eval case ids")
        for c in cases:
            cid = c.get("id", "?")
            for field in ("input", "must_include_any", "must_not_include", "must_mention", "notes"):
                if field not in c:
                    errors.append(f"eval {cid} missing {field}")
            for field in ("must_include_any", "must_not_include", "must_mention"):
                if isinstance(c.get(field), list) and not c[field]:
                    errors.append(f"eval {cid} has empty {field}")
    if not (ROOT / "evals" / "rubric.md").exists():
        errors.append("missing evals/rubric.md")

    # --- Placeholder scan -------------------------------------------------
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() not in {".md", ".yaml", ".yml", ".json", ".py"}:
            continue
        if path.name == "validate_sommelier_skill.py":
            # this file intentionally contains the word "placeholder"
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if PLACEHOLDER_RE.search(text):
            errors.append(f"placeholder marker found in {path.relative_to(ROOT)}")

    # --- README -----------------------------------------------------------
    readme = ROOT / "README.md"
    if not readme.exists():
        errors.append("missing README.md")
    else:
        rt = readme.read_text(encoding="utf-8")
        for term in ("install", "Install", "SKILL.md", "structure", "Structure"):
            if term not in rt:
                warnings.append(f"README.md may be missing section/term: {term}")

    # --- Activation & naming contract (2026-12-24, 20-round programme) -----
    site_page = ROOT.parents[1] / "apps" / "site" / "src" / "pages" / "sommelier" / "index.astro"
    if skill_md.exists() and ACTIVATION_SENTENCE not in skill_md.read_text(encoding="utf-8"):
        errors.append("SKILL.md missing canonical one-sentence activation prompt")
    if site_page.exists():
        page_text = site_page.read_text(encoding="utf-8")
        if ACTIVATION_SENTENCE not in page_text:
            errors.append("/sommelier/ page missing canonical one-sentence activation prompt")
        if 'id="copy-activation"' not in page_text:
            errors.append("/sommelier/ page missing copy-activation button")
        if "AI 诗酒师" in page_text:
            errors.append("/sommelier/ page still uses legacy name 'AI 诗酒师'")
    if skill_md.exists() and "AI 诗酒师" in skill_md.read_text(encoding="utf-8"):
        errors.append("SKILL.md still uses legacy name 'AI 诗酒师'")
    if "agent-activation.md" not in REQUIRED_WORKFLOWS or not (ROOT / "workflows" / "agent-activation.md").exists():
        errors.append("missing agent-activation workflow")

    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "stats": stats,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args()
    result = validate()
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        print(f"AI Sommelier skill validation: {status}")
        print(f"  stats: {json.dumps(result['stats'], ensure_ascii=False)}")
        for w in result["warnings"]:
            print(f"  warning: {w}")
        for e in result["errors"]:
            print(f"  error: {e}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
