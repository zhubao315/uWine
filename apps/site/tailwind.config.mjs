/** @type {import('tailwindcss').Config} */
// Sunny Wine Intelligence tokens (docs/brand/design-tokens.md). Round-05:
// legacy aliases (burgundy/champagne/olive/graphite) removed after full
// class-name migration to the canonical palette below.
export default {
  content: ['./src/**/*.{astro,html,js,jsx,ts,tsx,md,mdx}'],
  theme: {
    extend: {
      colors: {
        // Canonical palette. Round-09 visual shift (2026-12-17): page surfaces
        // moved from warm cream/beige to cool white/light gray per product
        // direction — "清爽白色与轻冷灰，不要全站泛黄". Token NAMES are kept
        // (ivory/parchment) to avoid breaking 51+ class references; only the
        // values changed. Contrast vs ink and vine-dark verified at parity or
        // better (see docs/brand/design-tokens.md).
        ivory: '#F8F9FA',      // page background — cool near-white (was #FFF8EC)
        parchment: '#EEF1F0',  // secondary surface — cool light gray (was #F7EEDD)
        vine: { DEFAULT: '#4F8066', dark: '#3E6350', light: '#6FA287' },
        sun: { DEFAULT: '#F2B544', dark: '#D99A26' },
        sky: '#83B9D5',
        coral: '#ED8A68',
        ink: '#263A34',
        // Semantic (status) colors — independent of brand fills.
        // Usage contrast verified in design-tokens.md (all >= 4.5 on their paired text).
        success: '#1F7A4D',
        danger: '#B3261E',
      },
      fontFamily: {
        // Latin webfonts load via <link> in BaseLayout; CJK stacks fall back to
        // locally installed Noto/PingFang/YaHei (full CJK webfont deferred, see tokens doc).
        display: ['Fraunces', 'Georgia', '"Noto Serif SC"', '"Songti SC"', '"STSong"', 'serif'],
        sans: ['Inter', '"Noto Sans SC"', '-apple-system', 'BlinkMacSystemFont', '"Segoe UI"', '"PingFang SC"', '"Hiragino Sans GB"', '"Microsoft YaHei"', 'sans-serif'],
      },
      maxWidth: { site: '72rem' },
    },
  },
  plugins: [],
};
