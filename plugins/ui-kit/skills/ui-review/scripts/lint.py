#!/usr/bin/env python3
"""Scan an Astro/Tailwind source tree for template tells and design-system drift.

  python lint.py [SRC_DIR ...] [--only rule,rule] [--skip rule,rule] [--max 6]

Default SRC_DIR is ./src. Reads .astro .tsx .jsx .ts .js .vue .svelte .html
.css .md .mdx. It complements audit.py: the audit sees the rendered page,
this sees every state, including screens that only appear after clicks.

Every hit is a question, not a verdict: report it, then decide with the
owner whether it stays (see ai-tells.md for how to judge each one).
"""
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

EXTS = {".astro", ".tsx", ".jsx", ".ts", ".js", ".mjs", ".vue", ".svelte", ".html", ".css", ".md", ".mdx"}
SKIP_DIRS = {"node_modules", "dist", ".astro", ".git", ".vercel", ".netlify", ".wrangler", "public"}

DEFAULT_HUES = "red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose"
NEUTRALS = re.compile(r"(?<![\w-])(?:[a-z0-9]+:)*(?:bg|text|border|from|via|to|ring|divide)-(?:slate|gray|zinc|neutral|stone)-\d{2,3}(?:/\d+)?(?![\w-])")
SCALE_RE = re.compile(r"--text-(?:display|h1|body|lead|caption)\b|\b(?:display|lead|caption)\s*:\s*\[")
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U0001F000-\U0001F2FF☀-⛿✀-➿⭐⭕]")

# rule id -> (regex, message)
LINE_RULES = {
    "adhoc-type": (re.compile(r"(?<![\w-])(?:[a-z0-9]+:)*(text-(?:xs|sm|base|lg|xl|[2-9]xl)|text-\[\d[^\]]*\]|leading-[\w\[\].-]+)(?![\w-])"),
                   "font size or line height outside the type scale; map it to a role (display, h1, h2, h3, lead, body, small, caption)"),
    "gradient": (re.compile(r"bg-gradient-to-\w+|bg-linear-\S+|bg-radial\S*|bg-conic\S*|linear-gradient\(|radial-gradient\(|conic-gradient\("),
                 "gradient background; prefer one solid brand color, tints of it, or a real photo"),
    "gradient-text": (re.compile(r"bg-clip-text|background-clip:\s*text"), "gradient text, the #1 tell of a generated landing"),
    "blur-blob": (re.compile(r"(?<![\w-])blur-(?:2xl|3xl)(?![\w-])|filter:\s*blur\(\s*(?:[3-9]\d|\d{3,})px"), "large blur, usually a decorative blob"),
    "glass": (re.compile(r"backdrop-blur[\w-]*|backdrop-filter:\s*blur"), "glassmorphism panel"),
    "infinite-motion": (re.compile(r"animate-(?:ping|pulse|bounce|spin|float)\b|animation:[^;]*\binfinite\b"), "endless animation; is anything really live or loading?"),
    "hover-lift": (re.compile(r"hover:(?:scale-\d+|-translate-y-\S+)|active:scale-\d+"), "hover grow/lift on every button: template motion, and nothing on touch screens"),
    "violet": (re.compile(r"\b(?:indigo|violet|purple)-\d{2,3}\b|#(?:6366F1|8B5CF6|7C3AED|4F46E5|A855F7)\b", re.I), "default AI violet/indigo"),
    "default-palette": (re.compile(rf"(?<![\w-])(?:[a-z0-9]+:)*(?:bg|text|border|from|via|to|ring|shadow|fill|stroke|outline|divide|accent|caret|placeholder)-(?:{DEFAULT_HUES})-\d{{2,3}}(?:/\d+)?(?![\w-])"),
                        "Tailwind default accent color instead of a brand token"),
    "dim-text": (re.compile(r"(?<![\w-])text-white/(?:[1-6]0|[1-6]5)(?![\w-])"), "semi-transparent white text: on dark backgrounds reading text needs 7:1"),
    "reading-width": (re.compile(r"(?<![\w-])max-w-(?:prose|md|lg|xl|2xl|3xl)(?![\w-])"), "narrow max-width: Diego's default is text at full container width (articles excepted); confirm it is a layout column, not a reading measure"),
    "no-zoom": (re.compile(r"user-scalable\s*=\s*no|maximum-scale\s*=\s*1(?:\.0)?\b"), "disables pinch zoom for everyone; use touch-action: manipulation on the controls instead"),
}


def class_strings(line):
    """Class lists on a line: class=, className=, class:list, @apply."""
    out = re.findall(r"""class(?:Name)?\s*=\s*["'`{]([^"'`}]*)""", line)
    out += re.findall(r"@apply\s+([^;]+);?", line)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dirs", nargs="*", default=["src"])
    ap.add_argument("--only")
    ap.add_argument("--skip")
    ap.add_argument("--max", type=int, default=6, help="locations shown per rule")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    only = set(a.only.split(",")) if a.only else None
    skip = set(a.skip.split(",")) if a.skip else set()

    files = []
    for d in a.dirs:
        root = Path(d)
        if root.is_file():
            files.append(root)
            continue
        for p in root.rglob("*"):
            if p.suffix in EXTS and p.is_file() and not (set(p.parts) & SKIP_DIRS):
                files.append(p)
    if not files:
        sys.exit(f"No source files under {a.dirs}")
    # Theme files outside src only tell us whether a type scale exists.
    theme_files = [p for p in Path(".").glob("tailwind.config.*") if p.is_file()]

    hits = defaultdict(list)
    counts = defaultdict(int)
    rounded = defaultdict(int)
    text_center = 0
    has_reduced_motion = False
    has_touch_manip = False
    has_buttons = False
    has_scale = any(SCALE_RE.search(t.read_text(encoding="utf-8", errors="ignore")) for t in theme_files)
    neutrals = 0

    for f in files:
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        is_prose = f.suffix in {".md", ".mdx"}
        for n, line in enumerate(lines, 1):
            loc = f"{f.as_posix()}:{n}"
            if "prefers-reduced-motion" in line or re.search(r"motion-(?:safe|reduce):", line):
                has_reduced_motion = True
            if "touch-action" in line or "touch-manipulation" in line:
                has_touch_manip = True
            if re.search(r"<button\b|role=\"button\"", line):
                has_buttons = True
            if re.search(r"--text-(?:display|h1|body|lead|caption)\b|\b(?:display|lead|caption)\s*:\s*\[", line):
                has_scale = True
            if not is_prose:
                neutrals += len(NEUTRALS.findall(line))
                for rule, (rx, _) in LINE_RULES.items():
                    found = rx.findall(line)
                    if found:
                        counts[rule] += len(found)
                        hits[rule].append((loc, ", ".join(sorted(set(found)))[:90]))
                for cls in class_strings(line):
                    toks = cls.split()
                    for t in toks:
                        m = re.fullmatch(r"(?:[a-z0-9]+:)*rounded(?:-[a-z]+)?-(\w+|\[.*\])", t) or re.fullmatch(r"(?:[a-z0-9]+:)*(rounded)", t)
                        if m:
                            rounded[t.split(":")[-1]] += 1
                    if "text-center" in toks:
                        text_center += 1
                    if "uppercase" in toks and any(t.startswith("tracking-") for t in toks):
                        counts["eyebrow"] += 1
                        hits["eyebrow"].append((loc, cls.strip()[:90]))
                    sizes = [re.fullmatch(r"(?:[a-z0-9]+:)*([wh])-(\d+)", t) for t in toks]
                    ws = {m.group(2) for m in sizes if m and m.group(1) == "w"}
                    hs = {m.group(2) for m in sizes if m and m.group(1) == "h"}
                    big = {w for w in ws & hs if int(w) >= 10}
                    if big and not re.search(r"<(?:button|a|input|label|img)\b", line) and any(t.startswith(("bg-", "from-")) for t in toks) and "items-center" in toks and "justify-center" in toks and any("rounded" in t for t in toks):
                        counts["icon-tile"] += 1
                        hits["icon-tile"].append((loc, cls.strip()[:90]))
            # Emojis anywhere a person reads them (markup and prose, not code comments).
            stripped = line.strip()
            if EMOJI.search(line) and not stripped.startswith(("//", "/*", "*", "#!")):
                counts["emoji"] += 1
                hits["emoji"].append((loc, "".join(EMOJI.findall(line))))
            if f.suffix == ".astro" or f.suffix in {".tsx", ".jsx", ".html"}:
                m = re.search(r"<input\b[^>]*>", line)
                if m and re.search(r'type=["\'](?:text|search)["\']', m.group(0)) or (m and "type=" not in m.group(0)):
                    tag = m.group(0)
                    if not re.search(r"autocorrect|autocapitalize|spellcheck", tag, re.I):
                        counts["input-autocorrect"] += 1
                        hits["input-autocorrect"].append((loc, tag[:90]))

    messages = {rule: msg for rule, (_, msg) in LINE_RULES.items()}
    messages.update({
        "eyebrow": "small uppercase tracked label above a title; if the title reads alone, drop it",
        "icon-tile": "icon inside a colored rounded square: the generic feature card",
        "emoji": "emoji as decoration in UI text",
        "input-autocorrect": "text input without autocorrect/autocapitalize/spellcheck: names and search terms get 'fixed' by the phone keyboard",
    })
    if not has_scale:
        messages["adhoc-type"] = "font size utilities with no type scale defined yet; create one (design-system-setup) and map these to roles"

    def keep(rule):
        return (only is None or rule in only) and rule not in skip

    order = ["gradient-text", "gradient", "violet", "default-palette", "dim-text", "adhoc-type", "infinite-motion", "blur-blob",
             "glass", "hover-lift", "emoji", "eyebrow", "icon-tile", "input-autocorrect", "no-zoom", "reading-width"]
    print(f"# UI lint: {len(files)} files in {', '.join(a.dirs)}\n")
    for rule in order:
        if not keep(rule) or not counts.get(rule):
            continue
        print(f"## {rule} ({counts[rule]}): {messages[rule]}")
        for loc, what in hits[rule][: a.max]:
            print(f"  - {loc}  {what}")
        if len(hits[rule]) > a.max:
            print(f"  - ... {len(hits[rule]) - a.max} more lines")
        print()

    extra = []
    if keep("infinite-motion") and counts.get("infinite-motion") and not has_reduced_motion:
        extra.append("Endless animations and no prefers-reduced-motion / motion-safe anywhere: wrap them so people who turn motion off get none.")
    if keep("touch-action") and has_buttons and not has_touch_manip:
        extra.append("Buttons but no touch-action: manipulation anywhere: rapid taps (counters, steppers, 'next' buttons) can zoom the page on iPhone.")
    total_round = sum(rounded.values())
    if keep("radius") and total_round:
        big = sum(v for k, v in rounded.items() if re.search(r"-(?:xl|2xl|3xl|\[)", k))
        top = ", ".join(f"{k} {v}" for k, v in sorted(rounded.items(), key=lambda x: -x[1])[:5])
        extra.append(f"Radius usage: {top}. {round(100 * big / total_round)}% are xl or larger; decide 2-3 radii by role (control, card, pill) instead of one everywhere.")
    if keep("default-palette") and neutrals:
        extra.append(f"{neutrals} neutral grays straight from Tailwind (slate/gray/zinc...). Fine if chosen on purpose; a brand-tinted neutral scale usually looks less generic.")
    if keep("centered") and text_center:
        extra.append(f"text-center appears in {text_center} class lists; centered everything gives the page no direction. Left-align sections unless the screen is a single focused moment.")
    if extra:
        print("## Overall")
        for e in extra:
            print(f"  - {e}")


if __name__ == "__main__":
    main()
