# 02 · 全站页面清单与 Sitemap

> 审计日期：2026-12-15 · 来源：`apps/site/dist` 实际构建产物 + 源码路由（已验证）

> **状态更新（2026-12-16 · R39）** 以下为 12-15 时点快照，现状以右侧链接为准。
> 页面清单已过时：现站 454 页（双基路径构建），新增 /discovery/、/radar/history/、/radar/news/[id]/ 等；导航 IA 以 `docs/ux/navigation-architecture.md` 为准，本文仅作 12-15 时点快照。

## 当前页面清单（9 页，构建产物实测）

| URL | 页面 | 目标用户 | 核心功能 | 完整性 |
|---|---|---|---|---|
| `/` | 首页 | 全部 | 定位、四层架构、最新信号、三方价值、框架入口 | ✅ 完整 |
| `/radar/` | Wine Radar | 全部 | S1–S4 分级表、信号卡（来源/证据/置信度/三视角） | ⚠️ 内容为样例信号 2 条 |
| `/atlas/` | Wine Atlas | 全部 | MapLibre 地图 + 9 条样板实体表 | ⚠️ 实体均为 pending 样板 |
| `/knowledge/` | Wine Knowledge | 爱好者 | 12 本实操手册模块（与变量页互链） | ✅ 结构完整，内容为模块索引 |
| `/framework/` | 12 变量框架 | 全部 | 可筛选变量浏览器（React Island）、概念宪法、术语锁 | ✅ 完整（本次最强页面） |
| `/business/` | Business | 商家/酒庄 | 合作方式、测试价格表（标注假设） | ⚠️ 无线索表单 |
| `/docs/` | 开发者文档 | 贡献者 | 文档索引与命令 | ✅ 索引页（正文在仓库 docs/） |
| `/about/` | 关于 | 全部 | 出处、原则、命名/IP 提醒、责任饮酒 | ✅ 完整 |
| `/404.html` | 404 | 全部 | 返回首页/Radar | ✅ 完整 |

内链：159 条内部链接检查无断链（`scripts/check_links.py`，2026-12-15 复跑通过）。

## 当前 Sitemap

由 `@astrojs/sitemap` 生成 `sitemap-index.xml` / `sitemap-0.xml`，但 URL 为占位域名
`https://uwine.example/...`（无真实域名环境变量）。**正式域名确定前 sitemap/canonical 不可直接提交搜索引擎。**

## 检查项结果

| 项 | 结果 | 证据 |
|---|---|---|
| 顶部导航 | ✅ 7 项 + 页脚复列 | BaseLayout |
| 二级导航 | ❌ 无 | — |
| 搜索/筛选 | ⚠️ 仅框架页有变量筛选；全站无搜索 | grep 无 form/search |
| 详情页（产区/酒庄/酒款） | ❌ 无，Atlas 为表格+地图弹窗 | dist 无详情路由 |
| 面包屑 | ❌ 无 | grep 无 breadcrumb |
| 移动端导航 | ⚠️ 导航换行平铺，无汉堡菜单；viewport 已设 | 代码审查（视觉未截图验证） |
| 404 | ✅ | — |
| 联系方式 | ❌ 无表单，仅文案提示经 GitHub Issues | business 页 |

## 目标 Sitemap（建议，下一阶段）

```
/  /radar/  /radar/[signalId]/
/atlas/  /regions/[id]/  /grapes/[id]/  /wineries/[id]/  /wines/[id]/（样板量级再上线）
/knowledge/  /framework/（含 #v-* 锚点）  /pairing/（中国餐桌，内容就绪后）
/business/  /docs/  /about/
```

原则：先有真实实体内容再上详情页，不用空壳凑完整度。导航建议增"产区"实体入口（Atlas 已有数据，现仅地图+表）。
