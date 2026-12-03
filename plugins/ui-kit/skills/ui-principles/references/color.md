# Color

## Where colors come from

From the brand: the logo, the product, the domain (a toy store's logo had
royal blue, yellow, magenta, red and green). Never from the framework default
palette. Tailwind's indigo, teal-to-cyan and slate are what makes a site look
like every other generated site.

Process that worked on juegayaprende:
1. Pick colors from the logo (or the product's world if there is no logo).
2. Run every text/background pair through `contrast.py --matrix` (in the
   `design-system-setup` skill).
3. Render 2 palette options on the real home page and let the owner choose.
   He picked option A: blue hero `#075A91`, yellow accent `#FFD166`, navy
   `#0A3D62`, magenta `#B83280`.
4. Write them as theme tokens (`primary`, `accent-*`), each with `light`
   (soft panel background) and, when needed, `dark`/`ink` variants.

## Contrast is a hard rule

- Normal text 4.5:1, large text (24 px, or 18.7 px bold) 3:1, icons and
  borders 3:1. Long reading text on dark backgrounds: aim for 7:1.
- A brand color that fails as text gets a readable sibling, keeping its hue:
  - Brand yellow `#FFD166` on white is 1.4:1. Text and borders use a gold
    (`#A16207`, 4.9:1); fills keep the real yellow.
  - White on WhatsApp green `#25D366` is 2.0:1. The button text became a dark
    green ink `#06341C` (7.0:1), so it still reads as WhatsApp.
  - `contrast.py --fix FG BG` and `contrast.py --ink BG` compute these.
- Text over gradients or photos: check the worst point, not the average. The
  original hero had white text on a sky-to-indigo gradient: 2.3 to 2.8 where
  the text sat.
- Semi-transparent text (`text-white/60`) is the usual way dark UIs end up at
  3 or 4:1. Use a solid token instead.

## Backgrounds

- One solid color per background. No multi-color gradients. Depth comes from
  tints of the same hue, a texture, or a real photo.
- Identity stays. For seasons, decorate the identity color instead of
  replacing it: Christmas on juegayaprende kept the blue hero and added
  snowflakes, ornaments and a Santa hat on the mascot. Diego: *"I'm not sure
  about red in our hero, our identity is blue... that red doesn't say
  Christmas to me."*
- No loud full-bleed bands. *"I don't like those strong background colors."*
  Red and magenta bands were replaced by blue with decoration, or by a light
  yellow band with soft circles, which he liked.
- Adjacent sections get different backgrounds (see layout.md).

## Rotating tones so nothing is monochrome

Repeated parts (product rows, color cards, shortcuts) take turns through the
brand tones instead of all being blue. Diego: *"I like this layout but it
feels very monochromatic."* Implemented as a `tones` helper: an array of
complete, literal class sets per tone (panel background, solid fill, text on
solid, chip, outline), picked with `tone(index)`. Literal class strings matter:
Tailwind only generates classes it finds written out. Template:
`design-system-setup/templates/tones.ts`.

Chips and outlines use one hue for border and text. A yellow border with blue
text "looks weird"; on light backgrounds the yellow tone uses the gold ink for
both.

## Dark themes

Dark is a decision, not the starting point. If the product is used in dim
rooms (a party game at night) dark can be right, but then: reading text at
7:1, no gray-on-gray, accent colors re-checked on the dark background, and
still solid colors rather than glass panels over gradients.

A dark theme is still a brand theme: a deep color from the palette (navy,
plum, forest green, like a board-game box) usually looks more designed than
near-black slate.

## Theme selector

When the owner wants both themes (e.g. dark by default for night play, light
on request):
- Three choices: dark, light, system. Default to what the profile says.
  Persist the choice in localStorage (wrapped in try/catch).
- Apply it before first paint with a tiny inline script in `<head>` that sets
  `data-theme` on `<html>`; otherwise the page flashes the wrong theme.
- Semantic tokens (`surface`, `ink`, `muted`, `primary`, `on-primary`, `line`)
  are redefined per theme; components never hardcode `white` or `black`.
  Template: `design-system-setup/templates/theme.tw4.css`.
- Brand accents usually need a different shade per theme. Check every pair in
  both themes with `contrast.py --matrix`, and audit both themes.
- The control is small and findable (header icon button with an accessible
  name, or in a settings sheet), shows the current state, and updates
  `<meta name="theme-color">`.
