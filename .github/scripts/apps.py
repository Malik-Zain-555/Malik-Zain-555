"""The three desktop apps, drawn after their real windows."""
import math
import random

from draw import (BLUE, CORAL, INK, LILAC, MINT, PINK, YELLOW, big, fade, frame, glow, light, loop, ridge, text, width)

POINTER = '<path d="M0 0L.6 25.5L7.2 19.6L11.7 29.7L16.3 27.7L11.9 17.8L20.6 17.1Z" fill="#0c0c16" stroke="#fff" stroke-width="2.2" stroke-linejoin="round"/>'
LINE = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'


def pill(s, x, y, fill, ink, size=20, h=52, anchor="start"):
    w = width(s, size, "700") + h * .95
    x -= {"start": 0, "end": w}[anchor]
    return f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="{h}" rx="{h / 2}" fill="{fill}"/>' + text(s, x + w / 2, y + h / 2 + size * .35, size, ink, "700", "middle")


def shade(x, y, w, h, r, color="#000", steps=7, spread=26, a=.05, dy=14):
    """A soft shadow from a few stacked shapes, much cheaper than a blur."""
    return "".join(f'<rect x="{x - k}" y="{y - k + dy}" width="{w + 2 * k}" height="{h + 2 * k}" rx="{r + k}" fill="{color}" opacity="{a}"/>' for k in (spread * (i + 1) / steps - 4 for i in range(steps)))


def kinoro():
    """The whole card is the player."""
    W, H, SEA = 880, 500, 292
    r = random.Random(2)
    says = (("No subtitles?", "Kinoro writes them."), ("Without the internet,", "on your own computer."), ("Lyrics, equalizer, 4K.", "Open in half a second."))
    css, subs = "", ""
    for i, two in enumerate(says):
        a, b = i * 33.3, (i + 1) * 33.3
        css += loop(f"s{i}", 15, {f"0%,{a + .4:.1f}%": "opacity:0", f"{a + .5:.1f}%,{b - 1.6:.1f}%": "opacity:1", f"{b - 1.5:.1f}%,100%": "opacity:0"} if i else {f"0%,{b - 1.6:.1f}%": "opacity:1", f"{b - 1.5:.1f}%,99.9%": "opacity:0", "100%": "opacity:1"}, "linear")
        subs += f'<g class="s{i}"{"" if i == 0 else " opacity=" + chr(34) + "0" + chr(34)}>' + "".join(f'<rect x="{440 - width(t, 31, "700") / 2 - 13:.0f}" y="{318 + j * 43}" width="{width(t, 31, "700") + 26:.0f}" height="43" rx="5" fill="#0c0c16" opacity=".74"/>{text(t, 440, 350 + j * 43, 31, "#fff", "700", "middle")}' for j, t in enumerate(two)) + "</g>"
    glints = ""
    for i in range(46):
        q = (i / 46) ** 1.5
        w = 16 + q * 150 * r.uniform(.5, 1.2)
        glints += f'<rect class="g{i % 4}" x="{612 + r.uniform(-1, 1) * (8 + q * 74) - w / 2:.0f}" y="{SEA + 3 + q * 200:.0f}" width="{w:.0f}" height="{1.6 + q * 4:.1f}" rx="2" fill="{r.choice(("#ffe9b0", "#ffc27a", "#ff9a5e"))}" opacity="{.85 - q * .45:.2f}"/>'
    css += "".join(loop(f"g{i}", 3.1 + i * .7, {"50%": f"transform:translateX({(-1) ** i * (9 + i * 3)}px) scaleX({.55 + i * .1:.2f});opacity:.35"}, delay=-i * 1.1, extra="transform-box:fill-box;transform-origin:50% 50%;") for i in range(4))
    css += loop("sun", 15, {"0%": "transform:none", "100%": "transform:translateY(38px)"}, "linear").replace("infinite", "infinite alternate") + loop("m1", 40, {"50%": "transform:translateX(-16px)"}) + loop("m2", 40, {"50%": "transform:translateX(-34px)"}) + loop("cl", 70, {"0%": "transform:translateX(-60px)", "100%": "transform:translateX(70px)"}, "linear").replace("infinite", "infinite alternate")
    css += loop("pr", 45, {"0%": "transform:translateX(-430px)", "100%": "transform:none"}, "linear") + loop("bird", 26, {"0%": "transform:translate(0,0)", "100%": "transform:translate(-420px,-70px)"}, "linear")
    css += "".join(loop(f"e{i}", .9 + i * .23, {"50%": "transform:scaleY(.3)"}, delay=-i * .4, extra="transform-box:fill-box;transform-origin:50% 100%;") for i in range(4))
    clouds = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}" fill="url(#cl)" opacity="{o}"/>' for x, y, w, h, o in ((190, 170, 300, 17, .75), (420, 208, 260, 11, .8), (760, 150, 280, 15, .7), (90, 236, 230, 9, .8), (660, 232, 200, 7, .9), (520, 118, 240, 11, .4)))
    w = "#f4f4f8"
    bar = (f'<rect y="330" width="{W}" height="170" fill="url(#dark)"/><rect x="24" y="424" width="832" height="5" rx="2.5" fill="#fff" opacity=".28"/><clipPath id="pc"><rect x="24" y="420" width="832" height="14"/></clipPath>'
           f'<g clip-path="url(#pc)"><g class="pr"><rect x="-400" y="424" width="861" height="5" rx="2.5" fill="#ffa14f"/></g></g><g class="pr"><circle cx="461" cy="426.5" r="8" fill="#fff"/></g>'
           f'<circle cx="104" cy="464" r="22" fill="#ffa14f"/><path d="M98 456v16M110 456v16" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
           f'<g {LINE} stroke="{w}" stroke-width="2"><path d="M60 456L46 464l14 8ZM43 456v16M148 456l14 8-14 8ZM165 456v16"/><path d="M194 460h5l7-6v20l-7-6h-5ZM212 459q4 5 0 10M216 455q8 9 0 18"/><rect x="664" y="454" width="24" height="18" rx="3" stroke="#ffa14f"/><path stroke="#ffa14f" d="M669 467h5M678 467h5"/><rect x="794" y="455" width="24" height="17" rx="3"/><path d="M836 460v-5h5M851 460v-5h-5M836 467v5h5M851 467v5h-5"/></g><rect x="808" y="464" width="10" height="8" rx="1.5" fill="{w}"/>'
           f'<rect x="230" y="462" width="76" height="4" rx="2" fill="#fff" opacity=".35"/><rect x="230" y="462" width="46" height="4" rx="2" fill="#fff"/><circle cx="276" cy="464" r="5.5" fill="#fff"/>{text("4K", 324, 470, 18, w, "700")}{text("1x", 706, 470, 18, w, "700")}'
           + "".join(f'<rect class="e{i}" x="{750 + i * 7}" y="{454 + (i * 5) % 7}" width="4.5" height="{18 - (i * 5) % 7}" rx="1.5" fill="{w}"/>' for i in range(4)))
    defs = (fade("sky", (0, "#1a1147"), (.32, "#6a2a86"), (.6, "#f0506e"), (.82, "#ff9a4d"), (1, "#ffd884")) + fade("sea", (0, "#ff9a5e"), (.1, "#b84a78"), (.45, "#3b1d5e"), (1, "#0d0a26")) + fade("m1f", (0, "#8a3a86"), (1, "#f2707a")) + fade("m2f", (0, "#34185c"), (1, "#8a3370")) +
            fade("dark", (0, INK, 0), (.6, INK, .62), (1, INK, .92)) + fade("top", (0, "#0c0c16", .55), (1, "#0c0c16", 0)) + light("halo", "#ffe6a0", .95) + light("cl", "#ffd0b8", .8) + light("sd", "#fff6d8", 1))
    body = (f'<rect width="{W}" height="{SEA}" fill="url(#sky)"/><g class="cl">{clouds}</g><g class="sun">{glow("halo", 612, 214, 250)}<circle cx="612" cy="214" r="45" fill="#fff3cd"/></g><path class="m1" fill="url(#m1f)" d="{ridge(SEA + 2, 92, 31, bottom=SEA, w=960, peak=.18)}"/><path class="m2" fill="url(#m2f)" d="{ridge(SEA + 2, 62, 77, bottom=SEA, w=960, peak=.96)}"/>'
            f'<g class="bird" {LINE} stroke="#2b1144" stroke-width="2.4"><path d="M700 170q7-8 13 0q6-8 13 0M738 154q5-6 10 0q5-6 10 0M664 150q5-6 9 0q4-6 9 0"/></g><rect y="{SEA}" width="{W}" height="{H - SEA}" fill="url(#sea)"/>{glints}<rect width="{W}" height="180" fill="url(#top)"/>'
            f'{big("Kinoro", 38, 88, 62)}{text("The video player I made for Windows", 41, 122, 22, "#fff", "500")}{pill("Get it free", 842, 40, "#fff", INK, 21, 54, "end")}{text("Rust, built with AI help", 842, 122, 17, "#fff", "500", "end")}{bar}{subs}')
    return frame(W, H, INK, css, body, "Kinoro, a video and music player for Windows, free in the Microsoft Store. It opens in half a second and writes English subtitles without the internet. Built in Rust with AI help.", defs)


def swoop():
    W, H, cx, cy = 880, 500, 604, 236
    R = 9.0
    css = (loop("cu", R, {"0%": "transform:translate(792px,430px)", "13%,28%": f"transform:translate({cx}px,{cy}px)", "36%,100%": f"transform:translate({cx + 4}px,{cy - 100}px)"}, "cubic-bezier(.5,0,.15,1)", extra=f"transform:translate({cx + 4}px,{cy - 100}px);") +
           loop("wh", R, {"0%,15%": "transform:scale(.3) rotate(-50deg);opacity:0", "21%,44%": "transform:none;opacity:1", "48%,99%": "transform:scale(1.12);opacity:0", "100%": "transform:scale(.3) rotate(-50deg);opacity:0"}, "cubic-bezier(.16,1,.3,1)", extra=f"transform-origin:{cx}px {cy}px;") +
           loop("hi", R, {"0%,30%": "opacity:0", "33%,100%": "opacity:1"}, "linear") + loop("ke", R, {"0%,14%,45%,100%": "transform:none;fill:#1d2050", "16%,43%": "transform:translateY(4px);fill:#ff6a2b"}, "linear") + loop("kt", R, {"0%,14%,45%,100%": "transform:none", "16%,43%": "transform:translateY(4px)"}, "linear") +
           loop("po", R, {"0%,45%": "transform:translateY(150px)", "52%,96%": "transform:none", "100%": "transform:translateY(150px)"}, "cubic-bezier(.16,1,.3,1)") + loop("ba", R, {"0%,50%": "transform:scaleX(0)", "80%,100%": "transform:none"}, "cubic-bezier(.4,0,.3,1)", extra="transform-box:fill-box;transform-origin:0 50%;") +
           loop("sv", R, {"0%,80%": "opacity:0", "82%,100%": "opacity:1"}, "linear") + loop("sg", R, {"0%,80%": "opacity:1", "82%,100%": "opacity:0"}, "linear") + loop("di", R, {"0%,15%,50%,100%": "opacity:0", "21%,44%": "opacity:.62"}, "linear") +
           loop("q1", 21, {"50%": "transform:translate(60px,40px)"}) + loop("q2", 27, {"50%": "transform:translate(-80px,-30px)"}) + loop("bl", 5, {"50%": "transform:translateY(-14px)"}))
    P = lambda q, a: f"{cx + q * math.cos(a):.1f} {cy + q * math.sin(a):.1f}"
    wheel = f'<circle cx="{cx}" cy="{cy}" r="152" fill="{INK}" opacity=".5"/>'
    for i, t in enumerate(("4K", "1080p", "720p", "480p", "Open", "Cover", "MP3", "M4A")):
        a, g = -math.pi / 2 + i * math.tau / 8, .028
        h = math.tau / 16 - g
        d = f"M{P(143, a - h)}A143 143 0 0 1 {P(143, a + h)}L{P(56, a + h - .05)}A56 56 0 0 0 {P(56, a - h + .05)}Z"
        tx, ty = cx + 106 * math.cos(a), cy + 106 * math.sin(a) + 7
        wheel += f'<path d="{d}" fill="#262a5e" fill-opacity=".94" stroke="#fff" stroke-opacity=".16" stroke-width="1.5" stroke-linejoin="round"/>{text(t, tx, ty, 20.5, "#fff", "700", "middle")}'
        if not i:
            wheel += f'<g class="hi">{glow("hot", cx, cy - 104, 118)}<path d="{d}" fill="url(#seg)" stroke="#fff" stroke-opacity=".5" stroke-width="1.5"/>{text(t, tx, ty + 1, 27, "#fff", "700", "middle")}</g>'
    wheel += f'<circle cx="{cx}" cy="{cy}" r="47" fill="{INK}"/><path d="M{cx} {cy - 17}v28M{cx - 12} {cy}l12 12 12-12M{cx - 15} {cy + 21}h30" {LINE} stroke="#fff" stroke-width="4"/>'
    video = (f'<clipPath id="v"><rect x="392" y="92" width="424" height="262" rx="14"/></clipPath><g clip-path="url(#v)"><rect x="392" y="92" width="424" height="262" fill="url(#vs)"/>{glow("vl", 700, 150, 190)}<g class="bl"><path d="M676 166q0-36 32-36t32 36q0 22-22 40h-20q-22-18-22-40Z" fill="url(#ba)"/><path d="M708 130q-13 18-13 36 0 22 9 40M708 130q13 18 13 36 0 22-9 40" stroke="#fff" stroke-opacity=".45" stroke-width="2" fill="none"/><path d="M700 216h16v11h-16ZM699 206l1.5 10M717 206l-1.5 10" stroke="#5a2a10" stroke-width="1.5" fill="#7a3d18"/></g>'
             f'<path transform="translate(380)" fill="#5a6bff" opacity=".7" d="{ridge(306, 90, 5, w=440, bottom=360)}"/><path transform="translate(380)" fill="#2c37b8" d="{ridge(336, 70, 14, w=440, bottom=360)}"/><path transform="translate(380)" fill="#141a66" d="{ridge(356, 44, 3, w=440, bottom=360)}"/><rect class="di" x="392" y="92" width="424" height="262" fill="{INK}" opacity="0"/></g>')
    page = (shade(368, 36, 474, 428, 18) + f'<rect x="368" y="36" width="474" height="428" rx="18" fill="#f4f4fb"/><path d="M368 78V54a18 18 0 0 1 18-18h438a18 18 0 0 1 18 18v24Z" fill="#e3e4f4"/><g fill="#b9bbd8"><circle cx="392" cy="57" r="5.5"/><circle cx="410" cy="57" r="5.5"/><circle cx="428" cy="57" r="5.5"/></g><rect x="452" y="45" width="330" height="24" rx="12" fill="#fff"/>{video}'
            f'<rect x="392" y="374" width="270" height="14" rx="7" fill="#c9cbe6"/><circle cx="406" cy="416" r="14" fill="{LILAC}"/><rect x="430" y="405" width="120" height="9" rx="4.5" fill="#d5d7ec"/><rect x="430" y="420" width="78" height="8" rx="4" fill="#e3e4f4"/>')
    popup = (f'<g class="po">{shade(540, 366, 312, 106, 16)}<rect x="540" y="366" width="312" height="106" rx="16" fill="#1e2030"/><rect x="540.7" y="366.7" width="310.6" height="104.6" rx="15.5" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="1.4"/>{text("Over the mountains", 560, 397, 19, "#fff", "700")}'
             f'<g class="sg" opacity="0">{text("Saving in 4K", 560, 422, 17, "#a2a5c0")}</g><g class="sv">{text("Saved in 4K", 560, 422, 17, MINT)}</g><g {LINE} stroke="#d9dbee" stroke-width="1.9"><path d="M785 389l12 7-12 7ZM823 390l12 12M835 390l-12 12"/></g><rect x="560" y="442" width="272" height="7" rx="3.5" fill="#33364e"/><rect class="ba" x="560" y="442" width="272" height="7" rx="3.5" fill="url(#pb)"/></g>')
    key = lambda x, w, t: f'<rect x="{x}" y="250" width="{w}" height="62" rx="14" fill="#0a0b26"/><rect class="ke" x="{x}" y="244" width="{w}" height="60" rx="14" fill="{CORAL}" stroke="#fff" stroke-opacity=".25" stroke-width="1.5"/><g class="kt">{text(t, x + w / 2, 283, 25, "#fff", "700", "middle")}</g>'
    defs = (light("o1", BLUE, .95) + light("o2", CORAL, .8) + light("hot", CORAL, .7) + light("vl", "#ffe9c0", .9) + fade("vs", (0, "#5b8cff"), (.6, "#bcd0ff"), (1, "#ffd9c2")) + fade("ba", (0, "#ffb347"), (1, "#ff4d5e")) + fade("seg", (0, "#ff8a4a"), (1, "#ff4f3a")) + fade("pb", (0, "#ffc04a"), (1, "#ff6f61"), angle=(0, 0, 1, 0)))
    body = (f'<g class="q1">{glow("o1", 150, 60, 520, 380)}</g><g class="q2">{glow("o2", 800, 520, 470, 330)}</g>{page}<g class="wh">{wheel}</g>{popup}<g class="cu">{POINTER}</g>'
            f'{big("Swoop", 38, 98, 58)}' + "".join(text(t, 41, 140 + i * 31, 23, "#dfe2ff") for i, t in enumerate(("Point at a video. Hold two", "keys. Swoop to a format.", "Let go, and it's yours."))) +
            f'{key(40, 92, "Alt")}{key(146, 66, "Q")}{pill("Download", 40, 340, "#fff", INK, 21, 54)}{text("The wheel is for Windows. macOS", 41, 432, 17, "#c6caf5")}{text("and Linux get a simple window.", 41, 454, 17, "#c6caf5")}{text("Rust, built with AI help", 41, 476, 16, "#8f95d6")}')
    return frame(W, H, "#0d0f38", css, body, "Swoop downloads videos by pointing at them: hold Alt and Q over a video, move to a format, let go. The wheel is for Windows; macOS and Linux get a simple window. Built in Rust with AI help.", defs)


FEATHER = "M84 172C58 112 112 50 208 46C209 72 204 94 194 113L166 117L184 129C174 143 162 154 149 162L124 161L136 169C119 177 101 178 84 172Z"


def feather():
    """The Halka mark, with every barb drawn."""
    q = lambda t: ((1 - t) ** 2 * 70 + 2 * t * (1 - t) * 108 + t * t * 203, (1 - t) ** 2 * 188 + 2 * t * (1 - t) * 118 + t * t * 50)
    barbs = ["", ""]
    for i in range(86):
        t = .1 + i / 86 * .92
        x, y = q(t)
        for k, (dx, dy) in enumerate(((-34 + t * 30, -62), (66, 22 - t * 26))):
            barbs[k] += f"M{x:.1f} {y:.1f}q{dx * .35:.1f} {dy * .7:.1f} {dx + 16:.1f} {dy:.1f}"
    return (f'<clipPath id="fe"><path d="{FEATHER}"/></clipPath><path d="{FEATHER}" fill="url(#fw)"/><g clip-path="url(#fe)" fill="none" stroke-width=".7"><path d="{barbs[0]}" stroke="#1f9fd6" stroke-opacity=".42"/><path d="{barbs[1]}" stroke="#3b5bdb" stroke-opacity=".5"/></g>'
            '<path d="M53 206Q104 120 203 50Q108 126 58 208Z" fill="#fff" stroke="#fff" stroke-width="2.5" stroke-linejoin="round"/><path d="M58 204Q104 126 198 54" fill="none" stroke="#3fb4d6" stroke-width="1.2"/>')


def halka():
    W, H, R = 880, 470, 9.0
    rnd = random.Random(6)
    css = (loop("fl", 9, {"0%,100%": "transform:rotate(-7deg)", "50%": "transform:translate(-10px,24px) rotate(6deg)"}, extra="transform-box:fill-box;transform-origin:40% 60%;") + loop("k1", 24, {"50%": "transform:translate(-90px,50px)"}) + loop("k2", 30, {"50%": "transform:translate(110px,-40px)"}) +
           loop("ad", R, {"0%,22%": "transform:none;opacity:1", "40%,92%": "transform:translate(var(--x),var(--y)) rotate(var(--r));opacity:0", "92.1%": "transform:none;opacity:0", "98%,100%": "transform:none;opacity:1"}, "cubic-bezier(.3,0,.6,1)", extra="transform-box:fill-box;transform-origin:50% 50%;") +
           loop("lb", R, {"0%,21%": "opacity:1", "24%,97%": "opacity:0", "100%": "opacity:1"}, "linear") + loop("up", R, {"0%,34%": "transform:none", "46%,92%": "transform:translateY(-92px)", "100%": "transform:none"}, "cubic-bezier(.5,0,.1,1)") +
           "".join(loop(f"z{i}", R, {f"0%,{44 + i * 7}%": "opacity:1", f"{50 + i * 7}%,94%": "opacity:.34", "100%": "opacity:1"}, "linear") + loop(f"n{i}", R, {f"0%,{44 + i * 7}%": "opacity:0", f"{50 + i * 7}%,94%": "opacity:1", "100%": "opacity:0"}, "linear") for i in range(3)))

    def ad(x, y, w, h, fill, delay):
        nx, ny = round(w / 21), round(h / 21)
        px, py = w / nx, h / ny
        return "".join(f'<rect class="ad" style="--x:{60 + rnd.random() * 190:.0f}px;--y:{-40 - rnd.random() * 190:.0f}px;--r:{rnd.uniform(-200, 200):.0f}deg;animation-delay:{delay + i / nx * .5 + rnd.random() * .25:.2f}s" x="{x + i * px:.1f}" y="{y + j * py:.1f}" width="{px + .4:.1f}" height="{py + .4:.1f}" fill="{fill}"/>' for i in range(nx) for j in range(ny)) + f'<g class="lb" style="animation-delay:{delay}s">{text("Ad", x + w / 2, y + h / 2 + 11, 31, "#fff", "700", "middle")}</g>'
    row = lambda y, w, o=1.0: f'<rect x="216" y="{y}" width="{w}" height="11" rx="5.5" fill="#cfe0ee" opacity="{o}"/>'
    tabs = f'<rect x="50" y="86" width="126" height="38" rx="10" fill="#fff"/><circle cx="70" cy="105" r="8" fill="{CORAL}"/><rect x="86" y="101" width="70" height="8" rx="4" fill="#1b4a7a"/>'
    for i, k in enumerate(("#3b5bdb", "#3fbfae", "#f0a63a")):
        y = 134 + i * 44
        tabs += f'<g class="z{i}"><circle cx="70" cy="{y + 19}" r="8" fill="{k}"/><rect x="86" y="{y + 15}" width="{62 - i * 9}" height="8" rx="4" fill="#5e86a8"/></g><g class="n{i}" opacity="0">{text("z", 154, y + 23, 17, "#2b5f8f", "700")}{text("z", 164, y + 14, 12, "#2b5f8f", "700")}</g>'
    win = (shade(36, 36, 486, 398, 20, "#0b3a5c", a=.035) + '<rect x="36" y="36" width="486" height="398" rx="20" fill="#fff"/><path d="M190 36H56a20 20 0 0 0-20 20v358a20 20 0 0 0 20 20h134Z" fill="#dcecf6"/><g fill="#9fbfd6"><circle cx="58" cy="60" r="5.5"/><circle cx="76" cy="60" r="5.5"/><circle cx="94" cy="60" r="5.5"/></g>' + tabs +
           '<rect x="210" y="50" width="292" height="28" rx="14" fill="#edf4f9"/><path d="M226 63v-3a5 5 0 0 1 10 0v3M224 63h14v9h-14Z" fill="none" stroke="#5e9a86" stroke-width="2"/><rect x="250" y="60" width="96" height="8" rx="4" fill="#a9c3d6"/><clipPath id="pg"><path d="M190 88h332v326a20 20 0 0 1-20 20H190Z"/></clipPath>'
           f'<g clip-path="url(#pg)"><rect x="216" y="102" width="216" height="20" rx="7" fill="#12406b"/><g class="up"><g>{row(238, 280)}{row(260, 250)}{row(282, 270)}</g><rect x="216" y="312" width="280" height="150" rx="12" fill="url(#ph)"/><clipPath id="pi"><rect x="216" y="312" width="280" height="150" rx="12"/></clipPath><g clip-path="url(#pi)"><path transform="translate(206 0)" fill="#1f7fc0" opacity=".55" d="{ridge(450, 70, 9, w=300, bottom=480)}"/></g><rect x="216" y="482" width="280" height="50" rx="8" fill="#cfe0ee" opacity=".6"/></g>{ad(216, 138, 280, 82, "url(#a1)", 0)}{ad(388, 334, 110, 84, "#ff4d6d", .3)}</g>')
    defs = (fade("bg", (0, "#5fe0d0"), (.5, "#2aa7dc"), (1, "#3b5bdb"), angle=(0, 0, 1, 1)) + light("w", "#ffffff", .75) + light("d", "#2438c4", .7) + fade("fw", (0, "#ffffff"), (1, "#cfeefc"), angle=(1, 0, 0, 1)) + fade("ph", (0, "#a8dcff"), (1, "#ffe3cf")) +
            '<linearGradient id="a1" gradientUnits="userSpaceOnUse" x1="216" y1="0" x2="496" y2="0"><stop stop-color="#ff7a45"/><stop offset="1" stop-color="#ff3f7f"/></linearGradient>')
    body = (f'<rect width="{W}" height="{H}" fill="url(#bg)"/><g class="k1">{glow("w", 700, 60, 420, 260)}</g><g class="k2">{glow("d", 860, 480, 420, 260)}</g>{win}<g transform="translate(560 -22) scale(1.22)"><g class="fl">{feather()}</g></g>'
            f'{big("Halka", 556, 300, 56)}' + "".join(text(t, 559, 338 + i * 29, 22, "#fff") for i, t in enumerate(("Urdu for light. A browser that", "sheds ads and lets idle tabs", "sleep. First release soon."))) + text("Rust, built with AI help", 559, 428, 16, "#e3f4ff"))
    return frame(W, H, "#2aa7dc", css, body, "Halka, Urdu for light: a light web browser for Windows that sheds ads and lets idle tabs sleep. Built in Rust with AI help. Not released yet.", defs)


def button(kind, label, note):
    """A link: site, linkedin or itch."""
    a, b, icon = {
        "site": (BLUE, "#7c5cff", f'<g {LINE} stroke="#fff" stroke-width="3"><circle cx="46" cy="50" r="17"/><path d="M29 50h34M46 33q-16 17 0 34M46 33q16 17 0 34"/></g>'),
        "linkedin": ("#0a66c2", "#29a3ff", '<rect x="29" y="33" width="34" height="34" rx="8" fill="#fff"/><path d="M38.5 46.5v13M46 59.5v-13M46 52q0-5 5-5t5 5v7.5" stroke="#0a66c2" stroke-width="4" fill="none"/><circle cx="38.5" cy="41" r="2.5" fill="#0a66c2"/>'),
        "itch": ("#ff3f5e", CORAL, f'<rect x="26" y="37" width="40" height="27" rx="13.5" fill="#fff"/><path d="M35 50.5h9M39.5 46v9" stroke="#ff3f5e" stroke-width="3.5" stroke-linecap="round"/><circle cx="53" cy="54" r="2.8" fill="#ff3f5e"/><circle cx="58" cy="47.5" r="2.8" fill="#ff3f5e"/>')}[kind]
    css = loop("s", 6, {"0%,55%": "transform:translateX(-260px)", "90%,100%": "transform:translateX(420px)"}, "cubic-bezier(.4,0,.2,1)", extra="transform:translateX(-260px);") + loop("a", 2.4, {"50%": "transform:translate(4px,-4px)"})
    defs = fade("g", (0, a), (1, b), angle=(0, 0, 1, 1)) + fade("sh", (0, "#fff", 0), (.5, "#fff", .32), (1, "#fff", 0), angle=(0, 0, 1, 0)) + light("l", "#fff", .4)
    body = (f'<rect width="280" height="100" fill="url(#g)"/>{glow("l", 40, 0, 190, 90)}<g class="s"><path d="M60 0h70l-40 100h-70Z" fill="url(#sh)"/></g>{icon}{text(label, 82, 47, 25, "#fff", "700")}{text(note, 82, 71, 17.5, "#fff")}'
            f'<path class="a" d="M236 58l15-15M240 43h11v11" {LINE} stroke="#fff" stroke-width="3.5"/>')
    return frame(280, 100, a, css, body, f"{label}: {note}", defs, 24)
