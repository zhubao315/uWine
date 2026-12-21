import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import {
  aromaWheelSectors,
  buildSensoryRadar,
  colorSwatches,
  structureScales,
  TASTING_FLOW,
} from '../src/lib/tasting-visuals.ts';
import { emptyStructuredTasting, type TastingRecord } from '../src/lib/tasting-lab.ts';

function record(structured: Partial<ReturnType<typeof emptyStructuredTasting>> | undefined): TastingRecord {
  return {
    id: 'rec-1',
    createdAt: '2026-12-01',
    variableId: 'v01-coordinate',
    scenario: '',
    wineIdentity: '',
    conditions: '',
    observations: '',
    conclusion: '',
    experimentKind: '已做(个人记录)',
    ...(structured ? { structured: { ...emptyStructuredTasting(), ...structured } } : {}),
  };
}

describe('sensory radar', () => {
  it('returns five empty axes for a missing record', () => {
    const radar = buildSensoryRadar(null);
    assert.equal(radar.axes.length, 5);
    assert.equal(radar.recorded, 0);
    assert.deepEqual(radar.runs, []);
    assert.ok(radar.axes.every((a) => a.value === null && a.display === '未填'));
  });

  it('never zero-fills a missing dimension', () => {
    const radar = buildSensoryRadar(record({ palate: { ...emptyStructuredTasting().palate, sweetness: 'dry' } }));
    const sweetness = radar.axes.find((a) => a.key === 'sweetness');
    const acidity = radar.axes.find((a) => a.key === 'acidity');
    assert.equal(sweetness?.value, 0); // a real recorded level
    assert.equal(sweetness?.display, '干型');
    assert.equal(acidity?.value, null); // missing stays null, not 0
    assert.equal(acidity?.display, '未填');
    assert.equal(radar.recorded, 1);
  });

  it('groups consecutive recorded axes into runs', () => {
    const radar = buildSensoryRadar(
      record({
        palate: { ...emptyStructuredTasting().palate, sweetness: 'off_dry', acidity: 'high', body: 'full' },
        finish: { length: '', notes: '' },
      }),
    );
    assert.deepEqual(radar.runs, [[0, 1], [3]]);
    assert.equal(radar.recorded, 3);
  });

  it('produces one closed run when all five are recorded', () => {
    const radar = buildSensoryRadar(
      record({
        palate: { sweetness: 'dry', acidity: 'medium', tannin: 'high', body: 'full', notes: '' },
        finish: { length: 'long', notes: '' },
      }),
    );
    assert.equal(radar.recorded, 5);
    assert.deepEqual(radar.runs, [[0, 1, 2, 3, 4]]);
    assert.ok(radar.axes.every((a) => a.value !== null && a.value <= a.max));
  });

  it('discloses that it is not a quality score', () => {
    assert.match(buildSensoryRadar(null).disclosure, /不补零/);
    assert.match(buildSensoryRadar(null).disclosure, /不是品质评分/);
  });
});

describe('tasting reference charts', () => {
  it('builds eight aroma sectors covering the circle', () => {
    const sectors = aromaWheelSectors();
    assert.equal(sectors.length, 8);
    assert.equal(sectors[0].startAngle, -90);
    assert.equal(sectors[sectors.length - 1].endAngle, 270);
    assert.equal(new Set(sectors.map((s) => s.midAngle)).size, 8);
  });

  it('maps every colour option to a labelled swatch', () => {
    const swatches = colorSwatches();
    assert.equal(swatches.length, 7);
    assert.ok(swatches.some((s) => s.label === '紫红' && s.group === '红'));
    assert.ok(swatches.some((s) => s.label === '稻草黄' && s.group === '白'));
    for (const s of swatches) assert.match(s.hex, /^#[0-9A-F]{6}$/i);
  });

  it('builds the five structure scales from the recorded vocabulary', () => {
    const scales = structureScales();
    assert.equal(scales.length, 5);
    const tannin = scales.find((s) => s.key === 'tannin');
    assert.deepEqual(tannin?.options, ['无/未感知', '低', '中', '高']);
  });

  it('documents the tasting flow in order', () => {
    assert.deepEqual(TASTING_FLOW.map((s) => s.zh), ['视觉', '香气', '口感', '余味', '结论']);
  });
});
