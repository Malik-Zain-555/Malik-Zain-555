"""The graphs, the metro map, the arcade and the smaller builds. The apps are in apps.py, the city in draw.py.

Everything loops, because a picture further down the page can start before anyone has scrolled to it.
With reduced motion each scene rests in its finished state.
"""
import datetime as dt
import json
import math
import random
from pathlib import Path

from draw import (BLUE, CORAL, GLYPHS, INK, LILAC, MINT, PINK, YELLOW, big, cut, fade, frame, glow, light, loop, ridge, text, width)

HOUSES = json.loads((Path(__file__).resolve().parents[2] / "assets" / "houses.json").read_text(encoding="utf-8"))
NIGHT = {"bg": INK, "card": "#1a1b2b", "ink": "#ffffff", "soft": "#a9adcb", "line": "#34374f", "off": "#2b2e47", "blue": "#7480ff", "hot": "#ff7a45", "good": MINT, "pink": "#ff9cc6", "gold": YELLOW, "g": .48, "edge": "#fff"}
DAY = {"bg": "#f1f2fb", "card": "#ffffff", "ink": INK, "soft": "#565b7c", "line": "#d3d6ea", "off": "#d9dcee", "blue": BLUE, "hot": "#f2501a", "good": "#0b8f63", "pink": "#d6317f", "gold": "#c98200", "g": .16, "edge": INK}
BOX = "transform-box:fill-box;"
DEEP = {MINT: "#00a36c", PINK: "#c2188f"}                              # pastels turn grey as light, so shine the full colour
ROUND = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'


def mix(a, b, t):
    q = [round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(q)


def head(c, title, *notes, x=40, y=70, size=40, note=22):
    return big(title, x, y, size, c["ink"]) + "".join(text(n, x + 2, y + 36 + i * note * 1.3, note, c["soft"]) for i, n in enumerate(notes))


def drift(c, a, b, w, h):
    """Two slow lights behind a card. Returns (css, defs, shapes)."""
    return (loop("da", 23, {"50%": f"transform:translate({w * .14:.0f}px,{h * .1:.0f}px)"}) + loop("db", 29, {"50%": f"transform:translate(-{w * .16:.0f}px,-{h * .12:.0f}px)"}), light("la", DEEP.get(a, a), c["g"]) + light("lb", DEEP.get(b, b), c["g"]),
            f'<g class="da">{glow("la", w * .12, 0, w * .5, h * .62)}</g><g class="db">{glow("lb", w * .95, h * 1.02, w * .5, h * .6)}</g>')


# ── graphs ───────────────────────────────────────────────────────────────────
def houses(c):
    W, H, X0, X1, Y0, Y1 = 880, 560, 96, 546, 466, 150
    lx = lambda a: X0 + (X1 - X0) * (math.log(a) - math.log(2)) / (math.log(100) - math.log(2))
    ly = lambda p: Y0 - (Y0 - Y1) * (math.log(p) - math.log(60)) / (math.log(12000) - math.log(60))
    r = random.Random(3)                                              # a little sideways spread: many plots have exactly the same size
    parts, hot = [""] * 6, ""
    for a, p, h in HOUSES["houses"]:
        x, y = lx(a) + r.uniform(-4, 4), ly(p)
        if h:
            hot += f"M{x:.1f} {y:.1f}h0"
        else:
            parts[min(5, int((x - X0) / (X1 - X0) * 6))] += f"M{x - 2.7:.1f} {y:.1f}a2.7 2.7 0 1 1 5.4 0a2.7 2.7 0 1 1-5.4 0"
    pts = [(lx(a), ly(p)) for a, p in HOUSES["median"]]
    med = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}" + "".join(f"C{(x1 + x2) / 2:.1f} {y1:.1f} {(x1 + x2) / 2:.1f} {y2:.1f} {x2:.1f} {y2:.1f}" for (x1, y1), (x2, y2) in zip(pts, pts[1:]))
    grid = "".join(f'<path d="M{X0} {ly(p):.0f}H{X1}" stroke="{c["line"]}"/>{text(t, X0 - 14, ly(p) + 6, 17, c["soft"], "500", "end")}' for p, t in ((100, "1 cr"), (1000, "10 cr"), (10000, "100 cr")))
    grid += "".join(text(t, lx(a), Y0 + 30, 17, c["soft"], "500", "middle") for a, t in ((5, "5 marla"), (20, "1 kanal"), (80, "4 kanal")))
    top, bars = HOUSES["sectors"][0][1], ""
    for i, (n, v) in enumerate(HOUSES["sectors"]):
        y, L = 176 + i * 31.5, v / top * 104
        bars += f'{text(n, 682, y + 6, 18.5, c["ink"], "500", "end")}<rect x="696" y="{y - 4.5:.1f}" width="104" height="9" rx="4.5" fill="{c["off"]}" opacity=".6"/><rect class="b" style="animation-delay:{i * .07:.2f}s" x="696" y="{y - 4.5:.1f}" width="{L:.0f}" height="9" rx="4.5" fill="{mix(c["hot"], c["blue"], i / 9)}"/>'
        bars += text(v, 842, y + 6, 18, c["ink"], "700", "end")
    a, defs, back = drift(c, BLUE, CORAL, W, H)
    css = (a + "".join(loop(f"d{i}", 15, {"0%": "opacity:0", "7%,96%": "opacity:1", "100%": "opacity:0"}, "cubic-bezier(.16,1,.3,1)", i * .16) for i in range(6)) +
           loop("m", 15, {"0%,9%": "stroke-dashoffset:1;opacity:1", "24%,97%": "stroke-dashoffset:0;opacity:1", "100%": "stroke-dashoffset:0;opacity:0"}, "cubic-bezier(.5,0,.1,1)") + loop("h", 15, {"0%,22%": "opacity:0", "26%,97%": "opacity:1", "100%": "opacity:0"}, "linear") + loop("hh", 2.6, {"50%": "opacity:.08"}) +
           loop("b", 15, {"0%": "transform:scaleX(0)", "9%,97%": "transform:none", "100%": "transform:scaleX(0)"}, "cubic-bezier(.16,1,.3,1)", extra=BOX + "transform-origin:0 50%;"))
    body = (back + head(c, "What is a house worth?", "Every dot is a real Islamabad listing. I'm teaching a model a fair price.") + grid + "".join(f'<path class="d{i}" d="{d}" fill="{mix(c["bg"], c["blue"], .78)}"/>' for i, d in enumerate(parts)) +
            f'<path class="m" pathLength="1" stroke-dasharray="1" d="{med}" fill="none" stroke="{c["ink"]}" stroke-width="4" stroke-linecap="round"/><g class="h"><path class="hh" d="{hot}" stroke="{c["hot"]}" stroke-width="15" stroke-linecap="round" opacity=".28"/><path d="{hot}" stroke="{c["hot"]}" stroke-width="7.5" stroke-linecap="round"/></g>{bars}'
            f'<path d="M46 526h22" stroke="{c["ink"]}" stroke-width="4" stroke-linecap="round"/>{text("median", 78, 532, 18, c["soft"])}<path d="M160 526h0" stroke="{c["hot"]}" stroke-width="11" stroke-linecap="round"/>{text("over twice the median", 174, 532, 18, c["soft"])}{text("Lakh per marla", 842, 146, 18, c["soft"], "500", "end")}{text("Sahi Daam, still being built", 842, 532, 18, c["ink"], "700", "end")}')
    return frame(W, H, c["bg"], css, body, "Sahi Daam: 700 real Islamabad house listings plotted by size and price, with the median price per size, the listings asking over twice that median, and the median price per marla in ten areas, from D-12 at 120 lakh to Soan Garden at 41.", defs, edge=c["edge"])


def reuters(c):
    """99.8% of the real articles contain the word, 1.3% of the fake ones do."""
    W, H = 880, 560
    a, defs, back = drift(c, CORAL, BLUE, W, H)

    def code(x0, lit, col):
        s = ""
        for g in range(10):
            on = "".join(f"M{x0 + (g * 10 + k) * 3.62:.1f} 214v62" for k in range(10) if g * 10 + k < lit)
            off = "".join(f"M{x0 + (g * 10 + k) * 3.62:.1f} 214v62" for k in range(10) if g * 10 + k >= lit)
            s += (f'<path d="{off}" stroke="{c["off"]}" stroke-width="2.2" stroke-linecap="round"/>' if off else "") + (f'<path class="on" style="animation-delay:{g * .09:.2f}s" d="{on}" stroke="{col}" stroke-width="2.2" stroke-linecap="round"/>' if on else "")
        return s
    css = a + loop("on", 11, {"0%": "transform:scaleY(.08);opacity:.2", "9%,96%": "transform:none;opacity:1", "100%": "transform:scaleY(.08);opacity:.2"}, "cubic-bezier(.16,1,.3,1)", extra=BOX + "transform-origin:50% 100%;")
    cards = ""
    for i, (fact, style, said, ok) in enumerate((("True fact", "news style", "Real", 1), ("Same fact", "clickbait style", "Fake", 0), ("False claim", "news style", "Real", 0))):
        x, col, t = 40 + i * 272, c["good"] if ok else c["hot"], 20 + i * 11
        css += loop(f"v{i}", 11, {f"0%,{t}%": "opacity:0;transform:scale(.7)", f"{t + 7}%,96%": "opacity:1;transform:none", "100%": "opacity:0"}, "cubic-bezier(.16,1,.3,1)", extra=BOX + "transform-origin:50% 50%;")
        mark = "M0 9l8 8 15-17" if ok else "M2 0l16 16M18 0l-16 16"
        cards += (f'<rect x="{x}" y="370" width="256" height="150" rx="20" fill="{c["card"]}" stroke="{c["line"]}" stroke-opacity=".6"/>{text(fact, x + 22, 406, 23, c["ink"], "700")}{text(style, x + 22, 432, 19, c["soft"])}'
                  f'<g class="v{i}">{text("Model:", x + 22, 492, 19, c["soft"])}{big(said, x + 86, 494, 27, col)}<path transform="translate({x + 210} 474)" d="{mark}" {ROUND} stroke="{col}" stroke-width="5"/></g>')
    body = (back + head(c, "98% accurate. Easy to fool.", "My detector learned who wrote it, not if it's true. “Reuters” is in:") +
            f'{big("99.8%", 40, 188, 46, c["blue"])}{text("of real news", 50 + width("99.8%", 46, "display", -35), 185, 19, c["soft"])}{big("1.3%", 480, 188, 46, c["hot"])}{text("of fake news", 492 + width("1.3%", 46, "display", -35), 185, 19, c["soft"])}{code(42, 100, c["blue"])}{code(482, 1, c["hot"])}'
            f'{text("So I wrote three stories to test it", 40, 340, 23, c["ink"], "700")}{cards}')
    return frame(W, H, c["bg"], css, body, "Fake news detector: 98% accurate, but the word Reuters is in 99.8% of real articles and 1.3% of fake ones. A true fact in clickbait style was called fake, and a false claim in news style was called real.", defs, edge=c["edge"])


def resume(c):
    W, H = 434, 400
    X = lambda v: 48 + (v - 62) * 23
    a, defs, back = drift(c, BLUE, PINK, W, H)
    out = "".join(f'<path d="M{X(v):.0f} 178V330" stroke="{c["line"]}" stroke-dasharray="2 6"/>{text(f"{v}%", X(v), 358, 17, c["soft"], "500", "middle")}' for v in (65, 70, 75))
    for y, n, cv, sd, test, col in ((214, "TF-IDF", 69.0, 3.3, 71.8, c["blue"]), (296, "Embeddings", 70.6, 3.5, 74.4, c["pink"])):
        out += (f'{text(n, 42, y - 24, 21, c["ink"], "700")}<rect x="{X(cv - sd):.0f}" y="{y - 7}" width="{2 * sd * 23:.0f}" height="14" rx="7" fill="{col}" opacity=".28"/><g class="mv"><circle cx="{X(test):.0f}" cy="{y}" r="20" fill="{col}" opacity=".22"/><circle cx="{X(test):.0f}" cy="{y}" r="11" fill="{col}"/>'
                f'<circle cx="{X(test):.0f}" cy="{y}" r="4" fill="{c["bg"]}"/></g>{text(f"{test}%", 394, y - 24, 23, col, "700", "end")}')
    css = a + loop("mv", 9, {"0%": "transform:translateX(-190px);opacity:0", "14%,96%": "transform:none;opacity:1", "100%": "opacity:0"}, "cubic-bezier(.16,1,.3,1)")
    return frame(W, H, c["bg"], css, back + head(c, "Which job fits?", "It reads a resume and picks one of", "24 fields. In doubt, it says so.", size=33, note=20, y=62) + out + text("Dot: test score. Band: cross-validation.", 41, 382, 16, c["soft"]),
                 "Resume classifier for 24 job fields: embeddings reach 74.4% test accuracy, TF-IDF 71.8%, with overlapping cross-validation ranges. It answers UNSURE when confidence is low.", defs, edge=c["edge"])


def churn(c):
    W, H = 434, 400
    a, defs, back = drift(c, MINT, BLUE, W, H)
    css, out = a, ""

    def ring(cx, n, col, label):
        s = ""
        for part, (lo, hi) in enumerate(((0, n), (n, 100))):
            for g in range(4):
                ks = [k for k in range(lo, hi) if (k - lo) * 4 // max(1, hi - lo) == g]
                d = "".join("M%.1f %.1fL%.1f %.1f" % (cx + 60 * math.sin(k / 100 * math.tau), 238 - 60 * math.cos(k / 100 * math.tau), cx + 80 * math.sin(k / 100 * math.tau), 238 - 80 * math.cos(k / 100 * math.tau)) for k in ks)
                s += f'<path{"" if part else f" class={chr(34)}tk{chr(34)} style={chr(34)}animation-delay:{g * .22:.2f}s{chr(34)}"} d="{d}" stroke="{c["off"] if part else col}" stroke-width="3" stroke-linecap="round"/>'
        return s + big(n, cx, 252, 40, c["ink"], "middle") + text(label, cx, 350, 20, c["ink"], "700", "middle")
    css += loop("tk", 9, {"0%": "opacity:0", "8%,96%": "opacity:1", "100%": "opacity:0"})
    return frame(W, H, c["bg"], css, back + head(c, "Who's leaving?", "Of 100 customers who left,", "how many did each model catch?", size=33, note=20, y=62) + ring(119, 83, c["good"], "Logistic") + ring(315, 45, c["hot"], "Forest") + text("The forest had better accuracy. I chose the other.", 217, 382, 16, c["soft"], "500", "middle"),
                 "Churn prediction: logistic regression catches 83 of 100 customers who leave, random forest only 45, although the forest has the higher accuracy.", defs, edge=c["edge"])


def database(c):
    W, H, R = 880, 520, 13
    a, defs, back = drift(c, MINT, BLUE, W, H)
    defs += light("gl", c["good"], .6) + light("gh", c["hot"], .75)
    css = a + loop("q", 1.5, {"0%": "stroke-dashoffset:0", "100%": "stroke-dashoffset:-40"}, "linear")
    cx, b = (166, 440, 714), ""
    b += "".join(f'<path d="M{x1 + 104} 262H{x2 - 104}" stroke="{c["line"]}" stroke-width="2.5"/><path class="q" d="M{x1 + 104} 262H{x2 - 104}" stroke="{c["blue"]}" stroke-width="3.5" stroke-dasharray="4 36" stroke-linecap="round"/>' for x1, x2 in zip(cx, cx[1:]))

    def node(x, y, r, col, cls="", o=1):
        return f'<g{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} opacity="{o}"><circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/><path d="M{x - r * .42:.1f} {y - r * .2:.1f}h{r * .84:.1f}M{x - r * .42:.1f} {y + r * .2:.1f}h{r * .84:.1f}" stroke="{c["bg"]}" stroke-width="{r * .15:.1f}" stroke-linecap="round"/></g>'
    for i, (n, x) in enumerate(zip(("Main", "Lahore", "Faisalabad"), cx)):
        t = 7 + i * 28                                                 # when this campus loses its primary, in % of the loop
        P, A, B = (x, 214), (x - 52, 296), (x + 52, 296)
        css += (loop(f"o{i}", R, {f"0%,{t}%": "opacity:1", f"{t + 1}%,{t + 20}%": "opacity:.16", f"{t + 25}%,100%": "opacity:1"}, "linear") + loop(f"n{i}", R, {f"0%,{t + 8}%": "opacity:0", f"{t + 10}%,{t + 20}%": "opacity:1", f"{t + 25}%,100%": "opacity:0"}, "linear") +
                loop(f"s{i}", R, {f"0%,{t}%": "transform:scale(.2);opacity:0", f"{t + .6}%": "transform:scale(.5);opacity:1", f"{t + 9}%,100%": "transform:scale(1.5);opacity:0"}, "cubic-bezier(.1,.7,.3,1)", extra=f"transform-origin:{x}px 214px;"))
        b += (f'<circle cx="{x}" cy="262" r="104" fill="{c["card"]}" stroke="{c["line"]}" stroke-opacity=".7"/><path d="M{P[0]} {P[1]}L{A[0]} {A[1]}H{B[0]}Z" fill="none" stroke="{c["line"]}" stroke-width="2.5"/><path class="q" d="M{P[0]} {P[1]}L{A[0]} {A[1]}M{P[0]} {P[1]}L{B[0]} {B[1]}" stroke="{c["good"]}" stroke-width="3.5" stroke-dasharray="4 36" stroke-linecap="round"/>'
              f'<g class="o{i}">{glow("gl", P[0], P[1], 58)}</g><circle cx="{P[0]}" cy="{P[1]}" r="27" fill="{c["card"]}"/>{node(*P, 27, c["good"], f"o{i}")}{node(*A, 20, c["blue"])}{node(*B, 20, c["blue"])}<g class="n{i}" opacity="0">{glow("gl", B[0], B[1], 52)}{node(*B, 25, c["good"])}</g>'
              f'<g class="s{i}" opacity="0">{glow("gh", x, 214, 90)}<circle cx="{x}" cy="214" r="54" fill="none" stroke="{c["hot"]}" stroke-width="4"/></g>{text(n, x, 398, 22, c["ink"], "700", "middle")}')
    body = (back + head(c, "We killed it on purpose", "Three campuses, one MongoDB. A backup takes over in 10 to 11 seconds.") + b +
            f'<path d="M40 424H840" stroke="{c["line"]}"/>{big("57,378", 40, 484, 42, c["ink"])}{text("writes confirmed", 238, 482, 21, c["soft"])}{big("0", 606, 484, 42, c["good"])}{text("lost, checked after", 652, 482, 21, c["soft"])}')
    return frame(W, H, c["bg"], css, body, "Distributed MongoDB for three campuses, built with a teammate. With each primary killed under load, a replica took over in 10 to 11 seconds, and none of 57,378 confirmed writes were lost.", defs, edge=c["edge"])


# ── the metro: every repo ────────────────────────────────────────────────────
def ride(pts, name, dur, delay):
    """CSS that carries a train along a line and back."""
    d = [0.0]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        d.append(d[-1] + math.hypot(x2 - x1, y2 - y1))
    at = lambda p: f"transform:translate({p[0]:.0f}px,{p[1]:.0f}px)"
    return loop(name, dur, {"0%": at(pts[0]), **{f"{s / d[-1] * 90 + 5:.1f}%": at(p) for s, p in zip(d, pts)}, "100%": at(pts[-1])}, "linear", delay).replace("infinite", "infinite alternate")


def metro(c, stops, cfg):
    """stops: [(name, created date)], cfg: lines with their stations and highlights."""
    W, H, X0, X1, GAP = 880, 640, 52, 668, 11.5
    start, end = dt.date(2023, 11, 1), max(max(d for _, d in stops), dt.date(2026, 12, 31))
    X = lambda d: X0 + (X1 - X0) * (d - start).days / (end - start).days
    when = dict(stops)
    home = {r for ln in cfg["lines"] for r in ln["stops"]}
    rest = [n for n, _ in stops if n not in home]
    colors, rows = [c["gold"], c["good"], c["pink"], c["blue"], c["hot"]], [184, 272, 360, 448, 536]
    a, defs, back = drift(c, BLUE, PINK, W, H)
    css, under, over, tags = a, "", "", ""
    for y in range(2024, end.year + 1):
        x = X(dt.date(y, 1, 1))
        under += f'<path d="M{x:.0f} 146V578" stroke="{c["line"]}" stroke-dasharray="2 8" stroke-linecap="round"/>' + text(y, x + 8, 608, 19, c["soft"], "700")
    for i, ln in enumerate(cfg["lines"]):
        y, col = rows[i], colors[i % 5]
        mine = sorted((when[r], r) for r in ln["stops"] + (rest if ln.get("rest") else []) if r in when)
        if not mine:
            continue
        xs = []
        for d, _ in mine:
            xs.append(max(X(d), xs[-1] + GAP if xs else 0))
        for j in range(len(xs)):                                      # too many at the end: push back to the left
            xs[j] = min(xs[j], X1 + 6 - (len(xs) - 1 - j) * GAP)
        path, pts = f"M{xs[0]:.0f} {y}", [(xs[0], y)]
        if ln.get("from") is not None:
            fy, bx = rows[ln["from"]], xs[0] - 22 - abs(y - rows[ln["from"]]) * .42
            q = [(bx, fy), ((bx + xs[0]) / 2 + 10, fy), ((bx + xs[0]) / 2 - 20, y), (xs[0], y)]
            path = "M%.0f %.0fC%.0f %.0f %.0f %.0f %.0f %.0f" % tuple(v for p in q for v in p)
            pts = [tuple(sum(b * p[k] for b, p in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), q)) for k in (0, 1)) for t in (m / 9 for m in range(10))]
        ex = xs[-1] + 10
        path += f"H{ex:.0f}"
        pts.append((ex, y))
        under += f'<path d="{path}" {ROUND} stroke="{col}" stroke-width="20" opacity=".13"/><path d="{path}" {ROUND} stroke="{col}" stroke-width="8"/>'
        dots, rings = "", ""
        for (d, r), x in zip(mine, xs):
            if r in ln.get("big", {}):
                rings += f'<circle cx="{x:.0f}" cy="{y}" r="8.5" fill="{c["bg"]}" stroke="{c["ink"]}" stroke-width="4"/>'
                side, _, edge = ln["big"][r].partition("-")
                tags += text(cfg["short"].get(r, r), x + {"start": -8, "end": 8}.get(edge, 0), y - 21 if side == "up" else y + 36, 17.5, c["ink"], "700", edge or "middle")
            else:
                dots += f"M{x:.0f} {y}h0"
        over += f'<path d="{dots}" stroke="{c["bg"]}" stroke-width="4.5" stroke-linecap="round"/>{rings}'
        if ln.get("next"):
            over += f'<path class="nx" d="M{ex + 6:.0f} {y}H838" stroke="{col}" stroke-width="4" stroke-dasharray="1 11" stroke-linecap="round"/>'
            for k, t in enumerate(ln["next"]):
                x = 742 + k * 92
                over += f'<circle cx="{x}" cy="{y}" r="8" fill="{c["bg"]}" stroke="{col}" stroke-width="3.5"/>'
                tags += "".join(text(q, x - 30, y + 34 + m * 19, 16, c["soft"]) for m, q in enumerate(t.split("|")))
        tags += text(ln["name"], 844, y - 24 if ln.get("next") else y + 7, 21, col, "700", "end")
        defs += light(f"k{i}", col, .9)
        css += ride(pts, f"t{i}", 11 + i * 1.6, -i * 2.7)
        over += f'<g class="t{i}" style="transform:translate({ex:.0f}px,{y}px)">{glow(f"k{i}", 0, 0, 30)}<rect x="-14" y="-7" width="28" height="14" rx="7" fill="{c["ink"]}"/><rect x="-9" y="-2" width="18" height="4" rx="2" fill="{col}"/></g>'
    css += loop("nx", 1.4, {"100%": "stroke-dashoffset:-12"}, "linear")
    n = len(stops)
    body = back + head(c, f"{n} projects, five lines", "Every public project since my first website in December 2023.") + under + over + tags
    return frame(W, H, c["bg"], css, body, f"A metro map of all {n} public projects since December 2023, on five lines: {', '.join(ln['name'] for ln in cfg['lines'])}. Next stops: deep learning and RAG apps.", defs, edge=c["edge"])


# ── rhythm ───────────────────────────────────────────────────────────────────
def rhythm(c, hours, years, langs):
    """hours: 24 commit counts, years: {year: contributions}, langs: [(name, repos)]"""
    W, H, cx, cy = 880, 540, 236, 334
    top, peak = max(hours) or 1, max(range(24), key=lambda h: hours[h])
    a, defs, back = drift(c, CORAL, BLUE, W, H)
    defs += light("pk", c["hot"], .5)
    spokes = ""
    for h, n in enumerate(hours):
        t = (h + .5) / 24 * math.tau
        far = 78 + 72 * n / top
        col = c["hot"] if h == peak else mix(c["blue"], c["pink"], (n / top) ** 1.6)
        spokes += f'<path class="g" style="animation-delay:{h * .045:.2f}s" d="M{cx + 72 * math.sin(t):.1f} {cy - 72 * math.cos(t):.1f}L{cx + far * math.sin(t):.1f} {cy - far * math.cos(t):.1f}" stroke="{col}" stroke-width="12" stroke-linecap="round"/>'
    pt = (peak + .5) / 24 * math.tau
    lab = "midnight" if peak == 0 else "noon" if peak == 12 else f"{peak % 12 or 12} {'AM' if peak < 12 else 'PM'}"
    marks = "".join(text(s, cx + dx, cy + dy, 17, c["soft"], "500", an) for s, dx, dy, an in (("12 AM", 0, -170, "middle"), ("noon", 0, 184, "middle"), ("6 AM", 170, 6, "start"), ("6 PM", -170, 6, "end")))
    ys = sorted(years.items())[-5:]
    ymax, yb = max(n for _, n in ys), ""
    defs += fade("yg", (0, c["blue"]), (1, c["blue"], .25))
    for i, (y, n) in enumerate(ys):
        h, x = max(6, n / ymax * 138), 486 + i * 73
        yb += f'<rect class="y" style="animation-delay:{i * .1:.1f}s" x="{x}" y="{330 - h:.0f}" width="56" height="{h:.0f}" rx="{min(12, h / 2):.0f}" fill="{f"url(#yg)" if i < len(ys) - 1 else c["hot"]}"/>{text(n, x + 28, 320 - h, 21, c["ink"], "700", "middle")}{text(y, x + 28, 356, 18, c["soft"], "500", "middle")}'
    tot, x, lb, key, kx, ky = sum(n for _, n in langs), 486, "", "", 486, 470
    for i, (n, k) in enumerate(langs):
        col, w = [c["gold"], c["hot"], c["blue"], c["good"], c["pink"], c["soft"]][i % 6], k / tot * 354
        lb += f'<rect x="{x:.1f}" y="424" width="{w - 4:.1f}" height="16" rx="8" fill="{col}"/>'
        x += w
        if kx + 18 + width(f"{n} {k}", 18) > 846:
            kx, ky = 486, ky + 30
        key += f'<circle cx="{kx + 6}" cy="{ky - 6}" r="6" fill="{col}"/>{text(n, kx + 18, ky, 18, c["ink"])}{text(k, kx + 24 + width(n, 18), ky, 18, c["soft"])}'
        kx += 44 + width(f"{n} {k}", 18)
    css = (a + loop("g", 14, {"0%": "transform:scale(.45);opacity:0", "8%,96%": "transform:none;opacity:1", "100%": "transform:scale(.45);opacity:0"}, "cubic-bezier(.16,1,.3,1)", extra=f"transform-origin:{cx}px {cy}px;") + loop("o", 24, {"100%": "transform:rotate(360deg)"}, "linear", extra=f"transform-origin:{cx}px {cy}px;") +
           loop("y", 14, {"0%": "transform:scaleY(0)", "9%,97%": "transform:none", "100%": "transform:scaleY(0)"}, "cubic-bezier(.16,1,.3,1)", extra=BOX + "transform-origin:50% 100%;") + loop("pu", 3, {"50%": "opacity:.4"}))
    body = (back + head(c, "I build at night", f"{sum(hours)} of my commits, by the hour in Islamabad.") + f'<circle cx="{cx}" cy="{cy}" r="58" fill="none" stroke="{c["line"]}" stroke-width="2"/><g class="pu">{glow("pk", round(cx + 130 * math.sin(pt)), round(cy - 130 * math.cos(pt)), 76)}</g>{spokes}'
            f'<g class="o"><circle cx="{cx}" cy="{cy - 58}" r="6" fill="{c["ink"]}"/></g>{big(lab, cx, cy + 5, 26, c["ink"], "middle")}{text("busiest", cx, cy + 27, 17, c["soft"], "500", "middle")}{marks}'
            f'{text("Contributions a year", 486, 148, 20, c["ink"], "700")}{yb}{text("Main language of each project", 486, 406, 20, c["ink"], "700")}{lb}{key}')
    return frame(W, H, c["bg"], css, body, f"My commits by hour of the day: busiest at {lab}. Contributions per year: {', '.join(f'{y}: {n}' for y, n in sorted(years.items()))}. Main languages: {', '.join(f'{n} {k}' for n, k in langs)}.", defs, edge=c["edge"])


# ── more builds ──────────────────────────────────────────────────────────────
def tile(kind):
    W, H = 434, 380
    words = lambda name, *t: big(name, 32, 296, 32) + "".join(text(q, 34, 326 + i * 25, 19.5, "#fff") for i, q in enumerate(t))
    if kind == "mudabbir":
        petal = lambda s: f"M0 {-54 * s}C{17 * s} {-72 * s} {17 * s} {-88 * s} 0 {-108 * s}C{-17 * s} {-88 * s} {-17 * s} {-72 * s} 0 {-54 * s}Z"
        star = "".join(f'<g transform="rotate({k * 45})"><path d="{petal(1)}" fill="url(#pt)"/><path d="{petal(.55)}" transform="translate(0 -36)" fill="#0b5c42"/><path d="{petal(.28)}" transform="translate(0 -58)" fill="{YELLOW}"/></g><path transform="rotate({k * 45 + 22.5})" d="M0 -46C9 -58 9 -68 0 -80C-9 -68 -9 -58 0 -46Z" fill="#8ef0c8" opacity=".55"/>' for k in range(8))
        css = loop("ro", 60, {"100%": "transform:rotate(360deg)"}, "linear") + loop("br", 6, {"50%": "opacity:.55"}) + "".join(loop(f"r{i}", 6, {"0%": "transform:scale(.55);opacity:0", "25%": "opacity:.5", "100%": "transform:scale(1.7);opacity:0"}, "linear", -i * 2) for i in range(3))
        defs = fade("bg", (0, "#0a7a57"), (1, "#04261f"), angle=(0, 0, 1, 1)) + light("l", "#8ef0c8", .75) + fade("pt", (0, "#e9fff6"), (1, "#56d9a4")) + fade("bk", (0, "#ffffff"), (1, "#bfeeda"))
        book = '<path d="M0 0C-30 -22 -78 -22 -112 -8V10C-78 -2 -32 0 0 22C32 0 78 -2 112 10V-8C78 -22 30 -22 0 0Z" fill="url(#bk)"/><path d="M-104 20C-74 10 -30 14 0 34C30 14 74 10 104 20" fill="none" stroke="#8ef0c8" stroke-width="4" stroke-linecap="round"/>'
        body = f'<rect width="{W}" height="{H}" fill="url(#bg)"/><g class="br">{glow("l", 217, 116, 210, 170)}</g><g transform="translate(217 112)">' + "".join(f'<circle class="r{i}" r="96" fill="none" stroke="#8ef0c8" stroke-width="1.5" opacity="0"/>' for i in range(3)) + f'<g transform="scale(.84)"><g class="ro">{star}</g><circle r="38" fill="none" stroke="#fff" stroke-width="7"/></g></g><g transform="translate(217 214)">{book}</g>' + words("Mudabbir", "Study the Quran by subject.", "Final-year team project, reader live.")
        return frame(W, H, "#063d2e", css, body, "Mudabbir: study the Quran by subject. Final-year team project, the reader is live.", defs)
    if kind == "stego":
        r = random.Random(8)
        bits = "".join(f"M{60 + i * 13.1:.0f} {52 + j * 13.4:.0f}h5" for i in range(25) for j in range(13) if r.random() < .4)
        css = loop("sc", 7, {"0%,12%": "transform:translateX(0)", "42%,70%": "transform:translateX(330px)", "96%,100%": "transform:translateX(0)"}, "cubic-bezier(.6,0,.3,1)", extra="transform:translateX(150px);") + loop("bi", 1.6, {"50%": "opacity:.45"})
        defs = fade("bg", (0, "#5b2bd6"), (1, "#160a3a"), angle=(0, 0, 1, 1)) + light("l", PINK, .5) + fade("sk", (0, "#2b3cff"), (.55, "#ff7ab0"), (1, "#ffd29a")) + light("s", "#fff3cf", 1) + light("e", MINT, .75) + '<clipPath id="ph"><rect x="52" y="36" width="330" height="196" rx="16"/></clipPath><clipPath id="wi"><rect class="sc" x="-278" y="36" width="330" height="196"/></clipPath>'
        body = (f'<rect width="{W}" height="{H}" fill="url(#bg)"/>{glow("l", 380, 30, 260, 200)}<g clip-path="url(#ph)"><rect x="52" y="36" width="330" height="196" fill="url(#sk)"/>{glow("s", 288, 122, 80)}<circle cx="288" cy="122" r="22" fill="#fff6dc"/><path fill="#a53a9a" d="{ridge(190, 70, 12, w=434, bottom=240)}"/><path fill="#4a1c80" d="{ridge(214, 54, 40, w=434, bottom=240)}"/><path fill="#1d0d4a" d="{ridge(232, 30, 6, w=434, bottom=240)}"/>'
                f'<g clip-path="url(#wi)"><rect x="52" y="36" width="330" height="196" fill="#0b0a22"/><path class="bi" d="{bits}" stroke="{MINT}" stroke-width="2.5" opacity=".35"/>{text("meet at 9,", 217, 128, 36, MINT, "700", "middle")}{text("by the old gate", 217, 168, 36, MINT, "700", "middle")}</g><g class="sc">{glow("e", 52, 134, 34, 120)}<rect x="50.5" y="36" width="3" height="196" fill="#eafff6"/></g></g>'
                f'<rect x="52" y="36" width="330" height="196" rx="16" fill="none" stroke="#fff" stroke-opacity=".3" stroke-width="1.5"/>' + words("SecureStego", "There's a message in this picture.", "Encrypted first, then hidden."))
        return frame(W, H, "#2a1470", css, body, "SecureStego: encrypts a message, then hides it inside a picture or a sound file.", defs)
    if kind == "hisaab":
        who = (("Ali", "owes you", "Rs 1,200", PINK, "#e0337f"), ("Sara", "owes you", "Rs 850", YELLOW, "#a86a00"), ("Hamza", "you owe", "Rs 400", "#9fe3ff", "#0b6f9c"))
        css, rows = loop("l1", 20, {"50%": "transform:translate(-60px,50px)"}), ""
        for i, (n, how, amt, col, dark) in enumerate(who):
            y, t = 44 + i * 66, 24 + i * 14
            css += loop(f"a{i}", 9, {f"0%,{t}%": "opacity:1", f"{t + 3}%,92%": "opacity:0", "97%,100%": "opacity:1"}, "linear") + loop(f"d{i}", 9, {f"0%,{t}%": "opacity:0;transform:scale(.6)", f"{t + 6}%,92%": "opacity:1;transform:none", "97%,100%": "opacity:0"}, "cubic-bezier(.16,1,.3,1)", extra=BOX + "transform-origin:100% 50%;")
            rows += (f'<rect x="42" y="{y}" width="350" height="56" rx="18" fill="#fff" opacity="{1 - i * .04}"/><circle cx="74" cy="{y + 28}" r="18" fill="{col}"/>{text(n[0], 74, y + 35, 20, dark, "700", "middle")}{text(n, 104, y + 25, 20, INK, "700")}{text(how, 104, y + 45, 16, "#6b6f8c")}'
                     f'<g class="a{i}">{text(amt, 372, y + 35, 22, "#0b8f63" if i < 2 else "#e0472a", "700", "end")}</g><g class="d{i}" opacity="0"><rect x="286" y="{y + 12}" width="92" height="32" rx="16" fill="#d9f8ea"/>{text("Settled", 332, y + 34, 18, "#0b7a55", "700", "middle")}</g>')
        defs = fade("bg", (0, "#7c5cff"), (1, "#2417a8"), angle=(0, 0, 1, 1)) + light("l", "#ff8fd0", .7)
        return frame(W, H, "#4a35d8", css, f'<rect width="{W}" height="{H}" fill="url(#bg)"/><g class="l1">{glow("l", 380, 20, 280, 220)}</g>{rows}' + words("Hisaab", "Who owes whom, without the argument.", "Vibe-coded with AI."), "Hisaab: shared expenses for friends and roommates. Vibe-coded with AI.", defs)
    heart = "M0 9C-26 -9 -15 -29 0 -15C15 -29 26 -9 0 9Z"
    css = loop("fe", 12, {"0%,28%": "transform:none", "36%,62%": "transform:translateY(-206px)", "70%,96%": "transform:translateY(-412px)", "96.1%,100%": "transform:translateY(-412px)"}, "cubic-bezier(.6,0,.1,1)") + "".join(loop(f"u{i}", 4, {"0%": "transform:translateY(30px) scale(.3);opacity:0", "18%": "opacity:1", "100%": f"transform:translate({(-1) ** i * 24}px,-190px) scale(1.1) rotate({(-1) ** i * 24}deg);opacity:0"}, "cubic-bezier(.2,.6,.4,1)", -i * .67) for i in range(6))
    posts, art = "", (("#2b3cff", "#8fd0ff"), ("#ff6a2b", "#ffd29a"), ("#8a2be2", "#ffb3d1"), ("#2b3cff", "#8fd0ff"))
    for i, (p, q) in enumerate(art):
        y = 36 + i * 206
        posts += (f'<rect x="107" y="{y}" width="220" height="196" rx="20" fill="#fff"/><circle cx="132" cy="{y + 25}" r="12" fill="{p}"/><rect x="152" y="{y + 16}" width="84" height="8" rx="4" fill="#c9cde2"/><rect x="152" y="{y + 29}" width="52" height="6" rx="3" fill="#e2e4f0"/><rect x="117" y="{y + 46}" width="200" height="112" rx="13" fill="url(#p{i % 3})"/>'
                  f'<clipPath id="c{i}"><rect x="117" y="{y + 46}" width="200" height="112" rx="13"/></clipPath><g clip-path="url(#c{i})"><path transform="translate(100 0)" fill="{p}" opacity=".75" d="{ridge(y + 146, 52, 20 + i % 3, w=230, bottom=y + 160)}"/></g><path transform="translate(133 {y + 180}) scale(.62)" d="{heart}" fill="#ff3f6e"/><rect x="152" y="{y + 172}" width="62" height="8" rx="4" fill="#d9dcec"/>')
    defs = fade("bg", (0, "#1f6bff"), (1, "#0a1a66"), angle=(0, 0, 1, 1)) + light("l", "#7fe0ff", .6) + "".join(fade(f"p{i}", (0, q), (1, p)) for i, (p, q) in enumerate(art[:3])) + '<clipPath id="ph"><rect x="90" y="0" width="254" height="250"/></clipPath>' + fade("mk", (0, "#0a1a66", 0), (1, "#0d2590"))
    hearts = "".join(f'<g transform="translate({x} 200)"><path class="u{i}" opacity="0" d="{heart}" fill="{k}"/></g>' for i, (x, k) in enumerate(((66, "#ff3f6e"), (372, "#ffb3d1"), (44, "#fff"), (394, "#ff3f6e"), (82, YELLOW), (356, "#fff"))))
    return frame(W, H, "#123cb8", css, f'<rect width="{W}" height="{H}" fill="url(#bg)"/>{glow("l", 60, 20, 280, 220)}<g clip-path="url(#ph)"><g class="fe">{posts}</g></g><rect y="190" width="{W}" height="64" fill="url(#mk)" opacity=".9"/><rect y="250" width="{W}" height="130" fill="#0d2590"/>{hearts}' + words("Zylo", "A whole social network. I followed a", "tutorial and learned full-stack."), "Zylo: a social platform with posts, likes and follows. Tutorial-guided, where I learned full-stack basics.", defs)


# ── ZIKAKITO: the name is the level ──────────────────────────────────────────
def arcade(alias):
    W, H, size, base = 880, 460, 122.0, 330
    size = min(size, size * 800 / width(alias, size, "display", 0))
    cap = 0.752 * size
    x0 = 440 - width(alias, size, "display") / 2
    k, n = size / 1000, len(alias)
    mids, letters, pen = [], "", x0
    step, T = 100 / (n + 2), (n + 2) * .62                             # one hop per letter, one in, one out
    cols = [YELLOW, "#ff9cc6", MINT, "#8fd3ff", CORAL, YELLOW, "#ff9cc6", MINT]
    css = ""
    for i, ch in enumerate(alias):
        adv, d = GLYPHS["display"][ch]
        mids.append(pen + adv * k / 2)
        t = (i + 1) * step
        css += loop(f"p{i}", T, {f"0%,{t:.2f}%": "transform:none", f"{t + 1.1:.2f}%": "transform:translateY(15px)", f"{t + 4:.2f}%": "transform:translateY(-5px)", f"{t + 6.5:.2f}%,100%": "transform:none"}, "ease-out")
        css += loop(f"f{i}", T, {f"0%,{t:.2f}%": "opacity:0", f"{t + .4:.2f}%": "opacity:1", "93%": "opacity:1", "99%,100%": "opacity:0"}, "linear") + loop(f"r{i}", T, {f"0%,{t:.2f}%": "transform:scale(.2);opacity:0", f"{t + .5:.2f}%": "opacity:.9", f"{t + 7:.2f}%,100%": "transform:scale(1);opacity:0"}, "ease-out", extra=f"transform-origin:{mids[-1]:.0f}px {base - cap:.0f}px;")
        css += loop(f"c{i}", T, {f"0%,{t - .4:.2f}%": "transform:none;opacity:1", f"{t + 2:.2f}%,94%": "transform:translateY(-26px);opacity:0", "99%,100%": "transform:none;opacity:1"}, "ease-out")
        g = f'<path transform="translate({pen:.1f} {base}) scale({k:.4f})" d="{d}"'
        letters += (f'<g class="p{i}">{g} fill="#141a8c" style="translate:0 12px"/>{g} fill="#fff"/><g class="f{i}">{g} fill="{cols[i % 8]}"/></g></g><ellipse class="r{i}" cx="{mids[-1]:.0f}" cy="{base - cap:.0f}" rx="52" ry="15" fill="none" stroke="#fff" stroke-width="3" opacity="0"/>'
                    f'<g class="c{i}"><circle cx="{mids[-1]:.0f}" cy="{base - cap - 88:.0f}" r="9" fill="{YELLOW}"/><circle cx="{mids[-1]:.0f}" cy="{base - cap - 88:.0f}" r="4.5" fill="#ffb800"/></g>')
        pen += adv * k
    spots = [-40] + mids + [W + 60]
    S = 40
    xk = {0: f"transform:translateX({spots[0]}px)"} | {(i * step): f"transform:translateX({x:.0f}px)" for i, x in enumerate(spots)} | {100: f"transform:translateX({spots[-1]}px)"}
    css += loop("hx", T, xk, "linear", extra=f"transform:translateX({mids[0]:.0f}px);")
    up, dn = "animation-timing-function:cubic-bezier(.2,.7,.4,1)", "animation-timing-function:cubic-bezier(.6,0,.8,.3)"
    yk, rk = {}, {}
    for i in range(n + 1):
        yk[i * step] = f"transform:none;{up}"
        yk[(i + .5) * step] = f"transform:translateY(-72px);{dn}"
        rk[i * step] = f"transform:rotate({i * 90}deg)"
    yk[(n + 1) * step], yk[100] = "transform:none", "transform:none"
    rk[(n + 1) * step], rk[100] = f"transform:rotate({(n + 1) * 90}deg)", f"transform:rotate({(n + 1) * 90}deg)"
    css += loop("hy", T, yk) + loop("hr", T, rk, "cubic-bezier(.5,0,.4,1)", extra=BOX + "transform-origin:50% 50%;")
    r = random.Random(12)
    css += "".join(loop(f"s{i}", 30 + i * 22, {"100%": f"transform:translateX(-{W}px)"}, "linear") for i in range(2))
    sky = "".join(f'<g class="s{j}">' + "".join(f'<path d="M{(a := r.uniform(0, W)):.0f} {(b := r.uniform(20, 210)):.0f}h{(q := 26 + j * 30)}M{a + W:.0f} {b:.0f}h{q}" stroke="#fff" stroke-opacity="{.22 - j * .1:.2f}" stroke-width="{3 - j}" stroke-linecap="round"/>' for _ in range(16)) + "</g>" for j in range(2))
    y = base - cap - S
    hero = (f'<g class="hx"><g class="hy">{glow("hg", 0, y + S / 2, 62)}<g class="hr"><rect x="{-S / 2}" y="{y:.0f}" width="{S}" height="{S}" rx="10" fill="{CORAL}"/><rect x="{-S / 2 + 3}" y="{y + 3:.0f}" width="{S - 6}" height="{S / 2 - 4}" rx="7" fill="#ff9a63"/>'
            f'<rect x="-10" y="{y + 13:.0f}" width="7" height="12" rx="3.5" fill="{INK}"/><rect x="6" y="{y + 13:.0f}" width="7" height="12" rx="3.5" fill="{INK}"/></g></g></g>')
    defs = fade("bg", (0, "#1420d6"), (.6, BLUE), (1, "#7a5cff")) + light("a", "#ff7ab8", .7) + light("hg", "#ffd0a8", .8) + light("b", "#5ad1ff", .5)
    body = (f'<rect width="{W}" height="{H}" fill="url(#bg)"/>{glow("a", 780, 470, 480, 260)}{glow("b", 80, 20, 420, 240)}{sky}{letters}{hero}'
            f'{text("My name in games, and everywhere online", 40, 394, 24, "#fff", "700")}{text("First game: Bubble Game, 2024. First in Unity: Last Walker, 2025.", 40, 425, 19.5, "#e2e4ff")}<g transform="translate(800 400)"><circle r="27" fill="#fff"/><path d="M-7 -11l19 11-19 11Z" fill="{BLUE}" stroke="{BLUE}" stroke-width="3" stroke-linejoin="round"/></g>')
    return frame(W, H, BLUE, css, body, f"{alias}: my name in games and online. A small cube hops across the letters and lights them up. My first game was Bubble Game in 2024, my first in Unity was Last Walker in 2025.", defs)


# ── what I love ──────────────────────────────────────────────────────────────
def love(c):
    W, H, R = 880, 470, 12
    a, defs, back = drift(c, PINK, CORAL, W, H)
    css, body = a, back + text("I love", 42, 74, 27, c["soft"], "700")
    arts = [f'<rect x="-74" y="-52" width="148" height="104" rx="16" fill="{c["card"]}" stroke="{c["line"]}" stroke-width="2"/><path d="M-74 -28H74" stroke="{c["line"]}" stroke-width="2"/><rect class="w1" x="-56" y="-12" width="44" height="44" rx="12" fill="{c["blue"]}"/><rect class="w2" x="12" y="-12" width="44" height="18" rx="9" fill="{c["pink"]}"/><rect class="w3" x="12" y="14" width="44" height="18" rx="9" fill="{c["hot"]}"/>',
            f'<circle r="58" fill="none" stroke="{c["line"]}" stroke-width="10"/><circle class="tm" r="58" pathLength="1" stroke-dasharray="1" fill="none" stroke="{c["good"]}" stroke-width="10" stroke-linecap="round" transform="rotate(-90)"/><path d="M8 -34L-20 6H-2L-8 34L20 -6H2Z" fill="{c["good"]}"/>',
            "".join(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{c["line"]}" stroke-width="2"/>' for x1, p, x2, q in ((-66, (-34, 0, 34), 0, (-48, -16, 16, 48)), (0, (-48, -16, 16, 48), 66, (-18, 18))) for y1 in p for y2 in q) + "".join(f'<path class="nq" style="animation-delay:-{i * .4}s" d="{d}" stroke="{c["pink"]}" stroke-width="4" stroke-dasharray="6 70" {ROUND}/>' for i, d in enumerate(("M-66 -34L0 16L66 -18", "M-66 0L0 -48L66 18", "M-66 34L0 48L66 18", "M-66 0L0 -16L66 -18"))) + "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="{k}"/>' for x, p, k in ((-66, (-34, 0, 34), c["blue"]), (0, (-48, -16, 16, 48), c["pink"]), (66, (-18, 18), c["hot"])) for y in p),
            f'<path d="M-40 -34H40C66 -34 76 34 60 42C46 48 36 22 22 22H-22C-36 22 -46 48 -60 42C-76 34 -66 -34 -40 -34Z" fill="{c["blue"]}"/><path d="M-40 -8h24M-28 -20v24" stroke="#fff" stroke-width="8" stroke-linecap="round"/><circle class="b1" cx="26" cy="0" r="7" fill="{YELLOW}"/><circle class="b2" cx="42" cy="-15" r="7" fill="#ff9cc6"/>']
    for i, t in enumerate(("websites that move", "apps that open fast", "opening up models", "making games")):
        s, e = i * 25, (i + 1) * 25
        lit = {f"0%,{e - 2}%": "opacity:1", f"{e + 1}%,97%": "opacity:.3", "100%": "opacity:1"} if i == 0 else {f"0%,{s - 1}%": "opacity:.3", f"{s + 1}%,{min(e - 2, 98)}%": "opacity:1", "100%" if i == 3 else f"{e + 1}%,100%": "opacity:.3"}
        css += loop(f"l{i}", R, lit, "linear")
        pic = {f"0%,{e - 3}%": "opacity:1;transform:none", f"{e}%,96%": "opacity:0;transform:scale(.8)", "100%": "opacity:1;transform:none"} if i == 0 else {f"0%,{s - 1}%": "opacity:0;transform:scale(.8)", f"{s + 3}%,{min(e - 3, 96)}%": "opacity:1;transform:none", "100%" if i == 3 else f"{e}%,100%": "opacity:0;transform:scale(.8)"}
        css += loop(f"i{i}", R, pic, "cubic-bezier(.16,1,.3,1)")
        body += f'<g class="l{i}">{big(t, 40, 146 + i * 82, 47, c["ink"])}</g><g transform="translate(762 118) scale(.95)"><g class="i{i}"{"" if i == 0 else " opacity=" + chr(34) + "0" + chr(34)}>{arts[i]}</g></g>'
    css += (loop("w1", 3, {"50%": "transform:rotate(90deg)"}, "cubic-bezier(.6,0,.2,1)", extra=BOX + "transform-origin:50% 50%;") + loop("w2", 3, {"50%": "transform:translateY(26px)"}, "cubic-bezier(.6,0,.2,1)") + loop("w3", 3, {"50%": "transform:translateY(-26px)"}, "cubic-bezier(.6,0,.2,1)") + loop("tm", 1.5, {"0%": "stroke-dashoffset:1", "45%,100%": "stroke-dashoffset:0"}, "cubic-bezier(.16,1,.3,1)") +
            loop("nq", 1.6, {"0%": "stroke-dashoffset:76", "100%": "stroke-dashoffset:-76"}, "linear") + loop("b1", 1.2, {"50%": "opacity:.35"}) + loop("b2", 1.2, {"50%": "opacity:.35"}, delay=-.6))
    return frame(W, H, c["bg"], css, body, "I love websites that move, apps that open fast, opening up models, and making games.", defs, edge=c["edge"])


# ── latest work, live ────────────────────────────────────────────────────────
def board(c, rows):
    """rows: [(repo, when, what)]"""
    rows = rows[:5]
    W, H = 880, 128 + 74 * len(rows)
    a, defs, back = drift(c, BLUE, MINT, W, H)
    cols = [c["hot"], c["pink"], c["blue"], c["good"], c["gold"]]
    end = 146 + 74 * (len(rows) - 1)
    css = a + loop("dn", 5, {"0%": "transform:translateY(0);opacity:0", "10%,88%": "opacity:1", "100%": f"transform:translateY({end - 146}px);opacity:0"}, "cubic-bezier(.5,0,.4,1)") + loop("lv", 2, {"0%": "transform:scale(.4);opacity:.8", "100%": "transform:scale(1.8);opacity:0"}, "ease-out", extra=BOX + "transform-origin:50% 50%;")
    b = head(c, "Fresh from my desk") + f'<circle class="lv" cx="782" cy="57" r="13" fill="{c["good"]}"/><circle cx="782" cy="57" r="6" fill="{c["good"]}"/>{text("Live", 800, 64, 21, c["good"], "700")}<path d="M54 146V{end}" stroke="{c["line"]}" stroke-width="3"/><g class="dn"><path d="M54 128v36" stroke="{c["ink"]}" stroke-width="3" stroke-linecap="round"/></g>'
    for i, (repo, when, what) in enumerate(rows):
        y = 146 + i * 74
        b += (f'<circle cx="54" cy="{y}" r="16" fill="{cols[i]}" opacity=".2"/><circle cx="54" cy="{y}" r="7.5" fill="{cols[i]}"/>{text(cut(repo, 23, 520, "700"), 88, y - 4, 23, c["ink"], "700")}{text(cut(what, 19.5, 720), 88, y + 23, 19.5, c["soft"])}{text(when, 842, y - 4, 18.5, c["soft"], "500", "end")}')
    return frame(W, H, c["bg"], css, back + b, "Latest work: " + "; ".join(f"{r}, {w}: {t}" for r, w, t in rows), defs, edge=c["edge"])
