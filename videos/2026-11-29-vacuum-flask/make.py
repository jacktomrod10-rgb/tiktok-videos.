"""Episode 12 (long): How a flask keeps drinks hot AND cold.
    python3 -I videos/2026-11-29-vacuum-flask/make.py tts | stills ... | render videos/2026-11-29-vacuum-flask.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "vacuum-flask", episode=12, title="How do flasks keep drinks *hot* and *cold*?",
    lines=[
        "Your flask keeps tea hot with a layer of nothing.",
        "It's a bottle inside a bottle, with the air sucked out of the gap between them. With no air, heat has almost nothing to travel through.",
        "And it works both ways. Heat can barely get out of hot tea, or into a cold drink. It can't tell which is which.",
        "Heat travels three ways. Through touch, through moving air, and as invisible infrared rays.",
        "The vacuum blocks the first two. And the walls are shiny, like a mirror, so most of the infrared bounces straight back in.",
        "So the weak spot is the lid. That's where most of the heat sneaks out, so keep it screwed on tight.",
        "A Scottish scientist, James Dewer, invented it in eighteen ninety-two. Not for tea, but to keep liquid gases extremely cold.",
        "He never patented it. Two German glassblowers did, and in nineteen oh four they named it Thermos, from the Greek word for heat.",
        "Scientists still call the lab version a Dewer, and use it to hold liquid nitrogen at minus one hundred and ninety-six degrees.",
        "So what's going in yours?",
        "A, tea.",
        "B, coffee.",
        "Or C, something ice cold.",
        "Comment A, B or C.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Your flask keeps tea hot with a layer of *nothing*.",
        "It's a bottle *inside* a bottle, with the air *sucked out* of the gap between them. With no air, heat has almost *nothing* to travel through.",
        "And it works *both ways*. Heat can barely get *out* of hot tea, or *into* a cold drink. It can't *tell* which is which.",
        "Heat travels *three* ways. Through *touch*, through *moving air*, and as invisible *infrared* rays.",
        "The *vacuum* blocks the first two. And the walls are *shiny*, like a mirror, so most of the infrared *bounces* straight back in.",
        "So the *weak spot* is the *lid*. That's where most of the heat *sneaks out*, so keep it screwed on *tight*.",
        "A Scottish scientist, *James Dewar*, invented it in *1892*. Not for tea, but to keep *liquid gases* extremely cold.",
        "He *never* patented it. Two German *glassblowers* did, and in *1904* they named it *Thermos*, from the Greek word for *heat*.",
        "Scientists still call the lab version a *Dewar*, and use it to hold *liquid nitrogen* at *-196* degrees.",
        "So what's going in *yours*?",
        "*A*, tea.",
        "*B*, coffee.",
        "Or *C*, something ice cold.",
        "Comment *A*, *B* or *C*.",
        "Follow for more everyday *genius*.",
    ],
)


# ---------------- palette ----------------
STEEL, STEEL_D, STEEL_L = (150, 162, 178), (100, 110, 126), (204, 214, 226)
MIRROR = (234, 240, 248)
VAC = (6, 10, 20)
INSIDE = (26, 32, 44)
TEA, TEA_L = (198, 120, 58), (232, 166, 100)
TEA_DK = (112, 62, 30)
RAY = (255, 84, 70)
COFFEE, COFFEE_L = (92, 56, 34), (150, 100, 64)
COLD, COLD_L = (96, 176, 250), (170, 218, 255)
ICE = (232, 246, 255)
HEAT = (255, 104, 64)
HEAT_DOT, HEAT_O = (255, 226, 112), (226, 64, 40)
AIR = (178, 192, 210)
CAP, CAP_D = (222, 78, 70), (160, 52, 46)
SILVER, SILVER_D = (210, 216, 226), (150, 158, 172)
GLASSC = (176, 214, 236)
LN2, LN2_D = (196, 228, 255), (140, 190, 236)
FOG = (236, 244, 252)
WOOD, WOOD_D = (150, 104, 62), (108, 72, 40)
CARD = (30, 46, 72)
# heat-camera colours
COOLT, MIDT, WARMT, HOTT, WHITEHOT = (54, 44, 168), (140, 46, 172), (244, 92, 56), (255, 196, 60), (255, 246, 210)

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def at(L, i, f):
    """Time at fraction f through spoken line i."""
    a, e = L(i)
    return a + (e - a) * f

def soft_puffs(p, puffs, blur=12):
    """Soft, see-through puffs (fog, vapour). puffs: [(x, y, r, alpha 0..255)] in output px."""
    if not puffs: return
    pad = 3 * blur
    x0 = max(0, int(min(x - r for x, y, r, a in puffs) - pad)); y0 = max(0, int(min(y - r for x, y, r, a in puffs) - pad))
    x1 = min(W, int(max(x + r for x, y, r, a in puffs) + pad)); y1 = min(H, int(max(y + r for x, y, r, a in puffs) + pad))
    if x1 <= x0 or y1 <= y0: return
    q = 2                                     # draw at half the pen's resolution, blur, scale back up
    lay = Image.new("RGBA", ((x1 - x0) * S // q, (y1 - y0) * S // q), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay, "RGBA")
    k = S / q
    for x, y, r, a in puffs:
        d.ellipse([(x - r - x0) * k, (y - r - y0) * k, (x + r - x0) * k, (y + r - y0) * k], fill=FOG + (int(clamp(a, 0, 255)),))
    lay = lay.filter(ImageFilter.GaussianBlur(blur * k)).resize(((x1 - x0) * S, (y1 - y0) * S), Image.BILINEAR)
    p.img.alpha_composite(lay, (x0 * S, y0 * S))

def tri(x):
    x = x % 2.0
    return x if x < 1 else 2 - x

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

def tag(p, cx, cy, rows, pop, bg=YEL, fg=INK, size=38):
    """Multi-line label that pops in."""
    if pop <= 0: return
    sc = eback(clamp(pop))
    font = f2("dm", max(8, int(size * sc)))
    w = max(len(r) for r in rows) * size * 0.62 * sc + 48 * sc
    lh = size * 1.25 * sc
    h = lh * len(rows) + size * 0.6 * sc
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 24 * sc, fill=bg, shadow=True)
    for i, r in enumerate(rows):
        p.text((cx, cy - h / 2 + size * 0.3 * sc + lh * (i + 0.5)), r, font, fg)

def heat_dots(p, t, x0, x1, y0, y1, n=7, col=HEAT_DOT, r=11, speed=1.0, seed=0, ping=True, ping_left=True, ping_right=True):
    """Dots that bounce around a box; a yellow ring flashes where they hit the side walls."""
    for k in range(n):
        vx = (0.55 + 0.4 * ((k * 7 + seed) % 5) / 4) * speed
        vy = (0.35 + 0.3 * ((k * 3 + seed) % 4) / 3) * speed
        ux = tri(t * vx + k * 0.37 + seed * 0.13)
        uy = tri(t * vy + k * 0.61 + seed * 0.29)
        x, y = lerp(x0 + r, x1 - r, ux), lerp(y0 + r, y1 - r, uy)
        p.circle(x, y, r, fill=col, outline=HEAT_O, width=max(2, r * 0.28))
        if ping:
            for edge, xe, on in ((ux, x0, ping_left), (1 - ux, x1, ping_right)):
                if on and edge < 0.07:
                    q = 1 - edge / 0.07
                    p.circle(xe, y, r * (0.8 + 1.4 * q), outline=YEL, width=max(2, 4 * q))

# gap centre-line (flask units): down the left side, across the bottom, up the right
UPATH = [(-68, -312), (-68, -206), (-100, -196), (-136, -140), (-136, 250), (-100, 296),
         (100, 296), (136, 250), (136, -140), (100, -196), (68, -206), (68, -312)]

def ice_cubes(p, cx, ly, s, t):
    for k, (dx, sz, ph) in enumerate(((-62, 44, 0.0), (8, 50, 1.7), (66, 40, 3.1))):
        a = math.radians(18 * math.sin(t * 1.3 + ph) + 12 * k)
        x, y = cx + dx * s, ly + (6 + 4 * math.sin(t * 2 + ph)) * s
        h = sz * s / 2
        pts = [(x + h * (math.cos(a) * sx - math.sin(a) * sy), y + h * (math.sin(a) * sx + math.cos(a) * sy))
               for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        p.poly(pts, ICE, outline=COLD_L)

def steam(p, cx, y0, s, t, k=1.0, n=3, height=110, col=None):
    if k <= 0: return
    col = col or (222, 230, 240)
    for j in range(n):
        x0 = cx + (j - (n - 1) / 2) * 34 * s
        u0 = (t * 0.45 + j * 0.33) % 1.0
        pts = []
        for q in range(14):
            v = q / 13
            yy = y0 - (v * height * (0.6 + 0.4 * u0)) * s
            pts.append((x0 + math.sin(v * 5 + t * 3 + j) * 10 * s, yy))
        w = max(2, 8 * s * k * (1 - 0.6 * u0))
        p.line(pts, mix(BG2, col, 0.8 * k * (1 - 0.5 * u0)), w)

def flask(p, cx, cy, s, t, liquid=TEA, liquid_l=TEA_L, level=-60, idx=0.0, idy=0.0, cap=True,
          gap_hi=0.0, air=None, heat=True, ice=False, steam_k=0.0, seed=0, heat_speed=1.0):
    """Cutaway vacuum flask. (idx, idy) moves the inner bottle (exploded view). air(X, Y) draws the gap air."""
    X = lambda x: cx + x * s
    Y = lambda y: cy + y * s
    IX = lambda x: cx + idx + x * s
    IY = lambda y: cy + idy + y * s
    # outer bottle (cut in half)
    p.rr([X(-170), Y(-230), X(170), Y(330)], 70 * s, fill=STEEL, outline=STEEL_D, width=3)
    with p.flat():
        p.rr([X(-100), Y(-335), X(100), Y(-190)], 16 * s, fill=STEEL)
        gcol = mix(VAC, (44, 78, 140), gap_hi)
        p.rr([X(-156), Y(-216), X(156), Y(316)], 58 * s, fill=gcol)
        p.rect([X(-86), Y(-326), X(86), Y(-200)], fill=gcol)
    if air: air(X, Y)
    # inner bottle: shiny walls, the drink, and the rim where the two bottles join
    with p.flat():
        p.rr([IX(-116), IY(-176), IX(116), IY(276)], 44 * s, fill=MIRROR)
        p.rect([IX(-50), IY(-345), IX(50), IY(-166)], fill=MIRROR)
        p.rr([IX(-106), IY(-166), IX(106), IY(266)], 36 * s, fill=INSIDE)
        p.rect([IX(-40), IY(-345), IX(40), IY(-156)], fill=INSIDE)
        ly = IY(level + 3 * math.sin(t * 2.2 + seed))
        p.rect([IX(-106), ly, IX(106), IY(200)], fill=liquid)
        p.rr([IX(-106), IY(120), IX(106), IY(266)], 36 * s, fill=liquid)
        p.line([(IX(-104), ly), (IX(104), ly)], liquid_l, max(2, 7 * s))
        p.rr([IX(-104), IY(-354), IX(-40), IY(-330)], 8 * s, fill=STEEL_L)
        p.rr([IX(40), IY(-354), IX(104), IY(-330)], 8 * s, fill=STEEL_L)
        p.line([(IX(-111), IY(-140)), (IX(-111), IY(246))], WHITE, max(2, 4 * s))
    if heat:
        heat_dots(p, t, IX(-106), IX(106), ly + 6 * s, IY(260), n=7, r=max(5, 12 * s), seed=seed, speed=heat_speed)
    if ice:
        ice_cubes(p, IX(0), ly, s, t)
    if cap:
        p.rr([IX(-114), IY(-430), IX(114), IY(-348)], 20 * s, fill=CAP, outline=CAP_D, width=3)
        with p.flat():
            for k in range(7):
                x = IX(-84 + k * 28)
                p.line([(x, IY(-418)), (x, IY(-362))], CAP_D, max(2, 5 * s))
    elif steam_k > 0:
        steam(p, IX(0), IY(-360), s, t, steam_k)
    return ly

def flask_out(p, cx, cy, s, t, cap_col=CAP, cap_d=CAP_D):
    """Outside view of a steel flask (no branding)."""
    X = lambda x: cx + x * s
    Y = lambda y: cy + y * s
    p.rr([X(-100), Y(-335), X(100), Y(-150)], 16 * s, fill=STEEL_D)
    p.rr([X(-170), Y(-230), X(170), Y(330)], 70 * s, fill=STEEL, outline=STEEL_D, width=3)
    with p.flat():
        p.line([(X(-120), Y(-150)), (X(-120), Y(270))], STEEL_L, max(3, 14 * s))
        p.line([(X(-90), Y(-150)), (X(-90), Y(270))], (178, 188, 202), max(2, 6 * s))
    p.rr([X(-114), Y(-430), X(114), Y(-330)], 20 * s, fill=cap_col, outline=cap_d, width=3)
    with p.flat():
        for k in range(7):
            x = X(-84 + k * 28)
            p.line([(x, Y(-416)), (x, Y(-344))], cap_d, max(2, 5 * s))

# ---------------- scene 1: the hook, the vacuum, and "both ways" ----------------
FX, FY, FS = 480, 795, 0.95
TOP0 = 354

@V.scene(0, 2)
def hook(p, t, L):
    a1, e1 = L(1); a2, e2 = L(2)
    s0 = FS * lerp(0.84, 1.0, eback(prog(t, 0.0, 0.35)))
    ex = eio(prog(t, at(L, 1, 0.0), at(L, 1, 0.08))) * (1 - eio(prog(t, at(L, 1, 0.18), at(L, 1, 0.26))))
    k2 = eio(prog(t, a2 - 0.1, a2 + 0.6))
    sw = eio(prog(t, at(L, 2, 0.74), at(L, 2, 0.9)))
    hs = lerp(s0, 0.72, k2)
    hx, hy = lerp(FX, 290, k2), lerp(FY, 780, k2)
    cx2 = lerp(1360, 790, k2)
    arc = math.sin(math.pi * sw) * 80
    if sw > 0:
        hx, cx2 = lerp(290, 790, sw), lerp(790, 290, sw)
    # gap glow: in the first second, then again for "heat has almost nothing to travel through"
    hi = (prog(t, 0.25, 0.5) * (1 - prog(t, a1 - 0.3, a1)) + bump(t, at(L, 1, 0.62), at(L, 1, 0.68), e1, e1 + 0.3)) * (0.55 + 0.45 * pulse(t, 0.7))
    # air in the gap, sucked out through a hose
    ta, ts = at(L, 1, 0.26), at(L, 1, 0.36)
    N = 18
    def air(X, Y):
        if not (ta < t < ts + N * 0.035 + 1.0): return
        ka = eback(prog(t, ta, ta + 0.3))
        hose = [(X(0), Y(296)), (X(0), Y(352)), (X(360), Y(352))]
        if t > ts - 0.4:
            p.line([(X(0), Y(318)), (X(0), Y(352)), (X(380), Y(352))], STEEL_D, 18 * FS)
            p.rr([X(-22), Y(322), X(22), Y(346)], 6, fill=STEEL_D)
        for k in range(N):
            u0 = (k + 0.5) / N
            q = prog(t, ts + k * 0.035, ts + k * 0.035 + 0.8)
            if q >= 1: continue
            if q < 0.65:
                x, y = path_point(UPATH, lerp(u0, 0.5, eio(q / 0.65)))
                x, y = X(x + math.sin(t * 7 + k) * 4), Y(y + math.cos(t * 6 + k * 1.3) * 4)
            else:
                x, y = path_point(hose, (q - 0.65) / 0.35 * 0.999)
            p.circle(x, y, 8 * FS * ka, fill=AIR)
    if k2 < 1:
        ox = FX - 200 * ex
        flask(p, ox if k2 == 0 else hx, hy, hs, t, idx=440 * ex, idy=-10 * ex, gap_hi=hi, air=air if k2 == 0 else None)
    else:
        flask(p, hx, hy - (arc if sw > 0 else 0), hs, t, gap_hi=0.0)
    if k2 > 0:
        cy2 = 780 + (arc if sw > 0 else 0)
        flask(p, cx2, cy2, 0.72, t, liquid=COLD, liquid_l=COLD_L, level=-40, heat=False, ice=True, seed=2)
        # warm room air bouncing off the outside of the cold flask
        kk = bump(t, at(L, 2, 0.44), at(L, 2, 0.48), at(L, 2, 0.7), at(L, 2, 0.73))
        if kk > 0:
            heat_dots(p, t, 430, cx2 - 0.72 * 170 - 4, 640, 990, n=6, r=12 * kk, seed=5, ping_left=False)
    # labels
    pill(p, 540, TOP0, "IT'S A LAYER OF NOTHING", prog(t, -0.3, 0.0) * (1 - prog(t, a1 - 0.15, a1 + 0.05)), size=44)
    kg = bump(t, 0.45, 0.75, a1 - 0.25, a1)
    if kg > 0.4:
        p.arrow((742, 628), (FX + FS * 136 + 6, 705), YEL, width=8, head=28)
    pill(p, 850, 600, "EMPTY GAP", kg, bg=YEL, size=40)
    pill(p, 540, TOP0, "A BOTTLE INSIDE A BOTTLE", bump(t, at(L, 1, 0.0), at(L, 1, 0.04), at(L, 1, 0.2), at(L, 1, 0.24)), bg=WHITE, size=44)
    pill(p, 540, TOP0, "AIR SUCKED OUT", bump(t, at(L, 1, 0.27), at(L, 1, 0.31), at(L, 1, 0.53), at(L, 1, 0.57)), bg=WHITE, size=44)
    kb = bump(t, at(L, 1, 0.62), at(L, 1, 0.66), e1 + 0.05, e1 + 0.25)
    if kb > 0.4:
        p.arrow((690, 800), (FX + FS * 136 + 6, 822), YEL, width=8, head=28)
    tag(p, 835, 740, ["HEAT CAN", "BARELY CROSS"], kb, bg=ORANGE, size=36)
    follow_badge(p, t, at(L, 1, 0.6), at(L, 2, 0.19), y=TOP0)
    pill(p, 290, 1100, "HEAT STAYS IN", bump(t, at(L, 2, 0.21), at(L, 2, 0.25), at(L, 2, 0.69), at(L, 2, 0.72)), bg=ORANGE, size=40)
    pill(p, 790, 1100, "HEAT STAYS OUT", bump(t, at(L, 2, 0.46), at(L, 2, 0.5), at(L, 2, 0.69), at(L, 2, 0.72)), bg=COLD_L, size=40)
    pill(p, 540, 372, "IT WORKS BOTH WAYS", bump(t, at(L, 2, 0.2), at(L, 2, 0.24), at(L, 2, 0.69), at(L, 2, 0.72)), bg=YEL, size=44)
    pill(p, 540, 372, "IT CAN'T TELL WHICH IS WHICH", prog(t, at(L, 2, 0.72), at(L, 2, 0.76)), bg=WHITE, size=42)
    qk = prog(t, at(L, 2, 0.9), at(L, 2, 0.95))
    if qk > 0:
        p.text((540, 720 + math.sin(t * 3) * 8), "?", f2("anton", max(10, int(170 * eback(qk)))), YEL)

# ---------------- scene 2: three ways heat travels, and what the flask does to each ----------------
ROWS = (520, 720, 920)
NAMES = (("TOUCH", "conduction"), ("MOVING AIR", "convection"), ("INFRARED", "radiation"))

def wave(p, pts, u0, u1, col, width=8, amp=13, wl=44, ph=0.0, head=True):
    """Wavy line along a polyline, drawn from fraction u0 to u1 of its length."""
    segs = list(zip(pts, pts[1:]))
    lens = [math.dist(a, b) for a, b in segs]
    tot = sum(lens)
    out, d = [], u0 * tot
    while d <= u1 * tot:
        acc = 0
        for (a, b), l in zip(segs, lens):
            if d <= acc + l:
                k = (d - acc) / max(l, 1e-6)
                nx, ny = -(b[1] - a[1]) / l, (b[0] - a[0]) / l
                o = amp * math.sin(2 * math.pi * d / wl + ph)
                out.append((a[0] + (b[0] - a[0]) * k + nx * o, a[1] + (b[1] - a[1]) * k + ny * o))
                break
            acc += l
        d += 5
    if len(out) > 1:
        p.line(out, col, width)
        if head and u1 < 0.999:
            x, y = out[-1]
            p.circle(x, y, width * 1.1, fill=mix(col, WHITE, 0.4))

def icon(p, i, x0, y, t):
    if i == 0:
        p.rr([x0, y - 50, x0 + 115, y + 50], 12, fill=HEAT)
        p.rr([x0 + 115, y - 50, x0 + 230, y + 50], 12, fill=BLUE)
        for k in range(5):
            u = (t * 0.55 + k / 5) % 1
            p.circle(lerp(x0 + 30, x0 + 200, u), y + (k % 2 * 2 - 1) * 20, 9, fill=mix(YEL, WHITE, 0.3))
    elif i == 1:
        p.rr([x0, y + 44, x0 + 230, y + 62], 8, fill=HEAT)
        for k in range(9):
            a = t * 2.0 + k * 2 * math.pi / 9
            px, py = x0 + 115 + 100 * math.cos(a), y - 4 + 38 * math.sin(a)
            p.circle(px, py, 9, fill=mix(BLUE, HEAT, (math.sin(a) + 1) / 2))
    else:
        with p.flat():
            p.circle(x0 + 44, y, 48, fill=mix(CARD, HEAT, 0.35))
        p.circle(x0 + 44, y, 34, fill=HEAT)
        for ang in (-28, 0, 28):
            a = math.radians(ang)
            st = (x0 + 44 + 46 * math.cos(a), y + 46 * math.sin(a))
            en = (x0 + 44 + 190 * math.cos(a), y + 190 * math.sin(a) * 0.55)
            wave(p, [st, en], 0, 1, HEAT, width=6, amp=8, wl=30, ph=-t * 9, head=False)

@V.scene(3, 4)
def three_ways(p, t, L):
    a3, e3 = L(3); a4, e4 = L(4)
    kz = eio(prog(t, at(L, 4, 0.25), at(L, 4, 0.32)))
    if kz < 1:
        dxa = -1100 * kz
        pops = (at(L, 3, 0.26), at(L, 3, 0.43), at(L, 3, 0.62))
        for i, y in enumerate(ROWS):
            k = eo(prog(t, pops[i], pops[i] + 0.35))
            if k <= 0: continue
            dx = lerp(1000, 0, k) + dxa
            x0 = 90 + dx
            hi = (i == 2 and t > at(L, 4, 0.2))
            p.rr([x0, y - 88, x0 + 900, y + 88], 30, fill=CARD, outline=YEL if hi else SLATE_L, width=7 if hi else 3, shadow=True)
            p.circle(x0 + 66, y, 38, fill=YEL)
            p.text((x0 + 66, y + 2), str(i + 1), f2("anton", 52), INK)
            icon(p, i, x0 + 130, y, t)
            p.text((x0 + 410, y - 20), NAMES[i][0], f2("anton", 64), WHITE, anchor="lm")
            p.text((x0 + 412, y + 44), NAMES[i][1], f2("dm", 32), MUTED, anchor="lm")
            if i < 2:
                c0 = at(L, 4, 0.06 + i * 0.07)
                cross(p, x0 + 830, y, 40, prog(t, c0, c0 + 0.2), shake_t=t - c0)
        pill(p, 540, 372, "HEAT TRAVELS 3 WAYS", bump(t, a3 - 0.1, a3 + 0.2, a4 - 0.1, a4 + 0.05), bg=YEL, size=46)
        pill(p, 540 + dxa, 372, "THE VACUUM BLOCKS 1 AND 2", bump(t, a4 + 0.05, a4 + 0.3, at(L, 4, 0.25), at(L, 4, 0.28)), bg=WHITE, size=42)
    if kz > 0:
        dx = 1100 * (1 - kz)
        with p.flat():
            p.rect([60 + dx, 430, 470 + dx, 1060], fill=TEA_DK)
            p.rect([470 + dx, 430, 500 + dx, 1060], fill=MIRROR)
            p.line([(478 + dx, 430), (478 + dx, 1060)], WHITE, 4)
            p.rect([500 + dx, 430, 690 + dx, 1060], fill=VAC)
            p.rect([690 + dx, 430, 732 + dx, 1060], fill=STEEL)
        p.rr([60 + dx, 430, 1000 + dx, 1060], 8, outline=SLATE_L, width=4)
        heat_dots(p, t, 60 + dx, 470 + dx, 450, 1000, n=6, r=12, seed=3, ping=False)
        p.text((265 + dx, 1010), "HOT TEA", f2("anton", 50), TEA_L)
        p.text((595 + dx, 1010), "VACUUM", f2("anton", 40), MUTED)
        p.text((866 + dx, 1010), "OUTSIDE", f2("anton", 44), MUTED)
        if dx < 5:
            p.arrow((485, 1082), (485, 1048), MIRROR, width=6, head=20)
        pill(p, 485 + dx, 1110, "SHINY WALL", kz * prog(t, at(L, 4, 0.3), at(L, 4, 0.34)), bg=MIRROR, size=34)
        if dx < 5:
            for j in range(3):
                t0 = at(L, 4, 0.36) + j * 0.55
                if t < t0: continue
                q = ((t - t0) % 1.7) / 1.2
                if q > 1.35: continue
                yj = 500 + j * 150
                pts = [(110, yj), (466, yj + 110), (110, yj + 220)]
                wave(p, pts, max(0.0, q - 0.45), min(1.0, q), RAY, width=9, ph=-t * 4)
                hk = 1 - abs(q - 0.5) / 0.12
                if hk > 0:
                    sparkle(p, 470, yj + 110, 28 * hk, fill=WHITE)
    pill(p, 540, 372, "SHINY, LIKE A MIRROR", bump(t, at(L, 4, 0.3), at(L, 4, 0.34), at(L, 4, 0.57), at(L, 4, 0.6)), bg=MIRROR, size=44)
    pill(p, 540, 372, "INFRARED BOUNCES BACK IN", bump(t, at(L, 4, 0.6), at(L, 4, 0.64), e4 + 0.1, e4 + 0.3), bg=YEL, size=44)

# ---------------- scene 3: the weak spot (heat-camera view) ----------------
@V.scene(5)
def lid(p, t, L):
    a5, e5 = L(5)
    cx, cy, s = 540, 860, 0.8
    X = lambda x: cx + x * s
    Y = lambda y: cy + y * s
    tight = prog(t, at(L, 5, 0.7), at(L, 5, 0.86))
    heatk = 1 - 0.55 * tight
    with p.flat():
        # body cold, neck warmer, the lid hot
        p.rr([X(-170), Y(-230), X(170), Y(330)], 70 * s, fill=COOLT)
        p.rr([X(-130), Y(-190), X(130), Y(290)], 50 * s, fill=mix(COOLT, (40, 30, 120), 0.5))
        p.rr([X(-150), Y(-236), X(150), Y(-150)], 50 * s, fill=mix(COOLT, MIDT, 0.6))
        p.rr([X(-100), Y(-335), X(100), Y(-190)], 16 * s, fill=MIDT)
        g = 0.55 + 0.45 * pulse(t, 1.1)
        for rr_, kk_ in ((250, 0.16), (205, 0.3), (165, 0.48)):
            p.circle(X(0), Y(-390), rr_ * s * (0.6 + 0.4 * heatk), fill=mix(BG2, WARMT, kk_ * (0.6 + 0.4 * g) * heatk))
        p.rr([X(-114), Y(-430), X(114), Y(-330)], 20 * s, fill=mix(MIDT, WARMT, heatk))
        p.rr([X(-80), Y(-420), X(80), Y(-345)], 16 * s, fill=mix(WARMT, HOTT, heatk))
        p.rr([X(-40), Y(-410), X(40), Y(-360)], 12 * s, fill=mix(HOTT, WHITEHOT, heatk))
        off = (tight * 4) % 1.0
        for k in range(8):
            x = X(-98 + (k + off) * 28)
            if X(-100) < x < X(100):
                p.line([(x, Y(-424)), (x, Y(-338))], mix(MIDT, WARMT, 0.6), 4)
    # heat sneaking out of the lid
    n = 7 if tight < 0.5 else 3
    for j in range(n):
        u = (t * 0.6 + j / n) % 1.0
        side = (j % 3) - 1
        pts = []
        for q in range(12):
            v = q / 11 * u
            pts.append((X(side * 70) + side * 130 * v * s + math.sin(v * 9 + t * 4 + j) * 12,
                        Y(-436) - 120 * v - 30 * v * abs(side)))
        if len(pts) > 1:
            p.line(pts, mix(BG2, HOTT, 0.9 * (1 - u) * heatk + 0.1), max(3, 16 * (1 - u)))
    # heat-camera scale
    with p.flat():
        for k in range(24):
            y0 = 520 + k * 20
            p.rect([932, y0, 962, y0 + 21], fill=mix(HOTT, MIDT, k / 12) if k < 12 else mix(MIDT, COOLT, (k - 12) / 12))
    p.text((947, 496), "HOT", f2("dm", 26), WHITE)
    p.text((947, 1028), "COLD", f2("dm", 26), WHITE)
    p.text((70, 1112), "HEAT CAMERA VIEW", f2("dm", 28), MUTED, anchor="lm")
    if tight > 0:
        p.arc([X(-160), Y(-470), X(160), Y(-290)], 200, 200 + 140 * eo(tight), YEL, 8)
        a = math.radians(200 + 140 * eo(tight))
        ex_, ey_ = X(0) + 160 * s * math.cos(a), Y(-380) + 90 * s * math.sin(a)
        p.arrow((ex_ - 12 * math.sin(a), ey_ + 12 * math.cos(a)), (ex_, ey_), YEL, width=8, head=26)
    tick(p, X(190), Y(-390), 40, prog(t, at(L, 5, 0.86), at(L, 5, 0.92)))
    pill(p, 540, 372, "THE WEAK SPOT: THE LID", bump(t, a5 - 0.15, a5 + 0.15, at(L, 5, 0.3), at(L, 5, 0.33)), bg=ORANGE, size=44)
    pill(p, 540, 372, "MOST HEAT ESCAPES HERE", bump(t, at(L, 5, 0.33), at(L, 5, 0.37), at(L, 5, 0.65), at(L, 5, 0.68)), bg=YEL, size=44)
    pill(p, 540, 372, "KEEP IT SCREWED ON TIGHT", prog(t, at(L, 5, 0.68), at(L, 5, 0.72)), bg=GREEN, size=44)

# ---------------- scene 4: 1892 to 1904 ----------------
def dewar_glass(p, cx, cy, s, t, frost=0.0):
    """Dewar's silvered glass flask in a wooden stand, with a clear slit showing the liquid gas."""
    X = lambda x: cx + x * s
    Y = lambda y: cy + y * s
    p.rr([X(-175), Y(240), X(175), Y(290)], 16 * s, fill=WOOD, outline=WOOD_D, width=3)
    p.rr([X(-120), Y(-220), X(120), Y(260)], 110 * s, fill=SILVER, outline=SILVER_D, width=3)
    with p.flat():
        p.rr([X(-28), Y(-180), X(28), Y(205)], 28 * s, fill=(70, 96, 120))
        lv = Y(-30 + 4 * math.sin(t * 2))
        p.rect([X(-22), lv, X(22), Y(150)], fill=LN2)
        p.rr([X(-22), Y(110), X(22), Y(199)], 22 * s, fill=LN2)
        for k in range(5):
            u = (t * 0.8 + k / 5) % 1
            p.circle(X(-8 + (k % 3) * 8), lerp(Y(190), lv + 6, u), 4 * s + 1, fill=WHITE)
        p.line([(X(-84), Y(-150)), (X(-84), Y(170))], WHITE, max(2, 8 * s))
        p.rr([X(-134), Y(-252), X(134), Y(-212)], 14 * s, fill=GLASSC)
        p.ell([X(-96), Y(-246), X(96), Y(-222)], fill=(60, 80, 104))
    puffs = []
    for k in range(9):                               # cold vapour curling out of the top
        u = (t * 0.35 + k / 9) % 1.0
        puffs.append((X((k % 3 - 1) * 46) + math.sin(u * 6 + k) * 30 * s, Y(-236) - 170 * u * s,
                      (28 + 44 * u) * s, 255 * math.sin(math.pi * min(1, u * 1.6)) * (1 - u) ** 0.7))
    soft_puffs(p, puffs, blur=10 * s + 2)
    if frost > 0:
        for k, (dx, dy) in enumerate(((-170, -120), (160, -60), (-150, 120), (170, 150))):
            sk = frost * (0.5 + 0.5 * math.sin(t * 3 + k * 1.7))
            sparkle(p, X(dx), Y(dy), 26 * s * sk, fill=ICE)

def teacup(p, cx, cy, s, t):
    X = lambda x: cx + x * s
    Y = lambda y: cy + y * s
    p.rr([X(-110), Y(46), X(110), Y(66)], 10 * s, fill=EDGE)
    p.arc([X(50), Y(-30), X(120), Y(34)], -90, 90, WHITE, max(3, 14 * s))
    p.rr([X(-76), Y(-52), X(76), Y(52)], 26 * s, fill=WHITE)
    with p.flat():
        p.ell([X(-66), Y(-60), X(66), Y(-40)], fill=TEA)
    steam(p, X(0), Y(-64), s, t, 1.0, height=90)

def glass_bulb(p, cx, cy, r, t):
    p.line([(cx - 260, cy), (cx - r + 6, cy)], STEEL_D, 14)
    p.rr([cx - 300, cy - 16, cx - 250, cy + 16], 8, fill=WOOD)
    with p.flat():
        p.circle(cx, cy, r * 1.35, fill=mix(BG2, ORANGE, 0.22))
        p.circle(cx, cy, r, fill=mix(ORANGE, YEL, 0.5 + 0.3 * pulse(t, 0.6)))
        p.circle(cx - r * 0.35, cy - r * 0.35, r * 0.25, fill=WHITE)

@V.scene(6, 7)
def history(p, t, L):
    a6, e6 = L(6); a7, e7 = L(7)
    ent = eo(prog(t, a6 - 0.3, a6 + 0.3))
    mv = eio(prog(t, at(L, 7, 0.16), at(L, 7, 0.26)))
    dcx, dcy, ds = lerp(330, 220, mv), lerp(lerp(1500, 760, ent), 790, mv), lerp(1.0, 0.68, mv)
    dewar_glass(p, dcx, dcy + math.sin(t * 1.7) * 5, ds, t, frost=prog(t, at(L, 6, 0.7), at(L, 6, 0.76)))
    # line 6: who, when, what for
    out6 = prog(t, a7 - 0.25, a7 + 0.05)
    if t < a7 + 0.05:
        if t < a7 - 0.1:
            big_number(p, t, at(L, 6, 0.3), 1892, cx=770, cy=520, size=170, start=1850, dur=1.0)
        tk = eback(prog(t, at(L, 6, 0.5), at(L, 6, 0.56))) * (1 - out6)
        if tk > 0:
            teacup(p, 770, 790, 1.1 * tk, t)
            cross(p, 770, 790, 70 * tk, prog(t, at(L, 6, 0.54), at(L, 6, 0.6)), shake_t=t - at(L, 6, 0.54))
        pill(p, 770, 960, "NOT FOR TEA", bump(t, at(L, 6, 0.53), at(L, 6, 0.57), at(L, 6, 0.66), at(L, 6, 0.69)), bg=WHITE, size=40)
        pill(p, 770, 960, "FOR LIQUID GASES", bump(t, at(L, 6, 0.69), at(L, 6, 0.73), a7 - 0.25, a7), bg=LN2, size=40)
    pill(p, 540, 372, "JAMES DEWAR · SCOTTISH SCIENTIST", bump(t, a6 - 0.1, a6 + 0.2, at(L, 6, 0.66), at(L, 6, 0.69)), bg=WHITE, size=38)
    pill(p, 540, 372, "KEPT EXTREMELY COLD", bump(t, at(L, 6, 0.75), at(L, 6, 0.79), a7 - 0.25, a7), bg=LN2, size=44)
    # line 7: no patent; the glassblowers; Thermos
    st = prog(t, a7 + 0.05, a7 + 0.35)
    if st > 0:
        sc = lerp(2.2, 1.0, eo(st)) * ds
        x, y = dcx, dcy - 20 * ds
        fnt = f2("anton", max(8, int(62 * sc)))
        w, h = fnt.getlength("NO PATENT") / S / 2 + 26 * sc, 50 * sc
        p.rr([x - w, y - h, x + w, y + h], 14 * sc, fill=WHITE, outline=RED, width=max(3, 8 * sc))
        p.text((x, y + 2 * sc), "NO PATENT", fnt, RED)
    gb = bump(t, at(L, 7, 0.17), at(L, 7, 0.22), at(L, 7, 0.44), at(L, 7, 0.48))
    if gb > 0:
        r = lerp(16, 92, eo(prog(t, at(L, 7, 0.2), at(L, 7, 0.42)))) * eback(gb)
        glass_bulb(p, 760, 780 + math.sin(t * 2) * 4, r, t)
    pill(p, 540, 372, "2 GERMAN GLASSBLOWERS PATENTED IT", bump(t, at(L, 7, 0.16), at(L, 7, 0.2), at(L, 7, 0.74), at(L, 7, 0.77)), bg=YEL, size=36)
    fk = eback(prog(t, at(L, 7, 0.44), at(L, 7, 0.52)))
    if fk > 0:
        flask_out(p, 760, 830 + math.sin(t * 1.9) * 5, 0.6 * fk, t)
        p.arrow((380, 800), (lerp(380, 600, eo(prog(t, at(L, 7, 0.46), at(L, 7, 0.56)))), 800), YEL, width=9, head=30)
    big_number(p, t, at(L, 7, 0.45), 1904, cx=760, cy=478, size=130, start=1892, dur=0.9)
    pill(p, 760, 1090, "THERMOS", prog(t, at(L, 7, 0.62), at(L, 7, 0.67)), bg=WHITE, size=46)
    pill(p, 540, 372, "GREEK: THÉRMĒ = HEAT", prog(t, at(L, 7, 0.77), at(L, 7, 0.81)), bg=ORANGE, size=44)

# ---------------- scene 5: the lab Dewar and liquid nitrogen ----------------
@V.scene(8)
def lab(p, t, L):
    a8, e8 = L(8)
    k = eo(prog(t, a8 - 0.3, a8 + 0.3))
    dx = lerp(-700, 0, k)
    cx = 330 + dx
    puffs = []
    for j in range(16):                              # heavy cold fog spilling over the rim and down the sides
        u = (t * 0.32 + j / 16) % 1.0
        x0 = cx - 140 + (j * 53) % 280
        side = -1 if x0 < cx else 1
        puffs.append((x0 + side * 210 * u, 640 - 40 * math.sin(math.pi * min(1, u * 2)) + 420 * u * u,
                      30 + 40 * u, 200 * (1 - u) ** 1.2 * min(1, u * 6)))
    soft_puffs(p, puffs, blur=14)
    p.rr([cx - 180, 650, cx + 180, 1090], 44, fill=STEEL, outline=STEEL_D, width=3)
    with p.flat():
        p.line([(cx - 130, 700), (cx - 130, 1050)], STEEL_L, 14)
        p.rr([cx - 180, 800, cx + 180, 880], 0, fill=(232, 238, 246))
        p.ell([cx - 184, 618, cx + 184, 682], fill=STEEL_L)
        p.ell([cx - 156, 628, cx + 156, 672], fill=LN2)
        for j in range(7):
            u = (t * 1.3 + j / 7) % 1
            bx = cx - 110 + (j * 37) % 220
            p.circle(bx, 650 + math.sin(j) * 8, 8 * math.sin(math.pi * u) + 1, fill=WHITE)
    p.text((cx, 842), "LN2", f2("anton", 60), INK)
    # cold mist curling off the surface
    soft_puffs(p, [(cx - 120 + (j * 71) % 240 + math.sin(((t * 0.45 + j / 8) % 1.0) * 5 + j) * 14,
                    640 - 110 * ((t * 0.45 + j / 8) % 1.0), 26 + 24 * ((t * 0.45 + j / 8) % 1.0),
                    190 * (1 - (t * 0.45 + j / 8) % 1.0)) for j in range(10)], blur=10)
    pill(p, 540, 372, "IN LABS, IT'S CALLED A DEWAR", bump(t, a8 - 0.1, a8 + 0.2, at(L, 8, 0.33), at(L, 8, 0.36)), bg=WHITE, size=40)
    nk = eback(prog(t, at(L, 8, 0.36), at(L, 8, 0.42)))
    if nk > 0:
        p.text((770, 820), "LIQUID", f2("anton", max(8, int(64 * nk))), WHITE)
        p.text((770, 900), "NITROGEN", f2("anton", max(8, int(64 * nk))), LN2)
    big_number(p, t, at(L, 8, 0.62), -196, cx=770, cy=620, size=150, start=20, dur=1.3, fmt="{}°C")
    for j, (sx, sy) in enumerate(((620, 500), (930, 560), (640, 720), (950, 740))):
        sk = prog(t, at(L, 8, 0.75), at(L, 8, 0.8)) * (0.5 + 0.5 * math.sin(t * 3 + j * 1.9))
        sparkle(p, sx, sy, 22 * sk, fill=ICE)
    pill(p, 540, 372, "THAT'S COLD", prog(t, at(L, 8, 0.8), at(L, 8, 0.84)), bg=LN2, size=44)

# ---------------- scene 6: A, B or C ----------------
COLS = (200, 540, 880)
CHOICES = (("TEA", TEA, TEA_L, False, 1.0), ("COFFEE", COFFEE, COFFEE_L, False, 1.0), ("ICE COLD", COLD, COLD_L, True, 0.0))

@V.scene(9, 14)
def outro(p, t, L):
    a9, _ = L(9); a13, _ = L(13); a14, _ = L(14)
    act = (L(10)[0] - 0.1, L(11)[0] - 0.1, L(12)[0] - 0.1, a13 - 0.1)
    for i, cx in enumerate(COLS):
        k = eo(prog(t, a9 - 0.2 + i * 0.15, a9 + 0.25 + i * 0.15))
        if k <= 0: continue
        yo = lerp(760, 0, k) + math.sin(t * 2.4 + i) * 5
        active = act[i] <= t < act[i + 1]
        p.rr([cx - 115, 432 + yo, cx + 115, 1092 + yo], 30, fill=CARD, outline=YEL if active else SLATE_L, width=8 if active else 3, shadow=True)
        name, liq, liq_l, ice, stm = CHOICES[i]
        flask(p, cx, 822 + yo, 0.5, t, liquid=liq, liquid_l=liq_l, level=-80, cap=False, heat=False, ice=ice, steam_k=stm, seed=i)
        if ice:
            for j, (sx, sy) in enumerate(((-70, -230), (64, -250))):
                sparkle(p, cx + sx, 822 + yo + sy, 16 * (0.5 + 0.5 * math.sin(t * 3 + j)), fill=ICE)
        p.circle(cx, 492 + yo, 40, fill=YEL)
        p.text((cx, 495 + yo), "ABC"[i], f2("anton", 56), INK)
        p.text((cx, 1040 + yo), name, f2("anton", 46), WHITE)
    pill(p, 540, 372, "WHAT'S GOING IN YOURS?", bump(t, a9 - 0.3, a9 - 0.05, a13 - 0.2, a13), bg=WHITE, size=44)
    pill(p, 540, 372, "COMMENT A, B OR C", bump(t, a13 - 0.1, a13 + 0.2, a14 - 0.1, a14 + 0.1), bg=YEL, size=46)
    fk = prog(t, a14 + 0.05, a14 + 0.4)
    pill(p, 575, 372, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, 372, fk, t, a14 + 0.05)

@V.sounds
def cues(L):
    a1, _ = L(1); a2, _ = L(2); a4, _ = L(4)
    out = [(0.05, "pop"), (0.5, "ding")]
    out += [(at(L, 1, 0.0), "whoosh"), (at(L, 1, 0.19), "whoosh"), (at(L, 1, 0.27), "pop"), (at(L, 1, 0.36), "whoosh")]
    out += [(at(L, 1, 0.6), "pop"), (at(L, 1, 0.63), "boing")]
    out += [(a2, "whoosh"), (at(L, 2, 0.21), "pop"), (at(L, 2, 0.46), "pop"), (at(L, 2, 0.74), "whoosh"), (at(L, 2, 0.9), "boing")]
    out += [(at(L, 3, f), "pop") for f in (0.26, 0.43, 0.62)]
    out += [(at(L, 4, 0.06), "thud"), (at(L, 4, 0.13), "thud"), (at(L, 4, 0.25), "whoosh")]
    out += [(at(L, 4, 0.36) + 0.6 + j * 0.55, "ding") for j in range(3)]
    out += [(L(5)[0], "pop"), (at(L, 5, 0.33), "pop"), (at(L, 5, 0.7), "whoosh"), (at(L, 5, 0.86), "ding")]
    out += [(at(L, 6, 0.3) + 1.0, "ding"), (at(L, 6, 0.54), "thud"), (at(L, 6, 0.69), "pop")]
    out += [(L(7)[0] + 0.3, "thud"), (at(L, 7, 0.17), "pop"), (at(L, 7, 0.45), "pop"), (at(L, 7, 0.45) + 0.9, "ding"), (at(L, 7, 0.62), "pop"), (at(L, 7, 0.77), "pop")]
    out += [(L(8)[0], "pop"), (at(L, 8, 0.36), "pop"), (at(L, 8, 0.62) + 1.3, "ding")]
    out += [(L(9)[0] - 0.2, "pop"), (L(10)[0], "pop"), (L(11)[0], "pop"), (L(12)[0], "pop"), (L(13)[0], "pop"), (L(14)[0] + 0.1, "pop")]
    return out

if __name__ == "__main__":
    V.main()
