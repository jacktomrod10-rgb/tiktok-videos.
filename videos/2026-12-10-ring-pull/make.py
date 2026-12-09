"""Episode 29 (long): How does a can's ring pull open it? Posts 07:00 on 10 Dec 2026.
    python3 -I videos/2026-12-10-ring-pull/make.py tts | stills ... | render videos/2026-12-10-ring-pull.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "ring-pull", episode=29, title="How does a can's *ring pull* open it?",
    lines=[
        "You pull the tab up. It pushes the lid down.",
        "The tab is a lever. It's riveted to the lid, and its nose presses down on the metal.",
        "First, a crack opens under the nose, and the gas rushes out with that hiss.",
        "Keep lifting, and the nose shoves a flap of the lid down into the can.",
        "That flap is outlined by a groove scored into the metal, so it tears exactly along that line.",
        "But the groove stops short. The uncut strip becomes a hinge, so the flap stays on.",
        "That's the genius bit. Cans used to need a separate opener to punch holes in the top.",
        "In nineteen fifty-nine, Ermal Fraze forgot his at a picnic, and went on to invent a tab that pulled right off.",
        "But people dropped the sharp tabs everywhere. They cut bare feet, and some were swallowed after falling into the can.",
        "So Reynolds Metals engineer Daniel Cudzik designed a tab that stays on. It launched in nineteen seventy-five.",
        "Do you snap the tab off when you've finished? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "You pull the tab *up*. It pushes the lid *down*.",
        "The tab is a *lever*. It's *riveted* to the lid, and its *nose* presses down on the metal.",
        "First, a *crack* opens under the nose, and the gas rushes out with that *hiss*.",
        "Keep lifting, and the nose *shoves* a flap of the lid down into the *can*.",
        "That flap is outlined by a *groove* scored into the metal, so it *tears* exactly along that line.",
        "But the groove stops *short*. The uncut strip becomes a *hinge*, so the flap *stays* on.",
        "That's the *genius* bit. Cans used to need a separate *opener* to punch holes in the top.",
        "In *1959*, Ermal *Fraze* forgot his at a *picnic*, and went on to invent a tab that pulled right *off*.",
        "But people dropped the sharp tabs *everywhere*. They cut bare *feet*, and some were *swallowed* after falling into the can.",
        "So Reynolds Metals engineer Daniel *Cudzik* designed a tab that *stays* on. It launched in *1975*.",
        "Do you *snap* the tab off when you've finished? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)


from PIL import ImageDraw as _ID, ImageChops as _IC
from studio.kit import _phrase_spans, _phrases

# ---------------- palette ----------------
ALU, ALU_D, ALU_L = (200, 206, 216), (122, 132, 150), (238, 242, 247)
LID, LIDTOP = (172, 180, 194), (184, 192, 206)
TABC = (226, 231, 238)
CANP, CANP_D = (34, 150, 168), (22, 104, 120)
GAS = (24, 36, 56)
DRINK, DRINK_L, DRINK_D = (150, 72, 32), (188, 104, 48), (70, 32, 16)
BUBBLE = (255, 226, 180)
SKIN, SKIN_D, NAIL = (236, 188, 156), (200, 146, 116), (250, 224, 212)
SAND, SAND_D = (226, 202, 150), (196, 170, 120)
CHECK_R, CHECK_W = (214, 68, 72), (244, 236, 228)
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

def rot(x, y, a):
    c, s = math.cos(a), math.sin(a)
    return x * c - y * s, x * s + y * c

def rr_pts(x0, y0, x1, y1, r, n=7):
    """Rounded-rectangle outline as polygon points (clockwise from top-left)."""
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def clip_box(p, box, r, draw):
    """Draw into a separate layer and keep only what falls inside a rounded box (a close-up window)."""
    layer = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    q = Pen(layer)
    q.shade = p.shade
    draw(q)
    b = (int(box[0] * S), int(box[1] * S), int(box[2] * S), int(box[3] * S))
    piece = layer.crop(b)
    m = Image.new("L", piece.size, 0)
    _ID.Draw(m).rounded_rectangle([0, 0, piece.size[0] - 1, piece.size[1] - 1], radius=int(r * S), fill=255)
    piece.putalpha(_IC.multiply(piece.getchannel("A"), m))
    p.img.alpha_composite(piece, (b[0], b[1]))

# ---------------- side cut-away of a can top ----------------
RY, WL, WR, BOT, HEAD = 700, 150, 930, 1130, 70
RX, HX, PL, TA, TN, TT = 540, 564, 250, 260, 150, 18

def finger(p, tip, sc=1.0, ang=0.25):
    dx, dy = -math.cos(ang), math.sin(ang)
    base = (tip[0] + dx * 320 * sc, tip[1] + dy * 320 * sc)
    with p.flat():
        p.line([base, tip], SKIN_D, 62 * sc)
        p.line([base, tip], SKIN, 54 * sc)
        p.circle(tip[0], tip[1], 27 * sc, fill=SKIN)
        nx, ny = tip[0] - 30 * sc, tip[1] - 14 * sc
        p.ell([nx - 22 * sc, ny - 11 * sc, nx + 14 * sc, ny + 9 * sc], fill=NAIL)

LW0, LW1, SH = WL + 44, WR - 44, 110
FLAPC, FLAPC_D = (126, 182, 240), (70, 120, 180)

def _shoulder(u, left=True, inset=16.0):
    k = eio(clamp(u))
    if left: return lerp(LW0 + inset - 16, WL + inset, k), RY + SH * u
    return lerp(LW1 - inset + 16, WR - inset, k), RY + SH * u

def can_side(p, t, th, crack=0.0, ox=540, oy=700, sc=1.0, cx0=540, show_finger=True, pressure=1.0, bot=BOT):
    """Cut-away of the top of a can. th = tab angle (radians, ring end up). Returns key screen points."""
    X = lambda x: ox + (x - cx0) * sc
    Y = lambda y: oy + (y - RY) * sc
    xn = RX + TN * math.cos(th)
    tanphi = max(0.0, TN * math.sin(th) - 2 - crack) / max(10.0, xn - HX)
    phi = min(math.atan(tanphi), math.radians(82))
    yb = min(Y(bot), 1150)
    by = (yb - oy) / sc + RY
    us = [i / 14 for i in range(15)]
    with p.flat():
        # the can's necked shoulder: outer paint, then the inside (drink below, gas above)
        outer = [_shoulder(u, True, 0) for u in us] + [(WL, by), (WR, by)] + [_shoulder(u, False, 0) for u in reversed(us)]
        p.poly([(X(x), Y(y - 10 * (1 - u))) for (x, y), u in zip(outer, us + [1, 1] + list(reversed(us)))], CANP)
        inner = [_shoulder(u, True) for u in us] + [(WL + 16, by), (WR - 16, by)] + [_shoulder(u, False) for u in reversed(us)]
        p.poly([(X(x), Y(y)) for x, y in inner], DRINK)
        uh = HEAD / SH
        ug = [uh * i / 8 for i in range(9)]
        gas = [_shoulder(u, True) for u in ug] + [_shoulder(u, False) for u in reversed(ug)]
        p.poly([(X(x), Y(y)) for x, y in gas], GAS)
        xl, xr = _shoulder(uh, True)[0], _shoulder(uh, False)[0]
        p.rect([X(xl), Y(RY + HEAD), X(xr), Y(RY + HEAD + 8)], fill=DRINK_L)
        p.line([(X(x), Y(y)) for x, y in [_shoulder(u, True) for u in us] + [(WL + 16, by)]], CANP_D, 4 * sc)
        p.line([(X(x), Y(y)) for x, y in [_shoulder(u, False) for u in us] + [(WR - 16, by)]], CANP_D, 4 * sc)
        p.line([(X(WL + 6), Y(RY + SH + 20)), (X(WL + 6), Y(by - 10))], mix(CANP, WHITE, 0.35), 5 * sc)
        p.rr([X(LW0 - 14), Y(RY - 40), X(LW0 + 22), Y(RY + 8)], 12 * sc, fill=ALU)
        p.rr([X(LW1 - 22), Y(RY - 40), X(LW1 + 14), Y(RY + 8)], 12 * sc, fill=ALU)
        # bubbles rising through the drink
        span = bot - (RY + HEAD) - 30
        for k in range(18):
            bx = WL + 50 + (k * 137) % (WR - WL - 100)
            by = bot - 12 - ((t * 60 * (0.7 + 0.15 * (k % 3)) + k * 53) % span)
            if Y(by) < yb - 6:
                p.circle(X(bx), Y(by), (4 + (k % 3) * 2) * sc, fill=mix(DRINK, BUBBLE, 0.5))
        # gas pressure pushing up on the lid
        if pressure > 0.03:
            for bx in (250, 390, 700, 850):
                ln = 46 * pressure
                p.arrow((X(bx), Y(RY + 60)), (X(bx), Y(RY + 60 - ln)), mix(GAS, ORANGE, 0.95), 6 * sc, 18 * sc * min(1, pressure * 2))
        # lid: fixed pieces either side of the flap
        p.rect([X(LW0), Y(RY - 6), X(HX), Y(RY + 6)], fill=LID)
        p.rect([X(HX + PL), Y(RY - 6), X(LW1), Y(RY + 6)], fill=LID)
        c, s = math.cos(phi), math.sin(phi)
        py = RY + crack
        px0 = HX + crack * 0.7
        pts = [(px0 + u * c - v * s, py + u * s + v * c) for u, v in ((0, -7), (PL, -7), (PL, 7), (0, 7))]
        p.poly([(X(x), Y(y)) for x, y in pts], FLAPC_D)
        pts = [(px0 + u * c - v * s, py + u * s + v * c) for u, v in ((2, -5), (PL - 2, -5), (PL - 2, 5), (2, 5))]
        p.poly([(X(x), Y(y)) for x, y in pts], FLAPC)
        if phi < 0.02 and crack < 0.5:
            for x in (HX, HX + PL):
                p.poly([(X(x - 5), Y(RY - 6)), (X(x + 5), Y(RY - 6)), (X(x), Y(RY + 1))], ALU_D)
        # rivet
        p.rr([X(RX - 14), Y(RY - 18), X(RX + 14), Y(RY - 2)], 6 * sc, fill=ALU_D)
    d = (math.cos(th), math.sin(th))
    n = (-math.sin(th), math.cos(th))
    pv = (RX, RY - 14)
    ring = (pv[0] - TA * d[0], pv[1] - TA * d[1])
    nose = (pv[0] + TN * d[0], pv[1] + TN * d[1])
    if show_finger:
        tip = (ring[0] - d[0] * 4 + n[0] * 22, ring[1] - d[1] * 4 + n[1] * 22)
        finger(p, (X(tip[0]), Y(tip[1])), sc)
    h = TT / 2
    poly = [(ring[0] - n[0] * h, ring[1] - n[1] * h), (nose[0] - n[0] * h, nose[1] - n[1] * h),
            (nose[0] + n[0] * h, nose[1] + n[1] * h), (ring[0] + n[0] * h, ring[1] + n[1] * h)]
    with p.flat():
        p.poly([(X(x), Y(y)) for x, y in poly], TABC)
        p.circle(X(ring[0]), Y(ring[1]), h * sc, fill=TABC)
        p.circle(X(nose[0]), Y(nose[1]), h * sc, fill=TABC)
        p.line([(X(ring[0] - n[0] * (h - 2)), Y(ring[1] - n[1] * (h - 2))), (X(nose[0] - n[0] * (h - 2)), Y(nose[1] - n[1] * (h - 2)))], ALU_L, 3 * sc)
        p.line([(X(ring[0] + n[0] * (h - 2)), Y(ring[1] + n[1] * (h - 2))), (X(nose[0] + n[0] * (h - 2)), Y(nose[1] + n[1] * (h - 2)))], ALU_D, 3 * sc)
        p.circle(X(RX), Y(RY - 14), 7 * sc, fill=ALU_D)
    pe = (px0 + PL * c, py + PL * s)
    return dict(ring=(X(ring[0]), Y(ring[1])), nose=(X(nose[0]), Y(nose[1])), crack=(X(HX + crack * 0.35), Y(RY)),
                rivet=(X(RX), Y(RY - 14)), panel_end=(X(pe[0]), Y(pe[1])), phi=phi, X=X, Y=Y)

def gas_jets(p, x, y, t, k, sc=1.0):
    """Gas streaming from under the lid, out through the crack and up (k: 0..1 strength)."""
    if k <= 0: return
    col = mix(GAS, (235, 242, 250), 0.85 * clamp(k))
    for side in (-1, 1):
        for j, spread in enumerate((0.6, 1.0)):
            path = [(x + side * 110 * spread * sc, y + 55 * sc), (x + side * 4 * sc, y + 6 * sc),
                    (x + side * 20 * spread * sc, y - 60 * sc), (x + side * 90 * spread * sc, y - 190 * sc)]
            flow_dots(p, path, t + j * 0.37 + (side > 0) * 0.2, speed=1.3, n=7, r=max(2, 6 * sc * (0.5 + 0.5 * k)), fill=col)

def sound_arcs(p, x, y, t, k, sc=1.0, col=WHITE):
    if k <= 0: return
    for i in range(3):
        u = ((t * 1.8) + i / 3) % 1.0
        r = (40 + 60 * u) * sc
        p.arc([x - r, y - r, x + r, y + r], 200, 340, mix(BG1, col, k * (1 - u)), 6 * sc)

# ---------------- top view of a can lid ----------------
OPEN_B, OPEN_A, OPEN_K, OPEN_C = 105, 105, 0.3, -175
S0 = math.pi / 2 - 0.35          # the score starts under the tab's nose...
HINGE = 0.9                        # ...and stops short of where it began: the uncut hinge
S1 = S0 + 2 * math.pi - HINGE

def op_pt(s):
    return (OPEN_A * (1 - OPEN_K * math.sin(s)) * math.cos(s), OPEN_C + OPEN_B * math.sin(s))

def top_lid(p, cx, cy, sc, t, fold=0.0, tracer=0.0, hinge=0.0, tab_rot=0.0, tab_lift=0.0, tab_off=None,
            panel_hl=0.0, show_tab=True, flat_top=False, holes=()):
    T = lambda x, y: (cx + x * sc, cy + y * sc)
    with p.flat():
        p.circle(cx, cy, 332 * sc, fill=ALU_D)
        p.circle(cx, cy, 324 * sc, fill=ALU)
        p.circle(cx, cy, 300 * sc, fill=LIDTOP)
        p.circle(cx, cy, 284 * sc, outline=mix(LIDTOP, ALU_D, 0.6), width=3 * sc)
        for (hx, hy, ang, k) in holes:           # triangular holes punched by an old opener
            if k <= 0: continue
            r = 46 * eback(clamp(k))
            tri = [rot(0, -r, ang), rot(r * 0.95, r * 0.6, ang), rot(-r * 0.95, r * 0.6, ang)]
            p.poly([T(hx + a, hy + b) for a, b in tri], DRINK_D)
        if flat_top:
            return
        ring = [op_pt(S0 + 2 * math.pi * i / 72) for i in range(73)]
        flap = mix(mix(LIDTOP, FLAPC, 0.7), (200, 226, 255), panel_hl)
        if fold > 0:
            p.poly([T(x, y) for x, y in ring], DRINK_D)
            yb = OPEN_C + OPEN_B
            f = 1 - 0.82 * eio(clamp(fold))
            pan = [(x * (1 - 0.15 * fold), yb + (y - yb) * f) for x, y in ring]
            p.poly([T(x, y) for x, y in pan], mix(flap, DRINK, 0.45 * fold))
        else:
            p.poly([T(x, y) for x, y in ring], flap)
        if fold < 0.5:
            score = [T(*op_pt(S0 + (S1 - S0) * i / 80)) for i in range(81)]
            p.line(score, mix(ALU_D, INK, 0.2), 5 * sc)
        if tracer > 0:
            m = max(2, int(80 * tracer))
            tr = [T(*op_pt(S0 + (S1 - S0) * tracer * i / m)) for i in range(m + 1)]
            p.line(tr, YEL, 8 * sc)
            hx, hy = tr[-1]
            if tracer < 1:
                p.circle(hx, hy, 18 * sc * (0.8 + 0.2 * math.sin(t * 30)), fill=mix(LIDTOP, YEL, 0.5))
                p.circle(hx, hy, 9 * sc, fill=WHITE)
        if hinge > 0:
            hs = [T(*op_pt(S1 + HINGE * i / 20)) for i in range(21)]
            p.line(hs, mix(LIDTOP, GREEN, hinge), 18 * sc)
    if show_tab:
        ox, oy, oa = (0, 0, 0) if tab_off is None else tab_off
        ca = math.radians(tab_rot) + oa
        fl = math.cos(clamp(tab_lift, 0, 1.4))
        def TT_(x, y):
            x2, y2 = rot(x, y * fl, ca)
            return T(x2 + ox, y2 + oy)
        body = rr_pts(-72, -30, 72, 248, 64)
        nose = rr_pts(-44, -92, 44, 40, 38)
        hole = rr_pts(-46, 118, 46, 222, 42)
        if tab_off is None:
            p.shadow([cx - 72 * sc, cy - 88 * sc * fl, cx + 72 * sc, cy + 248 * sc * fl], 50 * sc, dy=8, blur=10, alpha=70)
        with p.flat():
            p.poly([TT_(x, y) for x, y in body], ALU_D)
            p.poly([TT_(x, y) for x, y in nose], ALU_D)
            p.poly([TT_(x * 0.96, y * 0.98 - 2) for x, y in body], TABC)
            p.poly([TT_(x * 0.92, y * 0.97 + 1) for x, y in nose], TABC)
            p.poly([TT_(x, y) for x, y in hole], LIDTOP if tab_off is None else BG2)
            p.line([TT_(x, y) for x, y in hole] + [TT_(*hole[0])], ALU_D, 3 * sc)
            rx, ry = TT_(0, 0)
            p.circle(rx, ry, 18 * sc, fill=ALU_D)
            p.circle(rx, ry, 11 * sc, fill=ALU_L)

# ---------------- other props ----------------
def church_key(p, x, y, ang, sc=1.0):
    """Flat old-style can opener: a bar with a hooked point at the tip (x, y)."""
    L, Wd = 360 * sc, 58 * sc
    pts = [(0, 0), (-30 * sc, -Wd / 2), (-L, -Wd / 2), (-L - 20 * sc, 0), (-L, Wd / 2), (-40 * sc, Wd / 2)]
    with p.flat():
        p.poly([(x + a, y + b) for a, b in (rot(px, py, ang) for px, py in pts)], ALU_D)
        inner = [(-60 * sc, -Wd / 2 + 8 * sc), (-L + 10 * sc, -Wd / 2 + 8 * sc), (-L + 10 * sc, Wd / 2 - 8 * sc), (-60 * sc, Wd / 2 - 8 * sc)]
        p.poly([(x + a, y + b) for a, b in (rot(px, py, ang) for px, py in inner)], ALU)
        hx, hy = rot(-L + 70 * sc, 0, ang)
        p.circle(x + hx, y + hy, 16 * sc, fill=ALU_D)

def old_tab(p, x, y, ang, sc=1.0, col=ALU):
    """Removable pull tab: a ring with a tapered strip of torn lid."""
    with p.flat():
        tail = [rot(14, -12, ang), rot(70, -24, ang), rot(130, -18, ang), rot(178, 0, ang), rot(130, 18, ang), rot(70, 24, ang), rot(14, 12, ang)]
        p.poly([(x + a * sc, y + b * sc) for a, b in tail], mix(col, ALU_D, 0.3))
        p.line([(x + a * sc, y + b * sc) for a, b in (rot(30, 0, ang), rot(150, 0, ang))], mix(col, WHITE, 0.4), 3 * sc)
        p.circle(x, y, 20 * sc, outline=col, width=8 * sc)

def side_can(p, cx, top, w=150, h=250, open_hole=False, tab=None):
    """Small upright can, side view."""
    x0, x1 = cx - w / 2, cx + w / 2
    p.rr([x0, top, x1, top + h], 18, fill=CANP)
    with p.flat():
        p.rr([x0 + 6, top - 12, x1 - 6, top + 8], 8, fill=ALU)
        p.rr([x0 + 10, top + h - 14, x1 - 10, top + h + 6], 8, fill=ALU_D)
        p.line([(x0 + 22, top + 30), (x0 + 22, top + h - 30)], mix(CANP, WHITE, 0.4), 8)

def foot(p, cx, cy, sc=1.0):
    """Sole of a bare foot seen from above/below (generic shape)."""
    with p.flat():
        for col, g in ((INK, 7), (SKIN_D, 4), (SKIN, 0)):
            p.ell([cx - (62 + g) * sc, cy - (60 + g) * sc, cx + (62 + g) * sc, cy + (150 + g) * sc], fill=col)
            p.ell([cx - (70 + g) * sc, cy - (150 + g) * sc, cx + (70 + g) * sc, cy + (10 + g) * sc], fill=col)
            for dx, r in ((-52, 26), (-14, 20), (16, 18), (42, 16), (62, 13)):
                p.circle(cx + dx * sc, cy - (172 - abs(dx) * 0.5) * sc, (r + g) * sc, fill=col)

def warn_sign(p, cx, cy, k, sc=1.0):
    if k <= 0: return
    r = 70 * eback(clamp(k)) * sc
    with p.flat():
        p.poly([(cx, cy - r), (cx + r * 1.05, cy + r * 0.8), (cx - r * 1.05, cy + r * 0.8)], YEL)
        p.text((cx, cy + r * 0.2), "!", f2("anton", int(r * 1.1) + 1), INK)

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
QTEXT = "DO YOU SNAP THE TAB OFF?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 150, TOP, kq, t, sc0=0.36)
        pill(p, 580, TOP, QTEXT, kq, bg=WHITE, size=36)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: pull up, lid goes down ----------------
def s1_theta(t):
    a1 = V.L(1)[0]
    th = math.radians(48) * eio(prog(t, 0.2, 1.45))
    back = eio(prog(t, a1 - 0.35, a1 + 0.15))
    th = th * (1 - back)
    th += math.radians(9) * eio(prog(t, P(1, 2) - 0.1, P(1, 2) + 1.4))
    return th

@V.scene(0, 1)
def hook(p, t, L):
    a1, e1 = L(1)
    th = s1_theta(t)
    first = t < a1 - 0.35
    crack = 6 * prog(t, 0.3, 0.5) if first else (6 * (1 - prog(t, a1 - 0.35, a1 + 0.15)) if t < a1 + 0.2 else 0.0)
    pres = (1 - prog(t, 0.5, 1.1)) if first else prog(t, a1 - 0.3, a1 + 0.2)
    k = can_side(p, t, th, crack=crack, pressure=pres)
    if first:
        gas_jets(p, k["crack"][0], k["crack"][1], t, bump(t, 0.35, 0.55, 1.3, 1.9), sc=0.8)
    # 0 s: PULL UP / LID GOES DOWN
    ku = bump(t, 0.05, 0.35, a1 - 0.5, a1 - 0.3)
    pill(p, 300, 520, "PULL UP", ku, bg=YEL, size=44)
    if ku > 0.5:
        rx, ry = k["ring"]
        p.arrow((rx - 10, ry - 30), (rx - 10, ry - 30 - 80 * eo(clamp((ku - 0.5) * 2)) * (0.85 + 0.15 * pulse(t, 0.6))), YEL, 12, 34)
    kd = bump(t, P(0, 1) - 0.1, P(0, 1) + 0.2, a1 - 0.5, a1 - 0.3)
    pill(p, 760, 1060, "LID GOES DOWN", kd, bg=RED, fg=WHITE, size=40)
    if kd > 0.5:
        ex, ey = k["panel_end"]
        p.arrow((ex + 70, ey - 140), (ex + 70, ey - 140 + 110 * eo(clamp((kd - 0.5) * 2))), RED, 12, 34)
    # rewind marker between the two takes
    kr = bump(t, a1 - 0.45, a1 - 0.3, a1 + 0.2, a1 + 0.4)
    if kr > 0:
        for i in range(2):
            x = 150 + i * 44
            p.poly([(x, 560), (x + 40, 535), (x + 40, 585)], mix(BG1, WHITE, kr))
    # replay with labels: lever, rivet, nose
    kl = bump(t, a1 + 0.1, a1 + 0.4, P(1, 1) - 0.15, P(1, 1) + 0.05)
    if kl > 0:
        bracket_x0, bracket_x1 = 280, 690
        c = (bracket_x0 + bracket_x1) / 2
        a = c - (c - bracket_x0) * eo(kl); b = c + (bracket_x1 - c) * eo(kl)
        p.line([(a, 640), (a, 612), (b, 612), (b, 640)], YEL, 6)
        pill(p, 485, 556, "LEVER", kl, bg=YEL, size=44)
    kv = bump(t, P(1, 1) - 0.05, P(1, 1) + 0.25, P(1, 2) - 0.15, P(1, 2) + 0.05)
    if kv > 0:
        pill(p, 540, 540, "RIVET", kv, bg=WHITE, size=44)
        rx, ry = k["rivet"]
        p.arrow((540, 585), (rx, ry - 26 - 6 * pulse(t, 0.5)), WHITE, 9, 28)
        u = (t * 1.4) % 1.0
        p.circle(rx, ry + 6, lerp(22, 50, u), outline=mix(BG1, WHITE, kv * (1 - u)), width=5)
    kn = prog(t, P(1, 2), P(1, 2) + 0.3)
    if kn > 0:
        pill(p, 760, 540, "NOSE PRESSES DOWN", kn, bg=YEL, size=38)
        nx, ny = k["nose"]
        p.arrow((nx + 6, 590), (nx + 6, ny - 24 - 10 * pulse(t, 0.5)), YEL, 10, 30)
    early_asks(p, t)

# ---------------- scene 2: close-up, the crack and the hiss, then the flap goes in ----------------
WIN = (70, 452, 1010, 1140)

def s2_theta(t):
    p21, p31 = P(2, 1), P(3, 1)
    th = math.radians(8) * eio(prog(t, p21 - 0.3, p21 + 0.5))
    th += math.radians(40) * eio(prog(t, p31 - 0.2, p31 + 1.8))
    return th

@V.scene(2, 3)
def closeup(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    p21, p22, p31 = P(2, 1), P(2, 2), P(3, 1)
    th = s2_theta(t)
    crack = 10 * eo(prog(t, p21 + 0.1, p21 + 0.5))
    pres = 1 - 0.85 * prog(t, p21 + 0.4, p22 + 1.0)
    zb = eio(prog(t, a3 - 0.3, p31 + 1.2))          # pull back as the flap goes in
    sc, cx0, oy = lerp(2.1, 1.3, zb), lerp(585, 640, zb), lerp(700, 610, zb)
    info = {}
    def draw(q):
        with q.flat():
            q.rect(list(WIN), fill=BG1)
        k = can_side(q, t, th, crack=crack, ox=540, oy=oy, sc=sc, cx0=cx0, pressure=pres, bot=BOT + 200)
        info.update(k)
        cx, cy = k["crack"]
        gas_jets(q, cx, cy, t, bump(t, p21 + 0.3, p21 + 0.6, p22 + 1.0, a3), sc=sc * 0.8)
        if bump(t, p21 + 0.3, p21 + 0.5, p21 + 1.1, p21 + 1.4) > 0:
            sparkle(q, cx + 14, cy + 12, 26 * bump(t, p21 + 0.3, p21 + 0.5, p21 + 1.1, p21 + 1.4) * (0.7 + 0.3 * math.sin(t * 20)))
        # ripples where the flap enters the drink
        if k["phi"] > 0.2:
            X, Y = k["X"], k["Y"]
            xs = HX + (HEAD - crack) / math.tan(k["phi"])
            if xs < WR - 30:
                for i in range(2):
                    u = ((t * 1.5) + i * 0.5) % 1.0
                    r = lerp(20, 90, u)
                    q.arc([X(xs) - r, Y(RY + HEAD) - r * 0.3, X(xs) + r, Y(RY + HEAD) + r * 0.3], 0, 360, mix(DRINK, BUBBLE, 0.7 * (1 - u)), 4)
    clip_box(p, WIN, 34, draw)
    with p.flat():
        p.rr([WIN[0] - 4, WIN[1] - 4, WIN[2] + 4, WIN[3] + 4], 38, outline=ALU_D, width=6)
    pill(p, 230, WIN[1] + 4, "CLOSE-UP", eo(prog(t, a2 - 0.3, a2 + 0.1)), bg=ALU_D, fg=WHITE, size=28)
    cx, cy = info["crack"]
    kc = bump(t, p21 + 0.2, p21 + 0.5, p22 - 0.1, p22 + 0.1)
    pill(p, 280, 930, "CRACK", kc, bg=YEL, size=48)
    if kc > 0.5:
        p.arrow((330, 890), (cx - 14, cy + 30), YEL, 10, 30)
    kh = bump(t, p22 + 0.2, p22 + 0.5, a3 - 0.3, a3 - 0.1)
    pill(p, 300, 930, "PSSST: GAS OUT", kh, bg=WHITE, size=42)
    pill(p, 770, 930, "PRESSURE DROPS", bump(t, p22 + 0.8, p22 + 1.1, a3 - 0.3, a3 - 0.1), bg=ORANGE, size=34)
    sound_arcs(p, cx + 4, cy - 70, t, bump(t, p21 + 0.4, p21 + 0.7, a3 - 0.3, a3), sc=1.3)
    kf = prog(t, p31 + 0.6, p31 + 0.9)
    pill(p, 540, 1080, "FLAP PUSHED INTO THE CAN", kf, bg=YEL, size=36)
    tick(p, 900, 560, 40, prog(t, p31 + 1.6, p31 + 1.9))
    kl = bump(t, a3 - 0.2, a3 + 0.1, p31 + 0.4, p31 + 0.6)
    pill(p, 300, 560, "KEEP LIFTING", kl, bg=YEL, size=40)
    early_asks(p, t)

# ---------------- scene 3: top view, the score line and the hinge ----------------
LC = (540, 720)

@V.scene(4, 5)
def score(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5)
    p41 = P(4, 1)
    p50, p51, p52 = P(5, 0), P(5, 1), P(5, 2)
    kin = eo(prog(t, a4 - 0.5, a4 + 0.2))
    cy = LC[1] + lerp(80, 0, kin)
    hl = bump(t, a4 + 0.1, a4 + 0.4, a4 + 1.6, a4 + 2.0)
    tr = eio(prog(t, p41 + 0.1, p41 + 1.9))
    hinge = bump(t, p50 + 0.4, p50 + 0.7, 99, 100) * (0.75 + 0.25 * pulse(t, 0.7))
    fold = eio(prog(t, p52 - 0.1, p52 + 0.9))
    lift = 0.9 * eio(prog(t, p52 - 0.2, p52 + 0.6))
    top_lid(p, LC[0], cy, 1.0, t, fold=fold, tracer=tr if fold < 0.4 else 0, hinge=hinge, panel_hl=hl, tab_lift=lift)
    # labels
    kg = bump(t, a4 + 0.5, a4 + 0.8, p41 - 0.1, p41 + 0.1)
    pill(p, 540, 1100, "SCORED GROOVE", kg, bg=WHITE, size=38)
    if kg > 0.5:
        gx, gy = LC[0] + op_pt(math.pi)[0], cy + op_pt(math.pi)[1]
        p.arrow((300, 1050), (gx - 16, gy + 20), WHITE, 8, 26)
    pill(p, 540, 1100, "TEARS ALONG THE LINE", bump(t, p41 + 0.2, p41 + 0.5, a5 - 0.2, a5), bg=YEL, size=38)
    hx, hy = op_pt(S1 + HINGE * 0.3)
    hx, hy = LC[0] + hx, cy + hy
    ks = bump(t, p50 + 0.4, p50 + 0.7, p51 - 0.1, p51 + 0.1)
    pill(p, 540, 1100, "STOPS SHORT", ks, bg=RED, fg=WHITE, size=40)
    kh = prog(t, p51, p51 + 0.3)
    if kh > 0:
        pill(p, 830, 560, "HINGE", kh, bg=GREEN, size=44)
        p.arrow((800, 596), (hx + 22, hy - 12), GREEN, 9, 28)
    kst = prog(t, p52 + 0.6, p52 + 0.9)
    pill(p, 540, 1100, "FLAP STAYS ON", kst, bg=GREEN, size=40)
    tick(p, 270, 470, 40, prog(t, p52 + 0.9, p52 + 1.2))
    if hinge > 0:
        sparkle(p, hx + 40, hy + 30, 16 * (0.6 + 0.4 * math.sin(t * 6)), GREEN)

# ---------------- scene 4: the genius bit, the old opener, 1959 ----------------
def checks(p, box, sq=62):
    x0, y0, x1, y1 = box
    with p.flat():
        p.rect(list(box), fill=CHECK_W)
        j = 0
        y = y0
        while y < y1:
            i = 0
            x = x0
            while x < x1:
                if (i + j) % 2 == 0:
                    p.rect([x, y, min(x1, x + sq), min(y1, y + sq)], fill=CHECK_R)
                x += sq; i += 1
            y += sq; j += 1

@V.scene(6, 7)
def history(p, t, L):
    a6, e6 = L(6); a7, e7 = L(7)
    p61 = P(6, 1)
    p71, p72 = P(7, 1), P(7, 2)
    # beat 1: the genius bit (the hinged flap, mini)
    out1 = eio(prog(t, p61 - 0.3, p61 + 0.2))
    if out1 < 1:
        cx = 540 - 900 * out1
        top_lid(p, cx, 700, 0.62, t, fold=1.0, hinge=0.8 + 0.2 * pulse(t, 0.6), tab_lift=0.9)
        for i in range(5):
            a = t * 1.3 + i * 2 * math.pi / 5
            sparkle(p, cx + 260 * math.cos(a), 700 + 260 * math.sin(a), 22 * (0.6 + 0.4 * math.sin(t * 5 + i)))
        pill(p, cx, 1060, "THE GENIUS BIT", prog(t, a6 + 0.1, a6 + 0.4), bg=YEL, size=44)
    # beat 2: old flat-top can and a separate opener
    kin = eio(prog(t, p61 - 0.2, p61 + 0.3))
    out2 = eio(prog(t, a7 - 0.4, a7 + 0.1))
    if kin > 0 and out2 < 1:
        cx = lerp(1450, 540, kin) - 900 * out2
        cy = 700
        h1 = prog(t, p61 + 1.2, p61 + 1.35)
        h2 = prog(t, p61 + 2.4, p61 + 2.55)
        top_lid(p, cx, cy, 0.8, t, flat_top=True, show_tab=False,
                holes=((0, -200, 0, h1), (0, 200, math.pi, h2)))
        # the opener comes in and punches the two holes
        u1 = bump(t, p61 + 0.5, p61 + 1.2, p61 + 1.4, p61 + 1.8)
        u2 = bump(t, p61 + 1.8, p61 + 2.4, p61 + 2.6, p61 + 3.0)
        if t < p61 + 1.8:
            tx, ty = cx + 0, cy - 200 * 0.8
            ang = math.radians(-35)
            off = 1 - u1
            church_key(p, tx + 340 * off, ty - 300 * off - 6 * u1, ang)
        else:
            tx, ty = cx + 0, cy + 200 * 0.8
            ang = math.radians(-35)
            off = 1 - u2
            church_key(p, tx + 340 * off, ty - 300 * off - 6 * u2, ang)
        pill(p, cx, 1100, "A SEPARATE OPENER", prog(t, p61 + 0.3, p61 + 0.6), bg=WHITE, size=40)
        pill(p, cx, 470, "OLD CANS: NO TAB", prog(t, p61 - 0.1, p61 + 0.2), bg=ALU_D, fg=WHITE, size=36)
    # beat 3: 1959 picnic, Ermal Fraze, a tab that came right off
    kp = eio(prog(t, a7 - 0.3, a7 + 0.3))
    if kp > 0:
        dy = lerp(500, 0, kp)
        checks(p, (90, 940 + dy, 990, 1140 + dy))
        big_number(p, t, a7 + 0.05, 1959, cx=540, cy=480, size=150, start=1900, dur=0.9)
        # the can on the blanket
        rip = prog(t, p72 + 0.5, p72 + 1.4)
        side_can(p, 540, 700 + dy, w=170, h=270)
        if rip <= 0:
            with p.flat():
                p.rr([500, 680 + dy, 600, 700 + dy], 8, fill=ALU_D)
                p.circle(512, 690 + dy, 16, outline=ALU_L, width=6)
        else:
            u = rip
            old_tab(p, 520 + 220 * u, 690 - 500 * u + 760 * u * u, -0.4 - 5.6 * eo(u), sc=1.1)
            with p.flat():
                p.rr([515, 690, 585, 704], 6, fill=DRINK_D)
        # the forgotten opener
        ko = prog(t, a7 + 1.0, a7 + 1.3)
        if ko > 0 and rip <= 0:
            church_key(p, 900, 760, math.radians(-30), sc=0.55 * eback(ko))
            cross(p, 840, 790, 56, prog(t, p71 + 0.6, p71 + 0.8), shake_t=t - p71 - 0.6)
        kn = prog(t, p71 - 0.1, p71 + 0.25)
        if kn > 0:
            p.text((540, 592), "ERMAL FRAZE", f2("anton", int(66 * eback(kn)) + 1), WHITE)
            p.text((540, 646), "TOOL MAKER, AT A PICNIC", f2("dm", int(28 * eback(kn)) + 1), MUTED)
        pill(p, 800, 905, "FORGOT HIS OPENER", bump(t, p71 + 0.7, p71 + 1.0, p72 + 0.3, p72 + 0.5), bg=RED, fg=WHITE, size=32)
        pill(p, 300, 800, "CAME RIGHT OFF", prog(t, p72 + 1.0, p72 + 1.3), bg=YEL, size=38)

# ---------------- scene 5: litter, feet, swallowed ----------------
import random as _rnd
_R = _rnd.Random(5)
LITTER = [(_R.uniform(200, 880), _R.uniform(580, 1040), _R.uniform(0, 6.28), _R.uniform(0.0, 1.0)) for _ in range(30)]

@V.scene(8)
def litter(p, t, L):
    a8, e8 = L(8)
    p81, p82 = P(8, 1), P(8, 2)
    dim = eio(prog(t, p82 - 0.2, p82 + 0.3))
    with p.flat():
        p.rr([80, 460, 1000, 1140], 40, fill=mix(SAND, BG2, 0.55 * dim))
        for i in range(6):
            y = 520 + i * 110
            p.line([(110 + (i % 2) * 40 + x, y + 10 * math.sin(x / 60 + i)) for x in range(0, 820, 30)], mix(SAND_D, BG2, 0.55 * dim), 4)
    # tabs rain down
    for i, (x, y, a, d) in enumerate(LITTER):
        t0 = a8 + 0.05 + d * (p81 - a8 - 0.4)
        if t < t0: continue
        u = eo(prog(t, t0, t0 + 0.35))
        yy = lerp(y - 500, y, u)
        old_tab(p, x, yy, a + 2 * (1 - u), sc=0.55, col=mix(ALU_L, BG2, 0.6 * dim))
        if u >= 1 and (int(t * 3 + i) % 7 == 0) and dim < 0.5:
            sparkle(p, x + 10, y - 20, 12)
    pill(p, 540, 500, "DROPPED EVERYWHERE", bump(t, a8 + 0.4, a8 + 0.7, p81 - 0.2, p81) * (1 - dim), bg=WHITE, size=38)
    # a bare foot steps down on one
    kf = bump(t, p81 - 0.1, p81 + 0.3, p82 - 0.3, p82)
    if kf > 0:
        s = lerp(1.3, 1.0, eo(clamp(kf * 1.3)))
        if t > p82 - 0.3:
            s = kf
        foot(p, 330, 830, sc=s)
        if kf > 0.8:
            for i in range(8):
                a = i * math.pi / 4 + 0.3
                p.line([(330 + 60 * math.cos(a), 960 + 40 * math.sin(a)), (330 + 105 * math.cos(a), 960 + 70 * math.sin(a))], RED, 7)
        pill(p, 700, 780, "CUT FEET", prog(t, p81 + 0.2, p81 + 0.5) * (1 - dim), bg=RED, fg=WHITE, size=44)
    # one falls into a can and gets swallowed
    if dim > 0:
        cx = lerp(1300, 540, dim)
        with p.flat():
            p.rr([cx - 150, 560, cx + 150, 1100], 30, fill=CANP)
            p.rect([cx - 128, 600, cx + 128, 1080], fill=GAS)
            p.rect([cx - 128, 680, cx + 128, 1080], fill=DRINK)
            p.rect([cx - 128, 680, cx + 128, 688], fill=DRINK_L)
            p.rr([cx - 160, 548, cx - 60, 600], 10, fill=ALU)
            p.rr([cx + 20, 548, cx + 160, 600], 10, fill=ALU)
        fall = eio(prog(t, p82 + 0.1, p82 + 1.3))
        old_tab(p, cx - 20 + 40 * fall, lerp(470, 900, fall), 1.2 + 3 * fall, sc=0.9)
        if fall > 0.5:
            for i in range(2):
                u = ((t * 1.5) + i * 0.5) % 1.0
                r = lerp(20, 80, u)
                p.arc([cx - r, 684 - r * 0.3, cx + r, 684 + r * 0.3], 0, 360, mix(DRINK, BUBBLE, 0.7 * (1 - u)), 4)
        warn_sign(p, cx + 260, 760, prog(t, p82 + 1.3, p82 + 1.6))
        pill(p, 540, 500, "SOME GOT SWALLOWED", prog(t, p82 + 1.0, p82 + 1.3), bg=RED, fg=WHITE, size=40)

# ---------------- scene 6: 1975, a tab that stays on ----------------
@V.scene(9)
def stayon(p, t, L):
    a9, e9 = L(9)
    p91 = P(9, 1)
    kn = prog(t, a9 + 0.6, a9 + 1.0)
    if kn > 0:
        p.text((540, 460), "DANIEL CUDZIK", f2("anton", int(70 * eback(kn)) + 1), WHITE)
        p.text((540, 520), "ENGINEER, REYNOLDS METALS", f2("dm", int(30 * eback(kn)) + 1), MUTED)
    kin = eo(prog(t, a9 - 0.4, a9 + 0.3))
    cy = lerp(1400, 800, kin)
    cyc = (t - (a9 + 1.6)) % 3.2 if t > a9 + 1.6 else -1
    if cyc < 0:
        fold, lift = 0.0, 0.0
    else:
        fold = eio(prog(cyc, 0.3, 1.2)) * (1 - prog(cyc, 2.6, 3.0))
        lift = 0.9 * eio(prog(cyc, 0.1, 0.8)) * (1 - eio(prog(cyc, 1.6, 2.2)))
    top_lid(p, 540, cy, 0.72, t, fold=fold, tab_lift=lift, hinge=0.6 * fold)
    ks = prog(t, a9 + 2.6, a9 + 2.9)
    pill(p, 830, 640, "STAYS ON", ks, bg=GREEN, size=40)
    tick(p, 830, 720, 34, prog(t, a9 + 2.9, a9 + 3.2))
    pill(p, 250, 640, "NO LITTER", prog(t, a9 + 3.4, a9 + 3.7), bg=WHITE, size=36)
    if t > p91 - 0.1:
        big_number(p, t, p91 - 0.1, 1975, cx=540, cy=1080, size=120, start=1959, dur=0.9)

# ---------------- scene 7: the question, follow ----------------
@V.scene(10, 11)
def ending(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    w = 22 * math.sin((t - a10) * 9) * bump(t, a10 + 0.4, a10 + 0.7, a11 - 0.4, a11 - 0.1)
    top_lid(p, 420, 800, 0.72, t, fold=1.0, tab_rot=w, tab_lift=0.25)
    if abs(w) > 12:
        side = 1 if w > 0 else -1
        for i in range(3):
            p.line([(420 + side * (150 + i * 22), 900 + i * 30), (420 + side * (170 + i * 22), 880 + i * 30)], mix(BG1, WHITE, 0.8), 6)
    kq = prog(t, a10 - 0.1, a10 + 0.25)
    comment_bubble(p, 820, 560, kq * (1 - prog(t, a11 - 0.2, a11)), t, sc0=0.62)
    if kq > 0 and t < a11:
        q = prog(t, P(10, 1), P(10, 1) + 0.3)
        if q > 0:
            p.text((820, 720), "?", f2("anton", int(120 * eback(q)) + 1), YEL)
    pill(p, 560, TOP, QTEXT, bump(t, a10 - 0.2, a10 + 0.05, a11 - 0.15, a11 + 0.05), bg=YEL, size=36)
    pill(p, 420, 1100, "SNAP IT OFF?", bump(t, a10 + 0.5, a10 + 0.8, a11 - 0.2, a11), bg=WHITE, size=40)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a11 + 0.05)
    if fk > 0:
        p.text((760, 600), "EVERYDAY", f2("anton", int(76 * eback(fk)) + 1), WHITE)
        p.text((760, 690), "GENIUS", f2("anton", int(76 * eback(fk)) + 1), YEL)

@V.sounds
def cues(L):
    out = [(0.02, "whoosh"), (0.1, "pop"), (0.45, "whoosh"), (P(0, 1) - 0.1, "pop"), (1.4, "thud"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    a1 = L(1)[0]
    out += [(a1 - 0.4, "whoosh"), (a1 + 0.1, "pop"), (P(1, 1), "pop"), (P(1, 2), "pop")]
    out += [(L(2)[0] - 0.2, "pop"), (P(2, 1) + 0.2, "thud"), (P(2, 1) + 0.35, "whoosh"), (P(2, 2) + 0.2, "whoosh"), (P(2, 2) + 0.25, "pop")]
    out += [(L(3)[0] - 0.2, "pop"), (P(3, 1) + 0.2, "whoosh"), (P(3, 1) + 0.6, "pop"), (P(3, 1) + 1.6, "ding")]
    out += [(L(4)[0] + 0.5, "pop"), (P(4, 1) + 0.1, "whoosh"), (P(4, 1) + 0.2, "pop")]
    out += [(P(5, 0) + 0.4, "boing"), (P(5, 1), "pop"), (P(5, 2) - 0.1, "whoosh"), (P(5, 2) + 0.6, "pop"), (P(5, 2) + 0.9, "ding")]
    out += [(L(6)[0] + 0.1, "ding"), (P(6, 1) - 0.2, "whoosh"), (P(6, 1) + 0.3, "pop"), (P(6, 1) + 1.2, "thud"), (P(6, 1) + 2.4, "thud")]
    out += [(L(7)[0], "pop"), (P(7, 1), "pop"), (P(7, 1) + 0.6, "boing"), (P(7, 2) + 0.5, "whoosh"), (P(7, 2) + 1.0, "pop")]
    out += [(L(8)[0] + 0.4, "pop"), (P(8, 1) - 0.1, "thud"), (P(8, 1) + 0.2, "pop"), (P(8, 2) + 0.2, "whoosh"), (P(8, 2) + 1.3, "boing")]
    out += [(L(9)[0] + 0.6, "pop"), (L(9)[0] + 2.6, "pop"), (L(9)[0] + 2.9, "ding"), (P(9, 1) - 0.1, "pop")]
    out += [(L(10)[0] - 0.1, "pop"), (P(10, 1), "pop"), (L(11)[0] + 0.05, "pop")]
    return out

if __name__ == "__main__":
    V.main()
