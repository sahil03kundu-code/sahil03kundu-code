"""Builds the hand-made SVGs in assets/ (header, dividers, project cards).

Same palette and tile pattern as the LinkedIn banner and the portfolio site,
so the three always look like one person. Run: python scripts/build_assets.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

BG = "#13112a"
PANEL = "#1b1838"
LINE = "#2e2a57"
INK = "#f5f3ff"
MUTED = "#b3aed6"
Y, B, L, R, G = "#ffc53d", "#2f5bff", "#9b7bff", "#ff5a36", "#22c993"
FONT = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"

# The mosaic from the LinkedIn banner: (col, row, w, h, colour), 1 unit = one tile.
MOSAIC = [
    (0, 0, 2, 2, Y), (1, 0, 1, 1, R), (2, 0, 1, 1, L), (3, 0, 1, 1, B), (4, 0, 1, 1, Y),
    (5, 0, 2, 2, R), (1, 1, 1, 1, L), (2, 1, 1, 1, L), (3, 1, 1, 1, R), (4, 1, 2, 2, R),
    (0, 2, 1, 1, Y), (1, 2, 1, 1, B), (2, 2, 1, 1, R), (3, 2, 2, 2, B), (5, 2, 1, 1, Y),
    (0, 3, 1, 1, L), (1, 3, 1, 1, B), (2, 3, 2, 2, Y), (4, 3, 1, 1, L), (5, 3, 1, 1, B),
    (0, 4, 1, 1, Y), (1, 4, 1, 1, Y), (3, 4, 1, 1, B), (4, 4, 1, 1, B), (5, 4, 1, 1, B),
]


def svg(w, h, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>{body}</svg>\n'
    )


def mosaic(x0, y0, unit, gap, animate=True):
    out = []
    for i, (c, r, w, h, col) in enumerate(MOSAIC):
        x = x0 + c * unit
        y = y0 + r * unit
        rw = w * unit - gap
        rh = h * unit - gap
        anim = ""
        if animate:
            d = 0.04 * i
            anim = (
                f'<animate attributeName="opacity" from="0" to="1" begin="{d:.2f}s" dur="0.4s" fill="freeze"/>'
            )
        op = ' opacity="0"' if animate else ""
        out.append(f'<rect x="{x}" y="{y}" width="{rw}" height="{rh}" rx="{unit * 0.18:.0f}" fill="{col}"{op}>{anim}</rect>')
    return "".join(out)


def pill(x, y, text, fill, ink, size=18):
    w = int(len(text) * size * 0.62 + size * 1.6)
    h = int(size * 2)
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h // 2}" fill="{fill}"/>'
        f'<text x="{x + w / 2}" y="{y + h * 0.66}" text-anchor="middle" font-family="{FONT}" '
        f'font-size="{size}" font-weight="800" fill="{ink}">{escape(text)}</text>'
    ), w


def header():
    W, H = 1200, 320
    body = [f'<rect width="{W}" height="{H}" rx="22" fill="{BG}"/>']
    body.append(mosaic(40, 30, 54, 8, animate=False))
    tx = 444
    body.append(
        f'<text x="{tx}" y="118" font-family="{FONT}" font-size="54" font-weight="900" fill="{INK}">'
        "Design it. Code it.</text>"
        f'<text x="{tx}" y="186" font-family="{FONT}" font-size="54" font-weight="900" fill="{Y}">'
        "Teach it to think.</text>"
    )
    x = tx
    for text, fill, ink in [("Design", Y, BG), ("Code", B, INK), ("AI", L, BG), ("Business", R, BG)]:
        p, w = pill(x, 214, text, fill, ink)
        body.append(p)
        x += w + 12
    body.append(
        f'<text x="{tx}" y="290" font-family="{FONT}" font-size="21" fill="{MUTED}">'
        "Sahil Kundu  ·  Web designer building my own company  ·  Kolkata</text>"
    )
    (OUT / "header.svg").write_text(svg(W, H, "".join(body), "Sahil Kundu: Design it. Code it. Teach it to think."))


def divider(name, colours):
    W, H = 1200, 26
    n = len(colours)
    body = []
    for i, col in enumerate(colours):
        body.append(f'<rect x="{i * 30}" y="3" width="22" height="20" rx="5" fill="{col}"/>')
    (OUT / f"divider-{name}.svg").write_text(svg(W, H, "".join(body), "divider"))


def section(name, label, colour):
    """A section title: one coloured tile plus the heading, same pattern as the banner."""
    W, H = 600, 56
    body = (
        f'<rect x="2" y="10" width="36" height="36" rx="8" fill="{colour}"/>'
        f'<rect x="44" y="10" width="14" height="36" rx="5" fill="{colour}" opacity="0.45"/>'
        f'<text x="74" y="40" font-family="{FONT}" font-size="28" font-weight="900" fill="{colour}">{escape(label)}</text>'
    )
    (OUT / f"title-{name}.svg").write_text(svg(W, H, body, label))


def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines


def card(slug, title, line, tags, colour, ink_on_colour):
    W, H = 580, 230
    body = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>']
    # corner tiles, the repeating pattern
    body.append(f'<rect x="{W - 86}" y="22" width="30" height="30" rx="7" fill="{colour}"/>')
    body.append(f'<rect x="{W - 50}" y="22" width="30" height="30" rx="7" fill="{colour}" opacity="0.55"/>')
    body.append(f'<rect x="{W - 50}" y="58" width="30" height="30" rx="7" fill="{colour}" opacity="0.25"/>')
    body.append(f'<rect x="24" y="26" width="8" height="34" rx="4" fill="{colour}"/>')
    body.append(
        f'<text x="44" y="53" font-family="{FONT}" font-size="27" font-weight="900" fill="{INK}">{escape(title)}</text>'
    )
    for i, ln in enumerate(wrap(line, 44)[:3]):
        body.append(
            f'<text x="24" y="{100 + i * 27}" font-family="{FONT}" font-size="19" fill="{MUTED}">{escape(ln)}</text>'
        )
    x = 24
    for t in tags:
        p, w = pill(x, 176, t, colour, ink_on_colour, size=14)
        body.append(p)
        x += w + 8
    (OUT / f"card-{slug}.svg").write_text(svg(W, H, "".join(body), f"{title}: {line}"))


if __name__ == "__main__":
    header()
    divider("a", [Y, R, L, B, Y, R, B, L, Y, G])
    section("about", "Hi, I'm Sahil", Y)
    section("work", "Things I've built", B)
    section("now", "Building right now", L)
    section("all", "Every public project", R)
    section("tools", "What I work with", G)
    section("activity", "How I show up", Y)
    cards = [
        ("aurakinetix", "AuraKinetix",
         "Event-camera perception that notices when its own estimate is confidently wrong, then corrects it and recovers.",
         ["PyTorch", "Control", "Research"], L, BG),
        ("agency-autopilot", "Agency Autopilot",
         "A free multi-agent system that runs the daily work of a small web agency: content, posting, leads, proposals.",
         ["Agents", "Actions", "₹0 / month"], Y, BG),
        ("echoofme", "EchoOfMe",
         "Record family stories once, then keep talking with them. An installable web app and a signed Android build.",
         ["PWA", "Android", "Memory"], R, BG),
        ("phishing-detector", "PhishGuard AI",
         "A forensic lab for suspicious links: entropy, punycode tricks, WHOIS age, live screenshot evidence, AI analyst.",
         ["Security", "CrewAI", "Streamlit"], B, INK),
        ("bharat-health", "Bharat Health Layer",
         "Design and requirements for AI triage that keeps watching rural patients between visits, not only at the clinic.",
         ["HealthTech", "System design"], G, BG),
        ("hybrid-energy", "Hybrid Energy AI",
         "Solar, wind and water power in one live dashboard, with digital-twin style alerts and optimisation tips.",
         ["Energy", "Dashboard", "Python"], Y, BG),
    ]
    for c in cards:
        card(*c)
