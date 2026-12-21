import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import sitemap from '@astrojs/sitemap';

// GitHub Pages project sites live under /<repo-name>/.
// Set SITE_BASE=/<repo-name> at build time (pages.yml does this).
// SITE_URL should be the public origin, e.g. https://<user>.github.io
const base = process.env.SITE_BASE || '/';
// No placeholder fallback: a wrong canonical is worse than a failed build.
// Local dev sets SITE_URL=http://localhost:4321 in .env / the dev command.
if (!process.env.SITE_URL) {
  console.warn('[astro] SITE_URL not set; using http://localhost:4321 for local build');
}
const site = process.env.SITE_URL || 'http://localhost:4321';

export default defineConfig({
  site,
  base,
  output: 'static',
  integrations: [
    react(),
    sitemap(),
  ],
});
