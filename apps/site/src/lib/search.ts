/**
 * Global search matching (R31).
 *
 * Pure functions shared by the build-time index generator
 * (pages/search-index.json.ts) and the client search dialog
 * (components/SiteSearch.astro), so indexing and querying can never drift.
 *
 * Rules:
 * - Text is NFKC-normalized, lowercased, and stripped of combining marks, so
 *   "Grüner Veltliner", "Gruner" and "ＧＲＵＮＥＲ" all match. Chinese text is
 *   unaffected by the diacritic step.
 * - Multi-token queries are ANDed in any order ("nebbiolo barolo" matches a
 *   Barolo entry whose hay contains both tokens).
 * - Ranking is deterministic: exact title > title prefix > title contains >
 *   body/hay-only match; ties keep index order.
 */

export interface SearchEntry {
  title: string;
  sub: string;
  type: string;
  url: string;
  hay: string;
}

export const MAX_RESULTS = 24;
export const DEFAULT_RESULTS = 12;

export function normalizeSearchText(input: string): string {
  return input
    .normalize('NFKC')
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/\s+/g, ' ')
    .trim();
}

export function tokenizeQuery(query: string): string[] {
  const normalized = normalizeSearchText(query);
  return normalized ? normalized.split(' ') : [];
}

/** -1 = no match; higher is better. */
export function scoreEntry(entry: SearchEntry, tokens: string[]): number {
  if (tokens.length === 0) return 0;
  const title = normalizeSearchText(entry.title);
  const sub = normalizeSearchText(entry.sub);
  const hay = normalizeSearchText(`${entry.title} ${entry.sub} ${entry.hay}`);
  if (!tokens.every((t) => hay.includes(t))) return -1;
  const joined = tokens.join(' ');
  let score = 1;
  if (tokens.every((t) => title.includes(t))) score += 2;
  if (title === joined) score += 4;
  else if (title.startsWith(joined)) score += 2;
  // The sub line is where English names/aliases live (e.g. 单宁 → "Tannin ·
  // 术语"), so an English query should outrank a body-only mention.
  if (sub === joined) score += 3;
  else if (sub.startsWith(joined)) score += 1;
  return score;
}

/** Ranked matches; an empty query returns the default short list. */
export function matchEntries(entries: SearchEntry[], query: string): SearchEntry[] {
  const tokens = tokenizeQuery(query);
  if (tokens.length === 0) return entries.slice(0, DEFAULT_RESULTS);
  return entries
    .map((entry, index) => ({ entry, index, score: scoreEntry(entry, tokens) }))
    .filter((x) => x.score >= 0)
    .sort((a, b) => b.score - a.score || a.index - b.index)
    .map((x) => x.entry);
}

export interface TypeGroup {
  type: string;
  count: number;
  items: SearchEntry[];
}

/** Group results by type, preserving first-seen type order. */
export function groupByType(entries: SearchEntry[]): TypeGroup[] {
  const groups = new Map<string, TypeGroup>();
  for (const entry of entries) {
    const group = groups.get(entry.type);
    if (group) {
      group.count += 1;
      group.items.push(entry);
    } else {
      groups.set(entry.type, { type: entry.type, count: 1, items: [entry] });
    }
  }
  return [...groups.values()];
}

/**
 * Example queries for the empty/no-result state: one real entry title per
 * distinct type. Never invents a term that is not in the index.
 */
export function emptyStateSuggestions(entries: SearchEntry[], limit = 6): string[] {
  const seen = new Set<string>();
  const out: string[] = [];
  for (const entry of entries) {
    if (seen.has(entry.type)) continue;
    seen.add(entry.type);
    out.push(entry.title);
    if (out.length >= limit) break;
  }
  return out;
}
