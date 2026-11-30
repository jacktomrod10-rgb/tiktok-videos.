"""Episode 13 (long): Why manhole covers are round.
    python3 -I videos/2026-11-30-manholes/make.py tts | stills ... | render videos/2026-11-30-manholes.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "manholes", episode=13, title="Why are manhole covers *round*?",
    lines=[
        "A round manhole cover can't fall down its own hole.",
        "Turn a square cover on its edge, and it drops straight in, because the hole is wider corner to corner than the lid is side to side.",
        "But a circle is the same width whichever way you turn it, so it always catches on the rim.",
        "And that matters, because a cast iron cover can weigh up to a hundred and thirty-five kilos.",
        "Round has other perks. You never have to line it up to put it back, and you can roll it instead of carrying it.",
        "It's cheaper too. A round cover uses less metal than a square one of the same width.",
        "And the hole underneath is often a round tube, the strongest shape against the earth squeezing in.",
        "A triangle with curved sides, called a Roolo triangle, can't fall in either. But circles are much easier to make.",
        "In the nineteen nineties, Microsoft made this puzzle famous as a job interview question.",
        "So what shape are the covers on your street?",
        "A, round.",
        "B, square.",
        "Or C, something else.",
        "Comment A, B or C.",
        "Follow for more everyday genius.",
    ],
    display=[
        "A *round* manhole cover can't fall down its *own hole*.",
        "Turn a *square* cover on its edge, and it drops *straight in*, because the hole is *wider* corner to corner than the lid is side to side.",
        "But a circle is the *same width* whichever way you turn it, so it always *catches* on the rim.",
        "And that matters, because a *cast iron* cover can weigh up to *135 kilos*.",
        "Round has other *perks*. You never have to *line it up* to put it back, and you can *roll* it instead of carrying it.",
        "It's *cheaper* too. A round cover uses *less metal* than a square one of the same width.",
        "And the hole underneath is often a *round tube*, the *strongest* shape against the earth *squeezing in*.",
        "A triangle with *curved sides*, called a *Reuleaux* triangle, can't fall in either. But circles are much *easier* to make.",
        "In the *1990s*, *Microsoft* made this puzzle famous as a *job interview* question.",
        "So what shape are the covers on *your* street?",
        "*A*, round.",
        "*B*, square.",
        "Or *C*, something else.",
        "Comment *A*, *B* or *C*.",
        "Follow for more everyday *genius*.",
    ],
)



# ---------------- palette ----------------
ROAD, ROAD_L, ROAD_D = (54, 60, 70), (76, 84, 96), (42, 47, 56)
IRON, IRON_D, IRON_L = (98, 106, 120), (60, 66, 78), (146, 156, 172)
FRAME, FRAME_D = (156, 164, 176), (110, 118, 132)
HOLE, HOLE_L = (6, 9, 16), (26, 32, 44)
SHADOW = (26, 30, 38)
SOIL, SOIL_D, SOIL_L = (120, 86, 56), (92, 64, 40), (150, 112, 78)
CONC, CONC_D, CONC_L = (176, 178, 172), (130, 132, 128), (204, 206, 200)
CARD = (30, 46, 72)

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def at(L, i, f):
    """Time at fraction f through spoken line i."""
    a, e = L(i)
    return a + (e - a) * f

# ---------------- shapes (local coordinates, centred on 0,0) ----------------
def xf(pts, cx, cy, rot=0.0, sx=1.0, sy=1.0):
    """Squash (sx, sy), then rotate, then move to (cx, cy)."""
    c, s = math.cos(rot), math.sin(rot)
    return [(cx + x * sx * c - y * sy * s, cy + x * sx * s + y * sy * c) for x, y in pts]

def circ_pts(r, n=72):
    return [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]

def sq_pts(h, n=6):
    rc = h * 0.08
    pts = []
    for qx, qy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ccx, ccy = qx * (h - rc), qy * (h - rc)
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((ccx + rc * math.cos(a), ccy + rc * math.sin(a)))
    return pts

def reul_verts(w):
    R = w / math.sqrt(3)
    return [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in (-90, 30, 150)]

def reul_pts(h, n=24):
    """Reuleaux triangle of width 2h: three arcs, each centred on a corner of an equilateral triangle."""
    w = 2 * h
    V = reul_verts(w)
    pts = []
    for i in range(3):
        c, p1, p2 = V[i], V[(i + 1) % 3], V[(i + 2) % 3]
        a1 = math.atan2(p1[1] - c[1], p1[0] - c[0]); a2 = math.atan2(p2[1] - c[1], p2[0] - c[0])
        d = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n):
            a = a1 + d * k / n
            pts.append((c[0] + w * math.cos(a), c[1] + w * math.sin(a)))
    return pts

SHAPES = {"circle": circ_pts, "square": sq_pts, "reul": reul_pts}

def inside(kind, x, y, h, m):
    """Is (x, y) inside the shape of size h, with margin m?"""
    if kind == "circle": return x * x + y * y <= (h - m) ** 2
    if kind == "square": return abs(x) <= h - m and abs(y) <= h - m
    return all(math.dist((x, y), v) <= 2 * h - m for v in reul_verts(2 * h))

DIAMOND = [(0, -1), (1, 0), (0, 1), (-1, 0)]

def cover(p, kind, cx, cy, h, rot=0.0, sy=1.0, lift=0.0, dark=0.0, sc=1.0, thick=26, col=None):
    """Top-down iron cover. h = radius / half-width. sy < 1 tips it up on its edge (as seen from above).
    lift adds a shadow (it's off the ground). dark 0..1 fades it into the hole."""
    h *= sc
    sy = max(sy, thick * sc / (2 * h))
    pts = SHAPES[kind](h)
    body = mix(col or IRON, HOLE, dark); edge = mix(IRON_D, HOLE, dark); hi = mix(IRON_L, HOLE, dark)
    if lift > 0:
        p.poly(xf(pts, cx + 18 * lift, cy + 26 * lift, rot, 1, sy), SHADOW)
    P = xf(pts, cx, cy, rot, 1, sy)
    p.poly(P, body)
    p.line(P + [P[0]], edge, max(2, 5 * sc))
    if sy > 0.5:
        ring = SHAPES[kind](h * 0.86)
        R = xf(ring, cx, cy, rot, 1, sy)
        p.line(R + [R[0]], edge, max(2, 5 * sc))
        step = max(18, h * 0.2)
        n = int(h / step) + 1
        dsz = step * 0.26
        slot = 0.6 * h
        for i in range(-n - 1, n + 2):
            for j in range(-n - 1, n + 2):
                x, y = i * step + (step / 2 if j % 2 else 0), j * step * 0.75
                if not inside(kind, x, y, h * 0.86, step * 0.42): continue
                if math.hypot(x, y) < h * 0.2: continue
                if abs(y) < step * 0.6 and abs(abs(x) - slot) < step * 0.75: continue
                p.poly(xf([(x + dx * dsz, y + dy * dsz) for dx, dy in DIAMOND], cx, cy, rot, 1, sy), hi)
        p.poly(xf(circ_pts(h * 0.13, 24), cx, cy, rot, 1, sy), edge)
        for sgn in (-1, 1):
            q = [(sgn * slot + dx * step * 0.45, dy * step * 0.16) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            p.poly(xf(q, cx, cy, rot, 1, sy), mix(HOLE, body, 0.25))
    else:
        top = xf([(-h * 0.94, -h * sy * 0.45), (h * 0.94, -h * sy * 0.45)], cx, cy, rot)
        p.line(top, hi, max(2, 5 * sc))
    return P

def frame(p, kind, cx, cy, h, sc=1.0):
    """Top-down iron frame set in the road, with the dark hole in the middle. h = cover size."""
    h *= sc
    f = SHAPES[kind]
    p.poly(xf(f(h * 1.14), cx, cy), FRAME)
    o = xf(f(h * 1.14), cx, cy)
    p.line(o + [o[0]], FRAME_D, 4)
    p.poly(xf(f(h * 1.0), cx, cy), FRAME_D)
    p.poly(xf(f(h * 0.86), cx, cy), HOLE_L)
    p.poly(xf(f(h * 0.76), cx, cy), HOLE)

_SPECK = [((k * 137) % 997 / 997, (k * 389) % 991 / 991, 2 + k % 3) for k in range(140)]

def road(p, box, col=ROAD, speck=ROAD_L, r=36):
    x0, y0, x1, y1 = box
    with p.flat():
        p.rr(box, r, fill=col)
        for u, v, rr in _SPECK:
            p.circle(x0 + 20 + u * (x1 - x0 - 40), y0 + 20 + v * (y1 - y0 - 40), rr, fill=speck)

def dbl_arrow(p, a, b, col, width=9, head=28, k=1.0):
    """Double-headed arrow that grows out from the middle."""
    if k <= 0: return
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    a2 = (lerp(mx, a[0], k), lerp(my, a[1], k)); b2 = (lerp(mx, b[0], k), lerp(my, b[1], k))
    p.arrow((mx, my), a2, col, width=width, head=head)
    p.arrow((mx, my), b2, col, width=width, head=head)

def plus_button(p, cx, cy, k, t, t0):
    if k <= 0: return
    r = 40 * eback(clamp(k))
    p.circle(cx, cy, r, fill=RED)
    p.line([(cx - r * .45, cy), (cx + r * .45, cy)], fill=WHITE, width=10)
    p.line([(cx, cy - r * .45), (cx, cy + r * .45)], fill=WHITE, width=10)
    if t > t0 + 0.4:
        u = (t - t0 - 0.4) % 1.1 / 1.1
        p.circle(cx, cy, lerp(44, 70, u), outline=YEL, width=7 * (1 - u) + 1)

def follow_badge(p, t, t0, t1, y=372):
    """On-screen follow ask (no spoken line), shown by the 10-second mark."""
    k = bump(t, t0, t0 + 0.3, t1 - 0.25, t1)
    pill(p, 575, y, "FOLLOW FOR 1 EVERYDAY GENIUS A DAY", k, bg=WHITE, size=36)
    plus_button(p, 112, y, k, t, t0)

def glints(p, P_ends, t, k=1.0):
    for j, (x, y) in enumerate(P_ends):
        sparkle(p, x, y, 22 * k * (0.65 + 0.35 * math.sin(t * 9 + j * 2)), fill=YEL)

TOP = 372

# ---------------- scene 1: round can't fall in, square can ----------------
CX, CY = 540, 730
RC, HS = 240, 215
THIN = 0.06

@V.scene(0, 2)
def falls(p, t, L):
    a1, e1 = L(1); a2, e2 = L(2)
    f = lambda x: at(L, 1, x)
    g = lambda x: at(L, 2, x)
    sw1 = eio(prog(t, a1 - 0.35, a1 + 0.25))
    sw2 = eio(prog(t, a2 - 0.3, a2 + 0.3))
    road(p, [80, 420, 1000, 1150])
    # --- the hook: a round cover tips up and spins, but stays on the rim
    if t < a1 + 0.3:
        x = CX - 1100 * sw1
        tip = eio(prog(t, 0.25, 0.85))
        rot = math.radians(-15) + math.pi * 1.1 * eio(prog(t, 0.8, 3.4))
        frame(p, "circle", x, CY, RC)
        cover(p, "circle", x, CY, RC, rot=rot, sy=lerp(1, THIN, tip), lift=tip)
        if t > 0.9:
            ends = xf([(-RC + 8, 0), (RC - 8, 0)], x, CY, rot)
            glints(p, ends, t, prog(t, 0.9, 1.1))
        tick(p, 880 - 1100 * sw1, 490, 46, prog(t, 2.2, 2.5))
    pill(p, 540, TOP, "IT CAN'T FALL IN", bump(t, -0.3, 0.0, a1 - 0.3, a1), size=46)
    # --- a square cover turned on its edge drops in along the diagonal
    if a1 - 0.4 < t < a2 + 0.35:
        x = CX + 1100 * (1 - sw1) - 1100 * sw2
        frame(p, "square", x, CY, HS)
        tip = eio(prog(t, f(0.05), f(0.17)))
        rot = math.radians(45) * eio(prog(t, f(0.2), f(0.29)))
        drop = eio(prog(t, f(0.3), f(0.4)))
        cover(p, "square", x, CY, HS, rot=rot, sy=lerp(1, THIN, tip), lift=tip * (1 - drop), sc=lerp(1, 0.55, drop), dark=0.85 * drop)
        cross(p, x + 330, 500, 46, prog(t, f(0.38), f(0.43)), shake_t=t - f(0.38))
        hh = HS * 0.86
        kd = eo(prog(t, f(0.5), f(0.6)))
        if kd > 0:
            for cxn, cyn in ((-hh, -hh), (hh, hh)):
                p.circle(x + cxn, CY + cyn, 13 * kd, fill=ORANGE)
        dbl_arrow(p, (x - hh + 14, CY - hh + 14), (x + hh - 14, CY + hh - 14), ORANGE, width=10, head=30, k=kd)
        kl = eback(prog(t, f(0.75), f(0.82)))
        if kl > 0:
            # the lid's side, laid next to the diagonal: visibly shorter
            d = HS * 0.7071 * kl
            ox, oy = -40, 40
            p.line([(x - d + ox, CY - d + oy), (x + d + ox, CY + d + oy)], YEL, 20)
            for sg in (-1, 1):
                ex, ey = x + sg * d + ox, CY + sg * d + oy
                p.line([(ex - 20, ey + 20), (ex + 20, ey - 20)], YEL, 9)
    pill(p, 540, TOP, "A SQUARE COVER", bump(t, a1 - 0.1, a1 + 0.2, f(0.47), f(0.5)), bg=WHITE, size=46)
    pill(p, 540, 1075, "IT DROPS STRAIGHT IN", bump(t, f(0.37), f(0.41), f(0.48), f(0.51)), bg=RED, fg=WHITE, size=44)
    pill(p, 540, 1045, "HOLE: CORNER TO CORNER", bump(t, f(0.53), f(0.57), e1 + 0.05, e1 + 0.25), bg=ORANGE, size=40)
    pill(p, 540, 1115, "LID: SIDE TO SIDE", bump(t, f(0.77), f(0.81), e1 + 0.05, e1 + 0.25), bg=YEL, size=40)
    follow_badge(p, t, f(0.53), a2 + 0.35)
    # --- a circle is the same width every way, so it always catches
    if t > a2 - 0.35:
        x = CX + 1100 * (1 - sw2)
        rot = (t - a2) * 1.15
        tip = eio(prog(t, g(0.55), g(0.66)))
        frame(p, "circle", x, CY, RC)
        cover(p, "circle", x, CY, RC, rot=rot, sy=lerp(1, THIN, tip), lift=lerp(0.6, 1.0, tip))
        ka = eo(prog(t, g(0.08), g(0.18))) * (1 - prog(t, g(0.53), g(0.57)))
        if ka > 0:
            e_ = xf([(-RC + 20, 0), (RC - 20, 0)], x, CY, rot)
            dbl_arrow(p, e_[0], e_[1], YEL, width=11, head=32, k=ka)
        if t > g(0.64):
            ends = xf([(-RC + 8, 0), (RC - 8, 0)], x, CY, rot)
            glints(p, ends, t, prog(t, g(0.64), g(0.7)))
        tick(p, 880, 490, 46, prog(t, g(0.84), g(0.9)))
    pill(p, 540, TOP, "A ROUND COVER", prog(t, a2 + 0.35, a2 + 0.65), bg=WHITE, size=46)
    pill(p, 540, 1080, "SAME WIDTH EVERY WAY", bump(t, g(0.12), g(0.16), g(0.6), g(0.63)), bg=YEL, size=44)
    pill(p, 540, 1080, "ALWAYS CATCHES ON THE RIM", prog(t, g(0.66), g(0.7)), bg=GREEN, size=42)

# ---------------- scene 2: it's heavy ----------------
def side_cover(p, cx, cy, w=460, h=60):
    p.rr([cx - w / 2 + 26, cy + h / 2 - 6, cx + w / 2 - 26, cy + h / 2 + 14], 6, fill=IRON_D)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 14, fill=IRON, outline=IRON_L, width=3)
    with p.flat():
        p.line([(cx - w / 2 + 20, cy - h / 2 + 10), (cx + w / 2 - 20, cy - h / 2 + 10)], IRON_L, 6)
        n = int(w / 44)
        for k in range(n):
            bx = cx - w / 2 + 30 + k * (w - 60) / max(1, n - 1)
            p.rr([bx - 9, cy - h / 2 - 7, bx + 9, cy - h / 2 + 1], 3, fill=IRON_L)

@V.scene(3)
def heavy(p, t, L):
    a, e = L(3)
    f = lambda x: at(L, 3, x)
    k0 = eback(prog(t, a - 0.3, a + 0.1))
    land = f(0.43)
    q = prog(t, f(0.3), land)
    cy = lerp(560, 858, q * q)
    if t > land:
        cy = 858 - 22 * math.exp(-(t - land) * 7) * abs(math.sin((t - land) * 16))
    cxv = lerp(-420, 540, eo(prog(t, a - 0.3, a + 0.35)))
    # scale
    sy0 = 1150 - 260 * k0
    p.rr([300, sy0 + 50, 780, sy0 + 230], 30, fill=(64, 100, 156), outline=(44, 72, 116), width=4)
    p.rr([250, sy0 + 20, 830, sy0 + 52], 12, fill=EDGE)
    dcx, dcy = 540, sy0 + 145
    p.circle(dcx, dcy, 64, fill=WHITE, outline=EDGE, width=4)
    with p.flat():
        for k in range(9):
            ang = math.radians(-210 + k * 30)
            p.line([(dcx + 50 * math.cos(ang), dcy + 50 * math.sin(ang)), (dcx + 58 * math.cos(ang), dcy + 58 * math.sin(ang))], INK, 3)
    kneedle = 0.0
    if t > land:
        u = t - land
        kneedle = 1 - math.exp(-u * 5) * math.cos(u * 14)
    ang = math.radians(-210 + 220 * clamp(kneedle, 0, 1.08))
    p.line([(dcx, dcy), (dcx + 46 * math.cos(ang), dcy + 46 * math.sin(ang))], RED, 6)
    p.circle(dcx, dcy, 8, fill=INK)
    side_cover(p, cxv, cy, w=540, h=76)
    pill(p, 540, TOP, "WHY IT MATTERS", bump(t, a - 0.2, a + 0.1, f(0.28), f(0.31)), bg=WHITE, size=46)
    pill(p, 540, TOP, "CAST IRON", prog(t, f(0.31), f(0.35)), bg=YEL, size=46)
    ku = prog(t, f(0.56), f(0.6))
    if ku > 0:
        p.text((540, 470), "UP TO", f2("anton", max(8, int(60 * eback(ku)))), MUTED)
    big_number(p, t, f(0.6), 135, cx=540, cy=610, size=230, start=0, dur=1.3, fmt="{} KG")
    if t > f(0.6) + 1.3:
        for j, (sx, sy_) in enumerate(((190, 560), (890, 640))):
            sparkle(p, sx, sy_, 24 * (0.5 + 0.5 * math.sin(t * 4 + j * 2)))

# ---------------- scene 3: no lining up, it rolls, and less metal ----------------
@V.scene(4, 5)
def perks(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5)
    f = lambda x: at(L, 4, x)
    g = lambda x: at(L, 5, x)
    # A: drop it back in at any angle
    outA = eio(prog(t, f(0.62), f(0.69)))
    if outA < 1:
        dx = -1100 * outA
        k0 = eback(prog(t, a4 - 0.3, a4 + 0.15))
        hx, hy, hh = 540 + dx, 700, 175
        road(p, [130 + dx, 430, 950 + dx, 980])
        frame(p, "circle", hx, hy, hh, sc=k0)
        fall = eio(prog(t, f(0.46), f(0.56)))
        tr = min(t, f(0.56)) - a4              # spins while hovering, then stops where it lands
        rot = 2.2 * math.sin(tr * 1.3) + tr * 0.8
        cover(p, "circle", hx, hy - 30 * (1 - fall), hh, rot=rot, sc=k0 * lerp(1.22, 1.0, fall), lift=1.6 * (1 - fall))
        tick(p, 860 + dx, 480, 44, prog(t, f(0.56), f(0.6)))
        pill(p, 540 + dx, 1045, "ANY ANGLE FITS", prog(t, f(0.53), f(0.57)), bg=GREEN, size=44)
    pill(p, 540, TOP, "MORE PERKS", bump(t, a4 - 0.2, a4 + 0.1, f(0.27), f(0.3)), bg=WHITE, size=46)
    pill(p, 540, TOP, "NO LINING UP", bump(t, f(0.3), f(0.34), f(0.62), f(0.65)), bg=YEL, size=46)
    # B: roll it
    if f(0.62) < t < g(0.15):
        kg = eo(prog(t, f(0.62), f(0.69)))
        gy = lerp(1300, 1000, kg)
        road(p, [60, gy, 1020, gy + 90], r=14)
        r = 170
        x = lerp(-220, 560, eo(prog(t, f(0.66), f(0.94))))
        x = lerp(x, 1320, eio(prog(t, a5 - 0.35, a5 + 0.35)))
        moving = prog(t, f(0.66), f(0.92)) < 1 or t > a5 - 0.35
        if moving and x > -150:
            for j in range(4):
                yy = gy - r + (j - 1.5) * 70
                p.line([(x - r - 30 - 120, yy), (x - r - 30 - 40 - j * 10, yy)], mix(BG2, WHITE, 0.45), 8)
        cover(p, "circle", x, gy - r, r, rot=x / r)
        pill(p, 540, TOP, "ROLL IT, DON'T CARRY IT", bump(t, f(0.66), f(0.7), e4 + 0.05, e4 + 0.25), bg=YEL, size=44)
    # C: less metal than a square of the same width
    if t > a5 - 0.2:
        k = eback(prog(t, a5 - 0.2, a5 + 0.2))
        cx, cy, h = 540, 700, 210 * k
        if h > 4:
            cover(p, "circle", cx, cy, h)
            red = prog(t, g(0.42), g(0.5))
            fly = eio(prog(t, g(0.55), g(0.75)))
            col = mix(mix(IRON_L, IRON, 0.3), RED, red)
            for qx, qy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
                # the corner the circle doesn't use: square corner, then back along the circle's edge
                piece = [(qx * h, qy * h), (0, qy * h)] + [(qx * h * math.cos(math.radians(90 - 90 * j / 12)), qy * h * math.sin(math.radians(90 - 90 * j / 12))) for j in range(13)]
                ox, oy = qx * 190 * fly, qy * 190 * fly
                s_ = 1 - 0.5 * fly
                pc = (qx * h * 0.8, qy * h * 0.8)
                pts = [(pc[0] + (px - pc[0]) * s_ + ox + cx, pc[1] + (py - pc[1]) * s_ + oy + cy) for px, py in piece]
                if fly < 0.98:
                    p.poly(pts, col)
            sq = xf([(-h, -h), (h, -h), (h, h), (-h, h)], cx, cy)
            if fly < 0.5:
                p.line(sq + [sq[0]], mix(IRON_D, RED, red), 5)
            else:                                   # ghost of the square it replaced
                p.line(sq + [sq[0]], mix(BG2, MUTED, 0.5 * prog(fly, 0.5, 1.0)), 4)
            kw = eo(prog(t, g(0.78), g(0.88)))
            dbl_arrow(p, (cx - h, cy + h + 50), (cx + h, cy + h + 50), YEL, width=10, head=30, k=kw)
            if kw > 0:
                for sg in (-1, 1):
                    p.line([(cx + sg * h, cy + h + 22), (cx + sg * h, cy + h + 78)], YEL, 6)
        pill(p, 540, TOP, "IT'S CHEAPER", bump(t, a5 - 0.1, a5 + 0.2, g(0.3), g(0.33)), bg=GREEN, size=46)
        pill(p, 540, TOP, "LESS METAL", prog(t, g(0.36), g(0.4)), bg=YEL, size=46)
        pill(p, 540, 1080, "SAME WIDTH", prog(t, g(0.8), g(0.84)), bg=WHITE, size=44)

# ---------------- scene 4: the round tube underneath ----------------
_STONES = [((k * 211) % 983 / 983, (k * 467) % 977 / 977, 5 + k % 4) for k in range(46)]

def soil(p, box):
    x0, y0, x1, y1 = box
    with p.flat():
        p.rr(box, 28, fill=SOIL)
        for u, v, rr in _STONES:
            p.ell([x0 + 24 + u * (x1 - x0 - 48) - rr * 1.4, y0 + 24 + v * (y1 - y0 - 48) - rr,
                   x0 + 24 + u * (x1 - x0 - 48) + rr * 1.4, y0 + 24 + v * (y1 - y0 - 48) + rr], fill=SOIL_D if u > 0.5 else SOIL_L)

@V.scene(6)
def tube(p, t, L):
    a, e = L(6)
    f = lambda x: at(L, 6, x)
    inA = eo(prog(t, a - 0.3, a + 0.2))
    outA = eio(prog(t, f(0.45), f(0.53)))
    if outA < 1:
        dy = lerp(500, 0, inA) - 900 * outA
        soil(p, [90, 470 + dy, 990, 1120 + dy])
        road(p, [80, 418 + dy, 1000, 478 + dy], r=10)
        with p.flat():
            p.rect([360, 470 + dy, 720, 1120 + dy], fill=CONC)
            p.rect([392, 470 + dy, 688, 1120 + dy], fill=HOLE_L)
            p.rect([420, 470 + dy, 660, 1120 + dy], fill=HOLE)
            for j in range(7):
                yy = 540 + j * 85 + dy
                p.ell([392, yy - 16, 688, yy + 16], outline=mix(HOLE_L, CONC_D, 0.5), width=3)
            p.line([(470, 480 + dy), (470, 1110 + dy)], CONC_D, 8)
            p.line([(610, 480 + dy), (610, 1110 + dy)], CONC_D, 8)
            for j in range(8):
                yy = 520 + j * 78 + dy
                p.line([(470, yy), (610, yy)], CONC_D, 7)
        side_cover(p, 540, 404 + dy, w=380, h=44)
        kt = prog(t, f(0.24), f(0.28))
        if kt > 0:
            p.arrow((850, 700 + dy), (735, 760 + dy), YEL, width=9, head=28)
        pill(p, 850, 640 + dy, "ROUND TUBE", kt, bg=YEL, size=40)
    # B: from above, the earth presses in on all sides
    if outA > 0:
        dy = 900 * (1 - outA)
        soil(p, [90, 440 + dy, 990, 1120 + dy])
        cx, cy = 540, 780 + dy
        press = eo(prog(t, f(0.68), f(0.78)))
        for k in range(12):
            ang = 2 * math.pi * k / 12 + math.pi / 12
            wob = 16 * math.sin(t * 5 + k * 0.5) * press
            r0, r1 = 330 + wob, 250 + wob * 0.5
            if press > 0:
                p.arrow((cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)), (cx + lerp(r0, r1, press) * math.cos(ang), cy + lerp(r0, r1, press) * math.sin(ang)), ORANGE, width=12, head=30)
        glow = 0.5 + 0.5 * pulse(t, 0.6)
        p.circle(cx, cy, 214, fill=CONC, outline=mix(CONC_D, YEL, glow * prog(t, f(0.76), f(0.82))), width=8)
        p.circle(cx, cy, 172, fill=HOLE_L)
        p.circle(cx, cy, 150, fill=HOLE)
        tick(p, cx, cy, 52, prog(t, f(0.88), f(0.93)))
    pill(p, 540, TOP, "THE HOLE UNDERNEATH", bump(t, a - 0.2, a + 0.1, f(0.45), f(0.5)), bg=WHITE, size=44)
    pill(p, 540, TOP, "THE STRONGEST SHAPE", prog(t, f(0.52), f(0.56)), bg=GREEN, size=44)
    pill(p, 540, 1080, "EARTH SQUEEZING IN", prog(t, f(0.75), f(0.79)), bg=ORANGE, size=42)

# ---------------- scene 5: the curved triangle ----------------
@V.scene(7)
def reuleaux(p, t, L):
    a, e = L(7)
    f = lambda x: at(L, 7, x)
    k0 = eback(prog(t, a - 0.3, a + 0.2))
    mv = eio(prog(t, f(0.6), f(0.7)))
    h = 190
    rot = (t - a) * 0.9
    pts = xf(reul_pts(h), 0, 0, rot)
    miny = min(y for x, y in pts)
    ytop = 520
    cx = lerp(540, 300, mv)
    cy = lerp(ytop - miny, 740, mv)
    sc = k0 * lerp(1.0, 0.62, mv)
    kc = bump(t, f(0.43), f(0.48), f(0.6), f(0.64))
    if kc > 0:
        for yy in (ytop - 6, ytop + 2 * h + 6):
            p.line([(540 - 360 * kc, yy), (540 + 360 * kc, yy)], YEL, 9)
    if sc > 0.02:
        cover(p, "reul", cx, cy, h, rot=rot, sc=sc)
    if kc > 0.5:
        for xx in (210, 870):
            dbl_arrow(p, (xx, ytop + 14), (xx, ytop + 2 * h - 14), YEL, width=8, head=24)
    kcirc = eback(prog(t, f(0.66), f(0.74)))
    if kcirc > 0:
        cover(p, "circle", 780, 740, 125 * kcirc, rot=rot)
        tick(p, 890, 600, 44, prog(t, f(0.82), f(0.88)))
    pill(p, 540, TOP, "A TRIANGLE WITH CURVED SIDES", bump(t, a - 0.2, a + 0.1, f(0.22), f(0.25)), bg=WHITE, size=40)
    pill(p, 540, TOP, "A REULEAUX TRIANGLE", bump(t, f(0.25), f(0.29), f(0.42), f(0.45)), bg=YEL, size=44)
    pill(p, 540, TOP, "IT CAN'T FALL IN EITHER", bump(t, f(0.45), f(0.49), f(0.6), f(0.63)), bg=GREEN, size=44)
    pill(p, 540, 1080, "SAME WIDTH EVERY WAY", bump(t, f(0.47), f(0.51), f(0.6), f(0.63)), bg=YEL, size=42)
    pill(p, 540, TOP, "BUT CIRCLES ARE EASIER TO MAKE", prog(t, f(0.66), f(0.7)), bg=WHITE, size=40)
    pill(p, 300, 1000, "HARDER", prog(t, f(0.74), f(0.78)), bg=SLATE_L, fg=WHITE, size=38)
    pill(p, 780, 1000, "EASIER", prog(t, f(0.82), f(0.86)), bg=GREEN, size=38)

# ---------------- scene 6: the famous interview question ----------------
@V.scene(8)
def interview(p, t, L):
    a, e = L(8)
    f = lambda x: at(L, 8, x)
    big_number(p, t, a - 0.1, 1990, cx=540, cy=505, size=190, start=1970, dur=0.8, fmt="{}s")
    kc = eback(prog(t, f(0.28), f(0.38)))
    if kc > 0:
        w, hh = 370 * kc, 190 * kc
        cy = 820 + math.sin(t * 1.8) * 6
        p.rr([540 - w, cy - hh, 540 + w, cy + hh], 34 * kc, fill=WHITE, shadow=True)
        p.text((540, cy - hh + 52 * kc), "INTERVIEW QUESTION", f2("dm", max(8, int(32 * kc))), (110, 120, 136))
        for j, row in enumerate(("WHY ARE MANHOLE", "COVERS ROUND?")):
            p.text((540, cy - 34 * kc + j * 100 * kc), row, f2("anton", max(8, int(78 * kc))), INK)
    for j, (qx, qy, ph) in enumerate(((100, 640, 0.0), (980, 700, 1.4), (110, 1060, 2.6), (975, 1050, 3.7))):
        kq = prog(t, f(0.5) + j * 0.12, f(0.56) + j * 0.12)
        if kq > 0:
            p.text((qx, qy + math.sin(t * 3 + ph) * 12), "?", f2("anton", max(8, int(96 * eback(kq)))), YEL)
    pill(p, 540, TOP, "MICROSOFT MADE IT FAMOUS", prog(t, f(0.22), f(0.26)), bg=WHITE, size=42)
    pill(p, 540, 1105, "A FAMOUS JOB INTERVIEW PUZZLE", prog(t, f(0.62), f(0.66)), bg=YEL, size=38)

# ---------------- scene 7: A, B or C ----------------
COLS = (200, 540, 880)
NAMES = ("ROUND", "SQUARE", "OTHER")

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
        cy = 770 + yo
        spin = (t - a9) * (0.9 if active else 0.25)
        if i == 0:
            frame(p, "circle", cx, cy, 96)
            cover(p, "circle", cx, cy, 96, rot=spin)
        elif i == 1:
            frame(p, "square", cx, cy, 88)
            cover(p, "square", cx, cy, 88)
        else:
            cover(p, "reul", cx, cy + 6, 100, rot=spin)
            p.text((cx, cy + 8), "?", f2("anton", 110), YEL)
        p.circle(cx, 520 + yo, 44, fill=YEL)
        p.text((cx, 523 + yo), "ABC"[i], f2("anton", 62), INK)
        p.text((cx, 1010 + yo), NAMES[i], f2("anton", 54), WHITE)
    pill(p, 540, TOP, "WHAT SHAPE IS ON YOUR STREET?", bump(t, a9 - 0.3, a9 - 0.05, a13 - 0.2, a13), bg=WHITE, size=40)
    pill(p, 540, TOP, "COMMENT A, B OR C", bump(t, a13 - 0.1, a13 + 0.2, a14 - 0.1, a14 + 0.1), bg=YEL, size=46)
    fk = prog(t, a14 + 0.05, a14 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a14 + 0.05)

@V.sounds
def cues(L):
    f = lambda i, x: at(L, i, x)
    out = [(0.05, "pop"), (0.3, "whoosh"), (1.0, "ding"), (2.2, "ding")]
    out += [(L(1)[0], "pop"), (f(1, 0.05), "whoosh"), (f(1, 0.2), "whoosh"), (f(1, 0.38), "thud"), (f(1, 0.53), "pop"), (f(1, 0.77), "pop")]
    out += [(f(1, 0.53), "boing")]
    out += [(f(2, 0.12), "pop"), (f(2, 0.55), "whoosh"), (f(2, 0.66), "ding"), (f(2, 0.84), "ding")]
    out += [(f(3, 0.31), "whoosh"), (f(3, 0.43), "thud"), (f(3, 0.6) + 1.3, "ding")]
    out += [(f(4, 0.3), "pop"), (f(4, 0.56), "thud"), (f(4, 0.56) + 0.05, "ding"), (f(4, 0.66), "whoosh"), (f(4, 0.68), "pop")]
    out += [(L(5)[0], "pop"), (f(5, 0.42), "boing"), (f(5, 0.55), "whoosh"), (f(5, 0.8), "pop")]
    out += [(f(6, 0.24), "pop"), (f(6, 0.68), "thud"), (f(6, 0.88), "ding")]
    out += [(L(7)[0], "pop"), (f(7, 0.25), "pop"), (f(7, 0.43), "whoosh"), (f(7, 0.66), "pop"), (f(7, 0.82), "ding")]
    out += [(L(8)[0] + 0.7, "ding"), (f(8, 0.28), "pop"), (f(8, 0.5), "boing")]
    out += [(L(9)[0] - 0.2, "pop"), (L(10)[0], "pop"), (L(11)[0], "pop"), (L(12)[0], "pop"), (L(13)[0], "pop"), (L(14)[0] + 0.1, "pop")]
    return out

if __name__ == "__main__":
    V.main()
