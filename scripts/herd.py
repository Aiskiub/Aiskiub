"""Cattle AI section: an ice tray where each cell is an agent.  Run: python3 scripts/herd.py"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "images"
BG, TRAY, CELL, DARK = "#06141f", "#12334a", "#0a2133", "#06141f"
HIDE, PATCH, MUZZLE, HORN, SNOW, ICE, MUTED = "#e6f4fa", "#3a6583", "#b7cfdd", "#8fc4d8", "#e8fbff", "#7fe3f7", "#86aec2"
FONT = "ui-rounded,'SF Pro Rounded',-apple-system,Segoe UI,sans-serif"


# --- pixel art on a 34x32 grid, 4px per pixel ---
PX, GW, GH = 4, 34, 32
LINE, HIDE2, GOLD, GOLD2 = "#02080d", "#c3dbe8", "#f2c14e", "#b9842c"


def ell(cx, cy, rx, ry):
    return {(x, y) for x in range(GW) for y in range(GH) if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1}


def box(x, y, w, h):
    return {(i, j) for i in range(x, x + w) for j in range(y, y + h)}


def paint(g, cells, colour, line=True):
    if line:
        for x, y in cells:
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n not in cells:
                    g[n] = LINE
    for c in cells:
        g[c] = colour


def pixels(g):
    paths = {}
    for (x, y), c in g.items():
        paths.setdefault(c, []).append(f"M{x * PX} {y * PX}h{PX}v{PX}h-{PX}z")
    return ('<g shape-rendering="crispEdges">' + "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in paths.items()) + "</g>")


def mirror(cells):
    return cells | {(33 - x, y) for x, y in cells}


def accessory(g, kind):
    if kind == "headphones":
        band = (ell(16.5, 12, 11, 10) - ell(16.5, 12, 9, 8)) & box(0, 0, 34, 10)
        paint(g, band, "#2c4a62")
        paint(g, mirror(box(5, 10, 3, 7)), "#ff8a6b")
    elif kind == "hardhat":
        paint(g, ell(16.5, 9, 8.5, 6) & box(0, 0, 34, 9), GOLD)
        paint(g, box(6, 9, 22, 2), GOLD)
        paint(g, box(15, 3, 4, 6), GOLD2, line=False)
    elif kind == "cap":
        paint(g, ell(16.5, 9, 8.2, 5.6) & box(0, 0, 34, 9), "#e4604e")
        paint(g, box(16, 8, 14, 2), "#a93f35")
        paint(g, box(15, 3, 3, 1), SNOW, line=False)
    elif kind == "cowboy":
        paint(g, box(10, 2, 14, 7) - {(16, 2), (17, 2)}, "#a8713f")
        paint(g, box(10, 7, 14, 2), "#5d3a22", line=False)
        paint(g, box(3, 9, 28, 2) | mirror(box(3, 8, 2, 1)), "#a8713f")
    elif kind == "beanie":
        paint(g, ell(16.5, 9, 8.2, 6.5) & box(0, 0, 34, 8), "#5fae8c")
        paint(g, box(8, 7, 18, 3), "#3f7d66")
        paint(g, ell(16.5, 2, 2.3, 2), SNOW)
    elif kind == "nightcap":
        tip = box(15, 3, 6, 2) | box(18, 2, 6, 2) | box(22, 3, 5, 2) | box(25, 5, 3, 3)
        paint(g, (ell(16, 9, 8, 5) & box(0, 0, 34, 9)) | tip, "#6f79c9")
        paint(g, box(8, 8, 17, 2), SNOW)
        paint(g, ell(26.5, 9, 2.2, 2.2), SNOW)
    elif kind == "glasses":
        for x in (9, 19):
            paint(g, box(x, 11, 6, 6) - box(x + 1, 12, 4, 4), GOLD, line=False)
        paint(g, box(15, 13, 4, 1), GOLD, line=False)
    elif kind == "crown":
        paint(g, box(11, 6, 12, 4) | {(x, y) for x in (11, 12, 16, 17, 21, 22) for y in (3, 4, 5)}, GOLD)
        paint(g, box(16, 7, 2, 2), "#e4604e", line=False)


def cow(state, flip, hat):
    g = {}
    body = ell(16.5, 31, 11.5, 8)
    paint(g, body, HIDE)
    paint(g, ell(24 if flip else 9, 29, 4.5, 3.5) & body, PATCH, line=False)
    paint(g, mirror(ell(4.5, 12.5, 4.2, 2.4)), PATCH)
    paint(g, mirror(box(3, 12, 4, 1)), MUZZLE, line=False)
    paint(g, mirror(box(9, 5, 3, 2) | box(8, 3, 2, 3) | box(8, 2, 1, 1)), HORN)
    head = ell(16.5, 13, 9, 8.5) | box(10, 13, 14, 8)
    paint(g, head, HIDE)
    paint(g, ell(22 if flip else 11, 10, 4.8, 5.5) & head, PATCH, line=False)
    paint(g, box(15, 5, 4, 1), HIDE2, line=False)
    muzzle = ell(16.5, 21, 8.5, 5)
    paint(g, muzzle, MUZZLE)
    paint(g, mirror(box(12, 20, 2, 3)), PATCH, line=False)
    paint(g, box(14, 24, 6, 1), PATCH, line=False)
    if state == "done":
        paint(g, mirror(box(11, 15, 3, 1) | {(10, 14), (14, 14)}), LINE, line=False)
    else:
        paint(g, mirror(box(11, 12, 2, 4)), LINE, line=False)
    accessory(g, hat)
    return pixels(g)


def bell():
    g = {}
    paint(g, box(9, 26, 16, 1), "#e4604e")
    paint(g, box(14, 27, 6, 3) | box(13, 30, 8, 2), GOLD)
    paint(g, box(16, 32, 2, 1), GOLD2)
    return pixels(g)


def laptop():
    g = {}
    paint(g, box(8, 26, 18, 7), "#5d8099")
    paint(g, box(16, 28, 2, 2), ICE, line=False)
    paint(g, mirror(box(6, 29, 4, 3)), PATCH)
    return pixels(g)


def text(x, y, value, fill, size=15, weight=600):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="middle" fill="{fill}">{value}</text>'


def cell(x, y, w, h, state, i, hat):
    cx = x + w / 2
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="{CELL}" stroke="#1d4a68" stroke-width="3"/>'
    place = f'translate({cx - GW * PX / 2} {y + 10})'
    sprite = cow(state, i % 2, hat)
    if state == "working":
        out += f'<g transform="{place}"><g class="breathe" style="animation-delay:-{i * .7}s">{sprite}{laptop()}</g></g>'
        dots = "".join(f'<rect class="dot" x="{cx + 20 + d * 9}" y="{y + h - 20}" width="5" height="5" fill="{ICE}" style="animation-delay:{d * .25}s"/>' for d in range(3))
        out += text(cx - 16, y + h - 13, "working", MUTED) + dots
    elif state == "done":
        out += f'<g transform="{place}" opacity=".7">{sprite}</g>'
        out += "".join(f'<text class="z" x="{cx + 56 + d * 12}" y="{y + 52 - d * 15}" font-size="{13 + d * 3}" font-weight="700" fill="{SNOW}" style="animation-delay:{d * .9}s">z</text>' for d in range(2))
        out += text(cx, y + h - 13, "done", MUTED)
    else:
        bubble = {}
        paint(bubble, box(0, 0, 7, 10), SNOW)
        paint(bubble, box(0, 10, 2, 2), SNOW, line=False)
        paint(bubble, box(3, 2, 2, 4) | box(3, 7, 2, 2), "#e4604e", line=False)
        lines = "".join(f'<path d="{d}" fill="none" stroke="{GOLD}" stroke-width="4" stroke-linecap="round"/>'
                        for d in (f"M{cx - 44} {y + 116}l-12 -5M{cx - 44} {y + 128}l-12 5", f"M{cx + 44} {y + 116}l12 -5M{cx + 44} {y + 128}l12 5"))
        out += f'<rect class="glow" x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="none" stroke="{GOLD}" stroke-width="4"/>'
        out += f'<g transform="{place}">{sprite}<g class="ring" style="transform-origin:{17 * PX}px {26 * PX}px">{bell()}</g></g>'
        out += f'<g class="need">{lines}<g transform="translate({x + w - 42} {y + 12})"><g class="pop">{pixels(bubble)}</g></g>{text(cx, y + h - 13, "needs you", GOLD, 16, 800)}</g>'
        out += f'<g class="wait">{text(cx, y + h - 13, "waiting", MUTED)}</g>'
    return out


CSS = '''.wait{opacity:0}
@media (prefers-reduced-motion:no-preference){
.breathe{animation:breathe 3.2s steps(1,end) infinite}@keyframes breathe{50%{transform:translateY(4px)}}
.dot{animation:dot 1.2s steps(1,end) infinite}@keyframes dot{0%{opacity:1}50%{opacity:.25}}
.z{animation:z 3s ease-in-out infinite}@keyframes z{0%,100%{opacity:0;transform:translateY(4px)}50%{opacity:1;transform:none}}
.ring{animation:ring 8s ease-in-out infinite}@keyframes ring{0%,30%,62%,100%{transform:none}34%,42%,50%,58%{transform:rotate(16deg)}38%,46%,54%{transform:rotate(-16deg)}}
.need{animation:need 8s steps(1,end) infinite}@keyframes need{0%{opacity:0}32%{opacity:1}94%{opacity:0}}
.wait{animation:wait 8s steps(1,end) infinite}@keyframes wait{0%{opacity:1}32%{opacity:0}94%{opacity:1}}
.glow{animation:need 8s steps(1,end) infinite}
.pop{animation:breathe 1s steps(1,end) infinite}}'''


def build(name, cols, agents, cw=196, ch=178):
    rows = (len(agents) + cols - 1) // cols
    pad, gap = 30, 16
    w, h = pad * 2 + cols * cw + (cols - 1) * gap, pad * 2 + rows * ch + (rows - 1) * gap
    body = (f'<rect width="{w}" height="{h}" rx="16" fill="{BG}"/>'
            f'<rect x="10" y="20" width="{w - 20}" height="{h - 26}" rx="34" fill="#0d2639"/>'
            f'<rect x="10" y="10" width="{w - 20}" height="{h - 28}" rx="34" fill="{TRAY}"/>')
    for i, (state, hat) in enumerate(agents):
        body += cell(pad + (i % cols) * (cw + gap), pad - 6 + (i // cols) * (ch + gap), cw, ch, state, i, hat)
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f'<title>Cattle AI: an ice tray of cows, one per agent. Each one dresses differently. One rings its bell: it needs you.</title>'
        f'<style>text{{font-family:{FONT}}}{CSS}</style>{body}</svg>')


build("herd", 4, [("working", "headphones"), ("working", "hardhat"), ("done", "nightcap"), ("working", "cap"),
                  ("done", "beanie"), ("waiting", "cowboy"), ("working", "glasses"), ("working", "crown")])
build("herd-narrow", 2, [("working", "headphones"), ("done", "nightcap"), ("waiting", "cowboy"), ("working", "hardhat"),
                         ("working", "glasses"), ("done", "beanie")])
