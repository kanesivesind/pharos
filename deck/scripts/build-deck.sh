#!/bin/bash
# Build the full presentation: Pharos' own Canva pages (1–9, 28, 29) + the rebuilt pages, in deck order.
#   scripts/build-deck.sh            -> exports/Pharos Wealth Partners - Presentation (draft).pdf
# Needs Google Chrome and poppler. CANVA_PDF can point at a newer export of their Canva doc.
set -euo pipefail
cd "$(dirname "$0")/.."

CANVA_PDF="${CANVA_PDF:-$HOME/Downloads/Pharos Wealth Partners (Designs)  (7).pdf}"
OUT="exports/Pharos Wealth Partners - Presentation (draft).pdf"

# Deck order. "canva:N" = page N of their Canva export, unchanged. Pharos picked p11 B (staircase)
# and p26 A (beacon) on Sept 29; the other layouts stay in slides/ but are out of the deck.
# p10 is rebuilt (fee table restyle + typo fixes) and replaces their Canva page 10.
ORDER=(
  canva:1 canva:2 canva:3 canva:4 canva:5 canva:6 canva:7 canva:8 canva:9
  p10-advisory-fees p11-fee-based-planning-b
  p12-power-of-the-portfolio p13-reporting-considerations p14-historical-dividend-rate
  p15-withdrawal-sequencing p16-asset-quilt p17-asset-quilt-continued
  p18-retirement-plan-design p19-sample-tax-planning p20-building-the-right-buckets
  p21-asset-allocation p22-asset-location-planning p23-time-weighted-asset-allocation
  p24-long-term-investment-approach p25-dynamic-asset-allocation
  p26-strategic-partners-a p27-our-capabilities
  canva:28 canva:29
  p30-planning-isnt-a-one-time-event p31-7-year-question
  p32-asking-the-right-questions p33-your-relationship-with-money
)

mkdir -p exports/canva
slides=(); parts=()
for item in "${ORDER[@]}"; do
  if [[ $item == canva:* ]]; then
    n=${item#canva:}; f=$(printf "exports/canva/p%02d-canva.pdf" "$n")
    pdfseparate -f "$n" -l "$n" "$CANVA_PDF" "$f"
    parts+=("$f")
  else
    slides+=("slides/$item.html"); parts+=("exports/pdf/$item.pdf")
  fi
done

OUT=_slides scripts/render.sh "${slides[@]}" > /dev/null && rm -f exports/_slides.pdf
pdfunite "${parts[@]}" "$OUT" 2> /dev/null
python3 scripts/check_text.py > /dev/null && echo "approved text check: ok" || echo "approved text check: FAILED (run scripts/check_text.py)"
echo "built -> $OUT ($(pdfinfo "$OUT" | awk '/^Pages/{print $2}') pages)"
