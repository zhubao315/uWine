# uWine 内容分类与数据规范（Round 02 · 2026-12-15）

> 状态：**规范冻结草案，数据迁移未执行**。本文是视觉升级八轮中的第 02 轮交付（内容架构 + 模板标准 + 关联规范 + 90 天规划输入）。
> 依据：`docs/audit/13-全站内容审计增补-2026-12-15视觉升级轮.md`（F1–F10）、`docs/audit/04-知识图谱与数据模型设计.md`、`schemas/` 既有契约。
> 原则：既有 Schema（entity-base / wine-graph / knowledge / intel / market / signal / source / evidence）不推翻；本轮只补 Content 层、拆分 verified 语义、登记关联关系。**未获真实来源的实体不新建，计数不为验收手段。**

## 1. 三层模型（禁止混层）

| 层 | 对象 | 存储 | 示例 |
|---|---|---|---|
| 实体层 Entity | 图谱节点：country/region/appellation/vineyard/winery/producer/person/wine/vintage/grape/bottle（既有 wine-graph 枚举） | `data/seed/*.json`、`data/curated/*.json` | region-bordeaux |
| 内容层 Content | 可发布的编辑内容：文章、新闻、研究、品鉴记录、配餐指南 | 新目录 `data/content/`（本轮只定 Schema，不建数据） | content-…（Schema：`schemas/content.schema.json`） |
| 情报层 Signal | Radar 信号与证据链（既有 signal/source/evidence Schema） | `data/candidates/`、`data/examples/` | sig-example-001 |

实体页由实体数据渲染（不是 ContentItem）；Content 通过 `related_*` 引用实体 ID；Signal 通过 `entities` 引用实体。任何层不得用另一层的 ID 冒充（如不得用内嵌品种名冒充 grape 实体——审计 F8）。

**待补实体类型（本规范登记、存量为 0）**：`food`（菜品）、`pairing` 以 Content 类型 `pairing-guide` 表达不单独建实体；`grape`、`wine`、`vintage` 已在 wine-graph 枚举内，建数据前必须先有真实来源（见 §7 迁移门）。

## 2. 内容分类（content_type 枚举，7 类）

| 类型 | 回答的问题 | 必备条件（Schema allOf） | 默认最高可达级* |
|---|---|---|---|
| `guide` | 我怎样理解/学会？ | 通用字段 | B（手册正文须授权后另行扩写） |
| `news` | 刚刚发生了什么？ | `event_time` + `sources`（≥1，含 url） | B（官方源可至 A） |
| `research` | 行业正在发生什么变化？ | `publisher`（研究机构）+ `citations`（≥1 URI） | A（机构官方发布） |
| `analysis` | 证据支持什么判断？ | `claim_type` | B；`claim_type=sponsored` 须 `commercial_disclosure` |
| `opinion` | 作者观点是什么？ | `claim_type`（不得为 fact） | B（观点类不给 A） |
| `tasting-record` | 这瓶酒实际如何？ | `taster` + `tasted_at` + `related_wines`（≥1） | B（多人复核后可至 A 由复核人认定） |
| `pairing-guide` | 与这道菜搭什么？ | `dish` + 建议 `related_wines`/风格说明 | B |

\* 最高可达级为 §3 等级门的上限（cap），不是自动授予；实际等级由核验人填写且必须 ≤ cap。

`claim_type` 五值（与审计 §2 的事实/评价/观点/AI/赞助五分一一对应）：`fact`｜`expert_quote`｜`author_opinion`｜`ai_analysis`｜`sponsored`。AI 生成分析必须标 `ai_analysis`，禁止冒充 `fact`。

## 3. 质量等级门（A–E，发布门，与 Signal S1–S4 分轴）

| 级 | 定义 | 处置 |
|---|---|---|
| A | 官方或可靠原始资料，核验完整 | 可发布 |
| B | 专业资料充分，少量不确定性 | 标 `verification_notes` 说明后发布 |
| C | 有价值但需专业复核 | 暂不公开 |
| D | 来源薄弱、重复或明显过时 | 重写或淘汰 |
| E | 错误、侵权或无法证实 | 禁止发布 |

**上限规则（cap，确定性，Round 02 冻结）**：

1. `source_type=synthetic` → 上限 **E**（合成样例永不作真实内容发布；重新取证后须更换来源类型与内容 ID 的内容血统）。
2. `license_status=pending` → 上限 **C**；`unknown` → 上限 **D**；`restricted` → 仅当来源 `allowed_use` 覆盖该用途时按来源等级定 cap，否则 **D**（人工核登记表，代码不猜）。
3. `source_type=official` 且字段完整 → 上限 A；`professional_media` / `expert_contribution` → 上限 B（`research` 且 publisher 为官方机构时可至 A）。
4. `source_type=community` 单一来源支撑事实性主张 → 上限 **C**（须二次核验，沿用 registry 规则）。
5. `claim_type=sponsored` 无 `commercial_disclosure` → Schema 拒绝（测试锁定）；有披露时上限 B 且禁止标 A。
6. 无任何 `sources` 且非 `guide` → 上限 **D**。

等级由核验人填写 `quality_grade`，流水线只校验 `≤ cap`，不自动升级。第 01 轮审计的用户层结论：12 变量数据 = A-（方法论自有规范为原始资料，属例外记录，见审计报告）。

## 4. 实体 verified 语义拆分（审计 F2 的规范解）

实体现状：`verification_status` 单值（verified/pending/disputed/retracted）与 attributes 内 `verification.coordinates.status`、`verification.profile.status` 双轨并存且不一致。规范：

- **双轨为准，单值为派生 rollup**：`verification_status` 不得手工填写与双轨冲突的值；导出/校验时按表派生并比对，不一致即数据质量错误。
- **地理实体（country/region/appellation/vineyard/winery）rollup 表**：

| profile | coordinates | ⟹ verification_status |
|---|---|---|
| verified | verified | verified |
| verified | unverified/pending | **pending**（档案可展示，坐标待核） |
| pending | 任意 | pending |
| verified | （无坐标要求：person/grape 等非地理实体） | verified（仅 profile 双轨） |
| disputed/retracted（任一轨） | — | 同值优先（disputed > retracted > pending） |

- **国家 scaffolding 豁免**：15 个 country 实体无 verification 块、质心 manual-approx，仅作地图分组；其 `verification_status` 固定 pending 不得转正，直至补双轨核验（审计 §2 C 级）。
- **迁移清单（Round 02 只登记不执行；计数随并行 Atlas 核验进度变动，M1 执行前须复测）**：Round 02 时点双轨均为 verified 的地理实体 47 个、stored=verified 但 rollup 应为 pending 的 3 个（`appellation-chianti-classico`、`appellation-barolo`、`region-shandong-jiaodong`）。同日后续并行 Atlas 核验将另 4 个实体的 profile 提升为 verified（stored 同步转正）而坐标仍 unverified——`region-elqui`、`appellation-medoc`、`region-yunnan-shangrila`、`appellation-rioja-alavesa`——迁移名单现为 **7 个**（双轨双 verified 相应增至 53、stored verified 60，以测试 `TestVerificationRollup` 锁定名单为准）。迁移时降级名单内实体并补坐标核验，禁止改双轨状态对齐单值。
- 对外口径：禁止宣称「官方核验 N 个产区」；正确表述为「profile 经二级来源交叉核验的产区档案 N 个（审计 B 级）」。

## 5. 关联规范（注册表：`schemas/relations.registry.json`）

关系的唯一登记处。`parent_ids` 只存层级父链（逆关系由查询派生，不双写）；`related_ids` 只存注册表允许的同层/交叉关系；Content/Signal 的引用走各自 Schema 字段。校验三律：

1. 所有引用 ID 必须在实体层存在（悬空为 0，审计实测当前满足；新增 Wine/Grape 实体后复跑）。
2. 引用两端类型对必须出现在注册表（测试锁定存量 5 条 related + 全部 parent 对）。
3. `related_ids` 不得与 `parent_ids` 重复表达同一关系；层级变化只改 parent。

注册表条目（节选，见 JSON 全表）：parent_country（region→country）、parent_region（appellation→region、region→region 子产区）、parent_vineyard（vineyard→appellation/region）、winery_located_in（winery/producer→region/appellation/vineyard）、wine_producer（wine→winery，parent）、vintage_of（vintage→wine，parent）、region_contains_appellation（region→appellation，related，parent 逆）、adjacent_region（region→region，related）、winery_grapes（winery→grape，related；存量为 attributes.grapes 内嵌名，实体化后迁移）、wine_grapes（wine→grape，related）、tasting_of（tasting-record→wine，Content）、pairing_dish（pairing-guide→dish 字段+related_wines）、signal_evidence/signal_entity/content_entity（交叉层引用）。

**品种内嵌迁移规则**：现状 region.attributes.grapes 是 `{zh, en}` 内嵌对象（62/77）。视为「提及」不是实体边； grape 实体建成时才允许 `related_ids` 出现 grape ID，且内嵌名须与口径表译名一致（波尔多页已有声明）。

## 6. ID 与命名

沿用既有前缀惯例并冻结：`country-` `region-` `appellation-` `vineyard-` `winery-` `producer-` `wine-` `vintage-` `grape-` `src-` `sig-` `ev-` `content-`。字符集 `[a-z0-9_-]`、小写；ID 不可变——更名走 `name.aliases`，禁止改 ID。新增实体 ID 须先在 registry 分配段登记（防拼写型重复实体，消歧规则沿用 `04` 报告：未决进待审、不猜）。

## 7. 页面字段基线（渲染层必须显式呈现，不得空白猜测）

| 页面 | 必呈字段 | 缺失时 |
|---|---|---|
| 文章（Content 详情） | 标题、等级级、作者、发布/更新日、来源（含可点链接）、claim_type、正文、related 实体链 | 无来源 → 不得渲染为文章页（D/E 门） |
| Radar | 事件日、发布日、来源链接、分类、置信度、编辑分析、三视角 | 样例须显式标 sample（现状正确） |
| 产区 | 官方名(中英+别名)、地理范围（坐标+示意声明）、代表品种、气候/土壤/地形/人文、法定分级、核验双轨状态、来源 | 分级缺失显示「待产区组织核验」（波尔多页范式）；现状分级仅 4/77，属 Round 05 前的内容债 |
| 酒庄 | 名称、官网（新增字段，现状无——审计 F10）、位置及坐标状态、历史、旗下酒款、官方来源 | 无官网字段时不得编造链接 |
| 酒款 | 生产者、年份、品种/混酿、产区、风格、品鉴记录、证据 | 实体为 0，页面类型在本轮不建（先有实体再有页） |

## 8. 迁移与验收（后续轮次执行清单，本轮不做）

| # | 迁移 | 前置 | 验收 |
|---|---|---|---|
| M1 | 3 个实体 rollup 降级（§4 清单） | 无 | 双轨派生检查脚本 0 不一致 |
| M2 | `data/content/` 首批真实 Content（新闻/研究各 ≥1，走人工审核） | 来源登记表先核验对应源（`last_verified_at` 非 null） | content.schema 全量校验过、等级 ≤ cap |
| M3 | grape/wine/food 实体首批样板 | 真实官方/专业来源逐条 | 引用完整性复跑 0 悬空、注册表类型对全覆盖 |
| M4 | 酒庄补官网/历史字段（Schema attributes 增补） | 逐家官方源 | 6 家 pending→（核验后）profile verified 路径可审计 |
| M5 | 宁夏官方源确认（审计 F1/F7） | 官方域名与授权确认 | registry 补 domain/authority，升 B 路径启动 |

验收测试（本轮随附 `tests/test_content_standard.py`）：Schema 正例 7 类全过；news 缺 event_time 被拒；sponsored 无披露被拒；等级 cap 夹具 6 例；注册表类型对覆盖存量全部 parent/related；rollup 夹具覆盖 §4 表格 5 行。

## 9. 90 天内容规划（承接审计 §6，目标≠承诺）

第 1–30 天：M1+M5（宁夏升 B 路径、verified 语义纠偏）；31–60 天：M2+M3+M4（首批真实信号/研究、品种与酒款样板、酒庄官方字段）；61–90 天：授权扩写指南正文、配餐样板、价格观察试点（授权渠道）。每阶段以「可追溯、可验证、可修订」为验收，数量仅为过程记录。

## 附：与既有文档关系

`docs/audit/04` 的实体覆盖结论仍有效（其计数已过时，以审计 13 为准）；本文 §4 修正其「verification 强制」表述在双轨下的确切语义；`docs/data-governance/sources.md` 继续管来源登记，本文只引用其等级。
