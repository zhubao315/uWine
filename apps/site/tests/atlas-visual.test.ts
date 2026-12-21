import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { atlasPhotoCoverage, photoForEntity } from '../src/lib/atlas-visual.ts';
import type { RegionImage } from '../src/lib/data.ts';

const IMAGES: Record<string, RegionImage> = {
  'region-a': { thumb_url: 'https://example.test/a.jpg', license: 'CC BY-SA 4.0', credit: 'A' },
  'winery-x': { thumb_url: 'https://example.test/x.jpg', license: 'CC BY 4.0', credit: 'X' },
};

const ENTITIES = [
  { id: 'region-a', entity_type: 'region' },
  { id: 'appellation-b', entity_type: 'appellation' },
  { id: 'country-c', entity_type: 'country' },
  { id: 'winery-x', entity_type: 'winery' },
  { id: 'winery-y', entity_type: 'winery' },
];

describe('photo lookup', () => {
  it('returns the registered record or null, never a substitute', () => {
    assert.equal(photoForEntity('region-a', IMAGES)?.credit, 'A');
    assert.equal(photoForEntity('appellation-b', IMAGES), null);
    assert.equal(photoForEntity('winery-y', IMAGES), null);
  });
});

describe('photo coverage', () => {
  const coverage = atlasPhotoCoverage(ENTITIES, IMAGES);

  it('classifies entities by type', () => {
    assert.deepEqual(coverage.regions, { total: 2, withPhoto: 1 });
    assert.deepEqual(coverage.countries, { total: 1, withPhoto: 0 });
    assert.deepEqual(coverage.wineries, { total: 2, withPhoto: 1 });
  });

  it('keeps totals consistent', () => {
    assert.equal(coverage.total, ENTITIES.length);
    assert.equal(coverage.withPhoto, 2);
    assert.equal(coverage.withoutPhoto, 3);
    assert.equal(coverage.withPhoto + coverage.withoutPhoto, coverage.total);
    assert.equal(
      coverage.countries.withPhoto + coverage.regions.withPhoto + coverage.wineries.withPhoto,
      coverage.withPhoto,
    );
  });

  it('reports that registered images are external-only', () => {
    assert.equal(coverage.externalOnly, coverage.withPhoto);
  });

  it('does not mutate the registry', () => {
    assert.deepEqual(Object.keys(IMAGES).sort(), ['region-a', 'winery-x']);
  });
});
