"""Episode 37 (long): Why does a referee's whistle have a ball inside? Posts 19:00 on 14 Dec 2026.
    python3 -I videos/2026-12-14-whistle-pea/make.py tts | stills ... | render videos/2026-12-14-whistle-pea.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "whistle-pea", episode=37, title="Why does a *whistle* have a *ball* inside?",
    lines=[
        "A referee's whistle trills because of a tiny ball inside.",
        "Blow, and the air whips the ball round, so it keeps blocking and unblocking the slot where the air escapes.",
        "That makes the note wobble. Take the ball out, and you get one flat, steady note.",
        "The note itself comes from a sharp edge. Your breath shoots down the mouthpiece, and the edge slices it in two.",
        "The top half curls into swirls. The rest dives into the round chamber and circles back up, dragging the ball round with it.",
        "The ball is called a pea. Birmingham whistle maker Joseph Hudson put one in his Acme Thunderer in eighteen eighty-four.",
        "Peas are often cork, and cork can soak up spit and swell. In the cold, the pea can freeze.",
        "At the nineteen seventy-six Olympic basketball final, referee Ron Foxcroft's pea whistle got stuck.",
        "So he spent years designing one with no pea at all: the Fox forty, launched in nineteen eighty-seven.",
        "Its tuned chambers play three slightly different notes at once, with no moving parts to jam.",
        "Think back to school sports. Did the teacher's whistle trill? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "A referee's whistle *trills* because of a tiny *ball* inside.",
        "Blow, and the air whips the ball *round*, so it keeps *blocking* and *unblocking* the slot where the air escapes.",
        "That makes the note *wobble*. Take the ball *out*, and you get one *flat*, steady note.",
        "The note itself comes from a *sharp edge*. Your breath shoots down the mouthpiece, and the edge *slices* it in two.",
        "The top half curls into *swirls*. The rest dives into the round *chamber* and circles back up, *dragging* the ball round with it.",
        "The ball is called a *pea*. Birmingham whistle maker Joseph *Hudson* put one in his Acme Thunderer in *1884*.",
        "Peas are often *cork*, and cork can soak up *spit* and *swell*. In the cold, the pea can *freeze*.",
        "At the *1976* Olympic basketball final, referee Ron Foxcroft's pea whistle got *stuck*.",
        "So he spent *years* designing one with *no pea* at all: the Fox 40, launched in *1987*.",
        "Its tuned chambers play *three* slightly different notes at *once*, with no moving parts to *jam*.",
        "Think back to school sports. Did the teacher's whistle *trill*? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

from studio.kit import _phrase_spans, _phrases

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _env2(n, sr, a=0.02, r=0.12):
    tt = np.arange(n) / sr
    return np.minimum(1, tt / a) * np.minimum(1, (n / sr - tt) / r)

def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(37)
    if kind in ("trill", "trill_s"):        # pea whistle: a note that wobbles as the pea goes round
        d = 0.85 if kind == "trill" else 0.5
        n = int(d * sr); tt = np.arange(n) / sr
        f = 2250 + 230 * np.sin(2 * np.pi * 26 * tt)
        ph = 2 * np.pi * np.cumsum(f) / sr
        am = 0.78 + 0.22 * np.sin(2 * np.pi * 26 * tt + 1.0)
        sig = (np.sin(ph) + 0.12 * np.sin(2 * ph)) * am + 0.05 * rng.standard_normal(n)
        return 0.2 * sig * _env2(n, sr)
    if kind == "steady":                    # no pea: one flat note
        n = int(0.8 * sr); tt = np.arange(n) / sr
        ph = 2 * np.pi * 2250 * tt
        sig = np.sin(ph) + 0.12 * np.sin(2 * ph) + 0.04 * rng.standard_normal(n)
        return 0.17 * sig * _env2(n, sr)
    if kind == "chord":                     # three chambers, three close notes at once
        n = int(0.8 * sr); tt = np.arange(n) / sr
        sig = sum(np.sin(2 * np.pi * f * tt) for f in (2480, 2620, 2790)) / 3
        sig = sig + 0.04 * rng.standard_normal(n)
        return 0.2 * sig * _env2(n, sr)
    if kind == "hiss":                      # blowing, but no note comes out
        n = int(0.7 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        sig = np.convolve(noise, np.ones(4) / 4, "same") - np.convolve(noise, np.ones(30) / 30, "same")
        return 0.35 * sig * _env2(n, sr, 0.05, 0.2)
    if kind == "drip":
        n = int(0.09 * sr); tt = np.arange(n) / sr
        f = 1300 * np.exp(-tt * 14) + 500
        return 0.45 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt / 0.03)
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
METAL, METAL_D, METAL_L = (178, 186, 200), (118, 126, 142), (232, 237, 244)
CAV = (34, 44, 64)
AIR = (150, 214, 255)
CORK, CORK_D, CORK_L = (206, 158, 100), (150, 108, 62), (236, 200, 150)
PEA_G, PEA_GD, PEA_GL = (122, 198, 88), (70, 138, 52), (172, 226, 132)
WOOD, WOOD_D = (204, 146, 86), (160, 108, 60)
ICE = (205, 236, 255)
PRINT, PRINT_L = (28, 70, 132), (92, 146, 214)
GRASS, GRASS_D = (62, 146, 86), (44, 112, 66)
PL, PL_D = (255, 128, 64), (196, 86, 36)        # generic pealess whistle (orange plastic)
TOP = 372

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

def shade(c, f):
    return tuple(int(clamp(v * f, 0, 255)) for v in c)

_PC = {}
def P(i, k=0):
    """Start time of phrase k (split at punctuation) of line i."""
    key = (i, k)
    if key not in _PC:
        li = V.timing["lines"][i]
        spans, _, _ = _phrase_spans(li, _phrases(V.display[i].split()))
        _PC[key] = li["start"] + spans[min(k, len(spans) - 1)][0]
    return _PC[key]

_WT = []
def WT(i, w):
    """Start time of word w (0-based) of line i, as the captions time it."""
    if not _WT:
        chunks = K.build_chunks(V.display, V.timing["lines"], V.timing["total"])
        flat = [wt for c in chunks for wt in c[3]]
        k = 0
        for d in V.display:
            n = len(d.split())
            _WT.append([a for a, b in flat[k:k + n]]); k += n
    return _WT[i][min(w, len(_WT[i]) - 1)]

def bez(a, b, c, u):
    return ((1 - u) ** 2 * a[0] + 2 * (1 - u) * u * b[0] + u * u * c[0],
            (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * b[1] + u * u * c[1])

def dots(p, path, t, speed=0.5, n=8, r=10, fill=AIR):
    for k in range(n):
        x, y = path_point(path, t * speed / 2 + k / n)
        p.circle(x, y, r, fill=fill)

# ---------------- the pea whistle ----------------
# local units: chamber centre (0,0), inner radius 190; mouthpiece runs left along the top
WEDGE = [(-50, -244), (40, -244), (40, -200), (-55, -178)]
WIN = (-170, -50)                       # the slot (window) in the top wall, x range

def whistle(p, cx, cy, sc=1.0, body=METAL, cut=True, ring=False):
    X = lambda x: cx + x * sc
    Y = lambda y: cy + y * sc
    with p.flat():
        p.circle(cx, cy, 214 * sc, fill=body)
        p.rr([X(-470), Y(-220), X(40), Y(-106)], 18 * sc, fill=body)
        p.rr([X(-470), Y(-244), X(-170), Y(-206)], 14 * sc, fill=body)
        p.poly([(X(a), Y(b)) for a, b in WEDGE], body)
        if ring:
            p.circle(X(-420), Y(-262), 30 * sc, outline=body, width=12 * sc)
        if cut:
            p.circle(cx, cy, 190 * sc, fill=CAV)
            p.rect([X(-450), Y(-220), X(20), Y(-130)], fill=CAV)
            p.poly([(X(a), Y(b)) for a, b in WEDGE], body)
        else:
            p.rect([X(-170), Y(-226), X(-50), Y(-212)], fill=CAV)
        p.line([(X(-455), Y(-240)), (X(-176), Y(-240))], METAL_L if body == METAL else shade(body, 1.3), 5 * sc)
        p.line([(X(-44), Y(-240)), (X(34), Y(-240))], METAL_L if body == METAL else shade(body, 1.3), 5 * sc)
        p.arc([X(-204), Y(-204), X(204), Y(204)], 20, 160, shade(body, 0.75), 8 * sc)

def ball_xy(cx, cy, sc, ang, r=144):
    return cx + r * sc * math.cos(ang), cy + r * sc * math.sin(ang)

def cork_ball(p, x, y, r, col=CORK, seed=0):
    p.circle(x, y, r, fill=col)
    rng = np.random.default_rng(seed)
    for _ in range(7):
        a, d = rng.uniform(0, 2 * math.pi), rng.uniform(0.15, 0.7)
        p.circle(x + r * d * math.cos(a), y + r * d * math.sin(a), max(1.5, r * 0.09), fill=shade(col, 0.72))
    p.circle(x - r * 0.35, y - r * 0.38, r * 0.22, fill=shade(col, 1.18))

def air_paths(cx, cy, sc):
    T = lambda pts: [(cx + x * sc, cy + y * sc) for x, y in pts]
    jet = T([(-500, -175), (-58, -175)])
    up = T([(-58, -175), (-80, -215), (-100, -262), (-95, -300), (-60, -318), (-35, -296), (-50, -272)])
    loop = T([(165 * math.cos(math.radians(a)), 165 * math.sin(math.radians(a))) for a in range(-80, 281, 12)])
    return jet, up, loop

def waves(p, wx, wy, t, wob, sc=1.0, col=YEL, n=4, spd=1.3):
    for k in range(n):
        u = (t * spd + k / n) % 1.0
        r = (40 + 120 * u + 9 * wob(u)) * sc
        p.arc([wx - r, wy - r, wx + r, wy + r], 208, 332, mix(col, BG2, u * 0.85), max(2, (10 * (1 - u) + 2) * sc))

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
QTEXT = "DID YOUR SCHOOL WHISTLE TRILL?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 150, TOP, kq, t, sc0=0.36)
        pill(p, 580, TOP, QTEXT, kq, bg=WHITE, size=36)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: the trill, then no ball ----------------
CX1, CY1 = 610, 800
def phase1(t):
    return 0.85 * t + 0.55 * max(0.0, t - P(1, 1))

def t_out():
    return P(2, 1) + 0.15

def blocked(ph):
    d = ph % 1.0
    d = min(d, 1 - d)
    return math.exp(-(d / 0.14) ** 2)

@V.scene(0, 2)
def trill(p, t, L):
    a0, e0 = L(0); a1, e1 = L(1); a2, e2 = L(2)
    p10, p11, p12 = P(1, 0), P(1, 1), P(1, 2)
    p20, p21, p22 = P(2, 0), P(2, 1), P(2, 2)
    to = t_out()
    k = eback(prog(t, 0.0, 0.3))
    sc = lerp(0.6, 1.0, k)
    on = t < to                                         # ball still inside
    wx, wy = CX1 + (-110) * sc, CY1 - 244 * sc
    # sound waves from the slot
    trk = 1.0 if t < to + 0.25 else 0.0
    ph_now = phase1(min(t, to))
    waves(p, wx, wy, t, lambda u: trk * math.cos(2 * math.pi * (phase1(min(t, to)) - u * 0.6)), sc)
    whistle(p, CX1, CY1, sc)
    jet, up, loop = air_paths(CX1, CY1, sc)
    sp = 1.0 + 0.6 * prog(t, p10, p10 + 0.3)
    dots(p, jet, t, 0.55 * sp, 9, 9 * sc)
    dots(p, up, t, 0.6 * sp, 5, 8 * sc)
    dots(p, loop, t, 0.45 * sp, 10, 8 * sc, fill=mix(AIR, CAV, 0.3))
    # slot blocked / open
    blk = blocked(ph_now) if on else 0.0
    if p12 - 0.1 < t < to and blk > 0.45:
        p.rect([wx - 60 * sc, wy - 4, wx + 60 * sc, wy + 26 * sc], fill=(255, 90, 95, 150))
    # the ball
    if t < to:
        ang = -math.pi / 2 + 2 * math.pi * ph_now
        bx, by = ball_xy(CX1, CY1, sc, ang)
        if t > p11:
            for j in range(1, 5):
                a2_ = ang - j * 0.22
                tx_, ty_ = ball_xy(CX1, CY1, sc, a2_)
                p.circle(tx_, ty_, 42 * sc * (1 - j * 0.16), fill=mix(CORK, CAV, 0.55 + j * 0.1))
        cork_ball(p, bx, by, 42 * sc, seed=3)
        rk = bump(t, 2.1, 2.4, a1 - 0.2, a1 + 0.1)
        if rk > 0:
            u = (t * 1.6) % 1.0
            p.circle(bx, by, (52 + 24 * u) * sc, outline=YEL, width=(8 * (1 - u) + 2) * rk)
    else:
        u = eio(prog(t, to, to + 0.75))
        b0 = ball_xy(CX1, CY1, 1.0, -math.pi / 2 + 2 * math.pi * phase1(to))
        bx, by = bez(b0, (CX1 - 110, CY1 - 330), (1060, 330), u)
        if u < 1:
            cork_ball(p, bx, by, 42 * (1 + 0.3 * u), seed=3)
            sparkle(p, CX1 - 110, CY1 - 250, 30 * bump(t, to + 0.2, to + 0.3, to + 0.45, to + 0.6))
        p.circle(CX1, CY1 - 144, 42, outline=mix(WHITE, CAV, 0.5), width=4 * prog(t, to + 0.4, to + 0.7))
        pill(p, CX1, CY1 + 10, "NO BALL", prog(t, to + 0.5, to + 0.8), bg=WHITE, size=40)
    # labels
    if 0.25 < t < a1 - 0.2:
        s = int(74 + 6 * math.sin(t * 38))
        p.text((880 + 4 * math.sin(t * 29), 500), "TRILL!", f2("anton", int(s * eback(prog(t, 0.25, 0.5))) + 1), YEL)
    pill(p, CX1, CY1, "TINY BALL", bump(t, 2.2, 2.5, a1 - 0.2, a1 + 0.05), bg=YEL, size=36)
    kb = bump(t, p10 - 0.05, p10 + 0.2, p11 + 0.4, p11 + 0.6)
    if kb > 0:
        for j in range(2):
            x0 = 48 + 30 * ((t * 2.5 + j / 2) % 1.0)
            p.arrow((x0 - 4, CY1 - 175 * sc), (x0 + 60, CY1 - 175 * sc), YEL, 10, 26)
        pill(p, 250, 500, "BLOW", kb, bg=YEL, size=44)
    pill(p, CX1, CY1, "WHIPPED ROUND", bump(t, p11 + 0.15, p11 + 0.45, p12 - 0.1, p12 + 0.1), bg=WHITE, size=34)
    if p12 < t < to:
        kk = prog(t, p12, p12 + 0.25)
        if blk > 0.45:
            pill(p, 880, 500, "BLOCKED", kk, bg=RED, fg=WHITE, size=40)
        else:
            pill(p, 880, 500, "OPEN", kk, bg=GREEN, size=40)
    # pitch trace
    kp = prog(t, a1 + 0.2, a1 + 0.6)
    if kp > 0:
        y0 = 1092 + 120 * (1 - eo(kp))
        with p.flat():
            p.rr([96, y0 - 46, 984, y0 + 46], 22, fill=(20, 30, 50))
        p.text((168, y0), "NOTE", f2("anton", 40), MUTED)
        pts = []
        for x in range(240, 956, 6):
            tau = t - (956 - x) / 180.0
            v = math.cos(2 * math.pi * phase1(tau)) if tau < to + 0.15 else 0.0
            if tau < a1 - 0.3: v = math.cos(2 * math.pi * phase1(tau))
            pts.append((x, y0 + 24 * v))
        p.line(pts, YEL if t < to + 0.6 else GREEN, 7)
        p.circle(pts[-1][0], pts[-1][1], 9, fill=WHITE)
    pill(p, 610, 1030, "WOBBLE = TRILL", bump(t, p20 + 0.05, p20 + 0.35, p21 - 0.05, p21 + 0.15), bg=YEL, size=40)
    pill(p, 610, 1030, "FLAT, STEADY NOTE", prog(t, p22 + 0.05, p22 + 0.35), bg=GREEN, size=40)
    early_asks(p, t)

# ---------------- scene 2: the sharp edge splits the breath ----------------
CC2 = (700, 900)
def tube2(p):
    with p.flat():
        p.circle(CC2[0], CC2[1], 236, fill=METAL)
        p.rect([60, 540, 360, 570], fill=METAL)
        p.rect([60, 720, 700, 750], fill=METAL)
        p.rect([830, 540, 870, 720], fill=METAL)
        p.poly([(598, 540), (870, 540), (870, 610), (600, 646)], METAL)
        p.circle(CC2[0], CC2[1], 210, fill=CAV)
        p.rect([60, 570, 830, 720], fill=CAV)
        p.poly([(598, 540), (870, 540), (870, 610), (600, 646)], METAL)
        p.line([(60, 543), (356, 543)], METAL_L, 5)
        p.line([(604, 543), (866, 543)], METAL_L, 5)

def swirl(p, cx, cy, r, ang, col, w=7, k=1.0):
    if k <= 0: return
    pts = []
    for j in range(40):
        u = j / 39
        a = ang + u * 4.2 * math.pi
        rr_ = r * k * (0.15 + 0.85 * u)
        pts.append((cx + rr_ * math.cos(a), cy + rr_ * math.sin(a)))
    p.line(pts, col, w)

@V.scene(3, 4)
def edge(p, t, L):
    a3, e3 = L(3); a4, e4 = L(4)
    p30, p31, p32 = P(3, 0), P(3, 1), P(3, 2)
    p40, p41, p42 = P(4, 0), P(4, 1), P(4, 2)
    tube2(p)
    # the breath
    kj = prog(t, p31, p31 + 0.4)
    if kj <= 0:
        dots(p, [(60, 645), (596, 645)], t, 0.35, 8, 8, fill=mix(AIR, CAV, 0.55))
    if kj > 0:
        n = 10
        for j in range(n):
            u = ((t - p31) * 0.9 + j / n) % 1.0
            x = 60 + 536 * u
            if x < 60 + 536 * clamp((t - p31) / 0.8): p.circle(x, 645, 11, fill=AIR)
    # flapping jet at the edge
    kf = prog(t, p32, p32 + 0.3)
    if kf > 0:
        pts = []
        for x in range(380, 600, 8):
            s = ((x - 380) / 220) ** 2
            pts.append((x, 645 + 22 * kf * s * math.sin(2 * math.pi * 2.2 * t)))
        p.line(pts, AIR, 12)
        up = [(596, 640), (566, 596), (534, 552), (504, 508), (474, 474)]
        dots(p, up, t - p32, 0.8, 5, 9)
        down = [(600, 652), (640, 700), (660, 740)]
        dots(p, down, t - p32, 0.8, 3, 9)
    # swirls above the slot
    ks = prog(t, p40, p40 + 0.5)
    if ks > 0:
        swirl(p, 455, 460, 52, -t * 5.0, AIR, 7, eback(ks))
        swirl(p, 585, 430, 38, -t * 6.0 + 1, AIR, 6, eback(prog(t, p40 + 0.2, p40 + 0.7)))
        swirl(p, 360, 470, 30, -t * 6.5 + 2, mix(AIR, BG2, 0.3), 5, eback(prog(t, p40 + 0.35, p40 + 0.85)))
    # circulation in the chamber
    kc = prog(t, p41, p41 + 0.6)
    if kc > 0:
        loop = [(CC2[0] + 170 * math.cos(math.radians(a)), CC2[1] + 170 * math.sin(math.radians(a))) for a in range(-80, 281, 10)]
        n = int(3 + 9 * kc)
        dots(p, loop, t, 0.55, n, 10)
        for j in range(3):
            a = (t - p41) * 2.4 + j * 2.09
            hx, hy = CC2[0] + 120 * math.cos(a), CC2[1] + 120 * math.sin(a)
            p.arrow((hx, hy), (hx + 40 * math.cos(a + math.pi / 2), hy + 40 * math.sin(a + math.pi / 2)), mix(AIR, CAV, 0.35), 7, 20)
    p.text((CC2[0], CC2[1] + 5), "CHAMBER", f2("anton", 54), mix(CAV, WHITE, 0.22 + 0.78 * bump(t, p41, p41 + 0.2, p41 + 1.4, p41 + 1.8)))
    kb = prog(t, p42, p42 + 0.3)
    if kb > 0:
        a = -math.pi / 2 + 2 * math.pi * 0.75 * (t - p42)
        bx, by = CC2[0] + 150 * math.cos(a), CC2[1] + 150 * math.sin(a)
        cork_ball(p, bx, by, 38 * eback(kb), seed=5)
    # labels
    ke = bump(t, p30 + 0.3, p30 + 0.6, e3, e3 + 0.3)
    if ke > 0:
        g = 0.5 + 0.5 * math.sin(t * 8)
        p.circle(602, 644, (18 + 10 * g) * ke, outline=YEL, width=6)
        pill(p, 820, 470, "SHARP EDGE", ke, bg=YEL, size=44)
        p.arrow((780, 500), (628, 626), YEL, 8, 26)
    km = bump(t, p31, p31 + 0.3, e3, e3 + 0.3)
    if km > 0:
        p.text((230, 800), "MOUTHPIECE", f2("anton", max(8, int(50 * eback(km)))), WHITE)
    pill(p, 250, 900, "SPLIT IN TWO", prog(t, p32 + 0.3, p32 + 0.6) * (1 - prog(t, p40 - 0.1, p40 + 0.1)), bg=WHITE, size=44)
    pill(p, 220, 440, "SWIRLS", prog(t, p40 + 0.2, p40 + 0.5), bg=WHITE, size=44)
    pill(p, 250, 900, "INTO THE CHAMBER", bump(t, p41 + 0.2, p41 + 0.5, p42 - 0.05, p42 + 0.1), bg=WHITE, size=36)
    pill(p, 255, 900, "DRAGS THE BALL", prog(t, p42 + 0.2, p42 + 0.5), bg=YEL, size=40)

# ---------------- scene 3: the pea, Hudson, 1884 ----------------
GB = [(0.10, 0.00), (0.32, 0.06), (0.30, 0.20), (0.46, 0.30), (0.52, 0.46), (0.70, 0.60), (0.78, 0.76),
      (0.60, 0.86), (0.82, 0.92), (0.48, 0.98), (0.20, 1.00), (0.40, 0.88), (0.30, 0.78), (0.42, 0.66),
      (0.30, 0.56), (0.34, 0.42), (0.14, 0.34), (0.18, 0.18), (0.04, 0.10)]

def half_ell(cx, cy, w, h, lower=True, n=28):
    a0, a1 = (0, math.pi) if lower else (math.pi, 2 * math.pi)
    return [(cx + w / 2 * math.cos(a0 + (a1 - a0) * i / n), cy + h / 2 * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]

def pod(p, cx, cy, op, k):
    """Pea pod: a bowl of peas whose lid lifts off (op 0..1). k = scale pop."""
    if k <= 0: return
    w, h = 520 * k, 170 * k
    with p.flat():
        p.poly(half_ell(cx, cy, w, h, True), PEA_GD)
        p.poly(half_ell(cx, cy + 6 * k, w - 26 * k, h - 30 * k, True), shade(PEA_GD, 0.8))
    for x in (-165, -55, 55, 165):
        p.circle(cx + x * k, cy - 6 * k, 46 * k, fill=PEA_G)
        p.circle(cx + x * k - 15 * k, cy - 21 * k, 13 * k, fill=PEA_GL)
    lift = 150 * eo(op) * k
    if op < 1:
        with p.flat():
            p.poly(half_ell(cx + 60 * op * k, cy - lift, w, h, False), mix(PEA_GD, BG2, 0.0))
    p.line([(cx + w / 2 - 4, cy), (cx + w / 2 + 50 * k, cy - 30 * k)], PEA_GD, 12 * k)

def workshop(p, cx, cy, t, k=1.0):
    """Victorian whistle works: brick building, sawtooth roof, smoking chimney."""
    with p.flat():
        p.rect([cx + 110, cy - 190, cx + 160, cy - 60], fill=(150, 70, 56))
        for i in range(4):
            u = ((t * 0.5) + i / 4) % 1.0
            r = 20 + 20 * u
            p.circle(cx + 135 + 40 * u + 8 * math.sin(t * 2 + i), cy - 200 - 100 * u, r, fill=mix((190, 196, 206), BG2, u))
        p.rect([cx - 190, cy - 60, cx + 190, cy + 150], fill=(176, 84, 64))
        for i in range(4):
            x0 = cx - 190 + i * 95
            p.poly([(x0, cy - 60), (x0 + 95, cy - 60), (x0 + 95, cy - 130)], (120, 60, 50))
        for i in range(3):
            for j in range(2):
                x, y = cx - 140 + i * 105, cy - 20 + j * 80
                p.rr([x, y, x + 70, y + 50], 6, fill=mix(YEL, (255, 240, 190), 0.3 + 0.3 * math.sin(t * 3 + i + j)))
        p.rect([cx - 25, cy + 70, cx + 25, cy + 150], fill=(70, 40, 36))

@V.scene(5)
def pea_history(p, t, L):
    a5, e5 = L(5)
    p50, p51 = P(5, 0), P(5, 1)
    out = eio(prog(t, p51 - 0.1, p51 + 0.4))
    if out < 1:
        dx = -1100 * out
        k = eback(prog(t, a5 - 0.3, a5 + 0.1))
        op = eo(prog(t, a5 + 0.4, a5 + 0.9))
        pod(p, 540 + dx, 760, op, k)
        kp = prog(t, a5 + 0.9, a5 + 1.3)
        if kp > 0:
            r = lerp(44, 90, eback(kp))
            col = mix(PEA_G, CORK, prog(t, a5 + 1.4, a5 + 1.9))
            x, y = 540 + dx, lerp(760, 560, eo(kp))
            p.circle(x, y, r, fill=col)
            p.circle(x - r * .3, y - r * .3, r * .25, fill=shade(col, 1.2))
            pill(p, 540 + dx, 960, "THE ‘PEA’", kp, bg=YEL, size=56)
    if out > 0:
        k = out
        # the whistle works
        cx0 = 290 - 600 * (1 - k)
        workshop(p, cx0, 690, t)
        pill(p, cx0, 880, "BIRMINGHAM, ENGLAND", prog(t, p51 + 0.2, p51 + 0.5), bg=WHITE, size=30)
        wh = WT(5, 9)
        pill(p, 540, 440, "JOSEPH HUDSON · WHISTLE MAKER", bump(t, wh - 0.2, wh + 0.1, WT(5, 18) - 0.3, WT(5, 18) - 0.1), bg=YEL, size=34)
        kw = eback(prog(t, wh, wh + 0.4))
        if kw > 0:
            whistle(p, 845, 690, 0.5 * kw, cut=True)
            tin = WT(5, 11)
            u = eio(prog(t, tin, tin + 0.7))
            if u > 0:
                if u < 1:
                    bx2, by2 = bez((540, 560), (700, 420), (845 - 55, 690 - 140), u)
                    cork_ball(p, bx2, by2, lerp(40, 17, u), seed=1)
                else:
                    a = -math.pi / 2 + 2 * math.pi * 0.9 * (t - tin - 0.7)
                    bx2, by2 = ball_xy(845, 690, 0.5, a)
                    cork_ball(p, bx2, by2, 17, seed=1)
                    waves(p, 845 - 55, 690 - 122, t, lambda q: math.cos(2 * math.pi * (0.9 * (t - tin) - q * 0.6)), 0.5)
        pill(p, 790, 870, "ACME THUNDERER", prog(t, WT(5, 15) - 0.1, WT(5, 15) + 0.2), bg=WHITE, size=36)
        big_number(p, t, WT(5, 17) - 0.15, 1884, cx=540, cy=1050, size=150, start=1870, dur=0.6)

# ---------------- scene 4: cork soaks, swells, freezes ----------------
CC4 = (500, 760)
@V.scene(6)
def cork_trouble(p, t, L):
    a6, e6 = L(6)
    p60, p61, p62, p63 = P(6, 0), P(6, 1), P(6, 2), P(6, 3)
    k = eback(prog(t, a6 - 0.3, a6 + 0.1))
    R = 270 * k
    cold = prog(t, p62, p62 + 0.6)
    with p.flat():
        p.circle(CC4[0], CC4[1], R + 26 * k, fill=METAL)
        p.circle(CC4[0], CC4[1], R, fill=mix(CAV, (46, 70, 104), cold))
    # air in through the gap at the top
    if t < p61 + 1.6:
        dots(p, [(CC4[0] + (R - 60) * math.cos(math.radians(a)), CC4[1] + (R - 60) * math.sin(math.radians(a))) for a in range(-60, 300, 15)], t, 0.5, 8, 9)
    swell = eo(prog(t, p61 + 0.6, p61 + 1.6))
    br = (90 + 45 * swell) * k
    stop = prog(t, p61 + 0.5, p61 + 1.6)
    # ball orbits, slows, and wedges at the top
    ph = 0.45 * (min(t, p61 + 0.5) - a6)
    a = -math.pi / 2 + 2 * math.pi * ph
    a = lerp(a, -math.pi / 2 + 2 * math.pi * math.ceil(ph), eio(stop))
    orb = lerp(R - 95 * k, R - br - 6, eio(stop))
    bx, by = CC4[0] + orb * math.cos(a), CC4[1] + orb * math.sin(a)
    jit = 3 * math.sin(t * 50) * bump(t, p61 + 1.4, p61 + 1.6, p62, p62 + 0.2)
    cork_ball(p, bx + jit, by, br, col=mix(CORK, (150, 120, 92), swell * 0.6), seed=8)
    # spit drops
    for j in range(4):
        t0 = p61 + 0.15 + j * 0.22
        u = prog(t, t0, t0 + 0.45)
        if 0 < u < 1:
            x = bx - 60 + j * 40
            y = lerp(430, by - br * 0.8, u * u)
            p.circle(x, y, 13, fill=AIR)
            p.poly([(x - 12, y - 4), (x + 12, y - 4), (x, y - 30)], AIR)
    # frost
    if cold > 0:
        for j in range(14):
            aa = j * 2 * math.pi / 14 + 0.2
            l = (24 + 18 * (j % 3)) * eback(prog(t, p63 + j * 0.03, p63 + 0.3 + j * 0.03))
            if l > 0:
                x0_, y0_ = bx + br * math.cos(aa), by + br * math.sin(aa)
                p.line([(x0_, y0_), (x0_ + l * math.cos(aa), y0_ + l * math.sin(aa))], ICE, 6)
        for j in range(12):
            u = ((t - p62) * 0.35 + j / 12) % 1.0
            x = 120 + (j * 83) % 760 + 20 * math.sin(t * 2 + j)
            y = 430 + 700 * u
            sparkle(p, x, y, 14 * cold, fill=WHITE)
    # thermometer
    kt = prog(t, p62 - 0.1, p62 + 0.3)
    if kt > 0:
        x = 905 + 200 * (1 - eo(kt))
        with p.flat():
            p.rr([x - 26, 470, x + 26, 960], 26, fill=WHITE)
            p.circle(x, 985, 46, fill=WHITE)
            lvl = lerp(560, 860, eio(prog(t, p62, p63 + 0.5)))
            p.rect([x - 12, lvl, x + 12, 960], fill=RED)
            p.circle(x, 985, 34, fill=RED)
        p.line([(x - 50, 800), (x - 30, 800)], WHITE, 5)
        p.text((x - 58, 800), "0°", f2("anton", 40), WHITE, anchor="rm")
    pill(p, 500, 1110, "CORK", bump(t, p60 + 0.1, p60 + 0.4, p61 - 0.1, p61 + 0.1), bg=CORK, size=50)
    pill(p, 500, 1110, "SOAKS UP SPIT", bump(t, p61 + 0.15, p61 + 0.45, p61 + 1.2, p61 + 1.35), bg=AIR, size=44)
    pill(p, 500, 1110, "SWELLS & BLOCKS THE AIR", bump(t, p61 + 1.35, p61 + 1.6, p62 - 0.05, p62 + 0.1), bg=YEL, size=40)
    pill(p, 500, 1110, "FROZEN", prog(t, p63 + 0.2, p63 + 0.5), bg=ICE, size=50)
    cross(p, 700, 520, 44, prog(t, p63 + 0.4, p63 + 0.6), shake_t=t - (p63 + 0.4))

# ---------------- scene 5: 1976, stuck; years later, no pea ----------------
def court(p, dx, t):
    with p.flat():
        p.poly([(60 + dx, 1120), (1000 + dx, 1120), (920 + dx, 880), (140 + dx, 880)], WOOD)
        for j in range(1, 8):
            x0 = 60 + j * 940 / 8
            x1 = 140 + j * 780 / 8
            p.line([(x0 + dx, 1120), (x1 + dx, 880)], WOOD_D, 3)
        p.line([(140 + dx, 880), (920 + dx, 880)], WHITE, 5)
        p.line([(560 + dx, 880), (520 + dx, 1120)], WHITE, 5)
        p.rect([890 + dx, 520, 900 + dx, 900], fill=METAL_D)
        p.rr([800 + dx, 500, 990 + dx, 640], 8, fill=WHITE)
        p.rr([860 + dx, 560, 930 + dx, 620], 4, outline=RED, width=6)
        p.ell([830 + dx, 640, 930 + dx, 662], outline=ORANGE, width=8)
    for j in range(6):
        p.line([(840 + dx + j * 16, 662), (848 + dx + j * 13, 730)], WHITE, 3)

def blueprint_whistle(p, cx, cy, sc, f):
    """Line drawing of a generic pea-less whistle, drawn up to fraction f."""
    segs = [
        [(-300, -60), (100, -60), (140, -110), (300, -110), (300, 110), (140, 110), (100, 60), (-300, 60), (-300, -60)],
        [(-280, -30), (90, -30)],
        [(-280, 30), (90, 30)],
        [(150, -95), (285, -95), (285, -40), (150, -40), (150, -95)],
        [(150, -27), (285, -27), (285, 27), (150, 27), (150, -27)],
        [(150, 40), (285, 40), (285, 95), (150, 95), (150, 40)],
    ]
    n = len(segs)
    for i, s in enumerate(segs):
        g = clamp(f * n - i)
        if g <= 0: break
        pts = [(cx + x * sc, cy + y * sc) for x, y in s]
        seg_l = [math.dist(pts[j], pts[j + 1]) for j in range(len(pts) - 1)]
        d = g * sum(seg_l); out = [pts[0]]
        for j, l in enumerate(seg_l):
            if d <= l:
                kk = d / max(l, 1e-6); a, b = pts[j], pts[j + 1]
                out.append((a[0] + (b[0] - a[0]) * kk, a[1] + (b[1] - a[1]) * kk)); break
            out.append(pts[j + 1]); d -= l
        p.line(out, WHITE, 6)

@V.scene(7, 8)
def stuck_and_redesign(p, t, L):
    a7, e7 = L(7); a8, e8 = L(8)
    p70, p71 = P(7, 0), P(7, 1)
    p80, p81, p82 = P(8, 0), P(8, 1), P(8, 2)
    out = eio(prog(t, a8 - 0.35, a8 + 0.1))
    if out < 1:
        dx = -1100 * out
        court(p, dx, t)
        bt = (t - a7) * 1.6
        by = 1040 - 230 * abs(math.sin(math.pi * bt))
        p.circle(640 + dx, by, 46, fill=ORANGE)
        p.line([(594 + dx, by), (686 + dx, by)], INK, 4)
        p.arc([600 + dx, by - 46, 680 + dx, by + 46], 270, 90, INK, 4)
        pill(p, 540 + dx, 450, "1976 · OLYMPIC FINAL", prog(t, a7 - 0.2, a7 + 0.15), bg=WHITE, size=46)
        if t > a7:
            p.text((540 + dx, 505), "MONTREAL · BASKETBALL", f2("dm", 34), MUTED)
        # the stuck whistle
        kw = eback(prog(t, p71 - 0.6, p71 - 0.2))
        if kw > 0:
            wx_, wy_ = 360 + dx, 770
            sw_ = 0.6 * kw
            whistle(p, wx_, wy_, sw_)
            blow = prog(t, p71, p71 + 0.3)
            if blow > 0 and out == 0:
                jet, up, loop = air_paths(wx_, wy_, sw_)
                dots(p, jet, t, 0.6, 6, 6)
            shake = 3 * math.sin(t * 45) * prog(t, p71 + 0.3, p71 + 0.5)
            cork_ball(p, wx_ - 30 * sw_ + shake, wy_ - 140 * sw_, 40 * sw_, col=mix(CORK, (150, 120, 92), 0.5), seed=2)
            ks = prog(t, p71 + 0.6, p71 + 0.9)
            if ks > 0:
                bx_, by_ = wx_ - 20, 575
                p.rr([bx_ - 70 * ks, by_ - 44 * ks, bx_ + 70 * ks, by_ + 44 * ks], 30, fill=WHITE)
                for j in range(3):
                    p.circle(bx_ + (j - 1) * 34 * ks, by_, 9 * ks, fill=INK)
            pill(p, 360 + dx, 965, "STUCK!", prog(t, WT(7, 12), WT(7, 12) + 0.25), bg=RED, fg=WHITE, size=54)
            cross(p, wx_ + 190, wy_ - 120, 40, prog(t, WT(7, 12) + 0.1, WT(7, 12) + 0.3), shake_t=t - WT(7, 12) - 0.1)
    if out > 0:
        dx = 1100 * (1 - out)
        with p.flat():
            p.rr([110 + dx, 450, 970 + dx, 960], 28, fill=PRINT)
            for j in range(1, 10):
                p.line([(110 + dx + j * 86, 462), (110 + dx + j * 86, 948)], mix(PRINT, PRINT_L, 0.35), 2)
            for j in range(1, 6):
                p.line([(122 + dx, 450 + j * 85), (958 + dx, 450 + j * 85)], mix(PRINT, PRINT_L, 0.35), 2)
        f = prog(t, p80 + 0.2, p81)
        blueprint_whistle(p, 520 + dx, 700, 1.05, f)
        # calendar of years
        yr = int(lerp(1976, 1987, eio(prog(t, p80 + 0.1, p82 + 0.5))))
        if p80 < t < p82 + 0.35:
            p.text((780 + dx, 530), str(yr), f2("anton", 64), YEL)
        pill(p, 300 + dx, 530, "YEARS", bump(t, p80 + 0.1, p80 + 0.4, p81 - 0.1, p81 + 0.1), bg=YEL, size=40)
        kn = prog(t, WT(8, 7), WT(8, 7) + 0.3)
        if kn > 0:
            cork_ball(p, 300 + dx, 880, 34 * eback(kn), seed=4)
            cross(p, 300 + dx, 880, 46, prog(t, WT(8, 7) + 0.2, WT(8, 7) + 0.4), shake_t=t - WT(8, 7) - 0.2)
            pill(p, 450 + dx, 880, "NO PEA", kn, bg=WHITE, size=40)
        pill(p, 540, 1060, "FOX 40", prog(t, p81, p81 + 0.3), bg=YEL, size=64)
        ks = prog(t, p82 + 0.3, p82 + 0.55)
        if ks > 0:
            s = lerp(1.8, 1.0, eo(ks))
            sx, sy = 790, 870
            p.rr([sx - 110 * s, sy - 50 * s, sx + 110 * s, sy + 50 * s], 14, outline=RED, width=8 * s)
            p.text((sx, sy + 2), "1987", f2("anton", max(8, int(76 * s))), RED)

# ---------------- scene 6: three tuned chambers ----------------
CH_Y = [610, 720, 830]
CH_COL = [YEL, ORANGE, BLUE]
CH_WL = [66, 74, 83]

@V.scene(9)
def three_chambers(p, t, L):
    a9, e9 = L(9)
    p90, p91 = P(9, 0), P(9, 1)
    k = eback(prog(t, a9 - 0.3, a9 + 0.1))
    x0 = 100 - 600 * (1 - k)
    with p.flat():
        p.rr([x0, 640, x0 + 300, 800], 40, fill=PL)
        p.rr([x0 + 240, 540, x0 + 620, 900], 60, fill=PL)
        p.rect([x0 + 20, 698, x0 + 300, 742], fill=CAV)
        for y in CH_Y:
            p.rr([x0 + 330, y - 40, x0 + 590, y + 40], 26, fill=CAV)
            p.rect([x0 + 290, y - 10, x0 + 340, y + 10], fill=CAV)
    dots(p, [(x0 + 20, 720), (x0 + 300, 720)], t, 0.8, 6, 9)
    for i, y in enumerate(CH_Y):
        kc = prog(t, a9 + 0.3 + i * 0.25, a9 + 0.6 + i * 0.25)
        if kc <= 0: continue
        dots(p, [(x0 + 340, y), (x0 + 580, y)], t + i * 0.3, 0.9, 4, 8, fill=CH_COL[i])
        pts = []
        for x in range(int(x0 + 620), int(x0 + 620 + 260 * kc), 6):
            pts.append((x, y + 22 * math.sin(2 * math.pi * (x - x0) / CH_WL[i] - t * 9)))
        if len(pts) > 1: p.line(pts, CH_COL[i], 7)
    pill(p, 540, 455, "3 TUNED CHAMBERS", bump(t, a9 + 0.3, a9 + 0.6, p91 - 0.1, p91 + 0.1), bg=WHITE, size=44)
    # all three at once
    km = prog(t, WT(9, 9), WT(9, 9) + 0.5)
    if km > 0:
        y0 = 1045
        with p.flat():
            p.rr([96, y0 - 60, 984, y0 + 60], 24, fill=(20, 30, 50))
        pts = []
        for x in range(130, int(130 + 820 * km), 5):
            v = sum(math.sin(2 * math.pi * x / wl - t * 9) for wl in CH_WL) / 3
            pts.append((x, y0 + 46 * v))
        if len(pts) > 1: p.line(pts, WHITE, 6)
        pill(p, 540, y0 - 78, "3 NOTES AT ONCE", km, bg=YEL, size=38)
    kn = prog(t, p91 + 0.1, p91 + 0.4)
    if kn > 0:
        pill(p, 500, 455, "NO MOVING PARTS", kn, bg=GREEN, size=44)
        tick(p, 830, 455, 38, prog(t, p91 + 0.5, p91 + 0.8))

# ---------------- scene 7: school sports, comments, follow ----------------
@V.scene(10, 11)
def school_and_follow(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    p100, p101, p102 = P(10, 0), P(10, 1), P(10, 2)
    gone = eio(prog(t, a11 - 0.2, a11 + 0.15))
    if gone < 1:
        dy = -1100 * gone
        k = eback(prog(t, a10 - 0.3, a10 + 0.1))
        with p.flat():
            p.rr([60, 860 + dy + 300 * (1 - k), 1000, 1150 + dy], 30, fill=GRASS)
            for j in range(4):
                y = 900 + j * 62 + dy + 300 * (1 - k)
                p.line([(80, y), (980, y)], (236, 240, 236), 4)
        sw = 0.18 * math.sin((t - a10) * 2.6)
        ax, ay = 540, 420 + dy
        wx_, wy_ = 540 + 330 * math.sin(sw), 420 + 330 * math.cos(sw) + dy
        p.line([(ax - 60, ay - 60), (wx_ - 70, wy_ - 80)], RED, 8)
        p.line([(ax + 60, ay - 60), (wx_ - 60, wy_ - 80)], RED, 8)
        whistle(p, wx_ + 110, wy_ + 40, 0.42 * k, ring=True)
        a = -math.pi / 2 + 2 * math.pi * 1.1 * (t - a10)
        bx, by = ball_xy(wx_ + 110, wy_ + 40, 0.42 * k, a)
        cork_ball(p, bx, by, 14 * k, seed=6)
        waves(p, wx_ + 110 - 46 * k, wy_ + 40 - 102 * k, t, lambda q: math.cos(2 * math.pi * (1.1 * (t - a10) - q * 0.6)), 0.45 * k)
        kb = prog(t, p101, p101 + 0.3)
        if kb > 0:
            alt = (math.sin((t - p101) * 5) + 1) / 2
            pill(p, 290, 960 + dy, "TRILL", kb * (0.9 + 0.1 * alt), bg=YEL, size=56)
            pill(p, 770, 960 + dy, "NO TRILL", kb * (0.9 + 0.1 * (1 - alt)), bg=WHITE, size=56)
            p.circle(525, 960 + dy, 38, fill=GRASS_D)
            p.text((525, 960 + dy), "OR", f2("anton", 46), WHITE)
        comment_bubble(p, 540, 1080 + dy, prog(t, p102, p102 + 0.3), t, sc0=0.42)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    if fk > 0:
        pill(p, 575, 620, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 620, fk, t, a11 + 0.05)
        p.text((540, 770), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 900), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        for i in range(5):
            x = 200 + i * 170 + 14 * math.sin(t * 3 + i)
            cork_ball(p, x, 1070 - 10 * abs(math.sin(t * 4 + i)), 30 * eback(fk), seed=10 + i)

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    a1, _ = L(1)
    out = [(0.1, "trill"), (0.05, "pop"), (2.2, "pop"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    p10, p11, p12 = P(1, 0), P(1, 1), P(1, 2)
    p20, p21, p22 = P(2, 0), P(2, 1), P(2, 2)
    out += [(p10 + 0.05, "trill"), (p11 + 0.15, "pop"), (p12 + 0.1, "trill_s")]
    to = t_out()
    out += [(p20 + 0.05, "pop"), (to, "boing"), (to + 0.5, "pop"), (p22 + 0.05, "steady")]
    p30, p31, p32 = P(3, 0), P(3, 1), P(3, 2)
    out += [(p30 + 0.3, "ding"), (p31, "whoosh"), (p32 + 0.3, "pop")]
    p40, p41, p42 = P(4, 0), P(4, 1), P(4, 2)
    out += [(p40 + 0.2, "whoosh"), (p41 + 0.2, "whoosh"), (p42, "pop"), (p42 + 0.2, "pop")]
    a5, _ = L(5); p51 = P(5, 1)
    out += [(a5 + 0.4, "pop"), (a5 + 0.95, "pop"), (p51 + 0.1, "pop"), (WT(5, 9), "pop"), (WT(5, 11) + 0.7, "trill_s"),
            (WT(5, 15), "pop"), (WT(5, 18) + 0.7, "ding")]
    p60, p61, p62, p63 = P(6, 0), P(6, 1), P(6, 2), P(6, 3)
    out += [(p60 + 0.1, "pop")] + [(p61 + 0.15 + j * 0.22 + 0.45, "drip") for j in range(4)]
    out += [(p61 + 1.5, "thud"), (p62, "whoosh"), (p63 + 0.4, "thud")]
    a7, _ = L(7); p71 = P(7, 1)
    for j in range(8):
        tb = a7 + j / 1.6
        if tb < p71 + 0.2: out.append((tb, "thud"))
    out += [(p71 + 0.05, "hiss"), (WT(7, 12), "pop"), (WT(7, 12) + 0.1, "thud")]
    p80, p81, p82 = P(8, 0), P(8, 1), P(8, 2)
    out += [(p80 + 0.1, "pop"), (WT(8, 7) + 0.2, "thud"), (p81, "pop"), (p82 + 0.35, "thud")]
    a9, _ = L(9); p91 = P(9, 1)
    out += [(a9 + 0.3, "pop"), (WT(9, 9), "chord"), (p91 + 0.1, "pop"), (p91 + 0.5, "ding")]
    a10, _ = L(10); a11, _ = L(11)
    out += [(a10 + 0.2, "trill_s"), (P(10, 1), "pop"), (P(10, 2), "pop"), (a11 + 0.05, "pop")]
    return out

if __name__ == "__main__":
    V.main()
