# AI Sommelier Skill

Professional wine intelligence and sommelier assistant, packaged as a portable
agent skill. It is the skill-side counterpart of the uWine web product at
`/sommelier/`: **professional foundation, recommendation at the core, poetry as
the difference**.

> 专业是底座，推荐是核心，诗意是差异化体验。

## What it does

- Recommends wine by structure (body, tannin, acidity, sweetness) from meal,
  budget, occasion, or taste preference.
- Pairs wine with dishes by mechanism — acid ↔ fat, tannin ↔ protein, sweetness
  ↔ heat, salt, umami — and names conflicts instead of hiding them.
- Gives style-level service advice: temperature ranges, glassware, decanting
  rationale, after-opening storage. Never derives decanting minutes from vintage.
- Analyses tasting notes with an observation-vs-inference discipline and a
  WSET-style four-phase framework; diagnoses faults probabilistically.
- Reads labels honestly (confirmed / high-probability / unreadable), never
  invents fields.
- Covers 14 knowledge references: fundamentals, varieties, regions, viticulture
  & terroir, winemaking, tasting, pairing, service, storage, faults, sparkling,
  fortified, culture & responsibility, poetry.
- Writes grounded poetic wine copy: every image traces to a real attribute, no
  banned clichés, scope note always attached.
- Hard safety lines: no health claims, no under-age drinking, cautious guidance
  for pregnancy, driving and medication, non-alcoholic alternatives offered.

## Installation

To install the skill:

This skill is a plain directory with a `SKILL.md` entry point. Copy it wherever
your agent harness loads skills from, or add the repository as a skill source.

```bash
# Example: Claude Code / Codex-style skill directory
cp -r skills/ai-sommelier ~/.claude/skills/ai-sommelier

# Or keep a symlink to the repo
ln -s "$(pwd)/skills/ai-sommelier" ~/.claude/skills/ai-sommelier
```

Your harness should read `SKILL.md` as the entry point; it routes to the
appropriate reference and workflow via progressive disclosure. Do not load all
14 references at once.

## Structure

```
skills/ai-sommelier/
├── SKILL.md                  # entry point: modes, principles, evidence tiers, hard rules
├── README.md                 # this file
├── references/               # 14 knowledge modules (~106 KB)
│   ├── wine-fundamentals.md
│   ├── grape-varieties.md
│   ├── wine-regions.md
│   ├── viticulture-terroir.md
│   ├── winemaking.md
│   ├── wine-tasting.md
│   ├── food-pairing.md
│   ├── wine-service.md
│   ├── wine-storage.md
│   ├── wine-faults.md
│   ├── sparkling-wine.md
│   ├── fortified-wine.md
│   ├── wine-culture.md
│   └── poetry-and-wine.md
├── workflows/                # 9 step-by-step processes (incl. agent-activation)
│   ├── wine-recommendation.md
│   ├── food-pairing.md
│   ├── wine-service.md
│   ├── tasting-analysis.md
│   ├── wine-identification.md
│   ├── blind-tasting.md
│   ├── wine-list-design.md
│   ├── poetry-writing.md
│   └── agent-activation.md
├── templates/                # 4 YAML output contracts
│   ├── wine-profile.yaml
│   ├── tasting-note.yaml
│   ├── pairing-report.yaml
│   └── service-guide.yaml
├── examples/                 # 4 worked examples
│   ├── recommendation-wine.md
│   ├── food-pairing.md
│   ├── tasting-note.md
│   └── poetry-grounded.md
├── evals/                    # 82-case regression suite + rubric
│   ├── cases.json
│   └── rubric.md
└── scripts/
    └── validate_sommelier_skill.py
```

## Fact / evidence governance

Every consequential claim sits on a tier:

| Tier | Meaning | Phrasing |
|---|---|---|
| A | Official source / law / producer spec | State plainly, cite |
| B | Authoritative professional framework (WSET/ASI/OIV) | State plainly, name framework |
| C | Multiple credible sources agree | "Generally documented…" |
| D | Industry common view | "A common view is…" |
| E | Inference from known data | "This suggests / likely…" |
| F | No reliable information | "I don't have reliable information." |

E/F must never be presented as fact. No invented prices, scores, awards, stock,
winery histories, or first-hand tasting claims.

## Companion: uWine web product

The `/sommelier/` page in this repository is one client of the same rules:

- `pipelines/sommelier/recommendation.py` — explainable recommendation scoring
  (body 30, tannin 20, acidity 15, sweetness 10, food pairing 25; unknown = 0.5).
- `pipelines/sommelier/advisor.py` — style-level serving, pairing principles,
  tasting framework, label checklist, poetry, intent routing.
- `data/seed/sommelier-advice.json` — exported advisory payload.
- Static-first: no backend required; AI chat / OCR show an explicit unconfigured
  state rather than faking a model.

## Validate

```bash
python3 skills/ai-sommelier/scripts/validate_sommelier_skill.py
python3 -m unittest discover -s tests -p "test_sommelier*.py"
```

## Maintenance

- Corrections to facts → edit the specific `references/` file; keep the source
  discipline and add the source.
- New behaviour examples → add a case to `evals/cases.json` (keep `count` in
  sync) and re-run the rubric.
- Regulation/label changes → update `references/wine-regions.md` and
  `references/wine-fundamentals.md` with a date note; never rely on memory.
- Version bumps in `SKILL.md` metadata; changelog in this README.

## Licence

MIT — see the repository licence. Frameworks summarised in original wording;
no course text or copyrighted material reproduced.
