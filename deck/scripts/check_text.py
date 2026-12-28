#!/usr/bin/env python3
"""Compare each slide's visible text against the approved text pulled from the Canva PDF.

  python3 scripts/check_text.py            # all slides
  python3 scripts/check_text.py p11 p27    # just these pages

MISSING = approved words that are not on the slide (must be empty before anything ships).
ADDED   = words on the slide that were not in the approved page (new copy -> flag for compliance).
Spelling fixes listed in FIXES are applied to the source before comparing (see ../CHANGES.md).
"""
import re, sys, collections, pathlib
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent

# approved text as extracted -> corrected text (obvious spelling only; logged in CHANGES.md)
FIXES = {
    "multi-general planning": "multi-generational planning",
    "Diversificiation": "Diversification",
    "Risk Managment": "Risk Management",
    "CPA’s": "CPAs",
    "asset classed": "asset classes",
    "appropiate": "appropriate",
    "in there life": "in their life",
    "Milwaukee, Wl 53202": "Milwaukee, WI 53202",
    "$4,999,9999": "$4,999,999",
    "$5,000,000- $9,999,999": "$5,000,000 - $9,999,999",
    "your accounts assets": "your account's assets",
    "(ETFs).For more": "(ETFs). For more",
    "591/2": "59½",          # pdftotext artifact for the ½ glyph, not a change
    "taxsavings": "tax-savings",  # pdftotext dropped the line-break hyphen, not a change
}

class Text(HTMLParser):
    def __init__(self):
        super().__init__(); self.skip = 0; self.out = []
    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script", "title"): self.skip += 1
    def handle_endtag(self, tag):
        if tag in ("style", "script", "title"): self.skip -= 1
    def handle_data(self, d):
        if not self.skip: self.out.append(d)

def words(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-").replace("&amp;", "&")
    return collections.Counter(w.lower() for w in re.findall(r"[A-Za-z0-9½$%&'.,/-]+", s)
                               if re.search(r"[A-Za-z0-9½]", w) and w.strip(".,:;"))

def norm(c):
    out = collections.Counter()
    for w, n in c.items(): out[w.strip(".,:;")] += n
    return out

def main(only):
    slides = sorted((ROOT / "slides").glob("p*.html"))
    ok = True
    for f in slides:
        page = f.name[:3]
        if only and page not in only: continue
        src = (ROOT / "source-text" / f"{page}.txt").read_text()
        for a, b in FIXES.items(): src = src.replace(a, b)
        p = Text(); p.feed(f.read_text())
        slide = " ".join(p.out)
        S, D = norm(words(src)), norm(words(slide))
        missing = S - D
        added = D - S
        print(f"\n{f.name}")
        print("  MISSING:", " ".join(sorted(missing.elements())) or "none")
        print("  ADDED:  ", " ".join(sorted(added.elements())) or "none")
        ok &= not missing
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main(set(sys.argv[1:]))
