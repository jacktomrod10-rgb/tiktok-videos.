"""Episode 58 (long): How does a pedal bin open its lid? Posts 19:00 on 23 Dec 2026.
    python3 -I videos/2026-12-23-pedal-bin/make.py tts | stills ... | render videos/2026-12-23-pedal-bin.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "pedal-bin", episode=58, title="How does a *pedal bin* open its lid?", music="pluck",
    lines=[
        "Your pedal bin hides a seesaw.",
        "Press the front of the pedal down, and its back end rises, like the other side of a seesaw.",
        "That lifts a hidden rod running up the back of the bin, and the rod pushes the lid up, right beside its hinge.",
        "That's the clever bit. A small push close to the hinge swings the front of the lid a long way.",
        "Physicists call that a movement magnifier: your foot moves a little, the lid moves a lot.",
        "So one step goes through two levers: the pedal at the bottom, and the lid at the top.",
        "Some bins flip it round: the rod pulls down on a tab behind the hinge, and the lid tips up like a seesaw.",
        "Let go, and gravity takes over. The lid's weight pushes the rod back down, and the pedal back up.",
        "Fancier bins add a damper, a little air piston, so the lid glides shut instead of slamming.",
        "The foot-pedal bin is credited to engineer Lillian Gilbreth, a mother of twelve, and it means you never touch a dirty lid.",
        "Which is your kitchen bin: pedal, push-top or swing lid? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Your pedal bin hides a *seesaw*.",
        "Press the *front* of the pedal down, and its *back* *end* rises, like the other side of a seesaw.",
        "That lifts a *hidden* *rod* running up the back of the bin, and the rod pushes the lid up, right beside its *hinge*.",
        "That's the *clever* bit. A *small* *push* close to the hinge swings the front of the lid a *long* *way*.",
        "Physicists call that a *movement* *magnifier*: your foot moves a little, the lid moves a lot.",
        "So one step goes through *two* *levers*: the pedal at the bottom, and the lid at the top.",
        "Some bins *flip* it round: the rod *pulls* *down* on a tab behind the hinge, and the lid tips up like a seesaw.",
        "Let go, and *gravity* takes over. The lid's *weight* pushes the rod back down, and the pedal back up.",
        "Fancier bins add a *damper*, a little *air* *piston*, so the lid *glides* shut instead of slamming.",
        "The foot-pedal bin is credited to engineer *Lillian* *Gilbreth*, a mother of *12*, and it means you never touch a *dirty* *lid*.",
        "Which is your kitchen bin: *pedal*, *push-top* or *swing* *lid*? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)



# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(58)
    if kind == "clunk":                     # foot on a metal pedal
        n = int(0.12 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        lo = np.convolve(noise, np.ones(20) / 20, "same")
        return 0.7 * (0.8 * np.sin(2 * np.pi * 170 * tt) + 0.6 * lo) * np.exp(-tt / 0.03)
    if kind == "slam":                      # lid banging shut
        n = int(0.5 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        lo = np.convolve(noise, np.ones(10) / 10, "same")
        ring = 0.35 * (np.sin(2 * np.pi * 880 * tt) + 0.6 * np.sin(2 * np.pi * 1390 * tt)) * np.exp(-tt / 0.12)
        return 0.9 * lo * np.exp(-tt / 0.025) + 0.7 * np.sin(2 * np.pi * 95 * tt) * np.exp(-tt / 0.06) + ring
    if kind == "hiss":                      # air leaking out of the damper
        n = int(0.9 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(4) / 4, "same")
        return 0.25 * hi * np.minimum(1, tt / 0.1) * np.exp(-tt / 0.5)
    if kind == "tick":
        n = int(0.03 * sr); tt = np.arange(n) / sr
        return 0.3 * np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt / 0.004)
    if kind == "click":
        n = int(0.05 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(5) / 5, "same")
        return 0.5 * (0.7 * hi + 0.5 * np.sin(2 * np.pi * 2100 * tt)) * np.exp(-tt / 0.008)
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

def dashed_arc(p, cx, cy, r, a0, a1, col, w, dash=6.0):
    a = a0
    while a < a1:
        p.arc([cx - r, cy - r, cx + r, cy + r], a, min(a1, a + dash * 0.6), col, w)
        a += dash

# ---------------- palette ----------------
BIN, BIN_D, BIN_L = (226, 72, 70), (148, 38, 44), (255, 138, 126)
STEEL, STEEL_D = (206, 214, 226), (104, 114, 132)
PANEL = (16, 26, 44)
SHOE, SHOE_D, SOLE = (90, 170, 255), (36, 96, 186), (246, 246, 240)
SKY = (120, 190, 255)
PRINT, PRINT_L = (26, 70, 140), (70, 120, 200)
GERM = (120, 210, 90)

class TP:
    """Pen wrapper that places a drawing made in base coordinates at (cx, cy) with scale s."""
    def __init__(self, p, cx=560, cy=800, s=1.0):
        self.p, self.cx, self.cy, self.s = p, cx, cy, s
    def T(self, x, y): return (self.cx + (x - 560) * self.s, self.cy + (y - 800) * self.s)
    def line(self, pts, fill, width): self.p.line([self.T(*q) for q in pts], fill, max(1, width * self.s))
    def poly(self, pts, fill, outline=None): self.p.poly([self.T(*q) for q in pts], fill, outline)
    def circle(self, x, y, r, fill=None, outline=None, width=0):
        X, Y = self.T(x, y); self.p.circle(X, Y, r * self.s, fill=fill, outline=outline, width=width * self.s)
    def rr(self, box, r, fill=None, outline=None, width=0, shadow=False):
        x0, y0 = self.T(box[0], box[1]); x1, y1 = self.T(box[2], box[3])
        self.p.rr([x0, y0, x1, y1], r * self.s, fill=fill, outline=outline, width=width * self.s, shadow=shadow)

# ---------------- the pedal bin (side view: front on the left, hinge at the back on the right) ----------------
HX, HY = 836, 660            # lid hinge
LID_L, LID_TH = 330, 24
PUSH_A = 40                  # the rod pushes the lid this far in front of the hinge
PIV = (650, 1088)            # pedal lever pivot (the seesaw's fulcrum)
ARM_F, ARM_B = 320, 146
TH_MAX = math.radians(52)
PSI0 = math.radians(-16)     # pedal at rest: front up, back down
BODY = [(512, 684), (826, 684), (812, 1040), (526, 1040)]

def lid_pt(th, a, n, H=(HX, HY)):
    c, s_ = math.cos(th), math.sin(th)
    return (H[0] - a * c - n * s_, H[1] - a * s_ + n * c)

ROD_LEN = PIV[1] - (HY + LID_TH) - ARM_B * math.sin(PSI0)

def bin_state(u):
    th = TH_MAX * u
    Pp = lid_pt(th, PUSH_A, LID_TH)
    sp = clamp((PIV[1] - ROD_LEN - Pp[1]) / ARM_B, -1, 1)
    psi = math.asin(sp)
    d = (math.cos(psi), -math.sin(psi))
    B = (PIV[0] + ARM_B * d[0], PIV[1] + ARM_B * d[1])
    F = (PIV[0] - ARM_F * d[0], PIV[1] - ARM_F * d[1])
    return dict(th=th, psi=psi, d=d, B=B, F=F, Pp=Pp, u=u)

def lever_pt(G, s):
    return (PIV[0] + s * G["d"][0], PIV[1] + s * G["d"][1])

LID_LOCAL = ([(a, -9 * math.sin(math.pi * clamp(a / LID_L))) for a in np.linspace(-8, LID_L, 16)]
             + [(LID_L, LID_TH + 14), (LID_L - 12, LID_TH + 14), (LID_L - 12, LID_TH), (-8, LID_TH)])

def draw_bin(tp, G, hl_lever=0.0, hl_rod=0.0, hl_lid=0.0, lever_col=YEL, rod_col=YEL, lid_col=YEL,
             body=BIN, damper=False, plinth=True):
    th, psi, B, F, Pp = G["th"], G["psi"], G["B"], G["F"], G["Pp"]
    with tp.p.flat():
        tp.rr([440, 1134, 880, 1148], 7, fill=(8, 14, 26))
    # fulcrum (seesaw pivot)
    tp.poly([(PIV[0], PIV[1] + 2), (PIV[0] - 30, 1140), (PIV[0] + 30, 1140)], mix(SLATE_L, lever_col, hl_lever * 0.6))
    # pedal lever + plate
    lv = lambda s: lever_pt(G, s)
    tp.line([lv(-300), lv(ARM_B + 8)], mix(STEEL_D, mix(lever_col, INK, 0.3), hl_lever), 17)
    tp.line([lv(-300), lv(ARM_B + 8)], mix(STEEL, lever_col, hl_lever), 9)
    tp.line([lv(-390), lv(-250)], mix(STEEL_D, mix(lever_col, INK, 0.3), hl_lever), 26)
    tp.line([lv(-390), lv(-250)], mix(STEEL, lever_col, hl_lever), 17)
    for s in (-365, -340, -315, -290, -265):
        a, b = lv(s), lv(s + 10)
        tp.line([a, b], mix(STEEL_D, mix(lever_col, INK, 0.3), hl_lever), 5)
    tp.circle(PIV[0], PIV[1], 10, fill=INK)
    tp.circle(PIV[0], PIV[1], 5, fill=STEEL)
    # plinth
    if plinth:
        tp.rr([518, 1036, 820, 1068], 10, fill=DARK)
    # damper (scene 5): a small air piston at the back, worked by the rod
    if damper:
        ya = Pp[1] + 150
        rx = lerp(B[0], Pp[0], (B[1] - ya) / max(1.0, B[1] - Pp[1]))
        tp.line([(rx, ya), (868, ya)], STEEL, 7)
        tp.line([(862, ya), (862, ya + 110)], STEEL, 7)
        tp.rr([846, 880, 878, 1020], 8, fill=mix(SKY, WHITE, 0.2), outline=STEEL_D, width=3)
        tp.line([(850, ya + 110), (874, ya + 110)], INK, 8)
        tp.line([(840, 1022), (884, 1022)], STEEL_D, 6)
    # body
    tp.poly(BODY, body)
    tp.poly([(530, 692), (560, 692), (570, 1034), (543, 1034)], mix(body, WHITE, 0.35))
    tp.poly([(600, 692), (612, 692), (620, 1034), (610, 1034)], mix(body, WHITE, 0.18))
    tp.line([(512, 684), (526, 1040)], mix(body, INK, 0.35), 4)
    tp.line([(826, 684), (812, 1040)], mix(body, INK, 0.35), 4)
    # cut-away channel at the back where the rod runs
    tp.poly([(772, 694), (808, 694), (798, 1032), (764, 1032)], PANEL)
    tp.line([(772, 694), (764, 1032)], mix(body, INK, 0.5), 3)
    tp.line([(808, 694), (798, 1032)], mix(body, INK, 0.5), 3)
    # open top + bin bag rim
    if th > 0.03:
        tp.rr([516, 672, 824, 690], 6, fill=INK)
        tp.line([(522 + i * 20, 681 + 2.5 * math.sin(i * 1.2)) for i in range(15)], (186, 192, 204), 5)
    # rod
    rc = mix(STEEL, rod_col, hl_rod)
    tp.line([B, Pp], mix(STEEL_D, mix(rod_col, INK, 0.3), hl_rod), 15)
    tp.line([B, Pp], rc, 9)
    tp.circle(B[0], B[1], 7, fill=INK)
    tp.circle(Pp[0], Pp[1] + 3, 10, fill=rc, outline=INK, width=3)
    # lid
    lc = mix(body, lid_col, hl_lid)
    pts = [lid_pt(th, a, n) for a, n in LID_LOCAL]
    tp.poly(pts, lc)
    tp.line(pts + [pts[0]], mix(lc, INK, 0.4), 3)
    top = [lid_pt(th, a, -9 * math.sin(math.pi * clamp(a / LID_L)) + 6) for a in np.linspace(20, LID_L - 30, 8)]
    tp.line(top, mix(lc, WHITE, 0.45), 5)
    tp.circle(HX, HY, 13, fill=STEEL_D)
    tp.circle(HX, HY, 6, fill=STEEL)

SHOE_UP = [(-170, -16), (-172, -92), (-140, -118), (-92, -114), (-48, -84), (20, -66), (66, -48), (78, -16)]

def draw_shoe(tp, G, lift, dx=0.0):
    psi = G["psi"]; d = G["d"]
    n = (-math.sin(psi), -math.cos(psi))           # up from the pedal
    F = G["F"]
    O = (F[0] + n[0] * (12 + lift) + dx, F[1] + n[1] * (12 + lift))
    W = lambda x, y: (O[0] + x * d[0] - y * n[0], O[1] + x * d[1] - y * n[1])
    tp.poly([W(-166, -110), W(-166, -238), W(-100, -238), W(-100, -110)], WHITE)
    tp.line([W(-166, -222), W(-100, -222)], SHOE, 8)
    tp.poly([W(x, y) for x, y in SHOE_UP], SHOE)
    tp.line([W(x, y) for x, y in SHOE_UP], SHOE_D, 4)
    tp.poly([W(-176, 0), W(-176, -20), W(84, -20), W(92, -8), W(86, 0)], SOLE)
    for i, x in enumerate((-60, -32, -4)):
        tp.line([W(x - 10, -84 + i * 7), W(x + 14, -70 + i * 7)], WHITE, 5)
    tp.line([W(-150, -60), W(-60, -54)], SHOE_D, 4)

# ---------------- asks (comment + follow), top slot ----------------
TOP = 360
ASK = (4.4, 8.4)
FOLLOW = (8.9, 12.8)
QTEXT = "PEDAL, PUSH-TOP OR SWING LID?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.34)
        pill(p, 590, TOP, QTEXT, kq, bg=WHITE, size=30)
    kf_ = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf_ > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf_, bg=WHITE, size=34)
        plus_button(p, 112, TOP, kf_, t, FOLLOW[0])

def seesaw_icon(p, cx, cy, ang, k, col=YEL):
    if k <= 0: return
    s = eback(clamp(k))
    p.poly([(cx, cy + 4 * s), (cx - 34 * s, cy + 62 * s), (cx + 34 * s, cy + 62 * s)], SLATE_L)
    dx, dy = math.cos(ang) * 130 * s, -math.sin(ang) * 130 * s
    p.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], col, 16 * s)
    for sg in (-1, 1):
        p.rr([cx + sg * dx * 0.86 - 10 * s, cy + sg * dy * 0.86 - 40 * s, cx + sg * dx * 0.86 + 10 * s, cy + sg * dy * 0.86 - 8 * s], 6 * s, fill=col)

# ---------------- scene 0: step down, lid up; the seesaw; the hidden rod; beside the hinge ----------------
def s0_u(t):
    r0 = 2.45; p1 = (3.2, 4.3); r2 = 9.6
    return kf(t, [(0.0, 0), (0.2, 0), (0.6, 1, "back"),
                  (r0, 1), (r0 + 0.4, 0, "in"), (r0 + 0.52, 0.06, "o"), (r0 + 0.64, 0, "in"),
                  (p1[0], 0), (p1[1], 1, "io"),
                  (6.5, 1), (6.85, 0.4), (7.2, 1), (7.55, 0.4), (7.95, 1),
                  (r2, 1), (r2 + 0.4, 0, "in"), (r2 + 0.52, 0.06, "o"), (r2 + 0.64, 0, "in"),
                  (11.75, 0), (12.85, 1, "io")])

def s0_lift(t):
    return kf(t, [(0.0, 70), (0.08, 70), (0.22, 0, "in"),
                  (2.35, 0), (2.55, 70, "o"), (3.0, 70), (3.18, 0, "in"),
                  (9.5, 0), (9.7, 70, "o"), (11.55, 70), (11.73, 0, "in")])

@V.scene(0, 2)
def hook(p, t, L):
    tp = TP(p)
    G = bin_state(s0_u(t))
    hl_lever = max(prog(t, WT(0, 5) - 0.2, WT(0, 5) + 0.1) * (1 - prog(t, WT(2, 3) - 0.3, WT(2, 3))), 0)
    hl_rod = prog(t, WT(2, 3) - 0.15, WT(2, 3) + 0.15)
    draw_bin(tp, G, hl_lever=hl_lever, hl_rod=hl_rod)
    draw_shoe(tp, G, s0_lift(t))
    # line 0: step down, lid up, a seesaw
    k_out0 = prog(t, 2.45, 2.7)
    pill(p, 310, 760, "STEP DOWN", prog(t, 0.12, 0.35) * (1 - k_out0), bg=WHITE, size=36)
    pill(p, 430, 470, "LID UP!", prog(t, 0.45, 0.7) * (1 - k_out0), bg=YEL, size=42)
    for i in range(5):
        a = i * 2 * math.pi / 5 + t * 3
        sparkle(p, 640 + math.cos(a) * 70, 420 + math.sin(a) * 40, 14 * bump(t, 0.5, 0.65, 1.2, 1.5))
    ks = prog(t, WT(0, 5) - 0.1, WT(0, 5) + 0.2) * (1 - prog(t, WT(1, 0) + 0.2, WT(1, 0) + 0.45))
    pill(p, 669, 950, "SEESAW", ks, bg=YEL, size=42)
    if ks > 0.05:
        darrow(p, (650, 985), (650, 1062), YEL, w=8, head=24, k=ks)
    ring(p, PIV[0], PIV[1], 26, prog(t, WT(0, 5), WT(0, 5) + 0.2) * (1 - prog(t, WT(2, 3) - 0.3, WT(2, 3))), t, w=5)
    # line 1: front down, back up, like a seesaw
    kfd = bump(t, WT(1, 2) - 0.15, WT(1, 2) + 0.1, WT(1, 12) - 0.2, WT(1, 12))
    if kfd > 0:
        nud = 10 * math.sin(t * 9)
        darrow(p, (300, 830 + nud), (300, 940 + nud), WHITE, w=14, head=36, k=kfd)
        pill(p, 300, 775, "FRONT DOWN", kfd, bg=WHITE, size=34)
    kbu = bump(t, WT(1, 9) - 0.15, WT(1, 9) + 0.1, WT(2, 3) - 0.3, WT(2, 3) - 0.05)
    if kbu > 0:
        nud = 10 * math.sin(t * 9)
        darrow(p, (895, 1135 - nud), (895, 1015 - nud), YEL, w=14, head=36, k=kbu)
        pill(p, 880, 955, "BACK RISES", kbu, bg=YEL, size=30)
    kss = bump(t, WT(1, 12) - 0.15, WT(1, 12) + 0.15, WT(2, 0) - 0.3, WT(2, 0))
    seesaw_icon(p, 250, 560, G["psi"] * 1.6, kss)
    # line 2: the hidden rod, pushing the lid beside its hinge
    if hl_rod > 0:
        rp = [G["B"], G["Pp"]]
        for j in range(4):
            uu = (t * 0.9 + j / 4) % 1.0
            x, y = lerp(rp[0][0], rp[1][0], uu), lerp(rp[0][1], rp[1][1], uu)
            p.circle(x, y, 9 * hl_rod, fill=WHITE)
    pill(p, 660, 860, "HIDDEN ROD", bump(t, WT(2, 3) - 0.1, WT(2, 3) + 0.2, WT(2, 15) - 0.2, WT(2, 15)), bg=YEL, size=36)
    kpu = bump(t, WT(2, 15) - 0.1, WT(2, 15) + 0.15, WT(2, 19) + 0.1, WT(2, 19) + 0.35)
    if kpu > 0:
        Pp = G["Pp"]
        darrow(p, (Pp[0] - 4, Pp[1] + 150), (Pp[0] - 4, Pp[1] + 40), WHITE, w=12, head=30, k=kpu)
        pill(p, 660, 860, "PUSHES THE LID UP", kpu, bg=WHITE, size=32)
    kh = prog(t, WT(2, 19) - 0.1, WT(2, 19) + 0.2)
    ring(p, HX, HY, 34, kh, t, w=6)
    pill(p, 905, 560, "HINGE", kh, bg=YEL, size=34)
    if kh > 0.05:
        Pp = G["Pp"]
        p.line([(Pp[0], Pp[1] + 3), (HX, HY)], YEL, 5)
        pill(p, 660, 860, "RIGHT BESIDE IT", kh, bg=YEL, size=34)
    early_asks(p, t)

# ---------------- scene 1: the lid is a lever: a small push near the hinge, a long swing at the front ----------------
H1 = (900, 930)
L1, T1, A1 = 780, 40, 72
TH1 = math.radians(36)

def s1_th(t):
    return TH1 * kf(t, [(0, 0), (WT(3, 5) - 0.1, 0), (WT(3, 11) + 0.4, 1, "io"),
                        (L_(4)[0] + 0.05, 1), (L_(4)[0] + 0.55, 0, "in"), (L_(4)[0] + 0.67, 0.04, "o"), (L_(4)[0] + 0.8, 0, "in"),
                        (WT(4, 4) - 0.2, 0), (WT(4, 5) + 0.3, 1, "io"),
                        (WT(4, 10) + 0.2, 1), (WT(4, 11) - 0.05, 0.25), (WT(4, 15) + 0.2, 1, "io")])

def L_(i): return V.L(i)

def lid1_pt(th, a, n):
    return lid_pt(th, a, n, H=H1)

@V.scene(3, 4)
def lever_lid(p, t, L):
    th = s1_th(t)
    kin = eo(prog(t, L(3)[0] - 0.3, L(3)[0] + 0.1))
    # body block under the lid (cut-away) and the back wall with the hinge
    with p.flat():
        p.rect([120, 970, 880, 1150], fill=BIN)
    p.rect([120, 970, 160, 1150], fill=mix(BIN, WHITE, 0.3))
    p.poly([(808, 978), (848, 978), (848, 1150), (808, 1150)], PANEL)
    p.rr([880, 930, 960, 1150], 8, fill=BIN_D)
    # the rod pushing near the hinge
    Pp = lid1_pt(th, A1, T1)
    p.line([(Pp[0], 1150), Pp], STEEL_D, 17)
    p.line([(Pp[0], 1150), Pp], STEEL, 10)
    p.circle(Pp[0], Pp[1] + 4, 13, fill=STEEL, outline=INK, width=3)
    # lid
    loc = [(a, 0) for a in np.linspace(-10, L1, 2)] + [(L1, T1 + 16), (L1 - 16, T1 + 16), (L1 - 16, T1), (-10, T1)]
    pts = [lid1_pt(th, a, n) for a, n in loc]
    p.poly(pts, BIN)
    p.line(pts + [pts[0]], BIN_D, 4)
    p.line([lid1_pt(th, 30, 8), lid1_pt(th, L1 - 40, 8)], BIN_L, 6)
    p.circle(H1[0], H1[1], 18, fill=STEEL_D)
    p.circle(H1[0], H1[1], 8, fill=STEEL)
    # small push
    rise = A1 * math.sin(th)
    ksp = prog(t, WT(3, 5) - 0.1, WT(3, 5) + 0.2)
    if ksp > 0 and rise > 3:
        x = Pp[0] - 46
        p.line([(x, H1[1] + T1), (x, H1[1] + T1 - rise)], YEL, 7)
        p.line([(x - 12, H1[1] + T1), (x + 12, H1[1] + T1)], YEL, 5)
        p.line([(x - 12, H1[1] + T1 - rise), (x + 12, H1[1] + T1 - rise)], YEL, 5)
    pill(p, 680, 1075, "SMALL PUSH", ksp * (1 - prog(t, L(4)[0] - 0.2, L(4)[0])), bg=YEL, size=36)
    ring(p, H1[0], H1[1], 40, bump(t, WT(3, 10) - 0.1, WT(3, 10) + 0.2, L(4)[0] - 0.2, L(4)[0]), t, w=6)
    pill(p, 915, 862, "HINGE", bump(t, WT(3, 10) - 0.1, WT(3, 10) + 0.2, L(4)[0] - 0.2, L(4)[0]), bg=WHITE, size=30)
    # long swing at the front
    kls = prog(t, WT(3, 11) - 0.1, WT(3, 11) + 0.2)
    deg = math.degrees(th)
    if kls > 0 and deg > 1:
        dashed_arc(p, H1[0], H1[1] + T1 / 2, L1, 180, 180 + deg, mix(SLATE_L, YEL, kls), 6, dash=3.0)
        tip = lid1_pt(th, L1, T1 / 2)
        ang = math.radians(180 + deg)
        tg = (math.sin(ang), -math.cos(ang))      # tangent, direction of motion
        if deg > 6:
            p.poly([(tip[0] - tg[0] * 4 - 24 * math.cos(ang), tip[1] - tg[1] * 4 - 24 * math.sin(ang)),
                    (tip[0] + tg[0] * 30, tip[1] + tg[1] * 30),
                    (tip[0] - tg[0] * 4 + 24 * math.cos(ang) * 0, tip[1] - tg[1] * 4)], YEL)
    kl = prog(t, WT(3, 18) - 0.1, WT(3, 18) + 0.2) * (1 - prog(t, L(4)[0] - 0.2, L(4)[0]))
    pill(p, 230, 390, "LONG WAY", kl, bg=YEL, size=40)
    # line 4: a movement magnifier
    km = prog(t, WT(4, 4) - 0.1, WT(4, 4) + 0.2)
    pill(p, 590, 395, "MOVEMENT MAGNIFIER", km, bg=WHITE, size=38)
    for i in range(4):
        a = i * math.pi / 2 + t * 2.5
        sparkle(p, 590 + math.cos(a) * 270, 395 + math.sin(a) * 50, 12 * bump(t, WT(4, 5), WT(4, 5) + 0.2, WT(4, 6), WT(4, 6) + 0.3))
    kfo = prog(t, WT(4, 7) - 0.1, WT(4, 7) + 0.2)
    if kfo > 0:
        p.text((640, 520), "FOOT", f2("anton", int(46 * eback(kfo)) + 1), WHITE, anchor="rm")
        w = 60 * eo(prog(t, WT(4, 8), WT(4, 10) + 0.2))
        p.rr([665, 498, 665 + max(20, w), 542], 12, fill=YEL)
        label(p, 665 + max(20, w) + 16, 520, "A LITTLE", 28, YEL, anchor="lm")
    klo = prog(t, WT(4, 12) - 0.1, WT(4, 12) + 0.2)
    if klo > 0:
        p.text((640, 610), "LID", f2("anton", int(46 * eback(klo)) + 1), WHITE, anchor="rm")
        w = 300 * eo(prog(t, WT(4, 13), WT(4, 15) + 0.3))
        p.rr([665, 588, 665 + max(20, w), 632], 12, fill=SKY)
        if w > 280:
            label(p, 815, 660, "A LOT", 30, SKY)

# ---------------- scene 2: one step, two levers ----------------
def s2_u(t):
    a5 = V.L(5)[0]
    base = kf(t, [(0, 0), (a5 + 0.15, 0), (a5 + 0.7, 1, "back")])
    wob = 0.12 * (0.5 - 0.5 * math.cos((t - (a5 + 1.6)) * 4.0)) if t > a5 + 1.6 else 0.0
    return base - wob

def s2_lift(t):
    a5 = V.L(5)[0]
    return kf(t, [(0, 70), (a5 + 0.0, 70), (a5 + 0.15, 0, "in")])

@V.scene(5)
def two_levers(p, t, L):
    tp = TP(p)
    G = bin_state(s2_u(t))
    k1 = prog(t, WT(5, 8) - 0.1, WT(5, 8) + 0.2)
    k2 = prog(t, WT(5, 14) - 0.1, WT(5, 14) + 0.2)
    f1 = bump(t, WT(5, 5) - 0.05, WT(5, 5) + 0.1, WT(5, 6) + 0.2, WT(5, 6) + 0.4)
    draw_bin(tp, G, hl_lever=max(k1, f1), hl_lid=max(k2, f1), lid_col=SKY)
    draw_shoe(tp, G, s2_lift(t))
    # the push travelling through
    path = [(G["F"][0], G["F"][1] - 12), PIV, G["B"], G["Pp"], lid_pt(G["th"], LID_L * 0.55, -10), lid_pt(G["th"], LID_L, -10)]
    kp = bump(t, WT(5, 1) - 0.1, WT(5, 1) + 0.1, WT(5, 5) - 0.1, WT(5, 5) + 0.1)
    if kp > 0:
        for j in range(6):
            uu = (t * 0.55 + j / 6) % 1.0
            x, y = path_point(path, uu)
            p.circle(x, y, 11 * kp, fill=WHITE)
    # labels
    kb1 = prog(t, WT(5, 5) - 0.1, WT(5, 5) + 0.2)
    if kb1 > 0:
        mid = lever_pt(G, -130)
        p.circle(mid[0], mid[1] - 44, 28 * eback(kb1), fill=YEL)
        p.text((mid[0], mid[1] - 44), "1", f2("anton", int(36 * eback(kb1)) + 1), INK)
        ml = lid_pt(G["th"], LID_L * 0.5, -40)
        p.circle(ml[0] - 30, ml[1] - 20, 28 * eback(kb1), fill=SKY)
        p.text((ml[0] - 30, ml[1] - 20), "2", f2("anton", int(36 * eback(kb1)) + 1), INK)
    pill(p, 300, 790, "LEVER 1: PEDAL", k1, bg=YEL, size=34)
    if k1 > 0.05:
        p.line([(410, 818), (505, 1040)], YEL, 5)
    pill(p, 300, 560, "LEVER 2: LID", k2, bg=SKY, size=34)
    if k2 > 0.05:
        ml = lid_pt(G["th"], LID_L * 0.6, 0)
        p.line([(420, 575), (ml[0] - 10, ml[1])], SKY, 5)
    pill(p, 300, 725, "TWO LEVERS", bump(t, WT(5, 5) - 0.1, WT(5, 5) + 0.2, WT(5, 8) - 0.2, WT(5, 8)), bg=WHITE, size=40)

# ---------------- scene 3: flipped round: the rod pulls down on a tab behind the hinge ----------------
H3 = (640, 800)
L3, T3, TAB = 470, 30, 130
TH3 = math.radians(44)

def s3_th(t):
    a6 = V.L(6)[0]
    return TH3 * kf(t, [(0, 0), (WT(6, 7) - 0.1, 0), (WT(6, 9) + 0.3, 1, "io"),
                        (WT(6, 17) - 0.1, 1), (WT(6, 18), 0.35), (WT(6, 19) + 0.05, 1), (WT(6, 21), 0.35), (WT(6, 22) + 0.3, 1)])

@V.scene(6)
def flipped(p, t, L):
    a6, e6 = L(6)
    th = s3_th(t)
    # bin body below (cut-away) and the back
    with p.flat():
        p.rect([150, 830, 700, 1150], fill=BIN)
    p.rect([150, 830, 190, 1150], fill=mix(BIN, WHITE, 0.3))
    p.rr([600, 815, 690, 860], 8, fill=BIN_D)
    # tab behind the hinge (part of the lid), and the rod pulling it
    ktab = prog(t, WT(6, 11) - 0.1, WT(6, 11) + 0.2)
    tab_end = lid_pt(th, -TAB, T3 / 2, H=H3)
    kr = prog(t, WT(6, 6) - 0.1, WT(6, 6) + 0.2)
    rc = mix(STEEL, YEL, kr)
    p.line([tab_end, (tab_end[0], 1150)], mix(STEEL_D, INK, 0.2), 17)
    p.line([tab_end, (tab_end[0], 1150)], rc, 10)
    tpts = [lid_pt(th, a, n, H=H3) for a, n in [(0, 0), (-TAB - 14, 0), (-TAB - 14, T3), (0, T3)]]
    p.poly(tpts, mix(BIN, YEL, ktab))
    p.line(tpts + [tpts[0]], BIN_D, 4)
    p.circle(tab_end[0], tab_end[1], 11, fill=INK)
    # lid
    loc = [(0, 0), (L3, 0), (L3, T3 + 14), (L3 - 14, T3 + 14), (L3 - 14, T3), (0, T3)]
    pts = [lid_pt(th, a, n, H=H3) for a, n in loc]
    klid = prog(t, WT(6, 17) - 0.1, WT(6, 17) + 0.2)
    lc = mix(BIN, GREEN, klid * 0.0)
    p.poly(pts, lc)
    p.line(pts + [pts[0]], BIN_D, 4)
    p.line([lid_pt(th, 26, 8, H=H3), lid_pt(th, L3 - 30, 8, H=H3)], BIN_L, 6)
    p.circle(H3[0], H3[1] + T3 / 2, 16, fill=STEEL_D)
    p.circle(H3[0], H3[1] + T3 / 2, 7, fill=STEEL)
    # "flip it round": the push arrow turns into a pull arrow
    kfl = bump(t, a6 - 0.1, a6 + 0.2, WT(6, 9) + 0.5, WT(6, 9) + 0.8)
    if kfl > 0:
        spin = eio(prog(t, WT(6, 2) - 0.05, WT(6, 4) + 0.15))
        ang = -math.pi / 2 + math.pi * spin
        cx, cy = 880, 980
        a = (cx - math.cos(ang) * 70, cy - math.sin(ang) * 70)
        b = (cx + math.cos(ang) * 70, cy + math.sin(ang) * 70)
        p.arrow(a, b, mix(WHITE, YEL, spin), width=14 * kfl + 1, head=38 * kfl + 1)
        pill(p, 880, 860, "PUSH" if spin < 0.5 else "PULL", kfl, bg=WHITE if spin < 0.5 else YEL, size=34)
    pill(p, 470, 1010, "PULLS DOWN", bump(t, WT(6, 7) - 0.1, WT(6, 7) + 0.2, WT(6, 11) - 0.2, WT(6, 11)), bg=YEL, size=36)
    pill(p, 470, 1010, "TAB BEHIND THE HINGE", bump(t, WT(6, 11) - 0.1, WT(6, 11) + 0.2, WT(6, 17) - 0.2, WT(6, 17)), bg=YEL, size=32)
    ring(p, tab_end[0], tab_end[1], 30, bump(t, WT(6, 11) - 0.1, WT(6, 11) + 0.2, WT(6, 15), WT(6, 15) + 0.2), t, w=5)
    ring(p, H3[0], H3[1] + T3 / 2, 34, bump(t, WT(6, 14) - 0.1, WT(6, 14) + 0.2, WT(6, 17), WT(6, 17) + 0.2), t, w=5)
    pill(p, 470, 1010, "LID TIPS UP", prog(t, WT(6, 17) - 0.1, WT(6, 17) + 0.2), bg=GREEN, size=38)
    seesaw_icon(p, 860, 520, th * 0.8, prog(t, WT(6, 20) - 0.15, WT(6, 20) + 0.15))
    pill(p, 860, 640, "LIKE A SEESAW", prog(t, WT(6, 20) - 0.1, WT(6, 20) + 0.2), bg=WHITE, size=30)
    kd = bump(t, WT(6, 7) - 0.1, WT(6, 7) + 0.2, WT(6, 11) + 0.4, WT(6, 11) + 0.7)
    if kd > 0:
        nud = 8 * math.sin(t * 9)
        darrow(p, (tab_end[0] + 60, 920 + nud), (tab_end[0] + 60, 1060 + nud), YEL, w=12, head=32, k=kd)

# ---------------- scene 4: let go, gravity closes it (slow-mo replay) ----------------
def s4_u(t):
    tl = WT(7, 1)
    tw = WT(7, 7)
    return kf(t, [(0, 1), (tl + 0.1, 1), (tl + 0.55, 0, "in"), (tl + 0.67, 0.07, "o"), (tl + 0.8, 0, "in"),
                  (WT(7, 4) + 0.2, 0), (WT(7, 5) + 0.25, 1, "back"),
                  (tw + 0.1, 1), (WT(7, 18) + 0.15, 0, "lin")])

def s4_lift(t):
    tl = WT(7, 1)
    tw = WT(7, 7)
    return kf(t, [(0, 0), (tl - 0.05, 0), (tl + 0.15, 150, "o"),
                  (WT(7, 4), 150), (WT(7, 4) + 0.2, 0, "in"),
                  (tw - 0.05, 0), (tw + 0.25, 150, "o")])

@V.scene(7)
def gravity(p, t, L):
    tp = TP(p)
    u = s4_u(t)
    G = bin_state(u)
    tl = WT(7, 1)
    sh = 6 * math.sin((t - tl - 0.55) * 60) * (1 - prog(t, tl + 0.55, tl + 0.9)) if t > tl + 0.55 else 0.0
    tp.cx += sh
    tw = WT(7, 7)
    slow = prog(t, tw + 0.05, tw + 0.3) * (1 - prog(t, WT(7, 18) + 0.15, WT(7, 18) + 0.4))
    hl_lid = bump(t, WT(7, 7) - 0.1, WT(7, 7) + 0.15, WT(7, 11) - 0.2, WT(7, 11))
    hl_rod = bump(t, WT(7, 11) - 0.1, WT(7, 11) + 0.15, WT(7, 16) - 0.2, WT(7, 16))
    hl_lev = prog(t, WT(7, 16) - 0.1, WT(7, 16) + 0.15)
    draw_bin(tp, G, hl_lever=hl_lev, hl_rod=hl_rod, hl_lid=hl_lid)
    draw_shoe(tp, G, s4_lift(t))
    pill(p, 470, 560, "LET GO", bump(t, WT(7, 0) - 0.1, WT(7, 0) + 0.15, WT(7, 3) - 0.2, WT(7, 3)), bg=WHITE, size=40)
    pill(p, 700, 920, "THUD!", bump(t, tl + 0.55, tl + 0.7, tl + 1.0, tl + 1.2), bg=WHITE, size=38)
    kg = bump(t, WT(7, 3) - 0.1, WT(7, 3) + 0.2, WT(7, 6) - 0.2, WT(7, 6))
    if kg > 0:
        pill(p, 669, 470, "GRAVITY", kg, bg=YEL, size=42)
        nud = 10 * math.sin(t * 8)
        darrow(p, (669, 512 + nud), (669, 625 + nud), YEL, w=14, head=36, k=kg)
    pill(p, 880, 470, "SLOW-MO", slow, bg=WHITE, size=32)
    # the lid's weight, the rod back down, the pedal back up
    kw = bump(t, WT(7, 8) - 0.1, WT(7, 8) + 0.15, WT(7, 18) + 0.3, WT(7, 18) + 0.6)
    if kw > 0:
        c = lid_pt(G["th"], LID_L * 0.5, -10)
        darrow(p, (c[0], c[1] - 150), (c[0], c[1] - 30), WHITE, w=14, head=34, k=kw)
        pill(p, c[0], c[1] - 190, "WEIGHT", kw, bg=WHITE, size=34)
    kr = bump(t, WT(7, 11) - 0.1, WT(7, 11) + 0.15, WT(7, 18) + 0.3, WT(7, 18) + 0.6)
    if kr > 0:
        darrow(p, (895, 800), (895, 930), YEL, w=12, head=32, k=kr)
        pill(p, 880, 740, "ROD DOWN", kr, bg=YEL, size=30)
    kp = prog(t, WT(7, 16) - 0.1, WT(7, 16) + 0.15)
    if kp > 0:
        darrow(p, (230, 1135), (230, 1030), YEL, w=12, head=32, k=kp)
        pill(p, 190, 975, "PEDAL UP", kp, bg=YEL, size=30)

# ---------------- scene 5: a damper (an air piston) stops the slam ----------------
TPL = dict(cx=300, cy=840, s=0.68)
TPR = dict(cx=760, cy=840, s=0.68)

def s5_left(t):
    a8 = V.L(8)[0]
    s1 = a8 + 0.45
    s2 = WT(8, 16) - 0.25
    return kf(t, [(0, 1), (s1, 1), (s1 + 0.3, 0, "in"), (s1 + 0.4, 0.06, "o"), (s1 + 0.5, 0, "in"),
                  (WT(8, 5), 0), (WT(8, 6) + 0.3, 1, "back"),
                  (s2, 1), (s2 + 0.3, 0, "in"), (s2 + 0.4, 0.06, "o"), (s2 + 0.5, 0, "in")])

def s5_right(t):
    return kf(t, [(0, 1), (WT(8, 11) - 0.1, 1), (WT(8, 16) + 0.7, 0, "o")])

@V.scene(8)
def damper(p, t, L):
    a8, e8 = L(8)
    uL, uR = s5_left(t), s5_right(t)
    a8s = V.L(8)[0] + 0.45; s2 = WT(8, 16) - 0.25
    shL = 0.0
    for ts in (a8s + 0.3, s2 + 0.3):
        if t > ts:
            shL += 7 * math.sin((t - ts) * 60) * (1 - prog(t, ts, ts + 0.35))
    tl = TP(p, **TPL); tl.cx += shL
    tr = TP(p, **TPR)
    GL, GR = bin_state(uL), bin_state(uR)
    kdm = prog(t, WT(8, 4) - 0.1, WT(8, 4) + 0.2)
    draw_bin(tl, GL)
    draw_bin(tr, GR, damper=True)
    pill(p, 300, 1110, "NO DAMPER", prog(t, a8 - 0.2, a8 + 0.1), bg=RED, fg=WHITE, size=34)
    pill(p, 760, 1110, "DAMPER", kdm, bg=GREEN, size=34)
    # damper glow
    if kdm > 0:
        dx, dy = tr.T(862, 950)
        ring(p, dx, dy, 52, kdm * (1 - prog(t, WT(8, 6), WT(8, 6) + 0.2)), t, w=5)
    for ts in (a8s + 0.3, s2 + 0.3):
        kb = bump(t, ts, ts + 0.12, ts + 0.6, ts + 0.8)
        pill(p, 300, 560, "BANG!", kb, bg=WHITE, size=44)
        cross(p, 450, 560, 26, kb, shake_t=t - ts)
    # magnifier on the air piston
    km = prog(t, WT(8, 6) - 0.15, WT(8, 6) + 0.2)
    if km > 0:
        cx, cy, r = 800, 415, 100 * eback(km)
        dx, dy = tr.T(862, 900)
        p.line([(cx + 30, cy + r - 8), (dx, dy)], WHITE, 4)
        p.circle(cx, cy, r + 8, fill=WHITE)
        with p.flat():
            p.circle(cx, cy, r, fill=PANEL)
        if km > 0.9:
            pos = lerp(-30, 25, 1 - uR)          # the piston goes down as the lid closes
            p.rr([cx - 44, cy - 70, cx + 44, cy + 70], 10, outline=STEEL, width=6)
            p.rect([cx - 38, cy + pos - 2, cx + 38, cy + 70 - 6], fill=mix(SKY, PANEL, 0.55))
            p.rr([cx - 40, cy + pos - 10, cx + 40, cy + pos + 4], 4, fill=STEEL)
            p.line([(cx, cy + pos - 10), (cx, cy - 104)], STEEL, 9)
            closing = WT(8, 11) - 0.1 < t < WT(8, 16) + 0.7
            if closing:
                for j in range(5):
                    q = ((t * 2.2 + j / 5) % 1.0)
                    p.circle(cx + 48 + q * 40, cy + 58 + math.sin(q * 9 + j) * 6, 6 * (1 - q) + 2, fill=WHITE)
            label(p, cx - 4, cy + 40, "AIR", 24, WHITE)
    pill(p, 500, 400, "AIR PISTON", bump(t, WT(8, 7) - 0.1, WT(8, 7) + 0.2, WT(8, 12) - 0.2, WT(8, 12)), bg=SKY, size=32)
    kgl = prog(t, WT(8, 12) - 0.1, WT(8, 12) + 0.2)
    pill(p, 490, 400, "GLIDES SHUT", kgl, bg=GREEN, size=34)
    tick(p, 660, 400, 24, prog(t, WT(8, 13), WT(8, 13) + 0.25))

# ---------------- scene 6: credited to Lillian Gilbreth; you never touch a dirty lid ----------------
def hand_icon(p, cx, cy, s, col=WHITE):
    p.rr([cx - 40 * s, cy - 30 * s, cx + 40 * s, cy + 50 * s], 22 * s, fill=col)
    for i in range(4):
        x = cx - 33 * s + i * 22 * s
        p.rr([x - 9 * s, cy - 78 * s + abs(i - 1.5) * 8 * s, x + 9 * s, cy - 10 * s], 9 * s, fill=col)
    p.rr([cx + 30 * s, cy - 10 * s, cx + 66 * s, cy + 10 * s], 10 * s, fill=col)
    p.rr([cx - 34 * s, cy + 48 * s, cx + 34 * s, cy + 80 * s], 8 * s, fill=mix(col, SLATE_L, 0.6))

def germ(p, x, y, r, t, ph):
    rr_ = r * (1 + 0.12 * math.sin(t * 6 + ph))
    for i in range(8):
        a = i * math.pi / 4 + ph
        p.line([(x, y), (x + math.cos(a) * rr_ * 1.6, y + math.sin(a) * rr_ * 1.6)], GERM, 3)
    p.circle(x, y, rr_, fill=GERM)
    p.circle(x - rr_ * .3, y - rr_ * .2, rr_ * .22, fill=INK)
    p.circle(x + rr_ * .3, y - rr_ * .2, rr_ * .22, fill=INK)

@V.scene(9)
def history(p, t, L):
    a9, e9 = L(9)
    k = eback(prog(t, a9 - 0.25, a9 + 0.15))
    if k > 0:
        cx, cy, w, h = 540, 590, 860 * k, 360 * k
        x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
        p.rr([x0, y0, x1, y1], 18, fill=PRINT, shadow=True)
        if k > 0.95:
            with p.flat():
                for gx in range(int(x0) + 30, int(x1), 40):
                    p.line([(gx, y0 + 6), (gx, y1 - 6)], PRINT_L, 1)
                for gy in range(int(y0) + 30, int(y1), 40):
                    p.line([(x0 + 6, gy), (x1 - 6, gy)], PRINT_L, 1)
            # kitchen plan: an L of counters, a sink, a hob, a fridge
            pr = lambda box: p.rect(box, outline=WHITE, width=4)
            pr([150, 440, 760, 510]); pr([690, 510, 760, 740])
            p.rr([300, 452, 390, 498], 12, outline=WHITE, width=4)
            for i, (hx, hy) in enumerate([(520, 465), (560, 465), (520, 495), (560, 495)]):
                p.circle(hx, hy, 12, outline=WHITE, width=3)
            pr([800, 440, 920, 560]); label(p, 860, 500, "FRIDGE", 22, WHITE)
            label(p, 345, 476, "SINK", 20, WHITE)
            label(p, 625, 476, "HOB", 22, WHITE)
            # the pedal bin on the plan, opening by itself
            ub = 0.5 - 0.5 * math.cos(max(0.0, t - a9 - 0.4) * 3.0)
            G = bin_state(ub)
            tpb = TP(p, cx=330, cy=655, s=0.3)
            draw_bin(tpb, G, hl_lever=0.6, plinth=True)
            ring(p, 363, 668, 84, bump(t, WT(9, 1) - 0.1, WT(9, 1) + 0.2, WT(9, 6), WT(9, 6) + 0.3), t, w=5)
            label(p, 600, 720, "KITCHEN PLAN", 24, mix(WHITE, PRINT_L, 0.3))
    pill(p, 540, 815, "ENGINEER", prog(t, WT(9, 6) - 0.1, WT(9, 6) + 0.15), bg=WHITE, size=32)
    pill(p, 540, 892, "LILLIAN GILBRETH", prog(t, WT(9, 7) - 0.1, WT(9, 7) + 0.2), bg=YEL, size=46)
    k12 = prog(t, WT(9, 12) - 0.2, WT(9, 12))
    if k12 > 0:
        big_number(p, t, WT(9, 12) - 0.25, 12, cx=200, cy=1030, size=130, start=1, dur=0.5)
        label(p, 200, 1118, "CHILDREN", 28, WHITE)
    kh = prog(t, WT(9, 18) - 0.15, WT(9, 18) + 0.15)
    if kh > 0:
        p.rr([430, 1090, 630, 1116], 10, fill=STEEL_D)
        for i, gx in enumerate((470, 530, 590)):
            germ(p, gx, 1078 - (i % 2) * 6, 12 * eback(kh), t, i)
        hy = lerp(960, 1010, eo(prog(t, WT(9, 18) - 0.1, WT(9, 18) + 0.3)))
        hand_icon(p, 530, hy, 0.7 * eback(kh))
        cross(p, 530, 1010, 60, prog(t, WT(9, 20) - 0.05, WT(9, 20) + 0.2), shake_t=t - WT(9, 20))
    kft = prog(t, WT(9, 20) + 0.1, WT(9, 20) + 0.35)
    if kft > 0:
        G = bin_state(0.5 - 0.5 * math.cos(max(0.0, t - WT(9, 20)) * 5))
        tpf = TP(p, cx=852, cy=985, s=0.34)
        draw_bin(tpf, G)
        draw_shoe(tpf, G, 0.0)
        tick(p, 975, 1112, 26, prog(t, WT(9, 21), WT(9, 21) + 0.25))

# ---------------- scene 7: which bin is yours? + follow ----------------
def push_top_bin(p, cx, cy, press, opn, col=SKY):
    w, h = 150, 270
    p.rr([cx - w / 2, cy - h / 2 + 20, cx + w / 2, cy + h / 2], 16, fill=col)
    p.rect([cx - w / 2 + 12, cy - h / 2 + 30, cx - w / 2 + 30, cy + h / 2 - 12], fill=mix(col, WHITE, 0.35))
    H = (cx + w / 2, cy - h / 2 + 20)
    th = math.radians(80) * opn
    loc = [(0, 0), (w, 0), (w, 18), (0, 18)]
    pts = [lid_pt(th, a, n, H=H) for a, n in loc]
    p.poly(pts, mix(col, INK, 0.15))
    p.line(pts + [pts[0]], mix(col, INK, 0.45), 3)
    bx = lid_pt(th, w - 34, -6 + 5 * press, H=H)
    p.rr([bx[0] - 18, bx[1] - 8, bx[0] + 18, bx[1] + 6], 6, fill=WHITE)

def swing_bin(p, cx, cy, ang, col=GREEN):
    w, h = 150, 250
    p.rr([cx - w / 2, cy - h / 2 + 40, cx + w / 2, cy + h / 2], 16, fill=col)
    p.rect([cx - w / 2 + 12, cy - h / 2 + 50, cx - w / 2 + 30, cy + h / 2 - 12], fill=mix(col, WHITE, 0.35))
    top = cy - h / 2 + 40
    p.poly([(cx - w / 2, top), (cx - w / 2 + 14, top - 70), (cx + w / 2 - 14, top - 70), (cx + w / 2, top)], mix(col, INK, 0.15))
    p.rect([cx - 46, top - 62, cx + 46, top - 6], fill=INK)
    a0 = (cx - math.sin(ang) * 0, top - 34)
    dx, dy = math.cos(ang) * 44, math.sin(ang) * 44
    p.line([(cx - dx, top - 34 - dy), (cx + dx, top - 34 + dy)], mix(col, WHITE, 0.25), 12)
    p.circle(cx, top - 34, 6, fill=STEEL)

@V.scene(10, 11)
def outro(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    gone = eio(prog(t, a11 - 0.25, a11 + 0.15))
    if gone < 1:
        dy = 1300 * gone
        kin = prog(t, a10 - 0.3, a10 + 0.1)
        # pedal bin
        tp1 = TP(p, cx=205, cy=770 + dy, s=0.42)
        tpd = WT(10, 5)
        u1 = kf(t, [(0, 0), (tpd - 0.1, 0), (tpd + 0.25, 1, "back"), (tpd + 1.3, 1), (tpd + 1.7, 0, "in")])
        if kin > 0:
            G = bin_state(u1)
            draw_bin(tp1, G)
            draw_shoe(tp1, G, kf(t, [(0, 60), (tpd - 0.2, 60), (tpd - 0.05, 0, "in"), (tpd + 1.25, 0), (tpd + 1.45, 60, "o")]))
        pill(p, 250, 930 + dy, "PEDAL", prog(t, WT(10, 5) - 0.1, WT(10, 5) + 0.15), bg=YEL, size=34)
        # push-top
        tpt = WT(10, 6)
        pr = bump(t, tpt - 0.15, tpt, tpt + 0.1, tpt + 0.25)
        op = kf(t, [(0, 0), (tpt + 0.05, 0), (tpt + 0.35, 1, "back"), (tpt + 1.4, 1), (tpt + 1.8, 0, "in")])
        if kin > 0:
            push_top_bin(p, 560, 770 + dy, pr, op)
            if pr > 0:
                darrow(p, (440, 560 + dy), (440, 630 + dy), WHITE, w=10, head=26, k=pr)
        pill(p, 560, 930 + dy, "PUSH-TOP", prog(t, WT(10, 6) - 0.1, WT(10, 6) + 0.15), bg=SKY, size=34)
        # swing lid
        tsw = WT(10, 8)
        amp = math.radians(55) * prog(t, tsw - 0.1, tsw + 0.1) * math.exp(-max(0.0, t - tsw) * 1.2)
        ang = amp * math.sin(max(0.0, t - tsw) * 9)
        if kin > 0:
            swing_bin(p, 875, 780 + dy, ang)
        pill(p, 875, 930 + dy, "SWING LID", prog(t, WT(10, 8) - 0.1, WT(10, 8) + 0.15), bg=GREEN, size=34)
        pill(p, 540, 440 + dy, "WHICH IS YOURS?", prog(t, a10 - 0.1, a10 + 0.2), bg=WHITE, size=46)
        kc = prog(t, WT(10, 10) - 0.1, WT(10, 10) + 0.2)
        comment_bubble(p, 870, 1065 + dy, kc, t, sc0=0.42)
        pill(p, 470, 1070 + dy, "TELL ME IN THE COMMENTS", kc, bg=WHITE, size=34)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    if fk > 0:
        pill(p, 575, 560, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 560, fk, t, a11 + 0.05)
        p.text((540, 720), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 850), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        if fk > 0.95:
            G = bin_state(kf(t, [(0, 0), (a11 + 0.5, 0), (a11 + 0.8, 1, "back")]))
            tpf = TP(p, cx=560, cy=1010, s=0.3)
            draw_bin(tpf, G)
        tick(p, 760, 1040, 28, prog(t, a11 + 1.1, a11 + 1.35))

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    out = [(0.22, "clunk"), (0.45, "whoosh"), (0.6, "pop"), (0.25, "pop")]
    out += [(2.85, "slam"), (3.2, "clunk"), (WT(0, 5), "pop"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(WT(1, 2), "pop"), (WT(1, 9), "pop"), (WT(1, 12), "pop")]
    out += [(tt, "tick") for tt in (6.85, 7.55)]
    out += [(9.6 + 0.4, "slam"), (11.73, "clunk"), (WT(2, 3), "pop"), (WT(2, 15), "pop"), (WT(2, 19), "ding")]
    out += [(WT(3, 5), "pop"), (WT(3, 10), "pop"), (WT(3, 11), "whoosh"), (WT(3, 18), "ding")]
    out += [(L(4)[0] + 0.55, "thud"), (WT(4, 4), "pop"), (WT(4, 5), "ding"), (WT(4, 7), "pop"), (WT(4, 12), "pop")]
    a5 = L(5)[0]
    out += [(a5 + 0.15, "clunk"), (a5 + 0.5, "whoosh"), (WT(5, 5), "pop"), (WT(5, 8), "pop"), (WT(5, 14), "pop")]
    out += [(WT(6, 2), "whoosh"), (WT(6, 7), "pop"), (WT(6, 11), "pop"), (WT(6, 17), "ding"), (WT(6, 20), "pop")]
    out += [(WT(6, 18), "tick"), (WT(6, 21), "tick")]
    tl = WT(7, 1)
    out += [(WT(7, 0), "pop"), (tl + 0.55, "slam"), (WT(7, 3), "pop"), (WT(7, 4) + 0.2, "clunk"), (WT(7, 7) + 0.1, "whoosh"),
            (WT(7, 8), "pop"), (WT(7, 11), "pop"), (WT(7, 16), "pop"), (WT(7, 18) + 0.15, "thud")]
    a8 = L(8)[0]
    out += [(a8 + 0.75, "slam"), (WT(8, 4), "pop"), (WT(8, 6), "pop"), (WT(8, 7), "pop"),
            (WT(8, 11), "hiss"), (WT(8, 12), "pop"), (WT(8, 13), "ding"), (WT(8, 16) + 0.05, "slam")]
    out += [(L(9)[0], "pop"), (WT(9, 6), "pop"), (WT(9, 7), "pop"), (WT(9, 12) - 0.25, "pop"), (WT(9, 18), "pop"),
            (WT(9, 20), "thud"), (WT(9, 20) + 0.1, "clunk"), (WT(9, 21), "ding")]
    out += [(L(10)[0], "pop"), (WT(10, 5), "clunk"), (WT(10, 6), "click"), (WT(10, 8), "whoosh"), (WT(10, 10), "pop")]
    a11 = L(11)[0]
    out += [(a11 + 0.05, "pop"), (a11 + 0.8, "clunk"), (a11 + 1.1, "ding")]
    return out

if __name__ == "__main__":
    V.main()
