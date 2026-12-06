"""Episode 21 (long): Why lifts have a counterweight. Posts 07:00 on 7 Dec 2026.
    python3 -I videos/2026-12-07-lift-counterweight/make.py tts | stills ... | render videos/2026-12-07-lift-counterweight.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "lift-counterweight", episode=21, title="Why do lifts have a *counterweight*?",
    lines=[
        "When your lift goes up, a heavy block comes down.",
        "It's a counterweight, as heavy as the empty lift plus nearly half a full load of passengers.",
        "In a cable lift, the cables run from the lift, up over a grooved wheel at the top, and down to the counterweight.",
        "So the two sides almost balance, like a see-saw with a kid on each end.",
        "That means the motor doesn't have to lift the whole lift. It mostly just overcomes friction, because the weight on the other side does most of the work.",
        "And the motor doesn't wind the cables in. It turns the wheel, and friction in the grooves drags the cables along.",
        "The counterweight rides on its own rails at the side or back of the shaft, always moving the opposite way to you.",
        "Some lifts even make electricity. When a full lift goes down, or an empty one goes up, the heavier side spins the motor, and the drive sends power back.",
        "Otis, the lift maker, says drives like this use up to seventy-five percent less energy than ones that can't.",
        "Lift or stairs: which do you take? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "When your lift goes *up*, a heavy block comes *down*.",
        "It's a *counterweight*, as heavy as the *empty lift* plus nearly *half a full load* of passengers.",
        "In a cable lift, the *cables* run from the lift, up over a *grooved wheel* at the top, and down to the *counterweight*.",
        "So the two sides almost *balance*, like a *see-saw* with a kid on each end.",
        "That means the motor doesn't have to lift the *whole lift*. It mostly just overcomes *friction*, because the weight on the other side does *most of the work*.",
        "And the motor doesn't *wind* the cables in. It turns the *wheel*, and *friction* in the grooves drags the cables along.",
        "The counterweight rides on its own *rails* at the side or back of the shaft, always moving the *opposite way* to you.",
        "Some lifts even *make electricity*. When a *full* lift goes down, or an *empty* one goes up, the heavier side spins the motor, and the drive sends *power back*.",
        "Otis, the lift maker, says drives like this use up to *75% less energy* than ones that can't.",
        "*Lift* or *stairs*: which do you take? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)



# ---------------- palette ----------------
SHAFT = (26, 34, 50)
WALL = (70, 84, 108)
CAR = (204, 212, 226)
CAR_IN = (40, 50, 68)
CW = (88, 98, 118)
CW_D = (58, 66, 82)
ROPE = (176, 184, 198)
RAIL = (110, 124, 148)
CRATE = (232, 160, 80)
TOP = 372

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def plus_button(p, cx, cy, k, t, t0):
    if k <= 0: return
    r = 40 * eback(clamp(k))
    p.circle(cx, cy, r, fill=RED)
    p.line([(cx - r * .45, cy), (cx + r * .45, cy)], fill=WHITE, width=10)
    p.line([(cx, cy - r * .45), (cx, cy + r * .45)], fill=WHITE, width=10)
    if t > t0 + 0.4:
        u = (t - t0 - 0.4) % 1.1 / 1.1
        p.circle(cx, cy, lerp(44, 70, u), outline=YEL, width=7 * (1 - u) + 1)

FOLLOW = (8.4, 12.4)
def follow_badge(p, t):
    t0, t1 = FOLLOW
    k = bump(t, t0, t0 + 0.3, t1 - 0.25, t1)
    pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", k, bg=WHITE, size=36)
    plus_button(p, 112, TOP, k, t, t0)

def comment_bubble(p, cx, cy, k, t, sc0=1.0):
    if k <= 0: return
    sc = eback(clamp(k)) * sc0
    w, h = 300 * sc, 170 * sc
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40 * sc, fill=WHITE, shadow=True)
    p.poly([(cx - w * 0.25, cy + h / 2 - 4), (cx - w * 0.38, cy + h / 2 + 50 * sc), (cx - w * 0.05, cy + h / 2 - 4)], WHITE)
    for i in range(3):
        jy = -12 * max(0.0, math.sin(t * 7 - i * 0.9)) * sc
        p.circle(cx + (i - 1) * 64 * sc, cy + jy, 18 * sc, fill=INK)

def bolt(p, cx, cy, s, k=1.0, col=YEL):
    if k <= 0: return
    s *= eback(clamp(k))
    pts = [(0, -1), (0.45, -1), (0.12, -0.1), (0.5, -0.1), (-0.25, 1.05), (-0.02, 0.18), (-0.42, 0.18)]
    p.poly([(cx + x * s, cy + y * s) for x, y in pts], col)

def arrow_v(p, x, y, up, k, col=YEL, s=1.0):
    if k <= 0: return
    s *= eback(clamp(k))
    d = -1 if up else 1
    p.arrow((x, y - d * 40 * s), (x, y + d * 40 * s), col, width=14 * s, head=36 * s)

# ---------------- the lift shaft (side view) ----------------
WX, WY, WRAD = 380, 545, 115         # grooved wheel at the top
CARX, CWX = WX - WRAD, WX + WRAD     # cables hang from the wheel's two sides
CAR_W, CAR_H, CW_W, CW_H = 190, 190, 96, 150
SUM = 1420                           # car top + counterweight top (cable length)

def sheave(p, cx, cy, r, rot, t, glow=0.0, motor=True):
    if glow > 0:
        with p.flat():
            for j in range(3):
                u = (t * 1.2 + j / 3) % 1.0
                p.circle(cx, cy, r * lerp(1.0, 1.5, u), outline=mix(YEL, SHAFT, u), width=7 * (1 - u) * glow + 1)
    p.circle(cx, cy, r, fill=(120, 130, 148))
    with p.flat():
        for k in range(4):
            p.circle(cx, cy, r * (0.97 - k * 0.045), outline=(82, 90, 106), width=max(2, r * 0.018))
        p.circle(cx, cy, r * 0.78, fill=(150, 160, 178))
        for j in range(5):
            a = rot + j * 2 * math.pi / 5
            p.line([(cx + r * 0.2 * math.cos(a), cy + r * 0.2 * math.sin(a)),
                    (cx + r * 0.74 * math.cos(a), cy + r * 0.74 * math.sin(a))], (110, 120, 138), max(3, r * 0.08))
        p.circle(cx, cy, r * 0.22, fill=mix((70, 80, 98), YEL, glow) if motor else (70, 80, 98))
        p.circle(cx, cy, r * 0.08, fill=(200, 206, 214))

def ropes(p, car_top, cw_top, glow=0.0, dot=None):
    col = mix(ROPE, YEL, glow)
    with p.flat():
        for off in (-7, 0, 7):
            p.line([(CARX + off, car_top), (CARX + off, WY)], col, 4)
            p.line([(CWX + off, WY), (CWX + off, cw_top)], col, 4)
            rr = WRAD - off
            p.arc([WX - WRAD - 7, WY - WRAD - 7, WX + WRAD + 7, WY + WRAD + 7], 180, 360, col, 4)
            p.arc([WX - WRAD + 7, WY - WRAD + 7, WX + WRAD - 7, WY + WRAD - 7], 180, 360, col, 4)
            p.arc([WX - WRAD, WY - WRAD, WX + WRAD, WY + WRAD], 180, 360, col, 4)
    if dot is not None:
        # a bright dot travelling along the cable: car -> over the wheel -> counterweight
        L1, L2, L3 = WY - car_top if car_top > WY else 0, math.pi * WRAD, cw_top - WY
        L1 = car_top - WY
        tot = L1 + L2 + L3
        d = dot * tot
        if d <= L1:
            x, y = CARX, car_top - d
        elif d <= L1 + L2:
            a = math.pi + (d - L1) / WRAD
            x, y = WX + WRAD * math.cos(a), WY + WRAD * math.sin(a)
        else:
            x, y = CWX, WY + (d - L1 - L2)
        with p.flat():
            p.circle(x, y, 26, fill=mix(SHAFT, YEL, 0.35))
        p.circle(x, y, 14, fill=YEL)

def car(p, cx, top, load=0.0, t=0.0, hl=0.0):
    x0, x1 = cx - CAR_W / 2, cx + CAR_W / 2
    if hl > 0:
        g = 8 + 4 * math.sin(t * 8)
        p.rr([x0 - g, top - g, x1 + g, top + CAR_H + g], 26, fill=mix(SHAFT, YEL, 0.5 * hl))
    p.rr([x0, top, x1, top + CAR_H], 18, fill=CAR)
    with p.flat():
        p.rr([x0 + 16, top + 30, x1 - 16, top + CAR_H - 14], 10, fill=CAR_IN)
        p.line([(cx, top + 30), (cx, top + CAR_H - 14)], (90, 100, 120), 4)
        p.rr([cx - 22, top + 8, cx + 22, top + 24], 5, fill=(30, 36, 48))
        p.text((cx, top + 16), "▲", f2("dm", 14), GREEN)
        n = int(round(load * 6))
        for j in range(n):
            bx = x0 + 34 + (j % 3) * 42
            by = top + CAR_H - 38 - (j // 3) * 40
            p.rr([bx, by, bx + 36, by + 34], 5, fill=CRATE)
            p.line([(bx + 4, by + 17), (bx + 32, by + 17)], (190, 120, 50), 3)
        p.rr([cx - 10, top - 14, cx + 10, top + 2], 4, fill=(150, 158, 172))

def cweight(p, cx, top, t=0.0, hl=0.0):
    x0, x1 = cx - CW_W / 2, cx + CW_W / 2
    if hl > 0:
        g = 8 + 4 * math.sin(t * 8)
        p.rr([x0 - g, top - g, x1 + g, top + CW_H + g], 18, fill=mix(SHAFT, YEL, 0.6 * hl))
    p.rr([x0, top, x1, top + CW_H], 10, fill=CW)
    with p.flat():
        for j in range(1, 6):
            y = top + j * CW_H / 6
            p.line([(x0 + 6, y), (x1 - 6, y)], CW_D, 4)
        p.line([(x0 + 4, top + 4), (x0 + 4, top + CW_H - 4)], (130, 140, 160), 6)
        p.line([(x1 - 4, top + 4), (x1 - 4, top + CW_H - 4)], (130, 140, 160), 6)
        p.rr([cx - 10, top - 14, cx + 10, top + 2], 4, fill=(150, 158, 172))

def shaft(p, oy=0.0):
    p.rr([130, 425 + oy, 590, 1050 + oy], 20, fill=SHAFT)
    with p.flat():
        p.line([(130, 425 + oy), (130, 1050 + oy)], WALL, 8)
        p.line([(590, 425 + oy), (590, 1050 + oy)], WALL, 8)
        p.line([(130, 1050 + oy), (590, 1050 + oy)], WALL, 8)
        for x in (CARX - CAR_W / 2 - 12, CARX + CAR_W / 2 + 12, CWX - CW_W / 2 - 10, CWX + CW_W / 2 + 10):
            p.line([(x, 470 + oy), (x, 1045 + oy)], RAIL, 5)
        for y in range(500, 1040, 90):
            p.line([(136, y + oy), (150, y + oy)], WALL, 3)

def lift_rig(p, car_top, t, load=0.0, car_hl=0.0, cw_hl=0.0, rope_glow=0.0, dot=None, wheel_glow=0.0, oy=0.0):
    cw_top = SUM - car_top
    shaft(p, oy)
    sheave(p, WX, WY + oy, WRAD, -car_top / WRAD, t, glow=wheel_glow)
    ropes(p, car_top + oy, cw_top + oy, rope_glow, dot)
    car(p, CARX, car_top + oy, load, t, car_hl)
    cweight(p, CWX, cw_top + oy, t, cw_hl)
    return cw_top

# ---------------- scene 1: up goes the lift, down comes the block; what it weighs; the cables ----------------
def car_s1(t, L):
    a1, _ = L(1); a2, _ = L(2)
    y = lerp(820, 600, eio(prog(t, 0.0, 2.9)))
    y = lerp(y, 760, eio(prog(t, a1 + 0.3, a1 + 4.8)))
    y = lerp(y, 640, eio(prog(t, a2 + 0.3, a2 + 6.0)))
    return y

@V.scene(0, 2)
def hook(p, t, L):
    a0, e0 = L(0); a1, e1 = L(1); a2, e2 = L(2)
    ct = car_s1(t, L)
    cw_hl = bump(t, a0 + 1.6, a0 + 1.9, a1 + 3.0, a1 + 3.4)
    dot = ((t - a2 - 0.5) / 4.6) if a2 + 0.5 < t < a2 + 5.1 else None
    cwt = lift_rig(p, ct, t, car_hl=bump(t, 0.0, 0.2, a0 + 1.4, a0 + 1.7), cw_hl=cw_hl,
                   rope_glow=bump(t, a2 + 0.3, a2 + 0.6, e2 - 0.3, e2), dot=dot,
                   wheel_glow=bump(t, a2 + 2.2, a2 + 2.5, a2 + 4.2, a2 + 4.6))
    # up / down arrows beside each
    ku = bump(t, 0.0, 0.25, a1 - 0.2, a1 + 0.1)
    arrow_v(p, 75 + 0, ct + 95, True, ku)
    arrow_v(p, 625, cwt + 75, False, bump(t, a0 + 1.6, a0 + 1.9, a1 - 0.2, a1 + 0.1), col=YEL)
    pill(p, 800, 640, "YOU GO UP", bump(t, 0.1, 0.35, a0 + 1.5, a0 + 1.8), bg=WHITE, size=48)
    pill(p, 800, 760, "IT COMES DOWN", bump(t, a0 + 1.7, a0 + 2.0, a1 - 0.2, a1 + 0.1), bg=YEL, size=42)
    # what the counterweight weighs
    kc = bump(t, a1 + 0.1, a1 + 0.4, a2 - 0.3, a2)
    pill(p, 820, 520, "COUNTERWEIGHT", kc, bg=YEL, size=40)
    if kc > 0:
        ke = prog(t, a1 + 1.2, a1 + 1.6) * kc
        if ke > 0:
            s = eback(clamp(ke))
            p.rr([820 - 70 * s, 610 - 60 * s, 820 + 70 * s, 610 + 60 * s], 12 * s, fill=CAR)
            with p.flat():
                p.rr([820 - 56 * s, 610 - 36 * s, 820 + 56 * s, 610 + 52 * s], 8 * s, fill=CAR_IN)
                p.line([(820, 610 - 36 * s), (820, 610 + 52 * s)], (90, 100, 120), 3)
            pill(p, 820, 700, "EMPTY LIFT", ke, bg=WHITE, size=30)
        kp = prog(t, a1 + 2.5, a1 + 2.8) * kc
        if kp > 0:
            p.text((820, 770), "+", f2("anton", int(80 * eback(kp)) + 1), YEL)
        kl = prog(t, a1 + 2.8, a1 + 3.2) * kc
        if kl > 0:
            fill = 0.45 * eo(prog(t, a1 + 3.2, a1 + 4.4))
            p.rr([680, 840, 960, 900], 14, fill=(50, 60, 80))
            if fill > 0.01:
                p.rr([680, 840, 680 + 280 * fill, 900], 14, fill=CRATE)
            with p.flat():
                p.line([(820, 832), (820, 908)], WHITE, 4)
            pill(p, 820, 950, "NEARLY HALF A FULL LOAD", kl, bg=CRATE, size=26)
    # the parts, named in the right-hand column
    pill(p, 820, 620, "CABLES", bump(t, a2 + 0.5, a2 + 0.8, e2 - 0.3, e2), bg=WHITE, size=38)
    pill(p, 820, 740, "GROOVED WHEEL", bump(t, a2 + 2.3, a2 + 2.6, e2 - 0.3, e2), bg=YEL, size=36)
    pill(p, 820, 860, "COUNTERWEIGHT", bump(t, a2 + 4.6, a2 + 4.9, e2 - 0.3, e2), bg=WHITE, size=34)
    # comment question, early
    kq = bump(t, 4.0, 4.3, 8.0, 8.3)
    comment_bubble(p, 150, 1100, kq, t, sc0=0.36)
    pill(p, 590, 1105, "LIFT OR STAIRS? TELL ME BELOW", kq, bg=WHITE, size=34)
    pill(p, 540, TOP, "WHEN YOU GO UP...", bump(t, -1, 0, a0 + 1.5, a0 + 1.75), bg=WHITE, size=46)
    pill(p, 540, TOP, "...A HEAVY BLOCK COMES DOWN", bump(t, a0 + 1.75, a0 + 2.0, FOLLOW[0] - 0.25, FOLLOW[0]), bg=YEL, size=40)
    pill(p, 540, TOP, "OVER A WHEEL AT THE TOP", prog(t, FOLLOW[1], FOLLOW[1] + 0.25), bg=WHITE, size=42)
    follow_badge(p, t)

# ---------------- scene 2: a see-saw ----------------
@V.scene(3)
def seesaw(p, t, L):
    a, e = L(3)
    k0 = eo(prog(t, a - 0.3, a + 0.3))
    oy = 600 * (1 - k0)
    px, py = 540, 880 + oy
    # tilt: wobbles, then settles level
    ang = math.radians(14) * math.exp(-max(0.0, t - a) * 1.2) * math.cos(max(0.0, t - a) * 5.0)
    c, s_ = math.cos(ang), math.sin(ang)
    P = lambda d: (px + d * c, py - 30 + d * s_)
    # pivot
    p.poly([(px - 70, py + 110), (px + 70, py + 110), (px, py - 20)], (120, 130, 150))
    with p.flat():
        p.line([(140, py + 112), (940, py + 112)], WALL, 6)
    # plank
    a0, a1 = P(-360), P(360)
    p.line([a0, a1], (200, 150, 96), 26)
    # the lift on the left end, the counterweight on the right
    lx, ly = P(-270)
    p.rr([lx - 95, ly - 205, lx + 95, ly - 15], 18, fill=CAR)
    with p.flat():
        p.rr([lx - 80, ly - 176, lx + 80, ly - 29], 10, fill=CAR_IN)
        p.line([(lx, ly - 176), (lx, ly - 29)], (90, 100, 120), 4)
    rx, ry = P(270)
    p.rr([rx - 75, ry - 185, rx + 75, ry - 15], 12, fill=CW)
    with p.flat():
        for j in range(1, 6):
            y = ry - 185 + j * 170 / 6
            p.line([(rx - 68, y), (rx + 68, y)], CW_D, 4)
    pill(p, lx, ly - 250, "LIFT", prog(t, a + 0.2, a + 0.5), bg=WHITE, size=34)
    pill(p, rx, ry - 230, "COUNTERWEIGHT", prog(t, a + 0.4, a + 0.7), bg=YEL, size=30)
    kb = prog(t, a + 1.4, a + 1.7)
    tick(p, px, 520, 50, kb)
    pill(p, px, 1105, "ALMOST BALANCED", kb, bg=GREEN, size=40)
    pill(p, 540, TOP, "THE TWO SIDES BALANCE", bump(t, a - 0.2, a + 0.1, a + 2.1, a + 2.3), bg=WHITE, size=42)
    pill(p, 540, TOP, "LIKE A SEE-SAW", prog(t, a + 2.3, a + 2.55), bg=YEL, size=46)

# ---------------- scene 3: the motor only does a little ----------------
def motor_icon(p, cx, cy, r, t, spin=1.0, strain=0.0, col=(150, 160, 178)):
    sh = math.sin(t * 55) * 6 * strain
    cx += sh
    p.rr([cx - r * 1.2, cy + r * 0.7, cx + r * 1.2, cy + r * 1.05], r * 0.15, fill=(90, 100, 120))
    p.circle(cx, cy, r, fill=col)
    with p.flat():
        p.circle(cx, cy, r * 0.72, fill=(60, 70, 88))
        a0 = t * 9 * spin
        for j in range(3):
            a = a0 + j * 2 * math.pi / 3
            p.line([(cx, cy), (cx + r * 0.62 * math.cos(a), cy + r * 0.62 * math.sin(a))], YEL, max(3, r * 0.1))
        p.circle(cx, cy, r * 0.14, fill=YEL)
    if strain > 0:
        for j in range(3):
            dx = (j - 1) * r * 0.6
            p.text((cx + dx, cy - r * 1.35 - 6 * math.sin(t * 10 + j)), "!", f2("anton", int(r * 0.6)), RED)

@V.scene(4)
def effort(p, t, L):
    a, e = L(4)
    k0 = eo(prog(t, a - 0.3, a + 0.3))
    ox = 900 * (1 - k0)
    # row 1: without a counterweight the motor hauls the whole lift
    k1 = prog(t, a + 0.1, a + 0.5)
    motor_icon(p, 170 + ox, 600, 70, t, spin=0.3, strain=bump(t, a + 0.6, a + 0.9, a + 2.0, a + 2.3), col=(196, 120, 120))
    p.rr([280 + ox, 560, 960 + ox, 640], 18, fill=(50, 60, 80))
    w1 = 680 * eo(prog(t, a + 0.3, a + 1.3))
    if w1 > 1: p.rr([280 + ox, 560, 280 + w1 + ox, 640], 18, fill=RED)
    pill(p, 620 + ox, 695, "NO COUNTERWEIGHT: LIFT IT ALL", k1, bg=WHITE, size=32)
    cross(p, 905 + ox, 500, 36, prog(t, a + 1.8, a + 2.0), shake_t=t - a - 1.8)
    # row 2: with one, it mostly just beats friction
    k2 = prog(t, a + 2.2, a + 2.6)
    if k2 > 0:
        motor_icon(p, 170 + ox, 860, 70, t, spin=1.0)
        p.rr([280 + ox, 820, 960 + ox, 900], 18, fill=(50, 60, 80))
        w2 = 90 * eo(prog(t, a + 2.6, a + 3.4))
        if w2 > 1: p.rr([280 + ox, 820, 280 + w2 + ox, 900], 18, fill=GREEN)
        pill(p, 620 + ox, 955, "WITH ONE: MOSTLY FRICTION", k2, bg=GREEN, size=32)
        tick(p, 905 + ox, 765, 36, prog(t, a + 3.4, a + 3.7))
    # the weight on the other side does the work
    kw = prog(t, a + 5.6, a + 6.0)
    if kw > 0:
        s = eback(clamp(kw))
        cx, cy = 925, 1070
        p.rr([cx - 48 * s, cy - 70 * s, cx + 48 * s, cy + 40 * s], 10 * s, fill=CW)
        bob = 10 * math.sin(t * 6)
        arrow_v(p, cx - 95, cy - 20 + bob, False, kw)
        pill(p, 445, 1060, "THE WEIGHT DOES MOST OF THE WORK", kw, bg=YEL, size=32)
    pill(p, 540, TOP, "THE MOTOR DOESN'T LIFT IT ALL", bump(t, a - 0.2, a + 0.1, a + 2.1, a + 2.3), bg=WHITE, size=38)
    pill(p, 540, TOP, "IT MOSTLY BEATS FRICTION", prog(t, a + 2.3, a + 2.55), bg=GREEN, size=40)

# ---------------- scene 4: not a winch: friction in the grooves ----------------
@V.scene(5)
def grooves(p, t, L):
    a, e = L(5)
    k0 = eo(prog(t, a - 0.3, a + 0.3))
    # beat 1: a winch drum winding rope in (not how lifts do it)
    kd = bump(t, a - 0.3, a + 0.2, a + 2.2, a + 2.6)
    if kd > 0:
        s = eback(clamp(kd))
        cx, cy = 540, 700
        p.rr([cx - 200 * s, cy - 110 * s, cx + 200 * s, cy + 110 * s], 30 * s, fill=(120, 130, 148))
        n = int(2 + 10 * prog(t, a, a + 2.0))
        with p.flat():
            for j in range(n):
                x = cx - 180 * s + j * 30 * s
                p.line([(x, cy - 100 * s), (x + 14 * s, cy + 100 * s)], ROPE, 10 * s)
            p.line([(cx + 190 * s, cy - 100 * s), (cx + 190 * s, cy + 420 * s)], ROPE, 8 * s)
        cross(p, cx, cy, 130 * s, prog(t, a + 1.4, a + 1.6), shake_t=t - a - 1.4)
        pill(p, cx, 900, "NOT A WINCH", prog(t, a + 1.5, a + 1.8) * kd, bg=RED, fg=WHITE, size=40)
    # beat 2: the grooved wheel turns, friction carries the cables
    kw = prog(t, a + 2.4, a + 2.9)
    if kw > 0:
        s = eback(clamp(kw))
        cx, cy, r = 400, 720, 220 * s
        rot = (t - a) * 1.6
        sheave(p, cx, cy, r, rot, t, glow=prog(t, a + 3.4, a + 3.8))
        with p.flat():
            for off in (-10, 0, 10):
                p.arc([cx - r - 10 + off, cy - r - 10 + off, cx + r + 10 - off, cy + r + 10 - off], 180, 360, ROPE, 5)
                p.line([(cx - r - 10 + off, cy), (cx - r - 10 + off, 1080)], ROPE, 5)
                p.line([(cx + r + 10 - off, cy), (cx + r + 10 - off, 1080)], ROPE, 5)
        # moving marks on the cables show which way they go
        for j in range(4):
            u = ((t - a) * 0.45 + j / 4) % 1.0
            yl = lerp(1060, cy, u)
            yr = lerp(cy, 1060, u)
            p.circle(cx - r - 10, yl, 9, fill=YEL)
            p.circle(cx + r + 10, yr, 9, fill=YEL)
        # close-up of one groove: the cable sits in a U and grips
        kg = prog(t, a + 3.9, a + 4.3)
        if kg > 0:
            g = eback(clamp(kg))
            gx, gy = 815, 620
            BGc = (36, 46, 64)
            p.line([(cx + r * 0.72, cy - r * 0.72), (gx - 150 * g, gy - 60 * g)], WHITE, 4)
            p.circle(gx, gy, 155 * g, fill=BGc)
            with p.flat():
                # a slice through the wheel's rim, with a U-shaped groove
                p.rect([gx - 120 * g, gy - 30 * g, gx + 120 * g, gy + 110 * g], fill=(150, 160, 178))
                p.circle(gx, gy - 20 * g, 52 * g, fill=BGc)
                p.rect([gx - 52 * g, gy - 90 * g, gx + 52 * g, gy - 20 * g], fill=BGc)
                p.circle(gx, gy - 20 * g, 54 * g, outline=(110, 120, 138), width=4)
                # the cable sitting in it
                p.circle(gx, gy - 20 * g, 46 * g, fill=ROPE)
                for j in range(6):
                    aa = j * math.pi / 3 + t * 2
                    p.circle(gx + 24 * g * math.cos(aa), gy - 20 * g + 24 * g * math.sin(aa), 13 * g, fill=(140, 148, 164))
                # friction where they touch
                for j in range(5):
                    aa = math.radians(20 + j * 35)
                    rr = 50 * g
                    p.line([(gx + rr * math.cos(aa), gy - 20 * g + rr * math.sin(aa)),
                            (gx + (rr + 14 * g + 4 * math.sin(t * 14 + j)) * math.cos(aa),
                             gy - 20 * g + (rr + 14 * g + 4 * math.sin(t * 14 + j)) * math.sin(aa))], YEL, 6 * g)
            pill(p, gx, gy - 105 * g, "CABLE", kg, bg=WHITE, size=26)
            pill(p, gx, gy + 70 * g, "GROOVE", kg, bg=(90, 100, 120), fg=WHITE, size=26)
            pill(p, gx, gy + 195, "FRICTION GRIPS", kg, bg=YEL, size=32)
    pill(p, 540, TOP, "IT DOESN'T WIND THEM IN", bump(t, a - 0.2, a + 0.1, a + 2.3, a + 2.5), bg=WHITE, size=40)
    pill(p, 540, TOP, "THE WHEEL TURNS...", bump(t, a + 2.5, a + 2.75, a + 3.7, a + 3.9), bg=WHITE, size=44)
    pill(p, 540, TOP, "FRICTION DRAGS THE CABLES", prog(t, a + 3.9, a + 4.15), bg=YEL, size=40)

# ---------------- scene 5: plan view: its own rails, side or back ----------------
def tee(p, x, y, ang, s=1.0):
    c, si = math.cos(ang), math.sin(ang)
    R = lambda u, v: (x + u * c - v * si, y + u * si + v * c)
    with p.flat():
        p.line([R(-20 * s, 0), R(20 * s, 0)], RAIL, 8 * s)
        p.line([R(0, 0), R(0, 26 * s)], RAIL, 8 * s)

@V.scene(6)
def plan(p, t, L):
    a, e = L(6)
    k0 = eo(prog(t, a - 0.3, a + 0.3))
    oy = 700 * (1 - k0)
    # the shaft from above
    p.rr([200, 440 + oy, 880, 1100 + oy], 20, fill=SHAFT)
    with p.flat():
        p.line([(200, 440 + oy), (880, 440 + oy), (880, 1100 + oy), (200, 1100 + oy), (200, 440 + oy)], WALL, 10)
        p.line([(420, 1100 + oy), (660, 1100 + oy)], (150, 160, 180), 14)          # landing doors
    # the car (seen from above), with its rails on two sides
    p.rr([300, 600 + oy, 700, 1000 + oy], 16, fill=CAR)
    with p.flat():
        p.rr([320, 620 + oy, 680, 980 + oy], 10, fill=(176, 186, 202))
        p.line([(420, 1000 + oy), (580, 1000 + oy)], (120, 130, 150), 10)
    tee(p, 270, 800 + oy, -math.pi / 2)
    tee(p, 730, 800 + oy, math.pi / 2)
    # counterweight: at the back, then at the side
    kside = eio(prog(t, a + 1.7, a + 2.4))
    bx, by = lerp(500, 800, kside), lerp(482, 800, kside)
    w, h = lerp(300, 70, kside), lerp(56, 300, kside)
    ks = bump(t, a + 0.3, a + 0.7, 99, 100)
    pulse_ = 0.5 + 0.5 * math.sin(t * 6)
    p.rr([bx - w / 2, by - h / 2 + oy, bx + w / 2, by + h / 2 + oy], 10, fill=mix(CW, YEL, 0.35 * pulse_ * ks))
    with p.flat():
        if kside < 0.5:
            tee(p, bx - w / 2 - 22, by + oy, -math.pi / 2, 0.8); tee(p, bx + w / 2 + 22, by + oy, math.pi / 2, 0.8)
        else:
            tee(p, bx, by - h / 2 - 22 + oy, 0, 0.8); tee(p, bx, by + h / 2 + 22 + oy, math.pi, 0.8)
    pill(p, 540, 1055 + oy, "DOORS", prog(t, a + 0.1, a + 0.4) * (1 - prog(t, a + 2.6, a + 2.9)), bg=WHITE, size=26)
    pill(p, 500, 562, "AT THE BACK", bump(t, a + 0.5, a + 0.8, a + 1.6, a + 1.8), bg=YEL, size=32)
    pill(p, 800, 590, "OR THE SIDE", bump(t, a + 2.3, a + 2.6, a + 3.7, a + 3.9), bg=YEL, size=30)
    pill(p, 540, 525, "OWN RAILS", bump(t, a + 2.9, a + 3.2, a + 3.8, a + 4.0), bg=WHITE, size=30)
    # always the opposite way: arrows on the car (you) and the weight
    kd = prog(t, a + 4.2, a + 4.5)
    if kd > 0:
        ph = math.floor((t - a - 4.2) / 1.0) % 2
        up = ph == 0
        p.text((500, 760 + oy), "YOU", f2("anton", 60), INK)
        arrow_v(p, 500, 860 + oy, up, kd, col=GREEN, s=1.0)
        arrow_v(p, 800, 800 + oy, not up, kd, col=YEL, s=0.9)
    pill(p, 540, TOP, "ITS OWN RAILS", bump(t, a - 0.2, a + 0.1, a + 3.9, a + 4.1), bg=WHITE, size=44)
    pill(p, 540, TOP, "ALWAYS THE OPPOSITE WAY", prog(t, a + 4.1, a + 4.35), bg=YEL, size=40)

# ---------------- scene 6: making electricity; Otis's 75% ----------------
def building(p, x, y, k, lit, t):
    if k <= 0: return
    s = eback(clamp(k))
    p.rr([x - 90 * s, y - 220 * s, x + 90 * s, y + 20 * s], 12 * s, fill=(70, 84, 108))
    with p.flat():
        for r in range(5):
            for c in range(3):
                on = lit > (r * 3 + c) / 15
                wx, wy = x - 60 * s + c * 50 * s, y - 196 * s + r * 42 * s
                p.rr([wx, wy, wx + 30 * s, wy + 26 * s], 4 * s, fill=YEL if on else (40, 50, 68))

def car_s6(t, a):
    # full lift goes down (2.5..4.0), then an empty one goes up (4.2..5.6), then down again with a full load
    y = lerp(620, 820, eio(prog(t, a + 2.3, a + 4.0)))
    y = lerp(y, 620, eio(prog(t, a + 4.2, a + 5.6)))
    y = lerp(y, 820, eio(prog(t, a + 5.8, a + 9.4)))
    return y

@V.scene(7, 8)
def power(p, t, L):
    a7, e7 = L(7); a8, e8 = L(8)
    k0 = eo(prog(t, a7 - 0.3, a7 + 0.3))
    kout = eio(prog(t, a8 - 0.3, a8 + 0.2))
    if kout < 1:
        ox = -900 * kout
        oy = 600 * (1 - k0)
        ct = car_s6(t, a7)
        full = 1.0 if (t < a7 + 4.1 or t > a7 + 5.7) else 0.0
        spin = bump(t, a7 + 5.8, a7 + 6.1, 99, 100)
        # draw the rig (shifted while sliding out)
        cw_top = SUM - ct
        p_ox = ox
        if abs(p_ox) > 1:
            # cheap slide: draw everything offset by p_ox via a translated copy of the geometry
            pass
        if kout <= 0:
            lift_rig(p, ct, t, load=full * prog(t, a7 + 2.0, a7 + 2.3), wheel_glow=spin, oy=oy)
        bolt(p, 820, 640, 120, bump(t, a7 + 0.1, a7 + 0.4, a7 + 2.1, a7 + 2.4) * (1 - kout))
        pill(p, 820, 640, "FULL LIFT: DOWN", bump(t, a7 + 2.4, a7 + 2.7, a7 + 4.0, a7 + 4.2) * (1 - kout), bg=CRATE, size=32)
        pill(p, 820, 640, "EMPTY LIFT: UP", bump(t, a7 + 4.2, a7 + 4.5, a7 + 5.6, a7 + 5.8) * (1 - kout), bg=WHITE, size=32)
        pill(p, 790, 465, "HEAVY SIDE SPINS IT", bump(t, a7 + 5.8, a7 + 6.1, 99, 100) * (1 - kout), bg=YEL, size=30)
        # power runs from the motor to the building
        kp = prog(t, a7 + 7.6, a7 + 8.0) * (1 - kout)
        if kp > 0:
            path = [(WX, WY + oy), (820, WY + oy), (820, 700)]
            with p.flat():
                p.line(path, (120, 110, 60), 8)
            for j in range(4):
                xx, yy = path_point(path, (t - a7) * 0.5 + j / 4)
                bolt(p, xx, yy, 22, kp)
            building(p, 820, 940, kp, prog(t, a7 + 8.0, a7 + 9.4), t)
            pill(p, 820, 1000, "POWER BACK", kp, bg=YEL, size=34)
        if kout > 0 and kout < 1:
            pass
    # Otis: up to 75% less energy
    if t > a8 - 0.3:
        k = prog(t, a8 - 0.1, a8 + 0.3)
        p.text((540, 520), "OTIS, THE LIFT MAKER, SAYS", f2("dm", 34), MUTED)
        big_number(p, t, a8 + 0.6, 75, cx=540, cy=700, size=260, start=0, dur=2.6, fmt="{}%")
        pill(p, 540, 880, "LESS ENERGY", prog(t, a8 + 3.2, a8 + 3.5), bg=GREEN, size=44)
        # energy bars: without vs with
        kb = prog(t, a8 + 4.0, a8 + 4.4)
        if kb > 0:
            p.text((160, 975), "NORMAL", f2("dm", 28), WHITE, anchor="lm")
            p.rr([330, 955, 330 + 620 * eo(kb), 995], 12, fill=RED)
            p.text((160, 1055), "REGEN", f2("dm", 28), WHITE, anchor="lm")
            p.rr([330, 1035, 330 + 155 * eo(prog(t, a8 + 4.4, a8 + 4.9)) + 1, 1075], 12, fill=GREEN)
        kt = prog(t, a8 + 0.3, a8 + 0.6)
        bolt(p, 540, 455, 0, 0)
    pill(p, 540, TOP, "SOME LIFTS MAKE ELECTRICITY", bump(t, a7 - 0.2, a7 + 0.1, a8 - 0.3, a8), bg=YEL, size=38)
    pill(p, 540, TOP, "UP TO 75% LESS ENERGY", prog(t, a8, a8 + 0.25), bg=GREEN, size=42)

# ---------------- scene 7: lift or stairs?; follow ----------------
def lift_doors(p, x, y, k, t, open_=0.0):
    if k <= 0: return
    s = eback(clamp(k))
    p.rr([x - 130 * s, y - 190 * s, x + 130 * s, y + 190 * s], 16 * s, fill=(150, 160, 180))
    with p.flat():
        p.rr([x - 110 * s, y - 150 * s, x + 110 * s, y + 180 * s], 6 * s, fill=CAR_IN)
        g = 100 * s * open_
        p.rect([x - 110 * s, y - 150 * s, x - g, y + 180 * s], fill=CAR)
        p.rect([x + g, y - 150 * s, x + 110 * s, y + 180 * s], fill=CAR)
        p.line([(x - g, y - 150 * s), (x - g, y + 180 * s)], (150, 160, 180), 3)
        p.rr([x - 30 * s, y - 182 * s, x + 30 * s, y - 158 * s], 5 * s, fill=(30, 36, 48))
        p.text((x, y - 170 * s), "▲▼", f2("dm", max(8, int(16 * s))), GREEN)

def stairs(p, x, y, k, t):
    if k <= 0: return
    s = eback(clamp(k))
    pts = [(x - 150 * s, y + 190 * s)]
    for j in range(6):
        sx = x - 150 * s + j * 50 * s
        sy = y + 190 * s - j * 64 * s
        pts += [(sx, sy - 64 * s), (sx + 50 * s, sy - 64 * s)]
    pts += [(x + 150 * s, y + 190 * s)]
    p.poly(pts, (196, 160, 110))
    with p.flat():
        # a ball hopping up the steps
        u = (t * 0.8) % 1.0
        j = int(u * 6)
        bx = x - 125 * s + j * 50 * s
        by = y + 190 * s - (j + 1) * 64 * s - 20 * s - 30 * s * abs(math.sin(u * 6 * math.pi))
        p.circle(bx, by, 16 * s, fill=YEL)

@V.scene(9, 10)
def outro(p, t, L):
    a9, e9 = L(9); a10, e10 = L(10)
    lift_doors(p, 290, 760, prog(t, a9 - 0.2, a9 + 0.2), t, open_=0.5 + 0.5 * math.sin(t * 2))
    stairs(p, 790, 760, prog(t, a9 + 0.3, a9 + 0.7), t)
    p.text((540, 760), "OR", f2("anton", int(90 * eback(prog(t, a9 + 0.2, a9 + 0.5))) + 1), YEL)
    kc = prog(t, a9 + 1.6, a9 + 1.9)
    comment_bubble(p, 540, 1050, kc, t, sc0=0.6)
    pill(p, 290, 540, "LIFT", prog(t, a9, a9 + 0.3), bg=WHITE, size=40)
    pill(p, 790, 540, "STAIRS", prog(t, a9 + 0.4, a9 + 0.7), bg=WHITE, size=40)
    pill(p, 540, TOP, "WHICH DO YOU TAKE?", bump(t, a9 - 0.2, a9 + 0.05, a10 - 0.15, a10 + 0.05), bg=YEL, size=44)
    fk = prog(t, a10 + 0.05, a10 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a10 + 0.05)

@V.sounds
def cues(L):
    s = lambda i, x: L(i)[0] + x
    out = [(0.05, "pop"), (0.1, "whoosh"), (s(0, 1.7), "thud"), (s(0, 1.75), "pop"), (4.0, "pop"), (FOLLOW[0], "pop")]
    out += [(s(1, 0.1), "pop"), (s(1, 1.2), "pop"), (s(1, 2.5), "pop"), (s(1, 2.8), "pop"), (s(1, 4.3), "ding")]
    out += [(s(2, 0.5), "whoosh"), (s(2, 2.3), "pop"), (s(2, 4.6), "pop")]
    out += [(s(3, 0.2), "boing"), (s(3, 1.4), "ding")]
    out += [(s(4, 0.6), "thud"), (s(4, 1.8), "thud"), (s(4, 2.2), "pop"), (s(4, 3.4), "ding"), (s(4, 5.6), "whoosh")]
    out += [(s(5, 1.4), "thud"), (s(5, 2.4), "whoosh"), (s(5, 3.9), "pop")]
    out += [(s(6, 0.5), "pop"), (s(6, 1.7), "whoosh"), (s(6, 2.9), "pop"), (s(6, 4.2), "ding")]
    out += [(s(7, 0.1), "ding"), (s(7, 2.4), "whoosh"), (s(7, 4.2), "whoosh"), (s(7, 7.6), "ding"), (s(7, 8.0), "cash")]
    out += [(s(8, 0.6), "pop"), (s(8, 3.2), "ding"), (s(8, 4.0), "pop")]
    out += [(s(9, 0.0), "pop"), (s(9, 0.4), "pop"), (s(9, 1.6), "pop"), (s(10, 0.1), "pop")]
    return out

if __name__ == "__main__":
    V.main()
