#!/bin/bash
# Render each background to a 1920x1080 PNG + JPG (Zoom/Teams: 16:9, 1920x1080, under 5 MB),
# plus a preview with a stand-in speaker composited on top (previews/ is for review only, not delivery).
set -euo pipefail
cd "$(dirname "$0")"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PY="${PY:-python3}"   # needs Pillow
mkdir -p exports previews
for f in backgrounds/*.html; do
  name=$(basename "$f" .html)
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
    --force-device-scale-factor=1 --window-size=1920,1200 --virtual-time-budget=6000 \
    --screenshot="exports/$name.png" "file://$PWD/$f" 2>/dev/null
  echo "rendered $name"
done
"$PY" - <<'PYEOF'
from pathlib import Path
from PIL import Image
person = Image.open("assets/preview-person.png")
s = 0.85  # typical laptop-webcam framing: a little more headroom than the stand-in photo
person = person.resize((round(1920*s), round(1080*s)), Image.LANCZOS)
for png in sorted(Path("exports").glob("*.png")):
    bg = Image.open(png).convert("RGB").crop((0, 0, 1920, 1080))  # window is taller than the frame: headless Chrome loses ~60px to UI
    bg.save(png)
    bg.save(png.with_suffix(".jpg"), quality=92, subsampling=0)
    pv = bg.copy(); pv.paste(person, ((1920-person.width)//2, 1080-person.height), person)
    pv.save(Path("previews")/f"{png.stem}.jpg", quality=88)
PYEOF
ls -la exports
