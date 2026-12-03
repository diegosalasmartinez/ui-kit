---
name: ui-review
description: Audit a web UI the way Diego reviews it, with screenshots at phone (390 px) and desktop widths plus measurements of contrast, type-scale drift, tap targets, sideways overflow and the AI-template tells (gradients, gradient text, glass, blobs, endless animation, emojis, eyebrow labels, icon tiles, centered everything, uniform radii, default Tailwind palette), and a source lint that also covers screens behind clicks. Use when asked to review, check, audit or critique a page, screen or site, when something "looks vibe-coded" or generic, and always before showing UI changes to the user or calling UI work done.
---

# UI review

Two scripts do the measuring, then you look at the screenshots and judge the
rest against `ui-principles` and the project's `.claude/ui-profile.md`.

## 0. Python with Playwright

The scripts need Python 3.10+ with Playwright for Python:
- Check: `python -c "import playwright"`.
- If missing: `pip install playwright`. Downloading Playwright's browser is
  optional: `audit.py` falls back to the installed Chrome or Edge.
- If the claude-seo plugin is installed, its environment already has it
  (on Windows: `%LOCALAPPDATA%\claude-seo\.venv\Scripts\python.exe`).
- On Windows, run Python files with `-I` and pass paths as arguments.

Scripts live in this skill's `scripts/` folder. Write outputs to the session
scratchpad, never into the project.

## 1. Get a URL

Production, a branch preview deploy, or a local dev server (`npm run dev` /
`pnpm dev` in the background, then `http://localhost:4321/`). Review what will
ship: for a change, audit the version with the change.

## 2. Measure the rendered page

```
python scripts/audit.py URL [URL ...] --out <scratchpad>/ui-audit
```

- Default widths 390 and 1280; add `--widths 360,390,1280` when there are rows
  of buttons. `--dark` emulates a dark system color scheme.
- **Both themes** when the project has a theme selector: audit each one. If
  the choice is stored (e.g. `localStorage.theme`), set it in a steps file:
  `[{"eval": "localStorage.setItem('theme','light')"}, {"goto": "/"}, {"shot": "home-light"}]`.
- Writes `<label>-<width>.png` (full page), `<label>-<width>-fold.png` (first
  screen), `report.md` and `report.json`, and prints the report.
- **Apps and games**: states behind clicks need a flow. Write a steps JSON and
  pass `--steps`. Example for a pass-the-phone game:

```json
[
  {"eval": "localStorage.clear()"}, {"goto": "/"},
  {"fill": ["#player-name", "Ana"]}, {"click": "#add-player"},
  {"fill": ["#player-name", "Beto"]}, {"click": "#add-player"},
  {"fill": ["#player-name", "Carla"]}, {"click": "#add-player"},
  {"shot": "setup"},
  {"click": "#start-game"}, {"shot": "turn"},
  {"click": "#reveal-show-btn"}, {"shot": "secret-word"}
]
```

Ops: `goto` (relative to the first URL), `click`, `fill [sel, value]`,
`press [sel, key]` or `press key`, `wait ms`, `eval js`, `shot label`.
Read the page's markup first to get real selectors.

What the report measures, per shot and width:
- **Type**: distinct size/line-height pairs (more than ~8 means no scale),
  font families, text under 12 px.
- **Contrast**: texts under WCAG AA, computed against the real background
  (including every stop of a gradient behind it, and gradient text); reading
  text under 7:1 on dark backgrounds; texts over images to check by eye.
  Disabled controls are skipped (WCAG exempts them) but must still look
  disabled.
- **Tap targets** under 44 px (and under 24 px, which fails WCAG 2.2).
- **Sideways overflow** and the elements causing it.
- **Tells**: see `ui-principles/references/ai-tells.md` for each field.
- **App**: text inputs and their autocorrect/autocapitalize/spellcheck/
  enterkeyhint attributes; buttons without `touch-action: manipulation`;
  endless animations that ignore `prefers-reduced-motion`.

## 3. Lint the source

From the project root:

```
python scripts/lint.py src
```

Flags, with file:line: gradient text, gradients, AI violet, default Tailwind
accents, semi-transparent text, font sizes and line heights outside a type
scale, endless animation, blur blobs, glass, hover lift, emojis, eyebrow
labels, icon tiles, inputs without autocorrect settings, disabled zoom,
narrow reading widths. Plus overall notes on radii, centered text, reduced
motion and touch-action. `--only`/`--skip` take rule ids.

## 4. Look at the screenshots yourself

Open the fold screenshots first (that is the first impression), then the full
pages. The scripts cannot judge these; check every one:

- Does the first screen say what this is and what to do, in the profile's
  primary action?
- Hierarchy: one clear focal point per screen; the primary action is the most
  visible control and sits where the thumb is on phones.
- Adjacent sections with the same background ("glued")? Sections that look
  empty? Loud full-bleed colors? Monochrome runs of identical blocks?
- Text at full container width (unless it is an article body)?
- Two-column grids balanced, bullets aligned, mascot/illustration fully
  visible and away from edges?
- Copy: AI tells, prices or counts in titles, names people would not use,
  promises the product cannot back (see `copy.md`)?
- Desktop: is it a phone column floating in empty space without a reason?
- Everything in the profile's decision log still respected?

## 5. Report

Lead with a short verdict (does it look generated, and why, in one or two
sentences). Then a table, most important first:

| Finding | Evidence | Impact | Recommendation |
|---|---|---|---|
| White text on the teal gradient button | 2.4:1, `start-game`, home-390-fold.png | breaks reading | solid brand color with an ink that passes 4.5:1 |

Impact levels: **breaks use** (contrast, overflow, tiny targets, autocorrect
on names), **looks generated** (the tells), **polish**. Every finding needs
evidence: a number, a screenshot, or a file:line.

Judge, do not just list. A tell can be right for this product (a dark theme
for a game played at night, a centered single-focus game screen); say so and
why. When advice conflicts with the profile, the profile wins; point out the
conflict.

Show the key screenshots in the reply (embed the PNG paths). Do not change
code during a review unless asked. When you do fix, re-run both scripts and
show before/after at the same widths.
