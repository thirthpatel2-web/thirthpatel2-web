"""Draws the pictures on this profile: python .github/scripts/artwork.py (standard library only).

The board copies the 12 services, 16 links, weights and failure rules of
https://github.com/thirthpatel2-web/cascade-failure-env (environment/simulator.py).
"""
import base64
from html import escape
from pathlib import Path

from wiring import AMBER, BLUE, GREEN, INK, PLATE, RED, WHITE, WIRING, YELLOW

ROOT = Path(__file__).resolve().parents[2]
PANEL, BOARD, SEAM, SHINE = "#a7c6b4", "#b3d0bf", "#7fa28f", "#c9e0d2"


def fonts(*names):
    files = {"Archivo": "archivo.woff", "B612": "b612.woff"}
    return "".join(f'@font-face{{font-family:{n};font-display:swap;src:url(data:font/woff;base64,'
                   f'{base64.b64encode((ROOT / ".github/fonts" / files[n]).read_bytes()).decode()})}}' for n in names)


def write(name, w, h, label, css, body):
    path = ROOT / "assets" / f"{name}.svg"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" role="img" aria-label="{escape(label)}">'
                    f"<style>{css}</style>{body}</svg>\n", "utf-8", newline="\n")


def screw(x, y, turn):
    return (f'<g transform="translate({x} {y}) rotate({turn})"><circle r="6" fill="#dbe8df" stroke="#5f7b6d" stroke-width="1.5"/>'
            f'<path d="M-4,0H4" stroke="#33473d" stroke-width="2"/></g>')


NODES = {  # name, x, y, weight
    "gateway": ("Gateway", 112, 282, 1), "auth": ("Login", 370, 62, .9), "user": ("Users", 370, 172, .8), "search": ("Search", 370, 282, .6),
    "order": ("Orders", 370, 392, .8), "cache": ("Cache", 628, 172, .85), "pay": ("Payments", 628, 282, .95), "stock": ("Stock", 628, 392, .7),
    "queue": ("Queue", 628, 502, .75), "db": ("Main data", 888, 172, 1), "copy": ("Data copy", 888, 392, .7), "notify": ("Alerts", 888, 502, .5)}
W, H = 156, 66
EDGES = [
    ("gateway", "auth", WHITE, "190,262 222,262 222,62 292,62"), ("gateway", "user", WHITE, "190,273 246,273 246,172 292,172"),
    ("gateway", "search", WHITE, "190,284 292,284"), ("gateway", "order", WHITE, "190,300 234,300 234,392 292,392"), ("auth", "user", WHITE, "370,95 370,139"),
    ("order", "pay", WHITE, "448,378 500,378 500,292 550,292"), ("order", "stock", WHITE, "448,391 550,391"), ("order", "queue", YELLOW, "448,404 500,404 500,502 550,502"),
    ("queue", "notify", YELLOW, "706,502 810,502"), ("user", "cache", BLUE, "448,181 550,181"), ("user", "db", BLUE, "448,162 480,162 480,62 888,62 888,139"),
    ("search", "cache", BLUE, "448,273 520,273 520,193 550,193"), ("cache", "db", BLUE, "706,166 810,166"), ("pay", "db", BLUE, "706,282 760,282 760,186 810,186"),
    ("db", "copy", BLUE, "888,205 888,359"), ("stock", "copy", BLUE, "706,392 810,392")]


def spread(start):
    """Which services fail, and at which step, when one is switched off. Same rules as the simulator."""
    state, story, step = {n: "running" for n in NODES}, {start: [(0, "off")]}, 0
    state[start] = "off"
    while True:
        step, new = step + 1, {}
        for a, b, *_ in EDGES:
            if state[a] == "off" and state[b] not in ("off", "failing"):
                new[b] = "failing"
            elif state[a] == "failing" and state[b] == "running":
                new.setdefault(b, "slow")
        if not new:
            return story, state
        for n, s in new.items():
            state[n] = s
            story.setdefault(n, []).append((step, s))


def hero():
    story, final = spread("gateway")
    level = {"running": 1, "slow": .6, "failing": .3, "off": 0}
    health = round(100 * sum(level[final[n]] * NODES[n][3] for n in NODES) / sum(n[3] for n in NODES.values()))
    total, fail_at, gap = 14.0, 4.0, .7
    css, body = [fonts("Archivo", "B612")], []
    css.append("text{font-family:B612,'Segoe UI',sans-serif}.d{font-family:Archivo,'Arial Black',sans-serif}"
               "@keyframes flow{to{stroke-dashoffset:-26}}.flow{animation:flow 1.2s linear infinite}")
    look = {"off": (INK, "#cfe3d7", "#2b3b33"), "failing": (RED, "#fff", "#ff8a75"), "slow": (AMBER, INK, "#ffdf8f")}
    window = {}

    def show(key, start, end):  # visible only between start and end, then the loop repeats
        if (start, end) not in window:
            window[start, end] = f"w{len(window)}"
            a, b = 100 * start / total, 100 * end / total
            css.append(f"@keyframes {window[start, end]}{{0%,{a:.2f}%{{opacity:0}}{a + .01:.2f}%,{b:.2f}%{{opacity:1}}{b + .01:.2f}%,100%{{opacity:0}}}}")
        css.append(f".{key}{{opacity:0;animation:{window[start, end]} {total}s linear infinite}}")

    fixed_at = {n: 8.6 + i * .42 for i, n in enumerate(sorted(story, key=lambda n: (level[final[n]], list(NODES).index(n))))}
    for i, (a, b, colour, pts) in enumerate(EDGES):
        d = "M" + "L".join(pts.split())
        body.append(f'<path d="{d}" stroke="{INK}" stroke-width="12" opacity=".26"/><path d="{d}" stroke="{colour}" stroke-width="9"/>'
                    f'<path class="flow" d="{d}" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-dasharray="1 25"/>')
        bad = next(((t, s) for t, s in reversed(story.get(a, [])) if s in ("off", "failing")), None)
        if bad:
            show(f"e{i}", fail_at + bad[0] * gap, fixed_at[a])
            body.append(f'<g class="e{i}"><path d="{d}" stroke="{BOARD}" stroke-width="9"/><path d="{d}" stroke="{"#53645b" if bad[1] == "off" else RED}" stroke-width="9" stroke-dasharray="15 9"/></g>')

    def node(name, x, y, fill, ink, light, word):
        x, y = x - W / 2, y - H / 2
        return (f'<rect x="{x}" y="{y}" width="{W}" height="{H}" rx="5" fill="{fill}" stroke="{INK}" stroke-width="2.5"/>'
                f'<circle cx="{x + 25}" cy="{y + H / 2}" r="10.5" fill="{light}" stroke="{INK}" stroke-width="2.5"/><circle cx="{x + 21.5}" cy="{y + H / 2 - 4}" r="2.8" fill="#fff" opacity=".9"/>'
                f'<text class="d" x="{x + 45}" y="{y + 31}" font-size="17.5" letter-spacing="-.4" fill="{ink}">{name}</text><text x="{x + 45}" y="{y + 51}" font-size="16" fill="{ink}">{word}</text>')

    for n, (name, x, y, _) in NODES.items():
        body.append(f'<rect x="{x - W / 2}" y="{y - H / 2 + 5}" width="{W}" height="{H}" rx="5" fill="{INK}" opacity=".4"/>' + node(name, x, y, PLATE, INK, GREEN, "running"))
        for j, (t, s) in enumerate(story.get(n, [])):
            later = story[n][j + 1:]
            show(f"{n}{j}", fail_at + t * gap, fail_at + later[0][0] * gap if later else fixed_at[n])
            body.append(f'<g class="{n}{j}">' + node(name, x, y, *look[s], s) + "</g>")
    end = max(fixed_at.values())
    lines = [("ok1", 0, fail_at, "100%", "All 12 services are running."), ("bad1", fail_at, fail_at + 2.2, "", "Gateway is off. The failure is spreading."),
             ("bad2", fail_at + 2.2, 8.6, f"{health}%", f"One service went off. {len(story) - 1} others are failing or slow."),
             ("fix", 8.6, end, "", "Repairing, worst first."), ("ok2", end, total, "100%", "All 12 services are running.")]
    desk = [f'<rect x="34" y="570" width="932" height="66" rx="6" fill="#10201a"/>']
    for key, a, b, big, text in lines:
        show(key, a, b)
        desk.append(f'<g class="{key}" fill="#d9f2e2"><text class="d" x="58" y="614" font-size="31">{big}</text><text x="{172 if big else 58}" y="611" font-size="21">{text}</text></g>')
    css.append("@media (prefers-reduced-motion:reduce){*{animation:none!important}.ok1{opacity:1}}")
    top = 178
    svg = (f'<rect x="1.5" y="1.5" width="997" height="841" rx="12" fill="{PANEL}" stroke="{SEAM}" stroke-width="3"/>'
           f'<text class="d" x="30" y="122" font-size="112" letter-spacing="-5" fill="{INK}">Thirth Patel</text>'
           f'<text x="752" y="86" font-size="22" fill="{INK}">AI and full-stack</text><text x="752" y="116" font-size="22" fill="{INK}">developer, Bengaluru</text>'
           f'<g transform="translate(0 {top})"><rect x="16" y="6" width="968" height="646" rx="9" fill="{BOARD}" stroke="{SEAM}" stroke-width="2.5"/><path d="M24,9H976" stroke="{SHINE}" stroke-width="2.5"/>'
           + screw(31, 21, 20) + screw(969, 21, 75) + screw(31, 554, 130) + screw(969, 554, -15) + "".join(body) + "".join(desk) + "</g>")
    write("hero", 1000, 844, "Thirth Patel. A control panel of 12 connected services. The gateway goes off, "
          f"{len(story) - 1} other services fail or slow down, and then all of them are repaired.", "".join(css), svg)
    print(f"hero: {len(story)} of {len(NODES)} affected, health {health}%")


CARDS = [
    ("agent-launch-check", "agent-launch-check", ["Chats with a bot like a customer,", "then checks what it really saved."]),
    ("Civiclens", "CivicLens", ["Departments share verified records", "after the citizen agrees once."]),
    ("cascade-failure-env", "Cascade Failure Env", ["One of 12 services goes down and", "others follow. Can an AI fix it?"]),
    ("niyantra", "niyantra", ["Limits, approvals and a stop button", "between an AI agent and its tools."]),
    ("booking-demo", "Booking demo", ["Two people want one slot. One gets", "it, the other gets new times."]),
    ("lineage", "Lineage", ["Finds who designed a handmade", "item and pays them a share."]),
]


def cards():
    css = fonts("Archivo", "B612") + "@keyframes go{to{stroke-dashoffset:-14}}.go{opacity:1;animation:go 1s linear infinite}@media (prefers-reduced-motion:reduce){.go{animation:none}}"
    for repo, title, text in CARDS:
        body = (f'<rect x="1.5" y="1.5" width="417" height="237" rx="9" fill="{BOARD}" stroke="{SEAM}" stroke-width="3"/>' + screw(16, 16, 25) + screw(404, 16, -40)
                + f'<g transform="translate(28 26) scale(1.42)">{WIRING[repo]}</g>'
                f'<text x="28" y="160" font-family="Archivo,Arial Black,sans-serif" font-size="27" letter-spacing="-.5" fill="{INK}">{escape(title)}</text>'
                + "".join(f'<text x="28" y="{190 + i * 25}" font-family="B612,Segoe UI,sans-serif" font-size="19" fill="{INK}">{escape(t)}</text>' for i, t in enumerate(text)))
        write(f"cards/{repo.lower()}", 420, 240, f"{title}. {' '.join(text)}", css, body)


if __name__ == "__main__":
    hero()
    cards()
