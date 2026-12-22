"""Builds assets/stats.svg from live GitHub data (runs daily in Actions; standard library only).

Counts only public, non-fork repositories owned by the user, excluding this profile repo."""
import json
import os
import urllib.request
from html import escape

from artwork import BOARD, SEAM, fonts, screw, write
from wiring import BLUE, GREEN, INK, PLATE, RED, WHITE, YELLOW

USER = os.environ.get("GH_USER", "thirthpatel2-web")
TOKEN = os.environ.get("GITHUB_TOKEN", "")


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

    W, H = 1000, 300
    tiles = [(str(len(repos)), "public projects"), (str(commits), "commits in them"), (str(len(langs)), "languages"), (since, "joined GitHub")]
    parts = []
    for i, (big, small) in enumerate(tiles):
        x, y = 34 + (i % 2) * 212, 34 + (i // 2) * 92
        parts.append(f'<rect x="{x}" y="{y}" width="198" height="78" rx="5" fill="{PLATE}" stroke="{INK}" stroke-width="2.5"/>'
                     f'<text class="d" x="{x + 16}" y="{y + 40}" font-size="31">{big}</text><text x="{x + 16}" y="{y + 63}" font-size="17">{escape(small)}</text>')
    y = 40
    colours = [BLUE, YELLOW, RED, GREEN, WHITE, INK]
    for i, (lang, n) in enumerate(top):
        w = max(6, 270 * n / top[0][1])
        parts.append(f'<text x="490" y="{y + 16}" font-size="18">{escape(lang)}</text>'
                     f'<rect x="630" y="{y}" width="{w:.0f}" height="19" fill="{colours[i]}" stroke="{INK}" stroke-width="2"/>'
                     f'<text x="{642 + w:.0f}" y="{y + 16}" font-size="17">{100 * n / total:.1f}%</text>')
        y += 30
    latest_txt = f'Latest push: {latest["name"]}, {latest["pushed_at"][:10]}. Updated daily from GitHub.' if latest else ""
    body = (f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="9" fill="{BOARD}" stroke="{SEAM}" stroke-width="3"/>'
            + screw(16, 16, 40) + screw(W - 16, 16, 10) + screw(16, H - 16, -20) + screw(W - 16, H - 16, 80)
            + f'<g fill="{INK}">{"".join(parts)}</g><rect x="34" y="226" width="932" height="46" rx="5" fill="#10201a"/>'
            f'<text x="54" y="256" font-size="18" fill="#d9f2e2">{escape(latest_txt)}</text>')
    css = fonts("Archivo", "B612") + "text{font-family:B612,'Segoe UI',sans-serif}.d{font-family:Archivo,'Arial Black',sans-serif}"
    write("stats", W, H, f"{len(repos)} public projects, {commits} commits, {len(langs)} languages. Most used: {top[0][0] if top else 'none'}.", css, body)
    print(f"stats.svg: {len(repos)} repos, {commits} commits, {stars} stars, langs={[k for k, _ in top]}")


if __name__ == "__main__":
    main()
