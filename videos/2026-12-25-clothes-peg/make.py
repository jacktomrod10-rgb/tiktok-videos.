"""Episode 62 (long): How does a clothes peg grip? Posts 07:00 on 25 Dec 2026.
    python3 -I videos/2026-12-25-clothes-peg/make.py tts | stills ... | render videos/2026-12-25-clothes-peg.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "clothes-peg", episode=62, title="How does a clothes *peg* actually *grip*?", music="pluck",
    lines=[
        "A clothes peg is only two sticks and one wire.",
        "That one coiled wire is the spring, the hinge, and the thing holding the peg together.",
        "Look at the coil in the middle. It sits in a little notch cut into each stick.",
        "So each stick is a lever, and the coil is the pivot it rocks on.",
        "Squeeze the top ends together, and the jaws at the other end swing open.",
        "That forces the wire's arms apart, and the coil stores the energy. It's called a torsion spring.",
        "The wider you open it, the harder it pushes back. Let go, and the jaws snap shut on your sock.",
        "David Smith of Vermont patented a spring peg in eighteen fifty-three. He boasted the wind couldn't blow it off, unlike the common pin.",
        "But his had a separate hinge and spring. In eighteen eighty-seven, Solen Moore, also from Vermont, made one coil do both jobs.",
        "The New York Times Magazine once called Vermont the Silicon Valley of nineteenth-century clothespin technology.",
        "What else do you use pegs for, apart from washing? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "A clothes peg is only *two* *sticks* and *one* *wire*.",
        "That one coiled wire is the *spring*, the *hinge*, and the thing *holding* the peg together.",
        "Look at the *coil* in the middle. It sits in a little *notch* cut into each stick.",
        "So each stick is a *lever*, and the coil is the *pivot* it rocks on.",
        "*Squeeze* the top ends together, and the *jaws* at the other end swing *open*.",
        "That forces the wire's *arms* *apart*, and the coil *stores* the energy. It's called a *torsion* *spring*.",
        "The *wider* you open it, the *harder* it pushes back. Let go, and the jaws *snap* *shut* on your sock.",
        "David *Smith* of Vermont patented a spring peg in *1853*. He boasted the *wind* couldn't blow it off, unlike the *common* *pin*.",
        "But his had a *separate* hinge and spring. In *1887*, Solon *Moore*, also from Vermont, made *one* *coil* do both jobs.",
        "The New York Times Magazine once called Vermont the *Silicon* *Valley* of 19th-century *clothespin* technology.",
        "What *else* do you use pegs for, apart from washing? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

from PIL import ImageChops

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(62)
    if kind == "clack":                     # wooden peg snapping shut
        n = int(0.09 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(6) / 6, "same")
        body = np.sin(2 * np.pi * (1150 * np.exp(-tt * 30) + 420) * tt) * np.exp(-tt / 0.018)
        return 0.75 * (0.8 * hi * np.exp(-tt / 0.006) + 0.6 * body)
    if kind == "click":                     # small metal click
        n = int(0.05 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(3) / 3, "same")
        return 0.5 * hi * np.exp(-tt / 0.004) + 0.25 * np.sin(2 * np.pi * 2600 * tt) * np.exp(-tt / 0.01)
    if kind == "twang":                     # a spring wire flexing
        n = int(0.45 * sr); tt = np.arange(n) / sr
        f = 330 + 40 * np.exp(-tt * 8)
        return 0.32 * np.sin(2 * np.pi * np.cumsum(f) / sr) * (1 + 0.5 * np.sin(2 * np.pi * 23 * tt)) * np.minimum(1, tt / 0.004) * np.exp(-tt / 0.12)
    if kind == "wind":
        n = int(1.4 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        lo = np.convolve(noise, np.ones(30) / 30, "same")
        return 0.9 * lo * np.sin(np.pi * tt / 1.4) ** 2 * (0.7 + 0.3 * np.sin(2 * np.pi * 2.2 * tt))
    if kind == "tick":
        n = int(0.03 * sr); tt = np.arange(n) / sr
        return 0.3 * np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt / 0.004)
    if kind == "creak":                     # wood rocking on the coil
        n = int(0.4 * sr); tt = np.arange(n) / sr
        pulses = np.zeros(n)
        for j in range(0, n, int(sr / 70)):
            pulses[j] = 1.0
        body = np.convolve(pulses, np.sin(2 * np.pi * 900 * np.arange(int(0.004 * sr)) / sr), "same")
        return 0.25 * body * np.sin(np.pi * tt / 0.4)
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

EASE = {"io": eio, "o": eo, "in": lambda x: x * x, "back": eback, "lin": lambda x: x}
def kf(t, keys):
    """Keyframes [(time, value[, ease])]; the ease applies to the segment ending at that key."""
    if t <= keys[0][0]: return keys[0][1]
    for k in range(1, len(keys)):
        t1, v1 = keys[k][0], keys[k][1]
        if t < t1:
            t0, v0 = keys[k - 1][0], keys[k - 1][1]
            e = EASE[keys[k][2] if len(keys[k]) > 2 else "io"]
            return lerp(v0, v1, e(prog(t, t0, t1)))
    return keys[-1][1]

def ring(p, cx, cy, r, k, t, col=YEL, w=8):
    if k <= 0: return
    p.circle(cx, cy, r + 6 * pulse(t, 0.7), outline=col, width=max(1, w * clamp(k)))

def label(p, x, y, s, size=26, col=MUTED, anchor="mm", kind="dm"):
    p.text((x, y), s, f2(kind, size), col, anchor=anchor)

def darrow(p, a, b, col, w=10, head=28, k=1.0):
    """Arrow that grows from a to b with k."""
    if k <= 0: return
    e = eo(clamp(k))
    bb = (lerp(a[0], b[0], e), lerp(a[1], b[1], e))
    p.arrow(a, bb, col, width=w, head=head * min(1.0, e * 1.5) + 1)

def dashed(p, a, b, col, w=4, dash=14, gap=10, k=1.0):
    if k <= 0: return
    L_ = math.dist(a, b) * clamp(k)
    if L_ < 1: return
    ux, uy = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
    d = 0.0
    while d < L_:
        e = min(L_, d + dash)
        p.line([(a[0] + ux * d, a[1] + uy * d), (a[0] + ux * e, a[1] + uy * e)], col, w)
        d += dash + gap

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

def curved_arrow(p, cx, cy, r, a0, a1, col, w=8, k=1.0):
    """Arc arrow from angle a0 to a1 (degrees, screen angles), growing with k."""
    if k <= 0: return
    e = eo(clamp(k))
    a1 = a0 + (a1 - a0) * e
    if abs(a1 - a0) < 2: return
    lo, hi = min(a0, a1), max(a0, a1)
    p.arc([cx - r, cy - r, cx + r, cy + r], lo, hi, col, w)
    ang = math.radians(a1)
    hx, hy = cx + r * math.cos(ang), cy + r * math.sin(ang)
    sg = 1 if a1 > a0 else -1
    tx, ty = -math.sin(ang) * sg, math.cos(ang) * sg
    hd = 10 + w * 1.4
    p.poly([(hx + tx * hd, hy + ty * hd), (hx - math.cos(ang) * hd * 0.6, hy - math.sin(ang) * hd * 0.6),
            (hx + math.cos(ang) * hd * 0.6, hy + math.sin(ang) * hd * 0.6)], col)

# ---------------- palette ----------------
WOOD, WOOD_D, WOOD_L = (232, 190, 128), (166, 120, 66), (250, 222, 176)
GRAIN = (204, 158, 98)
STEEL, STEEL_D, STEEL_L = (190, 200, 216), (104, 114, 132), (240, 244, 250)
NOTCH = (18, 28, 46)
SOCK, SOCK_D, SOCK_S = (236, 84, 96), (176, 50, 64), (250, 236, 220)
LINE_C = (214, 220, 230)
BP, BP_L, BP_G = (20, 58, 108), (60, 110, 170), (36, 82, 140)
PCB, PCB_D, PCB_T = (22, 104, 66), (14, 70, 44), (70, 176, 116)
PAPER, PAPER_D = (246, 238, 216), (196, 180, 144)
SKY = (120, 190, 255)

class RT:
    """Pen wrapper: local (x, y) -> rotate by rot, scale by s, move to (ox, oy) (minus a clip offset dx, dy)."""
    def __init__(self, p, ox, oy, s=1.0, rot=0.0, dx=0, dy=0):
        self.p, self.ox, self.oy, self.s, self.rot = p, ox - dx, oy - dy, s, rot
        self.c, self.sn = math.cos(rot), math.sin(rot)
    def T(self, x, y):
        return (self.ox + (x * self.c - y * self.sn) * self.s, self.oy + (x * self.sn + y * self.c) * self.s)
    def line(self, pts, fill, width): self.p.line([self.T(*q) for q in pts], fill, max(1, width * self.s))
    def poly(self, pts, fill, outline=None): self.p.poly([self.T(*q) for q in pts], fill, outline)
    def circle(self, x, y, r, fill=None, outline=None, width=0):
        X, Y = self.T(x, y); self.p.circle(X, Y, r * self.s, fill=fill, outline=outline, width=width * self.s)
    def text(self, xy, s_, size, fill, kind="dm"):
        X, Y = self.T(*xy); self.p.text((X, Y), s_, f2(kind, max(6, int(size * self.s))), fill)

def xf(pts, th=0.0, off=(0, 0, 0.0), c=(0, 0)):
    """Rotate pts by th about the pivot (0, 0), then by off[2] about c, then move by off[0], off[1]."""
    dx, dy, da = off
    ct, st, ca, sa = math.cos(th), math.sin(th), math.cos(da), math.sin(da)
    out = []
    for x, y in pts:
        x, y = x * ct - y * st, x * st + y * ct
        x, y = x - c[0], y - c[1]
        x, y = x * ca - y * sa + c[0], x * sa + y * ca + c[1]
        out.append((x + dx, y + dy))
    return out

def arc_pts(cx, cy, r, a0, a1, n=12):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]

# ---------------- the peg (local frame: pivot at 0,0; jaws to the left, handles to the right) ----------------
JAW, HAND = 300, 330
def _upper_leg():
    pts = [(-JAW, -24), (-262, -40), (-214, -54), (-176, -60), (-157, -61), (-152, -52), (-146, -52), (-141, -61),
           (-100, -62), (300, -62), (322, -60), (HAND, -52), (HAND, -44), (300, -40), (60, -12), (24, -8)]
    pts += arc_pts(0, -8, 24, 0, -math.pi, 12)[1:-1]
    pts += [(-24, -8), (-60, -5), (-190, -2), (-198, 0)]
    pts += arc_pts(-236, 0, 14, 0, -math.pi, 10)[1:]
    pts += [(-JAW, 0)]
    return pts
UPPER = _upper_leg()
LOWER = [(x, -y) for x, y in UPPER]
NOTCH_UP = arc_pts(0, -8, 24, 0, -math.pi, 12)
NOTCH_LO = [(x, -y) for x, y in NOTCH_UP]
ARM_UP = [(-6, -16), (-72, -64), (-149, -64), (-149, -54)]
ARM_LO = [(x, -y) for x, y in ARM_UP]
C_UP, C_LO = (20, -36), (20, 36)          # leg centres (for spinning parts)

def draw_leg(tr, pts, th, off, c, glow=0.0, notch=0.0, wood=None, mirror=1, outline_w=3):
    wc, wd, wl = wood or (WOOD, WOOD_D, WOOD_L)
    P = xf(pts, th, off, c)
    tr.poly(P, wc)
    for gy, x0, x1 in ((-26, -130, 300), (-44, -90, 280), (-15, 70, 250)):
        tr.line(xf([(x0, gy * mirror), (x1, gy * mirror)], th, off, c), mix(wc, wd, 0.35), 2)
    tr.line(xf([(-170, -57 * mirror), (316, -57 * mirror)], th, off, c), wl, 3)
    tr.line(P + [P[0]], mix(wd, YEL, glow), outline_w + 6 * glow)
    if notch > 0:
        nb = NOTCH_UP if mirror > 0 else NOTCH_LO
        tr.line(xf(nb, th, off, c), YEL, 3 + 6 * notch)

def draw_wire(tr, th_up, th_lo, off=(0, 0, 0.0), glow=0.0, arm_glow=0.0, arm_col=None, coil_glow=0.0, coil=True, arms=True, t=0.0):
    col = mix(STEEL, YEL, glow)
    acol = mix(col, arm_col or ORANGE, arm_glow)
    if arms:
        for arm, th in ((ARM_UP, th_up), (ARM_LO, th_lo)):
            P = xf(arm, th, off)
            tr.line(P, mix(STEEL_D, acol, 0.4), 9)
            tr.line(P, acol, 6)
            tr.line(P[1:3], STEEL_L if arm_glow < 0.5 else (255, 230, 200), 2)
    if coil:
        cx, cy = xf([(0, 0)], 0, off)[0]
        cc = mix(col, ORANGE, coil_glow)
        tr.circle(cx, cy, 19, fill=mix(STEEL_D, cc, 0.3))
        tr.circle(cx, cy, 17, outline=cc, width=7)
        tr.circle(cx, cy, 8, fill=NOTCH)
        a = off[2] + t * 0.0
        for j in (-1, 1):
            tr.line([(cx - 13 * math.cos(a + j * 0.5), cy - 13 * math.sin(a + j * 0.5)),
                     (cx + 13 * math.cos(a + j * 0.5), cy + 13 * math.sin(a + j * 0.5))], mix(STEEL_D, cc, 0.5), 2)
        tr.circle(cx - 6, cy - 9, 3.5, fill=STEEL_L)
        if coil_glow > 0:
            tr.circle(cx, cy, 26 + 4 * coil_glow, outline=mix(ORANGE, YEL, 0.5), width=3 * coil_glow)

def draw_peg(tr, th=0.0, up=(0, 0, 0.0), lo=(0, 0, 0.0), wire=(0, 0, 0.0), glow_up=0.0, glow_lo=0.0, notch=0.0,
             wire_glow=0.0, arm_glow=0.0, coil_glow=0.0, wire_on=True, wood=None, t=0.0, th_lo=None):
    th_lo = -th if th_lo is None else th_lo
    draw_leg(tr, LOWER, th_lo, lo, C_LO, glow_lo, notch, wood, mirror=-1)
    draw_leg(tr, UPPER, th, up, C_UP, glow_up, notch, wood, mirror=1)
    if wire_on:
        attached = abs(up[0]) + abs(wire[0]) + abs(wire[1]) < 1 and abs(up[1]) < 30
        draw_wire(tr, th if attached else 0.0, th_lo if attached else 0.0, wire, glow=wire_glow, arm_glow=arm_glow, coil_glow=coil_glow, t=t)

def jaw_tip(th, upper=True):
    """Local position of a jaw's tip at opening th."""
    return xf([(-JAW + 6, -4 if upper else 4)], th if upper else -th)[0]

def sock(p, x, y, s=1.0, sway=0.0, col=None, k=1.0):
    """Sock hanging from (x, y), top centre."""
    if k <= 0.01: return
    c1, c2, c3 = col or (SOCK, SOCK_D, SOCK_S)
    tr = RT(p, x, y, s * eback(clamp(k)), sway)
    body = [(-50, 0), (50, 0), (50, 186), (140, 226), (156, 252), (146, 280), (108, 292), (-6, 292), (-38, 276), (-50, 238)]
    tr.poly(body, c1)
    for y0 in (24, 58):
        tr.poly([(-50, y0), (50, y0), (50, y0 + 16), (-50, y0 + 16)], c3)
    tr.poly([(110, 238), (140, 226), (156, 252), (146, 280), (108, 292), (96, 270)], c2)
    tr.poly([(-50, 238), (-38, 276), (-6, 292), (6, 262)], c2)
    tr.line(body + [body[0]], c2, 3)

def clothesline(p, x0, x1, y, sag=18, col=LINE_C, w=5, wob=0.0):
    pts = [(lerp(x0, x1, i / 20), y + sag * math.sin(math.pi * i / 20) + wob * math.sin(math.pi * i / 20 * 2)) for i in range(21)]
    p.line(pts, mix(col, INK, 0.45), w + 3)
    p.line(pts, col, w)

def line_y(x, x0, x1, y, sag=18):
    return y + sag * math.sin(math.pi * clamp((x - x0) / (x1 - x0)))

# ---------------- asks (comment + follow), top slot ----------------
TOP = 362
ASK = (4.5, 8.5)
FOLLOW = (9.0, 12.9)
QTEXT = "WHAT ELSE DO YOU USE PEGS FOR?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.34)
        pill(p, 580, TOP, QTEXT, kq, bg=WHITE, size=32)
    kf_ = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf_ > 0:
        pill(p, 580, TOP, "FOLLOW FOR ONE EVERYDAY THING A DAY", kf_, bg=WHITE, size=30)
        plus_button(p, 112, TOP, kf_, t, FOLLOW[0])

# ---------------- scene 0: the peg flies apart into 2 sticks + 1 wire, then clicks back onto the sock ----------------
H0 = (540, 700, 0.92)              # pivot on screen, scale (peg hangs jaws-down)
LX0, LX1 = 70, 1010                # clothesline ends
def hook_state(t):
    """Explode / reassemble offsets (in the peg's local frame) for the hook."""
    ex = kf(t, [(0.0, 0.0), (0.22, 0.0), (0.62, 1.0, "o"), (2.9, 1.0), (3.28, 0.0, "in")])
    drift = 6 * math.sin(t * 3.1) * (1 if 0.62 < t < 2.9 else 0) * clamp(ex)
    # local +y points to screen-left after the -90 degree turn, so legs separate along local y
    up = (40 * ex, -250 * ex + drift, -0.38 * ex)
    lo = (40 * ex, 250 * ex - drift, 0.38 * ex)
    wire = (-90 * ex + 8 * math.sin(t * 4) * ex, 0, 2.2 * ex * math.sin(min(t, 2.9) * 2.0))
    return ex, up, lo, wire

@V.scene(0, 1)
def hook(p, t, L):
    ox, oy, s = H0
    pop = eback(prog(t, 0.0, 0.22))
    ex, up, lo, wire = hook_state(t)
    # line 1 actions
    t_sp, t_hg, t_hd = WT(1, 6), WT(1, 8), WT(1, 12)
    th = 0.0
    th += math.radians(7) * bump(t, t_sp - 0.05, t_sp + 0.12, t_sp + 0.35, t_sp + 0.45)                  # spring: open + snap
    th += math.radians(5.5) * max(0.0, math.sin((t - t_hg) * math.pi / 0.42)) * bump(t, t_hg, t_hg + 0.05, t_hg + 0.8, t_hg + 0.85)  # hinge: rocks
    pull = 14 * math.sin((t - t_hd) * 26) * bump(t, t_hd, t_hd + 0.1, t_hd + 0.6, t_hd + 0.75)        # holding: tug, stays
    up = (up[0], up[1] - abs(pull), up[2])
    lo = (lo[0], lo[1] + abs(pull), lo[2])
    # sock + line behind
    gy = oy + 236 * s
    sw = 0.05 * math.sin(t * 2.3) + 0.12 * bump(t, 0.3, 0.5, 2.6, 3.2) * math.sin(t * 6)
    clothesline(p, LX0, LX1, gy - 18, sag=18)
    sq = bump(t, t_sp + 0.3, t_sp + 0.36, t_sp + 0.5, t_sp + 0.7)
    sock(p, ox + 8, gy - 6, 0.8, sway=sw, k=pop)
    tr = RT(p, ox, oy + (1 - pop) * 40, s * (0.85 + 0.15 * pop), -math.pi / 2)
    wg = prog(t, WT(1, 2) - 0.1, WT(1, 2) + 0.2) * (1 - prog(t, 8.7, 9.0))
    ws = bump(t, WT(0, 8) - 0.1, WT(0, 8) + 0.15, 2.95, 3.25)
    draw_peg(tr, th=th, up=up, lo=lo, wire=wire, wire_glow=max(wg, ws), glow_up=bump(t, WT(0, 5) - 0.1, WT(0, 5) + 0.15, 2.95, 3.25),
             glow_lo=bump(t, WT(0, 5) - 0.1, WT(0, 5) + 0.15, 2.95, 3.25), t=t)
    # hook labels: STICK / STICK / WIRE
    if ex > 0.5:
        a = tr.T(20 + up[0], -36 + up[1]); b = tr.T(20 + lo[0], 36 + lo[1]); w = tr.T(wire[0], wire[1])
        ks = bump(t, WT(0, 5) - 0.1, WT(0, 5) + 0.15, 2.85, 3.05)
        pill(p, a[0], a[1] + 40, "STICK", ks, bg=YEL, size=40)
        pill(p, b[0], b[1] + 40, "STICK", ks, bg=YEL, size=40)
        kw = bump(t, WT(0, 8) - 0.1, WT(0, 8) + 0.15, 2.85, 3.05)
        pill(p, w[0], w[1] - 80, "WIRE", kw, bg=WHITE, size=40)
        kn = bump(t, WT(0, 5) - 0.15, WT(0, 5), 2.85, 3.05)
        if kn > 0:
            for q, n in ((a, "1"), (b, "2")):
                p.circle(q[0], q[1] - 170, 34 * eback(kn), fill=INK)
                p.text((q[0], q[1] - 170), n, f2("anton", int(44 * eback(kn)) + 1), YEL)
    kc = bump(t, 3.22, 3.32, 3.75, 3.95)
    pill(p, 760, 820, "CLICK!", kc, bg=YEL, size=46)
    # line 1 labels, on the right
    RX, RY = 800, 640
    kspr = bump(t, t_sp - 0.1, t_sp + 0.15, t_hg - 0.1, t_hg + 0.05)
    pill(p, RX, RY, "SPRING", kspr, bg=YEL, size=46)
    jt = tr.T(*jaw_tip(0.0))
    ring(p, jt[0], jt[1] - 30, 54, kspr, t, w=6)
    khg = bump(t, t_hg - 0.1, t_hg + 0.15, t_hd - 0.1, t_hd + 0.05)
    pill(p, RX, RY, "HINGE", khg, bg=YEL, size=46)
    pv = tr.T(0, 0)
    if khg > 0:
        ring(p, pv[0], pv[1], 34, khg, t, w=6)
        curved_arrow(p, pv[0], pv[1], 92, 200, 250, WHITE, w=7, k=khg)
        curved_arrow(p, pv[0], pv[1], 92, -20, -70, WHITE, w=7, k=khg)
    khd = prog(t, t_hd - 0.1, t_hd + 0.15) * (1 - prog(t, 8.7, 8.95))
    if khd > 0:
        pill(p, RX, RY - 10, "HOLDS IT", khd, bg=GREEN, size=44)
        pill(p, RX, RY + 64, "TOGETHER", khd, bg=GREEN, size=44)
        tug = bump(t, t_hd - 0.05, t_hd + 0.1, t_hd + 0.65, t_hd + 0.8)
        for sg in (-1, 1):
            q = (pv[0] + sg * 70, pv[1] - 120)
            darrow(p, q, (q[0] + sg * 70, q[1]), WHITE, w=10, head=26, k=tug)
        tick(p, pv[0], pv[1] - 200, 30, prog(t, t_hd + 0.6, t_hd + 0.85))
    early_asks(p, t)

# ---------------- scene 1: blueprint: the coil sits in a notch in each stick; each stick is a lever on the coil ----------------
BPX0, BPY0, BPX1, BPY1 = 72, 430, 1008, 1130
B1 = (520, 790, 1.22)

def blueprint(p, k, t):
    if k <= 0.01: return
    sc = eback(k)
    cx, cy = (BPX0 + BPX1) / 2, (BPY0 + BPY1) / 2
    w, h = (BPX1 - BPX0) * sc, (BPY1 - BPY0) * sc
    x0, y0 = cx - w / 2, cy - h / 2
    p.rr([x0, y0, x0 + w, y0 + h], 26, fill=BP, shadow=True)
    with p.flat():
        for gx in range(int(x0) + 30, int(x0 + w), 48):
            p.line([(gx, y0 + 8), (gx, y0 + h - 8)], BP_G, 1)
        for gy in range(int(y0) + 30, int(y0 + h), 48):
            p.line([(x0 + 8, gy), (x0 + w - 8, gy)], BP_G, 1)
    p.rr([x0, y0, x0 + w, y0 + h], 26, outline=BP_L, width=4)
    if k > 0.9:
        label(p, x0 + 40, y0 + 40, "PEG  ·  SIDE VIEW", 24, (170, 200, 235), anchor="lm")
        label(p, x0 + w - 40, y0 + 40, "3 PARTS", 24, (170, 200, 235), anchor="rm")

@V.scene(2, 3)
def plan(p, t, L):
    a2 = L(2)[0]
    s0 = a2 - 0.3
    kb = prog(t, s0, s0 + 0.4)
    blueprint(p, kb, t)
    early_asks(p, t)
    if kb < 0.6: return
    ox, oy, s = B1
    # parts apart, then assembled on "each stick"
    t_as = WT(2, 15) - 0.15
    ex = kf(t, [(0, 1.0), (t_as, 1.0), (t_as + 0.45, 0.0, "in")])
    bob = 5 * math.sin(t * 2.2) * ex
    up, lo, wire = (0, -130 * ex + bob, 0.0), (0, 130 * ex - bob, 0.0), (0, 0, 0.0)
    # lever: rocking after "rocks on"
    t_l, t_pv, t_rk = WT(3, 5), WT(3, 11), WT(3, 13)
    th = math.radians(6) * (0.5 - 0.5 * math.cos((t - t_l) * math.pi / 0.55)) * bump(t, t_l - 0.1, t_l + 0.05, t_l + 1.05, t_l + 1.15)
    th += math.radians(6.5) * (0.5 - 0.5 * math.cos((t - t_rk + 0.2) * math.pi / 0.5)) * prog(t, t_rk - 0.2, t_rk) * (1 - prog(t, 18.0, 18.2))
    kc = bump(t, WT(2, 3) - 0.1, WT(2, 3) + 0.15, WT(2, 7), WT(2, 7) + 0.3)
    kn = bump(t, WT(2, 12) - 0.1, WT(2, 12) + 0.15, WT(2, 16), WT(2, 16) + 0.4)
    kl = bump(t, t_l - 0.1, t_l + 0.15, WT(3, 8) - 0.1, WT(3, 8) + 0.1)
    tr = RT(p, ox, oy, s)
    # dashed assembly guides
    if ex > 0.05:
        for sg in (-1, 1):
            a = tr.T(0, sg * 125 * ex + sg * -20)
            dashed(p, tr.T(0, 0), (a[0], a[1]), (170, 200, 235), w=3, k=1.0)
    draw_peg(tr, th=th, up=up, lo=lo, wire=wire, notch=kn, coil_glow=0.0, wire_glow=kc, glow_up=kl, t=t)
    pv = tr.T(0, 0)
    ring(p, pv[0], pv[1], 40, kc, t, w=6)
    pill(p, pv[0], BPY0 + 110, "COIL", kc, bg=YEL, size=44)
    km = bump(t, WT(2, 6) - 0.1, WT(2, 6) + 0.15, WT(2, 7), WT(2, 7) + 0.3)
    if km > 0:
        dashed(p, (pv[0], BPY0 + 150), (pv[0], BPY1 - 60), YEL, w=4, k=km)
        pill(p, 820, BPY0 + 110, "MIDDLE", km, bg=WHITE, size=38)
    if kn > 0:
        qa, qb = tr.T(0, up[1] - 22), tr.T(0, lo[1] + 22)
        ring(p, qa[0], qa[1], 40, kn, t, w=6)
        ring(p, qb[0], qb[1], 40, kn, t, w=6)
        pill(p, 820, qa[1] - 6, "NOTCH", kn, bg=YEL, size=40)
        pill(p, 820, qb[1] + 6, "NOTCH", kn, bg=YEL, size=40)
        dashed(p, (720, qa[1] - 6), (qa[0] + 46, qa[1]), YEL, w=3, k=kn)
        dashed(p, (720, qb[1] + 6), (qb[0] + 46, qb[1]), YEL, w=3, k=kn)
    kcl = bump(t, t_as + 0.4, t_as + 0.5, t_as + 0.9, t_as + 1.1)
    pill(p, 820, 600, "CLICK", kcl, bg=WHITE, size=40)
    # lever + pivot
    if kl > 0:
        pill(p, 300, BPY0 + 110, "LEVER", kl, bg=YEL, size=46)
        dashed(p, (300, BPY0 + 150), tr.T(-150, -70), YEL, w=3, k=kl)
    kp = prog(t, t_pv - 0.15, t_pv + 0.15) * (1 - prog(t, 18.0, 18.25))
    if kp > 0:
        sc = eback(kp)
        bx, by = pv[0], tr.T(0, 92)[1] + 8
        p.poly([(bx, by - 2), (bx - 44 * sc, by + 66 * sc), (bx + 44 * sc, by + 66 * sc)], YEL)
        pill(p, bx, by + 112 * sc, "PIVOT", kp, bg=YEL, size=44)
        ring(p, pv[0], pv[1], 36, kp, t, w=6)
    kr = prog(t, t_rk - 0.15, t_rk + 0.15) * (1 - prog(t, 18.0, 18.25))
    if kr > 0:
        jt, hd = tr.T(-250, -110), tr.T(270, -110)
        darrow(p, (jt[0], jt[1] + 10), (jt[0], jt[1] - 50), WHITE, w=10, head=24, k=kr)
        darrow(p, (hd[0], hd[1] - 10), (hd[0], hd[1] + 40), WHITE, w=10, head=24, k=kr)
        pill(p, jt[0] + 10, jt[1] - 90, "UP", kr, bg=WHITE, size=34)
        pill(p, hd[0], hd[1] - 60, "DOWN", kr, bg=WHITE, size=34)

# ---------------- scene 2: squeeze test with a stored-energy meter ----------------
B2 = (550, 735, 1.3)
MX0, MX1, MY = 420, 960, 1088
def squeeze_th(t):
    a4 = V.L(4)[0]
    t_go = WT(6, 10) + 0.12
    keys = [(0, 0.0), (WT(4, 0) + 0.15, 0.0), (WT(4, 4) + 0.35, 5.6), (WT(6, 0) - 0.4, 5.6), (WT(6, 0) - 0.05, 3.0),
            (WT(6, 1) + 0.1, 3.0), (WT(6, 3) + 0.25, 7.2), (t_go, 7.2), (t_go + 0.1, 1.2, "in"), (t_go + 0.2, 1.6, "o"), (t_go + 0.3, 1.2)]
    return math.radians(kf(t, keys))

@V.scene(4, 6)
def squeeze(p, t, L):
    a4 = L(4)[0]
    s0 = a4 - 0.3
    kin = eback(prog(t, s0, s0 + 0.4))
    ox, oy, s = B2
    th = squeeze_th(t)
    deg = math.degrees(th)
    t_go = WT(6, 10) + 0.12
    tr = RT(p, ox, oy + (1 - kin) * 50, s * (0.85 + 0.15 * kin))
    # the sock, hanging from the jaws
    jt = tr.T(-232, 0)
    loose = clamp((deg - 1.6) / 4)
    sock(p, jt[0] + 2, jt[1] + 30 * loose, 0.85, sway=0.05 * math.sin(t * 2) + 0.08 * loose * math.sin(t * 5), k=kin)
    ag = prog(t, WT(5, 3) - 0.1, WT(5, 3) + 0.2) * (1 - prog(t, t_go, t_go + 0.4))
    cg = prog(t, WT(5, 8) - 0.1, WT(5, 8) + 0.2) * (1 - prog(t, t_go, t_go + 0.4))
    draw_peg(tr, th=th, arm_glow=ag, coil_glow=cg * clamp(deg / 5.6), t=t)
    # squeeze arrows on the handle ends
    hu, hl = tr.T(*xf([(300, -62)], th)[0]), tr.T(*xf([(300, 62)], -th)[0])
    ksq = prog(t, WT(4, 0) - 0.1, WT(4, 0) + 0.15) * (1 - prog(t, t_go - 0.05, t_go + 0.1))
    if ksq > 0:
        push = 6 * math.sin(t * 9) * (1 if WT(6, 1) < t < WT(6, 4) else 0)
        darrow(p, (hu[0], hu[1] - 110 - push), (hu[0], hu[1] - 14), WHITE, w=16, head=34, k=ksq)
        darrow(p, (hl[0], hl[1] + 110 + push), (hl[0], hl[1] + 14), WHITE, w=16, head=34, k=ksq)
    pill(p, 700, 470, "SQUEEZE", bump(t, WT(4, 0) - 0.1, WT(4, 0) + 0.15, WT(4, 7) - 0.1, WT(4, 7) + 0.1), bg=WHITE, size=46)
    # jaws open
    ju, jl = tr.T(*jaw_tip(th, True)), tr.T(*jaw_tip(th, False))
    kj = bump(t, WT(4, 7) - 0.1, WT(4, 7) + 0.15, WT(5, 0) - 0.1, WT(5, 0) + 0.1)
    pill(p, 700, 470, "JAWS OPEN", kj, bg=YEL, size=46)
    if kj > 0:
        darrow(p, (ju[0] + 6, ju[1] - 18), (ju[0] + 6, ju[1] - 70), YEL, w=10, head=24, k=prog(t, WT(4, 13) - 0.2, WT(4, 13) + 0.1))
        darrow(p, (jl[0] + 6, jl[1] + 18), (jl[0] + 6, jl[1] + 70), YEL, w=10, head=24, k=prog(t, WT(4, 13) - 0.2, WT(4, 13) + 0.1))
    # arms apart
    ka = bump(t, WT(5, 3) - 0.1, WT(5, 3) + 0.15, WT(5, 8) - 0.1, WT(5, 8) + 0.1)
    pill(p, 700, 470, "ARMS APART", ka, bg=ORANGE, size=46)
    if ka > 0:
        au, al = tr.T(*xf([(-110, -64)], th)[0]), tr.T(*xf([(-110, 64)], -th)[0])
        darrow(p, (au[0], au[1] - 14), (au[0], au[1] - 56), ORANGE, w=9, head=22, k=ka)
        darrow(p, (al[0], al[1] + 14), (al[0], al[1] + 56), ORANGE, w=9, head=22, k=ka)
    # stores energy: meter
    km = prog(t, WT(5, 8) - 0.2, WT(5, 8) + 0.2) * (1 - prog(t, t_go + 0.5, t_go + 0.8))
    if km > 0:
        sc = eback(km)
        fill = clamp((deg - 1.2) / 6.0) if t < t_go + 0.05 else clamp(1 - prog(t, t_go, t_go + 0.25)) * 0.9 + 0.0
        if t >= t_go + 0.25: fill = 0.0
        label(p, MX0, MY - 52, "STORED ENERGY", int(26 * sc) + 1, WHITE, anchor="lm")
        p.rr([MX0, MY - 22 * sc, MX1, MY + 22 * sc], 22 * sc, fill=(30, 44, 66), outline=(70, 90, 120), width=3)
        if fill > 0.01:
            col = mix(ORANGE, RED, prog(fill, 0.75, 1.0))
            p.rr([MX0 + 6, MY - 16 * sc, MX0 + 6 + (MX1 - MX0 - 12) * fill, MY + 16 * sc], 16 * sc, fill=col)
            for j in range(3):
                u = (t * 0.9 + j / 3) % 1
                sx = MX0 + 20 + u * max(1, (MX1 - MX0 - 40) * fill)
                sparkle(p, sx, MY - 4, 10 * (0.5 + 0.5 * math.sin(u * math.pi)), fill=WHITE)
    kst = bump(t, WT(5, 8) - 0.1, WT(5, 8) + 0.15, WT(5, 12) - 0.1, WT(5, 12) + 0.1)
    pill(p, 700, 470, "STORES ENERGY", kst, bg=ORANGE, size=44)
    pv = tr.T(0, 0)
    ring(p, pv[0], pv[1], 40, kst, t, col=ORANGE, w=6)
    kto = bump(t, WT(5, 15) - 0.15, WT(5, 15) + 0.15, WT(6, 0) - 0.15, WT(6, 0) + 0.05)
    if kto > 0:
        sc = eback(kto)
        p.text((560, 470), "TORSION SPRING", f2("anton", int(96 * sc) + 1), YEL)
        ring(p, pv[0], pv[1], 44, kto, t, w=7)
    # wider = harder: push-back arrows on the jaws, sized by the opening
    kw = bump(t, WT(6, 1) - 0.1, WT(6, 1) + 0.15, t_go - 0.05, t_go + 0.05)
    pill(p, 430, 470, "WIDER", kw, bg=WHITE, size=44)
    kh = bump(t, WT(6, 6) - 0.1, WT(6, 6) + 0.15, t_go - 0.05, t_go + 0.05)
    pill(p, 730, 470, "HARDER", kh, bg=RED, fg=WHITE, size=44)
    if kw > 0:
        mag = 30 + 70 * clamp((deg - 2.5) / 4.7)
        jx = ju[0] - 26
        darrow(p, (jx, ju[1] - 30 - mag), (jx, ju[1] - 22), RED, w=8 + 6 * clamp((deg - 2.5) / 4.7), head=24, k=kh)
        darrow(p, (jx, jl[1] + 30 + mag), (jx, jl[1] + 22), RED, w=8 + 6 * clamp((deg - 2.5) / 4.7), head=24, k=kh)
    # let go: snap shut
    klg = bump(t, WT(6, 10) - 0.1, WT(6, 10) + 0.15, WT(6, 14) - 0.1, WT(6, 14) + 0.1)
    pill(p, 700, 470, "LET GO", klg, bg=WHITE, size=46)
    ksn = prog(t, WT(6, 14) - 0.1, WT(6, 14) + 0.15)
    if ksn > 0:
        pill(p, 700, 470, "SNAP SHUT!", ksn, bg=YEL, size=50)
    kg = prog(t, WT(6, 19) - 0.15, WT(6, 19) + 0.15)
    if kg > 0:
        pill(p, jt[0] + 150, jt[1] + 370, "GRIPPED", kg, bg=GREEN, size=40)
        tick(p, jt[0] + 10, jt[1] + 370, 26, kg)

# ---------------- scene 3: 1853: Smith's patent; the wind can't blow it off, unlike the common pin ----------------
def common_pin(tr, col=None):
    wc, wd, wl = col or (WOOD, WOOD_D, WOOD_L)
    tr.circle(0, -150, 26, fill=wc, outline=wd, width=3)
    tr.poly([(-14, -132), (14, -132), (22, -110), (-22, -110)], wc)
    body_l = [(-22, -110), (-4, -110), (-4, 60), (-10, 76), (-20, 60)]
    body_r = [(4, -110), (22, -110), (20, 60), (10, 76), (4, 60)]
    tr.poly([(-22, -112), (22, -112), (22, -40), (-22, -40)], wc)
    tr.poly(body_l, wc); tr.poly(body_r, wc)
    tr.line([(-22, -112), (-22, 60)], wd, 3); tr.line([(22, -112), (20, 60)], wd, 3)
    tr.line([(-4, -40), (-4, 60)], wd, 3); tr.line([(4, -40), (4, 60)], wd, 3)
    tr.line([(-10, -100), (-10, -50)], wl, 3)

def patent_card(p, cx, cy, k, t):
    if k <= 0.02: return
    sc = eback(k)
    w, h = 430 * sc, 250 * sc
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 16 * sc, fill=PAPER, shadow=True)
    p.rr([cx - w / 2 + 12 * sc, cy - h / 2 + 12 * sc, cx + w / 2 - 12 * sc, cy + h / 2 - 12 * sc], 10 * sc, outline=PAPER_D, width=3)
    p.text((cx, cy - h / 2 + 46 * sc), "PATENT", f2("anton", int(40 * sc) + 1), (120, 92, 50))
    p.text((cx, cy + h / 2 - 44 * sc), "SPRING-CLAMP FOR CLOTHES-LINES", f2("dm", int(19 * sc) + 1), (120, 92, 50))
    # a wax seal
    p.circle(cx + w / 2 - 50 * sc, cy + h / 2 - 90 * sc, 30 * sc, fill=RED)
    p.circle(cx + w / 2 - 50 * sc, cy + h / 2 - 90 * sc, 18 * sc, outline=(200, 60, 66), width=3)

@V.scene(7)
def smith(p, t, L):
    a7, e7 = L(7)
    s0 = a7 - 0.3
    kc = prog(t, s0, s0 + 0.4)
    PX, PY = 300, 540
    patent_card(p, PX, PY, kc, t)
    if kc > 0.6 and t >= WT(7, 9) - 0.8:
        big_number(p, t, WT(7, 9) - 0.8, 1853, cx=PX, cy=PY + 10, size=110, start=1800, dur=0.8, fill=INK)
    elif kc > 0.6:
        label(p, PX, PY + 10, "D. SMITH", 44, INK, kind="anton")
    pill(p, 770, 455, "DAVID SMITH", bump(t, WT(7, 0) - 0.1, WT(7, 0) + 0.15, 60, 61), bg=WHITE, size=42)
    pill(p, 770, 535, "VERMONT", prog(t, WT(7, 3) - 0.1, WT(7, 3) + 0.15), bg=YEL, size=42)
    pill(p, 770, 612, "SPRING PEG", prog(t, WT(7, 6) - 0.1, WT(7, 6) + 0.15), bg=WHITE, size=38)
    # the windy line
    kl = prog(t, s0 + 0.2, s0 + 0.6)
    if kl <= 0: return
    LY0 = 868
    gust = bump(t, WT(7, 13) - 0.2, WT(7, 13) + 0.2, WT(7, 21) + 0.2, WT(7, 21) + 0.6)
    wob = 6 * math.sin(t * 9) * gust
    clothesline(p, 70, 1010, LY0, sag=16, wob=wob)
    # left: common pin (blows away); right: spring peg (holds)
    XL, XR = 780, 290
    t_off = WT(7, 15)
    fly = prog(t, t_off, t_off + 0.75)
    yl = line_y(XL, 70, 1010, LY0, 16)
    yr = line_y(XR, 70, 1010, LY0, 16)
    sw = 0.06 * math.sin(t * 2.4) + 0.3 * gust * (0.6 + 0.4 * math.sin(t * 8))
    # sock on the common pin
    fx, fy = XL + 900 * fly ** 1.3, yl - 30 - 300 * eo(fly)
    if fly < 1:
        sock(p, fx, fy + 30, 0.62, sway=sw + 2.5 * fly, k=kl, col=(SKY, (60, 120, 200), WHITE))
        common_pin(RT(p, fx, fy, 0.62 * eback(kl), 4.0 * fly))
    sock(p, XR, yr + 4, 0.62, sway=0.5 * sw, k=kl)
    hold = 0.06 * math.sin(t * 11) * gust
    tr = RT(p, XR, yr - 236 * 0.3 + 2, 0.3 * eback(kl), -math.pi / 2 + hold)
    draw_peg(tr, th=0.0, t=t)
    # wind streaks
    if gust > 0:
        for j in range(9):
            u = (t * 1.3 + j / 9) % 1
            y = 720 + (j * 53) % 380
            x = 60 + u * 940
            p.line([(x, y), (x + 120 * gust, y + 6)], (210, 225, 245), 4)
    kw = bump(t, WT(7, 13) - 0.1, WT(7, 13) + 0.15, 60, 61)
    pill(p, 545, 1100, "WIND", kw, bg=WHITE, size=38)
    kb = prog(t, t_off + 0.2, t_off + 0.45)
    if kb > 0:
        pill(p, 840, 1100, "BLOWN OFF", kb, bg=RED, fg=WHITE, size=38)
    kh = prog(t, t_off + 0.4, t_off + 0.65)
    if kh > 0:
        pill(p, 270, 1100, "HOLDS", kh, bg=GREEN, size=40)
        tick(p, 150, 1100, 26, kh)
    kcp = prog(t, WT(7, 20) - 0.1, WT(7, 20) + 0.15)
    if kcp > 0:
        pill(p, 760, 790, "COMMON PIN", kcp, bg=WHITE, size=36)
        cross(p, 940, 790, 30, kcp, shake_t=t - WT(7, 20))

# ---------------- scene 4: Smith's had a separate hinge + spring; Moore (1887) made one coil do both ----------------
B4 = (540, 800, 1.1)
def zigzag(tr, x, y0, y1, k=1.0, col=STEEL, w=6):
    n = 7
    pts = [(x + (14 if i % 2 else -14) * (0 if i in (0, n) else 1), lerp(y0, y1, i / n)) for i in range(n + 1)]
    tr.line(pts, mix(STEEL_D, col, 0.4), w + 3)
    tr.line(pts, col, w)

@V.scene(8)
def merge(p, t, L):
    a8, e8 = L(8)
    s0 = a8 - 0.3
    kin = eback(prog(t, s0, s0 + 0.4))
    ox, oy, s = B4
    tr = RT(p, ox, oy + (1 - kin) * 50, s * (0.85 + 0.15 * kin))
    t_m = WT(8, 15) - 0.25                 # the merge, on "made one coil"
    m = eio(prog(t, t_m, t_m + 0.7))
    # Smith's version: wire-loop hinge at the pivot, a separate spring between the handles; a little rocking
    th = math.radians(3) * max(0.0, math.sin((t - s0) * 2.6)) * (1 - m) + math.radians(4) * bump(t, t_m + 0.8, t_m + 1.0, t_m + 1.4, t_m + 1.6)
    draw_peg(tr, th=th, wire_on=False, t=t, glow_up=0.0)
    hk = bump(t, WT(8, 5) - 0.1, WT(8, 5) + 0.15, WT(8, 8), WT(8, 8) + 0.3)
    sk = bump(t, WT(8, 7) - 0.1, WT(8, 7) + 0.15, WT(8, 8), WT(8, 8) + 0.3)
    if m < 1:
        # hinge: a small wire loop through the pivot
        hc = mix(STEEL, YEL, hk)
        tr.circle(0, 0, 13 * (1 - m) + 1, outline=hc, width=5)
        tr.circle(0, 0, 5 * (1 - m) + 1, fill=hc)
        # separate spring between the handle ends, sliding to the pivot as it merges
        zx = lerp(250, 0, m)
        hu = xf([(250, -32)], th)[0][1]
        zigzag(tr, zx, lerp(hu + 2, -10, m), lerp(-hu - 2, 10, m), col=mix(STEEL, YEL, sk), w=6 * (1 - 0.7 * m))
    if m > 0:
        draw_wire(tr, th, -th, coil=True, arms=m > 0.5, glow=bump(t, t_m + 0.5, t_m + 0.8, 60, 61), t=t)
    pv = tr.T(0, 0)
    sp = tr.T(250, 0)
    pill(p, pv[0], 650, "HINGE", hk, bg=YEL, size=42)
    ring(p, pv[0], pv[1], 34, hk, t, w=6)
    pill(p, sp[0], 650, "SPRING", sk, bg=YEL, size=42)
    ring(p, sp[0], sp[1], 46, sk, t, w=6)
    ks = bump(t, WT(8, 4) - 0.1, WT(8, 4) + 0.15, WT(8, 8), WT(8, 8) + 0.3)
    pill(p, 540, 1050, "SEPARATE PARTS", ks, bg=WHITE, size=40)
    if ks > 0.05:
        label(p, 540, 980, "1853", int(40 * ks) + 1, MUTED, kind="anton")
    # 1887 + Moore
    if t >= WT(8, 9) - 0.8:
        big_number(p, t, WT(8, 9) - 0.8, 1887, cx=540, cy=500, size=150, start=1853, dur=0.8, fill=YEL)
    kmn = prog(t, WT(8, 10) - 0.1, WT(8, 10) + 0.15)
    pill(p, 540, 1000, "SOLON MOORE", kmn, bg=WHITE, size=42)
    kv = prog(t, WT(8, 14) - 0.1, WT(8, 14) + 0.15)
    pill(p, 540, 1080, "ALSO VERMONT", kv, bg=YEL, size=36)
    kone = prog(t, WT(8, 16) - 0.1, WT(8, 16) + 0.15)
    if kone > 0:
        ring(p, pv[0], pv[1], 40, kone, t, w=7)
        pill(p, 540, 650, "1 COIL", kone, bg=YEL, size=44)
    kbj = prog(t, WT(8, 19) - 0.1, WT(8, 19) + 0.15)
    if kbj > 0:
        pill(p, 240, 650, "HINGE", kbj, bg=WHITE, size=36)
        tick(p, 132, 650, 22, kbj)
        pill(p, 850, 650, "SPRING", kbj, bg=WHITE, size=36)
        tick(p, 732, 650, 22, kbj)

# ---------------- scene 5: "the Silicon Valley of 19th-century clothespin technology" ----------------
PCB_BOX = (90, 640, 990, 1110)
TRACES = [
    [(130, 700), (300, 700), (300, 820), (470, 820)],
    [(130, 1060), (260, 1060), (260, 940), (470, 940)],
    [(610, 820), (780, 820), (780, 700), (950, 700)],
    [(610, 940), (760, 940), (760, 1060), (950, 1060)],
    [(540, 660), (540, 760)],
    [(540, 1000), (540, 1090)],
]
PEG_CHIPS = [(540, 880, 0.44)]
SMALL_CHIPS = [(250, 760), (830, 760), (250, 1000), (830, 1000)]

@V.scene(9)
def valley(p, t, L):
    a9, e9 = L(9)
    s0 = a9 - 0.3
    kn = eback(prog(t, s0, s0 + 0.35))
    # magazine credit card
    if kn > 0.02:
        w, h = 760 * kn, 104 * kn
        p.rr([540 - w / 2, 440 - h / 2, 540 + w / 2, 440 + h / 2], 18 * kn, fill=WHITE, shadow=True)
        p.text((540, 424), "THE NEW YORK TIMES MAGAZINE", f2("dm", int(36 * kn) + 1), INK)
        p.text((540, 466), "ONCE CALLED VERMONT...", f2("dm", int(24 * kn) + 1), STEEL_D)
    kb = eback(prog(t, WT(9, 6) - 0.2, WT(9, 6) + 0.2))
    if kb > 0.02:
        x0, y0, x1, y1 = PCB_BOX
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        w, h = (x1 - x0) * kb, (y1 - y0) * kb
        p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 22, fill=PCB, shadow=True)
        if kb > 0.9:
            for tr_ in TRACES:
                p.line(tr_, PCB_T, 8)
                for q in (tr_[0], tr_[-1]):
                    p.circle(q[0], q[1], 11, fill=BRASS)
            for i, tr_ in enumerate(TRACES):
                flow_dots(p, tr_, t + i * 0.3, speed=0.55, n=3, r=7, fill=YEL)
            for (x, y) in SMALL_CHIPS:
                p.rr([x - 56, y - 30, x + 56, y + 30], 6, fill=(30, 34, 40))
                for j in range(4):
                    for sg in (-1, 1):
                        p.rect([x - 44 + j * 26, y + sg * 30 - 6, x - 34 + j * 26, y + sg * 30 + 6], fill=(200, 200, 205))
                tr = RT(p, x, y, 0.15)
                draw_peg(tr, th=math.radians(5) * max(0.0, math.sin(t * 3 + x * 0.01)), t=t)
            for (x, y, sc) in PEG_CHIPS:
                p.rr([x - 170, y - 70, x + 170, y + 70], 10, fill=(30, 34, 40))
                for j in range(9):
                    for sg in (-1, 1):
                        p.rect([x - 150 + j * 36, y + sg * 70 - 9, x - 136 + j * 36, y + sg * 70 + 9], fill=(200, 200, 205))
                draw_peg(RT(p, x, y, sc), th=math.radians(6) * max(0.0, math.sin(t * 2.4)), wire_glow=0.5 + 0.5 * pulse(t, 0.8), t=t)
    kv = prog(t, WT(9, 7) - 0.1, WT(9, 7) + 0.15)
    pill(p, 540, 560, "VERMONT", kv * (1 - prog(t, WT(9, 9) - 0.15, WT(9, 9))), bg=YEL, size=46)
    ks = eback(prog(t, WT(9, 9) - 0.1, WT(9, 9) + 0.25))
    if ks > 0:
        p.text((540, 572), "SILICON VALLEY", f2("anton", int(110 * ks) + 1), YEL)
    kc = prog(t, WT(9, 12) - 0.1, WT(9, 12) + 0.15)
    pill(p, 540, 680, "OF 19TH-CENTURY CLOTHESPIN TECH", kc, bg=WHITE, size=32)

# ---------------- scene 6: what else do you peg? + follow ----------------
def crisp_bag(p, cx, cy, k, t):
    if k <= 0.02: return
    s = eback(k)
    w, h = 130 * s, 170 * s
    p.rr([cx - w / 2, cy, cx + w / 2, cy + h], 12 * s, fill=ORANGE)
    zz = [(cx - w / 2 + w * i / 10, cy + (8 * s if i % 2 else 0)) for i in range(11)]
    p.poly([(cx - w / 2, cy + 14 * s)] + zz + [(cx + w / 2, cy + 14 * s)], (255, 170, 100))
    p.circle(cx, cy + h * 0.55, 34 * s, fill=YEL)
    p.text((cx, cy + h * 0.55), "CRISPS", f2("dm", int(18 * s) + 1), INK)

def photo(p, cx, cy, k, t):
    if k <= 0.02: return
    s = eback(k)
    w, h = 150 * s, 176 * s
    p.rr([cx - w / 2, cy, cx + w / 2, cy + h], 6 * s, fill=WHITE)
    x0, y0, x1, y1 = cx - w / 2 + 12 * s, cy + 12 * s, cx + w / 2 - 12 * s, cy + h - 40 * s
    p.rect([x0, y0, x1, y1], fill=SKY)
    p.poly([(x0, y1), (x0, y1 - 40 * s), (cx - 10 * s, y1 - 70 * s), (x1, y1 - 30 * s), (x1, y1)], GREEN)
    p.circle(x1 - 26 * s, y0 + 24 * s, 14 * s, fill=YEL)

def note(p, cx, cy, k, t):
    if k <= 0.02: return
    s = eback(k)
    w, h = 150 * s, 150 * s
    p.rect([cx - w / 2, cy, cx + w / 2, cy + h], fill=(255, 228, 110))
    p.text((cx, cy + 34 * s), "TO DO", f2("anton", int(30 * s) + 1), INK)
    for j in range(3):
        p.line([(cx - w / 2 + 18 * s, cy + (64 + j * 26) * s), (cx + w / 2 - 18 * s, cy + (64 + j * 26) * s)], (170, 140, 60), 3)

def mini_peg(p, x, y, k, t, th=0.0):
    """A small peg hanging jaws-down with its jaw groove on (x, y)."""
    if k <= 0.02: return
    s = 0.27 * eback(k)
    draw_peg(RT(p, x, y - 236 * s, s, -math.pi / 2), th=th, t=t)

@V.scene(10, 11)
def outro(p, t, L):
    a10, e10 = L(10)
    a11 = L(11)[0]
    kout = prog(t, a11 - 0.1, a11 + 0.25)
    if kout < 1:
        so = 1 - eo(kout)
        LY = 520
        kl = prog(t, a10 - 0.3, a10 + 0.1) * so
        if kl > 0:
            clothesline(p, 70, 70 + 940 * kl, LY, sag=14 * kl)
        items = [(220, crisp_bag, WT(10, 1)), (430, photo, WT(10, 4)), (650, note, WT(10, 5)), (860, None, WT(10, 9))]
        for x, fn, t0 in items:
            k = prog(t, t0 - 0.1, t0 + 0.2) * so
            if k <= 0: continue
            y = line_y(x, 70, 1010, LY, 14) + 4 * math.sin(t * 2 + x)
            if fn is None:
                sock(p, x, y + 6, 0.5, sway=0.05 * math.sin(t * 2), k=k, col=(SKY, (60, 120, 200), WHITE))
                cross(p, x + 20, y + 90, 44, prog(t, t0 + 0.1, t0 + 0.3) * so, shake_t=t - t0 - 0.1)
            else:
                fn(p, x, y + 8, k, t)
            mini_peg(p, x, y, k, t, th=math.radians(5) * bump(t, t0, t0 + 0.1, t0 + 0.2, t0 + 0.3))
        kq = prog(t, WT(10, 0) - 0.1, WT(10, 0) + 0.2) * so
        if kq > 0:
            p.text((540, 860), "WHAT ELSE", f2("anton", int(110 * eback(kq)) + 1), WHITE)
            p.text((540, 980), "DO YOU PEG?", f2("anton", int(110 * eback(kq)) + 1), YEL)
        kc = prog(t, WT(10, 10) - 0.1, WT(10, 10) + 0.2) * so
        comment_bubble(p, 860, 1090, kc, t, sc0=0.36)
        pill(p, 470, 1090, "TELL ME IN THE COMMENTS", kc, bg=WHITE, size=34)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    if fk > 0:
        pill(p, 575, 520, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 520, fk, t, a11 + 0.05)
        p.text((540, 680), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 810), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        if fk > 0.95:
            ph = ((t - a11) % 1.2) / 1.2
            th = math.radians(6.5) * eio(prog(ph, 0.1, 0.45)) * (1 - prog(ph, 0.62, 0.68))
            draw_peg(RT(p, 560, 1010, 0.55), th=th, wire_glow=0.6, t=t)

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    out = [(0.02, "pop"), (0.24, "whoosh"), (0.3, "twang"), (WT(0, 5), "pop"), (WT(0, 6), "pop"), (WT(0, 8), "pop"),
           (2.95, "whoosh"), (3.26, "clack"), (3.3, "click"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    t_sp, t_hg, t_hd = WT(1, 6), WT(1, 8), WT(1, 12)
    out += [(WT(1, 2), "ding"), (t_sp, "twang"), (t_sp + 0.4, "clack"), (t_hg, "creak"), (t_hg + 0.42, "creak"),
            (t_hd, "pop"), (t_hd + 0.65, "ding")]
    # blueprint
    out += [(WT(2, 3), "ding"), (WT(2, 6), "pop"), (WT(2, 12), "pop"), (WT(2, 12) + 0.1, "pop"),
            (WT(2, 15) + 0.28, "clack"), (WT(2, 15) + 0.32, "click"), (WT(3, 5), "pop"), (WT(3, 5) + 0.1, "creak"),
            (WT(3, 11), "ding"), (WT(3, 13), "creak"), (WT(3, 13) + 0.5, "creak")]
    # squeeze
    out += [(WT(4, 0), "pop"), (WT(4, 0) + 0.3, "creak"), (WT(4, 7), "pop"), (WT(4, 13), "twang"),
            (WT(5, 3), "pop"), (WT(5, 8), "ding"), (WT(5, 15), "ding"),
            (WT(6, 0) - 0.3, "creak"), (WT(6, 1), "pop"), (WT(6, 3), "twang"), (WT(6, 6), "pop"),
            (WT(6, 10) + 0.12, "clack"), (WT(6, 10) + 0.15, "thud"), (WT(6, 14), "pop"), (WT(6, 19), "ding")]
    # 1853
    out += [(WT(7, 0), "pop"), (WT(7, 3), "pop"), (WT(7, 6), "pop")] + [(WT(7, 9) - 0.8 + i * 0.1, "tick") for i in range(8)]
    out += [(WT(7, 9), "ding"), (WT(7, 13) - 0.2, "wind"), (WT(7, 15), "whoosh"), (WT(7, 15) + 0.25, "pop"),
            (WT(7, 15) + 0.45, "ding"), (WT(7, 20), "pop")]
    # merge
    out += [(WT(8, 5), "pop"), (WT(8, 7), "pop"), (WT(8, 4), "pop")] + [(WT(8, 9) - 0.8 + i * 0.1, "tick") for i in range(8)]
    out += [(WT(8, 9), "ding"), (WT(8, 10), "pop"), (WT(8, 14), "pop"), (WT(8, 15) - 0.25, "whoosh"),
            (WT(8, 15) + 0.45, "click"), (WT(8, 16), "ding"), (WT(8, 19), "pop"), (WT(8, 19) + 0.08, "pop")]
    # silicon valley
    out += [(L(9)[0], "pop"), (WT(9, 6), "whoosh"), (WT(9, 7), "pop"), (WT(9, 9), "ding"), (WT(9, 12), "pop")]
    # outro
    out += [(WT(10, 1), "clack"), (WT(10, 4), "clack"), (WT(10, 5), "clack"), (WT(10, 9), "clack"), (WT(10, 9) + 0.15, "pop"),
            (WT(10, 10), "pop")]
    a11 = L(11)[0]
    out += [(a11 + 0.05, "pop"), (a11 + 0.9, "clack"), (a11 + 1.0, "ding")]
    return out

if __name__ == "__main__":
    V.main()
