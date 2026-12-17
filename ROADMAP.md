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
- [x] GitHub Pages site, six core pages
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

- [x] Recommendation engine scoring body / tannin / acidity / sweetness / food pairing
- [x] Candidate database exported from seed data (36 grapes + 136 appellations)
- [x] Appellations inherit structure from signature grapes (no fabricated tiers)
- [x] Client-side React island mirroring the Python scoring rules
- [x] Preset scenarios, transparent score breakdown, reset, search discoverability
- [ ] Phase 2: tasting-feedback learning (requires account system — not started)
- [ ] Phase 3: finer appellation style data

Principles held: explainable over magic, no invented prices/scores, no health claims,
no purchase links. See `docs/sommelier/AI_SOMMELIER_PLAN.md`.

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

Accounts, cellar sync, real-time AI chat, inventory SaaS, alcohol transactions,
membership billing, social graph/DMs, large-scale crawling.

## Beyond 90 days

Professional and enthusiast community → merchant intelligence subscription → winery
digital brand services → compliant matchmaking → (only after separate legal review)
compliant transactions.
