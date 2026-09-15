/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Sophisticated Neutral Foundation
        stone: {
          50: '#FAF9F6',
          100: '#F4F2EB',
          200: '#E8E5DC',
          300: '#D6D1C4',
          400: '#A9A394',
          500: '#7A7568',
          600: '#58544A',
          700: '#3E3B34',
          800: '#262420',
          900: '#181715',
          950: '#100F0D',
        },
        // Vibrant, Clean Light Emerald Accent
        brand: {
          50: '#ECFDF5',
          100: '#D1FAE5',
          200: '#A7F3D0',
          300: '#6EE7B7',
          400: '#34D399',
          500: '#10B981',
          600: '#059669',
          700: '#047857',
          800: '#065F46',
          900: '#064E3B',
          950: '#022C22',
        },
        // Warm Obsidian for Dark Mode & Accents
        obsidian: {
          50: '#F5F5F4',
          100: '#E6E6E4',
          200: '#C7C8C5',
          300: '#A2A4A0',
          400: '#71756E',
          500: '#4D514B',
          600: '#383B36',
          700: '#282B27',
          800: '#1D1F1C',
          900: '#151614',
          950: '#0E0F0D',
        },
      },
      fontFamily: {
        sans: ['Plus Jakarta Sans', 'Inter', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
        display: ['Plus Jakarta Sans', 'Inter', 'sans-serif'],
      },
      boxShadow: {
        'subtle': '0 1px 2px 0 rgba(0, 0, 0, 0.05)',
        'card': '0 4px 20px -2px rgba(0, 0, 0, 0.25)',
        'elevated': '0 12px 32px -4px rgba(0, 0, 0, 0.35)',
        'glow': '0 0 24px -4px rgba(16, 185, 129, 0.25)',
      },
      borderRadius: {
        '2xl': '1rem',
        '3xl': '1.5rem',
      },
    },
  },
  plugins: [],
}
