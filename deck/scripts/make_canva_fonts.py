#!/usr/bin/env python3
"""Build the Canva-import font set (fonts/canva/, not committed).

Canva maps fonts in an imported PDF to its own library by name. Pharos' Canva deck uses Chronicle Display,
Helvetica Now Text and Gotham, which we can't license for HTML. So for the Canva import only, we render
with open-source stand-ins renamed to those fonts' PostScript names; Canva then sets the imported text in
its own licensed originals. These files are build artifacts for that import and are never distributed.

  source (OFL)                     -> name Canva sees
  Source Serif 4, wght 900, opsz20 -> ChronicleDisplay-Black (uploaded to Kane's Canva)
  Source Serif 4 Italic, wght 500  -> SourceSerifPro-It
  Arimo 400 / 400 italic / 700     -> HelveticaNowText-Regular / -It / -Bold
  Montserrat 700                   -> Gotham-Bold

Needs: pip install fonttools brotli
"""
import pathlib
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "fonts", ROOT / "fonts" / "canva"

FONTS = [
    # Chronicle Display Black is uploaded to Kane's Canva (Oct 6), so titles map to it like Pharos' own pages.
    # (Before that, the import fell back to a sans; SourceSerifPro-Black was the stand-in mapping.)
    ("sourceserif-normal.woff2", {"wght": 900, "opsz": 20}, "Chronicle Display", "Black", "ChronicleDisplay-Black", 900, False),
    ("sourceserif-italic.woff2", {"wght": 500, "opsz": 20}, "Source Serif Pro", "Italic", "SourceSerifPro-It", 400, True),
    ("arimo-normal.woff2", {"wght": 400}, "Helvetica Now Text", "Regular", "HelveticaNowText-Regular", 400, False),
    ("arimo-italic.woff2", {"wght": 400}, "Helvetica Now Text", "Italic", "HelveticaNowText-It", 400, True),
    ("arimo-normal.woff2", {"wght": 700}, "Helvetica Now Text", "Bold", "HelveticaNowText-Bold", 700, False),
    ("montserrat-normal.woff2", {"wght": 700}, "Gotham", "Bold", "Gotham-Bold", 700, False),
]

def rename(font, family, style, ps, weight, italic):
    name = font["name"]
    name.names = [n for n in name.names if n.nameID not in (1, 2, 3, 4, 6, 16, 17, 25)]
    for nid, val in ((1, family), (2, style), (3, f"{ps};canva-import"), (4, f"{family} {style}"),
                     (6, ps), (16, family), (17, style)):
        name.setName(val, nid, 3, 1, 0x409)
        name.setName(val, nid, 1, 0, 0)
    os2 = font["OS/2"]
    os2.usWeightClass = weight
    sel = os2.fsSelection & ~0b1100001  # clear italic, bold, regular
    if italic:
        sel |= 0b1
    elif weight >= 700 and style == "Bold":
        sel |= 0b100000
    else:
        sel |= 0b1000000
    os2.fsSelection = sel
    font["head"].macStyle = (0b10 if italic else 0) | (0b1 if style == "Bold" else 0)

OUT.mkdir(parents=True, exist_ok=True)
for src, axes, family, style, ps, weight, italic in FONTS:
    f = TTFont(SRC / src)
    f.flavor = None
    if "fvar" in f:
        present = {a.axisTag for a in f["fvar"].axes}
        instantiateVariableFont(f, {k: v for k, v in axes.items() if k in present}, inplace=True, updateFontNames=False)
    rename(f, family, style, ps, weight, italic)
    f.save(OUT / f"{ps}.ttf")
    print("built", ps)
