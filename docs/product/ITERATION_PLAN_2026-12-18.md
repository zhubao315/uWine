# uWine 20 轮内容与用户体验迭代计划（2026-12-18 启动）

> 契约继承：每轮 = 实现 + 测试 + 构建 + 链接检查 + 文档 + 验收报告 + 提交/推送/部署 + 真实验证。
> 纪律不变：不虚构事实；证据分级；性能结论须真实浏览器实测；公开内容仅公共知识。
> 进度以本文档「进度日志」为准——跨会话续作时从第一个未勾选项继续。

## 轮次计划（C=内容 U=体验）

| # | 类型 | 范围 | 验收标准 | 状态 |
|---|------|------|----------|------|
| R1 | U·修复 | Radar 两个 broken 项核实与修复（news-archive-page / pages-deployment-trigger），feature-status.yaml 与现实对齐 | 无未解释的 broken；yaml 更新；线上抽查通过 | ☑ `018dcfb` |
| R2 | C | 葡萄批次 3：旧世界单点品种（aglianico、dolcetto、primitivo、negroamaro、vermentino、monastrell、silvaner、savagnin、poulsard 等） | Wikipedia 锚点 + VIVC 交叉；未解析数下降；测试通过 | ☑ primitivo/monastrell 转同义词（Zinfandel/Mourvèdre 实体）；savagnin/poulsard 移批次 4；52→34 |
| R3 | C | 葡萄批次 4：新世界/其他（zinfandel、pinotage、tannat、bonarda、vidiano、furmint、hárslevelű、rkatsiteli、saperavi、airén、alfrocheiro、castelão、baga、maria gomes、muscat ottonel） | 同 R2；歧义名（裸 trebbiano/malmsey）跳过并披露 | ☑ |
| R4 | U | GrapeExplorer 能力审计 + 增强（颜色/产区筛选或搜索，视现状定） | 交互可用；测试；线上验证 | ☑ `4c95e53` |
| R5 | U | 站内搜索覆盖审计 + 改进（品种/产区/法定产区/文库/雷达是否全索引） | 覆盖率实测报告；缺口修复 | ☑ `0528b95` |
| R6 | C | 食物配餐深度：引擎化学配对已存在——审计种子配对数据覆盖，仅在来源支持处扩展 | 配对数据有出处；导出一致；测试 | ☑ `a4dad45` |
| R7 | U | 品种页交叉链接质量：同族/同色相关品种、typical_regions 渲染、产区页→品种回链 | 渲染抽查；缺口修复 | ☑ `7d4f780` |
| R8 | C | 产区/法定产区深度字段：「待核」土壤/气候在 Wikipedia 锚点处回填（限被引用最多的头部产区） | 每字段有出处；测试 | ☑ `4761074` |
| R9 | U | 无障碍专项：对比度（WCAG AA）、键盘导航、交互组件 aria（GrapeExplorer/SommelierApp/AtlasMap） | 审计清单 + 修复；复测 | ☑ `bb2132e` |
| R10 | U·性能 | 真实浏览器 CDP 实测关键页（首页/品种索引/Atlas/侍酒师），PERFORMANCE_REPORT.md 更新 | 实测数据入档；回归则优化 | ☑ `b0b961b` |
| R11 | C | 侍酒/储存指引：仅收录已核验文本中的侍酒陈述（如 Terrano 15–16°C），系统化提取 | 无虚构；每条有出处 | ☑ `4ae46ee` |
| R12 | U | 侍酒师推荐可解释性 UX（推荐理由展示、偏好编辑流、空状态） | 流程实测；测试 | ☑ `7081c30` |
| R13 | C | 知识文章深度审计：history/viticulture/winemaking 页现状 + 授权素材扩充 | 内容盘点入档；扩充有出处 | ☑ `4bb3327` |
| R14 | U | 移动端体验收尾（mobile-experience in-progress → completed 或如实降级） | 视口模拟实测；导航/地图可用 | ☑ `9cce739` |
| R15 | C | 文库车道扩充：源库存中剩余可发布素材（版权规则内）盘点 + 新条目 | schema 校验；权利状态明确 | ☑ `c719a11` |
| R16 | U·SEO | JSON-LD（仅真实实体）、meta/OG 完善、sitemap 核查 | 结构化数据抽查；无虚构实体类型 | ☑ 审计通过·无需修改 |
| R17 | C | 品鉴术语表扩展（tasting-terminology 模块现状 + 有出处扩充） | 术语有出处；测试 | ☑ `9c113bf` |
| R18 | U | 404/空状态 + 面包屑一致性审计 | 抽查清单；修复 | ☑ `741547d` |
| R19 | C | Radar 实体链接收尾（entity-linking in-progress）：雷达条目→图谱实体的有出处链接 | 链接可解析；测试 | ☑ `25732f6` |
| R20 | 终局 | 全量 QA：feature-status 成熟度更新、最终验收报告、全站冒烟 | 全链路绿；报告入档 | ☑ 终局 QA |

## 进度日志

- 2026-12-18：计划建立。前置完成：签名葡萄批次 1（`90948da`+`5d724d9`）、批次 2（`b31bcf6`）——≥2x 缺口已清零，剩余 52 个未解析名称全部为 1x 单点或歧义项。
- 2026-12-18：R1 完成（`018dcfb`）——两个 radar broken 状态核实关账（均早已修复，yaml 陈旧），pin 测试改为「resolved + 证据」断言。
- 2026-12-18：R2 完成——批次 3 共 14 品种入档（`grapes-batch3.json`）；primitivo→Zinfandel、monastrell→Mourvèdre 经 DNA/条目首句确认为同物异名，转同义词解析而非新增实体；未解析 52→34；333 测试通过、723 页、28,878 链接 0 断链。验收详见 `docs/audit/ITERATION_LOG_2026-12.md`。
- 2026-12-18：R3 完成（`6592186`+`c059787`）——批次 4 共 26 品种入档（`grapes-batch4.json`），未解析 34→8（剩余全部为有文档的歧义/总称名：muscat、trebbiano、bonarda、lambrusco、melnik、muscadelle、torrontés、malmsey）；baga 不主张 TN 同一性、boal/melon-bourgogne vivc null 披露、kerner/pinotage/muscat-ottonel 双源一致；347 测试通过、749 页、29,970 链接 0 断链；CI/Link check/Pages deploy 全绿，线上抽查 200。验收详见 `docs/audit/ITERATION_LOG_2026-12.md`。
- 2026-12-18：R4 完成（`4c95e53`）——GrapeExplorer 审计发现 pink 缺失/徽章误标/无产区筛选/搜索覆盖不足四项缺口并全部修复；线上实测 pink 3/108、汝拉 2/108、乌拉圭 origin 搜索 1/108 通过。
- 2026-12-18：R5 完成（`0528b95`）——搜索索引 661 条目 URL 全解析；品种 hay 扩展 origin/aroma/产区名、产区 hay 扩展 styles/terroir；线上实测「乌拉圭→丹娜」「石灰岩→汝拉等 6 产区」「黑醋栗→黑少女」通过。
- 2026-12-18：R6 完成（`a4dad45`）——配对覆盖审计 36/108；Wikipedia 锚定扩展 7 品种（aglianico/dolcetto/verdicchio/cortese/silvaner/piquepoul-blanc/posip）→ 43/108；+9 测试；线上 7/7 验证通过。
- 2026-12-18：R7 完成（`7d4f780`）——全量链接图审计密度健康；发现并修复 6 个孤岛酒庄页（国家页新增酒庄节）；重扫孤岛 0，线上 6/6 验证通过。
- 2026-12-18：R8 完成（`4761074`）——品种页新增「同产区品种」计算导航（83/108 覆盖，零合成）；typical_regions 渲染与产区回链审计确认已存在；线上验证通过。
- 2026-12-18：R9 完成（`bb2132e`）——4 个头部法定产区风土回填（Wikipedia 锚定，Barolo 土壤诚实待核）；+8 测试；线上 4/4 验证通过。
- 2026-12-18：R10 完成（`b0b961b`）——无障碍审计：对比度全令牌 AA 通过、键盘导航完整；修复 14 个图示 alt 缺口；+9 测试；线上验证通过。
- 2026-12-18：R11 完成（`4ae46ee`）——线上 CDP 复测 6 页无回归（Atlas -293 KB）；报告 §4 更新。
- 2026-12-18：R12 完成（`9e3c4e6`）——穷尽扫描仅 2 条侍酒温度来源（posip 14℃/terrano 15–16℃），全部锚定回填；+6 测试；覆盖率 38/108。
- 2026-12-18：R13 完成（`7081c30`）——推荐可解释性审计；修复静默重排缺口（submittedPrefs 快照 + role=status 实时提示）；+13 测试；线上 3/3 验证。
- 2026-12-18：R13 完成（`4bb3327`）——知识深度审计（VT/WM 24 篇零薄文、历史 17 条分级事件）；文库新增里奥哈教育计划结构摘要（版权合规）；线上 5/5 验证。
- 2026-12-18：R14 完成（`9cce739`）——移动端视口模拟实测全通过；feature-status mobile-experience → completed。
- 2026-12-18：R15 完成（`c719a11`）——文库扩充至 15 项（卢埃达/杜埃罗河岸 + 加州 AVA 索引）；版权合规评估完成。
- 2026-12-18：R16 完成——SEO/JSON-LD 审计全站通过（零禁止类型、100% canonical/description、752 URL sitemap）。
- 2026-12-18：R17 完成（`9c113bf`）——品鉴术语表 20 → 36 条，框架字段全覆盖，新增 5 项测试。
- 2026-12-18：R18 完成（`741547d`）——面包屑 748 页一致性修复（全部以首页起始），空状态审计完备，新增 7 项测试。
- 2026-12-18：R19 完成（`25732f6`）——雷达 country 实体链接补全，36 实体 ID 全解析，新增 6 项测试。
- 2026-12-18：R20 完成——终局 QA：feature-status 更新（entity-linking/breadcrumbs → completed）、最终验收报告入档、全站冒烟 18/18 通过。**20 轮迭代全部完成。**
