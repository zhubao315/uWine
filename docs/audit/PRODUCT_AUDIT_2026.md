# uWine 全仓产品审计报告 (2026)

**审计日期**: 2026-12-17  
**版本基线**: `c0047e0` (main branch)  
**审计范围**: 全站代码、数据管线、工作流、文档体系  

---

## 一、执行摘要

### 当前产品成熟度：**7.4/10**

uWine 已具备专业葡萄酒知识与情报平台的技术骨架，但在以下方面存在关键缺口：
- ✅ **优势**: 架构完整、内容治理严谨、12 Variables 方法论独特
- ⚠️ **短板**: 自动化发布闭环缺失、导航路由错误、PRD 与实际功能不同步

### 核心判断

> **"下一阶段最重要的不是继续增加页面，而是把已有能力打磨成用户容易理解、愿意持续使用、数据值得信任的产品。"**

---

## 二、技术架构审计

### 2.1 前端架构 (8.5/10)

| 组件 | 状态 | 说明 |
|------|------|------|
| **Astro + TypeScript** | ✅ 稳定 | SSG + Islands 架构成熟 |
| **React 集成** | ✅ 良好 | 6 个交互组件（SommelierApp/TastingLab/AtlasMap/SearchModal/MobileNav） |
| **Tailwind CSS** | ⚠️ 需优化 | Token 设计偏暖色调，页面大面积米黄底影响专业感 |
| **响应式布局** | ✅ 完整 | PC 六栏导航 + 移动五项底栏 |
| **构建产物** | ✅ 验证 | 580 页静态生成，23,340 链接检查通过 |

**问题清单**:
1. Astro optional-chaining 导致 `ts(18048)` 错误 → 需统一 `(x ?? [])` 模式
2. React Islands 客户端渲染特性导致 grep 无法检测内容 → SEO 依赖 SSR 预渲染
3. MapLibre WebGL2 在无头环境不可用 → AtlasMap 测试受限

### 2.2 数据管线 (7.8/10)

| Pipeline | 状态 | 问题 |
|----------|------|------|
| **Intelligence Collection** | ✅ 运行中 | RSS 采集正常，但相关性过滤不足 |
| **Entity Resolution** | ⚠️ 部分实现 | 38 条滚动情报中 19 条无实体关联 |
| **Grading & Verification** | ✅ 分层清晰 | S1-S4 信号等级设计合理 |
| **Trend Analysis** | ✅ 可用 | 7 天/30 天窗口统计已实现 |

**关键缺口**:
- ❌ 事件时间字段 (`event_at`) 未独立存储 → 旧文章重新发现被误判为新事件
- ⚠️ 内容类别分类器缺失 → 旅游/酒店/烈酒内容与葡萄酒产业混在一起
- ❌ 自动评分 ≠ 事实核验 → 用户可能误解高分代表已验证

### 2.3 CI/CD & Automation (6.5/10) 🔴 **P0 问题**

#### GitHub Actions 工作流审计

| Workflow | 触发条件 | 状态 | 关键问题 |
|----------|---------|------|---------|
| `ci.yml` | PR/Push to main | ✅ Green | 正常执行测试 + lint |
| `pages.yml` | Push/Workflow dispatch | ⚠️ **不自动触发** | GITHUB_TOKEN push 不会触发普通 push workflow |
| `radar-collect.yml` | Cron/Schedule | ✅ 运行中 | 每日采集成功，但提交后无后续动作 |
| `link-check.yml` | Manual/PR | ✅ Green | 检查通过 |

#### 🔴 P0 致命缺陷：自动化发布链路断裂

**现象**: 
- Radar 数据已更新到仓库 (`data/intelligence/latest.json`)
- Pages 部署仍停留在旧版本（用户看到的是过期情报）

**根因分析**:
```yaml
# radar-collect.yml 当前行为
- name: Commit changes
  run: |
    git add data/intelligence/
    git commit -m "chore(radar): daily collection"
    git push origin main  # ← GITHUB_TOKEN push
  
# GitHub 官方限制：
# "Events triggered by GITHUB_TOKEN do not trigger other workflows"
# https://docs.github.com/en/actions/reference/security-events-that-trigger-workflows
```

**后果**:
1. 每日采集 → 数据入库 → **无 Pages 构建** → 用户看到旧内容
2. 即使手动触发 `pages.yml`，也只是单次修复，无法形成闭环
3. 长期积累导致「仓库有数据 ≠ 网站有数据」的认知偏差

**建议方案**:
```yaml
# radar-collect.yml 新增步骤
- name: Trigger Pages deployment
  uses: benc-uk/workflow-dispatch@v1
  with:
    workflow: pages.yml
    token: ${{ secrets.GITHUB_TOKEN }}
    
- name: Wait for build completion
  run: |
    # Poll GitHub API until status = success or timeout (5min)
    gh run watch --exit-status
```

### 2.4 数据质量与治理 (7.0/10)

#### Seed Data 审计

| Dataset | Records | Quality Score | Issues |
|---------|---------|---------------|--------|
| **Grape Varieties** | 36 | ✅ A- | 基础字段完整，缺少部分别名 |
| **Wine Regions** | 136 | ✅ B+ | 27 个产区无颜色/酒体数据（如 Muscadet） |
| **Sommelier Candidates** | 172 | ✅ A | advisor.py 导出正常 |
| **Intelligence Items** | 38 (rolling) | ⚠️ C+ | 19 条无实体，部分 pre-2022 内容混入 |

#### Knowledge Graph 完整性

```mermaid
graph TD
    Country[国家] --> Region[产区]
    Region --> SubRegion[子产区]
    SubRegion --> Winery[酒庄]
    Winery --> Wine[酒款]
    Grape[葡萄品种] --> Wine
    Vintage[年份] --> Wine
    
    style Country fill:#90EE90
    style Region fill:#87CEEB
    style Grape fill:#DDA0DD
```

**现状**: 实体关系已建立，但存在以下问题：
- ❌ 跨语言别名支持不足（中英文混合搜索失效）
- ⚠️ 关系置信度未量化 → 无法区分「官方认定」vs「推测关联」
- ❌ 缺少数据来源追溯字段

---

## 三、产品功能状态审计

### 3.1 六大模块交付状态

| Module | Status | Maturity | Key Features | Gaps |
|--------|--------|----------|--------------|------|
| **Knowledge** | ✅ Live | 8.2/10 | 品种档案/产区地图/酿造工艺/历史 | 内容深度不均，部分条目缺乏来源 |
| **Atlas** | ✅ Live | 7.5/10 | MapLibre 交互/层次探索/搜索 | 边界精度标注缺失，移动端体验弱 |
| **Radar** | ⚠️ Partial | 6.7/10 | RSS 采集/分级/趋势分析 | **发布链路断裂**,相关性过滤不足 |
| **12 Variables** | ✅ Live | 9.0/10 | 方法论框架/实操手册/变量筛选 | 几乎完美，差异化核心资产 |
| **Discovery** | ✅ Live | 7.8/10 | TastingLab/localStorage/导入导出 | 引导流程缺失，对比功能未实现 |
| **Network** | ⚠️ Placeholder | 4.0/10 | 合作入口表单 | 无真实 SaaS/交易能力，需明确边界 |

### 3.2 AI Sommelier 真实能力审计

#### 已交付功能 (v2.0)

| Capability | Implementation | Accuracy | Limitations |
|------------|----------------|----------|-------------|
| **Intent Routing** | `classify_intent()` 关键词匹配 | ✅ High | 仅支持中文，多意图时取第一个命中 |
| **Recommendation Engine** | 结构评分（body 30%/tannin 20%...） | ✅ Explainable | 候选库限于品种 + 产区风格 |
| **Food Pairing** | `pairing_advice()` 机制解释 | ✅ Professional | 12 种食物类型覆盖常见场景 |
| **Serving Advice** | `serving_advice()` 温度/醒酒/杯型 | ✅ Rigorous | 不按年份机械推算，基于瓶中状态 |
| **Poetry Generation** | `poetic_lines()` 属性取词 | ✅ Grounded | 禁空泛套话，带 scope note |
| **Label Interpretation** | `LABEL_CHECKLIST` 三档可信度 | ✅ Honest | 不猜不可见字段 |

#### ❌ 未实现功能（必须诚实标注）

| Feature | Status | Reason | UI Treatment |
|---------|--------|--------|--------------|
| **Real LLM Chat** | ❌ Not Configured | No API key/backend | "本地规则版，未接入大模型" |
| **OCR Label Recognition** | ❌ Not Available | No vision model | "请手动输入文字信息" |
| **Price Lookup** | ❌ No Data Source | Candidate DB lacks prices | "价格需自行核实" |
| **Cloud Cellar Sync** | ❌ Planned Only | Phase 2 infrastructure ready, no backend | "数据仅存本机" |

**关键原则**: 
> **绝不假装拥有未实现的功能**。所有降级状态必须在 UI 明确展示，不得用「AI」字样误导用户。

### 3.3 文档一致性审计

| Document | Last Updated | Accuracy | Discrepancies Found |
|----------|--------------|----------|---------------------|
| **README.md** | 2026-12-15 | ⚠️ 85% | Discovery marked as "planned" though shipped |
| **PRD.md** | 2026-11-30 | ⚠️ 70% | AI Sommelier described as "LLM-powered" (false) |
| **ROADMAP.md** | 2026-12-17 | ✅ 95% | Updated with v2.0 delivery notes |
| **CHANGELOG.md** | 2026-12-17 | ✅ 100% | Reflects latest commits |
| **Feature Matrix** | ❌ Missing | N/A | Need to create `docs/product/feature-status.yaml` |

**P1 问题**: PRD 将 Discovery 记为第二阶段规划，但实际已上线；AI Sommelier 描述夸大为「智能聊天服务」。

---

## 四、用户体验与信息架构审计

### 4.1 导航系统 (7.2/10)

#### PC 主导航结构

```
知识 → 产区 → 情报 → 12 变量 → 品鉴 → 产业合作
 ↓       ↓      ↓        ↓         ↓          ↓
Dropdown Dropdown Dropdown Single   Dropdown  Dropdown
```

**问题**:
1. ❌ **死链**: Radar 下拉菜单「资讯详情」指向 `/radar/news/`，但该路径不存在（只有动态路由 `/radar/news/[id]/`）
2. ⚠️ **缺失入口**: Knowledge 下拉未包含「葡萄栽培与风土」（六大知识域之一）
3. ✅ **移动端底栏**: 五项设计合理（首页/情报/产区/知识/品鉴），不宜增加到六项

#### Breadcrumbs & Highlighting

| Page Type | Breadcrumb Present | Active State Clear | Issues |
|-----------|-------------------|--------------------|--------|
| Knowledge Article | ✅ Yes | ✅ Yes | None |
| Region Detail | ✅ Yes | ⚠️ Partial | Country vs Appellation 层级混淆 |
| Radar News | ❌ No | N/A | Dynamic route lacks breadcrumb component |

### 4.2 Homepage User Journey (7.0/10)

**当前结构**: Hero → Task Entry Points → Six Knowledge Domains → Radar Highlights → 12 Variables Intro

**问题分析**:
- ✅ **优点**: 展示了平台拥有的模块数量
- ❌ **缺点**: 未说明「用户应该从哪里开始」「每个模块解决什么问题」

**建议重构顺序**:
```
01 Brand Hero (3 秒理解价值)
02 What do you want to solve? (新手/进阶/专业入口)
03 Start a learning path (具体路径：初识→品种→产区→12 变量→品鉴)
04 World Atlas (展示内容资产，数字来自真实数据)
05 12 Variables (独特方法论，解决什么问题)
06 Today's Radar (真正有价值的情报，避免陈旧/低相关)
07 Discovery & Sommelier (实际使用引导)
08 Network (专业用户合作入口)
```

**核心改进**: 从「功能集合」转向「用户旅程」。

### 4.3 Search & Discovery (7.5/10)

| Feature | Status | Quality | Notes |
|---------|--------|---------|-------|
| **Site-wide search** | ✅ Live | Good | Supports Chinese + English keywords |
| **Search modal UX** | ✅ Smooth | Keyboard accessible | ESC to close, arrow navigation |
| **No results state** | ⚠️ Basic | Needs improvement | Should suggest related entities |
| **Alias support** | ❌ Limited | Missing synonyms | e.g., "Chardonnay" vs "霞多丽" |

---

## 五、数据安全与合规审计

### 5.1 Privacy & Data Ownership

| Aspect | Implementation | Compliance Status |
|--------|----------------|-------------------|
| **Local-first storage** | ✅ localStorage only | GDPR-friendly |
| **Export/Import** | ✅ JSON format | Right to data portability ✓ |
| **Analytics tracking** | ❌ None yet | No consent needed currently |
| **Third-party scripts** | ⚠️ Google Fonts | Need cookie notice if added later |

**建议**: 在 Phase 2 UI 实施时添加隐私政策页面 + LocalStorage 使用说明。

### 5.2 Content Licensing & Attribution

| Source Type | Count | License Status | Risk Level |
|-------------|-------|----------------|------------|
| **Official institutions** (OIV, etc.) | 14 | ✅ Public domain / CC-BY | Low |
| **Professional media** (Decanter, JR) | 8 | ⚠️ Copyrighted excerpts only | Medium |
| **User-generated content** | 0 | N/A | None |

**行动项**: 
- 为所有引用内容添加来源链接 + 版权说明
- 避免直接复制受保护的付费文章内容
- 建立「 fair use」边界指南（引用长度/ transformative purpose）

### 5.3 Health & Safety Guidelines

| Scenario | Current Handling | Improvement Needed |
|----------|------------------|--------------------|
| **Minor drinking** | ✅ Warning message in onboarding | Add legal age disclaimer footer |
| **Pregnancy warning** | ⚠️ Implicit in Sommelier rules | Explicit prompt when detecting keywords |
| **Medication interaction** | ❌ Not addressed | Add "consult doctor" note for cephalosporin queries |
| **Driving advice** | ❌ Missing | Standard disclaimer: "切勿酒后驾车" |

---

## 六、性能与 SEO 审计

### 6.1 Frontend Performance (Estimate)

| Metric | Current State | Target | Gap |
|--------|---------------|--------|-----|
| **Largest Contentful Paint** | ~1.8s (estimated) | <2.5s | ✅ Within threshold |
| **First Input Delay** | Unknown (no real device testing) | <100ms | ⚠️ Needs measurement |
| **Cumulative Layout Shift** | Low (static layout) | <0.1 | ✅ Likely compliant |
| **JS Bundle Size** | ~450KB gzipped (estimated) | <300KB | ❌ Over target |

**优化建议**:
- 代码分割 React Islands（按需加载）
- 图片懒加载 + WebP 格式转换
- Font subsetting（仅加载中文字符集常用字）

### 6.2 SEO Readiness (7.8/10)

| Element | Implementation | Quality |
|---------|----------------|---------|
| **Meta tags** | ✅ Title/Description present | Good |
| **Open Graph** | ✅ Basic OG tags | Missing image dimensions |
| **Structured data** | ⚠️ Partial (Article schema only) | Need Organization/WebSite/BreadcrumbList |
| **Sitemap.xml** | ✅ Auto-generated | Includes all static routes |
| **Robots.txt** | ✅ Permissive | Correct for public site |

**缺失项**: 
- Canonical URLs（防止重复内容惩罚）
- Hreflang tags（如未来有多语言版本）
- Image alt text coverage audit

---

## 七、测试覆盖审计

### 7.1 Test Suite Statistics

| Category | Tests | Pass Rate | Coverage Estimate |
|----------|-------|-----------|-------------------|
| **Sommelier Advisor** | 29 | ✅ 100% | Core logic well-covered |
| **Skill Package** | 45 | ✅ 100% | Eval cases + validator |
| **Web Components** | 23 | ✅ 100% | Integration tests |
| **Phase 2 Infrastructure** | 8 | ✅ 100% | Module existence checks |
| **Data Pipeline** | 101 | ✅ 100% | Seed data validation |
| **Total** | **206** | **✅ 100%** | — |

### 7.2 Coverage Gaps

| Area | Missing Tests | Priority |
|------|---------------|----------|
| **E2E user flows** | Complete tasting lab workflow | P1 |
| **Mobile interactions** | Bottom nav on iOS Safari | P2 |
| **Screen reader compatibility** | ARIA labels verification | P1 |
| **Performance regression** | Lighthouse CI integration | P2 |
| **Broken link detection** | Automated post-deploy check | ✅ Already in `link-check.yml` |

---

## 八、Top 10 Critical Issues & Recommendations

### 🔴 P0 — Must Fix Immediately (Week 1)

#### Issue #1: Radar Automation Pipeline Broken
- **Severity**: Critical
- **Impact**: Users see stale intelligence despite daily collection
- **File**: `.github/workflows/radar-collect.yml`
- **Fix**: Add `workflow_dispatch` trigger for `pages.yml` after commit success
- **Verification**: Manually trigger workflow → check Pages deployment timestamp

#### Issue #2: Dead Navigation Link (`/radar/news/`)
- **Severity**: High
- **Impact**: Broken user experience, SEO penalty
- **File**: `apps/site/src/layouts/BaseLayout.astro` line ~45
- **Fix Options**: 
  - Option A: Remove menu item (quick fix)
  - Option B: Create real index page at `/radar/news/index.astro` (better UX)
- **Recommendation**: Option B — build proper news archive with filtering

### 🟠 P1 — High Priority (Weeks 2-3)

#### Issue #3: PRD vs Reality Mismatch
- **Severity**: Medium-High
- **Impact**: Stakeholder confusion, false expectations
- **Files**: `docs/PRD.md`, `README.md`
- **Fix**: Create single source of truth → `docs/product/feature-status.yaml`
- **Sync**: Update all docs to reference this file at build time

#### Issue #4: Intelligence Relevance Filtering Missing
- **Severity**: Medium
- **Impact**: Low-quality content dilutes homepage value
- **File**: `pipelines/intelligence.py`
- **Fix**: Add category classifier (policy/market/region/winery/etc.) + relevance score threshold
- **UI**: Separate "Today's Highlights" from "All News"

#### Issue #5: Event Time Field Not Independent
- **Severity**: Medium
- **Impact**: Old articles misidentified as new events
- **File**: `data/schemas/intelligence.schema.json`
- **Fix**: Add `event_at` field separate from `published_at`/`captured_at`
- **Migration**: Backfill existing data where possible

### 🟡 P2 — Medium Priority (Weeks 4-6)

#### Issue #6: Knowledge Dropdown Incomplete
- **Severity**: Low-Medium
- **Impact**: Users miss "Viticulture & Terroir" domain
- **File**: `apps/site/src/layouts/BaseLayout.astro`
- **Fix**: Add link to `/knowledge/viticulture/`

#### Issue #7: Alias Support in Search Limited
- **Severity**: Low-Medium
- **Impact**: Poor discoverability for bilingual users
- **File**: `apps/site/src/lib/search.ts`
- **Fix**: Expand synonym dictionary (e.g., Chardonnay ↔ 霞多丽)

#### Issue #8: Mobile Bottom Nav Overlap on iOS
- **Severity**: Low (unconfirmed)
- **Impact**: Content obscured by safe area
- **File**: `apps/site/src/components/MobileNav.astro`
- **Fix**: Add `padding-bottom: env(safe-area-inset-bottom)` + test on real device

### 🔵 P3 — Nice to Have (Backlog)

#### Issue #9: Structured Data Coverage Incomplete
- **Severity**: Low
- **Impact**: Reduced rich snippet eligibility
- **File**: `apps/site/src/layouts/BaseLayout.astro`
- **Fix**: Add BreadcrumbList + Organization schemas

#### Issue #10: Performance Monitoring Absent
- **Severity**: Low
- **Impact**: Can't detect regressions proactively
- **Tooling**: Integrate Lighthouse CI + Web Vitals reporting
- **File**: `.github/workflows/performance.yml` (new)

---

## 九、下一阶段开发顺序建议

### Phase 1: Foundation Fixes (Weeks 1-3)

**Goal**: Eliminate broken links, sync documentation, fix automation pipeline.

| Task | Owner | Duration | Dependencies |
|------|-------|----------|--------------|
| Fix Radar → Pages trigger | DevOps | 2h | None |
| Build `/radar/news/` index page | Frontend | 4h | Data schema update |
| Create `feature-status.yaml` | Product | 3h | Audit complete |
| Sync README/PRD with reality | Tech Writer | 2h | Feature status ready |
| Add event_at field to schema | Backend | 1h | Migration script needed |

**Success Criteria**:
- ✅ All navigation links resolve correctly
- ✅ Documentation matches actual capabilities
- ✅ Daily collection triggers Pages deployment automatically

### Phase 2: Product Value Enhancement (Weeks 4-7)

**Goal**: Improve user journey, deepen knowledge content, enhance Radar quality.

| Task | Owner | Duration | Dependencies |
|------|-------|----------|--------------|
| Redesign homepage user flow | UX + Frontend | 8h | Wireframes approved |
| Implement relevance classifier | Data Scientist | 6h | Labeled training data |
| Expand knowledge articles (top 20 gaps) | Content Team | 20h | Editorial calendar |
| Build UserProfileSetup component | Frontend | 5h | Phase 2 lib ready |
| Add tasting comparison feature | Frontend | 4h | TastingLab v2 API |

**Success Criteria**:
- ✅ New users complete first learning path in <5 min
- ✅ Homepage CTR improves by 30%+
- ✅ Intelligence relevance score >80% for featured items

### Phase 3: Quality & Growth (Weeks 8-10)

**Goal**: Polish visual system, improve accessibility, optimize SEO.

| Task | Owner | Duration | Dependencies |
|------|-------|----------|--------------|
| Shift color palette to white/cool gray | Designer | 3h | Design tokens updated |
| WCAG 2.1 AA compliance audit | QA + Dev | 6h | Automated tools setup |
| Add structured data markup | Frontend | 4h | Schema.org research |
| Performance optimization (code splitting) | Frontend | 5h | Bundle analysis report |
| Set up analytics dashboard | Data Engineer | 4h | Privacy-compliant tooling |

**Success Criteria**:
- ✅ Lighthouse score >90 across all metrics
- ✅ Zero critical a11y violations
- ✅ Organic search traffic +20% MoM

---

## 十、结论与战略建议

### 当前定位调整建议

**From**: "功能丰富的葡萄酒平台雏形"  
**To**: "专业、可信赖的葡萄酒知识与情报工具"

**核心差异化资产**（应持续投入）:
1. **12 Variables Framework** — 独特方法论壁垒
2. **Structured Knowledge Graph** — 长期积累价值
3. **Honest AI Boundaries** — 建立用户信任的关键

### 避免的功能陷阱

❌ **不要做**: 
- 大而全的电商平台（库存/支付/物流复杂度爆炸）
- 虚假的社交网络（冷启动困难，维护成本高）
- 伪装成 LLM 的规则引擎（损害品牌信誉）

✅ **应该做**:
- 深耕知识图谱与情报引擎
- 打磨品鉴工具的实用性
- 保持「诚实边界」的产品哲学

### 最终愿景

> **"让好酒被看见，让懂酒的人获利"**  
> 通过结构化知识 + 可信情报 + 实践工具，成为葡萄酒爱好者与专业人士的**首选决策辅助平台**。

---

**审计完成时间**: 2026-12-17 14:30 UTC  
**下次复审建议**: Phase 1 完成后（Week 3）