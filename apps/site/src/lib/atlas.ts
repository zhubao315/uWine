import type { RegionEntity } from './data';

/**
 * R27 Atlas profile template (single source of truth for region / appellation /
 * winery / country profile fields).
 *
 * Every Atlas entity is described on the same seven axes:
 *   geo / climate / soil / grapes / wineries / sources / precision
 * Field status is one of:
 *   recorded — present without caveat
 *   pending  — present but the source itself carries a 待核/未列明 caveat
 *   gap      — not present in the source; never inferred or fabricated
 */

export type AtlasFieldStatus = 'recorded' | 'pending' | 'gap';
export type AtlasFieldKey =
  | 'geo'
  | 'climate'
  | 'soil'
  | 'grapes'
  | 'wineries'
  | 'sources'
  | 'precision';

export interface AtlasProfileField {
  key: AtlasFieldKey;
  label: string;
  status: AtlasFieldStatus;
  text: string;
  note?: string;
}

export interface AtlasProfile {
  typeLabel: string;
  fields: AtlasProfileField[];
  summary: { recorded: number; pending: number; gap: number };
}

export interface AtlasTerroirRow {
  key: 'climate' | 'soil' | 'terrain' | 'human';
  label: string;
  status: AtlasFieldStatus;
  text: string;
}

export interface AtlasCoverageRow {
  key: AtlasFieldKey;
  label: string;
  recorded: number;
  pending: number;
  gap: number;
  total: number;
}

export const ATLAS_GAP_TEXT = '来源未载（缺口）';

export const ATLAS_STATUS_LABELS: Record<AtlasFieldStatus, string> = {
  recorded: '已载',
  pending: '含待核',
  gap: '缺口',
};

export const ATLAS_STATUS_CHIP: Record<AtlasFieldStatus, string> = {
  recorded: 'rounded-full bg-success/10 px-2 py-0.5 text-[11px] font-semibold text-ink',
  pending: 'rounded-full bg-sun/30 px-2 py-0.5 text-[11px] font-semibold text-ink',
  gap: 'rounded-full border border-danger/40 bg-danger/5 px-2 py-0.5 text-[11px] font-semibold text-ink',
};

export const ATLAS_FIELD_ORDER: AtlasFieldKey[] = [
  'geo',
  'climate',
  'soil',
  'grapes',
  'wineries',
  'sources',
  'precision',
];

export const ATLAS_FIELD_LABELS: Record<AtlasFieldKey, string> = {
  geo: '地理坐标',
  climate: '气候',
  soil: '土壤',
  grapes: '主要品种',
  wineries: '酒庄',
  sources: '数据来源',
  precision: '精度与核验',
};

const TYPE_LABELS: Record<string, string> = {
  region: '产区',
  appellation: '法定产区',
  winery: '酒庄',
  country: '国家',
};

const CAVEAT_RE =
  /待(?!遇)[^，。；、]{0,8}(?:核|官方)|待补|待查|待\s*geocode|未列明|未载|未注明|资料未给|不详|非官方|示意/;

/** Classify a free-text source value: missing vs caveated vs clean. */
export function classifyAtlasText(value: string | null | undefined): AtlasFieldStatus {
  const text = (value ?? '').trim();
  if (!text) return 'gap';
  return CAVEAT_RE.test(text) ? 'pending' : 'recorded';
}

function clip(text: string, max = 68): string {
  return text.length > max ? `${text.slice(0, max)}…` : text;
}

function coordText(centroid: [number, number]): string {
  const [lng, lat] = centroid;
  return `纬度 ${lat.toFixed(4)}° · 经度 ${lng.toFixed(4)}°`;
}

function textField(
  key: 'climate' | 'soil',
  label: string,
  raw: string | undefined,
  clipAt: number,
): AtlasProfileField {
  const value = (raw ?? '').trim();
  if (!value) {
    return {
      key,
      label,
      status: 'gap',
      text: ATLAS_GAP_TEXT,
      note: '资料源未提供该维度，不做推断补齐。',
    };
  }
  const status = classifyAtlasText(value);
  return {
    key,
    label,
    status,
    text: clip(value, clipAt),
    note:
      status === 'pending'
        ? '原文含待核/示意口径，未视为已证实；完整原文见下方风土四维。'
        : '完整原文见下方风土四维。',
  };
}

export function atlasTerroirRows(entity: RegionEntity): AtlasTerroirRow[] {
  const terroir = entity.attributes?.terroir ?? {};
  const defs: { key: AtlasTerroirRow['key']; label: string }[] = [
    { key: 'climate', label: '气候' },
    { key: 'soil', label: '土壤' },
    { key: 'terrain', label: '地形' },
    { key: 'human', label: '人文' },
  ];
  return defs.map(({ key, label }) => {
    const raw = (terroir[key] ?? '').trim();
    const status = classifyAtlasText(raw);
    return { key, label, status, text: raw || ATLAS_GAP_TEXT };
  });
}

export interface AtlasProfileOptions {
  sourceNames?: Record<string, string>;
  /** Wineries in this entity's scope (children, or all wineries for a country). */
  childWineries?: RegionEntity[];
  /** Regions + appellations under a country (for aggregated grape coverage). */
  descendantRegions?: RegionEntity[];
  /** Number of knowledge-base grape profiles that point at this entity. */
  linkedGrapes?: number;
  /** Human-readable parent label (used on winery pages). */
  parentLabel?: string;
}

function aggregateCountryGrapes(regions: RegionEntity[]): string[] {
  const seen = new Set<string>();
  const names: string[] = [];
  for (const region of regions) {
    for (const grape of region.attributes?.grapes ?? []) {
      const name = grape.zh?.trim();
      if (!name || seen.has(name)) continue;
      seen.add(name);
      names.push(name);
    }
  }
  return names;
}

export function buildAtlasProfile(
  entity: RegionEntity,
  options: AtlasProfileOptions = {},
): AtlasProfile {
  const a = entity.attributes ?? {};
  const typeLabel = TYPE_LABELS[entity.entity_type] ?? entity.entity_type;
  const sourceNames = options.sourceNames ?? {};
  const coords = a.verification?.coordinates;
  const profileVerification = a.verification?.profile;
  const centroid = a.centroid;
  const coordVerified = coords?.status === 'verified';
  const isCountry = entity.entity_type === 'country';
  const isWinery = entity.entity_type === 'winery';
  const childWineries = options.childWineries ?? [];

  const fields: AtlasProfileField[] = [];

  // 1. Geography / centroid
  if (centroid && centroid.length === 2) {
    fields.push({
      key: 'geo',
      label: ATLAS_FIELD_LABELS.geo,
      status: coordVerified ? 'recorded' : 'pending',
      text: coordText(centroid),
      note: `中心点来源：${a.centroid_source ?? '来源未载'}${a.qid ? ` · Wikidata ${a.qid}` : ''}`,
    });
  } else {
    fields.push({
      key: 'geo',
      label: ATLAS_FIELD_LABELS.geo,
      status: 'gap',
      text: ATLAS_GAP_TEXT,
      note: '无中心点坐标。',
    });
  }

  // 2–3. Climate / soil (short excerpts; full text stays in the terroir block)
  fields.push(textField('climate', ATLAS_FIELD_LABELS.climate, a.terroir?.climate, 72));
  fields.push(textField('soil', ATLAS_FIELD_LABELS.soil, a.terroir?.soil, 72));

  // 4. Grapes (country = aggregation of descendant region profiles)
  if (isCountry) {
    const descendantRegions = options.descendantRegions ?? [];
    const names = aggregateCountryGrapes(descendantRegions);
    if (names.length === 0) {
      fields.push({
        key: 'grapes',
        label: ATLAS_FIELD_LABELS.grapes,
        status: 'gap',
        text: '下属产区未载品种（缺口）',
        note: '下属产区档案尚无品种字段。',
      });
    } else {
      fields.push({
        key: 'grapes',
        label: ATLAS_FIELD_LABELS.grapes,
        status: 'recorded',
        text: `下属产区聚合 ${names.length} 个：${names.slice(0, 6).join('、')}${names.length > 6 ? ' 等' : ''}`,
        note: `由 ${descendantRegions.length} 个下属产区档案聚合，非国家级完整品种清单。`,
      });
    }
  } else {
    const grapes = (a.grapes ?? []).map((g) => g.zh).filter(Boolean);
    if (grapes.length === 0) {
      fields.push({
        key: 'grapes',
        label: ATLAS_FIELD_LABELS.grapes,
        status: 'gap',
        text: ATLAS_GAP_TEXT,
        note: isWinery
          ? '酒庄档案未载品种，待官方资料补充。'
          : '资料源未列明主要品种，不做推断。',
      });
    } else {
      const notes: string[] = [];
      if (isWinery) notes.push('酒庄档案常见品种口径（来源材料），待官方核对。');
      if ((options.linkedGrapes ?? 0) > 0) {
        notes.push(`知识库品种档案关联 ${options.linkedGrapes} 个。`);
      }
      fields.push({
        key: 'grapes',
        label: ATLAS_FIELD_LABELS.grapes,
        status: 'recorded',
        text: `${grapes.length} 个：${grapes.slice(0, 5).join('、')}${grapes.length > 5 ? ' 等' : ''}`,
        ...(notes.length ? { note: notes.join(' ') } : {}),
      });
    }
  }

  // 5. Wineries
  if (isWinery) {
    fields.push({
      key: 'wineries',
      label: ATLAS_FIELD_LABELS.wineries,
      status: options.parentLabel ? 'recorded' : 'pending',
      text: '本页即酒庄样板档案',
      note: options.parentLabel
        ? `所属上级：${options.parentLabel}；样板档案待酒庄官方资料复核。`
        : '所属上级未能解析，待补充。',
    });
  } else if (childWineries.length > 0) {
    fields.push({
      key: 'wineries',
      label: ATLAS_FIELD_LABELS.wineries,
      status: 'recorded',
      text: `收录 ${childWineries.length} 家酒庄样板`,
      note: isCountry ? '含下属产区酒庄样板，均为待复核档案。' : '均为酒庄样板档案，待官方资料复核。',
    });
  } else {
    fields.push({
      key: 'wineries',
      label: ATLAS_FIELD_LABELS.wineries,
      status: 'gap',
      text: '暂未收录酒庄（缺口）',
      note: '酒庄样板层持续补充中，不代表该产区没有酒庄。',
    });
  }

  // 6. Sources
  const sourceIds = [...new Set(entity.source_ids ?? [])];
  if (sourceIds.length === 0) {
    fields.push({
      key: 'sources',
      label: ATLAS_FIELD_LABELS.sources,
      status: 'gap',
      text: ATLAS_GAP_TEXT,
      note: '未登记资料来源。',
    });
  } else {
    fields.push({
      key: 'sources',
      label: ATLAS_FIELD_LABELS.sources,
      status: 'recorded',
      text: sourceIds.map((id) => sourceNames[id] ?? '未登记来源').join('、'),
      note: '来源名称取自数据源登记表；未登记的来源不展示内部编号。',
    });
  }

  // 7. Precision & verification
  const extent = a.schematic_extent;
  const hasExtent = Boolean(extent?.polygon && extent.polygon.length >= 5);
  const coordPart = centroid
    ? coordVerified
      ? '坐标已核验（Wikidata 中心点）'
      : '坐标为近似中心，未核验'
    : '无中心点坐标';
  const extentPart = hasExtent
    ? `面状为示意轮廓${extent?.approx_radius_km ? `（约 ${Math.round(extent.approx_radius_km * 10) / 10} km 半径量级）` : ''}，非官方边界`
    : isCountry
      ? '国家级不绘轮廓色块'
      : '无示意轮廓';
  const profilePart =
    profileVerification?.status === 'verified'
      ? '档案已交叉核验（二级来源）'
      : entity.verification_status === 'verified'
        ? '档案已核验'
        : '档案待复核';
  let precisionStatus: AtlasFieldStatus = 'gap';
  if (centroid || hasExtent) {
    precisionStatus = coordVerified && profileVerification?.status === 'verified' ? 'recorded' : 'pending';
  }
  fields.push({
    key: 'precision',
    label: ATLAS_FIELD_LABELS.precision,
    status: precisionStatus,
    text: `${coordPart}；${extentPart}；${profilePart}`,
    note: `中心点来源：${a.centroid_source ?? '—'}${entity.updated_at ? ` · 更新 ${entity.updated_at.slice(0, 10)}` : ''}`,
  });

  const summary = { recorded: 0, pending: 0, gap: 0 };
  for (const field of fields) summary[field.status] += 1;

  return { typeLabel, fields, summary };
}

function descendantIds(id: string, entities: RegionEntity[]): Set<string> {
  const ids = new Set<string>([id]);
  let changed = true;
  while (changed) {
    changed = false;
    for (const e of entities) {
      if (ids.has(e.id)) continue;
      if ((e.parent_ids ?? []).some((p) => ids.has(p))) {
        ids.add(e.id);
        changed = true;
      }
    }
  }
  return ids;
}

/**
 * Aggregate field statuses across every Atlas entity (regions, appellations,
 * countries, wineries) using the exact same profile builder as the pages.
 */
export function buildAtlasCoverage(
  entities: RegionEntity[],
  wineries: RegionEntity[],
  sourceNames: Record<string, string> = {},
): { total: number; rows: AtlasCoverageRow[] } {
  const regionEntities = entities.filter((e) => e.entity_type !== 'winery');
  const all = [...regionEntities, ...wineries];
  const entityById = new Map<string, RegionEntity>(all.map((e) => [e.id, e]));
  const wineriesByParent = new Map<string, RegionEntity[]>();
  for (const w of wineries) {
    for (const p of w.parent_ids ?? []) {
      if (!wineriesByParent.has(p)) wineriesByParent.set(p, []);
      wineriesByParent.get(p)!.push(w);
    }
  }

  const counts = new Map<AtlasFieldKey, AtlasCoverageRow>();
  for (const key of ATLAS_FIELD_ORDER) {
    counts.set(key, {
      key,
      label: ATLAS_FIELD_LABELS[key],
      recorded: 0,
      pending: 0,
      gap: 0,
      total: 0,
    });
  }

  for (const entity of all) {
    let profile: AtlasProfile;
    if (entity.entity_type === 'country') {
      const ids = descendantIds(entity.id, regionEntities);
      const descendants = regionEntities.filter(
        (e) => ids.has(e.id) && e.id !== entity.id && (e.entity_type === 'region' || e.entity_type === 'appellation'),
      );
      const scopeWineries = wineries.filter((w) => (w.parent_ids ?? []).some((p) => ids.has(p)));
      profile = buildAtlasProfile(entity, {
        sourceNames,
        childWineries: scopeWineries,
        descendantRegions: descendants,
      });
    } else if (entity.entity_type === 'winery') {
      const parent = (entity.parent_ids ?? [])
        .map((id) => entityById.get(id))
        .find((p): p is RegionEntity => Boolean(p));
      profile = buildAtlasProfile(entity, {
        sourceNames,
        parentLabel: parent?.name.zh,
      });
    } else {
      profile = buildAtlasProfile(entity, {
        sourceNames,
        childWineries: wineriesByParent.get(entity.id) ?? [],
      });
    }
    for (const field of profile.fields) {
      const row = counts.get(field.key);
      if (!row) continue;
      row[field.status] += 1;
      row.total += 1;
    }
  }

  return { total: all.length, rows: ATLAS_FIELD_ORDER.map((key) => counts.get(key)!) };
}
