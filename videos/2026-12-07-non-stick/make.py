"""Episode 24 (long): How non-stick pans stop food sticking (and how the coating stays on). Posts 16:00 on 7 Dec 2026.
    python3 -I videos/2026-12-07-non-stick/make.py tts | stills ... | render videos/2026-12-07-non-stick.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "non-stick", episode=24, title="How is non-stick *stuck* to the pan?",
    lines=[
        "Nothing sticks to non-stick. So how is it stuck on?",
        "Before it's coated, the pan is blasted with grit until it's covered in tiny pits.",
        "Then the coating is sprayed on and baked in a hot oven, so it sets inside every pit and grips on.",
        "The coating itself is a plastic called P, T, F, E. A chain of carbon, wrapped in fluorine atoms.",
        "Those fluorine atoms repel almost everything, so egg, cheese and water have nothing to grab.",
        "It's one of the slipperiest solids ever made.",
        "And it was found by accident. In nineteen thirty-eight, chemist Roy Plunkett was working on new fridge gases. He opened a cylinder, and nothing came out.",
        "But it still weighed the same. He sawed it open and found a slippery white wax.",
        "Years later, French engineer Marc Greg-wahr was using it on his fishing gear. His wife, Colette, asked: could it stop food sticking to her pans?",
        "It could. They called their company Teffal: teflon plus aluminium.",
        "What always sticks in your pan, even the non-stick one? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "*Nothing* sticks to non-stick. So how is it *stuck on*?",
        "Before it's coated, the pan is *blasted* with grit until it's covered in *tiny pits*.",
        "Then the coating is sprayed on and *baked* in a hot oven, so it sets inside every pit and *grips on*.",
        "The coating itself is a plastic called P, T, F, *E*. A chain of *carbon*, wrapped in *fluorine* atoms.",
        "Those fluorine atoms *repel* almost everything, so egg, cheese and water have *nothing to grab*.",
        "It's one of the *slipperiest* solids ever made.",
        "And it was found by *accident*. In *1938*, chemist *Roy Plunkett* was working on new fridge gases. He opened a cylinder, and *nothing* came out.",
        "But it still weighed *the same*. He sawed it open and found a slippery *white wax*.",
        "Years later, French engineer *Marc Grégoire* was using it on his *fishing* gear. His wife, *Colette*, asked: could it stop food sticking to her *pans*?",
        "It could. They called their company *Tefal*: *TEF*lon plus *AL*uminium.",
        "What always *sticks* in your pan, even the non-stick one? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

# ---------------- palette ----------------
COAT = (48, 52, 62)
COAT_WET = (96, 102, 118)
RIM = (126, 132, 146)
PANOUT = (70, 74, 86)
HANDLE_C = (40, 42, 50)
METAL = (198, 204, 214)
METAL_D = (150, 158, 172)
GRIT = (214, 160, 96)
EGGW = (250, 248, 240)
YOLK = (255, 186, 40)
CHEESE = (255, 214, 90)
WATERC = (80, 160, 240)
CARB = (96, 102, 118)
FLU = (96, 214, 120)
CYL = (110, 146, 196)
CYL_D = (80, 108, 150)
WAX = (250, 250, 244)
PANEL = (16, 26, 44)
TOP = 372

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def rot(pt, c, ang):
    x, y = pt[0] - c[0], pt[1] - c[1]
    ca, sa = math.cos(ang), math.sin(ang)
    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)

def rnd(i):
    v = math.sin(i * 12.9898 + 4.1) * 43758.5453
    return v - math.floor(v)

# ---------------- asks (comment + follow), top slot ----------------
def plus_button(p, cx, cy, k, t, t0):
    if k <= 0: return
    r = 40 * eback(clamp(k))
    p.circle(cx, cy, r, fill=RED)
    p.line([(cx - r * .45, cy), (cx + r * .45, cy)], fill=WHITE, width=10)
    p.line([(cx, cy - r * .45), (cx, cy + r * .45)], fill=WHITE, width=10)
    if t > t0 + 0.4:
        u = (t - t0 - 0.4) % 1.1 / 1.1
        p.circle(cx, cy, lerp(44, 70, u), outline=YEL, width=7 * (1 - u) + 1)

def comment_bubble(p, cx, cy, k, t, sc0=1.0):
    if k <= 0: return
    sc = eback(clamp(k)) * sc0
    w, h = 300 * sc, 170 * sc
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40 * sc, fill=WHITE, shadow=True)
    p.poly([(cx - w * 0.25, cy + h / 2 - 4), (cx - w * 0.38, cy + h / 2 + 50 * sc), (cx - w * 0.05, cy + h / 2 - 4)], WHITE)
    for i in range(3):
        jy = -12 * max(0.0, math.sin(t * 7 - i * 0.9)) * sc
        p.circle(cx + (i - 1) * 64 * sc, cy + jy, 18 * sc, fill=INK)

ASK = (4.0, 8.0)
FOLLOW = (8.4, 12.4)
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.36)
        pill(p, 590, TOP, "WHAT STICKS IN YOUR PAN? COMMENT", kq, bg=WHITE, size=34)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

def top_free(t):
    return not (ASK[0] - 0.3 < t < FOLLOW[1] + 0.1)

# ---------------- drawings ----------------
def egg(p, x, y, s=1.0, flat=0.55):
    with p.flat():
        for dx, dy, r in ((-30, 0, 50), (22, -10, 44), (12, 20, 40), (-14, -22, 36), (36, 14, 30)):
            p.ell([x + (dx - r) * s, y + (dy * flat - r * flat) * s, x + (dx + r) * s, y + (dy * flat + r * flat) * s], fill=EGGW)
        p.ell([x - 22 * s, y - 20 * flat * s - 4 * s, x + 22 * s, y + 20 * flat * s - 4 * s], fill=YOLK)
        p.ell([x - 10 * s, y - 12 * flat * s - 8 * s, x - 2 * s, y - 4 * flat * s - 8 * s], fill=(255, 232, 150))

def cheese(p, x, y, s=1.0, ang=0.0):
    pts = [(-50, 30), (50, 30), (50, -10), (-50, -30)]
    pts = [rot((x + a * s, y + b * s), (x, y), ang) for a, b in pts]
    p.poly(pts, CHEESE)
    with p.flat():
        for hx, hy, hr in ((-20, 8, 8), (18, 12, 6), (30, -4, 5)):
            q = rot((x + hx * s, y + hy * s), (x, y), ang)
            p.circle(q[0], q[1], hr * s, fill=(220, 170, 50))

def drop(p, x, y, s=1.0, col=WATERC):
    with p.flat():
        p.circle(x, y + 10 * s, 26 * s, fill=col)
        p.poly([(x - 22 * s, y + 0 * s), (x, y - 40 * s), (x + 22 * s, y + 0 * s)], col)
        p.circle(x - 8 * s, y + 4 * s, 6 * s, fill=mix(col, WHITE, 0.6))

def pan_side(p, cx, cy, sc, t, egg_x=None, shine=0.0):
    """3/4 view frying pan; (cx, cy) = centre of the rim ellipse."""
    rx, ry, dep = 300 * sc, 100 * sc, 64 * sc
    with p.flat():
        p.line([(cx + rx - 20 * sc, cy + 14 * sc), (cx + rx + 200 * sc, cy - 46 * sc)], HANDLE_C, max(3, 44 * sc))
        p.circle(cx + rx + 200 * sc, cy - 46 * sc, 22 * sc, fill=HANDLE_C)
        p.circle(cx + rx + 196 * sc, cy - 46 * sc, 8 * sc, fill=PANEL)
    p.ell([cx - 0.9 * rx, cy + dep - 0.9 * ry, cx + 0.9 * rx, cy + dep + 0.9 * ry], fill=PANOUT)
    with p.flat():
        p.poly([(cx - rx, cy), (cx - 0.9 * rx, cy + dep), (cx + 0.9 * rx, cy + dep), (cx + rx, cy)], PANOUT)
        p.ell([cx - rx, cy - ry, cx + rx, cy + ry], fill=RIM)
        p.ell([cx - rx + 16 * sc, cy - ry + 10 * sc, cx + rx - 16 * sc, cy + ry - 8 * sc], fill=COAT)
        if shine > 0:
            u = (t * 0.35) % 1.0
            p.arc([cx - rx * 0.75, cy - ry * 0.7, cx + rx * 0.75, cy + ry * 0.7], 200 + 60 * u, 230 + 60 * u, mix(COAT, (150, 160, 180), shine), max(2, 8 * sc))
    if egg_x is not None:
        egg(p, cx + egg_x * sc, cy + 6 * sc, 1.25 * sc)

def magnifier(p, cx, cy, r, k):
    if k <= 0: return
    s = eback(clamp(k))
    with p.flat():
        a = math.radians(45)
        p.line([(cx + r * s * math.cos(a), cy + r * s * math.sin(a)), (cx + (r + 90) * s * math.cos(a), cy + (r + 90) * s * math.sin(a))], (150, 110, 60), 22 * s)
        p.circle(cx, cy, r * s, outline=WHITE, width=12 * s)

# ---------------- scene 1: the hook ----------------
@V.scene(0)
def hook(p, t, L):
    a0, e0 = L(0)
    ex = 150 * math.sin(t * 2.4) + 20 * math.sin(t * 5.1)
    k0 = eback(prog(t, -0.2, 0.25))
    pan_side(p, 470, 760, 1.0 * k0 + 0.01, t, egg_x=ex, shine=1.0)
    # skid lines behind the egg
    v = math.cos(t * 2.4)
    with p.flat():
        for j in range(3):
            x0 = 470 + ex - (60 + j * 26) * (1 if v > 0 else -1)
            p.line([(x0, 752 + j * 14 - 14), (x0 - 50 * (1 if v > 0 else -1), 752 + j * 14 - 14)], mix(COAT, WHITE, 0.6 * abs(v)), 5)
    pill(p, 540, TOP, "NOTHING STICKS TO NON-STICK", bump(t, -1, 0, 1.75, 1.95), bg=WHITE, size=42)
    pill(p, 540, TOP, "SO HOW IS IT STUCK ON?", prog(t, 1.95, 2.2), bg=YEL, size=46)
    q = prog(t, 2.0, 2.3)
    if q > 0:
        p.text((540, 540), "?", f2("anton", int(140 * eback(q)) + 1), YEL)
    magnifier(p, 300, 770, 70, prog(t, 2.6, 2.95))

# ---------------- scene 2: grit blast, coat, bake ----------------
PX0, PX1, PY0, PY1 = 90, 990, 600, 1060
SY, CY = 930, 872
NPTS = 64
def rough_pts():
    pts = []
    for i in range(NPTS + 1):
        x = PX0 + 10 + (PX1 - PX0 - 20) * i / NPTS
        d = (12 + 56 * rnd(i)) if i % 2 else 3 * rnd(i + 99)
        pts.append((x, d))
    return pts
RP = rough_pts()

def panel_frame(p, k, glow=0.0):
    s = eback(clamp(k))
    cx, cy = (PX0 + PX1) / 2, (PY0 + PY1) / 2
    w, h = (PX1 - PX0) / 2 * s, (PY1 - PY0) / 2 * s
    if glow > 0:
        p.rr([cx - w - 10, cy - h - 10, cx + w + 10, cy + h + 10], 40, fill=mix(BG2, ORANGE, 0.55 * glow))
    p.rr([cx - w, cy - h, cx + w, cy + h], 32, fill=PANEL)

@V.scene(1, 2)
def blast(p, t, L):
    a1, e1 = L(1); a2, e2 = L(2)
    k0 = prog(t, a1 - 0.3, a1 + 0.15)
    bake = bump(t, a2 + 3.1, a2 + 3.6, a2 + 5.2, a2 + 6.0)
    # inset pan + zoom lines
    pan_side(p, 210, 500, 0.3, t, egg_x=None)
    kz = prog(t, a1 - 0.2, a1 + 0.3)
    if kz > 0:
        with p.flat():
            p.line([(250, 534), (PX0 + 20, PY0 + 6)], mix(BG2, WHITE, 0.7 * kz), 4)
            p.line([(290, 534), (PX1 - 20, PY0 + 6)], mix(BG2, WHITE, 0.7 * kz), 4)
        p.circle(270, 512, 26, outline=WHITE, width=6)
    panel_frame(p, k0, glow=bake)
    if k0 < 0.95: return
    pill(p, 720, 500, "ZOOMED IN", bump(t, a1 + 0.2, a1 + 0.5, a1 + 2.4, a1 + 2.7), bg=WHITE, size=30)
    # blasting progress
    nx = lerp(PX0 + 40, PX1 - 40, eio(prog(t, a1 + 0.9, a1 + 4.6)))
    blasting = a1 + 0.7 < t < a1 + 4.9
    def kpit(x):
        if t > a1 + 4.8: return 1.0
        if t < a1 + 0.8: return 0.0
        return clamp((nx - x) / 50)
    surf = [(x, SY + d * kpit(x)) for x, d in RP]
    with p.flat():
        p.poly(surf + [(PX1 - 10, PY1 - 16), (PX0 + 10, PY1 - 16)], METAL)
        p.line([(PX0 + 14, PY1 - 40), (PX1 - 14, PY1 - 40)], METAL_D, 6)
    # coating
    sx = lerp(PX0 + 40, PX1 - 40, eio(prog(t, a2 + 0.4, a2 + 2.9)))
    spraying = a2 + 0.2 < t < a2 + 3.1
    def kc(x):
        if t > a2 + 3.0: return 1.0
        if t < a2 + 0.3: return 0.0
        return clamp((sx - x) / 60)
    if t > a2 + 0.3:
        col = mix(COAT_WET, COAT, prog(t, a2 + 3.2, a2 + 4.6))
        top = [(x, y - (y - CY) * kc(x)) for x, y in surf]
        with p.flat():
            p.poly(top + surf[::-1], col)
            # roots highlight: outline the coating where it fills the pits
            kr = bump(t, a2 + 4.5, a2 + 4.8, 99, 100)
            if kr > 0:
                g = 0.6 + 0.4 * math.sin(t * 8)
                p.line(surf, mix(col, YEL, kr * g), 6)
    # grit nozzle
    if a1 + 0.5 < t < a1 + 5.2:
        kn = bump(t, a1 + 0.5, a1 + 0.8, a1 + 4.9, a1 + 5.2)
        with p.flat():
            p.line([(nx, PY0 + 8), (nx, 640)], mix(PANEL, (90, 96, 110), kn), 16)
            p.rr([nx - 30, 640, nx + 30, 700], 10, fill=mix(PANEL, (170, 176, 190), kn))
            p.poly([(nx - 16, 700), (nx + 16, 700), (nx + 8, 724), (nx - 8, 724)], mix(PANEL, (170, 176, 190), kn))
            if blasting:
                for j in range(18):
                    u = (t * 2.6 + j * 0.377) % 1.0
                    spread = (rnd(j) - 0.5) * 120
                    x = nx + spread * u
                    y = lerp(728, SY + 10, u)
                    p.circle(x, y, 5, fill=GRIT)
                for j in range(4):
                    u = (t * 5 + j * 0.25) % 1.0
                    sparkle(p, nx + (rnd(j + 7) - 0.5) * 100, SY + 6, 14 * (1 - u), fill=YEL)
        pill(p, nx, 588, "GRIT", kn, bg=GRIT, size=30)
    # spray nozzle
    if a2 + 0.1 < t < a2 + 3.4:
        ks = bump(t, a2 + 0.1, a2 + 0.4, a2 + 3.1, a2 + 3.4)
        with p.flat():
            p.line([(sx, PY0 + 8), (sx, 640)], mix(PANEL, (90, 96, 110), ks), 16)
            p.rr([sx - 30, 640, sx + 30, 700], 10, fill=mix(PANEL, (120, 180, 255), ks))
            if spraying:
                for j in range(16):
                    u = (t * 2.2 + j * 0.41) % 1.0
                    x = sx + (rnd(j + 30) - 0.5) * 140 * u
                    y = lerp(708, CY - 6, u)
                    p.circle(x, y, 7, fill=COAT_WET)
        pill(p, sx, 588, "COATING", ks, bg=BLUE, size=30)
    # bake: heat shimmer
    if bake > 0:
        with p.flat():
            for j in range(8):
                u = (t * 0.9 + j * 0.27) % 1.0
                x = PX0 + 80 + j * 110
                pts = [(x + 10 * math.sin(v * 0.7 + t * 6 + j), lerp(PY1 - 30, PY0 + 60, u) - v * 9) for v in range(10)]
                p.line(pts, mix(PANEL, ORANGE, 0.8 * bake * math.sin(math.pi * u)), 6)
    # tug test: the coating stays put
    kt = bump(t, a2 + 4.9, a2 + 5.1, 99, 100)
    if kt > 0:
        pull = 14 * math.sin(t * 14) * prog(t, a2 + 5.0, a2 + 5.2)
        with p.flat():
            p.arrow((540, CY - 10), (540, 720 + pull), mix(PANEL, WHITE, kt), 12, 34)
        tick(p, 700, 760, 40, prog(t, a2 + 5.3, a2 + 5.55))
    # labels under the panel
    pill(p, 300, 1110, "TINY PITS", bump(t, a1 + 3.4, a1 + 3.7, a2 + 0.2, a2 + 0.4), bg=YEL, size=32)
    pill(p, 300, 1110, "SPRAYED ON", bump(t, a2 + 0.4, a2 + 0.7, a2 + 3.0, a2 + 3.2), bg=BLUE, size=32)
    pill(p, 300, 1110, "BAKED", bump(t, a2 + 3.2, a2 + 3.5, a2 + 4.6, a2 + 4.8), bg=ORANGE, size=32)
    pill(p, 780, 1110, "METAL PAN", bump(t, a1 + 1.0, a1 + 1.3, a2 + 3.0, a2 + 3.2), bg=METAL, size=30)
    pill(p, 300, 1110, "SETS IN EVERY PIT", prog(t, a2 + 4.6, a2 + 4.9), bg=YEL, size=32)
    pill(p, 800, 1110, "GRIPS ON", prog(t, a2 + 5.2, a2 + 5.5), bg=GREEN, size=32)
    if top_free(t):
        pill(p, 540, TOP, "BAKED ON, GRIPPING THE PITS", prog(t, FOLLOW[1] + 0.1, FOLLOW[1] + 0.35), bg=YEL, size=40)
    early_asks(p, t)

# ---------------- scene 3: PTFE, fluorine repels, slippery ----------------
NC = 8
def cpos(i):
    return 155 + i * 110, 700 + (-26 if i % 2 else 26)

def molecule(p, t, kc, kf, sheath=0.0, dy=0.0):
    with p.flat():
        if sheath > 0:
            g = 0.5 + 0.5 * math.sin(t * 4)
            p.rr([100, 560 + dy, 980, 840 + dy], 140, fill=mix(BG2, FLU, 0.18 * sheath * (0.7 + 0.3 * g)))
        n = kc * NC
        pts = [cpos(i) for i in range(NC) if i < n]
        pts = [(x, y + dy) for x, y in pts]
        if len(pts) > 1:
            p.line(pts, CARB, 14)
    for i in range(NC):
        x, y = cpos(i); y += dy
        kfi = prog(kf * (NC + 3), i, i + 2.5)
        if kfi > 0:
            s = eback(kfi)
            for sgn in (-1, 1):
                fx, fy = x, y + sgn * 80
                with p.flat():
                    p.line([(x, y), (fx, y + sgn * 80 * s)], CARB, 8)
                p.circle(fx, y + sgn * 80 * s, 34 * s, fill=FLU)
                if s > 0.6:
                    p.text((fx, y + sgn * 80 * s + 2), "F", f2("anton", int(34 * s)), INK)
        kci = clamp(n - i)
        if kci > 0:
            s = eback(kci)
            p.circle(x, y, 30 * s, fill=CARB)
            if s > 0.6:
                p.text((x, y + 2), "C", f2("anton", int(30 * s)), WHITE)

def food_bounce(p, kind, x0, t, t0):
    if t < t0 - 0.6: return
    u = t - (t0 - 0.6)
    if u < 0.6:
        y = lerp(430, 590, eio(u / 0.6)); x = x0; ang = 0
    else:
        w = u - 0.6
        y = 590 - 110 * (1 - math.exp(-w * 5)) + 8 * math.sin(t * 3 + x0)
        x = x0 + 30 * (1 - math.exp(-w * 4)) * (1 if x0 > 540 else -1)
        ang = 0.3 * math.sin(t * 2 + x0)
    if kind == "egg": egg(p, x, y, 0.9, flat=0.8)
    elif kind == "cheese": cheese(p, x, y, 1.0, ang)
    else: drop(p, x, y, 1.1)
    k = bump(t, t0, t0 + 0.05, t0 + 0.4, t0 + 0.6)
    if k > 0:
        with p.flat():
            for j in range(5):
                a = math.pi + j * math.pi / 4
                p.line([(x0 + 50 * math.cos(a), 610 + 30 * math.sin(a)), (x0 + 80 * math.cos(a), 610 + 50 * math.sin(a))], mix(BG2, YEL, k), 6)

@V.scene(3, 5)
def ptfe(p, t, L):
    a3, e3 = L(3); a4, e4 = L(4); a5, e5 = L(5)
    # the coating slab, then the letters
    ks = bump(t, a3 - 0.3, a3 + 0.1, a3 + 1.7, a3 + 2.0)
    if ks > 0:
        s = eback(ks)
        p.rr([540 - 380 * s, 680 - 60 * s, 540 + 380 * s, 680 + 60 * s], 30, fill=COAT)
        with p.flat():
            u = (t * 0.6) % 1.0
            x1 = 540 + lerp(-330, 150, u) * s
            p.line([(x1, 652), (x1 + 180 * s, 652)], (110, 118, 136), 6)
        pill(p, 540, 820, "A PLASTIC", prog(t, a3 + 0.9, a3 + 1.2), bg=WHITE, size=36)
    kl = bump(t, a3 + 1.8, a3 + 1.9, a3 + 3.4, a3 + 3.7)
    if kl > 0:
        for j, ch in enumerate("PTFE"):
            kk = prog(t, a3 + 1.85 + j * 0.36, a3 + 2.1 + j * 0.36) * kl
            if kk > 0:
                p.text((300 + j * 160, 690), ch, f2("anton", int(220 * eback(kk)) + 1), YEL)
    kc = prog(t, a3 + 3.4, a3 + 4.6)
    kf = prog(t, a3 + 4.6, a3 + 6.0)
    out = 1 - prog(t, a5 - 0.3, a5 + 0.2)
    dy = -110 * eio(prog(t, a5 - 0.3, a5 + 0.3))
    if kc > 0:
        molecule(p, t, kc, kf, sheath=prog(t, a4 - 0.2, a4 + 0.4) * (1 - 0.6 * prog(t, a5, a5 + 0.5)), dy=dy)
    pill(p, 150, 880 + dy, "CARBON", bump(t, a3 + 3.6, a3 + 3.9, a4 + 0.2, a4 + 0.5), bg=CARB, fg=WHITE, size=28)
    pill(p, 880, 520, "FLUORINE", bump(t, a3 + 5.0, a3 + 5.3, a4 + 2.2, a4 + 2.5), bg=FLU, size=30)
    # repel pulses
    kr = bump(t, a4 + 0.4, a4 + 0.7, a4 + 2.3, a4 + 2.6)
    if kr > 0:
        with p.flat():
            for i in range(0, NC, 2):
                x, y = cpos(i)
                for sgn in (-1, 1):
                    u = (t * 1.5 + i * 0.2) % 1.0
                    yy = y + sgn * (130 + 50 * u)
                    p.arrow((x, yy - sgn * 20), (x, yy + sgn * 20), mix(BG2, FLU, kr * (1 - u)), 6, 18)
    # food bounces off
    if t < a5 + 0.2:
        food_bounce(p, "egg", 260, t, a4 + 2.7)
        food_bounce(p, "cheese", 540, t, a4 + 3.15)
        food_bounce(p, "water", 820, t, a4 + 3.6)
    pill(p, 540, 960, "NOTHING TO GRAB", bump(t, a4 + 4.3, a4 + 4.6, a5 - 0.2, a5 + 0.1), bg=WHITE, size=40)
    # slippery: egg sliding on a long slab
    k5 = prog(t, a5 - 0.2, a5 + 0.2)
    if k5 > 0:
        s = eback(k5)
        p.rr([540 - 450 * s, 960, 540 + 450 * s, 1010], 20, fill=COAT)
        u = ((t - a5) * 0.8) % 1.0
        x = lerp(100, 980, u)
        a = math.sin(math.pi * u)
        with p.flat():
            for j in range(4):
                p.line([(x - 70 - j * 30, 920 + j * 10 - 10), (x - 130 - j * 40, 920 + j * 10 - 10)], mix(BG2, WHITE, 0.5 * a * k5), 5)
        if a > 0.05:
            egg(p, x, 930, 0.9 * min(1.0, a * 3), flat=0.6)
    if top_free(t):
        pill(p, 540, TOP, "THE COATING: PTFE", bump(t, a3 - 0.2, a3 + 0.1, a3 + 3.4, a3 + 3.6), bg=WHITE, size=42)
        pill(p, 540, TOP, "CARBON WRAPPED IN FLUORINE", bump(t, a3 + 3.6, a3 + 3.85, a4 - 0.1, a4 + 0.1), bg=FLU, size=40)
        pill(p, 540, TOP, "FLUORINE REPELS ALMOST EVERYTHING", bump(t, a4 + 0.1, a4 + 0.35, a5 - 0.2, a5), bg=WHITE, size=34)
        pill(p, 540, TOP, "ONE OF THE SLIPPERIEST SOLIDS", prog(t, a5, a5 + 0.25), bg=YEL, size=38)

# ---------------- scene 4: 1938, the cylinder that came up empty ----------------
CX0, CX1, CTOP, CBOT, CCUT = 520, 680, 580, 1000, 790
def cyl_top_pts():
    pts = [(CX0, CCUT)]
    r = (CX1 - CX0) / 2
    for j in range(13):
        a = math.pi + j * math.pi / 12
        pts.append(((CX0 + CX1) / 2 + r * math.cos(a), CTOP + r + r * math.sin(a)))
    pts.append((CX1, CCUT))
    return pts

def fridge(p, cx, cy, k):
    if k <= 0: return
    s = eback(clamp(k))
    p.rr([cx - 70 * s, cy - 110 * s, cx + 70 * s, cy + 110 * s], 18 * s, fill=WHITE)
    with p.flat():
        p.line([(cx - 70 * s, cy - 30 * s), (cx + 70 * s, cy - 30 * s)], EDGE, max(2, 5 * s))
        p.line([(cx + 44 * s, cy - 80 * s), (cx + 44 * s, cy - 50 * s)], EDGE, max(2, 8 * s))
        p.line([(cx + 44 * s, cy - 10 * s), (cx + 44 * s, cy + 40 * s)], EDGE, max(2, 8 * s))
    sparkle(p, cx - 10 * s, cy + 40 * s, 30 * s, fill=BLUE)

@V.scene(6, 7)
def lab(p, t, L):
    a6, e6 = L(6); a7, e7 = L(7)
    k0 = prog(t, a6 - 0.3, a6 + 0.2)
    s0 = eback(k0)
    # scale
    p.rr([440, 1000, 760, 1026], 10, fill=(170, 176, 190))
    p.rr([470, 1026, 730, 1090], 14, fill=(120, 128, 144))
    dial_k = prog(t, a6 + 0.3, a6 + 0.7)
    if dial_k > 0:
        ds = eback(dial_k)
        with p.flat():
            p.line([(470, 1060), (330, 1060), (330, 960)], (120, 128, 144), 10)
        p.circle(250, 900, 96 * ds, fill=WHITE)
        with p.flat():
            p.arc([250 - 80 * ds, 900 - 80 * ds, 250 + 80 * ds, 900 + 80 * ds], 200, 340, EDGE, max(2, 10 * ds))
            p.arc([250 - 80 * ds, 900 - 80 * ds, 250 + 80 * ds, 900 + 80 * ds], 310, 340, GREEN, max(2, 10 * ds))
            wob = 0.12 * math.sin((t - a7) * 18) * bump(t, a7 + 0.1, a7 + 0.2, a7 + 0.9, a7 + 1.2)
            ang = math.radians(-35) + wob
            p.line([(250, 900), (250 + 70 * ds * math.cos(ang), 900 + 70 * ds * math.sin(ang))], RED, max(2, 9 * ds))
            p.circle(250, 900, 12 * ds, fill=INK)
        pill(p, 250, 1030, "WEIGHT", dial_k, bg=WHITE, size=26)
    # cylinder (splits after the saw)
    lift = eio(prog(t, a7 + 3.0, a7 + 3.6))
    lower = [(CX0, CCUT), (CX1, CCUT), (CX1, CBOT), (CX0, CBOT)]
    p.rr([CX0, CCUT - 20, CX1, CBOT], 30, fill=CYL)
    with p.flat():
        p.rect([CX0 + 18, CCUT, CX0 + 36, CBOT - 30], fill=mix(CYL, WHITE, 0.25))
    if lift > 0.02:
        with p.flat():
            p.ell([CX0, CCUT - 22, CX1, CCUT + 22], fill=(30, 40, 56))
            kw = prog(t, a7 + 3.2, a7 + 3.5)
            if kw > 0:
                sw = eback(kw)
                for dx, dy, r in ((-34, -6, 44), (18, -16, 48), (50, 0, 30), (-58, 4, 24), (0, -30, 34)):
                    p.ell([600 + (dx - r) * sw, CCUT + (dy - r * 0.6) * sw - 4, 600 + (dx + r) * sw, CCUT + (dy + r * 0.6) * sw - 4], fill=WAX)
        if prog(t, a7 + 3.5, a7 + 3.8) > 0:
            for j in range(4):
                u = (t * 0.9 + j * 0.25) % 1.0
                sparkle(p, 560 + j * 30, CCUT - 30 - 60 * u, 16 * math.sin(math.pi * u), fill=WHITE)
    piv = (CX1 + 10, CCUT)
    ang = -0.9 * lift
    off = (120 * lift, -160 * lift)
    tp = [rot(q, piv, ang) for q in cyl_top_pts()]
    tp = [(x + off[0], y + off[1]) for x, y in tp]
    p.poly(tp, CYL)
    # neck and valve
    nk = [rot(q, piv, ang) for q in [(580, 560), (620, 560), (620, CTOP + 6), (580, CTOP + 6)]]
    p.poly([(x + off[0], y + off[1]) for x, y in nk], CYL_D)
    vc = rot((600, 530), piv, ang); vc = (vc[0] + off[0], vc[1] + off[1])
    spin = 3.0 * eio(prog(t, a6 + 6.2, a6 + 7.0))
    with p.flat():
        p.circle(vc[0], vc[1], 40, outline=RED, width=10)
        for j in range(3):
            a = spin + j * 2 * math.pi / 3
            p.line([vc, (vc[0] + 38 * math.cos(a), vc[1] + 38 * math.sin(a))], RED, 7)
        p.circle(vc[0], vc[1], 9, fill=RED)
    # gas label on the cylinder
    if lift < 0.05:
        pill(p, 600, 700, "GAS", k0, bg=WHITE, size=30)
    # nothing came out: dashed puff where gas should be
    kn = bump(t, a6 + 7.1, a6 + 7.4, a7 + 0.2, a7 + 0.5)
    if kn > 0:
        with p.flat():
            for j in range(10):
                a = j * 2 * math.pi / 10 + t * 0.6
                p.circle(740 + 70 * math.cos(a), 486 + 40 * math.sin(a), 8, fill=mix(BG2, WHITE, kn * 0.8))
        cross(p, 740, 486, 40, prog(t, a6 + 8.3, a6 + 8.45) * kn, shake_t=t - a6 - 8.3)
    # 1938 + fridge
    ky = prog(t, a6 + 1.7, a6 + 2.0)
    if ky > 0:
        p.text((260, 560), "1938", f2("anton", int(120 * eback(ky)) + 1), YEL)
    pill(p, 260, 650, "ROY PLUNKETT", bump(t, a6 + 2.7, a6 + 3.0, 99, 100), bg=WHITE, size=30)
    fridge(p, 860, 820, bump(t, a6 + 4.4, a6 + 4.7, a6 + 6.0, a6 + 6.3))
    pill(p, 860, 990, "FRIDGE GASES", bump(t, a6 + 4.5, a6 + 4.8, a6 + 6.0, a6 + 6.3), bg=BLUE, size=28)
    # same weight
    pill(p, 250, 770, "SAME!", bump(t, a7 + 0.8, a7 + 1.1, 99, 100), bg=GREEN, size=34)
    # saw
    ksw = bump(t, a7 + 1.9, a7 + 2.1, a7 + 2.95, a7 + 3.1)
    if ksw > 0:
        sx = 760 + 40 * math.sin(t * 22)
        with p.flat():
            blade = [(sx - 230, CCUT - 14), (sx + 40, CCUT - 14), (sx + 40, CCUT + 10), (sx - 230, CCUT + 10)]
            p.poly(blade, mix(BG2, (210, 214, 222), ksw))
            teeth = []
            for j in range(14):
                teeth += [(sx - 230 + j * 19, CCUT + 10), (sx - 220 + j * 19, CCUT + 22)]
            p.line(teeth, mix(BG2, (210, 214, 222), ksw), 4)
            p.rr([sx + 30, CCUT - 34, sx + 130, CCUT + 30], 14, fill=mix(BG2, (150, 100, 60), ksw))
            for j in range(5):
                u = (t * 3 + j * 0.2) % 1.0
                p.circle(CX1 - 10 + 20 * rnd(j), CCUT + 20 + 90 * u, 5, fill=mix(BG2, (200, 200, 210), ksw * (1 - u)))
    pill(p, 790, 1120, "SLIPPERY WHITE WAX", prog(t, a7 + 3.6, a7 + 3.9), bg=WHITE, size=30)
    if top_free(t):
        pill(p, 540, TOP, "FOUND BY ACCIDENT", bump(t, a6 - 0.2, a6 + 0.1, a6 + 1.6, a6 + 1.8), bg=YEL, size=44)
        pill(p, 540, TOP, "A CHEMIST AT WORK ON FRIDGE GASES", bump(t, a6 + 1.8, a6 + 2.05, a6 + 5.8, a6 + 6.0), bg=WHITE, size=32)
        pill(p, 540, TOP, "HE OPENED THE GAS...", bump(t, a6 + 6.0, a6 + 6.25, a6 + 8.0, a6 + 8.2), bg=WHITE, size=42)
        pill(p, 540, TOP, "NOTHING CAME OUT", bump(t, a6 + 8.2, a6 + 8.45, a7 - 0.1, a7 + 0.1), bg=RED, fg=WHITE, size=44)
        pill(p, 540, TOP, "BUT IT WEIGHED THE SAME", bump(t, a7 + 0.1, a7 + 0.35, a7 + 1.8, a7 + 2.0), bg=GREEN, size=40)
        pill(p, 540, TOP, "SO HE SAWED IT OPEN", prog(t, a7 + 2.0, a7 + 2.25), bg=YEL, size=42)

# ---------------- scene 5: fishing gear, Colette's pans, Tefal ----------------
def rod(p, t, dx, k):
    if k <= 0: return
    tip = (820 + dx + 12 * math.sin(t * 3), 500 + 10 * math.sin(t * 3 + 1))
    base = (170 + dx, 1050)
    ctrl = (420 + dx, 640)
    pts = []
    for j in range(21):
        u = j / 20
        x = (1 - u) ** 2 * base[0] + 2 * (1 - u) * u * ctrl[0] + u * u * tip[0]
        y = (1 - u) ** 2 * base[1] + 2 * (1 - u) * u * ctrl[1] + u * u * tip[1]
        pts.append((x, y))
    with p.flat():
        p.line(pts, (60, 64, 76), 14)
        p.line(pts[:5], (150, 100, 60), 26)
        p.circle(300 + dx, 900, 34, fill=(170, 176, 190))
        p.circle(300 + dx, 900, 12, fill=(90, 96, 110))
        fy = 1000 + 8 * math.sin(t * 2.5)
        p.line([tip, (880 + dx, fy)], mix(BG2, WHITE, 0.7), 3)
        p.circle(880 + dx, fy, 16, fill=RED)
        p.rect([864 + dx, fy, 896 + dx, fy + 12], fill=WHITE)
        for j in range(3):
            pts2 = [(x + dx, 1030 + j * 18 + 6 * math.sin(x / 30 + t * 3 + j)) for x in range(560, 1001, 10)]
            p.line(pts2, mix(BG2, BLUE, 0.8 - j * 0.2), 8)

def flag_fr(p, cx, cy, k):
    if k <= 0: return
    s = eback(clamp(k))
    w, h = 60 * s, 80 * s
    with p.flat():
        p.line([(cx - 1.5 * w - 6, cy - h / 2), (cx - 1.5 * w - 6, cy + h * 1.4)], EDGE, max(2, 6 * s))
    for j, c in enumerate(((40, 80, 200), WHITE, (230, 60, 70))):
        wave = 6 * math.sin(p_t[0] * 4 + j)
        p.rect([cx - 1.5 * w + j * w, cy - h / 2 + wave, cx - 0.5 * w + j * w, cy + h / 2 + wave], fill=c)
p_t = [0.0]

def word_parts(p, x_c, y, a, b, size, kb, col_a=WHITE, col_b=WHITE, fade_b=0.0, dx_a=0.0, dy_a=0.0):
    """Draw word a+b centred at x_c; returns nothing. b fades with fade_b; a moves by (dx_a, dy_a)."""
    f = f2("anton", size)
    wa, wb = f.getlength(a) / S, f.getlength(b) / S
    x0 = x_c - (wa + wb) / 2
    if kb > 0:
        p.text((x0 + dx_a, y + dy_a), a, f, col_a, anchor="lm")
        if fade_b < 1:
            p.text((x0 + wa, y), b, f, mix(BG2, col_b, 1 - fade_b), anchor="lm")
    return x0, wa, wb

@V.scene(8, 9)
def tefal(p, t, L):
    a8, e8 = L(8); a9, e9 = L(9)
    p_t[0] = t
    swap = eio(prog(t, a8 + 4.5, a8 + 5.3))
    rod(p, t, -1000 * swap, prog(t, a8 - 0.3, a8 + 0.2))
    flag_fr(p, 820, 640, bump(t, a8 + 0.9, a8 + 1.2, a8 + 4.3, a8 + 4.6))
    pill(p, 540, 1120, "FISHING GEAR", bump(t, a8 + 3.4, a8 + 3.7, a8 + 4.5, a8 + 4.8), bg=WHITE, size=32)
    # the pan slides in
    gone = prog(t, a9 + 0.6, a9 + 1.0)
    if swap > 0 and gone < 1:
        px = 470 + 900 * (1 - swap)
        ex = 120 * math.sin(t * 2.2)
        pan_side(p, px, 820 - 30 * gone, 0.9 * (1 - gone) + 0.01, t, egg_x=ex if gone < 0.5 else None, shine=1.0)
        q = prog(t, a8 + 7.0, a8 + 7.3) * (1 - prog(t, a9 - 0.1, a9 + 0.15))
        if q > 0:
            p.text((470, 560), "?", f2("anton", int(150 * eback(q)) + 1), YEL)
        pill(p, 470, 1050, "COULD IT WORK ON PANS?", bump(t, a8 + 6.6, a8 + 6.9, a9 + 0.6, a9 + 0.9), bg=YEL, size=34)
    tick(p, 470, 580, 60, bump(t, a9 + 0.05, a9 + 0.3, a9 + 0.8, a9 + 1.0))
    # TEFLON + ALUMINIUM -> TEFAL
    kw = prog(t, a9 + 0.9, a9 + 1.2)
    if kw > 0:
        hl1 = prog(t, a9 + 1.4, a9 + 1.6)
        hl2 = prog(t, a9 + 1.7, a9 + 1.9)
        fade = prog(t, a9 + 2.1, a9 + 2.4)
        m = eio(prog(t, a9 + 2.2, a9 + 2.8))
        size = int(130 * eback(kw)) + 1
        f = f2("anton", 130)
        wt, wl = f.getlength("TEF") / S, f.getlength("LON") / S
        wa, wu = f.getlength("AL") / S, f.getlength("UMINIUM") / S
        x_t = 540 - (wt + wl) / 2
        x_a = 540 - (wa + wu) / 2
        # final positions: TEFAL centred at y 780
        wf = wt + wa
        fx_t, fx_a = 540 - wf / 2, 540 - wf / 2 + wt
        ft = f2("anton", size)
        yt, ya = lerp(560, 800, m), lerp(720, 800, m)
        p.text((lerp(x_t, fx_t, m), yt), "TEF", ft, mix(WHITE, YEL, hl1), anchor="lm")
        p.text((lerp(x_a, fx_a, m), ya), "AL", ft, mix(WHITE, YEL, hl2), anchor="lm")
        if fade < 1:
            p.text((x_t + wt, 560), "LON", ft, mix(BG2, WHITE, 1 - fade), anchor="lm")
            p.text((x_a + wa, 720), "UMINIUM", ft, mix(BG2, WHITE, 1 - fade), anchor="lm")
        if m > 0.95:
            sparkle(p, 540 + wf / 2 + 40, 730, 26 * (0.7 + 0.3 * math.sin(t * 6)), fill=YEL)
    pill(p, 330, 960, "TEFLON", prog(t, a9 + 2.9, a9 + 3.2), bg=WHITE, size=34)
    k_plus = prog(t, a9 + 3.1, a9 + 3.3)
    if k_plus > 0:
        p.text((535, 958), "+", f2("anton", int(90 * eback(k_plus)) + 1), YEL)
    pill(p, 740, 960, "ALUMINIUM", prog(t, a9 + 3.3, a9 + 3.6), bg=WHITE, size=34)
    if top_free(t):
        pill(p, 540, TOP, "YEARS LATER, IN FRANCE", bump(t, a8 - 0.2, a8 + 0.1, a8 + 2.0, a8 + 2.2), bg=WHITE, size=42)
        pill(p, 540, TOP, "ENGINEER MARC GRÉGOIRE", bump(t, a8 + 2.2, a8 + 2.45, a8 + 4.5, a8 + 4.7), bg=WHITE, size=40)
        pill(p, 540, TOP, "HIS WIFE COLETTE ASKED...", bump(t, a8 + 4.7, a8 + 4.95, a9 - 0.2, a9), bg=YEL, size=40)
        pill(p, 540, TOP, "IT COULD", bump(t, a9, a9 + 0.25, a9 + 1.0, a9 + 1.2), bg=GREEN, size=46)
        pill(p, 540, TOP, "THEY CALLED THE COMPANY...", prog(t, a9 + 1.2, a9 + 1.45), bg=WHITE, size=40)

# ---------------- scene 6: what sticks in your pan?; follow ----------------
@V.scene(10, 11)
def outro(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    k0 = eback(prog(t, a10 - 0.3, a10 + 0.15))
    cx, cy, R = 540, 700, 250
    with p.flat():
        p.line([(cx + R * 0.7 * k0, cy + R * 0.7 * k0), (cx + (R + 220) * 0.7 * k0, cy + (R + 220) * 0.7 * k0)], HANDLE_C, 50 * k0 + 1)
    p.circle(cx, cy, R * k0 + 1, fill=RIM)
    p.circle(cx, cy, (R - 22) * k0 + 1, fill=COAT)
    with p.flat():
        u = (t * 0.3) % 1.0
        p.arc([cx - (R - 60) * k0, cy - (R - 60) * k0, cx + (R - 60) * k0, cy + (R - 60) * k0], 200 + 40 * u, 240 + 40 * u, (90, 98, 116), 10)
    ke = prog(t, a10 + 0.3, a10 + 0.6)
    if ke > 0: egg(p, 450, 640, 1.1 * eback(ke), flat=0.85)
    kc = prog(t, a10 + 0.6, a10 + 0.9)
    if kc > 0: cheese(p, 640, 760, 1.2 * eback(kc), 0.3)
    kr = prog(t, a10 + 0.9, a10 + 1.2)
    if kr > 0:
        sk = eback(kr)
        with p.flat():
            p.line([(470 - 50 * sk, 790), (470 + 50 * sk, 830)], (176, 100, 60), 40 * sk + 1)
            p.line([(470 - 30 * sk, 790), (470 + 30 * sk, 814)], (206, 140, 96), 8 * sk + 1)
    q = prog(t, a10 + 1.2, a10 + 1.5)
    if q > 0:
        p.text((860, 520), "?", f2("anton", int(150 * eback(q)) + 1), YEL)
    comment_bubble(p, 540, 1060, prog(t, a10 + 2.9, a10 + 3.2), t, sc0=0.42)
    pill(p, 540, TOP, "WHAT STICKS IN YOUR PAN?", bump(t, a10 - 0.2, a10 + 0.05, a11 - 0.15, a11 + 0.05), bg=YEL, size=42)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a11 + 0.05)

@V.sounds
def cues(L):
    s = lambda i, x: L(i)[0] + x
    out = [(0.05, "pop"), (1.95, "pop"), (2.0, "boing"), (2.6, "pop"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(s(1, 0.9), "whoosh"), (s(1, 3.4), "pop"), (s(2, 0.4), "whoosh"), (s(2, 3.2), "whoosh"), (s(2, 4.6), "ding"), (s(2, 5.0), "thud"), (s(2, 5.3), "pop")]
    out += [(s(3, 0.9), "pop")] + [(s(3, 1.85 + j * 0.36), "pop") for j in range(4)] + [(s(3, 3.4), "whoosh"), (s(3, 4.6), "pop")]
    out += [(s(4, 2.7), "boing"), (s(4, 3.15), "boing"), (s(4, 3.6), "boing"), (s(4, 4.3), "pop"), (s(5, 0.0), "whoosh")]
    out += [(s(6, 1.7), "pop"), (s(6, 2.7), "pop"), (s(6, 4.4), "pop"), (s(6, 6.2), "whoosh"), (s(6, 8.3), "thud")]
    out += [(s(7, 0.8), "ding"), (s(7, 2.0), "whoosh"), (s(7, 2.5), "whoosh"), (s(7, 3.0), "thud"), (s(7, 3.6), "pop")]
    out += [(s(8, 0.9), "pop"), (s(8, 3.4), "pop"), (s(8, 4.5), "whoosh"), (s(8, 6.6), "pop"), (s(8, 7.0), "pop")]
    out += [(s(9, 0.05), "ding"), (s(9, 0.9), "pop"), (s(9, 1.4), "pop"), (s(9, 1.7), "pop"), (s(9, 2.2), "whoosh"), (s(9, 2.8), "cash"), (s(9, 3.3), "pop")]
    out += [(s(10, 0.3), "pop"), (s(10, 0.6), "pop"), (s(10, 0.9), "pop"), (s(10, 1.2), "pop"), (s(10, 2.9), "pop"), (s(11, 0.1), "pop")]
    return out

if __name__ == "__main__":
    V.main()
