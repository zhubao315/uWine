# 08 · SEO 与增长审计

> 审计日期：2026-12-15 · 手段：dist 产物逐页检查（已验证）

## 已具备

| 项 | 状态 | 证据 |
|---|---|---|
| Title（每页独立） | ✅ | 9 页各异，含品牌后缀 |
| Meta Description | ✅ 每页 1 条 | BaseLayout 统一注入 |
| Canonical | ⚠️ 已注入但域名错误 | 指向占位 `https://uwine.example/` |
| Open Graph | ⚠️ 仅 type/title/description/url | 无 `og:image`（无图） |
| Twitter Card | ✅ summary | 无大图卡 |
| Sitemap | ⚠️ 已生成但域名占位 | `sitemap-0.xml` 同上 |
| Robots | ✅ 允许全部 | `public/robots.txt` |
| lang / viewport | ✅ zh-CN / 响应式 | — |

## 缺失（按价值排序）

1. **JSON-LD 结构化数据：0**（Organization / WebSite / Article / BreadcrumbList 均无）——P1。
2. **真实域名未定**：canonical 与 sitemap 当前不可提交；IP:9989 部署不可收录/不可分享品牌。
3. **面包屑**：无（与 02 联动，详情页上线时同步）。
4. **多语言**：无 hreflang；当前 zh 为主、en 为辅标签。国际化定位（英文）需在内容量后补双语页面，而非现在铺壳。
5. **图片**：0 图，无 alt 债务也无视觉资产（见 06/U1）。

## 增长路径诊断

当前无分析统计、无订阅入口、无分享资产。自然搜索是唯一可预期的获客渠道，
前提是先解决域名与真实内容。建议顺序：域名/HTTPS → JSON-LD → 首批真实 Radar/实体页
（可被检索的长期页面）→ 周报订阅入口（邮件/微信公众号导流二选一，验证后）。

## 结论

SEO 骨架（title/desc/OG/sitemap）合格，**域名占位是当前唯一的硬阻断**。
不要在假域名下做任何收录提交动作。
