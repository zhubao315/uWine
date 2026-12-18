/**
 * Regression tests for homepage Radar picks — the freshness/seam contract.
 *
 * Seam under test: `getHomePicks()` in src/lib/data.ts, the exact function
 * index.astro renders. These run against the REAL module (Node 24 native TS
 * type stripping), with injectable { now, items } for deterministic fixtures
 * plus one invariant pass over the live feed.
 *
 * Contract pinned here (see also docs/audit/RADAR_FRESHNESS_2026-12-18.md):
 *  1. published_at wins over captured_at for both the freshness filter and
 *     recency scoring — a rediscovered old article must not read as news
 *     just because today's crawl re-surfaced it (collection ≠ publication).
 *  2. captured_at is the fallback only when published_at is absent; undated
 *     items are kept (the Radar archive handles age presentation).
 *  3. The cutoff is inclusive at 30 days.
 *  4. Recency tiers order same-authority candidates: ≤2d > ≤7d > older.
 *  5. An item matching multiple perspectives appears in exactly one column —
 *     its highest-priority one (winery > merchant > enthusiast).
 *  6. Demoted categories (wine tourism, spirits-only) never reach the homepage.
 */
import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { getHomePicks, type IntelItem } from '../src/lib/data.ts';

const DAY = 86_400_000;
const NOW = Date.UTC(2026, 11, 18, 12, 0, 0); // fixed evaluation clock

function iso(daysAgo: number): string {
  return new Date(NOW - daysAgo * DAY).toISOString();
}

let seq = 0;
function mkItem(over: Partial<IntelItem> & { title?: string }): IntelItem {
  seq += 1;
  return {
    item_id: over.item_id ?? `fx-${seq}`,
    source_id: 'src-fixture', // unknown to SOURCE_WEIGHT → neutral 0.3 for all fixtures
    publisher: 'Fixture Press',
    title: over.title ?? 'Regional wine harvest report',
    url: `https://example.com/${over.item_id ?? seq}`,
    status: 'published',
    tier: 'B',
    ...over,
  };
}

function allPicks(picks: Record<string, IntelItem[]>): IntelItem[] {
  return Object.values(picks).flat();
}

describe('getHomePicks freshness seam', () => {
  it('excludes an old article rediscovered by a fresh crawl (published_at beats captured_at)', () => {
    // The 2021 retrospective re-crawled today: capture is fresh, publication is not.
    const stale = mkItem({ title: 'A 2021 wine guide retrospective', published_at: iso(45 * 30), captured_at: iso(0) });
    const picks = getHomePicks(3, { now: NOW, items: [stale] });
    assert.deepEqual(allPicks(picks), [], 'a 45-month-old publication must not appear as homepage news');
  });

  it('keeps a fresh article even when its capture is older (published_at drives scoring)', () => {
    const fresh = mkItem({ title: 'New harvest award announced', published_at: iso(1), captured_at: iso(10) });
    const picks = getHomePicks(3, { now: NOW, items: [fresh] });
    assert.equal(allPicks(picks).length, 1);
    assert.equal(allPicks(picks)[0].item_id, fresh.item_id);
  });

  it('falls back to captured_at when published_at is absent', () => {
    const recentCapture = mkItem({ title: 'Trade report without publication date', published_at: null, captured_at: iso(5) });
    const oldCapture = mkItem({ title: 'Undated item crawled long ago', published_at: null, captured_at: iso(45) });
    const picks = getHomePicks(3, { now: NOW, items: [recentCapture, oldCapture] });
    const ids = allPicks(picks).map((it) => it.item_id);
    assert.ok(ids.includes(recentCapture.item_id), 'captured 5 days ago stays');
    assert.ok(!ids.includes(oldCapture.item_id), 'captured 45 days ago is filtered');
  });

  it('keeps undated items (archive handles age presentation)', () => {
    const undated = mkItem({ title: 'Evergreen tasting note', published_at: null, captured_at: undefined });
    const picks = getHomePicks(3, { now: NOW, items: [undated] });
    assert.equal(allPicks(picks).length, 1);
  });

  it('treats the 30-day cutoff as inclusive', () => {
    const atCutoff = mkItem({ title: 'Boundary item exactly thirty days old', published_at: iso(30) });
    const pastCutoff = mkItem({ title: 'Boundary item thirty one days old', published_at: iso(31) });
    const picks = getHomePicks(3, { now: NOW, items: [atCutoff, pastCutoff] });
    const ids = allPicks(picks).map((it) => it.item_id);
    assert.ok(ids.includes(atCutoff.item_id), 'exactly 30 days is kept');
    assert.ok(!ids.includes(pastCutoff.item_id), '31 days is dropped');
  });

  it('orders same-authority candidates by recency tier (≤2d outranks ≤7d)', () => {
    const fresh = mkItem({ title: 'Fresh guide for tasting gifts', published_at: iso(1) });
    const older = mkItem({ title: 'Older guide for tasting gifts', published_at: iso(20) });
    const picks = getHomePicks(3, { now: NOW, items: [older, fresh] });
    assert.equal(picks.enthusiast[0].item_id, fresh.item_id, 'fresher item ranks first');
  });

  it('places a multi-perspective item in exactly one column (winery > merchant > enthusiast)', () => {
    // Title matches winery ('award'), merchant ('market') and enthusiast ('gift').
    const tri = mkItem({ title: 'Regional award lifts market gift guide picks', published_at: iso(1) });
    const picks = getHomePicks(3, { now: NOW, items: [tri] });
    const appearances = allPicks(picks).filter((it) => it.item_id === tri.item_id);
    assert.equal(appearances.length, 1, 'no cross-column duplication');
    assert.deepEqual(picks.winery.map((it) => it.item_id), [tri.item_id], 'highest-priority column wins');
    assert.equal(picks.merchant.length, 0);
    assert.equal(picks.enthusiast.length, 0);
  });

  it('excludes demoted categories (tourism, spirits) even when fresh and high-scoring', () => {
    const tourism = mkItem({ title: 'Wine tourism hotel resort itinerary guide', published_at: iso(0), entities: [{ id: 'region-x', name_zh: 'x', name_en: 'x' }, { id: 'region-y', name_zh: 'y', name_en: 'y' }] });
    const spirits = mkItem({ title: 'Whisky bar opens in the old quarter', published_at: iso(0) });
    const control = mkItem({ title: 'Export volumes rise for the harvest', published_at: iso(0) });
    const picks = getHomePicks(3, { now: NOW, items: [tourism, spirits, control] });
    const ids = allPicks(picks).map((it) => it.item_id);
    assert.ok(!ids.includes(tourism.item_id), 'wine tourism demoted');
    assert.ok(!ids.includes(spirits.item_id), 'spirits-only demoted');
    assert.ok(ids.includes(control.item_id), 'industry item passes');
  });
});

describe('getHomePicks live-feed invariant', () => {
  it('every pick from the real feed is fresh-or-undated and non-demoted', () => {
    // No fixtures: exercise the production path (Date.now + getIntelItemsAll).
    const picks = getHomePicks(3);
    for (const it of allPicks(picks)) {
      const ts = Date.parse(it.published_at ?? it.captured_at ?? '');
      if (Number.isFinite(ts)) {
        const ageDays = (Date.now() - ts) / DAY;
        assert.ok(ageDays <= 30.5, `${it.item_id} is ${ageDays.toFixed(1)}d old — freshness filter leaked`);
        assert.ok(ageDays >= -1, `${it.item_id} is dated >1d in the future — feed clock skew`);
      }
      const text = `${it.title ?? ''} ${it.summary_excerpt ?? ''}`.toLowerCase();
      for (const kw of ['tourism', 'whisky', 'resort']) {
        assert.ok(!text.includes(kw), `${it.item_id} carries demoted keyword "${kw}"`);
      }
    }
  });

  it('no item appears in two homepage columns on the live feed', () => {
    const picks = getHomePicks(3);
    const seen = new Set<string>();
    for (const it of allPicks(picks)) {
      assert.ok(!seen.has(it.item_id), `${it.item_id} duplicated across columns`);
      seen.add(it.item_id);
    }
  });
});