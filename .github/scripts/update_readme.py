#!/usr/bin/env python3
"""Rebuilds README.md and the drawings in assets/ from projects.json (your words and numbers) + live data from GitHub
(contributions per day, latest releases, recently pushed repos and what changed in them).
Run by GitHub Actions every 6 hours, on every edit of projects.json, or by hand:  python .github/scripts/update_readme.py
By hand, set GITHUB_TOKEN to redraw the city too: GitHub only gives the contribution calendar to a signed-in caller.
Offline preview (no network, keeps the last city):  python .github/scripts/update_readme.py --offline"""
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

import draw

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
CFG = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
CALENDAR = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"


def api(path, token="", body=None):
    h = {"User-Agent": "profile-readme-updater", "Accept": "application/vnd.github+json"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode() if body else None
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com" + path, data=data, headers=h), timeout=30) as r:
        return json.load(r)


def rel(iso):
    d = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
    return "today" if d < 1 else "yesterday" if d < 2 else f"{d} days ago" if d < 45 else f"{d // 30} months ago"


def fetch_days(user, token):
    """Contributions per day, or None: the drawing already in assets/ is then kept."""
    try:
        res = api("/graphql", token, {"query": CALENDAR, "variables": {"u": user}})
        weeks = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        return [(dt.date.fromisoformat(d["date"]), d["contributionCount"]) for w in weeks for d in w["contributionDays"]]
    except (urllib.error.URLError, KeyError, TypeError) as e:
        print(f"[warn] no contribution calendar, keeping the last city drawing: {e}")
        return None


def headline(commits):
    """The newest commit that says something: merges are skipped, prefixes like "feat(ui):" are dropped."""
    for c in commits:
        line = (c["commit"]["message"].splitlines() or [""])[0]
        if line and not line.startswith("Merge "):
            line = re.sub(r"^[a-z]+(\([^)]*\))?!?:\s+", "", line)
            return line[:1].upper() + line[1:]
    return ""


def fetch_live(cfg, token):
    u = cfg["user"]
    repos = [r for r in api(f"/users/{u}/repos?per_page=100&sort=pushed&type=owner", token)
             if not r["fork"] and not r["private"] and r["name"].lower() not in (u.lower(), f"{u}.github.io".lower())]
    recent = []
    for r in repos[:5]:
        try:
            c = api(f"/repos/{u}/{r['name']}/commits?per_page=15", token)
        except urllib.error.HTTPError as e:
            print(f"[warn] {r['name']}: HTTP {e.code}")
            c = []
        recent.append({"name": r["name"], "url": r["html_url"], "pushed": r["pushed_at"],
                       "commit": headline(c)})
    releases = {}
    for a in cfg["readme"]["apps"]:
        try:
            releases[a["repo"]] = api(f"/repos/{u}/{a['repo']}/releases/latest", token)
        except urllib.error.HTTPError as e:
            print(f"[warn] {a['repo']}: no release (HTTP {e.code})")
    return {"recent": recent, "releases": releases, "days": fetch_days(u, token)}


def esc(s):
    """Text that comes from a commit: show it, never let it become HTML, Markdown or an @mention."""
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\`*_\[\]|~#])", r"\\\1", s).replace("@", "@&#8203;")


def short(s, n=70):
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def bold(s):
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)


def build(cfg, live):
    u, site, me = cfg["user"], cfg["site"], cfg["readme"]
    live = live or {"recent": [], "releases": {}}
    out = [f'''<a href="{site}"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/city-night.svg"><img src="assets/city-day.svg" width="100%" alt="{cfg["name"]}. {me["line"]} My last year on GitHub drawn as Islamabad: one building per day, one lit window per contribution."></picture></a>
''', me["about"] + "\n", " &nbsp;•&nbsp; ".join(f"[**{n}**]({h})" for n, h in cfg["links"] if n != "GitHub") + "\n",
           "## Apps you can install today\n", "<table><tr>"]
    for a in me["apps"]:
        r = live["releases"].get(a["repo"])
        ver = f'<br><sub>{a["made"]}' + (f' Version {r["tag_name"].lstrip("v")}, released {rel(r["published_at"])}.' if r else "") + "</sub>"
        links = " &nbsp;•&nbsp; ".join(f'<a href="{h}">{n}</a>' for n, h in a["links"])
        out.append(f'''<td width="50%" valign="top">
<h3>{a["name"]}</h3>
<a href="{a["url"]}"><img src="https://raw.githubusercontent.com/{u}/{a["repo"]}/HEAD/{a["image"]}" alt="{a["alt"]}" width="100%"></a>
<p>{a["text"]}</p>
<p><b>{links}</b>{ver}</p>
</td>''')
    out.append(f"</tr></table>\n\n{me['apps_note']}\n\n## Models, with the catch written down\n\nEach building has 100 windows. The lit ones are the score.\n\n<table>")
    for i, m in enumerate(me["models"]):
        out.append(("<tr>" if i % 2 == 0 else "") + f'''<td width="50%" valign="top">
<img src="assets/{m["repo"]}.svg" align="left" width="120" alt="">
<h3><a href="https://github.com/{u}/{m["repo"]}">{m["name"]}</a></h3>
<p><b>{m["score"]}</b></p>
<p>{bold(m["text"])}</p>
<p><b>The catch:</b> {bold(m["catch"])}</p>
</td>''' + ("</tr>" if i % 2 or i == len(me["models"]) - 1 else ""))
    out.append("</table>\n\n## More I've built\n")
    out += [f"- {x}" for x in me["more"]]
    if live["recent"]:
        out.append("\n## Fresh from the workshop\n")
        out += [f"- [**{r['name']}**]({r['url']}), {rel(r['pushed'])}" + (f": {esc(short(r['commit']))}" if r["commit"] else "") for r in live["recent"]]
    out.append("\n## What I love\n")
    out += [f"- {x}" for x in me["love"]]
    out.append(f"\n## Where I'm heading\n\n- **Now:** {cfg['now']}.\n- **Next:** {cfg['next']}.\n- **Later:** {cfg['later']}.\n")
    out.append(f"I label anything built with AI as AI-built, and tutorial work as tutorial-guided.\n\n*{cfg['quote']}*\n")
    return "\n".join(out)


def drawings(cfg, days):
    """Every drawing, by file name."""
    me, out = cfg["readme"], {}
    if days:
        out["city-day.svg"] = draw.city(days, cfg["name"], me["line"], night=False)
        out["city-night.svg"] = draw.city(days, cfg["name"], me["line"], night=True)
    for m in me["models"]:
        label = f"{m['name']}: {m['score']}"
        out[m["repo"] + ".svg"] = draw.site(label) if m["lit"] is None else draw.building(m["lit"], label)
    return out


def main():
    live = None
    if "--offline" not in sys.argv:
        try:
            live = fetch_live(CFG, os.environ.get("GITHUB_TOKEN", ""))
        except Exception as e:  # noqa: BLE001
            sys.exit(f"README update FAILED (README left unchanged): {e}")
    readme, art = build(CFG, live), drawings(CFG, live and live["days"])     # build everything before writing anything
    for name, svg in art.items():
        (ASSETS / name).write_text(svg, encoding="utf-8", newline="\n")
    (ROOT / "README.md").write_text(readme, encoding="utf-8", newline="\n")
    print("README.md rebuilt", "(live data)" if live else "(offline preview)")


if __name__ == "__main__":
    main()
