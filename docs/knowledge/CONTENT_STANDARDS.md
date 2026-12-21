# uWine 知识内容标准（2026-12-20 · R24 修订）

> 本文件是内容准入的唯一权威。任何新增/修改知识内容的 PR 必须对照本文自检。
> 与 AGENTS.md G0–G7 闸门同源；冲突时以更严格者为准。
> 2026-12-20 修订：补齐 10 大知识域地图、统一文章模型、专家内容质量检查清单，
> 并把全部计数改为当日实测值。

## 1. 10 大知识域（V1.0 评估框架）

「学葡萄酒」不是文章堆砌。每个知识域在页面上必须标注**真实覆盖计数**与
**开放状态**；没有系统文章/课程的域只展示已经存在的工具与入口，并写明规划中，
不得创建空壳文章凑数。

| # | 知识域 | English | 当前入口 | 实测覆盖（2026-12-20） | 状态 |
|---|--------|---------|----------|------------------------|------|
| 01 | 葡萄酒基础 | Wine Fundamentals | `framework/` | 12 变量 · 12 本实操手册模块 | 已开放 |
| 02 | 葡萄品种 | Grape Varieties | `knowledge/grapes/` | 108 个品种档案 | 已开放 |
| 03 | 葡萄栽培与风土 | Viticulture & Terroir | `knowledge/viticulture/` | 12 章（VT-001–VT-012） | 已开放 |
| 04 | 酿造工艺 | Winemaking | `knowledge/winemaking/` | 12 章（WM-001–WM-012） | 已开放 |
| 05 | 世界产区 | Wine Regions | `atlas/` | 26 国 · 122 大区 · 132 法定产区 · 59 酒庄 | 已开放 |
| 06 | 葡萄酒历史 | Wine History | `knowledge/history/` | 17 个历史事件（世界线 + 中国线） | 已开放 |
| 07 | 品鉴与感官科学 | Tasting & Sensory Science | `discovery/` | 12 变量 + 本地品鉴实验室（localStorage） | 部分开放：系统文章规划中 |
| 08 | 侍酒与服务 | Wine Service | `sommelier/` | 侍酒/杯型/醒酒规则引擎 | 部分开放：系统文章规划中 |
| 09 | 餐酒搭配 | Food Pairing | `sommelier/` | 可解释配餐引擎 + 品种配餐字段 | 部分开放：系统文章规划中 |
| 10 | 酒业与商业 | Wine Business | `radar/` · `business/` | Wine Radar 每日情报 + 产业合作边界 | 部分开放：系统课程/市场报告规划中 |

**状态口径**：

- `已开放`：该域已有可核验的正文、档案或工具，入口可达。
- `部分开放`：规则引擎、地图、情报或本地工具已可用，但系统文章/课程仍在规划中。
- 规划中的功能是否上线以产品阶段为准；页面不得把规划中写成已交付。

**方法论脊柱**：12 Variables 框架（`framework/`）是全部知识域共用的描述语言，
文章通过 `framework_variables` 字段挂接对应变量；品种、产区、历史等实体通过
`related_entities` 与文章互链。

## 2. 事实分级（证据 tiers A–F）

| Tier | 定义 | 示例 | 呈现规则 |
|------|------|------|----------|
| **A** | 一手官方源 | OIV 决议原文、酒庄官网年份报告、VIVC 目录记录 | 可直接陈述 |
| **B** | 权威交叉核验 | Wikipedia + VIVC 双源一致（`verification_evidence` 记录日期） | 可陈述，标注「已交叉核验」 |
| **C** | 单一可靠源 | 仅 Wikipedia、仅行业协会 | 可陈述，标注来源 |
| **D** | 行业共识但无一手源 | 「波尔多左翼以赤霞珠为主」类通识 | 可陈述为风格概括，不绝对化 |
| **E** | 待核验 | 采集线索、未交叉数据 | **必须**标 `pending`，不得作为事实陈述 |
| **F** | 推测/模型输出 | AI 生成内容、OCR 未确认字段 | **永不**以事实呈现；只可显示为「推测」并明示 |

**硬规则**：E/F 级内容出现在页面时必须带可见标注；JSON-LD 与搜索索引
不得将 E/F 内容提升为断言。

**来源冲突**：两个口径不一致时并列呈现并注明各自来源，不擅自裁决。

## 3. 统一文章模型（`data/seed/knowledge/*.json`）

专业知识文章（当前 24 篇：VT-001–VT-012 栽培与风土，WM-001–WM-012 酿造工艺）
共用同一数据结构，由 `apps/site/src/lib/data.ts` 的 `KnowledgeArticleData` 读取，
页面模板 `apps/site/src/pages/knowledge/[id].astro` 渲染。新增域文章沿用该模型，
不另起炉灶。

### 3.1 必填字段

| 字段 | 类型 | 规则 |
|------|------|------|
| `id` | string | `VT-###`（viticulture）或 `WM-###`（winemaking）；全局唯一 |
| `category` | `viticulture` / `winemaking` | 与 id 前缀一致 |
| `chapter` | string | 模块内章节号，两位字符串（如 `03`） |
| `title_zh` / `title_en` | string | 中英文标题；中文名为锁定名称 |
| `summary` | string | 一句话摘要，用于 meta description 与列表 |
| `body` | markdown | 正文；至少 3 个 `##` 二级小节 |
| `key_concepts` | array | ≥1 条，含 `term_zh` + `definition` |
| `scientific_principles` | string[] | 3 条以内要点，页首展示 |
| `data_points` | array | ≥3 条，每条含 `metric` / `value` / `source` / `provenance`（`cited` / `institution` / `unverified`） |
| `common_misconceptions` | array | 每条含 `misconception` + `correction` |
| `related_entities` | array | ≥1 条；格式 `{type, id, relation?, relation_zh?}` |
| `references` | array | ≥1 条，含 `source`；有 URL 时保留原始出处 |
| `review_status` | enum | `basic` / `research` / `case_study` / `pending_verification` |
| `updated_at` | string | `YYYY-MM-DD` |

### 3.2 可选字段

- `framework_variables`: string[]，必须全部命中 `data/curated/variables.json` 的 12 个变量 id；
  页面以「关联 12 变量」芯片展示，链接到 `framework/#v-<id>`。
- `diagrams`: 结构图占位/成品；`status: planned` 不得伪装成已完成图。
- `reading_time_minutes`、`subcategory`。

### 3.3 关联实体解析规则

`related_entities[].type` 允许集合与目标路由：

| type | 目标 | 解析数据源 |
|------|------|-----------|
| `article` | `knowledge/<id.toLowerCase()>/` | knowledge seed |
| `variable` | `framework/#v-<id>` | variables.json |
| `module` | `knowledge/<id>/` | viticulture / winemaking 模块页 |
| `grape` | `knowledge/grapes/<id>/` | grapes*.json |
| `region` / `appellation` | `atlas/<id>/`；`country` → `atlas/#country-<id>` | regions/appellations seed |
| `winery` | `atlas/<id>/` | wineries*.json |
| `library` | `knowledge/library/<id>/` | data/content/*.json |

**硬规则**：

- 每个 id 必须能在对应种子数据中解析；解析失败的条目由模板静默丢弃，并由测试拦截。
- `article` 类型的关联必须写 `relation_zh`，向读者说明为什么相关（前提/对照/案例等）；
  机器关系键（如 `applies_biology_of`）不作为读者文案。
- 正文中重复出现的 `## 常见误区与科学纠正` / `## 关联知识` / `## 参考资料`
  由模板剥离，统一用 `common_misconceptions` / `related_entities` / `references`
  结构化渲染；正文保留这些小节以保证历史内容可读，但不得成为唯一来源。

### 3.4 正文写法

1. 首段是一句话定义（GEO 友好）。
2. 每个数据点带 `source`；无来源的观察只能用「通常/往往」风格概括，不冒充定论。
3. 术语使用锁定中文名词表（品鉴术语锁同源，见 `discovery/` 与 `knowledge/`）。
4. 图片必须来自 `images.json` 授权条目，逐图署名；未授权图片不得引用外链。

## 4. 品种档案标准（当前 108 个，来源 grapes*.json）

每个品种条目必须包含：

1. **锁定中文名** + 学名英文名（`zh` / `en` 字段，不可变）
2. `verification_status: verified` + `verification_evidence`
   （格式：「已对照维基百科条目交叉核验（YYYY-MM-DD）」）
3. VIVC 记录（如有）：`vivc.prime_name` + `vivc.number` + URL
4. 深度字段（`grapes-deep.json` / 配餐扩展）不得写入未经来源支撑的数值；
   评分字段只作结构化描述，不是品质打分
5. 产区引用必须指向 seed 中真实存在的 region/appellation id

**禁止**：编造起源年份、编造亲本、编造获奖记录。缺数据就写「待核验」。

**档案缺口口径（R26 · 与 `pipelines/grape_coverage.py` 同源）**：

- 颜色字段须 108/108 填写（红 51 / 白 54 / 粉 3）；粉皮品种按 VIVC 记录标注并说明酿造风格。
- 酸度 / 单宁 / 酒体只在来源**明确陈述等级**时写入；来源为比较级、条件句或二选一表述时保持空缺，由侍酒规则引擎按中性默认处理，不在档案中强行定级。
- 香气描述为空数组即「来源未载」，详情页、探索器与对比矩阵显示「来源未载（缺口）」，不得用留白或 `—` 伪装成数据。
- 深层感官雷达只在存在数值记录时绘制；无记录时显示虚线缺口占位，不生成假数值。
- 覆盖率与逐文件缺口见 `docs/knowledge/GRAPE_PROFILE_COVERAGE.md`（由 `python3 pipelines/grape_coverage.py --write` 生成，`--check` 门禁校验）。

## 5. 产区/法定产区标准（26 国 · 122 大区 · 132 法定产区）

- 结构继承规则：法定产区的酒体/颜色等结构特征**只从已验证的签名品种继承**。
  签名品种不在 seed 中 → 字段保持 null，评分中性。**不得**凭产区名猜测结构。
- 坐标必须有 Wikidata/Wikipedia 证据（`scripts/verify_regions.py`），
  未匹配者留 pending 并注明原因。
- 酒庄档案：坐标与档案可能为人工近似（`centroid_source` 记录），
  `verification` 字段未完成前必须显示待核验状态。
- 价格带、评分区间：**一律不写**。平台不做酒款定价背书。
- **Atlas 统一档案模板（R27）**：产区 / 法定产区 / 国家 / 酒庄详情页统一展示七字段
  `geo / climate / soil / grapes / wineries / sources / precision`（地理坐标、气候、土壤、
  主要品种、酒庄、数据来源、精度与核验），每字段状态三选一：`已载` / `含待核` / `缺口`。
  - 原文自带「待核 / 待补 / 未列明 / 示意 / 非官方」等限定词的字段显示「含待核」，不得
    升级为已证实；缺失字段显示「来源未载（缺口）」，不做推断补齐。
  - 国家页不编造国家级风土：只聚合下属大区/法定产区品种（标注「非国家级完整品种清单」）
    与下属酒庄（`酒庄收录：暂无（缺口）`）；国家层面四维风土仅作概览，缺失即缺口。
  - 酒庄未载品种/气候/土壤时保持缺口；`verification_status: pending` 显示「待复核」。
  - 数据来源展示登记表名称，不在页面可见文本输出 `src-…` 内部编号。
  - 地图回退：地图引擎加载失败或超时（12 秒）自动切换纯列表（全部实体可按国家分组
    浏览与跳转），重试按钮在离线时提示恢复联网；禁止死链与 `href="#"`。
  - 覆盖度总表由 `buildAtlasCoverage()` 实时统计（339 实体：122 产区 · 132 法定产区 ·
    26 国家 · 59 酒庄），禁止手填计数。

## 6. 资料库条目标准（`data/content/*.json` + `<id>.body.md`）

- 元数据必须通过 `schemas/content.schema.json`；正文放同名 `.body.md` 侧车文件。
- 必填：`id`、`slug`、`content_type`、`title`、`language`（`zh-CN` / `en` / `bilingual`）、
  `category`（`skills` / `regions` / `study` / `reference` / `sustainability` 等）、
  `summary`、`source_type`、`quality_grade`（A–E）、`license_status`、`citations`。
- 参考书条目只做书目著录与结构摘要，不转载版权正文；WSET 页面只发布归纳结构。
- OCR 资料保留识别噪声说明，无法核验处标「待核」。
- 不得包含价格表、商业促销文案、私人联系方式；机构邮箱脱敏为 `[联系方式从略]`。
- 资料库首页按数据中的分类动态分组（新增分类不需要改页面代码），并展示
  `related_variables` 与 `related_topics` 便于发现。

## 7. 专家内容质量检查清单（合入前逐项自检）

**事实与证据**

- [ ] 每个事实性数字有来源；A/B/C 级可陈述，D 级用「通常/往往」限定，E/F 级带 pending/推测标注
- [ ] 没有编造的年份、亲本、奖项、评分、价格、专家言论或品鉴结论
- [ ] 两个来源冲突时并列呈现，未擅自裁决
- [ ] `data_points` 的 `source` 能在 `references` 或站点来源清单中找到对应

**结构与模型**

- [ ] `id` / `category` / `chapter` 对应正确，必填字段齐全
- [ ] 正文 ≥3 个 `##` 小节，首段为定义句；`data_points` ≥3 且带 provenance
- [ ] `review_status` 与内容成熟度一致；未达标准用 `pending_verification`，并在页面可见
- [ ] 缺失字段显式标注「来源未载（缺口）」，不推断品种结构等级或感官数值
- [ ] 知识域模块页的原理/案例只从既有文章字段派生（`scientific_principles`、正文小节），不手写无来源结论
- [ ] 没有把规划中的图表/文章/功能写成已交付

**术语与关联**

- [ ] 术语使用锁定中文写法（单宁=触感、酸度=骨架、风土=四变量等）
- [ ] `framework_variables` 全部命中 12 变量 id
- [ ] `related_entities` 的 id 全部可解析；文章间关联带 `relation_zh`
- [ ] 关联链接可达（构建后断链检查为 0）

**来源、版权与隐私**

- [ ] 仅引用公开或授权资料；无价格表/促销册/私人联系方式/机构邮箱原文
- [ ] 图片来自授权条目并署名；未用未授权外链图片
- [ ] 引文为短引用或事实摘要，保留出处链接

**状态诚实**

- [ ] 页面文案与数据计数一致；静态站点构建不依赖未配置的后端/模型 API
- [ ] 规划中功能标注「规划中」，未配置 AI 能力明确显示未配置

## 8. 学习路径（三条，均已上线）

知识首页（`knowledge/`）展示三条只指向真实页面的路径，不再使用占位文案：

1. **入门 · 先建立坐标系**（约 60 分钟）：12 变量 → 品种档案 → 品鉴实验室
2. **系统进阶 · 从原料到产区**（12 章 + 12 章）：栽培与风土 → 酿造工艺 → 世界产区地图 → 葡萄酒历史
3. **生活应用 · 从选酒到产业**：侍酒与服务（AI 侍酒师）→ 餐酒搭配 → 行业情报 → 资料库

新增路径前必须确认每一步指向的页面已存在且非空壳；不编造学习路径来凑页面丰富度。

## 9. 内容质量报告口径

站点当前不发布「全站内容质量评分」报告；可验证的质量口径由自动化测试承担：

- `tests/test_knowledge.py`：文章结构、数据点 provenance、关联完整性、深度门槛
- `tests/test_knowledge_domains.py`（R24 新增）：10 大知识域、关联实体解析、资料库分类覆盖、
  文章模型与关联链接锚点
- `tests/test_content_depth.py`（R26 新增）：108 品种颜色/结构/香气覆盖计数、歧义来源保持
  空缺、覆盖率报告同步、栽培/酿造模块页原理与案例派生及锚点可达
- `tests/test_atlas.py`（R27 新增）：339 实体计数与唯一性、全实体制图坐标、132 法定产区
  四维风土覆盖、国家不编造风土、七字段模板与三态、地图 `base`/回退/12s 看门狗、
  339 详情页七字段与覆盖度总表（构建后校验）
- `tests/test_accessibility.py`：浅色/深色对比度与焦点可达性

如后续生成 `CONTENT_QUALITY_REPORT`，必须从 seed 实测统计生成，不得手填估算值。

## 10. 验证方式

本文计数（108 品种、24 篇知识文章、26 国/122 大区/132 法定产区/59 酒庄、
17 个历史事件、16 条资料库条目）来自 2026-12-20 对 `data/seed/*.json`
与 `data/content/*.json` 的脚本实测；R26 复核品种档案覆盖：颜色 108/108、
结构等级至少一项 69/108（酸度 62 · 单宁 55 · 酒体 52）、香气 74/108、
VIVC 记录 72/108，栽培与酿造 24 篇文章共 144 条原理 / 127 条参考资料。
`knowledge/` 首页的计数在构建时由 `apps/site/src/lib/data.ts` 的 getter 实时生成，
不在模板中硬编码。

R27 复核 Atlas 档案：339 实体（122 产区 · 132 法定产区 · 26 国家 · 59 酒庄）全部有中心点；
坐标已核验 157/339（产区中心点），其余 182 待复核；产区和法定产区 254 个全部具备四维风土
字符串（其中含「待核」等限定语者按「含待核」呈现）；国家 26 个无国家级风土（缺口），
59 酒庄档案全部 `pending` 且无风土字段。
