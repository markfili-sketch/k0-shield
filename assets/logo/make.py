"""Draws the K0 Shield logo: the grid of K0 Lab inside a shield.

python assets/logo/make.py       needs fontTools and the Inter typeface (Bold)
"""

import subprocess
from pathlib import Path

from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
SCHEMES = {"light": ("#1B1F3B", "#0E8C8E", "#B9BED6"), "dark": ("#ECEEF7", "#3CC8CA", "#4A5078")}
SHIELD = ("M80 8C102 21 124 27 148 28V86C148 128 121 157 80 176"
          "C39 157 12 128 12 86V28C36 27 58 21 80 8Z")
STEP, LEFT, TOP = 19, 42, 44            # the 5 x 5 grid, centred on x = 80


def mark(ink, accent, faint):
    at = lambda i, j: (LEFT + STEP * i, TOP + STEP * (4 - j))
    out = [f'<path d="{SHIELD}" fill="none" stroke="{ink}" stroke-width="7" stroke-linejoin="round"/>']
    for d in range(-3, 4):               # pairs (a, b) with the same difference a - b
        cells = [(i, i - d) for i in range(5) if 0 <= i - d < 5]
        (x1, y1), (x2, y2) = at(*cells[0]), at(*cells[-1])
        colour, width = (accent, 6) if d == 1 else (faint, 2)
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" '
                   f'stroke-width="{width}" stroke-linecap="round"/>')
    for i in range(5):
        for j in range(5):
            x, y = at(i, j)
            on = i - j == 1
            out.append(f'<circle cx="{x}" cy="{y}" r="{6.5 if on else 4}" fill="{accent if on else ink}"/>')
    return "\n".join(out)


def inter_bold():
    path = subprocess.run(["fc-match", "-f", "%{file}", "Inter:bold"], capture_output=True,
                          text=True, check=True).stdout
    font = TTFont(path)
    if "Inter" not in font["name"].getDebugName(1):
        raise SystemExit("the Inter typeface is not installed")
    if "fvar" in font:
        axes = {a.axisTag: a.defaultValue for a in font["fvar"].axes} | {"wght": 700}
        font = instantiateVariableFont(font, axes)
    return font


def word(font, text, x, y, size):
    glyphs, names, scale = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    for c in text:
        glyph = glyphs[names[ord(c)]]
        glyph.draw(TransformPen(pen, Transform(scale, 0, 0, -scale, x, y)))
        x += glyph.width * scale
    return pen.getCommands(), x


def svg(width, height, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
            f'height="{height}" role="img" aria-label="{title}">\n{body}\n</svg>\n')


def main():
    font = inter_bold()
    for name, (ink, accent, faint) in SCHEMES.items():
        drawing = mark(ink, accent, faint)
        (HERE / f"mark-{name}.svg").write_text(svg(160, 184, drawing, "K0 Shield"))
        k, x = word(font, "K", 180, 113, 68)
        zero, x = word(font, "0", x + 1, 127, 40)
        rest, x = word(font, "Shield", x + 13, 113, 68)
        body = f'{drawing}\n<path fill="{ink}" d="{k}{rest}"/>\n<path fill="{accent}" d="{zero}"/>'
        (HERE / f"logo-{name}.svg").write_text(svg(round(x) + 12, 184, body, "K0 Shield"))


if __name__ == "__main__":
    main()
