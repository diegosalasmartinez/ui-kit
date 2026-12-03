#!/usr/bin/env python3
"""WCAG contrast between colors, and the nearest readable variant of a brand color.

  python contrast.py FG BG                 ratio and which levels it passes
  python contrast.py --fix FG BG [--target 4.5]
                                           closest color to FG (same hue, OKLCH
                                           lightness moved as little as possible)
                                           that reaches the target on BG
  python contrast.py --ink BG [--target 4.5]
                                           text color for a colored fill: the
                                           darkest-needed and lightest-needed
                                           shades of BG's own hue that pass on it
  python contrast.py --matrix C1 C2 C3 ... every text/background pair

Colors are hex (#075A91, 075A91, #fff). No dependencies.

Example: the brand yellow #FFD166 on white is 1.5, unreadable as text.
`--fix FFD166 FFFFFF` gives a gold that keeps the hue and passes 4.5:1; use it
for yellow text and borders on light backgrounds, keep the real yellow for fills.
White text on WhatsApp green #25D366 is 2.0; `--ink 25D366` gives a dark green
that reads on it and still looks like part of the button.
"""
import argparse
import sys


def parse(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        sys.exit(f"Not a hex color: {h}")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def to_hex(rgb):
    return "#" + "".join(f"{round(max(0, min(1, c)) * 255):02X}" for c in rgb)


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def delin(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def luminance(rgb):
    r, g, b = (lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    x, y = luminance(a), luminance(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def to_oklch(rgb):
    r, g, b = (lin(c) for c in rgb)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    B = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    import math
    return L, math.hypot(A, B), math.atan2(B, A)


def from_oklch(L, C, H):
    import math
    A, B = C * math.cos(H), C * math.sin(H)
    l = (L + 0.3963377774 * A + 0.2158037573 * B) ** 3
    m = (L - 0.1055613458 * A - 0.0638541728 * B) ** 3
    s = (L - 0.0894841775 * A - 1.2914855480 * B) ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    b = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return r, g, b


def in_gamut(L, C, H):
    """Reduce chroma until the color fits in sRGB; returns gamma-encoded rgb."""
    lo, hi = 0.0, C
    rgb = from_oklch(L, C, H)
    if all(-1e-4 <= c <= 1 + 1e-4 for c in rgb):
        return tuple(delin(max(0, min(1, c))) for c in rgb)
    for _ in range(30):
        mid = (lo + hi) / 2
        if all(-1e-4 <= c <= 1 + 1e-4 for c in from_oklch(L, mid, H)):
            lo = mid
        else:
            hi = mid
    return tuple(delin(max(0, min(1, c))) for c in from_oklch(L, lo, H))


def fix(fg, bg, target):
    L, C, H = to_oklch(fg)
    best = None
    for direction in (-1, 1):
        for step in range(1, 1001):
            L2 = L + direction * step / 1000
            if not 0 <= L2 <= 1:
                break
            cand = in_gamut(L2, C, H)
            if ratio(cand, bg) >= target:
                if best is None or abs(L2 - L) < best[0]:
                    best = (abs(L2 - L), cand)
                break
    return best[1] if best else None


def ink(bg, target):
    """Shades of bg's own hue that reach target as text on bg (dark, light)."""
    L, C, H = to_oklch(bg)
    found = []
    for direction in (-1, 1):
        hit = None
        for step in range(1, 1001):
            L2 = L + direction * step / 1000
            if not 0 <= L2 <= 1:
                break
            cand = in_gamut(L2, C, H)
            if ratio(cand, bg) >= target:
                hit = cand
                break
        found.append(hit)
    return found


def levels(r):
    out = []
    out.append("AAA text" if r >= 7 else "AA text" if r >= 4.5 else "AA large text only (24px+, or 18.7px+ bold)" if r >= 3 else "fails as text")
    if r >= 3:
        out.append("OK for icons/borders (3:1)")
    return ", ".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("colors", nargs="+")
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--matrix", action="store_true")
    ap.add_argument("--ink", action="store_true")
    ap.add_argument("--target", type=float, default=4.5)
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    if a.ink:
        bg = parse(a.colors[0])
        dark, light = ink(bg, a.target)
        print(f"Text on {to_hex(bg)} (white {ratio((1, 1, 1), bg):.2f}:1, black {ratio((0, 0, 0), bg):.2f}:1)")
        for name, c in (("dark ink", dark), ("light ink", light)):
            print(f"  {name}: " + (f"{to_hex(c)} ({ratio(c, bg):.2f}:1)" if c else f"none reaches {a.target}:1"))
        return

    if a.matrix:
        cols = [parse(c) for c in a.colors]
        names = [to_hex(c) for c in cols]
        print("text \\ bg  " + "  ".join(f"{n:>8}" for n in names))
        for i, fg in enumerate(cols):
            row = [f"{ratio(fg, bg):8.2f}" if i != j else "       -" for j, bg in enumerate(cols)]
            print(f"{names[i]:>9}  " + "  ".join(row))
        print("\n>= 4.5 normal text · >= 3 large text, icons, borders · >= 7 long reading text")
        return

    if len(a.colors) != 2:
        sys.exit("Give FG and BG")
    fg, bg = parse(a.colors[0]), parse(a.colors[1])
    r = ratio(fg, bg)
    print(f"{to_hex(fg)} on {to_hex(bg)}: {r:.2f}:1 — {levels(r)}")
    if a.fix:
        if r >= a.target:
            print(f"Already reaches {a.target}:1")
            return
        c = fix(fg, bg, a.target)
        if not c:
            sys.exit(f"No variant of that hue reaches {a.target}:1 on {to_hex(bg)}")
        print(f"Nearest that reaches {a.target}:1: {to_hex(c)} ({ratio(c, bg):.2f}:1)")


if __name__ == "__main__":
    main()
