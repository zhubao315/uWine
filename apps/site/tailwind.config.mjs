/** @type {import('tailwindcss').Config} */
// Round-04 Sunny Wine Intelligence tokens (docs/brand/design-tokens.md).
// Legacy keys (burgundy/champagne/olive/graphite) are temporary aliases mapped
// to the new palette so unmigrated pages recolor immediately; remove them in
// Round 05 once `grep -r "burgundy\|champagne\|olive\|graphite" src` reaches 0
// outside this file.
export default {
  content: ['./src/**/*.{astro,html,js,jsx,ts,tsx,md,mdx}'],
  theme: {
    extend: {
      colors: {
        // Canonical Sunny palette
        ivory: '#FFF8EC',
        parchment: '#F7EEDD',
        vine: { DEFAULT: '#4F8066', dark: '#3E6350', light: '#6FA287' },
        sun: { DEFAULT: '#F2B544', dark: '#D99A26' },
        sky: '#83B9D5',
        coral: '#ED8A68',
        ink: '#263A34',
        // Semantic (status) colors — independent of brand fills.
        // Usage contrast verified in design-tokens.md (all >= 4.5 on their paired text).
        success: '#1F7A4D',
        danger: '#B3261E',
        // Legacy aliases (Round-05 removal)
        burgundy: { DEFAULT: '#3E6350', dark: '#263A34', light: '#4F8066' },
        champagne: { DEFAULT: '#F2B544', dark: '#D99A26' },
        olive: { DEFAULT: '#3E6350', dark: '#2F4F3F' },
        graphite: '#263A34',
      },
      fontFamily: {
        // Latin webfonts load via <link> in BaseLayout; CJK stacks fall back to
        // locally installed Noto/PingFang/YaHei (full CJK webfont deferred, see tokens doc).
        display: ['Fraunces', 'Georgia', '"Noto Serif SC"', '"Songti SC"', '"STSong"', 'serif'],
        sans: ['Inter', '-apple-system', 'BlinkMacSystemFont', '"Segoe UI"', '"PingFang SC"', '"Hiragino Sans GB"', '"Microsoft YaHei"', '"Noto Sans SC"', 'sans-serif'],
      },
      maxWidth: { site: '72rem' },
    },
  },
  plugins: [],
};
