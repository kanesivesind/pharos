#!/usr/bin/env python3
"""Generate slides/p23-time-weighted-asset-allocation.html.

Pharos' Sept 29 feedback: nicer buckets, a vertical risk axis added to the time axis, buckets stepping
from lower to higher risk left to right, and the second half of each approved comment moved to the risk axis.
Run from deck/:  python3 scripts/make_p23.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAVY, NAVY_LT, FI, FI_LT = "#154a7c", "#3d71a6", "#a7bfd9", "#cddcec"

# ---- chart geometry (1920×1080 canvas) ----
AX_X, AX_Y = 340, 868          # axis origin
AX_TOP, AX_RIGHT = 318, 1812
PLOT_L = 372
COL = (AX_RIGHT - PLOT_L) / 4
BLOCK_H = [150, 222, 294, 366]   # step heights: lower -> higher risk
BK_W = 190                        # rendered bucket width
SC = BK_W / 200                   # viewBox is 200 wide
VB_TOP = -34

BUCKETS = [  # (years, name, mix, equity %)
    ("Years 1–3", "Cash &amp; Cash Equivalents", "0% Equity / 100% Fixed Income", 0),
    ("Years 4–8", "Equities &amp; Fixed Income", "40% Equity / 60% Fixed Income", 40),
    ("Years 9–14", "Equities &amp; Fixed Income", "70% Equity / 30% Fixed Income", 70),
    ("Years 15+", "Equities", "100% Equity / 0% Fixed Income", 100),
]

RIM_Y, RIM_RX, RIM_RY = 40, 86, 13
BOT_Y, BOT_RX = 184, 62
SURF_Y = 62

def rx(y): return RIM_RX - (RIM_RX - BOT_RX) * (y - RIM_Y) / (BOT_Y - RIM_Y)
def ry(y): return RIM_RY * rx(y) / RIM_RX

BODY = (f"M{100-RIM_RX} {RIM_Y} L{100-BOT_RX} {BOT_Y} A{BOT_RX} 9 0 0 0 {100+BOT_RX} {BOT_Y} "
        f"L{100+RIM_RX} {RIM_Y} A{RIM_RX} {RIM_RY} 0 0 1 {100-RIM_RX} {RIM_Y} Z")

def layer(y, color):
    r, e = rx(y), ry(y)
    return (f'<path d="M0 {y:.1f} L{100-r:.1f} {y:.1f} A{r:.1f} {e:.1f} 0 0 0 {100+r:.1f} {y:.1f} '
            f'L200 {y:.1f} L200 220 L0 220 Z" fill="{color}"/>')

def bucket(i, equity):
    cid = f"b{i}"
    depth = BOT_Y + 6 - SURF_Y
    y_b = SURF_Y + depth * equity / 100
    top_col, surf_col = (NAVY, NAVY_LT) if equity else (FI, FI_LT)
    layers = layer(SURF_Y, top_col)
    if 0 < equity < 100:
        layers += layer(y_b, FI)
    labels = []
    if equity:
        labels.append(((SURF_Y + (y_b if equity < 100 else BOT_Y)) / 2 + 9, f"{equity}%", "#fff"))
    if equity < 100:
        labels.append((((y_b if equity else SURF_Y) + BOT_Y) / 2 + 11, f"{100-equity}%", NAVY))
    text = "".join(f'<text x="100" y="{y:.1f}" text-anchor="middle" fill="{c}" style="font:700 23px var(--body)">{t}</text>'
                   for y, t, c in labels)
    h = 220 - VB_TOP
    return f'''<svg class="bk" width="{BK_W}" height="{h*SC:.0f}" viewBox="0 {VB_TOP} 200 {h}" aria-hidden="true">
      <defs>
        <clipPath id="{cid}"><path d="{BODY}"/></clipPath>
        <linearGradient id="{cid}s" x1="0" x2="1" y1="0" y2="0">
          <stop offset="0" stop-color="#0f3a64" stop-opacity=".30"/><stop offset=".16" stop-color="#0f3a64" stop-opacity="0"/>
          <stop offset=".3" stop-color="#fff" stop-opacity=".30"/><stop offset=".46" stop-color="#fff" stop-opacity="0"/>
          <stop offset=".8" stop-color="#0f3a64" stop-opacity=".06"/><stop offset="1" stop-color="#0f3a64" stop-opacity=".30"/>
        </linearGradient>
      </defs>
      <path d="M{100-RIM_RX+4} {RIM_Y+8} C 22 -34, 178 -34, {100+RIM_RX-4} {RIM_Y+8}" fill="none" stroke="{NAVY}" stroke-width="4" stroke-linecap="round"/>
      <ellipse cx="100" cy="{RIM_Y}" rx="{RIM_RX}" ry="{RIM_RY}" fill="#d3deea"/>
      <path d="{BODY}" fill="#fff"/>
      <g clip-path="url(#{cid})">{layers}
        <ellipse cx="100" cy="{SURF_Y}" rx="{rx(SURF_Y):.1f}" ry="{ry(SURF_Y):.1f}" fill="{surf_col}"/>
        <rect x="0" y="0" width="200" height="220" fill="url(#{cid}s)"/>
      </g>
      {text}
      <path d="{BODY}" fill="none" stroke="{NAVY}" stroke-width="3.2" stroke-linejoin="round"/>
      <ellipse cx="100" cy="{RIM_Y}" rx="{RIM_RX}" ry="{RIM_RY}" fill="none" stroke="{NAVY}" stroke-width="6"/>
      <ellipse cx="100" cy="{RIM_Y}" rx="{RIM_RX-3.5}" ry="{RIM_RY-3}" fill="none" stroke="#7fa3c8" stroke-width="1.4"/>
      <circle cx="{100-RIM_RX+4}" cy="{RIM_Y+8}" r="5.5" fill="{NAVY}"/><circle cx="{100+RIM_RX-4}" cy="{RIM_Y+8}" r="5.5" fill="{NAVY}"/>
    </svg>'''

units, arrows, rims = [], [], []
for i, (yrs, name, mix, eq) in enumerate(BUCKETS):
    cx = PLOT_L + COL * (i + .5)
    top = AX_Y - BLOCK_H[i]
    bk_top = top - 10 - (BOT_Y + 9 - VB_TOP) * SC
    rims.append((cx, bk_top + (RIM_Y - VB_TOP) * SC))
    units.append(f'''  <div class="step s{i}" style="left:{PLOT_L + COL*i + 10:.0f}px; width:{COL - 20:.0f}px; top:{top}px; height:{BLOCK_H[i]}px">
    <p class="step__yrs">{yrs}</p>
    <p class="step__name">{name}</p>
    <p class="step__mix">{mix}</p>
  </div>
  <div class="bkw" style="left:{cx - BK_W/2:.0f}px; top:{bk_top:.0f}px">
    {bucket(i, eq)}
  </div>''')

# refill arrows: each longer-horizon bucket tops up the one before it (right to left, downhill)
for i in range(3):
    (x0, y0), (x1, y1) = rims[i + 1], rims[i]
    sx, sy = x0 - 104, y0 - 2
    ex, ey = x1 + 96, y1 - 34
    arrows.append(f'<path d="M{sx:.0f} {sy:.0f} C {sx-40:.0f} {sy-70:.0f}, {ex+40:.0f} {ey-80:.0f}, {ex:.0f} {ey:.0f}" marker-end="url(#mg)"/>')

html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>p23 · Time Weighted Asset Allocation</title>
<link rel="stylesheet" href="../css/deck.css">
<!-- generated by scripts/make_p23.py — edit that, not this file -->
<style>
  .lede {{ max-width: 1300px; }}
  .ov {{ position: absolute; inset: 0; }}
  .ov .refill path {{ fill: none; stroke: var(--gold); stroke-width: 3; stroke-linecap: round; }}

  /* steps: height = risk; each bucket stands on its step */
  .step {{ position: absolute; border-top: 3px solid var(--gold); text-align: center; padding: 20px 14px 0; }}
  .s0 {{ background: #f3f6f9; }} .s1 {{ background: #eef2f7; }} .s2 {{ background: #e8eef5; }} .s3 {{ background: #e2e9f2; }}
  .step p {{ margin: 0; }}
  .step__yrs {{ font: 700 14px/1 var(--label); letter-spacing: .22em; text-transform: uppercase; color: #b8913c; margin-bottom: 11px !important; }}
  .step__name {{ font-family: var(--display); font-weight: 900; font-variation-settings: "opsz" 60; font-size: 24px; line-height: 1.15;
                letter-spacing: -0.01em; color: var(--navy); margin-bottom: 7px !important; }}
  .step__mix {{ font: 400 17px/1.3 var(--body); color: var(--ink-soft); }}
  .bkw {{ position: absolute; }}
  .bk {{ display: block; }}

  /* axes */
  .ax {{ position: absolute; margin: 0; }}
  .ax b {{ display: block; font: 700 13.5px/1.2 var(--label); letter-spacing: .2em; text-transform: uppercase; color: var(--navy); }}
  .ax span {{ display: block; font: 400 17px/1.35 var(--body); color: var(--ink-soft); margin-top: 7px; text-wrap: balance; }}
  .ax--hi, .ax--lo {{ left: var(--margin); width: {AX_X - 22 - 108}px; text-align: right; }}
  .ax--hi {{ top: {AX_TOP - 2}px; }}
  .ax--lo {{ bottom: {1080 - AX_Y - 4}px; }}
  .ax--early, .ax--late {{ top: {AX_Y + 16}px; }}
  .ax--early {{ left: {AX_X}px; }}
  .ax--late {{ right: var(--margin); text-align: right; }}

  .legend {{ position: absolute; left: {PLOT_L + 10}px; top: {AX_TOP + 6}px; display: flex; gap: 28px; font: 400 17px/1 var(--body); color: var(--ink-soft); }}
  .legend span {{ display: inline-flex; align-items: center; gap: 10px; }}
  .legend i {{ width: 18px; height: 18px; display: inline-block; }}
</style>
</head>
<body>
<section class="slide">

  <header class="hd">
    <p class="eyebrow">Distribution Planning</p>
    <h1 class="title">Time Weighted Asset Allocation</h1>
    <p class="lede">Assigning every dollar in your portfolio to the appropriate level of risk, according to your specific time horizons and individual plan.</p>
  </header>

  <div class="legend"><span><i style="background:{NAVY}"></i>Equity</span><span><i style="background:{FI}"></i>Fixed Income</span></div>

  <svg class="ov" width="1920" height="1080" viewBox="0 0 1920 1080" aria-hidden="true">
    <defs>
      <marker id="mg" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4.5" markerHeight="4.5" orient="auto-start-reverse"><path d="M1 1 L8 5 L1 9" fill="none" stroke="#d0ad5c" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></marker>
      <linearGradient id="gx" gradientUnits="userSpaceOnUse" x1="{AX_X}" y1="0" x2="{AX_RIGHT}" y2="0"><stop offset="0" stop-color="{FI}"/><stop offset="1" stop-color="{NAVY}"/></linearGradient>
      <linearGradient id="gy" gradientUnits="userSpaceOnUse" x1="0" y1="{AX_Y}" x2="0" y2="{AX_TOP}"><stop offset="0" stop-color="{FI}"/><stop offset="1" stop-color="{NAVY}"/></linearGradient>
    </defs>
    <g class="refill">{"".join(arrows)}</g>
    <line x1="{AX_X}" y1="{AX_Y}" x2="{AX_RIGHT - 4}" y2="{AX_Y}" stroke="url(#gx)" stroke-width="4" stroke-linecap="round"/>
    <path d="M{AX_RIGHT - 14} {AX_Y - 10} L{AX_RIGHT - 2} {AX_Y} L{AX_RIGHT - 14} {AX_Y + 10}" fill="none" stroke="{NAVY}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
    <line x1="{AX_X}" y1="{AX_Y}" x2="{AX_X}" y2="{AX_TOP + 4}" stroke="url(#gy)" stroke-width="4" stroke-linecap="round"/>
    <path d="M{AX_X - 10} {AX_TOP + 14} L{AX_X} {AX_TOP + 2} L{AX_X + 10} {AX_TOP + 14}" fill="none" stroke="{NAVY}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
  </svg>

{chr(10).join(units)}

  <p class="ax ax--hi"><b>Higher risk</b><span>exposure to the market to outpace inflation risk</span></p>
  <p class="ax ax--lo"><b>Lower risk</b><span>safer options less market risk</span></p>
  <p class="ax ax--early"><b>Money spent earlier</b></p>
  <p class="ax ax--late"><b>Money spent later</b></p>

  <footer class="band">
    <img class="band__logo" src="../assets/brand/pharos-lockup-white.png" alt="Pharos Wealth Partners">
    <span class="band__nm">Northwestern Mutual</span>
  </footer>
</section>
</body>
</html>
'''
(ROOT / "slides/p23-time-weighted-asset-allocation.html").write_text(html)
print("wrote slides/p23-time-weighted-asset-allocation.html")
