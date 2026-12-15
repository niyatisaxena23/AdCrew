/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        ink: { DEFAULT: '#1B1640', soft: '#5A557D', faint: '#8C88AA' },
        violet: { 50: '#F7F5FF', 100: '#EDE9FE', 200: '#DDD6FE', 300: '#C4B5FD', 500: '#7C5CFF', 600: '#6D4AFF', 700: '#5B3AE0' },
        azure: { 50: '#EEF4FF', 500: '#2F6BFF', 600: '#1F57E6' },
        line: '#E6E2F5',
      },
      fontFamily: {
        display: ['"Bricolage Grotesque"', 'ui-sans-serif', 'system-ui', 'sans-serif'],
        sans: ['Figtree', 'ui-sans-serif', 'system-ui', 'sans-serif'],
      },
      boxShadow: { lift: '0 1px 2px rgba(27,22,64,.05), 0 8px 24px -12px rgba(109,74,255,.25)' },
    },
  },
  plugins: [],
}
