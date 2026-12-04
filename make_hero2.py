"""Mock: black-and-white puzzle hero (src/hero2.svg). Run: py -3 make_hero2.py && py -3 build.py"""
from pathlib import Path

W, H = 1280, 680
HORIZON, K = 520, 220  # floor: screen y = HORIZON + K / depth

# one jigsaw edge in unit coords: straight, knob of height .32, straight (from a 100px piece path)
KNOB = [((0.35, 0),), ((0.35, -0.05), (0.30, -0.10), (0.30, -0.17)), ((0.30, -0.27), (0.40, -0.32), (0.50, -0.32)),
        ((0.60, -0.32), (0.70, -0.27), (0.70, -0.17)), ((0.70, -0.10), (0.65, -0.05), (0.65, 0)), ((1, 0),)]


def edge_points():
    pts, cur = [(0.0, 0.0)], (0.0, 0.0)
    for seg in KNOB:
        if len(seg) == 1:
            pts.append(seg[0])
        else:
            (x1, y1), (x2, y2), (x3, y3) = seg
            for i in range(1, 5):
                t = i / 4
                a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
                pts.append((a * cur[0] + b * x1 + c * x2 + d * x3, a * cur[1] + b * y1 + c * y2 + d * y3))
        cur = pts[-1]
    return pts


EDGE = edge_points()


def project(x, z):
    return 640 + x * K * 1.15 / z, HORIZON + K / z


def edge_pts(ax, az, bx, bz, sign):
    """Edge from world A to B with a knob on one side, projected to screen points."""
    dx, dz = bx - ax, bz - az
    nx, nz = -dz * sign, dx * sign
    return [project(ax + u * dx + v * nx, az + u * dz + v * nz) for u, v in EDGE]


def d_of(pts, close=False):
    return "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + ("Z" if close else "")


def knob(x, z):
    return 1 if (x * 7 + z * 3) % 2 else -1  # pseudo-random knob direction, stable between builds


def floor():
    paths = []
    for z in range(1, 8):
        reach = int(640 * z / (K * 1.15)) + 2  # only tiles that land on screen
        for x in range(-reach, reach):
            s = knob(x, z)
            paths.append(d_of(edge_pts(x, z, x + 1, z, s)))   # across
            paths.append(d_of(edge_pts(x, z, x, z + 1, -s)))  # into depth
    return "\n      ".join(f'<path d="{d}"/>' for d in paths)


def tile(x, z):
    """Closed outline of floor tile (x, z), matching the knobs floor() draws around it."""
    pts = (edge_pts(x, z, x + 1, z, knob(x, z))
           + edge_pts(x + 1, z, x + 1, z + 1, -knob(x + 1, z))
           + edge_pts(x, z + 1, x + 1, z + 1, knob(x, z + 1))[::-1]
           + edge_pts(x, z, x, z + 1, -knob(x, z))[::-1])
    return d_of(pts, close=True)


SLOT = (0, 3)  # the empty floor slot the falling piece snaps into; its column runs between name and headline
SLOT_X, SLOT_Y = project(SLOT[0] + .5, SLOT[1] + .5)


PIECE = ("M0 0L35 0C35-5 30-10 30-17C30-27 40-32 50-32C60-32 70-27 70-17C70-10 65-5 65 0L100 0"
         "L100 35C105 35 110 30 117 30C127 30 132 40 132 50C132 60 127 70 117 70C110 70 105 65 100 65L100 100"
         "L65 100C65 95 70 90 70 83C70 73 60 68 50 68C40 68 30 73 30 83C30 90 35 95 35 100L0 100Z")

# (x, y, scale, rotation, animation delay) kept clear of the text blocks
PIECES = [(26, 150, .30, 20, 0), (1228, 112, .34, -15, 1.5), (1236, 452, .2, 35, .8), (1232, 330, .18, 60, 2.2),
          (36, 268, .14, -30, 3), (34, 392, .16, 10, 1.1), (1140, 26, .13, 45, 2.6), (318, 26, .16, -20, .4),
          (612, 418, .12, 70, 1.9)]


def pieces():
    out = []
    shape = '<use href="#pc" x="5" y="7" fill="#3a3a3e"/><use href="#pc" fill="#f4f1ea"/>'
    for i, (x, y, s, r, d) in enumerate(PIECES):
        pos = f'translate({x} {y}) rotate({r}) scale({s})'
        if s >= .5:  # big pieces lie on the floor and rock slowly on an edge
            rock = f'animation-duration:{8 + i % 3 * 2.5:.1f}s;animation-delay:-{d}s'
            out.append(f'<g transform="{pos}"><g class="rock" style="{rock}">{shape}</g></g>')
            continue
        # tumble in place: slow spin, faster 3D flip, small bob; every piece on its own clock
        spin = f'animation-duration:{40 + i * 7}s;animation-direction:{"reverse" if i % 2 else "normal"};animation-delay:-{d * 5}s'
        flip = f'animation-duration:{5 + (i % 4) * 1.4:.1f}s;animation-delay:-{d}s'
        out.append(f'<g transform="{pos}"><g class="spin" style="{spin}"><g class="flip" style="{flip}">{shape}</g></g></g>')
    return "\n  ".join(out)


def snap():
    """One piece falls from above and locks into the empty slot, every 10 s."""
    return f"""<path d="{tile(*SLOT)}" fill="url(#tone)" opacity=".5"/>
  <path d="{tile(*SLOT)}" class="lock" fill="#f4f1ea"/>
  <ellipse cx="{SLOT_X:.0f}" cy="{SLOT_Y:.0f}" rx="70" ry="16" class="ripple" fill="none" stroke="#f4f1ea" stroke-width="2"/>
  <g transform="translate({SLOT_X:.0f} {SLOT_Y:.0f})"><g class="drop"><g transform="translate(-58 -50)">
    <use href="#pc" x="5" y="7" fill="#3a3a3e"/><use href="#pc" fill="#f4f1ea"/></g></g></g>"""


SVG = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Yasen Katevski. My university's email was so bad I rebuilt it. Then I went after the city.">
  <style>
    .serif {{ font-family: 'Playfair', Georgia, serif; }}
    .mono  {{ font-family: 'JBMono', Consolas, monospace; }}
    .sans  {{ font-family: 'Inter', 'Segoe UI', Arial, sans-serif; }}
    .fade  {{ animation: in .9s cubic-bezier(.2,.7,.2,1) both; }}
    .d1 {{ animation-delay: .1s }} .d2 {{ animation-delay: .35s }} .d3 {{ animation-delay: .6s }} .d4 {{ animation-delay: .85s }} .d5 {{ animation-delay: 1.1s }}
    @keyframes in {{ from {{ opacity: 0; transform: translateY(14px) }} to {{ opacity: 1; transform: none }} }}
    .spin, .flip, .drop, .ripple, .rock {{ transform-box: fill-box; transform-origin: center; }}
    .spin {{ animation: spin 40s linear infinite; }}
    @keyframes spin {{ to {{ transform: rotate(360deg) }} }}
    .flip {{ animation: flip 6s ease-in-out infinite; }}
    @keyframes flip {{ 0%,100% {{ transform: translateY(0) scaleX(1) }} 50% {{ transform: translateY(-9px) scaleX(-.25) }} }}
    .rock {{ animation: rock 9s ease-in-out infinite alternate; transform-origin: 50% 100%; }}
    @keyframes rock {{ from {{ transform: rotate(-4deg) translateY(0) }} to {{ transform: rotate(5deg) translateY(-6px) }} }}
    .drop {{ animation: drop 10s infinite; opacity: 0; }}
    @keyframes drop {{
      0%, 62% {{ opacity: 0; transform: translateY(-760px) rotate(-30deg) scale(1, 1); animation-timing-function: cubic-bezier(.55, 0, 1, .45); }}
      63% {{ opacity: 1; }}
      73% {{ opacity: 1; transform: translateY(0) rotate(0) scale(1.1, .4); }}
      75%, 100% {{ opacity: 0; transform: translateY(0) rotate(0) scale(1.1, .4); }}
    }}
    .lock {{ animation: lock 10s infinite; opacity: 0; }}
    @keyframes lock {{ 0%, 72.5% {{ opacity: 0 }} 74% {{ opacity: 1 }} 82%, 94% {{ opacity: .55 }} 100% {{ opacity: 0 }} }}
    .ripple {{ animation: ripple 10s infinite; opacity: 0; }}
    @keyframes ripple {{ 0%, 73% {{ opacity: 0; transform: scale(.6) }} 74% {{ opacity: .9; transform: scale(.7) }} 88%, 100% {{ opacity: 0; transform: scale(2.2) }} }}
    .cyc {{ opacity: 0; animation: cyc 12s infinite; }} .c1 {{ opacity: 1 }}
    .c2 {{ animation-delay: 3s }} .c3 {{ animation-delay: 6s }} .c4 {{ animation-delay: 9s }}
    @keyframes cyc {{ 0%,2% {{ opacity: 0 }} 5%,22% {{ opacity: 1 }} 25%,100% {{ opacity: 0 }} }}
  </style>
  <defs>
    <path id="pc" d="{PIECE}"/>
    <pattern id="tone" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <circle cx="3.5" cy="3.5" r="1.3" fill="#f4f1ea"/>
    </pattern>
    <radialGradient id="toneFade" cx="1" cy="0" r="0.75"><stop offset="0" stop-color="white" stop-opacity=".55"/><stop offset="1" stop-color="white" stop-opacity="0"/></radialGradient>
    <mask id="toneMask"><rect width="{W}" height="{H}" fill="url(#toneFade)"/></mask>
    <linearGradient id="floorFade" x1="0" y1="{HORIZON}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">
      <stop offset=".18" stop-color="white" stop-opacity="0"/><stop offset=".45" stop-color="white" stop-opacity=".4"/><stop offset="1" stop-color="white" stop-opacity="1"/>
    </linearGradient>
    <mask id="floorMask"><rect y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#floorFade)"/></mask>
  </defs>

  <rect width="{W}" height="{H}" fill="#0b0b0c"/>
  <!-- manga screentone, top-right -->
  <rect width="{W}" height="{H}" fill="url(#tone)" mask="url(#toneMask)"/>

  <!-- puzzle floor in perspective -->
  <g mask="url(#floorMask)" fill="none" stroke="#f4f1ea" stroke-width="1.6" stroke-linejoin="round">
      {floor()}
  </g>

  <!-- the slot and the piece that falls into it -->
  {snap()}

  <!-- floating pieces -->
  {pieces()}

  <g class="mono fade d1" font-size="18" fill="#8a8a8f">
    <text x="80" y="72">sofia, bulgaria</text>
    <text x="400" y="72">ai student, technical university of sofia</text>
    <text x="1200" y="72" text-anchor="end">vol. {{{{YEAR}}}}</text>
  </g>
  <line x1="80" y1="96" x2="1200" y2="96" stroke="#3a3a3e"/>

  <g class="serif fade d2" fill="#f4f1ea">
    <text x="72" y="238" font-size="168" letter-spacing="-5">Yasen</text>
    <text x="72" y="390" font-size="168" letter-spacing="-5" font-style="italic">Katevski.</text>
  </g>

  <g class="fade d3">
    <g class="serif" fill="#f4f1ea" font-size="34">
      <text x="740" y="170">My university's email</text>
      <text x="740" y="212">was so bad I rebuilt it.</text>
      <text x="740" y="254" font-style="italic">Then I went after the city.</text>
    </g>
    <g class="sans" fill="#8a8a8f" font-size="20">
      <text x="740" y="296">Kampus Post: the inbox TU Sofia never built.</text>
      <text x="740" y="322">SignalDoNikude: where complaints go to die.</text>
    </g>
  </g>

  <g class="fade d4">
    <text x="740" y="364" class="mono" font-size="17" fill="#f4f1ea">now shipping</text>
    <g class="serif" font-size="32" fill="#f4f1ea" font-style="italic">
      <text x="740" y="402" class="cyc c1">SignalDoNikude</text>
      <text x="740" y="402" class="cyc c2">Kampus Post</text>
      <text x="740" y="402" class="cyc c3">SayKey</text>
      <text x="740" y="402" class="cyc c4">Knightline</text>
    </g>
  </g>

  <line x1="80" y1="436" x2="1200" y2="436" stroke="#3a3a3e"/>
  <g class="fade d5">
    <g class="serif" font-size="40" fill="#f4f1ea">
      <text x="80" y="490">{{{{AGE}}}}</text><text x="400" y="490">3</text><text x="720" y="490">{{{{COMMITS}}}}</text><text x="1040" y="490">1</text>
    </g>
    <g class="mono" font-size="17" fill="#8a8a8f">
      <text x="136" y="486">years old</text>
      <text x="428" y="486">open source, all live</text>
      <text x="820" y="486">commits shipped</text>
      <text x="1068" y="486">private beta</text>
    </g>
  </g>
</svg>
"""

(Path(__file__).parent / "src" / "hero2.svg").write_text(SVG, encoding="utf-8")
print("wrote src/hero2.svg")
