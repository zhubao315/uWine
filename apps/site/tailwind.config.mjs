/** @type {import('tailwindcss').Config} */
export default {
  content: ['./src/**/*.{astro,html,js,jsx,ts,tsx,md,mdx}'],
  theme: {
    extend: {
      colors: {
        burgundy: { DEFAULT: '#722F37', dark: '#4A1F26', light: '#8A4250' },
        champagne: { DEFAULT: '#C9A86A', dark: '#A8883F' },
        ivory: '#FAF6EF',
        parchment: '#F3EDE0',
        olive: { DEFAULT: '#5B6236', dark: '#424A26' },
        graphite: '#232323',
      },
      fontFamily: {
        display: ['Georgia', '"Times New Roman"', '"Songti SC"', '"STSong"', 'serif'],
        sans: ['-apple-system', 'BlinkMacSystemFont', '"Segoe UI"', '"PingFang SC"', '"Hiragino Sans GB"', '"Microsoft YaHei"', 'sans-serif'],
      },
      maxWidth: { site: '72rem' },
    },
  },
  plugins: [],
};
