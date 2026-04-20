/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      fontFamily: {
        display: ['Fraunces', 'Georgia', 'serif'],
        sans: ['Geist', 'system-ui', 'sans-serif'],
        mono: ['Geist Mono', 'ui-monospace', 'monospace'],
      },
      colors: {
        paper: '#F5F1EA',
        ink: '#1A1814',
        ember: '#C2410C',
        moss: '#44624a',
        stone: '#8B857A',
      },
    },
  },
  plugins: [],
}
