"""Closing banner: the phrase, and two ice cubes that clink.  Run: python3 scripts/contact.py"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "images"
BG, SNOW, ICE = "#06141f", "#e8fbff", "#7fe3f7"
FONT = "ui-rounded,'SF Pro Rounded',-apple-system,Segoe UI,sans-serif"

CSS = '''@media (prefers-reduced-motion:no-preference){
.a{animation:a 5s cubic-bezier(.5,0,.3,1) infinite}@keyframes a{0%,18%{transform:translate(-34px,6px) rotate(-6deg)}38%{transform:translate(12px,-4px) rotate(12deg)}52%{transform:translate(-12px,0px) rotate(-3deg)}70%{transform:translate(-14px,4px) rotate(0deg)}100%{transform:translate(-34px,6px) rotate(-6deg)}}
.b{animation:b 5s cubic-bezier(.5,0,.3,1) infinite}@keyframes b{0%,18%{transform:translate(34px,-6px) rotate(6deg)}38%{transform:translate(-12px,4px) rotate(-12deg)}52%{transform:translate(12px,0px) rotate(3deg)}70%{transform:translate(14px,-4px) rotate(0deg)}100%{transform:translate(34px,-6px) rotate(6deg)}}
.spark{animation:spark 5s ease-out infinite}@keyframes spark{0%,36%{opacity:0;transform:scale(.4)}40%{opacity:1;transform:scale(1)}54%,100%{opacity:0;transform:scale(1.35)}}}
.spark{opacity:0}'''


def rect(x, y, w, h, fill):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'


def cube():
    """Pixel-art ice cube of 96x96 centred on 0,0."""
    body = (rect(-42, -48, 84, 6, ICE) + rect(-42, 42, 84, 6, ICE) + rect(-48, -42, 6, 84, ICE) + rect(42, -42, 6, 84, ICE)
            + rect(-42, -42, 84, 84, "#b8ecf8") + rect(-42, -42, 84, 12, SNOW) + rect(-42, -42, 12, 84, SNOW)
            + rect(30, -30, 12, 72, "#6cbfdc") + rect(-30, 30, 72, 12, "#6cbfdc")
            + rect(-18, -18, 12, 12, SNOW) + rect(6, 6, 6, 6, SNOW))
    return f'<g shape-rendering="crispEdges">{body}</g>'


def cubes(cx, cy):
    # the spark sits where the two cubes meet
    rays = "".join(rect(x, y, w, h, SNOW) for x, y, w, h in
                   [(-3, -84, 6, 18), (-3, 66, 6, 18), (-26, -70, 6, 6), (20, -70, 6, 6), (-26, 64, 6, 6), (20, 64, 6, 6)])
    return (f'<g transform="translate({cx} {cy})"><g transform="translate(-60 0) rotate(-8)"><g class="a">{cube()}</g></g>'
            f'<g transform="translate(60 0) rotate(8)"><g class="b">{cube()}</g></g><g class="spark">{rays}</g></g>')


def text(x, y, value, size, anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="800" text-anchor="{anchor}" fill="{SNOW}">{value}</text>'


def build(name, w, h, art, words):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f'<title>Shall we break the ice? Two ice cubes clink.</title>'
        f'<style>text{{font-family:{FONT}}}{CSS}</style><rect width="{w}" height="{h}" rx="16" fill="{BG}"/>{words}{art}</svg>')


build("contact", 912, 220, cubes(676, 110), text(50, 100, "Shall we", 58) + text(50, 168, "break the ice?", 58))
build("contact-narrow", 480, 360, cubes(240, 255), text(240, 70, "Shall we", 48, "middle") + text(240, 126, "break the ice?", 48, "middle"))
