"""Ice cubes leave the mould one by one, each with a logo.  Run: python3 scripts/stack.py
Logos: Simple Icons (simpleicons.org); the marks belong to their owners."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "images"
LOGOS = list(json.loads((HERE / "logos.json").read_text()).values())
BG, DARK, ICE, SNOW = "#06141f", "#06141f", "#7fe3f7", "#e8fbff"

T = 14  # seconds per round


def timeline(i):
    """Keyframes of cube i: it leaves at d%, and nothing restarts before every cube is gone."""
    d = (1 + i * .17) / T * 100
    start = "translate(var(--x),var(--y)) scale(.5)"
    return (f"@keyframes f{i}{{0%,{d:.2f}%{{opacity:0;transform:{start}}}{d + .1:.2f}%{{opacity:1;transform:{start}}}"
            f"{d + 3:.2f}%{{transform:translate(var(--x),calc(var(--y) - 22px)) scale(.58)}}"
            f"{d + 11:.2f}%,82%{{opacity:1;transform:translate(0px,0px) scale(1)}}88%,100%{{opacity:0;transform:translate(0px,0px) scale(.92)}}}}"
            f"@keyframes w{i}{{0%,{d:.2f}%{{opacity:1}}{d + .1:.2f}%,89%{{opacity:0}}95%,100%{{opacity:1}}}}"
            f".f{i}{{animation:f{i} {T}s cubic-bezier(.6,0,.3,1) infinite}}.w{i}{{animation:w{i} {T}s linear infinite}}")


def rect(x, y, w, h, fill):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'


def shell(extra=""):
    """The same 96x96 pixel-art cube as the closing banner, centred on 0,0."""
    body = (rect(-42, -48, 84, 6, ICE) + rect(-42, 42, 84, 6, ICE) + rect(-48, -42, 6, 84, ICE) + rect(42, -42, 6, 84, ICE)
            + rect(-42, -42, 84, 84, "#b8ecf8") + rect(-42, -42, 84, 12, SNOW) + rect(-42, -42, 12, 84, SNOW)
            + rect(30, -30, 12, 72, "#6cbfdc") + rect(-30, 30, 72, 12, "#6cbfdc") + extra)
    return f'<g shape-rendering="crispEdges">{body}</g>'


def cube(logo):
    return (f'<g transform="scale(.8333)">{shell()}</g>'
            f'<path transform="translate(-19 -19) scale(1.583)" fill="{DARK}" d="{logo}"/>')


def build(name, w, h, mould, grid):
    """mould = (x, y, cols, cell); grid = (x, y, cols, pitch)"""
    mx, my, mcols, cell = mould
    gx, gy, gcols, pitch = grid
    mrows = (len(LOGOS) + mcols - 1) // mcols
    tw, th = mcols * cell + 24, mrows * cell + 22
    tw, th = mcols * cell + 24, mrows * cell + 22
    body = (f'<rect width="{w}" height="{h}" rx="16" fill="{BG}"/>'
            + rect(mx - 12, my - 2, tw, th + 2, "#0d2639") + rect(mx - 12, my - 12, tw, th, "#2b6a8f")
            + rect(mx - 6, my - 6, tw - 12, th - 12, "#1b4562"))
    flying = ""
    for i, logo in enumerate(LOGOS):
        sx, sy = mx + (i % mcols) * cell + cell / 2, my + (i // mcols) * cell + cell / 2 - 2
        tx, ty = gx + (i % gcols) * pitch + 32, gy + (i // gcols) * pitch + 32
        s = cell - 8
        body += (rect(sx - s / 2, sy - s / 2, s, s, "#081c2b")
                 + f'<g class="well gone w{i}"><g transform="translate({sx} {sy}) scale({(s - 8) / 96:.3f})">'
                   f'{shell(rect(-18, -18, 12, 12, SNOW) + rect(6, 6, 6, 6, SNOW))}</g></g>')
        flying += (f'<g transform="translate({tx} {ty})"><g class="f{i}" style="--x:{sx - tx:g}px;--y:{sy - ty:g}px">'
                   f'<g transform="scale(.8)">{cube(logo)}</g></g></g>')
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f'<title>Ice cubes come out of a mould one by one, each with the logo of a technology.</title>'
        f'<style>.gone{{opacity:0}}@media (prefers-reduced-motion:no-preference){{.gone{{opacity:1}}'
        f'{"".join(timeline(i) for i in range(len(LOGOS)))}}}</style>{body}{flying}</svg>')


build("stack", 912, 420, (48, 62, 5, 48), (384, 22, 6, 78))
build("stack-narrow", 480, 720, (40, 36, 10, 40), (44, 204, 5, 84))
