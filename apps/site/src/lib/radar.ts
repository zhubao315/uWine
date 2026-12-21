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
