# Changelog

All notable changes are documented here. Format follows Keep a Changelog and versions
follow Semantic Versioning.

## [Unreleased]

### Added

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
