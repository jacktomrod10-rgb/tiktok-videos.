"""Episode 34 (long): Why are water towers so high? Made 14 Dec 2026 (late run for the missed 07:00 slot).
    python3 -I videos/2026-12-14-water-tower/make.py tts | stills ... | render videos/2026-12-14-water-tower.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "water-tower", episode=34, title="Why are water towers *so high*?",
    lines=[
        "Raise a water tower, and every tap it feeds gets stronger.",
        "Only the height counts, not how much water is up there. A pipe as thin as a straw, just as tall, would push just as hard.",
        "From the tower to your tap, no pump is needed. Gravity does it: the water up top presses down on everything below.",
        "So towers stand on tall legs, or on top of a hill, to keep the water higher than the homes they serve.",
        "So why is the tank so big? It's a store. Pumps refill it at night, while most people are asleep.",
        "Then comes the morning rush: showers, teeth, coffee. The tower makes up the difference, so the pumps don't need to be big enough for the rush.",
        "And if the power goes out, the water keeps flowing for a while, because gravity doesn't need electricity.",
        "But a tower can only push water up to its own level. In New York, many buildings over six floors pump water up to a wooden tank on the roof.",
        "Then gravity brings it back down to every floor. Each one is a tiny water tower.",
        "Is there a water tower near you? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "*Raise* a water tower, and every tap it feeds gets *stronger*.",
        "Only the *height* counts, not how much water is up there. A pipe as thin as a *straw*, just as tall, would push *just as hard*.",
        "From the tower to your tap, *no pump* is needed. *Gravity* does it: the water up top *presses down* on everything below.",
        "So towers stand on tall *legs*, or on top of a *hill*, to keep the water *higher* than the homes they serve.",
        "So why is the tank so *big*? It's a *store*. Pumps refill it at *night*, while most people are asleep.",
        "Then comes the *morning rush*: showers, teeth, coffee. The tower makes up the *difference*, so the pumps don't need to be big enough for the *rush*.",
        "And if the *power* goes out, the water keeps *flowing* for a while, because gravity doesn't need *electricity*.",
        "But a tower can only push water up to its *own level*. In *New York*, many buildings over *6 floors* pump water up to a *wooden tank* on the roof.",
        "Then *gravity* brings it back down to every *floor*. Each one is a *tiny* water tower.",
        "Is there a water tower *near you*? Tell me in the *comments*.",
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
    rng = np.random.default_rng(34)
    if kind in ("gush", "gush_s"):          # running water: soft band of noise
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
    if kind == "zap":                       # power cut: crackle and a falling buzz
        n = int(0.5 * sr); tt = np.arange(n) / sr
        crack = rng.standard_normal(n) * (rng.random(n) < 0.08) * np.exp(-tt / 0.12)
        f = 120 * np.exp(-tt * 3) + 40
        buzz = np.sign(np.sin(2 * np.pi * np.cumsum(f) / sr)) * np.exp(-tt / 0.2)
        return 0.35 * crack + 0.12 * buzz
    if kind == "hum":                       # pump motor running
        n = int(1.2 * sr); tt = np.arange(n) / sr
        sig = np.sin(2 * np.pi * 100 * tt) + 0.5 * np.sin(2 * np.pi * 200 * tt) + 0.2 * np.sin(2 * np.pi * 300 * tt)
        return 0.1 * sig * _env2(n, sr, 0.15, 0.3)
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
TANK, TANK_D, TANK_L = (214, 222, 232), (150, 160, 178), (240, 244, 250)
LEG = (120, 134, 156)
ROOF_T = (60, 170, 160)                 # tower roof (teal)
CAV = (30, 40, 60)
WATER, WATER_D, WATER_L = (64, 150, 235), (40, 104, 190), (160, 215, 255)
PIPE, PIPE_D = (128, 138, 156), (84, 94, 112)
GROUND, GROUND_D = (58, 88, 66), (40, 62, 48)
SOIL = (54, 44, 40)
WALL, WALL_D = (236, 218, 190), (196, 176, 148)
ROOF_H = (196, 88, 76)
BRICK, BRICK_D = (178, 96, 72), (136, 70, 52)
WOOD, WOOD_D, WOOD_L = (196, 140, 84), (142, 96, 52), (226, 178, 120)
HILL, HILL_D = (70, 120, 78), (50, 94, 60)
NIGHT = (20, 28, 52)
LIT, DARKWIN = (255, 214, 110), (48, 58, 78)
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

def dots(p, path, t, speed=0.5, n=8, r=8, fill=WATER_L):
    for k in range(n):
        x, y = path_point(path, t * speed / 2 + k / n)
        p.circle(x, y, r, fill=fill)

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

# ---------------- objects ----------------
def water_body(p, x0, y0, x1, y1, t, amp=4.0):
    """Water filling the box, with a gently moving surface."""
    if y1 - y0 < 2 or x1 - x0 < 2: return
    with p.flat():
        p.rect([x0, y0 + amp, x1, y1], fill=WATER)
        pts = [(x0, y1), (x0, y0 + amp)]
        n = max(4, int((x1 - x0) / 14))
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            pts.append((x, y0 + amp * (1 + math.sin(t * 3.2 + x * 0.05))))
        pts.append((x1, y1))
        p.poly(pts, WATER)
        if x1 - x0 > 30:
            p.line([(x0 + 6, y0 + amp + 7), (x1 - 6, y0 + amp + 7)], WATER_L, 3)

def tower(p, cx, ground, tank_bot, t, tw=220, th=140, level=0.78, legs=1.0, morph=0.0, roof=True):
    """Water tower on legs, tank cut away to show the water. Returns the water surface y.
    morph 0->1 squeezes the tank into a thin straw and drops the legs."""
    tw = lerp(tw, 26, morph)
    lw = legs * (1 - morph)
    # legs and bracing
    if lw > 0.02:
        for sgn in (-1, 1):
            top = (cx + sgn * tw * 0.36, tank_bot - 4)
            bot = (cx + sgn * tw * 0.48, ground)
            p.line([top, bot], LEG, 16 * lw)
        n = 4
        for j in range(n):
            ya, yb = lerp(tank_bot, ground, j / n), lerp(tank_bot, ground, (j + 1) / n)
            xa = lerp(tw * 0.36, tw * 0.48, j / n); xb = lerp(tw * 0.36, tw * 0.48, (j + 1) / n)
            p.line([(cx - xa, ya), (cx + xb, yb)], LEG, 6 * lw)
            p.line([(cx + xa, ya), (cx - xb, yb)], LEG, 6 * lw)
    # riser pipe (always full of water)
    rw = lerp(26, 26, morph)
    p.rect([cx - rw / 2, tank_bot - 2, cx + rw / 2, ground], fill=PIPE_D)
    with p.flat():
        p.rect([cx - rw / 2 + 6, tank_bot - 2, cx + rw / 2 - 6, ground], fill=WATER)
    # tank
    x0, x1, y0 = cx - tw / 2, cx + tw / 2, tank_bot - th
    wall = lerp(14, 6, morph)
    p.rr([x0, y0, x1, tank_bot], lerp(26, 10, morph), fill=TANK)
    with p.flat():
        p.rr([x0 + wall, y0 + wall, x1 - wall, tank_bot - wall], lerp(16, 4, morph), fill=CAV)
    surf = tank_bot - wall - (th - 2 * wall) * level
    water_body(p, x0 + wall, surf, x1 - wall, tank_bot - wall, t, amp=lerp(4, 1.5, morph))
    with p.flat():
        p.rect([cx - rw / 2 + 6, tank_bot - wall - 2, cx + rw / 2 - 6, tank_bot + 2], fill=WATER)
    if roof:
        rh = lerp(54, 14, morph)
        p.poly([(x0 - 10 * (1 - morph), y0 + 6), (cx, y0 - rh), (x1 + 10 * (1 - morph), y0 + 6)], ROOF_T)
        if morph < 0.5:
            p.circle(cx, y0 - rh - 6, 7 * (1 - morph), fill=ROOF_T)
    return surf

def house(p, x0, base, w=150, h=120, lit=True, roof=ROOF_H, wall=WALL, sleepy=0.0, t=0.0):
    p.rect([x0, base - h, x0 + w, base], fill=wall)
    p.poly([(x0 - 14, base - h + 2), (x0 + w / 2, base - h - w * 0.45), (x0 + w + 14, base - h + 2)], roof)
    p.rr([x0 + w * 0.40, base - 56, x0 + w * 0.60, base], 6, fill=WALL_D)
    win = LIT if lit else DARKWIN
    p.rr([x0 + 16, base - h + 22, x0 + 48, base - h + 54], 5, fill=win)
    p.rr([x0 + w - 48, base - h + 22, x0 + w - 16, base - h + 54], 5, fill=win)
    if sleepy > 0.05:
        for j in range(3):
            u = ((t * 0.6 + j / 3) % 1.0)
            p.text((x0 + w * 0.6 + 40 * u, base - h - w * 0.45 - 10 - 70 * u), "z", f2("anton", max(2, int((22 + 16 * u) * sleepy))), WHITE)

def tap(p, x, y, side=1):
    """Small outdoor tap on a wall at (x, y), spout pointing `side`."""
    p.rr([x - 6, y - 16, x + 6, y + 16], 4, fill=PIPE)
    p.rect([x, y - 7, x + side * 28, y + 5], fill=PIPE)
    p.rect([x + side * 22, y - 2, x + side * 32, y + 12], fill=PIPE_D)
    p.rr([x + side * 2, y - 30, x + side * 20, y - 20], 4, fill=RED)

def jet(p, x, y, strength, t, side=1, drop=80, seed=0):
    """Stream of water from a spout at (x, y); throw grows with strength."""
    if strength <= 0.02: return
    throw = 18 + 150 * strength
    pts = [(x + side * throw * u, y + drop * u * u) for u in [i / 14 for i in range(15)]]
    p.line(pts, WATER, 6 + 8 * strength)
    p.line(pts[:10], WATER_L, 3)
    for k in range(5):
        u = ((t * (1.6 + strength) + k / 5 + seed * 0.13) % 1.0)
        p.circle(x + side * throw * u, y + drop * u * u, 4 + 3 * strength, fill=WATER_L)
    ex, ey = pts[-1]
    for k in range(3):
        u = ((t * 2.2 + k / 3 + seed * 0.3) % 1.0)
        p.circle(ex + side * (k - 1) * 12 * u, ey - 14 * math.sin(u * math.pi), 4 * (1 - u) + 1, fill=WATER_L)

def drip(p, x, y, t, seed=0):
    u = ((t * 0.9 + seed * 0.37) % 1.0)
    p.circle(x, y + 4 + 60 * u * u, 6 * (1 - 0.4 * u), fill=WATER_L)

def gauge(p, cx, cy, r, val, t, label=None):
    val = clamp(val)
    p.circle(cx, cy, r + 10, fill=PIPE_D)
    p.circle(cx, cy, r, fill=WHITE)
    p.arc([cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14], 135, 270, GREEN, 9)
    p.arc([cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14], 270, 360, YEL, 9)
    p.arc([cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14], 0, 45, RED, 9)
    a = math.radians(135 + 270 * val + 1.5 * math.sin(t * 9))
    p.line([(cx, cy), (cx + (r - 22) * math.cos(a), cy + (r - 22) * math.sin(a))], INK, 7)
    p.circle(cx, cy, 9, fill=INK)
    p.rect([cx - 10, cy + r + 6, cx + 10, cy + r + 34], fill=PIPE_D)
    if label:
        p.text((cx, cy + r * 0.52), label, f2("dm", max(10, int(r * 0.24))), INK)

def pump(p, cx, cy, s, t, on=True, broken=0.0):
    """Pump: a motor box with a spinning impeller window."""
    p.rr([cx - 70 * s, cy - 50 * s, cx + 70 * s, cy + 50 * s], 16 * s, fill=(90, 110, 140))
    p.circle(cx - 18 * s, cy, 36 * s, fill=CAV)
    ang = t * 9 if on else 0.4
    for k in range(4):
        a = ang + k * math.pi / 2
        p.line([(cx - 18 * s, cy), (cx - 18 * s + 30 * s * math.cos(a), cy + 30 * s * math.sin(a))], WATER_L if on else MUTED, 7 * s)
    p.circle(cx - 18 * s, cy, 8 * s, fill=WHITE)
    p.rr([cx + 28 * s, cy - 30 * s, cx + 58 * s, cy + 30 * s], 6 * s, fill=(70, 86, 110))
    p.circle(cx + 43 * s, cy - 14 * s, 7 * s, fill=GREEN if on else RED)

def bolt(p, cx, cy, s, fill=YEL):
    p.poly([(cx + 6 * s, cy - 50 * s), (cx - 26 * s, cy + 6 * s), (cx - 2 * s, cy + 6 * s), (cx - 10 * s, cy + 50 * s),
            (cx + 26 * s, cy - 8 * s), (cx + 2 * s, cy - 8 * s)], fill)

def moon(p, cx, cy, r, bg):
    p.circle(cx, cy, r, fill=(240, 236, 210))
    p.circle(cx + r * 0.45, cy - r * 0.25, r * 0.9, fill=bg)

def sun(p, cx, cy, r, t):
    for k in range(10):
        a = k * math.pi / 5 + t * 0.6
        p.line([(cx + (r + 8) * math.cos(a), cy + (r + 8) * math.sin(a)), (cx + (r + 24) * math.cos(a), cy + (r + 24) * math.sin(a))], YEL, 6)
    p.circle(cx, cy, r, fill=YEL)

def barrel(p, cx, base, s, t=0.0, level=None):
    """New York style wooden roof tank on short steel legs, with a cone lid."""
    w, h = 120 * s, 110 * s
    for sgn in (-1, 1):
        p.line([(cx + sgn * w * 0.32, base - 34 * s), (cx + sgn * w * 0.42, base)], LEG, 8 * s)
    p.rect([cx - w * 0.5, base - 40 * s, cx + w * 0.5, base - 32 * s], fill=LEG)
    y0, y1 = base - 40 * s - h, base - 40 * s
    p.rr([cx - w / 2, y0, cx + w / 2, y1], 10 * s, fill=WOOD)
    for k in range(1, 6):
        x = cx - w / 2 + w * k / 6
        p.line([(x, y0 + 4 * s), (x, y1 - 4 * s)], WOOD_D, 2.5 * s)
    for k in range(3):
        y = lerp(y0 + 16 * s, y1 - 14 * s, k / 2)
        p.line([(cx - w / 2 - 2 * s, y), (cx + w / 2 + 2 * s, y)], (70, 70, 80), 5 * s)
    p.poly([(cx - w / 2 - 8 * s, y0 + 4 * s), (cx, y0 - 46 * s), (cx + w / 2 + 8 * s, y0 + 4 * s)], WOOD_D)
    p.circle(cx, y0 - 50 * s, 6 * s, fill=WOOD_D)
    return y0, y1

def skyscraper(p, x0, x1, base, floors, fh, t, taps=None, col=BRICK, lit=True):
    top = base - floors * fh
    p.rect([x0, top, x1, base], fill=col)
    for f in range(floors):
        y = base - (f + 1) * fh
        p.line([(x0, y), (x1, y)], BRICK_D, 3)
        for j in range(3):
            wx = x0 + 26 + j * (x1 - x0 - 52) / 2.6
            p.rr([wx, y + fh * 0.22, wx + 34, y + fh * 0.72], 4, fill=LIT if lit else DARKWIN)
    return top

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
QTEXT = "IS THERE A WATER TOWER NEAR YOU?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 130, TOP, kq, t, sc0=0.34)
        pill(p, 585, TOP, QTEXT, kq, bg=WHITE, size=34)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: raise the tower, then squeeze it into a straw ----------------
G1 = 1078                                   # ground line
HOUSES1 = [(540, 120), (830, 120)]          # (x0, width); taps on the left wall, jets point left
TAPY1 = G1 - 46

def tank_bottom1(t):
    a0 = 0.15
    return lerp(930, 640, eio(prog(t, a0 + 0.1, a0 + 1.6)))

@V.scene(0, 1)
def hook(p, t, L):
    a0, e0 = L(0); a1, e1 = L(1)
    p10, p11, p12, p13, p14 = (P(1, k) for k in range(5))
    tb = tank_bottom1(t)
    m = eio(prog(t, p12, p12 + 1.0))                          # squeeze into a straw
    th = lerp(150, 150, m)
    tw = lerp(230, 230 * 0.6, eio(prog(t, p11 + 0.1, p11 + 0.9)))   # "not how much water"
    # ground and the main pipe
    with p.flat():
        p.rect([60, G1, 1000, 1150], fill=GROUND)
        p.rect([60, G1, 1000, G1 + 10], fill=GROUND_D)
    cx = 255
    p.line([(cx, G1), (cx, 1118), (980, 1118)], PIPE_D, 18)
    p.line([(cx, G1), (cx, 1118), (980, 1118)], WATER, 8)
    path = [(cx, G1 - 10), (cx, 1118), (980, 1118)]
    dots(p, path, t, speed=0.7, n=10, r=5)
    surf = tower(p, cx, G1, tb, t, tw=tw, th=th, level=0.8, morph=m)
    # houses with taps
    strength = clamp((TAPY1 - surf) / 560)
    for k, (x0, w) in enumerate(HOUSES1):
        tx = x0 - 6
        p.line([(tx, 1118), (tx, TAPY1 + 14)], PIPE_D, 12)
        house(p, x0, G1, w=w, h=128)
        tap(p, tx, TAPY1, -1)
        jet(p, tx - 32, TAPY1 + 6, strength * 0.82, t, -1, drop=G1 - TAPY1 - 10, seed=k)
    # pressure gauge on the right house's pipe
    gauge(p, 880, 640, 78, strength * 0.95, t, "PRESSURE")
    # the height marker
    kh = prog(t, a0 + 0.2, a0 + 0.6)
    if kh > 0:
        hx = lerp(cx - 150, cx - 90, m)
        p.arrow((hx, G1 - 4), (hx, surf + 18), YEL, 8, 26)
        p.arrow((hx, surf + 18), (hx, G1 - 4), YEL, 8, 26)
    kl = prog(t, p10, p10 + 0.5)
    if kl > 0:
        dashed(p, (cx - tw / 2 - 30, surf), (lerp(cx - tw / 2 - 30, 1000, eo(kl)), surf), YEL, 5, phase=t * 40)
        pill(p, 650, surf - 40, "ONLY THE HEIGHT COUNTS", kl * (1 - prog(t, p12 - 0.2, p12)), bg=YEL, size=34)
    # hook pill
    kk = bump(t, a0 + 1.3, a0 + 1.6, ASK[0] - 0.3, ASK[0] - 0.05)
    if kk > 0:
        pill(p, 640, 470, "HIGHER = STRONGER", kk, bg=YEL, size=44)
    # "not how much water": less water, same reading
    kw = bump(t, p11 + 0.3, p11 + 0.6, p12 - 0.2, p12)
    if kw > 0:
        pill(p, 640, 785, "LESS WATER, SAME PUSH", kw, bg=WHITE, size=32)
    ks = bump(t, p12 + 0.5, p12 + 0.8, e1 + 0.5, e1 + 0.9)
    if ks > 0:
        pill(p, 480, surf + 120, "THIN AS A STRAW", ks, bg=WHITE, size=32)
        p.arrow((420, surf + 150), (cx + 24, surf + 200), WHITE, 6, 20)
    kj = prog(t, p14, p14 + 0.35)
    if kj > 0:
        pill(p, 640, 785, "JUST AS HARD", kj, bg=GREEN, size=40)
        tick(p, 880, 800, 30, prog(t, p14 + 0.3, p14 + 0.6))
    early_asks(p, t)

# ---------------- scene 2: gravity, not a pump ----------------
@V.scene(2)
def gravity(p, t, L):
    a2, e2 = L(2)
    p20, p21, p22, p23 = (P(2, k) for k in range(4))
    k0 = eo(prog(t, a2 - 0.3, a2 + 0.3))
    # the water column: tank on top of a pipe, cut away, in 8 slices
    x0, x1 = 300, 470
    ytop, ybot = 470, 1080
    G = 1080
    with p.flat():
        p.rect([60, G, 1000, 1150], fill=GROUND)
    p.rr([x0 - 16, ytop - 16, x1 + 16, ybot + 4], 20, fill=TANK)
    with p.flat():
        p.rect([x0, ytop, x1, ybot - 10], fill=CAV)
    n = 8
    sh = (ybot - 10 - (ytop + 30)) / n
    lit = prog(t, p23, p23 + 2.4) * n                     # slices light up, top to bottom
    for j in range(n):
        ya = ytop + 30 + j * sh
        on = clamp(lit - j)
        col = mix(WATER, mix(WATER_L, WHITE, 0.15), 0.55 * on * (1 - prog(t, p23 + 2.4 + 0.3 * j, p23 + 3.2 + 0.3 * j)) + 0.0)
        with p.flat():
            p.rect([x0, ya, x1, ya + sh - 3], fill=col)
    water_body(p, x0, ytop + 24, x1, ytop + 34, t, amp=3)
    # down arrows growing with depth
    for j in range(n):
        on = clamp(lit - j)
        if on <= 0: continue
        ya = ytop + 30 + (j + 0.5) * sh
        ln = 14 + 4.2 * j
        p.arrow((x1 + 46, ya - ln / 2), (x1 + 46, ya + ln / 2), YEL, 4 + 1.2 * j, 12 + 2 * j)
    # outlet pipe to a big tap on the right
    py = ybot - 40
    p.line([(x1, py), (800, py)], PIPE_D, 30)
    p.line([(x1, py), (800, py)], WATER, 16)
    dots(p, [(x1, py), (800, py)], t, speed=0.9, n=7, r=6)
    p.rr([780, py - 40, 830, py + 40], 10, fill=PIPE)
    p.rect([830, py - 16, 900, py + 12], fill=PIPE)
    p.rr([800, py - 70, 816, py - 40], 4, fill=PIPE_D)
    p.rr([778, py - 82, 838, py - 66], 6, fill=RED)
    jet(p, 904, py, 0.5, t, 1, drop=G - py - 4, seed=3)
    # pressure bar on the left, more push lower down
    kb = prog(t, p23 + 0.2, p23 + 2.4)
    if kb > 0:
        bx0, bx1 = 150, 196
        p.rr([bx0 - 6, ytop + 24, bx1 + 6, ybot - 4], 12, fill=SLATE)
        hh = (ybot - 10 - (ytop + 30)) * kb
        for j in range(int(hh / 6)):
            y = ytop + 30 + j * 6
            u = (y - ytop) / (ybot - ytop)
            p.rect([bx0, y, bx1, y + 6], fill=mix(GREEN, RED, u))
        p.text((bx0 + 23, ytop + 2), "PUSH", f2("anton", 34), WHITE)
        pill(p, 760, 900, "MOST PUSH AT THE BOTTOM", prog(t, p23 + 2.4, p23 + 2.8), bg=YEL, size=28)
    # no pump
    kp = prog(t, p21 - 0.2, p21 + 0.2)
    if kp > 0:
        s = eback(kp)
        pump(p, 660, 760, 0.95 * s, t, on=False)
        cross(p, 660, 760, 62, prog(t, p21 + 0.2, p21 + 0.45), t - p21 - 0.2)
        pill(p, 660, 640, "NO PUMP NEEDED", kp * (1 - prog(t, p23 + 2.2, p23 + 2.5)), bg=WHITE, size=34)
    # gravity
    kg = prog(t, p22 - 0.1, p22 + 0.3)
    if kg > 0:
        gx = 385
        p.arrow((gx, 560), (gx, 560 + 180 * eo(kg)), WHITE, 14, 40)
        pill(p, gx, 520, "GRAVITY", kg, bg=YEL, size=40)
    early_asks(p, t)

# ---------------- scene 3: legs or a hill ----------------
@V.scene(3)
def legs_or_hill(p, t, L):
    a3, e3 = L(3)
    p30, p31, p32 = (P(3, k) for k in range(3))
    G = 1080
    with p.flat():
        p.rect([60, G, 1000, 1150], fill=GROUND)
    # hill rises on the right
    kh = eio(prog(t, p31 - 0.1, p31 + 0.7))
    hill_top = lerp(G, 760, kh)
    surf_h = hill_top + 6 - 108 + 18
    with p.flat():
        p.poly([(560, G), (700, lerp(G, 830, kh)), (830, hill_top), (930, lerp(G, 800, kh)), (1000, lerp(G, 860, kh)), (1000, G)], HILL)
    if kh > 0.05:
        ty = hill_top + 6
        p.rr([760, ty - 120, 900, ty], 16, fill=TANK)
        with p.flat():
            p.rr([772, ty - 108, 888, ty - 12], 10, fill=CAV)
        surf_h = ty - 108 + 18
        water_body(p, 772, surf_h, 888, ty - 12, t)
        p.poly([(752, ty - 116), (830, ty - 156), (908, ty - 116)], ROOF_T)
        pill(p, 830, ty - 210, "ON A HILL", prog(t, p31 + 0.3, p31 + 0.6), bg=WHITE, size=34)
    # tower on legs on the left
    kt = eback(prog(t, a3 - 0.3, a3 + 0.3))
    tb = lerp(G, 620, eio(prog(t, p30 + 0.4, p30 + 1.2)))
    surf = tower(p, 210, G, tb, t, tw=200 * max(0.01, kt), th=130, level=0.8)
    pill(p, 210, 420, "TALL LEGS", prog(t, p30 + 0.9, p30 + 1.2), bg=WHITE, size=34)
    # houses in the valley
    hs = [(330, 110), (470, 110), (610, 110)]
    for k, (x0, w) in enumerate(hs):
        kb = eback(prog(t, a3 + 0.1 * k, a3 + 0.1 * k + 0.4))
        if kb <= 0: continue
        house(p, x0, G, w=w * kb, h=92 * kb)
    # level lines above every home
    kl = prog(t, p32, p32 + 0.8)
    if kl > 0:
        dashed(p, (310, surf), (lerp(310, 1000, eo(kl)), surf), YEL, 5, phase=t * 40)
        if kh > 0.05:
            dashed(p, (750, surf_h), (lerp(750, 330, eo(kl)), surf_h), YEL, 5, phase=-t * 40)
        for k, (x0, w) in enumerate(hs):
            kt2 = prog(t, p32 + 0.8 + 0.25 * k, p32 + 1.1 + 0.25 * k)
            roof_y = G - 92 - w * 0.45
            if kt2 > 0:
                p.arrow((x0 + w / 2, roof_y - 12), (x0 + w / 2, lerp(roof_y - 12, surf + 26, eo(kt2))), WATER_L, 6, 20)
                tick(p, x0 + w / 2, G - 46, 24, prog(t, p32 + 1.1 + 0.25 * k, p32 + 1.4 + 0.25 * k))
        pill(p, 600, 470, "WATER ABOVE EVERY HOME", prog(t, p32 + 0.4, p32 + 0.8), bg=YEL, size=34)

# ---------------- scene 4: a store, filled at night, drained in the rush ----------------
def demand(h):
    """Illustrative water use over the day (0..24 h), 0..1."""
    base = 0.14
    v = base + 0.86 * math.exp(-((h - 7.6) / 1.15) ** 2) + 0.34 * math.exp(-((h - 13) / 3.0) ** 2) \
        + 0.5 * math.exp(-((h - 19.2) / 1.6) ** 2)
    return min(1.0, v)

PUMP_LVL = 0.42

def cursor_h(t):
    p42, p43 = P(4, 2), P(4, 3)
    p50, p53, p54 = P(5, 0), P(5, 3), P(5, 4)
    if t < p42: return 0.0
    if t < p50: return lerp(0.0, 5.0, eio(prog(t, p42, p50 - 0.2)))
    if t < p54: return lerp(5.0, 9.0, eio(prog(t, p50, p54 - 0.2)))
    return lerp(9.0, 24.0, eio(prog(t, p54, p54 + 2.2)))

def tank_level4(t):
    h = cursor_h(t)
    p42 = P(4, 2)
    if t < p42: return 0.45
    if h <= 5.0: return lerp(0.45, 0.95, h / 5.0)
    if h <= 9.0: return lerp(0.95, 0.38, (h - 5.0) / 4.0)
    return lerp(0.38, 0.62, (h - 9.0) / 15.0)

@V.scene(4, 5)
def store(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5)
    p40, p41, p42, p43 = (P(4, k) for k in range(4))
    p50, p51, p52, p53, p54, p55 = (P(5, k) for k in range(6))
    h = cursor_h(t)
    night = prog(t, p42, p42 + 0.4) * (1 - prog(h, 5.0, 6.5))
    # ---- bottom: pump -> tank -> house ----
    G = 1110
    with p.flat():
        p.rect([60, G, 1000, 1150], fill=GROUND)
    lvl = tank_level4(t)
    # pipes (underground): pump -> tower -> house
    PY = G + 20
    p.line([(225, G - 40), (250, G - 40), (250, PY), (485, PY), (485, G)], PIPE_D, 16)
    p.line([(485, PY), (875, PY), (875, G - 10)], PIPE_D, 16)
    pumping = (t >= p42 and h < 5.2) or t >= p54
    pump(p, 160, G - 56, 0.9, t, on=True)
    if pumping:
        dots(p, [(225, G - 40), (250, G - 40), (250, PY), (485, PY), (485, G - 4)], t, speed=1.0, n=7, r=5)
    tower(p, 485, G, 1040, t, tw=290, th=170, level=lvl, legs=1.0)
    # ---- the house: asleep, then busy ----
    busy = prog(t, p50, p50 + 0.4)
    house(p, 800, G, w=150, h=110, lit=busy > 0.5 or t < p42, sleepy=night, t=t)
    if busy > 0:
        dots(p, [(485, PY), (875, PY), (875, G - 10)], t, speed=1.4, n=6, r=5)
    # ---- before the chart: why so big? a store ----
    kq = bump(t, a4 - 0.2, a4 + 0.2, p42 - 0.2, p42 + 0.1)
    if kq > 0:
        pill(p, 485, 640, "WHY SO BIG?", kq, bg=WHITE, size=52)
        q = prog(t, a4, a4 + 0.5)
        for sgn in (-1, 1):
            p.arrow((485 + sgn * 160, 955), (485 + sgn * (215 + 12 * pulse(t, 0.6)), 955), YEL, 8, 24)
        ks = bump(t, p41, p41 + 0.3, p42 - 0.2, p42 + 0.1)
        if ks > 0:
            pill(p, 485, 520, "IT'S A STORE", ks, bg=YEL, size=52)
    # ---- the chart: a day of water use ----
    kc = prog(t, p42 - 0.1, p42 + 0.35)
    if kc > 0:
        cx0, cx1, cy0, cy1 = 110, 970, 440, 740
        sl = 1 - eo(kc)
        dy = -60 * sl
        bg = mix(SLATE, NIGHT, night)
        with p.flat():
            p.rr([cx0 - 20, cy0 - 20 + dy, cx1 + 20, cy1 + 60 + dy], 26, fill=bg)
        gx0, gx1, gy0, gy1 = cx0 + 20, cx1 - 20, cy0 + 70 + dy, cy1 - 10 + dy
        X = lambda hh: gx0 + (gx1 - gx0) * hh / 24
        Y = lambda v: gy1 - (gy1 - gy0) * v
        # axis labels
        for hh, lab in ((0, "MIDNIGHT"), (6, "6AM"), (12, "NOON"), (18, "6PM")):
            p.line([(X(hh), gy1), (X(hh), gy1 + 10)], MUTED, 3)
            p.text((X(hh) + (8 if hh == 0 else 0), gy1 + 34), lab, f2("dm", 22), MUTED, anchor="lm" if hh == 0 else "mm")
        p.text((gx0, cy0 + 18 + dy), "WATER USE", f2("anton", 34), WHITE, anchor="lm")
        # sky icon
        if night > 0.05:
            moon(p, gx1 - 40, cy0 + 26 + dy, 24 * night, bg)
        if h > 5.2:
            ks2 = prog(h, 5.2, 7.0)
            sun(p, gx1 - 40, cy0 + 30 + dy + 20 * (1 - ks2), 20 * ks2, t)
        # shading after "makes up the difference"
        kd = prog(t, p54, p54 + 0.5)
        hs = [i * 0.1 for i in range(int(h * 10) + 1)]
        if kd > 0 and len(hs) > 1:
            for i in range(len(hs) - 1):
                h0, h1 = hs[i], hs[i + 1]
                v0, v1 = demand(h0), demand(h1)
                if v0 > PUMP_LVL or v1 > PUMP_LVL:
                    p.poly([(X(h0), Y(PUMP_LVL)), (X(h0), Y(max(v0, PUMP_LVL))), (X(h1), Y(max(v1, PUMP_LVL))), (X(h1), Y(PUMP_LVL))],
                           mix(bg, WATER, 0.75 * kd))
                if (v0 < PUMP_LVL or v1 < PUMP_LVL) and h0 < 5.6:
                    p.poly([(X(h0), Y(PUMP_LVL)), (X(h0), Y(min(v0, PUMP_LVL))), (X(h1), Y(min(v1, PUMP_LVL))), (X(h1), Y(PUMP_LVL))],
                           mix(bg, GREEN, 0.55 * kd))
        # pump line (steady)
        kpl = prog(t, p42 + 0.2, p42 + 0.6)
        if kpl > 0:
            dashed(p, (gx0, Y(PUMP_LVL)), (lerp(gx0, gx1, eo(kpl)), Y(PUMP_LVL)), GREEN, 5, phase=t * 30)
            p.text((gx1 - 4, Y(PUMP_LVL) - 22), "PUMPS", f2("anton", 28), GREEN, anchor="rm")
        # demand curve up to the cursor
        pts = [(X(hh), Y(demand(hh))) for hh in hs]
        if len(pts) > 1:
            p.line(pts, WHITE, 7)
        p.circle(X(h), Y(demand(h)), 11, fill=YEL)
        p.line([(X(h), gy0 - 6), (X(h), gy1)], (255, 255, 255), 2)
        # labels on the chart
        kn = bump(t, p42 + 0.4, p42 + 0.7, p50 - 0.2, p50)
        if kn > 0:
            pill(p, X(3.6), Y(0.62), "REFILL AT NIGHT", kn, bg=GREEN, size=26)
        kr = prog(t, p50 + 0.2, p50 + 0.5)
        if kr > 0:
            pill(p, X(12.5), Y(0.98), "MORNING RUSH", kr * (1 - prog(t, p54 - 0.1, p54 + 0.2)), bg=YEL, size=30)
        icons = (("SHOWERS", p51), ("TEETH", p52), ("COFFEE", p53))
        for j, (lab, tp) in enumerate(icons):
            ki = bump(t, tp - 0.05, tp + 0.2, p54 - 0.1, p54 + 0.2)
            if ki > 0:
                pill(p, X(15.2) + j * 0, Y(0.74) + j * 52, lab, ki, bg=WHITE, size=26)
        if kd > 0:
            pill(p, X(13.6), Y(0.78), "FROM THE TOWER", kd, bg=WATER_L, size=28)
        kx = prog(t, p55 + 0.4, p55 + 0.8)
        if kx > 0:
            dashed(p, (gx0, Y(1.0)), (gx1, Y(1.0)), RED, 4, phase=t * 20)
            p.text((X(13.6), Y(1.0) - 22), "RUSH-SIZED PUMPS", f2("anton", 28), RED)
            cross(p, X(13.6) + 140, Y(1.0) - 22, 16, prog(t, p55 + 0.8, p55 + 1.1))
            tick(p, gx1 - 150, Y(PUMP_LVL) - 22, 18, prog(t, p55 + 1.2, p55 + 1.5))
    # tank level label on the tank
    if t >= p42:
        kl = prog(t, p42, p42 + 0.3)
        p.text((485, 960), f"{int(round(lvl * 100))}% FULL", f2("anton", int(36 * eback(kl)) + 1), WHITE)

# ---------------- scene 5: power cut ----------------
@V.scene(6)
def power_cut(p, t, L):
    a6, e6 = L(6)
    p60, p61, p62 = (P(6, k) for k in range(3))
    G = 1090
    cut = prog(t, p60 + 0.5, p60 + 0.7)
    with p.flat():
        p.rect([60, G, 1000, 1150], fill=GROUND)
    # power pole and cable to the pump house
    p.rect([918, 520, 934, G], fill=WOOD_D)
    p.rect([880, 540, 972, 554], fill=WOOD_D)
    cab_end = (560, 930)
    if cut < 1:
        p.line([(926, 548), (760, 640), cab_end], (168, 172, 182), 6)
        p.circle(926, 548, 8, fill=(168, 172, 182))
    else:
        sag = 30 * math.sin(min(1.0, (t - p60 - 0.7) * 3))
        p.line([(926, 548), (790, 640 + sag), (770, 700 + sag)], (168, 172, 182), 6)
        p.line([cab_end, (640, 860), (660, 840)], (168, 172, 182), 6)
        if t < p60 + 1.6:
            for k in range(6):
                a = k * 1.05 + t * 20
                r = 20 + 30 * ((t * 5 + k * 0.3) % 1.0)
                p.line([(770, 700), (770 + r * math.cos(a), 700 + r * math.sin(a))], YEL, 4)
    # pump house
    p.rect([420, 930, 620, G], fill=WALL_D)
    p.poly([(406, 934), (520, 880), (634, 934)], SLATE_L)
    pump(p, 520, 1020, 0.72, t, on=cut < 1)
    bolt(p, 760, 600, 0.9 * eback(prog(t, p60 - 0.2, p60 + 0.2)) * (1 - prog(t, p61, p61 + 0.4)), fill=YEL)
    pill(p, 690, 470, "POWER CUT", bump(t, p60 + 0.5, p60 + 0.8, p61 - 0.1, p61 + 0.15), bg=RED, fg=WHITE, size=44)
    if cut > 0:
        cross(p, 520, 1020, 44, prog(t, p60 + 0.7, p60 + 0.95), t - p60 - 0.7)
    # tower still feeding the street
    lvl = lerp(0.85, 0.55, prog(t, p61, e6 + 0.3))
    surf = tower(p, 220, G, 650, t, tw=230, th=150, level=lvl)
    p.line([(220, G), (220, 1126), (980, 1126)], PIPE_D, 16)
    p.line([(220, G), (220, 1126), (980, 1126)], WATER, 6)
    dots(p, [(220, G - 6), (220, 1126), (980, 1126)], t, speed=0.8, n=9, r=5)
    # a house: lights out, tap still running
    hx = 680
    p.line([(hx + 156, 1126), (hx + 156, G - 40)], PIPE_D, 10)
    house(p, hx, G, w=150, h=120, lit=cut < 1)
    tap(p, hx + 156, G - 50, 1)
    jet(p, hx + 188, G - 44, 0.55, t, 1, drop=36, seed=2)
    ks = prog(t, p61 + 0.2, p61 + 0.5)
    if ks > 0:
        pill(p, 690, 470, "STILL FLOWING", ks * (1 - prog(t, p62 - 0.3, p62 - 0.05)), bg=WATER_L, size=44)
        tick(p, 930, 975, 30, prog(t, p61 + 0.5, p61 + 0.8))
        # hourglass for "for a while"
        hx2, hy2 = 700, 640
        kh = prog(t, p61 + 0.8, p61 + 1.1) * (1 - prog(t, p62 - 0.1, p62 + 0.2))
        if kh > 0:
            s = eback(kh)
            p.rr([hx2 - 40 * s, hy2 - 54 * s, hx2 + 40 * s, hy2 - 44 * s], 4, fill=WOOD)
            p.rr([hx2 - 40 * s, hy2 + 44 * s, hx2 + 40 * s, hy2 + 54 * s], 4, fill=WOOD)
            p.poly([(hx2 - 30 * s, hy2 - 44 * s), (hx2 + 30 * s, hy2 - 44 * s), (hx2, hy2)], (96, 116, 148))
            p.poly([(hx2 - 30 * s, hy2 + 44 * s), (hx2 + 30 * s, hy2 + 44 * s), (hx2, hy2)], (96, 116, 148))
            fill_u = prog(t, p61 + 1.1, p62 + 1.0)
            p.poly([(hx2 - 30 * s * (1 - fill_u), hy2 - 44 * s * (1 - fill_u)), (hx2 + 30 * s * (1 - fill_u), hy2 - 44 * s * (1 - fill_u)), (hx2, hy2)], WATER)
            p.poly([(hx2 - 30 * s * fill_u, hy2 + 44 * s - 44 * s * fill_u + 0.01), (hx2 + 30 * s * fill_u, hy2 + 44 * s - 44 * s * fill_u + 0.01),
                    (hx2 + 30 * s, hy2 + 44 * s), (hx2 - 30 * s, hy2 + 44 * s)], WATER)
            p.text((hx2 - 60 * s, hy2), "FOR A WHILE", f2("anton", int(34 * s) + 1), WHITE, anchor="rm")
    kg = prog(t, p62, p62 + 0.35)
    if kg > 0:
        p.arrow((220, surf - 130), (220, surf - 130 + 110 * eo(kg)), WHITE, 12, 34)
        pill(p, 640, 470, "GRAVITY NEEDS NO POWER", kg, bg=YEL, size=38)

# ---------------- scene 6: taller than the tower, so a tank on the roof ----------------
G6, FH6, NF6 = 1100, 58, 9
BX0, BX1 = 560, 800

@V.scene(7, 8)
def new_york(p, t, L):
    a7, e7 = L(7); a8, e8 = L(8)
    p70, p71, p72 = (P(7, k) for k in range(3))
    p80, p81 = P(8, 0), P(8, 1)
    with p.flat():
        p.rect([60, G6, 1000, 1150], fill=GROUND)
    # the town tower on the left, with its level line (it leaves for the skyline at the end)
    tgo = eio(prog(t, p81 - 0.1, p81 + 0.5))
    tcx = 190 - 420 * tgo
    surf = tower(p, tcx, G6, 820, t, tw=200, th=130, level=0.8) if tgo < 1 else 724
    # the building grows floor by floor
    kb = prog(t, a7 - 0.2, a7 + 1.6)
    floors = max(1, int(math.ceil(NF6 * eo(kb))))
    top = skyscraper(p, BX0, BX1, G6, floors, FH6, t)
    roof = G6 - NF6 * FH6
    # main from the town tower to the building
    if tgo < 1:
        p.line([(tcx, G6), (tcx, 1130), (BX0 + 12, 1130), (BX0 + 12, G6 - 20)], PIPE_D, 14)
        dots(p, [(tcx, G6 - 6), (tcx, 1130), (BX0 + 12, 1130)], t, speed=0.8, n=7, r=5)
    kl = prog(t, a7 + 0.2, a7 + 0.8)
    if kl > 0 and t < p80:
        dashed(p, (300, surf), (lerp(300, 1000, eo(kl)), surf), YEL, 5, phase=t * 40)
        pill(p, 428, surf - 46, "ITS OWN LEVEL", kl * (1 - prog(t, p71 - 0.1, p71 + 0.2)), bg=YEL, size=28)
    # town-tower supply: floors below the line run, floors above stay dry
    roof_tank = prog(t, WT(7, 25) - 0.3, WT(7, 25) + 0.2)
    down = prog(t, p80 + 0.3, p80 + 2.2) * NF6               # floors fed from the roof tank, top down
    for f in range(floors):
        yc = G6 - (f + 0.5) * FH6
        tx = BX1 + 8
        p.rr([tx - 5, yc - 12, tx + 5, yc + 12], 3, fill=PIPE)
        p.rect([tx, yc - 5, tx + 20, yc + 4], fill=PIPE)
        fed_town = yc > surf + 40
        fed_roof = clamp(down - (NF6 - 1 - f)) > 0
        if t < p80:
            if fed_town and kl > 0:
                jet(p, tx + 22, yc, 0.22, t, 1, drop=24, seed=f)
            elif kl > 0.6:
                drip(p, tx + 20, yc + 4, t, seed=f)
                cross(p, tx + 70, yc, 15, prog(t, a7 + 1.0 + 0.1 * f, a7 + 1.3 + 0.1 * f))
        else:
            if fed_roof:
                jet(p, tx + 22, yc, 0.3, t, 1, drop=24, seed=f)
                tick(p, tx + 90, yc, 15, prog(t, p80 + 0.3 + (NF6 - 1 - f) * 0.21, p80 + 0.6 + (NF6 - 1 - f) * 0.21))
            else:
                drip(p, tx + 20, yc + 4, t, seed=f)
    # New York: pump in the basement, wooden tank on the roof
    kny = prog(t, p71, p71 + 0.3)
    if kny > 0:
        pill(p, 680, 440, "NEW YORK", kny * (1 - prog(t, WT(7, 18) - 0.2, WT(7, 18))), bg=WHITE, size=40)
    k6 = prog(t, WT(7, 18), WT(7, 18) + 0.3)
    if k6 > 0:
        pill(p, 400, 600, "OVER 6 FLOORS", k6 * (1 - prog(t, WT(7, 25) - 0.2, WT(7, 25))), bg=WHITE, size=32)
        p.line([(BX0 - 20, G6 - 6 * FH6), (BX0 - 6, G6 - 6 * FH6)], YEL, 6)
    if roof_tank > 0:
        drop_y = lerp(roof - 300, roof, eo(roof_tank))
        by0, by1 = barrel(p, (BX0 + BX1) / 2, drop_y, 1.1, t)
        if roof_tank >= 1:
            pill(p, 400, by0 + 20, "WOODEN TANK", prog(t, WT(7, 25) + 0.3, WT(7, 25) + 0.6) * (1 - prog(t, p81 - 0.2, p81)), bg=WOOD_L, size=34)
    # pump in the basement pushing water up the riser
    kp = prog(t, WT(7, 20) - 0.2, WT(7, 20) + 0.2)
    if kp > 0:
        rx = BX0 + 12
        pump(p, rx + 40, G6 - 40, 0.42 * eback(kp), t, on=True)
        p.line([(rx, G6 - 60), (rx, roof - 44)], PIPE_D, 10)
        if t < p80 + 2.5:
            dots(p, [(rx, G6 - 60), (rx, roof - 44)], t, speed=1.0, n=7, r=5, fill=WATER_L)
    # gravity back down to every floor
    kd = prog(t, p80, p80 + 0.3)
    if kd > 0:
        dx = BX1 - 22
        p.line([(dx, roof - 44), (dx, G6 - 20)], PIPE_D, 10)
        dots(p, [(dx, roof - 44), (dx, G6 - 20)], t, speed=1.0, n=7, r=5, fill=WATER_L)
        pill(p, 400, 760, "GRAVITY", kd * (1 - prog(t, p81 - 0.2, p81)), bg=YEL, size=40)
        p.arrow((400, 800), (400, 800 + 120 * eo(kd)), WHITE, 10, 30)
    # each one is a tiny water tower: more rooftop tanks across the skyline
    ks = prog(t, p81, p81 + 0.6)
    if ks > 0:
        for j, (x0, w, nf) in enumerate(((70, 110, 7), (200, 100, 5), (320, 110, 6))):
            kk = eo(prog(t, p81 + 0.12 * j, p81 + 0.5 + 0.12 * j))
            if kk <= 0: continue
            hb = nf * 46 * kk
            p.rect([x0, G6 - hb, x0 + w, G6], fill=mix(BRICK_D, SLATE_L, 0.4))
            if kk > 0.95:
                barrel(p, x0 + w / 2, G6 - hb, 0.62, t)
                sparkle(p, x0 + w / 2 + 40, G6 - hb - 120 + 6 * math.sin(t * 4 + j), 14 * pulse(t + j * 0.3, 0.8) + 4)
        pill(p, 330, 560, "TINY WATER TOWERS", prog(t, p81 + 0.3, p81 + 0.6), bg=YEL, size=34)

# ---------------- scene 7: near you? + follow ----------------
@V.scene(9, 10)
def near_you(p, t, L):
    a9, e9 = L(9); a10, e10 = L(10)
    p90, p91 = P(9, 0), P(9, 1)
    gone = eio(prog(t, a10 - 0.2, a10 + 0.15))
    if gone < 1:
        dy = -1100 * gone
        G = 1080 + dy
        with p.flat():
            p.rect([60, G, 1000, G + 70], fill=GROUND)
        # a skyline of rooftops, with towers of different kinds
        for j, x0 in enumerate((370, 520, 830)):
            house(p, x0, G, w=120, h=80, lit=True)
        tower(p, 220, G, G - 330, t, tw=170, th=110, level=0.8)
        tower(p, 720, G, G - 250, t, tw=130, th=90, level=0.7, legs=1.0)
        # map pin bouncing over a tower
        bob = 16 * abs(math.sin((t - a9) * 4))
        kp = eback(prog(t, a9 - 0.2, a9 + 0.3))
        px, py = 220, G - 620 - bob
        if kp > 0:
            r = 46 * kp
            p.poly([(px - r * 0.9, py), (px, py + r * 1.9), (px + r * 0.9, py)], RED)
            p.circle(px, py, r, fill=RED)
            p.circle(px, py, r * 0.42, fill=WHITE)
        pill(p, 640, 520 + dy, "NEAR YOU?", prog(t, p90 + 0.5, p90 + 0.8), bg=YEL, size=60)
        comment_bubble(p, 560, 700 + dy, prog(t, p91, p91 + 0.3), t, sc0=0.55)
    fk = prog(t, a10 + 0.05, a10 + 0.4)
    if fk > 0:
        pill(p, 575, 620, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 620, fk, t, a10 + 0.05)
        p.text((540, 770), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 900), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        for i in range(6):
            x = 170 + i * 148
            u = ((t * 0.9 + i * 0.37) % 1.0)
            y = 990 + 130 * u * u
            r = 14 * eback(fk)
            p.poly([(x - r, y), (x, y - 2.2 * r), (x + r, y)], WATER_L)
            p.circle(x, y, r, fill=WATER_L)

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    out = [(0.25, "gush"), (1.45, "pop"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    p10, p11, p12, p13, p14 = (P(1, k) for k in range(5))
    out += [(p10 + 0.1, "pop"), (p11 + 0.3, "pop"), (p12 + 0.5, "pop"), (p14, "gush_s"), (p14 + 0.05, "pop"), (p14 + 0.3, "ding")]
    p20, p21, p22, p23 = (P(2, k) for k in range(4))
    out += [(p20 + 0.1, "gush_s"), (p21 - 0.1, "pop"), (p21 + 0.25, "thud"), (p22, "whoosh"), (p22 + 0.1, "pop"), (p23 + 2.4, "pop")]
    p30, p31, p32 = (P(3, k) for k in range(3))
    out += [(p30 + 0.9, "pop"), (p31, "thud"), (p31 + 0.3, "pop"), (p32 + 0.4, "pop")]
    out += [(p32 + 1.1 + 0.25 * k, "ding") for k in range(3)]
    p40, p41, p42 = (P(4, k) for k in range(3))
    out += [(p40, "pop"), (p41, "pop"), (p42 - 0.1, "whoosh"), (p42 + 0.3, "hum"), (p42 + 0.4, "pop")]
    p50, p51, p52, p53, p54, p55 = (P(5, k) for k in range(6))
    out += [(p50 + 0.2, "pop"), (p51, "gush_s"), (p52, "pop"), (p53, "pop"), (p54, "pop"), (p55 + 0.8, "boing"), (p55 + 1.2, "ding")]
    p60, p61, p62 = (P(6, k) for k in range(3))
    out += [(p60 + 0.5, "zap"), (p60 + 0.55, "pop"), (p60 + 0.7, "thud"), (p61 + 0.2, "gush_s"), (p61 + 0.2, "pop"), (p62, "pop")]
    a7, _ = L(7)
    for j in range(5):
        out.append((a7 - 0.1 + j * 0.32, "thud"))
    out += [(a7 + 0.5, "pop"), (P(7, 1), "pop"), (WT(7, 18), "pop"), (WT(7, 20), "hum"), (WT(7, 25) + 0.2, "thud"), (WT(7, 25) + 0.3, "pop")]
    p80, p81 = P(8, 0), P(8, 1)
    out += [(p80 + 0.05, "pop"), (p80 + 0.3, "gush_s")] + [(p80 + 0.45 + k * 0.42, "drip") for k in range(5)]
    out += [(p81 + 0.3, "pop"), (p81 + 0.6, "ding")]
    a9, _ = L(9); a10, _ = L(10)
    out += [(a9, "pop"), (P(9, 0) + 0.5, "pop"), (P(9, 1), "pop"), (a10 + 0.05, "pop")]
    return out

if __name__ == "__main__":
    V.main()
