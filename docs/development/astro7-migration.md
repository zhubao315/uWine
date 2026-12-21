# Astro 7 migration note · 2026-12-21

Branch: `astro7-2026-12-21` (local work copy; rollback = return to `main`).

## Versions

| Package | Before | After |
|---|---|---|
| astro | 5.18.2 | **7.5.2** |
| @astrojs/react | 4.4.2 | **7.1.10** |
| @astrojs/sitemap | 3.7.8 | 3.7.8 |
| @astrojs/tailwind | 6.0.2 | **removed** |
| oxc-transform-react | — | 0.156.0 (peer of @astrojs/react 7) |
| react / react-dom | 19.3.1 | 19.3.1 (unchanged) |
| tailwindcss | 3.4.17 | 3.4.17 (unchanged) |

## Why

- Astro 5 is two majors behind; the main ZHUBAO site already runs Astro 7.4.13.
- `@astrojs/tailwind` 6 declares `astro: ^3 || ^4 || ^5` and has no Astro 7 support.
  Tailwind 3 keeps working through the existing `postcss.config.mjs`
  (`tailwindcss` + `autoprefixer`); the integration was only injecting config and
  base styles, and `applyBaseStyles` was already `false`.
- `@astrojs/react` 7 has a peer on `oxc-transform-react >=0.145 <0.157`.

## Changes

1. `apps/site/package.json`: remove `@astrojs/tailwind`, add `astro@7.5.2`,
   `@astrojs/react@7.1.10`, `oxc-transform-react@0.156.0`.
2. `apps/site/astro.config.mjs`: drop the tailwind integration; remove the
   `https://uwine.example` placeholder fallback (local default is now
   `http://localhost:4321`, with a warning). Production still sets `SITE_URL`
   and `SITE_BASE` in `.github/workflows/pages.yml`.
3. `apps/site/package-lock.json`: regenerated.

No application source files were changed.

## Verification (local, 2026-12-21)

```
SITE_BASE=/uWine SITE_URL=https://zhubao315.github.io npm run build
# 569 pages built in 13.03s (baseline Astro 5: 569 pages, 17.26s)

npm run check
# Result (88 files): 0 errors, 0 warnings, 10 hints (same as baseline)

npm test
# 169 tests, 169 pass, 0 fail

grep -o 'rel="canonical" href="[^"]*"' dist/index.html
# https://zhubao315.github.io/uWine/   (identical to the Astro 5 build)

grep -rl "uwine.example" dist | wc -l
# 0

# CSS still compiled by Tailwind: --c-ivory present in dist/_astro/*.css
```

## Follow-ups

- Tailwind 3 → 4 is a separate migration (CSS-first config, `@tailwindcss/vite`);
  do not mix it with the Astro upgrade.
- `@astrojs/check` should be reviewed on the next dependency bump.
- Push and let CI / Pages run before closing the upgrade.
