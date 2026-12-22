#!/usr/bin/env python3
"""Rebuilds README.md and the drawings in assets/ from projects.json (your words and numbers) + live data from GitHub
(contributions, every repo and its commits by hour, and what changed in the latest ones).
Run by GitHub Actions every 6 hours, on every edit of projects.json, or by hand:  python .github/scripts/update_readme.py
By hand, set GITHUB_TOKEN to redraw the live pictures too: GitHub only gives that data to a signed-in caller.
Offline preview (no network, keeps the last city):  python .github/scripts/update_readme.py --offline"""
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

import apps
import draw
import scenes

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
CFG = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
LIVE = """query($u:String!,$id:ID!){user(login:$u){createdAt
 calendar:contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
 %s
 repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,orderBy:{field:CREATED_AT,direction:DESC}){nodes{name createdAt isFork primaryLanguage{name}
  defaultBranchRef{target{... on Commit{history(first:100,author:{id:$id}){nodes{committedDate}}}}}}}}}"""
YEAR = 'y%d:contributionsCollection(from:"%d-01-01T00:00:00Z",to:"%d-12-31T23:59:59Z"){contributionCalendar{totalContributions}}'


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


def fetch_graphs(cfg, token):
    """Everything the live drawings need, or None: the drawings already in assets/ are then kept."""
    u, now = cfg["user"], dt.datetime.now(dt.timezone.utc)
    try:
        me = api(f"/users/{u}", token)
        years = range(int(me["created_at"][:4]), now.year + 1)
        q = LIVE % " ".join(YEAR % (y, y, y) for y in years)
        d = api("/graphql", token, {"query": q, "variables": {"u": u, "id": me["node_id"]}})["data"]["user"]
        weeks = d["calendar"]["contributionCalendar"]["weeks"]
        repos = [r for r in d["repositories"]["nodes"] if r["name"].lower() not in (u.lower(), f"{u}.github.io".lower())]
        hours = [0] * 24
        for r in repos:
            for c in ((r["defaultBranchRef"] or {}).get("target") or {}).get("history", {}).get("nodes", []):
                hours[(dt.datetime.fromisoformat(c["committedDate"].replace("Z", "+00:00")) + dt.timedelta(hours=5)).hour] += 1
        lang = Counter((r["primaryLanguage"] or {"name": "Other"})["name"] for r in repos if not r["isFork"])
        lang["Jupyter"] = lang.pop("Jupyter Notebook", 0)
        top = lang.most_common(5)
        return {"days": [(dt.date.fromisoformat(x["date"]), x["contributionCount"]) for w in weeks for x in w["contributionDays"]],
                "years": {y: n for y in years if (n := d[f"y{y}"]["contributionCalendar"]["totalContributions"])},
                "hours": hours, "langs": top + [("Other", sum(lang.values()) - sum(n for _, n in top))],
                "stops": sorted(((r["name"], dt.date.fromisoformat(r["createdAt"][:10])) for r in repos), key=lambda s: s[1])}
    except (urllib.error.URLError, KeyError, TypeError) as e:
        print(f"[warn] no graph data, keeping the last drawings: {e}")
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
    return {"recent": recent, "graphs": fetch_graphs(cfg, token)}


def picture(name, art, link="", width="100%", themed=False):
    """The Markdown for one drawing. Its text for screen readers is the drawing's own label."""
    file = f"{name}-day" if themed else name
    svg = art.get(file) or (ASSETS / f"{file}.svg").read_text(encoding="utf-8")
    alt = re.search(r'aria-label="([^"]*)"', svg)[1]
    img = f'<img src="assets/{file}.svg" width="{width}" alt="{alt}">'
    if themed:
        img = f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-night.svg">{img}</picture>'
    return f'<a href="{link}">{img}</a>' if link else img


def build(cfg, art):
    u, me = cfg["user"], cfg["readme"]
    repo = lambda r: f"https://github.com/{u}/{r}"
    app = {a["repo"]: a["url"] for a in me["apps"]}
    links = lambda r: " &nbsp;•&nbsp; ".join(f'<a href="{h}">{n}</a>' for a in me["apps"] if a["repo"] == r for n, h in a["links"])
    out = [picture("city", art, cfg["site"], themed=True),
           '<p align="center">' + "\n".join(picture(f"link-{k}", art, h, "32%") for k, _, _, h in me["links"]) + "</p>",
           me["about"],
           picture("kinoro", art, app["kinoro"]), f'<p align="center">{links("kinoro")}</p>',
           picture("swoop", art, app["swoop"]), f'<p align="center">{links("swoop")}</p>',
           picture("halka", art, repo("halka")),
           picture("houses", art, repo("sahi-daam-fair-price-detector"), themed=True),
           picture("reuters", art, repo("fake_news_style_detector"), themed=True),
           '<p align="center">' + picture("resume", art, repo("resume-category-classifier"), "49%", True) + "\n" + picture("churn", art, repo("churn-prediction-pipeline"), "49%", True) + "</p>",
           picture("database", art, repo("Riphah-DDB_ADBMS-Project"), themed=True),
           '<p align="center">' + "\n".join(picture(k, art, repo(r), "49%") for k, r in (("mudabbir", "MUDABBIR"), ("stego", "SecureStego"), ("hisaab", "Hisaab"), ("zylo", "Zylo"))) + "</p>",
           picture("metro", art, f"https://github.com/{u}?tab=repositories", themed=True)]
    stops = art.get("_stops")
    if stops:
        known = {r for ln in me["metro"]["lines"] for r in ln["stops"]}
        rows = []
        for ln in me["metro"]["lines"]:
            mine = [n for n, _ in stops if n in ln["stops"] or (ln.get("rest") and n not in known)]
            rows.append(f'**{ln["name"]}:** ' + ", ".join(f"[{n}]({repo(n)})" for n in mine))
        (ASSETS / "stops.md").write_text("\n\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    if (ASSETS / "stops.md").exists():
        out.append("<details><summary><b>Every stop, with links</b></summary>\n\n" + (ASSETS / "stops.md").read_text(encoding="utf-8") + "\n</details>")
    out += [picture("rhythm", art, themed=True), picture("board", art, f"https://github.com/{u}?tab=repositories", themed=True),
            picture("arcade", art, "https://zikakito.itch.io/"), picture("love", art, themed=True),
            f'<p align="center"><i>{cfg["quote"]}</i><br><sub>I label anything built with AI as AI-built, and tutorial work as tutorial-guided. Every picture here is drawn by <a href=".github/scripts">my own scripts</a>, made with AI help. The live ones are redrawn every 6 hours.</sub></p>\n']
    return "\n\n".join(out)


def drawings(cfg, live):
    """Every drawing, by file name. Live ones only when there is live data."""
    me, out = cfg["readme"], {}
    for name in ("kinoro", "swoop", "halka"):
        out[name] = getattr(apps, name)()
    for name in ("mudabbir", "stego", "hisaab", "zylo"):
        out[name] = scenes.tile(name)
    for kind, label, note, _ in me["links"]:
        out[f"link-{kind}"] = apps.button(kind, label, note)
    out["arcade"] = scenes.arcade(me["alias"])
    g = (live or {}).get("graphs")
    for theme, c in (("day", scenes.DAY), ("night", scenes.NIGHT)):
        for name in ("houses", "reuters", "resume", "churn", "database", "love"):
            out[f"{name}-{theme}"] = getattr(scenes, name)(c)
        if live and live["recent"]:
            out[f"board-{theme}"] = scenes.board(c, [(r["name"], rel(r["pushed"]), r["commit"] or "pushed") for r in live["recent"]])
        if g:
            out[f"city-{theme}"] = draw.city(g["days"], cfg["name"], me["line"], me["alias"], night=theme == "night")
            out[f"metro-{theme}"] = scenes.metro({**c, "short": me["metro"]["short"]}, g["stops"], me["metro"])
            out[f"rhythm-{theme}"] = scenes.rhythm(c, g["hours"], g["years"], g["langs"])
    if g:
        out["_stops"] = g["stops"]
    return out


def main():
    live = None
    if "--offline" not in sys.argv:
        try:
            live = fetch_live(CFG, os.environ.get("GITHUB_TOKEN", ""))
        except Exception as e:  # noqa: BLE001
            sys.exit(f"README update FAILED (README left unchanged): {e}")
    art = drawings(CFG, live)
    readme = build(CFG, art)                                    # build everything before writing anything
    for name, svg in art.items():
        if not name.startswith("_"):
            (ASSETS / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")
    (ROOT / "README.md").write_text(readme, encoding="utf-8", newline="\n")
    print("README.md rebuilt", "(live data)" if live else "(offline preview)")


if __name__ == "__main__":
    main()
