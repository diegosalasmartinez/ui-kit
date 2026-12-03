---
name: ui-redesign
description: The end-to-end workflow Diego and Claude used to take juegayaprende from a generated-looking site to a designed one, for redesigning a page, a screen, a flow or a whole site. Audit, verdicts on generic advice, benchmark of real references, structure proposal, rendered options, single-file HTML mockup, implementation on a branch (system first), phone preview link, review loop where every correction becomes a recorded rule, and shipping only on explicit OK. Use when the user wants a page or app to look more professional, less vibe-coded or AI-generated, or asks for a redesign, a new look, a benchmark or a mockup.
---

# UI redesign

A redesign is a series of small decisions the owner makes with evidence in
front of him. Each phase ends with something he can look at. Do not jump to
code.

## Phase 0: context
Read `.claude/ui-profile.md`. If it does not exist, run `design-system-setup`
steps 1 and 6 (interview, profile) first; the palette and type can be decided
during this workflow. Load `ui-principles`.

## Phase 1: audit the current state
Run `ui-review` on every screen in scope (use `--steps` for app flows) at 390
and 1280. Keep these screenshots: they are the "before".

## Phase 2: verdicts
If the user brought a checklist or generic advice (the 18 tells, an article,
a competitor's opinion), go item by item: does it happen here (evidence),
does fixing it help this audience, recommendation. Present a table and let
him choose. See `ai-tells.md` for how the juegayaprende verdicts went.

## Phase 3: benchmark (for key screens)
- Pick 4 to 6 real references in the same category and market (local
  competitors for a store; well-made apps of the same genre for a game).
  Ask the user for names he admires; search for the rest.
- Screenshot them with `audit.py URL1 URL2 ... --widths 1280,390` and read the
  fold images.
- Write down: the pattern most of them share, what the best one does
  differently, and what none of them have that this product does (a real
  place, a person, a mascot, offline play). The design should lean on that.
- Learn patterns, never copy a specific product's look.

## Phase 4: structure
Propose the screen or section list: what each part is for (tied to the
primary action), what goes away, what is new. Less text and fewer sections
is the usual direction. Get a yes before visuals.

## Phase 5: options
For open brand decisions (palette, hero type, light or dark), render 2
options on the real content and recommend one. Screenshots, not
descriptions.

## Phase 6: mockup
One self-contained HTML file in the scratchpad (inline CSS, real copy, real
colors, phone and desktop), screenshotted with `audit.py file:///...` or the
dev server. Share the screenshots and the file path. Iterate until approved.

## Phase 7: implement on a branch
1. System first: tokens, type scale, base styles, shared components
   (`design-system-setup` step 5 and 7).
2. Then screens, reusing the components. One implementation per pattern.
3. Real content only. Mark anything provisional (photos, copy drafts).

## Phase 8: preview on his phone
Get him a URL that works on his phone: a branch preview deploy (on Cloudflare
Pages a pushed branch gets `<branch>.<project>.pages.dev`; ask before pushing
a branch) or the dev server on the LAN (`astro dev --host`). Show desktop too.

## Phase 9: review loop
For each round: run `ui-review`, fix what breaks the principles, then show
screenshots with a short list of what changed. When he corrects something:
1. fix it everywhere the same pattern appears,
2. add it to the profile's decision log with his reason,
3. re-run the review.
If he wants systemic fixes first ("let's do it all together"), batch them.

## Phase 10: ship
Only on his explicit OK. Merge or push as the project deploys, then check the
production URL (audit the live page) and report what is live. Update the
profile's log with what shipped.
