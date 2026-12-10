"""Episode 33 (long): How does Velcro grip? Posts 16:00 on 10 Dec 2026.
    python3 -I videos/2026-12-10-velcro/make.py tts | stills ... | render videos/2026-12-10-velcro.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "velcro", episode=33, title="How does *Velcro* actually *grip*?",
    lines=[
        "On classic Velcro, every hook started out as a loop.",
        "Machines weave tiny nylon loops, heat them so they keep their shape, then snip one side of each loop. What's left is a hook.",
        "The other strip keeps its loops: soft, fuzzy, and far more of them than there are hooks.",
        "Press the two together, and the hooks catch in the loops and hold.",
        "Peel it, and the hooks let go one row at a time. That's why it opens so easily.",
        "But slide it sideways, and it holds on far harder. In one lab test, over ten times harder.",
        "The idea came from a dog. In the nineteen forties, Swiss engineer George de Mestral found burrs stuck all over his dog's fur.",
        "Under a microscope, each burr was covered in tiny hooks, caught in the loops of fur and thread.",
        "Copying it took years. His first cotton tapes wore out, so he switched to nylon, and patented it in nineteen fifty-five.",
        "The name joins two French words: velure, for velvet, and crochet, for hook.",
        "The company even made a music video asking people to say hook and loop. Which do you say? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "On *classic* Velcro, every *hook* started out as a *loop*.",
        "Machines weave tiny *nylon* loops, *heat* them so they keep their shape, then *snip* one side of each loop. What's left is a *hook*.",
        "The other strip keeps its *loops*: soft, *fuzzy*, and far *more* of them than there are hooks.",
        "Press the two *together*, and the hooks *catch* in the loops and *hold*.",
        "*Peel* it, and the hooks let go *one row* at a time. That's why it opens so *easily*.",
        "But slide it *sideways*, and it holds on far *harder*. In one lab test, over *10 times* harder.",
        "The idea came from a *dog*. In the *1940s*, Swiss engineer George de Mestral found *burrs* stuck all over his dog's *fur*.",
        "Under a *microscope*, each burr was covered in tiny *hooks*, caught in the *loops* of fur and thread.",
        "Copying it took *years*. His first *cotton* tapes wore out, so he switched to *nylon*, and patented it in *1955*.",
        "The name joins two *French* words: *velours*, for velvet, and *crochet*, for hook.",
        "The company even made a *music video* asking people to say *hook and loop*. Which do *you* say? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

from studio.kit import _phrase_spans, _phrases

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(5)
    if kind == "snip":                     # scissors closing on one leg of a loop
        n = int(0.07 * sr); tt = np.arange(n) / sr
        sig = 0.55 * np.sin(2 * np.pi * 4300 * tt) * np.exp(-tt / 0.007) + 0.45 * rng.standard_normal(n) * np.exp(-tt / 0.005)
        return 0.42 * sig
    if kind == "rip":                      # one row of hooks tearing free
        n = int(0.14 * sr); tt = np.arange(n) / sr
        crack = rng.standard_normal(n) * (rng.random(n) < 0.3)
        sig = np.convolve(crack, np.ones(3) / 3, "same") * np.exp(-tt / 0.045)
        return 0.55 * sig
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
NYL, NYL_D = (238, 243, 250), (170, 184, 204)
TAPE_H, TAPE_HD = (58, 130, 220), (34, 86, 160)
TAPE_L, TAPE_LD = (236, 116, 92), (172, 72, 56)
FUZZ = (255, 190, 166)
ROD, ROD_D = (156, 166, 182), (100, 110, 128)
HEAT = (255, 116, 60)
STEEL, STEEL_L = (150, 160, 176), (222, 228, 238)
FURC, FURC_D = (204, 146, 88), (150, 102, 58)
BURR, BURR_D = (128, 96, 52), (86, 62, 30)
GRASS, GRASS_D = (64, 150, 96), (40, 110, 70)
COTTON, COTTON_D = (236, 222, 190), (184, 166, 130)
PAPER, PAPER_D = (244, 236, 214), (196, 182, 150)
VELVET, VELVET_L = (128, 62, 160), (176, 112, 206)
LENS_BG = (232, 238, 226)

TOP = 372

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

def shade(c, f):
    return tuple(int(clamp(v * f, 0, 255)) for v in c)

_PC = {}
def P(i, k=0):
    """Start time of phrase k (split at punctuation) of line i."""
    key = (i, k)
    if key not in _PC:
        li = V.timing["lines"][i]
        spans, _, _ = _phrase_spans(li, _phrases(V.display[i].split()))
        _PC[key] = li["start"] + spans[min(k, len(spans) - 1)][0]
    return _PC[key]

# ---------------- loops and hooks ----------------
def loop_pts(cx, base, h, hw, n=12):
    top = base - h + hw
    pts = [(cx - hw, base), (cx - hw, top)]
    for i in range(1, n):
        a = math.pi + math.pi * i / n
        pts.append((cx + hw * math.cos(a), top + hw * math.sin(a)))
    pts += [(cx + hw, top), (cx + hw, base)]
    return pts

def partial(pts, f):
    if f >= 1: return pts
    if f <= 0: return pts[:1]
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    d = f * sum(segs); out = [pts[0]]
    for i, l in enumerate(segs):
        if d <= l:
            k = d / max(l, 1e-6); a, b = pts[i], pts[i + 1]
            out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)); break
        out.append(pts[i + 1]); d -= l
    return out

def nylon(p, cx, base, h, hw, col=NYL, w=12, cut=0.0, form=1.0, tip=0.42, flip=False, lean=0.0, stub=True):
    """A woven loop (cut=0) that springs into a hook (cut=1). flip hangs it down from the tape."""
    top = base - h + hw
    def tr(pt):
        x, y = pt
        x += lean * (base - y) / max(1.0, h)
        if flip: y = 2 * base - y
        return (x, y)
    if cut <= 0:
        pts = partial(loop_pts(cx, base, h, hw), form)
        if len(pts) > 1: p.line([tr(q) for q in pts], col, w)
        return
    c = clamp(cut)
    pts = loop_pts(cx, base, h, hw)[:-1]
    L = (base - top) * tip
    th = 0.6 * math.sin(c * math.pi * 2.5) * (1 - c) - 0.12 * c
    end = (cx + hw + L * math.sin(th), top + L * math.cos(th))
    if stub:
        st = top + L + 24 + 10 * c
        if st < base - 4:
            p.line([tr((cx + hw, base)), tr((cx + hw, st))], shade(col, 0.72), w)
    p.line([tr(q) for q in pts + [end]], col, w)
    ex, ey = tr(end)
    p.circle(ex, ey, w * 0.55, fill=col)

def scissors(p, x, y, op, sc=1.0):
    """Scissors pointing right, pivot at (x, y). op = half-opening angle (radians)."""
    for s in (-1, 1):
        a = s * op
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy * s, ux * s
        tip = (x + 165 * sc * ux, y + 165 * sc * uy)
        p.poly([(x - 18 * sc * ux, y - 18 * sc * uy), tip,
                (x + 36 * sc * ux + 24 * sc * nx, y + 36 * sc * uy + 24 * sc * ny)], STEEL_L)
        hx, hy = x - 100 * sc * math.cos(op), y - s * (40 * sc + 90 * sc * math.sin(op))
        p.line([(x, y), (hx + 20 * sc, hy)], RED, int(16 * sc))
        p.circle(hx, hy, 30 * sc, outline=RED, width=13 * sc)
    p.circle(x, y, 9 * sc, fill=STEEL)

def tape(p, x0, x1, y, h, col, col_d):
    with p.flat():
        p.rr([x0, y, x1, y + h], 10, fill=col_d)
        p.rr([x0, y, x1, y + h - 6], 10, fill=col)
        for k in range(int((x1 - x0) / 26)):
            xx = x0 + 14 + k * 26
            p.line([(xx, y + 8), (xx + 10, y + h - 12)], shade(col, 0.82), 3)

# ---------------- asks (comment + follow), top slot ----------------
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
QTEXT = "VELCRO, OR HOOK AND LOOP?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 170, TOP, kq, t, sc0=0.36)
        pill(p, 590, TOP, QTEXT, kq, bg=WHITE, size=36)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: a loop becomes a hook ----------------
BIG_X = [180, 360, 540, 720, 900]
ROW_X = [190 + i * 140 for i in range(6)]
SNIP0, SNIP1 = 0.35, 2.1

def blade_x(t, t0, t1, x0=20, x1=1060):
    return lerp(x0, x1, prog(t, t0, t1))

def cut_time(cx, hw, t0, t1, x0=20, x1=1060):
    return t0 + (t1 - t0) * clamp(((cx + hw - 150) - x0) / (x1 - x0))

@V.scene(0, 1)
def loop_to_hook(p, t, L):
    a0, e0 = L(0); a1, e1 = L(1)
    p10, p11, p12, p13 = P(1, 0), P(1, 1), P(1, 2), P(1, 3)
    sw = eio(prog(t, a1 - 0.35, a1 + 0.1))
    # --- part A: five big loops snipped into hooks
    if sw < 1:
        dx = -1150 * sw
        k = eback(prog(t, 0.0, 0.3))
        tape(p, 90 + dx, 990 + dx, 1010, 70, TAPE_H, TAPE_HD)
        bx = blade_x(t, SNIP0, SNIP1)
        for cx in BIG_X:
            tc = cut_time(cx, 50, SNIP0, SNIP1)
            c = prog(t, tc, tc + 0.9)
            nylon(p, cx + dx, 1012, 430 * k, 50, NYL, 20, cut=c, tip=0.44)
            sp = bump(t, tc, tc + 0.08, tc + 0.25, tc + 0.4)
            if sp > 0: sparkle(p, cx + 50 + dx, 1012 - 430 + 50 + 190, 34 * sp)
        if SNIP0 - 0.1 < t < SNIP1 + 0.2:
            op = 0.06 + 0.22 * abs(math.sin((t - SNIP0) * 11))
            scissors(p, bx - 150 + dx, 830, op, 1.0)
        kl = bump(t, 0.1, 0.35, 1.0, 1.15)
        pill(p, 540 + dx, 470, "LOOP", kl, bg=WHITE, size=64)
        kh = prog(t, 1.2, 1.45)
        pill(p, 540 + dx, 470, "HOOK", kh, bg=YEL, size=64)
    # --- part B: how the machine does it
    if sw > 0:
        dx = 1150 * (1 - sw)
        base, h, hw = 1000, 250, 36
        rod_y = base - h + hw
        rod_dx = 1100 * eio(prog(t, p12 - 0.25, p12 + 0.25))
        heat = bump(t, p11, p11 + 0.4, p12 - 0.1, p12 + 0.5)
        if heat > 0:
            for j in range(7):
                x = 120 + j * 140 + dx
                pts = []
                for s in range(12):
                    yy = 1120 - s * 40 - ((t * 120) % 40)
                    pts.append((x + 14 * math.sin(yy / 30 + j), yy))
                p.line(pts, mix(BG2, HEAT, heat), 6)
        if rod_dx < 1100:
            with p.flat():
                p.rr([80 + dx + rod_dx, rod_y - 18, 1000 + dx + rod_dx, rod_y + 18], 18, fill=ROD_D)
                p.rr([80 + dx + rod_dx, rod_y - 18, 1000 + dx + rod_dx, rod_y + 8], 16, fill=ROD)
        tape(p, 110 + dx, 970 + dx, base, 62, TAPE_H, TAPE_HD)
        t2a, t2b = p12 + 0.3, p13 - 0.05
        for i, cx in enumerate(ROW_X):
            f = prog(t, p10 + 0.1 + i * 0.28, p10 + 0.55 + i * 0.28)
            tc = cut_time(cx, hw, t2a, t2b, 20, 1060)
            c = prog(t, tc, tc + 0.8)
            bnc = 1 + 0.08 * bump(t, p13 + i * 0.07, p13 + 0.15 + i * 0.07, p13 + 0.3 + i * 0.07, p13 + 0.5 + i * 0.07)
            col = mix(NYL, HEAT, heat * 0.85)
            nylon(p, cx + dx, base + 2, h * bnc, hw, col, 13, cut=c, form=f, tip=0.42)
            if 0 < f < 1:
                pt = partial(loop_pts(cx, base + 2, h, hw), f)[-1]
                p.circle(pt[0] + dx, pt[1], 14, fill=YEL)
        if t2a - 0.1 < t < t2b + 0.25:
            op = 0.06 + 0.2 * abs(math.sin((t - t2a) * 12))
            scissors(p, blade_x(t, t2a, t2b) - 150 + dx, base - h * 0.42 + 60, op, 0.8)
        pill(p, 540 + dx, 540, "WOVEN NYLON LOOPS", bump(t, p10 + 0.2, p10 + 0.5, p11 - 0.1, p11 + 0.1), bg=WHITE, size=44)
        pill(p, 540 + dx, 540, "HEAT SETS THE SHAPE", bump(t, p11 + 0.1, p11 + 0.4, p12 - 0.1, p12 + 0.1), bg=ORANGE, size=44)
        pill(p, 540 + dx, 540, "SNIP ONE SIDE", bump(t, p12 + 0.1, p12 + 0.4, p13 - 0.1, p13 + 0.1), bg=WHITE, size=44)
        pill(p, 540 + dx, 540, "= A HOOK", prog(t, p13 + 0.05, p13 + 0.35), bg=YEL, size=52)
        tick(p, 800 + dx, 540, 40, prog(t, p13 + 0.4, p13 + 0.7))
    early_asks(p, t)

# ---------------- scene 2: the loop side, pressed together ----------------
HOOK_X = [160 + i * 125 for i in range(7)]
_rng = np.random.default_rng(33)
FUZZ_LOOPS = []
for j in range(24):
    x = 118 + j * 36 + float(_rng.uniform(-8, 8))
    if min(abs(x - hx) for hx in HOOK_X) < 26: continue
    FUZZ_LOOPS.append((x, float(_rng.uniform(70, 125)), float(_rng.uniform(14, 24)), float(_rng.uniform(-18, 18)), float(_rng.uniform(0, 6))))

@V.scene(2, 3)
def loop_side(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    p20, p21, p22, p23 = P(2, 0), P(2, 1), P(2, 2), P(2, 3)
    p30, p31 = P(3, 0), P(3, 1)
    lb = 1040                                         # loop tape top
    sl = 1150 * (1 - eo(prog(t, a2 - 0.3, a2 + 0.35)))
    press = eio(prog(t, p30 + 0.1, p30 + 0.9))
    lift = 26 * eo(prog(t, p31 + 0.3, p31 + 0.8))
    dy = 352 * press - lift
    hb = 520 + dy                                     # hook tape bottom
    wig = 1 + 2.2 * bump(t, p21, p21 + 0.2, p23, p23 + 0.4)
    hook_bot = hb + 130
    # loop strip
    tape(p, 100 + sl, 980 + sl, lb, 64, TAPE_L, TAPE_LD)
    glow = prog(t, p23 + 0.1, p23 + 1.3)
    for n, (x, h, hw, ln, ph) in enumerate(FUZZ_LOOPS):
        lit = glow * len(FUZZ_LOOPS) > n
        nylon(p, x + sl, lb + 2, h, hw, YEL if lit and t < e2 + 0.2 else FUZZ, 7, lean=ln + 7 * wig * math.sin(t * 3 + ph))
    caught = prog(t, p31 + 0.2, p31 + 0.6)
    for i, hx in enumerate(HOOK_X):
        top_free = lb + 2 - 112
        top_c = hook_bot - 16
        top = lerp(top_free, top_c, caught) if press > 0.9 else top_free
        nylon(p, hx + 2 + sl, lb + 2, lb + 2 - top, 13, YEL if (glow >= 1 and t < e2 + 0.2) else FUZZ, 7,
              lean=4 * wig * math.sin(t * 3 + i))
    # hook strip
    tape(p, 100, 980, hb - 62, 62, TAPE_H, TAPE_HD)
    for i, hx in enumerate(HOOK_X):
        nylon(p, hx - 20, hb, 130, 20, NYL, 10, cut=1.0, tip=0.45, flip=True, stub=False)
    for i, hx in enumerate(HOOK_X):
        sp = bump(t, p31 + 0.25 + i * 0.06, p31 + 0.35 + i * 0.06, p31 + 0.6 + i * 0.06, p31 + 0.8 + i * 0.06)
        if sp > 0: sparkle(p, hx + 2, hook_bot - 4, 30 * sp)
    # press arrows
    ka = bump(t, p30 - 0.1, p30 + 0.15, p30 + 0.8, p30 + 1.0)
    if ka > 0:
        for x in (300, 780):
            p.arrow((x, hb - 210), (x, hb - 90), YEL, 16, 40)
    pill(p, 540 + sl, 760, "LOOP SIDE", bump(t, p20 + 0.1, p20 + 0.4, p21 + 0.0, p21 + 0.2), bg=TAPE_L, fg=INK, size=44)
    pill(p, 540, 760, "SOFT & FUZZY", bump(t, p21 + 0.1, p21 + 0.4, p23 - 0.05, p23 + 0.15), bg=FUZZ, size=48)
    pill(p, 540, 760, "MORE LOOPS THAN HOOKS", bump(t, p23 + 0.1, p23 + 0.4, e2 + 0.1, e2 + 0.3), bg=YEL, size=44)
    pill(p, 540, 450, "CAUGHT!", prog(t, p31 + 0.5, p31 + 0.8), bg=YEL, size=50)
    tick(p, 740, 450, 38, prog(t, p31 + 1.3, p31 + 1.6))
    early_asks(p, t)

# ---------------- scene 3: peel vs sideways ----------------
ROWS = [150 + i * 86 for i in range(10)]

def joined_strip(p, t, yt, xf=0.0, shift=0.0, lean=0.0, rel_t=None):
    """Hook tape on top (centre line yt) over loop tape. xf = peel front x (left of it is lifted)."""
    yb = yt + 150
    def lift(x):
        return -min(250, max(0.0, xf - x) * 0.72)
    # loop tape + loops (stay put)
    p.line([(100 - shift, yb), (980 - shift, yb)], TAPE_LD, 52)
    p.line([(100 - shift, yb - 4), (980 - shift, yb - 4)], TAPE_L, 44)
    for x in ROWS:
        nylon(p, x + 4 - shift, yb - 24, 78, 15, FUZZ, 7)
    # hooks hanging from the top tape
    for x in ROWS:
        dy = lift(x)
        nylon(p, x - 14 + shift, yt + 24 + dy, 86, 15, NYL, 9, cut=1.0, tip=0.45, flip=True, stub=False, lean=lean)
    pts = [(x + shift, yt + lift(x)) for x in range(100, 981, 20)]
    p.line(pts, TAPE_HD, 52)
    p.line([(x, y - 4) for x, y in pts], TAPE_H, 44)
    return pts[0]

@V.scene(4, 5)
def peel_vs_slide(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5)
    p40, p41, p42 = P(4, 0), P(4, 1), P(4, 2)
    p50, p51, p52, p53 = P(5, 0), P(5, 1), P(5, 2), P(5, 3)
    if t < a5 - 0.25:
        k = eback(prog(t, a4 - 0.3, a4 + 0.1))
        f0, f1 = p40 + 0.35, p42 + 0.4
        xf = lerp(100, 1010, prog(t, f0, f1))
        yt = 740 + 300 * (1 - k)
        end = joined_strip(p, t, yt, xf)
        for x in ROWS:
            tr = f0 + (f1 - f0) * (x - 14 - 100) / 910
            sp = bump(t, tr, tr + 0.06, tr + 0.2, tr + 0.35)
            if sp > 0: sparkle(p, x - 14, yt + 90, 34 * sp)
        ka = bump(t, p40 - 0.1, p40 + 0.15, e4, e4 + 0.2)
        if ka > 0 and xf > 140:
            ex, ey = end
            p.arrow((ex + 10, ey - 10), (ex - 40, ey - 85), YEL, 16, 36)
        freed = sum(1 for x in ROWS if xf > x - 14)
        pill(p, 540, 1080, f"ONE ROW AT A TIME", bump(t, p41 + 0.2, p41 + 0.5, p42 - 0.05, p42 + 0.15), bg=WHITE, size=44)
        pill(p, 540, 1080, "OPENS EASILY", prog(t, p42 + 0.1, p42 + 0.4), bg=GREEN, size=48)
        if p41 < t < p42 + 0.6:
            p.text((860, 1000), f"{freed}/10", f2("anton", 56), YEL)
    else:
        k = eback(prog(t, a5 - 0.25, a5 + 0.15))
        pull = eio(prog(t, p50 + 0.2, p50 + 0.9))
        jit = 3 * math.sin(t * 34) * bump(t, p50 + 0.6, p50 + 0.8, p52, p52 + 0.3)
        shift = 16 * pull + jit
        yt = 600 + 300 * (1 - k)
        joined_strip(p, t, yt, 0.0, shift, lean=-22 * pull)
        ka = pull * (1 - prog(t, e5, e5 + 0.2))
        if ka > 0:
            p.arrow((640, yt - 70), (960, yt - 70), YEL, 18, 44)
            p.arrow((440, yt + 225), (120, yt + 225), YEL, 18, 44)
        pill(p, 540, 450, "SIDEWAYS: HOLDS", bump(t, p51 + 0.1, p51 + 0.4, p53 - 0.1, p53 + 0.1), bg=GREEN, size=48)
        if t > p52:
            p.text((540, 935), "ONE LAB TEST (PSI)", f2("dm", 32), MUTED)
            bar_chart(p, t, p52 + 0.1, [("PEEL  1.2", 1.2), ("SIDEWAYS  14", 14.0)], x0=140, y0=1000, w=800, bar_h=58, gap=34)
        pill(p, 540, 450, "OVER 10x HARDER", prog(t, p53 + 0.1, p53 + 0.4), bg=YEL, size=52)

# ---------------- scene 4: the dog and the burrs ----------------
PLANTS = [300, 560, 800]
BURR_OFF = [(-70, -40), (-10, -52), (50, -38), (-95, 0), (-30, -14), (30, -8), (-60, 24), (10, 22), (70, 12)]

def burr(p, x, y, r=17, rot=0.0):
    for k in range(10):
        a = rot + k * math.pi / 5
        p.line([(x + r * 0.6 * math.cos(a), y + r * 0.6 * math.sin(a)), (x + (r + 10) * math.cos(a), y + (r + 10) * math.sin(a))], BURR_D, 4)
    p.circle(x, y, r, fill=BURR)

def dog(p, x, t, walking, shake=0.0):
    sx = 6 * math.sin(t * 40) * shake
    x += sx
    ph = t * 9 if walking else 0.0
    for i, lx in enumerate((x - 85, x - 45, x + 45, x + 85)):
        sw = 26 * math.sin(ph + (0 if i in (0, 3) else math.pi))
        p.line([(lx, 915), (lx + sw, 1000)], FURC_D if i in (1, 2) else FURC, 22)
    wag = math.sin(t * 12) * 18
    p.line([(x - 112, 870), (x - 160, 815 + wag), (x - 175, 790 + wag)], FURC, 16)
    p.ell([x - 125, 840, x + 115, 935], fill=FURC)
    p.circle(x + 122, 820, 54, fill=FURC)
    p.ell([x + 140, 815, x + 218, 862], fill=FURC)
    p.circle(x + 214, 830, 11, fill=DARK)
    p.circle(x + 138, 806, 8, fill=DARK)
    p.poly([(x + 92, 780), (x + 120, 770), (x + 108, 850), (x + 86, 838)], FURC_D)
    p.line([(x + 84, 852), (x + 112, 870)], RED, 12)

def dog_x(t, a6, stop_t):
    return lerp(-260, 600, clamp((t - a6) / max(0.1, stop_t - a6)))

@V.scene(6, 7)
def dog_and_burrs(p, t, L):
    a6, e6 = L(6); a7, e7 = L(7)
    p60, p61, p62 = P(6, 0), P(6, 1), P(6, 2)
    p70, p71, p72 = P(7, 0), P(7, 1), P(7, 2)
    stop_t = p62 + 2.4
    zoom = eback(prog(t, a7 - 0.25, a7 + 0.35))
    if zoom < 0.999:
        # alpine scene
        with p.flat():
            p.poly([(60, 1000), (260, 640), (470, 1000)], SLATE_L)
            p.poly([(205, 740), (260, 640), (318, 745), (285, 728), (258, 750), (232, 730)], WHITE)
            p.poly([(360, 1000), (650, 560), (960, 1000)], SLATE)
            p.poly([(585, 660), (650, 560), (718, 664), (680, 648), (650, 672), (618, 650)], WHITE)
            p.poly([(700, 1000), (880, 720), (1020, 1000)], SLATE_L)
            p.rect([60, 1000, 1020, 1150], fill=GRASS_D)
            p.rect([60, 1000, 1020, 1016], fill=GRASS)
        x = dog_x(t, a6, stop_t)
        for n, px in enumerate(PLANTS):
            p.line([(px, 1004), (px, 820)], GRASS, 9)
            p.line([(px, 930), (px - 40, 900)], GRASS, 7)
            p.line([(px, 900), (px + 36, 872)], GRASS, 7)
        stuck = 0
        for n, px in enumerate(PLANTS):
            tp = a6 + (stop_t - a6) * clamp((px - 120 + 260) / 860)
            for j in range(3):
                bi = n * 3 + j
                home = (px + (-22, 20, 0)[j], (842, 822, 800)[j])
                k = eo(prog(t, tp + j * 0.07, tp + 0.4 + j * 0.07))
                ox, oy = BURR_OFF[bi]
                tgt = (x + ox, 885 + oy)
                bx = lerp(home[0], tgt[0], k)
                by = lerp(home[1], tgt[1], k) - 70 * math.sin(math.pi * k)
                if k >= 1: stuck += 1
                if k <= 0 or k >= 1: continue
                burr(p, bx, by, 15, t)
        dog(p, x, t, t < stop_t, shake=bump(t, stop_t, stop_t + 0.1, stop_t + 0.9, stop_t + 1.1))
        for n, px in enumerate(PLANTS):
            tp = a6 + (stop_t - a6) * clamp((px - 120 + 260) / 860)
            for j in range(3):
                bi = n * 3 + j
                k = eo(prog(t, tp + j * 0.07, tp + 0.4 + j * 0.07))
                if k <= 0:
                    home = (px + (-22, 20, 0)[j], (842, 822, 800)[j])
                    burr(p, home[0], home[1], 15, 0.3 * j)
                elif k >= 1:
                    ox, oy = BURR_OFF[bi]
                    burr(p, x + ox, 885 + oy, 15, 0.5 * bi)
        pill(p, 540, 450, "1940s · SWITZERLAND", bump(t, p61 + 0.05, p61 + 0.35, e6 + 0.2, e6 + 0.4), bg=WHITE, size=44)
        pill(p, 540, 540, "SWISS ENGINEER", bump(t, p62 + 0.1, p62 + 0.4, e6 + 0.2, e6 + 0.4), bg=YEL, size=40)
        if stuck:
            pill(p, x + 20, 690, f"BURRS x{stuck}", prog(t, p62 + 1.0, p62 + 1.3) * (1 - zoom), bg=RED, fg=WHITE, size=40)
    if zoom > 0:
        cx, cy, R = 540, 700, 320 * zoom
        p.circle(cx, cy, R + 16, fill=DARK)
        with p.flat():
            p.circle(cx, cy, R, fill=LENS_BG)
        if zoom > 0.6:
            sc = zoom
            # fur strands crossing the view
            for s in range(6):
                y0 = cy - 240 + s * 96
                seg = []
                for xx in range(cx - 330, cx + 331, 14):
                    yy = y0 + 22 * math.sin(xx / 64 + s * 1.7 + t * 0.7)
                    if math.hypot(xx - cx, yy - cy) < R - 14:
                        seg.append((xx, yy))
                    elif len(seg) > 1:
                        p.line(seg, FURC if s % 2 else BLUE if s == 2 else FURC_D, 7); seg = []
                    else:
                        seg = []
                if len(seg) > 1: p.line(seg, FURC if s % 2 else BLUE if s == 2 else FURC_D, 7)
            rot = t * 0.18
            hook_k = prog(t, p71 + 0.1, p71 + 0.6)
            catch = prog(t, p72 + 0.1, p72 + 0.6)
            for j in range(16):
                a = rot + j * math.pi / 8
                ux, uy = math.cos(a), math.sin(a)
                r0, r1 = 62 * sc, 205 * sc
                tip = (cx + r1 * ux, cy + r1 * uy)
                p.line([(cx + r0 * ux, cy + r0 * uy), tip], BURR_D, 10)
                if hook_k > 0:
                    nx, ny = -uy, ux
                    hl = 26 * eback(hook_k)
                    q1 = (tip[0] + nx * hl * 0.8 + ux * 10, tip[1] + ny * hl * 0.8 + uy * 10)
                    q2 = (q1[0] - ux * hl, q1[1] - uy * hl)
                    p.line([tip, q1, q2], YEL if catch <= 0 else BURR_D, 8)
                if catch > 0 and j % 3 == 0:
                    p.circle(tip[0] + ux * 4, tip[1] + uy * 4, 26 * eback(catch), outline=FURC_D if j % 2 else BLUE, width=7)
            p.circle(cx, cy, 70 * sc, fill=BURR)
            p.circle(cx - 18, cy - 20, 18 * sc, fill=shade(BURR, 1.25))
        # microscope icon
        mk = eback(prog(t, a7, a7 + 0.4))
        if mk > 0:
            mx, my = 150, 1010
            with p.flat():
                p.rr([mx - 70 * mk, my + 40 * mk, mx + 70 * mk, my + 70 * mk], 12, fill=STEEL)
                p.line([(mx + 30 * mk, my + 45 * mk), (mx + 40 * mk, my - 60 * mk)], STEEL, 22 * mk)
                p.line([(mx - 20 * mk, my - 10 * mk), (mx + 30 * mk, my - 120 * mk)], STEEL_L, 34 * mk)
                p.rr([mx - 60 * mk, my - 5 * mk, mx + 20 * mk, my + 10 * mk], 4, fill=STEEL)
        pill(p, 540, 1105, "TINY HOOKS", bump(t, p71 + 0.2, p71 + 0.5, p72, p72 + 0.15), bg=YEL, size=46)
        pill(p, 540, 1105, "CAUGHT IN LOOPS", prog(t, p72 + 0.15, p72 + 0.45), bg=WHITE, size=46)

# ---------------- scene 5: cotton, nylon, patent, name ----------------
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

def word_parts(p, x, y, a, b, size, col_a, col_b):
    fa, fb = f2("anton", size), f2("anton", size)
    wa, wb = fa.getlength(a) / S, fb.getlength(b) / S
    x0 = x - (wa + wb) / 2
    p.text((x0, y), a, fa, col_a, anchor="lm")
    p.text((x0 + wa, y), b, fb, col_b, anchor="lm")
    return x0, wa, wb

@V.scene(8, 9)
def years_and_name(p, t, L):
    a8, e8 = L(8); a9, e9 = L(9)
    p80, p81, p82, p83 = P(8, 0), P(8, 1), P(8, 2), P(8, 3)
    p90, p91, p92, p93, p94 = P(9, 0), P(9, 1), P(9, 2), P(9, 3), P(9, 4)
    out = eio(prog(t, a9 - 0.3, a9 + 0.1))
    if out < 1:
        dy = 1000 * out
        # calendar -> patent
        kc = eback(prog(t, a8 - 0.25, a8 + 0.15)) * (1 - prog(t, p83 - 0.1, p83 + 0.1))
        if kc > 0:
            w, h = 250 * kc, 240 * kc
            cx, cy = 540, 560 + dy
            p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 22, fill=WHITE, shadow=True)
            with p.flat():
                p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 64 * kc], 22, fill=RED)
                p.rect([cx - w / 2, cy - h / 2 + 40 * kc, cx + w / 2, cy - h / 2 + 64 * kc], fill=RED)
            m = MONTHS[int(max(0.0, t - a8) * 7) % 12] if t < p81 + 0.6 else MONTHS[int((p81 + 0.6 - a8) * 7) % 12]
            p.text((cx, cy + 30 * kc), m, f2("anton", max(8, int(88 * kc))), INK)
            pill(p, cx + 190, cy - 100, "YEARS", bump(t, p80 + 0.2, p80 + 0.5, p83 - 0.2, p83), bg=YEL, size=40)
        kp = eback(prog(t, p83, p83 + 0.35))
        if kp > 0:
            w, h = 300 * kp, 280 * kp
            cx, cy = 540, 560 + dy
            p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 16, fill=PAPER, shadow=True)
            p.text((cx, cy - h / 2 + 44 * kp), "PATENT", f2("dm", max(8, int(40 * kp))), INK)
            for r in range(4):
                yy = cy - h / 2 + (100 + r * 34) * kp
                p.line([(cx - w / 2 + 34 * kp, yy), (cx + w / 2 - 34 * kp - (60 if r == 3 else 0) * kp, yy)], PAPER_D, 6 * kp)
            ks = prog(t, p83 + 0.5, p83 + 0.75)
            if ks > 0:
                s = lerp(1.9, 1.0, eo(ks))
                sw, sh = 210 * s, 96 * s
                sx, sy = cx + 70, cy + 70 + dy * 0
                p.rr([sx - sw / 2, sy - sh / 2, sx + sw / 2, sy + sh / 2], 14, outline=RED, width=8 * s)
                p.text((sx, sy + 2), "1955", f2("anton", max(8, int(72 * s))), RED)
        # cotton panel
        kl = eback(prog(t, p81 - 0.1, p81 + 0.3))
        if kl > 0:
            cx = 300; cy = 910 + dy + 300 * (1 - kl)
            p.rr([cx - 190, cy - 150, cx + 190, cy + 150], 26, fill=SLATE)
            tape(p, cx - 160, cx + 160, cy + 70, 40, COTTON, COTTON_D)
            wear = prog(t, p81 + 0.4, p82 - 0.1)
            for i in range(4):
                hx = cx - 110 + i * 70
                droop = wear * (40 + 25 * (i % 2))
                nylon(p, hx, cy + 72, 130 - 40 * wear * (i % 2), 20, mix(COTTON, COTTON_D, wear), 10, cut=1.0, tip=0.42, lean=-droop, stub=False)
            for f in range(6):
                u = ((t - p81) * 0.8 + f / 6) % 1.0
                if wear > 0.1:
                    p.circle(cx - 120 + f * 46 + 18 * math.sin(u * 6), cy + 20 - 160 * u, 7 * (1 - u) + 2, fill=COTTON)
            p.text((cx, cy - 110), "COTTON", f2("anton", 50), COTTON)
            cross(p, cx + 120, cy - 100, 34, prog(t, p82 - 0.35, p82 - 0.1), shake_t=t - (p82 - 0.35))
        kr = eback(prog(t, p82 - 0.1, p82 + 0.3))
        if kr > 0:
            cx = 780; cy = 910 + dy + 300 * (1 - kr)
            p.rr([cx - 190, cy - 150, cx + 190, cy + 150], 26, fill=SLATE)
            tape(p, cx - 160, cx + 160, cy + 70, 40, NYL, NYL_D)
            for i in range(4):
                hx = cx - 110 + i * 70
                bn = 1 + 0.1 * math.sin(t * 6 + i) * bump(t, p82 + 0.2, p82 + 0.4, p83, p83 + 0.3)
                nylon(p, hx, cy + 72, 130 * bn, 20, NYL, 10, cut=1.0, tip=0.42, stub=False)
            p.text((cx, cy - 110), "NYLON", f2("anton", 50), WHITE)
            tick(p, cx + 120, cy - 100, 34, prog(t, p82 + 0.5, p82 + 0.8))
    if out > 0:
        k = eback(prog(t, p90, p90 + 0.4))
        merge = eio(prog(t, p94 - 0.15, p94 + 0.4))
        dy = 1000 * (1 - out)
        for side, (cx, word, a_, b_, sub, hl_t) in enumerate([(300, "VELOURS", "VEL", "OURS", "velvet", p91), (780, "CROCHET", "CRO", "CHET", "hook", p93)]):
            ck = k
            if ck <= 0: continue
            cy = 640 + dy
            hl = 1 + 0.06 * bump(t, hl_t, hl_t + 0.15, hl_t + 0.5, hl_t + 0.7)
            w, h = 380 * ck * hl, 330 * ck * hl
            p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 28, fill=SLATE, shadow=True)
            if ck > 0.9:
                if side == 0:
                    with p.flat():
                        p.rr([cx - 90, cy - 130, cx + 90, cy - 40], 16, fill=VELVET)
                        for s in range(4):
                            xx = cx - 70 + s * 40 + 8 * math.sin(t * 2 + s)
                            p.line([(xx, cy - 120), (xx + 24, cy - 50)], VELVET_L, 6)
                else:
                    p.line([(cx - 80, cy - 50), (cx + 60, cy - 120)], STEEL_L, 12)
                    p.arc([cx + 40, cy - 140, cx + 84, cy - 96], 200, 60, STEEL_L, 10)
                    p.circle(cx - 84, cy - 48, 20, outline=VELVET_L if False else ORANGE, width=6)
                show_a = 1 - merge
                if show_a > 0:
                    word_parts(p, cx, cy + 40, a_, b_, 74, SLATE if merge > 0 else (YEL if t > hl_t else WHITE), WHITE)
                kt = prog(t, (p92 if side == 0 else p94), (p92 if side == 0 else p94) + 0.3)
                if kt > 0:
                    pill(p, cx, cy + 125, sub.upper(), kt, bg=WHITE, size=36)
        if merge > 0:
            fa = f2("anton", 74)
            # start positions of the two prefixes inside their cards
            s0 = []
            for cx, a_, b_ in ((300, "VEL", "OURS"), (780, "CRO", "CHET")):
                wa, wb = fa.getlength(a_) / S, fa.getlength(b_) / S
                s0.append(cx - (wa + wb) / 2 + wa / 2)
            size = int(lerp(74, 170, merge))
            fb = f2("anton", size)
            wv, wc = fb.getlength("VEL") / S, fb.getlength("CRO") / S
            x0 = 540 - (wv + wc) / 2
            ty = lerp(680 + dy, 960, merge)
            p.text((lerp(s0[0], x0 + wv / 2, merge), ty), "VEL", fb, YEL)
            p.text((lerp(s0[1], x0 + wv + wc / 2, merge), ty), "CRO", fb, YEL)
            if merge >= 1:
                for ang, rr in [(-30, 230), (200, 240), (15, 250)]:
                    sparkle(p, 540 + math.cos(math.radians(ang)) * rr, 960 + math.sin(math.radians(ang)) * rr * 0.5, 26 * eback(prog(t, p94 + 0.4, p94 + 0.65)))

# ---------------- scene 6: the music video, comments, follow ----------------
def note(p, x, y, sc, col):
    p.ell([x - 18 * sc, y - 13 * sc, x + 18 * sc, y + 13 * sc], fill=col)
    p.line([(x + 15 * sc, y), (x + 15 * sc, y - 70 * sc)], col, 7 * sc)
    p.line([(x + 15 * sc, y - 70 * sc), (x + 42 * sc, y - 50 * sc)], col, 7 * sc)

@V.scene(10, 11)
def music_and_follow(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    p100, p101, p102 = P(10, 0), P(10, 1), P(10, 2)
    gone = eio(prog(t, a11 - 0.2, a11 + 0.15))
    if gone < 1:
        dy = -1100 * gone
        k = eback(prog(t, a10 - 0.3, a10 + 0.1))
        if k > 0:
            w, h = 780 * k, 430 * k
            cx, cy = 540, 640 + dy
            p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 30, fill=SLATE_L, shadow=True)
            with p.flat():
                p.rr([cx - w / 2 + 18, cy - h / 2 + 18, cx + w / 2 - 18, cy + h / 2 - 50], 20, fill=(20, 28, 46))
            play = bump(t, a10, a10 + 0.15, a10 + 0.5, a10 + 0.7)
            if play > 0:
                r = 60 * play
                p.poly([(cx - r * 0.6, cy - 20 - r), (cx - r * 0.6, cy - 20 + r), (cx + r, cy - 20)], WHITE)
            if t > a10 + 0.6 and k > 0.95:
                beat = abs(math.sin((t - a10) * 4.2))
                for i in range(9):
                    bh = 30 + 70 * abs(math.sin(t * 5 + i * 1.3))
                    x = cx - 300 + i * 75
                    p.rr([x - 18, cy + 110 - bh, x + 18, cy + 110], 8, fill=TAPE_L if i % 2 else BLUE)
                for i in range(4):
                    u = ((t - a10) * 0.45 + i / 4) % 1.0
                    note(p, cx + (-330, -270, 270, 320)[i] + 14 * math.sin(u * 7), cy + 60 - 200 * u, 0.8, YEL if i % 2 else WHITE)
                fs = int(64 * (1 + 0.05 * beat))
                p.text((cx, cy - 60), "SAY ‘HOOK AND LOOP’", f2("anton", fs), YEL)
                pr = prog(t, a10 + 0.6, e10)
                p.rr([cx - w / 2 + 40, cy + h / 2 - 32, cx + w / 2 - 40, cy + h / 2 - 22], 5, fill=(40, 50, 70))
                p.rr([cx - w / 2 + 40, cy + h / 2 - 32, cx - w / 2 + 40 + (w - 80) * pr, cy + h / 2 - 22], 5, fill=RED)
            pill(p, cx - 250, cy - h / 2 - 10, "2017 MUSIC VIDEO", prog(t, a10 + 0.5, a10 + 0.8), bg=WHITE, size=34)
        kb = prog(t, p101, p101 + 0.3)
        if kb > 0:
            alt = (math.sin((t - p101) * 5) + 1) / 2
            pill(p, 270, 960 + dy, "VELCRO", kb * (0.9 + 0.1 * alt), bg=YEL, size=52)
            pill(p, 740, 960 + dy, "HOOK & LOOP", kb * (0.9 + 0.1 * (1 - alt)), bg=WHITE, size=52)
            p.text((465, 960 + dy), "OR", f2("anton", 50), MUTED)
        comment_bubble(p, 540, 1085 + dy, prog(t, p102, p102 + 0.3), t, sc0=0.42)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    if fk > 0:
        pill(p, 575, 620, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 620, fk, t, a11 + 0.05)
        p.text((540, 770), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 900), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        for i in range(5):
            u = ((t - a11) * 0.6 + i / 5) % 1.0
            nylon(p, 200 + i * 170, 1080, 90, 18, NYL if i % 2 else FUZZ, 9, cut=1.0 if i % 2 else 0.0, stub=False)

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    out = [(0.05, "pop")]
    for cx in BIG_X:
        out.append((cut_time(cx, 50, SNIP0, SNIP1), "snip"))
    out += [(1.2, "ding"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    a1, _ = L(1)
    p10, p11, p12, p13 = P(1, 0), P(1, 1), P(1, 2), P(1, 3)
    out += [(p10 + 0.1 + i * 0.28, "pop") for i in range(6)]
    out += [(p11 + 0.05, "whoosh"), (p12 - 0.2, "whoosh")]
    for cx in ROW_X:
        out.append((cut_time(cx, 36, p12 + 0.3, p13 - 0.05), "snip"))
    out += [(p13 + 0.05, "pop"), (p13 + 0.4, "ding")]
    # scene 2
    p20, p21, p23 = P(2, 0), P(2, 1), P(2, 3)
    p30, p31 = P(3, 0), P(3, 1)
    out += [(p20 + 0.1, "pop"), (p21 + 0.1, "pop"), (p23 + 0.1, "pop"), (p30 + 0.85, "thud")]
    out += [(p31 + 0.25 + i * 0.06, "pop") for i in range(0, 7, 2)]
    out += [(p31 + 0.5, "pop"), (p31 + 1.3, "ding")]
    # scene 3
    p40, p41, p42 = P(4, 0), P(4, 1), P(4, 2)
    f0, f1 = p40 + 0.35, p42 + 0.4
    out += [(f0 + (f1 - f0) * (x - 14 - 100) / 910, "rip") for x in ROWS]
    out += [(p42 + 0.15, "ding")]
    p50, p51, p52, p53 = P(5, 0), P(5, 1), P(5, 2), P(5, 3)
    out += [(p50 + 0.2, "whoosh"), (p51 + 0.1, "pop"), (p51 + 0.4, "ding"), (p52 + 0.1, "pop"), (p52 + 0.25, "pop"), (p53 + 0.1, "pop")]
    # scene 4
    a6, e6 = L(6); a7, _ = L(7)
    p61, p62 = P(6, 1), P(6, 2)
    stop_t = p62 + 2.4
    for px in PLANTS:
        tp = a6 + (stop_t - a6) * clamp((px - 120 + 260) / 860)
        out += [(tp + 0.4 + j * 0.07, "pop") for j in range(3)]
    out += [(p61 + 0.05, "pop"), (stop_t, "boing"), (a7 - 0.2, "whoosh"), (P(7, 1) + 0.2, "pop"), (P(7, 2) + 0.15, "ding")]
    # scene 5
    a8, _ = L(8); a9, _ = L(9)
    out += [(a8 + 0.1 + i * 0.14, "pop") for i in range(0, 8, 2)]
    out += [(P(8, 1), "whoosh"), (P(8, 2) - 0.3, "thud"), (P(8, 2), "whoosh"), (P(8, 2) + 0.5, "ding"), (P(8, 3) + 0.5, "thud")]
    out += [(P(9, 0), "pop"), (P(9, 1), "pop"), (P(9, 3), "pop"), (P(9, 4) - 0.15, "whoosh"), (P(9, 4) + 0.4, "ding")]
    # scene 6
    a10, _ = L(10); a11, _ = L(11)
    out += [(a10 + 0.1, "pop"), (a10 + 0.6, "boing"), (P(10, 1), "pop"), (P(10, 2), "pop"), (a11 + 0.05, "pop")]
    return out

if __name__ == "__main__":
    V.main()
