"""Episode 23 (long): How a kettle knows to switch itself off. Posts 07:00 on 8 Dec 2026.
    python3 -I videos/2026-12-08-kettle-switch/make.py tts | stills ... | render videos/2026-12-08-kettle-switch.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "kettle-switch", episode=23, title="How does your kettle know it's *boiling*?",
    lines=[
        "Your kettle is switched off by its own steam.",
        "When the water boils, steam rushes down a hidden tube, often in the handle, and hits a small metal disc near the base.",
        "That disc is two metals bonded together, and heat makes one grow more than the other.",
        "So it doesn't slowly bend. It snaps inside out, like an umbrella in the wind.",
        "The snap pushes a lever, the switch flicks up, and the power's cut.",
        "Why steam? Because water doesn't always boil at a hundred degrees. Up a mountain it boils cooler, so a switch waiting for a hundred might never click.",
        "Steam only floods that tube once the water's properly boiling, whatever temperature that is.",
        "It's also why many kettles won't switch off with the lid open. The steam escapes before it reaches the disc.",
        "As it cools, the disc snaps back, ready for your next cup.",
        "Many kettle switches are based on designs by English inventor John Taylor. Well over a billion have been made.",
        "Tea or coffee: what's your kettle making today? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Your kettle is switched off by its own *steam*.",
        "When the water boils, *steam* rushes down a *hidden tube*, often in the handle, and hits a small *metal disc* near the base.",
        "That disc is *two metals* bonded together, and heat makes one *grow more* than the other.",
        "So it doesn't slowly bend. It *snaps* inside out, like an *umbrella* in the wind.",
        "The snap pushes a *lever*, the switch *flicks up*, and the power's *cut*.",
        "Why steam? Because water doesn't always boil at *100°C*. Up a *mountain* it boils *cooler*, so a switch waiting for 100 might *never click*.",
        "Steam only floods that tube once the water's *properly boiling*, whatever temperature that is.",
        "It's also why many kettles won't switch off with the *lid open*. The steam *escapes* before it reaches the disc.",
        "As it cools, the disc *snaps back*, ready for your next cup.",
        "Many kettle switches are based on designs by English inventor *John Taylor*. Well over a *billion* have been made.",
        "*Tea* or *coffee*: what's your kettle making today? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

# ---------------- palette ----------------
KET = (238, 240, 242)
KET_D = (198, 202, 210)
CAV = (30, 40, 58)
WATER = (64, 140, 222)
STEAM = (236, 242, 250)
HOT = (255, 112, 72)
COPPER = (226, 132, 74)
STEEL = (172, 182, 198)
TUBEC = (20, 28, 42)
BOX = (206, 210, 220)
BASE = (64, 72, 88)
OFFC = (96, 98, 108)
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
        pill(p, 590, TOP, "TEA OR COFFEE? TELL ME BELOW", kq, bg=WHITE, size=37)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

def top_free(t):
    return not (ASK[0] - 0.3 < t < FOLLOW[1] + 0.1)

# ---------------- drawings ----------------
def click_burst(p, x, y, t, t0, size=58):
    k = bump(t, t0, t0 + 0.12, t0 + 0.75, t0 + 0.95)
    if k <= 0: return
    s = eback(clamp(prog(t, t0, t0 + 0.25)))
    with p.flat():
        for j in range(8):
            a = j * math.pi / 4 + 0.3
            r0, r1 = 44 * s, 74 * s
            p.line([(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))], mix(BG2, YEL, k), 6)
    p.text((x, y), "CLICK!", f2("anton", max(8, int(size * s))), mix(BG2, YEL, k))

def disc_arc(p, cx, cy, hw, h, hot=0.0, w=8, cool=0.0):
    """Cross-section of the bimetal disc. h>0: domed up, h<0: dished down."""
    top, bot = [], []
    for i in range(25):
        u = -1 + 2 * i / 24
        y = cy - h * (1 - u * u)
        top.append((cx + u * hw, y - w / 2))
        bot.append((cx + u * hw, y + w / 2))
    ctop = mix(mix(COPPER, (255, 166, 96), hot), (150, 170, 200), cool)
    with p.flat():
        if hot > 0.05 and w < 12:
            for j in range(2):
                pts = [(x, y - w * (1.2 + j * 0.9)) for x, y in top]
                p.line(pts, mix(BG2, (255, 140, 80), hot * (0.35 - j * 0.15)), w)
        p.line(top, ctop, w)
        p.line(bot, STEEL, w)

# cut-away kettle (side view)
BODY = [170, 520, 640, 1060]
CAVB = [200, 556, 610, 1032]
WL = 772
HANDLE = [(596, 598), (812, 612), (850, 652), (852, 1000)]
TUBEP = [(604, 602), (812, 617), (846, 656), (848, 985), (800, 1018)]
DISC = (770, 1038)
ROCK = (906, 990)
HINGE = (522, 508)

def kettle_cut(p, t, power=1.0, boil=1.0, front=0.0, phase=0.0, snap=0.0, lid=0.0, escape=0.0, hot=0.0,
               talpha=1.0, sw=None, tube_hl=0.0, disc_hl=0.0):
    sw = 1 - power if sw is None else sw
    p.rr([130, 1064, 972, 1112], 18, fill=BASE)
    with p.flat():
        p.line(HANDLE, KET, 66)
    p.poly([(178, 585), (92, 528), (80, 552), (176, 668)], KET_D)
    p.rr(BODY, 70, fill=KET)
    with p.flat():
        p.rr(CAVB, 46, fill=CAV)
        # water
        p.rect([200, WL, 610, 1032 - 46], fill=WATER)
        p.rr([200, 1032 - 92, 610, 1032], 46, fill=WATER)
        wave = [(x, WL - (5 + 4 * boil) * math.sin(x / 26 + t * 9) * boil) for x in range(200, 611, 10)]
        p.poly(wave + [(610, WL + 12), (200, WL + 12)], WATER)
        # element
        p.rr([214, 1004, 596, 1020], 6, fill=mix((120, 124, 132), HOT, power))
        if power > 0.05:
            p.rr([214, 998, 596, 1004], 3, fill=mix(WATER, (255, 160, 120), 0.5 * power))
        # bubbles
        for j in range(16):
            if j / 16 >= boil: continue
            u = (t * 0.55 * (0.6 + 0.6 * boil) + j * 0.618) % 1.0
            x = 232 + (j * 97) % 350 + 7 * math.sin(t * 5 + j)
            y = lerp(996, WL + 14, u)
            p.circle(x, y, 5 + 9 * u, fill=mix(WATER, WHITE, 0.55))
        # steam puffs above the water
        for j in range(10):
            u = (t * 0.5 + j * 0.37) % 1.0
            sx = 240 + (j * 71) % 320
            if escape > 0.5:
                tx, ty = 300 + (j * 37) % 200, 430
            else:
                tx, ty = 596, 602
            x = lerp(sx, tx, u ** 1.2)
            y = lerp(WL - 14, ty, u)
            a = boil * math.sin(math.pi * u)
            base = CAV if y > 528 else BG2
            p.circle(x, y, lerp(14, 30, u), fill=mix(base, STEAM, 0.75 * a))
        # opening under the lid
        if lid > 0.01:
            p.rect([272, 518, 520, 560], fill=CAV)
        # steam tube through the wall and down the handle
        tc = mix(TUBEC, (90, 70, 30), tube_hl)
        p.line(TUBEP, tc, 26)
        if tube_hl > 0:
            g = 4 + 3 * math.sin(t * 9)
            p.line(TUBEP, mix(KET, YEL, tube_hl), 26 + 2 * g)
            p.line(TUBEP, tc, 24)
        for k in range(12):
            u = (phase + k / 12) % 1.0
            if u <= front:
                x, y = path_point(TUBEP, u)
                p.circle(x, y, 9, fill=mix(TUBEC, STEAM, talpha))
        if 0.02 < front < 0.98 and talpha > 0:
            x, y = path_point(TUBEP, front)
            p.circle(x, y, 13, fill=mix(TUBEC, STEAM, talpha))
    # lid
    th = math.radians(166) * clamp(lid)
    lid_pts = [(268, 486), (522, 486), (522, 530), (268, 530)]
    knob = [(370, 460), (420, 460), (420, 488), (370, 488)]
    p.poly([rot(q, HINGE, th) for q in lid_pts], KET_D)
    p.poly([rot(q, HINGE, th) for q in knob], KET_D)
    # control box with the disc and the switch
    p.rr([640, 988, 962, 1072], 22, fill=BOX)
    with p.flat():
        if disc_hl > 0:
            g = 5 + 3 * math.sin(t * 9)
            p.rr([690 - g, 1004 - g, 850 + g, 1066 + g], 16, fill=mix(BOX, YEL, disc_hl))
        p.rr([690, 1004, 850, 1066], 14, fill=CAV)
        disc_arc(p, DISC[0], DISC[1], 56, lerp(-11, 11, snap), hot=hot, w=8)
        # rocker switch
        ang = math.radians(lerp(14, -58, sw))
        end = (ROCK[0] + 74 * math.cos(ang), ROCK[1] + 74 * math.sin(ang))
        p.line([ROCK, end], (70, 76, 92), 26)
        p.circle(end[0], end[1], 17, fill=(70, 76, 92))
        p.circle(ROCK[0], ROCK[1], 11, fill=(120, 124, 134))
        # light
        if power > 0.05:
            p.circle(906, 1036, 24, fill=mix(BOX, ORANGE, 0.35 * power))
        p.circle(906, 1036, 12, fill=mix(OFFC, ORANGE, power))

def kettle_icon(p, cx, cy, sc, t, power=1.0, steam=0.0, seed=0):
    """Small plain kettle; (cx, cy) = middle of the body."""
    w, h = 220 * sc, 240 * sc
    with p.flat():
        p.line([(cx + w / 2 - 14 * sc, cy - h / 2 + 34 * sc), (cx + w / 2 + 52 * sc, cy - h / 2 + 44 * sc),
                (cx + w / 2 + 62 * sc, cy + h / 2 - 54 * sc), (cx + w / 2 - 14 * sc, cy + h / 2 - 34 * sc)], KET_D, max(3, 28 * sc))
    p.poly([(cx - w / 2 + 8 * sc, cy - h / 2 + 50 * sc), (cx - w / 2 - 58 * sc, cy - h / 2 + 8 * sc),
            (cx - w / 2 - 64 * sc, cy - h / 2 + 26 * sc), (cx - w / 2 + 8 * sc, cy - h / 2 + 124 * sc)], KET_D)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40 * sc, fill=KET)
    with p.flat():
        p.rr([cx - 62 * sc, cy - h / 2 - 20 * sc, cx + 62 * sc, cy - h / 2 + 6 * sc], 10 * sc, fill=KET_D)
        p.rr([cx - 16 * sc, cy - h / 2 - 38 * sc, cx + 16 * sc, cy - h / 2 - 16 * sc], 6 * sc, fill=KET_D)
        p.rr([cx - 76 * sc, cy - 40 * sc, cx - 46 * sc, cy + 84 * sc], 12 * sc, fill=WATER)
        p.rr([cx - w / 2 - 22 * sc, cy + h / 2, cx + w / 2 + 22 * sc, cy + h / 2 + 26 * sc], 10 * sc, fill=BASE)
        if power > 0.05:
            p.circle(cx + w / 2 - 34 * sc, cy + h / 2 - 34 * sc, 22 * sc, fill=mix(KET, ORANGE, 0.4 * power))
        p.circle(cx + w / 2 - 34 * sc, cy + h / 2 - 34 * sc, 11 * sc, fill=mix(OFFC, ORANGE, power))
        if steam > 0:
            sx, sy = cx - w / 2 - 62 * sc, cy - h / 2 + 12 * sc
            for j in range(5):
                u = (t * 0.7 + j / 5 + seed * 0.13) % 1.0
                a = steam * math.sin(math.pi * u)
                p.circle(sx - 10 * sc + 30 * sc * math.sin(u * 5 + j), sy - 160 * sc * u, (14 + 18 * u) * sc, fill=mix(BG2, STEAM, 0.7 * a))

def mug(p, cx, cy, liquid, t, k=1.0, steam=1.0):
    if k <= 0: return
    s = eback(clamp(k))
    w, h = 150 * s, 170 * s
    with p.flat():
        p.arc([cx + w / 2 - 30 * s, cy - 50 * s, cx + w / 2 + 50 * s, cy + 40 * s], 270, 90, KET, max(3, 18 * s))
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 26 * s, fill=KET)
    with p.flat():
        p.ell([cx - w / 2 + 10 * s, cy - h / 2 + 4 * s, cx + w / 2 - 10 * s, cy - h / 2 + 30 * s], fill=liquid)
        for j in range(3):
            u = (t * 0.6 + j / 3) % 1.0
            a = steam * math.sin(math.pi * u) * clamp(k)
            pts = [(cx + (j - 1) * 34 * s + 9 * math.sin(v * 0.5 + t * 4 + j), cy - h / 2 - 20 * s - v * 6 * s - 60 * u * s) for v in range(12)]
            p.line(pts, mix(BG2, STEAM, 0.8 * a), max(2, 6 * s))

def thermometer(p, x, y0, y1, level, k=1.0, col=RED):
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

# ---------------- scene 1: switched off by its own steam (twice) ----------------
def s0_state(t):
    if t < 3.0:
        front = eio(prog(t, 0.12, 1.85))
        talpha = 1 - prog(t, 2.6, 3.0)
        hot = clamp((front - 0.8) / 0.2) * talpha
    else:
        front = eio(prog(t, 4.35, 7.85))
        talpha = 1.0
        hot = clamp((front - 0.8) / 0.2)
    snap = eo(prog(t, 1.9, 2.02)) * (1 - eio(prog(t, 3.0, 3.3))) + eo(prog(t, 9.28, 9.4))
    sw = eo(prog(t, 1.98, 2.1)) * (1 - eio(prog(t, 3.1, 3.35))) + eo(prog(t, 9.36, 9.48))
    boil = 1 - 0.75 * prog(t, 2.2, 3.1) + 0.75 * prog(t, 3.3, 4.1) - 0.75 * prog(t, 9.7, 10.6)
    return front, talpha, hot, snap, sw, boil

@V.scene(0, 1)
def hook(p, t, L):
    a1, e1 = L(1)
    front, talpha, hot, snap, sw, boil = s0_state(t)
    kettle_cut(p, t, power=1 - sw, sw=sw, boil=boil, front=front, phase=t * 0.8, snap=snap, hot=hot, talpha=talpha,
               tube_hl=bump(t, 5.0, 5.3, 7.6, 8.0), disc_hl=bump(t, 8.5, 8.8, 9.9, 10.3))
    click_burst(p, 732, 900, t, 2.05)
    click_burst(p, 732, 900, t, 9.42)
    pill(p, 540, TOP, "SWITCHED OFF BY ITS OWN STEAM", bump(t, -1, 0, ASK[0] - 0.35, ASK[0] - 0.1), bg=YEL, size=40)
    pill(p, 405, 690, "BOILING", bump(t, 3.2, 3.5, 4.4, 4.7), bg=WHITE, size=32)
    pill(p, 405, 690, "STEAM", bump(t, 4.5, 4.8, 6.6, 6.9), bg=WHITE, size=34)
    kt = bump(t, 5.2, 5.5, 99, 100)
    if kt > 0:
        with p.flat():
            p.line([(800, 494), (830, 600)], mix(BG2, WHITE, kt), 4)
        pill(p, 790, 470, "HIDDEN TUBE", kt, bg=YEL, size=30)
    pill(p, 735, 760, "IN THE", bump(t, 6.6, 6.9, 99, 100), bg=WHITE, size=28)
    pill(p, 735, 806, "HANDLE", bump(t, 6.7, 7.0, 99, 100), bg=WHITE, size=28)
    kd = bump(t, 8.55, 8.85, 99, 100)
    if kd > 0:
        with p.flat():
            p.line([(596, 950), (690, 1022)], mix(BG2, WHITE, kd), 4)
        pill(p, 470, 950, "METAL DISC", kd, bg=YEL, size=32)
    early_asks(p, t)

# ---------------- scene 2: two metals; snaps like an umbrella ----------------
def strip(p, x0, x1, yc, bend, sep=0.0, slide=0.0, hot=0.0):
    n = 30
    top, bot = [], []
    for i in range(n + 1):
        u = -1 + 2 * i / n
        y = yc - bend * (1 - u * u)
        top.append((lerp(x0, x1, (u + 1) / 2) - slide, y - 18 - sep))
        bot.append((lerp(x0, x1, (u + 1) / 2) + slide, y + 18 + sep))
    with p.flat():
        p.line(top, mix(COPPER, (255, 166, 96), hot), 36)
        p.line(bot, STEEL, 36)

def umbrella(p, cx, cy, R, inv, t):
    D = lerp(80, -70, inv)
    curve = [(cx + u * R, cy - D * (1 - u * u) - 24 * inv * u * u) for u in [-1 + 2 * i / 24 for i in range(25)]]
    apex = (cx, cy - D)
    with p.flat():
        p.line([apex, (cx, cy + 190)], (150, 120, 90), 10)
        p.arc([cx - 2, cy + 160, cx + 58, cy + 220], 0, 180, (150, 120, 90), 10)
        rim = [curve[-1]] + [(cx + R - j * 2 * R / 6 - R / 6, cy + (12 if inv < 0.5 else -30 * inv) + 4) for j in range(6)] + [curve[0]]
        p.poly(curve + rim[::-1][1:-1], RED)
        for j in (0, 6, 12, 18, 24):
            p.line([apex, curve[j]], (200, 60, 70), 4)

@V.scene(2, 3)
def bimetal(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    k0 = prog(t, a2 - 0.3, a2 + 0.1)
    join = eio(prog(t, a2 + 0.4, a2 + 2.0))
    heat = prog(t, a2 + 2.4, a2 + 2.9)
    bend = 26 * eio(prog(t, a2 + 2.7, a2 + 4.8)) + 40 * eio(prog(t, a3 - 0.1, a3 + 1.6))
    yc = 680
    if k0 > 0:
        strip(p, 170, 910, yc, bend, sep=80 * (1 - join), slide=110 * (1 - join), hot=heat * (1 - prog(t, a3 + 1.6, a3 + 2.2)))
    kb = bump(t, a2 + 0.2, a2 + 0.5, a2 + 2.0, a2 + 2.3)
    pill(p, 300, yc - 120 + 50 * join, "METAL 1", kb, bg=COPPER, size=30)
    pill(p, 780, yc + 120 - 50 * join, "METAL 2", kb, bg=STEEL, size=30)
    pill(p, 540, yc + 110, "BONDED", bump(t, a2 + 1.9, a2 + 2.2, a2 + 4.0, a2 + 4.3), bg=YEL, size=34)
    # heat from below
    if heat > 0:
        hv = heat * (1 - prog(t, a3 + 1.4, a3 + 2.0))
        with p.flat():
            for j in range(9):
                u = (t * 0.7 + j * 0.31) % 1.0
                x = 210 + j * 80 + 10 * math.sin(t * 3 + j)
                y = lerp(860, yc + 40, u)
                p.circle(x, y, lerp(12, 26, u), fill=mix(BG2, STEAM, 0.5 * hv * math.sin(math.pi * u)))
    # grow arrows on the copper layer
    kg = bump(t, a2 + 3.3, a2 + 3.6, a3 + 1.4, a3 + 1.7)
    if kg > 0:
        g = 18 * math.sin(t * 6)
        ya = yc - bend - 64
        with p.flat():
            p.arrow((520, ya), (330 - g, ya + 20), mix(BG2, COPPER, kg), 10, 30)
            p.arrow((560, ya), (750 + g, ya + 20), mix(BG2, COPPER, kg), 10, 30)
        pill(p, 540, ya - 52, "GROWS MORE", kg, bg=COPPER, size=32)
    # "slowly bend?" no
    ks = bump(t, a3 - 0.1, a3 + 0.2, a3 + 1.7, a3 + 2.0)
    pill(p, 540, yc + 110, "SLOWLY BENDS?", ks, bg=WHITE, size=34)
    cross(p, 540, yc - 30, 70, bump(t, a3 + 1.0, a3 + 1.15, a3 + 1.7, a3 + 2.0), shake_t=t - a3 - 1.0)
    # the disc snaps
    kd = prog(t, a3 + 1.4, a3 + 1.8)
    if kd > 0:
        sn = eback(prog(t, a3 + 2.15, a3 + 2.3))
        tremble = 3 * math.sin(t * 50) * prog(t, a3 + 1.7, a3 + 2.1) * (1 - sn)
        disc_arc(p, 300 + tremble, 980, 180 * eback(kd), lerp(-46, 46, sn), hot=prog(t, a3 + 1.5, a3 + 2.1), w=22)
        if sn > 0.05:
            with p.flat():
                for j in range(6):
                    a = math.pi + j * math.pi / 5
                    k = bump(t, a3 + 2.15, a3 + 2.25, a3 + 2.7, a3 + 3.0)
                    p.line([(300 + 210 * math.cos(a), 960 + 120 * math.sin(a)), (300 + 250 * math.cos(a), 960 + 150 * math.sin(a))], mix(BG2, YEL, k), 7)
        pill(p, 300, 1100, "SNAPS INSIDE OUT", prog(t, a3 + 2.2, a3 + 2.5), bg=YEL, size=30)
    # umbrella in the wind
    ku = prog(t, a3 + 3.2, a3 + 3.6)
    if ku > 0:
        inv = eback(prog(t, a3 + 4.0, a3 + 4.2))
        with p.flat():
            for j in range(5):
                u = (t * 1.3 + j / 5) % 1.0
                x = 640 + j * 60
                y = lerp(1140, 820, u)
                p.line([(x - 30, y + 40), (x, y)], mix(BG2, WHITE, 0.6 * ku * math.sin(math.pi * u)), 5)
        umbrella(p, 790, 930 + 30 * (1 - eback(ku)), 150 * eback(ku), inv, t)
    if top_free(t):
        pill(p, 540, TOP, "TWO METALS, BONDED", bump(t, FOLLOW[1], FOLLOW[1] + 0.25, a2 + 2.4, a2 + 2.6), bg=WHITE, size=42)
        pill(p, 540, TOP, "HEAT: ONE GROWS MORE", bump(t, a2 + 2.6, a2 + 2.85, a3 - 0.2, a3), bg=COPPER, size=42)
        pill(p, 540, TOP, "NOT A SLOW BEND...", bump(t, a3, a3 + 0.25, a3 + 1.9, a3 + 2.1), bg=WHITE, size=42)
        pill(p, 540, TOP, "...A SNAP", prog(t, a3 + 2.15, a3 + 2.35), bg=YEL, size=46)
    early_asks(p, t)

# ---------------- scene 3: snap, lever, switch, power cut ----------------
LPIV = (520, 760)
RPIV = (790, 800)
WIRE_A = [(110, 520), (790, 520), (790, 800)]
def rocker_pts(sw):
    ang = math.radians(lerp(21.8, -21.8, sw))
    left = (RPIV[0] - 75 * math.cos(ang), RPIV[1] - 75 * math.sin(ang))
    right = (RPIV[0] + 90 * math.cos(ang), RPIV[1] + 90 * math.sin(ang))
    return left, right

@V.scene(4)
def mechanism(p, t, L):
    a, e = L(4)
    k0 = prog(t, a - 0.3, a + 0.1)
    sn = eback(prog(t, a + 0.3, a + 0.45))
    lift = 46 * eio(prog(t, a + 0.6, a + 1.5))
    sw = eback(prog(t, a + 1.7, a + 1.85))
    power = 1 - prog(t, a + 1.75, a + 1.8)
    glow = 1 - prog(t, a + 1.9, a + 3.4)
    with p.flat():
        # wires
        p.line(WIRE_A, (150, 110, 60), 12)
        p.line([(885, 868), (885, 1074), (880, 1078)], (150, 110, 60), 12)
        # fixed contact
        p.rr([862, 846, 908, 870], 6, fill=BRASS)
        # element (zigzag)
        zz = [(885 - j * 36.5, 1080 + (22 if j % 2 else -22) * (0 < j < 10)) for j in range(11)]
        if glow > 0.05:
            p.line(zz, mix(BG2, HOT, 0.35 * glow), 26)
        p.line(zz, mix((150, 154, 164), HOT, glow), 10)
        # current
        if power > 0.5:
            flow_dots(p, WIRE_A + [(880, 836), (885, 870), (885, 1074)] + zz, t - a, speed=0.5, n=12, r=9, fill=YEL)
        # disc and rod
        h = lerp(-26, 26, sn)
        disc_arc(p, 330, 1020, 130, h, hot=1 - prog(t, a + 2.0, a + 4.0), w=18)
        apex = 1020 - h - 9
        ly = 760 - lift
        p.rect([322, ly + 8, 338, apex], fill=(205, 210, 220))
        # lever on its pivot
        p.poly([(LPIV[0] - 26, LPIV[1] + 52), (LPIV[0] + 26, LPIV[1] + 52), (LPIV[0], LPIV[1] + 8)], (120, 128, 144))
        ang = math.atan2(lift, LPIV[0] - 330)
        lend = (LPIV[0] - 200 * math.cos(ang), LPIV[1] - 200 * math.sin(ang))
        rend = (LPIV[0] + 180 * math.cos(ang), LPIV[1] + 180 * math.sin(ang))
        p.line([lend, rend], YEL if bump(t, a + 0.5, a + 0.7, a + 1.6, a + 1.9) > 0.5 else (226, 230, 236), 18)
        p.circle(LPIV[0], LPIV[1], 10, fill=(120, 128, 144))
        # rocker switch
        lft, rgt = rocker_pts(sw)
        p.line([lft, rgt], (236, 238, 242), 22)
        p.rr([rgt[0] - 24, rgt[1] - 14, rgt[0] + 24, rgt[1] + 14], 8, fill=BRASS)
        p.circle(RPIV[0], RPIV[1], 12, fill=(120, 124, 134))
        # spark when the contacts part
        ks = bump(t, a + 1.76, a + 1.8, a + 1.9, a + 2.05)
        if ks > 0:
            sparkle(p, 885, 845, 30 * ks, fill=(255, 240, 180))
    if t > a + 1.8:
        click_burst(p, 885, 650, t, a + 1.8, size=52)
    pill(p, 330, 1125, "DISC SNAPS", bump(t, a + 0.3, a + 0.6, 99, 100), bg=YEL, size=30)
    pill(p, 520, 880, "LEVER", bump(t, a + 0.6, a + 0.9, 99, 100), bg=WHITE, size=30)
    pill(p, 770, 905, "SWITCH", bump(t, a + 1.6, a + 1.9, 99, 100), bg=YEL, size=28)
    pill(p, 300, 470, "POWER IN", k0 * (1 - prog(t, a + 1.8, a + 2.1)), bg=WHITE, size=28)
    pill(p, 300, 470, "POWER OFF", prog(t, a + 2.9, a + 3.2), bg=RED, fg=WHITE, size=28)
    pill(p, 680, 1000, "ELEMENT COOLS", prog(t, a + 3.0, a + 3.3), bg=BLUE, size=28)
    pill(p, 540, TOP, "THE SNAP PUSHES A LEVER", bump(t, a - 0.2, a + 0.1, a + 1.5, a + 1.7), bg=WHITE, size=42)
    pill(p, 540, TOP, "THE SWITCH FLICKS UP", bump(t, a + 1.7, a + 1.95, a + 2.8, a + 3.0), bg=YEL, size=42)
    pill(p, 540, TOP, "POWER CUT", prog(t, a + 3.0, a + 3.25), bg=RED, fg=WHITE, size=46)

# ---------------- scene 4: why steam? the mountain ----------------
PEAK = (780, 640)
def mountain(p, k):
    if k <= 0: return
    s = eback(clamp(k))
    py = 1110 - (1110 - PEAK[1]) * s
    with p.flat():
        p.poly([(520, 1110), (PEAK[0], py), (1000, 1110)], (70, 92, 124))
        p.poly([(660, 1110), (PEAK[0], py), (1000, 1110)], (56, 74, 102))
        sy = py + 110 * s
        p.poly([(PEAK[0] - 58 * s, sy), (PEAK[0], py), (PEAK[0] + 48 * s, sy), (PEAK[0] + 14 * s, sy - 18 * s), (PEAK[0] - 16 * s, sy + 6 * s)], WHITE)

@V.scene(5, 6)
def altitude(p, t, L):
    a5, e5 = L(5); a6, e6 = L(6)
    k0 = prog(t, a5 - 0.3, a5 + 0.1)
    # sea level
    with p.flat():
        p.rr([120, 1040, 470, 1070], 10, fill=(150, 120, 90))
        for j in range(3):
            pts = [(x, 1088 + j * 18 + 6 * math.sin(x / 30 + t * 3 + j)) for x in range(60, 521, 10)]
            p.line(pts, mix(BG2, BLUE, 0.8 - j * 0.2), 8)
    off_sea = eo(prog(t, a6 + 3.95, a6 + 4.05))
    off_mtn = eo(prog(t, a6 + 1.95, a6 + 2.05))
    kettle_icon(p, 290, 900, 0.75, t, power=1 - off_sea, steam=k0 * (1 - 0.7 * off_sea), seed=1)
    pill(p, 290, 1120, "SEA LEVEL", prog(t, a5 + 0.9, a5 + 1.2), bg=WHITE, size=28)
    k100 = prog(t, a5 + 1.3, a5 + 1.6)
    if k100 > 0:
        p.text((290, 690), "100°C", f2("anton", int(84 * eback(k100)) + 1), YEL)
    # mountain
    km = prog(t, a5 + 4.0, a5 + 4.6)
    mountain(p, km)
    if km > 0.6:
        kettle_icon(p, PEAK[0], PEAK[1] - 70, 0.45, t, power=1 - off_mtn, steam=prog(t, a5 + 4.6, a5 + 5.0) * (1 - 0.7 * off_mtn), seed=2)
    kc = prog(t, a5 + 5.0, a5 + 5.3)
    if kc > 0:
        pill(p, 922, 640, "BOILS", kc, bg=BLUE, size=28)
        p.text((918, 708), "<100°C", f2("anton", int(52 * eback(kc)) + 1), BLUE)
    # a switch waiting for 100
    kw = bump(t, a5 + 6.1, a5 + 6.4, a6 - 0.3, a6)
    if kw > 0:
        pill(p, 560, 800, "100°C SWITCH", kw, bg=WHITE, size=26)
        with p.flat():
            for j in range(3):
                u = max(0.0, math.sin(t * 6 - j * 0.8))
                p.circle(530 + j * 30, 860 - 8 * u, 9, fill=mix(BG2, WHITE, kw))
    cross(p, 560, 870, 50, bump(t, a5 + 8.1, a5 + 8.25, a6 - 0.3, a6), shake_t=t - a5 - 8.1)
    pill(p, 560, 940, "NEVER CLICKS", bump(t, a5 + 8.2, a5 + 8.5, a6 - 0.3, a6), bg=RED, fg=WHITE, size=28)
    # steam does it: both click
    if t > a6:
        click_burst(p, PEAK[0] + 100, PEAK[1] - 150, t, a6 + 2.0, size=40)
        click_burst(p, 420, 780, t, a6 + 4.0, size=46)
    tick(p, 560, 640, 40, prog(t, a6 + 2.1, a6 + 2.4))
    pill(p, 560, 700, "STEAM: BOILING", prog(t, a6 + 2.2, a6 + 2.5), bg=GREEN, size=28)
    tick(p, 160, 760, 40, prog(t, a6 + 4.1, a6 + 4.4))
    pill(p, 540, TOP, "WHY STEAM?", bump(t, a5 - 0.2, a5 + 0.1, a5 + 0.9, a5 + 1.1), bg=YEL, size=46)
    pill(p, 540, TOP, "WATER DOESN'T ALWAYS BOIL AT 100°C", bump(t, a5 + 1.1, a5 + 1.35, a5 + 4.0, a5 + 4.2), bg=WHITE, size=34)
    pill(p, 540, TOP, "UP A MOUNTAIN IT BOILS COOLER", bump(t, a5 + 4.2, a5 + 4.45, a6 - 0.2, a6), bg=BLUE, size=36)
    pill(p, 540, TOP, "STEAM ONLY COMES AT THE BOIL", bump(t, a6, a6 + 0.25, a6 + 3.8, a6 + 4.0), bg=WHITE, size=36)
    pill(p, 540, TOP, "WHATEVER THE TEMPERATURE", prog(t, a6 + 4.0, a6 + 4.25), bg=GREEN, size=38)

# ---------------- scene 5: lid open, steam escapes ----------------
@V.scene(7)
def lid_open(p, t, L):
    a, e = L(7)
    lid = eo(prog(t, a + 0.2, a + 0.55))
    kettle_cut(p, t, power=1.0, sw=0.0, boil=1.0, front=0.0, phase=t * 0.8, snap=0.0, lid=lid, escape=prog(t, a + 0.5, a + 0.6),
               tube_hl=bump(t, a + 2.6, a + 2.9, 99, 100))
    kx = bump(t, a + 2.7, a + 2.85, 99, 100)
    cross(p, 848, 800, 52, kx, shake_t=t - a - 2.7)
    pill(p, 735, 860, "NO", bump(t, a + 2.8, a + 3.1, 99, 100), bg=RED, fg=WHITE, size=28)
    pill(p, 735, 906, "STEAM", bump(t, a + 2.9, a + 3.2, 99, 100), bg=RED, fg=WHITE, size=28)
    # steam escaping arrows
    ke = prog(t, a + 3.9, a + 4.2)
    if ke > 0:
        with p.flat():
            for dx in (-80, 0, 80):
                u = (t * 0.8 + dx / 300) % 1.0
                p.arrow((395 + dx, 545 - 30 * u), (395 + dx * 1.3, 475 - 30 * u), mix(BG2, WHITE, ke * 0.9), 8, 24)
    pill(p, 905, 900, "STILL ON", bump(t, a + 2.0, a + 2.3, 99, 100), bg=ORANGE, size=26)
    pill(p, 540, TOP, "LID OPEN?", bump(t, a - 0.2, a + 0.1, a + 2.0, a + 2.2), bg=WHITE, size=46)
    pill(p, 540, TOP, "IT KEEPS BOILING", bump(t, a + 2.2, a + 2.45, a + 3.8, a + 4.0), bg=ORANGE, size=44)
    pill(p, 540, TOP, "THE STEAM ESCAPES", prog(t, a + 4.0, a + 4.25), bg=RED, fg=WHITE, size=44)

# ---------------- scene 6: snaps back; John Taylor; over a billion ----------------
@V.scene(8, 9)
def reset_and_billion(p, t, L):
    a8, e8 = L(8); a9, e9 = L(9)
    k0 = prog(t, a8 - 0.3, a8 + 0.1)
    out = 1 - prog(t, a9 - 0.2, a9 + 0.3)
    if out > 0:
        cool = eio(prog(t, a8 + 0.1, a8 + 1.3))
        sn = eback(prog(t, a8 + 1.5, a8 + 1.65))
        disc_arc(p, 540, 640, 260 * out, lerp(60, -60, sn) * out, hot=1 - cool, cool=cool * (1 - sn), w=30 * out + 1)
        thermometer(p, 930, 470, 760, lerp(0.95, 0.3, cool), k0 * out, col=mix(RED, BLUE, cool))
        if sn > 0.05:
            with p.flat():
                kk = bump(t, a8 + 1.5, a8 + 1.6, a8 + 2.1, a8 + 2.4)
                for j in range(6):
                    a = j * math.pi / 5
                    p.line([(540 + 300 * math.cos(a), 640 - 150 * math.sin(a) - 20), (540 + 340 * math.cos(a), 640 - 175 * math.sin(a) - 20)], mix(BG2, YEL, kk), 7)
        tick(p, 540, 790, 44, prog(t, a8 + 1.8, a8 + 2.1) * out)
        mug(p, 540, 960, (130, 80, 40), t, k=prog(t, a8 + 2.4, a8 + 2.8) * out)
        pill(p, 540, TOP, "AS IT COOLS...", bump(t, a8 - 0.2, a8 + 0.1, a8 + 1.4, a8 + 1.6), bg=BLUE, size=44)
        pill(p, 540, TOP, "IT SNAPS BACK", bump(t, a8 + 1.6, a8 + 1.85, a9 - 0.2, a9), bg=YEL, size=44)
    # blueprint
    kp = prog(t, a9 - 0.1, a9 + 0.4)
    if kp > 0:
        s = eback(kp)
        x0, y0, x1, y1 = 540 - 420 * s, 640 - 200 * s, 540 + 420 * s, 640 + 200 * s
        with p.flat():
            p.rr([x0, y0, x1, y1], 24, fill=(30, 72, 140))
            if kp > 0.9:
                for gx in range(150, 940, 60):
                    p.line([(gx, 446), (gx, 834)], (52, 98, 170), 2)
                for gy in range(470, 834, 60):
                    p.line([(126, gy), (954, gy)], (52, 98, 170), 2)
        kg = prog(t, a9 + 4.6, a9 + 4.9)
        if kp > 0.9:
            dk = 1 - kg
            if dk > 0:
                with p.flat():
                    # line drawing of the switch: disc, rod, lever, rocker
                    draw = prog(t, a9 + 0.3, a9 + 2.5)
                    c = mix((30, 72, 140), WHITE, dk)
                    pts = []
                    for i in range(25):
                        u = -1 + 2 * i / 24
                        pts.append((330 + u * 120, 720 - 24 * (1 - u * u)))
                    p.line(pts[:max(2, int(25 * clamp(draw * 3)))], c, 5)
                    if draw > 0.33:
                        p.line([(330, 696), (330, lerp(696, 560, clamp(draw * 3 - 1)))], c, 5)
                    if draw > 0.66:
                        q = clamp(draw * 3 - 2)
                        p.line([(250, 560), (lerp(250, 700, q), 560)], c, 5)
                        p.poly([(470, 600), (510, 600), (490, 566)], c)
                    if draw >= 1:
                        p.line([(700, 520), (840, 600)], c, 5)
                        p.circle(770, 560, 10, fill=c)
                        p.text((770, 690), "STEAM SWITCH", f2("dm", 30), c)
            # over a billion: kettles fill the blueprint
            if kg > 0:
                for j in range(60):
                    col, row = j % 12, j // 12
                    kk = prog(t, a9 + 4.6 + j * 0.022, a9 + 4.9 + j * 0.022)
                    if kk > 0:
                        kettle_icon(p, 182 + col * 65, 490 + row * 76, 0.17 * eback(kk), t, power=1.0)
    pill(p, 540, 905, "ENGLISH INVENTOR", bump(t, a9 + 2.9, a9 + 3.2, a9 + 4.5, a9 + 4.7), bg=WHITE, size=32)
    pill(p, 540, 975, "JOHN TAYLOR", bump(t, a9 + 3.6, a9 + 3.9, a9 + 4.5, a9 + 4.7), bg=YEL, size=40)
    if t > a9 + 5.1:
        pill(p, 540, 895, "WELL OVER", prog(t, a9 + 5.1, a9 + 5.4), bg=WHITE, size=30)
        big_number(p, t, a9 + 5.2, 1000000000, cy=990, size=112, start=0, dur=1.3, fmt="{:,}")
        k = prog(t, a9 + 6.0, a9 + 6.3)
        if k > 0:
            p.text((540, 1085), "SWITCHES MADE", f2("dm", 34), mix(BG2, MUTED, k))
    pill(p, 540, TOP, "MANY KETTLE SWITCHES...", bump(t, a9 - 0.2, a9 + 0.1, a9 + 1.3, a9 + 1.5), bg=WHITE, size=42)
    pill(p, 540, TOP, "...COME FROM ONE INVENTOR", bump(t, a9 + 1.5, a9 + 1.75, a9 + 4.9, a9 + 5.1), bg=YEL, size=40)
    pill(p, 540, TOP, "OVER A BILLION MADE", prog(t, a9 + 5.1, a9 + 5.35), bg=YEL, size=44)

# ---------------- scene 7: tea or coffee?; follow ----------------
@V.scene(10, 11)
def outro(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    k0 = prog(t, a10 - 0.3, a10 + 0.1)
    kettle_icon(p, 540, 600, 0.75 * eback(k0) + 0.01, t, power=1.0, steam=k0)
    mug(p, 290, 900, (150, 96, 52), t, k=prog(t, a10 + 0.1, a10 + 0.4))
    mug(p, 790, 900, (60, 38, 24), t, k=prog(t, a10 + 0.6, a10 + 0.9))
    pill(p, 290, 1060, "TEA", prog(t, a10 + 0.2, a10 + 0.5), bg=WHITE, size=40)
    pill(p, 790, 1060, "COFFEE", prog(t, a10 + 0.7, a10 + 1.0), bg=WHITE, size=40)
    q = prog(t, a10 + 1.2, a10 + 1.5)
    if q > 0:
        p.text((540, 900), "?", f2("anton", int(150 * eback(q)) + 1), YEL)
    comment_bubble(p, 540, 1065, prog(t, a10 + 2.9, a10 + 3.2), t, sc0=0.42)
    pill(p, 540, TOP, "TEA OR COFFEE? TELL ME BELOW", bump(t, a10 - 0.2, a10 + 0.05, a11 - 0.15, a11 + 0.05), bg=YEL, size=38)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a11 + 0.05)

@V.sounds
def cues(L):
    s = lambda i, x: L(i)[0] + x
    out = [(0.05, "pop"), (2.0, "pop"), (2.05, "thud"), (3.15, "pop"), (ASK[0], "pop"), (FOLLOW[0], "pop"),
           (5.2, "pop"), (6.6, "pop"), (8.55, "pop"), (9.3, "pop"), (9.42, "thud")]
    out += [(s(2, 0.4), "whoosh"), (s(2, 1.9), "thud"), (s(2, 2.4), "whoosh"), (s(2, 3.3), "pop")]
    out += [(s(3, 1.0), "thud"), (s(3, 2.15), "pop"), (s(3, 2.18), "thud"), (s(3, 3.3), "whoosh"), (s(3, 4.0), "boing")]
    out += [(s(4, 0.3), "pop"), (s(4, 0.6), "pop"), (s(4, 1.76), "thud"), (s(4, 1.8), "pop"), (s(4, 3.0), "ding")]
    out += [(s(5, 0.0), "pop"), (s(5, 1.3), "pop"), (s(5, 4.0), "whoosh"), (s(5, 5.0), "pop"), (s(5, 6.1), "pop"), (s(5, 8.1), "thud")]
    out += [(s(6, 2.0), "pop"), (s(6, 2.05), "thud"), (s(6, 2.1), "ding"), (s(6, 4.0), "pop"), (s(6, 4.05), "thud"), (s(6, 4.1), "ding")]
    out += [(s(7, 0.2), "pop"), (s(7, 2.7), "thud"), (s(7, 3.9), "whoosh")]
    out += [(s(8, 1.5), "pop"), (s(8, 1.55), "thud"), (s(8, 1.8), "ding"), (s(8, 2.4), "pop")]
    out += [(s(9, 0.0), "whoosh"), (s(9, 2.9), "pop"), (s(9, 3.6), "pop"), (s(9, 4.6), "pop"), (s(9, 5.0), "pop"), (s(9, 5.2), "cash")]
    out += [(s(10, 0.1), "pop"), (s(10, 0.6), "pop"), (s(10, 2.9), "pop"), (s(11, 0.1), "pop")]
    return out

if __name__ == "__main__":
    V.main()
