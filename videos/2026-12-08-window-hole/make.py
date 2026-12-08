"""Episode 25 (long): Why there's a tiny hole in plane windows. Posts 19:00 on 8 Dec 2026.
    python3 -I videos/2026-12-08-window-hole/make.py tts | stills ... | render videos/2026-12-08-window-hole.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "window-hole", episode=25, title="Why is there a *hole* in plane windows?",
    lines=[
        "That tiny hole in your plane window isn't a crack.",
        "Your window is really three windows, and the hole goes right through the middle one.",
        "Up at cruising height, the air outside has less than a quarter of the pressure you're used to.",
        "The cabin is kept at about three times that, so the air inside is pushing hard on every window.",
        "The hole lets cabin air into the gap between the middle and outer panes.",
        "Now the middle pane has the same push on both sides, and the outer pane takes the strain.",
        "That keeps the middle pane in reserve. If the outer one ever cracked, which is extremely rare, the middle pane would hold the pressure instead.",
        "The hole has a second job. It lets moisture out of the gap, which helps stop the window fogging up.",
        "And the pane you can touch? That's the scratch pane. It holds nothing back. It just protects the other two from us.",
        "Not one of them is glass, by the way. All three are acrylic, a tough, clear plastic.",
        "Window seat or aisle: which do you always pick? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "That tiny *hole* in your plane window isn't a *crack*.",
        "Your window is really *three windows*, and the hole goes right through the *middle* one.",
        "Up at cruising height, the air outside has less than a *quarter* of the pressure you're used to.",
        "The cabin is kept at about *3 times* that, so the air inside is *pushing hard* on every window.",
        "The hole lets *cabin air* into the *gap* between the middle and outer panes.",
        "Now the middle pane has the *same push* on both sides, and the *outer pane* takes the strain.",
        "That keeps the middle pane in *reserve*. If the outer one ever *cracked*, which is extremely rare, the middle pane would *hold* the pressure instead.",
        "The hole has a *second job*. It lets *moisture* out of the gap, which helps stop the window *fogging* up.",
        "And the pane you can touch? That's the *scratch pane*. It holds *nothing* back. It just *protects* the other two from us.",
        "Not one of them is *glass*, by the way. All three are *acrylic*, a tough, clear *plastic*.",
        "*Window* seat or *aisle*: which do you always pick? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)


from PIL import ImageChops
import random

# ---------------- palette ----------------
SKY1, SKY2 = (88, 152, 226), (178, 214, 246)
WALL, WALL_D, WALL_DD = (232, 229, 222), (204, 200, 192), (170, 166, 160)
P_OUT, P_MID, P_IN = (104, 164, 228), (142, 194, 240), (190, 222, 250)
GLARE = (232, 244, 255)
SEAL = (58, 64, 80)
AIRC = (206, 228, 255)
CABIN = (34, 50, 80)
HULL = (210, 216, 228)
SEAT, SEAT_D = (72, 104, 168), (52, 78, 130)
HOLE_C = (18, 26, 44)
TOP = 372

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def rot(pt, c, ang):
    x, y = pt[0] - c[0], pt[1] - c[1]
    ca, sa = math.cos(ang), math.sin(ang)
    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)

def pts_in(n, seed, x0, x1, y0, y1, ok=lambda x, y: True):
    r = random.Random(seed)
    out = []
    while len(out) < n:
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if ok(x, y):
            out.append((x, y, r.uniform(0, 6.28)))
    return out

def air_dots(p, pts, t, vis, col=AIRC, r=7, wob=9, speed=1.6, base=BG2):
    """Air molecules jiggling; vis = how many are visible (float, fades the last one)."""
    with p.flat():
        for j, (x, y, ph) in enumerate(pts):
            k = clamp(vis - j)
            if k <= 0: continue
            p.circle(x + wob * math.sin(t * speed * 2.1 + ph), y + wob * math.cos(t * speed * 1.7 + ph * 1.3), r, fill=mix(base, col, k))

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
        pill(p, 590, TOP, "WINDOW OR AISLE? TELL ME BELOW", kq, bg=WHITE, size=35)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

def top_free(t):
    return not (ASK[0] - 0.3 < t < FOLLOW[1] + 0.1)

# ---------------- clipping helper ----------------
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

# ---------------- the window from the seat ----------------
CLOUDS = [(0.00, 0.30, 1.0), (0.37, 0.52, 0.8), (0.66, 0.40, 1.15), (0.18, 0.66, 0.9), (0.83, 0.22, 0.7)]

def window_front(p, t, cx, cy, sc, ring=0.0, fog=0.0, drops=0.0, drops_t0=0.0):
    """Cabin wall with a window; returns the hole's screen position."""
    if sc <= 0.02: return (cx, cy)
    p.rr([cx - 390 * sc, cy - 340 * sc, cx + 390 * sc, cy + 380 * sc], 60 * sc, fill=WALL)
    p.rr([cx - 240 * sc, cy - 290 * sc, cx + 240 * sc, cy + 300 * sc], 175 * sc, fill=WALL_D)
    gx0, gy0, gx1, gy1 = cx - 205 * sc, cy - 255 * sc, cx + 205 * sc, cy + 265 * sc
    rad = 150 * sc

    def sky(pp, ox, oy):
        n = 14
        for i in range(n):
            ya = gy0 + (gy1 - gy0) * i / n
            yb = gy0 + (gy1 - gy0) * (i + 1) / n + 1
            pp.rect([gx0 - ox, ya - oy, gx1 - ox, yb - oy], fill=mix(SKY1, SKY2, i / (n - 1)))
        # cloud tops far below
        for j in range(9):
            x = gx0 + ((j * 0.137 - t * 0.05) % 1.2 - 0.1) * (gx1 - gx0)
            pp.circle(x - ox, gy1 - 70 * sc - oy, (70 + 18 * (j % 3)) * sc, fill=(246, 249, 253))
        for off, yf, size in CLOUDS:
            u = (t * 0.07 + off) % 1.0
            x = lerp(gx1 + 170 * sc, gx0 - 170 * sc, u)
            y = gy0 + (gy1 - gy0) * yf
            for dx, dy, r in ((-62, 12, 44), (0, -8, 62), (58, 10, 48), (104, 20, 32), (-100, 22, 28)):
                pp.circle(x + dx * sc * size - ox, y + dy * sc * size - oy, r * sc * size, fill=(250, 252, 255))
        # the wing
        pp.poly([(gx1 + 10 - ox, gy1 - 250 * sc - oy), (gx1 + 10 - ox, gy1 - 196 * sc - oy),
                 (cx - 70 * sc - ox, gy1 + 10 - oy), (cx - 190 * sc - ox, gy1 + 10 - oy)], (188, 196, 210))
        pp.poly([(gx1 + 10 - ox, gy1 - 250 * sc - oy), (cx - 190 * sc - ox, gy1 + 10 - oy),
                 (cx - 172 * sc - ox, gy1 + 10 - oy), (gx1 + 10 - ox, gy1 - 238 * sc - oy)], (226, 230, 238))
        # the blind, pulled a little way down
        pp.rect([gx0 - ox, gy0 - oy, gx1 - ox, gy0 + 84 * sc - oy], fill=(224, 220, 212))
        pp.rect([gx0 - ox, gy0 + 80 * sc - oy, gx1 - ox, gy0 + 98 * sc - oy], fill=(192, 188, 180))
    clipped(p, (gx0, gy0, gx1, gy1), rad, sky)

    if fog > 0:
        def mist(pp, ox, oy):
            pp.rect([gx0 - ox, gy0 + 98 * sc - oy, gx1 - ox, gy1 - oy], fill=(232, 238, 246, int(110 * clamp(fog))))
            for j in range(16):
                fx = gx0 + (0.08 + 0.84 * ((j * 0.618) % 1.0)) * (gx1 - gx0)
                fy = gy0 + (0.25 + 0.7 * ((j * 0.382 + 0.1) % 1.0)) * (gy1 - gy0)
                r = (70 + 30 * math.sin(j * 1.7 + t * 0.8)) * sc
                pp.circle(fx - ox, fy - oy, r, fill=(236, 242, 248, int(205 * clamp(fog))))
        clipped(p, (gx0, gy0, gx1, gy1), rad, mist)
    with p.flat():
        p.rr([gx0, gy0, gx1, gy1], rad, outline=WALL_DD, width=max(1, 7 * sc))
        # a soft glare streak
        p.line([(gx0 + 70 * sc, gy0 + 250 * sc), (gx0 + 170 * sc, gy0 + 140 * sc)], (238, 246, 255), max(1, 10 * sc))
    hx, hy = cx, gy1 - 46 * sc
    if drops > 0:
        with p.flat():
            for j in range(14):
                u = (t - drops_t0) * 0.55 + j / 14
                if u < 0: continue
                u = u % 1.0
                sx = gx0 + (0.12 + 0.76 * ((j * 0.618) % 1.0)) * (gx1 - gx0)
                sy = gy0 + (0.3 + 0.55 * ((j * 0.382) % 1.0)) * (gy1 - gy0)
                x, y = lerp(sx, hx, eio(u)), lerp(sy, hy, eio(u))
                a = drops * math.sin(math.pi * u)
                p.circle(x, y, 9 * sc, fill=mix((200, 220, 240), (90, 170, 255), a))
    p.circle(hx, hy, 9 * sc, fill=HOLE_C)
    if ring > 0:
        rr_ = (24 + 7 * math.sin(t * 7)) * sc
        with p.flat():
            p.circle(hx, hy, rr_, outline=mix(WALL_D, YEL, ring), width=6)
    return (hx, hy)

# ---------------- a slanted pane (the window split into its three layers) ----------------
def rr_pts(w, h, r, n=8):
    pts = []
    for ccx, ccy, a0 in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((ccx + r * math.cos(a), ccy + r * math.sin(a)))
    return pts

SCRATCHES = [[(-0.30, -0.20), (-0.10, -0.12), (0.05, -0.16), (0.22, -0.05)],
             [(-0.25, 0.05), (0.02, 0.10), (0.25, 0.02)],
             [(-0.12, 0.22), (0.06, 0.18), (0.18, 0.30)],
             [(-0.20, -0.32), (0.10, -0.36)]]

def pane(p, cx, cy, w, h, fill, sx=0.55, shear=-0.2, hole=False, glow=0.0, glow_col=YEL, scratch=0.0, ring=0.0, t=0.0):
    if w < 4 or h < 4: return None
    def M(u, v): return (cx + u * sx, cy + v + u * shear)
    r = w * 0.42
    pts = [M(u, v) for u, v in rr_pts(w, h, r)]
    with p.flat():
        if glow > 0:
            p.line(pts + [pts[0]], mix(BG2, glow_col, glow), 22)
        p.poly(pts, fill)
        p.line(pts + [pts[0]], mix(fill, WHITE, 0.6), 5)
        p.line([M(-w / 2 + 0.13 * w, -h / 2 + 0.32 * h), M(0, -h / 2 + 0.085 * h)], mix(fill, WHITE, 0.55), 10)
        p.line([M(-w / 2 + 0.13 * w, -h / 2 + 0.49 * h), M(0.2 * w, -h / 2 + 0.13 * h)], mix(fill, WHITE, 0.35), 6)
        if scratch > 0:
            for k, sc_ in enumerate(SCRATCHES):
                q = clamp(scratch * len(SCRATCHES) - k)
                if q <= 0: continue
                seg = [M(a * w, b * h) for a, b in sc_]
                n = max(2, int(round(len(seg) * q + 0.49)))
                p.line(seg[:n], (96, 128, 170), 5)
    hp = M(0, h / 2 - 0.11 * h)
    if hole:
        p.circle(hp[0], hp[1], 9, fill=HOLE_C)
        if ring > 0:
            with p.flat():
                p.circle(hp[0], hp[1], 24 + 7 * math.sin(t * 7), outline=mix(fill, YEL, ring), width=6)
    return hp

# ---------------- scene 1: the hole; three windows ----------------
@V.scene(0, 1)
def hook(p, t, L):
    a1, e1 = L(1)
    out = eio(prog(t, a1 - 0.05, a1 + 0.45))
    if out < 1:
        window_front(p, t, 540, 770, 1 - out, ring=1.0)
        pill(p, 540, 1105, "THIS HOLE", bump(t, 0.3, 0.6, 2.2, 2.4) * (1 - out), bg=YEL, size=34)
        pill(p, 540, 1105, "NOT A CRACK", prog(t, 2.35, 2.6) * (1 - out), bg=RED, fg=WHITE, size=34)
        kl = bump(t, 0.3, 0.6, 99, 100) * (1 - out)
        if kl > 0:
            with p.flat():
                p.line([(540, 1080), (540, 1046)], mix(WALL, INK, kl), 5)
    k = prog(t, a1 + 0.2, a1 + 0.55)
    if k > 0:
        spread = eio(prog(t, a1 + 0.45, a1 + 1.5))
        s = eback(k)
        xs = [lerp(540, x, spread) for x in (300, 540, 780)]
        cols = [P_IN, P_MID, P_OUT]
        hr = bump(t, a1 + 3.3, a1 + 3.6, 99, 100)
        for idx in (2, 1, 0):
            pane(p, xs[idx], 800, 320 * s, 470 * s, cols[idx], hole=(idx == 1), ring=hr, t=t,
                 glow=0.8 * hr if idx == 1 else 0.0)
        for idx, name in enumerate(("INNER", "MIDDLE", "OUTER")):
            pill(p, xs[idx] - 10, 1112, name, prog(t, a1 + 1.5 + idx * 0.25, a1 + 1.8 + idx * 0.25), bg=YEL if idx == 1 and hr > 0.5 else WHITE, size=28)
        pill(p, 540, 470, "3 PANES", bump(t, a1 + 1.0, a1 + 1.3, a1 + 3.1, a1 + 3.3), bg=YEL, size=40)
        pill(p, 540, 470, "THE HOLE IS IN THE MIDDLE ONE", prog(t, a1 + 3.35, a1 + 3.65), bg=YEL, size=32)
    pill(p, 540, TOP, "THAT HOLE ISN'T A CRACK", bump(t, -1, 0, ASK[0] - 0.35, ASK[0] - 0.1), bg=YEL, size=42)
    early_asks(p, t)

# ---------------- scene 2: thin air outside, cabin pushes out ----------------
FC, FR = (600, 790), 250
OUT_PTS = pts_in(80, 5, 70, 1000, 440, 1135, lambda x, y: math.dist((x, y), FC) > FR + 44 and x > 210)
IN_PTS = pts_in(60, 9, FC[0] - FR, FC[0] + FR, FC[1] - FR, FC[1] + 100, lambda x, y: math.dist((x, y), FC) < FR - 26)
WIN_ANG = (20, 160)

def plane_icon(p, x, y, sc, ang):
    c = (x, y)
    R = lambda q: rot((x + q[0] * sc, y + q[1] * sc), c, ang)
    with p.flat():
        p.poly([R(q) for q in ((-30, -2), (-46, -30), (-36, -30), (-14, -4))], WHITE)
        p.line([R((-40, 0)), R((36, 0))], WHITE, 16 * sc)
        p.circle(*R((36, 0)), 8 * sc, fill=WHITE)
        p.poly([R(q) for q in ((-6, 2), (14, 2), (-12, 24), (-22, 24))], (200, 210, 226))

def hull_window(p, a, k=0.0, t=0.0):
    x = FC[0] + (FR + 7) * math.cos(math.radians(a))
    y = FC[1] - (FR + 7) * math.sin(math.radians(a))
    if k > 0:
        with p.flat():
            p.circle(x, y, 30 + 5 * math.sin(t * 8), fill=mix(BG2, YEL, k))
    p.circle(x, y, 20, fill=P_MID)
    p.circle(x, y, 7, fill=GLARE)
    return x, y

@V.scene(2, 3)
def pressure(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    climb = eio(prog(t, a2 - 0.25, a2 + 2.6))
    # altitude track and plane
    with p.flat():
        p.line([(120, 1110), (120, 480)], (70, 92, 124), 6)
        for j in range(7):
            yy = 1110 - j * 105
            p.line([(104, yy), (136, yy)], (70, 92, 124), 4)
    ang = -math.radians(28) * bump(t, a2 - 0.3, a2, a2 + 2.3, a2 + 2.8)
    plane_icon(p, 120, lerp(1100, 500, climb), 1.1, ang)
    pill(p, 205, 1122, "GROUND", bump(t, a2 - 0.4, a2 - 0.1, a2 + 1.3, a2 + 1.6), bg=WHITE, size=24)
    pill(p, 322, 500, "CRUISING HEIGHT", prog(t, a2 + 1.9, a2 + 2.2), bg=YEL, size=26)
    # air outside thins out as it climbs
    air_dots(p, OUT_PTS, t, lerp(80, 17, climb), wob=12, speed=0.9)
    # fuselage cross-section
    p.circle(FC[0], FC[1], FR + 16, fill=HULL)
    with p.flat():
        p.circle(FC[0], FC[1], FR, fill=CABIN)
        fy = FC[1] + 118
        hw = math.sqrt(FR ** 2 - 118 ** 2)
        seg = [(FC[0] + FR * math.cos(a), FC[1] + FR * math.sin(a)) for a in [math.asin(118 / FR) + (math.pi - 2 * math.asin(118 / FR)) * i / 30 for i in range(31)]]
        p.poly(seg, (26, 38, 62))
        p.line([(FC[0] - hw, fy), (FC[0] + hw, fy)], WALL_D, 8)
        for sx_ in (430, 512, 688, 770):
            p.rr([sx_ - 32, fy - 96, sx_ + 32, fy - 6], 12, fill=SEAT)
            p.rr([sx_ - 28, fy - 120, sx_ + 28, fy - 92], 10, fill=SEAT_D)
    kin = bump(t, a3 + 4.4, a3 + 4.7, 99, 100)
    for a in WIN_ANG:
        hull_window(p, a, k=kin, t=t)
    air_dots(p, IN_PTS, t, 60, wob=8, speed=2.4, base=CABIN)
    # the cabin air pushes out on the walls and windows
    kp = prog(t, a3 + 2.6, a3 + 3.0)
    if kp > 0:
        with p.flat():
            for a in (20, 55, 90, 125, 160):
                ca, sa = math.cos(math.radians(a)), -math.sin(math.radians(a))
                g = 10 * math.sin(t * 7 + a)
                r0, r1 = 120, FR - 18 + g
                hot = a in WIN_ANG
                p.arrow((FC[0] + r0 * ca, FC[1] + r0 * sa), (FC[0] + r1 * ca, FC[1] + r1 * sa),
                        mix(CABIN, ORANGE if hot else (255, 190, 130), kp), 12 if hot else 9, 34 if hot else 26)
    pill(p, FC[0], FC[1] - 40, "CABIN AIR", bump(t, a3 - 0.1, a3 + 0.2, a3 + 2.4, a3 + 2.6), bg=WHITE, size=30)
    pill(p, FC[0], FC[1] + 20, "ABOUT 3x", bump(t, a3 + 1.0, a3 + 1.3, a3 + 2.4, a3 + 2.6), bg=YEL, size=34)
    pill(p, 850, 1108, "LESS THAN 1/4", bump(t, a2 + 3.0, a2 + 3.3, a3 + 0.8, a3 + 1.1), bg=YEL, size=30)
    pill(p, 850, 1108, "OUTSIDE", prog(t, a3 + 1.1, a3 + 1.4), bg=WHITE, size=30)
    if top_free(t):
        pill(p, 540, TOP, "THIN AIR OUTSIDE", bump(t, FOLLOW[1], FOLLOW[1] + 0.25, a3 - 0.2, a3), bg=WHITE, size=42)
        pill(p, 540, TOP, "CABIN: ABOUT 3x THE PRESSURE", bump(t, a3, a3 + 0.25, a3 + 2.5, a3 + 2.7), bg=YEL, size=38)
        pill(p, 540, TOP, "PUSHING ON EVERY WINDOW", prog(t, a3 + 2.7, a3 + 2.95), bg=ORANGE, size=40)
    early_asks(p, t)

# ---------------- scene 3: side cut-away of the three panes ----------------
IN_X, IN_Y = (348, 362), (560, 1000)
MID_X, MID_Y = (500, 522), (500, 1060)
HOLE_Y = (993, 1013)
OUT_X, OUT_Y = (690, 720), (500, 1060)
HC = (511, 1003)
CAB_PTS = pts_in(48, 21, 72, 488, 440, 1130, lambda x, y: not (334 < x < 376 and 546 < y < 1014))
GAP_PTS = pts_in(26, 23, 536, 676, 516, 1046)
SKY_PTS = pts_in(9, 25, 756, 990, 470, 1120)

def outer_pane(p, bow, col, crack=0.0, shake=0.0):
    n = 24
    gap = 38 * crack
    def edge(x, v):
        return x + bow * (1 - v * v)
    halves = [(-1.0, -0.06), (0.06, 1.0)] if crack > 0 else [(-1.0, 1.0)]
    ym, hh = (OUT_Y[0] + OUT_Y[1]) / 2, (OUT_Y[1] - OUT_Y[0]) / 2
    for hi, (v0, v1) in enumerate(halves):
        vs = [v0 + (v1 - v0) * i / n for i in range(n + 1)]
        dy = (-gap / 2 if hi == 0 else gap / 2) if crack > 0 else 0
        dx = (shake * (1 if hi == 0 else -1)) if crack > 0 else 0
        left = [(edge(OUT_X[0], v) + dx, ym + v * hh + dy) for v in vs]
        right = [(edge(OUT_X[1], v) + dx, ym + v * hh + dy) for v in vs]
        with p.flat():
            p.poly(left + right[::-1], col)
            p.line(left, mix(col, WHITE, 0.5), 3)
    if crack > 0:
        with p.flat():
            zz = [(OUT_X[0] - 6, ym - 30), (OUT_X[0] + 8, ym - 12), (OUT_X[0] + 20, ym - 26), (OUT_X[1] + 6, ym - 8)]
            for j, (dx, dy) in enumerate(((0, -60), (4, -120), (-2, 70), (3, 130))):
                q = clamp(crack * 1.5 - j * 0.15)
                y0 = ym - 14 if dy < 0 else ym + 14
                p.line([(OUT_X[0] + 14 + bow, y0), (OUT_X[0] + 14 + bow + dx, y0 + dy * q)], WHITE, 5)

def harrow(p, x0, x1, y, col, w=10, head=28):
    p.arrow((x0, y), (x1, y), col, w, head)

@V.scene(4, 6)
def cutaway(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5); a6, e6 = L(6)
    crack = prog(t, a6 + 2.55, a6 + 2.9)
    leak = prog(t, a6 + 2.9, a6 + 5.0)
    gap_vis = lerp(7, 26, eio(prog(t, a4 + 0.6, a4 + 3.6))) - 19 * leak
    # cabin side lining and the inner (scratch) pane
    with p.flat():
        p.rr([330, 430, 380, 548], 12, fill=WALL)
        p.rr([330, 1012, 380, 1130], 12, fill=WALL)
    air_dots(p, CAB_PTS, t, 48, wob=8, speed=2.4)
    air_dots(p, GAP_PTS, t, gap_vis, wob=7, speed=2.4)
    air_dots(p, SKY_PTS, t, 9, wob=12, speed=0.9)
    with p.flat():
        p.rr([IN_X[0], IN_Y[0], IN_X[1], IN_Y[1]], 6, fill=P_IN)
        # frame: seals top and bottom close off the gap; fuselage skin outside
        p.rect([492, 470, 728, 500], fill=SEAL)
        p.rect([492, 1060, 728, 1090], fill=SEAL)
        p.rect([722, 420, 744, 500], fill=HULL)
        p.rect([722, 1060, 744, 1140], fill=HULL)
    # middle pane (with the hole) glows when it's the backup
    g_res = bump(t, a6 - 0.1, a6 + 0.3, a6 + 2.3, a6 + 2.6)
    g_hold = prog(t, a6 + 5.6, a6 + 5.9)
    mbow = 9 * eio(prog(t, a6 + 5.6, a6 + 6.2))
    with p.flat():
        gk = max(g_res, g_hold)
        if gk > 0:
            p.rr([MID_X[0] - 12 + mbow / 2, MID_Y[0], MID_X[1] + 12 + mbow / 2, MID_Y[1]], 10, fill=mix(BG2, GREEN, gk * (0.7 + 0.3 * math.sin(t * 7))))
        for y0, y1 in ((MID_Y[0], HOLE_Y[0]), (HOLE_Y[1], MID_Y[1])):
            n = 16
            vs = [i / n for i in range(n + 1)]
            ym, hh = (MID_Y[0] + MID_Y[1]) / 2, (MID_Y[1] - MID_Y[0]) / 2
            ys = [lerp(y0, y1, v) for v in vs]
            bx = [mbow * (1 - ((y - ym) / hh) ** 2) for y in ys]
            left = [(MID_X[0] + b, y) for b, y in zip(bx, ys)]
            right = [(MID_X[1] + b, y) for b, y in zip(bx, ys)]
            p.poly(left + right[::-1], P_MID)
    # the hole
    kh = bump(t, a4 - 0.2, a4 + 0.2, a5 + 0.4, a5 + 0.8)
    if kh > 0:
        with p.flat():
            p.circle(HC[0], HC[1], 26 + 6 * math.sin(t * 7), outline=mix(BG2, YEL, kh), width=6)
    pill(p, 420, 1068, "HOLE", kh, bg=YEL, size=26)
    # air flowing in through the hole
    kf = bump(t, a4 + 0.3, a4 + 0.7, a4 + 4.4, a4 + 4.9)
    if kf > 0:
        with p.flat():
            path = [(390, 1003), (HC[0], HC[1]), (560, 1003), (600, 930), (606, 700)]
            for k in range(7):
                u = ((t - a4) * 0.32 + k / 7) % 1.0
                x, y = path_point(path, u)
                p.circle(x, y, 9, fill=mix(BG2, YEL, kf * math.sin(math.pi * u)))
    # outer pane: takes the strain, then (rarely) cracks
    strain = prog(t, a5 + 3.0, a5 + 3.5) * (1 - crack)
    obow = 12 * strain * (0.8 + 0.2 * math.sin(t * 6))
    if strain > 0:
        with p.flat():
            p.rr([OUT_X[0] - 12 + obow / 2, OUT_Y[0], OUT_X[1] + 12 + obow / 2, OUT_Y[1]], 10, fill=mix(BG2, ORANGE, strain * (0.6 + 0.3 * math.sin(t * 7))))
    shake = 5 * math.sin(t * 40) * bump(t, a6 + 2.55, a6 + 2.6, a6 + 3.0, a6 + 3.3)
    outer_pane(p, obow, P_OUT, crack=crack, shake=shake)
    # leak out through the crack
    if 0 < leak < 1:
        with p.flat():
            path = [(606, 760), (OUT_X[0] + 10, 775), (800, 760), (990, 700)]
            for k in range(6):
                u = ((t - a6) * 0.45 + k / 6) % 1.0
                x, y = path_point(path, u)
                p.circle(x, y, 8, fill=mix(BG2, AIRC, math.sin(math.pi * u) * math.sin(math.pi * leak)))
    # arrows: same push on both sides of the middle pane
    ks = prog(t, a5 + 0.4, a5 + 0.8) * (1 - prog(t, a6 + 5.3, a6 + 5.6))
    ks_r = ks * (1 - leak)
    with p.flat():
        for y in (640, 780, 920):
            g = 4 * math.sin(t * 6 + y)
            if ks > 0:
                harrow(p, 420 + g, 494, y, mix(BG2, WHITE, ks))
            if ks_r > 0:
                harrow(p, 592 - g, 530, y, mix(BG2, WHITE, ks_r))
        if strain > 0:
            for y in (640, 780, 920):
                g = 6 * math.sin(t * 7 + y)
                harrow(p, 616, 680 + g + obow * 0.8, y, mix(BG2, ORANGE, strain), w=14, head=34)
        kh2 = prog(t, a6 + 5.6, a6 + 5.9)
        if kh2 > 0:
            for y in (640, 780, 920):
                g = 6 * math.sin(t * 7 + y)
                harrow(p, 400, 490 + g + mbow * 0.8, y, mix(BG2, ORANGE, kh2), w=14, head=34)
    tick(p, 606, 610, 36, prog(t, a6 + 6.0, a6 + 6.3))
    pill(p, 606, 680, "HOLDS", prog(t, a6 + 6.1, a6 + 6.4), bg=GREEN, size=28)
    pill(p, 606, 560, "BACKUP", bump(t, a6 + 0.5, a6 + 0.8, a6 + 2.3, a6 + 2.6), bg=GREEN, size=28)
    # labels
    pill(p, 190, 440, "CABIN", prog(t, a4 - 0.3, a4), bg=WHITE, size=26)
    pill(p, 606, 440, "AIR GAP", prog(t, a4 + 2.0, a4 + 2.3), bg=WHITE, size=26)
    pill(p, 870, 440, "OUTSIDE", prog(t, a4 - 0.1, a4 + 0.2), bg=WHITE, size=26)
    pill(p, 355, 1120, "INNER", prog(t, a4, a4 + 0.3), bg=WHITE, size=24)
    pill(p, 511, 1120, "MIDDLE", prog(t, a4 + 0.15, a4 + 0.45), bg=WHITE, size=24)
    pill(p, 705, 1120, "OUTER", prog(t, a4 + 0.3, a4 + 0.6), bg=WHITE, size=24)
    pill(p, 870, 1000, "CRACK", bump(t, a6 + 2.7, a6 + 3.0, a6 + 5.4, a6 + 5.8), bg=RED, fg=WHITE, size=28)
    pill(p, 540, TOP, "THE HOLE LETS CABIN AIR IN", bump(t, a4 - 0.2, a4 + 0.1, a4 + 2.3, a4 + 2.5), bg=WHITE, size=40)
    pill(p, 540, TOP, "...INTO THE GAP", bump(t, a4 + 2.5, a4 + 2.75, a5 - 0.2, a5), bg=YEL, size=44)
    pill(p, 540, TOP, "SAME PUSH ON BOTH SIDES", bump(t, a5, a5 + 0.25, a5 + 3.0, a5 + 3.2), bg=WHITE, size=40)
    pill(p, 540, TOP, "OUTER PANE TAKES THE STRAIN", bump(t, a5 + 3.2, a5 + 3.45, a6 - 0.2, a6), bg=ORANGE, size=38)
    pill(p, 540, TOP, "MIDDLE PANE: IN RESERVE", bump(t, a6, a6 + 0.25, a6 + 2.4, a6 + 2.6), bg=GREEN, size=40)
    pill(p, 540, TOP, "IF THE OUTER ONE CRACKED...", bump(t, a6 + 2.6, a6 + 2.85, a6 + 3.8, a6 + 4.0), bg=WHITE, size=40)
    pill(p, 540, TOP, "EXTREMELY RARE", bump(t, a6 + 4.0, a6 + 4.25, a6 + 5.4, a6 + 5.6), bg=RED, fg=WHITE, size=44)
    pill(p, 540, TOP, "THE MIDDLE PANE HOLDS", prog(t, a6 + 5.6, a6 + 5.85), bg=GREEN, size=42)

# ---------------- scene 4: second job, less fog ----------------
@V.scene(7)
def fog(p, t, L):
    a, e = L(7)
    fogk = 0.85 * eio(prog(t, a - 0.3, a + 1.5)) * (1 - 0.8 * eio(prog(t, a + 2.3, a + 4.6)))
    drops = bump(t, a + 1.8, a + 2.2, a + 4.4, a + 4.9)
    window_front(p, t, 540, 760, 0.96, ring=bump(t, a, a + 0.3, 99, 100), fog=fogk, drops=drops, drops_t0=a + 1.8)
    tick(p, 840, 470, 40, prog(t, a + 4.3, a + 4.6))
    pill(p, 540, 1105, "THE HOLE", bump(t, a + 0.2, a + 0.5, a + 1.7, a + 1.9), bg=YEL, size=32)
    pill(p, 540, 1105, "MOISTURE OUT", bump(t, a + 1.9, a + 2.15, a + 4.1, a + 4.3), bg=BLUE, size=32)
    pill(p, 540, 1105, "LESS FOGGING", prog(t, a + 4.3, a + 4.55), bg=GREEN, size=32)
    pill(p, 540, TOP, "SECOND JOB", bump(t, a - 0.2, a + 0.1, a + 1.7, a + 1.9), bg=YEL, size=46)
    pill(p, 540, TOP, "IT LETS MOISTURE OUT", bump(t, a + 1.9, a + 2.15, a + 4.1, a + 4.3), bg=WHITE, size=42)
    pill(p, 540, TOP, "SO THE WINDOW FOGS LESS", prog(t, a + 4.3, a + 4.55), bg=GREEN, size=40)

# ---------------- scene 5: the scratch pane; acrylic, not glass ----------------
@V.scene(8, 9)
def scratch(p, t, L):
    a8, e8 = L(8); a9, e9 = L(9)
    k = prog(t, a8 - 0.3, a8 + 0.2)
    s = eback(k)
    fwd = eio(prog(t, a8 + 0.2, a8 + 0.9)) * (1 - eio(prog(t, a9 - 0.3, a9 + 0.4)))
    flex = 0.05 * math.sin(t * 5) * bump(t, a9 + 2.6, a9 + 3.0, 99, 100)
    xs = (330 - 50 * fwd, 590, 820)
    cy = 840
    sc_in = 1 + 0.18 * fwd
    hr = bump(t, a8 + 4.8, a8 + 5.1, a9 - 0.3, a9)
    pane(p, xs[2], cy, 280 * s, 420 * s, P_OUT, sx=0.55 + flex, glow=0.8 * hr, glow_col=GREEN)
    pane(p, xs[1], cy, 280 * s, 420 * s, P_MID, sx=0.55 - flex, hole=True, glow=0.8 * hr, glow_col=GREEN)
    gi = bump(t, a8 + 0.2, a8 + 0.5, a8 + 3.0, a8 + 3.4)
    pane(p, xs[0], cy + 20 * fwd, 280 * s * sc_in, 420 * s * sc_in, P_IN, sx=0.55 + flex, glow=0.8 * gi,
         scratch=prog(t, a8 + 1.9, a8 + 3.1) * (1 - prog(t, a9 - 0.3, a9)), t=t)
    # a tap on the inner pane
    kt = bump(t, a8 + 0.5, a8 + 0.6, a8 + 1.5, a8 + 1.8)
    if kt > 0:
        with p.flat():
            for j in range(3):
                u = ((t - a8 - 0.5) * 1.2 + j / 3) % 1.0
                p.circle(xs[0], cy - 40, 20 + 70 * u, outline=mix(P_IN, WHITE, kt * (1 - u)), width=5)
    pill(p, xs[0], 1112, "SCRATCH PANE", bump(t, a8 + 1.7, a8 + 2.0, a9 - 0.3, a9), bg=YEL, size=28)
    tick(p, xs[1], 560, 34, bump(t, a8 + 4.9, a8 + 5.2, a9 - 0.3, a9))
    tick(p, xs[2], 520, 34, bump(t, a8 + 5.1, a8 + 5.4, a9 - 0.3, a9))
    pill(p, 705, 1112, "PROTECTED", bump(t, a8 + 5.0, a8 + 5.3, a9 - 0.3, a9), bg=GREEN, size=28)
    # not glass: acrylic
    kg = bump(t, a9 - 0.1, a9 + 0.3, a9 + 2.2, a9 + 2.5)
    if kg > 0:
        p.text((540, 478), "GLASS", f2("anton", int(96 * eback(kg)) + 1), WHITE)
        cross(p, 540, 478, 66, bump(t, a9 + 0.8, a9 + 0.95, a9 + 2.2, a9 + 2.5), shake_t=t - a9 - 0.8)
    ka = prog(t, a9 + 2.4, a9 + 2.7)
    if ka > 0:
        p.text((540, 478), "ACRYLIC", f2("anton", int(104 * eback(ka)) + 1), YEL)
        for j, x in enumerate(xs):
            tick(p, x, 1112, 30, prog(t, a9 + 3.0 + j * 0.2, a9 + 3.3 + j * 0.2))
    pill(p, 540, TOP, "THE PANE YOU CAN TOUCH?", bump(t, a8 - 0.2, a8 + 0.1, a8 + 1.6, a8 + 1.8), bg=WHITE, size=40)
    pill(p, 540, TOP, "IT HOLDS NOTHING BACK", bump(t, a8 + 3.1, a8 + 3.35, a8 + 4.6, a8 + 4.8), bg=WHITE, size=40)
    pill(p, 540, TOP, "IT PROTECTS THE OTHER TWO", bump(t, a8 + 4.8, a8 + 5.05, a9 - 0.2, a9), bg=GREEN, size=40)
    pill(p, 540, TOP, "ALL THREE PANES", bump(t, a9 + 2.3, a9 + 2.55, 99, 100), bg=WHITE, size=40)

# ---------------- scene 6: window or aisle?; follow ----------------
def seat_top(p, x, y, glow=0.0, t=0.0):
    if glow > 0:
        with p.flat():
            p.rr([x - 86, y - 96, x + 86, y + 106], 30, fill=mix(BG2, YEL, glow * (0.7 + 0.3 * math.sin(t * 8))))
    p.rr([x - 70, y - 80, x + 70, y + 60], 24, fill=SEAT)
    with p.flat():
        p.rr([x - 74, y + 46, x + 74, y + 92], 16, fill=SEAT_D)
        p.rr([x - 84, y - 60, x - 70, y + 50], 6, fill=SEAT_D)
        p.rr([x + 70, y - 60, x + 84, y + 50], 6, fill=SEAT_D)

@V.scene(10, 11)
def outro(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    k0 = prog(t, a10 - 0.3, a10 + 0.1)
    # cabin floor plan: wall with windows on the left, aisle on the right
    with p.flat():
        p.rr([680, 430, 1000, 1140], 20, fill=(40, 52, 76))
        for j in range(9):
            y = 440 + ((j * 90 + t * 60) % 650)
            p.rr([832, y, 848, y + 40], 6, fill=(255, 214, 120))
        p.rr([70, 430, 140, 1140], 18, fill=HULL)
        for y in (520, 790, 1060):
            p.rr([84, y - 50, 126, y + 50], 18, fill=P_MID)
            p.rr([94, y - 34, 108, y + 10], 6, fill=GLARE)
    for y in (520, 1060):
        for x in (250, 420, 590):
            with p.flat():
                p.rr([x - 70, y - 80, x + 70, y + 60], 24, fill=(46, 64, 104))
    gw = bump(t, a10 - 0.1, a10 + 0.2, a10 + 1.1, a10 + 1.4) + 0.6 * bump(t, a10 + 2.4, a10 + 2.6, 99, 100) * (0.5 + 0.5 * math.sin(t * 4))
    ga = bump(t, a10 + 1.0, a10 + 1.3, a10 + 2.1, a10 + 2.4) + 0.6 * bump(t, a10 + 2.4, a10 + 2.6, 99, 100) * (0.5 - 0.5 * math.sin(t * 4))
    for x, g in ((250, gw), (420, 0.0), (590, ga)):
        seat_top(p, x, 790, glow=g, t=t)
    pill(p, 250, 930, "WINDOW", prog(t, a10, a10 + 0.3), bg=YEL, size=30)
    pill(p, 590, 930, "AISLE", prog(t, a10 + 1.1, a10 + 1.4), bg=YEL, size=30)
    q = prog(t, a10 + 1.6, a10 + 1.9)
    if q > 0:
        p.text((420, 790), "?", f2("anton", int(130 * eback(q)) + 1), YEL)
    comment_bubble(p, 840, 640, prog(t, a10 + 3.0, a10 + 3.3), t, sc0=0.5)
    pill(p, 540, TOP, "WINDOW OR AISLE? TELL ME BELOW", bump(t, a10 - 0.2, a10 + 0.05, a11 - 0.15, a11 + 0.05), bg=YEL, size=35)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a11 + 0.05)

@V.sounds
def cues(L):
    s = lambda i, x: L(i)[0] + x
    out = [(0.05, "pop"), (0.3, "pop"), (2.35, "thud"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(s(1, 0.2), "whoosh"), (s(1, 1.0), "pop"), (s(1, 1.5), "pop"), (s(1, 1.75), "pop"), (s(1, 2.0), "pop"), (s(1, 3.35), "ding")]
    out += [(s(2, -0.2), "whoosh"), (s(2, 1.9), "pop"), (s(2, 3.0), "pop"), (s(3, 0.0), "pop"), (s(3, 1.0), "pop"), (s(3, 2.6), "whoosh"), (s(3, 4.4), "pop")]
    out += [(s(4, 0.0), "pop"), (s(4, 0.3), "whoosh"), (s(4, 2.0), "pop"), (s(5, 0.4), "pop"), (s(5, 3.0), "thud"), (s(5, 3.2), "pop")]
    out += [(s(6, 0.0), "ding"), (s(6, 2.55), "thud"), (s(6, 2.6), "pop"), (s(6, 2.9), "whoosh"), (s(6, 4.0), "pop"), (s(6, 5.6), "thud"), (s(6, 6.0), "ding")]
    out += [(s(7, 0.0), "pop"), (s(7, 1.8), "whoosh"), (s(7, 4.3), "ding")]
    out += [(s(8, 0.5), "pop"), (s(8, 1.7), "pop"), (s(8, 1.9), "whoosh"), (s(8, 3.1), "pop"), (s(8, 4.9), "ding")]
    out += [(s(9, 0.0), "pop"), (s(9, 0.8), "thud"), (s(9, 2.4), "pop"), (s(9, 3.0), "ding")]
    out += [(s(10, 0.0), "pop"), (s(10, 1.1), "pop"), (s(10, 1.6), "boing"), (s(10, 3.0), "pop"), (s(11, 0.1), "pop")]
    return out

if __name__ == "__main__":
    V.main()
