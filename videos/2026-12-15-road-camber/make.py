"""Episode 40 (long): Why are roads higher in the middle? Made 15 Dec 2026 for the 19:00 slot.
    python3 -I videos/2026-12-15-road-camber/make.py tts | stills ... | render videos/2026-12-15-road-camber.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "road-camber", episode=40, title="Why are roads *higher* in the *middle*?",
    lines=[
        "That road isn't flat. It's secretly shaped like a roof.",
        "The middle is the highest point, so rain runs off to both sides, instead of sitting on top.",
        "Build it flat, and the rain sits in puddles. Hit one fast, and your tyres can ride up on a layer of water and lose their grip.",
        "Water left sitting also seeps into tiny cracks. When it freezes, it expands and pushes them wider, until traffic breaks the surface. That's how many potholes start.",
        "So instead, the water runs to the edge, along the kerb, and down the drain.",
        "The slope is tiny, about two centimetres for every metre, so you barely feel it in the steering. Even so, it can make some cars drift gently towards the kerb.",
        "On sharper bends, the roof shape disappears. The whole road tips towards the inside of the curve, so turning takes less effort, and all the rain drains to the inside.",
        "Engineers call it camber, and it's an old trick. Roman roads in Britain had a cambered middle too, nearly two thousand years ago.",
        "Is the road outside your house higher in the middle? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "That road isn't *flat*. It's secretly shaped like a *roof*.",
        "The *middle* is the highest point, so rain runs off to *both sides*, instead of sitting on top.",
        "Build it *flat*, and the rain sits in *puddles*. Hit one fast, and your tyres can ride up on a *layer of water* and lose their *grip*.",
        "Water left sitting also seeps into tiny *cracks*. When it *freezes*, it expands and pushes them wider, until traffic breaks the surface. That's how many *potholes* start.",
        "So instead, the water runs to the *edge*, along the *kerb*, and down the *drain*.",
        "The slope is *tiny*, about *2 cm* for every metre, so you barely feel it in the *steering*. Even so, it can make some cars *drift* gently towards the kerb.",
        "On sharper *bends*, the roof shape disappears. The whole road *tips* towards the inside of the curve, so turning takes *less effort*, and all the rain drains to the *inside*.",
        "Engineers call it *camber*, and it's an old trick. *Roman* roads in Britain had a cambered middle too, nearly *2,000 years* ago.",
        "Is the road outside your house *higher* in the middle? Tell me in the *comments*.",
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
    rng = np.random.default_rng(40)
    if kind == "rain":                      # two seconds of soft rain with a few drops
        n = int(2.1 * sr)
        noise = rng.standard_normal(n)
        sig = np.convolve(noise, np.ones(2) / 2, "same") - np.convolve(noise, np.ones(10) / 10, "same")
        out = 0.10 * sig
        for _ in range(45):
            a = int(rng.integers(0, n - 2000)); f = rng.uniform(1800, 4200)
            tt = np.arange(900) / sr
            out[a:a + 900] += 0.10 * np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.006)
        return out * _env2(n, sr, 0.25, 0.25)
    if kind in ("gush", "gush_s"):          # running water
        d = 1.1 if kind == "gush" else 0.6
        n = int(d * sr)
        noise = rng.standard_normal(n)
        sig = np.convolve(noise, np.ones(3) / 3, "same") - np.convolve(noise, np.ones(24) / 24, "same")
        tt = np.arange(n) / sr
        am = 0.85 + 0.15 * np.sin(2 * np.pi * 11 * tt) * np.sin(2 * np.pi * 3.3 * tt)
        return 0.32 * sig * am * _env2(n, sr, 0.08, 0.3)
    if kind == "drip":
        n = int(0.09 * sr); tt = np.arange(n) / sr
        f = 1300 * np.exp(-tt * 14) + 500
        return 0.45 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt / 0.03)
    if kind == "splash":
        n = int(0.4 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        sig = np.convolve(noise, np.ones(2) / 2, "same") - np.convolve(noise, np.ones(16) / 16, "same")
        return 0.55 * sig * np.minimum(1, tt / 0.004) * np.exp(-tt / 0.09)
    if kind == "hiss":                      # tyre through water
        n = int(1.3 * sr)
        noise = rng.standard_normal(n)
        sig = np.convolve(noise, np.ones(4) / 4, "same") - np.convolve(noise, np.ones(30) / 30, "same")
        return 0.30 * sig * _env2(n, sr, 0.15, 0.4)
    if kind == "crack":
        n = int(0.16 * sr); tt = np.arange(n) / sr
        sig = rng.standard_normal(n) * np.exp(-tt / 0.012)
        sig += 0.5 * rng.standard_normal(n) * (rng.random(n) < 0.05) * np.exp(-tt / 0.06)
        return 0.6 * sig
    if kind == "crunch":                    # ice forming
        n = int(0.55 * sr); out = np.zeros(n)
        for _ in range(26):
            a = int(rng.integers(0, n - 600)); tt = np.arange(500) / sr
            out[a:a + 500] += rng.uniform(0.2, 0.45) * np.sin(2 * np.pi * rng.uniform(2500, 5200) * tt) * np.exp(-tt / 0.004)
        return out * _env2(n, sr, 0.02, 0.1)
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
ASPH, ASPH_D, ASPH_L = (62, 66, 78), (42, 45, 54), (96, 102, 116)
GRAVEL, GRAVEL_D = (132, 112, 92), (100, 84, 68)
SOIL = (74, 58, 48)
KERB = (200, 204, 212)
GRASS, GRASS_D = (72, 146, 86), (52, 112, 66)
PAVE, PAVE_D = (150, 154, 164), (120, 124, 134)
LINEC = (244, 244, 236)
WATER, WATER_D, WATER_L = (70, 160, 240), (44, 110, 196), (170, 222, 255)
ICE = (214, 244, 255)
CAR, CAR_D = (232, 86, 82), (176, 58, 58)
GLASS = (150, 205, 236)
TYRE = (32, 34, 40)
RIM, RIM_D = (196, 202, 212), (130, 138, 150)
TILE, TILE_D = (198, 90, 76), (150, 62, 52)
STONE, STONE_D, STONE_L = (168, 160, 148), (126, 118, 106), (206, 198, 184)
BLUEPRINT = (34, 76, 140)
HOLE = (24, 26, 32)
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

def dashed(p, a, b, fill, width=5, dash=22, gap=14, phase=0.0):
    L_ = math.dist(a, b)
    if L_ < 1: return
    ux, uy = (b[0] - a[0]) / L_, (b[1] - a[1]) / L_
    d = -(phase % (dash + gap))
    while d < L_:
        s0, s1 = max(0.0, d), min(L_, d + dash)
        if s1 > s0:
            p.line([(a[0] + ux * s0, a[1] + uy * s0), (a[0] + ux * s1, a[1] + uy * s1)], fill, width)
        d += dash + gap

def octo(x0, y0, x1, y1, r):
    return [(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r), (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r)]

def xform(cx, cy, ang, sc=1.0):
    c, s = math.cos(ang), math.sin(ang)
    def T(pts):
        return [(cx + (x * c - y * s) * sc, cy + (x * s + y * c) * sc) for x, y in pts]
    return T

def poly_upto(pts, u):
    """The first fraction u of a polyline."""
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(segs) * clamp(u)
    out = [pts[0]]
    for i, s in enumerate(segs):
        if tot >= s:
            out.append(pts[i + 1]); tot -= s
        else:
            k = tot / max(s, 1e-6)
            out.append((lerp(pts[i][0], pts[i + 1][0], k), lerp(pts[i][1], pts[i + 1][1], k)))
            break
    return out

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

# ---------------- asks (comment + follow), top slot ----------------
ASK = (4.0, 8.0)
FOLLOW = (8.4, 12.4)
QTEXT = "IS YOUR ROAD HIGHER IN THE MIDDLE?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 118, TOP, kq, t, sc0=0.34)
        pill(p, 590, TOP, QTEXT, kq, bg=WHITE, size=32)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- the road seen end-on (cross-section) ----------------
X0, X1, XC = 150, 930, 540
HALF = (X1 - X0) / 2

def surf_fn(by, h, s=0.0, th=0.0):
    """Surface y at x: a roof of height h, blended (s: 0..1) into one slope that is th higher on the right."""
    def f(x):
        u = clamp((x - XC) / HALF, -1, 1)
        return by - lerp(h * (1 - abs(u)), th * (u + 1) / 2, s)
    return f

def road_section(p, f, deep=1150, dx=0.0, centre_line=True):
    xs = [X0 + (X1 - X0) * i / 48 for i in range(49)]
    top = [(x + dx, f(x)) for x in xs]
    with p.flat():
        for side in (-1, 1):                     # verges and kerbs
            xe = X0 if side < 0 else X1
            ye = f(xe)
            gx0, gx1 = (60, xe - 34) if side < 0 else (xe + 34, 1000)
            p.rect([gx0 + dx, ye - 30, gx1 + dx, deep], fill=SOIL)
            p.rect([gx0 + dx, ye - 34, gx1 + dx, ye - 22], fill=GRASS)
            kx0, kx1 = (xe - 34, xe + 2) if side < 0 else (xe - 2, xe + 34)
            p.rect([kx0 + dx, ye - 34, kx1 + dx, ye + 70], fill=KERB)
            p.rect([kx0 + dx, ye - 34, kx1 + dx, ye - 28], fill=WHITE)
        p.poly(top + [(X1 + dx, deep), (X0 + dx, deep)], GRAVEL)
        for k in range(70):
            gx = X0 + 10 + ((k * 0.618) % 1.0) * (X1 - X0 - 20)
            gy = f(gx) + 60 + ((k * 0.414) % 1.0) * max(0, deep - f(gx) - 70)
            if gy < deep - 6:
                p.circle(gx + dx, gy, 5 + (k % 3) * 2, fill=GRAVEL_D)
        p.poly(top + [(x + dx, f(x) + 46) for x in reversed(xs)], ASPH)
        p.line(top, ASPH_L, 4)
        if centre_line:
            p.poly([(XC - 22 + dx, f(XC - 22) - 1), (XC + 22 + dx, f(XC + 22) - 1), (XC + 22 + dx, f(XC + 22) + 6), (XC - 22 + dx, f(XC - 22) + 6)], LINEC)

def gutter_pool(p, f, side, depth, dx=0.0):
    """Water collected in the channel against a kerb (side -1 left, 1 right)."""
    if depth < 1: return
    xe = X0 if side < 0 else X1
    ye = f(xe)
    lvl = ye - depth
    x = xe
    for _ in range(200):
        if f(x - side * 4) <= lvl or abs(x - xe) > 300: break
        x -= side * 4
    with p.flat():
        xs = [xe - side * abs(x - xe) * i / 10 for i in range(11)]
        pts = [(xe + dx, ye + 1), (xe + dx, lvl), (x + dx, lvl)] + [(xx + dx, f(xx) + 1) for xx in reversed(xs)]
        p.poly(pts, WATER)
        p.line([(xe + dx, lvl), (x + dx, lvl)], WATER_L, 3)

def rain_on(p, f, t, n=24, y_top=440, seed=0, dx=0.0, slide=1.0, avoid=None):
    """Rain falling onto the surface f; drops slide downhill once they land."""
    xmin, xmax = X0 + 14, X1 - 14
    for k in range(n):
        fr = (k * 0.6180339 + seed * 0.37) % 1.0
        x = xmin + (xmax - xmin) * fr
        if avoid and avoid[0] < x < avoid[1]: continue
        per = 1.05 + 0.4 * ((k * 0.414 + seed * 0.2) % 1.0)
        ph = ((t + k * 0.29 + seed) % per) / per
        fall = 0.45
        ys = f(x)
        if ph < fall:
            y = lerp(y_top, ys - 6, ph / fall)
            p.line([(x + dx, y - 30), (x + dx, y)], WATER_L, 4)
        else:
            age = (ph - fall) / (1 - fall)
            dyy = f(x + 2) - f(x - 2)
            sgn = 1 if dyy > 0.01 else (-1 if dyy < -0.01 else 0)
            steep = clamp(abs(dyy) / 4 * 3.2)
            xb = clamp(x + sgn * slide * steep * 330 * age, X0 + 4, X1 - 4)
            if age < 0.25:
                rr = 6 + 40 * age
                p.arc([x + dx - rr, ys - rr * 0.4, x + dx + rr, ys + rr * 0.4], 180, 360, WATER_L, 3)
            r = 7 * (1 - 0.5 * age)
            p.circle(xb + dx, f(xb) - r + 1, r, fill=WATER_L)

def car_front(p, cx, cy, ang, sc, t, col=CAR, col_d=CAR_D):
    """Car seen from the front; (cx, cy) is the middle of where the tyres touch the road."""
    T = xform(cx, cy, ang, sc)
    p.poly(T(octo(-112, -48, -66, 0, 10)), TYRE)
    p.poly(T(octo(66, -48, 112, 0, 10)), TYRE)
    p.poly(T(octo(-124, -104, 124, -22, 20)), col)
    p.poly(T([(-90, -102), (90, -102), (68, -166), (-68, -166)]), col_d)
    p.poly(T([(-78, -108), (78, -108), (60, -158), (-60, -158)]), GLASS)
    p.poly(T(octo(-146, -118, -122, -100, 5)), col_d)
    p.poly(T(octo(122, -118, 146, -100, 5)), col_d)
    for sx in (-1, 1):
        p.poly(T(octo(sx * 86 - 22, -80, sx * 86 + 22, -58, 8)), (255, 244, 200))
    p.poly(T(octo(-48, -70, 48, -48, 8)), DARK)
    p.poly(T(octo(-34, -42, 34, -28, 3)), WHITE)
    for k, px in enumerate((-30, 34)):
        a = -math.pi + 0.18 + 1.25 * (0.5 - 0.5 * math.cos(t * 4.6 + k * 0.15))
        p.line(T([(px, -112), (px + 46 * math.cos(a), -112 + 46 * math.sin(a))]), DARK, 5 * sc)

def tyre_side(p, cx, cy, r, ang):
    p.circle(cx, cy, r, fill=TYRE)
    for k in range(18):
        a = ang + k * 2 * math.pi / 18
        T = xform(cx + (r - 5) * math.cos(a), cy + (r - 5) * math.sin(a), a)
        p.poly(T([(-7, -9), (7, -9), (7, 9), (-7, 9)]), (52, 55, 64))
    p.circle(cx, cy, r * 0.6, fill=RIM)
    p.circle(cx, cy, r * 0.48, fill=RIM_D)
    for k in range(5):
        a = ang + k * 2 * math.pi / 5
        p.line([(cx, cy), (cx + r * 0.5 * math.cos(a), cy + r * 0.5 * math.sin(a))], RIM, max(4, r * 0.1))
    p.circle(cx, cy, r * 0.13, fill=RIM)

def car_top(p, cx, cy, ang, sc=1.0, col=CAR, col_d=CAR_D):
    """Car seen from above, nose pointing up (ang rotates it)."""
    T = xform(cx, cy, ang, sc)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.poly(T(octo(sx * 66 - 12, sy * 66 - 22, sx * 66 + 12, sy * 66 + 22, 5)), TYRE)
    p.poly(T(octo(-62, -116, 62, 112, 30)), col)
    p.poly(T([(-50, -48), (50, -48), (40, -10), (-40, -10)]), GLASS)
    p.poly(T(octo(-42, -10, 42, 50, 10)), col_d)
    p.poly(T([(-40, 50), (40, 50), (48, 76), (-48, 76)]), GLASS)
    for sx in (-1, 1):
        p.poly(T(octo(sx * 40 - 14, -116, sx * 40 + 14, -104, 4)), (255, 244, 200))

def steering_wheel(p, cx, cy, r, ang):
    p.circle(cx, cy, r + max(3, r * 0.05), fill=(120, 130, 150))
    p.circle(cx, cy, r, fill=DARK)
    p.circle(cx, cy, r * 0.78, fill=(14, 22, 38))
    for a0 in (math.pi * 0.5, math.pi * 0.5 + 2.2, math.pi * 0.5 - 2.2):
        a = a0 + ang
        p.line([(cx, cy), (cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a))], DARK, r * 0.16)
    p.circle(cx, cy, r * 0.24, fill=(60, 64, 74))
    a = -math.pi / 2 + ang
    p.circle(cx + r * 0.89 * math.cos(a), cy + r * 0.89 * math.sin(a), r * 0.09, fill=YEL)

def roof_tiles(p, f, lift):
    """A tiled roof the same shape as the road surface f, `lift` px above it."""
    xs = [X0 - 30 + (X1 - X0 + 60) * i / 24 for i in range(25)]
    yy = lambda x: f(clamp(x, X0, X1)) - lift
    top = [(x, yy(x) - 46) for x in xs]
    with p.flat():
        p.poly(top + [(x, yy(x)) for x in reversed(xs)], TILE)
        for j in (1, 2):
            p.line([(x, yy(x) - 46 * j / 3) for x in xs], TILE_D, 3)
        for i in range(0, 25, 2):
            x = xs[i]
            p.line([(x, yy(x) - 46), (x, yy(x))], TILE_D, 3)
        p.line(top, (230, 130, 112), 4)

# ---------------- scene 1: the road is a roof ----------------
BY1 = 1040
H1 = 170
CSC = 1.2

@V.scene(0, 1)
def hook(p, t, L):
    a0, e0 = L(0); a1, e1 = L(1)
    h = H1 * eback(prog(t, 0.35, 1.0))
    f = surf_fn(BY1, h)
    road_section(p, f)
    rain_on(p, f, t, n=26, avoid=(150, 505))
    for side, ph in ((-1, 0), (1, 1)):
        gutter_pool(p, f, side, 10 * prog(t, 1.0, 3.0) + 2 * math.sin(t * 5 + ph))
    cx = 330                                   # car in the left lane, leaning with the slope
    car_front(p, cx, f(cx) + 2, math.atan2(f(cx + 1) - f(cx - 1), 2), CSC, t)
    kn = bump(t, 0.95, 1.25, WT(0, 9) - 0.3, WT(0, 9))
    if kn > 0:
        pill(p, 760, 640, "NOT FLAT!", kn, bg=YEL, size=54)
    # a roof drops onto it and fits exactly
    tr = WT(0, 9) - 0.25
    kr = prog(t, tr, tr + 0.45)
    if kr > 0 and t < a1 + 0.8:
        lift = lerp(330, 0, eio(kr)) + 420 * eio(prog(t, a1 + 0.2, a1 + 0.8))
        roof_tiles(p, f, lift + 4)
        if kr >= 1 and t < a1 + 0.3:
            for j, (sx, sy) in enumerate(((X0 - 10, f(X0) - 50), (X1 + 10, f(X1) - 50), (XC, f(XC) - 80))):
                sparkle(p, sx, sy, 22 * pulse(t + j * 0.3, 0.6) + 6)
    kl = bump(t, tr + 0.5, tr + 0.8, ASK[0] - 0.3, ASK[0] - 0.05)
    if kl > 0:
        pill(p, 540, 600, "SHAPED LIKE A ROOF", kl, bg=YEL, size=50)
    # "the middle is the highest point"
    kh = bump(t, WT(1, 4), WT(1, 4) + 0.4, P(1, 1) + 0.6, P(1, 1) + 0.9)
    if kh > 0:
        y = f(XC)
        dashed(p, (X0, y), (lerp(X0, X1, eo(kh)), y), YEL, 5, phase=t * 40)
        p.arrow((XC, y - 150), (XC, y - 22), YEL, 9, 28)
        pill(p, XC, y - 196, "HIGHEST POINT", kh, bg=YEL, size=40)
    # "runs off to both sides"
    kb = prog(t, WT(1, 8), WT(1, 8) + 0.4) * (1 - prog(t, e1 + 0.1, e1 + 0.3))
    if kb > 0:
        for side in (-1, 1):
            xa, xb = XC + side * 70, XC + side * (70 + 260 * eo(kb))
            p.arrow((xa, f(xa) - 240), (xb, f(xb) - 240), WHITE, 12, 36)
        pill(p, 540, 600, "BOTH SIDES", kb * (1 - prog(t, P(1, 2) - 0.2, P(1, 2))), bg=WHITE, size=44)
    kt = prog(t, P(1, 2) + 0.1, P(1, 2) + 0.4)
    if kt > 0:
        pill(p, 540, 600, "NO PUDDLES ON TOP", kt, bg=GREEN, size=44)
        tick(p, 880, 600, 34, prog(t, P(1, 2) + 0.4, P(1, 2) + 0.7))
    early_asks(p, t)

# ---------------- scene 2: flat road -> puddles -> aquaplaning ----------------
G2 = 990
PUDS = [(250, 90), (470, 120), (700, 100), (870, 60)]

@V.scene(2)
def flat_road(p, t, L):
    a2, e2 = L(2)
    sw = eio(prog(t, P(2, 2) - 0.35, P(2, 2) + 0.15))      # slide over to the tyre close-up
    if sw < 1:
        dx = -1100 * sw
        h = H1 * (1 - eio(prog(t, a2, a2 + 0.7)))
        f = surf_fn(BY1, h)
        road_section(p, f, dx=dx)
        kp = prog(t, a2 + 0.6, P(2, 1) + 1.0)                 # puddles grow once it's flat
        for j, (px, w) in enumerate(PUDS):
            ww = w * eo(clamp(kp * 1.4 - j * 0.12)) * (1 + 0.04 * math.sin(t * 4 + j))
            if ww > 4:
                with p.flat():
                    p.ell([px - ww + dx, f(px) - 9, px + ww + dx, f(px) + 7], fill=WATER)
                    p.ell([px - ww * 0.6 + dx, f(px) - 6, px + ww * 0.2 + dx, f(px) - 1], fill=WATER_L)
        rain_on(p, f, t, n=26, dx=dx, avoid=(150, 505))
        car_front(p, 330 + dx, f(330) + 2, math.atan2(f(331) - f(329), 2), CSC, t)
        kf = bump(t, a2 + 0.35, a2 + 0.65, P(2, 1) - 0.2, P(2, 1))
        if kf > 0:
            pill(p, 540 + dx, 640, "FLAT", kf, bg=WHITE, size=60)
            dashed(p, (X0 + dx, f(XC) - 30), (X1 + dx, f(XC) - 30), WHITE, 4, phase=t * 30)
        kq = prog(t, WT(2, 8), WT(2, 8) + 0.35)
        if kq > 0:
            pill(p, 540 + dx, 640, "PUDDLES", kq, bg=WATER_L, size=60)
            cross(p, 790 + dx, 640, 40, prog(t, WT(2, 8) + 0.3, WT(2, 8) + 0.55), t - WT(2, 8) - 0.3)
    if sw > 0:
        tyre_scene(p, t, 1100 * (1 - sw))
    early_asks(p, t)

def tyre_scene(p, t, dx):
    speed = 900
    tw = P(2, 3) + 0.4                     # the tyre meets the water
    lift = 26 * eo(prog(t, tw, tw + 0.6))
    cx, r = 380 + dx, 128
    cy = G2 - r - lift
    with p.flat():                          # road, scrolling
        p.rect([60 + dx, G2, 1000 + dx, 1150], fill=GRAVEL)
        p.rect([60 + dx, G2, 1000 + dx, G2 + 54], fill=ASPH)
        p.line([(60 + dx, G2), (1000 + dx, G2)], ASPH_L, 4)
        for k in range(14):
            x = 60 + ((k * 97 - t * speed) % 920)
            p.rect([x + dx, G2 + 16 + (k % 3) * 10, x + 26 + dx, G2 + 22 + (k % 3) * 10], fill=ASPH_D)
    for k in range(5):                      # speed streaks
        y = 480 + k * 50
        x = 1000 - ((t * 1400 + k * 230) % 900)
        p.line([(x + dx, y), (x + 120 + dx, y)], (90, 120, 160), 5)
    # the puddle: a layer of water sliding in from the right
    if t > tw - 0.9:
        xp0 = lerp(1000, cx - dx - r * 0.2, eio(prog(t, tw - 0.9, tw))) + dx
        with p.flat():
            p.rect([xp0, G2 - 20, 1000 + dx, G2], fill=WATER)
            p.line([(xp0, G2 - 20), (1000 + dx, G2 - 20)], WATER_L, 3)
            for k in range(6):
                x = xp0 + ((k * 120 - t * speed * 0.9) % max(40, 1000 + dx - xp0))
                p.line([(x, G2 - 12), (min(1000 + dx, x + 40), G2 - 12)], WATER_L, 3)
    kw = prog(t, tw, tw + 0.5)              # water wedge under and in front of the tyre
    if kw > 0:
        with p.flat():
            p.rect([cx - r * 0.85, G2 - lift - 14, cx + r * 0.95, G2], fill=WATER)
            p.poly([(cx + r * 0.55, G2 - 20), (cx + r * 1.0, G2 - 20 - 70 * kw), (cx + r * 1.45, G2 - 20)], WATER_L)
        for k in range(10):
            u = ((t * 2.2 + k / 10) % 1.0)
            p.circle(cx - r * 0.6 - 260 * u, G2 - 30 - 200 * u + 300 * u * u, 9 * (1 - u) * kw + 2, fill=WATER_L)
    with p.flat():                          # car body above the tyre (front of the car on the right)
        bt = cy - r - 10
        p.poly([(cx - 320, bt - 120), (cx - 250, bt - 120), (cx - 120, bt - 10), (cx - 320, bt - 10)], CAR_D)
        p.poly([(cx - 312, bt - 110), (cx - 256, bt - 110), (cx - 146, bt - 16), (cx - 312, bt - 16)], GLASS)
        p.poly([(cx - 320, bt - 12), (cx + 150, bt - 12), (cx + 230, bt + 40), (cx + 236, cy + 10), (cx - 320, cy + 10)], CAR)
        p.line([(cx - 320, bt + 40), (cx + 200, bt + 40)], CAR_D, 5)
        p.rr([cx + 196, bt + 30, cx + 236, bt + 60], 8, fill=(255, 244, 200))
        p.poly([(cx + (r + 16) * math.cos(math.radians(a)), cy + (r + 16) * math.sin(math.radians(a))) for a in range(180, 361, 10)], DARK)
    wob = 4 * math.sin(t * 31) * prog(t, WT(2, 24), WT(2, 24) + 0.3)
    tyre_side(p, cx + wob, cy, r, t * speed / r * (1.25 if lift > 10 else 1.0))
    kl = prog(t, WT(2, 20), WT(2, 20) + 0.35)
    if kl > 0:
        pill(p, 790 + dx, 800, "LAYER OF WATER", kl, bg=WATER_L, size=36)
        p.arrow((700 + dx, 836), (cx + r * 0.5, G2 - lift - 4), WHITE, 7, 24)
    kg = prog(t, WT(2, 24) - 0.1, WT(2, 24) + 0.4)
    if kg > 0:
        gx0, gy = 660 + dx, 560
        p.rr([gx0 - 6, gy - 6, gx0 + 306, gy + 46], 14, fill=SLATE)
        g = clamp(1 - 0.92 * prog(t, WT(2, 24), WT(2, 26) + 0.3))
        p.rr([gx0, gy, gx0 + max(20, 300 * g), gy + 40], 10, fill=mix(RED, GREEN, g))
        p.text((gx0 - 64, gy + 20), "GRIP", f2("anton", 40), WHITE)
    kn = prog(t, WT(2, 26), WT(2, 26) + 0.35)
    if kn > 0:
        pill(p, 810 + dx, 680, "NO GRIP!", kn, bg=RED, fg=WHITE, size=44)

# ---------------- scene 3: frozen cracks -> potholes ----------------
S3 = 620
MAIN = [(540, 620), (528, 662), (552, 702), (536, 746)]
LEFTC = [(536, 746), (462, 762), (432, 692), (446, 620)]
RIGHTC = [(536, 746), (640, 766), (656, 690), (640, 620)]
HOLE_PTS = [(446, 620), (640, 620), (656, 690), (640, 766), (536, 746), (462, 762), (432, 692)]

def thermometer(p, cx, cy, level):
    p.rr([cx - 22, cy - 150, cx + 22, cy + 40], 22, fill=WHITE)
    p.circle(cx, cy + 56, 34, fill=WHITE)
    col = mix(BLUE, RED, level)
    p.circle(cx, cy + 56, 24, fill=col)
    with p.flat():
        p.rr([cx - 9, cy + 40 - 170 * level, cx + 9, cy + 50], 8, fill=col)
    p.line([(cx + 26, cy - 50), (cx + 46, cy - 50)], WHITE, 4)
    p.text((cx + 76, cy - 50), "0°", f2("anton", 40), WHITE)

def snowflake(p, cx, cy, r, ang):
    for k in range(3):
        a = ang + k * math.pi / 3
        p.line([(cx - r * math.cos(a), cy - r * math.sin(a)), (cx + r * math.cos(a), cy + r * math.sin(a))], ICE, 4)

@V.scene(3)
def potholes(p, t, L):
    a3, e3 = L(3)
    p30, p31, p32, p33, p34 = (P(3, k) for k in range(5))
    kfz = prog(t, p31 + 0.1, p31 + 0.8)                 # freezing
    tb = WT(3, 20) - 0.1                                  # the surface breaks
    broken = t > tb
    if kfz > 0 and t < tb + 0.4:                          # icy tint while frozen
        with p.flat():
            p.rect([60, 420, 1000, S3], fill=(150, 210, 255, int(46 * kfz * (1 - prog(t, tb, tb + 0.4)))))
    with p.flat():                                        # road layers, close up
        p.rect([60, 1000, 1000, 1150], fill=SOIL)
        p.rect([60, 800, 1000, 1000], fill=GRAVEL)
        for k in range(46):
            p.circle(70 + ((k * 0.618) % 1.0) * 920, 812 + ((k * 0.414) % 1.0) * 176, 7 + (k % 3) * 3, fill=GRAVEL_D)
        p.rect([60, S3, 1000, 800], fill=ASPH)
        for k in range(60):
            p.circle(70 + ((k * 0.7548) % 1.0) * 920, S3 + 14 + ((k * 0.5698) % 1.0) * 166, 4 + (k % 2) * 2, fill=ASPH_L if k % 3 else ASPH_D)
        p.line([(60, S3), (1000, S3)], ASPH_L, 5)
        p.text((150, 720), "ROAD", f2("anton", 40), (120, 126, 140))
        kpud = 1 - prog(t, p30 + 1.2, p30 + 2.4)          # the puddle sitting on top drains into the crack
        if kpud > 0.02 and not broken:
            w = 300 * kpud
            p.ell([540 - w, S3 - 14 * kpud, 540 + w, S3 + 6], fill=WATER)
    wid = 6 + 16 * eback(prog(t, WT(3, 12), WT(3, 12) + 0.6)) + 8 * eback(prog(t, WT(3, 14), WT(3, 14) + 0.6))
    side_u = prog(t, WT(3, 14) - 0.1, WT(3, 16) + 0.3)
    fill_u = prog(t, WT(3, 4), WT(3, 7) + 0.3)
    wcol = mix(WATER, ICE, kfz)
    if not broken:
        p.line(MAIN, HOLE, max(4, wid))
        if fill_u > 0:
            p.line(poly_upto(MAIN, fill_u), wcol, max(3, wid - 4))
        if side_u > 0:
            for c in (LEFTC, RIGHTC):
                p.line(poly_upto(c, side_u), HOLE, max(4, wid * 0.7))
                p.line(poly_upto(c, side_u), wcol, max(3, wid * 0.7 - 5))
        if 0 < fill_u < 1:
            for k in range(4):
                u = ((t * 1.6 + k / 4) % 1.0)
                p.circle(540 + 30 * (1 - u) * (1 if k % 2 else -1), S3 - 30 + 44 * u, 7, fill=WATER_L)
    else:
        with p.flat():
            p.poly(HOLE_PTS, HOLE)
            kw = prog(t, tb + 1.0, tb + 2.2)
            if kw > 0:
                p.poly([(452, 742 - 26 * kw), (632, 742 - 26 * kw), (640, 766), (536, 746), (462, 762)], WATER_D)
        u = prog(t, tb, tb + 0.7)
        for k, (x0, y0, dxk, size) in enumerate(((470, 650, -260, 34), (520, 690, -150, 28), (600, 660, 210, 36),
                                                 (560, 720, 120, 24), (640, 690, 300, 26), (500, 640, -330, 22))):
            x = x0 + dxk * eo(u)
            y = lerp(y0, S3 - size * 0.7, eo(u)) - 160 * math.sin(math.pi * u)
            T = xform(x, y, u * 3 + k, 1.0)
            p.poly(T([(-size, -size * 0.6), (size * 0.8, -size * 0.8), (size, size * 0.5), (-size * 0.5, size * 0.7)]), ASPH_L)
        if u < 1:
            for k in range(8):
                a = math.pi + k * math.pi / 7
                rr = 40 + 160 * u
                p.circle(545 + rr * math.cos(a), S3 + rr * math.sin(a) * 0.5, 12 * (1 - u) + 1, fill=(150, 150, 160))
    kc = bump(t, WT(3, 7), WT(3, 7) + 0.35, p31 - 0.2, p31)
    if kc > 0:
        pill(p, 740, 500, "TINY CRACKS", kc, bg=WHITE, size=44)
        p.arrow((690, 540), (565, 640), WHITE, 7, 24)
    if kfz > 0 and t < tb + 0.6:
        thermometer(p, 890, 520, lerp(0.62, 0.12, kfz))
        for k in range(10):
            u = ((t * 0.35 + k * 0.137) % 1.0)
            snowflake(p, 100 + ((k * 0.618) % 1.0) * 680, 430 + 170 * u, 14, t + k)
        pill(p, 300, 500, "FREEZES", bump(t, WT(3, 10), WT(3, 10) + 0.35, p32 - 0.1, p32 + 0.2), bg=ICE, size=44)
    ke = bump(t, WT(3, 12), WT(3, 12) + 0.35, p33 - 0.2, p33)
    if ke > 0:
        for side in (-1, 1):
            p.arrow((540 + side * 40, 700), (540 + side * (60 + 90 * eo(ke)), 700), YEL, 10, 30)
        pill(p, 300, 500, "EXPANDS", ke, bg=YEL, size=44)
    kt = prog(t, p33 - 0.2, p33 + 1.9)                    # traffic: a tyre rolls over
    if 0 < kt < 1:
        r = 150
        x = lerp(-220, 1300, kt)
        tyre_side(p, x, S3 - r + 14 * math.exp(-((x - 545) / 90) ** 2), r, x / r)
        pill(p, 300, 500, "TRAFFIC", bump(t, WT(3, 18), WT(3, 18) + 0.3, p34 - 0.2, p34), bg=WHITE, size=44)
    kh = prog(t, WT(3, 25), WT(3, 25) + 0.35)
    if kh > 0:
        pill(p, 540, 500, "POTHOLE", kh, bg=RED, fg=WHITE, size=60)

# ---------------- scene 4: to the kerb and the drain; tiny slope; drift ----------------
RX0, RX1 = 200, 880               # road edges (top view)
DRAIN_Y = 1040

def street_top(p, t, dy=0.0, scroll=0.0, drains=True, glow=0.0):
    with p.flat():
        p.rect([60, 420 + dy, 172, 1150 + dy], fill=PAVE)
        p.rect([908, 420 + dy, 1000, 1150 + dy], fill=PAVE)
        for k in range(10):
            y = 420 + ((k * 80 + scroll) % 800)
            p.line([(60, y + dy), (172, y + dy)], PAVE_D, 3)
            p.line([(908, y + dy), (1000, y + dy)], PAVE_D, 3)
        p.rect([172, 420 + dy, RX0, 1150 + dy], fill=KERB)
        p.rect([RX1, 420 + dy, 908, 1150 + dy], fill=KERB)
        p.rect([RX0, 420 + dy, RX1, 1150 + dy], fill=ASPH)
        for k in range(30):
            gx = RX0 + 20 + ((k * 0.618) % 1.0) * (RX1 - RX0 - 40)
            gy = 430 + ((k * 0.414 * 800 + scroll) % 720)
            p.circle(gx, gy + dy, 4, fill=ASPH_D)
        for k in range(9):
            y = 360 + ((k * 110 + scroll) % 990)
            if y + 60 > 420 and y < 1150:
                p.rect([534, max(420, y) + dy, 546, min(1150, y + 60) + dy], fill=LINEC)
    if drains:
        for xd in (RX0 + 4, RX1 - 62):
            if glow > 0:
                g = 10 + 8 * pulse(t, 0.5)
                with p.flat():
                    p.rr([xd - g, DRAIN_Y - 40 - g + dy, xd + 58 + g, DRAIN_Y + 40 + g + dy], 10 + g, fill=mix(ASPH, YEL, 0.7 * glow))
            p.rr([xd, DRAIN_Y - 40 + dy, xd + 58, DRAIN_Y + 40 + dy], 6, fill=DARK)
            for j in range(5):
                y = DRAIN_Y - 32 + j * 16 + dy
                p.line([(xd + 8, y), (xd + 50, y)], (90, 96, 108), 5)

def water_paths(p, t, dy=0.0, n=24):
    """Drops land, run sideways to the nearer kerb, then along the gutter into the drain."""
    for k in range(n):
        x0 = RX0 + 40 + ((k * 0.6180339) % 1.0) * (RX1 - RX0 - 80)
        y0 = 460 + ((k * 0.414) % 1.0) * 520
        per = 2.2 + 0.6 * ((k * 0.73) % 1.0)
        ph = ((t + k * 0.37) % per)
        xk = RX0 + 14 if x0 < 540 else RX1 - 14
        d1 = abs(x0 - xk)
        if ph < 0.25:
            p.circle(x0, y0 + dy, 10 + 80 * ph, outline=WATER_L, width=4)
            continue
        s = (ph - 0.25) * 420
        if s < d1:
            x, y = x0 + (xk - x0) * s / d1, y0
        else:
            s2 = s - d1
            if s2 > abs(DRAIN_Y - y0): continue
            x, y = xk, y0 + s2
        p.circle(x, y + dy, 11, fill=WATER_L)

def ruler_view(p, t, dy):
    a5 = P(5, 0)
    x0, x1, yr = 180, 900, 860
    drop = (x1 - x0) * 0.02              # the real slope, to scale: 2 cm over 1 m
    ys = 760
    with p.flat():
        p.poly([(x0, ys + dy), (x1, ys + drop + dy), (x1, ys + 70 + dy), (x0, ys + 70 + dy)], ASPH)
        p.line([(x0, ys + dy), (x1, ys + drop + dy)], ASPH_L, 4)
    dashed(p, (x0, ys - 4 + dy), (x1 + 20, ys - 4 + dy), WHITE, 3, 16, 10, phase=t * 30)
    kr = prog(t, a5 + 0.2, a5 + 0.7)
    if kr > 0:
        w = (x1 - x0) * eo(kr)
        p.rr([x0, yr + dy, x0 + w, yr + 44 + dy], 8, fill=YEL)
        for j in range(11):
            x = x0 + (x1 - x0) * j / 10
            if x <= x0 + w:
                p.line([(x, yr + dy), (x, yr + (20 if j % 5 else 32) + dy)], INK, 4)
        pill(p, 540, yr + 100 + dy, "1 METRE", prog(t, a5 + 0.6, a5 + 0.9), bg=YEL, size=40)
    kt = bump(t, WT(5, 3), WT(5, 3) + 0.35, WT(5, 5) - 0.1, WT(5, 5) + 0.2)
    if kt > 0:
        pill(p, 360, 560 + dy, "TINY SLOPE", kt, bg=WHITE, size=46)
    km = prog(t, WT(5, 5), WT(5, 5) + 0.4)
    if km > 0:
        cx, cy, R = 720, 560 + dy, 130 * eback(km)
        p.line([(cx + R * 0.7, cy + R * 0.7), (x1 - 6, ys + drop - 8 + dy)], WHITE, 10)
        p.circle(cx, cy, R + 12, fill=WHITE)
        p.circle(cx, cy, R, fill=(30, 44, 70))
        if km > 0.6:
            lx0, lx1 = cx - R * 0.8, cx + R * 0.8
            dashed(p, (lx0, cy - 34), (lx1, cy - 34), WHITE, 4, 14, 8)
            with p.flat():
                p.poly([(lx0, cy - 30), (lx1, cy + 34), (lx1, cy + 60), (lx0, cy + 60)], ASPH)
            ax = cx + R * 0.55
            p.arrow((ax, cy - 30), (ax, cy + 18), YEL, 6, 16)
            p.arrow((ax, cy + 18), (ax, cy - 30), YEL, 6, 16)
            p.text((cx - 22, cy - 4), "2 CM", f2("anton", 50), YEL)

def steer_view(p, t, dy):
    t0 = P(5, 2)
    ks = eback(prog(t, t0 - 0.1, t0 + 0.35))
    if ks <= 0: return
    steering_wheel(p, 540, 720 + dy, 210 * ks, math.radians(3) * math.sin(t * 3.0))
    kb = prog(t, WT(5, 12), WT(5, 12) + 0.35)
    if kb > 0:
        pill(p, 540, 1010 + dy, "BARELY FEEL IT", kb, bg=WHITE, size=48)

def drift_view(p, t, dy):
    t0 = P(5, 3)
    scroll = t * 380
    street_top(p, t, dy=dy, scroll=scroll, drains=False)
    ka = prog(t, t0 + 0.3, t0 + 0.8)                    # the slope, falling to the left kerb
    if ka > 0:
        for j in range(3):
            y = 500 + ((j * 230 + scroll) % 690)
            p.arrow((500, y + dy), (440 - 70 * eo(ka), y + dy), (120, 130, 150), 8, 24)
    def xat(tt):
        return lerp(375, 292, eio(prog(tt, P(5, 4) - 0.2, P(5, 4) + 2.6)))
    u = eio(prog(t, P(5, 4) - 0.2, P(5, 4) + 2.6))
    cy = 780
    for j in range(1, 30):
        y = cy + 110 + j * 0.05 * 380
        if y > 1140: break
        p.circle(xat(t - j * 0.05), y + dy, 6, fill=YEL if j % 2 else ORANGE)
    car_top(p, xat(t), cy + dy, -0.12 * math.sin(math.pi * u), 1.0)
    kd = prog(t, WT(5, 25) - 0.05, WT(5, 25) + 0.3)
    if kd > 0:
        pill(p, 690, 640 + dy, "DRIFT", kd, bg=ORANGE, size=52)
        p.arrow((620, 690 + dy), (xat(t) + 80, cy - 40 + dy), WHITE, 7, 24)
    kk = prog(t, WT(5, 29), WT(5, 29) + 0.35)
    if kk > 0:
        pill(p, 680, 960 + dy, "TOWARDS THE KERB", kk, bg=WHITE, size=40)

@V.scene(4, 5)
def kerb_drain(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5)
    p40, p41, p42, p43 = (P(4, k) for k in range(4))
    s1 = eio(prog(t, a5 - 0.3, a5 + 0.15))              # top view -> ruler
    s2 = eio(prog(t, P(5, 2) - 0.3, P(5, 2) + 0.1))     # ruler -> steering wheel
    s3 = eio(prog(t, P(5, 3) - 0.3, P(5, 3) + 0.15))    # wheel -> drift
    if s1 < 1:
        dy = -1150 * s1
        street_top(p, t, dy=dy, glow=prog(t, p43, p43 + 0.3))
        water_paths(p, t, dy=dy)
        ke = bump(t, WT(4, 7), WT(4, 7) + 0.35, WT(4, 10) - 0.3, WT(4, 10) - 0.05)
        if ke > 0:
            for side in (-1, 1):
                p.arrow((540 + side * 60, 640 + dy), (540 + side * (60 + 200 * eo(ke)), 640 + dy), WHITE, 14, 40)
            pill(p, 540, 540 + dy, "TO THE EDGE", ke, bg=WHITE, size=46)
        kk = prog(t, WT(4, 10), WT(4, 10) + 0.35)
        if kk > 0:
            for xg in (RX0 + 30, RX1 - 30):
                p.arrow((xg, 560 + dy), (xg, 560 + 330 * eo(kk) + dy), YEL, 10, 30)
            pill(p, 540, 760 + dy, "ALONG THE KERB", kk, bg=YEL, size=44)
        kd = prog(t, WT(4, 14), WT(4, 14) + 0.35)
        if kd > 0:
            pill(p, 540, 900 + dy, "DOWN THE DRAIN", kd, bg=WATER_L, size=44)
            for xd in (RX0 + 33, RX1 - 33):
                for j in range(3):
                    a = t * 6 + j * 2.1
                    p.arc([xd - 34, DRAIN_Y - 34 + dy, xd + 34, DRAIN_Y + 34 + dy], math.degrees(a), math.degrees(a) + 70, WATER_L, 5)
    if 0 < s1 and s2 < 1:
        ruler_view(p, t, 1150 * (1 - s1) - 1150 * s2)
    if 0 < s2 and s3 < 1:
        steer_view(p, t, 1150 * (1 - s2) - 1150 * s3)
    if s3 > 0:
        drift_view(p, t, 1150 * (1 - s3))

# ---------------- scene 5: on a bend the whole road tips inwards ----------------
BY5 = 1080
BC = (300, 690)          # centre of the bend in the top-view panel
RM = 230                 # radius of the road's centre line
BEND_PATH = [(BC[0] + RM * math.cos(math.radians(a)), BC[1] + RM * math.sin(math.radians(a))) for a in range(0, -91, -5)] + [(226, BC[1] - RM)]

def bend_panel(p, t, kw):
    p.rr([220, 404, 860, 706], 28, fill=GRASS_D)
    with p.flat():
        r0, r1 = 172, 288
        pts_o = [(BC[0] + r1 * math.cos(math.radians(a)), BC[1] + r1 * math.sin(math.radians(a))) for a in range(0, -91, -5)]
        pts_i = [(BC[0] + r0 * math.cos(math.radians(a)), BC[1] + r0 * math.sin(math.radians(a))) for a in range(-90, 1, 5)]
        p.poly(pts_o + [(224, BC[1] - r1), (224, BC[1] - r0)] + pts_i, ASPH)
        for a in range(0, -91, -12):
            ra, rb = math.radians(a), math.radians(a - 6)
            p.line([(BC[0] + RM * math.cos(ra), BC[1] + RM * math.sin(ra)), (BC[0] + RM * math.cos(rb), BC[1] + RM * math.sin(rb))], LINEC, 5)
    u = (t % 3.0) / 3.0                       # a car going round
    x, y = path_point(BEND_PATH, u * 0.97)
    x2, y2 = path_point(BEND_PATH, u * 0.97 + 0.01)
    car_top(p, x, y, math.atan2(y2 - y, x2 - x) + math.pi / 2, 0.34)
    if kw > 0:                                # water running to the inside
        for a in range(-80, 1, 16):
            ra = math.radians(a)
            rr = lerp(276, 186, (t * 1.5 + a * 0.01) % 1.0)
            p.circle(BC[0] + rr * math.cos(ra), BC[1] + rr * math.sin(ra), 7, fill=WATER_L)
        p.text((300, 650), "INSIDE", f2("anton", 36 + int(4 * pulse(t, 0.6))), YEL)

@V.scene(6)
def bend(p, t, L):
    a6, e6 = L(6)
    p60, p61, p62, p63, p64 = (P(6, k) for k in range(5))
    s = eio(prog(t, WT(6, 6) - 0.1, p62 + 1.0))
    f = surf_fn(BY5, 110, s, 170)
    road_section(p, f)
    kg = bump(t, WT(6, 4), WT(6, 4) + 0.3, p62 + 0.4, p62 + 1.0)      # ghost of the old roof shape
    if kg > 0:
        f0 = surf_fn(BY5, 110)
        dashed(p, (X0, f0(X0) - 4), (XC, f0(XC) - 4), WHITE, 5, phase=t * 30)
        dashed(p, (XC, f0(XC) - 4), (X1, f0(X1) - 4), WHITE, 5, phase=t * 30)
    rain_on(p, f, t, n=22, y_top=740, avoid=(210, 480))
    gutter_pool(p, f, -1, 4 + 10 * s + 2 * math.sin(t * 5))
    gutter_pool(p, f, 1, 8 * (1 - s))
    car_front(p, 345, f(345) + 2, math.atan2(f(346) - f(344), 2), 0.9, t)
    kw = prog(t, p64, p64 + 0.4)
    bend_panel(p, t, kw)
    kb = prog(t, WT(6, 2), WT(6, 2) + 0.35) * (1 - prog(t, p61 - 0.2, p61))
    if kb > 0:
        pill(p, 690, 470, "SHARP BEND", kb, bg=YEL, size=40)
    kt = bump(t, WT(6, 10), WT(6, 10) + 0.35, p63 - 0.2, p63)
    if kt > 0:
        pill(p, 640, 790, "TIPS INWARDS", kt, bg=YEL, size=46)
    ke = bump(t, WT(6, 20), WT(6, 20) + 0.35, p64 - 0.2, p64)
    if ke > 0:
        steering_wheel(p, 320, 790, 66, t * 1.6)
        pill(p, 590, 790, "LESS EFFORT", ke, bg=GREEN, size=46)
    if kw > 0:
        pill(p, 600, 790, "ALL TO THE INSIDE", kw, bg=WATER_L, size=44)
        for j in range(3):
            xa = 880 - j * 220
            p.arrow((xa, f(xa) - 60), (xa - 140 * eo(kw), f(xa - 140 * eo(kw)) - 60), WHITE, 10, 30)

# ---------------- scene 6: camber, and the Romans ----------------
def agger(p, t, k):
    G = 1010
    ax0, ax1, hc = 180, 900, 120
    def ay(x):                                   # banked sides, gently cambered top
        d = abs(x - 540)
        if d <= 280:
            return G - hc + 30 * (d / 280) ** 2
        return G - (hc - 30) * clamp(1 - (d - 280) / 80) ** 0.9
    xs = [ax0 + (ax1 - ax0) * i / 40 for i in range(41)]
    with p.flat():
        p.rect([60, G, 1000, 1150], fill=SOIL)
        p.rect([60, G - 8, 1000, G + 6], fill=GRASS)
        for xd in (115, 965):
            p.poly([(xd - 50, G - 2), (xd + 50, G - 2), (xd + 18, G + 70), (xd - 18, G + 70)], (52, 40, 34))
            lvl = 30 + 18 * k
            p.poly([(xd - 18 - lvl * 0.45, G + 70 - lvl), (xd + 18 + lvl * 0.45, G + 70 - lvl), (xd + 18, G + 70), (xd - 18, G + 70)], WATER)
        p.poly([(x, ay(x)) for x in xs] + [(ax1, G), (ax0, G)], GRAVEL)
        for k2 in range(22):
            x = ax0 + 50 + (k2 % 11) * 62 + (k2 // 11) * 30
            y = G - 22 - (k2 // 11) * 40
            if y > ay(x) + 34:
                p.circle(x, y, 22, fill=STONE_D)
        top = [(x, ay(x)) for x in xs]
        p.poly(top + [(x, ay(x) + 30) for x in reversed(xs)], STONE)
        for i in range(0, 40, 2):
            p.line([(xs[i], ay(xs[i])), (xs[i], ay(xs[i]) + 30)], STONE_D, 3)
        p.line(top, STONE_L, 5)
    return ay

@V.scene(7)
def camber_romans(p, t, L):
    a7, e7 = L(7)
    p70, p71, p72, p73 = (P(7, k) for k in range(4))
    sw = eio(prog(t, p72 - 0.4, p72 + 0.1))
    if sw < 1:
        dy = -1150 * sw
        kc = eback(prog(t, a7 - 0.2, a7 + 0.3))               # an engineer's drawing of the road
        if kc > 0:
            w, h = 760 * kc, 360 * kc
            p.rr([540 - w / 2, 800 - h / 2 + dy, 540 + w / 2, 800 + h / 2 + dy], 20, fill=BLUEPRINT)
            if kc > 0.9:
                with p.flat():
                    for j in range(9):
                        x = 180 + j * 90
                        p.line([(x, 630 + dy), (x, 970 + dy)], (60, 104, 170), 2)
                    for j in range(4):
                        y = 650 + j * 90
                        p.line([(170, y + dy), (910, y + dy)], (60, 104, 170), 2)
                pts = poly_upto([(200, 900), (540, 820), (880, 900)], prog(t, a7 + 0.1, a7 + 0.9))
                p.line([(x, y + dy) for x, y in pts], WHITE, 7)
                if t > a7 + 0.9:
                    p.line([(200, 930 + dy), (880, 930 + dy)], WHITE, 3)
                    p.arrow((540, 928 + dy), (540, 828 + dy), YEL, 5, 16)
                    p.arrow((540, 828 + dy), (540, 928 + dy), YEL, 5, 16)
        for j, ch in enumerate("CAMBER"):                       # letters rising to the middle, like the road
            kj = eback(prog(t, WT(7, 3) - 0.1 + j * 0.07, WT(7, 3) + 0.25 + j * 0.07)) * (1 - prog(t, WT(7, 6), WT(7, 6) + 0.25))
            if kj > 0:
                x = 540 + (j - 2.5) * 116
                y = 520 - 70 * (1 - abs((j - 2.5) / 2.5))
                p.text((x, y + dy), ch, f2("anton", int(170 * kj) + 1), YEL)
    if sw > 0:
        dy = 1150 * (1 - sw)
        ay = agger(p, t, prog(t, p73, p73 + 0.6))
        for k in range(16):                                    # rain running off into the ditches
            x = 200 + ((k * 0.618) % 1.0) * 680
            per = 1.2 + 0.3 * ((k * 0.414) % 1.0)
            ph = ((t + k * 0.31) % per) / per
            if ph < 0.45:
                y = lerp(560, ay(x) - 6, ph / 0.45)
                p.line([(x, y - 28 + dy), (x, y + dy)], WATER_L, 4)
            else:
                age = (ph - 0.45) / 0.55
                xb = clamp(x + (-1 if x < 540 else 1) * 300 * age, 175, 905)
                p.circle(xb, ay(xb) - 6 + dy, 7 * (1 - 0.4 * age), fill=WATER_L)
        pill(p, 540, 640 + dy, "ROMAN ROAD", prog(t, p72 + 0.1, p72 + 0.4) * (1 - prog(t, p73 - 0.2, p73)), bg=WHITE, size=46)
        kcm = prog(t, WT(7, 15), WT(7, 15) + 0.35) * (1 - prog(t, p73 - 0.2, p73))
        if kcm > 0:
            pill(p, 540, 740 + dy, "CAMBERED", kcm, bg=YEL, size=44)
            p.arrow((540, 776 + dy), (540, 876 + dy), YEL, 8, 26)
        kn = prog(t, p73, p73 + 0.35)
        if kn > 0:
            pill(p, 540, 700 + dy, "NEARLY 2,000 YEARS AGO", kn, bg=YEL, size=44)
    ky = prog(t, WT(7, 7), p72 + 0.2)                         # the years roll back
    if ky > 0:
        yr = int(round(lerp(2026, 43, eio(ky))))
        kp = eback(prog(t, WT(7, 7), WT(7, 7) + 0.3))
        p.text((540, 500), f"AD {yr}" if ky >= 1 else str(yr), f2("anton", int(150 * kp) + 1), WHITE if ky < 1 else YEL)

# ---------------- scene 7: your road? + follow ----------------
@V.scene(8, 9)
def outro(p, t, L):
    a8, e8 = L(8); a9, e9 = L(9)
    p80, p81 = P(8, 0), P(8, 1)
    gone = eio(prog(t, a9 - 0.2, a9 + 0.15))
    if gone < 1:
        dy = -1150 * gone
        f = surf_fn(BY1 + dy, 90)
        hx, hb = 640, f(X1) - 34                               # a house behind the verge
        with p.flat():
            p.rect([hx, 690 + dy, hx + 300, hb], fill=(236, 218, 190))
            p.poly([(hx - 20, 692 + dy), (hx + 150, 570 + dy), (hx + 320, 692 + dy)], TILE)
            p.rr([hx + 120, 830 + dy, hx + 180, hb], 6, fill=(196, 176, 148))
            for wx in (hx + 30, hx + 210):
                p.rr([wx, 730 + dy, wx + 60, 790 + dy], 6, fill=(255, 214, 110))
        road_section(p, f, deep=1150 + dy)
        rain_on(p, f, t, n=22, y_top=520 + dy)
        bob = 18 * abs(math.sin((t - a8) * 4))
        kq = eback(prog(t, a8 - 0.2, a8 + 0.3))
        if kq > 0:
            p.text((XC, 790 - bob + dy), "?", f2("anton", int(190 * kq) + 1), YEL)
        pill(p, 540, 520 + dy, "HIGHER IN THE MIDDLE?", prog(t, WT(8, 6), WT(8, 6) + 0.3), bg=YEL, size=48)
        comment_bubble(p, 250, 700 + dy, prog(t, p81, p81 + 0.3), t, sc0=0.55)
    fk = prog(t, a9 + 0.05, a9 + 0.4)
    if fk > 0:
        pill(p, 575, 620, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 620, fk, t, a9 + 0.05)
        p.text((540, 770), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 900), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        for i in range(7):
            x = 150 + i * 130
            u = ((t * 0.9 + i * 0.37) % 1.0)
            y = 990 + 130 * u * u
            r = 13 * eback(fk)
            p.poly([(x - r, y), (x, y - 2.2 * r), (x + r, y)], WATER_L)
            p.circle(x, y, r, fill=WATER_L)

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    out = [(tr, "rain") for tr in (0.05, 2.0, 4.0, 6.0, 8.0, 10.0)]
    out += [(0.5, "boing"), (1.0, "pop"), (WT(0, 9) + 0.2, "thud"), (WT(0, 9) + 0.3, "pop"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(WT(1, 4), "pop"), (WT(1, 8), "gush_s"), (WT(1, 8) + 0.1, "pop"), (P(1, 2) + 0.1, "pop"), (P(1, 2) + 0.45, "ding")]
    a2, _ = L(2)
    out += [(a2 + 0.2, "thud"), (a2 + 0.4, "pop")] + [(P(2, 1) + 0.1 + 0.3 * k, "drip") for k in range(3)]
    out += [(WT(2, 8), "pop"), (WT(2, 8) + 0.3, "thud"), (P(2, 2) - 0.3, "whoosh"), (P(2, 3) - 0.6, "hiss"), (P(2, 3) + 0.4, "splash"),
            (WT(2, 20), "pop"), (WT(2, 24), "boing"), (WT(2, 26), "pop")]
    p30, p31, p32, p33, p34 = (P(3, k) for k in range(5))
    out += [(WT(3, 4) + 0.2 * k, "drip") for k in range(4)] + [(WT(3, 7), "pop")]
    out += [(WT(3, 10), "crunch"), (WT(3, 10) + 0.1, "pop"), (WT(3, 12), "crack"), (WT(3, 12) + 0.1, "pop"), (WT(3, 14), "crack")]
    out += [(p33 - 0.1, "whoosh"), (WT(3, 20) - 0.1, "crack"), (WT(3, 20), "thud"), (WT(3, 25), "pop")]
    a4, _ = L(4)
    out += [(a4 - 0.2, "rain"), (a4 + 1.8, "rain"), (WT(4, 7), "pop"), (WT(4, 10), "pop"), (WT(4, 10) + 0.1, "gush_s"), (WT(4, 14), "gush"), (WT(4, 14) + 0.1, "pop")]
    a5, _ = L(5)
    out += [(a5 - 0.3, "whoosh"), (WT(5, 3), "pop"), (WT(5, 5), "pop"), (P(5, 2) - 0.3, "whoosh"), (WT(5, 12), "pop"),
            (P(5, 3) - 0.3, "whoosh"), (WT(5, 25), "pop"), (WT(5, 29), "pop")]
    a6, _ = L(6)
    out += [(a6 + k * 2.0, "rain") for k in range(5)]
    out += [(WT(6, 2), "pop"), (WT(6, 4), "whoosh"), (WT(6, 10), "pop"), (WT(6, 20), "pop"), (P(6, 4), "gush"), (P(6, 4) + 0.1, "pop")]
    out += [(WT(7, 3) - 0.1 + j * 0.07, "pop") for j in range(0, 6, 2)]
    out += [(WT(7, 7), "whoosh"), (P(7, 2) + 0.2, "thud"), (P(7, 2) + 0.3, "rain"), (P(7, 2) + 2.3, "rain"), (WT(7, 15), "pop"), (P(7, 3), "pop"), (P(7, 3) + 0.4, "ding")]
    a8, _ = L(8); a9, _ = L(9)
    out += [(a8 - 0.2, "rain"), (a8 + 1.8, "rain"), (a8, "pop"), (WT(8, 6), "pop"), (P(8, 1), "pop"), (a9 + 0.05, "pop")]
    return out

if __name__ == "__main__":
    V.main()
