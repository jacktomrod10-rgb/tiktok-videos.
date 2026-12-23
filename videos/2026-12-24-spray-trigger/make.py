"""Episode 59 (long): How does a spray bottle's trigger work? Posts 07:00 on 24 Dec 2026.
    python3 -I videos/2026-12-24-spray-trigger/make.py tts | stills ... | render videos/2026-12-24-spray-trigger.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "spray-trigger", episode=59, title="How does a *spray bottle* trigger work?", music="pluck",
    lines=[
        "Flip a spray bottle upside down, and it stops spraying.",
        "The trigger is a tiny pump, sipping through a straw from the bottom. Upside down, the straw's end is in the air, so it just pumps air.",
        "Inside the trigger, there's a little piston in a cylinder, with a spring behind it.",
        "Squeeze, and the piston pushes in, forcing liquid out towards the nozzle.",
        "Let go, and the spring shoves it back out. That suction pulls fresh liquid up the straw for the next squeeze.",
        "Two one-way valves keep it all flowing forwards. A tiny ball lets liquid up the straw, but never back down, and a little cup at the front lets liquid out, but stops air sneaking back in.",
        "Each squeeze pushes out about one millilitre.",
        "Then the nozzle picks the shape. On spray, the liquid is sent spinning round a tiny swirl chamber, so it flies out as a wide spray.",
        "On stream, it flows straight in, so it shoots out as a jet. And on off, the channels don't line up at all.",
        "Meanwhile, a tiny vent lets air into the bottle to take the liquid's place, so no vacuum builds up inside.",
        "Which do you use most, spray or stream? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Flip a spray bottle *upside* *down*, and it *stops* spraying.",
        "The trigger is a *tiny* *pump*, sipping through a *straw* from the bottom. Upside down, the straw's end is in the *air*, so it just pumps air.",
        "Inside the trigger, there's a little *piston* in a cylinder, with a *spring* behind it.",
        "*Squeeze*, and the piston pushes in, forcing liquid *out* towards the nozzle.",
        "*Let* *go*, and the spring shoves it back out. That *suction* pulls fresh liquid up the straw for the next squeeze.",
        "*Two* *one-way* *valves* keep it all flowing forwards. A tiny *ball* lets liquid up the straw, but never back down, and a little *cup* at the front lets liquid out, but stops air sneaking back in.",
        "Each squeeze pushes out about *1* *millilitre*.",
        "Then the *nozzle* picks the shape. On spray, the liquid is sent *spinning* round a tiny *swirl* *chamber*, so it flies out as a wide spray.",
        "On *stream*, it flows *straight* in, so it shoots out as a jet. And on *off*, the channels don't line up at all.",
        "Meanwhile, a tiny *vent* lets *air* into the bottle to take the liquid's place, so no *vacuum* builds up inside.",
        "Which do you use most, *spray* or *stream*? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(59)
    def hp_noise(n, k=4):
        noise = rng.standard_normal(n)
        return noise - np.convolve(noise, np.ones(k) / k, "same")
    if kind in ("psst", "psstlong", "squirt"):          # trigger spray
        d = {"psst": 0.42, "psstlong": 1.3, "squirt": 0.3}[kind]
        n = int(d * sr); tt = np.arange(n) / sr
        env = np.minimum(1, tt / 0.015) * np.clip((d - tt) / (d * 0.6), 0, 1) ** 1.5
        return 0.32 * hp_noise(n, 3) * env
    if kind == "pfft":                                   # sputter of air, no liquid
        n = int(0.18 * sr); tt = np.arange(n) / sr
        am = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 38 * tt))
        return 0.22 * hp_noise(n, 6) * am * np.exp(-tt / 0.06)
    if kind == "jet":                                    # straight stream
        n = int(0.9 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        band = np.convolve(noise, np.ones(3) / 3, "same") - np.convolve(noise, np.ones(12) / 12, "same")
        env = np.minimum(1, tt / 0.02) * np.clip((0.9 - tt) / 0.5, 0, 1)
        return 0.45 * band * env
    if kind == "click":                                  # plastic trigger click
        n = int(0.05 * sr); tt = np.arange(n) / sr
        return 0.5 * (0.7 * hp_noise(n, 5) + 0.5 * np.sin(2 * np.pi * 2300 * tt)) * np.exp(-tt / 0.007)
    if kind == "tick":                                   # nozzle cap detent
        n = int(0.03 * sr); tt = np.arange(n) / sr
        return 0.35 * np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt / 0.004)
    if kind == "slosh":                                  # liquid sloshing when the bottle flips
        n = int(0.7 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        lo = np.convolve(noise, np.ones(30) / 30, "same")
        am = 0.6 + 0.4 * np.sin(2 * np.pi * 7 * tt)
        return 1.6 * lo * am * np.minimum(1, tt / 0.08) * np.exp(-tt / 0.3)
    if kind == "plip":                                   # drop landing in the measuring cylinder
        n = int(0.14 * sr); tt = np.arange(n) / sr
        f = 1300 * np.exp(-tt * 9) + 500
        return 0.45 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt / 0.05)
    if kind == "bloop":                                  # air bubble entering the bottle
        n = int(0.1 * sr); tt = np.arange(n) / sr
        f = 320 + 700 * tt / 0.1
        return 0.3 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.sin(np.pi * tt / 0.1)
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

def mix(c1, c2, k):
    return tuple(int(lerp(a, b, clamp(k))) for a, b in zip(c1, c2))

EASE = {"io": eio, "o": eo, "in": lambda x: x * x, "back": eback, "lin": lambda x: x}
def kf(t, keys):
    """Keyframes [(time, value[, ease])]; the ease applies to the segment ending at that key."""
    if t <= keys[0][0]: return keys[0][1]
    for k in range(1, len(keys)):
        t1, v1 = keys[k][0], keys[k][1]
        if t < t1:
            t0, v0 = keys[k - 1][0], keys[k - 1][1]
            e = EASE[keys[k][2] if len(keys[k]) > 2 else "io"]
            return lerp(v0, v1, e(prog(t, t0, t1)))
    return keys[-1][1]

def ring(p, cx, cy, r, k, t, col=YEL, w=8):
    if k <= 0: return
    p.circle(cx, cy, r + 6 * pulse(t, 0.7), outline=col, width=max(1, w * clamp(k)))

def comment_bubble(p, cx, cy, k, t, sc0=1.0):
    if k <= 0: return
    sc = eback(clamp(k)) * sc0
    w, h = 300 * sc, 170 * sc
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40 * sc, fill=WHITE, shadow=True)
    p.poly([(cx - w * 0.25, cy + h / 2 - 4), (cx - w * 0.38, cy + h / 2 + 50 * sc), (cx - w * 0.05, cy + h / 2 - 4)], WHITE)
    for i in range(3):
        jy = -12 * max(0.0, math.sin(t * 7 - i * 0.9)) * sc
        p.circle(cx + (i - 1) * 64 * sc, cy + jy, 18 * sc, fill=INK)

def plus_button(p, cx, cy, k, t, t0, r0=40):
    if k <= 0: return
    r = r0 * eback(clamp(k))
    p.circle(cx, cy, r, fill=RED)
    p.line([(cx - r * .45, cy), (cx + r * .45, cy)], fill=WHITE, width=r0 / 4)
    p.line([(cx, cy - r * .45), (cx, cy + r * .45)], fill=WHITE, width=r0 / 4)
    if t > t0 + 0.4:
        u = (t - t0 - 0.4) % 1.1 / 1.1
        p.circle(cx, cy, lerp(r0 + 4, r0 * 1.75, u), outline=YEL, width=7 * (1 - u) + 1)

def darrow(p, a, b, col, w=10, head=28, k=1.0):
    """Arrow that grows from a to b with k."""
    if k <= 0: return
    e = eo(clamp(k))
    bb = (lerp(a[0], b[0], e), lerp(a[1], b[1], e))
    p.arrow(a, bb, col, width=w, head=head * min(1.0, e * 1.5) + 1)

def rot2(pt, a, piv=(0.0, 0.0)):
    x, y = pt[0] - piv[0], pt[1] - piv[1]
    c, s_ = math.cos(a), math.sin(a)
    return (piv[0] + x * c - y * s_, piv[1] + x * s_ + y * c)

def bez(a, c, b, n=10):
    return [((1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u * u * b[0],
             (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u * u * b[1]) for u in np.linspace(0, 1, n)]

def arc_pts(cx, cy, r, a0, a1, n=8):
    return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]

def clip_half(poly, a, b, c):
    """Keep the part of a polygon where a*x + b*y + c >= 0 (Sutherland-Hodgman)."""
    out = []
    n = len(poly)
    for i in range(n):
        P, Q = poly[i], poly[(i + 1) % n]
        fp, fq = a * P[0] + b * P[1] + c, a * Q[0] + b * Q[1] + c
        if fp >= 0: out.append(P)
        if (fp >= 0) != (fq >= 0):
            k = fp / (fp - fq)
            out.append((P[0] + (Q[0] - P[0]) * k, P[1] + (Q[1] - P[1]) * k))
    return out

def parea(poly):
    if len(poly) < 3: return 0.0
    s_ = 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]; x1, y1 = poly[(i + 1) % len(poly)]
        s_ += x0 * y1 - x1 * y0
    return abs(s_) / 2

def find_level(poly, frac, slope, cx):
    target = frac * parea(poly)
    ys = [y for _, y in poly]
    lo, hi = min(ys) - 400, max(ys) + 400
    for _ in range(32):
        mid = (lo + hi) / 2
        if parea(clip_half(poly, -slope, 1, slope * cx - mid)) > target: lo = mid
        else: hi = mid
    return (lo + hi) / 2

_RT = {}
def rot_text(p, xy, s, size, col, deg, kind="dm"):
    """Text rotated by deg (clockwise on screen)."""
    key = (s, size, col, kind)
    if key not in _RT:
        f = f2(kind, size)
        bb = f.getbbox(s)
        w, h = bb[2] - bb[0] + 16, bb[3] - bb[1] + 16
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((w / 2, h / 2), s, font=f, fill=col, anchor="mm")
        _RT[key] = im
    im = _RT[key].rotate(-deg, resample=Image.BICUBIC, expand=True)
    x, y = int(xy[0] * S - im.width / 2), int(xy[1] * S - im.height / 2)
    p.img.alpha_composite(im, (max(0, x), max(0, y)))

def spray(p, origin, ang, t, active, n=70, life=0.7, reach=330, spread=0.32, col=None, size=7.0, fall=40, jet=False):
    """Droplets leaving a nozzle. active(te) -> 0..1 emission strength at emission time te."""
    col = col or MIST
    for i in range(n):
        h1 = (i * 0.618034) % 1; h2 = (i * 0.414214 * 3.1) % 1; h3 = (i * 0.7548777) % 1
        age = ((t / life) + i / n) % 1.0 * life
        st = active(t - age)
        if st <= 0.05: continue
        u = age / life
        r = reach * (1 - math.exp(-u * 3.2)) / (1 - math.exp(-3.2)) * (0.78 + 0.22 * h2)
        a = ang + (h1 - 0.5) * 2 * spread
        x = origin[0] + math.cos(a) * r
        y = origin[1] + math.sin(a) * r + fall * u * u
        rr = size * (0.55 + 0.6 * h3) * (1 - 0.45 * u) * min(1.0, st * 1.5)
        if jet: rr *= 1.25
        p.circle(x, y, max(1.5, rr), fill=col)

# ---------------- palette ----------------
LIQ, LIQ_L, LIQ_D = (64, 170, 255), (150, 214, 255), (30, 100, 190)
MIST = (190, 232, 255)
GLASS, GLASS_E = (190, 220, 255, 40), (205, 228, 255)
HEAD_C, HEAD_D, HEAD_L = (255, 122, 64), (196, 78, 36), (255, 178, 130)
TRIG_C = (246, 246, 242)
NOZ_C = (60, 66, 80)
TUBE_E, TUBE_AIR = (214, 226, 240), (52, 66, 90)
PANEL = (16, 26, 44)
STEEL, STEEL_D = (206, 214, 226), (104, 114, 132)

# ---------------- the spray bottle (local coordinates, upright, nozzle on the left) ----------------
def half_to_full(right):
    return right + [(-x, y) for x, y in reversed(right)]

OUTER = half_to_full([(46, -168), (46, -132)] + bez((46, -132), (128, -132), (128, -60), 10)[1:]
                     + [(128, 272)] + arc_pts(100, 272, 28, 0, 90, 6)[1:] + [(0, 300)])
INNER = half_to_full([(37, -168), (37, -124)] + bez((37, -124), (119, -124), (119, -55), 10)[1:]
                     + [(119, 268)] + arc_pts(95, 268, 24, 0, 90, 6)[1:] + [(0, 292)])
HEAD = [(64, -196), (70, -250), (54, -282), (22, -298), (-138, -298), (-166, -288), (-172, -246), (-124, -240), (-74, -218), (-60, -196)]
COLLAR = [(-62, -202), (62, -202), (62, -164), (-62, -164)]
NOZ = [(-198, -292), (-168, -292), (-168, -250), (-198, -250)]
TPIV = (-122, -236)
TRIG = [(6, -4), (16, 10), (8, 60), (-2, 104), (-20, 134), (-40, 140), (-50, 128), (-34, 104), (-22, 62), (-12, 14)]
TUBE_TOP, TUBE_END = (24, -168), (24, 282)
VENT = (44, -182)

class TF:
    """Places a drawing made in local coordinates at (cx, cy), scaled by s, rotated by th (clockwise), mirrored if fx=-1."""
    def __init__(self, p, cx, cy, s=1.0, th=0.0, fx=1):
        self.p, self.cx, self.cy, self.s, self.fx = p, cx, cy, s, fx
        self.c, self.sn = math.cos(th), math.sin(th)
    def T(self, x, y):
        x *= self.fx
        return (self.cx + self.s * (x * self.c - y * self.sn), self.cy + self.s * (x * self.sn + y * self.c))
    def Ts(self, pts): return [self.T(*q) for q in pts]
    def poly(self, pts, fill, outline=None): self.p.poly(self.Ts(pts), fill, outline)
    def line(self, pts, fill, width): self.p.line(self.Ts(pts), fill, max(1, width * self.s))
    def circle(self, x, y, r, fill=None, outline=None, width=0):
        X, Y = self.T(x, y); self.p.circle(X, Y, r * self.s, fill=fill, outline=outline, width=width * self.s)
    def dir(self, dx, dy):
        a, b = self.T(0, 0), self.T(dx, dy)
        return math.atan2(b[1] - a[1], b[0] - a[0])

def draw_bottle(p, tf, sq=0.0, frac=0.52, slope=0.0, tube_hl=0.0, head_hl=0.0, air_tube=False,
                dots=(), dot_col=None, vent=False, vent_hl=0.0):
    """Draws the bottle; returns key points in world coordinates."""
    with p.flat():
        p.poly(tf.Ts(OUTER), GLASS)
    inner = tf.Ts(INNER)
    cxw = tf.T(0, 0)[0]
    lev = find_level(inner, frac, slope, cxw)
    top = clip_half(inner, -slope, 1, slope * cxw - lev)
    body = clip_half(inner, -slope, 1, slope * cxw - (lev + 9 * tf.s))
    if len(top) > 2: p.poly(top, LIQ_L)
    if len(body) > 2: p.poly(body, LIQ)
    # dip tube
    a, b = tf.T(*TUBE_TOP), tf.T(*TUBE_END)
    p.line([a, b], mix(TUBE_E, YEL, tube_hl), 15 * tf.s)
    n = 26
    for k in range(n):
        P0 = (lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n))
        P1 = (lerp(a[0], b[0], (k + 1) / n), lerp(a[1], b[1], (k + 1) / n))
        mx, my = (P0[0] + P1[0]) / 2, (P0[1] + P1[1]) / 2
        wet = (not air_tube) or (my >= lev + slope * (mx - cxw))
        p.line([P0, P1], LIQ if wet else TUBE_AIR, 7 * tf.s)
    for u in dots:
        x, y = lerp(b[0], a[0], u), lerp(b[1], a[1], u)
        if dot_col is None:
            p.circle(x, y, 4.5 * tf.s, fill=WHITE)
        else:
            p.circle(x, y, 4.5 * tf.s, fill=dot_col)
    # glass edge and shine
    ow = tf.Ts(OUTER)
    p.line(ow + [ow[0]], GLASS_E, 4.5 * tf.s)
    tf.line([(-104, -40), (-104, 240)], (236, 244, 255), 7)
    tf.line([(-96, -84), (-70, -104)], (236, 244, 255), 5)
    # collar, trigger, head, nozzle
    tf.poly(COLLAR, HEAD_D)
    for xr in range(-50, 60, 14):
        tf.line([(xr, -198), (xr, -168)], mix(HEAD_D, INK, .35), 3)
    ang = -0.30 * sq
    trig = [rot2((TPIV[0] + x, TPIV[1] + y), ang, TPIV) for x, y in TRIG]
    tf.poly(trig, TRIG_C)
    tf.line(trig + [trig[0]], (170, 176, 186), 2.5)
    tf.poly(HEAD, mix(HEAD_C, YEL, head_hl))
    tf.line([(-130, -286), (18, -286), (44, -272)], mix(HEAD_L, WHITE, head_hl * 0.5), 6)
    tf.line(HEAD + [HEAD[0]], mix(HEAD_D, INK, 0.2), 2.5)
    tf.poly(NOZ, NOZ_C)
    tf.line([(-198, -278), (-168, -278)], (90, 98, 116), 3)
    tf.circle(-199, -271, 4.5, fill=INK)
    if vent:
        tf.circle(*VENT, 7 + 3 * vent_hl, fill=INK, outline=mix(HEAD_D, YEL, vent_hl), width=3)
    return dict(noz=tf.T(-202, -271), noz_dir=tf.dir(-1, 0), tube_end=b, tube_top=a,
                head=tf.T(-50, -246), vent=tf.T(*VENT), level=lev)

# ---------------- asks (comment + follow), top slot ----------------
TOP = 360
ASK = (4.4, 8.4)
FOLLOW = (8.9, 12.8)
QTEXT = "SPRAY OR STREAM?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 300, TOP, kq, t, sc0=0.34)
        pill(p, 590, TOP, QTEXT, kq, bg=WHITE, size=34)
    kf_ = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf_ > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf_, bg=WHITE, size=34)
        plus_button(p, 112, TOP, kf_, t, FOLLOW[0])

# ---------------- scene A: flip it, nothing comes out; the straw from the bottom ----------------
_A = {}
def A_plan():
    if not _A:
        _A["ev"] = [(0.10, 0.28, True),
                    (WT(0, 8) - 0.15, WT(0, 8) + 0.05, False),
                    (WT(0, 9) + 0.18, WT(0, 9) + 0.36, False),
                    (WT(1, 5) - 0.12, WT(1, 5) + 0.08, True),
                    (WT(1, 9) - 0.12, WT(1, 9) + 0.08, True),
                    (WT(1, 12) - 0.12, WT(1, 12) + 0.06, True),
                    (WT(1, 21) - 0.05, WT(1, 21) + 0.13, False),
                    (WT(1, 24) - 0.1, WT(1, 24) + 0.08, False),
                    (WT(1, 26) - 0.08, WT(1, 26) + 0.1, False)]
        _A["flips"] = [(WT(0, 4) - 0.45, WT(0, 5) + 0.15, 0.0, math.pi),
                       (3.78, 4.42, math.pi, 2 * math.pi),
                       (WT(1, 13) - 0.3, WT(1, 14) + 0.25, 2 * math.pi, 3 * math.pi)]
    return _A["ev"], _A["flips"]

def A_theta(t):
    ev, flips = A_plan()
    th = 0.0
    for t0, t1, a0, a1 in flips:
        if t >= t1: th = a1
        elif t >= t0: th = lerp(a0, a1, eio(prog(t, t0, t1)))
    return th

def A_sq(t):
    ev, _ = A_plan()
    return max([eo(prog(t, t0, t1)) * (1 - prog(t, t1 + 0.03, t1 + 0.3)) for t0, t1, up in ev] + [0.0])

def A_slope(t):
    _, flips = A_plan()
    s_ = 0.0
    for t0, t1, a0, a1 in flips:
        if t0 <= t <= t1: s_ += 0.35 * math.sin(math.pi * prog(t, t0, t1))
        if t > t1: s_ += -0.22 * math.exp(-(t - t1) * 3.0) * math.sin((t - t1) * 11)
    return clamp(s_, -0.6, 0.6)

def A_active(up_wanted):
    ev, _ = A_plan()
    def f(te):
        for t0, t1, up in ev:
            if up == up_wanted and t0 <= te <= t1 + 0.04: return 1.0
        return 0.0
    return f

@V.scene(0, 1)
def flip_scene(p, t, L):
    ev, flips = A_plan()
    th = A_theta(t)
    up = math.cos(th) > 0
    sq = A_sq(t)
    cy = 790 + 5 * math.sin(t * 2.1)
    tf = TF(p, 650, cy, 1.1, th)
    tube_hl = bump(t, WT(1, 9) - 0.15, WT(1, 9) + 0.15, WT(1, 13) - 0.3, WT(1, 13))
    tube_hl = max(tube_hl, bump(t, WT(1, 16) - 0.15, WT(1, 16) + 0.15, 99, 100) * 0.6)
    cum = sum(prog(t, t1, t1 + 0.3) for t0, t1, u_ in ev)
    dots = [((k / 8 + cum * 0.45 + 0.1 * t * tube_hl) % 1.0) for k in range(8)]
    air = (not up) and t > WT(0, 8) - 0.2
    head_hl = bump(t, WT(1, 4) - 0.15, WT(1, 4) + 0.15, WT(1, 6) + 0.2, WT(1, 6) + 0.5)
    G = draw_bottle(p, tf, sq=sq, frac=0.52, slope=A_slope(t), tube_hl=tube_hl, head_hl=head_hl,
                    air_tube=air, dots=dots, dot_col=(None if air else LIQ_L))
    # spray (upright) or a sputter of air (upside down)
    spray(p, G["noz"], G["noz_dir"], t, A_active(True), n=80, life=0.75, reach=330, spread=0.3)
    spray(p, G["noz"], G["noz_dir"], t, A_active(False), n=10, life=0.35, reach=55, spread=0.6,
          col=(120, 132, 150), size=5, fall=0)
    # line 0: nothing comes out
    k_no = bump(t, WT(0, 8) - 0.05, WT(0, 8) + 0.2, 3.62, 3.8)
    if k_no > 0:
        nx, ny = G["noz"]
        cross(p, nx + 46, ny + 10, 30, k_no, t - WT(0, 8))
        pill(p, 330, 960, "NO SPRAY!", k_no, bg=RED, fg=WHITE, size=44)
    kpsst = bump(t, 0.12, 0.3, 0.75, 0.95)
    pill(p, 250, 610, "PSST", kpsst, bg=WHITE, size=34)
    kflip = bump(t, WT(0, 4) - 0.35, WT(0, 4) - 0.1, WT(0, 6), WT(0, 6) + 0.25)
    if kflip > 0:
        pill(p, 300, 1060, "FLIP IT", kflip, bg=YEL, size=40)
        for j in range(3):
            a = math.radians(200 + j * 40) + t * 0.5
            sparkle(p, 650 + 330 * math.cos(a), 790 + 330 * math.sin(a), 12 * kflip)
    # line 1: a tiny pump drinking through a straw from the bottom
    k_pump = bump(t, WT(1, 4) - 0.1, WT(1, 4) + 0.15, WT(1, 9) - 0.25, WT(1, 9))
    if k_pump > 0:
        hx, hy = G["head"]
        ring(p, hx, hy, 118, k_pump, t, w=7)
        pill(p, 850, 470, "TINY PUMP", k_pump, bg=YEL, size=36)
    k_straw = bump(t, WT(1, 9) - 0.1, WT(1, 9) + 0.15, WT(1, 13) - 0.35, WT(1, 13) - 0.1)
    if k_straw > 0:
        tx = (G["tube_end"][0] + G["tube_top"][0]) / 2
        pill(p, 890, 800, "STRAW", k_straw, bg=YEL, size=40)
        darrow(p, (808, 800), (tx + 18, 800), YEL, w=9, head=26, k=k_straw)
    k_bot = bump(t, WT(1, 10) - 0.05, WT(1, 10) + 0.2, WT(1, 13) - 0.35, WT(1, 13) - 0.1)
    if k_bot > 0:
        ex, ey = G["tube_end"]
        ring(p, ex, ey, 30, k_bot, t, w=6)
        pill(p, 360, 1090, "FROM THE BOTTOM", k_bot, bg=WHITE, size=36)
    # upside down: the straw's end is in the air
    k_air = prog(t, WT(1, 17) - 0.1, WT(1, 17) + 0.2)
    if k_air > 0:
        ex, ey = G["tube_end"]
        ring(p, ex, ey, 30, k_air, t, w=6)
        pill(p, 345, 480, "IN THE AIR", k_air, bg=YEL, size=40)
        darrow(p, (485, 480), (ex - 36, ey), YEL, w=8, head=24, k=k_air)
    k_only = prog(t, WT(1, 24) - 0.1, WT(1, 24) + 0.15)
    if k_only > 0:
        pill(p, 330, 1000, "ONLY AIR", k_only, bg=RED, fg=WHITE, size=42)
        nx, ny = G["noz"]
        cross(p, nx + 46, ny + 10, 26, k_only, t - WT(1, 24))
    early_asks(p, t)

# ---------------- scene B: the pump inside the trigger (cut-away) ----------------
CYL = (500, 590, 800, 730)            # cylinder outer box
BORE_Y0, BORE_Y1, BORE_X1 = 604, 716, 786
PX0, PTRAVEL = 590, 100               # piston face at rest, travel
PIV_B = (300, 500)                    # trigger pivot
TRIG_B = [(14, -10), (28, 8), (32, 80), (26, 170), (8, 300), (-18, 390), (-56, 424), (-80, 404), (-52, 330), (-30, 180), (-18, 60), (-10, 0)]

_B = {}
def B_keys():
    if not _B:
        _B["keys"] = [(WT(3, 0) - 0.1, 0.0), (WT(3, 5), 0.35, "o"), (WT(3, 11) + 0.2, 1.0, "io"),
                      (WT(4, 0) - 0.05, 1.0), (WT(4, 16) + 0.1, 0.0, "io"),
                      (WT(4, 19) - 0.1, 0.0), (WT(4, 20) + 0.05, 1.0, "o"), (99, 1.0)]
    return _B["keys"]

def B_sq(t):
    k0 = B_keys()[0][0]
    if t < k0:
        return 0.13 * (0.5 - 0.5 * math.cos(2 * math.pi * max(0.0, t - 12.15) / 1.5))
    return kf(t, B_keys())

def B_rate(t):
    return (B_sq(t + 0.02) - B_sq(t - 0.02)) / 0.04

def B_cum(t):
    out = inn = 0.0
    prev = B_sq(12.0)
    tt = 12.0 + 1 / 60
    while tt <= t:
        v = B_sq(tt)
        d = v - prev
        if d > 0: out += d
        else: inn -= d
        prev = v
        tt += 1 / 60
    return out, inn

def path_pt(path, u):
    return K.path_point(path, clamp(u, 0, 0.9999))

OUT_PATH = [(760, 612), (760, 548), (760, 500), (760, 466), (210, 466)]
IN_PATH = [(760, 1150), (760, 806), (760, 760), (760, 716), (720, 660)]

def spring_pts(x0, x1, y0, y1, coils=7):
    pts = [(x0, (y0 + y1) / 2)]
    n = coils * 2
    for i in range(1, n + 1):
        x = lerp(x0, x1, i / (n + 1))
        pts.append((x, y0 if i % 2 else y1))
    pts.append((x1, (y0 + y1) / 2))
    return pts

@V.scene(2, 4)
def pump_scene(p, t, L):
    sq = B_sq(t)
    rate = B_rate(t)
    out_c, in_c = B_cum(t)
    px = PX0 + PTRAVEL * sq
    hl_p = bump(t, WT(2, 6) - 0.15, WT(2, 6) + 0.15, WT(2, 12) - 0.2, WT(2, 12) + 0.1)
    hl_c = bump(t, WT(2, 9) - 0.15, WT(2, 9) + 0.15, L(3)[0] - 0.3, L(3)[0])
    hl_s = max(bump(t, WT(2, 12) - 0.15, WT(2, 12) + 0.15, L(3)[0] - 0.3, L(3)[0]),
               bump(t, WT(4, 4) - 0.15, WT(4, 4) + 0.15, WT(4, 9), WT(4, 9) + 0.3))
    # housing (translucent shell of the trigger head)
    HOUS = [(240, 420), (820, 408), (872, 440), (884, 850), (640, 850), (600, 780), (470, 760), (430, 560), (240, 520)]
    with p.flat():
        p.poly(HOUS, (255, 122, 64, 46))
    p.line(HOUS + [HOUS[0]], (255, 160, 110), 4)
    # bottle neck, collar and liquid below
    with p.flat():
        p.poly([(650, 920), (560, 1010), (560, 1150), (960, 1150), (960, 1010), (870, 920)], GLASS)
        p.rect([563, 1040, 957, 1150], fill=LIQ)
        p.rect([563, 1040, 957, 1050], fill=LIQ_L)
    p.line([(650, 920), (560, 1010), (560, 1150)], GLASS_E, 5)
    p.line([(870, 920), (960, 1010), (960, 1150)], GLASS_E, 5)
    p.rect([630, 850, 890, 922], fill=HEAD_D)
    for xr in range(645, 885, 20):
        p.line([(xr, 856), (xr, 916)], mix(HEAD_D, INK, .35), 3)
    # outlet: cavity, channel, nozzle
    with p.flat():
        p.rect([724, 476, 796, 552], fill=LIQ)
        p.rect([214, 452, 796, 480], fill=LIQ)
    p.line([(214, 448), (800, 448), (800, 556)], STEEL, 5)
    p.line([(214, 484), (720, 484), (720, 556)], STEEL, 5)
    p.rect([196, 438, 232, 494], fill=NOZ_C)
    p.circle(198, 466, 6, fill=INK)
    # outlet barrel + cup valve
    with p.flat():
        p.rect([748, 548, 772, 604], fill=LIQ)
    p.line([(744, 548), (744, 592)], STEEL, 5)
    p.line([(776, 548), (776, 592)], STEEL, 5)
    out_open = clamp(rate * 1.2) if rate > 0 else 0.0
    cupY = lerp(558, 538, out_open)
    p.rect([734, cupY - 34, 786, cupY], fill=WHITE)
    p.rect([745, cupY - 23, 775, cupY], fill=LIQ)
    # inlet: ball valve and dip tube
    with p.flat():
        p.rect([738, 730, 782, 800], fill=LIQ)
        p.rect([750, 800, 770, 1150], fill=LIQ)
    p.line([(734, 730), (734, 792), (748, 806), (748, 1040)], STEEL, 5)
    p.line([(786, 730), (786, 792), (772, 806), (772, 1040)], STEEL, 5)
    in_open = clamp(-rate * 1.2) if rate < 0 else 0.0
    ballY = lerp(790, 764, in_open)
    p.circle(760, ballY, 17, fill=(236, 240, 248))
    p.circle(754, ballY - 6, 5, fill=WHITE)
    # cylinder, chamber, piston, spring
    x0, y0, x1, y1 = CYL
    p.rect([x0, y0, x1, y1], fill=mix(STEEL_D, YEL, hl_c * 0.8))
    with p.flat():
        p.rect([x0, BORE_Y0, BORE_X1, BORE_Y1], fill=PANEL)
        p.rect([px, BORE_Y0, BORE_X1, BORE_Y1], fill=LIQ)
        p.rect([748, y0, 772, BORE_Y0], fill=LIQ)
        p.rect([748, BORE_Y1, 772, y1], fill=LIQ)
    sp = spring_pts(px + 4, BORE_X1 - 4, 624, 696)
    p.line(sp, mix(STEEL_D, INK, 0.2), 11)
    p.line(sp, mix(STEEL, YEL, hl_s), 6)
    pc = mix(WHITE, YEL, hl_p)
    p.rect([px - 38, 607, px, 713], fill=pc)
    p.rect([px - 10, 605, px, 715], fill=mix((70, 80, 100), YEL, hl_p * 0.5))
    rod_x0 = 326 + PTRAVEL * sq
    p.rect([rod_x0, 645, px - 38, 675], fill=mix((222, 226, 234), YEL, hl_p))
    # flow dots
    for k in range(18):
        u = (k / 18 + out_c * 1.3) % 1.0
        x, y = path_pt(OUT_PATH, u)
        p.circle(x, y, 6, fill=LIQ_L)
    for k in range(16):
        u = (k / 16 + in_c * 1.3) % 1.0
        x, y = path_pt(IN_PATH, u)
        if y < 600: continue
        p.circle(x, y, 6, fill=LIQ_L)
    # trigger lever + finger
    ang = -math.asin(clamp(PTRAVEL * sq / 190, -0.9, 0.9))
    trig = [rot2((PIV_B[0] + x, PIV_B[1] + y), ang, PIV_B) for x, y in TRIG_B]
    p.poly(trig, TRIG_C)
    p.line(trig + [trig[0]], (170, 176, 186), 3)
    p.circle(PIV_B[0], PIV_B[1], 11, fill=INK)
    p.circle(PIV_B[0], PIV_B[1], 5, fill=STEEL)
    fx, fy = rot2((PIV_B[0] - 40, PIV_B[1] + 330), ang, PIV_B)
    p.rr([40, fy - 30, fx - 6, fy + 30], 30, fill=(236, 188, 150))
    p.rr([40, fy + 8, fx - 14, fy + 30], 14, fill=(214, 160, 124))
    for kx in (fx - 120, fx - 104, fx - 230, fx - 214):
        p.line([(kx, fy - 22), (kx + 6, fy + 4)], (196, 142, 110), 3)
    p.rr([fx - 46, fy - 22, fx - 14, fy + 12], 10, fill=(250, 216, 196))
    # spray out of the nozzle while the piston is pushing in
    spray(p, (192, 466), math.pi + 0.08, t, lambda te: clamp(B_rate(te) * 1.5), n=60, life=0.55, reach=140, spread=0.42, size=6, fall=25)
    # labels: line 2
    pill(p, 600, 800, "PISTON", bump(t, WT(2, 6) - 0.1, WT(2, 6) + 0.15, WT(2, 12) - 0.3, WT(2, 12) - 0.1), bg=YEL, size=38)
    pill(p, 540, 537, "CYLINDER", bump(t, WT(2, 9) - 0.1, WT(2, 9) + 0.15, L(3)[0] - 0.4, L(3)[0] - 0.15), bg=WHITE, size=36)
    pill(p, 600, 800, "SPRING", bump(t, WT(2, 12) - 0.1, WT(2, 12) + 0.15, L(3)[0] - 0.4, L(3)[0] - 0.15), bg=YEL, size=38)
    # line 3: squeeze
    k_sq = bump(t, WT(3, 0) - 0.1, WT(3, 0) + 0.15, WT(4, 0) - 0.3, WT(4, 0) - 0.05)
    pill(p, 190, 1000, "SQUEEZE", k_sq, bg=YEL, size=40)
    k_in = bump(t, WT(3, 3) - 0.1, WT(3, 3) + 0.15, WT(4, 0) - 0.3, WT(4, 0) - 0.05)
    if k_in > 0:
        nud = 8 * math.sin(t * 8)
        darrow(p, (530 + nud, 754), (670 + nud, 754), WHITE, w=11, head=30, k=k_in)
        pill(p, 600, 804, "PUSHES IN", k_in, bg=WHITE, size=34)
    k_out = bump(t, WT(3, 6) - 0.1, WT(3, 6) + 0.15, WT(4, 0) - 0.3, WT(4, 0) - 0.05)
    pill(p, 420, 394, "OUT TO THE NOZZLE", k_out, bg=YEL, size=34)
    # line 4: let go, the spring pushes back, suction
    k_go = bump(t, WT(4, 0) - 0.1, WT(4, 0) + 0.15, WT(4, 19) - 0.3, WT(4, 19) - 0.1)
    pill(p, 190, 1000, "LET GO", k_go, bg=WHITE, size=40)
    k_sp = bump(t, WT(4, 4) - 0.1, WT(4, 4) + 0.15, WT(4, 10) - 0.3, WT(4, 10) - 0.05)
    if k_sp > 0:
        nud = 8 * math.sin(t * 8)
        darrow(p, (700 - nud, 754), (560 - nud, 754), YEL, w=11, head=30, k=k_sp)
        pill(p, 605, 804, "PUSHES BACK", k_sp, bg=YEL, size=30)
    k_su = bump(t, WT(4, 10) - 0.1, WT(4, 10) + 0.15, WT(4, 19) - 0.2, WT(4, 19))
    if k_su > 0:
        pill(p, 540, 394, "SUCTION", k_su, bg=YEL, size=38)
        for j in range(3):
            yy = 1130 - ((t * 120 + j * 60) % 180)
            darrow(p, (700, yy + 40), (700, yy - 10), YEL, w=7, head=20, k=k_su)
    k_nx = bump(t, WT(4, 19) - 0.1, WT(4, 19) + 0.1, 40, 41)
    pill(p, 190, 1000, "SQUEEZE", k_nx, bg=YEL, size=40)
    early_asks(p, t)

# ---------------- scene C: the two one-way valves ----------------
def C_phase(t):
    """0..1 within a pump cycle: squeeze for the first 0.38, release after."""
    return ((t - 28.16) / 1.7) % 1.0

def C_state(t):
    """(state, lift of the ball, lift of the cup, flow phase, piston 0..1) for the valve scene.
    Free pump cycles, held on the state each phrase describes."""
    hold = [(WT(5, 11) - 0.1, WT(5, 16) - 0.1, "release"), (WT(5, 16) - 0.1, WT(5, 20), "squeeze"),
            (WT(5, 27) - 0.1, WT(5, 30) - 0.1, "squeeze"), (WT(5, 30) - 0.1, 99, "release")]
    for a, b, stt in hold:
        if a <= t < b:
            bob = 0.88 + 0.12 * math.sin(t * 7)
            fu = (t * 0.9) % 1.0
            if stt == "release": return stt, bob, 0.0, fu, 0.0
            return stt, 0.0, bob, fu, 1.0
    u = C_phase(t)
    if u < 0.38:
        v = u / 0.38
        return "squeeze", 0.0, math.sin(math.pi * clamp(v * 1.2)), v, eo(v)
    v = (u - 0.38) / 0.62
    return "release", math.sin(math.pi * clamp(v * 1.4)), 0.0, v, 1 - eio(v)

def chip(p, cx, cy, s, ok, k, t, t0):
    if k <= 0: return
    pill(p, cx - 26, cy, s, k, bg=WHITE, size=30)
    w = len(s) * 30 * 0.62 + 48
    if ok: tick(p, cx - 26 + w / 2 + 34, cy, 24, k)
    else: cross(p, cx - 26 + w / 2 + 34, cy, 17, k, t - t0)

@V.scene(5)
def valve_scene(p, t, L):
    s0 = L(5)[0] - 0.3
    st, lift1, lift2, u, sqv = C_state(t)
    # top strip: straw -> valve 1 -> pump -> valve 2 -> nozzle
    k_strip = eo(prog(t, s0, s0 + 0.4))
    yS = 455
    if k_strip > 0:
        with p.flat():
            p.rr([110, yS - 13, 960, yS + 13], 13, fill=LIQ_D)
        p.rr([370, yS - 55, 600, yS + 55], 18, fill=SLATE_L)
        pxs = lerp(400, 470, sqv)
        p.rect([pxs, yS - 40, pxs + 18, yS + 40], fill=WHITE)
        p.rect([388, yS - 6, pxs, yS + 6], fill=WHITE)
        for xv, n_ in ((300, "1"), (660, "2")):
            act = 1.0
            p.circle(xv, yS, 34, fill=YEL if act else SLATE_L)
            p.text((xv, yS + 2), n_, f2("anton", 40), INK)
        p.poly([(900, yS - 26), (940, yS - 10), (940, yS + 10), (900, yS + 26)], HEAD_C)
        if st == "squeeze":
            for j in range(10):
                h = (j * 0.618) % 1
                rr_ = (t * 1.6 + j / 10) % 1.0
                p.circle(945 + rr_ * 45, yS + (h - 0.5) * 50 * rr_, 4, fill=MIST)
        flowing = st == "squeeze"
        for j in range(14):
            uu = (j / 14 + (t - s0) * 0.25) % 1.0
            x = lerp(120, 890, uu)
            if 266 < x < 334 or 626 < x < 694 or 370 < x < 600: continue
            p.circle(x, yS, 5, fill=LIQ_L)
        label_k = k_strip
        for x, s in ((190, "STRAW"), (485, "PUMP"), (905, "NOZZLE")):
            p.text((x, yS + 78), s, f2("dm", 28), MUTED)
    k_fwd = bump(t, WT(5, 6) - 0.15, WT(5, 6) + 0.15, WT(5, 8) + 0.2, WT(5, 8) + 0.45)
    if k_fwd > 0:
        darrow(p, (330, 372), (760, 372), YEL, w=10, head=30, k=k_fwd)
        pill(p, 545, 372, "ONE WAY ONLY", k_fwd, bg=YEL, size=32)
    # two windows
    act1 = bump(t, WT(5, 9) - 0.2, WT(5, 9) + 0.1, WT(5, 20) - 0.1, WT(5, 20) + 0.2)
    act2 = prog(t, WT(5, 21) - 0.2, WT(5, 21) + 0.1)
    for (wx0, wx1), act, num, name in (((100, 500), act1, "1", "BALL"), ((580, 980), act2, "2", "CUP")):
        k = eback(prog(t, s0 + 0.15, s0 + 0.55))
        if k <= 0: continue
        cxw = (wx0 + wx1) / 2
        h2 = 255 * k
        p.rr([cxw - 200 * k, 845 - h2, cxw + 200 * k, 845 + h2], 30, fill=PANEL, shadow=True)
        p.rr([cxw - 200 * k, 845 - h2, cxw + 200 * k, 845 + h2], 30, outline=mix(SLATE_L, YEL, act), width=4 + 4 * act)
        if k > 0.9:
            p.circle(wx0 + 50, 640, 24, fill=YEL if act > 0.3 else SLATE_L)
            p.text((wx0 + 50, 642), num, f2("anton", 30), INK)
            p.text((wx0 + 86, 640), name, f2("anton", 44), YEL if act > 0.3 else WHITE, anchor="lm")
    if eback(prog(t, s0 + 0.15, s0 + 0.55)) < 0.9: return
    # --- window 1: ball valve (vertical; up = towards the pump) ---
    open1 = (st == "release")
    ballY = lerp(866, 790, lift1)
    with p.flat():
        p.rect([250, 690, 350, 878], fill=LIQ)
        p.rect([284, 878, 316, 1030], fill=LIQ)
    p.line([(246, 690), (246, 872), (280, 900), (280, 1030)], STEEL, 6)
    p.line([(354, 690), (354, 872), (320, 900), (320, 1030)], STEEL, 6)
    p.circle(300, ballY, 30, fill=(236, 240, 248))
    p.circle(291, ballY - 10, 8, fill=WHITE)
    if open1:
        for j in range(7):
            uu = (j / 7 + t * 0.9) % 1.0
            y = lerp(1030, 700, uu)
            x = 300 if y > 880 else (300 + (40 if j % 2 else -40) * math.sin(math.pi * clamp((880 - y) / 120)) * (1 if abs(y - ballY) < 60 else 0.6))
            p.circle(x, y, 7, fill=LIQ_L)
        darrow(p, (420, 960), (420, 820), LIQ_L, w=9, head=26, k=1.0)
    else:
        nud = 10 * math.sin(t * 12)
        darrow(p, (420, 730 + nud), (420, 820 + nud), RED, w=9, head=26, k=1.0)
        p.text((300, 735), "PUSH", f2("dm", 26), RED)
    k_up = prog(t, WT(5, 13) - 0.1, WT(5, 13) + 0.15)
    chip(p, 185, 1060, "UP", True, k_up, t, WT(5, 13))
    k_dn = prog(t, WT(5, 18) - 0.1, WT(5, 18) + 0.15)
    chip(p, 375, 1060, "DOWN", False, k_dn, t, WT(5, 18))
    # --- window 2: cup valve over the end of the barrel (up = towards the nozzle) ---
    open2 = (st == "squeeze")
    cupY = lerp(884, 846, lift2)
    with p.flat():
        p.rect([760, 860, 800, 1030], fill=LIQ)
        p.rect([700, 690, 860, 846 if not open2 else 900], fill=LIQ_D)
    p.line([(756, 864), (756, 1030)], STEEL, 6)
    p.line([(804, 864), (804, 1030)], STEEL, 6)
    p.rect([734, cupY - 70, 826, cupY], fill=WHITE)
    p.rect([752, cupY - 52, 808, cupY], fill=LIQ)
    if open2:
        for j in range(9):
            uu = (j / 9 + t * 0.9) % 1.0
            y = lerp(1030, 690, uu)
            side = 1 if j % 2 else -1
            x = 780 if y > cupY else 780 + side * (56 + 10 * math.sin(uu * 9))
            p.circle(x, y, 7, fill=LIQ_L)
        darrow(p, (895, 960), (895, 800), LIQ_L, w=9, head=26, k=1.0)
    else:
        k_air = prog(t, WT(5, 31) - 0.3, WT(5, 31))
        for j in range(5):
            uu = (j / 5 + t * 0.7) % 1.0
            y = lerp(700, cupY - 76, math.sin(math.pi * uu / 2) if uu < 0.8 else 1 - (uu - 0.8) * 2)
            x = 780 + (j - 2) * 26
            p.circle(x, y, 9, outline=WHITE, width=3)
    k_out = prog(t, WT(5, 29) - 0.1, WT(5, 29) + 0.15)
    chip(p, 665, 1060, "OUT", True, k_out, t, WT(5, 29))
    k_ai = prog(t, WT(5, 32) - 0.1, WT(5, 32) + 0.15)
    chip(p, 845, 1060, "AIR IN", False, k_ai, t, WT(5, 32))

# ---------------- scene D: about one millilitre a squeeze ----------------
def ml_y(v): return 1100 - v * 62

@V.scene(6)
def ml_scene(p, t, L):
    tq = WT(6, 1)
    sq = eo(prog(t, tq - 0.1, tq + 0.12)) * (1 - prog(t, tq + 0.5, tq + 0.8))
    tf = TF(p, 230, 910, 0.75, 0.0, fx=-1)
    G = draw_bottle(p, tf, sq=sq, frac=0.5)
    # measuring cylinder
    level = 1.0 * eio(prog(t, tq + 0.3, tq + 0.95))
    with p.flat():
        p.rect([646, 760, 794, 1104], fill=(190, 220, 255, 40))
        if level > 0.01:
            p.rect([650, ml_y(level), 790, 1100], fill=LIQ)
            p.rect([650, ml_y(level), 790, ml_y(level) + 6], fill=LIQ_L)
    p.line([(646, 760), (646, 1104), (794, 1104), (794, 760)], GLASS_E, 6)
    p.line([(630, 756), (646, 760)], GLASS_E, 6)
    p.rr([600, 1104, 840, 1124], 8, fill=STEEL_D)
    for v in range(1, 6):
        y = ml_y(v)
        hl = v == 1 and t > tq + 0.9
        p.line([(760, y), (794, y)], YEL if hl else WHITE, 5 if hl else 3)
        p.text((810, y), f"{v}", f2("dm", 30), YEL if hl else MUTED, anchor="lm")
    p.text((866, ml_y(5) - 50), "ml", f2("dm", 30), MUTED, anchor="mm")
    # the stream arcs into the cylinder
    nx, ny = G["noz"]
    def arc(u):
        return (lerp(nx, 720, u), ny - 200 * u + (200 + 780 - ny) * u * u)
    for j in range(26):
        e = tq + j * 0.012
        age = t - e
        if 0 <= age <= 0.55:
            uu = age / 0.45
            if uu <= 1:
                x, y = arc(uu)
            else:
                x, y = 720, 780 + (uu - 1) * 900
                if y > ml_y(level): continue
            p.circle(x, y, 8, fill=LIQ_L)
    # big number
    k1 = prog(t, WT(6, 5) - 0.15, WT(6, 5) + 0.25)
    if k1 > 0:
        pop = eback(k1)
        p.text((540, 362), "ABOUT", f2("dm", int(40 * pop) + 1), MUTED)
        p.text((540, 470), "1 ml", f2("anton", int(170 * pop) + 1), YEL)
    kps = prog(t, tq - 0.05, tq + 0.2)
    pill(p, 540, 588, "PER SQUEEZE", kps, bg=WHITE, size=38)
    if t > tq + 0.9:
        ring(p, 777, ml_y(1), 30, prog(t, tq + 0.9, tq + 1.1), t, w=5)

# ---------------- scene E: the nozzle picks the shape ----------------
CAPC = (280, 590)
SWC = (770, 590)

def E_psi(t):
    return kf(t, [(0, -90), (WT(7, 6) - 0.25, -90), (WT(7, 6) + 0.25, 0, "back"),
                  (WT(8, 0) - 0.25, 0), (WT(8, 0) + 0.35, 180, "back"),
                  (WT(8, 14) - 0.25, 180), (WT(8, 14) + 0.25, 90, "back")])

def E_mode(t):
    if t < WT(7, 6): return "off"
    if t < WT(8, 0): return "spray"
    if t < WT(8, 14): return "stream"
    return "off2"

@V.scene(7, 8)
def nozzle_scene(p, t, L):
    s0 = L(7)[0] - 0.3
    psi = E_psi(t)
    mode = E_mode(t)
    # --- the nozzle cap, seen from the front ---
    kc = eback(prog(t, s0, s0 + 0.45))
    if kc > 0:
        cx, cy = CAPC
        hs = 125 * kc
        corners = [rot2((cx + x * hs, cy + y * hs), math.radians(psi), (cx, cy)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        sh = [(x, y + 12) for x, y in corners]
        p.poly(sh, (8, 12, 22))
        p.poly(corners, HEAD_C)
        p.line(corners + [corners[0]], HEAD_D, 5)
        p.circle(cx, cy, 34 * kc, fill=HEAD_D)
        p.circle(cx, cy, 14 * kc, fill=INK)
        if kc > 0.95:
            for beta, s in ((0, "SPRAY"), (90, "OFF"), (180, "STREAM"), (270, "OFF")):
                a = math.radians(beta + psi)
                lx, ly = cx + 90 * math.sin(a), cy - 90 * math.cos(a)
                top_now = abs(((beta + psi + 180) % 360) - 180) < 12
                rot_text(p, (lx, ly), s, 30, INK if top_now else WHITE, beta + psi)
        # pointer above the cap
        p.poly([(cx - 22, 430), (cx + 22, 430), (cx, 456)], YEL)
    ring(p, CAPC[0], CAPC[1], 170, bump(t, WT(7, 2) - 0.1, WT(7, 2) + 0.15, WT(7, 6) - 0.2, WT(7, 6)), t, w=6)
    # --- swirl chamber, seen from the front with the cap cut away ---
    kw = eback(prog(t, s0 + 0.2, s0 + 0.65))
    if kw > 0:
        cx, cy = SWC
        R = 130 * kw
        # feed channels (fixed in the body): top-right and bottom-left
        feeds = [((cx + 175, cy - R + 26), (cx + 40, cy - R + 26)), ((cx - 175, cy + R - 26), (cx - 40, cy + R - 26))]
        if mode == "stream":
            feeds = [((cx + 175, cy), (cx + 40, cy)), ((cx - 175, cy), (cx - 40, cy))]
        blocked = mode in ("off", "off2")
        p.circle(cx, cy, R + 14, fill=STEEL_D)
        p.circle(cx, cy, R, fill=PANEL)
        if not blocked:
            p.circle(cx, cy, R - 4, fill=LIQ_D)
        for a_, b_ in feeds:
            p.line([a_, b_], STEEL_D, 40)
            p.line([a_, b_], (60, 74, 96) if blocked else LIQ, 24)
        if blocked and kw > 0.9:
            # slots in the cap sit at 45 degrees, where no channel reaches them
            for ang_ in (45, 225):
                a = math.radians(ang_)
                q0 = (cx + (R - 6) * math.cos(a), cy + (R - 6) * math.sin(a))
                q1 = (cx + (R + 30) * math.cos(a), cy + (R + 30) * math.sin(a))
                p.line([q0, q1], (60, 74, 96), 22)
        p.circle(cx, cy, 18 * kw, fill=INK)
        if kw > 0.95 and mode == "spray":
            for j in range(22):
                u = (j / 22 + t * 0.55) % 1.0
                side = j % 2
                if u < 0.25:
                    v = u / 0.25
                    x = lerp(cx + 170, cx + 10, v) if side == 0 else lerp(cx - 170, cx - 10, v)
                    y = cy - R + 26 if side == 0 else cy + R - 26
                else:
                    v = (u - 0.25) / 0.75
                    a0 = -math.pi / 2 - 0.1 if side == 0 else math.pi / 2 - 0.1
                    a = a0 - v * 3.4 * math.pi
                    r = (R - 24) * (1 - 0.85 * v)
                    x, y = cx + r * math.cos(a), cy + r * math.sin(a)
                p.circle(x, y, 7, fill=LIQ_L)
            for j in range(3):
                a = -t * 5 + j * 2 * math.pi / 3
                p.arc([cx - 70, cy - 70, cx + 70, cy + 70], math.degrees(a), math.degrees(a) + 70, YEL, 6)
        if kw > 0.95 and mode == "stream":
            for j in range(16):
                u = (j / 16 + t * 0.7) % 1.0
                side = j % 2
                x = lerp(cx + 170, cx + 12, u) if side == 0 else lerp(cx - 170, cx - 12, u)
                p.circle(x, cy, 7, fill=LIQ_L)
        if blocked and t > WT(8, 14):
            cross(p, cx, cy, 40, prog(t, WT(8, 15) - 0.1, WT(8, 15) + 0.15), t - WT(8, 15))
    k_sw = bump(t, WT(7, 15) - 0.1, WT(7, 15) + 0.15, WT(8, 0) - 0.3, WT(8, 0) - 0.05)
    pill(p, SWC[0], 780, "SWIRL CHAMBER", k_sw, bg=YEL, size=34)
    k_st = bump(t, WT(8, 3) - 0.1, WT(8, 3) + 0.15, WT(8, 13) - 0.2, WT(8, 13))
    pill(p, SWC[0], 780, "STRAIGHT IN", k_st, bg=YEL, size=34)
    k_lu = prog(t, WT(8, 17) - 0.1, WT(8, 17) + 0.15)
    pill(p, SWC[0], 780, "DON'T LINE UP", k_lu, bg=RED, fg=WHITE, size=34)
    # --- side view: what comes out ---
    ko = eo(prog(t, s0 + 0.3, s0 + 0.7))
    if ko > 0:
        ny = 960
        p.rr([60, ny - 46, 186, ny + 46], 14, fill=HEAD_C)
        p.rect([150, ny - 30, 192, ny + 30], fill=NOZ_C)
        p.circle(192, ny, 7, fill=INK)
        sp_on = lambda te: 1.0 if WT(7, 8) <= te < WT(8, 0) else 0.0
        spray(p, (196, ny), 0.0, t, sp_on, n=110, life=0.9, reach=640, spread=0.24, size=7, fall=30)
        if WT(8, 1) <= t < WT(8, 14) + 0.5:
            k = prog(t, WT(8, 1), WT(8, 1) + 0.3) * (1 - prog(t, WT(8, 14), WT(8, 14) + 0.5))
            xe = lerp(196, 930, k)
            pts = [(lerp(196, xe, u), ny + 50 * (u * (xe - 196) / 734) ** 2) for u in np.linspace(0, 1, 12)]
            p.line(pts, LIQ, 13)
            p.line(pts, LIQ_L, 5)
            for j in range(8):
                h = (j * 0.618) % 1
                u = (t * 2.2 + j / 8) % 1.0
                x = xe + u * 50
                p.circle(x, ny + 52 + (h - 0.5) * 16 + 30 * u * u, 6, fill=LIQ_L)
        k_ws = bump(t, WT(7, 24) - 0.1, WT(7, 24) + 0.15, WT(8, 0) - 0.3, WT(8, 0) - 0.05)
        pill(p, 360, 1095, "WIDE SPRAY", k_ws, bg=WHITE, size=38)
        k_jet = bump(t, WT(8, 12) - 0.15, WT(8, 12) + 0.1, WT(8, 14) - 0.2, WT(8, 14))
        pill(p, 360, 1095, "JET", k_jet, bg=WHITE, size=42)
        k_off = prog(t, WT(8, 15) - 0.1, WT(8, 15) + 0.15)
        if k_off > 0:
            pill(p, 360, 1095, "NOTHING", k_off, bg=RED, fg=WHITE, size=38)

# ---------------- scene F: the vent ----------------
@V.scene(9)
def vent_scene(p, t, L):
    s0 = L(9)[0] - 0.3
    period = 0.9
    u = ((t - s0) / period) % 1.0
    sq = eo(clamp(u / 0.25)) * (1 - clamp((u - 0.42) / 0.35))
    frac = lerp(0.6, 0.44, prog(t, s0, L(9)[1]))
    vhl = prog(t, WT(9, 3) - 0.1, WT(9, 3) + 0.2)
    tf = TF(p, 330, 800, 1.0, 0.0, fx=-1)
    G = draw_bottle(p, tf, sq=sq, frac=frac, vent=True, vent_hl=vhl, dots=[((k / 8 + (t - s0) * 0.9) % 1.0) for k in range(8)], dot_col=LIQ_L)
    act = lambda te: 1.0 if (((te - s0) / period) % 1.0) < 0.4 and te > s0 + 0.05 else 0.0
    spray(p, G["noz"], G["noz_dir"], t, act, n=80, life=0.75, reach=380, spread=0.3)
    vx, vy = G["vent"]
    ring(p, vx, vy, 22, vhl, t, w=5)
    pill(p, 140, 690, "VENT", vhl, bg=YEL, size=38)
    # air bubbles coming in through the vent, into the space above the liquid
    k_air = prog(t, WT(9, 5) - 0.2, WT(9, 5) + 0.1)
    if k_air > 0:
        lev = G["level"]
        for j in range(7):
            uu = ((t - s0) * 0.8 + j / 7) % 1.0
            x = lerp(vx, 330 - 20 + (j % 3) * 30, eo(uu))
            y = lerp(vy, min(lev - 26, 760 + (j % 4) * 20), eo(uu))
            p.circle(x, y, 9 * k_air, outline=WHITE, width=3)
        pill(p, 155, 505, "AIR IN", k_air, bg=WHITE, size=36)
        darrow(p, (190, 538), (vx - 16, vy - 14), WHITE, w=7, head=22, k=k_air)
    k_pl = prog(t, WT(9, 10) - 0.1, WT(9, 10) + 0.2)
    pill(p, 700, 1110, "AIR TAKES ITS PLACE", k_pl, bg=YEL, size=30)
    # pressure gauge
    kg = eback(prog(t, s0 + 0.2, s0 + 0.6))
    if kg > 0:
        gx, gy, gr = 800, 880, 115 * kg
        p.circle(gx, gy, gr + 12, fill=STEEL_D)
        p.circle(gx, gy, gr, fill=WHITE)
        p.arc([gx - gr + 16, gy - gr + 16, gx + gr - 16, gy + gr - 16], 160, 220, RED, 18)
        p.arc([gx - gr + 16, gy - gr + 16, gx + gr - 16, gy + gr - 16], 250, 290, GREEN, 18)
        if kg > 0.95:
            p.text((gx - 56, gy + 52), "VACUUM", f2("dm", 20), RED)
            p.text((gx, gy + 52), "", f2("dm", 20), INK)
            p.text((gx + 4, gy - 64 - 30), "", f2("dm", 20), INK)
        a = math.radians(270 + 4 * math.sin(t * 9))
        p.line([(gx, gy), (gx + (gr - 30) * math.cos(a), gy + (gr - 30) * math.sin(a))], INK, 7)
        p.circle(gx, gy, 12, fill=INK)
        p.text((gx, gy - gr - 34), "PRESSURE INSIDE", f2("dm", 26), MUTED)
    k_nv = prog(t, WT(9, 15) - 0.1, WT(9, 15) + 0.15)
    if k_nv > 0:
        pill(p, 800, 1036, "NO VACUUM", k_nv, bg=GREEN, size=34)
        cross(p, 742, 900, 22, k_nv, t - WT(9, 15))

# ---------------- scene G: spray or stream? follow ----------------
@V.scene(10, 11)
def ask_scene(p, t, L):
    s0 = L(10)[0] - 0.3
    ka = eback(prog(t, WT(10, 5) - 0.15, WT(10, 5) + 0.2))
    kb = eback(prog(t, WT(10, 7) - 0.15, WT(10, 7) + 0.2))
    k0 = eo(prog(t, s0, s0 + 0.4))
    pill(p, 540, 400, "WHICH DO YOU USE MOST?", k0, bg=WHITE, size=34)
    kcard = eback(prog(t, s0 + 0.1, s0 + 0.5))
    for (x0, x1), kh, name, jet in (((100, 510), ka, "SPRAY", False), ((570, 980), kb, "STREAM", True)):
        k = kcard * (1 + 0.05 * math.sin(math.pi * clamp(kh)))
        if k <= 0: continue
        cx = (x0 + x1) / 2
        hw, hh = 205 * k, 240 * k
        p.rr([cx - hw, 715 - hh, cx + hw, 715 + hh], 34, fill=SLATE, shadow=True)
        hot = kh > 0.5
        p.rr([cx - hw, 715 - hh, cx + hw, 715 + hh], 34, outline=YEL if hot else SLATE_L, width=5)
        if k > 0.9:
            p.text((cx, 540), name, f2("anton", 72), YEL if hot else WHITE)
            nx, ny = x0 + 70, 760
            p.rr([nx - 40, ny - 34, nx + 30, ny + 34], 12, fill=HEAD_C)
            p.rect([nx + 10, ny - 20, nx + 40, ny + 20], fill=NOZ_C)
            if not jet:
                spray(p, (nx + 44, ny), 0.0, t, lambda te: 1.0 if te > s0 else 0.0, n=70, life=0.8, reach=290, spread=0.4, size=6, fall=40)
            else:
                pts = [(lerp(nx + 44, x1 - 40, u), ny + 40 * u * u) for u in np.linspace(0, 1, 10)]
                p.line(pts, LIQ, 12)
                p.line(pts, LIQ_L, 4)
    kc = bump(t, WT(10, 8) - 0.15, WT(10, 8) + 0.15, L(11)[0] - 0.25, L(11)[0])
    if kc > 0:
        comment_bubble(p, 175, 1060, kc, t, sc0=0.5)
        pill(p, 610, 1060, "TELL ME IN THE COMMENTS", kc, bg=WHITE, size=32)
    kf_ = prog(t, L(11)[0] - 0.1, L(11)[0] + 0.2)
    if kf_ > 0:
        plus_button(p, 112, 1060, kf_, t, L(11)[0])
        pill(p, 580, 1060, "FOLLOW FOR MORE EVERYDAY GENIUS", kf_, bg=YEL, size=32)

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    out = []
    ev, flips = A_plan()
    for t0, t1, up in ev:
        out += [(t0, "click"), (t0 + 0.02, "psst" if up else "pfft")]
    for f in flips:
        out.append((f[0] + 0.15, "slosh"))
    out += [(WT(3, 0) - 0.1, "click"), (WT(3, 3), "psstlong"), (WT(4, 0), "click"),
            (WT(4, 19) - 0.1, "click"), (WT(4, 19) - 0.05, "psst")]
    tt = L(5)[0] - 0.3
    while tt < L(5)[1]:
        out.append((tt + 0.02, "tick")); tt += 1.7
    tq = WT(6, 1)
    out += [(tq - 0.1, "click"), (tq, "squirt"), (tq + 0.5, "plip")]
    for ts in (WT(7, 6) - 0.25, WT(8, 0) - 0.25, WT(8, 14) - 0.25):
        out += [(ts, "tick"), (ts + 0.12, "tick"), (ts + 0.24, "tick")]
    out += [(WT(7, 8), "psstlong"), (WT(8, 1), "jet")]
    s0 = L(9)[0] - 0.3
    tt = s0
    while tt < L(9)[1]:
        out += [(tt + 0.05, "click"), (tt + 0.06, "psst")]; tt += 0.9
    for j in range(6):
        out.append((WT(9, 5) + j * 0.55, "bloop"))
    out += [(WT(10, 5) - 0.1, "pop"), (WT(10, 7) - 0.1, "pop"), (L(11)[0], "ding")]
    return out

if __name__ == "__main__":
    V.main()
