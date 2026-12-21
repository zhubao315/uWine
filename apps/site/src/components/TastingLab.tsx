import { useEffect, useMemo, useRef, useState } from 'react';
import type { Variable } from '../lib/data';
import {
  AROMA_FAMILIES,
  AROMA_INTENSITY,
  FINISH_LENGTH,
  IMPORT_EMPTY_ERROR,
  PALATE_ACIDITY,
  PALATE_BODY,
  PALATE_SWEETNESS,
  PALATE_TANNIN,
  PREFERENCE_PROFILE_MIN_RECORDS,
  SECTION_LABELS,
  TASTING_SCHEMA_VERSION,
  TASTING_STORAGE_KEY,
  VISUAL_CLARITY,
  VISUAL_COLOR,
  VISUAL_INTENSITY,
  buildPreferenceProfile,
  emptyStructuredTasting,
  generateTastingReport,
  hasStructuredContent,
  newRecordId,
  parseImportText,
  parseStoredRecords,
  sanitizeStructuredTasting,
  serializeRecords,
  structuredSummary,
  type StructuredTasting,
  type TastingOption,
  type TastingRecord,
} from '../lib/tasting-lab';
import { buildSensoryRadar } from '../lib/tasting-visuals';
import { SensoryRadarChart } from './tasting/SensoryRadar';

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

function readStoredRaw(): string | null {
  try {
    return localStorage.getItem(TASTING_STORAGE_KEY);
  } catch {
    return null;
  }
}

function downloadBlob(filename: string, text: string, mime: string) {
  const blob = new Blob([text], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

/**
 * Personal tasting lab (Discovery, local-first):
 * records stay in the browser's localStorage — no account, no upload.
 * Entries are personal perception records, never objective quality verdicts.
 * R29 adds structured tasting (visual / aroma / palate / finish), report
 * generation, a small-sample guard on the preference profile, and v3 JSON
 * import/export that stays compatible with legacy v1/v2 data.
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
  const [structured, setStructured] = useState<StructuredTasting>(emptyStructuredTasting);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [filterId, setFilterId] = useState<string>('all');
  const [storageOk, setStorageOk] = useState(true);
  const [notice, setNotice] = useState('');
  const [compareIds, setCompareIds] = useState<string[]>([]);
  const [showReport, setShowReport] = useState(false);
  const [radarId, setRadarId] = useState('');
  const fileRef = useRef<HTMLInputElement | null>(null);

  function toggleCompare(id: string) {
    setCompareIds((prev) => prev.includes(id) ? prev.filter((x) => x !== id) : prev.length >= 2 ? [prev[1], id] : [...prev, id]);
  }

  useEffect(() => {
    setStorageOk(storageAvailable());
    setRecords(parseStoredRecords(readStoredRaw(), validIds));
  }, [validIds]);

  const selected = useMemo(
    () => variables.find((v) => v.id === variableId) ?? variables[0],
    [variables, variableId],
  );

  const visible = useMemo(
    () => (filterId === 'all' ? records : records.filter((r) => r.variableId === filterId)),
    [records, filterId],
  );

  const profile = useMemo(() => buildPreferenceProfile(records), [records]);
  const radarRecord = records.find((r) => r.id === radarId) ?? records[0] ?? null;
  const radar = useMemo(() => buildSensoryRadar(radarRecord), [radarRecord]);
  const report = useMemo(() => generateTastingReport(records, variables), [records, variables]);

  function persist(next: TastingRecord[]) {
    setRecords(next);
    try {
      localStorage.setItem(TASTING_STORAGE_KEY, serializeRecords(next));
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
    setStructured(emptyStructuredTasting());
    setEditingId(null);
  }

  function patchVisual(patch: Partial<StructuredTasting['visual']>) {
    setStructured((prev) => ({ ...prev, visual: { ...prev.visual, ...patch } }));
  }
  function patchAroma(patch: Partial<StructuredTasting['aroma']>) {
    setStructured((prev) => ({ ...prev, aroma: { ...prev.aroma, ...patch } }));
  }
  function patchPalate(patch: Partial<StructuredTasting['palate']>) {
    setStructured((prev) => ({ ...prev, palate: { ...prev.palate, ...patch } }));
  }
  function patchFinish(patch: Partial<StructuredTasting['finish']>) {
    setStructured((prev) => ({ ...prev, finish: { ...prev.finish, ...patch } }));
  }
  function toggleAromaFamily(value: string) {
    setStructured((prev) => {
      const next = new Set(prev.aroma.families);
      if (next.has(value)) next.delete(value);
      else next.add(value);
      return {
        ...prev,
        aroma: {
          ...prev.aroma,
          families: AROMA_FAMILIES.map((o) => o.value).filter((v) => next.has(v)),
        },
      };
    });
  }

  function save(e: React.FormEvent) {
    e.preventDefault();
    const hasContent = Boolean(scenario.trim() || observations.trim()) || hasStructuredContent(structured);
    if (!hasContent) {
      setNotice(IMPORT_EMPTY_ERROR);
      return;
    }
    const structuredPayload = hasStructuredContent(structured) ? structured : undefined;
    const wasEditing = Boolean(editingId);
    if (wasEditing) {
      persist(records.map((r) => (r.id === editingId ? {
        id: r.id,
        createdAt: r.createdAt,
        variableId,
        scenario: scenario.trim(),
        wineIdentity: wineIdentity.trim(),
        conditions: conditions.trim(),
        observations: observations.trim(),
        conclusion: conclusion.trim(),
        experimentKind: source,
        ...(structuredPayload ? { structured: structuredPayload } : {}),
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
        ...(structuredPayload ? { structured: structuredPayload } : {}),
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
    setStructured(sanitizeStructuredTasting(r.structured) ?? emptyStructuredTasting());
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
    downloadBlob('uwine-tasting-records.json', serializeRecords(records), 'application/json');
    setNotice(`已导出 ${records.length} 条记录（schema v${TASTING_SCHEMA_VERSION}，兼容 v1/v2 旧文件）。换设备时用「导入 JSON」恢复。`);
  }

  async function importJson(file: File) {
    let text: string;
    try {
      text = await file.text();
    } catch {
      setNotice('导入失败：无法读取文件内容。');
      return;
    }
    const { accepted, skipped, error } = parseImportText(
      text,
      validIds,
      new Set(records.map((r) => r.id)),
    );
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
    setNotice(`导入成功：新增 ${accepted.length} 条${skipped ? `，跳过 ${skipped} 条不合法/重复记录` : ''}（兼容旧版 v1/v2 记录，保存为 schema v${TASTING_SCHEMA_VERSION}）。`);
  }

  function downloadReport() {
    const fresh = generateTastingReport(records, variables);
    downloadBlob('uwine-tasting-report.md', fresh.markdown, 'text/markdown;charset=utf-8');
    setNotice(`已导出个人品鉴报告（Markdown，${records.length} 条记录）。`);
  }

  const inputCls =
    'w-full rounded border border-sun bg-white/90 px-3 py-2 text-sm text-ink placeholder:text-ink/75 focus:border-vine-dark focus:outline-none';
  const selectOptions = (options: TastingOption[]) => (
    <>
      <option value="">未填</option>
      {options.map((o) => (
        <option key={o.value} value={o.value}>{o.label}</option>
      ))}
    </>
  );

  return (
    <div>
      <form id="tasting-lab-form" onSubmit={save} className="rounded-lg border border-sun bg-white/70 p-6">
        <h2 className="font-display text-xl font-bold text-ink">{editingId ? '编辑品鉴/实验记录' : '新建品鉴/实验记录'}</h2>
        <p className="mt-1 text-xs text-ink/78">
          记录仅保存在本机浏览器（localStorage），不会上传。内容是个人感知，不是客观品质结论。
        </p>
        {!storageOk && (
          <p className="mt-2 rounded bg-danger/10 px-3 py-2 text-xs font-semibold text-danger" role="alert">
            注意：浏览器存储不可用或空间不足，记录仅保存在当前页面内存中，刷新后会丢失。请尽快导出 JSON 备份。
          </p>
        )}
        <p className="mt-1 text-xs text-ink/75">
          数据格式 v{TASTING_SCHEMA_VERSION}；兼容旧版 v1 裸数组 / v2 信封导入。清除浏览器站点数据、隐私模式或换设备都可能丢失本地记录，建议定期导出 JSON 备份。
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

          <fieldset className="rounded border border-sun bg-parchment/40 p-4 md:col-span-2">
            <legend className="px-1 font-display text-base font-bold text-ink">
              结构化品鉴（视觉 / 香气 / 口感 / 余味）
            </legend>
            <p className="text-xs text-ink/78">
              所有字段都可留空；未填显示为「未填」，不做自动推断。感官描述是你自己的感知，不是客观评分。
            </p>
            <div className="mt-3 grid gap-4 md:grid-cols-2">
              <div className="rounded border border-sun/70 bg-white/70 p-3">
                <h3 className="text-sm font-semibold text-vine-dark">{SECTION_LABELS.visual}</h3>
                <div className="mt-2 grid gap-2 sm:grid-cols-3">
                  <label className="text-xs text-ink/80">
                    澄清度
                    <select className={`${inputCls} mt-1`} value={structured.visual.clarity} onChange={(e) => patchVisual({ clarity: e.target.value })}>
                      {selectOptions(VISUAL_CLARITY)}
                    </select>
                  </label>
                  <label className="text-xs text-ink/80">
                    浓度
                    <select className={`${inputCls} mt-1`} value={structured.visual.intensity} onChange={(e) => patchVisual({ intensity: e.target.value })}>
                      {selectOptions(VISUAL_INTENSITY)}
                    </select>
                  </label>
                  <label className="text-xs text-ink/80">
                    颜色
                    <select className={`${inputCls} mt-1`} value={structured.visual.color} onChange={(e) => patchVisual({ color: e.target.value })}>
                      {selectOptions(VISUAL_COLOR)}
                    </select>
                  </label>
                </div>
                <label className="mt-2 block text-xs text-ink/80">
                  视觉备注
                  <input className={`${inputCls} mt-1`} value={structured.visual.notes} onChange={(e) => patchVisual({ notes: e.target.value })} placeholder="如：边缘带石榴红色调（可选）" />
                </label>
              </div>

              <div className="rounded border border-sun/70 bg-white/70 p-3">
                <h3 className="text-sm font-semibold text-vine-dark">{SECTION_LABELS.aroma}</h3>
                <label className="mt-2 block text-xs text-ink/80">
                  香气强度
                  <select className={`${inputCls} mt-1`} value={structured.aroma.intensity} onChange={(e) => patchAroma({ intensity: e.target.value })}>
                    {selectOptions(AROMA_INTENSITY)}
                  </select>
                </label>
                <fieldset className="mt-2">
                  <legend className="text-xs text-ink/80">香气家族（可多选）</legend>
                  <div className="mt-1 flex flex-wrap gap-x-3 gap-y-1">
                    {AROMA_FAMILIES.map((o) => (
                      <label key={o.value} className="flex items-center gap-1 text-xs text-ink/85">
                        <input
                          type="checkbox"
                          checked={structured.aroma.families.includes(o.value)}
                          onChange={() => toggleAromaFamily(o.value)}
                        />
                        {o.label}
                      </label>
                    ))}
                  </div>
                </fieldset>
                <label className="mt-2 block text-xs text-ink/80">
                  香气备注
                  <input className={`${inputCls} mt-1`} value={structured.aroma.notes} onChange={(e) => patchAroma({ notes: e.target.value })} placeholder="如：黑醋栗、雪松（可选）" />
                </label>
              </div>

              <div className="rounded border border-sun/70 bg-white/70 p-3">
                <h3 className="text-sm font-semibold text-vine-dark">{SECTION_LABELS.palate}</h3>
                <div className="mt-2 grid gap-2 sm:grid-cols-2">
                  <label className="text-xs text-ink/80">
                    甜度
                    <select className={`${inputCls} mt-1`} value={structured.palate.sweetness} onChange={(e) => patchPalate({ sweetness: e.target.value })}>
                      {selectOptions(PALATE_SWEETNESS)}
                    </select>
                  </label>
                  <label className="text-xs text-ink/80">
                    酸度
                    <select className={`${inputCls} mt-1`} value={structured.palate.acidity} onChange={(e) => patchPalate({ acidity: e.target.value })}>
                      {selectOptions(PALATE_ACIDITY)}
                    </select>
                  </label>
                  <label className="text-xs text-ink/80">
                    单宁
                    <select className={`${inputCls} mt-1`} value={structured.palate.tannin} onChange={(e) => patchPalate({ tannin: e.target.value })}>
                      {selectOptions(PALATE_TANNIN)}
                    </select>
                  </label>
                  <label className="text-xs text-ink/80">
                    酒体
                    <select className={`${inputCls} mt-1`} value={structured.palate.body} onChange={(e) => patchPalate({ body: e.target.value })}>
                      {selectOptions(PALATE_BODY)}
                    </select>
                  </label>
                </div>
                <label className="mt-2 block text-xs text-ink/80">
                  口感备注
                  <input className={`${inputCls} mt-1`} value={structured.palate.notes} onChange={(e) => patchPalate({ notes: e.target.value })} placeholder="如：单宁细腻、酸度活跃（可选）" />
                </label>
              </div>

              <div className="rounded border border-sun/70 bg-white/70 p-3">
                <h3 className="text-sm font-semibold text-vine-dark">{SECTION_LABELS.finish}</h3>
                <label className="mt-2 block text-xs text-ink/80">
                  余味长度
                  <select className={`${inputCls} mt-1`} value={structured.finish.length} onChange={(e) => patchFinish({ length: e.target.value })}>
                    {selectOptions(FINISH_LENGTH)}
                  </select>
                </label>
                <label className="mt-2 block text-xs text-ink/80">
                  余味备注
                  <input className={`${inputCls} mt-1`} value={structured.finish.notes} onChange={(e) => patchFinish({ notes: e.target.value })} placeholder="如：收尾干净、回甘（可选）" />
                </label>
              </div>
            </div>
          </fieldset>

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
          还没有记录。选一个变量，先写一条实验设计——比如同一瓶酒三温度对照，条件和预期先写下，做完再改成「已做」。结构化品鉴字段可留空，也可按视觉 / 香气 / 口感 / 余味记录个人感知。
        </p>
      ) : visible.length === 0 ? (
        <p className="mt-3 rounded border border-sun bg-white/60 p-4 text-sm text-ink/80">该变量下暂无记录。</p>
      ) : (
        <ul className="mt-3 grid gap-3">
          {visible.map((r) => {
            const v = variables.find((x) => x.id === r.variableId);
            const sections = structuredSummary(r.structured);
            const filledSections = sections.filter((s) => s.filled).length;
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
                    <button type="button" onClick={() => remove(r.id)} className="text-xs text-ink/72 underline hover:text-danger" aria-label="删除记录">
                      删除
                    </button>
                  </span>
                </div>
                <p className="mt-1 text-xs text-ink/75">{r.createdAt}{r.scenario ? ` · ${r.scenario}` : ''}{r.wineIdentity ? ` · ${r.wineIdentity}` : ''}</p>
                {r.conditions && <p className="mt-1"><span className="font-semibold">条件：</span>{r.conditions}</p>}
                {r.observations && <p className="mt-1"><span className="font-semibold">观察：</span>{r.observations}</p>}
                {r.conclusion && <p className="mt-1"><span className="font-semibold">结论：</span>{r.conclusion}</p>}
                {filledSections > 0 ? (
                  <div className="mt-2 rounded border border-sun/70 bg-parchment/50 p-2 text-xs text-ink/80">
                    <p className="font-semibold text-ink/85">结构化品鉴（{filledSections}/4 段已填）</p>
                    <ul className="mt-1 space-y-0.5">
                      {sections.map((s) => (
                        <li key={s.key}>
                          <span className="font-semibold">{s.label}：</span>
                          {s.text}
                        </li>
                      ))}
                    </ul>
                  </div>
                ) : (
                  <p className="mt-2 text-xs text-ink/75">结构化品鉴：未填（仅文字记录）。</p>
                )}
              </li>
            );
          })}
        </ul>
      )}

      <section className="mt-8 rounded-lg border border-sun bg-white/60 p-4" aria-label="感官对照图">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="font-display text-xl font-bold text-ink">感官对照图（单条记录）</h2>
          {records.length > 0 && radarRecord && (
            <label className="text-xs text-ink/75">
              选择记录{' '}
              <select
                className="rounded border border-sun bg-white/90 px-2 py-1 text-sm text-ink"
                value={radarRecord.id}
                onChange={(e) => setRadarId(e.target.value)}
              >
                {records.map((r) => {
                  const v = variables.find((x) => x.id === r.variableId);
                  return (
                    <option key={r.id} value={r.id}>
                      {r.createdAt} · {v ? v.zh : r.variableId}{r.wineIdentity ? ` · ${r.wineIdentity}` : ''}
                    </option>
                  );
                })}
              </select>
            </label>
          )}
        </div>
        {radarRecord ? (
          <div className="mt-3 grid gap-4 md:grid-cols-[340px_1fr] md:items-start">
            <SensoryRadarChart radar={radar} />
            <div>
              <ul className="space-y-1 text-sm">
                {radar.axes.map((a) => (
                  <li key={a.key} className="flex justify-between gap-2 border-b border-sun/40 py-1">
                    <span className="text-ink/80">{a.label}</span>
                    <span className={a.value === null ? 'text-ink/72' : 'font-semibold text-vine-dark'}>{a.display}</span>
                  </li>
                ))}
              </ul>
              <p className="mt-2 text-xs text-ink/75">{radar.disclosure}</p>
            </div>
          </div>
        ) : (
          <p className="mt-2 text-sm text-ink/80">
            还没有记录：保存一条含结构化品鉴字段的记录后，这里会画出你自己的感官对照图（未填维度不会补零）。
          </p>
        )}
      </section>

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
          [
            '结构化品鉴',
            structuredSummary(a.structured).map((s) => `${s.label}：${s.text}`).join(' · '),
            structuredSummary(b.structured).map((s) => `${s.label}：${s.text}`).join(' · '),
          ],
        ];
        return (
          <section className="mt-4 rounded-lg border border-vine-dark/30 bg-parchment p-4" aria-label="品鉴比较">
            <div className="flex items-center justify-between">
              <h3 className="font-display text-base font-bold text-ink">品鉴比较（个人记录对照，非客观评分）</h3>
              <button type="button" onClick={() => setCompareIds([])} className="text-xs text-ink/72 underline hover:text-ink">清除比较</button>
            </div>
            <div className="mt-2 overflow-x-auto">
              <table className="w-full min-w-[560px] border-collapse text-sm">
                <thead><tr className="border-b border-sun text-left text-xs text-ink/78"><th className="py-1 pr-3">维度</th><th className="py-1 pr-3">记录 A</th><th className="py-1">记录 B</th></tr></thead>
                <tbody>
                  {rows.map(([k, x, y]) => (
                    <tr key={k} className="border-b border-sun/40 align-top"><td className="py-1.5 pr-3 font-semibold text-ink/75">{k}</td><td className="py-1.5 pr-3">{x}</td><td className="py-1.5">{y}</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        );
      })()}

      <section className="mt-4 rounded-lg border border-sun bg-white/60 p-4 text-sm" aria-label="个人品鉴报告">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="font-display text-base font-bold text-ink">个人品鉴报告</h3>
            <p className="mt-1 text-xs text-ink/75">
              由本机记录自动汇总为 Markdown 报告（含分段填写覆盖与逐条明细）；仅代表个人感知记录，不构成客观品质评分。
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => setShowReport((v) => !v)}
              className="rounded border border-vine-dark px-3 py-1 text-sm font-semibold text-vine-dark hover:bg-vine hover:text-ivory"
              aria-expanded={showReport}
            >
              {showReport ? '收起报告' : '生成个人品鉴报告'}
            </button>
            {showReport && (
              <button
                type="button"
                onClick={downloadReport}
                className="rounded border border-vine-dark px-3 py-1 text-sm font-semibold text-vine-dark hover:bg-vine hover:text-ivory"
              >
                下载报告 (Markdown)
              </button>
            )}
          </div>
        </div>
        {showReport && (
          <div className="mt-3" role="region" aria-label="品鉴报告内容">
            <p className="text-xs text-ink/78">
              共 {report.totalRecords} 条记录 · 已做 {report.doneRecords} · 设计中 {report.designingRecords} · 结构化四段完整 {report.structuredComplete} 条
            </p>
            <p className="mt-1 text-xs text-ink/78">
              分段填写：视觉 {report.sectionCoverage.visual} · 香气 {report.sectionCoverage.aroma} · 口感 {report.sectionCoverage.palate} · 余味 {report.sectionCoverage.finish}
            </p>
            <pre className="mt-2 max-h-96 overflow-auto whitespace-pre-wrap break-words rounded border border-sun/70 bg-parchment/60 p-3 text-xs text-ink/85">
              {report.markdown}
            </pre>
          </div>
        )}
      </section>

      <section className="mt-4 rounded-lg border border-sun bg-white/60 p-4 text-sm" aria-label="个人偏好画像">
        <h3 className="font-display text-base font-bold text-ink">个人偏好画像（样本阈值 {PREFERENCE_PROFILE_MIN_RECORDS} 条）</h3>
        <p className={`mt-1 text-xs ${profile.sufficient ? 'text-ink/80' : 'font-semibold text-vine-dark'}`} role="status">
          {profile.notice}
        </p>
        {profile.sufficient && (
          <ul className="mt-2 grid gap-1 text-xs text-ink/80 sm:grid-cols-2">
            {profile.dimensions.map((d) => (
              <li key={d.key}>
                <span className="font-semibold text-ink/85">{d.label}：</span>
                {d.filled > 0
                  ? d.counts.map((c) => `${c.label} ${c.count}`).join('、')
                  : '未填（不推断）'}
              </li>
            ))}
          </ul>
        )}
        <p className="mt-2 text-xs text-ink/75">{profile.disclosure}</p>
      </section>

      {records.length >= 2 && (() => {
        const s = preferenceSummary(records, variables);
        return (
          <section className="mt-4 rounded-lg border border-sun bg-white/60 p-4 text-sm" aria-label="个人记录摘要">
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
