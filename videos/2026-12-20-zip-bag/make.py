"""Episode 50 (long): How does a zip bag lock shut? Posts 19:00 on 20 Dec 2026.
    python3 -I videos/2026-12-20-zip-bag/make.py tts | stills ... | render videos/2026-12-20-zip-bag.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "zip-bag", episode=50, title="How does a zip bag *lock* shut?", music="pluck",
    lines=[
        "Zip bags open from outside, but fight back from inside.",
        "Inside the seal, a plastic arrowhead clips into a groove, and the hooks are angled to resist a push from inside.",
        "But grab the flaps above the zip and pull, and it peels open easily.",
        "That's on purpose. One zip maker's patents say it must resist opening from inside, but open easily from outside.",
        "Now listen as you seal it. That click is designed in too.",
        "A patent from Ziploc's owner adds little breaks along the zip, so it clicks, and you know the bag is shut.",
        "Ziploc's double zip, from two thousand six, was built to click at about fifty decibels.",
        "Another patent colours the two strips red and yellow, so a fully closed zip shows orange.",
        "The plastic zip goes back to a Danish inventor, Borga Madsen. His nineteen fifty-one patent was for joining pieces of clothing.",
        "Then a Japanese company worked out how to make the zip part of the bag itself.",
        "And in nineteen sixty-eight, Dow started selling the bags as Ziploc.",
        "Has a zip bag ever burst open on you? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Zip bags *open* from outside, but *fight back* from inside.",
        "Inside the seal, a plastic *arrowhead* clips into a *groove*, and the hooks are *angled* to resist a push from *inside*.",
        "But grab the *flaps* above the zip and *pull*, and it peels open *easily*.",
        "That's on *purpose*. One zip maker's *patents* say it must *resist* opening from inside, but open *easily* from outside.",
        "Now *listen* as you seal it. That *click* is designed in too.",
        "A patent from Ziploc's *owner* adds little *breaks* along the zip, so it *clicks*, and you know the bag is *shut*.",
        "Ziploc's *double* zip, from *2006*, was built to click at about *50 decibels*.",
        "Another patent colours the two strips *red* and *yellow*, so a fully closed zip shows *orange*.",
        "The plastic zip goes back to a *Danish* inventor, Borge *Madsen*. His *1951* patent was for joining pieces of *clothing*.",
        "Then a *Japanese* company worked out how to make the zip *part* of the bag itself.",
        "And in *1968*, *Dow* started selling the bags as *Ziploc*.",
        "Has a zip bag ever *burst* open on you? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(50)
    if kind == "click":                     # one zip click: a tiny bright tick
        n = int(0.035 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(4) / 4, "same")
        tone = np.sin(2 * np.pi * 3200 * tt)
        return (0.55 * hi + 0.35 * tone) * np.exp(-tt / 0.006)
    if kind == "burst":                     # bag popping open
        n = int(0.4 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        lo = np.convolve(noise, np.ones(8) / 8, "same")
        out = 0.9 * lo * np.exp(-tt / 0.05)
        th = _old_sfx("thud", sr)
        out[:len(th)] += 0.6 * th[:n]
        return out
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
FILM = (206, 222, 240)          # bag film edge
FILM_F = (52, 82, 122)          # bag film fill (clear bag over the dark background)
RIB = ORANGE                    # the arrowhead strip
GRV = BLUE                      # the groove strip
PAD, PAD_D = (238, 206, 178), (196, 158, 128)   # fingertip pads (simple shapes, no hands)
PAPER, PAPER_D = (242, 236, 220), (204, 194, 170)
ZRED, ZYEL, ZORA = (226, 64, 64), (250, 214, 60), (255, 146, 40)
SWEETS = [(255, 90, 95), (61, 220, 151), (255, 210, 63), (160, 120, 230), (90, 170, 255)]

# ---------------- helpers ----------------
def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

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

def rot_pt(x, y, a, px, py):
    """Rotate (x, y) about (px, py) by a radians, counter-clockwise as seen on screen."""
    dx, dy = x - px, y - py
    return px + dx * math.cos(a) + dy * math.sin(a), py - dx * math.sin(a) + dy * math.cos(a)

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

def lock_icon(p, cx, cy, s, k, col=GREEN):
    if k <= 0: return
    s *= eback(clamp(k))
    p.arc([cx - s * .55, cy - s * 1.25, cx + s * .55, cy - s * .05], 180, 360, fill=WHITE, width=max(2, s * .2))
    p.line([(cx - s * .55, cy - s * .62), (cx - s * .55, cy - s * .2)], fill=WHITE, width=max(2, s * .2))
    p.line([(cx + s * .55, cy - s * .62), (cx + s * .55, cy - s * .2)], fill=WHITE, width=max(2, s * .2))
    p.rr([cx - s * .8, cy - s * .3, cx + s * .8, cy + s * .75], s * .18, fill=col)
    p.circle(cx, cy + s * .2, s * .14, fill=INK)

def sound_waves(p, cx, cy, t, t0, r0=30, col=YEL, dur=0.5, n=2, side=0):
    """Little arcs flying out from a click at t0. side: 0 both, -1 left, 1 right."""
    u = (t - t0) / dur
    if not (0 <= u <= 1): return
    for j in range(n):
        r = r0 + (40 + 30 * j) * eo(u)
        w = max(1, 7 * (1 - u))
        if side >= 0: p.arc([cx - r, cy - r, cx + r, cy + r], -40, 40, fill=col, width=w)
        if side <= 0: p.arc([cx - r, cy - r, cx + r, cy + r], 140, 220, fill=col, width=w)

def fingertip(p, x, y, ang, k, w=70, h=44):
    """A rounded grip pad (simple shape), ang in degrees for its long axis (0 = horizontal)."""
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

# ---------------- the zip, seen end-on (cross-section) ----------------
# Compact profiles: the two bag films (walls) sit close together, like a real zip.
RIB_PARTS = [
    [(-121, -70), (-101, -70), (-101, 70), (-121, 70)],             # base on the left film
    [(-102, -14), (14, -14), (14, 14), (-102, 14)],                 # stem
    [(88, 0), (-4, -58), (14, -14), (14, 14), (-4, 58)],            # arrowhead
]
GRV_BASE = [(101, -100), (121, -100), (121, 100), (101, 100)]
UP_ARM = [(-42, -98), (102, -98), (102, -74), (-42, -74)]
UP_HOOK = [(-42, -98), (-16, -98), (-16, -70), (-2, -24), (-22, -24), (-42, -64)]
LO_ARM = [(x, -y) for x, y in UP_ARM]
LO_HOOK = [(x, -y) for x, y in UP_HOOK]
FLAP_TOP = -140
WALL_L = [(-127, FLAP_TOP), (-127, 0), (-127, 100), (-150, 150)]
WALL_R = [(-x, y) for x, y in WALL_L]
RIB_PIVOT = (-111, 0)

def _w(y):
    """How much a wall point follows the rib side when it pulls away (zip and flap fully, film below less)."""
    return 1.0 if y <= 0 else max(0.0, 1 - y / 150)

def _bulge_x(x, y, side, bulge):
    if y > 20:
        x += side * 55 * bulge * min(1.0, (y - 20) / 100)
    return x

def zip_xsec(p, cx, cy, sc, sep=0.0, rot=0.0, flex=0.0, bulge=0.0, glow=0.0, walls=True, shake=0.0,
             rib_col=RIB, grv_col=GRV, wall_w=None):
    """sep: rib side pulled left (local px); rot: rib side tips its arrowhead up (radians);
    flex: upper hooked arm bends up 0..1; bulge: films below the zip pushed apart; glow: hooks light up."""
    def L(x, y, w=1.0):
        x, y = rot_pt(x, y, rot * w, *RIB_PIVOT)
        return cx + (x - sep * w + shake) * sc, cy + y * sc
    def R(x, y):
        return cx + (x + shake) * sc, cy + y * sc
    if walls:
        ww = wall_w or max(3, 9 * sc)
        p.line([L(_bulge_x(x, y, -1, bulge), y, _w(y)) for x, y in WALL_L], FILM, ww)
        p.line([R(_bulge_x(x, y, 1, bulge), y) for x, y in WALL_R], FILM, ww)
    gc = mix(grv_col, YEL, glow)
    p.poly([R(x, y) for x, y in GRV_BASE], grv_col)
    fa = -0.32 * flex
    up = [R(*rot_pt(x, y, fa, 102, -86)) for x, y in UP_ARM]
    uh = [R(*rot_pt(x, y, fa, 102, -86)) for x, y in UP_HOOK]
    p.poly(up, grv_col); p.poly(uh, gc)
    p.poly([R(x, y) for x, y in LO_ARM], grv_col); p.poly([R(x, y) for x, y in LO_HOOK], gc)
    for part in RIB_PARTS:
        p.poly([L(x, y) for x, y in part], rib_col)
    hx = [L(x, y) for x, y in [(64, -5), (2, -46), (8, -32)]]        # a little shine on the arrowhead
    p.poly(hx, mix(rib_col, WHITE, 0.35))

def flap_top(cx, cy, sc, side, sep=0.0, rot=0.0, shake=0.0):
    """Screen position of the top of the left (-1) or right (+1) flap."""
    if side < 0:
        x, y = rot_pt(WALL_L[0][0], FLAP_TOP, rot, *RIB_PIVOT)
        return cx + (x - sep + shake) * sc, cy + y * sc
    return cx + (WALL_R[0][0] + shake) * sc, cy + FLAP_TOP * sc

def pouch(p, cx, cy, sc, bulge=0.0, W=250, D=520, fill=None, shake=0.0):
    """The bag body hanging below the zip (drawn before zip_xsec)."""
    fill = fill or FILM_F
    tl = (_bulge_x(-150, 150, -1, bulge), 150)
    pts = [tl, (-(W + 40 * bulge), 230), (-(W + 40 * bulge), D - 80)]
    for j in range(1, 16):
        th = math.pi * j / 16
        pts.append((-(W + 40 * bulge) * math.cos(th), D - 80 + (80 + 30 * bulge) * math.sin(th)))
    pts += [((W + 40 * bulge), D - 80), ((W + 40 * bulge), 230), (-tl[0], 150)]
    scr = [(cx + (x + shake) * sc, cy + y * sc) for x, y in pts]
    p.poly(scr, fill)
    p.line(scr, FILM, max(3, 7 * sc))

def xsec_pt(cx, cy, sc, x, y):
    return cx + x * sc, cy + y * sc

# ---------------- asks (comment + follow), top slot ----------------
TOP = 372
ASK = (4.1, 8.1)
FOLLOW = (8.75, 12.6)
QTEXT = "HAS A ZIP BAG EVER BURST ON YOU?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.34)
        pill(p, 585, TOP, QTEXT, kq, bg=WHITE, size=30)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 0: the hook ----------------
HK = dict(pull=(0.45, 1.25), opens=1.3, push=(2.0, 2.85), holds=2.8)

def sweets(p, cx, cy, sc, t, n=5, spread=1.0, seed=0):
    for j in range(n):
        ang = j * 2.4 + seed
        r = (60 + 50 * ((j * 37) % 5) / 5) * spread
        x = cx + math.cos(ang) * r * sc * 1.4
        y = cy + math.sin(ang) * r * sc * 0.8 + 8 * math.sin(t * 3 + j)
        p.circle(x, y, 40 * sc, fill=SWEETS[(j + seed) % len(SWEETS)])

@V.scene(0)
def hook(p, t, L):
    k_in = eback(prog(t, 0.0, 0.35))
    sc = 0.78 * k_in
    if sc <= 0.01: return
    ny = 545
    # left bag: pulled open from outside
    cxl = 300
    u = eio(prog(t, *HK["pull"]))
    sep = 85 * u
    pouch(p, cxl, ny, sc)
    sweets(p, cxl, ny + 330 * sc, sc, t, seed=1)
    zip_xsec(p, cxl, ny, sc, sep=sep, rot=0.25 * eio(prog(t, HK["pull"][0], HK["pull"][0] + 0.3)),
             flex=bump(t, HK["pull"][0], HK["pull"][0] + 0.25, HK["pull"][0] + 0.5, HK["pull"][0] + 0.75))
    kp = prog(t, 0.2, 0.45)
    rot = 0.25 * eio(prog(t, HK["pull"][0], HK["pull"][0] + 0.3))
    for side in (-1, 1):
        x, y = flap_top(cxl, ny, sc, side, sep=sep, rot=rot)
        fingertip(p, x - 26, y + 22, 90, kp, w=58, h=36)
        fingertip(p, x + 26, y + 22, 90, kp, w=58, h=36)
    arrow_k = bump(t, 0.3, 0.5, HK["pull"][1] - 0.05, HK["pull"][1] + 0.15)
    if arrow_k > 0:
        for side in (-1, 1):
            x, y = flap_top(cxl, ny, sc, side, sep=sep, rot=rot)
            x0 = x + side * 58
            p.arrow((x0, y + 22), (x0 + side * 55 * arrow_k, y + 22), YEL, 9, 22)
    # right bag: pushed from inside, holds
    cxr = 790
    v = prog(t, *HK["push"])
    bul = 0.7 * eo(v) + (0.12 * math.sin((t - HK["push"][0]) * 18) * (1 - prog(t, HK["holds"], HK["holds"] + 0.6)) if v > 0 else 0)
    shake = 4 * math.sin(t * 50) * bump(t, HK["push"][0] + 0.3, HK["push"][0] + 0.4, HK["holds"], HK["holds"] + 0.2)
    pouch(p, cxr, ny, sc, bulge=bul, shake=shake)
    sweets(p, cxr, ny + 330 * sc, sc * (1 + 0.12 * bul), t, spread=1 + 0.5 * bul, seed=3)
    zip_xsec(p, cxr, ny, sc, bulge=bul, shake=shake, glow=bump(t, HK["push"][0] + 0.3, HK["push"][0] + 0.5, 3.6, 3.9))
    if v > 0:
        ka = bump(t, HK["push"][0], HK["push"][0] + 0.2, 3.5, 3.8)
        cyi = ny + 175 * sc
        for ang in (215, 270, 325):
            a = math.radians(ang)
            r0, r1 = 30, 30 + 80 * ka * (0.8 + 0.2 * math.sin(t * 9))
            p.arrow((cxr + r0 * math.cos(a) * 1.3, cyi + r0 * math.sin(a)),
                    (cxr + r1 * math.cos(a) * 1.3, cyi + r1 * math.sin(a)), RED, 10, 26)
    # labels
    pill(p, cxl, 1010, "FROM OUTSIDE", prog(t, 0.3, 0.6), bg=WHITE, size=36)
    pill(p, cxr, 1010, "FROM INSIDE", prog(t, HK["push"][0] - 0.1, HK["push"][0] + 0.2), bg=WHITE, size=36)
    pill(p, cxl - 20, 1088, "OPENS", prog(t, HK["opens"], HK["opens"] + 0.3), bg=GREEN, size=40)
    tick(p, cxl + 105, 1088, 30, prog(t, HK["opens"] + 0.1, HK["opens"] + 0.4))
    pill(p, cxr - 20, 1088, "HOLDS", prog(t, HK["holds"], HK["holds"] + 0.3), bg=YEL, size=40)
    lock_icon(p, cxr + 105, 1095, 36, prog(t, HK["holds"] + 0.1, HK["holds"] + 0.4))
    early_asks(p, t)

# ---------------- scene 1: inside the seal ----------------
X1, Y1, S1 = 540, 735, 2.15

@V.scene(1)
def inside_seal(p, t, L):
    a, e = L(1)
    k_in = eo(prog(t, a - 0.3, a + 0.3))
    sc = lerp(1.2, S1, k_in)
    t_arrow, t_clip, t_groove = WT(1, 5), WT(1, 6), WT(1, 9)
    t_hooks, t_angled, t_push = WT(1, 12), WT(1, 14), WT(1, 16)
    sep = 70 * (1 - eback(prog(t, t_clip + 0.05, t_clip + 0.45)))
    tug = 0.0
    if t > t_push:
        tug = 5 * max(0.0, math.sin((t - t_push) * 9)) * (1 - prog(t, e + 0.2, e + 0.6))
    bul = 0.6 * eo(prog(t, t_push - 0.1, t_push + 0.5))
    glow = max(bump(t, t_hooks, t_hooks + 0.2, t_push - 0.2, t_push), 0.8 * (tug / 5))
    # inside / outside regions
    p.text((915, 470), "OUTSIDE", f2("dm", 30), MUTED)
    p.text((915, 1105), "INSIDE", f2("dm", 30), MUTED)
    zip_xsec(p, X1, Y1, sc, sep=sep + tug, bulge=bul, glow=glow)
    # labels
    ka = prog(t, t_arrow, t_arrow + 0.3)
    if ka > 0 and sep > 12:
        hx, hy = xsec_pt(X1, Y1, sc, 40 - sep, 0)
        p.circle(hx, hy, 150 * eback(ka) * (1 - prog(t, t_clip, t_clip + 0.2)), outline=YEL, width=6)
    pill(p, 400, 1020, "ARROWHEAD", ka * (1 - prog(t, t_angled - 0.2, t_angled)), bg=RIB, size=36)
    kg = prog(t, t_groove - 0.15, t_groove + 0.15)
    pill(p, 720, 1020, "GROOVE", kg * (1 - prog(t, t_angled - 0.2, t_angled)), bg=GRV, size=36)
    kc = bump(t, t_clip + 0.4, t_clip + 0.55, t_clip + 1.1, t_clip + 1.3)
    if kc > 0:
        for ang in (-60, 0, 60):
            q = math.radians(ang)
            sparkle(p, X1 + 330 + math.cos(q) * 60, Y1 + math.sin(q) * 140, 22 * eback(kc))
        pill(p, X1, 470, "CLICK!", kc, bg=YEL, size=40)
    # angled hooks: dashed guide lines along the catching faces
    kh = prog(t, t_angled, t_angled + 0.3)
    if kh > 0:
        for sy in (-1, 1):
            (x0, y0), (x1, y1) = xsec_pt(X1, Y1, sc, -16, -70 * sy), xsec_pt(X1, Y1, sc, -2, -24 * sy)
            dx, dy = x1 - x0, y1 - y0
            ext = 1.0 * eo(kh)
            p.line([(x0 - dx * ext * 0.5, y0 - dy * ext * 0.5), (x1 + dx * ext * 0.3, y1 + dy * ext * 0.3)], WHITE, 5)
        pill(p, X1, 470, "ANGLED HOOKS", kh, bg=YEL, size=40)
    # push from inside: arrows under the zip, pushing the walls apart
    kp = prog(t, t_push - 0.1, t_push + 0.2)
    if kp > 0:
        yy = Y1 + 125 * sc
        for side in (-1, 1):
            x0 = X1 + side * 40
            p.arrow((x0, yy), (x0 + side * (170 + 20 * math.sin(t * 9)) * eo(kp), yy), RED, 12, 32)
        pill(p, X1, 1075, "PUSH FROM INSIDE", kp, bg=RED, fg=WHITE, size=34)
    kh2 = prog(t, WT(1, 18) + 0.4, WT(1, 18) + 0.7)
    if kh2 > 0:
        lock_icon(p, 905, Y1 - 20, 50, kh2)
        pill(p, 905, Y1 + 75, "HOLDS", kh2, bg=GREEN, size=34)
    early_asks(p, t)

# ---------------- scene 2: pull from outside, then the patents ----------------
X2, Y2, S2 = 590, 745, 1.9

def patent_card(p, cx, cy, k, t, t_res, t_easy):
    if k <= 0: return
    s = eback(clamp(k))
    w, h = 840 * s, 520 * s
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 18, fill=PAPER, shadow=True)
    if s < 0.6: return
    p.text((cx, cy - 200), "U.S. PATENTS  ·  MINIGRIP", f2("dm", 40), INK)
    p.text((cx, cy - 150), "1988  ·  1996", f2("dm", 32), (110, 100, 80))
    p.line([(cx - 370, cy - 115), (cx + 370, cy - 115)], PAPER_D, 4)
    kr, ke = eo(prog(t, t_res, t_res + 0.6)), eo(prog(t, t_easy, t_easy + 0.6))
    p.text((cx - 370, cy - 45), "FORCE TO OPEN FROM INSIDE", f2("dm", 34), INK, anchor="ls")
    p.rr([cx - 370, cy - 25, cx - 370 + max(30, 740 * kr), cy + 45], 16, fill=RED)
    if kr > 0.7: p.text((cx - 370 + 740 * kr - 20, cy + 10), "HIGH", f2("anton", 46), WHITE, anchor="rm")
    p.text((cx - 370, cy + 125), "FROM OUTSIDE", f2("dm", 34), INK, anchor="ls")
    p.rr([cx - 370, cy + 145, cx - 370 + max(30, 220 * ke), cy + 215], 16, fill=GREEN)
    if ke > 0.7: p.text((cx - 370 + 220 * ke + 22, cy + 180), "EASY", f2("anton", 46), (30, 130, 85), anchor="lm")

@V.scene(2, 3)
def pull_and_patents(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    t_flaps, t_pull, t_peel = WT(2, 3), WT(2, 8), WT(2, 11)
    out = eio(prog(t, a3 - 0.15, a3 + 0.35))
    if out < 1:
        dy = -1300 * out
        u = eio(prog(t, t_pull, t_peel + 0.5))
        rot = 0.22 * eio(prog(t, t_pull, t_pull + 0.4))
        flex = bump(t, t_pull + 0.1, t_pull + 0.4, t_peel + 0.1, t_peel + 0.5)
        sep = 62 * eio(prog(t, t_pull + 0.35, t_peel + 0.6))
        zip_xsec(p, X2, Y2 + dy, S2, sep=sep, rot=rot, flex=flex)
        # flaps outlined + grip pads on them
        kf = prog(t, t_flaps - 0.1, t_flaps + 0.2)
        ft_l = flap_top(X2, Y2 + dy, S2, -1, sep=sep, rot=rot)
        ft_r = flap_top(X2, Y2 + dy, S2, 1)
        ft_l = (ft_l[0], ft_l[1] + 45); ft_r = (ft_r[0], ft_r[1] + 45)
        if kf > 0:
            for (x, y), side in ((ft_l, -1), (ft_r, 1)):
                fingertip(p, x - 40, y, 90, kf, w=80, h=46)
                fingertip(p, x + 40, y, 90, kf, w=80, h=46)
            pill(p, 540, 420 + dy, "THE FLAPS", kf * (1 - prog(t, t_pull - 0.1, t_pull + 0.1)), bg=WHITE, size=36)
        ka = bump(t, t_pull - 0.1, t_pull + 0.1, t_peel, t_peel + 0.25)
        if ka > 0:
            for (x, y), side in ((ft_l, -1), (ft_r, 1)):
                x0 = x + side * 78
                p.arrow((x0, y), (x0 + side * 70 * ka, y), YEL, 10, 26)
        ke = prog(t, WT(2, 13), WT(2, 13) + 0.3)
        pill(p, 540, 1080 + dy, "PEELS OPEN EASILY", ke, bg=GREEN, size=40)
        tick(p, 540 + 260, 1080 + dy, 30, prog(t, WT(2, 13) + 0.1, WT(2, 13) + 0.4))
    # patents
    kc = prog(t, a3 + 0.1, a3 + 0.5)
    pill(p, 540, 480, "ON PURPOSE", kc, bg=YEL, size=48)
    patent_card(p, 540, 810, prog(t, WT(3, 6) - 0.2, WT(3, 6) + 0.2), t, WT(3, 10), WT(3, 16))
    early_asks(p, t)

# ---------------- front view of a zip track (scenes 3 and 4) ----------------
TX0, TX1 = 120, 960

def track(p, y, seal_x, t, c_top=GRV, c_bot=RIB, c_closed=None, gap=26, film=True, flap_h=110, body_h=240,
          open_spans=(), lw=14, band=15):
    """Zip seen from the front: closed left of seal_x, open (two strips apart) to the right.
    open_spans: [(x0, x1, amount)] extra open sections inside the closed part."""
    if film:
        p.rr([TX0 - 20, y - flap_h, TX1 + 20, y - 18], 14, fill=FILM_F)
        p.rr([TX0 - 20, y + 18, TX1 + 20, y + body_h], 24, fill=FILM_F)
        p.line([(TX0 - 20, y + body_h - 20), (TX0 - 20, y - flap_h + 10)], FILM, 4)
        p.line([(TX1 + 20, y + body_h - 20), (TX1 + 20, y - flap_h + 10)], FILM, 4)
    two_tone = c_closed is None
    n = 80
    xs = [TX0 + (TX1 - TX0) * j / n for j in range(n + 1)]
    def opening(x):
        o = 1.0 if x > seal_x + 60 else (0.0 if x < seal_x else (x - seal_x) / 60)
        for x0, x1, amt in open_spans:
            if x0 - 40 < x < x1 + 40:
                e = 1.0 if x0 <= x <= x1 else 1 - min(abs(x - x0), abs(x - x1)) / 40
                o = max(o, amt * e)
        return o
    ops = [opening(x) for x in xs]
    for j in range(n):
        o = (ops[j] + ops[j + 1]) / 2
        x0, x1 = xs[j], xs[j + 1] + 1
        if o < 0.3:                                   # locked: the two strips pressed into one band
            if two_tone:
                p.rect([x0, y - band, x1, y], fill=c_top)
                p.rect([x0, y, x1, y + band], fill=c_bot)
            else:
                p.rect([x0, y - band, x1, y + band], fill=c_closed)
        else:                                         # open: two strips apart
            p.line([(xs[j], y - gap * ops[j]), (xs[j + 1], y - gap * ops[j + 1])], c_top, lw)
            p.line([(xs[j], y + gap * ops[j]), (xs[j + 1], y + gap * ops[j + 1])], c_bot, lw)

def pinch(p, x, y, k):
    fingertip(p, x, y, 90, k, w=110, h=72)

# ---------------- scene 3: the click ----------------
ZY3 = 640
CLICK_STEP = 64

def seal_x3(t):
    a4, _ = V.L(4)
    u = prog(t, WT(4, 3), WT(5, 11))
    return lerp(TX0 + 20, TX1 - 10, u)

def click_times3():
    a = WT(4, 3); b = WT(5, 11)
    out = []
    x0, x1 = TX0 + 20, TX1 - 10
    x = TX0 + 60
    while x < x1:
        out.append(a + (b - a) * (x - x0) / (x1 - x0)); x += CLICK_STEP
    return out

@V.scene(4, 6)
def clicks(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5); a6, e6 = L(6)
    out = eio(prog(t, a6 - 0.2, a6 + 0.25))
    sx = seal_x3(t)
    if out < 1:
        dy = -1300 * out
        track(p, ZY3 + dy, sx, t, gap=40, lw=20, band=20, flap_h=150, body_h=300)
        pinch(p, sx, ZY3 + dy, prog(t, WT(4, 3) - 0.3, WT(4, 3)))
        for tc in click_times3():
            if tc <= t < tc + 0.5:
                xc = seal_x3(tc)
                sound_waves(p, xc, ZY3 - 95 + dy, t, tc, r0=30, n=2)
                if (t - tc) < 0.35:
                    p.text((xc, ZY3 - 190 + dy - 50 * (t - tc)), "CLICK", f2("anton", 50), YEL)
        pill(p, 540, 400 + dy, "LISTEN", prog(t, WT(4, 1), WT(4, 1) + 0.3) * (1 - prog(t, WT(4, 7) - 0.1, WT(4, 7) + 0.1)), bg=WHITE, size=40)
        pill(p, 540, 400 + dy, "DESIGNED IN", prog(t, WT(4, 9), WT(4, 9) + 0.3) * (1 - prog(t, a5 + 0.1, a5 + 0.3)), bg=YEL, size=40)
        # patent card + magnifier on the rib's little breaks
        kcard = prog(t, a5 - 0.1, a5 + 0.25)
        pill(p, 540, 400 + dy, "PATENT: ZIPLOC'S OWNER", kcard * (1 - prog(t, WT(5, 6) - 0.1, WT(5, 6) + 0.1)), bg=WHITE, size=36)
        km = prog(t, WT(5, 6) - 0.2, WT(5, 6) + 0.2)
        if km > 0:
            mx, my, mr = 540, 885 + dy, 160 * eback(km)
            p.circle(mx, my, mr + 12, fill=WHITE)
            p.circle(mx, my, mr, fill=(24, 36, 58))
            if km > 0.6:
                off = (sx * 2.2) % 72
                for j in range(-4, 5):
                    x = mx + j * 72 - off + 36
                    if abs(x - mx) < mr - 30:
                        w = min(56, (mr - 30 - abs(x - mx)) * 2)
                        p.rr([x - w / 2, my - 34, x + w / 2, my + 34], 8, fill=RIB)
                p.line([(mx, my - mr + 16), (mx, my + mr - 16)], (255, 255, 255, 120), 3)
            p.line([(mx + mr * 0.74, my + mr * 0.74), (mx + mr * 1.02, my + mr * 1.02)], WHITE, 22)
            pill(p, 540, 400 + dy, "LITTLE BREAKS", km * (1 - prog(t, WT(5, 19) - 0.1, WT(5, 19) + 0.1)), bg=RIB, size=40)
        kshut = prog(t, WT(5, 20), WT(5, 20) + 0.3)
        if kshut > 0:
            pill(p, 540, 400 + dy, "SHUT", kshut, bg=GREEN, size=44)
            tick(p, 670, 400 + dy, 30, prog(t, WT(5, 20) + 0.1, WT(5, 20) + 0.4))
    # double zip + decibels
    kin = prog(t, a6 - 0.1, a6 + 0.3)
    if kin > 0:
        dy2 = 900 * (1 - eo(kin))
        y0 = 520 + dy2
        p.rr([TX0 - 20, y0 - 90, TX1 + 20, y0 + 170], 18, fill=FILM_F)
        sx2 = lerp(TX0, TX1 + 80, prog(t, a6 + 0.1, WT(6, 4)))
        for j, yy in enumerate((y0 - 15, y0 + 75)):
            track(p, yy, sx2, t, film=False, gap=16)
        pinch(p, min(sx2, TX1), y0 + 30, prog(t, a6 + 0.1, a6 + 0.3) * (1 - prog(t, WT(6, 4), WT(6, 4) + 0.3)))
        pill(p, 300, y0 - 135, "DOUBLE ZIP", prog(t, WT(6, 1) - 0.1, WT(6, 1) + 0.2), bg=WHITE, size=36)
        pill(p, 760, y0 - 135, "2006", prog(t, WT(6, 4) - 0.1, WT(6, 4) + 0.2), bg=YEL, size=40)
        # decibel gauge
        gk = prog(t, WT(6, 4), WT(6, 4) + 0.3)
        if gk > 0:
            gx, gy, gr = 540, 1075, 220 * eback(gk)
            p.arc([gx - gr, gy - gr, gx + gr, gy + gr], 180, 360, fill=SLATE_L, width=40)
            v = 0.5 * eo(prog(t, WT(6, 8), WT(6, 11) + 0.4)) + 0.02 * math.sin(t * 20) * prog(t, WT(6, 11), WT(6, 11) + 0.3)
            p.arc([gx - gr, gy - gr, gx + gr, gy + gr], 180, 180 + 180 * v, fill=YEL, width=40)
            ang = math.pi * (1 - v)
            p.line([(gx, gy), (gx + (gr - 50) * math.cos(ang), gy - (gr - 50) * math.sin(ang))], WHITE, 10)
            p.circle(gx, gy, 18, fill=WHITE)
            for j, lab in ((0, "0"), (1, "100")):
                p.text((gx - gr + 2 * gr * j, gy + 40), lab, f2("dm", 28), MUTED)
            big_number(p, t, WT(6, 11), 50, cx=gx - 50, cy=gy - 310, size=120, start=0, dur=0.6)
            if t > WT(6, 11): p.text((gx + 75, gy - 290), "dB", f2("anton", 64), WHITE)
            for tc in (WT(6, 8), WT(6, 8) + 0.35, WT(6, 11), WT(6, 11) + 0.35):
                sound_waves(p, gx, gy - 300, t, tc, r0=130, n=2, dur=0.6)

# ---------------- scene 4: red + yellow = orange ----------------
ZY4 = 700

@V.scene(7)
def colours(p, t, L):
    a, e = L(7)
    t_red, t_yel, t_full, t_orange = WT(7, 6), WT(7, 8), WT(7, 11), WT(7, 15)
    pill(p, 540, 400, "ANOTHER PATENT  ·  1981", prog(t, a, a + 0.3), bg=WHITE, size=36)
    sx = lerp(TX0 + 10, TX1 + 80, prog(t, t_yel + 0.3, t_orange - 0.2))
    # a section in the middle stays open until the pinch comes back for it
    gap_amt = 1.0 - eio(prog(t, t_orange - 0.15, t_orange + 0.25))
    track(p, ZY4, sx, t, c_top=ZRED, c_bot=ZYEL, c_closed=ZORA, gap=30, open_spans=[(470, 610, gap_amt)])
    pill(p, 230, ZY4 - 190, "RED", prog(t, t_red - 0.1, t_red + 0.2), bg=ZRED, fg=WHITE, size=36)
    pill(p, 400, ZY4 - 190, "YELLOW", prog(t, t_yel - 0.1, t_yel + 0.2), bg=ZYEL, size=36)
    if sx < TX1 + 60:
        pinch(p, sx, ZY4, prog(t, t_yel + 0.1, t_yel + 0.3))
    # the open bit: a cross until it closes
    kx = prog(t, t_full - 0.1, t_full + 0.2) * (1 - prog(t, t_orange - 0.1, t_orange + 0.1))
    if kx > 0:
        cross(p, 540, ZY4 + 150, 40, kx, shake_t=t - t_full)
        pill(p, 540, ZY4 + 250, "NOT FULLY SHUT", kx, bg=RED, fg=WHITE, size=34)
    if t > t_orange - 0.3:
        pinch(p, 540, ZY4, bump(t, t_orange - 0.3, t_orange - 0.15, t_orange + 0.4, t_orange + 0.6))
    ko = prog(t, t_orange + 0.2, t_orange + 0.5)
    if ko > 0:
        pill(p, 540, ZY4 + 250, "ALL ORANGE = SHUT", ko, bg=ZORA, size=40)
        tick(p, 790, ZY4 + 250, 30, prog(t, t_orange + 0.3, t_orange + 0.6))
    # colour sum, top right
    ks = prog(t, t_yel + 0.2, t_yel + 0.5)
    if ks > 0:
        y = ZY4 - 190
        p.circle(640, y, 30 * eback(ks), fill=ZRED)
        p.text((690, y), "+", f2("anton", 50), WHITE)
        p.circle(740, y, 30 * eback(ks), fill=ZYEL)
        p.text((790, y), "=", f2("anton", 50), WHITE)
        p.circle(845, y, 34 * eback(prog(t, t_orange - 0.2, t_orange + 0.1)), fill=ZORA)

# ---------------- scene 5: history ----------------
def dk_flag(p, cx, cy, k):
    if k <= 0: return
    w, h = 84 * eback(k), 60 * eback(k)
    p.rect([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=(200, 16, 46))
    p.rect([cx - w * 0.2, cy - h / 2, cx - w * 0.06, cy + h / 2], fill=WHITE)
    p.rect([cx - w / 2, cy - h * 0.09, cx + w / 2, cy + h * 0.09], fill=WHITE)

def jp_flag(p, cx, cy, k):
    if k <= 0: return
    w, h = 84 * eback(k), 56 * eback(k)
    p.rect([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=WHITE)
    p.circle(cx, cy, h * 0.3, fill=(188, 0, 45))

def garment(p, cx, cy, k, zk):
    """A simple jacket whose two front panels are joined by a plastic zip (zk = how far closed)."""
    if k <= 0: return
    s = eback(clamp(k))
    col, col_d = (90, 120, 170), (60, 86, 130)
    gap = 40 * (1 - zk)
    for side in (-1, 1):
        x0 = cx + side * (6 + gap)
        def P(x, y): return (x0 + side * x * s, cy + y * s)
        sleeve = [P(120, -120), P(160, -105), P(235, 85), P(180, 105), P(128, -20)]
        p.poly(sleeve, col_d)
        body = [P(0, -95), P(45, -150), P(120, -125), P(140, -100), P(140, 150), P(0, 150)]
        p.poly(body, col)
        p.line(body + [body[0]], col_d, 4)
        p.rect([min(x0, x0 + side * 12), cy - 95 * s, max(x0, x0 + side * 12), cy + 150 * s], fill=RIB if side < 0 else GRV)

@V.scene(8, 10)
def history(p, t, L):
    a8, e8 = L(8); a9, e9 = L(9); a10, e10 = L(10)
    t_dan, t_mad, t_1951, t_cloth = WT(8, 7), WT(8, 10), WT(8, 12), WT(8, 16)
    out = eio(prog(t, a9 - 0.2, a9 + 0.25))
    if out < 1:
        dy = -1300 * out
        # name card
        kn = prog(t, t_dan - 0.2, t_dan + 0.2) * (1 - prog(t, t_cloth - 0.2, t_cloth + 0.05))
        if kn > 0:
            s = eback(kn)
            p.rr([540 - 330 * s, 500 + dy - 85 * s, 540 + 330 * s, 500 + dy + 85 * s], 16, fill=PAPER, shadow=True)
            if s > 0.7:
                p.text((600, 478 + dy), "BORGE MADSEN", f2("anton", 64), INK)
                p.text((600, 540 + dy), "INVENTOR  ·  DENMARK", f2("dm", 28), (110, 100, 80))
                dk_flag(p, 300, 505 + dy, prog(t, t_dan, t_dan + 0.3))
        # a plastic zip snapping shut and open while the name is read
        kz = prog(t, a8 - 0.1, a8 + 0.3) * (1 - prog(t, t_1951 - 0.3, t_1951 - 0.1))
        if kz > 0:
            zz = 0.5 + 0.5 * math.cos((t - a8) * 4.2)
            zip_xsec(p, 540, 830 + dy, 1.5 * eback(kz), sep=70 * zz, walls=False)
            pill(p, 540, 1060 + dy, "A PLASTIC ZIP", kz, bg=WHITE, size=40)
        # patent sheet with the 1951 drawing, then the jacket
        kp = prog(t, t_1951 - 0.25, t_1951 + 0.15)
        if kp > 0:
            s = eback(kp)
            cx, cy = 540, 850 + dy
            p.rr([cx - 380 * s, cy - 250 * s, cx + 380 * s, cy + 260 * s], 16, fill=PAPER, shadow=True)
            if s > 0.7:
                p.text((cx, cy - 205), "U.S. PATENT 2,558,367", f2("dm", 32), INK)
                p.text((cx, cy - 160), "SEPARABLE FASTENER", f2("anton", 44), INK)
                kg = prog(t, t_cloth - 0.2, t_cloth + 0.2)
                if kg < 1:
                    # ridge-and-groove strips (end-on), as in the drawing
                    zs = 0.95 * (1 - kg)
                    if zs > 0.05:
                        zip_xsec(p, cx, cy + 60, zs, sep=50 * (0.5 + 0.5 * math.sin(t * 3)), walls=False)
                garment(p, cx, cy + 75, kg, eo(prog(t, t_cloth + 0.2, t_cloth + 0.9)))
                stamp = prog(t, t_1951, t_1951 + 0.25)
                if stamp > 0:
                    ss = lerp(1.6, 1.0, eo(stamp))
                    p.rr([cx + 285 - 75 * ss, cy - 105 - 36 * ss, cx + 285 + 75 * ss, cy - 105 + 36 * ss], 10, outline=RED, width=6)
                    p.text((cx + 285, cy - 105), "1951", f2("anton", int(50 * ss)), RED)
        pill(p, 540, 500 + dy, "FOR GARMENTS", prog(t, t_cloth + 0.1, t_cloth + 0.4), bg=YEL, size=48)
    # Japan: zip made as part of the bag
    if t > a9 - 0.3:
        k9 = eo(prog(t, a9 - 0.2, a9 + 0.3))
        dy = 1300 * (1 - k9) - 1300 * eio(prog(t, a10 - 0.2, a10 + 0.25))
        jp_flag(p, 250, 470 + dy, prog(t, WT(9, 2) - 0.1, WT(9, 2) + 0.2))
        pill(p, 600, 470 + dy, "A JAPANESE COMPANY", prog(t, WT(9, 2) - 0.1, WT(9, 2) + 0.2), bg=WHITE, size=36)
        # before: zip strip + separate bag, crossed
        kb = prog(t, WT(9, 4), WT(9, 4) + 0.3)
        if kb > 0:
            y = 640 + dy
            p.rr([150, y - 70, 470, y + 120], 18, fill=FILM_F)
            p.rr([150 + 40 * (1 - eo(kb)), y - 120, 470 + 40 * (1 - eo(kb)), y - 96], 8, fill=GRV)
            p.text((310, y + 170), "ZIP + BAG SEPARATE", f2("dm", 28), MUTED)
            cross(p, 310, y + 20, 50, prog(t, WT(9, 11) - 0.2, WT(9, 11)), shake_t=t - WT(9, 11))
        # after: one film off a roll, zip already on it, cut into bags
        ka = prog(t, WT(9, 8), WT(9, 8) + 0.3)
        if ka > 0:
            y = 640 + dy
            rx, ry = 620, y + 30
            run = (t * 120) % 150
            x_end = rx + 350 * eo(ka)
            p.rect([rx, ry - 70, x_end, ry + 120], fill=FILM_F)
            p.rect([rx, ry - 78, x_end, ry - 60], fill=GRV)
            for j in range(4):
                xc = rx + 60 + j * 150 - run + 150
                if rx + 75 < xc < x_end - 5:
                    p.line([(xc, ry - 82), (xc, ry + 120)], (255, 255, 255), 3)
            p.circle(rx, ry + 25, 80 * eback(ka), fill=FILM)
            p.circle(rx, ry + 25, 34 * eback(ka), fill=SLATE)
            ang = t * 4
            p.line([(rx, ry + 25), (rx + 34 * math.cos(ang) * eback(ka), ry + 25 + 34 * math.sin(ang) * eback(ka))], FILM, 5)
            p.text((800, y + 170), "ZIP + BAG IN ONE", f2("dm", 28), WHITE)
            tick(p, 940, y - 110, 34, prog(t, WT(9, 11), WT(9, 11) + 0.3))
            pill(p, 540, 980 + dy, "ZIP = PART OF THE BAG", prog(t, WT(9, 11), WT(9, 11) + 0.3), bg=YEL, size=40)
    # 1968: Dow sells them as Ziploc
    if t > a10 - 0.3:
        k10 = eo(prog(t, a10 - 0.2, a10 + 0.3))
        dy = 1300 * (1 - k10)
        big_number(p, t, WT(10, 2) - 0.2, 1968, cx=540, cy=600 + dy, size=230, start=1951, dur=0.9)
        pill(p, 540, 790 + dy, "DOW", prog(t, WT(10, 3) - 0.1, WT(10, 3) + 0.2), bg=WHITE, size=44)
        kz = prog(t, WT(10, 9) - 0.15, WT(10, 9) + 0.2)
        pill(p, 540, 900 + dy, "SOLD AS \"ZIPLOC\"", kz, bg=YEL, size=48)
        # bags dropping into a pile
        for j in range(6):
            t0 = WT(10, 5) + j * 0.22
            kk = eo(prog(t, t0, t0 + 0.45))
            if kk > 0:
                bx = 250 + j * 116
                by = lerp(960, 1060, kk) + dy
                p.rr([bx - 46, by - 50, bx + 46, by + 50], 10, fill=FILM_F)
                p.line([(bx - 46, by - 50), (bx - 46, by + 50), (bx + 46, by + 50), (bx + 46, by - 50), (bx - 46, by - 50)], FILM, 3)
                p.rect([bx - 46, by - 36, bx + 46, by - 26], fill=GRV)

# ---------------- scene 6: comment ask + follow ----------------
@V.scene(11, 12)
def outro(p, t, L):
    a11, e11 = L(11); a12, e12 = L(12)
    gone = eio(prog(t, a12 - 0.25, a12 + 0.15))
    if gone < 1:
        dy = -1300 * gone
        t_burst = WT(11, 5) + 0.1
        bul = 0.9 * eo(prog(t, a11 - 0.2, t_burst)) + 0.06 * math.sin(t * 22) * prog(t, a11, t_burst) * (1 - prog(t, t_burst, t_burst + 0.1))
        u = eo(prog(t, t_burst, t_burst + 0.25))
        sc = 1.0
        ny = 560 + dy
        shk = 4 * math.sin(t * 60) * prog(t, t_burst - 0.6, t_burst) * (1 - u)
        pouch(p, 540, ny, sc, bulge=bul * (1 - 0.5 * u), shake=shk)
        zip_xsec(p, 540, ny, sc, sep=110 * u, rot=0.2 * u, bulge=bul * (1 - 0.5 * u), shake=shk)
        # sweets: inside, then flying out of the top
        for j in range(7):
            ang = j * 2.4
            r = 70 + 40 * ((j * 37) % 5) / 5
            x0 = 540 + math.cos(ang) * r * sc * (1.2 + 0.4 * bul)
            y0 = ny + 330 * sc + math.sin(ang) * r * sc * 0.8
            if t > t_burst:
                tt = t - t_burst
                vx = (j - 3) * 140
                x0 = x0 + vx * tt
                y0 = y0 + (-1100 + 1800 * tt) * tt * (0.6 + 0.08 * j)
            p.circle(x0, y0, 38, fill=SWEETS[j % len(SWEETS)])
        pill(p, 830, 520 + dy, "BURST?", prog(t, t_burst, t_burst + 0.3), bg=RED, fg=WHITE, size=56)
        kc = prog(t, WT(11, 9), WT(11, 9) + 0.3)
        comment_bubble(p, 860, 1000 + dy, kc, t, sc0=0.5)
        pill(p, 470, 1060 + dy, "TELL ME IN THE COMMENTS", kc, bg=WHITE, size=38)
    fk = prog(t, a12 + 0.05, a12 + 0.4)
    if fk > 0:
        pill(p, 575, 560, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 560, fk, t, a12 + 0.05)
        p.text((540, 720), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 850), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        zs = 0.42 * eback(fk)
        if zs > 0.02:
            zip_xsec(p, 540, 1010, zs, sep=70 * (1 - eback(prog(t, a12 + 0.7, a12 + 1.0))), walls=False)
        tick(p, 660, 1010, 30, prog(t, a12 + 1.0, a12 + 1.3))

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    out = [(0.1, "pop"), (HK["pull"][0] + 0.4, "click"), (HK["opens"], "ding"), (HK["push"][0] + 0.1, "boing"),
           (HK["holds"], "thud"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(WT(1, 5), "pop"), (WT(1, 6) + 0.4, "click"), (WT(1, 6) + 0.45, "click"), (WT(1, 9), "pop"),
            (WT(1, 14), "pop"), (WT(1, 16), "boing"), (WT(1, 20) + 0.2, "ding")]
    out += [(WT(2, 3), "pop"), (WT(2, 11), "click"), (WT(2, 13), "ding"), (L(3)[0] + 0.1, "pop"),
            (WT(3, 6), "whoosh"), (WT(3, 10), "pop"), (WT(3, 16), "ding")]
    out += [(tc, "click") for tc in click_times3()]
    out += [(WT(5, 6), "pop"), (WT(5, 20), "ding")]
    a6, _ = L(6)
    sx_t0, sx_t1 = a6 + 0.1, WT(6, 4)
    for j in range(10):
        out.append((sx_t0 + (sx_t1 - sx_t0) * j / 10, "click"))
    out += [(WT(6, 4), "pop"), (WT(6, 8), "click"), (WT(6, 8) + 0.35, "click"), (WT(6, 11), "ding")]
    t_yel, t_or = WT(7, 8), WT(7, 15)
    for j in range(12):
        out.append((t_yel + 0.3 + (t_or - 0.2 - t_yel - 0.3) * j / 12, "click"))
    out += [(WT(7, 11), "thud"), (t_or, "click"), (t_or + 0.3, "ding")]
    out += [(WT(8, 7), "pop"), (WT(8, 12), "thud"), (WT(8, 16), "whoosh"), (WT(9, 2), "pop"), (WT(9, 11), "ding"),
            (WT(10, 2), "pop"), (WT(10, 9), "ding")]
    out += [(WT(11, 5) + 0.1, "burst"), (WT(11, 9), "pop"), (L(12)[0] + 0.05, "pop"), (L(12)[0] + 1.0, "ding")]
    return out

if __name__ == "__main__":
    V.main()
