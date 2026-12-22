import type { APIRoute } from 'astro';
import { normalizeSearchText } from '../lib/search';
import { glossaryAnchor, glossarySearchHay } from '../lib/glossary';
import { listNotes } from '../lib/notes';
import { getRegions, getWineries, getVariables, getIntelItemsAll, getGrapes, getKnowledgeArticles, getLibraryItems, getGlossary } from '../lib/data';

// Static search index: built once at build time from the same data getters the
// pages use — no backend, no fake live results. Countries link to their atlas
// section anchor (they have no detail page by design).
export const GET: APIRoute = () => {
  const base = import.meta.env.BASE_URL.endsWith('/')
    ? import.meta.env.BASE_URL
    : `${import.meta.env.BASE_URL}/`;
  const entries: Array<{ title: string; sub: string; type: string; url: string; hay: string }> = [];

  // Core section pages (2026-12-20): task-oriented destinations must be findable
  // even when a visitor only knows the user-facing label (e.g. 酒窖 / 学酒).
  const staticPages: Array<[string, string, string, string[]]> = [
    ['首页', 'uWine 产品总览', '', ['首页', 'home', 'uwine', '葡萄酒知识', '行业情报']],
    ['学葡萄酒', '知识体系 · 品种 / 风土 / 酿造 / 历史 / 资料库', 'knowledge/', ['学葡萄酒', 'learn', '知识体系', '知识', 'learning']],
    ['探索产区', '世界产区地图与酒庄档案', 'atlas/', ['探索产区', 'explore', '世界产区', '地图', '酒庄']],
    ['行业情报', 'Wine Radar · 每日动态与历史归档', 'radar/', ['行业情报', 'radar', '情报', '新闻', '每日动态']],
    ['AI 侍酒师', '选酒 · 配餐 · 侍酒 · 品鉴 · 本机酒窖', 'sommelier/', ['ai 侍酒师', 'ai 诗酒师', 'sommelier', '侍酒师', '选酒', '配餐']],
    ['我的酒窖', '本机酒窖与品鉴记录（localStorage）', 'me/', ['我的酒窖', 'my wine', '酒窖', 'cellar', '个人', '收藏']],
    ['品鉴实验室', '12 变量对照实验与本地品鉴记录', 'discovery/', ['品鉴实验室', '品鉴', 'tasting lab', 'tasting', '12 变量', '对照实验']],
    ['12 变量框架', '《一杯酒的变量》方法论', 'framework/', ['12 变量', '12 variables', '变量', '方法论', 'framework']],
    ['资料库', '技能指南 · 产区教程 · 学习资源 · 参考书目', 'knowledge/library/', ['资料库', 'library', '学习资源', '参考书目', '书籍']],
    ['产业合作', '产业合作入口与边界说明', 'business/', ['产业合作', 'business', '合作', '酒庄', '商家']],
    ['开发者文档', '数据 Schema · 管线 · 部署与治理', 'docs/', ['开发者文档', 'docs', '文档', 'schema', 'api', '部署']],
    ['关于 uWine', '使命 · 方法论出处 · 命名说明', 'about/', ['关于', 'about', '方法论', '使命']],
  ];
  for (const [title, sub, path, terms] of staticPages) {
    entries.push({
      title,
      sub,
      type: '页面',
      url: `${base}${path}`,
      hay: normalizeSearchText([...terms, title, sub].join(' ')),
    });
  }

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
      hay: normalizeSearchText([
        e.name.zh,
        e.name.en ?? '',
        ...(e.name.aliases ?? []),
        ...(attrs.styles ?? []),
        terroir.climate ?? '',
        terroir.soil ?? '',
        e.id,
      ].join(' ')),
    });
  }
  for (const w of getWineries()) {
    entries.push({
      title: w.name.zh,
      sub: w.name.en ?? w.id,
      type: '酒庄',
      url: `${base}atlas/${w.id}/`,
      hay: normalizeSearchText([w.name.zh, w.name.en ?? '', ...(w.name.aliases ?? []), w.id].join(' ')),
    });
  }
  for (const v of getVariables()) {
    entries.push({
      title: v.zh,
      sub: `${v.en} · 第 ${v.chapter} 章`,
      type: '变量',
      url: `${base}framework/#v-${v.id}`,
      hay: normalizeSearchText([v.zh, v.en, v.concept, v.chapter_name ?? '', v.id].join(' ')),
    });
  }
  for (const it of getIntelItemsAll().slice(0, 300)) {
    entries.push({
      title: it.title_zh || it.title,
      sub: `${it.publisher} · ${(it.published_at ?? '').slice(0, 10)}`,
      type: '新闻',
      url: `${base}radar/news/${it.item_id}/`,
      hay: normalizeSearchText([it.title_zh ?? '', it.title, it.summary_zh ?? '', it.publisher, it.item_id].join(' ')),
    });
  }
  for (const g of getGrapes()) {
    // Hay includes origin + aroma + region names so style/origin queries (e.g. 乌拉圭,
    // 黑醋栗, 汝拉) surface the variety — all from existing curated seed data.
    const regionNames = (g.typical_regions ?? [])
      .map((rid) => {
        const r = getRegions().find((x) => x.id === rid);
        return r ? `${r.name.zh} ${r.name.en ?? ''}` : '';
      })
      .join(' ');
    entries.push({
      title: g.zh,
      sub: g.en,
      type: '葡萄品种',
      url: `${base}knowledge/grapes/${g.id}/`,
      hay: normalizeSearchText([
        g.zh,
        g.en,
        ...(g.synonyms ?? []),
        g.origin ?? '',
        ...(g.flavor?.aroma ?? []),
        regionNames,
        g.id,
      ].join(' ')),
    });
  }
  // Knowledge chapters. Body text is deliberately NOT indexed — it would make
  // every article match almost any query. Title, summary and concepts only.
  for (const a of getKnowledgeArticles()) {
    entries.push({
      title: a.title_zh,
      sub: `${a.chapter} · ${a.category === 'viticulture' ? '葡萄栽培与风土' : '酿造工艺'}`,
      type: '知识',
      url: `${base}knowledge/${a.id.toLowerCase()}/`,
      hay: normalizeSearchText([
        a.title_zh,
        a.title_en ?? '',
        a.summary ?? '',
        ...(a.key_concepts ?? []).flatMap((c) => [c.term_zh, c.term_en ?? '']),
        a.id,
        a.chapter,
      ].join(' ')),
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
      hay: normalizeSearchText([
        c.title,
        c.summary ?? '',
        ...(c.related_topics ?? []),
        c.id,
        c.slug,
      ].join(' ')),
    });
  }
  // Bilingual glossary (R33): Chinese name, English name and aliases all hit;
  // each result deep-links to the term's stable anchor on the knowledge page.
  for (const t of getGlossary()) {
    entries.push({
      title: t.zh,
      sub: `${t.en} · 术语`,
      type: '术语',
      url: `${base}knowledge/#${glossaryAnchor(t.id)}`,
      hay: `${glossarySearchHay(t)} ${normalizeSearchText(t.category)}`,
    });
  }
  // Learning notes (Zhu Bao import): titles + excerpts only; the note body is
  // deliberately not indexed for the same noise reasons as knowledge chapters.
  for (const note of listNotes()) {
    entries.push({
      title: note.title,
      sub: '学习笔记 · 主题提炼',
      type: '笔记',
      url: `${base}knowledge/notes/${note.slug}/`,
      hay: normalizeSearchText(`${note.title} ${note.excerpt} 学习笔记`),
    });
  }
  // Interactive tools worth surfacing in search.
  entries.push({
    title: 'AI 诗酒师',
    sub: '推荐 · 餐酒搭配 · 侍酒 · 品鉴 · 诗酒 · 酒窖',
    type: '工具',
    url: `${base}sommelier/`,
    hay: normalizeSearchText([
      'ai 诗酒师', 'ai 侍酒师', 'sommelier', '推荐', '配餐', '餐酒搭配', '选酒',
      '酒体', '单宁', '酸度', '侍酒', '醒酒', '品鉴', '诗酒', '酒窖', '酒标', '懂酒，更懂生活',
    ].join(' ')),
  });
  // NOTE: synthetic demo signals are deliberately excluded from search
  // (sample/production isolation; see docs/governance/content-quality.md).

  return new Response(JSON.stringify(entries), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
};