/**
 * History timeline grouping (R48).
 *
 * Turns the curated event list into an era matrix (world vs China, evidence
 * types). Pure functions; counts are always derived from the events, never
 * hard-coded. Eras are reading aids, not historical period claims.
 */

export interface HistoryEventLite {
  id: string;
  year_sort: number;
  year_label: string;
  scope: string;
  evidence_type: string;
  title_zh: string;
  title_en?: string;
  location?: string;
  summary?: string;
  related_regions?: string[];
}

export interface EraDef {
  id: string;
  label: string;
  en: string;
  from: number;
  /** Exclusive. */
  to: number;
}

export interface EraBucket extends EraDef {
  world: HistoryEventLite[];
  china: HistoryEventLite[];
  byScopeEvidence: Record<string, Record<string, number>>;
}

export const ERAS: EraDef[] = [
  { id: 'ancient', label: '起源与古代', en: 'Origins & Antiquity', from: -8000, to: -500 },
  { id: 'classical', label: '古典与帝国', en: 'Classical World', from: -500, to: 500 },
  { id: 'medieval', label: '中世纪', en: 'Middle Ages', from: 500, to: 1500 },
  { id: 'early-modern', label: '近代贸易与科学', en: 'Early Modern', from: 1500, to: 1900 },
  { id: 'modern', label: '现代产业', en: 'Modern Industry', from: 1900, to: 2100 },
];

export const EVIDENCE_ORDER = ['考古证据', '文献记载', '学术推断', '争议'] as const;

/** Shape + text, never colour alone. */
export const EVIDENCE_META: Record<string, { shape: string; short: string; cls: string }> = {
  考古证据: { shape: '●', short: '考古', cls: 'bg-vine' },
  文献记载: { shape: '■', short: '文献', cls: 'bg-sun' },
  学术推断: { shape: '▲', short: '推断', cls: 'bg-sky' },
  争议: { shape: '◆', short: '争议', cls: 'bg-danger' },
};

export function eraOf(year: number): EraDef | null {
  return ERAS.find((e) => year >= e.from && year < e.to) ?? null;
}

export function eraRangeLabel(era: EraDef): string {
  const fmt = (y: number) => (y < 0 ? `前 ${Math.abs(y)}` : String(y));
  return `${fmt(era.from)} – ${fmt(era.to)} 年`;
}

export function buildHistoryOverview(events: HistoryEventLite[]): {
  eras: EraBucket[];
  total: number;
  byScope: Record<string, number>;
} {
  const eras: EraBucket[] = ERAS.map((era) => ({
    ...era,
    world: [],
    china: [],
    byScopeEvidence: { world: {}, china: {} },
  }));
  const byId = new Map(eras.map((e) => [e.id, e]));
  for (const event of events) {
    const era = eraOf(event.year_sort);
    if (!era) continue;
    const bucket = byId.get(era.id);
    if (!bucket) continue;
    const scope = event.scope === 'china' ? 'china' : 'world';
    bucket[scope].push(event);
    const counts = bucket.byScopeEvidence[scope];
    counts[event.evidence_type] = (counts[event.evidence_type] ?? 0) + 1;
  }
  for (const era of eras) {
    era.world.sort((a, b) => a.year_sort - b.year_sort);
    era.china.sort((a, b) => a.year_sort - b.year_sort);
  }
  const byScope: Record<string, number> = { world: 0, china: 0 };
  for (const event of events) byScope[event.scope === 'china' ? 'china' : 'world'] += 1;
  return { eras, total: events.length, byScope };
}

/** Evidence summary for one lane cell, in stable order, e.g. 「文献 2 · 推断 1」. */
export function evidenceSummary(counts: Record<string, number>): string {
  const parts: string[] = [];
  for (const type of EVIDENCE_ORDER) {
    const n = counts[type] ?? 0;
    if (n > 0) parts.push(`${EVIDENCE_META[type].short} ${n}`);
  }
  for (const [type, n] of Object.entries(counts)) {
    if (!(EVIDENCE_ORDER as readonly string[]).includes(type) && n > 0) parts.push(`${type} ${n}`);
  }
  return parts.join(' · ');
}

/** Stacked-bar segments as percentages (rounded, last segment takes remainder). */
export function evidenceSegments(counts: Record<string, number>): Array<{ type: string; count: number; pct: number }> {
  const total = Object.values(counts).reduce((a, b) => a + b, 0);
  if (total === 0) return [];
  const types = [
    ...EVIDENCE_ORDER.filter((t) => (counts[t] ?? 0) > 0),
    ...Object.keys(counts).filter((t) => !(EVIDENCE_ORDER as readonly string[]).includes(t) && counts[t] > 0),
  ];
  const out = types.map((type) => ({ type, count: counts[type], pct: Math.round((counts[type] / total) * 100) }));
  const diff = 100 - out.reduce((a, b) => a + b.pct, 0);
  if (out.length) out[out.length - 1].pct += diff;
  return out;
}
