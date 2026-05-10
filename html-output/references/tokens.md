# Tokens — the full reference

All copy-pasteable. Drop the `:root` block at the top of every artifact verbatim; deviate only when content genuinely demands it.

## The complete `:root`

```css
:root {
  /* surfaces */
  --ivory:    #FAF9F5;
  --paper:    #FFFFFF;
  --slate:    #141413;

  /* accents (use clay alone unless you have a paired good/bad story) */
  --clay:     #D97757;
  --clay-d:   #B85C3E;
  --oat:      #E3DACC;
  --olive:    #788C5D;
  --rust:     #B04A3F;

  /* grays */
  --gray-100: #F0EEE6;
  --gray-200: #E6E3DA;
  --gray-300: #D1CFC5;
  --gray-500: #87867F;
  --gray-700: #3D3D3A;

  /* type */
  --serif: ui-serif, Georgia, "Times New Roman", Times, serif;
  --sans:  system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  --mono:  ui-monospace, "SF Mono", Menlo, Monaco, Consolas, monospace;

  /* shape */
  --r-chip:  4px;
  --r-row:   8px;
  --r-panel: 12px;
  --r-card:  14px;
  --r-pill:  999px;

  --border:  1.5px solid var(--gray-300);
  --border-strong: 1.5px solid var(--slate);

  /* motion */
  --t-fast: 120ms ease;
  --t-base: 150ms ease;
}
```

Notes:

- `--paper` exists for cards/panels that sit on the ivory background. Don't put paper on paper — keep one tonal step at most.
- `--gray-300` is the **default** border color. Borders are 1.5px, not 1px. The half-pixel matters; on retina screens it gives the line a little softness.
- `--clay-d` is hover/active for clay, not a second accent.

## Type scale

| Role | Family | Size | Weight | Letter-spacing | Line-height |
|---|---|---|---|---|---|
| Hero h1 | serif | `clamp(38px, 5.4vw, 62px)` | 500 | -0.018em | 1.06 |
| Page h1 | serif | 30–38px | 500 | -0.01em | 1.15 |
| Section h2 | serif | 22–27px | 500 | -0.012em | 1.2 |
| Subhead h3 | serif | 17–19px | 500 | -0.008em | 1.25 |
| Body | sans | 14–16px | 400 | normal | 1.55–1.6 |
| Body small | sans | 13–14px | 400 | normal | 1.5 |
| Eyebrow | mono | 11–12px | 400 | 0.08–0.12em uppercase | 1 |
| Meta / file | mono | 11–13px | 400 | 0.01em | 1.4 |
| Big number | serif | 32–48px | 500 | -0.02em | 1 |

**Never** use weight 700 for headlines — they go heavy and modern, and the family is soft and editorial. Weight 500 is the look.

## Color recipes for state

- Neutral / default — slate text on ivory, paper card with gray-300 border
- Emphasis — `--clay` for one inline word or a colored bar
- "Good" / shipped / on-track — `--olive` (badge background or bar)
- "Bad" / regressed / blocked — `--rust` (badge background) or `--clay-d` (deeper warning)
- "Now" / current / selected — paper card with **slate** border instead of gray-300
- "Was" / previous / muted — paper card at 60% opacity, or `--gray-100` fill
- Diff add — `--olive` at 12–20% alpha as row background, full strength as left bar
- Diff remove — `--clay` or `--rust` at 12–20% alpha as row background, full strength as left bar

## Shadows

Only one shadow in this family, and only on hover:

```css
box-shadow: 0 10px 30px rgba(20, 20, 19, 0.10);
```

Resting cards have no shadow. Hover cards lift `translateY(-3px)` and pick up this shadow. That's it.

## SVG conventions

```css
/* line work */
.stroke    { stroke: var(--gray-500); fill: none; stroke-width: 2.5; stroke-linecap: round; }
.stroke-clay { stroke: var(--clay);  fill: none; stroke-width: 2.5; stroke-linecap: round; }
.dashed    { stroke-dasharray: 4 4; }

/* fills */
.fill-gray { fill: var(--gray-300); }
.fill-oat  { fill: var(--oat); stroke: var(--gray-500); stroke-width: 2.5; }
.fill-clay { fill: var(--clay); }
.fill-olive{ fill: var(--olive); }
.fill-paper{ fill: var(--paper); stroke: var(--gray-500); stroke-width: 2.5; }
```

Hand-drawn feel comes from: 2.5px strokes, rounded caps, deliberately slightly-off geometry, no gradients, no drop shadows. Think tech-illustration in a Pelican Books edition, not Figma defaults.
