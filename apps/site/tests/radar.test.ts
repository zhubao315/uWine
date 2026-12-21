import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import {
  entityOptions,
  filterRadarItems,
  groupRadarItems,
  isFocusItem,
  itemDay,
  radarStats,
  dailyCounts,
  radarDigest,
  sourceTypeStyle,
  sourceOptions,
  type RadarItemLite,
} from '../src/lib/radar.ts';

function item(overrides: Partial<RadarItemLite> = {}): RadarItemLite {
  return {
    item_id: 'intel-1',
    title: 'Original title',
    title_zh: '中文标题',
    publisher: 'Decanter',
    published_at: '2026-12-20T08:00:00Z',
    source_id: 'src-decanter',
    tier: 'S1',
    status: 'pending',
    summary: '中文简述',
    entities: [{ id: 'region-bordeaux', name_zh: '波尔多', name_en: 'Bordeaux' }],
    ...overrides,
  };
}

const ITEMS: RadarItemLite[] = [
  item(),
  item({ item_id: 'intel-2', title_zh: '雷司令新动态', publisher: 'Jancis Robinson', source_id: 'src-jancis-robinson', published_at: '2026-12-19T08:00:00Z', summary: '', entities: [{ id: 'grape-riesling', name_zh: '雷司令' }] }),
  item({ item_id: 'intel-3', title_zh: '宁夏产区消息', published_at: null, captured_at: '2026-12-18T10:00:00Z', entities: [{ id: 'region-ningxia-helan', name_zh: '宁夏贺兰山' }, { id: 'region-bordeaux', name_zh: '波尔多' }] }),
  item({ item_id: 'intel-4', title_zh: '无实体无摘要', summary: '', entities: [] }),
];

describe('radar statistics', () => {
  it('counts stored fields only', () => {
    assert.deepEqual(radarStats(ITEMS), { total: 4, withEntities: 3, withSummary: 2, focus: 2 });
  });

  it('focus requires both an entity and a summary', () => {
    assert.equal(isFocusItem(ITEMS[0]), true);
    assert.equal(isFocusItem(ITEMS[1]), false);
    assert.equal(isFocusItem(ITEMS[2]), true);
    assert.equal(isFocusItem(ITEMS[3]), false);
  });

  it('falls back to capture date when publication date is missing', () => {
    assert.equal(itemDay(ITEMS[2]), '2026-12-18');
    assert.equal(itemDay(item({ published_at: null, captured_at: undefined })), '日期未提供');
  });
});

describe('radar filtering', () => {
  it('ANDs query tokens across title, summary, publisher and entities', () => {
    assert.deepEqual(filterRadarItems(ITEMS, { query: '波尔多 中文' }).map((i) => i.item_id), ['intel-1', 'intel-3']);
    assert.deepEqual(filterRadarItems(ITEMS, { query: 'jancis' }).map((i) => i.item_id), ['intel-2']);
  });

  it('filters by entity and source', () => {
    assert.deepEqual(filterRadarItems(ITEMS, { entityId: 'region-bordeaux' }).map((i) => i.item_id), ['intel-1', 'intel-3']);
    assert.deepEqual(filterRadarItems(ITEMS, { sourceId: 'src-jancis-robinson' }).map((i) => i.item_id), ['intel-2']);
  });

  it('filters to focus items only', () => {
    assert.deepEqual(filterRadarItems(ITEMS, { onlyFocus: true }).map((i) => i.item_id), ['intel-1', 'intel-3']);
  });

  it('returns everything for empty filters and never mutates input', () => {
    const before = ITEMS.map((i) => i.item_id);
    assert.equal(filterRadarItems(ITEMS, {}).length, ITEMS.length);
    assert.deepEqual(ITEMS.map((i) => i.item_id), before);
  });
});

describe('radar grouping', () => {
  it('groups by day descending', () => {
    const groups = groupRadarItems(ITEMS, 'timeline');
    assert.equal(groups[0].label, '2026-12-20');
    assert.equal(groups[0].items[0].item_id, 'intel-1');
    assert.deepEqual(groups.map((g) => g.items.length).reduce((a, b) => a + b, 0), ITEMS.length);
  });

  it('groups by entity, letting one item appear under several entities', () => {
    const groups = groupRadarItems(ITEMS, 'entity');
    const bordeaux = groups.find((g) => g.key === 'region-bordeaux');
    assert.equal(bordeaux?.items.length, 2);
    assert.match(bordeaux?.detail ?? '', /同一条目可出现在多个实体下/);
    assert.equal(groups[0].key, 'region-bordeaux');
  });

  it('groups by source with publisher labels', () => {
    const groups = groupRadarItems(ITEMS, 'source');
    const decanter = groups.find((g) => g.key === 'src-decanter');
    assert.equal(decanter?.label, 'Decanter');
    assert.equal(decanter?.items.length, 3);
  });

  it('omits empty groups', () => {
    const groups = groupRadarItems([item({ entities: [] })], 'entity');
    assert.deepEqual(groups, []);
  });
});

describe('radar options', () => {
  it('counts and sorts entities/sources', () => {
    assert.deepEqual(entityOptions(ITEMS)[0], { id: 'region-bordeaux', label: '波尔多', count: 2 });
    assert.equal(sourceOptions(ITEMS)[0].label, 'Decanter');
    assert.equal(sourceOptions(ITEMS)[0].count, 3);
  });
});

describe('radar digest', () => {
  it('counts items per real day, chronological, skipping undated entries', () => {
    assert.deepEqual(dailyCounts([...ITEMS, item({ item_id: 'undated', published_at: null, captured_at: undefined })]), [
      { day: '2026-12-18', count: 1 },
      { day: '2026-12-19', count: 1 },
      { day: '2026-12-20', count: 2 },
    ]);
  });

  it('summarizes only measured facts (no trend or score field)', () => {
    const digest = radarDigest(ITEMS);
    assert.deepEqual(Object.keys(digest).sort(), ['days', 'entities', 'sourceTypes', 'span', 'total']);
    assert.equal(digest.total, 4);
    assert.equal(digest.span, '2026-12-18 – 2026-12-20');
    assert.equal(digest.entities, 3);
  });

  it('groups source types by registry label', () => {
    const digest = radarDigest([
      item({ item_id: 'a', source_type_label: '专业媒体' }),
      item({ item_id: 'b', source_type_label: '专业媒体' }),
      item({ item_id: 'c', source_type_label: '官方机构' }),
    ]);
    assert.deepEqual(digest.sourceTypes, [
      { label: '专业媒体', count: 2 },
      { label: '官方机构', count: 1 },
    ]);
  });

  it('maps source types to shapes, with a neutral fallback', () => {
    assert.equal(sourceTypeStyle('官方机构').shape, '●');
    assert.equal(sourceTypeStyle('专业媒体').shape, '■');
    assert.equal(sourceTypeStyle('发现源').shape, '▲');
    assert.equal(sourceTypeStyle('赛事机构').shape, '★');
    assert.equal(sourceTypeStyle('未知类型').shape, '·');
    assert.equal(sourceTypeStyle(undefined).shape, '·');
  });
});
