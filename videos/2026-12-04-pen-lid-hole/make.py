"""Episode 18 (long): Why pen lids have a hole in the top. Posts 19:00 on 4 Dec 2026.
    python3 -I videos/2026-12-04-pen-lid-hole/make.py tts | stills ... | render videos/2026-12-04-pen-lid-hole.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "pen-lid-hole", episode=18, title="Why does your pen lid have a *hole*?",
    lines=[
        "That hole in your pen lid isn't for the ink.",
        "It's a breathing hole. If someone ever breathes a lid in by accident, air can still get through it, so it doesn't completely block their airway.",
        "That's not just a clever idea. It's written into an international safety standard for pen caps.",
        "It covers pens that children up to fourteen are likely to use.",
        "And it gives a cap two ways to pass. Either it's too big to get into the airway at all, or it has to let air through.",
        "In the test, at least eight litres of air a minute have to make it past the cap.",
        "On the classic Bic Cristal, that's the little hole right at the tip of the lid.",
        "The pen goes back to nineteen fifty, but the hole in its lid was only added decades later.",
        "And there's a second hole most people never spot: a tiny one in the side of the pen itself.",
        "It keeps the air pressure inside the pen the same as outside, so the ink can keep flowing down to the tip.",
        "So one hole helps the pen write. The other one is there, just in case.",
        "Grab the nearest pen. Does its lid have a hole? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "That *hole* in your pen lid isn't for the *ink*.",
        "It's a *breathing hole*. If someone ever breathes a lid in by *accident*, *air* can still get through it, so it doesn't completely *block* their airway.",
        "That's not just a clever idea. It's written into an international *safety standard* for pen caps.",
        "It covers pens that *children* up to *14* are likely to use.",
        "And it gives a cap *two ways* to pass. Either it's *too big* to get into the airway at all, or it has to *let air through*.",
        "In the test, at least *8 litres* of air a *minute* have to make it past the cap.",
        "On the classic *Bic Cristal*, that's the little hole right at the *tip* of the lid.",
        "The pen goes back to *1950*, but the hole in its lid was only added *decades later*.",
        "And there's a *second hole* most people never spot: a *tiny* one in the *side* of the pen itself.",
        "It keeps the *air pressure* inside the pen the *same* as outside, so the *ink* can keep flowing down to the *tip*.",
        "So one hole helps the pen *write*. The other one is there, just in *case*.",
        "Grab the *nearest* pen. Does its lid have a *hole*? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)


# ---------------- palette ----------------
CAP = (40, 92, 206)
INKC = (34, 74, 196)
AIR = (196, 234, 255)
WALL = (212, 128, 142)
BARREL = (205, 222, 240, 64)
BARREL_E = (176, 196, 218)
FACET = (150, 170, 196)
TUBE = (226, 234, 244)
DIAL = (26, 38, 58)
CAP_COLS = [(40, 92, 206), (226, 70, 76), (40, 44, 52), (46, 170, 110), (40, 92, 206), (226, 70, 76)]
TOP = 372

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def at(L, i, f):
    a, e = L(i)
    return a + (e - a) * f

def ebounce(x):
    x = clamp(x)
    n1, d1 = 7.5625, 2.75
    if x < 1 / d1: return n1 * x * x
    if x < 2 / d1: x -= 1.5 / d1; return n1 * x * x + .75
    if x < 2.5 / d1: x -= 2.25 / d1; return n1 * x * x + .9375
    x -= 2.625 / d1; return n1 * x * x + .984375

def dashed(p, x0, y0, x1, y1, col, w=4, dash=22, gap=14):
    ln = math.dist((x0, y0), (x1, y1))
    d = 0.0
    while d < ln:
        a, b = d / ln, min(1.0, (d + dash) / ln)
        p.line([(lerp(x0, x1, a), lerp(y0, y1, a)), (lerp(x0, x1, b), lerp(y0, y1, b))], col, w)
        d += dash + gap

def plus_button(p, cx, cy, k, t, t0):
    if k <= 0: return
    r = 40 * eback(clamp(k))
    p.circle(cx, cy, r, fill=RED)
    p.line([(cx - r * .45, cy), (cx + r * .45, cy)], fill=WHITE, width=10)
    p.line([(cx, cy - r * .45), (cx, cy + r * .45)], fill=WHITE, width=10)
    if t > t0 + 0.4:
        u = (t - t0 - 0.4) % 1.1 / 1.1
        p.circle(cx, cy, lerp(44, 70, u), outline=YEL, width=7 * (1 - u) + 1)

def follow_badge(p, t, t0, t1, y=TOP):
    """On-screen follow ask by the 10-second mark."""
    k = bump(t, t0, t0 + 0.3, t1 - 0.25, t1)
    pill(p, 575, y, "FOLLOW FOR MORE EVERYDAY GENIUS", k, bg=WHITE, size=36)
    plus_button(p, 112, y, k, t, t0)

def hl_ring(p, cx, cy, r0, r1, k, t):
    if k <= 0: return
    u = (t % 1.0)
    p.circle(cx, cy, lerp(r0, r1, u), outline=YEL, width=(7 * (1 - u) + 1) * k)

# ---------------- objects ----------------
def lid(p, orient, ox, oy, w, h, t=0.0, col=CAP, xray=0.0, hole_k=1.0, hole_hl=0.0, clip=True):
    """A tapered pen lid with a rounded tip, a hole in the tip and a clip.
    orient 'v': (ox, oy) = (centre x, top), tip at the top.  'h': (ox, oy) = (left x, centre y), tip on the right."""
    if w < 4 or h < 4: return
    if orient == "v":
        P = lambda u, v: (ox + v, oy + h - u)
        side = 1
    else:
        P = lambda u, v: (ox + u, oy + v)
        side = -1
    rt = w * 0.31
    hb = h - rt
    hw = lambda u: w / 2 * lerp(1.0, 0.62, clamp(u / hb))
    us = np.linspace(0, hb, 12)
    arc = [(hb + rt * math.sin(a), -rt * math.cos(a)) for a in np.linspace(0, math.pi, 16)]
    outline = [P(u, -hw(u)) for u in us] + [P(u, v) for u, v in arc] + [P(u, hw(u)) for u in us[::-1]]
    xs, ys = [q[0] for q in outline], [q[1] for q in outline]
    p.shadow([min(xs), min(ys), max(xs), max(ys)], r=w * 0.3, dy=9, blur=11, alpha=85)
    dk, lt = mix(col, INK, 0.28), mix(col, WHITE, 0.32)
    with p.flat():
        p.poly(outline, col)
        band = lambda f0, f1, u0, u1: [P(u, -hw(u) + 2 * hw(u) * f0) for u in np.linspace(u0, u1, 8)] + \
                                      [P(u, -hw(u) + 2 * hw(u) * f1) for u in np.linspace(u1, u0, 8)]
        p.poly(band(0.16, 0.32, w * 0.12, hb), lt)
        p.poly(band(0.8, 1.0, 0, hb), dk)
        p.poly([P(0, -hw(0)), P(0, hw(0)), P(w * 0.1, hw(w * 0.1)), P(w * 0.1, -hw(w * 0.1))], dk)
        if xray > 0:
            cav = mix(col, INK, 0.62 * xray)
            cu = np.linspace(2, hb - rt * 0.3, 10)
            p.poly([P(u, -hw(u) * 0.6) for u in cu] + [P(u, hw(u) * 0.6) for u in cu[::-1]], cav)
            cw = w * 0.09
            p.poly([P(hb - rt * 0.4, -cw), P(h, -cw), P(h, cw), P(hb - rt * 0.4, cw)], cav)
        if clip:   # a separate clip: joined to the lid near the tip, a thin gap along its length
            cu0, cu1 = h * 0.32, hb * 0.86
            cs = np.linspace(cu0, cu1, 8)
            pts = [P(u, side * (hw(u) + w * 0.025)) for u in cs] + [P(u, side * (hw(u) + w * 0.12)) for u in cs[::-1]]
            p.poly(pts, mix(col, INK, 0.18))
            p.poly([P(cu1 - w * 0.02, side * (hw(cu1) - w * 0.04)), P(hb * 0.97, side * (hw(hb * 0.97) - w * 0.04)),
                    P(hb * 0.97, side * (hw(hb * 0.97) + w * 0.12)), P(cu1 - w * 0.02, side * (hw(cu1) + w * 0.12))], mix(col, INK, 0.18))
            fx, fy = P(cu0, side * (hw(cu0) + w * 0.06))
            p.circle(fx, fy, w * 0.065, fill=mix(col, INK, 0.18))
        if hole_k > 0:
            hw2 = w * 0.1 * hole_k
            p.poly([P(h - w * 0.16, -hw2), P(h + 1, -hw2), P(h + 1, hw2), P(h - w * 0.16, hw2)], INK)
    tx, ty = P(h - 5, 0)
    hl_ring(p, tx, ty, w * 0.28, w * 0.62, hole_hl, t)

def lid_v(p, cx, top, w, h, t=0.0, col=CAP, xray=0.0, hole_k=1.0, hole_hl=0.0, clip=True):
    """A pen lid standing up: open end at the bottom, the tip (with its hole) at the top."""
    lid(p, "v", cx, top, w, h, t, col, xray, hole_k, hole_hl, clip)

def lid_h(p, xl, cy, L, w, t=0.0, col=CAP, hole_k=1.0, hole_hl=0.0):
    """A pen lid lying down: open end on the left, the tip (with its hole) on the right, clip on top."""
    lid(p, "h", xl, cy, w, L, t, col, 0.0, hole_k, hole_hl, True)

def cap_end(p, cx, cy, r, hole_k=1.0, col=CAP):
    """The lid's tip seen end on: a disc with the hole in the middle."""
    if r < 3: return
    p.circle(cx, cy, r, fill=col)
    with p.flat():
        p.circle(cx, cy, r * 0.8, outline=mix(col, INK, 0.25), width=max(2, r * 0.05))
        if hole_k > 0:
            p.circle(cx, cy, r * 0.24 * hole_k, fill=INK)

def pen_h(p, x0, x1, cy, h, t, cap_off=0.0, hole_k=1.0, cap_hl=0.0, side_hl=0.0, ink_back=0.0, flow=0.0, show_cap=True):
    """A clear hexagonal ballpoint lying down, tip on the right. Returns the side hole's (x, y)."""
    cone0 = x1 - 120
    hx, hy = x0 + (cone0 - x0) * 0.45, cy - h * 0.3
    with p.flat():
        p.rr([x0 + 36, cy - h / 2, cone0, cy + h / 2], 14, fill=BARREL, outline=BARREL_E, width=3)
        p.poly([(cone0, cy - h / 2 + 2), (x1 - 40, cy - h * 0.15), (x1 - 40, cy + h * 0.15), (cone0, cy + h / 2 - 2)], BARREL)
        p.line([(cone0, cy - h / 2 + 2), (x1 - 40, cy - h * 0.15)], BARREL_E, 3)
        p.line([(cone0, cy + h / 2 - 2), (x1 - 40, cy + h * 0.15)], BARREL_E, 3)
        p.line([(x0 + 52, cy - h * 0.22), (cone0 - 10, cy - h * 0.22)], FACET, 3)
        p.line([(x0 + 52, cy + h * 0.22), (cone0 - 10, cy + h * 0.22)], FACET, 3)
        tx0, tx1, th = x0 + 58, x1 - 44, h * 0.13
        p.rr([tx0, cy - th, tx1, cy + th], th, fill=TUBE)
        xi = lerp(tx0 + 3, cone0 - 60, ink_back)
        p.rr([xi, cy - th + 3, tx1 - 3, cy + th - 3], th - 3, fill=INKC)
        if flow > 0:
            for k in range(7):
                u = (t * 0.45 + k / 7) % 1.0
                p.circle(lerp(xi + 12, tx1 - 12, u), cy, th * 0.42 * flow, fill=mix(INKC, WHITE, 0.5))
        p.poly([(x1 - 44, cy - h * 0.14), (x1 - 10, cy - h * 0.06), (x1 - 10, cy + h * 0.06), (x1 - 44, cy + h * 0.14)], EDGE)
        br = h * 0.08
        p.circle(x1 - 8, cy, br, fill=(236, 236, 236))
        a = t * 9
        p.line([(x1 - 8 - br * 0.8 * math.cos(a), cy - br * 0.8 * math.sin(a)), (x1 - 8 + br * 0.8 * math.cos(a), cy + br * 0.8 * math.sin(a))], MUTED, 2)
        p.circle(hx, hy, h * 0.075, fill=INK)
        p.rr([x0, cy - h * 0.36, x0 + 50, cy + h * 0.36], 12, fill=CAP)
    hl_ring(p, hx, hy, h * 0.16, h * 0.5, side_hl, t)
    if show_cap and cap_off < 1:
        capL, cw = 270, h * 1.3
        lid_h(p, x1 - capL + 40 + 900 * eio(cap_off), cy, capL, cw, t, hole_k=hole_k, hole_hl=cap_hl)
    return hx, hy

def drop(p, cx, cy, r, col):
    with p.flat():
        p.circle(cx, cy, r, fill=col)
        p.poly([(cx - r * 0.92, cy - r * 0.38), (cx, cy - r * 2.0), (cx + r * 0.92, cy - r * 0.38)], col)
        p.circle(cx - r * 0.35, cy - r * 0.2, r * 0.2, fill=mix(col, WHITE, 0.5))

def globe(p, cx, cy, r, t):
    if r < 4: return
    p.circle(cx, cy, r, fill=(52, 120, 210))
    lc = (150, 200, 255)
    with p.flat():
        for k in range(3):
            ph = (t * 0.25 + k / 3) % 1.0
            ww = r * abs(math.cos(math.pi * ph))
            if ww > 3: p.ell([cx - ww, cy - r, cx + ww, cy + r], outline=lc, width=3)
        for yy in (-0.5, 0.0, 0.5):
            hw = r * math.sqrt(1 - yy * yy)
            p.line([(cx - hw, cy + yy * r), (cx + hw, cy + yy * r)], lc, 3)
        p.circle(cx, cy, r, outline=lc, width=4)

def bulb(p, cx, cy, r, t):
    if r < 4: return
    for j in range(8):
        a = j * math.pi / 4 + 0.2
        l0, l1 = r * 1.3, r * (1.55 + 0.12 * math.sin(t * 6 + j))
        p.line([(cx + l0 * math.cos(a), cy + l0 * math.sin(a)), (cx + l1 * math.cos(a), cy + l1 * math.sin(a))], YEL, 8)
    p.rr([cx - r * 0.45, cy + r * 0.7, cx + r * 0.45, cy + r * 1.35], r * 0.14, fill=EDGE)
    p.circle(cx, cy, r, fill=YEL)
    with p.flat():
        for k in range(3):
            y = cy + r * (0.9 + 0.15 * k)
            p.line([(cx - r * 0.42, y), (cx + r * 0.42, y)], MUTED, 3)

def doc(p, cx, cy, s, ks, t):
    """The safety standard, as a document with a stamp."""
    w, h = 440 * s, 560 * s
    x0, y0 = cx - w / 2, cy - h / 2
    p.rr([x0, y0, x0 + w, y0 + h], 26 * s, fill=WHITE, shadow=True)
    with p.flat():
        p.rr([x0 + 24 * s, y0 + 24 * s, x0 + w - 24 * s, y0 + 124 * s], 16 * s, fill=CAP)
        p.text((cx, y0 + 76 * s), "ISO 11540", f2("anton", int(70 * s) + 1), WHITE)
        p.text((cx, y0 + 166 * s), "PEN CAP SAFETY", f2("dm", int(32 * s) + 1), INK)
        for i in range(4):
            y = y0 + (214 + i * 50) * s
            p.rr([x0 + 40 * s, y, x0 + w - (40 + (i % 2) * 90) * s, y + 20 * s], 10 * s, fill=(205, 210, 218))
    lid_v(p, x0 + 96 * s, y0 + 420 * s, 50 * s, 104 * s, t, hole_hl=0.0)
    if ks > 0:
        sc = lerp(2.2, 1.0, eo(clamp(ks)))
        r = 78 * s * sc
        sx, sy = x0 + w - 116 * s, y0 + h - 112 * s
        p.circle(sx, sy, r, outline=RED, width=9 * s * sc)
        p.circle(sx, sy, r * 0.78, outline=RED, width=3 * s * sc)
        p.text((sx, sy + 2), "SAFETY", f2("anton", int(34 * s * sc) + 1), RED)

def gauge(p, cx, cy, r, v, k, label):
    if k <= 0: return
    r *= eback(clamp(k))
    p.circle(cx, cy, r + 10, fill=EDGE)
    with p.flat():
        p.circle(cx, cy, r, fill=DIAL)
        for j in range(9):
            a = math.radians(150 + j * 30)
            r0 = r - (26 if j % 2 == 0 else 16)
            p.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + (r - 6) * math.cos(a), cy + (r - 6) * math.sin(a))], MUTED, 4)
        a = math.radians(150 + 240 * v)
        p.line([(cx, cy), (cx + (r - 24) * math.cos(a), cy + (r - 24) * math.sin(a))], YEL, 9)
        p.circle(cx, cy, 14, fill=YEL)
    pill(p, cx, cy + r + 52, label, k, bg=WHITE, size=30)

def stopwatch(p, cx, cy, r, u, k):
    if k <= 0: return
    r *= eback(clamp(k))
    p.rr([cx - 12, cy - r - 24, cx + 12, cy - r + 4], 6, fill=EDGE)
    p.circle(cx, cy, r + 8, fill=EDGE)
    with p.flat():
        p.circle(cx, cy, r, fill=DIAL)
        ang = -90 + 360 * clamp(u)
        if u > 0.01:
            pts = [(cx, cy)] + [(cx + (r - 4) * math.cos(math.radians(a_)), cy + (r - 4) * math.sin(math.radians(a_)))
                                for a_ in np.linspace(-90, ang, 40)]
            p.poly(pts, mix(DIAL, YEL, 0.35))
        rad = math.radians(ang)
        p.line([(cx, cy), (cx + (r - 10) * math.cos(rad), cy + (r - 10) * math.sin(rad))], YEL, 6)
        p.circle(cx, cy, 8, fill=YEL)

def balloon(p, cx, cy, r, k, col, t, i):
    if k <= 0: return
    s = eback(clamp(k))
    rx, ry = r * 0.84 * s, r * s
    sway = 5 * math.sin(t * 2 + i)
    cx += sway
    p.line([(cx, cy + ry), (cx - sway * 2, cy + ry + 70)], EDGE, 3)
    p.poly([(cx, cy + ry - 4), (cx - 9 * s, cy + ry + 12 * s), (cx + 9 * s, cy + ry + 12 * s)], col)
    p.ell([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
    with p.flat():
        p.ell([cx - rx * 0.55, cy - ry * 0.7, cx - rx * 0.15, cy - ry * 0.25], fill=mix(col, WHITE, 0.45))
    if s > 0.6:
        p.text((cx, cy + 4), "1 L", f2("anton", int(30 * s)), INK)

def fan(p, cx, cy, r, t):
    p.circle(cx, cy, r, fill=DARK)
    with p.flat():
        for j in range(3):
            a = t * 9 + j * 2 * math.pi / 3
            p.poly([(cx, cy), (cx + r * 0.85 * math.cos(a - 0.38), cy + r * 0.85 * math.sin(a - 0.38)),
                    (cx + r * 0.85 * math.cos(a + 0.38), cy + r * 0.85 * math.sin(a + 0.38))], EDGE)
        p.circle(cx, cy, r * 0.18, fill=MUTED)

def lens(p, cx, cy, r, k):
    if k <= 0: return
    r *= eback(clamp(k))
    p.line([(cx + r * 0.72, cy + r * 0.72), (cx + r * 1.45, cy + r * 1.45)], EDGE, 22 * clamp(k))
    p.circle(cx, cy, r, outline=EDGE, width=12)
    p.circle(cx, cy, r - 6, outline=WHITE, width=3)

def air_path(p, path, t, k, n=10, speed=0.7, r=11):
    if k <= 0: return
    flow_dots(p, path, t, speed=speed, n=n, r=r * k, fill=AIR)

def comment_bubble(p, cx, cy, k, t):
    if k <= 0: return
    sc = eback(clamp(k))
    w, h = 300 * sc, 170 * sc
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40 * sc, fill=WHITE, shadow=True)
    p.poly([(cx - w * 0.25, cy + h / 2 - 4), (cx - w * 0.38, cy + h / 2 + 50 * sc), (cx - w * 0.05, cy + h / 2 - 4)], WHITE)
    for i in range(3):
        jy = -12 * max(0.0, math.sin(t * 7 - i * 0.9)) * sc
        p.circle(cx + (i - 1) * 64 * sc, cy + jy, 18 * sc, fill=INK)

# ---------------- scene 1: it's a breathing hole ----------------
@V.scene(0, 1)
def breathe(p, t, L):
    a0, e0 = L(0); a1, e1 = L(1)
    g = lambda x: at(L, 0, x)
    f = lambda x: at(L, 1, x)
    km = eio(prog(t, f(0.2), f(0.44)))           # the lid moves into the airway
    kin = 0.86 + 0.14 * eback(prog(t, 0.0, 0.3))
    cx = lerp(540, 400, km)
    w = lerp(190, 150, km) * kin
    h = lerp(560, 440, km) * kin
    top = lerp(470, 580, km) + 8 * math.sin(t * 2.2) * (1 - km)
    xray = prog(t, f(0.46), f(0.53))
    # the airway: two walls slide in
    kt = eo(prog(t, f(0.22), f(0.44)))
    inner = w / 2 + 3
    # air flowing up through the lid
    if xray > 0.5:
        air_path(p, [(cx, 1150), (cx, 436)], t, prog(t, f(0.5), f(0.56)), n=14, speed=0.9, r=12)
    lid_v(p, cx, top, w, h, t, xray=xray, clip=True, hole_hl=bump(t, 0.3, 0.6, f(0.2), f(0.3)))
    if kt > 0:
        off = 520 * (1 - kt)
        p.rr([cx - inner - 40 - off, 430, cx - inner - off, 1150], 18, fill=WALL)
        p.rr([cx + inner + off, 430, cx + inner + 40 + off, 1150], 18, fill=WALL)
    if xray > 0.5:   # dots drawn again over the lid's cavity so they show inside it
        air_path(p, [(cx, top + h), (cx, top - 4)], t, prog(t, f(0.5), f(0.56)), n=6, speed=1.6, r=10)
    # hook: puffs out of the hole
    kp = 1 - prog(t, f(0.2), f(0.3))
    if kp > 0 and t > 0.3:
        for j in range(4):
            u = (t * 0.9 + j / 4) % 1.0
            p.circle(cx + 14 * math.sin(u * 6 + j), top - 12 - 70 * u, 10 * (1 - u) * kp, fill=AIR)
    # "isn't for the ink"
    kd = eback(prog(t, g(0.5), g(0.65))) * (1 - prog(t, f(0.15), f(0.25)))
    if kd > 0:
        drop(p, 830, 760, 58 * kd, INKC)
        cross(p, 830, 720, 80 * kd, prog(t, g(0.82), g(0.95)), shake_t=t - g(0.82))
        pill(p, 830, 900, "INK?", kd, bg=WHITE, size=40)
    # labels on the right
    kw = prog(t, f(0.36), f(0.42))
    if kw > 0:
        pill(p, 790, 1010, "AIRWAY", kw, bg=WALL, fg=INK, size=38)
        p.arrow((660, 1010), (lerp(660, cx + inner + 46, eo(kw)), 1010), WALL, width=8, head=24)
    tick(p, 790, 560, 44, prog(t, f(0.56), f(0.62)))
    pill(p, 785, 670, "AIR STILL GETS THROUGH", prog(t, f(0.55), f(0.6)), bg=WHITE, size=28)
    pill(p, 785, 770, "NOT FULLY BLOCKED", prog(t, f(0.76), f(0.82)), bg=GREEN, size=30)
    pill(p, 540, TOP, "WHAT'S THIS HOLE FOR?", bump(t, -1.0, 0.0, a1 - 0.15, a1 + 0.05), bg=WHITE, size=42)
    pill(p, 540, TOP, "IT'S A BREATHING HOLE", bump(t, a1 - 0.05, a1 + 0.25, f(0.58) - 0.2, f(0.58)), bg=YEL, size=44)
    follow_badge(p, t, f(0.58), e1 + 0.05)

# ---------------- scene 2: an international safety standard; children up to 14 ----------------
@V.scene(2, 3)
def standard(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    f = lambda x: at(L, 2, x)
    g = lambda x: at(L, 3, x)
    kb = eback(prog(t, a2 - 0.2, a2 + 0.25)) * (1 - prog(t, f(0.3), f(0.38)))
    bulb(p, 540, 680, 110 * kb, t)
    kd = eo(prog(t, f(0.32), f(0.46)))
    ks = eio(prog(t, a3 - 0.25, a3 + 0.35))
    if kd > 0:
        doc(p, lerp(600, 250, ks), lerp(780 + 760 * (1 - kd), 600, ks), lerp(1.0, 0.55, ks), prog(t, f(0.8), f(0.88)), t)
    kg = eback(prog(t, f(0.5), f(0.6))) * (1 - prog(t, a3 - 0.25, a3 + 0.05))
    globe(p, 200, 560, 88 * kg, t)
    pill(p, 200, 700, "INTERNATIONAL", kg, bg=WHITE, size=28)
    # children up to 14: a row of everyday pens
    for i in range(6):
        k = eo(prog(t, g(0.05) + i * 0.08, g(0.05) + i * 0.08 + 0.4))
        if k <= 0: continue
        x = 165 + i * 150
        top = 810 + 420 * (1 - k)
        with p.flat():
            p.rr([x - 22, top + 92, x + 22, top + 300], 10, fill=(222, 230, 240))
            p.poly([(x - 22, top + 296), (x, top + 336), (x + 22, top + 296)], (222, 230, 240))
            p.line([(x, top + 110), (x, top + 300)], CAP_COLS[i], 6)
        lid_v(p, x, top, 58, 118, t + i * 0.17, col=CAP_COLS[i], clip=True, hole_hl=prog(t, g(0.5), g(0.6)))
    big_number(p, t, g(0.42), 14, cx=690, cy=560, size=150, start=0, dur=0.9, fill=YEL, fmt="UP TO {}")
    pill(p, 690, 690, "YEARS OLD", prog(t, g(0.6), g(0.68)), bg=WHITE, size=36)
    pill(p, 540, TOP, "JUST A CLEVER IDEA?", bump(t, a2 - 0.25, a2 + 0.05, f(0.3), f(0.34)), bg=WHITE, size=42)
    pill(p, 540, TOP, "AN INTERNATIONAL SAFETY STANDARD", bump(t, f(0.34), f(0.4), a3 - 0.15, a3 + 0.05), bg=YEL, size=34)
    pill(p, 540, TOP, "FOR PENS CHILDREN USE", prog(t, a3 + 0.05, a3 + 0.3), bg=WHITE, size=40)

# ---------------- scene 3: two ways to pass ----------------
@V.scene(4)
def two_ways(p, t, L):
    a, e = L(4)
    f = lambda x: at(L, 4, x)
    k0 = eo(prog(t, a - 0.3, a + 0.2))
    # option 1: too big to go through the test ring
    kl = prog(t, f(0.32), f(0.38))
    if kl > 0:
        rx = 290
        h1, w1 = 400, 210
        kd = ebounce(prog(t, f(0.38), f(0.56)))
        top = lerp(320 - h1 - 300, 930 - h1, kd)
        p.ell([rx - 70, 960 - 22, rx + 70, 960 + 22], outline=YEL, width=12 * kl)
        lid_v(p, rx, top, w1, h1, t, col=(226, 70, 76))
        p.arc([rx - 70, 960 - 22, rx + 70, 960 + 22], 0, 180, YEL, 12 * kl)
        pill(p, rx, 1046, "TEST RING", kl, bg=YEL, fg=INK, size=28)
        pill(p, rx - 20, 450, "TOO BIG", prog(t, f(0.5), f(0.56)), bg=WHITE, size=40)
        tick(p, rx + 128, 450, 30, prog(t, f(0.56), f(0.62)))
    # OR
    ko = eback(prog(t, f(0.66), f(0.74)))
    if ko > 0:
        p.circle(540, 760, 46 * ko, fill=WHITE)
        p.text((540, 762), "OR", f2("anton", int(40 * ko) + 1), INK)
    # option 2: lets air through
    kr = prog(t, f(0.74), f(0.8))
    if kr > 0:
        cx = 790
        fan(p, cx, 1060, 44 * eback(kr), t)
        air_path(p, [(cx, 1010), (cx, 520)], t, prog(t, f(0.8), f(0.86)), n=12, speed=1.0, r=11)
        lid_v(p, cx, 600 + 500 * (1 - eo(kr)), 120, 300, t, xray=1.0, clip=True)
        air_path(p, [(cx, 900), (cx, 598)], t, prog(t, f(0.8), f(0.86)), n=5, speed=1.8, r=10)
        pill(p, cx - 10, 450, "LETS AIR THROUGH", prog(t, f(0.8), f(0.86)), bg=WHITE, size=32)
        tick(p, cx + 190, 450, 30, prog(t, f(0.88), f(0.94)))
    # opening beat: a lid and the number 2
    k2 = bump(t, a - 0.3, a + 0.1, f(0.3), f(0.34))
    if k2 > 0:
        lid_v(p, 540, 560 + 40 * math.sin(t * 2), 160 * eback(k2), 440 * eback(k2), t, hole_hl=1.0)
    pill(p, 540, TOP, "TWO WAYS TO PASS", prog(t, a - 0.25, a + 0.05), bg=YEL, size=44)

# ---------------- scene 4: at least 8 litres of air a minute ----------------
BCOLS = [(255, 140, 66), (90, 170, 255), (61, 220, 151), (255, 210, 63), (255, 90, 95), (190, 140, 255), (90, 170, 255), (61, 220, 151)]

@V.scene(5)
def test(p, t, L):
    a, e = L(5)
    f = lambda x: at(L, 5, x)
    k0 = eo(prog(t, a - 0.3, a + 0.2))
    dl = -520 * (1 - k0)
    # the test rig: a pump pushes air up through the lid
    p.rr([120 + dl, 990, 380 + dl, 1130], 24, fill=SLATE_L)
    fan(p, 196 + dl, 1060, 46, t)
    p.text((308 + dl, 1062), "AIR", f2("anton", 46), WHITE)
    p.rr([226 + dl, 880, 274 + dl, 996], 10, fill=EDGE)
    ka = prog(t, a, a + 0.4)
    path = [(250 + dl, 1000), (250 + dl, 560), (262 + dl, 470), (330 + dl, 430), (470 + dl, 460)]
    air_path(p, path, t, ka, n=14, speed=0.8, r=11)
    lid_v(p, 250 + dl, 580, 120, 300, t, xray=1.0, clip=False, hole_hl=0.0)
    air_path(p, [(250 + dl, 880), (250 + dl, 578)], t, ka, n=5, speed=1.8, r=10)
    # one litre balloons fill, one after another
    t0 = f(0.22)
    for i in range(8):
        x = 560 + (i % 4) * 120
        y = 610 if i < 4 else 850
        balloon(p, x, y, 54, prog(t, t0 + i * 0.36, t0 + i * 0.36 + 0.3), BCOLS[i], t, i)
    stopwatch(p, 700, 1066, 52, prog(t, f(0.2), e + 0.3), prog(t, f(0.15), f(0.25)))
    pill(p, 850, 1066, "1 MIN", prog(t, f(0.2), f(0.3)), bg=WHITE, size=34)
    pill(p, 540, TOP, "THE TEST", bump(t, a - 0.25, a + 0.05, f(0.18), f(0.22)), bg=WHITE, size=44)
    pill(p, 540, TOP, "AT LEAST 8 LITRES A MINUTE", prog(t, f(0.22), f(0.28)), bg=YEL, size=38)

# ---------------- scene 5: the Bic Cristal's lid; the hole came later ----------------
@V.scene(6, 7)
def cristal(p, t, L):
    a6, e6 = L(6); a7, e7 = L(7)
    f = lambda x: at(L, 6, x)
    g = lambda x: at(L, 7, x)
    off = -1000 * (1 - eo(prog(t, a6 - 0.3, a6 + 0.35)))
    hole_k = 1 - prog(t, a7 - 0.1, a7 + 0.15) + prog(t, g(0.84), g(0.9))
    pen_h(p, 90 + off, 860 + off, 600, 80, t, hole_k=clamp(hole_k), cap_hl=bump(t, f(0.55), f(0.62), a7 - 0.3, a7) + prog(t, g(0.88), g(0.92)))
    # magnifier on the tip of the lid
    km = bump(t, f(0.5), f(0.58), a7 - 0.3, a7)
    if km > 0:
        mx, my, mr = 760, 900, 140 * eback(km)
        dashed(p, 890, 610, mx + 30, my - mr - 4, YEL, 4)
        p.circle(mx, my, mr + 12, fill=EDGE)
        with p.flat():
            p.circle(mx, my, mr, fill=DIAL)
        cap_end(p, mx, my, mr * 0.72)
        for j in range(3):
            u = (t * 0.8 + j / 3) % 1.0
            p.circle(mx, my, lerp(mr * 0.2, mr * 0.66, u), outline=mix(DIAL, AIR, 1 - u), width=5)
        pill(p, 330, 900, "HOLE AT THE TIP", km, bg=YEL, size=36)
    # timeline: 1950, then the hole decades later
    kt = prog(t, a7 - 0.1, a7 + 0.25)
    if kt > 0:
        x1 = lerp(230, 930, eo(kt))
        p.line([(230, 1000), (x1, 1000)], MUTED, 6)
        p.circle(230, 1000, 14 * eback(kt), fill=WHITE)
        big_number(p, t, a7 - 0.05, 1950, cx=230, cy=905, size=96, start=1900, dur=0.8, fill=WHITE)
        cap_end(p, 230, 1084, 40 * eback(kt), hole_k=0.0)
        km2 = eio(prog(t, g(0.42), g(0.84)))
        if km2 > 0:
            p.circle(lerp(230, 830, km2), 1000, 16, fill=YEL)
        kl = prog(t, g(0.82), g(0.9))
        pill(p, 790, 905, "DECADES LATER", kl, bg=YEL, size=36)
        cap_end(p, 830, 1084, 40 * eback(kl), hole_k=1.0)
        if kl > 0:
            for j in range(3):
                sparkle(p, 830 + 64 * math.cos(t * 2 + j * 2.1), 1084 + 50 * math.sin(t * 2 + j * 2.1), 14 * kl, fill=YEL)
    pill(p, 540, TOP, "THE CLASSIC BIC CRISTAL", bump(t, a6 - 0.25, a6 + 0.05, a7 - 0.2, a7), bg=WHITE, size=40)
    pill(p, 540, TOP, "THE HOLE CAME LATER", prog(t, g(0.4), g(0.46)), bg=YEL, size=42)

# ---------------- scene 6: the second hole keeps the pressure even ----------------
@V.scene(8, 9)
def second(p, t, L):
    a8, e8 = L(8); a9, e9 = L(9)
    f = lambda x: at(L, 8, x)
    g = lambda x: at(L, 9, x)
    x0, x1, h = 90, 900, 108
    cy = lerp(720, 580, eio(prog(t, a9 - 0.25, a9 + 0.3)))
    cap_off = eio(prog(t, a8 - 0.2, a8 + 0.5))
    found = prog(t, f(0.6), f(0.66))
    xr = prog(t, a9 - 0.1, a9 + 0.3)
    hx, hy = x0 + (x1 - 120 - x0) * 0.45, cy - h * 0.3
    # air comes in through the side hole and reaches the back of the ink tube
    if xr > 0:
        air_path(p, [(hx, cy - 150), (hx, hy), (x0 + 70, hy), (x0 + 70, cy)], t, xr, n=9, speed=0.8, r=9)
    pen_h(p, x0, x1, cy, h, t, cap_off=cap_off, side_hl=found * (1 - xr), ink_back=0.18 * prog(t, g(0.6), e9 + 0.3), flow=prog(t, g(0.62), g(0.7)))
    if xr > 0:
        air_path(p, [(hx, hy), (x0 + 70, hy), (x0 + 70, cy)], t, xr, n=5, speed=1.4, r=8)
    # the magnifier sweeps along the barrel and finds it
    kl = bump(t, f(0.18), f(0.26), a9 - 0.3, a9)
    if kl > 0:
        lx = lerp(200, hx, eio(prog(t, f(0.26), f(0.6))))
        if found > 0:
            p.circle(lx, hy, 30 * eback(found), fill=INK)
        lens(p, lx, hy, 92, kl)
        pill(p, 250, 900, "HOLE NO. 2", found, bg=YEL, size=40)
    # pressure inside = outside
    v = 0.55 + 0.06 * math.sin(t * 2.4)
    kg = prog(t, a9 - 0.1, a9 + 0.25)
    gauge(p, 290, 860, 100, v, kg, "INSIDE")
    gauge(p, 790, 860, 100, v, kg, "OUTSIDE")
    ke = eback(prog(t, g(0.4), g(0.48)))
    if ke > 0:
        p.text((540, 860), "=", f2("anton", int(120 * ke) + 1), YEL)
    pill(p, 540, 1100, "SAME PRESSURE", prog(t, g(0.46), g(0.54)), bg=GREEN, size=36)
    if kg > 0:
        ka = prog(t, g(0.64), g(0.72))
        if ka > 0:
            p.arrow((560, cy + 90), (lerp(560, 850, eo(ka)), cy + 90), YEL, width=10, head=28)
    pill(p, 540, TOP, "A SECOND HOLE", bump(t, a8 - 0.25, a8 + 0.05, f(0.55), f(0.6)), bg=WHITE, size=44)
    pill(p, 540, TOP, "TINY, IN THE SIDE OF THE PEN", bump(t, f(0.6), f(0.65), a9 - 0.15, a9 + 0.05), bg=YEL, size=38)
    pill(p, 540, TOP, "AIR IN, SO INK FLOWS OUT", prog(t, a9 + 0.05, a9 + 0.35), bg=WHITE, size=38)

# ---------------- scene 7: two holes; comment ask; follow ----------------
@V.scene(10, 12)
def outro(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11); a12, e12 = L(12)
    f = lambda x: at(L, 10, x)
    n = lambda x: at(L, 11, x)
    kout = eio(prog(t, a11 - 0.3, a11 + 0.2))
    dl, dr = -760 * kout, 760 * kout
    # left card: helps it write
    kL = eo(prog(t, a10 - 0.3, a10 + 0.2))
    if kout < 1:
        X = dl - 520 * (1 - kL)
        p.rr([80 + X, 470, 510 + X, 1010], 36, fill=SLATE)
        with p.flat():
            p.rr([130 + X, 600, 470 + X, 680], 14, fill=BARREL, outline=BARREL_E, width=3)
            p.rr([150 + X, 630, 460 + X, 650], 10, fill=INKC)
            p.circle(300 + X, 616, 7, fill=INK)
            kw = prog(t, a10 + 0.2, f(0.45))
            if kw > 0:
                pts = [(140 + X + 320 * u, 790 + 26 * math.sin(u * 22)) for u in np.linspace(0, kw, 60)]
                p.line(pts, INKC, 7)
        hl_ring(p, 300 + X, 616, 12, 40, prog(t, a10, a10 + 0.3), t)
        pill(p, 295 + X, 920, "HELPS IT WRITE", prog(t, a10 + 0.1, a10 + 0.4), bg=WHITE, size=30)
        tick(p, 440 + X, 520, 28, prog(t, f(0.4), f(0.46)))
        # right card: just in case
        kR = eo(prog(t, f(0.45), f(0.55)))
        X = dr + 520 * (1 - kR)
        p.rr([570 + X, 470, 1000 + X, 1010], 36, fill=SLATE)
        air_path(p, [(785 + X, 880), (785 + X, 520)], t, prog(t, f(0.55), f(0.62)), n=8, speed=1.0, r=9)
        lid_v(p, 785 + X, 590, 100, 250, t, xray=1.0, clip=True)
        air_path(p, [(785 + X, 840), (785 + X, 588)], t, prog(t, f(0.55), f(0.62)), n=4, speed=1.8, r=8)
        pill(p, 785 + X, 920, "JUST IN CASE", prog(t, f(0.58), f(0.66)), bg=YEL, size=30)
    # the comment ask
    kc = eo(prog(t, a11 - 0.2, a11 + 0.3))
    if kc > 0:
        bob = 26 * abs(math.sin(t * 2.6))
        lid_v(p, 290 - 520 * (1 - kc), 560 - bob, 160, 470, t, hole_hl=prog(t, n(0.35), n(0.45)))
        for j, (qx, qy) in enumerate(((120, 560), (470, 700), (150, 1080))):
            kq = eback(prog(t, a11 + 0.2 + j * 0.2, a11 + 0.6 + j * 0.2))
            if kq > 0:
                p.text((qx, qy + 12 * math.sin(t * 3 + j)), "?", f2("anton", int(100 * kq) + 1), YEL)
        comment_bubble(p, 760, 640, prog(t, n(0.6), n(0.72)), t)
        pill(p, 760, 840, "TELL ME BELOW", prog(t, n(0.64), n(0.76)), bg=YEL, size=38)
    pill(p, 540, TOP, "ONE HOLE FOR WRITING", bump(t, a10 - 0.25, a10 + 0.05, f(0.45), f(0.5)), bg=WHITE, size=40)
    pill(p, 540, TOP, "ONE JUST IN CASE", bump(t, f(0.5), f(0.55), a11 - 0.3, a11 - 0.1), bg=YEL, size=42)
    pill(p, 540, TOP, "DOES YOUR LID HAVE A HOLE?", bump(t, a11 - 0.1, a11 + 0.15, a12 - 0.15, a12 + 0.05), bg=WHITE, size=38)
    fk = prog(t, a12 + 0.05, a12 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a12 + 0.05)

@V.sounds
def cues(L):
    f = lambda i, x: at(L, i, x)
    out = [(0.05, "pop"), (0.35, "pop"), (f(0, 0.5), "pop"), (f(0, 0.82), "thud"), (L(1)[0], "ding"), (f(1, 0.22), "whoosh"),
           (f(1, 0.38), "pop"), (f(1, 0.56), "ding"), (f(1, 0.58), "pop"), (f(1, 0.78), "pop")]
    out += [(f(2, 0.32), "whoosh"), (f(2, 0.5), "pop"), (f(2, 0.8), "thud"), (L(3)[0] + 0.1, "whoosh")]
    out += [(f(3, 0.05) + i * 0.08, "pop") for i in range(6)] + [(f(3, 0.42), "ding")]
    out += [(f(4, 0.4), "whoosh"), (f(4, 0.5), "thud"), (f(4, 0.56), "ding"), (f(4, 0.66), "pop"), (f(4, 0.76), "whoosh"), (f(4, 0.88), "ding")]
    t0 = f(5, 0.22)
    out += [(f(5, 0.22), "pop")] + [(t0 + i * 0.36, "pop") for i in range(8)]
    out += [(L(6)[0], "whoosh"), (f(6, 0.55), "pop"), (L(7)[0], "pop"), (f(7, 0.42), "whoosh"), (f(7, 0.86), "ding")]
    out += [(L(8)[0] + 0.1, "whoosh"), (f(8, 0.2), "pop"), (f(8, 0.62), "ding"), (f(9, 0.0), "pop"), (f(9, 0.42), "pop"),
            (f(9, 0.48), "ding"), (f(9, 0.64), "whoosh")]
    out += [(L(10)[0] + 0.1, "pop"), (f(10, 0.42), "ding"), (f(10, 0.5), "whoosh"), (f(10, 0.6), "pop"),
            (L(11)[0] + 0.2, "pop"), (f(11, 0.6), "pop"), (f(11, 0.64), "pop"), (L(12)[0] + 0.1, "pop")]
    return out

if __name__ == "__main__":
    V.main()
