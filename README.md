# uWine

**Wine Intelligence. Knowledge. Community. Business.**

> 让好酒被看见，让懂酒的人获利。

uWine is an open-source wine intelligence platform: a professional knowledge base, a continuously updated evidence-based signal system, and structured entity data that help enthusiasts, merchants and wineries make better decisions.

- 中文文档：[README.zh-CN.md](README.zh-CN.md)
- 产品：[docs/product/PRD.md](docs/product/PRD.md) · 架构：[docs/architecture/overview.md](docs/architecture/overview.md)
- 版本：**v0.0.1** — [CHANGELOG.md](CHANGELOG.md) · [ROADMAP.md](ROADMAP.md)

---

## Scope of v0.0.1

This is the **Product Foundation + Public Launch** slice of the V2.0 strategy.

| Delivered | Explicitly not delivered |
|---|---|
| Repository + governance docs | User accounts / personal cellar sync |
| Astro site: 6 core pages + Docs + About + 404 | Real-time AI chat backend |
| 12 Variables Framework data, sourced from the author's unified specification | Merchant inventory SaaS |
| JSON Schemas: entities, sources, evidence, signals, price observations | Online alcohol transaction / commission |
| Source Registry with authority tiers and license fields | Complex membership billing |
| Stdlib Python pipeline: collect → normalize → resolve → verify → signal → report | Large-scale automated wine crawling |
| Idempotent runtime: bookmark, retry, alert, second integrity check | Social graph / direct messages |
| Schema + pipeline tests | — |

**Every sample is labeled as a sample.** No fabricated award, rating, price, or commercial claim is presented as fact.

---

## Layout

```
uwine/
├── apps/site/          Astro + TypeScript + Tailwind + React islands + MapLibre
├── schemas/            JSON Schema 2020-12 contracts
├── data/               sources registry, seed, curated framework, examples, raw samples
├── pipelines/          stdlib Python intelligence pipeline + CLI
├── integrations/ulife/ private-knowledge export contract (no vault content committed)
├── docs/               product, architecture, governance, methodology, radar, development
├── tests/              schema and pipeline tests
└── .github/workflows/  ci, pages, radar-collect, link-check
```

## Quick start

```bash
cd apps/site
npm install
npm run dev          # http://localhost:4321
npm run build        # static output in dist/
```

For GitHub Pages project sites set `SITE_BASE=/<repo-name>` before build. See [docs/development/setup.md](docs/development/setup.md).

```bash
python3 -m pipelines.cli validate
python3 -m pipelines.cli run --dry-run
python3 -m pipelines.cli report
python3 -m unittest discover -s tests -v
```

No API keys, tokens, or private vault files are required or committed.

---

## Design principles

1. **One fact, three perspectives** — a verified fact yields an enthusiast view, a merchant view, and a winery view, not three different truths.
2. **Evidence before insight** — `Source → Evidence → Event → Signal`; LLM explains, never invents.
3. **Comparability before price claims** — matched wine, vintage, size, currency, tax, channel, market and observation date are required.
4. **Tiered signals** — S1 information / S2 trend / S3 anomaly / S4 opportunity; S3/S4 require explicit quality gates.
5. **Separated commercial layer** — payment never changes an objective evaluation or signal credibility.

---

## Governance

[CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [SECURITY.md](SECURITY.md) · [NOTICE](NOTICE)

> **Naming**: `uWine` is a working project name. Trademark/domain clearance (CN/EU/US; classes 9, 35, 41, 42 and 33 for alcohol) is required before public brand launch. See [ROADMAP.md](ROADMAP.md#naming-and-ip-precheck).
