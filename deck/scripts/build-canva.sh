#!/bin/bash
# Build the PDF used to create the editable Canva version of the rebuilt pages.
#   scripts/build-canva.sh  -> exports/canva-upload/Pharos rebuilt pages (Canva import).pdf
# Same slides as the deck, plus css/canva-build.css (Canva-named fonts, no letter-spacing in running text).
# Import it in Canva (Uploads / Import file); Pharos' own pages are merged in from their Canva deck.
set -euo pipefail
cd "$(dirname "$0")/.."

[ -f fonts/canva/ChronicleDisplay-Black.ttf ] || { echo "run scripts/make_canva_fonts.py first"; exit 1; }

CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT="${OUT:-exports/canva-upload/Pharos rebuilt pages (Canva import).pdf}"
PAGES=(${CANVA_PAGES:-
  p10-advisory-fees p11-fee-based-planning-b
  p12-power-of-the-portfolio p13-reporting-considerations p14-historical-dividend-rate
  p15-withdrawal-sequencing p16-asset-quilt p17-asset-quilt-continued
  p18-retirement-plan-design p19-sample-tax-planning p20-building-the-right-buckets
  p21-asset-allocation p22-asset-location-planning p23-time-weighted-asset-allocation
  p24-long-term-investment-approach p25-dynamic-asset-allocation
  p26-strategic-partners-a p27-our-capabilities
  p30-planning-isnt-a-one-time-event p31-7-year-question
  p32-asking-the-right-questions p33-your-relationship-with-money
})

rm -rf _canva && mkdir -p _canva/pdf exports/canva-upload
parts=()
for p in "${PAGES[@]}"; do
  sed 's|<link rel="stylesheet" href="../css/deck.css">|&\n<link rel="stylesheet" href="../css/canva-build.css">|' "slides/$p.html" > "_canva/$p.html"
  "$CHROME" --headless=new --disable-gpu --allow-file-access-from-files --no-pdf-header-footer \
    --virtual-time-budget=6000 --print-to-pdf="_canva/pdf/$p.pdf" "file://$PWD/_canva/$p.html" 2>/dev/null
  parts+=("_canva/pdf/$p.pdf")
done
pdfunite "${parts[@]}" "$OUT"
echo "built -> $OUT ($(pdfinfo "$OUT" | awk '/^Pages/{print $2}') pages)"
pdffonts "$OUT" | awk 'NR>2{print $1}' | sed 's/^[A-Z]*+//' | sort -u | sed 's/^/  font: /'
