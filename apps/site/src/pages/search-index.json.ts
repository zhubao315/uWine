import type { APIRoute } from 'astro';
import { getRegions, getWineries, getVariables, getIntelItemsAll, getGrapes, getKnowledgeArticles, getLibraryItems } from '../lib/data';

// Static search index: built once at build time from the same data getters the
// pages use — no backend, no fake live results. Countries link to their atlas
// section anchor (they have no detail page by design).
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
    // Hay includes styles + terroir keywords so style/soil queries (e.g. 石灰岩, 氧化)
    // surface the region — all from existing curated seed data, nothing synthesized.
    const attrs = e.attributes ?? {};
    const terroir = attrs.terroir ?? {};
    entries.push({
      title: e.name.zh,
      sub: e.name.en ?? e.id,
      type,
      url,
      hay: [
        e.name.zh,
        e.name.en ?? '',
        ...(e.name.aliases ?? []),
        ...(attrs.styles ?? []),
        terroir.climate ?? '',
        terroir.soil ?? '',
        e.id,
      ].join(' ').toLowerCase(),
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
    // Hay includes origin + aroma + region names so style/origin queries (e.g. 乌拉圭,
    // 黑醋栗, 汝拉) surface the variety — all from existing curated seed data.
    const regionNames = (g.typical_regions ?? [])
      .map((rid) => getRegions().find((r) => r.id === rid)?.name?.zh ?? '')
      .join(' ');
    entries.push({
      title: g.zh,
      sub: g.en,
      type: '葡萄品种',
      url: `${base}knowledge/grapes/${g.id}/`,
      hay: [
        g.zh,
        g.en,
        ...(g.synonyms ?? []),
        g.origin ?? '',
        ...(g.flavor?.aroma ?? []),
        regionNames,
        g.id,
      ].join(' ').toLowerCase(),
    });
  }
  // Knowledge chapters. Body text is deliberately NOT indexed — it would make
  // every article match almost any query. Title, summary and concepts only.
  for (const a of getKnowledgeArticles()) {
    entries.push({
      title: a.title_zh,
      sub: `${a.chapter} · ${a.category === 'viticulture' ? '葡萄栽培与风土' : '酿造工艺'}`,
      type: '知识',
      url: `${base}knowledge/${a.id.toLowerCase()}`,
      hay: [
        a.title_zh,
        a.title_en ?? '',
        a.summary ?? '',
        ...(a.key_concepts ?? []).flatMap((c) => [c.term_zh, c.term_en ?? '']),
        a.id,
        a.chapter,
      ].join(' ').toLowerCase(),
    });
  }
  // Curated library lane (2026-12 intake). Title/summary/topics only — body text
  // stays out of the index for the same noise reasons as knowledge chapters.
  for (const c of getLibraryItems()) {
    entries.push({
      title: c.title,
      sub: `${c.category === 'skills' ? '技能' : c.category === 'regions' ? '产区' : c.category === 'study' ? '学习资源' : '参考书目'}${c.quality_grade ? ` · 等级 ${c.quality_grade}` : ''}`,
      type: '资料库',
      url: `${base}knowledge/library/${c.id}/`,
      hay: [
        c.title,
        c.summary ?? '',
        ...(c.related_topics ?? []),
        c.id,
        c.slug,
      ].join(' ').toLowerCase(),
    });
  }
  // Interactive tools worth surfacing in search.
  entries.push({
    title: 'AI 诗酒师',
    sub: '推荐 · 餐酒搭配 · 侍酒 · 品鉴 · 诗酒 · 酒窖',
    type: '工具',
    url: `${base}sommelier/`,
    hay: [
      'ai 诗酒师', 'ai 侍酒师', 'sommelier', '推荐', '配餐', '餐酒搭配', '选酒',
      '酒体', '单宁', '酸度', '侍酒', '醒酒', '品鉴', '诗酒', '酒窖', '酒标', '懂酒，更懂生活',
    ].join(' ').toLowerCase(),
  });
  // NOTE: synthetic demo signals are deliberately excluded from search
  // (sample/production isolation; see docs/governance/content-quality.md).

  return new Response(JSON.stringify(entries), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
};