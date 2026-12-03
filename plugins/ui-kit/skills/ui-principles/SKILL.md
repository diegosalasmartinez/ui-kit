---
name: ui-principles
description: Diego's rules for building UI that does not look AI-generated or vibe-coded, distilled from the juegayaprende redesign. Use whenever you create or change pages, components, styles, layout, colors, typography or interface copy in an Astro/Tailwind project (or any web UI), and before showing UI work to the user. Covers the visual system (type scale, brand color, contrast, layout), the 18 AI-template tells and how to judge them, interface copy, app/game UX on phones, and how to work with Diego on design (show before shipping, preview on his phone, record every correction).
---

# UI principles

These rules come from about a month of design iterations on juegayaprende.com
(a family toy and stationery store in Lima). Every rule exists because Diego
asked for it, often more than once. They are written to travel: the
store-specific details are examples, not rules.

## First: read the project's profile

Look for `.claude/ui-profile.md` (or a "UI" / "Style" section in CLAUDE.md).
It holds this project's audience, its one primary action, brand colors, type
scale, radii, voice and the log of decisions the owner already made. It
overrides anything generic here. If it does not exist, offer to create it with
the `design-system-setup` skill before making visual decisions; at minimum ask
who uses the product, on what device, and what the one thing they should do is.

Projects differ. juegayaprende converts visitors into WhatsApp chats; a party
game like impostor converts nobody, people just want to start playing in
seconds. Derive priorities from the profile, not from the last project.

## The rules that matter most

**System, not one-offs**
1. Type uses a closed scale of 8 roles (display, h1, h2, h3, lead, body, small,
   caption), each with one size, line height and weight. No `text-sm`,
   `text-[15px]` or `leading-*` sprinkled on elements. Headings grow from phone
   to desktop with `clamp()`; reading text stays fixed. See
   [typography.md](references/typography.md).
2. Colors come from the brand (logo, product, domain), never from the
   framework default. One solid color per background, no multi-color
   gradients. Every brand color that fails as text gets a readable "ink"
   variant. See [color.md](references/color.md).
3. Decide 2 or 3 corner radii by role (control, card, pill). Not everything is
   a rounded card.
4. Reuse the project's components before writing new markup. One
   implementation per pattern; a design change happens in one place.

**Layout**
5. Text uses the full width of its container. No reading-width `max-w-*` on
   section text. Exception: long-form article bodies (ask). Diego has had to
   repeat this one several times.
6. Adjacent sections never share a background; if they must, put a divider.
   Glued sections were his most frequent complaint.
7. Nothing monochrome or "sad": repeated parts (rows, cards) rotate the brand
   tones. Nothing loud either: no saturated full-bleed bands (red, magenta).
   Light bands in a soft accent with subtle decoration work better.
8. Balance: two-column grids get an even number of items; a side card that
   would leave columns uneven goes above or below instead. Bullets and icons
   align with the first line of their text. Illustrations and mascots never
   touch an edge or get covered.
9. Check 390 px and desktop for every change. Nothing may overflow sideways on
   a narrow iPhone (buttons in a row are the usual culprit). See
   [layout.md](references/layout.md).

**Honesty and content**
10. Only show what exists. Never promise products, features, numbers,
    testimonials or "best sellers" you cannot back. Real photos over generated
    or AI-"enhanced" ones when trust matters.
11. Interface copy follows the project's voice: what the user gets, in their
    words, no AI tells, no em dashes. Lead with what the product is best at.
    See [copy.md](references/copy.md).

**Generic advice is evidence, not orders**
12. When a checklist (like the 18 AI tells) says "remove X", check it against
    this codebase and this audience first, give a verdict per item with the
    evidence, and let the owner decide. See [ai-tells.md](references/ai-tells.md).
    Example: juegayaprende kept its FAQ section (it answers the questions that
    stop people from writing) and kept its "10+ years" fact, but as one
    sentence instead of a strip of big numbers.

**Apps and games on phones**
13. Inputs for names and searches turn off autocorrect, autocapitalize where
    wrong, and spellcheck. Controls tapped repeatedly use
    `touch-action: manipulation` (never disable pinch zoom globally). Newest
    items go on top. Dismissed help can be shown again. Destructive bulk
    actions confirm. See [app-ux.md](references/app-ux.md).

## How to work with Diego on UI

Full detail in [process.md](references/process.md). The short version:
- Never ship visual changes to production without him seeing them. Give him a
  preview URL he can open **on his phone** (a branch deploy), not `localhost`.
- Before showing anything, take screenshots at 390 px and desktop and check
  them against these rules (the `ui-review` skill automates most of it).
  Show the screenshots with what changed.
- When there is a real choice, render 2 options and recommend one.
- For a redesign of a key screen: benchmark real references first, then a
  single-file HTML mockup, then code (the `ui-redesign` skill).
- When he corrects something, apply it to every similar page, not just the one
  he pointed at, and record it in `.claude/ui-profile.md` (decision + why) so
  he never has to say it twice.
- He likes to batch: fix systemic issues (type scale, palette) before
  publishing, and publish related changes together.
