# Changelog

All notable changes are documented here. Format follows Keep a Changelog and versions
follow Semantic Versioning.

## [Unreleased]

### Added

#### 2026-12: 20-round product optimization (R22–R41, in progress)

- Task-oriented primary navigation (首页 / 学葡萄酒 / 探索产区 / 行业情报 / AI 侍酒师 / 我的酒窖) with Docs/About/Search moved to the footer; 12 Variables stays as the methodology entry.
- Forest/cream/terracotta/champagne/slate design tokens with light+dark CSS-variable themes and WCAG AA contrast floor (R23).
- Canonical content standard `docs/knowledge/CONTENT_STANDARDS.md`, honest domain status labels and dynamic library categories (R24).
- Radar quality engine: URL/title dedupe, date window, summary completeness, status/tier separation (R25).
- Grape coverage audit + honest gap labels (`来源未载（缺口）`) instead of inferred structure levels (R26).
- Atlas seven-field profiles for 339 entities with explicit gap/pending states and a resilient map fallback (R27).
- AI Sommelier: six capability entries separating delivered local rules from the planned model-dialogue lane, plus recommendation explanations (data source / rules / confidence / gaps) (R28).
- Tasting Lab: structured visual/aroma/palate/finish records, versioned JSON import/export (v3 envelope, v1/v2 compatible), Markdown tasting report and a small-sample guard on the preference profile (R29).
- Unified SEO metadata: one canonical per page matching the sitemap, complete Open Graph/Twitter tags, Article/BreadcrumbList/DefinedTerm JSON-LD, a real `?q=` search deep link and a generated robots.txt (R30).
- Global search: diacritic-insensitive matching, multi-token AND ranking, real empty-state suggestions and cross-module related-entity panels (R31).
- Cross-module relation graph report (`docs/knowledge/RELATION_REPORT.md`) with orphan/dangling accounting (R32).
- Bilingual glossary lock (51 terms) wired into search and knowledge article annotations (R33).
- Radar explorer island: search, entity/source filters, timeline/entity/source grouping, keyboard accessible (R34).
- Measured JS/CSS budgets and lazy-load rules enforced in CI (`docs/performance/JS_BUDGET.md`), reduced-motion hardening (R35).
- Data governance: schema version registry, generated data dictionary, source/license audit and fact/inference layering checks in CI (`docs/governance/GOVERNANCE_REPORT.md`) (R36).

- Hierarchical map expansion (分级展开): country → macro-region → appellation →
  winery labels/polygons appear by zoom level (auto mode) with manual override
  buttons (自动分级/国家/大区/全部标签). Country markers fly to that country on click.
- Per-region drill-down pages (`/atlas/<id>/`, 68 pages) with focused maps,
  terroir, grapes, classification, neighbours and related wineries.
- Field-level verification: 55/62 region coordinates matched to collected
  Wikidata evidence (`scripts/verify_regions.py`); 50/62 profiles cross-checked
  against Wikipedia articles (`scripts/verify_profiles.py`, evidence in
  `data/raw/profile-verification.json`). Remaining profiles stay pending with reasons.
- Atlas regions expansion: 58 wine regions + 4 appellations across 15 countries
  (`data/seed/regions.json`), each with terroir (climate/soil/terrain/human),
  grape varieties in locked Chinese names, style notes and classification qualifiers.
- Coordinate collection from Wikipedia/Wikidata in bulk
  (`scripts/collect_wikidata.py`, `scripts/collect_fallback.py`; evidence in
  `data/raw/wikidata-*.json`). Remaining centroids are labelled manual-approx.
- Schematic extent polygons (`scripts/add_schematic_polygons.py`), explicitly
  labelled `schematic_not_official_boundary` — not legal boundaries.
- Atlas map upgrade: CARTO Positron basemap, polygon fills + dashed outlines,
  Chinese name labels, centroid points, click popups with grapes/climate.
- Region archive cards grouped by country, plus nested sub-region/appellation section.
- Sources `src-wikidata` and `src-wikipedia` registered with license terms.
- Production deployment: zero-dependency static server (`scripts/serve.mjs`),
  multi-stage `Dockerfile`, `.env.example`, production guide
  (`docs/deployment/PRODUCTION.md`), preliminary trademark precheck
  (`docs/legal/trademark-precheck.md`), and the 12-file read-only audit
  (`docs/audit/`).

## [0.0.1] — 2026-12-15

### Added

- Repository governance: `README.md`, `README.zh-CN.md`, `LICENSE`, `NOTICE`,
  `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `ROADMAP.md`.
- Static site (`apps/site/`): Astro + TypeScript + Tailwind + React Islands + MapLibre.
  Pages: `/`, `/radar/`, `/atlas/`, `/knowledge/`, `/framework/`, `/business/`,
  `/docs/`, `/about/`, `404`. All pages read from `src/data/`.
- `12 Variables Framework` data and page, sourced strictly from
  `12变量统一规范.md` (12 chapter variables, four-concept classification,
  three control layers, 13-field specification).
- JSON Schema 2020-12 contracts (`schemas/`): `entity-base`, `wine-graph`,
  `knowledge`, `market`, `intel`, plus `source`, `evidence`, `signal`,
  `price-observation`.
- `data/sources/registry.yaml` with authority tiers A/B/C, license fields,
  collection method and verification timestamps.
- Synthetic sample data: signals, price observations, regions, raw source records.
- Python intelligence pipeline (`pipelines/`): collectors, normalizers, entity
  resolution, verification, rule-based signal generation, weekly report, and an
  idempotent runtime with bookmark/retry/alert/second integrity check.
- CLI: `validate`, `run`, `report`.
- Test suite (`tests/`) for schemas, governance boundaries and the pipeline.
- GitHub Actions: `ci.yml`, `pages.yml`, `radar-collect.yml`, `link-check.yml`.
- `integrations/ulife/export-contract.schema.json` — private knowledge export contract.

### Known limitations

- Signal generation is rule-based; no LLM inference is wired in v0.0.1 by design.
- No backend, accounts, payments, or transactions.
- The Atlas map uses free demo tiles and a limited sample region set.
- All figures reproduced from review material are explicitly marked as pending
  independent verification.
- Name clearance is outstanding.

[0.0.1]: https://github.com/example/uwine/releases/tag/v0.0.1
