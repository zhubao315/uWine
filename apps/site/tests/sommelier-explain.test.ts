import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  buildRecommendationExplanation,
  type RecommendationCandidateShape,
  type RecommendationExplanationMeta,
} from '../src/lib/sommelier-explain.ts';

const HERE = fileURLToPath(new URL('.', import.meta.url));
const SEED = resolve(HERE, '../../../data/seed');

interface AdvicePayload {
  recommendation_explanation: RecommendationExplanationMeta;
  capabilities: Array<{
    id: string;
    status: string;
    status_label: string;
    engine: string;
    modes: string[];
  }>;
}

interface CandidatesPayload {
  grapes: RecommendationCandidateShape[];
  appellations: RecommendationCandidateShape[];
}

const advice = JSON.parse(
  readFileSync(resolve(SEED, 'sommelier-advice.json'), 'utf8'),
) as AdvicePayload;
const candidates = JSON.parse(
  readFileSync(resolve(SEED, 'sommelier-candidates.json'), 'utf8'),
) as CandidatesPayload;
const meta = advice.recommendation_explanation;
const all = [...candidates.grapes, ...candidates.appellations];
const findWine = (id: string): RecommendationCandidateShape => {
  const wine = all.find((c) => c.id === id);
  assert.ok(wine, `missing candidate ${id}`);
  return wine;
};

function synthetic(
  overrides: Partial<RecommendationCandidateShape> = {},
): RecommendationCandidateShape {
  return {
    id: 'test-wine',
    type: 'grape',
    body: 'full',
    tannin: 'high',
    acidity: 'medium',
    sweetness: 'dry',
    food_pairings: ['red_meat'],
    ...overrides,
  };
}

describe('R28 recommendation explanation (TS mirror)', () => {
  it('exported metadata carries five weighted dimensions and confidence thresholds', () => {
    assert.equal(meta.dimensions.length, 5);
    assert.deepEqual(
      meta.dimensions.map((d) => d.key),
      ['body_match', 'tannin_match', 'acidity_match', 'sweetness_match', 'food_pairing'],
    );
    assert.deepEqual(
      meta.dimensions.map((d) => d.weight),
      [0.3, 0.2, 0.15, 0.1, 0.25],
    );
    assert.equal(meta.confidence.thresholds.high, 0.8);
    assert.equal(meta.confidence.thresholds.medium, 0.65);
    assert.match(meta.confidence.formula, /0\.6/);
    assert.match(meta.confidence.formula, /0\.4/);
    assert.match(meta.confidence.disclosure, /不是酒款品质评分/);
    assert.match(meta.confidence.disclosure, /不是统计概率/);
    assert.equal(meta.global_gaps.length, 3);
  });

  it('matches the Python fixture for cabernet-sauvignon', () => {
    const exp = buildRecommendationExplanation(
      findWine('cabernet-sauvignon'),
      { body: 'full', tannin: 'high', food_pairing: 'red_meat' },
      meta,
    );
    assert.deepEqual(Object.keys(exp).sort(), [
      'confidence',
      'data_source',
      'gaps',
      'global_gaps',
      'rules',
    ]);
    assert.equal(exp.data_source.kind, 'grape');
    assert.equal(exp.data_source.label, 'uWine 葡萄品种档案');
    assert.equal(exp.data_source.path, 'data/seed/grapes.json / grapes-*.json');
    assert.deepEqual(exp.data_source.fields, ['color', 'body', 'tannin', 'acidity', 'food_pairings']);
    assert.deepEqual(
      exp.rules.map((r) => r.status),
      ['matched', 'matched', 'neutral-unselected', 'neutral-unselected', 'matched'],
    );
    assert.equal(exp.rules[0].text, '酒体：饱满，匹配偏好「饱满」，得分 1.00 × 权重 30%');
    assert.equal(
      exp.rules[4].text,
      '食物搭配：陈年奶酪、野味、红肉，匹配偏好「红肉」，得分 1.00 × 权重 25%',
    );
    assert.equal(exp.rules[2].text, '酸度：未选择偏好，按中性 0.50 × 权重 15%（未参与区分）');
    assert.equal(exp.confidence.level, 'high');
    assert.equal(exp.confidence.label, '高');
    assert.equal(exp.confidence.score, 0.84);
    assert.equal(exp.confidence.known_dimensions, 5);
    assert.equal(exp.confidence.selected_dimensions, 3);
    assert.equal(exp.confidence.total_dimensions, 5);
    assert.equal(
      exp.confidence.basis,
      '数据完整度 5/5 · 已选偏好 3/5 · 置信度 0.84',
    );
    assert.deepEqual(exp.gaps, [
      '酸度：未选择偏好，该维度按中性 0.50 处理。',
      '甜度：未选择偏好，该维度按中性 0.50 处理。',
    ]);
    assert.equal(exp.global_gaps.length, 3);
  });

  it('uses the appellation source for appellation candidates', () => {
    const exp = buildRecommendationExplanation(
      findWine('appellation-pauillac'),
      { body: 'full', tannin: 'high', food_pairing: 'red_meat' },
      meta,
    );
    assert.equal(exp.data_source.kind, 'appellation');
    assert.match(exp.data_source.label, /产区/);
    assert.equal(exp.data_source.path, 'data/seed/appellations-*.json');
    assert.ok(exp.data_source.fields.includes('attributes.styles'));
    assert.equal(exp.confidence.score, 0.84);
  });

  it('treats sparse rutherglen data as neutral-missing gaps without inventing values', () => {
    const exp = buildRecommendationExplanation(
      findWine('appellation-rutherglen'),
      { body: 'full', tannin: 'high', acidity: 'high', food_pairing: 'red_meat' },
      meta,
    );
    const byDim = Object.fromEntries(exp.rules.map((r) => [r.dimension, r]));
    for (const dim of ['body_match', 'tannin_match', 'acidity_match', 'food_pairing']) {
      assert.equal(byDim[dim].status, 'neutral-missing', dim);
      assert.equal(byDim[dim].score, 0.5, dim);
      assert.equal(byDim[dim].actual, null, dim);
      assert.match(byDim[dim].text, /数据缺口/);
    }
    assert.equal(byDim.sweetness_match.status, 'neutral-unselected');
    assert.equal(exp.confidence.known_dimensions, 1);
    assert.equal(exp.confidence.selected_dimensions, 4);
    assert.equal(exp.confidence.score, 0.44);
    assert.equal(exp.confidence.label, '低');
    assert.ok(exp.gaps.some((g) => g.includes('候选缺少数据（缺口）')));
    assert.ok(exp.gaps.some((g) => g.includes('未选择偏好')));
    assert.match(exp.confidence.basis, /数据完整度 1\/5/);
  });

  it('with no preferences marks all five dimensions neutral-unselected and low confidence', () => {
    const exp = buildRecommendationExplanation(findWine('cabernet-sauvignon'), {}, meta);
    assert.equal(exp.rules.length, 5);
    for (const rule of exp.rules) {
      assert.equal(rule.status, 'neutral-unselected');
      assert.equal(rule.score, 0.5);
      assert.equal(rule.preferred, null);
      assert.match(rule.text, /按中性 0\.50/);
    }
    assert.equal(exp.gaps.length, 5);
    assert.equal(exp.confidence.score, 0.6);
    assert.equal(exp.confidence.level, 'low');
    assert.equal(exp.confidence.selected_dimensions, 0);
  });

  it('classifies matched, partial and mismatch rules with expected scores', () => {
    const partial = buildRecommendationExplanation(
      synthetic({ body: 'medium' }),
      { body: 'full' },
      meta,
    );
    assert.equal(partial.rules[0].status, 'partial');
    assert.equal(partial.rules[0].score, 0.5);
    assert.match(partial.rules[0].text, /部分接近/);
    assert.equal(partial.confidence.level, 'medium');
    assert.equal(partial.confidence.score, 0.68);

    const mismatch = buildRecommendationExplanation(
      synthetic({ body: 'light' }),
      { body: 'full' },
      meta,
    );
    assert.equal(mismatch.rules[0].status, 'mismatch');
    assert.equal(mismatch.rules[0].score, 0);
    assert.match(mismatch.rules[0].text, /不一致/);

    const exact = buildRecommendationExplanation(
      synthetic({ body: 'medium' }),
      { body: 'medium' },
      meta,
    );
    assert.equal(exact.rules[0].status, 'matched');
    assert.equal(exact.rules[0].score, 1);
    assert.equal(exact.rules[0].text, '酒体：中等，匹配偏好「中等」，得分 1.00 × 权重 30%');
  });

  it('scores sweetness and food pairing variants like the Python engine', () => {
    const mismatch = buildRecommendationExplanation(
      synthetic({ sweetness: 'dry' }),
      { sweetness: 'sweet' },
      meta,
    ).rules[3];
    assert.deepEqual([mismatch.status, mismatch.score], ['mismatch', 0.3]);
    assert.match(mismatch.text, /甜型/);

    const partialSweet = buildRecommendationExplanation(
      synthetic({ sweetness: 'off-dry' }),
      { sweetness: 'dry' },
      meta,
    ).rules[3];
    assert.deepEqual([partialSweet.status, partialSweet.score], ['partial', 0.7]);

    const exactSweet = buildRecommendationExplanation(
      synthetic({ sweetness: 'dry' }),
      { sweetness: 'dry' },
      meta,
    ).rules[3];
    assert.deepEqual([exactSweet.status, exactSweet.score], ['matched', 1]);

    const related = buildRecommendationExplanation(
      synthetic({ food_pairings: ['seafood'] }),
      { food_pairing: 'white_fish' },
      meta,
    ).rules[4];
    assert.deepEqual([related.status, related.score], ['partial', 0.8]);

    const badFood = buildRecommendationExplanation(
      synthetic({ food_pairings: ['dessert'] }),
      { food_pairing: 'red_meat' },
      meta,
    ).rules[4];
    assert.deepEqual([badFood.status, badFood.score], ['mismatch', 0.3]);

    const emptyFood = buildRecommendationExplanation(
      synthetic({ food_pairings: [] }),
      { food_pairing: 'red_meat' },
      meta,
    );
    assert.equal(emptyFood.rules[4].status, 'neutral-missing');
    assert.ok(emptyFood.gaps.some((g) => g.startsWith('食物搭配：')));
  });

  it('echoes custom weights in rule text and keeps confidence independent of weights', () => {
    const weights = {
      body_match: 0.5,
      tannin_match: 0.125,
      acidity_match: 0.125,
      sweetness_match: 0.125,
      food_pairing: 0.125,
    };
    const exp = buildRecommendationExplanation(synthetic(), { body: 'full' }, meta, weights);
    assert.equal(exp.rules[0].weight, 0.5);
    assert.match(exp.rules[0].text, /权重 50%/);
    assert.equal(exp.confidence.score, 0.68);
    // Default metadata remains untouched.
    assert.equal(meta.dimensions[0].weight, 0.3);
  });

  it('accounts for every neutral rule as an explicit gap across all 247 candidates', () => {
    const prefs = {
      body: 'full',
      tannin: 'high',
      acidity: 'medium',
      sweetness: 'dry',
      food_pairing: 'red_meat',
    };
    assert.equal(all.length, 247);
    for (const wine of all) {
      const exp = buildRecommendationExplanation(wine, prefs, meta);
      assert.equal(exp.rules.length, 5, wine.id);
      assert.equal(exp.global_gaps.length, 3, wine.id);
      const neutral = exp.rules.filter((r) =>
        ['neutral-unselected', 'neutral-missing'].includes(r.status),
      );
      assert.equal(exp.gaps.length, neutral.length, wine.id);
      for (const rule of exp.rules) {
        assert.ok(rule.status in meta.status_labels, `${wine.id}:${rule.status}`);
        assert.ok(rule.text.length > 0, wine.id);
        assert.ok(!rule.text.includes('None'), wine.id);
      }
    }
  });

  it('never fabricates bottle-level claims in explanation payloads', () => {
    for (const id of ['cabernet-sauvignon', 'appellation-pauillac', 'appellation-rutherglen']) {
      const exp = buildRecommendationExplanation(findWine(id), { body: 'full' }, meta);
      const blob = JSON.stringify(exp);
      for (const phrase of ['最佳适饮期', '帕克满分', '98 分', '¥', '元/瓶']) {
        assert.ok(!blob.includes(phrase), `${id} leaked ${phrase}`);
      }
      assert.ok(blob.includes('不是酒款品质评分'));
    }
  });

  it('exposes five delivered capabilities and one planned model-dialogue lane', () => {
    assert.equal(advice.capabilities.length, 6);
    const delivered = advice.capabilities.filter((c) => c.status === 'delivered');
    const planned = advice.capabilities.filter((c) => c.status === 'planned');
    assert.equal(delivered.length, 5);
    assert.equal(planned.length, 1);
    assert.equal(planned[0].id, 'model-dialogue');
    assert.match(planned[0].status_label, /规划中/);
    assert.deepEqual(planned[0].modes, []);
    const modes = delivered.flatMap((c) => c.modes);
    assert.deepEqual(
      [...modes].sort(),
      ['academy', 'cellar', 'label', 'pairing', 'poetry', 'recommend', 'service', 'tasting'],
    );
  });
});
