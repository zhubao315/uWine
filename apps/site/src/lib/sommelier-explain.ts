/**
 * AI Sommelier recommendation explanation (R28).
 *
 * Mirrors `build_recommendation_explanation()` in
 * `pipelines/sommelier/recommendation.py`. Labels, weights, thresholds and
 * caveats are NOT duplicated here: the exported `recommendation_explanation`
 * block in `data/seed/sommelier-advice.json` is the single source of truth
 * and is passed in as `meta`. This module only implements the deterministic
 * trace/confidence arithmetic and formatting.
 *
 * Four explicit fields required by the product brief:
 * - dataSource: where the candidate fields came from + caveat
 * - rules: per-dimension rule trace (weight, preference, actual, score, text)
 * - confidence: basis-sufficiency label from a disclosed deterministic formula
 * - gaps: missing candidate data / unselected preference dimensions
 */

export interface ExplanationDimensionMeta {
  key: string;
  label: string;
  field: string;
  pref_key: string;
  weight: number;
}

export interface RecommendationExplanationMeta {
  dimensions: ExplanationDimensionMeta[];
  confidence: {
    formula: string;
    thresholds: { high: number; medium: number };
    labels: Record<string, string>;
    disclosure: string;
  };
  data_sources: Record<
    'grape' | 'appellation',
    { label: string; path: string; fields: string[] }
  >;
  status_labels: Record<string, string>;
  value_labels: Record<string, Record<string, string>>;
  food_labels: Record<string, string>;
  source_caveat: string;
  global_gaps: string[];
}

export interface RecommendationCandidateShape {
  id: string;
  type: 'grape' | 'appellation';
  body: string | null;
  tannin: string | null;
  acidity: string | null;
  sweetness: string;
  food_pairings: string[];
}

export interface RecommendationPrefs {
  body?: string | null;
  tannin?: string | null;
  acidity?: string | null;
  sweetness?: string | null;
  food_pairing?: string | null;
}

export interface ExplanationRule {
  dimension: string;
  label: string;
  weight: number;
  preferred: string | null;
  actual: string | string[] | null;
  score: number;
  status: string;
  text: string;
}

export interface RecommendationExplanation {
  data_source: {
    kind: 'grape' | 'appellation';
    label: string;
    path: string;
    fields: string[];
    caveat: string;
  };
  rules: ExplanationRule[];
  confidence: {
    level: string;
    label: string;
    score: number;
    known_dimensions: number;
    selected_dimensions: number;
    total_dimensions: number;
    basis: string;
    disclosure: string;
  };
  gaps: string[];
  global_gaps: string[];
}

const FIELD_ALIASES: Record<string, keyof RecommendationPrefs> = {
  body: 'body',
  tannin: 'tannin',
  acidity: 'acidity',
  sweetness: 'sweetness',
  food_pairings: 'food_pairing',
};

function round3(value: number): number {
  return Math.round(value * 1000) / 1000;
}

function dimensionValue(
  wine: RecommendationCandidateShape,
  field: string,
): string | string[] | null {
  if (field === 'food_pairings') return wine.food_pairings ?? [];
  if (field === 'body') return wine.body;
  if (field === 'tannin') return wine.tannin;
  if (field === 'acidity') return wine.acidity;
  if (field === 'sweetness') return wine.sweetness;
  return null;
}

function dimensionKnown(value: string | string[] | null): boolean {
  if (Array.isArray(value)) return value.length > 0;
  return value !== null && value !== undefined && value !== '';
}

function displayValue(
  field: string,
  value: string | string[] | null,
  meta: RecommendationExplanationMeta,
): string {
  if (
    value === null ||
    value === undefined ||
    value === '' ||
    (Array.isArray(value) && value.length === 0)
  ) {
    return '无数据';
  }
  if (field === 'food_pairings') {
    if (Array.isArray(value)) {
      return value.map((v) => meta.food_labels[String(v)] ?? String(v)).join('、');
    }
    return meta.food_labels[String(value)] ?? String(value);
  }
  return meta.value_labels[field]?.[String(value)] ?? String(value);
}

export function buildRecommendationExplanation(
  wine: RecommendationCandidateShape,
  prefs: RecommendationPrefs,
  meta: RecommendationExplanationMeta,
  weights?: Record<string, number>,
): RecommendationExplanation {
  const rules: ExplanationRule[] = [];
  const gaps: string[] = [];
  const total = meta.dimensions.length || 1;

  for (const dim of meta.dimensions) {
    const prefKey = FIELD_ALIASES[dim.field] ?? dim.pref_key;
    const rawPref = prefs[prefKey];
    const preferred = rawPref === null || rawPref === undefined || rawPref === '' ? null : String(rawPref);
    const actual = dimensionValue(wine, dim.field);
    const known = dimensionKnown(actual);
    const weight = weights?.[dim.key] ?? dim.weight;
    const pct = Math.round(weight * 100);
    let score = 0.5;
    // Recompute the dimension score locally so the explanation matches the
    // exported metadata weights even if a caller passes custom weights.
    if (preferred !== null && known) {
      if (dim.field === 'body') {
        const order: Record<string, number> = { light: 0, medium: 1, full: 2 };
        const diff = Math.abs((order[String(actual)] ?? 1) - (order[preferred] ?? 1));
        score = Math.max(0, 1 - diff * 0.5);
      } else if (dim.field === 'tannin' || dim.field === 'acidity') {
        const order: Record<string, number> = { low: 0, medium: 1, high: 2 };
        const diff = Math.abs((order[String(actual)] ?? 1) - (order[preferred] ?? 1));
        score = Math.max(0, 1 - diff * 0.5);
      } else if (dim.field === 'sweetness') {
        const actualSweet = String(actual);
        if (actualSweet === preferred) score = 1;
        else if (actualSweet === 'off-dry' || preferred === 'off-dry') score = 0.7;
        else score = 0.3;
      } else if (dim.field === 'food_pairings') {
        const list = Array.isArray(actual) ? actual.map(String) : [];
        if (list.includes(preferred)) score = 1;
        else {
          const related: Record<string, string[]> = {
            red_meat: ['beef', 'lamb', 'venison', 'game'],
            white_fish: ['seafood', 'shellfish', 'salmon'],
            poultry: ['chicken', 'duck', 'turkey'],
            vegetarian: ['vegetables', 'mushroom', 'cheese'],
          };
          const preferredSet = related[preferred] ?? [];
          score = 0.3;
          for (const pairing of list) {
            if (preferredSet.includes(pairing) || preferredSet.some((c) => pairing.includes(c))) {
              score = 0.8;
              break;
            }
          }
        }
      }
    }
    score = round3(score);

    let status: string;
    let text: string;
    if (preferred === null) {
      status = 'neutral-unselected';
      text = `${dim.label}：未选择偏好，按中性 0.50 × 权重 ${pct}%（未参与区分）`;
      gaps.push(`${dim.label}：未选择偏好，该维度按中性 0.50 处理。`);
    } else if (!known) {
      status = 'neutral-missing';
      text = `${dim.label}：候选缺少该字段，按中性 0.50 × 权重 ${pct}%（数据缺口）`;
      gaps.push(`${dim.label}：候选缺少数据（缺口），该维度按中性 0.50 处理。`);
    } else {
      const actualZh = displayValue(dim.field, actual, meta);
      const prefZh = displayValue(dim.field, preferred, meta);
      if (score >= 0.99) {
        status = 'matched';
        text = `${dim.label}：${actualZh}，匹配偏好「${prefZh}」，得分 ${score.toFixed(2)} × 权重 ${pct}%`;
      } else if (score >= 0.5) {
        status = 'partial';
        text = `${dim.label}：${actualZh}，与偏好「${prefZh}」部分接近，得分 ${score.toFixed(2)} × 权重 ${pct}%`;
      } else {
        status = 'mismatch';
        text = `${dim.label}：${actualZh}，与偏好「${prefZh}」不一致，得分 ${score.toFixed(2)} × 权重 ${pct}%`;
      }
    }

    rules.push({
      dimension: dim.key,
      label: dim.label,
      weight,
      preferred,
      actual: known ? actual : null,
      score,
      status,
      text,
    });
  }

  const knownCount = meta.dimensions.filter((dim) =>
    dimensionKnown(dimensionValue(wine, dim.field)),
  ).length;
  const selectedCount = meta.dimensions.filter((dim) => {
    const prefKey = FIELD_ALIASES[dim.field] ?? dim.pref_key;
    const value = prefs[prefKey];
    return value !== null && value !== undefined && value !== '';
  }).length;
  const confidenceScore = round3(0.6 * (knownCount / total) + 0.4 * (selectedCount / total));
  const thresholds = meta.confidence.thresholds;
  const level =
    confidenceScore >= thresholds.high
      ? 'high'
      : confidenceScore >= thresholds.medium
        ? 'medium'
        : 'low';
  const kind: 'grape' | 'appellation' = wine.type === 'appellation' ? 'appellation' : 'grape';
  const source = meta.data_sources[kind];

  return {
    data_source: {
      kind,
      label: source.label,
      path: source.path,
      fields: [...source.fields],
      caveat: meta.source_caveat,
    },
    rules,
    confidence: {
      level,
      label: meta.confidence.labels[level] ?? level,
      score: confidenceScore,
      known_dimensions: knownCount,
      selected_dimensions: selectedCount,
      total_dimensions: total,
      basis: `数据完整度 ${knownCount}/${total} · 已选偏好 ${selectedCount}/${total} · 置信度 ${confidenceScore.toFixed(2)}`,
      disclosure: meta.confidence.disclosure,
    },
    gaps,
    global_gaps: [...meta.global_gaps],
  };
}
