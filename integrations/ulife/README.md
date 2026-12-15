# uLife → uWine export adapter contract

The private uLife vault and `agent_runtime.py` are **never copied** into this public
repository. Only a sanitised export envelope (see `export-contract.schema.json`) may
cross the boundary, and only after review.

## Flow

```
uLife private knowledge
  → Wine Export Adapter (private side, contract above)
  → copyright / source / sensitive-info checks
  → human review
  → uWine repository (data/curated, data/seed, docs)
  → GitHub Actions (validate + build)
  → GitHub Pages
```

## Rules

1. uLife retains internal knowledge and runtime control.
2. uWine defines its own data formats and public interfaces.
3. No dependency on private note paths or a local runtime environment.
4. Only authorised, publishable content is exported.
5. Every export records version, source and run receipt.
6. Failure is never treated as success; a failed run must not advance the bookmark.
7. Re-runs are idempotent (stable IDs / hashes).
8. Automated output passes a second integrity check before merge.
9. Never commit secrets, internal config, or personal data with the adapter.

The reference pipeline implementation is `pipelines/` (bookmark, retry, alert,
second integrity check, receipt-before-state). `data/curated/variables.json` is the
worked example: each of the 12 variables carries a `source_note` pointing to the
authoritative vault file, and no vault prose is reproduced.
