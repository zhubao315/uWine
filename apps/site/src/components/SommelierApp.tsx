import { useEffect, useMemo, useState } from 'react';
import type { ChangeEvent, FormEvent } from 'react';
import type {
  SommelierAdvice,
  SommelierCandidate,
  SommelierPairingPrinciple,
} from '../lib/data';
import { buildRecommendationExplanation } from '../lib/sommelier-explain';
import { SommelierGlyph, capabilityGlyph } from './sommelier/SommelierGlyph';
import { ServingGauge } from './sommelier/ServingGauge';

/**
 * AI 诗酒师 (AI Sommelier) — uWine's core product UI.
 *
 * 专业是底座，推荐是核心，诗意是差异化体验。
 * Every number, serving note, pairing reason and poetic line comes from the
 * static payload exported by pipelines/sommelier/ (the same rules documented
 * in skills/ai-sommelier/). No backend is required:
 * - recommendation / pairing / service / tasting / poetry are deterministic
 *   local rules;
 * - the ask box is local keyword routing, explicitly disclosed as not an LLM;
 * - label recognition is a manual checklist with an explicit "model not
 *   configured" state — no fake OCR;
 * - tasting notes and cellar entries live in localStorage only.
 */

interface Props {
  /** Astro BASE_URL, always ending in "/". */
  base: string;
}

/** Runtime payload shape served from /data/*.json (public/). */
interface SommelierPayload {
  candidates: SommelierCandidate[];
  advice: SommelierAdvice;
}

type Mode =
  | 'recommend'
  | 'pairing'
  | 'service'
  | 'tasting'
  | 'poetry'
  | 'cellar'
  | 'label'
  | 'academy';

type Level = 'light' | 'medium' | 'full';
type Scale = 'low' | 'medium' | 'high';

interface Prefs {
  color: '' | 'red' | 'white' | 'pink';
  body: '' | Level;
  tannin: '' | Scale;
  acidity: '' | Scale;
  food: string;
}

const EMPTY_PREFS: Prefs = {
  color: '', body: '', tannin: '', acidity: '', food: '',
};

const MODES: { id: Mode; label: string; hint: string }[] = [
  { id: 'recommend', label: '推荐', hint: '按口味与餐食选酒' },
  { id: 'pairing', label: '餐酒搭配', hint: '从菜出发找结构' },
  { id: 'service', label: '侍酒', hint: '温度 · 杯型 · 醒酒' },
  { id: 'tasting', label: '品鉴', hint: '系统品鉴笔记' },
  { id: 'poetry', label: '诗酒', hint: '基于真实属性' },
  { id: 'cellar', label: '酒窖', hint: '本机藏酒记录' },
  { id: 'label', label: '酒标', hint: '人工核对清单' },
  { id: 'academy', label: '学院', hint: '知识路径与边界' },
];

const BODY_ZH: Record<string, string> = { light: '轻盈', medium: '中等', full: '饱满' };
const SCALE_ZH: Record<string, string> = { low: '低', medium: '中', high: '高' };
const COLOR_ZH: Record<string, string> = { red: '红葡萄酒', white: '白葡萄酒', pink: '桃红葡萄酒' };

// ---------------------------------------------------------------------------
// Recommendation engine (port of pipelines/sommelier/recommendation.py — the
// client scoring must stay numerically identical; see tests/test_sommelier_export.py)
// ---------------------------------------------------------------------------

const BODY_ORDER: Record<string, number> = { light: 0, medium: 1, full: 2 };
const LEVEL_ORDER: Record<string, number> = { low: 0, medium: 1, high: 2 };

const WEIGHTS = {
  body_match: 0.3,
  tannin_match: 0.2,
  acidity_match: 0.15,
  sweetness_match: 0.1,
  food_pairing: 0.25,
};

function bodyScore(wineBody: string | null, pref: string): number {
  if (!wineBody || !pref) return 0.5;
  const diff = Math.abs((BODY_ORDER[wineBody] ?? 1) - (BODY_ORDER[pref] ?? 1));
  return Math.max(0, 1 - diff * 0.5);
}

function levelScore(wineLevel: string | null, pref: string): number {
  if (!wineLevel || !pref) return 0.5;
  const diff = Math.abs((LEVEL_ORDER[wineLevel] ?? 1) - (LEVEL_ORDER[pref] ?? 1));
  return Math.max(0, 1 - diff * 0.5);
}

const FOOD_RELATED: Record<string, string[]> = {
  red_meat: ['beef', 'lamb', 'venison', 'game'],
  white_fish: ['seafood', 'shellfish', 'salmon'],
  poultry: ['chicken', 'duck', 'turkey'],
  vegetarian: ['vegetables', 'mushroom', 'cheese'],
};

function foodPairingScore(pairings: string[], pref: string): number {
  if (!pairings.length || !pref) return 0.5;
  if (pairings.includes(pref)) return 1;
  const related = FOOD_RELATED[pref] ?? [];
  for (const p of pairings) {
    if (related.includes(p) || related.some((c) => p.includes(c))) return 0.8;
  }
  return 0.3;
}

type DimKey = keyof typeof WEIGHTS;

function dimensionScores(w: SommelierCandidate, prefs: Prefs): Record<DimKey, number> {
  return {
    body_match: prefs.body ? bodyScore(w.body, prefs.body) : 0.5,
    tannin_match: prefs.tannin ? levelScore(w.tannin, prefs.tannin) : 0.5,
    acidity_match: prefs.acidity ? levelScore(w.acidity, prefs.acidity) : 0.5,
    sweetness_match: 0.5,
    food_pairing: prefs.food ? foodPairingScore(w.food_pairings, prefs.food) : 0.5,
  };
}

function compositeScore(w: SommelierCandidate, prefs: Prefs): number {
  const scores = dimensionScores(w, prefs);
  let total = 0;
  for (const dim of Object.keys(WEIGHTS) as DimKey[]) total += scores[dim] * WEIGHTS[dim];
  return Math.round(total * 1000) / 1000;
}

interface DimensionScore {
  key: DimKey;
  label: string;
  value: number;
  weight: number;
}

const DIM_LABELS: Record<DimKey, string> = {
  body_match: '酒体',
  tannin_match: '单宁',
  acidity_match: '酸度',
  sweetness_match: '甜度',
  food_pairing: '食物搭配',
};

function breakdown(w: SommelierCandidate, prefs: Prefs): DimensionScore[] {
  const scores = dimensionScores(w, prefs);
  return (Object.keys(WEIGHTS) as DimKey[]).map((key) => ({
    key,
    label: DIM_LABELS[key],
    value: scores[key],
    weight: WEIGHTS[key],
  }));
}

function reasons(w: SommelierCandidate, prefs: Prefs, labels: Record<string, string>): string[] {
  const out: string[] = [];
  if (prefs.body && w.body === prefs.body) out.push(`酒体${BODY_ZH[w.body] ?? ''}，符合偏好`);

  const tanninZh: Record<string, string> = { low: '单宁柔和', medium: '单宁适中', high: '单宁充沛' };
  if (prefs.tannin && w.tannin === prefs.tannin) out.push(tanninZh[w.tannin] ?? '');

  const acidityZh: Record<string, string> = { low: '酸度圆润', medium: '酸度适中', high: '酸度清爽' };
  if (prefs.acidity && w.acidity === prefs.acidity) out.push(acidityZh[w.acidity] ?? '');

  if (prefs.food && w.food_pairings.includes(prefs.food)) {
    out.push(`适合搭配${labels[prefs.food] ?? prefs.food}`);
  }

  if (w.type === 'appellation' && w.signature_grapes.length) {
    out.push('代表品种：' + w.signature_grapes.slice(0, 3).join('、'));
  }
  if (!out.length) out.push('基于结构特征的综合匹配');
  return out.slice(0, 4);
}

/** Mirror of the Python diversity pass: spread equal-score candidates across
 *  distinct structural signatures so the top-N shows range, not clones. */
function diversify(scored: { wine: SommelierCandidate; score: number }[], topN: number) {
  const bands: { wine: SommelierCandidate; score: number }[][] = [];
  for (const item of scored) {
    let placed = false;
    for (const band of bands) {
      if (Math.abs(band[0].score - item.score) < 0.02) {
        band.push(item);
        placed = true;
        break;
      }
    }
    if (!placed) bands.push([item]);
  }

  const result: { wine: SommelierCandidate; score: number }[] = [];
  for (const band of bands) {
    const groups = new Map<string, { wine: SommelierCandidate; score: number }[]>();
    for (const item of band) {
      const sig = `${item.wine.body}|${item.wine.tannin}|${item.wine.acidity}`;
      if (!groups.has(sig)) groups.set(sig, []);
      groups.get(sig)!.push(item);
    }
    const groupList = [...groups.values()];
    let idx = 0;
    while (result.length < topN && groupList.some((g) => g.length > idx)) {
      for (const group of groupList) {
        if (idx < group.length) {
          result.push(group[idx]);
          if (result.length >= topN) break;
        }
      }
      idx += 1;
    }
  }
  if (result.length < scored.length) {
    const seen = new Set(result.map((r) => r.wine.id));
    for (const item of scored) if (!seen.has(item.wine.id)) result.push(item);
  }
  return result;
}

// ---------------------------------------------------------------------------
// Food pairing fit (port of pipelines/sommelier/advisor.py pairing_advice)
// ---------------------------------------------------------------------------

type Fit = 'best' | 'good' | 'avoid' | 'unknown';

interface PairingFit {
  fit: Fit;
  reasons: string[];
  conflicts: string[];
  matched: number;
  known: number;
}

const FIT_LABEL: Record<Fit, string> = {
  best: '结构最匹配',
  good: '较匹配',
  avoid: '不建议',
  unknown: '数据不足',
};

function pairingFit(c: SommelierCandidate, principle: SommelierPairingPrinciple, foodKey: string): PairingFit {
  const wants = principle.wants;
  const reasons: string[] = [];
  const conflicts: string[] = [];
  const order: Record<string, number> = { low: 0, light: 0, medium: 1, high: 2, full: 2 };

  const checks: {
    key: 'body' | 'tannin' | 'acidity';
    label: string;
    zh: Record<string, string>;
  }[] = [
    { key: 'body', label: '酒体', zh: { light: '轻盈', medium: '中等', full: '饱满' } },
    { key: 'tannin', label: '单宁', zh: { low: '柔和', medium: '适中', high: '充沛' } },
    { key: 'acidity', label: '酸度', zh: { low: '圆润', medium: '适中', high: '清爽' } },
  ];

  let matched = 0;
  let known = 0;
  for (const { key, label, zh } of checks) {
    const actual = c[key];
    if (!actual) continue;
    known += 1;
    const gap = Math.abs((order[actual] ?? 1) - (order[wants[key]] ?? 1));
    if (gap === 0) {
      matched += 1;
      reasons.push(`${label}${zh[actual]}，与这类菜的理想结构一致。`);
    } else if (gap === 1) {
      reasons.push(`${label}${zh[actual]}，略偏离理想值但通常可以接受。`);
    } else {
      conflicts.push(`${label}${zh[actual]}与这类菜的结构需求差距较大。`);
    }
  }

  if (foodKey === 'spicy' && c.tannin === 'high') {
    conflicts.push('高单宁遇到辣味容易放大苦涩与灼热感。');
  }
  if ((foodKey === 'white_fish' || foodKey === 'shellfish') && c.tannin === 'high') {
    conflicts.push('高单宁与鱼贝类油脂可能产生金属感。');
  }
  if (foodKey === 'dessert' && c.sweetness === 'dry') {
    conflicts.push('候选为干型，甜度低于甜点，搭配时容易显得酸薄。');
  }

  let fit: Fit;
  if (known === 0) {
    fit = 'unknown';
    reasons.push('该候选缺少结构数据，无法做出有依据的搭配判断。');
  } else if (conflicts.length > 0 && matched === 0) {
    fit = 'avoid';
  } else if (matched >= Math.max(2, known - 1)) {
    fit = 'best';
  } else if (matched >= 1) {
    fit = 'good';
  } else {
    fit = 'avoid';
  }

  return { fit, reasons: reasons.slice(0, 4), conflicts: conflicts.slice(0, 3), matched, known };
}

// ---------------------------------------------------------------------------
// Local intent routing (exact port of advisor.py classify_intent — keyword
// parsing only, explicitly NOT an LLM).
// ---------------------------------------------------------------------------

interface IntentResult {
  mode: Mode;
  matched: string[];
  prefs: Partial<Prefs>;
  notes: string[];
  disclosure: string;
}

const MODE_KEYWORDS: [Mode, string[]][] = [
  ['service', ['醒酒', '醒', '温度', '杯', '侍酒', '开瓶', '保存', '存放', '酒标', '标签', '倒酒']],
  ['pairing', ['搭配', '配餐', '配什么', '吃什么', '菜', '牛排', '海鲜', '川菜', '辣', '甜点', '奶酪', '蘑菇', '油炸']],
  ['tasting', ['品鉴', '香气', '颜色', '单宁', '酸度', '余味', '盲品', '笔记']],
  ['poetry', ['诗', '文案', '描述', '写一段', '一句话', '故事', '表达']],
  ['cellar', ['酒窖', '收藏', '记录', '保存这瓶']],
  ['recommend', ['推荐', '选酒', '喝什么', '买什么', '适合', '预算']],
];

const FOOD_KEYWORDS: [string, string[]][] = [
  ['red_meat', ['牛排', '羊', '红肉', '牛肉', '烧烤']],
  ['white_fish', ['鱼', '海鲜', '鲈鱼', '鳕鱼', '三文鱼']],
  ['shellfish', ['贝', '生蚝', '扇贝', '青口', '虾']],
  ['poultry', ['鸡', '鸭', '禽']],
  ['vegetarian', ['素', '蔬菜', '沙拉']],
  ['mushroom', ['蘑菇', '菌', '松露']],
  ['aged_cheese', ['奶酪', '芝士', '干酪']],
  ['creamy_sauce', ['奶油', '浓酱', '白酱']],
  ['fried_food', ['炸', '油条', '酥']],
  ['spicy', ['辣', '川菜', '湘菜', '咖喱']],
  ['dessert', ['甜点', '蛋糕', '甜品', '巧克力']],
  ['game', ['野味', '鹿肉', '野禽']],
];

function classifyIntent(text: string): IntentResult {
  const raw = (text || '').trim();
  const low = raw.toLowerCase();
  let mode: Mode = 'recommend';
  let matched: string[] = [];

  for (const [candidateMode, keywords] of MODE_KEYWORDS) {
    const hits = keywords.filter((k) => raw.includes(k) || low.includes(k.toLowerCase()));
    if (hits.length) {
      mode = candidateMode;
      matched = hits;
      break;
    }
  }

  const prefs: Partial<Prefs> = {};
  if (['红葡萄酒', '红酒', '红的'].some((k) => raw.includes(k)) || low.includes('red wine')) prefs.color = 'red';
  if (['白葡萄酒', '白的'].some((k) => raw.includes(k)) || low.includes('white wine')) prefs.color = 'white';
  if (['轻盈', '轻酒体', '清淡'].some((k) => raw.includes(k))) prefs.body = 'light';
  else if (['饱满', '厚重', '浓郁', '重酒体'].some((k) => raw.includes(k))) prefs.body = 'full';
  else if (raw.includes('中等')) prefs.body = 'medium';
  if (['单宁柔和', '低单宁', '不涩'].some((k) => raw.includes(k))) prefs.tannin = 'low';
  else if (['单宁充沛', '高单宁', '有结构', '强劲'].some((k) => raw.includes(k))) prefs.tannin = 'high';
  if (['清爽', '高酸', '酸度高'].some((k) => raw.includes(k))) prefs.acidity = 'high';
  else if (['圆润', '低酸', '酸度低'].some((k) => raw.includes(k))) prefs.acidity = 'low';

  for (const [foodKey, keywords] of FOOD_KEYWORDS) {
    if (keywords.some((k) => raw.includes(k))) {
      prefs.food = foodKey;
      break;
    }
  }

  const notes: string[] = [];
  if (['预算', '多少钱', '价格', '便宜', '贵'].some((k) => raw.includes(k))) {
    notes.push('候选库不含价格数据，无法按预算筛选；这里只能按风格匹配。');
  }
  if (['年份', '哪一年'].some((k) => raw.includes(k))) {
    notes.push('候选库是品种/产区风格，不含具体年份；年份判断需要具体酒款资料。');
  }

  return {
    mode,
    matched,
    prefs,
    notes,
    disclosure: '本地关键词解析，未接入大语言模型；结果用于跳转与预填，不构成专业结论。',
  };
}

// ---------------------------------------------------------------------------
// Local storage helpers (browser only; failures keep state in memory and warn)
// ---------------------------------------------------------------------------

interface TastingNote {
  id: string;
  createdAt: string;
  wineName: string;
  wineMeta: string;
  values: Record<string, string>;
  note: string;
}

type CellarStatus = '收藏' | '待开' | '已喝';

interface CellarEntry {
  id: string;
  name: string;
  vintage: string;
  detail: string;
  status: CellarStatus;
  note: string;
  addedAt: string;
}

const TASTING_KEY = 'uwine:sommelier:tasting:v1';
const CELLAR_KEY = 'uwine:sommelier:cellar:v1';

function newId(): string {
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
}

function loadTastingNotes(): TastingNote[] {
  try {
    const raw = localStorage.getItem(TASTING_KEY);
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed.flatMap((item): TastingNote[] => {
      if (!item || typeof item !== 'object') return [];
      const r = item as Record<string, unknown>;
      if (typeof r.id !== 'string' || typeof r.createdAt !== 'string') return [];
      const values: Record<string, string> = {};
      if (r.values && typeof r.values === 'object') {
        for (const [k, v] of Object.entries(r.values as Record<string, unknown>)) {
          if (typeof v === 'string' && v) values[k] = v;
        }
      }
      return [{
        id: r.id,
        createdAt: r.createdAt.slice(0, 10),
        wineName: typeof r.wineName === 'string' ? r.wineName : '',
        wineMeta: typeof r.wineMeta === 'string' ? r.wineMeta : '',
        values,
        note: typeof r.note === 'string' ? r.note : '',
      }];
    });
  } catch {
    return [];
  }
}

function loadCellar(): CellarEntry[] {
  try {
    const raw = localStorage.getItem(CELLAR_KEY);
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed.flatMap((item): CellarEntry[] => {
      if (!item || typeof item !== 'object') return [];
      const r = item as Record<string, unknown>;
      if (typeof r.id !== 'string' || typeof r.name !== 'string' || !r.name.trim()) return [];
      const status: CellarStatus = r.status === '待开' || r.status === '已喝' ? r.status : '收藏';
      return [{
        id: r.id,
        name: r.name,
        vintage: typeof r.vintage === 'string' ? r.vintage : '',
        detail: typeof r.detail === 'string' ? r.detail : '',
        status,
        note: typeof r.note === 'string' ? r.note : '',
        addedAt: typeof r.addedAt === 'string' ? r.addedAt.slice(0, 10) : '',
      }];
    });
  } catch {
    return [];
  }
}

// ---------------------------------------------------------------------------
// Serving decoder helpers
// ---------------------------------------------------------------------------

interface ServingView {
  tempLabel: string;
  tempMin: number;
  tempMax: number;
  tempNote: string;
  glassName: string;
  glassWhy: string;
  decantLabel: string;
  decantReason: string;
  after: string;
}

function servingView(advice: SommelierAdvice, id: string): ServingView | null {
  const code = advice.serving[id];
  if (!code) return null;
  const glassParts = (advice.serving_text.glass[code.g] ?? '').split('|');
  const decantParts = (advice.serving_text.decant[code.d] ?? '').split('|');
  return {
    tempLabel: `${code.t[0]}–${code.t[1]}°C`,
    tempMin: code.t[0],
    tempMax: code.t[1],
    tempNote: advice.serving_text.temp_note[code.tc] ?? '',
    glassName: glassParts[0] ?? '',
    glassWhy: glassParts[1] ?? '',
    decantLabel: decantParts[0] ?? '',
    decantReason: decantParts[1] ?? '',
    after: advice.serving_text.after[code.s] ?? '',
  };
}

function candidateLabel(c: SommelierCandidate): string {
  return c.name_zh || c.name_en || c.id;
}

function CandidateOptions({ candidates }: { candidates: SommelierCandidate[] }) {
  const grapes = candidates.filter((c) => c.type === 'grape');
  const appellations = candidates.filter((c) => c.type === 'appellation');
  return (
    <>
      <optgroup label="葡萄品种">
        {grapes.map((c) => (
          <option key={c.id} value={c.id}>{candidateLabel(c)}</option>
        ))}
      </optgroup>
      <optgroup label="产区（风格继承自代表品种）">
        {appellations.map((c) => (
          <option key={c.id} value={c.id}>
            {candidateLabel(c)}{c.name_en ? ` · ${c.name_en}` : ''}
          </option>
        ))}
      </optgroup>
    </>
  );
}

function StructureChips({ c }: { c: SommelierCandidate }) {
  return (
    <div className="flex flex-wrap gap-2 text-xs text-ink/80">
      {c.color && (
        <span className="rounded bg-white px-2 py-0.5">{c.color === 'red' ? '红' : c.color === 'pink' ? '桃红' : '白'}</span>
      )}
      {c.body && <span className="rounded bg-white px-2 py-0.5">酒体·{BODY_ZH[c.body] ?? c.body}</span>}
      {c.tannin && <span className="rounded bg-white px-2 py-0.5">单宁·{SCALE_ZH[c.tannin] ?? c.tannin}</span>}
      {c.acidity && <span className="rounded bg-white px-2 py-0.5">酸度·{SCALE_ZH[c.acidity] ?? c.acidity}</span>}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Label worksheet constants
// ---------------------------------------------------------------------------

type LabelStatus = 'confirmed' | 'likely' | 'pending';

interface LabelRow {
  key: string;
  label: string;
  value: string;
  status: LabelStatus;
}

const LABEL_STATUS_LABEL: Record<LabelStatus, string> = {
  confirmed: '已确认',
  likely: '高概率',
  pending: '待确认',
};

const INITIAL_LABEL_ROWS: LabelRow[] = [
  { key: 'wineName', label: '酒名 / 酒款名', value: '', status: 'pending' },
  { key: 'producer', label: '酒庄 / 生产商', value: '', status: 'pending' },
  { key: 'region', label: '产区 / 法定等级', value: '', status: 'pending' },
  { key: 'grapes', label: '葡萄品种（标注或推断）', value: '', status: 'pending' },
  { key: 'vintage', label: '年份', value: '', status: 'pending' },
  { key: 'abv', label: '酒精度', value: '', status: 'pending' },
];

const FOOD_TAG_ORDER = [
  'red_meat', 'game', 'poultry', 'white_fish', 'shellfish',
  'vegetarian', 'mushroom', 'aged_cheese', 'creamy_sauce', 'fried_food',
];

const TASTING_ORDER = ['visual', 'aroma', 'palate', 'conclusion'] as const;

const inputCls =
  'w-full rounded border border-sun bg-white/90 px-3 py-2 text-sm text-ink placeholder:text-ink/75 focus:border-vine-dark focus:outline-none';

const cardCls = 'rounded-lg border border-sun/70 bg-white/70 p-5';

export default function SommelierApp({ base }: Props) {
  const href = (p: string) => `${base}${p}`;
  const [mode, setMode] = useState<Mode>('recommend');

  // ---- Ask box -----------------------------------------------------------
  const [askText, setAskText] = useState('');
  const [askResult, setAskResult] = useState<IntentResult | null>(null);
  const [askNotice, setAskNotice] = useState('');

  // ---- Recommendation ----------------------------------------------------
  const [prefs, setPrefs] = useState<Prefs>(EMPTY_PREFS);
  const [submitted, setSubmitted] = useState(false);
  const [recNotice, setRecNotice] = useState('');
  // R13: prefs snapshot at last explicit submit — if the user tweaks a select
  // afterwards, results still re-rank live (useMemo), but we surface an honest
  // "已按新偏好重排" status line so the change is never silent.
  const [submittedPrefs, setSubmittedPrefs] = useState<Prefs | null>(null);

  // Data is fetched at runtime from /data/*.json instead of being embedded as
  // island props (was 217 KB of HTML-escaped JSON in the page — the single
  // biggest byte sink on this route). The fetch is same-origin, cacheable and
  // gzips to ~35 KB; until it lands we render an honest loading state.
  const [payload, setPayload] = useState<SommelierPayload | null>(null);
  const [payloadError, setPayloadError] = useState(false);
  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const [cRes, aRes] = await Promise.all([
          fetch(`${base}data/sommelier-candidates.json`),
          fetch(`${base}data/sommelier-advice.json`),
        ]);
        if (!cRes.ok || !aRes.ok) throw new Error(`HTTP ${cRes.status}/${aRes.status}`);
        const cRaw = (await cRes.json()) as { grapes: SommelierCandidate[]; appellations: SommelierCandidate[] };
        const advice = (await aRes.json()) as SommelierAdvice;
        if (!cancelled) setPayload({ candidates: [...cRaw.grapes, ...cRaw.appellations], advice });
      } catch {
        if (!cancelled) setPayloadError(true);
      }
    })();
    return () => { cancelled = true; };
  }, [base]);

  const candidates = payload?.candidates ?? [];
  const advice = payload?.advice;

  // ---- Pairing lab -------------------------------------------------------
  const foodKeys = useMemo(() => Object.keys(advice?.pairing_principles ?? {}), [advice]);
  const [foodKey, setFoodKey] = useState('red_meat');

  // ---- Service -----------------------------------------------------------
  const defaultServiceId = useMemo(() => {
    if (candidates.some((c) => c.id === 'cabernet-sauvignon')) return 'cabernet-sauvignon';
    return candidates[0]?.id ?? '';
  }, [candidates]);
  const [serviceId, setServiceId] = useState(defaultServiceId);
  const [serviceFilter, setServiceFilter] = useState('');

  // ---- Poetry ------------------------------------------------------------
  const defaultPoetryId = useMemo(() => {
    if (candidates.some((c) => c.id === 'pinot-noir')) return 'pinot-noir';
    return candidates[0]?.id ?? '';
  }, [candidates]);
  const [poetryId, setPoetryId] = useState(defaultPoetryId);

  // ---- Tasting notes -----------------------------------------------------
  const [tastingNotes, setTastingNotes] = useState<TastingNote[]>([]);
  const [tastingValues, setTastingValues] = useState<Record<string, string>>({});
  const [tastingWineName, setTastingWineName] = useState('');
  const [tastingWineMeta, setTastingWineMeta] = useState('');
  const [tastingNoteText, setTastingNoteText] = useState('');
  const [tastingNotice, setTastingNotice] = useState('');
  const [storageOk, setStorageOk] = useState(true);
  const [storageLoaded, setStorageLoaded] = useState(false);

  // ---- Cellar ------------------------------------------------------------
  const [cellar, setCellar] = useState<CellarEntry[]>([]);
  const [cellarName, setCellarName] = useState('');
  const [cellarVintage, setCellarVintage] = useState('');
  const [cellarDetail, setCellarDetail] = useState('');
  const [cellarStatus, setCellarStatus] = useState<CellarStatus>('收藏');
  const [cellarNote, setCellarNote] = useState('');
  const [cellarNotice, setCellarNotice] = useState('');

  // ---- Label worksheet ---------------------------------------------------
  const [labelRows, setLabelRows] = useState<LabelRow[]>(INITIAL_LABEL_ROWS);

  useEffect(() => {
    setTastingNotes(loadTastingNotes());
    setCellar(loadCellar());
    setStorageLoaded(true);
  }, []);

  const labelMap = useMemo(() => {
    const out: Record<string, string> = {};
    for (const [key, p] of Object.entries(advice?.pairing_principles ?? {})) out[key] = p.label;
    return out;
  }, [advice]);

  const candidateMap = useMemo(
    () => new Map(candidates.map((c) => [c.id, c])),
    [candidates],
  );

  const tastingSections = useMemo(() => {
    if (!advice) return [];
    const sections = TASTING_ORDER.flatMap((key) => {
      const s = advice.tasting_framework[key];
      return s ? [{ key, ...s }] : [];
    });
    if (sections.length) return sections;
    return Object.entries(advice.tasting_framework).map(([key, s]) => ({ key, ...s }));
  }, [advice]);

  const tastingFieldLabels = useMemo(() => {
    const out: Record<string, string> = {};
    for (const section of tastingSections) {
      for (const field of section.fields ?? []) {
        out[`${section.key}.${field.key}`] = `${section.label}·${field.label}`;
      }
    }
    return out;
  }, [tastingSections]);

  // ---- Recommendations computation --------------------------------------
  const recommendations = useMemo(() => {
    if (!submitted) return [];
    let pool = candidates;
    if (prefs.color) {
      const filtered = candidates.filter((c) => c.color === prefs.color);
      if (filtered.length) pool = filtered;
    }
    const scored = pool.map((wine) => ({ wine, score: compositeScore(wine, prefs) }));
    const typeRank: Record<string, number> = { grape: 0, appellation: 1 };
    scored.sort(
      (a, b) =>
        b.score - a.score ||
        (typeRank[a.wine.type] ?? 9) - (typeRank[b.wine.type] ?? 9),
    );
    return diversify(scored, 6);
  }, [candidates, prefs, submitted]);

  // ---- Pairing computation ---------------------------------------------
  const activePrinciple = advice?.pairing_principles[foodKey];
  const paired = useMemo(() => {
    if (!activePrinciple) return [];
    const fitRank: Record<Fit, number> = { best: 3, good: 2, unknown: 1, avoid: 0 };
    return candidates
      .map((wine) => ({
        wine,
        fit: pairingFit(wine, activePrinciple, foodKey),
        declared: wine.food_pairings.includes(foodKey),
      }))
      .sort(
        (a, b) =>
          fitRank[b.fit.fit] - fitRank[a.fit.fit] ||
          b.fit.matched - a.fit.matched ||
          Number(b.declared) - Number(a.declared),
      )
      .slice(0, 8);
  }, [activePrinciple, candidates, foodKey]);

  // ---- Service computation ---------------------------------------------
  const filteredServiceCandidates = useMemo(() => {
    const q = serviceFilter.trim().toLowerCase();
    if (!q) return candidates;
    return candidates.filter((c) =>
      [candidateLabel(c), c.name_en ?? '', c.id, ...c.signature_grapes, ...c.styles]
        .join(' ')
        .toLowerCase()
        .includes(q),
    );
  }, [candidates, serviceFilter]);
  const serviceCandidate = candidateMap.get(serviceId) ?? null;
  const service = serviceCandidate && advice ? servingView(advice, serviceCandidate.id) : null;

  // ---- Poetry computation ----------------------------------------------
  const poetryCandidate = candidateMap.get(poetryId) ?? null;
  const poem = poetryCandidate && advice ? advice.poetry[poetryCandidate.id] ?? null : null;

  // ---- Ask handling ------------------------------------------------------
  function findCandidateInText(text: string): SommelierCandidate | null {
    const low = text.toLowerCase();
    return candidates.find((c) => {
      const names = [c.name_zh, c.name_en].filter((x): x is string => Boolean(x));
      return names.some((n) => text.includes(n) || low.includes(n.toLowerCase()));
    }) ?? null;
  }

  function runAsk(text: string) {
    const trimmed = text.trim();
    if (!trimmed) {
      setAskNotice('请先输入一句需求，例如「今晚吃牛排，开什么酒？」');
      setAskResult(null);
      return;
    }
    setAskNotice('');
    const res = classifyIntent(trimmed);
    setAskResult(res);
    setMode(res.mode);

    if (res.mode === 'recommend') {
      const next: Prefs = {
        color: res.prefs.color ?? '',
        body: res.prefs.body ?? '',
        tannin: res.prefs.tannin ?? '',
        acidity: res.prefs.acidity ?? '',
        food: res.prefs.food && FOOD_TAG_ORDER.includes(res.prefs.food) ? res.prefs.food : '',
      };
      setPrefs(next);
      setSubmitted(true);
      setSubmittedPrefs(next);
      setRecNotice('');
    } else if (res.mode === 'pairing') {
      if (res.prefs.food && advice?.pairing_principles[res.prefs.food]) {
        setFoodKey(res.prefs.food);
      }
    } else if (res.mode === 'service') {
      const found = findCandidateInText(trimmed);
      if (found) setServiceId(found.id);
    } else if (res.mode === 'poetry') {
      const found = findCandidateInText(trimmed);
      if (found) setPoetryId(found.id);
    }
  }

  function onAskSubmit(e: FormEvent) {
    e.preventDefault();
    runAsk(askText);
  }

  // ---- Recommendation handlers ------------------------------------------
  const setPref = (key: keyof Prefs) => (e: ChangeEvent<HTMLSelectElement>) =>
    setPrefs((p) => ({ ...p, [key]: e.target.value }));

  const presets: { label: string; prefs: Prefs }[] = [
    { label: '牛排晚餐', prefs: { color: 'red', body: 'full', tannin: 'high', acidity: '', food: 'red_meat' } },
    { label: '清爽白葡萄酒', prefs: { color: 'white', body: 'light', tannin: '', acidity: 'high', food: 'shellfish' } },
    { label: '轻松小酌', prefs: { color: '', body: 'light', tannin: 'low', acidity: '', food: '' } },
    { label: '宴客红葡萄酒', prefs: { color: 'red', body: '', tannin: '', acidity: '', food: 'red_meat' } },
    { label: '菌菇素食', prefs: { color: '', body: 'medium', tannin: 'low', acidity: 'high', food: 'mushroom' } },
  ];

  const applyPreset = (preset: Prefs) => {
    setPrefs(preset);
    setSubmitted(true);
    setSubmittedPrefs(preset);
    setRecNotice('');
  };

  // ---- Tasting handlers --------------------------------------------------
  function persistTasting(next: TastingNote[]) {
    setTastingNotes(next);
    try {
      localStorage.setItem(TASTING_KEY, JSON.stringify(next));
      setStorageOk(true);
    } catch {
      setStorageOk(false);
    }
  }

  function saveTasting() {
    const hasValue = Object.values(tastingValues).some((v) => v);
    if (!tastingWineName.trim() && !hasValue && !tastingNoteText.trim()) {
      setTastingNotice('请至少填写酒名、选择一项感知或写下综合描述。');
      return;
    }
    const note: TastingNote = {
      id: newId(),
      createdAt: new Date().toISOString().slice(0, 10),
      wineName: tastingWineName.trim(),
      wineMeta: tastingWineMeta.trim(),
      values: Object.fromEntries(Object.entries(tastingValues).filter(([, v]) => v)),
      note: tastingNoteText.trim(),
    };
    persistTasting([note, ...tastingNotes]);
    setTastingValues({});
    setTastingWineName('');
    setTastingWineMeta('');
    setTastingNoteText('');
    setTastingNotice('已保存到本机浏览器（未上传）。');
  }

  function deleteTasting(id: string) {
    if (!window.confirm('确定删除这条品鉴笔记？删除后无法恢复。')) return;
    persistTasting(tastingNotes.filter((n) => n.id !== id));
  }

  // ---- Cellar handlers ---------------------------------------------------
  function persistCellar(next: CellarEntry[]) {
    setCellar(next);
    try {
      localStorage.setItem(CELLAR_KEY, JSON.stringify(next));
      setStorageOk(true);
    } catch {
      setStorageOk(false);
    }
  }

  function saveCellar(e: FormEvent) {
    e.preventDefault();
    if (!cellarName.trim()) {
      setCellarNotice('请填写酒名或酒款名称。');
      return;
    }
    const entry: CellarEntry = {
      id: newId(),
      name: cellarName.trim(),
      vintage: cellarVintage.trim(),
      detail: cellarDetail.trim(),
      status: cellarStatus,
      note: cellarNote.trim(),
      addedAt: new Date().toISOString().slice(0, 10),
    };
    persistCellar([entry, ...cellar]);
    setCellarName('');
    setCellarVintage('');
    setCellarDetail('');
    setCellarStatus('收藏');
    setCellarNote('');
    setCellarNotice('已保存到本机酒窖（未上传）。');
  }

  function deleteCellar(id: string) {
    if (!window.confirm('确定从酒窖删除这条记录？删除后无法恢复。')) return;
    persistCellar(cellar.filter((e) => e.id !== id));
  }

  function addCandidateToCellar(c: SommelierCandidate) {
    const name = candidateLabel(c);
    const existing = cellar.find((e) => e.name === name && e.note.startsWith('从 AI 诗酒师推荐加入'));
    if (existing) {
      setRecNotice(`「${name}」已在本机酒窖中（状态：${existing.status}）。`);
      return;
    }
    const detailParts = [c.type === 'grape' ? '葡萄品种' : '产区'];
    if (c.signature_grapes.length) detailParts.push(`代表品种：${c.signature_grapes.slice(0, 3).join('、')}`);
    const entry: CellarEntry = {
      id: newId(),
      name,
      vintage: '',
      detail: detailParts.join(' · '),
      status: '收藏',
      note: '从 AI 诗酒师推荐加入；未对应具体酒款/年份。',
      addedAt: new Date().toISOString().slice(0, 10),
    };
    persistCellar([entry, ...cellar]);
    setRecNotice(`已把「${name}」存入本机酒窖（未对应具体酒款/年份）。`);
  }

  // ---- Label handler -----------------------------------------------------
  function updateLabelRow(key: string, patch: Partial<LabelRow>) {
    setLabelRows((rows) => rows.map((r) => (r.key === key ? { ...r, ...patch } : r)));
  }

  // -----------------------------------------------------------------------
  // Render
  // -----------------------------------------------------------------------

  const activeMode = MODES.find((m) => m.id === mode) ?? MODES[0];

  if (payloadError) {
    return (
      <div className="rounded-lg border border-danger/40 bg-danger/5 p-5 text-sm text-ink" role="alert">
        <p className="font-semibold">候选库加载失败</p>
        <p className="mt-1 text-ink/80">
          数据文件无法访问（{base}data/sommelier-*.json）。请刷新重试；若持续失败，说明部署产物缺少数据文件。
        </p>
      </div>
    );
  }
  if (!payload || !advice) {
    return (
      <div className="rounded-lg border border-sun/70 bg-white/70 p-5 text-sm text-ink/80" role="status" aria-live="polite">
        正在加载候选库与建议数据…
      </div>
    );
  }

  return (
    <div>
      {/* R28: six capability entries — delivered local rules vs planned model dialogue */}
      <section className="mb-6" aria-label="六大能力入口快捷切换">
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <h2 className="font-display text-xl font-bold text-ink">六大能力入口 · 快捷切换</h2>
          <p className="text-xs text-ink/80">
            已交付：本地规则引擎 / 本机存储（离线可用） · 规划中：模型对话（模型服务未配置）
          </p>
        </div>
        <div className="mt-3 grid gap-3 md:grid-cols-2 lg:grid-cols-3">
          {advice.capabilities.map((cap) => {
            const delivered = cap.status === 'delivered';
            const target = cap.modes[0] as Mode | undefined;
            const content = (
              <>
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <span className="flex items-center gap-2">
                    <SommelierGlyph kind={capabilityGlyph(cap.id)} size={24} />
                    <span className="font-display text-base font-bold text-vine-dark">{cap.label}</span>
                  </span>
                  <span
                    className={
                      delivered
                        ? 'rounded bg-vine/10 px-2 py-0.5 text-[11px] font-semibold text-vine-dark'
                        : 'rounded bg-parchment px-2 py-0.5 text-[11px] font-semibold text-ink'
                    }
                  >
                    {cap.status_label}
                  </span>
                </div>
                <p className="mt-1 text-xs text-ink/80">{cap.summary}</p>
                <p className="mt-2 text-[11px] text-ink/78">
                  引擎：{cap.engine_label} · {cap.availability}
                </p>
                <ul className="mt-2 list-disc space-y-0.5 pl-4 text-xs text-ink/80">
                  {cap.features.map((f) => <li key={f}>{f}</li>)}
                </ul>
                <p className="mt-2 text-[11px] text-ink/78">边界：{cap.limits.join(' ')}</p>
              </>
            );
            if (delivered && target) {
              return (
                <button
                  key={cap.id}
                  type="button"
                  onClick={() => setMode(target)}
                  className="rounded-lg border border-sun/70 bg-white/70 p-4 text-left transition hover:border-vine-dark hover:bg-white"
                >
                  {content}
                  <span className="mt-2 block text-xs font-semibold text-vine-dark">
                    进入：{cap.modes.map((m) => MODES.find((x) => x.id === m)?.label ?? m).join(' / ')} →
                  </span>
                </button>
              );
            }
            return (
              <div
                key={cap.id}
                className="rounded-lg border border-dashed border-sun bg-parchment/60 p-4"
                aria-label={`规划中能力：${cap.label}`}
              >
                {content}
                <p className="mt-2 text-xs font-semibold text-ink">
                  当前不可用：仅保留规划说明，不模拟对话或识别结果。
                </p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Ask box — deterministic local routing, disclosed as not an LLM */}
      <section className="rounded-lg border border-vine-dark/30 bg-vine/10 p-5" aria-labelledby="ask-heading">
        <h2 id="ask-heading" className="font-display text-xl font-bold text-ink">问问 AI 诗酒师</h2>
        <p className="mt-1 text-xs text-ink/80">
          输入一句需求：本地关键词解析后，自动切到对应模块并预填偏好。未接入大语言模型，不生成自由文本。
        </p>
        <form onSubmit={onAskSubmit} className="mt-3 flex flex-col gap-2 sm:flex-row">
          <label className="flex-1">
            <span className="sr-only">向 AI 诗酒师提问</span>
            <input
              className={inputCls}
              value={askText}
              onChange={(e) => setAskText(e.target.value)}
              placeholder="例如：今晚吃牛排，配什么酒？"
              maxLength={160}
            />
          </label>
          <button
            type="submit"
            className="rounded bg-vine-dark px-5 py-2 text-sm font-semibold text-white transition hover:opacity-90"
          >
            解析并前往
          </button>
        </form>
        <div className="mt-2 flex flex-wrap gap-2">
          {[
            '今晚吃牛排，配什么酒？',
            '推荐一款清爽的白葡萄酒',
            '这瓶酒需要醒多久？',
            '给黑皮诺写一段酒评',
            '想记录一次品鉴笔记',
          ].map((q) => (
            <button
              key={q}
              type="button"
              onClick={() => {
                setAskText(q);
                runAsk(q);
              }}
              className="rounded-full border border-vine-dark/40 bg-white/80 px-3 py-1 text-xs font-medium text-vine-dark transition hover:bg-vine-dark hover:text-white"
            >
              {q}
            </button>
          ))}
        </div>
        {askNotice && (
          <p className="mt-2 text-sm font-semibold text-ink" role="alert">{askNotice}</p>
        )}
        {askResult && (
          <div className="mt-3 rounded border border-sun/70 bg-white/85 p-3 text-xs text-ink/85" role="status" aria-live="polite">
            <p className="font-semibold text-ink">
              解析结果：前往「{MODES.find((m) => m.id === askResult.mode)?.label ?? askResult.mode}」
              {askResult.matched.length > 0 && (
                <span className="ml-2 font-normal text-ink/80">
                  命中关键词：{askResult.matched.join('、')}
                </span>
              )}
            </p>
            {Object.keys(askResult.prefs).length > 0 && (
              <p className="mt-1 text-ink/80">
                预填偏好：
                {[
                  askResult.prefs.color && `颜色=${COLOR_ZH[askResult.prefs.color]}`,
                  askResult.prefs.body && `酒体=${BODY_ZH[askResult.prefs.body]}`,
                  askResult.prefs.tannin && `单宁=${SCALE_ZH[askResult.prefs.tannin]}`,
                  askResult.prefs.acidity && `酸度=${SCALE_ZH[askResult.prefs.acidity]}`,
                  askResult.prefs.food && `搭配=${labelMap[askResult.prefs.food] ?? askResult.prefs.food}`,
                ].filter(Boolean).join(' · ')}
              </p>
            )}
            {askResult.notes.map((n, i) => (
              <p key={i} className="mt-1 text-ink/80">提示：{n}</p>
            ))}
            <p className="mt-1 text-ink/78">{askResult.disclosure}</p>
          </div>
        )}
      </section>

      {/* Mode tabs */}
      <div
        role="tablist"
        aria-label="AI 诗酒师能力模块"
        className="mt-6 grid grid-cols-2 gap-2 sm:grid-cols-4"
      >
        {MODES.map((m) => {
          const active = mode === m.id;
          return (
            <button
              key={m.id}
              type="button"
              role="tab"
              id={`tab-${m.id}`}
              aria-selected={active}
              aria-controls={`panel-${m.id}`}
              onClick={() => setMode(m.id)}
              className={
                active
                  ? 'rounded-lg border-2 border-vine-dark bg-vine-dark px-3 py-2 text-left text-white'
                  : 'rounded-lg border border-sun/70 bg-white/80 px-3 py-2 text-left text-ink transition hover:bg-white'
              }
            >
              <span className="block text-sm font-semibold">{m.label}</span>
              <span className={`block text-[11px] ${active ? 'text-ivory' : 'text-ink/78'}`}>{m.hint}</span>
            </button>
          );
        })}
      </div>

      <section
        id={`panel-${mode}`}
        role="tabpanel"
        aria-labelledby={`tab-${mode}`}
        className="mt-5"
        aria-label={`${activeMode.label}面板`}
      >
        {/* ============================ RECOMMEND ============================ */}
        {mode === 'recommend' && (
          <div>
            <div className={cardCls}>
              <div className="mb-4">
                <p className="mb-2 text-sm font-semibold text-ink">快速开始</p>
                <div className="flex flex-wrap gap-2">
                  {presets.map((preset) => (
                    <button
                      key={preset.label}
                      type="button"
                      onClick={() => applyPreset(preset.prefs)}
                      className="rounded-full border border-vine-dark/40 bg-white px-4 py-1.5 text-sm font-medium text-vine-dark transition hover:bg-vine-dark hover:text-white"
                    >
                      {preset.label}
                    </button>
                  ))}
                </div>
              </div>

              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
                <label className="flex flex-col gap-1 text-sm">
                  <span className="font-semibold text-ink">颜色</span>
                  <select value={prefs.color} onChange={setPref('color')} className={inputCls}>
                    <option value="">不限</option>
                    <option value="red">红葡萄酒</option>
                    <option value="white">白葡萄酒</option>
                  </select>
                </label>
                <label className="flex flex-col gap-1 text-sm">
                  <span className="font-semibold text-ink">酒体</span>
                  <select value={prefs.body} onChange={setPref('body')} className={inputCls}>
                    <option value="">不限</option>
                    <option value="light">轻盈</option>
                    <option value="medium">中等</option>
                    <option value="full">饱满</option>
                  </select>
                </label>
                <label className="flex flex-col gap-1 text-sm">
                  <span className="font-semibold text-ink">单宁</span>
                  <select value={prefs.tannin} onChange={setPref('tannin')} className={inputCls}>
                    <option value="">不限</option>
                    <option value="low">柔和</option>
                    <option value="medium">适中</option>
                    <option value="high">充沛</option>
                  </select>
                </label>
                <label className="flex flex-col gap-1 text-sm">
                  <span className="font-semibold text-ink">酸度</span>
                  <select value={prefs.acidity} onChange={setPref('acidity')} className={inputCls}>
                    <option value="">不限</option>
                    <option value="low">圆润</option>
                    <option value="medium">适中</option>
                    <option value="high">清爽</option>
                  </select>
                </label>
                <label className="flex flex-col gap-1 text-sm">
                  <span className="font-semibold text-ink">食物搭配</span>
                  <select value={prefs.food} onChange={setPref('food')} className={inputCls}>
                    <option value="">不限</option>
                    {FOOD_TAG_ORDER.filter((k) => labelMap[k]).map((k) => (
                      <option key={k} value={k}>{labelMap[k]}</option>
                    ))}
                  </select>
                </label>
              </div>

              <div className="mt-4 flex flex-wrap gap-2">
                <button
                  type="button"
                  onClick={() => { setSubmitted(true); setSubmittedPrefs(prefs); setRecNotice(''); }}
                  className="rounded bg-vine-dark px-5 py-2 font-semibold text-white transition hover:opacity-90"
                >
                  获取推荐
                </button>
                {submitted && (
                  <button
                    type="button"
                    onClick={() => {
                      setPrefs(EMPTY_PREFS);
                      setSubmitted(false);
                      setSubmittedPrefs(null);
                      setRecNotice('');
                    }}
                    className="rounded border border-vine-dark/40 bg-white px-5 py-2 font-semibold text-vine-dark transition hover:bg-vine-dark hover:text-white"
                  >
                    重置
                  </button>
                )}
              </div>
              <p className="mt-3 text-xs text-ink/78">
                打分维度：酒体 30% · 单宁 20% · 酸度 15% · 甜度 10% · 食物搭配 25%；
                未选择的维度按中性（0.5）处理，不臆测。匹配度只表示与你的偏好一致，不代表酒款品质或价格。
                每条推荐附「推荐解释」四字段：数据来源 / 规则 / 置信度 / 缺口。
              </p>
              {recNotice && (
                <p className="mt-2 text-sm font-semibold text-vine-dark" role="status">
                  {recNotice}
                  {' '}
                  <button
                    type="button"
                    onClick={() => setMode('cellar')}
                    className="underline underline-offset-2"
                  >
                    前往酒窖查看
                  </button>
                </p>
              )}
            </div>

            {submitted && (
              <div className="mt-5">
                {submittedPrefs && JSON.stringify(submittedPrefs) !== JSON.stringify(prefs) && (
                  <p className="mb-3 rounded-lg border border-vine-dark/30 bg-white/70 px-3 py-2 text-sm text-ink/85" role="status">
                    偏好已更改——下方列表已按新偏好实时重排，无需再次点击「获取推荐」。
                  </p>
                )}
                {recommendations.length === 0 ? (
                  <p className="text-ink/80">没有匹配的候选，请放宽条件（例如取消颜色或酒体限制）。</p>
                ) : (
                  <ul className="grid gap-3">
                    {recommendations.map((rec, i) => {
                      const w = rec.wine;
                      const sv = advice ? servingView(advice, w.id) : null;
                      const poemForWine = advice?.poetry[w.id];
                      const explanation = buildRecommendationExplanation(
                        w,
                        {
                          body: prefs.body,
                          tannin: prefs.tannin,
                          acidity: prefs.acidity,
                          food_pairing: prefs.food,
                        },
                        advice.recommendation_explanation,
                      );
                      return (
                        <li key={w.id} className="rounded-lg border border-sun/70 bg-white/85 p-4">
                          <div className="flex items-baseline justify-between gap-2">
                            <h3 className="font-display text-lg font-bold text-vine-dark">
                              {i + 1}. {candidateLabel(w)}
                              <span className="ml-2 font-sans text-xs font-normal text-ink/78">
                                {w.type === 'grape' ? '葡萄品种' : '产区'}
                              </span>
                            </h3>
                            <span className="shrink-0 rounded bg-sun/40 px-2 py-0.5 text-xs font-semibold text-ink">
                              匹配度 {Math.round(rec.score * 100)}%
                            </span>
                          </div>
                          <div className="mt-2">
                            <StructureChips c={w} />
                          </div>
                          {w.aroma.length > 0 && (
                            <p className="mt-2 text-sm text-ink/80">香气：{w.aroma.join('、')}</p>
                          )}
                          <ul className="mt-2 list-disc pl-5 text-sm text-ink/80">
                            {reasons(w, prefs, labelMap).map((r, ri) => <li key={ri}>{r}</li>)}
                          </ul>

                          {sv && (
                            <div className="mt-3 rounded border border-sun/70 bg-parchment/70 px-3 py-2 text-sm text-ink/85">
                              <span className="font-semibold text-ink">侍酒（风格级）：</span>
                              {sv.tempLabel} · {sv.glassName} · {sv.decantLabel}
                              <ServingGauge min={sv.tempMin} max={sv.tempMax} glass={sv.glassName} decant={sv.decantLabel} compact />
                              <details className="mt-1 text-xs">
                                <summary className="cursor-pointer font-medium text-vine-dark hover:underline">
                                  查看侍酒细节与边界
                                </summary>
                                <ul className="mt-1 list-disc space-y-1 pl-4 text-ink/80">
                                  <li>温度说明：{sv.tempNote}</li>
                                  <li>杯型理由：{sv.glassWhy}</li>
                                  <li>醒酒说明：{sv.decantReason}（醒酒时间不按年份机械推算，需看开瓶后状态）</li>
                                  <li>开瓶后：{sv.after}</li>
                                  <li>{advice.serving_scope_note}</li>
                                </ul>
                              </details>
                            </div>
                          )}

                          <details className="mt-3 rounded border border-sun/70 bg-white/70 p-3 text-xs" open>
                            <summary className="cursor-pointer text-sm font-semibold text-vine-dark">
                              推荐解释：数据来源 / 规则 / 置信度 / 缺口
                            </summary>
                            <dl className="mt-2 grid gap-2">
                              <div>
                                <dt className="font-semibold text-vine-dark">数据来源</dt>
                                <dd className="text-ink/80">
                                  {explanation.data_source.label}（{explanation.data_source.path}）
                                  <br />
                                  参与字段：{explanation.data_source.fields.join('、')}
                                  <br />
                                  {explanation.data_source.caveat}
                                </dd>
                              </div>
                              <div>
                                <dt className="font-semibold text-vine-dark">规则</dt>
                                <dd>
                                  <ul className="mt-1 space-y-1 text-ink/80">
                                    {explanation.rules.map((rule) => (
                                      <li key={rule.dimension}>
                                        <span className="rounded bg-parchment px-1.5 py-0.5 text-[11px] font-semibold text-ink">
                                          {advice.recommendation_explanation.status_labels[rule.status] ?? rule.status}
                                        </span>{' '}
                                        {rule.text}
                                      </li>
                                    ))}
                                  </ul>
                                </dd>
                              </div>
                              <div>
                                <dt className="font-semibold text-vine-dark">置信度</dt>
                                <dd className="text-ink/80">
                                  {explanation.confidence.label} · {explanation.confidence.basis}
                                  <br />
                                  公式：{advice.recommendation_explanation.confidence.formula}；阈值：≥
                                  {' '}{advice.recommendation_explanation.confidence.thresholds.high.toFixed(2)} 高 / ≥
                                  {' '}{advice.recommendation_explanation.confidence.thresholds.medium.toFixed(2)} 中
                                  <br />
                                  {explanation.confidence.disclosure}
                                </dd>
                              </div>
                              <div>
                                <dt className="font-semibold text-vine-dark">缺口</dt>
                                <dd className="text-ink/80">
                                  {explanation.gaps.length > 0 ? (
                                    <ul className="mt-1 list-disc space-y-0.5 pl-4">
                                      {explanation.gaps.map((gap) => <li key={gap}>{gap}</li>)}
                                    </ul>
                                  ) : (
                                    <p className="mt-1">本次所选维度均有候选数据，无数据缺口。</p>
                                  )}
                                  <ul className="mt-1 list-disc space-y-0.5 pl-4 text-ink/78">
                                    {explanation.global_gaps.map((gap) => <li key={gap}>{gap}</li>)}
                                  </ul>
                                </dd>
                              </div>
                            </dl>
                          </details>

                          <div className="mt-2 flex flex-wrap gap-3">
                            <details className="text-sm">
                              <summary className="cursor-pointer font-medium text-vine-dark hover:underline">
                                查看评分依据
                              </summary>
                              <div className="mt-2 grid gap-1 rounded bg-white/60 p-3">
                                {breakdown(w, prefs).map((d) => (
                                  <div key={d.key} className="flex items-center justify-between text-xs">
                                    <span className="text-ink/78">{d.label}</span>
                                    <span className="flex items-center gap-2">
                                      <span className="inline-block h-1.5 w-16 overflow-hidden rounded-full bg-sun/30">
                                        <span
                                          className="block h-full rounded-full bg-vine-dark"
                                          style={{ width: `${Math.round(d.value * 100)}%` }}
                                        />
                                      </span>
                                      <span className="w-10 text-right font-mono text-ink/78">
                                        {Math.round(d.value * 100)}%
                                      </span>
                                      <span className="w-12 text-right text-ink/78">
                                        ×{d.weight.toFixed(2)}
                                      </span>
                                    </span>
                                  </div>
                                ))}
                              </div>
                            </details>

                            {poemForWine && (
                              <details className="text-sm">
                                <summary className="cursor-pointer font-medium text-vine-dark hover:underline">
                                  诗意表达（风格化，非品鉴结论）
                                </summary>
                                <div className="mt-2 rounded bg-parchment/70 p-3 text-ink/85">
                                  <p className="font-display text-base font-semibold text-ink">{poemForWine.one_line}</p>
                                  {(poemForWine.paragraph ?? []).map((line, li) => (
                                    <p key={li} className="mt-1 text-sm">{line}</p>
                                  ))}
                                  <p className="mt-2 text-xs text-ink/78">
                                    依据：{(poemForWine.basis ?? []).join(' · ')}
                                  </p>
                                  <p className="mt-1 text-xs text-ink/78">{advice.poetry_scope_note}</p>
                                </div>
                              </details>
                            )}

                            <button
                              type="button"
                              onClick={() => addCandidateToCellar(w)}
                              className="text-sm font-medium text-vine-dark underline-offset-4 hover:underline"
                            >
                              加入酒窖
                            </button>
                          </div>
                        </li>
                      );
                    })}
                  </ul>
                )}
              </div>
            )}

            <p className="mt-5 text-xs text-ink/78">
              想让推荐更贴近一桌菜？
              <button
                type="button"
                onClick={() => setMode('pairing')}
                className="font-semibold text-vine-dark underline-offset-4 hover:underline"
              >
                去餐酒搭配实验室
              </button>
              ；想了解侍酒细节，去
              <button
                type="button"
                onClick={() => setMode('service')}
                className="font-semibold text-vine-dark underline-offset-4 hover:underline"
              >
                侍酒指南
              </button>
              。
            </p>
          </div>
        )}

        {/* ============================= PAIRING ============================= */}
        {mode === 'pairing' && (
          <div>
            <div className={cardCls}>
              <h2 className="font-display text-xl font-bold text-ink">餐酒搭配实验室</h2>
              <p className="mt-1 text-sm text-ink/80">
                先选菜的结构类型，再看搭配机制与候选。原则是化学与口感机制，不是「红酒配红肉」的口诀。
              </p>
              <div className="mt-3 flex flex-wrap gap-2" role="group" aria-label="食物类别">
                {foodKeys.map((key) => {
                  const active = key === foodKey;
                  return (
                    <button
                      key={key}
                      type="button"
                      aria-pressed={active}
                      onClick={() => setFoodKey(key)}
                      className={
                        active
                          ? 'rounded-full border border-vine-dark bg-vine-dark px-3 py-1 text-xs font-semibold text-white'
                          : 'rounded-full border border-sun/70 bg-white px-3 py-1 text-xs font-medium text-ink transition hover:bg-white/60'
                      }
                    >
                      {advice.pairing_principles[key]?.label ?? key}
                    </button>
                  );
                })}
              </div>

              {activePrinciple && (
                <div className="mt-5 grid gap-4 md:grid-cols-2">
                  <div className="rounded border border-sun/70 bg-white/85 p-4">
                    <h3 className="font-display text-lg font-bold text-ink">{activePrinciple.label}</h3>
                    <div className="mt-2 flex flex-wrap gap-2 text-xs text-ink/80">
                      <span className="rounded bg-parchment px-2 py-0.5">
                        理想酒体·{BODY_ZH[activePrinciple.wants.body] ?? activePrinciple.wants.body}
                      </span>
                      <span className="rounded bg-parchment px-2 py-0.5">
                        理想单宁·{SCALE_ZH[activePrinciple.wants.tannin] ?? activePrinciple.wants.tannin}
                      </span>
                      <span className="rounded bg-parchment px-2 py-0.5">
                        理想酸度·{SCALE_ZH[activePrinciple.wants.acidity] ?? activePrinciple.wants.acidity}
                      </span>
                    </div>
                    <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-ink/80">
                      {activePrinciple.why.map((line, i) => <li key={i}>{line}</li>)}
                    </ul>
                  </div>
                  <div className="rounded border border-sun/70 bg-white/85 p-4 text-sm text-ink/80">
                    <p><span className="font-semibold text-ink">应避开：</span>{activePrinciple.avoid}</p>
                    <p className="mt-2">
                      <span className="font-semibold text-ink">常见方向：</span>
                      {activePrinciple.examples.join('、')}
                    </p>
                    <p className="mt-2 text-xs text-ink/78">
                      机制优先：酸度 ↔ 脂肪、单宁 ↔ 蛋白质、甜度 ↔ 辣度/甜点、咸鲜 ↔ 单宁与酸度。
                      烹饪方式与酱汁往往比食材分类更重要。
                    </p>
                  </div>
                </div>
              )}
            </div>

            {activePrinciple && (
              <div className="mt-5">
                <h3 className="font-display text-lg font-bold text-ink">
                  结构匹配候选（前 {paired.length} 项）
                </h3>
                <p className="mt-1 text-xs text-ink/78">
                  排序依据：酒体/单宁/酸度与理想结构的差距；「候选数据标注」表示导出数据本身也把该候选标为适合此类。
                  结果基于风格级结构，不含具体调味、烹饪方式与个人耐受差异。
                </p>
                <ul className="mt-3 grid gap-3">
                  {paired.map(({ wine, fit, declared }) => {
                    const badgeCls =
                      fit.fit === 'best'
                        ? 'bg-vine-dark text-white'
                        : fit.fit === 'good'
                          ? 'bg-sun/50 text-ink'
                          : fit.fit === 'avoid'
                            ? 'bg-red-100 text-red-900'
                            : 'bg-white text-ink/80';
                    return (
                      <li key={wine.id} className="rounded-lg border border-sun/70 bg-white/85 p-4">
                        <div className="flex flex-wrap items-baseline justify-between gap-2">
                          <h4 className="font-display text-base font-bold text-vine-dark">
                            {candidateLabel(wine)}
                            <span className="ml-2 font-sans text-xs font-normal text-ink/78">
                              {wine.type === 'grape' ? '葡萄品种' : '产区'}
                            </span>
                          </h4>
                          <div className="flex flex-wrap gap-1.5">
                            <span className={`rounded px-2 py-0.5 text-xs font-semibold ${badgeCls}`}>
                              {FIT_LABEL[fit.fit]}
                            </span>
                            {declared && (
                              <span className="rounded border border-vine-dark/40 bg-white px-2 py-0.5 text-xs font-medium text-vine-dark">
                                候选数据标注适合此类
                              </span>
                            )}
                          </div>
                        </div>
                        <div className="mt-2">
                          <StructureChips c={wine} />
                        </div>
                        <ul className="mt-2 list-disc pl-5 text-sm text-ink/80">
                          {fit.reasons.map((r, ri) => <li key={ri}>{r}</li>)}
                        </ul>
                        {fit.conflicts.length > 0 && (
                          <ul className="mt-1 list-disc pl-5 text-sm text-red-900">
                            {fit.conflicts.map((r, ri) => <li key={ri}>{r}</li>)}
                          </ul>
                        )}
                      </li>
                    );
                  })}
                </ul>
              </div>
            )}
          </div>
        )}

        {/* ============================= SERVICE ============================= */}
        {mode === 'service' && (
          <div className={cardCls}>
            <h2 className="font-display text-xl font-bold text-ink">侍酒指南</h2>
            <p className="mt-1 text-sm text-ink/80">
              选择品种或产区，查看风格级侍酒建议：温度区间、杯型、醒酒依据与开瓶后保存。
              醒酒时间不按年份机械推算，必须依据开瓶后的香气与单宁状态。
            </p>
            <div className="mt-3 grid gap-3 sm:grid-cols-2">
              <label className="text-sm">
                <span className="mb-1 block font-semibold text-ink">筛选候选</span>
                <input
                  className={inputCls}
                  value={serviceFilter}
                  onChange={(e) => setServiceFilter(e.target.value)}
                  placeholder="输入中文名、英文名或代表品种，如 霞多丽 / Chablis"
                />
              </label>
              <label className="text-sm">
                <span className="mb-1 block font-semibold text-ink">选择候选</span>
                <select
                  className={inputCls}
                  value={serviceId}
                  onChange={(e) => setServiceId(e.target.value)}
                >
                  {serviceCandidate && !filteredServiceCandidates.some((c) => c.id === serviceCandidate.id) && (
                    <option value={serviceCandidate.id}>{candidateLabel(serviceCandidate)}（当前）</option>
                  )}
                  <CandidateOptions candidates={filteredServiceCandidates} />
                </select>
              </label>
            </div>

            {serviceCandidate && service ? (
              <div className="mt-5">
                <div className="flex flex-wrap items-center gap-2">
                  <h3 className="font-display text-lg font-bold text-vine-dark">
                    {candidateLabel(serviceCandidate)}
                  </h3>
                  <span className="text-xs text-ink/78">
                    {serviceCandidate.type === 'grape' ? '葡萄品种' : '产区'} · 风格级建议，不是对某一瓶酒的判断
                  </span>
                </div>
                <div className="mt-2">
                  <StructureChips c={serviceCandidate} />
                </div>
                <div className="mt-4 grid gap-3 md:grid-cols-2">
                  <div className="rounded border border-sun/70 bg-white/85 p-4">
                    <p className="text-xs font-semibold uppercase tracking-wide text-ink/78">侍酒温度</p>
                    <p className="mt-1 font-display text-2xl font-bold text-vine-dark">{service.tempLabel}</p>
                    <div className="mt-2">
                      <ServingGauge min={service.tempMin} max={service.tempMax} glass={service.glassName} decant="" />
                    </div>
                    <p className="mt-1 text-sm text-ink/80">{service.tempNote}</p>
                  </div>
                  <div className="rounded border border-sun/70 bg-white/85 p-4">
                    <p className="text-xs font-semibold uppercase tracking-wide text-ink/78">杯型</p>
                    <p className="mt-1 font-display text-lg font-bold text-vine-dark">{service.glassName}</p>
                    <p className="mt-1 text-sm text-ink/80">{service.glassWhy}</p>
                  </div>
                  <div className="rounded border border-sun/70 bg-white/85 p-4">
                    <p className="text-xs font-semibold uppercase tracking-wide text-ink/78">醒酒 / 换瓶</p>
                    <p className="mt-1 font-display text-lg font-bold text-vine-dark">{service.decantLabel}</p>
                    <p className="mt-1 text-sm text-ink/80">{service.decantReason}</p>
                    <p className="mt-2 text-xs text-ink/78">
                      提示：醒酒时间依据结构而非年份机械推算；开瓶后先闻香，再决定是否换瓶与时长。
                    </p>
                  </div>
                  <div className="rounded border border-sun/70 bg-white/85 p-4">
                    <p className="text-xs font-semibold uppercase tracking-wide text-ink/78">开瓶后保存</p>
                    <p className="mt-1 text-sm text-ink/80">{service.after}</p>
                  </div>
                </div>
                <p className="mt-3 rounded border border-sun/70 bg-parchment/70 p-3 text-xs text-ink/80">
                  {advice.serving_scope_note}
                  {serviceCandidate.type === 'appellation' && serviceCandidate.signature_grapes.length > 0 && (
                    <> 产区风格继承自代表品种：{serviceCandidate.signature_grapes.slice(0, 4).join('、')}。</>
                  )}
                </p>
              </div>
            ) : (
              <p className="mt-4 text-sm text-ink/78">请选择一个候选以查看侍酒建议。</p>
            )}
          </div>
        )}

        {/* ============================= TASTING ============================= */}
        {mode === 'tasting' && (
          <div>
            <div className={cardCls}>
              <h2 className="font-display text-xl font-bold text-ink">系统品鉴笔记</h2>
              <p className="mt-1 text-sm text-ink/80">
                按「外观 → 香气 → 口感 → 综合判断」四步记录你的个人感知。
                笔记只保存在本机浏览器（localStorage），不上传；内容是个人感知，不是客观品质结论。
              </p>
              {!storageOk && (
                <p className="mt-2 rounded bg-red-50 px-3 py-2 text-xs font-semibold text-red-800" role="alert">
                  注意：浏览器存储不可用或空间不足，笔记仅保存在当前页面内存中，刷新后会丢失。
                </p>
              )}

              <div className="mt-4 grid gap-3 sm:grid-cols-2">
                <label className="text-sm">
                  <span className="mb-1 block font-semibold text-ink">酒名 / 酒款（可选）</span>
                  <input
                    className={inputCls}
                    value={tastingWineName}
                    onChange={(e) => setTastingWineName(e.target.value)}
                    placeholder="如：勃艮第黑皮诺 2021"
                    maxLength={80}
                  />
                </label>
                <label className="text-sm">
                  <span className="mb-1 block font-semibold text-ink">补充信息（可选）</span>
                  <input
                    className={inputCls}
                    value={tastingWineMeta}
                    onChange={(e) => setTastingWineMeta(e.target.value)}
                    placeholder="产区 / 年份 / 品种 / 温度"
                    maxLength={120}
                  />
                </label>
              </div>

              <div className="mt-4 grid gap-4">
                {tastingSections.map((section) => (
                  <fieldset key={section.key} className="rounded border border-sun/70 bg-white/80 p-4">
                    <legend className="px-2 font-display text-base font-bold text-ink">{section.label}</legend>
                    <p className="text-xs text-ink/78">{section.note}</p>
                    <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                      {(section.fields ?? []).map((field) => {
                        const valueKey = `${section.key}.${field.key}`;
                        return (
                          <label key={field.key} className="text-sm">
                            <span className="mb-1 block font-semibold text-ink">{field.label}</span>
                            <select
                              className={inputCls}
                              value={tastingValues[valueKey] ?? ''}
                              onChange={(e) =>
                                setTastingValues((prev) => ({ ...prev, [valueKey]: e.target.value }))
                              }
                            >
                              <option value="">未记录</option>
                              {field.options.map((o) => (
                                <option key={o} value={o}>{o}</option>
                              ))}
                            </select>
                          </label>
                        );
                      })}
                    </div>
                  </fieldset>
                ))}
              </div>

              <label className="mt-4 block text-sm">
                <span className="mb-1 block font-semibold text-ink">综合描述 / 个人结论</span>
                <textarea
                  className={inputCls}
                  rows={3}
                  value={tastingNoteText}
                  onChange={(e) => setTastingNoteText(e.target.value)}
                  placeholder="平衡度、余味、典型性、适饮状态……用你自己的话记录。"
                  maxLength={500}
                />
              </label>

              <div className="mt-4 flex flex-wrap items-center gap-3">
                <button
                  type="button"
                  onClick={saveTasting}
                  className="rounded bg-vine-dark px-5 py-2 font-semibold text-white transition hover:opacity-90"
                >
                  保存品鉴笔记（本机）
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setTastingValues({});
                    setTastingWineName('');
                    setTastingWineMeta('');
                    setTastingNoteText('');
                    setTastingNotice('');
                  }}
                  className="rounded border border-vine-dark/40 bg-white px-4 py-2 text-sm font-semibold text-vine-dark transition hover:bg-vine-dark hover:text-white"
                >
                  清空表单
                </button>
                {tastingNotice && (
                  <span className="text-sm font-semibold text-vine-dark" role="status">{tastingNotice}</span>
                )}
              </div>
            </div>

            <div className="mt-5">
              <h3 className="font-display text-lg font-bold text-ink">
                我的品鉴笔记（{tastingNotes.length}）
              </h3>
              {!storageLoaded ? (
                <p className="mt-2 text-sm text-ink/78">正在读取本机记录…</p>
              ) : tastingNotes.length === 0 ? (
                <p className="mt-2 text-sm text-ink/78">还没有记录。保存第一条后只保存在本机浏览器。</p>
              ) : (
                <ul className="mt-3 grid gap-3">
                  {tastingNotes.map((note) => {
                    const entries = Object.entries(note.values ?? {});
                    return (
                      <li key={note.id} className="rounded-lg border border-sun/70 bg-white/85 p-4">
                        <div className="flex flex-wrap items-baseline justify-between gap-2">
                          <h4 className="font-display text-base font-bold text-vine-dark">
                            {note.wineName || '未命名品鉴记录'}
                            {note.wineMeta && (
                              <span className="ml-2 font-sans text-xs font-normal text-ink/78">{note.wineMeta}</span>
                            )}
                          </h4>
                          <span className="text-xs text-ink/78">{note.createdAt}</span>
                        </div>
                        {entries.length > 0 && (
                          <ul className="mt-2 grid gap-1 text-sm text-ink/80 sm:grid-cols-2">
                            {entries.map(([k, v]) => (
                              <li key={k}>
                                <span className="text-ink/78">{tastingFieldLabels[k] ?? k}：</span>{v}
                              </li>
                            ))}
                          </ul>
                        )}
                        {note.note && <p className="mt-2 text-sm text-ink/80">{note.note}</p>}
                        <button
                          type="button"
                          onClick={() => deleteTasting(note.id)}
                          className="mt-2 text-xs font-semibold text-red-800 underline-offset-4 hover:underline"
                        >
                          删除这条记录
                        </button>
                      </li>
                    );
                  })}
                </ul>
              )}
            </div>
          </div>
        )}

        {/* ============================= POETRY ============================= */}
        {mode === 'poetry' && (
          <div className={cardCls}>
            <h2 className="font-display text-xl font-bold text-ink">诗酒 · 有依据的表达</h2>
            <p className="mt-1 text-sm text-ink/80">
              从候选的真实属性（颜色、酒体、香气、酸度、单宁）取词，生成风格化表达。
              禁用空泛套话（灵魂、时光、岁月、诗和远方），不编酒庄故事，也不冒充对该瓶酒的品鉴结论。
            </p>
            <label className="mt-4 block text-sm">
              <span className="mb-1 block font-semibold text-ink">选择品种或产区</span>
              <select className={inputCls} value={poetryId} onChange={(e) => setPoetryId(e.target.value)}>
                <CandidateOptions candidates={candidates} />
              </select>
            </label>

            {poetryCandidate && poem ? (
              <div className="mt-4">
                <div className="rounded-lg border border-sun/70 bg-parchment/70 p-5">
                  <p className="text-xs font-semibold uppercase tracking-wide text-ink/78">
                    {candidateLabel(poetryCandidate)} · 风格化表达
                  </p>
                  <p className="mt-2 font-display text-xl font-bold text-vine-dark">{poem.one_line}</p>
                  {(poem.paragraph ?? []).map((line, i) => (
                    <p key={i} className="mt-2 text-sm text-ink/85">{line}</p>
                  ))}
                  <p className="mt-3 text-xs text-ink/78">
                    取词依据：{(poem.basis ?? []).join(' · ') || '候选结构数据不足'}
                  </p>
                  <p className="mt-1 text-xs text-ink/78">{advice.poetry_scope_note}</p>
                </div>
                <p className="mt-3 text-xs text-ink/78">
                  当前由本地确定性模板生成（非大模型自由写作）；诗句不构成专业品鉴结论或购买建议。
                  换个候选，表达会随真实结构变化。
                </p>
              </div>
            ) : (
              <p className="mt-4 text-sm text-ink/78">该候选暂无诗酒表达数据。</p>
            )}
          </div>
        )}

        {/* ============================= CELLAR ============================= */}
        {mode === 'cellar' && (
          <div>
            <div className={cardCls}>
              <h2 className="font-display text-xl font-bold text-ink">我的酒窖（本机）</h2>
              <p className="mt-1 text-sm text-ink/80">
                记录你在意的酒款与状态。仅保存在本机浏览器（localStorage），不上传、不云同步；清除浏览器数据会丢失。
                这里不判断真伪、价格或投资价值。
              </p>
              {!storageOk && (
                <p className="mt-2 rounded bg-red-50 px-3 py-2 text-xs font-semibold text-red-800" role="alert">
                  注意：浏览器存储不可用或空间不足，记录仅保存在当前页面内存中，刷新后会丢失。
                </p>
              )}
              <div className="mt-3 flex flex-wrap gap-2 text-xs">
                {(['收藏', '待开', '已喝'] as CellarStatus[]).map((s) => (
                  <span key={s} className="rounded bg-parchment px-2 py-0.5 text-ink/80">
                    {s}：{cellar.filter((e) => e.status === s).length}
                  </span>
                ))}
              </div>

              <form onSubmit={saveCellar} className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                <label className="text-sm">
                  <span className="mb-1 block font-semibold text-ink">酒名 / 酒款 *</span>
                  <input
                    className={inputCls}
                    value={cellarName}
                    onChange={(e) => setCellarName(e.target.value)}
                    placeholder="如：Domaine X 黑皮诺"
                    maxLength={80}
                  />
                </label>
                <label className="text-sm">
                  <span className="mb-1 block font-semibold text-ink">年份</span>
                  <input
                    className={inputCls}
                    value={cellarVintage}
                    onChange={(e) => setCellarVintage(e.target.value)}
                    placeholder="如 2021，NV 可留空"
                    maxLength={20}
                  />
                </label>
                <label className="text-sm">
                  <span className="mb-1 block font-semibold text-ink">状态</span>
                  <select
                    className={inputCls}
                    value={cellarStatus}
                    onChange={(e) => setCellarStatus(e.target.value as CellarStatus)}
                  >
                    <option value="收藏">收藏</option>
                    <option value="待开">待开</option>
                    <option value="已喝">已喝</option>
                  </select>
                </label>
                <label className="text-sm">
                  <span className="mb-1 block font-semibold text-ink">产区 / 品种</span>
                  <input
                    className={inputCls}
                    value={cellarDetail}
                    onChange={(e) => setCellarDetail(e.target.value)}
                    placeholder="如：勃艮第 · 黑皮诺"
                    maxLength={100}
                  />
                </label>
                <label className="text-sm sm:col-span-2">
                  <span className="mb-1 block font-semibold text-ink">备注</span>
                  <input
                    className={inputCls}
                    value={cellarNote}
                    onChange={(e) => setCellarNote(e.target.value)}
                    placeholder="购买渠道、存放位置、计划什么时候开……"
                    maxLength={200}
                  />
                </label>
                <div className="sm:col-span-2 lg:col-span-3 flex flex-wrap items-center gap-3">
                  <button
                    type="submit"
                    className="rounded bg-vine-dark px-5 py-2 font-semibold text-white transition hover:opacity-90"
                  >
                    存入本机酒窖
                  </button>
                  {cellarNotice && (
                    <span className="text-sm font-semibold text-vine-dark" role="status">{cellarNotice}</span>
                  )}
                </div>
              </form>
            </div>

            <div className="mt-5">
              <h3 className="font-display text-lg font-bold text-ink">酒窖清单（{cellar.length}）</h3>
              {!storageLoaded ? (
                <p className="mt-2 text-sm text-ink/78">正在读取本机记录…</p>
              ) : cellar.length === 0 ? (
                <p className="mt-2 text-sm text-ink/78">酒窖还是空的。也可以在「推荐」里把候选加入酒窖。</p>
              ) : (
                <ul className="mt-3 grid gap-3">
                  {cellar.map((entry) => (
                    <li key={entry.id} className="rounded-lg border border-sun/70 bg-white/85 p-4">
                      <div className="flex flex-wrap items-baseline justify-between gap-2">
                        <h4 className="font-display text-base font-bold text-vine-dark">
                          {entry.name}
                          {entry.vintage && <span className="ml-2 font-sans text-sm font-normal text-ink/80">{entry.vintage}</span>}
                        </h4>
                        <span className="rounded bg-parchment px-2 py-0.5 text-xs font-semibold text-ink">
                          {entry.status}
                        </span>
                      </div>
                      {entry.detail && <p className="mt-1 text-sm text-ink/80">{entry.detail}</p>}
                      {entry.note && <p className="mt-1 text-sm text-ink/80">{entry.note}</p>}
                      <div className="mt-2 flex items-center gap-3">
                        <span className="text-xs text-ink/78">加入于 {entry.addedAt || '—'}</span>
                        <button
                          type="button"
                          onClick={() => deleteCellar(entry.id)}
                          className="text-xs font-semibold text-red-800 underline-offset-4 hover:underline"
                        >
                          删除
                        </button>
                      </div>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        )}

        {/* ============================== LABEL ============================== */}
        {mode === 'label' && (
          <div>
            <div className="rounded-lg border border-sun bg-sun/20 p-4 text-sm text-ink">
              <p className="font-semibold">模型服务未配置：酒标照片自动识别（OCR / 视觉模型）当前不可用。</p>
              <p className="mt-1 text-xs text-ink/80">
                本模块不假装识别成功，也不从模糊信息猜字段。它提供人工核对清单与三档可信度记录：
                「已确认」= 你在标签上直接读到；「高概率」= 依据产区/品种推断但需复核；「待确认」= 信息缺失，不作为事实。
              </p>
            </div>

            <div className={`${cardCls} mt-5`}>
              <h2 className="font-display text-xl font-bold text-ink">酒标人工核对工作台</h2>
              <p className="mt-1 text-sm text-ink/80">
                对照你手上的酒标逐项填写，并标注你的把握程度。只有「已确认」的字段会被当成事实。
              </p>
              <div className="mt-4 grid gap-3">
                {labelRows.map((row) => (
                  <div key={row.key} className="grid gap-2 sm:grid-cols-[160px_1fr_150px] sm:items-end">
                    <label className="text-sm">
                      <span className="mb-1 block font-semibold text-ink">{row.label}</span>
                    </label>
                    <label className="text-sm">
                      <span className="sr-only">{row.label} 内容</span>
                      <input
                        className={inputCls}
                        value={row.value}
                        onChange={(e) => updateLabelRow(row.key, { value: e.target.value })}
                        placeholder="照抄标签上的原文；看不清就留空"
                        maxLength={120}
                      />
                    </label>
                    <label className="text-sm">
                      <span className="sr-only">{row.label} 可信度</span>
                      <select
                        className={inputCls}
                        value={row.status}
                        onChange={(e) => updateLabelRow(row.key, { status: e.target.value as LabelStatus })}
                      >
                        <option value="confirmed">已确认（直接读到）</option>
                        <option value="likely">高概率（推断，需复核）</option>
                        <option value="pending">待确认（不当作事实）</option>
                      </select>
                    </label>
                  </div>
                ))}
              </div>

              <div className="mt-5 grid gap-3 md:grid-cols-3">
                {(['confirmed', 'likely', 'pending'] as LabelStatus[]).map((status) => {
                  const rows = labelRows.filter((r) => r.status === status);
                  const titleCls =
                    status === 'confirmed'
                      ? 'text-vine-dark'
                      : status === 'likely'
                        ? 'text-ink'
                        : 'text-ink/80';
                  return (
                    <div key={status} className="rounded border border-sun/70 bg-white/85 p-3">
                      <h3 className={`font-display text-base font-bold ${titleCls}`}>
                        {LABEL_STATUS_LABEL[status]}（{rows.length}）
                      </h3>
                      {rows.length === 0 ? (
                        <p className="mt-1 text-xs text-ink/78">暂无字段</p>
                      ) : (
                        <ul className="mt-2 space-y-1 text-sm text-ink/80">
                          {rows.map((r) => (
                            <li key={r.key}>
                              <span className="text-ink/78">{r.label}：</span>
                              {r.value.trim() || '（未填写）'}
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  );
                })}
              </div>
              <p className="mt-3 text-xs text-ink/78">
                说明：高概率与待确认字段不会被呈现为事实，也不能替代对具体酒款的核实。
                单张酒标照片上传与自动识别属于规划中能力，需要服务端模型配置；当前仅支持人工对照。
              </p>
            </div>

            <div className={`${cardCls} mt-5`}>
              <h3 className="font-display text-lg font-bold text-ink">酒标常见字段核对清单</h3>
              <p className="mt-1 text-xs text-ink/78">
                字段含义与常见误读，来自 AI 诗酒师 Skill 的 label checklist。
              </p>
              <ul className="mt-3 grid gap-3">
                {(advice.label_checklist ?? []).map((item) => (
                  <li key={item.field} className="rounded border border-sun/70 bg-white/85 p-3 text-sm">
                    <p className="font-semibold text-ink">{item.field}</p>
                    <p className="mt-1 text-ink/80">{item.what}</p>
                    <p className="mt-1 text-xs text-ink/78">注意：{item.caution}</p>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}

        {/* ============================= ACADEMY ============================= */}
        {mode === 'academy' && (
          <div>
            <div className={cardCls}>
              <h2 className="font-display text-xl font-bold text-ink">诗酒学院 · 知识路径与能力边界</h2>
              <p className="mt-1 text-sm text-ink/80">
                专业是底座：先把结构、品种、产区、酿造与侍酒学明白，再谈推荐与表达。
                以下链接通往 uWine 的知识体系与交互工具。
              </p>
              <div className="mt-4 grid gap-3 md:grid-cols-2">
                <div className="rounded border border-sun/70 bg-white/85 p-4">
                  <h3 className="font-display text-base font-bold text-vine-dark">01 · 基础与风土</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-ink/80">
                    <li><a className="font-semibold text-vine-dark underline underline-offset-4" href={href('knowledge/')}>知识体系总览</a>：12 个核心变量与章节</li>
                    <li><a className="font-semibold text-vine-dark underline underline-offset-4" href={href('knowledge/grapes/')}>葡萄品种图鉴</a>：品种结构与风格</li>
                    <li><a className="font-semibold text-vine-dark underline underline-offset-4" href={href('knowledge/winemaking/')}>酿造工艺</a>：从发酵到陈年</li>
                    <li><a className="font-semibold text-vine-dark underline underline-offset-4" href={href('atlas/')}>产区地图</a>：气候、法规与风格</li>
                  </ul>
                </div>
                <div className="rounded border border-sun/70 bg-white/85 p-4">
                  <h3 className="font-display text-base font-bold text-vine-dark">02 · 品鉴与餐桌</h3>
                  <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-ink/80">
                    <li><a className="font-semibold text-vine-dark underline underline-offset-4" href={href('framework/')}>12 变量框架</a>：酸度、单宁、酒体、温度……</li>
                    <li><a className="font-semibold text-vine-dark underline underline-offset-4" href={href('discovery/')}>品鉴实验室</a>：对照实验与个人记录</li>
                    <li><a className="font-semibold text-vine-dark underline underline-offset-4" href={href('knowledge/history/')}>葡萄酒历史</a>：风格如何形成</li>
                    <li>
                      <button
                        type="button"
                        onClick={() => setMode('pairing')}
                        className="font-semibold text-vine-dark underline underline-offset-4"
                      >
                        餐酒搭配实验室
                      </button>
                      ：从菜的结构出发
                    </li>
                  </ul>
                </div>
              </div>
            </div>

            <div className={`${cardCls} mt-5`}>
              <h3 className="font-display text-lg font-bold text-ink">AI 诗酒师 Skill（独立可复用）</h3>
              <p className="mt-1 text-sm text-ink/80">
                与网页共用同一套规则与证据分级（A–F）：14 个知识模块、8 个标准工作流、4 个结构化输出模板、
                62 条评测用例。位于仓库 <code className="rounded bg-parchment px-1.5 py-0.5 text-xs">skills/ai-sommelier/</code>，
                可独立安装给其他智能体使用。
              </p>
              <ul className="mt-3 grid gap-1 text-sm text-ink/80 sm:grid-cols-2">
                {[
                  'wine-fundamentals · 葡萄酒基础',
                  'grape-varieties · 葡萄品种',
                  'wine-regions · 产区与法规',
                  'viticulture-terroir · 栽培与风土',
                  'winemaking · 酿造工艺',
                  'wine-tasting · 系统品鉴',
                  'food-pairing · 餐酒搭配',
                  'wine-service · 侍酒服务',
                  'wine-storage · 储存管理',
                  'wine-faults · 缺陷诊断',
                  'sparkling-wine · 起泡酒',
                  'fortified-wine · 加强酒',
                  'wine-culture · 文化、健康与责任',
                  'poetry-and-wine · 有依据的诗酒表达',
                ].map((item) => (
                  <li key={item}>· {item}</li>
                ))}
              </ul>
            </div>

            <div className={`${cardCls} mt-5`}>
              <h3 className="font-display text-lg font-bold text-ink">诚实的能力边界</h3>
              <div className="mt-3 overflow-x-auto">
                <table className="w-full min-w-[600px] border-collapse text-left text-sm text-ink/80">
                  <thead>
                    <tr className="border-b border-sun/70 text-ink">
                      <th className="py-2 pr-3 font-semibold">能力</th>
                      <th className="py-2 pr-3 font-semibold">当前状态</th>
                      <th className="py-2 font-semibold">说明</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr className="border-b border-sun/40">
                      <td className="py-2 pr-3">推荐 / 搭配 / 侍酒</td>
                      <td className="py-2 pr-3 font-semibold text-vine-dark">本地可用</td>
                      <td className="py-2">确定性规则，可解释，不编造价格、评分或品鉴结论。</td>
                    </tr>
                    <tr className="border-b border-sun/40">
                      <td className="py-2 pr-3">品鉴框架 / 诗酒表达</td>
                      <td className="py-2 pr-3 font-semibold text-vine-dark">本地可用</td>
                      <td className="py-2">基于数据真实字段；诗酒为风格化表达，非品鉴结论。</td>
                    </tr>
                    <tr className="border-b border-sun/40">
                      <td className="py-2 pr-3">自然语言对话</td>
                      <td className="py-2 pr-3 font-semibold text-ink">本地关键词解析</td>
                      <td className="py-2">未接入大语言模型；仅用于跳转与预填，不是自由对话。</td>
                    </tr>
                    <tr className="border-b border-sun/40">
                      <td className="py-2 pr-3">酒标照片识别</td>
                      <td className="py-2 pr-3 font-semibold text-ink">未配置模型</td>
                      <td className="py-2">当前提供人工核对清单与三档可信字段记录，不假装 OCR。</td>
                    </tr>
                    <tr>
                      <td className="py-2 pr-3">酒窖 / 品鉴笔记</td>
                      <td className="py-2 pr-3 font-semibold text-vine-dark">本机浏览器</td>
                      <td className="py-2">localStorage 保存，不上传、不云同步。</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}
      </section>

      <p className="mt-6 rounded border border-sun/70 bg-white/70 p-3 text-xs text-ink/80">
        理性饮酒：未成年人请勿饮酒。孕期、备孕、服药期间或需要开车时请勿饮酒；如需替代，可选无酒精饮品。
        AI 诗酒师提供风格级参考，不提供健康建议，也不替代真人侍酒师对具体酒款、年份与储存状态的判断。
      </p>
    </div>
  );
}
