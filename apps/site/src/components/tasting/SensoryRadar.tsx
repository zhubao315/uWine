import type { SensoryRadar } from '../../lib/tasting-visuals';

/**
 * Sensory radar from one personal tasting record (R52).
 *
 * Only recorded dimensions get a vertex. Missing dimensions are drawn as a
 * dashed spoke labelled 未填, and the line is broken into runs so a gap can
 * never be read as a zero value.
 */
export function SensoryRadarChart({ radar }: { radar: SensoryRadar }) {
  const size = 300;
  const cx = size / 2;
  const cy = 136;
  const radius = 92;

  const point = (index: number, value: number, max: number): [number, number] => {
    const angle = ((-90 + index * (360 / radar.axes.length)) * Math.PI) / 180;
    const r = (value / Math.max(1, max)) * radius;
    return [cx + r * Math.cos(angle), cy + r * Math.sin(angle)];
  };

  const ring = (fraction: number) =>
    radar.axes
      .map((axis, i) => point(i, fraction * axis.max, axis.max).join(','))
      .join(' ');

  return (
    <figure data-sensory-radar>
      <svg
        viewBox={`0 0 ${size} 282`}
        className="h-auto w-full max-w-[340px]"
        role="img"
        aria-label={`感官雷达：${radar.axes.map((a) => `${a.label} ${a.display}`).join('；')}。已填 ${radar.recorded}/${radar.total} 维，未填维度不补零。`}
      >
        {[0.25, 0.5, 0.75, 1].map((f) => (
          <polygon key={f} points={ring(f)} className="fill-none stroke-sun" strokeOpacity={f === 1 ? 0.9 : 0.5} strokeWidth={1} />
        ))}
        {radar.axes.map((axis, i) => {
          const [x, y] = point(i, axis.max, axis.max);
          return (
            <line
              key={axis.key}
              x1={cx}
              y1={cy}
              x2={x}
              y2={y}
              className="stroke-sun"
              strokeOpacity={axis.value === null ? 0.7 : 0.9}
              strokeWidth={1}
              strokeDasharray={axis.value === null ? '3 3' : undefined}
            />
          );
        })}
        {radar.runs.map((run, index) =>
          run.length > 1 ? (
            <polyline
              key={`run-${index}`}
              points={run.map((i) => point(i, radar.axes[i].value ?? 0, radar.axes[i].max).join(',')).join(' ')}
              className="fill-none stroke-vine-dark"
              strokeWidth={2.2}
              strokeLinejoin="round"
              strokeLinecap="round"
            />
          ) : null,
        )}
        {radar.axes.map((axis, i) => {
          if (axis.value === null) return null;
          const [x, y] = point(i, axis.value, axis.max);
          return <circle key={axis.key} cx={x} cy={y} r={4} className="fill-vine stroke-ivory" strokeWidth={1.5} />;
        })}
        {radar.axes.map((axis, i) => {
          const angle = ((-90 + i * (360 / radar.axes.length)) * Math.PI) / 180;
          const lx = cx + (radius + 22) * Math.cos(angle);
          const ly = cy + (radius + 22) * Math.sin(angle);
          const anchor = Math.cos(angle) > 0.2 ? 'start' : Math.cos(angle) < -0.2 ? 'end' : 'middle';
          return (
            <g key={`label-${axis.key}`}>
              <text x={lx} y={ly} textAnchor={anchor} fontSize={10.5} fontWeight={600} className="fill-ink">
                {axis.label}
              </text>
              <text x={lx} y={ly + 12} textAnchor={anchor} fontSize={9.5} className="fill-ink" fillOpacity={axis.value === null ? 0.62 : 0.85}>
                {axis.display}
              </text>
            </g>
          );
        })}
      </svg>
      <figcaption className="mt-1 text-xs text-ink/75">
        已填 {radar.recorded}/{radar.total} 维 · 实心点 = 已填，虚线轴 = 未填（不补零）
      </figcaption>
    </figure>
  );
}
