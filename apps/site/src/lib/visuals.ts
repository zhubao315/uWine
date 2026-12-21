/**
 * Shared visual vocabulary (R43).
 *
 * Glyph kinds are declared here rather than exported from the .astro
 * component: Astro frontmatter exports leak into the compiled module and
 * break the Vite build.
 */
export type GlyphKind =
  | 'knowledge'
  | 'explore'
  | 'intelligence'
  | 'sommelier'
  | 'tasting'
  | 'cellar'
  | 'network';
