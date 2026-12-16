"""Episode 43 (long): Why does self-checkout weigh your bag? Posts 19:00 on 16 Dec 2026.
    python3 -I videos/2026-12-16-self-checkout-scale/make.py tts | stills ... | render videos/2026-12-16-self-checkout-scale.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "self-checkout-scale", episode=43, title="Why does self-checkout *weigh* your *bag*?",
    lines=[
        "Your self-checkout knows what your shopping should weigh.",
        "Every barcode comes with a weight, and the bagging area is a scale, waiting for your bag to get heavier by just that much.",
        "Scan a tin of beans, bag it, and a tin's worth of weight arrives. Match. Next item.",
        "Put something down you haven't scanned, and the weight goes up with no barcode to explain it. Unexpected item in the bagging area.",
        "Even your handbag can set it off. To the scale, it's just mystery weight.",
        "Scan something and keep holding it, and it waits for weight that never comes. Lift a bag out too soon, and it sees the weight drop.",
        "It isn't fussy to the gram. Each item gets some wiggle room, because packs of the same thing vary.",
        "And in one patented system, it learns. Scan ten tins of beans, and it averages their weights into a new expected weight.",
        "That's a different scale from the one in the scanner, which weighs your loose fruit and veg.",
        "Inventor Howard Schnyder's self-checkout patent already had a scale under the bag, back in nineteen ninety-two.",
        "Has a self-checkout ever blamed you for an unexpected item? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Your self-checkout *knows* what your shopping should *weigh*.",
        "Every *barcode* comes with a *weight*, and the bagging area is a *scale*, waiting for your bag to get heavier by just that much.",
        "Scan a tin of *beans*, bag it, and a tin's worth of weight *arrives*. *Match*. Next item.",
        "Put something down you *haven't scanned*, and the weight goes up with *no barcode* to explain it. *Unexpected item* in the bagging area.",
        "Even your *handbag* can set it off. To the scale, it's just *mystery* weight.",
        "Scan something and keep *holding* it, and it *waits* for weight that never comes. Lift a bag out too *soon*, and it sees the weight *drop*.",
        "It isn't fussy to the *gram*. Each item gets some *wiggle room*, because packs of the same thing *vary*.",
        "And in one patented system, it *learns*. Scan *10* tins of beans, and it *averages* their weights into a new expected weight.",
        "That's a *different* scale from the one in the *scanner*, which weighs your loose *fruit* and veg.",
        "Inventor Howard *Schneider's* self-checkout patent already had a scale under the bag, back in *1992*.",
        "Has a self-checkout ever *blamed* you for an unexpected item? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

from studio.kit import _phrase_spans, _phrases

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _env2(n, sr, a=0.01, r=0.05):
    tt = np.arange(n) / sr
    return np.minimum(1, tt / a) * np.minimum(1, np.maximum(0, (n / sr - tt)) / r)

def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(43)
    if kind == "beep":                      # scanner beep
        n = int(0.14 * sr); tt = np.arange(n) / sr
        return 0.32 * (np.sin(2 * np.pi * 1850 * tt) + 0.15 * np.sin(2 * np.pi * 3700 * tt)) * _env2(n, sr, 0.004, 0.03)
    if kind == "alarm":                     # two-tone attention chime
        out = []
        for f0 in (880, 660, 880, 660):
            n = int(0.15 * sr); tt = np.arange(n) / sr
            out.append(0.3 * (np.sin(2 * np.pi * f0 * tt) + 0.3 * np.sin(4 * np.pi * f0 * tt)) * _env2(n, sr, 0.005, 0.04))
            out.append(np.zeros(int(0.03 * sr)))
        return np.concatenate(out)
    if kind == "rustle":                    # plastic bag
        n = int(0.32 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(6) / 6, "same")
        am = 0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 13 * tt))
        return 0.3 * hi * am * _env2(n, sr, 0.02, 0.12)
    if kind == "tick":                      # tiny click for the counter
        n = int(0.03 * sr); tt = np.arange(n) / sr
        return 0.35 * np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt / 0.006)
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
STEEL, STEEL_D, STEEL_L = (168, 176, 188), (110, 118, 132), (214, 220, 228)
TEAL, TEAL_D = (36, 168, 160), (22, 118, 112)
BAGC, BAG_D, BAG_B = (238, 240, 242), (190, 197, 206), (198, 205, 214)
CAB, CAB_D = (46, 58, 78), (32, 42, 58)
COUNTER = (128, 140, 158)
SCR, SCR_F = (14, 24, 40), (36, 42, 54)
GLASS, GLASS_D = (96, 170, 240), (28, 50, 82)
LASER = (255, 70, 80)
APPLE, LEAF = (226, 60, 62), (70, 180, 90)
HANDB, HANDB_D = (150, 92, 200), (108, 62, 150)
BANANA, BANANA_D = (250, 214, 72), (200, 160, 40)
JUICE, JUICE_D = (250, 200, 70), (226, 170, 46)
CRISP_A, CRISP_B = (240, 110, 60), (255, 150, 70)
PAPER, PAPER_D = (240, 232, 210), (200, 188, 160)
INKB = (60, 52, 70)
DGREEN = (30, 120, 84)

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

def dashed(p, a, b, col, w=4, dash=18, gap=14):
    L_ = math.dist(a, b)
    if L_ < 1: return
    ux, uy = (b[0] - a[0]) / L_, (b[1] - a[1]) / L_
    d = 0.0
    while d < L_:
        e = min(L_, d + dash)
        p.line([(a[0] + ux * d, a[1] + uy * d), (a[0] + ux * e, a[1] + uy * e)], col, w)
        d = e + gap

def fly(t, t0, t1, a, b, h=170):
    u = eio(prog(t, t0, t1))
    return lerp(a[0], b[0], u), lerp(a[1], b[1], u) - h * math.sin(math.pi * u)

def drop(t, t0, t1, a, b):
    u = prog(t, t0, t1) ** 2
    return lerp(a[0], b[0], u), lerp(a[1], b[1], u)

# ---------------- objects ----------------
def barcode(p, x0, y0, w, h, col=INK):
    p.rr([x0, y0, x0 + w, y0 + h], max(2, h * 0.08), fill=WHITE)
    bars = [3, 1, 2, 1, 1, 3, 2, 1, 1, 2, 3, 1, 2, 1, 1, 2, 2, 1, 3]
    tot = sum(bars); x = x0 + w * 0.08; inner = w * 0.84
    for i, b in enumerate(bars):
        bw = inner * b / tot
        if i % 2 == 0: p.rect([x, y0 + h * 0.12, x + bw, y0 + h * 0.88], fill=col)
        x += bw

def tin(p, cx, cy, sc=1.0, lbl=True):
    w, h = 104 * sc, 136 * sc
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 12 * sc, fill=STEEL)
    with p.flat():
        p.rect([cx - w / 2, cy - h / 2 + 20 * sc, cx + w / 2, cy + h / 2 - 20 * sc], fill=TEAL)
        p.rect([cx - w / 2, cy + h / 2 - 36 * sc, cx + w / 2, cy + h / 2 - 22 * sc], fill=ORANGE)
    for yy in (cy - h / 2 + 10 * sc, cy + h / 2 - 10 * sc):
        p.line([(cx - w / 2 + 5 * sc, yy), (cx + w / 2 - 5 * sc, yy)], STEEL_D, max(1, 3 * sc))
    if lbl and sc > 0.3:
        p.text((cx, cy - 8 * sc), "BEANS", f2("anton", max(8, int(30 * sc))), WHITE)

def carton(p, cx, cy, sc=1.0):
    w, h = 100 * sc, 176 * sc
    p.poly([(cx - w / 2, cy - h / 2 + 26 * sc), (cx, cy - h / 2), (cx + w / 2, cy - h / 2 + 26 * sc)], JUICE_D)
    p.rr([cx - w / 2, cy - h / 2 + 24 * sc, cx + w / 2, cy + h / 2], 8 * sc, fill=JUICE)
    with p.flat():
        p.rect([cx - w / 2, cy - 4 * sc, cx + w / 2, cy + 44 * sc], fill=ORANGE)
    p.text((cx, cy + 20 * sc), "JUICE", f2("anton", max(8, int(26 * sc))), WHITE)

def apple(p, cx, cy, r=46):
    p.line([(cx, cy - r * 0.7), (cx + r * 0.12, cy - r * 1.08)], (110, 70, 40), max(2, r * 0.13))
    p.ell([cx + r * 0.1, cy - r * 1.12, cx + r * 0.66, cy - r * 0.8], fill=LEAF)
    p.ell([cx - r, cy - r * 0.86, cx + r, cy + r * 0.9], fill=APPLE)
    with p.flat():
        p.ell([cx - r * 0.55, cy - r * 0.5, cx - r * 0.2, cy - r * 0.1], fill=(255, 150, 150))

def handbag(p, cx, cy, sc=1.0):
    w, h = 150 * sc, 112 * sc
    p.arc([cx - w * 0.3, cy - h / 2 - 64 * sc, cx + w * 0.3, cy - h / 2 + 46 * sc], 180, 360, HANDB_D, 12 * sc)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 24 * sc, fill=HANDB)
    with p.flat():
        p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 40 * sc], 20 * sc, fill=HANDB_D)
        p.rr([cx - 13 * sc, cy - h / 2 + 26 * sc, cx + 13 * sc, cy - h / 2 + 50 * sc], 6 * sc, fill=BRASS)

def crisps(p, cx, cy, sc=1.0, col=CRISP_A, puff=0.0):
    w, h = 150 * sc, 190 * sc
    wob = 6 * sc * puff
    pts = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2 + wob, cy), (cx + w / 2, cy + h / 2),
           (cx - w / 2, cy + h / 2), (cx - w / 2 - wob, cy)]
    p.poly(pts, col)
    for s in (-1, 1):
        y = cy + s * (h / 2 - 8 * sc)
        p.line([(cx - w / 2, y), (cx + w / 2, y)], mix(col, INK, 0.25), 6 * sc)
    p.circle(cx, cy + 6 * sc, 38 * sc, fill=(255, 220, 120))
    p.text((cx, cy + 6 * sc), "CRISPS", f2("anton", max(8, int(26 * sc))), INK)

def banana(p, cx, cy, sc=1.0):
    p.arc([cx - 110 * sc, cy - 120 * sc, cx + 110 * sc, cy + 40 * sc], 20, 160, BANANA, 34 * sc)
    p.arc([cx - 110 * sc, cy - 108 * sc, cx + 110 * sc, cy + 52 * sc], 30, 150, BANANA_D, 6 * sc)
    p.circle(cx + 103 * sc, cy - 32 * sc, 8 * sc, fill=(110, 80, 40))

# ---------------- the checkout station ----------------
SCAN_PT = (322, 940)
BAG = (600, 800, 840, 1004)
BAG_RIM = 902
SLOTS = [(662, 892), (778, 892), (720, 900), (700, 892)]
ABOVE_BAG = (720, 760)

def bag_back(p, dy=0):
    x0, y0, x1, y1 = BAG
    p.arc([x0 + 26, y0 - 62 + dy, x0 + 112, y0 + 40 + dy], 180, 360, BAG_D, 11)
    p.arc([x1 - 112, y0 - 62 + dy, x1 - 26, y0 + 40 + dy], 180, 360, BAG_D, 11)
    p.rr([x0 + 8, y0 + dy, x1 - 8, y1 + dy], 18, fill=BAG_B)

def bag_front(p, dy=0):
    x0, y0, x1, y1 = BAG
    p.rr([x0, BAG_RIM + dy, x1, y1 + dy], 22, fill=BAGC)
    p.line([(x0 + 50, BAG_RIM + 18 + dy), (x0 + 44, y1 - 16 + dy)], BAG_D, 3)
    p.line([(x1 - 50, BAG_RIM + 18 + dy), (x1 - 44, y1 - 16 + dy)], BAG_D, 3)

def bag_items(p, items, dy=0):
    for kind, (x, y) in items:
        if kind == "tin": tin(p, x, y + dy, 0.9)
        elif kind == "apple": apple(p, x, y + dy - 10, 40)

def station(p, t, scan=0.0, glass=0.0, plat=0.0, lamp=0.0, screen=None, plat_shake=0.0):
    # cabinet + counter
    p.rect([96, 1052, 984, 1150], fill=CAB)
    p.line([(540, 1062), (540, 1150)], CAB_D, 4)
    # scanner tower + bed
    p.rr([110, 760, 214, 1036], 16, fill=DARK)
    with p.flat():
        p.rr([128, 792, 196, 1004], 10, fill=mix(GLASS_D, GLASS, 0.2 + 0.7 * scan))
    p.rr([214, 1012, 456, 1036], 6, fill=(40, 48, 60))
    g = max(scan, glass)
    if glass > 0:
        with p.flat():
            p.rr([222, 1002, 448, 1040], 10, fill=mix(CAB, YEL, glass))
            p.rr([214, 1012, 456, 1036], 6, fill=(40, 48, 60))
    p.rr([232, 1016, 438, 1028], 4, fill=mix(GLASS_D, GLASS, 0.35 + 0.65 * g))
    p.rr([70, 1034, 1000, 1056], 8, fill=COUNTER)
    # screen on its pole
    p.rect([150, 700, 172, 762], fill=DARK)
    if lamp > 0.05:
        with p.flat():
            p.circle(271, 436, 30 + 26 * lamp, fill=mix(BG2, RED, 0.55 * lamp))
    p.rr([238, 420, 304, 452], 12, fill=mix((96, 46, 52), RED, lamp))
    p.rr([96, 456, 446, 706], 24, fill=SCR_F)
    with p.flat():
        p.rr([112, 472, 430, 690], 16, fill=SCR)
    if screen: screen(p, (112, 472, 430, 690))
    # platform = the scale
    sh = math.sin(t * 40) * 3 * plat_shake
    if plat > 0:
        with p.flat():
            p.rr([548 + sh, 990, 1000 + sh, 1050], 14, fill=mix(CAB, YEL, plat))
    p.rr([560 + sh, 1002, 990 + sh, 1036], 8, fill=STEEL)
    p.rect([560 + sh, 1028, 990 + sh, 1036], fill=STEEL_D)

def laser(p, k, tx, ty):
    if k <= 0: return
    w = max(2, 4 * k)
    for j in range(5):
        p.line([(196, 822 + j * 40), (tx - 50, ty - 36 + j * 18)], LASER, w)
    p.line([(tx - 60, 1017), (tx + 60, 1017)], LASER, w + 1)

# ---------------- screen contents ----------------
def scr_rows(rows, title="YOUR ITEMS"):
    def fn(p, box):
        x0, y0, x1, y1 = box
        p.text((x0 + 22, y0 + 32), title, f2("dm", 24), MUTED, anchor="lm")
        p.line([(x0 + 20, y0 + 54), (x1 - 20, y0 + 54)], SLATE_L, 2)
        for i, (lab, k, ok) in enumerate(rows):
            if k <= 0: continue
            y = y0 + 90 + i * 50
            p.text((x0 + 26 - 30 * (1 - eo(clamp(k))), y), lab, f2("dm", 36), WHITE, anchor="lm")
            if ok > 0: tick(p, x1 - 40, y, 18, ok)
    return fn

def scr_alert(t, k, l1="UNEXPECTED ITEM", l2="IN THE", l3="BAGGING AREA"):
    def fn(p, box):
        x0, y0, x1, y1 = box
        fl = 0.75 + 0.25 * math.sin(t * 10)
        with p.flat():
            p.rr([x0, y0, x1, y1], 16, fill=mix(SCR, mix((150, 30, 40), RED, fl), eo(k)))
        if k > 0.3:
            p.text(((x0 + x1) / 2, y0 + 62), l1, f2("anton", 38), WHITE)
            p.text(((x0 + x1) / 2, y0 + 112), l2, f2("anton", 38), WHITE)
            p.text(((x0 + x1) / 2, y0 + 162), l3, f2("anton", 38), WHITE)
    return fn

def scr_msg(lines, col=WHITE, size=34, bg=None):
    def fn(p, box):
        x0, y0, x1, y1 = box
        if bg:
            with p.flat(): p.rr([x0, y0, x1, y1], 16, fill=bg)
        n = len(lines)
        for i, s in enumerate(lines):
            p.text(((x0 + x1) / 2, (y0 + y1) / 2 + (i - (n - 1) / 2) * (size * 1.45)), s, f2("anton", size), col)
    return fn

# ---------------- the scale gauge ----------------
GX0, GX1, GY = 618, 954, 562
WMAX = 4.0
def gauge(p, t, w, exp=None, state="idle", title="BAGGING SCALE", tol=0.0, ghost=None):
    p.rr([578, 456, 994, 652], 24, fill=SCR_F)
    with p.flat():
        p.rr([594, 472, 978, 636], 16, fill=SCR)
        p.text((616, 500), title, f2("dm", 25), MUTED, anchor="lm")
        p.rr([GX0, GY - 24, GX1, GY + 24], 24, fill=(8, 14, 26))
        col = {"idle": BLUE, "ok": GREEN, "bad": RED}[state]
        fx = GX0 + (GX1 - GX0) * clamp(w / WMAX)
        if fx > GX0 + 6:
            p.rr([GX0, GY - 24, max(GX0 + 48, fx), GY + 24], 24, fill=col)
        if ghost is not None and exp is not None:
            ex = GX0 + (GX1 - GX0) * clamp(exp / WMAX)
            gx = GX0 + (GX1 - GX0) * clamp(ghost / WMAX)
            if ex > gx + 4:
                kk = 0.5 + 0.5 * math.sin(t * 8)
                p.rr([gx, GY - 24, ex, GY + 24], 10, outline=mix(SLATE_L, YEL, kk), width=4)
    if exp is not None:
        ex = GX0 + (GX1 - GX0) * clamp(exp / WMAX)
        p.line([(ex, GY - 38), (ex, GY + 38)], YEL, 7)
        p.text((clamp(ex, 690, 900), GY + 54), "EXPECTED", f2("dm", 22), YEL)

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

# ---------------- asks (comment + follow), top slot ----------------
TOP = 372
ASK = (4.0, 8.0)
FOLLOW = (8.4, 12.4)
QTEXT = "HAS A SELF-CHECKOUT EVER BLAMED YOU?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 130, TOP, kq, t, sc0=0.34)
        pill(p, 590, TOP, QTEXT, kq, bg=WHITE, size=31)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: scan, bag, match ----------------
T1S, T1F, T1D = 0.30, 0.80, 1.30          # tin 1: scanned, flies, lands in the bag

def tin2_times():
    s = P(2, 0) + 0.35
    f = P(2, 1) - 0.05
    return s, f, f + 0.55

@V.scene(0, 2)
def checkout(p, t, L):
    a1, _ = L(1); a2, e2 = L(2)
    p11, p12 = P(1, 1), P(1, 2)
    t2s, t2f, t2d = tin2_times()
    m2 = P(2, 3)
    nx = P(2, 4)
    # weights
    w = eo(prog(t, T1D + 0.02, T1D + 0.45)) + eo(prog(t, t2d + 0.02, t2d + 0.6))
    exp = None
    if t > T1S + 0.1: exp = 1.0
    if t > t2s + 0.1: exp = 2.0
    ok1 = prog(t, T1D + 0.45, T1D + 0.7)
    ok2 = prog(t, m2 - 0.1, m2 + 0.2)
    state = "ok" if (exp is not None and abs(w - exp) < 0.03) else "idle"
    scan = max(bump(t, T1S, T1S + 0.05, T1S + 0.3, T1S + 0.45), bump(t, t2s, t2s + 0.05, t2s + 0.3, t2s + 0.45))
    nx_scan = bump(t, nx + 0.55, nx + 0.6, nx + 0.85, nx + 1.0)
    rows = [("BEANS", prog(t, T1S + 0.05, T1S + 0.35), ok1), ("BEANS", prog(t, t2s + 0.05, t2s + 0.35), ok2),
            ("JUICE", prog(t, nx + 0.6, nx + 0.9), 0)]
    plat = bump(t, p11, p11 + 0.25, p12 + 0.2, p12 + 0.6) * (0.75 + 0.25 * math.sin(t * 9))
    station(p, t, scan=max(scan, nx_scan), plat=plat, screen=scr_rows(rows))
    bounce = -10 * abs(math.sin((t - p12) * 6)) * bump(t, p12, p12 + 0.2, p12 + 1.6, p12 + 2.0)
    bag_back(p, bounce)
    items = []
    # tin 1
    if t < T1S:
        x, y = lerp(-80, SCAN_PT[0], eo(prog(t, 0.0, T1S))), SCAN_PT[1]
        tin(p, x, y)
    elif t < T1F:
        tin(p, *SCAN_PT)
    elif t < T1D:
        if t < T1F + 0.38: tin(p, *fly(t, T1F, T1F + 0.38, SCAN_PT, ABOVE_BAG, 140))
        else: tin(p, *drop(t, T1F + 0.38, T1D, ABOVE_BAG, SLOTS[0]), 0.95)
    else:
        items.append(("tin", SLOTS[0]))
    # tin 2
    if t > P(2, 0) - 0.4:
        if t < t2s:
            tin(p, lerp(-80, SCAN_PT[0], eo(prog(t, P(2, 0) - 0.4, t2s))), SCAN_PT[1])
        elif t < t2f:
            tin(p, *SCAN_PT)
        elif t < t2d:
            if t < t2f + 0.35: tin(p, *fly(t, t2f, t2f + 0.35, SCAN_PT, ABOVE_BAG, 140))
            else: tin(p, *drop(t, t2f + 0.35, t2d, ABOVE_BAG, SLOTS[1]), 0.95)
        else:
            items.append(("tin", SLOTS[1]))
    bag_items(p, items, bounce)
    bag_front(p, bounce)
    # next item: a juice carton slides onto the scanner
    if t > nx:
        carton(p, lerp(-80, SCAN_PT[0], eo(prog(t, nx, nx + 0.55))), SCAN_PT[1] - 16)
    laser(p, scan, *SCAN_PT)
    laser(p, nx_scan, SCAN_PT[0], SCAN_PT[1] - 16)
    # gauge with a ghost gap while it waits for tin 2
    ghost = w if (exp is not None and w < exp - 0.03 and t > t2s) else None
    gauge(p, t, w, exp, state, ghost=ghost)
    # hook labels
    pill(p, 786, 702, "KNOWS THE WEIGHT", bump(t, T1S + 0.15, T1S + 0.45, a1 - 0.3, a1), bg=YEL, size=36)
    km = bump(t, T1D + 0.5, T1D + 0.75, a1 - 0.3, a1)
    if km > 0:
        pill(p, 300, 800, "MATCH", km, bg=GREEN, size=46)
    # line 1: the barcode card
    kc = bump(t, a1 - 0.1, a1 + 0.25, p11 - 0.25, p11)
    if kc > 0:
        sc = eback(kc)
        cx, cy = 540, 640
        p.rr([cx - 400 * sc, cy - 150 * sc, cx + 400 * sc, cy + 150 * sc], 34 * sc, fill=WHITE, shadow=True)
        if sc > 0.6:
            barcode(p, cx - 360 * sc, cy - 90 * sc, 300 * sc, 150 * sc)
            p.text((cx - 210 * sc, cy + 105 * sc), "BARCODE", f2("anton", int(34 * sc)), INK)
            ka = prog(t, a1 + 0.35, a1 + 0.7)
            if ka > 0:
                p.arrow((cx - 40 * sc, cy), (cx - 40 * sc + 110 * sc * eo(ka), cy), ORANGE, 12, 34)
            kw = prog(t, WT(1, 4) - 0.2, WT(1, 4) + 0.15)
            if kw > 0:
                s2 = eback(kw) * sc
                wx, wy = cx + 230 * sc, cy - 10 * sc
                p.arc([wx - 44 * s2, wy - 110 * s2, wx + 44 * s2, wy - 20 * s2], 180, 360, DARK, 16 * s2)
                p.poly([(wx - 80 * s2, wy + 70 * s2), (wx + 80 * s2, wy + 70 * s2), (wx + 56 * s2, wy - 60 * s2), (wx - 56 * s2, wy - 60 * s2)], DARK)
                p.text((wx, wy + 8 * s2), "KG", f2("anton", max(8, int(44 * s2))), WHITE)
                p.text((wx, cy + 105 * sc), "A WEIGHT", f2("anton", int(34 * sc)), ORANGE)
    # line 1: the bagging area is a scale
    ks = bump(t, p11 + 0.1, p11 + 0.4, p12 + 0.4, p12 + 0.7)
    if ks > 0:
        pill(p, 786, 702, "THE BAGGING AREA = A SCALE", ks, bg=YEL, size=30)
        for i, x in enumerate((585, 975)):
            yy = 940 + 10 * math.sin(t * 7 + i)
            p.arrow((x, yy - 70), (x, yy), YEL, 9, 26)
    kj = bump(t, p12 + 0.2, p12 + 0.5, a2 - 0.2, a2 + 0.1)
    if kj > 0:
        pill(p, 786, 702, "+ JUST THAT MUCH", kj, bg=YEL, size=36)
    # line 2: match, next item
    k2 = bump(t, m2 - 0.1, m2 + 0.2, nx + 0.3, nx + 0.6)
    if k2 > 0: pill(p, 786, 702, "MATCH", k2, bg=GREEN, size=46)
    if t > P(2, 2) - 0.1 and t < m2:
        pill(p, 786, 702, "A TIN'S WORTH", bump(t, P(2, 2) - 0.1, P(2, 2) + 0.2, m2 - 0.15, m2), bg=WHITE, size=36)
    pill(p, 786, 702, "NEXT ITEM", prog(t, nx + 0.35, nx + 0.65), bg=WHITE, size=40)
    early_asks(p, t)

# ---------------- scene 2: unexpected item, then a handbag ----------------
@V.scene(3, 4)
def unexpected(p, t, L):
    a3, _ = L(3); a4, e4 = L(4)
    p31, p32 = P(3, 1), P(3, 2)
    p41, p42 = P(4, 1), P(4, 2)
    land = a3 + 1.25
    out_t = a4 - 0.35                         # apple taken back out before the handbag
    hb = P(4, 0) + 0.55                        # handbag lands
    w = 2.0 + 0.55 * eo(prog(t, land + 0.05, land + 0.5)) * (1 - eo(prog(t, out_t, out_t + 0.35)))
    w += 1.35 * eo(prog(t, hb + 0.05, hb + 0.45))
    bad = (t > land + 0.2 and t < out_t + 0.2) or t > hb + 0.2
    alert = max(bump(t, p32 - 0.25, p32 + 0.05, out_t, out_t + 0.25), prog(t, hb + 0.35, hb + 0.6))
    lamp = alert * (0.5 + 0.5 * math.sin(t * 12)) if alert > 0.5 else 0.0
    rows = [("BEANS", 1, 1), ("BEANS", 1, 1)]
    scr = scr_alert(t, alert) if alert > 0.02 else scr_rows(rows)
    station(p, t, lamp=lamp, screen=scr, plat_shake=bump(t, land, land + 0.05, land + 0.3, land + 0.5) + bump(t, hb, hb + 0.05, hb + 0.3, hb + 0.5))
    bag_back(p)
    items = [("tin", SLOTS[0]), ("tin", SLOTS[1])]
    # the apple skips the scanner
    start = (1140, 800)
    if a3 - 0.2 < t < land:
        u = prog(t, a3 - 0.2, land)
        if u < 0.7:
            x, y = fly(t, a3 - 0.2, a3 - 0.2 + 0.7 * (land - a3 + 0.2), start, ABOVE_BAG, 120)
        else:
            x, y = drop(t, a3 - 0.2 + 0.7 * (land - a3 + 0.2), land, ABOVE_BAG, SLOTS[2])
        apple(p, x, y - 10, 42)
    elif land <= t < out_t:
        items.append(("apple", SLOTS[2]))
    elif out_t <= t < out_t + 0.5:
        x, y = fly(t, out_t, out_t + 0.5, SLOTS[2], (1150, 700), 200)
        apple(p, x, y, 42)
    bag_items(p, items)
    bag_front(p)
    # dashed path round the scanner
    kp = bump(t, a3 - 0.1, a3 + 0.4, p31, p31 + 0.3)
    if kp > 0:
        pts = [fly(a3 - 0.2 + i * 0.05, a3 - 0.2, a3 - 0.2 + 0.7 * (land - a3 + 0.2), start, ABOVE_BAG, 120) for i in range(20)]
        for i in range(0, len(pts) - 1, 2):
            p.line([pts[i], pts[i + 1]], mix(BG2, WHITE, 0.6 * kp), 5)
    kn = bump(t, a3 + 0.4, a3 + 0.7, p32 - 0.3, p32)
    if kn > 0:
        pill(p, 300, 812, "NOT SCANNED", kn, bg=RED, fg=WHITE, size=36)
    if t > hb - 0.5:
        x, y = drop(t, hb - 0.5, hb, (915, 640), (915, 946))
        handbag(p, x, y, 0.95)
    # question marks over mystery weight
    kq = prog(t, p42 - 0.2, p42 + 0.2)
    if kq > 0:
        for i, (qx, qy) in enumerate(((870, 820), (960, 790), (915, 760))):
            p.text((qx, qy + 8 * math.sin(t * 5 + i)), "?", f2("anton", int(64 * eback(kq))), YEL)
    gauge(p, t, w, 2.0, "bad" if bad else "ok")
    kb = bump(t, p31 + 0.3, p31 + 0.6, p32 - 0.3, p32)
    if kb > 0:
        pill(p, 786, 702, "NO BARCODE", kb, bg=RED, fg=WHITE, size=40)
    ku = bump(t, p32, p32 + 0.3, out_t, out_t + 0.2)
    if ku > 0: pill(p, 786, 702, "UNEXPECTED ITEM!", ku, bg=RED, fg=WHITE, size=40)
    kh = bump(t, P(4, 0) + 0.1, P(4, 0) + 0.4, p41 - 0.1, p41 + 0.1)
    if kh > 0: pill(p, 786, 702, "YOUR HANDBAG", kh, bg=WHITE, size=40)
    km = prog(t, p42 - 0.1, p42 + 0.25)
    if km > 0: pill(p, 786, 702, "MYSTERY WEIGHT", km, bg=YEL, size=40)

# ---------------- scene 3: holding it, and lifting a bag out ----------------
@V.scene(5)
def reverse(p, t, L):
    a5, e5 = L(5)
    p51, p52, p53 = P(5, 1), P(5, 2), P(5, 3)
    ts = a5 + 0.45                               # juice scanned
    lift = eio(prog(t, p52 + 0.2, p52 + 0.9))
    w = 2.0 * (1 - eo(prog(t, p52 + 0.35, p52 + 0.9)))
    exp = 3.0 if t > ts + 0.1 else 2.0
    scan = bump(t, ts, ts + 0.05, ts + 0.3, ts + 0.45)
    alert = prog(t, p53 - 0.1, p53 + 0.2)
    lamp = alert * (0.5 + 0.5 * math.sin(t * 12)) if alert > 0.5 else 0.0
    if alert > 0.02:
        scr = scr_msg(["WEIGHT", "WENT DOWN"], WHITE, 40, bg=mix(SCR, RED, 0.75 + 0.25 * math.sin(t * 10)))
    elif t > p51:
        dots = "." * (1 + int((t * 3) % 3))
        scr = scr_msg(["WAITING", dots], YEL, 44)
    else:
        scr = scr_rows([("BEANS", 1, 1), ("BEANS", 1, 1), ("JUICE", prog(t, ts + 0.05, ts + 0.35), 0)])
    station(p, t, scan=scan, lamp=lamp, screen=scr)
    dy = -110 * lift
    bag_back(p, dy)
    bag_items(p, [("tin", SLOTS[0]), ("tin", SLOTS[1])], dy)
    bag_front(p, dy)
    # juice: slides in, scanned, then held in the air beside the bag
    if t < p52 + 0.2:
        if t < ts:
            x, y = lerp(-80, SCAN_PT[0], eo(prog(t, a5 - 0.3, ts))), SCAN_PT[1] - 16
        else:
            x, y = fly(t, ts + 0.35, ts + 1.0, (SCAN_PT[0], SCAN_PT[1] - 16), (505, 800), 120)
            y += 10 * math.sin(t * 4) * prog(t, ts + 1.0, ts + 1.3)
        k_out = prog(t, p52 - 0.1, p52 + 0.2)
        if k_out < 1:
            carton(p, x - 500 * eio(k_out), y)
            if t > ts + 0.9:
                # a simple gripping hand
                hx, hy = x - 500 * eio(k_out) - 78, y + 10
                p.rr([hx - 40, hy - 40, hx + 30, hy + 40], 22, fill=(236, 186, 150))
                for j in range(3):
                    p.rr([hx + 18, hy - 34 + j * 24, hx + 70, hy - 16 + j * 24], 9, fill=(236, 186, 150))
    laser(p, scan, SCAN_PT[0], SCAN_PT[1] - 16)
    ghost = w if (t > p51 - 0.2 and t < p52 + 0.3) else None
    gauge(p, t, w, exp, "bad" if t > p52 + 0.5 else "idle", ghost=ghost)
    kh = bump(t, p51 + 0.1, p51 + 0.4, p52 - 0.2, p52 + 0.05)
    if kh > 0: pill(p, 786, 702, "STILL WAITING...", kh, bg=YEL, size=36)
    kk = bump(t, ts + 0.8, ts + 1.1, p51 - 0.05, p51 + 0.1)
    if kk > 0: pill(p, 786, 702, "SCANNED, NOT BAGGED", kk, bg=WHITE, size=32)
    kl = bump(t, p52 + 0.1, p52 + 0.4, p53 - 0.1, p53 + 0.1)
    if kl > 0: pill(p, 786, 1108, "BAG LIFTED OUT", kl, bg=WHITE, size=36)
    kd = prog(t, p53 - 0.05, p53 + 0.25)
    if kd > 0:
        pill(p, 786, 1108, "WEIGHT DROP!", kd, bg=RED, fg=WHITE, size=40)
        for i, x in enumerate((640, 720, 800)):
            yy = 980 + 18 * ((t * 2 + i * 0.33) % 1)
            p.arrow((x, yy - 60), (x, yy), RED, 10, 28)

# ---------------- scene 4: wiggle room, then it learns ----------------
BX0, BX1, BY = 160, 920, 600
BMAX = 4.0
def big_gauge(p, t, w, exp, band=0.0, state="idle", title="SCALE"):
    p.rr([100, 440, 980, 720], 30, fill=SCR_F)
    with p.flat():
        p.rr([118, 458, 962, 702], 20, fill=SCR)
        p.text((540, 484), title, f2("dm", 28), MUTED)
        ex = BX0 + (BX1 - BX0) * exp / BMAX
        bw = 80 * eo(clamp(band))
        if band > 0:
            p.rr([ex - bw, BY - 64, ex + bw, BY + 64], 16, fill=mix(SCR, DGREEN, eo(clamp(band))))
        p.rr([BX0, BY - 30, BX1, BY + 30], 30, fill=(8, 14, 26))
        fx = BX0 + (BX1 - BX0) * clamp(w / BMAX)
        col = {"idle": BLUE, "ok": GREEN, "bad": RED}[state]
        if fx > BX0 + 6: p.rr([BX0, BY - 30, max(BX0 + 60, fx), BY + 30], 30, fill=col)
    p.line([(ex, BY - 48), (ex, BY + 48)], YEL, 8)
    p.text((ex, BY + 76), "EXPECTED", f2("dm", 26), YEL)
    if band > 0.3:
        k = eo(prog(band, 0.3, 1.0))
        p.arrow((ex - 20, BY - 76), (ex - 20 - (bw - 10) * k, BY - 76), GREEN, 7, 20)
        p.arrow((ex + 20, BY - 76), (ex + 20 + (bw - 10) * k, BY - 76), GREEN, 7, 20)

def platform_scale(p, cx=540, y=1010, glow=0.0):
    if glow > 0:
        with p.flat(): p.rr([cx - 300, y - 14, cx + 300, y + 50], 20, fill=mix(BG2, YEL, glow))
    p.rr([cx - 230, y + 30, cx + 230, y + 100], 14, fill=SLATE_L)
    p.rr([cx - 280, y, cx + 280, y + 34], 10, fill=STEEL)
    p.rect([cx - 280, y + 26, cx + 280, y + 34], fill=STEEL_D)

TIN_DEV = [0.06, -0.04, 0.09, -0.08, 0.02, -0.02, 0.07, -0.06, 0.04, -0.03]

@V.scene(6, 7)
def wiggle_learn(p, t, L):
    a6, _ = L(6); a7, e7 = L(7)
    p61, p62 = P(6, 1), P(6, 2)
    p71, p72, p73 = P(7, 1), P(7, 2), P(7, 3)
    if t < a7 - 0.25:
        band = prog(t, p61 - 0.1, p61 + 0.6)
        tA = a6 + 0.35; tB = p62 + 0.45            # pack A lands, pack B lands
        w = 0.0
        platform_scale(p, glow=0)
        if t > tA - 0.45:
            if t < tB - 0.3:
                x, y = drop(t, tA - 0.45, tA, (540, 760), (540, 912))
                sq = 6 * math.sin((t - tA) * 30) * (1 - prog(t, tA, tA + 0.3)) if t > tA else 0
                crisps(p, x, y + sq, 1.0, CRISP_A, 0.6)
                w = (2.0 - 0.26) * eo(prog(t, tA, tA + 0.4))
            else:
                x, y = fly(t, tB - 0.3, tB + 0.2, (540, 912), (1250, 780), 120)
                if x < 1150: crisps(p, x, y, 1.0, CRISP_A, 0.6)
                w = (2.0 - 0.26) * (1 - eo(prog(t, tB - 0.3, tB - 0.05)))
        if t > tB - 0.45:
            x, y = drop(t, tB - 0.45, tB, (540, 700), (540, 912))
            sq = 6 * math.sin((t - tB) * 30) * (1 - prog(t, tB, tB + 0.3)) if t > tB else 0
            crisps(p, x, y + sq, 1.0, CRISP_B, 0.2)
            w = max(w, (2.0 + 0.24) * eo(prog(t, tB, tB + 0.4)))
        inside = (tA + 0.4 < t < tB - 0.3) or t > tB + 0.4
        state = "ok" if (inside and band > 0.5) else "idle"
        big_gauge(p, t, w, 2.0, band, state, title="SAME ITEM, ANY PACK")
        pill(p, 540, 800, "NOT FUSSY TO THE GRAM", bump(t, a6 + 0.5, a6 + 0.8, p61 - 0.2, p61), bg=WHITE, size=40)
        pill(p, 540, 800, "WIGGLE ROOM", bump(t, p61 + 0.3, p61 + 0.6, p62 - 0.1, p62 + 0.1), bg=GREEN, size=46)
        kA = bump(t, p61 + 0.4, p61 + 0.7, tB - 0.35, tB - 0.2)
        if kA > 0:
            tick(p, 790, 800, 34, kA)
        pill(p, 290, 800, "PACK A", bump(t, p62 + 0.1, p62 + 0.3, tB - 0.35, tB - 0.2), bg=CRISP_A, size=36)
        kB = prog(t, tB + 0.45, tB + 0.65)
        if kB > 0:
            pill(p, 290, 800, "PACK B", kB, bg=CRISP_B, size=36); tick(p, 790, 800, 34, kB)
        return
    # ---- it learns: ten tins, one average ----
    k0 = eback(prog(t, a7 - 0.25, a7 + 0.2))
    pill(p, 540, 452, "ONE PATENTED SYSTEM", bump(t, a7 - 0.1, a7 + 0.2, p72 - 0.2, p72), bg=WHITE, size=36)
    pill(p, 540, 452, "IT LEARNS", prog(t, p72 - 0.1, p72 + 0.2) * (1 - prog(t, p73 + 1.6, p73 + 1.9)), bg=YEL, size=40)
    pill(p, 540, 452, "NEW EXPECTED WEIGHT", prog(t, p73 + 1.7, p73 + 2.0), bg=GREEN, size=36)
    # chart
    cx0, cx1, cy0, cy1 = 140, 940, 510, 830
    p.rr([cx0 - 20, cy0, cx1 + 20, cy1], 26, fill=SCR_F)
    with p.flat():
        p.rr([cx0, cy0 + 18, cx1, cy1 - 18], 18, fill=SCR)
    mid = (cy0 + cy1) / 2 + 10
    with p.flat():
        p.text((cx0 + 24, cy0 + 50), "WEIGHT OF EACH TIN", f2("dm", 26), MUTED, anchor="lm")
    tin_t = [p72 + 0.05 + i * ((p73 - p72 + 0.6) / 10) for i in range(10)]
    n = sum(1 for tt in tin_t if t >= tt + 0.18)
    ys = [mid - TIN_DEV[i] * 900 for i in range(10)]
    xs = [cx0 + 70 + i * (cx1 - cx0 - 140) / 9 for i in range(10)]
    old = mid - 0.10 * 900
    # the old stored weight (dashed) and the running average
    dashed(p, (cx0 + 30, old), (cx1 - 30, old), mix(SLATE_L, WHITE, 0.4), 4, 16, 12)
    with p.flat():
        p.text((cx1 - 36, old + 22), "OLD", f2("dm", 22), MUTED, anchor="rm")
    if n > 0:
        avg = sum(ys[:n]) / n
        avg_k = eo(prog(t, tin_t[n - 1] + 0.18, tin_t[n - 1] + 0.5))
        prev = sum(ys[:n - 1]) / (n - 1) if n > 1 else old
        ay = lerp(prev, avg, avg_k)
        glow = prog(t, p73 + 1.4, p73 + 1.8)
        p.line([(cx0 + 30, ay), (cx1 - 30, ay)], mix(YEL, GREEN, glow), 6 + 3 * glow)
        p.text((cx0 + 40, ay + 26), "AVERAGE", f2("dm", 22), mix(YEL, GREEN, glow), anchor="lm")
    for i in range(10):
        ki = eo(prog(t, a7 + 0.1 + i * 0.13, a7 + 0.55 + i * 0.13))
        if ki > 0:
            tin(p, lerp(cx1 + 260, xs[i], ki), cy1 - 52, 0.3, lbl=False)
    for i in range(n):
        kd = eback(prog(t, tin_t[i] + 0.18, tin_t[i] + 0.4))
        p.line([(xs[i], cy1 - 80), (xs[i], ys[i])], mix(SCR, WHITE, 0.25 * kd), 3)
        p.circle(xs[i], ys[i], 15 * kd, fill=WHITE)
    with p.flat():
        p.text((cx1 - 30, cy0 + 50), f"{n}/10", f2("anton", 40), YEL if n == 10 else WHITE, anchor="rm")
    # the scale with tins dropping on one by one
    platform_scale(p, y=1030, glow=0.0)
    for i, tt in enumerate(tin_t):
        if tt - 0.25 <= t < (tin_t[i + 1] - 0.05 if i < 9 else 99):
            if t < tt + 0.18:
                x, y = drop(t, tt - 0.25, tt + 0.18 - 0.1, (540, 860), (540, 962))
            else:
                x, y = 540, 962
            if i < 9 and t > tin_t[i + 1] - 0.2:
                x += 600 * eio(prog(t, tin_t[i + 1] - 0.2, tin_t[i + 1] - 0.05))
            tin(p, x, y, 0.95)

# ---------------- scene 5: two scales ----------------
@V.scene(8)
def two_scales(p, t, L):
    a8, e8 = L(8); p81 = P(8, 1)
    g2 = bump(t, a8 + 0.1, a8 + 0.4, WT(8, 7) - 0.2, WT(8, 7) + 0.1) * (0.75 + 0.25 * math.sin(t * 9))
    g1 = prog(t, WT(8, 7) - 0.1, WT(8, 7) + 0.2) * (0.75 + 0.25 * math.sin(t * 9))
    fr = P(8, 1) + 0.1
    on = prog(t, fr + 0.25, fr + 0.5)
    scr = scr_msg(["LOOSE FRUIT", "WEIGHED"], WHITE, 38) if on > 0 else scr_rows([("BEANS", 1, 1), ("BEANS", 1, 1)])
    station(p, t, glass=g1, plat=g2, screen=scr)
    bag_back(p)
    bag_items(p, [("tin", SLOTS[0]), ("tin", SLOTS[1])])
    bag_front(p)
    # loose fruit drops onto the scanner glass
    if t > fr - 0.35:
        for i, (fx, d) in enumerate(((280, 0.0), (370, 0.12))):
            x, y = drop(t, fr - 0.35 + d, fr + d, (fx, 780), (fx, 976))
            apple(p, x, y, 40)
        if t > fr + 0.1:
            x, y = drop(t, fr + 0.1, fr + 0.45, (330, 800), (330, 984))
            banana(p, x, y, 0.8)
    kf = prog(t, fr + 0.3, fr + 0.55)
    if kf > 0:
        tick(p, 400, 640, 30, kf)
    # gauge just checks
    gauge(p, t, 2.0, 2.0, "ok", title="BAGGING SCALE")
    pill(p, 300, 1108, "SCALE 1: SCANNER", g1 / 0.75 if g1 > 0 else 0, bg=WHITE, size=34)
    pill(p, 786, 1108, "SCALE 2: BAGGING", prog(t, a8 + 0.15, a8 + 0.45), bg=YEL, size=34)
    pill(p, 300, 800, "WEIGHS LOOSE FRUIT", prog(t, fr + 0.5, fr + 0.8), bg=WHITE, size=32)
    pill(p, 786, 702, "CHECKS YOUR BAG", prog(t, p81 + 0.9, p81 + 1.2), bg=YEL, size=36)

# ---------------- scene 6: the 1992 patent ----------------
@V.scene(9)
def patent(p, t, L):
    a9, e9 = L(9); p91 = P(9, 1)
    k = eback(prog(t, a9 - 0.2, a9 + 0.35))
    oy = 900 * (1 - k)
    x0, y0, x1, y1 = 150, 430 + oy, 930, 1070 + oy
    p.rr([x0, y0, x1, y1], 18, fill=PAPER, shadow=True)
    with p.flat():
        p.rect([x0 + 40, y0 + 40, x1 - 40, y0 + 44], fill=PAPER_D)
        p.text((x0 + 50, y0 + 84), "UNITED STATES PATENT", f2("anton", 34), INKB, anchor="lm")
        p.text((x1 - 50, y0 + 84), "5,083,638", f2("anton", 34), INKB, anchor="rm")
        p.text((x0 + 50, y0 + 134), "AUTOMATED POINT-OF-SALE MACHINE", f2("dm", 28), INKB, anchor="lm")
        kn = prog(t, a9 + 0.2, a9 + 0.5)
        p.text((x0 + 50, y0 + 178), "INVENTOR: HOWARD SCHNEIDER", f2("dm", 28), mix(PAPER, INKB, kn), anchor="lm")
        p.rect([x0 + 40, y0 + 206, x1 - 40, y0 + 209], fill=PAPER_D)
    # line drawing: scanner, packing scale, bag
    LW = 5
    dy = oy - 30
    # an item drops into the bag over and over, pressing the packing scale
    if k > 0.9:
        u = ((t - a9) % 2.0) / 2.0
        ty = lerp(700, 790, clamp(u / 0.35) ** 2)
        if u < 0.85:
            tin(p, 680, ty + dy, 0.5, lbl=False)
        press = bump(u, 0.35, 0.4, 0.7, 0.85)
        if press > 0:
            for xx in (600, 680, 760):
                p.arrow((xx, 900 + dy), (xx, 900 + dy + 34 * press), RED, 6, 16)
    p.rect([250, 880 + dy, 830, 890 + dy], fill=INKB)                       # counter
    p.rr([270, 720 + dy, 330, 880 + dy], 8, outline=INKB, width=LW)        # scanner tower
    p.rect([330, 860 + dy, 470, 880 + dy], outline=INKB, width=LW)         # scanner bed
    p.rr([560, 860 + dy, 800, 880 + dy], 4, outline=INKB, width=LW)        # packing scale
    p.rr([600, 720 + dy, 760, 858 + dy], 14, outline=INKB, width=LW)       # bag
    p.arc([615, 680 + dy, 675, 750 + dy], 180, 360, INKB, LW)
    p.arc([685, 680 + dy, 745, 750 + dy], 180, 360, INKB, LW)
    for i in range(6):
        p.line([(250 + i * 116, 890 + dy), (230 + i * 116, 910 + dy)], INKB, 3)
    with p.flat():
        p.text((300, 955 + dy), "SCANNER", f2("dm", 26), INKB)
        p.text((800, 955 + dy), "PACKING SCALE", f2("dm", 26), INKB, anchor="rm")
    kc = prog(t, WT(9, 7) - 0.2, WT(9, 7) + 0.3)
    if kc > 0:
        r = 150 * eback(kc)
        p.ell([680 - r * 1.15, 800 + dy - r * 0.75, 680 + r * 1.15, 800 + dy + r * 0.75], outline=RED, width=8)
        pill(p, 680, 1010 + oy, "SCALE UNDER THE BAG", kc, bg=YEL, size=30)
    # granted stamp, year counting back to 1992
    ks = prog(t, p91 - 0.1, p91 + 0.2)
    if ks > 0:
        sc = eback(ks)
        cx, cy = 300, 1010 + oy
        p.rr([cx - 130 * sc, cy - 42 * sc, cx + 130 * sc, cy + 42 * sc], 14 * sc, outline=RED, width=7)
        yr = int(round(lerp(2026, 1992, eo(prog(t, p91, p91 + 0.8)))))
        p.text((cx, cy), f"GRANTED {yr}", f2("anton", max(8, int(36 * sc))), RED)

# ---------------- scene 7: comment ask + follow ----------------
@V.scene(10, 11)
def outro(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    gone = eio(prog(t, a11 - 0.25, a11 + 0.15))
    if gone < 1:
        dy = -1200 * gone
        k = eback(prog(t, a10 - 0.25, a10 + 0.2))
        x0, y0, x1, y1 = 170, 470 + dy, 910, 900 + dy
        p.rr([x0 - 22, y0 - 22, x1 + 22, y1 + 22], 40, fill=SCR_F)
        fl = 0.8 + 0.2 * math.sin(t * 9)
        with p.flat():
            p.rr([x0, y0, x1, y1], 26, fill=mix((140, 26, 36), RED, fl))
        p.text((540, y0 + 110), "UNEXPECTED ITEM", f2("anton", int(76 * k) + 1), WHITE)
        p.text((540, y0 + 215), "IN THE", f2("anton", int(76 * k) + 1), WHITE)
        p.text((540, y0 + 320), "BAGGING AREA", f2("anton", int(76 * k) + 1), WHITE)
        p.rr([510, y1 + 22, 570, y1 + 120], 4, fill=DARK)
        kb = prog(t, WT(10, 3) - 0.1, WT(10, 3) + 0.2)
        if kb > 0:
            pill(p, 540, 1080 + dy, "BLAMED?", kb, bg=YEL, size=56)
        comment_bubble(p, 820, 1060 + dy, prog(t, P(10, 1), P(10, 1) + 0.3), t, sc0=0.5)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    if fk > 0:
        pill(p, 575, 560, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 560, fk, t, a11 + 0.05)
        p.text((540, 720), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 850), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        sc = 0.8 * eback(fk)
        bob = 6 * math.sin(t * 3)
        tin(p, 470, 1010 + bob, sc)
        if sc > 0.1: tick(p, 610, 990, 40, fk)

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    t2s, t2f, t2d = tin2_times()
    out = [(0.05, "pop"), (T1S, "beep"), (T1F, "whoosh"), (T1D, "rustle"), (T1D + 0.5, "ding"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    a1, _ = L(1)
    out += [(a1, "pop"), (WT(1, 4) - 0.2, "thud"), (P(1, 1) + 0.15, "pop"), (P(1, 2) + 0.25, "boing")]
    out += [(t2s, "beep"), (t2f, "whoosh"), (t2d, "rustle"), (P(2, 3) - 0.05, "ding"), (P(2, 4) + 0.55, "beep")]
    a3, _ = L(3); a4, _ = L(4)
    land = a3 + 1.25
    out += [(a3 - 0.2, "whoosh"), (land, "rustle"), (a3 + 0.45, "pop"), (P(3, 1) + 0.35, "pop"), (P(3, 2), "alarm")]
    hb = P(4, 0) + 0.55
    out += [(a4 - 0.35, "whoosh"), (hb, "thud"), (hb + 0.35, "alarm"), (P(4, 2), "boing")]
    a5, _ = L(5); ts = a5 + 0.45
    out += [(ts, "beep"), (ts + 0.4, "whoosh"), (P(5, 1) + 0.2, "tick"), (P(5, 1) + 0.9, "tick"), (P(5, 1) + 1.6, "tick"),
            (P(5, 2) + 0.2, "whoosh"), (P(5, 3), "alarm")]
    a6, _ = L(6)
    out += [(a6 + 0.2, "pop"), (P(6, 1) + 0.3, "pop"), (P(6, 2) + 0.1, "rustle"), (P(6, 2) + 0.5, "ding"),
            (P(6, 2) + 1.15, "rustle"), (P(6, 2) + 1.55, "ding")]
    a7, _ = L(7); p72, p73 = P(7, 2), P(7, 3)
    out += [(a7, "pop"), (p72 - 0.1, "pop")]
    out += [(p72 + 0.05 + i * ((p73 - p72 + 0.6) / 10) + 0.1, "tick") for i in range(10)]
    out += [(p73 + 1.7, "ding")]
    a8, _ = L(8); fr = P(8, 1) + 0.1
    out += [(a8 + 0.15, "pop"), (WT(8, 7), "pop"), (fr, "thud"), (fr + 0.45, "beep"), (P(8, 1) + 0.9, "pop")]
    a9, _ = L(9)
    out += [(a9 - 0.2, "whoosh"), (WT(9, 7) - 0.2, "pop"), (P(9, 1), "thud")]
    a10, _ = L(10); a11, _ = L(11)
    out += [(a10 - 0.2, "alarm"), (WT(10, 3), "pop"), (P(10, 1), "pop"), (a11 + 0.05, "pop")]
    return out

if __name__ == "__main__":
    V.main()
