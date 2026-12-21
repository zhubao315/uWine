import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  ERAS,
  evidenceSegments,
  evidenceSummary,
  eraOf,
  eraRangeLabel,
  buildHistoryOverview,
  type HistoryEventLite,
} from '../src/lib/history.ts';

const HERE = fileURLToPath(new URL('.', import.meta.url));
const data = JSON.parse(readFileSync(resolve(HERE, '../../../data/seed/history.json'), 'utf8')) as {
  events: HistoryEventLite[];
};
const EVENTS = data.events;

describe('era boundaries', () => {
  it('assigns years to half-open ranges', () => {
    assert.equal(eraOf(-8000)?.id, 'ancient');
    assert.equal(eraOf(-500)?.id, 'classical');
    assert.equal(eraOf(499)?.id, 'classical');
    assert.equal(eraOf(500)?.id, 'medieval');
    assert.equal(eraOf(1500)?.id, 'early-modern');
    assert.equal(eraOf(1899)?.id, 'early-modern');
    assert.equal(eraOf(1900)?.id, 'modern');
    assert.equal(eraOf(2100), null);
  });

  it('labels ranges in BCE/CE', () => {
    assert.equal(eraRangeLabel(ERAS[0]), '前 8000 – 前 500 年');
    assert.equal(eraRangeLabel(ERAS[4]), '1900 – 2100 年');
  });
});

describe('history overview', () => {
  const overview = buildHistoryOverview(EVENTS);

  it('keeps every event', () => {
    assert.equal(overview.total, EVENTS.length);
    assert.deepEqual(overview.byScope, { world: 10, china: 7 });
    const assigned = overview.eras.reduce((n, e) => n + e.world.length + e.china.length, 0);
    assert.equal(assigned, EVENTS.length);
  });

  it('sorts each lane chronologically', () => {
    for (const era of overview.eras) {
      for (const lane of [era.world, era.china]) {
        const years = lane.map((e) => e.year_sort);
        assert.deepEqual(years, [...years].sort((a, b) => a - b));
      }
    }
  });

  it('evidence counts sum to lane totals', () => {
    for (const era of overview.eras) {
      for (const scope of ['world', 'china'] as const) {
        const counts = era.byScopeEvidence[scope];
        const sum = Object.values(counts).reduce((a, b) => a + b, 0);
        assert.equal(sum, era[scope].length, `${era.id}/${scope}`);
      }
    }
  });

  it('is deterministic', () => {
    assert.deepEqual(buildHistoryOverview(EVENTS), overview);
  });
});

describe('evidence helpers', () => {
  it('summarizes in stable order', () => {
    assert.equal(evidenceSummary({ 文献记载: 2, 学术推断: 1 }), '文献 2 · 推断 1');
    assert.equal(evidenceSummary({}), '');
  });

  it('builds percentages that sum to 100', () => {
    const segs = evidenceSegments({ 考古证据: 1, 文献记载: 2, 学术推断: 1 });
    assert.equal(segs.reduce((n, s) => n + s.pct, 0), 100);
    assert.equal(segs[0].type, '考古证据');
  });

  it('returns no segments for empty counts', () => {
    assert.deepEqual(evidenceSegments({}), []);
  });
});
