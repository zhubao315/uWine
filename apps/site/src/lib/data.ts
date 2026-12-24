import { readFileSync, existsSync, readdirSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import type { RecommendationExplanationMeta } from './sommelier-explain';

/**
 * Single source of truth: repo-level data/ (see ../../../data).
 * Pages must never hard-code signals, variables or regions.
 */
const REPO_ROOT = resolve(process.cwd(), '../..');

/**
 * Source registry lookup. Atlas pages used to render raw source ids
 * (`src-wikidata`) as 数据来源, which tells a reader nothing. The registry
 * already carries the readable name, type and authority level; parse the
 * scalar fields once at build time.
 */
export const RADAR_SOURCE_TYPE_LABELS: Record<string, string> = {
  official_body: '官方机构',
  award_organizer: '赛事机构',
  appellation_authority: '产区机构',
  professional_media: '专业媒体',
  commercial_service: '商业服务',
  social: '发现源',
  unknown: '其他来源',
};

export interface IntelSourceMeta {
  source_id: string;
  name: string;
  type: string;
  type_label: string;
  authority_level?: string;
  domain?: string;
}

export function getIntelSourceMeta(): Record<string, IntelSourceMeta> {
  const abs = resolve(REPO_ROOT, 'data/sources/registry.yaml');
  if (!existsSync(abs)) return {};
  const out: Record<string, IntelSourceMeta> = {};
  let current: IntelSourceMeta | null = null;
  const unquote = (v: string) => v.trim().replace(/^["']|["']$/g, '');
  for (const line of readFileSync(abs, 'utf-8').split('\n')) {
    const idMatch = line.match(/^\s*-\s*source_id:\s*(.+?)\s*$/);
    if (idMatch) {
      current = { source_id: unquote(idMatch[1]), name: '', type: 'unknown', type_label: RADAR_SOURCE_TYPE_LABELS.unknown };
      out[current.source_id] = current;
      continue;
    }
    if (!current) continue;
    const field = line.match(/^ {4}(name|type|authority_level|domain):\s*(.*)$/);
    if (!field) continue;
    const value = unquote(field[2]);
    if (!value || value === 'null' || value === '~') continue;
    if (field[1] === 'name') current.name = value;
    else if (field[1] === 'type') {
      current.type = value;
      current.type_label = RADAR_SOURCE_TYPE_LABELS[value] ?? value;
    } else if (field[1] === 'authority_level') current.authority_level = value;
    else if (field[1] === 'domain') current.domain = value;
  }
  return out;
}

export function getSourceNames(): Record<string, string> {
  const out: Record<string, string> = {};
  for (const [id, meta] of Object.entries(getIntelSourceMeta())) {
    out[id] = meta.name || id;
  }
  return out;
}

export interface Variable {
  id: string;
  chapter: number;
  zh: string;
  chapter_name?: string;
  path_part?: string;
  aliases_zh?: string[];
  en: string;
  concept: string;
  control: string;
  definition: string;
  plain: string;
  observation: string;
  experiment: string;
  scene: string;
  source_note: string;
  status: string;
}

export interface AudienceView {
  insight: string;
  caveat?: string;
  action?: string;
}

export interface Signal {
  signal_id: string;
  signal_type: string;
  tier: string;
  title: string;
  status: string;
  importance: string;
  event_time: string;
  published_at: string;
  sources: string[];
  evidence: string[];
  confidence: { level: string; reason: string };
  audiences: { enthusiast: AudienceView; merchant: AudienceView; winery: AudienceView };
  commercial_disclosure: string | null;
  risk_note?: string | null;
  sample?: boolean;
}

export interface RegionEntity {
  entity_type: string;
  id: string;
  updated_at?: string;
  name: { zh: string; en?: string; aliases?: string[] };
  parent_ids: string[];
  related_ids?: string[];
  attributes?: {
    centroid?: [number, number];
    centroid_source?: string;
    qid?: string;
    size_class?: string;
    terroir?: { climate?: string; soil?: string; terrain?: string; human?: string };
    grapes?: { zh: string; en?: string }[];
    styles?: string[];
    classification?: { summary?: string; qualifier?: string };
    schematic_extent?: {
      kind: string;
      note?: string;
      size_class?: string;
      approx_radius_km?: number;
      polygon?: [number, number][];
    };
    verification?: {
      coordinates?: { status: string; source?: string; evidence?: string | null };
      profile?: { status: string; note?: string };
    };
    estates?: Record<string, string | number>;
    /** Official page for this entity (used when no licensed photo exists). */
    official_url?: string;
    sustainable?: { certification?: string; practices?: string[] };
    masterclass?: {
      source?: string;
      stats?: { label: string; value: string; qualifier?: string }[];
      soils?: { zone: string; text: string }[];
      history_points?: string[];
      quality_control?: string;
      grapes_note?: string;
      styles_note?: string;
    };
    wines?: {
      name_zh: string;
      name_en?: string;
      appellation?: string;
      type?: string;
      grapes?: string;
      winemaking?: string;
      aroma?: string;
      palate?: string;
      alcohol?: string;
      serving_temp?: string;
      pairing?: string;
      specs?: string;
      awards?: string;
    }[];
    wines_source?: string;
    gallery?: { src: string; caption?: string }[];
  };
  verification_status: string;
  source_ids: string[];
  notes?: string;
}

function readJson<T>(rel: string, fallback: T): T {
  const path = resolve(REPO_ROOT, rel);
  if (!existsSync(path)) return fallback;
  return JSON.parse(readFileSync(path, 'utf-8')) as T;
}

export function getVariables(): Variable[] {
  const data = readJson<{ variables: Variable[] }>('data/curated/variables.json', { variables: [] });
  return [...data.variables].sort((a, b) => a.chapter - b.chapter);
}

export interface VariableFrameworkMeta {
  title?: string;
  author?: string;
  rule?: string;
  four_concepts?: string[];
  control_layers?: Record<string, string>;
  reading_path?: string[];
  note_count?: number;
  chapter_name_rule?: string;
}

/** Book-level metadata from variables.json (not per-variable fields). */
export function getVariableFrameworkMeta(): VariableFrameworkMeta {
  const data = readJson<{ meta?: VariableFrameworkMeta }>('data/curated/variables.json', {});
  return data.meta ?? {};
}

/** ISO 3166-1 alpha-2 codes keyed by country entity id (flag visuals only). */
export function getCountryCodes(): Record<string, string> {
  const data = readJson<{ codes: Record<string, string> }>('data/curated/country-codes.json', { codes: {} });
  return data.codes ?? {};
}

export interface GlossaryTerm {
  id: string;
  zh: string;
  en: string;
  aliases: string[];
  category: string;
  definition: string;
}

/** Bilingual tasting glossary (R33). Definitions are descriptive only. */
export function getGlossary(): GlossaryTerm[] {
  const data = readJson<{ terms: GlossaryTerm[] }>('data/curated/glossary.json', { terms: [] });
  return data.terms;
}

export interface IntelItem {
  item_id: string;
  source_id: string;
  publisher: string;
  title: string;
  title_zh?: string;
  summary_zh?: string;
  excerpt_zh?: string;
  summary_excerpt?: string;
  url: string;
  published_at?: string | null;
  captured_at?: string;
  /** When the reported event actually occurred — only present when the source
   *  text states it explicitly. Never inferred from published_at/captured_at. */
  event_at?: string | null;
  /** Provenance of event_at: 'high' = explicit date in source; 'window:*' /
   *  'seasonal-only' = recency hint with no timestamp (event_at stays null). */
  event_at_confidence?: string | null;
  language?: string;
  entities?: { id: string; name_zh: string; name_en: string }[];
  status: string;
  tier: string;
}

export interface IntelFeed {
  generated_at?: string;
  sources?: { source_id: string; ok: boolean; fetched: number; kept: number; error?: string | null }[];
  items: IntelItem[];
}

/** Verification status (workflow state) — separate axis from signal tier. */
export const RADAR_STATUS_LABELS: Record<string, string> = {
  pending: '待核验',
  verified: '已核验',
  disputed: '有争议',
  retracted: '已撤回',
};

export function radarStatusLabel(status: string): string {
  return RADAR_STATUS_LABELS[status] ?? status;
}

export interface RadarQualityReport {
  schema?: string;
  generated_at?: string;
  passed?: boolean;
  totals?: {
    items?: number;
    active_sources?: number;
    entities_tagged?: number;
    entity_coverage?: number;
  };
  checks?: Record<string, string>;
  duplicates?: { group_count?: number; url_groups?: number; title_groups?: number; near_title_groups?: number; threshold?: number };
  dates?: { valid?: number; missing?: number; invalid?: number; future?: number; outside_window?: number };
  summaries?: { complete?: number; incomplete?: number; completion_rate?: number; min_length?: number; avg_length?: number };
  status_tier?: { status_distribution?: Record<string, number>; tier_distribution?: Record<string, number> };
  cleanup?: { applied_at?: string; removed_stale?: number; removed_duplicates?: number };
}

/**
 * Latest generated Radar quality snapshot (pipelines/radar_quality.py).
 * Missing report is an honest "unknown" (null), never a fabricated pass.
 */
export function getRadarQuality(): RadarQualityReport | null {
  const path = resolve(REPO_ROOT, 'data/intelligence/quality-report.json');
  if (!existsSync(path)) return null;
  try {
    return JSON.parse(readFileSync(path, 'utf-8')) as RadarQualityReport;
  } catch {
    return null;
  }
}

export function getIntel(): IntelFeed {
  return readJson<IntelFeed>('data/intelligence/latest.json', { items: [] });
}

let intelCache: { key: string; items: IntelItem[] } | null = null;

/** All collected items ever (latest window + daily archives), newest first.
 * Memoized for the build process: with thousands of archive items, 2000+
 * static news pages must not re-read every JSON file per page. */
export function getIntelItemsAll(): IntelItem[] {
  const dailyDir = resolve(REPO_ROOT, 'data/intelligence/daily');
  const latestPath = resolve(REPO_ROOT, 'data/intelligence/latest.json');
  const files = existsSync(dailyDir)
    ? readdirSync(dailyDir).filter((x) => x.endsWith('.json')).sort()
    : [];
  let stamp = '';
  try {
    stamp = `${statSync(latestPath).mtimeMs}:${files.map((f) => statSync(resolve(dailyDir, f)).mtimeMs).join(',')}`;
  } catch {
    stamp = `${Date.now()}:${files.length}`;
  }
  if (intelCache && intelCache.key === stamp) return intelCache.items;

  const byId = new Map<string, IntelItem>();
  const latest = getIntel();
  for (const it of latest.items ?? []) byId.set(it.item_id, it);
  for (const f of files) {
    const day = readJson<{ items?: IntelItem[] }>(`data/intelligence/daily/${f}`, {});
    for (const it of day.items ?? []) if (!byId.has(it.item_id)) byId.set(it.item_id, it);
  }
  const items = [...byId.values()].sort((a, b) =>
    (b.published_at ?? b.captured_at ?? '').localeCompare(a.published_at ?? a.captured_at ?? ''),
  );
  intelCache = { key: stamp, items };
  return items;
}

export interface IntelDay {
  date: string;
  count: number;
  generated_at?: string;
}

/**
 * History timeline grouped by PUBLICATION date (falls back to capture date).
 * This is the user-facing archive axis (aihot.news-style daily timeline);
 * the raw capture-day files under data/intelligence/daily/ remain the
 * collection record.
 */
export function getIntelDays(): IntelDay[] {
  const byDate = new Map<string, IntelDay>();
  for (const it of getIntelItemsAll()) {
    const date = (it.published_at || it.captured_at || '').slice(0, 10);
    if (!date) continue;
    const cur = byDate.get(date) ?? { date, count: 0, generated_at: it.captured_at };
    cur.count += 1;
    byDate.set(date, cur);
  }
  return [...byDate.values()].sort((a, b) => b.date.localeCompare(a.date));
}

export function getIntelDayItems(date: string): IntelItem[] {
  return getIntelItemsAll().filter(
    (it) => (it.published_at || it.captured_at || '').slice(0, 10) === date,
  );
}

export type IntelPerspective = 'enthusiast' | 'merchant' | 'winery';

const PERSPECTIVE_KEYWORDS: Record<IntelPerspective, string[]> = {
  enthusiast: ['guide', 'gift', 'pick', 'taste', 'tasting', 'best', 'try', 'recommend', 'food', 'pairing', 'book', '礼物', '品鉴', '选酒', '推荐', '搭配', '餐桌', '指南'],
  merchant: ['market', 'trade', 'export', 'import', 'price', 'sales', 'business', 'procure', 'contract', '采购', '进口', '出口', '贸易', '市场', '销量', '招标', '合同'],
  winery: ['award', 'dwwa', 'trophy', 'vintage', 'producer', 'winery', 'estate', 'region', 'harvest', '奖项', '年份', '酒庄', '产区', '采收', '酿造'],
};

const SOURCE_WEIGHT: Record<string, number> = {
  'src-oiv': 2.0,
  'src-decanter': 1.2,
  'src-jancis-robinson': 1.0,
  'src-winefolly': 0.8,
  'src-google-news-ningxia': 0.6,
  'src-google-news-china-wine': 0.4,
};

/** Multi-label perspective classification from title/excerpt/entities. */
export function intelPerspectives(it: IntelItem): IntelPerspective[] {
  const text = [it.title, it.title_zh ?? '', it.summary_excerpt ?? '', it.summary_zh ?? ''].join(' ').toLowerCase();
  const out: IntelPerspective[] = [];
  (Object.keys(PERSPECTIVE_KEYWORDS) as IntelPerspective[]).forEach((key) => {
    if (PERSPECTIVE_KEYWORDS[key].some((w) => text.includes(w))) out.push(key);
  });
  if (it.source_id === 'src-oiv' && !out.includes('winery')) out.push('winery');
  return out.length ? out : ['enthusiast'];
}

/** Categories whose subject is outside the wine industry — mirrors
 *  pipelines/relevance_classifier.py DEMOTED_CATEGORIES. Kept in TS because
 *  homepage picks are computed at build time; the Python classifier remains
 *  the source of truth for pipeline-side filtering and tests assert parity. */
const HOMEPAGE_DEMOTED_KEYWORDS: { category: string; keywords: string[] }[] = [
  { category: 'wine_tourism', keywords: ['旅游', 'tourism', 'hospitality', 'hotel', 'resort', 'itinerary', 'travel guide', "gourmet's travel", 'spa'] },
  { category: 'spirits_other', keywords: ['烈酒', 'spirits', 'whisky', 'whiskey', 'vodka', 'gin ', 'rum', 'brandy', 'cognac', 'beer', 'brewery', 'sake', 'soju'] },
];

function isDemotedForHomepage(it: IntelItem): boolean {
  const text = `${it.title ?? ''} ${it.summary_excerpt ?? ''}`.toLowerCase();
  return HOMEPAGE_DEMOTED_KEYWORDS.some(({ keywords }) =>
    keywords.some((kw) => {
      // Whole-word match for Latin keywords (mirrors the Python boundary rule);
      // CJK keywords have no word boundaries and match as substrings.
      if (/[\u4e00-\u9fff]/.test(kw)) return text.includes(kw);
      const escaped = kw.trim().replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      return new RegExp(`(?<![a-z0-9])${escaped}(?![a-z0-9])`, 'i').test(text);
    }),
  );
}

/**
 * Homepage curation: same-day sync with the Radar page (single source of
 * truth = data/intelligence/latest.json + daily archives). Items are
 * scored by recency, entity links and source authority, then split into
 * enthusiast / merchant / winery perspective columns.
 *
 * Two filters apply before scoring:
 * 1. Relevance — off-topic content (tourism/hospitality, spirits-only) is
 *    excluded, mirroring pipelines/relevance_classifier.py. Losing a genuine
 *    industry story is worse than showing one off-topic item, so only clearly
 *    demoted categories are filtered; everything else passes.
 * 2. Freshness — items older than 30 days by published_at are excluded from
 *    homepage picks (they remain browsable in the Radar archive). A rediscovered
 *    2021 article must not read as today's news.
 */
export interface HomePicksOptions {
  /** Test seam: evaluation timestamp (ms epoch). Defaults to Date.now(). */
  now?: number;
  /** Test seam: candidate items. Defaults to the live feed (getIntelItemsAll()). */
  items?: IntelItem[];
}

export function getHomePicks(perPerspective = 3, opts: HomePicksOptions = {}): Record<IntelPerspective, IntelItem[]> {
  const now = opts.now ?? Date.now();
  const FRESHNESS_CUTOFF_DAYS = 30;
  const items = (opts.items ?? getIntelItemsAll())
    .filter((it) => !isDemotedForHomepage(it))
    .filter((it) => {
      const ts = Date.parse(it.published_at ?? it.captured_at ?? '');
      if (!Number.isFinite(ts)) return true; // undated: keep, archive handles the rest
      return (now - ts) / 86400000 <= FRESHNESS_CUTOFF_DAYS;
    })
    .slice(0, 40);
  const scored = items.map((it) => {
    const ts = Date.parse(it.published_at ?? it.captured_at ?? '');
    const ageDays = Number.isFinite(ts) ? Math.max(0, (now - ts) / 86400000) : 30;
    const recency = ageDays <= 2 ? 1.0 : ageDays <= 7 ? 0.5 : 0.1;
    const score = recency + (it.entities?.length ?? 0) * 0.4 + (SOURCE_WEIGHT[it.source_id] ?? 0.3);
    return { it, score };
  });
  // Primary-perspective assignment (winery > merchant > enthusiast) so the
  // same story does not repeat across columns; columns are backfilled from
  // multi-label leftovers only if a primary group comes up short.
  const priority: IntelPerspective[] = ['winery', 'merchant', 'enthusiast'];
  const groups: Record<IntelPerspective, IntelItem[]> = { enthusiast: [], merchant: [], winery: [] };
  const assigned = new Set<string>();
  for (const persp of priority) {
    const pool = scored
      .filter(({ it }) => !assigned.has(it.item_id) && intelPerspectives(it).includes(persp))
      .sort((a, b) => b.score - a.score);
    for (const { it } of pool) {
      if (groups[persp].length >= perPerspective) break;
      groups[persp].push(it);
      assigned.add(it.item_id);
    }
  }
  (Object.keys(groups) as IntelPerspective[]).forEach((persp) => {
    if (groups[persp].length >= perPerspective) return;
    const fill = scored
      .filter(({ it }) => !assigned.has(it.item_id) && intelPerspectives(it).includes(persp))
      .sort((a, b) => b.score - a.score);
    for (const { it } of fill) {
      if (groups[persp].length >= perPerspective) break;
      groups[persp].push(it);
      assigned.add(it.item_id);
    }
  });
  return groups;
}

export function getSignals(): Signal[] {
  const example = readJson<Signal>('data/examples/signal-example.json', null as unknown as Signal);
  const candidates = readJson<Signal[]>('data/candidates/signals.json', [] as Signal[]);
  const merged = new Map<string, Signal>();
  if (example?.signal_id) merged.set(example.signal_id, { ...example, sample: true });
  for (const s of candidates) merged.set(s.signal_id, s);
  return [...merged.values()];
}

const REGION_SEED_FILES = [
  'data/seed/regions.json',
  'data/seed/regions-more.json',
  'data/seed/appellations-w1.json',
  'data/seed/appellations-w2.json',
  'data/seed/appellations-w3.json',
  'data/seed/appellations-w4.json',
  'data/seed/appellations-w5.json',
  'data/seed/appellations-w6.json',
  'data/seed/appellations-w7.json',
  'data/seed/appellations-greece.json',
  'data/seed/regions-jumilla.json',
];

export function getRegions(): RegionEntity[] {
  const out: RegionEntity[] = [];
  for (const f of REGION_SEED_FILES) {
    out.push(...readJson<{ entities: RegionEntity[] }>(f, { entities: [] }).entities);
  }
  // R9: head-appellation terroir backfill (Wikipedia-anchored; see _meta in the ext file)
  const terroirExt = readJson<Record<string, { terroir?: Record<string, string> }>>(
    'data/seed/regions-terroir-ext.json',
    {}
  );
  for (const e of out) {
    const ext = terroirExt[e.id];
    if (ext?.terroir) {
      e.attributes = { ...(e.attributes ?? {}), terroir: ext.terroir };
    }
  }
  return out;
}

export interface RegionImage {
  thumb_url: string;
  page_url?: string;
  license: string;
  credit: string;
  source_page?: string;
  /** Explicit subject when the photo is not the estate itself (e.g. a bottle). */
  alt?: string;
}

export function getImages(): Record<string, RegionImage> {
  const data = readJson<Record<string, RegionImage>>('data/seed/images.json', {});
  return data ?? {};
}

export interface ImageVariant {
  file: string;
  format: string;
  width: number;
  height: number;
  bytes: number;
}

export interface ImageVariants {
  variants: Record<string, ImageVariant[]>;
  fallback_only: Record<string, string>;
}

/** Pre-generated WebP variants (R56); the original file stays the fallback. */
export function getImageVariants(): ImageVariants {
  const data = readJson<ImageVariants>('data/seed/image-variants.json', { variants: {}, fallback_only: {} });
  return { variants: data.variants ?? {}, fallback_only: data.fallback_only ?? {} };
}

export interface GrapeVariety {
  id: string;
  zh: string;
  en: string;
  color: 'red' | 'white' | 'pink';
  synonyms?: string[];
  origin?: string;
  parents?: string;
  traits?: { berry?: string; climate?: string };
  cultivation?: string;
  flavor?: { aroma?: string[]; acidity?: string; tannin?: string; body?: string };
  typical_regions?: string[];
  winemaking?: string;
  related_variables?: string[];
  wiki_title?: string;
  verification_status?: string;
  verification_evidence?: string;
  // VIVC primary-source record (pipelines verified via vivc.de passport, see iteration log R40)
  vivc?: {
    number: number;
    prime_name: string;
    origin_country: string;
    pedigree_markers: string;
    full_pedigree: boolean;
    url: string;
    accessed: string;
    note?: string;
  };
  // Deep fields merged from data/seed/grapes-deep.json
  tier?: number;
  climate_pref?: string;
  phenology?: { budbreak?: string; veraison?: string; ripening?: string };
  vigor_pruning?: string;
  diseases?: string;
  soil_logic?: string;
  chemistry?: string;
  interventions?: string[];
  sensory?: { acidity?: number; tannin?: number; body?: number; alcohol?: number; aging?: number };
  aroma_compounds?: {
    primary?: { name: string; compound?: string }[];
    secondary?: string[];
    tertiary?: string[];
  };
  climate_spectrum?: { cool?: string; warm?: string };
  pairing?: { logic?: string; chinese?: string[]; western?: string[]; pitfalls?: string[] };
  trivia?: string[];
  benchmarks?: { name: string; region_id?: string }[];
  serving_temp?: string;
}

export interface GrapeImageEntry {
  thumb_url: string;
  /** Self-hosted optimized copy (site-relative, resolved with BASE_URL).
   * Preferred over thumb_url for rendering; thumb_url stays as the source
   * of record for license/credit attribution. */
  local_url?: string;
  page_url?: string;
  license: string;
  credit: string;
  file_title?: string;
  /** recorded = usable; pending_review = cannot confirm the variety, do not show. */
  status?: 'recorded' | 'pending_review';
  review_note?: string;
  /** Pre-generated WebP variant (R56), site-relative. */
  webp_url?: string;
  width?: number;
  height?: number;
}

export type GrapeImages = Record<string, { cluster?: GrapeImageEntry; leaf?: GrapeImageEntry }>;

export function getGrapeImages(): GrapeImages {
  return readJson<GrapeImages>('data/seed/grape-images.json', {});
}

export function getGrapes(): GrapeVariety[] {
  const base = readJson<{ varieties: GrapeVariety[] }>('data/seed/grapes.json', { varieties: [] }).varieties ?? [];
  const extra = readJson<{ varieties: GrapeVariety[] }>('data/seed/grapes-new.json', { varieties: [] }).varieties ?? [];
  const sicily = readJson<{ varieties: GrapeVariety[] }>('data/seed/grapes-sicily.json', { varieties: [] }).varieties ?? [];
  const bw = readJson<{ varieties: GrapeVariety[] }>('data/seed/grapes-betterwine.json', { varieties: [] }).varieties ?? [];
  const greece = readJson<{ varieties: GrapeVariety[] }>('data/seed/grapes-greece.json', { varieties: [] }).varieties ?? [];
  const classics = readJson<{ varieties: GrapeVariety[] }>('data/seed/grapes-classics.json', { varieties: [] }).varieties ?? [];
  const world = readJson<{ varieties: GrapeVariety[] }>('data/seed/grapes-world.json', { varieties: [] }).varieties ?? [];
  const batch3 = readJson<{ varieties: GrapeVariety[] }>('data/seed/grapes-batch3.json', { varieties: [] }).varieties ?? [];
  const batch4 = readJson<{ varieties: GrapeVariety[] }>('data/seed/grapes-batch4.json', { varieties: [] }).varieties ?? [];
  const deep = readJson<{ deep: Record<string, Partial<GrapeVariety>> }>('data/seed/grapes-deep.json', { deep: {} }).deep ?? {};
  // R6: source-backed pairing extensions (Wikipedia-anchored; see grapes-pairing-ext.json _meta)
  const pairingExt = readJson<Record<string, Partial<GrapeVariety>>>('data/seed/grapes-pairing-ext.json', {});
  // R12: source-backed serving temperature backfill (Wikipedia-anchored; see _meta)
  const servingExt = readJson<Record<string, Partial<GrapeVariety>>>('data/seed/grapes-serving-ext.json', {});
  const merged = new Map<string, GrapeVariety>();
  for (const g of [...base, ...extra, ...sicily, ...bw, ...greece, ...classics, ...world, ...batch3, ...batch4]) {
    const ext = pairingExt[g.id] ?? {};
    const srv = servingExt[g.id] ?? {};
    merged.set(g.id, { ...g, ...(deep[g.id] ?? {}), ...ext, ...srv });
  }
  return [...merged.values()];
}

export interface WinemakingTechnique {
  id: string;
  name_zh: string;
  name_en: string;
  why?: string;
  how?: string;
  effect?: string;
  risk?: string;
  applicable?: string[];
  variables?: string[];
  refs?: string[];
}

export interface WinemakingData {
  flows: { id: string; style_zh: string; style_en: string; steps: string[] }[];
  techniques: WinemakingTechnique[];
}

export function getWinemaking(): WinemakingData {
  return readJson<WinemakingData>('data/seed/winemaking.json', { flows: [], techniques: [] });
}

// ---- Knowledge articles (02 Viticulture / 03 Winemaking) ----

export interface KnowledgeKeyConcept {
  term_zh: string;
  term_en?: string;
  definition: string;
}

export interface KnowledgeDataPoint {
  metric: string;
  value: string;
  unit?: string;
  conditions?: string;
  source?: string;
  date?: string;
  provenance?: 'cited' | 'institution' | 'unverified';
}

export interface KnowledgeMisconception {
  misconception: string;
  correction: string;
}

export interface KnowledgeReference {
  source: string;
  title?: string;
  url?: string;
  type?: string;
  date?: string;
  accessed?: string;
}

export interface KnowledgeDiagram {
  id: string;
  title_zh: string;
  title_en?: string;
  src?: string;
  alt?: string;
  caption?: string;
  status?: 'planned' | 'completed';
}

export interface KnowledgeArticleData {
  id: string;
  category: 'viticulture' | 'winemaking';
  subcategory?: string;
  chapter: string;
  title_zh: string;
  title_en?: string;
  summary?: string;
  body?: string;
  key_concepts?: KnowledgeKeyConcept[];
  scientific_principles?: string[];
  data_points?: KnowledgeDataPoint[];
  common_misconceptions?: KnowledgeMisconception[];
  related_entities?: { type: string; id: string; relation?: string; relation_zh?: string }[];
  framework_variables?: string[];
  diagrams?: KnowledgeDiagram[];
  references?: KnowledgeReference[];
  review_status: 'basic' | 'research' | 'case_study' | 'pending_verification';
  reading_time_minutes?: number;
  updated_at?: string;
}

const KNOWLEDGE_DIR = 'data/seed/knowledge';

function knowledgeFiles(): string[] {
  const abs = resolve(REPO_ROOT, KNOWLEDGE_DIR);
  if (!existsSync(abs)) return [];
  return readdirSync(abs)
    .filter((f) => f.endsWith('.json'))
    .sort();
}

export function getKnowledgeArticles(): KnowledgeArticleData[] {
  return knowledgeFiles().map((f) =>
    readJson<KnowledgeArticleData>(`${KNOWLEDGE_DIR}/${f}`, null as unknown as KnowledgeArticleData),
  ).filter(Boolean);
}

export function getKnowledgeArticle(id: string): KnowledgeArticleData | undefined {
  const target = id.toUpperCase();
  return knowledgeFiles()
    .map((f) => readJson<KnowledgeArticleData>(`${KNOWLEDGE_DIR}/${f}`, null as unknown as KnowledgeArticleData))
    .find((a) => a && a.id === target);
}

export function getKnowledgeModule(module: string): KnowledgeArticleData[] {
  return getKnowledgeArticles().filter(
    (a) => a.category === module || a.id.toLowerCase().startsWith(module.slice(0, 2).toLowerCase()),
  );
}

export interface HistoryEvent {
  id: string;
  year_label: string;
  year_sort: number;
  title_zh: string;
  title_en?: string;
  scope: 'world' | 'china';
  location?: string;
  summary: string;
  evidence_type: string;
  related_regions?: string[];
  related_grapes?: string[];
}

export function getHistory(): HistoryEvent[] {
  const data = readJson<{ events: HistoryEvent[] }>('data/seed/history.json', { events: [] });
  return [...(data.events ?? [])].sort((a, b) => a.year_sort - b.year_sort);
}

export function getWineries(): RegionEntity[] {
  const base = readJson<{ entities: RegionEntity[] }>('data/seed/wineries.json', { entities: [] }).entities;
  const more = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-betterwine.json', { entities: [] }).entities;
  const tenga = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-germany-tengan.json', { entities: [] }).entities;
  const jumilla = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-jumilla.json', { entities: [] }).entities;
  const zhubao = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-zhubao.json', { entities: [] }).entities;
  const vascos = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-vascos.json', { entities: [] }).entities;
  const premiers = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-premiers.json', { entities: [] }).entities;
  const italy = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-italy.json', { entities: [] }).entities;
  const australia = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-australia.json', { entities: [] }).entities;
  const cgs = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-chile-germany-spain.json', { entities: [] }).entities;
  const bdxMore = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-bordeaux-more.json', { entities: [] }).entities;
  const bpm = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-bordeaux-piedmont-more.json', { entities: [] }).entities;
  const mrr = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-mosel-rheingau-ribera.json', { entities: [] }).entities;
  const mbm = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-mosel-barolo-more.json', { entities: [] }).entities;
  const mmm = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-mclaren-maipo-more.json', { entities: [] }).entities;
  const prio = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-priorat-more.json', { entities: [] }).entities;
  const offMore = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-official-more.json', { entities: [] }).entities;
  const offThird = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-official-third.json', { entities: [] }).entities;
  const offFourth = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-official-fourth.json', { entities: [] }).entities;
  const npc = readJson<{ entities: RegionEntity[] }>('data/seed/wineries-nahe-priorat-complete.json', { entities: [] }).entities;
  const merged = new Map<string, RegionEntity>();
  for (const w of [...base, ...more, ...tenga, ...jumilla, ...zhubao, ...vascos, ...premiers, ...italy, ...australia, ...cgs, ...bdxMore, ...bpm, ...mrr, ...mbm, ...mmm, ...prio, ...offMore, ...offThird, ...offFourth, ...npc]) merged.set(w.id, w);
  return [...merged.values()];
}

/**
 * Curated library lane (2026-12 BetterWine/Life intake).
 * Metadata lives in data/content/*.json (validated against schemas/content.schema.json);
 * article bodies live in the matching <id>.body.md sidecar so the JSON stays schema-clean.
 */
export interface LibraryItem {
  id: string;
  slug: string;
  content_type: string;
  title: string;
  language: string;
  category: string;
  summary: string;
  published_at?: string;
  updated_at?: string;
  author?: string;
  source_type?: string;
  quality_grade?: string;
  verification_notes?: string;
  license_status?: string;
  related_topics?: string[];
  related_variables?: string[];
}

const CONTENT_DIR = 'data/content';

function contentFiles(): string[] {
  const abs = resolve(REPO_ROOT, CONTENT_DIR);
  if (!existsSync(abs)) return [];
  return readdirSync(abs)
    .filter((f) => f.endsWith('.json'))
    .sort();
}

export function getLibraryItems(): LibraryItem[] {
  return contentFiles()
    .map((f) => readJson<LibraryItem>(`${CONTENT_DIR}/${f}`, null as unknown as LibraryItem))
    .filter(Boolean);
}

export function getLibraryItem(id: string): LibraryItem | undefined {
  return contentFiles()
    .map((f) => readJson<LibraryItem>(`${CONTENT_DIR}/${f}`, null as unknown as LibraryItem))
    .find((c) => c && c.id === id);
}

export function getLibraryBody(id: string): string {
  const path = resolve(REPO_ROOT, `${CONTENT_DIR}/${id}.body.md`);
  if (!existsSync(path)) return '';
  return readFileSync(path, 'utf-8');
}

/** The 12 practical manuals shipped with 《一杯酒的变量》, verified against the vault file listing (2026-12-15). */
export const KNOWLEDGE_MODULES: { chapter: number; manual: string; variableId: string; title: string }[] = [
  { chapter: 1, manual: '坐标系实操手册', variableId: 'v01-coordinate', title: '先定坐标系，再开瓶' },
  { chapter: 2, manual: '舌头实操手册', variableId: 'v02-sensory-resolution', title: '舌头是练出来的' },
  { chapter: 3, manual: '品种实操手册', variableId: 'v03-variety', title: '品种是性格，不是命运' },
  { chapter: 4, manual: '风土实操手册', variableId: 'v04-terroir', title: '风土不是玄学，是四个变量' },
  { chapter: 5, manual: '年份实操手册', variableId: 'v05-vintage', title: '年份：天气写进瓶子的那一年' },
  { chapter: 6, manual: '温度实操手册', variableId: 'v06-temperature', title: '温度：同一瓶酒的三条命' },
  { chapter: 7, manual: '醒酒与杯型实操手册', variableId: 'v07-oxygen-time', title: '醒酒与杯型：给它空气，也给你时间' },
  { chapter: 8, manual: '储存实操手册', variableId: 'v08-storage', title: '储存：你家的衣柜不是酒窖' },
  { chapter: 9, manual: '盲品实操手册', variableId: 'v09-information', title: '盲品：先排除，再猜' },
  { chapter: 10, manual: '配餐实操手册', variableId: 'v10-acidity', title: '配餐：酸度是总开关' },
  { chapter: 11, manual: '买酒实操手册', variableId: 'v11-decision-context', title: '买酒：三套算法' },
  { chapter: 12, manual: '微醺实操手册', variableId: 'v12-person-dose', title: '微醺：把酒还给人' },
];

// ---------------------------------------------------------------------------
// AI Sommelier candidates (exported at build time by pipelines/sommelier/export.py)
// ---------------------------------------------------------------------------

export interface SommelierCandidate {
  id: string;
  name_zh: string | null;
  name_en: string | null;
  type: 'grape' | 'appellation';
  color: 'red' | 'white' | 'pink' | null;
  body: 'light' | 'medium' | 'full' | null;
  tannin: 'low' | 'medium' | 'high' | null;
  acidity: 'low' | 'medium' | 'high' | null;
  sweetness: string;
  food_pairings: string[];
  aroma: string[];
  signature_grapes: string[];
  styles: string[];
}

export function getSommelierCandidates(): SommelierCandidate[] {
  const data = readJson<{ grapes: SommelierCandidate[]; appellations: SommelierCandidate[] }>(
    'data/seed/sommelier-candidates.json',
    { grapes: [], appellations: [] },
  );
  return [...data.grapes, ...data.appellations];
}

// ---------------------------------------------------------------------------
// AI Sommelier advisory payload (exported at build time by
// pipelines/sommelier/advisor.py via pipelines/sommelier/export.py).
// Style-level serving, food-pairing principles, tasting framework, label
// checklist and grounded poetic lines — one source of truth shared with the
// AI Sommelier Skill.
// ---------------------------------------------------------------------------

export interface SommelierServingCode {
  /** Temperature range in °C. */
  t: [number, number];
  /** temp_note key */
  tc: string;
  /** glass key */
  g: string;
  /** decant key */
  d: string;
  /** after-opening key */
  s: string;
}

export interface SommelierPoetry {
  one_line: string;
  paragraph: string[];
  basis: string[];
}

export interface SommelierPairingPrinciple {
  label: string;
  wants: { body: string; tannin: string; acidity: string };
  why: string[];
  avoid: string;
  examples: string[];
}

export interface SommelierTastingField {
  key: string;
  label: string;
  options: string[];
}

export interface SommelierTastingSection {
  label: string;
  fields: SommelierTastingField[];
  note: string;
}

export interface SommelierLabelField {
  field: string;
  what: string;
  caution: string;
}

/** R28: one of the six AI Sommelier capability entries (exported by advisor.py). */
export interface SommelierCapability {
  id: string;
  label: string;
  summary: string;
  status: 'delivered' | 'planned';
  status_label: string;
  engine: 'rules' | 'local' | 'model' | string;
  engine_label: string;
  availability: string;
  modes: string[];
  features: string[];
  limits: string[];
}

export interface SommelierAdvice {
  version: number;
  generated_from: string;
  scope: string;
  serving_text: {
    glass: Record<string, string>;
    decant: Record<string, string>;
    after: Record<string, string>;
    temp_note: Record<string, string>;
  };
  serving: Record<string, SommelierServingCode>;
  poetry: Record<string, SommelierPoetry>;
  poetry_scope_note: string;
  serving_scope_note: string;
  pairing_principles: Record<string, SommelierPairingPrinciple>;
  tasting_framework: Record<string, SommelierTastingSection>;
  label_checklist: SommelierLabelField[];
  capabilities: SommelierCapability[];
  recommendation_explanation: RecommendationExplanationMeta;
}

const EMPTY_SOMMELIER_ADVICE: SommelierAdvice = {
  version: 0,
  generated_from: '',
  scope: '',
  serving_text: { glass: {}, decant: {}, after: {}, temp_note: {} },
  serving: {},
  poetry: {},
  poetry_scope_note: '',
  serving_scope_note: '',
  pairing_principles: {},
  tasting_framework: {},
  label_checklist: [],
  capabilities: [],
  recommendation_explanation: {
    dimensions: [],
    confidence: {
      formula: '',
      thresholds: { high: 0.8, medium: 0.65 },
      labels: {},
      disclosure: '',
    },
    data_sources: {
      grape: { label: '', path: '', fields: [] },
      appellation: { label: '', path: '', fields: [] },
    },
    status_labels: {},
    value_labels: {},
    food_labels: {},
    source_caveat: '',
    global_gaps: [],
  },
};

export function getSommelierAdvice(): SommelierAdvice {
  return readJson<SommelierAdvice>('data/seed/sommelier-advice.json', EMPTY_SOMMELIER_ADVICE);
}
