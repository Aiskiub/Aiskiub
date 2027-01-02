"""Cover story: the ice cube, then the phrase is typed, the ice shakes loose, then the name.
Run: python3 scripts/cover.py"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "images"
BG, SNOW, ICE = "#06141f", "#e8fbff", "#7fe3f7"
GAP, AMP, STEP = 14.11, 13.0, 3
FONT = "ui-rounded,'SF Pro Rounded',-apple-system,Segoe UI,sans-serif"


def seg_dist(px, py, a, b):
    ax, ay, bx, by = *a, *b
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy or 1)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


# Letters as strokes on a 1x1 box.
def arc(cx, cy, rx, ry, a0, a1, n=10):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


GLYPHS = {
    "A": [[(0, 1), (.5, 0), (1, 1)], [(.22, .66), (.78, .66)]],
    "I": [[(.5, 0), (.5, 1)]],
    "S": [arc(.5, .25, .48, .25, -25, -270) + arc(.5, .75, .48, .25, -90, 155)],
    "K": [[(0, 0), (0, 1)], [(1, 0), (0, .58)], [(.34, .4), (1, 1)]],
    "U": [[(0, 0), (0, .68)] + arc(.5, .68, .5, .32, 180, 0) + [(1, 0)]],
    "B": [[(0, 0), (0, 1)], [(0, 0), (.55, 0)] + arc(.55, .24, .38, .24, -90, 90) + [(0, .48)],
          [(0, .48), (.6, .48)] + arc(.6, .74, .4, .26, -90, 90) + [(0, 1)]],
}


def word(letters, y, h, cx):
    """Returns the strokes of a centred word as pixel segments."""
    widths = [22 if c == "I" else 74 for c in letters]
    space = 46
    x = cx - (sum(widths) + space * (len(letters) - 1)) / 2
    segs = []
    for c, w in zip(letters, widths):
        for line in GLYPHS[c]:
            pts = [(x + (u * w if c != "I" else w / 2), y + v * h) for u, v in line]
            segs += list(zip(pts, pts[1:]))
        x += w + space
    return segs


def inside(poly, x, y):
    hit = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            hit = not hit
    return hit


def edge_dist(poly, x, y):
    return min(seg_dist(x, y, a, b) for a, b in zip(poly, poly[1:] + poly[:1]))


def cube(cx, top):
    """Front, top and side faces; the gaps between them draw the edges."""
    x0, x1, y0, y1, d = cx - 135, cx + 80, top + 70, top + 300, 62
    front = [(x0 + 22, y0), (x1 - 8, y0), (x1, y0 + 8), (x1, y1 - 22), (x1 - 22, y1), (x0 + 22, y1), (x0, y1 - 22), (x0, y0 + 22)]
    roof = [(x0 + 14, y0 - 10), (x0 + d + 14, y0 - d), (x1 + d - 10, y0 - d), (x1 + 2, y0 - 10)]
    side = [(x1 + 11, y0 + 2), (x1 + d + 4, y0 - d + 12), (x1 + d + 4, y1 - d - 8), (x1 + 11, y1 - 10)]
    faces = [(front, 1.0), (roof, .75), (side, .5)]

    def height(x, y):
        for poly, level in faces:
            if inside(poly, x, y):
                return level
        return 0

    return height, ((x0 + x1) / 2, (y0 + y1) / 2)


PITCH = 14
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

# 14s round: cube 0-45% · letters jump in 46% · rise 56% · slam 61% · second line 62% · name 74% · fade 95%
CSS = """.c,.face,.burst{opacity:0}
@media (prefers-reduced-motion:no-preference){
.c{animation:up 14s cubic-bezier(.3,1.4,.5,1) infinite backwards}
@keyframes up{0%{opacity:0;transform:translateY(9px)}6%,41%{opacity:1;transform:translateY(0px)}44%,100%{opacity:0;transform:translateY(9px)}}
.face{animation:face 14s infinite}@keyframes face{0%,8%{opacity:0}9%,40%{opacity:1}42%,100%{opacity:0}}
.look{animation:look 14s infinite}@keyframes look{0%,13%{transform:translate(0px,0px)}14%,19%{transform:translate(-29px,3px)}21%,25%{transform:translate(29px,-6px)}26.5%,29%{transform:translate(0px,0px)}30.5%,34%{transform:translate(-10px,25px)}36%,100%{transform:translate(0px,0px)}}
.lid{animation:lid 14s infinite}@keyframes lid{0%,8%{transform:scaleY(0)}10%,19%{transform:scaleY(1)}19.5%{transform:scaleY(.08)}20%,27%{transform:scaleY(1)}27.5%{transform:scaleY(.08)}28%,38%{transform:scaleY(1)}40%,100%{transform:scaleY(0)}}
.ch{animation:pop 14s ease-out infinite backwards;transform-box:fill-box;transform-origin:50% 100%}
@keyframes pop{0%,45.9%{opacity:0;transform:translateY(26px) scale(.6)}46%{opacity:1;transform:translateY(26px) scale(.6)}47.2%{transform:translateY(-16px) scale(1.08)}48.4%,100%{opacity:1;transform:translateY(0px) scale(1)}}
.phrase{animation:fade 14s infinite}@keyframes fade{0%,45%{opacity:0}46%,95%{opacity:1}98%,100%{opacity:0}}
.lift{animation:lift 14s infinite}@keyframes lift{0%,54%{transform:translateY(var(--d));animation-timing-function:cubic-bezier(.2,.7,.3,1)}58%{transform:translateY(var(--up));animation-timing-function:cubic-bezier(.7,0,1,.6)}61%,100%{transform:translateY(0px)}}
.second{animation:second 14s linear infinite;transform-box:fill-box;transform-origin:50% 50%}@keyframes second{0%,60.9%{opacity:0;transform:translate(0px,-14px) scale(.5)}61%{opacity:1;transform:translate(0px,-14px) scale(.5)}62%{transform:translate(-14px,8px) scale(1.12)}63%{transform:translate(12px,-6px) scale(1)}64%{transform:translate(-10px,3px)}65%{transform:translate(8px,-2px)}66%{transform:translate(-5px,1px)}67%{transform:translate(3px,0px)}68%,100%{opacity:1;transform:translate(0px,0px) scale(1)}}
.burst{animation:burst 14s cubic-bezier(.2,.6,.6,1) infinite}@keyframes burst{0%,60.9%{opacity:0;transform:translate(0px,0px) rotate(0deg)}61%{opacity:1}66%{opacity:1;transform:translate(var(--x),var(--y)) rotate(90deg)}72%,100%{opacity:0;transform:translate(var(--x),var(--z)) rotate(180deg)}}
.who{animation:who 14s ease-out infinite}@keyframes who{0%,73%{opacity:0;transform:translateY(16px)}78%,100%{opacity:1;transform:translateY(0px)}}}"""


def build(name, w, h, size, y1, y2, y3):
    """y1, y2: baselines of the two phrase lines; y3: baseline of the name."""
    cx = w / 2
    ice, (fx, fy) = cube(cx - 4, h / 2 - 154)
    left, top = (w % PITCH) / 2, (h % PITCH) / 2

    tiles = ""
    for row in range(h // PITCH):
        for col in range(w // PITCH):
            x, y = col * PITCH + left, row * PITCH + top
            v = ice(x + PITCH / 2, y + PITCH / 2)
            if v > .2:
                shade = "" if v > .85 else "2" if v > .6 else "3"
                delay = math.hypot(x - fx, y - fy) * .0022
                tiles += f'<g class="c" style="animation-delay:{delay:.2f}s"><use href="#t{shade}" x="{x:g}" y="{y:g}"/></g>'

    def tile(i, top_c, mid, low, edge):
        return (f'<g id="t{i}" shape-rendering="crispEdges"><rect x="0" y="4" width="13" height="13" fill="#0b4a6b"/>'
                f'<rect width="13" height="13" fill="{edge}"/><rect x="2" y="2" width="9" height="9" fill="{mid}"/>'
                f'<rect x="2" y="2" width="9" height="3" fill="{top_c}"/><rect x="2" y="2" width="3" height="9" fill="{top_c}"/>'
                f'<rect x="8" y="5" width="3" height="6" fill="{low}"/></g>')

    defs = (tile("", SNOW, "#b8ecf8", "#6cbfdc", ICE) + tile("2", "#a9dbe8", "#6fb8d0", "#4a93ae", "#4fa6c4")
            + tile("3", "#6f9fb3", "#42708a", "#2f566e", "#33627c")
            + f'<radialGradient id="bg" gradientUnits="userSpaceOnUse" cx="{cx:g}" cy="{h / 2:g}" r="{max(w, h) * .65:g}">'
              f'<stop stop-color="#0d2c44"/><stop offset="1" stop-color="{BG}"/></radialGradient>')

    ey = fy - 4
    eyes = "".join(f'<ellipse cx="{fx + s * 50:.1f}" cy="{ey:.1f}" rx="18" ry="26" fill="{BG}"/>' for s in (-1, 1))
    face = f'<g class="face"><g class="look"><g class="lid" style="transform-origin:0 {ey:.1f}px">{eyes}</g></g></g>'

    # Helvetica/Arial bold advance widths, so each letter can jump on its own
    adv = dict(zip("Col heandc.", (722, 611, 278, 278, 611, 556, 556, 611, 611, 556, 278)))
    first, second = "Cool head.", "Clean code."

    def letters(value, y, fill, cls="", step=0):
        x = cx - sum(adv[c] for c in value) * size / 2000
        out = ""
        for i, c in enumerate(value):
            if c != " ":
                extra = f' class="{cls}" style="animation-delay:{i * step:.2f}s"' if cls else ""
                out += (f'<text x="{x + adv[c] * size / 2000:.1f}" y="{y}" text-anchor="middle" font-size="{size}" font-weight="700" '
                        f'fill="{fill}" font-family="Helvetica,Arial,sans-serif"><tspan>{c}</tspan></text>') if not cls else (
                        f'<g{extra}><text x="{x + adv[c] * size / 2000:.1f}" y="{y}" text-anchor="middle" font-size="{size}" '
                        f'font-weight="700" fill="{fill}" style="font-family:Helvetica,Arial,sans-serif">{c}</text></g>')
            x += adv[c] * size / 1000
        return out

    # little cubes that jump out when the second line is knocked loose
    burst = "".join(
        f'<g transform="translate({cx + dx:g} {y2 - size * .35:g})"><g class="burst" style="--x:{vx}px;--y:{vy}px;--z:{vy + 150}px">'
        f'<use href="#t" x="-7" y="-7"/></g></g>'
        for dx, vx, vy in [(-200, -90, -70), (-140, -60, -120), (-60, -30, -95), (10, 20, -135), (80, 45, -90), (150, 60, -125), (205, 95, -60), (-220, -110, 20), (220, 110, 10)])
    phrase = (f'<g class="phrase"><g class="lift" style="--d:0px;--up:-90px">'
              f'{letters(first, y1, SNOW, "ch", .045)}</g>'
              f'<g class="second">{letters(second, y2, ICE)}</g>{burst}'
              f'<g class="who" text-anchor="middle"><text x="{cx:g}" y="{y3}" font-size="34" font-weight="700" fill="{SNOW}">Daniel López</text>'
              f'<text x="{cx:g}" y="{y3 + 36}" font-size="24" font-weight="500" fill="#9cc4d6">Full stack developer</text></g></g>')

    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f'<title>Cool head. Clean code. Daniel López, full stack developer</title><style>.who text{{font-family:{FONT}}}{CSS}</style>'
        f'<defs>{defs}</defs><clipPath id="clip"><rect width="{w}" height="{h}" rx="16"/></clipPath>'
        f'<g clip-path="url(#clip)"><rect width="{w}" height="{h}" fill="url(#bg)"/>{tiles}{face}{phrase}</g></svg>')


build("cover", 912, 480, 74, 208, 296, 382)
build("cover-narrow", 480, 520, 58, 214, 286, 380)
