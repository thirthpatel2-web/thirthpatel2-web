"""Builds the live cards (year of contributions, latest commits), each in a wide and a phone size, from GitHub data. Runs daily; standard library only.

Counts only public, non-fork repositories owned by the user, excluding this profile repo."""
import base64
import json
import os
import re
import urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

USER = os.environ.get("GH_USER", "thirthpatel2-web")
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def font(name, file):
    data = base64.b64encode((ROOT / ".github/fonts" / file).read_bytes()).decode()
    return f"@font-face{{font-family:{name};src:url(data:font/woff;base64,{data})}}"


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-stats"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def calendar():
    """A year of contributions, one entry per day, exactly as GitHub counts them."""
    query = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount}}}}}}"
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": query, "variables": {"u": USER}}).encode(),
                                 headers={"Authorization": f"Bearer {TOKEN}", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def heat(t):
    stops = [(0, (38, 66, 90)), (.35, (66, 110, 146)), (.7, (134, 180, 214)), (.86, (214, 222, 220)), (1, (244, 169, 112))]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if t <= b:
            return mix(ca, cb, (t - a) / (b - a))
    return stops[-1][1]


def skyline(cal, x0, y0):
    """The year as a block model: one tower per day, height from the day's count (square root, so quiet days still show)."""
    weeks, dx, dy, wx, wy = cal["weeks"], 14.6, 4.1, -9.6, 7.4
    top = max((d["contributionCount"] for w in weeks for d in w["contributionDays"]), default=0) or 1
    hexed = lambda c, k=1.0: "#" + "".join(f"{min(255, round(v * k)):02x}" for v in c)
    out = []
    for i, week in enumerate(weeks):
        for d in week["contributionDays"]:
            n, j = d["contributionCount"], d["weekday"]
            t = (n / top) ** .5
            h, base = (6 + 118 * t, heat(.18 + .82 * t)) if n else (3, (32, 41, 52))
            x, y, g = x0 + i * dx + j * wx, y0 + i * dy + j * wy, .86
            a, b, c, e = (x, y), (x + dx * g, y + dy * g), (x + dx * g + wx * g, y + dy * g + wy * g), (x + wx * g, y + wy * g)
            up = lambda q: f"{q[0]:.1f},{q[1] - h:.1f}"
            dn = lambda q: f"{q[0]:.1f},{q[1]:.1f}"
            faces = (f'<path d="M{up(e)}L{up(c)}L{dn(c)}L{dn(e)}Z" fill="{hexed(base, .62)}"/>'
                     f'<path d="M{up(b)}L{up(c)}L{dn(c)}L{dn(b)}Z" fill="{hexed(base, .36)}"/>'
                     f'<path d="M{up(a)}L{up(b)}L{up(c)}L{up(e)}Z" fill="{hexed(base)}"/>')
            out.append(f'<g class="t" style="animation-delay:{i * .028 + j * .04:.2f}s">{faces}</g>' if n else faces)
    return "".join(out)


def main():
    repos = [r for r in get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
             if not r["fork"] and not r["private"] and r["name"].lower() != USER.lower()]
    stars = sum(r["stargazers_count"] for r in repos)
    commits = 0
    for r in repos:
        try:
            for c in get(f"https://api.github.com/repos/{USER}/{r['name']}/contributors?per_page=100"):
                if c.get("login", "").lower() == USER.lower():
                    commits += c["contributions"]
        except Exception:  # empty repos return 204/404 - skip them
            pass
    langs = {}
    for r in repos:
        for lang, n in get(r["languages_url"]).items():
            langs[lang] = langs.get(lang, 0) + n
    total = sum(langs.values()) or 1
    top = [kv for kv in sorted(langs.items(), key=lambda kv: -kv[1]) if kv[1] / total >= 0.005][:6]

    cal = calendar()
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    active, best = sum(d["contributionCount"] > 0 for d in days), max(days, key=lambda d: d["contributionCount"])
    tiles = [(f'{cal["totalContributions"]:,}', "contributions in a year"), (str(active), "active days"), (str(best["contributionCount"]), "on my busiest day"), (str(len(repos)), "public projects")]
    label = (f'My last year on GitHub as a skyline, one tower a day: {cal["totalContributions"]} contributions on {active} days, {best["contributionCount"]} on the busiest. '
             f'{len(repos)} public projects. Most used: {top[0][0] if top else "none"}.')
    css = (font("Num", "archivo-num.woff") + font("Archivo", "archivo-500.woff")
           + ".dim{font:17px Archivo,'Segoe UI',sans-serif;fill:#9fb0bf}.big{font:44px Num,'Arial Black',sans-serif;letter-spacing:-1px;fill:#efe9dc}"
           + "@media (prefers-reduced-motion:no-preference){.t{animation:up .9s cubic-bezier(.2,1.25,.35,1) backwards}}@keyframes up{from{transform:translateY(46px);opacity:0}}")
    shades, share = [.95, .74, .58, .42, .28, .14], sum(n for _, n in top) or 1
    for name, W, H, x0, y0, k, cols, step, ty, bar in (("stats", 1000, 560, 112, 68, 1.0, 4, 236, 448, 912), ("stats-m", 520, 520, 112, 60, .54, 2, 236, 274, 448)):
        parts = [f'<g transform="scale({k})">{skyline(cal, x0 if k == 1 else 136, y0 if k == 1 else 84)}</g>']
        for i, (big, small) in enumerate(tiles):
            x, y = 44 + i % cols * step, ty + i // cols * 92
            x = 36 + i % cols * step if cols == 2 else x
            parts.append(f'<text class="big" x="{x}" y="{y}">{big}</text><text class="dim" x="{x + 1}" y="{y + 28}">{escape(small)}</text>')
        x = 36 if cols == 2 else 44
        for i, (lang, n) in enumerate(top):
            w = bar * n / share
            parts.append(f'<rect x="{x:.1f}" y="{H - 54}" width="{max(2, w - 3):.1f}" height="12" fill="rgb{heat(shades[i])}"/>')
            if w > 92 or (cols == 2 and i == 1 and w > 60):
                parts.append(f'<text class="dim" x="{x:.1f}" y="{H - 20}">{escape(lang)} {100 * n / total:.0f}%</text>')
            x += w
        card(name, W, H, label, css, "".join(parts))
    log = latest([r["name"] for r in repos])
    print(f"{len(repos)} repos, {commits} commits, {stars} stars, langs={[k for k, _ in top]}, latest={log}")


def card(name, W, H, label, css, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(label, quote=True)}"><style>{css}</style>'
           f'<rect width="{W}" height="{H}" rx="14" fill="#141c25"/>{body}</svg>\n')
    (ROOT / f"assets/{name}.svg").write_text(svg, "utf-8", newline="\n")


def latest(names, show=7, each=2):
    """The newest commits on my public projects: at most two per project, so one busy day doesn't fill the card."""
    found = []
    for name in names:
        try:
            rows = get(f"https://api.github.com/repos/{USER}/{name}/commits?per_page=30")
        except Exception:  # an empty repository has no commits
            continue
        mine = []
        for c in rows:
            text = re.sub(r"\s*\(#\d+\)$", "", c["commit"]["message"].split("\n")[0]).strip()
            if ((c.get("author") or {}).get("login") or "").lower() == USER.lower() and len(c["parents"]) < 2 and len(text) > 8 and "github.io" not in name:
                mine.append((c["commit"]["author"]["date"], name, c["sha"][:7], text))
        found += mine[:each]
    found = sorted(found, reverse=True)[:show]
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    cut = lambda t, n: t if len(t) <= n else (t[:n - 1].rsplit(" ", 1)[0] if " " in t[:n - 1] else t[:n - 1]) + "…"
    day = lambda d: f"{int(d[8:10])} {months[int(d[5:7]) - 1]}"
    css = (font("Archivo", "archivo-500.woff") + font("Bold", "archivo-700.woff") + font("Hex", "mono-hex.woff")
           + "text{font:17.5px Archivo,'Segoe UI',sans-serif;fill:#c4d0da}.h{font:15.5px Hex,Consolas,monospace;fill:#86b4d6}.b{font:17.5px Bold,'Segoe UI',sans-serif;fill:#efe9dc}.d{fill:#8fa3b5}")
    label = "My latest commits. " + " ".join(f"{day(d)}, {n}: {t}." for d, n, _, t in found)
    dot = lambda y, i, h, last: ((f'<path d="M32 {y - h / 2 if i else y}V{y + h / 2 if i < last else y}" stroke="#33475a" stroke-width="2.5"/>') + f'<circle cx="32" cy="{y}" r="6.5" fill="#f4a970"/>')
    body = "".join(dot(40 + i * 54, i, 54, len(found) - 1) + f'<text class="h" x="58" y="{46 + i * 54}">{s}</text><text class="b" x="146" y="{46 + i * 54}">{escape(cut(n, 21))}</text>'
                   f'<text x="362" y="{46 + i * 54}">{escape(cut(t, 62))}</text><text class="d" x="972" y="{46 + i * 54}" text-anchor="end">{day(d)}</text>' for i, (d, n, s, t) in enumerate(found))
    card("commits", 1000, 26 + 54 * len(found), label, css, body)
    body = "".join(dot(48 + i * 80, i, 80, min(5, len(found)) - 1) + f'<text class="b" x="58" y="{44 + i * 80}" style="font-size:19px">{escape(cut(n, 30))}</text><text class="d" x="492" y="{44 + i * 80}" text-anchor="end">{day(d)}</text>'
                   f'<text x="58" y="{70 + i * 80}" style="font-size:18px">{escape(cut(t, 50))}</text>' for i, (d, n, s, t) in enumerate(found[:5]))
    card("commits-m", 520, 20 + 80 * min(5, len(found)), label, css, body)
    return len(found)


if __name__ == "__main__":
    main()
