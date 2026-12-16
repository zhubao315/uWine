import type { APIRoute } from 'astro';
import { getRegions, getWineries, getVariables, getIntelItemsAll, getGrapes } from '../lib/data';

// Static search index (UX8): built once at build time from the same data
// getters the pages use — no backend, no fake live results. Countries link
// to their atlas section anchor (they have no detail page by design).
export const GET: APIRoute = () => {
  const base = import.meta.env.BASE_URL.endsWith('/')
    ? import.meta.env.BASE_URL
    : `${import.meta.env.BASE_URL}/`;
  const entries: Array<{ title: string; sub: string; type: string; url: string; hay: string }> = [];

  for (const e of getRegions()) {
    const type =
      e.entity_type === 'country' ? '国家' : e.entity_type === 'appellation' ? '法定产区' : '产区';
    const url =
      e.entity_type === 'country' ? `${base}atlas/#country-${e.id}` : `${base}atlas/${e.id}/`;
    entries.push({
      title: e.name.zh,
      sub: e.name.en ?? e.id,
      type,
      url,
      hay: [e.name.zh, e.name.en ?? '', ...(e.name.aliases ?? []), e.id].join(' ').toLowerCase(),
    });
  }
  for (const w of getWineries()) {
    entries.push({
      title: w.name.zh,
      sub: w.name.en ?? w.id,
      type: '酒庄',
      url: `${base}atlas/${w.id}/`,
      hay: [w.name.zh, w.name.en ?? '', ...(w.name.aliases ?? []), w.id].join(' ').toLowerCase(),
    });
  }
  for (const v of getVariables()) {
    entries.push({
      title: v.zh,
      sub: `${v.en} · 第 ${v.chapter} 章`,
      type: '变量',
      url: `${base}framework/#v-${v.id}`,
      hay: [v.zh, v.en, v.concept, v.id].join(' ').toLowerCase(),
    });
  }
  for (const it of getIntelItemsAll().slice(0, 300)) {
    entries.push({
      title: it.title_zh || it.title,
      sub: `${it.publisher} · ${(it.published_at ?? '').slice(0, 10)}`,
      type: '新闻',
      url: `${base}radar/news/${it.item_id}/`,
      hay: [it.title_zh ?? '', it.title, it.summary_zh ?? '', it.publisher, it.item_id].join(' ').toLowerCase(),
    });
  }
  for (const g of getGrapes()) {
    entries.push({
      title: g.zh,
      sub: g.en,
      type: '葡萄品种',
      url: `${base}knowledge/grapes/${g.id}/`,
      hay: [g.zh, g.en, ...(g.synonyms ?? []), g.id].join(' ').toLowerCase(),
    });
  }
  // NOTE: synthetic demo signals are deliberately excluded from search
  // (sample/production isolation; see docs/governance/content-quality.md).

  return new Response(JSON.stringify(entries), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
};
