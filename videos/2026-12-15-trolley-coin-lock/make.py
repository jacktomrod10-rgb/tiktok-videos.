"""Episode 42 (long): How does a trolley's coin lock work? Made 15 Dec 2026 for the 16:00 slot the same day.
    python3 -I videos/2026-12-15-trolley-coin-lock/make.py tts | stills ... | render videos/2026-12-15-trolley-coin-lock.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "trolley-coin-lock", episode=42, title="How does a trolley *coin lock* work?",
    lines=[
        "Trolley locks only hand your coin back for a key.",
        "Push a coin in, and it frees the key on the chain to the next trolley. Your coin stays locked in until a key goes back.",
        "In one patented design, your coin rides in on a slide. Without a coin, a spring catch stops the slide short.",
        "With one, the slide goes all the way, and a tiny ball blocking the key slips into a gap. Out comes the key.",
        "A second catch then locks the slide, with your coin still on it.",
        "Bring the trolley back and push a key in. It shoves that catch aside, a spring pops the slide out, and there's your coin.",
        "It's all to get trolleys back in the row. Al-dee in America uses a quarter, and says that saves hiring extra staff to collect carts.",
        "So leave yours out, and whoever brings it back gets your coin.",
        "When Britain's twelve-sided pound coin arrived in twenty seventeen, Tesco's locks in nearly two hundred stores couldn't take it.",
        "So it left those trolleys unlocked while it fitted new ones.",
        "Do you keep a trolley token on your keys? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Trolley locks only hand your *coin* back for a *key*.",
        "Push a *coin* in, and it frees the *key* on the chain to the next trolley. Your coin stays *locked* in until a key goes back.",
        "In one patented design, your coin rides in on a *slide*. Without a coin, a spring *catch* stops the slide *short*.",
        "With one, the slide goes *all* the way, and a tiny *ball* blocking the key slips into a gap. Out comes the *key*.",
        "A *second* *catch* then locks the slide, with your coin still on it.",
        "Bring the trolley back and push a *key* in. It *shoves* that catch aside, a spring pops the slide out, and there's your *coin*.",
        "It's all to get trolleys *back* in the *row*. Aldi in America uses a *quarter*, and says that saves hiring *extra* *staff* to collect carts.",
        "So leave yours out, and *whoever* brings it back gets *your* *coin*.",
        "When Britain's *12-sided* pound coin arrived in *2017*, Tesco's locks in nearly *200* stores couldn't take it.",
        "So it left those trolleys *unlocked* while it fitted *new* ones.",
        "Do you keep a *trolley* *token* on your keys? Tell me in the *comments*.",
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
    rng = np.random.default_rng(42)
    if kind == "clink":                     # a coin dropping into the slide
        n = int(0.45 * sr); tt = np.arange(n) / sr
        out = np.zeros(n)
        for f0, a0, d0 in ((2950, 0.45, 0.10), (4420, 0.3, 0.07), (6100, 0.18, 0.05)):
            out += a0 * np.sin(2 * np.pi * f0 * tt) * np.exp(-tt / d0)
        out[:int(0.004 * sr)] += 0.4 * rng.standard_normal(int(0.004 * sr))
        b = int(0.09 * sr)                  # small bounce
        out[b:] += 0.35 * out[:n - b]
        return out * np.minimum(1, tt / 0.001)
    if kind == "click":                     # a latch clicking into place
        out = np.zeros(int(0.2 * sr))
        for j in range(2):
            a = int(j * 0.05 * sr); m = int(0.025 * sr); ts = np.arange(m) / sr
            out[a:a + m] += 0.5 * np.sin(2 * np.pi * (2100 + 500 * j) * ts) * np.exp(-ts / 0.004)
        return out
    if kind == "clack":                     # the key going home: thump plus click
        n = int(0.25 * sr); tt = np.arange(n) / sr
        f = 160 * np.exp(-tt * 20) + 60
        low = 0.6 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.minimum(1, tt / 0.002) * np.exp(-tt / 0.05)
        m = int(0.03 * sr); ts = np.arange(m) / sr
        low[:m] += 0.45 * np.sin(2 * np.pi * 2600 * ts) * np.exp(-ts / 0.005)
        return low
    if kind == "slide":                     # a short scrape
        n = int(0.35 * sr)
        noise = rng.standard_normal(n)
        sig = np.convolve(noise, np.ones(3) / 3, "same") - np.convolve(noise, np.ones(18) / 18, "same")
        return 0.28 * sig * _env2(n, sr, 0.05, 0.15)
    if kind == "chain":                     # chain links jingling
        n = int(0.5 * sr); out = np.zeros(n)
        for j in range(7):
            a = int(rng.uniform(0, 0.35) * sr); m = int(0.08 * sr); ts = np.arange(m) / sr
            f0 = rng.uniform(3200, 5200)
            seg = out[a:a + m]; seg += 0.18 * np.sin(2 * np.pi * f0 * ts[:len(seg)]) * np.exp(-ts[:len(seg)] / 0.015)
        return out
    if kind == "rattle":                    # a trolley rolling
        n = int(0.9 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        sig = noise - np.convolve(noise, np.ones(10) / 10, "same")
        am = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 9 * tt))
        return 0.16 * sig * am * _env2(n, sr, 0.1, 0.3)
    if kind == "spring":
        n = int(0.3 * sr); tt = np.arange(n) / sr
        f = 300 + 220 * np.sin(2 * np.pi * 14 * tt) * np.exp(-tt * 9)
        return 0.4 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.minimum(1, tt / 0.003) * np.exp(-tt / 0.1)
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
LOCKC, LOCK_D, LOCK_L = (222, 70, 62), (160, 44, 42), (255, 140, 120)
HANDLE, HANDLE_D = (60, 128, 218), (36, 88, 166)
STEEL, STEEL_D, STEEL_L = (176, 186, 202), (112, 122, 140), (224, 230, 240)
GOLD, GOLD_D, GOLD_L = (238, 192, 74), (178, 132, 38), (255, 228, 146)
SILVER, SILVER_D, SILVER_L = (196, 202, 212), (130, 138, 152), (236, 240, 246)
KEYC, KEY_D = (255, 150, 60), (200, 100, 30)
CHAINC = (196, 204, 216)
INSIDE = (20, 27, 40)
PANEL = (30, 42, 62)
WIREC, WIRE_L = (178, 188, 204), (220, 226, 236)
FRAME = (92, 100, 116)
TYRE = (40, 44, 54)
TARMAC, TARMAC_D = (50, 56, 66), (40, 45, 54)
LINEW = (214, 218, 224)
TOKEN, TOKEN_D = (50, 200, 190), (30, 140, 132)
VEST, VEST_D = (190, 240, 70), (140, 190, 40)
TOP = 372

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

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

def rrpoly(x0, y0, x1, y1, r, n=5):
    r = max(0.0, min(r, (x1 - x0) / 2, (y1 - y0) / 2))
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def half_disc(cx, cy, r, lower=True, n=16):
    a0, a1 = (0, 180) if lower else (180, 360)
    return [(cx + r * math.cos(math.radians(lerp(a0, a1, k / n))), cy + r * math.sin(math.radians(lerp(a0, a1, k / n)))) for k in range(n + 1)]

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

def dashed_circle(p, cx, cy, r, fill, width=5, n=20, phase=0.0):
    for k in range(n):
        a0 = 360 * k / n + phase
        p.arc([cx - r, cy - r, cx + r, cy + r], a0, a0 + 360 / n * 0.55, fill, width)

def zigzag(p, a, b, n=8, amp=16, fill=STEEL_L, width=5):
    """A coil spring drawn as a zigzag from a to b."""
    L_ = math.dist(a, b)
    if L_ < 2: return
    ux, uy = (b[0] - a[0]) / L_, (b[1] - a[1]) / L_
    nx, ny = -uy, ux
    pts = [a]
    for k in range(1, 2 * n):
        s = L_ * k / (2 * n)
        sg = 1 if k % 2 else -1
        pts.append((a[0] + ux * s + nx * amp * sg, a[1] + uy * s + ny * amp * sg))
    pts.append(b)
    p.line(pts, fill, width)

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

def padlock(p, x, y, k, col=RED, s=1.0, open_=0.0):
    if k <= 0: return
    s *= eback(clamp(k))
    dy = -26 * s * open_
    with p.flat():
        p.arc([x - 34 * s, y - 70 * s + dy, x + 34 * s, y + 2 * s + dy], 180, 360, col, 14 * s)
        p.line([(x - 34 * s, y - 34 * s + dy), (x - 34 * s, y - 6 * s + dy)], col, 14 * s)
        if open_ < 0.5:
            p.line([(x + 34 * s, y - 34 * s + dy), (x + 34 * s, y - 6 * s + dy)], col, 14 * s)
        p.rr([x - 52 * s, y - 14 * s, x + 52 * s, y + 66 * s], 14 * s, fill=col)
        p.circle(x, y + 20 * s, 10 * s, fill=INK)
        p.line([(x, y + 22 * s), (x, y + 44 * s)], INK, 8 * s)

# ---------------- asks (comment + follow), top slot ----------------
ASK = (4.0, 8.0)
FOLLOW = (8.4, 12.4)
QTEXT = "DO YOU KEEP A TROLLEY TOKEN?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 118, TOP, kq, t, sc0=0.34)
        pill(p, 590, TOP, QTEXT, kq, bg=WHITE, size=32)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- shared drawings ----------------
def coin(p, cx, cy, r, k=1.0, spin=0.0, kind="gold", label=None, sides=0, ang=0.0):
    """A coin seen face-on; spin squashes it sideways (a coin turning over)."""
    if k <= 0 or r <= 1: return
    r *= eback(clamp(k))
    sx = max(0.1, abs(math.cos(spin)))
    c, cd, cl = (GOLD, GOLD_D, GOLD_L) if kind == "gold" else (SILVER, SILVER_D, SILVER_L)
    if sides:
        def poly_r(rr_):
            return [(cx + rr_ * sx * math.cos(ang + 2 * math.pi * j / sides), cy + rr_ * math.sin(ang + 2 * math.pi * j / sides)) for j in range(sides)]
        p.poly([(x, y + 8) for x, y in poly_r(r)], (12, 18, 30))
        p.poly(poly_r(r), cd)
        p.poly(poly_r(r * 0.9), c)
        with p.flat():
            p.ell([cx - r * 0.56 * sx, cy - r * 0.56, cx + r * 0.56 * sx, cy + r * 0.56], fill=SILVER_D)
            p.ell([cx - r * 0.5 * sx, cy - r * 0.5, cx + r * 0.5 * sx, cy + r * 0.5], fill=SILVER)
    else:
        p.ell([cx - r * sx, cy - r, cx + r * sx, cy + r], fill=cd)
        with p.flat():
            p.ell([cx - r * 0.86 * sx, cy - r * 0.86, cx + r * 0.86 * sx, cy + r * 0.86], fill=c)
            p.arc([cx - r * 0.72 * sx, cy - r * 0.72, cx + r * 0.72 * sx, cy + r * 0.72], 0, 360, cl, max(2, r * 0.05))
    if label and sx > 0.55:
        p.text((cx, cy + r * 0.04), label, f2("anton", max(8, int(r * (0.62 if len(label) > 2 else 0.8) * sx))), cd if not sides else INK)

def chain(p, a, b, length, col=CHAINC, link=17):
    """A chain hanging from a to b (sags when slack)."""
    d = math.dist(a, b)
    sag = max(0.0, length - d) * 0.6 + 4
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + sag
    n = max(4, int(max(d, length * 0.8) / link))
    pts = []
    for i in range(n + 1):
        u = i / n
        pts.append(((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * mx + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * my + u * u * b[1]))
    p.line(pts, INK, 9)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        if i % 2 == 0:
            p.circle((x0 + x1) / 2, (y0 + y1) / 2, link * 0.55, outline=col, width=4.5)
        else:
            p.line([(x0, y0), (x1, y1)], col, 7)

def key_shape(p, bx, by, ang, sc=1.0, tongue=150.0, notch=None, notch_col=INSIDE, hl=0.0, t=0.0, tongue_vis=True):
    """The trolley key: an orange plastic head and a flat steel tongue. (bx, by) is where they meet;
    the tongue points along ang. Returns the chain-ring point."""
    c, s = math.cos(ang), math.sin(ang)
    T = lambda x, y: (bx + (x * c - y * s) * sc, by + (x * s + y * c) * sc)
    if tongue_vis and tongue > 0:
        tl = tongue
        p.poly([T(-4, -22), T(tl - 16, -22), T(tl, -8), T(tl, 8), T(tl - 16, 22), T(-4, 22)], STEEL)
        p.line([T(2, -15), T(tl - 18, -15)], STEEL_L, 4 * sc)
        p.line([T(2, 18), T(tl - 18, 18)], STEEL_D, 4 * sc)
        if notch is not None:
            p.poly([T(notch + 24 * math.cos(math.radians(a)), -22 + 24 * math.sin(math.radians(a))) for a in range(0, 181, 12)], notch_col)
    if hl > 0:
        g = 8 + 5 * pulse(t, 0.6)
        p.poly([T(x, y) for x, y in rrpoly(-92 - g, -42 - g, 2 + g, 42 + g, 20 + g)], mix(PANEL, YEL, 0.8 * clamp(hl)))
    p.poly([T(x + 3, y + 5) for x, y in rrpoly(-90, -40, 0, 40, 18)], (12, 18, 30))
    p.poly([T(x, y) for x, y in rrpoly(-90, -40, 0, 40, 18)], KEYC)
    p.poly([T(x, y) for x, y in rrpoly(-84, -34, -6, -22, 6)], (255, 190, 120))
    rx, ry = T(-68, 0)
    p.circle(rx, ry, 11 * sc, fill=INK)
    for k in range(3):
        xx = -44 + k * 14
        p.line([T(xx, -16), T(xx, 16)], KEY_D, 4 * sc)
    return rx, ry

# ---------------- the lock seen from the front (scene 1) ----------------
LCX, LCY = 620, 705          # lock box centre
LW, LH = 185, 115            # half width / height
WIN = (LCX + 92, LCY + 15)   # window where a locked coin shows
POCKET_OUT = (LCX + LW + 112, LCY + 15)
KEY_BASE = (LCX - LW, LCY + 20)
ANCHOR = (140, 768)          # the next trolley's lock, where the chain starts
CHAIN_LEN = 210

def handle_bar(p, x0, x1, y):
    p.rr([x0, y - 26, x1, y + 26], 26, fill=HANDLE)
    with p.flat():
        p.rr([x0 + 14, y - 18, x1 - 14, y - 8], 6, fill=(120, 176, 240))

def lock_front(p, t, slide_in, coin_win=0.0, glow=0.0):
    """Box under the handle; slide tray on the right (retracts as slide_in -> 1)."""
    out = 1 - slide_in
    # slide tray (behind the box face)
    tx1 = LCX + LW + 190 * out
    if tx1 > LCX + LW + 4:
        p.rr([LCX + LW - 40, LCY - 18, tx1, LCY + 48], 14, fill=STEEL)
        with p.flat():
            p.rr([LCX + LW - 40, LCY - 18, tx1, LCY - 8], 6, fill=STEEL_L)
            px = POCKET_OUT[0] - 190 * slide_in
            if px - 50 > LCX + LW - 30:
                p.circle(px, POCKET_OUT[1], 56, fill=STEEL_D)
                p.circle(px, POCKET_OUT[1], 50, fill=(70, 80, 98))
        p.rr([tx1 - 22, LCY - 30, tx1 + 6, LCY + 60], 10, fill=STEEL_D)
    # the box
    if glow > 0:
        g = 12 + 6 * pulse(t, 0.6)
        with p.flat():
            p.rr([LCX - LW - g, LCY - LH - g, LCX + LW + g, LCY + LH + g], 30 + g, fill=mix(PANEL, YEL, 0.7 * glow))
    p.rr([LCX - LW, LCY - LH, LCX + LW, LCY + LH], 30, fill=LOCKC)
    with p.flat():
        p.rr([LCX - LW + 16, LCY - LH + 12, LCX + LW - 16, LCY - LH + 26], 7, fill=LOCK_L)
        p.circle(WIN[0], WIN[1], 64, fill=LOCK_D)
        p.circle(WIN[0], WIN[1], 57, fill=INSIDE)
        p.rect([LCX - LW - 6, KEY_BASE[1] - 26, LCX - LW + 10, KEY_BASE[1] + 26], fill=INSIDE)    # keyhole
        # arrow sticker
        ax, ay = LCX - 70, LCY - 30
        p.arrow((ax + 40, ay), (ax - 40, ay), (255, 200, 190), 8, 22)
    # handle across the top of the box
    handle_bar(p, 70, 1000, LCY - LH - 34)

def neighbour_lock(p, t, hl=0.0):
    x0, x1, y0, y1 = 64, 152, 640, 790
    if hl > 0:
        g = 10 + 6 * pulse(t, 0.6)
        with p.flat():
            p.rr([x0 - g, y0 - g, x1 + g, y1 + g], 22 + g, fill=mix(PANEL, YEL, 0.7 * hl))
    p.rr([x0, y0, x1, y1], 22, fill=LOCK_D)
    with p.flat():
        p.rr([x0 + 10, y0 + 10, x1 - 10, y0 + 22], 6, fill=LOCKC)
        p.circle(ANCHOR[0], ANCHOR[1], 12, fill=INK)

# ---------------- trolleys, side view (handle on the right) ----------------
def trolley_side(p, x, yg, s=1.0, rot=0.0, hl_lock=0.0, t=0.0, lock_col=LOCKC):
    P_ = lambda lx, ly: (x + lx * s, yg + ly * s)
    TL, TR, BR, BL = (-180, -430), (175, -430), (150, -205), (-140, -215)
    with p.flat():
        p.line([P_(-140, -215), P_(-128, -72)], FRAME, 10 * s)
        p.line([P_(150, -205), P_(142, -72)], FRAME, 10 * s)
        p.line([P_(-160, -72), P_(172, -72)], FRAME, 12 * s)
        p.line([P_(-130, -122), P_(158, -122)], FRAME, 7 * s)
        for wx in (-122, 140):
            p.line([P_(wx, -72), P_(wx + 8, -32)], FRAME, 9 * s)
            cx_, cy_ = P_(wx + 8, -32)
            r = 32 * s
            p.circle(cx_, cy_, r, fill=TYRE)
            p.circle(cx_, cy_, r * 0.45, fill=(150, 158, 172))
            for j in range(3):
                aa = rot + j * 2 * math.pi / 3
                p.line([(cx_ + r * 0.5 * math.cos(aa), cy_ + r * 0.5 * math.sin(aa)),
                        (cx_ + r * 0.9 * math.cos(aa), cy_ + r * 0.9 * math.sin(aa))], (78, 84, 98), 5 * s)
        for f in np.linspace(0, 1, 10):
            a = (lerp(TL[0], TR[0], f), TL[1]); b = (lerp(BL[0], BR[0], f), lerp(BL[1], BR[1], f))
            p.line([P_(*a), P_(*b)], WIREC, 3.5 * s)
        for f in np.linspace(0, 1, 7):
            a = (lerp(TL[0], BL[0], f), lerp(TL[1], BL[1], f)); b = (lerp(TR[0], BR[0], f), lerp(TR[1], BR[1], f))
            p.line([P_(*a), P_(*b)], WIREC, 3.5 * s)
        p.line([P_(*TL), P_(*TR)], WIRE_L, 10 * s)
        p.line([P_(*TR), P_(*BR), P_(*BL), P_(*TL)], WIRE_L, 6 * s)
        p.line([P_(175, -430), P_(222, -470)], WIRE_L, 8 * s)
        if hl_lock > 0:
            g = (10 + 6 * pulse(t, 0.6)) * s
            lx, ly = P_(214, -452)
            p.circle(lx, ly, 46 * s + g, outline=YEL, width=7 * s * hl_lock)
        p.rr([*P_(192, -476), *P_(240, -430)], 10 * s, fill=lock_col)
        p.circle(*P_(230, -478), 18 * s, fill=HANDLE)
    return P_(192, -452)

# ---------------- the cut-away (scenes 2 and 3) ----------------
CX0, CX1, CY0, CY1 = 180, 880, 560, 930      # casing
SL_T, SL_B = 680, 770                        # slide top / bottom
CH_T, CH_B = 790, 850                        # key channel
PIN_X = 780                                  # catch 1 (spring pin)
BALL_X = 470
LEV = (330, 780)                             # catch 2 pivot
SLIDE_OUT_L = 560                            # slide's left end when out
TRAVEL = 300
POCK, DIMP, GROOVE = 370, 210, 115           # features along the slide (from its left end)
KEY_IN_X = 180                               # key base x when fully in
TONGUE = 450
NOTCH = 290

def pin_bottom(L, coin_on):
    """Where catch 1 rests: on the slide, in its empty pocket, or riding on the coin."""
    pc = L + POCK
    dx = PIN_X - pc
    y = SL_T
    if coin_on > 0.5:
        if abs(dx) < 40:
            y = min(y, 686 - math.sqrt(40 ** 2 - dx ** 2) + 4)
    else:
        if abs(dx) < 44 - 12:
            y = SL_T + math.sqrt(max(0.0, 44 ** 2 - dx ** 2)) - 8
    return y

def cutaway(p, t, off, coin_on=1.0, coin_vis=1.0, key_x=KEY_IN_X, ball=0.0, lever=0.0, pin_y=None,
            hl=None, ghost=0.0, shake=0.0):
    """off: how far the slide is pushed in (0..TRAVEL). ball: 0 = in the key's notch, 1 = up in the dimple.
    lever: 0 = level, 1 = locked (right end up in the groove). hl: dict of highlights."""
    hl = hl or {}
    L = SLIDE_OUT_L - off + shake
    # casing
    p.rr([CX0, CY0, CX1, CY1], 34, fill=LOCK_D)
    with p.flat():
        p.rr([CX0 + 20, CY0 + 20, CX1 - 20, CY1 - 20], 18, fill=INSIDE)
        p.rect([CX0 - 2, CH_T, CX0 + 22, CH_B], fill=INSIDE)                     # key opening
        p.rect([CX1 - 22, SL_T - 4, CX1 + 2, SL_B + 4], fill=INSIDE)             # slide opening
        # partition between slide and key channel (holes for the ball and catch 2)
        for a, b in ((CX0 + 20, 262), (398, BALL_X - 26), (BALL_X + 26, CX1 - 20)):
            p.rect([a, SL_B + 2, b, CH_T - 2], fill=(58, 68, 88))
        # catch 1 housing
        p.rect([PIN_X - 34, CY0 + 20, PIN_X - 20, SL_T - 40], fill=(58, 68, 88))
        p.rect([PIN_X + 20, CY0 + 20, PIN_X + 34, SL_T - 40], fill=(58, 68, 88))
        # channel floor
        p.rect([CX0 + 20, CH_B + 2, 700, CH_B + 14], fill=(58, 68, 88))
    # return spring for the slide
    zigzag(p, (CX0 + 22, 725), (max(CX0 + 40, L), 725), n=7, amp=22, fill=mix(STEEL_L, YEL, hl.get("spring", 0.0)), width=6)
    # the slide
    with p.flat():
        if hl.get("slide", 0) > 0:
            g = 9 + 5 * pulse(t, 0.6)
            p.rr([L - g, SL_T - g, L + 420 + g, SL_B + g], 14 + g, fill=mix(INSIDE, YEL, 0.75 * hl["slide"]))
        p.rr([L, SL_T, L + 420, SL_B], 10, fill=STEEL)
        p.rect([L + 6, SL_T + 4, L + 414, SL_T + 14], fill=STEEL_L)
        p.poly(half_disc(L + POCK, SL_T, 46, lower=True), STEEL_D)
        p.poly(half_disc(L + POCK, SL_T, 40, lower=True), (44, 52, 70))                 # coin pocket
        p.poly(half_disc(L + DIMP, SL_B, 26, lower=False), INSIDE)                       # dimple for the ball
        p.rect([L + GROOVE - 20, SL_B - 24, L + GROOVE + 20, SL_B + 1], fill=INSIDE)     # groove for catch 2
        p.rr([L + 404, SL_T - 16, L + 436, SL_B + 16], 10, fill=STEEL_D)                 # grip lip
    # coin in the pocket
    if ghost > 0:
        dashed_circle(p, L + POCK, 686, 40, mix(INSIDE, WHITE, ghost), 4, 16, phase=t * 60)
    if coin_vis > 0:
        coin(p, L + POCK, 686, 40, 1.0, label="1")
    # catch 1: spring pin from above
    yb = pin_bottom(L, coin_on) if pin_y is None else pin_y
    with p.flat():
        if hl.get("pin", 0) > 0:
            g = 8 + 5 * pulse(t, 0.6)
            p.rr([PIN_X - 15 - g, yb - 70 - g, PIN_X + 15 + g, yb + g], 12 + g, fill=mix(INSIDE, YEL, 0.75 * hl["pin"]))
        p.rr([PIN_X - 15, yb - 70, PIN_X + 15, yb], 12, fill=STEEL_L)
        p.rect([PIN_X - 22, yb - 74, PIN_X + 22, yb - 62], fill=STEEL_D)
    zigzag(p, (PIN_X, CY0 + 22), (PIN_X, yb - 74), n=4, amp=16, fill=STEEL_L, width=5)
    # the key (drawn before the ball and catch 2, which sit over its notch)
    ring = key_shape(p, key_x, (CH_T + CH_B) / 2, 0.0, 1.0, TONGUE, notch=NOTCH, notch_col=INSIDE, hl=hl.get("key", 0.0), t=t)
    chain(p, ring, (ring[0] - 50, ring[1] + 250), 280)
    # catch 2: the lever
    a = -math.radians(20) * lever
    ca, sa = math.cos(a), math.sin(a)
    LP = lambda x, y: (LEV[0] + x * ca - y * sa, LEV[1] + x * sa + y * ca)
    with p.flat():
        if hl.get("lever", 0) > 0:
            g = 8 + 5 * pulse(t, 0.6)
            p.poly([LP(x, y) for x, y in rrpoly(-66 - g, -8 - g, 66 + g, 8 + g, 8 + g)], mix(INSIDE, YEL, 0.75 * hl["lever"]))
        p.poly([LP(x, y) for x, y in rrpoly(-66, -8, 66, 8, 8)], (255, 176, 90))
        p.circle(LEV[0], LEV[1], 7, fill=INK)
    # the ball
    by = 792 - 26 * ball
    with p.flat():
        if hl.get("ball", 0) > 0:
            g = 8 + 5 * pulse(t, 0.6)
            p.circle(BALL_X, by, 22 + g, fill=mix(INSIDE, YEL, 0.75 * hl["ball"]))
        p.circle(BALL_X, by, 22, fill=STEEL_D)
        p.circle(BALL_X, by, 19, fill=STEEL_L)
        p.circle(BALL_X - 7, by - 7, 6, fill=WHITE)
    return L

def label_arrow(p, a, b, k, col=WHITE):
    if k <= 0: return
    e = eo(clamp(k))
    p.arrow(a, (lerp(a[0], b[0], e), lerp(a[1], b[1], e)), col, 7, 22)

# ================= scene 1: the swap (hook) =================
def s1_times():
    c_drop = (0.22, 0.55); s_in = (0.6, 0.92); k_out = (0.95, 1.35)
    k_back = (WT(0, 7) - 0.35, WT(0, 9) - 0.05)        # key swings back in on "for a key"
    s_out = (k_back[1], k_back[1] + 0.22)
    c2_drop = (WT(1, 1), WT(1, 2) + 0.15)
    s2_in = (WT(1, 2) + 0.2, WT(1, 3) + 0.35)
    k2_out = (WT(1, 6) - 0.05, WT(1, 6) + 0.45)
    return c_drop, s_in, k_out, k_back, s_out, c2_drop, s2_in, k2_out

def hang_state(t, t_rel):
    """Ring position and key angle while hanging from the chain, swinging (damped)."""
    th0 = 0.38
    sw = 0.0
    if t_rel is not None and t > t_rel:
        d = t - t_rel
        sw = 0.45 * math.exp(-d * 1.1) * math.sin(d * 4.6) + 0.04 * math.sin(t * 1.3)
    th = th0 + sw
    rx = ANCHOR[0] + CHAIN_LEN * math.sin(th)
    ry = ANCHOR[1] + CHAIN_LEN * math.cos(th)
    return (rx, ry), math.pi / 2 - th * 0.8

@V.scene(0, 1)
def hook(p, t, L):
    a0, e0 = L(0); a1, e1 = L(1)
    c_drop, s_in, k_out, k_back, s_out, c2_drop, s2_in, k2_out = s1_times()
    phase2 = t >= c2_drop[0] - 0.4
    if not phase2:
        slide_in = eio(prog(t, *s_in)) * (1 - eio(prog(t, *s_out)))
        kout = eo(prog(t, *k_out)) * (1 - eio(prog(t, *k_back)))
        t_rel = k_out[0]
    else:
        slide_in = eio(prog(t, *s2_in))
        kout = eo(prog(t, *k2_out))
        t_rel = k2_out[0]
    # --- context strip: the row of trolleys (bottom right) ---
    yg = 1132
    with p.flat():
        p.line([(560, yg + 2), (1000, yg + 2)], (70, 82, 104), 5)
    for j, x in enumerate((640, 712)):
        trolley_side(p, x, yg, 0.4, lock_col=LOCK_D)
    ox = 784 + 110 * kout
    trolley_side(p, ox, yg, 0.4, rot=-kout * 4, hl_lock=bump(t, 0.3, 0.6, 2.8, 3.1))
    # --- neighbour's lock, chain and key ---
    neighbour_lock(p, t, hl=bump(t, WT(1, 13), WT(1, 13) + 0.3, WT(1, 16), WT(1, 16) + 0.3))
    (hx, hy), hang_ang = hang_state(t, t_rel)
    in_ring = (KEY_BASE[0] - 68, KEY_BASE[1])
    e = kout
    rx, ry = lerp(in_ring[0], hx, e), lerp(in_ring[1], hy, e) - 60 * math.sin(math.pi * e)
    ang = lerp(0.0, hang_ang, eio(e))
    bx, by = rx + 68 * math.cos(ang), ry + 68 * math.sin(ang)
    hl_chain = bump(t, WT(1, 11), WT(1, 11) + 0.3, WT(1, 16), WT(1, 16) + 0.3)
    if hl_chain > 0:
        with p.flat():
            dashed(p, ANCHOR, (rx, ry), mix(PANEL, YEL, hl_chain), 22, 30, 16, phase=-t * 80)
    chain(p, ANCHOR, (rx, ry), CHAIN_LEN)
    key_shape(p, bx, by, ang, 1.0, 110, hl=bump(t, WT(1, 6), WT(1, 6) + 0.3, WT(1, 11), WT(1, 11) + 0.3), t=t)
    # --- the lock ---
    lock_front(p, t, slide_in, glow=bump(t, 0.15, 0.45, 0.8, 1.1))
    # --- the coin ---
    if not phase2:
        if t < s_out[0]:
            kd = eo(prog(t, *c_drop))
            cx = lerp(POCKET_OUT[0], WIN[0], slide_in)
            cy = lerp(POCKET_OUT[1] - 330, POCKET_OUT[1], kd)
            coin(p, cx, cy, 50, prog(t, 0.0, 0.2), spin=(1 - kd) * 5, label="1")
        else:
            u = prog(t, s_out[0] + 0.05, s_out[0] + 0.7)
            cx = lerp(POCKET_OUT[0], 900, u)
            cy = POCKET_OUT[1] - 150 * math.sin(math.pi * 0.5 * eo(u))
            coin(p, cx, cy, 50 * (1 + 0.25 * u), 1.0 - prog(t, c2_drop[0] - 0.6, c2_drop[0] - 0.4), spin=u * 9, label="1")
            if u > 0:
                for j in range(4):
                    a = j * math.pi / 2 + t * 2
                    sparkle(p, cx + 90 * math.cos(a), cy + 90 * math.sin(a), 16 * pulse(t + j * 0.2, 0.5) + 4)
    else:
        kd = eo(prog(t, *c2_drop))
        cx = lerp(POCKET_OUT[0], WIN[0], slide_in)
        cy = lerp(POCKET_OUT[1] - 330, POCKET_OUT[1], kd)
        coin(p, cx, cy, 50, prog(t, c2_drop[0] - 0.4, c2_drop[0] - 0.1), spin=(1 - kd) * 5, label="1")
        kl = prog(t, WT(1, 19), WT(1, 19) + 0.3)
        if kl > 0:
            padlock(p, WIN[0] + 70, WIN[1] - 70, kl, col=YEL, s=0.55)
    # --- arrows and pills ---
    for (pa, pb) in (s_in, s2_in):
        kpi = bump(t, pa - 0.15, pa + 0.1, pb, pb + 0.2)
        if kpi > 0:
            p.arrow((1000, LCY - 75), (1000 - 110 * eo(kpi), LCY - 75), WHITE, 12, 32)
    # hook pills
    kc = bump(t, s_in[0], s_in[0] + 0.3, k_back[0] - 0.15, k_back[0] + 0.05)
    if kc > 0:
        pill(p, 790, 460, "COIN IN", kc, bg=YEL, size=46)
        pill(p, 290, 460, "KEY OUT", prog(t, k_out[0], k_out[0] + 0.3) * kc, bg=KEYC, size=46)
    kk = bump(t, k_back[1] - 0.1, k_back[1] + 0.2, c2_drop[0] - 0.5, c2_drop[0] - 0.3)
    if kk > 0:
        pill(p, 290, 460, "KEY IN", kk, bg=KEYC, size=46)
        pill(p, 790, 460, "COIN OUT", prog(t, s_out[0], s_out[0] + 0.3) * kk, bg=YEL, size=46)
    # line 1 pills
    kp = bump(t, WT(1, 0), WT(1, 0) + 0.3, WT(1, 6) - 0.1, WT(1, 6) + 0.1)
    if kp > 0:
        pill(p, 790, 460, "PUSH A COIN IN", kp, bg=YEL, size=44)
    kf = bump(t, WT(1, 6), WT(1, 6) + 0.3, WT(1, 11), WT(1, 11) + 0.2)
    if kf > 0:
        pill(p, 330, 460, "KEY FREED", kf, bg=KEYC, size=46)
    kn = bump(t, WT(1, 11), WT(1, 11) + 0.3, WT(1, 16), WT(1, 16) + 0.2)
    if kn > 0:
        pill(p, 330, 460, "NEXT TROLLEY", kn, bg=WHITE, size=44)
        label_arrow(p, (190, 500), (130, 560), kn)
    kl = prog(t, WT(1, 16), WT(1, 16) + 0.3)
    if kl > 0:
        pill(p, 760, 460, "COIN LOCKED IN", kl * (1 - prog(t, e1 + 0.1, e1 + 0.3)), bg=YEL, size=44)
    kg = prog(t, WT(1, 21), WT(1, 21) + 0.3)
    if kg > 0:
        with p.flat():
            for j in range(3):
                pass
        pill(p, 620, 885, "UNTIL A KEY GOES BACK", kg, bg=WHITE, size=36)
        # ghost key at the keyhole
        gx0, gy0 = KEY_BASE
        dashed(p, (gx0 - 92, gy0 - 40), (gx0, gy0 - 40), mix(PANEL, KEYC, kg), 5, 14, 10, phase=t * 40)
        dashed(p, (gx0 - 92, gy0 + 40), (gx0, gy0 + 40), mix(PANEL, KEYC, kg), 5, 14, 10, phase=t * 40)
        dashed(p, (gx0 - 92, gy0 - 40), (gx0 - 92, gy0 + 40), mix(PANEL, KEYC, kg), 5, 14, 10, phase=t * 40)
    early_asks(p, t)

# ================= scene 2: inside the lock =================
def s2_plan(t):
    a2, e2 = V.L(2); a3, e3 = V.L(3); a4, e4 = V.L(4)
    # coin present? (it lifts away for "Without a coin", comes back for "With one")
    c_off = (WT(2, 11) - 0.1, WT(2, 11) + 0.3)
    c_on = (WT(3, 0) - 0.1, WT(3, 1) + 0.1)
    coin_out = prog(t, *c_off) * (1 - prog(t, *c_on))
    # slide travel
    short_go = (WT(2, 15) - 0.1, WT(2, 17) + 0.1)
    short_back = (e2 - 0.15, e2 + 0.25)
    full_go = (WT(3, 2), WT(3, 7) + 0.1)
    if t < full_go[0] - 0.05:
        off = 175 * eio(prog(t, *short_go)) * (1 - eio(prog(t, *short_back)))
    else:
        off = TRAVEL * eio(prog(t, *full_go))
    # the key leaves: ball first rises, then the key slides out
    k_start = WT(3, 15)
    ball = eo(prog(t, k_start, k_start + 0.35))
    key_x = KEY_IN_X - 26 * eo(prog(t, k_start, k_start + 0.35)) - 760 * eio(prog(t, WT(3, 19) - 0.1, WT(3, 21) + 0.3))
    lever = eback(prog(t, WT(4, 1) - 0.1, WT(4, 2) + 0.1))
    return dict(coin_out=coin_out, off=off, ball=ball, key_x=key_x, lever=lever,
                short_go=short_go, full_go=full_go, k_start=k_start)

@V.scene(2, 4)
def inside(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3); a4, e4 = L(4)
    S = s2_plan(t)
    kin = eback(prog(t, a2 - 0.3, a2 + 0.15))
    if kin < 1:
        dy = (1 - kin) * 700
    else:
        dy = 0
    # shake when the slide hits catch 1
    shake = 0.0
    sg = S["short_go"][1]
    if t > sg - 0.05:
        shake = 7 * math.sin((t - sg) * 60) * math.exp(-(t - sg) * 8) * (t < e2 - 0.1)
    # jiggle when locked by catch 2
    tl = WT(4, 4)
    if t > tl:
        shake += 10 * max(0.0, math.sin((t - tl) * 14)) * math.exp(-(t - tl) * 2.5) * (t < WT(4, 7))
    hl = {
        "slide": bump(t, WT(2, 10) - 0.1, WT(2, 10) + 0.2, WT(2, 11), WT(2, 11) + 0.2),
        "pin": bump(t, WT(2, 15), WT(2, 15) + 0.3, e2, e2 + 0.2),
        "ball": bump(t, WT(3, 11) - 0.05, WT(3, 11) + 0.25, WT(3, 19), WT(3, 19) + 0.2),
        "key": bump(t, WT(3, 19), WT(3, 19) + 0.3, e3 + 0.1, e3 + 0.3),
        "lever": bump(t, WT(4, 1), WT(4, 1) + 0.3, WT(4, 7), WT(4, 7) + 0.2),
    }
    coin_vis = 1.0 - S["coin_out"]
    if dy > 0:
        # slide everything up from below while it appears
        pass
    off = S["off"]
    cutaway_y = dy
    if cutaway_y:
        # draw offset by moving the pen: simplest is to skip until it's on screen
        pass
    Lft = cutaway(p, t, off, coin_on=1.0 if coin_vis > 0.5 else 0.0, coin_vis=0.0, key_x=S["key_x"], ball=S["ball"],
                  lever=S["lever"], hl=hl, ghost=bump(t, WT(2, 11) + 0.2, WT(2, 11) + 0.5, WT(3, 0) - 0.1, WT(3, 0) + 0.1), shake=shake)
    # coin: lifts out and back in
    u = S["coin_out"]
    if coin_vis > 0.02 or u < 0.98:
        cx, cy = Lft + POCK, 686 - 260 * eio(u)
        coin(p, cx, cy, 40, 1.0 - 0.0 * u, spin=u * 3, label="1")
        if u > 0.02 and u < 0.98:
            pass
    # --- pills (top row y 465, bottom row y 1035) ---
    pill(p, 540, 465, "ONE PATENTED DESIGN", bump(t, a2 - 0.1, a2 + 0.2, WT(2, 4) - 0.1, WT(2, 4) + 0.1), bg=WHITE, size=44)
    ks = bump(t, WT(2, 10) - 0.1, WT(2, 10) + 0.2, WT(2, 11), WT(2, 11) + 0.2)
    if ks > 0:
        pill(p, 760, 1000, "THE SLIDE", ks, bg=YEL, size=44)
        label_arrow(p, (760, 960), (760, 790), ks, YEL)
    kn = bump(t, WT(2, 11), WT(2, 11) + 0.3, WT(2, 15) - 0.1, WT(2, 15) + 0.1)
    if kn > 0:
        pill(p, 540, 465, "NO COIN...", kn, bg=WHITE, size=48)
    kc = bump(t, WT(2, 15), WT(2, 15) + 0.3, e2, e2 + 0.2)
    if kc > 0:
        pill(p, 540, 465, "SPRING CATCH", kc, bg=YEL, size=46)
        label_arrow(p, (690, 500), (755, 560), kc, YEL)
    kst = bump(t, WT(2, 19), WT(2, 19) + 0.3, e2, e2 + 0.2)
    if kst > 0:
        pill(p, 540, 1000, "STOPS SHORT", kst, bg=RED, fg=WHITE, size=46)
        cross(p, 920, 600, 34, prog(t, WT(2, 19) + 0.1, WT(2, 19) + 0.4), t - WT(2, 19) - 0.1)
    kw = bump(t, WT(3, 0) - 0.1, WT(3, 0) + 0.2, WT(3, 4), WT(3, 4) + 0.2)
    if kw > 0:
        pill(p, 540, 465, "WITH A COIN...", kw, bg=YEL, size=48)
    ka = bump(t, WT(3, 5) - 0.1, WT(3, 5) + 0.2, WT(3, 9), WT(3, 9) + 0.2)
    if ka > 0:
        pill(p, 540, 465, "ALL THE WAY IN", ka, bg=YEL, size=48)
        tick(p, 930, 600, 30, prog(t, WT(3, 7), WT(3, 7) + 0.3))
    kb = bump(t, WT(3, 11) - 0.1, WT(3, 11) + 0.2, WT(3, 15), WT(3, 15) + 0.2)
    if kb > 0:
        pill(p, 540, 465, "TINY BALL", kb, bg=YEL, size=48)
        label_arrow(p, (470, 962), (470, 830), kb, YEL)
        pill(p, 470, 1000, "HOLDING THE KEY", kb, bg=WHITE, size=36)
    kgp = bump(t, WT(3, 15), WT(3, 15) + 0.3, WT(3, 19), WT(3, 19) + 0.2)
    if kgp > 0:
        pill(p, 540, 465, "SLIPS INTO A GAP", kgp, bg=YEL, size=48)
    kko = bump(t, WT(3, 19), WT(3, 19) + 0.3, a4 - 0.1, a4 + 0.1)
    if kko > 0:
        pill(p, 540, 465, "KEY OUT", kko, bg=KEYC, size=52)
        p.arrow((420, 1000), (420 - 220 * eo(kko), 1000), KEYC, 12, 34)
    k2 = bump(t, WT(4, 1) - 0.1, WT(4, 1) + 0.2, WT(4, 7), WT(4, 7) + 0.2)
    if k2 > 0:
        pill(p, 540, 465, "2ND CATCH", k2, bg=YEL, size=50)
        label_arrow(p, (330, 962), (330, 805), k2, YEL)
        pill(p, 330, 1000, "LOCKS THE SLIDE", prog(t, WT(4, 4), WT(4, 4) + 0.3) * k2, bg=WHITE, size=36)
    kci = prog(t, WT(4, 7), WT(4, 7) + 0.3)
    if kci > 0:
        cxx = Lft + POCK
        g = 10 + 6 * pulse(t, 0.6)
        p.circle(cxx, 686, 52 + g, outline=YEL, width=6)
        pill(p, 540, 465, "COIN STAYS IN", kci, bg=YEL, size=50)
        padlock(p, 880, 1000, kci, col=YEL, s=0.55)
    early_asks(p, t)

# ---------------- drawing on a shifted layer (for slides within a scene) ----------------
def shifted(p, dx, draw):
    if abs(dx) < 0.5:
        draw(p); return
    if abs(dx) >= W: return
    lay = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    q = Pen(lay); q.shade = p.shade
    draw(q)
    sx = int(dx * S)
    if sx > 0:
        piece = lay.crop((0, 0, lay.width - sx, lay.height)); p.img.alpha_composite(piece, (sx, 0))
    else:
        piece = lay.crop((-sx, 0, lay.width, lay.height)); p.img.alpha_composite(piece, (0, 0))

# ================= scene 3: bring it back, key in, coin out =================
def s3_times():
    a5, e5 = V.L(5)
    sw = P(5, 1) - 0.35
    return a5, e5, sw

@V.scene(5)
def back(p, t, L):
    a5, e5, sw = s3_times()
    out1 = eio(prog(t, sw - 0.05, sw + 0.3))
    # ---- part 1: the trolley rolls back into the row; the next trolley's key goes in ----
    if out1 < 1:
        def part1(q):
            yg, s = 1110, 0.95
            roll = eio(prog(t, a5 - 0.25, WT(5, 3) + 0.35))
            xo = lerp(1300, 600, roll)
            trolley_side(q, 330, yg, s, lock_col=LOCK_D)
            nb = trolley_side(q, 465, yg, s, lock_col=LOCK_D)
            plug = eio(prog(t, WT(5, 5) - 0.1, WT(5, 8)))
            ours = trolley_side(q, xo, yg, s, rot=-(1 - roll) * 12, hl_lock=prog(t, WT(5, 7) - 0.2, WT(5, 7) + 0.1))
            anchor = (nb[0] + 26 * s, nb[1] + 22 * s)
            sc = 0.62
            hang_ring = (anchor[0] + 30 + 8 * math.sin(t * 2.4), anchor[1] + 150)
            hang_base = (hang_ring[0] + 68 * sc * math.cos(1.35), hang_ring[1] + 68 * sc * math.sin(1.35))
            tgt_base = (ours[0], ours[1] + 2)
            bx = lerp(hang_base[0], tgt_base[0], plug); by = lerp(hang_base[1], tgt_base[1], plug) - 50 * math.sin(math.pi * plug)
            ang = lerp(1.35, 0.0, plug)
            rx, ry = bx - 68 * sc * math.cos(ang), by - 68 * sc * math.sin(ang)
            chain(q, anchor, (rx, ry), 150, link=12)
            key_shape(q, bx, by, ang, sc, 110 * (1 - plug), hl=bump(t, WT(5, 5), WT(5, 5) + 0.3, sw - 0.1, sw), t=t, tongue_vis=plug < 0.98)
            pill(q, 540, 465, "BRING IT BACK", bump(t, a5 - 0.2, a5 + 0.1, WT(5, 5) - 0.1, WT(5, 5) + 0.1), bg=WHITE, size=50)
            if 0 < roll < 1:
                q.arrow((xo + 330, 1000), (xo + 240, 1000), WHITE, 12, 32)
            kk = prog(t, WT(5, 5), WT(5, 5) + 0.3)
            if kk > 0:
                pill(q, 540, 465, "NEXT TROLLEY'S KEY IN", kk, bg=KEYC, size=44)
                q.circle(tgt_base[0] + 14, tgt_base[1] - 4, 70 + 8 * pulse(t, 0.6), outline=YEL, width=7 * prog(t, WT(5, 8) - 0.1, WT(5, 8) + 0.1))
        shifted(p, -1100 * out1, part1)
    # ---- part 2: inside, the key shoves catch 2 aside and the slide pops out ----
    if out1 > 0:
        k_in = eio(prog(t, sw, WT(5, 10) + 0.1))
        key_x = lerp(-330, KEY_IN_X, k_in)
        lever = 1 - eio(prog(key_x, -210, -60))
        pop = eback(prog(t, WT(5, 16) - 0.12, WT(5, 16) + 0.25))
        off = TRAVEL * (1 - pop)
        ball = 1 - prog(TRAVEL - off, 0, 70)
        tc = WT(5, 21) - 0.05
        lift = eo(prog(t, tc, tc + 0.45))
        hl = {"lever": bump(t, WT(5, 10), WT(5, 10) + 0.3, WT(5, 14), WT(5, 14) + 0.2),
              "spring": bump(t, WT(5, 15), WT(5, 15) + 0.3, WT(5, 20), WT(5, 20) + 0.2),
              "key": bump(t, sw, sw + 0.3, WT(5, 10), WT(5, 10) + 0.2)}
        def part2(q):
            Lft = cutaway(q, t, off, coin_on=1.0, coin_vis=0.0, key_x=key_x, ball=ball, lever=lever, hl=hl)
            if lift <= 0:
                coin(q, Lft + POCK, 686, 40, 1.0, label="1")
        shifted(p, 1100 * (1 - out1), part2)
        if out1 >= 1:
            pill(p, 540, 465, "KEY IN", bump(t, sw, sw + 0.3, WT(5, 10), WT(5, 10) + 0.2), bg=KEYC, size=52)
            ks = bump(t, WT(5, 10), WT(5, 10) + 0.3, WT(5, 14), WT(5, 14) + 0.2)
            if ks > 0:
                pill(p, 540, 465, "SHOVES THE CATCH", ks, bg=YEL, size=48)
                label_arrow(p, (330, 962), (330, 805), ks, YEL)
            kp = bump(t, WT(5, 15), WT(5, 15) + 0.3, WT(5, 20), WT(5, 20) + 0.2)
            if kp > 0:
                pill(p, 540, 465, "SPRING POPS IT OUT", kp, bg=YEL, size=46)
                p.arrow((640, 1000), (640 + 220 * eo(kp), 1000), WHITE, 12, 34)
            if lift > 0:
                L0 = SLIDE_OUT_L + POCK
                cx = lerp(L0, 620, lift); cy = lerp(686, 520, lift)
                coin(p, cx, cy, 40 + 70 * lift, 1.0, spin=lift * 6.3, label="1")
                for j in range(6):
                    a = j * math.pi / 3 + t * 1.5
                    sparkle(p, cx + (130 * lift + 30) * math.cos(a), cy + (130 * lift + 30) * math.sin(a), 18 * pulse(t + j * 0.17, 0.5) * lift + 4)
                pill(p, 620, 1000, "THERE'S YOUR COIN", lift, bg=YEL, size=48)
                tick(p, 920, 1000, 32, prog(t, tc + 0.3, tc + 0.6))

# ================= scene 4: why, Aldi, and whoever brings it back =================
def trolley_top(p, x, y, ang, s=1.0, glow=0.0, t=0.0, lock_col=LOCKC):
    c, si = math.cos(ang), math.sin(ang)
    T = lambda lx, ly: (x + s * (lx * c - ly * si), y + s * (lx * si + ly * c))
    with p.flat():
        p.poly([(a + 6, b + 9) for a, b in (T(-75, -40), T(62, -46), T(62, 46), T(-75, 40))], (24, 28, 36))
        for f in np.linspace(-1, 1, 6):
            p.line([T(-75, f * 40), T(62, f * 46)], WIREC, 3 * s)
        for u in np.linspace(-75, 62, 8):
            hw = lerp(40, 46, (u + 75) / 137)
            p.line([T(u, -hw), T(u, hw)], WIREC, 3 * s)
        p.line([T(-75, -40), T(62, -46), T(62, 46), T(-75, 40), T(-75, -40)], WIRE_L, 6 * s)
        p.line([T(62, -44), T(80, -44)], WIRE_L, 5 * s)
        p.line([T(62, 44), T(80, 44)], WIRE_L, 5 * s)
        p.line([T(84, -52), T(84, 52)], HANDLE, 13 * s)
        if glow > 0:
            gx, gy = T(84, 0)
            g = 10 + 6 * pulse(t, 0.5)
            p.circle(gx, gy, 26 * s + g, fill=mix(TARMAC, YEL, 0.8 * glow))
        p.poly([T(76, -13), T(96, -13), T(96, 13), T(76, 13)], lock_col)

def car_top(p, x, y, col, ang=0.0):
    c, si = math.cos(ang), math.sin(ang)
    T = lambda lx, ly: (x + lx * c - ly * si, y + lx * si + ly * c)
    p.poly([T(a, b) for a, b in rrpoly(-50, -95, 50, 95, 26)], col)
    with p.flat():
        p.poly([T(a, b) for a, b in rrpoly(-40, -45, 40, -10, 10)], mix(col, INK, 0.5))
        p.poly([T(a, b) for a, b in rrpoly(-40, 35, 40, 60, 8)], mix(col, INK, 0.5))

ROW_Y = 600
def row_x(k): return 190 + 52 * k
STRAYS = [((300, 905), 2.2), ((640, 1030), -0.9), ((880, 790), 1.6), ((560, 760), 3.4)]

def vest(p, cx, cy, sc, k):
    if k <= 0: return
    sc *= eback(clamp(k))
    T = lambda x, y: (cx + x * sc, cy + y * sc)
    body = [T(-60, -110), T(-25, -110), T(0, -40), T(25, -110), T(60, -110), T(95, -60), T(80, 120), T(-80, 120), T(-95, -60)]
    p.poly([(x + 6, y + 10) for x, y in body], (12, 18, 30))
    p.poly(body, VEST)
    with p.flat():
        for yy in (20, 70):
            p.poly([T(-88, yy), T(88, yy), T(86, yy + 18), T(-86, yy + 18)], (230, 236, 240))
        p.line([T(0, -40), T(0, 120)], VEST_D, 5 * sc)

@V.scene(6, 7)
def carpark(p, t, L):
    a6, e6 = L(6); a7, e7 = L(7)
    p.rr([70, 430, 1010, 1140], 30, fill=TARMAC)
    with p.flat():
        rng = np.random.default_rng(9)
        for _ in range(60):
            px_, py_ = rng.uniform(90, 990), rng.uniform(450, 1120)
            p.circle(px_, py_, rng.uniform(2, 5), fill=TARMAC_D)
        for j in range(5):
            x = 120 + j * 200
            p.line([(x, 900), (x, 1120)], LINEW, 6)
        p.rr([120, 525, 640, 675], 16, outline=(120, 132, 152), width=6)      # trolley shelter
        for x in (120, 380, 640):
            p.rect([x - 9, 517, x + 9, 535], fill=(150, 162, 182))
            p.rect([x - 9, 665, x + 9, 683], fill=(150, 162, 182))
    car_top(p, 220, 1010, (90, 150, 230))
    car_top(p, 820, 1010, (230, 200, 90))
    for k in range(4):
        trolley_top(p, row_x(k), ROW_Y, 0.0, 0.8, lock_col=LOCK_D)
    for i, ((sx, sy), sa) in enumerate(STRAYS):
        t0 = a6 + 0.15 + i * 0.32
        u = eio(prog(t, t0, t0 + 1.05))
        tx, ty = row_x(4 + i), ROW_Y
        x = lerp(sx, tx, u); y = lerp(sy, ty, u) - 60 * math.sin(math.pi * u) * (1 if i % 2 else -1)
        ang = lerp(sa, round(sa / (2 * math.pi)) * 2 * math.pi, u)
        if i == 3:
            # the last one: leave yours out (line 7), then someone else brings it back
            go = eio(prog(t, a7 - 0.1, P(7, 1) - 0.1))
            bk = eio(prog(t, WT(7, 6) - 0.1, WT(7, 9) - 0.05))
            v = go * (1 - bk)
            x = lerp(x, 600, v); y = lerp(y, 830, v)
            ang = ang + lerp(0, -0.9, v)
            glow = prog(t, a7, a7 + 0.3) * (1 - prog(t, WT(7, 9) + 0.2, WT(7, 9) + 0.5))
            trolley_top(p, x, y, ang, 0.8, glow=glow, t=t)
            if 0 < bk < 1:
                p.arrow((x + 210, y + 130 * (1 - bk) + 20), (x + 120, y + 60), WHITE, 12, 34)
        else:
            trolley_top(p, x, y, ang, 0.8)
    kb = bump(t, WT(6, 5) - 0.1, WT(6, 5) + 0.2, WT(6, 9) - 0.3, WT(6, 9) - 0.1)
    if kb > 0:
        pill(p, 760, 750, "BACK IN THE ROW", kb, bg=YEL, size=40)
        tick(p, 760, 840, 34, prog(t, WT(6, 8), WT(6, 8) + 0.3) * kb)
    # the Aldi card
    ca = eback(prog(t, WT(6, 9) - 0.35, WT(6, 9) + 0.05)) * (1 - eio(prog(t, a7 - 0.35, a7 - 0.05)))
    if ca > 0.001:
        dy = (1 - ca) * 800
        x0, y0, x1, y1 = 120, 600 + dy, 960, 1110 + dy
        p.shadow([x0, y0, x1, y1], 34, dy=14, blur=18, alpha=140)
        with p.flat():
            p.rr([x0, y0, x1, y1], 34, fill=PANEL)
            p.rr([x0, y0, x1, y1], 34, outline=(70, 90, 120), width=4)
        kq = prog(t, WT(6, 14) - 0.2, WT(6, 14) + 0.1)
        if kq > 0:
            coin(p, 330, 800 + dy, 125, kq, spin=0.25 * math.sin(t * 2), kind="silver", label="25")
            p.text((330, 975 + dy), "CENTS", f2("anton", 40), SILVER_L)
        kv = prog(t, WT(6, 18), WT(6, 18) + 0.3)
        vest(p, 740, 790 + dy, 0.95, kv)
        kx = prog(t, WT(6, 20), WT(6, 20) + 0.3)
        cross(p, 740, 790 + dy, 95, kx, t - WT(6, 20))
        pill(p, 740, 1010 + dy, "NO EXTRA STAFF", kx, bg=WHITE, size=40)
    pill(p, 540, 465, "ALDI IN THE US", bump(t, WT(6, 9) - 0.1, WT(6, 9) + 0.2, a7 - 0.3, a7 - 0.1), bg=WHITE, size=48)
    ky = bump(t, P(7, 0), P(7, 0) + 0.3, WT(7, 5), WT(7, 5) + 0.2)
    if ky > 0:
        pill(p, 540, 465, "LEAVE YOURS OUT...", ky, bg=WHITE, size=48)
    kw = bump(t, WT(7, 5), WT(7, 5) + 0.3, WT(7, 9), WT(7, 9) + 0.2)
    if kw > 0:
        pill(p, 540, 465, "SOMEONE ELSE RETURNS IT", kw, bg=WHITE, size=42)
    tc = WT(7, 9)
    lift = eo(prog(t, tc, tc + 0.5))
    if lift > 0:
        lx, ly = row_x(7) + 0.8 * 86, ROW_Y
        cx, cy = lerp(lx, 640, lift), lerp(ly, 800, lift)
        coin(p, cx, cy, 30 + 80 * lift, 1.0, spin=lift * 6.3, label="1")
        for j in range(6):
            a = j * math.pi / 3 + t * 1.5
            sparkle(p, cx + (140 * lift + 20) * math.cos(a), cy + (140 * lift + 20) * math.sin(a), 18 * pulse(t + j * 0.17, 0.5) * lift + 4)
        pill(p, 540, 465, "THEY GET YOUR COIN", lift, bg=YEL, size=46)

# ================= scene 5: the 12-sided pound =================
STORE_GRID = (20, 10)
def store_icon(p, x, y, col, s=1.0):
    p.poly([(x - 15 * s, y - 4 * s), (x, y - 17 * s), (x + 15 * s, y - 4 * s)], col)
    p.rect([x - 12 * s, y - 4 * s, x + 12 * s, y + 13 * s], fill=col)
    p.rect([x - 4 * s, y + 3 * s, x + 4 * s, y + 13 * s], fill=INK)

def mini_lock(p, cx, cy, sc, col=LOCKC, k=1.0):
    if k <= 0: return None
    sc *= eback(clamp(k))
    T = lambda x, y: (cx + x * sc, cy + y * sc)
    p.rr([*T(60, -30), *T(250, 40)], 12 * sc, fill=STEEL)
    with p.flat():
        p.circle(*T(185, 5), 46 * sc, fill=STEEL_D)
        p.circle(*T(185, 5), 40 * sc, fill=(44, 52, 70))
    p.rr([*T(-150, -90), *T(110, 90)], 26 * sc, fill=col)
    with p.flat():
        p.rr([*T(-136, -80), *T(96, -68)], 6 * sc, fill=mix(col, WHITE, 0.4))
    return T(185, 5)

@V.scene(8, 9)
def newpound(p, t, L):
    a8, e8 = L(8); a9, e9 = L(9)
    tb = WT(8, 8) - 0.2                         # phase B: "Tesco's"
    kb = eio(prog(t, tb, tb + 0.5))
    ko = eback(prog(t, a8 - 0.3, a8 + 0.05))
    ox = lerp(290, -300, kb)
    coin(p, ox, 690, 125, ko, label="£1")
    pill(p, ox, 880, "OLD: ROUND", bump(t, a8, a8 + 0.3, WT(8, 2) - 0.1, WT(8, 2) + 0.1), bg=WHITE, size=40)
    roll = eo(prog(t, a8 - 0.1, WT(8, 2) + 0.1))
    nx = lerp(1250, 760, roll)
    rot = (1 - roll) * 6
    nx = lerp(nx, 270, kb); ny = lerp(690, 600, kb)
    nr = lerp(135, 80, kb)
    tr = (WT(8, 14) - 0.2, WT(8, 15) + 0.1)
    try_u = prog(t, *tr)
    fitted = prog(t, WT(9, 9) - 0.1, WT(9, 10) + 0.3)
    pocket = None
    if kb > 0:
        drop_old = eio(prog(t, WT(9, 8) - 0.2, WT(9, 8) + 0.25))
        new_in = eback(prog(t, WT(9, 8) + 0.15, WT(9, 8) + 0.55))
        if drop_old < 1:
            pocket = mini_lock(p, 640, 640 + 700 * drop_old, 0.95, col=LOCKC, k=kb)
        if new_in > 0:
            pocket = mini_lock(p, 640, 640 - 700 * (1 - new_in), 0.95, col=(60, 170, 120), k=1.0)
            tick(p, 520, 640 - 700 * (1 - new_in), 40, prog(t, WT(9, 10), WT(9, 10) + 0.3))
        kp = prog(t, WT(8, 15), WT(8, 15) + 0.3) * (1 - prog(t, WT(9, 8) - 0.2, WT(9, 8)))
        padlock(p, 520, 560, kp, col=RED, s=0.8, open_=eio(prog(t, WT(9, 5) - 0.1, WT(9, 5) + 0.3)))
    if kb > 0 and pocket is not None:
        if fitted <= 0:
            if try_u > 0:
                h = math.sin(math.pi * clamp(try_u))
                nx = lerp(270, pocket[0], h * 0.85)
                ny = lerp(600, pocket[1] - 30, h)
        else:
            u = eo(fitted)
            nx, ny = lerp(270, pocket[0], u), lerp(600, pocket[1], u) - 120 * math.sin(math.pi * u)
            nr = lerp(80, 40, u)
    coin(p, nx, ny, nr, eback(prog(t, a8 - 0.1, a8 + 0.2)), sides=12, ang=rot + 0.1 * math.sin(t * 2), label="£1")
    k12 = bump(t, WT(8, 2) - 0.05, WT(8, 2) + 0.2, tb - 0.1, tb + 0.1)
    if k12 > 0:
        n_lit = int(clamp(prog(t, WT(8, 2), WT(8, 2) + 0.8)) * 12 + 0.5)
        for j in range(n_lit):
            a = rot + 0.1 * math.sin(t * 2) + 2 * math.pi * j / 12
            p.circle(nx + nr * 1.02 * math.cos(a), ny + nr * 1.02 * math.sin(a), 11, fill=YEL)
        pill(p, 760, 880, f"{max(1, n_lit)} SIDES", k12, bg=YEL, size=48)
    pill(p, 540, 465, "2017", bump(t, WT(8, 7) - 0.15, WT(8, 7) + 0.15, tb - 0.1, tb + 0.1), bg=WHITE, size=70)
    pill(p, 540, 465, "TESCO", bump(t, tb, tb + 0.3, a9 - 0.2, a9), bg=WHITE, size=60)
    if try_u > 0.45 and fitted <= 0:
        kc = prog(t, tr[0] + 0.45 * (tr[1] - tr[0]), tr[1])
        cross(p, 880, 540, 34, kc, t - tr[0])
        pill(p, 820, 790, "CAN'T TAKE IT", kc * (1 - prog(t, a9 - 0.2, a9)), bg=RED, fg=WHITE, size=40)
    kg = prog(t, WT(8, 10) - 0.2, WT(8, 10) + 0.2)
    if kg > 0:
        cols, rows = STORE_GRID
        sweep = prog(t, WT(8, 11), WT(8, 13) + 0.5)
        with p.flat():
            for r in range(rows):
                for c in range(cols):
                    idx = r * cols + c
                    x = 112 + c * 45; y = 880 + r * 26
                    lit = clamp(sweep * (cols * rows) - idx)
                    col = mix((70, 82, 104), ORANGE, lit)
                    if fitted > 0:
                        col = mix(col, GREEN, clamp(fitted * 2 - c / cols))
                    store_icon(p, x, y + (1 - eo(kg)) * 300, col, 0.85)
        k200 = prog(t, WT(8, 12) - 0.1, WT(8, 12) + 0.2)
        if k200 > 0:
            pill(p, 540, 1010, "NEARLY 200 STORES", k200 * (1 - prog(t, a9 - 0.2, a9)), bg=WHITE, size=46)
    ku = bump(t, a9 - 0.1, a9 + 0.2, WT(9, 6), WT(9, 6) + 0.2)
    if ku > 0:
        pill(p, 540, 465, "LEFT UNLOCKED", ku, bg=YEL, size=54)
    kn = prog(t, WT(9, 7), WT(9, 7) + 0.3)
    if kn > 0:
        pill(p, 540, 465, "NEW LOCKS FITTED", kn, bg=GREEN, size=50)

# ================= scene 6: your keys? + follow =================
def house_key(p, x, y, ang, sc, col):
    c, s = math.cos(ang), math.sin(ang)
    T = lambda lx, ly: (x + (lx * c - ly * s) * sc, y + (lx * s + ly * c) * sc)
    blade = [T(-8, 80), T(14, 80), T(14, 214), T(4, 226), T(-8, 226), T(-8, 204), T(-20, 194), T(-8, 184), T(-20, 170), T(-8, 160)]
    p.poly(blade, col)
    p.circle(*T(0, 46), 42 * sc, fill=col)
    with p.flat():
        p.circle(*T(0, 26), 11 * sc, fill=INK)

@V.scene(10, 11)
def outro(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    gone = eio(prog(t, a11 - 0.2, a11 + 0.15))
    if gone < 1:
        dy = -1150 * gone
        kin = eback(prog(t, a10 - 0.3, a10 + 0.1))
        rx, ry = 470, 560 + dy + (1 - kin) * 600
        sw = 0.22 * math.sin((t - a10) * 2.3) * math.exp(-(t - a10) * 0.3)
        hub = (rx, ry + 62)
        for ang0, kind in ((1.0, "key1"), (-0.9, "key2"), (0.0, "token")):
            ang = ang0 + sw
            if kind == "token":
                tx, ty = hub[0] - 150 * math.sin(ang), hub[1] + 150 * math.cos(ang)
                g = prog(t, WT(10, 4), WT(10, 4) + 0.3)
                if g > 0:
                    p.circle(tx, ty, 100 + 8 * pulse(t, 0.6), outline=YEL, width=7 * g)
                p.circle(tx, ty, 88, fill=TOKEN)
                with p.flat():
                    p.circle(tx, ty, 74, outline=TOKEN_D, width=5)
                    hx, hy = hub[0] - 72 * math.sin(ang), hub[1] + 72 * math.cos(ang)
                    p.circle(hx, hy, 12, fill=INK)
                p.line([hub, (hx, hy)], STEEL_L, 8)
                p.text((tx, ty + 26), "TROLLEY", f2("anton", 30), INK)
                trolley_top(p, tx - 4, ty - 14, 0.0, 0.32)
            else:
                house_key(p, hub[0], hub[1], ang, 1.1, STEEL_L if kind == "key1" else GOLD)
        p.circle(rx, ry, 62, outline=STEEL_L, width=12)
        kq = eback(prog(t, a10 + 0.2, a10 + 0.6))
        bob = 14 * abs(math.sin((t - a10) * 4))
        if kq > 0:
            p.text((830, 680 - bob + dy), "?", f2("anton", int(170 * kq) + 1), YEL)
        comment_bubble(p, 800, 480 + dy, prog(t, P(10, 1), P(10, 1) + 0.3), t, sc0=0.55)
        pill(p, 540, 1010 + dy, "TROLLEY TOKEN ON YOUR KEYS?", prog(t, WT(10, 2), WT(10, 2) + 0.3), bg=YEL, size=42)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    if fk > 0:
        pill(p, 575, 620, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 620, fk, t, a11 + 0.05)
        p.text((540, 770), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 900), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        for i in range(7):
            x = 150 + i * 130
            u = ((t * 0.8 + i * 0.37) % 1.0)
            coin(p, x, 990 + 140 * u * u, 26 * eback(fk), 1.0, spin=t * 3 + i)

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    c_drop, s_in, k_out, k_back, s_out, c2_drop, s2_in, k2_out = s1_times()
    out = [(0.0, "pop"), (c_drop[1] - 0.03, "clink"), (s_in[0], "slide"), (s_in[1], "click"), (k_out[0], "pop"), (k_out[0] + 0.05, "chain"),
           (k_back[1] - 0.05, "clack"), (s_out[0], "spring"), (s_out[0] + 0.1, "ding"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(c2_drop[1] - 0.05, "clink"), (s2_in[0], "slide"), (s2_in[1], "click"), (k2_out[0], "pop"), (k2_out[0] + 0.05, "chain"),
            (WT(1, 11), "chain"), (WT(1, 16), "pop"), (WT(1, 19), "click")]
    a2, e2 = L(2); a3, e3 = L(3); a4, e4 = L(4)
    out += [(a2 - 0.2, "pop"), (WT(2, 10), "pop"), (WT(2, 11), "whoosh"), (WT(2, 15), "slide"), (WT(2, 17) + 0.05, "thud"), (WT(2, 19), "pop"),
            (e2 - 0.1, "spring")]
    out += [(WT(3, 0), "clink"), (WT(3, 2), "slide"), (WT(3, 7), "click"), (WT(3, 7) + 0.05, "ding"), (WT(3, 11), "pop"), (WT(3, 15), "click"),
            (WT(3, 19), "slide"), (WT(3, 20), "chain")]
    out += [(WT(4, 1), "clack"), (WT(4, 4), "thud"), (WT(4, 7), "pop")]
    a5, e5, sw = s3_times()
    out += [(a5 - 0.2, "rattle"), (WT(5, 3), "thud"), (WT(5, 5), "chain"), (WT(5, 8) - 0.05, "clack"), (WT(5, 10), "click"),
            (WT(5, 16) - 0.1, "spring"), (WT(5, 21), "clink"), (WT(5, 21) + 0.1, "cash")]
    a6, e6 = L(6); a7, e7 = L(7)
    out += [(a6 + 0.15, "rattle"), (a6 + 0.8, "rattle"), (WT(6, 5), "pop"), (WT(6, 8), "ding"), (WT(6, 9) - 0.3, "whoosh"),
            (WT(6, 14) - 0.1, "clink"), (WT(6, 18), "pop"), (WT(6, 20), "thud")]
    out += [(a7 - 0.1, "rattle"), (WT(7, 6), "rattle"), (WT(7, 9), "clink"), (WT(7, 9) + 0.1, "cash")]
    a8, e8 = L(8); a9, e9 = L(9)
    out += [(a8 - 0.1, "pop"), (a8, "rattle"), (WT(8, 2), "pop"), (WT(8, 7), "pop"), (WT(8, 8) - 0.2, "whoosh"), (WT(8, 15) - 0.1, "boing"),
            (WT(8, 15) + 0.1, "thud"), (WT(8, 12), "pop")]
    out += [(WT(9, 5), "click"), (WT(9, 8), "whoosh"), (WT(9, 8) + 0.5, "clack"), (WT(9, 10), "clink"), (WT(9, 10) + 0.2, "ding")]
    a10, _ = L(10); a11, _ = L(11)
    out += [(a10, "pop"), (a10 + 0.1, "chain"), (WT(10, 2), "pop"), (P(10, 1), "pop"), (a11 + 0.05, "pop")]
    return out

if __name__ == "__main__":
    V.main()
