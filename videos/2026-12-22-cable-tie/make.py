"""Episode 55 (long): How does a cable tie lock? Posts 19:00 on 22 Dec 2026.
    python3 -I videos/2026-12-22-cable-tie/make.py tts | stills ... | render videos/2026-12-22-cable-tie.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K
from PIL import ImageChops

V = Video(
    "cable-tie", episode=55, title="How does a *cable tie* lock?", music="pluck",
    lines=[
        "You can undo a cable tie without cutting it.",
        "Slip a needle under the little flap in its head, lift it, and the strap pulls straight back out.",
        "That flap is called a pawl. And every tooth on the strap is a tiny ramp, all leaning the same way.",
        "Pull the strap in, and each ramp pushes the pawl up. Then it drops down behind that tooth.",
        "Pull it back, and the pawl catches the steep side of a tooth. So the loop can only get tighter.",
        "Lift the pawl, and nothing holds the strap. Releasable ties have a tab built in, just for that.",
        "Maurus Logan invented it in nineteen fifty-eight, after watching Boeing workers tie aircraft wiring with waxed cord.",
        "Pulling every knot tight around a finger left cuts and thick calluses, nicknamed hamburger hands.",
        "His first ties locked with a stainless steel tooth, and some still do.",
        "Over thirty billion Tie-Rap ties have been made, and this year he joined America's National Inventors Hall of Fame.",
        "Do you cut yours off, or will you try the needle trick? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "You can *undo* a cable tie *without* cutting it.",
        "Slip a *needle* under the little *flap* in its head, lift it, and the strap pulls straight *back* *out*.",
        "That flap is called a *pawl*. And every tooth on the strap is a tiny *ramp*, all leaning the *same* way.",
        "Pull the strap in, and each ramp pushes the pawl *up*. Then it *drops* down behind that tooth.",
        "Pull it back, and the pawl *catches* the *steep* side of a tooth. So the loop can only get *tighter*.",
        "*Lift* the pawl, and *nothing* holds the strap. Releasable ties have a *tab* built in, just for that.",
        "Maurus Logan invented it in *1958*, after watching *Boeing* workers tie aircraft wiring with *waxed* *cord*.",
        "Pulling every knot tight around a finger left *cuts* and thick *calluses*, nicknamed *hamburger* *hands*.",
        "His first ties locked with a *stainless* *steel* tooth, and some *still* do.",
        "Over *30* *billion* Ty-Rap ties have been made, and this year he joined America's National Inventors *Hall* *of* *Fame*.",
        "Do you *cut* yours off, or will you try the *needle* trick? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(55)
    if kind == "click":                     # pawl dropping behind a tooth: a small plastic tick
        n = int(0.05 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(5) / 5, "same")
        return 0.55 * (0.7 * hi + 0.45 * np.sin(2 * np.pi * 3100 * tt)) * np.exp(-tt / 0.005)
    if kind == "zip":                       # strap ratcheting through fast: a train of ticks
        n = int(0.5 * sr); out = np.zeros(n)
        for j in range(12):
            i0 = int(j * 0.04 * sr); m = min(int(0.02 * sr), n - i0); tt = np.arange(m) / sr
            noise = rng.standard_normal(m)
            out[i0:i0 + m] += 0.35 * (noise - np.convolve(noise, np.ones(4) / 4, "same")) * np.exp(-tt / 0.004)
        return out
    if kind == "snip":                      # scissors closing
        n = int(0.12 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        return 0.4 * (noise - np.convolve(noise, np.ones(3) / 3, "same")) * np.exp(-tt / 0.02) * (1 + np.sin(2 * np.pi * 60 * tt))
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

def mix(c1, c2, k):
    return tuple(int(lerp(a, b, clamp(k))) for a, b in zip(c1, c2))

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

def clipped(p, shapes, draw):
    """Draw with draw(q) on a fresh layer and keep only what falls inside shapes:
    [("rr", box, radius) | ("ell", cx, cy, r)] in output px."""
    lay = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    q = Pen(lay); q.shade = p.shade
    draw(q)
    bbs = []
    for sh in shapes:
        if sh[0] == "rr": bbs.append(sh[1])
        else: bbs.append([sh[1] - sh[3], sh[2] - sh[3], sh[1] + sh[3], sh[2] + sh[3]])
    x0 = max(0, int(min(b[0] for b in bbs) * S)); y0 = max(0, int(min(b[1] for b in bbs) * S))
    x1 = min(p.img.width, int(max(b[2] for b in bbs) * S) + 1); y1 = min(p.img.height, int(max(b[3] for b in bbs) * S) + 1)
    if x1 <= x0 or y1 <= y0: return
    mask = Image.new("L", (x1 - x0, y1 - y0), 0)
    md = ImageDraw.Draw(mask)
    for sh in shapes:
        if sh[0] == "rr":
            b = sh[1]
            md.rounded_rectangle([b[0] * S - x0, b[1] * S - y0, b[2] * S - x0, b[3] * S - y0], radius=sh[2] * S, fill=255)
        else:
            _, cx, cy, r = sh
            md.ellipse([(cx - r) * S - x0, (cy - r) * S - y0, (cx + r) * S - x0, (cy + r) * S - y0], fill=255)
    piece = lay.crop((x0, y0, x1, y1))
    piece.putalpha(ImageChops.multiply(piece.getchannel("A"), mask))
    p.img.alpha_composite(piece, (x0, y0))

def ring(p, cx, cy, r, k, t, col=YEL, w=8):
    if k <= 0: return
    p.circle(cx, cy, r + 6 * pulse(t, 0.7), outline=col, width=max(1, w * clamp(k)))

def label(p, x, y, s, size=26, col=MUTED, anchor="mm"):
    p.text((x, y), s, f2("dm", size), col, anchor=anchor)

def hatch(p, box, gap, col, w):
    """45-degree hatching inside an axis-aligned screen rectangle."""
    x0, y0, x1, y1 = box
    h = y1 - y0
    if h <= 0 or x1 <= x0: return
    c = x0 - h - (x0 % gap)
    while c < x1:
        u0, u1 = max(0.0, x0 - c), min(h, x1 - c)
        if u1 > u0:
            p.line([(c + u0, y1 - u0), (c + u1, y1 - u1)], col, w)
        c += gap

class Cam:
    def __init__(self, cx, cy, fx, fy, s):
        self.cx, self.cy, self.fx, self.fy, self.s = cx, cy, fx, fy, s
    def __call__(self, x, y):
        return (self.cx + self.s * (x - self.fx), self.cy + self.s * (y - self.fy))
    def box(self, x0, y0, x1, y1):
        a, b = self(x0, y0), self(x1, y1)
        return [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]
    def inv_x(self, X):
        return self.fx + (X - self.cx) / self.s

# ---------------- palette ----------------
NYLON, NYLON_D, NYLON_C, NYLON_H = (240, 232, 206), (132, 118, 90), (186, 170, 132), (160, 145, 110)
HOLE_C = (14, 20, 32)
PANEL = (16, 26, 44)
STEEL, STEEL_D = (206, 214, 226), (96, 106, 124)
COPPER = (226, 146, 82)
SKIN, SKIN_D, SKIN_L = (232, 182, 148), (168, 112, 86), (244, 204, 178)
WAX, WAX_D = (246, 234, 178), (164, 144, 86)
WOOD, WOOD_D, WOOD_G = (196, 150, 96), (120, 84, 46), (178, 132, 82)
GOLD, GOLD_D = (246, 196, 72), (166, 118, 30)
CABLE_COLS = [RED, BLUE, GREEN, ORANGE]

# ---------------- the cut-away model (units: strap pitch = 1; y down; strap top at y = 0) ----------------
PIT, ST, HT = 1.0, 1.05, 0.55           # tooth pitch, strap thickness, tooth height
HX0, HX1, HY0, HY1 = -2.6, 2.6, -3.5, 1.95
CH0, CH1 = -HT - 0.16, ST + 0.12        # channel the strap runs through
HINGE = (-2.05, -1.8)
LP, WP = 2.5, 0.33                      # pawl length, half width
A_END, TIP_LEN = 4.6, 0.9               # strap tail tip (strap coordinate) and its smooth lead-in
NW = 0.11                               # needle half thickness
TH_MIN, TH_MAX = math.radians(1.0), math.radians(58.0)
POCKET = [(-2.5, CH0), (-2.5, -2.35), (-1.7, -2.45), (1.0, -1.95), (1.0, CH0)]
LIFT_Y = -HT - 0.5

def prof(a):
    if a > A_END - TIP_LEN: return 0.0
    return HT * (1 - (a / PIT) % 1.0)

def pawl_B(th):
    c, s_ = math.cos(th), math.sin(th)
    return (HINGE[0] + LP * c - WP * s_, HINGE[1] + LP * s_ + WP * c)

def needle_top(nd, x):
    if nd is None: return None
    tx, ty, ang = nd
    if x < tx: return None
    d = (x - tx) / max(0.2, math.cos(ang))
    return ty + d * math.sin(ang) - NW * min(1.0, d / 0.8)

def surf_y(x, s, nd=None):
    a = x - s
    y = CH1 - 0.15 if a > A_END else -prof(a)
    ny = needle_top(nd, x)
    if ny is not None: y = min(y, ny)
    return y

_THL = []
def th_lift():
    if not _THL:
        th = TH_MIN
        while th < TH_MAX and pawl_B(th)[1] < LIFT_Y: th += 0.001
        _THL.append(th)
    return _THL[0]

_PR = {}
def pawl_theta(s, nd=None, lift=0.0):
    key = (round(s, 4), None if nd is None else tuple(round(v, 4) for v in nd), round(lift, 3))
    if key in _PR: return _PR[key]
    N = 320
    th = TH_MAX
    for i in range(N + 1):
        tt = TH_MIN + (TH_MAX - TH_MIN) * i / N
        B = pawl_B(tt)
        if B[1] >= surf_y(B[0], s, nd):
            th = tt; break
    if lift > 0: th = lerp(th, min(th, th_lift()), clamp(lift))
    _PR[key] = th
    return th

def a_tip(s, nd=None, lift=0.0):
    return pawl_B(pawl_theta(s, nd, lift))[0] - s

def block_s(s0, s_min=None):
    """Pulling back from s0: the strap stops just before the pawl would pass a steep face."""
    s_min = s0 - 3 if s_min is None else s_min
    k0 = math.floor(a_tip(s0) / PIT)
    s = s0
    while s > s_min:
        s2 = s - 0.004
        if math.floor(a_tip(s2) / PIT) > k0: return s
        s = s2
    return s_min

def next_snap_s(s0, s_max=None):
    """Pushing in from s0: the first s where the pawl drops behind a tooth."""
    s_max = s0 + 3 if s_max is None else s_max
    k0 = math.floor(a_tip(s0) / PIT)
    s = s0
    while s < s_max:
        s2 = s + 0.004
        if math.floor(a_tip(s2) / PIT) < k0: return s2
        s = s2
    return s_max

_SI = []
def s_init():
    """Strap position with the pawl resting in a valley, just in front of a steep face."""
    if not _SI:
        lo, hi = -1.5, 1.0
        for _ in range(40):
            mid = (lo + hi) / 2
            if a_tip(mid) > -0.06: lo = mid
            else: hi = mid
        _SI.append((lo + hi) / 2)
    return _SI[0]

def strap_pts(s, x_lo, x_hi):
    a_lo, a_hi = x_lo - s, min(x_hi - s, A_END)
    if a_hi <= a_lo + 0.01: return None
    a_t = min(a_hi, A_END - TIP_LEN)
    top = [(a_lo, -prof(a_lo))]
    if a_t > a_lo:
        k = math.floor(a_lo / PIT) + 1
        while k * PIT < a_t:
            top += [(k * PIT - 0.001, 0.0), (k * PIT, -HT)]
            k += 1
        top.append((a_t, -prof(a_t - 1e-6)))
    if a_hi > A_END - TIP_LEN:
        top.append((max(a_lo, A_END - TIP_LEN), 0.0))
        if a_hi >= A_END - 0.25:
            top += [(A_END - 0.25, 0.0), (A_END, 0.42), (A_END, ST - 0.12)]
            bot_end = A_END - 0.12
        else:
            top.append((a_hi, 0.0)); bot_end = a_hi
    else:
        bot_end = a_hi
    pts = top + [(bot_end, ST), (a_lo, ST)]
    return [(a + s, y) for a, y in pts]

def draw_needle(p, C, nd, col=STEEL, k=1.0):
    if nd is None or k <= 0: return
    tx, ty, ang = nd
    L_ = 9.0
    ca, sa = math.cos(ang), math.sin(ang)
    nx, ny = -sa, ca
    def P(d, w): return C(tx + d * ca + w * nx, ty + d * sa + w * ny)
    body = [P(0, 0), P(0.8, NW), P(L_, NW * 1.1), P(L_ + 0.2, 0), P(L_, -NW * 1.1), P(0.8, -NW)]
    p.poly(body, col)
    p.line(body + [body[0]], STEEL_D, max(2, 0.03 * C.s))
    p.line([P(0.9, -NW * 0.4), P(L_ - 0.3, -NW * 0.4)], WHITE, max(1, 0.02 * C.s))

def draw_cut(p, C, s, x_lo, x_hi, nd=None, lift=0.0, steel=0.0, tab=0.0, glow_pawl=0.0, glow_teeth=0.0,
             teeth_sweep=None, glow_face=0.0, shake=0.0, labels=0.0):
    """Side cut-away of the head with the strap through it. Returns the pawl's contact point (screen)."""
    sc = C.s
    th = pawl_theta(s, nd, lift)
    lw = max(2, 0.03 * sc)
    sx = shake
    with p.flat():
        # head: cut face (hatched), then the channel and the pawl's pocket
        hb = C.box(HX0, HY0, HX1, HY1)
        p.rr(hb, 0.25 * sc, fill=NYLON_C, outline=NYLON_D, width=lw)
        hatch(p, [hb[0] + 4, hb[1] + 4, hb[2] - 4, hb[3] - 4], max(10, int(0.22 * sc)), NYLON_H, max(1, 0.025 * sc))
        p.rect(C.box(HX0 - 0.02, CH0, HX1 + 0.02, CH1), fill=HOLE_C)
        p.poly([C(x, y) for x, y in POCKET], HOLE_C)
        if tab > 0:                                          # slot for the release tab
            c, s_ = math.cos(th), math.sin(th)
            e = (HINGE[0] - 2.5 * c, HINGE[1] - 2.5 * s_)
            p.line([C(*HINGE), C(*e)], HOLE_C, (2 * WP + 0.25) * sc * clamp(tab * 3))
    # strap
    pts = strap_pts(s, x_lo, x_hi)
    if pts:
        poly = [C(x + sx, y) for x, y in pts]
        p.poly(poly, NYLON)
        p.line(poly + [poly[0]], NYLON_D, lw)
        if glow_teeth > 0 or teeth_sweep is not None:
            k = math.floor((x_lo - s) / PIT) + 1
            while k * PIT + s < min(x_hi, A_END - TIP_LEN + s):
                g = glow_teeth
                if teeth_sweep is not None:
                    xs = k * PIT + s
                    g = max(g, clamp(1 - abs(xs - teeth_sweep) / 1.2))
                if g > 0.02:
                    a0 = C(k * PIT + s + sx, -HT); a1 = C(k * PIT + s + PIT * 0.96 + sx, -0.02)
                    p.line([a0, a1], mix(NYLON, YEL, g), max(3, 0.07 * sc * g))
                k += 1
        if glow_face > 0:
            B = pawl_B(th)
            kf = math.floor((B[0] - s) / PIT) + 1
            xf = kf * PIT + s + sx
            p.line([C(xf, 0.0), C(xf, -HT)], YEL, max(4, 0.1 * sc * glow_face))
    # pawl (with hinge web) and, for releasable ties, its tab
    c, s_ = math.cos(th), math.sin(th)
    n = (-s_, c)
    B = pawl_B(th)
    Bs = (B[0] + sx * 0.6, B[1])
    top_end = (Bs[0], Bs[1] - 2 * WP * 1.08)
    H0 = (HINGE[0] - WP * n[0], HINGE[1] - WP * n[1])
    H1 = (HINGE[0] + WP * n[0], HINGE[1] + WP * n[1])
    pc = mix(mix(NYLON, STEEL, steel), YEL, glow_pawl * 0.55)
    po = mix(NYLON_D, STEEL_D, steel)
    web = [C(HX0 + 0.05, HINGE[1] - 0.35), C(HINGE[0], HINGE[1] - 0.35), C(HINGE[0], HINGE[1] + 0.3), C(HX0 + 0.05, HINGE[1] + 0.3)]
    p.poly(web, NYLON_C)
    if tab > 0:
        kt = eo(clamp(tab))
        e = (HINGE[0] - 2.5 * kt * c, HINGE[1] - 2.5 * kt * s_)
        tpoly = [C(HINGE[0] - WP * 0.8 * n[0], HINGE[1] - WP * 0.8 * n[1]), C(e[0] - WP * 0.8 * n[0], e[1] - WP * 0.8 * n[1]),
                 C(e[0] + WP * 0.8 * n[0], e[1] + WP * 0.8 * n[1]), C(HINGE[0] + WP * 0.8 * n[0], HINGE[1] + WP * 0.8 * n[1])]
        p.poly(tpoly, pc)
        p.line(tpoly + [tpoly[0]], po, lw)
        if kt > 0.5:
            pr = 0.42 * sc * eback(prog(kt, 0.5, 1.0))
            ex, ey = C(*e)
            p.circle(ex, ey, pr, fill=pc, outline=po, width=lw)
    if glow_pawl > 0:
        gl = [C(*H0), C(*top_end), C(*Bs), C(*H1)]
        p.line(gl + [gl[0]], YEL, max(4, 0.09 * sc * glow_pawl))
    body = [C(*H0), C(*top_end), C(*Bs), C(*H1)]
    p.poly(body, pc)
    p.line(body + [body[0]], po, lw)
    hx, hy = C(*HINGE)
    p.circle(hx, hy, WP * 1.05 * sc, fill=pc, outline=po, width=lw)
    p.circle(hx, hy, WP * 0.3 * sc, fill=po)
    if labels > 0:
        lc = mix(NYLON_C, INK, labels)
        p.text(C(0, HY0 + 0.45), "HEAD", f2("dm", max(10, int(0.32 * sc))), lc)
        p.text(C(x_lo + 1.4 if x_lo + 1.4 < HX0 - 0.9 else HX1 + 1.0, ST * 0.5), "STRAP", f2("dm", max(10, int(0.3 * sc))), mix(NYLON, INK, labels))
    draw_needle(p, C, nd)
    return C(*Bs)

# ---------------- the end view: a tie round a bundle of cables ----------------
R0, R1, L0 = 144.0, 196.0, 380.0

def draw_endview(p, cx, cy, sc, R, spread, needle_k=0.0, wob=0.0, t=0.0):
    d = (50 + 30 * spread) * sc
    sag = 26 * spread * sc
    for j, ((ox, oy), col) in enumerate(zip([(-1, -1), (1, -1), (-1, 1), (1, 1)], CABLE_COLS)):
        x = cx + ox * d + 3 * wob * math.sin(t * 9 + j) * sc
        y = cy + oy * d + sag * (1.2 if oy > 0 else 0.6)
        p.circle(x, y, 58 * sc, fill=mix(col, INK, 0.45))
        p.circle(x, y, 50 * sc, fill=col)
        p.circle(x, y, 20 * sc, fill=COPPER)
    r = R * sc
    w = 26 * sc
    p.circle(cx, cy, r, outline=NYLON_D, width=w + 6 * sc)
    p.circle(cx, cy, r, outline=NYLON, width=w)
    hy = cy + r
    hw, hh = 104 * sc, 72 * sc
    tail = max(18.0, L0 - 2 * math.pi * (R - R0)) * sc
    x0 = cx + hw / 2 - 6 * sc
    p.rr([x0, hy - w / 2, x0 + tail, hy + w / 2], w / 2, fill=NYLON, outline=NYLON_D, width=max(2, 3 * sc))
    xx = x0 + 18 * sc
    while xx < x0 + tail - 18 * sc:
        p.line([(xx, hy - w / 2 + 4 * sc), (xx, hy + w / 2 - 4 * sc)], NYLON_D, max(1, 2.5 * sc))
        xx += 16 * sc
    p.rr([cx - hw / 2, hy - hh / 2 + 4 * sc, cx + hw / 2, hy + hh / 2 + 4 * sc], 12 * sc, fill=NYLON, outline=NYLON_D, width=max(2, 4 * sc))
    if needle_k > 0:
        kx = eo(clamp(needle_k))
        tipx = lerp(cx + hw / 2 + 170 * sc, cx + hw * 0.15, kx)
        tipy = hy - 14 * sc
        a0 = (tipx, tipy); a1 = (tipx + 230 * sc, tipy - 70 * sc)
        p.line([a0, a1], STEEL_D, 12 * sc)
        p.line([a0, a1], STEEL, 8 * sc)
    return (cx, hy)

def scissors(p, cx, cy, sc, opn, rot=0.0, k=1.0):
    if k <= 0: return
    sc *= eback(clamp(k))
    for sgn in (1, -1):
        a = rot + sgn * opn
        ca, sa = math.cos(a), math.sin(a)
        nx, ny = -sa, ca
        blade = [(cx + nx * 24 * sc, cy + ny * 24 * sc), (cx + ca * 175 * sc, cy + sa * 175 * sc), (cx - nx * 6 * sc, cy - ny * 6 * sc)]
        p.poly(blade, STEEL)
        p.line(blade + [blade[0]], STEEL_D, max(2, 3 * sc))
        hx, hy = cx - ca * 100 * sc, cy - sa * 100 * sc
        p.line([(cx, cy), (hx, hy)], RED, 16 * sc)
        p.circle(hx - ca * 26 * sc, hy - sa * 26 * sc, 34 * sc, outline=RED, width=14 * sc)
    p.circle(cx, cy, 10 * sc, fill=STEEL_D)

def needle_icon(p, x0, y0, x1, y1, w, k=1.0):
    if k <= 0: return
    x1, y1 = lerp(x0, x1, eback(clamp(k))), lerp(y0, y1, eback(clamp(k)))
    ang = math.atan2(y1 - y0, x1 - x0)
    nx, ny = -math.sin(ang), math.cos(ang)
    L_ = math.hypot(x1 - x0, y1 - y0)
    def P(d, ww): return (x0 + d * math.cos(ang) + ww * nx, y0 + d * math.sin(ang) + ww * ny)
    body = [P(0, 0), P(L_ * 0.18, w), P(L_, w * 1.1), P(L_ + w, 0), P(L_, -w * 1.1), P(L_ * 0.18, -w)]
    p.poly(body, STEEL)
    p.line(body + [body[0]], STEEL_D, 3)
    p.line([P(L_ * 0.82, 0), P(L_ * 0.96, 0)], PANEL, max(2, w * 0.7))

# ---------------- asks (comment + follow), top slot ----------------
TOP = 372
ASK = (4.2, 7.8)
FOLLOW = (8.2, 11.8)
QTEXT = "CUT IT, OR TRY THE NEEDLE?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.34)
        pill(p, 585, TOP, QTEXT, kq, bg=WHITE, size=32)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 0: undone with a needle, then the same thing slowed down ----------------
EV0, EV1 = (540, 600, 1.0), (165, 500, 0.38)
IN0, IN1 = (790, 965, 135), (590, 815, 315)
IN_FX, IN_FY, IN_K = -0.45, -0.95, 46 / 140       # inset focus (model) and px per unit per px of radius
N_IN0 = (0.2, 0.8)
PRY0 = (0.8, 1.0)
PULL0 = (0.95, 1.95)
T_UNDONE = 2.0
NX_OUT, NX_IN, NY0, NANG0 = 7.2, -0.65, -HT - 0.13, -0.06

def REW0(): a1, _ = V.L(1); return (a1 - 0.35, a1 + 0.1)
def N_IN1(): return (WT(1, 0) - 0.05, WT(1, 3) + 0.15)
def PRY1(): return (WT(1, 10) - 0.05, WT(1, 11) + 0.25)
def PULL1(): return (WT(1, 14) - 0.05, V.L(1)[1] + 0.25)

def nd_from(kin, kpry):
    if kin <= 0: return None
    x = lerp(NX_OUT, NX_IN, eio(clamp(kin)))
    return (x, NY0 - 0.42 * eio(clamp(kpry)), NANG0 + 0.1 * eio(clamp(kpry)))

def s0_state(t):
    """(strap s, needle, loop radius, spread, slow-mo flag)."""
    rew = REW0()
    if t < rew[0]:
        kin, kpry = prog(t, *N_IN0), prog(t, *PRY0)
        kp = eio(prog(t, *PULL0))
        return -2.2 * kp, nd_from(kin, kpry), lerp(R0, R1, kp), kp
    if t < rew[1]:
        k = 1 - eio(prog(t, *rew))
        return -2.2 * k, nd_from(k, k), lerp(R0, R1, k), k
    kin, kpry = prog(t, *N_IN1()), prog(t, *PRY1())
    kp = prog(t, *PULL1())
    return -8.6 * eio(kp), nd_from(kin, kpry), lerp(R0, R1, eio(kp)), eio(kp)

@V.scene(0, 1)
def hook(p, t, L):
    rew = REW0()
    mv = eio(prog(t, *rew))
    s, nd, R, spread = s0_state(t)
    ecx, ecy, esc = [lerp(a, b, mv) for a, b in zip(EV0, EV1)]
    nk = prog(t, *N_IN0) if t < rew[0] else (1 - mv if t < rew[1] else prog(t, *N_IN1()))
    head = draw_endview(p, ecx, ecy, esc, R, spread, needle_k=nk, wob=bump(t, PULL0[0], PULL0[0] + 0.2, PULL0[1], PULL0[1] + 0.4), t=t)
    # scissors: not needed
    ksc = bump(t, 0.0, 0.25, rew[0] - 0.3, rew[0])
    scissors(p, 250, 1010, 0.85, 0.32 * (0.6 + 0.4 * math.sin(t * 9)) if t < 0.85 else 0.12, rot=-0.35, k=ksc)
    pill(p, 250, 880, "SCISSORS?", bump(t, 0.1, 0.35, 0.9, 1.1), bg=WHITE, size=36)
    cross(p, 250, 1010, 70, bump(t, 0.85, 1.0, rew[0] - 0.3, rew[0]), shake_t=t - 0.85)
    # undone
    k_un = bump(t, T_UNDONE, T_UNDONE + 0.25, rew[0] - 0.15, rew[0] + 0.1)
    pill(p, 540, 395 + 0 * k_un, "UNDONE!", k_un, bg=GREEN, size=46)
    tick(p, 690, 395, 30, k_un)
    pill(p, 250, 880, "NO SCISSORS", bump(t, 1.15, 1.35, rew[0] - 0.3, rew[0]), bg=GREEN, size=36)
    # magnifier on the head: small during the hook, big for the slow-mo
    k_in = prog(t, 0.05, 0.4)
    if k_in > 0:
        cx, cy, r = [lerp(a_, b_, mv) for a_, b_ in zip(IN0, IN1)]
        r *= eback(k_in)
        lx, ly = head
        dxl, dyl = lx - cx, ly - cy
        dl = max(1.0, math.hypot(dxl, dyl))
        if dl > r + 30:
            p.line([(cx + dxl / dl * r, cy + dyl / dl * r), (lx - dxl / dl * 34 * esc, ly - dyl / dl * 34 * esc)], YEL, 4)
            ring(p, lx, ly, 46 * esc + 6, k_in, t, col=YEL, w=5)
        p.circle(cx, cy, r + 9, fill=YEL)
        with p.flat():
            p.circle(cx, cy, r, fill=PANEL)
        CI = Cam(cx, cy, IN_FX, IN_FY, IN_K * r)
        slow = t >= rew[1]
        gp = bump(t, WT(1, 6) - 0.1, WT(1, 6) + 0.2, WT(1, 14), WT(1, 14) + 0.3) if slow else 0.0
        x_lo, x_hi = CI.inv_x(cx - r - 5), CI.inv_x(cx + r + 5)
        clipped(p, [("ell", cx, cy, r)],
                lambda q: draw_cut(q, CI, s, x_lo, x_hi, nd=nd, glow_pawl=gp, labels=prog(t, rew[1], rew[1] + 0.4)))
        if rew[0] < t < rew[1] + 0.15:
            pill(p, cx - r * 0.55, cy + r * 0.86, "REWIND", k_in, bg=WHITE, size=30)
        pill(p, cx - r * 0.62, cy - r * 0.78, "SLOW-MO", bump(t, rew[1], rew[1] + 0.25, L(1)[1] + 0.1, L(1)[1] + 0.35), bg=WHITE, size=30)
        if slow:
            pill(p, cx, cy + r * 0.68, "NEEDLE", bump(t, WT(1, 2) - 0.1, WT(1, 2) + 0.2, WT(1, 6) - 0.2, WT(1, 6)), bg=YEL, size=38)
            pill(p, cx, cy + r * 0.68, "FLAP", bump(t, WT(1, 6) - 0.1, WT(1, 6) + 0.2, WT(1, 10) - 0.2, WT(1, 10)), bg=YEL, size=42)
            pill(p, cx, cy + r * 0.68, "LIFT IT", bump(t, WT(1, 10) - 0.1, WT(1, 10) + 0.2, WT(1, 14) - 0.2, WT(1, 14)), bg=YEL, size=40)
            pill(p, cx, cy + r * 0.68, "PULLS BACK OUT", prog(t, WT(1, 14), WT(1, 14) + 0.3), bg=GREEN, size=36)
            kpa = prog(t, WT(1, 14), WT(1, 14) + 0.3)
            if kpa > 0:
                u = (t * 1.6) % 1.0
                ax = cx - r * 0.15 - 60 * u
                p.arrow((ax + 120, cy + r * 0.45), (ax - 20 * kpa, cy + r * 0.45), GREEN, width=12, head=32)
    early_asks(p, t)

# ---------------- scene 1: big cut-away: the pawl, the ramps, in and back ----------------
BOX1 = [80, 440, 1000, 1150]
C1 = Cam(660, 880, 0, 0, 100)

def S1_IN():
    return (WT(3, 0), WT(3, 13) + 0.03)

_S1 = {}
def s1_marks():
    if not _S1:
        s0 = s_init()
        s_sn = next_snap_s(s0)
        _S1["s0"] = s0
        _S1["d1"] = s_sn - s0 + 0.05
        s_end = s0 + _S1["d1"] + 2.6
        _S1["s_end"] = s_end
        _S1["s_blk"] = block_s(s_end)
    return _S1

def s1_state(t):
    m = s1_marks()
    a3, e3 = V.L(3)
    i0, i1 = S1_IN()
    if t < i0: return m["s0"]
    if t < i1: return m["s0"] + m["d1"] * eio(prog(t, i0, i1))
    s_a = m["s0"] + m["d1"]
    if t < e3 - 0.05: return lerp(s_a, m["s_end"], prog(t, i1, e3 - 0.05))
    b0, b1 = WT(4, 0) - 0.05, WT(4, 6)
    if t < b0: return m["s_end"]
    return lerp(m["s_end"], m["s_blk"], prog(t, b0, b1) ** 1.6)

def TUGS1(): return [WT(4, 8), WT(4, 8) + 0.38, WT(4, 11) + 0.1]

def tug_shake(t, tugs):
    sh = 0.0
    for t0 in tugs:
        sh += -0.06 * bump(t, t0, t0 + 0.06, t0 + 0.1, t0 + 0.25)
    return sh

def mini_loop(p, cx, cy, sc, tight, t, k):
    """A tiny tie round a bundle, closing up as `tight` goes 0 -> 1."""
    if k <= 0: return
    sc *= eback(clamp(k))
    R = lerp(R1, R0, tight)
    draw_endview(p, cx, cy, sc, R, 1 - tight, t=t)

@V.scene(2, 4)
def mechanism(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3); a4, e4 = L(4)
    s = s1_state(t)
    tugs = TUGS1()
    sh = tug_shake(t, tugs)
    with p.flat():
        p.rr(BOX1, 48, fill=PANEL, outline=SLATE_L, width=4)
    gp = bump(t, WT(2, 1) - 0.1, WT(2, 1) + 0.2, WT(2, 7), WT(2, 7) + 0.3) + 0.6 * bump(t, WT(3, 8), WT(3, 9), WT(3, 13), WT(3, 13) + 0.3)
    sweep = None
    if WT(2, 7) - 0.2 < t < e2 + 0.3:
        sweep = lerp(C1.inv_x(BOX1[0]), C1.inv_x(BOX1[2]), prog(t, WT(2, 7), WT(2, 15)))
    gt = bump(t, WT(2, 15), WT(2, 15) + 0.2, e2, e2 + 0.3)
    gf = bump(t, WT(4, 8) - 0.1, WT(4, 8) + 0.2, WT(4, 13), WT(4, 13) + 0.3)
    x_lo, x_hi = C1.inv_x(BOX1[0]), C1.inv_x(BOX1[2])
    out = {}
    def draw(q):
        out["B"] = draw_cut(q, C1, s, x_lo, x_hi, glow_pawl=min(1, gp), glow_teeth=gt, teeth_sweep=sweep, glow_face=gf,
                            shake=sh, labels=prog(t, a2 - 0.2, a2 + 0.3))
    clipped(p, [("rr", BOX1, 48)], draw)
    bx, by = out["B"]
    # labels
    kpw = bump(t, WT(2, 5) - 0.1, WT(2, 5) + 0.2, WT(2, 7) + 0.2, WT(2, 7) + 0.5)
    if kpw > 0:
        p.line([(260, 590), (C1(-1.0, -1.25)[0], C1(-1.0, -1.25)[1])], YEL, 5 * kpw)
        pill(p, 220, 560, "PAWL", kpw, bg=YEL, size=50)
    k_rm = bump(t, WT(2, 15) - 0.1, WT(2, 15) + 0.2, e2 + 0.2, e2 + 0.5)
    pill(p, 220, 1090, "RAMPS", k_rm, bg=YEL, size=44)
    k_sw = bump(t, WT(2, 17) - 0.1, WT(2, 17) + 0.2, e2 + 0.2, e2 + 0.5)
    if k_sw > 0:
        for j in range(3):
            x0 = C1(-5.0 + j * 1.0, 0)[0]
            u = (t * 1.2 + j * 0.2) % 1.0
            p.arrow((x0 + 4, C1(0, -HT - 0.55)[1] + 0), (x0 + 4 + 80 * k_sw, C1(0, -HT - 0.55)[1] + 32 * k_sw), YEL, width=7, head=20)
        pill(p, 220, 600, "ALL THE SAME WAY", k_sw, bg=WHITE, size=30)
    # pulling in
    k_in = bump(t, a3 - 0.1, a3 + 0.2, e3, e3 + 0.25)
    if k_in > 0:
        u = (t * 1.4) % 1.0
        x0 = 930 + 10 * u
        p.arrow((x0 - 60, 1100), (x0 + 30 * k_in, 1100), GREEN, width=12, head=30)
        pill(p, 820, 1100, "PULL IN", k_in, bg=GREEN, size=34)
    pill(p, bx + 150, by - 230, "UP...", bump(t, WT(3, 9) - 0.1, WT(3, 9) + 0.2, WT(3, 13) - 0.15, WT(3, 13)), bg=WHITE, size=40)
    t_d = WT(3, 13)
    pill(p, bx + 150, by - 230, "DROPS!", bump(t, t_d, t_d + 0.2, t_d + 0.9, t_d + 1.1), bg=YEL, size=44)
    # pulling back
    k_bk = bump(t, a4 - 0.1, a4 + 0.2, WT(4, 13), WT(4, 13) + 0.25)
    if k_bk > 0:
        u = (t * 2.2) % 1.0
        x0 = 330 - 14 * u
        p.arrow((x0 + 60, 1100), (x0 - 60 * k_bk, 1100), RED, width=12, head=30)
        pill(p, 460, 1100, "PULL BACK", k_bk, bg=RED, fg=WHITE, size=34)
    t_c = WT(4, 6)
    kc = bump(t, t_c - 0.02, t_c + 0.08, WT(4, 13) - 0.2, WT(4, 13))
    if kc > 0:
        for j in range(7):
            ang = math.radians(-150 + j * 25)
            r0, r1 = 16, 16 + 34 * eo(prog(t, t_c, t_c + 0.2))
            p.line([(bx + 8 + r0 * math.cos(ang), by - 20 + r0 * math.sin(ang)), (bx + 8 + r1 * math.cos(ang), by - 20 + r1 * math.sin(ang))], ORANGE, 5)
        pill(p, bx + 160, by - 230, "CAUGHT!", kc, bg=YEL, size=44)
    pill(p, bx + 160, by - 330, "STEEP SIDE", bump(t, WT(4, 8), WT(4, 8) + 0.25, WT(4, 13) - 0.2, WT(4, 13)), bg=WHITE, size=36)
    # only tighter
    k_lp = bump(t, WT(4, 13) - 0.1, WT(4, 13) + 0.25, e4 + 0.3, e4 + 0.6)
    if k_lp > 0:
        tight = eio(prog(t, WT(4, 16), e4))
        with p.flat():
            p.rr([110, 470, 330, 730], 30, fill=(24, 36, 58), outline=SLATE_L, width=3)
        mini_loop(p, 220, 585, 0.42, tight, t, k_lp)
        pill(p, 220, 760, "ONLY TIGHTER", prog(t, WT(4, 17), WT(4, 17) + 0.25) * (1 - prog(t, e4 + 0.3, e4 + 0.6)), bg=GREEN, size=34)
    early_asks(p, t)

# ---------------- scene 2: lift the pawl -> nothing holds it; releasable tab ----------------
def s2_marks():
    m = s1_marks()
    return m["s_blk"]

def s2_state(t):
    """(s, needle, lift, tab, tab_press)."""
    a5, e5 = V.L(5)
    sb = s2_marks()
    n_in = (a5 - 0.25, WT(5, 2) + 0.05)
    n_out = (WT(5, 8) - 0.1, WT(5, 8) + 0.35)
    kin = prog(t, *n_in) * (1 - prog(t, *n_out))
    kpry = bump(t, WT(5, 2), WT(5, 3) + 0.1, n_out[0], n_out[1])
    nd = nd_from(kin, kpry) if kin > 0 else None
    s = sb
    fr = (WT(5, 3) + 0.1, WT(5, 8) - 0.15)
    if fr[0] < t < fr[1]:
        u = prog(t, *fr)
        s = sb + 1.1 * math.sin(2 * math.pi * 1.5 * u) * math.sin(math.pi * u) ** 0.5
    tab = prog(t, WT(5, 8), WT(5, 8) + 0.45)
    tp = prog(t, WT(5, 12) - 0.05, WT(5, 13) + 0.15)
    po = (WT(5, 14) - 0.05, e5 + 0.4)
    if t > po[0]:
        s = sb - 6.5 * eio(prog(t, *po))
    return s, nd, tp, tab

@V.scene(5)
def release(p, t, L):
    a5, e5 = L(5)
    s, nd, tp, tab = s2_state(t)
    with p.flat():
        p.rr(BOX1, 48, fill=PANEL, outline=SLATE_L, width=4)
    x_lo, x_hi = C1.inv_x(BOX1[0]), C1.inv_x(BOX1[2])
    gp = bump(t, a5 - 0.1, a5 + 0.2, WT(5, 3), WT(5, 3) + 0.3)
    out = {}
    def draw(q):
        out["B"] = draw_cut(q, C1, s, x_lo, x_hi, nd=nd, lift=tp, tab=tab, glow_pawl=gp, labels=1.0)
    clipped(p, [("rr", BOX1, 48)], draw)
    bx, by = out["B"]
    pill(p, 300, 560, "LIFT", bump(t, a5, a5 + 0.25, WT(5, 4) - 0.1, WT(5, 4) + 0.1), bg=YEL, size=46)
    k_fr = bump(t, WT(5, 4) - 0.1, WT(5, 4) + 0.2, WT(5, 8) - 0.2, WT(5, 8))
    if k_fr > 0:
        pill(p, 300, 560, "NOTHING HOLDS IT", k_fr, bg=GREEN, size=36)
        yy = 1100
        p.arrow((540, yy), (540 - 120 * k_fr, yy), GREEN, width=12, head=30)
        p.arrow((560, yy), (560 + 120 * k_fr, yy), GREEN, width=12, head=30)
    pill(p, 300, 560, "RELEASABLE TIE", bump(t, WT(5, 8), WT(5, 8) + 0.25, WT(5, 12) - 0.2, WT(5, 12)), bg=YEL, size=36)
    # the tab end, and a press arrow onto it
    th = pawl_theta(s, nd, tp)
    c, s_ = math.cos(th), math.sin(th)
    ex, ey = C1(HINGE[0] - 2.5 * c, HINGE[1] - 2.5 * s_)
    k_tab = bump(t, WT(5, 12) - 0.15, WT(5, 12) + 0.1, e5 + 0.2, e5 + 0.5)
    if k_tab > 0:
        ring(p, ex, ey, 52, k_tab, t)
        pill(p, ex + 10, ey - 140, "TAB", k_tab, bg=YEL, size=44)
        kpr = prog(t, WT(5, 12) - 0.05, WT(5, 13) + 0.15)
        p.arrow((ex, ey - 100 + 20 * kpr), (ex, ey - 50 + 20 * kpr), YEL, width=12, head=30)
    k_po = prog(t, WT(5, 14), WT(5, 14) + 0.25)
    if k_po > 0:
        pill(p, 540, 1100, "PULLS FREE", k_po, bg=GREEN, size=40)

# ---------------- scene 3: 1958; aircraft wiring tied with waxed cord; hamburger hands ----------------
BOARD = [90, 720, 990, 1060]
KNOTS = [200, 380, 560, 740, 900]
WIRE_YS = [850, 868, 886, 904, 922]

def knot(p, x, cy, k, t, tight=1.0):
    if k <= 0: return
    s_ = eback(clamp(k))
    h = (60 + 40 * (1 - tight)) * s_
    p.ell([x - 14 * s_, cy - h, x + 14 * s_, cy + h], outline=WAX_D, width=11 * s_)
    p.ell([x - 14 * s_, cy - h, x + 14 * s_, cy + h], outline=WAX, width=7 * s_)
    p.circle(x, cy - h, 11 * s_, fill=WAX, outline=WAX_D, width=3)
    p.line([(x, cy - h), (x - 20 * s_, cy - h - 34 * s_)], WAX, 6 * s_)
    p.line([(x, cy - h), (x + 22 * s_, cy - h - 30 * s_)], WAX, 6 * s_)

def burger(p, cx, cy, sc, k):
    if k <= 0: return
    sc *= eback(clamp(k))
    p.rr([cx - 90 * sc, cy + 20 * sc, cx + 90 * sc, cy + 56 * sc], 18 * sc, fill=(222, 160, 84))
    p.rr([cx - 96 * sc, cy - 4 * sc, cx + 96 * sc, cy + 26 * sc], 14 * sc, fill=(110, 62, 40))
    pts = [(cx - 100 * sc + j * 20 * sc, cy - 8 * sc + (8 * sc if j % 2 else 0)) for j in range(11)]
    p.line(pts, GREEN, 12 * sc)
    p.ell([cx - 92 * sc, cy - 80 * sc, cx + 92 * sc, cy + 6 * sc], fill=(232, 170, 90))
    for j in range(5):
        p.ell([cx - 50 * sc + j * 24 * sc - 4 * sc, cy - 52 * sc + (j % 2) * 10 * sc, cx - 50 * sc + j * 24 * sc + 4 * sc, cy - 46 * sc + (j % 2) * 10 * sc], fill=(250, 236, 200))

@V.scene(6, 7)
def history(p, t, L):
    a6, e6 = L(6); a7, e7 = L(7)
    out = eio(prog(t, a7 - 0.3, a7 + 0.25))           # board scene slides away
    dx = -1150 * out
    if out < 1:
        pill(p, 540 + dx, 470, "MAURUS LOGAN", prog(t, a6 - 0.1, a6 + 0.2), bg=WHITE, size=42)
        label(p, 540 + dx, 525, "THOMAS & BETTS", 26, mix(PANEL, MUTED, prog(t, a6 + 0.2, a6 + 0.5)))
        if t > WT(6, 4) - 0.1:
            big_number(p, t, WT(6, 4) - 0.1, 1958, cx=540 + dx, cy=630, size=150, start=2026, dur=0.7)
        kb = prog(t, WT(6, 7) - 0.2, WT(6, 8) + 0.1)
        if kb > 0:
            bx0 = BOARD[0] + dx
            wipe = BOARD[0] + (BOARD[2] - BOARD[0]) * eo(kb)
            with p.flat():
                p.rr([bx0, BOARD[1], wipe + dx, BOARD[3]], 16, fill=WOOD, outline=WOOD_D, width=4)
            for gy in (760, 800, 990, 1030):
                p.line([(bx0 + 20, gy), (wipe + dx - 20, gy + 6)], WOOD_G, 3)
            for px_ in range(130, 980, 95):
                if px_ < wipe:
                    p.circle(px_ + dx, 790, 7, fill=WOOD_D); p.circle(px_ + dx, 985, 7, fill=WOOD_D)
            kw = prog(t, WT(6, 10) - 0.2, WT(6, 12))
            if kw > 0:
                xe = 60 + 940 * eo(kw)
                for j, (wy, col) in enumerate(zip(WIRE_YS, [RED, BLUE, GREEN, ORANGE, WHITE])):
                    p.line([(60 + dx, wy), (xe + dx, wy)], col, 10)
                if kw > 0.6:
                    p.line([(640 + dx, 886), (700 + dx, 960), (760 + dx, 980)], BLUE, 10)
            for j, kx in enumerate(KNOTS):
                kk = prog(t, WT(6, 12) + 0.18 * j, WT(6, 12) + 0.18 * j + 0.3)
                knot(p, kx + dx, 886, kk, t, tight=prog(t, WT(6, 12) + 0.18 * j + 0.2, WT(6, 12) + 0.18 * j + 0.5))
        pill(p, 300 + dx, 760, "AT BOEING", bump(t, WT(6, 8) - 0.1, WT(6, 8) + 0.2, e6, e6 + 0.3), bg=YEL, size=36)
        pill(p, 760 + dx, 760, "AIRCRAFT WIRING", bump(t, WT(6, 11) - 0.1, WT(6, 11) + 0.2, e6, e6 + 0.3), bg=WHITE, size=32)
        kwx = bump(t, WT(6, 14) - 0.1, WT(6, 14) + 0.2, a7 - 0.3, a7)
        if kwx > 0:
            pill(p, 540 + dx, 1030, "WAXED CORD", kwx, bg=YEL, size=40)
            for kx in KNOTS[1:4]:
                p.line([(540 + dx, 1000), (kx + dx, 960)], YEL, 4 * kwx)
    # the finger (a raised index finger on a fist)
    kf = eio(prog(t, a7 - 0.1, a7 + 0.35))
    if kf > 0:
        fx = 1100 * (1 - kf)
        X = lambda x: x + fx
        p.rr([X(452), 520, X(628), 1010], 88, fill=SKIN, outline=SKIN_D, width=4)
        p.rr([X(480), 540, X(600), 640], 40, fill=SKIN_L, outline=SKIN_D, width=3)
        for cy_ in (705, 880):
            p.arc([X(500), cy_ - 14, X(580), cy_ + 14], 20, 160, SKIN_D, 4)
        p.rr([X(320), 945, X(760), 1135], 70, fill=SKIN, outline=SKIN_D, width=4)
        for kx in (380, 690):
            p.arc([X(kx - 46), 952, X(kx + 46), 1010], 190, 350, SKIN_D, 4)
        p.rr([X(350), 1040, X(650), 1100], 30, fill=SKIN_L, outline=SKIN_D, width=3)
        # cord wrapped round and pulled tight
        kt = eio(prog(t, WT(7, 2), WT(7, 4) + 0.2))
        bite = 9 * kt
        y_c = 790
        p.line([(X(452 + bite), y_c - 16), (X(628 - bite), y_c + 16)], WAX_D, 26)
        p.line([(X(452 + bite), y_c - 16), (X(628 - bite), y_c + 16)], WAX, 18)
        lift = 70 + 60 * kt
        p.line([(X(456 + bite), y_c - 14), (X(270), y_c - lift)], WAX, 12)
        p.line([(X(624 - bite), y_c + 14), (X(810), y_c - lift + 30)], WAX, 12)
        kpl = bump(t, WT(7, 2) - 0.1, WT(7, 2) + 0.2, WT(7, 7), WT(7, 7) + 0.3)
        if kpl > 0:
            p.arrow((X(280), y_c - lift + 4), (X(280 - 70 * kpl), y_c - lift - 26 * kpl), YEL, width=10, head=26)
            p.arrow((X(800), y_c - lift + 34), (X(800 + 70 * kpl), y_c - lift + 8 - 26 * kpl), YEL, width=10, head=26)
            pill(p, 540, 450, "PULLED TIGHT", kpl, bg=YEL, size=38)
        kc = prog(t, WT(7, 8) - 0.05, WT(7, 8) + 0.25)
        if kc > 0:
            for j, (ax, ay) in enumerate([(486, 748), (596, 742), (482, 840), (600, 846)]):
                L_ = 34 * eo(clamp(kc * 1.3 - j * 0.1))
                p.line([(X(ax) - L_ / 2, ay - L_ / 4), (X(ax) + L_ / 2, ay + L_ / 4)], RED, 6)
            pill(p, 250, 900, "CUTS", kc * (1 - prog(t, e7 + 0.1, e7 + 0.3)), bg=RED, fg=WHITE, size=42)
        kl = prog(t, WT(7, 11) - 0.1, WT(7, 11) + 0.25)
        if kl > 0:
            for j, (ax, ay, rw) in enumerate([(540, 930, 40), (498, 680, 30), (586, 662, 26)]):
                r_ = rw * eback(clamp(kl * 1.2 - j * 0.1))
                p.ell([X(ax) - r_, ay - r_ * 0.6, X(ax) + r_, ay + r_ * 0.6], fill=(222, 196, 120), outline=(176, 146, 80), width=3)
            pill(p, 840, 900, "CALLUSES", kl * (1 - prog(t, e7 + 0.1, e7 + 0.3)), bg=WHITE, size=40)
        kh = prog(t, WT(7, 12) - 0.05, WT(7, 12) + 0.3)
        if kh > 0:
            burger(p, 830, 620, 0.9, kh)
            pill(p, 540, 450, "\u201cHAMBURGER HANDS\u201d", kh, bg=YEL, size=40)

# ---------------- scene 4: stainless steel tooth; 30 billion; Hall of Fame ----------------
BOX4 = [80, 440, 1000, 1010]
C4 = Cam(650, 815, 0, 0, 86)
TIES = [(160 + (j % 7) * 112 + ((j // 7) % 2) * 50 + (j * 29) % 17, 1112 - (j // 7) * 46 - (j * 13) % 9, (j * 37) % 70 - 35, 0.07 * j) for j in range(21)]

def s4(t):
    a8, e8 = V.L(8)
    return s_init() + 1.5 * max(0.0, t - (a8 - 0.2))

def tie_icon(p, x, y, ang, sc=1.0):
    """A small closed cable tie loop with its head and a short tail."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def R_(dx, dy): return (x + dx * ca - dy * sa, y + dx * sa + dy * ca)
    r = 30 * sc
    p.circle(x, y, r, outline=NYLON_D, width=12 * sc)
    p.circle(x, y, r, outline=NYLON, width=8 * sc)
    tail = [R_(8, r - 5), R_(48, r - 5), R_(48, r + 5), R_(8, r + 5)]
    p.poly(tail, NYLON); p.line(tail + [tail[0]], NYLON_D, 2)
    head = [R_(-12, r - 10), R_(12, r - 10), R_(12, r + 12), R_(-12, r + 12)]
    p.poly(head, NYLON); p.line(head + [head[0]], NYLON_D, 3)

@V.scene(8, 9)
def legacy(p, t, L):
    a8, e8 = L(8); a9, e9 = L(9)
    gone = eio(prog(t, a9 - 0.3, a9 + 0.2))
    if gone < 1:
        dy = -1200 * gone
        box = [BOX4[0], BOX4[1] + dy, BOX4[2], BOX4[3] + dy]
        C = Cam(C4.cx, C4.cy + dy, 0, 0, C4.s)
        with p.flat():
            p.rr(box, 44, fill=PANEL, outline=SLATE_L, width=4)
        stl = prog(t, WT(8, 5) - 0.1, WT(8, 7) + 0.2)
        x_lo, x_hi = C.inv_x(box[0]), C.inv_x(box[2])
        s = s4(t)
        out = {}
        def draw(q):
            out["B"] = draw_cut(q, C, s, x_lo, x_hi, steel=stl, glow_pawl=bump(t, WT(8, 5), WT(8, 6), WT(8, 9), WT(8, 9) + 0.3), labels=1.0)
        clipped(p, [("rr", box, 44)], draw)
        ks = bump(t, WT(8, 5) - 0.1, WT(8, 5) + 0.2, e8 + 0.1, e8 + 0.3)
        if ks > 0:
            px_, py_ = C(-0.9, -1.3)
            p.line([(300, 560 + dy), (px_, py_)], YEL, 5 * ks)
            pill(p, 300, 540 + dy, "STAINLESS STEEL", ks, bg=WHITE, size=38)
        kst = prog(t, WT(8, 10) - 0.05, WT(8, 10) + 0.25)
        pill(p, 500, 1075 + dy, "SOME STILL DO", kst, bg=GREEN, size=40)
        tick(p, 735, 1075 + dy, 30, kst)
    # 30 billion
    if t > a9 - 0.2:
        kn = prog(t, a9 - 0.2, a9 + 0.1)
        big_number(p, t, WT(9, 1) - 0.15, 30_000_000_000, cx=540, cy=520, size=104, start=0, dur=1.0, fmt="{:,}+")
        pill(p, 540, 625, "TY-RAP TIES MADE", prog(t, WT(9, 3) - 0.1, WT(9, 3) + 0.2), bg=WHITE, size=34)
        for (x, yl, ang, dly) in TIES:
            t0 = WT(9, 1) + dly
            if t < t0: continue
            u = prog(t, t0, t0 + 0.55)
            y = lerp(700, yl, u * u)
            a = ang * u + 200 * (1 - u)
            tie_icon(p, x, y, a)
        km = prog(t, WT(9, 9) - 0.1, WT(9, 9) + 0.3)
        if km > 0:
            sc = eback(clamp(km))
            mx, my = 540, 830
            for sgn in (-1, 1):
                rib = [(mx + sgn * 20 * sc, my - 150 * sc), (mx + sgn * 80 * sc, my - 150 * sc), (mx + sgn * 60 * sc, my - 60 * sc), (mx + sgn * 10 * sc, my - 60 * sc)]
                p.poly(rib, BLUE if sgn < 0 else RED)
            p.circle(mx, my, 118 * sc, fill=GOLD_D)
            p.circle(mx, my, 104 * sc, fill=GOLD)
            sparkle(p, mx, my - 18 * sc, 46 * sc, fill=WHITE)
            p.text((mx, my + 56 * sc), "2026", f2("anton", max(8, int(40 * sc))), INK)
            for j in range(5):
                ang = t * 1.5 + j * 1.256
                sparkle(p, mx + 160 * math.cos(ang) * sc, my + 130 * math.sin(ang) * sc, (12 + 6 * pulse(t + j, 0.8)) * sc, fill=YEL)
            pill(p, 540, 985, "INVENTORS HALL OF FAME", prog(t, WT(9, 16) - 0.1, WT(9, 16) + 0.2), bg=YEL, size=34)

# ---------------- scene 5: comment ask + follow ----------------
CARD_L, CARD_R = [110, 470, 510, 930], [570, 470, 970, 930]

@V.scene(10, 11)
def outro(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    gone = eio(prog(t, a11 - 0.25, a11 + 0.15))
    if gone < 1:
        dy = -1300 * gone
        kl = prog(t, WT(10, 2) - 0.15, WT(10, 2) + 0.15)
        kr = prog(t, WT(10, 10) - 0.15, WT(10, 10) + 0.15)
        for box, k in ((CARD_L, kl), (CARD_R, kr)):
            if k <= 0: continue
            sc = eback(clamp(k))
            cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2 + dy
            w, h = (box[2] - box[0]) * sc, (box[3] - box[1]) * sc
            with p.flat():
                p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 36 * sc, fill=(24, 36, 58), outline=SLATE_L, width=4)
        if kl > 0:
            opn = 0.08 + 0.3 * abs(math.sin((t - WT(10, 2)) * 5))
            scissors(p, 330, 690 + dy, 0.95, opn, rot=-0.5, k=kl)
            pill(p, 310, 870 + dy, "CUT IT", kl, bg=WHITE, size=38)
        if kr > 0:
            wig = 6 * math.sin(t * 5)
            needle_icon(p, 650, 790 + dy + wig, 890, 590 + dy - wig, 10, k=kr)
            pill(p, 770, 870 + dy, "NEEDLE TRICK", kr, bg=YEL, size=36)
        for j, (x, y) in enumerate([(310, 520), (770, 520)]):
            k = prog(t, WT(10, 11) + 0.12 * j, WT(10, 11) + 0.12 * j + 0.3)
            pill(p, x, y + dy + 8 * math.sin(t * 4 + j), "?", k, bg=YEL, size=60)
        kc = prog(t, WT(10, 12) - 0.1, WT(10, 12) + 0.2)
        comment_bubble(p, 860, 1050 + dy, kc, t, sc0=0.5)
        pill(p, 460, 1060 + dy, "TELL ME IN THE COMMENTS", kc, bg=WHITE, size=38)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    if fk > 0:
        pill(p, 575, 560, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 560, fk, t, a11 + 0.05)
        p.text((540, 720), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 850), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        tight = eio(prog(t, a11 + 0.5, a11 + 1.2))
        mini_loop(p, 540, 990, 0.36, tight, t, fk)
        tick(p, 690, 1060, 28, prog(t, a11 + 1.25, a11 + 1.5))

# ---------------- sounds ----------------
def snap_times(t0, t1, s_fn, nd_fn=None):
    out, tt = [], t0
    prev = math.floor(a_tip(s_fn(tt), nd_fn(tt) if nd_fn else None) / PIT)
    while tt < t1:
        tt += 1 / 120
        cur = math.floor(a_tip(s_fn(tt), nd_fn(tt) if nd_fn else None) / PIT)
        if cur < prev: out.append(tt)
        prev = cur
    return out

@V.sounds
def cues(L):
    rew = REW0()
    out = [(0.1, "whoosh"), (0.12, "pop"), (0.12, "snip"), (0.45, "snip"), (0.85, "thud"), (N_IN0[0], "tick"), (PRY0[0], "tick"),
           (PULL0[0], "zip"), (PULL0[0] + 0.45, "zip"), (T_UNDONE, "ding"), (1.15, "pop"), (rew[0], "whoosh"),
           (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(WT(1, 2), "pop"), (WT(1, 3), "tick"), (WT(1, 6), "pop"), (WT(1, 10), "tick"), (WT(1, 14), "zip"), (WT(1, 14) + 0.5, "zip"),
            (WT(1, 14) + 1.0, "zip")]
    a2, e2 = L(2); a3, e3 = L(3); a4, e4 = L(4)
    out += [(WT(2, 5), "pop"), (WT(2, 15), "pop"), (WT(2, 17), "pop"), (a3, "pop"), (WT(3, 9), "pop")]
    out += [(tc, "click") for tc in snap_times(a3 - 0.1, e3 + 0.1, lambda tt: s1_state(tt))]
    out += [(a4, "pop"), (WT(4, 6), "thud"), (WT(4, 6) + 0.02, "click"), (WT(4, 8), "pop")] + [(t0 + 0.05, "thud") for t0 in TUGS1()]
    out += [(WT(4, 13), "pop"), (WT(4, 17), "ding")]
    a5, e5 = L(5)
    out += [(a5 - 0.2, "tick"), (WT(5, 2), "tick"), (WT(5, 4), "pop"), (WT(5, 4) + 0.2, "zip"), (WT(5, 8), "pop"), (WT(5, 12), "tick"),
            (WT(5, 13), "click"), (WT(5, 14), "zip"), (WT(5, 14) + 0.5, "zip")]
    a6, e6 = L(6); a7, e7 = L(7)
    out += [(a6, "pop"), (WT(6, 4), "whoosh"), (WT(6, 8), "pop"), (WT(6, 11), "pop")]
    out += [(WT(6, 12) + 0.18 * j + 0.3, "tick") for j in range(len(KNOTS))] + [(WT(6, 14), "pop")]
    out += [(a7, "whoosh"), (WT(7, 2), "pop"), (WT(7, 8), "snip"), (WT(7, 11), "pop"), (WT(7, 12), "boing")]
    a8, e8 = L(8); a9, e9 = L(9)
    out += [(WT(8, 5), "pop"), (WT(8, 7), "ding"), (WT(8, 10), "pop")]
    out += [(tc, "click") for tc in snap_times(a8 - 0.2, a9 - 0.3, s4)]
    out += [(WT(9, 1), "whoosh"), (WT(9, 3), "pop"), (WT(9, 9), "ding"), (WT(9, 16), "pop")]
    out += [(WT(9, 1) + d + 0.55, "tick") for (_, _, _, d) in TIES[::4]]
    a10, e10 = L(10); a11, e11 = L(11)
    out += [(WT(10, 2), "pop"), (WT(10, 2) + 0.1, "snip"), (WT(10, 10), "pop"), (WT(10, 11), "pop"), (WT(10, 12), "pop"),
            (a11 + 0.05, "pop"), (a11 + 0.6, "zip"), (a11 + 1.25, "ding")]
    return out


if __name__ == "__main__":
    V.main()
