import { useMemo, useState } from 'react';
import AtlasMap from './AtlasMap';
import type { GrapeImageEntry, GrapeImages, GrapeVariety, RegionEntity } from '../lib/data';

const TIER_LABELS: Record<number, string> = {
  1: 'Tier 1 · 国际贵族品种',
  2: 'Tier 2 · 产区旗舰',
  3: 'Tier 3 · 珍稀本土瑰宝',
};

const COLOR_META: Record<string, { label: string; cls: string }> = {
  red: { label: '红', cls: 'bg-vine text-ivory' },
  white: { label: '白', cls: 'bg-sun text-ink' },
  pink: { label: '粉', cls: 'bg-terracotta/20 text-ink' },
};

const STRUCTURE_KEYS = ['acidity', 'tannin', 'body'] as const;

/** True when any structure level is explicitly recorded; missing is a gap,
 *  not a neutral level — the card says 「来源未载」 instead of inventing one. */
function hasStructure(g: GrapeVariety): boolean {
  return STRUCTURE_KEYS.some((k) => Boolean(g.flavor?.[k]));
}

function hasAroma(g: GrapeVariety): boolean {
  return (g.flavor?.aroma ?? []).some((a) => a.trim().length > 0);
}

/** A pending-review image cannot be confirmed as this variety: never show it. */
function usableImage(entry?: GrapeImageEntry): boolean {
  return Boolean(entry && entry.status !== 'pending_review');
}

type ImageState = 'cluster' | 'leaf' | 'pending' | 'none';

function imageStateOf(id: string, images: GrapeImages): ImageState {
  const entry = images[id];
  if (usableImage(entry?.cluster)) return 'cluster';
  if (usableImage(entry?.leaf)) return 'leaf';
  if (entry?.cluster?.status === 'pending_review' || entry?.leaf?.status === 'pending_review') return 'pending';
  return 'none';
}

function bodyGroup(g: GrapeVariety): string {
  const b = g.flavor?.body ?? '';
  if (!b) return 'unknown';
  if (b.includes('重')) return 'full';
  if (b.includes('轻')) return 'light';
  return 'medium';
}

export default function GrapeExplorer({
  grapes,
  regions,
  images,
  base,
}: {
  grapes: GrapeVariety[];
  regions: RegionEntity[];
  images: GrapeImages;
  base: string;
}) {
  const [query, setQuery] = useState('');
  const [color, setColor] = useState('all');
  const [tier, setTier] = useState('all');
  const [climate, setClimate] = useState('all');
  const [body, setBody] = useState('all');
  const [structure, setStructure] = useState('all');
  const [ripening, setRipening] = useState('all');
  const [regionId, setRegionId] = useState('all');
  const [imageState, setImageState] = useState('all');
  const [compareIds, setCompareIds] = useState<string[]>([]);
  const [mapGrapeId, setMapGrapeId] = useState<string | null>(null);

  // Region options derived from actual data: only regions referenced by ≥1 variety,
  // sorted by Chinese name for stable scanning.
  const regionOptions = useMemo(() => {
    const used = new Map<string, string>();
    for (const g of grapes) {
      for (const rid of g.typical_regions ?? []) {
        if (!used.has(rid)) {
          const r = regions.find((x) => x.id === rid);
          used.set(rid, r?.name?.zh || r?.name?.en || rid);
        }
      }
    }
    return [...used.entries()].sort((a, b) => a[1].localeCompare(b[1], 'zh'));
  }, [grapes, regions]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return grapes.filter((g) => {
      if (color !== 'all' && g.color !== color) return false;
      if (tier !== 'all' && String(g.tier ?? '') !== tier) return false;
      if (climate !== 'all' && g.climate_pref !== climate) return false;
      if (body !== 'all' && bodyGroup(g) !== body) return false;
      if (structure === 'recorded' && !hasStructure(g)) return false;
      if (structure === 'gap' && hasStructure(g)) return false;
      if (ripening !== 'all') {
        const r = g.phenology?.ripening ?? '';
        if (ripening === 'early' && !r.includes('早')) return false;
        if (ripening === 'late' && !r.includes('晚')) return false;
        if (ripening === 'mid' && r.includes('早') && r.includes('晚')) return false;
      }
      if (regionId !== 'all' && !(g.typical_regions ?? []).includes(regionId)) return false;
      if (imageState === 'pending') {
        // "Pending" means at least one image needs review, even when another
        // image of the same variety is already usable.
        const e = images[g.id];
        if (e?.cluster?.status !== 'pending_review' && e?.leaf?.status !== 'pending_review') return false;
      } else if (imageState !== 'all' && imageStateOf(g.id, images) !== imageState) return false;
      if (q) {
        const regionNames = (g.typical_regions ?? [])
          .map((rid) => regions.find((x) => x.id === rid)?.name?.zh ?? '')
          .join(' ');
        const hay = [g.zh, g.en, ...(g.synonyms ?? []), ...(g.flavor?.aroma ?? []), g.origin ?? '', regionNames]
          .join(' ')
          .toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }, [grapes, regions, images, query, color, tier, climate, body, structure, ripening, regionId, imageState]);

  const compareGrapes = grapes.filter((g) => compareIds.includes(g.id));
  const mapGrape = grapes.find((g) => g.id === mapGrapeId) ?? null;
  const mapRegions = useMemo(() => {
    if (!mapGrape) return regions;
    const ids = new Set(mapGrape.typical_regions ?? []);
    return regions.filter((r) => ids.has(r.id));
  }, [mapGrape, regions]);

  function toggleCompare(id: string) {
    setCompareIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev.slice(-3), id],
    );
  }

  const selectCls =
    'rounded border border-sun bg-white/90 px-2 py-1.5 text-sm text-ink focus:border-vine-dark focus:outline-none';

  return (
    <div>
      {/* Filter & search bar */}
      <div className="flex flex-wrap items-end gap-3 rounded-lg border border-sun bg-parchment p-4" role="group" aria-label="品种筛选器">
        <label className="text-sm">
          <span className="mb-1 block font-semibold text-ink">搜索</span>
          <input
            className={selectCls}
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="品种名/别名/香气，如 雷司令"
            aria-label="搜索葡萄品种"
          />
        </label>
        <label className="text-sm">
          <span className="mb-1 block font-semibold text-ink">颜色</span>
          <select className={selectCls} value={color} onChange={(e) => setColor(e.target.value)}>
            <option value="all">全部颜色</option>
            <option value="red">红葡萄 Noir</option>
            <option value="white">白葡萄 Blanc</option>
            <option value="pink">粉葡萄 Roseé</option>
          </select>
        </label>
        <label className="text-sm">
          <span className="mb-1 block font-semibold text-ink">国际分级</span>
          <select className={selectCls} value={tier} onChange={(e) => setTier(e.target.value)}>
            <option value="all">全部分级</option>
            <option value="1">Tier 1 国际贵族品种</option>
            <option value="2">Tier 2 产区旗舰品种</option>
            <option value="3">Tier 3 珍稀本土品种</option>
          </select>
        </label>
        <label className="text-sm">
          <span className="mb-1 block font-semibold text-ink">气候偏好</span>
          <select className={selectCls} value={climate} onChange={(e) => setClimate(e.target.value)}>
            <option value="all">全部气候</option>
            <option value="cool">凉爽 Cool</option>
            <option value="moderate">温和 Moderate</option>
            <option value="warm">炎热 Warm</option>
          </select>
        </label>
        <label className="text-sm">
          <span className="mb-1 block font-semibold text-ink">酒体</span>
          <select className={selectCls} value={body} onChange={(e) => setBody(e.target.value)}>
            <option value="all">全部酒体</option>
            <option value="light">轻盈</option>
            <option value="medium">中等</option>
            <option value="full">饱满</option>
            <option value="unknown">来源未载</option>
          </select>
        </label>
        <label className="text-sm">
          <span className="mb-1 block font-semibold text-ink">结构档案</span>
          <select className={selectCls} value={structure} onChange={(e) => setStructure(e.target.value)}>
            <option value="all">全部档案</option>
            <option value="recorded">已载结构等级</option>
            <option value="gap">结构来源未载</option>
          </select>
        </label>
        <label className="text-sm">
          <span className="mb-1 block font-semibold text-ink">成熟期</span>
          <select className={selectCls} value={ripening} onChange={(e) => setRipening(e.target.value)}>
            <option value="all">全部成熟期</option>
            <option value="early">早熟型</option>
            <option value="mid">中熟型</option>
            <option value="late">晚熟型</option>
          </select>
        </label>
        <label className="text-sm">
          <span className="mb-1 block font-semibold text-ink">图片档案</span>
          <select className={selectCls} value={imageState} onChange={(e) => setImageState(e.target.value)}>
            <option value="all">全部图片状态</option>
            <option value="cluster">有果串图</option>
            <option value="leaf">仅有叶片图</option>
            <option value="pending">图片待复核</option>
            <option value="none">尚无已核图片</option>
          </select>
        </label>
        <label className="text-sm">
          <span className="mb-1 block font-semibold text-ink">产区</span>
          <select className={selectCls} value={regionId} onChange={(e) => setRegionId(e.target.value)}>
            <option value="all">全部产区</option>
            {regionOptions.map(([rid, name]) => (
              <option key={rid} value={rid}>{name}</option>
            ))}
          </select>
        </label>
        <span className="ml-auto text-sm text-ink/78">显示 {filtered.length} / {grapes.length}（结构已载 {grapes.filter(hasStructure).length}）</span>
      </div>

      {/* Cards */}
      <div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {filtered.map((g) => {
          const state = imageStateOf(g.id, images);
          const imgKind: 'cluster' | 'leaf' | null =
            usableImage(images[g.id]?.cluster) ? 'cluster' : usableImage(images[g.id]?.leaf) ? 'leaf' : null;
          const img = imgKind ? images[g.id]?.[imgKind] : undefined;
          const inCompare = compareIds.includes(g.id);
          return (
            <article key={g.id} className="overflow-hidden rounded-lg border border-sun bg-white/70">
              {img ? (
                <figure>
                  <img
                    src={img.webp_url ? `${base}${img.webp_url.replace(/^\//, '')}` : img.local_url ? `${base}${img.local_url.replace(/^\//, '')}` : img.thumb_url}
                    alt={`${g.zh}${imgKind === 'leaf' ? '叶片' : '果串'}`}
                    loading="lazy"
                    decoding="async"
                    width={img.width}
                    height={img.height}
                    className="h-36 w-full object-cover"
                  />
                  <figcaption className="px-2 pt-1 text-[10px] text-ink/72">
                    图片：{img.credit} · {img.license}
                  </figcaption>
                </figure>
              ) : (
                <div className="flex h-36 flex-col items-center justify-center gap-1 border-b border-dashed border-sun bg-parchment/40 px-3 text-center" aria-label={`${g.zh}尚无已核图片`}>
                  <svg width="34" height="34" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" className="text-ink/72">
                    <path d="M24 20c-5-4-12-4-16 0 4 4 11 4 16 0Z" />
                    <path d="M24 20c5-4 12-4 16 0-4 4-11 4-16 0Z" />
                    <path d="M24 20v16M24 26l-5 4M24 31l5 4" opacity=".6" />
                  </svg>
                  <span className="text-[11px] font-semibold text-ink/75">
                    {state === 'pending' ? '图片待复核' : '尚无已核图片'}
                  </span>
                  <span className="text-[10px] text-ink/72">不用通用图代替</span>
                </div>
              )}
              <div className="p-4">
                <div className="flex items-center justify-between gap-2">
                  <span className={`rounded-full px-2 py-0.5 text-[11px] font-bold ${COLOR_META[g.color]?.cls ?? COLOR_META.white.cls}`}>
                    {COLOR_META[g.color]?.label ?? '白'}
                  </span>
                  {g.tier && <span className="text-[11px] font-semibold text-vine-dark">{TIER_LABELS[g.tier]}</span>}
                </div>
                <h3 className="mt-2 font-display text-xl font-bold text-ink">
                  <a className="underline-offset-4 hover:text-vine-dark hover:underline" href={`${base}knowledge/grapes/${g.id}/`}>{g.zh}</a>
                </h3>
                <p className="text-sm text-ink/75">{g.en}</p>
                <p className="mt-2 text-sm text-ink/75">
                  酸度 {g.flavor?.acidity ?? '来源未载'} · 单宁 {g.flavor?.tannin ?? '来源未载'} · 酒体 {g.flavor?.body ?? '来源未载'}
                </p>
                {(!hasStructure(g) || !hasAroma(g)) && (
                  <p className="mt-1 flex flex-wrap gap-1.5 text-[11px] text-ink/72">
                    {!hasStructure(g) && <span className="rounded bg-sun/30 px-1.5 py-0.5 font-semibold">缺口：结构等级未载</span>}
                    {!hasAroma(g) && <span className="rounded bg-sun/30 px-1.5 py-0.5 font-semibold">缺口：香气描述未载</span>}
                  </p>
                )}
                <div className="mt-3 flex flex-wrap gap-2 text-xs">
                  <a
                    className="rounded border border-vine-dark px-2 py-1 font-semibold text-vine-dark hover:bg-vine hover:text-ivory"
                    href={`${base}knowledge/grapes/${g.id}/`}
                  >
                    深度档案 →
                  </a>
                  <button
                    type="button"
                    onClick={() => setMapGrapeId(mapGrapeId === g.id ? null : g.id)}
                    aria-pressed={mapGrapeId === g.id}
                    className={`rounded border px-2 py-1 font-semibold ${mapGrapeId === g.id ? 'border-vine-dark bg-vine-dark text-ivory' : 'border-sun text-ink/75 hover:border-vine-dark hover:text-vine-dark'}`}
                  >
                    分布地图
                  </button>
                  <label className="flex cursor-pointer items-center gap-1 rounded border border-sun px-2 py-1 font-semibold text-ink/75 hover:border-vine-dark">
                    <input type="checkbox" checked={inCompare} onChange={() => toggleCompare(g.id)} aria-label={`加入对比：${g.zh}`} />
                    对比{inCompare ? ` (${compareIds.indexOf(g.id) + 1})` : ''}
                  </label>
                </div>
              </div>
            </article>
          );
        })}
      </div>
      {filtered.length === 0 && (
        <p className="mt-4 rounded border border-sun bg-white/60 p-4 text-sm text-ink/80">没有符合全部条件的品种，放宽任一筛选试试。</p>
      )}

      {/* Comparison matrix */}
      {compareGrapes.length >= 2 && (
        <section className="mt-8" aria-labelledby="compare-heading">
          <h3 id="compare-heading" className="font-display text-xl font-bold text-ink">
            横向对比（{compareGrapes.length} 个品种）
          </h3>
          <div className="mt-3 overflow-x-auto">
            <table className="w-full min-w-[720px] border-collapse text-left text-sm">
              <thead>
                <tr className="border-b-2 border-vine-dark text-vine-dark">
                  <th className="py-2 pr-4">维度</th>
                  {compareGrapes.map((g) => (
                    <th key={g.id} className="py-2 pr-4">{g.zh}<span className="block text-xs font-normal text-ink/75">{g.en}</span></th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-sun/60">
                {(
                  [
                    ['分级', (g: GrapeVariety) => (g.tier ? TIER_LABELS[g.tier] : '—')],
                    ['果皮/果实', (g: GrapeVariety) => g.traits?.berry ?? '—'],
                    ['酸度', (g: GrapeVariety) => g.flavor?.acidity ?? '来源未载'],
                    ['单宁（触感）', (g: GrapeVariety) => g.flavor?.tannin ?? '来源未载'],
                    ['酒体', (g: GrapeVariety) => g.flavor?.body ?? '来源未载'],
                    ['典型香气', (g: GrapeVariety) => (g.flavor?.aroma ?? []).join('、') || '来源未载'],
                    ['适饮温度', (g: GrapeVariety) => g.serving_temp ?? '—'],
                    ['陈年潜力(0-10)', (g: GrapeVariety) => (g.sensory?.aging ?? '—').toString()],
                  ] as const
                ).map(([label, fn]) => (
                  <tr key={label}>
                    <td className="py-2 pr-4 font-bold whitespace-nowrap">{label}</td>
                    {compareGrapes.map((g) => (
                      <td key={g.id} className="py-2 pr-4 text-ink/85">{fn(g)}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* Distribution map */}
      <section className="mt-10" aria-labelledby="grape-map-heading">
        <h3 id="grape-map-heading" className="font-display text-xl font-bold text-ink">
          全球种植分布 {mapGrape ? `— ${mapGrape.zh}（${mapGrape.en}）典型产区` : '总览（全部产区）'}
        </h3>
        <p className="mt-1 text-sm text-ink/80">
          {mapGrape
            ? '已按该品种典型产区收窄地图（示意色块仍为近似轮廓，非法定边界）；点击色块进入产区档案。再次点击卡片上的「分布地图」可恢复总览。'
            : '点击任意品种卡的「分布地图」，即可在此高亮它的全球核心产区。'}
        </p>
        <div className="mt-3">
          <AtlasMap key={mapGrape?.id ?? 'all'} regions={mapRegions} focusId={mapGrape?.typical_regions?.[0]} />
        </div>
      </section>
    </div>
  );
}
