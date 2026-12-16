import type { APIRoute } from 'astro';

// Dynamic robots.txt: Sitemap directive must follow the deployed origin+base
// (GitHub Pages project site = /uWine, local/Docker = /). Static public/ copy
// cannot express this; removed in favor of this route.
export const GET: APIRoute = ({ site }) => {
  const origin = site ? site.toString().replace(/\/$/, '') : '';
  const base = import.meta.env.BASE_URL.replace(/\/$/, '');
  const lines = [
    'User-agent: *',
    'Allow: /',
    '',
    ...(origin ? [`Sitemap: ${origin}${base}/sitemap-index.xml`] : []),
    '',
  ];
  return new Response(lines.join('\n'), {
    headers: { 'Content-Type': 'text/plain; charset=utf-8' },
  });
};
