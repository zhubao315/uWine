# 迭代测试日志（20 轮）

> 日期：2026-12-16 · 范围：品种库 MW 重构 + 知识体系升级 + 每日情报
> 方法：每轮一个明确问题 → 修复/补强 → 测试或截图证据；未通过项如实保留。

| 轮 | 主题 | 动作 | 结果（证据） |
|---|---|---|---|
| R01 | 品种核验脚本 | 编写 verify_grapes.py：逐标题抓维基全文，校存在性+英文名+已记载亲本词条 | 24/24 通过锚点（data/raw/grape-verification.json），状态改「已交叉核验」 |
| R02 | 图片一轮采集 | collect_grape_images.py：维基首图+Commons 叶片图，双批次 | 21 果串图 + 11 叶片图入图（授权+署名）；发现 3 个品种缺失 |
| R03 | 图片误报清洗 | 检出叶片槽误配（PDF 文件、梨树书扫描、Riesling Muscat 混杂图等共 9 处） | 逐一删除误报槽位；脚本加严：只收位图、叶片名必须含 leaf/blatt、混杂名拦截 |
| R04 | 图片二轮补采 | 定向搜索补缺口后复核文件名 | 24/24 有果串图、15/24 有叶片图（nerello 改用葡萄酒照片、riesling 改用纯种叶片图） |
| R05 | 深度数据补强 | grapes-deep.json 侧车：物候/树势/病害/土壤逻辑/化学/干预/感官分/香气化合物/气候谱系/搭配/误区/标杆酒庄（24 品种） | 构建时合并渲染；测试校验字段完整性与标杆产区引用有效（0 坏引用） |
| R06 | 总览页重构 | GrapeExplorer：搜索+颜色/Tier/气候/酒体/成熟期六维筛选 | 线上截图：筛选器与 Tier 卡正常，24/24 显示 |
| R07 | 分布地图联动 | 品种卡「分布地图」收窄 AtlasMap 至典型产区；详情页内嵌单品种地图 | 详情截图：波尔多色块聚焦正常 |
| R08 | 对比矩阵 | 勾选 2–4 品种同屏对比（分级/果皮/结构/香气/温度/陈年） | 组件渲染通过；勾选逻辑为前端状态 |
| R09 | 详情页七模块 | 图鉴→栽培→工艺→感官→产区→搭配→误区逐节渲染 | 赤霞珠页截图：七模块齐全，香气化合物（IPMP/TDN/萜烯/rotundone）按品种标注 |
| R10 | 结构化数据 | 详情页加 JSON-LD DefinedTerm | dist 产物 grep 命中 ld+json ✓ |
| R11 | 产区↔品种互链 | Atlas 详情页新增「知识库关联品种」区（反查典型产区） | 线上波尔多页 grep 命中 knowledge/grapes/cabernet-sauvignon ✓ |
| R12 | 品鉴实验室 | TastingLab：记录表单+localStorage+导出；加「填入实验模板」一键填充 | 发现页截图：表单渲染正常；模板按钮在产物中 ✓ |
| R13 | 工艺步骤锚点 | 流程步骤按关键词链接到下方技术卡（浸皮/发酵/MLF/橡木桶等） | 线上 HTML 检出 8+ 个 #tech-* 锚点 ✓ |
| R14 | 周报生成 | collect 新增 weekly-latest.md（近 7 天按源分组） | 文件生成（32 条窗口），标题为中文译名 |
| R15 | 无障碍抽查 | 感官条加 role=img + aria-label；图片 alt 含品种名 | dist grep 命中结构倾向 aria-label ✓（全站系统审计仍见 docs/audit） |
| R16 | 样例隔离复核 | 搜索索引移除演示信号；Radar 演示区加警示框 | 搜索产物不再含 type=信号 条目 ✓ |
| R17 | 移动端截图 | 390px 视口下品种总览 | 截图：Tier 卡堆叠、底部移动导航正常，无横向溢出证据 |
| R18 | 全量回归 | unittest 全套 + astro check + 构建 + 链接检查 | 56 测试通过；类型 0 错误；409 页构建；12099 内链 0 断链 |
| R19 | 部署回归 | Docker 重建并重启容器；公网 IP 五路由抽测 | healthy；/knowledge/grapes/ 等五页公网 200 ✓ |
| R20 | 收尾提交 | 本日志 + CHANGELOG 同步 + 提交 | 见 git log 末次提交 |

## 第二批迭代（R21–R30，2026-12-16）

| 轮 | 主题 | 动作 | 结果 |
|---|---|---|---|
| R21 | 品种全文核验 | verify_grapes.py 逐标题抓维基全文校存在性+英文名+已记载亲本词条 | 24/24 通过，报告 data/raw/grape-verification.json；徽标改「已交叉核验」 |
| R22 | 图片二轮补采 | collect_grape_images2.py 多语检索补叶片/果串 | 补 11 槽；检出 9 处误配（PDF 文档图、书扫描件、混杂名图） |
| R23 | 图片规则收紧 | 叶片须含 leaf/blatt 等词、禁 PDF/SVG 原文件、禁 Muscat 混杂名；回溯清误报后重采 | 最终 24/24 果串图、17/24 叶片图，全部 CC 授权并逐图标注 |
| R24 | 结构化数据 | 品种详情页加 JSON-LD DefinedTerm | dist 产物命中 ld+json |
| R25 | 产区↔品种互链 | Atlas 详情页新增「知识库关联品种」反查区 | 波尔多页可直达赤霞珠等档案 |
| R26 | 实验室模板 | 一键填入实验模板（控制/改变变量句式） | 发现页产物含模板按钮 |
| R27 | 工艺步骤锚点 | 流程步骤关键词链接下方技术卡 | 产物检出 8+ #tech-* 锚点 |
| R28 | 无障碍 | 感官条加 role=img + aria-label | grep 命中结构倾向标签 |
| R29 | 周报生成 | collect 新增 weekly-latest.md（近 7 天按源分组） | 文件生成（32 条窗口） |
| R30 | VIVC/公顷探针 | VIVC 表单 CSRF+PJAX 网格无服务端结果行（多次尝试 400/空结果）；OIV 专刊直链返回统一页面壳 | 如实记阻断：一手复核与公顷数需人工浏览器/授权下载，不编造 |

## 第三批迭代（R31–R34，2026-12-16）

| 轮 | 主题 | 动作 | 结果 |
|---|---|---|---|
| R31 | 母条目重音归一 | verify_profiles 增加 normalize_for_match（去重音/标点）并重跑 W1/W3/W4/W5 波次 | W1 由 20→21/24（Pessac 过母锚点）；其余波次无变化，待核名单不变 |
| R32 | 叶片图第四轮 | 德/法/西语定向检索词补采剩余 7 个品种 | 0 新增（Commons 确无可靠授权图）；覆盖维持 17/24，不凑数 |
| R33 | VIVC 一手源探针 | 直连表单(CSRF)+PJAX 网格均无服务端结果行；无头浏览器两次尝试（缓存失效重下未完成）；Wikidata 声明抽查无清晰 VIVC 编号属性且原产国声明有杂音 | 记为阻断：需人工浏览器会话或离线授权数据包，不以二手冒充一手 |
| R34 | 回归上线 | 全量测试 + 类型检查 + 构建 + 链接检查 + Docker 重建 | 56 测试通过；409 页；12099 内链 0 断链；容器 healthy |

## 第四批迭代（R35，2026-12-16）：BetterWine 全目录拆解

| 轮 | 主题 | 动作 | 结果 |
|---|---|---|---|
| R35 | /data/BetterWine 56 文件批量拆解 | 全量盘点（文本提取+扫描件转图识别+长图分段读图）；逐文件处置清单 `docs/qa/betterwine-disposition.json` | 建档：21 家酒庄（Thörle 15款/El Coto 5款/Val des Pins 8款/O:Tu 价格列剔除后10款/阿根廷峰会10家等）、W7 七实体（San Juan/Pedernal/Pantelleria/Saulheim/鲁西荣村庄/Grès/Saint-Drézéry）、6 新品种（Verdejo/Scheurebe/Carricante/Muscat of Alexandria/Graciano/Torrontés Riojano）、8 产区页大师班补丁（Rioja/Ribera/Rueda/阿根廷海拔51条/贺兰山/莱茵黑森/尼亚加拉/美国AVA组群）。排除：价格7、烈酒4、奶酪1、隐私名片1；重复合并3；待OCR扫描件3（翠帝重复件/马尔贝克日讲义/如意顶汇画册）；线索登记：郑州腾安7家德国酒庄名录、寻醴进口商 |
| R35b | 核验与回归 | verify_grapes 全量（36/36 二手锚点过）、verify_profiles W7（2/7 过）、verify_regions 坐标对账 277 实体、补采品种图（果串32/36、叶片26/36；卡利坎特/特浓情 Commons 零结果如实缺） | 67 项测试通过；构建后复核页数/内链/Docker |

## 第五批迭代（R36–R38，2026-12-16）：外部审查整改（导航/搜索/品鉴/CI）

| 轮 | 主题 | 动作 | 结果 |
|---|---|---|---|
| R36 | P0 修复 | 首页 Discovery 卡片由 `/framework/`+「第二阶段」改为 `/discovery/`+「本地版已开放」（AI/云同步仍标规划中）；移动底栏「我的」→「品鉴」并「地图」更名「产区」；搜索结果改 DOM textContent 构建（禁 innerHTML 拼外部标题）、加加载失败+重试、ARIA combobox、文案与索引范围对齐；首页/知识页硬编码「239 实体」改构建时动态计数 | 逐项以源码核对（审查结论属实）；构建 454 页、内链零断链 |
| R37 | CI 管线根因修复 | `load_sample_records` 误吞 `data/raw/` 核验转储（324 条无来源记录指纹全同，325/189）→ 加载器只读 `sample-*.json` 且要求 `source_id` 形状；信号指纹纳入记录自身身份（幂等不变） | dry-run 退出 0（3 条真样本→1 候选、不写状态）；完整性检查未放宽；新增 3 项回归测试，全量 70 通过 |
| R38 | 导航统一 + 品鉴实验室升级 | PC 一级导航统一为 知识/产区/情报/12变量/品鉴/产业合作（Docs/About/我的移页脚，父栏目高亮）；首页新增「你现在想做什么？」四任务入口；TastingLab 增加编辑、删除确认、JSON 导入（变量/日期/必填/去重校验）、v2 信封+旧版兼容、存储不可用告警、按变量筛选、稳定 UUID | 知识/12变量/品鉴三者概念分工入 `docs/ux/navigation-architecture.md`；Atlas 核验区补更新时间/图片授权行 |

## 第六批迭代（R39，2026-12-16）：视觉实测恢复 + 组件化 + 文档补齐

| 轮 | 主题 | 动作 | 结果 |
|---|---|---|---|
| R39a | 无头浏览器恢复 | chrome-headless-shell 159.0.8154.107 手动下载（126MB，补执行位 + LD_LIBRARY_PATH 指 /tmp/chromelibs）；VIVC 探针通道打通：表单提交后结果行与详情页链接正常渲染（R33 阻断解除） | 5 品种一手核验脚本运行中（结果待入库） |
| R39b | 面包屑组件化 | 新增 `Breadcrumbs.astro`（ol/aria-current/aria-hidden 分隔符），替换 8 处内联手写并为 discovery/framework/business/radar 4 页补装，共 12 页接入 | 构建通过；样式统一可维护 |
| R39c | Radar 时间线化 | 首页情报区改按发布日分组的时间线（desc），每日组头标条数与「待核验线索」语义；状态徽章统一 StatusPill（原自造 sun 底样式下线）；详情页同步换 StatusPill | 390/768/1024/1440 实测零溢出 |
| R39d | 导航断点修正 | 顶栏 md→lg（flex-nowrap 防折行）、底栏 md→lg、body padding 同步；768–1024 中屏不再顶底并存 | 36 组合断点 Counter 全对 |
| R39e | 多视口截图 QA | Playwright 9 页 × 4 视口（1440/1024/768/390）：横向溢出 0、控制台错误 0、底栏贴底、搜索键盘交互（`/`+方向键+Escape，「波尔多」6 条五类齐全）、移动端品鉴 tap 达表单、MapLibre swiftshader 渲染正常 | 报告 `docs/ux/mobile-ux.md`；截图 38 张存运行环境临时目录 |
| R39f | 文档补齐 | 新增 `docs/design-system.md`（入口+组件契约+信任分层）、`docs/ux/user-journeys.md`、`docs/ux/mobile-ux.md`、`docs/qa/acceptance-checklist.md`；过期审计文档 01/02/06/10/11/12 加状态更新头（指向现状权威文档，不删历史快照） | 审查 Round 03/04 文档项关闭 |

## 第七批迭代（R40，2026-12-16）：VIVC 一手源核验落地 + SEO 修复

| 轮 | 主题 | 动作 | 结果 |
|---|---|---|---|
| R40a | VIVC 通道打通（R33 阻断解除） | chrome-headless-shell 159 恢复后重写探针：发现 passport 搜索匹配亲本列（需按链接文本精确匹配主名定位）、结果页分页/250 行切换、主名存在变体（CHARDONNAY BLANC/RIESLING WEISS/MERLOT NOIR） | 8 品种检索完成：7 个拿到一手记录，Verdejo 四种检索词（含别名 RULO）均无记录——如实标注不编造 |
| R40b | 一手数据入库 | 7 品种写入 `vivc` 字段（编号/主名/起源国/标记确认亲本/full pedigree/URL/访问日期/名称等价注记）；merlot/pinot-noir/sauvignon-blanc/riesling 的 parents 按 VIVC 记录升级（原「待核」表述替换，保留分歧观点注记）；verification_evidence 追加一手复核行 | 赤霞珠 #1929（品丽珠×长相思✓）、梅洛 #7657（玛德琳黑×品丽珠，新确认）、霞多丽 #2455（Heunisch Weiss=高莱斯×Pinot✓）、雷司令 #10077（一亲本高莱斯确认，Traminer 说未见于 VIVC 保留待核）、黑皮诺 #9279（?×Savagnin Blanc 照录）、长相思 #10790（Savagnin=Traminer×?）、西拉 #11748（Mondeuse Blanche×Dureza✓） |
| R40c | 展示层 | 品种详情页：徽章加「VIVC 一手源 #N」链接；底部新增 VIVC 记录块（起源国/标记亲本/注记，success 语义色边框）；GrapeVariety 接口加 vivc 类型 | 构建产物抽测 merlot/cabernet-sauvignon/verdejo 三页命中 |
| R40d | SEO 修复 | robots.txt 改动态路由（Sitemap 指令随 site+base 生成，删除静态副本）；og:image（授权 Commons hero，CC BY-SA 4.0）+ twitter summary_large_image | 生产参数构建实测 Sitemap: https://zhubao315.github.io/uWine/sitemap-index.xml；线上 sitemap 453 URL 域名正确 |

## 第八批迭代（R41，2026-12-16）：郑州腾安德国酒庄拆解入库

| 轮 | 主题 | 动作 | 结果 |
|---|---|---|---|
| R41a | 来源登记 | `registry.yaml` 新增 `src-user-docs`（commercial_service / C 级 / restricted / manual）：用户提供的进口商与品牌资料统一登记为「线索级」，衍生档案一律 pending，官方源复核前不得标验证 | validate 通过（14 sources） |
| R41b | 内容拆解 | `scripts/build_tengan_wineries.py` 从郑州腾安《葡萄酒产品介绍》（2025-03）拆出 7 家德国酒庄：爱丁格（莱茵黑森·伯希姆）、云堡（红坡）、奥根米勒（普法尔茨·福斯特五大顶级园）、巴尔道夫（弗兰肯·介壳灰岩）、霍恩王储（符腾堡·Verrenberger+H.A.D.E.S.）、卡尔海德（生物动力）、荣格（莱茵高·四园雷司令）；39 款酒建档（含理化残糖/总酸、适饮温度、配餐、自述奖项） | `wineries-germany-tengan.json` 生成；家族史/公顷数/奖项全部标注「自述」，verification_status=pending |
| R41c | 坐标纪律 | 质心一律复用已验证产区质心（wikidata 派生）做区域级 manual-approx，标注「城镇据源文档，待 geocode」；不凭记忆编造城镇坐标；schematic_extent 由 `add_schematic_polygons.py` 确定性生成并标非官方边界 | test_regions 全过（278 实体） |
| R41d | 展示层 | 酒款区块出处注释改可配置（`wines_source`，腾安页显示郑州腾安口径而非默认 2022 wine dinner）；新增「理化（资料方口径）」与「奖项（资料方自述）」两行渲染 | thorle 页保留原注记、erbeldinger 页正确显示新出处 |
| R41e | 验证 | unittest 70/70 · astro check 0 errors · 构建 461 页（+7 酒庄页）· 内链 15,177 零断链 · 渲染抽测三页命中 | 全部绿 |

## 第九批迭代（R42，2026-12-16）：性能优化 + 10 轮验证

| 轮 | 主题 | 动作 | 结果 |
|---|---|---|---|
| R42a | CI 类型修复 | `wines_source`/`specs`/`awards` 加入 Winery attributes 接口 | astro check 0 errors，CI 全绿 |
| R42b | Atlas 性能 | 地图组件 props 裁剪：只传 centroid/name/grapes/climate，剥离 terroir 全文/wines/gallery/schematic_extent | HTML 1.33MB→848KB（-36%），props 799KB→315KB（-61%） |
| R42c | Grapes 性能 | GrapeExplorer props 裁剪：只传 13 个显示字段 + regions 仅 id | HTML 879KB→166KB（-81%），props 800KB→87KB（-89%） |
| R42d | 10 轮验证 | 页面可达性 18/18 · 搜索索引 445 条目含新酒庄 · ARIA combobox/listbox 完整 · Discovery 导入导出/本地存储提示齐全 · Radar S1–S4 分级+时间线 · Atlas 核验分层（坐标/档案/示意范围分离）· SEO robots/sitemap/og:image/canonical · Docker v0.0.2 同步 · 70 tests + validate + dry-run + build + 15,177 内链全过 | 三条工作流 `e55b8ed` 全绿 |

## 第十批迭代（R44，2026-12-16）：Atlas 页面拆分优化

| 轮 | 主题 | 动作 | 结果 |
|---|---|---|---|
| R44a | 方案设计 | 分析 907KB 单体页面结构，设计分层拆分方案（主页面 + 26 国家页面） | 方案文档完成 |
| R44b | 页面拆分 | 创建 `/atlas/country/[id].astro` 动态路由，精简主页面至国家概览 | 26 个国家页面生成，avg 30KB |
| R44c | 地图优化 | Island props 从 307KB（全量数据）裁剪至 8KB（仅国家坐标） | Props 减少 97.4% |
| R44d | 10 轮验证 | 页面大小/结构/SEO/内链/构建/性能全面测试 | **15/15 检查项全部通过** |

**核心成果**：
- 主页面：**907KB → 46KB（-94.9%）** ✅ 超额完成 <200KB 目标
- Island props：**307KB → 8KB（-97.4%）** ✅ 超额完成 <50KB 目标
- 国家页面：26 页，avg 30KB ✅ 达标 <100KB 目标
- SEO 层级：单层扁平 → 3 层结构（国家→产区→详情）✅ 改善
- 内链检查：18,667 链接，0 断链 ✅

**技术决策**：
- ❌ 不采用 SQLite WASM（+200KB 体积、复杂度高、不适合静态站）
- ✅ 采用 Astro 动态路由 + JSON 预生成（零依赖、构建时优化、SEO 友好）

详见 `docs/architecture/atlas-optimization-final-report.md`。

## 遗留（不掩盖）

- 叶片图仍缺 7 个品种（chenin-blanc/gewurztraminer/albarino/assyrtiko/nerello-mascalese/mencia/pinot-gris）——详情页只显示已有槽位，不凑数；pinot-gris 曾误配泛葡萄叶图已剔除。
- 品种文字档案：36 品种中 7 个已完成 VIVC 一手复核（R40，含标记确认亲本）；其余 29 个仍为二级来源交叉核验（维基），OIV 描述符一手复核未完成，页内已标「待官方复核（升级路径）」。Verdejo 在 VIVC 查无记录（四种检索词），需其他权威源。
- 28 个小产区档案仍待官方源补核（见 data/raw/profile-verification.json 的 pending 名单）。
- 种植公顷数未入库：需 OIV/Kym Anderson 授权数据逐项接入，地图目前只做产区分布不做面积热力（避免编数）。
- BetterWine 三套扫描件（翠帝重复件/马尔贝克日讲义 61 页/如意顶汇画册）OCR 阻断：源目录 `/data/BetterWine/` 已不在本机（2026-12-16 核实），仅存文本抽取件；如原件重新提供可继续拆解。郑州腾安 7 家德国酒庄已于 R41 从文本件入库（不再属遗留线索）。
