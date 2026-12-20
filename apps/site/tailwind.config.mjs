/** @type {import('tailwindcss').Config} */
// uWine design tokens (R23 · 2026-12-20, V1.0 palette).
// Values are CSS variables declared in src/styles/global.css (light + dark
// schemes) so every existing utility class — including opacity modifiers such
// as bg-ivory/90 or text-ink/75 — resolves from one set of class names.
// Brand anchors: Forest #243C32 · Warm Cream #F4F0E7 · Terracotta #A85C48
// · Champagne Gold #B69B64 · Slate #303B49.
const token = (name) => `rgb(var(--c-${name}) / <alpha-value>)`;

export default {
  content: ['./src/**/*.{astro,html,js,jsx,ts,tsx,md,mdx}'],
  theme: {
    extend: {
      colors: {
        ivory: token('ivory'),
        parchment: token('parchment'),
        // Overrides Tailwind's built-in `white`: warm paper surface in light
        // mode, raised surface in dark mode. `bg-white/70` cards therefore
        // theme automatically; explicit text-white on vine-dark also inverts.
        white: token('surface'),
        vine: { DEFAULT: token('vine'), dark: token('vine-dark'), light: token('vine-light') },
        sun: { DEFAULT: token('sun'), dark: token('sun-dark') },
        terracotta: { DEFAULT: token('terracotta'), dark: token('terracotta-dark') },
        slate: token('slate'),
        // Fixed brand anchors for always-dark surfaces (hero) that must not flip.
        forest: '#243C32',
        champagne: '#B69B64',
        cream: '#F4F0E7',
        sky: token('sky'),
        coral: token('coral'),
        ink: token('ink'),
        success: token('success'),
        danger: token('danger'),
      },
      fontFamily: {
        display: ['Fraunces', 'Georgia', '"Noto Serif SC"', '"Songti SC"', '"STSong"', 'serif'],
        sans: ['Inter', '"Noto Sans SC"', '-apple-system', 'BlinkMacSystemFont', '"Segoe UI"', '"PingFang SC"', '"Hiragino Sans GB"', '"Microsoft YaHei"', 'sans-serif'],
      },
      maxWidth: { site: '72rem' },
      // Opacity aliases used by text-ink/72 and /78 labels (AA-tested floor 72).
      opacity: { 72: '0.72', 78: '0.78' },
    },
  },
  plugins: [],
};
