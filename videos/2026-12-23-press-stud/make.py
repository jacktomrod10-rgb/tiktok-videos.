"""Episode 60 (long): How does a popper (press stud) stay shut? Posts 16:00 on 23 Dec 2026.
    python3 -I videos/2026-12-23-press-stud/make.py tts | stills ... | render videos/2026-12-23-press-stud.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "press-stud", episode=60, title="How does a *popper* stay *shut*?", music="pluck",
    lines=[
        "A popper is a tiny mushroom caught by two springs.",
        "Its stud has a fat head on a thin neck. Push it in, and the socket's wires spread apart, then snap back around the neck.",
        "Now the head is locked behind them. It only comes out when you pull hard enough to force the wires apart again.",
        "So the spring has two jobs: hold tight enough to stay shut, but give way when you want it open.",
        "A German inventor, Heribert Bauer, patented a press stud in eighteen eighty-five.",
        "In nineteen oh three, the German company Prym added an S-shaped spring, so it opened easily but stayed securely shut.",
        "Many poppers still use it: two S-shaped wires, lying across the socket's hole.",
        "The no-sew kind has four parts: a cap and socket on one side, a stud and post on the other, pressed together through the fabric.",
        "Sewing one on? Sew the ball under the top flap, chalk it, and cloze the flap: the chalk marks where the socket goes.",
        "Popper, snap, or press stud: what do you call it? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "A popper is a tiny *mushroom* caught by *two* *springs*.",
        "Its stud has a *fat* *head* on a *thin* *neck*. Push it in, and the socket's wires spread apart, then *snap* *back* around the neck.",
        "Now the head is *locked* behind them. It only comes out when you pull *hard* *enough* to force the wires apart again.",
        "So the spring has *two* *jobs*: hold tight enough to stay *shut*, but give way when you want it open.",
        "A German inventor, *Heribert* *Bauer*, patented a press stud in *1885*.",
        "In *1903*, the German company *Prym* added an *S-shaped* spring, so it opened easily but stayed securely shut.",
        "Many poppers *still* use it: two *S-shaped* *wires*, lying across the socket's hole.",
        "The *no-sew* kind has *four* *parts*: a cap and socket on one side, a stud and post on the other, pressed together through the fabric.",
        "Sewing one on? Sew the *ball* under the top flap, *chalk* it, and close the flap: the chalk *marks* where the socket goes.",
        "*Popper*, *snap*, or *press* *stud*: what do you call it? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(60)
    if kind == "snap":                      # a popper clicking shut: sharp metallic click
        n = int(0.09 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(4) / 4, "same")
        ring_ = 0.4 * (np.sin(2 * np.pi * 3100 * tt) + 0.6 * np.sin(2 * np.pi * 4700 * tt)) * np.exp(-tt / 0.012)
        return 0.75 * (0.8 * hi * np.exp(-tt / 0.004) + ring_)
    if kind == "unsnap":                    # pulled open: a duller pop
        n = int(0.12 * sr); tt = np.arange(n) / sr
        f = 700 * np.exp(-tt * 25) + 260
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(6) / 6, "same")
        return 0.6 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt / 0.03) + 0.3 * hi * np.exp(-tt / 0.006)
    if kind == "tick":
        n = int(0.03 * sr); tt = np.arange(n) / sr
        return 0.3 * np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt / 0.004)
    if kind == "scratch":                   # chalk rubbing
        n = int(0.5 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(3) / 3, "same")
        return 0.22 * hi * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * tt)) * np.minimum(1, tt / 0.05) * np.exp(-tt / 0.35)
    if kind == "press":                     # the setting press coming down
        n = int(0.3 * sr); tt = np.arange(n) / sr
        f = 90 * np.exp(-tt * 10) + 50
        noise = rng.standard_normal(n)
        lo = np.convolve(noise, np.ones(14) / 14, "same")
        return 0.8 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt / 0.07) + 0.5 * lo * np.exp(-tt / 0.02)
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

def darrow(p, a, b, col, w=10, head=28, k=1.0):
    """Arrow that grows from a to b with k."""
    if k <= 0: return
    e = eo(clamp(k))
    bb = (lerp(a[0], b[0], e), lerp(a[1], b[1], e))
    p.arrow(a, bb, col, width=w, head=head * min(1.0, e * 1.5) + 1)

def padlock(p, cx, cy, k, col=YEL):
    if k <= 0: return
    s = eback(clamp(k))
    p.arc([cx - 30 * s, cy - 70 * s, cx + 30 * s, cy - 10 * s], 180, 360, col, 12 * s)
    p.line([(cx - 30 * s, cy - 40 * s), (cx - 30 * s, cy - 14 * s)], col, 12 * s)
    p.line([(cx + 30 * s, cy - 40 * s), (cx + 30 * s, cy - 14 * s)], col, 12 * s)
    p.rr([cx - 46 * s, cy - 20 * s, cx + 46 * s, cy + 46 * s], 12 * s, fill=col)
    p.circle(cx, cy + 10 * s, 9 * s, fill=INK)
    p.line([(cx, cy + 12 * s), (cx, cy + 30 * s)], INK, 6 * s)

def bracket(p, x0, x1, y, col, k, tick_h=16):
    """Horizontal width marker |<--->| that grows from the middle."""
    if k <= 0: return
    e = eo(clamp(k))
    m = (x0 + x1) / 2
    a, b = lerp(m, x0, e), lerp(m, x1, e)
    p.line([(a, y), (b, y)], col, 6)
    p.line([(a, y - tick_h), (a, y + tick_h)], col, 6)
    p.line([(b, y - tick_h), (b, y + tick_h)], col, 6)

# ---------------- palette ----------------
STEEL, STEEL_D, STEEL_L = (206, 214, 226), (104, 114, 132), (236, 240, 246)
PANEL = (16, 26, 44)
MUSH, MUSH_D = (226, 64, 58), (150, 34, 36)
CREAM, CREAM_D = (244, 232, 206), (190, 170, 136)
TOPFAB, TOPFAB_D = (214, 74, 70), (150, 44, 46)
BOTFAB, BOTFAB_D = (58, 112, 196), (34, 70, 138)
WIRE, WIRE_D = ORANGE, (186, 92, 30)
PAPER, PAPER_D = (246, 238, 220), (196, 182, 152)
SKY = (120, 190, 255)
CHALK = (250, 250, 250)

# ---------------- the popper, side cut-away (base frame: socket centre at SX, wires at WY) ----------------
SX, WY = 430, 860
NECK_HW, NECK_L, HEAD_HW, HEAD_H, WIRE_R, REST = 34, 66, 72, 70, 13, 47
CY_IN, CY_OUT = WY + 20, WY - 250       # stud shoulder height when shut / pulled out

def head_hw(dy):
    """Half-width of the stud at depth dy below its shoulder (neck above, rounded head below)."""
    if dy < -12: return NECK_HW
    if dy < 0:
        k = (dy + 12) / 12
        return lerp(NECK_HW, HEAD_HW, k * k * (3 - 2 * k))
    if dy <= HEAD_H: return HEAD_HW * math.sqrt(max(0.0, 1 - (dy / HEAD_H) ** 2))
    return 0.0

def wire_x(cy0):
    """How far the socket's wires sit from the centre, for a stud whose shoulder is at cy0."""
    dy = WY - cy0
    if dy < -NECK_L - 10 or dy > HEAD_H: return REST
    return max(REST, head_hw(dy) + WIRE_R)

class TP:
    """Pen wrapper: draws the base-frame popper at (cx, cy) with scale s."""
    def __init__(self, p, cx=SX, cy=WY, s=1.0):
        self.p, self.cx, self.cy, self.s = p, cx, cy, s
    def T(self, x, y): return (self.cx + (x - SX) * self.s, self.cy + (y - WY) * self.s)
    def line(self, pts, fill, width): self.p.line([self.T(*q) for q in pts], fill, max(1, width * self.s))
    def poly(self, pts, fill, outline=None): self.p.poly([self.T(*q) for q in pts], fill, outline)
    def circle(self, x, y, r, fill=None, outline=None, width=0):
        X, Y = self.T(x, y); self.p.circle(X, Y, r * self.s, fill=fill, outline=outline, width=width * self.s)
    def rr(self, box, r, fill=None, outline=None, width=0, shadow=False):
        x0, y0 = self.T(box[0], box[1]); x1, y1 = self.T(box[2], box[3])
        self.p.rr([x0, y0, x1, y1], r * self.s, fill=fill, outline=outline, width=width * self.s, shadow=shadow)
    def rect(self, box, fill=None):
        x0, y0 = self.T(box[0], box[1]); x1, y1 = self.T(box[2], box[3])
        self.p.rect([x0, y0, x1, y1], fill=fill)

def stud_outline(cx, cy0, ang=0.0, stem_extra=0.0, round_k=0.0):
    pr = [(NECK_HW, -NECK_L - stem_extra), (NECK_HW, -12)]
    pr += [(head_hw(-12 + 12 * k / 6), -12 + 12 * k / 6) for k in range(1, 7)]
    pr += [(head_hw(HEAD_H * k / 14), HEAD_H * k / 14) for k in range(1, 15)]
    pts = pr + [(-x, y) for x, y in reversed(pr)]
    if round_k > 0:
        ye = -NECK_L - stem_extra
        pts += [(-NECK_HW * math.cos(math.pi * j / 6), ye - 18 * round_k * math.sin(math.pi * j / 6)) for j in range(1, 6)]
    c, s_ = math.cos(ang), math.sin(ang)
    return [(cx + x * c - y * s_, cy0 + x * s_ + y * c) for x, y in pts]

def rot(cx, cy0, ang, x, y):
    c, s_ = math.cos(ang), math.sin(ang)
    return (cx + x * c - y * s_, cy0 + x * s_ + y * c)

def draw_stud(tp, cy0, ang=0.0, morph=1.0, cx=SX, glow=0.0, fabric=True):
    m = clamp(morph)
    head = mix(MUSH, STEEL, m)
    stem = mix(CREAM, STEEL, m)
    out_c = mix(MUSH_D, STEEL_D, m)
    g = eback(m) if fabric else 0.0
    # neck / stem
    stem_pts = stud_outline(cx, cy0, ang, stem_extra=50 * (1 - m), round_k=1 - m)
    tp.poly(stem_pts, stem)
    # head (cap) drawn over the stem
    hd = [(head_hw(-12 + 12 * k / 6), -12 + 12 * k / 6) for k in range(0, 7)]
    hd += [(head_hw(HEAD_H * k / 14), HEAD_H * k / 14) for k in range(1, 15)]
    hpts = hd + [(-x, y) for x, y in reversed(hd)]
    hp = [rot(cx, cy0, ang, x, y) for x, y in hpts]
    tp.poly(hp, mix(head, YEL, glow * 0.5))
    tp.line(hp + [hp[0]], out_c, 3)
    tp.line([rot(cx, cy0, ang, -NECK_HW, -NECK_L - 50 * (1 - m)), rot(cx, cy0, ang, -NECK_HW, -12)], mix(CREAM_D, STEEL_D, m), 3)
    tp.line([rot(cx, cy0, ang, NECK_HW, -NECK_L - 50 * (1 - m)), rot(cx, cy0, ang, NECK_HW, -12)], mix(CREAM_D, STEEL_D, m), 3)
    # shine on the head
    shine = [rot(cx, cy0, ang, -head_hw(dy) + 14, dy) for dy in np.linspace(8, 52, 8)]
    tp.line(shine, mix(head, WHITE, 0.5), 6)
    # mushroom spots fade out as it turns to metal
    for sx_, sy_, sr in ((-34, 24, 12), (10, 46, 10), (38, 20, 11), (-6, 12, 7)):
        r = sr * (1 - m)
        if r > 0.5:
            X, Y = rot(cx, cy0, ang, sx_, sy_)
            tp.circle(X, Y, r, fill=WHITE)
    # flange, fabric and cap of the top layer grow in once it is metal
    if g > 0.01 and abs(ang) < 0.05:
        yb = cy0 - NECK_L
        tp.rr([cx - 120 * g, yb - 18, cx + 120 * g, yb], 6, fill=STEEL)
        tp.rr([cx - 300 * g, yb - 52, cx + 300 * g, yb - 18], 10, fill=TOPFAB)
        for x in range(int(cx - 290 * g), int(cx + 280 * g), 34):
            tp.line([(x, yb - 35), (x + 18, yb - 35)], mix(TOPFAB, WHITE, 0.35), 3)
        cap = [(cx + 95 * g * math.cos(a), yb - 52 - 34 * g * math.sin(a)) for a in np.linspace(0, math.pi, 16)]
        tp.poly(cap, STEEL)
        tp.line([(cx - 70 * g, yb - 66), (cx - 20 * g, yb - 80)], STEEL_L, 6)

def draw_socket(tp, wx=REST, glow=0.0, wire_hl=0.0):
    tp.rr([130, WY + 140, 730, WY + 178], 10, fill=BOTFAB)
    for x in range(150, 716, 34):
        tp.line([(x, WY + 159), (x + 18, WY + 159)], mix(BOTFAB, WHITE, 0.35), 3)
    tp.rr([SX - 190, WY + 116, SX + 190, WY + 142], 10, fill=STEEL)
    tp.rect([SX - 100, WY - 30, SX + 100, WY + 118], fill=PANEL)
    tp.rr([SX - 100, WY + 104, SX + 100, WY + 118], 4, fill=STEEL_D)
    for sg in (-1, 1):
        x0, x1 = SX + sg * 100, SX + sg * 120
        tp.poly([(x0, WY - 30), (x1, WY - 30), (x1, WY + 118), (x0, WY + 118)], STEEL)
        tp.rr([min(SX + sg * 78, SX + sg * 122), WY - 48, max(SX + sg * 78, SX + sg * 122), WY - 28], 10, fill=STEEL)

def draw_wires(tp, wx, hl=0.0, t=0.0):
    col = mix(WIRE, YEL, hl * (0.6 + 0.4 * pulse(t, 0.5)))
    for sg in (-1, 1):
        x = SX + sg * wx
        tp.line([(x, WY), (SX + sg * 100, WY - 22)], mix(WIRE_D, PANEL, 0.3), 7)
        tp.circle(x, WY, WIRE_R, fill=col, outline=WIRE_D, width=3)
        tp.circle(x - 4, WY - 4, 4, fill=mix(col, WHITE, 0.6))

def draw_top(p, cx, cy, s, wx, hw_now, hl=0.0, t=0.0, back=True):
    """Socket seen from above: flange, rim, hole, the stud's cross-section and the two wires."""
    T = lambda x, y: (cx + x * s, cy + y * s)
    if back:
        p.circle(cx, cy, 118 * s + 10, fill=PANEL, outline=SLATE_L, width=4)
    p.circle(cx, cy, 108 * s, fill=STEEL)
    p.circle(cx, cy, 82 * s, fill=STEEL_L)
    p.circle(cx, cy, 60 * s, fill=(8, 12, 22))
    if hw_now > 1:
        p.circle(cx, cy, hw_now * 0.62 * s * 1.25, fill=STEEL_D, outline=STEEL, width=3)
    col = mix(WIRE, YEL, hl * (0.6 + 0.4 * pulse(t, 0.5)))
    w = wx * 0.62 * 1.25
    for sg in (-1, 1):
        pts = [(98, 34), (100, 70), (88, 92), (lerp(w, 98, 0.55), 100), (w + 10, 94), (w, 76),
               (w, -76), (w + 10, -94), (lerp(w, 98, 0.55), -100), (88, -92), (100, -70), (98, -34)]
        q = [T(sg * x, y) for x, y in pts]
        p.line(q, WIRE_D, 13 * s + 2)
        p.line(q, col, 8 * s + 1)

# ---------------- asks (comment + follow), top slot ----------------
TOP = 360
ASK = (4.4, 8.4)
FOLLOW = (8.9, 12.8)
QTEXT = "POPPER, SNAP OR PRESS STUD?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.34)
        pill(p, 585, TOP, QTEXT, kq, bg=WHITE, size=32)
    kf_ = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf_ > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf_, bg=WHITE, size=34)
        plus_button(p, 112, TOP, kf_, t, FOLLOW[0])

def T2():
    """Times of the two gentle tugs in line 2."""
    a, b = WT(2, 7), WT(2, 13)
    return [a, a + max(0.34, (b - a) * 0.45)]

# ---------------- scene 0: the mushroom dives in; fat head, thin neck; wires spread and snap back; locked ----------------
def s0_stud(t):
    """(cy0, ang, morph) of the stud in scene 0."""
    a1 = V.L(1)[0]
    ang = kf(t, [(0.0, math.pi), (0.18, math.pi), (0.55, 0.0, "io")])
    tugs = [(WT(0, 6) - 0.05, CY_IN), (WT(0, 6) + 0.1, CY_IN - 9, "o"), (WT(0, 6) + 0.25, CY_IN, "in"),
            (WT(0, 6) + 0.4, CY_IN - 9, "o"), (WT(0, 6) + 0.55, CY_IN, "in")]
    p_in, sp, sn = WT(1, 10), WT(1, 16), WT(1, 20)
    t2 = T2()
    pull0, pull1 = WT(2, 13) + 0.1, WT(2, 20)
    keys = [(0.0, 560), (0.18, 560), (0.55, 610, "io"), (0.75, WY - HEAD_H, "in"), (0.98, WY + 1, "lin"), (1.08, CY_IN, "o")]
    keys += tugs
    keys += [(a1, CY_IN), (a1 + 0.12, WY + 2, "in"), (a1 + 0.55, CY_OUT, "o"),
             (p_in, CY_OUT), (sp, WY - HEAD_H, "io"), (sn, WY + 1, "lin"), (sn + 0.12, CY_IN, "o")]
    for tt in t2:
        keys += [(tt, CY_IN), (tt + 0.14, CY_IN - 9, "o"), (tt + 0.3, CY_IN, "in")]
    keys += [(pull0, CY_IN), (pull1 - 0.05, WY + 1, "io"), (pull1 + 0.25, CY_OUT, "o")]
    cy0 = kf(t, keys)
    morph = prog(t, a1 + 0.1, a1 + 0.9)
    return cy0, ang, morph

@V.scene(0, 2)
def hook(p, t, L):
    tp = TP(p)
    cy0, ang, morph = s0_stud(t)
    pop_in = eback(prog(t, 0.0, 0.2))
    wx = wire_x(cy0) if abs(ang) < 0.3 else REST
    spread = clamp((wx - REST) / 30)
    whl = max(bump(t, WT(0, 8) - 0.1, WT(0, 8) + 0.15, L(1)[0] - 0.2, L(1)[0]),
              bump(t, WT(1, 16) - 0.1, WT(1, 16) + 0.1, WT(1, 21), WT(1, 21) + 0.3),
              bump(t, WT(2, 16), WT(2, 17), WT(2, 20) + 0.2, WT(2, 20) + 0.5))
    draw_socket(tp)
    if pop_in < 0.999:
        sc = max(0.05, pop_in)
        draw_stud(TP(p, cx=SX, cy=WY + (560 - WY) * (1 - sc), s=sc), cy0, ang, morph)
    else:
        draw_stud(tp, cy0, ang, morph)
    draw_wires(tp, wx, hl=whl, t=t)
    if spread > 0.15:
        for sg in (-1, 1):
            x = SX + sg * (wx + 22)
            p.line([(x, WY - 12), (x + sg * 18, WY - 12)], WHITE, 4)
            p.line([(x, WY + 12), (x + sg * 18, WY + 12)], WHITE, 4)
    # line 0: tiny mushroom, caught by two springs
    k_m = bump(t, WT(0, 5) - 0.15, WT(0, 5) + 0.1, L(1)[0] - 0.1, L(1)[0] + 0.15)
    pill(p, 730, 560, "TINY MUSHROOM", k_m, bg=WHITE, size=38)
    for i in range(5):
        a = i * 2 * math.pi / 5 + t * 3
        sparkle(p, SX + math.cos(a) * 120, 520 + math.sin(a) * 60, 14 * bump(t, 0.0, 0.12, 0.45, 0.7))
    kc0 = bump(t, 0.92, 1.0, 1.7, 1.95)
    pill(p, 700, 760, "CLICK!", kc0, bg=YEL, size=42)
    k2s = bump(t, WT(0, 8) - 0.1, WT(0, 8) + 0.15, L(1)[0] - 0.1, L(1)[0] + 0.15)
    if k2s > 0:
        pill(p, 190, 720, "2 SPRINGS", k2s, bg=YEL, size=36)
        p.line([(210, 745), (SX - REST - 10, WY - 10)], YEL, 5)
        p.line([(230, 745), (SX + REST - 8, WY - 14)], YEL, 5)
        ring(p, SX - REST, WY, 24, k2s, t, w=5)
        ring(p, SX + REST, WY, 24, k2s, t, w=5)
    # the top view inset (from "two springs")
    kv = eback(prog(t, WT(0, 8), WT(0, 8) + 0.35))
    if kv > 0.02:
        TVX, TVY = 862, 1006
        sc = 0.75 * kv
        label(p, TVX, TVY - 128 * kv - 8, "TOP VIEW", int(24 * kv) + 1, MUTED)
        dy = WY - cy0
        hw_now = head_hw(dy) if -NECK_L - 10 <= dy <= HEAD_H and abs(ang) < 0.3 else 0.0
        draw_top(p, TVX, TVY, sc, wx, hw_now, hl=whl, t=t)
    # line 1: fat head on a thin neck
    a1 = L(1)[0]
    kfh = bump(t, WT(1, 4) - 0.1, WT(1, 4) + 0.15, WT(1, 10) + 0.2, WT(1, 10) + 0.45)
    if kfh > 0:
        bracket(p, SX - HEAD_HW, SX + HEAD_HW, cy0 + 4, YEL, kfh)
        pill(p, 790, cy0 + 40, "FAT HEAD", kfh, bg=YEL, size=38)
    ktn = bump(t, WT(1, 8) - 0.1, WT(1, 8) + 0.15, WT(1, 10) + 0.2, WT(1, 10) + 0.45)
    if ktn > 0:
        bracket(p, SX - NECK_HW, SX + NECK_HW, cy0 - 40, WHITE, ktn, tick_h=12)
        pill(p, 790, cy0 - 32, "THIN NECK", ktn, bg=WHITE, size=34)
    kpu = bump(t, WT(1, 10) - 0.1, WT(1, 10) + 0.15, WT(1, 16) - 0.1, WT(1, 16) + 0.15)
    if kpu > 0:
        nud = 8 * math.sin(t * 10)
        darrow(p, (SX, cy0 - 215 + nud), (SX, cy0 - 160 + nud), WHITE, w=14, head=36, k=kpu)
        pill(p, 650, cy0 - 185, "PUSH", kpu, bg=WHITE, size=40)
    ksp = bump(t, WT(1, 17) - 0.15, WT(1, 17) + 0.1, WT(1, 20) - 0.05, WT(1, 20) + 0.1)
    pill(p, 190, 720, "SPREAD", ksp, bg=WHITE, size=38)
    ksb = bump(t, WT(1, 20) - 0.05, WT(1, 20) + 0.12, L(2)[0] + 0.2, L(2)[0] + 0.45)
    pill(p, 190, 720, "SNAP BACK", ksb, bg=YEL, size=38)
    if ksb > 0:
        for sg in (-1, 1):
            darrow(p, (SX + sg * 170, WY - 70), (SX + sg * (REST + 22), WY - 18), YEL, w=8, head=24, k=ksb)
    ring(p, SX, cy0 - 40, 58, bump(t, WT(1, 22) - 0.1, WT(1, 22) + 0.15, L(2)[0] + 0.2, L(2)[0] + 0.45), t, w=6)
    # line 2: locked; gentle tugs hold; a hard pull forces the wires apart
    klk = bump(t, WT(2, 4) - 0.15, WT(2, 4) + 0.15, WT(2, 13) - 0.1, WT(2, 13) + 0.15)
    padlock(p, 770, 590, klk)
    pill(p, 770, 690, "LOCKED", klk, bg=YEL, size=40)
    for i, tt in enumerate(T2()):
        kt = bump(t, tt - 0.05, tt + 0.08, tt + 0.3, tt + 0.45)
        if kt > 0:
            darrow(p, (SX, cy0 - 200), (SX, cy0 - 260), WHITE, w=10, head=26, k=kt)
    kg = bump(t, WT(2, 7) - 0.1, WT(2, 7) + 0.15, WT(2, 13) - 0.1, WT(2, 13) + 0.1)
    pill(p, 190, 640, "GENTLE TUG", kg, bg=WHITE, size=32)
    tick(p, 190, 720, 30, bump(t, WT(2, 8), WT(2, 8) + 0.2, WT(2, 13) - 0.1, WT(2, 13) + 0.1))
    label(p, 190, 775, "HOLDS", 30, GREEN) if bump(t, WT(2, 8), WT(2, 8) + 0.2, WT(2, 13) - 0.1, WT(2, 13) + 0.1) > 0.5 else None
    khp = bump(t, WT(2, 13) - 0.1, WT(2, 13) + 0.15, WT(2, 20) - 0.05, WT(2, 20) + 0.12)
    if khp > 0:
        nud = 6 * math.sin(t * 22) * (1 - prog(t, WT(2, 20), WT(2, 20) + 0.2))
        cya = max(cy0, 760)
        darrow(p, (SX + nud, cya - 170), (SX + nud, cya - 300), RED, w=18, head=44, k=khp)
        pill(p, 190, 640, "HARD PULL", khp, bg=RED, fg=WHITE, size=34)
    kpop = bump(t, WT(2, 20), WT(2, 20) + 0.15, L(2)[1] + 0.1, L(2)[1] + 0.3)
    pill(p, 720, 760, "POP!", kpop, bg=YEL, size=56)
    early_asks(p, t)

# ---------------- scene 1: the spring's two jobs ----------------
@V.scene(3)
def two_jobs(p, t, L):
    a3, e3 = L(3)
    kin = eo(prog(t, a3 - 0.3, a3 + 0.1))
    pill(p, 540, 450, "2 JOBS", prog(t, WT(3, 4) - 0.1, WT(3, 4) + 0.2), bg=YEL, size=48)
    for side, (x0, x1) in enumerate(((80, 520), (560, 1000))):
        cx = (x0 + x1) / 2
        dy_in = (1 - kin) * 80
        on = prog(t, WT(3, 6) - 0.1, WT(3, 6) + 0.15) if side == 0 else prog(t, WT(3, 12) - 0.1, WT(3, 12) + 0.15)
        p.rr([x0, 530 + dy_in, x1, 1130 + dy_in], 34, fill=mix(SLATE, SLATE_L, 0.25 * on), outline=mix(SLATE_L, YEL if side == 0 else GREEN, on), width=4)
        p.circle(x0 + 56, 588 + dy_in, 28, fill=YEL if side == 0 else GREEN)
        p.text((x0 + 56, 588 + dy_in), str(side + 1), f2("anton", 34), INK)
        p.text((x0 + 100, 588 + dy_in), "HOLD" if side == 0 else "LET GO", f2("anton", 44), WHITE, anchor="lm")
        tpm = TP(p, cx=cx, cy=900 + dy_in, s=0.72)
        if side == 0:
            tugs = []
            for k in range(6):
                tt = WT(3, 6) + k * 0.55
                tugs += [(tt, CY_IN), (tt + 0.14, CY_IN - 10, "o"), (tt + 0.3, CY_IN, "in")]
            cy0 = kf(t, [(0, CY_IN)] + tugs)
        else:
            g0 = WT(3, 13)
            cy0 = kf(t, [(0, CY_IN), (g0 - 0.2, CY_IN), (g0 + 0.35, WY + 1, "io"), (g0 + 0.55, CY_OUT + 60, "o")])
            cy0 += 6 * math.sin((t - g0) * 3) * prog(t, g0 + 0.6, g0 + 0.9)
        wx = wire_x(cy0)
        draw_socket(tpm)
        draw_stud(tpm, cy0)
        draw_wires(tpm, wx, hl=on * clamp((wx - REST) / 20), t=t)
        if side == 0:
            for k in range(6):
                tt = WT(3, 6) + k * 0.55
                ka = bump(t, tt - 0.05, tt + 0.08, tt + 0.3, tt + 0.42)
                if ka > 0:
                    X, Y = tpm.T(SX, cy0 - 190)
                    darrow(p, (X, Y), (X, Y - 50), WHITE, w=9, head=24, k=ka)
            ks = prog(t, WT(3, 11) - 0.1, WT(3, 11) + 0.2)
            tick(p, x0 + 90, 1068 + dy_in, 30, ks)
            pill(p, cx + 50, 1068 + dy_in, "STAYS SHUT", ks, bg=YEL, size=34)
        else:
            kp = bump(t, WT(3, 13) - 0.15, WT(3, 13) + 0.1, WT(3, 13) + 0.6, WT(3, 13) + 0.8)
            if kp > 0:
                X, Y = tpm.T(SX, CY_IN - 190)
                darrow(p, (X, Y), (X, Y - 90), RED, w=14, head=34, k=kp)
            pill(p, cx + 120, 700 + dy_in, "POP!", bump(t, WT(3, 13) + 0.5, WT(3, 13) + 0.65, WT(3, 16), WT(3, 16) + 0.2), bg=YEL, size=40)
            ko = prog(t, WT(3, 19) - 0.1, WT(3, 19) + 0.2)
            tick(p, x0 + 90, 1068 + dy_in, 30, ko)
            pill(p, cx + 30, 1068 + dy_in, "OPENS", ko, bg=GREEN, size=34)

# ---------------- scene 2: 1885 patent; 1903 Prym's S-spring ----------------
def flag_de(p, x, y, w, h):
    for i, c in enumerate(((22, 22, 22), (221, 0, 0), (255, 206, 0))):
        p.rect([x, y + i * h / 3, x + w, y + (i + 1) * h / 3], fill=c)

def glove(p, cx, cy, s, strap_k, t):
    """A glove (palm towards us) with a strap across the wrist that snaps shut."""
    col, col_d = (196, 140, 92), (140, 94, 58)
    for i, (dx, h) in enumerate(((-48, 92), (-16, 108), (16, 104), (48, 86))):
        p.rr([cx + (dx - 14) * s, cy - (60 + h) * s, cx + (dx + 14) * s, cy - 40 * s], 14 * s, fill=col)
    p.poly([(cx - 64 * s, cy - 10 * s), (cx - 110 * s, cy - 70 * s), (cx - 92 * s, cy - 86 * s), (cx - 52 * s, cy - 44 * s)], col)
    p.rr([cx - 66 * s, cy - 70 * s, cx + 66 * s, cy + 40 * s], 26 * s, fill=col)
    p.rr([cx - 70 * s, cy + 30 * s, cx + 70 * s, cy + 92 * s], 10 * s, fill=col_d)
    # strap from the left side, folding over to the stud on the right
    ex = lerp(cx - 40 * s, cx + 40 * s, eio(clamp(strap_k)))
    p.rr([cx - 70 * s, cy + 46 * s, ex + 18 * s, cy + 76 * s], 12 * s, fill=mix(col_d, INK, 0.25))
    p.circle(cx + 40 * s, cy + 61 * s, 10 * s, fill=STEEL)
    p.circle(ex, cy + 61 * s, 12 * s, fill=STEEL_L, outline=STEEL_D, width=3)

def card_1885(p, cx, cy, s, t, L):
    w, h = 640 * s, 600 * s
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 28 * s, fill=PAPER, shadow=True)
    p.rr([cx - w / 2 + 16 * s, cy - h / 2 + 16 * s, cx + w / 2 - 16 * s, cy + h / 2 - 16 * s], 20 * s, outline=PAPER_D, width=3 * s)
    p.text((cx, cy - 250 * s), "PATENT", f2("anton", max(8, int(54 * s))), INK)
    p.line([(cx - 200 * s, cy - 212 * s), (cx + 200 * s, cy - 212 * s)], PAPER_D, 4 * s)
    k_n = prog(t, WT(4, 3) - 0.1, WT(4, 3) + 0.2)
    if k_n > 0:
        p.text((cx, cy - 168 * s), "HERIBERT BAUER", f2("dm", max(8, int(40 * s * eback(k_n)))), INK)
    k_g = prog(t, WT(4, 1) - 0.1, WT(4, 1) + 0.2)
    if k_g > 0:
        e = eback(k_g)
        flag_de(p, cx - 150 * s, cy - 142 * s, 66 * s * e, 42 * s * e)
        p.text((cx - 70 * s, cy - 121 * s), "GERMANY", f2("dm", max(8, int(30 * s))), (70, 60, 50), anchor="lm")
    k_y = prog(t, WT(4, 10) - 0.15, WT(4, 10) + 0.2)
    if k_y > 0:
        p.text((cx, cy + 232 * s), "1885", f2("anton", max(8, int(86 * s * eback(k_y)))), (178, 40, 40))
    k_gl = prog(t, WT(4, 2) - 0.1, WT(4, 2) + 0.25)
    if k_gl > 0:
        glove(p, cx, cy + 45 * s, 0.85 * s * eback(k_gl), prog(t, WT(4, 7) - 0.1, WT(4, 8)), t)
        p.text((cx, cy + 152 * s), "FASTENING FOR GLOVES", f2("dm", max(8, int(24 * s))), (110, 96, 80))

def s_curve(R, n=60):
    pts = []
    for th in np.linspace(math.radians(-30), math.radians(270), n):
        pts.append((R * math.cos(th), -(R + R * math.sin(th))))
    for th in np.linspace(math.radians(90), math.radians(-210), n):
        pts.append((R * math.cos(th), -(-R + R * math.sin(th))))
    return pts

@V.scene(4, 5)
def history(p, t, L):
    a4, a5 = L(4)[0], L(5)[0]
    km = eio(prog(t, a5 - 0.05, a5 + 0.5))
    cx, cy, s = lerp(540, 290, km), lerp(730, 560, km), lerp(1.0, 0.5, km)
    kin = eback(prog(t, a4 - 0.3, a4 + 0.15))
    card_1885(p, cx, cy + (1 - kin) * 300, s * max(0.05, kin), t, L)
    if t > a5:
        # arrow and the 1903 card
        ka = prog(t, a5 + 0.3, a5 + 0.6)
        darrow(p, (460, 560), (612, 560), YEL, w=10, head=30, k=ka)
        kc = eo(prog(t, WT(5, 1) - 0.2, WT(5, 1) + 0.2))
        x = lerp(1200, 790, kc)
        p.rr([x - 160, 410, x + 160, 710], 24, fill=(232, 240, 250), shadow=True)
        p.text((x, 480), "1903", f2("anton", 74), (40, 90, 170))
        kp = prog(t, WT(5, 5) - 0.1, WT(5, 5) + 0.2)
        if kp > 0:
            p.text((x, 590), "PRYM", f2("anton", int(80 * eback(kp)) + 1), INK)
            flag_de(p, x - 33, 640, 66, 40)
        # the S-spring draws itself, then a second one joins it to make the socket's pair
        kd = prog(t, WT(5, 8) - 0.1, WT(5, 9) + 0.2)
        if kd > 0:
            pts = s_curve(62)
            kpair = eio(prog(t, WT(5, 10), WT(5, 11) + 0.3))
            for sg in ((1,) if kpair <= 0 else (1, -1)):
                off = 90 * kpair
                n = max(2, int(len(pts) * kd))
                q = [(540 + sg * (x_ + off), 935 + y_) for x_, y_ in pts[:n]]
                p.line(q, WIRE_D, 22)
                p.line(q, mix(WIRE, YEL, 0.3 * pulse(t, 0.6)), 14)
            pill(p, 540, 765, "S-SHAPED SPRING", bump(t, WT(5, 8) - 0.1, WT(5, 8) + 0.2, WT(5, 11), WT(5, 11) + 0.3), bg=WIRE, fg=INK, size=34)
            if kpair > 0.5:
                p.circle(540, 935, 26 + 8 * pulse(t, 0.8), fill=STEEL_D, outline=STEEL, width=3)
        k1 = prog(t, WT(5, 12) - 0.1, WT(5, 12) + 0.2)
        tick(p, 150, 1095, 28, k1)
        pill(p, 320, 1095, "OPENS EASILY", k1, bg=GREEN, size=32)
        k2 = prog(t, WT(5, 15) - 0.1, WT(5, 15) + 0.2)
        tick(p, 640, 1095, 28, k2)
        pill(p, 805, 1095, "STAYS SHUT", k2, bg=YEL, size=32)

# ---------------- scene 3: x-ray of a jacket: the S-springs are still in there ----------------
def jacket(p, cx=540):
    body = [(cx - 150, 470), (cx - 290, 520), (cx - 320, 700), (cx - 300, 1130), (cx + 300, 1130), (cx + 320, 700), (cx + 290, 520), (cx + 150, 470)]
    with p.flat():
        p.poly([(cx - 290, 520), (cx - 380, 700), (cx - 420, 1040), (cx - 330, 1060), (cx - 300, 760)], TOPFAB_D)
        p.poly([(cx + 290, 520), (cx + 380, 700), (cx + 420, 1040), (cx + 330, 1060), (cx + 300, 760)], TOPFAB_D)
        p.poly(body, TOPFAB)
        p.poly([(cx - 150, 470), (cx, 640), (cx + 150, 470), (cx + 110, 455), (cx, 560), (cx - 110, 455)], TOPFAB_D)
        p.poly([(cx - 110, 455), (cx, 560), (cx + 110, 455)], PANEL)
    p.line([(cx + 24, 600), (cx + 24, 1130)], TOPFAB_D, 5)
    for y in (680, 800, 920, 1040):
        p.circle(cx, y, 24, fill=STEEL, outline=STEEL_D, width=3)
        p.circle(cx - 7, y - 7, 6, fill=STEEL_L)

@V.scene(6)
def xray(p, t, L):
    a6, e6 = L(6)
    jacket(p)
    km = eo(prog(t, a6 - 0.2, a6 + 0.55))
    mx, my = lerp(1150, 540, km), lerp(1150, 800, km)
    R = 175
    p.line([(mx + R * 0.7, my - R * 0.7), (mx + R * 0.7 + 100, my - R * 0.7 - 100)], (60, 70, 84), 34)
    p.line([(mx + R * 0.7, my - R * 0.7), (mx + R * 0.7 + 100, my - R * 0.7 - 100)], (120, 130, 146), 22)
    p.circle(mx, my, R + 10, fill=WHITE)
    p.circle(mx, my, R, fill=PANEL)
    u = ((t - a6) % 1.7) / 1.7
    dy = kf(u, [(0.0, HEAD_H + 2), (0.12, HEAD_H + 2), (0.5, -1, "io"), (0.56, -20, "o"), (0.82, -20), (0.9, -1, "in"), (1.0, HEAD_H + 2, "o")])
    hw_now = head_hw(dy) if dy <= HEAD_H else 0.0
    wx = max(REST, hw_now + WIRE_R) if dy <= HEAD_H else REST
    hl = prog(t, WT(6, 6) - 0.1, WT(6, 6) + 0.2)
    draw_top(p, mx, my, 1.25, wx, hw_now, hl=hl, t=t, back=False)
    pill(p, mx, my - R - 50, "X-RAY", prog(t, a6 + 0.2, a6 + 0.5), bg=WHITE, size=34)
    pill(p, 540, 440, "STILL USED TODAY", prog(t, WT(6, 2) - 0.1, WT(6, 2) + 0.2), bg=YEL, size=40)
    kw = prog(t, WT(6, 6) - 0.1, WT(6, 6) + 0.2)
    pill(p, 540, 1040, "2 S-SHAPED WIRES", kw, bg=WIRE, size=38)
    kh = prog(t, WT(6, 9) - 0.1, WT(6, 9) + 0.2)
    ring(p, mx, my, 80, kh * (1 - prog(t, e6 + 0.0, e6 + 0.2)), t, col=WHITE, w=5)
    pill(p, 540, 1110, "ACROSS THE HOLE", kh, bg=WHITE, size=34)

# ---------------- scene 4: no-sew: four parts pressed through the fabric ----------------
class SP:
    """Pen wrapper that scales a drawing about (ox, oy)."""
    def __init__(self, p, ox, oy, s): self.p, self.ox, self.oy, self.s = p, ox, oy, s
    def T(self, x, y): return (self.ox + (x - self.ox) * self.s, self.oy + (y - self.oy) * self.s)
    def B(self, box):
        x0, y0 = self.T(box[0], box[1]); x1, y1 = self.T(box[2], box[3]); return [x0, y0, x1, y1]
    def rr(self, box, r, fill=None, outline=None, width=0, shadow=False):
        self.p.rr(self.B(box), r * self.s, fill=fill, outline=outline, width=width * self.s, shadow=shadow)
    def ell(self, box, fill=None, outline=None, width=0): self.p.ell(self.B(box), fill=fill, outline=outline, width=width * self.s)
    def poly(self, pts, fill, outline=None): self.p.poly([self.T(*q) for q in pts], fill, outline)
    def line(self, pts, fill, width): self.p.line([self.T(*q) for q in pts], fill, max(1, width * self.s))
    def circle(self, x, y, r, fill=None, outline=None, width=0):
        X, Y = self.T(x, y); self.p.circle(X, Y, r * self.s, fill=fill, outline=outline, width=width * self.s)

def s4_part(t, word, dx0):
    return (1 - eback(prog(t, word - 0.15, word + 0.25))) * dx0, prog(t, word - 0.15, word + 0.1)

@V.scene(7)
def four_parts(p, t, L):
    a7, e7 = L(7)
    q = SP(p, 540, 790, 1.2)
    kp_ = eio(prog(t, WT(7, 20) - 0.05, WT(7, 20) + 0.35))       # pressed
    kj = eio(prog(t, WT(7, 23) - 0.1, WT(7, 24) + 0.1))          # halves join
    ycap = lerp(500, 556, kp_); yf1 = 590; ysock = lerp(668, 628, kp_)
    ystud = lerp(830, 867, kp_); yf2 = 900; ypost = lerp(980, 938, kp_)
    dj = (ystud - 30 - (ysock + 22)) * kj
    ycap, yf1, ysock = ycap + dj, yf1 + dj, ysock + dj
    cx = 540
    dxc, kc = s4_part(t, WT(7, 7), -560)
    dxs, ks = s4_part(t, WT(7, 9), -560)
    dxt, kt = s4_part(t, WT(7, 14), 560)
    dxp, kpst = s4_part(t, WT(7, 16), 560)
    if kc > 0: q.rr([cx + dxc - 12, ycap + 10, cx + dxc + 12, ycap + 50], 6, fill=BRASS_D)
    if kpst > 0: q.rr([cx + dxp - 11, ypost - 50, cx + dxp + 11, ypost - 6], 6, fill=STEEL_D)
    kin = eo(prog(t, a7 - 0.3, a7 + 0.1))
    for y, col in ((yf1, TOPFAB), (yf2, BOTFAB)):
        w = 310 * kin
        q.rr([cx - w, y - 15, cx + w, y + 15], 10, fill=col)
        for x in range(int(cx - w + 14), int(cx + w - 20), 34):
            q.line([(x, y), (x + 18, y)], mix(col, WHITE, 0.35), 3)
    if kt > 0:
        x = cx + dxt
        q.rr([x - 66, ystud + 4, x + 66, ystud + 18], 6, fill=STEEL)
        q.rr([x - 18, ystud - 34, x + 18, ystud + 6], 4, fill=STEEL)
        q.ell([x - 34, ystud - 70, x + 34, ystud - 26], fill=STEEL_L, outline=STEEL_D, width=3)
    if kpst > 0:
        x = cx + dxp
        q.rr([x - 60, ypost - 8, x + 60, ypost + 8], 6, fill=STEEL)
    if ks > 0:
        x = cx + dxs
        q.rr([x - 66, ysock - 22, x + 66, ysock + 22], 12, fill=STEEL)
        q.rr([x - 32, ysock - 2, x + 32, ysock + 22], 8, fill=(8, 12, 22))
        for sg in (-1, 1): q.circle(x + sg * 22, ysock + 10, 6, fill=WIRE)
    if kc > 0:
        dome = [(cx + dxc + 76 * math.cos(a), ycap + 14 - 44 * math.sin(a)) for a in np.linspace(0, math.pi, 18)]
        q.poly(dome, BRASS)
        q.line([(cx + dxc - 46, ycap - 14), (cx + dxc - 10, ycap - 24)], (250, 220, 150), 6)
    # numbered ghost slots waiting for each part
    for n_, (word, y) in enumerate(((WT(7, 7), 492), (WT(7, 9), 668), (WT(7, 14), 800), (WT(7, 16), 980))):
        kg = prog(t, WT(7, 4) - 0.1 + n_ * 0.12, WT(7, 4) + 0.15 + n_ * 0.12) * (1 - prog(t, word - 0.2, word))
        if kg > 0:
            X, Y = q.T(cx, y)
            r = (34 + 5 * pulse(t + n_ * 0.3, 0.8)) * eback(kg)
            p.circle(X, Y, r, outline=mix(SLATE_L, YEL, 0.6), width=5)
            p.text((X, Y), str(n_ + 1), f2("anton", max(8, int(40 * eback(kg)))), YEL)
    # labels
    for word, s_, y, x, col in ((WT(7, 7), "CAP", ycap - 10, 150, BRASS), (WT(7, 9), "SOCKET", ysock, 150, STEEL),
                                (WT(7, 14), "STUD", ystud - 30, 925, STEEL), (WT(7, 16), "POST", ypost, 925, STEEL)):
        k = prog(t, word - 0.1, word + 0.2) * (1 - prog(t, WT(7, 23) - 0.2, WT(7, 23)))
        pill(p, x, q.T(0, y)[1], s_, k, bg=col, size=36)
    k_ns = bump(t, a7 - 0.1, a7 + 0.2, WT(7, 4) - 0.15, WT(7, 4))
    pill(p, 540, 352, "NO-SEW", k_ns, bg=WHITE, size=44)
    k4 = bump(t, WT(7, 4) - 0.05, WT(7, 4) + 0.2, WT(7, 20) - 0.6, WT(7, 20) - 0.35)
    pill(p, 540, 352, "4 PARTS", k4, bg=YEL, size=44)
    # the press
    kpr = bump(t, WT(7, 20) - 0.35, WT(7, 20) + 0.0, WT(7, 22), WT(7, 22) + 0.3)
    if kpr > 0:
        ya = lerp(470, ycap - 30, eio(kpr))
        q.rr([cx - 90, ya - 50, cx + 90, ya], 14, fill=SLATE_L)
        yb = lerp(1010, ypost + 8, eio(kpr))
        q.rr([cx - 90, yb, cx + 90, yb + 40], 14, fill=SLATE_L)
    pill(p, 175, 760, "PRESSED", bump(t, WT(7, 20), WT(7, 20) + 0.2, WT(7, 23) - 0.1, WT(7, 23) + 0.1), bg=WHITE, size=36)
    ksh = prog(t, WT(7, 24), WT(7, 24) + 0.2)
    pill(p, 540, 1100, "CLICK!", ksh * (1 - prog(t, e7 + 0.1, e7 + 0.3)), bg=YEL, size=42)

# ---------------- scene 5: sewing one on, and the chalk trick ----------------
@V.scene(8)
def sewing(p, t, L):
    a8, e8 = L(8)
    YO, YC = 560, 804
    yf = kf(t, [(0, YO), (WT(8, 13) - 0.05, YO), (WT(8, 13) + 0.4, YC, "in"), (WT(8, 16), YC), (WT(8, 17) + 0.2, YO, "io")])
    BX = 680
    with p.flat():
        p.rr([100, 940, 980, 990], 12, fill=BOTFAB)
    for x in range(118, 960, 34):
        p.line([(x, 965), (x + 18, 965)], mix(BOTFAB, WHITE, 0.35), 3)
    km = prog(t, WT(8, 13) + 0.35, WT(8, 13) + 0.45)
    if km > 0:
        p.ell([BX - 40, 932, BX + 40, 948], fill=CHALK)
    ksk = prog(t, WT(8, 21) - 0.1, WT(8, 21) + 0.2)
    if ksk > 0:
        e = eback(ksk)
        p.rr([BX - 90 * e, 916, BX + 90 * e, 941], 8, fill=STEEL)
        p.rr([BX - 36 * e, 898, BX + 36 * e, 920], 8, fill=STEEL_D)
        p.circle(BX, 910, 14 * e, fill=(8, 12, 22))
    with p.flat():
        p.rr([100, yf, 820, yf + 50], 12, fill=TOPFAB)
    for x in range(118, 800, 34):
        p.line([(x, yf + 25), (x + 18, yf + 25)], mix(TOPFAB, WHITE, 0.35), 3)
    kb = prog(t, WT(8, 3) - 0.1, WT(8, 3) + 0.2)
    chalked = prog(t, WT(8, 10), WT(8, 11) + 0.2)
    if kb > 0:
        e = eback(kb)
        p.rr([BX - 90 * e, yf + 50, BX + 90 * e, yf + 74], 8, fill=STEEL)
        p.circle(BX, yf + 104, 32 * e, fill=mix(STEEL, CHALK, chalked), outline=STEEL_D, width=4)
        p.circle(BX - 10 * e, yf + 94, 8 * e, fill=mix(STEEL_L, CHALK, chalked))
        n_st = int(clamp(prog(t, WT(8, 3), WT(8, 9))) * 8)
        for i in range(n_st):
            sx_ = BX + (-72 if i % 2 == 0 else 72) + (i // 2 % 2) * 8
            p.arc([sx_ - 14, yf + 34, sx_ + 14, yf + 78], 180, 360, (30, 30, 40), 5)
    kn = bump(t, WT(8, 3) - 0.1, WT(8, 3) + 0.1, WT(8, 9), WT(8, 9) + 0.2)
    if kn > 0:
        ph = (t * 3.2) % 1.0
        nx = BX + (-72 if int(t * 3.2) % 2 == 0 else 72)
        ny = yf - 30 + 120 * math.sin(math.pi * ph)
        p.line([(nx, ny - 130), (nx, ny)], STEEL_L, 8)
        p.ell([nx - 6, ny - 128, nx + 6, ny - 106], outline=STEEL_D, width=3)
        p.line([(nx, ny - 118), (nx + 70, ny - 180), (nx + 160, ny - 170)], (60, 60, 80), 4)
    kch = bump(t, WT(8, 10) - 0.3, WT(8, 10), WT(8, 12), WT(8, 12) + 0.3)
    if kch > 0:
        wig = 16 * math.sin(t * 30) * prog(t, WT(8, 10), WT(8, 10) + 0.1)
        x0 = lerp(1080, BX + 40, eo(kch)) + wig
        y0 = yf + 112
        p.poly([(x0, y0), (x0 + 170, y0 + 66), (x0 + 190, y0 + 24), (x0 + 20, y0 - 42)], CHALK)
        for i in range(6):
            a = i * 1.1 + t * 5
            p.circle(BX + 26 + math.cos(a) * 34, yf + 120 + math.sin(a) * 22 + 34 * ((t * 2 + i / 6) % 1), 5, fill=CHALK)
    pill(p, 540, 430, "SEW-ON KIND", bump(t, a8 - 0.1, a8 + 0.2, WT(8, 5) - 0.2, WT(8, 5)), bg=WHITE, size=40)
    kbl = bump(t, WT(8, 5) - 0.1, WT(8, 5) + 0.2, WT(8, 13), WT(8, 13) + 0.2)
    pill(p, BX - 260, yf + 104, "BALL", kbl, bg=YEL, size=40)
    if kbl > 0.05:
        darrow(p, (BX - 185, yf + 104), (BX - 48, yf + 104), YEL, w=7, head=22, k=kbl)
    pill(p, 290, yf - 46, "TOP FLAP", bump(t, WT(8, 8) - 0.1, WT(8, 8) + 0.2, WT(8, 13), WT(8, 13) + 0.2), bg=TOPFAB, fg=WHITE, size=36)
    pill(p, 880, 830, "CHALK", bump(t, WT(8, 10) - 0.1, WT(8, 10) + 0.2, WT(8, 13), WT(8, 13) + 0.2), bg=WHITE, size=38)
    pill(p, 540, 430, "CLOSE IT", bump(t, WT(8, 13) - 0.1, WT(8, 13) + 0.2, WT(8, 17), WT(8, 17) + 0.2), bg=WHITE, size=40)
    kmk = prog(t, WT(8, 18) - 0.1, WT(8, 18) + 0.2)
    ring(p, BX, 940, 62, kmk * (1 - ksk), t, w=6)
    pill(p, BX - 250, 1075, "CHALK MARK", kmk * (1 - prog(t, WT(8, 21) - 0.2, WT(8, 21))), bg=WHITE, size=36)
    pill(p, BX - 250, 1075, "SOCKET HERE", ksk, bg=YEL, size=36)
    tick(p, BX + 150, 1075, 30, prog(t, WT(8, 22), WT(8, 22) + 0.2))

# ---------------- scene 6: what do you call it? + follow ----------------
@V.scene(9, 10)
def outro(p, t, L):
    a9, e9 = L(9)
    a10 = L(10)[0]
    kout = prog(t, a10 - 0.1, a10 + 0.25)
    if kout < 1:
        sc_o = 1 - eo(kout)
        names = (("POPPER", WT(9, 0), WHITE), ("SNAP", WT(9, 1), YEL), ("PRESS STUD", WT(9, 3), SKY))
        for i, (name, word, col) in enumerate(names):
            k = eback(prog(t, word - 0.15, word + 0.15)) * sc_o
            if k <= 0.01: continue
            cy = 580 + i * 160
            active = bump(t, word - 0.1, word + 0.05, word + 0.5, word + 0.7)
            w, h = 600 * k, 124 * k
            dyb = -10 * active
            p.rr([540 - w / 2, cy - h / 2 + dyb, 540 + w / 2, cy + h / 2 + dyb], 30 * k, fill=col, shadow=True)
            p.circle(540 - w / 2 + 70 * k, cy + dyb, 36 * k, fill=STEEL, outline=STEEL_D, width=3)
            p.circle(540 - w / 2 + 70 * k, cy + dyb, 14 * k, fill=STEEL_L)
            p.text((560 + 30 * k, cy + dyb), name, f2("anton", max(8, int(66 * k))), INK)
        kq = prog(t, WT(9, 5) - 0.1, WT(9, 5) + 0.2) * sc_o
        pill(p, 540, 430, "WHAT DO YOU CALL IT?", kq, bg=WHITE, size=44)
        kc = prog(t, WT(9, 10) - 0.1, WT(9, 10) + 0.2) * sc_o
        comment_bubble(p, 880, 1070, kc, t, sc0=0.42)
        pill(p, 480, 1070, "TELL ME IN THE COMMENTS", kc, bg=WHITE, size=34)
    fk = prog(t, a10 + 0.05, a10 + 0.4)
    if fk > 0:
        pill(p, 575, 520, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 520, fk, t, a10 + 0.05)
        p.text((540, 680), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 810), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        if fk > 0.95:
            tpf = TP(p, cx=540, cy=1040, s=0.42)
            cy0 = kf(t, [(0, CY_OUT + 60), (a10 + 0.5, CY_OUT + 60), (a10 + 0.85, WY + 1, "in"), (a10 + 0.95, CY_IN, "o")])
            draw_socket(tpf)
            draw_stud(tpf, cy0)
            draw_wires(tpf, wire_x(cy0))
        tick(p, 800, 1040, 30, prog(t, a10 + 1.0, a10 + 1.25))

# ---------------- sounds ----------------
def cross_time(fn, t0, t1, level, step=1 / 120):
    """First time in [t0, t1] where fn(t) passes level (either way)."""
    prev = fn(t0)
    tt = t0 + step
    while tt <= t1:
        v = fn(tt)
        if (prev - level) * (v - level) <= 0 and prev != v:
            return tt
        prev = v; tt += step
    return None

@V.sounds
def cues(L):
    out = [(0.02, "pop"), (0.3, "whoosh"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    f0 = lambda tt: s0_stud(tt)[0]
    snaps = []
    for a, b in ((0.5, 1.2), (WT(1, 16), WT(1, 21) + 0.3)):
        c = cross_time(f0, a, b, WY - 0.5)
        if c: snaps.append(c)
    out += [(c, "snap") for c in snaps]
    out += [(WT(0, 5), "pop"), (WT(0, 8), "pop"), (WT(0, 6) + 0.1, "tick"), (WT(0, 6) + 0.4, "tick")]
    out += [(L(1)[0] + 0.12, "unsnap"), (L(1)[0] + 0.3, "whoosh"), (WT(1, 4), "pop"), (WT(1, 8), "pop"), (WT(1, 10), "pop")]
    out += [(WT(1, 17), "pop"), (WT(1, 22), "ding")]
    out += [(WT(2, 4), "ding")] + [(tt + 0.14, "tick") for tt in T2()]
    out += [(WT(2, 13), "whoosh"), (WT(2, 20) - 0.02, "unsnap"), (WT(2, 20) + 0.05, "pop")]
    out += [(WT(3, 4), "pop")] + [(WT(3, 6) + k * 0.55 + 0.14, "tick") for k in range(6)]
    out += [(WT(3, 11), "ding"), (WT(3, 13) + 0.35, "unsnap"), (WT(3, 19), "ding")]
    out += [(WT(4, 1), "pop"), (WT(4, 3), "pop"), (WT(4, 5), "pop"), (WT(4, 8), "snap"), (WT(4, 10), "ding")]
    out += [(WT(5, 1), "whoosh"), (WT(5, 5), "pop"), (WT(5, 8), "whoosh"), (WT(5, 10), "pop"), (WT(5, 12), "ding"), (WT(5, 15), "ding")]
    out += [(L(6)[0], "whoosh"), (WT(6, 2), "pop"), (WT(6, 6), "pop"), (WT(6, 9), "pop")]
    out += [(WT(7, 1), "pop"), (WT(7, 4), "pop"), (WT(7, 7), "whoosh"), (WT(7, 9), "whoosh"), (WT(7, 14), "whoosh"), (WT(7, 16), "whoosh")]
    out += [(WT(7, 20) + 0.0, "press"), (WT(7, 24), "snap"), (WT(7, 24) + 0.05, "ding")]
    out += [(WT(8, 5), "pop"), (WT(8, 10), "scratch"), (WT(8, 13) + 0.4, "thud"), (WT(8, 18), "pop"), (WT(8, 21), "snap"), (WT(8, 22), "ding")]
    out += [(WT(9, 0), "pop"), (WT(9, 1), "pop"), (WT(9, 3), "pop"), (WT(9, 5), "pop"), (WT(9, 10), "pop")]
    a10 = L(10)[0]
    out += [(a10 + 0.05, "pop"), (a10 + 0.92, "snap"), (a10 + 1.0, "ding")]
    return out

if __name__ == "__main__":
    V.main()
