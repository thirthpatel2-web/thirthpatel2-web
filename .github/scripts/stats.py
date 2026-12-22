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
    latest = max(repos, key=lambda r: r["pushed_at"]) if repos else None
    user = get(f"https://api.github.com/users/{USER}")
    since = user["created_at"][:4]

    W, H = 1000, 330
    tiles = [(str(len(repos)), "public projects"), (str(commits), "commits in them"), (str(len(langs)), "languages"), (since, "joined GitHub")]
    parts = []
    for i, (big, small) in enumerate(tiles):
        x, y = 44 + (i % 2) * 220, 92 + (i // 2) * 106
        parts.append(f'<text class="big" x="{x}" y="{y}" fill="url(#chrome)">{big}</text><text class="dim" x="{x}" y="{y + 30}">{escape(small)}</text>')
    for i, (lang, n) in enumerate(top):
        y, w = 50 + i * 33, max(8, 250 * n / top[0][1])
        parts.append(f'<text x="520" y="{y + 14}">{escape(lang)}</text><rect x="660" y="{y}" width="{w:.0f}" height="16" rx="8" fill="url(#hot)"/>'
                     f'<text class="dim" x="{672 + w:.0f}" y="{y + 14}">{100 * n / total:.1f}%</text>')
    latest_txt = f'Latest push: {latest["name"]}, {latest["pushed_at"][:10]}. Updated daily from GitHub.' if latest else ""
    label = f"{len(repos)} public projects, {commits} commits, {len(langs)} languages. Most used: {top[0][0] if top else 'none'}."
    css = (font("Unbounded", "unbounded.woff") + font("Golos", "golos.woff")
           + "text{font:18px Golos,'Segoe UI',sans-serif;fill:#f1f3f5}.dim{fill:#a3a9b1}.big{font:46px Unbounded,'Arial Black',sans-serif;letter-spacing:-2.5px;fill:url(#chrome)}")
    # Heat moves through the bars, and holds still for people who prefer less motion.
    css += ("@media (prefers-reduced-motion:no-preference){#flow{animation:f 5s linear infinite}}"
            "@keyframes f{from{transform:translateX(0)}to{transform:translateX(400px)}}")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(label)}"><style>{css}</style><defs>'
           '<linearGradient id="chrome" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".48" stop-color="#d5dae0"/><stop offset=".56" stop-color="#70777f"/><stop offset="1" stop-color="#eef0f3"/></linearGradient>'
           '<pattern id="hot" width="400" height="330" patternUnits="userSpaceOnUse"><g id="flow">'
           + "".join(f'<rect x="{x}" width="401" height="330" fill="url(#heat)"/>' for x in (-400, 0)) +
           '</g></pattern><linearGradient id="heat"><stop offset="0" stop-color="#8f1d04"/><stop offset=".35" stop-color="#ff5a16"/><stop offset=".5" stop-color="#ffc45c"/><stop offset=".65" stop-color="#ff5a16"/><stop offset="1" stop-color="#8f1d04"/></linearGradient></defs>'
           f'<rect width="{W}" height="{H}" rx="26"/>{"".join(parts)}<text class="dim" x="44" y="296">{escape(latest_txt)}</text></svg>\n')
    (ROOT / "assets/stats.svg").write_text(svg, "utf-8", newline="\n")
    print(f"stats.svg: {len(repos)} repos, {commits} commits, {stars} stars, langs={[k for k, _ in top]}")


if __name__ == "__main__":
    main()
