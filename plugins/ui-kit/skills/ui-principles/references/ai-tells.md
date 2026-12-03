# The 18 AI-template tells, and how to judge them

A list Diego received ("there are 18 design problems on my site, fix them one
by one"). His instruction when he shared it: *"I'm not saying we should follow
it, but it's worth reviewing so we decide which ones would actually improve
the page."* So: audit each one, give a verdict with evidence, recommend, let
him choose. Never apply the list blindly.

`audit.py` (rendered page) and `lint.py` (source) in the `ui-review` skill
detect most of them; the field names are noted per item.

| # | Tell | What it looks like | Better | Detect |
|---|---|---|---|---|
| 1 | Eyebrow labels over every title | tiny spaced "FEATURES", "HOW IT WORKS" above each h2 | If the title reads alone, drop the label | `eyebrowLabels`, lint `eyebrow` |
| 2 | Emojis as decoration | 🚀✨⚡ in titles, buttons, bullets | Remove; if an accent is needed, make it typographic | `emojis`, lint `emoji` |
| 3 | The AI violet | indigo/violet (#6366F1, #8B5CF6) as the accent | A brand color that comes from the product or domain | `violetElements`, lint `violet` |
| 4 | Aurora gradients | violet to blue or pink, 135deg | One tone with lightness variations, a texture, or a real photo | `gradients`, lint `gradient` |
| 5 | Gradient text in the headline | "play and grow" in a gradient | One solid color; a well-set title has more presence | `gradientText`, lint `gradient-text` |
| 6 | Template hero | pill + huge centered title + gray subtitle + two buttons | Left-align, show the product or place, break the symmetry | look at the fold screenshot |
| 7 | Google Fonts top 10 | Inter, Roboto, Poppins from fonts.googleapis | Self-host (fontsource); if Google Fonts, pick outside the top 10 | `googleFonts`, `type.families` |
| 8 | Blurred blobs | `blur-3xl` circles behind the hero | An image or a texture with intent, or nothing | `blurBlobs`, lint `blur-blob` |
| 9 | Icons in colored squares | Lucide icon in a rounded tile + title + paragraph, x4 | Screenshots, own illustrations, or text with good hierarchy | `iconTiles`, lint `icon-tile` |
| 10 | Everything centered | 86% of sections with centered titles | Left-align and use the grid | `centeredHeadings`, lint overall |
| 11 | Strip of big numbers | "10K+ users · 99.9% uptime · 24/7" | A real fact, in one sentence, with context and source; otherwise remove | look for it |
| 12 | "New" pill in the hero | "✨ New: ..." badge above the h1 | Remove unless there is real news | `pillAboveH1` |
| 13 | Uncustomized shadcn | `text-muted-foreground`, radius 0.5rem, slate | Change palette, radii and type in the theme | lint `default-palette` |
| 14 | Pulsing dot | blinking green dot next to "Live" | A still dot if the status is real; nothing if not | `infiniteAnimations`, lint `infinite-motion` |
| 15 | Same radius everywhere | 81% of boxes ≥12px, mostly 16px | Radii by role (or none); not everything is a card | `radii`, `boxesRadius12plus`, lint overall |
| 16 | Dark mode with dim gray text | near-black background, mid-gray reading text under 7:1 | If the brand is dark, reading text at 7:1+; dark is a decision, not the default | `dimReadingOnDark`, lint `dim-text` |
| 17 | Grids of identical cards | 3, 4, 6 equal cards, section after section | Vary rhythm: a big image, a list, one strong sentence | `equalCardGrids` |
| 18 | The usual sections | "How it works" in 3 steps, testimonials, "Simple pricing", FAQ with "Still have questions?", "Ready to...?" | Keep only the sections this product needs; titles only you could sign | read the outline |

Extra tells seen in practice (not in the original list): glassmorphism panels
(`glassPanels`, lint `glass`), every button growing on hover (`hoverScaleRules`,
lint `hover-lift`), Tailwind default teal/cyan/slate as the whole palette,
the product name repeated as header logo and as h1 on the same screen.

## How the juegayaprende verdicts went (worked example)

Evidence first, then a recommendation. What was decided:

- **Applied:** 1 (labels were redundant), 2 (emojis also render differently on
  Windows), 4 (the hero gradient gave white text a 2.3 to 2.8 contrast; a solid
  brand blue gave 7.3+), 5 (and the h1 became "Librería y juguetería en Los
  Olivos": what it is and where, which also helps local search), 8, 9 (the four
  icon cards became concrete facts next to the buttons), 11 (one mention, one
  sentence, real data only; "100% personal attention" is not a fact), 12 (the
  pill's text was the most valuable line, so it moved into the h1), 14 (and
  the remaining motion respects reduced-motion).
- **Did not apply:** 7 (fonts were already self-hosted; the Google fonts came
  from the embedded map), 13 (no shadcn), 16 (no dark mode; the real contrast
  problem was item 4).
- **Kept on purpose:** 18 partly. The FAQ stayed because it answers the
  questions that block a WhatsApp message (delivery, payment, hours); only its
  title changed. Testimonials stayed after confirming they were real.
- **Low priority, fixed while touching each section:** 10, 15, 17.
- **3 was the owner's call:** moving from Tailwind indigo to the logo's colors
  was a brand decision, so it was shown as two rendered palette options first.

The tells are symptoms. The underlying causes are always the same: no brand
decisions (so defaults fill the gap), no type scale, and sections generated to
fill a template instead of to answer what this audience needs.
