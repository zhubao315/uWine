/**
 * Tasting Lab sensory visuals (R52).
 *
 * Pure builders for the sensory radar and the static tasting reference
 * charts. The radar only plots dimensions the user actually filled: missing
 * dimensions are never treated as zero, and the connecting line is broken at
 * every gap. Vocabulary comes from tasting-lab.ts, so charts and form cannot
 * drift apart.
 */

import {
  AROMA_FAMILIES,
  FINISH_LENGTH,
  PALATE_ACIDITY,
  PALATE_BODY,
  PALATE_SWEETNESS,
  PALATE_TANNIN,
  VISUAL_COLOR,
  type TastingOption,
  type TastingRecord,
} from './tasting-lab.ts';

export const RADAR_DISCLOSURE =
  '雷达图只画你自己已填的维度：未填维度不补零，折线在缺口处断开，也不计入任何统计；这不是品质评分。';

export interface RadarAxis {
  key: string;
  label: string;
  value: number | null;
  max: number;
  display: string;
}

export interface SensoryRadar {
  axes: RadarAxis[];
  recorded: number;
  total: number;
  /** Consecutive runs of recorded axis indices; each run is one polyline. */
  runs: number[][];
  disclosure: string;
}

function axis(key: string, label: string, options: TastingOption[], value: string, maxOverride?: number): RadarAxis {
  const index = options.findIndex((o) => o.value === value);
  const found = value && index >= 0;
  return {
    key,
    label,
    value: found ? index : null,
    max: maxOverride ?? Math.max(1, options.length - 1),
    display: found ? options[index].label : '未填',
  };
}

export function buildSensoryRadar(record: TastingRecord | null): SensoryRadar {
  const s = record?.structured;
  const axes = [
    axis('sweetness', '甜度', PALATE_SWEETNESS, s?.palate.sweetness ?? ''),
    axis('acidity', '酸度', PALATE_ACIDITY, s?.palate.acidity ?? ''),
    axis('tannin', '单宁', PALATE_TANNIN, s?.palate.tannin ?? ''),
    axis('body', '酒体', PALATE_BODY, s?.palate.body ?? ''),
    axis('finish_length', '余味长度', FINISH_LENGTH, s?.finish.length ?? ''),
  ];
  const runs: number[][] = [];
  axes.forEach((a, i) => {
    if (a.value === null) return;
    const last = runs[runs.length - 1];
    if (last && last[last.length - 1] === i - 1) last.push(i);
    else runs.push([i]);
  });
  return {
    axes,
    recorded: axes.filter((a) => a.value !== null).length,
    total: axes.length,
    runs,
    disclosure: RADAR_DISCLOSURE,
  };
}

export interface AromaSector {
  value: string;
  label: string;
  startAngle: number;
  endAngle: number;
  midAngle: number;
}

/** Eight equal aroma-family sectors, starting at the top and going clockwise. */
export function aromaWheelSectors(families: TastingOption[] = AROMA_FAMILIES): AromaSector[] {
  const step = 360 / Math.max(1, families.length);
  return families.map((f, i) => ({
    value: f.value,
    label: f.label,
    startAngle: -90 + i * step,
    endAngle: -90 + (i + 1) * step,
    midAngle: -90 + i * step + step / 2,
  }));
}

export interface ColorSwatch {
  value: string;
  label: string;
  hex: string;
  group: '红' | '白';
}

/**
 * Screen swatches for the recorded colour vocabulary. They are illustrative:
 * real wine colour depends on light, glass and age (stated in the UI).
 */
export const COLOR_SWATCHES: ColorSwatch[] = [
  { value: 'purple', label: '紫红', hex: '#6B2140', group: '红' },
  { value: 'ruby', label: '宝石红', hex: '#8E1F35', group: '红' },
  { value: 'garnet', label: '石榴红', hex: '#8B3A3A', group: '红' },
  { value: 'rose', label: '粉红', hex: '#E8A0A8', group: '红' },
  { value: 'straw', label: '稻草黄', hex: '#E8D98A', group: '白' },
  { value: 'gold', label: '金黄', hex: '#D4AF37', group: '白' },
  { value: 'amber', label: '琥珀', hex: '#B5651D', group: '白' },
];

export function colorSwatches(options: TastingOption[] = VISUAL_COLOR): ColorSwatch[] {
  return options
    .map((o) => COLOR_SWATCHES.find((s) => s.value === o.value))
    .filter((s): s is ColorSwatch => Boolean(s));
}

export interface StructureScale {
  key: string;
  label: string;
  low: string;
  high: string;
  options: string[];
}

export function structureScales(): StructureScale[] {
  return [
    { key: 'sweetness', label: '甜度', low: '干型', high: '甜型', options: PALATE_SWEETNESS.map((o) => o.label) },
    { key: 'acidity', label: '酸度', low: '低', high: '高', options: PALATE_ACIDITY.map((o) => o.label) },
    { key: 'tannin', label: '单宁', low: '无/未感知', high: '高', options: PALATE_TANNIN.map((o) => o.label) },
    { key: 'body', label: '酒体', low: '轻盈', high: '饱满', options: PALATE_BODY.map((o) => o.label) },
    { key: 'finish_length', label: '余味长度', low: '短', high: '长', options: FINISH_LENGTH.map((o) => o.label) },
  ];
}

export const TASTING_FLOW = [
  { key: 'visual', zh: '视觉', en: 'Visual', fields: '澄清度 / 颜色浓度 / 色调 / 流动性' },
  { key: 'aroma', zh: '香气', en: 'Aroma', fields: '状态 / 强度 / 一类 / 二类 / 三类' },
  { key: 'palate', zh: '口感', en: 'Palate', fields: '甜度 / 酸度 / 单宁 / 酒精度 / 酒体 / 风味强度 / 余味' },
  { key: 'finish', zh: '余味', en: 'Finish', fields: '长度 / 备注' },
  { key: 'conclusion', zh: '结论', en: 'Conclusion', fields: '个人结论 / 下一次要改的变量' },
];
