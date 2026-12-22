"""Episode 57 (long): How does a seatbelt know to lock? Posts 16:00 on 22 Dec 2026.
    python3 -I videos/2026-12-22-seatbelt-lock/make.py tts | stills ... | render videos/2026-12-22-seatbelt-lock.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "seatbelt-lock", episode=57, title="How does a *seatbelt* know to *lock*?", music="pluck",
    lines=[
        "Yank your seatbelt, it locks. Pull gently, it doesn't.",
        "Inside the reel, a tiny weight flings outward when it spins fast, and jams a hook into a ring of teeth.",
        "Pull slowly, and the reel turns too gently to throw it. A little spring holds the weight in, and the belt runs free.",
        "Yank it, and the reel whips round. The weight swings out, and the hook, called a pawl, snaps into the teeth.",
        "But in a crash, nobody tugs the belt. So there's a second sensor that feels the car itself.",
        "It's a small steel ball, or a pendulum. When the car brakes hard, it lurches forward and tips another pawl into the teeth.",
        "US safety rules say that in hard braking, it must lock within twenty-five millimetres of belt, and if the reel is tipped past forty-five degrees.",
        "And a coiled spring inside rewinds the slack, so the belt stays snug.",
        "The three-point belt itself came from Volvo engineer Nils Boo-leen, in nineteen fifty-nine.",
        "And Volvo opened up the patent, so every car maker could use it.",
        "Has your seatbelt ever locked on you for no reason? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "*Yank* your seatbelt, it *locks*. Pull *gently*, it doesn't.",
        "Inside the reel, a *tiny* *weight* flings outward when it spins fast, and jams a hook into a ring of *teeth*.",
        "Pull *slowly*, and the reel turns too gently to throw it. A little *spring* holds the weight in, and the belt runs *free*.",
        "*Yank* it, and the reel *whips* round. The weight swings out, and the hook, called a *pawl*, snaps into the teeth.",
        "But in a crash, *nobody* tugs the belt. So there's a *second* *sensor* that feels the car itself.",
        "It's a small *steel* *ball*, or a pendulum. When the car brakes hard, it lurches *forward* and tips another pawl into the teeth.",
        "US safety rules say that in hard braking, it must lock within *25* *millimetres* of belt, and if the reel is tipped past *45* degrees.",
        "And a *coiled* *spring* inside rewinds the slack, so the belt stays *snug*.",
        "The *three-point* belt itself came from *Volvo* engineer Nils Bohlin, in *1959*.",
        "And Volvo *opened* *up* the patent, so *every* car maker could use it.",
        "Has your seatbelt ever *locked* on you for no *reason*? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

STRAP, STRAP_L = (58, 68, 86), (96, 110, 134)
STEEL, STEEL_D = (200, 206, 216), (122, 130, 144)
PLATE, PLATE_D = (70, 86, 110), (48, 60, 80)
PANEL = (22, 34, 54)
ROAD = (36, 44, 58)
CAR = (235, 96, 100)

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(57)
    if kind == "click":                      # pawl hitting a tooth
        n = int(0.05 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(5) / 5, "same")
        return 0.55 * (0.7 * hi + 0.45 * np.sin(2 * np.pi * 2600 * tt)) * np.exp(-tt / 0.006)
    if kind == "clunk":                      # belt locking: thud plus a metal click
        n = int(0.22 * sr); tt = np.arange(n) / sr
        f = 140 * np.exp(-tt * 14) + 55
        body = 0.8 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt / 0.06)
        noise = rng.standard_normal(n)
        click = 0.5 * (noise - np.convolve(noise, np.ones(4) / 4, "same")) * np.exp(-tt / 0.008)
        return body + click
    if kind == "zip":                        # belt running out or rewinding: a soft whirr of ticks
        n = int(0.6 * sr); out = np.zeros(n)
        for j in range(16):
            i0 = int(j * 0.036 * sr); m = min(int(0.018 * sr), n - i0); tt = np.arange(m) / sr
            noise = rng.standard_normal(m)
            out[i0:i0 + m] += 0.22 * (noise - np.convolve(noise, np.ones(4) / 4, "same")) * np.exp(-tt / 0.004)
        return out
    if kind == "screech":                    # tyres under hard braking
        n = int(0.7 * sr); tt = np.arange(n) / sr
        f = 1500 + 120 * np.sin(2 * np.pi * 23 * tt)
        return 0.18 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.minimum(1, tt / 0.03) * np.exp(-tt / 0.35)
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

def polar(cx, cy, r, a):
    return (cx + r * math.cos(a), cy + r * math.sin(a))

def rot(pts, cx, cy, a):
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]

def label(p, x, y, s, size=26, col=MUTED, anchor="mm"):
    p.text((x, y), s, f2("dm", size), col, anchor=anchor)

def ring(p, cx, cy, r, k, t, col=YEL, w=8):
    if k <= 0: return
    p.circle(cx, cy, r + 6 * pulse(t, 0.7), outline=col, width=max(1, w * clamp(k)))

def integ(fn, t0, t, dt=1 / 200):
    if t <= t0: return 0.0
    n = int((t - t0) / dt); s, tt = 0.0, t0
    for _ in range(n):
        s += fn(tt + dt / 2) * dt; tt += dt
    return s + fn((tt + t) / 2) * (t - tt)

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

def padlock(p, cx, cy, s, k, open_k=0.0, col=RED, shackle=STEEL):
    """Padlock icon that pops in; open_k lifts the shackle."""
    if k <= 0: return
    s *= eback(clamp(k))
    lift = 26 * s * clamp(open_k)
    p.arc([cx - 30 * s, cy - 62 * s - lift, cx + 30 * s, cy - 2 * s - lift], 180, 360, shackle, max(2, 11 * s))
    p.line([(cx - 30 * s, cy - 32 * s - lift), (cx - 30 * s, cy - 8 * s)], shackle, max(2, 11 * s))
    p.line([(cx + 30 * s, cy - 32 * s - lift), (cx + 30 * s, cy - 8 * s - lift)], shackle, max(2, 11 * s))
    with p.flat():
        p.rr([cx - 46 * s, cy - 14 * s, cx + 46 * s, cy + 50 * s], 12 * s, fill=col)
    p.circle(cx, cy + 14 * s, 9 * s, fill=INK)
    p.line([(cx, cy + 16 * s), (cx, cy + 32 * s)], INK, max(2, 7 * s))

def point_at(pts, d):
    """Point and direction at distance d along a polyline."""
    for a, b in zip(pts, pts[1:]):
        l = math.dist(a, b)
        if d <= l:
            k = d / max(l, 1e-6)
            return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, math.atan2(b[1] - a[1], b[0] - a[0])
        d -= l
    a, b = pts[-2], pts[-1]
    return b[0], b[1], math.atan2(b[1] - a[1], b[0] - a[0])

def strap(p, pts, off, w=42, gap=44):
    """Belt webbing along a polyline, with stitch marks that move by `off` as the belt pays out."""
    p.line(pts, STRAP, w)
    total = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    n = int(total / gap)
    for k in range(n + 1):
        d = (k * gap + off) % (total + gap)
        if d > total - 6: continue
        x, y, a = point_at(pts, d)
        nx, ny = -math.sin(a), math.cos(a)
        for s_ in (-1, 1):
            ox, oy = nx * s_ * w * 0.28, ny * s_ * w * 0.28
            p.line([(x + ox, y + oy), (x + ox + 12 * math.cos(a), y + oy + 12 * math.sin(a))], STRAP_L, 3)

def tongue(p, x, y, sc=1.0):
    """Metal latch plate on the end of a belt running left to right."""
    p.rr([x - 8 * sc, y - 34 * sc, x + 46 * sc, y + 34 * sc], 12 * sc, fill=DARK)
    p.rr([x + 40 * sc, y - 28 * sc, x + 150 * sc, y + 28 * sc], 14 * sc, fill=STEEL, outline=STEEL_D, width=3)
    p.rr([x + 92 * sc, y - 9 * sc, x + 132 * sc, y + 9 * sc], 6 * sc, fill=PLATE_D)

def zigzag(p, a, b, n, amp, col, w):
    pts = [a]
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); nx, ny = -math.sin(ang), math.cos(ang)
    for i in range(1, n):
        k = i / n; s_ = amp * (1 if i % 2 else -1)
        pts.append((lerp(a[0], b[0], k) + nx * s_, lerp(a[1], b[1], k) + ny * s_))
    pts.append(b)
    p.line(pts, col, w)

# ---------------- the reel cut-away ----------------
def teeth_poly(cx, cy, R, ang, n=16):
    """Ratchet ring: each tooth has a steep face leading in the pay-out direction (angle decreasing) and a ramp behind."""
    pts, step = [], 2 * math.pi / n
    for i in range(n):
        a0 = ang + i * step
        pts += [polar(cx, cy, R * 0.86, a0), polar(cx, cy, R, a0 + step * 0.04), polar(cx, cy, R * 0.86, a0 + step * 0.86)]
    return pts

PH = 0.9
def weight_geom(cx, cy, R, ang, fly):
    base = ang + PH
    piv = polar(cx, cy, 0.62 * R, base)
    d = base + math.pi / 2 - 0.78 * clamp(fly)
    w = (piv[0] + 0.3 * R * math.cos(d), piv[1] + 0.3 * R * math.sin(d))
    return piv, w, base

def pawl_geom(cx, cy, R, k):
    piv = (cx - 1.2 * R, cy - 0.62 * R)
    rest, inn = (cx - 1.07 * R, cy + 0.05 * R), (cx - 0.9 * R, cy + 0.03 * R)
    a0 = math.atan2(rest[1] - piv[1], rest[0] - piv[0]); a1 = math.atan2(inn[1] - piv[1], inn[0] - piv[0])
    a = lerp(a0, a1, clamp(k)); L_ = 0.69 * R
    return piv, (piv[0] + L_ * math.cos(a), piv[1] + L_ * math.sin(a)), a

def draw_reel(p, cx, cy, R, ang, fly=0.0, pawl=0.0, roll_k=0.36, t=0.0, housing=True, blur=0.0,
              glow_teeth=0.0, glow_pawl=0.0, spring_hi=0.0, show_weight=True):
    if housing:
        p.rr([cx - 1.36 * R, cy - 1.16 * R, cx + 1.16 * R, cy + 1.16 * R], 0.2 * R, fill=SLATE)
        with p.flat():
            p.rr([cx - 1.3 * R, cy - 1.1 * R, cx + 1.1 * R, cy + 1.1 * R], 0.17 * R, fill=PANEL)
    if blur > 0:
        for j in range(3):
            a = math.degrees(-t * 9 + j * 2.1)
            p.arc([cx - R * 1.07, cy - R * 1.07, cx + R * 1.07, cy + R * 1.07], a, a + 55 * blur, SLATE_L, max(2, 0.03 * R))
    tp = teeth_poly(cx, cy, R, ang)
    tcol = tuple(int(lerp(c1, c2, clamp(glow_teeth))) for c1, c2 in zip(STEEL, YEL))
    with p.flat():
        p.poly(tp, tcol)
    p.line(tp + [tp[0]], STEEL_D, max(2, 0.012 * R))
    p.circle(cx, cy, 0.84 * R, fill=PLATE)
    for j in range(6):                                     # rivets so the spin is easy to see
        x, y = polar(cx, cy, 0.74 * R, ang + j * math.pi / 3 + 0.5)
        p.circle(x, y, 0.035 * R, fill=PLATE_D)
    rr_ = roll_k * R
    p.circle(cx, cy, rr_, fill=STRAP)
    for j in range(1, 4):
        p.circle(cx, cy, rr_ * (1 - j * 0.16), outline=STRAP_L, width=max(1, 0.008 * R))
    p.circle(cx, cy, 0.14 * R, fill=STEEL_D)
    x, y = polar(cx, cy, 0.1 * R, ang)
    p.circle(x, y, 0.03 * R, fill=STEEL)
    if show_weight:
        piv, w, base = weight_geom(cx, cy, R, ang, fly)
        anchor = polar(cx, cy, rr_ + 0.06 * R, base + 0.55)
        scol = tuple(int(lerp(c1, c2, clamp(spring_hi))) for c1, c2 in zip(STEEL, GREEN))
        zigzag(p, anchor, w, 9, 0.035 * R, scol, max(2, 0.02 * R))
        p.line([piv, w], STEEL_D, max(3, 0.06 * R))
        p.circle(piv[0], piv[1], 0.035 * R, fill=STEEL)
        p.circle(w[0], w[1], 0.095 * R, fill=ORANGE)
    piv, tip, a = pawl_geom(cx, cy, R, pawl)
    pcol = tuple(int(lerp(c1, c2, clamp(glow_pawl))) for c1, c2 in zip(STEEL, YEL))
    p.line([piv, tip], pcol, max(4, 0.085 * R))
    p.poly([(tip[0] - 0.05 * R, tip[1] - 0.04 * R), (tip[0] + 0.09 * R, tip[1] - 0.01 * R), (tip[0] - 0.02 * R, tip[1] + 0.06 * R)], pcol)
    p.circle(piv[0], piv[1], 0.06 * R, fill=STEEL_D)
    p.circle(piv[0], piv[1], 0.025 * R, fill=STEEL)

def sparks(p, x, y, k, n=7, r=60, col=YEL):
    if k <= 0 or k >= 1: return
    for j in range(n):
        a = j * 2 * math.pi / n + 0.3
        d0, d1 = r * 0.3 + r * k, r * 0.6 + r * 1.3 * k
        p.line([polar(x, y, d0, a), polar(x, y, d1, a)], col, max(2, 7 * (1 - k)))

# ---------------- asks (comment + follow), top slot ----------------
TOP = 372
ASK = (4.4, 8.4)
FOLLOW = (8.9, 12.8)
QTEXT = "EVER HAD YOURS LOCK FOR NO REASON?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.34)
        pill(p, 588, TOP, QTEXT, kq, bg=WHITE, size=30)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 0: yank vs gentle, then an x-ray of the reel ----------------
A_C, A_R = (330, 840), 185
A_ROLL = 0.36
TX0 = 580

def a_times():
    y1 = 0.18                                  # first yank, straight away
    g0 = WT(0, 5)                              # "Pull gently"
    r0 = V.L(1)[0] - 0.15                      # rewinds as line 1 starts
    y2 = WT(1, 6)                              # "flings": yank again, now with the inside showing
    return y1, g0, r0, y2

def a_tx(t):
    y1, g0, r0, y2 = a_times()
    x = TX0
    x += 60 * eo(prog(t, y1, y1 + 0.12))
    x += 200 * eio(prog(t, g0 + 0.05, g0 + 1.7))
    x -= 260 * eio(prog(t, r0, r0 + 0.7))
    x += 80 * eo(prog(t, y2, y2 + 0.13))
    return x

def a_shake(t):
    y1, g0, r0, y2 = a_times()
    s = 0.0
    for t0 in (y1 + 0.12, y2 + 0.13, WT(1, 13), WT(1, 18), WT(1, 18) + 0.55):
        if t >= t0: s += 7 * math.sin((t - t0) * 55) * math.exp(-(t - t0) * 9)
    return s

def a_speed(t):
    return abs(a_tx(t + 0.03) - a_tx(t - 0.03)) / 0.06

def a_locked(t):
    y1, g0, r0, y2 = a_times()
    return bump(t, y1 + 0.08, y1 + 0.13, g0 - 0.1, g0 + 0.05) + prog(t, y2 + 0.08, y2 + 0.13)

def gauge(p, cx, cy, r, v, k, t):
    if k <= 0: return
    sc = eback(clamp(k)); r *= sc
    with p.flat():
        p.rr([cx - r - 34, cy - r - 30, cx + r + 34, cy + 64 * sc], 30, fill=PANEL, outline=SLATE_L, width=3)
    p.arc([cx - r, cy - r, cx + r, cy + r], 180, 288, GREEN, max(2, 22 * sc))
    p.arc([cx - r, cy - r, cx + r, cy + r], 292, 360, RED, max(2, 22 * sc))
    a = math.radians(180 + 180 * clamp(v))
    p.line([(cx, cy), polar(cx, cy, r * 0.82, a)], WHITE, max(2, 10 * sc))
    p.circle(cx, cy, 16 * sc, fill=WHITE)
    label(p, cx - r * 0.62, cy + 30 * sc, "SLOW", int(26 * sc) + 1, GREEN)
    label(p, cx + r * 0.62, cy + 30 * sc, "FAST", int(26 * sc) + 1, RED)
    label(p, cx, cy - r * 0.42, "SPIN", int(24 * sc) + 1, MUTED)

@V.scene(0, 1)
def hook(p, t, L):
    y1, g0, r0, y2 = a_times()
    a1, e1 = L(1)
    cx, cy = A_C; R = A_R
    tx = a_tx(t)
    pay = tx - TX0
    ang = -pay / (A_ROLL * R)
    sh = a_shake(t)
    lk = a_locked(t)
    v = a_speed(t)
    fly = clamp(lk + 0.1 * clamp(v / 400))
    # reel internals (revealed by the scan), then its cover
    reveal = eio(prog(t, a1 + 0.05, a1 + 0.9))
    sx = lerp(cx - 1.36 * R - 10, cx + 1.16 * R + 10, reveal)
    draw_reel(p, cx, cy, R, ang, fly=fly, pawl=lk, roll_k=A_ROLL, t=t, blur=clamp((v - 300) / 300),
              glow_teeth=bump(t, WT(1, 18) - 0.1, WT(1, 18) + 0.2, e1 + 0.3, e1 + 0.6),
              glow_pawl=bump(t, WT(1, 13) - 0.1, WT(1, 13) + 0.2, e1 + 0.3, e1 + 0.6))
    x1 = cx + 1.16 * R
    if sx < x1:
        cov = [max(sx, cx - 1.36 * R), cy - 1.16 * R, x1, cy + 1.16 * R]
        p.rr(cov, min(0.2 * R, (cov[2] - cov[0]) / 2), fill=SLATE)
        if reveal <= 0:
            label(p, cx - 0.1 * R, cy + 0.02 * R, "REEL", 34, MUTED)
            for j in range(3):
                p.line([(cx - 0.9 * R, cy + 0.45 * R + j * 22), (cx + 0.7 * R, cy + 0.45 * R + j * 22)], SLATE_L, 6)
    if 0 < reveal < 1:
        p.line([(sx, cy - 1.22 * R), (sx, cy + 1.22 * R)], BLUE, 10)
        p.line([(sx, cy - 1.22 * R), (sx, cy + 1.22 * R)], WHITE, 3)
    # belt: up from the roll, round a guide, then right to the latch plate
    bx = cx + A_ROLL * R
    gy = 520
    pts = [(bx, cy), (bx, gy + 40), (bx + 40, gy), (tx + sh, gy)]
    strap(p, pts, off=pay * 1.0)
    p.circle(bx + 12, gy + 12, 40, outline=STEEL_D, width=10)
    tongue(p, tx + sh, gy)
    # pull arrow and speed lines
    sp = clamp(v / 500)
    if v > 60:
        for j in range(3):
            yy = gy - 30 + j * 30
            p.line([(tx + sh - 40 - 140 * sp - 20 * j, yy), (tx + sh - 30, yy)], WHITE if v > 300 else GREEN, 5)
    gentle = bump(t, g0 - 0.1, g0 + 0.2, r0 - 0.2, r0)
    yank_k = bump(t, y1 - 0.15, y1, g0 - 0.3, g0 - 0.05) + bump(t, y2 - 0.2, y2, y2 + 0.6, y2 + 0.9)
    if yank_k > 0:
        hx = tx + sh + 20
        p.arrow((hx, gy - 66), (hx + 120 * eback(clamp(yank_k)), gy - 66), YEL, width=16, head=40)
        label(p, hx + 150, gy - 66, "YANK", 30, YEL, anchor="lm")
    if gentle > 0:
        hx = tx + sh + 30
        p.arrow((hx, gy - 66), (hx + 90 * eback(clamp(gentle)), gy - 66), GREEN, width=12, head=30)
        label(p, hx + 45, gy - 106, "GENTLE", 28, GREEN)
    # verdict pills under the belt
    pill(p, 770, 640, "YANK = LOCKED", bump(t, y1 + 0.1, y1 + 0.35, g0 - 0.2, g0), bg=RED, fg=WHITE, size=40)
    pill(p, 750, 640, "GENTLE = FREE", bump(t, g0 + 0.3, g0 + 0.6, r0 - 0.2, r0), bg=GREEN, size=40)
    tick(p, 940, 640, 34, bump(t, g0 + 0.9, g0 + 1.2, r0 - 0.2, r0))
    # gauge of spin speed
    gk = prog(t, 0.05, 0.4)
    vh = max(a_speed(t - d) * math.exp(-d * 2.5) for d in (0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8) if t - d > 0) if t > 0 else 0
    gauge(p, 790, 930, 150, clamp(vh / 700), gk, t)
    # line 1 labels on the cut-away
    if reveal > 0:
        piv, w, base = weight_geom(cx, cy, R, ang, fly)
        kw = bump(t, WT(1, 4) - 0.1, WT(1, 4) + 0.2, e1 + 0.3, e1 + 0.6)
        ring(p, w[0], w[1], 0.16 * R, kw, t, col=ORANGE)
        pill(p, 225, cy - 1.36 * R, "TINY WEIGHT", kw * (1 - prog(t, WT(1, 13) - 0.2, WT(1, 13))), bg=ORANGE, size=34)
        pill(p, 225, cy - 1.36 * R, "HOOK", bump(t, WT(1, 13) - 0.1, WT(1, 13) + 0.2, WT(1, 18) - 0.2, WT(1, 18)), bg=YEL, size=34)
        pill(p, 220, cy - 1.36 * R, "RING OF TEETH", prog(t, WT(1, 18) - 0.1, WT(1, 18) + 0.2), bg=YEL, size=30)
        pill(p, cx, cy + 1.36 * R, "FLINGS OUT", bump(t, y2 + 0.05, y2 + 0.3, e1 + 0.3, e1 + 0.6), bg=WHITE, size=34)
        pv, tip, _ = pawl_geom(cx, cy, R, lk)
        sparks(p, tip[0], tip[1], prog(t, y2 + 0.1, y2 + 0.45), r=50)
    if t > y1 + 0.1:
        sparks(p, tx + sh + 160, gy, prog(t, y1 + 0.12, y1 + 0.45), r=60, col=RED)
    early_asks(p, t)

# ---------------- scene 1: slow vs fast, spring vs fling ----------------
B_C, B_R = (560, 830), 255

def b_times():
    a2, e2 = V.L(2)
    whip = WT(3, 0); smo = WT(3, 7); lock = WT(3, 17)
    return a2, whip, smo, lock

def b_speed(tt):
    a2, whip, smo, lock = b_times()
    if tt < whip:
        return 0.75 * prog(tt, a2 - 0.5, a2 + 0.2)
    if tt < smo:
        return lerp(0.75, 10.0, eo(prog(tt, whip, whip + 0.25)))
    if tt < lock:
        return 1.3
    return 0.0

_BANG = {}
def b_ang(t):
    key = round(t, 4)
    if key not in _BANG:
        a2 = V.L(2)[0]
        _BANG[key] = 0.3 - integ(b_speed, a2 - 0.6, t)
    return _BANG[key]

def balance_bar(p, t, frac_fling, k):
    """Tug-of-war bar: green SPRING from the left, orange FLING from the right; frac_fling = FLING share."""
    if k <= 0: return
    sc = eback(clamp(k))
    x0, x1, y = 140, 940, 470
    w = (x1 - x0) * sc; xm0 = 540 - w / 2
    split = xm0 + w * (1 - clamp(frac_fling))
    with p.flat():
        p.rr([xm0 - 6, y - 32, xm0 + w + 6, y + 32], 32, fill=INK)
        p.rr([xm0, y - 26, max(xm0 + 52, split), y + 26], 26, fill=GREEN)
        p.rr([min(xm0 + w - 52, split), y - 26, xm0 + w, y + 26], 26, fill=ORANGE)
    p.line([(split, y - 40), (split, y + 40)], WHITE, 6)
    if sc > 0.6:
        label(p, xm0 + 30, y, "SPRING", 30, INK, anchor="lm")
        label(p, xm0 + w - 30, y, "FLING", 30, INK, anchor="rm")

@V.scene(2, 3)
def spring_vs_fling(p, t, L):
    a2, whip, smo, lock = b_times()
    a3, e3 = L(3)
    cx, cy = B_C; R = B_R
    ang = b_ang(t)
    spd = b_speed(t)
    fly = 0.08 + 0.05 * math.sin(t * 3.1) if t < WT(3, 8) else lerp(0.13, 1.0, eio(prog(t, WT(3, 8), WT(3, 10))))
    pawl = eio(prog(t, WT(3, 11), lock)) ** 2
    after = t - lock
    sh = 6 * math.sin(after * 55) * math.exp(-after * 8) if after > 0 else 0.0
    draw_reel(p, cx + sh, cy, R, ang, fly=fly, pawl=pawl, t=t, blur=clamp((spd - 2) / 5),
              spring_hi=bump(t, WT(2, 13) - 0.1, WT(2, 13) + 0.2, a3 - 0.3, a3),
              glow_pawl=prog(t, WT(3, 16) - 0.1, WT(3, 16) + 0.2), glow_teeth=prog(t, lock, lock + 0.2) * 0.6)
    # belt leaving the roll, up and off to the right
    bx = cx + 0.36 * R + sh
    pay = -(ang - 0.3) * 0.36 * R
    strap(p, [(bx, cy), (bx, 560), (bx + 40, 525), (1010, 525)], off=pay)
    # forces on the weight
    piv, w, base = weight_geom(cx + sh, cy, R, ang, fly)
    fk = prog(t, WT(2, 9) - 0.2, WT(2, 9) + 0.2)
    if fk > 0 and (spd < 3 or t > smo):
        out = math.atan2(w[1] - cy, w[0] - cx - sh)
        fl = 30 + 120 * clamp(spd / 1.3 if t > smo else spd / 6) * (1 if t < lock else 0.4)
        if t < WT(3, 0): fl = 40
        sl = 75 if t < WT(3, 8) else 40
        p.arrow(polar(w[0], w[1], 0.11 * R, out), polar(w[0], w[1], 0.11 * R + fl * fk, out), ORANGE, width=12, head=30)
        p.arrow(polar(w[0], w[1], -0.11 * R, out), polar(w[0], w[1], -0.11 * R - sl * fk, out), GREEN, width=12, head=30)
    # tug of war bar
    if t < WT(3, 0): ff = 0.25 + 0.03 * math.sin(t * 3)
    else: ff = lerp(0.25, 0.74, eo(prog(t, WT(3, 0), WT(3, 0) + 0.6)))
    balance_bar(p, t, ff, fk if t < e3 - 0.1 else 1 - prog(t, e3 + 0.05, e3 + 0.25))
    # status pills along the bottom
    bot = 1110
    pill(p, 300, bot, "SLOW", bump(t, WT(2, 1) - 0.1, WT(2, 1) + 0.2, WT(2, 20) - 0.3, WT(2, 20)), bg=GREEN, size=40)
    pill(p, 330, bot, "BELT RUNS FREE", bump(t, WT(2, 20) - 0.1, WT(2, 20) + 0.2, whip - 0.25, whip), bg=GREEN, size=40)
    tick(p, 590, bot, 36, bump(t, WT(2, 22) - 0.1, WT(2, 22) + 0.2, whip - 0.25, whip))
    pill(p, 300, bot, "FAST!", bump(t, whip - 0.05, whip + 0.2, smo - 0.2, smo), bg=RED, fg=WHITE, size=44)
    pill(p, 330, bot, "SLOW-MO", bump(t, smo - 0.05, smo + 0.2, lock - 0.2, lock), bg=WHITE, size=40)
    pill(p, 330, bot, "LOCKED", prog(t, lock, lock + 0.25), bg=RED, fg=WHITE, size=44)
    padlock(p, 560, bot - 6, 0.55, prog(t, lock + 0.1, lock + 0.35))
    # names
    pv, tip, _ = pawl_geom(cx, cy, R, pawl)
    pill(p, 190, 600, "PAWL", prog(t, WT(3, 16) - 0.1, WT(3, 16) + 0.2), bg=YEL, size=38)
    ring(p, w[0], w[1], 0.15 * R, bump(t, WT(3, 8) - 0.1, WT(3, 8) + 0.2, WT(3, 12), WT(3, 12) + 0.3), t, col=ORANGE)
    sparks(p, tip[0], tip[1], prog(t, lock, lock + 0.35), r=70)
    early_asks(p, t)

# ---------------- scene 2: the second sensor feels the car ----------------
def car(p, x, y, tilt=0.0, wheel_a=0.0):
    body = [(x - 190, y + 30), (x - 190, y - 30), (x - 120, y - 45), (x - 70, y - 105), (x + 70, y - 105),
            (x + 130, y - 45), (x + 195, y - 32), (x + 200, y + 30)]
    body = rot(body, x, y + 40, tilt)
    p.poly(body, CAR)
    win = rot([(x - 55, y - 92), (x + 55, y - 92), (x + 105, y - 48), (x - 100, y - 48)], x, y + 40, tilt)
    p.poly(win, (150, 200, 240))
    p.line(rot([(x + 2, y - 94), (x + 2, y - 48)], x, y + 40, tilt), CAR, 10)
    for wx in (-115, 120):
        c = rot([(x + wx, y + 34)], x, y + 40, tilt)[0]
        p.circle(c[0], c[1], 42, fill=DARK)
        p.circle(c[0], c[1], 18, fill=STEEL_D)
        p.line([c, polar(c[0], c[1], 30, wheel_a)], STEEL, 6)

def c_times():
    brake = WT(5, 11); lurch = WT(5, 14); tipk = WT(5, 17); lock = WT(5, 19)
    return brake, lurch, tipk, lock

def c_road(t):
    a4 = V.L(4)[0]
    brake = c_times()[0]
    def v(tt): return 900 * (1 - eo(prog(tt, brake, brake + 0.45)))
    return integ(v, a4 - 0.4, t, dt=1 / 60)

@V.scene(4, 5)
def car_sensor(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5)
    brake, lurch, tipk, lock = c_times()
    road = c_road(t)
    # road and car
    with p.flat():
        p.rect([60, 680, 1000, 730], fill=ROAD)
    for j in range(8):
        x = 1000 - ((road + j * 140) % 1120)
        if 60 < x < 1000: p.rect([max(60, x - 60), 700, min(1000, x), 710], fill=(120, 130, 150))
    stop = prog(t, brake, brake + 0.45)
    tilt = 0.05 * math.sin(math.pi * clamp(stop)) * (1 if t > brake else 0)
    cxr = 540 + 18 * math.sin(math.pi * clamp(prog(t, brake, brake + 0.6)))
    if t > brake:
        for wx in (-115, 120):
            ln = 160 * clamp(prog(t, brake, brake + 0.35))
            p.line([(cxr + wx - ln, 678), (cxr + wx, 678)], DARK, 9)
    car(p, cxr, 600, tilt, wheel_a=-road / 42)
    if t < brake:
        for j in range(3):
            yy = 520 + j * 50
            p.line([(250 - 40 * j, yy), (330 - 40 * j, yy)], MUTED, 5)
    pill(p, 540, 455, "BRAKES HARD!", prog(t, brake - 0.05, brake + 0.2), bg=RED, fg=WHITE, size=40)
    pill(p, 540, 455, "NOBODY TUGS THE BELT", bump(t, WT(4, 4) - 0.1, WT(4, 4) + 0.2, WT(4, 10) - 0.2, WT(4, 10)), bg=WHITE, size=36)
    pill(p, 540, 455, "SENSOR #2 FEELS THE CAR", bump(t, WT(4, 10) - 0.1, WT(4, 10) + 0.2, brake - 0.2, brake), bg=YEL, size=36)
    # nobody yanks the belt: a reel with a crossed-out yank
    kn = bump(t, WT(4, 3) - 0.2, WT(4, 3) + 0.2, WT(4, 11) - 0.2, WT(4, 11))
    if kn > 0:
        R = 90 * eback(kn); cx, cy = 260, 950
        wob = 0.15 * math.sin(t * 2)
        draw_reel(p, cx, cy, R, wob, t=t)
        strap(p, [(cx + 0.36 * R, cy), (cx + 0.36 * R, cy - 1.4 * R), (600, cy - 1.4 * R)], off=wob * 30)
        tongue(p, 600, cy - 1.4 * R, 0.8)
        p.arrow((620, cy + 10), (820, cy + 10), YEL, width=16, head=40)
        cross(p, 720, cy + 10, 60 * eback(kn), prog(t, WT(4, 4), WT(4, 4) + 0.25), shake_t=t - WT(4, 4))
    # the sensor panel
    pk = eback(prog(t, WT(4, 11) - 0.2, WT(4, 11) + 0.3))
    if pk <= 0: return
    ph = 360 * pk
    with p.flat():
        p.rr([80, 780, 1000, 780 + ph], 34, fill=PANEL, outline=SLATE_L, width=4)
    if pk < 0.98: return
    # ratchet wheel turning slowly, until it locks
    wc, wr = (800, 900), 100
    def wv(tt): return 0.5 * (1 - prog(tt, lock - 0.05, lock))
    wang = -integ(wv, a4, t, dt=1 / 60)
    tp = teeth_poly(wc[0], wc[1], wr, wang, n=12)
    with p.flat():
        p.poly(tp, tuple(int(lerp(a, b, prog(t, lock, lock + 0.2) * 0.6)) for a, b in zip(STEEL, YEL)))
    p.circle(wc[0], wc[1], 0.84 * wr, fill=PLATE)
    p.circle(wc[0], wc[1], 0.36 * wr, fill=STRAP)
    p.circle(wc[0], wc[1], 0.12 * wr, fill=STEEL_D)
    x, y = polar(wc[0], wc[1], 0.6 * wr, wang); p.circle(x, y, 9, fill=PLATE_D)
    # cup and ball
    slope = math.radians(18)
    p.poly([(270, 1056), (400, 1101), (530, 1056), (530, 1125), (270, 1125)], SLATE_L)
    roll = 44 * eio(prog(t, lurch - 0.1, lurch + 0.35))
    bxp, byp = 400 + roll * math.cos(slope), 1060 - roll * math.sin(slope)
    p.circle(bxp, byp, 40, fill=STEEL)
    p.circle(bxp - 12, byp - 13, 10, fill=WHITE)
    # lever resting on the ball, hook at its tip
    P0 = (190, 1016)
    top = byp - 40 - 4
    tn = (top - P0[1]) / (bxp - P0[0])
    tipx = 742
    tipy = P0[1] + (tipx - P0[0]) * tn
    lcol = tuple(int(lerp(a, b, prog(t, tipk - 0.1, tipk + 0.2))) for a, b in zip(STEEL, YEL))
    p.line([P0, (tipx, tipy)], lcol, 14)
    p.line([(tipx, tipy), (tipx, tipy - 24)], lcol, 14)
    p.circle(P0[0], P0[1], 16, fill=STEEL_D)
    p.circle(P0[0], P0[1], 6, fill=STEEL)
    # labels
    kb = bump(t, WT(5, 3) - 0.1, WT(5, 3) + 0.2, lurch - 0.35, lurch - 0.1)
    ring(p, bxp, byp, 56, kb, t)
    pill(p, 330, 840, "STEEL BALL", kb, bg=YEL, size=34)
    kpn = bump(t, WT(5, 7) - 0.1, WT(5, 7) + 0.2, brake - 0.2, brake)
    if kpn > 0:
        sw = 0.5 * math.sin(t * 4)
        px_, py_ = 620, 820
        pe = polar(px_, py_, 110 * eback(kpn), math.pi / 2 + sw)
        p.line([(px_ - 40, py_), (px_ + 40, py_)], STEEL_D, 8)
        p.line([(px_, py_), pe], STEEL, 6)
        p.circle(pe[0], pe[1], 26 * eback(kpn), fill=ORANGE)
        pill(p, 620, 1000, "OR A PENDULUM", kpn, bg=WHITE, size=30)
    pill(p, 560, 840, "FORWARD!", bump(t, lurch - 0.05, lurch + 0.2, lock - 0.3, lock), bg=WHITE, size=34)
    if t > lurch:
        p.arrow((bxp - 60, byp - 75), (bxp + 40, byp - 75), YEL, width=10, head=26)
    pill(p, 520, 840, "PAWL TIPS IN = LOCKED", prog(t, lock - 0.05, lock + 0.2), bg=RED, fg=WHITE, size=34)
    sparks(p, tipx, tipy - 24, prog(t, lock, lock + 0.35), r=50)

# ---------------- scene 3: the rules ----------------
def mini_reel(p, cx, cy, s, tilt, ball_dx, lockk):
    sq = [(cx - 80 * s, cy - 80 * s), (cx + 80 * s, cy - 80 * s), (cx + 80 * s, cy + 80 * s), (cx - 80 * s, cy + 80 * s)]
    p.poly(rot(sq, cx, cy, tilt), SLATE)
    inner = [(cx - 66 * s, cy - 66 * s), (cx + 66 * s, cy - 66 * s), (cx + 66 * s, cy + 66 * s), (cx - 66 * s, cy + 66 * s)]
    p.poly(rot(inner, cx, cy, tilt), PANEL)
    cup = [(cx - 50 * s, cy + 20 * s), (cx, cy + 46 * s), (cx + 50 * s, cy + 20 * s), (cx + 50 * s, cy + 58 * s), (cx - 50 * s, cy + 58 * s)]
    p.poly(rot(cup, cx, cy, tilt), SLATE_L)
    b = rot([(cx + ball_dx * s, cy + 22 * s - abs(ball_dx) * 0.35 * s)], cx, cy, tilt)[0]
    p.circle(b[0], b[1], 22 * s, fill=STEEL)

@V.scene(6)
def rules(p, t, L):
    a6, e6 = L(6)
    kc = prog(t, a6 - 0.2, a6 + 0.2)
    if kc > 0:
        sc = eback(kc)
        with p.flat():
            p.rr([540 - 300 * sc, 430 - 48 * sc, 540 + 300 * sc, 430 + 48 * sc], 24, fill=WHITE)
        p.text((540, 432), "US SAFETY RULES", f2("anton", int(54 * sc) + 1), INK)
        label(p, 540, 500, "FMVSS 209 · SEAT BELT ASSEMBLIES", 24, MUTED)
    # part 1: payout against a ruler (drawn big)
    k1 = prog(t, a6 + 0.1, a6 + 0.5)
    if k1 > 0:
        y = 640
        x_r = 120
        with p.flat():
            p.rr([x_r - 60, y - 70, x_r + 60, y + 70], 22, fill=SLATE)
        x0, mm = 200, 30.0
        br = WT(6, 6)
        pay = 19.5 * eo(prog(t, br, br + 0.35))
        sh = 5 * math.sin((t - br - 0.35) * 55) * math.exp(-(t - br - 0.35) * 8) if t > br + 0.35 else 0
        tx = x0 + pay * mm + sh
        strap(p, [(x_r, y), (tx, y)], off=pay * mm)
        tongue(p, tx, y, 0.8)
        # ruler
        ry = 740
        with p.flat():
            p.rr([x0 - 20, ry - 28, x0 + 25 * mm + 70, ry + 34], 10, fill=(236, 214, 150))
        for m in range(0, 26):
            h = 26 if m % 5 == 0 else 13
            p.line([(x0 + m * mm, ry - 28), (x0 + m * mm, ry - 28 + h)], INK, 3)
            if m % 5 == 0:
                label(p, x0 + m * mm, ry + 14, str(m), 22, INK)
        lx = x0 + 25 * mm
        kl = prog(t, WT(6, 12) - 0.2, WT(6, 12) + 0.2)
        if kl > 0:
            p.line([(lx, y - 70), (lx, ry + 34)], RED, 8)
            pill(p, lx - 30, y - 92, "25 mm", kl, bg=RED, fg=WHITE, size=34)
        pill(p, 360, 820, "LOCKS FIRST", prog(t, br + 0.4, br + 0.7), bg=GREEN, size=34)
        label(p, 820, 820, "shown big", 22, MUTED)
        if t > br + 0.3:
            padlock(p, tx - 60, y - 80, 0.5, prog(t, br + 0.35, br + 0.6))
    # part 2: tip it past 45 degrees
    k2 = prog(t, WT(6, 16) - 0.3, WT(6, 16))
    if k2 > 0:
        cx, cy = 560, 1010
        tl = math.radians(50) * eio(prog(t, WT(6, 19), WT(6, 23) + 0.15))
        deg = math.degrees(tl)
        rr_ = 190
        with p.flat():
            p.arc([cx - rr_, cy - rr_, cx + rr_, cy + rr_], 270, 270 + 55, SLATE_L, 6)
        if deg > 0.5:
            p.arc([cx - rr_, cy - rr_, cx + rr_, cy + rr_], 270, 270 + deg, YEL if deg < 45 else RED, 12)
        for d_ in (0, 45):
            a = math.radians(270 + d_)
            p.line([polar(cx, cy, rr_ - 22, a), polar(cx, cy, rr_ + 22, a)], WHITE if d_ else MUTED, 6)
        label(p, *polar(cx, cy, rr_ + 46, math.radians(270 + 45)), "45°", 26, WHITE)
        lk = prog(t, WT(6, 23) - 0.05, WT(6, 23) + 0.15) if deg >= 44.5 else 0.0
        mini_reel(p, cx, cy, 0.95 * eback(k2), tl, 22 * clamp(deg / 45), lk)
        p.text((250, cy), f"{int(round(deg))}°", f2("anton", 110), YEL if deg < 45 else RED)
        pill(p, 850, 960, "PAST 45°", prog(t, WT(6, 23) - 0.05, WT(6, 23) + 0.2), bg=RED, fg=WHITE, size=36)
        pill(p, 820, 1050, "LOCKS", prog(t, WT(6, 23) + 0.15, WT(6, 23) + 0.4), bg=WHITE, size=36)
        padlock(p, 950, 1060, 0.6, prog(t, WT(6, 23) + 0.15, WT(6, 23) + 0.4))

# ---------------- scene 4: the rewind spring ----------------
def spiral(p, cx, cy, r0, r1, turns, phase, col, w):
    pts = []
    n = int(turns * 48)
    for i in range(n + 1):
        th = i / n * turns * 2 * math.pi
        r = r0 + (r1 - r0) * i / n
        pts.append(polar(cx, cy, r, th + phase))
    p.line(pts, col, w)

@V.scene(7)
def rewind(p, t, L):
    a7, e7 = L(7)
    cx, cy = 330, 800
    rw = WT(7, 5)
    out_ = 1 - eio(prog(t, rw, rw + 0.9))
    breath = 0.0
    if t > WT(7, 10):
        breath = 0.08 * (0.5 - 0.5 * math.cos((t - WT(7, 10)) * 3.2))
    pay = clamp(0.12 + 0.88 * out_ + breath)
    with p.flat():
        p.circle(cx, cy, 250, fill=SLATE)
        p.circle(cx, cy, 236, fill=PANEL)
    wind = pay
    turns = lerp(3.2, 6.0, wind)
    col = tuple(int(lerp(a, b, wind)) for a, b in zip(STEEL, ORANGE))
    spiral(p, cx, cy, 34, 214, turns, -pay * 9, col, 9)
    p.circle(cx, cy, 34, fill=STEEL_D)
    p.circle(cx, cy, 12, fill=STEEL)
    tx = 600 + 280 * pay
    strap(p, [(cx + 214, cy - 220), (tx, cy - 220)], off=pay * 280)
    p.circle(cx + 214, cy - 220, 26, fill=STEEL_D)
    tongue(p, tx, cy - 220, 0.8)
    pill(p, cx, cy + 300, "COILED SPRING", prog(t, WT(7, 2) - 0.1, WT(7, 2) + 0.2), bg=YEL, size=38)
    pill(p, 790, 760, "WOUND UP", bump(t, a7 - 0.1, a7 + 0.2, rw - 0.2, rw), bg=ORANGE, size=36)
    if rw - 0.1 < t < rw + 1.0:
        p.arrow((tx + 140, cy - 140), (tx + 20, cy - 140), GREEN, width=12, head=30)
    pill(p, 800, 760, "REWINDS THE SLACK", bump(t, rw - 0.05, rw + 0.2, WT(7, 10) - 0.2, WT(7, 10)), bg=GREEN, size=34)
    pill(p, 790, 760, "STAYS SNUG", prog(t, WT(7, 12) - 0.2, WT(7, 12) + 0.1), bg=GREEN, size=40)
    tick(p, 790, 870, 40, prog(t, WT(7, 12), WT(7, 12) + 0.3))

# ---------------- scene 5: Volvo, 1959, and the open patent ----------------
def seat(p, x, y):
    with p.flat():
        p.poly([(x - 50, y - 330), (x + 75, y - 340), (x + 55, y + 40), (x - 80, y + 40)], SLATE_L)
        p.rr([x - 30, y - 430, x + 80, y - 350], 30, fill=SLATE_L)
        p.line([(x - 40, y - 300), (x + 55, y - 308)], SLATE, 5)
        p.poly([(x - 60, y + 40), (x + 280, y + 20), (x + 300, y + 100), (x - 60, y + 110)], SLATE_L)
        p.rect([x + 40, y + 110, x + 80, y + 190], fill=SLATE)
        p.rect([x + 200, y + 105, x + 240, y + 190], fill=SLATE)

@V.scene(8, 9)
def volvo(p, t, L):
    a8, e8 = L(8); a9, e9 = L(9)
    gone = eio(prog(t, a9 - 0.25, a9 + 0.25))
    dx = -700 * gone
    if gone < 1:
        sx, sy = 230 + dx, 860
        seat(p, sx, sy)
        P1 = (sx + 70, sy - 340)        # pillar, above the shoulder
        P2 = (sx + 40, sy + 60)         # outer hip anchor
        P3 = (sx + 250, sy + 40)        # buckle
        k = prog(t, WT(8, 1) - 0.1, WT(8, 1) + 0.9)
        segs = [(P1, P3), (P2, P3)]
        for j, (a, b) in enumerate(segs):
            kk = clamp(k * 2 - j)
            if kk > 0:
                p.line([a, (lerp(a[0], b[0], kk), lerp(a[1], b[1], kk))], STRAP, 34)
                p.line([a, (lerp(a[0], b[0], kk), lerp(a[1], b[1], kk))], STRAP_L, 4)
        for j, (pt, n) in enumerate(((P1, "1"), (P2, "2"), (P3, "3"))):
            kp = prog(t, WT(8, 1) + 0.25 * j, WT(8, 1) + 0.25 * j + 0.3)
            if kp > 0:
                r = 30 * eback(kp)
                p.circle(pt[0], pt[1], r, fill=YEL)
                p.text((pt[0], pt[1] + 2), n, f2("anton", int(36 * eback(kp)) + 1), INK)
        pill(p, 330 + dx, 1110, "3-POINT BELT", prog(t, WT(8, 1), WT(8, 1) + 0.3), bg=YEL, size=40)
        kn = prog(t, WT(8, 6) - 0.1, WT(8, 6) + 0.3)
        if kn > 0:
            sc = eback(kn)
            cx, cy = 760 + dx * 0.4, 640
            with p.flat():
                p.rr([cx - 210 * sc, cy - 120 * sc, cx + 210 * sc, cy + 120 * sc], 30, fill=WHITE)
            p.text((cx, cy - 50 * sc), "NILS BOHLIN", f2("anton", int(56 * sc) + 1), INK)
            p.text((cx, cy + 20 * sc), "ENGINEER", f2("dm", int(30 * sc) + 1), SLATE)
            p.text((cx, cy + 70 * sc), "VOLVO, SWEDEN", f2("dm", int(30 * sc) + 1), SLATE)
        big_number(p, t, WT(8, 11) - 0.1, 1959, cx=760 + dx * 0.4, cy=920, size=170, start=1900, dur=0.8)
    if t > a9 - 0.3:
        k = eo(prog(t, a9 - 0.3, a9 + 0.3))
        cx, cy = lerp(1300, 540, k), 680
        with p.flat():
            p.rr([cx - 230, cy - 230, cx + 230, cy + 200], 26, fill=(238, 236, 226))
        p.text((cx, cy - 170), "PATENT", f2("anton", 60), INK)
        for j in range(5):
            p.line([(cx - 170, cy - 90 + j * 44), (cx + (170 if j < 4 else 40), cy - 90 + j * 44)], (180, 180, 170), 8)
        ko = prog(t, WT(9, 2) - 0.1, WT(9, 2) + 0.2)
        padlock(p, cx + 165, cy + 130, 1.0, k, open_k=eback(prog(t, WT(9, 2), WT(9, 2) + 0.4)), col=GREEN if ko > 0.5 else RED, shackle=DARK)
        pill(p, cx - 60, cy + 140, "OPEN TO ALL", ko, bg=GREEN, size=38)
        for j in range(6):
            kc = prog(t, WT(9, 7) + 0.12 * j, WT(9, 7) + 0.12 * j + 0.3)
            if kc <= 0: continue
            x = 140 + j * 160; y = 1040 + 6 * math.sin(t * 5 + j)
            s = 0.34 * eback(kc)
            col = [CAR, BLUE, GREEN, YEL, ORANGE, WHITE][j]
            p.rr([x - 60 * s * 2, y - 12 * s * 2, x + 60 * s * 2, y + 14 * s * 2], 14 * s, fill=col)
            p.rr([x - 32 * s * 2, y - 36 * s * 2, x + 34 * s * 2, y - 8 * s * 2], 12 * s, fill=col)
            p.circle(x - 34 * s * 2, y + 16 * s * 2, 14 * s * 2, fill=DARK)
            p.circle(x + 36 * s * 2, y + 16 * s * 2, 14 * s * 2, fill=DARK)
            tick(p, x + 40, y - 46, 18, prog(t, WT(9, 7) + 0.12 * j + 0.2, WT(9, 7) + 0.12 * j + 0.45))
        pill(p, 540, 940, "EVERY CAR MAKER", prog(t, WT(9, 7) - 0.1, WT(9, 7) + 0.2), bg=YEL, size=38)

# ---------------- scene 6: comment ask + follow ----------------
@V.scene(10, 11)
def outro(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    gone = eio(prog(t, a11 - 0.25, a11 + 0.15))
    if gone < 1:
        dy = -1300 * gone
        R = 150; cx, cy = 360, 700 + dy
        jerk = WT(10, 4)
        pay = 40 * eo(prog(t, jerk, jerk + 0.12))
        ang = 0.2 - pay / (0.36 * R)
        lk = prog(t, jerk + 0.08, jerk + 0.14)
        draw_reel(p, cx, cy, R, ang, fly=lk, pawl=lk, t=t)
        bx = cx + 0.36 * R
        strap(p, [(bx, cy), (bx, cy - 240), (1000, cy - 240)], off=pay)
        padlock(p, 790, cy - 40, 0.9, prog(t, jerk + 0.1, jerk + 0.35))
        for j, (x, y) in enumerate([(700, 560), (880, 640), (760, 820)]):
            k = prog(t, WT(10, 6) + 0.15 * j, WT(10, 6) + 0.15 * j + 0.3)
            pill(p, x, y + dy + 10 * math.sin(t * 4 + j), "?", k, bg=YEL, size=60)
        kc = prog(t, WT(10, 11) - 0.1, WT(10, 11) + 0.2)
        comment_bubble(p, 840, 1040 + dy, kc, t, sc0=0.5)
        pill(p, 430, 1050 + dy, "TELL ME IN THE COMMENTS", kc, bg=WHITE, size=38)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    if fk > 0:
        pill(p, 575, 560, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 560, fk, t, a11 + 0.05)
        p.text((540, 720), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 850), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        sp = eio(prog(t, a11 + 0.3, a11 + 1.3))
        draw_reel(p, 540, 1020, 85 * eback(fk), -sp * 6, fly=0.0, pawl=prog(t, a11 + 1.3, a11 + 1.4), t=t, housing=False)
        tick(p, 690, 1060, 28, prog(t, a11 + 1.45, a11 + 1.7))

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    y1, g0, r0, y2 = a_times()
    out = [(0.05, "pop"), (y1, "whoosh"), (y1 + 0.12, "clunk"), (y1 + 0.2, "pop"), (g0 + 0.05, "zip"), (g0 + 0.6, "zip"),
           (g0 + 1.15, "zip"), (g0 + 0.5, "pop"), (g0 + 1.0, "ding"), (r0, "zip"), (r0 + 0.3, "zip"),
           (ASK[0], "pop"), (FOLLOW[0], "pop")]
    a1, e1 = L(1)
    out += [(a1 + 0.1, "whoosh"), (WT(1, 4), "pop"), (y2, "whoosh"), (y2 + 0.13, "clunk"), (y2 + 0.2, "pop"),
            (WT(1, 13), "click"), (WT(1, 13), "pop"), (WT(1, 18), "pop"), (WT(1, 18), "click"), (WT(1, 18) + 0.55, "click")]
    a2, whip, smo, lock = b_times()
    out += [(WT(2, 1), "pop"), (WT(2, 9), "pop"), (WT(2, 13), "boing"), (WT(2, 20), "pop"), (WT(2, 22), "ding"),
            (whip, "whoosh"), (whip, "pop"), (whip + 0.1, "zip"), (whip + 0.5, "zip"), (smo, "pop"), (WT(3, 8), "pop"),
            (WT(3, 16), "pop"), (lock, "clunk"), (lock + 0.1, "pop")]
    brake, lurch, tipk, lock5 = c_times()
    out += [(WT(4, 4), "pop"), (WT(4, 10), "pop"), (WT(4, 11), "whoosh"), (WT(5, 3), "pop"), (WT(5, 7), "pop"),
            (brake, "screech"), (brake, "pop"), (lurch, "tick"), (lurch + 0.2, "tick"), (lock5, "clunk"), (lock5 + 0.05, "pop")]
    a6, e6 = L(6)
    out += [(a6, "pop"), (WT(6, 6), "zip"), (WT(6, 6) + 0.35, "clunk"), (WT(6, 6) + 0.45, "pop"), (WT(6, 12), "pop"),
            (WT(6, 16), "pop"), (WT(6, 19), "whoosh"), (WT(6, 23), "clunk"), (WT(6, 23) + 0.05, "pop"), (WT(6, 23) + 0.2, "pop")]
    a7, e7 = L(7)
    out += [(WT(7, 2), "pop"), (a7, "pop"), (WT(7, 5), "zip"), (WT(7, 5) + 0.35, "zip"), (WT(7, 5) + 0.7, "zip"), (WT(7, 5), "pop"),
            (WT(7, 12), "ding")]
    a8, e8 = L(8); a9, e9 = L(9)
    out += [(WT(8, 1), "pop"), (WT(8, 1) + 0.25, "tick"), (WT(8, 1) + 0.5, "tick"), (WT(8, 1) + 0.75, "tick"), (WT(8, 6), "pop"),
            (WT(8, 11), "cash"), (a9 - 0.3, "whoosh"), (WT(9, 2), "click"), (WT(9, 2) + 0.05, "ding")]
    out += [(WT(9, 7) + 0.12 * j + 0.2, "pop") for j in range(6)] + [(WT(9, 7), "pop")]
    a10, e10 = L(10); a11, e11 = L(11)
    out += [(WT(10, 4), "whoosh"), (WT(10, 4) + 0.12, "clunk"), (WT(10, 6), "pop"), (WT(10, 6) + 0.15, "pop"), (WT(10, 6) + 0.3, "pop"),
            (WT(10, 11), "pop"), (a11 + 0.05, "pop"), (a11 + 0.3, "zip"), (a11 + 1.3, "click"), (a11 + 1.45, "ding")]
    return out


if __name__ == "__main__":
    V.main()
