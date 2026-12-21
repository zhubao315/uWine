# uWine 设计系统入口（Design System Index）

> 本文是设计系统的**唯一入口与组件契约层**。色彩/字体 Token 的权威定义在 `docs/brand/design-tokens.md`（单一 home，本文不重复），本文只收录：组件清单与使用契约、内容信任分层规则、验收方式。
> 更新：2026-12-16（R39）。

## 1. Token（权威 → `docs/brand/design-tokens.md`）

- 色彩：ivory/parchment 底，vine/vine-dark 品牌，sun 强调，ink 正文；语义色 success/danger 与品牌填充分离。
- 字体：display = Fraunces + Noto Serif SC（自托管子集）；sans = Inter + Noto Sans SC。
- 硬规则：vine 仅大字/图形；小字一律 vine-dark；sun/coral 不大面积铺底。

## 2. 组件契约（`apps/site/src/components/`）

| 组件 | 契约 | 状态 |
|---|---|---|
| `BaseLayout.astro` | 唯一布局壳：Header（PC 主导航 ≥lg）、Footer（含 Docs/About/我的次级入口）、MobileNav（<lg 底栏）、body `pb-16 lg:pb-0` 防底栏遮挡 | ✅ R39 断点修正 |
| `Breadcrumbs.astro`（R39 新增） | `<ol>` + `aria-label="面包屑"`；末项 `aria-current="page"` 非链接；分隔符 `›` 带 `aria-hidden`。所有二级以上页面必须使用，禁止再内联手写 | ✅ 12 页接入 |
| `StatusPill.astro` | 状态徽章唯一来源：verified/pending/disputed/retracted + tier（S1–S4）。**任何页面不得自造状态样式**；Radar 列表与详情页已统一 | ✅ |
| `SiteSearch.astro` | 外部文本只经 DOM `textContent` 构建（禁 innerHTML）；ARIA combobox/listbox；加载失败显式错误 + 重试 | ✅ R36 |
| `MobileNav.astro` | 5 项：首页/情报/产区/知识/品鉴；active 态；安全区 padding；fixed 底栏 | ✅ R36/R39 |
| `TastingLab.tsx` | 本地存储唯一写入口；存储不可用必须显式告警；导入全校验；导出 v3 信封兼容 v1/v2；结构化品鉴（视觉/香气/口感/余味）未填标「未填」不推断；偏好画像低于 5 条拒绝生成 | ✅ R29 |
| `AtlasMap.tsx` / `VariableExplorer.tsx` / `GrapeExplorer.tsx` | React 岛；色值只允许引用 Token（已收编，grep 无硬编码旧色） | ✅ |
| SiteHeader/SiteFooter 拆分、RegionCard 等卡片组件化 | 未建 —— 排期债务，见 `docs/brand/design-tokens.md` §5 | ⏳ |

## 3. 内容信任分层（全站统一语言）

任何「事实性内容」必须能归入以下一层之一，且 UI 用同一套徽章表达：

| 层 | 含义 | UI 表达 |
|---|---|---|
| 已核验事实（verified） | 经一手/权威二级来源核对 | StatusPill `verified`（success 绿） |
| 待核验（pending / S1 线索） | 采集所得未复核，含全部 Radar 资讯 | StatusPill `pending` + tier（sun 琥珀） |
| 有争议（disputed）/ 已撤回（retracted） | 来源冲突或撤回 | danger 红 / ink 灰 |
| 合成样例（synthetic） | 演示数据，**不入搜索索引、不冒充事实** | SignalCard sun 徽标「样例」 |
| 示意几何（schematic） | Atlas 多边形为示意图，非官方边界 | 详情页核验区块明示 |

规则：奖项≠需求、评分≠价格；个人品鉴记录不包装为客观评分；未实现功能（云同步、账户、模型对话、酒标自动识别）只标「规划中/未配置」。

## 4. 导航契约（权威 → `docs/ux/navigation-architecture.md`）

PC 一级：知识 / 产区 / 情报 / 12 变量 / 品鉴 / 产业合作。计数一律构建时动态生成，禁止硬编码。

## 5. 验收方式

- 自动：`astro check` 0 错误 · `check_links.py` 零断链 · unittest 全绿 · dry-run 退出 0。
- 视觉：Playwright 多视口（1440/1024/768/390）截图 + 横向溢出检测 + 控制台零错误（脚本与报告见 `docs/qa/acceptance-checklist.md` §视觉回归）。
