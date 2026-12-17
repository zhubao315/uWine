import { useMemo, useState } from 'react';

/** A recommendable wine candidate, exported at build time by
 *  pipelines/sommelier/export.py. Structure attributes are normalized to
 *  light/medium/full (body) or low/medium/high (tannin/acidity). */
export interface Candidate {
  id: string;
  name_zh: string | null;
  name_en: string | null;
  type: 'grape' | 'appellation';
  color: 'red' | 'white' | null;
  body: 'light' | 'medium' | 'full' | null;
  tannin: 'low' | 'medium' | 'high' | null;
  acidity: 'low' | 'medium' | 'high' | null;
  sweetness: string;
  food_pairings: string[];
  aroma: string[];
  signature_grapes: string[];
  styles: string[];
}

interface Props {
  candidates: Candidate[];
}

type Level = 'light' | 'medium' | 'full';
type Scale = 'low' | 'medium' | 'high';

interface Prefs {
  color: '' | 'red' | 'white';
  body: '' | Level;
  tannin: '' | Scale;
  acidity: '' | Scale;
  food: string;
}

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

function sweetnessScore(wineSweet: string | null, pref: string): number {
  if (!wineSweet || !pref) return 0.5;
  if (wineSweet === pref) return 1;
  if (wineSweet === 'off-dry' || pref === 'off-dry') return 0.7;
  return 0.3;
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

function compositeScore(w: Candidate, prefs: Prefs): number {
  const scores = dimensionScores(w, prefs);
  let total = 0;
  for (const dim of Object.keys(WEIGHTS) as (keyof typeof WEIGHTS)[]) {
    total += scores[dim] * WEIGHTS[dim];
  }
  return Math.round(total * 1000) / 1000;
}

interface DimensionScore {
  key: keyof typeof WEIGHTS;
  label: string;
  value: number;
  weight: number;
}

const DIM_LABELS: Record<keyof typeof WEIGHTS, string> = {
  body_match: '酒体',
  tannin_match: '单宁',
  acidity_match: '酸度',
  sweetness_match: '甜度',
  food_pairing: '食物搭配',
};

function dimensionScores(w: Candidate, prefs: Prefs): Record<keyof typeof WEIGHTS, number> {
  return {
    body_match: prefs.body ? bodyScore(w.body, prefs.body) : 0.5,
    tannin_match: prefs.tannin ? levelScore(w.tannin, prefs.tannin) : 0.5,
    acidity_match: prefs.acidity ? levelScore(w.acidity, prefs.acidity) : 0.5,
    sweetness_match: 0.5,
    food_pairing: prefs.food ? foodPairingScore(w.food_pairings, prefs.food) : 0.5,
  };
}

function breakdown(w: Candidate, prefs: Prefs): DimensionScore[] {
  const scores = dimensionScores(w, prefs);
  return (Object.keys(WEIGHTS) as (keyof typeof WEIGHTS)[]).map((key) => ({
    key,
    label: DIM_LABELS[key],
    value: scores[key],
    weight: WEIGHTS[key],
  }));
}

function reasons(w: Candidate, prefs: Prefs): string[] {
  const out: string[] = [];
  const bodyZh: Record<string, string> = { light: '轻盈', medium: '中等', full: '饱满' };
  if (prefs.body && w.body === prefs.body) out.push(`酒体${bodyZh[w.body] ?? ''}，符合偏好`);

  const tanninZh: Record<string, string> = { low: '单宁柔和', medium: '单宁适中', high: '单宁充沛' };
  if (prefs.tannin && w.tannin === prefs.tannin) out.push(tanninZh[w.tannin] ?? '');

  const acidityZh: Record<string, string> = { low: '酸度圆润', medium: '酸度适中', high: '酸度清爽' };
  if (prefs.acidity && w.acidity === prefs.acidity) out.push(acidityZh[w.acidity] ?? '');

  const foodZh: Record<string, string> = {
    red_meat: '红肉', white_fish: '白肉/海鲜', shellfish: '贝类',
    poultry: '禽类', vegetarian: '素食',
  };
  if (prefs.food && w.food_pairings.includes(prefs.food)) {
    out.push(`适合搭配${foodZh[prefs.food] ?? ''}`);
  }

  if (w.type === 'appellation' && w.signature_grapes.length) {
    out.push('代表品种：' + w.signature_grapes.slice(0, 3).join('、'));
  }
  if (!out.length) out.push('基于结构特征的综合匹配');
  return out.slice(0, 4);
}

/** Mirror of the Python diversity pass: spread equal-score candidates across
 *  distinct structural signatures so the top-N shows range, not clones. */
function diversify(scored: { wine: Candidate; score: number }[], topN: number) {
  const bands: { wine: Candidate; score: number }[][] = [];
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

  const result: { wine: Candidate; score: number }[] = [];
  for (const band of bands) {
    const groups = new Map<string, { wine: Candidate; score: number }[]>();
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

const FOOD_OPTIONS = [
  { value: '', label: '不限' },
  { value: 'red_meat', label: '红肉（牛排、羊肉）' },
  { value: 'white_fish', label: '白肉/海鲜' },
  { value: 'shellfish', label: '贝类' },
  { value: 'poultry', label: '禽类（鸡肉、鸭肉）' },
  { value: 'vegetarian', label: '素食' },
];

export default function SommelierPicker({ candidates }: Props) {
  const [prefs, setPrefs] = useState<Prefs>({
    color: '', body: '', tannin: '', acidity: '', food: '',
  });
  const [submitted, setSubmitted] = useState(false);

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

  const set = (key: keyof Prefs) => (e: React.ChangeEvent<HTMLSelectElement>) =>
    setPrefs((p) => ({ ...p, [key]: e.target.value }));

  const presets: { label: string; prefs: Prefs }[] = [
    { label: '牛排晚餐', prefs: { color: 'red', body: 'full', tannin: 'high', acidity: '', food: 'red_meat' } },
    { label: '清爽白葡萄酒', prefs: { color: 'white', body: 'light', tannin: '', acidity: 'high', food: 'shellfish' } },
    { label: '轻松小酌', prefs: { color: '', body: 'light', tannin: 'low', acidity: '', food: '' } },
    { label: '宴客红葡萄酒', prefs: { color: 'red', body: '', tannin: '', acidity: '', food: 'red_meat' } },
  ];

  const applyPreset = (preset: Prefs) => {
    setPrefs(preset);
    setSubmitted(true);
  };

  return (
    <div className="rounded-lg border border-sun/70 bg-white/70 p-5">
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
          <select value={prefs.color} onChange={set('color')}
            className="rounded border border-sun/70 bg-white px-3 py-2 text-ink">
            <option value="">不限</option>
            <option value="red">红葡萄酒</option>
            <option value="white">白葡萄酒</option>
          </select>
        </label>
        <label className="flex flex-col gap-1 text-sm">
          <span className="font-semibold text-ink">酒体</span>
          <select value={prefs.body} onChange={set('body')}
            className="rounded border border-sun/70 bg-white px-3 py-2 text-ink">
            <option value="">不限</option>
            <option value="light">轻盈</option>
            <option value="medium">中等</option>
          <option value="full">饱满</option>
          </select>
        </label>
        <label className="flex flex-col gap-1 text-sm">
          <span className="font-semibold text-ink">单宁</span>
          <select value={prefs.tannin} onChange={set('tannin')}
            className="rounded border border-sun/70 bg-white px-3 py-2 text-ink">
            <option value="">不限</option>
            <option value="low">柔和</option>
            <option value="medium">适中</option>
            <option value="high">充沛</option>
          </select>
        </label>
        <label className="flex flex-col gap-1 text-sm">
          <span className="font-semibold text-ink">酸度</span>
          <select value={prefs.acidity} onChange={set('acidity')}
            className="rounded border border-sun/70 bg-white px-3 py-2 text-ink">
            <option value="">不限</option>
            <option value="low">圆润</option>
            <option value="medium">适中</option>
            <option value="high">清爽</option>
          </select>
        </label>
        <label className="flex flex-col gap-1 text-sm">
          <span className="font-semibold text-ink">食物搭配</span>
          <select value={prefs.food} onChange={set('food')}
            className="rounded border border-sun/70 bg-white px-3 py-2 text-ink">
            {FOOD_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>{o.label}</option>
            ))}
          </select>
        </label>
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        <button
          type="button"
          onClick={() => setSubmitted(true)}
          className="rounded bg-vine-dark px-5 py-2 font-semibold text-white transition hover:opacity-90"
        >
          获取推荐
        </button>
        {submitted && (
          <button
            type="button"
            onClick={() => {
              setPrefs({ color: '', body: '', tannin: '', acidity: '', food: '' });
              setSubmitted(false);
            }}
            className="rounded border border-vine-dark/40 bg-white px-5 py-2 font-semibold text-vine-dark transition hover:bg-vine-dark hover:text-white"
          >
            重置
          </button>
        )}
      </div>

      {submitted && (
        <div className="mt-6">
          {recommendations.length === 0 ? (
            <p className="text-ink/78">没有匹配的候选，请放宽条件（例如取消颜色或酒体限制）。</p>
          ) : (
            <ul className="grid gap-3">
              {recommendations.map((rec, i) => {
                const w = rec.wine;
                return (
                  <li key={w.id} className="rounded border-l-4 border-vine-dark bg-white/80 p-4">
                    <div className="flex items-baseline justify-between gap-2">
                      <h3 className="font-display text-lg font-bold text-vine-dark">
                        {i + 1}. {w.name_zh || w.name_en || w.id}
                        <span className="ml-2 text-xs font-sans font-normal text-ink/78">
                          {w.type === 'grape' ? '葡萄品种' : '产区'}
                        </span>
                      </h3>
                      <span className="shrink-0 rounded bg-sun/40 px-2 py-0.5 text-xs font-semibold text-ink">
                        匹配度 {Math.round(rec.score * 100)}%
                      </span>
                    </div>
                    <div className="mt-2 flex flex-wrap gap-2 text-xs text-ink/78">
                      {w.color && <span className="rounded bg-white px-2 py-0.5">{w.color === 'red' ? '红' : '白'}</span>}
                      {w.body && <span className="rounded bg-white px-2 py-0.5">酒体·{w.body === 'light' ? '轻盈' : w.body === 'full' ? '饱满' : '中等'}</span>}
                      {w.tannin && <span className="rounded bg-white px-2 py-0.5">单宁·{w.tannin === 'low' ? '柔和' : w.tannin === 'high' ? '充沛' : '适中'}</span>}
                      {w.acidity && <span className="rounded bg-white px-2 py-0.5">酸度·{w.acidity === 'low' ? '圆润' : w.acidity === 'high' ? '清爽' : '适中'}</span>}
                    </div>
                    {w.aroma.length > 0 && (
                      <p className="mt-2 text-sm text-ink/80">香气：{w.aroma.join('、')}</p>
                    )}
                    <ul className="mt-2 list-disc pl-5 text-sm text-ink/80">
                      {reasons(w, prefs).map((r, ri) => <li key={ri}>{r}</li>)}
                    </ul>
                    <details className="mt-2 text-sm">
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
                  </li>
                );
              })}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}