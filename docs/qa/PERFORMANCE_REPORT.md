# uWine 性能报告（Prompt 10 · 2026-12-17）

> 方法：构建产物体积分析 + 加载策略源码审查。**非** Lighthouse/WebPageTest
> 实测——无浏览器环境，不编造跑分。所有数字为磁盘实测字节数。

## 1. 资源清单（构建产物实测）

| 类别 | 文件数 | 总体积 | 备注 |
|------|--------|--------|------|
| JS | 9 | 1,399 KB | 最大块见 §2 |
| CSS | 2 | 103 KB | Tailwind  purge 后 |
| 字体 | 4 | 1.9 MB | CJK 子集 woff2，`font-display: swap` |
| HTML | 613 | — | 静态生成 |

## 2. JS 拆分明细

| 块 | Raw | Gzip | 加载策略 | 评估 |
|----|-----|------|----------|------|
| AtlasMap（含 MapLibre GL） | 1,088 KB | **301 KB** | `client:visible` | ✅ 懒加载，不阻塞首屏；体积为地图库行业常态 |
| Astro client runtime | 211 KB | — | 按需 | ✅ islands 架构正常开销 |
| SommelierApp | 54 KB | — | `client:load` | ✅ 诗酒师主工具，首屏需要 |
| TastingLab | 15 KB | — | island | ✅ |
| UserProfileSetup | 10 KB | — | `client:idle` | ✅ 非阻塞 |

## 3. 关键加载路径

- **首页 LCP**：hero 图片 `loading="eager" fetchpriority="high"` ✅
- **字体**：Latin（Fraunces/Inter）走 Google Fonts `display=swap`；
  CJK 自托管子集，`swap` 避免不可见文本阻塞 ✅
- **搜索索引**：`search-index.json` 按需 fetch，不随首屏加载 ✅

## 4. 已知权衡（记录而非掩盖）

1. **CJK 字体 1.9 MB**：为覆盖站点字符集（1,504 字含 1,331 CJK）的子集化结果。
   进一步压缩需裁剪字形，缺字风险大于收益。design-tokens.md 已记录此决策。
2. **MapLibre 301 KB gzip**：地图功能的核心成本。`client:visible` 确保只有
   滚动到 Atlas 的用户才下载。若未来地图使用率低，可考虑静态图片回退。

## 5. 未做（明确列出）

- Lighthouse / WebPageTest 跑分（无浏览器环境）
- 真实网络节流测试（无设备）
- 图片格式升级 WebP/AVIF（当前 hero 为 Wikimedia 远程 JPG，
  本地图片未见大量存在；升级需先确认源授权与 CDN 支持）

## 6. 结论

无 P0 性能问题。加载策略（islands 分层、懒加载地图、swap 字体、eager LCP）
均正确。体积大头均有明确理由且已缓解。真正的性能验证需要真实浏览器环境，
届时应重跑本报告而非引用此静态分析。
