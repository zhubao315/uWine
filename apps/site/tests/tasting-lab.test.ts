import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import {
  AROMA_FAMILIES,
  FINISH_LENGTH,
  PALATE_ACIDITY,
  PALATE_BODY,
  PALATE_SWEETNESS,
  PALATE_TANNIN,
  PREFERENCE_PROFILE_MIN_RECORDS,
  PREFERENCE_PROFILE_DISCLOSURE,
  REPORT_DISCLOSURE,
  SECTION_LABELS,
  TASTING_SCHEMA_VERSION,
  TASTING_STORAGE_KEY,
  VISUAL_COLOR,
  buildExportEnvelope,
  buildPreferenceProfile,
  emptyStructuredTasting,
  generateTastingReport,
  hasStructuredContent,
  parseImportText,
  parseStoredRecords,
  sanitizeStructuredTasting,
  serializeRecords,
  structuredSummary,
  validateTastingImport,
  type StructuredTasting,
  type TastingRecord,
} from '../src/lib/tasting-lab.ts';

const VALID_IDS = new Set(['scene', 'temperature', 'tannin']);
const VARIABLES = [
  { id: 'scene', zh: '场景坐标', chapter: 1 },
  { id: 'temperature', zh: '侍酒温度', chapter: 6 },
  { id: 'tannin', zh: '单宁', chapter: 9, chapter_name: '感知分辨率' },
];

function record(overrides: Partial<TastingRecord> = {}): TastingRecord {
  return {
    id: 'rec-1',
    createdAt: '2026-12-01',
    variableId: 'temperature',
    scenario: '朋友聚餐',
    wineIdentity: '',
    conditions: '三温度对照',
    observations: '低温更突出酸度',
    conclusion: '',
    experimentKind: '已做(个人记录)',
    ...overrides,
  };
}

function structured(overrides: Partial<StructuredTasting> = {}): StructuredTasting {
  const base = emptyStructuredTasting();
  return {
    ...base,
    visual: { ...base.visual, ...overrides.visual },
    palate: { ...base.palate, acidity: 'high', body: 'medium', ...overrides.palate },
    aroma: { ...base.aroma, families: ['fruit', 'floral'], ...overrides.aroma },
    finish: { ...base.finish, length: 'long', ...overrides.finish },
  };
}

describe('tasting storage compatibility', () => {
  it('keeps the legacy storage key so existing local records still load', () => {
    assert.equal(TASTING_STORAGE_KEY, 'uwine-tasting-records-v1');
    assert.equal(TASTING_SCHEMA_VERSION, 3);
  });

  it('reads a legacy v1 bare array', () => {
    const raw = JSON.stringify([record()]);
    const out = parseStoredRecords(raw, VALID_IDS);
    assert.equal(out.length, 1);
    assert.equal(out[0].variableId, 'temperature');
    assert.equal(out[0].experimentKind, '已做(个人记录)');
  });

  it('reads a v2 envelope with records only', () => {
    const raw = JSON.stringify({ schemaVersion: 2, records: [record({ id: 'rec-2' })] });
    const out = parseStoredRecords(raw, VALID_IDS);
    assert.equal(out.length, 1);
    assert.equal(out[0].id, 'rec-2');
  });

  it('reads a v3 envelope and drops unknown variable ids', () => {
    const raw = serializeRecords([record(), record({ id: 'rec-x', variableId: 'unknown' })]);
    const out = parseStoredRecords(raw, VALID_IDS);
    assert.equal(out.length, 1);
    assert.equal(out[0].id, 'rec-1');
  });

  it('returns [] for malformed JSON instead of throwing', () => {
    assert.deepEqual(parseStoredRecords('{not json', VALID_IDS), []);
    assert.deepEqual(parseStoredRecords(null, VALID_IDS), []);
  });

  it('sanitizes structured tasting on load (unknown enum values dropped)', () => {
    const raw = JSON.stringify([
      record({ structured: { ...structured(), palate: { sweetness: 'dry', acidity: 'nuclear', tannin: '', body: '', notes: '  单宁细腻  ' } } }),
    ]);
    const [loaded] = parseStoredRecords(raw, VALID_IDS);
    assert.equal(loaded.structured?.palate.acidity, '');
    assert.equal(loaded.structured?.palate.sweetness, 'dry');
    assert.equal(loaded.structured?.palate.notes, '单宁细腻');
  });
});

describe('tasting import validation', () => {
  it('accepts a valid v3 export envelope', () => {
    const parsed = JSON.parse(serializeRecords([record()]));
    const result = validateTastingImport(parsed, VALID_IDS, new Set());
    assert.equal(result.error, undefined);
    assert.equal(result.accepted.length, 1);
    assert.equal(result.skipped, 0);
  });

  it('accepts legacy v1 arrays during import', () => {
    const result = validateTastingImport([record()], VALID_IDS, new Set());
    assert.equal(result.accepted.length, 1);
  });

  it('skips duplicate ids, invalid variables, bad dates and empty entries', () => {
    const existing = new Set(['rec-1']);
    const items = [
      record(), // duplicate
      record({ id: 'rec-2', variableId: 'nope' }),
      record({ id: 'rec-3', createdAt: 'not-a-date' }),
      record({ id: 'rec-4', scenario: '', observations: '' }),
      record({ id: 'rec-5' }),
    ];
    const result = validateTastingImport({ schemaVersion: 3, records: items }, VALID_IDS, existing);
    assert.equal(result.accepted.length, 1);
    assert.equal(result.accepted[0].id, 'rec-5');
    assert.equal(result.skipped, 4);
  });

  it('accepts an entry with only structured tasting content', () => {
    const items = [record({ id: 'rec-s', scenario: '', observations: '', structured: structured() })];
    const result = validateTastingImport(items, VALID_IDS, new Set());
    assert.equal(result.accepted.length, 1);
    assert.equal(result.accepted[0].structured?.finish.length, 'long');
  });

  it('rejects non-envelope payloads with a clear error', () => {
    const result = validateTastingImport({ hello: 1 }, VALID_IDS, new Set());
    assert.equal(result.accepted.length, 0);
    assert.match(result.error ?? '', /records/);
  });

  it('reports malformed JSON text', () => {
    const result = parseImportText('{oops', VALID_IDS, new Set());
    assert.equal(result.accepted.length, 0);
    assert.match(result.error ?? '', /JSON/);
  });

  it('is idempotent: importing an already-imported file adds nothing', () => {
    const first = validateTastingImport(JSON.parse(serializeRecords([record()])), VALID_IDS, new Set());
    const second = validateTastingImport(
      JSON.parse(serializeRecords([record()])),
      VALID_IDS,
      new Set(first.accepted.map((r) => r.id)),
    );
    assert.equal(second.accepted.length, 0);
    assert.equal(second.skipped, 1);
  });
});

describe('structured tasting helpers', () => {
  it('empty structured tasting has no content', () => {
    assert.equal(hasStructuredContent(emptyStructuredTasting()), false);
    assert.equal(sanitizeStructuredTasting(emptyStructuredTasting()), undefined);
    assert.equal(sanitizeStructuredTasting(null), undefined);
  });

  it('keeps only known aroma families in canonical order', () => {
    const clean = sanitizeStructuredTasting({
      aroma: { intensity: 'high', families: ['spice', 'unknown-family', 'fruit', 'fruit'], notes: '' },
    });
    assert.deepEqual(clean?.aroma.families, ['fruit', 'spice']);
  });

  it('summarizes every section, marking unfilled ones as 未填', () => {
    const summary = structuredSummary(structured());
    assert.equal(summary.length, 4);
    const byKey = Object.fromEntries(summary.map((s) => [s.key, s]));
    assert.equal(byKey.visual.filled, false);
    assert.equal(byKey.visual.text, '未填');
    assert.equal(byKey.palate.filled, true);
    assert.match(byKey.palate.text, /酸度：高/);
    assert.match(byKey.aroma.text, /香气家族：果香、花香/);
    assert.equal(byKey.finish.filled, true);
  });

  it('summarizes missing structured data as four 未填 sections', () => {
    const summary = structuredSummary(undefined);
    assert.deepEqual(summary.map((s) => s.text), ['未填', '未填', '未填', '未填']);
    assert.deepEqual(summary.map((s) => s.label), Object.values(SECTION_LABELS));
  });
});

describe('tasting report', () => {
  it('renders an empty report with an explicit 暂无记录 marker', () => {
    const report = generateTastingReport([], VARIABLES, new Date('2026-12-21T00:00:00Z'));
    assert.equal(report.totalRecords, 0);
    assert.match(report.markdown, /暂无记录/);
    assert.match(report.markdown, /生成时间：2026-12-21/);
  });

  it('aggregates counts and section coverage from real records only', () => {
    const records = [
      record({ id: 'a', structured: structured({ visual: { clarity: 'clear', intensity: '', color: '', notes: '' } }) }),
      record({ id: 'b', experimentKind: '设计中', structured: undefined }),
      record({ id: 'c', variableId: 'tannin', structured: structured({ finish: { length: '', notes: '' } }) }),
    ];
    const report = generateTastingReport(records, VARIABLES, new Date('2026-12-21T00:00:00Z'));
    assert.equal(report.totalRecords, 3);
    assert.equal(report.doneRecords, 2);
    assert.equal(report.designingRecords, 1);
    assert.equal(report.structuredComplete, 1);
    assert.equal(report.sectionCoverage.palate, 2);
    assert.equal(report.sectionCoverage.finish, 1);
    assert.equal(report.sectionCoverage.visual, 1);
    const tannin = report.byVariable.find((v) => v.variableId === 'tannin');
    assert.equal(tannin?.count, 1);
    assert.match(tannin?.label ?? '', /第 09 章/);
  });

  it('includes the honesty disclosure and per-record sections in markdown', () => {
    const report = generateTastingReport([record({ structured: structured() })], VARIABLES);
    assert.match(report.markdown, /个人品鉴报告/);
    assert.ok(report.markdown.includes(REPORT_DISCLOSURE));
    assert.match(report.markdown, /口感：.*酸度：高/);
    assert.match(report.markdown, /文字观察：低温更突出酸度/);
    assert.match(report.markdown, /场景：朋友聚餐/);
    assert.equal(report.disclosure, REPORT_DISCLOSURE);
  });
});

describe('preference profile small-sample guard', () => {
  it('refuses to build a profile below the minimum sample', () => {
    const records = [record({ id: 'a', structured: structured() })];
    const profile = buildPreferenceProfile(records);
    assert.equal(profile.sufficient, false);
    assert.equal(profile.status, 'insufficient-sample');
    assert.match(profile.notice, new RegExp(`样本不足（1 / ${PREFERENCE_PROFILE_MIN_RECORDS}`));
    assert.deepEqual(profile.dimensions, []);
  });

  it('refuses when sample is large enough but has no structured fields', () => {
    const records = Array.from({ length: PREFERENCE_PROFILE_MIN_RECORDS }, (_, i) =>
      record({ id: `rec-${i}`, structured: undefined }),
    );
    const profile = buildPreferenceProfile(records);
    assert.equal(profile.sufficient, false);
    assert.equal(profile.status, 'no-structured-data');
    assert.match(profile.notice, /尚无结构化品鉴字段/);
    assert.deepEqual(profile.dimensions, []);
  });

  it('builds counted dimensions once the threshold is met', () => {
    const records = Array.from({ length: PREFERENCE_PROFILE_MIN_RECORDS }, (_, i) =>
      record({ id: `rec-${i}`, structured: structured({ palate: { sweetness: i < 3 ? 'dry' : 'off_dry' } as StructuredTasting['palate'] }) }),
    );
    const profile = buildPreferenceProfile(records);
    assert.equal(profile.sufficient, true);
    assert.equal(profile.status, 'ready');
    const sweetness = profile.dimensions.find((d) => d.key === 'sweetness');
    assert.equal(sweetness?.filled, PREFERENCE_PROFILE_MIN_RECORDS);
    assert.equal(sweetness?.counts[0].value, 'dry');
    assert.equal(sweetness?.counts[0].count, 3);
    assert.equal(profile.disclosure, PREFERENCE_PROFILE_DISCLOSURE);
  });

  it('never counts values that the user did not fill', () => {
    const onlyAroma: StructuredTasting = {
      ...emptyStructuredTasting(),
      aroma: { intensity: '', families: ['fruit'], notes: '' },
    };
    const records = Array.from({ length: PREFERENCE_PROFILE_MIN_RECORDS }, (_, i) =>
      record({ id: `rec-${i}`, structured: onlyAroma }),
    );
    const profile = buildPreferenceProfile(records);
    const sweetness = profile.dimensions.find((d) => d.key === 'sweetness');
    assert.equal(sweetness?.filled, 0);
    assert.deepEqual(sweetness?.counts, []);
  });
});

describe('export envelope', () => {
  it('writes schemaVersion/exportedAt/records', () => {
    const env = buildExportEnvelope([record()], new Date('2026-12-21T10:00:00Z'));
    assert.equal(env.schemaVersion, TASTING_SCHEMA_VERSION);
    assert.equal(env.exportedAt, '2026-12-21T10:00:00.000Z');
    assert.equal(env.records.length, 1);
  });

  it('round-trips through serialize + parseStoredRecords', () => {
    const records = [record({ structured: structured() })];
    const out = parseStoredRecords(serializeRecords(records), VALID_IDS);
    assert.equal(out.length, 1);
    assert.deepEqual(out[0].structured, sanitizeStructuredTasting(records[0].structured));
  });
});

describe('option vocabularies', () => {
  it('every option list has unique, non-empty values', () => {
    for (const list of [VISUAL_COLOR, AROMA_FAMILIES, PALATE_SWEETNESS, PALATE_ACIDITY, PALATE_TANNIN, PALATE_BODY, FINISH_LENGTH]) {
      const values = list.map((o) => o.value);
      assert.equal(new Set(values).size, values.length);
      assert.ok(values.every((v) => v.length > 0));
    }
  });
});
