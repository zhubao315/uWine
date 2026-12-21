/**
 * SEO metadata and structured data (R30).
 *
 * Single source of truth for canonical URLs, Open Graph defaults and the
 * JSON-LD schemas emitted by the site shell and page components. Pure
 * functions only, so every rule is covered by apps/site/tests/seo.test.ts.
 *
 * Honesty rules:
 * - Only declare entities that genuinely exist: no aggregateRating, review,
 *   price, availability or event schema for content we do not have.
 * - URLs in structured data are always absolute (schema.org consumers reject
 *   relative ones), built from the deployed origin + configured base path.
 * - The WebSite SearchAction points at the global search UI, which really
 *   consumes `?q=` (see SiteSearch.astro) instead of a page that ignores it.
 */

export interface SeoContext {
  /** Public origin, e.g. https://zhubao315.github.io */
  siteUrl: string;
  /** Deployed sub-path, e.g. /uWine */
  base: string;
}

export interface BreadcrumbItem {
  label: string;
  href?: string;
}

export interface ArticleSeoInput {
  headline: string;
  description: string;
  /** Absolute canonical URL of the article. */
  url: string;
  /** ISO date the content was last updated; omit when unknown. */
  dateModified?: string;
  section?: string;
  inLanguage?: string;
}

export interface DefinedTermSeoInput {
  name: string;
  alternateName?: string;
  description: string;
  /** Absolute URL of this term's page. */
  url: string;
  setName: string;
  setUrl: string;
}

export const DEFAULT_SITE_URL = 'https://uwine.example';

/** Ensure the base path starts and ends with exactly one slash. */
export function normalizeBase(base: string | undefined | null): string {
  if (!base) return '/';
  const trimmed = base.trim();
  if (!trimmed) return '/';
  const withLead = trimmed.startsWith('/') ? trimmed : `/${trimmed}`;
  return withLead.endsWith('/') ? withLead : `${withLead}/`;
}

/** Strip trailing slashes from the origin; fall back when unset. */
export function normalizeSiteUrl(
  site: string | URL | undefined | null,
  fallback: string = DEFAULT_SITE_URL,
): string {
  const raw = site ? String(site) : fallback;
  return raw.replace(/\/+$/, '');
}

/**
 * Absolute URL for a path that already includes the deployed base
 * (e.g. Astro.url.pathname at build time).
 */
export function canonicalUrl(pathname: string, ctx: SeoContext): string {
  const site = normalizeSiteUrl(ctx.siteUrl);
  let path = pathname.startsWith('/') ? pathname : `/${pathname}`;
  // Directory-style routes must match the sitemap's trailing slash (the home
  // page is the common offender: /uWine vs /uWine/).
  if (!path.endsWith('/') && !/\.[a-z0-9]+$/i.test(path)) path += '/';
  return `${site}${path}`;
}

/**
 * Absolute URL for a repo-relative path (e.g. `knowledge/grapes/`), adding
 * the configured base exactly once.
 */
export function contentUrl(path: string, ctx: SeoContext): string {
  if (/^https?:\/\//i.test(path)) return path;
  const site = normalizeSiteUrl(ctx.siteUrl);
  const base = normalizeBase(ctx.base);
  const rel = path.replace(/^\/+/, '');
  return `${site}${base}${rel}`;
}

/** Append the brand exactly once; titles that already name uWine are kept. */
export function pageTitle(title: string, brand = 'uWine'): string {
  const trimmed = title.trim();
  if (!trimmed) return brand;
  return trimmed.includes(brand) ? trimmed : `${trimmed} · ${brand}`;
}

export function organizationSchema(ctx: SeoContext): Record<string, unknown> {
  return {
    '@context': 'https://schema.org',
    '@type': 'Organization',
    name: 'uWine',
    url: contentUrl('', ctx),
    description:
      '葡萄酒知识与产业情报平台：12 Variables 方法论、世界产区图谱、Wine Radar 行业情报。',
    foundingLocation: { '@type': 'Place', name: 'China' },
  };
}

export function webSiteSchema(ctx: SeoContext): Record<string, unknown> {
  return {
    '@context': 'https://schema.org',
    '@type': 'WebSite',
    name: 'uWine',
    url: contentUrl('', ctx),
    inLanguage: ['zh-CN', 'en'],
    potentialAction: {
      '@type': 'SearchAction',
      target: {
        '@type': 'EntryPoint',
        urlTemplate: `${contentUrl('', ctx)}?q={search_term_string}`,
      },
      'query-input': 'required name=search_term_string',
    },
  };
}

export function breadcrumbListSchema(
  items: BreadcrumbItem[],
  ctx: SeoContext,
): Record<string, unknown> | null {
  if (items.length === 0) return null;
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: items.map((item, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      name: item.label,
      ...(item.href ? { item: canonicalUrl(item.href, ctx) } : {}),
    })),
  };
}

export function articleSchema(input: ArticleSeoInput, ctx: SeoContext): Record<string, unknown> {
  return {
    '@context': 'https://schema.org',
    '@type': 'Article',
    headline: input.headline,
    description: input.description,
    mainEntityOfPage: { '@type': 'WebPage', '@id': input.url },
    url: input.url,
    inLanguage: input.inLanguage ?? 'zh-CN',
    ...(input.section ? { articleSection: input.section } : {}),
    ...(input.dateModified ? { dateModified: input.dateModified } : {}),
    isPartOf: { '@type': 'WebSite', name: 'uWine', url: contentUrl('', ctx) },
    publisher: {
      '@type': 'Organization',
      name: 'uWine',
      url: contentUrl('', ctx),
    },
  };
}

export function definedTermSchema(input: DefinedTermSeoInput): Record<string, unknown> {
  return {
    '@context': 'https://schema.org',
    '@type': 'DefinedTerm',
    name: input.name,
    ...(input.alternateName ? { alternateName: input.alternateName } : {}),
    description: input.description,
    url: input.url,
    inDefinedTermSet: {
      '@type': 'DefinedTermSet',
      name: input.setName,
      url: input.setUrl,
    },
  };
}
