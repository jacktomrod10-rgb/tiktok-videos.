import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P

DAY = 8
FUND_BEFORE = 233.00
FUND = 313.00         # A won 2-0-0: Ellie on Dad's repair round. 4 houses, No. 40 unplugged again: 3 x £30 - £10 parts = +£80
VOTES = {"A": 2, "B": 0, "C": 0}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "No phone, and Ellie's first job as Dad's assistant is a house full of tablets.", "*No phone*, and Ellie's first job as Dad's assistant is a house full of *tablets*."),
    ("narrator", "You voted A, so she spent day one on Dad's repair round.", "You voted *A*, so she spent *day 1* on Dad's *repair round*."),
    ("ellie", "Dad, does a tablet count as a phone? Asking for a friend.", "Dad, does a *tablet* count as a *phone?* Asking for a *friend*."),
    ("dave", "Yes. Spanner, please.", "*Yes.* Spanner, please."),
    ("narrator", "She didn't touch one screen. Then she read the manual.", "She didn't touch *one screen*. Then she read the *manual*."),
    ("dave", "Manuals are for quitters.", "Manuals are for *quitters*."),
    ("narrator", "Inside the filter: two socks and a toy dinosaur. Fixed in two minutes.", "Inside the *filter*: *2 socks* and a toy *dinosaur*. Fixed in *2 minutes*."),
    ("narrator", "Four houses. Number forty was just unplugged. Again.", "*4 houses*. Number 40 was just *unplugged*. *Again.*"),
    ("narrator", "Three paid jobs at thirty pounds, minus ten for parts: plus eighty pounds!", "*3 paid jobs* at £30, minus £10 for parts: *plus £80!*"),
    ("ellie", "Thanks, Dad. That was actually fun.", "Thanks, Dad. That was *actually fun*."),
    ("alfie", "Mum! Ellie's broken! She said thanks!", "*Mum!* Ellie's *broken!* She said *thanks!*"),
    ("narrator", "No-phone day one: survived. The fund jumps to three hundred and thirteen pounds. But Dave's worn out: happiness drops to fifty out of a hundred. House: still sixty-five.", "No-phone *day 1*: survived. The fund jumps to *£313*. But Dave's worn out: happiness drops to *50/100*. House: still *65/100*."),
    ("sue", "Big news in the street chat! A Christmas lights contest. Best-lit house wins a hundred pounds!", "Big news in the *street chat!* A *Christmas lights* contest. Best-lit house wins *£100!*"),
    ("dave", "Our lights are in a knot the size of Skegness.", "Our lights are in a *knot* the size of *Skegness*."),
    ("narrator", "A: go all out, forty pounds of new lights. B: homemade and free, with Alfie in charge. Or C: skip it, and sell hot chocolate to the crowds.", "*A*: go all out, *£40* of new lights. *B*: homemade and *free*, with Alfie in charge. Or *C*: skip it, and sell *hot chocolate* to the crowds."),
    ("alfie", "Pick B! I'll make a glowing kangaroo!", "Pick *B!* I'll make a *glowing kangaroo!*"),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day nine, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 9*, tomorrow."),
]

V = Video(
    "pennys-ep08", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
)

OPTIONS = [("A", "Go all out", "-£40 OF LIGHTS, BEST SHOT AT £100"),
           ("B", "Homemade lights", "FREE, ALFIE IN CHARGE, MIGHT FLOP"),
           ("C", "Hot chocolate stall", "NO PRIZE, £1 A CUP, -£12 SUPPLIES")]

OUT = P.OUT
PURPLE = (128, 92, 200)
TEAL = P.OPT_COLS["A"]
BULBS = [(255, 90, 95), (255, 210, 63), (61, 220, 151), (90, 170, 255), (255, 140, 200)]

def at(i, sub):
    """Approximate time the substring `sub` starts in spoken line i (by character position)."""
    a, b = V.L(i)
    txt = V.lines[i][1]
    k = txt.find(sub)
    assert k >= 0, (i, sub)
    return a + (b - a) * max(0, k) / max(1, len(txt))

def shade(c, k=0.82):
    return tuple(int(v * k) for v in c)

def tint(c, k=0.3):
    return tuple(int(v + (255 - v) * k) for v in c)

def mix(c1, c2, k):
    return tuple(int(c1[j] + (c2[j] - c1[j]) * k) for j in range(3))

# ---------------- body landmarks (match studio/pennys.py) ----------------
DAVE_DIMS = (250, 240, 150)
ELLIE_DIMS = (170, 200, 160)

def hand(x, yf, s, t, dims, side="l"):
    tw, th, lh = dims[0] * s, dims[1] * s * (1 + 0.012 * math.sin(t * 2.4)), dims[2] * s
    top = yf - lh - th
    aw = tw * .18
    if side == "l":
        return x - tw / 2 - aw * .55, top + th * .8
    return x + tw / 2 + aw * .55, top + th * .8

def ellie_head(x, yf, s, t):
    hr = 72 * s
    top = yf - 160 * s - 200 * s
    return x, top - hr * .82 + math.sin(t * 2.0 + 2) * 3 * s, hr

def dave_head(x, yf, s, t):
    hr = 92 * s
    top = yf - 150 * s - 240 * s * (1 + 0.012 * math.sin(t * 2.4))
    return x, top - hr * .82 + math.sin(t * 2.0) * 4 * s, hr

# ---------------- props ----------------
def tablet(p, cx, cy, w, h, t, i, glow=1.0, ping=0.0, bg=(176, 190, 214)):
    """A glowing tablet with a little cartoon bouncing on its screen."""
    col = BULBS[i % len(BULBS)]
    if glow > 0 and h >= 60:
        # soft halo: opaque colours blended with the wall (the Pen doesn't composite alpha)
        a = glow * (0.85 + 0.15 * math.sin(t * 5 + i))
        with p.flat():
            for j, g in enumerate((30, 18, 8)):
                p.rr([cx - w / 2 - g, cy - h / 2 - g, cx + w / 2 + g, cy + h / 2 + g], 14 + g,
                     fill=mix(bg, tint(col, .45), a * (0.25 + 0.2 * j)))
    p.rr([cx - w / 2 - 4, cy - h / 2 - 4, cx + w / 2 + 4, cy + h / 2 + 4], 12, fill=OUT)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 10, fill=(30, 34, 44))
    m = max(5, min(w, h) * .1)
    sx0, sy0, sx1, sy1 = cx - w / 2 + m, cy - h / 2 + m, cx + w / 2 - m, cy + h / 2 - m
    p.rect([sx0, sy0, sx1, sy1], fill=mix(tint(col, .55), (255, 255, 255), 0.25 * glow))
    p.rect([sx0, sy1 - (sy1 - sy0) * .25, sx1, sy1], fill=tint(col, .25))
    r = min(w, h) * .13
    bx = cx + (w / 2 - m - r) * math.sin(t * 2.3 + i * 1.7)
    by = sy1 - (sy1 - sy0) * .25 - r - abs(math.sin(t * 4.6 + i)) * (sy1 - sy0) * .4
    p.circle(bx, by, r, fill=col)
    if ping > 0:
        q = eback(clamp(ping))
        p.circle(cx + w / 2, cy - h / 2, 20 * q + 4, fill=OUT)
        p.circle(cx + w / 2, cy - h / 2, 20 * q, fill=RED)
        if q > 0.8:
            p.text((cx + w / 2, cy - h / 2 + 1), "1", f2("anton", 24), WHITE)

# where the tablets sit in the twins' living room: (cx, cy, w, h)
TABLETS = [(115, 540, 70, 100), (200, 540, 70, 100), (285, 540, 70, 100),     # shelf
           (550, 505, 250, 150),                                                 # on the wall like a telly
           (815, 505, 90, 120), (925, 505, 90, 120),                             # windowsill
           (850, 826, 130, 30),                                                  # lying on the washing machine
           (420, 1112, 110, 26), (660, 1120, 110, 26)]                           # on the floor

def room22(p, t, glow=1.0, pings=None):
    """The twins' living room at No. 22: every surface has a tablet on it."""
    wall = (176, 190, 214)
    p.rect([0, 300, 1080, 1010], fill=wall)
    for xx in range(30, 1080, 90):
        p.rect([xx, 300, xx + 40, 1010], fill=shade(wall, .95))
    p.rect([0, 880, 1080, 1010], fill=shade(wall, .86))
    p.rect([0, 872, 1080, 886], fill=(236, 230, 216))
    p.rect([0, 992, 1080, 1012], fill=(236, 230, 216))
    p.rect([0, 1010, 1080, 1170], fill=(196, 150, 120))
    for xx in range(0, 1080, 120):
        p.rect([xx, 1010, xx + 4, 1170], fill=(180, 136, 108))
    # shelf
    p.rr([60, 594, 340, 614], 6, fill=OUT)
    p.rect([64, 597, 336, 610], fill=(176, 128, 92))
    # window behind the sill tablets
    p.rr([755, 380, 985, 590], 12, fill=OUT)
    p.rect([763, 388, 977, 582], fill=(150, 205, 245))
    p.rect([867, 388, 873, 582], fill=(236, 230, 216))
    p.rr([745, 570, 995, 594], 6, fill=(236, 230, 216))
    pings = pings or {}
    for i, (cx, cy, w, h) in enumerate(TABLETS):
        if i == 6: continue       # drawn on top of the washer by the scene
        tablet(p, cx, cy, w, h, t, i, glow, pings.get(i, 0))

def washer(p, cx, yb, s=1.0, t=0.0, shake=0.0, spin=0.0, hatch=0.0):
    """A washing machine (Day 5's). hatch 0..1 opens the filter door at the bottom left."""
    cx = cx + math.sin(t * 40) * 6 * shake
    P.orr(p, [cx - 150 * s, yb - 340 * s, cx + 150 * s, yb], 26 * s, (236, 238, 242), shade_side="r")
    p.rr([cx - 140 * s, yb - 330 * s, cx + 140 * s, yb - 272 * s], 16 * s, fill=(204, 210, 218))
    p.rr([cx - 120 * s, yb - 318 * s, cx - 20 * s, yb - 286 * s], 8 * s, fill=(40, 46, 56))
    p.text((cx - 70 * s, yb - 302 * s), "ON" if spin > 0 else "OFF", f2("anton", max(8, int(24 * s))), GREEN if spin > 0 else (120, 126, 140))
    P.ocircle(p, cx + 90 * s, yb - 301 * s, 18 * s, GREEN if spin > 0 else (170, 176, 188), ow=3, shaded=False)
    P.ocircle(p, cx, yb - 150 * s, 96 * s, (160, 168, 182), ow=5, shaded=False)
    p.circle(cx, yb - 150 * s, 74 * s, fill=(110, 170, 220))
    p.rect([cx - 74 * s, yb - 150 * s, cx + 74 * s, yb - 76 * s], fill=(90, 150, 205))
    if spin > 0:
        a0 = (t * 720 * spin) % 360
        for k in range(3):
            p.arc([cx - 56 * s, yb - 206 * s, cx + 56 * s, yb - 94 * s], a0 + k * 120, a0 + k * 120 + 60, WHITE, max(3, 9 * s))
    else:
        p.arc([cx - 56 * s, yb - 206 * s, cx + 18 * s, yb - 132 * s], 200, 260, WHITE, max(3, 8 * s))
    # filter door
    fx0, fy0, fx1, fy1 = cx - 130 * s, yb - 46 * s, cx - 64 * s, yb - 10 * s
    if hatch <= 0:
        p.rr([fx0, fy0, fx1, fy1], 6 * s, fill=(204, 210, 218), outline=OUT, width=3)
    else:
        p.rr([fx0, fy0, fx1, fy1], 6 * s, fill=(40, 46, 56))
        drop = 40 * s * eo(clamp(hatch))
        p.rr([fx0, fy1, fx1, fy1 + 10 * s], 4 * s, fill=OUT)
        p.poly([(fx0, fy1), (fx1, fy1), (fx1 - 6 * s, fy1 + drop * .3), (fx0 + 6 * s, fy1 + drop * .3)], (204, 210, 218))
    return fx0, fy0, fx1, fy1

def toolbox(p, hx, hy, s=1.0):
    w, h = 120 * s, 66 * s
    top = hy + 26 * s
    p.line([(hx - 26 * s, top), (hx - 20 * s, hy), (hx + 20 * s, hy), (hx + 26 * s, top)], OUT, 9 * s)
    P.orr(p, [hx - w / 2, top, hx + w / 2, top + h], 10 * s, (214, 64, 56), ow=4, shade_side="r")
    p.rect([hx - w / 2, top + h * .34, hx + w / 2, top + h * .44], fill=(160, 44, 40))
    p.rr([hx - 14 * s, top + 4 * s, hx + 14 * s, top + 16 * s], 4 * s, fill=(200, 200, 210))

def manual(p, x, y, s=1.0):
    """An open instruction manual held at (x, y)."""
    p.poly([(x - 110 * s, y - 50 * s), (x, y - 36 * s), (x + 110 * s, y - 50 * s), (x + 116 * s, y + 30 * s), (x, y + 42 * s), (x - 116 * s, y + 30 * s)], OUT)
    p.poly([(x - 102 * s, y - 42 * s), (x - 4 * s, y - 30 * s), (x - 4 * s, y + 32 * s), (x - 106 * s, y + 22 * s)], (250, 248, 238))
    p.poly([(x + 4 * s, y - 30 * s), (x + 102 * s, y - 42 * s), (x + 106 * s, y + 22 * s), (x + 4 * s, y + 32 * s)], (250, 248, 238))
    for k in range(3):
        p.line([(x - 88 * s, y - 20 * s + k * 16 * s), (x - 20 * s, y - 14 * s + k * 16 * s)], (170, 170, 180), max(2, 4 * s))
    # a little washing-machine diagram on the right page
    p.rr([x + 30 * s, y - 26 * s, x + 80 * s, y + 20 * s], 4 * s, outline=(120, 130, 150), width=max(2, 3 * s))
    p.circle(x + 55 * s, y - 2 * s, 12 * s, outline=(120, 130, 150), width=max(2, 3 * s))

def sock(p, x, y, s=1.0, col=(230, 86, 96)):
    P.oline(p, (x, y - 64 * s), (x, y + 10 * s), col, 40 * s, ow=4)
    P.oline(p, (x - 6 * s, y + 18 * s), (x + 46 * s, y + 22 * s), col, 40 * s, ow=4)
    p.rect([x - 20 * s, y - 64 * s, x + 20 * s, y + 10 * s], fill=col)
    for yy in (-50, -30):
        p.rect([x - 20 * s, y + yy * s, x + 20 * s, y + (yy + 8) * s], fill=WHITE)

def dino(p, x, y, s=1.0, col=(110, 200, 110)):
    p.ell([x - 40 * s - 4, y - 44 * s - 4, x + 30 * s + 4, y + 4], fill=OUT)
    p.ell([x - 40 * s, y - 44 * s, x + 30 * s, y], fill=col)
    p.line([(x + 15 * s, y - 30 * s), (x + 40 * s, y - 75 * s)], OUT, 22 * s)
    p.line([(x + 15 * s, y - 30 * s), (x + 40 * s, y - 75 * s)], col, 14 * s)
    p.circle(x + 44 * s, y - 80 * s, 20 * s, fill=OUT)
    p.circle(x + 44 * s, y - 80 * s, 15 * s, fill=col)
    p.circle(x + 50 * s, y - 84 * s, 4 * s, fill=INK)
    p.poly([(x - 38 * s, y - 20 * s), (x - 72 * s, y - 6 * s), (x - 36 * s, y - 4 * s)], col)
    for i in range(3):
        p.poly([(x - 24 * s + i * 16 * s, y - 40 * s), (x - 16 * s + i * 16 * s, y - 58 * s), (x - 8 * s + i * 16 * s, y - 40 * s)], (240, 140, 80))

def plug(p, x, y, s=1.0):
    p.rect([x - 6 * s, y - 50 * s, x + 6 * s, y - 30 * s], fill=(190, 160, 80))
    p.rect([x + 12 * s, y - 50 * s, x + 24 * s, y - 30 * s], fill=(190, 160, 80))
    p.rect([x - 24 * s, y - 50 * s, x - 12 * s, y - 30 * s], fill=(190, 160, 80))
    P.orr(p, [x - 34 * s, y - 32 * s, x + 34 * s, y + 30 * s], 10 * s, (250, 250, 248), ow=4)
    p.line([(x, y + 30 * s), (x - 10 * s, y + 70 * s), (x + 20 * s, y + 100 * s)], OUT, 12 * s)
    p.line([(x, y + 30 * s), (x - 10 * s, y + 70 * s), (x + 20 * s, y + 100 * s)], (250, 250, 248), 6 * s)

def heart(p, x, y, r, col=RED):
    for pad, c in ((4, OUT), (0, col)):
        p.circle(x - r * .5, y - r * .25, r * .55 + pad, fill=c)
        p.circle(x + r * .5, y - r * .25, r * .55 + pad, fill=c)
        p.poly([(x - r * 1.03 - pad, y - r * .05), (x + r * 1.03 + pad, y - r * .05), (x, y + r * 1.05 + pad)], c)

def phone_frame(p, cx, cy, w, h, k, header, head_col=(70, 160, 100)):
    if k <= 0: return False
    ww, hh = w * k, h * k
    p.rr([cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2], 60 * k, fill=(30, 34, 44), shadow=True)
    p.rr([cx - ww / 2 + 18, cy - hh / 2 + 18, cx + ww / 2 - 18, cy + hh / 2 - 18], 46 * k, fill=(240, 244, 250))
    if k < 0.95: return False
    p.rr([cx - w / 2 + 28, cy - h / 2 + 28, cx + w / 2 - 28, cy - h / 2 + 118], 40, fill=head_col)
    p.text((cx, cy - h / 2 + 74), header, f2("dm", 34), WHITE)
    return True

def chat_bubble(p, x0, y, w, k, lines, col, size=38, right=False):
    if k <= 0: return
    q = eback(clamp(k))
    h = 30 + 58 * len(lines)
    if right:
        p.rr([x0 + w * (1 - q), y, x0 + w, y + h], 28, fill=col)
    else:
        p.rr([x0, y, x0 + w * q, y + h], 28, fill=col)
    if q < 0.9: return
    for j, ln in enumerate(lines):
        p.text((x0 + 26, y + 44 + j * 58), ln, f2("dm", size), INK, anchor="lm")

def bulb(p, x, y, col, t, i, r=11):
    on = 0.55 + 0.45 * math.sin(t * 6 + i * 2.1)
    p.circle(x, y, r + 3, fill=OUT)
    p.circle(x, y, r, fill=mix(shade(col, .55), col, on))
    p.circle(x - r * .3, y - r * .3, r * .3, fill=tint(col, .7))

_rng = random.Random(8)
KNOT_LOOPS = [(_rng.uniform(-.35, .35), _rng.uniform(-.35, .35), _rng.uniform(.45, 1.0), _rng.uniform(.35, .9), _rng.uniform(0, 360)) for _ in range(11)]
KNOT_BULBS = [(_rng.uniform(-.8, .8), _rng.uniform(-.75, .75)) for _ in range(22)]

def light_knot(p, cx, cy, r, t, k=1.0):
    """A hopeless tangle of Christmas lights."""
    if k <= 0: return
    r *= eback(clamp(k))
    wob = math.sin(t * 3) * 0.03
    for (ox, oy, rx, ry, a0) in KNOT_LOOPS:
        box = [cx + (ox - rx) * r, cy + (oy - ry) * r, cx + (ox + rx) * r, cy + (oy + ry) * r]
        p.arc(box, a0, a0 + 290, OUT, max(3, 11 * r / 150))
        p.arc(box, a0, a0 + 290, (40, 110, 60), max(2, 6 * r / 150))
    for i, (bx, by) in enumerate(KNOT_BULBS):
        if bx * bx + by * by > 0.75: continue
        bulb(p, cx + bx * r * (1 + wob), cy + by * r, BULBS[i % len(BULBS)], t, i, r=max(3, 11 * r / 150))
    # one plug dangling out of the knot
    p.line([(cx + r * .6, cy + r * .5), (cx + r * .85, cy + r * 1.05)], OUT, max(3, 10 * r / 150))
    p.line([(cx + r * .6, cy + r * .5), (cx + r * .85, cy + r * 1.05)], (40, 110, 60), max(2, 5 * r / 150))
    p.rr([cx + r * .85 - 16, cy + r * 1.05, cx + r * .85 + 16, cy + r * 1.05 + 30], 6, fill=WHITE, outline=OUT, width=3)

ROO = [(-190, -170), (-150, -197), (-120, -214), (-104, -226), (-95, -300), (-72, -222), (-55, -196), (-40, -150),
       (20, -110), (90, -40), (120, 40), (130, 90), (290, 168), (272, 186), (110, 132), (90, 166), (80, 182),
       (-60, 186), (-62, 166), (10, 150), (-10, 80), (-60, 30), (-90, -40), (-110, -58), (-152, -28), (-154, -50),
       (-116, -86), (-110, -120), (-150, -150), (-190, -158)]

def bulb_kangaroo(p, cx, cy, s, t, k=1.0):
    """Alfie's dream: a kangaroo made of fairy lights."""
    if k <= 0: return
    s *= eback(clamp(k))
    pts = [(cx + x * s, cy + y * s) for x, y in ROO]
    loop = pts + [pts[0]]
    p.line(loop, OUT, max(4, 16 * s))
    p.poly(pts, (255, 228, 160))
    p.poly([(cx + x * s * .82 + 8 * s, cy + y * s * .82 + 10 * s) for x, y in ROO], (255, 240, 196))
    p.line(loop, (40, 110, 60), max(2, 5 * s))
    n = 0
    for a, b in zip(loop[:-1], loop[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        m = max(1, int(seg / (46 * s)))
        for j in range(m):
            u = j / m
            bulb(p, lerp(a[0], b[0], u), lerp(a[1], b[1], u), BULBS[n % len(BULBS)], t, n, r=max(3, 9 * s))
            n += 1
    p.circle(cx - 128 * s, cy - 182 * s, 10 * s, fill=OUT)     # eye

def light_string(p, x0, x1, y, t, sag=36, n=15):
    pts = [(lerp(x0, x1, k / 24), y + sag * math.sin(math.pi * (k / 24 * 3 % 1))) for k in range(25)]
    p.line(pts, OUT, 8)
    p.line(pts, (40, 110, 60), 4)
    for i in range(n):
        u = (i + 0.5) / n
        x = lerp(x0, x1, u)
        yy = y + sag * math.sin(math.pi * (u * 3 % 1)) + 14
        bulb(p, x, yy, BULBS[i % len(BULBS)], t, i, r=10)

def sky(p, top, bot, y0=300, y1=900):
    n = 10
    for i in range(n):
        c = mix(top, bot, i / (n - 1))
        p.rect([0, y0 + (y1 - y0) * i / n, 1080, y0 + (y1 - y0) * (i + 1) / n + 1], fill=c)

def cloud(p, x, y, s=1.0):
    for dx, dy, r in [(-40, 8, 30), (0, -10, 40), (40, 8, 30), (0, 14, 30)]:
        p.circle(x + dx * s, y + dy * s, r * s, fill=(250, 252, 255))

STREET = [(165, "22", (150, 170, 196)), (405, "27", (210, 180, 120)), (645, "33", (200, 140, 160)), (885, "40", (170, 190, 140))]

def street_day(p, t, ticks=None):
    """Four terraced houses on a bright afternoon. ticks = {house index: pop}."""
    sky(p, (110, 180, 240), (196, 226, 250), 300, 900)
    p.circle(540, 362, 46, fill=(255, 226, 120))
    cloud(p, 180 + (t * 12) % 300, 380, 0.9)
    cloud(p, 640 + (t * 8) % 200, 420, 0.7)
    for i, (cx, num, col) in enumerate(STREET):
        w = 216
        x0, x1 = cx - w / 2, cx + w / 2
        p.poly([(x0 - 14, 606), (cx, 486), (x1 + 14, 606)], OUT)
        p.poly([(x0 - 6, 600), (cx, 496), (x1 + 6, 600)], (150, 92, 82))
        p.rect([x0, 600, x1, 900], fill=col)
        p.rect([x1 - 8, 600, x1, 900], fill=shade(col, .85))
        for wx in (x0 + 24, x1 - 84):
            p.rr([wx - 4, 626, wx + 64, 704], 6, fill=OUT)
            p.rect([wx, 630, wx + 60, 700], fill=(170, 214, 245))
            p.rect([wx + 28, 630, wx + 32, 700], fill=OUT)
        p.rr([x0 + 18, 786, cx - 46, 852], 6, fill=OUT)
        p.rect([x0 + 22, 790, cx - 50, 848], fill=(170, 214, 245))
        p.rr([cx - 36, 772, cx + 36, 900], 8, fill=OUT)
        p.rr([cx - 32, 776, cx + 32, 900], 6, fill=shade(col, .6))
        p.circle(cx + 20, 842, 5, fill=YEL)
        p.rr([cx - 28, 728, cx + 28, 762], 8, fill=(236, 230, 216))
        p.text((cx, 746), num, f2("anton", 28), INK)
        if ticks and ticks.get(i, 0) > 0:
            tick(p, cx, 450, 38, ticks[i])
    p.rect([0, 900, 1080, 1170], fill=(150, 156, 170))
    p.rect([0, 900, 1080, 916], fill=(186, 190, 200))
    for i in range(0, 1080, 180):
        p.line([(i + 40, 1040), (i + 140, 1040)], (170, 176, 188), 6)

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    tp = at(8, "plus")
    k = eo(prog(t, tp, tp + 1.2))
    P.hud(p, DAY, FUND_BEFORE + (FUND - FUND_BEFORE) * k)
    kb = prog(t, 2.6, 3.0)
    if kb > 0:
        pill(p, 820, 192, "ELLIE: NO PHONE, DAY 2/7", kb, bg=PURPLE, fg=WHITE, size=24)

# ---------------- timings ----------------
def ITEM_TIMES():
    """Sock, sock, dinosaur pop out of the filter."""
    ts = at(6, "two socks")
    return [ts, ts + 0.35, at(6, "dinosaur")]

def STREET_TICKS():
    t0 = at(7, "Four houses")
    return [t0 + 0.1 + k * 0.3 for k in range(3)]

@V.sounds
def sounds(L):
    out = [(0.02, "thud"), (0.36, "pop"), (0.8, "pop"), (2.2, "whoosh")]
    out += [(at(0, "tablets"), "ding")]
    a1, _ = L(1)
    out += [(a1 + 0.2, "pop"), (a1 + 0.4, "pop"), (a1 + 0.6, "pop"), (at(1, "repair") , "ding")]
    a2, _ = L(2)
    out += [(a2 + 0.2 + k * 0.25, "pop") for k in range(4)] + [(at(2, "phone"), "boing"), (at(2, "friend"), "ding")]
    out += [(L(3)[0] + 0.05, "thud"), (at(3, "Spanner"), "pop")]
    out += [(at(4, "one screen"), "ding"), (at(4, "read the manual"), "whoosh"), (at(4, "manual") + 0.2, "pop")]
    out += [(L(5)[0] + 0.1, "boing")]
    out += [(at(6, "filter"), "thud")] + [(x, "pop") for x in ITEM_TIMES()] + [(at(6, "Fixed"), "ding")]
    out += [(x, "pop") for x in STREET_TICKS()] + [(at(7, "unplugged"), "boing"), (at(7, "Again"), "thud")]
    a8, _ = L(8)
    out += [(a8 + 0.1, "whoosh"), (at(8, "thirty"), "pop"), (at(8, "minus"), "pop"), (at(8, "plus"), "cash")]
    out += [(L(9)[0] + 0.2, "ding"), (L(10)[0] + 0.05, "boing"), (at(10, "broken"), "thud"), (at(10, "thanks"), "ding")]
    a11, _ = L(11)
    out += [(at(11, "survived"), "ding"), (at(11, "jumps"), "cash"), (at(11, "happiness") + 0.6, "thud"), (at(11, "House"), "pop")]
    a12, _ = L(12)
    out += [(a12 + 0.1, "ding"), (at(12, "Christmas"), "pop"), (at(12, "hundred"), "cash")]
    out += [(L(13)[0] + 0.1, "boing"), (at(13, "Skegness"), "thud")]
    out += [(at(14, "A:"), "pop"), (at(14, "B:") - 0.1, "pop"), (at(14, "Or C") - 0.1, "pop")]
    out += [(L(15)[0] + 0.1, "ding"), (at(15, "glowing"), "pop")]
    out += [(L(16)[0] + 0.1, "pop"), (at(16, "or Crumbs"), "boing"), (at(16, "Day nine"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0)
def hook(p, t, L):
    a0, e0 = L(0)
    tt = at(0, "tablets")
    glow = 0.5 + 0.5 * prog(t, tt - 0.4, tt + 0.2)
    room22(p, t, glow=glow, pings={i: prog(t, tt + i * 0.08, tt + 0.3 + i * 0.08) for i in range(9)})
    washer(p, 850, 1150, 0.9, t)
    tablet(p, *TABLETS[6], t, 6, glow)
    # Ellie and Dad in the doorway, toolbox in hand
    ex, dx, yf = 300, 560, 1150
    k = eback(prog(t, 2.3, 2.7))
    s = 0.9 * max(0.01, k)
    toolbox(p, *hand(dx, yf, 0.8 * max(0.01, k), t, DAVE_DIMS, "l"), s=0.8 * max(0.01, k))
    P.dave(p, dx, yf, 0.8 * max(0.01, k), "happy", t, hold="wrench")
    P.ellie(p, ex, yf, s, "shock" if t > tt else "neutral", t, hold=None)
    pill(p, 300, 660, "No. 22: THE TWINS", prog(t, 2.8, 3.1), bg=WHITE, size=32)
    if t > tt:
        pill(p, 540, 400, "9 TABLETS. 0 PHONES.", prog(t, tt, tt + 0.3), bg=RED, fg=WHITE, size=42)
    # title card: on screen from the first frame, then it slides away
    out_k = eio(prog(t, 2.2, 2.7))
    if out_k < 1:
        y0, dx2 = 560, -1200 * out_k
        p.rect([0 + dx2, y0, 1080 + dx2, y0 + 430], fill=(11, 18, 32, 235))
        k1 = eback(prog(t, 0.0, 0.35)); k2 = eback(prog(t, 0.3, 0.65)); k3 = eback(prog(t, 0.8, 1.15))
        if k1 > 0: p.text((540 + dx2, y0 + 110), "DAY 8", f2("anton", max(10, int(180 * k1))), YEL)
        if k2 > 0: p.text((540 + dx2, y0 + 250), "A HOUSE FULL OF TABLETS", f2("anton", max(10, int(84 * k2))), WHITE)
        if k3 > 0: p.text((540 + dx2, y0 + 355), "ELLIE HAS NO PHONE. CAN SHE RESIST?", f2("dm", max(8, int(40 * k3))), (200, 170, 255))

@V.scene(1)
def result(p, t, L):
    a1, e1 = L(1)
    p.text((540, 360), "YOUR VOTES", f2("anton", 72), YEL)
    P.result_bars(p, t, a1 - 0.1, VOTES, top=440)
    labels = ["DAD'S REPAIR ROUND", "HOT CHOCOLATE STALL", "BABYSIT THE TWINS"]
    for i, lab in enumerate(labels):
        k = prog(t, a1 + 0.1 + i * 0.2, a1 + 0.4 + i * 0.2)
        if k > 0:
            p.text((560, 440 + i * 150 + 55), lab, f2("dm", 36), INK if i == 0 else WHITE)
    pill(p, 540, 925, "A WINS: 2 VOTES TO 0", prog(t, a1 + 0.9, a1 + 1.2), bg=TEAL, size=40)
    pill(p, 540, 1025, "FOLLOW: A NEW EPISODE EVERY DAY", prog(t, a1 + 0.5, a1 + 0.8), bg=YEL, size=36)
    pill(p, 540, 1110, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, a1 + 1.4, a1 + 1.7), bg=WHITE, size=30)

@V.scene(2, 6)
def job22(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3); a4, e4 = L(4); a5, e5 = L(5); a6, e6 = L(6)
    tempt = prog(t, a2, a2 + 0.6) * (1 - prog(t, a3 + 0.3, a3 + 0.8))
    glow = 0.45 + 0.55 * tempt
    room22(p, t, glow=glow, pings={i: prog(t, a2 + 0.2 + i * 0.12, a2 + 0.5 + i * 0.12) * (1 - prog(t, a4, a4 + 0.3)) for i in range(9)})
    tf, tfix = at(6, "filter"), at(6, "Fixed")
    it = ITEM_TIMES()
    fx0, fy0, fx1, fy1 = washer(p, 850, 1150, 0.9, t, shake=0.0 if t > tfix else 0.15, spin=prog(t, tfix, tfix + 0.4), hatch=prog(t, tf, tf + 0.3))
    tablet(p, *TABLETS[6], t, 6, glow)
    ex, dx, yf = 250, 540, 1150
    # Ellie
    tm = at(4, "manual")
    if t < a3:
        em = "worried"
    elif t < a4:
        em = "sad"
    elif t < tm:
        em = "neutral"
    elif t < tf:
        em = "happy"
    else:
        em = "grin"
    P.ellie(p, ex, yf, 0.9, em, t, hold=None, talk=V.talk(t, "ellie"))
    if t >= tm:
        hl = hand(ex, yf, 0.9, t, ELLIE_DIMS, "l"); hr_ = hand(ex, yf, 0.9, t, ELLIE_DIMS, "r")
        q = eback(prog(t, tm, tm + 0.3))
        if q > 0:
            manual(p, (hl[0] + hr_[0]) / 2, hl[1] - 14, 0.8 * q)
            P.ocircle(p, hl[0], hl[1], 9, P.SKIN, ow=4, shaded=False)
            P.ocircle(p, hr_[0], hr_[1], 9, P.SKIN, ow=4, shaded=False)
    # Dave
    dm_ = "neutral" if t < a3 else ("grin" if t < a6 else ("shock" if t < tfix + 0.3 else "happy"))
    P.dave(p, dx, yf, 0.82, dm_, t, hold="wrench", wave=1 if a3 <= t < a3 + 0.6 else 0, talk=V.talk(t, "dave"))
    # Ellie's question: tablets call to her
    tq = at(2, "phone")
    if a2 <= t < a3:
        hx, hy, hr = ellie_head(ex, yf, 0.9, t)
        pill(p, hx, hy - hr - 70, "?!", prog(t, tq, tq + 0.3), bg=WHITE, size=48)
        for j in range(5):
            ang = t * 2.5 + j * 1.26
            sparkle(p, hx + 110 * math.cos(ang), hy + 90 * math.sin(ang), 12, fill=WHITE)
    if a3 <= t < a4:
        hx, hy, hr = dave_head(dx, yf, 0.82, t)
        pill(p, hx, hy - hr - 60, "YES.", prog(t, a3, a3 + 0.25), bg=YEL, size=48)
    # follow ask stays up until the story starts moving
    if t < a4:
        pill(p, 540, 395, "FOLLOW: A NEW EPISODE EVERY DAY", prog(t, a2 - 0.3, a2) * (1 - prog(t, a4 - 0.3, a4)), bg=YEL, size=36)
    # didn't touch one screen
    ts = at(4, "one screen")
    if a4 <= t < it[0]:
        pill(p, 540, 395, "SCREENS TOUCHED: 0", prog(t, ts, ts + 0.3), bg=GREEN, size=42)
    if t >= tm and t < a6:
        pill(p, ex, 640, "THE MANUAL", prog(t, tm, tm + 0.3), bg=WHITE, size=34)
    if a5 <= t < a6:
        hx, hy, hr = dave_head(dx, yf, 0.82, t)
        pill(p, dx, hy - hr - 45, "HAS NEVER READ ONE", prog(t, a5 + 0.2, a5 + 0.5), bg=RED, fg=WHITE, size=30)
    # what came out of the filter
    spots = [(700, 720, "sock", (230, 86, 96)), (815, 705, "sock", (90, 170, 255)), (925, 800, "dino", None)]
    for j, (sx, sy, kind, col) in enumerate(spots):
        q = prog(t, it[j], it[j] + 0.45)
        if q <= 0: continue
        x = lerp((fx0 + fx1) / 2, sx, eo(q))
        y = lerp(fy0, sy, eo(q)) - 160 * math.sin(math.pi * min(1, q))
        y += math.sin(t * 3 + j) * 6 if q >= 1 else 0
        if kind == "sock":
            sock(p, x, y, 0.75, col)
        else:
            dino(p, x, y, 1.0)
    if it[0] <= t < tfix:
        pill(p, 540, 395, "2 SOCKS + 1 DINOSAUR", prog(t, it[2], it[2] + 0.3), bg=WHITE, size=40)
    if t > tfix:
        pill(p, 540, 395, "FIXED IN 2 MINUTES", prog(t, tfix, tfix + 0.3), bg=GREEN, size=42)
        tick(p, 990, 930, 34, prog(t, tfix + 0.2, tfix + 0.5))

@V.scene(7, 8)
def rounds(p, t, L):
    a7, e7 = L(7); a8, e8 = L(8)
    st = STREET_TICKS()
    street_day(p, t, ticks={i: prog(t, st[i], st[i] + 0.3) for i in range(3)})
    tu = at(7, "unplugged")
    s = 0.6
    if t < a8 - 0.2:
        ex, dx = 760, 960
    else:
        ex, dx = 820, 965
    toolbox(p, *hand(dx, 1150, s, t, DAVE_DIMS, "l"), s=s)
    P.dave(p, dx, 1150, s, "shock" if t > tu and t < a8 else "tired", t, hold="wrench")
    P.ellie(p, ex, 1150, s, "grin" if t < tu else ("shock" if t < a8 else "happy"), t, hold=None)
    if t < a8 - 0.2:
        pill(p, 300, 1000, "4 HOUSES", prog(t, a7, a7 + 0.3), bg=WHITE, size=40)
        if t > tu:
            q = eback(prog(t, tu, tu + 0.35))
            plug(p, 885, 430, 1.1 * q)
            pill(p, 760, 560, "UNPLUGGED. AGAIN.", prog(t, tu + 0.1, tu + 0.4), bg=RED, fg=WHITE, size=38)
        return
    # the takings
    c = eback(prog(t, a8 - 0.1, a8 + 0.3))
    if c > 0:
        x0, y0, x1 = 70, 370, 730
        y1 = y0 + 480 * c
        p.rr([x0, y0, x1, y1], 26, fill=(250, 248, 238), shadow=True)
        if c > 0.9:
            p.text(((x0 + x1) / 2, y0 + 50), "TODAY'S TAKINGS", f2("anton", 46), INK)
            p.line([(x0 + 30, y0 + 92), (x1 - 30, y0 + 92)], (190, 186, 176), 4)
            rows = [(a8 + 0.2, "No. 40: UNPLUGGED", "£0", (130, 130, 140)),
                    (at(8, "Three"), "3 JOBS × £30", "£90", INK),
                    (at(8, "minus"), "PARTS", "-£10", RED)]
            for i, (tr, lab, val, col) in enumerate(rows):
                q = eback(prog(t, tr, tr + 0.3))
                if q <= 0: continue
                y = y0 + 145 + i * 80
                p.text((x0 + 40, y), lab, f2("dm", int(38 * q) + 1), col, anchor="lm")
                p.text((x1 - 40, y), val, f2("anton", int(46 * q) + 1), col, anchor="rm")
            if t > at(8, "minus"):
                p.line([(x0 + 30, y0 + 372), (x1 - 30, y0 + 372)], INK, 5)
            tp = at(8, "plus")
            q = eback(prog(t, tp, tp + 0.35))
            if q > 0:
                p.text((x0 + 40, y0 + 425), "TOTAL", f2("anton", int(50 * q) + 1), INK, anchor="lm")
                p.text((x1 - 40, y0 + 425), "+£80", f2("anton", int(64 * q) + 1), (30, 160, 90), anchor="rm")
    P.money_pop(p, t, at(8, "plus"), "+£80", x=400, y=1060)

@V.scene(9, 10)
def home(p, t, L):
    a9, e9 = L(9); a10, e10 = L(10)
    P.living_room(p, t, FUND / 1000)
    dx, ex, yf = 270, 520, 1150
    P.dave(p, dx, yf, 0.9, "tired" if t < a9 + 0.6 else "shock", t, talk=V.talk(t, "dave"))
    P.ellie(p, ex, yf, 0.9, "happy" if t < a10 else "grin", t, hold=None, wave=1 if t < a10 else 0, talk=V.talk(t, "ellie"))
    hx, hy, hr = ellie_head(ex, yf, 0.9, t)
    p.ell([hx + hr * .22, hy + hr * .25, hx + hr * .62, hy + hr * .48], fill=mix(P.SKIN, (60, 56, 60), 0.5))    # oil smudge
    tf = at(9, "actually")
    if t > tf:
        for j in range(3):
            q = ((t - tf) * 0.7 + j / 3) % 1
            heart(p, (dx + ex) / 2 + (j - 1) * 70, 700 - 160 * q, 20 * (1 - q * .4))
    pill(p, ex, 560, "ACTUALLY FUN?!", prog(t, tf, tf + 0.3), bg=PURPLE, fg=WHITE, size=38)
    # Alfie bursts in
    q = eo(prog(t, a10 - 0.35, a10 + 0.15))
    if q > 0:
        ax = lerp(1180, 840, q)
        P.alfie(p, ax, yf, 0.9, "shock", t, wave=1, talk=V.talk(t, "alfie"))
        pill(p, 840, 700, "MUM!", prog(t, a10, a10 + 0.3), bg=(150, 230, 160), size=48)
        tb = at(10, "broken")
        pill(p, 540, 395, "ELLIE'S BROKEN!", prog(t, tb, tb + 0.3), bg=RED, fg=WHITE, size=44)

@V.scene(11)
def stats(p, t, L):
    a11, e11 = L(11)
    P.stats_panel(p, t, a11 - 0.2, [("MONEY", 31.3, GREEN, "£313.00"), ("HAPPINESS", 50, YEL, "50/100"), ("HOUSE", 65, ORANGE, "65/100")])
    ts = at(11, "survived")
    pill(p, 540, 400, "NO-PHONE DAY 1/7: SURVIVED", prog(t, ts, ts + 0.3), bg=PURPLE, fg=WHITE, size=36)
    tj = at(11, "jumps")
    pill(p, 540, 1000, "+£80 TODAY", prog(t, tj, tj + 0.3), bg=GREEN, size=40)
    th = at(11, "happiness") + 0.6
    pill(p, 540, 1095, "HAPPINESS -5: DAD IS WORN OUT", prog(t, th, th + 0.3), bg=YEL, size=32)

@V.scene(12, 13)
def contest(p, t, L):
    a12, e12 = L(12); a13, e13 = L(13)
    P.living_room(p, t, FUND / 1000)
    k = eback(prog(t, a12 - 0.25, a12 + 0.15))
    P.sue(p, 200, 1150, 0.85 * max(0.01, k), "grin", t, hold="phone", wave=1 if t < a13 else 0, talk=V.talk(t, "sue"))
    kp = eback(prog(t, a12 - 0.1, a12 + 0.3)) * (1 - eio(prog(t, a13 - 0.4, a13)))
    ok = phone_frame(p, 690, 730, 540, 760, kp, "STREET CHAT (94)")
    if ok:
        tc, th = at(12, "Christmas"), at(12, "Best")
        chat_bubble(p, 470, 480, 410, prog(t, a12 + 0.2, a12 + 0.5), ["CHRISTMAS LIGHTS", "CONTEST!"], (255, 190, 210), right=True)
        chat_bubble(p, 450, 650, 380, prog(t, th, th + 0.3), ["Best-lit house", "wins £100"], (120, 210, 140))
        chat_bubble(p, 450, 820, 380, prog(t, th + 0.6, th + 0.9), ["Judging:", "tomorrow night"], (220, 226, 236))
        big_number(p, t, at(12, "hundred"), 100, cx=690, cy=1035, size=76, start=10, dur=0.8, fill=GREEN, fmt="£{} PRIZE")
    if t >= a13 - 0.4:
        q = eback(prog(t, a13 - 0.4, a13))
        dx = 740
        P.dave(p, dx, 1150, 0.85 * max(0.01, q), "worried", t, talk=V.talk(t, "dave"))
        light_knot(p, dx, 1010, 135, t, prog(t, a13 - 0.2, a13 + 0.2))
        tk = at(13, "knot")
        pill(p, 640, 400, "THE LIGHTS: 1 GIANT KNOT", prog(t, tk, tk + 0.3), bg=WHITE, size=36)
        ts = at(13, "Skegness")
        pill(p, 640, 490, "SIZE: SKEGNESS", prog(t, ts, ts + 0.3), bg=YEL, size=36)

@V.scene(14, 16)
def vote(p, t, L):
    a14, e14 = L(14); a15, e15 = L(15); a16, _ = L(16)
    if t < a15 - 0.2:
        tA, tB, tC = at(14, "A:"), at(14, "B:"), at(14, "Or C")
        P.vote_card(p, t, tA - 0.6, "HOW SHOULD THEY ENTER?", OPTIONS, gap=(tC - tA) / 2)
        return
    P.living_room(p, t, FUND / 1000)
    if t < a16 - 0.2:
        k = eback(prog(t, a15 - 0.25, a15 + 0.15))
        P.alfie(p, 260, 1150, 1.0 * max(0.01, k), "grin", t, wave=1, talk=V.talk(t, "alfie"))
        tg = at(15, "glowing")
        bulb_kangaroo(p, 700, 880, 0.95, t, prog(t, tg - 0.1, tg + 0.4))
        pill(p, 260, 470, "TEAM B!", prog(t, a15 + 0.1, a15 + 0.4), bg=P.OPT_COLS["B"], size=44)
        pill(p, 720, 520, "A GLOWING KANGAROO", prog(t, tg, tg + 0.3), bg=YEL, size=36)
        return
    light_string(p, 0, 1080, 318, t)
    m = {"dave": "tired", "sue": "grin", "ellie": "happy", "alfie": "grin", "crumbs": "happy"}
    xs, yf, sc = (170, 390, 610, 800, 975), 1130, 0.82
    P.sue(p, xs[1], yf, sc, m["sue"], t, hold="phone")
    P.dave(p, xs[0], yf, sc, m["dave"], t, hold="wrench")
    P.ellie(p, xs[2], yf, sc * .95, m["ellie"], t, hold=None)
    P.alfie(p, xs[3], yf, sc * .95, m["alfie"], t)
    P.crumbs(p, xs[4], yf, sc * .55, m["crumbs"], t)
    pill(p, 540, 410, "COMMENT A, B OR C!", prog(t, a16 + 0.1, a16 + 0.5), bg=WHITE, size=54)
    tcr = at(16, "or Crumbs")
    if t > tcr:
        pill(p, 540, 500, "OR CRUMBS CHOOSES", prog(t, tcr, tcr + 0.3), bg=RED, fg=WHITE, size=36)
    td = at(16, "Day nine")
    pill(p, 540, 590, "DAY 9 TOMORROW", prog(t, td, td + 0.4), bg=YEL, size=40)

if __name__ == "__main__":
    V.main()
