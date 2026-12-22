"""Episode 56 (long): How does a bendy straw stay bent? Posts 07:00 on 23 Dec 2026.
    python3 -I videos/2026-12-23-bendy-straw/make.py tts | stills ... | render videos/2026-12-23-bendy-straw.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "bendy-straw", episode=56, title="How does a *bendy straw* stay bent?", music="pluck",
    lines=[
        "Bendy straws stay bent by flipping their ridges inside out.",
        "Each ridge is two tiny cones. Push it in, and one cone snaps inside out, and stays.",
        "Pull, and it snaps back open. Both shapes are stable, like a little switch.",
        "Bend the straw, and each ridge flips on one side only: folded inside the curve, open outside.",
        "That half-flipped shape is stable too, in any direction you point it.",
        "Why doesn't it spring back? Each ring of the straw is squeezed tighter than it naturally wants to curve.",
        "That stored tension locks the ridges. When physicists cut a tube like this open, it uncurled flat, and couldn't hold a bend.",
        "Joseph Friedman invented the bendy straw in the nineteen thirties, after his daughter Judith struggled with a milkshake through a straw that was too tall.",
        "He pushed a screw into a paper straw, wrapped dental floss into the thread, and the ridges let it bend over the glass.",
        "He patented his drinking tube in nineteen thirty-seven, and its first buyers were hospitals.",
        "Be honest: did you ever chew the bendy bit? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Bendy straws stay bent by flipping their ridges *inside* *out*.",
        "Each ridge is two tiny *cones*. Push it in, and one cone *snaps* inside out, and *stays*.",
        "Pull, and it snaps back *open*. *Both* shapes are stable, like a little *switch*.",
        "Bend the straw, and each ridge flips on *one* *side* only: *folded* inside the curve, *open* outside.",
        "That half-flipped shape is *stable* too, in *any* *direction* you point it.",
        "Why doesn't it spring back? Each ring of the straw is *squeezed* *tighter* than it naturally wants to curve.",
        "That stored *tension* locks the ridges. When physicists *cut* a tube like this open, it uncurled *flat*, and couldn't hold a bend.",
        "Joseph Friedman invented the bendy straw in the *1930s*, after his daughter Judith struggled with a *milkshake* through a straw that was *too* *tall*.",
        "He pushed a *screw* into a paper straw, wrapped *dental* *floss* into the thread, and the ridges let it *bend* over the glass.",
        "He patented his *drinking* *tube* in *1937*, and its first buyers were *hospitals*.",
        "Be honest: did you ever *chew* the bendy bit? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)


# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(56)
    if kind == "click":                     # one ridge snapping over: a small plastic tick
        n = int(0.045 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(5) / 5, "same")
        return 0.5 * (0.7 * hi + 0.5 * np.sin(2 * np.pi * 2300 * tt)) * np.exp(-tt / 0.006)
    if kind == "snip":                      # scissors closing
        n = int(0.12 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        return 0.4 * (noise - np.convolve(noise, np.ones(3) / 3, "same")) * np.exp(-tt / 0.02) * (1 + np.sin(2 * np.pi * 60 * tt))
    if kind == "tick":
        n = int(0.03 * sr); tt = np.arange(n) / sr
        return 0.3 * np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt / 0.004)
    if kind == "chomp":
        n = int(0.14 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        lo = np.convolve(noise, np.ones(12) / 12, "same")
        return 0.9 * lo * np.exp(-tt / 0.03) + 0.4 * np.sin(2 * np.pi * 140 * tt) * np.exp(-tt / 0.04)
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

def ring(p, cx, cy, r, k, t, col=YEL, w=8):
    if k <= 0: return
    p.circle(cx, cy, r + 6 * pulse(t, 0.7), outline=col, width=max(1, w * clamp(k)))

def label(p, x, y, s, size=26, col=MUTED, anchor="mm"):
    p.text((x, y), s, f2("dm", size), col, anchor=anchor)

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

def overlay(p, draw):
    """Draw on a fresh layer and composite it (for see-through glass and liquid)."""
    lay = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    q = Pen(lay); q.shade = False
    draw(q)
    p.img.alpha_composite(lay)

def clipped_circle(p, cx, cy, r, draw):
    """Draw with draw(q) on a fresh layer and keep only what falls inside the circle."""
    lay = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    q = Pen(lay); q.shade = False
    draw(q)
    x0, y0 = max(0, int((cx - r) * S)), max(0, int((cy - r) * S))
    x1, y1 = min(p.img.width, int((cx + r) * S) + 1), min(p.img.height, int((cy + r) * S) + 1)
    mask = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(mask).ellipse([(cx - r) * S - x0, (cy - r) * S - y0, (cx + r) * S - x0, (cy + r) * S - y0], fill=255)
    piece = lay.crop((x0, y0, x1, y1))
    from PIL import ImageChops
    piece.putalpha(ImageChops.multiply(piece.getchannel("A"), mask))
    p.img.alpha_composite(piece, (x0, y0))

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

def snapk(t, t0, dur=0.12):
    """0 -> 1 quickly: a ridge snapping over."""
    return eio(prog(t, t0, t0 + dur))

# ---------------- palette ----------------
STRAW, STRAW_D, STRAW_L = (250, 128, 160), (168, 66, 98), (255, 196, 212)
PAPER, PAPER_D, PAPER_L, STRIPE = (246, 244, 238), (150, 150, 158), (255, 255, 255), (226, 72, 80)
PANEL = (16, 26, 44)
STEEL, STEEL_D = (206, 214, 226), (96, 106, 124)
CONE1, CONE1_F = YEL, (112, 92, 30)
CONE2, CONE2_F = BLUE, (30, 60, 104)
SHAKE, SHAKE_D, CREAM = (246, 160, 190), (206, 112, 150), (255, 248, 236)
JUICE = (255, 158, 64)
WOOD, WOOD_D = (176, 120, 72), (118, 78, 44)
CARD, CARD_D = (246, 238, 214), (196, 182, 150)
FLOSS, FLOSS_D = (170, 250, 222), (30, 184, 152)

# ---------------- one ridge: two cones (wall profile) ----------------
A1, A2 = math.radians(60), math.radians(28)     # steep short cone (the one that flips), shallow long cone
FL1, FL2 = 1 / math.sin(A1), 1 / math.sin(A2)   # their slant lengths for a ridge height of 1

def fin(f):
    """Wall profile of one ridge: A (start), B (crest), C (end); x along the straw, y outward.
    f = 0 open, 1 folded (the short cone flipped inside out). Halfway it bulges: the snap."""
    psi = lerp(A1, math.pi - A1, clamp(f))
    bx, by = FL1 * math.cos(psi), FL1 * math.sin(psi)
    cx = bx + math.sqrt(max(0.0, FL2 ** 2 - by ** 2))
    return (0.0, 0.0), (bx, by), (cx, 0.0)

def ulen(f): return fin(f)[2][0]

def nvec(phi): return (-math.sin(phi), math.cos(phi))

def arc_pt(P, phi0, c, dphi, u):
    if abs(dphi) < 1e-6:
        return (P[0] + math.cos(phi0) * c * u, P[1] + math.sin(phi0) * c * u), phi0
    rho = c / dphi
    ph = phi0 + dphi * u
    return (P[0] + rho * (math.sin(ph) - math.sin(phi0)), P[1] - rho * (math.cos(ph) - math.cos(phi0))), ph

def straw_layout(P0, phi0, low, folds, top, k, R0=2.6):
    """folds: [(fa, fb)] per ridge; side a is on the +normal side (turning towards it when it folds)."""
    R = R0 * k
    P = (P0[0] + math.cos(phi0) * low, P0[1] + math.sin(phi0) * low); phi = phi0
    P1, units = P, []
    for fa, fb in folds:
        La, Lb = ulen(fa) * k, ulen(fb) * k
        c = (La + Lb) / 2
        dphi = (Lb - La) / (2 * R)
        units.append((P, phi, c, dphi, fa, fb, La, Lb))
        P, phi = arc_pt(P, phi, c, dphi, 1.0)
    Pend = (P[0] + math.cos(phi) * top, P[1] + math.sin(phi) * top)
    return dict(P0=P0, phi0=phi0, P1=P1, units=units, P2=P, phi2=phi, Pend=Pend, R=R, k=k, low=low, top=top)

def wall_pt(G, U, s, x, y):
    P, phi, c, dphi, fa, fb, La, Lb = U
    L = La if s > 0 else Lb
    Q, ph = arc_pt(P, phi, c, dphi, x / max(L, 1e-6))
    n = nvec(ph)
    return (Q[0] + s * n[0] * (G["R"] + y), Q[1] + s * n[1] * (G["R"] + y))

def crest_pt(G, j, s):
    U = G["units"][j]
    f = U[4] if s > 0 else U[5]
    _, B, _ = fin(f)
    return wall_pt(G, U, s, B[0] * G["k"], B[1] * G["k"])

def mid_pt(G, j):
    U = G["units"][j]
    return arc_pt(U[0], U[1], U[2], U[3], 0.5)[0]

def _straight(p, P, phi, length, R, col, light, stripes=None, stripe_col=STRIPE):
    d, n = (math.cos(phi), math.sin(phi)), nvec(phi)
    Q = (P[0] + d[0] * length, P[1] + d[1] * length)
    p.poly([(P[0] + n[0] * R, P[1] + n[1] * R), (Q[0] + n[0] * R, Q[1] + n[1] * R),
            (Q[0] - n[0] * R, Q[1] - n[1] * R), (P[0] - n[0] * R, P[1] - n[1] * R)], col)
    if stripes:
        gap, w, sl = stripes
        s0 = -(sl + w)
        while s0 < length:
            def at(a, side):
                a = clamp(a, 0, length)
                return (P[0] + d[0] * a + side * n[0] * R, P[1] + d[1] * a + side * n[1] * R)
            pts = [at(s0, 1), at(s0 + w, 1), at(s0 + w + sl, -1), at(s0 + sl, -1)]
            if s0 + w + sl > 0:
                p.poly(pts, stripe_col)
            s0 += gap
    o = 0.45 * R
    p.line([(P[0] - n[0] * o, P[1] - n[1] * o), (Q[0] - n[0] * o, Q[1] - n[1] * o)], light, max(2, 0.22 * R))

def draw_straw(p, G, col=STRAW, dark=STRAW_D, light=STRAW_L, fin_col=None, hs=None, stripes=None, cap=True, cap_low=False):
    """fin_col(j, s, f) -> colour or None. hs[j]: ridge height scale (0 = plain tube)."""
    R, k = G["R"], G["k"]
    _straight(p, G["P0"], G["phi0"], G["low"], R, col, light, stripes)
    lw = max(2, 0.16 * k)
    for j, U in enumerate(G["units"]):
        side_a = [wall_pt(G, U, 1, U[6] * u, 0) for u in (0, .25, .5, .75, 1)]
        side_b = [wall_pt(G, U, -1, U[7] * u, 0) for u in (1, .75, .5, .25, 0)]
        p.poly(side_a + side_b, col)
    for j, U in enumerate(G["units"]):
        h = 1.0 if hs is None else hs[j]
        if h <= 0.01: continue
        for s in (1, -1):
            f = U[4] if s > 0 else U[5]
            A, B, C = fin(f)
            pts = [wall_pt(G, U, s, A[0] * k, -0.6), wall_pt(G, U, s, B[0] * k, B[1] * k * h), wall_pt(G, U, s, C[0] * k, -0.6)]
            fc = (fin_col(j, s, f) if fin_col else None) or col
            p.poly(pts, fc)
            p.line(pts, dark if fc == col else mix(fc, INK, 0.35), lw)
    for j, U in enumerate(G["units"]):
        h = 1.0 if hs is None else hs[j]
        if h <= 0.01: continue
        a0, b0 = wall_pt(G, U, 1, 0, 0), wall_pt(G, U, -1, 0, 0)
        p.line([a0, b0], mix(col, dark, 0.8 * h), lw)
        ca, cb = crest_pt(G, j, 1), crest_pt(G, j, -1)
        ca = lerp(a0[0], ca[0], h), lerp(a0[1], ca[1], h)
        cb = lerp(b0[0], cb[0], h), lerp(b0[1], cb[1], h)
        p.line([ca, cb], mix(col, light, h), max(2, 0.22 * k))
    if G["units"]:
        U = G["units"][-1]
        a1, b1 = wall_pt(G, U, 1, U[6], 0), wall_pt(G, U, -1, U[7], 0)
        p.line([a1, b1], mix(col, dark, 0.8), lw)
    _straight(p, G["P2"], G["phi2"], G["top"], R, col, light, stripes)
    if cap:
        E, ph = G["Pend"], G["phi2"]
        d, n = (math.cos(ph), math.sin(ph)), nvec(ph)
        ell = [(E[0] + d[0] * math.cos(a) * R * 0.32 + n[0] * math.sin(a) * R,
                E[1] + d[1] * math.cos(a) * R * 0.32 + n[1] * math.sin(a) * R) for a in np.linspace(0, 2 * math.pi, 28)]
        p.poly(ell, mix(dark, INK, 0.5))
        p.line(ell, light, max(2, 0.12 * R))

def folds_seq(n, t, t0, dt, dur=0.11, side="a", start=None):
    """Ridges snapping over one after another from t0 (side a or b folds)."""
    out = []
    for j in range(n):
        f = snapk(t, t0 + j * dt, dur)
        base = start[j] if start else (0.0, 0.0)
        out.append((max(base[0], f), base[1]) if side == "a" else (base[0], max(base[1], f)))
    return out

def flip_times(n, t0, dt):
    return [t0 + j * dt + 0.05 for j in range(n)]

# ---------------- asks (comment + follow), top slot ----------------
TOP = 372
ASK = (4.4, 8.4)
FOLLOW = (8.9, 12.8)
QTEXT = "EVER CHEWED THE BENDY BIT?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.34)
        pill(p, 585, TOP, QTEXT, kq, bg=WHITE, size=32)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

def fstate(t, events, f0=0.0):
    """Value after a list of (time, target) snaps."""
    f = prev = f0
    for te, tg in events:
        if t < te: break
        f = lerp(prev, tg, snapk(t, te, 0.16)); prev = tg
    return f

# ---------------- a glass ----------------
def _gx(g, y):
    k = (y - g["rim"]) / (g["bot"] - g["rim"])
    return lerp(g["cx"] - g["wt"] / 2, g["cx"] - g["wb"] / 2, k), lerp(g["cx"] + g["wt"] / 2, g["cx"] + g["wb"] / 2, k)

def glass_back(p, g):
    l0, r0 = _gx(g, g["rim"]); l1, r1 = _gx(g, g["bot"])
    overlay(p, lambda q: q.poly([(l0, g["rim"]), (r0, g["rim"]), (r1, g["bot"]), (l1, g["bot"])], (190, 215, 255, 26)))

def glass_front(p, g, level, liq, t, opaque=False, bubbles=True):
    rim, bot = g["rim"], g["bot"]
    ll, lr = _gx(g, level); bl, br = _gx(g, bot)
    if opaque:
        p.poly([(ll + 5, level), (lr - 5, level), (br - 5, bot - 6), (bl + 5, bot - 6)], liq)
    def d(q):
        if not opaque:
            q.poly([(ll + 5, level), (lr - 5, level), (br - 5, bot - 6), (bl + 5, bot - 6)], liq + (150,))
            if bubbles:
                for i in range(9):
                    span = bot - level - 30
                    yy = bot - 16 - ((t * 70 + i * 61) % span)
                    a, b = _gx(g, yy)
                    xx = a + 26 + ((i * 89) % max(1, int(b - a - 52)))
                    q.circle(xx, yy, 4 + i % 3, outline=(255, 255, 255, 120), width=2)
        q.line([(ll + 6, level), (lr - 6, level)], mix(liq, WHITE, 0.45) + (220,), 5)
        a, _ = _gx(g, rim + 30); b, _ = _gx(g, bot - 40)
        q.line([(a + 22, rim + 30), (b + 22, bot - 40)], (255, 255, 255, 60), 12)
    overlay(p, d)
    l0, r0 = _gx(g, rim)
    p.line([(l0, rim), (bl, bot), (br, bot), (r0, rim)], (205, 222, 245), 6)
    p.line([(bl + 4, bot), (br - 4, bot)], (205, 222, 245), 14)
    p.ell([l0, rim - 12, r0, rim + 12], outline=(225, 238, 255), width=5)

# ---------------- scene 0: a straw bends over the glass and stays bent; a magnifier on one ridge ----------------
N0, K0 = 9, 10
B0_T0, B0_DT = 0.2, 0.13
GL0 = dict(cx=420, rim=700, bot=1130, wt=300, wb=230)
MAG0 = (800, 480, 140)

def s0_folds(t):
    return folds_seq(N0, t, B0_T0, B0_DT)

def s0_geo(t):
    return straw_layout((440, 1100), -math.pi / 2 + 0.12, 420, s0_folds(t), 110, K0)

def mag_folds(t):
    real = s0_folds(t)
    tr = WT(0, 5)
    if t < tr: return [real[j][0] for j in (3, 4, 5)]
    k = 1 - eio(prog(t, tr, tr + 0.3))
    ts = WT(0, 8) - 0.35
    return [max(k, eio(prog(t, ts + d, ts + d + 0.45))) for d in (-0.22, 0.0, 0.22)]

def magnifier_ridges(p, cx, cy, r, fs, km=60, wall_dy=48):
    wy = cy + wall_dy
    def d(q):
        with q.flat():
            q.rect([cx - r, wy, cx + r, cy + r], fill=STRAW)
            q.rect([cx - r, wy + 18, cx + r, cy + r], fill=mix(STRAW, STRAW_D, 0.35))
        lm = ulen(fs[1]) * km
        xs = [cx - lm / 2 - ulen(fs[0]) * km, cx - lm / 2, cx + lm / 2]
        for x0, f in zip(xs, fs):
            A, B, C = fin(f)
            pts = [(x0 + A[0] * km, wy + 1), (x0 + B[0] * km, wy - B[1] * km), (x0 + C[0] * km, wy + 1)]
            col = mix(STRAW, YEL, prog(f, 0.4, 0.7))
            q.poly(pts, col)
            q.line(pts, mix(col, INK, 0.4), 5)
        for x0 in xs + [cx + lm / 2 + ulen(fs[2]) * km]:
            q.line([(x0, wy + 2), (x0, wy + 26)], STRAW_D, 4)
        q.line([(cx - r, wy), (cx + r, wy)], STRAW_D, 3)
    clipped_circle(p, cx, cy, r, d)

@V.scene(0)
def hook(p, t, L):
    g = GL0
    glass_back(p, g)
    G = s0_geo(t)
    draw_straw(p, G, fin_col=lambda j, s, f: mix(STRAW, YEL, prog(f, 0.4, 0.7)) if s > 0 and f > 0.4 else None)
    glass_front(p, g, 800, JUICE, t)
    # the ridges
    kr = prog(t, WT(0, 7) - 0.15, WT(0, 7) + 0.15)
    mp = mid_pt(G, 4)
    ring(p, mp[0], mp[1], 64, kr, t)
    if kr > 0:
        p.line([(300, 585), (mp[0] - 60, mp[1] - 10)], YEL, 4)
    pill(p, 220, 575, "RIDGES", kr, bg=YEL, size=38)
    # stays bent
    ks = prog(t, 1.45, 1.7)
    pill(p, 215, 440, "STAYS BENT", ks, bg=GREEN, size=38)
    # magnifier on one ridge of the inside of the bend
    cx, cy, r = MAG0
    k_in = prog(t, 0.05, 0.4)
    if k_in > 0:
        r *= eback(k_in)
        cp = crest_pt(G, 4, 1)
        dx, dy = cp[0] - cx, cp[1] - cy
        dl = max(1.0, math.hypot(dx, dy))
        p.line([(cx + dx / dl * r, cy + dy / dl * r), (cp[0] - dx / dl * 14, cp[1] - dy / dl * 14)], YEL, 4)
        p.circle(cp[0], cp[1], 12, outline=YEL, width=4)
        p.circle(cx, cy, r + 9, fill=YEL)
        with p.flat():
            p.circle(cx, cy, r, fill=PANEL)
        magnifier_ridges(p, cx, cy, r, mag_folds(t))
        pill(p, cx, cy - r * 0.62, "SLOW-MO", bump(t, WT(0, 5) + 0.25, WT(0, 5) + 0.45, 9, 9), bg=WHITE, size=28)
    pill(p, cx, cy + 112, "INSIDE OUT!", prog(t, WT(0, 8) - 0.05, WT(0, 8) + 0.2), bg=YEL, size=34)

# ---------------- scene 1: one ridge, two cones: push it in, it snaps and stays; pull, it snaps back ----------------
C1X, C1Y, K1, R1P = 540, 780, 90, 190

def s1_events():
    tg0 = WT(2, 6) - 0.1
    return [(WT(1, 12) - 0.12, 1.0), (WT(2, 3) - 0.08, 0.0), (tg0, 1.0), (tg0 + 0.9, 0.0), (tg0 + 1.8, 1.0)]

def s1_fold(t):
    return fstate(t, s1_events())

def cutaway(p, cx, cy, k, R, f, t, hl=1.0):
    Lm = ulen(f) * k
    ax = cx - Lm / 2
    lo = ulen(0) * k
    xl, xr = ax - lo, ax + Lm + lo
    dim, dimf = STRAW, (96, 48, 66)
    def prof(x0, ff):
        A, B, C = fin(ff)
        return [(x0 + A[0] * k, A[1] * k), (x0 + B[0] * k, B[1] * k), (x0 + C[0] * k, C[1] * k)]
    nb = [prof(xl, 0.0), prof(ax + Lm, 0.0)]
    mid = prof(ax, f)
    def band(pa, pb, col):
        p.poly([(pa[0], cy - R - pa[1]), (pb[0], cy - R - pb[1]), (pb[0], cy + R + pb[1]), (pa[0], cy + R + pa[1])], col)
    def ell(pt, col, w=4):
        ry = R + pt[1]; rx = 0.2 * ry
        p.ell([pt[0] - rx, cy - ry, pt[0] + rx, cy + ry], outline=col, width=w)
    with p.flat():
        p.rect([100, cy - R, xl, cy + R], fill=dimf)
        p.rect([xr, cy - R, 980, cy + R], fill=dimf)
        for pr in nb:
            band(pr[0], pr[1], dimf); band(pr[1], pr[2], dimf)
        band(mid[1], mid[2], mix(dimf, CONE2_F, hl))
        band(mid[0], mid[1], mix(dimf, CONE1_F, hl))
    for pr in nb:
        for pt in pr: ell(pt, mix(dimf, STRAW, 0.6), 3)
    ell(mid[2], mix(STRAW, CONE2, hl), 4)
    ell(mid[0], mix(STRAW, CONE1, hl), 4)
    ell(mid[1], WHITE, 4)
    for sgn in (-1, 1):
        y = lambda h: cy + sgn * (R + h)
        p.line([(100, y(0)), (xl, y(0))], STRAW, 12)
        p.line([(xr, y(0)), (980, y(0))], STRAW, 12)
        for pr in nb:
            p.line([(x, y(h)) for x, h in pr], STRAW, 12)
        p.line([(mid[1][0], y(mid[1][1])), (mid[2][0], y(mid[2][1]))], mix(STRAW, CONE2, hl), 14)
        p.line([(mid[0][0], y(mid[0][1])), (mid[1][0], y(mid[1][1]))], mix(STRAW, CONE1, hl), 14)
    return mid

def switch_icon(p, cx, cy, on, k, t):
    if k <= 0: return
    sc = eback(clamp(k))
    w, h = 150 * sc, 70 * sc
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], h / 2, fill=mix(GREEN, YEL, on), shadow=True)
    kx = lerp(cx - w / 2 + h / 2, cx + w / 2 - h / 2, on)
    p.circle(kx, cy, h / 2 - 7 * sc, fill=WHITE)

@V.scene(1, 2)
def cones(p, t, L):
    f = s1_fold(t)
    k_in = eo(prog(t, L(1)[0] - 0.3, L(1)[0] + 0.1))
    mid = cutaway(p, C1X, C1Y, K1 * lerp(0.6, 1.0, k_in), R1P * lerp(0.6, 1.0, k_in), f, t)
    # cone labels
    kc1 = bump(t, WT(1, 3) - 0.1, WT(1, 3) + 0.2, WT(1, 12) - 0.4, WT(1, 12) - 0.1)
    kc2 = bump(t, WT(1, 5) - 0.1, WT(1, 5) + 0.2, WT(1, 12) - 0.4, WT(1, 12) - 0.1)
    pill(p, mid[0][0] - 40, 1112, "CONE 1", kc1, bg=YEL, size=36)
    pill(p, (mid[1][0] + mid[2][0]) / 2 + 60, 1112, "CONE 2", kc2, bg=BLUE, size=36)
    # push in
    kp = bump(t, WT(1, 6) - 0.1, WT(1, 6) + 0.15, WT(1, 12) + 0.25, WT(1, 12) + 0.5)
    if kp > 0:
        nud = 18 * math.sin(t * 9)
        p.arrow((120, C1Y), (250 + nud * kp, C1Y), WHITE, width=14 * kp + 1, head=40 * kp + 1)
        p.arrow((960, C1Y), (830 - nud * kp, C1Y), WHITE, width=14 * kp + 1, head=40 * kp + 1)
        p.text((540, C1Y), "PUSH", f2("anton", int(64 * eback(kp)) + 1), WHITE)
    te = s1_events()
    pill(p, 540, 455, "SNAP!", bump(t, te[0][0] + 0.05, te[0][0] + 0.25, WT(1, 16) - 0.25, WT(1, 16) - 0.05), bg=YEL, size=44)
    ks = bump(t, WT(1, 16) - 0.05, WT(1, 16) + 0.2, L(1)[1] + 0.1, L(1)[1] + 0.35)
    pill(p, 520, 455, "IT STAYS", ks, bg=GREEN, size=44)
    tick(p, 680, 455, 30, ks)
    # pull out
    kq = bump(t, WT(2, 0) - 0.15, WT(2, 0) + 0.1, WT(2, 5) + 0.1, WT(2, 5) + 0.35)
    if kq > 0:
        nud = 18 * math.sin(t * 9)
        p.arrow((260, C1Y), (120 - nud * kq, C1Y), WHITE, width=14 * kq + 1, head=40 * kq + 1)
        p.arrow((820, C1Y), (960 + nud * kq, C1Y), WHITE, width=14 * kq + 1, head=40 * kq + 1)
        p.text((540, C1Y), "PULL", f2("anton", int(64 * eback(kq)) + 1), WHITE)
    pill(p, 540, 455, "OPEN", bump(t, te[1][0] + 0.08, te[1][0] + 0.28, WT(2, 6) - 0.3, WT(2, 6) - 0.1), bg=GREEN, size=44)
    # both stable: the switch
    kw = prog(t, WT(2, 6) - 0.25, WT(2, 6) + 0.05)
    if kw > 0:
        switch_icon(p, 540, 1112, f, kw, t)
        p.text((370, 1112), "OPEN", f2("anton", 44), mix(MUTED, GREEN, 1 - f))
        p.text((728, 1112), "FOLDED", f2("anton", 44), mix(MUTED, YEL, f))
        pill(p, 520, 455, "BOTH STABLE", kw, bg=WHITE, size=40)
        tick(p, 735, 455, 28, prog(t, WT(2, 9), WT(2, 9) + 0.25))
        ring(p, 540, 1112, 92, prog(t, WT(2, 13) - 0.1, WT(2, 13) + 0.2), t, w=6)
    early_asks(p, t)

# ---------------- scene 2: the whole straw bends: folded inside the curve, open outside; any direction ----------------
P2_0, K2, N2 = (500, 1150), 24, 7

def s2_unit_events(j):
    tb = WT(3, 0) + 0.05 + j * 0.2
    tl = WT(4, 7) - 0.05 + j * 0.06
    tr = WT(4, 10) - 0.05 + j * 0.06
    return [(tb, 1.0), (tl, 0.0), (tr, 1.0)], [(tl, 1.0), (tr, 0.0)]

def s2_folds(t):
    out = []
    for j in range(N2):
        ea, eb = s2_unit_events(j)
        out.append((fstate(t, ea), fstate(t, eb)))
    return out

@V.scene(3, 4)
def bend(p, t, L):
    G = straw_layout(P2_0, -math.pi / 2, 200, s2_folds(t), 170, K2)
    kg = prog(t, WT(3, 15) - 0.1, WT(3, 15) + 0.2)
    def fc(j, s, f):
        if f > 0.4: return mix(STRAW, YEL, prog(f, 0.4, 0.7))
        return mix(STRAW, GREEN, kg) if kg > 0 else None
    draw_straw(p, G, fin_col=fc)
    U = G["units"][3]
    mp, ph = arc_pt(U[0], U[1], U[2], U[3], 0.5)
    n = nvec(ph)
    out_k = 1 - prog(t, WT(4, 6) - 0.3, WT(4, 6) - 0.05)
    kf = prog(t, WT(3, 11) - 0.1, WT(3, 11) + 0.2) * out_k
    ko = kg * out_k
    pill(p, mp[0] + n[0] * 175, mp[1] + n[1] * 175 + 60, "FOLDED", kf, bg=YEL, size=42)
    pill(p, mp[0] - n[0] * 190, mp[1] - n[1] * 190, "OPEN", ko, bg=GREEN, size=42)
    k1 = bump(t, WT(3, 8) - 0.1, WT(3, 8) + 0.2, WT(3, 11) - 0.2, WT(3, 11))
    for j in range(N2):
        cp = crest_pt(G, j, 1)
        ring(p, cp[0], cp[1], 16, k1, t, w=4)
    pill(p, mp[0] + n[0] * 175, mp[1] + n[1] * 175 + 60, "ONE SIDE", k1, bg=WHITE, size=38)
    # stable
    kst = prog(t, WT(4, 4) - 0.1, WT(4, 4) + 0.2)
    pill(p, 210, 960, "STABLE", kst, bg=GREEN, size=40)
    tick(p, 340, 960, 26, prog(t, WT(4, 4) + 0.1, WT(4, 4) + 0.35))
    # top view: any direction
    kv = prog(t, WT(4, 6) - 0.2, WT(4, 6) + 0.15)
    if kv > 0:
        cx, cy, r = 840, 470, 105 * eback(kv)
        p.circle(cx, cy, r + 7, fill=WHITE)
        with p.flat():
            p.circle(cx, cy, r, fill=PANEL)
        p.circle(cx, cy, 40 * eback(kv), outline=STRAW, width=14)
        ang = 2 * math.pi * eio(prog(t, WT(4, 7) - 0.05, WT(4, 11) + 0.2))
        a = ang
        p.arrow((cx + math.cos(a) * 46, cy + math.sin(a) * 46), (cx + math.cos(a) * 92 * eback(kv), cy + math.sin(a) * 92 * eback(kv)), YEL, width=10, head=26)
        label(p, cx, cy + r + 30, "TOP VIEW", 26, MUTED)
        pill(p, 840, 668, "ANY DIRECTION", prog(t, WT(4, 7) - 0.05, WT(4, 7) + 0.2), bg=YEL, size=34)

# ---------------- scene 3: why it doesn't spring back: each ring is squeezed; cut one open and it uncurls ----------------
RC, RR0, RW = (540, 650), 150, 30
SP0 = (170, 1140)

def s3_small_folds(t):
    a5 = L5 = V.L(5)[0]
    wob = 0.16 * abs(math.sin((t - a5) * 9)) * (1 - prog(t, a5, a5 + 1.6)) if t > a5 else 0.0
    t0 = WT(6, 18) - 0.05
    return [(min(1.0 - wob, 1 - snapk(t, t0 + j * 0.06)), 0.0) for j in range(7)]

def padlock(p, cx, cy, k):
    if k <= 0: return
    s = eback(clamp(k))
    p.arc([cx - 22 * s, cy - 44 * s, cx + 22 * s, cy], 180, 360, STEEL, 8 * s)
    p.rr([cx - 32 * s, cy - 18 * s, cx + 32 * s, cy + 30 * s], 8 * s, fill=YEL)
    p.circle(cx, cy + 4 * s, 6 * s, fill=INK)

def dashed_circle(p, cx, cy, r, col, w, k):
    if k <= 0: return
    n = 36
    for i in range(n):
        a0 = i * 360 / n
        if i / n > k: break
        p.arc([cx - r, cy - r, cx + r, cy + r], a0, a0 + 360 / n * 0.55, col, w)

@V.scene(5, 6)
def squeeze(p, t, L):
    a5, e5 = L(5); a6, e6 = L(6)
    # the ring, end view
    t_cut = WT(6, 8) + 0.15
    u = eio(prog(t, t_cut + 0.05, WT(6, 16) + 0.1))
    kin = eback(prog(t, a5 - 0.2, a5 + 0.2))
    # natural curve
    kn = prog(t, WT(5, 15) - 0.1, WT(5, 15) + 0.5) * (1 - prog(t, t_cut - 0.3, t_cut))
    dashed_circle(p, RC[0], RC[1], 215, MUTED, 4, kn)
    if kn > 0.3:
        label(p, 185, RC[1] - 16, "NATURAL", 28, MUTED)
        label(p, 185, RC[1] + 18, "CURVE", 28, MUTED)
        p.line([(245, RC[1]), (RC[0] - 220, RC[1])], MUTED, 3)
    # tension glow
    kt = prog(t, WT(6, 0) - 0.1, WT(6, 0) + 0.3) * (1 - prog(t, t_cut, t_cut + 0.3))
    if kt > 0:
        p.circle(RC[0], RC[1], RR0 * kin, outline=mix(STRAW, ORANGE, 0.8), width=RW + 18 * kt * (0.6 + 0.4 * pulse(t, 0.5)))
    if u <= 0.001:
        p.circle(RC[0], RC[1], RR0 * kin, outline=STRAW, width=RW)
        p.circle(RC[0], RC[1], RR0 * kin - 8, outline=STRAW_L, width=5)
    else:
        length = 2 * math.pi * RR0
        r = RR0 / max(1e-3, 1 - 0.75 * u)
        span = min(2 * math.pi - 0.08, length / r)
        cy = RC[1] + RR0 - r
        angs = np.linspace(math.pi / 2 - span / 2, math.pi / 2 + span / 2, 90)
        pts = [(RC[0] + r * math.cos(a), cy + r * math.sin(a)) for a in angs]
        p.line(pts, STRAW, RW)
        pts2 = [(RC[0] + (r - 8) * math.cos(a), cy + (r - 8) * math.sin(a)) for a in angs]
        p.line(pts2, STRAW_L, 5)
    # squeeze arrows
    ksq = bump(t, WT(5, 11) - 0.1, WT(5, 11) + 0.2, WT(6, 6) - 0.2, WT(6, 6))
    if ksq > 0:
        for i in range(8):
            a = i * math.pi / 4 + math.pi / 8
            o = 14 * pulse(t + i * 0.1, 0.6)
            r0, r1 = 300 - o, 205 - o * 0.4
            p.arrow((RC[0] + math.cos(a) * r0, RC[1] + math.sin(a) * r0), (RC[0] + math.cos(a) * lerp(r0, r1, ksq), RC[1] + math.sin(a) * lerp(r0, r1, ksq)), WHITE, width=9, head=24)
    # scissors
    ksc = bump(t, WT(6, 7) - 0.2, WT(6, 7) + 0.1, t_cut + 0.4, t_cut + 0.7)
    opn = 0.4 if t < t_cut - 0.1 else 0.4 * (1 - prog(t, t_cut - 0.1, t_cut)) + 0.02
    scissors(p, RC[0] + 72, RC[1] - RR0 - 68, 0.65, opn, rot=3 * math.pi / 4, k=ksc)
    # the small straw
    G = straw_layout(SP0, -math.pi / 2, 120, s3_small_folds(t), 70, 9)
    draw_straw(p, G, fin_col=lambda j, s, f: mix(STRAW, YEL, prog(f, 0.4, 0.7)) if s > 0 and f > 0.4 else None)
    pill(p, 330, 860, "?", bump(t, a5, a5 + 0.25, WT(5, 4), WT(5, 4) + 0.25), bg=YEL, size=56)
    kl = bump(t, WT(6, 3) - 0.1, WT(6, 3) + 0.2, WT(6, 16), WT(6, 16) + 0.3)
    padlock(p, 92, 980, kl)
    # pills
    pill(p, 540, 1090, "SQUEEZED TIGHTER", bump(t, WT(5, 11) - 0.1, WT(5, 11) + 0.2, WT(6, 0) - 0.2, WT(6, 0)), bg=WHITE, size=38)
    pill(p, 540, 1090, "STORED TENSION", bump(t, WT(6, 0), WT(6, 0) + 0.25, t_cut - 0.2, t_cut), bg=ORANGE, size=38)
    pill(p, 790, 985, "PHYSICISTS · 2018", bump(t, WT(6, 7) - 0.1, WT(6, 7) + 0.2, WT(6, 16), WT(6, 16) + 0.3), bg=WHITE, size=30)
    pill(p, 540, 1090, "UNCURLS FLAT", bump(t, WT(6, 15) - 0.1, WT(6, 15) + 0.2, WT(6, 18) - 0.2, WT(6, 18)), bg=WHITE, size=38)
    kc = prog(t, WT(6, 18), WT(6, 18) + 0.25)
    pill(p, 560, 1090, "CAN'T HOLD A BEND", kc, bg=RED, fg=WHITE, size=38)
    cross(p, 300, 880, 40, prog(t, WT(6, 19), WT(6, 19) + 0.25), shake_t=t - WT(6, 19))

# ---------------- scene 4: the invention: a too-tall straw, a screw and dental floss ----------------
GL4 = dict(cx=650, rim=760, bot=1055, wt=280, wb=170)
K4, N4 = 6.2, 9
HS_Y, HS_X0 = 520, 110
NH, KH = 15, 9
UL = ulen(0) * KH
XMAX = 150 + NH * UL

def s4_tall_geo(t):
    a7 = V.L(7)[0]
    wob = 0.07 * math.sin((t - WT(7, 13)) * 8) * (1 - prog(t, WT(7, 13), WT(7, 13) + 1.4)) if t > WT(7, 13) else 0.0
    folds = folds_seq(N4, t, WT(8, 19) - 0.05, 0.06)
    return straw_layout((690, 1030), -math.pi / 2 - 0.06 + wob, 300, folds, 183, K4)

def floss_t(x):
    t0, t1 = WT(8, 8), WT(8, 13)
    return lerp(t0, t1, (x - 150) / (XMAX - 160))

def screw_x(t):
    x = lerp(-260, XMAX - 20, eio(prog(t, WT(8, 1), WT(8, 4) + 0.2)))
    return lerp(x, -400, eio(prog(t, WT(8, 13) + 0.25, WT(8, 13) + 0.75)))

def draw_screw(p, xs, y, alpha=255):
    shaft0 = xs - 360
    col = STEEL + (alpha,)
    p.rect([shaft0, y - 12, xs - 20, y + 12], fill=col)
    p.poly([(xs - 20, y - 12), (xs, y), (xs - 20, y + 12)], col)
    for x in np.arange(shaft0 + 6, xs - 18, 13):
        p.line([(x, y - 13), (x + 7, y + 13)], STEEL_D + (alpha,), 3)
    p.rr([shaft0 - 26, y - 30, shaft0 + 2, y + 30], 8, fill=STEEL + (alpha,))
    p.line([(shaft0 - 13, y - 20), (shaft0 - 13, y + 20)], STEEL_D + (alpha,), 5)

@V.scene(7, 8)
def invent(p, t, L):
    a7, e7 = L(7); a8, e8 = L(8)
    # counter
    with p.flat():
        p.rect([60, 1055, 1000, 1150], fill=WOOD)
    p.line([(60, 1057), (1000, 1057)], mix(WOOD, WHITE, 0.3), 6)
    g = GL4
    glass_back(p, g)
    G = s4_tall_geo(t)
    hs_k = eo(prog(t, WT(8, 16) - 0.1, WT(8, 16) + 0.3))
    draw_straw(p, G, col=PAPER, dark=PAPER_D, light=PAPER_L, hs=[hs_k] * N4,
               fin_col=lambda j, s, f: mix(PAPER, YEL, prog(f, 0.4, 0.7)) if s > 0 and f > 0.4 else None)
    glass_front(p, g, 805, SHAKE, t, opaque=True)
    with p.flat():
        l0, r0 = _gx(g, 805)
        for i, (dx, rr) in enumerate([(-70, 46), (-10, 58), (60, 48)]):
            p.circle(g["cx"] + dx, 800 - 12 * (i == 1), rr, fill=CREAM)
    p.circle(g["cx"] + 40, 738, 20, fill=RED)
    if hs_k > 0:
        mp = mid_pt(G, 4)
        for i in range(5):
            a = i * 2 * math.pi / 5 + t * 2
            sparkle(p, mp[0] + math.cos(a) * 60, mp[1] + math.sin(a) * 60, 14 * bump(t, WT(8, 16), WT(8, 16) + 0.2, WT(8, 19), WT(8, 19) + 0.3))
    tick(p, 900, 640, 34, prog(t, WT(8, 21), WT(8, 21) + 0.25))
    # line 7: who, when, the problem
    out7 = prog(t, a8 - 0.35, a8 - 0.05)
    pill(p, 290, 470, "JOSEPH FRIEDMAN", prog(t, WT(7, 0) - 0.1, WT(7, 0) + 0.2) * (1 - out7), bg=WHITE, size=34)
    k30 = prog(t, WT(7, 8) - 0.1, WT(7, 8) + 0.25) * (1 - out7)
    if k30 > 0:
        p.text((290, 610), "1930s", f2("anton", int(150 * eback(k30)) + 1), YEL)
    pill(p, 290, 740, "SAN FRANCISCO", prog(t, WT(7, 8) + 0.3, WT(7, 8) + 0.55) * (1 - out7), bg=SLATE_L, fg=WHITE, size=30)
    pill(p, 650, 1105, "MILKSHAKE", bump(t, WT(7, 16) - 0.1, WT(7, 16) + 0.2, a8 + 0.3, a8 + 0.6), bg=SHAKE, size=34)
    ktt = bump(t, WT(7, 22) - 0.15, WT(7, 22) + 0.1, a8 + 0.5, a8 + 0.8)
    if ktt > 0:
        top = G["Pend"][1]
        y1 = lerp(760, top, eo(ktt))
        p.line([(800, 760), (800, y1)], RED, 8)
        p.line([(780, 760), (820, 760)], RED, 8)
        p.line([(780, y1), (820, y1)], RED, 8)
        pill(p, 900, 590, "TOO TALL", ktt, bg=RED, fg=WHITE, size=34)
    # line 8: screw and floss make the ridges
    km = bump(t, a8 - 0.2, a8 + 0.1, WT(8, 16) + 0.5, WT(8, 16) + 0.8)
    if km > 0:
        sc = eback(km)
        hs = [prog(t, floss_t(150 + (j + 0.5) * UL), floss_t(150 + (j + 0.5) * UL) + 0.25) for j in range(NH)]
        if sc > 0.98:
            H = straw_layout((HS_X0, HS_Y), 0.0, 40, [(0.0, 0.0)] * NH, 70, KH)
        else:
            H = straw_layout((HS_X0, HS_Y), 0.0, (40 + NH * UL + 70) * sc, [], 0, KH * sc)
        draw_straw(p, H, col=PAPER, dark=PAPER_D, light=PAPER_L, hs=hs if sc > 0.98 else None, cap=True)
        xs = screw_x(t)
        if xs > -200:
            overlay(p, lambda q: draw_screw(q, xs, HS_Y, 150))
            # the head and any part outside the straw, fully visible
            if xs - 360 < HS_X0:
                p.rr([xs - 386, HS_Y - 34, xs - 358, HS_Y + 34], 8, fill=STEEL)
                p.line([(xs - 373, HS_Y - 22), (xs - 373, HS_Y + 22)], STEEL_D, 5)
                if xs - 358 < HS_X0:
                    p.rect([xs - 358, HS_Y - 12, min(HS_X0, xs - 20), HS_Y + 12], fill=STEEL)
        # floss coils
        t_rm = WT(8, 13) + 0.25
        cur = None
        for x in range(152, int(XMAX) - 6, 16):
            tf = floss_t(x)
            gone = t > t_rm + (XMAX - x) / (XMAX - 150) * 0.4
            if t >= tf and not gone:
                p.line([(x - 6, HS_Y - 29), (x + 6, HS_Y + 29)], FLOSS_D, 6)
                cur = x
        if cur is not None and t < WT(8, 13) + 0.2:
            p.line([(cur + 6, HS_Y + 29), (cur + 70, 420)], FLOSS_D, 3)
            p.circle(cur + 78, 410, 22, fill=WHITE)
            p.circle(cur + 78, 410, 9, fill=FLOSS_D)
        pill(p, 200, 425, "SCREW", bump(t, WT(8, 3) - 0.1, WT(8, 3) + 0.2, WT(8, 8) - 0.2, WT(8, 8)), bg=STEEL, size=34)
        pill(p, 300, 620, "DENTAL FLOSS", bump(t, WT(8, 9) - 0.1, WT(8, 9) + 0.2, WT(8, 14), WT(8, 14) + 0.25), bg=FLOSS, size=34)
        pill(p, 270, 620, "RIDGES!", prog(t, WT(8, 16) - 0.1, WT(8, 16) + 0.15), bg=YEL, size=38)

# ---------------- scene 5: patent and the first buyers ----------------
def mini_bendy(p, P0, k, t0, t, n=7, low=120, top=90, phi0=-math.pi / 2):
    G = straw_layout(P0, phi0, low, folds_seq(n, t, t0, 0.07), top, k)
    draw_straw(p, G)
    return G

@V.scene(9)
def patent(p, t, L):
    a9, e9 = L(9)
    kc = eback(prog(t, a9 - 0.25, a9 + 0.15))
    if kc > 0:
        cx, cy, w, h = 300, 720, 400 * kc, 560 * kc
        p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 18, fill=CARD, shadow=True)
        if kc > 0.95:
            p.text((300, 490), "U.S. PATENT", f2("dm", 34), INK)
            p.line([(150, 525), (450, 525)], CARD_D, 4)
            mini_bendy(p, (190, 830), 7, a9 + 0.15, t, low=110, top=100)
            kd = prog(t, WT(9, 3) - 0.1, WT(9, 3) + 0.2)
            if kd > 0:
                p.text((300, 895), "DRINKING TUBE", f2("anton", int(54 * eback(kd)) + 1), INK)
            p.text((300, 950), "J. B. FRIEDMAN", f2("dm", 26), mix(INK, CARD, 0.35))
    ks = prog(t, WT(9, 6) - 0.1, WT(9, 6) + 0.15)
    if ks > 0:
        s = lerp(1.8, 1.0, eo(ks))
        p.circle(390, 780, 70 * s, outline=RED, width=7 * s)
        p.text((390, 782), "1937", f2("anton", int(50 * s)), RED)
    # the hospital
    kh = eback(prog(t, WT(9, 9) - 0.2, WT(9, 9) + 0.15))
    if kh > 0:
        bx0, by0, bx1, by1 = 600, 560, 960, 1000
        cx = (bx0 + bx1) / 2
        bx0, bx1 = cx - (cx - bx0) * kh, cx + (bx1 - cx) * kh
        by0 = by1 - (by1 - by0) * kh
        p.rect([bx0, by0, bx1, by1], fill=(214, 224, 238))
        if kh > 0.95:
            for r_ in range(3):
                for c_ in range(3):
                    x = 650 + c_ * 110; y = 600 + r_ * 95
                    if r_ == 2 and c_ == 1: continue
                    p.rr([x, y, x + 70, y + 60], 6, fill=(120, 170, 220))
            p.rr([740, 880, 820, 1000], 8, fill=SLATE)
            p.rr([735, 470, 825, 560], 12, fill=(40, 110, 220))
            p.text((780, 517), "H", f2("anton", 64), WHITE)
    pill(p, 780, 1075, "FIRST BUYERS", prog(t, WT(9, 10) - 0.1, WT(9, 10) + 0.2), bg=YEL, size=38)
    for i in range(3):
        u = prog(t, WT(9, 10) + i * 0.3, WT(9, 10) + i * 0.3 + 0.8)
        if 0 < u < 1:
            x = lerp(440, 780, eio(u)); y = lerp(760, 930, eio(u)) - 140 * math.sin(math.pi * u)
            sc = 1 - 0.5 * u
            G = straw_layout((x, y + 40 * sc), -math.pi / 2, 40 * sc, [(1.0, 0.0)] * 5, 30 * sc, 4 * sc)
            draw_straw(p, G)

# ---------------- scene 6: comment ask + follow ----------------
@V.scene(10, 11)
def outro(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    gone = eio(prog(t, a11 - 0.25, a11 + 0.15))
    if gone < 1:
        dy = -1300 * gone
        folds = [(1.0, 0.0)] * 7
        G = straw_layout((300, 1150 + dy), -math.pi / 2, 230, folds, 130, 16)
        draw_straw(p, G, fin_col=lambda j, s, f: None)
        mp = mid_pt(G, 3)
        tc = WT(10, 5)
        bite = max(bump(t, tc - 0.12, tc + 0.02, tc + 0.05, tc + 0.18), bump(t, tc + 0.2, tc + 0.32, tc + 0.35, tc + 0.5))
        kj = bump(t, tc - 0.35, tc - 0.12, tc + 0.7, tc + 0.95)
        if kj > 0:
            sj = eback(clamp(kj))
            gap = lerp(190, 50, bite) * sj
            for sgn in (-1, 1):
                yj = mp[1] + sgn * gap                     # the biting edge of this jaw
                gy0, gy1 = yj + sgn * 44 * sj, yj + sgn * 96 * sj
                p.rr([mp[0] - 150 * sj, min(gy0, gy1), mp[0] + 150 * sj, max(gy0, gy1)], 30 * sj, fill=(196, 52, 80))
                for i in range(5):
                    x = mp[0] + (i - 2) * 56 * sj
                    p.rr([x - 25 * sj, min(yj, gy0 + sgn * 14 * sj), x + 25 * sj, max(yj, gy0 + sgn * 14 * sj)], 12 * sj, fill=WHITE)
        if t > tc + 0.1:
            for j in range(2, 6):
                cp = crest_pt(G, j, -1)
                p.line([(cp[0] - 6, cp[1] - 4), (cp[0] + 8, cp[1] + 4)], STRAW_D, 4)
        pill(p, 560, 900 + dy, "CHOMP!", bump(t, tc, tc + 0.15, tc + 0.9, tc + 1.1), bg=WHITE, size=36)
        pill(p, 540, 440 + dy, "EVER CHEWED IT?", prog(t, WT(10, 4) - 0.1, WT(10, 4) + 0.2), bg=YEL, size=46)
        kc = prog(t, WT(10, 9) - 0.1, WT(10, 9) + 0.2)
        comment_bubble(p, 820, 610 + dy, kc, t, sc0=0.6)
        pill(p, 640, 1040 + dy, "TELL ME IN THE COMMENTS", kc, bg=WHITE, size=34)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    if fk > 0:
        pill(p, 575, 560, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 560, fk, t, a11 + 0.05)
        p.text((540, 720), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 850), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        if fk > 0.95:
            G = straw_layout((470, 1130), -math.pi / 2, 60, folds_seq(7, t, a11 + 0.5, 0.07), 70, 7)
            draw_straw(p, G)
        tick(p, 700, 1030, 28, prog(t, a11 + 1.1, a11 + 1.35))

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    out = [(tt, "click") for tt in flip_times(N0, B0_T0, B0_DT)]
    out += [(1.45, "ding"), (WT(0, 7), "pop"), (WT(0, 5), "whoosh")]
    ts = WT(0, 8) - 0.35
    out += [(ts + d + 0.22, "click") for d in (-0.22, 0.0, 0.22)] + [(WT(0, 8), "pop")]
    out += [(ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(WT(1, 3), "pop"), (WT(1, 5), "pop"), (WT(1, 6), "whoosh")]
    ev = s1_events()
    out += [(te + 0.07, "click") for te, _ in ev] + [(ev[0][0] + 0.07, "pop"), (WT(1, 16), "ding"), (WT(2, 0), "whoosh"), (WT(2, 13), "ding")]
    for j in range(N2):
        ea, eb = s2_unit_events(j)
        out += [(te + 0.07, "click") for te, _ in ea]
    out += [(WT(3, 11), "pop"), (WT(3, 15), "pop"), (WT(4, 4), "ding"), (WT(4, 7), "pop")]
    a5 = L(5)[0]
    out += [(a5 + 0.05, "boing"), (WT(5, 11), "pop"), (WT(5, 15), "tick"), (WT(6, 0), "pop"), (WT(6, 3), "thud"), (WT(6, 7), "pop"),
            (WT(6, 8) + 0.15, "snip"), (WT(6, 8) + 0.25, "whoosh"), (WT(6, 15), "pop")]
    out += [(WT(6, 18) - 0.05 + j * 0.06 + 0.06, "click") for j in range(7)] + [(WT(6, 19), "thud")]
    out += [(WT(7, 0), "pop"), (WT(7, 8), "pop"), (WT(7, 16), "pop"), (WT(7, 22), "pop")]
    out += [(WT(8, 1), "whoosh"), (WT(8, 3), "pop"), (WT(8, 9), "pop"), (WT(8, 13) + 0.3, "whoosh"), (WT(8, 16), "ding")]
    out += [(tt, "click") for tt in flip_times(N4, WT(8, 19) - 0.05, 0.06)] + [(WT(8, 21), "pop")]
    a9 = L(9)[0]
    out += [(a9, "pop")] + [(tt, "click") for tt in flip_times(7, a9 + 0.15, 0.07)]
    out += [(WT(9, 3), "pop"), (WT(9, 6), "thud"), (WT(9, 9), "pop"), (WT(9, 10), "pop")]
    tc = WT(10, 5)
    out += [(tc + 0.02, "chomp"), (tc + 0.32, "chomp"), (WT(10, 4), "pop"), (WT(10, 9), "pop")]
    a11 = L(11)[0]
    out += [(a11 + 0.05, "pop")] + [(tt, "click") for tt in flip_times(7, a11 + 0.5, 0.07)] + [(a11 + 1.1, "ding")]
    return out

if __name__ == "__main__":
    V.main()
