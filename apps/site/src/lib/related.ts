/**
 * Cross-module related entities (R31).
 *
 * Computes "what else in the site talks about this thing" from existing
 * curated data only: no embeddings, no invented relations, no manual
 * recommendations. Each returned link resolves to a real page or anchor.
 *
 * Modules: 品种 (grapes) · 产区 (regions/appellations/countries) ·
 * 酒庄 (wineries) · 知识 (knowledge articles) · 情报 (radar intel).
 *
 * Matching is exact-id based:
 * - grapes ↔ regions via grape.typical_regions
 * - wineries ↔ regions via winery.parent_ids
 * - articles via knowledge related_entities [{type, id}]
 * - intel via intel entities [{id}] (the entity ids the collector matched)
 */

export type RelatedKind = 'grape' | 'region' | 'winery' | 'article' | 'intel';

export interface RelatedEntityItem {
  kind: RelatedKind;
  label: string;
  href: string;
  detail?: string;
}

export interface RelatedGroup {
  kind: RelatedKind;
  label: string;
  items: RelatedEntityItem[];
}

export interface RelatedData {
  grapes: Array<{ id: string; zh: string; en?: string; typical_regions?: string[] }>;
  regions: Array<{ id: string; name: { zh: string; en?: string }; entity_type: string }>;
  wineries: Array<{ id: string; name: { zh: string; en?: string }; parent_ids?: string[] }>;
  articles: Array<{
    id: string;
    title_zh: string;
    chapter: string;
    related_entities?: Array<{ type: string; id: string }>;
  }>;
  intel: Array<{
    item_id: string;
    title: string;
    title_zh?: string;
    published_at?: string | null;
    entities?: Array<{ id: string }>;
  }>;
  /** Deployed base path, e.g. /uWine/ (with trailing slash). */
  base: string;
}

const KIND_LABELS: Record<RelatedKind, string> = {
  grape: '品种',
  region: '产区',
  winery: '酒庄',
  article: '知识',
  intel: '情报',
};

const KIND_ORDER: RelatedKind[] = ['grape', 'region', 'winery', 'article', 'intel'];

function regionHref(region: { id: string; entity_type: string }, base: string): string {
  return region.entity_type === 'country'
    ? `${base}atlas/country/${region.id}/`
    : `${base}atlas/${region.id}/`;
}

export function buildRelatedEntities(
  kind: 'grape' | 'region' | 'winery',
  id: string,
  data: RelatedData,
  limitPerGroup = 6,
): RelatedGroup[] {
  const buckets = new Map<RelatedKind, RelatedEntityItem[]>();
  const push = (item: RelatedEntityItem) => {
    const list = buckets.get(item.kind) ?? [];
    if (list.length >= limitPerGroup) return;
    if (list.some((x) => x.href === item.href)) return;
    list.push(item);
    buckets.set(item.kind, list);
  };
  const regionById = new Map(data.regions.map((r) => [r.id, r]));
  const articleRefs = (type: string, target: string) =>
    data.articles.filter((a) => (a.related_entities ?? []).some((r) => r.type === type && r.id === target));

  let regionIds: string[] = [];
  if (kind === 'grape') {
    const grape = data.grapes.find((g) => g.id === id);
    regionIds = grape?.typical_regions ?? [];
    for (const rid of regionIds) {
      const r = regionById.get(rid);
      if (r) push({ kind: 'region', label: r.name.zh, href: regionHref(r, data.base), detail: r.entity_type === 'appellation' ? '法定产区' : '产区' });
    }
    // Wineries located in the grape's typical regions. Indirect by nature,
    // so the detail says exactly that instead of implying a vineyard claim.
    for (const w of data.wineries.filter((x) => (x.parent_ids ?? []).some((rid) => regionIds.includes(rid)))) {
      push({ kind: 'winery', label: w.name.zh, href: `${data.base}atlas/${w.id}/`, detail: '位于典型产区' });
    }
    for (const a of articleRefs('grape', id)) {
      push({ kind: 'article', label: a.title_zh, href: `${data.base}knowledge/${a.id.toLowerCase()}/`, detail: a.chapter });
    }
  } else if (kind === 'region') {
    const region = regionById.get(id);
    for (const g of data.grapes.filter((x) => (x.typical_regions ?? []).includes(id))) {
      push({ kind: 'grape', label: g.zh, href: `${data.base}knowledge/grapes/${g.id}/`, detail: g.en });
    }
    for (const w of data.wineries.filter((x) => (x.parent_ids ?? []).includes(id))) {
      push({ kind: 'winery', label: w.name.zh, href: `${data.base}atlas/${w.id}/`, detail: w.name.en });
    }
    for (const a of articleRefs('region', id)) {
      push({ kind: 'article', label: a.title_zh, href: `${data.base}knowledge/${a.id.toLowerCase()}/`, detail: a.chapter });
    }
    if (region) {
      for (const a of articleRefs(region.entity_type, id)) {
        push({ kind: 'article', label: a.title_zh, href: `${data.base}knowledge/${a.id.toLowerCase()}/`, detail: a.chapter });
      }
    }
  } else {
    const winery = data.wineries.find((w) => w.id === id);
    for (const rid of winery?.parent_ids ?? []) {
      const r = regionById.get(rid);
      if (r) push({ kind: 'region', label: r.name.zh, href: regionHref(r, data.base), detail: r.entity_type === 'appellation' ? '法定产区' : '产区' });
    }
    for (const g of data.grapes.filter((x) => (x.typical_regions ?? []).some((rid) => (winery?.parent_ids ?? []).includes(rid)))) {
      push({ kind: 'grape', label: g.zh, href: `${data.base}knowledge/grapes/${g.id}/`, detail: '母产区典型品种' });
    }
    for (const a of articleRefs('winery', id)) {
      push({ kind: 'article', label: a.title_zh, href: `${data.base}knowledge/${a.id.toLowerCase()}/`, detail: a.chapter });
    }
  }

  const intelEntityIds = new Set([id]);
  for (const it of data.intel) {
    if (!(it.entities ?? []).some((e) => intelEntityIds.has(e.id))) continue;
    push({
      kind: 'intel',
      label: it.title_zh || it.title,
      href: `${data.base}radar/news/${it.item_id}/`,
      detail: (it.published_at ?? '').slice(0, 10) || undefined,
    });
  }

  return KIND_ORDER.filter((k) => (buckets.get(k) ?? []).length > 0).map((k) => ({
    kind: k,
    label: KIND_LABELS[k],
    items: buckets.get(k) ?? [],
  }));
}
