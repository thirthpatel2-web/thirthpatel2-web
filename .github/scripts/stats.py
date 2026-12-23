"""Builds assets/stats.svg from live GitHub data (runs daily in Actions; standard library only).

Counts only public, non-fork repositories owned by the user, excluding this profile repo."""
import base64
import json
import os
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
    stops = [(0, (58, 20, 12)), (.3, (143, 37, 8)), (.6, (240, 88, 22)), (.85, (255, 176, 72)), (1, (255, 226, 178))]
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
            h, base = (6 + 118 * t, heat(.18 + .82 * t)) if n else (3, (30, 30, 34))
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
    W, H = 1000, 660
    tiles = [(f'{cal["totalContributions"]:,}', "contributions in a year"), (str(active), "active days"), (str(best["contributionCount"]), 'on my busiest day'), (str(len(repos)), "public projects")]
    parts = [skyline(cal, 112, 168)]
    for i, (big, small) in enumerate(tiles):
        parts.append(f'<text class="big" x="{44 + i * 236}" y="548">{big}</text><text class="dim" x="{45 + i * 236}" y="576">{escape(small)}</text>')
    x, bar, shades = 44, 912, [.95, .74, .58, .42, .28, .14]
    share = sum(n for _, n in top) or 1
    for i, (lang, n) in enumerate(top):
        w = bar * n / share
        parts.append(f'<rect x="{x:.1f}" y="606" width="{max(2, w - 3):.1f}" height="12" fill="rgb{heat(shades[i])}"/>')
        if w > 92:
            parts.append(f'<text class="dim" x="{x:.1f}" y="640">{escape(lang)} {100 * n / total:.0f}%</text>')
        x += w
    label = (f'My last year on GitHub as a skyline, one tower a day: {cal["totalContributions"]} contributions on {active} days, {best["contributionCount"]} on the busiest. '
             f'{len(repos)} public projects. Most used: {top[0][0] if top else "none"}.')
    css = (font("Unbounded", "unbounded.woff") + font("Golos", "golos.woff")
           + "text{font:17px Golos,'Segoe UI',sans-serif}.dim{fill:#b9b2aa}.big{font:44px Unbounded,'Arial Black',sans-serif;letter-spacing:-2.2px;fill:#fff0dc}"
           + "@media (prefers-reduced-motion:no-preference){.t{animation:up .9s cubic-bezier(.2,1.25,.35,1) backwards}}@keyframes up{from{transform:translateY(46px);opacity:0}}")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H - 100}" viewBox="0 100 {W} {H - 100}" role="img" aria-label="{escape(label)}"><style>{css}</style>'
           '<defs><radialGradient id="g" cx=".72" cy=".55" r=".75"><stop offset="0" stop-color="#2a0f08"/><stop offset="1" stop-color="#0a0a0c"/></radialGradient></defs>'
           f'<rect y="100" width="{W}" height="{H - 100}" rx="14" fill="url(#g)"/>{"".join(parts)}</svg>\n')
    (ROOT / "assets/stats.svg").write_text(svg, "utf-8", newline="\n")
    print(f"stats.svg: {len(repos)} repos, {commits} commits, {stars} stars, langs={[k for k, _ in top]}")


if __name__ == "__main__":
    main()
