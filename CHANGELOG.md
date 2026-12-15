# Changelog

All notable changes are documented here. Format follows Keep a Changelog and versions
follow Semantic Versioning.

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
