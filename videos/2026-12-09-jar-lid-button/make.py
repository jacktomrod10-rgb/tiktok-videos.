"""Episode 30 (long): Why does a new jar pop when you open it? Posts 16:00 on 9 Dec 2026.
    python3 -I videos/2026-12-09-jar-lid-button/make.py tts | stills ... | render videos/2026-12-09-jar-lid-button.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "jar-lid-button", episode=30, title="Why does a jar *pop* when you open it?",
    lines=[
        "That pop from a new jar means nobody's opened it.",
        "The button in the lid is held down by a vacuum. Break the seal, air rushes in, and the button springs back up.",
        "At the factory, a jet of steam is blown over the food, just before the lid goes on.",
        "As the jar cools, that steam turns back into water, leaving a vacuum under the lid.",
        "Now the air outside pushes harder than the air inside, so it presses the button flat.",
        "It pins the whole lid down too. That's why new jars are so hard to open. It's mostly the vacuum, not the thread.",
        "A soft sealing ring inside the lid squashes onto the glass rim, so air can't sneak back in.",
        "So the button is a tiny gauge. If it's already up, or clicks when you press it, air has got in.",
        "Factories use it too, to spot jars that sealed with too little vacuum.",
        "Stuck lid? Wedge a spoon under the edge, to let a little air in. Pop, and it twists right off.",
        "Do you press the button before you buy a jar? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "That *pop* from a new jar means *nobody's* opened it.",
        "The *button* in the lid is held down by a *vacuum*. Break the seal, air *rushes* in, and the button springs back *up*.",
        "At the *factory*, a jet of *steam* is blown over the food, just before the *lid* goes on.",
        "As the jar *cools*, that steam turns back into *water*, leaving a *vacuum* under the lid.",
        "Now the air *outside* pushes harder than the air inside, so it presses the button *flat*.",
        "It *pins* the whole lid down too. That's why new jars are so *hard* to open. It's mostly the *vacuum*, not the thread.",
        "A soft *sealing* ring inside the lid squashes onto the glass *rim*, so air can't sneak back in.",
        "So the button is a tiny *gauge*. If it's already *up*, or *clicks* when you press it, air has got in.",
        "*Factories* use it too, to spot jars that sealed with too little *vacuum*.",
        "*Stuck* lid? Wedge a *spoon* under the edge, to let a little air in. *Pop*, and it twists right off.",
        "Do you *press* the button before you buy a jar? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)


from PIL import ImageDraw as _ID, ImageChops as _IC
from studio.kit import _phrase_spans, _phrases

# ---------------- palette ----------------
GLASSF, GLASSF2 = (150, 196, 228, 70), (150, 196, 228, 120)
GLASS_E, GLASS_HI = (205, 228, 245), (236, 246, 255)
SAUCE = ((206, 58, 40), (150, 36, 26), (238, 104, 74))
HONEY = ((232, 160, 40), (186, 112, 20), (250, 200, 90))
JAM = ((140, 40, 96), (96, 24, 66), (186, 76, 136))
HERB = (96, 150, 70)
LIDC, LIDC_D, LIDC_L = (226, 176, 72), (150, 106, 34), (255, 226, 146)
SEALC, SEALC_D = (255, 140, 66), (196, 92, 36)
LABELC = (242, 234, 214)
STEAM = (232, 238, 246)
SKIN, SKIN_D, NAIL = (236, 188, 156), (200, 146, 116), (250, 224, 212)
STEEL, STEEL_D, STEEL_L = (176, 184, 198), (110, 120, 138), (226, 232, 240)
BELT, BELT_D = (58, 66, 82), (34, 40, 52)
WOOD, WOOD_D = (176, 124, 76), (124, 84, 48)
COOLZ = (30, 62, 96)
TOP = 372

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

_PC = {}
def P(i, k=0):
    """Start time of phrase k (split at punctuation) of line i."""
    key = (i, k)
    if key not in _PC:
        li = V.timing["lines"][i]
        spans, _, _ = _phrase_spans(li, _phrases(V.display[i].split()))
        _PC[key] = li["start"] + spans[min(k, len(spans) - 1)][0]
    return _PC[key]

def clip_circle(p, cx, cy, r, draw):
    """Draw into a separate layer and keep only what falls inside a circle (a magnifier)."""
    layer = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    q = Pen(layer)
    q.shade = p.shade
    draw(q)
    b = (int((cx - r) * S), int((cy - r) * S), int((cx + r) * S), int((cy + r) * S))
    piece = layer.crop(b)
    m = Image.new("L", piece.size, 0)
    _ID.Draw(m).ellipse([0, 0, piece.size[0] - 1, piece.size[1] - 1], fill=255)
    piece.putalpha(_IC.multiply(piece.getchannel("A"), m))
    p.img.alpha_composite(piece, (b[0], b[1]))

def clip_y(pts, y, below=True):
    """Keep the part of a polygon below (or above) the line y."""
    out, n = [], len(pts)
    inside = (lambda q: q[1] >= y) if below else (lambda q: q[1] <= y)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        ia, ib = inside(a), inside(b)
        if ia: out.append(a)
        if ia != ib:
            k = (y - a[1]) / (b[1] - a[1])
            out.append((a[0] + (b[0] - a[0]) * k, y))
    return out

# ---------------- the jar (side view, glass you can see into) ----------------
LW, LH = 300, 62               # lid width, height
RIM = LH - 26                  # top of the glass rim (hidden under the lid)
NECK_B, SH_B = LH + 30, LH + 84
NW, JW, BH, CR = 272, 380, 360, 46
JAR_H = SH_B + BH

def _half(inset=0.0):
    nw, jw = NW / 2 - inset, JW / 2 - inset
    pts = [(-nw, RIM + inset * 0.3), (-nw, NECK_B)]
    for i in range(1, 9):
        u = i / 8
        pts.append((-lerp(nw, jw, math.sin(u * math.pi / 2)), lerp(NECK_B, SH_B, u)))
    r, bot = CR - inset * 0.5, JAR_H - inset
    pts.append((-jw, bot - r))
    for i in range(1, 8):
        a = math.pi - (i / 7) * (math.pi / 2)
        pts.append((-jw + r + r * math.cos(a), bot - r + r * math.sin(a)))
    return pts

def jar_pts(cx, y0, sc, inset=0.0):
    half = _half(inset)
    full = half + [(-x, y) for x, y in reversed(half)]
    return [(cx + x * sc, y0 + y * sc) for x, y in full]

def draw_lid(p, cx, y0, sc, button=0.0, rot=0.0, glow=0.0):
    """Lid seen from the side. button: 0 = pulled down (dished), 1 = popped up. rot turns the ribs."""
    hw, h, bw = LW / 2 * sc, LH * sc, 78 * sc
    dh = lerp(-14, 26, button) * sc
    top = [(cx - hw + 12 * sc, y0)]
    for i in range(17):
        u = -1 + 2 * i / 16
        top.append((cx + bw * u, y0 - dh * (0.5 + 0.5 * math.cos(math.pi * u))))
    top.append((cx + hw - 12 * sc, y0))
    body = top + [(cx + hw, y0 + 12 * sc), (cx + hw, y0 + h - 8 * sc), (cx + hw - 8 * sc, y0 + h),
                  (cx - hw + 8 * sc, y0 + h), (cx - hw, y0 + h - 8 * sc), (cx - hw, y0 + 12 * sc)]
    with p.flat():
        if glow > 0:
            p.line(body + [body[0]], mix(BG2, YEL, glow), max(3, 12 * sc))
        p.rect([cx - bw, y0, cx + bw, y0 + 16 * sc], fill=mix(LIDC_D, INK, 0.25))
        p.poly(body, LIDC)
        ys = y0 + h * 0.42
        p.poly([(cx - hw, ys), (cx + hw, ys), (cx + hw, y0 + h - 8 * sc), (cx + hw - 8 * sc, y0 + h),
                (cx - hw + 8 * sc, y0 + h), (cx - hw, y0 + h - 8 * sc)], mix(LIDC, LIDC_D, 0.45))
        p.line([(cx - hw, ys), (cx + hw, ys)], LIDC_D, max(1.5, 3 * sc))
        for k in range(18):
            a = rot + k * 2 * math.pi / 18
            c = math.cos(a)
            if c > 0.08:
                x = cx + (hw - 7 * sc) * math.sin(a)
                p.line([(x, ys + 6 * sc), (x, y0 + h - 9 * sc)], LIDC_D, max(1.2, 5 * sc * c))
        p.line(top, LIDC_L, max(2, 5 * sc))
        if button > 0.4:
            p.ell([cx - bw * 0.55, y0 - dh * 0.8, cx - bw * 0.1, y0 - dh * 0.45], fill=mix(LIDC, WHITE, 0.45))
    return {"dome": (cx, y0 - dh), "edge_r": (cx + hw, y0 + h), "edge_l": (cx - hw, y0 + h), "top": y0}

FLECKS = [(-0.62, 0.15), (-0.3, 0.42), (0.1, 0.18), (0.45, 0.55), (0.7, 0.3), (-0.5, 0.75), (0.25, 0.8), (-0.1, 0.6)]
PUFFS = [(-0.55, 0.45), (0.0, 0.35), (0.5, 0.5), (-0.25, 0.7), (0.3, 0.72), (0.65, 0.25), (-0.7, 0.75)]

def jar(p, cx, y0, sc, button=0.0, lid_dy=0.0, rot=0.0, lid=True, fill=0.8, food=SAUCE, label=True,
        steam=0.0, drops=0.0, t=0.0, glow=0.0, flecks=True):
    X = lambda u: cx + u * sc
    Y = lambda v: y0 + v * sc
    fc, fd, fl = food
    outer = jar_pts(cx, y0, sc)
    inner = jar_pts(cx, y0, sc, 14)
    yf = Y(SH_B + BH * (1 - fill))
    with p.flat():
        p.poly(outer, GLASSF)
        fp = clip_y(inner, yf, True)
        if len(fp) > 2: p.poly(fp, fc)
        fq = clip_y(inner, lerp(yf, Y(JAR_H), 0.6), True)
        if len(fq) > 2: p.poly(fq, mix(fc, fd, 0.6))
        p.line([(X(-JW / 2 + 16), yf), (X(JW / 2 - 16), yf)], fl, max(2, 6 * sc))
        if flecks and food is SAUCE:
            for fx, fy in FLECKS:
                p.circle(X(fx * (JW / 2 - 44)), lerp(yf + 22 * sc, Y(JAR_H - 34), fy), max(1.5, 7 * sc), fill=HERB)
        # steam trapped in the headspace, and the water drops it turns into
        if steam > 0.01:
            hx0, hx1, hy0, hy1 = X(-NW / 2 + 34), X(NW / 2 - 34), Y(RIM + 26), yf - 26 * sc
            for i, (u, v) in enumerate(PUFFS):
                r = 34 * sc * steam * (1 + 0.1 * math.sin(t * 3 + i))
                p.circle(lerp(hx0, hx1, (u + 1) / 2), lerp(hy0, hy1, v), r, fill=mix(GLASS_E, STEAM, 0.6))
        if drops > 0.01:
            for i in range(7):
                ph = (t * 0.8 + i / 7 + i * 0.13) % 1.0
                x = X(-110 + 36 * i)
                y = lerp(Y(LH + 6), yf - 6 * sc, ph)
                p.circle(x, y, max(1.5, 7 * sc * drops), fill=(196, 226, 252))
                p.circle(X(-120 + 40 * i), Y(LH + 4), max(1.5, 6 * sc * drops), fill=(196, 226, 252))
        if label:
            ly0, ly1 = Y(SH_B + 150), Y(SH_B + 290)
            p.rect([X(-JW / 2 + 3), ly0, X(JW / 2 - 3), ly1], fill=LABELC)
            p.rect([X(-JW / 2 + 3), ly0 + 14 * sc, X(JW / 2 - 3), ly0 + 30 * sc], fill=fc)
            p.rect([X(-JW / 2 + 3), ly1 - 30 * sc, X(JW / 2 - 3), ly1 - 14 * sc], fill=fc)
            p.circle(cx, (ly0 + ly1) / 2, 30 * sc, fill=fc)
            p.circle(cx - 8 * sc, (ly0 + ly1) / 2 - 10 * sc, 9 * sc, fill=mix(fc, WHITE, 0.5))
        p.line(outer, GLASS_E, max(2, 6 * sc))
        p.line([(X(-JW / 2 + 38), Y(SH_B + 24)), (X(-JW / 2 + 38), Y(SH_B + 130))], GLASS_HI, max(2, 9 * sc))
        p.line([(X(-JW / 2 + 38), Y(SH_B + 310)), (X(-JW / 2 + 38), Y(JAR_H - 60))], GLASS_HI, max(2, 9 * sc))
    k = {"yf": yf, "head": (cx, (Y(RIM) + yf) / 2), "rim": Y(RIM), "bottom": Y(JAR_H)}
    if lid:
        k.update(draw_lid(p, cx, Y(0) + lid_dy, sc, button, rot, glow))
    return k

# ---------------- small helpers ----------------
def burst(p, x, y, k, r0=40, n=10, col=YEL, w=8):
    if not 0 < k < 1: return
    for i in range(n):
        a = -math.pi / 2 + (i - (n - 1) / 2) * (math.pi * 1.3 / (n - 1))
        ra = r0 + 80 * eo(k); rb = ra + 44 * (1 - k)
        p.line([(x + ra * math.cos(a), y + ra * math.sin(a)), (x + rb * math.cos(a), y + rb * math.sin(a))], col, w * (1 - k) + 2)

def twist_arrow(p, cx, cy, rx, ry, k, col=YEL, w=10):
    if k <= 0: return
    a0 = math.radians(165)
    a1 = math.radians(165 - 150 * eo(clamp(k)))
    n = 24
    pts = [(cx + rx * math.cos(lerp(a0, a1, i / n)), cy + ry * math.sin(lerp(a0, a1, i / n))) for i in range(n + 1)]
    p.line(pts, col, w)
    tx, ty = rx * math.sin(a1), -ry * math.cos(a1)
    l = math.hypot(tx, ty) or 1
    tx, ty = tx / l, ty / l
    e = pts[-1]
    p.arrow((e[0] - tx * 8, e[1] - ty * 8), (e[0] + tx * 26, e[1] + ty * 26), col, w, 36)

def air_in(p, cx, lid_bot, sc, t, k, sides=(-1, 1)):
    """Blue air dots slipping under the lid edge into the jar."""
    if k <= 0: return
    for s in sides:
        path = [(cx + s * 250 * sc, lid_bot + 50 * sc), (cx + s * (LW / 2 + 6) * sc, lid_bot + 8 * sc),
                (cx + s * (NW / 2 - 4) * sc, lid_bot - 30 * sc), (cx + s * 90 * sc, lid_bot - 20 * sc),
                (cx + s * 50 * sc, lid_bot + 50 * sc)]
        flow_dots(p, path, t, speed=1.3, n=6, r=max(3, 11 * sc * clamp(k * 1.5)), fill=BLUE)

def finger(p, tip, sc=1.0, ang=-1.35, length=360):
    """A finger whose tip is at `tip`; ang points from the tip towards the hand."""
    dx, dy = math.cos(ang), math.sin(ang)
    base = (tip[0] + dx * length * sc, tip[1] + dy * length * sc)
    with p.flat():
        p.line([base, tip], SKIN_D, 68 * sc)
        p.line([base, tip], SKIN, 58 * sc)
        p.circle(tip[0], tip[1], 29 * sc, fill=SKIN)
        p.circle(tip[0] + dx * 32 * sc, tip[1] + dy * 32 * sc, 17 * sc, fill=NAIL)

def spoon(p, tip, ang, sc=1.0):
    dx, dy = math.cos(ang), math.sin(ang)
    cxb, cyb = tip[0] + dx * 54 * sc, tip[1] + dy * 54 * sc
    pts = []
    for i in range(28):
        a = 2 * math.pi * i / 28
        u, v = 58 * sc * math.cos(a), 30 * sc * math.sin(a)
        pts.append((cxb + u * dx - v * dy, cyb + u * dy + v * dx))
    h0 = (tip[0] + dx * 100 * sc, tip[1] + dy * 100 * sc)
    h1 = (tip[0] + dx * 400 * sc, tip[1] + dy * 400 * sc)
    with p.flat():
        p.line([h0, h1], STEEL_D, 30 * sc)
        p.line([h0, h1], STEEL, 22 * sc)
        p.circle(h1[0], h1[1], 19 * sc, fill=STEEL)
        p.poly(pts, STEEL)
        p.line(pts + [pts[0]], STEEL_D, 4 * sc)
        p.line([(cxb - dx * 30 * sc - dy * 8 * sc, cyb - dy * 30 * sc + dx * 8 * sc),
                (cxb + dx * 24 * sc - dy * 12 * sc, cyb + dy * 24 * sc + dx * 12 * sc)], STEEL_L, 6 * sc)

def belt(p, off):
    with p.flat():
        p.rr([52, 996, 1028, 1046], 22, fill=BELT_D)
        p.rr([58, 1000, 1022, 1040], 18, fill=BELT)
        for i in range(14):
            x = 70 + ((i * 80 + off) % 1120) - 40
            if 80 < x < 1000:
                p.line([(x, 1004), (x - 12, 1036)], BELT_D, 4)
        for i in range(12):
            x = 104 + i * 80
            p.circle(x, 1066, 14, fill=STEEL_D)
            a = off / 14
            p.line([(x, 1066), (x + 11 * math.cos(a), 1066 + 11 * math.sin(a))], STEEL_L, 3)

def shelf(p):
    with p.flat():
        p.rect([60, 1000, 1020, 1028], fill=WOOD)
        p.rect([60, 1028, 1020, 1040], fill=WOOD_D)
        for x in (190, 890):
            p.poly([(x - 16, 1040), (x + 16, 1040), (x + 16, 1112)], WOOD_D)

def steam_jet(p, x, y, t, k, length=90):
    if k <= 0: return
    with p.flat():
        for i in range(8):
            u = (t * 1.7 + i / 8) % 1.0
            r = (10 + 26 * u) * k
            p.circle(x + 14 * math.sin(i * 2.1 + t * 3) * u, y + length * u, r, fill=mix(BG2, STEAM, (1 - u * 0.6) * k))

def thermometer(p, x, y, hot, k=1.0):
    if k <= 0: return
    col = mix(BLUE, RED, hot)
    with p.flat():
        p.rr([x - 20, y - 130, x + 20, y + 40], 20, fill=WHITE)
        p.circle(x, y + 52, 32, fill=WHITE)
        p.circle(x, y + 52, 23, fill=col)
        p.rr([x - 9, lerp(y + 30, y - 112, 0.12 + 0.85 * hot), x + 9, y + 52], 9, fill=col)
        for i in range(5):
            yy = y - 100 + i * 28
            p.line([(x + 20, yy), (x + 34, yy)], WHITE, 4)

def dial(p, x, y, r, needle, k):
    if k <= 0: return
    r *= eback(clamp(k))
    with p.flat():
        p.circle(x, y, r + 9, fill=STEEL_D)
        p.circle(x, y, r, fill=WHITE)
        for i in range(9):
            a = math.radians(-210 + i * 30)
            col = GREEN if i < 4 else (RED if i > 5 else MUTED)
            p.line([(x + r * 0.68 * math.cos(a), y + r * 0.68 * math.sin(a)), (x + r * 0.88 * math.cos(a), y + r * 0.88 * math.sin(a))], col, max(2, 6 * r / 70))
        a = math.radians(-210 + 240 * needle)
        p.line([(x, y), (x + r * 0.74 * math.cos(a), y + r * 0.74 * math.sin(a))], INK, max(2, 7 * r / 70))
        p.circle(x, y, max(2, 9 * r / 70), fill=INK)

def ring_pulse(p, x, y, t, k, r0=30, r1=70, col=YEL):
    if k <= 0: return
    u = (t * 1.3) % 1.0
    p.circle(x, y, lerp(r0, r1, u), outline=mix(BG1, col, k * (1 - u)), width=6)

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
QTEXT = "PRESS THE BUTTON BEFORE BUYING?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 140, TOP, kq, t, sc0=0.36)
        pill(p, 590, TOP, QTEXT, kq, bg=WHITE, size=34)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: the pop, then why ----------------
J1X, J1Y = 540, 560

@V.scene(0, 1)
def hook(p, t, L):
    a1, e1 = L(1)
    p11, p12, p13 = P(1, 1), P(1, 2), P(1, 3)
    pop2 = p13 + 0.45
    if t < a1 - 0.3:
        rot = 2.0 * eio(prog(t, 0.05, 1.3))
        button = eback(prog(t, 0.45, 0.72))
        lid_dy = -12 * eo(prog(t, 0.5, 1.2))
        air = bump(t, 0.3, 0.45, 0.8, 1.1)
    else:
        back = prog(t, a1 - 0.3, a1)
        rot = 2.0 * (1 - back) + 1.4 * eio(prog(t, p11 - 0.05, p12 + 0.3))
        button = (1 - back) * (1 - back) + eback(prog(t, pop2, pop2 + 0.28))
        button = min(button, 1.3)
        lid_dy = -12 * (1 - back) - 8 * eo(prog(t, p11 + 0.15, p12))
        air = bump(t, p12 - 0.2, p12 + 0.1, pop2 + 0.3, pop2 + 0.7)
    k = jar(p, J1X, J1Y, 1.0, button=button, lid_dy=lid_dy, rot=rot, t=t)
    dx, dy = k["dome"]
    lid_bot = k["edge_r"][1]
    air_in(p, J1X, lid_bot, 1.0, t, air)
    # twist arrows whenever the lid turns
    twist_arrow(p, J1X, J1Y + 30 + lid_dy, 210, 70, bump(t, 0.0, 0.3, 1.2, 1.5))
    twist_arrow(p, J1X, J1Y + 30 + lid_dy, 210, 70, bump(t, p11 - 0.1, p11 + 0.2, p12 + 0.3, p12 + 0.6))
    # first pop
    burst(p, dx, dy, prog(t, 0.45, 0.95), r0=36)
    pill(p, 540, 470, "POP!", bump(t, 0.45, 0.7, a1 - 0.5, a1 - 0.3), bg=YEL, size=64)
    kn = bump(t, 1.55, 1.85, a1 - 0.5, a1 - 0.3)
    pill(p, 600, 1112, "NOBODY'S OPENED IT", kn, bg=WHITE, size=42)
    tick(p, 290, 1112, 34, kn)
    # rewind marker
    kr = bump(t, a1 - 0.45, a1 - 0.3, a1 + 0.1, a1 + 0.3)
    if kr > 0:
        for i in range(2):
            x = 150 + i * 44
            p.poly([(x, 560), (x + 40, 535), (x + 40, 585)], mix(BG1, WHITE, kr))
    # the button, held down by a vacuum
    kb = bump(t, a1 + 0.15, a1 + 0.45, p11 - 0.2, p11 + 0.1)
    if kb > 0:
        pill(p, 830, 480, "BUTTON", kb, bg=YEL, size=42)
        p.arrow((760, 510), (dx + 70, dy - 4), YEL, 8, 28)
        ring_pulse(p, dx, dy + 4, t, kb, 40, 90)
    ka = bump(t, a1 + 0.9, a1 + 1.2, p11 + 0.2, p11 + 0.5)
    if ka > 0:
        for i, x in enumerate((470, 540, 610)):
            off = 14 * pulse(t + i * 0.2, 0.6)
            p.arrow((x, 452 + off), (x, 520 + off), mix(BG1, BLUE, ka), 10, 30)
    kv = bump(t, p11 - 0.9, p11 - 0.6, p12, p12 + 0.4)
    pill(p, J1X, k["head"][1] + 10, "VACUUM", kv, bg=INK, fg=WHITE, size=40)
    # break the seal, air rushes in, button springs up
    pill(p, 210, 600, "AIR IN", bump(t, p12 - 0.1, p12 + 0.2, pop2 + 0.6, pop2 + 0.9), bg=BLUE, fg=INK, size=40)
    burst(p, dx, dy, prog(t, pop2, pop2 + 0.5), r0=36)
    pill(p, 540, 470, "POP!", prog(t, pop2, pop2 + 0.25), bg=YEL, size=64)
    pill(p, 540, 1112, "BUTTON SPRINGS UP", prog(t, pop2 + 0.15, pop2 + 0.45), bg=YEL, size=42)
    early_asks(p, t)

# ---------------- scene 2: the factory line, then cooling ----------------
NOZ_X, CHUTE_X, COOL_X = 330, 590, 720
SPACING, BV = 300, 115
JS = 0.42
JY = 1000 - JAR_H * JS          # jar lid top on the belt

def belt_s(t):
    return BV * (min(t, V.L(3)[0]) - V.L(3)[0])

@V.scene(2, 3)
def factory(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    s = belt_s(t)
    cool = prog(t, a3 + 0.6, P(3, 2) + 0.4)
    # cooling zone
    with p.flat():
        p.rr([COOL_X, 640, 1020, 996], 26, fill=COOLZ)
        for i in range(3):
            fx, fy = 790 + i * 85, 680
            for a in range(3):
                ang = a * math.pi / 3
                p.line([(fx - 16 * math.cos(ang), fy - 16 * math.sin(ang)), (fx + 16 * math.cos(ang), fy + 16 * math.sin(ang))], mix(COOLZ, WHITE, 0.55), 4)
    belt(p, s)
    # steam pipe and nozzle
    with p.flat():
        p.line([(60, 500), (NOZ_X, 500), (NOZ_X, 690)], STEEL_D, 36)
        p.line([(60, 500), (NOZ_X, 500), (NOZ_X, 690)], STEEL, 26)
        p.poly([(NOZ_X - 22, 684), (NOZ_X + 22, 684), (NOZ_X + 32, 724), (NOZ_X - 32, 724)], STEEL_D)
        # lid chute
        p.rr([CHUTE_X - 84, 520, CHUTE_X - 70, 700], 6, fill=STEEL_D)
        p.rr([CHUTE_X + 70, 520, CHUTE_X + 84, 700], 6, fill=STEEL_D)
    for i in range(3):
        draw_lid(p, CHUTE_X, 560 + i * 44, JS, button=1.0)
    near = 0.0
    jars = []
    for kk in range(-2, 9):
        x = -110 + SPACING * kk + s
        if -150 < x < 1230:
            jars.append(x)
            near = max(near, 1 - clamp(abs(x - NOZ_X) / 90))
    steam_jet(p, NOZ_X, 728, t, 0.45 + 0.55 * near, length=70)
    for x in jars:
        st = prog(x, NOZ_X - 30, NOZ_X + 40)
        drop = prog(x, CHUTE_X - 46, CHUTE_X - 2)
        in_cool = x > COOL_X + 20
        c = cool if in_cool else 0.0
        button = 1.0 - eback(prog(c, 0.78, 0.98)) if in_cool else 1.0
        has_lid = drop >= 1.0
        k = jar(p, x, JY, JS, button=button, lid=has_lid, steam=st * (1 - c), drops=bump(c, 0.15, 0.3, 0.8, 0.95),
                t=t, flecks=False)
        if 0 < drop < 1:
            draw_lid(p, x, lerp(648, JY, eio(drop)), JS, button=1.0)
        if not has_lid and st > 0 and abs(x - NOZ_X) < 90:
            steam_jet(p, x, JY - 10, t + 0.3, st * 0.7, length=40)
    pill(p, NOZ_X, 430, "STEAM", bump(t, P(2, 1) + 0.3, P(2, 1) + 0.6, a3 - 0.3, a3), bg=WHITE, size=40)
    pill(p, CHUTE_X + 40, 470, "LID ON", bump(t, P(2, 2) + 0.4, P(2, 2) + 0.7, a3 - 0.3, a3), bg=YEL, size=40)
    # cooling: thermometer and a magnifier on the last jar
    thermometer(p, 960, 800, 1 - cool, prog(t, a3, a3 + 0.3))
    km = prog(t, a3 + 0.1, a3 + 0.45)
    if km > 0:
        tx, ty = -110 + SPACING * 3, JY + 127 * JS
        mx, my, mr = 380, 620, 190 * eback(km)
        with p.flat():
            p.circle(tx, ty, 46, outline=YEL, width=5)
            for sgn in (-1, 1):
                ang = math.atan2(ty - my, tx - mx) + sgn * 0.5
                p.line([(mx + mr * math.cos(ang), my + mr * math.sin(ang)), (tx - 40 * math.cos(ang - sgn * 0.5), ty - 40 * math.sin(ang - sgn * 0.5))], mix(BG1, YEL, 0.7), 4)
            p.circle(mx, my, mr + 6, fill=YEL)
            p.circle(mx, my, mr, fill=(24, 40, 66))
        bt = 1.0 - eback(prog(cool, 0.78, 0.98))
        clip_circle(p, mx, my, mr, lambda q: jar(q, mx, my - 150, 1.3, button=bt, steam=1 - cool,
                                                  drops=bump(cool, 0.12, 0.28, 0.8, 0.95), t=t))
        pill(p, mx, my + 20, "VACUUM", prog(t, P(3, 2) + 0.2, P(3, 2) + 0.5), bg=INK, fg=WHITE, size=40)
        burst(p, mx, my - 150 - 10, prog(cool, 0.8, 1.0) * (1 if cool < 1 else 0), r0=40, col=BLUE)
    pill(p, 860, 600, "COOLING", bump(t, a3 + 0.2, a3 + 0.5, e3 + 1, e3 + 2), bg=BLUE, fg=INK, size=38)
    pill(p, 380, 386, "STEAM  >  WATER", prog(t, P(3, 1) + 0.1, P(3, 1) + 0.4), bg=WHITE, size=38)
    early_asks(p, t)

# ---------------- scene 3: outside air presses; the lid is pinned ----------------
J3X, J3Y, J3S = 540, 610, 0.95

@V.scene(4, 5)
def pressure(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5)
    p41 = P(4, 1)
    p50, p51, p52, p53 = P(5, 0), P(5, 1), P(5, 2), P(5, 3)
    stuck = bump(t, p51 - 0.1, p51 + 0.2, p52 - 0.2, p52 + 0.1)
    jig = 0.12 * math.sin(t * 28) * stuck
    press = 0.18 * bump(t, p41 + 0.1, p41 + 0.3, p41 + 0.5, p41 + 0.8)
    glow = bump(t, p50 + 0.1, p50 + 0.4, p51 - 0.2, p51 + 0.1) * (0.6 + 0.4 * pulse(t, 0.5))
    k = jar(p, J3X, J3Y, J3S, button=-press, rot=jig + 0.6, t=t, glow=glow)
    dx, dy = k["dome"]
    hx, hy = k["head"]
    # outside air pushes in from every side
    kr = bump(t, a4 + 0.1, a4 + 0.5, p41 - 0.3, p41 + 0.05)
    if kr > 0:
        cx, cy, rx, ry = 540, 830, 330, 330
        for i, deg in enumerate((-90, -58, -122, -28, -152, 4, 176, 34, 146)):
            kk = clamp(kr * 1.6 - i * 0.06)
            if kk <= 0: continue
            a = math.radians(deg)
            off = 16 * pulse(t + i * 0.13, 0.7)
            ex, ey = cx + (rx + off) * math.cos(a), cy + (ry + off) * math.sin(a)
            sx, sy = cx + (rx + 100 + off) * math.cos(a), cy + (ry + 100 + off) * math.sin(a)
            p.arrow((sx, sy), (ex, ey), mix(BG1, BLUE, kk), 14, 38)
        pill(p, 210, 460, "OUTSIDE AIR", prog(t, a4 + 0.4, a4 + 0.7) * (1 - prog(t, p41 - 0.3, p41)), bg=BLUE, fg=INK, size=38)
    ki = bump(t, a4 + 1.8, a4 + 2.1, p50, p50 + 0.3)
    if ki > 0:
        for s in (-1, 1):
            p.arrow((hx + s * 20, hy), (hx + s * 60, hy), mix(BG1, MUTED, ki), 5, 16)
        pill(p, hx, hy + 44, "INSIDE: VACUUM", ki, bg=INK, fg=WHITE, size=30)
    # presses the button flat
    kf = bump(t, p41 - 0.1, p41 + 0.2, p50 - 0.2, p50 + 0.1)
    if kf > 0:
        off = 12 * pulse(t, 0.5)
        p.arrow((dx, dy - 150 + off), (dx, dy - 30 + off), mix(BG1, YEL, kf), 16, 44)
        pill(p, 830, 520, "PRESSED FLAT", kf, bg=YEL, size=38)
    # pins the whole lid down
    kp = bump(t, p50, p50 + 0.3, p52 - 0.2, p52 + 0.1)
    if kp > 0:
        for i, x in enumerate((430, 485, 540, 595, 650)):
            off = 12 * pulse(t + i * 0.15, 0.6)
            p.arrow((x, 470 + off), (x, 560 + off), mix(BG1, BLUE, kp), 12, 32)
        pill(p, 540, 420, "WHOLE LID PINNED", prog(t, p50 + 0.1, p50 + 0.4) * (1 - prog(t, p51 - 0.1, p51 + 0.1)), bg=BLUE, fg=INK, size=38)
    # hard to open
    twist_arrow(p, J3X, J3Y + 30, 200, 66, stuck, col=WHITE)
    if stuck > 0:
        pill(p, 540, 420, "SO HARD TO OPEN", stuck, bg=RED, fg=WHITE, size=40)
        cross(p, 860, 640, 40, stuck, (t - p51) if t > p51 else 0.0)
        for s in (-1, 1):
            for j in range(3):
                x = J3X + s * (170 + j * 18)
                p.line([(x, 590 + j * 14), (x + s * 26, 576 + j * 14)], mix(BG1, WHITE, stuck * 0.8), 5)
    # mostly the vacuum, not the thread
    kv = prog(t, p52 + 0.05, p52 + 0.35)
    if kv > 0:
        pill(p, 205, 800, "VACUUM", kv, bg=YEL, size=52)
        tick(p, 205, 700, 40, prog(t, p52 + 0.3, p52 + 0.6))
    kt = prog(t, p53, p53 + 0.3)
    if kt > 0:
        pill(p, 880, 800, "THREAD", kt, bg=SLATE_L, fg=MUTED, size=30)

# ---------------- scene 4: the sealing ring, magnified ----------------
MX, MY, MR = 640, 720, 330

def seal_closeup(q, t, ld, sq, air_k):
    with q.flat():
        # inside the jar (left of the glass)
        q.rect([300, 900, 700, 1060], fill=SAUCE[0])
        q.line([(300, 900), (700, 900)], SAUCE[2], 6)
        # glass neck wall with its thread bead
        q.rr([690, 640, 790, 1120], 50, fill=GLASSF2)
        q.rr([690, 640, 790, 1120], 50, outline=GLASS_E, width=5)
        q.ell([776, 760, 812, 800], fill=GLASSF2)
        q.line([(790, 640 + 50), (790, 1120)], GLASS_E, 5)
        # sealing ring: squashes onto the rounded rim
        top = 586 + ld
        pts = [(652, top), (836, top)]
        for i in range(25):
            x = 836 - (836 - 652) * i / 24
            nb = top + 52 + 20 * sq - 12 * ((x - 744) / 92) ** 2
            if 690 <= x <= 790:
                yr = 690 - math.sqrt(max(0.0, 50 ** 2 - (x - 740) ** 2))
                nb = min(nb, yr + 2)
            pts.append((x, nb))
        q.poly(pts, SEALC)
        q.line(pts[2:], SEALC_D, 4)
        # the lid: top plate, skirt and the lug that hooks under the glass bead
        q.rect([290, 556 + ld, 862, 588 + ld], fill=LIDC)
        q.line([(290, 556 + ld), (862, 556 + ld)], LIDC_L, 5)
        q.rect([832, 556 + ld, 864, 790 + ld], fill=LIDC)
        q.poly([(864, 770 + ld), (864, 800 + ld), (806, 812 + ld), (806, 790 + ld)], LIDC_D)
    # outside air trying to sneak in
    if air_k > 0:
        path = [(980, 980), (900, 880), (830, 830), (812, 760), (800, 700)]
        for i in range(6):
            u = (t * 0.55 + i / 6) % 1.0
            x, y = path_point(path, u)
            q.circle(x, y, 12 * air_k * (1 - 0.6 * u), fill=BLUE)

@V.scene(6)
def seal(p, t, L):
    a6, e6 = L(6)
    p61 = P(6, 1)
    ld = -40 * (1 - eio(prog(t, a6 + 0.4, a6 + 1.3)))
    sq = eo(prog(t, a6 + 1.2, a6 + 1.8))
    air_k = prog(t, p61 - 0.2, p61 + 0.2)
    # small jar for context
    jar(p, 190, 700, 0.42, button=0.0, t=t, flecks=False)
    kz = prog(t, a6 - 0.2, a6 + 0.2)
    with p.flat():
        p.circle(253, 724, 30, outline=YEL, width=5)
        for sgn in (-1, 1):
            ang = math.radians(180 + sgn * 24)
            p.line([(283, 724 + sgn * 6), (MX + MR * kz * math.cos(ang), MY + MR * kz * math.sin(ang))], mix(BG1, YEL, 0.7), 4)
        p.circle(MX, MY, MR * eback(kz) + 8, fill=YEL)
        p.circle(MX, MY, MR * eback(kz), fill=(24, 40, 66))
    if kz > 0:
        clip_circle(p, MX, MY, MR * eback(kz), lambda q: seal_closeup(q, t, ld, sq, air_k))
    kr = prog(t, a6 + 0.5, a6 + 0.8)
    pill(p, 545, 470, "SOFT SEALING RING", kr, bg=SEALC, fg=INK, size=36)
    if kr > 0.6:
        p.arrow((640, 500), (700, 588), SEALC, 8, 26)
    pill(p, 520, 700, "GLASS RIM", prog(t, a6 + 1.5, a6 + 1.8), bg=WHITE, size=34)
    if t > a6 + 1.7:
        p.arrow((610, 690), (686, 664), WHITE, 7, 24)
    kb = prog(t, p61 + 0.3, p61 + 0.6)
    cross(p, 830, 700, 30, kb, (t - p61 - 0.3) if t > p61 + 0.3 else 0.0)
    pill(p, 880, 930, "AIR", prog(t, p61 - 0.1, p61 + 0.2), bg=BLUE, fg=INK, size=36)
    pill(p, 640, 1105, "NO WAY BACK IN", prog(t, p61 + 0.5, p61 + 0.8), bg=WHITE, size=38)

# ---------------- scene 5: the shop shelf, then the factory check ----------------
SHELF_X = (230, 540, 850)
SHELF_F = (SAUCE, HONEY, JAM)
JS5 = 0.55
J5Y = 1000 - JAR_H * JS5

def press_cycle(t, t0):
    """0..1 finger press depth for one click starting at t0."""
    return prog(t, t0, t0 + 0.14) * (1 - prog(t, t0 + 0.26, t0 + 0.5))

@V.scene(7, 8)
def gauge(p, t, L):
    a7, e7 = L(7); a8, e8 = L(8)
    p71, p72, p73, p81 = P(7, 1), P(7, 2), P(7, 3), P(8, 1)
    factory_mode = t >= a8 - 0.3
    if not factory_mode:
        shelf(p)
        xs = list(SHELF_X)
        foods = list(SHELF_F)
        ups = [0.0, 0.0, 1.0]
    else:
        off = 170 * max(0.0, t - a8)
        belt(p, -off)
        xs = [230 - off, 540 - off, 850 - off, 1160 - off]
        foods = [SAUCE, HONEY, JAM, SAUCE]
        ups = [0.0, 0.0, 1.0, 0.0]
    # finger clicks on the third jar
    depth = 0.0
    if not factory_mode:
        depth = max(press_cycle(t, p72 + 0.05), press_cycle(t, p72 + 0.65))
        ups[2] = 1.0 - eo(depth) if depth > 0 else min(1.0, 0.0 + 1.0)
    info = []
    for x, f, u in zip(xs, foods, ups):
        if -160 < x < 1240:
            info.append((x, jar(p, x, J5Y, JS5, button=u, food=f, t=t, flecks=False), u))
        else:
            info.append((x, None, u))
    if not factory_mode:
        # tiny gauge
        kg = bump(t, a7 + 0.1, a7 + 0.4, p71 - 0.1, p71 + 0.2)
        dial(p, 540, 560, 74, 0.2 + 0.6 * (0.5 + 0.5 * math.sin(t * 2.2)), kg)
        pill(p, 540, 440, "A TINY GAUGE", kg, bg=YEL, size=40)
        # sealed ones get ticks, the raised one is flagged
        ks = prog(t, p71 + 0.1, p71 + 0.4)
        for i in (0, 1):
            tick(p, SHELF_X[i], 610, 30, ks)
        ku = prog(t, p71, p71 + 0.3)
        _, k3, _ = info[2]
        if ku > 0 and k3:
            ring_pulse(p, k3["dome"][0], k3["dome"][1], t, ku, 26, 64, col=RED)
            pill(p, 850, 560 if t < p72 else 1090, "ALREADY UP", ku, bg=RED, fg=WHITE, size=36)
        kf = bump(t, p72 - 0.25, p72 + 0.05, p73 + 0.2, p73 + 0.5)
        if kf > 0 and k3:
            dx, dy = k3["dome"]
            tip = (dx + 6, dy - 30 - 260 * (1 - eo(kf)) + 22 * eo(depth))
            finger(p, tip, 0.8, -1.3)
            if depth > 0.6:
                for s in (-1, 1):
                    p.line([(dx + s * 60, dy - 10), (dx + s * 88, dy - 26)], WHITE, 5)
        pill(p, 640, 470, "CLICK!", max(bump(t, p72 + 0.15, p72 + 0.3, p72 + 0.5, p72 + 0.6), bump(t, p72 + 0.75, p72 + 0.9, p73, p73 + 0.2)), bg=WHITE, size=40)
        ka = prog(t, p73 - 0.05, p73 + 0.25)
        if ka > 0 and k3:
            air_in(p, 850, k3["edge_r"][1], JS5, t, ka)
            pill(p, 850, 560, "AIR GOT IN", ka, bg=BLUE, fg=INK, size=36)
    else:
        # detector arch
        lamp = MUTED
        for x, k, u in info:
            if k and abs(x - 540) < 50:
                lamp = RED if u > 0.5 else GREEN
        with p.flat():
            p.rr([392, 560, 416, 1000], 8, fill=STEEL_D)
            p.rr([664, 560, 688, 1000], 8, fill=STEEL_D)
            p.rr([380, 556, 700, 596], 14, fill=STEEL)
            p.circle(540, 532, 26, fill=STEEL_D)
            p.circle(540, 532, 19, fill=lamp)
            p.line([(540, 600), (540, 690)], mix(BG2, lamp, 0.6), 6)
        pill(p, 540, 1100, "FACTORY CHECK", prog(t, a8, a8 + 0.3), bg=WHITE, size=38)
        x3, k3, _ = info[2]
        hit = t > a8 + (850 - 540) / 170
        if hit:
            kk = prog(t, a8 + (850 - 540) / 170, a8 + (850 - 540) / 170 + 0.3)
            pill(p, 540, 450, "LOW VACUUM", kk, bg=RED, fg=WHITE, size=40)
            if k3:
                cross(p, x3, 620, 34, kk, t - a8 - (850 - 540) / 170)
        for i in (1, 3):
            xi, ki, _ = info[i]
            passed = (540 - xi) > 0 and ki
            if passed:
                tick(p, xi, 620, 28, clamp((540 - xi) / 60))

# ---------------- scene 6: a stuck lid and a spoon ----------------
J6X, J6Y, J6S = 480, 620, 0.9

@V.scene(9)
def spoon_trick(p, t, L):
    a9, e9 = L(9)
    p91, p92, p93, p94 = P(9, 1), P(9, 2), P(9, 3), P(9, 4)
    lever = eio(prog(t, p92 - 0.1, p92 + 0.5)) * (1 - prog(t, p94 - 0.1, p94 + 0.3))
    button = eback(prog(t, p93 - 0.05, p93 + 0.2))
    off = eio(prog(t, p94 + 0.2, p94 + 1.3))
    lid_dy = -5 * lever - 190 * off
    rot = 0.2 + 3.2 * eio(prog(t, p94, p94 + 1.3)) + 0.1 * math.sin(t * 28) * bump(t, a9, a9 + 0.2, p91 - 0.2, p91)
    k = jar(p, J6X, J6Y, J6S, button=button, lid_dy=lid_dy, rot=rot, t=t)
    dx, dy = k["dome"]
    ex, ey = J6X + LW / 2 * J6S, J6Y + LH * J6S
    # stuck
    ks = bump(t, a9, a9 + 0.25, p91 - 0.1, p91 + 0.1)
    twist_arrow(p, J6X, J6Y + 28, 190, 60, ks, col=WHITE)
    pill(p, 480, 460, "STUCK LID?", ks, bg=RED, fg=WHITE, size=44)
    # the spoon slides in and levers up
    kin = eio(prog(t, p91 - 0.1, p91 + 0.6)) * (1 - eio(prog(t, p94 - 0.1, p94 + 0.4)))
    if kin > 0:
        ang = math.radians(28 - 12 * lever)
        tip = (lerp(ex + 420, ex - 10, kin), lerp(ey + 160, ey + 2, kin) - 5 * lever)
        spoon(p, tip, ang, 0.95)
    air_in(p, J6X, ey - 5 * lever, J6S, t, bump(t, p92, p92 + 0.2, p93 + 0.3, p93 + 0.6), sides=(1,))
    pill(p, 830, 540, "LET AIR IN", bump(t, p92 + 0.05, p92 + 0.35, p93 + 0.2, p93 + 0.4), bg=BLUE, fg=INK, size=38)
    burst(p, dx, dy, prog(t, p93, p93 + 0.5), r0=34)
    pill(p, 480, 460, "POP!", bump(t, p93, p93 + 0.2, p94 + 0.3, p94 + 0.5), bg=YEL, size=60)
    twist_arrow(p, J6X, J6Y + 28 + lid_dy, 190, 60, bump(t, p94, p94 + 0.2, p94 + 1.1, p94 + 1.4), col=YEL)
    ko = prog(t, p94 + 0.9, p94 + 1.2)
    pill(p, 520, 1112, "IT TWISTS RIGHT OFF", ko, bg=GREEN, fg=INK, size=40)

# ---------------- scene 7: the question, follow ----------------
@V.scene(10, 11)
def ending(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    depth = max(press_cycle(t, a10 + 0.5), press_cycle(t, a10 + 1.3), press_cycle(t, a10 + 2.1))
    k = jar(p, 300, 660, 0.8, button=-0.15 * depth, t=t)
    dx, dy = k["dome"]
    kf = bump(t, a10 + 0.1, a10 + 0.4, a11 - 0.3, a11)
    if kf > 0:
        tip = (dx + 4, dy - 26 - 200 * (1 - eo(kf)) + 18 * eo(depth))
        finger(p, tip, 0.75, -1.3, length=230)
    kq = prog(t, a10 - 0.1, a10 + 0.25)
    comment_bubble(p, 780, 600, kq * (1 - prog(t, a11 - 0.2, a11)), t, sc0=0.62)
    if kq > 0 and t < a11:
        q = prog(t, P(10, 1), P(10, 1) + 0.3)
        if q > 0:
            p.text((780, 760), "?", f2("anton", int(120 * eback(q)) + 1), YEL)
    pill(p, 590, TOP, QTEXT, bump(t, a10 - 0.2, a10 + 0.05, a11 - 0.15, a11 + 0.05), bg=YEL, size=34)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a11 + 0.05)
    if fk > 0:
        p.text((770, 620), "EVERYDAY", f2("anton", int(76 * eback(fk)) + 1), WHITE)
        p.text((770, 710), "GENIUS", f2("anton", int(76 * eback(fk)) + 1), YEL)

@V.sounds
def cues(L):
    a1 = L(1)[0]
    pop2 = P(1, 3) + 0.45
    out = [(0.05, "whoosh"), (0.45, "pop"), (0.5, "boing"), (1.6, "ding"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(a1 - 0.4, "whoosh"), (a1 + 0.15, "pop"), (P(1, 1), "whoosh"), (P(1, 2), "whoosh"), (pop2, "pop"), (pop2 + 0.05, "boing")]
    out += [(P(2, 1) + 0.3, "whoosh"), (P(2, 1) + 0.35, "pop"), (P(2, 2) + 0.4, "pop"), (P(2, 2) + 0.9, "thud")]
    out += [(L(3)[0] + 0.1, "pop"), (P(3, 1) + 0.1, "pop"), (P(3, 2) + 0.2, "pop"), (P(3, 2) + 0.35, "thud")]
    out += [(L(4)[0] + 0.4, "whoosh"), (P(4, 1), "thud"), (P(5, 0) + 0.1, "thud"), (P(5, 1), "boing"), (P(5, 2) + 0.1, "ding"), (P(5, 3), "pop")]
    out += [(L(6)[0] + 0.5, "pop"), (L(6)[0] + 1.25, "thud"), (L(6)[0] + 1.6, "pop"), (P(6, 1) + 0.3, "boing"), (P(6, 1) + 0.6, "pop")]
    out += [(L(7)[0] + 0.15, "pop"), (P(7, 1), "pop"), (P(7, 2) + 0.2, "pop"), (P(7, 2) + 0.8, "pop"), (P(7, 3), "whoosh")]
    hit = L(8)[0] + (850 - 540) / 170
    out += [(L(8)[0], "pop"), (hit, "boing"), (hit + 0.1, "pop")]
    out += [(L(9)[0] + 0.05, "boing"), (P(9, 1), "whoosh"), (P(9, 2), "whoosh"), (P(9, 3), "pop"), (P(9, 4) + 0.1, "whoosh"), (P(9, 4) + 1.0, "ding")]
    out += [(L(10)[0] - 0.1, "pop"), (P(10, 1), "pop"), (L(11)[0] + 0.05, "pop")]
    return out

if __name__ == "__main__":
    V.main()
