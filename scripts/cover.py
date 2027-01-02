"""Sea of ice cubes: they rise to write AISKIUB, sink, and rise again as a cube.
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


PITCH, T = 14, 12

CSS = """.l,.word{opacity:0}
@media (prefers-reduced-motion:no-preference){
.l,.c{animation:up 12s cubic-bezier(.3,1.4,.5,1) infinite backwards}
.l{animation-name:word}
@keyframes word{0%{opacity:0;transform:translateY(9px)}5%,19%{opacity:1;transform:translateY(0px)}24%,100%{opacity:0;transform:translateY(9px)}}
@keyframes up{0%,24%{opacity:0;transform:translateY(9px)}31%,89%{opacity:1;transform:translateY(0px)}94%,100%{opacity:0;transform:translateY(9px)}}
.face{animation:face 12s ease-in-out infinite}@keyframes face{0%,33%{opacity:0}34%,87%{opacity:1}89%,100%{opacity:0}}
.look{animation:look 12s infinite}.lid{animation:lid 12s infinite}
@keyframes look{0%,41.67%{transform:translate(0px,0px)}43.75%,52.5%{transform:translate(-29px,3px)}55%,63.33%{transform:translate(29px,-6px)}65.42%,72.5%{transform:translate(0px,0px)}74.58%,81.67%{transform:translate(-10px,25px)}83.33%,100%{transform:translate(0px,0px)}}
@keyframes lid{0%,34.58%{transform:scaleY(0)}36.25%,53.33%{transform:scaleY(1)}53.92%{transform:scaleY(.08)}54.67%,67.08%{transform:scaleY(1)}67.67%{transform:scaleY(.08)}68.5%,69.67%{transform:scaleY(1)}70.25%{transform:scaleY(.08)}71.08%,84.58%{transform:scaleY(1)}85.83%,100%{transform:scaleY(0)}}}"""


def build(name, w, h, cx, top, words):
    segs = word("AIS", top + 25, 150, cx) + word("KIUB", top + 215, 150, cx)
    letters = lambda x, y: 1 if min(seg_dist(x, y, a, b) for a, b in segs) <= 11 else 0
    ice, (fx, fy) = cube(cx, top)

    def tiles(cls, level):
        out = ""
        for row in range(h // PITCH):
            for col in range(w // PITCH):
                x, y = col * PITCH + (w % PITCH) / 2, row * PITCH + (h % PITCH) / 2
                v = level(x + PITCH / 2, y + PITCH / 2)
                if v > .2:
                    shade = "" if v > .85 else "2" if v > .6 else "3"
                    # the ripple starts at the centre of the figure
                    delay = math.hypot(x - fx, y - fy) * .0022
                    out += f'<g class="{cls}" style="animation-delay:{delay:.2f}s"><use href="#t{shade}" x="{x:g}" y="{y:g}"/></g>'
        return out

    def tile(i, top_c, mid, low, edge):
        return (f'<g id="t{i}" shape-rendering="crispEdges"><rect x="0" y="4" width="13" height="13" fill="#0b4a6b"/>'
                f'<rect width="13" height="13" fill="{edge}"/><rect x="2" y="2" width="9" height="9" fill="{mid}"/>'
                f'<rect x="2" y="2" width="9" height="3" fill="{top_c}"/><rect x="2" y="2" width="3" height="9" fill="{top_c}"/>'
                f'<rect x="8" y="5" width="3" height="6" fill="{low}"/></g>')

    defs = (tile("", SNOW, "#b8ecf8", "#6cbfdc", ICE) + tile("2", "#a9dbe8", "#6fb8d0", "#4a93ae", "#4fa6c4")
            + tile("3", "#6f9fb3", "#42708a", "#2f566e", "#33627c"))
    bg = (f'<radialGradient id="bg" gradientUnits="userSpaceOnUse" cx="{fx:g}" cy="{fy:g}" r="{max(w, h) * .75:g}">'
          f'<stop stop-color="#0d2c44"/><stop offset="1" stop-color="{BG}"/></radialGradient>')

    # eye movement and blinking copied from Midnightgb's cover (with permission)
    ey = fy - 4
    eyes = "".join(f'<ellipse cx="{fx + s * 50:.1f}" cy="{ey:.1f}" rx="18" ry="26" fill="{BG}"/>' for s in (-1, 1))
    face = f'<g class="face"><g class="look"><g class="lid" style="transform-origin:0 {ey:.1f}px">{eyes}</g></g></g>'

    def text(x, y, value, size, fill, weight=800, anchor="start"):
        return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}" '
                f'>{value}</text>')

    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f'<title>aiskiub. Daniel López, software developer</title><style>text{{font-family:{FONT}}}{CSS}</style>'
        f'<defs>{defs}{bg}</defs><clipPath id="c"><rect width="{w}" height="{h}" rx="16"/></clipPath>'
        f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#bg)"/>'
        f'{tiles("l", letters)}{tiles("c", ice)}{face}{words(text)}</g></svg>')


build("cover", 912, 480, 690, 55, lambda t: (
    t(46, 200, "Cool head.", 72, SNOW) + t(46, 296, "Clean code.", 72, "#7fe3f7")
    + t(50, 364, "Daniel López", 34, SNOW, 700) + t(50, 402, "Full stack developer", 24, "#9cc4d6", 500)))
build("cover-narrow", 480, 700, 240, 225, lambda t: (
    t(240, 92, "Cool head.", 68, SNOW, 800, "middle") + t(240, 172, "Clean code.", 68, "#7fe3f7", 800, "middle")
    + t(240, 640, "Daniel López", 34, SNOW, 700, "middle") + t(240, 674, "Full stack developer", 22, "#9cc4d6", 500, "middle")))
