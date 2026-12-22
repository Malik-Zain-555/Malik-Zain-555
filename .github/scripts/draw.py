"""Draws the pictures in the README with nothing but the standard library.

city()      the last year on GitHub as a city: one building per day, one lit window per contribution
building()  a project's score as a building with 100 windows
site()      a project that is still being built
"""
import datetime as dt
import json
import math
import random
from pathlib import Path

GLYPHS = json.loads((Path(__file__).resolve().parents[2] / "assets" / "glyphs.json").read_text(encoding="utf-8"))

NIGHT = {"sky": ["#0f1540", "#2b2c74", "#7b4f86"], "far": "#3c3a78", "near": "#262b63", "ground": "#1b2152", "lot": "#24505a",
         "front": "#3a4696", "side": "#232b68", "roof": "#5a68bd", "lit": "#ffcb5c", "dark": "#29327a",
         "text": "#ffffff", "soft": "#cfd3f7", "orb": "#f6ecd2", "mosque": "#c9c6ea"}
DAY = {"sky": ["#8fd0f0", "#c4e8f5", "#f4f6e6"], "far": "#8dbfae", "near": "#5b9c84", "ground": "#d9dfd3", "lot": "#8cc587",
       "front": "#ffffff", "side": "#b9c6d6", "roof": "#e9eef3", "lit": "#ef7d1a", "dark": "#d3deea",
       "text": "#12305a", "soft": "#234a78", "orb": "#fff3b8", "mosque": "#f7f9f4"}


def text(s, x, y, size, fill, weight=600, anchor="start", track=0):
    font, k = GLYPHS[str(weight)], size / 1000
    s = [c if c in font else "?" for c in str(s)]
    width = sum(font[c][0] + track for c in s) * k
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    out, pen = [], 0
    for c in s:
        adv, d = font[c]
        if d:
            out.append(f'<path transform="translate({pen})" d="{d}"/>')
        pen += adv + track
    return f'<g fill="{fill}" transform="translate({x:.1f} {y}) scale({k:.4f})">{"".join(out)}</g>'


def hills(base, height, seed, step=22, width=880):
    """A ridge line that looks natural and is the same on every run."""
    r = random.Random(seed)
    a, b, c = (r.uniform(0, 6) for _ in range(3))
    pts = []
    for x in range(-step, width + step * 2, step):
        n = .55 + .28 * math.sin(x / 130 + a) + .17 * math.sin(x / 53 + b) + .08 * math.sin(x / 21 + c)
        pts.append(f"{x} {base - height * n:.1f}")
    return f"M{-step} {base}L" + "L".join(pts) + f"L{width + step} {base}Z"


def mosque(x, y, c):
    """Faisal Mosque: a tent-shaped hall between four minarets."""
    m = "".join(f"M{x + dx - 1.6} {y}L{x + dx - 1} {y - h + 12}L{x + dx} {y - h}L{x + dx + 1} {y - h + 12}L{x + dx + 1.6} {y}Z"
                for dx, h in ((-50, 74), (-37, 62), (37, 62), (50, 74)))
    return (f'<path fill="{c["mosque"]}" d="{m}M{x - 32} {y}L{x} {y - 44}L{x + 32} {y}Z"/>'
            f'<path fill="{c["near"]}" opacity=".35" d="M{x} {y - 44}L{x + 32} {y}H{x + 9}ZM{x} {y - 44}L{x - 13} {y}H{x - 8}Z"/>')


def city(days, name, line, night=True):
    """days: [(date, contributions)] oldest first, starting on a Sunday, as GitHub's calendar gives them."""
    c = NIGHT if night else DAY
    X0, Y0, WK, DX, DY = 54, 318, 14.7, 4, 11.5     # origin, week spacing, shift per weekday row
    W, SX, SY, TOP = 9.8, 2.9, 7.6, 150             # front width, depth of a building, tallest allowed
    total = sum(n for _, n in days)
    lots, weeks, months, seen = [], {}, [], None
    for i, (date, n) in enumerate(days):
        w, d = divmod(i, 7)
        x, y = X0 + w * WK - d * DX, Y0 + d * DY
        if d == 0 and date.month != seen:
            if seen is not None and w < 52:
                months.append((x - 6 * DX, date.strftime("%b")))
            seen = date.month
        if not n:
            lots.append(f"M{x:.1f} {y:.1f}h{W}l{SX} {-SY}h{-W}Z")
            continue
        floors = math.ceil(n / 2)
        fh = min(9, TOP / floors)
        h = floors * fh + 3
        t, r = y - h, x + W
        body = (f'<path fill="{c["front"]}" d="M{x:.1f} {y:.1f}V{t:.1f}h{W}V{y:.1f}Z"/>'
                f'<path fill="{c["side"]}" d="M{r:.1f} {y:.1f}V{t:.1f}l{SX} {-SY}V{y - SY:.1f}Z"/>'
                f'<path fill="{c["roof"]}" d="M{x:.1f} {t:.1f}l{SX} {-SY}h{W}l{-SX} {SY}Z"/>')
        lit = dark = ""
        for k in range(floors * 2):
            fl, col = divmod(k, 2)
            p = f"M{x + 1.6 + col * 3.8:.1f} {y - fl * fh - fh + .6:.1f}h2.8v{fh * .6:.1f}h-2.8Z"
            if k < n:
                lit += p
            else:
                dark += p
        weeks.setdefault(w, []).append(body + (f'<path fill="{c["dark"]}" d="{dark}"/>' if dark else "") + f'<path class="l" fill="{c["lit"]}" d="{lit}"/>')
    blocks = "".join(f'<g class="w" style="animation-delay:{.2 + w * .03:.2f}s">{"".join(b)}</g>' for w, b in sorted(weeks.items()))
    r = random.Random(7)
    stars = "".join(f'<circle cx="{r.randint(10, 870)}" cy="{r.randint(8, 190)}" r="{r.choice((.7, .9, 1.3))}"/>' for _ in range(46)) if night else ""
    orb = f'<path fill="{c["orb"]}" d="M790 47A27 27 0 1 1 764 81A23 23 0 0 0 790 47Z"/>' if night else f'<circle cx="790" cy="74" r="27" fill="{c["orb"]}"/>'
    front = Y0 + 6 * DY
    alt = f"{name}. {line} A drawing of Islamabad where every building is a day on GitHub and every lit window is one of {total} contributions in the last year."
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="456" viewBox="0 0 880 456" role="img" aria-label="{alt}">
<style>.w{{transform-box:fill-box;transform-origin:50% 100%;animation:r .6s cubic-bezier(.2,.8,.3,1) both}}.l{{animation:o .9s 2.1s both}}@keyframes r{{from{{transform:scaleY(0)}}}}@keyframes o{{from{{opacity:0}}}}@media(prefers-reduced-motion:reduce){{.w,.l{{animation:none}}}}</style>
<defs><linearGradient id="s" x2="0" y2="1"><stop stop-color="{c["sky"][0]}"/><stop offset=".45" stop-color="{c["sky"][1]}"/><stop offset=".75" stop-color="{c["sky"][2]}"/></linearGradient><clipPath id="c"><rect width="880" height="456" rx="14"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="880" height="456" fill="url(#s)"/><g fill="#fff" opacity=".75">{stars}</g>{orb}
<path fill="{c["far"]}" d="{hills(312, 108, 5)}"/><path fill="{c["near"]}" d="{hills(312, 58, 11)}"/>{mosque(470, 309, c)}
<rect y="306" width="880" height="150" fill="{c["ground"]}"/><path fill="{c["lot"]}" d="{"".join(lots)}"/>
{blocks}
{text(name, 38, 92, 78, c["text"], 900, track=-22)}
{text(line, 41, 130, 27, c["soft"])}
{"".join(text(m, x, front + 19, 12.5, c["soft"]) for x, m in months)}
{text(f"One building per day, one lit window per contribution. {total} in the last year.", 30, front + 45, 16.5, c["text"])}
</g></svg>
'''


def building(lit, label):
    """100 windows, one per percent."""
    c, x, y, s = NIGHT, 14, 34, 11.6
    w, h = s * 10 + 8, s * 1.35 * 10 + 16
    wins = {True: "", False: ""}
    for k in range(100):
        row, col = divmod(k, 10)
        wins[k < lit] += f"M{x + 5.6 + col * s:.1f} {y + h - 12 - (row + 1) * s * 1.35 + 4:.1f}h8v10.4h-8Z"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="170" height="210" viewBox="0 0 170 210" role="img" aria-label="{label}">
<path fill="#4f9a78" d="M0 {y + h}h170v5h-170Z"/><path fill="{c["side"]}" d="M{x + w} {y + h}V{y}l16-13V{y + h - 8}Z"/><path fill="{c["roof"]}" d="M{x} {y}l16-13h{w}l-16 13Z"/><path fill="{c["front"]}" d="M{x} {y}h{w}v{h}h{-w}Z"/>
<path fill="{c["dark"]}" d="{wins[False]}"/><path fill="{c["lit"]}" d="{wins[True]}"/></svg>
'''


def site(label):
    """Four finished floors, open steel above them, and a crane."""
    c = NIGHT
    wins = "".join(f"M{25 + col * 11.6:.1f} {190 - row * 15.6:.1f}h8v-10.4h-8Z" for row in range(4) for col in range(7))
    steel = "".join(f"M{20 + i * 21.5} 132V70" for i in range(5)) + "M20 101H106M20 70H106"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="170" height="210" viewBox="0 0 170 210" role="img" aria-label="{label}">
<path fill="#4f9a78" d="M0 198h170v5h-170Z"/><path fill="{c["side"]}" d="M106 198V132l14-11V191Z"/><path fill="{c["front"]}" d="M20 132h86v66h-86Z"/><path fill="{c["lit"]}" d="{wins}"/>
<path fill="none" stroke="{c["roof"]}" stroke-width="3.4" d="{steel}"/>
<path fill="none" stroke="#ef7d1a" stroke-width="3.4" stroke-linejoin="round" d="M140 198V22M150 198V22M140 198l10-16-10-16 10-16-10-16 10-16-10-16 10-16-10-16 10-16-10-16 10-16M24 30H166M24 30L145 12L166 30M145 12V30"/><path fill="#ef7d1a" d="M156 30h11v15h-11Z"/><path stroke="#8b93c9" stroke-width="1.6" d="M58 31V52"/><path fill="{c["roof"]}" d="M44 52h28v6h-28Z"/></svg>
'''
