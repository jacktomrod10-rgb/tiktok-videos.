import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P

DAY = 18
FUND = 481.00         # vote A (2-0-0): Dad's key video won the £150; whose it is goes to the vote, so the jar stays at £481
VOTES = {"A": 2, "B": 0, "C": 0}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "Dad's key video just won a hundred and fifty pounds. But whose money is it?", "Dad's *key video* just won *£150*. But *whose money* is it?"),
    ("ellie", "It's my video, so it's my money!", "It's *my video*, so it's *my money!*"),
    ("sue", "It's going in the holiday jar, Ellie!", "It's going in the *holiday jar*, Ellie!"),
    ("narrator", "You decide who gets it. Follow, so you never miss a vote.", "*You* decide who gets it. *Follow*, so you never miss a *vote*."),
    ("narrator", "But first: yesterday, you voted A. Send in Dad's key video.", "But first: yesterday, you voted *A*. Send in *Dad's key video*."),
    ("narrator", "Last night, it played on the big screen in the town square.", "Last night, it played on the *big screen* in the *town square*."),
    ("dave", "The whole town's seen me wash my keys!", "The *whole town's* seen me *wash my keys!*"),
    ("ellie", "Told you, Dad. Comedy gold.", "*Told you*, Dad. *Comedy gold.*"),
    ("narrator", "Second place: the twins at number twenty-two. Again.", "*Second place*: the *twins* at *number 22*. *Again.*"),
    ("narrator", "First place, and a hundred and fifty pounds: the Pennys!", "*First place*, and *£150*: the *Pennys!*"),
    ("alfie", "Dad's famous! Like Kevin!", "Dad's *famous!* Like *Kevin!*"),
    ("narrator", "Fund: still four hundred and eighty-one pounds, until you decide. Happiness: eighty-five out of a hundred. House: sixty-five.", "Fund: still *£481*, until *you decide*. Happiness: *85/100*. House: *65/100*."),
    ("narrator", "So who gets the money? A: all of it goes in the holiday jar. B: split it. Seventy-five pounds for Ellie, seventy-five for the jar. Or C: Ellie keeps it all. Her video, her money.", "So who gets the *money?* *A*: *all of it* goes in the *holiday jar*. *B*: *split it*. *£75* for *Ellie*, *£75* for the *jar*. Or *C*: *Ellie keeps it all*. *Her video*, *her money*."),
    ("sue", "Pick A! Every Penny counts!", "Pick *A!* Every *Penny* counts!"),
    ("dave", "Pick B! Fair's fair. And I'm the star!", "Pick *B!* *Fair's fair.* And I'm the *star!*"),
    ("ellie", "Pick C! I filmed it!", "Pick *C!* I *filmed* it!"),
    ("alfie", "Can Kevin have some?", "Can *Kevin* have *some?*"),
    ("narrator", "Comment A, B or C, or Crumbs chooses again. Day nineteen, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses *again*. *Day 19*, tomorrow."),
]

V = Video(
    "pennys-ep18", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
)


OUT = P.OUT
ROO = (176, 112, 64)          # kangaroo costume brown
ROO_IN = (236, 176, 150)
KEV = (204, 122, 70)          # Kevin, a real (red) kangaroo
KEV_BELLY = (242, 204, 160)
BULBS = [(255, 90, 95), (255, 210, 63), (61, 220, 151), (90, 170, 255), (255, 140, 200)]
CREAM = (252, 244, 222)
SILVER = (196, 202, 212)
BLANKETS = [(214, 170, 110), (120, 170, 140), (200, 120, 110)]
NIGHT, NIGHT_L = (28, 36, 72), (48, 60, 110)
GLITTER = [(255, 120, 200), (255, 214, 80), (120, 230, 255), (250, 250, 255), (190, 140, 255)]
BEAN = (222, 92, 44)
CONTEST = (150, 40, 60)       # the town contest's colour (Day 17's contest card)
MONEY_G = (40, 150, 90)
GOLD = (255, 200, 60)
ELLIE_P = (128, 92, 200)

OPTIONS = [("A", "All in the jar", "+£150 JAR, BUT ELLIE SULKS"),
           ("B", "Split it 50/50", "£75 JAR, £75 FOR ELLIE"),
           ("C", "Ellie keeps it", "£0 JAR, ELLIE OVER THE MOON")]
MINI = [("A", "ALL IN THE JAR", "+£150 JAR"),
        ("B", "SPLIT IT 50/50", "£75 EACH"),
        ("C", "ELLIE KEEPS IT", "£0 JAR")]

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

# ---------------- body landmarks (match studio/pennys.py) ----------------
ALFIE_DIMS = (150, 150, 110)

def wave_hand(x, yf, s, t, dims):
    """Where the raised (wave=1) right hand is, matching pennys._body."""
    tw, th, lh = dims[0] * s, dims[1] * s * (1 + 0.012 * math.sin(t * 2.4)), dims[2] * s
    top = yf - lh - th
    aw = tw * .18
    r0 = (x + tw / 2 - aw * .7, top + aw * .9)
    ang = -1.05 + 0.3 * math.sin(t * 9)
    return r0[0] + math.cos(ang) * th * .75, r0[1] + math.sin(ang) * th * .75

def fist(p, xy, dims, s):
    P.ocircle(p, xy[0], xy[1], dims[0] * s * .18 * .6, P.SKIN, ow=4, shaded=False)

def hop_y(t, amp=60, speed=6.0):
    return abs(math.sin(t * speed)) * amp

def sweat(p, x, y, s, t):
    for j, (dx, dy) in enumerate([(0, 0), (34, 30)]):
        yy = y + dy + ((t * 1.3 + j * .4) % 1) * 30 * s
        p.poly([(x + dx, yy - 18 * s), (x + dx - 9 * s, yy), (x + dx + 9 * s, yy)], (140, 200, 255))
        p.circle(x + dx, yy + 2 * s, 9 * s, fill=(140, 200, 255))

def heart(p, cx, cy, r, col=(255, 90, 120)):
    p.circle(cx - r * .5, cy - r * .2, r * .58, fill=col)
    p.circle(cx + r * .5, cy - r * .2, r * .58, fill=col)
    p.poly([(cx - r * 1.05, cy - r * .02), (cx + r * 1.05, cy - r * .02), (cx, cy + r * 1.05)], col)

def rot(cx, cy, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    return lambda px, py: (cx + px * ca - py * sa, cy + px * sa + py * ca)

def star(p, cx, cy, r, col=GOLD, ang=0.0):
    pts = []
    for k in range(10):
        rr_ = r if k % 2 == 0 else r * 0.45
        a = ang - math.pi / 2 + k * math.pi / 5
        pts.append((cx + rr_ * math.cos(a), cy + rr_ * math.sin(a)))
    big = [(cx + (x - cx) * 1.14, cy + (y - cy) * 1.14) for x, y in pts]
    p.poly(big, OUT)
    p.poly(pts, col)

# ---------------- characters & props reused from earlier episodes ----------------
def kanga_crumbs(p, x, yf, s, t, hop=0.0, ears_k=1.0, mood="happy"):
    """Crumbs in Alfie's shrunk kangaroo costume: tall ears, a pouch and a hop."""
    y = yf - hop
    P.ground_shadow(p, x, yf, 140 * s * (1 - 0.3 * clamp(hop / 80)))
    hx, hy = x - 110 * s, y - 190 * s
    if ears_k > 0:
        k = eback(clamp(ears_k))
        for sx in (-1, 1):
            wig = math.sin(t * 7 + sx) * 6 * s
            ex = hx + sx * 34 * s
            top = hy - 60 * s - 150 * s * k + wig
            p.ell([ex - 26 * s - 5, top - 5, ex + 26 * s + 5, hy - 30 * s + 5], fill=OUT)
            p.ell([ex - 26 * s, top, ex + 26 * s, hy - 30 * s], fill=ROO)
            p.ell([ex - 13 * s, top + 20 * s, ex + 13 * s, hy - 50 * s], fill=ROO_IN)
    P.crumbs(p, x, y, s, mood, t)
    if ears_k > 0.5:
        p.ell([x - 62 * s - 4, y - 112 * s - 4, x + 8 * s + 4, y - 52 * s + 4], fill=OUT)
        p.ell([x - 62 * s, y - 112 * s, x + 8 * s, y - 52 * s], fill=ROO_IN)
        p.arc([x - 56 * s, y - 108 * s, x + 2 * s, y - 70 * s], 200, 340, shade(ROO_IN, .7), max(3, 5 * s))

def string_lights(p, t, y=350):
    pts = [(lerp(-20, 1100, k / 30), y + 26 * math.sin(math.pi * (k / 30 * 3 % 1))) for k in range(31)]
    p.line(pts, OUT, 4)
    for i in range(1, 30, 2):
        x, yy = pts[i]
        on = 0.55 + 0.45 * math.sin(t * 4 + i * 1.3)
        c = BULBS[(i // 2) % 5]
        with p.flat():
            p.circle(x, yy + 18, 18, fill=tint(c, 0.6) + (int(90 * on),))
        p.circle(x, yy + 16, 10, fill=c)

def kevin(p, x, y, s, t, chew=0.0):
    """Kevin: a real (cartoon) red kangaroo, sitting up, facing left. (x, y) = middle of his body."""
    def E(cx, cy, rx, ry, col, ow=4):
        p.ell([cx - rx - ow, cy - ry - ow, cx + rx + ow, cy + ry + ow], fill=OUT)
        p.ell([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
    ow = max(2, 4 * s / 0.6) if s < 0.6 else 4
    p.poly([(x + 36 * s, y + 36 * s), (x + 118 * s, y + 92 * s), (x + 108 * s, y + 104 * s), (x + 24 * s, y + 60 * s)], OUT)
    p.poly([(x + 36 * s, y + 40 * s), (x + 114 * s, y + 96 * s), (x + 26 * s, y + 56 * s)], KEV)
    E(x + 6 * s, y + 80 * s, 66 * s, 18 * s, shade(KEV, .85), ow)
    E(x, y, 56 * s, 78 * s, KEV, ow)
    E(x - 6 * s, y + 14 * s, 32 * s, 50 * s, KEV_BELLY, 0)
    wig = math.sin(t * 6) * 4 * s
    for k, sx in enumerate((-14, 14)):
        E(x - 30 * s + sx * s, y - 128 * s + (wig if k else -wig), 12 * s, 30 * s, KEV, ow)
        p.ell([x - 30 * s + sx * s - 5 * s, y - 146 * s, x - 30 * s + sx * s + 5 * s, y - 112 * s], fill=KEV_BELLY)
    E(x - 30 * s, y - 90 * s, 36 * s, 30 * s, KEV, ow)
    jaw = 3 * s * abs(math.sin(t * 14)) * chew
    E(x - 60 * s, y - 80 * s + jaw, 18 * s, 13 * s, KEV_BELLY, 0)
    p.circle(x - 74 * s, y - 84 * s + jaw, 6 * s, fill=INK)
    blink = (t % 3.3) < 0.12
    if blink:
        p.line([(x - 44 * s, y - 98 * s), (x - 30 * s, y - 98 * s)], INK, max(2, 3 * s))
    else:
        p.circle(x - 37 * s, y - 98 * s, 7 * s, fill=INK)
        p.circle(x - 35 * s, y - 100 * s, 2.5 * s, fill=WHITE)
    p.arc([x - 70 * s, y - 82 * s + jaw, x - 48 * s, y - 66 * s + jaw], 20, 150, OUT, max(2, 3 * s))
    E(x - 38 * s, y - 24 * s, 9 * s, 20 * s, KEV, ow)
    E(x - 18 * s, y - 20 * s, 9 * s, 20 * s, shade(KEV, .9), ow)

def car_keys(p, cx, cy, s, ang=0.0):
    """Dave's car keys: a ring, a black fob and a silver key."""
    R = rot(cx, cy, ang)
    p.circle(*R(0, 0), 20 * s, outline=OUT, width=max(3, int(9 * s)))
    p.circle(*R(0, 0), 20 * s, outline=SILVER, width=max(2, int(5 * s)))
    def box(x0, y0, x1, y1, col, grow=0):
        p.poly([R(x0 - grow, y0 - grow), R(x1 + grow, y0 - grow), R(x1 + grow, y1 + grow), R(x0 - grow, y1 + grow)], col)
    box(14 * s, -16 * s, 70 * s, 16 * s, OUT, 4)
    box(14 * s, -16 * s, 70 * s, 16 * s, (40, 44, 56))
    p.circle(*R(48 * s, 0), 7 * s, fill=RED)
    box(-14 * s, 14 * s, 10 * s, 76 * s, OUT, 3)
    box(-14 * s, 14 * s, 10 * s, 76 * s, SILVER)
    box(-14 * s, 40 * s, -4 * s, 48 * s, OUT)
    box(-14 * s, 58 * s, -6 * s, 64 * s, OUT)

def padlock(p, cx, cy, s, col=RED):
    p.arc([cx - 16 * s, cy - 34 * s, cx + 16 * s, cy + 2 * s], 180, 360, OUT, max(4, int(11 * s)))
    p.arc([cx - 16 * s, cy - 34 * s, cx + 16 * s, cy + 2 * s], 180, 360, SILVER, max(3, int(6 * s)))
    p.rr([cx - 24 * s - 3, cy - 14 * s - 3, cx + 24 * s + 3, cy + 22 * s + 3], 6 * s, fill=OUT)
    p.rr([cx - 24 * s, cy - 14 * s, cx + 24 * s, cy + 22 * s], 5 * s, fill=col)
    p.circle(cx, cy + 2 * s, 5 * s, fill=OUT)

def washer(p, cx, cy, s, t, keys=False, spin=True, locked=False, disp=None):
    """The zoo's front-loader, with Dad's keys going round with the blankets (Ellie's video)."""
    P.orr(p, [cx - 70 * s, cy - 84 * s, cx + 70 * s, cy + 84 * s], 12 * s, (236, 236, 240), ow=4)
    p.rect([cx - 70 * s, cy - 84 * s, cx + 70 * s, cy - 52 * s], fill=(200, 204, 212))
    p.rr([cx + 2 * s, cy - 78 * s, cx + 62 * s, cy - 58 * s], 4 * s, fill=INK)
    p.text((cx + 32 * s, cy - 68 * s), disp or "SPIN", f2("dm", max(8, int(15 * s))), GREEN)
    if locked:
        padlock(p, cx - 40 * s, cy - 66 * s, 0.42 * s)
    shake = 3 * math.sin(t * 40) if spin else 0
    dc = (cx + shake * 0.4, cy + 14 * s)
    P.ocircle(p, dc[0], dc[1], 46 * s, (90, 96, 112), ow=4, shaded=False)
    p.circle(dc[0], dc[1], 36 * s, fill=(150, 200, 230))
    a0 = t * 7 if spin else 0.4
    for j in range(3):
        a = a0 + j * math.tau / 3
        px, py = dc[0] + 17 * s * math.cos(a), dc[1] + 17 * s * math.sin(a)
        p.rr([px - 13 * s, py - 9 * s, px + 13 * s, py + 9 * s], 5 * s, fill=BLANKETS[j])
    if keys:
        a = a0 + math.pi / 3
        car_keys(p, dc[0] + 12 * s * math.cos(a), dc[1] + 12 * s * math.sin(a), 0.3 * s, a * 1.3)
    for j in range(2):
        p.arc([dc[0] - 30 * s, dc[1] - 30 * s, dc[0] + 30 * s, dc[1] + 30 * s], 200 + j * 12, 232 + j * 12, (235, 248, 252), max(2, int(4 * s)))
    if spin:
        p.line([(cx - 80 * s + shake, cy + 70 * s), (cx - 96 * s + shake, cy + 70 * s)], OUT, 4)
        p.line([(cx + 80 * s - shake, cy + 70 * s), (cx + 96 * s - shake, cy + 70 * s)], OUT, 4)

def bean(p, x, y, s=1.0, ang=0.0):
    w, h = 11 * s, 7 * s
    ca, sa = math.cos(ang), math.sin(ang)
    pts = [(x + w * math.cos(a) * ca - h * math.sin(a) * sa, y + w * math.cos(a) * sa + h * math.sin(a) * ca) for a in [k * math.tau / 12 for k in range(12)]]
    p.poly([(px + (2 if px > x else -2), py + (2 if py > y else -2)) for px, py in pts], OUT)
    p.poly(pts, BEAN)

CEIL = [(120, 318), (930, 324), (300, 330), (760, 316), (470, 322), (620, 334), (210, 340), (850, 338), (380, 314), (1000, 330)]

def ceiling_beans(p, t, n=10, sparkly=1.0):
    """The Day 10 beans, still on the ceiling, still sparkly from the Day 13 glitter."""
    for i in range(min(n, len(CEIL))):
        x, y = CEIL[i]
        bean(p, x, y, 2.3, i * 0.7)
        if sparkly > 0:
            tw = 0.5 + 0.5 * math.sin(t * 7 + i * 1.9)
            sparkle(p, x + 14, y - 4, (10 + 10 * tw) * sparkly, fill=GLITTER[i % 5])

def home(p, t):
    P.living_room(p, t, FUND / 1000)
    ceiling_beans(p, t)

def mini_phone(p, cx, cy, s, t):
    """Ellie's phone with her video on it (small)."""
    w, h = 150 * s, 250 * s
    p.rr([cx - w / 2 - 5, cy - h / 2 - 5, cx + w / 2 + 5, cy + h / 2 + 5], 22 * s, fill=OUT, shadow=True)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 20 * s, fill=(30, 34, 44))
    sx0, sy0, sx1, sy1 = cx - w / 2 + 10 * s, cy - h / 2 + 26 * s, cx + w / 2 - 10 * s, cy + h / 2 - 26 * s
    p.rect([sx0, sy0, sx1, sy1], fill=(176, 212, 196))
    washer(p, cx, cy + 6 * s, 0.62 * s, t, keys=True, locked=True, disp="3:00")
    if (t % 1.0) < 0.6:
        p.circle(sx0 + 14 * s, sy0 + 16 * s, 7 * s, fill=RED)

# ---------------- Day 18 props ----------------
def cheque(p, cx, cy, s, t, amount="£150", payee="THE PENNYS", band=CONTEST, glow=0.0):
    """The contest's giant prize cheque."""
    w, h = 440 * s, 220 * s
    if glow > 0:
        with p.flat():
            for i in range(5):
                p.rr([cx - w / 2 - (40 - i * 8) * glow, cy - h / 2 - (40 - i * 8) * glow,
                      cx + w / 2 + (40 - i * 8) * glow, cy + h / 2 + (40 - i * 8) * glow], 40, fill=(255, 226, 120, 40))
    p.rr([cx - w / 2 - 6, cy - h / 2 - 6, cx + w / 2 + 6, cy + h / 2 + 6], 20 * s + 6, fill=OUT, shadow=True)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 20 * s, fill=CREAM)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 52 * s], 20 * s, fill=band)
    p.rect([cx - w / 2, cy - h / 2 + 30 * s, cx + w / 2, cy - h / 2 + 52 * s], fill=band)
    p.text((cx, cy - h / 2 + 27 * s), "TOWN VIDEO CONTEST", f2("anton", max(8, int(30 * s))), WHITE)
    p.text((cx - w / 2 + 24 * s, cy - 32 * s), "PAY:", f2("dm", max(8, int(24 * s))), (110, 100, 90), anchor="lm")
    p.text((cx - w / 2 + 90 * s, cy - 32 * s), payee, f2("anton", max(8, int(34 * s))), INK, anchor="lm")
    p.line([(cx - w / 2 + 24 * s, cy - 8 * s), (cx + w / 2 - 24 * s, cy - 8 * s)], (210, 200, 180), max(2, int(3 * s)))
    sc = 1 + 0.04 * math.sin(t * 5)
    p.text((cx + 70 * s, cy + 50 * s), amount, f2("anton", max(10, int(92 * s * sc))), MONEY_G)
    # the judge's squiggly signature
    pts = [(cx - w / 2 + 30 * s + k * 7 * s, cy + 62 * s + 10 * s * math.sin(k * 1.3)) for k in range(18)]
    p.line(pts, (60, 70, 130), max(2, int(4 * s)))

def mini_card(p, cx, cy, s, amount, band=CONTEST):
    w, h = 170 * s, 92 * s
    p.rr([cx - w / 2 - 4, cy - h / 2 - 4, cx + w / 2 + 4, cy + h / 2 + 4], 12 * s + 4, fill=OUT)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 12 * s, fill=CREAM)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 22 * s], 12 * s, fill=band)
    p.rect([cx - w / 2, cy - h / 2 + 12 * s, cx + w / 2, cy - h / 2 + 22 * s], fill=band)
    p.text((cx, cy + 12 * s), amount, f2("anton", max(8, int(46 * s))), MONEY_G)

def town_square(p, t):
    """The town square at night: shops, string lights, a big Christmas tree, cobbles."""
    p.rect([0, 300, 1080, 1010], fill=NIGHT)
    for i in range(18):
        x = (i * 151) % 1060 + 10; y = 320 + (i * 83) % 200
        tw = 0.5 + 0.5 * math.sin(t * 3 + i * 1.7)
        p.circle(x, y, 2 + 2 * tw, fill=WHITE)
    # shop fronts along the back
    shops = [(0, 600, 190, (120, 70, 80)), (190, 650, 380, (80, 96, 130)), (700, 640, 880, (110, 90, 70)), (880, 590, 1080, (90, 110, 96))]
    for x0, y0, x1, col in shops:
        p.rect([x0, y0, x1, 1010], fill=col)
        p.poly([(x0 - 10, y0), ((x0 + x1) / 2, y0 - 60), (x1 + 10, y0)], shade(col, .75))
        for wx in range(int(x0) + 30, int(x1) - 40, 70):
            for wy in (y0 + 40, y0 + 150):
                if wy + 60 < 1000:
                    on = ((wx * 7 + wy) % 5) != 0
                    p.rect([wx, wy, wx + 44, wy + 60], fill=(255, 220, 140) if on else shade(col, .6))
    string_lights(p, t, y=520)
    # cobbles
    p.rect([0, 1000, 1080, 1170], fill=(92, 88, 96))
    for r_, y in enumerate((1020, 1060, 1100, 1140)):
        for x in range(-40 + (r_ % 2) * 40, 1100, 80):
            p.rr([x + 4, y, x + 72, y + 30], 12, fill=(108, 104, 112))

def xmas_tree(p, cx, yb, s, t):
    p.rect([cx - 16 * s, yb - 40 * s, cx + 16 * s, yb], fill=(110, 70, 40))
    for k in range(3):
        w = (150 - k * 40) * s
        y1 = yb - 40 * s - k * 90 * s
        p.poly([(cx - w - 6, y1 + 4), (cx, y1 - 150 * s - 6), (cx + w + 6, y1 + 4)], OUT)
        p.poly([(cx - w, y1), (cx, y1 - 150 * s), (cx + w, y1)], (50, 140, 80) if k % 2 == 0 else (60, 156, 90))
    for i in range(12):
        bx = cx + (((i * 37) % 21) - 10) * 10 * s
        by = yb - 60 * s - (i * 31 % 260) * s
        on = 0.5 + 0.5 * math.sin(t * 5 + i * 1.3)
        p.circle(bx, by, 7 * s, fill=BULBS[i % 5] if on > 0.3 else shade(BULBS[i % 5], .6))
    star(p, cx, yb - 40 * s - 2 * 90 * s - 150 * s, 30 * s, GOLD, 0.2 * math.sin(t * 2))

def big_screen(p, t, cx=540, top=330, w=600, h=370):
    """The town square's big screen, playing Ellie's video."""
    x0, x1, y1 = cx - w / 2, cx + w / 2, top + h
    for lx in (x0 + 90, x1 - 90):
        p.rect([lx - 12, y1, lx + 12, 1000], fill=(40, 44, 56))
    with p.flat():
        for i in range(5):
            g = 50 - i * 10
            p.rr([x0 - g, top - g, x1 + g, y1 + g], 30 + g, fill=(120, 190, 255, 26))
    p.rr([x0 - 14, top - 14, x1 + 14, y1 + 14], 24, fill=(30, 32, 40), shadow=True)
    p.rect([x0, top, x1, y1], fill=(176, 212, 196))
    for gx in range(int(x0), int(x1), 60):   # zoo laundry tiles
        p.line([(gx, top), (gx, y1)], (160, 198, 182), 2)
    for gy in range(int(top), int(y1), 60):
        p.line([(x0, gy), (x1, gy)], (160, 198, 182), 2)
    washer(p, cx, top + h * 0.46, 1.35, t, keys=True, locked=True, disp="3:00")
    if (t % 1.0) < 0.6:
        p.circle(x0 + 30, top + 30, 12, fill=RED)
    p.text((x0 + 52, top + 30), "REC", f2("anton", 34), RED, anchor="lm")
    p.rect([x0, y1 - 54, x1, y1], fill=(20, 24, 34))
    p.text((cx, y1 - 27), "DAD WASHED HIS KEYS", f2("anton", 34), YEL)

CROWD = [(250, (70, 90, 140), (60, 40, 40)), (330, (150, 70, 80), (200, 170, 110)), (410, (60, 120, 100), (40, 30, 30)),
         (490, (180, 140, 60), (120, 80, 50)), (570, (90, 80, 150), (230, 200, 120)), (650, (200, 110, 60), None),
         (730, (70, 130, 160), (90, 60, 40)), (810, (140, 90, 140), (50, 40, 40))]

def crowd(p, t, laugh=0.0, y=950):
    """The town watching the screen, from behind; Bev (orange bobble hat) laughs hardest."""
    for i, (x, coat, hair) in enumerate(CROWD):
        sh = laugh * 5 * math.sin(t * 22 + i * 1.7)
        yy = y + sh + (i % 2) * 14
        p.rr([x - 46, yy + 10, x + 46, 1012], 30, fill=OUT)
        p.rr([x - 42, yy + 14, x + 42, 1012], 28, fill=coat)
        if hair is None:   # Bev: grey curls and an orange bobble hat
            for k in range(6):
                a = math.pi * (0.1 + 0.8 * k / 5)
                p.circle(x + 30 * math.cos(a), yy - 10 + 16 * math.sin(a), 13, fill=OUT)
            for k in range(6):
                a = math.pi * (0.1 + 0.8 * k / 5)
                p.circle(x + 30 * math.cos(a), yy - 10 + 16 * math.sin(a), 11, fill=(200, 200, 205))
            P.ocircle(p, x, yy - 20, 32, (200, 200, 205), ow=4, shaded=False)
            p.d.chord([(x - 36) * S, (yy - 62) * S, (x + 36) * S, (yy + 6) * S], 180, 360, fill=ORANGE)
            p.rect([x - 36, yy - 30, x + 36, yy - 20], fill=shade(ORANGE, .8))
            P.ocircle(p, x, yy - 62, 13, ORANGE, ow=3, shaded=False)
        else:
            P.ocircle(p, x, yy - 20, 32, hair, ow=4, shaded=False)
    if laugh > 0:
        for i, (x, _, hair) in enumerate(CROWD):
            q = ((t * 1.1 + i * 0.37) % 1)
            if (i in (1, 3, 7) or hair is None) and q < 0.8:
                txt = "HA HA HA" if hair is None else "HA!"
                p.text((x + (10 if i % 2 else -10), y - 70 - 50 * q), txt, f2("anton", 34 if hair is None else 30),
                       YEL if hair is None else WHITE)

def choice_rows(p, t, times, header, hdr_bg=(20, 30, 50), hdr_fg=YEL, top=330, dy=0.0, hi=None, size=50):
    """The A/B/C choice in three compact rows under a header. times = [header, A, B, C] appear times."""
    k = 1.0 if times[0] is None else eback(prog(t, times[0], times[0] + 0.35))
    if k > 0:
        p.rr([540 - 450 * k, top, 540 + 450 * k, top + 80], 30, fill=hdr_bg, shadow=True)
        if k > 0.9:
            p.text((540, top + 41), header, f2("anton", size), hdr_fg)
    for i, (L_, title, eff) in enumerate(MINI):
        q = eback(prog(t, times[i + 1], times[i + 1] + 0.3))
        if q <= 0: continue
        y = top + 94 + i * 94 + dy
        h = (hi or {}).get(L_, 0)
        if h > 0:
            g = 10 * h
            p.rr([540 - 450 * q - g, y - g, 540 + 450 * q + g, y + 82 + g], 28 + g, fill=WHITE)
        p.rr([540 - 450 * q, y, 540 + 450 * q, y + 82], 28, fill=P.OPT_COLS[L_], shadow=True)
        if q > 0.9:
            p.circle(140, y + 41, 31, fill=WHITE)
            p.text((140, y + 43), L_, f2("anton", 46), INK)
            p.text((190, y + 41), title, f2("anton", 40), INK, anchor="lm")
            p.text((968, y + 41), eff, f2("dm", 28), (40, 40, 50), anchor="rm")

def option_icon(p, L_, x, y, s, t):
    if L_ == "A":
        P.jar(p, x, y + 64 * s, 0.75 * s, 0.75)
        pill(p, x, y - 62 * s, "+£150", 1.0, bg=GREEN, fg=WHITE, size=int(28 * s))
    elif L_ == "B":
        mini_card(p, x - 30 * s, y - 22 * s, 0.62 * s, "£75")
        mini_card(p, x + 30 * s, y + 30 * s, 0.62 * s, "£75")
    else:
        mini_card(p, x, y + 8 * s, 0.78 * s, "£150")
        heart(p, x + 56 * s, y - 34 * s, 20 * s, ELLIE_P)

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    pill(p, 850, 192, "£150 PRIZE: WHOSE IS IT?", 1.0, bg=RED, fg=WHITE, size=24)

# ---------------- timings ----------------
def T():
    return dict(
        won=at(0, "won"),
        whose=at(0, "whose"),
        follow=at(3, "Follow") - 0.45,
        voted=at(4, "voted"),
        send=at(4, "Send"),
        screen=at(5, "big screen"),
        town=at(6, "whole"),
        keys=at(6, "keys"),
        gold=at(7, "Comedy"),
        second=at(8, "Second"),
        twins=at(8, "twins"),
        again=at(8, "Again"),
        first=at(9, "First"),
        pounds=at(9, "a hundred"),
        pennys=at(9, "the Pennys"),
        famous=at(10, "famous"),
        kevin=at(10, "Kevin"),
        star=at(14, "star"),
        kevin2=at(16, "Kevin"),
    )

@V.sounds
def sounds(L):
    tm = T()
    out = [(0.02, "thud"), (0.5, "pop"), (0.8, "pop"), (1.1, "pop"), (tm["won"], "cash"), (tm["whose"], "boing"), (3.0, "whoosh")]
    out += [(L(1)[0] + 0.05, "pop"), (L(2)[0] + 0.05, "pop")]
    out += [(at(3, "You"), "pop"), (tm["follow"], "ding")]
    out += [(L(4)[0] + 0.3, "pop"), (tm["voted"], "ding"), (tm["send"], "pop")]
    out += [(tm["screen"], "ding"), (tm["screen"] + 0.6, "pop"), (L(6)[0] + 0.05, "thud"), (tm["keys"], "boing")]
    out += [(tm["gold"], "ding")]
    out += [(tm["second"], "pop"), (tm["twins"], "pop"), (tm["again"], "boing")]
    out += [(tm["first"], "thud"), (tm["pounds"], "cash"), (tm["pennys"], "ding"), (tm["famous"], "boing")]
    out += [(at(11, "Fund"), "ding"), (at(11, "Happiness") + 0.6, "pop"), (at(11, "House"), "pop")]
    out += [(L(12)[0] + 0.1, "pop"), (at(12, "A:"), "pop"), (at(12, "B:"), "pop"), (at(12, "Or C"), "pop"), (at(12, "Her video"), "ding")]
    out += [(L(13)[0] + 0.05, "ding"), (L(14)[0] + 0.05, "ding"), (tm["star"], "boing"), (L(15)[0] + 0.05, "ding"), (L(16)[0] + 0.05, "boing")]
    out += [(L(17)[0] + 0.1, "pop"), (at(17, "or Crumbs"), "boing"), (at(17, "Day nineteen"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0, 3)
def hook(p, t, L):
    tm = T()
    a1, e1 = L(1); a2, e2 = L(2)
    yf = 1150
    home(p, t)
    # tug of war over the prize cheque: Ellie (left) v Sue (right)
    tug = 14 * math.sin(t * 5)
    ex, es = 250, 0.8
    P.ellie(p, ex, yf, es, "angry" if t < a1 or t > e1 + 0.2 else "grin", t, talk=V.talk(t, "ellie"))
    sx, ss = 830, 0.8
    P.sue(p, sx, yf, ss, "shock" if a1 < t < a2 else "angry", t, talk=V.talk(t, "sue"))
    ccx, ccy = 532 + tug, 985
    cheque(p, ccx, ccy, 0.92, t)
    P.ocircle(p, ccx - 202, ccy + 10, 24, P.SKIN, ow=4, shaded=False)
    P.ocircle(p, ccx + 202, ccy + 10, 26, P.SKIN, ow=4, shaded=False)
    for j, (dx, dy) in enumerate([(-250, -40), (250, -40)]):   # strain lines
        q = (t * 3 + j * 0.5) % 1
        p.line([(ccx + dx * (1 + 0.1 * q), ccy + dy), (ccx + dx * (1 + 0.1 * q) + (-20 if dx < 0 else 20), ccy + dy - 14)], WHITE, 5)
    if a1 - 0.1 < t < a2 - 0.1:
        pill(p, ex - 20, 1128, "MY VIDEO!", prog(t, a1, a1 + 0.3), bg=ELLIE_P, fg=WHITE, size=36)
    if a2 - 0.1 < t:
        pill(p, sx - 40, 1128, "HOLIDAY JAR!", prog(t, a2, a2 + 0.3), bg=(232, 116, 150), fg=WHITE, size=36)
    # title card with the A/B/C choice inside it from the very first frames, then the rows rise to the top
    slide = eio(prog(t, 3.0, 3.5))
    hi = {}
    for L_, word in (("A", "You"), ("B", "decide"), ("C", "gets")):
        tt = at(3, word)
        hi[L_] = prog(t, tt - 0.05, tt + 0.1) * (1 - prog(t, tt + 0.6, tt + 0.8))
    if slide < 1:
        y0, dx2 = 330, -1200 * slide
        p.rect([0 + dx2, y0, 1080 + dx2, 900], fill=(11, 18, 32, 235))
        p.text((540 + dx2, y0 + 62), "DAY 18", f2("anton", 104), YEL)
        p.text((540 + dx2, y0 + 158), "DAD'S KEY VIDEO WON £150!", f2("anton", 68), WHITE)
        p.text((540 + dx2, y0 + 238), "BUT WHOSE MONEY IS IT? PICK ONE:", f2("dm", 42), (255, 190, 120))
    fol = t >= tm["follow"]
    choice_rows(p, t, [3.15, 0.3, 0.55, 0.8], "FOLLOW SO YOU NEVER MISS A VOTE" if fol else "YOU DECIDE WHO GETS IT",
                hdr_bg=YEL if fol else (20, 30, 50), hdr_fg=INK if fol else YEL,
                dy=176 * (1 - slide), hi=hi, size=44 if fol else 50)

@V.scene(4)
def result(p, t, L):
    tm = T()
    a4, e4 = L(4)
    p.text((540, 365), "YESTERDAY, YOU VOTED...", f2("anton", 76), YEL)
    P.result_bars(p, t, tm["voted"] - 0.3, VOTES, top=440)
    labels = ["DAD'S KEY VIDEO", "ALFIE FEEDS KEVIN", "NEW CRUMBS VIDEO"]
    for i, lab in enumerate(labels):
        q = prog(t, tm["voted"] + 0.2 + i * 0.2, tm["voted"] + 0.5 + i * 0.2)
        if q > 0:
            p.text((200, 440 + i * 150 + 55), lab, f2("dm", 36), INK if i == 0 else MUTED, anchor="lm")
    pill(p, 540, 940, "A WINS! SEND IN DAD'S KEY VIDEO", prog(t, tm["send"], tm["send"] + 0.3), bg=P.OPT_COLS["A"], size=40)
    if t > tm["send"] + 1.0:
        pill(p, 540, 1060, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, tm["send"] + 1.0, tm["send"] + 1.3), bg=WHITE, size=28)
    for j, (sx_, sy_) in enumerate([(130, 365), (950, 365)]):
        sparkle(p, sx_, sy_, 14 + 6 * math.sin(t * 5 + j * 1.7), fill=YEL)

@V.scene(5, 7)
def screen(p, t, L):
    tm = T()
    a5, e5 = L(5); a6, e6 = L(6); a7, e7 = L(7)
    yf = 1150
    town_square(p, t)
    xmas_tree(p, 990, 1005, 0.8, t)
    big_screen(p, t, top=350)
    crowd(p, t, laugh=prog(t, tm["screen"] + 0.4, tm["screen"] + 0.8))
    pill(p, 540, 770, "THE WHOLE TOWN IS WATCHING", prog(t, tm["screen"] + 0.6, tm["screen"] + 0.9), bg=RED, fg=WHITE, size=32)
    # Dad, mortified, on the left
    dx, ds = 150, 0.8
    P.dave(p, dx, yf, ds, "shock" if t < e6 + 0.3 else "worried", t, talk=V.talk(t, "dave"))
    if t > a6 - 0.2:
        sweat(p, dx + 92, 760, 0.9, t)
    # Ellie on the right, delighted
    ex, es = 930, 0.8
    P.ellie(p, ex, yf, es, "grin", t, talk=V.talk(t, "ellie"))
    if t > tm["gold"]:
        pill(p, ex - 40, 1128, "COMEDY GOLD", prog(t, tm["gold"], tm["gold"] + 0.3), bg=YEL, size=34)
        for j, (sx_, sy_) in enumerate([(ex - 90, 700), (ex + 60, 690)]):
            sparkle(p, sx_, sy_, 14 + 7 * math.sin(t * 6 + j * 1.6), fill=YEL)

@V.scene(8, 10)
def results(p, t, L):
    tm = T()
    a8, e8 = L(8); a9, e9 = L(9); a10, e10 = L(10)
    yf = 1150
    town_square(p, t)
    xmas_tree(p, 990, 1005, 0.8, t)
    crowd(p, t, laugh=0.4 * (1 - prog(t, T()["pennys"] - 0.3, T()["pennys"])))
    # the results board
    k = eback(prog(t, a8 - 0.3, a8 + 0.1))
    if k > 0:
        p.rr([540 - 440 * k, 340, 540 + 440 * k, 680], 34, fill=CONTEST, outline=YEL, width=6, shadow=True)
        if k > 0.9:
            p.text((540, 392), "CHRISTMAS VIDEO CONTEST", f2("anton", 50), WHITE)
            q2 = eback(prog(t, tm["second"], tm["second"] + 0.35))
            if q2 > 0:
                p.rr([540 - 400 * q2, 440, 540 + 400 * q2, 530], 26, fill=(220, 224, 232))
                if q2 > 0.9:
                    P.ocircle(p, 190, 485, 34, SILVER, ow=4, shaded=False)
                    p.text((190, 487), "2", f2("anton", 44), INK)
                    p.text((246, 485), "THE TWINS, NO. 22", f2("anton", 40), INK, anchor="lm")
                    if t > tm["again"]:
                        pill(p, 838, 485, "AGAIN.", prog(t, tm["again"], tm["again"] + 0.25), bg=RED, fg=WHITE, size=30)
            q1 = eback(prog(t, tm["first"], tm["first"] + 0.35))
            if q1 > 0:
                p.rr([540 - 410 * q1, 550, 540 + 410 * q1, 660], 30, fill=GOLD)
                if q1 > 0.9:
                    P.ocircle(p, 190, 605, 40, (255, 230, 120), ow=4, shaded=False)
                    p.text((190, 607), "1", f2("anton", 52), INK)
                    nm = "THE PENNYS" if t > tm["pennys"] - 0.1 else "..."
                    p.text((250, 605), nm, f2("anton", 50), INK, anchor="lm")
                    if t > tm["pounds"]:
                        p.text((905, 605), "£150", f2("anton", 56), MONEY_G, anchor="rm")
    # Dad on the left: mortified, then delighted
    dx, ds = 175, 0.78
    win = t > tm["pennys"]
    P.dave(p, dx, yf, ds, "grin" if win else "worried", t, wave=1 if win else 0)
    if win:
        hx, hy = wave_hand(dx, yf, ds, t, (250, 240, 150))
        P.ocircle(p, hx, hy, 250 * ds * .18 * .6, P.SKIN, ow=4, shaded=False)
    # the prize cheque pops up
    q = eback(prog(t, tm["pennys"], tm["pennys"] + 0.4))
    if q > 0:
        cheque(p, 545, 1010, 0.8 * q, t, glow=q)
        for j, (sx_, sy_) in enumerate([(350, 900), (740, 905), (380, 1110), (715, 1105)]):
            sparkle(p, sx_, sy_, (14 + 8 * math.sin(t * 6 + j * 1.7)) * q, fill=YEL)
    # Alfie hops in on the right
    if t > a10 - 0.5:
        ax, as_ = 890, 0.9
        rise = 1 - eo(prog(t, a10 - 0.5, a10 - 0.1))
        P.alfie(p, ax, yf + 300 * rise - hop_y(t, 22, 7.0), as_, "grin", t, wave=1, talk=V.talk(t, "alfie"))
        hx, hy = wave_hand(ax, yf + 300 * rise - hop_y(t, 22, 7.0), as_, t, ALFIE_DIMS)
        fist(p, (hx, hy), ALFIE_DIMS, as_)
        qk = eback(prog(t, tm["kevin"] - 0.1, tm["kevin"] + 0.25))
        if qk > 0:
            bx, by, br = 735, 790, 82 * qk
            p.circle(bx, by, br + 6, fill=OUT)
            p.circle(bx, by, br, fill=(240, 220, 190))
            if qk > 0.9:
                kevin(p, bx + 8, by + 18, 0.42, t)
                star(p, bx + 56, by - 56, 16, GOLD, t)
        if t > tm["famous"]:
            pill(p, ax - 30, 1128, "FAMOUS!", prog(t, tm["famous"], tm["famous"] + 0.3), bg=(88, 178, 100), fg=WHITE, size=34)

@V.scene(11)
def stats(p, t, L):
    a11, e11 = L(11)
    tf = at(11, "Fund") - 0.3
    P.stats_panel(p, t, tf, [("MONEY", 48.1, GREEN, "£481.00"), ("HAPPINESS", 85, YEL, "85/100"), ("HOUSE", 65, ORANGE, "65/100")])
    tu = at(11, "until")
    pill(p, 540, 990, "THE £150 WAITS FOR YOUR VOTE", prog(t, tu, tu + 0.3), bg=WHITE, size=32)
    th = at(11, "Happiness") + 0.6
    pill(p, 540, 1085, "HAPPINESS -5: THE £150 ROW", prog(t, th, th + 0.3), bg=YEL, size=32)

@V.scene(12)
def vote(p, t, L):
    a12, e12 = L(12)
    tA, tB, tC = at(12, "A:"), at(12, "B:"), at(12, "Or C")
    top = 306
    k = eback(prog(t, a12 - 0.1, a12 + 0.3))
    if k > 0:
        p.rr([540 - 470 * k, top, 540 + 470 * k, top + 150], 36, fill=(20, 30, 50))
        if k > 0.9:
            p.text((540, top + 75), "WHO GETS THE £150?", f2("anton", 64), WHITE)
    for i, ((letter, title, eff), t1) in enumerate(zip(OPTIONS, (tA, tB, tC))):
        q = eback(prog(t, t1 - 0.1, t1 + 0.3))
        if q <= 0: continue
        y = top + 176 + i * 200
        p.rr([540 - 470 * q, y, 540 + 470 * q, y + 176], 40, fill=P.OPT_COLS[letter])
        if q > 0.9:
            p.circle(160, y + 88, 58, fill=WHITE)
            p.text((160, y + 90), letter, f2("anton", 80), INK)
            p.text((250, y + 60), title, f2("dm", 46), INK, anchor="lm")
            p.text((250, y + 126), eff, f2("dm", 30), (40, 40, 50), anchor="lm")
            option_icon(p, letter, 905, y + 92, q, t)
    th = at(12, "Her video")
    pill(p, 540, 1112, "THE JAR STILL NEEDS £519", prog(t, th, th + 0.3), bg=RED, fg=WHITE, size=32)

@V.scene(13, 16)
def pitches(p, t, L):
    tm = T()
    a13, e13 = L(13); a14, e14 = L(14); a15, e15 = L(15); a16, e16 = L(16)
    yf = 1150
    home(p, t)
    if t < a15 - 0.2:
        # Sue (team A) and Dad (team B)
        sx, ss = 250, 0.9
        P.sue(p, sx, yf, ss, "grin", t, wave=1 if t < a14 else 0, talk=V.talk(t, "sue"))
        pill(p, sx, 450, "TEAM A!", prog(t, a13 + 0.1, a13 + 0.4), bg=P.OPT_COLS["A"], size=48)
        if t > a13 + 0.6:
            pill(p, sx, 540, "EVERY PENNY COUNTS", prog(t, a13 + 0.6, a13 + 0.9), bg=YEL, size=30)
        if t > a14 - 0.2:
            dx, ds = 800, 0.9
            P.dave(p, dx, yf, ds, "grin", t, wave=1, talk=V.talk(t, "dave"))
            pill(p, dx, 450, "TEAM B!", prog(t, a14 + 0.1, a14 + 0.4), bg=P.OPT_COLS["B"], size=48)
            if t > tm["star"] - 0.1:
                pill(p, dx, 540, "I'M THE STAR!", prog(t, tm["star"] - 0.1, tm["star"] + 0.2), bg=GOLD, size=32)
                for j, (ox, oy) in enumerate([(-130, 640), (140, 630), (-60, 600), (70, 590)]):
                    r_ = (18 + 8 * math.sin(t * 6 + j * 1.3)) * eback(prog(t, tm["star"], tm["star"] + 0.3))
                    if r_ > 1:
                        star(p, dx + ox, oy, r_, GOLD, t * 2 + j)
        return
    # Ellie (team C) and Alfie (asking for Kevin)
    ex, es = 260, 0.9
    P.ellie(p, ex, yf, es, "grin", t, talk=V.talk(t, "ellie"))
    pill(p, ex, 450, "TEAM C!", prog(t, a15 + 0.1, a15 + 0.4), bg=P.OPT_COLS["C"], size=48)
    if t > a15 + 0.5:
        pill(p, ex, 540, "I FILMED IT!", prog(t, a15 + 0.5, a15 + 0.8), bg=ELLIE_P, fg=WHITE, size=32)
    if t > a16 - 0.3:
        ax, as_ = 820, 0.95
        P.alfie(p, ax, yf - hop_y(t, 24, 7.0), as_, "grin", t, wave=1, talk=V.talk(t, "alfie"))
        hx, hy = wave_hand(ax, yf - hop_y(t, 24, 7.0), as_, t, ALFIE_DIMS)
        fist(p, (hx, hy), ALFIE_DIMS, as_)
        qk = eback(prog(t, tm["kevin2"] - 0.1, tm["kevin2"] + 0.25))
        if qk > 0:
            bx, by, br = 640, 520, 96 * qk
            p.circle(bx, by, br + 6, fill=OUT)
            p.circle(bx, by, br, fill=(240, 220, 190))
            if qk > 0.9:
                kevin(p, bx + 10, by + 22, 0.5, t)
                pill(p, bx, by + 132, "KEVIN WANTS SOME", 1.0, bg=(88, 178, 100), fg=WHITE, size=26)

@V.scene(17)
def final(p, t, L):
    a17, _ = L(17)
    home(p, t)
    tcr, td = at(17, "or Crumbs") - 0.3, at(17, "Day nineteen") - 0.5
    hdr = "COMMENT A, B OR C!" if t < tcr else ("OR CRUMBS CHOOSES AGAIN" if t < td else "DAY 19 TOMORROW")
    choice_rows(p, t, [a17 - 0.1, a17, a17 + 0.15, a17 + 0.3], hdr, hdr_bg=WHITE if t < tcr else (RED if t < td else YEL),
                hdr_fg=INK if t >= td or t < tcr else WHITE, top=340)
    xs, yf2, sc = (130, 320, 510, 700), 1150, 0.7
    P.sue(p, xs[1], yf2, sc, "grin", t)
    P.dave(p, xs[0], yf2, sc, "grin", t)
    P.ellie(p, xs[2], yf2, sc * .95, "grin", t, hold="phone")
    P.alfie(p, xs[3], yf2, sc * .95, "grin", t, wave=1)
    hx, hy = wave_hand(xs[3], yf2, sc * .95, t, ALFIE_DIMS)
    fist(p, (hx, hy), ALFIE_DIMS, sc * .95)
    kanga_crumbs(p, 940, yf2, 0.5, t, hop=hop_y(t, 30 if t > tcr else 10, 6.0))

if __name__ == "__main__":
    V.main()
