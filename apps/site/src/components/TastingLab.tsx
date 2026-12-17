import { useEffect, useMemo, useRef, useState } from 'react';
import type { Variable } from '../lib/data';

interface TastingRecord {
  id: string;
  createdAt: string;
  variableId: string;
  scenario: string;
  wineIdentity: string;
  conditions: string;
  observations: string;
  conclusion: string;
  experimentKind: '设计中' | '已做(个人记录)';
}

/** Personal preference summary derived purely from the user's own records —
 *  NOT an objective quality judgment (per product principle). */
function preferenceSummary(records: TastingRecord[], variables: { id: string; zh: string; chapter: number }[]) {
  const byVariable = new Map<string, number>();
  let done = 0;
  for (const r of records) {
    byVariable.set(r.variableId, (byVariable.get(r.variableId) ?? 0) + 1);
    if (r.experimentKind === '已做(个人记录)') done += 1;
  }
  const top = [...byVariable.entries()]
    .sort((a, b) => b[1] - a[1])
    .slice(0, 5)
    .map(([id, n]) => {
      const v = variables.find((x) => x.id === id);
      return { label: v ? `第 ${String(v.chapter).padStart(2, '0')} 章 · ${v.zh}` : id, count: n };
    });
  return { total: records.length, done, designing: records.length - done, top };
}

const STORAGE_KEY = 'uwine-tasting-records-v1';
const SCHEMA_VERSION = 2;

interface ExportEnvelope {
  schemaVersion: number;
  exportedAt: string;
  records: TastingRecord[];
}

function newRecordId(): string {
  const c = (globalThis as { crypto?: Crypto }).crypto;
  if (c && typeof c.randomUUID === 'function') return `rec-${c.randomUUID()}`;
  return `rec-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
}

function storageAvailable(): boolean {
  try {
    const probe = '__uwine_probe__';
    localStorage.setItem(probe, '1');
    localStorage.removeItem(probe);
    return true;
  } catch {
    return false;
  }
}

/** Accept v2 envelope or legacy v1 bare array; drop malformed entries. */
function loadRecords(validVariableIds: Set<string>): TastingRecord[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    const list = Array.isArray(parsed)
      ? parsed
      : (parsed as ExportEnvelope)?.records;
    if (!Array.isArray(list)) return [];
    return list.filter(
      (r): r is TastingRecord =>
        typeof r === 'object' && r !== null &&
        typeof (r as TastingRecord).id === 'string' &&
        validVariableIds.has((r as TastingRecord).variableId),
    );
  } catch {
    return [];
  }
}

function validateImport(
  parsed: unknown,
  validVariableIds: Set<string>,
  existingIds: Set<string>,
): { accepted: TastingRecord[]; skipped: number; error?: string } {
  const list = Array.isArray(parsed)
    ? parsed
    : (parsed as ExportEnvelope)?.records;
  if (!Array.isArray(list)) {
    return { accepted: [], skipped: 0, error: '文件格式不正确：应为 uWine 导出的 JSON（顶层 records 数组）。' };
  }
  const accepted: TastingRecord[] = [];
  const seen = new Set(existingIds);
  let skipped = 0;
  for (const item of list) {
    if (typeof item !== 'object' || item === null) { skipped += 1; continue; }
    const r = item as Partial<TastingRecord>;
    const variableId = typeof r.variableId === 'string' ? r.variableId : '';
    const createdAt = typeof r.createdAt === 'string' ? r.createdAt : '';
    const observations = typeof r.observations === 'string' ? r.observations : '';
    const scenario = typeof r.scenario === 'string' ? r.scenario : '';
    if (!validVariableIds.has(variableId) || !/^\d{4}-\d{2}-\d{2}/.test(createdAt) || (!scenario.trim() && !observations.trim())) {
      skipped += 1;
      continue;
    }
    const id = typeof r.id === 'string' && r.id.trim() ? r.id : newRecordId();
    if (seen.has(id)) { skipped += 1; continue; }
    seen.add(id);
    accepted.push({
      id,
      createdAt: createdAt.slice(0, 10),
      variableId,
      scenario: scenario.trim(),
      wineIdentity: typeof r.wineIdentity === 'string' ? r.wineIdentity.trim() : '',
      conditions: typeof r.conditions === 'string' ? r.conditions.trim() : '',
      observations: observations.trim(),
      conclusion: typeof r.conclusion === 'string' ? r.conclusion.trim() : '',
      experimentKind: r.experimentKind === '已做(个人记录)' ? '已做(个人记录)' : '设计中',
    });
  }
  return { accepted, skipped };
}

/**
 * Personal tasting lab (Discovery, local-first):
 * records stay in the browser's localStorage — no account, no upload.
 * Entries are personal perception records, never objective quality verdicts.
 */
export default function TastingLab({ variables }: { variables: Variable[] }) {
  const validIds = useMemo(() => new Set(variables.map((v) => v.id)), [variables]);
  const [records, setRecords] = useState<TastingRecord[]>([]);
  const [variableId, setVariableId] = useState(variables[2]?.id ?? variables[0]?.id ?? '');
  const [scenario, setScenario] = useState('');
  const [wineIdentity, setWineIdentity] = useState('');
  const [conditions, setConditions] = useState('');
  const [observations, setObservations] = useState('');
  const [conclusion, setConclusion] = useState('');
  const [source, setSource] = useState<'设计中' | '已做(个人记录)'>('设计中');
  const [editingId, setEditingId] = useState<string | null>(null);
  const [filterId, setFilterId] = useState<string>('all');
  const [storageOk, setStorageOk] = useState(true);
  const [notice, setNotice] = useState('');
  const [compareIds, setCompareIds] = useState<string[]>([]);
  const fileRef = useRef<HTMLInputElement | null>(null);

  function toggleCompare(id: string) {
    setCompareIds((prev) => prev.includes(id) ? prev.filter((x) => x !== id) : prev.length >= 2 ? [prev[1], id] : [...prev, id]);
  }

  useEffect(() => {
    setStorageOk(storageAvailable());
    setRecords(loadRecords(validIds));
  }, [validIds]);

  const selected = useMemo(
    () => variables.find((v) => v.id === variableId) ?? variables[0],
    [variables, variableId],
  );

  const visible = useMemo(
    () => (filterId === 'all' ? records : records.filter((r) => r.variableId === filterId)),
    [records, filterId],
  );

  function persist(next: TastingRecord[]) {
    setRecords(next);
    try {
      const payload: ExportEnvelope = {
        schemaVersion: SCHEMA_VERSION,
        exportedAt: new Date().toISOString(),
        records: next,
      };
      localStorage.setItem(STORAGE_KEY, JSON.stringify(payload));
      setStorageOk(true);
    } catch {
      // Quota exceeded / blocked: keep in-memory only and say so loudly.
      setStorageOk(false);
    }
  }

  function resetForm() {
    setScenario('');
    setWineIdentity('');
    setConditions('');
    setObservations('');
    setConclusion('');
    setSource('设计中');
    setEditingId(null);
  }

  function save(e: React.FormEvent) {
    e.preventDefault();
    if (!scenario.trim() && !observations.trim()) {
      setNotice('请至少填写场景或个人观察。');
      return;
    }
    const wasEditing = Boolean(editingId);
    if (wasEditing) {
      persist(records.map((r) => (r.id === editingId ? {
        ...r, variableId, scenario: scenario.trim(), wineIdentity: wineIdentity.trim(),
        conditions: conditions.trim(), observations: observations.trim(),
        conclusion: conclusion.trim(), experimentKind: source,
      } : r)));
      setEditingId(null);
    } else {
      const rec: TastingRecord = {
        id: newRecordId(),
        createdAt: new Date().toISOString().slice(0, 10),
        variableId,
        scenario: scenario.trim(),
        wineIdentity: wineIdentity.trim(),
        conditions: conditions.trim(),
        observations: observations.trim(),
        conclusion: conclusion.trim(),
        experimentKind: source,
      };
      persist([rec, ...records]);
    }
    // Confirm the write. Clearing the notice here left the user with a form
    // that silently emptied and no way to tell whether anything was saved.
    setNotice(wasEditing ? '已更新。' : '已记录。');
    setObservations('');
    setConclusion('');
  }

  function startEdit(r: TastingRecord) {
    setEditingId(r.id);
    setVariableId(r.variableId);
    setScenario(r.scenario);
    setWineIdentity(r.wineIdentity);
    setConditions(r.conditions);
    setObservations(r.observations);
    setConclusion(r.conclusion);
    setSource(r.experimentKind);
    document.getElementById('tasting-lab-form')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  function remove(id: string) {
    if (!window.confirm('确定删除这条记录？删除后无法恢复（可先导出 JSON 备份）。')) return;
    persist(records.filter((r) => r.id !== id));
    if (editingId === id) resetForm();
  }

  function exportJson() {
    if (records.length === 0) {
      setNotice('还没有可导出的记录：先保存一条，内容会以 JSON 下载备份。');
      return;
    }
    const payload: ExportEnvelope = {
      schemaVersion: SCHEMA_VERSION,
      exportedAt: new Date().toISOString(),
      records,
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'uwine-tasting-records.json';
    a.click();
    URL.revokeObjectURL(url);
    setNotice(`已导出 ${records.length} 条记录。换设备时用「导入 JSON」恢复。`);
  }

  async function importJson(file: File) {
    let parsed: unknown;
    try {
      parsed = JSON.parse(await file.text());
    } catch {
      setNotice('导入失败：文件不是合法的 JSON。');
      return;
    }
    const { accepted, skipped, error } = validateImport(parsed, validIds, new Set(records.map((r) => r.id)));
    if (error) {
      setNotice(`导入失败：${error}`);
      return;
    }
    if (accepted.length === 0) {
      setNotice(`导入完成：没有新增记录（${skipped} 条因变量无效、日期不合法、内容为空或已存在而跳过）。`);
      return;
    }
    persist([...accepted, ...records]);
    setFilterId('all');
    setNotice(`导入成功：新增 ${accepted.length} 条${skipped ? `，跳过 ${skipped} 条不合法/重复记录` : ''}。`);
  }

  const inputCls =
    'w-full rounded border border-sun bg-white/90 px-3 py-2 text-sm text-ink placeholder:text-ink/75 focus:border-vine-dark focus:outline-none';

  return (
    <div>
      <form id="tasting-lab-form" onSubmit={save} className="rounded-lg border border-sun bg-white/70 p-6">
        <h2 className="font-display text-xl font-bold text-ink">{editingId ? '编辑品鉴/实验记录' : '新建品鉴/实验记录'}</h2>
        <p className="mt-1 text-xs text-ink/78">
          记录仅保存在本机浏览器（localStorage），不会上传。内容是个人感知，不是客观品质结论。
        </p>
        {!storageOk && (
          <p className="mt-2 rounded bg-red-50 px-3 py-2 text-xs font-semibold text-red-800" role="alert">
            注意：浏览器存储不可用或空间不足，记录仅保存在当前页面内存中，刷新后会丢失。请尽快导出 JSON 备份。
          </p>
        )}
        <p className="mt-1 text-xs text-ink/75">
          数据格式 v{SCHEMA_VERSION}；清除浏览器站点数据、隐私模式或换设备都可能丢失本地记录，建议定期导出 JSON 备份。
        </p>
        {notice && <p className="mt-2 text-sm font-semibold text-vine-dark" role="status">{notice}</p>}
        <div className="mt-4 grid gap-4 md:grid-cols-2">
          <label className="text-sm">
            <span className="mb-1 block font-semibold text-ink">聚焦变量（12 变量之一）</span>
            <select className={inputCls} value={variableId} onChange={(e) => setVariableId(e.target.value)}>
              {variables.map((v) => (
                <option key={v.id} value={v.id}>
                  第 {String(v.chapter).padStart(2, '0')} 章 · {v.chapter_name ?? v.zh}
                </option>
              ))}
            </select>
          </label>
          <label className="text-sm">
            <span className="mb-1 block font-semibold text-ink">记录性质</span>
            <select
              className={inputCls}
              value={source}
              onChange={(e) => setSource(e.target.value as '设计中' | '已做(个人记录)')}
            >
              <option value="设计中">实验设计（尚未做）</option>
              <option value="已做(个人记录)">已做（个人记录）</option>
            </select>
          </label>
          <label className="text-sm">
            <span className="mb-1 block font-semibold text-ink">场景坐标</span>
            <input className={inputCls} value={scenario} onChange={(e) => setScenario(e.target.value)} placeholder="如：朋友聚餐 / 独自晚餐 / 酒展" />
          </label>
          <label className="text-sm">
            <span className="mb-1 block font-semibold text-ink">酒款身份（可选）</span>
            <input className={inputCls} value={wineIdentity} onChange={(e) => setWineIdentity(e.target.value)} placeholder="品种 / 产区 / 年份（不知道可留空）" />
          </label>
          <label className="text-sm md:col-span-2">
            <span className="mb-1 block font-semibold text-ink">实验条件（控制了什么）</span>
            <input
              className={inputCls}
              value={conditions}
              onChange={(e) => setConditions(e.target.value)}
              placeholder={selected ? `参考：${selected.experiment}；如三温度 8/14/22℃` : ''}
            />
          </label>
          <label className="text-sm md:col-span-2">
            <span className="mb-1 block font-semibold text-ink">个人观察</span>
            <textarea className={inputCls} rows={3} value={observations} onChange={(e) => setObservations(e.target.value)} placeholder="香气、酸度、单宁触感、酒体等个人感知（用你自己的词）" />
          </label>
          <label className="text-sm md:col-span-2">
            <span className="mb-1 block font-semibold text-ink">个人结论</span>
            <input className={inputCls} value={conclusion} onChange={(e) => setConclusion(e.target.value)} placeholder="下一次我会改哪个变量？" />
          </label>
        </div>
        {selected && (
          <p className="mt-3 text-xs text-ink/78">
            该变量对照实验：{selected.experiment} · 场景：{selected.scene}
          </p>
        )}
        <button
          type="button"
          onClick={() =>
            setConditions(
              `实验：${selected?.experiment ?? ''}。控制变量：温度/时间/杯型保持一致；改变变量：____；每轮记录：香气/酸度/单宁触感/酒体/个人喜好。`,
            )
          }
          className="mt-3 rounded border border-vine-dark px-3 py-1.5 text-xs font-semibold text-vine-dark hover:bg-vine hover:text-ivory"
        >
          填入实验模板
        </button>
        <div className="mt-4 flex flex-wrap items-center gap-3">
          <button
            type="submit"
            className="rounded bg-vine-dark px-5 py-2 font-semibold text-ivory hover:bg-vine"
          >
            {editingId ? '保存修改到本机' : '保存到本机'}
          </button>
          {editingId && (
            <button type="button" onClick={resetForm} className="rounded border border-sun px-4 py-2 text-sm font-semibold text-ink/75 hover:border-vine-dark">
              取消编辑
            </button>
          )}
        </div>
      </form>

      <div className="mt-8 flex flex-wrap items-center justify-between gap-2">
        <h2 className="font-display text-xl font-bold text-ink">我的记录（{records.length}）</h2>
        <div className="flex flex-wrap items-center gap-2">
          <label className="text-xs text-ink/75">
            按变量筛选{' '}
            <select className="rounded border border-sun bg-white/90 px-2 py-1 text-sm" value={filterId} onChange={(e) => setFilterId(e.target.value)}>
              <option value="all">全部变量</option>
              {variables.map((v) => (
                <option key={v.id} value={v.id}>第 {String(v.chapter).padStart(2, '0')} 章 · {v.chapter_name ?? v.zh}</option>
              ))}
            </select>
          </label>
          <button type="button" onClick={exportJson} className="rounded border border-vine-dark px-3 py-1 text-sm font-semibold text-vine-dark hover:bg-vine hover:text-ivory">
            导出 JSON
          </button>
          <button type="button" onClick={() => fileRef.current?.click()} className="rounded border border-vine-dark px-3 py-1 text-sm font-semibold text-vine-dark hover:bg-vine hover:text-ivory">
            导入 JSON
          </button>
          <input
            ref={fileRef}
            type="file"
            accept="application/json,.json"
            className="hidden"
            aria-label="导入品鉴记录 JSON 文件"
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) void importJson(f);
              e.target.value = '';
            }}
          />
        </div>
      </div>
      {records.length === 0 ? (
        <p className="mt-3 rounded border border-sun bg-white/60 p-4 text-sm text-ink/80">
          还没有记录。选一个变量，先写一条实验设计——比如同一瓶酒三温度对照，条件和预期先写下，做完再改成「已做」。
        </p>
      ) : visible.length === 0 ? (
        <p className="mt-3 rounded border border-sun bg-white/60 p-4 text-sm text-ink/80">该变量下暂无记录。</p>
      ) : (
        <ul className="mt-3 grid gap-3">
          {visible.map((r) => {
            const v = variables.find((x) => x.id === r.variableId);
            return (
              <li key={r.id} className="rounded-lg border border-sun bg-white/70 p-4 text-sm">
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <p className="font-bold text-ink">
                    {v ? `第 ${String(v.chapter).padStart(2, '0')} 章 · ${v.chapter_name ?? v.zh}` : r.variableId}
                    <span className="ml-2 rounded bg-sun/60 px-1.5 py-0.5 text-[11px] font-semibold text-ink/75">{r.experimentKind}</span>
                  </p>
                  <span className="flex gap-3">
                    <button type="button" onClick={() => toggleCompare(r.id)} className={`text-xs font-semibold underline ${compareIds.includes(r.id) ? 'text-vine-dark' : 'text-ink/72 hover:text-vine-dark'}`} aria-label={compareIds.includes(r.id) ? '取消比较' : '加入比较'} aria-pressed={compareIds.includes(r.id)}>
                      {compareIds.includes(r.id) ? '✓ 比较中' : '比较'}
                    </button>
                    <button type="button" onClick={() => startEdit(r)} className="text-xs font-semibold text-vine-dark underline hover:text-ink" aria-label="编辑记录">
                      编辑
                    </button>
                    <button type="button" onClick={() => remove(r.id)} className="text-xs text-ink/72 underline hover:text-red-700" aria-label="删除记录">
                      删除
                    </button>
                  </span>
                </div>
                <p className="mt-1 text-xs text-ink/75">{r.createdAt}{r.scenario ? ` · ${r.scenario}` : ''}{r.wineIdentity ? ` · ${r.wineIdentity}` : ''}</p>
                {r.conditions && <p className="mt-1"><span className="font-semibold">条件：</span>{r.conditions}</p>}
                {r.observations && <p className="mt-1"><span className="font-semibold">观察：</span>{r.observations}</p>}
                {r.conclusion && <p className="mt-1"><span className="font-semibold">结论：</span>{r.conclusion}</p>}
              </li>
            );
          })}
        </ul>
      )}

      {compareIds.length === 2 && (() => {
        const a = records.find((r) => r.id === compareIds[0]);
        const b = records.find((r) => r.id === compareIds[1]);
        if (!a || !b) return null;
        const va = variables.find((x) => x.id === a.variableId);
        const vb = variables.find((x) => x.id === b.variableId);
        const rows: [string, string, string][] = [
          ['变量', va ? `第 ${String(va.chapter).padStart(2, '0')} 章 · ${va.zh}` : a.variableId, vb ? `第 ${String(vb.chapter).padStart(2, '0')} 章 · ${vb.zh}` : b.variableId],
          ['状态', a.experimentKind, b.experimentKind],
          ['时间', a.createdAt, b.createdAt],
          ['场景', a.scenario || '—', b.scenario || '—'],
          ['酒款', a.wineIdentity || '—', b.wineIdentity || '—'],
          ['条件', a.conditions || '—', b.conditions || '—'],
          ['观察', a.observations || '—', b.observations || '—'],
          ['结论', a.conclusion || '—', b.conclusion || '—'],
        ];
        return (
          <section className="mt-4 rounded-lg border border-vine-dark/30 bg-parchment p-4" aria-label="品鉴比较">
            <div className="flex items-center justify-between">
              <h3 className="font-display text-base font-bold text-ink">品鉴比较（个人记录对照，非客观评分）</h3>
              <button type="button" onClick={() => setCompareIds([])} className="text-xs text-ink/72 underline hover:text-ink">清除比较</button>
            </div>
            <table className="mt-2 w-full border-collapse text-sm">
              <thead><tr className="border-b border-sun text-left text-xs text-ink/78"><th className="py-1 pr-3">维度</th><th className="py-1 pr-3">记录 A</th><th className="py-1">记录 B</th></tr></thead>
              <tbody>
                {rows.map(([k, x, y]) => (
                  <tr key={k} className="border-b border-sun/40 align-top"><td className="py-1.5 pr-3 font-semibold text-ink/75">{k}</td><td className="py-1.5 pr-3">{x}</td><td className="py-1.5">{y}</td></tr>
                ))}
              </tbody>
            </table>
          </section>
        );
      })()}

      {records.length >= 2 && (() => {
        const s = preferenceSummary(records, variables);
        return (
          <section className="mt-4 rounded-lg border border-sun bg-white/60 p-4 text-sm" aria-label="个人偏好摘要">
            <h3 className="font-display text-base font-bold text-ink">个人记录摘要</h3>
            <p className="mt-1 text-ink/75">共 {s.total} 条记录 · 已做 {s.done} · 设计中 {s.designing}（仅统计你自己的记录，不构成客观品质评价）</p>
            {s.top.length > 0 && (
              <p className="mt-1 text-ink/75">记录最多的变量：{s.top.map((t) => `${t.label}（${t.count} 条）`).join('、')}</p>
            )}
          </section>
        );
      })()}
    </div>
  );
}
