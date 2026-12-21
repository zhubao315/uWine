# uWine 二十轮优化 · 最终验收报告（FINAL ACCEPTANCE）

**日期**：2026-12-21 · **范围**：R22–R41（计划文件 `docs/audit/ITERATION_PLAN_2026-12-20.md`）
**仓库**：`zhubao315/uWine` · **分支**：`main` · **部署**：GitHub Pages `/uWine/`
**结论**：20 轮全部完成；全量回归通过。所有「规划中」能力保持明确标注，未伪装为已交付。

## 1. 轮次与提交

| 轮次 | 专项 | 提交 | 结果 |
|---|---|---|---|
| R22 | 01 导航与 IA | `8ad15ec` | ✅ |
| R23 | 09+02 视觉令牌与首页 | `8270849` | ✅ |
| R24 | 03 知识体系 | `e6b06c1` | ✅ |
| R25 | 05 Radar 质量治理 | `e6a698d` | ✅ |
| R26 | 05/06/07 内容深度 | `a057987` | ✅ |
| R27 | 04/06 Atlas 档案 | `ca44216` | ✅ |
| R28 | 07 AI 侍酒师 | `d5fdd7b` | ✅ |
| R29 | 08 品鉴实验室 | `7df392d` | ✅ |
| R30 | 11 布局/SEO | `7038bd6` | ✅ |
| R31 | 09 搜索与跨模块关联 | `d8a3dcd` | ✅ |
| R32 | 05/06 交叉关系 | `9dc7fcf` | ✅ |
| R33 | 08 术语与品鉴词表 | `7cb522f` | ✅ |
| R34 | 02 Radar 页面体验 | `d42e714` | ✅ |
| R35 | 07 性能与 JS 预算 | `4d509d7` | ✅ |
| R36 | 12 数据治理 | `854752a` | ✅ |
| R37 | 10 仓库工程 | `f5851aa` | ✅ |
| R38 | 10 CI/CD 与安全 | `4baaf45` | ✅ |
| R39 | 13 商业产品 | `577868c` | ✅ |
| R40 | 11 内容发现 | `1b8aa2c` | ✅ |
| R41 | 总控验收 | 本轮报告提交 | ✅ |

每轮的详细目标、修改文件、测试与遗留问题见 `docs/audit/ITERATION_LOG_2026-12.md`。

## 2. 最终回归结果（2026-12-21）

| 检查 | 命令 | 结果 |
|---|---|---|
| 数据与治理校验 | `python3 -m pipelines.cli validate` | OK（14 来源、样例 Schema、12 变量、种子实体） |
| Python 测试 | `python3 -m unittest discover -s tests` | **698 / 698 OK** |
| 站点 Node 测试 | `cd apps/site && npm test` | **121 / 121 OK** |
| 类型检查 | `npx astro check` | **0 errors · 0 warnings**（12 hints） |
| 生产构建 | `SITE_BASE=/uWine SITE_URL=https://zhubao315.github.io npm run build` | **569 页** |
| 内链检查 | `python3 scripts/check_links.py apps/site/dist` | **28,683 条 · 0 断链** |
| JS/CSS 预算 | `python3 scripts/js_budget.py --dist apps/site/dist --check` | JS **1466.7 KB** · CSS **37.1 KB**（预算内） |
| 文档一致性 | `python3 scripts/docs_check.py --dist apps/site/dist --check` | 链接 0 断 · 状态块最新 |
| 数据治理 | `python3 scripts/governance_check.py --check` | 13 Schema · 14 来源 · 51 功能 · 分层通过 |
| 关系图谱 | `python3 pipelines/relation_report.py --check` | 416 条关系 · 0 悬空 |
| 品种覆盖 | `python3 pipelines/grape_coverage.py --check` | 报告最新 |
| Radar 质量 | `python3 -m pipelines.cli radar-quality --check` | 通过（37 条 · 4 活跃来源 · 实体覆盖 59.5%） |
| 密钥扫描 | `python3 scripts/security_scan.py --check` | 607 个文件 · 0 命中 |
| 功能矩阵生成物 | `python3 scripts/generate_feature_status.py --check` | 最新 |
| 浏览器全站冒烟 | Playwright 明/暗 × 1440/390 × 14 个页面 | **280 / 280 通过**（加载、h1、canonical、无横向溢出、无 JS 错误） |

## 3. 关键数据（构建时真实计数）

- 静态页面 **569** · 搜索索引 **564** 条 · 内链 **28,683** 条
- 葡萄品种 **108** · 产区/法定产区/国家 **280** · 酒庄 **59** · Atlas 实体 **339**
- 知识文章 **24** · 资料库 **16** · 术语 **51** · 侍酒师候选 **247**（108 品种 + 139 产区）
- 功能矩阵 **8 模块 / 51 项功能 / 44 项 verified** · 关系边 **416**
- Schema 登记 **13** · 来源登记 **14**

## 4. 验收矩阵（按专项提示词）

| 专项 | 对应轮次 | 主要证据 |
|---|---|---|
| 01 导航与 IA | R22 | 任务型六入口导航、移动底栏、`tests/test_navigation.py`、全站 0 断链 |
| 02 视觉与移动端 | R23/R34 | 品牌令牌明暗双套、AA 对比度单测、Radar 岛移动端/键盘测试 |
| 03 知识体系 | R24/R40 | 10 知识域地图、内容标准、主题集群与文章内链 |
| 04 产区与 Atlas | R27 | 339 实体七字段档案、缺口语义、地图回退 |
| 05 Radar 与情报 | R25/R34 | 质量引擎、去重/日期/摘要门、可筛选浏览器、关系报告中的情报实体 |
| 06 品种/风土/酿造 | R26 | 覆盖率单一事实源、来源未载即缺口、不推测结构等级 |
| 07 AI 侍酒师 | R28 | 六大能力分层、推荐解释四字段、置信度公式与披露、45 项 Python + 11 项 Node 测试 |
| 08 品鉴与术语 | R29/R33 | 结构化四段、v3/v2/v1 兼容、报告、样本护栏、51 条中英术语与注释联动 |
| 09 搜索与关联 | R31/R32 | 变音符号无关匹配、多词排序、空状态真实建议、跨模块相关实体、关系报告 |
| 10 仓库与商业 | R37/R39 | 双语 README 状态块、CHANGELOG/ROADMAP/CONTRIBUTING、商业路线图与功能矩阵 |
| 11 布局/SEO/内链 | R30/R40 | canonical 与 Sitemap 一一对应、OG/Twitter、Article/BreadcrumbList/DefinedTerm JSON-LD、robots、`?q=` 真深链、404 noindex |
| 12 数据治理 | R36/R38 | Schema 登记与字典、来源许可审计、事实-推断分层、密钥扫描、依赖审计 |
| 13 商业产品 | R39 | 未验证定价假设、免费/付费边界、阶段门槛、站内真实功能矩阵 |
| 17 工程加固/性能 | R35/R38 | 体积预算与按需加载规则、CI 权限/超时/并发、Dependabot |

## 5. 与计划基线的差异（如实说明）

计划文件记录 R1–R21 基线为「807 页、697 搜索条目、410 Python 测试、10 站内测试」。当前为「569 页、564 搜索条目、698 Python 测试、121 站内测试」。

- 页面与搜索条目数是**数据驱动**的：情报条目按 7 天窗口清理，R21 快照的 `data/intelligence/daily/` 含 198 个唯一条目，目前为 52 个；页面源文件数量未减少（27 个，与 R21 相同），也没有删除任何路由。
- 测试数增加来自二十轮新增的契约、行为与回归测试。
- 不把「页面数变少」包装成优化成果；当前 569 页全部通过内链与浏览器检查。

## 6. 已知限制与未交付项（不隐藏）

- **AI 模型对话、酒标 OCR/视觉识别、云同步、账户体系、在线支付**：无后端/模型 API，保持「规划中/未配置」，UI 不模拟对话或识别结果。
- **OIV 面积/产量数据**：官方来源不可抓取，未编造，Atlas 中以缺口显示。
- **商标 clearance**（CN/EU/US，类别 9/35/41/42，及 33）：需人工检索，尚未完成；uWine 仍是工作名。
- **真实设备/读屏软件 QA**：本环境没有 iOS/Android 真机与读屏软件，只做了 Playwright 视口与结构检查。
- **依赖漏洞**：npm 传递依赖仍有 1 critical（构建期 Astro/zod 链），修复需跨大版本升级；已记录在 `docs/security/DEPENDENCY_AUDIT.md` 并由 Dependabot 跟踪。未执行 `pip-audit`。
- **商业化**：所有价格均为未验证假设，无收入、无用户数据；Phase 0 访谈尚无公开结论。
- **成熟度分数**：功能矩阵中的 maturity 是团队内部自评，不是市场验证。
- **robots.txt**：GitHub Pages 项目站点只能提供 `/uWine/robots.txt`，爬虫通常读取域名根；Sitemap 应同时通过 Search Console 提交。

## 7. 诚实声明

二十轮中未编造酒款、价格、评分、奖项、酒庄历史或专家品鉴结论；缺失数据一律标注缺口；未交付能力只写「规划中」；所有「已核验」状态都带来源或明确的验证口径。个人品鉴记录仅代表个人感知，不构成客观品质结论。
