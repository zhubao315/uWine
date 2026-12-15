# 视觉回归报告（2026-12-15 · Round 04 第一批验收）

> 方法：本地构建产物（`apps/site/dist`，129 页）经 Playwright 缓存的 Chromium headless shell 实拍；截图原件见 `docs/brand/regression-2026-12-15/`。
> 环境注：headless shell 缺 `libgbm/libasound/libdrm` 系统库，本轮以 `dnf download` 取 openEuler 24.03 RPM 解包至临时目录 + `LD_LIBRARY_PATH` 解决（无 sudo），未改系统包状态。复现：`dnf download mesa-libgbm alsa-lib libdrm` → `rpm2cpio | cpio -idmv` 解包 → headless shell `--screenshot --window-size --virtual-time-budget=9000`。
> 视口：桌面 1440×1100（首页/Radar/Atlas/Framework）、移动 390×844（首页/Radar）。本报告关闭 `design-tokens.md` §4 的「截图未做」缺口。

## 通过项（截图实证）

| 项 | 证据 |
|---|---|
| Header BrandMark + 字标 | 4 页截图左上均见 u+Sunrise 标与 `uWine` 并排渲染，预览条已切 vine-dark 底 |
| Hero（首页） | ink 底 + sun 眉题 + sun CTA（墨字）对比可读；四层卡片 sun 边框、编号 vine-dark |
| StatusPill 语义色 | S1=tier vine-dark 底、待核验=sun 底墨字，与品牌填充可区分 |
| SignalCard | 角色标签 vine-dark；风险提示 danger/10 粉底红字；样例徽标 sun/30，均可读 |
| Framework（别名页） | 选中卡 vine-dark 底、全局 sun 边框渲染正常，证明别名过渡对未迁移页视觉一致 |
| 移动端 390 | 首页/Radar 无页面级横向溢出；Header 导航两行折行可读；Hero 按钮折行正常 |
| Atlas 地图 | 瓦片、国家标签、分级切换控件正常渲染（数据已扩至 114 个产区/法定产区，并行会话增量） |

## 发现（转 Round 05/06 债务，不阻塞本批）

| # | 发现 | 定位 | 处置轮次 |
|---|---|---|---|
| R1 | 地图仍用旧酒红硬编码：示意色块填充/边线 `#722F37`、弹窗链接 ×2 同色，标签胶囊呈酒红色，与 Sunny 体系冲突 | `AtlasMap.tsx` 共 4 处 `#722F37`（另有标签 paint 待全量排查） | Round 05：收编为 vine/sky 映射表（色块 vine 32% 透明、边线 vine-dark、链接 vine-dark） |
| R2 | Radar 分级表 `min-w-[640px]` 在移动端为盒内横滚，S3 行长文需横滑才读全（页面本身无溢出） | `radar/index.astro` 表格 | Round 06：移动端转卡片或分行定义列表 |
| R3 | Atlas 地图右下归因文本贴边被裁（截图右侧「MapLibre」信息钮处文字截断） | MapLibre attribution 配置 | Round 05 顺带修复（`attributionControl` 样式/位置） |
| R4 | 【更正审计 F6】Framework 页 React 岛屿客户端渲染时有显式「出处：12变量统一规范.md（状态：sourced）」；F6 的「无来源字样」仅为静态 HTML 口径（无 JS 时不可见），非用户可见缺失 | `VariableExplorer.tsx` 渲染 | 无需修复；SEO/无 JS 场景另行评估 |
| R5 | 移动端无底部导航（现为顶栏折行导航代用）；首页无摄影主视觉（Hero 为纯色块） | 全局/首页 | Round 06 移动批 + Round 05 首页摄影位（须授权图源，见视觉方案 §6） |

## 结论

Round 04 第一批（Token/换标/首页+Radar 样板）**视觉验收通过**，条件为 R1–R3 列入 Round 05 首批。线上站点仍为旧构建（部署不在本轮），本次截图对象为本地 dist。
