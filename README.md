# ui-kit

Diego's UI rules and tools for Claude Code, distilled from about a month of
design iterations on [juegayaprendekids.com](https://juegayaprendekids.com):
every rule here is a decision or a correction he made on a real page. Built
for Astro + Tailwind projects, usable on any web UI.

## What's inside

| Skill | Use it for |
|---|---|
| `ui-principles` | The rules: 8-role type scale, brand color and contrast, layout, interface copy, phone app/game UX, the 18 AI-template tells and how to judge them, how to work with Diego on design. Loads whenever UI is built or changed. |
| `ui-review` | Screenshots at 390 px and 1280 px plus measurements (contrast against real backgrounds, type drift, tap targets, overflow, template tells, input and touch settings), a source lint, a manual checklist and a report format. Supports multi-step flows for apps and games. |
| `design-system-setup` | Interview, palette with contrast-checked text variants, type scale, radii and motion policy as Tailwind 4 `@theme` (or Tailwind 3 config), a per-project `.claude/ui-profile.md`, and migration of old classes. |
| `ui-redesign` | The workflow: audit → verdicts → benchmark → structure → options → HTML mockup → branch → phone preview → review loop → ship on OK. |

Scripts (Python 3.10+, no dependencies except Playwright for the audit):

- `ui-review/scripts/audit.py`: renders pages or flows, saves full and
  first-screen screenshots, writes `report.md` / `report.json`.
- `ui-review/scripts/lint.py`: scans `src/` for the same problems, with
  file:line, including screens that only appear after clicks.
- `design-system-setup/scripts/contrast.py`: WCAG ratios, nearest readable
  variant of a brand color (`--fix`), text color for a colored fill
  (`--ink`), pair matrix.

## Install

As a Claude Code plugin:

```
/plugin marketplace add diegosalasmartinez/ui-kit
/plugin install ui-kit@diego-ui-kit
```

From a terminal, for one project only (writes the project's
`.claude/settings.json`):

```
claude plugin marketplace add diegosalasmartinez/ui-kit
claude plugin install ui-kit@diego-ui-kit --scope project
```

Or copy `plugins/ui-kit/skills/*` into a project's `.claude/skills/`.

For the audit: `pip install playwright` (it uses the installed Chrome or Edge;
`python -m playwright install chromium` is optional).

## Per project

Each project keeps its own `.claude/ui-profile.md` (template in
`design-system-setup/templates/`): audience, primary action, brand tokens with
contrast numbers, voice, absolute rules and a decision log. The generic rules
give way to it. Every design correction goes into its log so it is never
repeated.
