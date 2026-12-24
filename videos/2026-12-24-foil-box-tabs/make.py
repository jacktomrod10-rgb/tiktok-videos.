"""Episode 61 (long): What are the tabs on a foil box for? Posts 19:00 on 24 Dec 2026.
    python3 -I videos/2026-12-24-foil-box-tabs/make.py tts | stills ... | render videos/2026-12-24-foil-box-tabs.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "foil-box-tabs", episode=61, title="What are the *tabs* on a foil box for?", music="pluck",
    lines=[
        "Your foil box has a secret lock on each end.",
        "Push in the little tabs on the ends, and the roll can't jump out when you tear off a sheet.",
        "Look for a small perforated flap at each end. Some boxes even print instructions right next to it.",
        "Without them, the roll just sits loose in the box, so one hard tug can drag the whole roll out.",
        "Pressed in, each tab pokes into the end of the cardboard tube and holds it in place, while the roll still turns.",
        "Reynolds, the American foil maker, calls them end locks. It started adding them in nineteen ninety-five, and admits they're somewhat of a hidden feature.",
        "Plenty of cling film boxes have them too, often marked press in.",
        "One more secret: foil's last trip through the rollers is two sheets at a time.",
        "The sides touching the polished steel rollers come out shiny. The sides touching each other stay dull.",
        "Reynolds says both sides do the same job, unless it's non-stick foil.",
        "Go and check your box. Has it got the tabs? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Your foil box has a *secret* *lock* on each end.",
        "Push in the little *tabs* on the ends, and the roll *can't* *jump* *out* when you tear off a sheet.",
        "Look for a small *perforated* *flap* at each end. Some boxes even print *instructions* right next to it.",
        "Without them, the roll just sits *loose* in the box, so one *hard* *tug* can drag the whole roll out.",
        "Pressed in, each tab pokes into the end of the *cardboard* *tube* and holds it in place, while the roll *still* *turns*.",
        "*Reynolds*, the American foil maker, calls them *end* *locks*. It started adding them in *1995*, and admits they're somewhat of a *hidden* *feature*.",
        "Plenty of *cling* *film* boxes have them too, often marked *PRESS* *IN*.",
        "One more secret: foil's last trip through the rollers is *two* *sheets* at a time.",
        "The sides touching the polished steel *rollers* come out *shiny*. The sides touching *each* *other* stay *dull*.",
        "Reynolds says both sides do the *same* *job*, unless it's *non-stick* foil.",
        "Go and *check* your box. Has it got the *tabs*? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

from PIL import ImageChops

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(61)
    if kind == "click":                     # a cardboard tab punching in
        n = int(0.07 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(5) / 5, "same")
        body = 0.5 * np.sin(2 * np.pi * (520 * np.exp(-tt * 40) + 180) * tt) * np.exp(-tt / 0.02)
        return 0.7 * (0.9 * hi * np.exp(-tt / 0.005) + body)
    if kind == "rip":                       # foil tearing against the teeth
        n = int(0.35 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(3) / 3, "same")
        grit = (rng.random(n) < 0.02) * rng.standard_normal(n) * 2.5
        return 0.3 * (hi * (0.6 + 0.4 * np.sin(2 * np.pi * 37 * tt)) + grit) * np.minimum(1, tt / 0.02) * np.exp(-tt / 0.16)
    if kind == "crinkle":                   # foil sheet being pulled
        n = int(0.5 * sr); tt = np.arange(n) / sr
        crack = (rng.random(n) < 0.012) * rng.standard_normal(n) * 3
        crack = crack - np.convolve(crack, np.ones(4) / 4, "same")
        return 0.25 * crack * np.minimum(1, tt / 0.05) * np.exp(-tt / 0.3)
    if kind == "tick":
        n = int(0.03 * sr); tt = np.arange(n) / sr
        return 0.3 * np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt / 0.004)
    if kind == "whirr":                     # rollers turning
        n = int(0.8 * sr); tt = np.arange(n) / sr
        f = 90 + 8 * np.sin(2 * np.pi * 3 * tt)
        return 0.25 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.minimum(1, tt / 0.15) * np.minimum(1, (0.8 - tt) / 0.3)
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

def padlock(p, cx, cy, k, col=YEL, sc=1.0):
    if k <= 0: return
    s = eback(clamp(k)) * sc
    p.arc([cx - 30 * s, cy - 70 * s, cx + 30 * s, cy - 10 * s], 180, 360, col, 12 * s)
    p.line([(cx - 30 * s, cy - 40 * s), (cx - 30 * s, cy - 14 * s)], col, 12 * s)
    p.line([(cx + 30 * s, cy - 40 * s), (cx + 30 * s, cy - 14 * s)], col, 12 * s)
    p.rr([cx - 46 * s, cy - 20 * s, cx + 46 * s, cy + 46 * s], 12 * s, fill=col)
    p.circle(cx, cy + 10 * s, 9 * s, fill=INK)
    p.line([(cx, cy + 12 * s), (cx, cy + 30 * s)], INK, 6 * s)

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

def clip_circle(p, cx, cy, r, fn, bg=None):
    """Draw fn(q, x0, y0) clipped to a circle: q is a Pen whose screen point (x, y) is at (x - x0, y - y0)."""
    x0, y0 = max(0, int(cx - r) - 2), max(0, int(cy - r) - 2)
    n = int(2 * r) + 4
    lay = Image.new("RGBA", (n * S, n * S), (0, 0, 0, 0))
    q = Pen(lay)
    q.circle(cx - x0, cy - y0, r, fill=bg or PANEL)
    fn(q, x0, y0)
    mask = Image.new("L", lay.size, 0)
    ImageDraw.Draw(mask).ellipse([(cx - r - x0) * S, (cy - r - y0) * S, (cx + r - x0) * S, (cy + r - y0) * S], fill=255)
    lay.putalpha(ImageChops.multiply(lay.getchannel("A"), mask))
    p.img.alpha_composite(lay, (x0 * S, y0 * S))

def lens_frame(p, cx, cy, r, handle=True, col=EDGE):
    if handle:
        p.line([(cx + r * 0.72, cy + r * 0.72), (cx + r * 1.2, cy + r * 1.2)], col, 22)
    p.circle(cx, cy, r, outline=col, width=12)
    p.circle(cx, cy, r - 6, outline=WHITE, width=3)

# ---------------- palette ----------------
BOXC, BOXC_D, BOXC_L = (34, 150, 140), (20, 100, 94), (96, 204, 190)
INSIDE = (112, 88, 66)
FOIL, FOIL_D, FOIL_L = (204, 212, 224), (136, 146, 164), (248, 250, 253)
CARD, CARD_D = (204, 152, 92), (140, 98, 56)
HOLE = (46, 36, 28)
TEETH = (176, 184, 198)
PANEL = (16, 26, 44)
CBOX, CBOX_D, CBOX_S = (238, 240, 246), (172, 180, 198), (232, 72, 110)
FILM, FILM_D = (176, 222, 242), (112, 170, 200)
STEEL, STEEL_D, STEEL_L = (186, 196, 212), (100, 110, 128), (236, 240, 246)
DULLC = (158, 164, 176)
SKY = (120, 190, 255)
FISH, FISH_D = (255, 150, 90), (200, 96, 50)

class Tr:
    """Pen wrapper: base-frame coordinates -> screen (ox + x*s, oy + y*s), minus a clip offset (dx, dy)."""
    def __init__(self, p, ox, oy, s=1.0, dx=0, dy=0):
        self.p, self.ox, self.oy, self.s = p, ox - dx, oy - dy, s
    def T(self, x, y): return (self.ox + x * self.s, self.oy + y * self.s)
    def line(self, pts, fill, width): self.p.line([self.T(*q) for q in pts], fill, max(1, width * self.s))
    def poly(self, pts, fill, outline=None): self.p.poly([self.T(*q) for q in pts], fill, outline)
    def circle(self, x, y, r, fill=None, outline=None, width=0):
        X, Y = self.T(x, y); self.p.circle(X, Y, r * self.s, fill=fill, outline=outline, width=width * self.s)
    def rr(self, box, r, fill=None, outline=None, width=0, shadow=False):
        x0, y0 = self.T(box[0], box[1]); x1, y1 = self.T(box[2], box[3])
        self.p.rr([x0, y0, x1, y1], r * self.s, fill=fill, outline=outline, width=width * self.s, shadow=shadow)
    def rect(self, box, fill=None, outline=None, width=0):
        x0, y0 = self.T(box[0], box[1]); x1, y1 = self.T(box[2], box[3])
        self.p.rect([x0, y0, x1, y1], fill=fill, outline=outline, width=width * self.s)
    def text(self, xy, s_, size, fill, kind="dm"):
        X, Y = self.T(*xy); self.p.text((X, Y), s_, f2(kind, max(6, int(size * self.s))), fill)

# ---------------- the box, front cut-away (base frame: floor at y=0, box from x=-HW to HW) ----------------
HW, WTK, BH, LH = 320, 16, 200, 110
RX, RR = 300, 84
RCY = -WTK - RR            # roll centre
CO, CI = 28, 18            # cardboard tube: outer and inner radius
WX = HW - WTK / 2          # middle of each end wall
HY = RCY + CI              # tab hinge, level with the bottom of the tube's hole
TL = 48                    # tab length
TAB_A = math.radians(62)

def tab_tip(sg, k):
    a = TAB_A * clamp(k)
    return (sg * WX - sg * TL * math.sin(a), HY - TL * math.cos(a))

def draw_box(tr, tabs=(0.0, 0.0), glow=(0.0, 0.0), roll_dy=0.0, roll_dx=0.0, spin=0.0, sheet=0.0, tear=0.0,
             pal=None, film=False, lid=True, core_glow=0.0, t=0.0, stub=26.0):
    bc, bd, bl = pal or (BOXC, BOXC_D, BOXC_L)
    rc, rd, rl = (FILM, FILM_D, (226, 244, 252)) if film else (FOIL, FOIL_D, FOIL_L)
    if lid:                                   # open lid leaning back, cutting teeth along its edge
        tr.rect([-HW, -BH - LH, HW, -BH], fill=bd)
        n = 30
        pts = [(-HW, -BH - LH + 6)]
        for i in range(n):
            x = -HW + 2 * HW * i / n
            pts += [(x, -BH - LH), (x + HW / n, -BH - LH - 12)]
        pts += [(HW, -BH - LH), (HW, -BH - LH + 6)]
        tr.poly(pts, TEETH)
    tr.rect([-HW, -BH, HW, 0], fill=INSIDE)
    tr.rect([-HW, -WTK, HW, 0], fill=bc)
    for sg in (-1, 1):
        k = tabs[0] if sg < 0 else tabs[1]
        xa, xb = sorted((sg * (HW - WTK), sg * HW))
        tr.rect([xa, -BH, xb, HY - TL], fill=bc)
        tr.rect([xa, HY, xb, 0], fill=bc)
        if k > 0.02:
            tr.rect([xa, HY - TL, xb, HY], fill=HOLE)
    # the roll (cut away along its middle to show the cardboard tube)
    cy, cx = RCY + roll_dy, roll_dx
    tr.rr([cx - RX, cy - RR, cx + RX, cy + RR], 14, fill=rc, outline=rd, width=4)
    for j in range(10):
        th = 2 * math.pi * (j / 10 + spin)
        sv = math.sin(th)
        if sv > 0.08:
            yy = cy - RR * math.cos(th) * 0.9
            tr.line([(cx - RX + 12, yy), (cx + RX - 12, yy)], rl if j % 2 else rd, 2 + 4 * sv)
    tube = mix(CARD, YEL, core_glow)
    tr.rect([cx - RX, cy - CO, cx + RX, cy + CO], fill=tube)
    tr.rect([cx - RX, cy - CI, cx + RX, cy + CI], fill=HOLE)
    if core_glow > 0:
        tr.rect([cx - RX, cy - CO, cx + RX, cy + CO], outline=YEL, width=4 * clamp(core_glow))
    # the pulled sheet
    if sheet > 0:
        top, bot = cy - RR - sheet, cy - RR + 14
        x0, x1 = cx - RX + 8, cx + RX - 8
        cut = -BH - 8
        if tear > 0:
            # what stays: a short stub with a torn edge; the torn piece flies off
            st = cy - RR - stub
            pts = [(x0, bot), (x0, st)]
            for i in range(24):
                pts.append((x0 + (x1 - x0) * (i + 0.5) / 24, st - (8 if i % 2 else 0)))
            pts += [(x1, st), (x1, bot)]
            tr.poly(pts, rl)
            if tear < 1:
                up = 110 * eo(tear)
                sc = 1 - 0.6 * eo(tear)
                mx, my = cx, (top + cut) / 2 - up
                hw_, hh = (x1 - x0) / 2 * sc, (cut - top) / 2 * sc
                piece = [(mx - hw_, my - hh), (mx + hw_, my - hh)]
                for i in range(24, -1, -1):
                    piece.append((mx - hw_ + 2 * hw_ * i / 24, my + hh + (8 * sc if i % 2 else 0)))
                tr.poly(piece, rl)
                for i in range(3):
                    yy = my - hh + (i + 1) * 2 * hh / 4
                    tr.line([(mx - hw_ * 0.8, yy), (mx + hw_ * 0.8, yy + 10 * sc)], rd, 2)
        else:
            tr.rect([x0, top, x1, bot], fill=rl, outline=rd, width=3)
            for i in range(4):
                yy = top + (i + 0.6) * (bot - top) / 4.5
                tr.line([(x0 + 30, yy), (x1 - 40, yy + 12)], rc, 2)
    # the tabs (drawn last so their tips show inside the tube's hole)
    for sg in (-1, 1):
        k = tabs[0] if sg < 0 else tabs[1]
        g = glow[0] if sg < 0 else glow[1]
        tip = tab_tip(sg, k)
        tr.line([(sg * WX, HY), tip], mix(bl, YEL, g), 13)

def end_face(tr, pushed=0.0, perf=1.0, text_k=0.0, text="PRESS HERE", pal=None, glow=0.0, t=0.0, tcol=WHITE, tsize=30):
    """The end of the box seen face-on (base frame: centre of the flap at (0, 0))."""
    bc, bd, bl = pal or (BOXC, BOXC_D, BOXC_L)
    tr.rr([-120, -112, 120, 98], 10, fill=bc)
    tr.rect([-120, -112, 120, -100], fill=bd)
    # the flap: rounded top, hinge at the bottom
    hw, top, hinge = 30, -30, 28
    u = [(-hw, hinge), (-hw, top + hw)]
    for i in range(13):
        a = math.pi + math.pi * i / 12
        u.append((hw * math.cos(a), top + hw + hw * math.sin(a)))
    u += [(hw, hinge)]
    pk = clamp(pushed)
    if pk > 0:
        tr.poly(u, HOLE)
        # the flap, folded in (foreshortened towards its hinge)
        f = [(x, hinge - (hinge - y) * (1 - 0.75 * pk)) for x, y in u]
        tr.poly(f, mix(bc, YEL, glow) if glow > 0 else bd)
    else:
        tr.poly(u, mix(bc, YEL, glow))
    # perforation dots around the U (not along the hinge)
    m = int(len(u) * 3 * clamp(perf))
    path = u
    for j in range(m):
        x, y = path_point(path, j / (len(u) * 3))
        tr.circle(x, y, 3.2, fill=WHITE)
    if text_k > 0:
        tr.text((0, 66), text, int(tsize * eback(clamp(text_k))) + 1, tcol, kind="anton")
        darrow(tr.p, tr.T(0, 48), tr.T(0, hinge + 6), tcol, w=4 * tr.s, head=12 * tr.s, k=prog(text_k, 0.4, 1.0))

def tug_arrow(p, x, y, k, col=WHITE, txt="TUG", bg=WHITE, fg=INK, size=34, shake=0.0, t=0.0):
    if k <= 0: return
    nud = shake * math.sin(t * 40)
    darrow(p, (x + nud, y + 20), (x + nud, y - 70), col, w=14, head=36, k=k)
    pill(p, x + 120, y - 30, txt, k, bg=bg, fg=fg, size=size)

# ---------------- asks (comment + follow), top slot ----------------
TOP = 360
ASK = (4.4, 8.4)
FOLLOW = (8.9, 12.8)
QTEXT = "GOT THE TABS ON YOURS?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.34)
        pill(p, 575, TOP, QTEXT, kq, bg=WHITE, size=34)
    kf_ = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf_ > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf_, bg=WHITE, size=34)
        plus_button(p, 112, TOP, kf_, t, FOLLOW[0])

# ---------------- scene 0: the roll escapes; the secret lock; push the tabs and it stays; the flap up close ----------------
B0 = (540, 1090, 1.25)

def s0_state(t):
    """(roll_dy, sheet, spin, tabs, tear) for scene 0."""
    # hook: a tug drags the roll out, then it drops back
    roll_dy = kf(t, [(0.0, 0), (0.42, 0), (0.92, -260, "o"), (1.2, -260), (1.55, 0, "in")])
    sheet = kf(t, [(0.0, 0), (0.12, 0), (0.48, 100, "o"), (1.2, 100), (1.55, 0, "io")])
    # line 1: tabs in, a second tug: the roll turns but stays
    t1, t2 = 5.9, 6.9
    sheet += kf(t, [(0.0, 0), (t1, 0), (t2, 240, "io"), (7.55, 262, "o")])
    lift = -7 * bump(t, 6.0, 6.2, 6.7, 6.9) + (-4 * math.sin(t * 30) * bump(t, 6.0, 6.1, 6.8, 6.9))
    roll_dy += lift
    pull2 = max(0.0, sheet - (150 if t < 1.55 else 0)) if t >= t1 else 0.0
    spin = kf(t, [(0.0, 0), (t1, 0), (t2, 240 / (2 * math.pi * RR), "io"), (7.55, 262 / (2 * math.pi * RR), "o")])
    tab = eback(prog(t, 3.92, 4.3))
    tear = prog(t, 7.6, 8.4) if t >= 7.6 else 0.0
    return roll_dy, sheet, spin, tab, tear

@V.scene(0, 2)
def hook(p, t, L):
    ox, oy, s = B0
    pop = eback(prog(t, 0.0, 0.25))
    tr = Tr(p, ox, oy + (1 - pop) * 40, s * (0.85 + 0.15 * pop))
    roll_dy, sheet, spin, tab, tear = s0_state(t)
    glow = clamp(prog(t, 1.3, 1.6) * (1 - prog(t, 8.6, 9.0)) + bump(t, WT(2, 7) - 0.1, WT(2, 7) + 0.15, WT(2, 9) - 0.2, WT(2, 9) + 0.1))
    draw_box(tr, tabs=(tab, tab), glow=(glow, glow), roll_dy=roll_dy, spin=spin, sheet=sheet, tear=tear, t=t)
    # hook: the roll escapes
    rt = tr.T(0, RCY + roll_dy - RR - sheet)
    k_tug1 = bump(t, 0.08, 0.2, 1.1, 1.3)
    tug_arrow(p, rt[0], rt[1] - 10, k_tug1, t=t)
    k_esc = bump(t, 0.8, 0.95, 1.4, 1.6)
    if k_esc > 0:
        pill(p, 560, 790, "ROLL ESCAPES!", k_esc, bg=RED, fg=WHITE, size=40)
        cross(p, 300, 790, 34, k_esc, shake_t=t - 0.8)
    # the secret lock on each end
    tpL, tpR = tr.T(-WX, HY - TL / 2), tr.T(WX, HY - TL / 2)
    k_lock = bump(t, WT(0, 6) - 0.15, WT(0, 6) + 0.15, 3.35, 3.6)
    for q in (tpL, tpR):
        ring(p, q[0], q[1], 44, max(k_lock, bump(t, WT(2, 7) - 0.1, WT(2, 7) + 0.15, WT(2, 9) - 0.2, WT(2, 9) + 0.1)), t, w=7)
    pill(p, 540, 630, "SECRET LOCK", k_lock, bg=YEL, size=46)
    k_each = bump(t, WT(0, 8) - 0.1, WT(0, 8) + 0.2, 3.35, 3.6)
    for q in (tpL, tpR):
        dashed(p, (540 + (q[0] - 540) * 0.32, 668), (q[0] + (40 if q[0] < 540 else -40), q[1] - 46), YEL, w=5, k=k_each)
    # line 1: push the tabs in
    k_push = bump(t, WT(1, 0) - 0.1, WT(1, 0) + 0.15, WT(1, 7) - 0.2, WT(1, 7) + 0.05)
    if k_push > 0:
        inn = eo(prog(t, 3.5, 3.95)) * (1 - prog(t, 4.45, 4.8))
        for sg, q in ((-1, tpL), (1, tpR)):
            xa = q[0] + sg * (lerp(70, 22, inn))
            darrow(p, (xa + sg * 45, q[1] + 22), (xa, q[1] + 22), WHITE, w=16, head=30, k=k_push)
        pill(p, 170, 630, "PUSH", k_push, bg=WHITE, size=40)
        pill(p, 910, 630, "PUSH", k_push, bg=WHITE, size=40)
    k_tabs = bump(t, WT(1, 4) - 0.1, WT(1, 4) + 0.15, WT(1, 8), WT(1, 8) + 0.25)
    pill(p, 540, 630, "TABS IN", k_tabs, bg=YEL, size=44)
    k_pl = bump(t, WT(1, 7) + 0.05, WT(1, 7) + 0.3, 8.6, 8.95)
    padlock(p, 200, 650, k_pl, sc=0.75)
    padlock(p, 880, 650, k_pl, sc=0.75)
    # the second tug: the roll turns but stays put
    k_tug2 = bump(t, 5.85, 6.0, 7.5, 7.7)
    if k_tug2 > 0:
        tug_arrow(p, rt[0], rt[1] - 10, k_tug2, t=t)
    k_stay = bump(t, WT(1, 11) - 0.1, WT(1, 11) + 0.2, 8.6, 8.95)
    if k_stay > 0:
        pill(p, 540, 630, "STAYS PUT", k_stay, bg=GREEN, size=44)
        tick(p, 380, 630, 30, k_stay)
    k_rip = bump(t, 7.6, 7.75, 8.5, 8.8)
    pill(p, 800, 520, "RIP!", k_rip, bg=WHITE, size=44)
    # line 2: the flap up close
    a2 = L(2)[0]
    kl = eback(prog(t, a2 + 0.1, a2 + 0.45))
    if kl > 0.02:
        LX, LY, LRr = 745, 535, 140 * kl
        def lens_content(q, x0, y0):
            et = Tr(q, LX, LY + 4, 0.92, x0, y0)
            perf = prog(t, WT(2, 4) - 0.1, WT(2, 4) + 0.6)
            g = bump(t, WT(2, 5) - 0.1, WT(2, 5) + 0.15, WT(2, 9), WT(2, 9) + 0.3) * pulse(t, 0.6)
            end_face(et, pushed=1.0, perf=perf, text_k=prog(t, WT(2, 13) - 0.1, WT(2, 13) + 0.35), glow=g, t=t)
        clip_circle(p, LX, LY, LRr, lens_content)
        lens_frame(p, LX, LY, LRr, handle=False)
        label(p, LX, LY + LRr + 22, "END VIEW", 24, MUTED)
        dashed(p, (LX + LRr * 0.5, LY + LRr * 0.87), (tpR[0] - 16, tpR[1] - 36), YEL, w=4, k=prog(t, a2 + 0.3, a2 + 0.8))
    kpf = bump(t, WT(2, 4) - 0.1, WT(2, 4) + 0.15, WT(2, 9) - 0.2, WT(2, 9) + 0.1)
    pill(p, 300, 480, "PERFORATED", kpf, bg=WHITE, size=38)
    kfl = bump(t, WT(2, 5) - 0.1, WT(2, 5) + 0.15, WT(2, 9) - 0.2, WT(2, 9) + 0.1)
    pill(p, 300, 570, "FLAP", kfl, bg=YEL, size=42)
    kin = prog(t, WT(2, 13) - 0.1, WT(2, 13) + 0.2)
    pill(p, 300, 480, "INSTRUCTIONS", kin, bg=YEL, size=38)
    pill(p, 300, 570, "SOME BOXES", bump(t, WT(2, 9) - 0.1, WT(2, 9) + 0.2, 20, 21), bg=WHITE, size=36)
    early_asks(p, t)

# ---------------- scene 1: big close-up of one end: loose without it, held with it ----------------
ZX, ZY, ZR = 540, 760, 375
ZB = (760 - 312 * 2.0, 1000, 2.0)

def s1_state(t):
    a3, a4 = V.L(3)[0], V.L(4)[0]
    jig = bump(t, WT(3, 6) - 0.1, WT(3, 6) + 0.1, WT(3, 10), WT(3, 10) + 0.2)
    roll_dx = 6 * math.sin(t * 17) * jig
    roll_dy = -5 * abs(math.sin(t * 13)) * jig
    sheet = kf(t, [(0, 0), (WT(3, 12) - 0.1, 0), (WT(3, 13) + 0.2, 120, "o"), (21.3, 120), (21.75, 0, "io")])
    roll_dy += kf(t, [(0, 0), (WT(3, 13) + 0.1, 0), (WT(3, 19) + 0.05, -200, "o"), (21.3, -200), (21.75, 0, "in")])
    tab = eback(prog(t, WT(4, 1) + 0.1, WT(4, 3) + 0.05))
    # holds it in place: a tug that barely lifts it, then it turns as the sheet unrolls
    h0 = WT(4, 13) - 0.1
    sheet += kf(t, [(0, 0), (h0, 0), (h0 + 0.5, 70, "o")])
    lift = -5 * bump(t, h0, h0 + 0.2, h0 + 0.5, h0 + 0.7) - 3 * abs(math.sin(t * 28)) * bump(t, h0 + 0.05, h0 + 0.15, h0 + 0.5, h0 + 0.6)
    roll_dy += lift
    st0 = WT(4, 19) - 0.2
    more = kf(t, [(0, 0), (st0, 0), (st0 + 1.6, 330, "io")])
    sheet += more
    spin = (min(sheet, 70) * (1 if t > h0 else 0) + more) / (2 * math.pi * RR)
    return roll_dx, roll_dy, sheet, spin, tab

@V.scene(3, 4)
def closeup(p, t, L):
    a3, e3 = L(3)
    s0 = a3 - 0.3
    kz = eback(prog(t, s0, s0 + 0.4))
    roll_dx, roll_dy, sheet, spin, tab = s1_state(t)
    cg = bump(t, WT(4, 10) - 0.1, WT(4, 10) + 0.2, WT(4, 17), WT(4, 17) + 0.3)
    ox, oy, s = ZB
    def content(q, x0, y0):
        tr = Tr(q, ox, oy, s, x0, y0)
        draw_box(tr, tabs=(tab, tab), glow=(0.0, max(bump(t, WT(4, 0), WT(4, 0) + 0.2, WT(4, 12), WT(4, 12) + 0.3), 0.0)),
                 roll_dy=roll_dy, roll_dx=roll_dx, spin=spin, sheet=sheet, lid=False, core_glow=cg, t=t)
    zr = ZR * max(0.05, kz)
    clip_circle(p, ZX, ZY, zr, content)
    lens_frame(p, ZX, ZY, zr, handle=False)
    tr = Tr(p, ox, oy, s)
    tab_mid = tr.T(WX, HY - TL / 2)
    MS = (540, 1072)          # main label slot, under the box
    SS = (710, 476)           # second slot, in the air above the box
    # line 3: without them, loose, a hard tug pulls it out
    k_wo = bump(t, WT(3, 0) - 0.1, WT(3, 0) + 0.15, WT(3, 6) - 0.1, WT(3, 6) + 0.15)
    if k_wo > 0:
        pill(p, *MS, "NO TABS", k_wo, bg=RED, fg=WHITE, size=42)
        cross(p, tab_mid[0], tab_mid[1], 30, k_wo, shake_t=t - WT(3, 0))
    k_lo = bump(t, WT(3, 6) - 0.1, WT(3, 6) + 0.15, WT(3, 12) - 0.1, WT(3, 12) + 0.1)
    if k_lo > 0:
        pill(p, *MS, "LOOSE", k_lo, bg=WHITE, size=44)
        c = tr.T(150, RCY + roll_dy)
        for sg in (-1, 1):
            darrow(p, (c[0], c[1]), (c[0] + sg * 80, c[1]), WHITE, w=9, head=24, k=k_lo)
    k_ht = bump(t, WT(3, 12) - 0.1, WT(3, 12) + 0.15, 21.1, 21.35)
    tug_arrow(p, 330, 560, k_ht, col=RED, txt="HARD TUG", bg=RED, fg=WHITE, size=34, shake=4, t=t)
    k_out = bump(t, WT(3, 19) - 0.05, WT(3, 19) + 0.15, 21.3, 21.6)
    pill(p, *MS, "OUT!", k_out, bg=RED, fg=WHITE, size=56)
    # line 4: pressed in, into the tube, held, still turns
    a4 = L(4)[0]
    k_pr = bump(t, a4 - 0.05, a4 + 0.15, WT(4, 3) - 0.1, WT(4, 3) + 0.1)
    if k_pr > 0:
        inn = eo(prog(t, a4, WT(4, 1) + 0.15)) * (1 - prog(t, WT(4, 3), WT(4, 3) + 0.3))
        xa = tab_mid[0] + lerp(110, 26, inn)
        darrow(p, (xa + 60, tab_mid[1] + 10), (xa, tab_mid[1] + 10), WHITE, w=16, head=34, k=k_pr)
        pill(p, *MS, "PRESSED IN", k_pr, bg=WHITE, size=42)
    tip = tr.T(*tab_tip(1, tab))
    k_tab = bump(t, WT(4, 3) - 0.1, WT(4, 3) + 0.15, WT(4, 10) - 0.1, WT(4, 10) + 0.15)
    if k_tab > 0:
        pill(p, *MS, "TAB", k_tab, bg=YEL, size=46)
        ring(p, tip[0], tip[1], 30, k_tab, t, w=6)
    k_in = bump(t, WT(4, 5) - 0.1, WT(4, 5) + 0.15, WT(4, 10) - 0.1, WT(4, 10) + 0.15)
    pill(p, 600, SS[1], "INTO THE TUBE", k_in, bg=WHITE, size=34)
    kcg = bump(t, WT(4, 10) - 0.1, WT(4, 10) + 0.15, WT(4, 13) - 0.1, WT(4, 13) + 0.15)
    pill(p, *MS, "CARDBOARD TUBE", kcg, bg=YEL, size=38)
    k_hd = bump(t, WT(4, 13) - 0.1, WT(4, 13) + 0.15, WT(4, 19) - 0.3, WT(4, 19) - 0.05)
    if k_hd > 0:
        tug_arrow(p, 330, 560, k_hd, txt="TUG", t=t)
        padlock(p, 600, 486, k_hd, sc=0.6)
        pill(p, *SS, "HELD", k_hd, bg=GREEN, size=40)
    k_st = prog(t, WT(4, 19) - 0.2, WT(4, 19) + 0.15)
    if k_st > 0:
        pill(p, *MS, "STILL TURNS", k_st, bg=GREEN, size=42)
        tick(p, 330, MS[1], 28, k_st)
        c = tr.T(150, RCY + roll_dy)
        r_ = 70 * eback(k_st)
        a0 = -t * 220
        p.arc([c[0] - r_, c[1] - r_, c[0] + r_, c[1] + r_], a0, a0 + 280, WHITE, 10)
        ang = math.radians(a0 + 280)
        hx, hy = c[0] + r_ * math.cos(ang), c[1] + r_ * math.sin(ang)
        tx, ty = -math.sin(ang), math.cos(ang)
        p.poly([(hx + tx * 24, hy + ty * 24), (hx - ty * 15, hy + tx * 15), (hx + ty * 15, hy - tx * 15)], WHITE)
        tug_arrow(p, 330, 560, bump(t, WT(4, 19) - 0.2, WT(4, 19) + 0.1, 28.0, 28.4), txt="PULL", t=t)

# ---------------- scene 2: Reynolds calls them end locks; since 1995; "somewhat of a hidden feature" ----------------
def us_flag(p, cx, cy, k, w=96):
    if k <= 0: return
    w *= eback(clamp(k)); h = w * 0.62
    x0, y0 = cx - w / 2, cy - h / 2
    with p.flat():
        p.rect([x0, y0, x0 + w, y0 + h], fill=WHITE)
        for i in range(7):
            yy = y0 + i * 2 * h / 13
            p.rect([x0, yy, x0 + w, yy + h / 13], fill=(214, 52, 64))
        p.rect([x0, y0, x0 + w * 0.42, y0 + h * 7 / 13], fill=(40, 62, 140))
        for i in range(3):
            for j in range(4):
                p.circle(x0 + w * 0.06 + j * w * 0.1, y0 + h * 0.08 + i * h * 0.16, max(1, w * 0.018), fill=WHITE)

@V.scene(5)
def reynolds(p, t, L):
    a5, e5 = L(5)
    kr = prog(t, WT(5, 0) - 0.1, WT(5, 0) + 0.2)
    pill(p, 540, 420, "REYNOLDS", kr, bg=WHITE, size=54)
    ka = prog(t, WT(5, 2) - 0.1, WT(5, 2) + 0.25)
    us_flag(p, 250, 505, ka, w=84)
    if ka > 0.3:
        label(p, 590, 505, "AMERICAN FOIL MAKER", int(34 * eback(ka)) + 1, WHITE)
    ke = eback(prog(t, WT(5, 7) - 0.1, WT(5, 7) + 0.25))
    if ke > 0:
        p.text((540, 640), "END LOCKS", f2("anton", int(132 * ke) + 1), YEL)
        bob = 8 * math.sin(t * 5)
        padlock(p, 130, 650 + bob, ke, sc=0.8)
        padlock(p, 950, 650 - bob, ke, sc=0.8)
    # the year, on a calendar card
    kc = eback(prog(t, WT(5, 9) - 0.1, WT(5, 9) + 0.3))
    if kc > 0.02:
        cx, cy, w, h = 300, 860, 360 * kc, 230 * kc
        p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 22 * kc, fill=WHITE, shadow=True)
        p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 60 * kc], 22 * kc, fill=RED)
        p.rect([cx - w / 2, cy - h / 2 + 34 * kc, cx + w / 2, cy - h / 2 + 60 * kc], fill=RED)
        for dx in (-0.25, 0.25):
            p.circle(cx + dx * w, cy - h / 2 + 4, 10 * kc, fill=STEEL_D)
        p.text((cx, cy - h / 2 + 31 * kc), "STARTED IN", f2("dm", int(28 * kc) + 1), WHITE)
        if t >= WT(5, 14) - 0.8:
            big_number(p, t, WT(5, 14) - 0.8, 1995, cx=cx, cy=cy + 34 * kc, size=118, start=1970, dur=0.8, fill=INK)
    # the box end with its flap clicking in and out
    kb = eback(prog(t, a5 - 0.25, a5 + 0.15))
    if kb > 0.02:
        ph = ((t - a5) % 1.6) / 1.6
        pushed = eio(prog(ph, 0.15, 0.3)) * (1 - eio(prog(ph, 0.75, 0.9)))
        mv = eio(prog(t, WT(5, 9) - 0.2, WT(5, 9) + 0.3))
        ex, ey, es = lerp(540, 770, mv), lerp(820, 850, mv), lerp(1.5, 1.05, mv) * kb
        end_face(Tr(p, ex, ey, es), pushed=pushed, perf=1.0, glow=0.6 * pushed, t=t)
        label(p, ex, ey + 135 * es / 1.05, "ON THE BOX", 26, MUTED)
    # the quote
    kq = eback(prog(t, WT(5, 16) - 0.1, WT(5, 16) + 0.3))
    if kq > 0.02:
        cx, cy, w, h = 540, 1072, 900 * kq, 128 * kq
        p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 26 * kq, fill=WHITE, shadow=True)
        hid = prog(t, WT(5, 21) - 0.1, WT(5, 21) + 0.15)
        fq = f2("anton", int(46 * kq) + 1)
        s1, s2 = "\u201cSOMEWHAT OF A ", "HIDDEN FEATURE\u201d"
        w1, w2 = fq.getlength(s1) / S, fq.getlength(s2) / S
        x0q = cx + 30 * kq - (w1 + w2) / 2
        p.text((x0q, cy - 12 * kq), s1, fq, INK, anchor="lm")
        p.text((x0q + w1, cy - 12 * kq), s2, fq, mix(INK, RED, hid), anchor="lm")
        p.text((cx, cy + 40 * kq), "REYNOLDS SPOKESWOMAN", f2("dm", int(22 * kq) + 1), STEEL_D)
        # a little eye that closes on "hidden"
        ex, ey = cx - 390 * kq, cy - 8 * kq
        op = 1 - 0.85 * hid
        p.ell([ex - 34 * kq, ey - 20 * kq * op - 2, ex + 34 * kq, ey + 20 * kq * op + 2], fill=INK)
        if op > 0.4:
            p.circle(ex, ey, 10 * kq * op, fill=WHITE)

# ---------------- scene 3: cling film boxes have them too ----------------
@V.scene(6)
def cling(p, t, L):
    a6 = L(6)[0]
    s0 = a6 - 0.3
    kf0 = eback(prog(t, s0, s0 + 0.35))
    if kf0 > 0.02:
        draw_box(Tr(p, 300, 640, 0.42 * kf0), tabs=(1, 1), glow=(0.7, 0.7), t=t, spin=t * 0.3)
        pill(p, 270, 700, "FOIL", kf0, bg=WHITE, size=34)
        tick(p, 360, 700, 24, kf0)
    kc = eback(prog(t, WT(6, 0) - 0.1, WT(6, 0) + 0.3))
    tc = eback(prog(t, WT(6, 5) - 0.1, WT(6, 6) + 0.05))
    g = prog(t, WT(6, 5) - 0.1, WT(6, 5) + 0.2)
    sh = kf(t, [(0, 0), (WT(6, 7) - 0.2, 0), (WT(6, 8) + 0.4, 170, "io"), (L(6)[1] + 0.3, 190, "o")])
    if kc > 0.02:
        tr = Tr(p, 540, 1090 + (1 - kc) * 40, 0.95 * kc)
        draw_box(tr, tabs=(tc, tc), glow=(g, g), pal=(CBOX, CBOX_D, CBOX_S), film=True, sheet=sh,
                 spin=sh / (2 * math.pi * RR), t=t)
        for sg in (-1, 1):
            q = tr.T(sg * WX, HY - TL / 2)
            ring(p, q[0], q[1], 40, bump(t, WT(6, 5) - 0.1, WT(6, 5) + 0.15, WT(6, 9), WT(6, 9) + 0.3), t, w=6)
    kcf = prog(t, WT(6, 2) - 0.1, WT(6, 2) + 0.2)
    pill(p, 520, 740, "CLING FILM", kcf, bg=SKY, size=40)
    tick(p, 700, 740, 28, prog(t, WT(6, 7) - 0.1, WT(6, 7) + 0.15))
    kl = eback(prog(t, WT(6, 8) - 0.35, WT(6, 8) - 0.05))
    if kl > 0.02:
        LX, LY, LRr = 770, 560, 130 * kl
        def content(q, x0, y0):
            end_face(Tr(q, LX, LY + 2, 0.86, x0, y0), pushed=prog(t, WT(6, 11), WT(6, 11) + 0.25), perf=1.0,
                     text_k=prog(t, WT(6, 10) - 0.1, WT(6, 10) + 0.3), text="PRESS IN",
                     pal=(CBOX, CBOX_D, CBOX_S), tcol=CBOX_S, glow=0.0, t=t, tsize=40)
        clip_circle(p, LX, LY, LRr, content)
        lens_frame(p, LX, LY, LRr, handle=False)

# ---------------- scene 4: the last rolling, two sheets at once: shiny outsides, dull insides ----------------
NY, NIPX = 770, 470
RLR = 160
def th_at(x):
    if x < 330: return 32.0
    if x < NIPX: return lerp(32.0, 22.0, eio(prog(x, 330, NIPX)))
    return 22.0
def sep_at(x):
    return 110 * prog(x, 700, 1000) ** 2

C1 = (NIPX, NY - 44 - RLR)
C2 = (NIPX, NY + 44 + RLR)

def roller(p, c, ang, glint=0.0, t=0.0):
    x, y = c
    p.circle(x, y, RLR, fill=STEEL, outline=STEEL_D, width=5)
    p.circle(x, y, RLR * 0.32, fill=STEEL_D)
    p.circle(x, y, RLR * 0.12, fill=STEEL_L)
    for j in range(4):
        a = ang + j * math.pi / 2
        p.line([(x + RLR * 0.4 * math.cos(a), y + RLR * 0.4 * math.sin(a)), (x + RLR * 0.86 * math.cos(a), y + RLR * 0.86 * math.sin(a))], STEEL_D, 8)
    p.arc([x - RLR * 0.8, y - RLR * 0.8, x + RLR * 0.8, y + RLR * 0.8], 200, 250, STEEL_L, 10)
    if glint > 0:
        for i in range(3):
            ph = (t * 1.3 + i / 3) % 1
            sparkle(p, x - RLR * 0.55 + i * 30, y - RLR * 0.55 + ph * 20, 22 * glint * (0.6 + 0.4 * math.sin(ph * math.pi)), fill=WHITE)

@V.scene(7, 8)
def mill(p, t, L):
    a7 = L(7)[0]
    s0 = a7 - 0.3
    kin = eo(prog(t, s0, s0 + 0.4))
    v = 110
    # sheets (top and bottom), sampled along x
    xs = list(range(60, 1001, 10))
    def top_pts(x): th, sp = th_at(x), sep_at(x); return NY - 2 * th - sp, NY - sp
    def bot_pts(x): th, sp = th_at(x), sep_at(x); return NY + sp, NY + 2 * th + sp
    reveal = 60 + 940 * kin
    xs = [x for x in xs if x <= reveal]
    if len(xs) > 1:
        for fn, col in ((top_pts, FOIL), (bot_pts, FOIL)):
            up = [(x, fn(x)[0]) for x in xs]
            dn = [(x, fn(x)[1]) for x in reversed(xs)]
            p.poly(up + dn, col)
        # after the rollers: outer halves shiny, inner halves dull (as they're revealed)
        ksh0 = prog(t, WT(8, 9) - 0.15, WT(8, 9) + 0.2)
        kdu0 = prog(t, WT(8, 16) - 0.15, WT(8, 16) + 0.2)
        ox_ = [x for x in xs if x >= NIPX]
        if len(ox_) > 1 and (ksh0 > 0 or kdu0 > 0):
            for fn, outer_top in ((top_pts, True), (bot_pts, False)):
                outer = [(x, fn(x)[0] if outer_top else (fn(x)[0] + fn(x)[1]) / 2) for x in ox_]
                outer += [(x, (fn(x)[0] + fn(x)[1]) / 2 if outer_top else fn(x)[1]) for x in reversed(ox_)]
                inner = [(x, (fn(x)[0] + fn(x)[1]) / 2 if outer_top else fn(x)[0]) for x in ox_]
                inner += [(x, fn(x)[1] if outer_top else (fn(x)[0] + fn(x)[1]) / 2) for x in reversed(ox_)]
                if ksh0 > 0: p.poly(outer, mix(FOIL, WHITE, ksh0))
                if kdu0 > 0: p.poly(inner, mix(FOIL, DULLC, kdu0))
        # moving texture marks
        for k in range(16):
            x = 60 + ((t * v + k * 62) % 940)
            if x > reveal: continue
            for fn in (top_pts, bot_pts):
                y0, y1 = fn(x)
                p.line([(x, y0 + 2), (x, y1 - 2)], FOIL_D, 2)
        k_two = prog(t, WT(7, 10) - 0.1, WT(7, 10) + 0.2)
        if k_two > 0:
            for i, fn in enumerate((top_pts, bot_pts)):
                y0, y1 = fn(150)
                p.circle(150, (y0 + y1) / 2, 26 * eback(k_two), fill=YEL if i == 0 else SKY)
                p.text((150, (y0 + y1) / 2 + 1), str(i + 1), f2("anton", int(36 * eback(k_two)) + 1), INK)
        # faces after the nip: outsides shiny, insides dull (where they've separated)
        ksh = prog(t, WT(8, 9) - 0.15, WT(8, 9) + 0.2)
        kdu = prog(t, WT(8, 16) - 0.15, WT(8, 16) + 0.2)
        out_x = [x for x in xs if x >= NIPX]
        if len(out_x) > 1:
            p.line([(x, top_pts(x)[0]) for x in out_x], mix(FOIL_L, WHITE, ksh), 4 + 3 * ksh)
            p.line([(x, bot_pts(x)[1]) for x in out_x], mix(FOIL_L, WHITE, ksh), 4 + 3 * ksh)
        sep_x = [x for x in xs if x >= 720]
        if len(sep_x) > 1:
            p.line([(x, top_pts(x)[1]) for x in sep_x], mix(FOIL_D, DULLC, kdu), 4 + 3 * kdu)
            p.line([(x, bot_pts(x)[0]) for x in sep_x], mix(FOIL_D, DULLC, kdu), 4 + 3 * kdu)
            if kdu > 0:
                for k in range(14):
                    x = 730 + ((k * 37 + t * v) % 270)
                    p.circle(x, top_pts(x)[1] + 4, 2.5, fill=(110, 116, 128))
                    p.circle(x, bot_pts(x)[0] - 4, 2.5, fill=(110, 116, 128))
        if ksh > 0:
            for k in range(5):
                x = NIPX + 20 + ((k * 103 + t * v * 1.4) % (1000 - NIPX - 40))
                if x > reveal: continue
                sparkle(p, x, top_pts(x)[0] - 2, 14 * ksh, fill=WHITE)
                sparkle(p, x, bot_pts(x)[1] + 2, 14 * ksh, fill=WHITE)
        # where they touch
        kto = bump(t, WT(8, 12) - 0.1, WT(8, 12) + 0.15, WT(8, 16) + 0.3, WT(8, 16) + 0.6)
        if kto > 0:
            tx = [x for x in xs if NIPX - 40 <= x <= 720]
            if len(tx) > 1:
                p.line([(x, NY - sep_at(x)) for x in tx], mix(FOIL_D, ORANGE, kto), 3 + 4 * kto)
    # rollers on top
    w = 0.9
    gl = bump(t, WT(8, 4) - 0.1, WT(8, 4) + 0.2, WT(8, 10), WT(8, 10) + 0.3)
    roller(p, (C1[0], C1[1] - (1 - kin) * 60), -t * w, glint=gl, t=t)
    roller(p, (C2[0], C2[1] + (1 - kin) * 60), t * w, glint=gl, t=t + 0.4)
    # labels
    pill(p, 540, 352, "ONE MORE SECRET", bump(t, WT(7, 0) - 0.1, WT(7, 0) + 0.15, WT(7, 4) - 0.1, WT(7, 4) + 0.15), bg=YEL, size=40)
    TS = (810, 450)
    pill(p, *TS, "LAST ROLLING", bump(t, WT(7, 4) - 0.1, WT(7, 4) + 0.15, WT(7, 10) - 0.1, WT(7, 10) + 0.1), bg=WHITE, size=38)
    pill(p, *TS, "2 SHEETS AT ONCE", bump(t, WT(7, 10) - 0.1, WT(7, 10) + 0.15, WT(8, 4) - 0.1, WT(8, 4) + 0.1), bg=YEL, size=34)
    pill(p, *TS, "POLISHED STEEL", bump(t, WT(8, 4) - 0.1, WT(8, 4) + 0.15, WT(8, 10) - 0.1, WT(8, 10) + 0.1), bg=WHITE, size=36)
    pill(p, *TS, "TOUCHING", bump(t, WT(8, 12) - 0.1, WT(8, 12) + 0.15, 60, 61), bg=ORANGE, size=38)
    ksh = prog(t, WT(8, 9) - 0.15, WT(8, 9) + 0.2)
    if ksh > 0:
        pill(p, 870, 596, "SHINY", ksh, bg=WHITE, size=38)
        pill(p, 870, 944, "SHINY", ksh, bg=WHITE, size=38)
        darrow(p, (870, 628), (870, 680), WHITE, w=6, head=16, k=ksh)
        darrow(p, (870, 912), (870, 860), WHITE, w=6, head=16, k=ksh)
    kdu = prog(t, WT(8, 16) - 0.15, WT(8, 16) + 0.2)
    pill(p, 905, 770, "DULL", kdu, bg=DULLC, size=38)

# ---------------- scene 5: both sides do the same job (non-stick aside) ----------------
def foil_card(p, cx, cy, w, h, shiny, k, t, seed=3):
    if k <= 0.01: return
    w, h = w * k, h * k
    rng = np.random.default_rng(seed)
    pts = []
    n = 9
    for i in range(n):
        pts.append((cx - w / 2 + w * i / n, cy - h / 2 + rng.uniform(-8, 8) * k))
    for i in range(n):
        pts.append((cx + w / 2 + rng.uniform(-8, 8) * k, cy - h / 2 + h * i / n))
    for i in range(n):
        pts.append((cx + w / 2 - w * i / n, cy + h / 2 + rng.uniform(-8, 8) * k))
    for i in range(n):
        pts.append((cx - w / 2 + rng.uniform(-8, 8) * k, cy + h / 2 - h * i / n))
    p.shadow([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 10)
    p.poly(pts, FOIL_L if shiny else DULLC)
    if shiny:
        for i in range(4):
            u = ((t * 0.35 + i / 4) % 1)
            x = cx - w / 2 + 40 + u * (w - 80)
            p.line([(x - 40 * k, cy - h / 2 + 14), (x + 40 * k, cy + h / 2 - 14)], WHITE, 6 * k)
        sparkle(p, cx + w * 0.3, cy - h * 0.3, 20 * k * (0.6 + 0.4 * pulse(t, 0.9)), fill=WHITE)
    else:
        for i in range(60):
            p.circle(cx + rng.uniform(-0.45, 0.45) * w, cy + rng.uniform(-0.45, 0.45) * h, 2.2 * k, fill=(126, 132, 146))
    for i in range(3):
        y = cy - h / 2 + h * (i + 1) / 4
        p.line([(cx - w / 2 + 14, y + rng.uniform(-12, 12)), (cx + w / 2 - 14, y + rng.uniform(-12, 12))], FOIL_D if shiny else (138, 144, 156), 2)
    # a fish on it
    fx, fy = cx, cy + 20 * k
    p.poly([(fx + 70 * k, fy), (fx + 115 * k, fy - 34 * k), (fx + 115 * k, fy + 34 * k)], FISH_D)
    p.ell([fx - 90 * k, fy - 40 * k, fx + 85 * k, fy + 40 * k], fill=FISH)
    p.circle(fx - 55 * k, fy - 8 * k, 7 * k, fill=INK)

@V.scene(9)
def same_job(p, t, L):
    a9 = L(9)[0]
    s0 = a9 - 0.3
    k1 = eback(prog(t, s0, s0 + 0.35))
    k2 = eback(prog(t, s0 + 0.12, s0 + 0.47))
    wob = 4 * math.sin(t * 2.5)
    label(p, 540, 410, "REYNOLDS SAYS", int(30 * k1) + 1, MUTED)
    foil_card(p, 300, 680 + wob, 380, 330, True, k1, t, seed=3)
    foil_card(p, 780, 680 - wob, 380, 330, False, k2, t, seed=5)
    pill(p, 300, 895, "SHINY SIDE", k1, bg=WHITE, size=36)
    pill(p, 780, 895, "DULL SIDE", k2, bg=DULLC, size=36)
    ks = prog(t, WT(9, 6) - 0.1, WT(9, 6) + 0.2)
    if ks > 0:
        sc = eback(ks)
        p.rr([510, 648 - 22 * sc, 570, 648 - 6 * sc], 6, fill=YEL)
        p.rr([510, 668 + 6 * sc, 570, 668 + 22 * sc], 6, fill=YEL)
    kj = bump(t, WT(9, 6) - 0.1, WT(9, 6) + 0.2, WT(9, 8) + 0.1, WT(9, 8) + 0.35)
    pill(p, 540, 1010, "SAME JOB", kj, bg=YEL, size=46)
    tick(p, 460, 540, 30, prog(t, WT(9, 7) - 0.05, WT(9, 7) + 0.2))
    tick(p, 940, 540, 30, prog(t, WT(9, 7) + 0.05, WT(9, 7) + 0.3))
    kn = prog(t, WT(9, 10) - 0.15, WT(9, 10) + 0.15)
    if kn > 0:
        pill(p, 780, 560, "NON-STICK", kn, bg=ORANGE, size=38)
        pill(p, 540, 1010, "NON-STICK: DULL SIDE TO THE FOOD", kn, bg=ORANGE, size=32)
        ring(p, 780, 700, 120, kn, t, col=ORANGE, w=6)

# ---------------- scene 6: check your box + follow ----------------
@V.scene(10, 11)
def outro(p, t, L):
    a10, e10 = L(10)
    a11 = L(11)[0]
    kout = prog(t, a11 - 0.1, a11 + 0.25)
    if kout < 1:
        sc_o = 1 - eo(kout)
        k0 = eback(prog(t, a10 - 0.3, a10 + 0.05)) * sc_o
        tc = eback(prog(t, WT(10, 9) - 0.1, WT(10, 9) + 0.2))
        g = prog(t, WT(10, 5) - 0.1, WT(10, 5) + 0.2)
        tr = Tr(p, 540, 1070, 1.1 * max(0.05, k0))
        draw_box(tr, tabs=(tc, tc), glow=(g, g), t=t, spin=t * 0.15)
        qR = tr.T(WX, HY - TL / 2)
        qL = tr.T(-WX, HY - TL / 2)
        # a magnifier sweeps along the box to the end
        km = prog(t, WT(10, 2) - 0.1, WT(10, 2) + 0.1) * sc_o
        if km > 0:
            mx = lerp(300, qR[0] - 10, eio(prog(t, WT(10, 2), WT(10, 4) + 0.4)))
            my = qR[1] + 6 * math.sin(t * 4)
            lens_frame(p, mx, my, 64 * km, handle=True)
        pill(p, 540, 560, "CHECK YOUR BOX", bump(t, WT(10, 2) - 0.1, WT(10, 2) + 0.15, WT(10, 5) - 0.1, WT(10, 5) + 0.1) * sc_o, bg=WHITE, size=42)
        kg = prog(t, WT(10, 5) - 0.1, WT(10, 5) + 0.2) * sc_o
        pill(p, 540, 560, "GOT THE TABS?", kg, bg=YEL, size=50)
        for q in (qL, qR):
            ring(p, q[0], q[1], 40 * max(0.05, k0), kg, t, w=6)
        kc = prog(t, WT(10, 10) - 0.1, WT(10, 10) + 0.2) * sc_o
        comment_bubble(p, 880, 440, kc, t, sc0=0.42)
        pill(p, 480, 440, "TELL ME IN THE COMMENTS", kc, bg=WHITE, size=34)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    if fk > 0:
        pill(p, 575, 520, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 520, fk, t, a11 + 0.05)
        p.text((540, 680), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 810), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        if fk > 0.95:
            tt = eback(prog(t, a11 + 0.7, a11 + 0.95))
            draw_box(Tr(p, 540, 1090, 0.45), tabs=(tt, tt), glow=(tt, tt), t=t, spin=t * 0.2)
        tick(p, 840, 1040, 30, prog(t, a11 + 1.0, a11 + 1.25))

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    out = [(0.02, "pop"), (0.15, "crinkle"), (0.45, "whoosh"), (0.85, "boing"), (1.55, "thud"),
           (WT(0, 5), "pop"), (WT(0, 6), "ding"), (WT(0, 8), "pop"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(WT(1, 0), "pop"), (4.04, "click"), (4.1, "click"), (WT(1, 7) + 0.1, "ding")]
    out += [(5.9, "crinkle"), (6.4, "crinkle"), (WT(1, 11), "ding"), (7.6, "rip")]
    out += [(L(2)[0] + 0.1, "whoosh")] + [(WT(2, 4) + i * 0.09, "tick") for i in range(7)]
    out += [(WT(2, 5), "pop"), (WT(2, 7), "pop"), (WT(2, 9), "pop"), (WT(2, 13), "pop")]
    # close-up
    out += [(WT(3, 0), "pop"), (WT(3, 6), "pop")] + [(WT(3, 6) + 0.1 + i * 0.13, "tick") for i in range(6)]
    out += [(WT(3, 13), "crinkle"), (WT(3, 15), "whoosh"), (WT(3, 19), "boing"), (21.72, "thud")]
    out += [(L(4)[0], "pop"), (22.55, "click"), (WT(4, 3), "pop"), (WT(4, 5), "pop"), (WT(4, 10), "ding")]
    out += [(WT(4, 13), "crinkle"), (WT(4, 14), "ding"), (WT(4, 19) - 0.2, "crinkle"), (WT(4, 20), "pop")]
    # Reynolds
    out += [(WT(5, 0), "pop"), (WT(5, 2), "pop"), (WT(5, 7), "ding"), (WT(5, 9), "whoosh"), (WT(5, 10), "pop")]
    out += [(WT(5, 14) - 0.8 + i * 0.1, "tick") for i in range(8)] + [(WT(5, 14), "ding")]
    out += [(WT(5, 16), "pop"), (WT(5, 21), "ding")]
    # cling film
    out += [(WT(6, 0), "pop"), (WT(6, 2), "pop"), (WT(6, 5) + 0.2, "click"), (WT(6, 5) + 0.26, "click"),
            (WT(6, 7) - 0.1, "crinkle"), (WT(6, 7), "ding"), (WT(6, 8) - 0.3, "whoosh"), (WT(6, 10), "pop"), (WT(6, 11) + 0.1, "click")]
    # mill
    out += [(WT(7, 0), "pop"), (WT(7, 1), "whirr"), (WT(7, 4), "pop"), (WT(7, 8), "whirr"), (WT(7, 10), "pop"), (WT(7, 11), "pop")]
    out += [(WT(8, 4), "ding"), (WT(8, 6), "whirr"), (WT(8, 9), "ding"), (WT(8, 12), "pop"), (WT(8, 16), "thud")]
    # same job
    out += [(L(9)[0], "pop"), (L(9)[0] + 0.12, "pop"), (WT(9, 6), "ding"), (WT(9, 7), "pop"), (WT(9, 7) + 0.1, "pop"), (WT(9, 10), "pop")]
    # outro
    out += [(WT(10, 2), "whoosh"), (WT(10, 5), "pop"), (WT(10, 9), "click"), (WT(10, 9) + 0.06, "click"), (WT(10, 10), "pop")]
    a11 = L(11)[0]
    out += [(a11 + 0.05, "pop"), (a11 + 0.8, "click"), (a11 + 1.0, "ding")]
    return out

if __name__ == "__main__":
    V.main()
