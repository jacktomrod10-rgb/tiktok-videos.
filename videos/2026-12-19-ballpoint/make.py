"""Episode 49 (long): How does a ballpoint pen write? Posts 16:00 on 19 Dec 2026.
    python3 -I videos/2026-12-19-ballpoint/make.py tts | stills ... | render videos/2026-12-19-ballpoint.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "ballpoint", episode=49, title="How does a *ballpoint* pen write?", music="pluck",
    lines=[
        "Your roll-on deodorant is secretly a giant ballpoint pen.",
        "The first roll-on, in nineteen fifty-two, was modelled on the pen. A ball, trapped in a socket, rolling liquid out.",
        "In your pen, the ball is tiny. In a Bic Cristal, it's one millimetre of tungsten carbide, in a snug metal socket.",
        "Gravity pulls the ink down onto the back of the ball. As you write, the ball spins, and carries a thin coat round to the paper.",
        "The ink is thick, almost like a paste, and it dries in seconds on the page.",
        "When you stop, the ball doubles as a lid, sealing the ink in so it doesn't dry out inside.",
        "It's also why most ballpoints give up if you write upside down. The ink slides away from the ball.",
        "The idea came from Laslo Beero, a Hungarian journalist who noticed that newspaper ink dried fast without smudging.",
        "With his brother, a chemist, he worked on the ink, and filed his patent in nineteen thirty-eight.",
        "That's why, in Britain, a ballpoint pen is still called a byro.",
        "So what do you call yours? A pen, a ballpoint, or a byro? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Your *roll-on* deodorant is secretly a giant *ballpoint* pen.",
        "The first roll-on, in *1952*, was modelled on the *pen*. A *ball*, trapped in a *socket*, rolling liquid out.",
        "In your pen, the ball is *tiny*. In a Bic Cristal, it's *1mm* of *tungsten carbide*, in a snug metal socket.",
        "*Gravity* pulls the ink down onto the *back* of the ball. As you write, the ball *spins*, and carries a thin coat round to the *paper*.",
        "The ink is *thick*, almost like a *paste*, and it dries in *seconds* on the page.",
        "When you stop, the ball doubles as a *lid*, *sealing* the ink in so it doesn't *dry out* inside.",
        "It's also why most ballpoints give up if you write *upside down*. The ink slides *away* from the ball.",
        "The idea came from *László Bíró*, a Hungarian *journalist* who noticed that *newspaper ink* dried fast without *smudging*.",
        "With his *brother*, a *chemist*, he worked on the ink, and filed his *patent* in *1938*.",
        "That's why, in *Britain*, a ballpoint pen is still called a *biro*.",
        "So what do you call yours? A *pen*, a *ballpoint*, or a *biro*? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

# ---------------- palette ----------------
INK_C = (52, 96, 222)
INK_D = (30, 60, 160)
INK_WET = (150, 185, 255)
STEEL, STEEL_D = (150, 160, 176), (96, 106, 122)
CARBIDE = (116, 124, 138)
CHROME = (204, 212, 222)
BARREL = (196, 214, 232)
TUBE = (232, 238, 244)
PLUG = (40, 92, 206)
PAPER = (246, 244, 236)
RULE = (214, 222, 236)
TEAL, TEAL_L = (112, 190, 180), (156, 216, 206)
LIQ = (196, 226, 246)
WET = (168, 206, 238)
PANEL = (17, 25, 40)
NEWS = (232, 228, 214)
WOOD, WOOD_D = (156, 112, 70), (120, 84, 50)
GLASS = (206, 224, 240)
BRASS_C = (214, 176, 96)

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

_WT = []
def WT(i, w):
    """Start time of word w (0-based) of display line i, as the captions time it."""
    if not _WT:
        chunks = K.build_chunks(V.display, V.timing["lines"], V.timing["total"])
        flat = [wt for c in chunks for wt in c[3]]
        k = 0
        for d in V.display:
            n = len(d.split())
            _WT.append([a for a, b in flat[k:k + n]]); k += n
    return _WT[i][min(w, len(_WT[i]) - 1)]

def comment_bubble(p, cx, cy, k, t, sc0=1.0):
    if k <= 0: return
    sc = eback(clamp(k)) * sc0
    w, h = 300 * sc, 170 * sc
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40 * sc, fill=WHITE, shadow=True)
    p.poly([(cx - w * 0.25, cy + h / 2 - 4), (cx - w * 0.38, cy + h / 2 + 50 * sc), (cx - w * 0.05, cy + h / 2 - 4)], WHITE)
    for i in range(3):
        jy = -12 * max(0.0, math.sin(t * 7 - i * 0.9)) * sc
        p.circle(cx + (i - 1) * 64 * sc, cy + jy, 18 * sc, fill=INK)

def plus_button(p, cx, cy, k, t, t0):
    if k <= 0: return
    r = 40 * eback(clamp(k))
    p.circle(cx, cy, r, fill=RED)
    p.line([(cx - r * .45, cy), (cx + r * .45, cy)], fill=WHITE, width=10)
    p.line([(cx, cy - r * .45), (cx, cy + r * .45)], fill=WHITE, width=10)
    if t > t0 + 0.4:
        u = (t - t0 - 0.4) % 1.1 / 1.1
        p.circle(cx, cy, lerp(44, 70, u), outline=YEL, width=7 * (1 - u) + 1)

def arrow_to(p, a, b, k, col=YEL, width=9, head=28):
    if k <= 0: return
    e = (lerp(a[0], b[0], eo(clamp(k))), lerp(a[1], b[1], eo(clamp(k))))
    p.arrow(a, e, col, width, head)

def ring(p, cx, cy, r, k, t, col=YEL, w=8):
    if k <= 0: return
    rr_ = r * eback(clamp(k)) * (1 + 0.06 * math.sin(t * 7))
    p.circle(cx, cy, rr_, outline=col, width=w)

def ball(p, cx, cy, r, ang, col=STEEL, mark=None):
    """A ball with a highlight and three surface marks that turn with `ang` (radians, clockwise)."""
    p.circle(cx, cy, r, fill=col)
    if r >= 16:
        mk = mark or mix(col, (20, 24, 32), 0.45)
        for k in range(3):
            a = ang + k * 2 * math.pi / 3
            if math.cos(a - ang) > -2:
                p.circle(cx + 0.6 * r * math.cos(a), cy + 0.6 * r * math.sin(a), max(3, 0.12 * r), fill=mk)
        p.circle(cx - 0.36 * r, cy - 0.38 * r, 0.2 * r, fill=mix(col, WHITE, 0.7))

def scribble(x0, x1, y, u, amp=16, step=6):
    pts = []
    x = x0
    while x <= x1:
        q = x + u
        pts.append((x, y + amp * math.sin(q * 0.085) + amp * 0.45 * math.sin(q * 0.23)))
        x += step
    return pts

def stopwatch(p, cx, cy, r, ang, k=1.0):
    if k <= 0: return
    r *= eback(clamp(k))
    p.rr([cx - r * 0.18, cy - r * 1.28, cx + r * 0.18, cy - r * 1.02], 6, fill=CHROME)
    p.circle(cx, cy, r, fill=WHITE)
    p.circle(cx, cy, r * 0.86, fill=(236, 240, 246))
    for i in range(12):
        a = i * math.pi / 6
        p.line([(cx + r * .72 * math.cos(a), cy + r * .72 * math.sin(a)), (cx + r * .82 * math.cos(a), cy + r * .82 * math.sin(a))], fill=MUTED, width=4)
    p.line([(cx, cy), (cx + r * .7 * math.cos(ang - math.pi / 2), cy + r * .7 * math.sin(ang - math.pi / 2))], fill=RED, width=max(3, r * .08))
    p.circle(cx, cy, r * .1, fill=INK)

def pen_full(p, tx, ty, a_deg, s, gap=0.0, ink=INK_C, end_ink=-500):
    """A clear-barrel ballpoint. (tx, ty) = ball. a_deg rotates it (0 = tip down, body up)."""
    ca, sa = math.cos(math.radians(a_deg)), math.sin(math.radians(a_deg))
    def T(x, y): return (tx + s * (x * ca - y * sa), ty + s * (x * sa + y * ca))
    def P(pts, fill): p.poly([T(*q) for q in pts], fill)
    P([(-5, -3), (5, -3), (15, -46), (-15, -46)], CHROME)
    P([(-15, -46), (15, -46), (24, -100), (24, -540), (-24, -540), (-24, -100)], BARREL)
    P([(-8, -46), (8, -46), (8, -515), (-8, -515)], TUBE)
    ib = -50 - gap
    if ib > end_ink:
        P([(-8, ib), (8, ib), (8, end_ink), (-8, end_ink)], ink)
    p.line([T(-15, -110), T(-15, -525)], fill=(236, 244, 252), width=max(2, 4 * s))
    P([(-21, -540), (21, -540), (18, -580), (-18, -580)], PLUG)
    bx, by = T(0, 0)
    p.circle(bx, by, 6 * s, fill=STEEL_D)
    return T

def paper_strip(p, box, u, lines=True):
    x0, y0, x1, y1 = box
    p.rr(box, 14, fill=PAPER)
    if lines:
        x = x0 + 30 - (u % 60)
        while x < x1 - 10:
            if x > x0 + 10:
                p.line([(x, y0 + 8), (x, y1 - 8)], fill=RULE, width=2)
            x += 60

# ---------------- early asks (comment + follow), top slot ----------------
TOP = 372
ASK = (4.4, 8.3)
FOLLOW = (8.8, 12.6)
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 118, TOP, kq, t, sc0=0.34)
        pill(p, 590, TOP, "PEN, BALLPOINT OR BIRO?", kq, bg=WHITE, size=34)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: the hook ----------------
def rollon_upside_down(p, cx, by, r, ang, sc=1.0, label=True):
    ball(p, cx, by, r, ang, col=(236, 238, 242), mark=(150, 164, 186))
    p.rr([cx - 92 * sc, by - 126 * sc, cx + 92 * sc, by - 40 * sc], 30 * sc, fill=TEAL_L)
    p.rr([cx - r - 12 * sc, by - 58 * sc, cx + r + 12 * sc, by - 12 * sc], 20 * sc, fill=WHITE)
    p.rr([cx - 122 * sc, by - 440 * sc, cx + 122 * sc, by - 104 * sc], 90 * sc, fill=TEAL)
    if label:
        p.rr([cx - 112 * sc, by - 336 * sc, cx + 112 * sc, by - 226 * sc], 14 * sc, fill=WHITE)
        p.text((cx, by - 281 * sc), "ROLL-ON", f2("anton", int(50 * sc)), INK)

@V.scene(0)
def hook(p, t, L):
    u = t * 230
    pop = eback(prog(t, 0.0, 0.3))
    # left: roll-on rolling a wet trail
    paper_strip(p, [70, 958, 510, 1060], u)
    p.rr([70, 962, 292, 1000], 14, fill=WET)
    for k in range(4):
        x = 80 + ((k * 70 - u * 0.999) % 220)
        p.line([(x, 972), (x + 34, 972)], fill=WHITE, width=5)
    grow = 1 + 0.06 * bump(t, WT(0, 6) - 0.1, WT(0, 6) + 0.1, WT(0, 7), WT(0, 7) + 0.3)
    rollon_upside_down(p, 290, 880 + 30 * (1 - pop), 78, u / 78, sc=grow)
    # right: a pen writing
    paper_strip(p, [570, 958, 1010, 1060], u)
    p.line(scribble(585, 898, 1004, u), fill=INK_C, width=7)
    bob = 4 * math.sin(t * 9)
    pen_full(p, 900, 958 + bob, -35, 0.95)
    # magnifier on the pen tip
    km = eback(prog(t, 0.75, 1.15))
    if km > 0:
        cx, cy, R = 850, 455, 140 * km
        p.line([(900, 952), (cx - 0.55 * R, cy + 0.83 * R)], fill=MUTED, width=3)
        p.line([(900, 952), (cx + 0.45 * R, cy + 0.89 * R)], fill=MUTED, width=3)
        p.circle(cx, cy, R, fill=PANEL, outline=WHITE, width=6)
        if km > 0.6:
            s = km
            p.rr([cx - 82 * s, cy + 80 * s, cx + 82 * s, cy + 112 * s], 10, fill=PAPER)
            p.line(scribble(int(cx - 80 * s), int(cx), cy + 94 * s, u * 1.5, amp=5, step=5), fill=INK_C, width=6)
            p.poly([(cx - 52 * s, cy - 115 * s), (cx + 52 * s, cy - 115 * s), (cx + 66 * s, cy + 10 * s), (cx - 66 * s, cy + 10 * s)], CHROME)
            p.poly([(cx - 16 * s, cy - 115 * s), (cx + 16 * s, cy - 115 * s), (cx + 10 * s, cy - 20 * s), (cx - 10 * s, cy - 20 * s)], INK_C)
            ball(p, cx, cy + 20 * s, 58 * s, u / 40, col=STEEL)
            p.arc([cx - 58 * s, cy - 38 * s, cx + 58 * s, cy + 78 * s], 215, 325, INK_C, 10 * s)
            p.poly([(cx - 70 * s, cy - 10 * s), (cx - 50 * s, cy - 10 * s), (cx - 60 * s, cy + 34 * s)], CHROME)
            p.poly([(cx + 70 * s, cy - 10 * s), (cx + 50 * s, cy - 10 * s), (cx + 60 * s, cy + 34 * s)], CHROME)
    # equals sign
    ke = eback(prog(t, 1.45, 1.8))
    if ke > 0:
        w = 70 * ke
        p.rr([565 - w, 640, 565 + w, 664], 12, fill=YEL)
        p.rr([565 - w, 690, 565 + w, 714], 12, fill=YEL)
    pill(p, 290, 1112, "ROLL-ON", prog(t, 0.2, 0.5), bg=WHITE, size=38)
    pill(p, 790, 1112, "BALLPOINT PEN", prog(t, 0.4, 0.7), bg=WHITE, size=38)
    pill(p, 290, 400, "GIANT PEN!", prog(t, WT(0, 6) - 0.1, WT(0, 6) + 0.2), size=46)

# ---------------- scene 2: 1952, copied from the pen ----------------
@V.scene(1)
def copied(p, t, L):
    a, b = L(1)
    roll = WT(1, 16) - 0.1
    u = max(0.0, t - roll) * 200
    big_number(p, t, WT(1, 3) - 0.15, 1952, cx=540, cy=500, size=150, start=2026, dur=0.9)
    pill(p, 540, 600, "FIRST ROLL-ON", prog(t, WT(1, 1) - 0.1, WT(1, 1) + 0.2), size=32)
    # left: roll-on neck, cut away
    paper_strip(p, [70, 1032, 510, 1100], u)
    if u > 0: p.rr([70, 1036, 290, 1062], 12, fill=WET)
    p.rr([205, 650, 375, 900], 10, fill=LIQ)
    for k in range(5):
        yy = 880 - ((t * 60 + k * 50) % 220)
        p.circle(230 + k * 30, yy, 7, fill=(232, 244, 252))
    if u > 0:
        flow_dots(p, [(290, 660), (290, 840), (390, 935), (290, 1030)], t - roll, speed=0.8, n=6, r=10, fill=(150, 196, 236))
    ball(p, 290, 935, 95, u / 95, col=(236, 238, 242), mark=(150, 164, 186))
    p.rr([160, 650, 206, 915], 16, fill=TEAL)
    p.rr([374, 650, 420, 915], 16, fill=TEAL)
    p.poly([(160, 880), (206, 880), (212, 936), (186, 950)], TEAL)
    p.poly([(420, 880), (374, 880), (368, 936), (394, 950)], TEAL)
    # right: pen tip, cut away
    paper_strip(p, [570, 1032, 1010, 1100], u)
    if u > 0: p.line(scribble(585, 788, 1066, u, amp=10), fill=INK_C, width=7)
    p.rr([742, 650, 838, 700], 8, fill=TUBE)
    p.rr([752, 650, 828, 700], 6, fill=INK_C)
    p.poly([(700, 700), (880, 700), (902, 900), (678, 900)], CHROME)
    p.poly([(770, 700), (810, 700), (802, 858), (778, 858)], INK_C)
    if u > 0:
        flow_dots(p, [(790, 660), (790, 845), (885, 935), (790, 1030)], t - roll, speed=0.8, n=6, r=10, fill=INK_WET)
    ball(p, 790, 935, 95, u / 95, col=STEEL)
    p.arc([695, 840, 885, 1030], 215, 325, INK_C, 14)
    p.poly([(676, 870), (712, 870), (700, 940), (684, 950)], CHROME)
    p.poly([(904, 870), (868, 870), (880, 940), (896, 950)], CHROME)
    # labels
    pill(p, 290, 1140, "ROLL-ON", prog(t, a - 0.1, a + 0.2), bg=WHITE, size=34)
    pill(p, 790, 1140, "PEN", prog(t, a - 0.1, a + 0.2), bg=WHITE, size=34)
    kc = prog(t, WT(1, 6) - 0.15, WT(1, 6) + 0.35)
    arrow_to(p, (660, 760), (440, 760), kc)
    pill(p, 545, 700, "COPIED", kc * (1 - prog(t, WT(1, 11) - 0.3, WT(1, 11) - 0.1)), size=36)
    kb = prog(t, WT(1, 11) - 0.1, WT(1, 11) + 0.2)
    if kb > 0:
        arrow_to(p, (480, 935), (398, 935), kb, width=7, head=22)
        arrow_to(p, (600, 935), (682, 935), kb, width=7, head=22)
    pill(p, 540, 935, "BALL", kb, size=38)
    ks = prog(t, WT(1, 15) - 0.1, WT(1, 15) + 0.2)
    if ks > 0:
        for cx in (290, 790):
            p.arc([cx - 112, 823, cx + 112, 1047], 195, 345, YEL, 9 * eback(ks))
        pill(p, 540, 820, "SOCKET", ks, size=38)
    early_asks(p, t)

# ---------------- scene 3: the ball is tiny ----------------
@V.scene(2)
def tiny(p, t, L):
    a, b = L(2)
    tB = WT(2, 7) - 0.25
    k = eio(prog(t, tB, tB + 0.6))
    tx = lerp(lerp(1150, 130, eo(prog(t, a - 0.3, a + 0.5))), 150, k)
    ty = lerp(760, 455, k)
    s = lerp(1.5, 0.72, k)
    pen_full(p, tx, ty, 90, s)
    kt = prog(t, WT(2, 4) - 0.2, WT(2, 4) + 0.1) * (1 - prog(t, tB, tB + 0.2))
    ring(p, tx, ty, 44, kt, t)
    pill(p, 250, 650, "TINY!", prog(t, WT(2, 6) - 0.1, WT(2, 6) + 0.2) * (1 - prog(t, tB, tB + 0.2)), size=48)
    km = eback(prog(t, tB + 0.25, tB + 0.75))
    if km > 0:
        cx, cy, R = 560, 820, 280 * km
        th1, th2 = math.radians(196), math.radians(252)
        p.line([(tx, ty), (cx + R * math.cos(th1), cy + R * math.sin(th1))], fill=MUTED, width=3)
        p.line([(tx, ty), (cx + R * math.cos(th2), cy + R * math.sin(th2))], fill=MUTED, width=3)
        p.circle(cx, cy, R, fill=PANEL, outline=WHITE, width=7)
        if km > 0.7:
            q = km
            # ruler: one millimetre = 300 px here
            p.rr([cx - 200 * q, cy + 125 * q, cx + 200 * q, cy + 185 * q], 8, fill=(250, 216, 96))
            for i, xx in enumerate((-150, -75, 0, 75, 150)):
                hgt = 40 if i in (0, 4) else 20
                p.line([(cx + xx * q, cy + 125 * q), (cx + xx * q, cy + (125 + hgt) * q)], fill=INK, width=4)
            spin = (t - tB) * 0.8
            ball(p, cx, cy - 30 * q, 150 * q, spin, col=CARBIDE)
            ksk = eo(prog(t, WT(2, 18) - 0.2, WT(2, 18) + 0.3))
            if ksk > 0:
                off = -(1 - ksk) * 260
                by_ = cy - 30 * q + off
                arc_in = [(cx + 153 * q * math.cos(math.radians(d)), by_ + 153 * q * math.sin(math.radians(d))) for d in range(165, 376, 7)]
                arc_out = [(cx + 192 * q * math.cos(math.radians(d)), by_ + 192 * q * math.sin(math.radians(d))) for d in range(375, 164, -7)]
                p.poly(arc_in + arc_out, BRASS_C)
                p.poly([(cx - 60, by_ - 190 * q), (cx + 60, by_ - 190 * q), (cx + 60, by_ - 250 * q), (cx - 60, by_ - 250 * q)], BRASS_C)
            k1 = prog(t, WT(2, 12) - 0.15, WT(2, 12) + 0.15)
            if k1 > 0:
                p.line([(cx - 150, cy + 210), (cx + 150, cy + 210)], fill=YEL, width=6)
                p.line([(cx - 150, cy + 196), (cx - 150, cy + 224)], fill=YEL, width=6)
                p.line([(cx + 150, cy + 196), (cx + 150, cy + 224)], fill=YEL, width=6)
            pill(p, cx, cy + 252, "1 MM", k1, size=40)
    pill(p, 560, 1145, "TUNGSTEN CARBIDE", prog(t, WT(2, 14) - 0.1, WT(2, 14) + 0.2), size=40)
    pill(p, 800, 470, "SNUG SOCKET", prog(t, WT(2, 18) - 0.1, WT(2, 18) + 0.2), bg=BRASS_C, size=38)
    early_asks(p, t)

# ---------------- scene 4: gravity, spin, a thin coat; thick ink ----------------
CX3, BY3, R3 = 400, 975, 95
@V.scene(3, 4)
def mechanism(p, t, L):
    a3, _ = L(3); a4, b4 = L(4)
    tw = WT(3, 11) - 0.15
    u = max(0.0, t - tw) * 170
    thick = prog(t, WT(4, 3) - 0.2, WT(4, 3) + 0.3)
    # paper and the written line
    paper_strip(p, [60, 1072, 1000, 1150], u)
    if u > 0:
        x0 = max(60, CX3 - u)
        p.rr([x0, 1074, CX3, 1090], 8, fill=INK_C)
        wet = 130 * (1 - prog(t, WT(4, 10), WT(4, 12) + 0.4))
        if wet > 4:
            for k in range(4):
                x = CX3 - 10 - ((k * 34 + u) % max(10, wet))
                if x > x0: p.line([(x, 1078), (x - 16, 1078)], fill=INK_WET, width=4)
    # refill tube and ink
    p.rr([336, 330, 464, 770], 14, fill=TUBE)
    p.rr([350, 360, 450, 770], 8, fill=INK_C)
    if thick > 0:
        for k in range(6):
            yy = 400 + k * 62 + 8 * math.sin(t * 2 + k)
            p.arc([362, yy, 438, yy + 40], 200, 340, mix(INK_C, INK_D, thick), int(6 * thick) + 1)
    # tip
    p.poly([(316, 770), (484, 770), (500, 935), (300, 935)], CHROME)
    p.poly([(382, 770), (418, 770), (410, 880), (390, 880)], INK_C)
    spd = lerp(0.6, 0.25, thick)
    if t > a3 + 0.1:
        flow_dots(p, [(400, 360), (400, 770), (400, 880)], t, speed=spd, n=7, r=9, fill=INK_WET)
    ball(p, CX3, BY3, R3, u / R3, col=STEEL)
    kb = prog(t, WT(3, 7) - 0.15, WT(3, 7) + 0.2)
    p.arc([CX3 - R3, BY3 - R3, CX3 + R3, BY3 + R3], 215, 325, INK_C, 16)
    ring(p, CX3, BY3 - 70, 50, kb * (1 - prog(t, tw, tw + 0.3)), t)
    if u > 0:
        n = 7
        for k in range(n):
            ph = ((t - tw) * 0.55 + k / n) % 1.0
            d = math.radians(270 + 180 * ph)
            p.circle(CX3 + (R3 - 2) * math.cos(d), BY3 + (R3 - 2) * math.sin(d), 9, fill=INK_C)
    p.poly([(296, 900), (332, 900), (318, 990), (302, 990)], CHROME)
    p.poly([(504, 900), (468, 900), (482, 990), (498, 990)], CHROME)
    # gravity
    kg = prog(t, WT(3, 0) - 0.2, WT(3, 0) + 0.2)
    if kg > 0:
        yy = 400 + 18 * math.sin(t * 5)
        arrow_to(p, (190, yy), (190, yy + 300), kg, width=14, head=44)
    pill(p, 190, 360, "GRAVITY", kg, size=40)
    pill(p, 640, 880, "BACK OF THE BALL", kb * (1 - prog(t, tw - 0.1, tw + 0.2)), size=34)
    ks = prog(t, WT(3, 16) - 0.15, WT(3, 16) + 0.15) * (1 - prog(t, a4 - 0.3, a4))
    if ks > 0:
        p.arc([CX3 - 135, BY3 - 135, CX3 + 135, BY3 + 135], -60, 30, YEL, 9)
        ang = math.radians(30)
        hx, hy = CX3 + 135 * math.cos(ang), BY3 + 135 * math.sin(ang)
        p.poly([(hx - 22, hy - 14), (hx + 18, hy - 18), (hx - 4, hy + 22)], YEL)
    pill(p, 660, 880, "SPINS", ks, size=40)
    pill(p, 680, 1010, "THIN COAT", prog(t, WT(3, 20) - 0.1, WT(3, 20) + 0.2) * (1 - prog(t, a4 - 0.3, a4)), size=36)
    # thick, like a paste
    kp = eback(prog(t, WT(4, 3) - 0.25, WT(4, 3) + 0.2))
    if kp > 0:
        p.ell([560, 650, 1000, 710], fill=WHITE)
        sq = 6 * math.sin(t * 5)
        p.poly([(575, 540 - sq), (700, 560), (700, 620), (575, 640 + sq)], (226, 232, 240))
        p.rr([566, 532 - sq, 588, 648 + sq], 6, fill=(200, 208, 220))
        p.rr([700, 572, 736, 608], 6, fill=PLUG)
        L_rib = 260 * eo(prog(t, WT(4, 3) - 0.2, WT(4, 7) + 0.4))
        n = int(L_rib / 8)
        for i in range(n):
            x = 746 + i * 8
            y = 590 + 50 * (1 - math.cos(min(1.0, i * 8 / 120) * math.pi / 2)) + 3 * math.sin(i * 0.5)
            p.circle(x, y, 24, fill=INK_C)
        for i in range(0, n, 3):
            x = 746 + i * 8
            y = 590 + 50 * (1 - math.cos(min(1.0, i * 8 / 120) * math.pi / 2)) + 3 * math.sin(i * 0.5)
            p.circle(x - 6, y - 12, 5, fill=INK_WET)
    pill(p, 790, 450, "THICK, LIKE A PASTE", prog(t, WT(4, 7) - 0.15, WT(4, 7) + 0.15), size=36)
    kw = prog(t, WT(4, 10) - 0.2, WT(4, 10) + 0.1)
    if kw > 0:
        stopwatch(p, 790, 900, 70, (t - WT(4, 10)) * 3.2 if t > WT(4, 10) else 0, kw)
        tick(p, 870, 840, 30, prog(t, WT(4, 12) + 0.3, WT(4, 12) + 0.6))
    pill(p, 790, 1015, "DRY IN SECONDS", prog(t, WT(4, 12) - 0.1, WT(4, 12) + 0.2), size=34)

# ---------------- scene 5: the ball is a lid; upside down ----------------
def air_dot(p, cx, cy, r, ang, ph, t, spd=0.55):
    d = r + 18 + 250 * abs(((t * spd + ph) % 2.0) - 1.0)
    x, y = cx + d * math.cos(ang), cy + d * math.sin(ang)
    p.circle(x, y, 15, fill=(214, 226, 242))
    return x, y

@V.scene(5, 6)
def lid(p, t, L):
    a5, _ = L(5); a6, b6 = L(6)
    k6 = eio(prog(t, a6 - 0.35, a6 + 0.35))
    # --- close-up of a resting tip ---
    if k6 < 1:
        dy = -900 * k6
        lift = 40 * eo(prog(t, WT(5, 2) - 0.2, WT(5, 2) + 0.3))
        dy += 70
        cx, cy, r = 540, 700 + dy - lift, 110
        uu = max(0.0, WT(5, 2) - t) * 200
        paper_strip(p, [80, 812 + dy, 1000, 880 + dy], (t - a5) * 200 if t < WT(5, 2) else (WT(5, 2) - a5) * 200)
        p.rr([470, 330 + dy - lift, 610, 470 + dy - lift], 10, fill=TUBE)
        p.rr([484, 330 + dy - lift, 596, 470 + dy - lift], 8, fill=INK_C)
        p.poly([(420, 470 + dy - lift), (660, 470 + dy - lift), (670, 650 + dy - lift), (410, 650 + dy - lift)], CHROME)
        p.poly([(522, 470 + dy - lift), (558, 470 + dy - lift), (552, 600 + dy - lift), (528, 600 + dy - lift)], INK_C)
        ball(p, cx, cy, r, (min(t, WT(5, 2)) - a5) * 2.0, col=STEEL)
        p.arc([cx - r, cy - r, cx + r, cy + r], 215, 325, INK_C, 16)
        p.poly([(408, 620 + dy - lift), (446, 620 + dy - lift), (432, 712 + dy - lift), (414, 712 + dy - lift)], CHROME)
        p.poly([(672, 620 + dy - lift), (634, 620 + dy - lift), (648, 712 + dy - lift), (666, 712 + dy - lift)], CHROME)
        # glossy wet ink inside
        if t > WT(5, 9):
            for k in range(3):
                yy = 350 + ((t * 40 + k * 40) % 110) + dy - lift
                p.line([(500, yy), (515, yy - 10)], fill=INK_WET, width=5)
        ka = prog(t, WT(5, 2) + 0.1, WT(5, 2) + 0.5)
        if ka > 0:
            for j, ang in enumerate((15, 38, 62, 90, 118, 142, 165)):
                air_dot(p, cx, cy, r, math.radians(ang), j * 0.37, t)
            pill(p, 170, 990 + dy, "AIR", ka, bg=(198, 214, 232), size=38)
        kl = prog(t, WT(5, 8) - 0.15, WT(5, 8) + 0.15)
        ring(p, cx, cy, r + 22, kl, t)
        pill(p, 870, 690 + dy, "BALL = LID", kl, size=42)
        kseal = prog(t, WT(5, 9) - 0.1, WT(5, 9) + 0.2)
        if kseal > 0:
            p.arc([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], 190, 350, YEL, 10)
            tick(p, 820, 560 + dy - lift, 40, kseal)
        pill(p, 540, 1100 + dy, "INK STAYS WET", prog(t, WT(5, 16) - 0.15, WT(5, 16) + 0.15), bg=INK_WET, size=40)
    # --- upside down, under a shelf ---
    if k6 > 0:
        dy = 900 * (1 - k6)
        p.rr([70, 340 + dy, 1010, 410 + dy], 12, fill=WOOD)
        p.rr([70, 400 + dy, 1010, 430 + dy], 8, fill=WOOD_D)
        p.rr([90, 430 + dy, 990, 474 + dy], 10, fill=PAPER)
        tx = lerp(200, 640, prog(t, a6, b6))
        fade0 = WT(6, 6)
        # line: older parts darker, newer parts fade
        pts = scribble(150, tx, 452 + dy, 0, amp=9, step=6)
        for i in range(len(pts) - 1):
            x = pts[i][0]
            tt = lerp(a6, b6, (x - 200) / 440)
            fk = prog(tt, fade0, fade0 + 2.2)
            p.line([pts[i], pts[i + 1]], fill=mix(INK_C, PAPER, fk), width=6)
        gap = 320 * eio(prog(t, WT(6, 13) - 0.6, WT(6, 15) + 0.6)) + 30 * prog(t, fade0, fade0 + 1.5)
        T = pen_full(p, tx, 474 + dy, 180, 1.14, gap=gap)
        if gap > 20:
            gx, gy = T(0, -60 - gap * 0.5)
            p.circle(gx + 3 * math.sin(t * 6), gy, 7, fill=WHITE)
        pill(p, 790, 790 + dy, "UPSIDE DOWN", prog(t, WT(6, 10) - 0.15, WT(6, 10) + 0.15), size=40)
        kx = prog(t, WT(6, 11) + 0.3, WT(6, 11) + 0.6)
        cross(p, 870, 548 + dy, 42, kx, shake_t=t - (WT(6, 11) + 0.3))
        pill(p, 870, 650 + dy, "FADES OUT", kx, bg=RED, fg=WHITE, size=38)
        kaw = prog(t, WT(6, 15) - 0.3, WT(6, 15) + 0.1)
        if kaw > 0:
            x = tx - 75
            arrow_to(p, (x, 610 + dy), (x, 880 + dy), kaw, width=10, head=32)
        pill(p, max(250, tx - 235), 960 + dy, "INK SLIDES AWAY", kaw, size=36)

# ---------------- scene 6: Bíró, newspaper ink, 1938, "biro" ----------------
NAME = "LÁSZLÓ BÍRÓ"
@V.scene(7, 9)
def history(p, t, L):
    a7, _ = L(7); a8, _ = L(8); a9, b9 = L(9)
    # name card, typed in
    kn = eback(prog(t, a7 - 0.2, a7 + 0.2))
    if kn > 0:
        p.rr([150, 368, 930, 498], 24, fill=WHITE, shadow=True)
        fnt = f2("anton", 84)
        full = fnt.getlength(NAME) / S
        x0 = 540 - full / 2
        nchar = int(len(NAME) * prog(t, WT(7, 4) - 0.15, WT(7, 4) + 0.55))
        txt = NAME[:nchar]
        if txt:
            p.text((x0, 433), txt, fnt, INK, anchor="lm")
        if nchar < len(NAME) and int(t * 4) % 2 == 0:
            p.text((x0 + fnt.getlength(txt) / S + 6, 433), "|", fnt, MUTED, anchor="lm")
        kh = prog(t, WT(9, 11) - 0.5, WT(9, 11) - 0.2)
        if kh > 0:
            bx = x0 + fnt.getlength("LÁSZLÓ ") / S
            p.rr([bx, 476, bx + (x0 + full - bx) * eo(kh), 487], 5, fill=YEL)
    pill(p, 540, 548, "HUNGARIAN JOURNALIST", prog(t, WT(7, 8) - 0.15, WT(7, 8) + 0.15) * (1 - prog(t, a8 - 0.3, a8)), size=34)
    # newspaper, printed by a roller
    k8 = eio(prog(t, a8 - 0.4, a8 + 0.2))
    if k8 < 1:
        dy = 700 * k8 + 40 * (1 - eo(prog(t, a7 - 0.2, a7 + 0.4)))
        p.rr([170, 610 + dy, 910, 1062 + dy], 12, fill=NEWS, shadow=True)
        rx = lerp(150, 940, eio(prog(t, WT(7, 12) - 0.3, WT(7, 12) + 0.8)))
        p.text((540, 655 + dy), "NEWS", f2("anton", 50), INK)
        p.line([(200, 690 + dy), (880, 690 + dy)], fill=(120, 116, 106), width=3)
        for col in range(3):
            x0 = 205 + col * 232
            for row in range(8):
                y = 725 + row * 36 + dy
                w = 200 - (40 if (row + col) % 4 == 3 else 0)
                if x0 + w < rx:
                    p.rr([x0, y, x0 + w, y + 16], 6, fill=(60, 64, 74))
                elif x0 < rx:
                    p.rr([x0, y, rx, y + 16], 6, fill=(60, 64, 74))
        if rx < 930:
            p.rr([rx - 34, 590 + dy, rx + 34, 1082 + dy], 30, fill=(48, 52, 62))
            p.rr([rx - 30, 600 + dy, rx - 14, 1072 + dy], 8, fill=(96, 102, 116))
        kd = prog(t, WT(7, 14) - 0.15, WT(7, 14) + 0.15)
        if kd > 0:
            stopwatch(p, 250, 1128 + dy, 40, (t - WT(7, 14)) * 5, kd)
        pill(p, 430, 1124 + dy, "DRIES FAST", kd, size=34)
        ksw = prog(t, WT(7, 16) - 0.3, WT(7, 16) + 0.4)
        if ksw > 0:
            x = lerp(200, 880, eio(ksw))
            p.rr([x - 60, 840 + dy, x + 60, 872 + dy], 16, fill=WHITE)
            p.poly([(x + 60, 832 + dy), (x + 92, 856 + dy), (x + 60, 880 + dy)], WHITE)
        kns = prog(t, WT(7, 17) + 0.1, WT(7, 17) + 0.4)
        tick(p, 850, 1124 + dy, 30, kns)
        pill(p, 700, 1124 + dy, "NO SMUDGE", kns, bg=GREEN, size=34)
    # brother the chemist + the 1938 patent
    k9 = eio(prog(t, a9 - 0.35, a9 + 0.2))
    if k8 > 0 and k9 < 1:
        dy = 700 * (1 - k8) + 800 * k9
        kp = eo(prog(t, WT(8, 6) - 0.4, WT(8, 6) + 0.2))
        fx, fy = lerp(540, 290, kp), 820 + dy
        p.rr([fx - 26, fy - 190, fx + 26, fy - 90], 8, fill=GLASS)
        p.poly([(fx - 26, fy - 92), (fx + 26, fy - 92), (fx + 120, fy + 90), (fx - 120, fy + 90)], GLASS)
        p.poly([(fx - 72, fy), (fx + 72, fy), (fx + 120, fy + 90), (fx - 120, fy + 90)], INK_C)
        for k in range(5):
            by = fy + 80 - ((t * 90 + k * 37) % 150)
            if by > fy - 80:
                p.circle(fx - 50 + k * 25, by, 8, fill=INK_WET)
        pill(p, fx, fy + 150, "BROTHER: CHEMIST", prog(t, WT(8, 2) - 0.15, WT(8, 2) + 0.15), size=32)
        if kp > 0:
            px = lerp(1300, 760, kp)
            p.rr([px - 190, 620 + dy, px + 190, 1080 + dy], 10, fill=WHITE, shadow=True)
            p.text((px, 680 + dy), "PATENT", f2("anton", 60), INK)
            for k in range(4):
                p.rr([px - 150, 740 + k * 26 + dy, px + 150 - (60 if k == 3 else 0), 752 + k * 26 + dy], 5, fill=(168, 176, 190))
            p.line([(px - 112, 892 + dy), (px + 130, 846 + dy)], fill=INK, width=5)
            p.line([(px - 108, 914 + dy), (px + 134, 868 + dy)], fill=INK, width=5)
            p.circle(px - 132, 905 + dy, 13, outline=INK, width=4)
            p.line([(px - 118, 892 + dy), (px - 118, 916 + dy)], fill=INK, width=4)
        kst = prog(t, WT(8, 15) - 0.2, WT(8, 15) + 0.05)
        if kst > 0:
            sc = lerp(1.7, 1.0, eo(kst))
            px = 760
            w, h = 150 * sc, 62 * sc
            sy = 1000 + dy
            p.rr([px - w, sy - h, px + w, sy + h], 14 * sc, outline=RED, width=8 * sc)
            p.text((px, sy), "1938", f2("anton", int(90 * sc)), RED)
    # "biro"
    if k9 > 0:
        dy = 600 * (1 - k9)
        pill(p, 540, 590 + dy, "IN BRITAIN", prog(t, WT(9, 3) - 0.15, WT(9, 3) + 0.15), bg=WHITE, size=40)
        T = pen_full(p, 170, 1010 + dy, 90, 1.3)
        ko = prog(t, WT(9, 5) - 0.1, WT(9, 5) + 0.2)
        kb = prog(t, WT(9, 11) - 0.25, WT(9, 11) + 0.1)
        if ko > 0:
            lbl = "BALLPOINT PEN" if kb < 0.5 else "BIRO"
            p.rr([420, 976 + dy, 780, 1044 + dy], 16, fill=WHITE)
            p.text((600, 1010 + dy), lbl, f2("anton", 50), INK if kb < 0.5 else (200, 30, 40))
        if kb > 0:
            arrow_to(p, (790, 500), (700, 712 + dy), kb, width=9)
            big_number(p, t, WT(9, 11) - 0.25, 0, cx=540, cy=790 + dy, size=170, start=0, dur=0.1, fmt="BIRO")

# ---------------- scene 7: what do you call it? ----------------
CARDS = [("PEN", 10, 7), ("BALLPOINT", 10, 9), ("BIRO", 10, 12)]
@V.scene(10, 11)
def outro(p, t, L):
    a10, _ = L(10); a11, _ = L(11)
    pill(p, 540, 400, "WHAT DO YOU CALL IT?", prog(t, a10 - 0.2, a10 + 0.1), size=44)
    pos = None
    for i, (word, li, wi) in enumerate(CARDS):
        k = eback(prog(t, WT(li, wi) - 0.25, WT(li, wi) + 0.1))
        if k <= 0: continue
        y = 570 + i * 170
        w = 280 * k
        p.rr([540 - w, y - 64 * k, 540 + w, y + 64 * k], 24, fill=WHITE, shadow=True)
        p.rr([540 - w + 30, y - 30, 540 - w + 90, y + 30], 10, outline=MUTED, width=5)
        p.text((570, y), word, f2("anton", int(70 * k)), INK)
        kt = prog(t, WT(li, wi) + 0.25, WT(li, wi) + 0.5)
        if kt > 0:
            cx = 540 - w + 60
            p.line([(cx - 18, y), (cx - 4, y + 16), (cx + 22, y - 18)], fill=GREEN, width=9)
            sparkle(p, 540 + w - 40, y - 50, 22 * bump(t, WT(li, wi) + 0.3, WT(li, wi) + 0.5, WT(li, wi) + 0.9, WT(li, wi) + 1.2))
    kc = prog(t, WT(10, 13) - 0.2, WT(10, 13) + 0.1)
    comment_bubble(p, 850, 1010, kc * (1 - prog(t, a11 - 0.3, a11)), t, sc0=0.55)
    pill(p, 470, 1080, "TELL ME IN THE COMMENTS", kc * (1 - prog(t, a11 - 0.3, a11)), bg=WHITE, size=36)
    fk = prog(t, a11 - 0.1, a11 + 0.2)
    if fk > 0:
        pill(p, 600, 1080, "FOLLOW FOR MORE", fk, bg=WHITE, size=50)
        plus_button(p, 240, 1080, fk, t, a11)

@V.sounds
def cues(L):
    out = [(0.75, "pop"), (1.45, "pop"), (WT(0, 6) - 0.1, "pop")]
    out += [(WT(1, 3) - 0.15, "pop"), (WT(1, 6) - 0.1, "whoosh"), (WT(1, 11) - 0.1, "pop"), (WT(1, 15) - 0.1, "pop")]
    out += [(WT(2, 6) - 0.1, "pop"), (WT(2, 7) + 0.05, "whoosh"), (WT(2, 12) - 0.1, "pop"), (WT(2, 18) - 0.1, "thud")]
    out += [(WT(3, 0) - 0.15, "whoosh"), (WT(3, 16) - 0.1, "pop"), (WT(4, 3) - 0.2, "boing"), (WT(4, 12) + 0.3, "ding")]
    out += [(WT(5, 8) - 0.1, "pop"), (WT(5, 9), "ding"), (WT(6, 11) + 0.3, "thud"), (WT(6, 15) - 0.2, "whoosh")]
    out += [(WT(7, 12) - 0.3, "whoosh"), (WT(7, 17) + 0.1, "ding"), (WT(8, 2) - 0.1, "pop"), (WT(8, 15) - 0.05, "thud")]
    out += [(WT(9, 11) - 0.2, "pop"), (WT(10, 7) - 0.2, "pop"), (WT(10, 9) - 0.2, "pop"), (WT(10, 12) - 0.2, "pop")]
    out += [(WT(10, 13) - 0.2, "pop"), (L(11)[0], "ding")]
    return out


if __name__ == "__main__":
    V.main()
