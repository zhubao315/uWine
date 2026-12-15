import { useEffect, useRef } from 'react';
import * as maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import type { RegionEntity } from '../lib/data';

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
  ].join('');
}

export default function AtlasMap({ regions }: { regions: RegionEntity[] }) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!containerRef.current) return;
    const map = new maplibregl.Map({
      container: containerRef.current,
      style: 'https://basemaps.cartocdn.com/gl/positron-gl-style/style.json',
      center: [18, 38],
      zoom: 1.7,
    });
    map.addControl(new maplibregl.NavigationControl(), 'top-right');
    map.addControl(
      new maplibregl.AttributionControl({ compact: true }),
      'bottom-right',
    );

    const features = regions
      .filter((r) => r.attributes?.schematic_extent?.polygon && r.attributes?.centroid)
      .map((r) => ({
        type: 'Feature' as const,
        id: r.id,
        properties: {
          id: r.id,
          zh: r.name.zh,
          en: r.name.en ?? '',
          centroid: r.attributes?.centroid ?? null,
        },
        geometry: {
          type: 'Polygon' as const,
          coordinates: [r.attributes!.schematic_extent!.polygon!],
        },
      }));

    const byId = new Map(regions.map((r) => [r.id, r]));

    map.on('load', () => {
      map.addSource('uwine-regions', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features },
      });
      // schematic extent fill
      map.addLayer({
        id: 'uwine-regions-fill',
        type: 'fill',
        source: 'uwine-regions',
        paint: {
          'fill-color': '#722F37',
          'fill-opacity': 0.16,
        },
      });
      // schematic extent outline (dashed: signals "not official")
      map.addLayer({
        id: 'uwine-regions-line',
        type: 'line',
        source: 'uwine-regions',
        paint: {
          'line-color': '#722F37',
          'line-width': 1.6,
          'line-dasharray': [3, 2],
          'line-opacity': 0.85,
        },
      });
      // labels at centroids
      map.addLayer({
        id: 'uwine-regions-labels',
        type: 'symbol',
        source: 'uwine-regions',
        layout: {
          'text-field': ['get', 'zh'],
          'text-size': 12,
          'text-font': ['Open Sans Bold'],
          'text-allow-overlap': false,
          'text-ignore-placement': false,
        },
        paint: {
          'text-color': '#4A1F26',
          'text-halo-color': '#FAF6EF',
          'text-halo-width': 1.4,
        },
      });
      // centroid points (only visible when zoomed in / small regions)
      map.addLayer({
        id: 'uwine-regions-points',
        type: 'circle',
        source: 'uwine-regions',
        paint: {
          'circle-radius': 4,
          'circle-color': '#722F37',
          'circle-stroke-color': '#FAF6EF',
          'circle-stroke-width': 1.5,
        },
      });

      // World view is set via initial center/zoom. fitBounds is avoided on
      // purpose: regions span the antimeridian (Americas + Oceania), which
      // would stretch a single bounds box across the whole world.

      map.on('click', 'uwine-regions-fill', (e) => {
        const feat = e.features?.[0];
        if (!feat) return;
        const region = byId.get(String(feat.properties?.id));
        const centroid = (feat.properties?.centroid as unknown as [number, number]) ?? undefined;
        if (!region) return;
        // properties.centroid is serialised by GeoJSON source; fall back to region data
        const center = region.attributes?.centroid ?? centroid;
        if (center) {
          new maplibregl.Popup({ offset: 14, maxWidth: '320px' })
            .setLngLat(center)
            .setHTML(popupHtml(region))
            .addTo(map);
          map.flyTo({ center, zoom: Math.max(map.getZoom(), 4.5) });
        }
      });
      map.on('mouseenter', 'uwine-regions-fill', () => {
        map.getCanvas().style.cursor = 'pointer';
      });
      map.on('mouseleave', 'uwine-regions-fill', () => {
        map.getCanvas().style.cursor = '';
      });
    });

    return () => map.remove();
  }, [regions]);

  return (
    <div>
      <div
        ref={containerRef}
        className="h-[520px] w-full overflow-hidden rounded-lg border border-champagne shadow-sm"
        role="img"
        aria-label="世界葡萄酒产区示意图：面状示意范围、产区名称标签与中心点，点击查看产区资料"
      />
      <p className="mt-2 text-xs text-graphite/60">
        底图 © OpenStreetMap contributors © CARTO。葡萄酒色块为<b>示意范围</b>（由采集的中心点生成的近似轮廓，虚线边框表示非官方边界），
        中心点坐标源见各产区条目（Wikidata/Wikipedia/Wikimedia 数据与人工近似中心）。点击色块查看主要品种与气候摘要。
      </p>
    </div>
  );
}
