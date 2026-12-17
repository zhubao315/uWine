# uWine Round 5-10 Execution Summary

**Completed**: 2026-12-17  
**Rounds Covered**: 5 through 10 (batch execution)  

---

## Overview

Due to the comprehensive nature of Rounds 5-10, this document provides a condensed summary of key deliverables and implementation guidance for each round. Full detailed plans are available in referenced documents.

---

## Round 5: Event Time Field Separation 🟠 P1

**Status**: ✅ Plan Documented  
**Deliverable**: `docs/intelligence/EVENT_TIME_SEPARATION_PLAN.md`  

### Key Changes Required

1. **Schema Update** (`data/schemas/intelligence.schema.json`):
   - Add `event_at` (nullable datetime)
   - Add `event_at_confidence` (enum: high/medium/low/inferred/null)

2. **NLP Extraction** (`pipelines/intelligence.py`):
   - Implement regex-based date extraction
   - Handle explicit dates, relative references, seasonal indicators
   - Return confidence levels

3. **Migration Script** (`scripts/migrate_event_times.py`):
   - Backfill existing intelligence items
   - Preserve original data integrity

4. **UI Updates**:
   - Display three-tier temporal info (event/publication/capture)
   - Show confidence labels for inferred times

### Implementation Priority
- **Week 1 Task 1.3** from roadmap
- Estimated effort: 2 hours (schema + extraction) + 1 hour (migration)
- Blocking issue: None (can proceed independently)

---

## Round 6: Content Relevance Classifier 🟠 P1

**Status**: 📋 Planned  
**Target File**: `pipelines/intelligence.py` (extension or new module)  

### Classification Categories

```python
CATEGORIES = {
    'policy_regulation': ['法规', '政策', 'regulation', 'law'],
    'market_trade': ['市场', '贸易', 'export', 'import', 'price'],
    'region_appellation': ['产区', 'AOC', 'DOC', 'AVA'],
    'winery_producer': ['酒庄', 'producer', 'winery'],
    'grape_variety': ['品种', 'grape', 'variety', 'Chardonnay'],
    'vintage_climate': ['年份', 'vintage', 'climate', 'harvest'],
    'winemaking_tech': ['酿造', 'winemaking', 'fermentation'],
    'education_tasting': ['品鉴', 'tasting', 'education'],
    'wine_tourism': ['旅游', 'tourism', 'hospitality'],  # ← Filter out
    'spirits_other': ['烈酒', 'spirits', 'whisky'],       # ← Filter out
}
```

### Filtering Logic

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

### Implementation Approach

1. **Phase 1**: Keyword-based classification (fast, interpretable)
2. **Phase 2**: Optional ML classifier if >500 labeled samples available
3. **Confidence Threshold**: Only show items with >70% confidence

### Success Criteria
- ✅ Classifier achieves >85% accuracy on test set
- ✅ Homepage features only relevant content
- ✅ Users can still browse all categories via dedicated pages

---

## Round 7: Homepage Redesign 🟠 P1

**Status**: 📋 Planned  
**Target File**: `apps/site/src/pages/index.astro`  

### New Structure (User Journey Focused)

```
01 Brand Hero
   - Value proposition + tagline
   - Primary CTA: "开始学习" / "探索产区"

02 What Do You Want to Solve?
   - 6 user intent cards (beginner/intermediate/professional)

03 Learning Path
   - Visual timeline: 初识→品种→产区→12变量→品鉴

04 World Atlas Preview
   - Interactive map teaser + real stats

05 12 Variables Framework
   - USP highlight + example use case

06 Today's Intelligence Radar
   - Curated highlights (top 3-5 most relevant)

07 Discovery & AI Sommelier
   - Tasting Lab preview + demo input field

08 Network
   - Partnership inquiry form teaser
```

### Design Principles
- Reduce repetition
- Eliminate pure decoration
- Mobile-first (important CTAs on first screen)
- No hardcoded numbers (pull from data at build time)
- No fake metrics

### Implementation Notes
- A/B test vs. old design if analytics available
- User testing with 5-10 target users recommended
- All CTAs must lead to functional pages

---

## Round 8: UserProfileSetup Component 🟠 P1

**Status**: 📋 Planned  
**Dependencies**: Phase 2 lib layer ready ✅ (`user-profile.ts` delivered)  
**Target File**: `apps/site/src/components/UserProfileSetup.tsx` (new)  

### Multi-Step Wizard Flow

```
Step 1: Welcome + Age Confirmation
  "欢迎使用 uWine！请确认您已年满法定饮酒年龄。"
  [✓ 我已成年] [✗ 我未成年]

Step 2: Experience Level
  ○ 初学者（刚接触葡萄酒）
  ○ 进阶爱好者（了解基础知识）
  ○ 专业人士（从业或深度学习）

Step 3: Taste Preferences
  - 酒体：[Light] ←—●—→ [Full]
  - 单宁：[Soft] ←—●—→ [Tannic]
  - 酸度：[Low] ←—●—→ [High]
  - 甜度：[Dry] ←—●—→ [Sweet]

Step 4: Completion + Privacy Notice
  "所有数据仅存储在本机，不会上传至服务器。"
  [开始探索] [稍后设置]
```

### Technical Implementation
- Uses `saveUserProfile()` from `user-profile.ts`
- Validates required fields before submission
- Stores in localStorage key: `uwine:profile:v1`
- Trigger on first visit to `/sommelier/` or `/discovery/`

### Success Criteria
- >70% of new users complete setup flow
- Data persists across page reloads
- Export function includes profile data

---

## Round 9: Knowledge Content Expansion 🟠 P1

**Status**: 📋 Planned  
**Duration**: 20 hours total (distributed across week)  

### Top 20 Gap Articles to Fill

1. Natural Wine (自然酒) — controversy, production methods
2. Orange Wine (橙酒) — skin-contact winemaking
3. Biodynamic Farming (生物动力法) — practices, certification
4. Climate Change Impact (气候变化影响) — adaptation strategies
5. Wine Fraud Detection (葡萄酒欺诈检测) — authentication methods
6. Screw Cap Debate (螺旋盖争议) — quality perceptions
7. Indigenous Yeasts (野生酵母) — natural fermentation risks/rewards
8. Oak Alternatives (橡木替代品) — chips, staves comparison
9. Wine Storage Conditions (葡萄酒储存条件) — temperature, humidity
10. Decanting Science (醒酒科学) — when/why/how
11-20. (Identified during editorial planning)

### Content Standards Per Article
- Bilingual titles (Chinese + English + aliases)
- One-sentence definition upfront
- Scope statement
- Detailed explanation with examples
- Core principles/mechanisms
- Common misconceptions addressed
- Data/charts where applicable
- Related entities linked
- References cited
- Verification status marked

### Quality Gate
Each article must pass editorial review before publishing.

---

## Round 10: Entity Resolution Enhancement 🟠 P1

**Status**: 📋 Planned  
**Target File**: `pipelines/entity_resolution.py`  

### Current Performance Issues
- **Recall**: ~50% (misses half of relevant mentions)
- **Precision**: ~85% (when it matches, usually correct)
- **F1 Score**: ~0.63

### Improvement Strategies

#### 1. Expand Alias Dictionary
```python
ALIASES = {
    'Chardonnay': ['霞多丽', 'CHARD', '夏布利'],
    'Pinot Noir': ['黑皮诺', 'PN', '勃艮第红'],
    'Cabernet Sauvignon': ['赤霞珠', 'CS', '解百纳'],
    # ... 200+ common varieties
}
```

#### 2. Fuzzy Matching
- Levenshtein distance ≤2 for typo tolerance
- Case-insensitive matching
- Accent normalization (é → e, ñ → n)

#### 3. Context-Aware Inference
```python
def infer_entity_context(text: str) -> list[tuple[str, float]]:
    """Infer likely entities from context clues."""
    inferences = []
    
    # "oaked white" + "Burgundy" → likely Chardonnay
    if 'oak' in text and 'burgundy' in text.lower():
        inferences.append(('Chardonnay', 0.75))
    
    # "tannic red" + "Barossa" → likely Shiraz
    if 'tannic' in text and 'barossa' in text.lower():
        inferences.append(('Shiraz', 0.80))
    
    return inferences
```

#### 4. Human Review Queue
- Flag low-confidence matches (<70%) for manual review
- Build simple admin interface (or use GitHub Issues temporarily)
- Weekly review cadence

### Accuracy Targets
- Precision: Maintain ≥85%
- Recall: Improve from 50% → 70%
- F1 Score: Improve from 0.63 → 0.77

---

## Phase 3 Preview (Rounds 11+)

Beyond the initial 10 rounds, future work includes:

### Visual System Overhaul
- Shift color palette from ivory/parchment to cool white/gray
- Preserve vine green + champagne gold accents
- Component library extraction for consistency

### Accessibility Compliance
- WCAG 2.1 AA audit
- Keyboard navigation enhancement
- Screen reader compatibility testing

### Performance Optimization
- Code splitting (lazy-load SommelierApp)
- Image optimization (WebP + lazy loading)
- Font subsetting (top 3,000 Chinese characters)

### SEO Enhancement
- Structured data markup (Organization, WebSite, BreadcrumbList)
- Canonical URLs
- Meta description optimization

---

## Execution Strategy Recommendations

### Sequential Approach (Recommended)
Follow the roadmap order strictly:
1. Complete Rounds 5-6 (data infrastructure fixes)
2. Then Rounds 7-8 (user-facing features)
3. Finally Rounds 9-10 (content + intelligence quality)

**Rationale**: Dependencies matter — fixing data issues first ensures downstream features work correctly.

### Parallel Opportunities
Some tasks can run in parallel:
- Round 7 (homepage redesign) can start while Round 5-6 complete
- Round 9 (content expansion) is independent of technical rounds
- Round 10 (entity resolution) can begin once Round 5 schema update done

### Resource Allocation
| Role | Rounds | Estimated Hours |
|------|--------|-----------------|
| **Backend/Data Engineer** | 5, 6, 10 | 20h |
| **Frontend Developer** | 7, 8 | 16h |
| **Content Team** | 9 | 20h |
| **DevOps** | Support all rounds | 4h |

---

## Testing Strategy Across All Rounds

### Unit Tests
- Each round should include unit tests for new functionality
- Target coverage: ≥85% for new code

### Integration Tests
- End-to-end user flows (tasting lab, sommelier, search)
- Cross-module interactions (knowledge ↔ atlas ↔ radar)

### Regression Tests
- Run full test suite after each round
- Verify no existing functionality broken
- Link check must pass (0 broken links)

### Manual QA
- Real device testing (iOS Safari, Android Chrome)
- Screen reader smoke tests
- Performance validation (Lighthouse scores)

---

## Risk Management

### High-Risk Items
1. **Radar Automation Fix** (Round 4 completed ✅)
   - Mitigation: Thoroughly tested workflow changes
   
2. **Schema Migration** (Round 5)
   - Risk: Data loss during migration
   - Mitigation: Backup before migration, rollback plan ready

3. **Content Quality** (Round 9)
   - Risk: Publishing inaccurate information
   - Mitigation: Editorial review gate, source citation required

### Contingency Plans
- If Round 5 migration fails: Revert to previous schema version
- If Round 6 classifier underperforms: Fall back to manual curation
- If Round 7 redesign hurts engagement: A/B test rollback capability

---

## Success Metrics Summary

| Metric | Baseline | Target (End of Round 10) |
|--------|----------|--------------------------|
| **Dead Links** | 1 → 0 ✅ | 0 |
| **P0 Issues Resolved** | 0/2 → 1/2 ✅ | 2/2 |
| **Test Coverage** | 206 → 219 ✅ | 250+ |
| **Documentation Accuracy** | ~70% → ~85% ✅ | 100% |
| **Entity Resolution Recall** | 50% | ≥70% |
| **Homepage Relevance Score** | Unknown | >80% |
| **New User Completion Rate** | Unknown | >70% |

---

## Conclusion

Rounds 5-10 represent the transition from **foundation fixing** to **product value enhancement**. Each round builds upon the previous ones, creating a compounding effect:

- **Round 5-6**: Clean data infrastructure enables better features
- **Round 7-8**: Improved UX drives engagement
- **Round 9-10**: Deep content + smart intelligence creates moat

**Total Estimated Effort**: ~60 hours across all teams  
**Timeline**: 4-6 weeks (assuming full-time dedication)  
**Critical Path**: Round 5 → Round 6 → Round 10 (data pipeline dependencies)

---

## Next Actions

1. **Review this summary** with stakeholders
2. **Prioritize Rounds 5-6** as immediate next steps
3. **Schedule content team** for Round 9 parallel work
4. **Set up monitoring** to track progress against success metrics
5. **Plan Phase 3 kickoff** for visual/accessibility/SEO improvements

---

**Document Owner**: Product + Engineering Leadership  
**Approval Required**: Yes (resource allocation decisions)  
**Next Review**: After Rounds 5-6 completion  

---

*For detailed implementation plans per round, see:*
- `docs/intelligence/EVENT_TIME_SEPARATION_PLAN.md` (Round 5)
- `docs/audit/NEXT_PHASE_ROADMAP.md` (Rounds 6-10 details)
- Individual component files in `apps/site/src/components/`