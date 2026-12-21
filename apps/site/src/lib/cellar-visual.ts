/**
 * Cellar visuals (R53).
 *
 * Pure helpers over the real local cellar entry shape. Nothing is inferred
 * about the wine itself: the bottle drawing is explicitly a schematic tinted
 * by the recorded status, and statistics only count fields the user filled.
 */

export interface CellarEntryLite {
  id: string;
  name: string;
  vintage: string;
  detail: string;
  status: string;
  note: string;
  addedAt: string;
}

export const CELLAR_STATUSES = ['收藏', '待开', '已喝', '已送礼'] as const;

export const STATUS_STYLE: Record<string, { fill: string; text: string; label: string }> = {
  收藏: { fill: 'rgb(var(--c-vine) / 0.22)', text: 'text-vine-dark', label: '收藏' },
  待开: { fill: 'rgb(var(--c-sun) / 0.35)', text: 'text-sun-dark', label: '待开' },
  已喝: { fill: 'rgb(var(--c-slate) / 0.22)', text: 'text-slate', label: '已喝' },
  已送礼: { fill: 'rgb(var(--c-terracotta) / 0.22)', text: 'text-terracotta-dark', label: '已送礼' },
};

export function statusStyle(status: string) {
  return STATUS_STYLE[status] ?? { fill: 'rgb(var(--c-ink) / 0.12)', text: 'text-ink', label: status || '未填状态' };
}

/** Monogram for the schematic label: first visible character only. */
export function monogram(entry: CellarEntryLite): string {
  const name = entry.name.trim();
  return name ? Array.from(name)[0] : '?';
}

export interface VintageDecade {
  decade: string;
  count: number;
}

/**
 * Parse a vintage only when it is an explicit four-digit year. NV, empty and
 * free text all return null rather than being coerced to a number.
 */
export function vintageDecade(vintage: string): string | null {
  const match = vintage.trim().match(/^(1[89]\d{2}|20\d{2}|21\d{2})$/);
  if (!match) return null;
  return `${match[1].slice(0, 3)}0s`;
}

export interface CellarStats {
  total: number;
  byStatus: Record<string, number>;
  withVintage: number;
  withDetail: number;
  decades: VintageDecade[];
}

export function cellarStats(entries: CellarEntryLite[]): CellarStats {
  const byStatus: Record<string, number> = {};
  const decades = new Map<string, number>();
  let withVintage = 0;
  let withDetail = 0;
  for (const entry of entries) {
    byStatus[entry.status] = (byStatus[entry.status] ?? 0) + 1;
    if (entry.detail.trim()) withDetail += 1;
    const decade = vintageDecade(entry.vintage);
    if (decade) {
      withVintage += 1;
      decades.set(decade, (decades.get(decade) ?? 0) + 1);
    }
  }
  return {
    total: entries.length,
    byStatus,
    withVintage,
    withDetail,
    decades: [...decades.entries()]
      .sort((a, b) => a[0].localeCompare(b[0]))
      .map(([decade, count]) => ({ decade, count })),
  };
}

export const CELLAR_VISUAL_NOTE = '瓶型与标签为示意（按状态着色），不是真实酒标照片，也不识别酒款真伪。';
