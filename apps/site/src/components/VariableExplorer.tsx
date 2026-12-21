import { useMemo, useState } from 'react';
import type { Variable } from '../lib/data';
import { variableCode } from '../lib/variables-visual';

const CONCEPTS = ['全部', '核心变量', '背景变量', '实验方法', '决策场景'] as const;

function matchesConcept(v: Variable, filter: string): boolean {
  if (filter === '全部') return true;
  return v.concept.startsWith(filter);
}

export default function VariableExplorer({ variables }: { variables: Variable[] }) {
  const [concept, setConcept] = useState<string>('全部');
  const [layer, setLayer] = useState<string>('全部');
  const [selectedId, setSelectedId] = useState<string>(variables[0]?.id ?? '');

  const filtered = useMemo(
    () =>
      variables.filter(
        (v) => matchesConcept(v, concept) && (layer === '全部' || v.control.startsWith(layer)),
      ),
    [variables, concept, layer],
  );

  const selected = variables.find((v) => v.id === selectedId) ?? variables[0];

  return (
    <div>
      <div className="flex flex-wrap gap-3" role="group" aria-label="按概念筛选">
        <label className="text-sm">
          <span className="mr-2 font-semibold text-ink">概念抽屉</span>
          <select
            className="min-h-[44px] rounded border border-sun bg-white px-2 py-2.5"
            value={concept}
            onChange={(e) => setConcept(e.target.value)}
          >
            {CONCEPTS.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </label>
        <label className="text-sm">
          <span className="mr-2 font-semibold text-ink">可控层级</span>
          <select
            className="min-h-[44px] rounded border border-sun bg-white px-2 py-2.5"
            value={layer}
            onChange={(e) => setLayer(e.target.value)}
          >
            {['全部', 'A', 'B', 'C'].map((c) => (
              <option key={c} value={c}>{c === '全部' ? '全部层级' : `${c} 层`}</option>
            ))}
          </select>
        </label>
        <span className="ml-auto text-sm text-ink/75">显示 {filtered.length} / 12 个章节变量</span>
      </div>

      <div className="mt-5 grid gap-6 lg:grid-cols-5">
        <ol className="grid gap-2 sm:grid-cols-2 lg:col-span-3 lg:grid-cols-3" aria-label="变量列表">
          {filtered.map((v) => (
            <li key={v.id} id={`v-${v.id}`}>
              <button
                type="button"
                onClick={() => setSelectedId(v.id)}
                aria-pressed={selected?.id === v.id}
                className={`min-h-[44px] w-full rounded border p-3 text-left transition hover:-translate-y-px ${
                  selected?.id === v.id
                    ? 'border-vine-dark bg-vine-dark text-ivory shadow'
                    : 'border-sun/70 bg-white/80 hover:border-vine-dark'
                }`}
              >
                <span className="block text-xs font-bold uppercase tracking-wider opacity-70">
                  {variableCode(v).code} · Ch.{v.chapter} · {v.control}
                </span>
                <span className="mt-1 block font-display text-lg font-bold">{v.chapter_name ?? v.zh}</span>
                <span className="block text-xs opacity-80">{v.en}</span>
                <span className="mt-1 block text-xs opacity-80">{v.concept}</span>
              </button>
            </li>
          ))}
          {filtered.length === 0 && (
            <li className="text-sm text-ink/75">该组合下没有变量。方法与场景不应冒充变量，请放宽筛选。</li>
          )}
        </ol>

        {selected && (
          <section className="rounded-lg border border-sun bg-white/80 p-5 lg:col-span-2" aria-live="polite">
            <h3 className="font-display text-2xl font-bold text-ink">{selected.chapter_name ?? selected.zh}</h3>
            <p className="mt-1 text-sm text-ink/78">第 {selected.chapter} 章 · {selected.concept} · {selected.control} 层</p>
            {selected.chapter_name && selected.chapter_name !== selected.zh && (
              <p className="text-xs text-ink/72">统一规范标准名：{selected.zh}</p>
            )}
            <p className="text-sm text-ink/78">{selected.en}</p>
            <dl className="mt-4 space-y-3 text-sm">
              <div>
                <dt className="font-semibold text-vine-dark">严谨定义</dt>
                <dd className="text-ink/85">{selected.definition}</dd>
              </div>
              <div>
                <dt className="font-semibold text-vine-dark">通俗解释</dt>
                <dd className="text-ink/85">{selected.plain}</dd>
              </div>
              <div>
                <dt className="font-semibold text-vine-dark">观察与记录</dt>
                <dd className="text-ink/85">{selected.observation}</dd>
              </div>
              <div>
                <dt className="font-semibold text-vine-dark">对照实验</dt>
                <dd className="text-ink/85">{selected.experiment}</dd>
              </div>
              <div>
                <dt className="font-semibold text-vine-dark">生活场景</dt>
                <dd className="text-ink/85">{selected.scene}</dd>
              </div>
              <div>
                <dt className="font-semibold text-vine-dark">出处</dt>
                <dd className="text-xs text-ink/78">{selected.source_note}（状态：{selected.status}）</dd>
              </div>
            </dl>
          </section>
        )}
      </div>
    </div>
  );
}
