#!/usr/bin/env python3
"""Generate 'A Day in the Purification Pod' — a 90-second low-fi animated SVG
infomercial. Pure CSS keyframe animation (no JS, no raster, minimal CPU).
All timing is a single 90s master timeline; scenes/cues composite by opacity."""

W, H, DUR = 1280, 720, 90.0
SU = []          # svg body fragments
KF = []          # keyframes blocks
CUE_N = 0

def pct(t):
    return round(t / DUR * 100, 4)

def cue_keyframes(t0, t1, fade=0.5):
    """Register a keyframes block for a timed group; returns (name, class)."""
    global CUE_N
    CUE_N += 1
    name = f"c{CUE_N}"
    a, b, c = pct(t0), pct(t0 + fade), pct(t1)
    d = pct(min(t1 + fade, DUR))
    KF.append(
        f"@keyframes {name}{{0%{{opacity:0}}{a}%{{opacity:0}}{b}%{{opacity:1}}"
        f"{c}%{{opacity:1}}{d}%{{opacity:0}}100%{{opacity:0}}}}"
    )
    return name

def timed(t0, t1, inner, fade=0.5, extra_style=""):
    """Wrap inner SVG in a group visible only between t0..t1 on master clock."""
    name = cue_keyframes(t0, t1, fade)
    st = f"opacity:0;animation:{name} {DUR}s linear forwards;{extra_style}"
    return f'<g style="{st}">{inner}</g>'

def scene(t0, t1, inner):
    return timed(t0, t1, inner, fade=0.4)

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def dl(delay):
    return f"animation-delay:{delay:.2f}s;" if delay is not None else ""

def path(d, delay=None, dur=None, sw=3, stroke="#141414", fill="none",
         cap="round", join="round", cls="d", anim=None):
    if anim:
        st = anim + (";" + dl(delay) if delay is not None else "")
    else:
        st = dl(delay)
        if dur:
            st += f"animation-duration:{dur}s;"
    a = f'pathLength="100" class="{cls}" style="{st}" d="{d}" stroke="{stroke}" ' \
        f'stroke-width="{sw}" fill="{fill}" stroke-linecap="{cap}" ' \
        f'stroke-linejoin="{join}"'
    return f"<path {a}/>"

def shape(tag, attrs, delay=None, cls="f", fill="#fff", stroke="#141414", sw=3):
    st = dl(delay)
    a = " ".join(f'{k}="{v}"' for k, v in attrs.items())
    return f'<{tag} {a} class="{cls}" style="{st}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'

def rect(x, y, w, h, rx=0, delay=None, fill="#fff", sw=3, stroke="#141414", cls="f"):
    return shape("rect", {"x": x, "y": y, "width": w, "height": h, "rx": rx},
                 delay=delay, fill=fill, sw=sw, stroke=stroke, cls=cls)

def ell(cx, cy, rx, ry, delay=None, fill="#fff", sw=3, stroke="#141414", cls="f"):
    return shape("ellipse", {"cx": cx, "cy": cy, "rx": rx, "ry": ry},
                 delay=delay, fill=fill, sw=sw, stroke=stroke, cls=cls)

def circ(cx, cy, r, delay=None, fill="#fff", sw=3, stroke="#141414", cls="f"):
    return shape("circle", {"cx": cx, "cy": cy, "r": r},
                 delay=delay, fill=fill, sw=sw, stroke=stroke, cls=cls)

def line(x1, y1, x2, y2, delay=None, sw=3, stroke="#141414", cls="d", extra=""):
    st = dl(delay)
    if cls == "d":
        return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" pathLength="100" '
                f'class="d" style="{st}" stroke="{stroke}" stroke-width="{sw}" '
                f'stroke-linecap="round" {extra}/>')
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="{cls}" '
            f'style="{st}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')

def T(x, y, s, size=20, anchor="middle", delay=None, fill="#141414",
      weight="500", spacing=None, extra_cls=""):
    st = dl(delay)
    sp = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x}" y="{y}" font-family="\'Trebuchet MS\', \'DejaVu Sans\', sans-serif" '
            f'font-size="{size}" text-anchor="{anchor}" fill="{fill}" '
            f'font-weight="{weight}"{sp} class="t {extra_cls}" style="{st}">{esc(s)}</text>')

def flow(x1, y1, x2, y2, delay=None, sw=4, stroke="#141414"):
    st = (f"animation-delay:{delay:.2f}s;" if delay is not None else "")
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="flow" '
            f'style="{st}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"/>')

def arrow_head(x, y, ang, delay=None):
    import math
    L = 13
    a1, a2 = ang + math.radians(152), ang - math.radians(152)
    p1 = (x + L * math.cos(a1), y + L * math.sin(a1))
    p2 = (x + L * math.cos(a2), y + L * math.sin(a2))
    return path(f"M{p1[0]:.1f},{p1[1]:.1f} L{x},{y} L{p2[0]:.1f},{p2[1]:.1f}",
                delay=delay, sw=3)

def bubbles(x, y0, y1, r=4, n=4, seed=0, rise_px=60):
    out = []
    for i in range(n):
        xx = x + ((seed * 37 + i * 53) % 90) - 45
        dd = 3.2 + ((i * 7 + seed) % 10) * 0.35
        st = (f"animation:bub {dd}s linear infinite;animation-delay:{(i*0.9+seed)%3:.2f}s;"
              f"--rise:{rise_px}px")
        out.append(f'<circle cx="{xx}" cy="{y1}" r="{r}" fill="none" '
                   f'stroke="#141414" stroke-width="2" class="bb" style="{st}"/>')
    return "".join(out)

def steam(x, y, n=3, scale=1.0):
    out = []
    for i in range(n):
        xx = x + (i - (n - 1) / 2) * 14 * scale
        st = f"animation:stm {2.6 + i*0.4:.1f}s ease-out infinite;animation-delay:{i*0.7:.1f}s"
        out.append(f'<path d="M{xx},{y} c 6,-10 -6,-16 2,-26" fill="none" '
                   f'stroke="#666" stroke-width="2.5" stroke-linecap="round" '
                   f'class="stm" style="{st}"/>')
    return "".join(out)

def person(x, y, s=1.0, walking=False, carry=True, sit=False):
    """Simple line humanoid. (x,y) = hip point."""
    p = []
    def L(x1, y1, x2, y2, sw=5, delay=None):
        return line(x1, y1, x2, y2, delay=delay, sw=sw)
    head_r = 15 * s
    hy = y - 52 * s
    p.append(circ(x, hy, head_r, cls="p"))
    if sit:
        p.append(L(x, hy + head_r, x, y))                     # torso
        p.append(L(x, y, x + 34 * s, y + 6 * s))              # thigh
        p.append(L(x + 34 * s, y + 6 * s, x + 34 * s, y + 40 * s))  # shin
        p.append(L(x, hy + head_r + 10 * s, x + 26 * s, y - 12 * s))  # arm to cup
    else:
        p.append(L(x, hy + head_r, x, y))                     # torso
        if walking:
            p.append(f'<g transform="translate({x},{y})">'
                     f'<line x1="0" y1="0" x2="{-13*s}" y2="{42*s}" stroke="#141414" '
                     f'stroke-width="5" stroke-linecap="round" class="legA"/></g>')
            p.append(f'<g transform="translate({x},{y})">'
                     f'<line x1="0" y1="0" x2="{13*s}" y2="{42*s}" stroke="#141414" '
                     f'stroke-width="5" stroke-linecap="round" class="legB"/></g>')
        else:
            p.append(L(x, y, x - 13 * s, y + 42 * s))
            p.append(L(x, y, x + 13 * s, y + 42 * s))
        p.append(L(x, hy + head_r + 12 * s, x - 20 * s, y - 8 * s))   # back arm
        p.append(L(x, hy + head_r + 12 * s, x + 20 * s, y - 8 * s))   # front arm
    if carry and not sit:
        bx, by = x - 30 * s, y - 34 * s
        p.append(rect(bx - 12 * s, by - 12 * s, 24 * s, 26 * s, rx=6 * s, cls="p", sw=4))
        p.append(rect(bx - 14 * s, by - 16 * s, 28 * s, 7 * s, rx=3 * s, cls="p", sw=3))
    return "".join(p)

# ----------------------------------------------------------------- CSS ----
CSS = """
*{vector-effect:non-scaling-stroke}
.d{stroke-dasharray:100.5;stroke-dashoffset:100.5;animation:drw 1.9s ease-out forwards}
.f{opacity:0;animation:fin 1.1s ease-out forwards}
.t{opacity:0;animation:fin .9s ease-out forwards}
.p{opacity:0;animation:fin 1s ease-out forwards;fill:#fff}
@keyframes drw{to{stroke-dashoffset:0}}
@keyframes fin{to{opacity:1}}
.bb{--rise:60px;animation-name:bub}
@keyframes bub{0%{transform:translateY(0);opacity:0}12%{opacity:.9}85%{opacity:.7}100%{transform:translateY(calc(-1*var(--rise)));opacity:0}}
.stm{animation-name:stm}
@keyframes stm{0%{transform:translateY(0);opacity:0}20%{opacity:.8}100%{transform:translateY(-26px);opacity:0}}
.flow{stroke-dasharray:9 11;animation:flw 1.5s linear infinite}
@keyframes flw{to{stroke-dashoffset:-80}}
.legA{transform-box:fill-box;transform-origin:top center;animation:lgA .9s ease-in-out infinite alternate}
.legB{transform-box:fill-box;transform-origin:top center;animation:lgB .9s ease-in-out infinite alternate}
@keyframes lgA{from{transform:rotate(16deg)}to{transform:rotate(-16deg)}}
@keyframes lgB{from{transform:rotate(-16deg)}to{transform:rotate(16deg)}}
.bob{animation:bob 1s ease-in-out infinite alternate}
@keyframes bob{from{transform:translateY(0)}to{transform:translateY(-4px)}}
.sway{animation:sway 3.4s ease-in-out infinite alternate}
@keyframes sway{from{transform:translateX(-5px)}to{transform:translateX(5px)}}
.rays{transform-box:fill-box;transform-origin:center;animation:rot 26s linear infinite}
@keyframes rot{to{transform:rotate(360deg)}}
.twk{animation:twk 2.3s ease-in-out infinite alternate}
@keyframes twk{from{opacity:.25}to{opacity:1}}
.glow{animation:glw 2.6s ease-in-out infinite alternate}
@keyframes glw{from{opacity:.15}to{opacity:.55}}
.dawn{animation:dawn 7s ease-out forwards;animation-delay:.6s}
@keyframes dawn{from{transform:translateY(58px)}to{transform:translateY(0)}}
.drop{animation:drp 1.5s linear infinite}
@keyframes drp{0%{transform:translateY(0);opacity:0}15%{opacity:1}90%{opacity:1}100%{transform:translateY(34px);opacity:0}}
.flame{transform-box:fill-box;transform-origin:bottom center;animation:flm .5s ease-in-out infinite alternate}
@keyframes flm{from{transform:scaleY(1)}to{transform:scaleY(1.25)}}
.fork{transform-box:fill-box;transform-origin:bottom left;animation:frk 1.6s ease-in-out infinite alternate}
@keyframes frk{from{transform:rotate(-9deg)}to{transform:rotate(13deg)}}
.pulse{animation:pls 3s ease-in-out infinite alternate}
@keyframes pls{from{opacity:.35}to{opacity:.9}}
"""

# =========================================================== SCENE BUILDER =
def build():
    body = []

    # ---------------------------------------------------------- S1 dawn 0-8
    s = []
    s.append(line(60, 520, 1220, 520, delay=0.6, sw=3))
    sun = f'<g class="dawn">{circ(640,478,44,cls="p",sw=4)}'
    rays = "".join(
        f'<line x1="{640+58*__import__("math").cos(a):.0f}" y1="{478+58*__import__("math").sin(a):.0f}" '
        f'x2="{640+78*__import__("math").cos(a):.0f}" y2="{478+78*__import__("math").sin(a):.0f}" '
        f'stroke="#141414" stroke-width="3" stroke-linecap="round"/>'
        for a in [i * 3.1416 / 6 for i in range(6)])
    sun += f'<g class="rays">{rays}</g></g>'
    s.append(sun)
    for i, yy in enumerate((545, 562, 578)):
        s.append(path(f"M90,{yy} q60,-8 120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0 t120,0",
                      delay=1.2 + i * 0.3, sw=2.5))
    # chinampa islands
    s.append(path("M120,520 L200,470 L340,470 L420,520", delay=1.6, fill="#fff"))
    for i in range(4):
        x0 = 175 + i * 45
        s.append(path(f"M{x0},470 L{x0},436 M{x0},470 L{x0+9},442 M{x0},470 L{x0-9},442",
                      delay=2.0 + i * 0.15, sw=2.5))
    s.append(path("M860,520 L940,472 L1090,472 L1170,520", delay=1.8, fill="#fff"))
    for i in range(4):
        x0 = 925 + i * 45
        s.append(path(f"M{x0},472 L{x0},438 M{x0},472 L{x0+9},444 M{x0},472 L{x0-9},444",
                      delay=2.2 + i * 0.15, sw=2.5))
    # dome habitat on right island
    s.append(path("M960,470 A62,62 0 0 1 1084,470", delay=2.6, sw=4, fill="#fff"))
    s.append(path("M1004,470 A18,26 0 0 1 1040,470", delay=3.0, sw=3))
    s.append(ell(1022, 470, 66, 8, delay=2.7, fill="#e9e9e9"))
    # canoe
    s.append(path("M240,540 q55,26 110,0", delay=3.2, sw=3.5))
    s.append(path("M262,522 L262,538 M320,522 L320,538 M262,522 L320,522", delay=3.4, sw=2.5))
    s.append(T(640, 236, "THE PURIFICATION POD", size=56, weight="700", spacing="7", delay=0.9))
    s.append(T(640, 292, "a routine day in a regenerative ecological society", size=25, delay=2.2))
    s.append(T(640, 336, "detox by algae · nopal · cilantro", size=21, delay=3.0))
    body.append(scene(0.0, 8.0, "".join(s)))

    # ------------------------------------------------- S2 homecoming 8-20
    s = []
    s.append(line(60, 560, 1220, 560, delay=8.4, sw=3))
    s.append(path("M150,560 a56,56 0 0 1 112,0", delay=8.5, sw=4, fill="#fff"))
    for a in range(5):
        import math
        ang = 3.34 + a * 0.36
        x1, y1 = 206 + 66 * math.cos(ang), 560 + 66 * math.sin(ang)
        x2, y2 = 206 + 86 * math.cos(ang), 560 + 86 * math.sin(ang)
        s.append(line(x1, y1, x2, y2, delay=8.7, sw=2.5))
    # path + dome home
    s.append(path("M120,624 Q560,584 900,566", delay=8.8, sw=2.5))
    s.append(path("M880,560 A96,96 0 0 1 1072,560", delay=9.0, sw=4, fill="#fff"))
    s.append(ell(976, 560, 100, 9, delay=9.1, fill="#e9e9e9"))
    s.append(path("M944,560 A32,44 0 0 1 1008,560", delay=9.4, sw=3))
    s.append(path("M918,538 q10,-14 24,-18 M1016,516 q14,4 20,18", delay=9.6, sw=2.5))
    s.append(T(976, 448, "home dome", size=17, delay=10.0))
    # willows
    s.append(path("M300,560 L300,470 M300,470 q-40,10 -58,44 M300,470 q40,10 58,44 M300,470 q-16,-26 0,-44 M300,470 q16,-26 0,-44",
                  delay=9.2, sw=3))
    s.append(path("M1120,560 L1120,478 M1120,478 q-34,10 -50,40 M1120,478 q34,10 50,40",
                  delay=9.4, sw=3))
    # walking figure with crock
    s.append(f'<g class="bob" style="animation-delay:9.8s">'
             f'{person(560, 512, 1.05, walking=True)}'
             f'<ellipse cx="560" cy="560" rx="42" ry="7" fill="#cfcfcf" opacity="0.55" class="f"/></g>')
    s.append(T(640, 130, "WORK DAY ENDS", size=30, weight="700", spacing="4", delay=9.0))
    s.append(T(640, 168, "the community kitchen's scrap crock travels home", size=20, delay=10.2))
    body.append(scene(8.0, 20.0, "".join(s)))

    # -------------------------------------- S3 compost + greywater 20-34
    s = []
    s.append(line(60, 320, 1220, 320, delay=20.4, sw=2, stroke="#999"))
    s.append(T(340, 300, "THE COMPOST PATH", size=22, weight="700", spacing="3", delay=20.5))
    s.append(T(940, 300, "THE GREYWATER PATH", size=22, weight="700", spacing="3", delay=27.0))
    # scrap crock + arrow
    s.append(rect(80, 360, 66, 52, rx=8, delay=20.6, sw=3.5))
    s.append(rect(77, 352, 72, 12, rx=5, delay=20.7, sw=3))
    s.append(path("M96,386 q8,-8 16,0 q8,-8 16,0", delay=20.8, sw=2))
    s.append(T(113, 438, "scrap crock", size=16, delay=20.9))
    s.append(flow(158, 388, 226, 388, delay=21.0, sw=3.5))
    s.append(arrow_head(232, 388, 0, delay=21.4))
    # three bins
    bins = [("1 · greens + browns", 240), ("2 · hot turning pile", 360), ("3 · curing", 480)]
    for i, (lab, x0) in enumerate(bins):
        s.append(rect(x0, 350, 104, 96, delay=21.2 + i * 0.5, sw=3.5))
        for k in range(1, 4):
            s.append(line(x0 + k * 26, 350, x0 + k * 26, 446, delay=21.4 + i * 0.5, sw=1.5, stroke="#777"))
        s.append(T(x0 + 52, 470, lab, size=15, delay=21.6 + i * 0.5))
    if True:
        st = "".join(steam(312 + i * 0, 344, n=2, scale=0.9) for i in range(1))
        s.append(st)
        s.append('<path d="M398,336 q10,-14 -4,-24 q-12,-8 0,-22" fill="none" stroke="#666" stroke-width="2.5" stroke-linecap="round" class="stm" style="animation:stm 2.6s ease-out infinite"/>')
    # worm bin
    s.append(rect(610, 380, 84, 66, rx=6, delay=22.8, sw=3))
    s.append(path("M622,420 q10,-8 20,0 q10,-8 20,0 q10,-8 16,2", delay=23.0, sw=2))
    s.append(T(652, 470, "worm bin", size=15, delay=23.1))
    # cured -> beds
    s.append(flow(560, 520, 240, 560, delay=23.4, sw=3.5))
    s.append(arrow_head(236, 562, 2.75, delay=23.8))
    s.append(rect(120, 560, 130, 44, delay=23.6, fill="#f3f3f3", sw=3))
    for i in range(4):
        x0 = 140 + i * 28
        s.append(path(f"M{x0},560 L{x0},536 M{x0},548 L{x0-7},540 M{x0},548 L{x0+7},540",
                      delay=23.8 + i * 0.12, sw=2.5))
    s.append(T(185, 628, "garden beds", size=15, delay=24.0))
    s.append(T(430, 508, "only compost cured 2+ months reaches the beds", size=16, delay=24.2))
    s.append(line(700, 330, 700, 620, delay=20.6, sw=2, stroke="#999"))
    # greywater: sink -> trap -> basin -> tree
    s.append(rect(760, 360, 150, 52, rx=6, delay=27.1, sw=3.5))
    s.append(path("M760,386 L730,386 M730,386 L730,470 M730,470 L790,470", delay=27.3, sw=3.5))
    s.append(path("M782,372 q10,10 22,0", delay=27.2, sw=2))
    s.append(flow(812, 412, 812, 452, delay=27.4, sw=3.5))
    s.append(arrow_head(812, 458, 1.5708, delay=27.6))
    s.append(rect(752, 470, 120, 40, delay=27.5, sw=3.5))
    s.append(T(812, 496, "trap", size=14, delay=27.6))
    s.append(T(812, 536, "solids trap", size=15, delay=27.7))
    s.append(flow(876, 490, 934, 490, delay=27.8, sw=3.5))
    s.append(arrow_head(940, 490, 0, delay=28.0))
    # mulch basin cutaway
    s.append(path("M944,440 L944,600 L1190,600 L1190,440", delay=28.1, sw=3.5, fill="#fff"))
    s.append(path("M944,482 L1190,482 M944,522 L1190,522 M944,562 L1190,562", delay=28.3, sw=1.5, stroke="#888"))
    chips = "".join(f'<circle cx="{960 + (i*23)%210}" cy="{460 + (i*13)%16}" r="3" fill="#555"/>'
                    for i in range(9))
    grav = "".join(f'<circle cx="{950 + (i*19)%228}" cy="{500 + (i*11)%16}" r="4" fill="none" stroke="#555" stroke-width="1.5"/>'
                   for i in range(11))
    sand = "".join(f'<circle cx="{948 + (i*17)%230}" cy="{540 + (i*7)%16}" r="1.8" fill="#666"/>'
                   for i in range(13))
    s.append(f'<g class="f" style="animation-delay:28.5s">{chips}{grav}{sand}</g>')
    for i in range(4):
        x0 = 980 + i * 56
        s.append(path(f"M{x0},440 L{x0},392 M{x0},412 L{x0-12},398 M{x0},412 L{x0+12},398 M{x0},424 L{x0-10},416 M{x0},424 L{x0+10},416",
                      delay=28.6 + i * 0.2, sw=2.5))
    s.append(T(1067, 372, "reeds · canna · cattail", size=15, delay=29.2))
    s.append(T(1067, 626, "mulch basin: wood chips · gravel · sand · root zone", size=15, delay=29.4))
    # subsurface to fruit tree
    s.append(flow(944, 590, 760, 590, delay=29.6, sw=3.5))
    s.append(arrow_head(754, 590, 3.1416, delay=30.0))
    s.append(path("M700,560 L700,470 M700,470 q-46,4 -70,-24 M700,470 q46,4 70,-24 M700,470 q-24,-34 -6,-58 M700,470 q24,-34 6,-58",
                  delay=30.1, sw=3))
    s.append(T(700, 448, "fruit tree", size=15, delay=30.4))
    s.append(T(700, 626, "clean water seeps below ground — never on leaves", size=15, delay=30.6))
    body.append(scene(20.0, 34.0, "".join(s)))

    # ------------------------------------------------ S4 settle 34-48
    s = []
    s.append(line(60, 600, 1220, 600, delay=34.4, sw=3))
    # air-filtration wall
    s.append(rect(84, 250, 96, 350, delay=34.5, sw=3.5))
    leaves = "".join(f'<path d="M{104+(i%2)*40},{280+ i*46} q14,-16 30,0 q-14,16 -30,0" '
                     f'fill="none" stroke="#555" stroke-width="2"/>' for i in range(7))
    s.append(f'<g class="f" style="animation-delay:35.0s">{leaves}</g>')
    s.append(T(132, 630, "living air wall", size=16, delay=35.2))
    s.append(path("M180,290 q150,-8 288,-4", delay=35.3, sw=3))
    s.append(T(320, 264, "bamboo duct", size=15, delay=35.5))
    # pod shell
    s.append(rect(468, 240, 344, 360, rx=150, delay=34.8, sw=5, fill="#fff"))
    # algae liquid
    s.append(path("M478,420 q40,14 80,0 t80,0 t80,0 t80,0 L798,548 Q700,570 640,570 Q560,570 482,548 Z",
                  delay=35.6, fill="#e3eae2", sw=0, cls="f"))
    s.append(path("M482,420 q40,12 80,0 t80,0 t80,0 t80,0", delay=35.7, sw=2.5, cls="sway", anim="animation:sway 3.4s ease-in-out infinite alternate"))
    s.append(T(880, 470, "algae liquid", size=17, delay=36.4))
    s.append(line(806, 466, 838, 466, delay=36.3, sw=2, stroke="#555"))
    # membrane band
    s.append(rect(486, 268, 308, 42, delay=36.8, fill="url(#hatch)", sw=3))
    s.append(T(880, 292, "mucilage membrane", size=17, delay=37.2))
    s.append(T(880, 316, "binds microplastics + metals", size=15, delay=37.4))
    s.append(line(806, 292, 838, 292, delay=37.1, sw=2, stroke="#555"))
    # cilantro bed
    cil = "".join(f'<path d="M{540+i*46},574 q0,-16 6,-22 M{540+i*46},574 q-10,-10 -16,-10 M{540+i*46},574 q10,-10 16,-10" '
                  f'fill="none" stroke="#333" stroke-width="2.5"/>' for i in range(6))
    s.append(f'<g class="f" style="animation-delay:37.6s">{cil}</g>')
    s.append(T(880, 560, "cilantro bed — pulls lead,", size=17, delay=38.0))
    s.append(T(880, 582, "mercury, pesticide residues", size=17, delay=38.1))
    s.append(line(806, 556, 838, 556, delay=37.9, sw=2, stroke="#555"))
    # settling cone + sump
    s.append(path("M600,578 L632,612 M680,578 L648,612", delay=38.4, sw=3))
    s.append(path("M628,612 h24 v16 h-24 Z", delay=38.5, sw=3, fill="#fff"))
    s.append(T(560, 634, "settling cone → clay sump", size=16, delay=38.8))
    # nopal ring
    for i, nx in enumerate((520, 640, 760)):
        s.append(ell(nx, 596, 26, 16, delay=38.9 + i * 0.2, sw=3))
        s.append(path(f"M{nx-8},590 l4,-5 M{nx},592 l0,-6 M{nx+8},590 l-4,-5",
                      delay=39.0 + i * 0.2, sw=1.8, stroke="#555"))
    s.append(T(640, 654, "nopal pre-filter ring", size=15, delay=39.4))
    # entering person (fades) then sleeper
    entering = timed(34.6, 37.2, person(350, 552, 1.0, walking=False) +
                     path("M395,470 A250,250 0 0 1 560,300", delay=35.4, sw=2.5, stroke="#777"))
    s.append(entering)
    sleeper = timed(36.8, 48.0,
        f'<g>{circ(588, 468, 17, cls="p", sw=4)}'
        + path("M604,470 L716,462", sw=5, delay=37.0)
        + path("M640,468 L652,494 L676,492", sw=4.5, delay=37.1)
        + path("M716,462 L738,486", sw=4.5, delay=37.2)
        + path("M596,452 q-6,-10 4,-14", sw=2.5, delay=37.3, stroke="#777")
        + bubbles(640, 540, 540, r=4, n=5, seed=2, rise_px=76)
        + "</g>")
    s.append(sleeper)
    # glow ring dimming
    s.append(ell(640, 598, 150, 18, delay=39.6, fill="none", sw=3, stroke="#888", cls="glow"))
    s.append(T(640, 170, "SETTLING IN", size=30, weight="700", spacing="4", delay=35.0))
    body.append(scene(34.0, 48.0, "".join(s)))

    # ------------------------------------------------ S5 night 48-62
    s = []
    s.append(line(60, 590, 1220, 590, delay=48.4, sw=3))
    s.append(circ(170, 150, 40, cls="p", sw=4, delay=48.5))
    s.append(circ(186, 140, 34, cls="p", sw=0, fill="#fff", delay=48.6))
    stars = "".join(f'<g class="twk" style="animation-delay:{(i*0.4)%2:.1f}s">'
                    f'<path d="M{x},{y} l0,10 M{x-5},{y+5} l10,0" stroke="#555" stroke-width="2"/></g>'
                    for i, (x, y) in enumerate([(320,110),(420,170),(560,90),(900,110),(1040,170),(1150,90),(760,130)]))
    s.append(f'<g class="f" style="animation-delay:48.8s">{stars}</g>')
    s.append(T(640, 170, "NIGHT SHIFT — THE LOOP RUNS ITSELF", size=27, weight="700", spacing="3", delay=49.0))
    # intake stack
    layers = [("nopal mash", "#e3eae2"), ("cilantro", "#eef1e6"), ("charcoal", "#3c3c3c"),
              ("sand", "#efe8dc"), ("gravel", "#e6e6e6"), ("river stone", "#dcdcdc")]
    s.append(rect(150, 260, 92, 330, delay=49.2, sw=4, fill="#fff"))
    for i, (lab, col) in enumerate(layers):
        y0 = 260 + i * 55
        s.append(rect(150, y0, 92, 55, delay=49.3 + i * 0.35, fill=col, sw=2))
        s.append(T(118, y0 + 32, lab, size=14, anchor="end", delay=49.4 + i * 0.35))
        s.append(line(122, y0 + 27, 150, y0 + 27, delay=49.4 + i * 0.35, sw=1.5, stroke="#777"))
    s.append(T(196, 240, "intake stack", size=16, delay=51.6))
    s.append(flow(242, 300, 320, 300, delay=51.8, sw=3.5))
    s.append(arrow_head(326, 300, 0, delay=52.0))
    # pod (smaller)
    s.append(rect(388, 260, 264, 330, rx=120, delay=50.0, sw=5, fill="#fff"))
    s.append(rect(396, 286, 248, 34, delay=50.4, fill="url(#hatch)", sw=2.5))
    s.append(path("M396,420 q33,12 66,0 t66,0 t66,0 t66,0 L524,560 Q480,572 452,560 Z",
                  delay=50.6, fill="#e3eae2", sw=0, cls="f"))
    s.append(circ(478, 468, 13, cls="p", sw=3.5, delay=50.8))
    s.append(path("M492,470 L572,464", sw=4, delay=50.9))
    s.append(path("M520,468 L530,490 L550,488", sw=3.5, delay=51.0))
    s.append(bubbles(490, 540, 540, r=3.5, n=5, seed=5, rise_px=62))
    s.append(path("M500,560 L524,584 M548,560 L528,582", delay=51.2, sw=2.5))
    s.append(path("M518,584 h16 v13 h-16 Z", delay=51.3, sw=2.5, fill="#fff"))
    s.append(T(520, 622, "settling sump", size=14, delay=51.5))
    s.append(T(760, 460, "O₂", size=17, delay=52.2))
    s.append(T(760, 482, "to headspace", size=14, delay=52.3))
    s.append(flow(676, 452, 726, 452, delay=52.1, sw=3))
    # planter bed
    s.append(rect(880, 430, 290, 62, delay=52.6, sw=4, fill="#fff"))
    for i in range(6):
        x0 = 910 + i * 48
        s.append(path(f"M{x0},430 L{x0},372 M{x0},400 L{x0-11},388 M{x0},400 L{x0+11},388 M{x0},386 L{x0-8},376 M{x0},386 L{x0+8},376",
                      delay=52.7 + i * 0.15, sw=2.5))
    s.append(T(1025, 352, "chinampa planter bed — takes up nutrients", size=16, delay=53.4))
    # pipes: warm up, cooled return
    s.append(path("M652,540 L652,568 L1010,568 L1010,492", delay=53.6, sw=4))
    s.append(path("M1170,430 L1170,300 L640,300 L640,268", delay=53.8, sw=4))
    s.append(T(1120, 585, "cooled water returns", size=14, delay=54.4))
    s.append(T(830, 612, "thermal siphon — no pump", size=16, weight="700", delay=54.0))
    s.append(flow(1010, 560, 1010, 500, delay=54.2, sw=3.5))
    s.append(arrow_head(1010, 496, -1.5708, delay=54.5))
    s.append(flow(700, 300, 660, 300, delay=54.6, sw=3.5))
    s.append(arrow_head(654, 300, 3.1416, delay=54.9))
    s.append(flow(880, 545, 940, 545, delay=54.4, sw=3.5))
    body.append(scene(48.0, 62.0, "".join(s)))

    # ------------------------------------------------ S6 morning 62-70
    s = []
    s.append(line(60, 600, 1220, 600, delay=62.4, sw=3))
    s.append(line(300, 120, 980, 120, delay=62.5, sw=2.5))
    # skylight shaft
    s.append(path("M540,122 L480,600 L800,600 L700,122", delay=62.6, fill="#141414",
                  sw=0, cls="f", anim="animation:fin 1.1s ease-out forwards;fill-opacity:0.06"))
    s.append(rect(540, 108, 160, 16, delay=62.8, sw=3.5))
    s.append(circ(620, 80, 26, cls="p", sw=3.5, delay=62.9))
    s.append(T(620, 190, "skylight", size=15, delay=63.2))
    # air wall + duct
    s.append(rect(84, 250, 96, 350, delay=63.0, sw=3.5))
    leaves = "".join(f'<path d="M{104+(i%2)*40},{280+ i*46} q14,-16 30,0 q-14,16 -30,0" '
                     f'fill="none" stroke="#555" stroke-width="2"/>' for i in range(7))
    s.append(f'<g class="f" style="animation-delay:63.1s">{leaves}</g>')
    s.append(path("M180,290 q150,-8 288,-4", delay=63.2, sw=3))
    # pod with sitter
    s.append(rect(468, 240, 344, 360, rx=150, delay=63.4, sw=5, fill="#fff"))
    s.append(path("M478,420 q40,14 80,0 t80,0 t80,0 t80,0 L798,548 Q700,570 640,570 Q560,570 482,548 Z",
                  delay=63.6, fill="#e3eae2", sw=0, cls="f"))
    sitter = timed(64.0, 70.0,
        circ(600, 420, 17, cls="p", sw=4, delay=64.2) +
        path("M616,430 L616,488", sw=5, delay=64.3) +
        path("M616,470 L662,492", sw=4.5, delay=64.4) +
        path("M616,488 L660,500", sw=4.5, delay=64.5) +
        path("M604,404 q-4,-12 6,-16", sw=2.5, delay=64.6, stroke="#777") +
        path("M640,486 q10,-8 20,0", sw=2.5, delay=64.7))
    s.append(sitter)
    # biolum jars fading
    jars = "".join(
        f'<rect x="{880+i*70}" y="{300-i*14}" width="46" height="58" rx="10" fill="#fff" stroke="#141414" stroke-width="3" class="glow" style="animation-delay:{i*0.5}s"/>'
        for i in range(3))
    s.append(f'<g>{jars}</g>')
    s.append(T(1010, 262, "bioluminescent jars — dim at dawn", size=15, delay=65.2))
    s.append(T(640, 170, "MORNING", size=32, weight="700", spacing="6", delay=63.0))
    body.append(scene(62.0, 70.0, "".join(s)))

    # ------------------------------------------------ S7 chores 70-80
    s = []
    s.append(line(60, 560, 1220, 560, delay=70.4, sw=3))
    s.append(circ(1090, 130, 34, cls="p", sw=4, delay=70.5))
    rays = "".join(
        f'<line x1="{1090+48*__import__("math").cos(a):.0f}" y1="{130+48*__import__("math").sin(a):.0f}" '
        f'x2="{1090+64*__import__("math").cos(a):.0f}" y2="{130+64*__import__("math").sin(a):.0f}" '
        f'stroke="#141414" stroke-width="2.5" stroke-linecap="round"/>'
        for a in [i * 3.1416 / 8 for i in range(8)])
    s.append(f'<g class="f" style="animation-delay:70.6s">{rays}</g>')
    s.append(T(640, 130, "MORNING UPKEEP", size=30, weight="700", spacing="4", delay=70.6))
    # raised beds
    for bi, bx in enumerate((110, 330)):
        s.append(rect(bx, 470, 180, 54, delay=70.8 + bi * 0.3, sw=3.5, fill="#f3f3f3"))
        for i in range(5):
            x0 = bx + 24 + i * 34
            s.append(path(f"M{x0},470 L{x0},428 M{x0},448 L{x0-9},438 M{x0},448 L{x0+9},438",
                          delay=71.0 + bi * 0.3 + i * 0.1, sw=2.5))
    s.append(T(200, 556, "beds fed by the loop", size=15, delay=71.8))
    # figure forking compost pile
    s.append(path("M820,560 q80,-90 160,0", delay=71.2, sw=3.5, fill="#fff"))
    steam_pile = steam(900, 468, n=2, scale=0.8)
    s.append(timed(71.4, 80.0, steam_pile))
    fg = person(760, 512, 1.0, walking=False, carry=False)
    fork_g = (f'<g class="fork" style="animation-delay:72s">'
              + line(772, 486, 836, 420, sw=4)
              + path("M828,414 l14,-10 M834,426 l16,-8 M838,412 l10,-14", sw=2.5)
              + "</g>")
    s.append(timed(71.6, 80.0, fg))
    s.append(timed(72.0, 80.0, fork_g))
    s.append(T(900, 596, "hot pile — turned daily", size=15, delay=72.4))
    # wheelbarrow of cured compost
    s.append(path("M520,540 L600,540 L590,566 L530,566 Z", delay=72.8, sw=3, fill="#fff"))
    s.append(circ(548, 578, 12, cls="p", sw=3, delay=73.0))
    s.append(circ(576, 578, 12, cls="p", sw=3, delay=73.05))
    s.append(path("M600,540 L632,556", delay=73.1, sw=3))
    s.append(flow(470, 540, 420, 540, delay=73.2, sw=3.5))
    s.append(arrow_head(414, 540, 3.1416, delay=73.4))
    s.append(T(560, 616, "cured compost out", size=15, delay=73.5))
    # sealed sump jar on stool
    s.append(rect(1010, 500, 14, 60, delay=73.8, sw=3))
    s.append(rect(960, 440, 114, 62, rx=8, delay=74.0, sw=3.5, fill="#fff"))
    s.append(rect(966, 446, 102, 50, rx=6, delay=74.1, fill="url(#hatch)", sw=0))
    s.append(rect(960, 440, 114, 62, rx=8, delay=74.1, sw=3.5, fill="none"))
    s.append(T(1017, 590, "sealed sump catch:", size=15, delay=74.4))
    s.append(T(1017, 610, "heavy metals — never composted", size=15, delay=74.5))
    body.append(scene(70.0, 80.0, "".join(s)))

    # ------------------------------------------------ S8 tea 80-90
    s = []
    s.append(line(60, 540, 1220, 540, delay=80.4, sw=3))
    s.append(rect(140, 96, 200, 150, rx=10, delay=80.5, sw=3.5, fill="#fff"))
    s.append(circ(240, 150, 30, cls="p", sw=3, delay=80.7))
    s.append(path("M170,236 q35,-22 70,0 q35,-22 70,0", delay=80.8, sw=2.5))
    s.append(T(640, 130, "THE MORNING CUP", size=30, weight="700", spacing="4", delay=80.6))
    # clay filter cutaway on stand
    s.append(path("M380,330 L560,330 L516,470 L424,470 Z", delay=80.9, sw=4, fill="#fff"))
    s.append(line(380, 372, 560, 372, delay=81.1, sw=1.5, stroke="#888"))
    s.append(line(410, 414, 530, 414, delay=81.2, sw=1.5, stroke="#888"))
    s.append(line(424, 446, 516, 446, delay=81.3, sw=1.5, stroke="#888"))
    labs = [("gravel", 350), ("sand", 392), ("charcoal", 432), ("cilantro", 460)]
    for i, (lab, yy) in enumerate(labs):
        s.append(T(600, yy + 6, lab, size=15, anchor="start", delay=81.4 + i * 0.2))
        s.append(line(562, yy, 592, yy, delay=81.4 + i * 0.2, sw=1.5, stroke="#777"))
    s.append(T(470, 312, "clay water filter", size=16, delay=81.0))
    # stand + cup + drops
    s.append(line(430, 470, 430, 520, delay=81.6, sw=3.5))
    s.append(line(510, 470, 510, 520, delay=81.6, sw=3.5))
    s.append(rect(436, 500, 68, 40, rx=6, delay=81.8, sw=3.5, fill="#fff"))
    drops = "".join(f'<circle cx="470" cy="478" r="3.5" fill="#141414" class="drop" style="animation-delay:{i*0.7:.1f}s"/>'
                    for i in range(3))
    s.append(drops)
    s.append(steam(470, 492, n=2, scale=0.7))
    # kettle on low flame
    s.append(rect(760, 420, 110, 96, rx=14, delay=82.2, sw=4, fill="#fff"))
    s.append(path("M870,446 q26,4 22,26 q-4,20 -22,18", delay=82.3, sw=3.5, fill="#fff"))
    s.append(path("M800,420 q16,-18 34,0", delay=82.4, sw=3))
    s.append(rect(748, 520, 134, 12, delay=82.5, sw=3))
    s.append(path("M796,536 q10,-16 20,0 q10,-16 20,0", delay=82.6, sw=3, fill="#e9e9e9",
                  cls="flame", anim="animation:flm .5s ease-in-out infinite alternate"))
    s.append(steam(815, 412, n=2, scale=0.9))
    s.append(T(815, 570, "low flame · hay-box warmth", size=15, delay=82.9))
    # seated figure sipping
    s.append(timed(82.0, 90.0,
        person(1040, 492, 1.05, walking=False, carry=False, sit=True) +
        rect(1058, 448, 30, 26, rx=5, cls="p", sw=3.5) +
        ell(1040, 540, 60, 8, delay=82.4, fill="#e9e9e9")))
    s.append(T(1040, 590, "nopal · cilantro · mint infusion", size=15, delay=83.4))
    # end card
    end = (
        rect(240, 240, 800, 240, rx=18, delay=86.2, fill="#ffffff", sw=4) +
        T(640, 330, "THE LOOP CONTINUES", size=48, weight="700", spacing="6", delay=86.4) +
        T(640, 386, "purify by living with the water — not against it", size=24, delay=86.8) +
        T(640, 436, "algae · nopal · cilantro · compost · greywater · thermal siphon", size=18, delay=87.0)
    )
    s.append(timed(86.0, 89.9, end))
    body.append(scene(80.0, 90.0, "".join(s)))

    return "".join(body)

# ------------------------------------------------------------ subtitles ---
CUES = [
    (0.6, 7.6, "A routine day in a regenerative society. This is the purification sleeping pod."),
    (8.2, 13.4, "Work day ends — the kitchen scrap crock comes home from the community kitchen."),
    (13.6, 19.6, "Home: a dome habitat among the chinampa fields."),
    (20.2, 26.8, "Kitchen loop: plant scraps feed the three-bin compost — greens with browns, then a hot pile."),
    (27.0, 33.6, "Greywater runs through a mulch basin; reeds and microbes finish the cleaning."),
    (34.2, 40.6, "Settling to sleep: the pod cradles the sleeper in living algae liquid."),
    (40.8, 47.6, "Mucilage membrane binds microplastics; the cilantro bed pulls lead and pesticide residues."),
    (48.2, 54.8, "Night: a thermal siphon — no pump — lifts warm water to the chinampa planter bed."),
    (55.0, 61.6, "Plants take up nutrients, clean water returns, and oxygen rises for the sleeper."),
    (62.2, 69.6, "Morning. Skylight ends the night cycle; the sleeper wakes."),
    (70.2, 74.8, "Daily upkeep: turning the cured compost out to the beds."),
    (75.0, 79.6, "Sump solids are tested — heavy metals are sealed, never composted."),
    (80.2, 85.8, "Morning tea: clay-filtered water over cilantro and nopal — the daily cleanse."),
    (86.0, 89.8, "The loop continues. Purify by living with the water, not against it."),
]

def build_subs():
    parts = [rect(70, 640, 1140, 72, rx=10, delay=0, fill="#ffffff", sw=3),
             line(70, 640, 1210, 640, delay=0, sw=3)]
    for i, (t0, t1, txt) in enumerate(CUES):
        name = cue_keyframes(t0, t1, fade=0.35)
        st = f"opacity:0;animation:{name} {DUR}s linear forwards"
        parts.append(f'<text x="640" y="684" font-family="\'Trebuchet MS\', \'DejaVu Sans\', sans-serif" '
                     f'font-size="25" font-weight="600" text-anchor="middle" fill="#111" '
                     f'style="{st}">{esc(txt)}</text>')
    return "".join(parts)

# ---------------------------------------------------------------- main ----
def main():
    body = build()
    subs = build_subs()
    defs = """<defs>
<pattern id="hatch" width="10" height="10" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">
<line x1="0" y1="0" x2="0" y2="10" stroke="#8a8a8a" stroke-width="2"/>
</pattern>
</defs>"""
    css = f"<style>{CSS}{chr(10).join(KF)}</style>"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="A Day in the Purification Pod — animated infomercial">
<title>A Day in the Purification Pod — 90s animated infomercial</title>
<desc>Low-fi vector animation of a routine day in a regenerative ecological society: homecoming, compost and greywater loops, algae sleeping pod purification, morning chores and tea.</desc>
{css}{defs}
<rect width="{W}" height="{H}" fill="#ffffff"/>
{body}
{subs}
</svg>"""
    with open("purification_pod_day.svg", "w") as f:
        f.write(svg)
    html = """<!doctype html><html><head><meta charset="utf-8">
<title>A Day in the Purification Pod</title>
<style>html,body{margin:0;height:100%;background:#fff;display:grid;place-items:center}
svg{max-width:100vw;max-height:100vh;width:100vw;height:100vh}
button{position:fixed;right:14px;bottom:14px;font:14px sans-serif;padding:8px 12px}</style>
</head><body>
<object id="m" data="purification_pod_day.svg" type="image/svg+xml"></object>
<button onclick="location.reload()">replay</button>
</body></html>"""
    with open("player.html", "w") as f:
        f.write(html)
    print(f"scenes:{CUE_N} bytes:{len(svg)}")

if __name__ == "__main__":
    main()
