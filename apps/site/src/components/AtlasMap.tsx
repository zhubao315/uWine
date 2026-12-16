import { useEffect, useRef, useState } from 'react';
import * as maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import maplibreWorkerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?url';
import type { RegionEntity } from '../lib/data';

// CRITICAL: without registering the bundled worker, MapLibre falls back to a
// default worker URL that 404s in this Astro/Vite build. GeoJSON sources are
// processed in the worker, so every polygon layer silently never renders
// (raster tiles + HTML markers still show, which made the map look "points only").
if (typeof window !== 'undefined') {
  maplibregl.setWorkerUrl(maplibreWorkerUrl);
}

function esc(s: string): string {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function popupHtml(r: RegionEntity): string {
  const a = r.attributes ?? {};
  const grapes = (a.grapes ?? []).map((g) => g.zh).join('、');
  const climate = a.terroir?.climate ?? '';
  return [
    `<strong>${esc(r.name.zh)}</strong> <span style="color:#666">${esc(r.name.en ?? '')}</span>`,
    grapes ? `<br/>主要品种：${esc(grapes)}` : '',
    climate ? `<br/><span style="color:#444">${esc(climate)}</span>` : '',
    `<br/><small>状态：${esc(r.verification_status)} · 中心点来源：${esc(a.centroid_source ?? '—')}</small>`,
    `<br/><small style="color:#3E6350">面状范围为示意轮廓，非官方/法定边界</small>`,
    `<br/><a href="${esc(r.id)}/" style="color:#3E6350;font-weight:600">查看${esc(r.name.zh)}详情 →</a>`,
  ].join('');
}

function wineryPopupHtml(w: RegionEntity): string {
  const grapes = (w.attributes?.grapes ?? []).map((g) => g.zh).join('、');
  return [
    `<strong>${esc(w.name.zh)}</strong> <span style="color:#666">${esc(w.name.en ?? '')}</span>`,
    grapes ? `<br/>产区常见品种：${esc(grapes)}` : '',
    `<br/><small>状态：${esc(w.verification_status)} · 县级近似位置，待酒庄官方资料核验</small>`,
  ].join('');
}

/**
 * Inline style (no external style JSON / glyphs dependency):
 * if remote raster tiles are blocked, the map still renders polygons,
 * labels (HTML markers) and popups on the background colour.
 */
const INLINE_STYLE: maplibregl.StyleSpecification = {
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
    { id: 'bg', type: 'background', paint: { 'background-color': '#F7EEDD' } },
    { id: 'osm', type: 'raster', source: 'osm' },
  ],
};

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

export default function AtlasMap({
  regions,
  wineries = [],
  countries = [],
  focusId,
}: {
  regions: RegionEntity[];
  wineries?: RegionEntity[];
  countries?: RegionEntity[];
  focusId?: string;
}) {
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const markersRef = useRef<MarkerRec[]>([]);
  const [levelMode, setLevelMode] = useState<LevelMode>('auto');
  const modeRef = useRef<LevelMode>('auto');

  function applyVisibility(map: maplibregl.Map) {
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
    markersRef.current = [];
    const map = new maplibregl.Map({
      container: containerRef.current,
      style: INLINE_STYLE,
      center: [12, 24],
      zoom: 1.25,
      // Compact attribution (R3): full credits on tap instead of clipping at the edge.
      attributionControl: { compact: true },
    });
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
      if (!center) return;
      new maplibregl.Popup({ offset: 14, maxWidth: '320px' })
        .setLngLat(center)
        .setHTML(popupHtml(region))
        .addTo(map);
    }

    map.on('load', () => {
      map.addSource('uwine-regions', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features },
      });
      for (const g of GRADES) {
        const filter: maplibregl.ExpressionSpecification =
          g.size !== undefined
            ? (['all', ['==', ['get', 'kind'], g.kind], ['==', ['get', 'size'], g.size]] as maplibregl.ExpressionSpecification)
            : (['==', ['get', 'kind'], g.kind] as maplibregl.ExpressionSpecification);
        map.addLayer({
          id: `uwine-fill-${g.key}`,
          type: 'fill',
          source: 'uwine-regions',
          minzoom: g.minzoom,
          filter,
          paint: { 'fill-color': '#4F8066', 'fill-opacity': 0.32 },
        });
        map.addLayer({
          id: `uwine-line-${g.key}`,
          type: 'line',
          source: 'uwine-regions',
          minzoom: g.minzoom,
          filter,
          paint: {
            'line-color': '#3E6350',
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
          'background:rgba(38,58,52,.92);border:1px solid rgba(255,248,236,.7);color:#FFF8EC;' +
          'font-size:12px;font-weight:700;line-height:1;padding:5px 10px;border-radius:9999px;cursor:pointer;white-space:nowrap;letter-spacing:.05em';
        el.addEventListener('click', (ev) => {
          ev.stopPropagation();
          new maplibregl.Popup({ offset: 14, maxWidth: '280px' })
            .setLngLat(c)
            .setHTML(
              `<strong>${esc(country.name.zh)}</strong> <span style="color:#666">${esc(country.name.en ?? '')}</span>` +
                `<br/><small>放大后展开该国大产区；下方档案按国家分组。</small>` +
                `<br/><a href="#country-${esc(country.id)}" style="color:#3E6350;font-weight:600">查看${esc(country.name.zh)}产区档案 ↓</a>`,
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
          'background:rgba(255,248,236,.88);border:1px solid rgba(79,128,102,.55);color:#263A34;' +
          'font-size:11px;font-weight:600;line-height:1;padding:3px 6px;border-radius:9999px;cursor:pointer;white-space:nowrap';
        el.addEventListener('click', (ev) => {
          ev.stopPropagation();
          openPopup(region);
          map.flyTo({ center: c, zoom: Math.max(map.getZoom(), 4.5) });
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
          'width:12px;height:12px;border-radius:9999px;border:2px solid #263A34;background:#F2B544;cursor:pointer;box-shadow:0 1px 4px rgba(0,0,0,.35);padding:0';
        const label = document.createElement('span');
        label.textContent = winery.name.zh;
        label.style.cssText =
          'background:rgba(255,248,236,.9);border:1px solid rgba(79,128,102,.6);color:#3E6350;' +
          'font-size:10px;font-weight:600;line-height:1;padding:2px 5px;border-radius:9999px;white-space:nowrap';
        dot.addEventListener('click', () => {
          new maplibregl.Popup({ offset: 14, maxWidth: '300px' })
            .setLngLat(c)
            .setHTML(wineryPopupHtml(winery))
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
          if (!region) return;
          openPopup(region);
          const center = region.attributes?.centroid;
          if (center) map.flyTo({ center, zoom: Math.max(map.getZoom(), 4.5) });
        });
        map.on('mouseenter', layerId, () => {
          map.getCanvas().style.cursor = 'pointer';
        });
        map.on('mouseleave', layerId, () => {
          map.getCanvas().style.cursor = '';
        });
      }

      map.on('zoomend', () => applyVisibility(map));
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
    });

    return () => {
      markersRef.current = [];
      mapRef.current = null;
      map.remove();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [regions, wineries, countries, focusId]);

  return (
    <div>
      <div className="mb-2 flex flex-wrap items-center gap-2" role="group" aria-label="地图层级开关">
        <span className="text-xs font-bold uppercase tracking-widest text-vine-dark">分级展开</span>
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
        <span className="text-xs text-ink/60">
          {MODE_BUTTONS.find((b) => b.key === levelMode)?.hint}；也可直接滚动放大展开
        </span>
      </div>
      <div
        ref={containerRef}
        className="h-[520px] w-full overflow-hidden rounded-lg border border-sun shadow-sm [&_button:focus-visible]:outline [&_button:focus-visible]:outline-2 [&_button:focus-visible]:outline-offset-2 [&_button:focus-visible]:outline-vine-dark"
        role="group"
        aria-label="世界葡萄酒产区示意图：分级显示国家、大区、子产区与酒庄。标签为按钮，可用 Tab 键遍历、Enter 查看详情；也可直接滚动缩放展开层级。"
      />
      <p className="mt-2 text-xs text-ink/60">
        底图 © OpenStreetMap contributors（瓦片不可达时仅显示纯色底，产区色块与标签不受影响）。
        葡萄酒色块为<b>示意范围</b>（虚线边框，非官方边界），金色点为酒庄样板（县级近似位置）。点击色块或标签查看主要品种与气候摘要；点击国家标签放大展开其大产区。键盘用户可用 Tab/Enter 操作标签。
      </p>
    </div>
  );
}
