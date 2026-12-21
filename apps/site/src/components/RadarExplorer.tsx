import { useMemo, useState } from 'react';
import {
  FOCUS_DEFINITION,
  entityOptions,
  filterRadarItems,
  groupRadarItems,
  isFocusItem,
  radarDigest,
  radarStats,
  sourceOptions,
  sourceTypeStyle,
  type RadarGroupMode,
  type RadarItemLite,
} from '../lib/radar';

interface Props {
  items: RadarItemLite[];
  base: string;
}

const GROUP_LABELS: Record<RadarGroupMode, string> = {
  timeline: '时间线',
  entity: '关联实体',
  source: '来源',
};

/**
 * Client-side Radar browser (R34): search + entity/source filters + three
 * grouping modes over the same collected items. Everything is derived from
 * stored data; no importance score is invented (see FOCUS_DEFINITION).
 */
export default function RadarExplorer({ items, base }: Props) {
  const [query, setQuery] = useState('');
  const [entityId, setEntityId] = useState('');
  const [sourceId, setSourceId] = useState('');
  const [onlyFocus, setOnlyFocus] = useState(false);
  const [mode, setMode] = useState<RadarGroupMode>('timeline');

  const entities = useMemo(() => entityOptions(items), [items]);
  const sources = useMemo(() => sourceOptions(items), [items]);
  const stats = useMemo(() => radarStats(items), [items]);
  const digest = useMemo(() => radarDigest(items), [items]);
  const maxDay = Math.max(1, ...digest.days.map((d) => d.count));
  const filtered = useMemo(
    () => filterRadarItems(items, { query, entityId, sourceId, onlyFocus }),
    [items, query, entityId, sourceId, onlyFocus],
  );
  const groups = useMemo(() => groupRadarItems(filtered, mode), [filtered, mode]);

  const reset = () => {
    setQuery('');
    setEntityId('');
    setSourceId('');
    setOnlyFocus(false);
  };
  const hasFilters = Boolean(query || entityId || sourceId || onlyFocus);
  const entityHref = (id: string) => `${base}${id.startsWith('country-') ? `atlas/country/${id}/` : `atlas/${id}/`}`;

  const selectCls =
    'rounded border border-sun bg-white/90 px-2 py-1.5 text-sm text-ink focus:border-vine-dark focus:outline-none';

  return (
    <div data-radar-explorer>
      <div className="rounded-lg border border-sun bg-white/60 p-4" data-radar-digest>
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <h3 className="font-display text-base font-bold text-ink">采集概览（真实计数）</h3>
          <p className="text-xs text-ink/75">{digest.total} 条 · {digest.span} · 涉及实体 {digest.entities} 个</p>
        </div>
        <div className="mt-2 flex items-end gap-1" role="img" aria-label={`每日采集条数：${digest.days.map((d) => `${d.day} ${d.count} 条`).join('；')}`}>
          {digest.days.map((d) => (
            <div key={d.day} className="flex min-w-0 flex-1 flex-col items-center gap-1" title={`${d.day}：${d.count} 条`}>
              <span className="h-12 flex w-full items-end">
                <span
                  className="w-full rounded-t bg-vine/60"
                  style={{ height: `${Math.max(8, Math.round((d.count / maxDay) * 48))}px` }}
                  aria-hidden="true"
                ></span>
              </span>
              <span className="text-[9px] leading-none text-ink/72" aria-hidden="true">{d.day.slice(5)}</span>
            </div>
          ))}
        </div>
        <p className="mt-1 text-[11px] text-ink/72">
          仅为每日条目数（采集线索），不是趋势判断、热度或重要性评分；无可靠数据时不绘制市场/价格趋势。
        </p>
        <ul className="mt-2 flex flex-wrap gap-x-3 gap-y-1 text-[11px] text-ink/78" aria-label="来源类型分布">
          {digest.sourceTypes.map((t) => {
            const style = sourceTypeStyle(t.label);
            return (
              <li key={t.label} className="flex items-center gap-1">
                <span aria-hidden="true" className={`rounded px-1 font-bold ${style.cls}`}>{style.shape}</span>
                {t.label} {t.count}
              </li>
            );
          })}
        </ul>
      </div>

      <div className="rounded-lg border border-sun bg-white/60 p-4">
        <div className="grid gap-3 md:grid-cols-4">
          <label className="text-xs font-semibold text-ink/80 md:col-span-2">
            搜索情报（标题 / 摘要 / 来源 / 实体）
            <input
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="如：雷司令、Ningxia、Decanter"
              className={`mt-1 w-full ${selectCls}`}
            />
          </label>
          <label className="text-xs font-semibold text-ink/80">
            关联实体
            <select value={entityId} onChange={(e) => setEntityId(e.target.value)} className={`mt-1 w-full ${selectCls}`}>
              <option value="">全部实体</option>
              {entities.map((e) => (
                <option key={e.id} value={e.id}>{e.label}（{e.count}）</option>
              ))}
            </select>
          </label>
          <label className="text-xs font-semibold text-ink/80">
            来源
            <select value={sourceId} onChange={(e) => setSourceId(e.target.value)} className={`mt-1 w-full ${selectCls}`}>
              <option value="">全部来源</option>
              {sources.map((s) => (
                <option key={s.id} value={s.id}>{s.label}（{s.count}）</option>
              ))}
            </select>
          </label>
        </div>

        <div className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-2">
          <label className="flex items-center gap-1.5 text-xs text-ink/80">
            <input type="checkbox" checked={onlyFocus} onChange={(e) => setOnlyFocus(e.target.checked)} />
            只看重点线索（有实体 + 中文简述）
          </label>
          <div role="group" aria-label="分组方式" className="flex flex-wrap gap-1.5">
            {(Object.keys(GROUP_LABELS) as RadarGroupMode[]).map((m) => (
              <button
                key={m}
                type="button"
                aria-pressed={mode === m}
                onClick={() => setMode(m)}
                className={`rounded-full border px-3 py-1 text-xs font-semibold ${
                  mode === m
                    ? 'border-vine-dark bg-vine-dark text-ivory'
                    : 'border-sun text-ink/80 hover:border-vine-dark hover:text-vine-dark'
                }`}
              >
                {GROUP_LABELS[m]}
              </button>
            ))}
          </div>
          {hasFilters && (
            <button type="button" onClick={reset} className="text-xs font-semibold text-vine-dark underline underline-offset-2 hover:text-ink">
              清除筛选
            </button>
          )}
        </div>

        <p className="mt-2 text-xs text-ink/75">
          共 {stats.total} 条 · 有关联实体 {stats.withEntities} · 有中文简述 {stats.withSummary} · 重点线索 {stats.focus}
        </p>
        <p className="mt-1 text-[11px] text-ink/72">{FOCUS_DEFINITION}</p>
        <p className="mt-1 text-[11px] text-ink/72">
          分组只提供时间线、关联实体与来源三种；「市场」维度没有结构化数据，未做分组，也不拿来源媒体冒充市场。
        </p>
      </div>

      <p className="mt-3 text-sm font-semibold text-ink/80" role="status" aria-live="polite">
        当前筛选 {filtered.length} 条 · 分组：{GROUP_LABELS[mode]}
      </p>

      {groups.length === 0 ? (
        <div className="mt-3 rounded border border-sun bg-white/70 p-5 text-sm text-ink/75">
          <p>没有符合当前筛选的情报条目。</p>
          <button type="button" onClick={reset} className="mt-2 rounded border border-vine-dark px-3 py-1 text-xs font-semibold text-vine-dark hover:bg-vine hover:text-ivory">
            清除筛选
          </button>
        </div>
      ) : (
        groups.map((group) => (
          <section key={group.key} className="mt-5" aria-label={`分组：${group.label}`}>
            <h3 className="font-display text-lg font-bold text-vine-dark">
              {group.label}
              <span className="ml-2 font-sans text-sm font-normal text-ink/75">
                {group.detail ?? `${group.items.length} 条`}
              </span>
            </h3>
            <ol className="mt-2 grid gap-2">
              {group.items.map((item) => (
                <li key={`${group.key}-${item.item_id}`} className="rounded-lg border border-sun bg-white/70 p-3.5">
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <h4 className="font-bold text-ink">
                      <a className="underline-offset-4 hover:text-vine-dark hover:underline" href={`${base}radar/news/${item.item_id}/`}>
                        {item.title_zh || item.title}
                      </a>
                    </h4>
                    <span className="flex shrink-0 gap-1 text-[11px] font-semibold">
                      <span className="rounded bg-vine-dark px-1.5 py-0.5 text-ivory">{item.tier}</span>
                      <span className="rounded bg-sun px-1.5 py-0.5 text-ink">{item.status === 'pending' ? '待核验' : item.status}</span>
                      {isFocusItem(item) && <span data-focus-badge className="rounded bg-success px-1.5 py-0.5 text-ivory">重点线索</span>}
                    </span>
                  </div>
                  <p className="mt-0.5 flex flex-wrap items-center gap-1.5 text-xs text-ink/75">
                    {item.source_type_label && (
                      <span className={`rounded px-1 font-bold ${sourceTypeStyle(item.source_type_label).cls}`} aria-label={`来源类型：${item.source_type_label}`}>
                        <span aria-hidden="true">{sourceTypeStyle(item.source_type_label).shape}</span> {item.source_type_label}
                      </span>
                    )}
                    {item.publisher} · {item.published_at?.slice(0, 10) || '发布时间未提供'}
                    {' · '}来源 {item.source_label ?? item.publisher}
                    {item.source_type_label ? `（${item.source_type_label}${item.authority_level ? ` · 权威等级 ${item.authority_level}` : ''}）` : ''}
                  </p>
                  {item.summary && <p className="mt-1.5 text-sm text-ink/80">{item.summary}</p>}
                  {item.entities.length > 0 && (
                    <p className="mt-1.5 flex flex-wrap gap-1">
                      {item.entities.map((e) => (
                        <a key={e.id} className="rounded-full bg-vine/10 px-2 py-0.5 text-xs font-semibold text-vine-dark hover:bg-vine hover:text-ivory" href={entityHref(e.id)}>
                          {e.name_zh}
                        </a>
                      ))}
                    </p>
                  )}
                </li>
              ))}
            </ol>
          </section>
        ))
      )}
    </div>
  );
}
