import { useEffect, useRef } from 'react';
import * as maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import type { RegionEntity } from '../lib/data';

export default function AtlasMap({ regions }: { regions: RegionEntity[] }) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!containerRef.current) return;
    const map = new maplibregl.Map({
      container: containerRef.current,
      style: 'https://demotiles.maplibre.org/style.json',
      center: [20, 25],
      zoom: 1.6,
    });
    map.addControl(new maplibregl.NavigationControl(), 'top-right');

    for (const r of regions) {
      const c = r.attributes?.centroid;
      if (!c) continue;
      const el = document.createElement('button');
      el.type = 'button';
      el.setAttribute('aria-label', r.name.zh);
      el.style.cssText =
        'width:16px;height:16px;border-radius:9999px;border:2px solid #FAF6EF;background:#722F37;cursor:pointer;box-shadow:0 1px 4px rgba(0,0,0,.35)';
      el.addEventListener('click', () => {
        new maplibregl.Popup({ offset: 18 })
          .setLngLat(c)
          .setHTML(
            `<strong>${r.name.zh}</strong><br/><span>${r.name.en ?? ''}</span><br/><small>状态：${r.verification_status}（样板条目，细节待溯源）</small>`,
          )
          .addTo(map);
        map.flyTo({ center: c, zoom: 4 });
      });
      new maplibregl.Marker({ element: el }).setLngLat(c).addTo(map);
    }
    return () => map.remove();
  }, [regions]);

  return (
    <div>
      <div
        ref={containerRef}
        className="h-[420px] w-full overflow-hidden rounded-lg border border-champagne shadow-sm"
        role="img"
        aria-label="世界葡萄酒产区样板地图，点击标记查看产区"
      />
      <p className="mt-2 text-xs text-graphite/60">
        底图为 MapLibre 示例瓦片（演示用）。标记为国家级样板条目（`data/seed/regions.json`，状态 pending）；
        深度产区档案将在逐条溯源后补充，不以无依据数据填充地图。
      </p>
    </div>
  );
}
