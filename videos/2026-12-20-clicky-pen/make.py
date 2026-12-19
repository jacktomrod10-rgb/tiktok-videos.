"""Episode 48 (long): What happens when you click a pen? Posts 07:00 on 20 Dec 2026.
    python3 -I videos/2026-12-20-clicky-pen/make.py tts | stills ... | render videos/2026-12-20-clicky-pen.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "clicky-pen", episode=48, title="What happens when you *click* a pen?", music="pluck",
    lines=[
        "Push a clicky pen straight down, and something inside spins.",
        "It's a little cam on top of the ink tube. In a classic clicky pen, every click turns it one step.",
        "Press, and slanted teeth push it down and twist it. Let go, and the spring pushes it back up.",
        "This time, it catches in a short notch, so the tip stays out, ready to write.",
        "Click again, and it twists one step further, misses the notch, and slides up a long slot. The tip pops back in.",
        "Same push every time, but the cam takes turns. Out, in, out, in.",
        "Try it slowly. As you press, the tip pokes out extra far, then settles back a touch when you let go.",
        "Parker put that twist to work. Its Jotter launched in nineteen fifty-four, and sold three and a half million in its first year.",
        "Its refill turned with each click, spreading the wear evenly around the tiny writing ball.",
        "A Parker patent filed in nineteen fifty-three has it turning half a turn, every time the tip comes out.",
        "Be honest. Are you a nervous pen clicker? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Push a clicky pen straight *down*, and something inside *spins*.",
        "It's a little *cam* on top of the ink tube. In a classic clicky pen, every *click* turns it one *step*.",
        "Press, and *slanted* teeth push it down and *twist* it. Let go, and the *spring* pushes it back up.",
        "This time, it catches in a *short notch*, so the tip stays *out*, ready to write.",
        "Click again, and it twists one step *further*, misses the notch, and slides up a *long slot*. The tip pops back *in*.",
        "Same push every time, but the cam takes *turns*. *Out*, *in*, *out*, *in*.",
        "*Try* it slowly. As you press, the tip pokes out *extra far*, then *settles back* a touch when you let go.",
        "*Parker* put that twist to work. Its *Jotter* launched in *1954*, and sold *3.5 million* in its first year.",
        "Its refill *turned* with each click, spreading the wear *evenly* around the tiny writing *ball*.",
        "A Parker *patent* filed in *1953* has it turning *half a turn*, every time the tip comes out.",
        "Be honest. Are you a nervous pen *clicker*? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)


from PIL import ImageChops

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(48)
    if kind == "click":                     # pen click: short bright tick
        n = int(0.05 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(3) / 3, "same")
        tone = np.sin(2 * np.pi * 3200 * tt) * 0.4
        return 0.7 * (hi + tone) * np.exp(-tt * 150)
    if kind == "tick":                      # softer click
        n = int(0.04 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(3) / 3, "same")
        return 0.35 * hi * np.exp(-tt * 180)
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
PEN_BODY, PEN_DARK = (58, 128, 232), (34, 80, 160)
BTN_C = (240, 243, 247)
PLUNGER = (214, 220, 230)
REFILL = (236, 239, 243)
INK_C = (52, 92, 214)
CUT = (20, 28, 44)
CHROME = (200, 208, 218)
STEEL, STEEL_D = (156, 166, 182), (110, 120, 136)
SPRING_C = (176, 186, 200)
SKIN, SKIN_D = (240, 196, 158), (206, 156, 118)
NAIL = (250, 226, 214)
CAM_D = (196, 146, 26)
BLOCK = (78, 98, 130)
BLOCK_E = (118, 140, 174)
PANEL = (17, 25, 40)
PAPER = (246, 244, 236)
WORN = (120, 74, 30)
RETRO = (36, 40, 50)

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

_WT = []
def WT(i, w):
    """Start time of word w (0-based) of display line i, as the captions time it."""
    if not _WT:
        chunks = K.build_chunks(V.display, V.timing["lines"], V.timing["total"])
        flat = [wt for c in chunks for wt in c[3]]
        k = 0
        for d in V.display:
            n = len(d.split())
            _WT.append([a for a, b in flat[k:k + n]]); k += n
    return _WT[i][min(w, len(_WT[i]) - 1)]

def lerp2(a, b, k): return (lerp(a[0], b[0], k), lerp(a[1], b[1], k))

def path_at(t, kf):
    """kf: [(time, (x, y)), ...] eased between keys, held where two keys match."""
    if t <= kf[0][0]: return kf[0][1]
    for (t0, a), (t1, b) in zip(kf, kf[1:]):
        if t < t1:
            return lerp2(a, b, eio(prog(t, t0, t1)))
    return kf[-1][1]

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

def arrow_to(p, a, b, k, col=YEL, width=9, head=28):
    if k <= 0: return
    e = (lerp(a[0], b[0], eo(clamp(k))), lerp(a[1], b[1], eo(clamp(k))))
    p.arrow(a, e, col, width, head)

def ring(p, cx, cy, r, k, t, col=YEL, w=8):
    if k <= 0: return
    rr_ = r * eback(clamp(k)) * (1 + 0.06 * math.sin(t * 7))
    p.circle(cx, cy, rr_, outline=col, width=w)

def zigzag_v(cx, y0, y1, amp, n):
    pts = [(cx, y0)]
    for i in range(1, 2 * n):
        pts.append((cx + (amp if i % 2 else -amp), y0 + (y1 - y0) * i / (2 * n)))
    pts.append((cx, y1))
    return pts

def dashed(p, a, b, col, w, dash=18, gap=12):
    L_ = math.dist(a, b)
    if L_ < 1: return
    ux, uy = (b[0] - a[0]) / L_, (b[1] - a[1]) / L_
    d = 0.0
    while d < L_:
        e = min(L_, d + dash)
        p.line([(a[0] + ux * d, a[1] + uy * d), (a[0] + ux * e, a[1] + uy * e)], col, w)
        d += dash + gap

def rot_pts(cx, cy, pts, ang):
    a = math.radians(ang); c, s_ = math.cos(a), math.sin(a)
    return [(cx + x * c - y * s_, cy + x * s_ + y * c) for x, y in pts]

def lens(p, cx, cy, R, draw_fn):
    """Draw draw_fn(q, R, R) into a circular window centred on (cx, cy)."""
    sz = int(2 * R * S)
    sub = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    q = Pen(sub)
    draw_fn(q, R, R)
    mask = Image.new("L", (sz, sz), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, sz - 1, sz - 1], fill=255)
    sub.putalpha(ImageChops.multiply(sub.getchannel("A"), mask))
    p.img.alpha_composite(sub, (int((cx - R) * S), int((cy - R) * S)))

def thumb(p, cx, y_tip, k):
    """Thumb pressing down from above; y_tip = bottom of the thumb."""
    if k <= 0: return
    off = 200 * (1 - eo(clamp(k)))
    y = y_tip - off
    p.rr([cx - 50, y - 150, cx + 50, y], 46, fill=SKIN)
    p.rr([cx - 30, y - 70, cx + 30, y - 12], 22, fill=NAIL)
    p.line([(cx - 32, y - 112), (cx + 32, y - 112)], SKIN_D, 5)

# ---------------- pens ----------------
def pen_tip(p, cx, bot, L, tw=9):
    if L <= 1: return
    p.rect([cx - tw, bot - 10, cx + tw, bot + L - 10], fill=BRASS)
    p.circle(cx, bot + L - 8, tw * 0.85, fill=CHROME)

def pen_solid(p, cx, top, bot, w, btn_off=0.0, L=0.0, body=PEN_BODY, dark=PEN_DARK, clip=True):
    cone_top = bot - w * 1.1
    pen_tip(p, cx, bot, L, tw=max(4, w * 0.07))
    bw = w * 0.44
    p.rr([cx - bw / 2, top - w * 0.55 + btn_off, cx + bw / 2, top + 20], bw * 0.3, fill=BTN_C, outline=EDGE, width=3)
    p.rr([cx - w / 2, top, cx + w / 2, cone_top + 12], w * 0.2, fill=body)
    p.poly([(cx - w / 2, cone_top), (cx + w / 2, cone_top), (cx + w * 0.16, bot), (cx - w * 0.16, bot)], dark)
    for i in range(3):
        yy = cone_top + (bot - cone_top) * (0.25 + 0.2 * i)
        hw = lerp(w / 2, w * 0.16, (yy - cone_top) / (bot - cone_top)) - 4
        p.line([(cx - hw, yy), (cx + hw, yy)], mix(dark, BG1, 0.4), max(2, w * 0.03))
    p.rr([cx + w * 0.16, top + 24, cx + w * 0.27, cone_top - 24], 6, fill=mix(body, WHITE, 0.32))
    if clip:
        p.rr([cx - w / 2 - w * 0.13, top + 16, cx - w / 2 + w * 0.05, top + w * 2.2], w * 0.06, fill=CHROME, outline=STEEL_D, width=3)

def pen_cut(p, cx, top, bot, w, btn_off, s, t, hl_cam=0.0, hl_spring=0.0, hl_tube=0.0):
    cone_top = bot - 130
    pen_tip(p, cx, bot, s - 4, tw=9)
    p.rr([cx - 30, top - 64 + btn_off, cx + 30, top + 20], 16, fill=BTN_C, outline=EDGE, width=3)
    p.rr([cx - w / 2, top, cx + w / 2, cone_top + 12], 30, fill=PEN_BODY)
    p.poly([(cx - w / 2, cone_top), (cx + w / 2, cone_top), (cx + w * 0.16, bot), (cx - w * 0.16, bot)], PEN_DARK)
    wx0, wx1, wy0, wy1 = cx - w / 2 + 14, cx + w / 2 - 14, top + 14, cone_top - 14
    with p.flat():
        p.rr([wx0, wy0, wx1, wy1], 16, fill=CUT)
    for x0 in (wx0, wx1 - 12):
        p.rect([x0, top + 50, x0 + 12, top + 180], fill=BLOCK_E)
    # plunger with saw teeth
    pb = top + 70 + btn_off
    p.rect([cx - 26, wy0, cx + 26, pb], fill=PLUNGER)
    for k in range(3):
        x0 = cx - 26 + k * 17.3
        p.poly([(x0, pb), (x0 + 17.3, pb), (x0, pb + 12)], PLUNGER)
    # cam
    c0 = top + 82 + s
    c1 = c0 + 70
    camc = mix(YEL, WHITE, 0.45 * hl_cam * pulse(t, 0.5))
    for k in range(3):
        x0 = cx - 36 + k * 24
        p.poly([(x0, c0 + 2), (x0 + 24, c0 + 2), (x0 + 24, c0 - 12)], camc)
    p.rr([cx - 36, c0, cx + 36, c1], 10, fill=camc, outline=CAM_D, width=3)
    ring(p, cx, (c0 + c1) / 2, 66, hl_cam, t)
    # refill
    p.rect([cx - 14, c1, cx + 14, wy1], fill=mix(REFILL, YEL, 0.6 * hl_tube))
    p.rect([cx - 7, c1 + 8, cx + 7, min(wy1, c1 + 190)], fill=INK_C)
    # collar, spring and ledge
    ly = cone_top - 32
    cy_ = top + 262 + s
    p.rect([wx0, ly, cx - 20, ly + 14], fill=BLOCK_E)
    p.rect([cx + 20, ly, wx1, ly + 14], fill=BLOCK_E)
    p.rect([cx - 26, cy_, cx + 26, cy_ + 10], fill=STEEL)
    p.line(zigzag_v(cx, cy_ + 10, ly, 28, 6), mix(SPRING_C, YEL, hl_spring), 6)

# ---------------- the track (barrel wall, rolled out flat) ----------------
R_LUG = 26
def block_pts(Xs):
    return [(Xs + 30, 470), (Xs + 270, 470), (Xs + 270, 718), (Xs + 178, 810), (Xs + 178, 714),
            (Xs + 124, 714), (Xs + 30, 808)]
BLOCKS = [[(340, 470), (390, 470), (390, 718), (340, 768)], block_pts(420), block_pts(720)]

def draw_track(p, lug, T=None, pusher=None, hl_notch=0.0, hl_slot=0.0, miss=0.0, t=0.0, panel=(330, 452, 1000, 950)):
    T = T or (lambda x, y: (x, y))
    sc = T(1, 0)[0] - T(0, 0)[0]
    x0, y0 = T(panel[0], panel[1]); x1, y1 = T(panel[2], panel[3])
    with p.flat():
        p.rr([x0, y0, x1, y1], 24 * sc, fill=PANEL)
    for b in BLOCKS:
        pts = [T(*q) for q in b]
        if b is BLOCKS[2] and panel[2] < 990:
            pts = [T(*q) for q in [(750, 470), (panel[2], 470), (panel[2], 808 - (panel[2] - 750)), (750, 808)]]
        p.poly(pts, BLOCK, outline=BLOCK_E)
    # top band = rest of the barrel
    p.rect([x0, T(0, 452)[1], x1, T(0, 474)[1]], fill=BLOCK_E)
    if hl_slot > 0:
        a, b = T(688, 476), T(752, 800)
        p.rr([a[0], a[1], b[0], b[1]], 16 * sc, outline=YEL, width=max(3, 7 * sc))
    if hl_notch > 0:
        c = T(570, 740)
        ring(p, c[0], c[1], 54 * sc, hl_notch, t, col=RED if miss > 0 else YEL, w=max(3, 8 * sc))
    # lug (one tooth of the cam)
    lx, ly = T(*lug)
    r = R_LUG * sc
    p.rr([lx - r, ly - r, lx + r, ly + r], 8 * sc, fill=YEL, outline=CAM_D, width=max(2, 3 * sc))
    if pusher is not None:
        px, ptip = pusher
        top_ = 438
        # the button's slanted tooth: solid tip, see-through shaft
        q = [(px - 20, max(top_, ptip - 120)), (px + 70, max(top_, ptip - 210)), (px + 70, max(top_ + 4, ptip - 90)), (px - 20, ptip)]
        p.poly([T(*v) for v in q], WHITE, outline=INK)
        for xx, yb in ((px - 20, max(top_, ptip - 120)), (px + 70, max(top_, ptip - 210))):
            if yb > top_ + 4:
                p.line([T(xx, top_), T(xx, yb)], WHITE, max(2, 5 * sc))
        p.line([T(px - 20, top_), T(px + 70, top_)], WHITE, max(2, 5 * sc))

def pusher_state(t, x, t_in, t_c, t_rel, t_out, lug):
    """(x, tip_y) of the button's slanted tooth, or None when hidden; plus contact factor 0..1."""
    if t < t_in - 0.1 or t > t_out: return None, 0.0
    c = lug[0] * 0 + lug[1] + lug[0] - x - 32
    if t < t_c:
        k = eio(prog(t, t_in, t_c))
        return (x, lerp(480, c, k)), k
    if t < t_rel:
        return (x, c), 1.0
    k = eio(prog(t, t_rel, t_out))
    return (x, lerp(c, 480, k)), 1 - k

# ---------------- early asks (comment + follow), top slot ----------------
TOP = 372
ASK = (4.4, 8.3)
FOLLOW = (8.8, 12.6)
QTEXT = "ARE YOU A NERVOUS PEN CLICKER?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 118, TOP, kq, t, sc0=0.34)
        pill(p, 590, TOP, QTEXT, kq, bg=WHITE, size=30)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: the hook ----------------
HOOK_EV = [(0.30, 0.48, 0.62, 0.78), (1.90, 2.08, 2.24, 2.40), (2.95, 3.12, 3.28, 3.44)]
L_OUT, L_PRESS = 55.0, 78.0

def click_track(t, events, start_out=False):
    """(press 0..1, rotation degrees, tip length) for a pen clicked at the given events."""
    press, rot = 0.0, 0.0
    out = start_out
    L = L_OUT if out else 0.0
    for (a, b, c, d) in events:
        press += bump(t, a, b, c, d)
        rot += 22.5 * eio(prog(t, a, b)) + 22.5 * eio(prog(t, c, d))
        base = L_OUT if out else 0.0
        new = 0.0 if out else L_OUT
        if a <= t < c:
            L = lerp(base, L_PRESS, eio(prog(t, a, b)))
        elif c <= t < d:
            L = lerp(L_PRESS, new, eio(prog(t, c, d)))
        elif t >= d:
            L = new
        if t >= d:
            out = not out
    return press, rot, L

def lens_cam(q, ox, oy, rot, press, s, spin):
    R2 = 2 * ox
    with q.flat():
        q.rect([0, 0, R2, R2], fill=(24, 33, 50))
        for xw in (ox - 150, ox + 128):
            q.rect([xw, 0, xw + 22, R2], fill=BLOCK)
    py = oy - 92 + press * 36
    q.rect([ox - 78, 0, ox + 78, py], fill=PLUNGER)
    for k in range(5):
        x0 = ox - 78 + k * 31.2
        q.poly([(x0, py), (x0 + 31.2, py), (x0, py + 24)], PLUNGER)
    c0, c1 = oy - 50 + s, oy + 50 + s
    q.rr([ox - 108, c0, ox + 108, c1], 14, fill=YEL)
    teeth = []
    for k in range(8):
        th = math.radians(rot + k * 45)
        sn, cs = math.sin(th), math.cos(th)
        if cs > 0.05: teeth.append((cs, sn))
    for cs, sn in sorted(teeth):
        x = ox + 104 * sn
        hw = 18 * cs
        q.poly([(x - hw, c0 + 2), (x + hw, c0 + 2), (x + hw, c0 - 26)], mix(YEL, CAM_D, 0.15 + 0.5 * (1 - cs)))
        q.line([(x, c0 + 10), (x, c1 - 10)], mix(YEL, CAM_D, 0.3 + 0.6 * cs), max(2, 8 * cs))
    q.rect([ox - 28, c1, ox + 28, R2], fill=REFILL)
    q.rect([ox - 13, c1 + 8, ox + 13, R2], fill=INK_C)
    if spin > 0:
        my = (c0 + c1) / 2
        box = [ox - 150, my - 34, ox + 150, my + 34]
        q.arc(box, 25, 150, WHITE, 7)
        a = math.radians(150)
        tip = (ox + 150 * math.cos(a), my + 34 * math.sin(a))
        q.poly([tip, (tip[0] + 6, tip[1] - 22), (tip[0] + 24, tip[1] + 8)], WHITE)

LENS = (775, 650, 190)
@V.scene(0)
def hook(p, t, L):
    press, rot, Lt = click_track(t, HOOK_EV)
    cx, top, bot, w = 300, 530, 1060, 130
    kin = eback(prog(t, 0.0, 0.28))
    btn = press * 34
    # connector to the lens
    lx, ly, lr = LENS
    kl = prog(t, 0.05, 0.35)
    if kl > 0:
        p.line([(cx + 40, 588), (lx - lr * 0.82, ly - lr * 0.57)], WHITE, 4)
        p.line([(cx + 40, 640), (lx - lr * 0.82, ly + lr * 0.57)], WHITE, 4)
    pen_solid(p, cx, top + 30 * (1 - kin), bot + 30 * (1 - kin), w, btn_off=btn, L=Lt)
    p.circle(cx, 612, 48, outline=YEL, width=6)
    thumb(p, cx, top - w * 0.55 + btn - 8 * (1 - press), prog(t, 0.0, 0.3))
    # the lens: what's inside
    if kl > 0:
        r = lr * eback(kl)
        p.circle(lx, ly, r + 8, fill=WHITE)
        spin = 1.0 if t > 2.6 else max(bump(t, 0.3, 0.4, 0.75, 0.9), bump(t, 1.9, 2.0, 2.35, 2.5))
        lens(p, lx, ly, r, lambda q, ox, oy: lens_cam(q, ox, oy, rot, press, Lt * 0.35, spin))
        p.circle(lx, ly, r + 4, outline=WHITE, width=8)
    kd = bump(t, 0.2, 0.45, 2.4, 2.6)
    pill(p, 545, 432, "STRAIGHT DOWN", kd, size=38)
    if kd > 0:
        yy = 470 + 10 * math.sin(t * 9)
        arrow_to(p, (180, yy - 90), (180, yy + 10), kd, col=WHITE, width=10, head=30)
    ks = prog(t, WT(0, 9) - 0.25, WT(0, 9) + 0.05)
    pill(p, lx, ly + lr + 62, "IT SPINS!", ks, bg=YEL, size=48)
    if ks > 0:
        for ang, rr_ in [(-30, lr + 40), (210, lr + 36), (35, lr + 46)]:
            a = math.radians(ang)
            sparkle(p, lx + math.cos(a) * rr_, ly + math.sin(a) * rr_, 24 * eback(ks))

# ---------------- scene 2: inside, rolled out flat ----------------
def lug_B(t):
    kf = [(0.0, (420, 600)),
          (WT(2, 4), (420, 600)), (WT(2, 6) + 0.2, (425, 850)),
          (WT(2, 8) - 0.1, (425, 850)), (WT(2, 9) + 0.25, (490, 885)),
          (WT(2, 10) + 0.08, (490, 885)), (WT(2, 10) + 0.55, (490, 820)),
          (WT(2, 18) - 0.3, (570, 740)),
          (WT(4, 0) + 0.35, (570, 740)), (WT(4, 2) + 0.3, (575, 860)),
          (WT(4, 7) + 0.1, (640, 885)),
          (WT(4, 8) - 0.1, (640, 885)), (WT(4, 8) + 0.25, (640, 820)),
          (WT(4, 12), (720, 740)), (WT(4, 16) + 0.3, (720, 600))]
    return path_at(t, kf)

def pusher_B(t, lug):
    ps, c = pusher_state(t, 420, WT(2, 2) - 0.2, WT(2, 4), WT(2, 10) + 0.55, WT(2, 10) + 1.0, lug)
    if ps is None:
        ps, c = pusher_state(t, 570, WT(4, 0), WT(4, 0) + 0.35, WT(4, 8) - 0.1, WT(4, 8) + 0.2, lug)
    return ps, c

def s_of(lug_y, k=0.25):
    return (lug_y - 600) * k

@V.scene(1, 4)
def inside(p, t, L):
    a1, _ = L(1)
    lug = lug_B(t)
    ps, c = pusher_B(t, lug)
    s = s_of(lug[1])
    btn = c * (s + 10)
    kin = eo(prog(t, a1 - 0.3, a1 + 0.2))
    # left: the pen, cut open
    hl_cam = bump(t, WT(1, 3) - 0.15, WT(1, 3) + 0.15, WT(1, 7), WT(1, 8))
    hl_tube = bump(t, WT(1, 8) - 0.15, WT(1, 8) + 0.15, WT(1, 10), WT(1, 10) + 0.3)
    hl_spring = bump(t, WT(2, 10), WT(2, 10) + 0.3, WT(2, 18) + 0.2, WT(2, 18) + 0.5)
    pen_cut(p, 190 - 200 * (1 - kin), 500, 1060, 150, btn, s, t, hl_cam=hl_cam, hl_spring=hl_spring, hl_tube=hl_tube)
    # right: the barrel wall, rolled out flat
    if kin > 0:
        T = (lambda x, y: (x + 300 * (1 - kin), y)) if kin < 1 else None
        miss = 1.0 if t > WT(4, 8) - 0.2 else 0.0
        hl_n = max(bump(t, WT(3, 6) - 0.15, WT(3, 6) + 0.15, WT(4, 0), WT(4, 0) + 0.3),
                   bump(t, WT(4, 8) + 0.1, WT(4, 8) + 0.35, WT(4, 11) + 0.2, WT(4, 11) + 0.5))
        hl_s = bump(t, WT(4, 15) - 0.15, WT(4, 15) + 0.15, WT(4, 21), WT(4, 21) + 0.3)
        draw_track(p, lug, T=T, pusher=ps, hl_notch=hl_n, hl_slot=hl_s, miss=miss, t=t)
    # labels under the panel
    kl = prog(t, a1 + 0.2, a1 + 0.6)
    if kl > 0:
        p.text((665, 1000), "INSIDE WALL, ROLLED OUT FLAT", f2("dm", 30), mix(BG2, MUTED, kl))
        p.text((665, 1040), "SIDEWAYS = TURNING", f2("dm", 30), mix(BG2, YEL, kl))
    # line 1: the cam
    kc = bump(t, WT(1, 3) - 0.15, WT(1, 3) + 0.15, WT(1, 15), WT(1, 15) + 0.3)
    pill(p, lug[0] + 130, lug[1], "CAM", kc, size=40)
    kt = bump(t, WT(1, 8) - 0.15, WT(1, 8) + 0.15, WT(1, 10), WT(1, 10) + 0.3)
    pill(p, 330, 1110, "INK TUBE", kt, size=36)
    ko = bump(t, WT(1, 19) - 0.3, WT(1, 19), WT(2, 2), WT(2, 2) + 0.3)
    if ko > 0:
        arrow_to(p, (420, 925), (565, 925), ko, col=WHITE, width=8, head=26)
        pill(p, 492, 880, "ONE STEP", ko, size=32)
        p.rr([544, 714, 596, 766], 8, outline=WHITE, width=4)
    # line 2: press and twist, spring
    kp = bump(t, WT(2, 2) - 0.15, WT(2, 2) + 0.15, WT(2, 10), WT(2, 10) + 0.3)
    pill(p, 700, 520, "SLANTED TEETH", kp, size=36)
    if kp > 0 and ps is not None:
        arrow_to(p, (600, 560), (ps[0] + 30, ps[1] - 40), kp, col=YEL)
    ktw = bump(t, WT(2, 8) - 0.1, WT(2, 8) + 0.2, WT(2, 10), WT(2, 10) + 0.2)
    if ktw > 0:
        pill(p, 640, 900, "TWIST", ktw, bg=ORANGE, size=36)
    ksp = bump(t, WT(2, 14) - 0.15, WT(2, 14) + 0.15, WT(3, 0), WT(3, 0) + 0.3)
    pill(p, 330, 1110, "SPRING", ksp, size=36)
    kup = bump(t, WT(2, 10) + 0.08, WT(2, 10) + 0.3, WT(2, 18) - 0.3, WT(2, 18))
    if kup > 0:
        arrow_to(p, (lug[0], lug[1] + 95), (lug[0], lug[1] + 38), kup, col=GREEN, width=9)
    # line 3: the short notch, tip out
    kn = bump(t, WT(3, 6) - 0.15, WT(3, 6) + 0.15, WT(4, 0), WT(4, 0) + 0.3)
    pill(p, 570, 890, "SHORT NOTCH", kn, size=38)
    ktp = bump(t, WT(3, 12) - 0.15, WT(3, 12) + 0.15, WT(4, 0), WT(4, 0) + 0.3)
    pill(p, 345, 1110, "TIP OUT", ktp, bg=GREEN, size=40)
    # line 4: misses, long slot, tip in
    km = bump(t, WT(4, 8) + 0.1, WT(4, 8) + 0.35, WT(4, 11) + 0.2, WT(4, 11) + 0.5)
    pill(p, 470, 560, "MISSED", km, bg=RED, fg=WHITE, size=34)
    kls = bump(t, WT(4, 15) - 0.15, WT(4, 15) + 0.15, WT(4, 21) + 0.4, WT(4, 21) + 0.7)
    pill(p, 830, 890, "LONG SLOT", kls, size=38)
    kti = prog(t, WT(4, 19) - 0.15, WT(4, 19) + 0.15)
    pill(p, 345, 1110, "TIP IN", kti, bg=WHITE, size=40)
    early_asks(p, t)

# ---------------- scene 3: takes turns (top view) ----------------
STEPS_C = None
def steps_C():
    global STEPS_C
    if STEPS_C is None:
        STEPS_C = [WT(5, 1) + 0.05, WT(5, 6) + 0.05, 31.91, 32.28, 32.66, 33.0]
    return STEPS_C

MINI_X = [210, 430, 650, 870]
@V.scene(5)
def turns(p, t, L):
    a, e = L(5)
    st = steps_C()
    rot = sum(45 * eio(prog(t, s0, s0 + 0.18)) for s0 in st)
    cx, cy = 540, 625
    k = eback(prog(t, a - 0.3, a + 0.1)) * 1.12
    R = 165 * k
    if R > 4:
        p.circle(cx, cy, R, fill=BLOCK)
        with p.flat():
            p.circle(cx, cy, 140 * k, fill=PANEL)
        for j in range(8):
            ang = 22.5 + j * 45
            p.poly(rot_pts(cx, cy, [(126 * k, -9 * k), (141 * k, -11 * k), (141 * k, 11 * k), (126 * k, 9 * k)], ang), BLOCK_E)
        p.circle(cx, cy, 100 * k, fill=YEL)
        for j in range(8):
            ang = rot + j * 45
            p.poly(rot_pts(cx, cy, [(96 * k, -14 * k), (123 * k, -13 * k), (123 * k, 13 * k), (96 * k, 14 * k)], ang), YEL, outline=CAM_D)
        p.poly(rot_pts(cx, cy, [(62 * k, 0), (88 * k, -14 * k), (88 * k, 14 * k)], rot - 90), INK)
        p.circle(cx, cy, 34 * k, fill=REFILL)
        p.circle(cx, cy, 16 * k, fill=INK_C)
        p.text((cx, cy + 222), "THE CAM, FROM ABOVE", f2("dm", 30), MUTED)
    # push arrow bounces on each step
    bob = sum(bump(t, s0 - 0.12, s0, s0 + 0.05, s0 + 0.25) for s0 in st)
    if t > a - 0.2:
        arrow_to(p, (cx, 330 + 22 * bob), (cx, 400 + 22 * bob), prog(t, a - 0.2, a + 0.1), col=WHITE, width=12, head=32)
    pill(p, 300, 400, "SAME PUSH", bump(t, WT(5, 1) - 0.2, WT(5, 1) + 0.1, e + 1, e + 2), size=38)
    pill(p, 790, 400, "TAKES TURNS", prog(t, WT(5, 8) - 0.2, WT(5, 8) + 0.1), bg=ORANGE, size=38)
    for i, x in enumerate(MINI_X):
        t0 = st[2 + i]
        kp = prog(t, t0 - 0.12, t0 + 0.12)
        if kp <= 0: continue
        out = (i % 2 == 0)
        Lm = 30 * eo(prog(t, t0, t0 + 0.15)) if out else 0.0
        yy = 905 + 40 * (1 - eback(kp))
        pen_solid(p, x, yy, yy + 150, 56, btn_off=0, L=Lm, clip=False)
        pill(p, x, 1112, "OUT" if out else "IN", kp, bg=GREEN if out else WHITE, size=36)

# ---------------- scene 4: try it slowly ----------------
def lug_T(t):
    kf = [(0.0, (420, 600)), (WT(6, 5), (420, 600)), (WT(6, 8), (425, 850)),
          (WT(6, 11), (490, 885)), (WT(6, 12), (490, 885)), (WT(6, 12) + 0.35, (490, 820)),
          (WT(6, 16), (570, 740))]
    return path_at(t, kf)

TT = lambda x, y: (600 + (x - 340) * 0.8, 440 + (y - 452) * 0.8)
@V.scene(6)
def try_it(p, t, L):
    a, e = L(6)
    lug = lug_T(t)
    ps, c = pusher_state(t, 420, WT(6, 5) - 0.3, WT(6, 5), WT(6, 12), WT(6, 12) + 0.6, lug)
    Ltip = (lug[1] - 600) * 0.95
    cx = 300
    kin = eo(prog(t, a - 0.3, a + 0.2))
    yo = 120 * (1 - kin)
    # big pen tip, close up
    pen_tip(p, cx, 860 + yo, Ltip, tw=22)
    p.rr([cx - 130, 330 + yo, cx + 130, 640 + yo], 40, fill=PEN_BODY)
    p.rr([cx + 50, 350 + yo, cx + 80, 620 + yo], 10, fill=mix(PEN_BODY, WHITE, 0.32))
    p.poly([(cx - 130, 620 + yo), (cx + 130, 620 + yo), (cx + 42, 860 + yo), (cx - 42, 860 + yo)], PEN_DARK)
    for i in range(3):
        yy = 680 + 50 * i + yo
        hw = lerp(126, 42, (yy - 620 - yo) / 240)
        p.line([(cx - hw, yy), (cx + hw, yy)], mix(PEN_DARK, BG1, 0.4), 6)
    # writing position
    wy = 860 + 133 + yo
    kw = prog(t, a + 0.2, a + 0.6)
    if kw > 0:
        dashed(p, (120, wy), (1000, wy), mix(BG2, GREEN, kw), 5)
        p.text((780, wy - 26), "WRITING POSITION", f2("dm", 30), mix(BG2, GREEN, kw))
    # inset: the cam's path
    if kin > 0:
        draw_track(p, lug, T=TT, pusher=ps, t=t, panel=(340, 452, 800, 950))
    pill(p, cx, 400, "TRY IT SLOWLY", bump(t, a - 0.2, a + 0.1, WT(6, 5) - 0.2, WT(6, 5)), size=40)
    pill(p, cx, 400, "PRESSING...", bump(t, WT(6, 5) - 0.1, WT(6, 5) + 0.15, WT(6, 12), WT(6, 12) + 0.2), bg=WHITE, size=40)
    pill(p, cx, 400, "LET GO", prog(t, WT(6, 12), WT(6, 12) + 0.25), bg=WHITE, size=40)
    kx = bump(t, WT(6, 10) - 0.15, WT(6, 10) + 0.15, WT(6, 13), WT(6, 13) + 0.3)
    pill(p, 790, 900, "EXTRA FAR", kx, bg=RED, fg=WHITE, size=42)
    ks = prog(t, WT(6, 13) - 0.1, WT(6, 13) + 0.2)
    pill(p, 770, 1080, "SETTLES BACK", ks, bg=GREEN, size=40)
    tick(p, 990 - 30, 1080, 34, prog(t, WT(6, 16), WT(6, 16) + 0.3))

# ---------------- scene 5: the Jotter, 1954 ----------------
def retro_pen(p, x0, y, rot, t, h=1.5):
    """Horizontal retro clicky pen, button on the left; rot (degrees) turns its ridges."""
    p.rr([x0, y - 34 * h, x0 + 60, y + 34 * h], 12, fill=CHROME)                       # button
    p.rr([x0 + 50, y - 44 * h, x0 + 190, y + 44 * h], 16, fill=(214, 220, 228))         # metal cap
    for k in range(12):
        th = math.radians(rot + k * 30)
        sn, cs = math.sin(th), math.cos(th)
        if cs > 0.05:
            yy = y + 40 * h * sn
            p.line([(x0 + 60, yy), (x0 + 180, yy)], mix((214, 220, 228), STEEL_D, 0.4 + 0.5 * cs), max(2, 7 * cs))
    p.rr([x0 + 180, y - 40 * h, x0 + 620, y + 40 * h], 30 * h, fill=RETRO)                  # barrel
    p.rr([x0 + 200, y - 30 * h, x0 + 600, y - 20 * h], 5, fill=(80, 88, 104))
    p.poly([(x0 + 610, y - 40 * h), (x0 + 610, y + 40 * h), (x0 + 730, y + 12 * h), (x0 + 730, y - 12 * h)], (214, 220, 228))
    p.rect([x0 + 726, y - 5 * h, x0 + 750, y + 5 * h], fill=BRASS)
    p.rr([x0 + 70, y - 58 * h, x0 + 260, y - 46 * h], 6, fill=CHROME)                   # plain clip

PILE = None
def pile():
    global PILE
    if PILE is None:
        rng = np.random.default_rng(54)
        cols = [PEN_BODY, RETRO, RED, GREEN, ORANGE, (150, 120, 220), WHITE]
        PILE = []
        for i in range(44):
            PILE.append((i * 0.045, 190 + (i % 8) * 100 + float(rng.uniform(-14, 14)), 1110 - (i // 8) * 19 - float(rng.uniform(0, 4)),
                         cols[int(rng.integers(0, len(cols)))], float(rng.uniform(-4, 4))))
    return PILE

@V.scene(7)
def jotter(p, t, L):
    a, e = L(7)
    rot = 90 * eio(prog(t, WT(7, 3) - 0.2, WT(7, 3) + 0.4)) + 90 * eio(prog(t, WT(7, 5), WT(7, 5) + 0.5))
    x0 = lerp(-800, 165, eo(prog(t, a - 0.3, a + 0.4)))
    retro_pen(p, x0, 580, rot, t)
    ktw = bump(t, WT(7, 3) - 0.3, WT(7, 3), WT(7, 7) - 0.3, WT(7, 7))
    if ktw > 0:
        p.arc([x0 + 20, 480, x0 + 240, 680], 200, 340, YEL, 9)
        pill(p, x0 + 130, 720, "TWIST", ktw, bg=ORANGE, size=38)
    pill(p, 540, 420, "PARKER", bump(t, a - 0.1, a + 0.2, WT(7, 7) - 0.3, WT(7, 7) - 0.1), bg=WHITE, size=44)
    pill(p, 540, 420, "PARKER'S JOTTER", prog(t, WT(7, 7) - 0.2, WT(7, 7) + 0.1), size=44)
    ks = prog(t, WT(7, 10) - 0.2, WT(7, 10) + 0.15)
    if ks > 0:
        r = 112 * eback(ks)
        p.circle(280, 790, r, fill=(30, 44, 70), outline=YEL, width=8)
        p.text((280, 752), "LAUNCHED", f2("dm", max(8, int(24 * eback(ks)))), MUTED)
        p.text((280, 802), "1954", f2("anton", max(8, int(76 * eback(ks)))), YEL)
    t_sold = WT(7, 12)
    if t > t_sold - 0.1:
        big_number(p, t, t_sold - 0.1, 3.5, cx=700, cy=775, size=150, start=0.0, dur=1.3, fmt="{}M")
        kk = prog(t, t_sold + 0.6, t_sold + 1.0)
        p.text((700, 880), "IN ITS FIRST YEAR", f2("dm", 34), mix(BG2, WHITE, kk))
    for (dt, x, y_land, col, tilt) in pile():
        t0 = t_sold + dt
        if t < t0: continue
        u = t - t0
        y = min(y_land, 925 + 0.5 * 2600 * u * u)
        pts = rot_pts(x, y, [(-46, -7), (46, -7), (46, 7), (-46, 7)], tilt)
        p.poly(pts, col, outline=INK)

# ---------------- scene 6: even wear + the patent ----------------
def steps_E():
    return [48.75 + i * 0.62 for i in range(9)]

def rot_E(t):
    ts = steps_E()
    r = sum(45 * eio(prog(t, ts[i], ts[i] + 0.16)) for i in range(1, 8))
    r += 180 * eio(prog(t, WT(9, 9), WT(9, 11) + 0.35))
    return r

TIPX = 260
def refill_closeup(p, cx, rot, dy, t, paper=1.0):
    top, cone, ball = 420 + dy, 760 + dy, 905 + dy
    p.rr([cx - 60, top, cx + 60, cone + 10], 16, fill=REFILL)
    with p.flat():
        p.rect([cx - 30, top + 10, cx + 30, cone - 20], fill=mix(INK_C, REFILL, 0.25))
    marks = []
    for k in range(6):
        th = math.radians(rot + k * 60)
        sn, cs = math.sin(th), math.cos(th)
        if cs > 0.05: marks.append((cs, sn, k))
    for cs, sn, k in sorted(marks):
        x = cx + 56 * sn
        col = RED if k == 0 else mix(REFILL, (70, 80, 100), 0.6)
        p.line([(x, top + 24), (x, cone - 14)], mix(REFILL, col, cs), max(2, 9 * cs))
    p.poly([(cx - 60, cone), (cx + 60, cone), (cx + 20, ball - 12), (cx - 20, ball - 12)], BRASS)
    p.circle(cx, ball + 4, 24, fill=CHROME)
    th = math.radians(rot)
    if math.cos(th) > 0:
        p.circle(cx + 16 * math.sin(th), ball + 4, 6 * math.cos(th) + 2, fill=RED)
    if paper > 0:
        with p.flat():
            p.rr([80, ball + 28, 470, ball + 44], 6, fill=mix(BG2, PAPER, paper))

def socket_top(p, cx, cy, R, rot, wear, t):
    """Socket rim seen from below: 8 sectors around the ball, darkening with wear."""
    for k in range(8):
        a0 = rot + k * 45 - 22.5 + 2
        pts = [(cx + R * math.cos(math.radians(a0 + j * 41 / 8)), cy + R * math.sin(math.radians(a0 + j * 41 / 8))) for j in range(9)]
        pts += [(cx + 0.66 * R * math.cos(math.radians(a0 + j * 41 / 8)), cy + 0.66 * R * math.sin(math.radians(a0 + j * 41 / 8))) for j in range(8, -1, -1)]
        p.poly(pts, mix(BRASS, WORN, wear[k]))
    with p.flat():
        p.circle(cx, cy, 0.62 * R, fill=CHROME)
        p.circle(cx - 0.18 * R, cy - 0.18 * R, 0.16 * R, fill=(236, 240, 246))
    th = math.radians(rot)
    p.circle(cx + 0.83 * R * math.cos(th), cy + 0.83 * R * math.sin(th), 9, fill=RED)

def wear_at(t):
    ts = steps_E()
    w = [0.0] * 8
    for i in range(8):
        w[i % 8] += 0.9 * prog(t, ts[i] + 0.16, ts[i + 1])
    return w

SOCK = (760, 640, 160)
@V.scene(8, 9)
def wear_and_patent(p, t, L):
    a8, _ = L(8)
    a9, _ = L(9)
    ts = steps_E()
    rot = rot_E(t)
    kin = eo(prog(t, a8 - 0.3, a8 + 0.2))
    dy = 0.0
    dy -= 50 * eio(prog(t, WT(9, 8) - 0.5, WT(9, 8)))
    dy += 50 * eio(prog(t, WT(9, 9), WT(9, 11) + 0.35))
    writing = bump(t, ts[0] - 0.2, ts[0], ts[8], ts[8] + 0.3)
    refill_closeup(p, TIPX - 300 * (1 - kin), rot, dy, t, paper=writing)
    if writing > 0:
        ts_ = steps_E()
        n = int(clamp((t - ts_[0]) / (ts_[8] - ts_[0])) * 40)
        pts = [(TIPX - 7 * j, 934 + 6 * math.sin(j * 0.9 + 1.3)) for j in range(n + 1)]
        if len(pts) > 1:
            p.line(pts, mix(PAPER, INK_C, writing), 5)
        p.text((TIPX + 120, 980), "WRITING", f2("dm", 28), mix(BG2, WHITE, writing))
    # right: socket rim from below, sliding out when the patent arrives
    cx, cy, R = SOCK
    xo = 600 * eio(prog(t, a9 - 0.2, a9 + 0.4)) + 500 * (1 - kin)
    if xo < 590:
        wear = wear_at(t)
        socket_top(p, cx + xo, cy, R, -rot + 180, wear, t)
        p.text((cx + xo, 438), "BALL SOCKET, FROM BELOW", f2("dm", 30), MUTED)
        kpush = writing
        if kpush > 0:
            p.arrow((cx + xo - R - 120, cy), (cx + xo - R - 14, cy), WHITE, 10, 30)
            p.text((cx + xo - R - 70, cy - 44), "PUSH", f2("dm", 28), WHITE)
        pill(p, cx + xo, 880, "WEAR SPREADS EVENLY", prog(t, WT(8, 9) - 0.2, WT(8, 9) + 0.1), bg=GREEN, size=36)
    # the patent card
    kc = eo(prog(t, a9 - 0.2, a9 + 0.45))
    if kc > 0:
        x0 = lerp(1200, 545, kc)
        p.rr([x0, 420, x0 + 455, 1020], 26, fill=PAPER, shadow=True)
        p.text((x0 + 228, 492), "PATENT", f2("anton", 64), INK)
        p.text((x0 + 228, 548), "PARKER PEN CO.", f2("dm", 30), (90, 96, 110))
        kf = prog(t, WT(9, 5) - 0.2, WT(9, 5) + 0.1)
        pill(p, x0 + 228, 612, "FILED 1953", kf, bg=YEL, size=38)
        ccx, ccy, cr = x0 + 228, 790, 105
        p.circle(ccx, ccy, cr, outline=(176, 182, 194), width=6)
        p.circle(ccx, ccy, 30, fill=REFILL, outline=(160, 166, 178), width=3)
        p.circle(ccx, ccy, 13, fill=INK_C)
        sw = eio(prog(t, WT(9, 9), WT(9, 11) + 0.35))
        if sw > 0:
            p.arc([ccx - cr, ccy - cr, ccx + cr, ccy + cr], -90, -90 + 180 * sw, ORANGE, 14)
            ang = math.radians(-90 + 180 * sw)
            tip_ = (ccx + cr * math.cos(ang), ccy + cr * math.sin(ang))
            d = (-math.sin(ang), math.cos(ang))
            n = (math.cos(ang), math.sin(ang))
            p.poly([(tip_[0] + d[0] * 26, tip_[1] + d[1] * 26), (tip_[0] + n[0] * 18, tip_[1] + n[1] * 18), (tip_[0] - n[0] * 18, tip_[1] - n[1] * 18)], ORANGE)
        p.circle(ccx, ccy - cr, 10, fill=RED)
        kh = prog(t, WT(9, 9) - 0.1, WT(9, 9) + 0.2)
        if kh > 0:
            p.text((x0 + 228, 948), "HALF A TURN", f2("anton", int(56 * eback(kh)) + 1), INK)
        ke = prog(t, WT(9, 12) - 0.1, WT(9, 12) + 0.2)
        if ke > 0:
            p.text((x0 + 228, 994), "EVERY TIME THE TIP COMES OUT", f2("dm", 23), mix(PAPER, (90, 96, 110), ke))
    kt = prog(t, WT(9, 15) - 0.2, WT(9, 15) + 0.1)
    pill(p, TIPX, 1090, "TIP OUT", kt, bg=GREEN, size=40)

# ---------------- scene 7: outro ----------------
def click_events_outro():
    ev = []
    t0 = 61.3
    while t0 < 63.7:
        ev.append((t0, t0 + 0.07, t0 + 0.12, t0 + 0.2))
        t0 += 0.34
    return ev

CLICK_POS = [(300, 640), (780, 600), (290, 880), (790, 860), (330, 520), (760, 740), (300, 760)]
@V.scene(10, 11)
def outro(p, t, L):
    a10, _ = L(10)
    a11, _ = L(11)
    ev = click_events_outro()
    press, rot, Lt = click_track(t, ev)
    k = eback(prog(t, a10 - 0.3, a10 + 0.1))
    cx, top, bot, w = 540, 640, 1000, 110
    pen_solid(p, cx, top + 60 * (1 - k), bot + 60 * (1 - k), w, btn_off=press * 28, L=Lt * 0.8)
    thumb(p, cx, top - w * 0.55 + press * 28 - 6 * (1 - press), prog(t, a10 - 0.1, a10 + 0.3))
    for i, (a, b, c, d) in enumerate(ev):
        kc = bump(t, b - 0.02, b + 0.08, b + 0.3, b + 0.42)
        x, y = CLICK_POS[i % len(CLICK_POS)]
        pill(p, x, y, "CLICK!", kc, bg=YEL if i % 2 else WHITE, size=34)
    kq = bump(t, WT(10, 2) - 0.2, WT(10, 2) + 0.1, a11 - 0.3, a11)
    pill(p, 540, 372, "ARE YOU A PEN CLICKER?", kq, bg=WHITE, size=42)
    kc = bump(t, WT(10, 8) - 0.2, WT(10, 8) + 0.1, a11 - 0.3, a11)
    comment_bubble(p, 840, 470, kc, t, sc0=0.42)
    pill(p, 540, 1088, "TELL ME IN THE COMMENTS", kc, bg=WHITE, size=38)
    fk = prog(t, a11 - 0.1, a11 + 0.2)
    if fk > 0:
        pill(p, 620, 1088, "FOLLOW FOR MORE", fk, bg=WHITE, size=50)
        plus_button(p, 250, 1088, fk, t, a11)

@V.sounds
def cues(L):
    out = []
    for (a, b, c, d) in HOOK_EV:
        out += [(b - 0.02, "click"), (d - 0.04, "tick")]
    out += [(WT(2, 6) + 0.15, "click"), (WT(2, 18) - 0.32, "click"), (WT(4, 2) + 0.25, "click"),
            (WT(4, 12) - 0.05, "tick"), (WT(4, 16) + 0.28, "click")]
    out += [(s0, "click") for s0 in steps_C()]
    out += [(WT(6, 11) - 0.05, "click"), (WT(6, 16) - 0.05, "click")]
    out += [(WT(7, 10) - 0.1, "pop"), (WT(7, 12) + 1.2, "ding")]
    out += [(s0, "tick") for s0 in steps_E()[1:8]]
    out += [(L(9)[0] - 0.2, "whoosh"), (WT(9, 5) - 0.15, "pop"), (WT(9, 11) + 0.3, "click")]
    out += [(b - 0.02, "click") for (a, b, c, d) in click_events_outro()]
    out += [(WT(10, 8) - 0.2, "pop"), (L(11)[0], "ding")]
    return out


if __name__ == "__main__":
    V.main()
