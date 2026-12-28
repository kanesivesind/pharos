# Pharos prospect deck — full presentation

Pages 1–9 are already designed in Pharos' Canva doc and stay there. This folder rebuilds pages 10–27 and
30–33 in the same frame, as HTML at 1920×1080, the same canvas as the Canva doc. (p10, the fee table, joined in
round 2 so it could be restyled.) The HTML gives a fast PDF, and each page
is the visual spec for the Canva version.

```
css/deck.css         shared tokens + frame (watermark, header, footer band, sources strip)
slides/pNN-*.html     one file per page; p11-a and p26-b are the layouts Pharos passed on (not in the deck)
assets/brand/         lighthouse mark (watermark + hub), white Pharos lockup
assets/source/        NM chart screenshots pulled from the Canva PDF, used as-is
assets/gen/           AI images (p30 cleaned landscape, p31 doctor photo); prompts in prompts/
assets/icons/         Phosphor duotone icons (MIT)
fonts/                Source Serif 4, Montserrat (OFL) — stand-ins for Chronicle Display / Gotham
source-text/pNN.txt   approved text extracted from the Canva PDF
CHANGES.md            every difference from the approved text
```

Build (needs Google Chrome + poppler):

```bash
scripts/build-deck.sh                      # full presentation PDF, their Canva pages included, in deck order
scripts/render.sh slides/p23-*.html        # re-render single slides -> exports/png, exports/pdf
python3 scripts/check_text.py              # approved text present on every slide?
python3 scripts/make_p23.py                # p23 is generated; edit the script, not the HTML
```

Deck order is set in `scripts/build-deck.sh` (and the page list in `scripts/build-canva.sh`).

Canva version: `python3 scripts/make_canva_fonts.py && scripts/build-canva.sh` writes
`exports/canva-upload/Pharos rebuilt pages (Canva import).pdf`. It's the same slides with
`css/canva-build.css` on top: stand-in fonts carrying the PostScript names of fonts Canva has (Helvetica Now
Text, Gotham, Source Serif Pro), so Canva sets imported text in them. Chronicle Display only exists in Pharos'
own Canva team, so the serif maps to Source Serif Pro (same family as the PDF's serif). The CSS also turns off
kerning (it moved apostrophes) and draws text blocks as separate groups so Canva doesn't merge label + title.
Import it via Canva's Create a design → Upload, then merge in Pharos' live pages 1–9, 28, 29.

Editable deck: Canva design DAHXS4-sOQQ "Pharos Wealth Partners – Presentation (editable, Chronicle)" (Oct 7 2026; titles map to Chronicle Display Black, uploaded to Kane's Canva). Canva edit sessions expire overnight: commit the same day.
After import, expect to fix: label+title boxes with line height ~0.74 (set ~1.9 and widen), justified text
(reset alignment), and words the import split ("multi- generational"). Canva's API find-and-replace inherits
hidden sub/superscript from the replaced run; check replaced text at full size.
`fonts/canva/` and `_canva/` are build output and stay out of git.

Rules: keep approved wording (only obvious spelling fixes, logged in CHANGES.md); no text below 10px
(= "10" in their Canva doc, 7.5pt in the PDF); NM screenshots are never recolored or cropped, and not enlarged
past their native size (they're 72–115 ppi) unless Pharos asks (p20 at 1.2×, p21 at 2×). No `box-shadow` / `text-shadow`: macOS Preview paints Chrome's
blurred shadows as solid rectangles (a guard in deck.css enforces this). To see a page the way Preview will,
run `pdfseparate -f N -l N <pdf> page.pdf && sips -s format png page.pdf --out page.png`.

p11 prices: edit the three `--price-*` lines at the top of the slide. Set `.price { display: none; }` for
the version without prices, which is the currently approved one.

In Canva, set type in the real fonts: Chronicle Display Black (headings), Helvetica Now Text (body),
Gotham Bold (labels).
