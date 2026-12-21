/**
 * Serving-temperature gauge (R51).
 *
 * Visualises only the style-level range exported by the sommelier engine
 * (`serving[id].t`): a band on a fixed 4–22 °C scale. It is explicitly not a
 * per-bottle measurement, and the glass/decant labels come from the same
 * exported text as the surrounding advice.
 */
const SCALE_MIN = 4;
const SCALE_MAX = 22;
const TICKS = [4, 8, 12, 16, 20, 22];

export function ServingGauge({
  min,
  max,
  glass,
  decant,
  compact = false,
}: {
  min: number;
  max: number;
  glass: string;
  decant: string;
  compact?: boolean;
}) {
  const clamp = (v: number) => Math.min(SCALE_MAX, Math.max(SCALE_MIN, v));
  const left = ((clamp(min) - SCALE_MIN) / (SCALE_MAX - SCALE_MIN)) * 100;
  const width = ((clamp(max) - clamp(min)) / (SCALE_MAX - SCALE_MIN)) * 100;
  const label = `风格级建议侍酒温度 ${min}–${max}°C；杯型 ${glass}；${decant}`;
  return (
    <div data-serving-gauge role="img" aria-label={label}>
      <div className="flex items-baseline justify-between gap-2">
        <p className="text-sm font-semibold text-vine-dark">{min}–{max}°C</p>
        {!compact && <p className="text-[11px] text-ink/72">风格级区间 · 非瓶酒实测</p>}
      </div>
      <div className="relative mt-1 h-2.5 rounded-full bg-sun/25">
        <div
          className="absolute inset-y-0 rounded-full bg-vine"
          style={{ left: `${left}%`, width: `${Math.max(width, 2)}%` }}
        />
      </div>
      <div className="relative mt-0.5 h-4" aria-hidden="true">
        {TICKS.map((tick) => (
          <span
            key={tick}
            className="absolute -translate-x-1/2 text-[9px] text-ink/72"
            style={{ left: `${((tick - SCALE_MIN) / (SCALE_MAX - SCALE_MIN)) * 100}%` }}
          >
            {tick}
          </span>
        ))}
      </div>
      <p className="mt-0.5 text-xs text-ink/80">
        {glass}
        {decant ? ` · ${decant}` : ''}
      </p>
    </div>
  );
}
