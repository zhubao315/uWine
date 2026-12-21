import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import {
  DEFAULT_RESULTS,
  emptyStateSuggestions,
  groupByType,
  matchEntries,
  normalizeSearchText,
  scoreEntry,
  tokenizeQuery,
  type SearchEntry,
} from '../src/lib/search.ts';

function entry(overrides: Partial<SearchEntry> = {}): SearchEntry {
  return {
    title: '波尔多',
    sub: 'Bordeaux',
    type: '产区',
    url: '/uWine/atlas/region-bordeaux/',
    hay: '波尔多 bordeaux 梅洛 赤霞珠',
    ...overrides,
  };
}

const ENTRIES: SearchEntry[] = [
  entry(),
  entry({ title: '赤霞珠', sub: 'Cabernet Sauvignon', type: '葡萄品种', url: '/uWine/knowledge/grapes/cabernet-sauvignon/', hay: '赤霞珠 cabernet sauvignon 波尔多' }),
  entry({ title: 'Airén', sub: '阿依伦', type: '葡萄品种', url: '/uWine/knowledge/grapes/airen/', hay: 'airen 阿依伦 白葡萄' }),
  entry({ title: 'Barolo', sub: '巴罗洛', type: '法定产区', url: '/uWine/atlas/appellation-barolo/', hay: 'barolo 巴罗洛 nebbiolo 内比奥罗' }),
  entry({ title: '内比奥罗', sub: 'Nebbiolo', type: '葡萄品种', url: '/uWine/knowledge/grapes/nebbiolo/', hay: '内比奥罗 nebbiolo barolo' }),
  entry({ title: '品鉴实验室', sub: '12 变量对照实验', type: '页面', url: '/uWine/discovery/', hay: '品鉴 tasting 对照实验' }),
];

describe('text normalization', () => {
  it('strips diacritics and case', () => {
    assert.equal(normalizeSearchText('Grüner Veltliner'), 'gruner veltliner');
    assert.equal(normalizeSearchText('AIRÉN'), 'airen');
  });

  it('normalizes full-width characters', () => {
    assert.equal(normalizeSearchText('ＲＩＥＳＬＩＮＧ'), 'riesling');
  });

  it('collapses whitespace and tokenizes', () => {
    assert.equal(normalizeSearchText('  Barolo   Nebbiolo '), 'barolo nebbiolo');
    assert.deepEqual(tokenizeQuery('  Barolo   Nebbiolo '), ['barolo', 'nebbiolo']);
    assert.deepEqual(tokenizeQuery('   '), []);
  });
});

describe('scoring and matching', () => {
  it('returns -1 when any token is missing', () => {
    assert.equal(scoreEntry(ENTRIES[0], ['bordeaux', 'riesling']), -1);
  });

  it('ranks an exact title above a hay-only match', () => {
    const exact = scoreEntry(ENTRIES[0], ['波尔多']);
    const hayOnly = scoreEntry(ENTRIES[1], ['波尔多']);
    assert.ok(exact > hayOnly);
  });

  it('ranks an English sub-line match above a body-only mention', () => {
    const entries = [
      entry({ title: '文章甲', sub: '品鉴笔记', hay: 'tannin 单宁 讨论' }),
      entry({ title: '单宁', sub: 'Tannin · 术语', hay: '单宁 tannin' }),
    ];
    assert.equal(matchEntries(entries, 'tannin')[0].title, '单宁');
  });

  it('matches multi-token queries in any order', () => {
    const results = matchEntries(ENTRIES, 'nebbiolo barolo');
    const titles = results.map((r) => r.title);
    assert.ok(titles.includes('Barolo'));
    assert.ok(titles.includes('内比奥罗'));
  });

  it('is diacritic-insensitive', () => {
    assert.deepEqual(matchEntries(ENTRIES, 'airen').map((r) => r.title), ['Airén']);
  });

  it('returns the default short list for an empty query', () => {
    assert.equal(matchEntries(ENTRIES, '   ').length, Math.min(ENTRIES.length, DEFAULT_RESULTS));
  });

  it('returns nothing for an unknown query', () => {
    assert.deepEqual(matchEntries(ENTRIES, 'zzz-unknown'), []);
  });
});

describe('grouping and empty-state suggestions', () => {
  it('groups by type preserving first-seen order and counts', () => {
    const groups = groupByType(matchEntries(ENTRIES, 'barolo'));
    assert.ok(groups.length >= 2);
    const total = groups.reduce((n, g) => n + g.count, 0);
    assert.equal(total, matchEntries(ENTRIES, 'barolo').length);
    for (const g of groups) assert.equal(g.items.length, g.count);
  });

  it('suggests only real entries, one per type', () => {
    const chips = emptyStateSuggestions(ENTRIES, 6);
    const allTitles = new Set(ENTRIES.map((e) => e.title));
    assert.ok(chips.length > 0);
    assert.ok(chips.every((c) => allTitles.has(c)));
    assert.equal(new Set(chips).size, chips.length);
  });
});
