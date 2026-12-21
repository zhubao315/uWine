/**
 * 12 Variables visual encoding (R54).
 *
 * One fixed code per chapter, reused everywhere: chapter number `vNN`, a shape
 * (cycle of 4) and a fill pattern (cycle of 3). shape × pattern is unique for
 * all 12 chapters, so the encoding is verifiable rather than decorative.
 *
 * The framework records no causal weights between variables. This module
 * therefore only derives the book's reading-path grouping (4 parts) and the
 * recorded control layers; it never invents a relation graph.
 */

export interface VariableLike {
  id: string;
  chapter: number;
  zh: string;
  en: string;
  chapter_name?: string;
  path_part?: string;
  control?: string;
  concept?: string;
  experiment?: string;
  observation?: string;
  scene?: string;
}

export type GlyphShape = 'circle' | 'triangle' | 'square' | 'diamond';
export type GlyphPattern = 'solid' | 'ring' | 'dotted';

export const GLYPH_SHAPES: GlyphShape[] = ['circle', 'triangle', 'square', 'diamond'];
export const GLYPH_PATTERNS: GlyphPattern[] = ['solid', 'ring', 'dotted'];

export const PATH_EN: Record<string, string> = {
  建立坐标: 'Establish the Coordinates',
  理解来处: 'Understand the Origin',
  改变体验: 'Shape the Experience',
  带回生活: 'Bring Wine into Life',
};

export interface VariableCode {
  id: string;
  code: string;
  chapter: number;
  name: string;
  shape: GlyphShape;
  pattern: GlyphPattern;
  combo: string;
}

export function variableCode(v: VariableLike): VariableCode {
  const index = Math.max(0, v.chapter - 1);
  const shape = GLYPH_SHAPES[index % GLYPH_SHAPES.length];
  const pattern = GLYPH_PATTERNS[Math.floor(index / GLYPH_SHAPES.length) % GLYPH_PATTERNS.length];
  return {
    id: v.id,
    code: `v${String(v.chapter).padStart(2, '0')}`,
    chapter: v.chapter,
    name: v.chapter_name ?? v.zh,
    shape,
    pattern,
    combo: `${shape}-${pattern}`,
  };
}

export function variableEncoding(variables: VariableLike[]): VariableCode[] {
  return [...variables].sort((a, b) => a.chapter - b.chapter).map(variableCode);
}

export interface PathGroup {
  part: string;
  en: string;
  chapters: number[];
  rangeLabel: string;
  variables: VariableCode[];
}

/** The book's four reading-path groups, in recorded order. */
export function pathGroups(variables: VariableLike[]): PathGroup[] {
  const order: string[] = [];
  for (const v of variables) {
    if (v.path_part && !order.includes(v.path_part)) order.push(v.path_part);
  }
  return order.map((part) => {
    const members = variables.filter((v) => v.path_part === part).sort((a, b) => a.chapter - b.chapter);
    const chapters = members.map((v) => v.chapter);
    const min = Math.min(...chapters);
    const max = Math.max(...chapters);
    return {
      part,
      en: PATH_EN[part] ?? '',
      chapters,
      rangeLabel: min === max ? `第 ${min} 章` : `第 ${min}–${max} 章`,
      variables: members.map(variableCode),
    };
  });
}

export interface ControlBreakdown {
  layer: string;
  label: string;
  count: number;
}

export function controlBreakdown(
  variables: VariableLike[],
  labels: Record<string, string> = {},
): ControlBreakdown[] {
  const out: ControlBreakdown[] = ['A', 'B', 'C'].map((layer) => ({
    layer,
    label: labels[layer] ?? `${layer} 层`,
    count: variables.filter((v) => (v.control ?? '').trim().startsWith(layer)).length,
  }));
  // One chapter is recorded without a control layer ("—"); count it instead
  // of silently folding it into A/B/C.
  const unassigned = variables.filter((v) => !['A', 'B', 'C'].includes((v.control ?? '').trim().charAt(0))).length;
  if (unassigned > 0) out.push({ layer: '未分层', label: '未标注层级', count: unassigned });
  return out;
}

export interface ExperimentSteps {
  subject: string;
  hold: string[];
  change: string;
  observe: string;
  limit: string;
}

/** A controlled-experiment frame for one variable, using only recorded text. */
export function experimentSteps(v: VariableLike): ExperimentSteps {
  return {
    subject: '同一瓶酒 · 同一场景',
    hold: ['同一天', '同一杯型', '同一温度', '同一记录人'],
    change: `${variableCode(v).code} · ${v.chapter_name ?? v.zh}：${v.experiment ?? '该章对照实验'}`,
    observe: v.observation ?? '按该章观察字段记录',
    limit: '单次个人记录不是普遍科学结论；结论只对本次条件有效，未填字段保持「未填」。',
  };
}

export interface ComparisonRow {
  code: string;
  name: string;
  chapter: number;
}

/** Rows for the two-wine comparison template; cells stay blank until recorded. */
export function comparisonRows(variables: VariableLike[]): ComparisonRow[] {
  return variableEncoding(variables).map((c) => ({ code: c.code, name: c.name, chapter: c.chapter }));
}

export const RELATION_NOTE =
  '原书未给出变量之间的因果权重或相关系数；本组图只表达章节顺序、四段阅读路径与 A/B/C 可控层级，不画推断关系。';
