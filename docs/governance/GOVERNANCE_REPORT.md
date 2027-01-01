# uWine 数据治理报告

> 由 `scripts/governance_check.py` 从真实仓库数据生成；`--check` 在报告过期或存在治理错误时失败。
> Schema 版本登记见 `docs/governance/schema-registry.json`；本报告同时充当数据字典。

- 结果：✅ 通过
- Schema 登记：13 个 · 实例校验：{'sources': 65, 'content': 16, 'knowledge': 24, 'intel': 1023}
- 来源登记：65 个；种子/资料数据引用其中 16 个
- 功能矩阵：8 个模块 · 51 项功能 · 44 项 verified

## 1. Schema 版本登记

| Schema | 版本 | 状态 | 文件 | 消费者 |
|---|---|---|---|---|
| `source` | 1.0.0 | stable | `schemas/source.schema.json` | data/sources/registry.yaml（pipelines.cli validate） |
| `signal` | 1.0.0 | stable | `schemas/signal.schema.json` | data/examples/signal-example.json（pipelines.cli validate） |
| `evidence` | 1.0.0 | stable | `schemas/evidence.schema.json` | data/examples/evidence-example.json（pipelines.cli validate） |
| `price-observation` | 1.0.0 | stable | `schemas/price-observation.schema.json` | data/examples/price-observation-example.json（pipelines.cli validate） |
| `intelligence-item` | 1.0.0 | stable | `schemas/intelligence-item.schema.json` | data/intelligence/latest.json + daily（pipelines.cli validate） |
| `content` | 1.0.0 | stable | `schemas/content.schema.json` | data/content/*.json（pipelines.cli validate） |
| `knowledge-article` | 1.1.0 | stable | `schemas/knowledge-article.json` | data/seed/knowledge/*.json（scripts/governance_check.py） |
| `relations-registry` | 1.0.0 | stable | `schemas/relations.registry.json` | 关系类型词汇表 |
| `entity-base` | 1.0.0 | stable | `schemas/entities/entity-base.schema.json` | 实体 schema 公共约定（$defs） |
| `entity-intel` | 1.0.0 | stable | `schemas/entities/intel.schema.json` | 情报实体 |
| `entity-knowledge` | 1.0.0 | stable | `schemas/entities/knowledge.schema.json` | 知识实体 |
| `entity-market` | 1.0.0 | stable | `schemas/entities/market.schema.json` | 市场实体 |
| `entity-wine-graph` | 1.0.0 | stable | `schemas/entities/wine-graph.schema.json` | 酒类图谱实体 |

## 2. 数据字典（Schema 顶层字段）

### `source` v1.0.0

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `source_id` | string | 是 |  |
| `name` | string | 是 |  |
| `domain` | string | 是 |  |
| `type` | string |  |  |
| `authority_level` | string | 是 |  |
| `license_status` | string | 是 |  |
| `allowed_use` | array | 是 |  |
| `collection_method` | string | 是 |  |
| `update_frequency` | string | 是 |  |
| `registered_at` | string | 是 |  |
| `last_verified_at` | string | null |  | null means the source has not yet been independently verified. |
| `last_success_at` | string | null |  |  |
| `last_error` | string | null |  |  |
| `feed_url` | string |  | RSS/Atom endpoint used by automated daily collection. |
| `query_url` | string |  | Search-query feed URL (discovery sources only; items stay pending). |
| `notes` | string |  |  |

### `signal` v1.0.0

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `signal_id` | string | 是 |  |
| `signal_type` | string | 是 |  |
| `tier` | string | 是 | S1 information, S2 trend, S3 data anomaly (needs verification), S4 action opportunity (needs explicit evidence gate). |
| `title` | string | 是 |  |
| `status` | string | 是 |  |
| `importance` | string | 是 |  |
| `entities` | object |  |  |
| `event_time` | string | 是 |  |
| `published_at` | string | 是 |  |
| `sources` | array | 是 |  |
| `evidence` | array | 是 |  |
| `confidence` | object | 是 |  |
| `audiences` | object | 是 |  |
| `commercial_disclosure` | string | null |  |  |
| `risk_note` | string | null |  |  |
| `updated_at` | string | 是 |  |
| `corrections` | array |  |  |

### `evidence` v1.0.0

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `evidence_id` | string | 是 |  |
| `source_id` | string | 是 |  |
| `url` | string | null |  |  |
| `quote` | string |  | Short quote only; full-text copying is prohibited. |
| `fact` | string | 是 |  |
| `event_time` | string |  |  |
| `published_at` | string |  |  |
| `captured_at` | string |  |  |
| `verification_status` | string | 是 |  |
| `reviewer` | string | null |  |  |
| `notes` | string |  |  |

### `price-observation` v1.0.0

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `observation_id` | string | 是 |  |
| `wine_id` | string | 是 |  |
| `vintage_id` | string | 是 |  |
| `merchant_id` | string | 是 |  |
| `market` | string | 是 |  |
| `price` | number | 是 |  |
| `currency` | string | 是 |  |
| `bottle_size_ml` | integer | 是 |  |
| `tax_included` | boolean | 是 |  |
| `shipping_included` | boolean | 是 |  |
| `offer_type` | string | 是 |  |
| `observed_at` | string | 是 |  |
| `source_id` | string | 是 |  |
| `availability` | string | 是 |  |
| `verification_status` | string | 是 |  |
| `notes` | string |  |  |

### `intelligence-item` v1.0.0

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `item_id` | string | 是 |  |
| `content_hash` | string | 是 |  |
| `source_id` | string | 是 |  |
| `publisher` | string | 是 |  |
| `title` | string | 是 |  |
| `title_zh` | string |  | Chinese title (machine translation for non-Chinese sources; equals title for Chinese sources). |
| `summary_zh` | string |  | Template Chinese summary from translated title/excerpt + metadata. Extractive only. |
| `excerpt_zh` | string |  | Chinese translation of feed-provided excerpt, when available. |
| `summary_excerpt` | string |  |  |
| `url` | string | 是 |  |
| `canonical_url` | string | 是 |  |
| `published_at` | string | null |  |  |
| `captured_at` | string | 是 |  |
| `event_at` | string | null |  | When the reported event actually occurred, when the source text states it explicitly. Null whenever no explicit date is present — never inferred from published_at or captured_at, which is what made old articles read as new events. |
| `event_at_confidence` | string | null |  | Provenance of event_at. 'high' = explicit date in source text (event_at populated). 'window:*' = relative reference such as "this week's", giving a recency window but no timestamp, so event_at stays null. 'seasonal-only' = seasonal keyword with no date, also null. Both non-high values are triage hints, never facts. |
| `language` | string | 是 |  |
| `entities` | array |  |  |
| `status` | string | 是 |  |
| `tier` | string | 是 |  |
| `sample` | boolean | 是 |  |

### `content` v1.0.0

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `id` | string | 是 |  |
| `slug` | string | 是 |  |
| `content_type` | string | 是 |  |
| `title` | string | 是 |  |
| `language` | string | 是 |  |
| `category` | string | 是 | Topic taxonomy label; controlled vocabulary lives in the content standard doc, not locked in schema yet. |
| `summary` | string | 是 |  |
| `published_at` | string | 是 |  |
| `updated_at` | string | 是 |  |
| `author` | string | 是 |  |
| `source_type` | string | 是 |  |
| `quality_grade` | string | 是 |  |
| `verification_notes` | string |  | Required in practice for grade B (uncertainty disclosure); schema keeps it optional so C/D/E drafts can omit it. |
| `license_status` | string | 是 |  |
| `claim_type` | string |  |  |
| `commercial_disclosure` | string | null |  |  |
| `event_time` | string |  |  |
| `publisher` | string |  | Research institution / publisher, required for research. |
| `citations` | array |  | Source URIs, required (minItems 1) for research. |
| `sources` | array |  |  |
| `taster` | string |  |  |
| `tasted_at` | string |  |  |
| `dish` | string |  | Dish name for pairing-guide until a food entity type exists. |
| `related_regions` | array |  |  |
| `related_grapes` | array |  |  |
| `related_wineries` | array |  |  |
| `related_wines` | array |  |  |
| `related_topics` | array |  |  |
| `related_variables` | array |  |  |

### `knowledge-article` v1.1.0

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `id` | string | 是 | 唯一标识符（VT=风土, WM=酿造, GV=品种, HS=历史, RG=产区, TS=品鉴） |
| `category` | string | 是 | 所属知识域 |
| `subcategory` | string |  | 子分类（如 soil, climate, fermentation） |
| `chapter` | string |  | 章节编号（如 02.05） |
| `title_zh` | string | 是 | 中文标题 |
| `title_en` | string | 是 | 英文标题 |
| `summary` | string | 是 | 内容摘要（1-2句话） |
| `body` | string | 是 | 正文内容（Markdown 格式） |
| `key_concepts` | array |  | 核心术语与定义 |
| `scientific_principles` | array |  | 科学原理要点 |
| `diagrams` | array |  | 配图与图表 |
| `cases` | array |  | 典型案例（产区/酒庄） |
| `data_points` | array |  | 关键数据指标（带来源） |
| `common_misconceptions` | array |  | 常见误区与纠正 |
| `related_entities` | array |  | 关联实体（品种、产区、变量等） |
| `framework_variables` | array |  | 关联的 12 Variables ID |
| `references` | array | 是 | 参考文献（至少1条） |
| `review_status` | string | 是 | 审核状态：basic=基础知识, research=专业研究, case_study=案例分析, pending_verification=待核验 |
| `license` | string |  | 内容许可 |
| `created_at` | string |  |  |
| `updated_at` | string | 是 |  |
| `author` | string |  | 作者/编辑 |
| `reading_time_minutes` | integer |  | 预计阅读时间（分钟） |

### `relations-registry` v1.0.0

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|

### `entity-base` v1.0.0

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|

### `entity-intel` v1.0.0

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `entity_type` | string | 是 |  |
| `id` | string | 是 |  |
| `signal_id` | string |  |  |
| `event_type` | string |  |  |
| `event_time` | string |  |  |
| `published_at` | string |  |  |
| `audience` | string |  |  |
| `insight` | string |  |  |
| `action` | string |  |  |
| `risk_note` | string |  |  |
| `entity_ids` | array |  |  |
| `source_ids` | array |  |  |

### `entity-knowledge` v1.0.0

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `entity_type` | string | 是 |  |
| `id` | string | 是 |  |
| `wine_id` | string |  |  |
| `vintage_id` | string |  |  |
| `actor` | string |  | Contributor, critic or organization; no private personal data. |
| `variable_scores` | object |  | Structured 12-Variables observations. Keys must be variable IDs from data/curated/variables.json. |
| `narrative` | string |  | No health benefit, no price claim, no brand ranking. |
| `event_time` | string |  |  |
| `verification_status` | string | 是 |  |
| `source_ids` | array | 是 |  |
| `license_status` | string |  |  |
| `updated_at` | string |  |  |

### `entity-market` v1.0.0

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `entity_type` | string | 是 |  |
| `id` | string | 是 |  |
| `name` | string |  |  |
| `market` | string |  | Country or region where the offer is visible. |
| `channel` | string |  |  |
| `wine_id` | string |  |  |
| `vintage_id` | string |  |  |
| `in_stock` | boolean |  |  |
| `observed_at` | string |  |  |
| `source_ids` | array |  |  |
| `verification_status` | string | 是 |  |
| `notes` | string |  |  |

### `entity-wine-graph` v1.0.0

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `entity_type` | string | 是 |  |
| `id` | string | 是 |  |
| `name` | object | 是 |  |
| `parent_ids` | array |  | Hierarchical parent entity IDs (e.g. appellation → region → country). |
| `related_ids` | array |  |  |
| `attributes` | object |  | Typed facts. Numeric values must be accompanied by a source and a time point. |
| `verification_status` | string | 是 |  |
| `source_ids` | array | 是 |  |
| `license_status` | string |  |  |
| `updated_at` | string |  |  |
| `notes` | string |  |  |

## 3. 来源与许可登记

| source_id | 名称 | 类型 | 权威等级 | 许可状态 | 允许用途 |
|---|---|---|---|---|---|
| `src-oiv` | International Organisation of Vine and Wine (OIV) | official_body | A | restricted | fact, summary, link |
| `src-dwwa` | Decanter World Wine Awards (official results) | award_organizer | A | restricted | fact, summary, link |
| `src-decanter` | Decanter | professional_media | B | restricted | summary, link |
| `src-wine-spectator` | Wine Spectator | professional_media | B | restricted | summary, link |
| `src-wine-searcher` | Wine-Searcher | commercial_service | B | restricted | price_observation, summary, link |
| `src-ningxia-official` | Helan Mountain East Foothills wine region authority (official site TBD) | appellation_authority | pending | pending | fact, summary, link |
| `src-wikidata` | Wikidata (icon/place coordinates via Wikipedia API) | unknown | B | open | fact, link |
| `src-wikipedia` | Wikipedia (article titles/links only) | unknown | B | licensed | link, summary |
| `src-winefolly` | Wine Folly | professional_media | B | restricted | summary, link |
| `src-jancis-robinson` | Jancis Robinson | professional_media | B | restricted | summary, link |
| `src-google-news-ningxia` | Google News — 宁夏葡萄酒 (discovery) | social | C | restricted | link |
| `src-google-news-china-wine` | Google News — 中国葡萄酒 (discovery) | social | C | restricted | link |
| `src-synthetic-sample` | Synthetic sample source (local only) | unknown | C | open | fact |
| `src-user-docs` | User-provided industry documents (importer/brand materials) | commercial_service | C | restricted | fact, summary |
| `src-los-vascos-official` | 巴斯克酒庄（DBR Lafite 官方站） | commercial_service | B | restricted | fact, summary, link |
| `src-allegrini-official` | Allegrini（官方站） | commercial_service | B | restricted | fact, summary, link |
| `src-biondisanti-official` | Biondi Santi（官方站） | commercial_service | B | restricted | fact, summary, link |
| `src-poggione-official` | Tenuta Il Poggione（官方站） | commercial_service | B | restricted | fact, summary, link |
| `src-bruno-rocca-official` | Bruno Rocca（官方站） | commercial_service | B | restricted | fact, summary, link |
| `src-masi-official` | Masi（官方站） | commercial_service | B | restricted | fact, summary, link |
| `src-banfi-official` | Banfi（官方站） | commercial_service | B | restricted | fact, summary, link |
| `src-ceretto-official` | Ceretto（官方站） | commercial_service | B | restricted | fact, summary, link |
| `src-emilio-moro-official` | Emilio Moro（官方站） | commercial_service | B | restricted | fact, summary, link |
| `src-zenato-official` | Zenato（官方站） | commercial_service | B | restricted | fact, summary, link |
| `src-mas-doix-official` | Mas Doix（官方站） | commercial_service | B | restricted | fact, summary, link |
| `src-wikipedia-de` | Wikipedia (Deutsch) | unknown | B | licensed | link, summary |
| `src-wikipedia-ca` | Wikipedia (Català) | unknown | B | licensed | link, summary |
| `src-wine-enthusiast` | Wine Enthusiast | professional_media | B | restricted | summary, link |
| `src-winemag` | Wine Magazine (US) | professional_media | B | restricted | summary, link |
| `src-just-drinks` | Just Drinks | professional_media | B | restricted | summary, link |
| `src-winemag-italy` | WineMag Italia | professional_media | B | restricted | summary, link |
| `src-wine-australia` | Wine Australia | official_body | A | restricted | summary, link |
| `src-tim-atkin` | Tim Atkin MW | expert | B | restricted | summary, link |
| `src-wine-anorak` | The Wine Anorak | expert | B | restricted | summary, link |
| `src-wine-pilot` | Wine Pilot | professional_media | B | restricted | summary, link |
| `src-gnews-france-wine` | Google News — france wine (discovery) | social | C | restricted | summary, link |
| `src-gnews-bordeaux` | Google News — bordeaux (discovery) | social | C | restricted | summary, link |
| `src-gnews-burgundy` | Google News — burgundy (discovery) | social | C | restricted | summary, link |
| `src-gnews-italy-wine` | Google News — italy wine (discovery) | social | C | restricted | summary, link |
| `src-gnews-spain-wine` | Google News — spain wine (discovery) | social | C | restricted | summary, link |
| `src-gnews-portugal-wine` | Google News — portugal wine (discovery) | social | C | restricted | summary, link |
| `src-gnews-germany-wine` | Google News — germany wine (discovery) | social | C | restricted | summary, link |
| `src-gnews-us-wine` | Google News — us wine (discovery) | social | C | restricted | summary, link |
| `src-gnews-napa` | Google News — napa (discovery) | social | C | restricted | summary, link |
| `src-gnews-argentina-wine` | Google News — argentina wine (discovery) | social | C | restricted | summary, link |
| `src-gnews-chile-wine` | Google News — chile wine (discovery) | social | C | restricted | summary, link |
| `src-gnews-australia-wine` | Google News — australia wine (discovery) | social | C | restricted | summary, link |
| `src-gnews-nz-wine` | Google News — nz wine (discovery) | social | C | restricted | summary, link |
| `src-gnews-southafrica-wine` | Google News — southafrica wine (discovery) | social | C | restricted | summary, link |
| `src-gnews-japan-wine` | Google News — japan wine (discovery) | social | C | restricted | summary, link |
| `src-gnews-wine-market` | Google News — wine market (discovery) | social | C | restricted | summary, link |
| `src-gnews-wine-export` | Google News — wine export (discovery) | social | C | restricted | summary, link |
| `src-gnews-wine-harvest` | Google News — wine harvest (discovery) | social | C | restricted | summary, link |
| `src-gnews-wine-climate` | Google News — wine climate (discovery) | social | C | restricted | summary, link |
| `src-gnews-wine-awards` | Google News — wine awards (discovery) | social | C | restricted | summary, link |
| `src-gnews-champagne` | Google News — champagne (discovery) | social | C | restricted | summary, link |
| `src-gnews-natural-wine` | Google News — natural wine (discovery) | social | C | restricted | summary, link |
| `src-gnews-wine-tech` | Google News — wine tech (discovery) | social | C | restricted | summary, link |
| `src-gnews-wine-es` | Google News — wine es (discovery) | social | C | restricted | summary, link |
| `src-gnews-wine-pt` | Google News — wine pt (discovery) | social | C | restricted | summary, link |
| `src-gnews-cn-wine` | Google News — cn wine (中文发现源) | social | C | restricted | summary, link |
| `src-gnews-cn-ningxia` | Google News — cn ningxia (中文发现源) | social | C | restricted | summary, link |
| `src-gnews-cn-xinjiang` | Google News — cn xinjiang (中文发现源) | social | C | restricted | summary, link |
| `src-gnews-cn-wine-market` | Google News — cn wine market (中文发现源) | social | C | restricted | summary, link |
| `src-gnews-cn-winery` | Google News — cn winery (中文发现源) | social | C | restricted | summary, link |

许可状态取值：open / restricted / licensed / pending；允许用途取值：fact / summary / link / price_observation。

## 4. 事实-推断分层

| 指标 | 数量 |
|---|---:|
| `datapoint_cited` | 74 |
| `datapoint_institution` | 16 |
| `datapoint_unverified` | 6 |
| `entities_with_centroid` | 401 |
| `entity_pending` | 181 |
| `entity_verified` | 220 |
| `manual_approx_centroid` | 184 |
| `verified_but_approx_centroid` | 55 |

- `verified` 实体必须有 `source_ids`；坐标必须声明 `centroid_source`，`manual-approx` 前缀即近似坐标（Atlas 页对含 caveat 字段降级展示）。
- 知识数据点必须声明 `provenance`（cited / institution / unverified），UI 对非 cited 值显示来源等级标签。
- 许可状态与核验状态正交：许可受限不等于已核验，核验通过也不改变使用许可。
- 私有联系方式（邮箱 / 电话 / 微信）不得进入公开数据；命中即失败。

## 5. 功能矩阵诚实标注

| 指标 | 数量 |
|---|---:|
| 模块 | 8 |
| 功能 | 51 |
| verified=true | 44 |

| 状态 | 数量 |
|---|---:|
| `completed` | 41 |
| `in-progress` | 2 |
| `local-rules-only` | 3 |
| `not-configured` | 1 |
| `not-planned` | 2 |
| `planned` | 2 |

- 规则：`verified=true` 只允许出现在 `completed` / `local-rules-only`；`planned` 必须 `verified=false` 且有 next_steps；`broken`/`deprecated` 必须写 limitations。
- 生成物 `feature-status.generated.ts` 由 `scripts/generate_feature_status.py --check` 在 CI 验证是否为最新。

## 6. 问题清单

无。所有 Schema、实例、来源许可与分层规则均通过。
