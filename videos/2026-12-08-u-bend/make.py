"""Episode 27 (long): Why is there a U-bend under your sink? Posts 16:00 on 8 Dec 2026.
    python3 -I videos/2026-12-08-u-bend/make.py tts | stills ... | render videos/2026-12-08-u-bend.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "u-bend", episode=27, title="Why is there a *U-bend* under your *sink*?",
    lines=[
        "Under your sink, there's a plug made of water.",
        "That bend in the pipe always holds a little water, and it stops the stink of the sewer coming up the plughole.",
        "With a straight pipe, smelly sewer gas would float right up and into your home.",
        "But gas can't get through water. So the bend keeps a small pool that seals the pipe, like a door that's always shut.",
        "When you drain the sink, water rushes through the bend. When it stops, some stays behind, and the door shuts again by itself.",
        "Building rules even set how deep it must be. For a sink, at least five centimetres.",
        "That pipe sticking up from many roofs matters too. It lets air into the drains, so rushing water can't suck the bend dry.",
        "And if a sink you never use starts to smell, its water has probably dried up. Run the tap, and the seal is back.",
        "Back in seventeen seventy-five, a watchmaker, Alexander Cumming, patented a flushing toilet with an S-shaped bend that held water.",
        "It's also why a ring dropped down the plughole often ends up waiting in the bend.",
        "What's the strangest thing you've ever lost down a sink? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Under your sink, there's a *plug* made of *water*.",
        "That *bend* in the pipe always holds a little *water*, and it stops the *stink* of the sewer coming up the plughole.",
        "With a *straight* pipe, smelly *sewer gas* would float right up and into your *home*.",
        "But gas can't get through *water*. So the bend keeps a small pool that *seals* the pipe, like a *door* that's always shut.",
        "When you drain the sink, water *rushes* through the bend. When it stops, some *stays behind*, and the door shuts again *by itself*.",
        "Building rules even set how *deep* it must be. For a sink, at least *5 cm*.",
        "That pipe sticking up from many *roofs* matters too. It lets *air* into the drains, so rushing water can't *suck* the bend dry.",
        "And if a sink you never use starts to *smell*, its water has probably *dried up*. Run the *tap*, and the seal is back.",
        "Back in *1775*, a watchmaker, Alexander *Cumming*, patented a flushing toilet with an *S-shaped* bend that held water.",
        "It's also why a *ring* dropped down the plughole often ends up *waiting* in the bend.",
        "What's the *strangest* thing you've ever lost down a sink? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)


from PIL import ImageDraw as _ID
from studio.kit import _phrase_spans, _phrases

# ---------------- palette ----------------
PIPE, PIPE_D, PIPE_IN = (228, 232, 238), (140, 150, 166), (22, 30, 46)
WATER, WATER_HI, WATER_OLD = (64, 156, 255), (170, 214, 255), (60, 118, 184)
GAS, GAS_D = (152, 198, 86), (104, 146, 58)
WOOD, WOOD_D, WOOD_L = (190, 140, 92), (138, 96, 58), (214, 170, 120)
STEEL, STEEL_D = (186, 196, 210), (128, 140, 158)
CUP_IN = (16, 24, 40)
CERAMIC = (238, 240, 244)
PAPER, INKB = (238, 224, 190), (104, 70, 40)
TOP = 372

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

_PC = {}
def P(i, k=0):
    """Start time of phrase k (split at punctuation) of line i."""
    key = (i, k)
    if key not in _PC:
        li = V.timing["lines"][i]
        spans, _, _ = _phrase_spans(li, _phrases(V.display[i].split()))
        _PC[key] = li["start"] + spans[min(k, len(spans) - 1)][0]
    return _PC[key]

# ---------------- pipes and water ----------------
def u_path(L, R, top_y, yc, arm_y, arm_x1, n=30):
    cx, Rx = L + R, L + 2 * R
    pts = [(L, top_y), (L, yc)]
    for i in range(1, n):
        a = math.pi - math.pi * i / n
        pts.append((cx + R * math.cos(a), yc + R * math.sin(a)))
    pts += [(Rx, yc), (Rx, arm_y), (arm_x1, arm_y)]
    return pts

def pipe(p, path, inner, wall, col=PIPE, edge=PIPE_D, inside=PIPE_IN):
    with p.flat():
        p.line(path, edge, inner + 2 * wall + 6)
        p.line(path, col, inner + 2 * wall)
        p.line(path, inside, inner)

def fill_pipe(p, path, inner, level, colour, box, upto=None):
    """Fill the inside of a pipe path with water below y=level (clipped to box)."""
    x0, y0, x1, y1 = box
    w, h = int((x1 - x0) * S), int((y1 - y0) * S)
    m = Image.new("L", (w, h), 0)
    d = _ID.Draw(m)
    d.line([((x - x0) * S, (y - y0) * S) for x, y in path], fill=255, width=int(inner * S), joint="curve")
    cut = int((level - y0) * S)
    if cut > 0: d.rectangle([0, 0, w, cut], fill=0)
    if upto is not None:
        d.rectangle([0, int((upto - y0) * S), w, h], fill=0)
    p.img.paste(tuple(colour) + (255,), (int(x0 * S), int(y0 * S), int(x0 * S) + w, int(y0 * S) + h), m)

def surface(p, xs, level, inner, t, col=WATER_HI, amp=3.0):
    for j, x in enumerate(xs):
        dy = amp * math.sin(t * 5 + j * 2.1)
        p.line([(x - inner / 2 + 4, level + dy), (x + inner / 2 - 4, level - dy)], col, 6)

def puff(p, x, y, r, col=GAS, edge=GAS_D):
    if r <= 1: return
    with p.flat():
        for dx, dy, k in ((-0.55, 0.1, 0.72), (0.5, 0.05, 0.78), (0.0, -0.35, 0.86)):
            p.circle(x + dx * r, y + dy * r, r * k + 3, fill=edge)
        for dx, dy, k in ((-0.55, 0.1, 0.72), (0.5, 0.05, 0.78), (0.0, -0.35, 0.86)):
            p.circle(x + dx * r, y + dy * r, r * k, fill=col)

def stink(p, x, y, t, k, h=110, col=GAS):
    if k <= 0: return
    for j, dx in enumerate((-40, 0, 40)):
        pts = []
        for i in range(12):
            u = i / 11
            pts.append((x + dx + 12 * math.sin(u * 7 + t * 5 + j), y - u * h * k))
        p.line(pts, col, 7)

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
QTEXT = "WHAT HAVE YOU LOST DOWN A SINK?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.36)
        pill(p, 592, TOP, QTEXT, kq, bg=WHITE, size=33)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: the cupboard opens on a plug of water ----------------
C_L, C_R, C_TOP, C_YC, C_ARM, C_X1, C_IN, C_W = 480, 105, 585, 870, 790, 905, 64, 14
C_LEVEL = C_ARM + C_IN / 2
C_PATH = u_path(C_L, C_R, C_TOP, C_YC, C_ARM, C_X1)

def door(p, hinge_x, closed_w, k, side):
    w = lerp(closed_w, 26, k)
    sk = 46 * k
    x_free = hinge_x + side * w
    pts = [(hinge_x, 480), (x_free, 480 - sk), (x_free, 1140 + sk), (hinge_x, 1140)]
    col = mix(WOOD, WOOD_D, 0.55 * k)
    with p.flat():
        p.poly(pts, col)
        p.line(pts + [pts[0]], WOOD_D, 5)
        if w > 120:
            ins = 34 * (w / closed_w)
            q = [(hinge_x + side * ins, 520), (x_free - side * ins, 520 - sk * 0.8), (x_free - side * ins, 1100 + sk * 0.8), (hinge_x + side * ins, 1100)]
            p.line(q + [q[0]], WOOD_L, 4)
            p.circle(x_free - side * 40 * (w / closed_w), 800, 13, fill=STEEL)

@V.scene(0, 1)
def cupboard(p, t, L):
    a1, _ = L(1)
    with p.flat():
        p.rect([100, 480, 980, 1140], fill=CUP_IN)
        for y in (640, 820, 1000):
            p.line([(110, y), (970, y)], (24, 34, 54), 3)
        p.rr([300, 452, 660, 596], 52, fill=STEEL)
        p.rr([318, 452, 642, 572], 42, fill=(160, 172, 188))
        p.rect([70, 428, 1010, 482], fill=(212, 206, 194))
        p.rect([70, 476, 1010, 486], fill=(170, 164, 152))
        # wall flange where the pipe leaves for the sewer
        p.circle(C_X1 + 4, C_ARM, 54, fill=STEEL_D)
        p.circle(C_X1 + 4, C_ARM, 42, fill=(40, 48, 64))
    pipe(p, C_PATH, C_IN, C_W)
    with p.flat():
        p.circle(C_X1 + 4, C_ARM, 30, fill=(10, 14, 24))
    fill_pipe(p, C_PATH, C_IN, C_LEVEL, WATER, (380, 560, 960, 1010))
    surface(p, (C_L, C_L + 2 * C_R), C_LEVEL, C_IN, t)
    # glow ring round the water once the hook says "water"
    g = prog(t, 0.7, 1.0)
    if g > 0:
        u = (t * 0.9) % 1.0
        r = lerp(150, 210, u)
        p.arc([C_L + C_R - r, C_YC - r + 30, C_L + C_R + r, C_YC + r + 30], 20, 160, mix(CUP_IN, YEL, g * (1 - u)), 8)
    p.text((C_X1 - 30, 880), "TO SEWER", f2("dm", 28), MUTED)
    # sewer gas creeping along the pipe and stopping at the water
    gs = P(1, 1) - 1.2
    if t > gs:
        for j in range(4):
            tt = t - gs - j * 0.45
            if tt < 0: continue
            x = max(C_L + 2 * C_R + 6 + j * 44, C_X1 - 10 - tt * 170)
            jig = math.sin(t * 6 + j * 1.7) * 4
            puff(p, x + jig, C_ARM - 2 + math.cos(t * 5 + j) * 3, 22 * eback(clamp(tt / 0.3)))
    pill(p, 830, 690, "SEWER GAS", prog(t, P(1, 1) + 0.4, P(1, 1) + 0.7), bg=GAS, fg=INK, size=34)
    k_bl = prog(t, P(1, 1) + 1.3, P(1, 1) + 1.6)
    tick(p, 300, 700, 52, k_bl)
    pill(p, 300, 800, "BLOCKED", k_bl, bg=GREEN, size=34)
    pill(p, 585, 1080, "A PLUG MADE OF WATER", prog(t, 0.55, 0.9) * (1 - prog(t, a1 + 0.2, a1 + 0.45)), bg=YEL, size=40)
    pill(p, 585, 1080, "THE TRAP", prog(t, a1 + 0.5, a1 + 0.8), bg=WHITE, size=40)
    # cupboard doors swing open from the very first frame
    k = eio(prog(t, 0.0, 0.55))
    door(p, 100, 440, k, 1)
    door(p, 980, 440, k, -1)
    early_asks(p, t)

# ---------------- scene 2: straight pipe vs U-bend ----------------
def basin(p, cx, y, w=250, col=STEEL):
    p.rr([cx - w / 2, y - 70, cx + w / 2, y + 10], 34, fill=col)
    with p.flat():
        p.rect([cx - w / 2 - 20, y - 78, cx + w / 2 + 20, y - 62], fill=(212, 206, 194))
        p.circle(cx, y + 2, 16, fill=(30, 36, 48))

def sewer_box(p, x0, x1, y0=1045, y1=1125):
    with p.flat():
        p.rr([x0, y0, x1, y1], 18, fill=(84, 66, 48))
        for i in range(6):
            xx = x0 + 30 + i * (x1 - x0 - 60) / 5
            p.circle(xx, y0 + 40 + 6 * math.sin(i * 2.3), 9, fill=(110, 90, 66))
    p.text(((x0 + x1) / 2, y1 - 26), "SEWER", f2("dm", 26), (220, 200, 170))

R2_PATH = u_path(740, 55, 640, 880, 800, 945) + [(945, 1050)]

@V.scene(2, 3)
def compare(p, t, L):
    a2, _ = L(2); a3, _ = L(3)
    kl = eo(prog(t, a2 - 0.3, a2 + 0.2))
    kr = eo(prog(t, a3 - 0.4, a3 + 0.1))
    with p.flat():
        p.rr([70, 440, 525, 1140], 30, fill=(28, 40, 64))
        p.rr([555, 440, 1010, 1140], 30, fill=mix((20, 28, 44), (28, 40, 64), kr))
    pill(p, 297, 482, "STRAIGHT PIPE", kl, bg=WHITE, size=32)
    pill(p, 782, 482, "U-BEND", kr, bg=YEL, size=32)
    # left: straight pipe, the gas walks right up
    basin(p, 297, 640)
    pipe(p, [(297, 642), (297, 1050)], 52, 12)
    sewer_box(p, 100, 495)
    if t > a2 + 0.3:
        for j in range(7):
            u = ((t - a2 - 0.3) * 0.32 + j / 7) % 1.0
            if t - a2 - 0.3 < j / 7 / 0.32: continue
            if u < 0.62:
                x, y, r = 297 + 4 * math.sin(t * 5 + j), lerp(1040, 650, u / 0.62), 17
            else:
                v = (u - 0.62) / 0.38
                x, y, r = 297 + (j % 3 - 1) * 70 * v + 6 * math.sin(t * 3 + j), lerp(610, 566, v), lerp(17, 32, v)
            puff(p, x, y, r)
    stink(p, 180, 600, t, prog(t, a2 + 1.6, a2 + 2.2), 62)
    stink(p, 414, 600, t + 1, prog(t, a2 + 1.8, a2 + 2.4), 62)
    cross(p, 420, 820, 56, prog(t, P(2, 1) + 1.0, P(2, 1) + 1.2), shake_t=t - P(2, 1) - 1.0)
    # right: U-bend, the gas is stopped at the water
    basin(p, 740, 640)
    pipe(p, R2_PATH, 52, 12)
    sewer_box(p, 590, 990)
    fill_pipe(p, R2_PATH[:-1], 52, 826, WATER, (650, 600, 1005, 1000))
    surface(p, (740, 850), 826, 52, t)
    if t > a2 + 0.3:
        for j in range(4):
            tt = t - a2 - 0.3 - j * 0.5
            if tt < 0: continue
            d = tt * 170
            if d < 240:
                x, y = 945, 1040 - d
            else:
                x, y = max(880 + j * 0 + (j % 2) * 30, 945 - (d - 240)), 800
            puff(p, x + 3 * math.sin(t * 6 + j), y, 18 * eback(clamp(tt / 0.3)))
    tick(p, 940, 575, 42, prog(t, a3 + 0.4, a3 + 0.7))
    # water seal glow
    gk = prog(t, P(3, 1) + 1.2, P(3, 1) + 1.5)
    if gk > 0:
        u = (t * 1.1) % 1.0
        p.circle(795, 900, lerp(78, 120, u), outline=mix((28, 40, 64), YEL, gk * (1 - u)), width=7)
    pill(p, 782, 1000, "WATER SEAL", gk * (1 - prog(t, P(3, 2) - 0.1, P(3, 2) + 0.1)), bg=YEL, size=32)
    pill(p, 782, 1000, "ALWAYS SHUT", prog(t, P(3, 2) + 0.1, P(3, 2) + 0.4), bg=GREEN, size=32)
    early_asks(p, t)

# ---------------- scene 3: close-up, refilling itself, and the depth rule ----------------
B_L, B_R, B_TOP, B_YC, B_ARM, B_X1, B_IN, B_W = 300, 180, 420, 800, 700, 1005, 96, 18
B_LEVEL = B_ARM + B_IN / 2
B_DIP = B_YC + B_R - B_IN / 2
B_PATH = u_path(B_L, B_R, B_TOP, B_YC, B_ARM, B_X1)
B_FLOW = B_PATH[:-2] + [(B_L + 2 * B_R, B_ARM + 24), (B_X1, B_ARM + 24)]

@V.scene(4, 5)
def closeup(p, t, L):
    a4, e4 = L(4); a5, _ = L(5)
    pour0, pour1 = P(4, 1) - 0.1, P(4, 2) + 0.15
    with p.flat():
        p.rr([150, 380, 450, 428], 20, fill=STEEL)
        p.circle(B_L, 414, 26, fill=(30, 36, 48))
    pipe(p, B_PATH, B_IN, B_W)
    flowing = pour0 < t < pour1
    fresh = prog(t, pour0 + 0.4, pour0 + 1.6)
    col = mix(WATER_OLD, WATER, fresh)
    fill_pipe(p, B_PATH, B_IN, B_LEVEL - (6 if flowing else 0), col, (180, 400, 1010, 1060))
    drain = prog(t, pour1, pour1 + 0.7)
    if t > pour0 and drain < 1:
        x0 = lerp(B_L + 2 * B_R - B_IN / 2, B_X1, drain)
        p.line([(x0, B_LEVEL - 22), (B_X1, B_LEVEL - 22)], col, lerp(44, 14, drain))
    if flowing:
        p.line([(B_L, 420), (B_L, B_LEVEL)], WATER, 46)
        flow_dots(p, B_FLOW, t, speed=1.3, n=18, r=11, fill=WATER_HI)
    wob = 6 * (1 - prog(t, pour1, pour1 + 1.4)) if t > pour1 else 2
    surface(p, (B_L, B_L + 2 * B_R), B_LEVEL, B_IN, t, amp=wob)
    pill(p, 735, 470, "WATER RUSHES", bump(t, P(4, 1), P(4, 1) + 0.3, P(4, 2) - 0.2, P(4, 2)), bg=WHITE, size=32)
    pill(p, 735, 470, "SOME STAYS BEHIND", bump(t, P(4, 3), P(4, 3) + 0.3, a5 - 0.3, a5), bg=YEL, size=34)
    k_t = prog(t, P(4, 4) + 0.6, P(4, 4) + 0.9)
    tick(p, B_L + B_R, 560, 56, k_t * (1 - prog(t, a5 - 0.3, a5)))
    pill(p, 735, 560, "SEALED AGAIN", k_t * (1 - prog(t, a5 - 0.3, a5)), bg=GREEN, size=32)
    # the depth rule
    kd = prog(t, a5 + 0.2, a5 + 1.2)
    if kd > 0:
        with p.flat():
            for y in (B_LEVEL, B_DIP):
                xe = lerp(B_L - B_IN / 2, 800, eo(kd))
                x = B_L - B_IN / 2
                while x < xe:
                    p.line([(x, y), (min(x + 26, xe), y)], YEL, 5)
                    x += 44
        rk = eo(prog(t, a5 + 0.8, a5 + 1.8))
        if rk > 0:
            y1 = lerp(B_LEVEL, B_DIP, rk)
            with p.flat():
                p.rect([742, B_LEVEL, 786, y1], fill=YEL)
                n = int((y1 - B_LEVEL) / 18.4)
                for i in range(n + 1):
                    yy = B_LEVEL + i * 18.4
                    p.line([(742, yy), (742 + (22 if i % 5 == 0 else 12), yy)], INK, 4)
    if t > P(5, 2):
        p.text((900, 805), "AT LEAST", f2("dm", 30), WHITE)
    big_number(p, t, P(5, 2), 5, cx=900, cy=868, size=104, start=0, dur=0.8, fmt="{} CM")
    if t > P(5, 2) + 0.7:
        p.text((900, 936), "(2 INCHES)", f2("dm", 28), MUTED)
    pill(p, 735, 470, "SET BY BUILDING RULES", prog(t, a5 + 0.3, a5 + 0.6), bg=WHITE, size=30)

# ---------------- scene 4: the vent on the roof ----------------
H_STACK = 780

@V.scene(6)
def house(p, t, L):
    a6, e6 = L(6)
    k = eo(prog(t, a6 - 0.3, a6 + 0.3))
    with p.flat():
        p.poly([(110, 606), (540, 404), (970, 606)], (62, 80, 112))
        p.rect([150, 600, 930, 1130], fill=(30, 44, 70))
        p.rect([150, 856, 930, 868], fill=(52, 68, 98))
        p.rect([110, 1128, 970, 1142], fill=(60, 74, 96))
        # windows
        for x in (240, 440):
            p.rr([x - 50, 660, x + 50, 760], 8, fill=(60, 86, 128))
            p.line([(x, 660), (x, 760)], (30, 44, 70), 5)
    # the stack and the vent through the roof
    vt = 392
    pipe(p, [(H_STACK, vt), (H_STACK, 1128)], 28, 8)
    glow = bump(t, a6 + 0.3, a6 + 0.6, P(6, 1) + 0.5, P(6, 1) + 1.0)
    if glow > 0:
        u = (t * 1.2) % 1.0
        p.circle(H_STACK, vt + 10, lerp(30, 70, u), outline=mix(BG1, YEL, glow * (1 - u)), width=7)
    pill(p, 900, 452, "VENT", prog(t, a6 + 0.5, a6 + 0.8), bg=YEL, size=36)
    # upstairs toilet
    with p.flat():
        p.rr([560, 740, 640, 846], 14, fill=CERAMIC)
        p.rr([600, 770, 700, 830], 30, fill=CERAMIC)
        p.rect([560, 700, 600, 760], fill=CERAMIC)
        p.line([(700, 820), (H_STACK, 820)], PIPE, 20)
    # downstairs sink with its bend
    with p.flat():
        p.rect([210, 952, 460, 968], fill=(212, 206, 194))
        p.rr([270, 930, 390, 956], 12, fill=STEEL)
    kp = u_path(330, 40, 968, 1062, 1012, H_STACK)
    pipe(p, kp, 24, 7)
    fill_pipe(p, kp, 24, 1024, WATER, (290, 960, H_STACK, 1120))
    # air in at the top
    if t > P(6, 1) - 0.2:
        ka = prog(t, P(6, 1) - 0.2, P(6, 1) + 0.2)
        for j in range(7):
            u = ((t - P(6, 1)) * 0.55 + j / 7) % 1.0
            y = lerp(vt - 10, 1110, u)
            p.circle(H_STACK, y, 8 * ka, fill=WHITE)
        pill(p, 640, 500, "AIR IN", ka, bg=WHITE, size=32)
    # rushing water from the toilet
    if t > P(6, 2) - 0.1:
        for j in range(3):
            u = (t - P(6, 2) + 0.1) * 1.1 - j * 0.9
            if u < 0 or u > 1: continue
            y = lerp(820, 1120, u * u)
            with p.flat():
                p.rr([H_STACK - 13, y - 30, H_STACK + 13, y + 30], 12, fill=WATER)
    k_ok = prog(t, P(6, 2) + 1.0, P(6, 2) + 1.3)
    tick(p, 560, 1010, 40, k_ok)
    pill(p, 600, 1085, "BEND STAYS FULL", k_ok, bg=GREEN, size=30)
    # a little sun bob for motion on the roof line
    with p.flat():
        p.circle(200, 470 + 6 * math.sin(t * 1.6), 36, fill=(255, 214, 120))

# ---------------- scene 5: the sink nobody uses ----------------
D_L, D_R, D_TOP, D_YC, D_ARM, D_X1, D_IN, D_W = 730, 80, 560, 860, 780, 1005, 60, 14
D_LEVEL = D_ARM + D_IN / 2
D_DIP = D_YC + D_R - D_IN / 2
D_PATH = u_path(D_L, D_R, D_TOP, D_YC, D_ARM, D_X1)
GAS_ROUTE = [(1000, D_ARM), (D_L + 2 * D_R, D_ARM), (D_L + 2 * D_R, D_YC)] + \
    [(D_L + D_R + D_R * math.cos(math.pi * i / 12), D_YC + D_R * math.sin(math.pi * i / 12)) for i in range(13)] + [(D_L, D_YC), (D_L, 560), (D_L, 470)]

@V.scene(7)
def dried(p, t, L):
    a7, e7 = L(7)
    tap = P(7, 2)
    ev = eio(prog(t, a7 + 0.3, P(7, 1) + 0.9))
    refill = eo(prog(t, tap + 0.5, tap + 1.4))
    level = lerp(lerp(D_LEVEL, D_DIP + 22, ev), D_LEVEL, refill)
    broken = level > D_DIP - 2
    # calendar
    with p.flat():
        p.rr([110, 450, 390, 770], 22, fill=CERAMIC)
        p.rr([110, 450, 390, 530], 22, fill=RED)
        p.rect([110, 500, 390, 530], fill=RED)
        for x in (170, 330):
            p.rr([x - 9, 430, x + 9, 476], 8, fill=STEEL_D)
    day = int(lerp(1, 42, prog(t, a7, P(7, 1) + 0.9)))
    p.text((250, 492), "DAYS UNUSED", f2("dm", 28), WHITE)
    p.text((250, 650), str(day), f2("anton", 150), INK)
    # basin and tap
    with p.flat():
        p.rr([604, 396, 640, 476], 10, fill=STEEL)
        p.rr([604, 396, 748, 420], 12, fill=STEEL)
        p.rr([716, 410, 744, 438], 6, fill=STEEL_D)
    p.rr([560, 470, 900, 570], 40, fill=CERAMIC)
    with p.flat():
        p.circle(D_L, 556, 14, fill=(30, 36, 48))
    pipe(p, D_PATH, D_IN, D_W)
    fill_pipe(p, D_PATH, D_IN, level, WATER, (650, 540, 1010, 1000))
    if level < D_YC:
        surface(p, (D_L, D_L + 2 * D_R), level, D_IN, t, amp=2)
    # evaporation wisps
    if 0.02 < ev < 0.98 and refill <= 0:
        for j, x in enumerate((D_L, D_L + 2 * D_R)):
            for i in range(2):
                u = (t * 0.8 + i * 0.5 + j * 0.25) % 1.0
                yy = level - 20 - u * 90
                if yy < (D_TOP + 10 if j == 0 else D_ARM - 10): continue
                p.line([(x - 8 + 8 * math.sin(u * 9), yy), (x + 8 * math.sin(u * 9 + 1), yy - 22)], (200, 220, 240), 4)
    # gas gets through once the water has gone
    gk = prog(t, P(7, 1) + 0.6, P(7, 1) + 0.9) * (1 - prog(t, tap + 0.9, tap + 1.3))
    if gk > 0:
        for j in range(5):
            u = ((t - P(7, 1)) * 0.28 + j / 5) % 1.0
            x, y = path_point(GAS_ROUTE, u)
            puff(p, x, y, 18 * gk)
        stink(p, D_L, 432, t, gk, 120)
    pill(p, 250, 860, "DRIED UP", gk, bg=RED, fg=WHITE, size=38)
    # the tap runs
    if tap - 0.1 < t < tap + 1.6:
        with p.flat():
            p.line([(D_L, 438), (D_L, level)], WATER, 16)
    k_ok = prog(t, tap + 1.3, tap + 1.6)
    tick(p, 250, 980, 48, k_ok)
    pill(p, 250, 1080, "SEAL'S BACK", k_ok, bg=GREEN, size=36)

# ---------------- scene 6: 1775 ----------------
S_IN = 46
S_PATH = [(430, 660), (430, 850)] + [(495 + 65 * math.cos(math.pi - math.pi * i / 16), 850 + 65 * math.sin(math.pi * i / 16)) for i in range(1, 17)] + \
    [(560, 790)] + [(625 + 65 * math.cos(math.pi - math.pi * i / 16), 790 - 65 * math.sin(math.pi * i / 16)) for i in range(1, 17)] + [(690, 980)]
S_PATH = [(x, y + 20) for x, y in S_PATH]
S_WET = S_PATH[:2 + 16 + 1 + 9]

def gear(p, cx, cy, r, ang, col, hole):
    pts = []
    for i in range(10):
        b = ang + 2 * math.pi * i / 10
        for da, rr in ((-0.2, r * 0.78), (-0.11, r), (0.11, r), (0.2, r * 0.78)):
            pts.append((cx + rr * math.cos(b + da), cy + rr * math.sin(b + da)))
    with p.flat():
        p.poly(pts, col)
        p.circle(cx, cy, r * 0.32, fill=hole)

def partial(path, k):
    segs = [(path[i], path[i + 1]) for i in range(len(path) - 1)]
    lens = [math.dist(a, b) for a, b in segs]
    d = k * sum(lens)
    out = [path[0]]
    for (a, b), l in zip(segs, lens):
        if d >= l:
            out.append(b); d -= l
        else:
            f = d / max(l, 1e-6)
            out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); break
    return out

@V.scene(8)
def patent(p, t, L):
    a8, e8 = L(8)
    k = eo(prog(t, a8 - 0.3, a8 + 0.4))
    dy = lerp(500, 0, k)
    with p.flat():
        p.rr([150, 430 + dy, 930, 1130 + dy], 26, fill=(214, 196, 156))
        p.rr([162, 442 + dy, 918, 1118 + dy], 20, fill=PAPER)
    gear(p, 232, 1046 + dy, 50, t * 0.9, (196, 172, 124), PAPER)
    gear(p, 300, 975 + dy, 32, -t * 1.45 + 0.2, (196, 172, 124), PAPER)
    gear(p, 840, 520 + dy, 40, t * 1.2, (196, 172, 124), PAPER)
    p.text((540, 486 + dy), "PATENT  ·  FLUSHING WATER CLOSET", f2("dm", 30), INKB)
    big_number(p, t, a8 + 0.1, 1775, cx=540, cy=590 + dy, size=140, start=1700, dur=1.0, fill=INKB)
    dk = prog(t, P(8, 3), P(8, 3) + 1.6)
    if dk > 0:
        part = partial(S_PATH, dk)
        if len(part) > 1:
            with p.flat():
                p.line(part, INKB, S_IN + 14)
                p.line(part, PAPER, S_IN)
        if dk > 0.98:
            fill_pipe(p, S_WET, S_IN, 810 - 65 + S_IN / 2, (88, 136, 196), (380, 660, 740, 1010))
    pill(p, 815, 900, "S-BEND", prog(t, P(8, 3) + 1.4, P(8, 3) + 1.7), bg=YEL, size=34)
    nk = prog(t, P(8, 2), P(8, 2) + 0.4)
    if nk > 0:
        p.text((540, 1050 + dy), "ALEXANDER CUMMING", f2("anton", int(52 * eback(nk)) + 1), INKB)
    wk = prog(t, P(8, 1), P(8, 1) + 0.3)
    if wk > 0:
        p.text((540, 1096 + dy), "WATCHMAKER", f2("dm", int(28 * eback(wk)) + 1), (150, 112, 70))

# ---------------- scene 7: the ring, the question, follow ----------------
G_L, G_R, G_TOP, G_YC, G_ARM, G_X1, G_IN, G_W = 300, 120, 470, 800, 712, 690, 80, 18
G_LEVEL = G_ARM + G_IN / 2
G_PATH = u_path(G_L, G_R, G_TOP, G_YC, G_ARM, G_X1)
RING_ROUTE = [(G_L, 410), (G_L, G_YC)] + [(G_L + G_R + G_R * math.cos(math.pi - math.pi * i / 12), G_YC + (G_R + G_IN / 2 - 26) * math.sin(math.pi * i / 12)) for i in range(1, 7)]

def ring(p, x, y, spin, r=30):
    rx = max(4, r * abs(math.cos(spin)))
    with p.flat():
        p.ell([x - rx, y - r, x + rx, y + r], outline=(150, 108, 30), width=12)
        p.ell([x - rx, y - r, x + rx, y + r], outline=BRASS, width=8)
        p.poly([(x, y - r - 22), (x + 13, y - r - 8), (x, y - r + 4), (x - 13, y - r - 8)], (120, 210, 255))

def coin(p, x, y, r=30):
    with p.flat():
        p.circle(x, y, r + 4, fill=BRASS_D)
        p.circle(x, y, r, fill=BRASS)
        p.circle(x, y, r * 0.66, outline=BRASS_D, width=4)

def earring(p, x, y):
    with p.flat():
        p.circle(x, y, 26, outline=(200, 205, 215), width=7)
        p.poly([(x, y + 24), (x + 16, y + 52), (x, y + 80), (x - 16, y + 52)], (255, 120, 170))

@V.scene(9, 11)
def ring_end(p, t, L):
    a9, e9 = L(9); a10, _ = L(10); a11, _ = L(11)
    with p.flat():
        p.rr([140, 430, 460, 476], 20, fill=STEEL)
        p.circle(G_L, 466, 22, fill=(30, 36, 48))
        p.circle(G_X1 + 6, G_ARM, 50, fill=STEEL_D)
        p.circle(G_X1 + 6, G_ARM, 36, fill=(10, 14, 24))
    pipe(p, G_PATH, G_IN, G_W)
    fill_pipe(p, G_PATH, G_IN, G_LEVEL, WATER, (200, 440, 760, 1010))
    surface(p, (G_L, G_L + 2 * G_R), G_LEVEL, G_IN, t, amp=2 + 6 * bump(t, a9 + 0.9, a9 + 1.0, a9 + 1.2, a9 + 2.0))
    # the ring drops, slows in the water and settles at the bottom of the bend
    u = prog(t, a9 + 0.2, a9 + 2.4)
    uu = 0.45 * eio(prog(t, a9 + 0.2, a9 + 0.9)) + 0.55 * eo(prog(t, a9 + 0.9, a9 + 2.4))
    if t > a9 + 0.1:
        x, y = path_point(RING_ROUTE, min(uu, 0.999))
        ring(p, x, y, t * 4 if u < 1 else 0.0)
        if u >= 1:
            for j, (dx, dy) in enumerate(((-58, -30), (52, -44), (60, 30))):
                sparkle(p, x + dx, y + dy, 16 * (0.6 + 0.4 * math.sin(t * 6 + j * 2)))
    pill(p, 420, 1080, "WAITING IN THE BEND", prog(t, a9 + 2.3, a9 + 2.6), bg=YEL, size=34)
    # the question
    kq = prog(t, a10 - 0.1, a10 + 0.25)
    comment_bubble(p, 850, 560, kq, t, sc0=0.62)
    if kq > 0:
        coin(p, 800 + 6 * math.sin(t * 2), 800 + 10 * math.sin(t * 1.7), 30 * eback(clamp(kq)))
        earring(p, 905, 760 + 8 * math.sin(t * 2.2 + 1))
        q = prog(t, a10 + 0.5, a10 + 0.8)
        if q > 0:
            p.text((870, 960), "?", f2("anton", int(120 * eback(q)) + 1), YEL)
    pill(p, 540, TOP, QTEXT, bump(t, a10 - 0.2, a10 + 0.05, a11 - 0.15, a11 + 0.05), bg=YEL, size=33)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a11 + 0.05)

@V.sounds
def cues(L):
    out = [(0.02, "whoosh"), (0.5, "thud"), (0.6, "pop"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(L(1)[0] + 0.5, "pop"), (P(1, 1) + 0.4, "pop"), (P(1, 1) + 1.3, "ding")]
    out += [(L(2)[0] - 0.2, "pop"), (P(2, 1) + 1.0, "boing"), (L(3)[0] - 0.3, "pop"), (L(3)[0] + 0.4, "ding"), (P(3, 1) + 1.2, "pop"), (P(3, 2) + 0.1, "pop")]
    out += [(P(4, 1) - 0.1, "whoosh"), (P(4, 1), "pop"), (P(4, 3), "pop"), (P(4, 4) + 0.6, "ding")]
    out += [(L(5)[0] + 0.3, "pop"), (P(5, 2), "pop"), (P(5, 2) + 0.4, "ding")]
    out += [(L(6)[0] + 0.5, "pop"), (P(6, 1) - 0.2, "whoosh"), (P(6, 2) - 0.1, "whoosh"), (P(6, 2) + 1.0, "ding")]
    out += [(P(7, 1) + 0.6, "boing"), (P(7, 2) - 0.1, "whoosh"), (P(7, 2) + 1.3, "ding")]
    out += [(L(8)[0] - 0.3, "whoosh"), (P(8, 2), "pop"), (P(8, 3) + 1.4, "pop")]
    out += [(L(9)[0] + 0.9, "thud"), (L(9)[0] + 2.3, "ding"), (L(10)[0], "pop"), (L(10)[0] + 0.5, "pop"), (L(11)[0] + 0.1, "pop")]
    return out

if __name__ == "__main__":
    V.main()
