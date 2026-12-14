"""Episode 38 (long): Why does a spirit level's bubble run uphill? Posts 07:00 on 15 Dec 2026.
    python3 -I videos/2026-12-15-spirit-level/make.py tts | stills ... | render videos/2026-12-15-spirit-level.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "spirit-level", episode=38, title="Why does a level's *bubble* run *uphill*?",
    lines=[
        "Tilt a spirit level, and its bubble runs uphill.",
        "That's because the little tube inside is secretly bent, into a very gentle arch, and the bubble always floats to the top of it.",
        "Lay the level flat, and the top of that arch sits dead centre, right between the two lines.",
        "Lift one end, and the top of the arch shifts towards the raised end. The bubble chases it.",
        "A marble would do the opposite and roll downhill. The bubble goes up because it's lighter than the liquid around it.",
        "On a standard level, that arch is a slice of a circle about twenty centimetres in radius. Make the curve flatter, and the bubble reacts to even tinier tilts.",
        "The liquid gives it its name. It's a spirit, like alcohol, not water, so it won't freeze and crack the tube on a frosty building site.",
        "French scientist Melkeezaydek Tayvnoh was writing about his bubble level in sixteen sixty-one.",
        "Here's the spin test. Read your level, then turn it end to end on the same spot. If the bubble sits in the same place, your level's true.",
        "Try it on yours. Did it pass? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Tilt a spirit level, and its bubble runs *uphill*.",
        "That's because the little tube inside is secretly *bent*, into a very gentle *arch*, and the bubble always floats to the *top* of it.",
        "Lay the level flat, and the top of that arch sits dead *centre*, right between the two *lines*.",
        "Lift one end, and the top of the arch *shifts* towards the raised end. The bubble *chases* it.",
        "A *marble* would do the opposite and roll *downhill*. The bubble goes up because it's *lighter* than the liquid around it.",
        "On a standard level, that arch is a slice of a *circle* about *20 cm* in radius. Make the curve *flatter*, and the bubble reacts to even *tinier* tilts.",
        "The liquid gives it its *name*. It's a *spirit*, like alcohol, not water, so it won't *freeze* and *crack* the tube on a frosty building site.",
        "French scientist Melchisédech *Thévenot* was writing about his bubble level in *1661*.",
        "Here's the *spin test*. Read your level, then turn it *end to end* on the same spot. If the bubble sits in the *same place*, your level's *true*.",
        "Try it on yours. Did it *pass*? Tell me in the *comments*.",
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
    rng = np.random.default_rng(38)
    if kind == "bloop":                     # bubble sliding along the vial
        n = int(0.22 * sr); tt = np.arange(n) / sr
        f = 380 + 520 * (tt / tt[-1]) ** 1.5
        return 0.45 * np.sin(2 * np.pi * np.cumsum(f) / sr) * _env2(n, sr, 0.01, 0.08)
    if kind == "crack":                     # ice cracking the glass
        n = int(0.35 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(8) / 8, "same")
        clicks = np.zeros(n)
        for c in (0.0, 0.03, 0.07, 0.12):
            i = int(c * sr); clicks[i:i + 300] += np.exp(-np.arange(min(300, n - i)) / 40)
        return 0.7 * hi * (np.exp(-tt / 0.05) + 0.6 * clicks)
    if kind == "scratch":                   # quill on paper
        n = int(0.9 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        band = np.convolve(noise, np.ones(3) / 3, "same") - np.convolve(noise, np.ones(25) / 25, "same")
        am = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 7 * tt))
        return 0.25 * band * am * _env2(n, sr, 0.05, 0.15)
    if kind == "pour":                      # liquid pouring
        n = int(1.1 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        lo = np.convolve(noise, np.ones(18) / 18, "same")
        gl = np.sin(2 * np.pi * np.cumsum(500 + 200 * np.sin(2 * np.pi * 9 * tt)) / sr) * 0.15
        return 0.5 * (lo + gl) * _env2(n, sr, 0.1, 0.3)
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
BODY, BODY_D, BODY_L = (54, 124, 214), (34, 86, 160), (130, 186, 246)
CAP = (38, 42, 50)
WINDOW = (22, 30, 46)
LIQ, LIQ_D = (190, 228, 64), (132, 176, 38)
BUB = (246, 255, 222)
GLASS = (176, 204, 230)
EMPTY = (30, 42, 62)
WOOD, WOOD_D, WOOD_L = (196, 140, 84), (150, 100, 56), (226, 178, 120)
WATER = (84, 156, 240)
ICEC = (222, 240, 255)
PAPER, PAPER_D = (240, 226, 190), (206, 186, 142)
INKB = (64, 46, 34)
MARB, MARB_L = (120, 96, 230), (190, 176, 255)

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

# ---------------- geometry ----------------
def tf(pts, cx, cy, ang, sx=1.0):
    """Local points -> screen: scale x by sx, rotate by ang (radians; negative = right end up), move to (cx, cy)."""
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + x * sx * c - y * s, cy + x * sx * s + y * c) for x, y in pts]

def rr_pts(cx0, cy0, w, h, r, n=6):
    r = max(0.5, min(r, w / 2, h / 2))
    out = []
    for x, y, a0, a1 in ((cx0 + w / 2 - r, cy0 - h / 2 + r, -90, 0), (cx0 + w / 2 - r, cy0 + h / 2 - r, 0, 90),
                         (cx0 - w / 2 + r, cy0 + h / 2 - r, 90, 180), (cx0 - w / 2 + r, cy0 - h / 2 + r, 180, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            out.append((x + r * math.cos(a), y + r * math.sin(a)))
    return out

def dashed(p, a, b, col, w=4, dash=18, gap=14):
    L_ = math.dist(a, b)
    if L_ < 1: return
    ux, uy = (b[0] - a[0]) / L_, (b[1] - a[1]) / L_
    d = 0.0
    while d < L_:
        e = min(L_, d + dash)
        p.line([(a[0] + ux * d, a[1] + uy * d), (a[0] + ux * e, a[1] + uy * e)], col, w)
        d += dash + gap

def tri_down(p, x, y, s, col):
    p.poly([(x - s, y - s * 1.2), (x + s, y - s * 1.2), (x, y)], col)

# ---------------- the spirit level (front view) ----------------
def level(p, cx, cy, ang, b=0.0, k=1.0, sx=1.0, bubble=True, letters=False, plank=False):
    """Level bar centred at (cx, cy). b = bubble offset in px along the bar (screen-right positive)."""
    Lh, Hh = 430 * k, 52 * k
    T = lambda pts: tf(pts, cx, cy, ang, sx)
    if plank:
        p.poly(T([(-460 * k, Hh), (460 * k, Hh), (460 * k, Hh + 40 * k), (-460 * k, Hh + 40 * k)]), WOOD)
        p.poly(T([(-460 * k, Hh), (460 * k, Hh), (460 * k, Hh + 7 * k), (-460 * k, Hh + 7 * k)]), WOOD_L)
        for gy, x0, x1 in ((Hh + 20 * k, -420, -60), (Hh + 28 * k, 40, 400)):
            p.line(T([(x0 * k, gy), (x1 * k, gy)]), WOOD_D, max(2, 3 * k))
    p.poly(T(rr_pts(0, 0, 2 * Lh, 2 * Hh, 12 * k)), BODY)
    p.poly(T([(-Lh + 36 * k, -Hh + 4 * k), (Lh - 36 * k, -Hh + 4 * k), (Lh - 36 * k, -Hh + 14 * k), (-Lh + 36 * k, -Hh + 14 * k)]), BODY_L)
    p.poly(T([(-Lh + 36 * k, Hh - 14 * k), (Lh - 36 * k, Hh - 14 * k), (Lh - 36 * k, Hh - 3 * k), (-Lh + 36 * k, Hh - 3 * k)]), BODY_D)
    for s in (-1, 1):
        p.poly(T(rr_pts(s * (Lh - 24 * k), 0, 54 * k, 2 * Hh + 14 * k, 12 * k)), CAP)
        x0 = s * (Lh - 140 * k)
        p.poly(T(rr_pts(x0, 0, 58 * k, 80 * k, 14 * k)), WINDOW)
        p.poly(T(rr_pts(x0, 0, 30 * k, 62 * k, 15 * k)), LIQ)
        p.poly(T(rr_pts(x0, -17 * k, 22 * k, 22 * k, 11 * k)), BUB)
    p.poly(T(rr_pts(0, 0, 300 * k, 68 * k, 18 * k)), WINDOW)
    p.poly(T(rr_pts(0, 0, 274 * k, 44 * k, 22 * k)), LIQ)
    p.poly(T(rr_pts(0, 15 * k, 262 * k, 10 * k, 5 * k)), LIQ_D)
    if bubble:
        bl = b * (1 if sx >= 0 else -1) / max(abs(sx), 0.05) * abs(sx)
        p.poly(T(rr_pts(bl, -6 * k, 94 * k, 36 * k, 18 * k)), (96, 132, 30))
        p.poly(T(rr_pts(bl, -6 * k, 86 * k, 28 * k, 14 * k)), BUB)
        p.poly(T(rr_pts(bl - 14 * k, -12 * k, 36 * k, 8 * k, 4 * k)), WHITE)
    for xx in (-52, 52):
        p.line(T([(xx * k, -22 * k), (xx * k, 22 * k)]), INK, max(2, 5 * k))
    if letters:
        for s, ch in ((-1, "A"), (1, "B")):
            x, y = T([(s * (Lh - 24 * k), 0)])[0]
            if abs(sx) > 0.25:
                p.text((x, y), ch, f2("anton", max(8, int(44 * k))), WHITE)

def bubble_world(cx, cy, ang, b, k=1.0):
    return tf([(b, -6 * k)], cx, cy, ang)[0]

# ---------------- the vial, magnified (side view of the curved tube) ----------------
def arc_pt(R, beta, d):
    return ((R + d) * math.sin(beta), R - (R + d) * math.cos(beta))

def arc_world(mx, my, R, ang, beta, d=0.0):
    return tf([arc_pt(R, beta, d)], mx, my, ang)[0]

def arc_vial(p, mx, my, R, half, ang=0.0, h=110, beta_b=None, bub_len=150, liq=LIQ, liq_d=LIQ_D, empty=False,
             marble=None, mr=40, lines=True, line_glow=0.0, glass=GLASS, ice=0.0):
    phi = half / R
    n = 56
    T = lambda pts: tf(pts, mx, my, ang)
    def band(d0, d1, b0=-phi, b1=phi):
        top = [arc_pt(R, b0 + (b1 - b0) * i / n, d1) for i in range(n + 1)]
        bot = [arc_pt(R, b1 - (b1 - b0) * i / n, d0) for i in range(n + 1)]
        return T(top + bot)
    g = h / 2 + 12
    fill = EMPTY if empty else liq
    with p.flat():
        for s in (-1, 1):
            ex, ey = arc_world(mx, my, R, ang, s * phi)
            p.circle(ex, ey, g, fill=glass)
        p.poly(band(-g, g), glass)
        for s in (-1, 1):
            ex, ey = arc_world(mx, my, R, ang, s * phi)
            p.circle(ex, ey, h / 2, fill=fill)
        p.poly(band(-h / 2, h / 2), fill)
        if not empty:
            p.poly(band(-h / 2, -h / 2 + 16, -phi * 0.98, phi * 0.98), liq_d)
        if ice > 0:
            # frost spreading in from both ends
            fr = phi * clamp(ice)
            p.poly(band(-h / 2, h / 2, -phi, -phi + fr), ICEC)
            p.poly(band(-h / 2, h / 2, phi - fr, phi), ICEC)
            for s in (-1, 1):
                ex, ey = arc_world(mx, my, R, ang, s * phi)
                p.circle(ex, ey, h / 2, fill=ICEC)
        p.poly(band(g - 9, g - 3, -phi * 0.8, phi * 0.8), (236, 246, 255))
    if beta_b is not None and not empty:
        hl = bub_len / 2 / R
        m = 24
        pts = [arc_pt(R, beta_b + (-1 + 2 * i / m) * hl, h / 2 - 3) for i in range(m + 1)]
        for i in range(m + 1):
            u = 1 - 2 * i / m
            th = 0.5 * h * (1 - abs(u) ** 2.5) ** 0.5
            pts.append(arc_pt(R, beta_b + u * hl, h / 2 - 3 - th))
        p.poly(T(pts), BUB)
        hx, hy = arc_world(mx, my, R, ang, beta_b - hl * 0.35, h / 2 - 14)
        p.circle(hx, hy, max(3, h * 0.06), fill=WHITE)
    if lines:
        for s in (-1, 1):
            bl = s * (bub_len / 2 + 8) / R
            col = mix(INK, YEL, line_glow)
            p.line(T([arc_pt(R, bl, -h / 2 + 6), arc_pt(R, bl, h / 2 - 1)]), col, 7 if line_glow > 0.3 else 6)
    if marble is not None:
        x, y = arc_world(mx, my, R, ang, marble, -h / 2 + mr)
        p.circle(x, y, mr, fill=MARB)
        p.arc([x - mr * 0.6, y - mr * 0.6, x + mr * 0.6, y + mr * 0.6], 200 + marble * 900, 320 + marble * 900, MARB_L, 6)
        p.circle(x - mr * 0.35, y - mr * 0.35, mr * 0.2, fill=WHITE)

# ---------------- asks (comment + follow), top slot ----------------
TOP = 372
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
QTEXT = "DOES YOUR LEVEL PASS THE SPIN TEST?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 140, TOP, kq, t, sc0=0.36)
        pill(p, 585, TOP, QTEXT, kq, bg=WHITE, size=32)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: the bubble runs uphill; the tube is bent ----------------
KB = 700        # px of bubble travel per radian of tilt on the small level
def hook_ang(tt):
    d = math.radians(8)
    v = -d * eio(prog(tt, 0.2, 0.9))
    v += 2 * d * eio(prog(tt, 1.7, 2.5))
    v -= d * eio(prog(tt, 3.0, 3.6))
    return v

@V.scene(0, 1)
def hook(p, t, L):
    a0, e0 = L(0); a1, e1 = L(1)
    tz = P(1, 0)
    shrink = eio(prog(t, tz - 0.1, tz + 0.6))
    k = lerp(1.0, 0.72, shrink) * lerp(0.85, 1.0, eback(prog(t, 0.0, 0.3)))
    lx, ly = 540, lerp(740, 1035, shrink)
    ang = hook_ang(t)
    b = clamp(-hook_ang(t - 0.12) * KB, -90, 90) + 2.5 * math.sin(t * 9) * (1 - prog(t, 0.2, 0.5))
    # zoom cone + magnified panel (behind/above the level)
    km = prog(t, tz + 0.1, tz + 0.6)
    PX0, PY0, PX1, PY1 = 90, 470, 990, 880
    if km > 0:
        kk = eback(km)
        cy_ = (PY0 + PY1) / 2
        y0, y1 = lerp(cy_, PY0, kk), lerp(cy_, PY1, kk)
        x0, x1 = lerp(540, PX0, kk), lerp(540, PX1, kk)
        with p.flat():
            p.poly([(lx - 150 * k, ly - 34 * k), (lx + 150 * k, ly - 34 * k), (x1 - 40, y1), (x0 + 40, y1)], (34, 52, 80))
        p.rr([x0, y0, x1, y1], 36, fill=(16, 26, 44), outline=(96, 120, 156), width=6, shadow=True)
    level(p, lx, ly, ang, b, k=k, plank=True)
    # "UPHILL" label riding with the bubble
    kh = bump(t, 0.55, 0.85, tz - 0.3, tz)
    if kh > 0:
        bx, by = bubble_world(lx, ly, ang, b, k)
        dirx = 1 if b >= 0 else -1
        c, s = math.cos(ang), math.sin(ang)
        a_ = (bx - dirx * 40 * c, by - dirx * 40 * s - 95)
        b_ = (bx + dirx * 200 * c, by + dirx * 200 * s - 95)
        if abs(b) > 30:
            p.arrow(a_, b_, YEL, 13, 40)
        pill(p, bx, by - 175, "UPHILL!", kh, bg=YEL, size=52)
    if km > 0:
        # the magnified tube: straight, then bent into an arch (exaggerated)
        wb = WT(1, 8)
        bend = eio(prog(t, wb - 0.15, wb + 0.55))
        R = lerp(30000, 1150, bend)
        mx, my = 540, 650
        drift = 150 * math.sin(1.1 * (t - tz) + 0.3) * (1 - eio(prog(t, P(1, 2), P(1, 2) + 0.9)))
        beta_b = drift / R
        if bend > 0.2:
            dashed(p, (150, my - 60), (930, my - 60), mix(BG2, MUTED, bend), 4)
        arc_vial(p, mx, my, R, 370 * km, 0.0, 104, beta_b=beta_b, bub_len=150, lines=bend > 0.5,
                 line_glow=bump(t, P(1, 2) + 0.6, P(1, 2) + 0.9, e1, e1 + 0.3))
        pill(p, 540, 535, "STRAIGHT?", bump(t, tz + 0.45, tz + 0.75, wb - 0.2, wb), bg=WHITE, size=40)
        pill(p, 540, 535, "SECRETLY BENT", prog(t, wb + 0.05, wb + 0.35), bg=YEL, size=44)
        if t > P(1, 1):
            p.text((900, 848), "CURVE EXAGGERATED", f2("dm", 24), MUTED, anchor="rm")
        kt = prog(t, P(1, 2) + 0.4, P(1, 2) + 0.7)
        if kt > 0:
            tx, ty = arc_world(mx, my, R, 0.0, 0.0, 52 + 16)
            tri_down(p, tx, ty + 6 * math.sin(t * 6), 18 * eback(kt), YEL)
            pill(p, 540, 805, "ALWAYS FLOATS TO THE TOP", kt, bg=YEL, size=36)
    early_asks(p, t)

# ---------------- scene 2: flat = top in the middle; lift one end and the top shifts ----------------
M2 = (540, 690)
R2, HALF2 = 1100, 350
def ang2(tt):
    return -math.radians(10) * eio(prog(tt, P(3, 0) + 0.1, P(3, 1) + 0.5))

@V.scene(2, 3)
def arch_tilt(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    ang = ang2(t)
    phi = HALF2 / R2
    hl = 75 / R2
    btop = clamp(-ang, -phi + hl + 0.01, phi - hl - 0.01)
    chase = eio(prog(t, P(3, 1) + 1.0, P(3, 2) + 0.3))    # slowed down so the gap between top and bubble is visible
    bb = clamp(math.radians(10) * chase, -phi + hl + 0.01, phi - hl - 0.01)
    # small level at the bottom doing the same thing
    sk = 0.5
    sb = clamp(math.radians(10) * chase * KB, -90, 90)
    level(p, 540, 1040, ang, sb, k=sk, plank=True)
    kl = bump(t, P(3, 0), P(3, 0) + 0.3, P(3, 2) - 0.2, P(3, 2))
    if kl > 0:
        ex, ey = tf([(240, 0)], 540, 1040, ang)[0]
        p.arrow((ex + 40, ey + 40), (ex + 40, ey - 50), YEL, 9, 26)
        pill(p, ex + 40, ey - 95, "LIFT", kl, bg=YEL, size=36)
    # ghost trail while the bubble chases
    if t > P(3, 0):
        for j in range(1, 4):
            gb = clamp(math.radians(10) * eio(prog(t - j * 0.09, P(3, 1) + 1.0, P(3, 2) + 0.3)), -phi + hl, phi - hl)
            if abs(gb - bb) > 0.004:
                gx, gy = arc_world(M2[0], M2[1], R2, ang, gb, 30)
                p.circle(gx, gy, 16 - 3 * j, fill=mix(BUB, LIQ, 0.3 + 0.2 * j))
    glow = bump(t, P(2, 2), P(2, 2) + 0.3, e2, e2 + 0.4)
    arc_vial(p, M2[0], M2[1], R2, HALF2, ang, 118, beta_b=bb, bub_len=150, line_glow=glow)
    # horizontal line touching the top of the arch
    kd = prog(t, a2 + 0.2, a2 + 0.6)
    tx, ty = arc_world(M2[0], M2[1], R2, ang, btop, 59 + 12)
    if kd > 0:
        w_ = 380 * eo(kd)
        dashed(p, (tx - w_, ty), (tx + w_, ty), MUTED, 4)
        tri_down(p, tx, ty - 8 + 5 * math.sin(t * 6), 20 * eback(kd), YEL)
    pill(p, tx, ty - 70, "TOP OF THE ARCH", bump(t, a2 + 0.4, a2 + 0.7, P(2, 1) - 0.1, P(2, 1) + 0.1), bg=WHITE, size=38)
    pill(p, tx, ty - 70, "DEAD CENTRE", bump(t, P(2, 1), P(2, 1) + 0.3, P(3, 0), P(3, 0) + 0.2), bg=YEL, size=44)
    pill(p, 540, 880, "BETWEEN THE LINES", bump(t, P(2, 2) + 0.1, P(2, 2) + 0.4, P(3, 0), P(3, 0) + 0.2), bg=WHITE, size=40)
    tick(p, 830, 880, 34, bump(t, P(2, 2) + 0.5, P(2, 2) + 0.8, P(3, 0), P(3, 0) + 0.2))
    pill(p, tx, ty - 70, "TOP SHIFTS", bump(t, P(3, 1) + 0.1, P(3, 1) + 0.4, P(3, 2) - 0.1, P(3, 2) + 0.1), bg=YEL, size=44)
    pill(p, tx, ty - 70, "THE BUBBLE CHASES IT", prog(t, P(3, 2) + 0.05, P(3, 2) + 0.35), bg=WHITE, size=40)
    early_asks(p, t)

# ---------------- scene 3: a marble rolls down, the bubble floats up ----------------
R3, HALF3 = 1600, 390
@V.scene(4)
def marble_vs_bubble(p, t, L):
    a4, e4 = L(4)
    p40, p41 = P(4, 0), P(4, 1)
    tilt = -math.radians(10) * eio(prog(t, p40 + 0.15, p40 + 0.8))
    phi = HALF3 / R3
    mr = 42
    # marble tube: alone first, then moves down when the liquid tube arrives
    mv = eio(prog(t, p41 - 0.35, p41 + 0.25))
    my_ = lerp(780, 945, mv)
    lo = -(phi - (mr + 10) / R3)
    roll = eio(prog(t, p40 + 0.45, p40 + 1.5))
    bounce = 0.012 * math.sin(14 * (t - p40 - 1.5)) * math.exp(-3 * max(0.0, t - p40 - 1.5)) * (t > p40 + 1.5)
    beta_m = lerp(0.0, lo, roll) + bounce
    arc_vial(p, 540, my_, R3, HALF3, tilt, 110, empty=True, marble=beta_m, mr=mr, lines=False)
    mxm, mym = arc_world(540, my_, R3, tilt, beta_m, -55 + mr)
    km = bump(t, p40 + 0.1, p40 + 0.4, e4, e4 + 0.3)
    if km > 0 and roll > 0.3:
        p.arrow((mxm, mym + 52), (mxm, mym + 120), ORANGE, 9, 24)
    pill(p, 540, my_ - 150 + 0 * mv, "MARBLE", bump(t, p40 - 0.2, p40 + 0.1, p40 + 1.2, p40 + 1.4), bg=WHITE, size=40)
    if t < p41 - 0.3:
        pill(p, 540, my_ + 170, "ROLLS DOWNHILL", prog(t, p40 + 1.3, p40 + 1.6), bg=ORANGE, size=40)
    else:
        pill(p, 760, 1100, "HEAVIER: ROLLS DOWN", 1.0, bg=ORANGE, size=36)
    # liquid tube with the bubble, from the second phrase
    kl = prog(t, p41 - 0.3, p41 + 0.2)
    if kl > 0:
        ly_ = lerp(380, 560, eo(kl))
        hl = 75 / R3
        up = eio(prog(t, p41 + 0.4, p41 + 1.3))
        beta_b = lerp(0.0, phi - hl - 0.02, up)
        arc_vial(p, 540, ly_, R3, HALF3, tilt, 110, beta_b=beta_b, bub_len=150, lines=False)
        # liquid pushing up on the bubble
        if up > 0.02:
            for j in range(3):
                u = ((t - p41) * 1.4 + j / 3) % 1.0
                bx, by = arc_world(540, ly_, R3, tilt, beta_b + (j - 1) * 0.02, -40 + 40 * u)
                p.arrow((bx, by + 18), (bx, by - 14), mix(WHITE, LIQ, u), 6, 16)
        pill(p, 330, 410, "LIGHTER: FLOATS UP", prog(t, p41 + 0.9, p41 + 1.2), bg=GREEN, size=36)
        pill(p, 640, 760, "BUBBLE", bump(t, p41 + 0.1, p41 + 0.4, p41 + 0.9, p41 + 1.1), bg=WHITE, size=40)

# ---------------- scene 4: a slice of a circle; flatter = more sensitive ----------------
@V.scene(5)
def circle_and_sensitivity(p, t, L):
    a5, e5 = L(5)
    p50, p51, p52 = P(5, 0), P(5, 2), P(5, 3)      # line start, 'Make the curve flatter,', 'and the bubble reacts...'
    out = eio(prog(t, p51 - 0.3, p51 + 0.2))
    if out < 1:
        dy = -900 * out
        C = (540, 780 + dy)
        Rc = 300
        k = eback(prog(t, a5 - 0.3, a5 + 0.1))
        u = eio(prog(t, p50 + 0.6, p50 + 2.2))
        phi = 100 / Rc
        # dashed circle growing from both ends of the vial round to the bottom
        if u > 0:
            n = 64
            span = (math.pi - phi) * u
            for s in (-1, 1):
                for i in range(n):
                    if i % 2: continue
                    a0 = -math.pi / 2 + s * (phi + span * i / n)
                    a1 = -math.pi / 2 + s * (phi + span * (i + 1) / n)
                    p.line([(C[0] + Rc * math.cos(a0), C[1] + Rc * math.sin(a0)), (C[0] + Rc * math.cos(a1), C[1] + Rc * math.sin(a1))], MUTED, 5)
        arc_vial(p, C[0], C[1] - Rc, Rc, 100 * k, 0.0, 50, beta_b=0.0, bub_len=56, lines=True)
        kr = prog(t, WT(5, 12) - 0.1, WT(5, 12) + 0.4)
        if kr > 0:
            p.circle(C[0], C[1], 10, fill=YEL)
            yb = lerp(C[1], C[1] - Rc + 40, eo(kr))
            p.line([(C[0], C[1]), (C[0], yb)], YEL, 6)
            pill(p, C[0], C[1] + 70, "RADIUS ≈ 20 CM", kr, bg=YEL, size=40)
        pill(p, 540, 405 + dy, "A STANDARD LEVEL'S VIAL", bump(t, a5 - 0.1, a5 + 0.2, p51 - 0.4, p51 - 0.2), bg=WHITE, size=36)
        pill(p, 540, 1120 + dy, "A SLICE OF A CIRCLE", prog(t, WT(5, 9) - 0.05, WT(5, 9) + 0.25), bg=WHITE, size=40)
    if out > 0:
        k = eo(out)
        tilt = math.radians(2.2) * math.sin(2 * math.pi * 0.5 * (t - p51 - 0.2)) * prog(t, p51 + 0.1, p51 + 0.5)
        for (R, my_, lab, col) in ((700, 600, "STANDARD CURVE", WHITE), (2600, 960, "FLATTER CURVE", YEL)):
            phi = 380 / R
            hl = 75 / R
            bb = clamp(-tilt, -phi + hl, phi - hl)
            yy = my_ + 500 * (1 - k)
            arc_vial(p, 540, yy, R, 380, tilt, 104, beta_b=bb, bub_len=150)
            pill(p, 540, yy - 110, lab, k, bg=col, size=36)
            if R > 1000 and t > p51 + 0.6:
                # bracket showing how far the bubble travels
                x0, _ = arc_world(540, yy, R, tilt, 0.0, 0)
                xb, yb2 = arc_world(540, yy, R, tilt, bb, 0)
                if abs(xb - x0) > 8:
                    p.line([(x0, yy + 82), (xb, yy + 82)], GREEN, 8)
                    p.circle(xb, yy + 82, 9, fill=GREEN)
        pill(p, 540, 400, "SAME TINY TILT", prog(t, p51 + 0.4, p51 + 0.7), bg=WHITE, size=36)
        pill(p, 540, 1108, "REACTS TO TINIER TILTS", prog(t, p52 + 0.1, p52 + 0.4), bg=GREEN, size=36)

# ---------------- scene 5: spirit, not water: no freezing ----------------
def bottle(p, cx, cy, ang, k=1.0):
    T = lambda pts: tf([(x * k, y * k) for x, y in pts], cx, cy, ang)
    p.poly(T(rr_pts(0, 40, 170, 260, 40)), (210, 232, 250))
    p.poly(T(rr_pts(0, 70, 150, 190, 34)), LIQ)
    p.poly(T([(-34, -90), (34, -90), (34, -150), (-34, -150)]), (210, 232, 250))
    p.poly(T(rr_pts(0, -160, 82, 30, 8)), CAP)
    p.poly(T(rr_pts(0, 60, 130, 84, 10)), PAPER)
    x, y = T([(0, 60)])[0]
    p.text((x, y), "SPIRIT", f2("anton", int(36 * k)), INKB)

def thermometer(p, x, y0, y1, frac, k=1.0):
    with p.flat():
        p.rr([x - 24, y0, x + 24, y1], 24, fill=WHITE)
        p.circle(x, y1 + 26, 42, fill=WHITE)
        lvl = lerp(y0 + 30, y1, frac)
        col = mix(RED, WATER, frac)
        p.rect([x - 11, lvl, x + 11, y1 + 10], fill=col)
        p.circle(x, y1 + 26, 30, fill=col)
    yz = lerp(y0 + 30, y1, 0.55)
    p.line([(x - 46, yz), (x - 28, yz)], WHITE, 5)
    p.text((x - 54, yz), "0°", f2("anton", 38), WHITE, anchor="rm")

def crack_lines(p, cx, cy, k, seed=1):
    rng = np.random.default_rng(seed)
    for j in range(5):
        x, y = cx + rng.uniform(-260, 260), cy + rng.uniform(-30, 30)
        pts = [(x, y)]
        a = rng.uniform(0, 2 * math.pi)
        for s in range(4):
            a += rng.uniform(-0.9, 0.9)
            l = 26 * k
            x, y = x + l * math.cos(a), y + l * math.sin(a)
            pts.append((x, y))
        p.line(pts, INK, 5)

@V.scene(6)
def spirit_not_water(p, t, L):
    a6, e6 = L(6)
    p60, p61, p62, p63, p64 = P(6, 0), P(6, 1), P(6, 2), P(6, 3), P(6, 4)
    sw = eio(prog(t, p64 - 0.25, p64 + 0.35))        # switch to the frost test
    # the name
    kn = eback(prog(t, a6 - 0.3, a6 + 0.1))
    if sw < 1:
        dx = -1100 * sw
        hl = prog(t, p61, p61 + 0.3)
        p.text((360 + dx, 470), "SPIRIT", f2("anton", int(118 * kn) + 1), mix(WHITE, YEL, hl))
        p.text((760 + dx, 470), "LEVEL", f2("anton", int(118 * kn) + 1), WHITE)
        if hl > 0:
            p.line([(215 + dx, 545), (215 + dx + 290 * eo(hl), 545)], YEL, 10)
        ba = math.radians(lerp(0, 58, eio(prog(t, p60 + 0.2, p60 + 0.8))))
        bottle(p, 250 + dx, 760, ba, 0.85 * kn)
        pill(p, 175 + dx, 600, "ALCOHOL", prog(t, p62, p62 + 0.3), bg=YEL, size=40)
        kd = prog(t, p63, p63 + 0.3)
        if kd > 0:
            dxp = 860 + dx
            p.circle(dxp, 720, 54 * eback(kd), fill=WATER)
            p.poly([(dxp - 46 * kd, 700), (dxp + 46 * kd, 700), (dxp, 610)], WATER)
            cross(p, dxp, 700, 62, prog(t, p63 + 0.15, p63 + 0.35), shake_t=t - p63 - 0.15)
            pill(p, dxp, 820, "NOT WATER", kd, bg=WHITE, size=36)
    # the vial being filled (stays for the frost test)
    fill = eio(prog(t, p60 + 0.6, p61 + 0.6))
    vy = lerp(900, 950, sw)
    vx = 600 - 110 * sw
    vh = 320 - 50 * sw
    if 0 < fill < 0.98 and sw < 1:
        ba = math.radians(lerp(0, 58, eio(prog(t, p60 + 0.2, p60 + 0.8))))
        sx0, sy0 = tf([(0, -165 * 0.85 * kn)], 250 - 1100 * sw, 760, ba)[0]
        p.line([(sx0, sy0), (sx0 + 40, sy0 + 60), (sx0 + 70, vy - 40)], LIQ, 14)
    arc_vial(p, vx, vy, 3000, vh, 0.0, 96, beta_b=0.0 if fill > 0.95 else None, bub_len=110,
             liq=mix(EMPTY, LIQ, fill), liq_d=mix(EMPTY, LIQ_D, fill), lines=fill > 0.95)
    if sw > 0:
        # water vial above, thermometer, snow
        wy = 600
        wx = 490 + 700 * (1 - sw)
        cold = prog(t, WT(6, 16) - 0.2, WT(6, 16) + 0.8)
        cr = prog(t, WT(6, 18), WT(6, 18) + 0.25)
        arc_vial(p, wx, wy, 3000, 270, 0.0, 96, beta_b=0.0 if cold < 0.6 else None, bub_len=110,
                 liq=WATER, liq_d=(50, 110, 200), ice=cold, lines=False)
        if cr > 0:
            crack_lines(p, wx, wy, eback(cr), seed=4)
            cross(p, wx + 230, wy - 105, 40, cr, shake_t=t - WT(6, 18))
        pill(p, wx - 220, wy - 100, "WATER", sw, bg=WATER, fg=WHITE, size=36)
        pill(p, wx, wy + 105, "FREEZES & CRACKS", prog(t, WT(6, 18) + 0.15, WT(6, 18) + 0.45), bg=RED, fg=WHITE, size=36)
        pill(p, vx - 220, vy - 100, "SPIRIT", sw, bg=LIQ, size=36)
        tick(p, vx + 230, vy - 100, 34, prog(t, WT(6, 18) + 0.5, WT(6, 18) + 0.8))
        pill(p, vx, vy + 100, "STAYS LIQUID", prog(t, WT(6, 18) + 0.6, WT(6, 18) + 0.9), bg=GREEN, size=36)
        thermometer(p, 930, 470 + 300 * (1 - sw), 980, eio(cold))
        if cold > 0:
            for j in range(14):
                u = ((t - p64) * 0.3 + j / 14) % 1.0
                x = 100 + (j * 61) % 720 + 18 * math.sin(t * 2 + j)
                sparkle(p, x, 420 + 700 * u, 12 * cold, fill=WHITE)
        pill(p, 470, 420, "FROSTY BUILDING SITE", bump(t, WT(6, 23) - 0.1, WT(6, 23) + 0.2, e6, e6 + 0.3), bg=WHITE, size=34)

# ---------------- scene 6: Thévenot, 1661 ----------------
def handwriting(p, x0, y, w, f, seed):
    if f <= 0: return
    rng = np.random.default_rng(seed)
    pts = []
    n = int(60 * f)
    for i in range(n + 1):
        x = x0 + w * i / 60
        pts.append((x, y + 9 * math.sin(i * 1.9 + seed) + rng.uniform(-3, 3)))
    if len(pts) > 1: p.line(pts, INKB, 4)
    return pts[-1] if pts else (x0, y)

@V.scene(7)
def thevenot(p, t, L):
    a7, e7 = L(7)
    k = eback(prog(t, a7 - 0.3, a7 + 0.1))
    X0, Y0, X1, Y1 = 180, 480, 900, 960
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    w, h = (X1 - X0) * k, (Y1 - Y0) * k
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 18, fill=PAPER, shadow=True)
    tip = None
    if k > 0.95:
        ws = a7 + 0.35
        for j in range(4):
            f = prog(t, ws + j * 0.7, ws + j * 0.7 + 0.75)
            q = handwriting(p, 240, 560 + j * 60, 560 - (j == 3) * 220, f, j + 1)
            if 0 < f < 1: tip = q
        # sketch of the bubble tube
        fs = prog(t, WT(7, 8) - 0.1, WT(7, 8) + 0.9)
        if fs > 0:
            R, half, mx, my = 900, 250, 540, 840
            phi = half / R
            for d in (-34, 34):
                n = int(40 * fs)
                pts = [arc_world(mx, my, R, 0.0, -phi + 2 * phi * i / 40, d) for i in range(n + 1)]
                if len(pts) > 1: p.line(pts, INKB, 5)
                if 0 < fs < 1: tip = pts[-1]
            if fs > 0.8:
                bx, by = arc_world(mx, my, R, 0.0, 0.0, 14)
                p.ell([bx - 48, by - 14, bx + 48, by + 14], outline=INKB, width=4)
        if tip:
            qx, qy = tip
            q_ = [(0, 0), (26, -30), (50, -100), (110, -170), (170, -220), (150, -130), (105, -70), (16, -14)]
            p.poly([(qx + x * 0.72, qy + y * 0.72) for x, y in q_], WHITE)
            p.line([(qx, qy), (qx + 165 * 0.72, qy - 212 * 0.72)], (150, 150, 162), 4)
            p.poly([(qx - 2, qy + 2), (qx + 10, qy - 10), (qx + 16, qy - 4)], INKB)
        ks = prog(t, WT(7, 11) + 0.15, WT(7, 11) + 0.35)
        if ks > 0:
            s_ = lerp(1.6, 1.0, eo(ks))
            p.circle(820, 890, 44 * s_, fill=(196, 52, 52))
            p.circle(820, 890, 30 * s_, outline=(150, 30, 30), width=4)
    pill(p, 540, 400, "FRENCH SCIENTIST", bump(t, a7, a7 + 0.3, WT(7, 2) - 0.1, WT(7, 2) + 0.1), bg=WHITE, size=40)
    pill(p, 540, 400, "MELCHISÉDECH THÉVENOT", prog(t, WT(7, 2), WT(7, 2) + 0.3), bg=YEL, size=40)
    big_number(p, t, WT(7, 11) - 0.2, 1661, cx=540, cy=1060, size=150, start=1600, dur=0.7)

# ---------------- scene 7: the spin test, comments, follow ----------------
SH = -math.radians(2.5)       # shelf slope (right end slightly up)
LC = (540, 800)
def spin_state(t):
    s0 = P(8, 2) + 0.2
    u = prog(t, s0, s0 + 1.8)
    lift = 150 * math.sin(math.pi * u)
    sx = math.cos(math.pi * eio(prog(u, 0.2, 0.8)))
    return u, lift, sx

@V.scene(8, 10)
def spin_test(p, t, L):
    a8, e8 = L(8); a9, e9 = L(9); a10, e10 = L(10)
    p81, p82, p83, p84 = P(8, 1), P(8, 2), P(8, 3), P(8, 4)
    gone = eio(prog(t, a10 - 0.25, a10 + 0.15))
    if gone < 1:
        dy = -1200 * gone
        up9 = eio(prog(t, a9 - 0.3, a9 + 0.3))
        oy = -250 * up9 + dy
        # shelf
        T = lambda pts: tf(pts, LC[0], LC[1] + oy, SH)
        p.poly(T([(-480, 52), (480, 52), (480, 96), (-480, 96)]), WOOD)
        p.poly(T([(-480, 52), (480, 52), (480, 59), (-480, 59)]), WOOD_L)
        p.line(T([(-430, 74), (-80, 74)]), WOOD_D, 3)
        p.line(T([(60, 82), (420, 82)]), WOOD_D, 3)
        km = prog(t, p81 + 0.2, p81 + 0.5)
        if km > 0:
            for s in (-1, 1):
                p.line(T([(s * 432, 40), (s * 432, 80)]), (70, 70, 80), 5 * km)
        u, lift, sx = spin_state(t)
        lift += 260 * (1 - eback(prog(t, a8 - 0.3, a8 + 0.35)))
        b = -SH * KB
        cx_, cy_ = tf([(0, -lift)], LC[0], LC[1] + oy, SH)[0]
        level(p, cx_, cy_, SH, b, k=1.0, sx=sx, bubble=abs(sx) > 0.3, letters=True)
        pill(p, 540, 470, "THE SPIN TEST", bump(t, a8 + 0.1, a8 + 0.4, p81 - 0.1, p81 + 0.1), bg=YEL, size=56)
        # 1st reading marker
        bx, by = bubble_world(LC[0], LC[1] + oy, SH, b)
        kr = prog(t, p81 + 0.3, p81 + 0.6)
        if kr > 0 and up9 < 0.5:
            tri_down(p, bx, by - 70 - lift * 0 + 4 * math.sin(t * 6), 20 * eback(kr), YEL)
            p.line([(bx, by - 64), (bx, by - 36)], YEL, 4)
            pill(p, bx, by - 130, "1ST READING", bump(t, p81 + 0.3, p81 + 0.6, p82 + 0.1, p82 + 0.3), bg=YEL, size=36)
        if 0 < u < 1:
            p.arc([LC[0] - 230, LC[1] - 330 + oy, LC[0] + 230, LC[1] - 170 + oy], 200, 340, YEL, 8)
            p.arrow((LC[0] + 200, LC[1] - 270 + oy), (LC[0] + 222, LC[1] - 232 + oy), YEL, 8, 26)
        pill(p, 540, 1080 + oy * 0, "TURN IT END TO END", bump(t, p82 + 0.1, p82 + 0.4, p83 - 0.1, p83 + 0.1) * (1 - up9), bg=WHITE, size=40)
        pill(p, 540, 1080, "SAME PLACE", bump(t, p83 + 0.1, p83 + 0.4, p84 - 0.05, p84 + 0.1) * (1 - up9), bg=YEL, size=44)
        kt = prog(t, p84, p84 + 0.3) * (1 - up9)
        if kt > 0:
            pill(p, 500, 1080, "LEVEL IS TRUE", kt, bg=GREEN, size=44)
            tick(p, 760, 1080, 36, kt)
        # comments
        kp = prog(t, P(9, 1), P(9, 1) + 0.3)
        if kp > 0:
            alt = (math.sin((t - P(9, 1)) * 5) + 1) / 2
            pill(p, 300, 860 + dy, "PASS", kp * (0.9 + 0.1 * alt), bg=GREEN, size=60)
            pill(p, 780, 860 + dy, "FAIL", kp * (0.9 + 0.1 * (1 - alt)), bg=RED, fg=WHITE, size=60)
            p.circle(540, 860 + dy, 40, fill=SLATE)
            p.text((540, 860 + dy), "OR", f2("anton", 46), WHITE)
        comment_bubble(p, 540, 1040 + dy, prog(t, P(9, 2), P(9, 2) + 0.3), t, sc0=0.42)
    fk = prog(t, a10 + 0.05, a10 + 0.4)
    if fk > 0:
        pill(p, 575, 560, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 560, fk, t, a10 + 0.05)
        p.text((540, 720), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 850), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        ang = math.radians(6) * math.sin(t * 2.2)
        level(p, 540, 1020, ang, clamp(-ang * KB, -90, 90), k=0.62 * eback(fk))

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    out = [(0.05, "pop"), (0.35, "bloop"), (0.6, "pop"), (1.85, "bloop"), (3.1, "bloop"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(P(1, 0) + 0.1, "whoosh"), (WT(1, 8) - 0.1, "boing"), (P(1, 2) + 0.2, "bloop"), (P(1, 2) + 0.45, "pop")]
    a2, _ = L(2)
    out += [(a2 + 0.3, "pop"), (P(2, 1), "pop"), (P(2, 2) + 0.15, "pop"), (P(2, 2) + 0.5, "ding")]
    out += [(P(3, 0) + 0.1, "whoosh"), (P(3, 1) + 0.15, "pop"), (P(3, 0) + 0.7, "bloop"), (P(3, 2) + 0.1, "pop")]
    p40, p41 = P(4, 0), P(4, 1)
    out += [(p40 - 0.1, "pop"), (p40 + 0.5, "whoosh"), (p40 + 1.5, "thud"), (p40 + 1.35, "pop"), (p41 - 0.2, "whoosh"),
            (p41 + 0.45, "bloop"), (p41 + 0.95, "pop")]
    a5, _ = L(5)
    out += [(a5, "pop"), (P(5, 0) + 0.6, "whoosh"), (WT(5, 9), "pop"), (WT(5, 12), "ding"), (P(5, 1) - 0.2, "whoosh"),
            (P(5, 1) + 0.45, "pop"), (P(5, 2) + 0.1, "ding")]
    a6, _ = L(6)
    out += [(a6, "pop"), (P(6, 0) + 0.5, "pour"), (P(6, 1), "pop"), (P(6, 2), "pop"), (P(6, 3), "pop"), (P(6, 3) + 0.2, "thud"),
            (P(6, 4) - 0.2, "whoosh"), (WT(6, 18), "crack"), (WT(6, 18) + 0.5, "ding")]
    a7, _ = L(7)
    out += [(a7, "pop"), (WT(7, 2), "pop"), (a7 + 0.35, "scratch"), (a7 + 1.4, "scratch"), (WT(7, 8), "scratch"), (WT(7, 11) - 0.2, "pop"), (WT(7, 11) + 0.2, "thud")]
    out += [(P(8, 1) + 0.3, "pop"), (P(8, 2) + 0.25, "whoosh"), (P(8, 2) + 2.0, "thud"), (P(8, 3) + 0.1, "pop"), (P(8, 4), "ding")]
    a9, _ = L(9); a10, _ = L(10)
    out += [(P(9, 1), "pop"), (P(9, 2), "pop"), (a10 + 0.05, "pop")]
    return out

if __name__ == "__main__":
    V.main()
