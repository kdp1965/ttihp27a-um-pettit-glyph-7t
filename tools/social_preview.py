#!/usr/bin/env python3
"""social_preview.py - docs/social_preview.svg (1280 x 640, dark) around docs/layout.png
   (.venv-tt/bin/python tools/layout_png.py <the run's GDS> docs/layout.png, klayout's module).
   rsvg-convert -w 1280 docs/social_preview.svg -o docs/social_preview.png"""
import base64
import math
import os

DOCS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs")
img = base64.b64encode(open(os.path.join(DOCS, "layout.png"), "rb").read()).decode()


# The Glyph face at 12:00, as docs/modes.png draws it: the case, the hour
# hexagon and the minute hexagon with corners at 3 and 9 o'clock, a spoke at
# each corner (the odd hours) between the case and the hour hexagon and between
# the two hexagons, the four single-minute stripes at 45 degrees in the centre.
# 12 lights the sides at 10, 12 and 2 and the spokes at 9 and 3 of both rings.
def hexagon(cx, cy, r):
    return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(0, 360, 60)]


def face(cx, cy, r_case, r_hour, r_min):
    dim, lit, case = "#243461", "#9cc0ff", "#2b3a66"
    out = []

    def line(p, q, color, w):
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f" stroke-linecap="round"/>' % (*p, *q, color, w))

    v = hexagon(cx, cy, r_case)
    for i in range(6):
        line(v[i], v[(i + 1) % 6], case, 7)
    for r in (r_hour, r_min):
        v = hexagon(cx, cy, r)
        for i in range(6):
            # the sides from 180 to 240, 240 to 300 and 300 to 0 degrees are the ones at 10, 12 and 2 o'clock
            lit_side = i in (3, 4, 5)
            line(v[i], v[(i + 1) % 6], lit if lit_side else dim, 5 if lit_side else 2.5)
    for k in range(6):
        a = math.radians(k * 60)
        d = (math.cos(a), math.sin(a))
        lit_spoke = k in (0, 3)
        for r0, r1 in ((r_hour + 5, r_case - 5), (r_min + 5, r_hour - 5)):
            line((cx + r0 * d[0], cy + r0 * d[1]), (cx + r1 * d[0], cy + r1 * d[1]), lit if lit_spoke else dim, 4.5 if lit_spoke else 2)
    s2 = math.sqrt(0.5)
    for offset, half in ((-10.5, 5), (-3.5, 9), (3.5, 9), (10.5, 5)):
        mx, my = cx + offset * s2, cy + offset * s2
        line((mx - half * s2, my + half * s2), (mx + half * s2, my - half * s2), dim, 2.5)
    glow = '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#faceglow)"/>' % (cx, cy, r_case * 1.3)
    return glow + "".join(out)


# the two bars: the same design in the PDK's cells and in the 7T cells
def bar(y, label, pct, color):
    w = 300 * pct / 100
    return ('<text x="440" y="%d" class="m" font-size="15" fill="#aab6d3">%s</text>'
            '<rect x="440" y="%d" width="300" height="14" rx="7" fill="#101a33" stroke="#2a3a66"/>'
            '<rect x="440" y="%d" width="%.0f" height="14" rx="7" fill="%s"/>'
            '<text x="%d" y="%d" class="m b" font-size="16" fill="#ffffff">%d%%</text>'
            % (y - 10, label, y, y, w, color, 440 + w + 12, y + 12, pct))


W, H = 352, 270            # the layout, 202.08 x 154.98 um
X, Y = 846, 98
svg = """<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1280" height="640" viewBox="0 0 1280 640">
<defs>
  <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#141c33" stroke-width="1"/></pattern>
  <radialGradient id="glowR" cx="78%%" cy="34%%" r="42%%"><stop offset="0" stop-color="#1c2f6e" stop-opacity=".75"/><stop offset="1" stop-color="#070a14" stop-opacity="0"/></radialGradient>
  <radialGradient id="glowB" cx="0%%" cy="100%%" r="45%%"><stop offset="0" stop-color="#14323a" stop-opacity=".7"/><stop offset="1" stop-color="#070a14" stop-opacity="0"/></radialGradient>
  <radialGradient id="faceglow"><stop offset="0" stop-color="#2b4fb8" stop-opacity=".45"/><stop offset="1" stop-color="#070a14" stop-opacity="0"/></radialGradient>
  <linearGradient id="title" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".5" stop-color="#cfe0ff"/><stop offset="1" stop-color="#9fe8c8"/></linearGradient>
  <style>.s{font-family:'Helvetica Neue',Helvetica,Arial,sans-serif} .m{font-family:Menlo,'SF Mono',Monaco,monospace} .b{font-weight:bold}</style>
</defs>
<rect width="1280" height="640" fill="#070a14"/>
<rect width="1280" height="640" fill="url(#grid)" opacity=".6"/>
<rect width="1280" height="640" fill="url(#glowR)"/>
<rect width="1280" height="640" fill="url(#glowB)"/>

<text x="72" y="80" class="m b" font-size="17" fill="#8fb4ff" letter-spacing="3.5">TINY TAPEOUT · IHP SG13CMOS5L · SEVEN-TRACK CELLS</text>
<text x="70" y="182" class="s b" font-size="72" fill="url(#title)" letter-spacing="-1.5">Glyph VGA Clock</text>
<rect x="672" y="130" width="82" height="52" rx="12" fill="#0f2a22" stroke="#3ddc84" stroke-width="2"/><text x="713" y="167" class="m b" font-size="28" text-anchor="middle" fill="#3ddc84">7T</text>
<text x="72" y="236" class="s" font-size="26" fill="#d5dcec">The hexagonal Glyph watch face on a VGA monitor,</text>
<text x="72" y="270" class="s" font-size="26" fill="#d5dcec">hardened on <tspan class="b" fill="#ffffff">Michael Bell's seven-track cell library</tspan></text>

<g class="m b" font-size="16">
  <rect x="72" y="310" width="176" height="40" rx="9" fill="#101a33" stroke="#2a3a66"/><text x="86" y="336" xml:space="preserve"><tspan fill="#8fb4ff">40</tspan><tspan fill="#aab6d3"> library cells</tspan></text>
  <rect x="258" y="310" width="192" height="40" rx="9" fill="#101a33" stroke="#2a3a66"/><text x="272" y="336" xml:space="preserve"><tspan fill="#8fb4ff">61%%</tspan><tspan fill="#aab6d3"> of a 1x1 tile</tspan></text>
  <rect x="460" y="310" width="188" height="40" rx="9" fill="#101a33" stroke="#2a3a66"/><text x="474" y="336" xml:space="preserve"><tspan fill="#8fb4ff">640×480</tspan><tspan fill="#aab6d3"> at 60 Hz</tspan></text>
  <rect x="658" y="310" width="150" height="40" rx="9" fill="#101a33" stroke="#2a3a66"/><text x="672" y="336" xml:space="preserve"><tspan fill="#8fb4ff">25 MHz</tspan><tspan fill="#aab6d3"> clock</tspan></text>
</g>

<rect x="%(fx)d" y="%(fy)d" width="%(fw)d" height="%(fh)d" rx="18" fill="#141d38" stroke="#2c3d70" stroke-width="2"/>
<rect x="%(bx)d" y="%(by)d" width="%(bw)d" height="%(bh)d" rx="6" fill="#05070f"/>
<image x="%(x)d" y="%(y)d" width="%(w)d" height="%(h)d" preserveAspectRatio="none" xlink:href="data:image/png;base64,%(img)s"/>
<text x="%(cx)d" y="%(cy)d" class="m" font-size="15" text-anchor="middle" xml:space="preserve"><tspan class="b" fill="#c9d6ff">the whole design</tspan><tspan fill="#7c88a3"> · 202 × 155 µm · Calvin top left</tspan></text>

%(face)s

<text x="440" y="458" class="m b" font-size="15" fill="#8fb4ff" letter-spacing="2">THE SAME DESIGN, TWO CELL LIBRARIES</text>
%(bars)s

<text x="72" y="611" class="m b" font-size="15" fill="#c3cde0">github.com/kdp1965/ttihp27a-um-pettit-glyph-7t</text>
<text x="1208" y="611" class="m" font-size="15" text-anchor="end" xml:space="preserve"><tspan fill="#7c88a3">the cells: </tspan><tspan class="b" fill="#e6ecf8">github.com/MichaelBell/ihp-cmos5l-7t</tspan></text>
</svg>
""" % dict(img=img, x=X, y=Y, w=W, h=H, fx=X - 22, fy=Y - 22, fw=W + 44, fh=H + 44,
           bx=X - 8, by=Y - 8, bw=W + 16, bh=H + 16, cx=X + W // 2, cy=Y + H + 56,
           face=face(250, 486, 92, 60, 30),
           bars=bar(490, "the PDK's cells (sg13cmos5l)", 91, "#4f6bd8") + bar(550, "the seven-track cells (sg13cmos5l7t)", 61, "#3ddc84"))
open(os.path.join(DOCS, "social_preview.svg"), "w").write(svg)
print("docs/social_preview.svg")
