import { useEffect, useRef, useState } from 'react';
// MapLibre's own stylesheet is required for marker/control positioning (without
// it markers are laid out in normal flow below the canvas). Imported with the
// island so every page that mounts the map gets it.
import 'maplibre-gl/dist/maplibre-gl.css';
import type { RegionEntity } from '../lib/data';

// MapLibre is imported dynamically inside the effect (not at module top level):
// the 302 KB-gzip engine + 148 KB worker only download when the map container
// is actually near the viewport AND the user has not opted for the lightweight
// view. On slow mobile networks this is the difference between a ~1s placeholder
// and a ~20s blank wait (measured with Slow-4G throttling).

function esc(s: string): string {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function normalizeBase(base: string): string {
  return base.endsWith('/') ? base : base + '/';
}

/** Build a route that works under the GitHub Pages sub-path (/uWine/). */
function entityUrl(base: string, e: RegionEntity): string {
  const root = normalizeBase(base);
  return e.entity_type === 'country'
    ? `${root}atlas/country/${encodeURIComponent(e.id)}/`
    : `${root}atlas/${encodeURIComponent(e.id)}/`;
}

/** Compact popup for the index page: name + link only. Rich data (grapes,
 * terroir) is NOT shipped to the island — it lives in the page's own tables
 * below the map. Detail pages get the full popup via `rich`. */
function popupHtml(r: RegionEntity, rich: boolean, base: string): string {
  const a = r.attributes ?? {};
  const url = entityUrl(base, r);
  if (!rich) {
    return [
      `<strong>${esc(r.name.zh)}</strong>`,
      `<br/><a href="${esc(url)}" style="color:#243C32;font-weight:600">查看详情 →</a>`,
    ].join('');
  }
  const grapes = (a.grapes ?? []).map((g) => g.zh).join('、');
  const climate = a.terroir?.climate ?? '';
  return [
    `<strong>${esc(r.name.zh)}</strong> <span style="color:#666">${esc(r.name.en ?? '')}</span>`,
    grapes ? `<br/>主要品种：${esc(grapes)}` : '',
    climate ? `<br/><span style="color:#444">${esc(climate)}</span>` : '',
    `<br/><small>状态：${esc(r.verification_status)} · 中心点来源：${esc(a.centroid_source ?? '—')}</small>`,
    `<br/><small style="color:#243C32">面状范围为示意轮廓，非官方/法定边界</small>`,
    `<br/><a href="${esc(url)}" style="color:#243C32;font-weight:600">查看${esc(r.name.zh)}详情 →</a>`,
  ].join('');
}

function wineryPopupHtml(w: RegionEntity, base: string): string {
  const grapes = (w.attributes?.grapes ?? []).map((g) => g.zh).join('、');
  return [
    `<strong>${esc(w.name.zh)}</strong> <span style="color:#666">${esc(w.name.en ?? '')}</span>`,
    grapes ? `<br/>产区常见品种：${esc(grapes)}` : '',
    `<br/><small>状态：${esc(w.verification_status)} · 县级近似位置，待酒庄官方资料核验</small>`,
    `<br/><a href="${esc(entityUrl(base, w))}" style="color:#243C32;font-weight:600">查看${esc(w.name.zh)}详情 →</a>`,
  ].join('');
}

type LevelMode = 'auto' | 'country' | 'macro' | 'all';

interface MarkerRec {
  el: HTMLElement;
  id: string;
  kind: string; // country | region | appellation | winery
  size?: string; // S | M | L for regions
}

/**
 * Hierarchical ("分级展开") visibility:
 *  - world view (z < ~2.4): country labels only
 *  - zoom in: large regions appear, then medium, then small,
 *    then appellations, then wineries — never all 68 buttons at once.
 * Manual modes override the zoom rules (except the focused entity,
 * which is always shown on detail pages).
 */
function isVisible(rec: MarkerRec, zoom: number, mode: LevelMode, focusId?: string): boolean {
  if (focusId && rec.id === focusId) return true;
  if (mode === 'country') return rec.kind === 'country';
  if (mode === 'macro') return rec.kind === 'region';
  if (mode === 'all') return true;
  // auto
  switch (rec.kind) {
    case 'country':
      return zoom < 3.2;
    case 'region':
      if (rec.size === 'L') return zoom >= 2.4;
      if (rec.size === 'S') return zoom >= 4.4;
      return zoom >= 3.4; // M or unknown
    case 'appellation':
      return zoom >= 5.0;
    case 'winery':
      return zoom >= 5.4;
    default:
      return true;
  }
}

// Polygon grades mirror the label rules (layer minzoom + manual-mode visibility).
const GRADES: { key: string; minzoom: number; kind: string; size?: string }[] = [
  { key: 'L', minzoom: 2.2, kind: 'region', size: 'L' },
  { key: 'M', minzoom: 3.2, kind: 'region', size: 'M' },
  { key: 'S', minzoom: 4.2, kind: 'region', size: 'S' },
  { key: 'appellation', minzoom: 4.8, kind: 'appellation' },
];

const MODE_BUTTONS: { key: LevelMode; label: string; hint: string }[] = [
  { key: 'auto', label: '自动分级', hint: '按缩放展开：国家 → 大区 → 子产区/酒庄' },
  { key: 'country', label: '国家', hint: '只看国家' },
  { key: 'macro', label: '大区', hint: '只看大区产区' },
  { key: 'all', label: '全部标签', hint: '全部显示（放大后更清晰）' },
];

/** Inline style (no external style JSON / glyphs dependency):
 * if remote raster tiles are blocked, the map still renders polygons,
 * labels (HTML markers) and popups on the background colour. */
function inlineStyle(): import('maplibre-gl').StyleSpecification {
  return {
    version: 8,
    sources: {
      osm: {
        type: 'raster',
        tiles: ['https://tile.openstreetmap.org/{z}/{x}/{y}.png'],
        tileSize: 256,
        attribution: '© OpenStreetMap contributors',
      },
    },
    layers: [
      { id: 'bg', type: 'background', paint: { 'background-color': '#EAE4D7' } },
      { id: 'osm', type: 'raster', source: 'osm' },
    ],
  };
}

export default function AtlasMap({
  regions,
  wineries = [],
  countries = [],
  focusId,
  richPopups = false,
  base = '/',
}: {
  regions: RegionEntity[];
  wineries?: RegionEntity[];
  countries?: RegionEntity[];
  focusId?: string;
  /** Detail pages pass true: popups carry grapes/terroir. Index page keeps
   * popups minimal so it does not need that data in the island payload. */
  richPopups?: boolean;
  /** Site base path (e.g. /uWine/) so popups and the no-map fallback keep
   * working when the island renders on a nested detail route. */
  base?: string;
}) {
  const root = normalizeBase(base);
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<import('maplibre-gl').Map | null>(null);
  const markersRef = useRef<MarkerRec[]>([]);
  const [levelMode, setLevelMode] = useState<LevelMode>('auto');
  const modeRef = useRef<LevelMode>('auto');
  // 'loading' until the engine chunk arrives; 'error' if it or WebGL fails —
  // the placeholder below then offers the plain list instead of a dead box.
  const [engineState, setEngineState] = useState<'idle' | 'loading' | 'ready' | 'error'>('idle');
  const [liteMode, setLiteMode] = useState(false);
  // Shown when the user hits retry while the browser is still offline.
  const [retryNote, setRetryNote] = useState('');

  function applyVisibility(map: import('maplibre-gl').Map) {
    const zoom = map.getZoom();
    const mode = modeRef.current;
    for (const rec of markersRef.current) {
      rec.el.style.display = isVisible(rec, zoom, mode, focusId) ? '' : 'none';
    }
    // polygon layer visibility by manual mode (auto relies on layer minzoom)
    for (const g of GRADES) {
      const visible =
        mode === 'country' ? false : mode === 'macro' ? g.kind === 'region' : true;
      for (const prefix of ['fill', 'line']) {
        const layerId = `uwine-${prefix}-${g.key}`;
        if (map.getLayer(layerId)) {
          map.setLayoutProperty(layerId, 'visibility', visible ? 'visible' : 'none');
        }
      }
    }
  }

  function changeMode(mode: LevelMode) {
    modeRef.current = mode;
    setLevelMode(mode);
    if (mapRef.current) applyVisibility(mapRef.current);
  }

  useEffect(() => {
    if (!containerRef.current) return;
    if (liteMode) return; // placeholder mode: nothing to tear down

    let cancelled = false;
    let map: import('maplibre-gl').Map | null = null;
    let loadTimer: number | undefined;
    const fail = () => {
      if (cancelled) return;
      // Stop any in-flight import/constructor continuation. The retry button
      // reloads the page because the browser keeps a rejected dynamic import
      // cached for the lifetime of the document (re-import would fail at once).
      cancelled = true;
      if (loadTimer !== undefined) window.clearTimeout(loadTimer);
      loadTimer = undefined;
      if (map) {
        try { map.remove(); } catch { /* already gone */ }
        map = null;
      }
      mapRef.current = null;
      markersRef.current = [];
      setEngineState('error');
    };
    markersRef.current = [];
    setEngineState('loading');
    // If the engine import / worker / WebGL never reaches `load`, show the
    // lightweight list instead of leaving an endless spinner.
    loadTimer = window.setTimeout(fail, 12000);

    // Dynamic import: engine + worker download only now (viewport reached,
    // user did not choose lite mode). On slow networks the placeholder is
    // already visible, so this never blocks the page.
    (async () => {
      let maplibregl: typeof import('maplibre-gl');
      let workerUrl = '';
      try {
        const [ml, worker] = await Promise.all([
          import('maplibre-gl'),
          import('maplibre-gl/dist/maplibre-gl-worker.mjs?url') as Promise<{ default: string }>,
        ]);
        maplibregl = ml;
        workerUrl = worker.default ?? '';
      } catch {
        fail();
        return;
      }
      if (cancelled || !containerRef.current) return;

      // CRITICAL: without registering the bundled worker, MapLibre falls back
      // to a default worker URL that 404s in this Astro/Vite build. GeoJSON
      // sources are processed in the worker, so every polygon layer silently
      // never renders (raster tiles + HTML markers still show, which made the
      // map look "points only").
      if (workerUrl) maplibregl.setWorkerUrl(workerUrl);

      try {
        map = new maplibregl.Map({
          container: containerRef.current,
          style: inlineStyle(),
          center: [12, 24],
          zoom: 1.25,
          // Mobile ergonomics: no rotation (two-finger twist is accidental on
          // phones), touch-oriented defaults, and bounds that keep the wine
          // world on screen instead of letting users drag into the void.
          dragRotate: false,
          touchZoomRotate: true,
          maxBounds: [
            [-180, -75],
            [180, 80],
          ],
          // Compact attribution (R3): full credits on tap instead of clipping at the edge.
          attributionControl: { compact: true },
        });
      } catch {
        fail();
        return;
      }
      if (cancelled) { map.remove(); return; }
      mapRef.current = map;
      map.addControl(new maplibregl.NavigationControl(), 'top-right');

      const features = regions
        .filter((r) => r.attributes?.schematic_extent?.polygon && r.attributes?.centroid)
        .map((r) => ({
          type: 'Feature' as const,
          properties: {
            id: r.id,
            kind: r.entity_type,
            size: r.attributes?.size_class || 'M',
          },
          geometry: {
            type: 'Polygon' as const,
            coordinates: [r.attributes!.schematic_extent!.polygon!],
          },
        }));
      const byId = new Map(regions.map((r) => [r.id, r]));

      function openPopup(region: RegionEntity) {
        const center = region.attributes?.centroid;
        if (!center || !map) return;
        new maplibregl.Popup({ offset: 14, maxWidth: '320px' })
          .setLngLat(center)
          .setHTML(popupHtml(region, richPopups, root))
          .addTo(map);
      }

      map.on('load', () => {
        if (!map || cancelled) return;
        if (loadTimer !== undefined) window.clearTimeout(loadTimer);
        loadTimer = undefined;
        map.addSource('uwine-regions', {
          type: 'geojson',
          data: { type: 'FeatureCollection', features },
        });
        for (const g of GRADES) {
          const filter: import('maplibre-gl').ExpressionSpecification =
            g.size !== undefined
              ? (['all', ['==', ['get', 'kind'], g.kind], ['==', ['get', 'size'], g.size]] as import('maplibre-gl').ExpressionSpecification)
              : (['==', ['get', 'kind'], g.kind] as import('maplibre-gl').ExpressionSpecification);
          map.addLayer({
            id: `uwine-fill-${g.key}`,
            type: 'fill',
            source: 'uwine-regions',
            minzoom: g.minzoom,
            filter,
            paint: { 'fill-color': '#3F6653', 'fill-opacity': 0.32 },
          });
          map.addLayer({
            id: `uwine-line-${g.key}`,
            type: 'line',
            source: 'uwine-regions',
            minzoom: g.minzoom,
            filter,
            paint: {
              'line-color': '#243C32',
              'line-width': 2,
              'line-dasharray': [3, 2],
              'line-opacity': 1,
            },
          });
        }

        // Country labels (top level of the hierarchy; click to expand)
        for (const country of countries) {
          const c = country.attributes?.centroid;
          if (!c) continue;
          const el = document.createElement('button');
          el.type = 'button';
          el.textContent = country.name.zh;
          el.setAttribute('aria-label', `展开${country.name.zh}产区`);
          el.style.cssText =
            'background:rgba(36,60,50,.95);border:1px solid rgba(244,240,231,.7);color:#F4F0E7;' +
            'font-size:12px;font-weight:700;line-height:1;padding:6px 11px;border-radius:9999px;cursor:pointer;white-space:nowrap;letter-spacing:.05em';
          el.addEventListener('click', (ev) => {
            ev.stopPropagation();
            if (!map) return;
            new maplibregl.Popup({ offset: 14, maxWidth: '280px' })
              .setLngLat(c)
              .setHTML(
                `<strong>${esc(country.name.zh)}</strong> <span style="color:#666">${esc(country.name.en ?? '')}</span>` +
                  `<br/><small>放大后展开该国大产区；下方档案按国家分组。</small>` +
                  `<br/><a href="${esc(root)}atlas/#country-${esc(country.id)}" style="color:#243C32;font-weight:600">查看${esc(country.name.zh)}产区档案 ↓</a>`,
              )
              .addTo(map);
            map.flyTo({ center: c, zoom: 3.6 });
          });
          // Manual pixel offsets declutter the dense European country cluster.
          const offsets: Record<string, [number, number]> = {
            'country-portugal': [-16, 12],
            'country-spain': [16, 14],
            'country-france': [-4, -14],
            'country-germany': [12, -12],
            'country-austria': [16, -4],
            'country-italy': [8, 14],
            'country-greece': [12, 8],
          };
          new maplibregl.Marker({ element: el, anchor: 'center', offset: offsets[country.id] ?? [0, 0] })
            .setLngLat(c)
            .addTo(map);
          markersRef.current.push({ el, id: country.id, kind: 'country' });
        }

        // Region / appellation label markers (no glyph/font dependency)
        for (const region of regions) {
          const c = region.attributes?.centroid;
          if (!c) continue;
          const el = document.createElement('button');
          el.type = 'button';
          el.textContent = region.name.zh;
          el.setAttribute('aria-label', `查看${region.name.zh}资料`);
          el.style.cssText =
            'background:rgba(252,249,242,.9);border:1px solid rgba(63,102,83,.55);color:#23322C;' +
            'font-size:11px;font-weight:600;line-height:1;padding:4px 7px;border-radius:9999px;cursor:pointer;white-space:nowrap';
          el.addEventListener('click', (ev) => {
            ev.stopPropagation();
            openPopup(region);
            if (map) map.flyTo({ center: c, zoom: Math.max(map.getZoom(), 4.5) });
          });
          new maplibregl.Marker({ element: el, anchor: 'center' }).setLngLat(c).addTo(map);
          markersRef.current.push({ el, id: region.id, kind: region.entity_type, size: region.attributes?.size_class });
        }

        // Winery sample markers (gold dots + labels, deepest level)
        for (const winery of wineries) {
          const c = winery.attributes?.centroid;
          if (!c) continue;
          const wrap = document.createElement('div');
          wrap.style.cssText = 'display:flex;flex-direction:column;align-items:center;gap:2px';
          const dot = document.createElement('button');
          dot.type = 'button';
          dot.setAttribute('aria-label', `查看${winery.name.zh}资料`);
          dot.style.cssText =
            'width:14px;height:14px;border-radius:9999px;border:2px solid #23322C;background:#B69B64;cursor:pointer;box-shadow:0 1px 4px rgba(0,0,0,.35);padding:0';
          const label = document.createElement('span');
          label.textContent = winery.name.zh;
          label.style.cssText =
            'background:rgba(252,249,242,.92);border:1px solid rgba(63,102,83,.6);color:#243C32;' +
            'font-size:10px;font-weight:600;line-height:1;padding:2px 5px;border-radius:9999px;white-space:nowrap';
          dot.addEventListener('click', () => {
            if (!map) return;
            new maplibregl.Popup({ offset: 14, maxWidth: '300px' })
              .setLngLat(c)
              .setHTML(wineryPopupHtml(winery, root))
              .addTo(map);
          });
          wrap.append(dot, label);
          new maplibregl.Marker({ element: wrap, anchor: 'center' }).setLngLat(c).addTo(map);
          markersRef.current.push({ el: wrap, id: winery.id, kind: 'winery' });
        }

        for (const g of GRADES) {
          const layerId = `uwine-fill-${g.key}`;
          map.on('click', layerId, (e) => {
            const feat = e.features?.[0];
            const region = feat?.properties?.id ? byId.get(String(feat.properties.id)) : undefined;
            if (!region || !map) return;
            openPopup(region);
            const center = region.attributes?.centroid;
            if (center) map.flyTo({ center, zoom: Math.max(map.getZoom(), 4.5) });
          });
          map.on('mouseenter', layerId, () => {
            if (map) map.getCanvas().style.cursor = 'pointer';
          });
          map.on('mouseleave', layerId, () => {
            if (map) map.getCanvas().style.cursor = '';
          });
        }

        map.on('zoomend', () => { if (map) applyVisibility(map); });
        applyVisibility(map);

        // Detail-page mode: single region -> fly to it so the schematic
        // extent is actually visible (world view would shrink it to pixels).
        if (regions.length === 1 && !focusId) {
          const c = regions[0].attributes?.centroid;
          if (c) map.flyTo({ center: c, zoom: 5.5, duration: 0 });
        } else if (focusId) {
          const focused = [...regions, ...wineries, ...countries].find((e) => e.id === focusId);
          const c = focused?.attributes?.centroid;
          if (c) map.flyTo({ center: c, zoom: 5.5, duration: 0 });
        }
        setEngineState('ready');
      });
    })();

    return () => {
      cancelled = true;
      if (loadTimer !== undefined) window.clearTimeout(loadTimer);
      markersRef.current = [];
      mapRef.current = null;
      if (map) map.remove();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [regions, wineries, countries, focusId, richPopups, liteMode, base]);

  // Lightweight fallback: pure list, zero JS engine. Shown when the user opts
  // out (slow connection / data saving) or when the engine failed to load
  // (offline, blocked chunk, no WebGL, or the 12s load watchdog fired).
  if (liteMode || engineState === 'error') {
    const allById = new Map<string, RegionEntity>([...countries, ...regions].map((e) => [e.id, e]));
    const groups = new Map<string, { id: string; label: string; items: RegionEntity[] }>();
    for (const r of regions) {
      const key = r.parent_ids[0] ?? 'other';
      if (!groups.has(key)) {
        groups.set(key, { id: key, label: allById.get(key)?.name.zh ?? '其他产区', items: [] });
      }
      groups.get(key)!.items.push(r);
    }
    const orderedGroups = [...groups.values()].sort((a, b) =>
      a.label.localeCompare(b.label, 'zh-Hans-CN'),
    );
    const statusLabel = (s: string) => (s === 'verified' ? '已核验' : '待复核');
    return (
      <div>
        {engineState === 'error' && (
          <p className="mb-3 rounded-lg border border-danger/40 bg-danger/5 p-3 text-sm text-ink" role="alert">
            地图引擎加载失败（离线、网络问题或浏览器不支持 WebGL）。已自动切换为轻量列表，全部产区与酒庄仍可点击浏览。
          </p>
        )}
        {liteMode && engineState !== 'error' && (
          <p className="mb-3 text-xs text-ink/78" role="status">
            已启用轻量模式：不下载地图引擎，直接用列表浏览。
          </p>
        )}
        <ul className="grid gap-3 sm:grid-cols-2" aria-label="产区列表（轻量模式）">
          {orderedGroups.map((g) => (
            <li key={g.id}>
              <p className="text-xs font-semibold text-vine-dark">
                {g.label}（{g.items.length}）
              </p>
              <ul className="mt-1.5 space-y-1.5">
                {g.items.map((r) => (
                  <li key={r.id}>
                    <a
                      href={entityUrl(root, r)}
                      className="block rounded-lg border border-sun bg-white/70 p-2.5 hover:border-vine-dark"
                    >
                      <span className="font-display font-bold text-ink">{r.name.zh}</span>{' '}
                      <span className="text-xs text-ink/75">{r.name.en}</span>
                      <span className="mt-0.5 block text-xs text-ink/72">
                        {r.entity_type === 'appellation' ? '法定产区' : '大区'} · {statusLabel(r.verification_status)}
                      </span>
                    </a>
                  </li>
                ))}
              </ul>
            </li>
          ))}
        </ul>
        {wineries.length > 0 && (
          <section className="mt-4" aria-label="酒庄列表（轻量模式）">
            <h3 className="text-xs font-semibold text-vine-dark">酒庄样板（{wineries.length}）</h3>
            <ul className="mt-2 flex flex-wrap gap-2">
              {wineries.map((w) => (
                <li key={w.id}>
                  <a
                    href={entityUrl(root, w)}
                    className="inline-block rounded-full border border-sun bg-white/70 px-3 py-1 text-xs font-semibold text-ink hover:border-vine-dark hover:text-vine-dark"
                  >
                    {w.name.zh}
                  </a>
                </li>
              ))}
            </ul>
          </section>
        )}
        <div className="mt-3 flex flex-wrap gap-2">
          {engineState === 'error' ? (
            <button
              type="button"
              onClick={() => {
                if (typeof navigator !== 'undefined' && navigator.onLine === false) {
                  setRetryNote('当前仍处于离线状态，请联网后再重试。');
                  return;
                }
                window.location.reload();
              }}
              className="rounded-full border border-vine-dark/40 bg-white/80 px-4 py-1.5 text-xs font-semibold text-vine-dark hover:bg-vine/10"
            >
              重试加载地图
            </button>
          ) : (
            <button
              type="button"
              onClick={() => setLiteMode(false)}
              className="rounded-full border border-vine-dark/40 bg-white/80 px-4 py-1.5 text-xs font-semibold text-vine-dark hover:bg-vine/10"
            >
              加载地图引擎
            </button>
          )}
          {retryNote && (
            <span role="status" className="text-xs text-ink/78">
              {retryNote}
            </span>
          )}
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-2 flex flex-wrap items-center gap-2" role="group" aria-label="地图层级">
        {MODE_BUTTONS.map((b) => (
          <button
            key={b.key}
            type="button"
            aria-pressed={levelMode === b.key}
            title={b.hint}
            onClick={() => changeMode(b.key)}
            className={`rounded-full px-3 py-1 text-xs font-semibold transition ${
              levelMode === b.key
                ? 'bg-vine-dark text-ivory'
                : 'border border-vine-dark/40 bg-white/80 text-vine-dark hover:bg-vine/10'
            }`}
          >
            {b.label}
          </button>
        ))}
        <button
          type="button"
          onClick={() => setLiteMode(true)}
          title="不加载地图引擎，直接用列表浏览（省流量）"
          className="rounded-full border border-vine-dark/40 bg-white/80 px-3 py-1 text-xs font-semibold text-vine-dark hover:bg-vine/10"
        >
          轻量模式
        </button>
        <span className="text-xs text-ink/78">
          {MODE_BUTTONS.find((b) => b.key === levelMode)?.hint}；也可直接滚动放大展开
        </span>
      </div>
      <div className="relative">
        <div
          ref={containerRef}
          className="h-[380px] w-full overflow-hidden rounded-lg border border-sun shadow-sm sm:h-[520px] [&_button:focus-visible]:outline [&_button:focus-visible]:outline-2 [&_button:focus-visible]:outline-offset-2 [&_button:focus-visible]:outline-vine-dark"
          role="group"
          aria-label="世界葡萄酒产区示意图：分级显示国家、大区、子产区与酒庄。标签为按钮，可用 Tab 键遍历、Enter 查看详情；也可直接滚动缩放展开层级。"
        />
        {engineState !== 'ready' && (
          <div
            className="absolute inset-0 flex flex-col items-center justify-center gap-3 rounded-lg border border-sun bg-parchment"
            role="status"
            aria-live="polite"
          >
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" className="animate-spin text-vine-dark motion-reduce:animate-none" aria-hidden="true">
              <path d="M21 12a9 9 0 1 1-6.2-8.56" />
            </svg>
            <p className="px-6 text-center text-sm text-ink/85">
              {engineState === 'loading'
                ? '正在加载地图引擎（约 450 KB）… 也可切换轻量列表直接浏览。'
                : '准备中…'}
            </p>
            <button
              type="button"
              onClick={() => setLiteMode(true)}
              className="rounded-full border border-vine-dark/40 bg-white/80 px-4 py-1.5 text-xs font-semibold text-vine-dark hover:bg-vine/10"
            >
              不等了，用列表浏览
            </button>
          </div>
        )}
      </div>
      <p className="mt-2 text-xs text-ink/78">
        底图 © OpenStreetMap contributors（瓦片不可达时仅显示纯色底，产区色块与标签不受影响）。
        葡萄酒色块为<b>示意范围</b>（虚线边框，非官方边界），金色点为酒庄样板（县级近似位置）。点击色块或标签查看主要品种与气候摘要；点击国家标签放大展开其大产区。键盘用户可用 Tab/Enter 操作标签。
      </p>
    </div>
  );
}
