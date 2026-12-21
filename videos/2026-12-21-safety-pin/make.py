"""Episode 53 (long): How does a safety pin stay shut? Posts 19:00 on 21 Dec 2026.
    python3 -I videos/2026-12-21-safety-pin/make.py tts | stills ... | render videos/2026-12-21-safety-pin.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K
from PIL import ImageChops

V = Video(
    "safety-pin", episode=53, title="How does a safety pin stay *shut*?", music="pluck", holds={11: 0.4},
    lines=[
        "That little hole in your safety pin is a spring.",
        "It's always trying to fling the pin open, and that push is exactly what keeps it shut.",
        "Look at the bend. The wire wraps round itself into a coil.",
        "Close the pin, and you bend that coil. Now it's full of tension, pushing the point outwards.",
        "Slip the point into the clasp and let go. The spring snaps it into place.",
        "The clasp covers the sharp point, and the spring keeps it pressed in there.",
        "To get it out, you have to push the point back against the spring, then slide it free.",
        "Pins with a spring loop are ancient. Bronze Age brooches had one over three thousand years ago.",
        "But they held the point on a simple hook.",
        "In eighteen forty-nine, American inventor Walter Hunt patented a pin with a clasp that covers the point.",
        "He made it to pay off a fifteen-dollar debt, then sold the rights for four hundred dollars.",
        "The safety pin in your drawer is still built almost exactly the same way.",
        "What's the strangest thing you've ever fixed with a safety pin? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "That little *hole* in your safety pin is a *spring*.",
        "It's always trying to fling the pin *open*, and that push is exactly what keeps it *shut*.",
        "Look at the bend. The wire wraps round itself into a *coil*.",
        "Close the pin, and you bend that coil. Now it's full of *tension*, pushing the point *outwards*.",
        "Slip the point into the *clasp* and let go. The spring *snaps* it into place.",
        "The clasp *covers* the sharp point, and the spring keeps it *pressed* in there.",
        "To get it out, you have to *push* the point back against the spring, then *slide* it free.",
        "Pins with a spring loop are *ancient*. Bronze Age brooches had one over *3,000* years ago.",
        "But they held the point on a simple *hook*.",
        "In *1849*, American inventor *Walter* *Hunt* patented a pin with a clasp that covers the point.",
        "He made it to pay off a *$15* debt, then sold the rights for *$400*.",
        "The safety pin in your drawer is still built almost *exactly* the *same* way.",
        "What's the *strangest* thing you've ever fixed with a safety pin? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(53)
    if kind == "click":                     # the point snapping into the clasp: a small metallic tick
        n = int(0.04 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(4) / 4, "same")
        return (0.35 * hi + 0.25 * np.sin(2 * np.pi * 2800 * tt) + 0.15 * np.sin(2 * np.pi * 4100 * tt)) * np.exp(-tt / 0.007)
    if kind == "twang":                     # a wire spring flicking open
        n = int(0.4 * sr); tt = np.arange(n) / sr
        f = 520 + 90 * np.exp(-tt * 18)
        return 0.4 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt / 0.09) * (1 + 0.5 * np.sin(2 * np.pi * 22 * tt))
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

def clipped(p, mask_fn, draw):
    """Draw with `draw(q)` on a fresh layer, keep only what falls inside mask_fn(ImageDraw) (2x coords)."""
    lay = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    q = Pen(lay); q.shade = p.shade
    draw(q)
    mask = Image.new("L", p.img.size, 0)
    mask_fn(ImageDraw.Draw(mask))
    lay.putalpha(ImageChops.multiply(lay.getchannel("A"), mask))
    p.img.alpha_composite(lay)

def ring(p, cx, cy, r, k, t, col=YEL, w=8):
    if k <= 0: return
    p.circle(cx, cy, r + 6 * pulse(t, 0.7), outline=col, width=max(1, w * clamp(k)))

def up_arrows(p, xs, y_top, t, k, col=YEL, length=58):
    """Little arrows pushing upwards (the spring's push), pulsing."""
    if k <= 0: return
    u = (t * 1.6) % 1.0
    for x in xs:
        y0 = y_top + length + 14 * (1 - u)
        p.arrow((x, y0), (x, y0 - length * clamp(k)), col, width=9, head=24)

def finger(p, x, tip_y, k=1.0):
    """A plain fingertip pressing down from above (flat icon)."""
    if k <= 0: return
    w = 70
    p.rr([x - w / 2, tip_y - 330, x + w / 2, tip_y], 35, fill=(232, 182, 146), outline=(150, 100, 74), width=3)
    p.rr([x - 20, tip_y - 70, x + 20, tip_y - 22], 12, fill=(246, 214, 196))

# ---------------- palette ----------------
WIRE, WIRE_D, WIRE_B = (218, 224, 234), (62, 70, 86), (150, 158, 174)
CLASP_C, CLASP_D = (186, 194, 210), (88, 96, 114)
BRONZE, BRONZE_D, BRONZE_B = (208, 146, 66), (116, 76, 30), (160, 108, 44)
PAPER, PAPER_INK, PAPER_MUTE = (240, 232, 210), (44, 46, 56), (120, 112, 96)
PANEL = (16, 26, 44)

# ---------------- the safety pin (side view) ----------------
def wire(p, pts, w, col=WIRE, edge=WIRE_D):
    p.line(pts, edge, w + max(3, w * 0.35))
    p.line(pts, col, w)

def coil(p, cx, cy, R, w, col=WIRE, edge=WIRE_D, back=WIRE_B, glow=0.0):
    ow = w + max(3, w * 0.35)
    p.circle(cx + w * 0.55, cy + w * 0.12, R, outline=edge, width=ow)
    p.circle(cx + w * 0.55, cy + w * 0.12, R, outline=back, width=w)
    c = mix(col, ORANGE, glow)
    p.circle(cx, cy, R, outline=edge, width=ow)
    p.circle(cx, cy, R, outline=c, width=w)

def pin_geom(cx, cy, sc, ang, L=660, R=52):
    R, L = R * sc, L * sc
    a = math.radians(ang)
    n = (-math.sin(a), -math.cos(a)); d = (math.cos(a), -math.sin(a))
    T = (cx + R * n[0], cy + R * n[1])
    La = L - 18 * sc
    E = (T[0] + La * d[0], T[1] + La * d[1])
    return dict(R=R, L=L, T=T, E=E, d=d, n=n, C=(cx, cy), B0=(cx, cy + R), B1=(cx + L, cy + R))

def arm_y(g, x):
    T, d = g["T"], g["d"]
    return T[1] + (x - T[0]) * d[1] / d[0]

def clasp_side(p, g, sc, ring_k=0.0, ink=False, t=0.0):
    x1, yb = g["B1"]; ya = g["C"][1] - g["R"]
    box = [x1 - 96 * sc, ya - 26 * sc, x1 + 18 * sc, yb + 20 * sc]
    if ring_k > 0:
        gr = 14 * sc + 5 * sc * pulse(t, 0.7)
        p.rr([box[0] - gr, box[1] - gr, box[2] + gr, box[3] + gr], 34 * sc, outline=YEL, width=max(2, 8 * sc * clamp(ring_k)))
    if ink:
        p.rr(box, 22 * sc, fill=PAPER, outline=PAPER_INK, width=max(2, 3 * sc))
        lc = PAPER_INK
    else:
        p.rr(box, 22 * sc, fill=CLASP_C, outline=CLASP_D, width=max(2, 4 * sc))
        lc = CLASP_D
    p.line([(box[0] + 16 * sc, ya + 10 * sc), (box[2] - 14 * sc, ya + 10 * sc)], lc, max(2, 4 * sc))
    p.line([(box[0] + 16 * sc, yb - 6 * sc), (box[2] - 14 * sc, yb - 6 * sc)], lc, max(2, 3 * sc))
    return box

def safety_pin(p, cx, cy, sc=1.0, ang=0.0, glow=0.0, clasp_ring=0.0, coil_ring=0.0, ink=False, t=0.0):
    g = pin_geom(cx, cy, sc, ang)
    col, edge, back = (PAPER, PAPER_INK, PAPER) if ink else (WIRE, WIRE_D, WIRE_B)
    w = 17 * sc
    R = g["R"]
    if coil_ring > 0:
        p.circle(cx + 4 * sc, cy, R + 30 * sc + 6 * sc * pulse(t, 0.7), outline=YEL, width=max(2, 9 * sc * clamp(coil_ring)))
    coil(p, cx, cy, R, w, col, edge, back, glow)
    wire(p, [g["B0"], g["B1"]], w, col, edge)
    T, E, d = g["T"], g["E"], g["d"]
    tl = 60 * sc
    t0 = (E[0] - tl * d[0], E[1] - tl * d[1])
    wire(p, [T, t0], w, col, edge)
    nx, ny = -d[1], d[0]
    ow = w / 2 + max(2, w * 0.18)
    p.poly([(t0[0] + nx * ow, t0[1] + ny * ow), (E[0] + d[0] * 3 * sc, E[1] + d[1] * 3 * sc), (t0[0] - nx * ow, t0[1] - ny * ow)], edge)
    p.poly([(t0[0] + nx * w / 2, t0[1] + ny * w / 2), (E[0] - d[0] * 2 * sc, E[1] - d[1] * 2 * sc), (t0[0] - nx * w / 2, t0[1] - ny * w / 2)], col)
    g["box"] = clasp_side(p, g, sc, clasp_ring, ink, t)
    return g

# ---------------- asks (comment + follow), top slot ----------------
TOP = 372
ASK = (4.4, 8.4)
FOLLOW = (8.9, 12.8)
QTEXT = "WHAT HAVE YOU FIXED WITH ONE?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.34)
        pill(p, 585, TOP, QTEXT, kq, bg=WHITE, size=32)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 0: hook ("hole" -> spring), flings open, locks shut ----------------
P0 = (205, 930)
def s0_times():
    return WT(0, 9) - 0.05, WT(1, 9) - 0.1, WT(1, 16) - 0.05

@V.scene(0, 1)
def hook(p, t, L):
    a0, e0 = L(0); a1, e1 = L(1)
    t_sp, t_cl, t_shut = s0_times()
    strain = 0.9 * math.sin(t * 38) * bump(t, 0.9, 1.2, t_sp - 0.1, t_sp)
    k_open = eback(prog(t, t_sp, t_sp + 0.4))
    bob = 2.2 * math.sin((t - t_sp) * 8) * math.exp(-(t - t_sp) * 2.2) if t > t_sp + 0.4 else 0.0
    ang = 30 * k_open + bob + strain
    ang = lerp(ang, 0.0, eio(prog(t, t_cl, t_shut)))
    if t > t_shut:
        ang += -1.6 * math.sin((t - t_shut) * 30) * math.exp(-(t - t_shut) * 9)
    glow = bump(t, t_sp - 0.05, t_sp + 0.1, t_sp + 0.6, t_sp + 1.2)
    k_ring = bump(t, 0.25, 0.55, a1 + 0.2, a1 + 0.5)
    locked = prog(t, t_shut, t_shut + 0.25)
    g = safety_pin(p, P0[0], P0[1], 1.12, ang, glow=glow, coil_ring=k_ring, clasp_ring=locked, t=t)
    # "HOLE?" -> crossed -> "SPRING!"
    kh = bump(t, 0.35, 0.65, t_sp + 0.3, t_sp + 0.5)
    pill(p, 220, 1095, "HOLE?", kh, bg=WHITE, size=46)
    cross(p, 220, 1095, 40, bump(t, t_sp, t_sp + 0.15, t_sp + 0.3, t_sp + 0.5), shake_t=t - t_sp)
    pill(p, 220, 1095, "SPRING!", bump(t, t_sp + 0.45, t_sp + 0.75, t_cl, t_cl + 0.3), bg=YEL, size=46)
    # trying to open: arrows push the arm further open
    k_try = bump(t, WT(1, 1), WT(1, 1) + 0.3, t_cl - 0.1, t_cl + 0.2)
    if k_try > 0:
        u = (t * 1.5) % 1.0
        for frac in (0.45, 0.8):
            T, d, n = g["T"], g["d"], g["n"]
            mx, my = T[0] + d[0] * 700 * frac, T[1] + d[1] * 700 * frac
            s = 12 + 16 * u
            p.arrow((mx + n[0] * s, my + n[1] * s), (mx + n[0] * (s + 62 * k_try), my + n[1] * (s + 62 * k_try)), YEL, width=10, head=26)
        pill(p, 640, 1095, "TRYING TO OPEN", k_try, bg=YEL, size=40)
    # locked: the same push now presses the point up into the clasp
    up_arrows(p, (690, 785), g["C"][1] - g["R"] + 16, t, locked)
    pill(p, 520, 1095, "PUSH = LOCKED", prog(t, t_shut + 0.15, t_shut + 0.45), bg=GREEN, size=44)
    tick(p, 800, 1095, 30, prog(t, t_shut + 0.35, t_shut + 0.6))
    early_asks(p, t)

# ---------------- scene 1: zoom into the coil, trace the wire, close it, tension ----------------
PANEL_BOX = [80, 450, 1000, 1150]
OPEN1 = 20.0
def s1_ang(t):
    a2, _ = V.L(2)
    k_open = eback(prog(t, a2 - 0.25, a2 + 0.2))
    ang = OPEN1 * k_open
    t_c0, t_c1 = WT(3, 0) - 0.05, WT(3, 2) + 0.15
    ang = lerp(ang, 0.0, eio(prog(t, t_c0, t_c1)))
    if t > WT(3, 13):
        ang += 0.6 * math.sin(t * 34)          # straining against the finger
    return ang

def coil_path(cx, cy, R, ang, L):
    """Wire path for the tracer: along the bar from the right, 1.5 turns round the coil, out along the arm."""
    pts = [(cx + L, cy + R), (cx, cy + R)]
    phi_end = 270 - ang + 360
    for k in range(1, 61):
        ph = math.radians(lerp(90, phi_end, k / 60))
        pts.append((cx + R * math.cos(ph), cy + R * math.sin(ph)))
    a = math.radians(ang)
    T = pts[-1]
    pts.append((T[0] + L * math.cos(a), T[1] - L * math.sin(a)))
    return pts

def partial(pts, u):
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(segs); d = u * tot
    out = [pts[0]]
    for i, s in enumerate(segs):
        if d <= s:
            k = d / max(s, 1e-6)
            out.append((lerp(pts[i][0], pts[i + 1][0], k), lerp(pts[i][1], pts[i + 1][1], k)))
            return out
        out.append(pts[i + 1]); d -= s
    return out

@V.scene(2, 3)
def coil_zoom(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    kz = eio(prog(t, a2 - 0.25, WT(2, 3) + 0.1))
    sc = lerp(1.0, 2.1, kz)
    cx, cy = lerp(220, 300, kz), lerp(860, 800, kz)
    ang = s1_ang(t)
    glow = 0.75 * prog(t, WT(3, 5), WT(3, 7) + 0.2)
    bx = PANEL_BOX
    with p.flat():
        p.rr(bx, 48, fill=PANEL, outline=SLATE_L, width=4)

    def draw(q):
        g = safety_pin(q, cx, cy, sc, ang, glow=glow, t=t)
        # tracer along the wire during line 2
        u = eio(prog(t, WT(2, 4), WT(2, 11) + 0.2))
        k_tr = bump(t, WT(2, 4) - 0.1, WT(2, 4), a3 + 0.2, a3 + 0.5)
        if k_tr > 0 and u > 0:
            path = coil_path(cx, cy, g["R"], ang, 760)
            seg = partial(path, u)
            if len(seg) > 1:
                q.line(seg, YEL, 9 * sc * clamp(k_tr))
            hx, hy = seg[-1]
            q.circle(hx, hy, 15 * sc * clamp(k_tr), fill=YEL)
        # finger closing the pin during line 3
        xf = 760
        kin = prog(t, WT(3, 0) - 0.45, WT(3, 0) - 0.05)
        if kin > 0:
            ya = arm_y(g, xf) - 15 * sc / 2 - 3
            finger(q, xf, lerp(470, ya, eo(kin)))
        # the coil's push: arrows up from the closed arm
        if t > WT(3, 13) - 0.2:
            up_arrows(q, (500, 620), g["C"][1] - g["R"] - 92, t, prog(t, WT(3, 13) - 0.2, WT(3, 13) + 0.2), length=64)

    clipped(p, lambda d: d.rounded_rectangle([v * S for v in bx], radius=48 * S, fill=255), draw)
    # labels
    pill(p, 300, 1075, "COIL", bump(t, WT(2, 11), WT(2, 11) + 0.3, a3 - 0.2, a3 + 0.1), bg=YEL, size=48)
    pill(p, 300, 1075, "BENT = LOADED", bump(t, WT(3, 5), WT(3, 5) + 0.3, e3 + 0.5, e3 + 0.8), bg=ORANGE, size=40)
    kt = prog(t, WT(3, 12) - 0.1, WT(3, 12) + 0.2)
    if kt > 0:
        fill = eo(prog(t, WT(3, 12), WT(3, 12) + 0.9))
        p.text((600, 1028), "TENSION", f2("dm", 30), WHITE, anchor="lm")
        p.rr([600, 1048, 940, 1088], 20, fill=SLATE)
        p.rr([600, 1048, 600 + max(40, 340 * fill), 1088], 20, fill=mix(YEL, ORANGE, fill))
    pill(p, 760, 520 + 10, "PUSHES OUT", prog(t, WT(3, 13), WT(3, 13) + 0.3), bg=YEL, size=40)
    early_asks(p, t)

# ---------------- scene 2: end view of the clasp: in, snap, covered, held, pushed out ----------------
EV = (540, 915); EVR = 220
MINI = (190, 545); MSC = 0.72
CLASP_PATH = [(-58, 152), (-20, 160), (30, 152), (78, 114), (100, 42), (100, -60), (82, -120), (40, -142),
              (-20, -140), (-66, -120), (-88, -90), (-92, -50)]
P_OUTUP, P_OUT, P_DOWN, P_LOCK, P_TUG = (-160, -110), (-160, 18), (12, 18), (12, -98), (-46, -98)

def s2_keys():
    t_snap = WT(4, 8) + 0.05
    t_tug = WT(5, 9)
    return [
        (V.L(4)[0] - 0.6, P_OUTUP, "io"),
        (WT(4, 0), P_OUTUP, "io"),
        (WT(4, 2) + 0.1, P_OUT, "io"),
        (WT(4, 5) + 0.05, P_DOWN, "io"),
        (t_snap, P_DOWN, "io"),
        (t_snap + 0.25, P_LOCK, "back"),
        (t_tug, P_LOCK, "io"),
        (t_tug + 0.3, P_TUG, "io"),
        (t_tug + 0.55, P_TUG, "io"),
        (t_tug + 0.85, P_LOCK, "back"),
        (WT(6, 7) - 0.05, P_LOCK, "io"),
        (WT(6, 10), P_DOWN, "io"),
        (WT(6, 15) - 0.1, P_DOWN, "io"),
        (WT(6, 17) - 0.05, P_OUT, "io"),
        (WT(6, 17) + 0.05, P_OUT, "io"),
        (WT(6, 17) + 0.4, P_OUTUP, "back"),
    ]

def s2_pos(t):
    K_ = s2_keys()
    if t <= K_[0][0]: return K_[0][1]
    for (ta, pa, _), (tb, pb, kind) in zip(K_, K_[1:]):
        if t < tb:
            k = prog(t, ta, tb)
            k = eback(k) if kind == "back" else eio(k)
            return (lerp(pa[0], pb[0], k), lerp(pa[1], pb[1], k))
    return K_[-1][1]

def side_ang(pos):
    x, y = pos
    u = (18 - y) / (18 + 98)
    if x < -100:
        return lerp(-2.0, 11.0, (18 - y) / 128)
    return lerp(-2.0, 0.0, u)

@V.scene(4, 6)
def clasp_end(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5); a6, e6 = L(6)
    pos = s2_pos(t)
    ox, oy = EV
    t_snap = WT(4, 8) + 0.05
    covered = bump(t, WT(5, 2) - 0.1, WT(5, 2) + 0.2, e5 - 0.1, e5 + 0.2)
    # mini side view + magnifier link
    g = pin_geom(MINI[0], MINI[1], MSC, 0)
    mx, my = g["B1"][0] - 30 * MSC, (g["C"][1] - g["R"] + g["B1"][1]) / 2
    p.line([(mx - 74, my + 20), (ox - EVR, oy)], MUTED, 3)
    p.line([(mx + 74, my + 20), (ox + EVR, oy)], MUTED, 3)
    safety_pin(p, MINI[0], MINI[1], MSC, side_ang(pos), clasp_ring=covered, t=t)
    p.circle(mx, my, 74, outline=YEL, width=6)
    # big end-view panel
    p.circle(ox, oy, EVR + 10, fill=YEL)
    with p.flat():
        p.circle(ox, oy, EVR, fill=PANEL)
    p.text((ox, oy - EVR + 34), "END VIEW", f2("dm", 26), MUTED)
    # bar (held in the clasp's fold)
    p.circle(ox, oy + 112, 30, fill=WIRE, outline=WIRE_D, width=4)
    p.text((ox, oy + 113), "BAR", f2("dm", 18), INK)
    # clasp sheet (cross-section)
    pts = [(ox + x, oy + y) for x, y in CLASP_PATH]
    if covered > 0:
        p.line(pts, YEL, 44 * clamp(covered) + 1)
    p.line(pts, CLASP_D, 32)
    p.line(pts, CLASP_C, 24)
    # the pin (its point, end-on)
    px, py = ox + pos[0], oy + pos[1]
    p.circle(px, py, 28, fill=WIRE, outline=WIRE_D, width=4)
    p.text((px, py + 1), "PIN", f2("dm", 18), INK)
    # spring push while it sits in the clasp
    held = bump(t, t_snap + 0.2, t_snap + 0.45, WT(6, 7) - 0.1, WT(6, 7) + 0.1)
    if held > 0:
        u = (t * 1.6) % 1.0
        y0 = py + 92 + 10 * (1 - u)
        p.arrow((px, y0), (px, y0 - 50 * held), YEL, width=10, head=24)
        pill(p, 870, oy - 10, "SPRING PUSH", held, bg=YEL, size=30)
    # against the spring (pushing down): the arrow turns red and points back up
    agn = bump(t, WT(6, 7), WT(6, 7) + 0.2, WT(6, 15) - 0.1, WT(6, 15) + 0.1)
    if agn > 0:
        p.arrow((px, py - 150), (px, py - 46), WHITE, width=12, head=30)
        pill(p, 850, 720, "PUSH DOWN", agn, bg=WHITE, size=36)
        pill(p, 700, 1150 - 6, "SPRING FIGHTS BACK", agn, bg=RED, fg=WHITE, size=30)
    # labels
    pill(p, 800, 700, "SNAP!", bump(t, t_snap + 0.15, t_snap + 0.4, a5 - 0.1, a5 + 0.15), bg=GREEN, size=48)
    pill(p, 540, 1150 - 6, "POINT COVERED", covered, bg=GREEN, size=40)
    k_tug = bump(t, WT(5, 9), WT(5, 9) + 0.25, WT(5, 9) + 0.8, WT(5, 9) + 1.1)
    if k_tug > 0:
        p.arrow((ox - 10, oy - 98), (ox - 120, oy - 98), RED, width=10, head=26) if t < WT(5, 9) + 0.55 else None
        pill(p, 265, oy - 150, "BLOCKED", prog(t, WT(5, 9) + 0.3, WT(5, 9) + 0.5) * k_tug, bg=RED, fg=WHITE, size=34)
    k_sl = bump(t, WT(6, 15) - 0.1, WT(6, 15) + 0.2, e6 + 0.1, e6 + 0.3)
    if k_sl > 0 and t < WT(6, 17) + 0.1:
        p.arrow((ox + 60, oy + 18), (ox - 40, oy + 18), WHITE, width=10, head=26)
    pill(p, 250, 1150 - 6, "SLIDE OUT", k_sl, bg=WHITE, size=34)
    pill(p, 305, oy - 175, "FREE!", prog(t, WT(6, 17) + 0.3, WT(6, 17) + 0.55), bg=GREEN, size=40)

# ---------------- scene 3: the Bronze Age brooch (fibula) ----------------
def fibula(p, cx, cy, sc=1.0, flex=0.0, coil_k=0.0, hook_k=0.0, t=0.0):
    col, edge, back = BRONZE, BRONZE_D, BRONZE_B
    w = 18 * sc; R = 40 * sc
    xc, yc = cx - 300 * sc, cy
    x1 = cx + 290 * sc
    yb = yc + R
    pts = []
    for i in range(41):
        u = i / 40
        x = lerp(xc, x1 - 10 * sc, u)
        y = (yc - R) * (1 - u) + (yb - 34 * sc) * u - 270 * sc * math.sin(math.pi * u) ** 0.8
        pts.append((x, y))
    if coil_k > 0:
        p.circle(xc + 4 * sc, yc, R + 28 * sc + 6 * pulse(t, 0.7), outline=YEL, width=max(2, 9 * clamp(coil_k)))
    if hook_k > 0:
        p.circle(x1 - 18 * sc, yb + 10 * sc, 64 * sc + 6 * pulse(t, 0.7), outline=YEL, width=max(2, 9 * clamp(hook_k)))
    wire(p, pts, w * 1.35, col, edge)
    for u in (0.3, 0.5, 0.7):
        bx_, by_ = pts[int(u * 40)]
        p.circle(bx_, by_, 17 * sc, fill=col, outline=edge, width=3)
    coil(p, xc, yc, R, w, col, edge, back)
    hk = [(x1 - 10 * sc, yb - 34 * sc), (x1 + 8 * sc, yb + 4 * sc), (x1 + 2 * sc, yb + 30 * sc),
          (x1 - 30 * sc, yb + 34 * sc), (x1 - 48 * sc, yb + 16 * sc)]
    wire(p, hk, w, col, edge)
    # the pin: from the coil's bottom into the hook's curl, rotated by flex about the coil
    a = math.radians(flex)
    ex, ey = x1 - 16 * sc, yb + 14 * sc
    dx, dy = ex - xc, ey - yb
    ex, ey = xc + dx * math.cos(a) - dy * math.sin(a), yb + dx * math.sin(a) + dy * math.cos(a)
    ln = math.hypot(ex - xc, ey - yb); d = ((ex - xc) / ln, (ey - yb) / ln)
    t0 = (ex - d[0] * 50 * sc, ey - d[1] * 50 * sc)
    wire(p, [(xc, yb), t0], w * 0.8, col, edge)
    nx, ny = -d[1], d[0]
    hw = w * 0.4
    p.poly([(t0[0] + nx * (hw + 3), t0[1] + ny * (hw + 3)), (ex + d[0] * 3, ey + d[1] * 3), (t0[0] - nx * (hw + 3), t0[1] - ny * (hw + 3))], edge)
    p.poly([(t0[0] + nx * hw, t0[1] + ny * hw), (ex, ey), (t0[0] - nx * hw, t0[1] - ny * hw)], col)
    return dict(coil=(xc, yc), hook=(x1 - 18 * sc, yb + 10 * sc))

@V.scene(7, 8)
def brooch(p, t, L):
    a7, e7 = L(7); a8, e8 = L(8)
    k_in = eback(prog(t, a7 - 0.2, a7 + 0.4))
    t_sl = WT(7, 3)
    flex = 0.0
    if t > t_sl:
        flex = -7 * math.sin((t - t_sl) * 9) * math.exp(-(t - t_sl) * 2.4)
    sway = 1.5 * math.sin(t * 1.3)
    cy = 880 + 1100 * (1 - k_in) + sway
    fibula(p, 540, cy, 1.0, flex=flex, coil_k=bump(t, WT(7, 2), WT(7, 2) + 0.3, WT(7, 6), WT(7, 6) + 0.4),
           hook_k=prog(t, WT(8, 8) - 0.1, WT(8, 8) + 0.2), t=t)
    # museum label
    kl = prog(t, a7 + 0.2, a7 + 0.5)
    if kl > 0:
        sc = eback(kl)
        p.rr([540 - 330 * sc, 450 - 52 * sc, 540 + 330 * sc, 450 + 52 * sc], 16 * sc, fill=PAPER, shadow=True)
        p.text((540, 438), "BRONZE AGE BROOCH" if sc > 0.6 else "", f2("dm", 36), PAPER_INK)
        p.text((540, 478), "(A 'FIBULA')" if sc > 0.6 else "", f2("dm", 24), PAPER_MUTE)
    pill(p, 255, 1015, "SPRING LOOP", bump(t, WT(7, 3), WT(7, 3) + 0.3, WT(7, 7), WT(7, 7) + 0.3), bg=YEL, size=36)
    kk = prog(t, WT(7, 13) - 0.05, WT(7, 13) + 0.25)
    if kk > 0:
        pill(p, 540, 1100, "OVER 3,000 YEARS AGO", kk, bg=YEL, size=44)
    pill(p, 800, 1015, "SIMPLE HOOK", prog(t, WT(8, 8), WT(8, 8) + 0.3), bg=WHITE, size=36)

# ---------------- scene 4: Walter Hunt's 1849 patent, the $15 debt, the $400 sale, same design today ----------------
def patent_card(p, cx, cy, s, ring_k=0.0, stamp=0.0, t=0.0):
    w, h = 390 * s, 330 * s
    p.rr([cx - w, cy - h, cx + w, cy + h], 18 * s, fill=PAPER, shadow=True)
    p.text((cx, cy - h + 48 * s), "UNITED STATES PATENT OFFICE", f2("dm", max(8, int(25 * s))), PAPER_INK)
    p.line([(cx - w + 40 * s, cy - h + 80 * s), (cx + w - 40 * s, cy - h + 80 * s)], PAPER_INK, max(1, 2 * s))
    p.text((cx - 60 * s, cy - h + 140 * s), "W. HUNT", f2("anton", max(8, int(66 * s))), PAPER_INK)
    p.text((cx - 60 * s, cy - h + 205 * s), "DRESS-PIN", f2("dm", max(8, int(32 * s))), PAPER_INK)
    p.text((cx, cy - h + 252 * s), "No. 6,281 · APRIL 10, 1849", f2("dm", max(8, int(28 * s))), PAPER_MUTE)
    safety_pin(p, cx - 230 * s, cy + 125 * s, sc=0.7 * s, ang=14, ink=True, clasp_ring=ring_k, t=t)
    if stamp > 0:
        k = eback(clamp(stamp)); sx, sy = cx + 245 * s, cy - h + 160 * s
        bw, bh = 110 * s * k, 60 * s * k
        p.rr([sx - bw, sy - bh, sx + bw, sy + bh], 14 * s, outline=RED, width=max(2, 7 * s))
        p.text((sx, sy + 2), "1849", f2("anton", max(8, int(70 * s * k))), RED)

@V.scene(9, 11)
def patent(p, t, L):
    a9, e9 = L(9); a10, e10 = L(10); a11, e11 = L(11)
    k_in = eo(prog(t, a9 - 0.3, a9 + 0.35))
    shrink = eio(prog(t, a11 - 0.1, a11 + 0.6))
    s = lerp(1.0, 0.56, shrink)
    cx, cy = lerp(540, 285, shrink), lerp(770, 760, shrink) + 1000 * (1 - k_in)
    same = prog(t, WT(11, 10) - 0.1, WT(11, 10) + 0.2)
    ring_k = max(bump(t, WT(9, 11), WT(9, 11) + 0.3, e9, e9 + 0.3), same)
    patent_card(p, cx, cy, s, ring_k=ring_k, stamp=prog(t, WT(9, 1), WT(9, 1) + 0.3), t=t)
    pill(p, 540, 1150 - 6, "WALTER HUNT", bump(t, WT(9, 4), WT(9, 4) + 0.3, a10 - 0.2, a10), bg=YEL, size=40)
    # the debt and the sale
    kd = bump(t, WT(10, 7) - 0.05, WT(10, 7) + 0.25, a11 - 0.3, a11)
    ks = bump(t, WT(10, 14) - 0.05, WT(10, 14) + 0.25, a11 - 0.3, a11)
    pill(p, 300, 1045, "OWED $15", kd, bg=RED, fg=WHITE, size=46)
    if ks > 0:
        p.arrow((445, 1045), (505, 1045), YEL, width=10, head=26)
    pill(p, 735, 1045, "SOLD FOR $400", ks, bg=GREEN, size=46)
    # today: the same design
    kt = prog(t, WT(11, 3) - 0.2, WT(11, 3) + 0.2)
    if kt > 0:
        sc = 0.53 * eback(kt)
        safety_pin(p, 600, 820, sc=sc, ang=14, glow=0.0, coil_ring=same, clasp_ring=same, t=t)
        pill(p, 285, 990, "1849", kt, bg=WHITE, size=40)
        pill(p, 775, 990, "TODAY", kt, bg=WHITE, size=40)
    pill(p, 540, 1100, "SAME DESIGN", same, bg=GREEN, size=44)
    tick(p, 760, 1100, 28, prog(t, WT(11, 12), WT(11, 12) + 0.3))

# ---------------- scene 5: comment ask + follow ----------------
@V.scene(12, 13)
def outro(p, t, L):
    a12, e12 = L(12); a13, e13 = L(13)
    gone = eio(prog(t, a13 - 0.25, a13 + 0.15))
    if gone < 1:
        dy = -1300 * gone
        ang = 9 + 9 * math.sin((t - a12) * 3.4)
        safety_pin(p, 215, 790 + dy, sc=0.9, ang=ang, t=t)
        for j, (x, y) in enumerate([(150, 560), (930, 560), (935, 880)]):
            k = prog(t, WT(12, 2) + 0.15 * j, WT(12, 2) + 0.15 * j + 0.3)
            pill(p, x, y + dy + 8 * math.sin(t * 4 + j), "?", k, bg=YEL, size=64)
        kc = prog(t, WT(12, 11), WT(12, 11) + 0.3)
        comment_bubble(p, 860, 1035 + dy, kc, t, sc0=0.5)
        pill(p, 470, 1095 + dy, "TELL ME IN THE COMMENTS", kc, bg=WHITE, size=38)
    fk = prog(t, a13 + 0.05, a13 + 0.4)
    if fk > 0:
        pill(p, 575, 560, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 560, fk, t, a13 + 0.05)
        p.text((540, 720), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 850), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        zs = 0.42 * eback(fk)
        if zs > 0.05:
            shut = eio(prog(t, a13 + 0.5, a13 + 1.2))
            safety_pin(p, 330, 1010, sc=zs, ang=lerp(22, 0, shut), clasp_ring=prog(t, a13 + 1.2, a13 + 1.4), t=t)
        tick(p, 690, 1030, 30, prog(t, a13 + 1.3, a13 + 1.6))

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    t_sp, t_cl, t_shut = s0_times()
    out = [(0.1, "pop"), (0.35, "pop"), (t_sp, "twang"), (t_sp + 0.45, "pop"), (t_shut, "click"), (t_shut + 0.3, "ding"),
           (ASK[0], "pop"), (FOLLOW[0], "pop"), (WT(1, 1), "pop")]
    a2, _ = L(2)
    out += [(a2 - 0.2, "twang"), (WT(2, 11), "pop"), (WT(3, 0) - 0.1, "pop"), (WT(3, 2) + 0.1, "click"),
            (WT(3, 12), "pop"), (WT(3, 13), "pop")]
    t_snap = WT(4, 8) + 0.05
    out += [(WT(4, 5), "pop"), (t_snap + 0.2, "click"), (t_snap + 0.3, "ding"), (WT(5, 2), "pop"),
            (WT(5, 9) + 0.3, "thud"), (WT(6, 10) - 0.1, "pop"), (WT(6, 17), "pop"), (WT(6, 17) + 0.1, "twang")]
    out += [(WT(7, 3), "boing"), (WT(7, 13), "pop"), (WT(8, 8), "pop")]
    out += [(WT(9, 1), "thud"), (WT(9, 4), "pop"), (WT(10, 7), "pop"), (WT(10, 14), "cash"), (WT(11, 10), "ding")]
    a13, _ = L(13)
    out += [(WT(12, 2), "pop"), (WT(12, 11), "pop"), (a13 + 0.05, "pop"), (a13 + 1.2, "click"), (a13 + 1.4, "ding")]
    return out

if __name__ == "__main__":
    V.main()
