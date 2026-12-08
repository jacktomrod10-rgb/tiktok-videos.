"""Episode 26 (long): Why stop signs are red octagons. Posts 07:00 on 9 Dec 2026.
    python3 -I videos/2026-12-09-stop-sign/make.py tts | stills ... | render videos/2026-12-09-stop-sign.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "stop-sign", episode=26, title="Why are stop signs *red octagons*?",
    lines=[
        "Stop signs used to be yellow.",
        "In the nineteen twenties, red was too hard to see at night, so America chose yellow instead.",
        "Red only took over in nineteen fifty-four, once new finishes could resist fading and still show up in headlights.",
        "But the colour was never the clever part. The shape was.",
        "In nineteen twenty-three, American highway engineers gave each level of danger its own shape, so drivers could react even when they couldn't read the words.",
        "A circle warned of a railway crossing, the biggest danger of all. An octagon meant stop.",
        "A diamond meant take care, and a rectangle just gave you information.",
        "And there's a thrifty reason the two most dangerous jobs went to the circle and the octagon.",
        "Cut them out of a square sheet and the corners are wasted. So the most wasteful shapes were saved for the signs needed in the fewest places.",
        "Today, a red octagon means stop in countries all over the world.",
        "What does the stop sign look like where you live? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Stop signs used to be *yellow*.",
        "In the *1920s*, red was too hard to see at *night*, so America chose *yellow* instead.",
        "*Red* only took over in *1954*, once new finishes could resist *fading* and still show up in headlights.",
        "But the colour was never the clever part. The *shape* was.",
        "In *1923*, American highway engineers gave each level of *danger* its own *shape*, so drivers could react even when they couldn't *read* the words.",
        "A *circle* warned of a *railway crossing*, the biggest danger of all. An *octagon* meant stop.",
        "A *diamond* meant take care, and a *rectangle* just gave you information.",
        "And there's a *thrifty* reason the two most dangerous jobs went to the circle and the octagon.",
        "Cut them out of a square sheet and the *corners* are *wasted*. So the most wasteful shapes were saved for the signs needed in the *fewest* places.",
        "Today, a *red octagon* means stop in countries *all over* the world.",
        "What does the *stop sign* look like where *you* live? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)


from PIL import ImageChops

# ---------------- palette ----------------
SY = (250, 196, 30)          # sign yellow
SR = (210, 38, 46)           # sign red
SW = (246, 246, 242)         # sign white
SG = (30, 128, 84)           # guide-sign green
METAL, METAL_D = (178, 186, 198), (128, 136, 150)
ROAD, ROAD_L = (52, 56, 64), (92, 98, 108)
POLE = (150, 158, 170)
SKY1, SKY2 = (92, 142, 208), (178, 208, 238)
NIGHT1, NIGHT2 = (9, 14, 32), (26, 36, 66)
FADED = (238, 178, 174)
TOP = 372
T8 = math.tan(math.radians(22.5))
PANEL = (60, 420, 1000, 1150)
_r = __import__('random').Random(17)
STARS = [(_r.uniform(90, 970), _r.uniform(440, 800)) for _ in range(26)]

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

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
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.36)
        pill(p, 590, TOP, "WHAT'S YOUR STOP SIGN LIKE?", kq, bg=WHITE, size=36)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- drawing helpers ----------------
def clipped(p, box, r, fn):
    """Draw fn(pp, ox, oy) into its own layer, clip it to a rounded rect, composite it on p."""
    x0, y0, x1, y1 = box
    w, h = max(2, int((x1 - x0) * S)), max(2, int((y1 - y0) * S))
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pp = Pen(im); pp.shade = False
    fn(pp, x0, y0)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=max(1, int(r * S)), fill=255)
    im.putalpha(ImageChops.multiply(im.getchannel("A"), mask))
    p.img.alpha_composite(im, (int(x0 * S), int(y0 * S)))

def shape_pts(kind, cx, cy, a, sx=1.0):
    if kind == "oct":
        q = [(a, a * T8), (a * T8, a), (-a * T8, a), (-a, a * T8), (-a, -a * T8), (-a * T8, -a), (a * T8, -a), (a, -a * T8)]
    elif kind == "circle":
        q = [(a * math.cos(2 * math.pi * i / 72), a * math.sin(2 * math.pi * i / 72)) for i in range(72)]
    elif kind == "diamond":
        d = a * 1.2
        q = [(d, 0), (0, d), (-d, 0), (0, -d)]
    elif kind == "rect":
        q = [(a * 1.18, a * 0.74), (-a * 1.18, a * 0.74), (-a * 1.18, -a * 0.74), (a * 1.18, -a * 0.74)]
    else:
        q = [(a, a), (-a, a), (-a, -a), (a, -a)]
    return [(cx + x * sx, cy + y) for x, y in q]

def squash_text(p, xy, s, font, fill, sx=1.0):
    fill = tuple(fill) + ((255,) if len(fill) == 3 else ())
    if abs(sx) >= 0.995:
        p.text(xy, s, font, fill); return
    bb = font.getbbox(s, anchor="mm")
    w, h = int(bb[2] - bb[0]) + 12, int(bb[3] - bb[1]) + 12
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((w / 2, h / 2), s, font=font, fill=fill, anchor="mm")
    nw = max(1, int(w * abs(sx)))
    im = im.resize((nw, h), Image.BILINEAR)
    x, y = int(xy[0] * S - nw / 2), int(xy[1] * S - h / 2)
    if x >= 0 and y >= 0: p.img.alpha_composite(im, (x, y))

def outline(p, kind, cx, cy, a, col, w=8, sx=1.0):
    pts = shape_pts(kind, cx, cy, a, sx)
    with p.flat():
        p.line(pts + [pts[0], pts[1]], col, w)

def sign(p, kind, cx, cy, a, fill, word=None, ink=INK, border=SW, sx=1.0, glow=0.0, glow_col=YEL, t=0.0,
         wsize=None, deco=None, shadow=True):
    if a < 3 or abs(sx) < 0.01: return
    if shadow and abs(sx) > 0.9:
        hw = a * (1.18 if kind == "rect" else 1.2 if kind == "diamond" else 1.0)
        hh = a * (0.74 if kind == "rect" else 1.2 if kind == "diamond" else 1.0)
        p.shadow([cx - hw * 0.85, cy - hh * 0.85, cx + hw * 0.85, cy + hh * 0.85], r=a * 0.4, dy=12, blur=14, alpha=90)
    with p.flat():
        if glow > 0:
            g = 1.12 + 0.03 * math.sin(t * 8)
            p.poly(shape_pts(kind, cx, cy, a * g, sx), mix(BG2, glow_col, clamp(glow)))
        if border is not None:
            p.poly(shape_pts(kind, cx, cy, a * 1.02, sx), (20, 24, 32))
            p.poly(shape_pts(kind, cx, cy, a, sx), border)
            p.poly(shape_pts(kind, cx, cy, a * 0.89, sx), fill)
        else:
            p.poly(shape_pts(kind, cx, cy, a, sx), fill)
    if word and abs(sx) > 0.05:
        size = wsize or int(a * 0.6)
        squash_text(p, (cx, cy + 2), word, f2("anton", max(6, size)), ink, sx)
    if deco: deco(p, cx, cy, a, sx)

def rr_deco(p, cx, cy, a, sx, col=INK):
    k = 0.6 * a
    with p.flat():
        p.line([(cx - k * sx, cy - k), (cx + k * sx, cy + k)], col, max(2, a * 0.13))
        p.line([(cx - k * sx, cy + k), (cx + k * sx, cy - k)], col, max(2, a * 0.13))
    if abs(sx) > 0.5:
        f = f2("anton", max(6, int(a * 0.36)))
        p.text((cx - 0.56 * a * sx, cy + 2), "R", f, col)
        p.text((cx + 0.56 * a * sx, cy + 2), "R", f, col)

def curve_deco(p, cx, cy, a, sx, col=INK):
    w = max(2, a * 0.15)
    with p.flat():
        p.line([(cx - 0.2 * a * sx, cy + 0.62 * a), (cx - 0.2 * a * sx, cy + 0.05 * a)], col, w)
        p.arrow((cx - 0.2 * a * sx, cy + 0.1 * a), (cx + 0.3 * a * sx, cy - 0.45 * a), col, w, max(4, a * 0.42))

def guide_deco(p, cx, cy, a, sx, col=SW):
    if abs(sx) > 0.5:
        p.text((cx - 0.3 * a * sx, cy + 2), "TOWN", f2("anton", max(6, int(a * 0.5))), col)
    with p.flat():
        p.arrow((cx + 0.42 * a * sx, cy), (cx + 0.92 * a * sx, cy), col, max(2, a * 0.13), max(4, a * 0.32))

def pole(p, x, y0, y1, col=POLE):
    if y1 <= y0: return
    with p.flat():
        p.rect([x - 9, y0, x + 9, y1], fill=col)

def sky_col(y, night):
    i = clamp((y - PANEL[1]) / (PANEL[3] - PANEL[1]))
    return mix(mix(SKY1, SKY2, i), mix(NIGHT1, NIGHT2, i), night)

def sky_panel(p, night, t, road=True):
    x0, y0, x1, y1 = PANEL
    def fn(pp, ox, oy):
        n = 16
        for i in range(n):
            ya = y0 + (y1 - y0) * i / n
            yb = y0 + (y1 - y0) * (i + 1) / n + 1
            pp.rect([x0 - ox, ya - oy, x1 - ox, yb - oy], fill=sky_col((ya + yb) / 2, night))
        if night > 0.05:
            for j, (sx_, sy_) in enumerate(STARS):
                tw = 0.55 + 0.45 * math.sin(t * 3 + j * 1.7)
                pp.circle(sx_ - ox, sy_ - oy, 2.5 + (j % 3), fill=mix(sky_col(sy_, night), (255, 250, 230), night * tw))
        if road:
            pp.rect([x0 - ox, 982 - oy, x1 - ox, 1002 - oy], fill=mix(ROAD_L, (40, 44, 52), night * 0.6))
            pp.rect([x0 - ox, 1002 - oy, x1 - ox, y1 - oy], fill=mix(ROAD, (26, 28, 34), night * 0.6))
            for j in range(6):
                dx = x0 + 40 + j * 170
                pp.rr([dx - ox, 1096 - oy, dx + 90 - ox, 1108 - oy], 5, fill=mix((226, 226, 214), (120, 120, 112), night * 0.6))
    clipped(p, PANEL, 40, fn)

def beam(p, src, k, top=440, bot=1130, x_end=1000):
    if k <= 0: return
    def fn(pp, ox, oy):
        pp.poly([(src[0] - ox, src[1] - 10 - oy), (x_end - ox, top - oy), (x_end - ox, bot - oy), (src[0] - ox, src[1] + 10 - oy)],
                (255, 240, 170, int(55 * k)))
        m1, m2 = top * 0.65 + bot * 0.35, top * 0.3 + bot * 0.7
        pp.poly([(src[0] - ox, src[1] - 5 - oy), (x_end - ox, m1 - oy), (x_end - ox, m2 - oy), (src[0] - ox, src[1] + 5 - oy)],
                (255, 246, 200, int(95 * k)))
    clipped(p, PANEL, 40, fn)

def car(p, x, y, sc=1.0, col=(96, 170, 250), lamp=0.0, night=0.0):
    body = mix(col, (30, 52, 92), night * 0.7)
    glass = mix((178, 214, 240), (40, 56, 84), night)
    with p.flat():
        p.rr([x - 80 * sc, y - 134 * sc, x + 50 * sc, y - 70 * sc], 28 * sc, fill=body)
        p.rr([x - 66 * sc, y - 122 * sc, x - 16 * sc, y - 80 * sc], 10 * sc, fill=glass)
        p.rr([x - 6 * sc, y - 122 * sc, x + 38 * sc, y - 80 * sc], 10 * sc, fill=glass)
        p.rr([x - 134 * sc, y - 86 * sc, x + 134 * sc, y - 30 * sc], 24 * sc, fill=body)
        ang = x / (28 * sc)
        for wx in (-82, 82):
            cxw, cyw = x + wx * sc, y - 28 * sc
            p.circle(cxw, cyw, 28 * sc, fill=(24, 26, 32))
            p.circle(cxw, cyw, 13 * sc, fill=(150, 156, 168))
            p.line([(cxw, cyw), (cxw + 11 * sc * math.cos(ang), cyw + 11 * sc * math.sin(ang))], (80, 84, 94), 4)
        p.rr([x + 116 * sc, y - 72 * sc, x + 134 * sc, y - 54 * sc], 6 * sc, fill=mix((236, 232, 210), (255, 246, 170), lamp))
        p.rr([x - 134 * sc, y - 72 * sc, x - 122 * sc, y - 56 * sc], 5 * sc, fill=(220, 60, 60))

# ---------------- scene 1: stop signs used to be yellow; red vanished at night ----------------
@V.scene(0, 1)
def hook(p, t, L):
    a1, e1 = L(1)
    night = eio(prog(t, a1 + 1.25, a1 + 2.0))
    sky_panel(p, night, t)
    if night > 0:
        mc = sky_col(500, night)
        with p.flat():
            p.circle(170, 520, 44, fill=mix(mc, (240, 236, 214), night))
            p.circle(190, 506, 38, fill=mc)
    lamp = prog(t, a1 + 1.9, a1 + 2.25)
    cx_car = lerp(-160, 250, eo(prog(t, 0.0, 1.5)))
    bounce = 5 * math.sin((t - 1.5) * 18) * bump(t, 1.45, 1.5, 1.7, 2.0)
    beam(p, (cx_car + 134, 1088 - 63), lamp)
    # the red sign arrives, then gets dropped
    kr = prog(t, a1 + 0.45, a1 + 0.8) * (1 - prog(t, a1 + 3.75, a1 + 4.15))
    # the yellow sign: slides right for the comparison, then back to centre
    yx = lerp(lerp(700, 800, eio(prog(t, a1 + 0.3, a1 + 0.85))), 620, eio(prog(t, a1 + 3.9, a1 + 4.5)))
    ky = eback(prog(t, 0.0, 0.3))
    pcol = mix(POLE, (58, 62, 72), night)
    pole(p, yx, 600, 990, pcol)
    if kr > 0:
        pole(p, 500, 600 + 118 * eback(kr), 990, pcol)
    car(p, cx_car, 1088 - bounce, 1.0, lamp=lamp, night=night)
    yfill = mix(SY, (236, 184, 30), night * 0.5)
    sign(p, "oct", yx, 600, 118 * ky, yfill, "STOP", INK, glow=0.6 * lamp * (0.75 + 0.25 * math.sin(t * 6)), t=t)
    if kr > 0:
        sign(p, "oct", 500, 600, 118 * eback(kr), mix(SR, (46, 14, 20), night), "STOP", mix(SW, (84, 84, 90), night),
             border=mix(SW, (84, 84, 90), night), t=t)
        cross(p, 500, 600, 54, prog(t, a1 + 2.6, a1 + 2.85) * (kr > 0.5), shake_t=t - a1 - 2.6)
        pill(p, 500, 800, "TOO DARK", bump(t, a1 + 2.7, a1 + 3.0, a1 + 3.6, a1 + 3.8), bg=RED, fg=WHITE, size=30)
    tick(p, yx + 108, 600 - 108, 36, bump(t, a1 + 3.0, a1 + 3.3, a1 + 3.7, a1 + 3.95))
    pill(p, 800, 800, "EASY TO SEE", bump(t, a1 + 3.1, a1 + 3.4, a1 + 3.6, a1 + 3.8), bg=GREEN, size=30)
    pill(p, 340, 480, "1920s", bump(t, a1 - 0.05, a1 + 0.25, a1 + 1.4, a1 + 1.6), bg=YEL, size=36)
    pill(p, 340, 480, "AT NIGHT", bump(t, a1 + 1.6, a1 + 1.85, a1 + 3.4, a1 + 3.6), bg=WHITE, size=32)
    pill(p, 620, 820, "AMERICA CHOSE YELLOW", prog(t, a1 + 3.8, a1 + 4.1), bg=YEL, size=34)
    if t > a1 + 4.1:
        for j, (dx, dy) in enumerate(((-150, -40), (150, -70), (-120, 110), (140, 90))):
            r = 16 + 8 * math.sin(t * 6 + j * 1.6)
            sparkle(p, yx + dx, 600 + dy, r * prog(t, a1 + 4.1 + j * 0.1, a1 + 4.4 + j * 0.1))
    pill(p, 540, TOP, "STOP SIGNS WERE YELLOW", bump(t, -1, 0, ASK[0] - 0.35, ASK[0] - 0.1), bg=YEL, size=42)
    early_asks(p, t)

# ---------------- scene 2: red in 1954; fading; headlights; the shape ----------------
def sun(p, cx, cy, k, t):
    if k <= 0: return
    r = 44 * eback(clamp(k))
    with p.flat():
        for j in range(10):
            ang = t * 0.8 + j * 2 * math.pi / 10
            p.line([(cx + (r + 14) * math.cos(ang), cy + (r + 14) * math.sin(ang)),
                    (cx + (r + 40) * math.cos(ang), cy + (r + 40) * math.sin(ang))], (255, 214, 90), 8)
        p.circle(cx, cy, r, fill=(255, 220, 96))

@V.scene(2, 3)
def red1954(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    night = eio(prog(t, a2 + 5.0, a2 + 5.6))
    sky_panel(p, night, t, road=False)
    # phase A: the flip from yellow to red
    u = prog(t, a2 + 0.9, a2 + 1.5)
    sx_flip = abs(math.cos(math.pi * u))
    red_side = u >= 0.5
    if t < a2 + 2.9:
        big_number(p, t, a2 - 0.2, 1954, cx=540, cy=500, size=118, start=1924, dur=1.4, fill=WHITE)
    # phase B/C: the new red sign moves right, the old red one appears and fades in the sun
    mv = eio(prog(t, a2 + 2.6, a2 + 3.2)) * (1 - eio(prog(t, a3 - 0.3, a3 + 0.4)))
    nx, na = lerp(540, 760, mv), lerp(200, 150, mv)
    na = lerp(na, 215, prog(t, a3 - 0.3, a3 + 0.4))
    ko = prog(t, a2 + 2.8, a2 + 3.15) * (1 - prog(t, a3 - 0.45, a3 - 0.15))
    fade = eio(prog(t, a2 + 3.3, a2 + 4.6))
    sun(p, 540, 520, bump(t, a2 + 2.9, a2 + 3.2, a2 + 4.9, a2 + 5.2), t)
    lampk = bump(t, a2 + 5.3, a2 + 5.6, a3 + 1.6, a3 + 2.0)
    beam(p, (60, 1000), lampk, top=520, bot=1000)
    pcol = mix(POLE, (58, 62, 72), night)
    pole(p, nx, 760, 1150, pcol)
    if ko > 0:
        pole(p, 320, 760 + 150 * eback(ko) * 0.8, 1150, pcol)
        ofill = mix(mix(SR, FADED, fade), (78, 58, 62), night)
        sign(p, "oct", 320, 760, 150 * eback(ko), ofill, "STOP", mix(SW, (120, 112, 112), night), border=mix(SW, (110, 110, 116), night), t=t)
        cross(p, 320, 760, 50, prog(t, a2 + 4.4, a2 + 4.65) * (ko > 0.5), shake_t=t - a2 - 4.4)
    drain = eio(prog(t, a3 + 0.5, a3 + 1.5))
    shape_k = prog(t, a3 + 2.2, a3 + 2.6)
    if red_side:
        fill = mix(SR, (96, 100, 112), drain)
        ink = mix(mix(SW, fill, drain * 0.7), fill, shape_k)
        bord = mix(SW, (150, 154, 164), drain)
    else:
        fill, ink, bord = SY, INK, SW
    gl = 0.65 * lampk * (0.75 + 0.25 * math.sin(t * 6)) if not shape_k else 0.0
    sign(p, "oct", nx, 760, na, fill, "STOP" if shape_k < 1 else None, ink, border=bord, sx=sx_flip, glow=gl, glow_col=RED, t=t)
    if shape_k > 0:
        outline(p, "oct", nx, 760, na * (1.0 + 0.03 * math.sin(t * 7)), mix(fill, YEL, shape_k), w=14)
        for j in range(8):
            ang = math.radians(22.5 + 45 * j)
            rr_ = na / math.cos(math.radians(22.5)) * 1.12
            sparkle(p, nx + rr_ * math.cos(ang), 760 + rr_ * math.sin(ang), (14 + 6 * math.sin(t * 7 + j)) * shape_k)
    tick(p, 760 + 106, 760 - 106, 34, prog(t, a2 + 4.6, a2 + 4.85) * (1 - prog(t, a3 - 0.4, a3 - 0.1)))
    if 0.55 < u and t < a2 + 2.8:
        for j, (dx, dy) in enumerate(((-260, -60), (260, -90), (-240, 150), (250, 130))):
            sparkle(p, 540 + dx, 760 + dy, (18 + 8 * math.sin(t * 7 + j)) * prog(t, a2 + 1.5 + 0.08 * j, a2 + 1.8 + 0.08 * j))
    pill(p, 540, 1010, "RED: 1954", bump(t, a2 + 1.6, a2 + 1.9, a2 + 2.5, a2 + 2.7), bg=RED, fg=WHITE, size=36)
    pill(p, 320, 975, "1920s RED", bump(t, a2 + 3.0, a2 + 3.3, a3 - 0.5, a3 - 0.2), bg=WHITE, size=28)
    pill(p, 760, 975, "NEW FINISH", bump(t, a2 + 3.2, a2 + 3.5, a3 - 0.5, a3 - 0.2), bg=YEL, size=28)
    pill(p, 320, 1060, "FADES", bump(t, a2 + 4.0, a2 + 4.3, a3 - 0.5, a3 - 0.2), bg=RED, fg=WHITE, size=28)
    pill(p, 760, 1060, "STAYS RED", bump(t, a2 + 4.3, a2 + 4.6, a3 - 0.5, a3 - 0.2), bg=GREEN, size=28)
    if t > FOLLOW[1] + 0.05:
        pill(p, 540, TOP, "RESISTS FADING", bump(t, FOLLOW[1] + 0.05, FOLLOW[1] + 0.3, a2 + 5.0, a2 + 5.2), bg=WHITE, size=42)
        pill(p, 540, TOP, "SHOWS UP IN HEADLIGHTS", bump(t, a2 + 5.2, a2 + 5.45, a3 - 0.2, a3), bg=GREEN, size=40)
        pill(p, 540, TOP, "THE COLOUR? NOT THE CLEVER PART", bump(t, a3, a3 + 0.25, a3 + 2.1, a3 + 2.3), bg=WHITE, size=36)
        pill(p, 540, TOP, "THE SHAPE!", prog(t, a3 + 2.3, a3 + 2.55), bg=YEL, size=52)
    early_asks(p, t)

# ---------------- scene 3: a shape for each level of danger ----------------
ROWS = [("circle", 528, SY, 74, None, rr_deco, "RAILWAY CROSSING"),
        ("oct", 706, SR, 72, "STOP", None, "STOP"),
        ("diamond", 884, SY, 64, None, curve_deco, "TAKE CARE"),
        ("rect", 1062, SG, 66, None, guide_deco, "INFORMATION")]
DANGER = [RED, ORANGE, YEL, GREEN]
_rf = __import__('random').Random(5)
FOG = [(_rf.uniform(170, 990), _rf.uniform(440, 1140), _rf.uniform(0, 6.28)) for _ in range(44)]
IX = 280

def row_sign(p, i, a_scale, t, hide_words=0.0, glow=0.0):
    kind, y, col, a, word, deco, _ = ROWS[i]
    a *= a_scale
    if a < 3: return
    ink = SW if kind in ("oct", "rect") else INK
    if hide_words > 0:
        ink = mix(ink, col, hide_words)
        if deco is not None:
            dcol = mix(SW if kind == "rect" else INK, col, hide_words)
            deco_ = (lambda dd, c: (lambda pp, cx, cy, aa, sx: dd(pp, cx, cy, aa, sx, c)))(deco, dcol)
        else:
            deco_ = None
    else:
        deco_ = deco
    sign(p, kind, IX, y, a, col, word, ink, border=SW, deco=deco_, glow=glow, glow_col=YEL, t=t, wsize=int(a * 0.62))

@V.scene(4, 6)
def shapes(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5); a6, e6 = L(6)
    turns = [(a5 - 0.1, a5 + 3.6), (a5 + 4.0, e5 + 0.3), (a6 - 0.1, a6 + 1.85), (a6 + 1.85, 999)]
    # danger arrow on the left
    ka = eio(prog(t, a4 + 0.2, a4 + 2.4))
    if ka > 0:
        y_bot, y_top = 1120, 500
        yt = lerp(y_bot, y_top, ka)
        n = 40
        with p.flat():
            for j in range(n):
                ya = lerp(y_bot, y_top, j / n)
                yb = lerp(y_bot, y_top, (j + 1) / n)
                if yb < yt - 1: continue
                f = j / (n - 1)
                c = mix(GREEN, YEL, f * 2) if f < 0.5 else mix(YEL, RED, (f - 0.5) * 2)
                p.rect([100, min(ya, yb), 124, max(ya, yb) + 1], fill=c)
            if ka >= 0.999:
                p.poly([(112, 470), (86, 506), (138, 506)], RED)
        pill(p, 140, 446, "DANGER", prog(t, a4 + 2.2, a4 + 2.5), bg=RED, fg=WHITE, size=24)
    # row highlights
    for i, (s0, s1) in enumerate(turns):
        k = bump(t, s0, s0 + 0.3, s1 - 0.3, s1)
        if k > 0:
            y = ROWS[i][1]
            with p.flat():
                p.rr([176, y - 84, 1000, y + 84], 26, fill=mix(BG2, (58, 76, 104), k))
    hide = bump(t, a4 + 6.2, a4 + 6.7, a5 - 0.35, a5)
    ky = bump(t, a4 - 0.3, a4 + 0.1, a4 + 1.3, a4 + 1.7)
    if ky > 0:
        p.text((620, 790), "1923", f2("anton", int(230 * eback(ky)) + 1), YEL)
    for i in range(4):
        pk = prog(t, a4 + 1.5 + 0.35 * i, a4 + 1.85 + 0.35 * i)
        s0, s1 = turns[i]
        gk = bump(t, s0, s0 + 0.3, s1 - 0.3, s1) * (0.7 + 0.3 * math.sin(t * 7))
        row_sign(p, i, eback(pk), t, hide_words=hide, glow=0.55 * gk)
    # fog: you can't read the words, but the shapes still show
    if hide > 0:
        def fog(pp, ox, oy):
            for j, (fx, fy, ph) in enumerate(FOG):
                fx += 40 * math.sin(t * 0.9 + ph)
                r = 95 + 25 * math.sin(ph * 1.3 + t)
                pp.circle(fx - ox, fy - oy, r, fill=(150, 166, 190, int(135 * hide)))
        clipped(p, (160, 430, 1000, 1150), 30, fog)
        for i in range(4):
            kind, y, col, a = ROWS[i][:4]
            outline(p, kind, IX, y, a * 1.06, mix(BG2, YEL, hide * (0.8 + 0.2 * math.sin(t * 6 + i))), w=9)
            tick(p, 470, y, 32, prog(t, a4 + 7.0 + 0.25 * i, a4 + 7.3 + 0.25 * i) * (1 - prog(t, a5 - 0.35, a5)))
    # labels, added as each one is described
    for i in range(4):
        s0 = turns[i][0]
        lk = prog(t, s0 + 0.15, s0 + 0.45)
        on = bump(t, s0, s0 + 0.3, turns[i][1] - 0.3, turns[i][1])
        pill(p, 690, ROWS[i][1] - (22 if i == 0 else 0), ROWS[i][6], lk, bg=mix(WHITE, YEL, on), size=34)
    pill(p, 690, ROWS[0][1] + 44, "BIGGEST DANGER", prog(t, a5 + 2.4, a5 + 2.7), bg=RED, fg=WHITE, size=24)
    pill(p, 540, TOP, "1923", bump(t, a4 - 0.2, a4 + 0.1, a4 + 1.3, a4 + 1.5), bg=YEL, size=56)
    pill(p, 540, TOP, "A SHAPE FOR EACH DANGER", bump(t, a4 + 1.5, a4 + 1.75, a4 + 6.0, a4 + 6.2), bg=WHITE, size=40)
    pill(p, 540, TOP, "CAN'T READ IT? THE SHAPE TELLS YOU", bump(t, a4 + 6.2, a4 + 6.45, a5 - 0.3, a5 - 0.05), bg=YEL, size=34)

# ---------------- scene 4: cut from a square sheet; corners wasted; fewest places ----------------
def corner_pieces(kind, a):
    out = []
    for sx_, sy_ in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        if kind == "oct":
            q = [(sx_ * a, sy_ * a * T8), (sx_ * a, sy_ * a), (sx_ * a * T8, sy_ * a)]
        else:
            q = [(sx_ * a, 0), (sx_ * a, sy_ * a), (0, sy_ * a)]
            q += [(sx_ * a * math.cos(math.radians(th)), sy_ * a * math.sin(math.radians(th))) for th in range(90, -1, -6)]
        out.append((sx_, sy_, q))
    return out

def partial(path, u):
    segs = [(path[i], path[i + 1]) for i in range(len(path) - 1)]
    lens = [math.dist(a, b) for a, b in segs]
    d = clamp(u) * sum(lens)
    out = [path[0]]
    for (a, b), l in zip(segs, lens):
        if d >= l:
            out.append(b); d -= l
        else:
            k = d / max(l, 1e-6)
            out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
            break
    return out

def coin(p, cx, cy, k, t):
    if k <= 0: return
    r = 54 * eback(clamp(k))
    w = abs(math.cos(t * 4)) * r + 4
    with p.flat():
        p.ell([cx - w, cy - r, cx + w, cy + r], fill=(204, 150, 40))
        p.ell([cx - w * 0.82, cy - r * 0.82, cx + w * 0.82, cy + r * 0.82], fill=(246, 198, 70))
    if w > r * 0.5:
        sparkle(p, cx, cy, r * 0.42 * (w / r), fill=(204, 150, 40))

MAP = (80, 440, 1000, 1140)
V_ROADS, H_ROADS, RAIL_Y = (320, 760), (612, 990), 800
RECTS = [(180, 572), (480, 572), (620, 652), (900, 572), (180, 1030), (480, 950), (620, 1030), (900, 950), (282, 700), (720, 900), (800, 690), (358, 900)]
DIAMS = [(250, 652), (560, 572), (880, 1030), (560, 950), (358, 520), (800, 1090)]
OCTS = [(282, 572), (798, 652), (282, 1030), (798, 950)]
CIRCS = [(282, 755), (798, 845)]

def town_map(p, t, k, a8):
    if k <= 0: return
    def C(c): return mix(BG2, c, k)
    def fn(pp, ox, oy):
        x0, y0, x1, y1 = MAP
        pp.rect([x0 - ox, y0 - oy, x1 - ox, y1 - oy], fill=C((62, 96, 80)))
        for bx0, bx1 in ((x0, V_ROADS[0] - 25), (V_ROADS[0] + 25, V_ROADS[1] - 25), (V_ROADS[1] + 25, x1)):
            for by0, by1 in ((y0, H_ROADS[0] - 25), (H_ROADS[0] + 25, RAIL_Y - 22), (RAIL_Y + 22, H_ROADS[1] - 25), (H_ROADS[1] + 25, y1)):
                pp.rr([bx0 + 26 - ox, by0 + 22 - oy, bx1 - 26 - ox, by1 - 22 - oy], 14, fill=C((86, 104, 128)))
        for yy in H_ROADS:
            pp.rect([x0 - ox, yy - 25 - oy, x1 - ox, yy + 25 - oy], fill=C(ROAD))
        for xx in V_ROADS:
            pp.rect([xx - 25 - ox, y0 - oy, xx + 25 - ox, y1 - oy], fill=C(ROAD))
        pp.rect([x0 - ox, RAIL_Y - 20 - oy, x1 - ox, RAIL_Y + 20 - oy], fill=C((112, 98, 86)))
        for j in range(40):
            xx = x0 + 8 + j * 24
            pp.rect([xx - ox, RAIL_Y - 18 - oy, xx + 9 - ox, RAIL_Y + 18 - oy], fill=C((70, 56, 46)))
        for dy in (-9, 9):
            pp.rect([x0 - ox, RAIL_Y + dy - 2 - oy, x1 - ox, RAIL_Y + dy + 3 - oy], fill=C(METAL))
        # a train rolling along
        tx = x1 + 200 - ((t - a8) * 160) % (x1 - x0 + 600)
        for c in range(3):
            cxx = tx + c * 118
            pp.rr([cxx - 54 - ox, RAIL_Y - 24 - oy, cxx + 54 - ox, RAIL_Y + 24 - oy], 10, fill=C((236, 120, 70) if c == 0 else (210, 214, 224)))
    clipped(p, MAP, 30, fn)
    groups = [(RECTS, "rect", SG, 18, a8 + 3.95, 0.09, None),
              (DIAMS, "diamond", SY, 16, a8 + 5.05, 0.12, None),
              (OCTS, "oct", SR, 24, a8 + 5.9, 0.16, "glow"),
              (CIRCS, "circle", SY, 24, a8 + 6.75, 0.25, "glow")]
    for pts, kind, col, a, t0, dt, g in groups:
        for j, (x, y) in enumerate(pts):
            pk = prog(t, t0 + j * dt, t0 + j * dt + 0.3)
            if pk <= 0: continue
            gl = 0.8 * (0.7 + 0.3 * math.sin(t * 7 + j)) * pk if g else 0.0
            if g:
                rk = prog(t, a8 + 7.0, a8 + 7.3)
                if rk > 0:
                    with p.flat():
                        p.circle(x, y, 40 + 6 * math.sin(t * 7 + j), outline=mix((62, 96, 80), YEL, rk), width=6)
            sign(p, kind, x, y, a * eback(pk), col, None, border=SW, glow=gl, glow_col=YEL, t=t, shadow=False)

@V.scene(7, 8)
def waste(p, t, L):
    a7, e7 = L(7); a8, e8 = L(8)
    to_map = eio(prog(t, a8 + 3.45, a8 + 3.85))
    town_map(p, t, to_map, a8)
    if to_map < 1:
        s = 1 - to_map
        coin(p, 540, 500, bump(t, a7 - 0.1, a7 + 0.25, a7 + 1.9, a7 + 2.2), t)
        sheet = prog(t, a8 - 0.3, a8 + 0.15)
        cut = prog(t, a8 + 0.35, a8 + 1.75)
        fall = prog(t, a8 + 1.95, a8 + 3.1)
        for idx, (kind, cx, col) in enumerate((("circle", 290, SY), ("oct", 790, SR))):
            pk = prog(t, a7 - 0.2 + 0.25 * idx, a7 + 0.15 + 0.25 * idx)
            a = 168 * eback(pk) * s
            cy = 760
            if a < 3: continue
            if sheet > 0 and fall <= 0:
                sa = lerp(a, a, 1) * eback(sheet)
                with p.flat():
                    p.rect([cx - sa, cy - sa, cx + sa, cy + sa], fill=METAL)
                    p.rect([cx - sa, cy - sa, cx + sa, cy - sa + 10], fill=(214, 220, 230))
            if fall > 0:
                for j, (sx_, sy_, q) in enumerate(corner_pieces(kind, a)):
                    gx, gy = sum(x for x, _ in q) / len(q), sum(y for _, y in q) / len(q)
                    ang = sx_ * fall * 0.9
                    dx, dy = sx_ * 70 * fall, 460 * fall * fall
                    pts = []
                    for x, y in q:
                        rx, ry = x - gx, y - gy
                        pts.append((cx + gx + dx + rx * math.cos(ang) - ry * math.sin(ang), cy + gy + dy + rx * math.sin(ang) + ry * math.cos(ang)))
                    with p.flat():
                        p.poly(pts, mix(METAL, (226, 104, 104), clamp(fall * 2)))
            word = "STOP" if kind == "oct" else None
            sign(p, kind, cx, cy, a * 0.98, col, word, SW if kind == "oct" else INK, deco=rr_deco if kind == "circle" else None,
                 t=t, shadow=sheet <= 0)
            if 0 < cut < 1:
                path = shape_pts(kind, cx, cy, a, 1.0)
                path = path + [path[0]]
                done = partial(path, cut)
                with p.flat():
                    p.line(done, (255, 236, 150), 7)
                hx, hy = done[-1]
                sparkle(p, hx, hy, 22 + 8 * math.sin(t * 30))
            if fall > 0.05:
                pill(p, cx, 1080, "WASTED", prog(t, a8 + 2.1 + 0.15 * idx, a8 + 2.4 + 0.15 * idx) * s, bg=RED, fg=WHITE, size=30)
            pill(p, cx, 1000, "#1 DANGER" if idx == 0 else "#2 DANGER", bump(t, a7 + 3.2 + 1.0 * idx, a7 + 3.5 + 1.0 * idx, a8 - 0.4, a8 - 0.1),
                 bg=RED if idx == 0 else ORANGE, fg=WHITE, size=32)
    pill(p, 540, TOP, "A THRIFTY REASON", bump(t, a7 - 0.2, a7 + 0.1, a7 + 1.6, a7 + 1.8), bg=YEL, size=46)
    pill(p, 540, TOP, "THE 2 MOST DANGEROUS JOBS", bump(t, a7 + 1.8, a7 + 2.05, a8 - 0.3, a8 - 0.1), bg=WHITE, size=38)
    pill(p, 540, TOP, "CUT FROM A SQUARE SHEET", bump(t, a8 - 0.1, a8 + 0.15, a8 + 1.75, a8 + 1.95), bg=WHITE, size=40)
    pill(p, 540, TOP, "THE CORNERS ARE WASTED", bump(t, a8 + 1.95, a8 + 2.2, a8 + 3.4, a8 + 3.6), bg=RED, fg=WHITE, size=40)
    pill(p, 540, TOP, "SIGNS EVERYWHERE", bump(t, a8 + 3.7, a8 + 3.95, a8 + 5.7, a8 + 5.9), bg=WHITE, size=42)
    pill(p, 540, TOP, "WASTEFUL SHAPES: FEWEST PLACES", prog(t, a8 + 5.9, a8 + 6.15), bg=YEL, size=36)

# ---------------- scene 5: red octagons all over the world ----------------
GC, GR = (540, 770), 300
LANDS = [(-100, 45, 38, 22), (-85, 30, 18, 12), (-60, -15, 18, 28), (12, 50, 18, 10), (20, 5, 22, 26), (60, 50, 30, 14),
         (95, 45, 40, 20), (105, 20, 16, 12), (135, -25, 20, 12), (138, 37, 4, 8), (-40, 70, 14, 8)]
PINS = [(-95, 42), (-78, 36), (-58, -20), (4, 48), (22, 52), (28, -6), (14, 12), (70, 48), (100, 40), (110, 22), (137, -26), (139, 37)]
OFF0, SPIN = 75.0, 26.0

def globe_x(lon, lat, t, a9):
    lp = math.radians(lon + OFF0 - SPIN * (t - a9))
    la = math.radians(lat)
    return GC[0] + GR * math.cos(la) * math.sin(lp), GC[1] - GR * math.sin(la), math.cos(lp) * math.cos(la)

@V.scene(9)
def world(p, t, L):
    a9, e9 = L(9)
    k = eback(prog(t, a9 - 0.3, a9 + 0.15))
    if k <= 0: return
    R = GR * k
    with p.flat():
        p.circle(GC[0], GC[1], R + 14, fill=(52, 92, 150))
    def fn(pp, ox, oy):
        pp.circle(GC[0] - ox, GC[1] - oy, R, fill=(36, 104, 196))
        pp.ell([GC[0] - R * 0.75 - ox, GC[1] - R * 0.85 - oy, GC[0] + R * 0.2 - ox, GC[1] - R * 0.05 - oy], fill=(52, 122, 212))
        for lon, lat, w, h in LANDS:
            x, y, vis = globe_x(lon, lat, t, a9)
            if vis <= 0.02: continue
            x, y = GC[0] + (x - GC[0]) * k, GC[1] + (y - GC[1]) * k
            ew = R * math.radians(w) * max(0.05, vis)
            eh = R * math.radians(h) * max(0.2, math.cos(math.radians(lat)))
            col = mix((36, 104, 196), (86, 176, 110), clamp(vis * 3))
            for dx, dy, f in ((0, 0, 1.0), (-0.5, 0.35, 0.7), (0.45, -0.3, 0.65)):
                pp.ell([x + dx * ew - ew * f - ox, y + dy * eh - eh * f - oy, x + dx * ew + ew * f - ox, y + dy * eh + eh * f - oy], fill=col)
    clipped(p, (GC[0] - R, GC[1] - R, GC[0] + R, GC[1] + R), R, fn)
    for j, (lon, lat) in enumerate(PINS):
        x, y, vis = globe_x(lon, lat, t, a9)
        if vis < 0.12: continue
        x, y = GC[0] + (x - GC[0]) * k, GC[1] + (y - GC[1]) * k
        lp = lon + OFF0
        t_enter = a9 + (lp - 70) / SPIN
        t0 = max(t_enter, a9 + 0.35 + 0.12 * j)
        pk = prog(t, t0, t0 + 0.3) * clamp((vis - 0.12) * 6)
        if pk <= 0: continue
        with p.flat():
            p.line([(x, y), (x, y - 34 * pk)], (230, 232, 236), 5)
        sign(p, "oct", x, y - 34 * pk - 18 * eback(pk), 20 * eback(pk), SR, None, border=SW, shadow=False)
    pill(p, 540, TOP, "RED OCTAGON = STOP", bump(t, a9 - 0.2, a9 + 0.05, a9 + 2.0, a9 + 2.2), bg=RED, fg=WHITE, size=42)
    pill(p, 540, TOP, "ALL OVER THE WORLD", prog(t, a9 + 2.2, a9 + 2.45), bg=YEL, size=44)

# ---------------- scene 6: what's yours like?; follow ----------------
@V.scene(10, 11)
def outro(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    k = eback(prog(t, a10 - 0.3, a10 + 0.1))
    bob = 8 * math.sin(t * 3)
    u1 = prog(t, a10 + 0.1, a10 + 0.5)
    u2 = prog(t, a11 - 0.1, a11 + 0.3)
    sx = abs(math.cos(math.pi * u1)) if u1 < 1 else abs(math.cos(math.pi * u2))
    if u2 >= 0.5: word, ws = "FOLLOW", 0.4
    elif u1 >= 0.5: word, ws = "?", 0.8
    else: word, ws = "STOP", 0.6
    pole(p, 540, 760, 1150)
    sign(p, "oct", 540, 760 + bob, 200 * k, SR, word, SW, sx=sx, t=t, wsize=int(200 * k * ws),
         glow=0.5 * prog(t, a11 + 0.2, a11 + 0.5) * (0.7 + 0.3 * math.sin(t * 6)))
    comment_bubble(p, 850, 520, prog(t, a10 + 2.4, a10 + 2.7), t, sc0=0.5)
    pill(p, 540, 1060, "TELL ME BELOW", bump(t, a10 + 2.6, a10 + 2.9, a11 - 0.15, a11 + 0.05), bg=WHITE, size=34)
    pill(p, 540, TOP, "WHAT'S YOUR STOP SIGN LIKE?", bump(t, a10 - 0.2, a10 + 0.05, a11 - 0.15, a11 + 0.05), bg=YEL, size=36)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a11 + 0.05)

@V.sounds
def cues(L):
    s = lambda i, x: L(i)[0] + x
    out = [(0.0, "pop"), (0.15, "whoosh"), (1.5, "thud"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(s(1, 0.0), "pop"), (s(1, 0.45), "pop"), (s(1, 1.9), "whoosh"), (s(1, 2.6), "thud"), (s(1, 3.0), "ding"), (s(1, 3.8), "pop"), (s(1, 4.1), "ding")]
    out += [(s(2, 0.9), "whoosh"), (s(2, 1.5), "ding"), (s(2, 2.8), "pop"), (s(2, 3.0), "pop"), (s(2, 4.4), "thud"), (s(2, 4.6), "ding"), (s(2, 5.3), "whoosh")]
    out += [(s(3, 0.5), "whoosh"), (s(3, 2.2), "ding"), (s(3, 2.3), "pop")]
    out += [(s(4, -0.2), "pop"), (s(4, 1.5), "pop"), (s(4, 1.85), "pop"), (s(4, 2.2), "pop"), (s(4, 2.55), "pop"), (s(4, 6.2), "whoosh"),
            (s(4, 7.0), "ding"), (s(4, 7.25), "ding")]
    out += [(s(5, 0.0), "pop"), (s(5, 2.4), "thud"), (s(5, 4.0), "pop"), (s(6, 0.0), "pop"), (s(6, 1.95), "pop")]
    out += [(s(7, 0.0), "cash"), (s(7, 3.2), "pop"), (s(7, 4.2), "pop"), (s(8, 0.35), "whoosh"), (s(8, 1.95), "thud"), (s(8, 2.1), "pop"),
            (s(8, 3.5), "whoosh"), (s(8, 5.9), "pop"), (s(8, 6.75), "ding")]
    out += [(s(9, 0.0), "pop"), (s(9, 1.0), "pop"), (s(9, 2.2), "ding")]
    out += [(s(10, 0.1), "boing"), (s(10, 2.4), "pop"), (s(11, 0.0), "whoosh"), (s(11, 0.1), "pop")]
    return out

if __name__ == "__main__":
    V.main()
