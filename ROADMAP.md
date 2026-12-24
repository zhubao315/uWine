# Roadmap

Strategic source: `uWine 产品战略升级方案 V2.0`. This roadmap tracks the plan; it does
not claim unimplemented work is complete.

## Naming and IP precheck

Blocking item before public brand launch:

- Trademark search in CN / EU / US, classes **9, 35, 41, 42**, plus **33** if alcohol
  trading is involved.
- Check an existing close brand: French **U’WINE SAS** (`u.wine`). The existence of a
  similar mark is a risk signal, not a legal conclusion.
- Check company names, domains, app stores and prior use.

> Do not invest in logo/brand design until clearance is done. Until then `uWine` is a
> working project name only.

## 90-day launch plan

### P0 · Product Foundation (day 1–14) — done in v0.0.1

- [x] Freeze V2 product definition
- [x] 12-variable Schema from the authoritative specification
- [x] Radar data model and signal tiers
- [x] Public source rules and registry
- [x] Repository and site information architecture

### P1 · GitHub Public Launch (day 15–30) — delivered in v0.0.1, pending push

- [x] Public repository with bilingual README
- [x] GitHub Pages site with the task-oriented six-entry IA (+ Docs/About/404; 569 static pages as of 2026-12-21)
- [x] CI, Pages, link-check workflows
- [x] First research report (template with verification caveats)

### P2 · Intelligence MVP (day 31–60)

- [ ] First batch of official/professional sources connected
- [ ] One end-to-end pipeline run producing candidate signals (sample pipeline shipped)
- [ ] Source / Evidence / Event / Signal structures in production data
- [ ] Audience views for eligible signals
- [ ] Weekly Wine Radar published from verified data

### P3 · Business Validation (day 61–90)

- [ ] 30–50 seed enthusiasts, 5–10 professional contributors
- [ ] Interviews with 5+ wineries / merchants
- [ ] Small pilot with paid research reports / Pass tier
- [ ] Second-phase backend plan from validated demand

### AI Sommelier v1 · delivered 2026-12-17

Rule-based wine recommendation tool, shipped as a static Astro page (no backend):
scoring body / tannin / acidity / sweetness / food pairing, 36 grapes + 136
appellations, client-side React island mirroring the Python rules, presets and
transparent score breakdown.

### AI 侍酒师 (AI Sommelier) v2 · delivered 2026-12-17

Upgraded v1 into uWine's core product — **professional foundation, recommendation
at the core, poetry as the difference** — plus a standalone reusable skill package:

- [x] Skill-first package `skills/ai-sommelier/`: SKILL.md, 14 references, 9 workflows,
      4 YAML templates, 4 worked examples, 82 eval cases, validator (PASS)
- [x] Advisory layer `pipelines/sommelier/advisor.py` (single source of truth) and
      static export `data/seed/sommelier-advice.json` (172 serving codes + 172 poems,
      12 pairing principles, 4-part tasting framework, 7-field label checklist)
- [x] `/sommelier/` rebuilt with 8 modes: recommend, pairing lab, service guide,
      tasting note, poetry, local cellar, label worksheet, academy
- [x] "Ask the Sommelier" box — local keyword routing, explicitly disclosed as not an LLM
- [x] Honest boundaries: label OCR shows "model service not configured" (manual
      checklist + confirmed/likely/pending tiers); tasting notes & cellar are
      localStorage only; no cloud sync
- [x] Product name unified to AI 侍酒师 (AI Sommelier); the legacy 诗酒师 spelling survives only as a search alias (URL kept)
- [x] Tests: sommelier advisor/skill/export/web contract suites; 23,340 internal links intact
- [ ] P1 model service layer (provider-agnostic, keys server-side only, label OCR, chat)
- [ ] P2 cellar & taste-profile features (cloud sync requires backend)

Principles held: explainable over magic, no invented prices/scores/winery histories,
no health claims, no purchase links, poetry only from real attributes with scope note.
See `docs/sommelier/AI_SOMMELIER_PLAN.md`, `AI_SOMMELIER_V2_DELIVERY.md` and
`AI_SOMMELIER_SKILL_EVAL_REPORT.md`.

## Acceptance targets (targets, not achievements)

| Item | Target |
|---|---|
| Knowledge graph | 30–50 high-quality sample entities |
| Winery profiles | 20 sample profiles |
| Radar | 10–20 sourced, verified sample signals |
| Automation | one repeatable pipeline |
| Seed users / contributors | 30–50 / 5–10 |
| Business interviews | ≥5 |

**The real acceptance criterion is traceability, verifiability and revisability — not counts.**

## Explicitly out of scope for v0.0.1

Accounts, cloud cellar sync, real-time LLM chat, inventory SaaS, alcohol transactions,
membership billing, social graph/DMs, large-scale crawling.

## Beyond 90 days

Professional and enthusiast community → merchant intelligence subscription → winery
digital brand services → compliant matchmaking → (only after separate legal review)
compliant transactions.
