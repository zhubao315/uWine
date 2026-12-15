import { useEffect, useRef } from 'react';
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
    `<br/><small style="color:#8a6d1d">面状范围为示意轮廓，非官方/法定边界</small>`,
    `<br/><a href="${esc(r.id)}/" style="color:#722F37;font-weight:600">查看${esc(r.name.zh)}详情 →</a>`,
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
    { id: 'bg', type: 'background', paint: { 'background-color': '#e8ede6' } },
    { id: 'osm', type: 'raster', source: 'osm' },
  ],
};

export default function AtlasMap({ regions, wineries = [] }: { regions: RegionEntity[]; wineries?: RegionEntity[] }) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!containerRef.current) return;
    const map = new maplibregl.Map({
      container: containerRef.current,
      style: INLINE_STYLE,
      center: [18, 38],
      zoom: 1.7,
    });
    map.addControl(new maplibregl.NavigationControl(), 'top-right');

    const features = regions
      .filter((r) => r.attributes?.schematic_extent?.polygon && r.attributes?.centroid)
      .map((r) => ({
        type: 'Feature' as const,
        properties: { id: r.id },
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
      map.addLayer({
        id: 'uwine-regions-fill',
        type: 'fill',
        source: 'uwine-regions',
        paint: { 'fill-color': '#722F37', 'fill-opacity': 0.32 },
      });
      map.addLayer({
        id: 'uwine-regions-line',
        type: 'line',
        source: 'uwine-regions',
        paint: {
          'line-color': '#722F37',
          'line-width': 2,
          'line-dasharray': [3, 2],
          'line-opacity': 1,
        },
      });

      // HTML label markers (no glyph/font dependency, always render)
      for (const region of regions) {
        const c = region.attributes?.centroid;
        if (!c) continue;
        const el = document.createElement('button');
        el.type = 'button';
        el.textContent = region.name.zh;
        el.setAttribute('aria-label', `查看${region.name.zh}资料`);
        el.style.cssText =
          'background:rgba(250,246,239,.88);border:1px solid rgba(114,47,55,.5);color:#4A1F26;' +
          'font-size:11px;font-weight:600;line-height:1;padding:3px 6px;border-radius:9999px;cursor:pointer;white-space:nowrap';
        el.addEventListener('click', (ev) => {
          ev.stopPropagation();
          openPopup(region);
          map.flyTo({ center: c, zoom: Math.max(map.getZoom(), 4.5) });
        });
        new maplibregl.Marker({ element: el, anchor: 'center' }).setLngLat(c).addTo(map);
      }

      // Winery sample markers (gold dots + labels)
      for (const winery of wineries) {
        const c = winery.attributes?.centroid;
        if (!c) continue;
        const wrap = document.createElement('div');
        wrap.style.cssText = 'display:flex;flex-direction:column;align-items:center;gap:2px';
        const dot = document.createElement('button');
        dot.type = 'button';
        dot.setAttribute('aria-label', `查看${winery.name.zh}资料`);
        dot.style.cssText =
          'width:12px;height:12px;border-radius:9999px;border:2px solid #FAF6EF;background:#A8883F;cursor:pointer;box-shadow:0 1px 4px rgba(0,0,0,.35);padding:0';
        const label = document.createElement('span');
        label.textContent = winery.name.zh;
        label.style.cssText =
          'background:rgba(250,246,239,.9);border:1px solid rgba(168,136,63,.6);color:#6B5410;' +
          'font-size:10px;font-weight:600;line-height:1;padding:2px 5px;border-radius:9999px;white-space:nowrap';
        dot.addEventListener('click', () => {
          new maplibregl.Popup({ offset: 14, maxWidth: '300px' })
            .setLngLat(c)
            .setHTML(wineryPopupHtml(winery))
            .addTo(map);
        });
        wrap.append(dot, label);
        new maplibregl.Marker({ element: wrap, anchor: 'center' }).setLngLat(c).addTo(map);
      }

      map.on('click', 'uwine-regions-fill', (e) => {
        const feat = e.features?.[0];
        const region = feat?.properties?.id ? byId.get(String(feat.properties.id)) : undefined;
        if (!region) return;
        openPopup(region);
        const center = region.attributes?.centroid;
        if (center) map.flyTo({ center, zoom: Math.max(map.getZoom(), 4.5) });
      });
      map.on('mouseenter', 'uwine-regions-fill', () => {
        map.getCanvas().style.cursor = 'pointer';
      });
      map.on('mouseleave', 'uwine-regions-fill', () => {
        map.getCanvas().style.cursor = '';
      });

      // Detail-page mode: single region -> fly to it so the schematic
      // extent is actually visible (world view would shrink it to pixels).
      if (regions.length === 1) {
        const c = regions[0].attributes?.centroid;
        if (c) map.flyTo({ center: c, zoom: 5.5, duration: 0 });
      }
    });

    return () => map.remove();
  }, [regions, wineries]);

  return (
    <div>
      <div
        ref={containerRef}
        className="h-[520px] w-full overflow-hidden rounded-lg border border-champagne shadow-sm"
        role="img"
        aria-label="世界葡萄酒产区示意图：面状示意范围、产区名称标签与中心点，点击查看产区资料"
      />
      <p className="mt-2 text-xs text-graphite/60">
        底图 © OpenStreetMap contributors（瓦片不可达时仅显示纯色底，产区色块与标签不受影响）。
        葡萄酒色块为<b>示意范围</b>（虚线边框，非官方边界），金色点为酒庄样板（县级近似位置）。点击色块或标签查看主要品种与气候摘要。
      </p>
    </div>
  );
}
