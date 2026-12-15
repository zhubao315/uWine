import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import tailwind from '@astrojs/tailwind';
import sitemap from '@astrojs/sitemap';

// GitHub Pages project sites live under /<repo-name>/.
// Set SITE_BASE=/<repo-name> at build time (pages.yml does this).
// SITE_URL should be the public origin, e.g. https://<user>.github.io
const base = process.env.SITE_BASE || '/';
const site = process.env.SITE_URL || 'https://uwine.example';

export default defineConfig({
  site,
  base,
  output: 'static',
  integrations: [
    react(),
    tailwind({ applyBaseStyles: false }),
    sitemap(),
  ],
});
