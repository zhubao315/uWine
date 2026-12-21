import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  findGlossaryMatches,
  glossaryAnchor,
  glossarySearchHay,
  indexOfTerm,
  termAliases,
  type GlossaryTerm,
} from '../src/lib/glossary.ts';
import { normalizeSearchText } from '../src/lib/search.ts';

const HERE = fileURLToPath(new URL('.', import.meta.url));
const data = JSON.parse(
  readFileSync(resolve(HERE, '../../../data/curated/glossary.json'), 'utf8'),
) as { terms: GlossaryTerm[] };
const TERMS = data.terms;
const byId = (id: string): GlossaryTerm => {
  const found = TERMS.find((t) => t.id === id);
  assert.ok(found, id);
  return found;
};

describe('glossary data', () => {
  it('has unique ids and non-empty bilingual names', () => {
    assert.ok(TERMS.length >= 45);
    assert.equal(new Set(TERMS.map((t) => t.id)).size, TERMS.length);
    for (const t of TERMS) {
      assert.ok(t.zh.trim().length > 0, t.id);
      assert.ok(t.en.trim().length > 0, t.id);
      assert.ok(t.definition.trim().length > 3, t.id);
    }
  });

  it('exposes zh, en and aliases through termAliases', () => {
    const aliases = termAliases(byId('malolactic-fermentation'));
    assert.ok(aliases.includes('苹果酸-乳酸发酵'));
    assert.ok(aliases.includes('Malolactic fermentation'));
    assert.ok(aliases.includes('MLF'));
  });

  it('builds searchable hay including English aliases', () => {
    const hay = glossarySearchHay(byId('tannin'));
    assert.ok(hay.includes('tannin'));
    assert.ok(hay.includes('单宁'));
  });
});

describe('normalization parity with search', () => {
  it('normalizes the same samples identically to the search module', () => {
    for (const sample of ['Grüner Veltliner', 'ＲＩＥＳＬＩＮＧ', '  单宁  Tannin ', 'Airén']) {
      assert.equal(glossarySearchHay({ id: 'x', zh: sample, en: '', aliases: [], category: 'x', definition: 'x' }), normalizeSearchText(sample));
    }
  });
});

describe('boundary-safe matching', () => {
  it('matches Chinese terms as substrings', () => {
    assert.ok(indexOfTerm('单宁酸较高', '单宁') >= 0);
  });

  it('requires word boundaries for Latin terms', () => {
    assert.equal(indexOfTerm('cloak', 'oak'), -1);
    assert.ok(indexOfTerm('oak barrel', 'oak') >= 0);
    assert.ok(indexOfTerm('new-oak', 'oak') >= 0);
  });

  it('is case and diacritic insensitive through the public matcher', () => {
    const gruner = TERMS.find((t) => t.zh === '老藤');
    assert.ok(gruner);
    const ids = findGlossaryMatches('VIEILLES VIGNES', TERMS).map((t) => t.id);
    assert.ok(ids.includes('old-vines'));
  });
});

describe('extracting terms from text', () => {
  it('finds terms by Chinese name, English name or alias', () => {
    const ids = findGlossaryMatches('这款酒单宁明显，Tannin 与 MLF 都有提及。', TERMS).map((t) => t.id);
    assert.ok(ids.includes('tannin'));
    assert.ok(ids.includes('malolactic-fermentation'));
  });

  it('dedupes repeated mentions and orders by first appearance', () => {
    const ids = findGlossaryMatches('先谈余味，再谈单宁，最后又回到余味。', TERMS).map((t) => t.id);
    assert.equal(ids.filter((x) => x === 'finish').length, 1);
    assert.equal(ids.filter((x) => x === 'tannin').length, 1);
    assert.ok(ids.indexOf('finish') < ids.indexOf('tannin'));
  });

  it('returns nothing for empty or unmatched text', () => {
    assert.deepEqual(findGlossaryMatches('   ', TERMS), []);
    assert.deepEqual(findGlossaryMatches('zzzz no glossary word here', TERMS), []);
  });

  it('anchor ids are stable', () => {
    assert.equal(glossaryAnchor('tannin'), 'glossary-tannin');
  });
});
