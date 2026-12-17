# uWine SEO / GEO 策略（Prompt 11 · 2026-12-17）

> 原则：结构化数据只声明**真实存在**的实体。不为不存在的酒款、评论、评分、
> 活动添加 schema。GEO（生成式引擎优化）的核心是让事实可被稳定解析与引用，
> 而不是堆砌关键词。

## 1. 技术 SEO 现状（构建产物实测）

| 项目 | 覆盖率 | 状态 |
|------|--------|------|
| `<title>` | 613/613 | ✅ |
| meta description | 612/613 | ✅（唯一缺失页为孤儿测试文件，已删除） |
| canonical | 612/613 | ✅ 同上 |
| Open Graph | 612/613 | ✅ 同上 |
| sitemap-index.xml | 存在 | ✅ @astrojs/sitemap 生成 |
| robots.txt | 存在 | ✅ 含 sitemap 指向 |

**本轮修复**：删除 `public/sommelier-test.html`——早期 MVP 迭代的孤立测试界面，
无任何页面引用，但会进入构建产物、污染爬取面。这是 SEO 卫生问题，不是功能问题。

## 2. 结构化数据（JSON-LD）

### 已实现

| Schema | 范围 | 说明 |
|--------|------|------|
| `Organization` | 全站 612 页 | BaseLayout 注入；名称/uWine/描述真实 |
| `WebSite` + SearchAction | 全站 612 页 | 指向知识检索入口 |
| `BreadcrumbList` | 605 页 | Breadcrumbs 组件注入；无面包屑的页面不输出空 schema |
| `DefinedTerm` / `DefinedTermSet` | 36 个品种页 | 既有实现，保留 |

### 明确不做（防止虚假结构化数据）

- ❌ `Product` / `Offer`：平台不卖酒，无价格、无库存。
- ❌ `Review` / `AggregateRating`：个人品鉴记录是主观感知，不是客观评分；
  没有经过审核的真实用户评论体系。
- ❌ `Event`：当前没有经核验的行业活动数据。
- ❌ 虚构酒款或酒庄的独立 schema。

## 3. GEO（AI 检索友好性）

uWine 的内容结构天然适合被 AI 引用，因为：

1. **实体名称规范**：中英文名 + 别名在 seed 数据中结构化存在
   （`name.zh` / `name.en` / `aliases`），DefinedTerm schema 直接暴露。
2. **定义前置**：知识文章以一句话定义开头（CONTENT_STANDARDS 要求）。
3. **事实/观点分离**：核验状态字段（verified / pending）在页面与数据中显式存在；
   Radar 条目永远标注「采集线索，待核验」。
4. **来源可追溯**：`verification_evidence` 字段记录 Wikipedia/VIVC 交叉核验
   的具体条目与日期——AI 引用时可以带出来源。
5. **关系结构化**：国家→产区→品种→酒庄的实体关系在 seed 中显式建模，
   不靠关键词猜测。

**GEO 弱项（诚实记录）**：
- 页面内容以中文为主，英文覆盖有限——AI 英文检索命中率会低。
- 没有 llms.txt 或专门的 AI 爬虫指引（可选后续项）。

## 4. 内容 SEO 建议（未实施，需编辑判断）

- 每篇知识文章已有定义、来源、核验状态；缺少的是「可直接回答的问题」式
  小标题（FAQ 风格）。这需要内容团队判断哪些问题是真实搜索意图，
  不应由算法批量生成。
- 内部链接已经密集（check_links 24,561 条），无需为 SEO 额外加链。

## 5. 增长分析方案（仅设计，未埋点）

隐私友好原则：不收集个人品鉴内容（localStorage 数据不出浏览器）。

建议指标（需要选择工具后实施，本轮只定方案）：
- 首页 → 知识页转化路径
- 搜索使用率与无结果比例（SiteSearch 已有索引，可加匿名计数）
- Radar 原文点击率
- 品鉴工具使用深度（记录创建/导入导出次数）

**不收集**：品鉴记录内容、用户身份、精确位置。
工具选型待定（Plausible/Umami 自托管 vs 百度统计），不在本轮决定。

## 6. 验证方式

所有结构化数据通过构建产物 JSON 解析验证（非肉眼检查）：
612 Organization + 612 WebSite + 605 BreadcrumbList + 36 DefinedTerm，
0 解析错误。sitemap/robots 存在性已确认。
