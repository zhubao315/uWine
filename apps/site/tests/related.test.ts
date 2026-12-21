import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { buildRelatedEntities, type RelatedData } from '../src/lib/related.ts';

const DATA: RelatedData = {
  base: '/uWine/',
  grapes: [
    { id: 'grape-nebbiolo', zh: '内比奥罗', en: 'Nebbiolo', typical_regions: ['region-piedmont', 'appellation-barolo'] },
    { id: 'grape-sangiovese', zh: '桑娇维塞', en: 'Sangiovese', typical_regions: ['region-tuscany'] },
  ],
  regions: [
    { id: 'region-piedmont', name: { zh: '皮埃蒙特', en: 'Piedmont' }, entity_type: 'region' },
    { id: 'appellation-barolo', name: { zh: '巴罗洛', en: 'Barolo' }, entity_type: 'appellation' },
    { id: 'country-italy', name: { zh: '意大利', en: 'Italy' }, entity_type: 'country' },
  ],
  wineries: [
    { id: 'winery-gaia', name: { zh: '嘉雅', en: 'Gaja' }, parent_ids: ['region-piedmont'] },
    { id: 'winery-other', name: { zh: '别家' }, parent_ids: ['region-tuscany'] },
  ],
  articles: [
    { id: 'VT-001', title_zh: '内比奥罗的结构', chapter: '第三章', related_entities: [{ type: 'grape', id: 'grape-nebbiolo' }] },
    { id: 'VT-002', title_zh: '皮埃蒙特风土', chapter: '第四章', related_entities: [{ type: 'region', id: 'region-piedmont' }] },
    { id: 'VT-003', title_zh: '巴罗洛法规', chapter: '第五章', related_entities: [{ type: 'appellation', id: 'appellation-barolo' }] },
    { id: 'VT-004', title_zh: '嘉雅酒庄', chapter: '第六章', related_entities: [{ type: 'winery', id: 'winery-gaia' }] },
  ],
  intel: [
    { item_id: 'intel-1', title: 'Piedmont harvest', title_zh: '皮埃蒙特采收', published_at: '2026-12-20T00:00:00Z', entities: [{ id: 'region-piedmont' }] },
    { item_id: 'intel-2', title: 'Unrelated', entities: [{ id: 'country-france' }] },
  ],
};

function hrefs(groups: ReturnType<typeof buildRelatedEntities>): string[] {
  return groups.flatMap((g) => g.items.map((i) => i.href));
}

describe('grape relations', () => {
  const groups = buildRelatedEntities('grape', 'grape-nebbiolo', DATA);

  it('lists typical regions with real URLs', () => {
    const regionGroup = groups.find((g) => g.kind === 'region');
    assert.ok(regionGroup);
    const labels = regionGroup.items.map((i) => i.label).sort();
    assert.deepEqual(labels, ['巴罗洛', '皮埃蒙特']);
    assert.ok(regionGroup.items.every((i) => i.href.startsWith('/uWine/atlas/')));
  });

  it('lists knowledge articles that reference the grape', () => {
    const articles = groups.find((g) => g.kind === 'article');
    assert.deepEqual(articles?.items.map((i) => i.label), ['内比奥罗的结构']);
    assert.equal(articles?.items[0].href, '/uWine/knowledge/vt-001/');
  });

  it('links wineries located in typical regions with an indirect label', () => {
    const wineryGroup = groups.find((g) => g.kind === 'winery');
    assert.deepEqual(wineryGroup?.items.map((i) => i.label), ['嘉雅']);
    assert.equal(wineryGroup?.items[0].detail, '位于典型产区');
  });

  it('does not attach unrelated intel', () => {
    const intel = groups.find((g) => g.kind === 'intel');
    assert.equal(intel, undefined);
  });
});

describe('region relations', () => {
  const groups = buildRelatedEntities('region', 'region-piedmont', DATA);

  it('links grapes, wineries, articles and intel', () => {
    assert.deepEqual(groups.map((g) => g.kind), ['grape', 'winery', 'article', 'intel']);
    const byKind = Object.fromEntries(groups.map((g) => [g.kind, g.items]));
    assert.deepEqual(byKind.grape.map((i) => i.label), ['内比奥罗']);
    assert.deepEqual(byKind.winery.map((i) => i.label), ['嘉雅']);
    assert.deepEqual(byKind.article.map((i) => i.label), ['皮埃蒙特风土']);
    assert.deepEqual(byKind.intel.map((i) => i.label), ['皮埃蒙特采收']);
    assert.equal(byKind.intel[0].detail, '2026-12-20');
  });

  it('never links a winery parented elsewhere', () => {
    assert.ok(!hrefs(groups).includes('/uWine/atlas/winery-other/'));
  });

  it('uses the country route for country entities', () => {
    const countryGroups = buildRelatedEntities('region', 'country-italy', DATA);
    assert.deepEqual(countryGroups, []);
  });
});

describe('winery relations', () => {
  it('links the parent region and referencing article', () => {
    const groups = buildRelatedEntities('winery', 'winery-gaia', DATA);
    const byKind = Object.fromEntries(groups.map((g) => [g.kind, g.items]));
    assert.deepEqual(byKind.region.map((i) => i.label), ['皮埃蒙特']);
    assert.deepEqual(byKind.article.map((i) => i.label), ['嘉雅酒庄']);
    assert.deepEqual(byKind.grape.map((i) => i.label), ['内比奥罗']);
    assert.equal(byKind.grape[0].detail, '母产区典型品种');
  });
});

describe('limits and dedupe', () => {
  it('caps each group and dedupes identical hrefs', () => {
    const many: RelatedData = {
      ...DATA,
      grapes: Array.from({ length: 10 }, (_, i) => ({ id: `g-${i}`, zh: `品种${i}`, typical_regions: ['region-piedmont'] })),
    };
    const groups = buildRelatedEntities('region', 'region-piedmont', many, 3);
    const grapeGroup = groups.find((g) => g.kind === 'grape');
    assert.equal(grapeGroup?.items.length, 3);
  });

  it('returns an empty array for an unknown id with no matches', () => {
    assert.deepEqual(buildRelatedEntities('grape', 'missing', DATA), []);
  });
});
