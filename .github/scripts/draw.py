"""Shared drawing tools, and the hero: the last year on GitHub as a city. Standard library only.

One tower per day, one lit window per contribution. The other scenes are in scenes.py.
No SVG filters anywhere: glows are gradients, so the pictures stay smooth on slow computers.
"""
import json
import math
import random
from pathlib import Path

GLYPHS = json.loads((Path(__file__).resolve().parents[2] / "assets" / "glyphs.json").read_text(encoding="utf-8"))
INK, BLUE, CORAL, LILAC, PINK, MINT, YELLOW = "#0c0c16", "#2b3cff", "#ff6a2b", "#aab2ff", "#ffb3d1", "#8ef0c8", "#ffe27a"
STILL = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def width(s, size, font="500", track=0):
    f = GLYPHS[font]
    return sum(f.get(c, f["?"])[0] + track for c in str(s)) * size / 1000


def text(s, x, y, size, fill, font="500", anchor="start", track=0):
    """Text as outlines. font: "500", "700" or "display"."""
    f, k = GLYPHS[font], size / 1000
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * width(s, size, font, track)
    out, pen = [], 0
    for c in str(s):
        adv, d = f.get(c, f["?"])
        if d:
            out.append(f'<path transform="translate({pen})" d="{d}"/>')
        pen += adv + track
    return f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({k:.4f})">{"".join(out)}</g>'


def big(s, x, y, size, fill="#fff", anchor="start"):
    return text(s, x, y, size, fill, "display", anchor, -35)


def cut(s, size, w, font="500"):
    s = str(s)
    if width(s, size, font) <= w:
        return s
    while s and width(s + "…", size, font) > w:
        s = s[:-1]
    return s.rstrip(" ,.;:") + "…"


def fade(name, *stops, angle=(0, 0, 0, 1)):
    """A linear gradient. stops: (offset, colour[, opacity])"""
    x1, y1, x2, y2 = angle
    return f'<linearGradient id="{name}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">' + "".join(f'<stop offset="{s[0]}" stop-color="{s[1]}"' + (f' stop-opacity="{s[2]}"' if len(s) > 2 else "") + "/>" for s in stops) + "</linearGradient>"


def light(name, color, strength=1.0):
    """A soft light that falls off like a real one."""
    return f'<radialGradient id="{name}">' + "".join(f'<stop offset="{o}" stop-color="{color}" stop-opacity="{a * strength:.3f}"/>' for o, a in ((0, 1), (.2, .74), (.4, .42), (.6, .18), (.8, .05), (1, 0))) + "</radialGradient>"


def glow(name, x, y, rx, ry=None, cls="", extra=""):
    return f'<ellipse{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} cx="{x}" cy="{y}" rx="{rx}" ry="{ry or rx}" fill="url(#{name})"{extra}/>'


def loop(name, seconds, frames, ease="ease-in-out", delay=0.0, extra=""):
    """One looping CSS animation: frames is {percent or "a%,b%": css}."""
    k = "".join(f"{p if isinstance(p, str) else f'{p:.2f}%'}{{{css}}}" for p, css in frames.items())
    return f".{name}{{{extra}animation:{name} {seconds}s {delay}s {ease} infinite}}@keyframes {name}{{{k}}}"


def frame(w, h, bg, css, body, label, defs="", rx=26, edge="#fff"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}"><style>{css}{STILL}</style>'
            f'<defs><clipPath id="card"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>{defs}</defs><g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="{bg}"/>{body}</g>'
            f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx - .75}" fill="none" stroke="{edge}" stroke-opacity=".12" stroke-width="1.5"/></svg>\n')


def ridge(y, height, seed, w=900, rough=.55, bottom=600, peak=None):
    """A mountain line by midpoint displacement. peak: where along the width it is highest, 0 to 1."""
    r = random.Random(seed)
    pts, amp = [0.0, 1.0 if peak else r.random(), 0.0] if peak else [r.random() for _ in range(5)], .5
    while len(pts) < 130:
        nxt = []
        for a, b in zip(pts, pts[1:]):
            nxt += [a, (a + b) / 2 + r.uniform(-amp, amp) * .5]
        pts, amp = nxt + [pts[-1]], amp * rough
    lo, hi = min(pts), max(pts)
    n = len(pts) - 1
    return f"M-10 {bottom}L" + "L".join(f"{-10 + (w + 20) * i / n:.1f} {y - height * (p - lo) / (hi - lo):.1f}" for i, p in enumerate(pts)) + f"L{w + 10} {bottom}Z"


DOTS = {"Z": "11111 00001 00010 00100 01000 10000 11111", "I": "111 010 010 010 010 010 111", "K": "10001 10010 10100 11000 10100 10010 10001",
        "A": "01110 10001 10001 11111 10001 10001 10001", "T": "11111 00100 00100 00100 00100 00100 00100", "O": "01110 10001 10001 10001 10001 10001 01110"}


def drones(word, cx, y, gap):
    """A drone show: points of light that gather into the word."""
    r, spots, x = random.Random(11), [], 0
    for ch in word:
        rows = DOTS.get(ch, DOTS["I"]).split()
        spots += [(x + i, j) for j, row in enumerate(rows) for i, v in enumerate(row) if v == "1"]
        x += len(rows[0]) + 1.6
    x -= 1.6
    out = ""
    for i, j in spots:
        px, py = cx + (i - x / 2) * gap, y + j * gap
        a, d = r.uniform(0, math.tau), r.uniform(60, 260)
        out += f'<circle class="dr" style="--x:{d * math.cos(a):.0f}px;--y:{abs(d * math.sin(a)) * .45 + 20:.0f}px;animation-delay:{i * .012:.2f}s" cx="{px:.1f}" cy="{py:.1f}" r="6" fill="url(#dg)"/>'
    return out


def city(days, name, line, alias, night=True):
    W, H, GY, PX, DY, SK = 880, 560, 372, 15.1, 11.5, 5.4
    c = ({"sky": [(0, "#04050f"), (.3, "#0a0d3c"), (.52, "#2130d8"), (.63, "#8a4fd0"), (.7, "#ff7a45"), (.76, "#ffb27a")], "ground": [(0, "#141a5c"), (1, "#070818")], "name": "#ffffff", "ink": "#ffffff", "soft": "#b4bbf2",
          "front": [(0, "#5f6dff"), (1, "#161a52")], "side": "#0d1038", "roof": "#a9b2ff", "lit": "#ffe0a0", "far": "#2a1f86", "near": "#1b1560", "lot": "#6f7dff", "pool": CORAL}
         if night else
         {"sky": [(0, "#1f33f0"), (.35, "#5068ff"), (.6, "#a9b6ff"), (.7, "#ffd3bb"), (.76, "#fff0e4")], "ground": [(0, "#dfe3ff"), (1, "#f7f7ff")], "name": "#ffffff", "ink": INK, "soft": "#4a4f7d",
          "front": [(0, "#ffffff"), (1, "#c9d0ff")], "side": "#8f9bf0", "roof": "#ffffff", "lit": "#ff6a2b", "far": "#7f8ff5", "near": "#5f70ea", "lot": "#6272f0", "pool": "#2b3cff"})
    total = sum(n for _, n in days)
    lots, towers, months, last = "", "", "", None
    cells = [((i + (days[0][0].weekday() + 1) % 7) // 7, (day.weekday() + 1) % 7, day, n) for i, (day, n) in enumerate(days)]
    for w, d, day, n in sorted(cells, key=lambda t: (t[1], t[0])):
        x, y = 70 + w * PX - d * SK, GY + d * DY
        if not n:
            lots += f"M{x:.1f} {y:.1f}h9.5l2.6-5.6h-9.5Z"
            continue
        cols = 1 if n <= 5 else 2
        floors = math.ceil(n / cols)
        h = floors * 8.6 + 5
        wins = "".join(f"M{x + 2 + q % cols * (7.6 / cols + .5):.1f} {y - h + 4.4 + q // cols * 8.6:.1f}h{7 / cols - (.4 if cols > 1 else 0):.1f}v4.6h-{7 / cols - (.4 if cols > 1 else 0):.1f}Z" for q in range(n))
        t = .25 + w * .022
        towers += (f'<ellipse cx="{x + 5:.0f}" cy="{y + 2:.0f}" rx="{16 + min(n, 20)}" ry="7" fill="url(#pool)"/><g class="w" style="animation-delay:{t:.2f}s"><path fill="url(#front)" d="M{x:.1f} {y:.1f}v-{h:.1f}h11v{h:.1f}Z"/>'
                   f'<path fill="{c["side"]}" d="M{x + 11:.1f} {y:.1f}v-{h:.1f}l3.4-5.4v{h:.1f}Z"/><path fill="{c["roof"]}" d="M{x:.1f} {y - h:.1f}h11l3.4-5.4h-11Z"/></g><path class="l{" tw" if (w * 5 + d) % 7 == 0 else ""}" style="animation-delay:{t + .7:.2f}s" fill="{c["lit"]}" d="{wins}"/>')
    for w, d, day, n in cells:
        if day.day <= 7 and day.month != last and w < 51:
            last = day.month
            months += text(day.strftime("%b"), 70 + w * PX - 6 * SK, GY + 6 * DY + 42, 14, c["soft"])
    road = GY + 6 * DY + 16
    r = random.Random(4)
    stars = "".join(f'<circle cx="{r.uniform(10, 870):.0f}" cy="{r.uniform(8, 215):.0f}" r="{r.choice((.7, .9, 1.3))}" opacity="{r.uniform(.3, .9):.2f}"/>' for _ in range(70)) if night else ""
    trail = "".join(f'<g class="{k}" style="animation-duration:{s}s;animation-delay:-{o}s"><rect x="-190" y="{road + dy}" width="180" height="2.6" rx="1.3" fill="url(#{g})"/></g>' for k, s, o, dy, g in (("go", 7, 1, 0, "t1"), ("go", 9, 6, 1, "t1"), ("back", 8, 3, 7, "t2"), ("back", 6, 5, 8, "t2"), ("go", 11, 9, 0, "t1")))
    size = min(190, 190 * 806 / width(name, 190, "display", -35))
    first = name.split(" ")[0]                                       # the mosque stands in the gap between the names
    m = 440 - width(name, size, "display", -35) / 2 + width(first + " ", size, "display", -35) - 14
    mosque = (f'<g fill="{c["roof"]}"><path opacity=".95" d="M{m - 52} {GY - 8}L{m} {GY - 62}V{GY - 8}Z"/><path opacity=".55" d="M{m + 52} {GY - 8}L{m} {GY - 62}V{GY - 8}Z"/><path opacity=".3" d="M{m - 20} {GY - 8}L{m} {GY - 62}L{m + 14} {GY - 8}Z" fill="{c["side"]}"/>'
              + "".join(f'<path d="M{m + q - 1.6} {GY - 8}L{m + q} {GY - 100}l1.6 92Z"/>' for q in (-70, -58, 58, 70)) + "</g>")
    css = ("@keyframes rise{from{transform:scaleY(0)}}@keyframes on{from{opacity:0}}.w{transform-box:fill-box;transform-origin:50% 100%;animation:rise 1.1s cubic-bezier(.16,1,.3,1) both}.l{animation:on .8s both}.tw{animation:on .8s both,tw 7s 4s infinite}@keyframes tw{46%,58%{opacity:1}50%,54%{opacity:.25}}"
           ".nm{animation:nm 1.6s cubic-bezier(.16,1,.3,1) both}@keyframes nm{from{transform:translateY(90px);opacity:0}}"
           + loop("a1", 26, {"50%": "transform:translate(150px,-30px)"}) + loop("a2", 32, {"50%": "transform:translate(-190px,24px)"}) +
           loop("dr", 16, {"0%,2%": "transform:translate(var(--x),var(--y));opacity:0", "7%": "opacity:.9", "17%,86%": "transform:none;opacity:1", "97%,100%": "transform:translate(calc(var(--x)*-1),var(--y));opacity:0"}, "cubic-bezier(.6,0,.2,1)") +
           ".go{transform:translateX(420px);animation:go linear infinite}@keyframes go{from{transform:none}to{transform:translateX(1090px)}}.back{transform:translateX(700px);animation:back linear infinite}@keyframes back{from{transform:translateX(1090px)}to{transform:none}}")
    defs = (fade("sky", *c["sky"]) + fade("ground", *c["ground"]) + '<linearGradient id="front" gradientUnits="userSpaceOnUse" x1="0" y1="200" x2="0" y2="450">' + "".join(f'<stop offset="{o}" stop-color="{k}"/>' for o, k in c["front"]) + "</linearGradient>" +
            light("pool", c["pool"], .5 if night else .22) + light("o1", "#5a49ff" if night else "#ffffff", .55) + light("o2", CORAL, .6 if night else .4) + f'<radialGradient id="dg"><stop offset=".28" stop-color="#fff"/><stop offset=".36" stop-color="{"#aab2ff" if night else "#fff"}" stop-opacity=".45"/><stop offset="1" stop-color="{"#aab2ff" if night else "#fff"}" stop-opacity="0"/></radialGradient>' +
            fade("haze", (0, "#ff9a62" if night else "#ffe2d2", 0), (1, "#ff8a5c" if night else "#fff0e6", .38 if night else .7)) + fade("t1", (0, "#ffd9a8", 0), (1, "#ffffff" if night else CORAL), angle=(0, 0, 1, 0)) + fade("t2", (0, "#ff5a3c"), (1, "#ff5a3c", 0), angle=(0, 0, 1, 0)))
    body = (f'<rect width="{W}" height="{H}" fill="url(#sky)"/>{glow("o1", 250, 210, 420, 210, "a1")}{glow("o2", 660, 350, 460, 150, "a2")}<g fill="#fff">{stars}</g>{drones(alias, 440, 58, 8.4)}'
            f'<path fill="{c["far"]}" opacity=".55" d="{ridge(352, 92, 8, peak=.5)}"/><g class="nm">{big(name, 440, 338, size, c["name"], "middle")}</g>'
            f'<path fill="{c["near"]}" opacity=".9" d="{ridge(364, 46, 21)}"/><rect y="250" width="{W}" height="114" fill="url(#haze)"/>'
            f'<rect y="{GY - 12}" width="{W}" height="{H - GY + 12}" fill="url(#ground)"/>{mosque}<path fill="{c["lot"]}" opacity="{.3 if night else .26}" d="{lots}"/>{towers}{trail}{months}'
            f'{text(line, 40, H - 30, 25, c["ink"], "700")}{text(f"{total} contributions, one lit window each", 840, H - 31, 18, c["soft"], "500", "end")}')
    return frame(W, H, INK, css, body, f"{name}, also known as {alias}. {line} A drawing of Islamabad where every tower is a day on GitHub and every lit window is one of {total} contributions in the last year.", defs, edge="#fff" if night else "#0c0c16")
