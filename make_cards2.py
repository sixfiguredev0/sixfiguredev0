"""v2 cards: each project is one jigsaw piece; the four interlock as a 2x2 puzzle pulled apart.
SignalDoNikude is the missing piece: an empty, toned slot. Run: py -3 make_cards2.py && py -3 build.py"""
from pathlib import Path
from xml.sax.saxutils import escape

from make_cards import CARDS
from make_hero2 import EDGE

W, H, M = 600, 340, 46        # box, margin left for tabs and shadow
S, DEPTH = 150, .75           # knob span along an edge, depth factor

# sides per card (top, right, bottom, left): 1 tab out, -1 socket in, 0 flat outer edge
# screentone starts in the corner that faces the middle of the 2x2 grid, so the four meet at one bright point
TONE = {"signal": (1, 1), "kampus": (0, 1), "saykey": (1, 0), "knightline": (0, 0)}
SIDES = {"signal": (0, 1, 1, 0), "kampus": (0, 0, 1, -1), "saykey": (-1, 1, 0, 0), "knightline": (-1, 0, 0, -1)}


def side(ax, ay, bx, by, kind):
    """Points from A to B; kind 1 bulges outward (left of travel in screen coords), -1 inward."""
    length = abs(bx - ax) + abs(by - ay)
    dx, dy = (bx - ax) / length, (by - ay) / length
    nx, ny = dy, -dx  # outward normal for a clockwise walk
    if kind == 0:
        return [(ax, ay)]
    pts = [(ax, ay)]
    for u, v in EDGE:
        along, out = (length - S) / 2 + u * S, -v * S * DEPTH * kind
        pts.append((ax + dx * along + nx * out, ay + dy * along + ny * out))
    return pts


def piece(sides):
    t, r, b, l = sides
    x0, y0, x1, y1 = M, M, W - M, H - M
    pts = side(x0, y0, x1, y0, t) + side(x1, y0, x1, y1, r) + side(x1, y1, x0, y1, b) + side(x0, y1, x0, y0, l)
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"


TPL = """<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{title}">
  <style>
    .serif {{ font-family: 'Playfair', Georgia, serif; }}
    .mono  {{ font-family: 'JBMono', Consolas, monospace; }}
    .sans  {{ font-family: 'Inter', 'Segoe UI', Arial, sans-serif; }}
  </style>
  <defs>
    <path id="p" d="{path}"/>
    <clipPath id="clip"><use href="#p"/></clipPath>
    <pattern id="tone" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <circle cx="3.5" cy="3.5" r="1.3" fill="#f4f1ea"/>
    </pattern>
    <radialGradient id="tf" cx="{tcx}" cy="{tcy}" r=".9"><stop offset="0" stop-color="white" stop-opacity=".5"/><stop offset="1" stop-color="white" stop-opacity="0"/></radialGradient>
    <mask id="tm"><rect width="{W}" height="{H}" fill="url(#tf)"/></mask>
  </defs>
  {body}
  <g class="mono" font-size="17" fill="#8a8a8f">
    <text x="96" y="100"><tspan fill="#f4f1ea">{num}</tspan>  {kind}</text>
    <text x="520" y="100" text-anchor="end">{arrow}</text>
  </g>
  <line x1="96" y1="116" x2="520" y2="116" stroke="#3a3a3e"/>
  <text x="94" y="173" class="serif" font-size="50" font-style="italic" fill="#f4f1ea" letter-spacing="-1">{title}.</text>
  <g class="sans" font-size="19" fill="#a9a6a0">
    <text x="96" y="213">{l1}</text>
    <text x="96" y="238">{l2}</text>
  </g>
  <text x="96" y="271" class="mono" font-size="15" fill="#7a7a80">{stack}</text>
</svg>
"""

# a placed piece: thick edge (offset shadow), solid face, corner screentone
SOLID = """<use href="#p" x="6" y="8" fill="#3a3a3e"/>
  <use href="#p" fill="#0b0b0c" stroke="#f4f1ea" stroke-width="2"/>
  <rect width="{W}" height="{H}" fill="url(#tone)" mask="url(#tm)" clip-path="url(#clip)"/>"""
# the missing piece: no thick edge, dashed outline; solid face keeps the text readable
MISSING = """<use href="#p" fill="#0b0b0c"/>
  <rect width="{W}" height="{H}" fill="url(#tone)" mask="url(#tm)" clip-path="url(#clip)"/>
  <use href="#p" fill="none" stroke="#f4f1ea" stroke-width="2" stroke-dasharray="9 7"/>"""

out = Path(__file__).parent / "src"
for slug, num, kind, title, (l1, l2), stack in CARDS:
    missing = slug == "signal"
    body = (MISSING if missing else SOLID).format(W=W, H=H)
    tcx, tcy = TONE[slug]
    svg = TPL.format(W=W, H=H, tcx=tcx, tcy=tcy, path=piece(SIDES[slug]), body=body, num=num,
                     kind=escape("the missing piece, private beta" if missing else kind),
                     arrow="" if missing else "&#8599;",
                     title=escape(title), l1=escape(l1), l2=escape(l2), stack=escape(stack))
    (out / f"card2-{slug}.svg").write_text(svg, encoding="utf-8")
    print("wrote", f"card2-{slug}.svg")
