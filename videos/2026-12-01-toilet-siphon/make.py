"""Episode 15 (long): How a toilet flush actually works (the siphon). Posts 19:00 on 1 Dec 2026.
    python3 -I videos/2026-12-01-toilet-siphon/make.py tts | stills ... | render videos/2026-12-01-toilet-siphon.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "toilet-siphon", episode=15, title="How does a toilet *flush*?",
    lines=[
        "Many toilets flush by sucking, not pushing.",
        "Pour a bucket of water in fast, and the toilet flushes with no button at all. Pour the same water in slowly, and nothing happens.",
        "The secret is the bend behind the bowl. It climbs up to the water line, then drops down to the drain.",
        "So a slow trickle just spills over the top of the bend, and the water level never rises.",
        "But a sudden rush fills the whole bend at once. Then the water falling down the far side drags the rest of the bowl along behind it. That's a siphon.",
        "And that's the tank's real job: to dump its water into the bowl in one big rush, so the siphon starts.",
        "When the bowl is empty, air gets into the bend. That breaks the siphon, and the flush stops.",
        "Then the bowl refills, and that leftover water has a second job. It plugs the bend, so sewer smells can't come back up.",
        "A Scottish watchmaker, Alexander Cumming, patented that S-shaped bend in seventeen seventy-five.",
        "So be honest. When you flush, where's the lid?",
        "A, down.",
        "B, up.",
        "Or C, what lid?",
        "Comment A, B or C.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Many toilets flush by *sucking*, not *pushing*.",
        "Pour a *bucket* of water in *fast*, and the toilet *flushes* with no button at all. Pour the same water in *slowly*, and *nothing* happens.",
        "The secret is the *bend* behind the bowl. It climbs up to the *water line*, then drops down to the *drain*.",
        "So a slow *trickle* just spills over the top of the bend, and the water level *never rises*.",
        "But a sudden *rush* fills the *whole bend* at once. Then the water falling down the far side *drags* the rest of the bowl along behind it. That's a *siphon*.",
        "And that's the *tank's* real job: to dump its water into the bowl in *one big rush*, so the siphon *starts*.",
        "When the bowl is empty, *air* gets into the bend. That *breaks* the siphon, and the flush *stops*.",
        "Then the bowl *refills*, and that leftover water has a *second job*. It *plugs* the bend, so *sewer smells* can't come back up.",
        "A Scottish *watchmaker*, Alexander *Cumming*, patented that *S-shaped* bend in *1775*.",
        "So be *honest*. When you flush, where's the *lid*?",
        "*A*, down.",
        "*B*, up.",
        "Or *C*, what lid?",
        "Comment *A*, *B* or *C*.",
        "Follow for more everyday *genius*.",
    ],
)

# ---------------- palette ----------------
PORC, PORC_D = (234, 237, 242), (176, 186, 200)
AIR = (30, 47, 74)
WATER, WATER_L = (64, 156, 245), (160, 214, 255)
STINK = (150, 205, 90)
CREAM, CREAM_D = (246, 238, 214), (196, 178, 132)
LID = (176, 198, 232)
CARD = (30, 46, 72)
TOP = 372

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def at(L, i, f):
    a, e = L(i)
    return a + (e - a) * f

# ---------------- pipe geometry ----------------
def catmull(pts, n=8):
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(n):
            s = j / n
            out.append(tuple(0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * s + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * s * s
                                    + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * s ** 3) for c in (0, 1)))
    out.append(tuple(pts[-1]))
    return out

class Pipe:
    def __init__(self, pts, hw):
        self.P = catmull(pts)
        d = [0.0]
        for a, b in zip(self.P, self.P[1:]):
            d.append(d[-1] + math.dist(a, b))
        self.U = [x / d[-1] for x in d]
        self.hw = hw
        self.crest = self.U[min(range(len(self.P)), key=lambda i: self.P[i][1] + (0 if self.U[i] > 0.2 else 1e9))]

    def at(self, u):
        u = clamp(u)
        for i in range(len(self.U) - 1):
            if self.U[i + 1] >= u:
                k = (u - self.U[i]) / max(1e-9, self.U[i + 1] - self.U[i])
                a, b = self.P[i], self.P[i + 1]
                return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        return self.P[-1]

    def centre(self, a, b):
        return [self.at(a)] + [q for q, u in zip(self.P, self.U) if a < u < b] + [self.at(b)]

    def channel(self, a, b, hw=None):
        hw = self.hw if hw is None else hw
        if b - a < 1e-4: return []
        pts = self.centre(a, b)
        Lp, Rp = [], []
        for i, (x, y) in enumerate(pts):
            x0, y0 = pts[max(0, i - 1)]; x1, y1 = pts[min(len(pts) - 1, i + 1)]
            dx, dy = x1 - x0, y1 - y0
            dd = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / dd, dx / dd
            Lp.append((x + nx * hw, y + ny * hw)); Rp.append((x - nx * hw, y - ny * hw))
        return Lp + Rp[::-1]

def clip_below(poly, level):
    """Part of a polygon at or below the water surface (y >= level)."""
    out, n = [], len(poly)
    for i in range(n):
        A, B = poly[i], poly[(i + 1) % n]
        ina, inb = A[1] >= level, B[1] >= level
        if ina: out.append(A)
        if ina != inb:
            k = (level - A[1]) / (B[1] - A[1])
            out.append((A[0] + (B[0] - A[0]) * k, level))
    return out

def surface(poly, level):
    xs = [x for x, y in poly if abs(y - level) < 0.01]
    return (min(xs), max(xs)) if len(xs) >= 2 else None

# The cut-away toilet, drawn at frame scale (ox=0, oy=0, s=1).
TRAP = Pipe([(420, 915), (420, 985), (465, 1025), (535, 1020), (590, 960), (620, 880), (640, 810), (668, 772),
             (705, 760), (742, 772), (765, 810), (775, 880), (778, 1000), (778, 1150)], 32)
BODY = [(130, 585), (670, 585), (690, 565), (845, 565), (845, 1100), (375, 1100), (330, 1000), (250, 860), (150, 680)]
BOWL = [(172, 585), (618, 585), (600, 680), (560, 770), (505, 850), (470, 915), (448, 940), (392, 940), (360, 890),
        (300, 800), (225, 700), (185, 640)]
LEFT_WALL = [(180, 600), (190, 650), (225, 700), (300, 800), (360, 890)]
RIGHT_WALL = [(612, 600), (600, 680), (560, 770), (505, 850), (470, 915)]
L0, LH, LB = 792, 700, 936          # resting water line (the top of the bend), rushed-in level, empty bowl
TANK_FULL, TANK_EMPTY = 458, 548

def toilet(p, t, ox=0.0, oy=0.0, s=1.0, level=L0, head=None, tail=0.0, flow=0.0, rim=0.0, trickle=0.0,
           tank=None, tank_glow=0.0, bend_glow=0.0, seal_glow=0.0, bubbles=0.0, up_k=1.0):
    X = lambda pts: [(ox + x * s, oy + y * s) for x, y in pts]
    w = lambda v: max(1, v * s)
    with p.flat():
        p.rr([ox + 70 * s, oy + 1100 * s, ox + 1010 * s, oy + 1114 * s], 6 * s, fill=SLATE_L)
        p.rect([ox + 736 * s, oy + 1100 * s, ox + 820 * s, oy + 1150 * s], fill=PORC_D)
        if tank is not None:
            p.rr([ox + 680 * s, oy + 425 * s, ox + 965 * s, oy + 575 * s], 18 * s, fill=PORC,
                 outline=YEL if tank_glow > 0 else PORC_D, width=w(4 + 4 * tank_glow))
            p.rr([ox + 698 * s, oy + 443 * s, ox + 947 * s, oy + 557 * s], 10 * s, fill=AIR)
            if tank < 556:
                p.rect([ox + 698 * s, oy + tank * s, ox + 947 * s, oy + 557 * s], fill=WATER)
                p.line([(ox + 700 * s, oy + tank * s), (ox + 945 * s, oy + tank * s)], WATER_L, w(4))
            p.rr([ox + 656 * s, oy + 452 * s, ox + 700 * s, oy + 468 * s], 6 * s, fill=PORC_D)
        p.poly(X(BODY), PORC)
        p.line(X(BODY + [BODY[0]]), PORC_D, w(4))
        p.poly(X(BOWL), AIR)
        ch = TRAP.channel(0, 1)
        p.poly(X(ch), AIR)
        # water
        bw = clip_below(BOWL, level)
        if len(bw) >= 3:
            p.poly(X(bw), WATER)
        up = clip_below(TRAP.channel(0, TRAP.crest), level)
        if len(up) >= 3:
            p.poly(X(up), WATER)
        if head is not None and head > tail + 1e-3:
            p.poly(X(TRAP.channel(tail, head)), WATER)
        for poly in (bw, up):
            sf = surface(poly, level) if len(poly) >= 3 else None
            if sf and sf[1] - sf[0] > 4:
                wob = 3 * math.sin(t * 5)
                p.line(X([(sf[0], level + wob * 0.3), (sf[1], level - wob * 0.3)]), WATER_L, w(5))
        # rim and seat (cut-away: one piece each side)
        for x0, x1 in ((122, 204), (584, 660)):
            p.rr([ox + x0 * s, oy + 568 * s, ox + x1 * s, oy + 598 * s], 10 * s, fill=PORC, outline=PORC_D, width=w(3))
            p.rr([ox + (x0 - 4) * s, oy + 554 * s, ox + (x1 + 4) * s, oy + 568 * s], 6 * s, fill=WHITE, outline=PORC_D, width=w(2))
        # water pouring in from under the rim
        if rim > 0:
            for wall in (LEFT_WALL, RIGHT_WALL):
                pts = [q for q in wall if q[1] < level + 4]
                if len(pts) >= 2:
                    p.line(X(pts), mix(AIR, WATER, rim), w(12))
                    for j in range(3):
                        u = (t * 1.6 + j / 3) % 1.0
                        x, y = path_point(pts, u * 0.999)
                        p.circle(ox + x * s, oy + y * s, w(6) * rim, fill=WATER_L)
        # slow trickle spilling over the top of the bend
        if trickle > 0:
            pts = TRAP.centre(TRAP.crest, 1.0)
            pts = [(x + 14, y) for x, y in pts]
            p.line(X(pts), mix(AIR, WATER, trickle), w(8))
            for j in range(4):
                u = (t * 0.55 + j / 4) % 1.0
                x, y = path_point(pts, u * 0.999)
                p.circle(ox + x * s, oy + y * s, w(5) * trickle, fill=WATER_L)
        # flow inside a running siphon
        if flow > 0 and head is not None:
            for j in range(12):
                u = tail + (head - tail) * ((t * 0.9 + j / 12) % 1.0)
                x, y = TRAP.at(u)
                p.circle(ox + x * s, oy + y * s, w(7) * flow, fill=WATER_L)
            if level < LB - 20:
                mid = (level + LB) / 2
                for j in range(3):
                    r = (40 + j * 34) * s * flow
                    a0 = (t * 420 + j * 120) % 360
                    p.arc([ox + 410 * s - r, oy + mid * s - r * 0.35, ox + 410 * s + r, oy + mid * s + r * 0.35],
                          a0, a0 + 140, WATER_L, w(4))
        # air bubbles chasing the last of the water out
        if bubbles > 0:
            for j in range(6):
                u = clamp(tail - 0.02 - j * 0.03)
                if u <= 0: continue
                x, y = TRAP.at(u)
                r = (10 + 4 * math.sin(t * 9 + j)) * s * bubbles
                p.circle(ox + x * s, oy + y * s, r, outline=WHITE, width=w(3))
        if bend_glow > 0:
            g = TRAP.channel(0, bend_glow)
            if len(g) >= 3:
                p.line(X(g + [g[0]]), YEL, w(6))
        if seal_glow > 0 and len(up) >= 3:
            p.line(X(up + [up[0]]), mix(AIR, YEL, seal_glow), w(6))
            if len(bw) >= 3:
                p.line(X(bw + [bw[0]]), mix(AIR, YEL, seal_glow), w(6))

def flush_state(k):
    """Toilet state for a flush running from k=0 (rush starts) to k=1 (bowl refilled)."""
    if k <= 0: return dict(level=L0)
    if k < 0.22:                                   # a rush of water: level climbs past the top of the bend
        return dict(level=lerp(L0, LH, eo(k / 0.22)), rim=1.0)
    if k < 0.32:                                   # the far side fills: the siphon starts
        return dict(level=LH, head=lerp(TRAP.crest, 1.0, eio((k - 0.22) / 0.1)), tail=0.0, flow=1.0, rim=1.0)
    if k < 0.7:                                    # the falling water drags the bowl down after it
        return dict(level=lerp(LH, LB, eio((k - 0.32) / 0.38)), head=1.0, tail=0.0, flow=1.0, rim=0.5)
    if k < 0.82:                                   # air gets in, the siphon breaks
        return dict(level=LB, head=1.0, tail=eio((k - 0.7) / 0.12), flow=0.6, bubbles=1.0)
    return dict(level=lerp(LB, L0, eo((k - 0.82) / 0.18)), rim=1.0)

# ---------------- small drawings ----------------
def bucket(p, cx, cy, ang, s=1.0, full=1.0, col=ORANGE, w=55, h=65):
    """Bucket rotated by ang degrees about its centre; returns the lip point it pours from."""
    a = math.radians(ang)
    R = lambda x, y: (cx + (x * math.cos(a) - y * math.sin(a)) * s, cy + (x * math.sin(a) + y * math.cos(a)) * s)
    body = [R(-w, -h), R(w, -h), R(w * 0.78, h), R(-w * 0.78, h)]
    if full > 0 and ang < 60:
        lvl = -h + 18
        p.poly([R(-w + 4, lvl), R(w - 4, lvl), R(w * 0.78 - 4, h - 4), R(-w * 0.78 + 4, h - 4)], WATER)
    p.poly(body, col)
    p.line([R(-w - 6, -h), R(w + 6, -h)], mix(col, WHITE, 0.4), max(2, 10 * s))
    p.line([R(-w * 0.82, h * 0.2), R(w * 0.82, h * 0.2)], mix(col, INK, 0.25), max(1, 5 * s))
    return R(w, -h)

def drip(p, x, y0, y1, t, speed=1.4, n=3, s=1.0, k=1.0):
    for j in range(n):
        u = (t * speed + j / n) % 1.0
        y = lerp(y0, y1, u * u)
        r = 9 * s * k
        if r > 0.5:
            p.poly([(x, y - r * 1.8), (x + r * 0.8, y - r * 0.2), (x - r * 0.8, y - r * 0.2)], WATER_L)
            p.circle(x, y, r, fill=WATER_L)
    ph = (t * speed) % (1 / n) * n
    if k > 0:
        rr = lerp(8, 60, ph) * s
        p.ell([x - rr, y1 - rr * 0.25, x + rr, y1 + rr * 0.25], outline=mix(WATER, WATER_L, 1 - ph), width=max(1, 3 * s))

def stink(p, path, t, k, n=4, s=1.0):
    """Wavy sewer-smell squiggles travelling along a path (list of points)."""
    if k <= 0: return
    for j in range(n):
        u = (t * 0.35 + j / n) % 1.0
        x, y = path_point(path, u * 0.999)
        a = 1 - max(0.0, (u - 0.75) / 0.25)
        pts = [(x + 14 * math.sin(t * 6 + i * 1.3 + j) * s, y + (i - 3) * 9 * s) for i in range(7)]
        p.line(pts, mix(AIR, STINK, k * a), max(2, 6 * s))

def clock_face(p, cx, cy, r, ang, col=WHITE, hand=INK, ring=None):
    p.circle(cx, cy, r, fill=col, outline=ring or EDGE, width=max(2, r * 0.07))
    with p.flat():
        for k in range(12):
            a = math.radians(k * 30)
            p.line([(cx + r * 0.78 * math.cos(a), cy + r * 0.78 * math.sin(a)), (cx + r * 0.9 * math.cos(a), cy + r * 0.9 * math.sin(a))], hand, max(1, r * 0.04))
    p.line([(cx, cy), (cx + r * 0.72 * math.cos(ang - math.pi / 2), cy + r * 0.72 * math.sin(ang - math.pi / 2))], RED, max(2, r * 0.05))
    p.line([(cx, cy), (cx + r * 0.45 * math.cos(ang / 12 - math.pi / 2), cy + r * 0.45 * math.sin(ang / 12 - math.pi / 2))], hand, max(2, r * 0.08))
    p.circle(cx, cy, max(2, r * 0.07), fill=hand)

def toilet_icon(p, cx, cy, s, lid, t):
    S_ = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    p.rr([cx + 45 * s, cy - 150 * s, cx + 105 * s, cy - 5 * s], 10 * s, fill=PORC, outline=PORC_D, width=3)
    p.rr([cx + 28 * s, cy - 138 * s, cx + 50 * s, cy - 126 * s], 4 * s, fill=PORC_D)
    p.poly(S_([(-110, 0), (72, 0), (64, 40), (32, 72), (42, 140), (-70, 140), (-56, 72), (-100, 42)]), PORC)
    p.line(S_([(-110, 0), (-100, 42), (-56, 72), (-70, 140), (42, 140), (32, 72), (64, 40), (72, 0)]), PORC_D, 3)
    p.rr([cx - 118 * s, cy - 14 * s, cx + 72 * s, cy + 2 * s], 7 * s, fill=WHITE, outline=PORC_D, width=2)
    if lid == "down":
        p.rr([cx - 120 * s, cy - 32 * s, cx + 72 * s, cy - 14 * s], 8 * s, fill=LID, outline=PORC_D, width=2)
    elif lid == "up":
        p.rr([cx + 26 * s, cy - 196 * s, cx + 44 * s, cy - 14 * s], 8 * s, fill=LID, outline=PORC_D, width=2)
    else:
        for j in range(3):
            sparkle(p, cx + (-70 + j * 60) * s, cy - (80 + 26 * math.sin(t * 3 + j * 2)) * s, 16 * s * (0.6 + 0.4 * math.sin(t * 4 + j)))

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

# ---------------- scene 1: hook, then fast bucket vs slow trickle ----------------
MINI_S = 0.58
MINI = ((-15, 369), (500, 369))          # (ox, oy) of the two small toilets

@V.scene(0, 1)
def bucket_test(p, t, L):
    a1, e1 = L(1)
    f = lambda x: at(L, 1, x)
    # hook: a toilet mid-flush from the very first frame
    out = eio(prog(t, a1 - 0.35, a1 + 0.1))
    if out < 1:
        dx = -1100 * out
        st = flush_state(lerp(0.3, 0.69, prog(t, 0.0, a1 - 0.3)))
        toilet(p, t, ox=dx, tank=TANK_EMPTY - 6, **st)
        k = eback(prog(t, 0.25, 0.6))
        p.arrow((910 + dx, 800), (910 + dx, lerp(800, 1060, k)), YEL, width=12, head=34)
        pill(p, 905 + dx, 740, "SUCK", prog(t, 0.3, 0.6), bg=YEL, size=40)
    pill(p, 540, TOP, "IT SUCKS. IT DOESN'T PUSH.", bump(t, -0.3, 0.0, a1 - 0.3, a1), size=40)
    if out <= 0: return
    slide = 1100 * (1 - out)
    # left: a bucket poured in fast
    ox, oy = MINI[0][0] + slide, MINI[0][1]
    kf = prog(t, f(0.08), f(0.52))
    st = flush_state(kf) if kf > 0 else dict(level=L0)
    toilet(p, t, ox=ox, oy=oy, s=MINI_S, **st)
    tip = eio(prog(t, f(0.02), f(0.08)))
    bx, by = ox + 320 * MINI_S, 575 + 14 * math.sin(t * 2) * (1 - tip)
    lip = bucket(p, bx, by, 115 * tip, s=0.95, full=1 - tip)
    ks = bump(t, f(0.06), f(0.08), f(0.15), f(0.18))
    if ks > 0:
        tx, ty = ox + 380 * MINI_S, oy + 760 * MINI_S
        p.line([lip, ((lip[0] + tx) / 2, lip[1] + 20), (tx, ty)], WATER, max(2, 40 * ks))
        p.line([lip, ((lip[0] + tx) / 2, lip[1] + 20), (tx, ty)], WATER_L, max(1, 12 * ks))
    pill(p, ox + 487 * MINI_S - 50, 1088, "FAST", prog(t, f(0.0), f(0.05)), bg=YEL, size=42)
    tick(p, ox + 487 * MINI_S + 85, 1088, 30, prog(t, f(0.36), f(0.41)))
    # right: the same water, slowly
    ox, oy = MINI[1][0] + slide, MINI[1][1]
    ksl = prog(t, f(0.58), f(0.62))
    toilet(p, t, ox=ox, oy=oy, s=MINI_S, trickle=prog(t, f(0.62), f(0.68)))
    cup_k = eback(prog(t, f(0.52), f(0.57)))
    if cup_k > 0:
        cx, cy = ox + 440 * MINI_S, 580
        lip = bucket(p, cx, cy, 72 * eio(ksl), s=0.8 * cup_k, full=1.0, col=BLUE, w=46, h=56)
        if ksl > 0:
            drip(p, lip[0], lip[1] + 8, oy + L0 * MINI_S, t, speed=1.3, s=1.0, k=ksl)
    pill(p, ox + 487 * MINI_S - 50, 1088, "SLOW", prog(t, f(0.52), f(0.56)), bg=WHITE, size=42)
    cross(p, ox + 487 * MINI_S + 85, 1088, 28, prog(t, f(0.88), f(0.92)), shake_t=t - f(0.88))
    pill(p, 540, TOP, "POUR A BUCKET IN FAST", bump(t, a1 - 0.1, a1 + 0.2, f(0.26), f(0.29)), bg=YEL, size=42)
    pill(p, 540, TOP, "IT FLUSHES. NO BUTTON!", bump(t, f(0.29), f(0.32), f(0.5), f(0.53)), bg=WHITE, size=42)
    follow_badge(p, t, f(0.54), e1 + 0.6)

# ---------------- scene 2: the bend, and a slow trickle ----------------
@V.scene(2, 3)
def the_bend(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    f = lambda x: at(L, 2, x)
    g = lambda x: at(L, 3, x)
    tr = prog(t, g(0.1), g(0.2))
    toilet(p, t, tank=TANK_FULL, bend_glow=eio(prog(t, f(0.05), f(0.3))) * (1 - prog(t, g(0.0), g(0.1))), trickle=tr)
    # water line
    kw = prog(t, f(0.4), f(0.5))
    if kw > 0:
        x1 = lerp(150, 880, eo(kw))
        for x in range(150, int(x1), 36):
            p.line([(x, L0), (min(x + 20, x1), L0)], YEL, 5)
        p.text((370, 752), "WATER LINE", f2("dm", 30), YEL)
    # drop to the drain
    kd = eo(prog(t, f(0.72), f(0.85)))
    if kd > 0:
        p.arrow((915, 830), (915, lerp(830, 1070, kd)), YEL, width=12, head=34)
        p.text((915, 795), "DRAIN", f2("anton", 40), YEL)
    pill(p, 705, 645, "THE BEND", bump(t, f(0.15), f(0.25), g(0.0), g(0.08)), bg=YEL, size=34)
    # a slow trickle from a jug
    kj = eback(prog(t, g(0.0), g(0.1)))
    if kj > 0:
        lip = bucket(p, 452, 470, 70, s=0.7 * kj, full=1.0, col=BLUE, w=46, h=56)
        drip(p, lip[0], lip[1] + 10, L0, t, speed=1.3, s=1.0, k=tr)
    tick(p, 600, 752, 30, prog(t, g(0.68), g(0.74)))
    pill(p, 540, TOP, "THE SECRET: THE BEND", bump(t, a2 - 0.2, a2 + 0.1, f(0.38), f(0.41)), bg=WHITE, size=42)
    pill(p, 540, TOP, "IT CLIMBS TO THE WATER LINE", bump(t, f(0.41), f(0.45), f(0.7), f(0.73)), bg=YEL, size=40)
    pill(p, 540, TOP, "THEN DROPS TO THE DRAIN", bump(t, f(0.73), f(0.77), e2 + 0.05, e2 + 0.25), bg=WHITE, size=40)
    pill(p, 540, TOP, "A TRICKLE JUST SPILLS OVER", bump(t, a3 - 0.1, a3 + 0.2, g(0.6), g(0.63)), bg=WHITE, size=40)
    pill(p, 540, TOP, "THE LEVEL NEVER RISES", prog(t, g(0.63), g(0.67)), bg=YEL, size=42)

# ---------------- scene 3: a sudden rush starts the siphon ----------------
@V.scene(4)
def rush(p, t, L):
    a, e = L(4)
    f = lambda x: at(L, 4, x)
    # rush in (0.0-0.12), far side fills (0.27-0.33), bowl drains (0.33-0.7), then keep running
    if t < f(0.27):
        k = prog(t, f(0.0), f(0.12)) * 0.22
    elif t < f(0.33):
        k = lerp(0.22, 0.32, prog(t, f(0.27), f(0.33)))
    else:
        k = lerp(0.32, 0.69, prog(t, f(0.33), f(0.7)))
    st = flush_state(k)
    tank = lerp(TANK_FULL, TANK_EMPTY, eo(prog(t, a - 0.1, f(0.14))))
    full = prog(t, f(0.12), f(0.16)) * (1 - prog(t, f(0.33), f(0.4)))
    toilet(p, t, tank=tank, bend_glow=1.0 if full > 0 else 0.0, **st)
    # the falling water pulls
    kp = bump(t, f(0.27), f(0.33), e + 0.1, e + 0.3)
    if kp > 0:
        for j in range(3):
            u = (t * 0.8 + j / 3) % 1.0
            y = lerp(820, 1060, u)
            p.arrow((915, y - 40), (915, y + 10), mix(BG2, YEL, kp * (1 - u)), width=12, head=30)
        for j in range(2):
            u = (t * 0.8 + j / 2) % 1.0
            x, y = TRAP.at(lerp(0.05, TRAP.crest, u))
            p.circle(x, y, 10 * kp, fill=YEL)
    pill(p, 705, 645, "BEND FULL", bump(t, f(0.12), f(0.15), f(0.33), f(0.37)), bg=YEL, size=34)
    pill(p, 905, 750, "PULL", bump(t, f(0.33), f(0.36), e + 0.1, e + 0.3), bg=YEL, size=40)
    pill(p, 540, TOP, "A SUDDEN RUSH FILLS THE BEND", bump(t, a - 0.2, a + 0.1, f(0.26), f(0.29)), bg=WHITE, size=38)
    pill(p, 540, TOP, "THE FALLING WATER PULLS", bump(t, f(0.29), f(0.32), f(0.8), f(0.83)), bg=WHITE, size=40)
    pill(p, 540, TOP, "THAT'S A SIPHON", prog(t, f(0.83), f(0.87)), bg=YEL, size=50)

# ---------------- scene 4: the tank's real job ----------------
TK = (230, 450, 850, 930)               # tank close-up: outer box

@V.scene(5)
def tank_job(p, t, L):
    a, e = L(5)
    f = lambda x: at(L, 5, x)
    k0 = eback(prog(t, a - 0.3, a + 0.1))
    x0, y0, x1, y1 = TK
    cx = (x0 + x1) / 2
    sc = k0
    if sc <= 0.02: return
    T = lambda x, y: (cx + (x - cx) * sc, 690 + (y - 690) * sc)
    press = bump(t, f(0.26), f(0.3), f(0.62), f(0.7))
    level = lerp(560, 896, eio(prog(t, f(0.3), f(0.62))))
    # outlet pipe and the rush out of it
    with p.flat():
        p.rect([*T(470, 920), *T(610, 1010)], fill=PORC)
        p.rect([*T(492, 920), *T(588, 1010)], fill=AIR)
    p.rr([*T(x0, y0), *T(x1, y1)], 30 * sc, fill=PORC, outline=YEL if t > f(0.05) else PORC_D, width=6)
    with p.flat():
        p.rr([*T(x0 + 26, y0 + 26), *T(x1 - 26, y1 - 26)], 16 * sc, fill=AIR)
        p.rect([*T(492, 896), *T(588, 934)], fill=AIR)
        if level < y1 - 30:
            wob = 6 * math.sin(t * 4)
            p.poly([T(x0 + 26, level + wob), T(x1 - 26, level - wob), T(x1 - 26, y1 - 26), T(x0 + 26, y1 - 26)], WATER)
            p.line([T(x0 + 28, level + wob), T(x1 - 28, level - wob)], WATER_L, 5)
        # overflow tube and fill valve with float
        p.rect([*T(660, 540), *T(690, 900)], fill=PORC_D)
        p.rect([*T(760, 600), *T(784, 900)], fill=PORC_D)
    fl = min(level, 880)
    p.circle(*T(790, fl - 4), 30 * sc, fill=ORANGE)
    # flapper over the hole in the floor of the tank, lifted by the chain
    hinge = T(470, 900)
    ang = math.radians(-70 * press)
    fx, fy = hinge[0] + 140 * sc * math.cos(ang), hinge[1] + 140 * sc * math.sin(ang)
    p.line([hinge, (fx, fy)], RED, 16 * sc)
    arm_tip = T(470 + 0 * press, 560 - 60 * press)
    p.line([T(x0 - 30, 560), T(330, 560), arm_tip], EDGE, 10 * sc)
    p.rr([*T(x0 - 70, 540), *T(x0 + 10, 580)], 10 * sc, fill=PORC_D)
    for j in range(8):
        q = j / 7
        p.circle(lerp(arm_tip[0], fx, q), lerp(arm_tip[1], fy, q), 5 * sc, fill=EDGE)
    # the rush
    kr = bump(t, f(0.3), f(0.34), f(0.62), f(0.68))
    if kr > 0:
        for j in range(10):
            u = (t * 1.8 + j / 10) % 1.0
            x = cx + (j % 3 - 1) * 26 * sc
            y = lerp(T(0, 860)[1], T(0, 1080)[1], u)
            p.circle(x, y, 11 * kr * sc, fill=WATER_L)
        p.line([T(540, 1012), T(540, 1100)], mix(BG2, WATER, kr), 70 * sc * kr)
        p.arrow(T(540, 1010), T(540, 1110), mix(BG2, WATER_L, kr), width=10, head=30)
    pill(p, cx, 790, "ONE BIG RUSH", bump(t, f(0.36), f(0.4), f(0.78), f(0.82)), bg=YEL, size=46)
    tick(p, 330, 1100, 30, prog(t, f(0.8), f(0.85)))
    pill(p, 600, 1100, "SIPHON STARTS", prog(t, f(0.8), f(0.85)), bg=GREEN, size=40)
    pill(p, 540, TOP, "THE TANK'S REAL JOB", bump(t, a - 0.2, a + 0.1, f(0.3), f(0.34)), bg=WHITE, size=42)
    pill(p, 540, TOP, "DUMP IT ALL AT ONCE", prog(t, f(0.34), f(0.38)), bg=YEL, size=42)

# ---------------- scene 5: air breaks the siphon; the water seal ----------------
SMELL = [(800, 1140), (782, 1000), (778, 880), (765, 812), (742, 776), (705, 764), (668, 776), (648, 800)]

@V.scene(6, 7)
def seal(p, t, L):
    a6, e6 = L(6); a7, e7 = L(7)
    f = lambda x: at(L, 6, x)
    g = lambda x: at(L, 7, x)
    if t < a7 - 0.1:
        if t < f(0.2):
            st = dict(level=lerp(890, LB, prog(t, a6 - 0.3, f(0.2))), head=1.0, tail=0.0, flow=1.0)
        else:
            tl = eio(prog(t, f(0.24), f(0.55)))
            st = dict(level=LB, head=1.0, tail=tl, flow=1.0 - prog(t, f(0.55), f(0.7)), bubbles=1 - prog(t, f(0.55), f(0.62)))
            if tl >= 1: st.pop("head")
        tank = TANK_EMPTY
    else:
        st = dict(level=lerp(LB, L0, eo(prog(t, a7, g(0.18)))), rim=1 - prog(t, g(0.16), g(0.22)))
        tank = lerp(TANK_EMPTY, TANK_FULL, eo(prog(t, a7, g(0.3))))
    toilet(p, t, tank=tank, seal_glow=bump(t, g(0.22), g(0.3), e7 + 0.1, e7 + 0.4), **st)
    cross(p, 705, 655, 34, bump(t, f(0.48), f(0.53), e6 + 0.05, e6 + 0.3), shake_t=t - f(0.48))
    # sewer smells try to climb back up, and stop at the water
    ks = prog(t, g(0.66), g(0.72))
    stink(p, SMELL, t, ks)
    tick(p, 560, 700, 30, prog(t, g(0.84), g(0.89)))
    pill(p, 540, TOP, "BOWL EMPTY: AIR GETS IN", bump(t, a6 - 0.2, a6 + 0.1, f(0.46), f(0.49)), bg=WHITE, size=40)
    pill(p, 540, TOP, "SIPHON BROKEN. FLUSH STOPS.", bump(t, f(0.49), f(0.52), e6 + 0.05, e6 + 0.25), bg=RED, fg=WHITE, size=38)
    pill(p, 540, TOP, "THE BOWL REFILLS", bump(t, a7 - 0.1, a7 + 0.2, g(0.2), g(0.23)), bg=WHITE, size=42)
    pill(p, 540, TOP, "WATER'S SECOND JOB", bump(t, g(0.23), g(0.26), g(0.46), g(0.49)), bg=YEL, size=42)
    pill(p, 540, TOP, "IT PLUGS THE BEND", bump(t, g(0.49), g(0.52), g(0.64), g(0.67)), bg=WHITE, size=42)
    pill(p, 540, TOP, "SEWER SMELLS: BLOCKED", prog(t, g(0.67), g(0.71)), bg=GREEN, size=40)

# ---------------- scene 6: the 1775 patent ----------------
SPIPE = Pipe([(250, 585), (250, 700), (272, 790), (335, 830), (400, 795), (425, 715), (455, 660), (505, 650),
              (540, 690), (548, 790), (548, 880)], 26)
SLEVEL = 742

@V.scene(8)
def patent(p, t, L):
    a, e = L(8)
    f = lambda x: at(L, 8, x)
    k = eback(prog(t, a - 0.3, a + 0.15))
    if k <= 0: return
    yo = 700 * (1 - k)
    p.rr([110, 440 + yo, 970, 1110 + yo], 28, fill=CREAM, outline=CREAM_D, width=6, shadow=True)
    p.text((540, 512 + yo), "PATENT", f2("anton", 64), INK)
    with p.flat():
        p.line([(180, 555 + yo), (900, 555 + yo)], CREAM_D, 4)
        # the S-shaped bend, drawn as on a patent sheet
        draw = eio(prog(t, a, f(0.45)))
        outer = SPIPE.channel(0, max(0.001, draw), hw=34)
        if len(outer) >= 3:
            p.poly([(x, y + yo) for x, y in outer], INK)
            inner = SPIPE.channel(0, max(0.001, draw), hw=24)
            p.poly([(x, y + yo) for x, y in inner], CREAM)
            if draw >= 1:
                lv = SLEVEL + 6 * math.sin(t * 3)
                wtr = clip_below(SPIPE.channel(0.02, SPIPE.crest, hw=24), lv)
                if len(wtr) >= 3:
                    p.poly([(x, y + yo) for x, y in wtr], mix(CREAM, WATER, prog(t, f(0.45), f(0.55))))
    sparkle(p, 335, 900 + yo, 22 * prog(t, f(0.5), f(0.6)) * (0.6 + 0.4 * math.sin(t * 5)))
    # pocket watch
    kw = eback(prog(t, f(0.05), f(0.18)))
    if kw > 0:
        p.arc([700, 520 + yo, 840, 620 + yo], 200, 340, BRASS, 6)
        p.circle(770, 596 + yo, 14 * kw, fill=BRASS)
        clock_face(p, 770, 712 + yo, 104 * kw, t * 2.2, col=WHITE, ring=BRASS)
    pill(p, 780, 872 + yo, "SCOTTISH WATCHMAKER", prog(t, f(0.05), f(0.12)), bg=YEL, size=28)
    if t > f(0.2):
        kk = eback(prog(t, f(0.2), f(0.3)))
        p.text((540, 958 + yo), "ALEXANDER CUMMING", f2("anton", max(8, int(52 * kk))), INK)
    big_number(p, t, f(0.78), 1775, cx=540, cy=1046 + yo, size=96, start=1700, dur=0.6, fill=RED)
    pill(p, 540, TOP, "WHO CAME UP WITH IT?", bump(t, a - 0.2, a + 0.1, f(0.35), f(0.4)), bg=WHITE, size=42)
    pill(p, 540, TOP, "THE S-SHAPED BEND", prog(t, f(0.4), f(0.45)), bg=YEL, size=44)

# ---------------- scene 7: A, B or C ----------------
COLS = (200, 540, 880)
NAMES = (("LID", "DOWN"), ("LID", "UP"), ("WHAT", "LID?"))

@V.scene(9, 14)
def outro(p, t, L):
    a9, _ = L(9); a13, _ = L(13); a14, _ = L(14)
    act = (L(10)[0] - 0.1, L(11)[0] - 0.1, L(12)[0] - 0.1, a13 - 0.1)
    for i, cx in enumerate(COLS):
        k = eo(prog(t, a9 - 0.2 + i * 0.15, a9 + 0.25 + i * 0.15))
        if k <= 0: continue
        yo = lerp(760, 0, k) + math.sin(t * 2.4 + i) * 5
        active = act[i] <= t < act[i + 1]
        p.rr([cx - 150, 440 + yo, cx + 150, 1090 + yo], 30, fill=CARD, outline=YEL if active else SLATE_L, width=8 if active else 3, shadow=True)
        toilet_icon(p, cx, 790 + yo, 1.0, ("down", "up", "none")[i], t)
        p.circle(cx, 520 + yo, 44, fill=YEL)
        p.text((cx, 523 + yo), "ABC"[i], f2("anton", 62), INK)
        for j, w in enumerate(NAMES[i]):
            p.text((cx, 985 + j * 54 + yo), w, f2("anton", 48), WHITE)
    pill(p, 540, TOP, "WHEN YOU FLUSH: WHERE'S THE LID?", bump(t, a9 - 0.3, a9 - 0.05, a13 - 0.2, a13), bg=WHITE, size=34)
    pill(p, 540, TOP, "COMMENT A, B OR C", bump(t, a13 - 0.1, a13 + 0.2, a14 - 0.1, a14 + 0.1), bg=YEL, size=46)
    fk = prog(t, a14 + 0.05, a14 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a14 + 0.05)

@V.sounds
def cues(L):
    f = lambda i, x: at(L, i, x)
    out = [(0.05, "whoosh"), (0.35, "pop")]
    out += [(f(1, 0.0), "pop"), (f(1, 0.06), "whoosh"), (f(1, 0.2), "whoosh"), (f(1, 0.36), "ding"), (f(1, 0.52), "pop"), (f(1, 0.54), "pop"), (f(1, 0.88), "thud")]
    out += [(f(2, 0.15), "pop"), (f(2, 0.4), "pop"), (f(2, 0.72), "whoosh"), (f(3, 0.0), "pop"), (f(3, 0.68), "ding")]
    out += [(f(4, 0.0), "whoosh"), (f(4, 0.12), "pop"), (f(4, 0.3), "whoosh"), (f(4, 0.33), "pop"), (f(4, 0.83), "ding")]
    out += [(f(5, 0.26), "pop"), (f(5, 0.3), "whoosh"), (f(5, 0.36), "pop"), (f(5, 0.8), "ding")]
    out += [(f(6, 0.24), "pop"), (f(6, 0.48), "thud"), (f(7, 0.0), "whoosh"), (f(7, 0.23), "pop"), (f(7, 0.49), "pop"), (f(7, 0.84), "ding")]
    out += [(L(8)[0], "pop"), (f(8, 0.05), "pop"), (f(8, 0.2), "pop"), (f(8, 0.78) + 0.6, "ding")]
    out += [(L(9)[0] - 0.2, "pop"), (L(10)[0], "pop"), (L(11)[0], "pop"), (L(12)[0], "pop"), (L(13)[0], "pop"), (L(14)[0] + 0.1, "pop")]
    return out

if __name__ == "__main__":
    V.main()
