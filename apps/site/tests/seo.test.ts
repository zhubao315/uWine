import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import {
  DEFAULT_SITE_URL,
  articleSchema,
  breadcrumbListSchema,
  canonicalUrl,
  contentUrl,
  definedTermSchema,
  normalizeBase,
  normalizeSiteUrl,
  organizationSchema,
  pageTitle,
  webSiteSchema,
} from '../src/lib/seo.ts';

const CTX = { siteUrl: 'https://zhubao315.github.io', base: '/uWine' };

describe('URL normalization', () => {
  it('normalizes base variants to a single leading/trailing slash', () => {
    assert.equal(normalizeBase(undefined), '/');
    assert.equal(normalizeBase(''), '/');
    assert.equal(normalizeBase('uWine'), '/uWine/');
    assert.equal(normalizeBase('/uWine'), '/uWine/');
    assert.equal(normalizeBase('/uWine/'), '/uWine/');
    assert.equal(normalizeBase('  /uWine  '), '/uWine/');
  });

  it('strips trailing slashes from the origin and falls back when unset', () => {
    assert.equal(normalizeSiteUrl('https://example.com/'), 'https://example.com');
    assert.equal(normalizeSiteUrl(new URL('https://example.com//')), 'https://example.com');
    assert.equal(normalizeSiteUrl(undefined), DEFAULT_SITE_URL);
  });

  it('builds content URLs with the base exactly once', () => {
    assert.equal(contentUrl('', CTX), 'https://zhubao315.github.io/uWine/');
    assert.equal(contentUrl('knowledge/grapes/', CTX), 'https://zhubao315.github.io/uWine/knowledge/grapes/');
    assert.equal(contentUrl('/knowledge/', CTX), 'https://zhubao315.github.io/uWine/knowledge/');
    assert.equal(contentUrl('https://other.example/x', CTX), 'https://other.example/x');
  });

  it('never doubles the base for pathnames that already include it', () => {
    assert.equal(
      canonicalUrl('/uWine/knowledge/', CTX),
      'https://zhubao315.github.io/uWine/knowledge/',
    );
    assert.equal(canonicalUrl('uWine/', CTX), 'https://zhubao315.github.io/uWine/');
    assert.equal(canonicalUrl('/uWine', CTX), 'https://zhubao315.github.io/uWine/');
    assert.equal(
      canonicalUrl('/uWine/sitemap-index.xml', CTX),
      'https://zhubao315.github.io/uWine/sitemap-index.xml',
    );
  });
});

describe('page titles', () => {
  it('appends the brand exactly once', () => {
    assert.equal(pageTitle('葡萄品种'), '葡萄品种 · uWine');
    assert.equal(pageTitle('关于 uWine'), '关于 uWine');
    assert.equal(pageTitle('  '), 'uWine');
  });
});

describe('site-wide schemas', () => {
  it('declares Organization with an absolute url', () => {
    const schema = organizationSchema(CTX) as Record<string, any>;
    assert.equal(schema['@context'], 'https://schema.org');
    assert.equal(schema['@type'], 'Organization');
    assert.equal(schema.url, 'https://zhubao315.github.io/uWine/');
  });

  it('points the SearchAction at the real global search query parameter', () => {
    const schema = webSiteSchema(CTX) as Record<string, any>;
    assert.equal(schema['@type'], 'WebSite');
    assert.equal(schema.potentialAction.target.urlTemplate, 'https://zhubao315.github.io/uWine/?q={search_term_string}');
    assert.equal(schema.potentialAction['query-input'], 'required name=search_term_string');
  });

  it('declares no ratings, reviews, prices or offers', () => {
    for (const schema of [organizationSchema(CTX), webSiteSchema(CTX)]) {
      const serialized = JSON.stringify(schema);
      for (const forbidden of ['aggregateRating', 'review', 'price', 'offers', 'availability']) {
        assert.equal(serialized.includes(`"${forbidden}"`), false, forbidden);
      }
    }
  });
});

describe('breadcrumb schema', () => {
  it('returns null without items', () => {
    assert.equal(breadcrumbListSchema([], CTX), null);
  });

  it('numbers positions from 1 and only links when an href exists', () => {
    const schema = breadcrumbListSchema(
      [
        { label: '首页', href: '/uWine/' },
        { label: '知识', href: '/uWine/knowledge/' },
        { label: '当前页' },
      ],
      CTX,
    ) as Record<string, any>;
    const list = schema.itemListElement as Array<Record<string, any>>;
    assert.deepEqual(list.map((i) => i.position), [1, 2, 3]);
    assert.equal(list[0].item, 'https://zhubao315.github.io/uWine/');
    assert.equal('item' in list[2], false);
  });
});

describe('article schema', () => {
  it('includes only provided fields and the known publisher', () => {
    const schema = articleSchema(
      {
        headline: '标题',
        description: '摘要',
        url: 'https://zhubao315.github.io/uWine/knowledge/vt-001/',
        dateModified: '2026-12-01',
        section: '第一章',
      },
      CTX,
    ) as Record<string, any>;
    assert.equal(schema['@type'], 'Article');
    assert.equal(schema.headline, '标题');
    assert.equal(schema.dateModified, '2026-12-01');
    assert.equal(schema.articleSection, '第一章');
    assert.equal(schema.publisher.name, 'uWine');
    assert.equal(schema.isPartOf.url, 'https://zhubao315.github.io/uWine/');
    assert.equal(schema.inLanguage, 'zh-CN');
  });

  it('omits dateModified when unknown instead of inventing one', () => {
    const schema = articleSchema(
      { headline: 'h', description: 'd', url: 'https://x.example/p' },
      CTX,
    ) as Record<string, any>;
    assert.equal('dateModified' in schema, false);
    assert.equal(JSON.stringify(schema).includes('undefined'), false);
  });
});

describe('defined term schema', () => {
  it('uses the absolute term-set URL', () => {
    const schema = definedTermSchema({
      name: '赤霞珠',
      alternateName: 'Cabernet Sauvignon',
      description: '品种档案',
      url: 'https://zhubao315.github.io/uWine/knowledge/grapes/cabernet-sauvignon/',
      setName: 'uWine Grape Varieties',
      setUrl: 'https://zhubao315.github.io/uWine/knowledge/grapes/',
    }) as Record<string, any>;
    assert.equal(schema['@type'], 'DefinedTerm');
    assert.equal(schema.inDefinedTermSet.url, 'https://zhubao315.github.io/uWine/knowledge/grapes/');
    assert.equal(JSON.stringify(schema).includes('undefined'), false);
  });
});
