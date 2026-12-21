"""Episode 54 (long): Why is a door latch slanted? Posts 07:00 on 22 Dec 2026.
    python3 -I videos/2026-12-22-door-latch/make.py tts | stills ... | render videos/2026-12-22-door-latch.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K
from PIL import ImageChops

V = Video(
    "door-latch", episode=54, title="Why is a door latch *slanted*?", music="pluck", holds={9: 0.3},
    lines=[
        "You never need the handle to shut a door.",
        "One side of the latch is slanted, so the frame pushes it in as the door swings past.",
        "The metal plate's curved lip is a ramp. Once the latch is past it, a spring snaps it out into the hole.",
        "Watch your own door next time. The latch ducks in, then pops back out.",
        "The slant always faces the way the door shuts. The back is flat, so pulling the door can't push the latch in.",
        "To open it, you turn the handle. That turns a spindle through the door, which drags the latch back in.",
        "Fit the latch the wrong way round, and you'd need the handle every single time you shut the door.",
        "That's why a reversible latch can be turned round, to suit a door hung either way.",
        "Some latches add a second little plunger. With the door shut, the plate holds it in, which locks the latch so it can't be pushed back.",
        "A deadbolt has no slant and no spring. You have to turn a key, or the little knob inside.",
        "Got a door at home that won't click shut? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "You *never* need the *handle* to shut a door.",
        "One side of the latch is *slanted*, so the *frame* pushes it in as the door swings past.",
        "The metal plate's curved lip is a *ramp*. Once the latch is past it, a *spring* snaps it out into the *hole*.",
        "Watch your own door next time. The latch *ducks* in, then *pops* back out.",
        "The slant always faces the way the door *shuts*. The back is *flat*, so pulling the door can't push the latch in.",
        "To open it, you turn the *handle*. That turns a *spindle* through the door, which drags the latch back in.",
        "Fit the latch the *wrong* way round, and you'd need the handle *every* single time you shut the door.",
        "That's why a *reversible* latch can be turned round, to suit a door hung *either* way.",
        "Some latches add a second little *plunger*. With the door shut, the plate holds it in, which *locks* the latch so it can't be *pushed* back.",
        "A *deadbolt* has no slant and no *spring*. You have to turn a *key*, or the little knob inside.",
        "Got a door at home that won't *click* *shut*? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(54)
    if kind == "click":                     # latch snapping into the plate: a crisp metallic double tick
        n = int(0.09 * sr)
        out = np.zeros(n)
        for d0, a0, f0 in ((0.0, 0.5, 2600), (0.035, 0.32, 3400)):
            i0 = int(d0 * sr); m = n - i0; t2 = np.arange(m) / sr
            noise = rng.standard_normal(m)
            hi = noise - np.convolve(noise, np.ones(4) / 4, "same")
            out[i0:] += a0 * (0.6 * hi + 0.5 * np.sin(2 * np.pi * f0 * t2)) * np.exp(-t2 / 0.006)
        return out
    if kind == "knock":                     # wooden door meeting the frame
        n = int(0.22 * sr); tt = np.arange(n) / sr
        f = 160 * np.exp(-tt * 9) + 90
        body = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt / 0.05)
        noise = rng.standard_normal(n) * np.exp(-tt / 0.01)
        return 0.7 * body + 0.15 * noise
    if kind == "tick":                      # handle / thumb-turn detent
        n = int(0.03 * sr); tt = np.arange(n) / sr
        return 0.3 * np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt / 0.004)
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- helpers ----------------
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

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def mix(c1, c2, k):
    return tuple(int(lerp(a, b, clamp(k))) for a, b in zip(c1, c2))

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

def clipped(p, shapes, draw):
    """Draw with draw(q) on a fresh layer and keep only what falls inside shapes:
    [("rr", box, radius) | ("ell", cx, cy, r)] in output px. Only the shapes' bounding box is composited."""
    lay = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    q = Pen(lay); q.shade = p.shade
    draw(q)
    bbs = []
    for sh in shapes:
        if sh[0] == "rr": bbs.append(sh[1])
        else: bbs.append([sh[1] - sh[3], sh[2] - sh[3], sh[1] + sh[3], sh[2] + sh[3]])
    x0 = max(0, int(min(b[0] for b in bbs) * S)); y0 = max(0, int(min(b[1] for b in bbs) * S))
    x1 = min(p.img.width, int(max(b[2] for b in bbs) * S) + 1); y1 = min(p.img.height, int(max(b[3] for b in bbs) * S) + 1)
    mask = Image.new("L", (x1 - x0, y1 - y0), 0)
    md = ImageDraw.Draw(mask)
    for sh in shapes:
        if sh[0] == "rr":
            b = sh[1]
            md.rounded_rectangle([b[0] * S - x0, b[1] * S - y0, b[2] * S - x0, b[3] * S - y0], radius=sh[2] * S, fill=255)
        else:
            _, cx, cy, r = sh
            md.ellipse([(cx - r) * S - x0, (cy - r) * S - y0, (cx + r) * S - x0, (cy + r) * S - y0], fill=255)
    piece = lay.crop((x0, y0, x1, y1))
    piece.putalpha(ImageChops.multiply(piece.getchannel("A"), mask))
    p.img.alpha_composite(piece, (x0, y0))

def ring(p, cx, cy, r, k, t, col=YEL, w=8):
    if k <= 0: return
    p.circle(cx, cy, r + 6 * pulse(t, 0.7), outline=col, width=max(1, w * clamp(k)))

def label(p, x, y, s, size=26, col=MUTED, anchor="mm"):
    p.text((x, y), s, f2("dm", size), col, anchor=anchor)

def hatch(p, box, gap, col, w):
    """45-degree hatching inside an axis-aligned screen rectangle."""
    x0, y0, x1, y1 = box
    h = y1 - y0
    if h <= 0 or x1 <= x0: return
    c = x0 - h - (x0 % gap)
    while c < x1:
        u0, u1 = max(0.0, x0 - c), min(h, x1 - c)
        if u1 > u0:
            p.line([(c + u0, y1 - u0), (c + u1, y1 - u1)], col, w)
        c += gap

def zigzag(pts_fn, a, b, n, amp, col, w, p):
    """Spring from local x=a to x=b along y=0 (pts_fn maps local (x, y) to screen)."""
    pts = [pts_fn(a, 0)]
    for i in range(1, 2 * n):
        x = lerp(a, b, i / (2 * n))
        pts.append(pts_fn(x, amp if i % 2 else -amp))
    pts.append(pts_fn(b, 0))
    p.line(pts, col, w)

# ---------------- palette ----------------
WOOD, WOOD_D, WOOD_G = (190, 132, 80), (112, 72, 38), (172, 116, 68)
FRAME_C, FRAME_D, STOP_C = (230, 196, 146), (150, 112, 66), (204, 164, 112)
WALL_C, WALL_H = (84, 96, 118), (108, 121, 144)
METAL, METAL_D = (204, 210, 222), (92, 100, 118)
HOLE_C = (14, 20, 32)
PANEL = (16, 26, 44)
CAVITY = (96, 64, 36)
XRAY = (16, 24, 40, 215)

# ---------------- the plan-view model (millimetres, seen from above) ----------------
# Door closed: latch edge at x=0, door from x=-LD (hinge corner at (-LD, 0)) to 0, thickness y 0..TD.
# The door shuts towards +y (down the screen); the frame is on the right.
LD, TD = 760.0, 44.0
GAP = 3.0                       # door edge to the frame's face
FX1 = 36.0                      # frame lining depth
WY0, WY1 = -20.0, 79.0          # frame faces (open side, closing side)
MORT = (GAP, 25.0, 9.0, 35.0)   # hole behind the strike plate: x0, x1, y0, y1
PMAX, BY0, BY1, BTIP, BLEN, BC = 16.0, 11.0, 33.0, 14.0, 40.0, 22.0
BACK = -50.0                    # spring seat inside the door
LIP = [(3.0, -20.0), (3.6, -25.0), (5.5, -29.5), (9.0, -33.0), (13.5, -35.2), (19.0, -36.0)]

def lip_x(y):
    for (x0, y0), (x1, y1) in zip(LIP, LIP[1:]):
        if y1 <= y <= y0:
            return lerp(x0, x1, (y0 - y) / (y0 - y1))
    return None

def solid(x, y):
    if WY0 <= y <= WY1 and x >= GAP:
        if x <= MORT[1] and MORT[2] <= y <= MORT[3]: return False
        return True
    if -36.0 <= y < WY0:
        lx = lip_x(y)
        if lx is not None and x >= lx: return True
    return False

def door_xf(theta):
    c, s_ = math.cos(theta), math.sin(theta)
    def f(x, y):
        dx = x + LD
        return (-LD + dx * c + y * s_, -dx * s_ + y * c)
    return f

def bolt_poly(pb, f=1.0):
    pts = [(pb - BLEN, BY0), (pb, BY0), (pb, BTIP), (pb - PMAX, BY1), (pb - BLEN, BY1)]
    return [(x, BC + f * (y - BC)) for x, y in pts]

def bolt_samples(pb, f=1.0):
    pts = [(pb * k / 8, BY0) for k in range(9)]
    pts += [(pb, lerp(BY0, BTIP, k / 3)) for k in range(4)]
    pts += [(pb - PMAX * k / 20, lerp(BTIP, BY1, k / 20)) for k in range(21)]
    return [(x, BC + f * (y - BC)) for x, y in pts if x >= -0.01]

_PA = {}
def p_allowed(theta, f=1.0):
    key = (round(theta, 7), round(f, 3))
    if key in _PA: return _PA[key]
    W_ = door_xf(theta)
    pb = PMAX
    while pb > 0:
        if not any(solid(*W_(x, y)) for x, y in bolt_samples(pb, f)): break
        pb -= 0.25
    _PA[key] = max(0.0, pb)
    return _PA[key]

class Cam:
    def __init__(self, cx, cy, fx, fy, s, sx=None):
        self.cx, self.cy, self.fx, self.fy, self.s = cx, cy, fx, fy, s
        self.sx = s if sx is None else sx
    def __call__(self, x, y):
        return (self.cx + self.sx * (x - self.fx), self.cy + self.s * (y - self.fy))
    def box(self, x0, y0, x1, y1):
        a, b = self(x0, y0), self(x1, y1)
        return [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]

def draw_plan(p, C, theta, pb, f=1.0, cut=False, handles=True, hinge=False,
              glow_bevel=0.0, glow_flat=0.0, glow_lip=0.0, glow_spring=0.0, glow_hole=0.0, labels=0.0):
    s = C.s
    W_ = door_xf(theta)
    D = lambda x, y: C(*W_(x, y))
    lw = max(2, 0.5 * s)
    with p.flat():
        # wall, casings, frame lining and the hole behind the plate
        wb = C.box(FX1, WY0, 2000, WY1)
        p.rect(wb, fill=WALL_C)
        hatch(p, wb, max(12, int(8 * s)), WALL_H, max(2, 0.7 * s))
        for yy0, yy1 in ((WY0 - 16, WY0), (WY1, WY1 + 16)):
            p.rect(C.box(22, yy0, 2000, yy1), fill=FRAME_C, outline=FRAME_D, width=lw * 0.6)
        p.rect(C.box(GAP, WY0, FX1, WY1), fill=FRAME_C, outline=FRAME_D, width=lw * 0.6)
        hb = C.box(MORT[0], MORT[2], MORT[1], MORT[3])
        if glow_hole > 0:
            g = 6 * glow_hole
            p.rect([hb[0] - g, hb[1] - g, hb[2] + g, hb[3] + g], fill=YEL)
        p.rect(hb, fill=HOLE_C)
        if hinge:
            hb2 = C.box(-LD - 2000, WY0, -LD - GAP - 33, WY1)
            p.rect(hb2, fill=WALL_C)
            hatch(p, hb2, max(12, int(8 * s)), WALL_H, max(2, 0.7 * s))
            p.rect(C.box(-LD - GAP - 33, WY0, -LD - GAP, WY1), fill=FRAME_C, outline=FRAME_D, width=lw * 0.6)
            for yy0, yy1 in ((WY0 - 16, WY0), (WY1, WY1 + 16)):
                p.rect(C.box(-LD - 2000, yy0, -LD - GAP - 19, yy1), fill=FRAME_C, outline=FRAME_D, width=lw * 0.6)
        # door stop
        p.rect(C.box(-10, TD, GAP, 66), fill=STOP_C, outline=FRAME_D, width=lw * 0.6)
        # strike plate with its curved lip
        plate = [C(x + (0.8 if i == 0 else 0), y) for i, (x, y) in enumerate(LIP)][::-1]
        plate += [C(GAP + 0.8, MORT[2]), C(GAP + 4, MORT[2])]
        plate2 = [C(GAP + 4, MORT[3]), C(GAP + 0.8, MORT[3]), C(GAP + 0.8, TD)]
        pw = max(4, 2.0 * s)
        if glow_lip > 0:
            p.line([C(x, y) for x, y in LIP], YEL, pw + 10 * glow_lip)
        for seg in (plate, plate2):
            p.line(seg, METAL_D, pw + 3)
            p.line(seg, METAL, pw)
    # the door, its latch and spring
    door = [D(0, 0), D(0, TD), D(-LD, TD), D(-LD, 0)]

    def bolt():
        poly = [D(x, y) for x, y in bolt_poly(pb, f)]
        p.poly(poly, BRASS)
        p.line(poly + [poly[0]], BRASS_D, lw)

    if not cut: bolt()
    p.poly(door, WOOD)
    for gy, gx0 in ((8, -700), (17, -650), (27, -720), (36, -690)):
        p.line([D(gx0, gy), D(-30 if gy % 2 else -60, gy)], WOOD_G, max(1, 0.35 * s))
    p.line(door + [door[0]], WOOD_D, lw)
    if cut:
        cav = [D(BACK - 3, 8), D(-1.5, 8), D(-1.5, 36), D(BACK - 3, 36)]
        p.poly(cav, CAVITY)
        p.line(cav + [cav[0]], WOOD_D, max(2, 0.3 * s))
        p.line([D(BACK, 8), D(BACK, 36)], METAL, max(3, 1.6 * s))
        sp_col = mix(METAL, YEL, glow_spring)
        tail = pb - BLEN
        zigzag(lambda x, y: D(x, BC + y), BACK, tail, 6, 7.0, sp_col, max(3, 1.3 * s), p)
        bolt()
        # face plate on the door edge, with the bolt's opening
        for y0_, y1_ in ((2, BY0 - 0.5), (BY1 + 0.5, 42)):
            p.line([D(-0.8, y0_), D(-0.8, y1_)], METAL_D, max(3, 1.6 * s))
    else:
        for y0_, y1_ in ((2, BY0 - 0.5), (BY1 + 0.5, 42)):
            p.line([D(-0.8, y0_), D(-0.8, y1_)], METAL_D, max(2, 1.2 * s))
    # highlights on the parts of the bolt outside the door
    if glow_bevel > 0:
        um = clamp(pb / PMAX)
        pts = [D(pb - PMAX * u, BC + f * (lerp(BTIP, BY1, u) - BC)) for u in (0, um)]
        p.line(pts, YEL, max(4, 1.6 * s * glow_bevel))
    if glow_flat > 0 and pb > 0.5:
        p.line([D(0, BC + f * (BY0 - BC)), D(pb, BC + f * (BY0 - BC))], YEL, max(4, 1.6 * s * glow_flat))
    if labels > 0:
        lc = mix(WOOD, INK, labels)
        p.text(D(-28, 40.5), "DOOR", f2("dm", max(10, int(3.3 * s))), lc)
        p.text(C(19, 57), "FRAME", f2("dm", max(10, int(3.3 * s))), mix(FRAME_C, INK, labels))
        if cut: p.text(D(pb - 23, BC), "LATCH", f2("dm", max(10, int(3.0 * s))), mix(BRASS, INK, labels))
    if handles:
        for sgn in (1, -1):
            yb = 0 if sgn == 1 else TD
            def Y(y): return yb - sgn * y
            rose = [D(-78, Y(0)), D(-42, Y(0)), D(-42, Y(7)), D(-78, Y(7))]
            neck = [D(-66, Y(7)), D(-54, Y(7)), D(-54, Y(28)), D(-66, Y(28))]
            grip = [D(-190, Y(24)), D(-54, Y(24)), D(-54, Y(35)), D(-190, Y(35))]
            for poly in (rose, neck, grip):
                p.poly(poly, METAL)
                p.line(poly + [poly[0]], METAL_D, max(2, 0.4 * s))
    return D

def contact_theta(f, th_from, step=0.005):
    """Largest angle (degrees, scanning down from th_from) at which the fully extended bolt touches the frame."""
    th = th_from
    while th > 0:
        W_ = door_xf(math.radians(th))
        if any(solid(*W_(x, y)) for x, y in bolt_samples(PMAX, f)):
            return th + step
        th -= step
    return 0.0

TH_WRONG = contact_theta(-1.0, 6.0)

# ---------------- asks (comment + follow), top slot ----------------
TOP = 372
ASK = (4.4, 8.4)
FOLLOW = (8.9, 12.8)
QTEXT = "GOT A DOOR THAT WON'T CLICK SHUT?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.34)
        pill(p, 585, TOP, QTEXT, kq, bg=WHITE, size=32)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 0: a door swings shut on its own latch (seen from above), then slow-mo ----------------
WIDE = (488, 800, -380, 22, 1.1)
INSET_S, INSET_B = (800, 1010, 118), (560, 590, 170)
IN_FX, IN_FY, IN_S = 5.0, -3.0, 4.7          # inset content: focus and px/mm at radius 180
T_SHUT0 = 1.5
REW0 = (2.95, 3.45)
SLOW0 = (3.6, 7.1)
TH0, TH_SLOW = 34.0, 7.0

def s0_theta(t):
    if t < T_SHUT0:
        u = prog(t, 0.15, T_SHUT0)
        return TH0 * (1 - u * u)
    if t < REW0[0]: return 0.0
    if t < SLOW0[0]: return TH_SLOW * eio(prog(t, REW0[0], REW0[1]))
    return TH_SLOW * (1 - prog(t, SLOW0[0], SLOW0[1]))

_ST = {}
def snap_time(t0, t1, th_fn, f=1.0):
    """First time in [t0, t1] where the latch springs fully out (for sound cues and labels)."""
    key = (round(t0, 4), round(t1, 4), th_fn.__name__, f)
    if key not in _ST: _ST[key] = _snap_time(t0, t1, th_fn, f)
    return _ST[key]

def _snap_time(t0, t1, th_fn, f=1.0):
    tt = t0
    prev = p_allowed(math.radians(th_fn(tt)), f)
    while tt < t1:
        tt += 1 / 120
        cur = p_allowed(math.radians(th_fn(tt)), f)
        if prev < PMAX - 1 and cur >= PMAX - 0.01: return tt
        prev = cur
    return t1

@V.scene(0, 1)
def hook(p, t, L):
    th = s0_theta(t)
    pb = p_allowed(math.radians(th))
    jit = 5 * math.sin(t * 80) * bump(t, T_SHUT0, T_SHUT0 + 0.02, T_SHUT0 + 0.1, T_SHUT0 + 0.3)
    C = Cam(WIDE[0] + jit, WIDE[1], WIDE[2], WIDE[3], WIDE[4])
    D = draw_plan(p, C, math.radians(th), pb, hinge=True)
    # orientation labels
    k_lab = bump(t, 0.1, 0.4, 1.25, 1.45)
    if k_lab > 0:
        pill(p, 330, 905, "SEEN FROM ABOVE", k_lab, bg=SLATE_L, fg=WHITE, size=30)
    if t > 0.2:
        p.text(D(-430, 22), "DOOR", f2("dm", 28), INK)
        p.text(C(40, -50), "FRAME", f2("dm", 24), WHITE)
    # push arrow
    k_push = bump(t, 0.0, 0.15, 0.75, 0.95)
    if k_push > 0:
        a, b = D(-300, -120), D(-300, -18)
        p.arrow(a, b, YEL, width=12 * k_push, head=34 * k_push)
        pill(p, a[0] - 20, a[1] - 34, "PUSH", k_push, bg=YEL, size=34)
    # the handle is never touched
    hx, hy = D(-120, -30)
    ring(p, hx, hy, 50, bump(t, 0.45, 0.7, 2.6, 2.9), t)
    pill(p, hx - 10, hy + 90 if th > 8 else hy - 95, "HANDLE?", bump(t, 0.5, 0.75, 1.75, 1.95), bg=WHITE, size=32)
    cross(p, hx, hy, 38, bump(t, 1.75, 1.9, 2.6, 2.9), shake_t=t - 1.75)
    # snap
    pill(p, 560, 965, "CLICK!", bump(t, T_SHUT0 + 0.02, T_SHUT0 + 0.2, 2.6, 2.85), bg=YEL, size=44)
    k_nh = bump(t, 1.9, 2.15, 2.8, 3.0)
    pill(p, 360, 1065, "NO HANDLE NEEDED", k_nh, bg=GREEN, size=40)
    tick(p, 622, 1065, 30, k_nh)
    # magnifier on the latch: small during the hook, then big for the slow-mo
    k_in = prog(t, 0.05, 0.4)
    if k_in > 0:
        mv = eio(prog(t, REW0[0], REW0[1]))
        cx, cy, r = [lerp(a_, b_, mv) for a_, b_ in zip(INSET_S, INSET_B)]
        r *= eback(k_in)
        lx, ly = C(8, 22)
        dxl, dyl = lx - cx, ly - cy
        dl = math.hypot(dxl, dyl)
        p.line([(cx + dxl / dl * r, cy + dyl / dl * r), (lx - dxl / dl * 26, ly - dyl / dl * 26)], YEL, 4)
        ring(p, lx, ly, 26, k_in, t, col=YEL, w=6)
        p.circle(cx, cy, r + 9, fill=YEL)
        with p.flat():
            p.circle(cx, cy, r, fill=PANEL)
        CI = Cam(cx, cy, IN_FX, IN_FY, IN_S * (r / 180))
        gb = bump(t, WT(1, 6) - 0.1, WT(1, 6) + 0.2, SLOW0[1] - 0.2, SLOW0[1] + 0.2)
        clipped(p, [("ell", cx, cy, r)],
                lambda q: draw_plan(q, CI, math.radians(th), pb, cut=True, handles=False, glow_bevel=gb,
                                    glow_lip=bump(t, WT(1, 9) - 0.1, WT(1, 9) + 0.2, SLOW0[1] - 0.3, SLOW0[1])))
        if t > REW0[0] and t < REW0[1] + 0.15:
            pill(p, cx - r + 10, cy + r - 25, "REWIND", k_in, bg=WHITE, size=30)
        pill(p, cx - r + 10, cy + r - 25, "SLOW-MO", bump(t, SLOW0[0] - 0.1, SLOW0[0] + 0.15, SLOW0[1] + 0.3, SLOW0[1] + 0.6), bg=WHITE, size=28)
    pill(p, 330, 1035, "SLANTED", bump(t, WT(1, 6), WT(1, 6) + 0.3, WT(1, 9) - 0.2, WT(1, 9) + 0.05), bg=YEL, size=44)
    pill(p, 540, 1035, "THE FRAME PUSHES IT IN", prog(t, WT(1, 9), WT(1, 9) + 0.3), bg=YEL, size=42)
    t_sn = snap_time(SLOW0[0] + 1, SLOW0[1] + 0.2, s0_theta)
    pill(p, 870, 640, "CLICK!", bump(t, t_sn, t_sn + 0.2, t_sn + 0.9, t_sn + 1.1), bg=YEL, size=40)
    early_asks(p, t)

# ---------------- scene 1: big cut-away close-up: lip ramp, spring, hole; then real speed ----------------
BOX1 = [80, 440, 1000, 1150]
C_CLOSE = Cam(540, 795, 6, 5, 7.8)
S1_A = (8.6, WT(2, 16))                 # slow close: lands as "snaps" is said
S1_REW = (15.3, 15.9)
S1_B = (17.1, WT(3, 11))                # real-speed close: lands on "pops"
TH1, TH1B = 6.5, 5.0

def s1_theta(t):
    if t < S1_A[0]: return TH1
    if t < S1_REW[0]:
        return TH1 * (1 - prog(t, S1_A[0], S1_A[1]))
    if t < S1_B[0]: return TH1B * eio(prog(t, S1_REW[0], S1_REW[1]))
    return TH1B * (1 - prog(t, S1_B[0], S1_B[1]))

@V.scene(2, 3)
def closeup(p, t, L):
    th = s1_theta(t)
    pb = p_allowed(math.radians(th))
    with p.flat():
        p.rr(BOX1, 48, fill=PANEL, outline=SLATE_L, width=4)
    g_lip = bump(t, WT(2, 3) - 0.1, WT(2, 3) + 0.2, WT(2, 12), WT(2, 12) + 0.3)
    g_sp = bump(t, WT(2, 15) - 0.1, WT(2, 15) + 0.2, WT(2, 21) + 0.3, WT(2, 21) + 0.6)
    g_hole = bump(t, WT(2, 21) - 0.1, WT(2, 21) + 0.2, L(2)[1] + 0.2, L(2)[1] + 0.5)
    clipped(p, [("rr", BOX1, 48)],
            lambda q: draw_plan(q, C_CLOSE, math.radians(th), pb, cut=True, handles=False,
                                glow_lip=g_lip, glow_spring=g_sp, glow_hole=g_hole, labels=prog(t, 10.0, 10.4),
                                glow_bevel=bump(t, WT(2, 7), WT(2, 7) + 0.2, WT(2, 12), WT(2, 12) + 0.3)))
    kl = bump(t, 8.3, 8.5, 9.6, 9.9)
    if kl > 0: label(p, 560, 475, "CUT-AWAY · SEEN FROM ABOVE", 26, mix(PANEL, MUTED, kl))
    pill(p, 887, 540, "RAMP", bump(t, WT(2, 7), WT(2, 7) + 0.3, WT(2, 13), WT(2, 13) + 0.3), bg=YEL, size=42)
    pill(p, 270, 1120, "SPRING", g_sp, bg=YEL, size=40)
    pill(p, 887, 930, "HOLE", g_hole, bg=YEL, size=42)
    t_sn = snap_time(S1_A[0] + 2, S1_A[1] + 0.3, s1_theta)
    pill(p, 887, 800, "CLICK!", bump(t, t_sn, t_sn + 0.2, t_sn + 1.0, t_sn + 1.2), bg=YEL, size=40)
    # second pass at real speed
    if S1_REW[0] - 0.05 < t < S1_REW[1] + 0.2:
        pill(p, 887, 540, "REWIND", bump(t, S1_REW[0] - 0.05, S1_REW[0] + 0.15, S1_REW[1], S1_REW[1] + 0.2), bg=WHITE, size=34)
    k_w = bump(t, WT(3, 0), WT(3, 0) + 0.3, WT(3, 6), WT(3, 6) + 0.3)
    pill(p, 300, 520, "WATCH YOURS!", k_w, bg=WHITE, size=40)
    t_sn2 = snap_time(S1_B[0] + 0.2, S1_B[1] + 0.3, s1_theta)
    pill(p, 887, 700, "DUCKS IN", bump(t, WT(3, 8), WT(3, 8) + 0.25, t_sn2 - 0.05, t_sn2 + 0.1), bg=ORANGE, size=34)
    pill(p, 887, 700, "POPS OUT", prog(t, t_sn2, t_sn2 + 0.2), bg=GREEN, size=34)
    early_asks(p, t)

# ---------------- scene 2: side by side: shutting (slant leads) vs pulling (flat catches) ----------------
BOX_L, BOX_R = [70, 500, 530, 1140], [550, 500, 1010, 1140]
C_L, C_R = Cam(300, 820, -2, 8, 6.4), Cam(780, 820, -2, 8, 6.4)
S2_CLOSE = (20.3, WT(4, 8))
TUGS = [WT(4, 14) + 0.02, WT(4, 14) + 0.42, WT(4, 14) + 0.82, WT(4, 18) + 0.4]

def s2_theta_l(t):
    return 5.0 * (1 - prog(t, S2_CLOSE[0], S2_CLOSE[1]))

def s2_theta_r(t):
    th = 0.0
    for t0 in TUGS:
        th = max(th, 0.14 * bump(t, t0, t0 + 0.1, t0 + 0.16, t0 + 0.3))
    return th

@V.scene(4)
def compare(p, t, L):
    a4, e4 = L(4)
    thl, thr = s2_theta_l(t), s2_theta_r(t)
    pbl, pbr = p_allowed(math.radians(thl)), p_allowed(math.radians(thr))
    with p.flat():
        p.rr(BOX_L, 40, fill=PANEL, outline=SLATE_L, width=4)
        p.rr(BOX_R, 40, fill=PANEL, outline=SLATE_L, width=4)
    gbv = prog(t, WT(4, 1) - 0.1, WT(4, 1) + 0.2)
    gfl = prog(t, WT(4, 12) - 0.1, WT(4, 12) + 0.2)

    clipped(p, [("rr", BOX_L, 40)], lambda q: draw_plan(q, C_L, math.radians(thl), pbl, handles=False, glow_bevel=gbv, labels=1.0))
    clipped(p, [("rr", BOX_R, 40)], lambda q: draw_plan(q, C_R, math.radians(thr), pbr, handles=False, glow_flat=gfl, labels=1.0))
    pill(p, 300, 460, "SHUTTING", prog(t, a4 - 0.3, a4), bg=WHITE, size=38)
    pill(p, 780, 460, "PULLING", prog(t, a4 - 0.2, a4 + 0.1), bg=WHITE, size=38)
    # direction arrows
    k_sh = bump(t, a4, a4 + 0.3, S2_CLOSE[1], S2_CLOSE[1] + 0.3)
    if k_sh > 0:
        u = (t * 1.4) % 1.0
        y0 = 560 + 30 * u
        p.arrow((150, y0), (150, y0 + 110 * k_sh), YEL, width=12, head=32)
    pill(p, 300, 1085, "SLANT LEADS", bump(t, WT(4, 1), WT(4, 1) + 0.3, e4 + 0.5, e4 + 0.8), bg=YEL, size=36)
    tick(p, 470, 570, 30, prog(t, S2_CLOSE[1] + 0.05, S2_CLOSE[1] + 0.3))
    k_pull = bump(t, TUGS[0] - 0.15, TUGS[0], e4 + 0.3, e4 + 0.6)
    if k_pull > 0:
        u = (t * 2.5) % 1.0
        y0 = 1000 - 20 * u
        p.arrow((640, y0), (640, y0 - 110 * k_pull), RED, width=12, head=32)
    # spark where the flat side hits the plate
    sx, sy = C_R(GAP + 1, MORT[2])
    for t0 in TUGS:
        ks = bump(t, t0 + 0.08, t0 + 0.12, t0 + 0.2, t0 + 0.32)
        if ks > 0:
            for j in range(6):
                a = math.radians(-160 + j * 26)
                p.line([(sx + 10 * math.cos(a), sy + 10 * math.sin(a)), (sx + 40 * ks * math.cos(a), sy + 40 * ks * math.sin(a))], ORANGE, 5)
    pill(p, 780, 1085, "FLAT SIDE CATCHES", bump(t, WT(4, 12), WT(4, 12) + 0.3, e4 + 0.5, e4 + 0.8), bg=YEL, size=34)
    tick(p, 950, 570, 30, prog(t, TUGS[2] + 0.4, TUGS[2] + 0.7))

# ---------------- scene 3: front view, X-ray: the handle turns a spindle that drags the latch in ----------------
JX = 880
ROSE = (640, 770)

def s3_angle(t):
    a = 12 * eio(prog(t, WT(5, 4) - 0.1, WT(5, 6) + 0.2))
    a += 6 * eio(prog(t, WT(5, 8), WT(5, 13)))
    a += 17 * eio(prog(t, WT(5, 15) - 0.1, WT(5, 19) + 0.1))
    return a

@V.scene(5)
def handle(p, t, L):
    a5, e5 = L(5)
    ang = s3_angle(t)
    r_ret = 48 * ang / 35
    phi = 0.0
    XH = -320
    X = lambda x: XH + (x - XH) * math.cos(phi)
    # frame and strike plate
    with p.flat():
        p.rect([JX, 420, 1010, 1150], fill=FRAME_C, outline=FRAME_D, width=3)
        p.rect([JX + 50, 420, 1010, 1150], fill=(214, 178, 128))
        p.rect([JX - 6, 690, JX + 8, 850], fill=METAL, outline=METAL_D, width=3)
        p.rect([JX - 6, 744, JX + 66, 796], fill=HOLE_C)
        # door face
        ex = X(870)
        p.rect([60, 420, ex, 1150], fill=WOOD, outline=WOOD_D, width=4)
        for y0, y1 in ((470, 680), (860, 1160)):
            p.rr([X(130), y0, X(800), min(y1, 1110)], 10, outline=WOOD_D, width=5)
            p.rr([X(150), y0 + 20, X(780), min(y1, 1110) - 20], 8, outline=WOOD_G, width=3)
        p.rect([ex - 12, 700, ex, 840], fill=METAL_D)
        # X-ray latch body
        p.rr([X(590), 728, ex - 4, 812], 12, fill=XRAY, outline=(90, 120, 170), width=3)
    label(p, X(735), 708, "X-RAY", 24, (200, 215, 240))
    tip = ex + 48 - r_ret
    tail = tip - 150
    # spring pushing the bolt out
    zigzag(lambda x, y: (x, 770 + y), X(690), tail, 5, 13, mix(METAL, YEL, bump(t, a5 + 0.3, a5 + 0.6, WT(5, 4), WT(5, 4) + 0.3)), 5, p)
    p.rr([tail, 748, tip, 792], 6, fill=BRASS, outline=BRASS_D, width=3)
    if bump(t, WT(5, 15) - 0.1, WT(5, 15) + 0.2, e5, e5 + 0.3) > 0:
        p.line([(tail + 20, 770), (tip - 4, 770)], YEL, 6)
    # follower, spindle and drawbar
    fa = math.radians(90 + ang)
    lug = (ROSE[0] + 34 * math.cos(fa), ROSE[1] + 34 * math.sin(fa))
    p.line([lug, (tail + 10, 770)], METAL, 8)
    p.circle(ROSE[0], ROSE[1], 40, fill=(70, 80, 100), outline=METAL, width=4)
    p.circle(lug[0], lug[1], 9, fill=METAL)
    k_sp = bump(t, WT(5, 10) - 0.1, WT(5, 10) + 0.2, WT(5, 14), WT(5, 14) + 0.3)
    sq = 22
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    corners = [(ROSE[0] + dx * ca - dy * sa, ROSE[1] + dx * sa + dy * ca) for dx, dy in ((-sq, -sq), (sq, -sq), (sq, sq), (-sq, sq))]
    p.poly(corners, mix(METAL, YEL, max(0.35, k_sp)))
    p.line(corners + [corners[0]], INK, 3)
    # the lever handle in front
    la = math.radians(ang)
    ax, ay = ROSE[0] - 270 * math.cos(la), ROSE[1] + 270 * math.sin(la)
    nx, ny = -math.sin(la), -math.cos(la)
    hw = 22
    arm = [(ROSE[0] + nx * hw, ROSE[1] + ny * hw), (ax + nx * hw, ay + ny * hw), (ax - nx * hw, ay - ny * hw), (ROSE[0] - nx * hw, ROSE[1] - ny * hw)]
    arm = [(X(x), y) for x, y in arm]
    p.poly(arm, METAL)
    p.line(arm + [arm[0]], METAL_D, 4)
    p.circle(X(ax), ay, hw, fill=METAL, outline=METAL_D, width=4)
    p.circle(X(ROSE[0]), ROSE[1], 52, outline=METAL_D, width=4)
    k_h = bump(t, WT(5, 6) - 0.1, WT(5, 6) + 0.2, WT(5, 10) - 0.2, WT(5, 10))
    ring(p, X(ax), ay, 46, k_h, t)
    pill(p, X(ax) + 40, ay + 110, "HANDLE", k_h, bg=YEL, size=40)
    ring(p, X(ROSE[0]), ROSE[1], 36, k_sp, t)
    pill(p, X(ROSE[0]), 640, "SPINDLE", k_sp, bg=YEL, size=40)
    pill(p, X(ROSE[0]), 1000, "A SQUARE BAR THROUGH THE DOOR", k_sp, bg=WHITE, size=30)
    k_in = bump(t, WT(5, 15), WT(5, 15) + 0.25, e5 + 0.2, e5 + 0.4)
    if k_in > 0:
        p.arrow((ex + 40, 690), (ex - 90 * k_in, 690), YEL, width=12, head=32)
    pill(p, 640, 590, "LATCH BACK IN", prog(t, WT(5, 17), WT(5, 17) + 0.3), bg=GREEN, size=40)

# ---------------- scene 4: fitted the wrong way round, then turned round; doors hung either way ----------------
BOX4 = [80, 440, 1000, 1010]
C4 = Cam(540, 725, 0, -18, 5.0)
T4_IN = (32.6, 33.75)
B4 = [(33.75, 34.05, 34.3), (34.3, 34.5, 34.7)]       # bounces: (start, peak, end)
HANDLE4 = (WT(6, 9) - 0.05, WT(6, 9) + 0.35)          # bolt pulled in by the handle
CLOSE4 = (WT(6, 12), WT(6, 14))
REL4 = WT(6, 16)
REW4 = (38.75, 39.25)
FLIP4 = (WT(7, 7) - 0.05, WT(7, 8) + 0.25)
CLOSE4B = (FLIP4[1] + 0.1, WT(7, 12) - 0.1)
MIRROR4 = (WT(7, 13) - 0.1, WT(7, 15) + 0.1)

def s4_state(t):
    """(theta deg, bolt flip, manual retraction cap)."""
    f = -1.0 + 2.0 * eio(prog(t, FLIP4[0], FLIP4[1]))
    cap = PMAX
    if t < T4_IN[0]: th = 6.0
    elif t < T4_IN[1]: th = lerp(6.0, TH_WRONG, prog(t, T4_IN[0], T4_IN[1]) ** 1.5)
    elif t < B4[-1][2]:
        th = TH_WRONG
        for a, b, c in B4:
            amp = 1.4 if a == B4[0][0] else 0.6
            th = max(th, TH_WRONG + amp * math.sin(math.pi * prog(t, a, c)))
    elif t < CLOSE4[0]: th = TH_WRONG
    elif t < REW4[0]: th = TH_WRONG * (1 - eio(prog(t, CLOSE4[0], CLOSE4[1])))
    elif t < CLOSE4B[0]: th = 6.0 * eio(prog(t, REW4[0], REW4[1]))
    else: th = 6.0 * (1 - prog(t, CLOSE4B[0], CLOSE4B[1]))
    if HANDLE4[0] <= t < REL4:
        cap = PMAX * (1 - eio(prog(t, HANDLE4[0], HANDLE4[1])))
    if REW4[0] - 0.4 <= t < REW4[1] + 0.2:
        cap = PMAX * (1 - bump(t, REW4[0] - 0.4, REW4[0] - 0.2, REW4[1], REW4[1] + 0.2))
    return th, f, cap

def s4_theta(tt):
    return s4_state(tt)[0]

@V.scene(6, 7)
def reverse(p, t, L):
    a6, e6 = L(6); a7, e7 = L(7)
    th, f, cap = s4_state(t)
    if abs(f) < 0.05: f = 0.05 if f >= 0 else -0.05
    pb = min(cap, p_allowed(math.radians(th), f))
    m = eio(prog(t, MIRROR4[0], MIRROR4[1]))
    sx = C4.s * math.cos(math.pi * m)
    C = Cam(C4.cx, C4.cy, C4.fx, C4.fy, C4.s, sx=sx)
    with p.flat():
        p.rr(BOX4, 48, fill=PANEL, outline=SLATE_L, width=4)
    wrong = t < FLIP4[1]
    clipped(p, [("rr", BOX4, 48)],
            lambda q: draw_plan(q, C, math.radians(th), pb, f=f, cut=True, handles=False,
                                glow_bevel=bump(t, FLIP4[1], FLIP4[1] + 0.2, MIRROR4[0], MIRROR4[0] + 0.2),
                                glow_flat=bump(t, WT(6, 4), WT(6, 4) + 0.2, B4[-1][2] + 0.3, B4[-1][2] + 0.6)))
    # knocks: red cross where the flat face hits
    hx_, hy_ = C(12, -36)
    for tc in [T4_IN[1]] + [c for a, b, c in B4]:
        cross(p, hx_ + 40, hy_ - 20, 26, bump(t, tc, tc + 0.08, tc + 0.3, tc + 0.45), shake_t=t - tc)
    pill(p, 540, 1075, "WRONG WAY ROUND", bump(t, WT(6, 4), WT(6, 4) + 0.3, WT(6, 9) - 0.2, WT(6, 9)), bg=RED, fg=WHITE, size=42)
    pill(p, 500, 1075, "TURN THE HANDLE EVERY TIME", bump(t, WT(6, 9), WT(6, 9) + 0.3, e6, e6 + 0.3), bg=RED, fg=WHITE, size=36)
    # a small lever icon (front view) turning while the handle holds the bolt in
    k_hd = bump(t, HANDLE4[0] - 0.2, HANDLE4[0], REL4 + 0.3, REL4 + 0.5)
    if k_hd > 0:
        hcx, hcy = 955, 1075
        sc = 0.6 * eback(clamp(k_hd))
        tilt = math.radians(32) * bump(t, HANDLE4[0], HANDLE4[1], REL4, REL4 + 0.2)
        p.circle(hcx, hcy, 34 * sc, fill=METAL, outline=METAL_D, width=4)
        ex_, ey_ = hcx - 150 * sc * math.cos(tilt), hcy + 150 * sc * math.sin(tilt)
        p.line([(hcx, hcy), (ex_, ey_)], METAL_D, 30 * sc)
        p.line([(hcx, hcy), (ex_, ey_)], METAL, 22 * sc)
        p.circle(ex_, ey_, 15 * sc, fill=METAL)
    pill(p, 540, 1075, "REVERSIBLE", bump(t, WT(7, 3), WT(7, 3) + 0.3, WT(7, 7) - 0.2, WT(7, 7)), bg=YEL, size=44)
    k_tr = bump(t, WT(7, 7) - 0.1, WT(7, 7) + 0.2, MIRROR4[0] - 0.2, MIRROR4[0])
    pill(p, 540, 1075, "TURN IT ROUND", k_tr, bg=YEL, size=44)
    if k_tr > 0:
        bx, by = C(*door_xf(math.radians(th))(-14, BC))
        rr_ = 70
        a0 = 360 * eio(prog(t, FLIP4[0], FLIP4[1]))
        p.arc([bx - rr_, by - rr_, bx + rr_, by + rr_], -200 + a0 * 0.2, 40 + a0 * 0.2, YEL, 9)
    t_ok = snap_time(CLOSE4B[0] + 0.2, CLOSE4B[1] + 0.3, s4_theta)
    tick(p, 887, 540, 32, bump(t, t_ok, t_ok + 0.2, MIRROR4[0] - 0.2, MIRROR4[0]))
    k_ew = prog(t, MIRROR4[1] - 0.1, MIRROR4[1] + 0.2)
    pill(p, 540, 1075, "DOORS HUNG EITHER WAY", k_ew, bg=GREEN, size=40)
    tick(p, 887 if sx > 0 else 193, 540, 32, k_ew)

# ---------------- scene 5: front view, X-ray of the edge: the deadlatch plunger, then a deadbolt ----------------
SX = 712                                  # strike plate face
EX_OPEN, EX_SHUT = 470.0, 705.0
SHUT5 = (WT(8, 7) - 0.15, WT(8, 10) + 0.05)

def s5_ex(t):
    sway = 8 * math.sin(t * 2.2) * (1 - prog(t, SHUT5[0] - 0.3, SHUT5[0]))
    return lerp(EX_OPEN, EX_SHUT, prog(t, SHUT5[0], SHUT5[1]) ** 1.6) + sway

@V.scene(8, 9)
def plunger(p, t, L):
    a8, e8 = L(8); a9, e9 = L(9)
    ex = s5_ex(t)
    pP = clamp(SX - 1 - ex, 0, 40)
    pL = 85
    db = prog(t, a9 - 0.3, a9 + 0.1)                       # deadbolt part fades in
    dim = 1 - 0.55 * db
    # push-back test: latch shakes but stays
    k_pb = bump(t, WT(8, 24) - 0.1, WT(8, 24), e8 + 0.2, e8 + 0.4)
    shake = 4 * math.sin(t * 70) * k_pb
    with p.flat():
        p.rect([SX + 8, 420, 1010, 1150], fill=FRAME_C, outline=FRAME_D, width=3)
        p.rect([SX + 150, 420, 1010, 1150], fill=(214, 178, 128))
        p.rect([SX - 4, 560, SX + 14, 1110], fill=METAL, outline=METAL_D, width=3)
        p.rect([SX - 4, 776, SX + 110, 904], fill=HOLE_C)
        if db > 0:
            p.rect([SX - 4, 977, SX + 140, 1073], fill=mix(METAL, HOLE_C, db))
        p.rect([60, 420, ex, 1150], fill=WOOD, outline=WOOD_D, width=4)
        p.rect([ex - 14, 600, ex, 1080], fill=METAL_D)
        p.rr([ex - 380, 620, ex - 6, 920], 14, fill=XRAY, outline=(90, 120, 170), width=3)
    label(p, ex - 190, 602, "X-RAY", 24, (200, 215, 240))
    # latch bolt
    lc = mix(BRASS, (90, 80, 70), 1 - dim)
    p.rr([ex - 200 + pL + shake, 784, ex + pL + shake, 896], 8, fill=lc, outline=BRASS_D, width=3)
    # plunger (rounded tip)
    k_held = bump(t, WT(8, 13) - 0.1, WT(8, 13) + 0.2, e8 + 0.3, e8 + 0.6)
    pc = mix(mix(METAL, YEL, k_held), (70, 74, 84), 1 - dim)
    p.rr([ex - 150 + pP, 655, ex + pP, 709], 26, fill=pc, outline=METAL_D, width=3)
    # lock link from the plunger to the latch
    k_lock = bump(t, WT(8, 17) - 0.1, WT(8, 17) + 0.25, a9 - 0.2, a9 + 0.1)
    if k_lock > 0:
        x1_, x2_ = ex - 130, ex - 150
        p.line([(x1_, 709), (x2_, 784)], YEL, 14 * k_lock)
        lx, ly = ex - 265, 735
        s_ = 1.3 * eback(clamp(k_lock))
        p.rr([lx - 30 * s_, ly - 8 * s_, lx + 30 * s_, ly + 40 * s_], 8, fill=YEL)
        p.arc([lx - 20 * s_, ly - 34 * s_, lx + 20 * s_, ly + 6 * s_], 180, 360, YEL, 9 * s_)
        p.circle(lx, ly + 16 * s_, 6 * s_, fill=INK)
    # labels for the plunger line
    ring(p, ex + pP - 30, 682, 50, bump(t, WT(8, 6) - 0.1, WT(8, 6) + 0.2, WT(8, 7), WT(8, 7) + 0.2), t)
    pill(p, 300, 560, "PLUNGER", bump(t, WT(8, 6) - 0.1, WT(8, 6) + 0.2, WT(8, 13) - 0.3, WT(8, 13) - 0.1), bg=YEL, size=44)
    pill(p, 300, 960, "LATCH", bump(t, WT(8, 6), WT(8, 6) + 0.3, a9 - 0.3, a9), bg=WHITE, size=40)
    pill(p, 330, 560, "HELD IN BY THE PLATE", k_held, bg=YEL, size=36)
    pill(p, 300, 1040, "LATCH LOCKED", bump(t, WT(8, 17), WT(8, 17) + 0.3, a9 - 0.3, a9), bg=GREEN, size=40)
    if k_pb > 0:
        p.arrow((SX + 175, 840), (ex + pL + 8, 840), RED, width=14 * k_pb, head=36 * k_pb)
        pill(p, 300, 1110, "CAN'T BE PUSHED BACK", prog(t, WT(8, 24) + 0.2, WT(8, 24) + 0.5) * (1 - prog(t, a9 - 0.3, a9)), bg=GREEN, size=34)
    # ---- the deadbolt ----
    if db > 0:
        q = 115 * eio(prog(t, WT(9, 11), WT(9, 13) + 0.2))
        with p.flat():
            p.rr([ex - 380, 945, ex - 6, 1105], 14, fill=XRAY, outline=(90, 120, 170), width=3)
        p.rect([ex - 200 + q, 985, ex + q, 1065], fill=METAL, outline=METAL_D, width=3)
        # thumb turn on the door face
        tr = math.radians(90) * eio(prog(t, WT(9, 11), WT(9, 13) + 0.2))
        tx, ty = ex - 280, 1025
        p.circle(tx, ty, 54 * db, fill=METAL, outline=METAL_D, width=4)
        w_, h_ = 16 * db, 46 * db
        cs, sn = math.cos(tr), math.sin(tr)
        bar = [(tx + dx * cs - dy * sn, ty + dx * sn + dy * cs) for dx, dy in ((-w_, -h_), (w_, -h_), (w_, h_), (-w_, h_))]
        p.poly(bar, METAL_D)
        ring(p, tx, ty, 62, bump(t, WT(9, 17) - 0.1, WT(9, 17) + 0.2, e9 + 0.2, e9 + 0.4), t)
        # seen from above: latch wedge vs square deadbolt
        kc = bump(t, a9, a9 + 0.3, WT(9, 8), WT(9, 8) + 0.3)
        if kc > 0:
            sc = eback(clamp(kc))
            cx, cy = 400, 520
            p.rr([cx - 290 * sc, cy - 90 * sc, cx + 290 * sc, cy + 90 * sc], 24 * sc, fill=PANEL, outline=SLATE_L, width=4)
            if sc > 0.6:
                label(p, cx, cy - 62, "SEEN FROM ABOVE", 22)
                # wedge latch
                wx, wy = cx - 150, cy + 10
                p.poly([(wx - 80, wy - 26), (wx + 30, wy - 26), (wx + 30, wy - 16), (wx - 20, wy + 26), (wx - 80, wy + 26)], BRASS)
                label(p, wx - 25, wy + 52, "LATCH", 22, WHITE)
                # square deadbolt
                dx_, dy_ = cx + 150, cy + 10
                p.rect([dx_ - 70, dy_ - 26, dx_ + 40, dy_ + 26], fill=METAL, outline=METAL_D, width=3)
                label(p, dx_ - 15, wy + 52, "DEADBOLT", 22, WHITE)
                p.text((cx, cy + 8), "≠", f2("dm", 54), YEL)
        pill(p, 300, 700, "NO SLANT", bump(t, WT(9, 4) - 0.1, WT(9, 4) + 0.2, e9 + 0.2, e9 + 0.4), bg=WHITE, size=38)
        pill(p, 300, 780, "NO SPRING", bump(t, WT(9, 7) - 0.1, WT(9, 7) + 0.2, e9 + 0.2, e9 + 0.4), bg=WHITE, size=38)
        pill(p, 300, 1110, "TURN A KEY", bump(t, WT(9, 13) - 0.1, WT(9, 13) + 0.2, WT(9, 17) - 0.2, WT(9, 17)), bg=YEL, size=38)
        pill(p, 300, 1110, "...OR THE KNOB", prog(t, WT(9, 17) - 0.1, WT(9, 17) + 0.2), bg=YEL, size=38)

# ---------------- scene 6: comment ask + follow ----------------
FR = (330, 500, 750, 1080)        # door opening (front view)

def s6_phi(t):
    a10, _ = V.L(10)
    t1 = a10 + 0.55
    if t < a10: return 55.0
    if t < t1: return 55.0 * (1 - prog(t, a10, t1) ** 2)
    k = prog(t, t1, t1 + 0.45)
    return 13.0 * math.sin(math.pi * 0.5 * k) + 3 * math.sin((t - t1) * 9) * math.exp(-(t - t1) * 3) * (k >= 1)

def front_door(p, phi_deg, dy=0.0, t=0.0):
    x0, y0, x1, y1 = FR
    y0 += dy; y1 += dy
    with p.flat():
        p.rect([x0 - 34, y0 - 34, x1 + 34, y1], fill=FRAME_C, outline=FRAME_D, width=4)
        p.rect([x0, y0, x1, y1], fill=(10, 14, 24))
    w = (x1 - x0) * math.cos(math.radians(phi_deg))
    shade = clamp(phi_deg / 60)
    col = mix(WOOD, WOOD_D, shade * 0.7)
    p.rect([x0, y0, x0 + w, y1], fill=col, outline=WOOD_D, width=4)
    for yy0, yy1 in ((y0 + 40, y0 + 250), (y0 + 320, y1 - 40)):
        p.rect([x0 + w * 0.12, yy0, x0 + w * 0.88, yy1], outline=mix(WOOD_D, WOOD, 0.2), width=5)
    p.circle(x0 + w * 0.86, (y0 + y1) / 2 + 10, 16, fill=METAL, outline=METAL_D, width=3)

@V.scene(10, 11)
def outro(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    gone = eio(prog(t, a11 - 0.25, a11 + 0.15))
    if gone < 1:
        dy = -1300 * gone
        front_door(p, s6_phi(t), dy, t)
        for j, (x, y) in enumerate([(200, 560), (880, 560), (885, 860)]):
            k = prog(t, WT(10, 7) + 0.15 * j, WT(10, 7) + 0.15 * j + 0.3)
            pill(p, x, y + dy + 8 * math.sin(t * 4 + j), "?", k, bg=YEL, size=64)
        kc = prog(t, WT(10, 13) - 0.1, WT(10, 13) + 0.2)
        comment_bubble(p, 860, 1035 + dy, kc, t, sc0=0.5)
        pill(p, 470, 1120 + dy, "TELL ME IN THE COMMENTS", kc, bg=WHITE, size=38)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    if fk > 0:
        pill(p, 575, 560, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 560, fk, t, a11 + 0.05)
        p.text((540, 720), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 850), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        zs = eback(fk)
        if zs > 0.3:
            shut = eio(prog(t, a11 + 0.5, a11 + 1.1))
            th = 6.0 * (1 - shut)
            pb = p_allowed(math.radians(th))
            Cf = Cam(470, 1010, 6, 10, 3.2 * zs)
            clipped(p, [("rr", [300, 930, 700, 1110], 30)],
                    lambda q: draw_plan(q, Cf, math.radians(th), pb, handles=False))
        tick(p, 760, 1020, 30, prog(t, a11 + 1.2, a11 + 1.5))

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    out = [(0.1, "whoosh"), (0.15, "pop"), (T_SHUT0, "knock"), (T_SHUT0 + 0.01, "click"), (0.5, "pop"), (1.75, "pop"), (1.9, "ding"),
           (REW0[0], "whoosh"), (REW0[0] + 0.05, "pop"), (WT(1, 6), "pop"), (WT(1, 9), "pop"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out.append((snap_time(SLOW0[0] + 1, SLOW0[1] + 0.2, s0_theta), "click"))
    t1 = snap_time(S1_A[0] + 2, S1_A[1] + 0.3, s1_theta)
    t2 = snap_time(S1_B[0] + 0.2, S1_B[1] + 0.3, s1_theta)
    out += [(WT(2, 7), "pop"), (WT(2, 15), "pop"), (t1, "click"), (t1 + 0.1, "ding"), (WT(2, 21), "pop"),
            (S1_REW[0], "whoosh"), (WT(3, 0), "pop"), (WT(3, 8), "pop"), (t2, "click")]
    out += [(S2_CLOSE[1], "click"), (WT(4, 12), "pop")] + [(t0 + 0.1, "knock") for t0 in TUGS] + [(TUGS[2] + 0.4, "ding")]
    out += [(WT(5, 4), "tick"), (WT(5, 6), "pop"), (WT(5, 10), "pop"), (WT(5, 15), "tick"), (WT(5, 17), "pop")]
    out += [(T4_IN[1], "knock")] + [(c, "knock") for a, b, c in B4] + [(WT(6, 4), "pop"), (HANDLE4[0], "tick"), (REL4, "click"),
            (REW4[0], "whoosh"), (WT(7, 3), "pop"), (FLIP4[0], "whoosh"), (FLIP4[1], "pop")]
    out.append((snap_time(CLOSE4B[0] + 0.2, CLOSE4B[1] + 0.3, s4_theta), "click"))
    out += [(MIRROR4[0], "whoosh"), (MIRROR4[1], "ding")]
    out += [(WT(8, 6), "pop"), (SHUT5[1], "knock"), (WT(8, 13), "pop"), (WT(8, 17), "thud"), (WT(8, 24), "thud"),
            (WT(8, 24) + 0.5, "ding")]
    a9, _ = L(9)
    out += [(a9 + 0.05, "pop"), (WT(9, 4), "pop"), (WT(9, 7), "pop"), (WT(9, 11), "tick"), (WT(9, 11) + 0.25, "tick"),
            (WT(9, 13) + 0.2, "thud"), (WT(9, 17), "pop")]
    a10, _ = L(10); a11, _ = L(11)
    out += [(a10 + 0.55, "knock"), (a10 + 0.6, "boing"), (WT(10, 7), "pop"), (WT(10, 13), "pop"), (a11 + 0.05, "pop"),
            (a11 + 1.1, "click"), (a11 + 1.2, "ding")]
    return out


if __name__ == "__main__":
    V.main()
