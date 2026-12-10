# Design system (pruned)

## Colour

- OKLCH only, in `:root` CSS variables. Single theme by default; dark mode
  only when explicitly requested.
- Validate contrast: WCAG AA — 4.5:1 normal text, 3:1 large text. Ship the
  numbers with the change, not an eyeball claim.
- Pick one primary + one accent; neutrals carry the rest. (The original
  multi-page palette catalogue was dropped — derive from the app's own
  brand/product, one palette per app, recorded in its README.)

## Typography

- One variable font family, `font-display: swap`. Avoid the generic defaults
  (Inter/Roboto/Arial/Space Grotesk) unless the product already uses them.
- Type scale + spacing rhythm first; decoration last.

## Components

- shadcn components live in `src/components/ui/` — generated, do not
  hand-edit; compose them in `src/components/`.
- Patterns that recur: card + avatar + badge headers, dialog forms
  (react-hook-form + Zod resolver), separator-grouped lists, sonner toasts
  for mutation results, error boundary around route outlets.
- Icons: Lucide only. Animation: Motion, subtle and interruptible.
