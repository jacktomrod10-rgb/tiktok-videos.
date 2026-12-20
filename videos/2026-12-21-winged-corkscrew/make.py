"""Episode 51 (long): How do corkscrew wings lift by themselves? Posts 07:00 on 21 Dec 2026.
    python3 -I videos/2026-12-21-winged-corkscrew/make.py tts | stills ... | render videos/2026-12-21-winged-corkscrew.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "winged-corkscrew", episode=51, title="Why do corkscrew *wings* rise?", music="pluck",
    lines=[
        "Nobody lifts a corkscrew's wings. They rise by themselves.",
        "Each wing ends in a little gear, and both gears grip teeth on the central shaft.",
        "Twist the top, and the spiral screws down into the cork. It drags the shaft down, so the gears roll the wings up.",
        "When the wings make a V, the spiral is almost all the way in. That's your cue to stop twisting.",
        "Now push both wings down. The gears turn back, drive the shaft up, and the cork comes out with it.",
        "The wings are also levers. You push far from the pivot, so the gear teeth, close to it, push harder.",
        "And look closely at those teeth on the shaft. They're rings that go all the way round.",
        "So the shaft can spin as you twist, and still stay in gear.",
        "A British maker, Heeley, patented a two-winged version in eighteen eighty-eight.",
        "Then in nineteen thirty, an Italian called Dominic Rosati got an American patent for the open-gear version still sold today.",
        "Have you ever snapped a cork in half? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Nobody *lifts* a corkscrew's wings. They rise by *themselves*.",
        "Each wing ends in a little *gear*, and both gears grip *teeth* on the central *shaft*.",
        "*Twist* the top, and the spiral screws down into the *cork*. It drags the shaft *down*, so the gears roll the wings *up*.",
        "When the wings make a *V*, the spiral is almost all the way *in*. That's your cue to *stop* twisting.",
        "Now *push* both wings down. The gears turn back, drive the shaft *up*, and the cork comes *out* with it.",
        "The wings are also *levers*. You push far from the *pivot*, so the gear teeth, close to it, push *harder*.",
        "And look closely at those teeth on the shaft. They're *rings* that go all the way *round*.",
        "So the shaft can *spin* as you twist, and still stay in *gear*.",
        "A British maker, *Heeley*, patented a two-winged version in *1888*.",
        "Then in *1930*, an Italian called Dominick *Rosati* got an *American* patent for the open-gear version still sold today.",
        "Have you ever *snapped* a cork in half? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

from PIL import ImageChops

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(51)
    if kind == "tick":                      # one gear tooth: a small metal tick
        n = int(0.03 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(5) / 5, "same")
        tone = np.sin(2 * np.pi * 2400 * tt)
        return (0.35 * hi + 0.3 * tone) * np.exp(-tt / 0.006)
    if kind == "cork":                      # the cork popping out
        n = int(0.22 * sr); tt = np.arange(n) / sr
        f = 520 * np.exp(-tt * 18) + 140
        body = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt / 0.05)
        noise = rng.standard_normal(n) * np.exp(-tt / 0.008)
        return 0.75 * body + 0.35 * noise
    if kind == "snap":                      # a cork snapping
        n = int(0.18 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        crack = (noise - np.convolve(noise, np.ones(3) / 3, "same")) * np.exp(-tt / 0.02)
        lo = np.convolve(noise, np.ones(10) / 10, "same") * np.exp(-tt / 0.04)
        return 0.6 * crack + 0.8 * lo
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
CHR, CHR_D, CHR_L = (196, 204, 216), (112, 122, 140), (236, 240, 246)
CORE_C = (124, 133, 150)
RING_C, RING_D = (228, 232, 240), (140, 148, 166)
GLASS, GLASS_L = (34, 98, 64, 210), (104, 172, 128)
CORK_C, CORK_D, CORK_DOT = (210, 164, 106), (164, 118, 68), (180, 132, 80)
WORM_F, WORM_B = (230, 235, 242), (96, 104, 120)
PAD, PAD_D = (238, 206, 178), (196, 158, 128)
PANEL = (24, 38, 62)

# ---------------- geometry (local units, origin = gear centre line) ----------------
R_G, N_T = 46.0, 14
PITCH = 2 * math.pi * R_G / N_T       # ring spacing that matches the gear teeth
GX = 72.0                             # gear centre offset from the shaft
PHI0 = math.radians(18)               # wing angle from straight down when the shaft is up
DMAX = 110.0                          # shaft travel (wings down -> wings in a V)
WPITCH = 34.0                         # worm helix pitch
HANDLE_Y = -190.0
SW, RW, RH = 16, 27, 11
CORK_TOP, CORK_LEN, CORK_W = 304.0, 158.0, 37.0
WORM_LEN = 112.0

# ---------------- helpers ----------------
def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

_WT = []
def WT(i, w):
    """Start time of word w (0-based) of line i, as the captions time it."""
    if not _WT:
        chunks = K.build_chunks(V.display, V.timing["lines"], V.timing["total"])
        flat = [wt for c in chunks for wt in c[3]]
        k = 0
        for dsp in V.display:
            n = len(dsp.split())
            _WT.append([a for a, b in flat[k:k + n]]); k += n
    return _WT[i][min(w, len(_WT[i]) - 1)]

def fade_rows(p, x0, x1, y0, y1):
    """Fade the layer's alpha to nothing between y0 and y1 (and clear below y1) inside x0..x1."""
    X0, X1 = max(0, int(x0 * S)), min(p.img.width, int(x1 * S))
    Y0, Y1 = int(y0 * S), int(y1 * S)
    if X1 <= X0 or Y0 >= p.img.height: return
    box = (X0, Y0, X1, p.img.height)
    reg = p.img.crop(box)
    a = np.asarray(reg.getchannel("A"), dtype=np.float32)
    rows = np.arange(a.shape[0], dtype=np.float32)[:, None]
    ramp = np.clip(1 - rows / max(1, Y1 - Y0), 0, 1)
    reg.putalpha(Image.fromarray((a * ramp).astype(np.uint8)))
    p.img.paste(reg, box)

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

def fingertip(p, x, y, ang, k, w=70, h=44):
    """A rounded press pad (simple shape), ang in degrees for its long axis (0 = horizontal)."""
    if k <= 0: return
    s = eback(clamp(k))
    a = math.radians(ang)
    pts = []
    for j in range(24):
        th = 2 * math.pi * j / 24
        ex, ey = w / 2 * s * math.cos(th), h / 2 * s * math.sin(th)
        pts.append((x + ex * math.cos(a) - ey * math.sin(a), y + ex * math.sin(a) + ey * math.cos(a)))
    p.poly(pts, PAD_D)
    pts2 = [(x + (px - x) * 0.82, y + (py - y) * 0.82 - 3) for px, py in pts]
    p.poly(pts2, PAD)

def arc_arrow(p, cx, cy, rx, ry, a0, a1, col=YEL, w=9, head=24):
    """Arrow along an ellipse from angle a0 to a1 (degrees, screen: 0 = right, 90 = down)."""
    n = 28
    pts = [(cx + rx * math.cos(math.radians(lerp(a0, a1, j / n))), cy + ry * math.sin(math.radians(lerp(a0, a1, j / n))))
           for j in range(n + 1)]
    p.line(pts[:-1], col, w)
    p.arrow(pts[-4], pts[-1], col, w, head)

def gear(p, x, y, r, ang, n=N_T, col=BRASS, edge=BRASS_D, glow=0.0):
    P = 2 * math.pi / n
    ro, rr_ = r * 1.17, r * 0.85
    pts = []
    for i in range(n):
        a0 = ang + i * P
        for da, rad in ((-0.27, rr_), (-0.13, ro), (0.13, ro), (0.27, rr_)):
            a = a0 + da * P
            pts.append((x + rad * math.cos(a), y + rad * math.sin(a)))
    p.poly(pts, edge)
    p.poly([(x + (px - x) * 0.92, y + (py - y) * 0.92) for px, py in pts], col)
    p.circle(x, y, r * 0.5, fill=edge)
    p.circle(x, y, r * 0.42, fill=col)
    p.circle(x, y, r * 0.15, fill=DARK)
    if glow > 0:
        p.circle(x, y, ro + r * 0.2, outline=YEL, width=max(2, r * 0.1 * glow))

def wing(p, gx, gy, alpha, L, s, glow=0.0):
    """A wing (lever arm) from a gear centre, pointing along screen angle alpha (radians). Returns the knob centre."""
    ux, uy = math.cos(alpha), math.sin(alpha)
    nx, ny = -uy, ux
    w0, w1 = 17 * s, 12 * s
    r0, r1 = 8 * s, L - 24 * s
    ex, ey = gx + ux * L, gy + uy * L
    kr = 30 * s
    if glow > 0:
        g = 9 * s * glow
        p.line([(gx + ux * r0, gy + uy * r0), (gx + ux * r1, gy + uy * r1)], YEL, 2 * w0 + 2 * g)
        p.circle(ex, ey, kr + g, fill=YEL)
    pts = [(gx + ux * r0 + nx * w0, gy + uy * r0 + ny * w0), (gx + ux * r1 + nx * w1, gy + uy * r1 + ny * w1),
           (gx + ux * r1 - nx * w1, gy + uy * r1 - ny * w1), (gx + ux * r0 - nx * w0, gy + uy * r0 - ny * w0)]
    p.poly(pts, CHR_D)
    p.poly([(gx + ux * r0 + nx * (w0 - 4 * s), gy + uy * r0 + ny * (w0 - 4 * s)),
            (gx + ux * r1 + nx * (w1 - 4 * s), gy + uy * r1 + ny * (w1 - 4 * s)),
            (gx + ux * r1 - nx * (w1 - 4 * s), gy + uy * r1 - ny * (w1 - 4 * s)),
            (gx + ux * r0 - nx * (w0 - 4 * s), gy + uy * r0 - ny * (w0 - 4 * s))], CHR)
    p.circle(ex, ey, kr, fill=CHR_D)
    p.circle(ex, ey, kr - 4 * s, fill=CHR)
    return ex, ey

def cork_piece(p, X, Yf, y0, y1, jag_top=False, jag_bot=False, seed=0):
    """Cork from local y0 to y1 (Yf maps local y to screen)."""
    xl, xr = X(-CORK_W), X(CORK_W)
    top, bot = Yf(y0), Yf(y1)
    if not (jag_top or jag_bot):
        p.rr([xl, top, xr, bot], 6 * (xr - xl) / 74, fill=CORK_C, outline=CORK_D, width=3)
    else:
        n = 9
        topl = [(lerp(xl, xr, j / n), top + ((j * 7 + seed) % 3) * (xr - xl) / 40 if jag_top else top) for j in range(n + 1)]
        botl = [(lerp(xr, xl, j / n), bot - ((j * 5 + seed) % 3) * (xr - xl) / 40 if jag_bot else bot) for j in range(n + 1)]
        p.poly(topl + botl, CORK_D)
        cx_ = (xl + xr) / 2; cy_ = (top + bot) / 2
        p.poly([(cx_ + (x - cx_) * 0.9, cy_ + (y - cy_) * 0.9) for x, y in topl + botl], CORK_C)
    for j, (dx, dy) in enumerate([(-20, 18), (12, 34), (-6, 60), (22, 82), (-24, 98), (6, 108), (18, 10), (-14, 76), (14, 128), (-18, 140)]):
        yy = CORK_TOP + dy
        if y0 + 4 < yy < y1 - 4:
            p.circle(X(dx), Yf(yy + (y0 - CORK_TOP) * 0), 3.2 * (xr - xl) / 74, fill=CORK_DOT)

def bottle(p, X, Y):
    pts = [(-44, 300), (-44, 470)]
    for j in range(1, 9):
        th = math.pi / 2 * j / 8
        pts.append((-44 - 106 * (1 - math.cos(th)), 470 + 120 * math.sin(th)))
    pts += [(-150, 760), (150, 760)]
    for j in range(8, 0, -1):
        th = math.pi / 2 * j / 8
        pts.append((44 + 106 * (1 - math.cos(th)), 470 + 120 * math.sin(th)))
    pts += [(44, 470), (44, 300)]
    p.poly([(X(x), Y(y)) for x, y in pts], GLASS)
    p.rr([X(-50), Y(296), X(50), Y(322)], 8, fill=GLASS)

def bottle_shine(p, X, Y):
    p.line([(X(-32), Y(330)), (X(-32), Y(460))], GLASS_L, max(2, 7 * (X(1) - X(0))))
    p.line([(X(-124), Y(610)), (X(-124), Y(740))], GLASS_L, max(2, 9 * (X(1) - X(0))))

def worm(p, X, YR, d, cork_top_local):
    tip = CORK_TOP + d
    y_top = max(300.0, tip - WORM_LEN)
    if tip <= y_top + 2: return
    sc = X(1) - X(0)
    n = max(4, int((tip - y_top) / 2.5))
    pts = []
    for j in range(n + 1):
        y = y_top + (tip - y_top) * j / n
        ph = 2 * math.pi * (y - cork_top_local) / WPITCH
        amp = 19 * min(1.0, (tip - y) / 10 + 0.15)
        pts.append((X(amp * math.sin(ph)), YR(y), math.cos(ph)))
    for front in (False, True):
        for j in range(n):
            x0, y0, z0 = pts[j]; x1, y1, z1 = pts[j + 1]
            if (z0 + z1 >= 0) == front:
                p.line([(x0, y0), (x1, y1)], WORM_F if front else WORM_B, (9 if front else 6) * sc)

def rig(p, cx, cy, sc, d, spin=0.0, cork_shift=0.0, lift=0.0, show_bottle=True, body="full", show_handle=True,
        shaft_top=None, wing_len=260.0, glow_g=0.0, glow_r=0.0, glow_w=0.0, fade=None, snap=None, show_cork=True):
    """The whole winged corkscrew. d: shaft travel 0..DMAX (0 = wings down). lift: corkscrew raised off the bottle.
    snap: (k, split) -> cork broken at local y split; the top piece follows the worm (k is unused visual flag)."""
    X = lambda x: cx + x * sc
    Y = lambda y: cy + y * sc
    YR = lambda y: cy + (y - lift) * sc
    out = {}
    if show_bottle:
        bottle(p, X, Y)
    if show_cork:
        ct = CORK_TOP + cork_shift
        if snap is None:
            cork_piece(p, X, YR, ct, ct + CORK_LEN)
        else:
            split, up_shift = snap
            cork_piece(p, X, Y, split, CORK_TOP + CORK_LEN, jag_top=True, seed=2)       # stays in the neck
            cork_piece(p, X, YR, CORK_TOP + up_shift, split + up_shift, jag_bot=True, seed=1)
    if show_bottle:
        bottle_shine(p, X, Y)
    worm(p, X, YR, d, CORK_TOP + cork_shift)
    # lug bar behind the gears
    p.rr([X(-GX - 12), YR(-14), X(GX + 12), YR(14)], 10 * sc, fill=CHR_D)
    # shaft
    top = shaft_top if shaft_top is not None else HANDLE_Y + d
    p.rect([X(-SW), YR(top), X(SW), YR(70)], fill=CORE_C)
    if show_handle:
        sx = 9 * math.sin(spin)
        if math.cos(spin) > 0:
            p.line([(X(sx), YR(top + 18)), (X(sx), YR(40))], CHR_L, 3 * sc)
    rc = YEL if glow_r > 0.5 else RING_C
    for k in range(-14, 14):
        y = PITCH / 2 + k * PITCH + d
        if -150 + d <= y <= 80 + d and y >= top + 14:
            p.rr([X(-RW), YR(y - RH / 2), X(RW), YR(y + RH / 2)], RH / 2 * sc, fill=rc, outline=RING_D, width=2)
    if show_handle:
        hy = HANDLE_Y + d
        hl = 72 * abs(math.cos(spin)) + 16
        p.rr([X(-hl), YR(hy - 14), X(hl), YR(hy + 14)], 14 * sc, fill=CHR, outline=CHR_D, width=3)
        p.circle(X(0), YR(hy), 17 * sc, fill=CHR_L)
        out["handle"] = (X(0), YR(hy))
    # body
    p.rr([X(-36), YR(28), X(36), YR(72)], 10 * sc, fill=CHR, outline=CHR_D, width=3)
    if body == "full":
        p.rect([X(-24), YR(66), X(24), YR(170)], fill=CHR)
        p.poly([(X(-24), YR(166)), (X(24), YR(166)), (X(54), YR(206)), (X(-54), YR(206))], CHR)
        p.rr([X(-54), YR(200), X(54), YR(306)], 10 * sc, fill=CHR)
        p.line([(X(-40), YR(214)), (X(-40), YR(292))], CHR_L, 5 * sc)
        p.rr([X(-60), YR(294), X(60), YR(308)], 6 * sc, fill=CHR_D)
    elif body == "tube":
        p.rect([X(-24), YR(66), X(24), YR(240)], fill=CHR)
    # wings and gears
    phi = PHI0 + d / R_G
    for side in (-1, 1):
        gx, gy = X(side * GX), YR(0)
        alpha = math.pi / 2 + phi if side < 0 else math.pi / 2 - phi
        out["tip%+d" % side] = wing(p, gx, gy, alpha, wing_len * sc, sc, glow=glow_w)
    gear(p, X(-GX), YR(0), R_G * sc, d / R_G, glow=glow_g)
    gear(p, X(GX), YR(0), R_G * sc, math.pi - d / R_G, glow=glow_g)
    if fade:
        fade_rows(p, X(-160), X(160), fade[0], fade[1])
    out["phi"] = phi
    return out

def magnifier(p, mx, my, R, k, draw_fn, ring=WHITE):
    if k <= 0: return
    Rk = R * eback(clamp(k))
    if Rk < 4: return
    sub = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    sp = Pen(sub)
    with sp.flat():
        sp.circle(mx, my, Rk, fill=(16, 28, 48))
    draw_fn(sp, Rk / R)
    box = (int((mx - Rk) * S), int((my - Rk) * S), int((mx + Rk) * S) + 2, int((my + Rk) * S) + 2)
    crop = sub.crop(box)
    mask = Image.new("L", crop.size, 0)
    ImageDraw.Draw(mask).ellipse([0, 0, crop.size[0] - 2, crop.size[1] - 2], fill=255)
    crop.putalpha(ImageChops.multiply(crop.getchannel("A"), mask))
    p.shadow([mx - Rk, my - Rk, mx + Rk, my + Rk], Rk, dy=10, blur=14, alpha=120)
    p.img.alpha_composite(crop, (box[0], box[1]))
    p.circle(mx, my, Rk, outline=ring, width=10)

# ---------------- asks (comment + follow), top slot ----------------
TOP = 372
ASK = (4.4, 8.4)
FOLLOW = (8.9, 12.8)
QTEXT = "EVER SNAPPED A CORK IN HALF?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.34)
        pill(p, 585, TOP, QTEXT, kq, bg=WHITE, size=30)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- motion curves (shared with the sounds) ----------------
HOOK_D = (0.3, 3.3)
def d_hook(t):
    return DMAX * eio(prog(t, *HOOK_D))

def s2_times():
    return dict(tw0=WT(2, 0), tw1=WT(2, 22) + 0.35, push0=WT(4, 1) + 0.15, push1=WT(4, 12) + 0.25,
                lift0=WT(4, 15) - 0.05, lift1=WT(4, 17) + 0.05)

def d_s2(t):
    T = s2_times()
    if t < T["push0"]:
        return DMAX * eio(prog(t, T["tw0"], T["tw1"]))
    return DMAX * (1 - eio(prog(t, T["push0"], T["push1"])))

def d_s1(t):
    a, _ = V.L(1)
    return 30 + 14 * math.sin(2 * math.pi * (t - a) / 2.4)

# ---------------- scene 0: the hook ----------------
@V.scene(0)
def hook(p, t, L):
    k_in = eback(prog(t, 0.0, 0.3))
    sc = 0.80 * (0.85 + 0.15 * k_in)
    d = d_hook(t)
    spin = 2 * math.pi * d / WPITCH
    o = rig(p, 540, 610, sc * 1.19, d, spin=spin, fade=(1068, 1150), glow_w=0.0)
    hx, hy = o["handle"]
    kt = bump(t, 0.2, 0.45, HOOK_D[1] - 0.1, HOOK_D[1] + 0.2)
    if kt > 0:
        a0 = (t * 420) % 360
        arc_arrow(p, hx, hy, 120 * kt, 34 * kt, a0, a0 + 250, YEL, 8, 22)
    ku = bump(t, 0.5, 0.8, HOOK_D[1] + 0.2, HOOK_D[1] + 0.5)
    if ku > 0:
        for side in (-1, 1):
            x, y = o["tip%+d" % side]
            for j in range(2):
                u = ((t * 1.6 + j * 0.5) % 1.0)
                yy = y + 50 - 90 * u
                p.arrow((x + side * 62, yy + 30), (x + side * 62, yy - 10), YEL, 8 * ku, 20 * ku)
    kr = prog(t, WT(0, 6) - 0.1, WT(0, 6) + 0.2)
    pill(p, 540, 1095, "RISING ON THEIR OWN", kr, bg=GREEN, size=40)
    if t > HOOK_D[1]:
        sp = prog(t, HOOK_D[1], HOOK_D[1] + 0.35)
        for side in (-1, 1):
            x, y = o["tip%+d" % side]
            sparkle(p, x + side * 40, y - 46, 22 * eback(sp))

# ---------------- scene 1: the gears, close up ----------------
@V.scene(1)
def gears_close(p, t, L):
    a, e = L(1)
    k_in = eo(prog(t, a - 0.3, a + 0.35))
    sc = lerp(1.2, 1.75, k_in)
    cy = lerp(650, 720, k_in)
    d = d_s1(t)
    gw = bump(t, WT(1, 1) - 0.1, WT(1, 1) + 0.15, WT(1, 6) - 0.2, WT(1, 6))
    gg = prog(t, WT(1, 6) - 0.1, WT(1, 6) + 0.15) * (0.6 + 0.4 * pulse(t, 0.8))
    gr = 1.0 if t > WT(1, 11) - 0.05 else 0.0
    o = rig(p, 540, cy, sc, d, show_bottle=False, show_cork=False, body="tube", show_handle=False,
            shaft_top=-160, wing_len=175, glow_g=gg, glow_r=gr, glow_w=gw)
    fade_rows(p, 400, 680, 960, 1080)
    kg = prog(t, WT(1, 6) - 0.05, WT(1, 6) + 0.25)
    pill(p, 540 - GX * sc, cy + 140, "GEAR", kg, bg=YEL, size=40)
    pill(p, 540 + GX * sc, cy + 140, "GEAR", kg, bg=YEL, size=40)
    kt = prog(t, WT(1, 11) - 0.05, WT(1, 11) + 0.25)
    if kt > 0:
        pill(p, 850, 540, "TEETH", kt, bg=WHITE, size=40)
        p.arrow((760, 556), (lerp(760, 604, eo(kt)), lerp(556, 590, eo(kt))), WHITE, 8, 22)
    ks = prog(t, WT(1, 15) - 0.05, WT(1, 15) + 0.25)
    if ks > 0:
        pill(p, 850, 452, "SHAFT", ks, bg=WHITE, size=40)
        p.arrow((762, 456), (lerp(762, 580, eo(ks)), 470), WHITE, 8, 22)
    early_asks(p, t)

# ---------------- scene 2: twist in, V, push down ----------------
CX2, CY2, SC2 = 400, 620, 0.78
MX, MY, MR = 790, 640, 175

def mag_gears(d):
    def fn(sp, k):
        rig(sp, MX, MY + 10, 1.55 * k, d, show_bottle=False, show_cork=False, body="tube", show_handle=False,
            shaft_top=-150, wing_len=150)
    return fn

def mag_neck(d, cork_shift):
    def fn(sp, k):
        s = 1.7 * k
        rig(sp, MX, MY - 362 * s, s, d, cork_shift=cork_shift, show_handle=False)
    return fn

@V.scene(2, 4)
def action(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3); a4, e4 = L(4)
    T = s2_times()
    d = d_s2(t)
    pushing = t >= T["push0"]
    spin = 2 * math.pi * d / WPITCH if not pushing else 2 * math.pi * DMAX / WPITCH
    cork_shift = 0.0 if not pushing else d - DMAX
    lift = 100 * eio(prog(t, T["lift0"], T["lift1"]))
    k_in = eback(prog(t, a2 - 0.3, a2 + 0.1))
    o = rig(p, CX2, CY2, SC2 * (0.9 + 0.1 * k_in), d, spin=spin, cork_shift=cork_shift, lift=lift, fade=(1072, 1150))
    hx, hy = o["handle"]
    # twist arrow
    kt = bump(t, T["tw0"] - 0.1, T["tw0"] + 0.2, T["tw1"] - 0.2, T["tw1"] + 0.1)
    if kt > 0:
        a0 = (t * 420) % 360
        arc_arrow(p, hx, hy, 110 * kt, 30 * kt, a0, a0 + 250, YEL, 8, 22)
    pill(p, 190, 472, "TWIST", bump(t, T["tw0"], T["tw0"] + 0.25, WT(2, 6), WT(2, 6) + 0.25), bg=YEL, size=40)
    # into the cork
    kc = bump(t, WT(2, 10) - 0.1, WT(2, 10) + 0.2, a3 - 0.1, a3 + 0.15)
    if kc > 0:
        pill(p, 790, 960, "INTO THE CORK", kc, bg=WHITE, size=38)
        p.arrow((612, 958), (lerp(612, 448, eo(kc)), lerp(958, 912, eo(kc))), WHITE, 8, 22)
    # magnifier: gears (line 2), neck (line 3), gears (line 4)
    k1 = bump(t, WT(2, 11) - 0.1, WT(2, 11) + 0.2, a3 - 0.05, a3 + 0.2)
    magnifier(p, MX, MY, MR, k1, mag_gears(d))
    pill(p, MX, 868, "SHAFT DOWN", bump(t, WT(2, 15) - 0.1, WT(2, 15) + 0.2, a3 - 0.05, a3 + 0.15), bg=YEL, size=38)
    k2 = bump(t, a3 + 0.15, a3 + 0.45, a4 - 0.1, a4 + 0.15)
    magnifier(p, MX, MY, MR, k2, mag_neck(d, cork_shift))
    kin = bump(t, WT(3, 9) - 0.1, WT(3, 9) + 0.2, a4 - 0.1, a4 + 0.15)
    pill(p, MX - 20, 868, "ALMOST ALL IN", kin, bg=WHITE, size=38)
    tick(p, MX + 160, 868, 30, prog(t, WT(3, 13), WT(3, 13) + 0.3) * (1 - prog(t, a4 - 0.1, a4 + 0.15)))
    k3 = bump(t, WT(4, 5) - 0.2, WT(4, 5) + 0.1, WT(4, 15) - 0.1, WT(4, 15) + 0.15)
    magnifier(p, MX, MY, MR, k3, mag_gears(d))
    pill(p, MX, 868, "SHAFT UP", bump(t, WT(4, 11) - 0.1, WT(4, 11) + 0.2, WT(4, 15) - 0.05, WT(4, 15) + 0.15), bg=YEL, size=38)
    # wings up / V / stop
    pill(p, CX2, 470, "WINGS UP", bump(t, WT(2, 21) - 0.1, WT(2, 21) + 0.2, WT(3, 5) - 0.25, WT(3, 5)), bg=GREEN, size=36)
    kv = bump(t, WT(3, 5) - 0.1, WT(3, 5) + 0.3, a4 - 0.1, a4 + 0.1)
    if kv > 0:
        vx, vy = CX2, CY2 + 154 * SC2
        for side in (-1, 1):
            x, y = o["tip%+d" % side]
            ex, ey = lerp(vx, x + side * 10, eo(kv)), lerp(vy, y - 30, eo(kv))
            p.line([(vx, vy), (ex, ey)], YEL, 9)
        p.text((CX2, 478), "V", f2("anton", int(96 * eback(kv)) + 1), YEL)
    ks = bump(t, WT(3, 18) - 0.1, WT(3, 18) + 0.2, a4 - 0.05, a4 + 0.15)
    pill(p, CX2, 1105, "STOP TWISTING", ks, bg=RED, fg=WHITE, size=40)
    # push
    kp = bump(t, WT(4, 1) - 0.15, WT(4, 1) + 0.1, T["lift0"] - 0.2, T["lift0"])
    if kp > 0:
        for side in (-1, 1):
            x, y = o["tip%+d" % side]
            fingertip(p, x, y - 52, 0, kp, w=84, h=50)
            ay = y - 60 + 10 * math.sin(t * 9)
            p.arrow((x + side * 78, ay - 40), (x + side * 78, ay + 34), YEL, 9 * kp, 24 * kp)
    pill(p, CX2, 1105, "PUSH BOTH WINGS", bump(t, WT(4, 1) - 0.1, WT(4, 1) + 0.2, WT(4, 12) - 0.1, WT(4, 12) + 0.15), bg=YEL, size=40)
    # cork out
    ko = prog(t, T["lift1"] - 0.05, T["lift1"] + 0.25)
    if ko > 0:
        pill(p, 790, 960, "CORK OUT!", ko, bg=GREEN, size=44)
        tick(p, 960, 960, 30, prog(t, T["lift1"] + 0.15, T["lift1"] + 0.45))
        sp = prog(t, T["lift1"] - 0.05, T["lift1"] + 0.35)
        for ang, rr in [(-150, 90), (-110, 100), (-70, 100), (-30, 90)]:
            aa = math.radians(ang)
            sparkle(p, CX2 + math.cos(aa) * rr, CY2 + 300 * SC2 + math.sin(aa) * rr * 0.6, 20 * eback(sp))
    if t < FOLLOW[1] + 0.1:
        early_asks(p, t)

# ---------------- scene 3: the wings are levers ----------------
LG = (330, 770)
LK = 2.4

def lever_phi(t):
    a, e = V.L(5)
    up, dn = math.radians(112), math.radians(78)
    k = eio(prog(t, WT(5, 6), WT(5, 7) + 0.4)) * (1 - eio(prog(t, WT(5, 11), WT(5, 13))))
    k = max(k, eio(prog(t, WT(5, 18) - 0.1, WT(5, 19) + 0.2)))
    return lerp(up, dn, k) + 0.02 * math.sin(t * 3)

@V.scene(5)
def lever(p, t, L):
    a, e = L(5)
    k_in = eback(prog(t, a - 0.3, a + 0.1))
    phi = lever_phi(t)
    gx, gy = LG
    r = R_G * LK
    off = (phi - math.radians(112)) * r          # rack offset (negative = up)
    # rack (shaft) on the left of the gear
    sx = gx - GX * LK
    p.rect([sx - SW * LK, 430, sx + SW * LK, 1120], fill=CORE_C)
    pit = 2 * math.pi * r / N_T
    hard = prog(t, WT(5, 19) - 0.1, WT(5, 19) + 0.2)
    for k in range(-9, 20):
        y = gy + pit / 2 + k * pit + off
        if 440 < y < 1110:
            p.rr([sx - RW * LK, y - RH * LK / 2, sx + RW * LK, y + RH * LK / 2], RH * LK / 2,
                 fill=RING_C, outline=RING_D, width=3)
    fade_rows(p, sx - 80, sx + 80, 1060, 1122)
    # wing + gear (right-gear convention: wing direction angle = pi/2 - phi)
    tip = wing(p, gx, gy, math.pi / 2 - phi, 560 * k_in, LK * 0.85)
    gear(p, gx, gy, r * k_in, math.pi - (phi - math.radians(112)), glow=0.0)
    # pivot
    kp = prog(t, WT(5, 10) - 0.1, WT(5, 10) + 0.2)
    if kp > 0:
        p.circle(gx, gy, (22 + 6 * pulse(t, 0.6)) * eback(kp), outline=YEL, width=7)
        pill(p, gx, gy - 170, "PIVOT", kp, bg=YEL, size=40)
    # far: line along the wing
    kf = prog(t, WT(5, 7) - 0.1, WT(5, 7) + 0.4)
    ux, uy = math.cos(math.pi / 2 - phi), math.sin(math.pi / 2 - phi)
    if kf > 0:
        nx, ny = uy, -ux                        # perpendicular, above the wing
        L1 = 560 * eo(kf)
        p.line([(gx + nx * 70, gy + ny * 70), (gx + nx * 70 + ux * L1, gy + ny * 70 + uy * L1)], YEL, 7)
        p.line([(gx + nx * 50, gy + ny * 50), (gx + nx * 90, gy + ny * 90)], YEL, 7)
        mx_, my_ = gx + nx * 70 + ux * 300, gy + ny * 70 + uy * 300
        pill(p, mx_ + nx * 50, my_ + ny * 50, "FAR", kf, bg=YEL, size=40)
    # your push at the tip
    kpu = prog(t, WT(5, 6) - 0.1, WT(5, 6) + 0.2)
    if kpu > 0:
        x, y = tip
        fingertip(p, x, y - 58, 0, kpu, w=84, h=50)
        p.arrow((x, y - 190), (x, y - 100), WHITE, 8, 22)
    # close: from pivot to the teeth
    kc = prog(t, WT(5, 15) - 0.1, WT(5, 15) + 0.3)
    if kc > 0:
        x1 = gx - r * eo(kc)
        p.line([(gx, gy + r + 40), (x1, gy + r + 40)], ORANGE, 7)
        p.line([(gx, gy + r + 22), (gx, gy + r + 58)], ORANGE, 7)
        pill(p, gx + 20, gy + r + 104, "CLOSE", kc, bg=ORANGE, size=40)
    # harder: big arrow up on the rack
    if hard > 0:
        ay = 1000 - 30 * math.sin(t * 6)
        p.arrow((sx, ay), (sx, ay - 330 * eo(hard)), GREEN, 26, 60)
        pill(p, sx + 10, 1092, "HARDER", hard, bg=GREEN, size=36)
    pill(p, 640, 440, "THE WINGS ARE LEVERS", bump(t, WT(5, 4) - 0.1, WT(5, 4) + 0.2, WT(5, 7) - 0.2, WT(5, 7)), bg=WHITE, size=40)

# ---------------- scene 4: the teeth are rings ----------------
RX, RY0 = 440, 790          # shaft centre x, gear centre y
RCORE, RRX, RRY = 52, 86, 20
RPIT = 52.0
RGR = RPIT * 16 / (2 * math.pi)
RGX = RX + RRX + RGR - 16

def ring_spin(t):
    a7, e7 = V.L(7)
    return 2 * math.pi * 0.85 * max(0.0, t - (WT(7, 2) - 0.2))

def rings_view(p, t, L, k):
    a6, e6 = L(6)
    spin = ring_spin(t)
    off = 40 * spin / (2 * math.pi)
    glow = prog(t, WT(6, 5) - 0.1, WT(6, 5) + 0.2)
    ys = [RY0 + RPIT / 2 + j * RPIT + (off % RPIT) for j in range(-9, 9)]
    ys = [y for y in ys if 400 < y < 1140]
    # orbit dot around the ring nearest y = 690
    orb = prog(t, WT(6, 12) - 0.1, WT(6, 16) + 0.7)
    ring_i = min(range(len(ys)), key=lambda j: abs(ys[j] - 690))
    psi = math.pi / 2 + orb * 2 * math.pi * 1.5
    ox, oy = RX + RRX * math.cos(psi), ys[ring_i] + RRY * math.sin(psi)
    back_dot = orb > 0 and math.sin(psi) < 0
    rcol = YEL if glow > 0.5 else RING_C
    for y in ys:
        p.arc([RX - RRX, y - RRY, RX + RRX, y + RRY], 180, 360, RING_D, 14)
    if back_dot:
        p.circle(ox, oy, 16, fill=ORANGE)
    p.rect([RX - RCORE, 380, RX + RCORE, 1150], fill=CORE_C)
    for j in range(3):
        th = spin + j * 2 * math.pi / 3
        if math.cos(th) > 0.1:
            x = RX + RCORE * 0.85 * math.sin(th)
            p.line([(x, 380), (x, 1150)], CHR_L, 4)
    for y in ys:
        p.arc([RX - RRX, y - RRY, RX + RRX, y + RRY], 0, 180, rcol, 14)
        p.arc([RX - RRX + 6, y - RRY + 4, RX + RRX - 6, y + RRY - 2], 30, 150, CHR_L if glow <= 0.5 else (255, 240, 170), 3)
    if orb > 0 and not back_dot:
        for j in range(1, 5):
            pj = psi - j * 0.22
            if math.sin(pj) >= 0:
                p.circle(RX + RRX * math.cos(pj), ys[ring_i] + RRY * math.sin(pj), 18 - 3 * j, fill=ORANGE)
        p.circle(ox, oy, 21, fill=ORANGE)
    # gear on the right, meshing with the rings, plus its wing
    gang = math.pi - off / RGR
    wing(p, RGX, RY0, -math.radians(50) + 0.0 * spin, 330, 1.7)
    gear(p, RGX, RY0, RGR, gang, n=16)

@V.scene(6, 7)
def rings(p, t, L):
    a6, e6 = L(6); a7, e7 = L(7)
    k = prog(t, a6 - 0.3, a6 + 0.3)
    magnifier(p, 520, 765, 372, k, lambda sp, kk: rings_view(sp, t, L, kk), ring=WHITE)
    pill(p, 520, 440, "RINGS", bump(t, WT(6, 10) - 0.1, WT(6, 10) + 0.2, a7 - 0.1, a7 + 0.15), bg=YEL, size=44)
    pill(p, 520, 1090, "ALL THE WAY ROUND", bump(t, WT(6, 13) - 0.1, WT(6, 13) + 0.2, a7 - 0.1, a7 + 0.15), bg=WHITE, size=40)
    ks = bump(t, WT(7, 4) - 0.1, WT(7, 4) + 0.2, e7 + 1, e7 + 2)
    if ks > 0:
        a0 = (t * 300) % 360
        arc_arrow(p, RX, 470, 130 * ks, 30 * ks, a0, a0 + 250, YEL, 9, 24)
        pill(p, 770, 440, "SPIN", ks, bg=YEL, size=44)
    kg = prog(t, WT(7, 12) - 0.1, WT(7, 12) + 0.2)
    pill(p, 500, 1090, "STILL IN GEAR", kg, bg=GREEN, size=40)
    tick(p, 712, 1090, 30, prog(t, WT(7, 12) + 0.1, WT(7, 12) + 0.4))

# ---------------- scene 5: history ----------------
def card(p, y0, k, side=1):
    if k <= 0: return 0
    dx = side * 700 * (1 - eo(k))
    p.rr([80 + dx, y0, 1000 + dx, y0 + 310], 34, fill=PANEL, shadow=True)
    p.rr([80 + dx, y0, 1000 + dx, y0 + 310], 34, outline=(60, 84, 120), width=3)
    return dx

@V.scene(8, 9)
def history(p, t, L):
    a8, e8 = L(8); a9, e9 = L(9)
    k1 = prog(t, a8 - 0.3, a8 + 0.2)
    dx = card(p, 425, k1, -1)
    if k1 > 0:
        d1 = DMAX * (0.5 + 0.5 * math.sin((t - a8) * 2.2))
        rig(p, 250 + dx, 590, 0.45, d1, spin=2 * math.pi * d1 / WPITCH, show_bottle=False, show_cork=False)
        p.text((660 + dx, 470), "BRITAIN", f2("dm", 40), MUTED)
        big_number(p, t, a8 + 0.2, 1888, cx=660 + dx, cy=585, size=150, start=1800, dur=max(0.8, WT(8, 9) - a8 - 0.1))
        if t > WT(8, 3) - 0.1:
            p.text((660 + dx, 690), "HEELEY", f2("dm", 44), WHITE)
    k2 = prog(t, a9 - 0.2, a9 + 0.3)
    dx2 = card(p, 790, k2, 1)
    if k2 > 0:
        d2 = DMAX * (0.5 + 0.5 * math.sin((t - a9) * 2.2 + 1.3))
        gg = prog(t, WT(9, 14) - 0.1, WT(9, 14) + 0.2) * (0.6 + 0.4 * pulse(t, 0.7))
        rig(p, 250 + dx2, 955, 0.45, d2, spin=2 * math.pi * d2 / WPITCH, show_bottle=False, show_cork=False, glow_g=gg)
        p.text((660 + dx2, 835), "USA", f2("dm", 40), MUTED)
        big_number(p, t, WT(9, 2) - 0.3, 1930, cx=660 + dx2, cy=950, size=150, start=1888, dur=0.8)
        if t > WT(9, 7) - 0.1:
            p.text((660 + dx2, 1055), "DOMINICK ROSATI", f2("dm", 44), WHITE)
        if t > WT(9, 14) - 0.1:
            p.text((250 + dx2, 826), "OPEN GEARS", f2("dm", int(30 * eback(prog(t, WT(9, 14) - 0.1, WT(9, 14) + 0.2))) + 1), YEL)
        tick(p, 920 + dx2, 950, 32, prog(t, WT(9, 16), WT(9, 16) + 0.3))
    if k1 > 0 and k2 > 0:
        p.line([(250, 745), (250, 780)], MUTED, 6)

# ---------------- scene 6: comment ask + follow ----------------
def d_s6(t):
    ts = WT(10, 3) - 0.15
    return DMAX - 44 * eio(prog(t, ts - 0.1, ts + 0.45))

@V.scene(10, 11)
def outro(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    gone = eio(prog(t, a11 - 0.25, a11 + 0.15))
    if gone < 1:
        dy = -1300 * gone
        d = d_s6(t)
        t_snap = WT(10, 3) - 0.15
        split = CORK_TOP + 100
        snap = None if t < t_snap - 0.1 else (split, d - DMAX)
        lift = 120 * eio(prog(t, t_snap + 0.5, t_snap + 1.0))
        o = rig(p, 540, 590 + dy, 0.8, d, spin=2 * math.pi * DMAX / WPITCH, cork_shift=d - DMAX, snap=snap, lift=lift,
                fade=(1068 + dy, 1150 + dy))
        kp = bump(t, a10 - 0.1, a10 + 0.1, t_snap + 0.35, t_snap + 0.55)
        if kp > 0:
            for side in (-1, 1):
                x, y = o["tip%+d" % side]
                fingertip(p, x, y - 52, 0, kp, w=84, h=50)
        ks = prog(t, t_snap, t_snap + 0.25)
        if ks > 0:
            pill(p, 830, 830 + dy, "SNAP!", ks, bg=RED, fg=WHITE, size=56)
            cross(p, 250, 830 + dy, 46, prog(t, t_snap + 0.1, t_snap + 0.3), shake_t=t - t_snap - 0.1)
        kc = prog(t, WT(10, 8), WT(10, 8) + 0.3)
        comment_bubble(p, 860, 1000 + dy, kc, t, sc0=0.5)
        pill(p, 470, 1090 + dy, "TELL ME IN THE COMMENTS", kc, bg=WHITE, size=38)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    if fk > 0:
        pill(p, 575, 560, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 560, fk, t, a11 + 0.05)
        p.text((540, 720), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 850), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        zs = 0.36 * eback(fk)
        if zs > 0.02:
            dd = DMAX * eio(prog(t, a11 + 0.5, a11 + 1.4))
            rig(p, 540, 1000, zs, dd, spin=2 * math.pi * dd / WPITCH, show_bottle=False, show_cork=False)
        tick(p, 690, 1000, 30, prog(t, a11 + 1.4, a11 + 1.7))

# ---------------- sounds ----------------
def tooth_ticks(fn, t0, t1, step=0.01):
    out, prev = [], None
    t = t0
    while t <= t1:
        k = int(fn(t) // PITCH)
        if prev is not None and k != prev:
            out.append((t, "tick"))
        prev = k; t += step
    return out

@V.sounds
def cues(L):
    T = s2_times()
    out = [(0.1, "pop"), (WT(0, 6) - 0.1, "pop"), (HOOK_D[1], "ding"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += tooth_ticks(d_hook, 0.0, HOOK_D[1] + 0.1)
    out += [(WT(1, 1), "pop"), (WT(1, 6) - 0.05, "pop"), (WT(1, 11) - 0.05, "pop"), (WT(1, 15) - 0.05, "pop")]
    out += tooth_ticks(d_s2, T["tw0"], T["lift0"])
    out += [(T["tw0"], "pop"), (WT(2, 10) - 0.1, "pop"), (WT(2, 11) - 0.1, "whoosh"), (WT(2, 15) - 0.1, "pop"),
            (WT(2, 21) - 0.1, "ding"), (L(3)[0] + 0.15, "whoosh"), (WT(3, 5) - 0.1, "pop"), (WT(3, 9) - 0.1, "pop"),
            (WT(3, 13), "ding"), (WT(3, 18) - 0.1, "thud"), (WT(4, 1) - 0.15, "pop"), (WT(4, 5) - 0.2, "whoosh"),
            (WT(4, 11) - 0.1, "pop"), (T["lift1"] - 0.05, "cork"), (T["lift1"] + 0.15, "ding")]
    out += [(WT(5, 4) - 0.1, "pop"), (WT(5, 6) - 0.1, "pop"), (WT(5, 7) - 0.1, "pop"), (WT(5, 10) - 0.1, "pop"),
            (WT(5, 15) - 0.1, "pop"), (WT(5, 19) - 0.1, "boing")]
    out += tooth_ticks(lambda tt: (math.radians(112) - lever_phi(tt)) * R_G * 1.0, L(5)[0], L(5)[1] + 0.3)
    out += [(WT(6, 5) - 0.1, "pop"), (WT(6, 10) - 0.1, "pop"), (WT(6, 13) - 0.1, "pop"), (WT(7, 4) - 0.1, "pop"),
            (WT(7, 12) - 0.1, "ding")]
    out += tooth_ticks(lambda tt: ring_spin(tt) / (2 * math.pi) * 40 * PITCH / RPIT, WT(7, 2) - 0.2, L(7)[1] + 0.3)
    out += [(L(8)[0] + 0.2, "pop"), (WT(8, 9), "ding"), (WT(8, 3) - 0.1, "pop"), (L(9)[0] - 0.2, "whoosh"), (WT(9, 2) - 0.3, "pop"),
            (WT(9, 7) - 0.1, "pop"), (WT(9, 14) - 0.1, "pop"), (WT(9, 16), "ding")]
    out += [(WT(10, 3) - 0.15, "snap"), (WT(10, 8), "pop"), (L(11)[0] + 0.05, "pop"), (L(11)[0] + 1.4, "ding")]
    return out

if __name__ == "__main__":
    V.main()
