import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  GLYPH_PATTERNS,
  GLYPH_SHAPES,
  PATH_EN,
  RELATION_NOTE,
  comparisonRows,
  controlBreakdown,
  experimentSteps,
  pathGroups,
  variableCode,
  variableEncoding,
  type VariableLike,
} from '../src/lib/variables-visual.ts';

const HERE = fileURLToPath(new URL('.', import.meta.url));
const data = JSON.parse(readFileSync(resolve(HERE, '../../../data/curated/variables.json'), 'utf8')) as {
  meta: { control_layers: Record<string, string> };
  variables: VariableLike[];
};
const VARIABLES = data.variables;

describe('visual encoding', () => {
  it('gives every chapter a unique shape × pattern combo', () => {
    const encoding = variableEncoding(VARIABLES);
    assert.equal(encoding.length, 12);
    assert.equal(new Set(encoding.map((e) => e.combo)).size, 12);
    assert.deepEqual(encoding.map((e) => e.code), Array.from({ length: 12 }, (_, i) => `v${String(i + 1).padStart(2, '0')}`));
  });

  it('cycles four shapes and three patterns', () => {
    const encoding = variableEncoding(VARIABLES);
    assert.deepEqual(encoding.slice(0, 4).map((e) => e.shape), GLYPH_SHAPES);
    assert.equal(encoding[4].shape, GLYPH_SHAPES[0]);
    assert.equal(encoding[0].pattern, GLYPH_PATTERNS[0]);
    assert.equal(encoding[4].pattern, GLYPH_PATTERNS[1]);
    assert.equal(encoding[8].pattern, GLYPH_PATTERNS[2]);
  });

  it('uses the chapter display name', () => {
    const first = variableCode(VARIABLES[0]);
    assert.equal(first.code, 'v01');
    assert.equal(first.name, '场景坐标');
  });
});

describe('reading-path groups', () => {
  const groups = pathGroups(VARIABLES);

  it('keeps the four recorded parts in order with 3/2/3/4 chapters', () => {
    assert.deepEqual(groups.map((g) => g.part), ['建立坐标', '理解来处', '改变体验', '带回生活']);
    assert.deepEqual(groups.map((g) => g.chapters.length), [3, 2, 3, 4]);
    assert.deepEqual(groups.map((g) => g.rangeLabel), ['第 1–3 章', '第 4–5 章', '第 6–8 章', '第 9–12 章']);
  });

  it('has an English label for every part', () => {
    for (const g of groups) assert.equal(g.en, PATH_EN[g.part]);
  });

  it('accounts for all 12 variables exactly once', () => {
    const ids = groups.flatMap((g) => g.variables.map((v) => v.id));
    assert.equal(ids.length, 12);
    assert.equal(new Set(ids).size, 12);
  });
});

describe('control layers and experiment frame', () => {
  it('counts A/B/C from the recorded control field', () => {
    const layers = controlBreakdown(VARIABLES, data.meta.control_layers);
    assert.equal(layers.reduce((n, l) => n + l.count, 0), 12);
    assert.deepEqual(layers.slice(0, 3).map((l) => l.layer), ['A', 'B', 'C']);
    assert.deepEqual(layers[3], { layer: '未分层', label: '未标注层级', count: 1 });
    for (const l of layers) assert.ok(l.label.length > 0);
  });

  it('uses recorded experiment/observation text and bounds the conclusion', () => {
    const steps = experimentSteps(VARIABLES[5]);
    assert.match(steps.change, /v06 ·/);
    assert.match(steps.change, /同一瓶酒，三个场景|./);
    assert.ok(steps.observe.length > 0);
    assert.match(steps.limit, /不是普遍科学结论/);
    assert.match(steps.limit, /未填字段保持「未填」/);
  });

  it('keeps the comparison sheet empty and complete', () => {
    const rows = comparisonRows(VARIABLES);
    assert.equal(rows.length, 12);
    assert.equal(rows[0].code, 'v01');
  });

  it('states that no relation weights are invented', () => {
    assert.match(RELATION_NOTE, /未给出变量之间的因果权重/);
    assert.match(RELATION_NOTE, /不画推断关系/);
  });
});
