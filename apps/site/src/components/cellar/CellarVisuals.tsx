import {
  CELLAR_STATUSES,
  CELLAR_VISUAL_NOTE,
  cellarStats,
  monogram,
  statusStyle,
  type CellarEntryLite,
} from '../../lib/cellar-visual';

/**
 * Cellar visuals (R53): schematic bottle label, empty-state rack and a
 * stats strip. The bottle is line art tinted by the recorded status; it is
 * never presented as a real label or bottle photo.
 */

export function CellarEmptyState({
  onRecord,
  onRecommend,
}: {
  onRecord: () => void;
  onRecommend: () => void;
}) {
  return (
    <div
      data-cellar-empty
      className="flex flex-col items-center rounded-lg border border-dashed border-sun bg-parchment/40 p-6 text-center"
    >
      <svg width="150" height="112" viewBox="0 0 150 112" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" className="text-ink/72">
        <rect x="14" y="10" width="122" height="92" rx="3" />
        <path d="M14 42h122M14 74h122" opacity=".55" />
        {[0, 1, 2].map((col) => (
          <g key={col}>
            {[0, 1].map((row) => {
              const x = 34 + col * 38;
              const y = 20 + row * 32;
              const filled = col === 1 && row === 0;
              return (
                <g key={row} strokeDasharray={filled ? undefined : '3 3'} opacity={filled ? 1 : 0.6}>
                  <path d={`M${x + 3} ${y + 3}h4v4c0 2 3 3 3 6v9a2 2 0 0 1-2 2h-6a2 2 0 0 1-2-2v-9c0-3 3-4 3-6V${y + 3}Z`} fill={filled ? 'rgb(var(--c-vine) / 0.22)' : 'none'} />
                  {filled && <rect x={x + 1} y={y + 13} width="10" height="7" rx="1" fill="rgb(var(--c-surface))" />}
                </g>
              );
            })}
          </g>
        ))}
      </svg>
      <p className="mt-2 text-sm font-semibold text-ink">酒窖还是空的</p>
      <p className="mt-1 max-w-sm text-xs text-ink/75">
        先记一瓶，或从推荐结果加入。记录只存在本机浏览器，不上传、不云同步。
      </p>
      <div className="mt-3 flex flex-wrap justify-center gap-2">
        <button type="button" onClick={onRecord} className="rounded border border-vine-dark px-3 py-1.5 text-xs font-semibold text-vine-dark hover:bg-vine hover:text-ivory">
          记一瓶
        </button>
        <button type="button" onClick={onRecommend} className="rounded border border-sun px-3 py-1.5 text-xs font-semibold text-ink/80 hover:border-vine-dark hover:text-vine-dark">
          去推荐页加入
        </button>
      </div>
    </div>
  );
}

export function CellarLabel({ entry }: { entry: CellarEntryLite }) {
  const style = statusStyle(entry.status);
  return (
    <div className="flex gap-3" data-cellar-label={entry.id}>
      <svg
        width="44"
        height="80"
        viewBox="0 0 44 80"
        role="img"
        aria-label={`示意瓶型，状态 ${entry.status}，非真实酒标`}
        className="shrink-0 text-ink/80"
      >
        <path
          d="M18 4h8v14c0 6 8 10 8 20v30a6 6 0 0 1-6 6H16a6 6 0 0 1-6-6V38c0-10 8-14 8-20V4Z"
          fill={style.fill}
          stroke="currentColor"
          strokeWidth="1.3"
        />
        <rect x="13" y="42" width="18" height="22" rx="2" fill="rgb(var(--c-surface))" stroke="currentColor" strokeWidth="1" />
        <text x="22" y="56" textAnchor="middle" fontSize="10" fontWeight="700" fill="rgb(var(--c-ink))">
          {monogram(entry)}
        </text>
        <path d="M22 12v6" stroke="currentColor" strokeWidth="1" opacity=".5" />
      </svg>
      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-baseline gap-2">
          <h4 className="font-display text-base font-bold text-vine-dark">{entry.name}</h4>
          {entry.vintage && <span className="text-sm text-ink/80">{entry.vintage}</span>}
          <span className={`rounded bg-parchment px-2 py-0.5 text-xs font-semibold ${style.text}`}>{style.label}</span>
        </div>
        {entry.detail && <p className="mt-1 text-sm text-ink/80">{entry.detail}</p>}
        {entry.note && <p className="mt-1 text-sm text-ink/80">{entry.note}</p>}
        <p className="mt-1 text-[10px] text-ink/72">{CELLAR_VISUAL_NOTE}</p>
      </div>
    </div>
  );
}

export function CellarStatsStrip({ entries }: { entries: CellarEntryLite[] }) {
  const stats = cellarStats(entries);
  const max = Math.max(1, ...stats.decades.map((d) => d.count));
  return (
    <div data-cellar-stats className="mt-3 rounded border border-sun/70 bg-parchment/40 px-3 py-2">
      <p className="text-xs text-ink/80">
        共 <strong className="text-ink">{stats.total}</strong> 条 · 有年份 <strong className="text-ink">{stats.withVintage}</strong> · 有产区/品种{" "}
        <strong className="text-ink">{stats.withDetail}</strong>
      </p>
      <ul className="mt-1 flex flex-wrap gap-1.5 text-xs">
        {CELLAR_STATUSES.map((status) => (
          <li key={status} className="rounded bg-white/70 px-2 py-0.5 text-ink/80">
            {status}：{stats.byStatus[status] ?? 0}
          </li>
        ))}
      </ul>
      {stats.decades.length > 0 && (
        <div className="mt-2">
          <p className="text-[11px] text-ink/72">年份分布（只统计填了四位年份的记录）</p>
          <div className="mt-1 flex items-end gap-2">
            {stats.decades.map((d) => (
              <div key={d.decade} className="flex flex-col items-center">
                <span
                  className="w-8 rounded-t bg-vine/50"
                  style={{ height: `${10 + Math.round((d.count / max) * 28)}px` }}
                  aria-hidden="true"
                ></span>
                <span className="text-[9px] text-ink/72">{d.decade}</span>
                <span className="text-[9px] font-semibold text-ink/80">{d.count}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
