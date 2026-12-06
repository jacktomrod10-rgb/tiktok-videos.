"""Episode 20 (long): How supermarket trolleys know to lock at the car park edge. Posts 19:00 on 6 Dec 2026.
    python3 -I videos/2026-12-06-trolley-lock/make.py tts | stills ... | render videos/2026-12-06-trolley-lock.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "trolley-lock", episode=20, title="How does a trolley know when to *stop*?",
    lines=[
        "Some supermarket trolleys are built to go round in circles.",
        "Roll one over a magnetic strip at the car park exit, and two of its wheels lock at an angle. Now it can only go round and round.",
        "The two wheels sit on opposite corners, and they lock at thirty degrees, so pushing it just steers it in a circle.",
        "There's no battery and no electronics. Roll it back over the magnet, and the wheels unlock by themselves.",
        "Other trolleys use a cleverer wheel. A wire buried around the car park sends out a coded signal.",
        "A coil inside the wheel picks it up, and a little battery-powered computer is listening.",
        "Get within about a metre of the wire, and a tiny motor inside the wheel engages a brake band. The wheel locks solid.",
        "And this kind stays locked. Pushing it back won't help. Only staff with a remote control can set it free.",
        "Some car parks even paint a line on the ground, to show you where the wire runs.",
        "Has a trolley ever locked up on you? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Some supermarket trolleys are built to go round in *circles*.",
        "Roll one over a *magnetic strip* at the car park exit, and two of its wheels *lock* at an angle. Now it can only go *round and round*.",
        "The two wheels sit on *opposite corners*, and they lock at *30 degrees*, so pushing it just steers it in a *circle*.",
        "There's *no battery* and no electronics. Roll it *back* over the magnet, and the wheels *unlock* by themselves.",
        "Other trolleys use a *cleverer* wheel. A *wire* buried around the car park sends out a *coded signal*.",
        "A *coil* inside the wheel picks it up, and a little battery-powered *computer* is listening.",
        "Get within about a *metre* of the wire, and a tiny *motor* inside the wheel engages a *brake band*. The wheel locks *solid*.",
        "And this kind *stays* locked. Pushing it back *won't help*. Only staff with a *remote control* can set it free.",
        "Some car parks even *paint a line* on the ground, to show you where the *wire* runs.",
        "Has a trolley ever *locked up* on you? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)



# ---------------- palette ----------------
TARMAC = (50, 56, 66)
TARMAC_D = (40, 45, 54)
LINEW = (214, 218, 224)
METAL = (200, 206, 214)
METAL_L = (228, 232, 238)
FRAME = (92, 100, 116)
TYRE = (44, 48, 58)
TREAD = (78, 84, 98)
HUB = (152, 160, 174)
INSIDE = (22, 28, 40)
COPPER = (214, 132, 70)
WIRE_C = (255, 150, 60)
MAG_N, MAG_S = (235, 80, 86), (80, 140, 235)
TOP = 372

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def dashed(p, pts, col, w=4, dash=22, gap=14, phase=0.0):
    """Dashed polyline; phase shifts the dashes along it (for marching ants)."""
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    off = -(phase % (dash + gap))
    for (x0, y0), (x1, y1) in segs:
        ln = math.dist((x0, y0), (x1, y1))
        d = off
        while d < ln:
            a, b = max(0.0, d) / ln, min(1.0, (d + dash) / ln)
            if b > a:
                p.line([(lerp(x0, x1, a), lerp(y0, y1, a)), (lerp(x0, x1, b), lerp(y0, y1, b))], col, w)
            d += dash + gap
        off = d - ln - (dash + gap) if d - ln < 0 else d - ln - (dash + gap)

def plus_button(p, cx, cy, k, t, t0):
    if k <= 0: return
    r = 40 * eback(clamp(k))
    p.circle(cx, cy, r, fill=RED)
    p.line([(cx - r * .45, cy), (cx + r * .45, cy)], fill=WHITE, width=10)
    p.line([(cx, cy - r * .45), (cx, cy + r * .45)], fill=WHITE, width=10)
    if t > t0 + 0.4:
        u = (t - t0 - 0.4) % 1.1 / 1.1
        p.circle(cx, cy, lerp(44, 70, u), outline=YEL, width=7 * (1 - u) + 1)

FOLLOW = (8.4, 12.4)
def follow_badge(p, t):
    """On-screen follow ask by the 10-second mark."""
    t0, t1 = FOLLOW
    k = bump(t, t0, t0 + 0.3, t1 - 0.25, t1)
    pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", k, bg=WHITE, size=36)
    plus_button(p, 112, TOP, k, t, t0)

def comment_bubble(p, cx, cy, k, t, sc0=1.0):
    if k <= 0: return
    sc = eback(clamp(k)) * sc0
    w, h = 300 * sc, 170 * sc
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40 * sc, fill=WHITE, shadow=True)
    p.poly([(cx - w * 0.25, cy + h / 2 - 4), (cx - w * 0.38, cy + h / 2 + 50 * sc), (cx - w * 0.05, cy + h / 2 - 4)], WHITE)
    for i in range(3):
        jy = -12 * max(0.0, math.sin(t * 7 - i * 0.9)) * sc
        p.circle(cx + (i - 1) * 64 * sc, cy + jy, 18 * sc, fill=INK)

def rings(p, cx, cy, r, col, t, k=1.0, speed=1.0, n=3, a0=None, a1=None, bgc=INSIDE):
    """Expanding rings (a signal). With a0/a1, only that arc (PIL degrees, clockwise from 3 o'clock)."""
    if k <= 0: return
    with p.flat():
        for j in range(n):
            u = (t * speed + j / n) % 1.0
            rr = lerp(r * 0.15, r, u) * k
            w = 7 * (1 - u) + 1
            c = mix(col, bgc, u * 0.9)
            if a0 is None:
                p.circle(cx, cy, rr, outline=c, width=w)
            else:
                p.arc([cx - rr, cy - rr, cx + rr, cy + rr], a0, a1, c, w)

def rot_rect(p, cx, cy, ang, hl, hw, fill):
    c, s = math.cos(ang), math.sin(ang)
    pts = [(cx + dx * c - dy * s, cy + dx * s + dy * c) for dx, dy in ((-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw))]
    p.poly(pts, fill)

# ---------------- top-down trolley ----------------
WPOS = [(100, -62), (100, 62), (-100, -62), (-100, 62)]     # FL, FR, BL, BR (front = +x local)
LOCKED = (0, 3)                                             # the two diagonal castors that lock

def trolley_top(p, x, y, h, s=1.0, steer=(0, 0, 0, 0), hl=(0, 0, 0, 0), lockc=(0, 0, 0, 0), push=0.0):
    c, si = math.cos(h), math.sin(h)
    P = lambda lx, ly: (x + s * (lx * c - ly * si), y + s * (lx * si + ly * c))
    with p.flat():
        # chassis under the basket
        for side in (-62, 62):
            p.line([P(-112, side), P(112, side)], FRAME, 11 * s)
        p.line([P(-112, -62), P(-112, 62)], FRAME, 11 * s)
        p.line([P(112, -62), P(112, 62)], FRAME, 11 * s)
        # wire basket mesh (see-through), then the castors under it, then the rim
        hw = lambda u: 88 + (78 - 88) * (u + 130) / 260
        for f in np.linspace(-1, 1, 8):
            p.line([P(-130, f * 88), P(130, f * 78)], METAL, 3.2 * s)
        for u in np.linspace(-130, 130, 11):
            p.line([P(u, -hw(u)), P(u, hw(u))], METAL, 3.2 * s)
        for i, (lx, ly) in enumerate(WPOS):
            cx_, cy_ = P(lx, ly)
            p.circle(cx_, cy_, 15 * s, fill=(130, 138, 150))
            rot_rect(p, cx_, cy_, h + steer[i], 27 * s, 11 * s, mix((24, 26, 30), RED, lockc[i]))
            rot_rect(p, cx_, cy_, h + steer[i], 6 * s, 12 * s, (150, 158, 170))
        rim = [P(-130, -88), P(130, -78), P(130, 78), P(-130, 88), P(-130, -88)]
        p.line(rim, METAL_L, 8 * s)
        # handle
        p.line([P(-130, -84), P(-152, -80)], METAL_L, 6 * s)
        p.line([P(-130, 84), P(-152, 80)], METAL_L, 6 * s)
        p.line([P(-154, -96), P(-154, 96)], RED, 15 * s)
        # highlights on the castors
        for i, (lx, ly) in enumerate(WPOS):
            if hl[i] > 0:
                cx_, cy_ = P(lx, ly)
                p.circle(cx_, cy_, 38 * s * eback(clamp(hl[i])), outline=YEL, width=6 * s)
    if push > 0:
        a, b = P(-300, 0), P(-178, 0)
        p.arrow(a, b, mix((120, 130, 150), WHITE, 0.4), width=12 * s, head=30 * s)

def magnet_strip(p, x, y0, y1, k=1.0, w=46, t=0.0, glow=0.0):
    if k <= 0: return
    y1 = lerp(y0, y1, eo(clamp(k)))
    with p.flat():
        if glow > 0:
            g = 10 + 6 * math.sin(t * 8)
            p.rr([x - w / 2 - g, y0 - g, x + w / 2 + g, y1 + g], 14, fill=mix(TARMAC, YEL, 0.35 * glow))
        n = max(1, int((y1 - y0) / 46))
        for j in range(n):
            ya, yb = y0 + j * (y1 - y0) / n, y0 + (j + 1) * (y1 - y0) / n
            p.rect([x - w / 2, ya, x + w / 2, yb], fill=MAG_N if j % 2 == 0 else MAG_S)
        p.line([(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y1), (x - w / 2, y1), (x - w / 2, y0)], (24, 28, 36), 4)

def tarmac(p, box, r=30):
    p.rr(box, r, fill=TARMAC)
    with p.flat():
        rng = np.random.default_rng(9)
        for _ in range(60):
            px_, py_ = rng.uniform(box[0] + 20, box[2] - 20), rng.uniform(box[1] + 20, box[3] - 20)
            p.circle(px_, py_, rng.uniform(2, 5), fill=TARMAC_D)

def bays(p, x0, x1, y0, y1, n):
    with p.flat():
        for j in range(n + 1):
            x = lerp(x0, x1, j / n)
            p.line([(x, y0), (x, y1)], LINEW, 6)

def exit_arrow(p, x, y, k=1.0):
    if k <= 0: return
    with p.flat():
        p.arrow((x - 70, y), (x + 70, y), LINEW, width=14, head=40)
        p.text((x, y + 52), "EXIT", f2("anton", 44), LINEW)

def car_top(p, x, y, col, ang=0.0):
    rot_rect(p, x, y, ang, 48, 92, col)
    with p.flat():
        rot_rect(p, x, y - 22, ang, 38, 26, mix(col, INK, 0.45))
        rot_rect(p, x, y + 40, ang, 38, 16, mix(col, INK, 0.45))

# ---------------- side-view trolley ----------------
def trolley_side(p, x, yg, s=1.0, rot=0.0, lock=0.0, t=0.0):
    P = lambda lx, ly: (x + lx * s, yg + ly * s)
    TL, TR, BR, BL = (-175, -400), (185, -400), (150, -190), (-150, -205)
    with p.flat():
        # frame and castors
        p.line([P(-150, -205), P(-138, -70)], FRAME, 10 * s)
        p.line([P(150, -190), P(140, -70)], FRAME, 10 * s)
        p.line([P(-165, -70), P(165, -70)], FRAME, 12 * s)
        p.line([P(-140, -120), P(150, -120)], FRAME, 7 * s)
        for i, wx in enumerate((-130, 130)):
            p.line([P(wx, -70), P(wx + 10, -32)], FRAME, 9 * s)
            cx_, cy_ = P(wx + 10, -32)
            r = 32 * s
            if i == 1 and lock > 0:
                g = 8 + 4 * math.sin(t * 9)
                p.circle(cx_, cy_, r + g * s, outline=RED, width=7 * s)
            p.circle(cx_, cy_, r, fill=TYRE)
            p.circle(cx_, cy_, r * 0.45, fill=mix(HUB, RED, lock if i == 1 else 0))
            a = rot if (i == 0 or lock <= 0) else 0.0
            for j in range(3):
                aa = a + j * 2 * math.pi / 3
                p.line([(cx_ + r * 0.5 * math.cos(aa), cy_ + r * 0.5 * math.sin(aa)),
                        (cx_ + r * 0.9 * math.cos(aa), cy_ + r * 0.9 * math.sin(aa))], TREAD, 5 * s)
        # basket mesh
        for f in np.linspace(0, 1, 10):
            a = (lerp(TL[0], TR[0], f), TL[1]); b = (lerp(BL[0], BR[0], f), lerp(BL[1], BR[1], f))
            p.line([P(*a), P(*b)], METAL, 3.5 * s)
        for f in np.linspace(0, 1, 7):
            a = (lerp(TL[0], BL[0], f), lerp(TL[1], BL[1], f)); b = (lerp(TR[0], BR[0], f), lerp(TR[1], BR[1], f))
            p.line([P(*a), P(*b)], METAL, 3.5 * s)
        p.line([P(*TL), P(*TR)], METAL_L, 10 * s)
        p.line([P(*TR), P(*BR), P(*BL), P(*TL)], METAL_L, 6 * s)
        # handle
        p.line([P(-175, -400), P(-232, -438)], METAL_L, 8 * s)
        p.circle(*P(-240, -442), 18 * s, fill=RED)

# ---------------- the clever wheel, cut open ----------------
def wheel_cut(p, cx, cy, r, rot, t, band=0.0, motor=0.0, coil=0.0, chip=0.0, cut=1.0, fork=True, lock_ring=0.0, mrot=None):
    if r < 6: return
    if fork:
        with p.flat():
            p.poly([(cx - r * 0.2, cy - r * 1.28), (cx + r * 0.2, cy - r * 1.28), (cx + r * 0.1, cy), (cx - r * 0.1, cy)], FRAME)
            p.rr([cx - r * 0.55, cy - r * 1.42, cx + r * 0.55, cy - r * 1.26], r * 0.05, fill=(120, 128, 142))
            p.line([(cx - r * 1.1, cy - r * 1.5), (cx + r * 1.1, cy - r * 1.5)], FRAME, max(4, r * 0.08))
    if lock_ring > 0:
        g = 10 + 5 * math.sin(t * 9)
        p.circle(cx, cy, r + g, outline=RED, width=8)
    p.circle(cx, cy, r, fill=TYRE)
    with p.flat():
        for j in range(18):
            a = rot + j * 2 * math.pi / 18
            p.line([(cx + r * 0.88 * math.cos(a), cy + r * 0.88 * math.sin(a)),
                    (cx + r * 0.99 * math.cos(a), cy + r * 0.99 * math.sin(a))], TREAD, max(3, r * 0.045))
        p.circle(cx, cy, r * 0.84, fill=HUB)
        if cut <= 0:
            for j in range(5):
                a = rot + j * 2 * math.pi / 5
                p.line([(cx + r * 0.2 * math.cos(a), cy + r * 0.2 * math.sin(a)),
                        (cx + r * 0.7 * math.cos(a), cy + r * 0.7 * math.sin(a))], (130, 138, 152), max(3, r * 0.07))
            p.circle(cx, cy, r * 0.2, fill=(176, 184, 198))
            return
        p.circle(cx, cy, r * 0.78, fill=INSIDE)
        Q = lambda u, v: (cx + u * r, cy + v * r)
        # wiring
        wcol = (96, 108, 130)
        p.line([Q(-0.32, -0.12), Q(-0.1, -0.12), Q(0.17, -0.3)], wcol, max(2, r * 0.018))
        p.line([Q(0.30, -0.16), Q(0.38, 0.18)], wcol, max(2, r * 0.018))
        p.line([Q(0.15, 0.42), Q(0.30, 0.42), Q(0.30, -0.16)], wcol, max(2, r * 0.018))
        # coil
        cc = mix(COPPER, YEL, coil)
        p.line([Q(-0.56, -0.12), Q(-0.24, -0.12)], (110, 116, 130), max(3, r * 0.05))
        for k in range(6):
            u = -0.52 + k * 0.05
            p.ell([cx + (u - 0.025) * r, cy - 0.27 * r, cx + (u + 0.025) * r, cy + 0.03 * r], outline=cc, width=max(2, r * 0.022))
        # chip
        ch = mix((44, 52, 66), YEL, chip)
        for k in range(4):
            v = -0.4 + k * 0.067
            p.line([Q(0.16, v), Q(0.44, v)], (150, 158, 172), max(2, r * 0.014))
        p.rr([cx + 0.19 * r, cy - 0.45 * r, cx + 0.41 * r, cy - 0.17 * r], r * 0.03, fill=ch)
        p.rr([cx + 0.235 * r, cy - 0.405 * r, cx + 0.365 * r, cy - 0.215 * r], r * 0.02, fill=mix((70, 80, 98), WHITE, chip * 0.6))
        # battery
        p.rr([cx - 0.27 * r, cy + 0.33 * r, cx + 0.15 * r, cy + 0.51 * r], r * 0.04, fill=(70, 150, 235))
        p.rr([cx + 0.15 * r, cy + 0.38 * r, cx + 0.19 * r, cy + 0.46 * r], r * 0.01, fill=(200, 206, 214))
        p.text((cx - 0.06 * r, cy + 0.42 * r), "+", f2("anton", max(8, int(r * 0.14))), WHITE)
        # motor
        mx, my, mr = cx + 0.4 * r, cy + 0.26 * r, 0.12 * r
        p.circle(mx, my, mr, fill=mix((176, 184, 198), YEL, motor * 0.5))
        ma = (t * 14 * motor) if mrot is None else mrot
        for k in range(3):
            a = ma + k * 2 * math.pi / 3
            p.line([(mx, my), (mx + mr * 0.8 * math.cos(a), my + mr * 0.8 * math.sin(a))], INK, max(2, r * 0.02))
        # brake band (upper arc) and its linkage to the motor
        rb = lerp(0.62, 0.765, band) * r
        bc = mix((190, 150, 90), RED, band)
        p.arc([cx - rb, cy - rb, cx + rb, cy + rb], 195, 345, bc, max(4, r * 0.06))
        ex, ey = cx + rb * math.cos(math.radians(345)), cy + rb * math.sin(math.radians(345))
        p.line([(ex, ey), (mx + mr * 0.2, my - mr)], (170, 120, 80), max(2, r * 0.025))
        # axle
        p.circle(cx, cy, 0.06 * r, fill=(150, 158, 172))

def remote(p, x, y, k, t, s=1.0):
    if k <= 0: return
    s *= eback(clamp(k))
    with p.flat():
        p.line([(x + 30 * s, y - 95 * s), (x + 30 * s, y - 150 * s)], (60, 66, 80), 8 * s)
        p.circle(x + 30 * s, y - 152 * s, 10 * s, fill=RED)
    p.rr([x - 62 * s, y - 100 * s, x + 62 * s, y + 110 * s], 26 * s, fill=(52, 58, 72), shadow=True)
    with p.flat():
        p.rr([x - 44 * s, y - 78 * s, x + 44 * s, y - 22 * s], 10 * s, fill=mix((40, 80, 70), GREEN, 0.5 + 0.5 * math.sin(t * 6)))
        p.circle(x - 24 * s, y + 18 * s, 18 * s, fill=GREEN)
        p.circle(x + 24 * s, y + 18 * s, 18 * s, fill=RED)
        p.rr([x - 40 * s, y + 56 * s, x + 40 * s, y + 80 * s], 10 * s, fill=(90, 98, 114))

def padlock(p, x, y, k, col=RED, s=1.0, open_=0.0):
    if k <= 0: return
    s *= eback(clamp(k))
    dy = -26 * s * open_
    with p.flat():
        p.arc([x - 34 * s, y - 70 * s + dy, x + 34 * s, y + 2 * s + dy], 180, 360, col, 14 * s)
        p.line([(x - 34 * s, y - 34 * s + dy), (x - 34 * s, y - 6 * s + dy)], col, 14 * s)
        if open_ < 0.5:
            p.line([(x + 34 * s, y - 34 * s + dy), (x + 34 * s, y - 6 * s + dy)], col, 14 * s)
    p.rr([x - 52 * s, y - 14 * s, x + 52 * s, y + 66 * s], 14 * s, fill=col)
    with p.flat():
        p.circle(x, y + 20 * s, 10 * s, fill=INK)
        p.line([(x, y + 22 * s), (x, y + 44 * s)], INK, 8 * s)

def ground_side(p, y, x0=60, x1=1020, y1=1150):
    p.rect([x0, y, x1, y1], fill=TARMAC)
    with p.flat():
        p.line([(x0, y), (x1, y)], (90, 98, 112), 6)

def buried_wire(p, x, y, t, k=1.0, sig=1.0, R=260, bgc=TARMAC, arc=(180, 360)):
    if k <= 0: return
    if sig > 0:
        rings(p, x, y, R, WIRE_C, t, k=sig, speed=0.8, n=4, a0=arc[0], a1=arc[1], bgc=bgc)
    with p.flat():
        p.circle(x, y, 20 * eback(clamp(k)), fill=WIRE_C)
        p.circle(x, y, 9 * eback(clamp(k)), fill=(255, 220, 160))


# ---------------- scene 1: built to go round in circles; the magnetic strip ----------------
C1 = (690, 680, 160)          # circle the trolley ends up driving round
STRIP1 = 560
W1 = 1.2                      # rad/s while circling

def circ(cx, cy, R, phi):
    return cx + R * math.sin(phi), cy + R * math.cos(phi), -phi

def trail(p, cx, cy, R, phi, k=1.0, col=YEL):
    """Dashed circle with a brighter arc just behind the trolley."""
    if k <= 0: return
    with p.flat():
        pts = [(cx + R * math.sin(a), cy + R * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 73)]
        dashed(p, pts, mix(TARMAC, col, 0.45 * k), w=5, dash=18, gap=16)
        n = 18
        arc = [(cx + R * math.sin(phi - 1.6 * j / n), cy + R * math.cos(phi - 1.6 * j / n)) for j in range(n + 1)]
        for j in range(n):
            p.line([arc[j], arc[j + 1]], mix(TARMAC, col, k * (1 - j / n)), 9)

def round_arrows(p, cx, cy, R, t, k):
    if k <= 0: return
    with p.flat():
        for j in range(2):
            a0 = -t * 70 + j * 180
            rr = R + 100
            p.arc([cx - rr, cy - rr, cx + rr, cy + rr], a0 - 50 * k, a0, YEL, 10)
            ang = math.radians(a0 - 50 * k)
            tx, ty = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
            d = ang - math.pi / 2
            p.poly([(tx + 26 * math.cos(d), ty + 26 * math.sin(d)),
                    (tx + 18 * math.cos(d + 2.4), ty + 18 * math.sin(d + 2.4)),
                    (tx + 18 * math.cos(d - 2.4), ty + 18 * math.sin(d - 2.4))], YEL)

def lot1(p, t, k=1.0, glow=0.0):
    tarmac(p, [60, 440, 1020, 1060])
    bays(p, 80, 380, 450, 600, 2)
    car_top(p, 155, 525, (90, 120, 170))
    car_top(p, 305, 525, (170, 90, 96))
    magnet_strip(p, STRIP1, 470, 1035, k, t=t, glow=glow)
    exit_arrow(p, 900, 980, k)

@V.scene(0, 1)
def hook(p, t, L):
    a0, e0 = L(0); a1, e1 = L(1)
    cx, cy, R = C1
    t_go, t_arr = a1 + 0.7, a1 + 3.9
    lot1(p, t, glow=bump(t, a1 + 1.4, a1 + 1.7, a1 + 3.4, a1 + 3.8))
    steer = [0, 0, 0, 0]; lockc = [0, 0, 0, 0]; hl = [0, 0, 0, 0]
    if t < a1 - 0.15:
        phi = W1 * t + 0.4
        x, y, h = circ(cx, cy, R, phi)
        trail(p, cx, cy, R, phi, k=prog(t, 0.0, 0.3))
        for i in LOCKED: steer[i] = -math.radians(30); lockc[i] = 1
        trolley_top(p, x, y, h, 1.0, steer, hl, lockc)
        round_arrows(p, cx, cy, R, t, eo(prog(t, 0.2, 0.7)))
    else:
        phi_r = W1 * (a1 - 0.15) + 0.4
        xr, yr, hr = circ(cx, cy, R, phi_r)
        kr = eio(prog(t, a1 - 0.15, a1 + 0.5))           # rewind to the start
        if t < t_arr:
            u = prog(t, t_go, t_arr)
            x = lerp(150, cx, 0.25 * u * u + 0.75 * u)
            y, h = cy + R, 0.0
            if kr < 1:
                hr2 = math.atan2(math.sin(hr), math.cos(hr))
                x, y, h = lerp(xr, x, kr), lerp(yr, y, kr), lerp(hr2, 0.0, kr)
            kl = eback(prog(x, 470, 640))
            for i in LOCKED:
                steer[i] = -math.radians(30) * kl * (kr >= 1); lockc[i] = prog(x, 470, 560) * (kr >= 1)
                hl[i] = bump(x, 470, 540, 640, 690) * (kr >= 1)
            if kr < 1:
                for i in LOCKED: steer[i] = -math.radians(30) * (1 - kr); lockc[i] = 1 - kr
            trolley_top(p, x, y, h, 1.0, steer, hl, lockc)
        else:
            phi = W1 * (t - t_arr)
            x, y, h = circ(cx, cy, R, phi)
            trail(p, cx, cy, R, phi, k=prog(t, t_arr, t_arr + 0.6))
            for i in LOCKED: steer[i] = -math.radians(30); lockc[i] = 1
            trolley_top(p, x, y, h, 1.0, steer, hl, lockc)
            round_arrows(p, cx, cy, R, t, eo(prog(t, a1 + 6.0, a1 + 6.5)))
    pill(p, STRIP1, 470, "MAGNETIC STRIP", bump(t, a1 + 1.4, a1 + 1.7, a1 + 4.6, a1 + 4.9), bg=WHITE, size=30)
    # comment question early, at the bottom
    kc = bump(t, 4.4, 4.7, 7.4, 7.65)
    comment_bubble(p, 150, 1100, kc, t, sc0=0.36)
    pill(p, 590, 1105, "HAS ONE EVER LOCKED ON YOU?", kc, bg=WHITE, size=34)
    pill(p, 540, 1105, "TWO WHEELS LOCK", bump(t, 7.7, 7.95, a1 + 5.9, a1 + 6.15), bg=RED, fg=WHITE, size=40)
    pill(p, 540, 1105, "ROUND AND ROUND", prog(t, a1 + 6.15, a1 + 6.4), bg=YEL, size=40)
    pill(p, 540, TOP, "BUILT TO GO IN CIRCLES", bump(t, -1, 0, a1 - 0.2, a1 + 0.05), bg=YEL, size=46)
    pill(p, 540, TOP, "OVER A MAGNET...", bump(t, a1 + 0.05, a1 + 0.3, FOLLOW[0] - 0.25, FOLLOW[0]), bg=WHITE, size=44)
    follow_badge(p, t)

# ---------------- scene 2: opposite corners, 30 degrees; no battery; roll back = unlock ----------------
C2 = (650, 760, 150)

@V.scene(2, 3)
def corners(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    cx, cy, R = C2
    t0 = a2 + 4.6                           # starts circling, at the rightmost point, heading up
    tc = a3 + 3.75                          # crosses back over the magnet
    phi_c = math.pi + math.asin(0.6)
    W2 = (phi_c - math.pi / 2 + 2 * math.pi) / (tc - t0)
    kin = eo(prog(t, a2 - 0.3, a2 + 0.3))
    steer = [0, 0, 0, 0]; lockc = [0, 0, 0, 0]; hl = [0, 0, 0, 0]
    kturn = eback(prog(t, a2 + 2.6, a2 + 3.3))
    for i in LOCKED:
        hl[i] = bump(t, a2 + 0.5, a2 + 0.9, a2 + 4.2, a2 + 4.5)
        steer[i] = -math.radians(30) * kturn
        lockc[i] = 1.0
    if t < t0:
        km = eio(prog(t, a2 + 4.0, t0))
        xs, ys, hs = 540, 720 + 600 * (1 - kin), -math.pi / 2
        xe, ye, he = circ(cx, cy, R, math.pi / 2)
        x, y, h, s = lerp(xs, xe, km), lerp(ys, ye, km), hs, lerp(2.05, 1.0, km)
        trolley_top(p, x, y, h, s, steer, hl, lockc)
        # the angle on each locked castor
        ka = bump(t, a2 + 2.7, a2 + 3.1, a2 + 4.0, a2 + 4.3)
        if ka > 0:
            for i in LOCKED:
                lx, ly = WPOS[i]
                wx, wy = x + s * (lx * math.cos(h) - ly * math.sin(h)), y + s * (lx * math.sin(h) + ly * math.cos(h))
                ang = -math.pi / 2 - math.radians(30) * kturn
                dx, dy = math.cos(ang), math.sin(ang)
                with p.flat():
                    dashed(p, [(wx, wy - 135), (wx, wy + 135)], WHITE, 6, 16, 10)
                    p.line([(wx - 135 * dx * ka, wy - 135 * dy * ka), (wx + 135 * dx * ka, wy + 135 * dy * ka)], YEL, 7)
                    rr_ = 118
                    a0, a1 = (60, 90) if i == 0 else (240, 270)
                    p.arc([wx - rr_, wy - rr_, wx + rr_, wy + rr_], a0, a1, YEL, 10)
                tx, ty = (wx - 105, wy + 125) if i == 0 else (wx + 110, wy - 125)
                p.text((tx, ty), "30°", f2("anton", int(64 * eback(ka)) + 1), YEL)
        pill(p, 540, 1105, "OPPOSITE CORNERS", bump(t, a2 + 0.7, a2 + 1.0, a2 + 2.5, a2 + 2.7), bg=YEL, size=42)
        pill(p, 540, 1105, "LOCKED AT 30°", bump(t, a2 + 2.8, a2 + 3.1, a2 + 4.0, a2 + 4.2), bg=RED, fg=WHITE, size=42)
    else:
        if t < tc:
            phi = math.pi / 2 + W2 * (t - t0)
            x, y, h = circ(cx, cy, R, phi)
            trail(p, cx, cy, R, phi, k=prog(t, t0, t0 + 0.5))
            kp = bump(t, t0, t0 + 0.3, a3 - 0.2, a3)
            trolley_top(p, x, y, h, 1.0, steer, hl, lockc, push=kp)
        else:
            xc, yc, hcv = circ(cx, cy, R, phi_c)
            v = W2 * R
            tau = 1.1
            d = v * tau * (1 - math.exp(-(t - tc) / tau))
            x, y = xc + d * math.cos(hcv), yc + d * math.sin(hcv)
            ku = prog(t, tc, tc + 0.3)
            st = [-math.radians(30) * (1 - eo(ku)) if i in LOCKED else 0 for i in range(4)]
            lc = [(1 - ku) if i in LOCKED else 0 for i in range(4)]
            hu = [bump(t, tc, tc + 0.2, tc + 1.4, tc + 1.8) if i in LOCKED else 0 for i in range(4)]
            trolley_top(p, x, y, hcv, 1.0, st, [h_ * 1.0 for h_ in hu], lc)
        magnet_strip(p, cx - 0.6 * R, 470, 1050, prog(t, a3 + 2.3, a3 + 2.9), t=t, glow=bump(t, tc - 0.2, tc, tc + 0.6, tc + 1.0))
        # magnet strip under the trolley: redraw trolley on top when strip is present
        if t >= a3 + 2.3:
            if t < tc:
                trolley_top(p, x, y, h, 1.0, steer, hl, lockc)
            else:
                trolley_top(p, x, y, hcv, 1.0, st, hu, lc)
        pill(p, 540, 1105, "PUSH IT AND IT STEERS IN A CIRCLE", bump(t, t0 - 0.1, t0 + 0.2, a3 - 0.2, a3), bg=WHITE, size=34)
        # no battery, no electronics
        kb = bump(t, a3 - 0.1, a3 + 0.3, a3 + 2.6, a3 + 2.9)
        if kb > 0:
            sb = eback(clamp(kb))
            bx, by = 220, 560
            p.rr([bx - 90 * sb, by - 44 * sb, bx + 78 * sb, by + 44 * sb], 14 * sb, fill=(70, 150, 235))
            p.rr([bx + 78 * sb, by - 18 * sb, bx + 96 * sb, by + 18 * sb], 5 * sb, fill=(200, 206, 214))
            p.text((bx - 6 * sb, by - 2), "+", f2("anton", int(60 * sb) + 1), WHITE)
            cross(p, bx, by, 70 * sb, prog(t, a3 + 0.5, a3 + 0.7), shake_t=t - a3 - 0.5)
            cx_, cy_ = 220, 820
            with p.flat():
                for k in range(5):
                    v_ = cy_ - 48 + k * 24
                    p.line([(cx_ - 80 * sb, v_), (cx_ + 80 * sb, v_)], (150, 158, 172), 6 * sb)
            p.rr([cx_ - 58 * sb, cy_ - 58 * sb, cx_ + 58 * sb, cy_ + 58 * sb], 12 * sb, fill=(44, 52, 66))
            with p.flat():
                p.rr([cx_ - 32 * sb, cy_ - 32 * sb, cx_ + 32 * sb, cy_ + 32 * sb], 8 * sb, fill=(80, 92, 112))
            cross(p, cx_, cy_, 70 * sb, prog(t, a3 + 1.4, a3 + 1.6), shake_t=t - a3 - 1.4)
            pill(p, bx, by + 105, "NO BATTERY", kb, bg=WHITE, size=32)
            pill(p, cx_, cy_ + 120, "NO ELECTRONICS", kb, bg=WHITE, size=32)
        kt = prog(t, tc + 0.2, tc + 0.5)
        tick(p, 230, 980, 46, kt)
        pill(p, 540, 1105, "UNLOCKED BY ITSELF", kt, bg=GREEN, size=40)
    pill(p, 540, TOP, "TWO WHEELS, OPPOSITE CORNERS", bump(t, a2 - 0.2, a2 + 0.1, a2 + 2.6, a2 + 2.8), bg=WHITE, size=38)
    pill(p, 540, TOP, "LOCKED AT 30 DEGREES", bump(t, a2 + 2.8, a2 + 3.05, a2 + 4.3, a2 + 4.5), bg=YEL, size=42)
    pill(p, 540, TOP, "SO IT CAN ONLY CIRCLE", bump(t, a2 + 4.5, a2 + 4.75, a3 - 0.2, a3), bg=WHITE, size=42)
    pill(p, 540, TOP, "PURELY MECHANICAL", bump(t, a3, a3 + 0.25, a3 + 2.5, a3 + 2.7), bg=YEL, size=44)
    pill(p, 540, TOP, "ROLL IT BACK OVER THE MAGNET", prog(t, a3 + 2.7, a3 + 2.95), bg=WHITE, size=38)

# ---------------- scene 3: the cleverer wheel; buried wire and coded signal; coil and computer ----------------
LOT = [60, 440, 1020, 1080]
WIREPATH = [(110, 600), (110, 1030), (970, 1030), (970, 600)]

@V.scene(4, 5)
def clever(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5)
    # beat 1: the cleverer wheel pops in
    kw = bump(t, a4 - 0.3, a4 + 0.2, a4 + 1.9, a4 + 2.3)
    if kw > 0:
        r = 220 * eback(clamp(kw))
        wheel_cut(p, 540, 800, r, t * 3, t, cut=0.0, fork=True)
        for ang, rr in [(-40, 300), (210, 290), (20, 320), (160, 310)]:
            a = math.radians(ang)
            sparkle(p, 540 + math.cos(a) * rr, 800 + math.sin(a) * rr, 26 * eback(prog(t, a4 + 0.4, a4 + 0.8)) * kw)
    # beat 2: the car park from above, with the wire around it
    km = bump(t, a4 + 2.0, a4 + 2.4, a5 - 0.3, a5 + 0.05)
    if km > 0:
        oy = 700 * (1 - eo(km))
        tarmac(p, [LOT[0], LOT[1] + oy, LOT[2], LOT[3] + oy])
        p.rr([300, 455 + oy, 780, 560 + oy], 16, fill=(196, 204, 218))
        p.text((540, 508 + oy), "SHOP", f2("anton", 54), (70, 80, 100))
        bays(p, 190, 890, 640 + oy, 780 + oy, 5)
        bays(p, 190, 890, 860 + oy, 990 + oy, 5)
        car_top(p, 260, 712 + oy, (90, 120, 170)); car_top(p, 680, 712 + oy, (170, 90, 96)); car_top(p, 400, 925 + oy, (80, 160, 120))
        path = [(x, y + oy) for x, y in WIREPATH]
        kwire = prog(t, a4 + 2.6, a4 + 3.4)
        if kwire > 0:
            # draw the wire progressively along its path
            segs = [(path[i], path[i + 1]) for i in range(3)]
            lens = [math.dist(a, b) for a, b in segs]
            tot = sum(lens) * kwire
            pts = [path[0]]
            for (a, b), l in zip(segs, lens):
                if tot <= 0: break
                f = min(1.0, tot / l)
                pts.append((lerp(a[0], b[0], f), lerp(a[1], b[1], f)))
                tot -= l
            with p.flat():
                for w_, c_ in ((26, mix(TARMAC, WIRE_C, 0.25)), (14, mix(TARMAC, WIRE_C, 0.55))):
                    p.line(pts, c_, w_)
                dashed(p, pts, WIRE_C, w=7, dash=26, gap=12, phase=t * 60)
        ksig = prog(t, a4 + 4.3, a4 + 4.7)
        if ksig > 0:
            with p.flat():
                for j in range(3):
                    u = (t * 0.9 + j / 3) % 1.0
                    off = 14 + 36 * u
                    c_ = mix(WIRE_C, TARMAC, u)
                    p.line([(110 - off, 600 + oy), (110 - off, 1030 + off + oy), (970 + off, 1030 + off + oy), (970 + off, 600 + oy)], c_, 5 * (1 - u) + 1)
                    p.line([(110 + off, 600 + oy), (110 + off, 1030 - off + oy), (970 - off, 1030 - off + oy), (970 - off, 600 + oy)], c_, 5 * (1 - u) + 1)
            for j in range(6):
                x_, y_ = path_point(path, t * 0.08 + j / 6)
                bit = "1" if (j * 7 + int(t * 2)) % 3 else "0"
                p.rr([x_ - 22, y_ - 26, x_ + 22, y_ + 26], 8, fill=YEL)
                p.text((x_, y_ - 2), bit, f2("anton", int(40 * eback(ksig)) + 1), INK)
        pill(p, 540, 1105 + oy, "WIRE BURIED UNDER THE TARMAC", bump(t, a4 + 2.8, a4 + 3.1, a4 + 4.3, a4 + 4.5), bg=WHITE, size=34)
        pill(p, 540, 1105 + oy, "CODED SIGNAL: 1 0 1 1 0 1", prog(t, a4 + 4.5, a4 + 4.75), bg=YEL, size=34)
    # beat 3: inside the wheel
    kc = eo(prog(t, a5 - 0.3, a5 + 0.3))
    if kc > 0:
        oy = 800 * (1 - kc)
        ground_side(p, 1010 + oy, y1=1150 + oy)
        buried_wire(p, 540, 1095 + oy, t, k=kc, sig=prog(t, a5 + 0.2, a5 + 0.5), R=340, bgc=BG2)
        r = 250
        coil = prog(t, a5 + 0.9, a5 + 1.2) * (0.6 + 0.4 * math.sin(t * 10))
        chip = prog(t, a5 + 2.6, a5 + 2.9) * (0.55 + 0.45 * (math.sin(t * 6) > 0))
        wheel_cut(p, 540, 760 + oy, r, 0.0, t, coil=coil, chip=chip, fork=False)
        pill(p, 250, 650 + oy, "COIL", bump(t, a5 + 1.0, a5 + 1.3, 99, 100), bg=(255, 190, 140), size=34)
        pill(p, 760, 520 + oy, "COMPUTER", prog(t, a5 + 2.7, a5 + 3.0), bg=YEL, size=34)
        pill(p, 540, 940 + oy, "BATTERY", prog(t, a5 + 3.3, a5 + 3.6), bg=(140, 200, 255), size=30)
        kl = prog(t, a5 + 3.6, a5 + 3.9)
        if kl > 0:
            dots = "." * (1 + int(t * 3) % 3)
            pill(p, 820, 640 + oy, "LISTENING" + dots + " " * (3 - len(dots)), kl, bg=WHITE, size=28)
    pill(p, 540, TOP, "A CLEVERER WHEEL", bump(t, a4 - 0.2, a4 + 0.1, a4 + 2.1, a4 + 2.3), bg=YEL, size=46)
    pill(p, 540, TOP, "A WIRE ROUND THE CAR PARK", bump(t, a4 + 2.3, a4 + 2.55, a4 + 4.3, a4 + 4.5), bg=WHITE, size=40)
    pill(p, 540, TOP, "SENDING A CODED SIGNAL", bump(t, a4 + 4.5, a4 + 4.75, a5 - 0.2, a5), bg=YEL, size=42)
    pill(p, 540, TOP, "A COIL PICKS IT UP", bump(t, a5, a5 + 0.25, a5 + 2.3, a5 + 2.5), bg=WHITE, size=44)
    pill(p, 540, TOP, "A COMPUTER IS LISTENING", prog(t, a5 + 2.5, a5 + 2.75), bg=YEL, size=40)

# ---------------- scene 4: within a metre the motor brakes the wheel; stays locked; remote frees it ----------------
GY = 1000           # ground line
WR = 220            # wheel radius
WX_WIRE = 820

def wheel_x(t, a6, a7):
    """Wheel position: rolls in, brakes to a stop, is shoved back a little while locked, then rolls back once freed."""
    t_in, v = a6 - 0.2, 105.0
    t_b0, t_b1 = a6 + 4.1, a6 + 4.6                 # band bites: decelerate to a stop
    def roll(tt):
        if tt <= t_b0: return 120 + v * max(0.0, tt - t_in)
        u = min(tt, t_b1) - t_b0
        D = t_b1 - t_b0
        return 120 + v * (t_b0 - t_in) + v * (u - u * u / (2 * D))
    x = roll(t)
    # shoved back while locked (skids, no rotation)
    x -= 34 * eio(prog(t, a7 + 2.0, a7 + 2.5)) - 34 * eio(prog(t, a7 + 2.6, a7 + 2.9)) * 0
    # freed: rolls back the way it came
    x -= 260 * eio(prog(t, a7 + 5.3, a7 + 6.6))
    return x

@V.scene(6, 7)
def brake(p, t, L):
    a6, e6 = L(6); a7, e7 = L(7)
    k0 = eo(prog(t, a6 - 0.3, a6 + 0.3))
    oy = 700 * (1 - k0)
    ground_side(p, GY + oy, y1=1150 + oy)
    near = prog(t, a6 + 1.0, a6 + 1.4)
    buried_wire(p, WX_WIRE, 1085 + oy, t, k=k0, sig=1.0, R=330, bgc=BG2, arc=(180, 300))
    x = wheel_x(t, a6, a7)
    # rotation: rolling (not skidding)
    t_b1 = a6 + 4.6
    x_stop = wheel_x(t_b1, a6, a7)
    if t <= t_b1:
        rot = x / WR
    elif t < a7 + 5.3:
        rot = x_stop / WR
    else:
        rot = x_stop / WR + (x - x_stop + 34) / WR
    band = eo(prog(t, a6 + 4.0, a6 + 4.4)) * (1 - eo(prog(t, a7 + 4.9, a7 + 5.3)))
    motor = clamp(prog(t, a6 + 2.4, a6 + 2.6) - prog(t, a6 + 4.4, a6 + 4.6) + bump(t, a7 + 4.8, a7 + 4.9, a7 + 5.2, a7 + 5.4))
    chip = prog(t, a6 + 1.6, a6 + 1.9) * (0.55 + 0.45 * (math.sin(t * 6) > 0)) * (1 - prog(t, a7 + 5.4, a7 + 5.8))
    locked = prog(t, a6 + 4.5, a6 + 4.7) * (1 - prog(t, a7 + 5.2, a7 + 5.4))
    sh = math.sin(t * 60) * 6 * bump(t, a7 + 2.0, a7 + 2.05, a7 + 2.4, a7 + 2.6)
    cy = GY - WR + oy
    wheel_cut(p, x + sh, cy, WR, rot, t, band=band, motor=motor, coil=chip * 0.8, chip=chip, lock_ring=locked * 0.0 + 0.0,
              mrot=None)
    # distance to the wire: about a metre
    kd = bump(t, a6 + 0.6, a6 + 1.0, a6 + 2.4, a6 + 2.8)
    if kd > 0:
        yb = GY + 50 + oy
        with p.flat():
            p.line([(x, yb), (WX_WIRE, yb)], YEL, 6)
            p.line([(x, yb - 22), (x, yb + 22)], YEL, 6)
            p.line([(WX_WIRE, yb - 22), (WX_WIRE, yb + 22)], YEL, 6)
        pill(p, (x + WX_WIRE) / 2, yb - 4, "ABOUT 1 METRE", kd, bg=YEL, size=30)
    # labels with pointers to the parts inside the wheel
    km = bump(t, a6 + 2.5, a6 + 2.8, a6 + 5.4, a6 + 5.7)
    if km > 0:
        mx, my = x + 0.4 * WR, cy + 0.26 * WR
        lx, ly = x + WR + 95, cy + 150
        with p.flat():
            p.line([(mx + 0.1 * WR, my + 0.08 * WR), (lx - 40, ly - 10)], WHITE, 5 * km)
        pill(p, lx, ly, "MOTOR", km, bg=WHITE, size=32)
    kb2 = bump(t, a6 + 4.1, a6 + 4.4, a6 + 5.4, a6 + 5.7)
    if kb2 > 0:
        bx, by = x - 0.55 * WR, cy - 0.5 * WR
        lx, ly = x - WR - 40, cy - WR + 20
        with p.flat():
            p.line([(bx, by), (lx + 60, ly + 18)], WHITE, 5 * kb2)
        pill(p, lx, ly, "BRAKE BAND", kb2, bg=RED, fg=WHITE, size=32)
    # locked solid
    kL = locked * (1 - prog(t, a7 + 4.8, a7 + 5.1))
    padlock(p, x + sh, cy - 10, kL * eback(prog(t, a6 + 5.6, a6 + 6.0)), RED, s=0.9)
    if t > a6 + 5.6 and kL > 0:
        with p.flat():
            p.circle(x + sh, cy, WR + 14 + 4 * math.sin(t * 9), outline=RED, width=8)
    # pushing it back won't help
    kp = bump(t, a7 + 1.7, a7 + 2.0, a7 + 3.2, a7 + 3.5)
    if kp > 0:
        p.arrow((x + WR + 170, cy - 40), (x + WR + 30, cy - 40), WHITE, width=16, head=44)
        cross(p, x, cy - WR - 110, 56, prog(t, a7 + 2.5, a7 + 2.7), shake_t=t - a7 - 2.5)
    # the staff remote frees it
    kr = bump(t, a7 + 3.5, a7 + 3.9, a7 + 6.0, a7 + 6.4)
    if kr > 0:
        rx, ry = 900, 600
        remote(p, rx, ry, kr, t)
        kb = bump(t, a7 + 4.3, a7 + 4.5, a7 + 5.2, a7 + 5.5)
        if kb > 0:
            with p.flat():
                for j in range(4):
                    u = (t * 1.6 + j / 4) % 1.0
                    bx, by = lerp(rx - 70, x + 60, u), lerp(ry - 20, cy - 40, u)
                    p.arc([bx - 56, by - 56, bx + 56, by + 56], 125, 235, mix(GREEN, BG2, u * 0.4), 11 * kb)
        kf = prog(t, a7 + 5.3, a7 + 5.6)
        padlock(p, x, cy - 10, kf * (1 - prog(t, a7 + 5.9, a7 + 6.2)), GREEN, s=0.9, open_=1.0)
        tick(p, x + WR + 70, cy - 70, 44, kf)
    pill(p, 540, TOP, "WITHIN ABOUT A METRE...", bump(t, a6 - 0.2, a6 + 0.1, a6 + 2.3, a6 + 2.5), bg=WHITE, size=42)
    pill(p, 540, TOP, "A TINY MOTOR SWITCHES ON", bump(t, a6 + 2.5, a6 + 2.75, a6 + 4.0, a6 + 4.2), bg=YEL, size=40)
    pill(p, 540, TOP, "THE BRAKE BAND GRIPS", bump(t, a6 + 4.2, a6 + 4.45, a6 + 5.8, a6 + 6.0), bg=WHITE, size=42)
    pill(p, 540, TOP, "LOCKED SOLID", bump(t, a6 + 6.0, a6 + 6.25, a7 + 1.6, a7 + 1.8), bg=RED, fg=WHITE, size=48)
    pill(p, 540, TOP, "PUSHING IT BACK WON'T HELP", bump(t, a7 + 1.8, a7 + 2.05, a7 + 3.4, a7 + 3.6), bg=WHITE, size=38)
    pill(p, 540, TOP, "ONLY A STAFF REMOTE FREES IT", prog(t, a7 + 3.6, a7 + 3.85), bg=GREEN, size=38)

# ---------------- scene 5: a painted line shows where the wire runs ----------------
LINE_Y = 720

@V.scene(8)
def painted(p, t, L):
    a, e = L(8)
    k0 = eo(prog(t, a - 0.3, a + 0.3))
    ox = -1000 * (1 - k0)
    tarmac(p, [60 + ox, 440, 1020 + ox, 1100])
    # x-ray view of the wire under the tarmac
    kx = bump(t, a - 0.2, a + 0.2, a + 3.6, a + 4.2)
    with p.flat():
        if kx > 0:
            p.line([(60 + ox, LINE_Y), (1020 + ox, LINE_Y)], mix(TARMAC, WIRE_C, 0.3 * kx), 22)
            dashed(p, [(60 + ox, LINE_Y), (1020 + ox, LINE_Y)], mix(TARMAC, WIRE_C, kx), w=7, dash=24, gap=12, phase=t * 60)
    # the painted line, rolled on
    kp = prog(t, a + 0.7, a + 2.4)
    xr = lerp(150, 1000, eio(kp))
    if kp > 0:
        p.rr([150 + ox, LINE_Y - 20, xr + ox, LINE_Y + 20], 6, fill=YEL)
    if 0 < kp < 1 or bump(t, a + 0.4, a + 0.7, a + 2.4, a + 2.8) > 0:
        kr = bump(t, a + 0.4, a + 0.7, a + 2.4, a + 2.8)
        rx = xr + ox
        with p.flat():
            p.line([(rx, LINE_Y), (rx - 30, LINE_Y - 80), (rx - 100, LINE_Y - 180)], (150, 158, 172), 10 * kr)
        p.rr([rx - 40 * kr, LINE_Y - 30 * kr, rx + 40 * kr, LINE_Y + 30 * kr], 14 * kr, fill=YEL)
        with p.flat():
            p.rr([rx - 150, LINE_Y - 200, rx - 80, LINE_Y - 162], 12, fill=RED)
    # a trolley rolls up and stops dead at the line
    tt0, tt1 = a + 2.6, a + 3.9
    if t > tt0:
        u = prog(t, tt0, tt1)
        y = lerp(1250, LINE_Y + 175, eo(u))
        lc = [prog(t, tt1 - 0.2, tt1) if i in (0, 1) else 0 for i in range(4)]
        jolt = 8 * math.sin((t - tt1) * 40) * bump(t, tt1 - 0.05, tt1, tt1 + 0.2, tt1 + 0.4)
        trolley_top(p, 540, y + jolt, -math.pi / 2, 1.0, (0, 0, 0, 0), (0, 0, 0, 0), lc)
        cross(p, 540, LINE_Y - 120, 50, prog(t, tt1, tt1 + 0.2), shake_t=t - tt1)
    pill(p, 540, 520, "WIRE RUNS UNDER HERE", prog(t, a + 3.1, a + 3.4), bg=WHITE, size=36)
    pill(p, 540, TOP, "SOME CAR PARKS PAINT A LINE", bump(t, a - 0.2, a + 0.1, a + 2.9, a + 3.1), bg=YEL, size=40)
    pill(p, 540, TOP, "TO SHOW WHERE THE WIRE IS", prog(t, a + 3.1, a + 3.35), bg=WHITE, size=40)

# ---------------- scene 6: comment ask; follow ----------------
@V.scene(9, 10)
def outro(p, t, L):
    a9, e9 = L(9); a10, e10 = L(10)
    k0 = eo(prog(t, a9 - 0.3, a9 + 0.3))
    x = 340 - 600 * (1 - k0)
    sh = math.sin(t * 50) * 5 * bump(t, a9 + 0.6, a9 + 0.7, a9 + 1.0, a9 + 1.2)
    with p.flat():
        p.line([(60, 1000), (1020, 1000)], (90, 98, 112), 6)
    trolley_side(p, x + sh, 1000, 1.0, rot=t * 2, lock=prog(t, a9 + 0.5, a9 + 0.7), t=t)
    for j, (qx, qy) in enumerate(((95, 770), (520, 470), (560, 760))):
        kq = eback(prog(t, a9 + 0.6 + j * 0.2, a9 + 1.0 + j * 0.2))
        if kq > 0:
            p.text((qx, qy + 12 * math.sin(t * 3 + j)), "?", f2("anton", int(100 * kq) + 1), YEL)
    comment_bubble(p, 790, 620, prog(t, a9 + 1.6, a9 + 1.9), t)
    pill(p, 790, 820, "TELL ME BELOW", prog(t, a9 + 1.7, a9 + 2.0), bg=YEL, size=38)
    pill(p, 540, TOP, "HAS ONE LOCKED ON YOU?", bump(t, a9 - 0.2, a9 + 0.05, a10 - 0.15, a10 + 0.05), bg=WHITE, size=42)
    fk = prog(t, a10 + 0.05, a10 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a10 + 0.05)

@V.sounds
def cues(L):
    s = lambda i, x: L(i)[0] + x
    out = [(0.05, "pop"), (0.3, "whoosh"), (s(1, -0.15), "whoosh"), (s(1, 1.4), "pop"), (s(1, 2.9), "thud"), (s(1, 3.3), "ding"),
           (4.4, "pop"), (7.7, "pop"), (FOLLOW[0], "pop"), (s(1, 6.15), "pop")]
    out += [(s(2, 0.6), "pop"), (s(2, 0.7), "pop"), (s(2, 2.7), "thud"), (s(2, 3.1), "ding"), (s(2, 4.5), "whoosh")]
    out += [(s(3, 0.5), "thud"), (s(3, 1.4), "thud"), (s(3, 2.3), "whoosh"), (s(3, 3.75), "ding"), (s(3, 4.0), "pop")]
    out += [(s(4, 0.0), "pop"), (s(4, 0.4), "ding"), (s(4, 2.6), "whoosh"), (s(4, 4.4), "pop")]
    out += [(s(5, 0.9), "ding"), (s(5, 2.7), "pop"), (s(5, 3.3), "pop")]
    out += [(s(6, 0.6), "pop"), (s(6, 2.5), "pop"), (s(6, 4.1), "thud"), (s(6, 4.5), "thud"), (s(6, 5.6), "pop")]
    out += [(s(7, 2.0), "thud"), (s(7, 2.5), "thud"), (s(7, 3.6), "pop"), (s(7, 4.3), "ding"), (s(7, 5.3), "ding")]
    out += [(s(8, 0.7), "whoosh"), (s(8, 3.85), "thud"), (s(8, 3.9), "boing")]
    out += [(s(9, 0.6), "thud"), (s(9, 0.7), "pop"), (s(9, 0.9), "pop"), (s(9, 1.1), "pop"), (s(9, 1.6), "pop"), (s(10, 0.1), "pop")]
    return out

if __name__ == "__main__":
    V.main()
