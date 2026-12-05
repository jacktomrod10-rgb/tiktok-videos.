"""Episode 19 (long): How a smoke alarm "smells" smoke. Posts 19:00 on 5 Dec 2026.
    python3 -I videos/2026-12-05-smoke-alarm/make.py tts | stills ... | render videos/2026-12-05-smoke-alarm.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "smoke-alarm", episode=19, title="How does a smoke alarm *smell* smoke?",
    lines=[
        "Many smoke alarms are a tiny bit radioactive. On purpose.",
        "Inside, there's a tiny amount of americium, a metal that's made in nuclear reactors.",
        "That's how it smells smoke. The americium gives off tiny particles that turn the air in a little chamber into charged ions.",
        "Two charged plates pull those ions across, so a small, steady current flows through the air.",
        "When smoke drifts in, it gets in the way. The current drops, and the alarm goes off.",
        "The amount is tiny, and it's no health risk, as long as the alarm isn't damaged or tampered with.",
        "Other smoke alarms don't use radiation at all. Inside, a light shines into a dark chamber, angled away from a sensor.",
        "When smoke gets in, the particles scatter some of that light onto the sensor, and the alarm sounds.",
        "The radioactive kind tends to react faster to flaming fires. The light kind, to slow, smouldering ones.",
        "And the radioactive kind is more likely to go off when you burn the toast.",
        "Has burnt toast ever set off your smoke alarm? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Many smoke alarms are a tiny bit *radioactive*. On *purpose*.",
        "Inside, there's a tiny amount of *americium*, a metal that's made in *nuclear reactors*.",
        "That's how it *smells* smoke. The americium gives off tiny *particles* that turn the air in a little chamber into charged *ions*.",
        "Two charged *plates* pull those ions across, so a small, steady *current* flows through the air.",
        "When *smoke* drifts in, it gets in the way. The current *drops*, and the *alarm* goes off.",
        "The amount is *tiny*, and it's *no health risk*, as long as the alarm isn't *damaged* or tampered with.",
        "Other smoke alarms don't use radiation at all. Inside, a *light* shines into a *dark* chamber, *angled away* from a sensor.",
        "When smoke gets in, the particles *scatter* some of that light *onto the sensor*, and the alarm sounds.",
        "The radioactive kind tends to react faster to *flaming* fires. The light kind, to slow, *smouldering* ones.",
        "And the radioactive kind is *more likely* to go off when you burn the *toast*.",
        "Has *burnt toast* ever set off your smoke alarm? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)


# ---------------- palette ----------------
BODY = (238, 238, 232)
RIM = (196, 200, 208)
VENT = (150, 156, 168)
DIAL = (26, 38, 58)
CHAMB = (20, 28, 44)
OPTIC = (12, 15, 24)
AIRM = (120, 140, 168)
SMOKE = (150, 152, 162)
BEAM = (255, 232, 140)
TOAST_B = (70, 44, 26)
TOP = 372

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def ramp_int(t, a, b):
    """Integral of prog(x, a, b) from -inf to t (for things that slow down smoothly)."""
    if t <= a: return 0.0
    if t <= b: return (t - a) ** 2 / (2 * (b - a))
    return (b - a) / 2 + (t - b)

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

FOLLOW = (7.6, 12.3)
def follow_badge(p, t):
    """On-screen follow ask by the 10-second mark (drawn in scenes 1 and 2)."""
    t0, t1 = FOLLOW
    k = bump(t, t0, t0 + 0.3, t1 - 0.25, t1)
    pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", k, bg=WHITE, size=36)
    plus_button(p, 112, TOP, k, t, t0)

def free_top(t):
    """1 when the top bar is free of the follow badge."""
    return 1 - bump(t, FOLLOW[0] - 0.2, FOLLOW[0], FOLLOW[1] - 0.2, FOLLOW[1])

def glow(p, cx, cy, r, col, t, k=1.0, speed=1.0):
    if k <= 0: return
    with p.flat():
        for j in range(3):
            u = (t * speed + j / 3) % 1.0
            p.circle(cx, cy, lerp(r * 0.4, r, u) * k, outline=mix(col, DIAL, u), width=5 * (1 - u) + 1)

# ---------------- objects ----------------
def trefoil(p, cx, cy, r, k=1.0, rot=0.0):
    """The radiation warning sign: yellow disc, three black blades."""
    if k <= 0 or r < 4: return
    r *= eback(clamp(k))
    p.circle(cx, cy, r, fill=YEL)
    with p.flat():
        for j in range(3):
            a0 = math.radians(rot + 90 + j * 120 - 30)
            a1 = a0 + math.radians(60)
            angs = np.linspace(a0, a1, 12)
            pts = [(cx + r * 0.78 * math.cos(a), cy - r * 0.78 * math.sin(a)) for a in angs] + \
                  [(cx + r * 0.24 * math.cos(a), cy - r * 0.24 * math.sin(a)) for a in angs[::-1]]
            p.poly(pts, INK)
        p.circle(cx, cy, r * 0.15, fill=INK)

def sound_arcs(p, cx, cy, r, t, k, col=RED):
    if k <= 0: return
    with p.flat():
        for j in range(3):
            u = (t * 1.6 + j / 3) % 1.0
            rr = r * lerp(1.08, 1.55, u)
            w = (9 * (1 - u) + 2) * k
            p.arc([cx - rr, cy - rr, cx + rr, cy + rr], -32, 32, col, w)
            p.arc([cx - rr, cy - rr, cx + rr, cy + rr], 148, 212, col, w)

def alarm(p, cx, cy, r, t, xray=0.0, ring=0.0, crack=0.0, badge=None):
    """A ceiling smoke alarm seen from below. xray 0..1 opens a window onto the chamber in the middle."""
    if r < 6: return
    p.circle(cx, cy, r, fill=BODY)
    with p.flat():
        p.circle(cx, cy, r * 0.97, outline=RIM, width=max(2, r * 0.035))
        for j in range(28):
            a = j * 2 * math.pi / 28
            p.line([(cx + r * 0.74 * math.cos(a), cy + r * 0.74 * math.sin(a)),
                    (cx + r * 0.88 * math.cos(a), cy + r * 0.88 * math.sin(a))], VENT, max(2, r * 0.04))
        p.circle(cx, cy, r * 0.62, outline=RIM, width=max(2, r * 0.025))
        if xray > 0:
            p.circle(cx, cy, r * 0.58 * eo(clamp(xray)), fill=mix(BODY, DIAL, xray))
        else:
            p.circle(cx, cy, r * 0.3, fill=(228, 228, 222), outline=RIM, width=max(2, r * 0.02))
        on = ring > 0 and (t * 4) % 1.0 < 0.5
        led = RED if (on or (t % 1.6) < 0.18) else (120, 60, 64)
        p.circle(cx + r * 0.44, cy - r * 0.44, max(3, r * 0.05), fill=led)
        if crack > 0:
            k = clamp(crack)
            pts = [(cx - r * 0.2, cy - r * 0.95), (cx - r * 0.05, cy - r * 0.55), (cx - r * 0.25, cy - r * 0.2),
                   (cx + r * 0.05, cy + r * 0.15), (cx - r * 0.1, cy + r * 0.5), (cx + r * 0.12, cy + r * 0.92)]
            n = max(2, int(len(pts) * k + 0.999))
            p.line(pts[:n], INK, max(3, r * 0.04))
            p.line([pts[2], (cx - r * 0.6, cy - r * 0.05)], INK, max(2, r * 0.03))
            p.line([pts[3], (cx + r * 0.55, cy + r * 0.05)], INK, max(2, r * 0.03))
    if badge == "rad":
        trefoil(p, cx + r * 0.62, cy + r * 0.62, r * 0.3, 1.0, rot=t * 20)
    elif badge == "light":
        bulb(p, cx + r * 0.62, cy + r * 0.62, r * 0.22, t)
    if ring > 0:
        sound_arcs(p, cx, cy, r, t, ring)

def bulb(p, cx, cy, r, t, lit=1.0):
    if r < 4: return
    if lit > 0:
        for j in range(8):
            a = j * math.pi / 4 + 0.2
            l0, l1 = r * 1.3, r * (1.55 + 0.12 * math.sin(t * 6 + j))
            p.line([(cx + l0 * math.cos(a), cy + l0 * math.sin(a)), (cx + l1 * math.cos(a), cy + l1 * math.sin(a))], YEL, max(2, r * 0.12))
    p.rr([cx - r * 0.45, cy + r * 0.7, cx + r * 0.45, cy + r * 1.35], r * 0.14, fill=EDGE)
    p.circle(cx, cy, r, fill=YEL if lit > 0 else (160, 150, 110))
    with p.flat():
        for k in range(3):
            y = cy + r * (0.9 + 0.15 * k)
            p.line([(cx - r * 0.42, y), (cx + r * 0.42, y)], MUTED, max(2, r * 0.05))

def element_tile(p, cx, cy, k):
    if k <= 0: return
    s = eback(clamp(k))
    w, h = 170 * s, 170 * s
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 20 * s, fill=WHITE, shadow=True)
    p.text((cx, cy - 14 * s), "Am", f2("anton", int(92 * s) + 1), INK)
    p.text((cx, cy + 58 * s), "AMERICIUM", f2("dm", int(22 * s) + 1), (60, 70, 90))

def reactor(p, cx, base, s, t, k):
    """A generic power station: cooling tower with steam, and a domed reactor building."""
    if k <= 0: return
    s *= eback(clamp(k))
    if s < 0.05: return
    for j in range(5):
        u = (t * 0.35 + j / 5) % 1.0
        p.circle(cx + 20 * s * math.sin(u * 5 + j), base - 215 * s - 150 * s * u, (26 + 34 * u) * s * (1 - u * 0.6),
                 fill=mix(WHITE, (120, 140, 168), u))
    ys = np.linspace(0, 1, 14)
    wid = lambda v: s * (46 + 32 * ((v - 0.72) / 0.72) ** 2)
    left = [(cx - wid(v), base - 210 * s * v) for v in ys]
    right = [(cx + wid(v), base - 210 * s * v) for v in ys[::-1]]
    p.poly(left + right, (176, 188, 204))
    with p.flat():
        p.poly([(cx + wid(v) * 0.35, base - 210 * s * v) for v in ys] + [(cx + wid(v), base - 210 * s * v) for v in ys[::-1]], (150, 162, 180))
    bx = cx + 70 * s
    p.rr([bx, base - 95 * s, bx + 120 * s, base], 6 * s, fill=(150, 166, 188))
    p.ell([bx, base - 95 * s - 60 * s, bx + 120 * s, base - 95 * s + 60 * s], fill=(150, 166, 188))
    with p.flat():
        p.rect([bx - 4 * s, base - 95 * s, bx + 124 * s, base - 88 * s], fill=(120, 136, 160))
        p.line([(cx - 110 * s, base), (bx + 150 * s, base)], MUTED, 6 * s)

def puff(p, x, y, r, col=SMOKE, k=1.0):
    if k <= 0 or r < 2: return
    r *= k
    with p.flat():
        p.circle(x - r * 0.55, y + r * 0.15, r * 0.7, fill=col)
        p.circle(x + r * 0.5, y + r * 0.2, r * 0.75, fill=col)
        p.circle(x, y - r * 0.2, r * 0.85, fill=col)

def ion(p, x, y, sign, r=13, grey=0.0):
    col = mix(ORANGE if sign > 0 else BLUE, SMOKE, grey)
    with p.flat():
        p.circle(x, y, r, fill=col)
        p.line([(x - r * 0.5, y), (x + r * 0.5, y)], INK, max(2, r * 0.22))
        if sign > 0:
            p.line([(x, y - r * 0.5), (x, y + r * 0.5)], INK, max(2, r * 0.22))

def comment_bubble(p, cx, cy, k, t):
    if k <= 0: return
    sc = eback(clamp(k))
    w, h = 300 * sc, 170 * sc
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40 * sc, fill=WHITE, shadow=True)
    p.poly([(cx - w * 0.25, cy + h / 2 - 4), (cx - w * 0.38, cy + h / 2 + 50 * sc), (cx - w * 0.05, cy + h / 2 - 4)], WHITE)
    for i in range(3):
        jy = -12 * max(0.0, math.sin(t * 7 - i * 0.9)) * sc
        p.circle(cx + (i - 1) * 64 * sc, cy + jy, 18 * sc, fill=INK)

def flame(p, cx, base, h, t, k=1.0):
    if k <= 0: return
    h *= eback(clamp(k))
    for col, sc in ((RED, 1.0), (ORANGE, 0.72), (YEL, 0.45)):
        hh = h * sc * (1 + 0.08 * math.sin(t * 13 + sc * 5))
        ww = h * 0.36 * sc
        pts = []
        for a in np.linspace(0, math.pi, 14):
            pts.append((cx - ww * math.cos(a), base - ww * 0.9 * math.sin(a)))
        tipx = cx + h * 0.08 * math.sin(t * 9 + sc * 3)
        pts = [(cx + ww, base), (cx + ww * 0.8, base - hh * 0.45), (tipx, base - hh),
               (cx - ww * 0.8, base - hh * 0.45), (cx - ww, base)] + pts[::-1][1:-1]
        with p.flat():
            p.poly(pts, col)

def toast_slice(p, cx, cy, w, h, burnt=1.0):
    """A slice of bread: a crusty crown on top. burnt 0..1 darkens it and adds char."""
    crust = mix((196, 130, 64), (58, 36, 22), burnt)
    crumb = mix((240, 206, 140), (92, 58, 32), burnt)
    def shape(sc, col):
        ww, hh = w * sc, h * sc
        top = cy - hh / 2
        p.rr([cx - ww / 2, top + hh * 0.22, cx + ww / 2, cy + hh / 2], ww * 0.12, fill=col)
        p.circle(cx - ww * 0.24, top + ww * 0.27, ww * 0.29, fill=col)
        p.circle(cx + ww * 0.24, top + ww * 0.27, ww * 0.29, fill=col)
        p.rr([cx - ww * 0.3, top, cx + ww * 0.3, top + hh * 0.45], ww * 0.2, fill=col)
    with p.flat():
        shape(1.0, crust)
        shape(0.8, crumb)
        if burnt > 0.5:
            ch = (34, 22, 16)
            p.poly([(cx - w * 0.22, cy - h * 0.05), (cx - w * 0.02, cy - h * 0.14), (cx + w * 0.05, cy + h * 0.02),
                    (cx - w * 0.12, cy + h * 0.1)], ch)
            p.poly([(cx + w * 0.06, cy + h * 0.16), (cx + w * 0.24, cy + h * 0.1), (cx + w * 0.22, cy + h * 0.28),
                    (cx + w * 0.04, cy + h * 0.3)], ch)

def toaster(p, cx, cy, t, pop=0.0, burnt=1.0):
    """Toaster from the side; two slices pop up. Returns the top of the toast."""
    ty = cy - 30 - 120 * ebounce_soft(pop)
    for dx in (-70, 70):
        toast_slice(p, cx + dx, ty, 124, 150, burnt)
    p.rr([cx - 190, cy, cx + 190, cy + 160], 50, fill=(200, 208, 220))
    with p.flat():
        p.rr([cx - 170, cy + 6, cx + 170, cy + 22], 8, fill=(160, 170, 186))
        p.rr([cx + 190, cy + 50, cx + 222, cy + 76], 8, fill=INK)
        p.rr([cx - 120, cy + 112, cx + 120, cy + 128], 8, fill=(170, 180, 196))
    return ty - 75

def ebounce_soft(x):
    x = clamp(x)
    return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2


# ---------------- scene 1: radioactive, on purpose; americium from reactors ----------------
@V.scene(0, 1)
def hook(p, t, L):
    a0, e0 = L(0); a1, e1 = L(1)
    kin = eback(prog(t, 0.0, 0.35))
    kx = eio(prog(t, a1 + 0.2, a1 + 1.0))           # move aside and open up
    cx, cy = lerp(540, 690, kx), lerp(700, 640, kx) + 6 * math.sin(t * 2.2)
    r = lerp(250, 205, kx) * (0.85 + 0.15 * kin)
    xray = prog(t, a1 + 0.5, a1 + 1.1)
    alarm(p, cx, cy, r, t, xray=xray)
    # inside: the americium, glowing
    if xray > 0.3:
        glow(p, cx, cy, r * 0.5, YEL, t, k=prog(t, a1 + 0.8, a1 + 1.2))
        with p.flat():
            p.circle(cx, cy, 20 * eback(prog(t, a1 + 0.8, a1 + 1.1)), fill=(214, 220, 200))
            p.circle(cx, cy, 11 * eback(prog(t, a1 + 0.8, a1 + 1.1)), fill=YEL)
    # the radiation sign, stuck on from the first frame
    kt = prog(t, 0.15, 0.45) * (1 - prog(t, a1 + 0.2, a1 + 0.6))
    if kt > 0:
        tx, ty = cx + r * 0.62, cy - r * 0.6
        glow(p, tx, ty, 150, YEL, t, k=kt)
        trefoil(p, tx, ty, 92, kt, rot=t * 25)
    pill(p, 540, 1035, "RADIOACTIVE", bump(t, a0 + 2.0, a0 + 2.3, a0 + 3.4, a0 + 3.6), bg=YEL, size=56)
    kp = bump(t, a0 + 3.55, a0 + 3.8, a1 + 0.2, a1 + 0.45)
    pill(p, 520, 1035, "ON PURPOSE", kp, bg=GREEN, size=56)
    tick(p, 780, 1035, 40, kp)
    # americium tile, then the reactor it's made in
    element_tile(p, 690, 965, bump(t, a1 + 1.7, a1 + 2.1, 99, 100))
    kr = prog(t, a1 + 3.1, a1 + 3.5)
    reactor(p, 200, 900, 1.0, t, kr)
    pill(p, 235, 990, "NUCLEAR REACTOR", prog(t, a1 + 3.6, a1 + 3.9), bg=WHITE, size=30)
    ka = prog(t, a1 + 3.9, a1 + 4.5)
    if ka > 0:
        x1, y1 = lerp(390, cx - 40, eo(ka)), lerp(760, cy + 20, eo(ka))
        dashed(p, 390, 760, x1, y1, YEL, 5)
        if ka >= 1:
            for j in range(3):
                u = (t * 0.6 + j / 3) % 1.0
                p.circle(lerp(390, cx - 40, u), lerp(760, cy + 20, u), 9, fill=YEL)
    k0 = free_top(t)
    pill(p, 540, TOP, "A TINY BIT RADIOACTIVE", bump(t, -1, 0, a1 + 1.4, a1 + 1.6) * k0, bg=YEL, size=44)
    pill(p, 540, TOP, "A TINY AMOUNT OF AMERICIUM", prog(t, a1 + 1.6, a1 + 1.85) * k0, bg=WHITE, size=40)
    follow_badge(p, t)

# ---------------- scene 2: the ionisation chamber ----------------
RNG = np.random.default_rng(5)
MOL = [(float(x), float(y)) for x, y in zip(RNG.uniform(270, 810, 22), RNG.uniform(540, 880, 22))]
CH = (170, 470, 910, 990)

@V.scene(2, 4)
def ionisation(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3); a4, e4 = L(4)
    k0 = eo(prog(t, a2 - 0.3, a2 + 0.3))
    oy = 700 * (1 - k0)
    x0, y0, x1, y1 = CH
    smoke = prog(t, a4 + 0.3, a4 + 2.4)
    ring = prog(t, a4 + 3.85, a4 + 4.0)
    flash = ring > 0 and (t * 4) % 1.0 < 0.5
    p.rr([x0, y0 + oy, x1, y1 + oy], 34, fill=CHAMB, outline=RED if flash else (70, 86, 112), width=10 if flash else 5)
    # the americium source at the bottom
    sx, sy = 540, 952 + oy
    glow(p, sx, sy, 70, YEL, t, k=k0)
    with p.flat():
        p.rr([sx - 46, sy - 10, sx + 46, sy + 18], 8, fill=(214, 220, 200))
        p.circle(sx, sy - 4, 12, fill=YEL)
    # alpha particles shooting up from it
    ta = a2 + 2.1
    if t > ta:
        with p.flat():
            for kk in range(9):
                ph = t / 0.75 + kk / 9
                cyc = math.floor(ph)
                u = ph - cyc
                th = math.radians(-90 + 62 * math.sin(kk * 2.3 + cyc * 1.7))
                ln = 330 + 60 * math.sin(kk + cyc)
                px, py = sx + u * ln * math.cos(th), sy - 18 + u * ln * math.sin(th)
                rr_ = 8 * (1 - u * 0.6) * prog(t, ta, ta + 0.3)
                p.line([(px, py), (px - 26 * math.cos(th), py - 26 * math.sin(th))], mix(YEL, CHAMB, 0.55), 5)
                p.circle(px, py, rr_, fill=YEL)
    # air molecules -> ions
    td = a3 + 1.0
    D = 105 * (max(0.0, t - td) - 0.88 * ramp_int(t, a4 + 0.3, a4 + 2.4))
    for j, (mx, my) in enumerate(MOL):
        jx = 6 * math.sin(t * 3.1 + j * 1.7)
        jy = 6 * math.cos(t * 2.7 + j * 1.3)
        ti = a2 + 4.6 + j * 0.11
        ki = prog(t, ti, ti + 0.25)
        if ki <= 0:
            with p.flat():
                p.circle(mx + jx, my + jy + oy, 14, fill=AIRM)
            continue
        sep = 15 * eo(ki)
        xp = 255 + ((mx + sep - 255) + D) % 580
        xm = 835 - ((835 - (mx - sep)) + D) % 580
        fp = min(1.0, (840 - xp) / 30, (xp - 250) / 30)
        fm = min(1.0, (830 - xm) / 30, (xm - 245) / 30)
        g = smoke * (0.5 + 0.5 * math.sin(j * 3.7)) * 0.8
        ion(p, xp, my + jy + oy, +1, 13 * clamp(fp) * (0.6 + 0.4 * ki), grey=g)
        ion(p, xm, my - jy + oy, -1, 13 * clamp(fm) * (0.6 + 0.4 * ki), grey=g)
    # smoke drifting in from the top
    if smoke > 0:
        for j in range(11):
            u = prog(t, a4 + 0.1 + j * 0.12, a4 + 2.2 + j * 0.12)
            if u <= 0: continue
            bx = 250 + (j * 67) % 590 + 18 * math.sin(t * 1.3 + j)
            by = lerp(440, 560 + (j * 53) % 330, eo(u))
            puff(p, bx, by + oy, 30 + (j % 3) * 7, k=min(1.0, u * 3))
    # charged plates and the circuit with a current meter
    kp = eo(prog(t, a3 - 0.1, a3 + 0.6))
    if kp > 0:
        lx = lerp(-60, 200, kp); rx = lerp(1140, 852, kp)
        p.rr([lx, 510 + oy, lx + 28, 950 + oy], 10, fill=RED)
        p.rr([rx, 510 + oy, rx + 28, 950 + oy], 10, fill=BLUE)
        for bx_, col_, sg in ((lx + 14, RED, "+"), (rx + 14, BLUE, "−")):
            p.circle(bx_, 470 + oy, 30, fill=col_)
            p.text((bx_, 466 + oy), sg, f2("anton", 50), WHITE)
    kw = prog(t, a3 + 2.6, a3 + 3.0)
    if kw > 0:
        mcx, mcy = 540, 1074
        wire = [(866, 950), (866, mcy), (598, mcy)]
        wire2 = [(482, mcy), (214, mcy), (214, 950)]
        with p.flat():
            p.line(wire, EDGE, 6 * kw)
            p.line(wire2, EDGE, 6 * kw)
        cur = 1 - 0.9 * prog(t, a4 + 2.6, a4 + 3.6)
        flow_dots(p, [(866, 950), (866, mcy), (214, mcy), (214, 950)], t * (0.25 + 0.75 * cur) if cur > 0.12 else a4 + 3.6,
                  speed=0.35, n=12, r=7 * kw * (0.4 + 0.6 * cur), fill=YEL)
        rr_ = 58 * eback(kw)
        p.circle(mcx, mcy, rr_ + 7, fill=EDGE)
        with p.flat():
            p.circle(mcx, mcy, rr_, fill=DIAL)
            v = 0.12 + 0.68 * cur + 0.02 * math.sin(t * 9)
            a = math.radians(200 + 140 * v)
            p.line([(mcx, mcy + 18), (mcx + (rr_ - 14) * math.cos(a), mcy + 18 + (rr_ - 14) * math.sin(a))], YEL if cur > 0.5 else RED, 6)
            p.circle(mcx, mcy + 18, 8, fill=YEL)
    # alarm!
    if ring > 0:
        sh = math.sin(t * 50) * 6 * (1 - prog(t, a4 + 4.0, a4 + 4.5))
        pill(p, 540 + sh, 700, "BEEP!  BEEP!", ring, bg=RED, fg=WHITE, size=58)
    pill(p, 540, 1074, "AMERICIUM", bump(t, a2 + 1.9, a2 + 2.2, a3 + 2.2, a3 + 2.5), bg=YEL, size=34)
    k0t = free_top(t)
    pill(p, 540, TOP, "HOW IT SMELLS SMOKE", bump(t, a2, a2 + 0.3, a2 + 4.4, a2 + 4.6) * k0t, bg=WHITE, size=44)
    pill(p, 540, TOP, "IT TURNS AIR INTO IONS", bump(t, a2 + 4.6, a2 + 4.85, a3 - 0.2, a3), bg=YEL, size=42)
    pill(p, 540, TOP, "CHARGED PLATES PULL THEM", bump(t, a3, a3 + 0.25, a3 + 2.7, a3 + 2.9), bg=WHITE, size=40)
    pill(p, 540, TOP, "A SMALL, STEADY CURRENT", bump(t, a3 + 2.9, a3 + 3.15, a4 - 0.2, a4), bg=YEL, size=40)
    pill(p, 540, TOP, "SMOKE GETS IN THE WAY", bump(t, a4, a4 + 0.25, a4 + 2.55, a4 + 2.75), bg=WHITE, size=42)
    pill(p, 540, TOP, "CURRENT DROPS = ALARM", prog(t, a4 + 2.75, a4 + 3.0), bg=RED, fg=WHITE, size=42)
    follow_badge(p, t)

# ---------------- scene 3: tiny, and safe while intact ----------------
@V.scene(5)
def safe(p, t, L):
    a, e = L(5)
    k0 = eo(prog(t, a - 0.3, a + 0.3))
    ks = eio(prog(t, a + 1.35, a + 2.0))
    cx, cy, r = lerp(540, 310, ks), lerp(680, 650, ks), lerp(230, 175, ks) * (0.8 + 0.2 * k0)
    cx -= 600 * (1 - k0)
    alarm(p, cx, cy, r, t, xray=1.0)
    glow(p, cx, cy, r * 0.5, YEL, t, k=1.0)
    with p.flat():
        p.circle(cx, cy, 9, fill=YEL)
    # magnifier ring on the speck
    km = bump(t, a + 0.2, a + 0.5, a + 1.3, a + 1.5)
    if km > 0:
        p.circle(cx, cy, 70 * eback(km), outline=WHITE, width=8)
        p.line([(cx + 50, cy + 50), (cx + 120 * eback(km), cy + 120 * eback(km))], WHITE, 14)
    pill(p, 540, 1000, "TINY AMOUNT", bump(t, a + 0.3, a + 0.6, a + 1.35, a + 1.6), bg=YEL, size=48)
    kt = prog(t, a + 1.6, a + 1.9)
    tick(p, 310, 900, 46, kt)
    pill(p, 310, 1010, "NO HEALTH RISK", kt, bg=GREEN, size=34)
    # but not if it's damaged
    kd = eo(prog(t, a + 3.0, a + 3.5))
    if kd > 0:
        dx = 780 + 400 * (1 - kd)
        alarm(p, dx, 650, 160, t, crack=prog(t, a + 3.5, a + 4.2))
        cross(p, dx, 650, 70, prog(t, a + 4.2, a + 4.5), shake_t=t - a - 4.2)
        pill(p, 780, 1010, "IF IT'S DAMAGED", prog(t, a + 3.6, a + 3.9), bg=RED, fg=WHITE, size=34)
    pill(p, 540, TOP, "IS THAT SAFE?", bump(t, a - 0.3, a, a + 1.5, a + 1.7), bg=WHITE, size=44)
    pill(p, 540, TOP, "NO HEALTH RISK WHILE INTACT", prog(t, a + 1.7, a + 1.95), bg=GREEN, size=38)

# ---------------- scene 4: the optical kind uses light ----------------
OX = (150, 470, 930, 1000)
BEAM_Y = 640
SENS = (540, 952)

def optical_chamber(p, t, oy, beam_k, sens_k, ring, smoke_t0, scatter_k):
    x0, y0, x1, y1 = OX
    flash = ring > 0 and (t * 4) % 1.0 < 0.5
    p.rr([x0, y0 + oy, x1, y1 + oy], 34, fill=OPTIC, outline=RED if flash else (70, 86, 112), width=10 if flash else 5)
    # baffles that keep outside light out
    with p.flat():
        for i in range(12):
            x = x0 + 50 + i * 62
            p.line([(x, y0 + 16 + oy), (x + 26, y0 + 52 + oy)], (52, 62, 84), 9)
            p.line([(x, y1 - 16 + oy), (x + 26, y1 - 52 + oy)], (52, 62, 84), 9)
    # light trap on the far wall
    with p.flat():
        p.rr([x1 - 40, BEAM_Y - 60 + oy, x1 - 14, BEAM_Y + 60 + oy], 8, fill=(4, 6, 10))
    # beam
    if beam_k > 0:
        bx1 = lerp(262, x1 - 40, eo(beam_k))
        with p.flat():
            p.poly([(262, BEAM_Y - 14 + oy), (bx1, BEAM_Y - 34 + oy), (bx1, BEAM_Y + 34 + oy), (262, BEAM_Y + 14 + oy)], mix(OPTIC, BEAM, 0.38))
            p.poly([(262, BEAM_Y - 6 + oy), (bx1, BEAM_Y - 12 + oy), (bx1, BEAM_Y + 12 + oy), (262, BEAM_Y + 6 + oy)], mix(OPTIC, BEAM, 0.85))
    # LED
    p.rr([x0 + 28, BEAM_Y - 30 + oy, x0 + 96, BEAM_Y + 30 + oy], 10, fill=(170, 180, 196))
    with p.flat():
        p.circle(x0 + 104, BEAM_Y + oy, 24, fill=BEAM if beam_k > 0 else (120, 110, 80))
    # smoke particles; the ones in the beam light up and scatter light to the sensor
    sx, sy = SENS[0], SENS[1] + oy
    if t > smoke_t0:
        for j in range(14):
            u = prog(t, smoke_t0 + j * 0.1, smoke_t0 + 1.8 + j * 0.1)
            if u <= 0: continue
            px = lerp(x0 + 30, 230 + (j * 71) % 600, eo(u)) + 10 * math.sin(t * 1.4 + j)
            py = 540 + (j * 43) % 230 + 14 * math.sin(t * 1.1 + j * 2) + oy
            inb = abs(py - oy - BEAM_Y) < 34 and px < x1 - 40
            col = mix(SMOKE, BEAM, 0.9) if (inb and scatter_k > 0) else SMOKE
            puff(p, px, py, 17 + (j % 3) * 4, col=col)
            if inb and scatter_k > 0:
                with p.flat():
                    # scattered light: dashes travelling to the sensor, plus a short glint the other way
                    for d in range(3):
                        w_ = ((t * 1.3 + d / 3 + j * 0.13) % 1.0)
                        ax, ay = lerp(px, sx, w_), lerp(py, sy - 24, w_)
                        bx_, by_ = lerp(px, sx, min(1, w_ + 0.1)), lerp(py, sy - 24, min(1, w_ + 0.1))
                        p.line([(ax, ay), (bx_, by_)], BEAM, 5 * scatter_k)
                    g_ = (t * 2 + j * 0.37) % 1.0
                    ang = j * 2.1
                    p.line([(px + 26 * math.cos(ang), py - 26 * abs(math.sin(ang))),
                            (px + (26 + 40 * g_) * math.cos(ang), py - (26 + 40 * g_) * abs(math.sin(ang)))], mix(BEAM, OPTIC, g_), 4 * scatter_k)
    # sensor
    p.rr([sx - 46, sy - 8, sx + 46, sy + 34], 10, fill=(150, 160, 176))
    with p.flat():
        p.circle(sx, sy - 10, 24, fill=mix((70, 80, 98), YEL, sens_k))
    if sens_k > 0:
        glow(p, sx, sy - 10, 90, YEL, t, k=sens_k, speed=1.4)

@V.scene(6, 7)
def optical(p, t, L):
    a6, e6 = L(6); a7, e7 = L(7)
    # beat 1: no radiation at all
    kr = eback(prog(t, a6 - 0.25, a6 + 0.2)) * (1 - prog(t, a6 + 3.1, a6 + 3.4))
    if kr > 0:
        trefoil(p, 540, 700, 170, kr, rot=t * 30)
        cross(p, 540, 700, 140 * kr, prog(t, a6 + 1.9, a6 + 2.2), shake_t=t - a6 - 1.9)
    pill(p, 540, 1000, "NO RADIATION", bump(t, a6 + 2.0, a6 + 2.3, a6 + 3.1, a6 + 3.3), bg=WHITE, size=48)
    # beat 2: the dark chamber with a light and a sensor
    kc = eo(prog(t, a6 + 3.2, a6 + 3.8))
    if kc > 0:
        oy = 700 * (1 - kc)
        beam_k = prog(t, a6 + 4.4, a6 + 5.0)
        ring = prog(t, a7 + 4.5, a7 + 4.65)
        sens_k = prog(t, a7 + 2.6, a7 + 3.1)
        optical_chamber(p, t, oy, beam_k, sens_k, ring, a7 + 0.1, prog(t, a7 + 1.4, a7 + 1.8))
        pill(p, 300, 560 + oy, "LIGHT", bump(t, a6 + 4.5, a6 + 4.8, a7 + 0.2, a7 + 0.4), bg=YEL, size=34)
        pill(p, 540, 1060, "SENSOR", prog(t, a6 + 6.3, a6 + 6.6), bg=WHITE, size=34)
        # the angle between the beam and where the sensor points
        ka = bump(t, a6 + 6.5, a6 + 7.0, a7 + 0.3, a7 + 0.6)
        if ka > 0:
            dashed(p, SENS[0], SENS[1] - 40 + oy, SENS[0], lerp(SENS[1] - 40, BEAM_Y + 40, eo(ka)) + oy, WHITE, 4)
            rr_ = 90
            p.arc([SENS[0] - rr_, BEAM_Y - rr_ + oy, SENS[0] + rr_, BEAM_Y + rr_ + oy], 0, 90 * eo(ka), WHITE, 6)
            pill(p, 745, 800 + oy, "ANGLED AWAY", ka, bg=YEL, size=34)
        if ring > 0:
            sh = math.sin(t * 50) * 6 * (1 - prog(t, a7 + 4.65, a7 + 5.1))
            pill(p, 540 + sh, 820, "BEEP!  BEEP!", ring, bg=RED, fg=WHITE, size=58)
    pill(p, 540, TOP, "THE OTHER KIND", bump(t, a6 - 0.25, a6 + 0.05, a6 + 1.9, a6 + 2.1), bg=WHITE, size=44)
    pill(p, 540, TOP, "NO RADIATION AT ALL", bump(t, a6 + 2.1, a6 + 2.3, a6 + 4.1, a6 + 4.3), bg=WHITE, size=42)
    pill(p, 540, TOP, "A LIGHT IN A DARK CHAMBER", bump(t, a6 + 4.3, a6 + 4.55, a6 + 6.3, a6 + 6.5), bg=YEL, size=40)
    pill(p, 540, TOP, "AIMED AWAY FROM THE SENSOR", bump(t, a6 + 6.5, a6 + 6.75, a7 + 1.2, a7 + 1.4), bg=WHITE, size=38)
    pill(p, 540, TOP, "SMOKE SCATTERS THE LIGHT", bump(t, a7 + 1.4, a7 + 1.65, a7 + 4.3, a7 + 4.5), bg=YEL, size=40)
    pill(p, 540, TOP, "LIGHT ON THE SENSOR = ALARM", prog(t, a7 + 4.5, a7 + 4.75), bg=RED, fg=WHITE, size=38)

# ---------------- scene 5: what each kind is faster at ----------------
@V.scene(8)
def strengths(p, t, L):
    a, e = L(8)
    kL = eo(prog(t, a - 0.3, a + 0.3))
    kR = eo(prog(t, a + 4.2, a + 4.8))
    X = -520 * (1 - kL)
    p.rr([80 + X, 460, 510 + X, 1110], 36, fill=SLATE)
    trefoil(p, 295 + X, 560, 62, prog(t, a, a + 0.4), rot=t * 25)
    pill(p, 295 + X, 670, "RADIOACTIVE KIND", prog(t, a + 0.2, a + 0.5), bg=WHITE, size=28)
    flame(p, 295 + X, 960, 220, t, prog(t, a + 2.2, a + 2.6))
    pill(p, 295 + X, 1040, "FLAMING FIRES", prog(t, a + 2.6, a + 2.9), bg=ORANGE, size=32)
    X = 520 * (1 - kR)
    if kR > 0:
        p.rr([570 + X, 460, 1000 + X, 1110], 36, fill=SLATE)
        bulb(p, 785 + X, 545, 46, t)
        ks = prog(t, a + 5.4, a + 5.9)
        if ks > 0:
            # a smouldering log: glowing cracks, thick slow smoke
            for j in range(6):
                u = (t * 0.22 + j / 6) % 1.0
                puff(p, 785 + X + 30 * math.sin(u * 4 + j), 890 - 170 * u, (22 + 20 * u) * ks, col=mix(SMOKE, SLATE, u * 0.8))
            p.rr([680 + X, 900, 890 + X, 970], 34, fill=(110, 74, 48))
            with p.flat():
                gl = 0.5 + 0.5 * math.sin(t * 3)
                p.line([(710 + X, 930), (760 + X, 920), (800 + X, 945), (860 + X, 928)], mix(ORANGE, YEL, gl), 7)
        pill(p, 785 + X, 670, "LIGHT KIND", prog(t, a + 4.5, a + 4.8), bg=WHITE, size=28)
        pill(p, 785 + X, 1040, "SMOULDERING FIRES", prog(t, a + 5.8, a + 6.1), bg=(150, 156, 170), size=28)
    pill(p, 540, TOP, "FASTER AT SPOTTING...", prog(t, a - 0.2, a + 0.1), bg=WHITE, size=44)

# ---------------- scene 6: burnt toast; comment ask; follow ----------------
@V.scene(9, 11)
def toast(p, t, L):
    a9, e9 = L(9); a10, e10 = L(10); a11, e11 = L(11)
    kout = eio(prog(t, a10 - 0.3, a10 + 0.2))
    if kout < 1:
        dy = -900 * kout
        k0 = eo(prog(t, a9 - 0.3, a9 + 0.3))
        ringR = prog(t, a9 + 2.55, a9 + 2.7)
        alarm(p, 290, 560 + dy - 300 * (1 - k0), 105, t, badge="light")
        alarm(p, 790, 560 + dy - 300 * (1 - k0), 105, t, ring=ringR, badge="rad")
        ty0 = 960 + 400 * (1 - k0) - dy * 0.2
        ksm = prog(t, a9 + 0.2, a9 + 1.2)
        if ksm > 0:
            for j in range(12):
                u = (t * 0.42 + j / 12) % 1.0
                side = -1 if j % 2 else 1
                puff(p, 540 + side * (30 + 190 * u ** 1.3) + 14 * math.sin(t * 2 + j), ty0 - 110 - 250 * u + dy, (22 + 26 * u) * ksm,
                     col=mix((112, 112, 120), SMOKE, u))
        toaster(p, 540, ty0, t, pop=prog(t, a9 + 3.9, a9 + 4.3))
        pill(p, 290, 735 + dy, "LIGHT KIND", prog(t, a9 + 0.1, a9 + 0.4), bg=WHITE, size=28)
        pill(p, 790, 735 + dy, "RADIOACTIVE KIND", prog(t, a9 + 0.1, a9 + 0.4), bg=YEL, size=28)
        if ringR > 0:
            sh = math.sin(t * 50) * 5 * (1 - prog(t, a9 + 2.7, a9 + 3.1))
            pill(p, 790 + sh, 440 + dy, "BEEP!", ringR, bg=RED, fg=WHITE, size=40)
    # comment ask
    kc = eo(prog(t, a10 - 0.2, a10 + 0.3))
    if kc > 0:
        bob = 22 * abs(math.sin(t * 2.6))
        tx = 300 - 520 * (1 - kc)
        for j in range(4):
            u = (t * 0.5 + j / 4) % 1.0
            puff(p, tx + 30 * math.sin(u * 5 + j), 590 - bob - 110 * u, (16 + 16 * u) * kc, col=mix((120, 120, 128), SMOKE, u))
        toast_slice(p, tx, 760 - bob, 250, 300, 1.0)
        for j, (qx, qy) in enumerate(((110, 900), (480, 960), (520, 520))):
            kq = eback(prog(t, a10 + 0.3 + j * 0.2, a10 + 0.7 + j * 0.2))
            if kq > 0:
                p.text((qx, qy + 12 * math.sin(t * 3 + j)), "?", f2("anton", int(100 * kq) + 1), YEL)
        comment_bubble(p, 760, 640, prog(t, a10 + 2.6, a10 + 2.9), t)
        pill(p, 760, 840, "TELL ME BELOW", prog(t, a10 + 2.7, a10 + 3.0), bg=YEL, size=38)
    pill(p, 540, TOP, "BURN THE TOAST AND...", bump(t, a9 - 0.25, a9 + 0.05, a9 + 1.6, a9 + 1.8), bg=WHITE, size=40)
    pill(p, 540, TOP, "MORE LIKELY TO GO OFF", bump(t, a9 + 1.8, a9 + 2.05, a10 - 0.25, a10 - 0.05), bg=YEL, size=42)
    pill(p, 540, TOP, "HAS TOAST SET OFF YOURS?", bump(t, a10 - 0.05, a10 + 0.2, a11 - 0.15, a11 + 0.05), bg=WHITE, size=38)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a11 + 0.05)

@V.sounds
def cues(L):
    s = lambda i, x: L(i)[0] + x
    out = [(0.05, "pop"), (0.2, "pop"), (s(0, 2.05), "ding"), (s(0, 3.6), "pop"), (s(0, 3.7), "ding")]
    out += [(s(1, 0.5), "whoosh"), (s(1, 0.85), "pop"), (s(1, 1.7), "pop"), (s(1, 3.1), "whoosh"), (s(1, 3.6), "pop"),
            (FOLLOW[0], "pop")]
    out += [(s(2, 2.1), "pop")] + [(s(2, 4.6) + j * 0.33, "pop") for j in range(7)]
    out += [(s(3, -0.1), "whoosh"), (s(3, 0.5), "thud"), (s(3, 2.6), "pop"), (s(3, 3.0), "ding"), (s(4, 0.2), "whoosh"),
            (s(4, 2.75), "thud")]
    out += [(s(4, 3.85) + j * 0.25, "ding") for j in range(4)]
    out += [(s(5, 0.3), "pop"), (s(5, 1.6), "ding"), (s(5, 3.0), "whoosh"), (s(5, 3.6), "pop"), (s(5, 4.2), "thud")]
    out += [(s(6, 1.9), "thud"), (s(6, 3.2), "whoosh"), (s(6, 4.4), "pop"), (s(6, 6.5), "pop"), (s(7, 1.5), "ding")]
    out += [(s(7, 4.5) + j * 0.25, "ding") for j in range(4)]
    out += [(s(8, 0.0), "pop"), (s(8, 2.3), "whoosh"), (s(8, 2.6), "pop"), (s(8, 4.2), "whoosh"), (s(8, 5.8), "pop")]
    out += [(s(9, 0.1), "pop"), (s(9, 3.9), "boing")] + [(s(9, 2.55) + j * 0.25, "ding") for j in range(4)]
    out += [(s(10, 0.3), "pop"), (s(10, 0.5), "pop"), (s(10, 0.7), "pop"), (s(10, 2.6), "pop"), (s(11, 0.1), "pop")]
    return out

if __name__ == "__main__":
    V.main()
