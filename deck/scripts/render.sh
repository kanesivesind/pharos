#!/bin/bash
# Render slide HTML files to PNG (1920x1080) and PDF (1440x810pt, same page size as the Canva export),
# then merge the PDFs in the order given.
#
#   scripts/render.sh slides/p11-*.html slides/p15-*.html     # renders these, merges to exports/deck.pdf
#   OUT=comps scripts/render.sh slides/*.html                 # merged file name -> exports/comps.pdf
#
# Needs Google Chrome and poppler (pdfunite). Run from the deck/ folder.
set -euo pipefail
cd "$(dirname "$0")/.."

CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT="${OUT:-deck}"
mkdir -p exports/png exports/pdf
pdfs=()

for f in "$@"; do
  name=$(basename "$f" .html)
  url="file://$PWD/$f"
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
    --force-device-scale-factor=1 --window-size=1920,1080 --virtual-time-budget=6000 \
    --screenshot="exports/png/$name.png" "$url" 2>/dev/null
  "$CHROME" --headless=new --disable-gpu --allow-file-access-from-files --no-pdf-header-footer \
    --virtual-time-budget=6000 --print-to-pdf="exports/pdf/$name.pdf" "$url" 2>/dev/null
  pdfs+=("exports/pdf/$name.pdf")
  echo "rendered $name"
done

if [ ${#pdfs[@]} -gt 1 ]; then
  pdfunite "${pdfs[@]}" "exports/$OUT.pdf"
  echo "merged -> exports/$OUT.pdf"
fi
