# uWine 设计系统 Token 与组件规范

> **当前版本（R23 · 2026-12-20 · V1.0）**：品牌色板已切换为 **Forest `#243C32` · Warm Cream `#F4F0E7` · Terracotta `#A85C48` · Champagne Gold `#B69B64` · Slate `#303B49`**。
> Token 以 CSS 变量 RGB 三元组声明（`apps/site/src/styles/global.css` 的 `:root` 与 `@media (prefers-color-scheme: dark)`），`tailwind.config.mjs` 通过 `rgb(var(--c-*) / <alpha-value>)` 引用；同名 Tailwind 类（`bg-ivory/90`、`text-ink/75`、`bg-white/70`…）在明/暗两套主题下自动解析，页面无需双份类名。下方 Round 04–05 记录为历史归档。

## 0. V1.0 Token 表（2026-12-20）

| Token | 亮色值 | 暗色值 | 角色 | 对比度（实测） |
|---|---|---|---|---|
| `ivory` | `#F4F0E7` | `#141B18` | 页面底（Warm Cream ↔ 深夜墨绿） | ink 对 ivory 11.81；暗色 14.19 ✅ |
| `parchment` | `#EAE4D7` | `#1B2420` | 次级底 / 信息区块 | ink 对 parchment 10.60；暗色 12.90 ✅ |
| `white`→`surface` | `#FCF9F2` | `#222D28` | 卡片/纸张表面 | ink/72 对 surface 5.34；暗色 6.74 ✅ |
| `ink` | `#23322C` | `#ECE7DB` | 正文 / 固定深底锚点 | — |
| `vine-dark` | `#243C32` | `#A3C4B2` | 品牌文字/标题/链接 | 对 ivory 10.45；暗色 9.25 ✅ |
| `vine` | `#3F6653` | `#6E9B83` | 品牌填充/图形（正文小字禁用） | surface 对 vine 6.17；暗色 4.53（大字/填充） |
| `vine-light` | `#6F9380` | `#4F7A65` | 装饰填充 | 不作文字 |
| `sun` | `#B69B64` | `#6B5732` | Champagne Gold 强调填充 | ink 对 sun 5.03；暗色 5.61 ✅ |
| `sun-dark` | `#745D34` | `#D8C08C` | 金色语义文字/hover | 对 ivory 5.5；暗色 9.87 ✅ |
| `terracotta` | `#A85C48` | `#D68A73` | Terracotta 填充（品鉴/行动强调） | ink 对 terracotta 4.94；暗色 5.25 ✅ |
| `terracotta-dark` | `#7E4030` | `#E6AA96` | Terracotta 文字 | 对 ivory 7.2；暗色 8.0+ ✅ |
| `slate` | `#303B49` | `#C4CEDC` | Slate 信息/结构辅助 | 对 ivory 9.99；暗色 11.01 ✅ |
| `focus` | `#745D34` | `#D8C08C` | `:focus-visible` 3px 焦点环 | 对 ivory 5.5 / 暗 9.87（≥3:1）✅ |
| `success` / `danger` | `#1F7A4D` / `#A8322A` | `#7EC8A0` / `#F08A80` | 语义状态 | 亮色对 ivory 4.68 / 5.85；暗色 8.88 / 7.21 ✅ |

- 透明度阶：`text-ink/72`（ACL AA 下限，parchment 4.84）、`/75`、`/78`、`/80`、`/85` 均在 `tailwind.config.mjs` 显式登记，由 `tests/test_knowledge.py` 与 `tests/test_accessibility.py` 双重校验。
- 始终深色 Hero 使用固定 `.hero-shell`（Forest 渐变 + Warm Cream 文字），不随暗色模式反转角色；色块对比以 `docs/brand/design-tokens.md` 与测试为准。
- 暗色方案仅在 `prefers-color-scheme: dark` 生效，不做手动切换（无状态、无闪烁、零 JS）；如后续新增固定深底块，必须同时给出固定前景色（禁止 `bg-[#243C32] text-white` 这类会随 `white` 反转的组合）。

---

# 历史记录（Round 04–05 · 2026-12-15/16）
> 状态：**第一批已落地并构建通过**（全局 Token、Header/Footer 换标、首页 + Radar 样板页、Favicon 替换）。其余页面类名迁移与组件推广为 Round 05 债务（见 §5）。

## 1. 色彩 Token（`apps/site/tailwind.config.mjs`）

| Token | Hex | 角色 | 对比度实测（WCAG）与使用约束 |
|---|---|---|---|
| `ivory` | `#FFF8EC` | 页面底 | 与 ink 组合 11.45 ✅ |
| `parchment` | `#F7EEDD` | 次级底（页脚/信息区块） | 与 ink 10.49 ✅ |
| `vine` | `#4F8066` | 品牌填充/图形/大字 | 对 ivory 4.31 —— **仅大号文字（≥24px 或 19px 粗体）与图形**；小字禁用 |
| `vine-dark` | `#3E6350` | 品牌文字色（标题/链接/小标签） | 对 ivory 6.41 ✅；象牙字压 vine-dark 底 6.41 ✅ |
| `vine-light` | `#6FA287` | 图形次级（叶色等） | 装饰专用，不作文字 |
| `sun` | `#F2B544` | 强调填充（CTA、边框、epitaph） | 墨字压 sun 6.60 ✅；sun 字仅限大字/深底（hero 眉题） |
| `sun-dark` | `#D99A26` | sun hover 态 | — |
| `sky` | `#83B9D5` | 信息辅助（图表/情报填充） | 墨字压 sky 5.68 ✅；sky 字压 ivory 不达 AA，禁正文 |
| `coral` | `#ED8A68` | 行动强调（品鉴域） | 墨字压 coral 4.86 ✅；coral 字压 ivory 禁用 |
| `ink` | `#263A34` | 正文/深底 | 对 ivory 11.45 ✅ |

业务色映射（填充层）：品牌 vine+sun｜Radar sky｜Knowledge vine｜Atlas 蓝绿｜12 Variables sun｜Tasting coral｜Business ink/vine-dark。规则：阳光感来自摄影与留白，sun/coral 不得大面积铺底。

**语义色（与品牌填充分离，StatusPill 已切换）**：`success #1F7A4D`（象牙字 5.04 ✅）、`danger #B3261E`（象牙字 6.19 ✅；风险提示用 danger/10 底 + danger 字）、pending 用 `sun` 底 + ink 字（6.60 ✅，警告琥珀语境）、retracted 用 ink/70 + 象牙字。tier 标签（类别非状态）用 vine-dark 底 + 象牙字。

## 2. 字体（本批决定）

| 场景 | 栈（`fontFamily`） |
|---|---|
| display | Fraunces → Georgia → `Noto Serif SC` → Songti/STSong → serif |
| sans | Inter → 系统栈 → `PingFang SC/YaHei` → `Noto Sans SC` |

- **已加载**：Fraunces（600/700，含光轴）+ Inter（400/500/600/700）经 Google Fonts `<link>`（BaseLayout，`display=swap`），共 2 个家族 6 个字重文件（拉丁子集，由服务商按 unicode-range 切分）。
- **CJK 已自托管子集（2026-12-16）**：Noto Serif SC 700 + Noto Sans SC 400/600/700 可变字体经 fontTools 实例化，按站点字符集（1504 字含 1331 CJK）子集化为 woff2 共 ~2.0MB，托管于 `apps/site/public/fonts/`（`@font-face` 见 `global.css`，OFL）。字符集增长时须以 Google Fonts 全量源字体重跑子集化；未覆盖字符回落系统栈。字标描边仍为 DejaVu 占位（`docs/brand/final/README.md`），品牌衬线冻结后重描。
- 数字：Inter（现栈 sans 首位即生效）。

## 3. 组件清单（现状）

| 组件 | 状态 |
|---|---|
| `BrandMark.astro`（新增） | ✅ 已接入 Header/Footer，tone 三态（color/reversed/mono） |
| `SectionHeading.astro`（新增） | ✅ 首页 4 区块已迁移（eyebrow/meta/slot 链接） |
| `SignalCard.astro` | ✅ 规范化类名（sun 边框、vine-dark 角色标签、danger 风险提示、sun 样例徽标） |
| `StatusPill.astro` | ✅ 切换语义色（§1） |
| `SiteHeader` / `SiteFooter` | ⏳ 仍在 `BaseLayout.astro` 内（结构未拆，类名已规范化）；拆分排 Round 05，避免与页面迁移叠加风险 |
| RegionCard / WineryCard / KnowledgeCard / VariableCard / TastingRecordCard / PairingCard / DataTable / SearchBox / Breadcrumb / EmptyState / Pagination | ⏳ 未建（Round 05 按页批建设；VariableExplorer/AtlasMap 为既有 React 岛，类名待迁移） |

## 4. 本批验证证据（2026-12-15）

- `npm run build`（apps/site）：129 页构建成功；`python3 scripts/check_links.py`：3170 条内链无断链；`python3 -m unittest discover -s tests`：全绿（含 Round-02 内容规范测试）。
- 首页产物含 Fraunces/Inter 字体链接 ×1、内联 BrandMark SVG ×2（Header+Footer）；`public/favicon.svg` 已替换为 A 方向绿底版（旧酒杯图标下线）。
- 浏览器截图回归已补（2026-12-15，桌面 1440 + 移动 390 共 6 页实拍）：**Round 04 第一批视觉验收通过**，发现项 R1（AtlasMap 硬编码旧酒红 ×4）、R2（Radar 移动端表格盒内横滚）、R3（地图归因贴边裁切）转 Round 05/06，详见 `docs/brand/visual-regression-2026-12-15.md` 与截图目录 `docs/brand/regression-2026-12-15/`。

## 5. 迁移状态（Round 05 第二批已关闭类名债）

- ✅ 旧类名 `burgundy/champagne/olive/graphite` 已全量迁移至 canonical Token（`src` 内 grep 计数 0，仅 config 注释提及旧名），`tailwind.config.mjs` 的 legacy 别名段已删除；映射规则见 git 提交 `feat(design-system)`（Round 05）：文字/边框→vine-dark、填充→vine-dark、chips→vine/10、champagne→sun、olive→vine-dark、graphite→ink。
- ✅ R1 关闭：`AtlasMap.tsx` 硬编码旧酒红 `#722F37`×4、`#4A1F26`、`#A8883F` 等 11 处色值已收编（色块 vine 32%、边线 vine-dark、标签 ink 底/象牙字、酒庄点 sun 底墨边、底图 parchment），截图 regression-2026-12-15/atlas2-d.png 实证标签已由酒红变墨绿。
- ✅ Round 06 已关闭：R2 三张宽表（radar/business/framework）移动端卡片化（表头移动隐藏+行内标签，桌面不变）；R3 地图归因 compact + CSS 盒内省略截断（截图 atlas-attribution-fixed.png）；R5 前半——移动底部导航 MobileNav（首页/情报/地图/知识/我的，active 态、安全区 padding）+「我的」预览页 `/me/`（无假登录）。截图证据：`docs/brand/regression-2026-12-15/{home-mobile-nav,radar-mobile-cards,atlas-mobile,me-preview-mobile,atlas-attribution-fixed}.png`。
- ✅ 已关闭：CJK 子集字体（§2）；首页摄影 Hero（圣埃米利昂航拍，CC BY-SA 4.0，`data/seed/images.json` 取图并署名，2026-12-16 实拍双端通过）。
- ⏳ 剩余债务（非类名）：~~移动端顶部导航折行~~ 已关闭（R39d：断点 md→lg + flex-nowrap，36 组合实测）；SiteHeader/SiteFooter 拆分与新卡片组件（RegionCard 等）未建。
