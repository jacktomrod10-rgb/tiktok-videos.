"""Episode 16 (long): Why ice floats, and why it matters for every lake. Posts 19:00 on 2 Dec 2026.
    python3 -I videos/2026-12-02-ice-floats/make.py tts | stills ... | render videos/2026-12-02-ice-floats.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "ice-floats", episode=16, title="Why does *ice* float?",
    lines=[
        "Ice is bigger than the water it froze from.",
        "When water freezes, it swells by about nine percent. Same weight, more space, so ice is lighter for its size, and it floats.",
        "Most liquids do the opposite. Freeze them, and the solid shrinks, and sinks.",
        "That swelling is also why a full bottle can crack in the freezer, and why pipes burst in winter.",
        "So why does it swell? In liquid water, the molecules tumble around and pack in close.",
        "But as it freezes, they lock into a pattern of hexagons, with empty space in the middle of each one.",
        "That's why snowflakes have six sides.",
        "And it's why only about a tenth of an ice cube, or an iceberg, pokes above the water.",
        "Now, why it matters for every lake. Water is densest at about four degrees Celsius. So in winter, the colder water rises to the top, and that's where the ice forms.",
        "The ice floats on top like a lid, and the water underneath stays liquid all winter, so fish can survive.",
        "If ice sank, lakes could freeze solid, from the bottom up.",
        "Has anything ever burst in your freezer? Tell me what in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Ice is *bigger* than the water it froze from.",
        "When water *freezes*, it swells by about *9%*. Same *weight*, more *space*, so ice is *lighter* for its size, and it *floats*.",
        "Most liquids do the *opposite*. Freeze them, and the solid *shrinks*, and *sinks*.",
        "That swelling is also why a full *bottle* can *crack* in the freezer, and why *pipes burst* in winter.",
        "So why does it *swell*? In liquid water, the *molecules* tumble around and pack in *close*.",
        "But as it freezes, they *lock* into a pattern of *hexagons*, with *empty space* in the middle of each one.",
        "That's why *snowflakes* have *six sides*.",
        "And it's why only about a *tenth* of an *ice cube*, or an *iceberg*, pokes above the water.",
        "Now, why it matters for every *lake*. Water is *densest* at about *4°C*. So in winter, the *colder* water *rises* to the top, and that's where the *ice* forms.",
        "The ice floats on top like a *lid*, and the water underneath stays *liquid* all winter, so *fish* can survive.",
        "If ice *sank*, lakes could freeze *solid*, from the *bottom up*.",
        "Has anything ever *burst* in your *freezer*? Tell me what in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

# ---------------- palette ----------------
GLASS, GLASS_IN = (150, 182, 214), (26, 44, 70)
ICE, ICE_D, ICE_L = (212, 236, 252), (140, 188, 222), (248, 253, 255)
WATER, WATER_L, WATER_D = (64, 156, 245), (160, 214, 255), (30, 96, 186)
AMBER, AMBER_D, AMBER_S = (245, 178, 70), (176, 104, 26), (214, 140, 44)
PORC, PORC_D = (234, 237, 242), (176, 186, 200)
FRZ_IN = (40, 62, 92)
GROUND, GROUND_D = (78, 64, 54), (58, 47, 40)
TOP = 372

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def at(L, i, f):
    a, e = L(i)
    return a + (e - a) * f

def dashed(p, x0, y0, x1, y1, col, w=4, dash=22, gap=14):
    ln = math.dist((x0, y0), (x1, y1))
    d = 0.0
    while d < ln:
        a, b = d / ln, min(1.0, (d + dash) / ln)
        p.line([(lerp(x0, x1, a), lerp(y0, y1, a)), (lerp(x0, x1, b), lerp(y0, y1, b))], col, w)
        d += dash + gap

def hexagon(p, cx, cy, r, col, w, rot=0.0):
    pts = [(cx + r * math.cos(rot + math.radians(60 * k)), cy + r * math.sin(rot + math.radians(60 * k))) for k in range(7)]
    p.line(pts, col, w)

def fluid(p, x0, x1, ytop, ybot, col, r):
    """Liquid (or ice) inside a container: square top, rounded bottom."""
    if ybot - ytop < 1: return
    r = max(0.0, min(r, (ybot - ytop) / 2))
    if ybot - r > ytop: p.rect([x0, ytop, x1, ybot - r], fill=col)
    if r > 0.5: p.rr([x0, ybot - 2 * r, x1, ybot], r, fill=col)

def clip_below(poly, level):
    """Part of a polygon at or below y = level."""
    out, n = [], len(poly)
    for i in range(n):
        A, B = poly[i], poly[(i + 1) % n]
        ina, inb = A[1] >= level, B[1] >= level
        if ina: out.append(A)
        if ina != inb:
            k = (level - A[1]) / (B[1] - A[1])
            out.append((A[0] + (B[0] - A[0]) * k, level))
    return out

def clip_above(poly, level):
    return [(x, -y) for x, y in clip_below([(x, -y) for x, y in poly], -level)]

def cube(p, cx, top, size, water=None, col=ICE, edge=ICE_D, sub=None):
    """A block seen side on. water: y of the surface it sits in (the part below is tinted)."""
    x0, x1, y1 = cx - size / 2, cx + size / 2, top + size
    with p.flat():
        p.rr([x0, top, x1, y1], size * 0.12, fill=col, outline=edge, width=4)
        if water is not None and water < y1:
            wy = max(top + 2, water)
            fluid(p, x0 + 3, x1 - 3, wy, y1 - 3, sub or mix(col, WATER, 0.42), size * 0.1)
        p.line([(x0 + size * 0.18, top + size * 0.16), (x0 + size * 0.18, top + size * 0.5)], ICE_L if col == ICE else mix(col, WHITE, 0.4), max(2, size * 0.05))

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

def frost(p, t, pts, k, r=14):
    if k <= 0: return
    for j, (x, y) in enumerate(pts):
        tw = 0.55 + 0.45 * math.sin(t * 5 + j * 1.7)
        sparkle(p, x, y, r * k * tw, fill=ICE_L)

# ---------------- scene 1: the jar that grows, same weight, it floats ----------------
J = dict(x0=390, x1=690, y0=470, y1=1080, l0=640)
CRYST = [(0.25, 0.2), (0.7, 0.3), (0.45, 0.48), (0.2, 0.68), (0.78, 0.62), (0.5, 0.85), (0.3, 0.92), (0.72, 0.9)]

def jar(p, t, k, ox=0.0, oy=0.0, s=1.0, ghost=0.0, slab=0.0):
    """Glass of water freezing from the bottom; k=1 is fully frozen and 9% taller."""
    X = lambda x, y: (ox + x * s, oy + y * s)
    x0, y0 = X(J["x0"], J["y0"]); x1, y1 = X(J["x1"], J["y1"])
    ix0, ix1, iy1 = x0 + 12 * s, x1 - 12 * s, y1 - 12 * s
    base = X(0, J["l0"])[1]
    H = iy1 - base
    top = base - 0.09 * H * k
    front = iy1 - (iy1 - top) * k
    with p.flat():
        p.rr([x0, y0, x1, y1], 26 * s, fill=GLASS_IN, outline=GLASS, width=max(2, 6 * s))
        fluid(p, ix0, ix1, top, iy1, WATER, 16 * s)
        if k > 0:
            fluid(p, ix0, ix1, front, iy1, ICE, 16 * s)
            for u, v in CRYST:
                cy = lerp(top, iy1, v)
                if cy > front + 20 * s:
                    hexagon(p, lerp(ix0, ix1, u), cy, 22 * s, ICE_D, max(1, 3 * s), rot=0.3)
        p.line([(ix0, top), (ix1, top)], ICE_L if k >= 0.98 else WATER_L, max(2, 5 * s))
        if slab > 0 and k > 0.5:
            p.rect([ix0, top, ix1, base], outline=mix(ICE, YEL, slab), width=max(2, 5 * s))
        if ghost > 0:
            dashed(p, ix0 - 40 * s, base, ix1 + 40 * s, base, mix(GLASS_IN, YEL, ghost), max(2, 5 * s), dash=20 * s, gap=12 * s)
        p.line([(x0 + 24 * s, y0 + 50 * s), (x0 + 24 * s, y1 - 80 * s)], mix(GLASS_IN, WHITE, 0.3), max(2, 8 * s))
    return top, base

def balance(p, yo, dx=0.0):
    with p.flat():
        p.poly([(450 + dx, 1100 + yo), (630 + dx, 1100 + yo), (580 + dx, 1050 + yo), (500 + dx, 1050 + yo)], SLATE_L)
        p.rect([530 + dx, 600 + yo, 550 + dx, 1060 + yo], fill=SLATE_L)
        for px in (230, 850):
            p.line([(px + dx, 600 + yo), (px - 125 + dx, 958 + yo)], EDGE, 4)
            p.line([(px + dx, 600 + yo), (px + 125 + dx, 958 + yo)], EDGE, 4)
            p.rr([px - 130 + dx, 956 + yo, px + 130 + dx, 972 + yo], 8, fill=EDGE)
    p.line([(200 + dx, 600 + yo), (880 + dx, 600 + yo)], EDGE, 14)
    p.circle(540 + dx, 600 + yo, 18, fill=YEL)

PAN_S = 0.48
def on_pan(px):
    return px - 540 * PAN_S, 958 - 1080 * PAN_S

@V.scene(0, 1)
def grows(p, t, L):
    a1, e1 = L(1)
    f = lambda x: at(L, 1, x)
    k = eo(prog(t, 0.05, 1.9))
    B0, B1, C0 = f(0.38), f(0.45), f(0.58)
    out = eio(prog(t, C0, C0 + 0.45))
    dx = -1150 * out
    if out < 1:
        # the jar: full size, then onto the right-hand pan
        m = eio(prog(t, B0, B1))
        px, py = on_pan(850)
        s = lerp(1.0, PAN_S, m)
        ox, oy = lerp(0, px, m) + dx, lerp(0, py, m)
        if m > 0:
            yo = 700 * (1 - eo(prog(t, B0, B1 + 0.1)))
            balance(p, yo, dx)
        top, base = 0, 0
        if m > 0:
            lx, ly = on_pan(230)
            pop = eback(prog(t, B0 + 0.1, B1 + 0.1))
            if pop > 0:
                ss = PAN_S * pop
                jar(p, t, 0.0, ox=230 - 540 * ss + dx, oy=958 - 1080 * ss, s=ss)
        top, base = jar(p, t, k, ox=ox, oy=oy, s=s, ghost=prog(t, 1.2, 1.8), slab=prog(t, a1 + 0.2, a1 + 0.6))
        frost(p, t, [(330 + dx, 560), (760 + dx, 700), (340 + dx, 900), (750 + dx, 1000)], bump(t, 0.0, 0.3, 2.4, 2.8))
        if m < 1:
            kk = 1 - m
            # "+9%" next to the extra slice
            big_number(p, t, a1 + 0.1, 9, cx=880 + dx, cy=560, size=int(130 * kk) + 1, start=0, dur=0.8, fill=YEL, fmt="+{}%")
            ka = eo(prog(t, 1.4, 1.9)) * kk
            if ka > 0:
                p.arrow((735 + dx, base + 4), (735 + dx, lerp(base, top - 6, ka)), YEL, width=10, head=26)
            if prog(t, 1.2, 1.8) > 0 and kk > 0.5:
                p.text((215 + dx, base), "BEFORE", f2("anton", 40), mix(BG2, YEL, prog(t, 1.2, 1.8)))
        else:
            pill(p, 540, 1110, "SAME WEIGHT", prog(t, B1, B1 + 0.25), bg=WHITE, size=40)
            tick(p, 730, 1110, 30, prog(t, B1 + 0.2, B1 + 0.45))
            km = prog(t, f(0.5), f(0.53))
            if km > 0:
                pill(p, 850 + dx, 530, "MORE SPACE", km, bg=YEL, size=34)
    # the ice cube dropping into a glass of water and floating
    if out > 0:
        gx = 1150 * (1 - out)
        g0, g1, gy0, gy1, wl = 340 + gx, 740 + gx, 560, 1080, 780
        with p.flat():
            p.rr([g0, gy0, g1, gy1], 26, fill=GLASS_IN, outline=GLASS, width=6)
            fluid(p, g0 + 12, g1 - 12, wl, gy1 - 12, WATER, 16)
            p.line([(g0 + 12, wl), (g1 - 12, wl)], WATER_L, 5)
        cd = prog(t, C0 + 0.45, C0 + 0.85)
        size = 150
        rest = wl - size * 0.1
        if cd > 0:
            topy = lerp(200, rest, cd * cd)
            if cd >= 1:
                u = t - (C0 + 0.85)
                topy = rest + 22 * math.sin(u * 7) * math.exp(-u * 2.2)
            cube(p, 540 + gx, topy, size, water=wl)
            ks = bump(t, C0 + 0.8, C0 + 0.85, C0 + 1.0, C0 + 1.3)
            if ks > 0:
                for j in range(6):
                    ang = math.radians(200 + j * 28)
                    rr = 60 + 120 * prog(t, C0 + 0.8, C0 + 1.3)
                    p.circle(540 + gx + rr * math.cos(ang) * 1.4, wl - 20 + rr * math.sin(ang) * 0.6 - 30 * ks, 10 * ks, fill=WATER_L)
        p.line([(g0 + 24, gy0 + 50), (g0 + 24, gy1 - 80)], mix(GLASS_IN, WHITE, 0.3), 8)
        pill(p, 540 + gx, 1110, "LIGHTER FOR ITS SIZE", prog(t, f(0.66), f(0.72)), bg=WHITE, size=38)
        pill(p, 845 + gx, 700, "FLOATS", prog(t, f(0.9), f(0.95)), bg=YEL, size=36)
        tick(p, 845 + gx, 610, 30, prog(t, f(0.9), f(0.96)))
    pill(p, 540, TOP, "ICE GROWS AS IT FREEZES", bump(t, -0.3, 0.0, a1 - 0.25, a1), bg=WHITE, size=42)
    pill(p, 540, TOP, "ABOUT 9% BIGGER", bump(t, a1 - 0.1, a1 + 0.2, B0 - 0.1, B0 + 0.1), bg=YEL, size=44)
    pill(p, 540, TOP, "SAME WEIGHT. MORE SPACE.", bump(t, B0 + 0.05, B0 + 0.3, C0 - 0.05, C0 + 0.15), bg=WHITE, size=40)
    follow_badge(p, t, f(0.62), e1 + 0.6)

# ---------------- scene 2: most liquids do the opposite ----------------
def beaker(p, x0, y0, x1, y1, wl, col, col_l):
    with p.flat():
        p.rr([x0, y0, x1, y1], 26, fill=GLASS_IN, outline=GLASS, width=6)
        fluid(p, x0 + 12, x1 - 12, wl, y1 - 12, col, 16)
        p.line([(x0 + 12, wl), (x1 - 12, wl)], col_l, 5)

@V.scene(2)
def opposite(p, t, L):
    a, e = L(2)
    f = lambda x: at(L, 2, x)
    wl = 720
    # left: water, ice floats
    kl = eo(prog(t, a - 0.3, a + 0.15))
    dl = -700 * (1 - kl)
    beaker(p, 110 + dl, 560, 470 + dl, 1060, wl, WATER, WATER_L)
    cube(p, 290 + dl, wl - 12 + 5 * math.sin(t * 2.2), 120, water=wl)
    p.line([(134 + dl, 610), (134 + dl, 990)], mix(GLASS_IN, WHITE, 0.3), 8)
    p.text((290 + dl, 1112), "WATER", f2("anton", 50), WHITE)
    tick(p, 290 + dl, 520, 30, prog(t, a + 0.1, a + 0.4))
    # right: a generic liquid; its solid shrinks and sinks
    kr = eo(prog(t, a - 0.1, a + 0.35))
    dr = 700 * (1 - kr)
    beaker(p, 610 + dr, 560, 970 + dr, 1060, wl, AMBER, (255, 214, 140))
    p.text((790 + dr, 1112), "MOST LIQUIDS", f2("anton", 50), WHITE)
    kb = eback(prog(t, f(0.32), f(0.42)))
    if kb > 0:
        shrink = lerp(1.0, 0.86, eio(prog(t, f(0.44), f(0.56))))
        size = 130 * shrink * kb
        sink = eio(prog(t, f(0.66), f(0.9)))
        topy = lerp(470 - size / 2 + 65, 1048 - size, sink)
        cx = 790 + dr
        if shrink < 0.99 and sink < 0.2:
            dashed(p, cx - 65, 470, cx + 65, 470, MUTED, 3, 12, 8)
            dashed(p, cx - 65, 600, cx + 65, 600, MUTED, 3, 12, 8)
            dashed(p, cx - 65, 470, cx - 65, 600, MUTED, 3, 12, 8)
            dashed(p, cx + 65, 470, cx + 65, 600, MUTED, 3, 12, 8)
        cube(p, cx, topy, size, water=wl, col=AMBER_S, edge=AMBER_D, sub=mix(AMBER_S, AMBER_D, 0.45))
        if sink > 0:
            ka = bump(t, f(0.66), f(0.7), e - 0.1, e + 0.2)
            if ka > 0:
                p.arrow((930 + dr, 760), (930 + dr, lerp(760, 960, ka)), YEL, width=10, head=28)
    pill(p, 790 + dr, 660, "SHRINKS", bump(t, f(0.46), f(0.5), f(0.64), f(0.68)), bg=WHITE, size=34)
    pill(p, 790 + dr, 660, "SINKS", prog(t, f(0.86), f(0.9)), bg=RED, fg=WHITE, size=38)
    pill(p, 540, TOP, "MOST LIQUIDS: THE OPPOSITE", bump(t, a - 0.25, a + 0.05, f(0.4), f(0.44)), bg=WHITE, size=40)
    pill(p, 540, TOP, "THEIR SOLID SHRINKS AND SINKS", prog(t, f(0.44), f(0.48)), bg=YEL, size=38)

# ---------------- scene 3: cracked bottles, burst pipes ----------------
def freezer(p, x0, y0, x1, y1, shelf=None):
    p.rr([x0, y0, x1, y1], 26, fill=PORC, outline=PORC_D, width=4, shadow=True)
    with p.flat():
        p.rr([x0 + 24, y0 + 24, x1 - 24, y1 - 24], 14, fill=FRZ_IN)
        p.line([(x0 + 34, y0 + 32), (x1 - 34, y0 + 32)], ICE_L, 6)
        for k in range(5):
            xx = lerp(x0 + 60, x1 - 60, k / 4)
            p.poly([(xx - 14, y0 + 34), (xx + 14, y0 + 34), (xx, y0 + 60 + 8 * (k % 2))], ICE_L)
        if shelf:
            for sy in shelf:
                p.rect([x0 + 24, sy, x1 - 24, sy + 10], fill=GLASS)

def bottle(p, cx, ybot, k_ice=0.0, bulge=0.0, crack=0.0, s=1.0, col=WATER):
    bw = 120 * s * (1 + 0.07 * bulge)
    h = 300 * s
    body_top = ybot - h * 0.72
    neck_top = ybot - h
    nw = 44 * s
    with p.flat():
        p.rr([cx - nw / 2, neck_top, cx + nw / 2, body_top + 30 * s], 8 * s, fill=GLASS_IN, outline=GLASS, width=max(2, 5 * s))
        p.rr([cx - bw / 2, body_top, cx + bw / 2, ybot], 30 * s, fill=GLASS_IN, outline=GLASS, width=max(2, 5 * s))
        lt = neck_top + 24 * s
        p.rect([cx - nw / 2 + 5 * s, lt, cx + nw / 2 - 5 * s, body_top + 40 * s], fill=mix(col, ICE, clamp(k_ice * 1.6 - 0.6)))
        front = ybot - 8 * s - (ybot - lt) * k_ice
        fluid(p, cx - bw / 2 + 8 * s, cx + bw / 2 - 8 * s, body_top + 14 * s, ybot - 8 * s, col, 22 * s)
        if k_ice > 0:
            fluid(p, cx - bw / 2 + 8 * s, cx + bw / 2 - 8 * s, max(body_top + 14 * s, front), ybot - 8 * s, ICE, 22 * s)
        lift = 26 * s * bulge
        p.rr([cx - nw / 2 - 6 * s, neck_top - 26 * s - lift, cx + nw / 2 + 6 * s, neck_top + 2 * s - lift], 6 * s, fill=RED)
        p.line([(cx - bw / 2 + 20 * s, body_top + 30 * s), (cx - bw / 2 + 20 * s, ybot - 40 * s)], mix(GLASS_IN, WHITE, 0.3), max(2, 6 * s))
    if crack > 0:
        pts = [(cx - bw / 2, body_top + 70 * s), (cx - 20 * s, body_top + 100 * s), (cx + 6 * s, body_top + 78 * s),
               (cx + 30 * s, body_top + 130 * s), (cx + bw / 2, body_top + 150 * s)]
        n = 1 + int(crack * (len(pts) - 1))
        p.line(pts[:n + 1] if n < len(pts) else pts, INK, max(3, 8 * s))
        p.line(pts[:n + 1] if n < len(pts) else pts, WHITE, max(1, 3 * s))
        if crack > 0.6:
            p.line([(cx + 6 * s, body_top + 78 * s), (cx + 16 * s, body_top + 40 * s)], WHITE, max(1, 3 * s))

PIPE = [(590, 700), (880, 700), (880, 1080)]

@V.scene(3)
def burst(p, t, L):
    a, e = L(3)
    f = lambda x: at(L, 3, x)
    # snow falling over the winter side
    for j in range(14):
        x = 560 + (j * 97) % 430
        y = 470 + ((t * 70 + j * 61) % 620)
        sparkle(p, x, y, 9 + (j % 3) * 3, fill=ICE_L)
    # the freezer with a full bottle
    k0 = eo(prog(t, a - 0.3, a + 0.1))
    dx = -620 * (1 - k0)
    freezer(p, 90 + dx, 470, 500 + dx, 1080, shelf=[960])
    ki = eio(prog(t, f(0.12), f(0.38)))
    bl = eio(prog(t, f(0.32), f(0.42)))
    cr = prog(t, f(0.4), f(0.46))
    sh = 6 * math.sin(t * 60) * bump(t, f(0.4), f(0.42), f(0.46), f(0.5))
    bottle(p, 295 + dx + sh, 950, k_ice=ki, bulge=bl, crack=cr, s=1.25)
    frost(p, t, [(170 + dx, 640), (420 + dx, 600), (400 + dx, 880)], prog(t, f(0.1), f(0.3)))
    pill(p, 295 + dx, 1012, "CRACK!", prog(t, f(0.42), f(0.46)), bg=RED, fg=WHITE, size=40)
    # the pipe outside
    kp = eo(prog(t, a - 0.1, a + 0.3))
    px = 600 * (1 - kp)
    P = [(x + px, y) for x, y in PIPE]
    with p.flat():
        p.rect([560 + px, 650, 590 + px, 750], fill=SLATE_L)
        p.line(P, BRASS_D, 70)
        p.line(P, BRASS, 56)
        kpi = eio(prog(t, f(0.5), f(0.7)))
        p.line(P, mix(WATER, ICE, kpi), 30)
        p.circle(P[1][0], P[1][1], 40, fill=BRASS)
        p.circle(P[1][0], P[1][1], 15, fill=mix(WATER, ICE, kpi))
    kb = prog(t, f(0.74), f(0.8))
    if kb > 0:
        cx = 735 + px
        gap = 18 * eback(kb)
        with p.flat():
            p.poly([(cx - 10 - gap, 662), (cx + 14 + gap, 662), (cx - 6 + gap, 690), (cx + 12 + gap, 712), (cx - 8 + gap, 738),
                    (cx + 8 + gap, 738), (cx - 16 - gap, 738), (cx - 2 - gap, 712), (cx - 20 - gap, 690)], INK)
        for j in range(12):
            u = ((t - f(0.74)) * 1.2 + j / 12) % 1.0
            ang = math.radians(-90 + (j % 6 - 2.5) * 22)
            sp = 260
            x = cx + math.cos(ang) * sp * u
            y = 680 + math.sin(ang) * sp * u + 380 * u * u
            p.circle(x, y, 10 * (1 - u * 0.5) * clamp(kb * 3), fill=WATER_L)
    pill(p, 735 + px, 580, "BURST!", prog(t, f(0.76), f(0.8)), bg=RED, fg=WHITE, size=44)
    pill(p, 540, TOP, "THE SWELLING PUSHES HARD", bump(t, a - 0.25, a + 0.05, f(0.22), f(0.26)), bg=WHITE, size=40)
    pill(p, 540, TOP, "FULL BOTTLES CRACK", bump(t, f(0.26), f(0.3), f(0.56), f(0.6)), bg=YEL, size=44)
    pill(p, 540, TOP, "PIPES BURST IN WINTER", prog(t, f(0.6), f(0.64)), bg=WHITE, size=42)

# ---------------- scene 4: molecules: packed close, then hexagons; snowflakes ----------------
A_HEX = 100
CTR = (540, 770)

def _lattice():
    verts, r3 = [], math.sqrt(3)
    for i in range(-5, 6):
        for j in range(-5, 6):
            hx = CTR[0] + i * 1.5 * A_HEX
            hy = CTR[1] + (j + 0.5 * (i % 2)) * r3 * A_HEX
            for k in range(6):
                x = hx + A_HEX * math.cos(math.radians(60 * k))
                y = hy + A_HEX * math.sin(math.radians(60 * k))
                if 120 <= x <= 960 and 500 <= y <= 1060 and all(math.dist((x, y), v) > 5 for v in verts):
                    verts.append((x, y))
    verts.sort(key=lambda v: (round(v[1] / 40), v[0]))
    edges = [(a, b) for a in range(len(verts)) for b in range(a + 1, len(verts)) if abs(math.dist(verts[a], verts[b]) - A_HEX) < 3]
    ang = []
    for i, v in enumerate(verts):
        nb = [verts[b] if a == i else verts[a] for a, b in edges if i in (a, b)]
        if len(nb) >= 2:
            d = [math.atan2(n[1] - v[1], n[0] - v[0]) for n in nb[:2]]
            ang.append(math.atan2(math.sin(d[0]) + math.sin(d[1]), math.cos(d[0]) + math.cos(d[1])))
        elif nb:
            ang.append(math.atan2(nb[0][1] - v[1], nb[0][0] - v[0]))
        else:
            ang.append(0.0)
    return verts, edges, ang

VERTS, EDGES, ANGS = _lattice()

def _liquid():
    rng = np.random.default_rng(16)
    n = len(VERTS)
    cols = 7
    rows = int(math.ceil(n / cols))
    pts = []
    for r in range(rows):
        for c in range(cols):
            if len(pts) >= n: break
            x = 255 + c * 95 + (r % 2) * 40 + rng.uniform(-14, 14)
            y = 590 + r * (390 / max(1, rows - 1)) + rng.uniform(-12, 12)
            pts.append((x, y))
    pts.sort(key=lambda v: (round(v[1] / 40), v[0]))
    ph = [(rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.choice([-1, 1])) for _ in range(n)]
    return pts, ph

LIQ, PHASE = _liquid()
LIQ_BOX = (200, 545, 900, 1025)
EMPTY = [(540, 770), (390, 770 - 86.6), (690, 770 + 86.6)]

def mol(p, x, y, ang, spread=104.5, s=1.0):
    for sg in (-1, 1):
        a = ang + sg * math.radians(spread / 2)
        p.circle(x + 30 * s * math.cos(a), y + 30 * s * math.sin(a), 12 * s, fill=WHITE)
    p.circle(x, y, 22 * s, fill=RED)

def snowflake(p, cx, cy, r, rot, w=16, col=ICE_L, glow=True, arms=6):
    for pass_, (cc, ww) in enumerate(((mix(BG2, ICE, 0.35), w * 2.2), (col, w)) if glow else ((col, w),)):
        for k in range(arms):
            a = rot + math.radians(60 * k)
            p.line([(cx, cy), (cx + r * math.cos(a), cy + r * math.sin(a))], cc, ww)
            for fpos, bl in ((0.42, 0.3), (0.7, 0.2)):
                bx, by = cx + r * fpos * math.cos(a), cy + r * fpos * math.sin(a)
                for sg in (-1, 1):
                    b = a + sg * math.radians(55)
                    p.line([(bx, by), (bx + r * bl * math.cos(b), by + r * bl * math.sin(b))], cc, ww * 0.75)
    hexagon(p, cx, cy, r * 0.16, col, w * 0.7, rot=rot)

@V.scene(4, 6)
def molecules(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5); a6, e6 = L(6)
    g4 = lambda x: at(L, 4, x)
    g5 = lambda x: at(L, 5, x)
    g6 = lambda x: at(L, 6, x)
    k = eio(prog(t, g5(0.04), g5(0.36)))           # liquid -> lattice
    kb = prog(t, g5(0.3), g5(0.45))                 # bonds appear
    z = 1.0 - eio(prog(t, a6 - 0.25, g6(0.35)))     # lattice shrinks away for the snowflake
    zin = eback(prog(t, a4 - 0.3, a4 + 0.25))
    sc = z * zin
    Z = lambda x, y: (CTR[0] + (x - CTR[0]) * sc, CTR[1] + (y - CTR[1]) * sc)
    if sc > 0.02:
        # where the liquid was
        dk = 0.0
        if dk > 0:
            x0, y0 = Z(LIQ_BOX[0], LIQ_BOX[1]); x1, y1 = Z(LIQ_BOX[2], LIQ_BOX[3])
            c = mix(BG2, MUTED, dk)
            for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
                dashed(p, ax, ay, bx, by, c, 4, 18, 12)
            p.text((x0 + 12, y0 - 24), "LIQUID", f2("anton", 34), c, anchor="lm")
        # empty space glow inside hexagons
        ke = bump(t, g5(0.55), g5(0.62), a6 - 0.3, a6)
        if ke > 0:
            for j, (hx, hy) in enumerate(EMPTY):
                q = Z(hx, hy)
                rr = (52 + 6 * math.sin(t * 5 + j)) * sc * ke
                p.circle(q[0], q[1], rr, fill=mix(BG2, YEL, 0.22 * ke))
                sparkle(p, q[0], q[1], 18 * sc * ke * (0.7 + 0.3 * math.sin(t * 6 + j)), fill=YEL)
        if kb > 0:
            for a, b in EDGES:
                pa, pb = Z(*VERTS[a]), Z(*VERTS[b])
                dashed(p, pa[0], pa[1], pb[0], pb[1], mix(BG2, YEL, 0.75 * kb), max(2, 5 * sc), 14 * sc + 1, 10 * sc + 1)
        for i, v in enumerate(VERTS):
            lx, ly = LIQ[i]
            p1, p2, p3, dr = PHASE[i]
            wob = 1 - k
            jx = lx + 16 * math.sin(t * 2.1 + p1) * wob
            jy = ly + 14 * math.cos(t * 1.7 + p2) * wob
            x, y = lerp(jx, v[0], k), lerp(jy, v[1], k)
            spin = p3 + t * 1.6 * dr
            ang = spin + (ANGS[i] - spin) * k
            q = Z(x, y)
            mol(p, q[0], q[1], ang, spread=lerp(104.5, 120, k), s=sc * 0.95)
        # legend
        lk = bump(t, a4 + 0.3, a4 + 0.6, a5 - 0.2, a5 + 0.1)
        if lk > 0:
            p.circle(220, 1110, 22 * lk, fill=RED)
            p.text((260, 1112), "OXYGEN", f2("anton", 1 + int(40 * lk)), WHITE, anchor="lm")
            p.circle(560, 1110, 13 * lk, fill=WHITE)
            p.text((590, 1112), "HYDROGEN", f2("anton", 1 + int(40 * lk)), WHITE, anchor="lm")
    # snowflake
    ks = eback(prog(t, a6 - 0.1, g6(0.4)))
    if ks > 0:
        snowflake(p, 540, 770, 320 * ks, math.radians(30) + t * 0.15, w=16)
        for j in range(6):
            kj = eback(prog(t, g6(0.35 + j * 0.08), g6(0.45 + j * 0.08)))
            if kj > 0:
                a = math.radians(30) + t * 0.15 + math.radians(60 * j)
                p.circle(540 + 380 * math.cos(a), 770 + 330 * math.sin(a), 34 * kj, fill=YEL)
                p.text((540 + 380 * math.cos(a), 773 + 330 * math.sin(a)), str(j + 1), f2("anton", max(8, int(44 * kj))), INK)
    pill(p, 540, TOP, "SO WHY DOES IT SWELL?", bump(t, a4 - 0.25, a4 + 0.05, g4(0.28), g4(0.32)), bg=WHITE, size=42)
    pill(p, 540, TOP, "LIQUID: PACKED IN CLOSE", bump(t, g4(0.32), g4(0.36), e4 + 0.1, e4 + 0.3), bg=YEL, size=42)
    pill(p, 540, TOP, "FROZEN: LOCKED IN HEXAGONS", bump(t, a5 - 0.1, a5 + 0.2, g5(0.55), g5(0.6)), bg=WHITE, size=40)
    pill(p, 540, TOP, "EMPTY SPACE IN EACH ONE", bump(t, g5(0.6), g5(0.64), e5 + 0.1, e5 + 0.3), bg=YEL, size=42)
    pill(p, 540, TOP, "SNOWFLAKES: 6 SIDES", prog(t, a6 - 0.05, a6 + 0.25), bg=WHITE, size=44)

# ---------------- scene 5: a tenth above the water ----------------
WL = 720
BERG = [(-70, 0), (-40, -44), (-8, -26), (28, -58), (62, -18), (86, 0), (150, 60), (176, 190), (120, 310), (10, 365),
        (-110, 320), (-168, 180), (-132, 50)]

@V.scene(7)
def tenth(p, t, L):
    a, e = L(7)
    f = lambda x: at(L, 7, x)
    k0 = eo(prog(t, a - 0.3, a + 0.2))
    dy = 760 * (1 - k0)
    # left: ice cube in a glass
    g0, g1 = 110, 420
    with p.flat():
        p.rr([g0, 520 + dy, g1, 1080 + dy], 26, fill=GLASS_IN, outline=GLASS, width=6)
        fluid(p, g0 + 12, g1 - 12, WL + dy, 1068 + dy, WATER, 16)
        p.line([(g0 + 12, WL + dy), (g1 - 12, WL + dy)], WATER_L, 5)
    size = 180
    bob = 4 * math.sin(t * 2.0)
    cube(p, 265, WL - size * 0.1 + bob + dy, size, water=WL + dy)
    p.line([(g0 + 24, 570 + dy), (g0 + 24, 1000 + dy)], mix(GLASS_IN, WHITE, 0.3), 8)
    # right: the sea and an iceberg
    k1 = eo(prog(t, a - 0.1, a + 0.4))
    dx = 620 * (1 - k1)
    with p.flat():
        p.rr([470 + dx, WL + dy * 0, 1000 + dx, 1120], 20, fill=WATER_D)
        for j in range(3):
            yy = WL + 8 + j * 10
            p.line([(480 + dx, yy), (990 + dx, yy)], mix(WATER_D, WATER, 0.6 - j * 0.2), 4)
        bx, by = 735 + dx, WL + 3 * math.sin(t * 1.4)
        poly = [(bx + x, by + y) for x, y in BERG]
        p.poly(poly, ICE)
        sub = clip_below(poly, WL + 2)
        if len(sub) >= 3:
            p.poly(sub, mix(ICE, WATER_D, 0.5))
        p.line(poly + [poly[0]], ICE_D, 4)
        p.line([(480 + dx, WL), (990 + dx, WL)], WATER_L, 5)
    # the waterline across both
    kd = prog(t, f(0.45), f(0.6))
    if kd > 0:
        dashed(p, 80, WL, lerp(80, 1000, eo(kd)), WL, YEL, 5)
    pill(p, 735 + dx, 600, "ABOUT 1/10 ABOVE", prog(t, f(0.62), f(0.68)), bg=YEL, size=36)
    pill(p, 735 + dx, 930, "9/10 BELOW", prog(t, f(0.72), f(0.78)), bg=WHITE, size=36)
    pill(p, 265, 1112, "ICE CUBE", prog(t, f(0.3), f(0.36)), bg=WHITE, size=34)
    pill(p, 735 + dx, 1112, "ICEBERG", prog(t, f(0.4), f(0.46)), bg=WHITE, size=34)
    pill(p, 540, TOP, "ONLY ABOUT A TENTH ABOVE WATER", prog(t, a - 0.2, a + 0.1), bg=WHITE, size=36)

# ---------------- scene 6: the lake ----------------
BASIN = [(150, 600), (230, 760), (330, 930), (480, 1050), (640, 1062), (790, 985), (895, 830), (940, 600)]
SURF = 600
FISH = [(380, 820, 1.0, 0.0), (650, 900, -1.0, 1.7), (560, 740, 1.0, 3.1)]

def basin_edges(y):
    def side(pts):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if y0 <= y <= y1:
                return x0 + (x1 - x0) * (y - y0) / max(1e-6, y1 - y0)
        return pts[-1][0]
    return side(BASIN[:5]), side([BASIN[7], BASIN[6], BASIN[5], BASIN[4]])

def basin_floor(x):
    pts = [(330, 930), (480, 1050), (640, 1062), (790, 985)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return 1000

def fish(p, x, y, d, s=1.0, col=ORANGE):
    p.poly([(x - d * 40 * s, y), (x - d * 70 * s, y - 22 * s), (x - d * 70 * s, y + 22 * s)], mix(col, INK, 0.2))
    p.ell([x - 46 * s, y - 20 * s, x + 46 * s, y + 20 * s], fill=col)
    p.circle(x + d * 26 * s, y - 5 * s, 5 * s, fill=INK)

@V.scene(8, 10)
def lake(p, t, L):
    a8, e8 = L(8); a9, e9 = L(9); a10, e10 = L(10)
    h = lambda x: at(L, 8, x)
    m = lambda x: at(L, 9, x)
    j = lambda x: at(L, 10, x)
    k0 = eo(prog(t, a8 - 0.3, a8 + 0.3))
    dy = 700 * (1 - k0)
    # snow falling in the sky
    for i in range(22):
        x = 80 + (i * 131) % 900
        y = 300 + ((t * 55 + i * 47) % 290)
        p.circle(x, y, 4 + (i % 3) * 2, fill=WHITE)
    # ground and water
    B = [(x, y + dy) for x, y in BASIN]
    with p.flat():
        p.rect([62, 600 + dy, 1000, 1150 + dy], fill=GROUND)
        p.rect([62, 590 + dy, 1000, 606 + dy], fill=WHITE)
        p.poly(B, WATER)
        deep = clip_below(B, 850 + dy)
        dk = prog(t, h(0.22), h(0.3))
        if len(deep) >= 3:
            p.poly(deep, mix(WATER, WATER_D, 0.55 + 0.45 * dk))
        # colder (lighter) water collecting at the top
        ck = prog(t, h(0.52), h(0.7))
        if ck > 0:
            band = clip_above(B, 600 + dy + 70 * ck)
            if len(band) >= 3:
                p.poly(band, mix(WATER, WATER_L, 0.55))
    if dk > 0 and t < a9:
        lbl = bump(t, h(0.24), h(0.3), h(0.5), h(0.55))
        pill(p, 640, 980 + dy, "4°C: DENSEST", lbl, bg=YEL, size=34)
        for i in range(4):
            u = (t * 0.5 + i / 4) % 1.0
            x = 520 + i * 70
            p.circle(x, 870 + 60 * u + dy, 9 * lbl, fill=WATER_D)
    # colder water rising
    rk = bump(t, h(0.52), h(0.56), h(0.8), h(0.86))
    if rk > 0:
        for i in range(8):
            u = (t * 0.45 + i / 8) % 1.0
            x = 300 + (i * 83) % 480
            y = lerp(880, 640, u) + dy
            p.circle(x, y, 11 * rk * (1 - u * 0.4), fill=WATER_L)
        for x in (330, 750):
            p.arrow((x, 840 + dy), (x, 700 + dy), mix(WATER, YEL, rk), width=10, head=28)
        pill(p, 540, 780 + dy, "COLDER = LIGHTER", rk, bg=WHITE, size=34)
    # the ice
    sink = eio(prog(t, j(0.04), j(0.36)))
    fill_up = eio(prog(t, j(0.36), j(0.95)))
    ice_k = eo(prog(t, h(0.8), h(0.95)))
    if ice_k > 0 and fill_up < 0.4:
        th = 36 * ice_k
        lx0, rx0 = basin_edges(SURF)
        lx1, rx1 = basin_edges(SURF + th)
        if sink <= 0:
            pts = [(lx0, SURF - 6 * ice_k + dy), (rx0, SURF - 6 * ice_k + dy), (rx1, SURF + th + dy), (lx1, SURF + th + dy)]
            lid = bump(t, a9 - 0.1, m(0.15), m(0.4), m(0.5))
            with p.flat():
                p.poly(pts, ICE)
                p.line(pts + [pts[0]], mix(ICE_D, YEL, lid), 4 + 4 * lid)
                for i in range(7):
                    hexagon(p, lerp(lx0 + 60, rx0 - 60, i / 6), SURF + th * 0.4 + dy, 9 * ice_k, ICE_D, 2)
        else:
            # broken into chunks that sink to the bottom
            n = 5
            for i in range(n):
                x0 = lerp(lx0 + 20, rx0 - 20, i / n) + 8
                x1 = lerp(lx0 + 20, rx0 - 20, (i + 1) / n) - 8
                sz = min(80, x1 - x0)
                lxn = lerp(420, 700, i / (n - 1))
                q = eio(clamp(sink * 1.2 - i * 0.05))
                cx = lerp((x0 + x1) / 2, lxn, q)
                ty = lerp(SURF - 6, basin_floor(lxn) - sz - 6 - 70 * (i % 2), q)
                cube(p, cx, ty + dy, sz, col=ICE, edge=ICE_D)
    if fill_up > 0:
        lvl = lerp(1062, 640, fill_up) + dy
        solid = clip_below(B, lvl)
        with p.flat():
            if len(solid) >= 3:
                p.poly(solid, ICE)
                p.line(solid + [solid[0]], ICE_D, 4)
            for i in range(10):
                hx, hy = 220 + (i * 157) % 640, 1040 - (i * 71) % 400
                if hy > lvl + 20 and hy < 1040 + dy:
                    hexagon(p, hx, hy, 14, ICE_D, 3)
    # fish under the ice
    fk = prog(t, m(0.68), m(0.8))
    if fk > 0:
        for i, (fx, fy, d, ph) in enumerate(FISH):
            sw = math.sin(t * 0.8 + ph)
            dd = d if math.cos(t * 0.8 + ph) * d > 0 else -d
            x = fx + 90 * sw * d
            y = fy + 8 * math.sin(t * 3 + ph)
            if fill_up > 0:
                top_y = lerp(1062, 640, fill_up) - 34
                if y > top_y:
                    x = lerp(x, 380 + 160 * i, prog(fill_up, 0.5, 0.8))
                y = max(min(y, top_y), 650)
            fish(p, x, y + dy, dd, s=fk)
    tick(p, 880, 520, 30, bump(t, m(0.78), m(0.84), e9 + 0.1, e9 + 0.3))
    cross(p, 880, 520, 32, prog(t, j(0.82), j(0.88)), shake_t=t - j(0.82))
    pill(p, 540, 520, "LIKE A LID", bump(t, m(0.05), m(0.1), m(0.4), m(0.45)), bg=YEL, size=40)
    pill(p, 540, 520, "STAYS LIQUID BELOW", bump(t, m(0.45), m(0.5), e9 + 0.05, e9 + 0.25), bg=WHITE, size=38)
    pill(p, 540, TOP, "WHY IT MATTERS FOR LAKES", bump(t, a8 - 0.25, a8 + 0.05, h(0.2), h(0.24)), bg=WHITE, size=42)
    pill(p, 540, TOP, "WATER IS DENSEST AT 4°C", bump(t, h(0.24), h(0.28), h(0.5), h(0.54)), bg=YEL, size=42)
    pill(p, 540, TOP, "COLDER WATER RISES", bump(t, h(0.54), h(0.58), h(0.78), h(0.82)), bg=WHITE, size=42)
    pill(p, 540, TOP, "ICE FORMS ON TOP", bump(t, h(0.82), h(0.86), e8 + 0.1, e8 + 0.3), bg=YEL, size=44)
    pill(p, 540, TOP, "FISH SURVIVE THE WINTER", bump(t, m(0.6), m(0.66), e9 + 0.1, e9 + 0.3), bg=GREEN, size=40)
    pill(p, 540, TOP, "WHAT IF ICE SANK?", bump(t, a10 - 0.2, a10 + 0.1, j(0.5), j(0.55)), bg=RED, fg=WHITE, size=46)
    pill(p, 540, TOP, "FROZEN FROM THE BOTTOM UP", prog(t, j(0.55), j(0.6)), bg=WHITE, size=40)

# ---------------- scene 7: comment ask, follow ----------------
def can(p, cx, ybot, bulge, s=1.0):
    w = 90 * s * (1 + 0.12 * bulge)
    h = 150 * s
    p.rr([cx - w / 2, ybot - h, cx + w / 2, ybot], 14 * s, fill=RED)
    with p.flat():
        p.rect([cx - w / 2 + 6, ybot - h * 0.65, cx + w / 2 - 6, ybot - h * 0.35], fill=WHITE)
        p.rr([cx - 40 * s, ybot - h - 10 * s - 20 * bulge, cx + 40 * s, ybot - h + 6 * s], 8 * s, fill=EDGE)

def comment_bubble(p, cx, cy, k, t):
    if k <= 0: return
    sc = eback(clamp(k))
    w, h = 300 * sc, 170 * sc
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40 * sc, fill=WHITE, shadow=True)
    p.poly([(cx - w * 0.25, cy + h / 2 - 4), (cx - w * 0.38, cy + h / 2 + 50 * sc), (cx - w * 0.05, cy + h / 2 - 4)], WHITE)
    for i in range(3):
        jy = -12 * max(0.0, math.sin(t * 7 - i * 0.9)) * sc
        p.circle(cx + (i - 1) * 64 * sc, cy + jy, 18 * sc, fill=INK)

@V.scene(11, 12)
def outro(p, t, L):
    a11, e11 = L(11); a12, e12 = L(12)
    n = lambda x: at(L, 11, x)
    k0 = eo(prog(t, a11 - 0.3, a11 + 0.15))
    dx = -620 * (1 - k0)
    freezer(p, 90 + dx, 470, 560 + dx, 1100, shelf=[780])
    with p.flat():
        p.rr([560 + dx, 480, 600 + dx, 1090], 14, fill=PORC_D)
    bottle(p, 210 + dx, 770, k_ice=1.0, bulge=1.0, crack=1.0, s=0.95)
    can(p, 420 + dx, 770, 0.6 + 0.4 * math.sin(t * 3), s=1.0)
    # ice tray on the bottom shelf
    with p.flat():
        p.rr([150 + dx, 960, 500 + dx, 1050], 14, fill=GLASS)
        for i in range(5):
            p.rr([166 + i * 66 + dx, 972, 220 + i * 66 + dx, 1036], 8, fill=ICE)
    # a big question mark
    kq = eback(prog(t, a11 + 0.1, a11 + 0.5))
    if kq > 0:
        p.text((330 + dx, 880 + 10 * math.sin(t * 3)), "?", f2("anton", max(8, int(140 * kq))), YEL)
    comment_bubble(p, 800, 700, prog(t, n(0.5), n(0.62)), t)
    pill(p, 800, 900, "TELL ME BELOW", prog(t, n(0.55), n(0.65)), bg=YEL, size=38)
    pill(p, 540, TOP, "WHAT BURST IN YOUR FREEZER?", bump(t, a11 - 0.3, a11 - 0.05, a12 - 0.15, a12 + 0.05), bg=WHITE, size=36)
    fk = prog(t, a12 + 0.05, a12 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a12 + 0.05)

@V.sounds
def cues(L):
    f = lambda i, x: at(L, i, x)
    a1 = L(1)[0]
    out = [(0.05, "whoosh"), (0.3, "pop"), (1.4, "pop"), (a1 + 0.1, "ding")]
    out += [(f(1, 0.38), "whoosh"), (f(1, 0.47), "pop"), (f(1, 0.5), "pop"), (f(1, 0.58), "whoosh"), (f(1, 0.6) + 0.45, "whoosh"),
            (f(1, 0.58) + 0.85, "thud"), (f(1, 0.62), "pop"), (f(1, 0.9), "ding")]
    out += [(L(2)[0], "pop"), (f(2, 0.32), "pop"), (f(2, 0.46), "pop"), (f(2, 0.66), "whoosh"), (f(2, 0.88), "thud")]
    out += [(f(3, 0.26), "pop"), (f(3, 0.42), "thud"), (f(3, 0.6), "pop"), (f(3, 0.76), "thud"), (f(3, 0.77), "whoosh")]
    out += [(f(4, 0.3), "pop"), (f(5, 0.05), "whoosh"), (f(5, 0.36), "ding"), (f(5, 0.6), "pop")]
    out += [(L(6)[0], "whoosh")] + [(f(6, 0.35 + j * 0.08), "pop") for j in range(6)]
    out += [(f(7, 0.3), "pop"), (f(7, 0.4), "pop"), (f(7, 0.62), "ding"), (f(7, 0.72), "pop")]
    out += [(f(8, 0.24), "pop"), (f(8, 0.54), "pop"), (f(8, 0.82), "ding")]
    out += [(f(9, 0.05), "pop"), (f(9, 0.45), "pop"), (f(9, 0.6), "pop"), (f(9, 0.78), "ding")]
    out += [(L(10)[0], "pop"), (f(10, 0.05), "whoosh"), (f(10, 0.36), "thud"), (f(10, 0.82), "thud")]
    out += [(L(11)[0], "pop"), (f(11, 0.5), "pop"), (f(11, 0.55), "pop"), (L(12)[0] + 0.1, "pop")]
    return out

if __name__ == "__main__":
    V.main()
