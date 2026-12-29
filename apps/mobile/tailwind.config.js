/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./App.tsx', './src/**/*.{js,jsx,ts,tsx}'],
  presets: [require('nativewind/preset')],
  theme: {
    extend: {
      colors: {
        canvas: 'rgb(var(--color-canvas) / <alpha-value>)',
        surface: 'rgb(var(--color-surface) / <alpha-value>)',
        'surface-elevated': 'rgb(var(--color-surface-elevated) / <alpha-value>)',
        brand: 'rgb(var(--color-primary) / <alpha-value>)',
        'brand-dark': 'rgb(var(--color-primary-dark) / <alpha-value>)',
        cta: 'rgb(var(--color-cta) / <alpha-value>)',
        'on-cta': 'rgb(var(--color-on-cta) / <alpha-value>)',
        accent: 'rgb(var(--color-accent) / <alpha-value>)',
        pro: 'rgb(var(--color-pro) / <alpha-value>)',
        'pro-soft': 'rgb(var(--color-pro-soft) / <alpha-value>)',
        selection: 'rgb(var(--color-selection) / <alpha-value>)',
        critical: 'rgb(var(--color-critical) / <alpha-value>)',
        'critical-soft': 'rgb(var(--color-critical-soft) / <alpha-value>)',
        success: 'rgb(var(--color-success) / <alpha-value>)',
        ink: 'rgb(var(--color-text) / <alpha-value>)',
        'ink-muted': 'rgb(var(--color-text-muted) / <alpha-value>)',
        edge: 'rgb(var(--color-border) / <alpha-value>)',
        'tab-inactive': 'rgb(var(--color-tab-inactive) / <alpha-value>)',
      },
      borderRadius: {
        button: '14px',
        row: '16px',
        card: '20px',
      },
    },
  },
  plugins: [],
};
