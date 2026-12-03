#!/usr/bin/env python3
"""Render pages at phone and desktop widths, save screenshots and measure UI problems.

Usage:
  python audit.py URL [URL ...] [--out DIR] [--widths 390,1280] [--steps steps.json]
                  [--dark] [--wait 800]

Needs Playwright for Python (`pip install playwright`). If its bundled Chromium
is not installed it falls back to the installed Chrome or Edge, so
`playwright install chromium` is optional.

--steps runs a flow (an app or game screen that only appears after clicks).
It is a JSON list of one-key objects, run in order on every width:
  {"goto": "/game"}               relative to the first URL
  {"click": "text=Empezar"}       any Playwright selector
  {"fill": ["#name", "Ana"]}
  {"press": ["#name", "Enter"]}   or {"press": "Enter"} for the page
  {"wait": 500}                   milliseconds
  {"eval": "localStorage.clear()"}
  {"shot": "voting"}              screenshot + measurements, labelled
Without --steps every URL gets one shot after load.

Writes <label>-<width>.png (full page), <label>-<width>-fold.png (first
screen), report.json and report.md into --out.
"""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse

MEASURE_JS = r"""
() => {
  const vw = window.innerWidth;
  const cv = document.createElement('canvas'); cv.width = cv.height = 1;
  const cx = cv.getContext('2d', { willReadFrequently: true });
  const cache = new Map();
  // Any CSS color (rgb, oklch, color(), hex...) -> sRGB bytes, via a 1px canvas.
  const rgba = (c) => {
    if (cache.has(c)) return cache.get(c);
    cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1);
    const d = cx.getImageData(0, 0, 1, 1).data;
    const v = { r: d[0], g: d[1], b: d[2], a: d[3] / 255 };
    cache.set(c, v); return v;
  };
  const lum = ({ r, g, b }) => {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
  };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const over = (t, b) => ({ r: t.r * t.a + b.r * (1 - t.a), g: t.g * t.a + b.g * (1 - t.a), b: t.b * t.a + b.b * (1 - t.a), a: 1 });
  const COLOR_RE = /(rgba?\([^)]*\)|oklch\([^)]*\)|oklab\([^)]*\)|lab\([^)]*\)|lch\([^)]*\)|color\([^)]*\)|hsla?\([^)]*\)|#[0-9a-f]{3,8}\b)/gi;
  const hsl = ({ r, g, b }) => {
    r /= 255; g /= 255; b /= 255;
    const mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2;
    if (mx === mn) return { h: 0, s: 0, l };
    const d = mx - mn, s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn);
    let h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
    return { h: h * 60, s, l };
  };
  const isViolet = (c) => { if (c.a < 0.3) return false; const { h, s, l } = hsl(c); return h >= 235 && h <= 290 && s > 0.35 && l > 0.2 && l < 0.8; };

  const shown = (el) => {
    const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && parseFloat(s.opacity) > 0.05;
  };
  const sel = (el) => {
    let s = el.tagName.toLowerCase(); if (el.id) s += '#' + el.id;
    const cls = (typeof el.className === 'string' ? el.className : (el.getAttribute('class') || '')).trim().split(/\s+/).filter(Boolean).slice(0, 4);
    return cls.length ? s + '.' + cls.join('.') : s;
  };
  const txt = (el) => (el.innerText || el.value || el.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 70);

  // Background behind an element: opaque candidates (several for a gradient).
  const backgrounds = (el) => {
    const layers = []; let base = null;
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const s = getComputedStyle(n);
      if (s.backgroundImage && s.backgroundImage !== 'none') {
        if (!s.backgroundImage.includes('gradient')) return { image: true };
        const stops = (s.backgroundImage.match(COLOR_RE) || []).map(rgba).map((c) => over(c, { r: 255, g: 255, b: 255, a: 1 }));
        if (stops.length) { base = stops; break; }
      }
      const c = rgba(s.backgroundColor);
      if (c.a > 0) { if (c.a >= 0.999) { base = [c]; break; } layers.push(c); }
    }
    if (!base) base = [{ r: 255, g: 255, b: 255, a: 1 }];
    return { list: base.map((b0) => layers.reduceRight((acc, l) => over(l, acc), b0)), gradient: base.length > 1 };
  };

  const all = [...document.querySelectorAll('body *')].filter((el) => !el.closest('svg') && shown(el));
  const textEls = all.filter((el) => [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()));

  // --- Contrast and type ---
  const contrastFails = [], dimOnDark = [], overImage = [];
  const sizes = new Map(), families = new Map();
  let tiny = 0;
  for (const el of textEls.slice(0, 3000)) {
    const s = getComputedStyle(el);
    const fs = parseFloat(s.fontSize), fw = parseInt(s.fontWeight, 10) || 400;
    const lh = s.lineHeight === 'normal' ? 'normal' : (parseFloat(s.lineHeight) / fs).toFixed(2);
    const key = `${fs}px / ${lh}`; sizes.set(key, (sizes.get(key) || 0) + 1);
    const fam = s.fontFamily.split(',')[0].replace(/["']/g, '').trim(); families.set(fam, (families.get(fam) || 0) + 1);
    if (fs < 12) tiny++;
    // WCAG exempts disabled controls from contrast (they must still look disabled).
    if (el.closest('button:disabled, input:disabled, select:disabled, textarea:disabled, fieldset:disabled, [aria-disabled="true"]')) continue;
    const t = txt(el);
    // Gradient text (background-clip: text): the glyphs are the gradient stops,
    // drawn over whatever is behind the element.
    const clipEl = [el, el.parentElement].find((n) => n && (getComputedStyle(n).backgroundClip === 'text' || getComputedStyle(n).webkitBackgroundClip === 'text'));
    const bg = backgrounds(clipEl ? clipEl.parentElement : el);
    if (bg.image) { overImage.push({ el: sel(el), text: t }); continue; }
    const inks = clipEl ? (getComputedStyle(clipEl).backgroundImage.match(COLOR_RE) || []).map(rgba) : [rgba(s.color)];
    if (!inks.length) continue;
    const worst = Math.min(...bg.list.flatMap((b) => inks.map((ink) => ratio(over(ink, b), b))));
    const large = fs >= 24 || (fs >= 18.66 && fw >= 700);
    const need = large ? 3 : 4.5;
    if (worst < need) contrastFails.push({ el: sel(el), text: t, ratio: +worst.toFixed(2), need, size: fs, overGradient: bg.gradient });
    const darkBg = bg.list.every((b) => lum(b) < 0.08);
    if (darkBg && !large && t.length > 30 && worst < 7) dimOnDark.push({ el: sel(el), text: t, ratio: +worst.toFixed(2) });
  }

  // --- Tap targets ---
  const small = [];
  for (const el of document.querySelectorAll('a, button, input:not([type=hidden]), select, textarea, [role=button], summary')) {
    if (!shown(el)) continue;
    const s = getComputedStyle(el);
    if (el.tagName === 'A' && s.display === 'inline' && el.closest('p, li')) continue; // link inside a sentence
    let r = el.getBoundingClientRect();
    if (el.tagName === 'INPUT' && (el.type === 'checkbox' || el.type === 'radio')) {
      const lab = el.closest('label') || (el.id && document.querySelector(`label[for="${el.id}"]`));
      if (lab) r = lab.getBoundingClientRect();
    }
    const m = Math.min(r.width, r.height);
    if (m < 44) small.push({ el: sel(el), text: txt(el), w: Math.round(r.width), h: Math.round(r.height), fail: m < 24 });
  }

  // --- Horizontal overflow ---
  const clipped = (el) => { for (let n = el.parentElement; n && n !== document.body; n = n.parentElement) { const ox = getComputedStyle(n).overflowX; if (ox !== 'visible') return true; } return false; };
  const overflow = all.filter((el) => el.getBoundingClientRect().right > vw + 1 && !clipped(el)).slice(0, 8).map((el) => ({ el: sel(el), right: Math.round(el.getBoundingClientRect().right) }));

  // --- AI-template tells ---
  const gradients = all.filter((el) => getComputedStyle(el).backgroundImage.includes('gradient'));
  const gradientText = all.filter((el) => { const s = getComputedStyle(el); return (s.backgroundClip === 'text' || s.webkitBackgroundClip === 'text'); }).map((el) => ({ el: sel(el), text: txt(el) }));
  const blobs = [], glass = [];
  for (const el of all) {
    const s = getComputedStyle(el);
    const m = (s.filter || '').match(/blur\(([\d.]+)px\)/); if (m && parseFloat(m[1]) >= 24) blobs.push({ el: sel(el), blur: +m[1] });
    if ((s.backdropFilter || '').includes('blur')) glass.push(sel(el));
  }
  const infinite = document.getAnimations().filter((a) => a.effect && a.effect.getComputedTiming().iterations === Infinity && a.playState === 'running')
    .map((a) => ({ el: a.effect.target ? sel(a.effect.target) : '?', name: a.animationName || a.id || '' }));
  const emojiRe = /\p{Extended_Pictographic}/u; const emojis = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) { const n = walker.currentNode; if (emojiRe.test(n.textContent) && n.parentElement && shown(n.parentElement)) emojis.push(n.textContent.trim().slice(0, 50)); }
  const eyebrows = textEls.filter((el) => { const s = getComputedStyle(el); return s.textTransform === 'uppercase' && parseFloat(s.letterSpacing) >= 1 && parseFloat(s.fontSize) <= 14; }).map((el) => txt(el));
  const heads = all.filter((el) => /^H[12]$/.test(el.tagName));
  const centered = heads.filter((el) => getComputedStyle(el).textAlign === 'center').length;
  const radii = new Map(); let boxes = 0, round12 = 0;
  for (const el of all) {
    const s = getComputedStyle(el); const r = el.getBoundingClientRect();
    if (r.width * r.height < 2500) continue;
    const hasBox = rgba(s.backgroundColor).a > 0 || parseFloat(s.borderTopWidth) > 0 || s.backgroundImage !== 'none';
    if (!hasBox) continue;
    const rad = parseFloat(s.borderTopLeftRadius) || 0; boxes++; if (rad >= 12) round12++;
    const k = rad >= 999 ? 'pill' : rad + 'px'; radii.set(k, (radii.get(k) || 0) + 1);
  }
  let violet = 0;
  for (const el of all) {
    const s = getComputedStyle(el);
    const cs = [s.backgroundColor, s.color, s.borderTopColor].map(rgba);
    const stops = (s.backgroundImage.match(COLOR_RE) || []).map(rgba);
    if ([...cs, ...stops].some(isViolet)) violet++;
  }
  const tiles = all.filter((el) => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width >= 32 && r.width <= 64 && Math.abs(r.width - r.height) < 4 && (rgba(s.backgroundColor).a > 0 || s.backgroundImage !== 'none') && parseFloat(s.borderTopLeftRadius) >= 8 && el.children.length === 1 && el.querySelector('svg'); }).length;
  const grids = [];
  for (const el of all) {
    const s = getComputedStyle(el); if (!/grid|flex/.test(s.display)) continue;
    const kids = [...el.children].filter(shown); if (kids.length < 3) continue;
    const w = kids.map((k) => Math.round(k.getBoundingClientRect().width));
    const boxed = kids.every((k) => { const ks = getComputedStyle(k); return rgba(ks.backgroundColor).a > 0 || parseFloat(ks.borderTopWidth) > 0; });
    if (boxed && Math.max(...w) - Math.min(...w) <= 2 && kids.every((k) => k.tagName === kids[0].tagName)) grids.push({ el: sel(el), cards: kids.length });
  }
  const h1 = document.querySelector('h1');
  const pills = h1 ? all.filter((el) => { const r = el.getBoundingClientRect(), hr = h1.getBoundingClientRect(); const s = getComputedStyle(el); return r.height < 40 && parseFloat(s.borderTopLeftRadius) >= r.height / 2 - 1 && r.bottom <= hr.top + 1 && hr.top - r.bottom < 80 && txt(el).length > 3 && (rgba(s.backgroundColor).a > 0 || parseFloat(s.borderTopWidth) > 0); }).map((el) => txt(el)) : [];

  // --- App UX ---
  const inputs = [...document.querySelectorAll('input[type=text], input[type=search], input:not([type]), textarea')].filter(shown).map((el) => ({
    el: sel(el), placeholder: el.placeholder || '', autocomplete: el.getAttribute('autocomplete'), autocorrect: el.getAttribute('autocorrect'),
    autocapitalize: el.getAttribute('autocapitalize'), spellcheck: el.getAttribute('spellcheck'), enterkeyhint: el.getAttribute('enterkeyhint'),
  }));
  const buttons = [...document.querySelectorAll('button, [role=button]')].filter(shown);
  const noManipulation = buttons.filter((b) => getComputedStyle(b).touchAction !== 'manipulation').length;
  // Hover rules that grow the element. Walks @media/@layer blocks and native
  // CSS nesting (Tailwind 4 emits `.x { &:hover { ... } }`).
  let hoverScale = 0;
  const walk = (rules, inHover) => {
    for (const r of rules) {
      const hov = inHover || (r.selectorText || '').includes(':hover');
      if (r.style && hov && /(^|[\s;])(scale|transform)\s*:/.test(r.style.cssText) && /scale/.test(r.style.cssText)) hoverScale++;
      if (r.cssRules) walk(r.cssRules, hov);
    }
  };
  for (const sh of document.styleSheets) { try { walk(sh.cssRules, false); } catch { /* cross-origin sheet */ } }

  const top = (m, n = 12) => [...m.entries()].sort((a, b) => b[1] - a[1]).slice(0, n);
  return {
    url: location.href, title: document.title, viewport: vw, pageHeight: document.documentElement.scrollHeight,
    viewportMeta: document.querySelector('meta[name=viewport]')?.content || null,
    h1: [...document.querySelectorAll('h1')].map(txt),
    type: { distinctSizes: sizes.size, sizes: top(sizes), families: top(families, 5), under12px: tiny },
    contrast: { fails: contrastFails.slice(0, 15), failCount: contrastFails.length, dimReadingOnDark: dimOnDark.slice(0, 8), dimCount: dimOnDark.length, overImage: overImage.length },
    tapTargets: { under44: small.length, under24: small.filter((s) => s.fail).length, examples: small.slice(0, 10) },
    overflow: { scrollWidth: document.documentElement.scrollWidth, overflows: document.documentElement.scrollWidth > vw + 1, offenders: overflow },
    tells: {
      gradients: gradients.length, gradientSamples: gradients.slice(0, 5).map(sel), gradientText,
      blurBlobs: blobs.slice(0, 5), glassPanels: glass.length, infiniteAnimations: infinite.slice(0, 8),
      emojis: emojis.slice(0, 10), eyebrowLabels: eyebrows.slice(0, 10), pillAboveH1: pills,
      centeredHeadings: `${centered}/${heads.length}`, radii: top(radii, 5), boxesRadius12plus: boxes ? Math.round(100 * round12 / boxes) + '%' : '0%',
      violetElements: violet, iconTiles: tiles, equalCardGrids: grids.slice(0, 6), hoverScaleRules: hoverScale,
      googleFonts: !!document.querySelector('link[href*="fonts.googleapis"], link[href*="fonts.gstatic"]'),
    },
    app: { textInputs: inputs, buttons: buttons.length, buttonsWithoutTouchManipulation: noManipulation },
    imagesWithoutAlt: [...document.images].filter((i) => shown(i) && !i.hasAttribute('alt')).length,
  };
}
"""


def launch(p):
    try:
        return p.chromium.launch()
    except Exception as first:
        for channel in ("chrome", "msedge"):
            try:
                return p.chromium.launch(channel=channel)
            except Exception:
                continue
        raise first


def summarize(r):
    """Markdown lines for one measured shot."""
    t, c, k = r["tells"], r["contrast"], r["tapTargets"]
    lines = [f"### {r['label']} @ {r['viewport']}px  ({r['url']})", ""]
    lines.append(f"- Screenshots: `{r['shot']}`, first screen `{r['fold']}`")
    lines.append(f"- Page height {r['pageHeight']}px · H1: {r['h1'] or 'none'}")
    lines.append(f"- Type: {r['type']['distinctSizes']} distinct size/line-height pairs; fonts {[f for f, _ in r['type']['families']]}; {r['type']['under12px']} texts under 12px")
    lines.append(f"- Contrast: {c['failCount']} texts under WCAG AA; {c['dimCount']} reading texts under 7:1 on dark; {c['overImage']} over images (check by eye)")
    for f in c["fails"][:6]:
        lines.append(f"  - {f['ratio']} (needs {f['need']}) `{f['el']}` “{f['text']}”" + (" over gradient" if f["overGradient"] else ""))
    lines.append(f"- Tap targets: {k['under44']} under 44px ({k['under24']} under 24px)")
    for e in k["examples"][:5]:
        lines.append(f"  - {e['w']}x{e['h']} `{e['el']}` “{e['text']}”")
    o = r["overflow"]
    lines.append(f"- Horizontal overflow: {'YES ' + str(o['offenders']) if o['overflows'] else 'no'}")
    lines.append("- Template tells:")
    lines.append(f"  - gradients {t['gradients']} {t['gradientSamples'][:3]} · gradient text {[g['text'] for g in t['gradientText']]}")
    lines.append(f"  - blur blobs {len(t['blurBlobs'])} · glass panels {t['glassPanels']} · infinite animations {[a['el'] + ' ' + a['name'] for a in t['infiniteAnimations']]}")
    lines.append(f"  - emojis {t['emojis']} · eyebrow labels {t['eyebrowLabels']} · pill above H1 {t['pillAboveH1']}")
    lines.append(f"  - centered H1/H2 {t['centeredHeadings']} · radii {t['radii']} ({t['boxesRadius12plus']} of boxes ≥12px)")
    lines.append(f"  - violet elements {t['violetElements']} · icon tiles {t['iconTiles']} · equal card grids {t['equalCardGrids']} · hover-scale rules {t['hoverScaleRules']} · Google Fonts {t['googleFonts']}")
    a = r["app"]
    lines.append(f"- App: {a['buttons']} buttons, {a['buttonsWithoutTouchManipulation']} without touch-action: manipulation (double-tap zoom on iOS)")
    for i in a["textInputs"]:
        lines.append(f"  - input `{i['el']}` placeholder “{i['placeholder']}” autocomplete={i['autocomplete']} autocorrect={i['autocorrect']} autocapitalize={i['autocapitalize']} spellcheck={i['spellcheck']} enterkeyhint={i['enterkeyhint']}")
    if r.get("reducedMotionIgnored"):
        lines.append(f"- Reduced motion: {r['reducedMotionIgnored']} infinite animations keep running with prefers-reduced-motion: reduce")
    lines.append("")
    return lines


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--out", default="ui-audit")
    ap.add_argument("--widths", default="390,1280")
    ap.add_argument("--steps", help="JSON file with a flow to run (see docstring)")
    ap.add_argument("--dark", action="store_true", help="emulate prefers-color-scheme: dark")
    ap.add_argument("--wait", type=int, default=800, help="ms to wait after load and after each step")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows consoles default to cp1252

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Playwright is missing: pip install playwright")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    widths = [int(w) for w in args.widths.split(",")]
    steps = json.loads(Path(args.steps).read_text(encoding="utf-8")) if args.steps else None
    base = args.urls[0]
    results = []

    with sync_playwright() as p:
        browser = launch(p)
        for width in widths:
            phone = width < 768
            ctx = browser.new_context(
                viewport={"width": width, "height": 844 if phone else 900},
                device_scale_factor=2 if phone else 1,
                is_mobile=phone, has_touch=phone,
                color_scheme="dark" if args.dark else "light",
            )
            page = ctx.new_page()

            def shoot(label):
                page.wait_for_timeout(args.wait)
                stem = f"{label}-{width}"
                page.screenshot(path=str(out / f"{stem}-fold.png"))
                page.screenshot(path=str(out / f"{stem}.png"), full_page=True)
                r = page.evaluate(MEASURE_JS)
                r.update(label=label, shot=str(out / f"{stem}.png"), fold=str(out / f"{stem}-fold.png"))
                results.append(r)

            if steps:
                page.goto(base, wait_until="networkidle")
                for step in steps:
                    (op, val), = step.items()
                    if op == "goto":
                        page.goto(urljoin(base, val), wait_until="networkidle")
                    elif op == "click":
                        page.click(val)
                    elif op == "fill":
                        page.fill(val[0], val[1])
                    elif op == "press":
                        page.press(val[0], val[1]) if isinstance(val, list) else page.keyboard.press(val)
                    elif op == "wait":
                        page.wait_for_timeout(int(val))
                    elif op == "eval":
                        page.evaluate(val)
                    elif op == "shot":
                        shoot(val)
                    else:
                        sys.exit(f"Unknown step: {op}")
                    if op not in ("shot", "wait"):
                        page.wait_for_timeout(150)
            else:
                for url in args.urls:
                    page.goto(url, wait_until="networkidle")
                    path = urlparse(url).path.strip("/") or "home"
                    shoot(re.sub(r"[^\w.-]+", "_", path)[-60:].strip("_") or "page")
            ctx.close()

        # Infinite animations that ignore prefers-reduced-motion (phone width, first URL).
        ctx = browser.new_context(viewport={"width": widths[0], "height": 844}, reduced_motion="reduce")
        page = ctx.new_page()
        page.goto(base, wait_until="networkidle")
        page.wait_for_timeout(args.wait)
        still = page.evaluate("() => document.getAnimations().filter(a => a.effect && a.effect.getComputedTiming().iterations === Infinity && a.playState === 'running').length")
        ctx.close()
        browser.close()

    for r in results:
        if r["url"].rstrip("/") == base.rstrip("/") and still:
            r["reducedMotionIgnored"] = still

    (out / "report.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    md = ["# UI audit", ""]
    for r in results:
        md += summarize(r)
    (out / "report.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
