/**
 * Bilingual glossary matching (R33).
 *
 * Pure functions over the curated glossary (data/curated/glossary.json):
 * normalization, alias-aware lookup, and "which glossary terms appear in this
 * text" extraction used by knowledge article annotations and the search index.
 *
 * Matching rules:
 * - Text is normalized with the same function as global search, so case,
 *   full-width forms and diacritics never matter.
 * - A term matches on its Chinese name, English name or any recorded alias.
 * - Latin matches require a word boundary (`oak` does not match `cloak`);
 *   CJK matches are substring-based (`单宁` matches inside `单宁酸`).
 * - Each term is returned at most once, ordered by first appearance.
 */

import type { GlossaryTerm } from './data';

/**
 * Same rule as search.normalizeSearchText. Duplicated (not imported) because
 * this module is also loaded by the Node test runner, which does not resolve
 * extensionless TypeScript imports; apps/site/tests/glossary.test.ts asserts
 * both implementations agree on the same samples.
 */
function normalizeSearchText(input: string): string {
  return input
    .normalize('NFKC')
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/\s+/g, ' ')
    .trim();
}

export type { GlossaryTerm };

const LATIN_EDGE = /[a-z0-9]/;

function isLatin(term: string): boolean {
  return /^[a-z0-9 -]+$/.test(term);
}

/** Index of the first boundary-safe occurrence, or -1. */
export function indexOfTerm(hay: string, term: string): number {
  if (!term) return -1;
  let from = 0;
  for (;;) {
    const idx = hay.indexOf(term, from);
    if (idx < 0) return -1;
    if (!isLatin(term)) return idx;
    const before = idx > 0 ? hay[idx - 1] : '';
    const after = hay[idx + term.length] ?? '';
    if (!LATIN_EDGE.test(before) && !LATIN_EDGE.test(after)) return idx;
    from = idx + 1;
  }
}

export function termAliases(term: GlossaryTerm): string[] {
  return [term.zh, term.en, ...(term.aliases ?? [])].filter((x) => x && x.trim().length > 0);
}

/** All searchable names of a term, normalized, for the global search index. */
export function glossarySearchHay(term: GlossaryTerm): string {
  return normalizeSearchText(termAliases(term).join(' '));
}

export function glossaryAnchor(id: string): string {
  return `glossary-${id}`;
}

/** Glossary terms mentioned in the text, deduped and ordered by first mention. */
export function findGlossaryMatches(text: string, terms: GlossaryTerm[]): GlossaryTerm[] {
  const hay = normalizeSearchText(text);
  if (!hay) return [];
  const hits: Array<{ term: GlossaryTerm; index: number }> = [];
  for (const term of terms) {
    let best = -1;
    for (const alias of termAliases(term)) {
      const idx = indexOfTerm(hay, normalizeSearchText(alias));
      if (idx >= 0 && (best < 0 || idx < best)) best = idx;
    }
    if (best >= 0) hits.push({ term, index: best });
  }
  return hits
    .sort((a, b) => a.index - b.index || a.term.zh.localeCompare(b.term.zh))
    .map((h) => h.term);
}
