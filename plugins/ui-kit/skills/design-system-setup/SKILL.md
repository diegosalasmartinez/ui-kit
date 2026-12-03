---
name: design-system-setup
description: Set up a project's visual system and UI profile the way juegayaprende ended up, before or instead of page-by-page fixes. Interviews for audience, context of use, primary action, brand and voice; derives brand colors with contrast-checked text variants; adds an 8-role fluid type scale, radii by role and a reduced-motion policy as Tailwind 4 @theme tokens (or Tailwind 3 config); writes .claude/ui-profile.md; then maps the old ad-hoc classes onto the system. Use when starting a new site or app, when a project has no tokens or type scale, when there is no .claude/ui-profile.md, or as the first step of making a vibe-coded UI look designed.
---

# Design system setup

Generated UIs look generic because no brand decisions were made, so framework
defaults filled every gap. This skill makes those decisions once, writes them
down, and puts them in the theme so every later change uses them.

## 1. Learn the project (short interview)

Read the README, CLAUDE.md, the pages, the existing CSS and any logo or images
first. Then ask only what you could not infer (AskUserQuestion, with a
recommended option first):

- **Who uses it, where, on what device?** (A family buying school supplies on
  a phone in Lima; friends passing one phone around at a party at night.)
- **The one primary action.** (Write on WhatsApp; start a game in seconds.)
  Every screen is judged by it.
- **Brand assets.** Logo, colors, mascot, fonts. If none, what world does the
  product belong to?
- **Voice.** Language and variety, the words people actually use, and what
  the product is *best at* (copy leads with that, see `copy.md`).
- **Absolute rules.** Things never to show or say.
- **Dark or light?** Only dark if the context calls for it.

## 2. Color

1. Pick the brand colors: a primary (identity, big surfaces), 1 to 3 accents,
   neutrals tinted slightly toward the primary instead of default slate/gray.
2. From an SVG logo, read the fill values. From a PNG, sample the main colors.
3. Check every pair you will use:
   `python scripts/contrast.py --matrix C1 C2 C3 ...`
4. For each brand color that fails as text or on its fill:
   - `contrast.py --fix FG BG` → nearest readable variant of that hue (an
     "ink" for text and borders; e.g. yellow → gold on white).
   - `contrast.py --ink BG` → text color for a colored fill (e.g. dark green
     on WhatsApp green instead of white).
5. Add a `light` tint per color for soft panels.
6. If the brand is still open, render 2 palette options on the real main
   screen (screenshots) and let the owner choose.

## 3. Type

- Start from the 8 roles in `ui-principles/references/typography.md`. Tune
  sizes to the product (a game may need a larger display role for the secret
  word read at arm's length; add it as a named role).
- One self-hosted family (`@fontsource/<family>`), only the weights the roles
  use. Keep an existing brand font; otherwise prefer one outside the Google
  top 10.

## 4. Shape and motion

- Radii by role: control, card, pill (or none). Two or three values, named.
- Shadows: one subtle card shadow at most, or none.
- Motion: only where it means something (reveal, result, feedback). Endless
  animations need a reason. Everything respects `prefers-reduced-motion`.
- Rapid-tap controls get `touch-action: manipulation`.

## 5. Write the tokens

- **Tailwind 4** (`@import "tailwindcss"` in a CSS file): copy
  `templates/theme.tw4.css` into the global stylesheet, fill the colors, and
  keep its base layer (body/h1/h2/h3 roles, touch-action, reduced motion).
- **Tailwind 3** (`tailwind.config.*`): merge `templates/theme.tw3.mjs`.
- Pages with repeated parts (rows, cards) that should not be monochrome:
  add `templates/tones.ts` and pick tones with `tone(index)`.
- Remove what fights the system: decorative gradients, glass utilities,
  hover-scale on base button classes.

## 6. Write the profile

Copy `templates/ui-profile.md` to `.claude/ui-profile.md` and fill it from the
interview and the decisions above (with contrast numbers). Add one line to
the project's CLAUDE.md: "UI: follow `.claude/ui-profile.md` and the ui-kit
skills; record design decisions in its log." From now on every design
correction from the owner goes into the profile's log with its reason.

## 7. Migrate the existing UI

1. Baseline: `ui-review` (audit at 390/1280 and lint), keep the screenshots.
2. `python ../ui-review/scripts/lint.py src --only adhoc-type,default-palette,gradient,gradient-text,dim-text --max 1000`
   lists every class to map.
3. Map by intent, not by pixels: a section title becomes `text-h2` whatever
   size it was; a teal accent becomes `primary`. Shared component classes
   (`.btn`, `.card`) first, then pages.
4. Re-run the audit and compare screenshots; show the owner before/after.

Do this on a branch. Do not push or deploy without the owner's OK.
