import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import {
  CELLAR_STATUSES,
  CELLAR_VISUAL_NOTE,
  cellarStats,
  monogram,
  statusStyle,
  vintageDecade,
  type CellarEntryLite,
} from '../src/lib/cellar-visual.ts';

function entry(overrides: Partial<CellarEntryLite> = {}): CellarEntryLite {
  return {
    id: 'c-1',
    name: '示例酒款',
    vintage: '2021',
    detail: '勃艮第 · 黑皮诺',
    status: '收藏',
    note: '',
    addedAt: '2026-12-01',
    ...overrides,
  };
}

describe('vintage parsing', () => {
  it('accepts only explicit four-digit years', () => {
    assert.equal(vintageDecade('2021'), '2020s');
    assert.equal(vintageDecade('1998'), '1990s');
    assert.equal(vintageDecade('1899'), '1890s');
    assert.equal(vintageDecade('2100'), '2100s');
  });

  it('never coerces NV, empty or free text', () => {
    for (const value of ['NV', '', '  ', '2021年份', '约 2020', '1799', 'abcd']) {
      assert.equal(vintageDecade(value), null, value);
    }
  });
});

describe('cellar statistics', () => {
  const entries = [
    entry({ id: 'a', status: '收藏', vintage: '2021', detail: '波尔多' }),
    entry({ id: 'b', status: '收藏', vintage: 'NV', detail: '' }),
    entry({ id: 'c', status: '已喝', vintage: '2019', detail: '勃艮第' }),
    entry({ id: 'd', status: '待开', vintage: '', detail: '莱茵高' }),
    entry({ id: 'e', status: '已送礼', vintage: '2021', detail: '' }),
  ];
  const stats = cellarStats(entries);

  it('counts totals and statuses', () => {
    assert.equal(stats.total, 5);
    assert.deepEqual(stats.byStatus, { 收藏: 2, 已喝: 1, 待开: 1, 已送礼: 1 });
  });

  it('counts only filled fields', () => {
    assert.equal(stats.withVintage, 3);
    assert.equal(stats.withDetail, 3);
  });

  it('groups decades in order', () => {
    assert.deepEqual(stats.decades, [
      { decade: '2010s', count: 1 },
      { decade: '2020s', count: 2 },
    ]);
  });

  it('is deterministic and does not mutate input', () => {
    const ids = entries.map((e) => e.id);
    assert.deepEqual(cellarStats(entries), stats);
    assert.deepEqual(entries.map((e) => e.id), ids);
  });

  it('returns empty decades when no entry has a year', () => {
    assert.deepEqual(cellarStats([entry({ vintage: 'NV' })]).decades, []);
  });
});

describe('status styles and monogram', () => {
  it('covers the recorded statuses with distinct fills', () => {
    const fills = CELLAR_STATUSES.map((s) => statusStyle(s).fill);
    assert.equal(new Set(fills).size, CELLAR_STATUSES.length);
    for (const s of CELLAR_STATUSES) assert.equal(statusStyle(s).label, s);
  });

  it('falls back neutrally for unknown status', () => {
    const style = statusStyle('未知');
    assert.equal(style.label, '未知');
    assert.match(style.fill, /c-ink/);
  });

  it('takes the first visible character, never invents a name', () => {
    assert.equal(monogram(entry({ name: '拉菲' })), '拉');
    assert.equal(monogram(entry({ name: '  ' })), '?');
  });

  it('declares the bottle as schematic', () => {
    assert.match(CELLAR_VISUAL_NOTE, /不是真实酒标照片/);
    assert.match(CELLAR_VISUAL_NOTE, /不识别酒款真伪/);
  });
});
