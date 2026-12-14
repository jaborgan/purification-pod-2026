#!/usr/bin/env python3
"""A1 portrait (594x841 mm) research poster — 'Water Remembers / The Purification
Sleeping Pod'. One layout, two vector backends: PDF (deliverable) + SVG (web view).
Palette: green #149952, salmon-fuchsia #E63763, black #0D0D0D on white."""

from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.units import mm as MM
from reportlab.lib.colors import Color
from reportlab.pdfgen import canvas as rl_canvas

W, H = 594.0, 841.0
M = 14.0
GREEN = (0.078, 0.600, 0.322)
FUCHS = (0.902, 0.216, 0.388)
BLACK = (0.051, 0.051, 0.051)
WHITE = (1.0, 1.0, 1.0)

def tint(c, f):
    return tuple(round(cc + (1 - cc) * f, 3) for cc in c)
GREEN_T = tint(GREEN, 0.85)
GREEN_M = tint(GREEN, 0.45)
GRAY = tint(BLACK, 0.55)

def blend(c1, c2, f):
    return tuple(round(a + (b - a) * f, 3) for a, b in zip(c1, c2))

PT = 1 / 0.352778
F_B, F_R, F_I = "Helvetica-Bold", "Helvetica", "Helvetica-Oblique"

# ------------------------------------------------------------- backends ---
class PDF:
    def __init__(self, path):
        self.c = rl_canvas.Canvas(path, pagesize=(W * MM, H * MM))
        self.c.setTitle("Water Remembers - The Purification Sleeping Pod")
    def _col(self, c):
        return Color(*c)
    def rect(self, x, y, w, h, fill=None, stroke=None, lw=0.5, rx=None, dash=None):
        c = self.c
        y0 = H - (y + h)
        if fill: c.setFillColor(self._col(fill))
        if stroke: c.setStrokeColor(self._col(stroke)); c.setLineWidth(lw)
        if dash: c.setDash(*dash)
        if fill and not stroke: c.setStrokeAlpha(0)
        if rx:
            c.roundRect(x * MM, y0 * MM, w * MM, h * MM, rx * MM,
                        stroke=1 if stroke else 0, fill=1 if fill else 0)
        else:
            c.rect(x * MM, y0 * MM, w * MM, h * MM,
                   stroke=1 if stroke else 0, fill=1 if fill else 0)
        c.setDash()
    def line(self, x1, y1, x2, y2, stroke=BLACK, lw=0.5, dash=None):
        c = self.c
        c.setStrokeColor(self._col(stroke)); c.setLineWidth(lw)
        if dash: c.setDash(*dash)
        c.line(x1 * MM, (H - y1) * MM, x2 * MM, (H - y2) * MM)
        c.setDash()
    def poly(self, pts, stroke=BLACK, lw=0.5, close=False, fill=None, dash=None):
        c = self.c
        p = c.beginPath()
        p.moveTo(pts[0][0] * MM, (H - pts[0][1]) * MM)
        for x, y in pts[1:]:
            p.lineTo(x * MM, (H - y) * MM)
        if close: p.close()
        if fill: c.setFillColor(self._col(fill))
        if stroke:
            c.setStrokeColor(self._col(stroke)); c.setLineWidth(lw)
        if dash: c.setDash(*dash)
        c.drawPath(p, stroke=1 if stroke else 0, fill=1 if fill else 0)
        c.setDash()
    def circle(self, cx, cy, r, fill=None, stroke=None, lw=0.5):
        c = self.c
        if fill: c.setFillColor(self._col(fill))
        if stroke: c.setStrokeColor(self._col(stroke)); c.setLineWidth(lw)
        c.circle(cx * MM, (H - cy) * MM, r * MM,
                 stroke=1 if stroke else 0, fill=1 if fill else 0)
    def text(self, x, y, s, size, font=F_R, color=BLACK, align="l"):
        c = self.c
        c.setFillColor(self._col(color)); c.setFont(font, size)
        yp = (H - y) * MM
        if align == "c": c.drawCentredString(x * MM, yp, s)
        elif align == "r": c.drawRightString(x * MM, yp, s)
        else: c.drawString(x * MM, yp, s)
    def save(self):
        self.c.showPage(); self.c.save()

class SVG:
    def __init__(self):
        self.o = []
    def rect(self, x, y, w, h, fill=None, stroke=None, lw=0.5, rx=None, dash=None):
        f = f'fill="rgb({int(fill[0]*255)},{int(fill[1]*255)},{int(fill[2]*255)})"' if fill else 'fill="none"'
        s = f'stroke="rgb({int(stroke[0]*255)},{int(stroke[1]*255)},{int(stroke[2]*255)})" stroke-width="{lw}"' if stroke else 'stroke="none"'
        d = f' stroke-dasharray="{dash[0]} {dash[1]}"' if dash else ""
        r = f' rx="{rx}"' if rx else ""
        self.o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" {f} {s}{d}{r}/>')
    def line(self, x1, y1, x2, y2, stroke=BLACK, lw=0.5, dash=None):
        self.poly([(x1, y1), (x2, y2)], stroke=stroke, lw=lw, dash=dash)
    def poly(self, pts, stroke=None, lw=0.5, close=False, fill=None, dash=None):
        d = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        f = f'fill="rgb({int(fill[0]*255)},{int(fill[1]*255)},{int(fill[2]*255)})"' if fill else 'fill="none"'
        s = f'stroke="rgb({int(stroke[0]*255)},{int(stroke[1]*255)},{int(stroke[2]*255)})" stroke-width="{lw}" stroke-linejoin="round" stroke-linecap="round"' if stroke else 'stroke="none"'
        dd = f' stroke-dasharray="{dash[0]} {dash[1]}"' if dash else ""
        tag = "polygon" if close else "polyline"
        self.o.append(f'<{tag} points="{d}" {f} {s}{dd}/>')
    def circle(self, cx, cy, r, fill=None, stroke=None, lw=0.5):
        f = f'fill="rgb({int(fill[0]*255)},{int(fill[1]*255)},{int(fill[2]*255)})"' if fill else 'fill="none"'
        s = f'stroke="rgb({int(stroke[0]*255)},{int(stroke[1]*255)},{int(stroke[2]*255)})" stroke-width="{lw}"' if stroke else 'stroke="none"'
        self.o.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" {f} {s}/>')
    def text(self, x, y, s, size, font=F_R, color=BLACK, align="l"):
        ff = {"Helvetica-Bold": "Arial, 'DejaVu Sans', sans-serif",
              "Helvetica": "Arial, 'DejaVu Sans', sans-serif",
              "Helvetica-Oblique": "Arial, 'DejaVu Sans', sans-serif"}[font]
        weight = ' font-weight="bold"' if font == F_B else (' font-style="italic"' if font == F_I else "")
        a = {"l": "start", "c": "middle", "r": "end"}[align]
        col = f'rgb({int(color[0]*255)},{int(color[1]*255)},{int(color[2]*255)})'
        esc = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.o.append(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{ff}"{weight} '
                      f'font-size="{size/2.83465:.2f}" fill="{col}" text-anchor="{a}">{esc}</text>')
    def save(self, path):
        body = "\n".join(self.o)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
               f'width="{W}mm" height="{H}mm">\n<title>Water Remembers — The Purification Sleeping Pod</title>\n'
               f'<rect width="{W}" height="{H}" fill="white"/>\n{body}\n</svg>')
        open(path, "w").write(svg)

# ------------------------------------------------------------- helpers ----
def wrap(s, font, size, max_mm):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if stringWidth(t, font, size) / MM <= max_mm:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def para(b, x, y, s, size, max_mm, font=F_R, color=BLACK, leading=None, align="l"):
    leading = leading or size * 1.25 / MM
    for ln in wrap(s, font, size, max_mm):
        b.text(x, y, ln, size, font=font, color=color, align=align)
        y += leading
    return y

def runs_line(b, x, y, runs, align="l"):
    total = sum(stringWidth(t, f, s) / MM for t, f, s, _ in runs)
    if align == "c": x -= total / 2
    elif align == "r": x -= total
    for t, f, s, col in runs:
        b.text(x, y, t, s, font=f, color=col)
        x += stringWidth(t, f, s) / MM

def arrow(b, pts, color=FUCHS, lw=0.9, head=2.4, dash=None):
    b.poly(pts, stroke=color, lw=lw, dash=dash)
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    for da in (2.6, -2.6):
        b.line(x2, y2, x2 - head * math.cos(ang + da), y2 - head * math.sin(ang + da),
               stroke=color, lw=lw)

def chip(b, x, y, w, h, num, lead, body, size=8.5, colw=None):
    colw = colw or (w - 14)
    b.rect(x, y, w, h, fill=WHITE, stroke=BLACK, lw=0.55, rx=2.5)
    b.circle(x + 7, y + h / 2, 4.4, fill=FUCHS)
    b.text(x + 7, y + h / 2 + 1.6, str(num), 9, font=F_B, color=WHITE, align="c")
    yy = y + h / 2 - 2.2 if len(wrap(lead + " " + body, F_R, size, colw)) <= 2 else y + 6.4
    runs_line(b, x + 14, yy, [(lead + " ", F_B, size, BLACK)])
    para(b, x + 14, yy + size * 1.25 / MM, body, size, colw, leading=size * 1.22 / MM)

def callout(b, n, cx, cy, leader, label_x, label_y, lead, sub, sub_w, align="l"):
    b.circle(cx, cy, 4.6, fill=FUCHS)
    b.text(cx, cy + 1.7, str(n), 9, font=F_B, color=WHITE, align="c")
    b.poly([leader[0]] if len(leader) == 1 else leader, stroke=FUCHS, lw=0.5)
    b.text(label_x, label_y, lead, 9, font=F_B, color=BLACK, align=align)
    para(b, label_x, label_y + 3.6, sub, 8, sub_w, font=F_R, color=BLACK, leading=3.2)

# =============================================================== layout ===
def draw(b):
    # ---------------------------------------------------------- A headline
    b.rect(M, 16, 386, 62, fill=None, stroke=None)
    b.text(M, 48, "WATER REMEMBERS.", 50, font=F_B, color=BLACK)
    b.text(M, 66, "SLEEP INSIDE THE LOOP THAT FEEDS YOU", 23, font=F_B, color=GREEN)
    b.text(M, 78, "A purification sleeping pod for the Chinampa Future — detox by kinship, not control.",
           11.5, font=F_I, color=BLACK)
    # team block
    b.rect(410, 20, 170, 22, fill=BLACK, rx=4)
    b.text(495, 29.5, "TEAM — GABRIEL · MISHELLE · ELENI", 11, font=F_B, color=WHITE, align="c")
    b.text(495, 38.5, "SPECULATIVE DESIGN STUDIO 2026", 7.5, font=F_R, color=WHITE, align="c")
    # palette legend
    for i, (col, lab) in enumerate([(GREEN, "regenerative flow"), (FUCHS, "toxic / critical"), (BLACK, "structure")]):
        bx = 410 + i * 58
        b.circle(bx + 3, 51.5, 2.6, fill=col)
        b.text(bx + 8, 53.2, lab, 6.4, font=F_R, color=GRAY)
    b.line(M, 90, W - M, 90, stroke=GREEN, lw=1.4)

    # ---------------------------------------------------------- B hero
    b.rect(M, 96, W - 2 * M, 372, stroke=BLACK, lw=1.0)
    b.rect(M, 96, W - 2 * M, 15, fill=GREEN)
    b.text(M + 4, 106.5, "B · HERO ARTIFACT — THE PURIFICATION SLEEPING POD · ANNOTATED BLUEPRINT",
           12.5, font=F_B, color=WHITE)

    fl = 432
    b.line(26, fl, 566, fl, stroke=BLACK, lw=1.0)
    # backdrop dome (dashed structure)
    b.poly([(120, fl), (120, 372), (150, 340), (200, 318), (260, 310)], stroke=tint(BLACK, 0.45), lw=0.5, dash=[2.2, 2.2])
    b.text(120, 366, "dome habitat", 6.8, font=F_R, color=GRAY)

    # ---- intake stack
    sx, sw, sy, bh = 58, 44, 240, 32
    layers = [("nopal mash", GREEN_T), ("cilantro", WHITE), ("charcoal", BLACK),
              ("sand", GREEN_T), ("gravel", WHITE), ("river stone", GREEN_T)]
    b.rect(sx, sy, sw, bh * 6, fill=WHITE, stroke=BLACK, lw=0.9)
    for i, (lab, fc) in enumerate(layers):
        y0 = sy + i * bh
        b.rect(sx + 1, y0 + 1, sw - 2, bh - 2, fill=fc)
        if fc == BLACK:
            pass
        b.text(sx - 3, y0 + bh / 2 + 1.5, lab, 7, font=F_R, color=BLACK, align="r")
        b.line(sx - 2, y0 + bh / 2, sx, y0 + bh / 2, stroke=BLACK, lw=0.4)
    b.text(sx + sw / 2, sy - 22, "lake", 7.5, font=F_B, color=BLACK, align="c")
    b.text(sx + sw / 2, sy - 15, "water in", 7.5, font=F_B, color=BLACK, align="c")
    arrow(b, [(sx + sw / 2, sy - 11), (sx + sw / 2, sy - 1)], color=FUCHS, lw=1.0)
    arrow(b, [(sx + sw, sy + 6), (232, sy + 6)], color=GREEN, lw=1.1)
    b.text(168, sy + 1.5, "filtered intake", 7, font=F_R, color=BLACK, align="c")

    # ---- pod
    px, py, pw, ph = 235, 190, 150, 230
    b.rect(px, py, pw, ph, fill=WHITE, stroke=BLACK, lw=1.3, rx=58)
    # membrane band
    b.rect(px + 8, 205, pw - 16, 23, fill=tint(FUCHS, 0.82), stroke=BLACK, lw=0.6)
    for i in range(12):
        x0 = px + 12 + i * 11
        b.line(x0, 227, x0 + 6, 206, stroke=FUCHS, lw=0.5)
    for i in range(9):
        b.circle(px + 16 + i * 14, 216.5, 1.1, fill=BLACK)
    # algae liquid
    import math
    wave = [(px + 8 + i * (pw - 16) / 24, 272 + 2.2 * math.sin(i * 1.05)) for i in range(25)]
    b.poly(wave + [(px + pw - 8, 392), (px + 8, 392)], stroke=None, fill=GREEN_T, close=True)
    b.poly(wave, stroke=GREEN, lw=0.9)
    # sleeper
    b.circle(300, 332, 7, fill=WHITE, stroke=BLACK, lw=1.2)
    b.poly([(307, 334), (352, 328)], stroke=BLACK, lw=1.4)
    b.poly([(325, 331), (331, 346)], stroke=BLACK, lw=1.2)
    b.poly([(352, 328), (363, 343)], stroke=BLACK, lw=1.2)
    b.poly([(299, 325), (296, 318)], stroke=BLACK, lw=1.0)
    # bubbles
    for bx, by in [(272, 362), (286, 347), (332, 357), (350, 342)]:
        b.circle(bx, by, 2.4, stroke=FUCHS, lw=0.7)
    # oxygen arrows
    for ax in (265, 335):
        arrow(b, [(ax, 268), (ax, 250)], color=GREEN, lw=0.9, head=2.0)
    b.text(300, 247, "O2 → headspace", 7.5, font=F_B, color=GREEN, align="c")
    # cilantro bed
    for i in range(6):
        x0 = 255 + i * 22
        b.poly([(x0, 404), (x0, 395), (x0 - 3, 392)], stroke=GREEN, lw=1.0)
        b.poly([(x0, 404), (x0, 395), (x0 + 3, 392)], stroke=GREEN, lw=1.0)
    # settling cone + sump
    b.poly([(285, 405), (297, 418)], stroke=BLACK, lw=0.9)
    b.poly([(315, 405), (303, 418)], stroke=BLACK, lw=0.9)
    b.rect(293, 418, 14, 11, fill=WHITE, stroke=BLACK, lw=0.9)
    for dx in (296.5, 300.5, 304.5):
        b.circle(dx, 423.5, 1.1, fill=FUCHS)
    # nopal ring
    for nx in (250, 300, 350):
        b.circle(nx, 414, 6.5, fill=WHITE, stroke=BLACK, lw=0.9)
        b.poly([(nx - 2, 409), (nx - 2, 406)], stroke=BLACK, lw=0.6)
        b.poly([(nx + 2, 409), (nx + 2, 406)], stroke=BLACK, lw=0.6)

    # ---- planter bed
    bx0, by0, bw, bhh = 430, 215, 130, 34
    b.rect(bx0, by0, bw, bhh, fill=GREEN_T, stroke=BLACK, lw=0.9)
    for i in range(6):
        x0 = 446 + i * 20
        b.poly([(x0, by0), (x0, by0 - 22)], stroke=GREEN, lw=1.2)
        b.poly([(x0, by0 - 12), (x0 - 5, by0 - 17)], stroke=GREEN, lw=1.0)
        b.poly([(x0, by0 - 12), (x0 + 5, by0 - 17)], stroke=GREEN, lw=1.0)
    b.line(440, by0 + bhh, 440, by0 + bhh + 16, stroke=BLACK, lw=0.8)
    b.line(550, by0 + bhh, 550, by0 + bhh + 16, stroke=BLACK, lw=0.8)
    b.text(495, by0 + bhh + 24, "chinampa planter bed —\nfeeds on the loop", 8, font=F_B, color=BLACK, align="c")

    # ---- pipes
    arrow(b, [(px + pw, 355), (410, 355), (410, 232), (428, 232)], color=GREEN, lw=1.6)
    b.poly([(560, 240), (578, 240), (578, 395), (385, 395)], stroke=BLACK, lw=1.0, dash=[3, 2])
    arrow(b, [(470, 395), (450, 395)], color=BLACK, lw=1.0, head=2.4)
    b.text(418, 332, "THERMAL SIPHON", 8.5, font=F_B, color=FUCHS)
    b.text(418, 338.5, "warm water lifts itself — no pump", 7, font=F_R, color=BLACK)
    b.text(468, 391.5, "cooled water returns", 7, font=F_R, color=GRAY, align="c")

    # ---- callouts
    callout(b, 1, 385, 216, [(385, 216), (340, 164), (140, 164)], 30, 172,
            "MUCILAGE MEMBRANE", "catches microplastics and binds heavy metals out of the water —\ntoxics never reach the sleeper", 150)
    callout(b, 2, 252, 398, [(252, 398), (200, 448), (150, 448)], 32, 452,
            "CILANTRO BED", "pulls lead, mercury and pesticide residues from the loop", 140)
    callout(b, 3, 410, 310, [(410, 310), (410, 310)], 419, 313, "", "", 60)
    callout(b, 4, 495, 228, [(495, 228), (495, 176)], 430, 172,
            "PLANTER BED TAKES UP NUTRIENTS", "", 150)
    callout(b, 5, 300, 423, [(300, 423), (322, 449)], 330, 452,
            "SETTLING SUMP — SOLIDS TESTED", "heavy-metal catch is SEALED, never composted", 160)

    b.text(M + 4, 464, "LONG SECTION · SLEEP CYCLE 22:00–06:00 · SCALE 1:20 · LO-TEK DETOX LOOP",
           7.5, font=F_R, color=GRAY)

    # ---------------------------------------------------------- C challenge
    y = 478
    b.rect(M, y, 62, 13, fill=BLACK, rx=2.5)
    b.text(M + 31, y + 9, "C · THE CHALLENGE", 10.5, font=F_B, color=WHITE, align="c")
    runs_line(b, M, y + 22, [("CONTEXT ", F_B, 11, BLACK),
                             ("— post-industrial food and water systems deliver abundance laced with microplastics, lead and pesticide residues.", F_R, 11, BLACK)])
    runs_line(b, M, y + 30, [("PROBLEM ", F_B, 11, BLACK),
                             ("— detox is sold as a consumer product; rest is severed from the ecology that feeds us.", F_R, 11, BLACK)])
    runs_line(b, M, y + 38, [("WHAT IF ", F_B, 11.5, FUCHS),
                             ("the night itself could filter us — and the garden turned that night into food?", F_B, 11.5, FUCHS)])

    # ---------------------------------------------------------- D process
    y = 528
    b.rect(M, y, W - 2 * M, 15, fill=GREEN)
    b.text(M + 4, y + 10.5, "D · PROCESS — FROM SIGNALS TO SCENARIO TO INTERVENTION",
           12.5, font=F_B, color=WHITE)
    cw = (W - 2 * M - 14) / 3
    c1x, c2x, c3x = M, M + cw + 7, M + 2 * (cw + 7)
    cy0, ch = 550, 202

    # col 1 — signals
    b.rect(c1x, cy0, cw, 11, fill=BLACK)
    b.text(c1x + cw / 2, cy0 + 7.8, "1 · SIGNALS & DRIVERS", 10.5, font=F_B, color=WHITE, align="c")
    sigs = [
        ("ANCESTRAL AQUACULTURE", "clam gardens fed travelers for millennia — food planted along routes (Pacific NW First Nations)."),
        ("LO—TEK", "indigenous water systems are high-tech: symbiotic, climate-resilient (Kuttanad · Sangjiyutang · Ramli)."),
        ("DROUGHT-ADAPTIVE FARMS", "cranberry growers retrofit sensing tech onto living family farms."),
        ("JUST TRANSITION", "UN/ILO framework: exit monoculture without abandoning its workers."),
        ("CONTAMINANT LOAD", "microplastics and heavy metals now travel from water to body."),
    ]
    yy = cy0 + 17
    for i, (lead, body) in enumerate(sigs):
        chip(b, c1x, yy, cw, 27, i + 1, lead, body)
        yy += 30
    b.rect(c1x, yy + 1, cw, 15, fill=GREEN_T, stroke=BLACK, lw=0.5, rx=2)
    for i, (L, wd) in enumerate([("S", "society"), ("T", "tech"), ("E", "env"), ("E", "econ"), ("P", "policy")]):
        cxx = c1x + 12 + i * 34
        b.rect(cxx, yy + 4, 8, 8, fill=WHITE, stroke=BLACK, lw=0.6)
        b.text(cxx + 4, yy + 10.3, L, 6.5, font=F_B, color=GREEN, align="c")
        b.text(cxx + 10.5, yy + 10.3, wd, 6.2, font=F_R, color=BLACK)

    # col 2 — scenario
    b.rect(c2x, cy0, cw, 11, fill=BLACK)
    b.text(c2x + cw / 2, cy0 + 7.8, "2 · SCENARIO — 'CHINAMPA FUTURE'", 10.5, font=F_B, color=WHITE, align="c")
    yy = cy0 + 17
    b.rect(c2x, yy, cw, 9.5, fill=GREEN_T, stroke=GREEN, lw=0.6, rx=2)
    b.text(c2x + cw / 2, yy + 6.6, "ARCHETYPE: REGENERATIVE COMMONS · SOLARPUNK-ANCESTRAL", 7.8, font=F_B, color=BLACK, align="c")
    yy += 14
    # persona
    b.circle(c2x + 12, yy + 10, 6, fill=GREEN_T, stroke=BLACK, lw=0.8)
    b.poly([(c2x + 5, yy + 24), (c2x + 12, yy + 17), (c2x + 19, yy + 24)], stroke=BLACK, lw=0.8)
    b.text(c2x + 26, yy + 8, "MISH — pod-keeper & chinampa farmer", 9, font=F_B, color=BLACK)
    b.text(c2x + 26, yy + 18, "“I sleep in the water that feeds me.”", 10.5, font=F_I, color=FUCHS)
    yy += 30
    b.text(c2x, yy, "A DAY IN THE WORLD:", 8, font=F_B, color=GREEN)
    yy += 4.5
    for s in ["dusk — walk home with the kitchen scrap crock",
              "kitchen loop — three-bin compost + greywater basin",
              "22:00 — enter the pod; the night shift purifies",
              "06:00 — skylight wakes the sleeper",
              "chores — turn the pile, feed the beds, seal the sump",
              "morning cup — clay-filtered cilantro & nopal tea"]:
        yy = para(b, c2x + 2, yy + 3.8, "· " + s, 8.2, cw - 6, leading=3.9)
    yy += 3
    b.rect(c2x, yy, cw, 33, stroke=BLACK, lw=0.8)
    b.rect(c2x, yy, cw, 8, fill=BLACK)
    b.text(c2x + 3, yy + 5.8, "THE DAILY AHUEJOTE", 7.5, font=F_B, color=WHITE)
    b.text(c2x + cw - 3, yy + 5.8, "YEAR 12 OF THE JUST TRANSITION", 5.8, font=F_R, color=WHITE, align="r")
    para(b, c2x + 3, yy + 16.5, "LAKE COMMONS SEATS SOIL, WATER AND FIRE ON COUNCIL", 9, cw - 6, font=F_B, leading=4.4)
    b.text(c2x + 3, yy + 29, "small machines attend — they are held; they do not rule.", 6.8, font=F_I, color=BLACK)

    # col 3 — critical design
    b.rect(c3x, cy0, cw, 11, fill=BLACK)
    b.text(c3x + cw / 2, cy0 + 7.8, "3 · CRITICAL & SPECULATIVE DESIGN", 10.5, font=F_B, color=WHITE, align="c")
    yy = cy0 + 17
    for lead, body in [("BRIEF — ", "design rest itself as ecological infrastructure."),
                       ("FUNCTION — ", "the pod loop is a living filter: intake stack → algae body → membrane → cilantro → sump."),
                       ("OUTPUTS — ", "oxygen to breathe; nutrients to the beds; a sealed heavy-metal catch."),
                       ("RULES — ", "plant scraps only · greywater subsurface · compost cures 2+ months.")]:
        runs_line(b, c3x, yy, [(lead, F_B, 8.6, BLACK)])
        yy = para(b, c3x, yy + 3.6, body, 8.4, cw - 4, leading=3.9)
        yy += 2.5
    # mini wireframe
    wx, wy = c3x + 24, yy + 6
    b.rect(wx, wy, 44, 58, fill=WHITE, stroke=BLACK, lw=0.9, rx=16)
    b.rect(wx + 5, wy + 6, 34, 6, fill=tint(FUCHS, 0.82), stroke=BLACK, lw=0.5)
    b.rect(wx + 5, wy + 22, 34, 24, fill=GREEN_T)
    b.circle(wx + 22, wy + 34, 4, fill=WHITE, stroke=BLACK, lw=0.8)
    arrow(b, [(wx - 14, wy + 20), (wx - 1, wy + 20)], color=BLACK, lw=1.0)
    b.text(wx - 15, wy + 15, "IN: water + body", 6.4, font=F_R, color=BLACK, align="r")
    arrow(b, [(wx + 45, wy + 12), (wx + 58, wy + 12)], color=GREEN, lw=1.0)
    b.text(wx + 59, wy + 10, "OUT: O2 + nutrients", 6.4, font=F_R, color=GREEN)
    arrow(b, [(wx + 45, wy + 48), (wx + 58, wy + 48)], color=FUCHS, lw=1.0)
    b.text(wx + 59, wy + 46, "SEALED: toxics", 6.4, font=F_R, color=FUCHS)
    # critical question
    yy = wy + 68
    b.rect(c3x, yy, cw, 26, fill=FUCHS, rx=2)
    q = ("CRITICAL QUESTION — if the pod filters you while you sleep, who audits what it "
         "removes, and who owns what it keeps?")
    qlines = wrap(q, F_B, 9.2, cw - 8)
    qy = yy + 8
    for ln in qlines:
        b.text(c3x + 4, qy, ln, 9.2, font=F_B, color=WHITE)
        qy += 4.4

    # ---------------------------------------------------------- E impact
    y = 762
    b.rect(M, y, 40, 12, fill=BLACK, rx=2.5)
    b.text(M + 20, y + 8.5, "E · IMPACT", 10.5, font=F_B, color=WHITE, align="c")
    bullets = [
        ("Rest becomes commons infrastructure — ", "one loop waters the beds that feed the sleeper."),
        ("The garden is the technology — ", "no cartridges, no screens, no waste; detox by kinship, not consumption."),
        ("Safety by design — ", "sealed toxics, cured compost only, greywater released below the soil."),
    ]
    yy = y + 20
    for lead, body in bullets:
        runs_line(b, M, yy, [("●  ", F_B, 9, GREEN), (lead, F_B, 9.5, BLACK), (body, F_R, 9.5, BLACK)])
        yy += 6.5
    b.rect(M, yy + 4, 350, 21, fill=GREEN, rx=2.5)
    tl = ("KEY TAKEAWAY — LIVING TOGETHER MEANS LIVING INSIDE THE LOOP: WHEN THE WATER THAT "
          "FILTERS YOU ALSO FEEDS YOU, CARE BECOMES INFRASTRUCTURE.")
    ty = yy + 12
    for ln in wrap(tl, F_B, 10, 342)[:2]:
        b.text(M + 5, ty, ln, 10, font=F_B, color=WHITE)
        ty += 5
    # references
    rx0 = 380
    b.text(rx0, y + 8, "REFERENCES", 9, font=F_B, color=BLACK)
    refs = [
        "[1] Watson, J. (2019). Lo—TEK: Design by Radical Indigenism. Taschen.",
        "[2] Watson, J., Abukhodair, H., Ali, N., Robertson, A., Issaoui, H., Sun, C. Design by Radical Indigenism: Equitable Underwater & Intertidal Technologies of the Global South.",
        "[3] Wisconsin Public Radio. Cranberry farm uses technology to navigate drought conditions. wpr.org.",
        "[4] First Nations clam gardens of the Pacific Northwest — ancestral mariculture along travel routes.",
        "[5] UN / ILO. Guidelines for a Just Transition towards environmentally sustainable economies and societies.",
    ]
    ry = y + 14.5
    for r in refs:
        ry = para(b, rx0, ry, r, 7, 200, leading=3.2) + 0.8
    b.text(W - M, 836, "A1 PORTRAIT · 594 × 841 MM · VECTOR PDF · TEAM: GABRIEL, MISHELLE, ELENI",
           6.5, font=F_R, color=GRAY, align="r")

# ---------------------------------------------------------------- main ----
if __name__ == "__main__":
    p = PDF("purification_pod_poster.pdf")
    s = SVG()
    draw(p)
    draw(s)
    p.save()
    s.save("purification_pod_poster.svg")
    print("poster written: PDF + SVG")
