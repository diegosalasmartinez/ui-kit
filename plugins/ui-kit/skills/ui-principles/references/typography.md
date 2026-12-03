# Typography

## The problem it solves

Diego noticed it himself: *"the page has different font sizes, and things
like line height are not set right."* The inventory confirmed it: h1 in 5
sizes, h2 in 4 (18 to 32 px), paragraphs in 5 sizes and 3 line heights, stray
10/11/13/15 px values, 6 different line heights. Generated UI accumulates a
new `text-*` per element. The fix is a closed scale.

## The 8 roles

Each role has exactly one size, line height and weight across the site.

| Role | Use | Size (phone → desktop) | Line height | Weight |
|---|---|---|---|---|
| `display` | hero h1 | 32 → 48 px, clamp | 1.05, tracking -0.02em | heaviest |
| `h1` | page h1 (detail page, article); big figures | 28 → 36 px, clamp | 1.15, tracking -0.01em | heaviest |
| `h2` | section title | 24 → 30 px, clamp | 1.2 | heaviest |
| `h3` | row, card or group title | 18 → 20 px, clamp | 1.3 | heaviest |
| `lead` | intro paragraph, callouts | 16 → 18 px, clamp | 1.6 | regular |
| `body` | reading text | 16 px fixed | 1.6 | regular |
| `small` | cards, buttons, chips, secondary links | 14 px | 1.5 | regular |
| `caption` | labels, codes, legal | 12 px | 1.4 | regular |

Rules:
- Headings are tight (big and short), reading text is airy.
- `body`, `h1`, `h2`, `h3` get their role as base styles, so plain elements are
  already right without classes. A class on the element overrides it.
- Nothing under 12 px. Reading text never under 16 px.
- A secondary number (a price, a counter) must not compete with the title:
  give it a smaller role than the name it belongs to.
- Never use framework sizes (`text-sm`, `text-2xl`), arbitrary sizes
  (`text-[15px]`) or `leading-*` for text. `lint.py` flags them (`adhoc-type`).
- The scale is a starting point: a game or app screen may need one extra role
  (for example a giant word readable at arm's length). Add it to the scale
  with a name; do not inline it.

Templates for Tailwind 4 (`@theme`) and Tailwind 3 (config) are in the
`design-system-setup` skill (`templates/`).

## Migrating an existing project

1. Inventory: `lint.py src --only adhoc-type --max 500`, plus the
   `type.sizes` table from `audit.py` (distinct size/line-height pairs on the
   rendered page; more than ~8 means there is no system).
2. Add the scale and base styles.
3. Codemod: map every old class to a role by intent, not by pixel value (a
   "section title" is `h2` even if it was `text-lg`). Remove `leading-*`.
4. Screenshot before and after at 390 and 1280; check nothing jumped.

## Fonts

- Self-host (`@fontsource/*` or files in `public/`), with `font-display: swap`.
  Load only the weights the roles use.
- Prefer a family outside the Google top 10 (Inter, Roboto, Open Sans,
  Poppins, Montserrat, Lato, Noto, Raleway, Nunito, Oswald) when choosing
  fresh. juegayaprende uses Lato because it was already the brand font, and
  that is a fine reason.
- One family is usually enough. A second one needs a job (display headings).
