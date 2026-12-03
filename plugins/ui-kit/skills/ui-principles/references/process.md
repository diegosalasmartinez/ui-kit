# Working with Diego on design

How the juegayaprende iterations actually went, and what made them go well.

## Show before shipping
- Pushing to `main` deploys to production on these projects (Cloudflare
  Pages). Visual changes go to a branch first; never push or merge without an
  explicit OK.
- Give a link he can open on his phone: a branch preview deploy
  (`<branch>.<project>.pages.dev`) or a LAN dev server. He often reviews from
  his phone (*"I'm on my phone, I can't see localhost"*).
- He also wants to see desktop: show both.

## Check before showing
- Screenshot 390 px and desktop, look at them, and compare against the
  principles and the profile's decision log. Ignoring a known preference
  "makes him waste time reviewing". `ui-review` does most of it.
- Show the screenshots with a short "what changed and why" list. Note what
  is provisional (photos, copy drafts).

## Decide with options
- A real choice (palette, hero layout) gets 2 rendered options and a
  recommendation. He chose palette A when B was recommended; that is fine,
  it is his brand.
- Generic advice (checklists, audits, "best practices") gets a verdict table
  per item with evidence from this codebase. He decides.
- When he says "I'm not sure", propose a concrete alternative rather than
  asking him to design it.

## Benchmark and mockup for big changes
- For a key screen he asked: *"let's benchmark what other bookstores or toy
  stores do"*. Six real competitors were screenshotted, the common pattern
  extracted (photo hero, offer bar, categories with images, product rows,
  very little text) and also what none of them had (a real store, direct
  WhatsApp, a mascot).
- Then a single-file HTML mockup he could open, approved before coding.

## Corrections become rules
- When he points at one page, fix every page with the same pattern: *"similar
  pages must follow the same identity."*
- Write the decision and its reason into `.claude/ui-profile.md` (or the
  project's CLAUDE.md) right away. Repeated corrections ("I've told you
  several times") are the main thing this kit exists to prevent.
- Some rules are absolute business rules (never publish the delivery price).
  Record them as such.

## Batch the systemic work
- *"I want to do it all together; first let's fix the typography."* Systemic
  fixes (type scale, palette, spacing) go before page polish, and related
  changes ship together after one review.

## Be honest about limits
- Say when something is provisional (an AI-enhanced photo that should be
  replaced with a real one, copy drafts, invented "best sellers").
- Say what was not verified (measured vs estimated).
