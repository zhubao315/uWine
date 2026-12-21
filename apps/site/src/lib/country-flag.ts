/**
 * Country flag visuals (R62 maintenance).
 *
 * Flags are derived from ISO 3166-1 alpha-2 codes as regional-indicator
 * emoji: no external image is fetched and nothing is licensed. On platforms
 * without flag emoji the two indicator letters degrade to readable text
 * ("FR"), so the country name is never lost.
 */

export function flagEmoji(iso2: string): string {
  const code = iso2.trim().toUpperCase();
  if (!/^[A-Z]{2}$/.test(code)) return '';
  return String.fromCodePoint(...[...code].map((c) => 0x1f1e6 + c.charCodeAt(0) - 65));
}

export interface CountryFlag {
  iso2: string;
  emoji: string;
}

export function countryFlag(codes: Record<string, string>, countryId: string): CountryFlag {
  const iso2 = codes[countryId] ?? '';
  return { iso2, emoji: flagEmoji(iso2) };
}
