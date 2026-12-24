"""Episode 63 (long): What does the little mesh on your tap do? Posts 16:00 on 24 Dec 2026.
    python3 -I videos/2026-12-24-tap-aerator/make.py tts | stills ... | render videos/2026-12-24-tap-aerator.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "tap-aerator", episode=63, title="What is the *mesh* on your *tap* for?", music="pluck",
    holds={2: 0.35, 12: 0.7},
    lines=[
        "Your tap is secretly blowing bubbles.",
        "That little mesh tip mixes air into the water, which is why the stream looks white and soft.",
        "Unscrew it, and you get a clear jet that splashes more.",
        "Inside the tip, the water gets squeezed through tiny holes, so it speeds up.",
        "That fast jet drags air in with it.",
        "Then layers of mesh slow it down and mix it into a froth of water and bubbles.",
        "The bubbles make the stream fatter, so it feels just as strong, while using less water.",
        "In America, a standard bathroom tap pours about eight litres a minute. Water-saving tips cut that by thirty percent or more.",
        "Greek engineer Ellie Agneedeez was patenting tap aerators back in the nineteen-forties.",
        "By twenty ten, one company alone was making over a hundred million of them a year.",
        "And if your tap's flow goes weak, the mesh may be clogged with grit or limescale.",
        "So, is your kitchen tap white and bubbly, or crystal clear? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Your tap is secretly blowing *bubbles*.",
        "That little *mesh* tip mixes *air* into the water, which is why the stream looks *white* and soft.",
        "*Unscrew* it, and you get a *clear* jet that *splashes* more.",
        "Inside the tip, the water gets *squeezed* through tiny holes, so it *speeds* *up*.",
        "That fast jet *drags* *air* in with it.",
        "Then layers of *mesh* slow it down and mix it into a *froth* of water and bubbles.",
        "The bubbles make the stream *fatter*, so it feels just as *strong*, while using *less* *water*.",
        "In America, a standard bathroom tap pours about *8* *litres* a minute. Water-saving tips cut that by *30%* or more.",
        "Greek engineer Elie *Aghnides* was patenting tap aerators back in the *1940s*.",
        "By *2010*, one company alone was making over *100* *million* of them a year.",
        "And if your tap's flow goes *weak*, the mesh may be *clogged* with grit or *limescale*.",
        "So, is your kitchen tap *white* and bubbly, or crystal *clear*? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

import random

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(63)
    if kind == "fizz":                      # bubbly hiss of an aerated stream
        n = int(1.2 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(4) / 4, "same")
        crackle = np.zeros(n)
        for j in rng.integers(0, n - 200, 90):
            crackle[j:j + 60] += np.sin(2 * np.pi * rng.uniform(1800, 3600) * np.arange(60) / sr) * np.exp(-np.arange(60) / 12)
        return (0.18 * hi + 0.25 * crackle) * np.sin(np.pi * tt / 1.2) ** 0.5
    if kind == "splash":
        n = int(0.5 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        lo = np.convolve(noise, np.ones(8) / 8, "same")
        return 0.7 * lo * np.minimum(1, tt / 0.01) * np.exp(-tt / 0.14)
    if kind == "click":
        n = int(0.05 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(3) / 3, "same")
        return 0.5 * hi * np.exp(-tt / 0.004) + 0.25 * np.sin(2 * np.pi * 2600 * tt) * np.exp(-tt / 0.01)
    if kind == "squeak":                    # metal thread turning
        n = int(0.5 * sr); tt = np.arange(n) / sr
        f = 1300 + 300 * np.sin(2 * np.pi * 6 * tt)
        return 0.16 * np.sin(2 * np.pi * np.cumsum(f) / sr) * (0.5 + 0.5 * np.sin(2 * np.pi * 18 * tt)) * np.sin(np.pi * tt / 0.5)
    if kind == "drip":
        n = int(0.18 * sr); tt = np.arange(n) / sr
        f = 700 + 900 * (1 - np.exp(-tt * 40))
        return 0.45 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.minimum(1, tt / 0.003) * np.exp(-tt / 0.04)
    if kind == "tick":
        n = int(0.03 * sr); tt = np.arange(n) / sr
        return 0.3 * np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt / 0.004)
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- helpers ----------------
_WT = []
def WT(i, w):
    """Start time of word w (0-based) of display line i, as the captions time it."""
    if not _WT:
        chunks = K.build_chunks(V.display, V.timing["lines"], V.timing["total"])
        flat = [wt for c in chunks for wt in c[3]]
        k = 0
        for dsp in V.display:
            n = len(dsp.split())
            _WT.append([a for a, b in flat[k:k + n]]); k += n
    return _WT[i][min(w, len(_WT[i]) - 1)]

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def ring(p, cx, cy, r, k, t, col=YEL, w=8):
    if k <= 0: return
    p.circle(cx, cy, r + 6 * pulse(t, 0.7), outline=col, width=max(1, w * clamp(k)))

def label(p, x, y, s, size=26, col=MUTED, anchor="mm", kind="dm"):
    p.text((x, y), s, f2(kind, size), col, anchor=anchor)

def darrow(p, a, b, col, w=10, head=28, k=1.0):
    if k <= 0: return
    e = eo(clamp(k))
    bb = (lerp(a[0], b[0], e), lerp(a[1], b[1], e))
    p.arrow(a, bb, col, width=w, head=head * min(1.0, e * 1.5) + 1)

def dashed(p, a, b, col, w=4, dash=14, gap=10, k=1.0):
    if k <= 0: return
    L_ = math.dist(a, b) * clamp(k)
    if L_ < 1: return
    ux, uy = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
    d = 0.0
    while d < L_:
        e = min(L_, d + dash)
        p.line([(a[0] + ux * d, a[1] + uy * d), (a[0] + ux * e, a[1] + uy * e)], col, w)
        d += dash + gap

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

def curved_arrow(p, cx, cy, r, a0, a1, col, w=8, k=1.0):
    if k <= 0: return
    e = eo(clamp(k))
    a1 = a0 + (a1 - a0) * e
    n = max(2, int(abs(a1 - a0) / 8) + 2)
    pts = [(cx + r * math.cos(math.radians(lerp(a0, a1, j / (n - 1)))), cy + r * math.sin(math.radians(lerp(a0, a1, j / (n - 1))))) for j in range(n)]
    p.line(pts, col, w)
    if e > 0.3:
        a = math.radians(a1); sgn = 1 if a1 > a0 else -1
        tx, ty = -math.sin(a) * sgn, math.cos(a) * sgn
        bx, by = pts[-1]
        hd = 24
        p.poly([(bx + tx * hd, by + ty * hd), (bx - ty * hd * .6, by + tx * hd * .6), (bx + ty * hd * .6, by - tx * hd * .6)], col)

# ---------------- colours ----------------
STEEL, STEEL_D, STEEL_L = (198, 205, 216), (112, 122, 138), (240, 244, 248)
WATER, WATER_L, WATER_H = (90, 170, 255), (150, 205, 255), (225, 242, 255)
FOAM_BG, BUB, BUB_O = (205, 228, 250), (250, 253, 255), (140, 185, 232)
TOPC, SINK_D, POOL = (66, 82, 108), (26, 34, 50), (60, 96, 140)
LIME = (232, 228, 214)
GRIT = (150, 112, 80)

# ---------------- water ----------------
def foam_stream(p, x, y0, y1, w, t, seed=0, speed=300, wob=True):
    """White, bubbly aerated stream from y0 down to y1."""
    if y1 <= y0 + 2: return
    with p.flat():
        p.rr([x - w / 2, y0, x + w / 2, y1], min(w / 2, 12), fill=FOAM_BG)
    rng = random.Random(seed)
    n = int((y1 - y0) / 8 * w / 56)
    span = y1 - y0
    for i in range(n):
        bx = rng.uniform(-w / 2 + 7, w / 2 - 7); r = rng.uniform(3.0, 7.5); ph = rng.random()
        yy = y0 + ((ph * span + t * speed * rng.uniform(0.85, 1.15)) % span)
        xx = x + bx + (2.5 * math.sin(t * 9 + i) if wob else 0)
        p.circle(xx, yy, r, fill=BUB, outline=BUB_O, width=1.5)

def clear_jet(p, x, y0, y1, w, t):
    """Clear, glassy stream with no air."""
    if y1 <= y0 + 2: return
    with p.flat():
        p.rect([x - w / 2, y0, x + w / 2, y1], fill=WATER_L)
        p.line([(x - w * 0.22, y0), (x - w * 0.22, y1)], WATER_H, max(2, w * 0.16))
        for k in range(int((y1 - y0) / 70) + 1):
            yy = y0 + ((k * 70 + t * 520) % max(1, y1 - y0))
            p.line([(x - w / 2, yy), (x + w / 2, yy + 5)], (118, 184, 250), 3)

def splash(p, x, y, t, k=1.0, n=28, seed=3, spread=80):
    if k <= 0: return
    rng = random.Random(seed)
    for i in range(n):
        a = math.radians(rng.uniform(-spread, spread)); v = rng.uniform(420, 760); ph = rng.random(); per = rng.uniform(0.5, 0.8)
        u = (t / per + ph) % 1.0
        tt = u * per
        dx = math.sin(a) * v * tt; dy = -math.cos(a) * v * tt + 1700 * tt * tt
        if dy > 15: continue
        r = rng.uniform(7, 13) * k * (1 - 0.4 * u)
        p.circle(x + dx, y + dy, r, fill=WATER_L)

def foam_puddle(p, x, y, w, t, k=1.0):
    if k <= 0: return
    p.ell([x - w / 2, y - 14 * k, x + w / 2, y + 14 * k], fill=FOAM_BG)
    for i in range(7):
        bx = x + (i - 3) * w / 8 + 4 * math.sin(t * 3 + i)
        r = (5 + 3 * math.sin(t * 5 + i * 1.7)) * k
        p.circle(bx, y - 4, max(1, r), fill=BUB, outline=BUB_O, width=1.5)

# ---------------- the tap ----------------
def tap_pts(ox, oy, s):
    X = lambda x: ox + x * s
    Y = lambda y: oy + y * s
    pts = [(X(0), Y(-6)), (X(0), Y(-50))]
    for j in range(1, 19):
        a = math.radians(180 - j * 10)
        pts.append((X(150 + 150 * math.cos(a)), Y(-50 - 150 * math.sin(a))))
    pts.append((X(300), Y(365)))
    return pts

def tap(p, ox, oy, s=1.0, tip=True, tip_dx=0.0, tip_dy=0.0, spin=0.0, glow=0.0, t=0.0):
    """Gooseneck tap whose outlet (where the tip screws on) is at (ox, oy). Returns the outlet bottom."""
    X = lambda x: ox + x * s
    Y = lambda y: oy + y * s
    pts = tap_pts(ox, oy, s)
    p.rr([X(236), Y(350), X(364), Y(374)], 10 * s, fill=STEEL_D)
    p.line([(X(300), Y(70)), (X(410), Y(30))], STEEL_D, 28 * s)
    p.circle(X(410), Y(30), 16 * s, fill=STEEL)
    p.line(pts, STEEL_D, 62 * s)
    p.line(pts, STEEL, 48 * s)
    p.line([(x - 11 * s, y - 6 * s) for x, y in pts[2:-1]], STEEL_L, 9 * s)
    p.line([(X(300) - 11 * s, Y(-50)), (X(300) - 11 * s, Y(350))], STEEL_L, 9 * s)
    p.rr([X(-36), Y(-16), X(36), Y(4)], 6 * s, fill=STEEL_D)
    if tip:
        tip_part(p, X(0) + tip_dx, Y(4) + tip_dy, s, spin, glow, t)
        return X(0) + tip_dx, Y(56) + tip_dy
    return X(0), Y(4)

def tip_part(p, cx, top, s=1.0, spin=0.0, glow=0.0, t=0.0):
    """The aerator: a short chrome cylinder with a mesh face at the bottom."""
    if glow > 0:
        p.rr([cx - (40 + 8 * glow) * s, top - 6 * glow * s, cx + (40 + 8 * glow) * s, top + (56 + 6 * glow) * s], 12 * s, fill=(255, 226, 120))
    p.rr([cx - 34 * s, top, cx + 34 * s, top + 52 * s], 7 * s, fill=STEEL)
    for k in range(7):
        xx = -30 + ((k * 11 + spin * 70) % 66)
        p.line([(cx + xx * s, top + 5 * s), (cx + xx * s, top + 30 * s)], STEEL_D, 3 * s)
    p.rr([cx - 34 * s, top + 34 * s, cx + 34 * s, top + 52 * s], 5 * s, fill=(160, 168, 182))
    p.rect([cx - 26 * s, top + 46 * s, cx + 26 * s, top + 56 * s], fill=(66, 76, 92))
    for k in range(6):
        p.circle(cx + (-21 + k * 8.4) * s, top + 51 * s, 2 * s, fill=(170, 182, 198))

def counter(p, x0=90, x1=990, top=1010, b0=330, b1=750, bottom=1130):
    p.rect([x0, top, x1, top + 34], fill=TOPC)
    p.poly([(b0, top), (b1, top), (b1 - 30, bottom), (b0 + 30, bottom)], SINK_D)
    p.line([(b0 - 6, top), (b1 + 6, top)], EDGE, 5)

# ---------------- asks (comment + follow), top slot ----------------
TOP = 362
ASK = (4.5, 8.5)
FOLLOW = (9.0, 12.9)
QTEXT = "IS YOUR TAP WHITE OR CLEAR?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.34)
        pill(p, 580, TOP, QTEXT, kq, bg=WHITE, size=32)
    kf_ = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf_ > 0:
        pill(p, 580, TOP, "FOLLOW FOR ONE EVERYDAY THING A DAY", kf_, bg=WHITE, size=30)
        plus_button(p, 112, TOP, kf_, t, FOLLOW[0])

# ---------------- scene 0: the bubbly stream, then the tip comes off ----------------
OX, OY = 540, 640
POOL_Y = 1108
MAG = (200, 790, 118)

def magnifier(p, k, t, bubbles=True):
    if k <= 0: return
    cx, cy, r = MAG
    r *= eback(clamp(k))
    p.line([(cx + r * 0.7, cy + r * 0.45), (OX - 34, 880)], STEEL_D, 8)
    p.circle(cx, cy, r + 12, fill=STEEL_D)
    with p.flat():
        p.circle(cx, cy, r, fill=FOAM_BG if bubbles else WATER_L)
    if bubbles:
        rng = random.Random(9)
        for i in range(26):
            ang = rng.uniform(0, 2 * math.pi); d = math.sqrt(rng.random()) * (r - 24)
            bx = cx + math.cos(ang) * d
            by0 = cy + math.sin(ang) * d
            by = cy - r + 20 + ((by0 - (cy - r) + t * 90) % max(1, 2 * r - 40))
            rr_ = rng.uniform(8, 20) * clamp(k)
            if math.dist((bx, by), (cx, cy)) < r - rr_ - 4:
                p.circle(bx, by, rr_, fill=BUB, outline=BUB_O, width=3)
    p.circle(cx, cy, r + 12, outline=STEEL, width=8)

@V.scene(0, 2)
def hook(p, t, L):
    a1, e1 = L(1); a2, e2 = L(2)
    t_un = WT(2, 0)
    spin = eio(prog(t, t_un, t_un + 0.7)) * 3.0
    off = eio(prog(t, t_un + 0.55, t_un + 1.05))
    tip_dx, tip_dy = 170 * off, 190 * off + 20 * math.sin(t * 2.5) * off
    clear = t > t_un + 0.6
    counter(p)
    p.ell([400, POOL_Y - 14, 680, POOL_Y + 16], fill=POOL)
    glow = bump(t, WT(1, 2) - 0.1, WT(1, 2) + 0.15, WT(1, 4), WT(1, 4) + 0.3)
    # stream first (behind the tap), then the tap
    if not clear:
        foam_stream(p, OX, OY + 52, POOL_Y, 58, t)
        foam_puddle(p, OX, POOL_Y - 4, 130, t)
    else:
        kj = prog(t, t_un + 0.6, t_un + 0.8)
        clear_jet(p, OX, OY + 4, lerp(OY + 4, POOL_Y, kj), 32, t)
        splash(p, OX, POOL_Y - 6, t, k=prog(t, t_un + 0.75, t_un + 1.0))
    tap(p, OX, OY, 1.0, tip=False)
    if t < t_un + 0.55:
        tip_part(p, OX, OY + 4, 1.0, spin, glow, t)
    else:
        tip_part(p, OX + tip_dx, OY + 4 + tip_dy, 1.0, spin + 0.6 * math.sin(t * 2), 0.0, t)
    # hook: magnifier on the bubbles
    km = prog(t, 0.25, 0.6) * (1 - prog(t, a2 - 0.1, a2 + 0.2))
    magnifier(p, km, t)
    pill(p, MAG[0], 952, "AIR BUBBLES!", prog(t, WT(0, 5) - 0.1, WT(0, 5) + 0.2) * (1 - prog(t, a2 - 0.1, a2 + 0.15)), size=32)
    for i in range(3):
        tb = 0.5 + i * 0.35
        if t > tb and t < a2:
            sparkle(p, OX + (-60, 70, -50)[i], 760 + i * 90, 18 * eback(prog(t, tb, tb + 0.3)) * (0.6 + 0.4 * pulse(t + i, 0.8)), fill=WHITE)
    # line 1: the mesh tip mixes in air
    km1 = prog(t, WT(1, 2) - 0.1, WT(1, 2) + 0.2) * (1 - prog(t, t_un - 0.2, t_un))
    ring(p, OX, OY + 30, 62, km1, t)
    pill(p, 200, 560, "MESH TIP", km1, size=34)
    dashed(p, (290, 574), (OX - 56, OY + 22), YEL, k=km1)
    ka = prog(t, WT(1, 5) - 0.1, WT(1, 5) + 0.2) * (1 - prog(t, t_un - 0.2, t_un))
    if ka > 0:
        for side in (-1, 1):
            for j in range(4):
                u = ((t - WT(1, 5)) * 0.9 + j / 4) % 1.0
                x = OX + side * lerp(150, 30, eio(u))
                y = OY + lerp(10, 34, u)
                p.circle(x, y, 9 * (1 - 0.5 * u) * clamp(ka), fill=WHITE, outline=BUB_O, width=2)
        pill(p, 700, 650, "AIR IN", ka, bg=WHITE, size=30)
    kw = prog(t, WT(1, 15) - 0.1, WT(1, 15) + 0.2) * (1 - prog(t, t_un - 0.2, t_un))
    pill(p, 200, 1090, "WHITE & SOFT", kw, bg=GREEN, size=32)
    tick(p, 330 + 50, 1090, 0, 0)
    # line 2: unscrew it
    ku = prog(t, t_un - 0.1, t_un + 0.15) * (1 - prog(t, t_un + 1.1, t_un + 1.4))
    curved_arrow(p, OX, OY + 30, 78, 200, 340, YEL, w=8, k=ku)
    pill(p, 200, 560, "TIP OFF", prog(t, t_un, t_un + 0.25) * (1 - prog(t, WT(2, 6) - 0.2, WT(2, 6))), bg=YEL, size=34)
    kc = prog(t, WT(2, 6) - 0.1, WT(2, 6) + 0.2)
    pill(p, 200, 560, "CLEAR JET", kc, bg=WATER_L, size=34)
    ks = prog(t, WT(2, 9) - 0.1, WT(2, 9) + 0.2)
    pill(p, 200, 1090, "SPLASH!", ks, bg=RED, fg=WHITE, size=36)
    cross(p, 860 - 0, 1090, 0, 0)
    if t > t_un + 1.1:
        label(p, OX + tip_dx, OY + tip_dy + 100, "NO TIP", 26, MUTED)
    early_asks(p, t)

# ---------------- scene 1: inside the tip ----------------
HX0, HX1 = 310, 730                 # housing outer walls
WALL = 30
IX0, IX1 = HX0 + WALL, HX1 - WALL    # interior
HT, HB = 440, 1060
PLATE = 540
HOLES = [390, 465, 540, 615, 690]
SLOT = (606, 656)
MESH = [745, 815, 885]
GAUGE = (880, 820, 82)

def gauge(p, val, t, k=1.0):
    if k <= 0: return
    cx, cy, r = GAUGE
    r *= eback(clamp(k))
    p.circle(cx, cy, r + 8, fill=STEEL_D)
    p.circle(cx, cy, r, fill=(236, 240, 246))
    for j in range(7):
        a = math.radians(150 + j * 40)
        p.line([(cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78), (cx + math.cos(a) * r * 0.92, cy + math.sin(a) * r * 0.92)], INK, 4)
    p.arc([cx - r * 0.86, cy - r * 0.86, cx + r * 0.86, cy + r * 0.86], 330, 30, RED, 8)
    a = math.radians(150 + 240 * clamp(val) + 3 * math.sin(t * 20) * clamp(val))
    p.line([(cx, cy), (cx + math.cos(a) * r * 0.72, cy + math.sin(a) * r * 0.72)], RED, 7)
    p.circle(cx, cy, 10, fill=INK)
    label(p, cx, cy - r - 30, "SPEED", 26, WHITE)

@V.scene(3, 5)
def inside(p, t, L):
    a3, e3 = L(3); a4, e4 = L(4); a5, e5 = L(5)
    kin = eo(prog(t, a3 - 0.3, a3 + 0.3))
    # incoming pipe from the tap
    p.rect([400, 400, 640, HT], fill=STEEL_D)
    label(p, 520, 420, "FROM THE TAP", 22, INK)
    # interior
    p.rect([IX0, HT, IX1, HB], fill=(20, 28, 42))
    # slow water above the plate
    with p.flat():
        p.rect([IX0, HT + 4, IX1, PLATE], fill=(40, 90, 150))
    rng = random.Random(4)
    for i in range(22):
        x = rng.uniform(IX0 + 14, IX1 - 14); ph = rng.random()
        y = HT + 10 + ((ph * (PLATE - HT - 20) + t * 40) % (PLATE - HT - 20))
        p.circle(x, y, 9, fill=WATER)
    # the plate with holes
    p.rect([IX0, PLATE, IX1, PLATE + 30], fill=STEEL)
    for hx in HOLES:
        p.rect([hx - 9, PLATE, hx + 9, PLATE + 30], fill=WATER)
    # fast jets below the holes
    kj = prog(t, WT(3, 12) - 0.3, WT(3, 12))
    jet_end = lerp(PLATE + 30, MESH[0] - 6, max(kj, 0.35))
    for hx in HOLES:
        p.line([(hx, PLATE + 30), (hx, jet_end)], WATER, 12)
        for j in range(3):
            yy = PLATE + 30 + ((j * 60 + t * 700) % max(1, jet_end - PLATE - 30))
            p.line([(hx, yy), (hx, min(jet_end, yy + 22))], WATER_H, 5)
    # air slots in both walls + air drawn in
    ka = prog(t, WT(4, 3) - 0.3, WT(4, 3))
    for x0, x1 in ((HX0, IX0), (IX1, HX1)):
        p.rect([x0, HT, x1, SLOT[0]], fill=STEEL)
        p.rect([x0, SLOT[1], x1, HB], fill=STEEL)
    p.rect([HX0 - 6, HB - 20, HX1 + 6, HB + 8], fill=STEEL_D)
    if ka > 0:
        for side in (-1, 1):
            for j in range(6):
                u = ((t - WT(4, 3)) * 0.8 + j / 6) % 1.0
                xs = 140 if side < 0 else 960
                xe = HOLES[0] - 30 if side < 0 else HOLES[-1] + 30
                if u < 0.6:
                    x = lerp(xs, xe, eio(u / 0.6)); y = (SLOT[0] + SLOT[1]) / 2
                else:
                    x = xe + side * -20 * (u - 0.6); y = lerp((SLOT[0] + SLOT[1]) / 2, MESH[0] - 10, (u - 0.6) / 0.4)
                p.circle(x, y, 11 * clamp(ka), fill=WHITE, outline=BUB_O, width=2)
        darrow(p, (90, 560), (HX0 - 20, 600), WHITE, w=8, head=22, k=ka)
        pill(p, 175, 520, "AIR IN", ka, bg=WHITE, size=32)
    # mesh layers
    km = prog(t, WT(5, 3) - 0.3, WT(5, 3))
    for j, my in enumerate(MESH):
        kk = prog(t, WT(5, 3) - 0.3 + j * 0.12, WT(5, 3) + j * 0.12)
        col = YEL if kk > 0 and t < WT(5, 6) else (176, 188, 204)
        p.line([(IX0, my), (IX1, my)], col, 6)
        for x in range(IX0 + 8, IX1, 18):
            p.line([(x, my - 7), (x, my + 7)], col, 3)
    # froth below the mesh
    kf_ = max(0.25, prog(t, WT(5, 12) - 0.4, WT(5, 12)))
    rng = random.Random(8)
    for i in range(int(60 * kf_)):
        x = rng.uniform(IX0 + 12, IX1 - 12); ph = rng.random(); air = rng.random() < 0.5
        y = MESH[-1] + 14 + ((ph * (HB - MESH[-1] - 34) + t * 70) % (HB - MESH[-1] - 34))
        if air: p.circle(x, y, rng.uniform(6, 11), fill=BUB, outline=BUB_O, width=2)
        else: p.circle(x, y, rng.uniform(6, 10), fill=WATER)
    foam_stream(p, 540, HB + 8, 1148, 110, t, seed=2, speed=200)
    # labels
    pill(p, 540, 486, "SQUEEZED", prog(t, WT(3, 6) - 0.1, WT(3, 6) + 0.2) * (1 - prog(t, a4 - 0.2, a4)), bg=YEL, size=34)
    for hx in HOLES:
        ring(p, hx, PLATE + 15, 22, bump(t, WT(3, 9), WT(3, 9) + 0.2, a4 - 0.2, a4), t, w=5)
    pill(p, 540, 680, "FAST!", prog(t, WT(3, 12) - 0.1, WT(3, 12) + 0.2) * (1 - prog(t, WT(4, 3) - 0.2, WT(4, 3))), bg=ORANGE, size=36)
    speed = lerp(0.2, 0.95, eio(prog(t, WT(3, 12) - 0.3, WT(3, 12) + 0.3)))
    speed = lerp(speed, 0.3, eio(prog(t, WT(5, 4), WT(5, 6) + 0.3)))
    gauge(p, speed, t, prog(t, WT(3, 12) - 0.4, WT(3, 12) - 0.1))
    pill(p, GAUGE[0], GAUGE[1] + 130, "SLOWS", prog(t, WT(5, 4), WT(5, 4) + 0.3), bg=GREEN, size=30)
    pill(p, 175, 815, "MESH", km, bg=YEL, size=32)
    darrow(p, (240, 815), (IX0 + 10, 815), YEL, w=8, head=22, k=km)
    pill(p, 175, 960, "FROTH", prog(t, WT(5, 12) - 0.1, WT(5, 12) + 0.2), bg=WHITE, size=32)
    darrow(p, (240, 960), (IX0 + 10, 960), WHITE, w=8, head=22, k=prog(t, WT(5, 12), WT(5, 12) + 0.3))

# ---------------- scene 2: fatter stream, less water ----------------
def drop_icon(p, cx, cy, r, col=WATER):
    p.poly([(cx, cy - r * 1.7), (cx - r * 0.86, cy - r * 0.5), (cx + r * 0.86, cy - r * 0.5)], col)
    p.circle(cx, cy, r, fill=col)
    p.circle(cx - r * 0.35, cy - r * 0.2, r * 0.22, fill=WATER_H)

@V.scene(6)
def fatter(p, t, L):
    a6, e6 = L(6)
    LX, RX, TY, BY = 290, 790, 470, 1040
    for x in (LX, RX):
        p.rect([x - 70, TY - 70, x + 70, TY - 10], fill=STEEL_D)
        if x == RX: tip_part(p, x, TY - 12, 1.0, 0, 0, t)
        else: p.rr([x - 30, TY - 12, x + 30, TY + 44], 6, fill=STEEL)
        p.rect([x - 150, BY, x + 150, BY + 26], fill=TOPC)
    clear_jet(p, LX, TY + 44, BY, 46, t)
    splash(p, LX, BY - 4, t, k=0.7, n=12, seed=5)
    foam_stream(p, RX, TY + 44, BY, 108, t, seed=6)
    foam_puddle(p, RX, BY - 4, 180, t)
    label(p, LX, TY - 100, "WATER ONLY", 30, WHITE)
    label(p, RX, TY - 100, "WATER + AIR", 30, YEL)
    kf_ = prog(t, WT(6, 5) - 0.1, WT(6, 5) + 0.25)
    if kf_ > 0:
        w = 54 + 30 * pulse(t, 0.6) * 0
        darrow(p, (RX, 760), (RX - 100, 760), YEL, w=8, head=22, k=kf_)
        darrow(p, (RX, 760), (RX + 100, 760), YEL, w=8, head=22, k=kf_)
        pill(p, RX, 840, "FATTER", kf_, bg=YEL, size=34)
    ks = prog(t, WT(6, 11) - 0.1, WT(6, 11) + 0.2)
    pill(p, 540, 1110, "FEELS AS STRONG", ks, bg=GREEN, size=34)
    kl = prog(t, WT(6, 14) - 0.2, WT(6, 14) + 0.3)
    r = lerp(52, 30, eio(kl))
    drop_icon(p, 540, 640, r * eback(prog(t, a6 - 0.2, a6 + 0.3)))
    if kl > 0:
        pill(p, 540, 740, "LESS WATER", kl, bg=WATER_L, size=30)
        darrow(p, (540, 520), (540, 580), WHITE, w=6, head=18, k=kl)

# ---------------- scene 3: litres a minute ----------------
def bucket(p, cx, top, bot, fill_k, t, col=WATER):
    w0, w1 = 120, 95
    p.poly([(cx - w0, top), (cx + w0, top), (cx + w1, bot), (cx - w1, bot)], (52, 66, 88))
    if fill_k > 0:
        lvl = lerp(bot, top + 8, clamp(fill_k))
        ww = lerp(w1, w0, (bot - lvl) / (bot - top)) - 8
        p.poly([(cx - ww, lvl), (cx + ww, lvl), (cx + w1 - 8, bot - 6), (cx - w1 + 8, bot - 6)], col)
        p.line([(cx - ww, lvl), (cx + ww, lvl + 2 * math.sin(t * 6))], WATER_H, 4)
    p.line([(cx - w0, top), (cx - w1, bot), (cx + w1, bot), (cx + w0, top)], STEEL, 8)
    p.arc([cx - w0, top - 70, cx + w0, top + 70], 180, 360, STEEL_D, 6)

@V.scene(7)
def litres(p, t, L):
    a7, e7 = L(7)
    t8, t30 = WT(7, 8), WT(7, 17)
    pill(p, 540, 420, "IN AMERICA", prog(t, a7, a7 + 0.3), bg=WHITE, size=34)
    k_run = prog(t, a7 + 0.3, t8 + 1.6)
    BX = (300, 780)
    for i, (cx, full, w) in enumerate(((BX[0], 0.83, 40), (BX[1], 0.57, 26))):
        p.rect([cx - 60, 480, cx + 60, 530], fill=STEEL_D)
        tip_part(p, cx, 528, 0.9, 0, 0, t)
        if 0 < k_run < 1:
            clear_jet(p, cx, 578, 960, w, t) if False else foam_stream(p, cx, 578, lerp(960, 700 + 260 * (1 - full * k_run), 0), w + 14, t, seed=10 + i)
        bucket(p, cx, 700, 1000, full * eio(k_run), t)
    # stopwatch
    sx, sy, sr = 540, 640, 74
    ks = prog(t, a7 + 0.1, a7 + 0.4) * (1 - prog(t, t30 - 0.35, t30 - 0.1))
    if ks > 0:
        r = sr * eback(ks)
        p.rect([sx - 12, sy - r - 26, sx + 12, sy - r], fill=STEEL_D)
        p.circle(sx, sy, r + 8, fill=STEEL_D)
        p.circle(sx, sy, r, fill=WHITE)
        a = -math.pi / 2 + 2 * math.pi * k_run
        p.line([(sx, sy), (sx + math.cos(a) * r * 0.8, sy + math.sin(a) * r * 0.8)], RED, 6)
        p.circle(sx, sy, 8, fill=INK)
        label(p, sx, sy + r + 34, "1 MINUTE", 28, WHITE)
    for cx, val, name, t0 in ((BX[0], "8.3 L", "STANDARD", t8), (BX[1], "5.7 L", "WATER-SAVING", t30 - 0.6)):
        k = prog(t, t0 - 0.1, t0 + 0.3)
        if k > 0:
            p.text((cx, 1060), val, f2("anton", int(70 * eback(k)) + 1), YEL if name == "STANDARD" else GREEN)
            label(p, cx, 1120, name, 26, WHITE)
    kp = prog(t, t30 - 0.1, t30 + 0.3)
    if kp > 0:
        p.text((540, 630), "-30%", f2("anton", int(120 * eback(kp)) + 1), GREEN)
        label(p, 540, 712, "OR MORE", 28, WHITE)

# ---------------- scene 4: 1940s patent, 100 million a year ----------------
def greek_flag(p, x, y, w, k=1.0):
    if k <= 0: return
    w *= eback(clamp(k)); h = w * 2 / 3
    BL = (13, 94, 175)
    for i in range(9):
        p.rect([x, y + i * h / 9, x + w, y + (i + 1) * h / 9], fill=BL if i % 2 == 0 else WHITE)
    c = h * 5 / 9
    p.rect([x, y, x + c, y + c], fill=BL)
    p.rect([x + c * 0.4, y, x + c * 0.6, y + c], fill=WHITE)
    p.rect([x, y + c * 0.4, x + c, y + c * 0.6], fill=WHITE)

def mini_cutaway(p, cx, cy, s, t):
    x0, x1, y0, y1 = cx - 90 * s, cx + 90 * s, cy - 120 * s, cy + 120 * s
    p.rect([x0, y0, x1, y1], outline=(40, 70, 120), width=4 * s)
    p.line([(x0, cy - 60 * s), (x1, cy - 60 * s)], (40, 70, 120), 5 * s)
    for j in range(3):
        yy = cy + (10 + j * 30) * s
        dashed(p, (x0 + 6, yy), (x1 - 6, yy), (40, 70, 120), w=3 * s, dash=8 * s, gap=6 * s)
    for side in (-1, 1):
        darrow(p, (cx + side * 150 * s, cy - 30 * s), (cx + side * 96 * s, cy - 30 * s), (40, 70, 120), w=4 * s, head=14 * s)
    for j in range(5):
        yy = y1 + 10 * s + ((j * 18 + t * 60) % 80) * s
        p.circle(cx + 12 * math.sin(j * 2.1) * s, yy, 6 * s, outline=(40, 70, 120), width=3 * s)

@V.scene(8, 9)
def history(p, t, L):
    a8, e8 = L(8); a9, e9 = L(9)
    kc = eback(prog(t, a8 - 0.1, a8 + 0.35))
    shrink = eio(prog(t, a9 - 0.1, a9 + 0.5))
    sc = lerp(1.0, 0.5, shrink) * kc
    cx, cy = lerp(540, 300, shrink), lerp(700, 470, shrink)
    if sc > 0.02:
        w, h = 700 * sc, 520 * sc
        p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 26 * sc, fill=(238, 232, 214), shadow=True)
        p.text((cx, cy - h / 2 + 50 * sc), "U.S. PATENT", f2("anton", max(8, int(52 * sc))), (40, 70, 120))
        p.line([(cx - w / 2 + 40 * sc, cy - h / 2 + 90 * sc), (cx + w / 2 - 40 * sc, cy - h / 2 + 90 * sc)], (40, 70, 120), max(1, 3 * sc))
        mini_cutaway(p, cx - 170 * sc, cy + 40 * sc, sc, t)
        if t > WT(8, 2) - 0.1 or shrink > 0:
            k = prog(t, WT(8, 2) - 0.1, WT(8, 2) + 0.2)
            p.text((cx + 120 * sc, cy - 50 * sc), "ELIE", f2("anton", max(8, int(60 * sc * eback(k)) + 1)), INK)
            p.text((cx + 120 * sc, cy + 20 * sc), "AGHNIDES", f2("anton", max(8, int(60 * sc * eback(k)) + 1)), INK)
        if t > WT(8, 0) - 0.1:
            greek_flag(p, cx + 50 * sc, cy + 80 * sc, 140 * sc, prog(t, WT(8, 0) - 0.1, WT(8, 0) + 0.25))
            p.text((cx + 120 * sc, cy + 210 * sc), "GREEK ENGINEER", f2("dm", max(8, int(26 * sc))), (40, 70, 120))
        if t > WT(8, 5) - 0.1 and shrink < 0.5:
            k = prog(t, WT(8, 5) - 0.1, WT(8, 5) + 0.3)
            r = 70 * sc * eback(k)
            p.circle(cx + w / 2 - 70 * sc, cy - h / 2 + 50 * sc, r, outline=RED, width=max(1, 6 * sc))
            p.text((cx + w / 2 - 70 * sc, cy - h / 2 + 50 * sc), "1940s", f2("anton", max(8, int(34 * sc * eback(k)) + 1)), RED)
    k40 = prog(t, WT(8, 11) - 0.2, WT(8, 11) + 0.2) * (1 - shrink)
    if k40 > 0:
        big_number(p, t, WT(8, 11) - 0.2, 1940, cx=540, cy=1060, size=150, start=1940, dur=0.3, fmt="{}s")
    # line 9: over a hundred million a year
    if t > a9:
        k = prog(t, WT(9, 8) - 0.4, WT(9, 8) + 0.6)
        v = int(lerp(1, 100, eo(k)))
        if k > 0:
            p.text((690, 440), f"{v} MILLION+", f2("anton", int(84 * eback(prog(t, WT(9, 8) - 0.4, WT(9, 8) - 0.1))) + 1), YEL)
            label(p, 690, 510, "AERATORS A YEAR", 32, WHITE)
        pill(p, 690, 580, "ONE MAKER · BY 2010", prog(t, WT(9, 1), WT(9, 1) + 0.3), bg=WHITE, size=28)
        # mini aerators raining into a pile
        rng = random.Random(21)
        for i in range(70):
            t0 = a9 + 0.3 + i * 0.06
            if t < t0: continue
            x = rng.uniform(140, 940); ylan = 1130 - (i // 14) * 26 - rng.uniform(0, 14) - 12 * math.exp(-((x - 540) / 260) ** 2) * (i // 14)
            u = eo(prog(t, t0, t0 + 0.45)) if False else min(1.0, ((t - t0) / 0.45) ** 2)
            y = lerp(640, ylan, u)
            s = 0.5
            p.rr([x - 30 * s, y - 24 * s, x + 30 * s, y + 24 * s], 5, fill=STEEL)
            p.rect([x - 24 * s, y + 12 * s, x + 24 * s, y + 22 * s], fill=(66, 76, 92))
            for j in range(3):
                p.line([(x + (-14 + j * 14) * s, y - 18 * s), (x + (-14 + j * 14) * s, y + 4 * s)], STEEL_D, 2)

# ---------------- scene 5: clogged mesh ----------------
@V.scene(10)
def clogged(p, t, L):
    a10, e10 = L(10)
    cx, cy, R = 540, 620, 215
    k0 = eback(prog(t, a10 - 0.3, a10 + 0.2))
    r = R * k0
    if r > 2:
        p.circle(cx, cy, r + 26, fill=STEEL_D)
        p.circle(cx, cy, r + 14, fill=STEEL)
        p.circle(cx, cy, r, fill=(30, 40, 56))
        step = 30
        for g in range(-8, 9):
            d = g * step * k0
            if abs(d) >= r: continue
            hh = math.sqrt(r * r - d * d)
            p.line([(cx + d, cy - hh), (cx + d, cy + hh)], (150, 162, 180), 4)
            p.line([(cx - hh, cy + d), (cx + hh, cy + d)], (150, 162, 180), 4)
        label(p, cx, cy - R - 60, "FRONT OF THE TIP", 26, MUTED)
    tg, tl = WT(10, 13), WT(10, 15)
    rng = random.Random(31)
    blobs = []
    for i in range(34):
        ang = rng.uniform(0, 2 * math.pi); d = math.sqrt(rng.random()) * (R - 40)
        blobs.append((cx + math.cos(ang) * d, cy + math.sin(ang) * d, rng.uniform(16, 30), GRIT if i < 9 else LIME, (tg - 0.2 + i * 0.03) if i < 9 else (tl - 0.3 + (i - 9) * 0.05)))
    for x, y, br, col, t0 in blobs:
        k = prog(t, t0, t0 + 0.25)
        if k > 0:
            p.circle(x, y, br * eback(k), fill=col)
            p.circle(x - br * 0.3, y - br * 0.3, br * 0.3 * eback(k), fill=tuple(min(255, c + 25) for c in col))
    pill(p, 230, 420, "GRIT", prog(t, tg - 0.1, tg + 0.2), bg=GRIT, fg=WHITE, size=32)
    pill(p, 830, 420, "LIMESCALE", prog(t, tl - 0.1, tl + 0.2), bg=LIME, size=32)
    # side view: the flow goes weak
    sy = 880
    p.rect([480, sy - 20, 600, sy + 10], fill=STEEL_D)
    tip_part(p, 540, sy + 8, 0.9, 0, 0, t)
    weak = eio(prog(t, WT(10, 6) - 0.2, WT(10, 6) + 0.4))
    w = lerp(54, 14, weak)
    if weak < 0.85:
        foam_stream(p, 540, sy + 58, 1140, w, t, seed=12)
    else:
        for j in range(4):
            u = ((t * 1.4) + j / 4) % 1.0
            p.circle(540, sy + 64 + u * u * 220, 9, fill=WATER_L)
    kw = prog(t, WT(10, 6) - 0.1, WT(10, 6) + 0.2)
    pill(p, 800, 1000, "WEAK FLOW", kw, bg=RED, fg=WHITE, size=32)
    darrow(p, (800, 900), (800, 960), RED, w=8, head=20, k=kw)
    ring(p, 540, sy + 34, 56, bump(t, WT(10, 8) - 0.1, WT(10, 8) + 0.2, e10 - 0.3, e10), t, col=RED)

# ---------------- scene 6: outro ----------------
@V.scene(11, 12)
def outro(p, t, L):
    a11, e11 = L(11); a12, e12 = L(12)
    kout = prog(t, a12 - 0.1, a12 + 0.25)
    if kout < 1:
        so = 1 - eo(kout)
        s = 0.62
        for i, (ox, clear) in enumerate(((210, False), (660, True))):
            k = prog(t, a11 - 0.3 + i * 0.15, a11 + 0.1 + i * 0.15) * so
            if k <= 0: continue
            oy = 560
            yb = 960
            p.rect([ox - 110, yb, ox + 110, yb + 20], fill=TOPC)
            if clear:
                clear_jet(p, ox, oy + 4, yb, 26, t)
                tap(p, ox, oy, s, tip=False)
            else:
                foam_stream(p, ox, oy + 36, yb, 42, t, seed=30)
                foam_puddle(p, ox, yb - 4, 100, t)
                tap(p, ox, oy, s, tip=True, t=t)
        kw = prog(t, WT(11, 5) - 0.1, WT(11, 5) + 0.2) * so
        pill(p, 270, 1040, "WHITE & BUBBLY", kw, bg=WHITE, size=32)
        kc = prog(t, WT(11, 10) - 0.1, WT(11, 10) + 0.2) * so
        pill(p, 760, 1040, "CRYSTAL CLEAR", kc, bg=WATER_L, size=32)
        kq = prog(t, a11 - 0.1, a11 + 0.2) * so
        if kq > 0:
            p.text((540, 400), "WHICH IS YOURS?", f2("anton", int(84 * eback(kq)) + 1), YEL)
        kb = prog(t, WT(11, 11) - 0.1, WT(11, 11) + 0.2) * so
        comment_bubble(p, 880, 1120, kb, t, sc0=0.3)
        pill(p, 470, 1120, "TELL ME IN THE COMMENTS", kb, bg=YEL, size=32)
    fk = prog(t, a12 + 0.05, a12 + 0.4)
    if fk > 0:
        pill(p, 575, 470, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 470, fk, t, a12 + 0.05)
        p.text((540, 630), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 760), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        if fk > 0.95:
            ox, oy = 400, 900
            foam_stream(p, ox, oy + 30, 1120, 34, t, seed=40)
            tap(p, ox, oy, 0.5, tip=True, t=t)
            p.rect([300, 1120, 620, 1138], fill=TOPC)

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    out = [(0.0, "fizz"), (0.3, "pop"), (WT(0, 5), "pop"), (1.2, "fizz"), (2.4, "fizz")]
    out += [(WT(1, 2), "pop"), (WT(1, 2) + 0.05, "ding"), (WT(1, 5), "whoosh"), (WT(1, 5) + 0.1, "pop"), (WT(1, 15), "pop"),
            (4.0, "fizz"), (6.0, "fizz"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    tu = WT(2, 0)
    out += [(tu, "squeak"), (tu + 0.55, "click"), (tu + 0.75, "splash"), (WT(2, 6), "pop"), (WT(2, 9), "pop"),
            (WT(2, 9) + 0.1, "splash"), (tu + 2.2, "splash"), (tu + 3.0, "splash")]
    out += [(WT(3, 6), "pop"), (WT(3, 9), "tick"), (WT(3, 9) + 0.1, "tick"), (WT(3, 12), "whoosh"), (WT(3, 12) + 0.1, "pop"),
            (WT(4, 3), "whoosh"), (WT(4, 3) + 0.15, "pop"), (WT(5, 3), "tick"), (WT(5, 3) + 0.12, "tick"), (WT(5, 3) + 0.24, "tick"),
            (WT(5, 4), "pop"), (WT(5, 12), "fizz"), (WT(5, 12), "pop")]
    out += [(L(6)[0], "fizz"), (WT(6, 5), "pop"), (WT(6, 11), "ding"), (WT(6, 14), "drip")]
    out += [(L(7)[0], "pop")] + [(L(7)[0] + 0.4 + i * 0.5, "tick") for i in range(8)]
    out += [(WT(7, 8), "pop"), (WT(7, 17) - 0.6, "pop"), (WT(7, 17), "ding")]
    out += [(L(8)[0], "pop"), (WT(8, 0), "pop"), (WT(8, 2), "pop"), (WT(8, 5), "thud"), (WT(8, 11), "ding")]
    a9 = L(9)[0]
    out += [(WT(9, 1), "pop")] + [(a9 + 0.75 + i * 0.3, "click") for i in range(12)] + [(WT(9, 8), "ding")]
    out += [(L(10)[0], "pop"), (WT(10, 6), "drip"), (WT(10, 6) + 0.5, "drip"), (WT(10, 13), "pop"), (WT(10, 15), "pop")]
    a11 = L(11)[0]
    out += [(a11, "fizz"), (a11 + 0.15, "splash"), (WT(11, 5), "pop"), (WT(11, 10), "pop"), (WT(11, 11), "pop")]
    a12 = L(12)[0]
    out += [(a12 + 0.05, "pop"), (a12 + 0.9, "fizz"), (a12 + 1.0, "ding")]
    return out

if __name__ == "__main__":
    V.main()
