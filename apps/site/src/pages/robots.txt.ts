import type { APIRoute } from 'astro';
import { contentUrl, normalizeBase, normalizeSiteUrl } from '../lib/seo';

// robots.txt is generated (not a static public/ file) so the Sitemap line
// always carries the real deployed origin + base path instead of a placeholder.
export const GET: APIRoute = ({ site }) => {
  const ctx = { siteUrl: normalizeSiteUrl(site), base: normalizeBase(import.meta.env.BASE_URL) };
  const body = [
    'User-agent: *',
    'Allow: /',
    '',
    `Sitemap: ${contentUrl('sitemap-index.xml', ctx)}`,
    '',
  ].join('\n');
  return new Response(body, {
    headers: { 'Content-Type': 'text/plain; charset=utf-8' },
  });
};
