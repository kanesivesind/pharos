"""Warm only the sunlit highlights of the 05 plate (a luminance-masked grade), so the morning light reads gold
while the greige wall behind the speaker stays neutral (that neutrality keeps blonde hair separate).
Run from zoom-backgrounds/:  python scripts/grade_plate.py"""
from PIL import Image
import numpy as np
im = np.asarray(Image.open("assets/gen/morning-light-03.png").convert("RGB")).astype(float) / 255
lum = im @ [0.2126, 0.7152, 0.0722]
m = np.clip((lum - 0.72) / 0.18, 0, 1)[..., None]          # 0 on the wall, 1 in the sun patches
out = im * (1 - m * np.array([0.0, 0.035, 0.12]))          # pull blue/green out of the highlights -> soft gold
Image.fromarray((out * 255).round().astype("uint8")).save("assets/gen/morning-light-03-graded.jpg", quality=95)
