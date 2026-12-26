"""Turns the letters the images use into outlines (glyphs.json), so nobody needs the fonts installed.

Only needed to add characters or weights: pip install fonttools, then
python extract.py Archivo[wdth,wght].ttf JetBrainsMono[wght].ttf   (both OFL, from google/fonts)
"""
import json, sys
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

CHARS = [chr(c) for c in range(32, 127)] + ["–", "×", "·"]
STYLES = {
    "D": (sys.argv[1], {"wght": 900, "wdth": 125}),  # display
    "T": (sys.argv[1], {"wght": 600, "wdth": 100}),  # text
    "M": (sys.argv[2], {"wght": 500}),               # mono
}
out = {}
for key, (path, axes) in STYLES.items():
    font = instantiateVariableFont(TTFont(path), axes)
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    out[key] = {}
    for ch in CHARS:
        pen = SVGPathPen(glyphs, ntos=lambda v: str(round(v)))
        glyphs[cmap[ord(ch)]].draw(pen)
        out[key][ch] = [round(glyphs[cmap[ord(ch)]].width), pen.getCommands()]
Path(__file__).with_name("glyphs.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
