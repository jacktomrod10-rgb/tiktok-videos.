"""Episode 32 (long): How does a tin opener cut the lid? Posts 07:00 on 11 Dec 2026.
    python3 -I videos/2026-12-11-can-opener/make.py tts | stills ... | render videos/2026-12-11-can-opener.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "can-opener", episode=32, title="How does a tin opener *cut* the lid?",
    lines=[
        "One kind of tin opener never touches the food.",
        "It cuts into the side of the rim, not the top, so the whole lid lifts off with no sharp edge.",
        "The classic kind cuts down through the lid. Squeeze the handles, and a sharp wheel bites in, just inside the rim.",
        "Turn the key, and a toothed wheel grips the rim from underneath and drags the tin round, so the blade slices all the way round.",
        "The lid sinks into the tin, and its edge is sharp.",
        "The safety kind uses the same two wheels, moved around. The toothed one rides on top of the rim, and the blade lies flat against its side.",
        "That rim is where the lid was folded onto the tin: five layers of metal, pressed tight. Slice through the outside of that fold, and the lid comes free.",
        "Strangest of all? The tin can is over forty years older than the tin opener.",
        "Early tins came with instructions: cut round the top with a chisel and hammer.",
        "The rolling blade arrived in eighteen seventy, and the toothed wheel that grips the rim in the nineteen twenties.",
        "Which kind is in your kitchen drawer: top cutter, or side cutter? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "One kind of tin opener *never* touches the *food*.",
        "It cuts into the *side* of the rim, not the *top*, so the whole lid lifts *off* with no *sharp* edge.",
        "The *classic* kind cuts *down* through the lid. *Squeeze* the handles, and a sharp *wheel* bites in, just *inside* the rim.",
        "Turn the *key*, and a *toothed* wheel grips the rim from *underneath* and drags the tin *round*, so the blade slices all the way *round*.",
        "The lid *sinks* into the tin, and its edge is *sharp*.",
        "The *safety* kind uses the *same* two wheels, moved around. The toothed one rides on *top* of the rim, and the blade lies *flat* against its *side*.",
        "That rim is where the lid was *folded* onto the tin: *5 layers* of metal, pressed tight. Slice through the *outside* of that fold, and the lid comes *free*.",
        "Strangest of all? The tin can is over *40 years* older than the tin *opener*.",
        "Early tins came with *instructions*: cut round the top with a *chisel* and *hammer*.",
        "The rolling *blade* arrived in *1870*, and the *toothed* wheel that grips the rim in the *1920s*.",
        "Which kind is in your kitchen *drawer*: *top* cutter, or *side* cutter? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

from studio.kit import _phrase_spans, _phrases

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(9)
    if kind == "grind":                    # one metal-on-metal bite of the cutter
        n = int(0.05 * sr); tt = np.arange(n) / sr
        sig = 0.5 * rng.standard_normal(n) + 0.4 * np.sin(2 * np.pi * 1700 * tt)
        sig = np.convolve(sig, np.ones(3) / 3, "same")
        return 0.38 * sig * np.exp(-tt / 0.012)
    if kind == "clink":                    # hammer on chisel
        n = int(0.35 * sr); tt = np.arange(n) / sr
        ring = 0.5 * np.sin(2 * np.pi * 2350 * tt) + 0.3 * np.sin(2 * np.pi * 3710 * tt)
        hit = 0.6 * rng.standard_normal(n) * np.exp(-tt / 0.004)
        return 0.5 * (ring * np.exp(-tt / 0.07) + hit)
    if kind == "plop":                     # lid dropping into the sauce
        n = int(0.22 * sr); tt = np.arange(n) / sr
        f = 180 + 520 * np.exp(-tt * 22)
        return 0.6 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt / 0.06)
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
STEEL, STEEL_D, STEEL_L = (176, 184, 198), (110, 120, 138), (226, 232, 240)
TIN, TIN_D, TIN_L = (192, 199, 210), (112, 121, 138), (232, 236, 243)
LIDC, LID_D, LID_L = (168, 176, 190), (124, 132, 148), (214, 220, 230)
LABEL, LABEL_L = (214, 78, 58), (246, 228, 196)
SAUCE, SAUCE_D, BEAN, BEAN_D = (206, 84, 38), (150, 52, 24), (240, 160, 80), (184, 104, 44)
INSIDE = (54, 40, 36)
CUTC = (255, 236, 140)
GRIP, GRIP_D = (60, 64, 74), (36, 40, 48)
KEYC = (78, 84, 96)
PLASTIC, PLASTIC_D = (226, 229, 234), (168, 174, 186)
WOOD, WOOD_D, WOOD_L = (176, 120, 72), (132, 86, 48), (206, 152, 100)
IRON, IRON_D = (92, 96, 104), (60, 63, 70)
PAPER, PAPER_D = (244, 236, 214), (196, 182, 150)
LIDBLUE, LIDBLUE_D = (96, 168, 255), (52, 104, 190)
BODYC, BODYC_D = (214, 220, 230), (130, 140, 158)
TEAL, TEAL_D = (46, 178, 168), (26, 120, 114)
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

def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi

def earc(cx, cy, a, b, p0, p1, n=48):
    """Points on an ellipse; psi = 0 is the front (bottom) point, +90 deg is the right side."""
    return [(cx + a * math.sin(lerp(p0, p1, i / n)), cy + b * math.cos(lerp(p0, p1, i / n))) for i in range(n + 1)]

def front_runs(cx, cy, a, b, p0, p1, minc=0.05, step=math.radians(2.5)):
    """Visible (front-facing) pieces of the arc p0..p1 as point lists."""
    runs, cur = [], []
    n = max(2, int(abs(p1 - p0) / step))
    for i in range(n + 1):
        ps = lerp(p0, p1, i / n)
        if math.cos(ps) > minc:
            cur.append((cx + a * math.sin(ps), cy + b * math.cos(ps)))
        elif cur:
            runs.append(cur); cur = []
    if cur: runs.append(cur)
    return [r for r in runs if len(r) > 1]

def polar(cx, cy, r, a):
    return (cx + r * math.cos(a), cy + r * math.sin(a))

def rot_pts(pts, cx, cy, a):
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]

def curved_arrow(p, cx, cy, r, a0, a1, col, w=9, head=28, ry=None):
    ry = r if ry is None else ry
    n = 24
    pts = [(cx + r * math.cos(lerp(a0, a1, i / n)), cy + ry * math.sin(lerp(a0, a1, i / n))) for i in range(n + 1)]
    p.line(pts[:-1], col, w)
    p.arrow(pts[-3], pts[-1], col, w, head)

# ---------------- wheels ----------------
def toothed_wheel(p, cx, cy, r, ang, n=16, col=BRASS, col_d=BRASS_D, glow=0.0):
    if glow > 0:
        p.circle(cx, cy, r + 10 + 4 * pulse(ang, 1.0), outline=mix(BG1, YEL, glow), width=7)
    root = r * 0.78
    pts = []
    for k in range(n):
        a = ang + k * 2 * math.pi / n
        w = math.pi / n
        pts += [polar(cx, cy, root, a - w * 0.55), polar(cx, cy, r, a - w * 0.28), polar(cx, cy, r, a + w * 0.28), polar(cx, cy, root, a + w * 0.55)]
    p.poly(pts, col_d)
    p.poly([((x - cx) * 0.94 + cx, (y - cy) * 0.94 + cy) for x, y in pts], col)
    p.circle(cx, cy, root * 0.62, fill=col_d)
    p.circle(cx, cy, root * 0.5, fill=col)
    for k in range(3):
        x, y = polar(cx, cy, root * 0.33, ang * 1.0 + k * 2 * math.pi / 3)
        p.circle(x, y, max(2, r * 0.06), fill=col_d)

def cutter_disc(p, cx, cy, r, ang, ry=None, glow=0.0):
    """Sharp cutting wheel, face-on (ry=None) or tipped flat (ry < r)."""
    ry = r if ry is None else ry
    if glow > 0:
        p.ell([cx - r - 12, cy - ry - 12, cx + r + 12, cy + ry + 12], outline=mix(BG1, YEL, glow), width=7)
    if ry < r * 0.5:
        p.ell([cx - r - 4, cy - ry - 4, cx + r + 4, cy + ry + 4], fill=INK)
    p.ell([cx - r, cy - ry, cx + r, cy + ry], fill=STEEL_D)
    p.ell([cx - r * 0.97, cy - ry * 0.97, cx + r * 0.97, cy + ry * 0.97], fill=STEEL_L)
    p.ell([cx - r * 0.84, cy - ry * 0.84, cx + r * 0.84, cy + ry * 0.84], fill=STEEL)
    p.ell([cx - r * 0.84, cy - ry * 0.84, cx + r * 0.84, cy + ry * 0.84], outline=STEEL_L, width=2)
    k = ry / r
    for j in range(3):
        a = ang + j * 2 * math.pi / 3
        x, y = cx + r * 0.52 * math.cos(a), cy + r * 0.52 * k * math.sin(a)
        p.ell([x - r * 0.09, y - r * 0.09 * k, x + r * 0.09, y + r * 0.09 * k], fill=STEEL_D)
    p.ell([cx - r * 0.22, cy - r * 0.22 * k, cx + r * 0.22, cy + r * 0.22 * k], fill=STEEL_D)
    p.ell([cx - r * 0.13, cy - r * 0.13 * k, cx + r * 0.13, cy + r * 0.13 * k], fill=STEEL_L)

def key_wings(p, cx, cy, L, ang, col=KEYC):
    for s in (0, math.pi):
        a = ang + s
        mx, my = polar(cx, cy, L * 0.55, a)
        pts = [(mx + L * 0.5 * math.cos(u), my + L * 0.3 * math.sin(u)) for u in [i * 2 * math.pi / 24 for i in range(24)]]
        pts = rot_pts(pts, mx, my, a)
        p.poly(pts, col)
        p.line(pts + [pts[0]], mix(col, WHITE, 0.25), 3)
    p.circle(cx, cy, L * 0.3, fill=STEEL_D)
    p.circle(cx, cy, L * 0.17, fill=STEEL_L)

def knob(p, cx, cy, r, ang):
    p.circle(cx, cy, r, fill=GRIP_D)
    p.circle(cx, cy, r * 0.9, fill=GRIP)
    for k in range(10):
        a = ang + k * 2 * math.pi / 10
        p.circle(*polar(cx, cy, r * 0.9, a), r * 0.13, fill=GRIP_D)
    p.circle(cx, cy, r * 0.42, fill=STEEL)
    p.circle(cx, cy, r * 0.2, fill=STEEL_L)

def handle_bar(p, a, b, c, w=50, col=GRIP):
    p.line([a, b], STEEL_D, 30)
    p.line([a, b], STEEL, 20)
    p.line([b, c], GRIP_D, w + 8)
    p.line([b, c], col, w)
    p.circle(c[0], c[1], (w + 8) / 2, fill=GRIP_D)
    p.circle(c[0], c[1], w / 2, fill=col)

# ---------------- whole tin, three-quarter view ----------------
BEANS = [(-0.55, -0.2), (-0.2, 0.35), (0.25, -0.35), (0.5, 0.25), (0.0, -0.05), (-0.4, 0.45), (0.15, 0.6), (0.62, -0.2), (-0.7, 0.1), (0.35, 0.05), (-0.15, -0.55)]

def food(p, cx, cy, a, b, t=0.0):
    p.ell([cx - a, cy - b, cx + a, cy + b], fill=INSIDE)
    p.ell([cx - a * 0.96, cy - b * 0.8, cx + a * 0.96, cy + b * 1.0], fill=SAUCE)
    for i, (u, v) in enumerate(BEANS):
        x, y = cx + u * a * 0.85, cy + v * b * 0.8 + 2 * math.sin(t * 3 + i)
        w, h = a * 0.11, b * 0.26
        p.ell([x - w, y - h, x + w, y + h], fill=BEAN_D)
        p.ell([x - w * 0.86, y - h * 0.86, x + w * 0.86, y + h * 0.7], fill=BEAN)

def tin3q(p, cx, ty, rx, ry, h, rot=0.0, lid="on", lift=0.0, sink=0.0, cut_top=0.0, cut_side=0.0,
          old=False, t=0.0, jag_glow=0.0):
    with p.flat():
        p.ell([cx - rx * 1.05, ty + h + ry * 0.2, cx + rx * 1.05, ty + h + ry * 1.6], fill=(8, 14, 26))
        body = IRON if old else TIN
        n = 34
        for i in range(n):
            u0, u1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n + 0.004
            um = (u0 + u1) / 2
            f = 0.62 + 0.45 * math.sqrt(max(0, 1 - um * um)) - 0.12 * um
            s0, s1 = math.sqrt(max(0, 1 - u0 * u0)), math.sqrt(max(0, 1 - min(1, u1) ** 2))
            x0, x1 = cx + rx * u0, cx + rx * min(1, u1)
            p.poly([(x0, ty + ry * s0), (x1, ty + ry * s1), (x1, ty + h + ry * s1), (x0, ty + h + ry * s0)], shade(body, f))
            if not old:
                a0, a1 = 0.2 * h, 0.86 * h
                p.poly([(x0, ty + a0 + ry * s0), (x1, ty + a0 + ry * s1), (x1, ty + a1 + ry * s1), (x0, ty + a1 + ry * s0)], shade(LABEL, f))
        if not old:
            for yy in (0.27, 0.79):
                p.line(earc(cx, ty + yy * h, rx, ry, -math.pi / 2, math.pi / 2), LABEL_L, max(3, rx * 0.025))
            for k in range(12):
                ps = wrap(rot + k * 2 * math.pi / 12)
                c = math.cos(ps)
                if c > 0.2:
                    x = cx + rx * math.sin(ps)
                    y = ty + 0.53 * h + ry * c
                    w, hh = rx * 0.13 * c, rx * 0.085
                    p.ell([x - w, y - hh, x + w, y + hh], fill=LABEL_L)
                    p.ell([x - w * 0.55, y - hh * 0.5, x + w * 0.55, y + hh * 0.2], fill=BEAN)
        for yy in (0.08, 0.94):
            p.line(earc(cx, ty + yy * h, rx, ry, -math.pi / 2, math.pi / 2), shade(body, 0.7), 3)
        # the top
        p.ell([cx - rx, ty - ry, cx + rx, ty + ry], fill=TIN_L if not old else (130, 134, 142))
        ia, ib = rx - rx * 0.06, ry - ry * 0.06
        if lid == "on" and lift <= 0 and sink <= 0:
            p.ell([cx - ia, ty - ib, cx + ia, ty + ib], fill=LIDC if not old else IRON)
            for k in (0.86, 0.66):
                p.ell([cx - ia * k, ty - ib * k + 2, cx + ia * k, ty + ib * k + 2], outline=LID_D if not old else IRON_D, width=3)
            for k in range(3):
                ps = wrap(rot + 0.7 + k * 2.1)
                if math.cos(ps) > 0:
                    x, y = cx + ia * 0.76 * math.sin(ps), ty + ib * 0.76 * math.cos(ps)
                    p.ell([x - rx * 0.03, y - ry * 0.05, x + rx * 0.03, y + ry * 0.05], fill=LID_D)
        else:
            food(p, cx, ty, ia, ib, t)
            if sink > 0:
                dy = sink * ry * 0.45
                tl = sink * 0.25
                pts = []
                for i in range(40):
                    ps = i * 2 * math.pi / 40
                    rr = 0.92 if i % 2 else 0.99
                    x = cx + ia * 0.9 * rr * math.sin(ps)
                    y = ty + dy + ib * 0.9 * rr * math.cos(ps) + tl * ib * math.sin(ps)
                    pts.append((x, y))
                p.poly(pts, mix(LIDC, SAUCE, sink * 0.35))
                p.line(pts + [pts[0]], mix(WHITE, RED, jag_glow * pulse(t, 0.5)), 3 + 3 * jag_glow)
                # sauce washing over the far side
                for i, (u, v) in enumerate(BEANS[:6]):
                    if v < 0:
                        x, y = cx + u * ia * 0.8, ty + v * ib * 0.7 - 4
                        w, hh = ia * 0.14 * sink, ib * 0.25 * sink
                        p.ell([x - w, y - hh, x + w, y + hh], fill=SAUCE)
                        p.ell([x - w * 0.6, y - hh * 0.6, x + w * 0.6, y + hh * 0.4], fill=BEAN)
        # rim edge
        p.line(earc(cx, ty, rx, ry, -math.pi / 2, math.pi / 2), WHITE, 4)
        p.line(earc(cx, ty + max(5, ry * 0.12), rx, ry, -math.pi / 2, math.pi / 2), shade(body, 0.55), 3)
        if cut_top > 0:
            for run in front_runs(cx, ty + 2, ia * 0.93, ib * 0.93, 0, cut_top, minc=-1.1):
                p.line(run, CUTC, 5)
        if cut_side > 0:
            for run in front_runs(cx, ty + max(4, ry * 0.08), rx + 1, ry, 0, cut_side):
                p.line(run, CUTC, max(5, rx * 0.035))
        if lift > 0 and lid != "food":
            ly = ty - lift
            p.ell([cx - rx, ly - ry + 7, cx + rx, ly + ry + 7], fill=shade(TIN, 0.75))
            p.ell([cx - rx, ly - ry, cx + rx, ly + ry], fill=TIN_L)
            p.ell([cx - ia, ly - ib, cx + ia, ly + ib], fill=LIDC)
            for k in (0.86, 0.66):
                p.ell([cx - ia * k, ly - ib * k + 2, cx + ia * k, ly + ib * k + 2], outline=LID_D, width=3)
            p.line(earc(cx, ly, rx, ry, -math.pi / 2, math.pi / 2), WHITE, 4)

def classic_small(p, x, y, sc, ang):
    """Small classic opener clamped on the front of a rim (x, y = rim front point)."""
    handle_bar(p, (x + 6 * sc, y - 26 * sc), (x + 50 * sc, y - 10 * sc), (x + 160 * sc, y + 120 * sc), w=22 * sc)
    handle_bar(p, (x + 6 * sc, y + 30 * sc), (x + 50 * sc, y + 36 * sc), (x + 150 * sc, y + 160 * sc), w=22 * sc)
    cutter_disc(p, x, y - 22 * sc, 22 * sc, ang)
    toothed_wheel(p, x, y + 30 * sc, 24 * sc, -ang * 1.3, n=12)
    key_wings(p, x, y + 30 * sc, 30 * sc, ang * 0.8)

def safety_small(p, x, y, sc, ang):
    handle_bar(p, (x + 50 * sc, y - 10 * sc), (x + 80 * sc, y + 6 * sc), (x + 170 * sc, y + 120 * sc), w=22 * sc, col=TEAL)
    with p.flat():
        p.rr([x - 70 * sc, y - 46 * sc, x + 70 * sc, y + 6 * sc], 18 * sc, fill=TEAL_D)
        p.rr([x - 66 * sc, y - 44 * sc, x + 66 * sc, y + 2 * sc], 16 * sc, fill=TEAL)
    cutter_disc(p, x, y + 12 * sc, 46 * sc, ang, ry=8 * sc)
    knob(p, x, y - 46 * sc, 26 * sc, ang)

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
QTEXT = "YOUR OPENER: TOP OR SIDE CUTTER?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 140, TOP, kq, t, sc0=0.36)
        pill(p, 590, TOP, QTEXT, kq, bg=WHITE, size=34)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: two kinds (hook) ----------------
def tin_params(m):
    """Right-hand tin: side-by-side layout (m=0) -> centred close-up (m=1)."""
    return (lerp(790, 540, m), lerp(600, 610, m), lerp(170, 230, m), lerp(50, 66, m), lerp(330, 390, m))

@V.scene(0, 1)
def hook(p, t, L):
    a0, e0 = L(0); a1, e1 = L(1)
    p10, p11, p12 = P(1, 0), P(1, 1), P(1, 2)
    k0 = eback(prog(t, 0.0, 0.3))
    m = eio(prog(t, e0 + 0.05, e0 + 0.65))
    # left tin: classic, lid ends up in the food
    if m < 0.999:
        lx = 290 - 420 * m
        rot = 2 * math.pi * eio(prog(t, 0.15, 0.95))
        sink = eo(prog(t, 1.05, 1.6))
        tin3q(p, lx, 600 + (1 - k0) * 80, 170, 50, 330, rot=rot + 0.3, lid="on" if sink <= 0 else "food",
              sink=sink, cut_top=rot, t=t, jag_glow=prog(t, 1.6, 1.9))
        ko = eio(prog(t, 0.95, 1.35))
        if ko < 1:
            classic_small(p, lx + 260 * ko, 650 + 200 * ko, 1.0, rot * 3)
        if 1.3 < t < 2.1:
            u = prog(t, 1.3, 2.1)
            for j in range(6):
                a = math.radians(-160 + j * 28)
                x = lx + math.cos(a) * 60 * u * (1.2 + 0.2 * j % 3)
                y = 600 - 80 * math.sin(math.pi * u) * (0.7 + 0.1 * j) + 20 * u
                p.circle(x, y, 9 * (1 - u) + 3, fill=SAUCE)
        pill(p, lx, 1030, "TOP CUTTER", bump(t, 0.1, 0.4, e0 + 0.05, e0 + 0.3), bg=WHITE, size=34)
        pill(p, lx, 1110, "LID IN THE FOOD", bump(t, 1.5, 1.8, e0 + 0.05, e0 + 0.3), bg=RED, fg=WHITE, size=36)
        cross(p, lx + 150, 470, 34, bump(t, 1.55, 1.8, e0 + 0.05, e0 + 0.3), shake_t=t - 1.55)
    # right tin: side cutter
    cx, ty, rx, ry, h = tin_params(m)
    ty += (1 - k0) * 80
    rot1 = 2 * math.pi * eio(prog(t, 0.15, 0.95))
    rot2 = 2 * math.pi * eio(prog(t, p10 + 0.6, p11 + 0.3))
    lift1 = 105 * eback(prog(t, 1.05, 1.5)) * (1 - eio(prog(t, e0 + 0.05, e0 + 0.6)))
    lift2 = 125 * eback(prog(t, p12 + 0.3, p12 + 0.8))
    lift = lift1 + lift2
    cut = rot1 if t < e0 + 0.3 else rot2
    tin3q(p, cx, ty, rx, ry, h, rot=rot1 + rot2, lid="on", lift=lift, cut_side=cut if lift <= 0 else 0, t=t)
    ko = eio(prog(t, 0.95, 1.35)) * (1 - eio(prog(t, e0 + 0.4, e0 + 0.9))) + eio(prog(t, p12 - 0.1, p12 + 0.3))
    sc = rx / 170
    if ko < 1:
        safety_small(p, cx + 300 * ko, ty + ry + 6 * sc + 160 * ko, sc, (rot1 + rot2) * 3)
    cutting = (0.15 < t < 0.95) or (p10 + 0.6 < t < p11 + 0.3)
    if cutting and ko < 0.05 and int(t * 30) % 2 == 0:
        for j in range(3):
            sparkle(p, cx + 26 * sc + j * 16 * sc, ty + ry + 4 + (j - 1) * 8, (9 + 5 * j) * sc, WHITE if j else YEL)
    if lift > 0:
        k = prog(t, 1.4, 1.7) if t < e0 else prog(t, p12 + 0.7, p12 + 1.0)
        if k > 0:
            u = (t * 0.9) % 1.0
            ps = lerp(-1.3, 1.3, u)
            x, y = cx + rx * math.sin(ps), ty - lift + ry * math.cos(ps)
            sparkle(p, x, y, 16 * k, WHITE)
    pill(p, cx, 1030, "SIDE CUTTER", bump(t, 0.25, 0.55, e0 + 0.05, e0 + 0.3), bg=WHITE, size=34)
    pill(p, cx, 1110, "FOOD UNTOUCHED", bump(t, 1.7, 2.0, e0 + 0.05, e0 + 0.3), bg=GREEN, size=36)
    tick(p, cx + 150, 470, 34, bump(t, 1.75, 2.0, e0 + 0.05, e0 + 0.3))
    # line 1 labels
    ks = bump(t, p10 + 0.25, p10 + 0.55, p12 - 0.1, p12 + 0.15)
    pill(p, 800, 500, "SIDE OF THE RIM", ks, bg=YEL, size=34)
    if ks > 0:
        p.arrow((800, 535), (cx + rx * 0.86 + 8, ty + ry * 0.5 + 6), mix(BG1, YEL, ks), 8, 24)
    kn = bump(t, p11, p11 + 0.25, p12 - 0.1, p12 + 0.15)
    pill(p, 290, 500, "NOT THE TOP", kn, bg=RED, fg=WHITE, size=34)
    cross(p, cx, ty, 40, kn, shake_t=t - p11)
    kok = prog(t, p12 + 0.9, p12 + 1.2)
    pill(p, 540, 1110, "NO SHARP EDGE", kok, bg=GREEN, size=40)
    tick(p, cx + rx + 40, ty - lift, 34, kok)
    early_asks(p, t)

# ---------------- macro view of the rim (scenes 2 and 4) ----------------
MX, MY, MA, MB = 540, 520, 700, 200
MK = MB / MA

def mcurve(rad, yoff, x0=-30, x1=1110, step=10):
    pts = []
    x = x0
    while x <= x1:
        u = (x - MX) / rad
        if abs(u) < 1:
            pts.append((x, MY + yoff + rad * MK * math.sqrt(1 - u * u)))
        x += step
    return pts

def mring_arc(rad, yoff, p0, p1, minc=0.6):
    return front_runs(MX, MY + yoff, rad, rad * MK, p0, p1, minc=minc)

CUT_R, CUT_Y = 652, 2
BEAD = 34
WALL_B = 420

def macro_back(p, rot, cut_lid=0.0, cut_glow=0.0):
    """Lid, seen from just above the front of the rim."""
    with p.flat():
        p.ell([MX - MA, MY - MB, MX + MA, MY + MB], fill=LIDC)
        for rad, yo in ((560, 4), (450, 6)):
            p.ell([MX - rad, MY + yo - rad * MK, MX + rad, MY + yo + rad * MK], outline=LID_D, width=6)
            p.ell([MX - rad, MY + yo + 3 - rad * MK, MX + rad, MY + yo + 3 + rad * MK], outline=LID_L, width=2)
        p.ell([MX - 680, MY + 2 - 680 * MK, MX + 680, MY + 2 + 680 * MK], outline=LID_D, width=4)
        for k in range(6):
            ps = wrap(rot + 0.4 + k * 2 * math.pi / 6)
            if math.cos(ps) > 0.5:
                x, y = MX + 600 * math.sin(ps), MY + 4 + 600 * MK * math.cos(ps)
                p.ell([x - 16, y - 9, x + 16, y + 9], fill=LID_D)
                p.ell([x - 13, y - 8, x + 13, y + 5], fill=LID_L)
        if cut_glow > 0:
            for run in mring_arc(CUT_R, CUT_Y, -0.35, 0.35):
                p.line(run, mix(LIDC, YEL, cut_glow), 10)

def macro_front(p, rot, cut_lid=0.0, cut_bead=0.0, beans=True):
    """Lid strip in front of the cut line, the rim bead and the tin wall."""
    with p.flat():
        crown = mcurve(MA, 0)
        cutc = mcurve(CUT_R, CUT_Y, 280, 800)
        strip = [pt for pt in cutc] + [pt for pt in reversed(mcurve(MA, 0, 280, 800))]
        p.poly(strip, LIDC)
        p.line(mcurve(680, 2, 280, 800), LID_D, 4)
        if cut_lid > 0:
            for run in mring_arc(CUT_R, CUT_Y, 0, cut_lid, minc=0.55):
                p.line(run, CUTC, 6)
        bot = mcurve(MA, BEAD)
        p.poly(crown + list(reversed(bot)), TIN_L)
        p.line(mcurve(MA, 7), WHITE, 4)
        p.line(mcurve(MA, BEAD - 4), shade(TIN, 0.8), 5)
        # wall, shaded as a cylinder, with the label
        step = 24
        for x in range(-24, 1104, step):
            for (ya, yb, col) in ((BEAD, 92, TIN), (92, 392, LABEL), (392, WALL_B, TIN)):
                pts = []
                for xx in (x, x + step + 1):
                    u = (xx - MX) / MA
                    s = math.sqrt(max(0, 1 - u * u))
                    pts.append((xx, MY + ya + MB * s, MY + yb + MB * s))
                um = (x + step / 2 - MX) / MA
                f = 0.72 + 0.36 * math.sqrt(max(0, 1 - um * um)) - 0.14 * um
                p.poly([(pts[0][0], pts[0][1]), (pts[1][0], pts[1][1]), (pts[1][0], pts[1][2]), (pts[0][0], pts[0][2])], shade(col, f))
        p.line(mcurve(MA, BEAD + 2), shade(TIN, 0.45), 4)
        for yo in (112, 372):
            p.line(mcurve(MA, yo), LABEL_L, 6)
        if beans:
            for row, yo in enumerate((190, 290)):
                for k in range(40):
                    ps = wrap(rot + (k + 0.5 * row) * 2 * math.pi / 40)
                    c = math.cos(ps)
                    if c > 0.55:
                        x, y = MX + MA * math.sin(ps), MY + yo + MB * c
                        w, hh = 40 * c, 26
                        p.ell([x - w, y - hh, x + w, y + hh], fill=LABEL_L)
                        p.ell([x - w * 0.55, y - hh * 0.55, x + w * 0.55, y + hh * 0.2], fill=BEAN)
        p.line(mcurve(MA, WALL_B), shade(TIN, 0.5), 5)
        if cut_bead > 0:
            for run in mring_arc(MA + 1, BEAD / 2, 0, cut_bead, minc=0.55):
                p.line(run, CUTC, 6)

def mini_map(p, cx, cy, r, frac, k, t):
    if k <= 0: return
    s = eback(clamp(k))
    r *= s
    with p.flat():
        p.circle(cx, cy, r + 18, fill=INK)
        p.circle(cx, cy, r, fill=TIN_L)
        p.circle(cx, cy, r * 0.86, fill=LIDC)
        p.circle(cx, cy, r * 0.62, outline=LID_D, width=3)
    if frac > 0:
        n = max(2, int(60 * frac))
        pts = [polar(cx, cy, r * 0.8, math.pi / 2 - i / n * frac * 2 * math.pi) for i in range(n + 1)]
        p.line(pts, YEL, 13)
    # the opener stays at the front (bottom of the map)
    p.rr([cx - 26 * s, cy + r - 6 * s, cx + 26 * s, cy + r + 22 * s], 6 * s, fill=GRIP)
    pill(p, cx, cy - r - 44 * s, "TOP VIEW", k, bg=INK, fg=WHITE, size=26)
    if frac > 0 and frac < 1:
        curved_arrow(p, cx, cy, r * 0.42, 0.5, 0.5 + 2.6, WHITE, 6, 18)

def classic_macro(p, t, rot, sq, bite, key_ang, glow_c=0.0, glow_f=0.0, slide=0.0, cut_lid=0.0, cut_glow=0.0):
    """Draws the lid, the classic opener and the rim (sq: handles squeezed 0..1, bite: 0..1)."""
    d = lerp(-50, -10, sq) + 22 * bite
    cy_c = MY + CUT_Y + CUT_R * MK - 118 + d
    cy_f = MY + MB + BEAD + 82 - 10 + 36 * (1 - sq)
    macro_back(p, rot, cut_glow=cut_glow)
    cutter_disc(p, 540 + slide, cy_c, 118, -rot * MA / 118 * 0.9, glow=glow_c)
    macro_front(p, rot, cut_lid=cut_lid)
    ox = slide
    handle_bar(p, (540 + ox, cy_c), (700 + ox, cy_c + 30), (990 + ox, 1040 - 150 * (1 - sq)), w=52)
    handle_bar(p, (540 + ox, cy_f), (700 + ox, cy_f + 30), (990 + ox, 1110), w=52)
    toothed_wheel(p, 540 + ox, cy_f, 82, rot * MA / 82 * 0.9, n=18, glow=glow_f)
    key_wings(p, 540 + ox, cy_f, 64, key_ang)
    return cy_c, cy_f

# ---------------- scene 2: the classic opener ----------------
def rot_b(t):
    a3, e3 = L3 = V.L(3)
    return 2 * math.pi * eio(prog(t, lerp(P(3, 1), P(3, 2), 0.45), e3 + 0.15))

@V.scene(2, 3)
def classic(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    p21, p22, p23 = P(2, 1), P(2, 2), P(2, 3)
    p31, p32 = P(3, 1), P(3, 2)
    sq = eio(prog(t, p21 + 0.1, p21 + 0.8))
    bite = eio(prog(t, p22 + 0.25, p22 + 0.55))
    rot = rot_b(t)
    key_ang = 0.4 + 5 * math.pi * eio(prog(t, a3 + 0.05, e3 + 0.15))
    slide = 600 * (1 - eo(prog(t, a2 - 0.35, a2 + 0.45)))
    gc = bump(t, p22, p22 + 0.3, p23 + 1.2, p23 + 1.5)
    gf = bump(t, p31, p31 + 0.3, p32, p32 + 0.3)
    cut_glow = bump(t, p23, p23 + 0.3, a3 - 0.2, a3)
    cy_c, cy_f = classic_macro(p, t, rot, sq, bite, key_ang, gc, gf, slide, cut_lid=rot, cut_glow=cut_glow)
    # the bite
    kb = bump(t, p22 + 0.45, p22 + 0.55, p22 + 0.9, p22 + 1.3)
    if kb > 0:
        for j in range(5):
            a = math.radians(200 + j * 35)
            sparkle(p, 540 + 70 * math.cos(a) * kb, 706 + 40 * math.sin(a) * kb, 18 * kb, YEL)
    if a3 < t < e3 + 0.2 and rot > 0.02:
        if int(t * 30) % 2 == 0:
            sparkle(p, 540 + 30, 704, 14, WHITE)
    # labels
    pill(p, 330, 470, "CLASSIC: CUTS THE TOP", bump(t, a2 + 0.2, a2 + 0.5, p21 - 0.1, p21 + 0.15), bg=WHITE, size=36)
    ksq = bump(t, p21 + 0.05, p21 + 0.35, p22 + 0.3, p22 + 0.55)
    pill(p, 800, 1110, "SQUEEZE", ksq, bg=YEL, size=40)
    if ksq > 0:
        p.arrow((1000, 760 + 20 * pulse(t, 0.5)), (1000, 880), mix(BG1, YEL, ksq), 10, 30)
    ksw = bump(t, p22 + 0.1, p22 + 0.4, a3 - 0.2, a3 + 0.05)
    pill(p, 250, 520, "SHARP WHEEL", ksw, bg=YEL, size=38)
    if ksw > 0:
        p.arrow((300, 555), (440, cy_c + 10), mix(BG1, YEL, ksw), 8, 26)
    kin = bump(t, p23 - 0.05, p23 + 0.25, a3 - 0.2, a3 + 0.05)
    pill(p, 290, 640, "JUST INSIDE THE RIM", kin, bg=WHITE, size=34)
    if kin > 0:
        p.arrow((420, 668), (500, 702), mix(BG1, WHITE, kin), 7, 22)
    kk = bump(t, a3 + 0.05, a3 + 0.35, p31 + 1.0, p31 + 1.25)
    pill(p, 250, 1060, "TURN THE KEY", kk, bg=WHITE, size=36)
    if kk > 0:
        curved_arrow(p, 540, cy_f, 112, math.radians(200), math.radians(320), mix(BG1, WHITE, kk), 8, 26)
    kt = bump(t, p31 + 0.2, p31 + 0.5, lerp(p31, p32, 0.45) + 0.6, lerp(p31, p32, 0.45) + 0.85)
    pill(p, 250, 880, "TOOTHED WHEEL", kt, bg=BRASS, size=36)
    if kt > 0:
        p.arrow((390, 880), (452, 850), mix(BG1, BRASS, kt), 8, 24)
    kg = bump(t, p31 + 1.0, p31 + 1.3, lerp(p31, p32, 0.45) + 0.6, lerp(p31, p32, 0.45) + 0.85)
    pill(p, 290, 960, "GRIPS UNDER THE RIM", kg, bg=BRASS, size=34)
    kr = prog(t, lerp(p31, p32, 0.45), lerp(p31, p32, 0.45) + 0.4)
    mini_map(p, 860, 520, 86, rot / (2 * math.pi), kr, t)
    pill(p, 310, 470, "ALL THE WAY ROUND", prog(t, p32 + 0.1, p32 + 0.4), bg=YEL, size=34)
    kar = kr * (1 - prog(t, e3 - 0.3, e3))
    if kar > 0:
        pts = earc(MX, MY + 4, 500, 500 * MK, -0.95, -0.95 + 0.6 * eo(kar), n=20)
        p.line(pts[:-1], mix(LIDC, WHITE, kar), 10)
        p.arrow(pts[-3], pts[-1], mix(LIDC, WHITE, kar), 10, 30)
        pill(p, 250, 590, "TIN TURNS", kar, bg=WHITE, size=34)
    early_asks(p, t)

# ---------------- scene 3: the lid sinks, sharp edge ----------------
@V.scene(4)
def sinks(p, t, L):
    a4, e4 = L(4)
    p41 = P(4, 1)
    sink = eo(prog(t, a4 - 0.1, a4 + 0.9))
    jg = prog(t, p41, p41 + 0.3)
    tin3q(p, 540, 600, 260, 78, 360, rot=0.4, lid="food", sink=max(0.02, sink), t=t, jag_glow=jg)
    if t < a4 + 0.6:
        u = prog(t, a4 + 0.1, a4 + 0.9)
        for j in range(7):
            a = math.radians(-170 + j * 26)
            x = 540 + math.cos(a) * 160 * u
            y = 600 - 130 * math.sin(math.pi * u) * (0.6 + 0.08 * j)
            p.circle(x, y, 12 * (1 - u) + 3, fill=SAUCE)
    if jg > 0:
        for j in range(6):
            ps = j * 1.05 + t * 0.6
            x, y = 540 + 260 * 0.85 * math.sin(ps), 600 + sink * 78 * 0.45 + 78 * 0.85 * math.cos(ps)
            sparkle(p, x, y, (14 + 10 * pulse(t + j * 0.2, 0.6)) * jg, WHITE)
    pill(p, 540, 450, "LID SINKS IN", bump(t, a4 + 0.2, a4 + 0.5, e4 + 0.4, e4 + 0.6), bg=WHITE, size=40)
    pill(p, 540, 1110, "SHARP EDGE", jg, bg=RED, fg=WHITE, size=44)

# ---------------- scene 4: same two wheels, moved round ----------------
def flat_blade_y():
    return MY + MB + BEAD / 2 + 24

@V.scene(5)
def safety(p, t, L):
    a5, e5 = L(5)
    p51, p52, p53 = P(5, 1), P(5, 2), P(5, 3)
    u = prog(t, p51 - 0.25, p51 + 1.7)
    rot = 1.7 * eio(prog(t, p53 + 0.2, e5 + 0.25))
    g2 = bump(t, a5 + 0.4, a5 + 0.7, p51, p51 + 0.3)
    # cutter path
    u1 = eio(clamp(u / 0.3))
    u2 = eio(clamp((u - 0.3) / 0.5))
    d = lerp(12, -90, u1)
    cy0 = MY + CUT_Y + CUT_R * MK - 118 + d
    slide = 700 * eio(clamp(u / 0.35))
    cy_f = lerp(MY + MB + BEAD + 72, MY + MB - 82 + 8, eio(clamp((u - 0.2) / 0.5)))
    kh = eo(clamp((u - 0.55) / 0.35))
    macro_back(p, rot)
    if u2 <= 0:
        cutter_disc(p, 540, cy0, 118, 0, glow=g2)
    # the safety opener's body sits on the lid
    if kh > 0:
        hx = 380 * (1 - kh)
        hy = -260 * (1 - kh)
        with p.flat():
            p.rr([400 + hx, 566 + hy, 820 + hx, 700 + hy], 46, fill=TEAL_D)
            p.rr([404 + hx, 568 + hy, 816 + hx, 692 + hy], 42, fill=TEAL)
            p.rr([440 + hx, 580 + hy, 780 + hx, 592 + hy], 6, fill=mix(TEAL, WHITE, 0.45))
    macro_front(p, rot, cut_bead=rot)
    if slide < 699:
        handle_bar(p, (540 + slide, cy0), (700 + slide, cy0 + 30), (990 + slide, 1040), w=52)
        handle_bar(p, (540 + slide, cy_f), (700 + slide, cy_f + 30), (990 + slide, 1110), w=52)
    if kh > 0:
        hx, hy = 380 * (1 - kh), -260 * (1 - kh)
        handle_bar(p, (800 + hx, 640 + hy), (860 + hx, 690 + hy), (1000 + hx, 1000 + hy), w=52, col=TEAL)
    toothed_wheel(p, 540, cy_f, 82, rot * MA / 82 * 0.9 + 0.3, n=18, glow=max(g2, bump(t, p52, p52 + 0.3, p53, p53 + 0.3)))
    kw = 1 - eo(clamp((u - 0.55) / 0.3))
    if kw > 0.02:
        key_wings(p, 540, cy_f, 64 * kw, 0.4)
    if kh > 0:
        knob(p, 540, cy_f, 50 * kh, rot * 6)
    if u2 > 0:
        by = lerp(cy0, flat_blade_y(), u2)
        bry = lerp(118, 24, u2)
        brx = lerp(118, 132, u2)
        if u2 > 0.95:
            ky = eo(prog(t, p51 + 1.5, p51 + 1.9))
            p.rect([530, cy_f + 40, 550, cy_f + 40 + (by - cy_f - 40) * ky], fill=STEEL_D)
        cutter_disc(p, 540, by, brx, rot * 6, ry=bry, glow=bump(t, p53, p53 + 0.3, e5, e5 + 0.3))
    if rot > 0.02 and int(t * 30) % 2 == 0:
        sparkle(p, 540 + 60, MY + MB + BEAD / 2, 14, WHITE)
    # labels
    pill(p, 300, 440, "SAME TWO WHEELS", bump(t, a5 + 0.3, a5 + 0.6, p52 - 0.2, p52), bg=WHITE, size=38)
    kt = bump(t, p52 + 0.1, p52 + 0.4, e5 + 0.1, e5 + 0.3)
    pill(p, 300, 470, "TOOTHED WHEEL: ON TOP", kt, bg=BRASS, size=34)
    if kt > 0:
        p.arrow((300, 505), (448, 610), mix(BG1, BRASS, kt), 8, 24)
    kb = bump(t, p53 + 0.1, p53 + 0.4, e5 + 0.1, e5 + 0.3)
    pill(p, 340, 1080, "BLADE: FLAT, ON THE SIDE", kb, bg=WHITE, size=34)
    if kb > 0:
        p.arrow((340, 1045), (430, flat_blade_y() + 26), mix(BG1, WHITE, kb), 8, 24)

# ---------------- scene 5: the five-layer fold ----------------
def seam_paths():
    body = [(530, 1150), (530, 600)] + [(590 + 60 * math.cos(a), 600 - 60 * math.sin(a)) for a in [math.pi - i * math.pi / 16 for i in range(17)]] + [(650, 600), (650, 830)]
    lid_top = [(110, 840), (470, 840), (470, 600)] + [(590 + 120 * math.cos(a), 600 - 120 * math.sin(a)) for a in [math.pi - i * math.pi / 24 for i in range(25)]] + [(710, 600), (710, 620)]
    lid_bot = [(710, 632), (710, 900)] + [(650 + 60 * math.cos(a), 900 + 60 * math.sin(a)) for a in [i * math.pi / 16 for i in range(17)]] + [(590, 900), (590, 680)]
    return body, lid_top, lid_bot

def thick(p, pts, col, col_d, w=26):
    p.line(pts, col_d, w + 8)
    p.line(pts, col, w)

@V.scene(6)
def fold(p, t, L):
    a6, e6 = L(6)
    s0 = a6 - 0.3
    p61, p62, p63, p64 = P(6, 1), P(6, 2), P(6, 3), P(6, 4)
    z = lerp(0.6, 1.0, eback(prog(t, s0, s0 + 0.55)))
    cx, cy = 560, 760
    T = lambda pts, dy=0.0: [(cx + (x - cx) * z, cy + (y + dy - cy) * z) for x, y in pts]
    body, lid_top, lid_bot = seam_paths()
    lift = -150 * eback(prog(t, p64 + 0.05, p64 + 0.6))
    cut = prog(t, p63 + 0.55, p63 + 0.7) > 0
    # inside / outside hints
    if z > 0.95:
        p.text((230, 1000), "INSIDE THE TIN", f2("dm", 30), MUTED)
        p.text((880, 1040), "OUTSIDE", f2("dm", 30), MUTED)
    thick(p, T(body), BODYC, BODYC_D)
    if cut:
        thick(p, T(lid_top, lift), LIDBLUE, LIDBLUE_D)
        thick(p, T(lid_bot), LIDBLUE, LIDBLUE_D)
    else:
        thick(p, T(lid_top[:-1] + [(710, 640)] + lid_bot[1:]), LIDBLUE, LIDBLUE_D)
    # the fold being traced
    kf = bump(t, a6 + 0.1, a6 + 0.4, p61 - 0.1, p61 + 0.1)
    if kf > 0:
        path = lid_top[2:] + lid_bot[1:]
        flow_dots(p, T(path), t - a6, speed=0.9, n=5, r=12, fill=YEL)
    pill(p, 270, 470, "FOLDED TOGETHER", kf, bg=YEL, size=36)
    kl = bump(t, a6 + 0.2, a6 + 0.5, p63 - 0.2, p63)
    pill(p, 230, 760, "LID", kl, bg=LIDBLUE, fg=INK, size=40)
    pill(p, 400, 1080, "TIN", kl, bg=BODYC, fg=INK, size=40)
    # five layers
    k5 = bump(t, p61 - 0.1, p61 + 0.2, p63 - 0.1, p63 + 0.1)
    if k5 > 0:
        y = 760
        for x0 in range(420, 790, 24):
            p.line([T([(x0, y)])[0], T([(x0 + 12, y)])[0]], mix(BG1, WHITE, k5), 4)
        for i, x in enumerate((710, 650, 590, 530, 470)):
            kb = prog(t, p61 + 0.05 + i * 0.16, p61 + 0.3 + i * 0.16) * k5
            if kb > 0:
                X, Y = T([(x, y)])[0]
                p.circle(X, Y, 24 * eback(kb), fill=YEL)
                p.text((X, Y + 2), str(i + 1), f2("anton", max(8, int(30 * eback(kb)))), INK)
        pill(p, 865, 560, "5 LAYERS", k5, bg=YEL, size=44)
    kp = bump(t, p62, p62 + 0.2, p63 - 0.1, p63 + 0.1)
    if kp > 0:
        j = 14 * pulse(t, 0.4)
        p.arrow((330 + j, 760), (410 + j, 760), mix(BG1, ORANGE, kp), 12, 32)
        p.arrow((850 - j, 760), (770 - j, 760), mix(BG1, ORANGE, kp), 12, 32)
        pill(p, 540, 1120, "PRESSED TIGHT", kp, bg=ORANGE, size=38)
    # the side blade slices the outside layer
    kbx = eio(prog(t, p63 + 0.05, p63 + 0.65)) * (1 - eio(prog(t, p64 + 0.5, p64 + 1.1)))
    if kbx > 0:
        bx = lerp(1060, 690, kbx)
        Y = 626
        pts = [(bx, Y), (bx + 70, Y - 14), (bx + 420, Y - 14), (bx + 420, Y + 14), (bx + 70, Y + 14)]
        p.poly(T(pts), STEEL_D)
        p.poly(T([(bx + 6, Y), (bx + 70, Y - 9), (bx + 420, Y - 9), (bx + 420, Y + 2), (bx + 70, Y + 2)]), STEEL_L)
        if 0.85 < kbx < 1.0 or bump(t, p63 + 0.55, p63 + 0.6, p63 + 0.8, p63 + 1.0) > 0:
            X, Y2 = T([(712, 626)])[0]
            for j in range(4):
                a = math.radians(130 + j * 35)
                sparkle(p, X + 40 * math.cos(a), Y2 + 30 * math.sin(a), 16, YEL)
    pill(p, 300, 470, "SLICE THE OUTSIDE", bump(t, p63 + 0.1, p63 + 0.4, p64, p64 + 0.2), bg=WHITE, size=36)
    kfree = prog(t, p64 + 0.4, p64 + 0.7)
    pill(p, 300, 470, "LID COMES FREE", kfree, bg=GREEN, size=38)
    tick(p, 880, 470, 38, kfree)

# ---------------- scene 6: history ----------------
def tx(yr):
    return 120 + (yr - 1800) * 840 / 135

TL_Y = 1050

def timeline(p, t, t0, marks):
    k = eo(prog(t, t0, t0 + 0.6))
    if k <= 0: return
    x1 = lerp(100, 980, k)
    p.line([(100, TL_Y), (x1, TL_Y)], MUTED, 6)
    for yr in range(1800, 1940, 10):
        x = tx(yr)
        if x < x1:
            p.line([(x, TL_Y - 8), (x, TL_Y + 8)], MUTED, 3)
    for (yr, label, km, col) in marks:
        if km > 0:
            x = tx(yr)
            p.circle(x, TL_Y, 13 * eback(km), fill=col)
            p.text((x, TL_Y + 42), label, f2("dm", max(8, int(32 * eback(km)))), col)

def small_tin(p, x, y, k, old=True):
    if k <= 0: return
    s = eback(k)
    tin3q(p, x, y - 40 * s, 38 * s, 12 * s, 60 * s, old=old)

def old_hammer(p, piv, ang, L=280):
    hx, hy = polar(*piv, L, ang)
    p.line([piv, (hx, hy)], WOOD_D, 30)
    p.line([piv, (hx, hy)], WOOD, 22)
    a2 = ang + math.pi / 2
    pts = [polar(hx, hy, 0, 0)]
    c = [(hx + 75 * math.cos(a2) + 30 * math.cos(ang), hy + 75 * math.sin(a2) + 30 * math.sin(ang)),
         (hx - 55 * math.cos(a2) + 30 * math.cos(ang), hy - 55 * math.sin(a2) + 30 * math.sin(ang)),
         (hx - 55 * math.cos(a2) - 30 * math.cos(ang), hy - 55 * math.sin(a2) - 30 * math.sin(ang)),
         (hx + 75 * math.cos(a2) - 30 * math.cos(ang), hy + 75 * math.sin(a2) - 30 * math.sin(ang))]
    p.poly(c, IRON_D)
    p.poly([((x - hx) * 0.86 + hx, (y - hy) * 0.86 + hy) for x, y in c], (120, 126, 136))

HAMMER_P = 0.62
def hammer_angle(t, t0):
    s_ang, up = math.radians(-21), math.radians(-46)
    if t < t0: return up, -1
    ph = ((t - t0) % HAMMER_P) / HAMMER_P
    n = int((t - t0) / HAMMER_P)
    if ph < 0.22:
        return lerp(up, s_ang, eio(ph / 0.22) ** 1.5), n
    return lerp(s_ang, up, eio((ph - 0.22) / 0.78)), n

@V.scene(7, 9)
def history(p, t, L):
    a7, e7 = L(7); a8, e8 = L(8); a9, e9 = L(9)
    p71, p81, p91 = P(7, 1), P(8, 1), P(9, 1)
    k1810 = prog(t, p71 + 0.1, p71 + 0.4)
    k1855 = prog(t, p71 + 1.4, p71 + 1.7)
    k1870 = prog(t, a9 + 1.0, a9 + 1.3)
    k1920 = prog(t, p91 + 0.9, p91 + 1.2)
    pulse18 = 1 if not (a8 < t < e8) else 0.6 + 0.4 * pulse(t, 0.5)
    timeline(p, t, a7 - 0.3, [(1810, "1810", k1810, mix(BG1, WHITE, k1810 * pulse18)), (1855, "1850s", k1855, WHITE),
                              (1870, "1870", k1870, YEL), (1925, "1920s", k1920, BRASS)])
    small_tin(p, tx(1810), 990, k1810)
    if k1870 > 0:
        cutter_disc(p, tx(1870) + 4, 990, 24 * eback(k1870), t * 2)
    if k1920 > 0:
        toothed_wheel(p, tx(1925), 990, 26 * eback(k1920), -t * 2, n=12)
    if k1855 > 0:
        s = eback(k1855)
        classic_small(p, tx(1855) - 30 * s, 950, 0.55 * s, 0)
    # bracket between can and opener
    kbr = eo(prog(t, p71 + 0.5, p71 + 1.5))
    kbr *= 1 - prog(t, a8 - 0.3, a8)
    if kbr > 0:
        x0, x1 = tx(1810), lerp(tx(1810), tx(1855), kbr)
        p.line([(x0, 900), (x1, 900)], YEL, 6)
        p.line([(x0, 885), (x0, 915)], YEL, 6)
        if kbr > 0.98:
            p.line([(x1, 885), (x1, 915)], YEL, 6)
    # stage: L7
    kq = bump(t, a7 - 0.1, a7 + 0.2, p71 - 0.1, p71 + 0.1)
    if kq > 0:
        p.text((540, 640), "?", f2("anton", max(8, int(300 * eback(kq)))), YEL)
    kn = bump(t, p71, p71 + 0.2, a8 - 0.25, a8 - 0.05)
    if kn > 0:
        big_number(p, t, p71 + 0.2, 40, cx=540, cy=600, size=int(280 * min(1, kn * 1.5)), start=0, dur=1.3, fmt="{}+")
        p.text((540, 790), "YEARS OLDER", f2("anton", max(8, int(70 * eback(kn)))), WHITE)
        p.text((540, 840) if False else (540, 860), "THAN THE TIN OPENER", f2("dm", max(8, int(36 * eback(kn)))), MUTED)
    # stage: L8 chisel and hammer
    k8 = bump(t, a8 - 0.2, a8 + 0.2, a9 - 0.3, a9 - 0.05)
    if k8 > 0:
        s = eback(k8)
        tin3q(p, 400, 660 + (1 - s) * 300, 170, 50, 190, old=True)
        # rivets on the old tin
        for i in range(7):
            ps = -1.2 + i * 0.4
            x, y = 400 + 170 * math.sin(ps), 660 + (1 - s) * 300 + 95 + 50 * math.cos(ps)
            p.circle(x, y, 6, fill=IRON_D)
        ang, n = hammer_angle(t, a8 + 0.3)
        # chisel
        tipx, tipy = 520, 670 + (1 - s) * 300
        topx, topy = 452, 500 + (1 - s) * 300
        bounce = 0
        if n >= 0:
            ph = ((t - a8 - 0.3) % HAMMER_P) / HAMMER_P
            bounce = 10 * max(0.0, 1 - abs(ph - 0.24) / 0.06) if ph > 0.18 else 0
        p.line([(tipx, tipy + bounce), (topx, topy + bounce)], STEEL_D, 34)
        p.line([(tipx, tipy + bounce), (topx, topy + bounce)], STEEL, 24)
        p.line([(topx, topy + bounce), (topx - 12, topy - 30 + bounce)], STEEL_D, 40)
        old_hammer(p, (150, 610 + (1 - s) * 300), ang)
        if n >= 0:
            ph = ((t - a8 - 0.3) % HAMMER_P) / HAMMER_P
            if 0.22 < ph < 0.45:
                kk = 1 - (ph - 0.22) / 0.23
                for j in range(5):
                    a = math.radians(-160 + j * 30)
                    sparkle(p, topx - 12 + 50 * math.cos(a) * (1.2 - kk), topy - 30 + 40 * math.sin(a) * (1.2 - kk), 14 * kk, YEL)
        # the instructions card
        kc = prog(t, a8 + 0.1, a8 + 0.45) * k8
        if kc > 0:
            sc = eback(kc)
            cx, cy = 810, 560
            w, h = 330 * sc, 330 * sc
            p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 16, fill=PAPER, shadow=True)
            p.rr([cx - w / 2 + 10 * sc, cy - h / 2 + 10 * sc, cx + w / 2 - 10 * sc, cy + h / 2 - 10 * sc], 10, outline=PAPER_D, width=3)
            p.text((cx, cy - 115 * sc), "INSTRUCTIONS", f2("dm", max(8, int(24 * sc))), (150, 110, 60))
            for i, line in enumerate(["CUT ROUND THE TOP", "NEAR THE OUTER", "EDGE WITH A", "CHISEL AND", "HAMMER."]):
                p.text((cx, cy - 62 * sc + i * 46 * sc), line, f2("anton", max(8, int(38 * sc))), INK)
    # stage: L9 rolling blade, then the toothed wheel
    k9 = prog(t, a9 - 0.2, a9 + 0.25)
    if k9 > 0:
        dy = 20 + (1 - eback(k9)) * 400
        y_cut, y_crown, y_bead = 640 + dy, 656 + dy, 694 + dy
        with p.flat():
            p.rr([110, 470 + dy, 970, y_crown + 4], 20, fill=LIDC)
            p.line([(110, y_cut - 70), (970, y_cut - 70)], LID_D, 5)
        xc = lerp(190, 820, eio(prog(t, a9 + 0.3, e9 + 0.2)))
        ang = (xc - 190) / 100
        cutter_disc(p, xc, y_cut - 100 + 14, 100, ang, glow=bump(t, a9 + 0.3, a9 + 0.6, p91, p91 + 0.3))
        with p.flat():
            p.rect([110, y_cut, 970, y_crown], fill=LIDC)
            p.line([(150, y_cut), (xc, y_cut)], CUTC, 6)
            p.rr([100, y_crown, 980, y_bead], 14, fill=TIN_L)
            p.line([(110, y_crown + 8), (970, y_crown + 8)], WHITE, 4)
            p.rect([110, y_bead, 970, 900 + dy], fill=TIN)
            p.rect([110, y_bead + 40, 970, 900 + dy], fill=LABEL)
            p.line([(110, y_bead + 60), (970, y_bead + 60)], LABEL_L, 6)
            p.line([(110, y_bead), (970, y_bead)], shade(TIN, 0.5), 5)
        ktw = prog(t, p91 + 0.1, p91 + 0.45)
        if ktw > 0:
            toothed_wheel(p, xc, y_bead + 70 - 8, 72 * eback(ktw), -ang * 1.4, n=16, glow=bump(t, p91 + 0.1, p91 + 0.4, e9, e9 + 0.3))
        pill(p, 540, 420, "ROLLING BLADE: 1870", bump(t, a9 + 0.9, a9 + 1.2, p91 + 0.5, p91 + 0.7), bg=YEL, size=36)
        pill(p, 540, 420, "TOOTHED WHEEL: 1920s", prog(t, p91 + 0.8, p91 + 1.1), bg=BRASS, size=36)

# ---------------- scene 7: which one's in your drawer? ----------------
def classic_side(p, cx, cy, sc, ang):
    handle_bar(p, (cx + 90 * sc, cy - 14 * sc), (cx + 30 * sc, cy - 20 * sc), (cx - 200 * sc, cy - 34 * sc), w=40 * sc)
    handle_bar(p, (cx + 90 * sc, cy + 14 * sc), (cx + 30 * sc, cy + 20 * sc), (cx - 200 * sc, cy + 34 * sc), w=40 * sc)
    cutter_disc(p, cx + 120 * sc, cy - 34 * sc, 34 * sc, ang)
    toothed_wheel(p, cx + 120 * sc, cy + 34 * sc, 36 * sc, -ang, n=14)
    key_wings(p, cx + 120 * sc, cy + 34 * sc, 52 * sc, ang * 0.7)

def safety_side(p, cx, cy, sc, ang):
    handle_bar(p, (cx - 40 * sc, cy - 10 * sc), (cx - 70 * sc, cy - 14 * sc), (cx - 210 * sc, cy - 30 * sc), w=40 * sc, col=PLASTIC_D)
    handle_bar(p, (cx - 40 * sc, cy + 16 * sc), (cx - 70 * sc, cy + 20 * sc), (cx - 210 * sc, cy + 36 * sc), w=40 * sc, col=PLASTIC_D)
    cutter_disc(p, cx + 70 * sc, cy + 50 * sc, 70 * sc, ang, ry=12 * sc)
    with p.flat():
        p.rr([cx - 60 * sc, cy - 52 * sc, cx + 150 * sc, cy + 44 * sc], 36 * sc, fill=PLASTIC_D)
        p.rr([cx - 56 * sc, cy - 50 * sc, cx + 146 * sc, cy + 40 * sc], 32 * sc, fill=PLASTIC)
    knob(p, cx + 140 * sc, cy - 4 * sc, 56 * sc, ang)

@V.scene(10, 11)
def ending(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    s0 = a10 - 0.3
    p101, p102, p103 = P(10, 1), P(10, 2), P(10, 3)
    ko = eo(prog(t, s0, s0 + 0.5))
    top_y = lerp(900, 760, ko)
    with p.flat():
        p.poly([(200, top_y), (880, top_y), (950, 900), (130, 900)], (34, 30, 30))
        p.poly([(200, top_y), (880, top_y), (872, top_y + 16), (208, top_y + 16)], (24, 20, 20))
    r1 = eback(prog(t, s0 + 0.2, s0 + 0.7))
    r2 = eback(prog(t, s0 + 0.35, s0 + 0.85))
    b1, b2 = 6 * math.sin(t * 2.6), 6 * math.sin(t * 2.6 + 1.5)
    hi1 = 1 + 0.08 * bump(t, p101, p101 + 0.2, p102, p102 + 0.2)
    hi2 = 1 + 0.08 * bump(t, p102, p102 + 0.2, p103, p103 + 0.2)
    classic_side(p, 290, 960 - 230 * r1 + b1, 1.15 * hi1, t * 2)
    safety_side(p, 800, 960 - 230 * r2 + b2, 1.1 * hi2, t * 2)
    with p.flat():
        p.rr([120, 880, 960, 1120], 22, fill=WOOD_D)
        p.rr([126, 884, 954, 1112], 20, fill=WOOD)
        p.rr([126, 884, 954, 900], 8, fill=WOOD_L)
        p.rr([420, 980, 660, 1010], 15, fill=STEEL_D)
        p.rr([424, 980, 656, 1004], 13, fill=STEEL_L)
    kp = bump(t, s0 + 0.5, s0 + 0.8, a11 - 0.15, a11 + 0.05)
    pill(p, 290, 520, "TOP CUTTER?", kp * (0.75 + 0.25 * (hi1 - 1) / 0.08) if kp > 0 else 0, bg=YEL, size=40)
    pill(p, 790, 520, "SIDE CUTTER?", kp * (0.75 + 0.25 * (hi2 - 1) / 0.08) if kp > 0 else 0, bg=WHITE, size=40)
    kq = prog(t, p103 - 0.1, p103 + 0.25) * (1 - prog(t, a11 - 0.2, a11))
    comment_bubble(p, 540, 610, kq, t, sc0=0.5)
    pill(p, 590, TOP, QTEXT, bump(t, a10 - 0.2, a10 + 0.05, a11 - 0.15, a11 + 0.05), bg=YEL, size=34)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a11 + 0.05)
    if fk > 0:
        p.text((540, 490), "EVERYDAY", f2("anton", int(76 * eback(fk)) + 1), WHITE)
        p.text((540, 580), "GENIUS", f2("anton", int(76 * eback(fk)) + 1), YEL)

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    out = [(0.05, "pop"), (1.1, "plop"), (1.1, "whoosh"), (1.55, "pop"), (1.75, "ding")]
    out += [(0.2 + i * 0.09, "grind") for i in range(9)]
    out += [(ASK[0], "pop"), (FOLLOW[0], "pop")]
    p10, p11, p12 = P(1, 0), P(1, 1), P(1, 2)
    out += [(p10 + 0.15 + i * 0.1, "grind") for i in range(int((p11 + 0.1 - p10) / 0.1))]
    out += [(p10 + 0.25, "pop"), (p11, "pop"), (p12 + 0.3, "whoosh"), (p12 + 0.9, "ding")]
    # scene 2
    a2, e2 = L(2); a3, e3 = L(3)
    out += [(a2 + 0.2, "pop"), (P(2, 1) + 0.1, "pop"), (P(2, 2) + 0.45, "thud"), (P(2, 2) + 0.47, "grind"), (P(2, 3), "pop")]
    out += [(a3 + 0.05, "pop"), (P(3, 1) + 0.2, "pop"), (P(3, 1) + 1.0, "pop")]
    c0 = lerp(P(3, 1), P(3, 2), 0.45)
    out += [(c0 + i * 0.085, "grind") for i in range(int((e3 + 0.1 - c0) / 0.085))]
    out += [(P(3, 2) + 0.1, "pop")]
    # scene 3
    a4, _ = L(4)
    out += [(a4 + 0.05, "plop"), (P(4, 1), "ding")]
    # scene 4
    a5, e5 = L(5)
    out += [(a5 + 0.3, "pop"), (P(5, 1) - 0.2, "whoosh"), (P(5, 1) + 0.6, "whoosh"), (P(5, 2) + 0.1, "pop"), (P(5, 3) + 0.1, "pop")]
    out += [(P(5, 3) + 0.25 + i * 0.1, "grind") for i in range(int((e5 - P(5, 3) - 0.1) / 0.1))]
    # scene 5
    a6, e6 = L(6)
    out += [(a6 + 0.1, "pop")] + [(P(6, 1) + 0.05 + i * 0.16, "pop") for i in range(5)]
    out += [(P(6, 2), "thud"), (P(6, 3) + 0.1, "whoosh"), (P(6, 3) + 0.58, "grind"), (P(6, 3) + 0.65, "grind"), (P(6, 4) + 0.05, "whoosh"), (P(6, 4) + 0.45, "ding")]
    # scene 6
    a7, e7 = L(7); a8, e8 = L(8); a9, e9 = L(9)
    out += [(a7, "boing"), (P(7, 1) + 0.1, "pop"), (P(7, 1) + 1.4, "pop"), (P(7, 1) + 1.5, "ding")]
    t0 = a8 + 0.3
    n = 0
    while t0 + n * HAMMER_P + 0.22 * HAMMER_P < a9 - 0.3:
        out.append((t0 + n * HAMMER_P + 0.22 * HAMMER_P, "clink")); n += 1
    out += [(a8 + 0.1, "pop"), (a9 + 0.3, "whoosh"), (a9 + 0.9, "pop"), (P(9, 1) + 0.1, "pop"), (P(9, 1) + 0.8, "pop")]
    # scene 7
    a10, _ = L(10); a11, _ = L(11)
    out += [(a10 - 0.1, "whoosh"), (a10 + 0.2, "pop"), (P(10, 1), "pop"), (P(10, 2), "pop"), (P(10, 3), "pop"), (a11 + 0.05, "pop")]
    return out

if __name__ == "__main__":
    V.main()
