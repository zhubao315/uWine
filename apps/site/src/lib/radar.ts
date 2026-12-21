/**
 * Radar explorer logic (R34).
 *
 * Pure filtering/grouping/statistics over already-collected intel items. No
 * importance score is invented: the S1–S4 tier and verification status stay
 * exactly as recorded, and the only "focus" heuristic is explicitly disclosed
 * (has a matched entity AND a Chinese summary) so it can never be mistaken for
 * editorial judgment.
 */

export interface RadarEntity {
  id: string;
  name_zh: string;
  name_en?: string;
}

export interface RadarItemLite {
  item_id: string;
  title: string;
  title_zh?: string;
  publisher: string;
  published_at?: string | null;
  captured_at?: string;
  summary?: string;
  source_id: string;
  /** Display name from the source registry (falls back to publisher). */
  source_label?: string;
  /** Registry type label, e.g. 专业媒体 / 官方机构. */
  source_type_label?: string;
  /** Registry authority grade A/B/C; shown verbatim, never re-scored. */
  authority_level?: string;
  tier: string;
  status: string;
  entities: RadarEntity[];
}

export type RadarGroupMode = 'timeline' | 'entity' | 'source';

export interface RadarFilters {
  query?: string;
  entityId?: string;
  sourceId?: string;
  onlyFocus?: boolean;
}

export interface RadarGroup {
  key: string;
  label: string;
  detail?: string;
  items: RadarItemLite[];
}

export interface RadarStats {
  total: number;
  withEntities: number;
  withSummary: number;
  focus: number;
}

export const FOCUS_DEFINITION =
  '「重点线索」= 有条目匹配到站内实体且有中文简述，只是可定位性提示，不代表重要性、品质或可信度评级。';

export function normalizeRadarQuery(input: string): string {
  return input
    .normalize('NFKC')
    .toLowerCase()
    .replace(/\s+/g, ' ')
    .trim();
}

export function itemSummary(item: RadarItemLite): string {
  return item.summary?.trim() ?? '';
}

export function itemDay(item: RadarItemLite): string {
  return (item.published_at ?? item.captured_at ?? '').slice(0, 10) || '日期未提供';
}

export function isFocusItem(item: RadarItemLite): boolean {
  return item.entities.length > 0 && itemSummary(item).length > 0;
}

export function radarStats(items: RadarItemLite[]): RadarStats {
  return {
    total: items.length,
    withEntities: items.filter((i) => i.entities.length > 0).length,
    withSummary: items.filter((i) => itemSummary(i).length > 0).length,
    focus: items.filter(isFocusItem).length,
  };
}

export function entityOptions(items: RadarItemLite[]): Array<{ id: string; label: string; count: number }> {
  const map = new Map<string, { id: string; label: string; count: number }>();
  for (const item of items) {
    for (const entity of item.entities) {
      const found = map.get(entity.id);
      if (found) found.count += 1;
      else map.set(entity.id, { id: entity.id, label: entity.name_zh, count: 1 });
    }
  }
  return [...map.values()].sort((a, b) => b.count - a.count || a.label.localeCompare(b.label));
}

export function sourceOptions(items: RadarItemLite[]): Array<{ id: string; label: string; count: number }> {
  const map = new Map<string, { id: string; label: string; count: number }>();
  for (const item of items) {
    const found = map.get(item.source_id);
    if (found) found.count += 1;
    else map.set(item.source_id, { id: item.source_id, label: item.publisher, count: 1 });
  }
  return [...map.values()].sort((a, b) => b.count - a.count || a.label.localeCompare(b.label));
}

export interface DailyCount {
  day: string;
  count: number;
}

/** Items per day, chronological, only days that actually have items. */
export function dailyCounts(items: RadarItemLite[]): DailyCount[] {
  const map = new Map<string, number>();
  for (const item of items) {
    const day = itemDay(item);
    if (day === '日期未提供') continue;
    map.set(day, (map.get(day) ?? 0) + 1);
  }
  return [...map.entries()]
    .sort((a, b) => a[0].localeCompare(b[0]))
    .map(([day, count]) => ({ day, count }));
}

export interface SourceTypeStyle {
  shape: string;
  cls: string;
}

/**
 * Shape + colour per registry source type. Shape carries the meaning, so the
 * badge survives colour-blindness and greyscale printing.
 */
export const SOURCE_TYPE_STYLES: Record<string, SourceTypeStyle> = {
  官方机构: { shape: '●', cls: 'bg-vine-dark text-ivory' },
  产区机构: { shape: '◉', cls: 'bg-vine/20 text-vine-dark' },
  赛事机构: { shape: '★', cls: 'bg-parchment text-ink border border-sun' },
  专业媒体: { shape: '■', cls: 'bg-sun text-ink' },
  商业服务: { shape: '◆', cls: 'bg-terracotta/20 text-ink' },
  发现源: { shape: '▲', cls: 'bg-sky/40 text-ink' },
  其他来源: { shape: '·', cls: 'bg-parchment text-ink border border-sun' },
};

export function sourceTypeStyle(label?: string): SourceTypeStyle {
  return (label && SOURCE_TYPE_STYLES[label]) || SOURCE_TYPE_STYLES['其他来源'];
}

export interface RadarDigest {
  total: number;
  days: DailyCount[];
  span: string;
  entities: number;
  sourceTypes: Array<{ label: string; count: number }>;
}

/** Real counts only: no scores, no trend direction, no forecast. */
export function radarDigest(items: RadarItemLite[]): RadarDigest {
  const days = dailyCounts(items);
  const entityIds = new Set(items.flatMap((i) => i.entities.map((e) => e.id)));
  const typeMap = new Map<string, number>();
  for (const item of items) {
    const label = item.source_type_label ?? '其他来源';
    typeMap.set(label, (typeMap.get(label) ?? 0) + 1);
  }
  return {
    total: items.length,
    days,
    span: days.length ? `${days[0].day} – ${days[days.length - 1].day}` : '无日期',
    entities: entityIds.size,
    sourceTypes: [...typeMap.entries()]
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
      .map(([label, count]) => ({ label, count })),
  };
}

export function filterRadarItems(items: RadarItemLite[], filters: RadarFilters): RadarItemLite[] {
  const q = normalizeRadarQuery(filters.query ?? '');
  return items.filter((item) => {
    if (filters.entityId && !item.entities.some((e) => e.id === filters.entityId)) return false;
    if (filters.sourceId && item.source_id !== filters.sourceId) return false;
    if (filters.onlyFocus && !isFocusItem(item)) return false;
    if (!q) return true;
    const hay = normalizeRadarQuery(
      [item.title_zh ?? '', item.title, item.publisher, itemSummary(item), ...item.entities.flatMap((e) => [e.name_zh, e.name_en ?? ''])].join(' '),
    );
    return q.split(' ').every((token) => hay.includes(token));
  });
}

export function groupRadarItems(items: RadarItemLite[], mode: RadarGroupMode): RadarGroup[] {
  if (mode === 'timeline') {
    const byDay = new Map<string, RadarItemLite[]>();
    for (const item of items) {
      const day = itemDay(item);
      const bucket = byDay.get(day) ?? [];
      bucket.push(item);
      byDay.set(day, bucket);
    }
    return [...byDay.entries()]
      .sort((a, b) => b[0].localeCompare(a[0]))
      .map(([day, groupItems]) => ({ key: `day-${day}`, label: day, items: groupItems }));
  }
  if (mode === 'entity') {
    const map = new Map<string, { label: string; items: RadarItemLite[] }>();
    for (const item of items) {
      for (const entity of item.entities) {
        const found = map.get(entity.id) ?? { label: entity.name_zh, items: [] };
        found.items.push(item);
        map.set(entity.id, found);
      }
    }
    return [...map.entries()]
      .sort((a, b) => b[1].items.length - a[1].items.length || a[1].label.localeCompare(b[1].label))
      .map(([id, group]) => ({
        key: id,
        label: group.label,
        detail: `${group.items.length} 条（同一条目可出现在多个实体下）`,
        items: group.items,
      }));
  }
  const bySource = new Map<string, { label: string; items: RadarItemLite[] }>();
  for (const item of items) {
    const found = bySource.get(item.source_id) ?? { label: item.publisher, items: [] };
    found.items.push(item);
    bySource.set(item.source_id, found);
  }
  return [...bySource.entries()]
    .sort((a, b) => b[1].items.length - a[1].items.length || a[1].label.localeCompare(b[1].label))
    .map(([id, group]) => ({ key: id, label: group.label, items: group.items }));
}
