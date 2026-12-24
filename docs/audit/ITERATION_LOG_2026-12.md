# uWine 迭代验收日志（2026-12-18 起）

> 20 轮内容与用户体验迭代计划的滚动验收记录。每轮一节：范围/交付/验证/边界/提交。
> 计划与进度 → `docs/product/ITERATION_PLAN_2026-12-18.md`。

## R1 · Radar broken 状态关账（U·修复）— ✅ 完成

**范围**：feature-status.yaml 中两个 radar broken 项核实与对齐。

**交付**：
- `news-archive-page`：死链菜单项早已从 BaseLayout 移除（代码注释在案）；归档实际位于 `/radar/history/`（构建产物 84 个日期页）；dist 全量 grep 确认无裸 `/radar/news/` 链接。状态 broken → completed/verified，附 resolution_note。
- `pages-deployment-trigger`：P0 修复已合入（`c9db10d` 触发 + `aa5a26f` 等待加固）；2026-12-18 实际运行 fc3e818 步骤级证据：Trigger Pages deployment → success、Wait for Pages build completion → success。状态 broken → completed/verified。
- BaseLayout 过时 TODO 注释替换为准确说明；pin 测试改为断言「resolved + 必须携带 resolution_note」（状态变更须带证据）。

**验证**：320 测试通过；构建 709 页；28,275 链接 0 断链；GitHub Actions API 步骤级核实。
**边界**：12-18 无历史归档页属数据驱动行为（采集日 ≠ 发布日），非缺陷。
**提交**：`018dcfb`

## R2 · 签名葡萄批次 3（C·内容）— ✅ 完成

**范围**：单点引用缺口中的意大利/法国/德国核心品种 + 命名三角品种。计划原列 savagnin/poulsard，执行中移至批次 4；primitivo/monastrell 经核验为同物异名，转为同义词解析（零新增实体）。

**交付**：`data/seed/grapes-batch3.json` — 14 个新品种：
Aglianico、Dolcetto、Negroamaro、Verdicchio、Cortese、Fiano、Rondinella、Nerello Cappuccio、Vermentino（+Rolle 同义）、Mourvèdre（+Monastrell/Mataro 同义）、Macabeo（+Viura/Macabeu 同义）、Xarel·lo、Silvaner、Zinfandel（+Primitivo/Tribidrag/Crljenak/Kratošija 同义）。

**命名三角（DNA/条目首句依据，非推测）**：
- Zinfandel = Primitivo（1993 Meredith DNA 克隆确认；2008 Kratošija 一致）——VIVC leitname 为 PRIMITIVO #9703（origin BALKAN，与黑山海岸起源叙事一致）；ZINFANDEL 检索无命中已披露。
- Mourvèdre = Monastrell（条目首句「also known as Mataro or Monastrell」）——VIVC leitname MONASTRELL #7915；MOURVEDRE 仅变体记录，两名并行披露。
- Macabeo = Viura（条目首句三名并列）——VIVC leitname VIURA #13127（HEBEN X BRUSTIANO FAUX）。

**诚实性纪律**：
- Nerello Cappuccio 无独立 Wikipedia 条目、VIVC NERELLO CAPPUCCIO 无命中 → vivc: null + 单一来源披露（Xinomavro 先例）；CAPPUCCIO #42229 身份无法确认，明确不予引用。
- 结构级别仅填条目明示处：Aglianico 饱满/高单宁/高酸（原文「full-bodied with firm tannins and high acidity」）、Verdicchio/Silvaner 高酸、Mourvèdre 中酒体+高单宁（「medium body structure」/「very tannic」原文入档）。Dolcetto 酸度原文为析取区间（moderate or decidedly low）→ 保持中性，不强行定级。
- Silvaner origin country VIVC=AUSTRIA vs 条目德/阿重心 → 并呈披露；SILVANER BLAU #11804 = GRUEN 突变（VIVC pedigree 字段）披露。
- DNA 双源一致：Silvaner = Traminer × Österreichisch-Weiß（Wikipedia 与 VIVC marker 记录相同）。

**网络效果**：未解析引用 52 → **34**（-18 个名称：14 实体 + Rolle/Monastrell/Viura/Primitivo 同义解析）；导出 221 候选（+14）；葡萄索引 82。继承抽查：verdicchio-jesi→acidity high、gavi→medium、cava/dry-creek/etna→中性（与条目一致）。

**测试**：+13（333 总通过）——存在性/verified/evidence 日期、VIVC 块形状或 null 披露、接线目标、结构归一化抽查、未定级保持中性断言、披露约束断言（NERELLO CAPPUCCIO miss/CAPPUCCIO #42229/MONASTRELL leitname/ZINFANDEL miss/SILVANER BLAU）、命名三角同义词、18 个种子引用字符串经真实匹配器解析（含颜色指纹定位）、导出集成、加载器注册。

**全链路**：333 测试 ✅ · npm test ✅ · astro check ✅ · 构建 **723 页**（+14）✅ · **28,878 链接 0 断链** ✅ · pipelines validate ✅

**边界**：剩余 34 个未解析名称 = 歧义跳过项（裸 muscat/trebbiano/malmsey/muscadelle/torrontés，维持披露）+ 批次 4 候选（savagnin、poulsard、kerner、moristel、vidiano、alfrocheiro、castelão、maria gomes、baga→TN 同义待核、tannat、bonarda、airén、pinotage、rkatsiteli、saperavi、furmint、hárslevelű、muscat ottonel）。
**提交**：本次提交（feat(grapes): batch 3）

## R3 — 签名葡萄批次 4（2026-12-18）✅ `6592186`

**范围**：剩余单点引用缺口中全部可核验品种，26 个实体入 `data/seed/grapes-batch4.json`。

**新增品种**：airén、alfrocheiro、arinto、baga、boal（Bual  synonym）、castelão、fetească neagră、friulano（wiki 锚定 Sauvignonasse 条目）、furmint、harslevelű、kerner、malvazija-istarska、fernão pires（Maria Gomes synonym）、marsanne、melon de bourgogne、moristel、muscat ottonel、pinotage、piquepoul blanc、poulsard（Ploussard synonym）、pošip、rkatsiteli、saperavi、savagnin、tannat、vidiano。

**关键判定（全部披露，不裁决）**：
- **未解析 34 → 8**：剩余全部为歧义/总称名——muscat（家族）、trebbiano（家族）、bonarda（消歧义页列 4 品种）、lambrusco（总称）、melnik（多品种共享镇名，条目自述歧义）、muscadelle、torrontés、malmsey (malvasia)。
- **baga**：VIVC 独立记录 #885（ARINTO DO DAO X ?）；Wikipedia「Baga」为消歧义页；TN 同义词表未列 Baga → **不主张与 Touriga Nacional 同一性**。
- **boal / melon-bourgogne**：vivc null + 披露（VIVC 多记录无法确认对应 / leitname 检索 miss，MELON #7615 不予引用）。
- **双源一致**：kerner（Trollinger×Riesling）、pinotage（1925 Pinot Noir×Cinsaut）、muscat ottonel（Chasselas×Muscat de Saumur）——Wikipedia × VIVC marker 记录交叉。
- **结构级别仅取显式陈述**：harslevelű body 饱满、rkatsiteli/saperavi/arinto acidity 高、tannat tannin 高、vidiano acidity 中；kerner/marsanne 比较级表述保持中性、原文入档。

**链路**：export 247 candidates（双副本同步）→ build 749 页 / 29,970 链接 0 断 → tests +14（347 total）→ astro check OK → commit `6592186` 已推送。

**里程碑**：葡萄网络在诚实边界内完成——全部剩余未解析项均为有文档的歧义名，无虚构缺口。

## R4 — GrapeExplorer 能力审计与增强（2026-12-18）✅ `4c95e53`

**审计发现（108 品种现状）**：
- 颜色筛选缺 pink 选项，但库内已有 3 个粉葡萄品种（moschofilero/roditis/koshu）；卡片徽章三元表达式把 pink 误标为「白」。
- 无产区筛选——尽管 108/108 品种都有 typical_regions 且产区实体有中文名。
- 搜索干草仅覆盖 zh/en/synonyms/aroma——不含 origin 与产区名。
- `grapeLite` 在岛屿序列化前剥离了 typical_regions/origin，客户端筛选无数据可用。

**增强实现**：
- 颜色筛选新增「粉葡萄 Rosé」；COLOR_META 映射修复索引卡片/品种详情页/Atlas 关联品种三处 pink 徽章（bg-rose-200）。
- 新增产区筛选 select：从实际品种→产区引用派生选项（149 项），按中文名排序；regionsLite 现携带 name 字段。
- 搜索覆盖扩展至 origin 文本 + 产区中文名。
- GrapeVariety.color 类型扩为 `'red' | 'white' | 'pink'`；grapeLite 保留 typical_regions + origin。

**验证（真实浏览器，本地 dist HTTP 服务 + 线上部署后复测）**：
- pink 筛选 → 3/108（莫斯霍菲莱罗/罗提提斯/甲州），徽章全「粉」✅
- 产区筛选「汝拉」→ 2/108（普莉萨德/萨瓦涅）✅
- origin 搜索「乌拉圭」→ 1/108（丹娜）✅；品种名搜索「Tannat」→ 1/108 ✅
- 0 JS 错误；749 页 / 29,970 链接 0 断链；347 测试 OK；CI/Link check/Pages deploy 全绿。

**过程披露**：headless 验证中站点级搜索框（BaseLayout 全局搜索，placeholder「搜索产区、酒庄…」）与 GrapeExplorer 搜索框同选择器——首轮误测全局框导致假阴性；定位到 island 内正确输入框后全部通过。

## R5 — 站内搜索覆盖审计与改进（2026-12-18）✅ `0528b95`

**审计（661 条目全量核查）**：
- URL 解析全部通过：产区/法定产区/国家 280、酒庄 56、葡萄品种 108、新闻 168（上限 300 未触顶）、知识 24、资料库 12、变量 12、工具 1。
- 同义词搜索正常（Shiraz→西拉、Pinot Gris→灰皮诺）；SiteSearch 组件键盘导航/ARIA 完整。

**缺口与修复**：
- 品种 hay 仅含 zh/en/synonyms/id——风格与产地查询（乌拉圭、黑醋栗、汝拉）无法命中品种。现扩展至 origin + aroma 列表 + 典型产区中文名。
- 产区 hay 缺 styles/terroir 关键词——土壤/气候查询（石灰岩、氧化）无法命中产区。现纳入 styles + climate + soil（全部来自既有策展种子数据，零合成）。

**线上实测（部署后真实浏览器）**：
- 「乌拉圭」→ 国家乌拉圭 + 新闻 + **丹娜（Tannat）** ✅
- 「石灰岩」→ 勃艮第/阿尔萨斯/朗格多克-鲁西荣/普罗旺斯/**汝拉**/普利亚 ✅
- 「黑醋栗」→ **黑少女（Fetească Neagră）** ✅
- 条目数不变（661）；749 页 / 29,970 链接 0 断链；347 测试 OK；CI 全绿。

## R6 — 餐酒搭配深度审计与来源锚定扩展（2026-12-18）✅ `a4dad45`

**审计（108 品种）**：
- 详情页「6 · 餐酒搭配科学」节由 g.pairing 渲染；覆盖 36/108（deep 24 + betterwine 6 + sicily 6），均带 logic/chinese/western/pitfalls + 来源标注。
- 候选 food_pairings 为结构派生（单宁/酸度/颜色化学），无合成菜单——保持不变。

**扩展（仅在 Wikipedia 有明确搭配表述处）**：
- 新增 `data/seed/grapes-pairing-ext.json`：aglianico（rich meats/lamb）、dolcetto（pastas/pizza，有专门 Food pairing 节）、verdicchio（Clarke：variety of foods）、cortese（热那亚海鲜）、silvaner（food-friendly）、piquepoul-blanc（seafood，lip-stinging 酸度）、posip（fish/Pršut/Paški sir）——共 7 品种。
- 每条 logic 引用 Wikipedia 锚句；中菜案例超出锚点处带「转译/锚点」标记；无甜点/甜度声明（来源中不存在，不发明）。
- data.ts getGrapes() 在 deep 之后合并 ext；ext 仅含 pairing 键，零覆盖冲突。

**验证**：
- +9 测试（test_pairing_extension.py）：结构、锚句与保存的 Wikipedia 摘录逐条比对、与 deep 无重叠、集成。356 测试 OK。
- 749 页 / 29,970 链接 0 断链；pipeline validate OK；CI 全绿。
- 线上实测 7/7 页面：搭配节渲染 + Wikipedia 锚点存在 + 0 JS 错误。

**覆盖率变化**：品种级配对数据 36/108 → **43/108**。剩余未覆盖品种的 Wikipedia 摘录中无明确搭配表述（如 airén/saperavi 仅植物学描述），按「来源支持处扩展」原则不写入。

## R7 — 交叉链接密度审计与孤岛酒庄修复（2026-12-18）✅ `7d4f780`

**审计（749 页全量链接图）**：
- 链接密度健康：品种页平均出链 18.2、法定产区 21.6、产区 22.8、酒庄 21.0、雷达历史 18.0——零出链页面为 0。
- **发现 6 个孤岛酒庄页**（无任何入链）：cono-sur、las-moras、ctp-wines、omina-romana、stonefish、terrapura——全部 parent_ids 仅挂国家（betterwine/zhubao 增量）。产区详情页列子级酒庄，但国家页无酒庄节，这些酒庄无处被链接。

**修复**：
- `atlas/country/[id].astro` 新增「酒庄」节：列出 parent_ids 含该国、且不归属其任何子产区的酒庄（过滤避免与产区页重复）。
- 6 个孤岛全部获得入链（country-chile×3 / argentina / italy / australia）。

**验证**：
- 全图重扫 → **孤岛 0**；56/56 酒庄页均有 ≥1 入链。
- 29,976 链接（+6）0 断链；356 测试 OK；CI 全绿。
- 线上实测 6/6 国家页酒庄节渲染 + 链接存在。

## R8 — 品种页交叉链接质量：同产区品种导航（2026-12-18）✅ `4761074`

**审计**：
- typical_regions 渲染：已链接至 atlas 页面 ✓（无需改动）
- 产区页→品种回链：atlas/[id].astro 已有「知识库关联品种」节 ✓（无需改动）
- **缺口**：品种页无相关品种导航——读者看完一个品种无法横向探索。

**实现**：
- 品种详情页新增「同产区品种」节：与本站该品种共享典型产区的其他品种，由既有 seed 数据计算（零合成），上限 8 个，颜色芯片与 Explorer 调色板一致（红/粉/白）。
- 覆盖 **83/108** 页；25 个品种无同产区亲属（如丹娜仅挂卡内洛内斯单产区）——节正确省略，不注水。
- 位置在风土（§5）与搭配（§6）之间，不编号以保留既有章节号。

**验证**：
- 赤霞珠 → 7 亲属（品丽珠/梅洛/马尔贝克/佳美娜…）；雷司令 → 3；内比奥罗 → 2；丹娜 → 无（正确）。
- 线上实测：节渲染 + 芯片导航点击跳转正常。
- 30,250 链接（+280）0 断链；356 测试 OK；astro check 0 errors；CI 全绿。

## R9 — 头部法定产区风土回填（2026-12-18）✅ `bb2132e`

**审计**：全库仅 4 个产区/法定产区风土字段不完整——均为高引用头部产区（regions.json，Wikidata 坐标已核验但 terroir 全空）。

**回填（`data/seed/regions-terroir-ext.json`，getRegions() 合并）**：
- **巴罗洛**：气候（内比奥罗晚熟）、地形（2010 法规排除谷底/正北朝向）、人文（communes + 单一园装瓶史）；**土壤保持待核**——Wikipedia 条目未列地质（著名的 Tortonian/Serravallian 土壤未被引用，不虚构）。
- **基安蒂经典**：地形（最大子区/黑公鸡标志）、人文（1716 年 Cosimo III 法令）；气候/土壤待核（条目未列明）。
- **里奥哈阿拉维萨**：四维全回填（Sierra de Toloño 山坡、贫瘠土壤→大株距、11,500 公顷、罗马定居史）。
- **梅多克**：四维全回填（大西洋温和多雨气候、砾石土壤蓄热、平坦地形、1855 分级）。

**纪律**：每个非待核字段锚定 Wikipedia 篇目；待核字段说明来源缺口。+8 测试（含 Barolo 地质不虚构守卫）。

**验证**：364 测试 OK；30,250 链接 0 断链；线上实测 4/4 页面风土节 + 锚点文本渲染。CI 全绿。

## R10 — 无障碍专项审计（2026-12-18）✅ `b0b961b`

**审计范围**：组件（GrapeExplorer/SommelierApp/AtlasMap/SiteSearch）+ 构建产物 + 设计令牌。

**对比度（WCAG AA 实算）**：
- ink /72–/85 全部透明度阶梯在 white/ivory/parchment 三种背景上通过 AA（4.78–7.54）。
- vine-dark 链接 6.42–6.76；白字 on vine-dark 按钮 6.76；ink on sun 徽章 6.60——零违规。

**键盘导航**：全局 `:focus-visible` sun ring 存在；SiteSearch 完整键盘流（/ 打开、方向键、Enter、Esc）；AtlasMap 标签为 Tab 可遍历按钮 + aria-live 状态播报。

**表单与 aria**：SommelierApp 20 个控件全部 `<label>` 包裹（隐式关联）；GrapeExplorer 筛选器 role=group + aria-label；对比勾选框有标签。

**修复**：14 个知识图示缺 alt（种子数据缺口）——全部以 title_zh 补齐；重建后全站 0 张无 alt 图片。

**验证**：+9 测试（test_accessibility.py：alt 覆盖、全令牌对比度数学、focus 规则、组件 aria）。373 测试 OK；30,250 链接 0 断链；CI 全绿。线上实测：vt-005 图片 alt 渲染 + Tab 焦点环（solid 3px）确认。

## R11 — 真实浏览器性能复测（2026-12-18）✅ `4ae46ee`

**方法**：Chrome headless shell + CDP，目标为 GitHub Pages **线上站点**（真实网络栈），缓存禁用，`load` + 1.2s 静置窗口。

**实测（6 页）**：
| 页面 | wire | FCP |
|------|------|-----|
| 首页 | 1,419 KB（=基线） | 184–208ms |
| 品种索引 | 1,927–2,009 KB（<基线 3,904*） | 116–120ms |
| Atlas | 1,727 KB（**-293 KB** vs 基线） | 112ms |
| 侍酒师 | 1,406 KB（≈基线） | 128–312ms |
| 品种详情 | 1,517 KB（新数据点） | 424ms |
| 知识章节 | 1,295 KB（新数据点） | 432ms |

\* 基线窗口内 MapLibre 全量加载 + 近 viewport 图片；本轮懒加载未全部触发——口径差异已入档，非回退。

**结论**：无回归。关键页 wire ≤ 2 MB（含字体 1.1 MB），线上 FCP < 500ms。PERFORMANCE_REPORT.md §4 已更新（含方法论说明）。

## R12 — 侍酒温度系统化提取（2026-12-18）✅ `9e3c4e6`

**穷尽审计**：对全部已保存 Wikipedia 摘录（5 文件、44 品种条目）做正则扫描——仅 2 条明确侍酒温度陈述：
- **posip**：「The best Smokvica wines are served at the temperature of 14 °C」
- **terrano**：「Kraski teran should be served at 15–16 °C (59–61 °F)」

其余 cellar 命中均为假阳性（酒窖语境，非侍酒）。

**实现**：`grapes-serving-ext.json` + getGrapes() 合并；每条带 Wikipedia 原句引用。**身份守卫**：terrano = Terrano（Slovene: Teran），Wikipedia 条目明确警告与克罗地亚 Istrian Teran 的同名冲突——测试断言斯洛文尼亚身份。

**覆盖率**：serving_temp 36/108 → **38/108**；其余品种维持框架第 06 章区间兜底（诚实，不虚构）。

**验证**：+6 测试；379 测试 OK；30,250 链接 0 断链；两详情页渲染确认。

## R13 — 侍酒师推荐可解释性 UX（2026-12-18）✅ `7081c30`

**审计**（真实浏览器 + 源码）：
- ✓ 推荐理由已存在：每候选结构匹配理由 + 侍酒解释（杯型理由/醒酒说明），打分权重披露（30/20/15/10/25），无品质/价格断言。
- ✗ **发现缺口**：提交后修改偏好，结果经 useMemo 实时重排（赤霞珠→霞多丽实测确认）——但更新是**静默的**，用户无任何反馈。
- ✓ 空状态存在（颜色过滤有全池兜底，空仅发生于数据加载失败）。

**修复**：`submittedPrefs` 快照在所有显式提交路径（按钮/意图路由/预设）记录；偏好偏离快照时显示 `role="status"` 提示「偏好已更改——下方列表已按新偏好实时重排，无需再次点击」。诚实文案（确实是实时重排，现在被显式呈现）。

**验证**：+13 测试（test_sommelier_explainability.py：理由诚实性、快照配对、状态行、空状态、兜底）；392 测试 OK；30,250 链接 0 断链；astro check 0 错误。线上实测 3/3：变更前无提示 → 变更后提示出现 + 列表重排 → 重置后提示消失。CI 全绿。

## R13 — 知识文章深度审计 + 文库扩充（2026-12-18）✅ `4bb3327`

**审计**：
- 栽培（VT）12 篇 + 酿造（WM）12 篇：正文 4.8K–13K 字符，零薄文。
- 历史时间轴：17 条证据分级事件（考古 2 / 文献 11 / 推断 3 / 争议 1），世界+中国双线，产区交叉链接齐备。
- 文库车道 12 项已发布；源库存 40 个非价格 markdown 候选（>2K 字符）。

**素材评估（8 候选）**：
- ✗ 排除：贺兰山东麓品鉴之旅（商业Tour画册）、阿根廷峰会手册（酒庄推广材料）、GUSZHU讲义（OCR 乱码）。
- ✓ 发布：**里奥哈葡萄酒教育计划结构摘要**——章节结构、三子产区事实、四级陈年分级法规时间（1979 年法律、225L 桶要求），署名原教材+译者。仅摘要，不全文转载（版权治理）。

**Schema 修正**：content_type=guide / language=zh-CN / source_type=other / quality_grade=C / license_status=licensed / citations 字符串化。

**验证**：392 测试 OK；30,295 链接 0 断链；构建 750 页；线上实测 5/5（文库索引 + 详情页标题/分级表/版权说明/1979 法规事实）。CI 全绿。

## R14 — 移动端体验收尾（2026-12-18）✅ `9cce739`

**视口模拟实测**（iPhone SE 375×668 + iPhone 14 Pro 393×852，isMobile+hasTouch）：
- 5 个关键页（首页/品种索引/Atlas/侍酒师/文库）**零水平溢出**。
- 底部导航 5 链接全部可见可用。
- Atlas 地图控件适配视口（总宽 320px < 375px），5 个层级按钮可访问，切换后 280 markers 渲染。
- **轻量模式**：254 产区链接，导航至详情页实测通过（波尔多 → `/atlas/region-bordeaux/`，h1 正确）。
- GrapeExplorer 筛选器适配视口（343px < 375px），6 select + 1 input。

**feature-status 更新**：mobile-experience `in-progress` → `completed`（verified=true）。原 limitations「地图控件拥挤」「列表回退不流畅」经实测已不成立；诚实保留：iOS safe-area 未真机验证、无滑动手势（按钮导航为主交互）。

**验证**：392 测试 OK；validation passes。

## R15 — 文库车道扩充（2026-12-18）✅ `c719a11`

**源库存评估**（24 个剩余候选）：
- ✓ 发布：**卢埃达+杜埃罗河岸入门**——官方 DO 素材事实摘要（面积/气候/土壤/品种/历史年表），不含商业酒款推荐。
- ✓ 发布：**加州 AVA 索引**——约 98 个 AVA 按地理区域分组，结构性参考。
- ✗ 排除：空文件/乱码（2021SeminarsTech）、威士忌课程（超出葡萄酒范围）、单一酒庄推广材料（橙色庄园/雄鹿堡/Donnafugata）、如意顶汇画册（HOLD）、进口流程+关税（贸易物流）。

**文库车道**：13 → **15 项**。Schema 校验通过；两页面渲染确认（表格+来源署名）。

**验证**：392 测试 OK；30,375 链接 0 断链；构建 752 页。

## R16 — SEO/JSON-LD 审计（2026-12-18）✅ 无需修改

**审计结果——全站 SEO 基础设施已完备**：

| 检查项 | 状态 | 详情 |
|--------|------|------|
| JSON-LD @types | ✓ | 仅 Organization / WebSite / BreadcrumbList / DefinedTerm——**零禁止类型**（Product/Offer/Review/Event） |
| DefinedTerm 覆盖 | ✓ | 108 个品种页全部携带，含 inDefinedTermSet 关联 |
| BreadcrumbList | ✓ | 层级正确（Knowledge → 葡萄品种 → 品种名） |
| WebSite SearchAction | ✓ | 含 query-input 模板 |
| Canonical | ✓ | 100% 覆盖，线上使用真实域名 `zhubao315.github.io` |
| Meta description | ✓ | 100% 覆盖 |
| OG tags | ✓ | type/title/description/url/image/image:alt 完整 |
| Sitemap | ✓ | 752 URLs，sitemap-index → sitemap-0.xml，全部使用生产域名 |

**结论**：无需修改。结构化数据仅含真实实体（符合治理规则），无虚构评分/价格/活动。CI 构建时 SITE_URL 正确注入。

## R17 — 品鉴术语表扩展（2026-12-18）✅ `9c113bf`

**现状盘点**：知识首页已有 20 条统一口径表术语；侍酒师品鉴框架（sommelier-advice.json tasting_framework）有 21 个字段标签，其中 17 个未进术语表——覆盖缺口明确。

**扩充**：+16 条框架派生术语（清澈度/颜色浓度/色调/酒液流动性/香气状态/香气强度/一二三类香气/甜度/酒精度/风味强度/复杂度/典型性/适饮状态/陈年潜力），定义全部描述 uWine 框架自身的评级刻度，零虚构、零品质/价格措辞。20 → **36 条**。

**出处说明**：统一口径表（《一杯酒的变量》）为原 20 条出处；新增 16 条为系统内部术语（品鉴框架字段），定义即框架刻度本身——诚实标注，不冒充实证来源。Wikipedia "Wine tasting" 条目经核查以历史/侍酒温度为主，无术语词典内容，未采用。

**测试**：新增 `test_terminology.py`（5 项）——框架标签全覆盖（含别名映射）、无重复、最小数量、定义非空、禁词扫描。

**验证**：397 测试 OK；30,375 链接 0 断链；构建 752 页；CI 全绿；线上实测术语表 36 行渲染完整。

## R18 — 404/空状态 + 面包屑一致性（2026-12-18）✅ `741547d`

**面包屑审计与修复**（748 页全量核查）：
- **补漏**：about / docs / me 三页原无面包屑 → 已补齐（含 BreadcrumbList schema）。
- **起点统一**：6 页 trail 未以「首页」起始（品种详情、品种索引、历史索引、Atlas 区域详情、Radar 新闻详情、Radar 归档日期+索引）→ 全部修正。
- **标签统一**：「知识」（非 Knowledge/知识体系）、「首页」（非 Home）；产品名 Wine Radar / Wine Atlas 保留英文（品牌名）。
- **结果**：748 页面包屑全部以「首页」起始，零例外。

**空状态审计**：已完备——Radar 无条目、搜索无结果、品鉴实验室未开放、侍酒师未配置、我的预览页均有明确提示。404 页验证在线（HTTP 404 + 「这一杯还没找到」+ 恢复链接）。

**测试**：新增 `test_breadcrumbs.py`（7 项）——trail 起点一致性、禁英文标签、知识标签统一、组件 schema 守卫、404 检查。

**验证**：404 测试 OK；31,050 链接 0 断链；构建 752 页；CI 全绿；线上实测 4 类页面面包屑 + 404 行为正确。

## R19 — Radar 实体链接收尾（2026-12-18）✅ `25732f6`

**现状**：雷达条目已携带实体标签（region/country/appellation），region/appellation 链接早已可用；country 实体渲染为纯文本 span（无链接），是唯一的断点。

**修复**：
- Radar 首页、新闻详情、历史归档日期页：country 实体改为链接至 `/atlas/country/<id>/`（页面已存在）。
- 统一所有实体类型的链接样式（vine 色芯片/行内链接）。
- 历史归档页实体名以「、」分隔的行内链接渲染。

**验证**：
- 36 个实体 ID 全部解析到种子数据（0 缺失）。
- 线上实测：country 链接可点击并正确导航（中国/新西兰/克罗地亚）；region 链接 14 个正常；纯 span 归零。
- CI 两次修复：① TypeScript non-null assertion；② 测试改为校验种子数据而非 dist/（CI 在构建前跑测试）。

**测试**：新增 `test_radar_entities.py`（6 项）——实体 ID 种子解析、无空 ID、country 链接模式存在、无纯 span、tagger 种子来源完整性、葡萄名排除设计决策。

**验证链**：410 测试 OK（无 dist 环境亦通过）；31,214 链接 0 断链；构建 752 页；CI 全绿；线上实测通过。

## R20 — 终局 QA（2026-12-18）✅

**feature-status 更新**：
- entity-linking：in-progress → **completed**（R19 关账，resolution_note 在案）
- breadcrumbs：in-progress → **completed**（R18 关账，748 页一致性）
- tasting-terminology：limitations 更新（36 条，16 条系统内部术语诚实标注）
- radar maturity：6.7 → 7.2

**全站冒烟**：18/18 页面 HTTP 200 + 内容渲染正常；移动端 375px 零溢出。

**最终验收报告**：`docs/audit/FINAL_ACCEPTANCE_2026-12-18_R20.md`——交付清单、质量门禁、诚实边界、技术债务全量入档。

**全链路终态**：410 测试 OK · 31,214 链接 0 断链 · 752 页构建 · 0 TypeScript 错误 · CI 全绿 · 线上冒烟通过。

---

## R21 — 源素材补全整合（2026-12-20）✅ `fbf362b`

**背景**：用户报告 `/home/hermes/BaiduNetdisk/Zhu_Bao_md/` 有内容更新。全量哈希核验（4,121 文件逐一 SHA-256）确认与 12-18 盘点逐字节一致；但对照 manifest 发现胡米亚 DOP 品鉴会 #6/#8/#9 三家酒庄的「缺失下载」已以 markdown 字幕形式到达（#7 San Dionisio 仍缺）。另有德国酒款单页（Thörle）与加州可持续种植两份教育材料未整合。

**批次 A — 胡米亚酒庄补齐**：
- 新增 3 家酒庄实体：`winery-madrid-romero`（卡什山谷自然保护区；Monastrell + 15% Syrah）、`winery-bsi`（根瘤蚜前 Pie Franco 老藤 30 年以上——重要农艺史实，字幕口径待复核）、`winery-olivares`（Monastrell + 歌海娜 + 西拉）。
- 转录归档 `data/assets/betterwine/transcripts/{madrid-romero,bsi,olivares}.txt`；manifest `jumilla_missing_download` 更新为仅 #7。
- 全部 `verification_status: pending`、坐标沿用胡米亚镇区近似值（诚实标注未核验）。

**批次 B — Thörle 葡萄园数据增补**：
- `estates.vineyard_details.Hölle`：南坡、海拔 150–225 米、谷地升温快 + 防风小气候、白垩质土壤高石灰石含量（酒款单页口径）。
- `estates.winemaking_notes`：手工采摘、30 小时皮浸渍、600 升老桶自然发酵、约 9 个月陈酿（自述信息待复核标注）。

**批次 C — 资料库新条目**：
- `content-california-sustainable-winegrowing`：合并 CSWA 2013 计划手册 + 2020 生态理由文件；CSWP 沿革、CCSW-Certified 认证要点、Certified Wine Logo（2017 年份起 85%/100% 规则）、葡萄园/酒庄实践、与有机/生物动力法关系。
- **双源口径差异披露**：准则条目数 191（2020）vs 200+（2013），并列呈现不裁决；「全球领先」为来源自述口径；参与数字标注 2013 时点。
- grade B / licensed / official source_type；机构邮箱按治理规则 `[联系方式从略]`。

**排除项（治理规则）**：报价单/价格表、单一酒庄商业推广画册（如意顶汇 HOLD）、威士忌课程（超出葡萄酒范围）、损坏/空文件、苏富比百科全书全文（版权边界：仅书目信息）。VP 酒庄（Val des Pins）核实为前轮已完整入库，无需重复。

**验证链**：pipelines.cli validate OK · 410 测试 OK · astro check 0 错误 · 构建 807 页 · 33,300 链接 0 断链 · 搜索索引 697 条（4 新条目全部入索引）· 胡米亚产区页正确列出新酒庄。

**推送备注**：远端自动化已先行推送同日雷达数据（851ff45/b548282），本地重复采集提交弃用、整合提交 cherry-pick 至远端之上，保持单一权威历史。

---

## 🏁 20 轮迭代计划全部完成

---

## R22 — 导航与信息架构重构（2026-12-20）✅

**依据**：V1.0 测评提示词 01（任务型导航）；`docs/audit/ITERATION_PLAN_2026-12-20.md` 第 1 轮。

**完成**：
- 桌面主导航改为用户任务型 6 项：首页 / 学葡萄酒 / 探索产区 / 行业情报 / AI 侍酒师 / 我的酒窖；学葡萄酒下拉含知识总览、葡萄品种、栽培与风土、酿造工艺、葡萄酒历史、资料库；行业情报下拉含今日动态/历史归档。
- 12 变量框架、开发者文档、关于项目退出主导航，保留在页脚「方法与治理」与 `/me/`、知识页面内链；产业合作保留页脚入口。
- 移动端底栏升级为 6 项（首页/学酒/产区/情报/侍酒师/酒窖），`grid-cols-6`，每项 `aria-label` 为完整名称、保留 52px 触控高度与 `aria-current`。
- `/me/` 升级为「我的酒窖」诚实入口：本机酒窖（AI 侍酒师 → 酒窖标签）与品鉴实验室可用，账户/云同步/酒标识别标「规划中」。404 页更新为新 IA 入口与 `btn-primary/quiet`。
- 页脚重构为 4 栏（品牌 / 探索 / 方法与治理 / 产业合作），补全资料库、AI 侍酒师、我的酒窖入口。
- 搜索索引新增 12 个核心静态页面条目（`type: '页面'`，含中英别名），总条目 697 → 710；搜索框占位与提示文案更新。

**修改文件**：`apps/site/src/layouts/BaseLayout.astro`、`components/MobileNav.astro`、`components/SiteSearch.astro`、`pages/me/index.astro`、`pages/404.astro`、`pages/search-index.json.ts`、`tests/test_navigation_ia.py`（新增 8 项）、`tests/test_sommelier_web.py`（导航标签契约更新）。

**验证**：`pipelines.cli validate` OK · Python 测试 418/418 OK · `astro check` 0 错误 · 构建 808 页 · 内部链接 36,579 条 0 断链 · 站内单测 10/10 · 搜索索引 710 条（静态页面 12）。

---

## R23 — V1.0 视觉令牌 + 首页/移动端重构（2026-12-20）✅

**依据**：提示词 02（视觉）、09（首页/响应式）；计划第 2 轮。

**完成**：
- **新色板落地**：Forest `#243C32`、Warm Cream `#F4F0E7`、Terracotta `#A85C48`、Champagne Gold `#B69B64`、Slate `#303B49`。`tailwind.config.mjs` 改为 CSS 变量引用（`rgb(var(--c-*) / <alpha-value>)`），`global.css` 声明亮/暗两套 RGB 令牌，原有全部类名（含 `bg-ivory/90`、`bg-white/70`、`text-ink/75`）自动随 `prefers-color-scheme` 切换；`white` 映射为暖纸表面，避免暗色模式卡片刺眼。
- **无障碍**：更新 `tests/test_accessibility.py`（亮/暗两套 ink 透明阶、vine-dark 链接、ink-on-sun、按钮反转、focus ring ≥3:1、旧 hex 禁入、Tailwind 令牌绑定，共 10 项）；`text-ink/72` 下限在 parchment 实测 4.84；补充 `opacity 72/78` 刻度。
- **焦点与动效**：焦点环改为 `--c-focus`（亮 `#745D34` 对 ivory 5.5 / 暗 `#D8C08C` 对 ivory 9.87）；`.hero-shell` 固定 Forest 深底保证暗色模式不反转；保留 `prefers-reduced-motion`。
- **首页重构**：`index.astro` 重写为深色 Hero（本地圣埃米利昂摄影 + CC 署名）+ 6 个任务入口（学葡萄酒/探索产区/行业情报/AI 侍酒师/品鉴实验室/我的酒窖）+ 四段闭环 `KNOWLEDGE → INTELLIGENCE → DISCOVERY → NETWORK` + 典型使用闭环 + 知识域 + Radar 三视角 + AI 侍酒师状态声明（本地规则引擎 / 规划中云端对话）+ 方法论双卡；全部计数实时取数。
- AtlasMap 内联旧色值（背景 `#EAE4D7`、面 `#3F6653`、线/链接 Forest）与粉品种 chip 文字对比度、搜索遮罩深色同步更新。
- 文档：`docs/brand/design-tokens.md` 增加 V1.0 Token 表与明暗对比度实测。

**验证**：`pipelines.cli validate` OK · Python 419/419 OK · `astro check` 0 错误 · 构建 808 页 · 内链 36,591 条 0 断链 · 站内单测 10/10 · Playwright 明/暗 × 4 视口（1440/768/390/360）× 5 页面 = 40 组合：横向溢出全为 0；亮色实测 body `rgb(244,240,231)` / `rgb(35,50,44)`，暗色 `rgb(20,27,24)` / `rgb(236,231,219)`；首页桌面与 390px 截图人工检查通过。

---

## R24 — 知识体系升级：10 大知识域 + 文章交叉链接 + 内容标准（2026-12-20）✅

**依据**：提示词 03（知识内容）；计划第 3 轮。

**完成**：
- **知识首页重构**（`/knowledge/`）：从「七大知识域 + 术语长表」升级为 V1.0 **10 大知识域地图**（01 葡萄酒基础 / 02 葡萄品种 / 03 葡萄栽培与风土 / 04 酿造工艺 / 05 世界产区 / 06 葡萄酒历史 / 07 品鉴与感官科学 / 08 侍酒与服务 / 09 餐酒搭配 / 10 酒业与商业），每张卡片展示实时计数与「已开放 / 部分开放（系统文章规划中）」状态；新增三条只指向真实页面的学习路径；保留 12 本实操手册模块与品鉴术语锁；全部计数由 `getVariables/getKnowledgeArticles/getGrapes/getRegions/getWineries/getHistory/getLibraryItems` 构建时实时生成，无硬编码。
- **专业文章页**（`knowledge/[id].astro`）：新增「关联 12 变量」芯片区，把此前仅存数据的 `framework_variables` 渲染为可点击链接（24 篇文章全覆盖）；`related_entities` 解析扩展到 article / variable / module / grape / region / appellation / country / winery / library，均按种子数据解析、解析失败静默不渲染；修正 12 变量关联锚点缺 `v-` 前缀导致锚点失效的问题（`framework/#v-<id>`）；状态徽章与历史页证据徽章改用亮暗模式安全的设计令牌，移除遗留 Tailwind 调色板类；修正栽培模块页同样缺失的 `v-` 锚点。
- **资料库发现性**（`knowledge/library/`）：修复 `sustainability` 分类（CSWP 条目）因硬编码四分类而不显示的问题，分类改为按数据动态分组并补「可持续与认证」标签；卡片展示 `related_variables`（→ 12 变量锚点）与主题标签，增加分类锚点导航；资料详情页新增「关联 12 变量」并替换遗留蓝色徽章；详情页与首页互链知识地图。
- **内容标准**：`docs/knowledge/CONTENT_STANDARDS.md` 修订为 R24 版——10 大知识域状态表与实测计数、A–F 证据分级、统一文章模型（必填/可选字段、`related_entities` 类型路由表、`framework_variables` 规则、正文写法）、品种/产区/资料库标准、**专家内容质量检查清单**（19 项可勾选）、学习路径与质量报告口径；计数对齐 2026-12-20 实测（108 品种、24 篇文章、26 国/122 大区/132 法定产区/59 酒庄、17 历史事件、16 资料库条目）。

**修改文件**：`apps/site/src/pages/knowledge/index.astro`、`knowledge/[id].astro`、`knowledge/library/index.astro`、`knowledge/library/[id].astro`、`knowledge/viticulture/index.astro`、`knowledge/history/index.astro`、`components/KnowledgeArticle.astro`、`docs/knowledge/CONTENT_STANDARDS.md`、`tests/test_knowledge_domains.py`（新增 24 项）。

**验证**：
- `pipelines.cli validate` OK · Python 测试 **443/443** OK · `astro check` 0 错误 · 构建 **808 页** · 内链 **36,685** 条 0 断链 · 站内单测 10/10。
- 构建产物实查：`/knowledge/` 10 域与状态渲染完整；`/knowledge/vt-001/` 出现 4 个 `framework/#v-` 芯片（第 03 章 品种 / 第 04 章 风土）与延伸阅读；`/knowledge/library/` 5 个分类含 CSWP 标题。
- Playwright 明/暗 × 3 视口（1440/390/360）× 5 页面（知识首页/文章/资料库首页/CSWP 资料/栽培模块）= 30 组合：横向溢出 0、JS 错误 0、`href="#"` 0；截图抽查知识首页与文章页。

---

## R25 — Wine Radar 质量治理（2026-12-20）✅

**依据**：提示词 05（Radar 质量治理）；计划第 4 轮。

**完成**：
- **质量引擎**（新增 `pipelines/radar_quality.py`，schema `uwine.radar-quality.v1`）：
  - **去重**：canonical URL / 标准化标题（去发布方后缀、NFKC、标点归一；通用短后缀剥离仅用于发现源，避免误合并精编媒体同前缀标题）/ 近似标题（字符二元组 + 词 Jaccard 阈值 0.72，CJK 安全）；并查集聚类，保留优先级：非发现源 > 摘要更完整 > 更早抓取 > 更早发布 > item_id；输出每条保留者与移除 id。
  - **日期有效性**：`published_at` 必须可解析、不晚于采集参考时间（2h 容差）、不早于采集日 7 天窗口；`missing / invalid / future / outside_window` 分类报告。
  - **摘要完整性**：`summary_zh` 须同时包含 `【内容摘要】` 与 `【uWine 专业分析】`、长度 ≥ 60 字、无「待核验/详情请以原文为准」等占位标签。
  - **状态与分级分离**：`status`（pending/verified/disputed/retracted，流程属性）与 `tier`（S1–S4，内容属性）独立校验；来源类型标签映射到 `data/sources/registry.yaml` 的 `type`（官方机构 / 赛事机构 / 产区机构 / 专业媒体 / 商业服务 / 发现源）。
  - 报告输出：`data/intelligence/quality-report.json` + `docs/radar/quality-report.md`（含清理记录与口径说明）。
- **管线加固**（`pipelines/intelligence.py`）：采集时逐条做发布日期门（拒绝无效/未来/超窗，`dropped_date` 计入来源统计）；单轮新条目先做跨源去重（`deduped_in_run`）并重算每源 `kept`；滚动 7 天窗口去重后，从全部 daily 归档中删除被淘汰条目（`deduped_rolling`）；每次采集结束写质量报告。
- **CLI**（`pipelines/cli.py`）：新增 `radar-quality [--fix|--check]`；`--fix` 幂等清理过期/日期无效/重复条目并重建 graded-latest / daily-digest / verification-report / trend-report；`--check` 在门禁失败时退出 1。
- **存量清理**：执行 `--fix` 移除逐文件计数的过期/超窗条目 201 条、重复条目 1 条（`intel-2140e43b1f515dc4`，与 `intel-626c5333448cb7ab` 同一 Sohu 标题）；`latest.json` 现为 35 条，全部待核验、S1、日期有效、摘要完整（最短 140 字 / 均长 183 字），实体标注 20 条（57.1%），活跃来源 4 个，4 项质量门全部 pass；归档并集 49 条。
- **Radar UI 诚实化**：
  - `StatusPill.astro` 增加 `labelled` 模式：徽章显示「信号 S1」+「状态 待核验」，带 title 说明两轴；Radar 首页、情报详情、历史日期页全部改为读取 `item.status` / `item.tier`（移除硬编码 `pending`/`S1`）；详情页新增「状态与分级」说明两轴独立、不互相替代。
  - 新增 `SourceBadge.astro`：从 registry 读取来源类型与 A/B/C 权威等级，显示「专业媒体 · B 级」「发现源 · C 级」等，title 展示来源名与类型；Radar 首页、详情、历史日期页均接入。
  - `data.ts`：新增 `getIntelSourceMeta()`、`getRadarQuality()`、`radarStatusLabel()`；`getSourceNames()` 复用 registry 解析。
  - Radar 首页新增两轴图例（`信号 S1–S4 ≠ 状态` + 来源徽章说明）与「采集质量快照」条（通过状态、生成时间、重复组、日期有效、摘要完整、实体标注 coverage）。
- **文档**：`docs/radar/SYSTEM_ARCHITECTURE.md` 增补 1b 质量治理节与采集去重/日期门说明；`docs/radar/quality-report.md` 新生成。
- **测试**：新增 `tests/test_radar_quality.py`（23 项）：URL / 标题后缀 / 中文近似标题去重、保留者选择、非重复保留、日期边界、摘要质量、存量报告与重算一致、清理幂等与按文件判定、Radar 页面源码契约、管线与 CLI 钩子。

**修改文件**：`pipelines/radar_quality.py`（新）、`pipelines/intelligence.py`、`pipelines/cli.py`、`apps/site/src/components/StatusPill.astro`、`apps/site/src/components/SourceBadge.astro`（新）、`apps/site/src/lib/data.ts`、`apps/site/src/pages/radar/index.astro`、`apps/site/src/pages/radar/news/[id].astro`、`apps/site/src/pages/radar/history/[date].astro`、`data/intelligence/quality-report.json`（新）、`data/intelligence/{latest,daily/*,daily-digest,graded-latest,trend-report,verification-report}.json`、`docs/radar/quality-report.md`（新）、`docs/radar/SYSTEM_ARCHITECTURE.md`、`tests/test_radar_quality.py`（新）。

**验证**：`pipelines.cli validate` OK · Python 测试 **466/466** OK · `pipelines.cli radar-quality --check` 4 门 pass · `astro check` 0 错误（8 hints）· 构建 **565 页**（清理移除过期 Radar 详情页后如实下降）· 内链 **26,252** 条 0 断链 · 站内单测 10/10 · 搜索索引 561 条 · Playwright 明/暗 × 3 视口（1440/390/360）× 4 页面 = 24 组合：横向溢出 0、JS 错误 0、`href="#"` 0；构建产物抽检首页 31 条卡片全部显示「信号 S1 / 状态 待核验」与来源徽章，详情页含权威等级 C 与两轴说明。

---

## R26 — 内容深度：品种档案缺口透明化 + 栽培/酿造机制与案例派生（2026-12-21）✅

**依据**：提示词 05/06/07（内容深度）；计划第 5 轮。

**完成**：
- **品种覆盖引擎**（新增 `pipelines/grape_coverage.py`）：
  - 从 `data/seed/grapes-*.json` 按站点 `getGrapes()` 合并顺序统计，支持 `--write` 生成 `docs/knowledge/GRAPE_PROFILE_COVERAGE.md`、`--check` 校验报告与实测一致。
  - 实测：**108** 个品种（红 51 / 白 54 / 粉 3，颜色字段 108/108）；结构等级至少一项 **69/108**（酸度 62 · 单宁 55 · 酒体 52，缺口 39）；香气描述 **74/108**（缺口 34）；物候期 36 · 深层感官数值 36 · 配餐 43 · 适饮温度 38 · VIVC 记录 72；Tier 1/2/3 分别 7/14/15，未强行定级 72。
  - 歧义来源保持缺口：Kerner 的相对 Riesling 比较级、Dolcetto「中等或明显偏低」、Marsanne 的条件表述均不写入结构等级；Airén 等空香气保持「来源未载」。
- **品种探索器与页面诚实化**：
  - `GrapeExplorer.tsx`：移除硬编码玫瑰色芯片，统一令牌 `bg-terracotta/20 text-ink`；卡片/对比矩阵缺口显示「来源未载」；新增结构档案筛选（已载/来源未载）、酒体「来源未载」选项；卡片显示「缺口：结构等级未载 / 香气描述未载」徽章与实时结构已载计数。
  - `grapes/index.astro`：H1 改为「{live} 个品种档案」，新增「档案覆盖与数据缺口（诚实口径）」4 张实时覆盖卡；VIVC 计数改为由数据派生；移除「24 个核心」旧口径。
  - `grapes/[id].astro`：标题区补果皮颜色与档案缺口摘要；结构等级来源未载明确标注「来源未载（缺口）」；深层感官雷达仅在存在数值记录时绘制（记录维度 + 数值标注），无感官数据时显示虚线缺口占位；香气与适饮温度缺口均显式说明，不生成占位值。
- **栽培与酿造模块页由文章数据派生**（不再手写案例卡）：
  - 两个模块页从 12 章文章的 `scientific_principles` 派生「机制原理速览（72 条）」可展开列表（含原文跳转，每条原理逐字取自数据）；页头显示原理/参考资料/数据点 provenance 计数。
  - `viticulture/index.astro`：删除硬编码 9 产区案例数组；典型风土案例从 `VT-012` 正文小节标题派生（9 产区 + 综合洞察），锚点 `slugify()` 与 `[id].astro` 完全一致，实建验证可达。
  - `winemaking/index.astro`：新增 6 条风格路径（有序步骤）、15 项关键技术（why/how/effect/risk 与适用标签，机制卡）以及 9 产区 + 综合洞察案例（取自 `WM-012`），修复遗留非法类 `bg-vine/15` → `bg-vine/10`。
- **内容标准**：`docs/knowledge/CONTENT_STANDARDS.md` 增补品种档案缺口口径、结构等级只收录明确陈述、验收清单两条（缺口显式标注、模块页只从既有文章字段派生）与 `test_content_depth.py` 质量口径。

**修改文件**：`pipelines/grape_coverage.py`（新）、`docs/knowledge/GRAPE_PROFILE_COVERAGE.md`（新）、`apps/site/src/components/GrapeExplorer.tsx`、`apps/site/src/pages/knowledge/grapes/index.astro`、`apps/site/src/pages/knowledge/grapes/[id].astro`、`apps/site/src/pages/knowledge/viticulture/index.astro`、`apps/site/src/pages/knowledge/winemaking/index.astro`、`docs/knowledge/CONTENT_STANDARDS.md`、`tests/test_content_depth.py`（新，16 项）。同期自动化 Radar 采集快照单独提交 `7c2ba9b`（37 条、4 源、质量门 4/4 pass）。

**验证**：
- `python3 pipelines/grape_coverage.py --check` OK · `pipelines.cli validate` OK · `pipelines.cli radar-quality --check` 4/4 pass · Python 测试 **482/482** OK。
- `astro check` 0 错误（8 hints）· `SITE_BASE=/uWine npm run build` 构建 **569 页** · 内链 **26,590** 条 0 断链 · 站内单测 10/10。
- 构建产物：`/knowledge/grapes/` 渲染覆盖卡；`/knowledge/grapes/dolcetto/` 显示结构/香气缺口与雷达虚线占位；`/knowledge/grapes/cabernet-sauvignon/` 保留完整雷达与记录维度；栽培/酿造模块页分别渲染 72 条原理、9+1 案例与 6 路径/15 技术，20 个案例锚点在 VT-012/WM-012 原文页全部命中。
- Playwright 明/暗 × 2 视口（1440/390）× 4 页面（品种库、Dolcetto 详情、栽培、酿造）= 16 组合：横向溢出 0、JS 错误 0、`href="#"` 0、预期内容标记全部命中。

---

## R27 — Atlas 产区档案七字段 + 地图回退与移动端（2026-12-21）✅

**依据**：提示词 04/06（Atlas 产区档案）；计划第 6 轮。

**完成**：
- **Atlas 单一事实源**（新增 `apps/site/src/lib/atlas.ts` + `components/AtlasProfileSummary.astro`）：
  - 统一七字段模板 `geo / climate / soil / grapes / wineries / sources / precision`（地理坐标、气候、土壤、主要品种、酒庄、数据来源、精度与核验），三态 `已载 / 含待核 / 缺口`。
  - 缺口判定 `来源未载（缺口）`；`CAVEAT_RE` 识别原文限定语（待核/待补/待查/待官方/未列明/未载/未注明/资料未给/不详/非官方/示意 等），遇到即降为「含待核」，不得当已证实。
  - 酒庄字段仅经可解析父级计数；国家页不编造国家级风土，品种由下属大区/法定产区聚合并标注「非国家级完整品种清单」，酒庄按下属范围列出或显示「酒庄收录：暂无（缺口）」；国家页无地图，四维风土按概览字段列示缺口。
  - 精度字段合并坐标核验状态、示意轮廓（非官方边界）与档案核验状态。
- **覆盖度总表**：`buildAtlasCoverage()` 实时统计全部 339 实体（122 产区 · 132 法定产区 · 26 国家 · 59 酒庄）七字段完整度，渲染在 `/atlas/` 首页；`tests/test_atlas.py` 与 Node 单测双向核对总数与原始坐标核验数（157 verified）。
- **详情页改造**：`atlas/[id].astro` 渲染七字段摘要（`AtlasProfileSummary`）与四维风土卡片（含缺口虚线样式、待核徽章），旧粉红芯片改 `bg-terracotta/20 text-ink`；`atlas/country/[id].astro` 重写为递归下属大区/法定产区聚合 + 黄页式酒庄范围列表 + 缺口文案；删除未用 `countryWineries`。
- **地图健壮性与移动端**（`AtlasMap.tsx`、`atlas/index.astro`、`atlas/[id].astro`）：
  - 新增 `base` 属性与 `normalizeBase()`/`entityUrl()`，所有弹窗与轻量列表链接带站点子路径，修复旧回退列表 `${r.id}/` 相对链接缺 `/atlas/` 前缀问题。
  - 加载失败（动态 import 失败/WebGL 不可用）与 12 秒看门狗超时统一进入轻量列表回退：按国家分组列出 254 条产区/法定产区（已核验/待复核标注）与 59 家酒庄样板，全部可点击；重试按钮离线时提示恢复联网，联网后整页重载（规避浏览器对已失败动态 import 的文档级缓存）；同时保留手动「轻量模式」入口与「加载地图引擎」返回。
  - 移动端地图高度改为 `h-[380px] sm:h-[520px]`；spinner 尊重 `motion-reduce`；新增 `<noscript>` 提示。
  - 首页地图岛屿传入 `wineries={wineriesLite}` 与 `base`，支持酒庄图层与覆盖度表。
- **测试**：新增 `tests/test_atlas.py`（19 项：种子计数 339/122/132/26/59、坐标与风土覆盖、4 条 terroir-ext 回填、国家无国家级风土、酒庄父级解析与 pending、来源契约、地图 base/回退/看门狗、构建后 339 页七字段与无 `undefined/NaN`、无内部 `src-` 编号泄漏）；新增 `apps/site/tests/atlas.test.ts`（7 项 Node 测试：七字段导出、文本分类、勃艮第完整档、巴罗洛/基安蒂含待核、Delampa 缺口、法国/意大利国家级聚合、覆盖度与原始核验坐标一致）；来源字段不再在可见文本输出 `src-wikidata` 编号（由 `test_knowledge.py` 全站守卫捕获并修复）。
- **文档**：`docs/knowledge/CONTENT_STANDARDS.md` 第 5 节补 Atlas 七字段与缺口/国家聚合/地图回退口径，第 9/10 节补 `test_atlas.py` 与 R27 实测计数。

**修改文件**：`apps/site/src/lib/atlas.ts`（新）、`apps/site/src/components/AtlasProfileSummary.astro`（新）、`apps/site/src/components/AtlasMap.tsx`、`apps/site/src/pages/atlas/index.astro`、`apps/site/src/pages/atlas/[id].astro`、`apps/site/src/pages/atlas/country/[id].astro`、`apps/site/tests/atlas.test.ts`（新）、`tests/test_atlas.py`（新）、`docs/knowledge/CONTENT_STANDARDS.md`、`docs/audit/ITERATION_LOG_2026-12.md`。

**验证**：
- `python3 -m unittest discover -s tests` **501/501** OK · `pipelines.cli validate` OK · `astro check` 0 错误（8 hints）· `SITE_BASE=/uWine npm run build` 构建 **569 页** · `scripts/check_links.py` **27,008** 内链 0 断链 · `npm test` **17/17** OK。
- 构建产物：339 个实体详情页均含 `data-atlas-profile` 且恰为 7 个 `data-atlas-field`；`/atlas/` 覆盖度表 339 实体实时聚合（地理坐标 157 已核验、其余 182 待复核；气候/土壤含待核按原文口径计数）；无 `undefined`/`NaN`、无 `href="#"`。
- Playwright 明/暗 × 2 视口（1440/390）× 6 页面（Atlas 首页/勃艮第/基安蒂经典/Delampa 酒庄/意大利/葡萄牙）= 24 组合：横向溢出 0、JS 错误 0、七字段完整、地图画布加载且高度 520/380；断网 chunk 场景自动回退 254 产区 + 59 酒庄链接全部合法；离线重试提示生效，联网重试 reload 后地图恢复；地图 chunk 挂起时看门狗 12.5 秒触发回退。

---

## R28 — AI 侍酒师：六大能力入口诚实分层 + 推荐解释四字段（2026-12-21）✅

**依据**：提示词 07（AI 侍酒师）；计划第 7 轮。验收：六大能力入口明确区分已交付规则引擎与规划中模型对话；推荐解释字段（数据来源/规则/置信度/缺口）；30+ 用例测试。

**完成**：
- **六大能力入口单一事实源**（`pipelines/sommelier/advisor.py` 新增 `SOMMELIER_CAPABILITIES`，随 `build_advice_payload()` 导出到 `sommelier-advice.json`）：
  - 5 项**已交付**（`status: delivered`）：智能选酒推荐（rules，`recommend`）、餐酒搭配实验室（rules，`pairing`）、侍酒与品鉴（rules，`service` + `tasting`）、诗酒表达（rules，`poetry`）、酒窖/酒标/学院（local，`cellar` + `label` + `academy`）；并集覆盖全部 8 个现有模式。
  - 1 项**规划中**（`status: planned`，`规划中 · 模型对话`）：自然语言对话与酒标识别（`model-dialogue`，engine `model`，`modes: []`，`当前不可用`）；明确边界「模型服务配置」「API 密钥管理」「OCR / 视觉识别」「云同步」尚未配置，不模拟对话或识别结果。
- **推荐解释引擎**（`pipelines/sommelier/recommendation.py` 新增 `EXPLANATION_META`、`build_recommendation_explanation()`；`recommend_wines()` 为每条结果附加 `explanation` 字段，加法式扩展不破坏既有返回结构）：
  - **数据来源**：区分 `grape`（`data/seed/grapes.json / grapes-*.json`）与 `appellation`（`data/seed/appellations-*.json` / `attributes.styles`），附参与字段清单与「不含具体酒款、年份、价格、评分或奖项」口径声明。
  - **规则**：五维逐一输出偏好、候选实际值、权重、得分、状态（`matched / partial / mismatch / neutral-unselected / neutral-missing`，中文标签由导出元数据提供）与解释文本；未选偏好按中性 0.50、候选缺字段按中性 0.50 并计入缺口。
  - **置信度**：确定公式 `0.6 × (有数据维度 / 5) + 0.4 × (已选偏好 / 5)`，阈值 ≥0.80 高 / ≥0.65 中 / 其余低；显式披露「只表示匹配依据充分度，不是酒款品质评分，也不是统计概率」。
  - **缺口**：逐维缺失/未选偏好列表 + 3 条全局口径缺口（无具体酒款、未接入大语言模型/无外部数据、匹配度非品质/性价比）。
- **TS 同构镜像**（新增 `apps/site/src/lib/sommelier-explain.ts`）：`buildRecommendationExplanation(wine, prefs, meta, weights?)` 只实现确定性打分与文本格式化，标签/权重/阈值/口径全部读取导出的 `recommendation_explanation` 元数据，不手写第二份状态；`lib/data.ts` 扩展 `SommelierCapability` 与 `SommelierAdvice` 类型及默认值。
- **Web UI 诚实呈现**：
  - `SommelierApp.tsx`：顶部新增「六大能力入口 · 快捷切换」网格（直接读取 `advice.capabilities`）；5 个已交付卡片可点击切换至对应模式，规划中卡片为不可点击虚线 `div`（`aria-label="规划中能力：…"`，显示「规划中 · 模型对话」「当前不可用：仅保留规划说明，不模拟对话或识别结果」）；每条推荐新增默认展开的「推荐解释：数据来源 / 规则 / 置信度 / 缺口」四字段面板，实时调用 `buildRecommendationExplanation()`。
  - `/sommelier/` 服务端页面：新增「六大能力入口：已交付规则引擎 vs 规划中模型对话」两栏列表（5 项已交付 / 1 项规划中），能力边界列表补四字段说明，下一步规划文案统一为「规划中 · 模型对话」。
- **文档与矩阵**：
  - `docs/sommelier/AI_SOMMELIER_PLAN.md` 升级至 2.0 / 2026-12-21：候选数修正为 247（108 品种 + 139 产区）、六大能力入口矩阵（交付 vs 规划）、四字段推荐解释与置信度公式、诚实边界表。
  - `docs/product/feature-status.yaml`：`last_updated` → 2026-12-21；`recommendation-engine` 候选口径修正为 247；新增 `recommendation-explanation`、`six-capability-entries`（completed/verified）；更新 `ai-sommelier-integration`、`label-interpretation`、`real-llm-chat` 的诚实边界。修复 `scripts/generate_feature_status.py` 的 `Feature` 接口缺少 YAML 既有字段 `resolution_note?: string` 导致生成文件类型报错的问题（`astro check` 回到 0 错误），重新生成 `feature-status.generated.ts`。
- **测试**：新增 `tests/test_sommelier_r28.py`（45 项：元数据权重/阈值/状态标签、四字段结构、品种与产区来源、稀疏候选 `appellation-rutherglen` 缺字段缺口、未选偏好、partial/mismatch 得分、甜度 0.3/0.7/1.0 与配餐 0.8、自定义权重回显、全部 247 候选规则/缺口守恒、`recommend_wines` 附带解释与独立调用一致、六大能力交付/规划分层与 8 模式覆盖、载荷与镜像一致、页面/文档/特性矩阵契约、禁用字符串与 WCAG 下限）；新增 `apps/site/tests/sommelier-explain.test.ts`（11 项 Node 测试，与 Python 夹具同值）。

**修改文件**：`pipelines/sommelier/advisor.py`、`pipelines/sommelier/recommendation.py`、`data/seed/sommelier-advice.json`、`apps/site/public/data/sommelier-advice.json`、`apps/site/src/lib/data.ts`、`apps/site/src/lib/sommelier-explain.ts`（新）、`apps/site/src/components/SommelierApp.tsx`、`apps/site/src/pages/sommelier/index.astro`、`docs/sommelier/AI_SOMMELIER_PLAN.md`、`docs/product/feature-status.yaml`、`scripts/generate_feature_status.py`、`apps/site/src/lib/feature-status.generated.ts`、`tests/test_sommelier_r28.py`（新）、`apps/site/tests/sommelier-explain.test.ts`（新）、`docs/audit/ITERATION_LOG_2026-12.md`。

**验证**：
- `python3 -m pipelines.cli validate` OK · Python 测试 **546/546** OK（501 + 45）· 站内 Node 测试 **28/28** OK（17 + 11）。
- `astro check` 0 错误（8 hints）· `SITE_BASE=/uWine npm run build` 构建 **569 页** · `scripts/check_links.py` **27,008** 内链 0 断链。
- 构建产物：`/sommelier/index.html` 含六大能力入口章节（5 已交付 / 1 规划中）、推荐解释四字段与「未接入大语言模型」诚实说明；`id="capabilities-heading"` 全页唯一。
- Playwright 明/暗 × 2 视口（1440/390）共 4 组合：5 个已交付能力按钮 + 1 个规划中不可点击卡片、规划中卡片无按钮、`aria-label` 命中；点击「餐酒搭配实验室」切换 `#panel-pairing` 且 `aria-selected=true`；应用「牛排晚餐」并点击「获取推荐」后，默认展开的推荐解释显示数据来源/规则/置信度/缺口且命中品种来源与规则文本；横向溢出 0、JS 错误 0。

---

## R29 — 品鉴实验室：结构化品鉴四段 + 版本化导入导出 + 报告与偏好画像样本护栏（2026-12-21）✅

**依据**：提示词 08（品鉴实验室）；计划第 8 轮。验收：结构化品鉴（视觉/香气/口感/余味）、JSON 导入导出、品鉴报告、偏好画像样本不足提示；本地数据兼容测试 + 导入导出测试。

**完成**：
- **数据层抽离**（新增 `apps/site/src/lib/tasting-lab.ts`，纯函数、无 DOM/网络/存储副作用）：结构化品鉴单一类型与词表（视觉：澄清度/浓度/颜色；香气：强度/家族多选/备注；口感：甜度/酸度/单宁/酒体/备注；余味：长度/备注），旧数据清洗只保留已知词表值，未知值丢弃而不是猜测。
- **本地数据兼容**：存储键保持 `uwine-tasting-records-v1`（不改变既有用户数据的读取位置）；解析同时接受 v1 裸数组、v2 信封与 v3 信封 `{schemaVersion:3, exportedAt, records}`；坏 JSON、未知变量 id、非法条目逐条丢弃，不抛出、不补造。
- **JSON 导入/导出**：导出统一 v3 信封；导入逐条校验（变量 id 必须在 12 变量内、日期格式、内容非空、重复 id 跳过），返回 `accepted/skipped/error` 并在 UI 明示跳过原因；导入合并幂等（同一文件重复导入不再新增）。
- **品鉴报告**：由本机记录确定性汇总（总数、已做/设计中、四段完整数、分段覆盖、变量分布、逐条明细、场景/观察/结论），可预览并以 Markdown 下载；报告带固定披露「不构成客观品质评分、医疗建议或购买建议；未填字段标为「未填」，不推断缺失数据」。
- **偏好画像样本护栏**：少于 5 条记录拒绝生成（显示「样本不足（n / 5）」）；达到 5 条但无结构化字段同样拒绝并说明；达标后只统计已填字段（甜度/酸度/单宁/酒体/余味长度），带「个人记录统计，不是客观品质评价」披露。
- **UI 与无障碍**：表单新增四段 `fieldset`（所有字段可留空，未填显示「未填」）；记录列表逐段摘要与 4 段填充数；比较视图补充结构化品鉴行；报告与画像为独立 `section`（`aria-label`）并带 `role="status"` 提示；保留存储不可用显式告警、编辑/删除确认、按变量筛选。

**修改文件**：`apps/site/src/lib/tasting-lab.ts`（新）、`apps/site/src/components/TastingLab.tsx`、`apps/site/tests/tasting-lab.test.ts`（新）、`tests/test_tasting_r29.py`（新）、`docs/product/feature-status.yaml`、`apps/site/src/lib/feature-status.generated.ts`、`docs/design-system.md`、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：`/discovery/`（品鉴实验室）表单新增「结构化品鉴（视觉 / 香气 / 口感 / 余味）」区块；记录卡片显示分段摘要；新增「个人品鉴报告」与「个人偏好画像（样本阈值 5 条）」两个区块；导入/导出提示补充 schema v3 与旧版兼容说明。

**测试**：
- `pipelines.cli validate` OK · Python **558/558** OK（546 + 12）。
- 站内 Node **55/55** OK（28 + 27）：v1/v2/v3 读取、未知变量丢弃、结构化清洗、导入去重/非法日期/空内容/幂等、报告计数与覆盖、画像三态（不足/无结构化/就绪）、导出信封往返。
- `astro check` 0 错误 0 警告（10 hints）· `SITE_BASE=/uWine npm run build` **569 页** · `scripts/check_links.py` **27,008** 内链 0 断链。
- Playwright 明/暗 × 2 视口（1440/390）共 4 组合 × 16 项 = **64/64 通过**：结构化记录保存与 4 段摘要、导出 v3 且保留结构化字段、v2 信封与 v1 裸数组导入成功、重复导入跳过、坏 JSON 显式报错、报告披露与逐条明细、3 条时画像样本不足、导入补足 5 条后画像就绪、横向溢出 0、JS 错误 0。

**内容质量检查**：无虚构酒款/评分/奖项/香气识别结论；所有未填字段显示「未填」，无自动推断；报告与画像均带个人感知声明；无网络请求、无模型调用、无 API 密钥字段。

**遗留问题**：无 CSV 导入导出；导入为合并模式，无冲突预览；比较视图无差异高亮；画像阈值固定为 5 条（未提供用户自选）。

**下一轮**：R30 SEO/JSON-LD/sitemap。

---

## R30 — 布局与 SEO 统一：标题/描述、canonical、Sitemap、robots、OG、JSON-LD（2026-12-21）✅

**依据**：提示词 11（布局/SEO）；计划第 9 轮。验收：统一标题/描述、canonical、Sitemap、robots、OG、JSON-LD、内部链接；静态页入搜索；SEO 测试通过 + 构建产物检查。

**完成**：
- **SEO 单一事实源**（新增 `apps/site/src/lib/seo.ts`，纯函数）：`normalizeBase` / `normalizeSiteUrl` / `canonicalUrl` / `contentUrl` / `pageTitle`，以及 `organizationSchema` / `webSiteSchema` / `breadcrumbListSchema` / `articleSchema` / `definedTermSchema`；全部输出绝对 URL，绝不声明 `aggregateRating`、`review`、`Offer`、`availability`、`Event` 等未真实拥有的富结果。
- **Canonical 统一**：`canonicalUrl` 对目录式路由补尾斜杠（首页 `/uWine` → `/uWine/`），修复首页 canonical 与 Sitemap 不一致；全站 568 个 HTML 页面（不含 404）canonical 唯一且与 Sitemap 568 条一一对应。
- **标题去重**：`pageTitle()` 保证品牌后缀只出现一次（知识文章、资料库详情/索引不再出现「… · uWine Knowledge · uWine」）；构建产物重复标题 0。
- **Open Graph / Twitter 补全**：新增 `og:site_name`、`og:locale`、`twitter:title/description/image/image:alt`、明暗两套 `theme-color`；分享图从外链 Wikimedia 缩略图换成本地授权 hero `images/hero/saint-emilion.jpg`（来源与署名仍标在首页），并支持页面级 `image` 覆盖。
- **JSON-LD 分层**：Organization + WebSite 全站；BreadcrumbList 由 `Breadcrumbs.astro` 自动从真实面包屑生成；知识文章页新增 `Article`（headline/description/url/publisher/isPartOf；`dateModified` 仅在源文章有 `updated_at` 时输出，不编造日期）；葡萄品种页 `DefinedTerm` 的 `inDefinedTermSet.url` 由相对路径修正为绝对 URL。
- **SearchAction 诚实化**：WebSite 的 `potentialAction` 原来指向 `/knowledge/?q=`，但该页并不消费 `q`。现改为全站搜索入口 `?q=`，并在 `SiteSearch.astro` 真正实现 `?q=` 深链（自动打开搜索框、预填、立即出结果），声明与行为一致。
- **robots.txt 生成**：新增 `src/pages/robots.txt.ts`，从部署 origin + base 生成 `Sitemap: https://zhubao315.github.io/uWine/sitemap-index.xml`（不再依赖手写占位域名）。
- **内部链接**：`scripts/check_links.py` 27,008 条内链 0 断链。

**修改文件**：`apps/site/src/lib/seo.ts`（新）、`apps/site/src/layouts/BaseLayout.astro`、`apps/site/src/components/Breadcrumbs.astro`、`apps/site/src/components/SiteSearch.astro`、`apps/site/src/components/KnowledgeArticle.astro`、`apps/site/src/pages/knowledge/[id].astro`、`apps/site/src/pages/knowledge/grapes/[id].astro`、`apps/site/src/pages/knowledge/library/[id].astro`、`apps/site/src/pages/knowledge/library/index.astro`、`apps/site/src/pages/robots.txt.ts`（新）、`apps/site/tests/seo.test.ts`（新）、`tests/test_seo_r30.py`（新）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：全站 `<head>` 元数据完整（标题/描述/唯一 canonical/OG/Twitter/主题色/JSON-LD）；`/robots.txt` 可访问并指向 Sitemap；`/?q=关键词` 直接打开站内搜索。

**测试**：
- `pipelines.cli validate` OK · Python **569/569** OK（558 + 11）· 站内 Node **68/68** OK（55 + 13）。
- `astro check` 0 错误 0 警告（10 hints）· `SITE_BASE=/uWine SITE_URL=https://zhubao315.github.io npm run build` **569 页** · 内链 **27,008** 0 断链。
- 构建产物审计：568 个内容页（404 除外）标题全部唯一、canonical 全部唯一且与 Sitemap 完全一致、1,834 个 JSON-LD 块全部可解析；robots.txt 的 Sitemap 行正确。
- Playwright 明/暗 × 2 视口（1440/390）共 4 组合 × 13 项 = **52/52 通过**：`?q=riesling` 打开搜索并预填、返回雷司令相关结果；首页标题品牌后缀仅一次、canonical 带尾斜杠、OG 图指向本地 hero；知识文章 `og:type=article` 且含 Article + BreadcrumbList、无 rating/review；robots.txt 可访问；横向溢出 0、JS 错误 0。

**内容质量检查**：结构化数据只声明真实实体（无评分、评论、价格、库存、事件）；`dateModified` 缺省即不输出；分享图为已授权本地图片且保留署名；搜索深链与声明行为一致，无「声明了却不工作」的 SEO 承诺。

**遗留问题**：GitHub Pages 项目站点的 robots.txt 位于 `/uWine/robots.txt`（爬虫只读域名根），Sitemap 仍应通过 Search Console 主动提交；无 hreflang（单语站点）；Sitemap 无 `lastmod`（无可靠逐页日期）。

**下一轮**：R31 全球搜索与跨模块关联。

---

## R31 — 全球搜索与跨模块关联：中英文/别名命中、排序、空状态、相关实体组件（2026-12-21）✅

**依据**：提示词 09（全球搜索与跨模块关联）；计划第 10 轮。验收：中英文/别名/术语命中；相关实体推荐组件；搜索空状态；搜索测试、索引计数。

**完成**：
- **搜索匹配单一事实源**（新增 `apps/site/src/lib/search.ts`）：`normalizeSearchText`（NFKC → NFKD → 去组合变音符号 → 小写 → 折叠空白，因此 `Grüner`/`Gruner`/`ＧＲＵＮＥＲ` 等价，中文不受影响）、`tokenizeQuery`、`scoreEntry`、`matchEntries`、`groupByType`、`emptyStateSuggestions`。
  - 多词查询改为**任意顺序 AND**（`nebbiolo barolo` 命中同时含两词的条目），不再要求整串连续匹配。
  - 确定性排序：标题精确 > 标题前缀 > 标题包含 > 仅正文/别名命中，同分保持索引顺序。
- **索引与查询共用同一规则**：`search-index.json.ts` 的 `hay` 全部改为 `normalizeSearchText(...)`，索引与客户端不可能漂移；修复知识条目 URL 缺尾斜杠（`/knowledge/vt-001` → `/knowledge/vt-001/`）；变量补 `chapter_name`；品种的典型产区同时写入中英文名，使 `barolo nebbiolo` 这类跨语言组合可命中。
- **搜索 UI**（`SiteSearch.astro`）直接 `import` 共享匹配器：结果上限 `MAX_RESULTS=24`，新增结果计数行（`共 N 条：品种 3 · 产区 5`，`role="status"`）；无结果时展示**来自真实索引**的建议 chips（每种类型取首个真实条目标题，点击即查询），不再写死可能失效的关键词；`?q=` 深链保持可用。
- **跨模块相关实体组件**（新增 `apps/site/src/lib/related.ts` + `apps/site/src/components/RelatedEntities.astro`）：只按精确 id 从既有档案数据计算 品种/产区/酒庄/知识/情报 五类关联（品种↔典型产区、酒庄↔母产区、知识 `related_entities`、情报 `entities`），每组限 6 条并去重；无数据时不渲染整节，绝不编造关系。接入产区/法定产区/酒庄详情页与品种深度档案页。
- **索引计数**（构建产物，564 条）：法定产区 132 · 产区 122 · 葡萄品种 108 · 酒庄 59 · 新闻 52 · 国家 26 · 知识 24 · 资料库 16 · 页面 12 · 变量 12 · 工具 1。

**修改文件**：`apps/site/src/lib/search.ts`（新）、`apps/site/src/lib/related.ts`（新）、`apps/site/src/components/RelatedEntities.astro`（新）、`apps/site/src/components/SiteSearch.astro`、`apps/site/src/pages/search-index.json.ts`、`apps/site/src/pages/atlas/[id].astro`、`apps/site/src/pages/knowledge/grapes/[id].astro`、`apps/site/tests/search.test.ts`（新）、`apps/site/tests/related.test.ts`（新）、`tests/test_search_r31.py`（新）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：搜索框支持英文/中文/别名/多词查询，结果带类型徽章与计数；无结果时给出可点击的真实条目建议；产区与品种页底部新增「跨模块相关」分组卡片（品种/产区/酒庄/知识/情报）。

**测试**：
- `pipelines.cli validate` OK · Python **583/583** OK（569 + 14）· 站内 Node **88/88** OK（68 + 20）。
- `astro check` 0 错误 0 警告（10 hints）· `SITE_BASE=/uWine SITE_URL=https://zhubao315.github.io npm run build` **569 页** · 内链 **28,133** 0 断链。
- 索引完整性：564 条索引 URL 全部解析到真实页面（0 缺失）；`hay` 全为规范化小写。
- Playwright 明/暗 × 2 视口（1440/390）共 4 组合 × 12 项 = **48/48 通过**：`gruner` 命中 Grüner Veltliner（变音符号无关）、中文「雷司令」命中、多词查询命中、无结果建议 chips 可点击并执行真实查询、计数行播报、波尔多产区页跨模块分组 ≥2 且所有链接均为站内、内比奥罗品种页有跨模块节、横向溢出 0、JS 错误 0。

**内容质量检查**：索引与建议全部来自真实种子/策展数据，无硬编码虚构关键词；跨模块关系仅精确 id 匹配，不推测、不广告；空分组不渲染，组件明示「非人工推荐、非广告」。

**遗留问题**：情报索引上限 300 条（历史归档不全量入搜索）；无搜索词统计/最近浏览；相关实体每组上限 6 条，未提供“查看全部”。

**下一轮**：R32 交叉关系图谱与关系报告。

---

## R32 — 交叉关系：五模块双向链接 + 关系覆盖率报告（2026-12-21）✅

**依据**：提示词 05/06（交叉关系）；计划第 11 轮。验收：品种↔产区↔酒庄↔知识↔情报的双向链接；知识图谱关系报告；关系覆盖测试。

**完成**：
- **双向链接补全**（`apps/site/src/lib/related.ts`）：在 R31 组件基础上新增两条间接关系，并显式标注间接性而非暗示种植/归属：
  - 品种页 → 位于其典型产区的酒庄（detail「位于典型产区」）；
  - 酒庄页 → 母产区的典型品种（detail「母产区典型品种」）。
  - 酒庄页此前只有从属产区与知识引用；现在与品种模块互通。
- **知识页关系修正**：`relatedLink()` 已支持酒庄类型；同时修复 6 处知识链接缺尾斜杠（上一章/下一章、模块首页「阅读全文」、栽培/酿造索引卡片），避免依赖 GitHub Pages 的目录重定向。
- **关系图谱报告**（新增 `pipelines/relation_report.py` + `docs/knowledge/RELATION_REPORT.md`）：从种子与情报数据确定性构图，支持 `--write` / `--check` / JSON 输出。
  - 边类型：品种→典型产区 226 · 酒庄→母产区 59 · 知识→相关实体 100（article 75 / variable 24 / module 1）· 情报→匹配实体 31；去重合计 **416**。
  - 节点：品种 108 · 产区 280 · 酒庄 59 · 知识 24 · 变量 12 · 资料库 16 · 情报 52 · 模块 2。
  - 覆盖：108/108 品种至少连到一个产区；148/280 产区有品种边、22/280 有酒庄边、17/280 有情报边；28/52 情报条目带可解析实体。
  - 孤儿与悬空引用如实统计（当前悬空 **0**；孤儿：产区 118、情报 24，其余模块 0），不做静默丢弃。
  - 明确口径缺口：知识内容以方法论为主，`related_entities` 尚无品种/产区/酒庄的策展引用；不把正文相似度当关系。

**修改文件**：`apps/site/src/lib/related.ts`、`apps/site/src/pages/knowledge/[id].astro`、`apps/site/src/pages/knowledge/viticulture/index.astro`、`apps/site/src/pages/knowledge/winemaking/index.astro`、`apps/site/tests/related.test.ts`、`pipelines/relation_report.py`（新）、`docs/knowledge/RELATION_REPORT.md`（新）、`tests/test_relations_r32.py`（新）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：酒庄详情页新增「跨模块相关」中的品种分组；品种页新增酒庄分组；知识页上一章/下一章与索引链接均为规范目录 URL。

**测试**：
- Python **596/596** OK（583 + 13）· 站内 Node **89/89** OK（88 + 1）· `pipelines.cli validate` OK · `relation_report.py --check` OK。
- `astro check` 0 错误 0 警告（10 hints）· 构建 **569 页** · 内链 **28,264** 0 断链。
- 关系覆盖测试（`tests/test_relations_r32.py` 13 项）：种子节点计数、边去重、所有边目标可解析（悬空 0）、矩阵对称、108/108 品种连产区、情报实体计数守恒、孤儿只含真实 id、报告与数据同步（`--check`）、报告口径声明、间接关系文案与知识页尾斜杠契约。
- Playwright（390px）8/8：酒庄页跨模块节存在且同时含产区+品种分组、品种页含酒庄分组、间接标签正确、知识链接无缺尾斜杠、横向溢出 0、JS 错误 0。

**内容质量检查**：未推断正文相似关系；间接关系文案写明「位于典型产区 / 母产区典型品种」；悬空引用与孤儿节点公开在报告中；无价格、评分、奖项边。

**遗留问题**：118 个产区无任何关系边；24 条情报无匹配实体；知识→品种/产区/酒庄无策展引用（数据缺口）；关系矩阵中知识与其他模块为 0。

**下一轮**：R33 术语与品鉴词表。

---

## R33 — 术语与品鉴词表：中英术语锁、别名匹配、搜索与知识注释联动（2026-12-21）✅

**依据**：提示词 08（术语与品鉴词表）；计划第 12 轮。验收：术语锁扩展、中英别名、搜索/知识注释联动、术语测试。

**完成**：
- **术语数据化**（新增 `data/curated/glossary.json`，51 条）：原知识索引内联的 36 条《一杯酒的变量》术语锁全部保留（定义逐字不变），每条补齐 `id`、`en`、`aliases`、`category`（结构/品鉴/香气/视觉/侍酒/酿造/产区/方法）；新增 15 条常用品鉴与工艺术语（苹果酸-乳酸发酵、酒泥、橡木桶、氧化、还原、侍酒温度、醒酒器、残糖、混酿、单一品种、垂直品鉴、水平品鉴、法定产区、老藤、收敛感）。定义只描述感官与方法，不含价格、评分或奖项。
- **匹配单一事实源**（新增 `apps/site/src/lib/glossary.ts`）：规范化（大小写/全半角/变音符号无关）、中文名/英文名/别名三路匹配、拉丁词边界（`oak` 不命中 `cloak`）、按首次出现去重排序、稳定锚点 `glossary-<id>`。`data.ts` 新增 `getGlossary()`。
- **知识注释联动**：知识文章页从标题、摘要、正文与核心概念自动匹配术语（只提示同名术语，明确声明「不代表逐段注解」），逐条给出中英名、定义与跳转到术语表锚点的链接。
- **搜索联动**：术语进入全站搜索索引（`type: '术语'`，URL 指向 `knowledge/#glossary-<id>`），中文、英文与别名均可命中；同时改进排序：`sub` 行（英文名/别名所在）精确或前缀命中高于仅正文命中，`tannin` 查询下术语条目排在泛提及文章之前。
- **知识索引页重构**：术语表由内联数组改为 `getGlossary()` 渲染，新增英文名列、分类徽章、每行稳定锚点（`scroll-mt` 防吸顶遮挡），标题改为「品鉴术语表（中英对照 · 统一口径）」。

**修改文件**：`data/curated/glossary.json`（新）、`apps/site/src/lib/glossary.ts`（新）、`apps/site/src/lib/data.ts`、`apps/site/src/lib/search.ts`、`apps/site/src/pages/knowledge/index.astro`、`apps/site/src/pages/knowledge/[id].astro`、`apps/site/src/pages/search-index.json.ts`、`apps/site/tests/glossary.test.ts`（新）、`apps/site/tests/search.test.ts`、`tests/test_terminology.py`（改为数据驱动）、`tests/test_glossary_r33.py`（新）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：`/knowledge/` 术语表 51 条中英对照、分类徽章、可锚点引用；知识文章页新增「本篇术语 N 条」；全站搜索可用英文名或别名找到术语并跳转到对应锚点。

**测试**：
- Python **607/607** OK（596 + 11）· 站内 Node **101/101** OK（89 + 12）· `pipelines.cli validate` OK。
- `astro check` 0 错误 0 警告（10 hints）· 构建 **569 页** · 内链 **28,559** 0 断链。
- Playwright 明/暗 × 2 视口（1440/390）共 4 组合 × 11 项 = **44/44 通过**：术语表锚点存在且含英文名、术语行 ≥45、搜索 `tannin` 与别名 `MLF` 命中、点击结果跳转到 `#glossary-tannin`、文章术语区存在且链接全部指向术语锚点、注释免责声明存在、横向溢出 0、JS 错误 0。

**内容质量检查**：原 36 条定义逐字保留；新增定义基于通用酿酒/品鉴概念，无虚构数据、无评分/价格/奖项；术语匹配明确标注自动匹配边界，不把同名术语当作逐段语义注解。

**遗留问题**：术语无分类筛选 UI；英文别名仅用于匹配，未展示为独立列；术语与 12 变量条目之间未建立交叉引用。

**下一轮**：R34 Radar 页面体验。

---

## R34 — Radar 页面体验：可筛选情报浏览器 + 时间线/实体/来源分组（2026-12-21）✅

**依据**：提示词 02（Radar 页面体验）；计划第 13 轮。验收：重要情报、地区/酒庄/市场分组、筛选、时间线；移动端/键盘测试。

**完成**：
- **纯逻辑层**（新增 `apps/site/src/lib/radar.ts`）：`filterRadarItems`（查询词跨标题/摘要/来源/中英实体名 AND 匹配，实体/来源/重点筛选）、`groupRadarItems`（时间线按发布日倒序；关联实体；来源）、`entityOptions` / `sourceOptions` / `radarStats` / `isFocusItem` / `itemDay`。
  - **不发明重要性评分**：S1–S4 等级与核验状态原样展示；唯一启发式「重点线索」= 有条目匹配到站内实体 **且** 有中文简述，并在 UI 中明示「只是可定位性提示，不代表重要性、品质或可信度评级」。
- **Radar 浏览器岛**（新增 `apps/site/src/components/RadarExplorer.tsx`，`client:load` 接入 `/radar/`）：搜索框、关联实体下拉、来源下拉、重点线索开关、三种分组按钮（`aria-pressed`）、清除筛选、实时计数（`role="status" aria-live="polite"`）、分组区块、空状态与重置。
  - 条目卡片保留标题、中文简述、来源媒体、发布日期、S1–S4/状态徽章、来源类型与权威等级（来自来源注册表）、实体 chips（国家走 `/atlas/country/`，其余 `/atlas/<id>/`）。
  - **市场分组诚实处理**：现有数据没有市场维度，因此不提供该分组，页面明示「不拿来源媒体冒充市场」。
- **Radar 首页精简**：原服务端按日列表由岛替代（`RadarExplorer` 默认时间线仍按日分组），质量快照、信号分级表、合成信号演示区保持不变；两处既有 UI 契约测试改为检查新组件（国家链接规则与来源徽章语义仍被守卫）。

**修改文件**：`apps/site/src/lib/radar.ts`（新）、`apps/site/src/components/RadarExplorer.tsx`（新）、`apps/site/src/pages/radar/index.astro`、`apps/site/tests/radar.test.ts`（新）、`tests/test_radar_r34.py`（新）、`tests/test_radar_entities.py`、`tests/test_radar_quality.py`、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：`/radar/` 可在同一份数据上搜索、按实体/来源过滤、只看可定位线索，并在时间线 / 关联实体 / 来源之间切换；移动端单列、控件可键盘操作。

**测试**：
- Python **617/617** OK（607 + 10）· 站内 Node **113/113** OK（101 + 12）· `pipelines.cli radar-quality --check` OK。
- `astro check` 0 错误 0 警告（12 hints）· 构建 **569 页** · 内链 **28,571** 0 断链。
- Playwright 明/暗 × 2 视口（1440/390）共 4 组合 × 11 项 = **44/44 通过**：岛挂载、默认时间线、键盘（聚焦 + Enter）切换分组、实体分组渲染、实体筛选收窄（37 → 7）、无结果空状态、清除筛选恢复 37 条、重点线索筛选后徽章与条目一致、实体 chip 站内链接、横向溢出 0、JS 错误 0。

**内容质量检查**：不使用虚构的重要性分数或市场分类；等级/状态/权威等级全部原样透传；无网络请求、无本地存储写入；重点线索定义显式披露。

**遗留问题**：无服务端筛选（静态站，筛选状态不进入 URL）；无收藏/已读状态；情报条目无酒庄级实体（当前实体只有国家/产区）。

**下一轮**：R35 性能与 JS 预算。

---

## R35 — 性能与 JS 预算：真实构建体积门禁 + 按需加载规则 + reduced-motion 加固（2026-12-21）✅

**依据**：提示词 07（性能与 JS 预算）；计划第 14 轮。验收：首页/地图/CSS 体积检查、按需加载、reduced-motion 回归；构建体积记录、无回归。

**完成**：
- **体积预算脚本**（新增 `scripts/js_budget.py`）：直接测量 `apps/site/dist` 的真实产物，输出 JSON / Markdown，支持 `--write`、`--check`（预算 + 按需加载）、`--check-report`（额外校验报告是否过期）。
  - 预算定义在 `docs/performance/js-budget.json`：JS 总量 1600 KB、CSS 48 KB、最大单块 1150 KB、React 共享块 230 KB，以及各岛上限（SommelierApp 70 / TastingLab 40 / RadarExplorer 12 / AtlasMap 20 / GrapeExplorer 15 / VariableExplorer 8 / SiteSearch 8 / UserProfileSetup 15）。
  - 当前实测（2026-12-21）：JS 总量 **1466.7 KB**（13 块）、CSS **37.1 KB**、最大单块 maplibre-gl **1100.7 KB**、React 共享块 210.5 KB、SommelierApp 62.7 KB、TastingLab 31.8 KB、RadarExplorer 7.7 KB。
- **按需加载规则（机器强制）**：重岛只允许出现在所属页面（TastingLab 仅 `/discovery/`、SommelierApp/UserProfileSetup 仅 `/sommelier/`、RadarExplorer 仅 `/radar/`、GrapeExplorer 仅品种库、VariableExplorer 仅框架页）；`maplibre-gl` 任何页面都不得直接引用——AtlasMap 通过动态 `import('maplibre-gl')` 在视口到达后才加载，569 个页面实测 0 违规。
- **CI 门禁**：`.github/workflows/ci.yml` 在构建后新增 `python3 ../../scripts/js_budget.py --dist dist --check`，超预算或重岛错页即失败。
- **Reduced motion 加固**（`global.css`）：在原有 0.01ms 过渡/动画基础上增加 `animation-iteration-count: 1 !important`，让无限循环的 spinner/pulse 在减少动态偏好下只播放一帧。
- **体积报告**（`docs/performance/JS_BUDGET.md`）：记录预算、实测、按需加载归属表与逐块体积，可随时 `--check-report` 验证与产物同步。

**修改文件**：`scripts/js_budget.py`（新）、`docs/performance/js-budget.json`（新）、`docs/performance/JS_BUDGET.md`（新）、`.github/workflows/ci.yml`、`apps/site/src/styles/global.css`、`tests/test_performance_r35.py`（新）、`docs/audit/ITERATION_LOG_2026-12.md`。

**测试**：
- Python **627/627** OK（617 + 10）· 站内 Node **113/113** OK · `pipelines.cli validate` OK · `js_budget.py --check` OK。
- `astro check` 0 错误 0 警告（12 hints）· 构建 **569 页** · 内链 **28,571** 0 断链。
- 预算测试（10 项）：临时产物上的体积计算、重岛错页违规检测、超预算标记、报告确定性、当前构建全部达标、MapLibre 动态 import、reduced-motion 迭代次数、CI 步骤顺序。
- Playwright reduced-motion 冒烟（明 1440 首页 / 暗 390 Radar / 明 390 品鉴实验室）：过渡时长均 ≤ 0.001s、横向溢出 0、JS 错误 0。

**内容质量检查**：预算基于真实构建产物而非估计；不通过删除内容或懒加载首屏关键交互来“达标”；重岛归属与动态 import 均有机器规则。

**遗留问题**：MapLibre 单块仍占 JS 总量约 75%（地图引擎本身）；未设置 CI 体积趋势历史（仅当前基线）；未做 Lighthouse/真实设备测量。

**下一轮**：R36 数据治理。

---

## R36 — 数据治理：Schema 版本登记、数据字典、来源与许可、事实-推断分层（2026-12-21）✅

**依据**：提示词 12（数据治理）；计划第 15 轮。验收：Schema 校验与治理测试。

**完成**：
- **Schema 版本登记**（新增 `docs/governance/schema-registry.json`）：13 个 Schema 全部登记 id / 路径 / 语义版本 / 状态 / 消费者；治理脚本强制「磁盘上每个 schema 都已登记」「版本为 semver」「id 与路径唯一」「JSON Schema 元校验通过」。
- **数据字典**：`GOVERNANCE_REPORT.md` 第 2 节由 Schema 自动生成（顶层字段、类型、是否必填、说明），不手工维护。
- **知识文章 Schema 校正**（`schemas/knowledge-article.json` 1.0.0 → 1.1.0）：按真实种子修正图示 id 模式与必填项（id/title_zh/status）、补充 `status/src/alt/caption`、参考资料类型枚举补 `assessment_report`/`regulatory`、关联实体类型补 `module`/`library` 等真实取值、数据点补 `provenance` 枚举。24 篇知识文章现在全部通过校验（此前 24/24 不匹配）。
- **治理审计脚本**（新增 `scripts/governance_check.py`，`--write` / `--check` / JSON）：
  - 实例校验：14 个来源、16 条资料库内容、24 篇知识文章、37 条最新情报。
  - 来源与许可：每个来源必须有已知 `license_status`（open/restricted/licensed/pending）与非空 `allowed_use`（fact/summary/link/price_observation）；种子/资料引用的 source_id 必须已登记（当前 0 未登记）。
  - 事实-推断分层：枚举封闭（核验状态/许可状态/审核状态/质量等级/provenance）；`verified` 实体必须有 `source_ids`；339 个实体坐标全部声明 `centroid_source`（158 个 manual-approx，55 个「已核验但坐标为近似」如实计数而非隐藏）；96 个知识数据点全部声明 provenance（74 cited / 16 institution / 6 unverified）；公开数据不得含邮箱/电话/微信（当前 0）。
- **CI 门禁**：`.github/workflows/ci.yml` 在测试前执行 `python3 scripts/governance_check.py --check`。

**修改文件**：`scripts/governance_check.py`（新）、`docs/governance/schema-registry.json`（新）、`docs/governance/GOVERNANCE_REPORT.md`（新）、`schemas/knowledge-article.json`、`.github/workflows/ci.yml`、`tests/test_governance_r36.py`（新）、`docs/audit/ITERATION_LOG_2026-12.md`。

**测试**：
- Python **644/644** OK（627 + 17）· `pipelines.cli validate` OK · `governance_check.py --check` OK。
- 治理测试（17 项）：Schema 登记一致性/版本格式/知识 Schema 全量通过、实例计数、来源许可、分层统计守恒（339 实体、96 数据点）、无联系方式泄漏、数据字典必填标记、报告与数据同步、错误检测与 CI 顺序。
- 未跑站点 Playwright：本轮无 UI 变更（仅 Schema/治理/CI）。

**内容质量检查**：Schema 校正只对齐真实数据、不放宽文章 id 等关键约束；许可与核验状态明确正交；近似坐标与未定位文献均计数公开，不以「已核验」掩盖。

**遗留问题**：`source_ids` 目前只有 2 个来源被种子/资料直接引用（其余来源用于情报采集）；实体坐标 46% 为人工近似（无官方边界数据）；知识数据点 6 条 unverified 仅靠 UI 标签提示。

**下一轮**：R37 仓库工程与文档。

---

## R37 — 仓库工程与文档：README 双语状态块、CHANGELOG、ROADMAP、CONTRIBUTING 对齐现状（2026-12-21）✅

**依据**：提示词 10（仓库工程）；计划第 16 轮。验收：文档链接检查、与实际页数/测试数一致。

**完成**：
- **文档一致性脚本**（新增 `scripts/docs_check.py`）：一是检查根目录与 `docs/**/*.md` 的全部相对 Markdown 链接（跳过 http/mailto/锚点，忽略代码块）；二是维护 README 中英双语的 `<!-- STATUS:BEGIN -->` 状态块，数值全部来自真实仓库：Python 测试数、站点 Node 测试数、品种 108、产区/法定产区/国家 280、酒庄 59、Schema 13、12 变量、术语 51、侍酒师候选 247，以及有构建产物时的静态页面数 569。`--check` 在断链或状态块过期时失败。
- **README 双语修正**：删除过时的「6 个核心页」表述，改为任务导向六入口 + Docs/About/404；两版 README 插入同一状态块。
- **ROADMAP**：P1 的「six core pages」更新为当前任务导向 IA 与 569 个静态页面（2026-12-21）。
- **CHANGELOG**：Unreleased 新增「2026-12: 20-round product optimization (R22–R41, in progress)」，按轮次概述导航/设计令牌/内容标准/Radar 质量/品种覆盖/Atlas/侍酒师/品鉴实验室/SEO/搜索与关系/术语/Radar 浏览器/性能预算/数据治理。
- **CONTRIBUTING**：新增生成物同步命令（治理、关系报告、品种覆盖、JS 预算、文档状态块）与 PR 前置检查。
- **CI**：站点构建后执行 `python3 ../../scripts/docs_check.py --dist dist --check`。

**修改文件**：`scripts/docs_check.py`（新）、`README.md`、`README.zh-CN.md`、`CHANGELOG.md`、`ROADMAP.md`、`CONTRIBUTING.md`、`.github/workflows/ci.yml`、`tests/test_docs_r37.py`（新）、`docs/audit/ITERATION_LOG_2026-12.md`。

**测试**：
- Python **657/657** OK（644 + 13）· `pipelines.cli validate` OK · `docs_check.py --dist apps/site/dist --check` OK。
- 文档测试（13 项）：全库相对链接 0 断链、双语状态块与真实计数一致、静态测试计数与 unittest discovery 相等、Node 测试计数 >0、指标真实（108/280/59/12/51/569）、README 不再声称 6 页、CHANGELOG/ROADMAP/CONTRIBUTING 已更新、CI 在构建后运行文档检查、断链检测/状态块往返/过期检测的机制测试。
- 未跑 Playwright：本轮无 UI 变更。

**内容质量检查**：状态块由脚本生成而非手写；页数与测试数来自真实产物/源文件；文档链接全量校验；不把规划功能写成已交付。

**遗留问题**：Python 测试数为静态计数（测试中与 discovery 对账）；页面数只在有构建产物时可校验；README 的 v0.0.1 版本号未变。

**下一轮**：R38 CI 与安全加固。

---

## R38 — 工程加固：CI 权限/超时/并发、依赖审计、密钥扫描、Dependabot（2026-12-21）✅

**依据**：提示词 17（工程加固）；计划第 17 轮。验收：CI 全绿、依赖审计。

**完成**：
- **工作流加固**（CI / Link check / Pages / Radar collect 四个工作流）：
  - 每个 job 增加 `timeout-minutes`（10–20 分钟），Link check 补 `concurrency`；
  - 只读工作流 checkout 设置 `persist-credentials: false`；
  - Pages 部署权限从工作流级收窄到 deploy job（`pages: write` + `id-token: write`）；
  - Node 版本统一为 24、Python 统一 3.11（此前 link-check/pages 用 Node 22）；
  - Radar 采集用 `gh workflow run pages.yml` 替代第三方 `benc-uk/workflow-dispatch` action；移除不再需要的 `pull-requests: write`；头部注释改为如实描述「直接提交 main」。
- **依赖治理**：新增 `.github/dependabot.yml`（github-actions / npm / pip 每周）；新增 `requirements-dev.txt`（PyYAML、jsonschema 范围固定），CI 与 Radar 改用 `pip install -r requirements-dev.txt`。
- **依赖审计**（`docs/security/DEPENDENCY_AUDIT.md`）：`npm audit --registry=https://registry.npmjs.org` 实测 **9 个漏洞**（2 low / 3 moderate / 3 high / 1 critical），全部在 Astro 构建链的传递依赖（zod / zod-to-ts），修复需 `astro@7.5.2` 破坏性大版本升级。本轮明确**不做强制升级**，由 Dependabot 跟踪，下一次大版本升级单独评估；本地镜像不实现 audit 接口、未执行 `pip-audit` 的事实如实记录。
- **密钥扫描**（新增 `scripts/security_scan.py`）：扫描工作树中的 GitHub/OpenAI/AWS/Google/Slack 令牌、私钥块与通用 secret 赋值，命中值掩码输出，`--check` 命中即失败；CI 在测试前执行。

**修改文件**：`.github/workflows/ci.yml`、`.github/workflows/link-check.yml`、`.github/workflows/pages.yml`、`.github/workflows/radar-collect.yml`、`.github/dependabot.yml`（新）、`requirements-dev.txt`（新）、`scripts/security_scan.py`（新）、`docs/security/DEPENDENCY_AUDIT.md`（新）、`tests/test_ci_hardening_r38.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**测试**：
- Python **675/675** OK（657 + 18）· `pipelines.cli validate` OK · 治理/关系报告 `--check` OK · `security_scan.py --check`（600 个文件）0 命中 · 文档状态块检查 OK。
- 加固测试（18 项）：工作流权限/并发/超时齐全、无 `pull_request_target`、仅使用 GitHub 官方 actions、Node/Python 版本一致、只读 checkout 不持久凭据、无 `npm install` 且 `run:` 中无 `github.event` 插值、Pages 部署权限作用域、Radar 使用 gh CLI、CI 包含安全与生成物检查、Dependabot 三生态、requirements 范围、审计文档关键事实、密钥扫描器对植入令牌的检测/掩码/退出码。
- 未跑 Playwright：本轮无 UI 变更。

**内容质量检查**：依赖漏洞如实记录而非隐藏；未声称已修复；未声称 Python 依赖已审计；所有命令与结果可复现。

**遗留问题**：npm 传递依赖仍有 1 critical（构建期）；未执行 pip-audit；actions 仍按主版本标签引用（由 Dependabot 更新）；Radar 机器人仍直接推 main。

**下一轮**：R39 商业化路线与功能矩阵。

---

## R39 — 商业化路线与功能矩阵：假设版路线图 + 真实矩阵展示（2026-12-21）✅

**依据**：提示词 10（酒业与商业）；计划第 18 轮。验收：商业模型/定价/目标客户/路线图/功能矩阵诚实标注、文档测试。

**完成**：
- **商业路线图**（新增 `docs/product/COMMERCIAL_ROADMAP.md`）：定位与非目标、五类目标客户与 JTBD、免费/付费边界、与站内一致的四个测试价格假设（Pass ¥19–29/月、Pro ¥49–99/月、Merchant ¥199–499/月/门店起、Estate ¥2,000–5,000/年）、收入顺序、五阶段路线图与定性门槛、功能矩阵映射、风险与合规边界。明确「未验证/未测量」：转化率、留存、CAC、LTV、毛利在没有数据前不填数字。
- **功能矩阵诚实化**：
  - `scripts/generate_feature_status.py` 增加 `--check`，并把生成头的时间戳改为矩阵 `last_updated`（原 `datetime.now()` 使产物不可复现）；CI 在测试前执行 `--check`。
  - `scripts/governance_check.py` 新增功能矩阵审计：模块/功能状态枚举、成熟度 0–10、必填字段、功能 id 全局唯一、`verified=true` 只允许 completed/local-rules-only、planned 不得 verified 且必须有 next_steps、broken/deprecated 必须有 limitations。治理报告新增「功能矩阵诚实标注」章节（8 模块 / 51 项 / 44 项 verified）。
  - 站内「产业合作」页新增「产品与功能矩阵（真实状态）」表，直接读取生成的 `FEATURE_MATRIX`，按模块显示状态、成熟度、已交付/规划中/其它计数（合计 44/51），并声明成熟度为内部自评、不是市场验证。
- **定价一致性**：路线图与产业合作页使用同一组测试价格；测试逐项比对两处价格集合完全一致，防止漂移。

**修改文件**：`docs/product/COMMERCIAL_ROADMAP.md`（新）、`apps/site/src/pages/business/index.astro`、`scripts/generate_feature_status.py`、`apps/site/src/lib/feature-status.generated.ts`、`scripts/governance_check.py`、`docs/governance/GOVERNANCE_REPORT.md`、`.github/workflows/ci.yml`、`tests/test_commercial_r39.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：`/business/` 新增功能矩阵表（8 个模块、真实计数），测试价格仍标注「假设，未验证」。

**测试**：
- Python **687/687** OK（675 + 12）· `pipelines.cli validate` OK · `governance_check.py --check` OK · `generate_feature_status.py --check` OK。
- `astro check` 0 错误 0 警告（12 hints）· 构建 **569 页** · 内链 **28,571** 0 断链。
- 商业/矩阵测试（12 项）：路线图章节完整、两处价格集合一致、未验证标注、无虚构 ARR/MRR/估值/转化率、商业页读取生成矩阵且不手写已交付数字、矩阵审计通过、verified 规则、planned 规则、生成物最新、CI 检查、治理报告章节。
- Playwright 明/暗 × 2 视口（1440/390）共 4 组合 × 8 项 = **32/32 通过**：矩阵表 8 行、合计 44/51、状态文案诚实、成熟度声明、测试价格标注、横向溢出 0、JS 错误 0。

**内容质量检查**：所有价格均标为假设且与页面一致；无虚构收入、融资或用户数据；功能矩阵数字来自单一事实源；未交付能力只写规划中。

**遗留问题**：Phase 0 访谈尚无公开结论；单位经济全部未测量；矩阵成熟度为自评分。

**下一轮**：R40 主题集群、内链与 404。

---

## R40 — 主题集群、内链与 404 恢复体验（2026-12-21）✅

**依据**：提示词 19（内链/主题集群）；计划第 19 轮。验收：主题集群、内链、404、链接测试。

**完成**：
- **主题集群**（新增 `apps/site/src/lib/clusters.ts`）：把 24 篇知识文章按 subcategory 映射到 10 个编辑集群（葡萄藤与栽培、风土与气候、健康与可持续、成熟与采收、人与决策、发酵科学、陈年与质地、稳定与卫生、特色工艺、产区案例）；未映射的子类回落到所属模块集群而不是丢弃；成员按 id 排序、URL 由部署 base 生成，纯函数可测。
- **知识索引页**：新增「主题集群」区块（10 组、24 篇），每组标题回链模块首页，列成员文章；明确「分组是编辑分类，不代表内容相似度评分」。
- **文章页内链**：文章头部下方新增「主题集群」导航（`nav aria-label="主题集群"`），显示集群名与同组其它文章链接，形成 文章 ↔ 集群 ↔ 模块首页 的回路。
- **404 页面**：加 `noindex`（不再让缺失页被索引），恢复入口补齐为 首页 / 学葡萄酒 / 探索产区 / 行业情报 / AI 侍酒师 / 我的酒窖 / 品鉴实验室 / 12 变量框架，并提示 `/` 打开站内搜索。
- **内链验证**：全站 28,683 条内链 0 断链；404 页的每个站内链接都在构建产物中存在。

**修改文件**：`apps/site/src/lib/clusters.ts`（新）、`apps/site/src/pages/knowledge/index.astro`、`apps/site/src/pages/knowledge/[id].astro`、`apps/site/src/pages/404.astro`、`apps/site/tests/clusters.test.ts`（新）、`tests/test_links_r40.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：`/knowledge/` 新增 10 组主题集群；每篇文章页显示所属集群与同组文章；404 页提供 8 个恢复入口与搜索提示。

**测试**：
- Python **698/698** OK（687 + 11）· 站内 Node **121/121** OK（113 + 8）。
- `astro check` 0 错误 0 警告（12 hints）· 构建 **569 页** · 内链 **28,683** 0 断链 · 文档状态块检查 OK。
- Playwright 明/暗 × 2 视口（1440/390）共 4 组合 × 11 项 = **44/44 通过**：集群区块与 10 张卡片、24 个成员链接均为站内、中心页跳转、文章集群导航、同组文章跳转、404 `noindex,follow`、≥7 个恢复链接、横向溢出 0、JS 错误 0。

**内容质量检查**：集群是编辑分类且声明非相似度评分；所有成员链接来自真实文章；404 不再被索引；无占位链接。

**遗留问题**：集群映射写在 TS 常量中（新增 subcategory 需同步）；404 在本地静态预览服务器下不会自动用于未知路径（GitHub Pages 会）。

**下一轮**：R41 全量回归与最终验收。

---

## R41 — 全量回归与最终验收（2026-12-21）✅

**依据**：总控任务书（第 20 轮）。验收：FINAL_ACCEPTANCE + 全绿 CI。

**完成**：
- 对 R22–R41 全部生成物与工作流做一次全量回归：数据校验、全部 Python/Node 测试、类型检查、生产构建、内链、JS/CSS 预算、文档状态块、数据治理、关系图谱、品种覆盖、Radar 质量、密钥扫描、功能矩阵生成物。
- Playwright 全站冒烟：明/暗 × 1440/390 × 14 个页面（首页、知识首页、品种库、品种详情、Atlas 首页、波尔多产区、酒庄、Radar、情报详情、AI 侍酒师、品鉴实验室、产业合作、12 变量、404），每页检查加载、h1、唯一 canonical、无横向溢出、无 JS 错误。
- 撰写 `docs/audit/FINAL_ACCEPTANCE_2026-12.md`：轮次与提交、最终回归表、关键计数、验收矩阵、与计划基线的差异说明（页面/搜索条目随情报 7 天窗口清理而变化）、已知限制与诚实声明。

**修改文件**：`docs/audit/FINAL_ACCEPTANCE_2026-12.md`（新）、`docs/audit/ITERATION_LOG_2026-12.md`。

**验证**：
- Python **698/698** OK · Node **121/121** OK · `astro check` 0 errors / 0 warnings（12 hints）· 构建 **569 页** · 内链 **28,683** 0 断链 · JS **1466.7 KB** / CSS **37.1 KB** 预算内 · 治理/关系/覆盖/Radar 质量/密钥扫描/文档检查全部 OK。
- Playwright 全站冒烟 **280/280** 通过。
- 构建后推送并确认 CI / Link check / Deploy GitHub Pages 三个工作流成功，再对线上 `/uWine/` 做冒烟。

**内容质量检查**：未编造数据；基线差异如实解释；限制与未交付项全部列明。

**遗留问题**：见最终报告第 6 节（模型对话/OCR/云同步/支付未交付、OIV 缺口、商标未 clearance、真机与读屏 QA 缺失、npm 传递依赖 critical、商业假设未验证、成熟度为自评）。

**下一轮**：无（20 轮计划结束）。

---

## R42 — 图片资产审计与视觉规范：统一清单、版权/准确性问题修正、CI 门禁（2026-12-21）✅

**依据**：新一批 20 轮（R42–R61）之第 1 轮；用户《全站配图体系与视觉内容深度优化方案》总控提示词。验收：全站图片资产审计 + 视觉规范建立。

**完成**：
- **图片资产审计引擎**（新增 `scripts/image_audit.py`，纯标准库）：统一汇总 `public/images/**` 本地文件（SHA-256、字节数、JPEG/PNG/WebP/SVG 尺寸）、知识文章图解登记、品种图片登记、产区/酒庄外链图片与图解规划目录，生成 `docs/visual/image-manifest.json`（327 条派生清单）与 `docs/visual/IMAGE_AUDIT.md`（覆盖率、硬错误、警告汇总）；`--check` 在硬错误或生成物过期时失败。
- **真实审计结果（不是估计）**：327 条资产（本地 83：59 JPG + 24 SVG；仅外链 244）· 无硬错误 · 243 条警告。
  - 覆盖率：品种果串 22/108、叶片 13/108；知识文章图解 24/24；产区图片 235/280；酒庄 0/59。
  - 许可分布全部来自既有登记：CC BY-SA 4.0 99 · CC BY-SA 3.0 109 · Public domain 63 · CC0 14 · 其他 CC 许可若干。
- **修正两个真实数据问题**：
  1. `images-registry.json` 中 VT-004 / VT-005 的 `file_path` 指向不存在的文件 → 改为实际文件 `terroir-four-dimension.svg` / `climate-hierarchy.svg`。
  2. 8 张品种「叶片图」字节完全相同却被登记给不同品种（同一份欧盟公报 PDF：Frappato/Nerello Mascalese/Nero d'Avola/Perricone、Grüner Veltliner/Scheurebe、Sangiovese/Viognier）→ 标记 `status: pending_review` 并写明原因；品种页停止展示待复核图片，显示「已暂停展示并列入复核清单，不以其它品种图片替代」。
- **视觉规范**（新增 `docs/visual/IMAGE_SYSTEM.md`）：三层视觉（真实摄影 / 科学图解 / 数据可视化）、六种资产类型、比例与源尺寸、目录策略（保留既有目录不迁移）、来源登记单一事实源、版权与署名、品种准确性硬门槛、无障碍 alt、审核状态、85 分发布门槛与硬门槛、当前审计快照、R42–R61 执行顺序。

**修改文件**：`scripts/image_audit.py`（新）、`docs/visual/IMAGE_SYSTEM.md`（新）、`docs/visual/image-manifest.json`（新，派生）、`docs/visual/IMAGE_AUDIT.md`（新，派生）、`data/seed/images-registry.json`、`data/seed/grape-images.json`、`apps/site/src/lib/data.ts`、`apps/site/src/pages/knowledge/grapes/[id].astro`、`.github/workflows/ci.yml`、`tests/test_images_r42.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：品种页不再显示无法确认品种的重复叶片图，并给出暂停展示说明；正常品种图不受影响。

**测试**：
- Python **715/715** OK（698 + 17）· `pipelines.cli validate` OK · `image_audit.py --check` OK。
- `astro check` 0 错误 0 警告（12 hints）· 构建 **569 页** · 内链 **28,675** 0 断链。
- 图片测试（17 项）：无硬错误、真实计数 327/83/24+59、覆盖率如实、本地文件全部登记且有尺寸、已发布资产必须有 alt/来源/许可/署名、8 张待复核图不展示且页面过滤、9 张计划图解无文件、清单与报告最新、SVG/PNG 头解析、同哈希不同实体报错、缺权利字段报错、规范文档关键条款、CI 步骤、脚本无下载/生成行为。
- Playwright 明 1440 / 暗 390：桑娇维塞页叶片图被隐藏且显示说明、赤霞珠页果串+叶片正常显示、无横向溢出、无 JS 错误（10/10）。

**内容质量检查**：审计基于真实文件与登记表；没有下载、生成或替换任何图片；重复图问题公开标记并停止展示，而不是掩盖；覆盖率缺口如实写入规范与报告。

**遗留问题**：品种图片覆盖率低（果串 22/108、叶片 13/108）；59 家酒庄无图片；244 张图片仅外链未自托管；9 张计划图解尚未制作。

**下一轮**：R43 首页视觉升级。

---

## R43 — 首页视觉升级：统一模块图形语言（7 种原创 SVG）（2026-12-21）✅

**依据**：新一批 20 轮之第 2 轮（首页）。验收：首页视觉统一、无虚构图片。

**完成**：
- **模块图形系统**（新增 `apps/site/src/components/ModuleGlyph.astro` + `apps/site/src/lib/visuals.ts`）：一套统一线稿（48×48、1.5 描边、`currentColor`、无外链无位图）覆盖 7 种语义：
  - 知识（书页 + 叶片）、探索（等高线 + 定位）、情报（雷达弧线 + 扫描）、侍酒师（醒酒器 + 香气点）、品鉴（香气轮辐条）、酒窖（三层酒架）、产业网络（节点连线）。
  - 全部 `aria-hidden="true" focusable="false"`：卡片文本已是唯一信息源，图形不重复朗读。
- **首页接入**：六个任务入口卡片各配一枚图形；KNOWLEDGE → INTELLIGENCE → DISCOVERY → NETWORK 四步卡片各配一枚；颜色只用设计令牌（`sun-dark` / `vine-dark`），暗色模式自动切换。
- 未新增任何照片：现有 Hero 仍是已授权的圣埃美隆航拍，保持 `alt=""` 装饰性 + `fetchpriority="high"` + 可见署名；不用无法核实来源的图片填补栏目。
- TypeScript 类型放在 `lib/visuals.ts` 而不是从 `.astro` 导出（Astro frontmatter 的 `export type` 会让 Vite 构建失败——本轮实际踩到并修复）。

**修改文件**：`apps/site/src/components/ModuleGlyph.astro`（新）、`apps/site/src/lib/visuals.ts`（新）、`apps/site/src/pages/index.astro`、`tests/test_home_visuals_r43.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：首页六个任务入口与四步闭环卡片带统一风格图标，模块辨识度提升；无布局改动。

**测试**：
- Python **723/723** OK（715 + 8）· `astro check` 0 错误 0 警告（12 hints）· 构建 **569 页** · 内链 **28,675** 0 断链 · 图片审计 327 条 0 硬错误。
- 首页视觉测试（8 项）：7 种图形齐备、每 kind 一个分支、装饰性 aria、纯线稿（无 img/image/http/硬编码色值）、首页 10 处使用且覆盖全部 7 种、Hero 保持装饰性与真实署名、无虚构视觉声明、构建产物含 10 个 `data-module-glyph`。
- Playwright 明/暗 × 1440/390：10 枚图形、7 种不同样式、全部 aria-hidden、横向溢出 0、JS 错误 0（20/20）。

**内容质量检查**：图形是原创线稿，不冒充摄影；不新增无来源图片；颜色全部来自设计令牌。

**遗留问题**：图形仅用于首页；其他栏目尚未复用（后续轮次统一）；无位图级别的品牌插画。

**下一轮**：R44 知识体系全景图。

---

## R44 — 知识体系全景图：原创 SVG 知识地图（4 路径 · 16 站内入口）（2026-12-21）✅

**依据**：新一批 20 轮之第 3 轮（知识体系）。验收：原创知识全景图、节点可进入真实内容、移动端可用。

**完成**：
- **原创知识全景 SVG**（新增 `apps/site/src/components/KnowledgeMap.astro`，760×470 viewBox）：从「葡萄酒」根节点分出四条路径，与方案中的知识树一致：
  - 自然条件：气候 / 土壤 / 地形 / 葡萄品种；
  - 人类生产：栽培 / 采收 / 发酵 / 陈酿；
  - 葡萄酒世界：国家 / 产区 / 酒庄 / 葡萄酒历史；
  - 饮用体验：品鉴 / 侍酒 / 餐酒搭配 / 12 变量。
- **每个叶子都是真实站内链接**（共 16 个，指向对应模块首页；没有为凑数创建空页面），并带 `<title>` 中英名；构建后由内链检查器验证（内链 28,691 条 0 断链）。
- **无障碍与响应式**：`role="img"` + `<title>/<desc>`；叶子链接键盘可聚焦，`:focus-visible` 用 `--c-focus` 令牌描边；容器在窄屏可横向滚动以保证文字可读，页面本身无横向溢出。
- **风格统一**：无位图、无外链、无硬编码色值；只用设计令牌（`--c-surface/ink/sun/vine-dark/ivory`）与 `currentColor`；四个分支各有语义色。
- **诚实说明**：图中明确标注「知识结构图，不是数据统计图」「节点均链接站内真实页面」。

**修改文件**：`apps/site/src/components/KnowledgeMap.astro`（新）、`apps/site/src/pages/knowledge/index.astro`、`tests/test_knowledge_map_r44.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：`/knowledge/` 顶部新增「葡萄酒知识全景图」区块（原创 SVG，4 条路径、16 个入口）。

**测试**：
- Python **731/731** OK（723 + 8）· `astro check` 0 错误 0 警告（12 hints）· 构建 **569 页** · 内链 **28,691** 0 断链 · 图片审计 327 条 0 硬错误。
- 全景图测试（8 项）：无障碍 SVG、4 分支 16 叶子、全部站内且构建目标存在、无位图/外链/硬编码色值、焦点令牌、页面接入、诚实声明、构建产物 16 个 SVG 链接。
- Playwright 明/暗 × 1440/390 共 4 组合 × 8 项 = **32/32 通过**：图可见、可访问名称正确、16 个链接全部站内、叶子矩形不重叠、首个链接可键盘聚焦、页面横向溢出 0、JS 错误 0。

**内容质量检查**：图解为原创线稿，不冒充摄影或数据图；叶子复用真实模块页而不新建空页；英文名放在标题而非塞满图面。

**遗留问题**：叶子指向模块首页而非逐篇精确文章（知识树只到模块粒度）；窄屏需要横向滚动才能看清全部标注。

**下一轮**：R45 葡萄品种图片档案。

---

## R45 — 葡萄品种图片档案：真实计数、无图占位与图片复核队列（2026-12-21）✅

**依据**：新一批 20 轮之第 4 轮（葡萄品种）。验收：品种图片档案可用、缺图不伪造、待复核可追踪。

**完成**：
- **品种库图片档案升级**（`GrapeExplorer.tsx`）：
  - 新增「图片档案」筛选：全部 / 有果串图 / 仅有叶片图 / 图片待复核 / 尚无已核图片。
  - 卡片只展示**已核可用**图片（果串优先、其次叶片），alt 写明品种与部位；无可用图片时显示虚线占位 + 叶片线稿 + 「尚无已核图片 / 图片待复核」「不用通用图代替」——占位是内联 SVG，不是照片，也不借用其它品种图片。
  - 「待复核」筛选按“至少一张图待复核”判断，即使该品种另有一张可用图片也能被找到。
- **覆盖计数来自登记表**（`knowledge/grapes/index.astro`）：果串图 **32 / 108**、叶片图 **18 / 108**、待复核 **8 个品种**、无任何图片登记 **73 个品种**；全部在构建时计算，不写死。
- **图片复核队列表**：逐条列出 8 张待复核图片（品种、果串/叶片、原因、原始出处链接），供人工看图后决定去留；在确认前不展示。
- **修正 R42 审计中的一个真实 bug**：品种 id 含连字符，审计脚本用 `id.split('-', 2)` 解析导致覆盖率少计（果串 22→**32**、叶片 13→**18**）。现改为从 `entity_ids` 取品种、按 id 后缀判断部位；清单与报告已重新生成，R42 的旧数字以本轮为准。
- 本轮**不新增任何照片**：新图片必须有可核来源与人工看图确认，当前环境无法完成视觉核验，因此不批量导入、不用 AI 图冒充。

**修改文件**：`apps/site/src/components/GrapeExplorer.tsx`、`apps/site/src/pages/knowledge/grapes/index.astro`、`scripts/image_audit.py`（覆盖计数修正）、`docs/visual/image-manifest.json`、`docs/visual/IMAGE_AUDIT.md`、`docs/visual/IMAGE_SYSTEM.md`、`tests/test_images_r42.py`、`tests/test_grape_archive_r45.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：`/knowledge/grapes/` 的覆盖区新增两项图片计数，新增图片复核队列；品种卡片有图显示真图、无图显示明确占位，并可按图片状态筛选。

**测试**：
- Python **739/739** OK（731 + 8）· `astro check` 0 错误 0 警告（12 hints）· 构建 **569 页** · 内链 **28,699** 0 断链 · 图片审计 327 条 0 硬错误。
- 品种档案测试（8 项）：计数由数据计算、真实登记计数 35 条/32 果串/18 叶片/8 待复核、复核队列含原因与来源、待复核图不渲染、五种筛选与独立待复核规则、占位为 SVG 非照片、alt 含部位、构建产物含队列与 32/18 计数。
- Playwright 明/暗 × 1440/390 共 4 组合 × 10 项 = **40/40 通过**：覆盖计数、复核队列 8 行与 8 个来源链接、待复核筛选命中 8 个品种、无图筛选 75 张卡片全部为占位且 0 张照片、有果串图筛选 32 张照片、横向溢出 0、JS 错误 0。

**内容质量检查**：未下载或生成任何品种图片；重复图停止展示并公开原因；覆盖缺口如实显示；占位明确标注「不用通用图代替」。

**遗留问题**：品种图片覆盖率仍低（果串 32/108、叶片 18/108）；8 张待复核图需人工看图解决；59 家酒庄仍无图片。

**下一轮**：R46 栽培与风土科学图解。

---

## R46 — 栽培与风土科学图解：生长周期轮、根系-土壤剖面、成熟曲线 + 模块图解画廊（2026-12-21）✅

**依据**：新一批 20 轮之第 5 轮（栽培与风土）。验收：每章有主图/解释图、原创科学图解、不编造数据。

**完成**：
- **3 张原创 SVG 科学图解**（`public/images/knowledge/`，800×600，含 `<title>/<desc>`、中英双语标注）：
  1. `annual-growth-cycle.svg`：八阶段物候环（休眠→萌芽→展叶新梢→开花→坐果→转色→成熟→采收落叶），标注大致月份与农事含义；明示北半球示意、南半球约偏移六个月。
  2. `root-soil-structure.svg`：表土/心土/母质砾石/基岩剖面，根系分层、水分下渗与排水、养分交换、主要吸收区；明示「不是某地块的实测采样」。
  3. `ripening-sugar-acid.svg`：转色后糖分↑、酸度↓、酚类成熟滞后与采收窗口带；明示「示意曲线、非实测数据」，不给出任何数值阈值。
- **登记到真实文章**：VT-003 增加年度生长周期图；VT-005 的计划图 VT-011 填充根系-土壤图；VT-010 的计划图 VT-008 填充成熟曲线。三张都有 alt 与图注。
- **图解目录补全**：`images-registry.json` 的 12 条目录全部指向真实文件（此前 9 条无文件）；计划缺口由 9 降为 **0**。
- **模块图解画廊**（`/knowledge/viticulture/`）：从 12 篇文章的 completed 图解实时派生（本轮 15 张），显示缩略图、标题、章节与文章链接；懒加载、固定宽高、alt 完整。

**修改文件**：`apps/site/public/images/knowledge/annual-growth-cycle.svg`（新）、`root-soil-structure.svg`（新）、`ripening-sugar-acid.svg`（新）、`data/seed/knowledge/VT-003.json`、`VT-005.json`、`VT-010.json`、`data/seed/images-registry.json`、`apps/site/src/pages/knowledge/viticulture/index.astro`、`docs/visual/image-manifest.json`、`docs/visual/IMAGE_AUDIT.md`、`docs/visual/IMAGE_SYSTEM.md`、`tests/test_images_r42.py`、`tests/test_viticulture_diagrams_r46.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：`/knowledge/viticulture/` 新增「科学图解（15）」画廊；VT-003/VT-005/VT-010 文章页显示新图解。

**测试**：
- Python **748/748** OK（739 + 9）· `astro check` 0 错误 0 警告（12 hints）· 构建 **569 页** · 内链 **28,707** 0 断链 · 图片审计 **321** 条 0 硬错误。
- 图解测试（9 项）：3 个文件 XML 合法且 800×600、title/desc/双语、非实测声明、文章登记完成、目录 12/12 有文件、派生清单包含新资产、画廊从数据派生、图片懒加载+尺寸+alt、构建产物 15 张且全部存在。
- Playwright 明/暗 × 1440/390 共 4 组合 × 11 项 = **44/44 通过**：画廊 15 张、滚动后全部解码、alt 完整、三张新图在对应文章页出现且可解码、横向溢出 0、JS 错误 0。

**内容质量检查**：三张图均为原创 SVG 并标注示意性质；成熟曲线不含任何实测数值；土壤图不冒充采样；目录缺口如实归零而非删除条目。

**遗留问题**：既有 24 张 SVG 的配色/字体尚未全部统一到新令牌（R59 一致性 QA 处理）；图解为静态 SVG，无缩放交互。

**下一轮**：R47 酿造工艺流程图。

---

## R47 — 酿造工艺流程图：红/桃红/强化三条路径 + 工艺图解画廊（2026-12-21）✅

**依据**：新一批 20 轮之第 6 轮（酿造工艺）。验收：不同酒种流程图分开、真实摄影与图解区分、移动端可读。

**完成**：
- **3 张原创 SVG 工艺流程图**（800×600，含 `<title>/<desc>`、中英双语、实线=常见必需 / 虚线=可选）：
  1. `red-winemaking-process.svg`：采收→分选→去梗破碎→冷浸渍→带皮发酵→酒帽管理→压榨→苹乳发酵→陈酿→澄清稳定→装瓶；旁注整串发酵、二氧化碳浸渍、放血法与压帽/淋皮。
  2. `rose-winemaking-process.svg`：直接压榨 / 放血法 / 红白混酿三条路径并列，说明颜色来自短暂皮接触、混酿受产区法规限制。
  3. `fortified-wine-process.svg`：发酵→监测糖度→加入葡萄酒精→终止发酵保留残糖→陈酿→装瓶，并以示意曲线说明强化时点如何决定甜型/干型；明示曲线非实测、不给数值。
- **登记到真实文章**：WM-002 增加红与桃红流程；WM-007 增加强化流程。全部带 alt 与图注。
- **风格路径表补齐强化葡萄酒**：`data/seed/winemaking.json` 由 6 条增至 7 条（此前只有图解没有文字流程），并同步既有内容测试。
- **工艺图解画廊**（`/knowledge/winemaking/`）：从 12 篇文章已完成图解实时派生（15 张），缩略图 + 标题 + 章节 + 文章链接，懒加载、固定宽高、alt 完整；明确「文字流程表可能包含尚无独立图解的路径，不伪造配图」。

**修改文件**：`apps/site/public/images/knowledge/red-winemaking-process.svg`（新）、`rose-winemaking-process.svg`（新）、`fortified-wine-process.svg`（新）、`data/seed/knowledge/WM-002.json`、`WM-007.json`、`data/seed/winemaking.json`、`apps/site/src/pages/knowledge/winemaking/index.astro`、`docs/visual/image-manifest.json`、`docs/visual/IMAGE_AUDIT.md`、`docs/visual/IMAGE_SYSTEM.md`、`tests/test_images_r42.py`、`tests/test_winemaking_process_r47.py`（新）、`tests/test_content_depth.py`、`README.md`、`README.zh-CN.md`、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：`/knowledge/winemaking/` 新增「工艺图解（15）」画廊；风格路径表 7 条（含强化葡萄酒）；WM-002 显示红/桃红流程，WM-007 显示强化流程。

**测试**：
- Python **757/757** OK（748 + 9）· `astro check` 0 错误 0 警告（12 hints）· 构建 **569 页** · 内链 **28,795** 0 断链 · 图片审计 **324** 条 0 硬错误。
- 工艺图解测试（9 项）：3 个 SVG 合法且 800×600、title/desc 与双语、无虚构数值（g/L、°Brix、% vol 等）、诚实声明、文章登记、所有登记图解文件存在、7 条风格路径含强化且 id 唯一、画廊派生、构建产物 15 张且全部存在。
- Playwright 明/暗 × 1440/390 共 4 组合 × 12 项 = **48/48 通过**：画廊 15 张、滚动后全部解码、alt 完整、风格表含强化葡萄酒、三张新图在 WM-002/WM-007 出现且可解码、横向溢出 0、JS 错误 0。

**内容质量检查**：三张图均为原创 SVG 并声明通用框架/非实测；没有下载或生成照片；桃红混酿与强化法规差异明确标注「以产区法规为准」。

**遗留问题**：起泡酒（传统法/罐式法）只有一张对比图，尚无各自独立流程；橙酒/雪莉等特殊工艺依赖既有图解；图解无放大交互。

**下一轮**：R48 历史时间轴视觉。

---

## R48 — 葡萄酒历史时间轴视觉：时期矩阵 + 证据形状图例 + 分时期锚点（2026-12-21）✅

**依据**：新一批 20 轮之第 7 轮（葡萄酒历史）。验收：时间轴视觉、证据类型可区分、无虚构历史图像。

**完成**：
- **历史分组纯逻辑**（新增 `apps/site/src/lib/history.ts`）：五个阅读时期（起源与古代 / 古典与帝国 / 中世纪 / 近代贸易与科学 / 现代产业，半开区间），`eraOf`、`eraRangeLabel`（公元前表述）、`buildHistoryOverview`（世界/中国两条线、逐时期证据计数）、`evidenceSummary`、`evidenceSegments`（堆叠条百分比）。所有计数从 `history.json` 实时累加，不写死。
- **证据类型视觉编码**：考古证据 ●、文献记载 ■、学术推断 ▲、争议 ◆——**形状 + 文字 + 颜色**三重编码，不只靠颜色；图例集中在总览下方。
- **历史总览组件**（新增 `HistoryOverview.astro`）：5 时期 × 2 条线矩阵，每格显示条数、证据堆叠条与「文献 2 · 推断 1」摘要；有内容的格子链到对应时期锚点，空格显示「暂无」；`aria-label` 完整描述每格。
- **详细时间线重构**：世界线与中国线按时期分组，每组有 `#era-<scope>-<era>` 锚点，共 9 个有内容的时期区块；原事件卡（年份、地点、摘要、证据徽章、产区链接）保持不变。
- **诚实边界**：不新增任何历史图片或复原图（无授权且可核的文物图像），页面明确「时期只是阅读辅助，不是史学分期定论」；证据等级沿用既有数据。

**修改文件**：`apps/site/src/lib/history.ts`（新）、`apps/site/src/components/HistoryOverview.astro`（新）、`apps/site/src/pages/knowledge/history/index.astro`、`apps/site/src/pages/radar/index.astro`（清理未使用导入）、`apps/site/tests/history.test.ts`（新）、`tests/test_history_visual_r48.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：`/knowledge/history/` 顶部新增「历史总览」矩阵，下方世界/中国两条线按时期分组并可锚点跳转。

**测试**：
- Python **765/765** OK（757 + 8）· 站内 Node **130/130** OK（121 + 9）。
- `astro check` 0 错误 0 警告（11 hints）· 构建 **569 页** · 内链 **28,795** 0 断链 · 图片审计 324 条 0 硬错误。
- 历史视觉测试（8 项）：时期定义与半开区间、计数来自数据、四种证据形状、总览可访问性与形状优先、页面分时期锚点、无 `<img>`/无虚构历史图像、构建产物 9 个有内容的时期区块与 9 条锚点链接、Node 覆盖边界与守恒。
- Playwright 明/暗 × 1440/390 共 4 组合 × 8 项 = **32/32 通过**：总览存在、17 条事件声明、四种证据形状图例、9 个时期链接、点击锚点跳转且目标可见、横向溢出 0、JS 错误 0。

**内容质量检查**：计数全部派生；不使用伪造文物照片或 AI 历史场景；证据类型与数据一致；时期标签明确为阅读辅助。

**遗留问题**：无历史地图/文物图像资产（版权与真实性门槛）；时期按年份粗略划分，跨时期事件（如“希腊化与罗马时期”）只落在起始年份。

**下一轮**：R49 Atlas 视觉档案。

---

## R49 — Atlas 视觉档案：真实图片或明确占位 + 风土图形 + 图片覆盖表（2026-12-21）✅

**依据**：新一批 20 轮之第 8 轮（Atlas）。验收：产区视觉档案统一、缺图不伪造。

**完成**：
- **图片位组件**（新增 `AtlasPhoto.astro`）：两种分支且只有两种——
  - 已登记图片：真实摄影（明确写「并非示意生成图」），保留 Wikimedia 原图页、许可、作者/来源与条目来源链接；
  - 无图片：虚线占位（内联地图线稿 + 「暂无授权图片」+「不以生成图、通用葡萄园图或其它产区照片代替」）；酒庄页附「查看母产区档案」链接（国家/产区路由正确）。
  - 修正旧 alt 把真实照片称作「示意图」的问题。
- **风土图形**（新增 `TerroirGlyph.astro`）：气候/土壤/地形/人文四个统一线稿图标，接入现有风土四维卡片标题，`aria-hidden`，纯 `currentColor`。
- **Atlas 首页图片覆盖**（新增 `lib/atlas-visual.ts` + `atlasPhotoCoverage()`）：授权真实图片 **235 / 339**、待补 104；产区/法定产区 235/254、国家 0/26、酒庄 0/59、外链未自托管 235。全部实时计算并明示不伪造。
- 清理 Radar 首页随 R34 迁移后遗留的未使用组件导入。

**修改文件**：`apps/site/src/lib/atlas-visual.ts`（新）、`apps/site/src/components/AtlasPhoto.astro`（新）、`apps/site/src/components/TerroirGlyph.astro`（新）、`apps/site/src/pages/atlas/[id].astro`、`apps/site/src/pages/atlas/index.astro`、`apps/site/src/pages/radar/index.astro`、`apps/site/tests/atlas-visual.test.ts`（新）、`tests/test_atlas_visual_r49.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：339 个产区/法定产区/酒庄详情页的图片位统一（有图显示授权实景，无图显示明确占位）；风土四维卡片带图标；Atlas 首页新增图片覆盖表。

**测试**：
- Python **777/777** OK（765 + 12）· 站内 Node **135/135** OK（130 + 5）。
- `astro check` 0 错误 0 警告（10 hints）· 构建 **569 页** · 内链 **28,854** 0 断链 · 图片审计 324 条 0 硬错误。
- Atlas 视觉测试（12 项）：组件两分支与诚实文案、占位分支无 `<img>`、alt 不再称示意图、四种风土图形、详情页接入与母产区链接、首页覆盖表、构建产物（波尔多已登记图片、酒庄占位+母产区链接、四张风土卡都有图标、覆盖数字 235/339 与 0/59）。
- Playwright 明/暗 × 1440/390 共 4 组合 × 10 项 = **40/40 通过**：波尔多授权图片与 alt/许可署名、4 个风土图标、酒庄占位且无伪造图片、母产区链接站内、Atlas 首页覆盖数字、横向溢出 0、JS 错误 0。

**内容质量检查**：没有新增/生成任何图片；无图实体明确说明原因与替代边界；图片许可与作者逐图保留；外国产区图不被冒用。

**遗留问题**：酒庄图片 0/59、国家 0/26；235 张图片仍是外链未自托管；部分实体无图片。

**下一轮**：R50 Radar 视觉组件。

---

## R50 — Radar 视觉组件：真实计数概览条 + 来源类型形状编码（2026-12-21）✅

**依据**：新一批 20 轮之第 9 轮（Radar 视觉）。验收：情报可视化只用真实数据、S1–S4/来源类型视觉层级统一。

**完成**：
- **真实计数概览**（`lib/radar.ts` 新增 `dailyCounts` / `radarDigest` / `sourceTypeStyle`）：每日条目数（跳过无日期条目，按日升序）、日期跨度、涉及实体数、来源类型分布。Digest 字段严格限定为 `total/days/span/entities/sourceTypes`，**没有 trend/score/forecast/sentiment**。
- **Radar 浏览器新增概览条**：CSS 柱状图（每柱 `title` 与整图 `aria-label` 播报「每日采集条数：日期 N 条…」），下方明示「不是趋势判断、热度或重要性评分；无可靠数据时不绘制市场/价格趋势」；来源类型以形状+文字+颜色编码。
- **来源类型形状系统**：官方机构 ●、产区机构 ◉、赛事机构 ★、专业媒体 ■、商业服务 ◆、发现源 ▲、其他来源 ·（与来源注册表的中文标签一一对应，未知类型有中性回退）。条目卡片显示形状徽章，不只靠颜色。
- **不伪造产区动态地图 / 市场趋势图**：现有数据没有底图许可与市场/价格时间序列，本轮不画；页面明确说明市场维度无结构化数据，不以来源媒体冒充市场。

**修改文件**：`apps/site/src/lib/radar.ts`、`apps/site/src/components/RadarExplorer.tsx`、`apps/site/tests/radar.test.ts`、`tests/test_radar_visual_r50.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：`/radar/` 情报浏览器顶部新增「采集概览（真实计数）」：总条数、日期跨度、实体数、每日柱状图、来源类型分布；每条情报带来源类型形状徽章。

**测试**：
- Python **783/783** OK（777 + 6）· 站内 Node **139/139** OK（135 + 4）。
- `astro check` 0 错误 0 警告（10 hints）· 构建 **569 页** · 内链 **28,854** 0 断链 · 图片审计 324 条 0 硬错误。
- Radar 视觉测试（6 项）：digest 只含实测字段、注册表每种来源类型都有形状、图表有标签与诚实声明、无假市场/价格图、Node 覆盖、构建产物 7 根日柱与 37 个来源类型徽章。
- Playwright 明/暗 × 1440/390 共 4 组合 × 10 项 = **40/40 通过**：概览存在、图表 aria-label、7 根日柱、无趋势/重要性声明、来源类型列表、37 个条目徽章、形状非纯颜色、分组切换仍可用、横向溢出 0、JS 错误 0。

**内容质量检查**：图表只画每日条数，不推导趋势、热度或重要性；来源类型来自注册表；没有市场数据就不画市场图。

**遗留问题**：无产区动态地图（缺底图/地理许可资产）；无价格趋势（无可比价格序列）；来源类型分布仅 2 类（专业媒体、发现源）。

**下一轮**：R51 AI 侍酒师视觉系统。

---

## R51 — AI 侍酒师视觉系统：能力图形、侍酒温度刻度与杯型/醒酒参考（2026-12-21）✅

**依据**：新一批 20 轮之第 10 轮（AI 侍酒师）。验收：产品视觉识别、科学准确、未交付能力不伪装。

**完成**：
- **能力图形系统**（新增 `components/sommelier/SommelierGlyph.tsx`）：6 种原创线稿对应六大能力入口（推荐/配餐/侍酒品鉴/诗酒/酒窖酒标学院/模型对话），由 capability id 映射；全部 `aria-hidden`、`currentColor`、无位图、无外链。
- **侍酒温度刻度**（新增 `components/sommelier/ServingGauge.tsx`）：把引擎导出的风格级温度区间画在固定 4–22°C 刻度上（色带 + 刻度 + 杯型/醒酒标签），`role="img"` + 完整 `aria-label`，并明示「风格级区间 · 非瓶酒实测」。接入推荐结果卡与「侍酒与品鉴」工具的温度卡。
- **侍酒视觉参考**（`/sommelier/` 服务端页面）：温度汇总刻度（由全部候选区间实时计算 min–max）、杯型对照 8 种、醒酒/换瓶路径 5 种，全部来自同一份 `sommelier-advice.json`；不手写杯名，不伪造杯具或酒瓶照片。
- **诚实边界不变**：模型对话仍是「规划中 · 未配置」，不模拟识别或对话；温度/杯型/醒酒均为风格级建议。

**修改文件**：`apps/site/src/components/sommelier/SommelierGlyph.tsx`（新）、`apps/site/src/components/sommelier/ServingGauge.tsx`（新）、`apps/site/src/components/SommelierApp.tsx`、`apps/site/src/pages/sommelier/index.astro`、`tests/test_sommelier_visual_r51.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：能力卡片带统一图形；推荐结果与侍酒工具显示温度刻度；侍酒师页新增「侍酒视觉参考」（温度刻度、8 杯型、5 条醒酒路径）。

**测试**：
- Python **791/791** OK（783 + 8）· 站内 Node **139/139** OK。
- `astro check` 0 错误 0 警告（10 hints）· 构建 **569 页** · 内链 **28,854** 0 断链 · 图片审计 324 条 0 硬错误。
- 侍酒师视觉测试（8 项）：能力图形覆盖、装饰性与纯线稿、刻度可访问且只表达区间、App 接入与温度字段、页面数据派生不写死杯名、杯型/醒酒计数与载荷一致、无网络调用、构建产物 13 条杯型+醒酒条目。
- Playwright 明/暗 × 1440/390 共 4 组合 × 11 项 = **44/44 通过**：温度刻度（4–22）、8 杯型、5 醒酒路径、0 张假酒瓶图、6 个能力图形且 aria-hidden、推荐后温度刻度带真实宽度与 aria-label（如 16–18°C 波尔多杯）、横向溢出 0、JS 错误 0。

**内容质量检查**：温度/杯型/醒酒文案全部来自引擎导出，不新增事实；无瓶型/人物/AI 生成图；规划中能力保持不可用状态。

**遗留问题**：无香气轮与餐酒搭配矩阵的图形化（现有文本与解释已可读）；杯型仅文字对照，无实物图。

**下一轮**：R52 品鉴实验室感官图表。

---

## R52 — 品鉴实验室感官图表：真实记录雷达图 + 静态品鉴参考图（2026-12-21）✅

**依据**：新一批 20 轮之第 11 轮（品鉴实验室）。验收：感官图表只用真实数据、移动端可用、不丢失用户数据。

**完成**：
- **感官图逻辑**（新增 `apps/site/src/lib/tasting-visuals.ts`）：`buildSensoryRadar(record)` 把一条个人记录的五维（甜度/酸度/单宁/酒体/余味长度）映射为有序等级；**未填维度保持 `null`，绝不补零**；连续已填维度合并为 runs（缺口处断线），附固定披露「不是品质评分」。另提供香气轮扇区（8 类，来自表单词表）、颜色色块（7 级）、五条结构刻度、五步品鉴流程。
- **记录雷达组件**（新增 `apps/site/src/components/tasting/SensoryRadar.tsx`）：SVG 五轴雷达，网格环 + 轴标签 + 已填实心点 + 每个连续 run 一条折线；未填轴为虚线并标「未填」。`role="img"` 的 aria-label 逐维播报并说明已填 N/5。接入品鉴实验室，带记录选择器（默认最新记录），只读取本人 localStorage 记录。
- **静态品鉴参考**（新增 `TastingVisualReference.astro`，`/discovery/` 服务端渲染）：香气轮（8 扇区）、颜色对照（屏幕示意声明）、五条结构刻度（低→高与完整词表）、五步品鉴流程。全部与记录表单共用同一词表。
- **工程**：`tsconfig.json` 启用 `allowImportingTsExtensions` + `noEmit`，使可在 Node 测试中直接加载带运行时依赖的 TS 库（`tasting-visuals.ts` 显式导入 `tasting-lab.ts`）。

**修改文件**：`apps/site/src/lib/tasting-visuals.ts`（新）、`apps/site/src/components/tasting/SensoryRadar.tsx`（新）、`apps/site/src/components/TastingVisualReference.astro`（新）、`apps/site/src/components/TastingLab.tsx`、`apps/site/src/pages/discovery/index.astro`、`apps/site/tsconfig.json`、`apps/site/tests/tasting-visuals.test.ts`（新）、`tests/test_tasting_visuals_r52.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：`/discovery/` 记录区新增「感官对照图（单条记录）」选择器 + 雷达图 + 逐维数值；下方新增「品鉴视觉参考」（香气轮、颜色对照、结构刻度、品鉴流程）。

**测试**：
- Python **801/801** OK（791 + 10）· 站内 Node **148/148** OK（139 + 9）。
- `astro check` 0 错误 0 警告（10 hints）· 构建 **569 页** · 内链 **28,854** 0 断链 · 图片审计 324 条 0 硬错误。
- 品鉴视觉测试（10 项）：缺失维度为 null 而非 0、runs 在缺口断开、雷达不画全轴多边形、实验室使用选中记录、参考图数据驱动且不手写词表、页面接入、无网络调用、Node 覆盖、构建产物四张参考图与雷达区。
- Playwright 明/暗 × 1440/390 共 4 组合 × 14 项 = **56/56 通过**：香气轮/7 色块/5 刻度/5 流程、导入两条真实记录后选择器 2 项、部分记录显示 2/5 且无连线（2 个点）、完整记录显示 5/5 且 1 条闭合折线（5 个点）、未填维度明确标注、横向溢出 0、JS 错误 0。

**内容质量检查**：雷达只画用户已填字段；静态图表词表与表单一致；颜色块声明为屏幕示意；没有示例假数据填充用户图表。

**遗留问题**：无多记录叠加对比雷达；香气轮只到家族级（无细分香型，因来源未支持）；tsconfig 打开 `allowImportingTsExtensions` 属于全站编译选项变更，已由 astro check 全量验证。

**下一轮**：R53 我的酒窖视觉。

---

## R53 — 我的酒窖视觉：示意瓶型标签卡、空状态与真实统计（2026-12-21）✅

**依据**：新一批 20 轮之第 12 轮（我的酒窖）。验收：酒窖视觉克制、只用真实本地数据、旧数据兼容。

**完成**：
- **酒窖视觉逻辑**（新增 `lib/cellar-visual.ts`）：`cellarStats`（总数、按状态、有年份/有产区品种计数、年份年代分布）、`vintageDecade`（只有明确四位年份才解析，NV/空/自由文本一律 null，不做 `parseInt`）、`statusStyle`（收藏/待开/已喝/已送礼四种状态色，未知状态中性回退）、`monogram`（名称首字符）。不根据自由文本猜测酒色或类型。
- **酒窖组件**（新增 `components/cellar/CellarVisuals.tsx`）：
  - `CellarLabel`：原创瓶型线稿（按状态着色）+ 文字标签卡（名称/年份/状态/产区/备注），明确标注「不是真实酒标照片，也不识别酒款真伪」。
  - `CellarEmptyState`：酒架线稿空状态 + 「记一瓶」/「去推荐页加入」两个真实操作。
  - `CellarStatsStrip`：总数、状态计数、仅在存在四位年份时显示年代柱状图。
- **AI 侍酒师酒窖页接入**：空状态、标签卡、统计条；存储键 `uwine:sommelier:cellar:v1` 不变，旧记录结构不变。
- **我的酒窖页**：新增本机酒架示意图与「瓶型插图为示意，不展示真实酒标或酒款照片」说明。
- **JS 预算有意调整**：SommelierApp 实测 72.1 KB（R51 图形/刻度 + R53 酒窖视觉），上限 70→80 KB，并在预算文件与原报告中写明原因，不静默放宽。

**修改文件**：`apps/site/src/lib/cellar-visual.ts`（新）、`apps/site/src/components/cellar/CellarVisuals.tsx`（新）、`apps/site/src/components/SommelierApp.tsx`、`apps/site/src/pages/me/index.astro`、`apps/site/tests/cellar-visual.test.ts`（新）、`tests/test_cellar_visual_r53.py`（新）、`docs/performance/js-budget.json`、`docs/performance/JS_BUDGET.md`、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：`/sommelier/` 酒窖标签页有空状态插画、示意瓶型标签卡与真实统计；`/me/` 有本机酒架示意。

**测试**：
- Python **811/811** OK（801 + 10）· 站内 Node **159/159** OK（148 + 11）。
- `astro check` 0 错误 0 警告（10 hints）· 构建 **569 页** · 内链 **28,854** 0 断链 · JS 预算 1485.1 KB / CSS 39.1 KB 通过。
- 酒窖视觉测试（10 项）：严格年份解析、状态样式覆盖、示意图非真实酒标、只用已填字段、不猜测酒色、存储键保留、/me/ 说明、无网络调用、Node 覆盖、构建产物。
- Playwright 明/暗 × 1440/390 共 4 组合 × 11 项 = **44/44 通过**：空状态与 0 统计、录入 1 瓶出现标签卡/首字/示意声明/2020s 柱、第二瓶 1998 出现 1990s+2020s、删除后回到空状态、横向溢出 0、JS 错误 0。

**内容质量检查**：不使用真实酒标图片或 AI 标签；瓶型只按状态着色；统计只算已填字段；年份不强制转换。

**遗留问题**：无多瓶合并/编辑；酒窖无导出（品鉴实验室有）；`cellar-manager.ts` 的 V2 富字段仍未接入 UI。

**下一轮**：R54 12 Variables 原创图解。

---

## R54 — 12 Variables 原创图解：固定视觉编码、四段总图、单变量实验图、对比矩阵（2026-12-21）✅

**依据**：新一批 20 轮之第 13 轮（12 Variables）。验收：原创图解、变量定义不改、编码统一、不发明关系。

**完成**：
- **固定视觉编码**（新增 `lib/variables-visual.ts`）：每章 `vNN` + 形状（圆/三角/方/菱，按章循环 4）+ 填充（实心/描边/点线，每 4 章换一次）→ 12 个 **shape × pattern 唯一组合**；编码由章节号确定性生成，可被机器验证。
- **四段总图**（新增 `VariableMasterDiagram.astro`）：按原书阅读路径（建立坐标 → 理解来处 → 改变体验 → 带回生活）分组，每组 3/2/3/4 章，显示图形、vNN、章节名与锚点链接；A/B/C 可控层级实时计数，并如实显示 1 个「未分层」（第 11 章 `control: "—"`）。
- **关系边界**：原书没有变量间因果权重/相关系数，因此不画关系连线，页面明示「只表达章节顺序、阅读路径与可控层级，不画推断关系」。
- **单变量对照实验图**（新增 `ControlledExperimentDiagram.astro`）：固定对象 → 控制不变 → 只改一个变量（取「改变体验」组首章，真实 experiment 文本）→ 记录与边界；明示方法示意、非实验结果、无虚构对照数据。
- **酒款对比矩阵**（新增 `WineComparisonMatrix.astro`）：12 行 × 酒 A/酒 B，全部为「待记录」空白模板；空白不是零分，链接到品鉴实验室。
- **变量浏览器**：每个变量显示固定 `vNN` 编码；框架页接入三张新图，并把原手写四段路径改为数据驱动总图。

**修改文件**：`apps/site/src/lib/variables-visual.ts`（新）、`apps/site/src/components/variables/VariableGlyph.astro`（新）、`VariableMasterDiagram.astro`（新）、`ControlledExperimentDiagram.astro`（新）、`WineComparisonMatrix.astro`（新）、`apps/site/src/lib/data.ts`、`apps/site/src/pages/framework/index.astro`、`apps/site/src/components/VariableExplorer.tsx`、`apps/site/tests/variables-visual.test.ts`（新）、`tests/test_variables_visual_r54.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：`/framework/` 的四段路径升级为带 12 个固定图形的总图；新增单变量实验图与对比矩阵；变量浏览器显示 vNN。

**测试**：
- Python **823/823** OK（811 + 12）· 站内 Node **169/169** OK（159 + 10）。
- `astro check` 0 错误 0 警告（10 hints）· 构建 **569 页** · 内链 **28,855** 0 断链 · 图片审计 324 条 0 硬错误。
- 变量视觉测试（12 项）：编码唯一且确定性、无虚构关系权重、未分层计数、图形数据驱动且不含变量名、总图使用真实分组、实验图有边界、矩阵无样例分数、页面接入与 vNN、无网络调用、Node 覆盖、构建产物 4 组/13 图形/24 空单元格。
- Playwright 明/暗 × 1440/390 共 4 组合 × 15 项 = **60/60 通过**：4 组、12 图形且 12 个唯一组合、v01–v12、层级计数含未分层、关系声明、锚点跳转目标存在、实验图取第 6 章、矩阵 12 行 24 个空单元格、矩阵链接、横向溢出 0、JS 错误 0。

**内容质量检查**：变量名称/顺序/定义未改；只画原书给出的结构与层级；未分层如实计数；矩阵与实验图不含任何虚构数据。

**遗留问题**：编码尚未在品鉴实验室与 AI 侍酒师中复用（当前只在框架页与变量浏览器）；无 12 变量交互式关系探索（原书无关系数据）。

**下一轮**：R55 产业合作与文档图解。

---

## R55 — 产业合作与文档图解：产业生态图、系统架构图、数据流图（2026-12-21）✅

**依据**：新一批 20 轮之第 14 轮（产业合作 / 文档）。验收：原创图解、信息不只在图里、无虚构合作方或数据。

**完成**：
- **葡萄酒产业生态图**（新增 `components/visuals/IndustryEcosystem.astro`，接入 `/business/`）：纵向价值链 葡萄种植 → 生产 → 酒庄与品牌 → 贸易与分销 → 餐厅与零售 → 消费者；横向支持 专业教育 / 行业研究 / 产区组织 / 技术服务（虚线支持关系）。明确「不含任何公司、规模或份额数据」，不展示客户、合作伙伴或收入。
- **系统架构图**（新增 `SystemArchitecture.astro`，接入 `/docs/`）：三列真实模块（数据与内容：pipelines、data/seed·curated、schemas、来源登记；站点构建：Astro 页面、React 岛、Tailwind 令牌、懒加载 MapLibre；质量门：测试、astro check、内链/体积预算、治理/文档）+ 发布框（GitHub Actions → Pages `/uWine/`）+ 浏览器本地数据框 +「无后端」框（没有账户/云同步/支付/API；模型对话与 OCR 标为规划中）。
- **数据流图**（新增 `DataFlow.astro`，接入 `/docs/`）：A 采集与核验（来源登记、采集、清洗归一、实体识别、核验）→ B 解释与归档（信号规则、周报、情报归档）→ C 发布（种子/策展、站点构建、搜索索引）；模块名全部为仓库真实路径，底部重申 S1 线索 ≠ 已核验事实、合成样例与个人数据不入公开索引。
- 三张图均为原创 SVG：`role="img"` + `<title>/<desc>`，只用设计令牌色值，无位图、无外链、无虚构 Logo。

**修改文件**：`apps/site/src/components/visuals/IndustryEcosystem.astro`（新）、`SystemArchitecture.astro`（新）、`DataFlow.astro`（新）、`apps/site/src/pages/business/index.astro`、`apps/site/src/pages/docs/index.astro`、`tests/test_docs_visual_r55.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：`/business/` 新增产业生态图；`/docs/` 新增「系统图解」区块（架构 + 数据流）。

**测试**：
- Python **833/833** OK（823 + 10）。
- `astro check` 0 错误 0 警告（10 hints）· 构建 **569 页** · 内链 **28,855** 0 断链 · 图片审计 324 条 0 硬错误。
- 文档视觉测试（10 项）：三图存在、无障碍 figure、无位图/外链/硬编码色值、生态链顺序与支持项、无虚构商业数字或品牌、架构含真实目录与「无后端」且无虚构微服务、数据流模块路径真实存在、页面接入、构建产物。
- Playwright 明/暗 × 1440/390 × 3 图 = **56/56 通过**：图形可见、可访问名称、中英文本 ≥20 条、全部文字在 viewBox 内、页面横向溢出 0、JS 错误 0。

**内容质量检查**：不画虚构公司、市场规模、客户 Logo；架构只画真实模块；数据流不暗示模型 API 已接入。

**遗留问题**：图为企业链概念示意，不含真实公司案例；架构图为当前静态站现状，未来后端落地需重画。

**下一轮**：R56 图片性能（响应式/格式/懒加载）。

---

## R56 — 图片性能：预生成 WebP 变体 + 响应式图片 + 尺寸/懒加载（2026-12-21）✅

**依据**：新一批 20 轮之第 15 轮（图片性能）。验收：响应式、格式、懒加载、无布局抖动。

**完成**：
- **WebP 变体管线**（新增 `scripts/image_variants.py` + `data/seed/image-variants.json`）：作者机用 Pillow 预生成（GitHub Pages 是静态托管，构建期不转图），保留原 JPG 作为回退；`--check` 只用标准库验证「每个栅格图有变体或写明回退理由、文件真实存在且是 WebP、宽度一致、比原图小」。
  - 59 个源文件 → **59 个 WebP 变体**，合计比源文件小约 **1,325 KB**；Hero 生成 480w/960w 两档（960w 质量 70，133 KB < 原 140 KB，作为半透明背景足够）。
  - 1 张图（Grillo 果串）WebP 压缩后不小于原 JPG → 明确记录「保留原图回退」，不硬塞。
- **响应式组件**（新增 `components/images/ResponsiveImage.astro`）：`<picture>` + WebP `srcset/sizes` + 原图 JPEG 候选 + `width/height` + `decoding="async"`，按需 `loading`/`fetchpriority`；无变体时退回普通 `<img>`。
- **接入真实页面**：首页 Hero（480/960w WebP + 960w JPEG，`fetchpriority="high"`、`aria-hidden`、960×513）；品种详情页果串/叶片（700w 或原生宽度 WebP）；品种库卡片（WebP + 真实宽高 + `loading=lazy`/`decoding=async`）。Atlas 摄影补 `decoding="async"`。
- **图片审计扩展**：WebP 变体作为 `variant_of` 资产登记（继承来源/许可/署名/状态），不重复计入实体覆盖与重复检测；清单从 324 条增至 **383 条**（本地 148 = 59 JPG + 59 WebP + 30 SVG）。

**修改文件**：`scripts/image_variants.py`（新）、`data/seed/image-variants.json`（新）、`apps/site/public/images/**` 下 59 个 WebP（新）、`scripts/image_audit.py`、`apps/site/src/lib/data.ts`、`apps/site/src/components/images/ResponsiveImage.astro`（新）、`apps/site/src/pages/index.astro`、`apps/site/src/pages/knowledge/grapes/[id].astro`、`apps/site/src/pages/knowledge/grapes/index.astro`、`apps/site/src/components/GrapeExplorer.tsx`、`apps/site/src/components/AtlasPhoto.astro`、`apps/site/tests/…`（无）、`tests/test_image_performance_r56.py`（新）、`tests/test_images_r42.py`、`docs/visual/IMAGE_SYSTEM.md`、`docs/visual/image-manifest.json`、`docs/visual/IMAGE_AUDIT.md`、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：Hero 与小屏设备优先拿到 WebP；品种卡片与详情图带真实宽高，避免布局抖动；图片仍懒加载（Hero 例外，首屏优先）。

**测试**：
- Python **845/845** OK（833 + 12）· 图片审计 383 条 0 硬错误 · `image_variants.py --check` OK · JS 预算 OK。
- `astro check` 0 错误 0 警告（10 hints）· 构建 **569 页** · 内链 **28,855** 0 断链。
- 性能测试（12 项）：清单结构、每个变体有效且更小、回退条目有理由、Hero 有移动档、不变体不放大、组件保留回退与尺寸、首页/品种页/卡片接入、构建产物 picture/WebP/尺寸属性。
- Playwright 明/暗 × 1440/390 共 4 组合 × 9 项 = **36/36 通过**：Hero 选中真实 WebP 候选、宽高与 async 解码、已解码；品种页图形使用 WebP 且已解码；卡片使用 WebP 且 lazy/async/有宽高；横向溢出 0、JS 错误 0。

**内容质量检查**：没有下载或替换任何图片；变体继承原图许可与署名；无法变小的图片如实回退；不把 480w 图放大冒充大图（960w 变体在质量可接受时保留）。

**遗留问题**：WebP 变体需要 Pillow 在作者机生成（CI 只校验）；外部 Atlas 图片仍未自托管；未生成 AVIF（无编码器）。

**下一轮**：R57 全站 alt 与无障碍。

---

## R57 — 全站图片 alt 与无障碍：569 页机器审计 + CI 门禁（2026-12-21）✅

**依据**：新一批 20 轮之第 16 轮（无障碍）。验收：真实构建产物逐页审计、负向测试、无回归。

**完成**：
- **图片无障碍审计器**（新增 `scripts/a11y_image_audit.py`，标准库 HTMLParser）：逐页检查
  - `<img>` 必须有 alt；空 alt 仅允许显式装饰（`aria-hidden` 或 `role=presentation/none`）；
  - alt 不得为通用词（image/图片/示意图…）、文件名或单字；
  - `aria-hidden` 的图片不得再带非空 alt；
  - LCP 图（`fetchpriority=high`）不得 `loading=lazy`；
  - `role="img"` 的 SVG 必须有非空 `aria-label` 或可解析的 `aria-labelledby`，否则必须 `aria-hidden`；
  - `<input type="image">` 必须有 alt；
  - 包裹 `<img>` 的链接必须有可访问名称（aria-label / title / 文本 / 有 alt 的图片）。
- **真实结果**：569 个页面全部扫描，**0 个问题**（所有图片都有替代文本或明确的装饰标记）。本轮没有需要修理的缺陷，交付的是可重复的机器门禁与负向测试，而不是“优化了 100 张图”的虚报。
- **报告**（`docs/visual/ALT_AUDIT.md`）：规则与问题清单（当前为空），`--check` 校验报告是否过期。
- **CI**：构建后执行 `python3 ../../scripts/a11y_image_audit.py --dist dist --check`。

**修改文件**：`scripts/a11y_image_audit.py`（新）、`docs/visual/ALT_AUDIT.md`（新）、`.github/workflows/ci.yml`、`tests/test_a11y_images_r57.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**测试**：
- Python **861/861** OK（845 + 16）· 图片审计 383 条 0 硬错误。
- 无障碍测试（16 项）：审计器对缺失 alt、空 alt、通用/文件名/单字 alt、隐藏图带 alt、懒加载 LCP、SVG 命名、input image、空链接名称的负向检测；真实构建 0 问题、569 页、报告最新、规则文档；`ResponsiveImage` 的 alt 为必填；Atlas/品种页 alt 含实体与部位；CI 顺序；脚本无网络。
- `astro check` 0 错误 0 警告（10 hints）· 构建 **569 页** · 内链 **28,855** 0 断链。
- 未跑 Playwright：本轮无 UI 变更，审计对象就是真实构建产物。

**内容质量检查**：不虚报修复数量；0 问题的结论来自 569 页真实扫描；负向测试证明审计器不是“永远通过”。

**遗留问题**：未做读屏软件人工测试（环境无读屏）；颜色对比度另由既有对比度测试覆盖，不在本审计范围。

**下一轮**：R58 版权与来源治理。

---

## R58 — 版权与来源治理：Commons 元数据核对台账 + 署名修复 + 许可政策（2026-12-21）✅

**依据**：新一批 20 轮之第 17 轮（版权与来源）。验收：来源、许可、署名完整，可离线复核。

**完成**：
- **Commons 元数据核对**（新增 `scripts/image_rights.py`）：对 174 张已登记 Commons 图片批量查询官方 `extmetadata`，逐图比较「我们记录的许可」与 Commons 公布的许可、解析作者、检测 NC/ND。结果写入 `data/seed/image-attribution.json`：
  - **174 条 · 0 处许可不一致**（记录是准确的）；
  - **1 条作者未提供**（Sancerre）→ 明确记录原因并只署名来源页，不编造作者；
  - `--check` 完全离线：台账覆盖全部登记图片、许可一致且在白名单内、禁止出现 NC/ND。
- **署名修复**：15 处占位/无效署名（`Unknown author Unknown author`、`No machine-readable author…`、`User:X`、`Wikimedia Commons contributors`）按 Commons 解析结果改为可读作者（如 Luidger、ScottDavis、T.o.m.~commonswiki）或明确「Unknown author（Wikimedia Commons）」；品种卡片现在逐图显示「图片：作者 · 许可」。
- **可见署名补全**：首页 Hero 署名从「仅 sm 以上绝对定位」改为所有视口常显的图注；知识文章图解图注补作者「uWine Knowledge Team · CC BY-SA 4.0」；酒庄图库注明「许可未登记，不得转载或再利用」。
- **许可政策**（新增 `docs/visual/IMAGE_LICENSING.md`）：资产分类与许可、署名格式、Commons 核对、商业使用、已知缺口（根目录尚无 LICENSE、1 张作者缺失、235 张外链未自托管）、更正与下架流程、检查命令；明示不是法律意见。
- **CI**：新增 `image_rights.py --check` 与 `image_variants.py --check`。

**修改文件**：`scripts/image_rights.py`（新）、`data/seed/image-attribution.json`（新）、`data/seed/images.json`、`data/seed/grape-images.json`、`scripts/image_audit.py`（无逻辑变更，清单重生成）、`docs/visual/image-manifest.json`、`docs/visual/IMAGE_AUDIT.md`、`docs/visual/IMAGE_LICENSING.md`（新）、`docs/visual/ALT_AUDIT.md`、`apps/site/src/pages/index.astro`、`apps/site/src/components/GrapeExplorer.tsx`、`apps/site/src/pages/knowledge/[id].astro`、`apps/site/src/pages/atlas/[id].astro`、`.github/workflows/ci.yml`、`tests/test_image_rights_r58.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**页面效果**：首页封面署名在手机上也可见；品种卡片带逐图署名；知识图解与酒庄图库的版权说明更完整。

**测试**：
- Python **874/874** OK（861 + 13）· 图片审计 383 条 0 硬错误 · 权利台账离线检查 OK（1 条已记录警告）· 无障碍审计 569 页 0 问题。
- `astro check` 0 错误 0 警告（10 hints）· 构建 **569 页** · 内链 **28,855** 0 断链。
- 版权测试（13 项）：台账覆盖 174 张、离线通过、唯一作者缺失、无许可不符/禁用许可、许可归一化、占位署名清除、卡片署名、Hero 常显、图解作者、酒庄图库权利说明、政策文档关键条款、CI 检查、离线检查无网络。
- Playwright 明/暗 × 1440/390 共 4 组合 × 8 项 = **32/32 通过**：Hero 署名可见且含许可、品种卡片署名可见且含许可、图解作者、酒庄图库权利说明、横向溢出 0、JS 错误 0。

**内容质量检查**：许可以 Commons 官方元数据为准；作者缺失如实记录；不声称完成法律审查；不把外链展示当作再分发授权。

**遗留问题**：仓库根目录仍无 LICENSE（需所有者决定）；1 张图片作者不可考；235 张图片仍为外链；未做法律意见。

**下一轮**：R59 全站视觉一致性 QA。

---

## R59 — 全站视觉一致性 QA：令牌扫描 + 568 页真实浏览器检查（2026-12-21）✅

**依据**：新一批 20 轮之第 18 轮（一致性 QA）。验收：全站视觉语言一致、无回归。

**完成**：
- **一致性扫描器**（新增 `scripts/visual_consistency.py`）：检查低于 AA 下限的 `text-ink/N`（N<72）、原始 Tailwind 调色板类名、任意十六进制类名、行内 style 十六进制、单文件重复 id、多个 h1。87 个源文件。
  - 首轮发现 **33 项**：SommelierApp/TastingLab 的 `red-*` 原始色 12 项、首页 Hero 固定色任意值 12 项、SiteSearch 背板 1 项、AtlasMap 内联色 9 项。
  - 修复：红/错误提示改用 `danger` 令牌；Hero 固定配色收进 `global.css` 的 `.hero-shell` 变量与 `.hero-fg/.hero-fg-soft/.hero-accent/.hero-cta/.hero-outline` 工具类；搜索对话框背板改 `bg-ink/60`。
  - AtlasMap 的 9 处内联色是 MapLibre canvas 绘制表达式，无法读取 Tailwind 类，登记为**显式例外**（报告中写明理由），不是静默忽略。
  - 最终：**0 项问题 · 9 项已登记例外**；`--check` 已接入 CI。
- **全站真实浏览器检查**（Playwright，读取 Sitemap 的 568 个页面）：390px 与 1440px 各跑一遍，逐页检查 HTTP 200、**恰好一个 h1**、无重复 id、无横向溢出、无 JS 错误 → **568/568 × 2 全部通过**。
- 报告：`docs/visual/CONSISTENCY_REPORT.md`。

**修改文件**：`scripts/visual_consistency.py`（新）、`docs/visual/CONSISTENCY_REPORT.md`（新）、`apps/site/src/styles/global.css`、`apps/site/src/pages/index.astro`、`apps/site/src/components/SommelierApp.tsx`、`apps/site/src/components/TastingLab.tsx`、`apps/site/src/components/SiteSearch.astro`、`.github/workflows/ci.yml`、`tests/test_visual_consistency_r59.py`（新）、`docs/visual/ALT_AUDIT.md`、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**测试**：
- Python **883/883** OK（874 + 9）· `astro check` 0 错误 0 警告（10 hints）· 构建 **569 页** · 内链 **28,855** 0 断链 · 图片审计 383 条 0 硬错误 · 无障碍审计 569 页 0 问题。
- 一致性测试（9 项）：真实扫描 0 问题、MapLibre 例外有理由、报告最新、调色板正则、合成漂移六类全部检出、Hero 颜色集中、组件中无原始红色、CI 步骤。
- Playwright 全站：**390px 568/568**、**1440px 568/568**（唯一 h1、重复 id、横向溢出、JS 错误全部通过）。

**内容质量检查**：例外显式登记；不删除检查项来“通过”；修复的是真实漂移（原始色/任意值），不是改报告。

**遗留问题**：MapLibre 内联色仍为硬编码（canvas 限制）；视觉检查是 DOM 级而非人眼审美评审。

**下一轮**：R60 图片工程最终验收。

---

## R60 — 图片工程最终验收：汇总报告 + 文档索引（2026-12-21）✅

**依据**：新一批 20 轮之第 19 轮（图片工程验收）。验收：Manifest、版权、性能、无障碍汇总可复核。

**完成**：
- **验收报告生成器**（新增 `scripts/image_acceptance.py`）：直接调用三项静态审计（资产/版权/变体），汇总为 `docs/visual/IMAGE_ACCEPTANCE.md`（结论、资产清单、真实覆盖率、版权、WebP 性能、已知缺口、复现命令）；`--check` 校验报告与审计均最新，已接入 CI。
- **验收结论**：✅ 通过。383 条资产（本地 148：59 JPG + 59 WebP + 30 SVG；外链 235）；版权台账 174 张、0 许可不一致、1 条作者缺失已记录；59 个 WebP 变体合计缩小约 1,325 KB。
- **覆盖率如实保留**：品种果串 32/108、叶片 18/108；知识文章图解 24/24；产区 235/280；酒庄 0/59。报告明说「摄影覆盖率仍然低，本环境无法核实新照片的品种对应关系，不批量导入、不用 AI 图冒充」。
- **文档索引**（新增 `docs/visual/README.md`）：串联视觉规范、许可政策、验收、资产审计、alt 审计、一致性报告与派生清单。

**修改文件**：`scripts/image_acceptance.py`（新）、`docs/visual/IMAGE_ACCEPTANCE.md`（新）、`docs/visual/README.md`（新）、`.github/workflows/ci.yml`、`tests/test_image_acceptance_r60.py`（新）、`README.md`、`README.zh-CN.md`（状态块计数）、`docs/audit/ITERATION_LOG_2026-12.md`。

**测试**：
- Python **890/890** OK（883 + 7）· 三项图片静态审计通过 · 治理/关系/一致性/无障碍审计均通过。
- 验收测试（7 项）：静态审计全部通过、数字来自真实审计（383/148/32/18/24/174/0/59）、报告最新、必需章节与缺口、不声称摄影已完成、文档索引完整、CI 检查。
- 未跑 Playwright：本轮无 UI 变更（仅报告/文档/CI）。

**内容质量检查**：所有数字由脚本重算；缺口逐条列出；没有把「工程体系完成」写成「配图完成」。

**遗留问题**：见验收报告第 6 节（酒庄/国家无图、外链未自托管、8 张待复核、无 AVIF、无 LICENSE、品种准确性需人工确认）。

**下一轮**：R61 全量回归与最终验收。

---

## R61 — 全量回归与最终验收（2026-12-21）✅

**依据**：新一批 20 轮之第 20 轮（总控验收）。验收：FINAL_ACCEPTANCE + 全绿 CI。

**完成**：
- 全量回归：数据校验、890 项 Python 测试、169 项 Node 测试、类型检查、生产构建、内链、JS/CSS 预算、文档状态块、数据治理、关系图谱、品种覆盖、Radar 质量、密钥扫描、功能矩阵生成物、四项图片审计、视觉一致性、无障碍审计。
- 全站浏览器检查：Sitemap 的 568 个页面在 390px 与 1440px 各跑一遍（唯一 h1、无重复 id、无横向溢出、无 JS 错误）。
- 撰写 `docs/audit/FINAL_ACCEPTANCE_VISUAL_2026-12.md`：20 轮提交表、最终回归、真实资产计数、11 步验收矩阵、未做到的部分与诚实声明。
- 注意：并行跑「构建」与「读取 dist 的 Python 测试」会产生假失败（测试读到正在重写的产物）；本轮已改为构建完成后再单独跑测试，890/890 通过。

**修改文件**：`docs/audit/FINAL_ACCEPTANCE_VISUAL_2026-12.md`（新）、`docs/audit/ITERATION_LOG_2026-12.md`。

**验证**：
- Python **890/890** · Node **169/169** · `astro check` 0/0 · 构建 **569 页** · 内链 **28,855** 0 断链 · JS 1485.7 KB / CSS 38.7 KB · 图片 383 条 0 硬错误 · 版权 174 张 0 不一致 · 无障碍 569 页 0 问题 · 一致性 0 问题 · 全站 568/568 @390 与 @1440。
- 推送后确认 CI / Link check / Deploy GitHub Pages 成功，并对线上 `/uWine/` 冒烟。

**内容质量检查**：不把工程体系完成写成配图完成；摄影覆盖率与所有缺口如实列出。

**遗留问题**：见最终报告第 5 节。

**下一轮**：无（新一批 20 轮结束）。

---

## 维护（R61 后）— 首页文案精简（2026-12-21）

按用户要求，从首页移除 6 处说明性文字，其余结构与计数保留：
「无需账号；品鉴与酒窖记录只存本机浏览器」「按任务进入，而不是按模块找入口」
「KNOWLEDGE → INTELLIGENCE → DISCOVERY → NETWORK」「以下均为采集线索（S1）…合成样例不进入首页。」
「推荐是核心，诗意是差异化体验」「状态说明：当前为本地规则引擎…页面不会伪装成已交付。」

**验证**：890 Python 测试 OK · 构建 569 页 · 内链 28,855 条 0 断链 · Playwright（明 1440 / 暗 390）无横向溢出、唯一 h1、无 JS 错误；构建产物确认 6 处文字均不存在、统计计数行保留。

---

## 维护（R61 后）— Atlas 地图标签错位修复（2026-12-21）

**现象**：`/atlas/` 的地图与标签错位，缩小地图后标签才出现在视野内。

**根因**：`AtlasMap.tsx` 从未引入 `maplibre-gl/dist/maplibre-gl.css`。地图画布本身能渲染，但标记元素缺少 `position:absolute` 等官方样式，被当作普通流内容排在画布下方（实测标记相对画布顶部偏移约 500px），所以标签与地理坐标不对应，缩小后才“回到”可见区域。

**修复**：
- 在 `AtlasMap.tsx` 引入官方样式表（随岛打包，所有挂载地图的页面生效）。
- 实测修复后 26 个国家标记全部 `position:absolute`，标记坐标与 Web Mercator 投影的最大偏差为 16px（即刻意的国家标签避让偏移），1440 与 390 视口均通过。
- CSS 体积由 38.7 KB 增至 108.3 KB（官方地图样式约 71 KB），预算从 48 KB 调整为 **120 KB**，并在 `js-budget.json` 写明原因。
- 新增回归测试 `tests/test_atlas_marker_css.py`（5 项）：样式表只引入一次、MapLibre 是声明依赖、全局样式不覆盖 marker 定位、构建 CSS 含 marker/map 定位规则、预算记录原因。

**验证**：895 Python 测试 OK · 构建 569 页 · 内链 0 断链 · JS 预算通过（CSS 108.3 KB / 120 KB）· Playwright 标记对齐检查通过。

---

## 维护（R61 后）— Atlas「按国家浏览产区」加国旗（2026-12-21）

按用户要求，在 `/atlas/` 的国家卡片与 `/atlas/country/<id>/` 标题上显示国旗。

- 新增 `data/curated/country-codes.json`：26 个国家的 ISO 3166-1 alpha-2 代码（英国 GB、新西兰 NZ、南非 ZA、格鲁吉亚 GE），明确「只用于国旗视觉，不是政治边界声明」。
- 新增 `lib/country-flag.ts`：由 ISO 代码生成 regional-indicator 国旗表情；系统不支持国旗 emoji 时自然退化为 `FR` 等字母，不加载任何外部图片，无版权问题。
- 国旗 `aria-hidden="true"`：国家名称已是文本，不重复朗读。
- 测试：Node 6 项（转换、非法输入、26 国覆盖、唯一性、特殊代码）、Python 8 项（代码表、页面接入、无外部旗帜图床、构建产物 26 面旗与法国页 FR）；Playwright 明 1440 / 暗 390 各 6 项通过。
- 903 Python 测试 OK · 176 Node 测试 OK · 构建 569 页 · 内链 0 断链。

---

## 维护（R61 后）— 新增酒庄：巴斯克酒庄（Los Vascos，智利科尔查瓜）（2026-12-21）

按用户要求，从 DBR Lafite 官方站采集巴斯克酒庄信息并更新到 uWine 的产区与酒庄档案。

- **新酒庄档案** `data/seed/wineries-vascos.json`（`winery-los-vascos`，母产区 `region-colchagua`）：名称/别名、风土四维、庄园面积 3,600 公顷（640 公顷葡萄园）、海拔约 150 米、距海岸 40 公里、六个主要品种、树龄、历史（18 世纪巴斯克家族 → 1988 年 DBR Lafite 收购 → 2023 B Corp）、可持续认证，以及官方列出的 5 个酒款系列与工艺摘要。
- **来源登记**：新增 `src-los-vascos-official`（dbrlafite.cn，B 级权威，许可 restricted，只允许 fact/summary/link）。
- **图片**：官方站图片受版权保护，未复制；酒庄页显示明确占位并链接到官方页面。Commons 上没有 Los Vascos 的授权图片。
- **修正错误图片**：`region-colchagua` 原先登记的是一张 **Yarra Valley（澳大利亚）** 照片，与科尔查瓜无关 → 换成 Commons 上真实的科尔查瓜酒庄照片（Hiroki Ogawa，CC BY 3.0），版权台账同步核对。
- **坐标**：Peralta/Peralillo 镇中心近似（Wikidata Q51095），明确标 manual-approx，酒庄精确位置未公布；示意范围标注 `schematic_not_official_boundary`。
- **数据口径**：官方自述与独立核验分开；`verification_status: pending`，不把酒庄宣传当作第三方证实；不收录价格/评分/奖项。
- **计数更新**：酒庄 59→60，Atlas 实体 339→340，关系边 416→417；相关测试与生成报告同步（903 Python 测试 OK · 176 Node 测试 OK · 570 页构建 · 0 断链）。

---

## 维护（R61 后）— 新增：法国五大一级庄（2026-12-21）

按用户要求采集 1855 年五大一级庄并加入 uWine Atlas：拉菲酒庄（Château Lafite Rothschild）、拉度酒庄（Château Latour）、玛歌酒庄（Château Margaux）、木桐酒庄（Château Mouton Rothschild）、侯伯王酒庄（Château Haut-Brion）。

- **数据文件** `data/seed/wineries-premiers.json`（5 个 winery 实体）：
  - 母产区分别为 `appellation-pauillac`（拉菲/拉度/木桐）、`appellation-margaux`（玛歌）、`appellation-pessac-leognan`（侯伯王）。
  - 坐标来自 **Wikidata P625**（真实坐标，逐实体标 QID），并生成明确标注的示意范围（`schematic_not_official_boundary`，非边界）。
  - 档案字段：所有者、葡萄园面积、品种构成、产量、二级/其它酒款、历史要点、酒款列表；全部取自 en.wikipedia 条目（2026-12-21 访问），未收价格、评分或拍卖纪录。
  - `verification_status: pending`：坐标已核（Wikidata），面积/产量等档案口径待酒庄官方资料复核；官方自述与维基陈述分开标注。
- **图片**：5 张 Wikimedia Commons 图片（逐图许可与作者已登记进 images.json 与版权台账）：
  - 拉菲（PA，CC BY-SA 4.0）· 拉度（Benjamin Zingg，CC BY-SA 2.5）· 玛歌（BillBl，CC BY 2.0）· 木桐（Jack ma，CC BY-SA 3.0）· 侯伯王（Henry Salomé，CC BY-SA 4.0）。
- **计数变化**：酒庄 60→65，Atlas 实体 340→345，关系边 417→422，图片资产 383→388（版权台账 175→180），页面 570→575。
- **验证**：903 Python 测试 OK · 176 Node 测试 OK · 575 页构建 · 29,589 条内链 0 断链 · 图片审计 388 条 0 硬错误 · 版权台账 180 条 0 许可不一致 · 无障碍 575 页 0 问题。

---

## 维护（R61 后）— 新增：意大利名庄 7 家（2026-12-21）

按用户要求补充意大利名庄（「ABBBA」未对应到具体酒庄，按意大利名庄整体处理）。只收录有真实维基条目、可核对事实的酒庄：

| 酒庄 | 产区（母实体） | 要点 |
|---|---|---|
| 安东尼世家 Marchesi Antinori | region-tuscany | 1385 年起家族史；Tignanello 47 公顷（1982 起 85% 桑娇维塞）、Solaia 10 公顷（1978 首发）、Badia a Passignano 325 公顷、Guado al Tasso 900 公顷、Castello della Sala 500 公顷 |
| 圣圭多庄园 Tenuta San Guido | appellation-bolgheri | 1948 年 Sassicaia；75 公顷，85% 赤霞珠 / 15% 品丽珠；约 180,000 瓶；Guidalberto、Le Difese |
| 嘉雅酒庄 Gaja | appellation-barbaresco | 1859 年创立；Angelo Gaja；皮埃蒙特约 100 公顷、蒙塔奇诺 27 公顷、Bolgheri 100 公顷；单一园与 Darmagi、Gaia & Rey |
| 贾科莫·孔特诺 Giacomo Conterno | appellation-barolo | 传统派；Cascina Francia 16 公顷、Arione 9 公顷（2015）；Monfortino 仅杰出年份；年产 1,800–2,100 箱 |
| 马斯特罗贝拉尔迪诺 Mastroberardino | region-campania | 1878 年创立；Taurasi DOCG、Aglianico 单一品种；60 公顷；庞贝 Villa dei Misteri 项目 |
| 卡德尔博斯科 Ca' del Bosco | region-franciacorta | 1969 年 Erbusco 创立；>230 英亩；Franciacorta 传统法 |
| 法拉利特伦托 Ferrari Trento | region-trentino | 传统法起泡；Giulio Ferrari 创立，1952 年 Lunelli 接手；Trentodoc |

- **数据** `data/seed/wineries-italy.json`：坐标为 Wikidata P625（5 家）；Ca' del Bosco、Ferrari Trento 的 Wikidata 条目无坐标，明确标为母产区中心近似。事实取自 en.wikipedia 条目（2026-12-21 访问），面积/产量待官方复核，整体状态「待核验」。不收价格、评分或拍卖纪录。
- **图片**：Commons 上只有 Ca' del Bosco 酒庄实景（Monica CadelBosco，CC BY-SA 4.0）与 Mastroberardino 的 Radici Taurasi Riserva 酒瓶（Tomas er，CC BY-SA 3.0）；其余 5 家显示明确占位。`RegionImage` 新增可选 `alt`，酒瓶图不被描述成酒庄建筑。
- **计数**：酒庄 65→72，Atlas 实体 345→352，关系边 422→429，图片资产 388→390（版权台账 180→182），页面 575→582。
- **验证**：903 Python 测试 OK · 176 Node 测试 OK · 582 页构建 · 29,965 条内链 0 断链 · 图片审计 390 条 0 硬错误 · 版权台账 182 条 0 许可不一致 · 无障碍 582 页 0 问题。

---

## 维护（R61 后）— 新增：澳大利亚名庄 9 家（2026-12-21）

按用户「澳大利亚的」要求补充澳洲名庄，只收录有真实维基条目、可核对事实的酒庄：

| 酒庄 | 产区（母实体） | 要点 |
|---|---|---|
| 奔富 Penfolds | region-barossa | 1844 年阿德莱德创立；Grange；Magill Estate 5.34 公顷；现属 Treasury Wine Estates |
| 亨施克 Henschke | region-barossa | 伊甸谷 Keyneton；Hill of Grace（1958 首发，Langton’s Exceptional） |
| 御兰堡 Yalumba | region-barossa | 1847 年 Samuel Smith 创立；Angaston；First Families of Wine |
| 达伦堡 d’Arenberg | region-mclaren-vale | 1912 年创立；Osborn 家族；The Dead Arm；Cube（2017） |
| 露纹 Leeuwin Estate | region-margaret-river | 1973 年 Horgan 家族；Art Series 霞多丽；约 60,000 箱；121 英亩 |
| 瓦斯·菲利克斯 Vasse Felix | region-margaret-river | 1967 年 Dr Tom Cullity；玛格丽特河第一家酒庄 |
| 卡伦 Cullen Wines | region-margaret-river | 1971 年；45 公顷；约 20,000 箱；2006 起碳中和 |
| 曼特尔角 Cape Mentelle | region-margaret-river | 1970 年创立（创始五家）；Jimmy Watson 1983/84；Endeavour Group |
| 禾富 Wolf Blass | region-barossa | 1966 年 Wolfgang Blass 创立；1991 Mildara / 1997 Foster’s |

- **数据** `data/seed/wineries-australia.json`：坐标 Wikidata P625（8 家）；Penfolds 的 Wikidata 无坐标，明确标为巴罗萨产区中心近似。事实取自 en.wikipedia 条目（2026-12-21 访问），整体「待核验」，不收价格/评分/拍卖纪录。
- **图片**：Commons 授权图片 2 张（Yalumba Winery，Stephen Michael Barnett，CC BY 2.0；Vasse Felix Winery，Mark Pegrum，CC BY-SA 2.0）；其余 7 家明确占位。
- **计数**：酒庄 72→81，Atlas 实体 352→361，关系边 429→438，图片资产 390→392（版权台账 182→184），页面 582→591。
- **验证**：903 Python 测试 OK · 176 Node 测试 OK · 591 页构建 · 30,453 条内链 0 断链 · 图片审计 392 条 0 硬错误 · 版权台账 184 条 0 许可不一致 · 无障碍 591 页 0 问题。

---

## 维护（R61 后）— 新增：智利 / 德国 / 西班牙名庄 8 家（2026-12-21）

按用户「智利 德国 西班牙 继续」要求补充三国名庄。为保证逐家质量，本轮每国只收有真实维基条目、可核对事实的代表性酒庄：

| 酒庄 | 国家/产区（母实体） | 要点 |
|---|---|---|
| 干露酒庄 Concha y Toro | 智利 · region-maipo | 1883 年创立；拉美最大生产/出口商、全球前十；Casillero del Diablo、Don Melchor |
| 安杜拉加酒庄 Viña Undurraga | 智利 · region-maipo | 1885 年；塔拉甘特；1,700 公顷；出口 75% |
| 卢森博士酒庄 Weingut Dr. Loosen | 德国 · region-mosel | Ernst Loosen；摩泽尔；雷司令；年逾 130,000 瓶 |
| 约翰内斯堡城堡酒庄 Schloss Johannisberg | 德国 · region-rheingau | 修道院起源；50 公顷雷司令；晚收/冰酒；自称最古老雷司令园 |
| 顿霍夫酒庄 Weingut Hermann Dönnhoff | 德国 · region-nahe | 家族自 1750 年；20 公顷（80% 雷司令）；约 10,000 箱 |
| 贝加西西里亚 Vega Sicilia | 西班牙 · region-ribera-del-duero | 1864 年；Álvarez 家族 1982 年起；Único |
| 洛佩斯·德·埃雷迪亚 Bodegas López de Heredia | 西班牙 · region-rioja | 1877 年；约 420 英亩；传统美国橡木；Viña Tondonia 等 |
| 瑞格尔侯爵 Marqués de Riscal | 西班牙 · region-rioja | 1858 年；Elciego；2006 年葡萄酒之城（Gehry 酒店） |

- **数据** `data/seed/wineries-chile-germany-spain.json`：坐标 Wikidata P625（4 家）；Undurraga、Dr. Loosen、Vega Sicilia 无坐标 → 明确标母产区中心近似。Concha y Toro 的 Wikidata 坐标位于莫莱大区，与条目所称圣地亚哥总部不一致，已如实写在 centroid_source。事实取自 en.wikipedia 条目（2026-12-21 访问），整体「待核验」，不收价格/评分/拍卖纪录。
- **图片**：Commons 授权图片 2 张（Concha y Toro，Paulo JC Nogueira，CC BY-SA 3.0；Vega Sicilia，moctavio，CC BY 2.0）；其余 6 家明确占位。
- **计数**：酒庄 81→89，Atlas 实体 361→369，关系边 438→446，图片资产 392→394（版权台账 184→186），页面 591→599。
- **验证**：903 Python 测试 OK · 176 Node 测试 OK · 599 页构建 · 图片审计 394 条 0 硬错误 · 版权台账 186 条 0 许可不一致 · 无障碍 599 页 0 问题。

---

## 维护（R61 后）— 新增：波尔多重点产区名庄 5 家（2026-12-21）

按用户「补全所有产区 3–5 家顶级酒庄」的清单分批执行，本轮先做玛歌 / 佩萨克-雷奥良 / 圣朱利安：

| 酒庄 | 母产区 | 要点 |
|---|---|---|
| 宝马酒庄 Château Palmer | appellation-margaux | 1855 三级庄；1814 年 Charles Palmer 购入；1998 年起二级酒 |
| 鲁臣世家 Château Rauzan-Ségla | appellation-margaux | 1855 二级庄；51 公顷（61% 赤霞珠 / 35% 梅洛）；Chanel 持有 |
| 美讯酒庄 Château La Mission Haut-Brion | appellation-pessac-leognan | 格拉夫 1953 列级；1983 年起 Domaine Clarence Dillon；1991 年起 La Chapelle 二级酒 |
| 雄狮酒庄 Château Léoville-Las Cases | appellation-saint-julien | 1855 二级庄；97 公顷（65% 赤霞珠）；Delon 家族；2007 年起小雄狮 |
| 宝嘉龙 Château Ducru-Beaucaillou | appellation-saint-julien | 1855 二级庄；50 公顷砾石；70% 赤霞珠 / 30% 梅洛；1995 年起 La Croix |

- **数据** `data/seed/wineries-bordeaux-more.json`：坐标 Wikidata P625（5 家全部真实坐标），事实取自 en.wikipedia 条目（2026-12-21 访问），整体「待核验」，不收价格/评分/拍卖纪录。
- **图片**：4 张 Commons 授权图（Palmer 公共领域 Ken Case；Rauzan-Ségla 与 La Mission，Benjamin Zingg，CC BY-SA 2.5；Ducru 葡萄园，Megan Mallen，CC BY 2.0）；雄狮无图 → 明确占位。
- **计数**：酒庄 89→94，Atlas 实体 369→374，关系边 446→451，图片资产 394→398（版权台账 186→190），页面 599→604。
- **进度**：玛歌 3/3 完成；佩萨克-雷奥良 2、圣朱利安 2，下一轮各补 1 家即达标。其余 17 个重点产区依次进行。
- **验证**：903 Python 测试 OK · 176 Node 测试 OK · 604 页构建 · 图片审计 398 条 0 硬错误 · 版权台账 190 条 0 许可不一致 · 无障碍 604 页 0 问题。

---

## 维护（R61 后）— 第二批名庄：龙船、骑士庄园、布鲁诺·贾科萨（2026-12-21）

继续按 20 区清单执行：

| 酒庄 | 母产区 | 要点 |
|---|---|---|
| 龙船酒庄 Château Beychevelle | appellation-saint-julien | 1855 四级庄；二级酒 Amiral de Beychevelle |
| 骑士庄园 Domaine de Chevalier | appellation-pessac-leognan | 格拉夫 1953/1959 红白均列级；位于 Léognan |
| 布鲁诺·贾科萨 Bruno Giacosa | appellation-barbaresco | Neive；传统派内比奥罗；20 公顷；约 400,000 瓶/年；Falletto / Casa Vinicola 双线 |

- **进度**：玛歌 3/3、佩萨克-雷奥良 3/3、圣朱利安 3/3 达标；巴巴莱斯科 2（Gaja、Giacosa）；巴罗洛 2（Conterno、Rinaldi）；其余产区待续。
- **来源限制**：Wikipedia API 在连续查询后触发 429 限流，龙船与骑士庄园的完整正文未能取得；已取得的字段保留来源，未取得的面积/品种等**明确留空待补**，不以常识填充。贾科萨条目完整取得。
- **数据** `data/seed/wineries-bordeaux-piedmont-more.json`：坐标 Wikidata P625（2 家）；Giacosa 无坐标 → 巴巴莱斯科中心近似。整体「待核验」，不收价格/评分/拍卖纪录。
- **图片**：龙船 1 张 Commons 图（PA，CC BY-SA 4.0）；骑士庄园与贾科萨无可用图 → 明确占位。
- **计数**：酒庄 94→97，Atlas 实体 374→377，关系边 451→454，图片资产 398→399（版权台账 190→191），页面 604→607。
- **验证**：903 Python 测试 OK · 176 Node 测试 OK · 607 页构建 · 图片审计 399 条 0 硬错误 · 版权台账 191 条 0 许可不一致 · 无障碍 607 页 0 问题。

---

## 维护（R61 后）— 第三批名庄：普朗、福尔拉茨、埃伯巴赫、平古斯（2026-12-21）

| 酒庄 | 母产区 | 要点 |
|---|---|---|
| 普朗酒庄 Weingut Joh. Jos. Prüm | region-mosel | 贝恩卡斯特-韦伦；摩泽尔德国葡萄酒生产商 |
| 福尔拉茨城堡酒庄 Schloss Vollrads | region-rheingau | 城堡与酒庄；酿酒历史 >800 年 |
| 埃伯巴赫修道院 Eberbach Abbey | region-rheingau | 前西多会修道院（Eltville）；黑森州重要建筑遗产；《玫瑰之名》取景地 |
| 平古斯酒庄 Dominio de Pingus | region-ribera-del-duero | Quintanilla de Onésimo；La Horra 葡萄园；旗舰 Pingus、二级酒 Flor de Pingus |

- **排除的候选（不硬凑）**：`Egon Müller` 条目是摩托车赛车手；`Robert Weil` 是消歧义页；`Santa Carolina` 是莫桑比克岛屿而非智利酒庄；`Wirra Wirra` 命中的是火车站。均未登记为酒庄。
- **进度**：莱茵高 3/3 达标；摩泽尔 2、杜罗河岸 2，下一轮各补 1 家。玛歌、佩萨克-雷奥良、圣朱利安、波亚克、里奥哈、巴罗萨、玛格丽特河、科尔查瓜、麦波、贺兰山东麓、乌科谷、胡米亚已达 3+。
- **来源限制**：普朗/福尔拉茨/平古斯条目较短，面积、品种等字段如实留空；埃伯巴赫条目是修道院建筑条目，不据此编造酿酒参数。
- **计数**：酒庄 97→101，Atlas 实体 377→381，关系边 454→458，图片资产 399→401（版权台账 191→193），页面 607→611。
- **验证**：903 Python 测试 OK · 176 Node 测试 OK · 611 页构建 · 图片审计 401 条 0 硬错误 · 版权台账 193 条 0 许可不一致 · 无障碍 611 页 0 问题。

---

## 维护（R61 后）— 第四批名庄：威利·舍费尔、弗里茨·哈格、阿尔多·孔特诺、巴托洛·马斯卡雷洛（2026-12-21）

| 酒庄 | 母产区 | 要点 |
|---|---|---|
| 威利·舍费尔 Weingut Willi Schaefer | region-mosel | Graach；摩泽尔生产商；坐标 Wikidata |
| 弗里茨·哈格 Weingut Fritz Haag | region-mosel | Brauneberg；摩泽尔生产商；坐标 Wikidata |
| 阿尔多·孔特诺 Poderi Aldo Conterno | appellation-barolo | Monforte d’Alba；巴罗洛；Aldo Conterno（1931–2012） |
| 巴托洛·马斯卡雷洛 Bartolo Mascarello | appellation-barolo | Cantina Mascarello；1945 年入行；巴罗洛 |

- **排除的错误候选**：`Fontanafredda` 条目是同名弗留利市镇（人口约 1.2 万），不是酒庄，未登记。
- **进度**：摩泽尔 4、巴罗洛 3 达标；莱茵高 3；杜罗河岸 2、巴巴莱斯科 2、麦克拉伦谷 2、麦波 3（干露/安杜拉加/圣丽塔所在的 Maipo 已达 3? 实为 2）。其余继续。
- **深度说明**：两处巴罗洛条目是人物条目（酿酒师），只记录条目中明确陈述的酒庄信息；面积、品种等未取得字段留空，不猜测。
- **计数**：酒庄 101→105，Atlas 实体 381→385，关系边 458→462，页面 611→615（无新增图片，图片资产仍 401，版权台账 193）。
- **验证**：903 Python 测试 OK · 176 Node 测试 OK · 615 页构建 · 图片审计 401 条 0 硬错误 · 无障碍 615 页 0 问题。

---

## 维护（R61 后）— 第五批：科里奥尔、塔拉帕卡（2026-12-21）

| 酒庄 | 母产区 | 要点 |
|---|---|---|
| 科里奥尔酒庄 Coriole Vineyards | region-mclaren-vale | 麦克拉伦谷酒庄；条目未给更多细节 |
| 塔拉帕卡酒庄 Viña Tarapacá | region-maipo | 1874 年 Francisco de Rojas y Salamanca 创立于 Isla de Maipo；2008 年起属 VSPT Wine Group |

- **排除的错误候选**：`Hardys` 是消歧义页；`Pesquera` 是消歧义页；`Santa Rita (winery)`、`Viña Santa Carolina`、`Bodegas Emilio Moro`、`Protos (winery)`、`Bruno Rocca`、`La Spinetta` 均无对应条目。均未登记。
- **进度**：麦克拉伦谷 3、麦波 3 达标。仍差：杜罗河岸 2、巴巴莱斯科 2、纳埃 1；蒙塔希诺、瓦坡里切拉、普里奥拉特为 0。
- **深度说明**：两家条目较短且无坐标，坐标用母产区中心近似并明确标注；面积、品种等未取得字段留空。
- **计数**：酒庄 105→107，Atlas 实体 385→387，关系边 462→464，页面 615→617（无新增图片）。
- **验证**：903 Python 测试 OK · 176 Node 测试 OK · 617 页构建 · 图片审计 401 条 0 硬错误 · 无障碍 617 页 0 问题。

---

## 维护（R61 后）— 第六批：克洛斯·莫加多（2026-12-21）

| 酒庄 | 母产区 | 要点 |
|---|---|---|
| 克洛斯·莫加多 Clos Mogador | region-priorat | 1979 年 René Barbier III 与 Isabelle Meyer 在 Gratallops 创立；普里奥拉特 DOQ；1989 年首个联合年份获好评；坐标 Wikidata |

- **排除的错误候选**：`Bertani`、`Tommasi`、`Scala Dei` 均为姓氏/消歧义页，不是酒庄；`Produttori del Barbaresco`、`Schlossgut Diel`、`Emrich-Schönleber`、`Schäfer-Fröhlich`、`Tenuta Greppo`、`Il Poggione`、`Castello Banfi`、`Masi Agricola`、`Zenato`、`Mas Doix`、`Pago de Carraovejas` 等均无对应条目。未登记。
- **进度**：普里奥拉特 1。仍差：杜罗河岸 2、巴巴莱斯科 2、纳埃 1；蒙塔希诺、瓦坡里切拉为 0。
- **计数**：酒庄 107→108，Atlas 实体 387→388，关系边 464→465，图片资产 401→402（版权台账 193→194），页面 617→618。
- **验证**：903 Python 测试 OK · 176 Node 测试 OK · 618 页构建 · 图片审计 402 条 0 硬错误 · 版权台账 194 条 0 许可不一致 · 无障碍 618 页 0 问题。

---

## 维护（R61 后）— 第七批：官方站来源 4 家（2026-12-21）

维基条目耗尽后改用可达的官方站（7 个域名探测，4 个入选）：

| 酒庄 | 母产区 | 要点（官方自述） |
|---|---|---|
| 阿莱格里尼 Allegrini | appellation-amarone-valpolicella | 家族经营；Francesco/Giovanni/Matteo/Silvia；La Poja（100% Corvina）、Fieramonte Amarone、La Grola；1979 年 La Grola 种植 Corvina |
| 比昂迪-桑蒂 Biondi Santi | appellation-brunello-montalcino | Villa Greppo；自称「布鲁奈罗的创造者」；Brunello Riserva/Brunello/Rosso |
| 波焦内 Tenuta Il Poggione | appellation-brunello-montalcino | Sant’Angelo in Colle, Montalcino |
| 布鲁诺·罗卡 Bruno Rocca | appellation-barbaresco | 「自 1834 年在巴巴莱斯科务农」；Strada Rabajà 60 |

- **新增来源**：`src-allegrini-official`、`src-biondisanti-official`、`src-poggione-official`、`src-bruno-rocca-official`（commercial_service，B 级，restricted，fact/summary/link）。
- **深度与诚实**：官方站多为导航文本，只记录明确陈述的字段；面积、品种、产量等未取得字段留空，坐标为母产区中心近似并明确标注。官方自述不等于独立核验，整体状态「待核验」。
- **进度**：巴巴莱斯科 3 达标；蒙塔希诺 2；瓦坡里切拉 1。仍差：杜罗河岸 2、纳埃 1、普里奥拉特 1、蒙塔希诺 1、瓦坡里切拉 2。
- **计数**：酒庄 108→112，Atlas 实体 388→392，关系边 465→469，来源 15→19，页面 618→622（图片资产仍 402，版权台账 194）。
- **验证**：903 Python 测试 OK · 176 Node 测试 OK · 622 页构建 · 图片审计 402 条 0 硬错误 · 无障碍 622 页 0 问题。

---

## 维护（R61 后）— 第八批：马西、班菲、切雷托（2026-12-21）

| 酒庄 | 母产区 | 要点（官方自述） |
|---|---|---|
| 马西 Masi | appellation-amarone-valpolicella | 官网标题：瓦坡里切拉经典区的酒庄与酒窖 |
| 班菲 Banfi | appellation-brunello-montalcino | Castello di Poggio alle Mura, Montalcino；官网称参与塑造布鲁奈罗 |
| 切雷托 Ceretto | appellation-barbaresco | 朗格家族酒庄；Blangé Arneis（约 85 公顷，跨产地）、Bernardina Barbaresco DOCG、Bernardina Nebbiolo d’Alba（约 8 公顷） |

- **新增来源**：`src-masi-official`、`src-banfi-official`、`src-ceretto-official`（B 级，restricted，fact/summary/link）。
- **深度与诚实**：只记录官网明确陈述的字段；Masi 首页仅标题可读，因此档案很薄并如实留空。坐标为母产区中心近似。
- **进度**：蒙塔希诺 3 达标；巴巴莱斯科 4；瓦坡里切拉 2。仍差：杜罗河岸 2、纳埃 1、普里奥拉特 1、瓦坡里切拉 1。
- **计数**：酒庄 112→115，Atlas 实体 392→395，关系边 469→472，来源 19→22，页面 622→625（图片资产仍 402，版权台账 194）。
- **验证**：903 Python 测试 OK · 176 Node 测试 OK · 625 页构建 · 图片审计 402 条 0 硬错误 · 无障碍 625 页 0 问题。

---

## 维护（R61 后）— 第九批：埃米利奥·莫罗、泽纳托、马斯·多伊克斯（2026-12-21）

| 酒庄 | 母产区 | 要点（官方自述） |
|---|---|---|
| 埃米利奥·莫罗 Emilio Moro | region-ribera-del-duero | 家族酿酒逾 100 年；覆盖杜罗河岸与 El Bierzo；提及 Godello |
| 泽纳托 Zenato | appellation-amarone-valpolicella | Lugana、瓦坡里切拉经典区、Bolgheri；Lugana、Amarone、Ripassa |
| 马斯·多伊克斯 Mas Doix | region-priorat | Poboleda；1902 年起照料 llicorella 板岩上的歌海娜/佳丽酿；Les Crestes、Salanques、Poboleda、Doix、Salix |

- **新增来源**：emiliomoro.com、zenato.it、masdoix.com（B 级，restricted，fact/summary/link）。
- **进度**：杜罗河岸 3、瓦坡里切拉 3 达标；普里奥拉特 2。
- **未加入**：Álvaro Palacios 官网正文为空；Emrich-Schönleber、Schäfer-Fröhlich 首页只有新闻/奖项，没有可核实的档案事实 → 不登记薄档案。
- **计数**：酒庄 115→118，Atlas 实体 395→398，关系边 472→475，来源 22→25，页面 625→628（图片资产仍 402，版权台账 194）。
- **验证**：903 Python 测试 OK · 176 Node 测试 OK · 628 页构建 · 图片审计 402 条 0 硬错误 · 无障碍 628 页 0 问题。

---

## 维护（R61 后）— 第十批：纳埃与普里奥拉特补齐（2026-12-21/22）

| 酒庄 | 母产区 | 要点 |
|---|---|---|
| 埃姆里希-舍恩勒伯 Emrich-Schönleber | region-nahe | Monzingen；Werner/Frank Schönleber；约 20 公顷（85% 雷司令）；约 14 万瓶/年（德语维基） |
| 迪尔城堡 Schlossgut Diel | region-nahe | Burg Layen, Nahe（德语维基） |
| 阿尔瓦罗·帕拉西奥斯 Álvaro Palacios, S.L. | region-priorat | 1989 年 Gratallops 创立；24 公顷；年产 20 万升；Finca Dofí、Les Terrasses、L'Ermita 等（加泰罗尼亚语维基） |

- **新增来源**：`src-wikipedia-de`、`src-wikipedia-ca`（CC BY-SA，仅摘要事实并改写，逐条注明语言版本）。
- **里程碑**：纳埃 3、普里奥拉特 3 → 20 个重点产区全部达到 3 家以上（不表示全球 280 个产区都已覆盖，剩余仍按清单继续）。
- **深度与诚实**：只记录条目摘要中的事实；价格为规则禁止字段，未收录；面积/产量未载的留空。
- **计数**：酒庄 118→121，Atlas 实体 398→401，来源 25→27，页面 628→**646**（同期 Radar 自动采集新增情报页，页面数随数据变化），关系边 475→488。
- **验证**：903 Python 测试 OK · 176 Node 测试 OK · 646 页构建 · 图片审计 402 条 0 硬错误 · 无障碍 646 页 0 问题。
