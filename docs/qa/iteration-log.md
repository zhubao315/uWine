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

## 遗留（不掩盖）

- 叶片图仍缺 7 个品种（chenin-blanc/gewurztraminer/albarino/assyrtiko/nerello-mascalese/mencia/pinot-gris）——详情页只显示已有槽位，不凑数；pinot-gris 曾误配泛葡萄叶图已剔除。
- 品种文字档案为二级来源交叉核验（维基），OIV/VIVC 一手复核未完成，页内已标「待官方复核（升级路径）」。
- 28 个小产区档案仍待官方源补核（见 data/raw/profile-verification.json 的 pending 名单）。
- 种植公顷数未入库：需 OIV/Kym Anderson 授权数据逐项接入，地图目前只做产区分布不做面积热力（避免编数）。
