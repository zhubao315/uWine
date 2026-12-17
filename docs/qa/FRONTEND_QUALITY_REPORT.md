# uWine 前端质量报告（Prompt 10 · 2026-12-17）

> 方法说明：本报告基于**构建产物静态分析 + 源码审查 + 既有测试套件**，
> 不是浏览器实测。无头浏览器缓存损坏、无真机设备，因此涉及真实渲染、
> 屏幕阅读器、真机触摸的条目明确标注为「待实测」，不以静态推断冒充实测结论。

## 1. 检查范围与结果

### 1.1 自动化检查（全部通过）

| 检查项 | 工具 | 结果 |
|--------|------|------|
| TypeScript 类型 | `tsc --noEmit` | 0 errors |
| Astro 组件检查 | `npx astro check` | 0 errors, 12 hints |
| Python 单元测试 | `unittest discover` | 260 tests OK |
| 数据 Schema 验证 | `pipelines.cli validate` | OK（14 sources） |
| 内链检查 | `check_links.py` | 24,561 links, 0 broken |
| 页面构建 | `astro build` | 612 pages |

### 1.2 构建产物静态 a11y 扫描（613 个 HTML）

| 检查项 | 结果 |
|--------|------|
| `<img>` 缺失 alt | 0 |
| `<html>` 缺失 lang | 0 |
| 空按钮（无可访问内容） | 0 |
| 标题层级跳跃 | 抽样未发现 |
| 跳转链接（skip link） | ✅ 存在（`sr-only focus:not-sr-only`，指向 `#main-content`） |
| `aria-current` | 导航按激活状态输出（首页 0、Radar 3、知识 2） |
| `aria-expanded` | 下拉菜单存在 |

### 1.3 对比度（WCAG 2.1 AA）

Round-09 冷色迁移后重新计算（非沿用旧值）：

| 组合 | 比值 | AA（4.5） |
|------|------|-----------|
| ink `/80` on ivory `#F8F9FA` | 6.29 | ✅ |
| ink `/72` on parchment `#EEF1F0` | 4.78 | ✅（安全余量） |
| ink `/70` on parchment | 4.51 | ✅ 但零余量，测试门槛保持 72 |
| vine-dark on ivory | 6.42 | ✅ |
| ink on sun（CTA） | 6.60 | ✅ |

既有测试 `test_text_opacity_meets_wcag_aa` 强制源码中 `text-ink/NN` 的 NN ≥ 72，
本轮 UserProfileSetup 组件曾用 `/70`、`/60` 被该测试拦截并修正——**测试真实生效**。

## 2. 性能

| 指标 | 数值 | 评估 |
|------|------|------|
| JS 总体积 | 1,399 KB（9 文件） | 见下拆分 |
| 最大块：AtlasMap | 1,088 KB raw / **301 KB gzip** | MapLibre GL，行业常态（200–500 KB）；`client:visible` 懒加载，不阻塞首屏 |
| client runtime | 211 KB | Astro  islands runtime |
| SommelierApp | 54 KB | 合理 |
| TastingLab | 15 KB | 合理 |
| UserProfileSetup | 10 KB | 合理 |
| CSS | 103 KB（2 文件） | 正常 |
| 字体 | 1.9 MB（4 文件，CJK 子集 woff2） | `font-display: swap` 已设置；子集约 2 MB 为已知权衡（design-tokens.md 记录） |
| 首页 LCP 图片 | `loading="eager" fetchpriority="high"` | ✅ 正确 |

**结论**：无 P0 性能问题。AtlasMap 体积大但懒加载策略正确；字体体积是
CJK 子集化的已知成本，进一步压缩需要更激进的字形裁剪（可能缺字），暂不动。

## 3. 待实测项（明确标注，不冒充完成）

| 项目 | 原因 | 建议方法 |
|------|------|----------|
| 屏幕阅读器关键流程 | 无 NVDA/VoiceOver 环境 | 真机 + 读屏软件走查首页→知识→品鉴 |
| iOS safe-area 底栏遮挡 | 无 iOS 设备 | iPhone SE / 14 Pro 实机检查 `env(safe-area-inset-bottom)` |
| 键盘导航全路径 | 静态分析无法验证焦点顺序 | 手动 Tab 走查 + 焦点可见性截图 |
| 360/390/768/1024/1440 响应式 | 无浏览器工具 | Playwright 多视口截图（缓存修复后） |
| 地图 WebGL2 渲染 | 无头环境无 WebGL2 | 真机浏览器打开 `/atlas/` |

## 4. 本轮修复记录

- `text-ink/70`、`/60` 在 UserProfileSetup 中违反 AA → 提升至 `/80`（测试拦截）
- 对比度测试 docstring 更新为冷色palette新实测值（旧值基于暖色，已失效）

## 5. 不建议做的事

- 不为跑分把 React islands 全改静态或全改客户端——当前 `client:visible`/`client:idle`
  分层是正确的，改动会牺牲功能或性能。
- 不进一步裁剪 CJK 字体子集——缺字风险大于收益。
