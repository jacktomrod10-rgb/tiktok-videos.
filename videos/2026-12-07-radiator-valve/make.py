"""Episode 22 (long): How a radiator valve (TRV) controls the room with no electricity. Posts 19:00 on 7 Dec 2026.
    python3 -I videos/2026-12-07-radiator-valve/make.py tts | stills ... | render videos/2026-12-07-radiator-valve.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "radiator-valve", episode=22, title="What do your *radiator numbers* do?",
    lines=[
        "Turning your radiator to five won't heat the room faster.",
        "That knob is a thermostat with no batteries. Inside it, a little capsule of wax or liquid swells as the room warms up.",
        "As it swells, it pushes a pin down into the valve, and slowly squeezes off the hot water coming into the radiator.",
        "When the room cools, it shrinks again, a spring pushes the pin back up, and hot water flows in again.",
        "So the numbers aren't power levels. They set the temperature where the valve shuts. On many valves, three is about twenty degrees.",
        "While the room is cold, the valve's wide open on three or on five, so the hot water comes in just as fast.",
        "Five just keeps it open for longer, until the room's far hotter than you wanted.",
        "And the star or snowflake at the bottom is frost protection. It keeps the room at around seven degrees, so pipes don't freeze.",
        "One more thing: don't hide it behind curtains or a sofa. It needs to feel the room's real temperature.",
        "What number is your radiator on right now? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Turning your radiator to *5* won't heat the room *faster*.",
        "That knob is a *thermostat* with *no batteries*. Inside it, a little capsule of *wax* or *liquid* swells as the room warms up.",
        "As it swells, it pushes a *pin* down into the valve, and slowly squeezes off the *hot water* coming into the radiator.",
        "When the room cools, it *shrinks* again, a *spring* pushes the pin back up, and hot water *flows* in again.",
        "So the numbers aren't *power levels*. They set the *temperature* where the valve shuts. On many valves, *3* is about *20°C*.",
        "While the room is cold, the valve's *wide open* on 3 or on 5, so the hot water comes in *just as fast*.",
        "*5* just keeps it open for *longer*, until the room's far *hotter* than you wanted.",
        "And the star or *snowflake* at the bottom is *frost protection*. It keeps the room at around *7°C*, so pipes don't *freeze*.",
        "One more thing: don't hide it behind *curtains* or a *sofa*. It needs to feel the room's *real* temperature.",
        "What *number* is your radiator on right now? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

# ---------------- palette ----------------
KNOB = (238, 238, 232)
KNOB_D = (196, 198, 196)
CAV = (34, 44, 62)
WAX = (255, 190, 84)
WAX_D = (214, 140, 50)
PIPE = (176, 184, 198)
PIPE_D = (120, 128, 144)
CHAN = (24, 32, 46)
HOT = (255, 112, 72)
RAD_C = (206, 212, 222)
RAD_H = (255, 176, 150)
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

def comment_bubble(p, cx, cy, k, t, sc0=1.0):
    if k <= 0: return
    sc = eback(clamp(k)) * sc0
    w, h = 300 * sc, 170 * sc
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40 * sc, fill=WHITE, shadow=True)
    p.poly([(cx - w * 0.25, cy + h / 2 - 4), (cx - w * 0.38, cy + h / 2 + 50 * sc), (cx - w * 0.05, cy + h / 2 - 4)], WHITE)
    for i in range(3):
        jy = -12 * max(0.0, math.sin(t * 7 - i * 0.9)) * sc
        p.circle(cx + (i - 1) * 64 * sc, cy + jy, 18 * sc, fill=INK)

# early asks, drawn in the top slot over the first scenes
ASK = (4.0, 8.0)
FOLLOW = (8.4, 12.4)
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.36)
        pill(p, 585, TOP, "WHAT NUMBER IS YOURS ON?", kq, bg=WHITE, size=40)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

def top_free(t):
    return not (ASK[0] - 0.3 < t < FOLLOW[1] + 0.1)

# ---------------- drawings ----------------
def snowflake(p, cx, cy, r, col=WHITE, w=6):
    for j in range(3):
        a = j * math.pi / 3 + math.pi / 2
        dx, dy = r * math.cos(a), r * math.sin(a)
        p.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], col, w)
        for sgn in (-1, 1):
            bx, by = cx + sgn * dx * 0.62, cy + sgn * dy * 0.62
            for b in (-1, 1):
                aa = a + b * math.radians(40) + (math.pi if sgn < 0 else 0)
                p.line([(bx, by), (bx + r * 0.3 * math.cos(aa), by + r * 0.3 * math.sin(aa))], col, max(2, w * 0.7))

MARKS = ["*", "1", "2", "3", "4", "5"]
STEP = 48.0
def dial_rot_for(idx):
    """rotation (degrees) that puts mark idx under the pointer at the top."""
    return -90.0 - idx * STEP

def dial(p, cx, cy, r, idx, t, k=1.0, glow=0.0):
    """A TRV head seen end-on: ridged rim, numbers round the face, fixed pointer at the top.
    idx: which mark (float) sits under the pointer."""
    if k <= 0: return
    r *= eback(clamp(k))
    rot = dial_rot_for(idx)
    if glow > 0:
        with p.flat():
            for j in range(3):
                u = (t * 1.1 + j / 3) % 1.0
                p.circle(cx, cy, r * lerp(1.02, 1.3, u), outline=mix(YEL, BG2, u), width=7 * (1 - u) * glow + 1)
    p.circle(cx, cy, r, fill=KNOB)
    with p.flat():
        # grip ridges on the rim turn with the dial
        for j in range(36):
            a = math.radians(rot + j * 10)
            p.line([(cx + r * 0.9 * math.cos(a), cy + r * 0.9 * math.sin(a)),
                    (cx + r * 0.99 * math.cos(a), cy + r * 0.99 * math.sin(a))], KNOB_D, max(2, r * 0.025))
        p.circle(cx, cy, r * 0.84, fill=(248, 248, 244))
        p.circle(cx, cy, r * 0.84, outline=KNOB_D, width=max(2, r * 0.012))
        for i, m in enumerate(MARKS):
            a = math.radians(rot + i * STEP)
            x, y = cx + r * 0.64 * math.cos(a), cy + r * 0.64 * math.sin(a)
            near = max(0.0, 1 - abs(i - idx))
            col = mix((70, 80, 100), (230, 120, 40), near)
            if m == "*":
                snowflake(p, x, y, r * 0.12, col=mix(BLUE, (40, 120, 220), near), w=max(2, r * 0.03))
            else:
                p.text((x, y), m, f2("anton", max(8, int(r * 0.26))), col)
        # little dots between numbers
        for i in range(len(MARKS) - 1):
            a = math.radians(rot + (i + 0.5) * STEP)
            p.circle(cx + r * 0.64 * math.cos(a), cy + r * 0.64 * math.sin(a), r * 0.025, fill=(150, 158, 172))
        p.circle(cx, cy, r * 0.2, fill=(232, 232, 226))
        p.circle(cx, cy, r * 0.2, outline=KNOB_D, width=max(2, r * 0.012))
    # fixed pointer (on the valve body, above the dial)
    p.poly([(cx - r * 0.1, cy - r - r * 0.2), (cx + r * 0.1, cy - r - r * 0.2), (cx, cy - r * 1.01)], YEL)

def thermometer(p, x, y0, y1, level, k=1.0, col=RED, mark=None):
    """vertical thermometer, level 0..1; mark: 0..1 position of a dashed set-point line."""
    if k <= 0: return
    s = eback(clamp(k))
    w = 34 * s
    ym = (y0 + y1) / 2
    y0s, y1s = ym + (y0 - ym) * s, ym + (y1 - ym) * s
    p.rr([x - w / 2, y0s, x + w / 2, y1s], w / 2, fill=WHITE)
    br = 34 * s
    p.circle(x, y1s + br * 0.6, br, fill=WHITE)
    with p.flat():
        p.circle(x, y1s + br * 0.6, br * 0.72, fill=col)
        top = lerp(y1s, y0s + 10 * s, clamp(level))
        p.rr([x - w * 0.28, top, x + w * 0.28, y1s + br * 0.4], w * 0.28, fill=col)
        for j in range(1, 6):
            yy = lerp(y1s, y0s, j / 6)
            p.line([(x + w / 2 + 2, yy), (x + w / 2 + 12 * s, yy)], MUTED, 3)
        if mark is not None:
            yy = lerp(y1s, y0s + 10 * s, clamp(mark))
            for j in range(4):
                p.line([(x - w / 2 - 34 * s + j * 22 * s, yy), (x - w / 2 - 22 * s + j * 22 * s, yy)], YEL, 5)

def radiator(p, x0, y0, x1, y1, heat, t, waves=True):
    col = mix(RAD_C, RAD_H, heat)
    p.rr([x0, y0, x1, y1], 18, fill=col)
    with p.flat():
        n = max(3, int((x1 - x0) / 44))
        for j in range(1, n):
            x = lerp(x0, x1, j / n)
            p.line([(x, y0 + 14), (x, y1 - 14)], mix((172, 180, 194), (220, 130, 104), heat), 5)
    if waves and heat > 0.05:
        with p.flat():
            for j in range(3):
                xx = lerp(x0 + 50, x1 - 50, j / 2)
                u = (t * 0.7 + j * 0.33) % 1.0
                yy = y0 - 18 - 50 * u
                a = heat * (1 - u)
                c = mix(BG2, (255, 150, 110), a)
                pts = [(xx + 7 * math.sin(v * 0.45 + t * 4 + j), yy - v * 5) for v in range(0, 14)]
                p.line(pts, c, 4)

def battery(p, cx, cy, s, k=1.0):
    if k <= 0: return
    s *= eback(clamp(k))
    p.rr([cx - 70 * s, cy - 38 * s, cx + 62 * s, cy + 38 * s], 10 * s, fill=(90, 200, 120))
    p.rr([cx + 62 * s, cy - 16 * s, cx + 78 * s, cy + 16 * s], 4 * s, fill=(90, 200, 120))
    with p.flat():
        p.rect([cx - 60 * s, cy - 28 * s, cx - 10 * s, cy + 28 * s], fill=(60, 160, 90))
        p.text((cx + 20 * s, cy), "+", f2("anton", max(8, int(50 * s))), INK)

def trv_side(p, x, ybase, sc=1.0, heat=0.0, glow=0.0, t=0.0, label=None):
    """Side view of a TRV standing on its valve: head (knob) on top, valve body, pipe off to the right."""
    hw, hh = 52 * sc, 150 * sc
    top = ybase - 70 * sc - hh
    if glow > 0:
        g = 8 + 4 * math.sin(t * 8)
        p.rr([x - hw - g, top - g, x + hw + g, ybase - 70 * sc + g], 26, fill=mix(BG2, YEL, 0.55 * glow))
    p.rr([x - hw, top, x + hw, ybase - 70 * sc], 22 * sc, fill=KNOB)
    with p.flat():
        for j in range(1, 7):
            yy = top + j * hh / 7
            p.line([(x - hw + 8 * sc, yy), (x + hw - 8 * sc, yy)], KNOB_D, max(2, 3 * sc))
        p.rr([x - hw * 0.55, top + hh * 0.36, x + hw * 0.55, top + hh * 0.64], 8 * sc, fill=(250, 250, 246))
        if label:
            p.text((x, top + hh * 0.5), label, f2("anton", max(8, int(40 * sc))), (230, 120, 40))
    p.rr([x - 40 * sc, ybase - 74 * sc, x + 40 * sc, ybase], 10 * sc, fill=BRASS)

# ---------------- scene 1: the hook: turn it to 5... no faster ----------------
@V.scene(0)
def hook(p, t, L):
    a0, e0 = L(0)
    # dial close-up, turning from 3 to 5 straight away
    idx = lerp(3, 5, eio(prog(t, 0.25, 1.35)))
    k = eback(prog(t, 0.0, 0.3))
    # the radiator, warm, with its valve on the left
    radiator(p, 420, 800, 960, 1080, 0.55 + 0.1 * math.sin(t * 2), t)
    with p.flat():
        p.rect([300, 1034, 420, 1062], fill=PIPE)
        p.rect([270, 1060, 330, 1150], fill=PIPE)
    trv_side(p, 300, 1062, sc=1.0, t=t, glow=bump(t, 0.1, 0.3, 1.5, 1.8), label=str(int(round(idx))))
    p.line([(300, 762), (300, 742)], WHITE, 4)
    dial(p, 300, 595, 140, idx, t, k=k, glow=bump(t, 0.2, 0.4, 1.3, 1.6))
    # "faster?" then no
    kq = prog(t, 1.4, 1.7)
    pill(p, 735, 560, "HEATS FASTER?", kq, bg=YEL, size=42)
    cross(p, 735, 560, 70, prog(t, 2.2, 2.4), shake_t=t - 2.2)
    pill(p, 735, 680, "NOPE", prog(t, 2.3, 2.6), bg=RED, fg=WHITE, size=46)
    pill(p, 540, TOP, "TURNING IT TO 5...", bump(t, -1, 0, 1.6, 1.85), bg=WHITE, size=46)
    pill(p, 540, TOP, "...WON'T HEAT FASTER", bump(t, 1.85, 2.1, ASK[0] - 0.3, ASK[0]), bg=YEL, size=44)
    early_asks(p, t)

# ---------------- scene 2: inside the knob: wax, pin, spring ----------------
HX = 470
CAP_TOP = 488

def swell(t, L):
    a1, _ = L(1); a2, _ = L(2); a3, _ = L(3)
    s = lerp(0.0, 0.3, eio(prog(t, a1 + 4.6, a1 + 6.4)))
    s = lerp(s, 1.0, eio(prog(t, a2 + 0.4, a2 + 5.2)))
    s = lerp(s, 0.0, eio(prog(t, a3 + 0.8, a3 + 3.6)))
    return s

def flow_phase(t, L, t0):
    """integral of the flow speed since t0 (the valve chokes the flow as the wax swells)."""
    n = max(1, int((t - t0) * 20))
    dt = (t - t0) / n
    acc = 0.0
    for j in range(n):
        s = swell(t0 + (j + 0.5) * dt, L)
        acc += max(0.0, 1 - s) ** 1.6 * dt
    return acc

FLOW = [(60, 915), (HX - 170, 915), (HX + 170, 915), (870, 915), (870, 800)]

def zigzag(p, x, y0, y1, w, n, col, width):
    pts = [(x, y0)]
    for j in range(1, n * 2):
        pts.append((x + (w / 2 if j % 2 else -w / 2), lerp(y0, y1, j / (n * 2))))
    pts.append((x, y1))
    p.line(pts, col, width)

@V.scene(1, 3)
def inside(p, t, L):
    a1, e1 = L(1); a2, e2 = L(2); a3, e3 = L(3)
    k0 = eo(prog(t, a1 - 0.3, a1 + 0.3))
    s = swell(t, L)
    ph = flow_phase(t, L, a1 - 0.3)
    v = max(0.0, 1 - s) ** 1.6
    # radiator heat lags the flow
    heat = clamp(0.75 * (1 - swell(t - 1.2, L)))
    # ---- pipes and radiator ----
    radiator(p, 720, 450, 1000, 790, heat, t)
    with p.flat():
        p.rect([60, 872, HX - 168, 958], fill=PIPE)
        p.rect([HX + 168, 872, 902, 958], fill=PIPE)
        p.rect([838, 790, 902, 958], fill=PIPE)
        p.rect([60, 884, HX - 168, 946], fill=CHAN)
        p.rect([HX + 168, 884, 890, 946], fill=CHAN)
        p.rect([850, 800, 890, 946], fill=CHAN)
    # ---- valve body ----
    p.rr([HX - 175, 790, HX + 175, 985], 22, fill=BRASS)
    with p.flat():
        p.rect([HX - 175, 884, HX + 175, 946], fill=CHAN)
        p.rect([HX - 38, 798, HX + 38, 884], fill=(120, 86, 30))
        # the gate on the end of the pin
        gy = 808 + 76 * s
        p.rr([HX - 30, gy, HX + 30, gy + 62], 8, fill=(70, 78, 92))
    # hot water dots (stop when the gate is down)
    with p.flat():
        for j in range(16):
            u = (ph * 0.35 + j / 16) % 1.0
            x, y = path_point(FLOW, u)
            if HX - 34 < x < HX + 34 and s > 0.5: continue
            cool = s if x > HX else 0.0
            p.circle(x, y, 11, fill=mix(HOT, (110, 120, 140), clamp(cool * 1.2)))
    # ---- the head (knob), cut open ----
    p.rr([HX - 150, 430, HX + 150, 790], 40, fill=KNOB)
    with p.flat():
        p.rr([HX - 115, 456, HX + 115, 770], 24, fill=CAV)
        # wax capsule
        cb = 610 + 80 * s
        cw = 150 + 24 * s
        p.rr([HX - cw / 2, CAP_TOP, HX + cw / 2, cb], 30, fill=mix(WAX, (255, 150, 60), s))
        p.rr([HX - cw / 2, CAP_TOP, HX + cw / 2, cb], 30, outline=WAX_D, width=4)
        for j in range(5):
            bx = HX - cw / 2 + 24 + ((j * 37 + t * 30 * (0.3 + s)) % (cw - 48))
            by = CAP_TOP + 30 + ((j * 53 + t * 18) % max(20, cb - CAP_TOP - 60))
            p.circle(bx, by, 7 + 3 * s, fill=mix(WAX, (255, 230, 170), 0.6))
        # pin + collar + spring
        p.rect([HX - 9, cb, HX + 9, gy + 4], fill=(205, 210, 220))
        collar = cb + 18
        p.rr([HX - 46, collar, HX + 46, collar + 14], 5, fill=(205, 210, 220))
        sp_hl = bump(t, a3 + 1.6, a3 + 1.9, e3, e3 + 1)
        zigzag(p, HX, collar + 14, 768, 80, 5, mix((160, 170, 186), YEL, sp_hl), 7)
    # the cover rolls up to show the inside
    rv = eio(prog(t, a1 + 2.7, a1 + 3.5))
    if rv < 1:
        p.rr([HX - 118, 452, HX + 118, 452 + 322 * (1 - rv)], 24, fill=KNOB)
        with p.flat():
            for j in range(1, 9):
                yy = 452 + j * 36
                if yy < 452 + 322 * (1 - rv) - 8:
                    p.line([(HX - 100, yy), (HX + 100, yy)], KNOB_D, 4)
    # ---- room thermometer ----
    kth = prog(t, a1 + 4.2, a1 + 4.6)
    thermometer(p, 140, 470, 760, 0.25 + 0.6 * swell(t + 0.4, L), kth, col=mix(BLUE, RED, s))
    pill(p, 140, 838, "ROOM", kth, bg=WHITE, size=26)
    # ---- labels ----
    battery(p, 175, 560, 1.0, bump(t, a1 + 0.9, a1 + 1.2, a1 + 3.6, a1 + 3.9))
    cross(p, 175, 560, 62, bump(t, a1 + 1.7, a1 + 1.9, a1 + 3.6, a1 + 3.9), shake_t=t - a1 - 1.7)
    pill(p, 190, 665, "NO BATTERIES", bump(t, a1 + 1.8, a1 + 2.1, a1 + 3.6, a1 + 3.9), bg=WHITE, size=28)
    pill(p, HX, 610, "IT'S A THERMOSTAT", bump(t, a1 + 0.3, a1 + 0.6, a1 + 2.5, a1 + 2.8), bg=YEL, size=30)
    pill(p, HX, 548, "WAX OR LIQUID", bump(t, a1 + 3.4, a1 + 3.7, a2 + 0.9, a2 + 1.2), bg=YEL, size=28)
    # pin
    kp = bump(t, a2 + 1.2, a2 + 1.5, a3 - 0.2, a3 + 0.1)
    if kp > 0:
        py = 700 + 40 * s
        with p.flat():
            p.line([(HX - 14, py), (300, py)], WHITE, 4)
        pill(p, 240, py, "PIN", kp, bg=WHITE, size=34)
    ksp = bump(t, a3 + 1.6, a3 + 1.9, e3, e3 + 1)
    if ksp > 0:
        with p.flat():
            p.line([(HX - 44, 740), (330, 740)], WHITE, 4)
        pill(p, 240, 740, "SPRING", ksp, bg=YEL, size=32)
    pill(p, 200, 1015, "HOT WATER IN", bump(t, a1 - 0.1, a1 + 0.2, a2 + 2.6, a2 + 2.9), bg=HOT, fg=INK, size=30)
    kshut = bump(t, a2 + 4.4, a2 + 4.7, a3 + 0.9, a3 + 1.2)
    pill(p, HX, 1040, "FLOW SQUEEZED OFF", kshut, bg=RED, fg=WHITE, size=32)
    kon = prog(t, a3 + 3.6, a3 + 3.9)
    pill(p, HX, 1040, "FLOWING AGAIN", kon, bg=GREEN, size=34)
    tick(p, HX + 190, 1040, 34, prog(t, a3 + 3.8, a3 + 4.1))
    pill(p, 860, 1040, "WARMER ROOM", bump(t, a2 + 0.3, a2 + 0.6, a2 + 3.8, a2 + 4.1), bg=WHITE, size=28)
    # top slot once the early asks have gone
    if top_free(t):
        pill(p, 540, TOP, "IT PUSHES A PIN DOWN", bump(t, FOLLOW[1], FOLLOW[1] + 0.25, a2 + 4.2, a2 + 4.4), bg=WHITE, size=42)
        pill(p, 540, TOP, "AND SHUTS OFF THE HOT WATER", bump(t, a2 + 4.4, a2 + 4.65, a3 - 0.2, a3), bg=RED, fg=WHITE, size=38)
        pill(p, 540, TOP, "COOLER: IT SHRINKS", bump(t, a3, a3 + 0.25, a3 + 1.5, a3 + 1.7), bg=BLUE, size=42)
        pill(p, 540, TOP, "A SPRING OPENS IT AGAIN", prog(t, a3 + 1.7, a3 + 1.95), bg=YEL, size=40)
    early_asks(p, t)

# ---------------- scene 3: the numbers are temperatures ----------------
def bars_icon(p, cx, cy, k, t):
    if k <= 0: return
    s = eback(clamp(k))
    for j in range(5):
        h = (30 + j * 22) * s
        x = cx - 110 * s + j * 50 * s
        lit = (t * 3 + j * 0.0) % 5 > j
        p.rr([x, cy + 60 * s - h, x + 34 * s, cy + 60 * s], 6 * s, fill=YEL if lit else (70, 84, 108))

@V.scene(4)
def numbers(p, t, L):
    a, e = L(4)
    k0 = prog(t, a - 0.3, a + 0.2)
    idx = 1.0
    idx = lerp(idx, 5.0, eio(prog(t, a + 2.6, a + 4.4)))
    idx = lerp(idx, 3.0, eio(prog(t, a + 4.8, a + 5.9)))
    dial(p, 430, 690, 200, idx, t, k=k0, glow=bump(t, a + 4.8, a + 5.1, 99, 100))
    # thermometer whose set-point follows the dial
    setp = (idx - 1) / 4                    # 1..5 -> 0..1 (14..26 C)
    kt = prog(t, a + 2.2, a + 2.6)
    thermometer(p, 880, 500, 820, 0.15 + 0.1 * math.sin(t * 2), kt, col=BLUE, mark=0.08 + 0.84 * setp)
    if kt > 0:
        temp = int(round(14 + 12 * setp))
        pill(p, 880, 915, "SHUTS AT", kt, bg=WHITE, size=28)
        p.text((880, 985), f"{temp}°C", f2("anton", 64), YEL)
    # not power levels
    kb = bump(t, a + 0.2, a + 0.5, a + 2.2, a + 2.5)
    bars_icon(p, 430, 990, kb, t)
    cross(p, 430, 1000, 70, bump(t, a + 1.0, a + 1.2, a + 2.2, a + 2.5), shake_t=t - a - 1.0)
    # 3 is about 20
    k3 = prog(t, a + 5.9, a + 6.2)
    if k3 > 0:
        pill(p, 430, 945, "ON MANY VALVES", k3, bg=WHITE, size=30)
        p.text((430, 1050), "3 ≈ 20°C", f2("anton", int(96 * eback(k3)) + 1), YEL)
    pill(p, 540, TOP, "NOT POWER LEVELS", bump(t, a - 0.2, a + 0.1, a + 2.3, a + 2.5), bg=RED, fg=WHITE, size=44)
    pill(p, 540, TOP, "THEY'RE TEMPERATURES", prog(t, a + 2.5, a + 2.75), bg=YEL, size=44)

# ---------------- scene 4: 3 vs 5, same speed; 5 just overshoots ----------------
def side_room(p, cx, num, t, room, flow, k, hot=0.0, on=True):
    if k <= 0: return
    dial(p, cx, 545, 95, num, t, k=k)
    # pipe with hot water dots
    with p.flat():
        p.rr([cx - 200, 698, cx + 200, 746], 20, fill=PIPE)
        p.rr([cx - 196, 706, cx + 196, 738], 16, fill=CHAN)
        for j in range(7):
            u = (flow + j / 7) % 1.0
            p.circle(cx - 185 + 370 * u, 722, 10, fill=HOT if on else PIPE_D)
    # thermometer and reading
    thermometer(p, cx - 80, 795, 1030, room, k, col=mix(BLUE, RED, room))
    temp = int(round(12 + 16 * room))
    col = RED if hot > 0.5 else WHITE
    p.text((cx + 60, 900), f"{temp}°C", f2("anton", 70), col)

@V.scene(5, 6)
def race(p, t, L):
    a5, e5 = L(5); a6, e6 = L(6)
    k0 = prog(t, a5 - 0.3, a5 + 0.2)
    with p.flat():
        p.line([(540, 440), (540, 1060)], (60, 76, 100), 4)
    # rooms warm at the same rate until 20 C; the 5 side keeps going to 26 C
    r_common = lerp(0.0, 0.5, eio(prog(t, a5 + 0.6, a6 + 0.2)))         # 12 -> 20 C
    r_left = r_common
    r_right = lerp(r_common, 0.875, eio(prog(t, a6 + 0.3, a6 + 3.0)))   # -> 26 C
    left_flow = (t - a5) * 0.5 if t < a6 + 0.3 else (a6 + 0.3 - a5) * 0.5
    right_flow = (t - a5) * 0.5 if t < a6 + 3.0 else (a6 + 3.0 - a5) * 0.5
    side_room(p, 290, 3, t, r_left, left_flow, k0, on=t < a6 + 0.3)
    side_room(p, 790, 5, t, r_right, right_flow, prog(t, a5, a5 + 0.4), hot=prog(t, a6 + 2.4, a6 + 2.6), on=t < a6 + 3.0)
    pill(p, 290, 664, "ON 3", k0, bg=WHITE, size=32)
    pill(p, 790, 664, "ON 5", prog(t, a5, a5 + 0.4), bg=WHITE, size=32)
    ks = bump(t, a5 + 3.0, a5 + 3.3, a6 - 0.1, a6 + 0.2)
    pill(p, 540, 1105, "SAME SPEED", ks, bg=GREEN, size=42)
    tick(p, 540, 455, 40, ks)
    # left settles, right overshoots
    kl = prog(t, a6 + 0.5, a6 + 0.8)
    pill(p, 290, 1105, "SHUTS AT 20°C", kl, bg=GREEN, size=30)
    kr = prog(t, a6 + 2.5, a6 + 2.8)
    pill(p, 790, 1105, "TOO HOT", kr, bg=RED, fg=WHITE, size=36)
    pill(p, 790, 760, "STILL OPEN", bump(t, a6 + 0.9, a6 + 1.2, a6 + 2.4, a6 + 2.6), bg=YEL, size=28)
    pill(p, 540, TOP, "COLD ROOM: BOTH WIDE OPEN", bump(t, a5 - 0.2, a5 + 0.1, a6 - 0.2, a6), bg=WHITE, size=40)
    pill(p, 540, TOP, "5 JUST HEATS FOR LONGER", prog(t, a6, a6 + 0.25), bg=YEL, size=40)

# ---------------- scene 5: the snowflake ----------------
def window(p, x0, y0, x1, y1, t, snow=1.0):
    p.rr([x0, y0, x1, y1], 14, fill=(232, 236, 242))
    with p.flat():
        p.rect([x0 + 16, y0 + 16, x1 - 16, y1 - 16], fill=(24, 40, 70))
        if snow > 0:
            for j in range(16):
                sx = x0 + 30 + (j * 61) % (x1 - x0 - 60)
                sy = y0 + 20 + ((t * (40 + j % 4 * 12) + j * 47) % (y1 - y0 - 40))
                sx += 8 * math.sin(t * 2 + j)
                snowflake(p, sx, sy, 9 + (j % 3) * 3, col=mix((24, 40, 70), WHITE, snow), w=3)
        p.line([((x0 + x1) / 2, y0 + 16), ((x0 + x1) / 2, y1 - 16)], (232, 236, 242), 12)
        p.line([(x0 + 16, (y0 + y1) / 2), (x1 - 16, (y0 + y1) / 2)], (232, 236, 242), 12)

@V.scene(7)
def frost(p, t, L):
    a, e = L(7)
    k0 = prog(t, a - 0.3, a + 0.2)
    idx = lerp(3.0, 0.0, eio(prog(t, a + 0.4, a + 2.0)))
    dial(p, 300, 620, 180, idx, t, k=k0, glow=bump(t, a + 2.0, a + 2.3, 99, 100))
    if k0 > 0:
        window(p, 600, 440, 970, 790, t, snow=k0)
    # 7 C and pipes that don't freeze
    k7 = prog(t, a + 3.9, a + 4.3)
    if k7 > 0:
        p.text((300, 930), "≈7°C", f2("anton", int(120 * eback(k7)) + 1), BLUE)
    kp = prog(t, a + 5.2, a + 5.6)
    if kp > 0:
        with p.flat():
            p.rr([560, 880, 1000, 940], 24, fill=PIPE)
            p.rr([566, 890, 994, 930], 18, fill=CHAN)
            for j in range(7):
                u = ((t - a) * 0.25 + j / 7) % 1.0
                p.circle(575 + 410 * u, 910, 9, fill=BLUE)
        tick(p, 780, 1020, 44, prog(t, a + 5.7, a + 6.0))
        pill(p, 780, 1105, "NO FROZEN PIPES", prog(t, a + 5.8, a + 6.1), bg=GREEN, size=32)
    pill(p, 300, 1105, "FROST PROTECTION", bump(t, a + 2.1, a + 2.4, a + 5.6, a + 5.8), bg=BLUE, size=32)
    pill(p, 540, TOP, "THE STAR OR SNOWFLAKE", bump(t, a - 0.2, a + 0.1, a + 2.4, a + 2.6), bg=WHITE, size=42)
    pill(p, 540, TOP, "FROST PROTECTION", prog(t, a + 2.6, a + 2.85), bg=BLUE, size=44)

# ---------------- scene 6: don't hide it ----------------
def curtain(p, x0, x1, y0, y1, k, t, left=True):
    """a curtain panel; k = 0 open (bunched at the side) .. 1 drawn across."""
    w = lerp(70, (x1 - x0), clamp(k))
    xa, xb = (x0, x0 + w) if left else (x1 - w, x1)
    p.rr([xa, y0, xb, y1], 10, fill=(178, 70, 86))
    with p.flat():
        n = 5
        for j in range(1, n):
            xx = lerp(xa, xb, j / n)
            p.line([(xx, y0 + 6), (xx + 6 * math.sin(t * 2 + j), y1 - 6)], (140, 50, 66), 6)

def sofa(p, x, y, k):
    if k <= 0: return
    p.rr([x - 230, y - 130, x + 230, y + 40], 40, fill=(80, 120, 170))
    p.rr([x - 260, y - 40, x - 170, y + 90], 30, fill=(66, 102, 150))
    p.rr([x + 170, y - 40, x + 260, y + 90], 30, fill=(66, 102, 150))
    p.rr([x - 180, y - 10, x + 180, y + 90], 20, fill=(96, 140, 192))
    with p.flat():
        p.line([(x, y - 6), (x, y + 86)], (70, 110, 160), 5)

@V.scene(8)
def hidden(p, t, L):
    a, e = L(8)
    k0 = prog(t, a - 0.3, a + 0.2)
    # window, radiator under it, TRV on the radiator's left
    window(p, 330, 430, 790, 700, t, snow=0.0)
    with p.flat():
        p.line([(120, 418), (960, 418)], (200, 170, 130), 10)
    radiator(p, 400, 820, 900, 1010, 0.6, t)
    with p.flat():
        p.rect([300, 984, 400, 1006], fill=PIPE)
        p.rect([272, 1004, 328, 1150], fill=PIPE)
    trv_ok = bump(t, a + 4.1, a + 4.4, 99, 100)
    trv_side(p, 300, 1006, sc=0.85, t=t, glow=trv_ok)
    # room air reaching the TRV once it's in the open
    if trv_ok > 0:
        with p.flat():
            for j in range(4):
                u = ((t - a) * 0.6 + j / 4) % 1.0
                xx = lerp(600, 350, u)
                yy = 800 + 30 * math.sin(u * 6 + j)
                p.arc([xx - 26, yy - 26, xx + 26, yy + 26], 120, 240, mix(BG2, WHITE, trv_ok * (1 - u)), 5)
    # curtains drawn right down to the floor, covering it
    kc = eio(prog(t, a + 1.2, a + 1.8)) * (1 - eio(prog(t, a + 2.4, a + 2.8)))
    curtain(p, 120, 540, 422, 1100, kc, t, left=True)
    curtain(p, 540, 960, 422, 1100, kc, t, left=False)
    cross(p, 540, 760, 80, bump(t, a + 1.9, a + 2.1, a + 2.4, a + 2.6), shake_t=t - a - 1.9)
    # then a sofa pushed in front of it
    ks = eio(prog(t, a + 2.6, a + 3.1)) * (1 - eio(prog(t, a + 3.7, a + 4.1))) if t < a + 4.2 else 0.0
    sofa(p, lerp(1350, 420, ks), 965, ks)
    cross(p, 420, 760, 70, bump(t, a + 3.1, a + 3.3, a + 3.6, a + 3.8), shake_t=t - a - 3.1)
    pill(p, 540, 1110, "DON'T HIDE IT", bump(t, a + 1.9, a + 2.2, a + 3.9, a + 4.1), bg=RED, fg=WHITE, size=40)
    pill(p, 600, 1110, "IT FEELS THE ROOM'S AIR", prog(t, a + 4.2, a + 4.5), bg=GREEN, size=34)
    tick(p, 300, 760, 44, prog(t, a + 4.5, a + 4.8))
    pill(p, 540, TOP, "ONE MORE THING", bump(t, a - 0.2, a + 0.1, a + 1.5, a + 1.7), bg=WHITE, size=44)
    pill(p, 540, TOP, "NO CURTAINS OR SOFAS OVER IT", prog(t, a + 1.7, a + 1.95), bg=YEL, size=38)

# ---------------- scene 7: what's yours on?; follow ----------------
@V.scene(9, 10)
def outro(p, t, L):
    a9, e9 = L(9); a10, e10 = L(10)
    k0 = prog(t, a9 - 0.3, a9 + 0.2)
    idx = 2.5 + 2.4 * math.sin((t - a9) * 1.1)
    idx = clamp(idx, 0.0, 5.0)
    dial(p, 540, 690, 200, idx, t, k=k0)
    q = prog(t, a9 + 0.5, a9 + 0.8)
    if q > 0:
        p.text((860, 470), "?", f2("anton", int(150 * eback(q)) + 1), YEL)
        p.text((220, 520), "?", f2("anton", int(100 * eback(q)) + 1), YEL)
    comment_bubble(p, 540, 1040, prog(t, a9 + 1.6, a9 + 1.9), t, sc0=0.6)
    pill(p, 540, TOP, "WHAT NUMBER IS YOURS ON?", bump(t, a9 - 0.2, a9 + 0.05, a10 - 0.15, a10 + 0.05), bg=YEL, size=42)
    fk = prog(t, a10 + 0.05, a10 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a10 + 0.05)

@V.sounds
def cues(L):
    s = lambda i, x: L(i)[0] + x
    out = [(0.05, "pop"), (0.4, "pop"), (0.8, "pop"), (1.2, "pop"), (1.45, "pop"), (2.2, "thud"), (2.3, "pop"),
           (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(s(1, 0.9), "pop"), (s(1, 1.7), "thud"), (s(1, 2.7), "whoosh"), (s(1, 3.4), "pop"), (s(1, 4.2), "pop")]
    out += [(s(2, 1.2), "pop"), (s(2, 4.4), "thud")]
    out += [(s(3, 1.6), "boing"), (s(3, 3.6), "ding")]
    out += [(s(4, 1.0), "thud"), (s(4, 2.5), "pop"), (s(4, 3.0), "pop"), (s(4, 3.5), "pop"), (s(4, 4.0), "pop"), (s(4, 5.9), "ding")]
    out += [(s(5, 3.0), "ding"), (s(6, 0.5), "pop"), (s(6, 2.5), "thud")]
    out += [(s(7, 2.0), "ding"), (s(7, 3.9), "pop"), (s(7, 5.7), "ding")]
    out += [(s(8, 1.2), "whoosh"), (s(8, 1.9), "thud"), (s(8, 2.4), "whoosh"), (s(8, 2.6), "whoosh"), (s(8, 3.1), "thud"), (s(8, 3.7), "whoosh"), (s(8, 4.5), "ding")]
    out += [(s(9, 0.5), "pop"), (s(9, 1.6), "pop"), (s(10, 0.1), "pop")]
    return out

if __name__ == "__main__":
    V.main()
