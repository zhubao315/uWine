# uWine Next Phase Roadmap (2026 Q1-Q2)

**Document Version**: 1.0  
**Created**: 2026-12-17  
**Based On**: Full Repository Audit (PRODUCT_AUDIT_2026.md + TECHNICAL_AUDIT_2026.md)  
**Planning Horizon**: 10 weeks (Phase 1-3)  

---

## Executive Summary

This roadmap outlines the strategic development plan for uWine over the next 10 weeks, structured into three phases:

- **Phase 1 (Weeks 1-3)**: Foundation Fixes — Eliminate critical bugs, sync documentation, fix automation pipeline
- **Phase 2 (Weeks 4-7)**: Product Value Enhancement — Improve user journey, deepen content, enhance intelligence quality  
- **Phase 3 (Weeks 8-10)**: Quality & Growth — Polish visual system, improve accessibility, optimize SEO

### Success Criteria Overview

| Phase | Primary Goal | Key Metrics |
|-------|--------------|-------------|
| **Phase 1** | Trust restoration | Zero dead links, docs match reality, automated deployment works |
| **Phase 2** | User engagement | First-time success rate >70%, content depth improved, relevance score >80% |
| **Phase 3** | Professional polish | Lighthouse >90, WCAG AA compliant, organic traffic +20% |

---

## Phase 1: Foundation Fixes (Weeks 1-3)

### Objective
**"Stop the bleeding"** — Fix critical issues that undermine user trust and operational reliability.

### Week 1: Critical Bug Fixes

#### Task 1.1: Fix Radar → Pages Deployment Trigger 🔴 P0
- **Owner**: DevOps Engineer
- **Duration**: 2 hours
- **File**: `.github/workflows/radar-collect.yml`
- **Description**: Add explicit `workflow_dispatch` trigger for `pages.yml` after successful commit
- **Implementation**:
  ```yaml
  - name: Trigger Pages deployment
    if: steps.commit.outputs.changed == 'true'
    uses: benc-uk/workflow-dispatch@v1
    with:
      workflow: pages.yml
      token: ${{ secrets.GITHUB_TOKEN }}
      
  - name: Wait for build completion
    run: |
      RUN_ID=$(gh run list --workflow=pages.yml --limit=1 --json databaseId --jq '.[0].databaseId')
      gh run watch $RUN_ID --exit-status
    env:
      GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
  ```
- **Verification**:
  - [ ] Manually trigger radar-collect workflow
  - [ ] Confirm pages.yml appears in Actions within 30s
  - [ ] Verify Pages deployment timestamp updates
  - [ ] Check live site reflects new data
- **Success Criteria**: Daily collection automatically triggers Pages build without manual intervention

#### Task 1.2: Resolve Dead Navigation Link 🔴 P0
- **Owner**: Frontend Developer
- **Duration**: 30 minutes (quick fix) OR 4 hours (proper solution)
- **File**: `apps/site/src/layouts/BaseLayout.astro` line ~45
- **Problem**: Menu item "资讯详情" points to `/radar/news/` which doesn't exist
- **Option A (Quick Fix)**: Remove menu entry entirely
  ```astro
  <!-- Delete this line -->
  <a href="/radar/news/">资讯详情</a>
  ```
- **Option B (Better UX)**: Build proper news archive page
  - Create `apps/site/src/pages/radar/news/index.astro`
  - Implement filtering by date/category/source
  - Add pagination for >50 items
  - Include search functionality
- **Recommendation**: Option B (aligns with long-term vision)
- **Verification**:
  - [ ] All navigation links resolve correctly
  - [ ] No 404 errors in browser console
  - [ ] Link check script passes (`python3 scripts/check_links.py apps/site/dist`)
- **Success Criteria**: Zero broken internal links across entire site

#### Task 1.3: Add Event Time Field Separation 🟠 P1
- **Owner**: Backend/Data Engineer
- **Duration**: 1 hour (+ migration script)
- **Files**: 
  - `data/schemas/intelligence.schema.json` (add field)
  - `pipelines/intelligence.py` (populate field)
  - Migration script for existing data
- **Schema Change**:
  ```json
  {
    "properties": {
      "event_at": {
        "type": ["string", "null"],
        "format": "date-time",
        "description": "When the event actually occurred (independent from publication/capture)"
      },
      "event_at_confidence": {
        "type": ["string", "null"],
        "enum": ["high", "medium", "low", "inferred", null]
      }
    }
  }
  ```
- **Migration Strategy**:
  1. Extract event dates from article text using NLP (regex patterns for dates)
  2. For articles with clear event references, populate `event_at`
  3. For ambiguous cases, leave as `null` and display "事件时间未知" in UI
  4. Never infer from capture time (would recreate the problem)
- **UI Treatment**:
  ```html
  <div class="timeline-info">
    <span>发布时间：{{ published_at }}</span>
    <span>采集时间：{{ captured_at }}</span>
    <span v-if="event_at">事件时间：{{ event_at }}</span>
    <span v-else class="text-muted">事件时间：待确认</span>
  </div>
  ```
- **Verification**:
  - [ ] Schema validation passes on all existing data
  - [ ] Migration script completes without errors
  - [ ] UI displays correct time fields
  - [ ] Old articles no longer appear as "new events"
- **Success Criteria**: Clear separation between event time, publication time, and capture time

### Week 2: Documentation Sync & Single Source of Truth

#### Task 1.4: Create Feature Status Matrix (YAML) 🟠 P1
- **Owner**: Product Manager + Tech Writer
- **Duration**: 3 hours
- **File**: `docs/product/feature-status.yaml` (new)
- **Purpose**: Single source of truth for all feature statuses across README, PRD, ROADMAP, homepage
- **Structure**:
  ```yaml
  version: "1.0"
  last_updated: "2026-12-17"
  
  modules:
    knowledge:
      name: "知识体系"
      status: "live"  # live | partial | planned | deprecated
      maturity: 8.2
      features:
        - id: "grape-profiles"
          name: "葡萄品种档案"
          status: "completed"  # completed | in-progress | planned
          verified: true
          limitations: []
          
    radar:
      name: "行业情报"
      status: "partial"
      maturity: 6.7
      features:
        - id: "rss-collection"
          name: "RSS 采集管线"
          status: "completed"
          verified: true
        - id: "pages-deployment"
          name: "Pages 自动部署"
          status: "broken"  # Temporarily until Task 1.1 complete
          verified: false
          fix_eta: "2026-12-20"
  ```
- **Integration Plan**:
  1. Astro build script reads YAML at compile time
  2. Generates TypeScript constants for use in components
  3. README/PRD generation scripts pull from same source
  4. Homepage displays accurate status badges based on this data
- **Verification**:
  - [ ] All documentation references consistent with matrix
  - [ ] Build process validates YAML schema
  - [ ] No hardcoded status strings in codebase
- **Success Criteria**: Changing feature status in one place propagates everywhere automatically

#### Task 1.5: Sync README/PRD with Reality 🟠 P1
- **Owner**: Tech Writer
- **Duration**: 2 hours
- **Files**: `README.md`, `docs/PRD.md`, `ROADMAP.md`
- **Changes Required**:
  1. **Discovery Module**: Change from "planned" to "live" (already shipped)
  2. **AI Sommelier**: Remove "LLM-powered" claims, replace with "rule-based recommendation engine"
  3. **Network Module**: Clarify as "placeholder — partnership inquiry only, no SaaS features"
  4. **Radar Section**: Note current automation gap being fixed in Week 1
- **Before/After Examples**:
  ```markdown
  <!-- BEFORE (inaccurate) -->
  ## AI Sommelier
  Our intelligent AI chat service provides personalized wine recommendations...
  
  <!-- AFTER (accurate) -->
  ## AI 诗酒师 (AI Sommelier)
  A rule-based recommendation engine using structured wine data and deterministic algorithms.
  **Note**: Currently a local rules version — not connected to large language models.
  Future phases may integrate LLM capabilities once backend infrastructure is ready.
  ```
- **Verification**:
  - [ ] Cross-reference check against feature-status.yaml
  - [ ] Stakeholder review approved
  - [ ] No contradictory statements across documents
- **Success Criteria**: External stakeholders get accurate picture of current capabilities

### Week 3: Intelligence Pipeline Improvements

#### Task 1.6: Implement Content Relevance Classifier 🟠 P1
- **Owner**: Data Scientist
- **Duration**: 6 hours
- **File**: `pipelines/intelligence.py` (new module or extension)
- **Problem**: Tourism/hospitality/spirits content mixed with wine industry news
- **Solution**: Multi-class classifier with confidence scores
- **Categories**:
  ```python
  CATEGORIES = {
      'policy_regulation': ['法规', '政策', 'regulation', 'law', 'EU wine law'],
      'market_trade': ['市场', '贸易', 'export', 'import', 'price', 'supply'],
      'region_appellation': ['产区', 'AOC', 'DOC', 'AVA', 'Bordeaux', 'Napa'],
      'winery_producer': ['酒庄', 'producer', 'winery', 'family-owned'],
      'grape_variety': ['品种', 'grape', 'variety', 'Chardonnay', 'Pinot Noir'],
      'vintage_climate': ['年份', 'vintage', 'climate', 'harvest', 'weather'],
      'winemaking_tech': ['酿造', 'winemaking', 'fermentation', 'aging'],
      'education_tasting': ['品鉴', 'tasting', 'education', 'course', 'WSET'],
      'wine_tourism': ['旅游', 'tourism', 'hospitality', 'hotel', 'travel'],  # ← Filter this out
      'spirits_other': ['烈酒', 'spirits', 'whisky', ' vodka'],  # ← Filter this out
  }
  ```
- **Algorithm Approach**:
  1. Keyword-based initial classification (fast, interpretable)
  2. Optional: Train simple ML classifier on labeled dataset (if >500 samples available)
  3. Confidence threshold: Only show items with >70% confidence in target categories
- **Filtering Logic**:
  ```python
  def should_feature_on_homepage(item):
      """Only feature highly relevant wine industry content."""
      if item.category in ['wine_tourism', 'spirits_other']:
          return False
      if item.relevance_score < 0.7:
          return False
      if item.event_at and is_old_article(item.event_at, days=30):
          return False  # Don't feature old events as new
      return True
  ```
- **Verification**:
  - [ ] Classifier achieves >85% accuracy on test set
  - [ ] Homepage features only relevant content
  - [ ] Users can still browse all categories via dedicated pages
- **Success Criteria**: Reduced noise on homepage while maintaining comprehensive archive

#### Task 1.7: Set Up Uptime Monitoring 🟡 P2 (Nice-to-Have)
- **Owner**: DevOps Engineer
- **Duration**: 1 hour
- **Tool**: UptimeRobot (free tier) or GitHub Actions scheduled workflow
- **Configuration**:
  - Monitor URL: `https://zhubao315.github.io/uWine/`
  - Check interval: Every 5 minutes
  - Alert method: Email + GitHub issue creation on failure
- **Verification**:
  - [ ] Monitoring dashboard accessible
  - [ ] Test alert fires correctly (simulate downtime)
- **Success Criteria**: Downtime detected within 10 minutes

### Phase 1 Deliverables Checklist

- [ ] Task 1.1: Radar → Pages trigger fixed and verified
- [ ] Task 1.2: Dead nav link resolved (either removed or built proper page)
- [ ] Task 1.3: Event time field added to schema + migration complete
- [ ] Task 1.4: Feature status YAML created + integrated into build
- [ ] Task 1.5: README/PRD synced with actual capabilities
- [ ] Task 1.6: Content relevance classifier implemented
- [ ] Task 1.7: Uptime monitoring configured (optional)

### Phase 1 Exit Criteria

✅ **All P0/P1 tasks completed**  
✅ **Zero dead links in navigation**  
✅ **Documentation matches actual capabilities**  
✅ **Daily collection triggers Pages deployment automatically**  
✅ **Old articles no longer misidentified as new events**  

**Estimated Completion**: End of Week 3 (2027-01-07)

---

## Phase 2: Product Value Enhancement (Weeks 4-7)

### Objective
**"Make it valuable"** — Transform functional platform into engaging user experience with deep content and practical tools.

### Week 4: Homepage Redesign & User Journey

#### Task 2.1: Redesign Homepage Flow 🟠 P1
- **Owner**: UX Designer + Frontend Developer
- **Duration**: 8 hours
- **File**: `apps/site/src/pages/index.astro`
- **Current Structure**: Hero → Task Entry Points → Six Knowledge Domains → Radar Highlights → 12 Variables Intro
- **Problem**: Shows "what we have" but not "how you benefit"
- **New Structure** (user-journey focused):
  ```
  01 Brand Hero
     - Clear value proposition: "葡萄酒知识与产业情报平台"
     - Tagline: "让好酒被看见，让懂酒的人获利"
     - Primary CTA: "开始学习" / "探索产区"
     
  02 What Do You Want to Solve?
     - Card grid with 6 user intents:
       • 我是新手，想入门葡萄酒
       • 我想了解特定品种/产区
       • 我需要餐酒搭配建议
       • 我想记录品鉴笔记
       • 我关注行业最新动态
       • 我是专业人士，需要深度资料
     
  03 Learning Path (Guided Experience)
     - Visual timeline: 初识葡萄酒 → 认识葡萄品种 → 理解产区 → 
       掌握12变量 → 完成第一次品鉴
     - Each step links to relevant content
     - Progress indicator for returning users
     
  04 World Atlas Preview
     - Interactive map teaser (static image + "Explore Now" button)
     - Stats: "覆盖 X 个国家，Y 个产区，Z 家酒庄" (from real data)
     
  05 12 Variables Framework
     - Unique selling proposition highlight
     - Brief explanation + "Learn More" CTA
     - Example use case: "如何用12变量分析一款酒"
     
  06 Today's Intelligence Radar
     - Curated highlights (top 3-5 most relevant items)
     - Clear timestamp separation (event vs. publication)
     - "View All Intelligence" link
     
  07 Discovery & AI Sommelier
     - Tasting Lab preview with screenshot
     - AI Sommelier demo input field (try it now!)
     - Honest labeling: "本地规则版"
     
  08 Network (Professional Users)
     - Partnership inquiry form teaser
     - Target audience: wineries, merchants, educators
     - Clear boundary: "合作咨询通道，暂无SaaS功能"
  ```
- **Design Principles**:
  - Reduce repetition (don't repeat same info in multiple sections)
  - Eliminate pure decoration (every block serves user purpose)
  - Mobile-first (important CTAs reachable on first screen)
  - No hardcoded numbers (pull from data sources at build time)
  - No fake metrics (no "10,000+ users" unless真实)
- **Verification**:
  - [ ] A/B test vs. old design (if analytics available)
  - [ ] User testing with 5-10 target users
  - [ ] Mobile responsiveness verified on real devices
  - [ ] All CTAs lead to functional pages
- **Success Criteria**: New users understand value prop within 5 seconds

#### Task 2.2: Build UserProfileSetup Component 🟠 P1
- **Owner**: Frontend Developer
- **Duration**: 5 hours
- **Dependencies**: Phase 2 lib layer ready ✅ (`user-profile.ts` delivered)
- **File**: `apps/site/src/components/UserProfileSetup.tsx` (new)
- **Features**:
  1. Multi-step wizard (3-4 steps max)
  2. Age confirmation (legal drinking age check)
  3. Experience level selection (beginner/intermediate/expert)
  4. Taste preferences (body/tannin/acidity sliders)
  5. Favorite grapes/regions (multi-select)
  6. Privacy settings opt-in/out
- **UI Flow**:
  ```
  Step 1: Welcome + Age Confirmation
    "欢迎使用 uWine！在开始之前，请确认您已年满法定饮酒年龄。"
    [✓ 我已成年] [✗ 我未成年]
    
  Step 2: Experience Level
    "您的葡萄酒经验水平？"
    ○ 初学者（刚接触葡萄酒）
    ○ 进阶爱好者（了解基础知识）
    ○ 专业人士（从业或深度学习）
    
  Step 3: Taste Preferences
    "您偏好哪种风格的葡萄酒？"
    - 酒体：[Light] ←—●—→ [Full]
    - 单宁：[Soft] ←—●—→ [Tannic]
    - 酸度：[Low] ←—●—→ [High]
    - 甜度：[Dry] ←—●—→ [Sweet]
    
  Step 4: Completion + Privacy Notice
    "设置完成！您的偏好将用于个性化推荐。"
    "所有数据仅存储在本机，不会上传至服务器。"
    [开始探索] [稍后设置]
  ```
- **Technical Implementation**:
  - Uses `saveUserProfile()` from `user-profile.ts`
  - Validates required fields before submission
  - Shows success toast on completion
  - Stores in localStorage key: `uwine:profile:v1`
- **Integration Points**:
  - Trigger on first visit to `/sommelier/` or `/discovery/`
  - Skip option available (can configure later in settings)
  - Pre-fills SommelierApp recommendations based on preferences
- **Verification**:
  - [ ] Wizard completes successfully for new users
  - [ ] Data persists across page reloads
  - [ ] Export function includes profile data
  - [ ] Skip option works correctly
- **Success Criteria**: >70% of new users complete setup flow

### Week 5: Knowledge Content Expansion

#### Task 2.3: Expand Top 20 Knowledge Gaps 🟠 P1
- **Owner**: Content Team (Editorial + Research)
- **Duration**: 20 hours total (distributed across week)
- **Target Articles** (identified in audit as lacking depth):
  1. Natural Wine (自然酒) — controversy, production methods, market trends
  2. Orange Wine (橙酒) — skin-contact winemaking, historical context
  3. Biodynamic Farming (生物动力法) — practices, certification, debate
  4. Climate Change Impact (气候变化影响) — regions affected, adaptation strategies
  5. Wine Fraud Detection (葡萄酒欺诈检测) — common scams, authentication methods
  6. Screw Cap Debate (螺旋盖争议) — quality perceptions, technical benefits
  7. Indigenous Yeasts (野生酵母) — natural fermentation risks/rewards
  8. Oak Alternatives (橡木替代品) — chips, staves, barrels comparison
  9. Wine Storage Conditions (葡萄酒储存条件) — temperature, humidity, light
  10. Decanting Science (醒酒科学) — when/why/how, aeration effects
  ... (10 more identified during editorial planning)
- **Content Standards** (per Prompt 05 requirements):
  - Bilingual titles (Chinese + English + aliases)
  - One-sentence definition upfront
  - Scope statement (what it covers / doesn't cover)
  - Detailed explanation with examples
  - Core principles/mechanisms explained
  - Common misconceptions addressed
  - Data/charts where applicable
  - Related entities linked
  - References cited (official sources preferred)
  - Copyright/licensing noted
  - Verification status marked
  - Last reviewed date recorded
  - Further reading suggestions
- **Quality Gate**: Each article must pass editorial review before publishing
- **Verification**:
  - [ ] All 20 articles published with complete metadata
  - [ ] Internal links validated (no broken references)
  - [ ] Sources cited for all factual claims
  - [ ] Reading time estimated accurately
- **Success Criteria**: Knowledge section depth comparable to professional resources

### Week 6: Radar Quality Improvements

#### Task 2.4: Enhance Entity Resolution Accuracy 🟠 P1
- **Owner**: Data Engineer
- **Duration**: 8 hours
- **File**: `pipelines/entity_resolution.py`
- **Current Performance**: ~50% recall (misses half of relevant mentions)
- **Improvements**:
  1. **Expand Alias Dictionary**:
     - Add bilingual synonyms (Chardonnay ↔ 霞多丽, Pinot Noir ↔ 黑皮诺)
     - Include abbreviations (e.g., "BN" for Burgundy)
     - Handle plural/singular variations
  2. **Fuzzy Matching**:
     - Levenshtein distance ≤2 for typo tolerance
     - Case-insensitive matching
     - Accent normalization (é → e, ñ → n)
  3. **Context-Aware Inference**:
     - "oaked white" + "Burgundy" → likely Chardonnay (confidence: medium)
     - "tannic red" + "Barossa" → likely Shiraz (confidence: medium)
     - Only infer when confidence >70%
  4. **Human Review Queue**:
     - Flag low-confidence matches for manual review
     - Build simple admin interface (or use GitHub Issues)
     - Weekly review cadence
- **Accuracy Targets**:
  - Precision: Maintain ≥85%
  - Recall: Improve from 50% → 70%
  - F1 Score: Improve from 0.63 → 0.77
- **Verification**:
  - [ ] Test on sample of 100 intelligence items
  - [ ] Measure before/after accuracy metrics
  - [ ] User feedback on entity link relevance
- **Success Criteria**: More intelligence items properly linked to entities

#### Task 2.5: Add Tasting Comparison Feature 🟠 P1
- **Owner**: Frontend Developer
- **Duration**: 4 hours
- **File**: `apps/site/src/components/TastingComparison.tsx` (new)
- **Use Case**: Users want to compare two tasting notes side-by-side
- **Features**:
  - Select two records from history
  - Display in split-view layout
  - Highlight differences (color-coded)
  - Calculate similarity score (optional)
  - Export comparison as PDF/image
- **UI Mockup**:
  ```
  ┌─────────────────────────────────────────┐
  │  Compare Tasting Notes                  │
  ├──────────────────┬──────────────────────┤
  │  Note A          │  Note B              │
  │  2020 Chardonnay │  2019 Chardonnay     │
  ├──────────────────┼──────────────────────┤
  │  Appearance:     │  Appearance:         │
  │  Medium lemon    │  Pale lemon          │ ← Different (highlighted)
  │                  │                      │
  │  Nose:           │  Nose:               │
  │  Citrus, oak     │  Citrus, minerality  │ ← Partial match
  │                  │                      │
  │  Palate:         │  Palate:             │
  │  Full body,      │  Medium body,        │ ← Different
  │  high acidity    │  medium acidity      │
  └──────────────────┴──────────────────────┘
  [Export Comparison] [Save to Collection]
  ```
- **Technical Approach**:
  - Diff algorithm for text fields
  - Color coding: green (match), yellow (partial), red (different)
  - Responsive layout (stack on mobile)
- **Verification**:
  - [ ] Comparison renders correctly for various note types
  - [ ] Mobile experience usable
  - [ ] Export functionality works
- **Success Criteria**: Users find comparison feature valuable for learning

### Week 7: AI Sommelier Refinements

#### Task 2.6: Improve Intent Classification Coverage 🟡 P2
- **Owner**: Backend Developer
- **Duration**: 3 hours
- **File**: `pipelines/sommelier/advisor.py`
- **Current Limitation**: Chinese-only keyword matching
- **Enhancements**:
  1. Add English keywords for each intent category
  2. Handle mixed-language queries ("推荐一个Chardonnay")
  3. Improve multi-intent handling (currently takes first match)
  4. Add confidence scores to classification results
- **Example Expansion**:
  ```python
  INTENT_KEYWORDS = {
      'recommendation': ['推荐', 'suggest', 'what wine', 'which bottle'],
      'pairing': ['配餐', 'pairing', 'goes with', 'match food'],
      'service': ['侍酒', 'serving', 'decant', 'temperature'],
      'tasting': ['品鉴', 'tasting', 'smell', 'flavor profile'],
      'poetry': ['诗意', 'poetic', 'describe beautifully'],
      'label': ['酒标', 'label', 'read this', 'interpret']
  }
  ```
- **Verification**:
  - [ ] Test with bilingual query examples
  - [ ] Measure classification accuracy improvement
  - [ ] User feedback on recognition quality
- **Success Criteria**: Handles English and mixed-language queries gracefully

#### Task 2.7: Add Health & Safety Prompts 🟡 P2
- **Owner**: Frontend Developer + Legal Review
- **Duration**: 2 hours
- **File**: `apps/site/src/components/SommelierApp.tsx`
- **Scenarios Requiring Warnings**:
  1. Pregnancy detection → "孕期应避免饮酒"
  2. Medication interaction (cephalosporins, etc.) → "请咨询医生"
  3. Minor age indication → "未成年人禁止饮酒"
  4. Driving context → "切勿酒后驾车"
- **Implementation**:
  ```typescript
  const SAFETY_KEYWORDS = {
    pregnancy: ['怀孕', 'pregnant', '哺乳', 'breastfeeding'],
    medication: ['头孢', 'cephalosporin', '药物', 'medication', '吃药'],
    minor: ['16岁', '17岁', 'minor', 'underage'],
    driving: ['开车', 'driving', '驾车', '司机']
  };
  
  function checkSafetyWarnings(userInput: string): string[] {
    const warnings = [];
    for (const [category, keywords] of Object.entries(SAFETY_KEYWORDS)) {
      if (keywords.some(kw => userInput.includes(kw))) {
        warnings.push(getWarningMessage(category));
      }
    }
    return warnings;
  }
  ```
- **Legal Review**: Ensure warning language meets compliance requirements
- **Verification**:
  - [ ] Warnings trigger appropriately
  - [ ] Language is clear and non-judgmental
  - [ ] Legal team approves wording
- **Success Criteria**: Safety guidelines properly communicated to users

### Phase 2 Deliverables Checklist

- [ ] Task 2.1: Homepage redesigned with user journey focus
- [ ] Task 2.2: UserProfileSetup component implemented
- [ ] Task 2.3: Top 20 knowledge gaps filled
- [ ] Task 2.4: Entity resolution accuracy improved
- [ ] Task 2.5: Tasting comparison feature built
- [ ] Task 2.6: Intent classification expanded (bilingual)
- [ ] Task 2.7: Health & safety prompts added

### Phase 2 Exit Criteria

✅ **New users complete first learning path in <5 minutes**  
✅ **Homepage CTR improves by 30%+ (vs. baseline)**  
✅ **Intelligence relevance score >80% for featured items**  
✅ **Knowledge section depth matches professional resources**  
✅ **Entity resolution recall ≥70%**  

**Estimated Completion**: End of Week 7 (2027-01-28)

---

## Phase 3: Quality & Growth (Weeks 8-10)

### Objective
**"Polish for excellence"** — Achieve professional-grade visual design, accessibility compliance, and SEO optimization.

### Week 8: Visual System Overhaul

#### Task 3.1: Shift Color Palette to Cool Tones 🟡 P2
- **Owner**: UI/UX Designer + Frontend Developer
- **Duration**: 3 hours (design) + 4 hours (implementation)
- **Files**: 
  - `apps/site/src/styles/tokens.css` (update variables)
  - All component files using color classes
- **Current Problem**: Ivory/parchment dominance creates "vintage wine cellar" feel conflicting with professional positioning
- **User Requirement**: "优先使用清爽白色和轻微冷灰中性色作为主要页面底色"
- **Proposed Palette**:
  ```css
  :root {
    /* Neutrals — cool tones */
    --color-background: #FFFFFF;        /* Pure white */
    --color-surface: #F9FAFB;           /* Gray-50 */
    --color-surface-alt: #F3F4F6;       /* Gray-100 */
    --color-border: #E5E7EB;            /* Gray-200 */
    
    /* Brand colors — preserved */
    --color-vine: #4F8066;              /* Primary green (keep) */
    --color-vine-dark: #3E6350;         /* Darker variant (keep) */
    --color-vine-light: #6B9F82;        /* New lighter variant */
    
    --color-gold: #D4AF37;              /* Muted champagne gold */
    --color-gold-light: #E8C547;        /* Lighter accent */
    
    /* Text colors */
    --color-ink: #1F2937;               /* Gray-900 (slightly darker) */
    --color-ink-muted: #6B7280;         /* Gray-500 */
    
    /* Semantic colors */
    --color-success: #10B981;           /* Emerald-500 */
    --color-warning: #F59E0B;           /* Amber-500 */
    --color-error: #EF4444;             /* Red-500 */
  }
  ```
- **Migration Strategy**:
  1. Update token definitions first
  2. Run visual regression tests (if available) or manual screenshot comparison
  3. Adjust individual components as needed
  4. Verify contrast ratios meet WCAG AA standards
- **Verification**:
  - [ ] Visual consistency across all pages
  - [ ] Contrast ratios ≥4.5:1 for normal text
  - [ ] Brand identity preserved (vine green + gold accents)
  - [ ] User feedback positive on new aesthetic
- **Success Criteria**: Professional, modern appearance without losing warmth

#### Task 3.2: Component Library Extraction 🟡 P2
- **Owner**: Frontend Developer
- **Duration**: 6 hours
- **Goal**: Extract reusable components for consistency + maintainability
- **Components to Extract**:
  - `RegionCard` — Used in Atlas, Knowledge, Homepage
  - `WineryCard` — Used in Atlas, Network
  - `KnowledgeCard` — Used in Knowledge listing pages
  - `SignalCard` — Used in Radar listings
  - `VariableCard` — Used in 12 Variables framework
  - `TastingRecordCard` — Used in Discovery/TastingLab
  - `EmptyState` — Consistent empty state messaging
  - `Pagination` — Standardized pagination controls
- **Benefits**:
  - DRY principle (Don't Repeat Yourself)
  - Easier to update styles globally
  - Faster feature development
  - Better consistency
- **Verification**:
  - [ ] All instances replaced with new components
  - [ ] Visual regression tests pass
  - [ ] No functionality broken
- **Success Criteria**: Codebase more maintainable, faster future development

### Week 9: Accessibility & Performance

#### Task 3.3: WCAG 2.1 AA Compliance Audit 🟡 P2
- **Owner**: QA Engineer + Frontend Developer
- **Duration**: 6 hours
- **Tools**: axe DevTools, WAVE, Lighthouse accessibility audit
- **Checklist**:
  - [ ] Semantic HTML (proper heading hierarchy, landmark regions)
  - [ ] Keyboard navigation (all interactive elements reachable)
  - [ ] Focus indicators visible (outline on focused elements)
  - [ ] Color contrast ratios ≥4.5:1 (normal text), ≥3:1 (large text)
  - [ ] Image alt text descriptive and accurate
  - [ ] Form labels associated with inputs
  - [ ] ARIA attributes used correctly (aria-expanded, aria-current, etc.)
  - [ ] Screen reader compatibility tested (NVDA/JAWS)
  - [ ] Skip links provided ("Skip to main content")
  - [ ] Language attribute set (`<html lang="zh-CN">`)
- **Critical Fixes Required**:
  1. Add skip link to BaseLayout
  2. Ensure all buttons have accessible names
  3. Fix any color contrast violations found
  4. Add ARIA labels to icon-only buttons
- **Verification**:
  - [ ] Automated audits pass (axe, WAVE)
  - [ ] Manual keyboard testing completed
  - [ ] Screen reader smoke test performed
- **Success Criteria**: Zero critical accessibility violations

#### Task 3.4: Performance Optimization Sprint 🟡 P2
- **Owner**: Frontend Developer
- **Duration**: 8 hours total
- **Targets**:
  - Reduce JS bundle from ~450KB → <300KB gzipped
  - Improve Lighthouse performance score to >90
  - Optimize image loading (WebP + lazy loading)
- **Optimization Tasks**:
  1. **Code Splitting** (2h):
     - Lazy-load SommelierApp (largest component)
     - Dynamic import for MapLibre (only on Atlas page)
  2. **Image Optimization** (2h):
     - Convert JPEG/PNG to WebP with fallbacks
     - Implement responsive images (`srcset`, `sizes`)
     - Add lazy loading attribute
  3. **Font Subsetting** (2h):
     - Subset Chinese fonts to top 3,000 characters
     - Use `font-display: swap` for better perceived performance
  4. **Tailwind Purge** (1h):
     - Enable JIT mode with proper content configuration
     - Remove unused utility classes
  5. **Caching Headers** (1h):
     - Configure aggressive caching for static assets
     - Set appropriate Cache-Control headers
- **Verification**:
  - [ ] Lighthouse score improves by ≥10 points
  - [ ] Bundle size reduced by ≥30%
  - [ ] Page load times improved measurably
- **Success Criteria**: Lighthouse Performance >90, Best Practices >90

### Week 10: SEO & Structured Data

#### Task 3.5: Add Comprehensive Structured Data 🟡 P2
- **Owner**: Frontend Developer + SEO Specialist
- **Duration**: 4 hours
- **File**: `apps/site/src/layouts/BaseLayout.astro`
- **Schema Types to Add**:
  ```json
  {
    "@context": "https://schema.org",
    "@type": "WebSite",
    "name": "uWine",
    "url": "https://zhubao315.github.io/uWine/",
    "potentialAction": {
      "@type": "SearchAction",
      "target": "https://zhubao315.github.io/uWine/search?q={search_term_string}",
      "query-input": "required name=search_term_string"
    }
  }
  ```
  ```json
  {
    "@context": "https://schema.org",
    "@type": "Organization",
    "name": "uWine",
    "url": "https://zhubao315.github.io/uWine/",
    "logo": "https://zhubao315.github.io/uWine/logo.png",
    "sameAs": []  // Add social profiles when available
  }
  ```
  ```json
  {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": [/* Generated dynamically per page */]
  }
  ```
- **Implementation Notes**:
  - Use JSON-LD format (preferred by Google)
  - Validate with Google Rich Results Test
  - Only add schemas for content that actually exists
  - Don't fabricate reviews/ratings/events
- **Verification**:
  - [ ] All pages pass Rich Results Test
  - [ ] No errors in Search Console after indexing
  - [ ] Breadcrumbs display correctly in SERPs
- **Success Criteria**: Enhanced search appearance, improved click-through rates

#### Task 3.6: SEO Technical Audit & Fixes 🟡 P2
- **Owner**: SEO Specialist
- **Duration**: 3 hours
- **Checklist**:
  - [ ] Canonical URLs added to all pages (prevent duplicate content)
  - [ ] Meta descriptions unique and compelling (150-160 chars)
  - [ ] Title tags optimized (50-60 chars, keyword-rich)
  - [ ] H1 tags present and unique per page
  - [ ] Internal linking structure logical (silo architecture)
  - [ ] Sitemap.xml submitted to Google Search Console
  - [ ] Robots.txt configured correctly
  - [ ] Open Graph tags complete (og:title, og:description, og:image)
  - [ ] Twitter Card tags added
  - [ ] 404 page helpful (suggests popular content)
- **Verification**:
  - [ ] Crawl site with Screaming Frog or similar
  - [ ] Fix any critical SEO issues found
  - [ ] Monitor Search Console for errors
- **Success Criteria**: Technical SEO fundamentals solid

### Phase 3 Deliverables Checklist

- [ ] Task 3.1: Color palette shifted to cool tones
- [ ] Task 3.2: Component library extracted
- [ ] Task 3.3: WCAG 2.1 AA compliance achieved
- [ ] Task 3.4: Performance optimization complete (Lighthouse >90)