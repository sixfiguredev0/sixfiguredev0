"""Generate the project card SVGs in assets/. Edit CARDS, then run: py -3 make_cards.py"""
from pathlib import Path
from xml.sax.saxutils import escape

CARDS = [
    ("signal", "01", "flagship, private beta", "SignalDoNikude",
     ["Open data on Call Sofia, the city's complaint", "line: what Sofia reports, and where it goes."],
     "python · data pipeline · bulgarian first"),
    ("kampus", "02", "open source, live", "Kampus Post",
     ["A fast web mail client for TU Sofia, with phone", "notifications, labels and safe sending."],
     "javascript · pwa"),
    ("saykey", "03", "open source, live", "SayKey",
     ["Press a key, talk, paste. Windows dictation with", "Deepgram nova-3 and offline Whisper. 2 MB idle."],
     "python · windows"),
    ("knightline", "04", "open source, gplv3, live", "Knightline",
     ["Local-first chess analysis for Chess.com and", "Lichess. Bundled Stockfish, animated guidance."],
     "javascript · stockfish"),
]

TPL = """<svg xmlns="http://www.w3.org/2000/svg" width="600" height="300" viewBox="0 0 600 300" role="img" aria-label="{title}">
  <style>
    .serif {{ font-family: 'Playfair', Georgia, serif; }}
    .mono  {{ font-family: 'JBMono', Consolas, monospace; }}
    .sans  {{ font-family: 'Inter', 'Segoe UI', Arial, sans-serif; }}
  </style>
  <rect x="0.5" y="0.5" width="599" height="299" rx="4" fill="#0b0b0c" stroke="#26262a"/>
  <g class="mono" font-size="17" fill="#8a8a8f">
    <text x="36" y="48"><tspan fill="#ff5b2e">{num}</tspan>  {kind}</text>
    <text x="564" y="48" text-anchor="end">&#8599;</text>
  </g>
  <line x1="36" y1="66" x2="564" y2="66" stroke="#26262a"/>
  <text x="34" y="140" class="serif" font-size="52" font-style="italic" fill="#f4f1ea" letter-spacing="-1">{title}<tspan fill="#ff5b2e">.</tspan></text>
  <g class="sans" font-size="21" fill="#a9a6a0">
    <text x="36" y="188">{l1}</text>
    <text x="36" y="218">{l2}</text>
  </g>
  <text x="36" y="266" class="mono" font-size="16" fill="#7a7a80">{stack}</text>
</svg>
"""

out = Path(__file__).parent / "src"
if __name__ == "__main__":
  for slug, num, kind, title, (l1, l2), stack in CARDS:
    svg = TPL.format(num=num, kind=escape(kind), title=escape(title), l1=escape(l1), l2=escape(l2), stack=escape(stack))
    (out / f"card-{slug}.svg").write_text(svg, encoding="utf-8")
    print("wrote", f"card-{slug}.svg")
