"""Episode 45 (long): Why is give way upside down? Posts 07:00 on 19 Dec 2026.
    python3 -I videos/2026-12-19-give-way-triangle/make.py tts | stills ... | render videos/2026-12-19-give-way-triangle.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "give-way-triangle", episode=45, title="Why is give way *upside down*?", music="pluck",
    lines=[
        "Bury this road sign in snow, and it still counts.",
        "In Austria, a round sign that's fully snowed over isn't valid. But a give way triangle still is, because you can tell it by its shape alone.",
        "In the nineteen sixty-eight Vienna treaty, warning triangles point up. Give way is the same triangle, flipped.",
        "America's rulebook goes further: that point-down shape is reserved for yield signs alone, just as the octagon is for stop.",
        "The road joins in too. A big triangle can be painted before the give way line, and its point aims straight at you, the driver who has to wait.",
        "In America, the line itself can be a row of little triangles, all pointing your way.",
        "America's first yield sign went up in Tulsa, Oklahoma, in nineteen fifty. It was yellow, and shaped like a keystone.",
        "By nineteen fifty-four, it was a yellow triangle, point down. In nineteen seventy-one, it turned red and white.",
        "Britain writes give way, America writes yield, and the treaty's own version has no words. The shape does the talking.",
        "What does the triangle say where you live? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "*Bury* this road sign in *snow*, and it still *counts*.",
        "In *Austria*, a *round* sign that's fully snowed over *isn't valid*. But a give way *triangle* still *is*, because you can tell it by its *shape* alone.",
        "In the *1968* Vienna treaty, warning triangles point *up*. Give way is the same triangle, *flipped*.",
        "*America's* rulebook goes further: that point-down shape is *reserved* for yield signs *alone*, just as the *octagon* is for stop.",
        "The *road* joins in too. A big *triangle* can be painted before the give way line, and its point aims straight at *you*, the driver who has to *wait*.",
        "In America, the line itself can be a row of little *triangles*, all pointing *your* way.",
        "America's first yield sign went up in *Tulsa*, Oklahoma, in *1950*. It was *yellow*, and shaped like a *keystone*.",
        "By *1954*, it was a yellow *triangle*, point down. In *1971*, it turned *red* and *white*.",
        "*Britain* writes give way, *America* writes yield, and the treaty's own version has *no words*. The *shape* does the talking.",
        "What does the triangle say where *you* live? Tell me in the *comments*.",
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
    rng = np.random.default_rng(45)
    if kind == "wind":                      # soft winter wind under the snowfall
        n = int(3.2 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        lo = np.convolve(noise, np.ones(60) / 60, "same")
        return 0.9 * lo * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * tt)) * _env2(n, sr, 0.6, 1.0)
    if kind == "spray":                     # paint spray hiss
        n = int(0.9 * sr)
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(3) / 3, "same")
        return 0.22 * hi * _env2(n, sr, 0.05, 0.2)
    if kind == "car":                       # passing car
        n = int(1.3 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        lo = np.convolve(noise, np.ones(25) / 25, "same")
        k = np.exp(-((tt - 0.65) / 0.3) ** 2)
        hum = 0.25 * np.sin(2 * np.pi * np.cumsum(90 + 30 * (tt < 0.65)) / sr)
        return (0.7 * lo + hum) * k
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
SIGN_R, SIGN_W, SIGN_K = (214, 38, 48), (246, 246, 242), (24, 24, 30)
SIGN_Y, SIGN_YD = (252, 204, 44), (30, 28, 24)
SNOW, SNOW_S = (236, 242, 250), (196, 210, 228)
POST = (128, 136, 150)
GHOST = (168, 180, 198)
ROAD, ROAD_L, KERB = (58, 62, 70), (84, 90, 100), (120, 128, 140)
GRASS = (34, 56, 52)
PAINT = (240, 240, 234)
CAR, CAR_D = (90, 170, 255), (50, 110, 190)
CAR2, CAR3 = (255, 140, 66), (160, 120, 230)
PAPER, PAPER_D = (242, 236, 220), (204, 194, 170)
INKP = (46, 42, 36)
FLAG_R = (200, 16, 46)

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

# ---------------- shapes ----------------
def reg_pts(cx, cy, a, n, rot, r=0.0, m=7):
    """Regular n-gon with inradius a; rot = angle of vertex 0 (pi/2 = pointing down); corners rounded by r."""
    Ri = (a - r) / math.cos(math.pi / n)
    pts = []
    for k in range(n):
        th = rot + 2 * math.pi * k / n
        vx, vy = cx + Ri * math.cos(th), cy + Ri * math.sin(th)
        if r <= 0:
            pts.append((vx, vy)); continue
        for j in range(m + 1):
            ph = th - math.pi / n + (2 * math.pi / n) * j / m
            pts.append((vx + r * math.cos(ph), vy + r * math.sin(ph)))
    return pts

DOWN, UP = math.pi / 2, -math.pi / 2

def tri_sign(p, cx, cy, a, rot=DOWN, border=SIGN_R, face=SIGN_W, bw=0.25, snow=0.0, words=None, tcol=SIGN_K, tsize=None, shadow=True):
    """Give way style triangle. words: list of text lines drawn in the wide part (point-down only)."""
    if a <= 1: return
    k = snow
    if shadow:
        sh = reg_pts(cx, cy + 10, a, 3, rot, a * 0.17)
        p.poly(sh, (6, 10, 20))
    p.poly(reg_pts(cx, cy, a, 3, rot, a * 0.17), mix(border, SNOW, k))
    p.poly(reg_pts(cx, cy, a * (1 - bw), 3, rot, a * 0.09), mix(face, SNOW, k))
    if words and k < 0.98:
        ts = tsize or a * 0.36
        n = len(words)
        for i, w in enumerate(words):
            y = cy - a * 0.34 + (i - (n - 1) / 2) * ts * 1.05
            p.text((cx, y), w, f2("dm", max(6, int(ts))), mix(tcol, SNOW, k))

def tri_outline(p, cx, cy, a, rot, u, col=YEL, width=10):
    """Trace the sign's outline, fraction u of the way round."""
    if u <= 0: return
    pts = reg_pts(cx, cy, a + 8, 3, rot, a * 0.2, m=10)
    pts = pts + [pts[0]]
    n = max(2, int(len(pts) * clamp(u)))
    p.line(pts[:n], col, width)

def snow_cap_line(p, x0, x1, y, k, t, r0=20):
    """Lumpy snow sitting on a horizontal edge."""
    if k <= 0: return
    n = max(3, int((x1 - x0) / 30))
    for i in range(n):
        x = lerp(x0, x1, i / (n - 1))
        r = r0 * k * (0.75 + 0.25 * math.sin(i * 2.3))
        p.circle(x, y - r * 0.35, r, fill=SNOW)

def round_sign(p, cx, cy, r, snow=0.0, t=0.0):
    k = snow
    p.circle(cx, cy + 10, r, fill=(6, 10, 20))
    p.circle(cx, cy, r, fill=mix(SIGN_R, SNOW, k))
    p.circle(cx, cy, r * 0.78, fill=mix(SIGN_W, SNOW, k))
    if k < 0.98:
        p.text((cx, cy + 4), "30", f2("anton", int(r * 0.95)), mix(SIGN_K, SNOW, k))
    if k > 0:
        for i in range(9):
            ang = math.radians(-155 + i * 16)
            rr = 22 * k * (0.8 + 0.2 * math.sin(i * 1.7))
            p.circle(cx + (r - 6) * math.cos(ang), cy + (r - 6) * math.sin(ang) - rr * 0.3, rr, fill=SNOW)

def post(p, x, y0, y1, w=22):
    p.rect([x - w / 2, y0, x + w / 2, y1], fill=POST)

# snowflakes: (x, y0, r, speed, phase)
_RNG = np.random.default_rng(19)
FLAKES = [(float(_RNG.uniform(60, 1000)), float(_RNG.uniform(0, 860)), float(_RNG.uniform(3, 9)),
           float(_RNG.uniform(70, 160)), float(_RNG.uniform(0, 6.28))) for _ in range(90)]

def snowfall(p, t, front, dens=1.0):
    for i, (x0, y0, r, sp, ph) in enumerate(FLAKES):
        if (r > 6.2) != front: continue
        if i / len(FLAKES) > dens: continue
        y = 300 + (y0 + sp * t) % 850
        x = x0 + 16 * math.sin(t * 1.4 + ph)
        p.circle(x, y, r, fill=SNOW if front else (200, 212, 230))

def snowbank(p, t, h=0.0):
    p.rr([60, 1070 - h, 1000, 1150], 30, fill=SNOW_S)
    for i in range(12):
        x = 90 + i * 76
        r = 44 + 10 * math.sin(i * 1.9)
        p.circle(x, 1088 - h, r, fill=SNOW)

def austria_flag(p, cx, cy, k):
    if k <= 0: return
    w, h = 70 * eback(k), 46 * eback(k)
    p.rect([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 6], fill=FLAG_R)
    p.rect([cx - w / 2, cy - h / 6, cx + w / 2, cy + h / 6], fill=(246, 246, 246))
    p.rect([cx - w / 2, cy + h / 6, cx + w / 2, cy + h / 2], fill=FLAG_R)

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

def arrow_to(p, a, b, k, col=YEL, width=9, head=28):
    if k <= 0: return
    e = (lerp(a[0], b[0], eo(clamp(k))), lerp(a[1], b[1], eo(clamp(k))))
    p.arrow(a, e, col, width, head)

# ---------------- asks (comment + follow), top slot ----------------
TOP = 372
ASK = (4.0, 8.0)
FOLLOW = (8.75, 12.6)
QTEXT = "WHAT DOES YOUR GIVE WAY SIGN SAY?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 118, TOP, kq, t, sc0=0.34)
        pill(p, 588, TOP, QTEXT, kq, bg=WHITE, size=30)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: snow test ----------------
RX, RY, RR = 280, 690, 160          # round sign
TX, TY, TA = 760, 700, 118          # triangle (inradius)
COVER = (0.45, 1.85)

def s1_marks():
    a1, e1 = V.L(1)
    return dict(cross=1.95, tick=2.35, austria=WT(1, 1), round=WT(1, 3), invalid=WT(1, 9),
                tri=WT(1, 15), valid=WT(1, 16), shape=WT(1, 25), end=e1)

@V.scene(0, 1)
def snow_test(p, t, L):
    m = s1_marks()
    k_in = eback(prog(t, 0.0, 0.35))
    cover = eio(prog(t, *COVER))
    snowfall(p, t, front=False)
    snowbank(p, t, h=18 * cover)
    # posts and signs
    post(p, RX, RY + RR - 10, 1080)
    post(p, TX, TY + 2 * TA - 30, 1080)
    sc = lerp(0.6, 1.0, k_in)
    round_sign(p, RX, RY, RR * sc, snow=cover, t=t)
    tri_sign(p, TX, TY, TA * sc, snow=cover, words=["GIVE", "WAY"], tsize=TA * 0.4)
    side = 2 * math.sqrt(3) * TA
    snow_cap_line(p, TX - side / 2 + 30, TX + side / 2 - 30, TY - TA, cover, t)
    # round sign: could be anything now
    if t > COVER[1]:
        opts = ["?", "30?", "50?", "NO ENTRY?"]
        j = int((t - COVER[1]) / 0.75) % len(opts) if t > m["invalid"] else 0
        kk = prog(t, COVER[1], COVER[1] + 0.3)
        p.text((RX, RY + 4), opts[j], f2("anton", (64 if len(opts[j]) < 5 else 44) if j else 120), mix(SNOW, GHOST, kk))
    # verdicts
    cross(p, RX + 120, RY - 120, 46, prog(t, m["cross"], m["cross"] + 0.2), shake_t=t - m["cross"])
    tick(p, TX + 150, TY - 150, 46, prog(t, m["tick"], m["tick"] + 0.25))
    pulse_r = bump(t, m["round"] - 0.1, m["round"] + 0.2, m["round"] + 0.6, m["round"] + 0.9)
    if pulse_r > 0:
        p.circle(RX, RY, RR + 14 + 10 * pulse_r, outline=YEL, width=8 * pulse_r)
    pill(p, RX, 975, "NOT VALID", prog(t, m["invalid"] - 0.1, m["invalid"] + 0.25), bg=RED, fg=WHITE, size=40)
    pill(p, TX, 975, "STILL COUNTS", prog(t, 2.45, 2.75) * (1 - prog(t, m["valid"] - 0.1, m["valid"])), bg=GREEN, size=40)
    pill(p, TX, 975, "STILL VALID", prog(t, m["valid"], m["valid"] + 0.3), bg=GREEN, size=40)
    # shape alone: trace the outline
    tri_outline(p, TX, TY, TA, DOWN, eio(prog(t, m["shape"] - 0.2, m["shape"] + 0.8)))
    if t > m["shape"] + 0.8:
        g = pulse(t, 0.8)
        tri_outline(p, TX, TY, TA, DOWN, 1.0, col=mix(YEL, WHITE, g * 0.5), width=10)
    # Austria label (after the early asks have gone)
    ka = prog(t, max(m["austria"], ASK[0]) - 0.05, max(m["austria"], ASK[0]) + 0.25) * (1 - prog(t, m["shape"] - 0.3, m["shape"]))
    if ka > 0:
        pill(p, 560, 470, "IN AUSTRIA", ka, bg=WHITE, size=40)
        austria_flag(p, 366, 470, ka)
    pill(p, 540, 470, "KNOWN BY ITS SHAPE", prog(t, m["shape"] + 0.1, m["shape"] + 0.4), bg=YEL, size=40)
    snowfall(p, t, front=True)
    early_asks(p, t)

# ---------------- scene 2: Vienna treaty, the flip ----------------
BX, BY, BA = 540, 735, 120

def warn_mark(p, cx, cy, a, rot, k):
    """Exclamation mark that turns with the sign (rot measured from UP)."""
    if k <= 0: return
    ang = rot - UP
    def R(x, y):
        return (cx + x * math.cos(ang) - y * math.sin(ang), cy + x * math.sin(ang) + y * math.cos(ang))
    col = mix(SIGN_W, SIGN_K, k)
    bar = [R(-a * 0.07, -a * 0.62), R(a * 0.07, -a * 0.62), R(a * 0.045, a * 0.12), R(-a * 0.045, a * 0.12)]
    p.poly(bar, col)
    dx, dy = R(0, a * 0.32)
    p.circle(dx, dy, a * 0.085, fill=col)

@V.scene(2)
def vienna_flip(p, t, L):
    a, e = L(2)
    k_in = eback(prog(t, a - 0.3, a + 0.2))
    # treaty card
    cy = 440 + 6 * math.sin(t * 1.6)
    kc = eback(prog(t, a - 0.2, a + 0.3))
    if kc > 0:
        w, h = 460 * kc, 92 * kc
        p.rr([540 - w / 2, cy - h / 2, 540 + w / 2, cy + h / 2], 16, fill=PAPER, shadow=True)
        p.text((540, cy - 16 * kc), "ROAD SIGNS TREATY", f2("dm", max(6, int(30 * kc))), INKP)
        p.text((540, cy + 22 * kc), "VIENNA  ·  1968", f2("anton", max(6, int(34 * kc))), SIGN_R)
    # small warning triangles that stay pointing up
    kw = prog(t, WT(2, 5) - 0.1, WT(2, 5) + 0.3)
    for i, x in enumerate((150, 930)):
        kk = eback(clamp(kw * 1.4 - i * 0.4))
        if kk > 0:
            yy = 760 + 8 * math.sin(t * 2 + i)
            tri_sign(p, x, yy, 44 * kk, rot=UP, bw=0.28)
            warn_mark(p, x, yy, 44 * kk, UP, 1.0)
    # the big one flips
    f0, f1 = WT(2, 12) - 0.05, WT(2, 15) + 0.15
    u = eio(prog(t, f0, f1))
    rot = UP + math.pi * u
    bob = 6 * math.sin(t * 1.8)
    if u > 0.02:
        # ghost of where it started
        gp = reg_pts(BX, BY, BA, 3, UP, BA * 0.17)
        p.line(gp + [gp[0]], (80, 100, 130), 5)
    tri_sign(p, BX, BY + bob, BA * k_in, rot=rot, bw=0.25)
    warn_mark(p, BX, BY + bob, BA * k_in, rot, 1 - prog(t, f0, f0 + 0.35))
    # up/down arrows
    ku = bump(t, WT(2, 7) - 0.1, WT(2, 7) + 0.2, f0, f0 + 0.2)
    pill(p, 540, 1060, "POINT UP = WARNING", ku, bg=WHITE, size=42)
    kd = prog(t, f1 - 0.15, f1 + 0.15)
    pill(p, 540, 1060, "POINT DOWN = GIVE WAY", kd, bg=YEL, size=42)
    if u > 0 and u < 1:
        sparkle(p, BX + 210, BY - 120, 26 * math.sin(math.pi * u))
        sparkle(p, BX - 210, BY + 60, 20 * math.sin(math.pi * u))

# ---------------- scene 3: America's rulebook ----------------
def octagon(p, cx, cy, a, fill=SIGN_R, word=None, tsize=None):
    p.poly(reg_pts(cx, cy, a, 8, math.pi / 8, a * 0.08), fill)
    p.line(reg_pts(cx, cy, a * 0.88, 8, math.pi / 8, a * 0.06) + [reg_pts(cx, cy, a * 0.88, 8, math.pi / 8, a * 0.06)[0]], SIGN_W, max(2, a * 0.06))
    if word: p.text((cx, cy + 2), word, f2("dm", int(tsize or a * 0.5)), SIGN_W)

def diamond(p, cx, cy, a, fill=SIGN_Y):
    p.poly(reg_pts(cx, cy, a, 4, 0, a * 0.1), fill)
    p.line(reg_pts(cx, cy, a * 0.86, 4, 0, a * 0.08) + [reg_pts(cx, cy, a * 0.86, 4, 0, a * 0.08)[0]], SIGN_YD, max(2, a * 0.05))

def padlock(p, cx, cy, k, t0, t):
    if k <= 0: return
    s = eback(clamp(k))
    shut = eo(prog(t, t0 + 0.25, t0 + 0.5))
    lift = 14 * (1 - shut) * s
    p.arc([cx - 22 * s, cy - 50 * s - lift, cx + 22 * s, cy - 6 * s - lift], 180, 360, YEL, max(2, 9 * s))
    p.line([(cx - 22 * s, cy - 28 * s - lift), (cx - 22 * s, cy - 14 * s)], YEL, max(2, 9 * s))
    p.line([(cx + 22 * s, cy - 28 * s - lift), (cx + 22 * s, cy - 14 * s)], YEL, max(2, 9 * s))
    p.rr([cx - 34 * s, cy - 18 * s, cx + 34 * s, cy + 30 * s], 8 * s, fill=YEL)
    p.circle(cx, cy + 4 * s, 6 * s, fill=INK)

ROWS = [("yield", "YIELD", "ONLY"), ("stop", "STOP", "ONLY"), ("diamond", "WARNINGS", "MANY"), ("rect", "LOTS OF SIGNS", "MANY")]

@V.scene(3)
def rulebook(p, t, L):
    a, e = L(3)
    kp = eback(prog(t, a - 0.3, a + 0.25))
    y0 = lerp(1300, 0, kp)
    p.rr([110, 410 + y0, 970, 1130 + y0], 26, fill=PAPER, shadow=True)
    p.rr([110, 410 + y0, 970, 500 + y0], 26, fill=(40, 92, 176))
    p.rect([110, 470 + y0, 970, 500 + y0], fill=(40, 92, 176))
    p.text((540, 456 + y0), "AMERICA'S RULEBOOK: SIGN SHAPES", f2("dm", 34), WHITE)
    hy = {"yield": WT(3, 8), "stop": WT(3, 16)}
    for i, (kind, label, tag) in enumerate(ROWS):
        yy = 580 + i * 140 + y0
        kr = eo(prog(t, a + 0.15 + i * 0.12, a + 0.55 + i * 0.12))
        if kr <= 0: continue
        x_off = lerp(-60, 0, kr)
        dim = 0.0
        if kind in ("diamond", "rect"):
            dim = 0.55 * prog(t, hy["yield"] - 0.2, hy["yield"] + 0.2)
        hl = 0.0
        if kind in hy:
            hl = prog(t, hy[kind] - 0.1, hy[kind] + 0.2)
            if hl > 0:
                p.rr([130, yy - 62, 950, yy + 62], 18, fill=mix(PAPER, (255, 226, 120), hl * (0.75 + 0.25 * pulse(t, 0.9))))
        if i > 0:
            p.line([(150, yy - 70), (930, yy - 70)], PAPER_D, 3)
        ix = 225 + x_off
        if kind == "yield":
            tri_sign(p, ix, yy - 14, 36, bw=0.3, shadow=False)
        elif kind == "stop":
            octagon(p, ix, yy, 50)
        elif kind == "diamond":
            diamond(p, ix, yy, 46)
        else:
            p.rr([ix - 58, yy - 38, ix + 58, yy + 38], 8, fill=SIGN_W, outline=SIGN_K, width=4)
        col = mix(INKP, PAPER_D, dim)
        p.text((330 + x_off, yy), label, f2("anton", 54), col, anchor="lm")
        if tag == "ONLY":
            padlock(p, 860, yy, hl, hy[kind], t)
            pill(p, 760, yy, "ONLY", hl, bg=INK, fg=YEL, size=32)
        else:
            p.text((870, yy), "SHARED", f2("dm", 30), mix(GHOST, PAPER_D, dim), anchor="mm")

# ---------------- scene 4: the road joins in ----------------
SRX0, SRX1 = 380, 700         # side road
MR0, MR1 = 420, 620           # main road band
GL = 650                      # give way line
TRI_BASE, TRI_TIP = 700, 880  # painted triangle

def car_up(p, cx, cy, col, glow=0.0):
    if glow > 0:
        p.circle(cx, cy - 92, 34 * glow, fill=(255, 236, 160))
    p.rr([cx - 46, cy - 78, cx + 46, cy + 78], 26, fill=col, shadow=True)
    p.rr([cx - 36, cy - 46, cx + 36, cy - 14], 10, fill=(26, 34, 52))
    p.rr([cx - 34, cy - 8, cx + 34, cy + 34], 10, fill=mix(col, WHITE, 0.25))
    p.rr([cx - 32, cy + 40, cx + 32, cy + 60], 8, fill=(26, 34, 52))
    p.circle(cx - 28, cy - 72, 7, fill=(255, 240, 180)); p.circle(cx + 28, cy - 72, 7, fill=(255, 240, 180))

def car_h(p, cx, cy, col, dirn):
    p.rr([cx - 74, cy - 40, cx + 74, cy + 40], 24, fill=col)
    fx = cx + 30 * dirn
    p.rr([fx - 16, cy - 32, fx + 16, cy + 32], 8, fill=(26, 34, 52))
    p.rr([cx - 26 * dirn - 22, cy - 30, cx - 26 * dirn + 22, cy + 30], 8, fill=mix(col, WHITE, 0.25))

def traffic(p, t, a4, a5):
    """Cars along the main road. UK (drive on the left) until the American line, then mirrored."""
    for lane, (y, base_dir) in enumerate(((475, -1), (565, 1))):
        for n in range(-2, 12):
            t0 = 26.0 + n * 3.4 + lane * 1.7
            if not (t0 <= t < t0 + 1.8): continue
            us = t0 >= a5 - 0.5
            d = -base_dir if us else base_dir
            u = (t - t0) / 1.8
            x = lerp(-60, 1140, u) if d > 0 else lerp(1140, -60, u)
            fade = clamp(min(x - 40, 1020 - x) / 120)
            if fade <= 0: continue
            col = mix(ROAD, [CAR2, CAR3, (90, 200, 150)][n % 3], fade)
            car_h(p, x, y, col, d)

def road_base(p):
    p.rect([60, 380, 1000, 1150], fill=GRASS)
    p.rect([60, MR0, 1000, MR1], fill=ROAD)
    p.rect([SRX0, MR1 - 2, SRX1, 1150], fill=ROAD)
    p.rect([60, MR0 - 10, 1000, MR0], fill=KERB)
    p.rect([60, MR1, SRX0, MR1 + 10], fill=KERB); p.rect([SRX1, MR1, 1000, MR1 + 10], fill=KERB)
    p.rect([SRX0 - 10, MR1, SRX0, 1150], fill=KERB); p.rect([SRX1, MR1, SRX1 + 10, 1150], fill=KERB)
    for x in range(70, 1000, 90):
        p.rect([x, 516, x + 50, 524], fill=PAINT)

def shark_teeth(p, k_list, col=PAINT):
    n = len(k_list)
    w = (SRX1 - SRX0 - 20) / n
    for i, k in enumerate(k_list):
        if k <= 0: continue
        cx = SRX0 + 10 + w * (i + 0.5)
        bw, h = w * 0.74 * eback(k), w * 1.1 * eback(k)
        p.poly([(cx - bw / 2, GL - 26), (cx + bw / 2, GL - 26), (cx, GL - 26 + h)], col)

@V.scene(4, 5)
def road(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5)
    road_base(p)
    # give way line (UK style, double dashes) fades for the American line
    kl = 1 - prog(t, WT(5, 2), WT(5, 3) + 0.2)
    if kl > 0:
        for row in (GL - 12, GL + 8):
            for x in range(SRX0 + 12, SRX1 - 20, 46):
                p.rect([x, row, x + 28, row + 10], fill=mix(ROAD, PAINT, kl))
    # big painted triangle, painted from its base to its point
    t_paint = WT(4, 10) - 0.15
    kp = eio(prog(t, t_paint, t_paint + 1.0))
    kt = 1 - prog(t, a5 - 0.2, a5 + 0.4)
    if kp > 0 and kt > 0:
        yb, yt = TRI_BASE, lerp(TRI_BASE, TRI_TIP, kp)
        hw = 92 * (1 - (yt - TRI_BASE) / (TRI_TIP - TRI_BASE)) if kp < 1 else 0
        colp = mix(ROAD, PAINT, kt)
        p.poly([(540 - 92, yb), (540 + 92, yb), (540 + hw, yt), (540 - hw, yt)], colp)
        if kp < 1:      # spray nozzle
            p.circle(540, yt, 10 + 4 * math.sin(t * 40), fill=(255, 255, 255))
        inner = 0.55
        if kp >= 1:
            p.poly([(540 - 92 * inner, yb + 30), (540 + 92 * inner, yb + 30), (540, yb + 30 + (TRI_TIP - TRI_BASE - 30) * inner)], ROAD)
    # your car: waits at the bottom, then creeps up to the line in America
    cy = 1072 + 3 * math.sin(t * 9)
    cy = lerp(cy, GL + 110, eio(prog(t, WT(5, 7), WT(5, 13))))
    car_up(p, 540, cy, CAR, glow=0.0)
    pill(p, 540, cy, "YOU", prog(t, WT(4, 22) - 0.1, WT(4, 22) + 0.2), bg=WHITE, size=32)
    # arrow from the triangle's point to you
    ka = prog(t, WT(4, 18) - 0.1, WT(4, 22)) * kt
    if ka > 0:
        arrow_to(p, (540, TRI_TIP + 8), (540, 978), ka, col=YEL, width=10, head=30)
    pill(p, 228, 860, "POINTS AT YOU", prog(t, WT(4, 21), WT(4, 22) + 0.2) * kt, bg=YEL, size=34)
    pill(p, 228, 1060, "YOU WAIT", prog(t, WT(4, 28) - 0.1, WT(4, 28) + 0.2) * kt, bg=WHITE, size=34)
    # American yield line: a row of little triangles
    nt = 6
    ks = [prog(t, WT(5, 8) + i * 0.12, WT(5, 8) + i * 0.12 + 0.3) for i in range(nt)]
    glow = [0.5 + 0.5 * math.sin((t - WT(5, 13)) * 8 - i * 0.8) if t > WT(5, 13) else 0 for i in range(nt)]
    for i in range(nt):
        pass
    shark_teeth(p, ks)
    if t > WT(5, 13):
        shark_teeth(p, [1.0] * nt, col=mix(PAINT, YEL, 0.6 * pulse(t, 0.6)))
    pill(p, 228, 720, "USA: YIELD LINE", prog(t, WT(5, 1) - 0.1, WT(5, 1) + 0.2), bg=WHITE, size=30)
    pill(p, 228, 800, "ALL POINT AT YOU", prog(t, WT(5, 13), WT(5, 14) + 0.2), bg=YEL, size=28)
    traffic(p, t, a4, a5)

# ---------------- scene 5: history ----------------
YEARS = [(1950, 200), (1954, 330), (1971, 880)]

def morph_sign(p, t, cx, top, k_tri, k_red, words_k):
    """Keystone (k_tri=0) to point-down triangle (k_tri=1); yellow to red/white with k_red."""
    side = 400
    keystone = [(cx - 200, top), (cx + 200, top), (cx + 120, top + 280), (cx - 120, top + 280)]
    tri = [(cx - side / 2, top), (cx + side / 2, top), (cx, top + side * math.sqrt(3) / 2), (cx, top + side * math.sqrt(3) / 2)]
    pts = [(lerp(a[0], b[0], k_tri), lerp(a[1], b[1], k_tri)) for a, b in zip(keystone, tri)]
    ccx = cx
    ccy = lerp(top + 140, top + side * math.sqrt(3) / 6, k_tri)
    border = mix(SIGN_YD, SIGN_R, k_red)
    face = mix(SIGN_Y, SIGN_W, k_red)
    inset = lerp(0.88, 0.74, k_red)
    p.poly([(x + 0, y + 12) for x, y in pts], (6, 10, 20))
    p.poly(pts, border)
    p.poly([(ccx + (x - ccx) * inset, ccy + (y - ccy) * inset) for x, y in pts], face)
    tcol = mix(SIGN_YD, SIGN_R, k_red)
    ys = lerp(top + 100, top + 92, k_tri)
    p.text((cx, ys), "YIELD", f2("anton", int(lerp(78, 66, k_tri) - 6 * k_red)), tcol)
    kw = words_k
    if kw > 0.02:
        sz = int(lerp(32, 22, k_tri))
        p.text((cx, lerp(top + 172, top + 150, k_tri)), "RIGHT OF WAY", f2("dm", sz), mix(face, tcol, kw))

@V.scene(6, 7)
def history(p, t, L):
    a6, e6 = L(6); a7, e7 = L(7)
    t54, t71 = WT(7, 1), WT(7, 10)
    yr = 1950 if t < t54 else (1954 if t < t71 else 1971)
    t_yr = a6 + 0.1 if t < t54 else (t54 if t < t71 else t71)
    start = {1950: 2026, 1954: 1950, 1971: 1954}[yr]
    big_number(p, t, t_yr, yr, cy=470, size=150, start=start, dur=0.6, fill=YEL)
    k_tri = eio(prog(t, t54 - 0.1, t54 + 0.7))
    k_red = eio(prog(t, t71 - 0.05, t71 + 0.6))
    words_k = 1 - prog(t, t71 - 0.05, t71 + 0.3)
    ks = eback(prog(t, a6 - 0.2, a6 + 0.3))
    bob = 5 * math.sin(t * 1.7)
    if ks > 0:
        morph_sign(p, t, 540, 585 + bob + (1 - ks) * 600, k_tri, k_red, words_k)
    # pills
    pill(p, 540, 990, "TULSA, OKLAHOMA", bump(t, WT(6, 7) - 0.1, WT(6, 7) + 0.2, WT(6, 13) - 0.2, WT(6, 13)), bg=WHITE, size=40)
    pill(p, 540, 990, "YELLOW", bump(t, WT(6, 13) - 0.05, WT(6, 13) + 0.2, WT(6, 18) - 0.2, WT(6, 18)), bg=SIGN_Y, size=40)
    # keystone in an arch
    kk = bump(t, WT(6, 18) - 0.1, WT(6, 18) + 0.25, t54 - 0.3, t54)
    if kk > 0:
        s = eback(kk)
        acx, acy = 870, 700
        for i in range(7):
            a0, a1 = math.radians(180 + i * 180 / 7 + 1.5), math.radians(180 + (i + 1) * 180 / 7 - 1.5)
            r0, r1 = 58 * s, (118 if i == 3 else 100) * s
            if i == 3:
                a0, a1 = a0 - math.radians(3), a1 + math.radians(3)
                lift = 10 * s * (1 - eo(prog(t, WT(6, 18), WT(6, 18) + 0.4)))
            else:
                lift = 0
            pts = [(acx + r1 * math.cos(a0), acy + r1 * math.sin(a0) - lift), (acx + r1 * math.cos(a1), acy + r1 * math.sin(a1) - lift),
                   (acx + r0 * math.cos(a1), acy + r0 * math.sin(a1) - lift), (acx + r0 * math.cos(a0), acy + r0 * math.sin(a0) - lift)]
            p.poly(pts, SIGN_Y if i == 3 else (150, 140, 128))
        for x in (acx - 100 * s, acx + 58 * s):
            p.rect([x, acy, x + 42 * s, acy + 70 * s], fill=(150, 140, 128))
        pill(p, 870, 820, "KEYSTONE", kk, bg=SIGN_Y, size=30)
    pill(p, 540, 990, "POINT DOWN", bump(t, WT(7, 7) - 0.1, WT(7, 7) + 0.2, t71 - 0.2, t71), bg=YEL, size=40)
    pill(p, 430, 990, "RED", prog(t, WT(7, 13) - 0.05, WT(7, 13) + 0.2), bg=SIGN_R, fg=WHITE, size=40)
    pill(p, 650, 990, "WHITE", prog(t, WT(7, 15) - 0.05, WT(7, 15) + 0.2), bg=WHITE, size=40)
    # timeline
    p.rr([160, 1072, 920, 1082], 5, fill=(52, 72, 102))
    cur = 200 if t < t54 else (lerp(200, 330, eio(prog(t, t54, t54 + 0.6))) if t < t71 else lerp(330, 880, eio(prog(t, t71, t71 + 0.7))))
    p.rr([160, 1072, cur, 1082], 5, fill=YEL)
    for y_, x in YEARS:
        on = x <= cur + 1
        p.circle(x, 1077, 14 if on else 10, fill=YEL if on else (52, 72, 102))
        p.text((x, 1118), str(y_), f2("dm", 26), WHITE if on else MUTED)
    p.circle(cur, 1077, 20 + 3 * math.sin(t * 6), fill=WHITE)

# ---------------- scene 6: what the words say ----------------
SIGNS3 = [(280, 650, "BRITAIN", ["GIVE", "WAY"], SIGN_K), (800, 650, "AMERICA", ["YIELD"], SIGN_R), (540, 905, "THE TREATY", None, SIGN_K)]
LABEL3 = [(280, 505), (800, 505), (215, 965)]

@V.scene(8)
def words(p, t, L):
    a, e = L(8)
    t_shape = WT(8, 15)
    km = eio(prog(t, t_shape - 0.1, t_shape + 0.7))
    kwipe = prog(t, t_shape - 0.1, t_shape + 0.4)
    hits = [WT(8, 0), WT(8, 4), WT(8, 9)]
    for i, (x, y, name, wd, tc) in enumerate(SIGNS3):
        kin = eback(prog(t, hits[i] - 0.25, hits[i] + 0.15))
        if kin <= 0: continue
        bob = 6 * math.sin(t * 2 + i)
        cx = lerp(x, 540, km)
        cy = lerp(y, 720, km) + bob
        aa = lerp(95, 150, km) * kin
        wds = wd if kwipe < 0.5 else None
        if i == 2 or km < 0.95:
            tri_sign(p, cx, cy, aa, words=wds, tcol=tc, tsize=aa * (0.44 if wd and len(wd) == 1 else 0.37))
        kl = kin * (1 - prog(t, t_shape - 0.2, t_shape))
        lx, ly = LABEL3[i]
        pill(p, lx, ly, name, kl, bg=WHITE, size=30)
        if wd is None:
            pill(p, 865, 965, "NO WORDS", kl * prog(t, WT(8, 13) - 0.1, WT(8, 13) + 0.2), bg=YEL, size=30)
    if km > 0.9:
        tri_outline(p, 540, 720 + 6 * math.sin(t * 2 + 1), 150, DOWN, 1.0, col=mix(YEL, WHITE, 0.4 * pulse(t, 0.8)), width=12)
    pill(p, 540, 1060, "THE SHAPE DOES THE TALKING", prog(t, t_shape + 0.4, t_shape + 0.7), bg=YEL, size=40)

# ---------------- scene 7: comment ask + follow ----------------
@V.scene(9, 10)
def outro(p, t, L):
    a9, e9 = L(9); a10, e10 = L(10)
    gone = eio(prog(t, a10 - 0.25, a10 + 0.15))
    if gone < 1:
        dy = -1200 * gone
        opts = [["GIVE", "WAY"], ["YIELD"], ["?"], ["CEDA", "EL PASO"], ["?"]]
        j = int((t - a9) / 0.7) % len(opts)
        k1 = eback(prog(t, a9 - 0.3, a9 + 0.15))
        wd = opts[j]
        tri_sign(p, 540, 690 + dy + 5 * math.sin(t * 2), 140 * k1, words=wd,
                 tcol=SIGN_R if wd == ["YIELD"] else SIGN_K, tsize=140 * (0.5 if wd == ["?"] else (0.4 if len(wd) == 1 else 0.3)))
        comment_bubble(p, 850, 860 + dy, prog(t, WT(9, 8), WT(9, 8) + 0.3), t, sc0=0.5)
        pill(p, 540, 450 + dy, "WHERE YOU LIVE?", prog(t, WT(9, 5) - 0.1, WT(9, 5) + 0.2), bg=YEL, size=44)
        pill(p, 540, 1035 + dy, "TELL ME IN THE COMMENTS", prog(t, WT(9, 8), WT(9, 8) + 0.3), bg=WHITE, size=38)
    fk = prog(t, a10 + 0.05, a10 + 0.4)
    if fk > 0:
        pill(p, 575, 560, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 560, fk, t, a10 + 0.05)
        p.text((540, 720), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 850), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        tri_sign(p, 540, 990 + 4 * math.sin(t * 3), 50 * eback(fk), words=["GIVE", "WAY"], tsize=17)
        tick(p, 640, 950, 34, prog(t, a10 + 0.9, a10 + 1.2))

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    m = s1_marks()
    out = [(0.1, "pop"), (0.3, "wind"), (m["cross"], "thud"), (m["tick"], "ding"), (ASK[0], "pop"), (FOLLOW[0], "pop"),
           (m["invalid"], "pop"), (m["valid"], "ding"), (m["shape"], "whoosh")]
    a2, _ = L(2)
    out += [(a2, "pop"), (WT(2, 5), "pop"), (WT(2, 12) - 0.05, "whoosh"), (WT(2, 15) + 0.15, "ding")]
    out += [(WT(3, 8), "pop"), (WT(3, 8) + 0.3, "ding"), (WT(3, 16), "pop"), (WT(3, 16) + 0.3, "ding")]
    a4, _ = L(4); a5, _ = L(5)
    out += [(WT(4, 10) - 0.15, "spray"), (WT(4, 21), "pop"), (WT(4, 28), "pop"), (WT(5, 1), "pop"), (WT(5, 13), "ding")]
    for n in range(-2, 12):
        for lane in (0, 1):
            t0 = 26.0 + n * 3.4 + lane * 1.7
            if a4 - 0.2 <= t0 + 0.3 <= L(5)[1] and (n + lane) % 2 == 0:
                out.append((t0 + 0.3, "car"))
    out += [(WT(6, 7), "pop"), (WT(6, 13), "pop"), (WT(6, 18), "pop"), (WT(7, 1), "whoosh"), (WT(7, 10), "ding"),
            (WT(7, 13), "pop"), (WT(7, 15), "pop")]
    out += [(WT(8, 0), "pop"), (WT(8, 4), "pop"), (WT(8, 9), "pop"), (WT(8, 15), "whoosh")]
    a10, _ = L(10)
    out += [(WT(9, 5), "pop"), (WT(9, 8), "pop"), (a10 + 0.05, "pop"), (a10 + 0.9, "ding")]
    return out

if __name__ == "__main__":
    V.main()
