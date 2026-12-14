"""Episode 39 (long): How does an umbrella stay open? Posts 16:00 on 14 Dec 2026.
    python3 -I videos/2026-12-14-umbrella/make.py tts | stills ... | render videos/2026-12-14-umbrella.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "umbrella", episode=39, title="How does an umbrella *stay* *open*?",
    lines=[
        "Every time you open an umbrella, you build eight triangles.",
        "Each rib, the stretcher under it, and the shaft make a triangle. And a triangle with fixed sides can't change shape.",
        "Here's how you build them. All eight ribs hinge from one ring at the top, called the top notch.",
        "The stretchers hinge from the runner, the ring you slide up the shaft. Push it up, and they shove every rib outwards. A short slide in the middle swings the whole edge open.",
        "Then a tiny spring catch pops out under the runner, so it can't slide back down. That fixes the last side of all eight triangles at once.",
        "To close it, press that catch. The runner slides down, and a second catch lower down holds it shut.",
        "Automatic umbrellas hide a spring in the shaft. The button just lets it go, and the spring does the pushing.",
        "The ribs used to be whalebone. In the eighteen-fifties, Samuel Fox swapped in U-shaped steel.",
        "So next time it rains, look up. You're standing under eight locked triangles.",
        "Has the wind ever turned yours inside out? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Every time you open an umbrella, you build *eight* *triangles*.",
        "Each *rib*, the *stretcher* under it, and the *shaft* make a triangle. And a triangle with fixed sides *can't* change shape.",
        "Here's how you build them. All eight ribs *hinge* from one ring at the top, called the *top* *notch*.",
        "The stretchers hinge from the *runner*, the ring you slide up the shaft. Push it up, and they *shove* every rib outwards. A *short* slide in the middle swings the whole edge *open*.",
        "Then a tiny *spring* *catch* pops out under the runner, so it can't slide back down. That fixes the last side of all eight triangles at *once*.",
        "To close it, *press* that catch. The runner slides down, and a *second* catch lower down holds it *shut*.",
        "*Automatic* umbrellas hide a *spring* in the shaft. The button just lets it *go*, and the spring does the pushing.",
        "The ribs used to be *whalebone*. In the *1850s*, Samuel *Fox* swapped in *U-shaped* *steel*.",
        "So next time it rains, look *up*. You're standing under eight *locked* *triangles*.",
        "Has the wind ever turned yours *inside* *out*? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

from studio.kit import _phrase_spans, _phrases
from PIL import Image, ImageDraw

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _env2(n, sr, a=0.02, r=0.12):
    tt = np.arange(n) / sr
    return np.minimum(1, tt / a) * np.minimum(1, (n / sr - tt) / r)

def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(39)
    if kind == "click":                     # spring catch snapping out
        n = int(0.09 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(6) / 6, "same")
        tone = np.sin(2 * np.pi * 2600 * tt)
        return 0.8 * (0.7 * hi + 0.4 * tone) * np.exp(-tt / 0.012)
    if kind == "rain":                      # soft rain on fabric
        n = int(3.2 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        band = noise - np.convolve(noise, np.ones(30) / 30, "same")
        drops = np.zeros(n)
        for c in rng.uniform(0, 3.1, 90):
            i = int(c * sr); m = min(400, n - i); drops[i:i + m] += rng.uniform(0.3, 1) * np.exp(-np.arange(m) / 60)
        return 0.16 * (0.5 * band + drops) * _env2(n, sr, 0.4, 0.8)
    if kind == "gust":                      # wind gust
        n = int(1.6 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        lo = np.convolve(noise, np.ones(40) / 40, "same")
        sw = np.sin(np.pi * tt / tt[-1]) ** 2
        return 1.2 * lo * sw
    if kind == "flap":                      # canopy flipping inside out
        n = int(0.3 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        lo = np.convolve(noise, np.ones(10) / 10, "same")
        return 0.9 * lo * np.exp(-tt / 0.08)
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
CAN = [(40, 162, 150), (112, 82, 196)]
CAN_D = [(24, 110, 102), (76, 54, 140)]
METAL, METAL_D, METAL_L = (196, 204, 216), (122, 132, 148), (232, 238, 246)
HANDLE, HANDLE_D = (120, 78, 52), (86, 54, 36)
RUNC = (90, 170, 255)
SKIN = (236, 192, 156)
BONE, BONE_D = (238, 226, 198), (196, 180, 146)
RAIN = (150, 200, 255)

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

def glass_poly(p, pts, rgba):
    """Semi-transparent polygon, blended onto the layer."""
    SS = K.S
    xs = [x for x, y in pts]; ys = [y for x, y in pts]
    x0 = max(0, int(min(xs) * SS) - 2); y0 = max(0, int(min(ys) * SS) - 2)
    x1 = min(p.img.width, int(max(xs) * SS) + 3); y1 = min(p.img.height, int(max(ys) * SS) + 3)
    if x1 <= x0 or y1 <= y0: return
    tmp = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).polygon([(x * SS - x0, y * SS - y0) for x, y in pts], fill=rgba)
    p.img.alpha_composite(tmp, (x0, y0))

# ---------------- the umbrella frame ----------------
A_, S_, R_ = 240, 230, 470          # notch -> stretcher joint (along the rib), stretcher, whole rib
D_OPEN, D_SHUT = 190, 464           # runner distance below the notch
FS = [1.0, 0.707, 0.0, -0.707, -1.0]
def theta_of(d):
    return math.acos(clamp((A_ * A_ + d * d - S_ * S_) / (2 * A_ * d), -1, 1))
TH_OPEN = theta_of(D_OPEN)

def geom(cx, ny, d, sc=1.0, flip=0.0):
    th = theta_of(d)
    openk = clamp((th - 0.15) / (TH_OPEN - 0.15))
    bend = 0.22 * math.sin(th)
    tho = lerp(th - bend, 2.5, flip)
    thm = (th + tho) / 2
    ribs = []
    for f in FS:
        J = (cx + A_ * sc * math.sin(th) * f, ny + A_ * sc * math.cos(th))
        h = (R_ - A_) * sc / 2
        M = (J[0] + h * math.sin(thm) * f, J[1] + h * math.cos(thm))
        T = (M[0] + h * math.sin(tho) * f, M[1] + h * math.cos(tho))
        ribs.append((J, M, T))
    return dict(th=th, openk=openk, ribs=ribs, N=(cx, ny), R=(cx, ny + d * sc), sc=sc)

def brolly(p, cx, ny, d, sc=1.0, tri=0.0, feat=0.0, alpha=205, flip=0.0, glow=None, coil=False, button=0.0, lock=0.0):
    """Side view of a stick umbrella. d = runner distance below the top notch (D_SHUT closed .. D_OPEN open).
    tri: triangles lit 0..1 (or a count 0..8 when > 1 is wanted, pass tri_n in glow); feat: spotlight the right-hand triangle."""
    glow = glow or {}
    g = geom(cx, ny, d, sc, flip)
    N, Rn, ribs, ok = g["N"], g["R"], g["ribs"], g["openk"]
    # canopy panels (right to left)
    for k in range(4):
        (J1, M1, T1), (J2, M2, T2) = ribs[k], ribs[k + 1]
        sc_pts = []
        for j in range(1, 6):
            u = j / 6
            bul = 16 * sc * math.sin(math.pi * u) * ok * (1 - 2 * flip)
            sc_pts.append((lerp(T1[0], T2[0], u), lerp(T1[1], T2[1], u) - bul))
        pts = [(N[0], N[1] - 6 * sc), J1, M1, T1] + sc_pts + [T2, M2, J2]
        col = CAN[k % 2]
        if alpha >= 255: p.poly(pts, col)
        else: glass_poly(p, pts, col + (alpha,))
    # triangles
    tri_n = glow.get("tri_n", 8 if tri > 0 else 0)
    order = [0, 4, 1, 3]                        # outer pair first, then the inner pair
    if tri > 0 or feat > 0:
        for rank, idx in enumerate(order):
            if rank >= max(tri_n, 1 if feat > 0 else 0): break
            J = ribs[idx][0]
            a = 150 if idx in (0, 4) else 80
            if idx == 0: a = int(lerp(a, 210, feat))
            else: a = int(a * (1 - 0.6 * feat))
            glass_poly(p, [N, J, Rn], (255, 210, 63, int(a * max(tri, feat if idx == 0 else 0))))
    # shaft, ferrule, handle
    p.line([(cx, ny - 46 * sc), (cx, ny + 540 * sc)], mix(METAL_D, YEL, glow.get("shaft", 0)), 11 * sc)
    p.rr([cx - 6 * sc, ny - 58 * sc, cx + 6 * sc, ny - 36 * sc], 5 * sc, fill=METAL_L)
    if coil:
        top_y, seat = Rn[1] + 22 * sc, ny + 515 * sc
        glass_poly(p, [(cx - 22 * sc, top_y - 4), (cx + 22 * sc, top_y - 4), (cx + 22 * sc, seat + 8), (cx - 22 * sc, seat + 8)], (170, 220, 255, 70))
        n = 14
        pts = []
        for j in range(n * 2 + 1):
            y = lerp(top_y, seat, j / (n * 2))
            pts.append((cx + (16 * sc if j % 2 else -16 * sc), y))
        p.line(pts, (255, 214, 90), 5 * sc)
        p.rr([cx - 20 * sc, seat, cx + 20 * sc, seat + 10 * sc], 3, fill=METAL_D)
    p.rr([cx - 19 * sc, ny + 530 * sc, cx + 19 * sc, ny + 660 * sc], 14 * sc, fill=HANDLE)
    p.arc([cx - 88 * sc, ny + 615 * sc, cx + 2 * sc, ny + 715 * sc], 0, 180, HANDLE, 34 * sc)
    if button > 0:
        p.circle(cx + 21 * sc, ny + 560 * sc, 11 * sc * (1 + 0.25 * button), fill=RED)
    # stretchers
    for idx in (1, 3, 0, 4):
        J = ribs[idx][0]
        w = 7 if idx in (0, 4) else 4
        hl = glow.get("stretch", 0) * (1.0 if idx in (0, 4) else 0.6)
        if feat > 0 and idx != 0: hl *= (1 - feat)
        p.line([Rn, J], mix(METAL_D, RUNC, hl), w * sc)
    # ribs
    for idx in (1, 3, 2, 0, 4):
        J, M, T = ribs[idx]
        if idx in (0, 4):
            hl = glow.get("rib", 0) * (1.0 if (idx == 0 or feat == 0) else 0.3)
            p.line([N, J, M, T], mix(METAL, YEL, hl), 8 * sc)
            p.circle(T[0], T[1], 8 * sc, fill=DARK)
        else:
            p.line([N, J, M, T], CAN_D[idx % 2] if alpha >= 255 else METAL_D, 4 * sc)
        p.circle(J[0], J[1], 6 * sc, fill=METAL_L)
    # triangle outlines
    if tri > 0 or feat > 0:
        for rank, idx in enumerate(order[:2]):
            if rank >= max(tri_n, 1 if feat > 0 else 0): break
            J = ribs[idx][0]
            k = max(tri, feat if idx == 0 else 0) * (1 - 0.7 * feat * (idx != 0))
            if k > 0.05:
                p.line([N, J, Rn, N], mix(METAL_D, YEL, k), (4 + 4 * k) * sc)
    # top notch and runner
    gn = glow.get("notch", 0)
    if gn > 0:
        p.circle(cx, ny, (26 + 10 * pulse(glow.get("t", 0), 0.8)) * sc * gn, outline=YEL, width=5 * sc)
    p.rr([cx - 17 * sc, ny - 12 * sc, cx + 17 * sc, ny + 12 * sc], 6 * sc, fill=mix(DARK, YEL, gn))
    gr = glow.get("runner", 0)
    if gr > 0:
        p.circle(Rn[0], Rn[1], (34 + 10 * pulse(glow.get("t", 0), 0.8)) * sc * gr, outline=YEL, width=5 * sc)
    p.rr([cx - 20 * sc, Rn[1] - 24 * sc, cx + 20 * sc, Rn[1] + 24 * sc], 8 * sc, fill=mix(RUNC, YEL, 0.5 * gr))
    if lock > 0:
        padlock(p, Rn[0] - 70 * sc, Rn[1] + 4 * sc, 26 * sc * eback(clamp(lock)))
    return g

def padlock(p, cx, cy, r):
    if r <= 1: return
    p.arc([cx - r * 0.6, cy - r * 1.35, cx + r * 0.6, cy - r * 0.15], 180, 360, METAL_L, max(2, r * 0.22))
    p.line([(cx - r * 0.6, cy - r * 0.75), (cx - r * 0.6, cy - r * 0.35)], METAL_L, max(2, r * 0.22))
    p.line([(cx + r * 0.6, cy - r * 0.75), (cx + r * 0.6, cy - r * 0.35)], METAL_L, max(2, r * 0.22))
    p.rr([cx - r, cy - r * 0.45, cx + r, cy + r * 0.85], r * 0.25, fill=YEL)
    p.circle(cx, cy + r * 0.15, r * 0.18, fill=INK)

def top_badge(p, cx, cy, r, n_lit, k, t):
    """Top view of an open umbrella: 8 panels, lit one by one."""
    if k <= 0: return
    r *= eback(clamp(k))
    for i in range(8):
        a0, a1 = math.radians(-90 + i * 45), math.radians(-45 + i * 45)
        pts = [(cx, cy)] + [(cx + r * math.cos(lerp(a0, a1, u / 6)), cy + r * math.sin(lerp(a0, a1, u / 6))) for u in range(7)]
        lit = i < n_lit
        p.poly(pts, CAN[i % 2] if lit else (58, 70, 92))
    for i in range(8):
        a = math.radians(-90 + i * 45)
        p.line([(cx, cy), (cx + r * math.cos(a), cy + r * math.sin(a))], YEL if i < n_lit else (90, 104, 128), 4)
    p.circle(cx, cy, r * 0.42, fill=INK)
    p.text((cx, cy + 2), str(int(n_lit)), f2("anton", max(8, int(r * 0.6))), YEL)

def finger(p, x, y, ang, k=1.0, length=150, w=52):
    """A simple cartoon fingertip pointing along ang (radians), tip at (x, y)."""
    if k <= 0: return
    ux, uy = math.cos(ang), math.sin(ang)
    bx, by = x - ux * length, y - uy * length
    p.line([(bx, by), (x - ux * w * 0.4, y - uy * w * 0.4)], SKIN, w)
    p.circle(x - ux * w * 0.4, y - uy * w * 0.4, w / 2, fill=SKIN)
    nx, ny_ = x - ux * w * 0.55, y - uy * w * 0.55
    p.circle(nx - uy * 0, ny_, w * 0.22, fill=(248, 214, 186))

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
QTEXT = "HAS YOURS EVER BLOWN INSIDE OUT?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 140, TOP, kq, t, sc0=0.36)
        pill(p, 585, TOP, QTEXT, kq, bg=WHITE, size=32)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: eight triangles ----------------
def hook_d(t):
    return lerp(D_SHUT, D_OPEN, eback(prog(t, 0.15, 1.1)))

@V.scene(0, 1)
def hook(p, t, L):
    a1, e1 = L(1)
    p13 = P(1, 3)
    d = hook_d(t)
    n_lit = int(clamp((t - 1.0) / 0.16, 0, 8))
    tri = prog(t, 0.95, 1.3)
    feat = bump(t, a1 - 0.1, a1 + 0.3, p13 + 0.2, p13 + 0.7)
    glow = dict(t=t, tri_n=min(4, n_lit if n_lit < 8 else 4) if t < 2.5 else 4,
                rib=bump(t, WT(1, 1) - 0.05, WT(1, 1) + 0.2, p13, p13 + 0.4),
                stretch=bump(t, WT(1, 3) - 0.05, WT(1, 3) + 0.2, p13, p13 + 0.4),
                shaft=bump(t, WT(1, 7) - 0.05, WT(1, 7) + 0.2, p13, p13 + 0.4))
    g = brolly(p, 540, 425, d, 0.95, tri=tri, feat=feat, glow=glow, alpha=int(lerp(215, 160, tri)))
    # count badge
    kb = bump(t, 0.9, 1.2, p13 - 0.2, p13 + 0.1)
    top_badge(p, 850, 930, 92, n_lit, kb, t)
    pill(p, 850, 1070, "8 TRIANGLES", kb * prog(t, 2.2, 2.5), bg=YEL, size=40)
    for k_ in range(8):
        tk = 1.0 + k_ * 0.16
        if tk < t < tk + 0.35:
            sparkle(p, 850 + 110 * math.cos(math.radians(-67 + k_ * 45)), 930 + 110 * math.sin(math.radians(-67 + k_ * 45)), 18 * eback(prog(t, tk, tk + 0.2)) * (1 - prog(t, tk + 0.2, tk + 0.35)))
    # labels on the featured triangle
    J, M, T = g["ribs"][0]
    ex = p13 + 0.3
    kr_ = bump(t, WT(1, 1) - 0.05, WT(1, 1) + 0.25, ex, ex + 0.3)
    if kr_ > 0.5: p.line([(830, 565), M], YEL, 4)
    ks_ = bump(t, WT(1, 3) - 0.05, WT(1, 3) + 0.25, ex, ex + 0.3)
    if ks_ > 0.5: p.line([(700, 735), ((J[0] + g["R"][0]) / 2, (J[1] + g["R"][1]) / 2)], RUNC, 4)
    pill(p, 860, 540, "RIB", bump(t, WT(1, 1) - 0.05, WT(1, 1) + 0.25, ex, ex + 0.3), bg=YEL, size=40)
    pill(p, 720, 760, "STRETCHER", bump(t, WT(1, 3) - 0.05, WT(1, 3) + 0.25, ex, ex + 0.3), bg=RUNC, fg=INK, size=40)
    pill(p, 400, 820, "SHAFT", bump(t, WT(1, 7) - 0.05, WT(1, 7) + 0.25, ex, ex + 0.3), bg=WHITE, size=40)
    # square wobbles, triangle doesn't
    kd = prog(t, p13 - 0.05, p13 + 0.3)
    if kd > 0:
        push = math.sin((t - p13) * 5.0) * eio(prog(t, p13 + 0.4, p13 + 1.0))
        sh = 62 * push
        s0 = eback(kd)
        bx, by, sz = 255, 1090, 170 * s0
        sq = [(bx - sz / 2, by), (bx + sz / 2, by), (bx + sz / 2 + sh, by - sz), (bx - sz / 2 + sh, by - sz)]
        p.line(sq + [sq[0]], METAL, 12)
        for q in sq: p.circle(q[0], q[1], 11, fill=METAL_L)
        tx, ty = 825, 1090
        jig = 3 * push
        tr = [(tx - sz / 2, ty), (tx + sz / 2, ty), (tx + jig, ty - sz)]
        glass_poly(p, tr, (255, 210, 63, 110))
        p.line(tr + [tr[0]], YEL, 12)
        for q in tr: p.circle(q[0], q[1], 11, fill=METAL_L)
        ka = prog(t, p13 + 0.35, p13 + 0.6)
        if ka > 0:
            off = 18 * max(0.0, push)
            p.arrow((bx - sz / 2 - 120 + off, by - sz), (bx - sz / 2 - 30 + off, by - sz), WHITE, 9, 26)
            p.arrow((tx - sz / 2 - 30 + off, ty - sz * 0.55), (tx - sz / 2 + 40 + off, ty - sz * 0.55), WHITE, 9, 26)
        kl = prog(t, p13 + 1.0, p13 + 1.3)
        pill(p, 255, 860, "SQUARE: WOBBLES", kl, bg=RED, fg=WHITE, size=34)
        pill(p, 825, 860, "TRIANGLE: RIGID", kl, bg=GREEN, size=34)
        tick(p, 825, 1035, 30, prog(t, p13 + 1.6, p13 + 1.9))
        cross(p, 255, 1035, 30, prog(t, p13 + 1.6, p13 + 1.9), t - p13 - 1.6)
    early_asks(p, t)

# ---------------- scene 2: top notch, runner, stretchers ----------------
NY2 = 400
def s2_d(t):
    a2, _ = V.L(2)
    p34 = P(3, 4)
    d = lerp(D_OPEN, D_SHUT, eio(prog(t, a2 - 0.3, a2 + 0.7)))
    d = lerp(d, D_OPEN, eio(prog(t, P(3, 2) + 0.15, P(3, 2) + 1.6)))
    d = lerp(d, D_SHUT, eio(prog(t, p34 - 0.2, p34 + 0.4)))
    d = lerp(d, D_OPEN, eio(prog(t, p34 + 0.7, p34 + 2.6)))
    return d

@V.scene(2, 3)
def build(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    p21, p22 = P(2, 1), P(2, 2)
    p31, p32, p33, p34 = P(3, 1), P(3, 2), P(3, 3), P(3, 4)
    d = s2_d(t)
    glow = dict(t=t, notch=bump(t, p21, p21 + 0.3, a3, a3 + 0.3),
                runner=bump(t, a3 + 0.4, a3 + 0.7, p32 + 1.6, p32 + 2.0),
                stretch=bump(t, a3 - 0.1, a3 + 0.3, p33 + 1.2, p33 + 1.5))
    g = brolly(p, 540, NY2, d, 1.0, glow=glow)
    Rn = g["R"]
    # magnifier on the top notch (top view)
    km = bump(t, p21 - 0.1, p21 + 0.3, p32 - 0.4, p32)
    if km > 0:
        mx, my, mr = 820, 640, 165 * eback(km)
        p.line([(560, NY2 - 4), (mx - mr * 0.75, my - mr * 0.6)], (80, 96, 122), 4)
        p.circle(mx, my, mr + 8, fill=WHITE)
        p.circle(mx, my, mr, fill=(24, 34, 52))
        n_lit = int(clamp((t - p21 - 0.2) / 0.15, 0, 8))
        for i in range(8):
            a = math.radians(-90 + i * 45 + 8 * math.sin(t * 2))
            c = YEL if i < n_lit else METAL_D
            p.line([(mx + mr * 0.30 * math.cos(a), my + mr * 0.30 * math.sin(a)), (mx + mr * 0.92 * math.cos(a), my + mr * 0.92 * math.sin(a))], c, 10 * eback(km))
            p.circle(mx + mr * 0.33 * math.cos(a), my + mr * 0.33 * math.sin(a), 8 * eback(km), fill=METAL_L)
        p.circle(mx, my, mr * 0.28, fill=DARK, outline=YEL if t > p22 else METAL_D, width=6)
        pill(p, mx, my + mr + 50, "8 HINGES", bump(t, p21 + 0.6, p21 + 0.9, p22 - 0.1, p22 + 0.1) * km, bg=WHITE, size=34)
    pill(p, 300, NY2 - 10, "TOP NOTCH", bump(t, p22 + 0.2, p22 + 0.5, a3 + 0.2, a3 + 0.5), bg=YEL, size=44)
    if t > p22 + 0.2 and t < a3 + 0.5:
        p.arrow((395, NY2 - 10), (505, NY2 - 2), YEL, 6, 20)
    # runner
    kr = bump(t, a3 + 0.4, a3 + 0.7, p32 + 0.1, p32 + 0.4)
    pill(p, 300, Rn[1], "RUNNER", kr, bg=RUNC, size=44)
    if kr > 0.5: p.arrow((395, Rn[1]), (500, Rn[1]), RUNC, 6, 20)
    pill(p, 300, Rn[1] + 80, "SLIDES UP AND DOWN", bump(t, p31 + 0.1, p31 + 0.4, p32 + 0.1, p32 + 0.4), bg=WHITE, size=30)
    # finger pushes it up
    kf = bump(t, p32 - 0.3, p32, p33 + 0.6, p33 + 0.9) + bump(t, p34 + 0.4, p34 + 0.6, e3 - 0.1, e3 + 0.3)
    if kf > 0:
        fy = Rn[1] + 30 + (1 - eo(clamp(kf))) * 120
        finger(p, 556, fy, -math.pi / 2 - 0.5, length=200, w=46)
    pill(p, 760, 980, "PUSH UP", bump(t, p32, p32 + 0.3, p33 + 0.6, p33 + 0.9), bg=WHITE, size=44)
    # stretchers shove the ribs
    ks = bump(t, p33, p33 + 0.3, p34 - 0.3, p34)
    if ks > 0:
        for idx in (0, 4):
            J = g["ribs"][idx][0]
            ux, uy = J[0] - Rn[0], J[1] - Rn[1]
            ln = math.hypot(ux, uy) or 1
            ox, oy = -uy / ln * 34, ux / ln * 34
            if idx == 4: ox, oy = -ox, -oy
            m0 = (Rn[0] + ux * 0.35 + ox, Rn[1] + uy * 0.35 + oy)
            m1 = (Rn[0] + ux * 0.85 + ox, Rn[1] + uy * 0.85 + oy)
            p.arrow(m0, m1, YEL, int(7 * ks) + 1, 22 * ks)
        pill(p, 540, 280 + 520, "SHOVE!", ks, bg=YEL, size=44)
    # short slide vs big swing
    kb = bump(t, p34 + 0.6, p34 + 0.9, e3 + 0.2, e3 + 0.5)
    if kb > 0:
        y0, y1 = NY2 + D_SHUT, NY2 + D_OPEN
        xb = 470
        p.line([(xb, y0), (xb, y1)], WHITE, 6)
        p.line([(xb - 14, y0), (xb + 14, y0)], WHITE, 6)
        p.line([(xb - 14, y1), (xb + 14, y1)], WHITE, 6)
        pill(p, 300, (y0 + y1) / 2, "SHORT SLIDE", kb, bg=WHITE, size=36)
        # trail of the rib tip
        dn = d
        tr = []
        for j in range(25):
            dj = lerp(D_SHUT, dn, j / 24)
            tr.append(geom(540, NY2, dj, 1.0)["ribs"][0][2])
        for j in range(0, len(tr) - 1, 2):
            p.line([tr[j], tr[j + 1]], YEL, 7)
        pill(p, 840, 860, "BIG SWING", kb * prog(t, p34 + 1.6, p34 + 1.9), bg=YEL, size=44)
    early_asks(p, t)

# ---------------- scene 3: the spring catches ----------------
TX0, TX1 = 480, 600
UPC, LOC = 600, 980          # catch nub heights
Y_OPEN, Y_SHUT = UPC - 60, LOC + 62   # runner centre positions
RH = 100

def s3_runner(t):
    a4, _ = V.L(4)
    p51 = P(5, 1)
    y = lerp(770, Y_OPEN, eio(prog(t, a4 - 0.2, a4 + 1.0)))
    p41 = P(4, 1)
    y += 14 * math.sin(math.pi * prog(t, p41 + 0.15, p41 + 0.45)) + 8 * math.sin(math.pi * prog(t, p41 + 0.7, p41 + 0.95))
    y = lerp(y, Y_SHUT, eio(prog(t, p51, p51 + 1.3)))
    return y

def nub_out(t, which):
    y = s3_runner(t)
    top, bot = y - RH / 2, y + RH / 2
    cy = UPC if which == "up" else LOC
    covered = (top - 6) < cy < (bot + 6)
    if which == "up":
        pressed = bump(t, P(5, 0) + 0.3, P(5, 0) + 0.5, P(5, 1) + 0.5, P(5, 1) + 0.8)
        return 0.0 if covered else (1 - pressed)
    return 0.0 if covered else 1.0

def catch_spring(p, cy, out, hl=0.0):
    """V-spring inside the tube with a nub poking out of the right-hand wall."""
    col = mix(METAL_D, YEL, hl)
    nx = TX1 - 10 + 40 * out
    p.line([(TX0 + 24, cy + 150), (TX0 + 24, cy + 70), (TX1 - 22, cy + 8)], col, 9)
    p.poly([(nx - 34, cy - 28), (nx + 10, cy - 6), (nx + 10, cy + 8), (nx - 34, cy + 28)], mix(ORANGE, YEL, hl))

@V.scene(4, 5)
def catches(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5)
    p41, p42 = P(4, 1), P(4, 2)
    p50, p51, p52 = P(5, 0), P(5, 1), P(5, 2)
    y = s3_runner(t)
    # tube (cut-away)
    p.rr([TX0, 330, TX1, 1150], 16, fill=(52, 62, 80))
    p.rect([TX0 + 12, 330, TX1 - 12, 1150], fill=(28, 36, 50))
    for cy in (UPC, LOC):
        p.rect([TX1 - 12, cy - 26, TX1 + 2, cy + 26], fill=(28, 36, 50))
    up_out, lo_out = nub_out(t, "up"), nub_out(t, "lo")
    catch_spring(p, UPC, up_out, hl=bump(t, a4 + 0.3, a4 + 0.6, p42, p42 + 0.3))
    catch_spring(p, LOC, lo_out, hl=bump(t, p52, p52 + 0.3, e5 + 0.5, e5 + 0.8))
    # runner sleeve with stretcher stubs
    for s in (-1, 1):
        p.line([(540 + s * 70, y - 10), (540 + s * 260, y - 160 if y < 800 else y - 250)], METAL_D, 12)
    p.rr([TX0 - 30, y - RH / 2, TX1 + 30, y + RH / 2], 18, fill=RUNC)
    p.text((540, y), "RUNNER", f2("dm", 30), INK)
    # labels
    pill(p, 830, UPC + 4, "SPRING CATCH", bump(t, a4 + 0.4, a4 + 0.7, p41 - 0.1, p41 + 0.1), bg=YEL, size=36)
    kc = bump(t, p41 + 0.1, p41 + 0.4, p42 - 0.1, p42 + 0.1)
    if kc > 0:
        p.arrow((780, Y_OPEN - 120), (780, Y_OPEN + 40), WHITE, 9, 28)
        cross(p, 780, Y_OPEN - 40, 40, kc, t - p41 - 0.1)
        pill(p, 800, Y_OPEN + 120, "CAN'T SLIDE BACK", kc, bg=RED, fg=WHITE, size=34)
    # mini umbrella shows the triangles locking
    dm_ = lerp(D_SHUT, D_OPEN, clamp((Y_SHUT - y) / (Y_SHUT - Y_OPEN)))
    kl = bump(t, p42, p42 + 0.4, e4 + 0.1, e4 + 0.4)
    brolly(p, 230, 420 + 30 * kl, dm_, 0.40 + 0.12 * kl, tri=kl, glow=dict(t=t, tri_n=4), lock=kl)
    pill(p, 230, 935, "ALL 8 LOCKED", prog(t, p42 + 0.8, p42 + 1.1) * (1 - prog(t, e4 + 0.1, e4 + 0.4)), bg=GREEN, size=36)
    # line 5: press, slide, held shut
    kf = bump(t, p50 - 0.1, p50 + 0.3, p51 + 0.5, p51 + 0.9)
    if kf > 0:
        fx = lerp(820, TX1 + 4 + 34 * up_out, eo(prog(t, p50, p50 + 0.4)))
        finger(p, fx, UPC, math.pi, k=kf, length=200, w=50)
    pill(p, 840, UPC + 110, "PRESS", bump(t, p50 + 0.3, p50 + 0.6, p51 + 0.5, p51 + 0.8), bg=WHITE, size=44)
    if p51 < t < p51 + 1.4:
        p.arrow((380, y - 80), (380, y + 60), WHITE, 9, 28)
    k2 = prog(t, p52 + 0.1, p52 + 0.4)
    pill(p, 810, LOC - 90, "2ND CATCH", k2 * (1 - prog(t, e5 + 0.2, e5 + 0.5)), bg=YEL, size=36)
    pill(p, 810, LOC + 80, "HELD SHUT", prog(t, P(5, 2) + 0.8, P(5, 2) + 1.1), bg=GREEN, size=40)

# ---------------- scene 4: automatic umbrellas ----------------
@V.scene(6)
def automatic(p, t, L):
    a6, e6 = L(6)
    p61, p62 = P(6, 1), P(6, 2)
    go = p62 - 0.1
    d = lerp(D_SHUT, D_OPEN, eback(prog(t, go, go + 0.45)))
    cx, ny = 540, 400
    shake = 6 * math.sin(t * 60) * bump(t, go + 0.4, go + 0.45, go + 0.55, go + 0.7)
    g = brolly(p, cx + shake, ny, d, 1.0, coil=True, button=bump(t, p61, p61 + 0.1, go, go + 0.2) + 0.01,
           glow=dict(t=t, runner=bump(t, go, go + 0.2, e6 - 0.3, e6)))
    pill(p, 270, 620, "AUTOMATIC", prog(t, a6 - 0.2, a6 + 0.1) * (1 - prog(t, go + 0.2, go + 0.4)), bg=YEL, size=48)
    cyc = (g["R"][1] + 22 + ny + 515) / 2
    ksp = bump(t, WT(6, 4) - 0.1, WT(6, 4) + 0.2, e6 + 0.1, e6 + 0.4)
    pill(p, 820, cyc, "SPRING", ksp, bg=YEL, size=40)
    if ksp > 0.5:
        p.arrow((735, cyc), (575, cyc), YEL, 6, 20)
        p.circle(cx + shake, cyc, 40 + 8 * pulse(t, 0.7), outline=YEL, width=5)
    kb = bump(t, p61, p61 + 0.3, e6 + 0.1, e6 + 0.4)
    if kb > 0:
        finger(p, cx + 30 + 40 * (1 - bump(t, p61 + 0.2, p61 + 0.35, go, go + 0.2)), ny + 560, math.pi, k=kb, length=170, w=40)
        pill(p, 820, ny + 650, "BUTTON = LET GO", kb, bg=WHITE, size=34)
    kp = bump(t, go + 0.3, go + 0.5, e6 + 0.1, e6 + 0.4)
    pill(p, 850, 380, "POP!", kp, bg=YEL, size=56)

# ---------------- scene 5: whalebone to steel ----------------
def rib_bar(p, x0, y, length, col, col_d, k, fibres=False):
    if k <= 0: return
    pts = [(x0 + length * u / 10, y + 40 * math.sin(math.pi * u / 10) * 0.6) for u in range(11)]
    p.line(pts, col_d, 30)
    p.line(pts, col, 22)
    if fibres:
        for j in range(0, 10, 2):
            a, b = pts[j], pts[j + 1]
            p.line([(a[0] + 8, a[1] - 3), (b[0] - 8, b[1] - 3)], col_d, 3)
    else:
        p.line([(a[0], a[1] - 6) for a in pts], METAL_L, 5)

@V.scene(7)
def history(p, t, L):
    a7, e7 = L(7)
    p71 = P(7, 1)
    kw = prog(t, a7 - 0.1, a7 + 0.3)
    xw = lerp(-700, 190, eo(kw))
    rib_bar(p, xw, 520, 700, BONE, BONE_D, kw, fibres=True)
    pill(p, 540, 440, "WHALEBONE", bump(t, WT(7, 4) - 0.1, WT(7, 4) + 0.2, e7 + 0.1, e7 + 0.4), bg=BONE, size=44)
    cross(p, 900, 540, 46, prog(t, p71 + 0.2, p71 + 0.4), t - p71 - 0.2)
    k50 = prog(t, WT(7, 6) - 0.1, WT(7, 6) + 0.2)
    pill(p, 300, 660, "1850s", k50, bg=WHITE, size=52)
    pill(p, 700, 660, "SAMUEL FOX", prog(t, WT(7, 8) - 0.1, WT(7, 8) + 0.2), bg=YEL, size=44)
    ks = prog(t, WT(7, 10) - 0.2, WT(7, 10) + 0.3)
    xs = lerp(1200, 190, eo(ks))
    rib_bar(p, xs, 780, 700, METAL, METAL_D, ks)
    pill(p, 540, 890, "STEEL", prog(t, WT(7, 13) - 0.1, WT(7, 13) + 0.2) * (1 - prog(t, WT(7, 12), WT(7, 12) + 0.2)) if False else 0, bg=METAL, size=40)
    ku = prog(t, WT(7, 12) - 0.1, WT(7, 12) + 0.3)
    if ku > 0:
        cx, cy, s = 540, 1010, 1.0 * eback(ku)
        p.circle(cx, cy, 120 * s, fill=(24, 34, 52), outline=WHITE, width=6)
        w, h, th = 110 * s, 90 * s, 22 * s
        u = [(cx - w / 2, cy - h / 2), (cx - w / 2 + th, cy - h / 2), (cx - w / 2 + th, cy + h / 2 - th), (cx + w / 2 - th, cy + h / 2 - th),
             (cx + w / 2 - th, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
        p.poly(u, METAL)
        p.line([(cx - w / 2 + 3, cy - h / 2 + 3), (cx - w / 2 + 3, cy + h / 2 - 3)], METAL_L, 4)
        p.line([(xs + 350, 790), (cx - 90 * s, cy - 90 * s)], (80, 96, 122), 4)
        pill(p, 820, 1010, "U-SHAPED", prog(t, WT(7, 12) + 0.1, WT(7, 12) + 0.4), bg=YEL, size=40)
        pill(p, 260, 1010, "STEEL", prog(t, WT(7, 13) - 0.1, WT(7, 13) + 0.2), bg=METAL, size=40)

# ---------------- scene 6: rain, wind, comments, follow ----------------
def canopy_y(x, g, cx):
    T = g["ribs"][0][2]; span = T[0] - cx
    if span <= 0 or abs(x - cx) > span: return None
    u = abs(x - cx) / span
    return g["N"][1] - 6 + (T[1] - g["N"][1]) * u ** 1.5

@V.scene(8, 10)
def finale(p, t, L):
    a8, e8 = L(8); a9, e9 = L(9); a10, e10 = L(10)
    p81, p91 = P(8, 1), P(9, 1)
    cx, ny = 540, 430
    flip = eio(prog(t, WT(9, 5) - 0.2, WT(9, 5) + 0.3)) * (1 - eio(prog(t, a10 - 0.6, a10 - 0.1)))
    wind = bump(t, a9 - 0.2, a9 + 0.4, p91 + 0.6, p91 + 1.0)
    sway = 26 * math.sin(t * 9) * wind
    gone = eio(prog(t, a10 - 0.25, a10 + 0.15))
    if gone < 1:
        dy = -1200 * gone
        cxx = cx + sway
        g = geom(cxx, ny + dy, D_OPEN, 0.95, flip)
        # rain
        kr = bump(t, a8 - 0.4, a8, e9 + 0.3, e9 + 0.6)
        if kr > 0:
            for i in range(46):
                x = 90 + (i * 197) % 900
                spd = 900 + (i * 53) % 300
                ph = (i * 0.137) % 1.0
                y = 300 + ((t * spd / 850 + ph) % 1.0) * 880
                cy = canopy_y(x, g, cxx)
                if cy is not None and flip < 0.5 and y > cy:
                    if y < cy + 40:
                        rr_ = (y - cy) * 0.6
                        p.arc([x - rr_, cy - rr_ * 0.4, x + rr_, cy + rr_ * 0.4], 180, 360, RAIN, 3)
                    continue
                xx = x + 60 * wind * (y - 300) / 880
                p.line([(xx, y), (xx - 6 - 30 * wind, y - 34)], RAIN, 4)
        brolly(p, cxx, ny + dy, D_OPEN, 0.95, tri=bump(t, p81, p81 + 0.3, a9 + 0.2, a9 + 0.6), flip=flip,
               glow=dict(t=t, tri_n=4), lock=bump(t, WT(8, 10), WT(8, 10) + 0.3, a9 + 0.2, a9 + 0.6))
        pill(p, 540, 1030 + dy * 0, "LOOK UP", bump(t, WT(8, 6) - 0.1, WT(8, 6) + 0.2, p81 - 0.1, p81 + 0.1), bg=WHITE, size=48)
        pill(p, 540, 1030, "8 LOCKED TRIANGLES", bump(t, p81 + 0.6, p81 + 0.9, a9 - 0.1, a9 + 0.1), bg=YEL, size=44)
        if wind > 0:
            for j in range(6):
                yy = 420 + j * 120
                u = ((t * 1.4 + j * 0.37) % 1.0)
                x0 = -200 + u * 1500
                p.line([(x0, yy), (x0 + 160, yy - 10), (x0 + 240, yy + 6)], (220, 232, 248), int(5 * wind) + 1)
        pill(p, 540, 1030, "INSIDE OUT?", bump(t, WT(9, 5), WT(9, 5) + 0.3, a10 - 0.4, a10 - 0.1), bg=RED, fg=WHITE, size=48)
        comment_bubble(p, 840, 860 + dy, prog(t, p91, p91 + 0.3), t, sc0=0.5)
    fk = prog(t, a10 + 0.05, a10 + 0.4)
    if fk > 0:
        pill(p, 575, 560, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 560, fk, t, a10 + 0.05)
        p.text((540, 720), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 850), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        bob = 8 * math.sin(t * 2.4)
        brolly(p, 540, 935 + bob, D_OPEN, 0.3 * eback(fk), alpha=255)

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    out = [(0.15, "whoosh"), (0.75, "pop")]
    out += [(1.0 + k * 0.16, "pop") for k in range(8)] + [(2.2, "ding"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    p13 = P(1, 3)
    out += [(WT(1, 1), "pop"), (WT(1, 3), "pop"), (WT(1, 7), "pop"), (p13 + 0.4, "whoosh"), (p13 + 1.0, "pop"), (p13 + 1.6, "ding")]
    a2, _ = L(2); a3, _ = L(3)
    out += [(a2 - 0.2, "whoosh"), (P(2, 1), "pop"), (P(2, 2) + 0.2, "pop"), (a3 + 0.4, "pop"), (P(3, 2) + 0.2, "whoosh"),
            (P(3, 2) + 1.5, "click"), (P(3, 3), "pop"), (P(3, 4) + 0.6, "pop"), (P(3, 4) + 1.0, "whoosh"), (P(3, 4) + 2.5, "click")]
    a4, _ = L(4)
    out += [(a4 + 0.4, "pop"), (a4 + 0.95, "click"), (P(4, 1) + 0.3, "thud"), (P(4, 1) + 0.85, "thud"), (P(4, 2) + 0.2, "pop"), (P(4, 2) + 0.8, "ding")]
    out += [(P(5, 0) + 0.4, "click"), (P(5, 1) + 0.1, "whoosh"), (P(5, 2) + 0.15, "click"), (P(5, 2) + 0.8, "ding")]
    a6, _ = L(6)
    go = P(6, 2) - 0.1
    out += [(a6, "pop"), (WT(6, 4), "pop"), (P(6, 1) + 0.25, "click"), (go, "boing"), (go + 0.35, "pop")]
    a7, _ = L(7)
    out += [(a7, "whoosh"), (WT(7, 4), "pop"), (P(7, 1) + 0.25, "thud"), (WT(7, 6), "pop"), (WT(7, 8), "pop"), (WT(7, 10) - 0.2, "whoosh"), (WT(7, 12), "pop")]
    a8, _ = L(8); a9, _ = L(9); a10, _ = L(10)
    out += [(a8 - 0.4, "rain"), (WT(8, 6), "pop"), (P(8, 1) + 0.2, "pop"), (WT(8, 10), "click"), (a9 - 0.2, "gust"),
            (WT(9, 5), "flap"), (WT(9, 5) + 0.1, "pop"), (P(9, 1), "pop"), (a10 + 0.05, "pop")]
    return out

if __name__ == "__main__":
    V.main()
