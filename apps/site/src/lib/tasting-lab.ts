/**
 * Tasting Lab local-first data layer (R29).
 *
 * Single source of truth for the structured tasting schema, legacy storage /
 * JSON compatibility (v1 bare array, v2 envelope, v3 structured envelope),
 * import validation, report generation and the preference-profile sample
 * guard. Pure functions only: no DOM, no network, no storage side effects, so
 * the whole module is covered by Node tests.
 *
 * Honesty rules:
 * - Records are personal perceptions, never objective quality scores.
 * - Missing structured fields stay blank ("未填"); nothing is inferred.
 * - Preference profile is refused below PREFERENCE_PROFILE_MIN_RECORDS and
 *   still disclosed as personal statistics when sufficient.
 */

export const TASTING_STORAGE_KEY = 'uwine-tasting-records-v1';
export const TASTING_SCHEMA_VERSION = 3;
export const PREFERENCE_PROFILE_MIN_RECORDS = 5;

export interface TastingOption {
  value: string;
  label: string;
}

export interface StructuredTasting {
  visual: {
    clarity: string;
    intensity: string;
    color: string;
    notes: string;
  };
  aroma: {
    intensity: string;
    families: string[];
    notes: string;
  };
  palate: {
    sweetness: string;
    acidity: string;
    tannin: string;
    body: string;
    notes: string;
  };
  finish: {
    length: string;
    notes: string;
  };
}

export interface TastingRecord {
  id: string;
  createdAt: string;
  variableId: string;
  scenario: string;
  wineIdentity: string;
  conditions: string;
  observations: string;
  conclusion: string;
  experimentKind: '设计中' | '已做(个人记录)';
  structured?: StructuredTasting;
}

export interface ExportEnvelope {
  schemaVersion: number;
  exportedAt: string;
  records: TastingRecord[];
}

export interface ImportValidationResult {
  accepted: TastingRecord[];
  skipped: number;
  error?: string;
}

export interface VariableLite {
  id: string;
  zh: string;
  chapter: number;
  chapter_name?: string;
}

export const SECTION_KEYS = ['visual', 'aroma', 'palate', 'finish'] as const;
export type TastingSectionKey = (typeof SECTION_KEYS)[number];

export const SECTION_LABELS: Record<TastingSectionKey, string> = {
  visual: '视觉',
  aroma: '香气',
  palate: '口感',
  finish: '余味',
};

export const VISUAL_CLARITY: TastingOption[] = [
  { value: 'clear', label: '清澈' },
  { value: 'slightly_hazy', label: '微浊' },
  { value: 'hazy', label: '浑浊' },
];

export const VISUAL_INTENSITY: TastingOption[] = [
  { value: 'pale', label: '浅' },
  { value: 'medium', label: '中' },
  { value: 'deep', label: '深' },
];

export const VISUAL_COLOR: TastingOption[] = [
  { value: 'purple', label: '紫红' },
  { value: 'ruby', label: '宝石红' },
  { value: 'garnet', label: '石榴红' },
  { value: 'rose', label: '粉红' },
  { value: 'straw', label: '稻草黄' },
  { value: 'gold', label: '金黄' },
  { value: 'amber', label: '琥珀' },
];

export const AROMA_INTENSITY: TastingOption[] = [
  { value: 'low', label: '弱' },
  { value: 'medium', label: '中' },
  { value: 'high', label: '强' },
];

export const AROMA_FAMILIES: TastingOption[] = [
  { value: 'fruit', label: '果香' },
  { value: 'floral', label: '花香' },
  { value: 'herbal', label: '草本/植物' },
  { value: 'spice', label: '香料' },
  { value: 'oak', label: '橡木/烘烤' },
  { value: 'mineral', label: '矿物' },
  { value: 'earth', label: '泥土/动物' },
  { value: 'aged', label: '陈年/氧化' },
];

export const PALATE_SWEETNESS: TastingOption[] = [
  { value: 'dry', label: '干型' },
  { value: 'off_dry', label: '半干' },
  { value: 'medium', label: '半甜' },
  { value: 'sweet', label: '甜型' },
];

export const PALATE_ACIDITY: TastingOption[] = [
  { value: 'low', label: '低' },
  { value: 'medium', label: '中' },
  { value: 'high', label: '高' },
];

export const PALATE_TANNIN: TastingOption[] = [
  { value: 'none', label: '无/未感知' },
  { value: 'low', label: '低' },
  { value: 'medium', label: '中' },
  { value: 'high', label: '高' },
];

export const PALATE_BODY: TastingOption[] = [
  { value: 'light', label: '轻盈' },
  { value: 'medium', label: '中等' },
  { value: 'full', label: '饱满' },
];

export const FINISH_LENGTH: TastingOption[] = [
  { value: 'short', label: '短' },
  { value: 'medium', label: '中' },
  { value: 'long', label: '长' },
];

export const IMPORT_EMPTY_ERROR = '请至少填写场景、个人观察或任一结构化品鉴字段。';
export const REPORT_DISCLOSURE =
  '本报告由本机品鉴记录自动汇总，仅代表个人感知记录，不构成客观品质评分、医疗建议或购买建议；未填字段标为「未填」，不推断缺失数据。';
export const PREFERENCE_PROFILE_DISCLOSURE =
  '偏好画像仅由用户本机结构化品鉴记录统计得出，未填字段不计入、不推断；结果是个人记录统计，不是客观品质评价，也不代表葡萄酒本身的风格结论。';

function optionLabel(options: TastingOption[], value: string): string {
  const found = options.find((o) => o.value === value);
  return found ? found.label : '未填';
}

function validValue(options: TastingOption[], value: unknown): string {
  if (typeof value !== 'string') return '';
  return options.some((o) => o.value === value) ? value : '';
}

function cleanText(value: unknown): string {
  return typeof value === 'string' ? value.trim() : '';
}

export function emptyStructuredTasting(): StructuredTasting {
  return {
    visual: { clarity: '', intensity: '', color: '', notes: '' },
    aroma: { intensity: '', families: [], notes: '' },
    palate: { sweetness: '', acidity: '', tannin: '', body: '', notes: '' },
    finish: { length: '', notes: '' },
  };
}

/** Sanitize arbitrary input into a known-vocabulary structured object. */
export function sanitizeStructuredTasting(input: unknown): StructuredTasting | undefined {
  if (typeof input !== 'object' || input === null) return undefined;
  const raw = input as Record<string, unknown>;
  const getBlock = (key: string): Record<string, unknown> => {
    const block = raw[key];
    return typeof block === 'object' && block !== null ? (block as Record<string, unknown>) : {};
  };
  const visual = getBlock('visual');
  const aroma = getBlock('aroma');
  const palate = getBlock('palate');
  const finish = getBlock('finish');
  const familySet = new Set(AROMA_FAMILIES.map((o) => o.value));
  const rawFamilies = Array.isArray(aroma.families) ? aroma.families : [];
  const families = AROMA_FAMILIES.map((o) => o.value).filter(
    (v) => rawFamilies.includes(v) && familySet.has(v),
  );
  const clean: StructuredTasting = {
    visual: {
      clarity: validValue(VISUAL_CLARITY, visual.clarity),
      intensity: validValue(VISUAL_INTENSITY, visual.intensity),
      color: validValue(VISUAL_COLOR, visual.color),
      notes: cleanText(visual.notes),
    },
    aroma: {
      intensity: validValue(AROMA_INTENSITY, aroma.intensity),
      families,
      notes: cleanText(aroma.notes),
    },
    palate: {
      sweetness: validValue(PALATE_SWEETNESS, palate.sweetness),
      acidity: validValue(PALATE_ACIDITY, palate.acidity),
      tannin: validValue(PALATE_TANNIN, palate.tannin),
      body: validValue(PALATE_BODY, palate.body),
      notes: cleanText(palate.notes),
    },
    finish: {
      length: validValue(FINISH_LENGTH, finish.length),
      notes: cleanText(finish.notes),
    },
  };
  return hasStructuredContent(clean) ? clean : undefined;
}

export function hasStructuredContent(s: StructuredTasting | undefined): boolean {
  if (!s) return false;
  return SECTION_KEYS.some((key) => sectionFilled(s, key));
}

function sectionFilled(s: StructuredTasting, key: TastingSectionKey): boolean {
  if (key === 'visual') {
    return Boolean(s.visual.clarity || s.visual.intensity || s.visual.color || s.visual.notes);
  }
  if (key === 'aroma') {
    return Boolean(s.aroma.intensity || s.aroma.families.length > 0 || s.aroma.notes);
  }
  if (key === 'palate') {
    return Boolean(
      s.palate.sweetness || s.palate.acidity || s.palate.tannin || s.palate.body || s.palate.notes,
    );
  }
  return Boolean(s.finish.length || s.finish.notes);
}

export interface StructuredSectionSummary {
  key: TastingSectionKey;
  label: string;
  filled: boolean;
  lines: string[];
  text: string;
}

/** Human-readable per-section summary; empty sections are explicitly 「未填」. */
export function structuredSummary(s: StructuredTasting | undefined): StructuredSectionSummary[] {
  if (!s) {
    return SECTION_KEYS.map((key) => ({
      key,
      label: SECTION_LABELS[key],
      filled: false,
      lines: [],
      text: '未填',
    }));
  }
  const build = (key: TastingSectionKey, parts: [string, string][]): StructuredSectionSummary => {
    const lines = parts
      .filter(([, value]) => value.trim().length > 0)
      .map(([label, value]) => `${label}：${value}`);
    if (key === 'aroma' && s.aroma.families.length > 0) {
      const labels = s.aroma.families.map((v) => optionLabel(AROMA_FAMILIES, v)).join('、');
      lines.unshift(`香气家族：${labels}`);
    }
    if (s[ key ].notes.trim()) lines.push(`备注：${s[key].notes.trim()}`);
    const filled = sectionFilled(s, key);
    return {
      key,
      label: SECTION_LABELS[key],
      filled,
      lines,
      text: filled ? lines.join(' · ') : '未填',
    };
  };
  return [
    build('visual', [
      ['澄清度', optionLabelOrBlank(VISUAL_CLARITY, s.visual.clarity)],
      ['浓度', optionLabelOrBlank(VISUAL_INTENSITY, s.visual.intensity)],
      ['颜色', optionLabelOrBlank(VISUAL_COLOR, s.visual.color)],
    ]),
    build('aroma', [['强度', optionLabelOrBlank(AROMA_INTENSITY, s.aroma.intensity)]]),
    build('palate', [
      ['甜度', optionLabelOrBlank(PALATE_SWEETNESS, s.palate.sweetness)],
      ['酸度', optionLabelOrBlank(PALATE_ACIDITY, s.palate.acidity)],
      ['单宁', optionLabelOrBlank(PALATE_TANNIN, s.palate.tannin)],
      ['酒体', optionLabelOrBlank(PALATE_BODY, s.palate.body)],
    ]),
    build('finish', [['长度', optionLabelOrBlank(FINISH_LENGTH, s.finish.length)]]),
  ];
}

function optionLabelOrBlank(options: TastingOption[], value: string): string {
  if (!value) return '';
  const found = options.find((o) => o.value === value);
  return found ? found.label : '';
}

export function newRecordId(): string {
  const c = (globalThis as { crypto?: Crypto }).crypto;
  if (c && typeof c.randomUUID === 'function') return `rec-${c.randomUUID()}`;
  return `rec-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
}

function normalizeRecord(raw: unknown): TastingRecord | null {
  if (typeof raw !== 'object' || raw === null) return null;
  const r = raw as Partial<TastingRecord>;
  if (typeof r.id !== 'string' || !r.id.trim()) return null;
  const variableId = typeof r.variableId === 'string' ? r.variableId : '';
  const createdAt = typeof r.createdAt === 'string' ? r.createdAt.slice(0, 10) : '';
  const structured = sanitizeStructuredTasting(r.structured);
  return {
    id: r.id,
    createdAt,
    variableId,
    scenario: cleanText(r.scenario),
    wineIdentity: cleanText(r.wineIdentity),
    conditions: cleanText(r.conditions),
    observations: cleanText(r.observations),
    conclusion: cleanText(r.conclusion),
    experimentKind: r.experimentKind === '已做(个人记录)' ? '已做(个人记录)' : '设计中',
    ...(structured ? { structured } : {}),
  };
}

function extractRecordList(parsed: unknown): unknown[] | null {
  if (Array.isArray(parsed)) return parsed;
  if (typeof parsed === 'object' && parsed !== null) {
    const records = (parsed as { records?: unknown }).records;
    if (Array.isArray(records)) return records;
  }
  return null;
}

/**
 * Load records from localStorage text. Accepts:
 * - v3 envelope {schemaVersion:3, exportedAt, records:[...]}
 * - v2 envelope and legacy v1 bare array
 * Malformed entries and unknown variable ids are dropped (never fabricated).
 */
export function parseStoredRecords(raw: string | null, validVariableIds: Set<string>): TastingRecord[] {
  if (!raw) return [];
  let parsed: unknown;
  try {
    parsed = JSON.parse(raw);
  } catch {
    return [];
  }
  const list = extractRecordList(parsed);
  if (!list) return [];
  const out: TastingRecord[] = [];
  for (const item of list) {
    const normalized = normalizeRecord(item);
    if (!normalized) continue;
    if (!validVariableIds.has(normalized.variableId)) continue;
    out.push(normalized);
  }
  return out;
}

export function buildExportEnvelope(records: TastingRecord[], now?: Date): ExportEnvelope {
  return {
    schemaVersion: TASTING_SCHEMA_VERSION,
    exportedAt: (now ?? new Date()).toISOString(),
    records,
  };
}

export function serializeRecords(records: TastingRecord[], now?: Date): string {
  return JSON.stringify(buildExportEnvelope(records, now), null, 2);
}

const DATE_RE = /^\d{4}-\d{2}-\d{2}/;

/**
 * Validate imported JSON (parsed value) and merge-ready records.
 * Backwards compatible with v1 bare arrays and v2/v3 envelopes. Entries with
 * invalid variable ids, invalid dates, empty content or duplicate ids are
 * skipped and counted; nothing is repaired by guessing missing facts.
 */
export function validateTastingImport(
  parsed: unknown,
  validVariableIds: Set<string>,
  existingIds: Set<string>,
): ImportValidationResult {
  const list = extractRecordList(parsed);
  if (!list) {
    return {
      accepted: [],
      skipped: 0,
      error: '文件格式不正确：应为 uWine 导出的 JSON（顶层 records 数组）。',
    };
  }
  const accepted: TastingRecord[] = [];
  const seen = new Set(existingIds);
  let skipped = 0;
  for (const item of list) {
    if (typeof item !== 'object' || item === null) {
      skipped += 1;
      continue;
    }
    const r = item as Partial<TastingRecord>;
    const variableId = typeof r.variableId === 'string' ? r.variableId : '';
    const createdAt = typeof r.createdAt === 'string' ? r.createdAt : '';
    const scenario = cleanText(r.scenario);
    const observations = cleanText(r.observations);
    const structured = sanitizeStructuredTasting(r.structured);
    const hasContent = Boolean(scenario || observations || structured);
    if (!validVariableIds.has(variableId) || !DATE_RE.test(createdAt) || !hasContent) {
      skipped += 1;
      continue;
    }
    const id = typeof r.id === 'string' && r.id.trim() ? r.id : newRecordId();
    if (seen.has(id)) {
      skipped += 1;
      continue;
    }
    seen.add(id);
    accepted.push({
      id,
      createdAt: createdAt.slice(0, 10),
      variableId,
      scenario,
      wineIdentity: cleanText(r.wineIdentity),
      conditions: cleanText(r.conditions),
      observations,
      conclusion: cleanText(r.conclusion),
      experimentKind: r.experimentKind === '已做(个人记录)' ? '已做(个人记录)' : '设计中',
      ...(structured ? { structured } : {}),
    });
  }
  return { accepted, skipped };
}

export function parseImportText(
  text: string,
  validVariableIds: Set<string>,
  existingIds: Set<string>,
): ImportValidationResult {
  let parsed: unknown;
  try {
    parsed = JSON.parse(text);
  } catch {
    return { accepted: [], skipped: 0, error: '文件不是合法的 JSON。' };
  }
  return validateTastingImport(parsed, validVariableIds, existingIds);
}

function variableLabel(variables: VariableLite[], variableId: string): string {
  const v = variables.find((x) => x.id === variableId);
  if (!v) return variableId || '未填变量';
  return `第 ${String(v.chapter).padStart(2, '0')} 章 · ${v.chapter_name ?? v.zh}`;
}

function safeOneLine(text: string): string {
  return text.replace(/\s+/g, ' ').trim();
}

export interface TastingReportRecord {
  id: string;
  date: string;
  variableLabel: string;
  wineIdentity: string;
  scenario: string;
  status: string;
  sections: { key: TastingSectionKey; label: string; text: string }[];
  observations: string;
  conclusion: string;
}

export interface TastingReport {
  generatedAt: string;
  totalRecords: number;
  doneRecords: number;
  designingRecords: number;
  structuredComplete: number;
  sectionCoverage: Record<TastingSectionKey, number>;
  byVariable: { variableId: string; label: string; count: number }[];
  records: TastingReportRecord[];
  disclosure: string;
  markdown: string;
}

/** Deterministic personal tasting report derived only from the given records. */
export function generateTastingReport(
  records: TastingRecord[],
  variables: VariableLite[],
  now?: Date,
): TastingReport {
  const generatedAt = (now ?? new Date()).toISOString();
  const sectionCoverage: Record<TastingSectionKey, number> = {
    visual: 0,
    aroma: 0,
    palate: 0,
    finish: 0,
  };
  let structuredComplete = 0;
  const varCounts = new Map<string, number>();
  const reportRecords: TastingReportRecord[] = [];

  for (const r of records) {
    const sections = structuredSummary(r.structured);
    for (const s of sections) {
      if (s.filled) sectionCoverage[s.key] += 1;
    }
    if (sections.every((s) => s.filled)) structuredComplete += 1;
    varCounts.set(r.variableId, (varCounts.get(r.variableId) ?? 0) + 1);
    reportRecords.push({
      id: r.id,
      date: r.createdAt || '未填日期',
      variableLabel: variableLabel(variables, r.variableId),
      wineIdentity: r.wineIdentity || '酒款未填',
      scenario: r.scenario,
      status: r.experimentKind,
      sections: sections.map((s) => ({ key: s.key, label: s.label, text: s.text })),
      observations: r.observations,
      conclusion: r.conclusion,
    });
  }

  const doneRecords = records.filter((r) => r.experimentKind === '已做(个人记录)').length;
  const byVariable = [...varCounts.entries()]
    .map(([variableId, count]) => ({
      variableId,
      label: variableLabel(variables, variableId),
      count,
    }))
    .sort((a, b) => b.count - a.count || a.label.localeCompare(b.label));

  const lines: string[] = [
    '# uWine 个人品鉴报告',
    '',
    `> 生成时间：${generatedAt}`,
    `> ${REPORT_DISCLOSURE}`,
    '',
    '## 概览',
    '',
    `- 记录总数：${records.length}`,
    `- 已做（个人记录）：${doneRecords} · 设计中：${records.length - doneRecords}`,
    `- 结构化四段完整（4/4）：${structuredComplete}`,
    `- 分段填写：视觉 ${sectionCoverage.visual} · 香气 ${sectionCoverage.aroma} · 口感 ${sectionCoverage.palate} · 余味 ${sectionCoverage.finish}`,
    '',
    '## 变量分布',
    '',
  ];
  if (byVariable.length === 0) {
    lines.push('- 暂无记录');
  } else {
    for (const item of byVariable) lines.push(`- ${item.label}：${item.count} 条`);
  }
  lines.push('', '## 记录明细', '');
  if (reportRecords.length === 0) {
    lines.push('- 暂无记录');
  } else {
    reportRecords.forEach((r, index) => {
      lines.push(`### ${index + 1}. ${r.date} · ${r.variableLabel} · ${r.wineIdentity}`);
      lines.push('');
      lines.push(`- 性质：${r.status}`);
      if (r.scenario) lines.push(`- 场景：${r.scenario}`);
      for (const s of r.sections) lines.push(`- ${s.label}：${s.text}`);
      lines.push(`- 文字观察：${r.observations || '未填'}`);
      lines.push(`- 个人结论：${r.conclusion || '未填'}`);
      lines.push('');
    });
  }
  const markdown = lines.join('\n').trimEnd() + '\n';

  return {
    generatedAt,
    totalRecords: records.length,
    doneRecords,
    designingRecords: records.length - doneRecords,
    structuredComplete,
    sectionCoverage,
    byVariable,
    records: reportRecords,
    disclosure: REPORT_DISCLOSURE,
    markdown,
  };
}

export interface ProfileDimension {
  key: string;
  label: string;
  filled: number;
  counts: { value: string; label: string; count: number }[];
}

export interface PreferenceProfile {
  sampleCount: number;
  minSample: number;
  sufficient: boolean;
  status: 'insufficient-sample' | 'no-structured-data' | 'ready';
  structuredRecords: number;
  notice: string;
  disclosure: string;
  dimensions: ProfileDimension[];
}

function countOptionDimension(
  records: TastingRecord[],
  key: string,
  label: string,
  options: TastingOption[],
  getValue: (s: StructuredTasting) => string,
): ProfileDimension {
  const map = new Map<string, number>();
  for (const r of records) {
    if (!r.structured) continue;
    const v = getValue(r.structured);
    if (!v) continue;
    map.set(v, (map.get(v) ?? 0) + 1);
  }
  const counts = options
    .filter((o) => (map.get(o.value) ?? 0) > 0)
    .map((o) => ({ value: o.value, label: o.label, count: map.get(o.value) ?? 0 }))
    .sort((a, b) => b.count - a.count);
  const filled = counts.reduce((sum, c) => sum + c.count, 0);
  return { key, label, filled, counts };
}

/**
 * Personal preference profile with an explicit small-sample guard.
 * Below PREFERENCE_PROFILE_MIN_RECORDS records it refuses to produce a
 * profile and returns an insufficient-sample notice instead.
 */
export function buildPreferenceProfile(records: TastingRecord[]): PreferenceProfile {
  const sampleCount = records.length;
  const structuredRecords = records.filter((r) => hasStructuredContent(r.structured)).length;
  const sampleEnough = sampleCount >= PREFERENCE_PROFILE_MIN_RECORDS;
  const sufficient = sampleEnough && structuredRecords > 0;
  const disclosure = PREFERENCE_PROFILE_DISCLOSURE;
  if (!sampleEnough) {
    return {
      sampleCount,
      minSample: PREFERENCE_PROFILE_MIN_RECORDS,
      sufficient: false,
      status: 'insufficient-sample',
      structuredRecords,
      notice: `样本不足（${sampleCount} / ${PREFERENCE_PROFILE_MIN_RECORDS} 条）：暂不生成偏好画像，避免用小样本下结论。继续记录后再查看。`,
      disclosure,
      dimensions: [],
    };
  }
  if (structuredRecords === 0) {
    return {
      sampleCount,
      minSample: PREFERENCE_PROFILE_MIN_RECORDS,
      sufficient: false,
      status: 'no-structured-data',
      structuredRecords,
      notice: `样本量已达 ${sampleCount} 条，但记录中尚无结构化品鉴字段（视觉/香气/口感/余味）；请至少填写口感或余味字段后再查看偏好画像，当前不推断任何偏好。`,
      disclosure,
      dimensions: [],
    };
  }
  const dimensions: ProfileDimension[] = [
    countOptionDimension(records, 'sweetness', '甜度', PALATE_SWEETNESS, (s) => s.palate.sweetness),
    countOptionDimension(records, 'acidity', '酸度', PALATE_ACIDITY, (s) => s.palate.acidity),
    countOptionDimension(records, 'tannin', '单宁', PALATE_TANNIN, (s) => s.palate.tannin),
    countOptionDimension(records, 'body', '酒体', PALATE_BODY, (s) => s.palate.body),
    countOptionDimension(records, 'finish_length', '余味长度', FINISH_LENGTH, (s) => s.finish.length),
  ];
  return {
    sampleCount,
    minSample: PREFERENCE_PROFILE_MIN_RECORDS,
    sufficient: true,
    status: 'ready',
    structuredRecords,
    notice: `已基于 ${sampleCount} 条本机记录生成个人偏好统计（其中 ${structuredRecords} 条含结构化字段；仅统计已填字段，不代表客观品质）。`,
    disclosure,
    dimensions,
  };
}
