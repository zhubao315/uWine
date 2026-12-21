import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { countryFlag, flagEmoji } from '../src/lib/country-flag.ts';

const HERE = fileURLToPath(new URL('.', import.meta.url));
const REPO = resolve(HERE, '../../..');
const codes = (
  JSON.parse(readFileSync(resolve(REPO, 'data/curated/country-codes.json'), 'utf8')) as {
    codes: Record<string, string>;
  }
).codes;

function countryIds(): string[] {
  const ids = new Set<string>();
  for (const f of readdirSync(resolve(REPO, 'data/seed')).filter((f) => /^(regions|appellations).*\.json$/.test(f))) {
    const data = JSON.parse(readFileSync(resolve(REPO, 'data/seed', f), 'utf8')) as {
      entities?: Array<{ id: string; entity_type: string }>;
    };
    for (const e of data.entities ?? []) if (e.entity_type === 'country') ids.add(e.id);
  }
  return [...ids].sort();
}

describe('flag emoji', () => {
  it('maps ISO codes to regional indicators', () => {
    assert.equal(flagEmoji('FR'), String.fromCodePoint(0x1f1eb, 0x1f1f7));
    assert.equal(flagEmoji('fr'), flagEmoji('FR'));
    assert.equal(flagEmoji('US'), String.fromCodePoint(0x1f1fa, 0x1f1f8));
    assert.equal(flagEmoji('CN'), String.fromCodePoint(0x1f1e8, 0x1f1f3));
  });

  it('returns an empty string for anything that is not two letters', () => {
    for (const bad of ['', 'F', 'FRA', '1A', 'F1', ' F ', '中国']) {
      assert.equal(flagEmoji(bad), '', JSON.stringify(bad));
    }
  });

  it('degrades to nothing rather than a wrong flag', () => {
    assert.deepEqual(countryFlag(codes, 'country-unknown'), { iso2: '', emoji: '' });
  });
});

describe('country code registry', () => {
  it('covers exactly the seeded countries', () => {
    assert.deepEqual(Object.keys(codes).sort(), countryIds());
    assert.equal(countryIds().length, 26);
  });

  it('uses unique, uppercase ISO codes', () => {
    const values = Object.values(codes);
    assert.equal(new Set(values).size, values.length);
    for (const code of values) assert.match(code, /^[A-Z]{2}$/);
  });

  it('uses the correct special codes', () => {
    assert.equal(codes['country-uk'], 'GB');
    assert.equal(codes['country-newzealand'], 'NZ');
    assert.equal(codes['country-southafrica'], 'ZA');
    assert.equal(codes['country-georgia'], 'GE');
  });

  it('every seeded country resolves to a non-empty flag', () => {
    for (const id of countryIds()) {
      const flag = countryFlag(codes, id);
      assert.equal(flag.iso2.length, 2, id);
      assert.ok(flag.emoji.length > 0, id);
    }
  });
});
