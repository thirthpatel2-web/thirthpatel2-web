"""Small wiring diagrams, one for each project. Used by artwork.py here and on the portfolio site."""
WHITE, BLUE, YELLOW, RED, INK, PLATE, AMBER, GREEN = "#f4fbf6", "#1c4f7c", "#e0b21a", "#b92716", "#14211c", "#eef5f0", "#f2a413", "#3aa869"


def wire(points, colour=WHITE, cut=False):
    p = points.split()
    d = "M" + "L".join(p)
    dash = ' stroke-dasharray="7 5"' if cut else ""
    flow = "" if cut else f'<path class="go" d="{d}" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-dasharray="1 13" opacity="0"/>'
    return (f'<path d="{d}" stroke="{INK}" stroke-width="7" opacity=".28"/><path d="{d}" stroke="{colour}" stroke-width="5"{dash}/>' + flow)


def plate(x, y, w=26, h=18, fill=PLATE):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2.5" fill="{fill}" stroke="{INK}" stroke-width="2"/>'


def lamp(x, y, colour=GREEN, r=5.5):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{colour}" stroke="{INK}" stroke-width="2"/>'
            f'<circle cx="{x - r * .3:.1f}" cy="{y - r * .35:.1f}" r="{r * .28:.1f}" fill="#fff"/>')


def text_line(x, y, w, colour=INK):
    return f'<path d="M{x},{y}h{w}" stroke="{colour}" stroke-width="2.6"/>'


def slab(x, y, w, h, colour):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{colour}" stroke="{INK}" stroke-width="2"/>'


# Each drawing is 132 x 64.
WIRING = {
    # one agent, three tools: two calls pass the gate, one is stopped
    "niyantra": wire("30,32 58,32") + wire("66,26 84,26 84,11 104,11") + wire("66,32 104,32") + wire("66,38 84,38 84,53 104,53", RED, True)
        + plate(4, 21, 28, 22) + lamp(18, 32) + slab(57, 5, 9, 54, INK) + lamp(61.5, 32, AMBER, 4.5) + plate(102, 2) + plate(102, 23) + plate(102, 44, fill="#9db3a6"),
    # a hidden line inside an alert reaches the plant switch
    "ot-soc-injection": wire("42,45 66,45 66,32 90,32", RED, True) + plate(4, 8, 40, 48) + text_line(11, 19, 25) + text_line(11, 28, 18) + text_line(11, 37, 22)
        + text_line(11, 46, 26, RED) + lamp(66, 32, AMBER, 9) + plate(90, 14, 36, 36) + slab(104, 20, 8, 24, INK) + slab(101, 32, 14, 8, RED),
    # beliefs climb towards the hidden answer key, deal after deal
    "counterparty": wire("6,10 126,10", BLUE) + wire("8,54 30,54 30,42 54,42 54,30 78,30 78,20 102,20 102,14 124,14", YELLOW)
        + lamp(30, 48, RED, 4.5) + lamp(54, 36, AMBER, 4.5) + lamp(78, 25, AMBER, 4.5) + lamp(102, 17, GREEN, 4.5),
    # two people, one slot: one gets it, the other is sent to a new time
    "booking-demo": wire("16,16 98,16") + wire("16,48 62,48 62,27 74,27", RED, True) + wire("62,48 98,48", YELLOW)
        + lamp(13, 16, GREEN, 8) + lamp(13, 48, AMBER, 8) + plate(96, 5, 30, 22) + plate(96, 37, 30, 22) + lamp(111, 16) + lamp(111, 48),
    # one payment splits up the chain of designers
    "lineage": wire("30,32 58,32", YELLOW) + wire("74,32 88,32 88,13 102,13", YELLOW) + wire("88,32 88,51 102,51", YELLOW)
        + plate(4, 18, 28, 28) + '<path d="M11,32l7,-8l7,8l-7,8z" fill="#b92716"/>' + lamp(66, 32, AMBER, 10) + lamp(110, 13, WHITE, 9) + lamp(110, 51, WHITE, 9),
    # a map with one danger spot spreading outwards
    "disaster-intel": '<rect x="4" y="4" width="124" height="56" rx="3" fill="#1c4f7c" stroke="#14211c" stroke-width="2"/><path d="M4,42L34,34L52,46L88,22L128,30M44,4L52,46L60,60" stroke="#8fb3cf" stroke-width="2"/>'
        '<circle cx="86" cy="26" r="17" fill="#f2a413" opacity=".35"/><circle cx="86" cy="26" r="11" fill="#f2a413" opacity=".6"/>' + lamp(86, 26, RED) + lamp(32, 20) + lamp(28, 48) + lamp(116, 46),
    # a needle climbing into the red
    "disastershield-ai": '<path d="M26,56A40,40 0 0 1 106,56" stroke="#14211c" stroke-width="17"/><path d="M26,56A40,40 0 0 1 46,21.4" stroke="#3aa869" stroke-width="13"/>'
        '<path d="M46,21.4A40,40 0 0 1 86,21.4" stroke="#f2a413" stroke-width="13"/><path d="M86,21.4A40,40 0 0 1 106,56" stroke="#b92716" stroke-width="13"/><path class="needle" d="M66,56L93,29" stroke="#14211c" stroke-width="5"/>' + lamp(66, 56, PLATE, 6.5),
    # the check comes first; a crisis goes to a help screen and never reaches the AI
    "EthicaMind": wire("26,44 98,44") + wire("60,44 60,14 98,14", RED) + plate(4, 34, 26, 20) + lamp(60, 44, AMBER, 9) + plate(98, 4, 28, 20, RED)
        + '<path d="M112,8v12M106,14h12" stroke="#fff" stroke-width="4"/>' + plate(98, 34, 28, 20) + lamp(112, 44),
    # five hiring stages
    "job-listing-portal": wire("10,32 122,32") + "".join(lamp(14 + i * 26, 32, c, 8) for i, c in enumerate([GREEN, GREEN, GREEN, AMBER, PLATE])),
    # one question, five separate stores, only two are searched
    "federated-ann-rag": wire("30,32 58,32 58,20 98,20", BLUE) + wire("58,32 58,44 98,44", BLUE) + lamp(17, 32, AMBER, 11)
        + "".join(plate(96, 1 + i * 12.6, 32, 11, "#9db3a6" if i in (0, 2, 4) else PLATE) for i in range(5)),
    # the same picture three ways
    "kvasir-yolo-colour": "".join(plate(4 + i * 43, 11, 38, 42, f) + f'<circle cx="{23 + i * 43}" cy="32" r="9" fill="{c}"/><rect x="{11 + i * 43}" y="20" width="24" height="24" stroke="{INK}" stroke-width="2.2" stroke-dasharray="4 3"/>'
        for i, (f, c) in enumerate([("#e9b7a4", "#c4634c"), ("#9cc6bd", "#2f766f"), ("#f4d9cc", "#8d2c1b")])),
    # a device and its software copy, compared all the time
    "SentinelTwin": wire("40,24 92,24", BLUE) + wire("40,42 92,42", BLUE) + plate(6, 10, 38, 44) + plate(88, 10, 38, 44, "#cfe3d7") + lamp(25, 24, RED, 7) + lamp(107, 24, GREEN, 7)
        + text_line(15, 43, 20) + text_line(97, 43, 20),
    # a road with one marked hole
    "Road_scan_AI-": '<path d="M46,4H86L128,60H4Z" fill="#3b4a43" stroke="#14211c" stroke-width="2"/><path d="M66,8v9M66,24v11M66,43v15" stroke="#f4fbf6" stroke-width="3.5"/><ellipse cx="91" cy="41" rx="11" ry="5.5" fill="#14211c"/>'
        '<rect x="75" y="31" width="32" height="20" stroke="#f2a413" stroke-width="3"/>',
    # one resume scored against many roles
    "AI-Resume_Analyser": plate(4, 10, 30, 44) + text_line(10, 20, 18) + text_line(10, 28, 13) + text_line(10, 36, 18) + text_line(10, 44, 10)
        + "".join(slab(46, 5 + i * 11.4, w, 7.5, c) for i, (w, c) in enumerate([(38, WHITE), (54, WHITE), (80, AMBER), (30, WHITE), (46, WHITE)])),
    # many tracks, one lights up
    "Skillsense": wire("20,32 50,32 50,10 118,10") + wire("50,32 50,54 118,54") + wire("20,32 118,32", YELLOW) + lamp(17, 32, AMBER, 10) + lamp(118, 10, PLATE, 6) + lamp(118, 32, GREEN, 8) + lamp(118, 54, PLATE, 6),
    # departments share through one consent switch
    "Civiclens": wire("28,12 66,12 66,32") + wire("28,52 66,52 66,32") + wire("66,32 100,32", BLUE) + plate(4, 3) + plate(4, 43) + lamp(66, 32, AMBER, 11) + plate(98, 18, 28, 28) + lamp(112, 32, GREEN, 7),
    # one service goes dark and the next ones follow
    "cascade-failure-env": wire("28,32 46,32 46,12 58,12", "#53645b", True) + wire("46,32 46,52 58,52", "#53645b", True) + wire("80,12 102,12", RED, True) + wire("80,52 102,52", RED, True)
        + plate(4, 22, 28, 20, INK) + plate(56, 3, 26, 18, RED) + plate(56, 43, 26, 18, RED) + plate(102, 3, 26, 18, AMBER) + plate(102, 43, 26, 18, AMBER),
    # what the bot said, and what it saved
    "agent-launch-check": wire("50,22 82,22 82,42 88,42", RED, True) + '<path d="M4,6h46a3,3 0 0 1 3,3v24a3,3 0 0 1 -3,3h-32l-9,9v-9h-5a3,3 0 0 1 -3,-3v-24a3,3 0 0 1 3,-3z" transform="translate(2,0)" fill="#eef5f0" stroke="#14211c" stroke-width="2"/>'
        '<path d="M18,21l7,7l14,-15" stroke="#3aa869" stroke-width="5"/>' + plate(86, 12, 40, 44) + text_line(93, 22, 26) + text_line(93, 32, 26) + slab(90, 39, 32, 10, AMBER),
}


def svg(name, css="wiring"):
    return f'<svg class="{css}" viewBox="0 0 132 64" fill="none" aria-hidden="true">{WIRING[name]}</svg>'
