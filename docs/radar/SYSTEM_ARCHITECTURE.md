# Wine Radar Intelligence System Architecture

**Last updated**: 2026-12-20  
**Status**: Production-ready with automated daily collection

## Overview

The Wine Radar system is a multi-layered intelligence pipeline that collects, verifies, grades, and analyzes wine industry news from curated RSS sources. All collected items remain in `status=pending` state — they are leads for human review, not verified facts.

## Pipeline Stages

### 1. Collection (`pipelines/intelligence.py`)

**Input**: Configured RSS sources in `data/sources/registry.yaml`  
**Output**: Daily archives + rolling latest window

**Process**:
- Fetch RSS feeds from 6 configured sources
- Parse and normalize items (title, summary, URL, publication date)
- Apply relevance filters (source-specific gates for discovery feeds)
- Entity tagging using alias index from seed data
- Deduplication via content hash + seen-state tracking, plus cross-source dedupe:
  canonical URL, publisher-suffix-normalised title, and near-title similarity
  (CJK-safe char-bigram / word Jaccard ≥ 0.72; curated sources beat discovery feeds)
- Date validity gate: missing / invalid / future (+2h tolerance) / older than the
  7-day window is rejected at collection time
- Generate Markdown reports

**Current sources**:
- Decanter (curated wine magazine, 95 credibility)
- Jancis Robinson (Master of Wine authority, 98 credibility)
- Winefolly (wine education platform, 90 credibility)
- OIV (International Organisation of Vine and Wine, 100 credibility)
- Google News Ningxia (discovery feed, 70 credibility)
- Google News China Wine (discovery feed, 65 credibility)

**Controls**:
- Per-source cap: 12 items
- Daily cap: 60 items
- Latest window cap: 150 items
- Seen-state cap: 5,000 hashes

### 1b. Quality Governance (`pipelines/radar_quality.py`)

**Output**: `data/intelligence/quality-report.json` + `docs/radar/quality-report.md`

Deterministic checks over the rolling latest window:
- **Duplicates**: canonical URL / normalised title / near-title clusters with explicit keeper and removed ids
- **Dates**: `published_at` present, parseable, not future, inside the 7-day window
- **Summaries**: `summary_zh` requires `【内容摘要】` + `【uWine 专业分析】`, ≥ 60 chars, no placeholder labels
- **Status vs tier**: signal tier S1–S4 (content attribute) and verification status
  `pending/verified/disputed/retracted` (workflow attribute) are independent fields
- **Source badges**: source type + authority level A/B/C come from `data/sources/registry.yaml`

Run `python3 -m pipelines.cli radar-quality` to regenerate the report,
`--fix` to remove stale/invalid/duplicate archive entries first, or `--check`
to fail the command when any gate does not pass.

### 2. Verification (`pipelines/intelligence_verification.py`)

**Input**: Collected items  
**Output**: Verified items with confidence scores + verification report

**Checks performed**:
- **URL validity**: Scheme and domain parsing, trusted domain whitelist (9 domains)
- **Title quality**: Suspicious pattern detection (clickbait, excessive punctuation, ALL CAPS)
- **Summary quality**: Empty/truncated/too-short indicators
- **Entity consistency**: Wine content without entity tags flagged

**Scoring**:
- Confidence: 0-100 based on weighted check failures
- Status assignment:
  - `verified`: confidence ≥ 80
  - `needs_review`: confidence 60-79
  - `flagged`: confidence < 60

**Output files**:
- `graded-latest.json`: Items with verification metadata
- `verification-report.json`: Summary statistics + flagged items for review

### 3. Grading (`pipelines/intelligence_grading.py`)

**Input**: Verified items  
**Output**: Graded items with recommendation scores + daily digest

**Multi-dimensional scoring**:
- **Source credibility** (35% weight): Based on source tier (OIV=100, Jancis Robinson=98, Decanter=95, etc.)
- **Entity relevance** (25% weight): Entity type weights (region=10, appellation=9, country=8, winery=7, grape=6) + diversity bonus
- **Content richness** (20% weight): Title length, summary length, Chinese translation quality
- **Recency** (20% weight): Time decay from publication date (<12h=100, <24h=90, etc.)

**Grade assignment**:
- A: recommendation_score ≥ 85
- B: recommendation_score ≥ 70
- C: recommendation_score ≥ 55
- D: recommendation_score < 55

**Output files**:
- `graded-latest.json`: All items sorted by recommendation score
- `daily-digest.json`: Top 10 recommendations + statistics (grade distribution, unique entities, top sources)

### 4. Trend Analysis (`pipelines/intelligence_trends.py`)

**Input**: Recent daily archives (7-day window)  
**Output**: Trend report with coverage gap identification

**Analyses performed**:
- **Entity trends**: Frequency tracking, emerging topic detection (recent spike vs baseline)
- **Source diversity**: Shannon diversity index, publisher distribution
- **Quality patterns**: Grade distribution, average confidence, entity coverage rates
- **Coverage gaps**: Missing/undercovered major wine regions

**Output file**:
- `trend-report.json`: Comprehensive analysis + actionable recommendations

## Automation

### GitHub Actions Workflow (`.github/workflows/radar-collect.yml`)

**Schedule**: Every 3 hours (`0 */3 * * *` UTC, 8 runs/day)  
**Trigger**: Scheduled + manual dispatch available  
**Single writer**: GitHub Actions is the sole collector; the local host cron
(`scripts/daily_update.sh`) only mirrors `origin/main` and rebuilds Docker.

**Steps**:
1. Checkout code
2. Setup Python 3.11
3. Install dependencies (pyyaml, jsonschema)
4. Validate registry and data (fail fast)
5. Collect daily intelligence
6. Validate collected output + run tests
7. Commit and push to main (with retry logic)

**Recent fix**: Simplified from PR-based workflow to direct commit after discovering GitHub's 60-day inactivity policy for scheduled workflows. Direct commit is more reliable for automated daily collection.

### Manual Execution

```bash
# Collect today's intelligence
python3 -m pipelines.cli collect

# Dry-run (preview without writing)
python3 -m pipelines.cli collect --dry-run

# Collect specific date
python3 -m pipelines.cli collect --date 2026-12-17
```

## Output Files

All outputs in `data/intelligence/`:

| File | Purpose | Update Frequency |
|------|---------|------------------|
| `latest.json` | Rolling 7-day window of all items | Daily |
| `seen.json` | Deduplication state (content hashes) | Daily |
| `daily/YYYY-MM-DD.json` | Daily archive | Daily |
| `graded-latest.json` | Items with grade + verification metadata | Daily |
| `daily-digest.json` | Top 10 recommendations + stats | Daily |
| `verification-report.json` | Quality check summary | Daily |
| `trend-report.json` | 7-day trend analysis | Daily |

Markdown reports in `docs/radar/`:

| File | Purpose |
|------|---------|
| `daily-YYYY-MM-DD.md` | Human-readable daily digest |
| `daily-latest.md` | Most recent daily report |
| `weekly-latest.md` | Weekly summary report |

## Governance Rules

1. **All collected items remain `status=pending`**: They are leads, not verified facts
2. **No automatic promotion to signals**: Human review required before publishing
3. **Source attribution mandatory**: Every item links to original publisher
4. **Chinese translations provided**: Title, excerpt, and summary in Chinese for accessibility
5. **Entity tagging optional but encouraged**: Improves searchability and trend analysis

## Quality Metrics (Current State)

**Collection** (2026-12-17):
- 12 new items from 6 sources
- All sources operational (0 errors)
- Average 30 items fetched per run, 12 kept after filtering

**Verification**:
- Average confidence: 81.7
- Status distribution: 100% verified (≥80 confidence)
- Flagged items: 0

**Grading**:
- Grade distribution: Primarily C (55-70 range) due to moderate entity coverage
- Top recommendation score: 62
- Average entities per item: 1.2

**Trends** (7-day window, 117 items):
- Top entities: France, Champagne, New Zealand, Bordeaux, Italy
- Emerging topic: Helan Mountain East Foothills/Ningxia
- Source diversity score: Moderate (6 active sources)
- Coverage gaps identified for editorial planning

## Troubleshooting

### Workflow Not Running

**Symptom**: Scheduled workflow shows `total_count=0` in GitHub Actions

**Cause**: GitHub disables scheduled workflows after 60 days without repository activity

**Solution**: 
1. Manually trigger via `workflow_dispatch` (Actions tab → Radar daily collect → Run workflow)
2. Or commit any change to reactivate the schedule
3. Workflow now uses direct commit instead of PR creation for reliability

### Source Fetch Failures

**Symptom**: Source report shows `"ok": false` with error message

**Diagnosis**:
```bash
python3 -m pipelines.cli collect --dry-run  # Check which sources fail
```

**Common causes**:
- RSS feed URL changed (update `data/sources/registry.yaml`)
- Network timeout (retry logic in workflow handles transient failures)
- Feed temporarily unavailable (will recover on next run)

### Low Quality Scores

**Symptom**: Many items graded D or flagged in verification

**Diagnosis**:
```bash
cat data/intelligence/verification-report.json | jq '.flagged_items'
cat data/intelligence/trend-report.json | jq '.recommendations'
```

**Solutions**:
- Add more trusted sources to improve source diversity
- Review relevance filters if too many irrelevant items collected
- Check entity alias index if entity coverage is low

## Future Enhancements

1. **Web integration**: Display graded/recommended items on website with visual indicators
2. **Alerting**: Notify when sources fail or quality drops below threshold
3. **Advanced NER**: Replace keyword-based entity tagging with named entity recognition
4. **Sentiment analysis**: Track tone shifts across regions/topics
5. **Social media integration**: Extend beyond RSS to Twitter/X, LinkedIn for wine industry news

## Maintenance

**Weekly**:
- Review verification report for flagged items
- Check trend report for emerging topics and coverage gaps
- Monitor source health (any persistent failures?)

**Monthly**:
- Update trusted domain whitelist if new sources added
- Review and adjust grading weights based on editorial feedback
- Archive old daily files if storage becomes a concern

**Quarterly**:
- Comprehensive source audit (are all feeds still active?)
- Entity alias index refresh (add new regions/varieties from seed data updates)
- Performance review (collection time, output file sizes)

---

**System owner**: uWine editorial team  
**Technical contact**: See `AGENTS.md` for operational procedures
