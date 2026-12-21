import type { JSX } from 'react';

export type SommelierGlyphKind =
  | 'recommend'
  | 'pairing'
  | 'service'
  | 'tasting'
  | 'poetry'
  | 'cellar'
  | 'label'
  | 'academy'
  | 'model';

/**
 * Original line-art glyphs for AI Sommelier capabilities and modes.
 * Decorative: every card already carries its label in text, so the SVG is
 * aria-hidden and never the only carrier of meaning.
 */
export function SommelierGlyph({
  kind,
  size = 26,
  className = 'text-sun-dark',
}: {
  kind: SommelierGlyphKind;
  size?: number;
  className?: string;
}) {
  const shapes: Record<SommelierGlyphKind, JSX.Element> = {
    recommend: (
      <>
        <circle cx="24" cy="24" r="13" />
        <path d="M24 8v5M24 35v5M8 24h5M35 24h5" opacity=".6" />
        <path d="m24 17 3.4 6.6 7.1 1-5.2 5 1.3 7-6.6-3.4-6.6 3.4 1.3-7-5.2-5 7.1-1L24 17Z" fill="currentColor" fillOpacity=".12" />
      </>
    ),
    pairing: (
      <>
        <path d="M15 8v10a4 4 0 0 0 8 0V8M19 8v6M19 22v18" />
        <path d="M34 8c-4 0-6 3-6 7 0 5 6 7 6 7s6-2 6-7c0-4-2-7-6-7Z" fill="currentColor" fillOpacity=".12" />
        <path d="M34 22v18M30 40h8" opacity=".7" />
      </>
    ),
    service: (
      <>
        <path d="M22 8h4v9l6 8c2 2.7.5 6-3 6.6V36h4v3H15v-3h4v-4.4c-3.5-.6-5-3.9-3-6.6l6-8V8Z" fill="currentColor" fillOpacity=".1" />
        <path d="M19 25h10" opacity=".6" />
        <circle cx="35" cy="13" r="1.2" fill="currentColor" stroke="none" />
        <circle cx="38" cy="19" r="1.2" fill="currentColor" stroke="none" />
        <circle cx="33" cy="20" r="1" fill="currentColor" stroke="none" opacity=".7" />
      </>
    ),
    tasting: (
      <>
        <circle cx="24" cy="24" r="14" />
        <circle cx="24" cy="24" r="8" opacity=".6" />
        <circle cx="24" cy="24" r="3" />
        <path d="M24 10v4M24 34v4M10 24h4M34 24h4M14 14l3 3M31 31l3 3M34 14l-3 3M17 31l-3 3" opacity=".55" />
      </>
    ),
    poetry: (
      <>
        <path d="M12 36c0-12 8-22 22-24-2 14-12 22-24 24" fill="currentColor" fillOpacity=".1" />
        <path d="M12 36c6-2 12-6 16-12" opacity=".7" />
        <path d="M36 30h5M38.5 27.5v5" opacity=".6" />
      </>
    ),
    cellar: (
      <>
        <rect x="11" y="10" width="26" height="28" rx="2" />
        <path d="M11 19h26M11 28h26" opacity=".55" />
        {[16, 24, 32].map((x) => (
          <g key={x}>
            <path d={`M${x - 1.5} 16v-2h3v2`} />
            <rect x={x - 2} y="16" width="4" height="5" rx="1" />
            <path d={`M${x - 1.5} 25v-2h3v2`} />
            <rect x={x - 2} y="25" width="4" height="5" rx="1" />
            <path d={`M${x - 1.5} 34v-2h3v2`} />
            <rect x={x - 2} y="34" width="4" height="5" rx="1" />
          </g>
        ))}
      </>
    ),
    label: (
      <>
        <path d="M11 10h18l10 10v18H11Z" />
        <circle cx="31" cy="19" r="2.6" />
        <path d="M18 23h10M18 28h10M18 33h7" opacity=".7" />
      </>
    ),
    academy: (
      <>
        <path d="M24 14c-4-3-9-4-14-3v22c5-1 10 0 14 3 4-3 9-4 14-3V11c-5-1-10 0-14 3Z" fill="currentColor" fillOpacity=".08" />
        <path d="M24 14v22" />
        <path d="M15 19h5M15 24h5M15 29h5M28 19h5M28 24h5" opacity=".6" />
      </>
    ),
    model: (
      <>
        <rect x="9" y="12" width="30" height="21" rx="4" />
        <path d="M17 38h14M24 33v5" opacity=".6" />
        <path d="M18 20h.01M24 20h.01M30 20h.01" strokeWidth="2.6" />
        <path d="M35 9l1.4 3.1L39.5 13l-3.1 1.4L35 17.5l-1.4-3.1L30.5 13l3.1-1.4L35 9Z" fill="currentColor" stroke="none" opacity=".7" />
      </>
    ),
  };
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 48 48"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.5"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
      data-sommelier-glyph={kind}
      className={className}
    >
      {shapes[kind]}
    </svg>
  );
}

/** Map a capability id from the exported payload to its glyph. */
export function capabilityGlyph(id: string): SommelierGlyphKind {
  if (id.startsWith('recommend')) return 'recommend';
  if (id.startsWith('pairing')) return 'pairing';
  if (id.startsWith('service')) return 'service';
  if (id.startsWith('poetry')) return 'poetry';
  if (id.startsWith('cellar')) return 'cellar';
  return 'model';
}
