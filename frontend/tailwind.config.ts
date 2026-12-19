import type { Config } from 'tailwindcss'

const config: Config = {
  content: ['./components/**/*.{ts,tsx}', './app/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        // the triplets live in globals.css, where print swaps them for dark on white
        page: 'rgb(var(--page) / <alpha-value>)',
        ink: 'rgb(var(--ink) / <alpha-value>)',
        muted: 'rgb(var(--muted) / <alpha-value>)',
        line: 'rgb(var(--ink) / 0.2)',
        panel: 'rgb(var(--panel) / <alpha-value>)',
        hot: 'rgb(var(--hot) / <alpha-value>)',
        success: 'rgb(var(--success) / <alpha-value>)',
        warning: 'rgb(var(--warning) / <alpha-value>)',
        danger: 'rgb(var(--danger) / <alpha-value>)',
        plate: '#f3f3ee',
      },
      fontFamily: {
        sans: ['var(--font-sans)', 'var(--font-hindi)', 'sans-serif'],
        mono: ['var(--font-mono)', 'monospace'],
        plate: ['var(--font-plate)', 'sans-serif'],
      },
      fontSize: {
        title: ['clamp(2.1rem, 1.5rem + 2.1vw, 3.6rem)', { lineHeight: '1', letterSpacing: '-0.045em' }],
      },
      spacing: { gutter: 'clamp(0.75rem, 4vw, 5rem)' },
      transitionTimingFunction: {
        out: 'cubic-bezier(.16, 1, .3, 1)',
        in: 'cubic-bezier(.7, 0, .84, 0)',
        'in-out': 'cubic-bezier(.65, 0, .35, 1)',
      },
    },
  },
}

export default config
