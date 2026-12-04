"""Build assets/*.svg from src/*.svg: subset fonts to the glyphs each file uses and embed them.

GitHub serves README images without external resources, so fonts must live inside the SVG.
Run: py -3 make_cards.py && py -3 build.py
"""
import base64
import html
import io
import json
import re
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).parent
STATS = json.loads((ROOT / "stats.json").read_text(encoding="utf-8"))
FACES = [  # (family used in src CSS, style, file)
    ("Playfair", "normal", "PlayfairDisplay.ttf"),
    ("Playfair", "italic", "PlayfairDisplay-Italic.ttf"),
    ("JBMono", "normal", "JetBrainsMono.ttf"),
    ("Inter", "normal", "Inter.ttf"),
]


def subset_woff(path: Path, text: str) -> bytes:
    font = TTFont(path)
    if "fvar" in font:  # pin variable axes to defaults (wght 400), drops the variation tables
        font = instancer.instantiateVariableFont(font, {a.axisTag: None for a in font["fvar"].axes})
    opts = subset.Options()
    opts.flavor = "woff"  # zlib; woff2 would need the brotli package
    opts.layout_features = ["kern", "liga"]
    sub = subset.Subsetter(opts)
    sub.populate(text=text)
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff"
    font.save(buf)
    return buf.getvalue()


def build(src: Path) -> None:
    svg = src.read_text(encoding="utf-8")
    for key, value in STATS.items():  # {{KEY}} placeholders, refreshed by update_stats.py
        svg = svg.replace("{{" + key + "}}", html.escape(value))
    assert "{{" not in svg, f"unfilled placeholder in {src.name}"
    # every character inside text content; tags and CSS excluded
    text = html.unescape("".join(re.findall(r">([^<]*)<", svg)))
    faces = []
    for family, style, file in FACES:
        if family not in svg:
            continue
        b64 = base64.b64encode(subset_woff(ROOT / "fonts" / file, text)).decode()
        faces.append(f"@font-face {{ font-family: '{family}'; font-style: {style}; "
                     f"src: url(data:font/woff;base64,{b64}) format('woff'); }}")
    out = svg.replace("<style>", "<style>\n    " + "\n    ".join(faces), 1)
    for theme, colors in (("dark", {}), ("light", LIGHT)):
        themed = out
        for old, new in colors.items():
            themed = themed.replace(old, new)
        dest = ROOT / "assets" / f"{src.stem}-{theme}.svg"
        dest.write_text(themed, encoding="utf-8")
        print(f"{dest.name}: {len(themed) // 1024} KB")


# src SVGs are drawn dark; light variant swaps each colour for its paper-theme pair
LIGHT = {
    'stroke="#ffffff" stroke-opacity=".035"': 'stroke="#000000" stroke-opacity=".05"',
    "#0b0b0c": "#f6f3ec",  # background
    "#f4f1ea": "#151412",  # headline text
    "#a9a6a0": "#45433f",  # body text
    "#8a8a8f": "#66635d",  # meta text
    "#7a7a80": "#7a766e",  # stack text
    "#3a3a3e": "#c9c3b6",  # top rule
    "#26262a": "#dcd6ca",  # borders, rules
    "#ff5b2e": "#d9431a",  # accent, darker for contrast on paper
}


if __name__ == "__main__":
    (ROOT / "assets").mkdir(exist_ok=True)
    for f in sorted((ROOT / "src").glob("*.svg")):
        build(f)
