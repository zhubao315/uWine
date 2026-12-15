# Contributing to uWine

## Ground rules

1. **No fabricated facts.** Every factual claim needs a `source_id` and a verification status.
2. **No invented variables.** The 12 variables come only from `12变量统一规范.md`.
3. **No commercial influence on truth.** Sponsored content must set `commercial_disclosure`; it never changes `status` or `confidence`.
4. **No private data in the repo.** No API keys, tokens, personal notes, vault paths, customer data.
5. **Samples must be labeled.** Synthetic records use `*_example` IDs.

## Development flow

```bash
cd apps/site && npm install && npm run dev
python3 -m pipelines.cli validate
python3 -m unittest discover -s tests -v
```

Before opening a PR:

- `npm run build` succeeds (with correct `SITE_BASE` if applicable)
- `python3 -m pipelines.cli validate` passes
- `python3 -m unittest discover -s tests -v` passes
- new data records include `source_id`, `verification_status`, `published_at` / `event_time`
- new pages read from `src/data/` rather than hard-coded content

## Commit convention

Conventional Commits: `feat:`, `fix:`, `docs:`, `data:`, `test:`, `chore:`, `ci:`.

## Adding a data source

Edit `data/sources/registry.yaml`. You must fill `authority_level`, `license_status`,
`allowed_use`, `collection_method`, `update_frequency`, `last_verified_at`. If any
field is unknown, set `pending` — never guess.

## Reporting a factual error

Open an issue with the signal/entity ID, the incorrect field, the correct value and a
linkable source. Errors are fixed by appending a correction event, never by silently
rewriting history.
