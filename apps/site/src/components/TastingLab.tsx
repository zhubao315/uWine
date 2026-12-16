import { useEffect, useMemo, useState } from 'react';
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

const STORAGE_KEY = 'uwine-tasting-records-v1';

function loadRecords(): TastingRecord[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? (JSON.parse(raw) as TastingRecord[]) : [];
  } catch {
    return [];
  }
}

/**
 * Personal tasting lab (Discovery, local-first):
 * records stay in the browser's localStorage — no account, no upload.
 * Entries are personal perception records, never objective quality verdicts.
 */
export default function TastingLab({ variables }: { variables: Variable[] }) {
  const [records, setRecords] = useState<TastingRecord[]>([]);
  const [variableId, setVariableId] = useState(variables[2]?.id ?? variables[0]?.id ?? '');
  const [scenario, setScenario] = useState('');
  const [wineIdentity, setWineIdentity] = useState('');
  const [conditions, setConditions] = useState('');
  const [observations, setObservations] = useState('');
  const [conclusion, setConclusion] = useState('');
  const [source, setSource] = useState<'设计中' | '已做(个人记录)'>('设计中');

  useEffect(() => {
    setRecords(loadRecords());
  }, []);

  const selected = useMemo(
    () => variables.find((v) => v.id === variableId) ?? variables[0],
    [variables, variableId],
  );

  function persist(next: TastingRecord[]) {
    setRecords(next);
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    } catch {
      /* storage full/blocked: keep in-memory only */
    }
  }

  function save(e: React.FormEvent) {
    e.preventDefault();
    if (!scenario.trim() && !observations.trim()) return;
    const rec: TastingRecord = {
      id: `rec-${Date.now()}`,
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
    setObservations('');
    setConclusion('');
  }

  function remove(id: string) {
    persist(records.filter((r) => r.id !== id));
  }

  function exportJson() {
    const blob = new Blob([JSON.stringify(records, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'uwine-tasting-records.json';
    a.click();
    URL.revokeObjectURL(url);
  }

  const inputCls =
    'w-full rounded border border-sun bg-white/90 px-3 py-2 text-sm text-ink placeholder:text-ink/35 focus:border-vine-dark focus:outline-none';

  return (
    <div>
      <form onSubmit={save} className="rounded-lg border border-sun bg-white/70 p-6">
        <h3 className="font-display text-xl font-bold text-ink">新建品鉴/实验记录</h3>
        <p className="mt-1 text-xs text-ink/60">
          记录仅保存在本机浏览器（localStorage），不会上传。内容是个人感知，不是客观品质结论。
        </p>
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
          <p className="mt-3 text-xs text-ink/60">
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
        <button
          type="submit"
          className="mt-4 rounded bg-vine-dark px-5 py-2 font-semibold text-ivory hover:bg-vine"
        >
          保存到本机
        </button>
      </form>

      <div className="mt-8 flex flex-wrap items-center justify-between gap-2">
        <h3 className="font-display text-xl font-bold text-ink">我的记录（{records.length}）</h3>
        {records.length > 0 && (
          <button type="button" onClick={exportJson} className="rounded border border-vine-dark px-3 py-1 text-sm font-semibold text-vine-dark hover:bg-vine hover:text-ivory">
            导出 JSON
          </button>
        )}
      </div>
      {records.length === 0 ? (
        <p className="mt-3 rounded border border-sun bg-white/60 p-4 text-sm text-ink/65">
          还没有记录。选一个变量，先写一条实验设计——比如同一瓶酒三温度对照，条件和预期先写下，做完再改成「已做」。
        </p>
      ) : (
        <ul className="mt-3 grid gap-3">
          {records.map((r) => {
            const v = variables.find((x) => x.id === r.variableId);
            return (
              <li key={r.id} className="rounded-lg border border-sun bg-white/70 p-4 text-sm">
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <p className="font-bold text-ink">
                    {v ? `第 ${String(v.chapter).padStart(2, '0')} 章 · ${v.chapter_name ?? v.zh}` : r.variableId}
                    <span className="ml-2 rounded bg-sun/60 px-1.5 py-0.5 text-[11px] font-semibold text-ink/75">{r.experimentKind}</span>
                  </p>
                  <button type="button" onClick={() => remove(r.id)} className="text-xs text-ink/50 underline hover:text-red-700" aria-label="删除记录">
                    删除
                  </button>
                </div>
                <p className="mt-1 text-xs text-ink/55">{r.createdAt}{r.scenario ? ` · ${r.scenario}` : ''}{r.wineIdentity ? ` · ${r.wineIdentity}` : ''}</p>
                {r.conditions && <p className="mt-1"><span className="font-semibold">条件：</span>{r.conditions}</p>}
                {r.observations && <p className="mt-1"><span className="font-semibold">观察：</span>{r.observations}</p>}
                {r.conclusion && <p className="mt-1"><span className="font-semibold">结论：</span>{r.conclusion}</p>}
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}
