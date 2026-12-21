import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  ATLAS_FIELD_ORDER,
  ATLAS_GAP_TEXT,
  ATLAS_STATUS_LABELS,
  atlasTerroirRows,
  buildAtlasCoverage,
  buildAtlasProfile,
  classifyAtlasText,
  type AtlasFieldStatus,
  type AtlasProfileField,
} from '../src/lib/atlas.ts';

const HERE = fileURLToPath(new URL('.', import.meta.url));
const SEED = resolve(HERE, '../../../data/seed');

interface RawEntity {
  id: string;
  entity_type: string;
  name: { zh: string; en?: string };
  parent_ids?: string[];
  attributes?: Record<string, unknown>;
  verification_status?: string;
  source_ids?: string[];
  updated_at?: string;
}

function loadSeed(): { regions: RawEntity[]; wineries: RawEntity[] } {
  const files = readdirSync(SEED).filter((f) => f.endsWith('.json')).sort();
  const regionFiles = files.filter(
    (f) => (f.startsWith('regions') || f.startsWith('appellations')) && f !== 'regions-terroir-ext.json',
  );
  const wineryFiles = files.filter((f) => f.startsWith('wineries'));
  const regions: RawEntity[] = [];
  for (const file of regionFiles) {
    const parsed = JSON.parse(readFileSync(resolve(SEED, file), 'utf8')) as { entities?: RawEntity[] };
    regions.push(...(parsed.entities ?? []));
  }
  const ext = JSON.parse(readFileSync(resolve(SEED, 'regions-terroir-ext.json'), 'utf8')) as Record<
    string,
    { terroir?: Record<string, string> }
  >;
  for (const entity of regions) {
    const extra = ext[entity.id];
    if (extra?.terroir) {
      const attrs = (entity.attributes ?? {}) as Record<string, unknown>;
      attrs.terroir = extra.terroir;
      entity.attributes = attrs;
    }
  }
  const wineries: RawEntity[] = [];
  for (const file of wineryFiles) {
    const parsed = JSON.parse(readFileSync(resolve(SEED, file), 'utf8')) as { entities?: RawEntity[] };
    wineries.push(...(parsed.entities ?? []));
  }
  return { regions, wineries };
}

const seed = loadSeed();
const { regions: REGIONS, wineries: WINERIES } = seed;
const BY_ID = new Map([...REGIONS, ...WINERIES].map((e) => [e.id, e]));
const SOURCE_NAMES = { 'src-wikidata': 'Wikidata (icon/place coordinates via Wikipedia API)' };

function asEntity(id: string) {
  const entity = BY_ID.get(id);
  assert.ok(entity, `fixture ${id} missing from seed`);
  return entity as never;
}

describe('Atlas profile template (R27)', () => {
  const statuses: AtlasFieldStatus[] = ['recorded', 'pending', 'gap'];

  it('exports the seven-field template in a fixed order with labels', () => {
    assert.deepEqual(ATLAS_FIELD_ORDER, [
      'geo',
      'climate',
      'soil',
      'grapes',
      'wineries',
      'sources',
      'precision',
    ]);
    assert.deepEqual(Object.keys(ATLAS_STATUS_LABELS), statuses);
    assert.equal(ATLAS_STATUS_LABELS.recorded, '已载');
    assert.equal(ATLAS_STATUS_LABELS.pending, '含待核');
    assert.equal(ATLAS_STATUS_LABELS.gap, '缺口');
    assert.equal(ATLAS_GAP_TEXT, '来源未载（缺口）');
  });

  it('classifies missing, caveated and clean free text honestly', () => {
    assert.equal(classifyAtlasText(undefined), 'gap');
    assert.equal(classifyAtlasText('   '), 'gap');
    assert.equal(classifyAtlasText('待核（Wikipedia 条目未列明土壤类型）'), 'pending');
    assert.equal(classifyAtlasText('地中海大陆性气候（待 DOP 官方资料复核）'), 'pending');
    assert.equal(classifyAtlasText('高海拔凉爽（海拔数字待核）'), 'pending');
    assert.equal(classifyAtlasText('地中海气候（待产区来源逐条复核）'), 'pending');
    assert.equal(classifyAtlasText('扇与山麓土（待逐区核）'), 'pending');
    assert.equal(classifyAtlasText('大陆性气候，霜冻风险显著'), 'recorded');
  });

  it('builds a complete profile for a verified region (Burgundy)', () => {
    const profile = buildAtlasProfile(asEntity('region-burgundy'), { sourceNames: SOURCE_NAMES });
    assert.equal(profile.typeLabel, '产区');
    assert.deepEqual(
      profile.fields.map((f) => f.key),
      ATLAS_FIELD_ORDER,
    );
    assert.equal(profile.fields.length, 7);
    for (const field of profile.fields) {
      assert.ok(field.text.trim().length > 0, `${field.key} has empty text`);
      assert.ok(!/undefined|NaN/.test(field.text), `${field.key} leaked undefined/NaN`);
      if (field.status === 'gap') assert.match(field.text, /缺口/);
    }
    const byKey = Object.fromEntries(profile.fields.map((f) => [f.key, f])) as Record<
      string,
      AtlasProfileField
    >;
    assert.equal(byKey.geo.status, 'recorded');
    assert.match(byKey.geo.text, /纬度 47\.0581° · 经度 4\.8644°/);
    assert.equal(byKey.climate.status, 'recorded');
    assert.equal(byKey.grapes.status, 'recorded');
    assert.match(byKey.grapes.text, /黑皮诺/);
    assert.equal(byKey.sources.status, 'recorded');
    assert.match(byKey.sources.text, /Wikidata/);
    assert.equal(byKey.precision.status, 'recorded');
    assert.match(byKey.precision.text, /示意轮廓/);
    assert.equal(
      profile.summary.recorded + profile.summary.pending + profile.summary.gap,
      7,
    );
  });

  it('keeps caveated terroir fields as 含待核 and missing dimensions as 缺口', () => {
    const barolo = atlasTerroirRows(asEntity('appellation-barolo'));
    assert.deepEqual(barolo.map((r) => r.key), ['climate', 'soil', 'terrain', 'human']);
    const soil = barolo.find((r) => r.key === 'soil')!;
    assert.equal(soil.status, 'pending');
    assert.match(soil.text, /待核/);

    const partial = buildAtlasProfile(asEntity('appellation-barolo'), { sourceNames: SOURCE_NAMES });
    assert.equal(partial.fields.find((f) => f.key === 'soil')!.status, 'pending');
  });

  it('marks absent winery grapes/climate as explicit gaps instead of inventing data', () => {
    const profile = buildAtlasProfile(asEntity('winery-delampa'), {
      sourceNames: SOURCE_NAMES,
      parentLabel: '某大区',
    });
    const byKey = Object.fromEntries(profile.fields.map((f) => [f.key, f])) as Record<
      string,
      AtlasProfileField
    >;
    assert.equal(byKey.grapes.status, 'gap');
    assert.equal(byKey.grapes.text, ATLAS_GAP_TEXT);
    assert.equal(byKey.climate.status, 'gap');
    assert.equal(byKey.soil.status, 'gap');
    assert.equal(byKey.wineries.status, 'recorded');
    assert.match(byKey.wineries.note ?? '', /某大区/);
  });

  it('aggregates country grapes and winery scope from real descendant regions', () => {
    const direct = REGIONS.filter((r) => (r.parent_ids ?? []).includes('country-france'));
    const mainIds = new Set(direct.map((r) => r.id));
    const apps = REGIONS.filter(
      (r) => r.entity_type === 'appellation' && (r.parent_ids ?? []).some((p) => mainIds.has(p)),
    );
    const scopeIds = new Set(['country-france', ...direct.map((r) => r.id), ...apps.map((r) => r.id)]);
    const scopeWineries = WINERIES.filter((w) => (w.parent_ids ?? []).some((p) => scopeIds.has(p)));
    assert.ok(scopeWineries.length > 0, 'France should have scoped wineries');
    assert.ok(apps.length > 0, 'France should include descendant appellations');
    const profile = buildAtlasProfile(asEntity('country-france'), {
      sourceNames: SOURCE_NAMES,
      childWineries: scopeWineries as never,
      descendantRegions: [...direct, ...apps] as never,
    });
    const grapes = profile.fields.find((f) => f.key === 'grapes')!;
    assert.equal(grapes.status, 'recorded');
    assert.match(grapes.text, /^下属产区聚合/);
    assert.match(grapes.note ?? '', /非国家级完整品种清单/);
    const wineries = profile.fields.find((f) => f.key === 'wineries')!;
    assert.equal(wineries.status, 'recorded');
    assert.match(wineries.text, new RegExp(`${scopeWineries.length} 家`));
  });

  it('coverage table reconciles with every entity and with raw coordinate verification', () => {
    const coverage = buildAtlasCoverage(REGIONS as never, WINERIES as never, SOURCE_NAMES);
    assert.equal(coverage.rows.length, 7);
    assert.equal(coverage.total, REGIONS.length + WINERIES.length);
    assert.equal(REGIONS.length, 280);
    assert.equal(WINERIES.length, 105);
    assert.equal(coverage.total, 385);
    for (const row of coverage.rows) {
      assert.equal(row.recorded + row.pending + row.gap, row.total, `${row.key} totals mismatch`);
      assert.equal(row.total, coverage.total, `${row.key} not counted for every entity`);
    }
    const verifiedCoords = [...REGIONS, ...WINERIES].filter((e) => {
      const attrs = (e.attributes ?? {}) as { verification?: { coordinates?: { status?: string } } };
      return attrs.verification?.coordinates?.status === 'verified';
    }).length;
    const geo = coverage.rows.find((r) => r.key === 'geo')!;
    assert.equal(geo.recorded, verifiedCoords);
    assert.equal(geo.gap, 0, 'every Atlas entity carries a centroid');

    // Every winery parent resolves in seed data, so the winery field must not
    // fall into the "pending / parent unresolved" bucket in the coverage table.
    const wineryRow = coverage.rows.find((r) => r.key === 'wineries')!;
    assert.equal(wineryRow.pending, 0, 'all winery parents resolve');
    assert.ok(wineryRow.recorded >= WINERIES.length);
    for (const w of WINERIES) {
      const parentId = (w.parent_ids ?? []).find((p) => BY_ID.has(p));
      assert.ok(parentId, `${w.id} parent unresolved`);
      const profile = buildAtlasProfile(w as never, {
        sourceNames: SOURCE_NAMES,
        parentLabel: BY_ID.get(parentId!)!.name.zh,
      });
      assert.equal(profile.fields.find((f) => f.key === 'wineries')!.status, 'recorded');
    }
  });
});
