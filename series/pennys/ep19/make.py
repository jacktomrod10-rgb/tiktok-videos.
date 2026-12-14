import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P

DAY = 19
FUND_BEFORE = 481.00
FUND = 631.00         # vote A won a 1-1-0 tie (a tie goes to the first letter): all £150 in the holiday jar (481 -> 631)
VOTES = {"A": 1, "B": 1, "C": 0}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "Snow day! Eleven days to go, and the Pennys still need three hundred and sixty-nine pounds.", "*Snow day!* *11 days* to go, and the Pennys still need *£369*."),
    ("alfie", "Where's Crumbs?", "Where's *Crumbs?*"),
    ("narrator", "Snow means money. You pick how. Follow, so you never miss a vote.", "Snow means *money*. *You* pick how. *Follow*, so you never miss a *vote*."),
    ("narrator", "But first: last time, it was a tie! One vote for Eh, one for B.", "But first: last time, it was a *tie!* *One vote* for *A*, *one* for *B*."),
    ("narrator", "A tie goes to the first letter. So it's A: all a hundred and fifty pounds in the holiday jar.", "A tie goes to the *first letter*. So it's *A*: all *£150* in the *holiday jar*."),
    ("sue", "Every Penny counts!", "*Every Penny* counts!"),
    ("ellie", "My video. My money. My life is over.", "*My video.* *My money.* My life is *over.*"),
    ("dave", "Cheer up, love. I'll make you beans on toast.", "*Cheer up*, love. I'll make you *beans on toast.*"),
    ("ellie", "With cheese?", "With *cheese?*"),
    ("dave", "Don't push it.", "*Don't push it.*"),
    ("narrator", "One more vote, and B would have won. Your comment really counts.", "*One more vote*, and *B* would have *won*. Your *comment* really *counts*."),
    ("narrator", "Fund: six hundred and thirty-one pounds. Happiness: eighty out of a hundred. House: sixty-five.", "Fund: *£631*. Happiness: *80/100*. House: *65/100*."),
    ("sue", "The street chat's going mad! Ten pounds a drive, to dig the cars out!", "The *street chat's* going mad! *£10 a drive*, to *dig the cars out!*"),
    ("narrator", "A: dig out cars, ten pounds a drive, in the freezing cold. B: a snow kangaroo for the street's snowman contest. Fifty pounds, if it wins. Or C: kanga-dog sledge rides. Two pounds a go, if Crumbs behaves.", "*A*: *dig out cars*, *£10 a drive*, in the *freezing cold*. *B*: a *snow kangaroo* for the street's *snowman contest*. *£50*, if it *wins*. Or *C*: *kanga-dog sledge rides*. *£2 a go*, if *Crumbs behaves*."),
    ("dave", "Pick A! I've got a shovel and a dream!", "Pick *A!* I've got a *shovel* and a *dream!*"),
    ("alfie", "Pick B! A snow Kevin!", "Pick *B!* A *snow Kevin!*"),
    ("sue", "And the twins always come second!", "And the *twins* always come *second!*"),
    ("ellie", "Pick C. I'm not digging.", "Pick *C*. I'm *not digging.*"),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day twenty, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 20*, tomorrow."),
]

V = Video(
    "pennys-ep19", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
)


OUT = P.OUT
ROO = (176, 112, 64)          # kangaroo costume brown
ROO_IN = (236, 176, 150)
KEV = (204, 122, 70)          # Kevin, a real (red) kangaroo
KEV_BELLY = (242, 204, 160)
GLITTER = [(255, 120, 200), (255, 214, 80), (120, 230, 255), (250, 250, 255), (190, 140, 255)]
BEAN = (222, 92, 44)
CREAM = (252, 244, 222)
SILVER = (196, 202, 212)
GOLD = (255, 200, 60)
MONEY_G = (40, 150, 90)
ELLIE_P = (128, 92, 200)
SNOW = (246, 249, 253)
SNOW_S = (208, 222, 240)      # snow in shadow
SNOW_D = (184, 202, 226)
CAR_RED = (214, 64, 70)
CAR_COLS = [(90, 130, 200), (214, 64, 70), (240, 200, 70)]
WOOD = (170, 112, 66)
TOAST = (222, 168, 92)
CHEESE = (255, 210, 80)

OPTIONS = [("A", "Dig out cars", "£10 A DRIVE, FREEZING WORK"),
           ("B", "Snow kangaroo", "£50 IF IT WINS THE CONTEST"),
           ("C", "Kanga-dog sledge", "£2 A GO, IF CRUMBS BEHAVES")]
MINI = [("A", "DIG OUT CARS", "£10 A DRIVE"),
        ("B", "SNOW KANGAROO", "£50 IF IT WINS"),
        ("C", "SLEDGE RIDES", "£2 A GO")]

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
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

# ---------------- body landmarks (match studio/pennys.py) ----------------
ALFIE_DIMS = (150, 150, 110)
DAVE_DIMS = (250, 240, 150)

def breathe(t):
    return 1 + 0.012 * math.sin(t * 2.4)

def wave_hand(x, yf, s, t, dims):
    """Where the raised (wave=1) right hand is, matching pennys._body."""
    tw, th, lh = dims[0] * s, dims[1] * s * breathe(t), dims[2] * s
    top = yf - lh - th
    aw = tw * .18
    r0 = (x + tw / 2 - aw * .7, top + aw * .9)
    ang = -1.05 + 0.3 * math.sin(t * 9)
    return r0[0] + math.cos(ang) * th * .75, r0[1] + math.sin(ang) * th * .75

def rest_hand(x, yf, s, t, dims):
    """Where the lowered right hand is (wave=0)."""
    tw, th, lh = dims[0] * s, dims[1] * s * breathe(t), dims[2] * s
    top = yf - lh - th
    aw = tw * .18
    return x + tw / 2 + aw * .55, top + th * .8

def fist(p, xy, dims, s):
    P.ocircle(p, xy[0], xy[1], dims[0] * s * .18 * .6, P.SKIN, ow=4, shaded=False)

def hop_y(t, amp=60, speed=6.0):
    return abs(math.sin(t * speed)) * amp

def heads(who, x, yf, s, t):
    """(head centre x, y, radius) for a family member drawn at (x, yf, s), matching studio/pennys.py."""
    if who == "dave":
        top = yf - 150 * s - 240 * s * breathe(t)
        hr = 92 * s
        return x, top - hr * .82 + math.sin(t * 2.0) * 4 * s, hr
    if who == "sue":
        top = yf - 150 * s - 220 * s * breathe(t)
        hr = 82 * s
        return x, top - hr * .82 + math.sin(t * 2.0 + 1) * 4 * s, hr
    if who == "ellie":
        top = yf - 160 * s - 200 * s
        hr = 72 * s
        return x, top - hr * .82 + math.sin(t * 2.0 + 2) * 3 * s, hr
    bob = abs(math.sin(t * 3.0)) * 8 * s
    top = yf - bob - 110 * s - 150 * s * breathe(t)
    hr = 70 * s
    return x, top - hr * .82, hr

HATS = {"dave": ((40, 60, 110), (230, 230, 236)), "sue": ((232, 116, 150), (255, 230, 120)),
        "ellie": ((60, 56, 80), (200, 170, 255)), "alfie": ((70, 150, 90), (255, 220, 90))}

def hat(p, who, x, yf, s, t):
    """A woolly bobble hat for the snow scenes."""
    hx, hy, hr = heads(who, x, yf, s, t)
    col, bob_c = HATS[who]
    lift = {"dave": 0.0, "sue": 0.22, "ellie": 0.12, "alfie": 0.28}[who]
    hy -= hr * lift
    w = hr * (1.1 if who != "sue" else 1.2)
    p.d.chord([(hx - w - 5) * S, (hy - hr * 1.18 - 5) * S, (hx + w + 5) * S, (hy + hr * .2 + 5) * S], 180, 360, fill=OUT)
    p.d.chord([(hx - w) * S, (hy - hr * 1.18) * S, (hx + w) * S, (hy + hr * .2) * S], 180, 360, fill=col)
    for k in range(5):   # knit ribs
        xx = hx - w * .6 + k * w * .3
        p.line([(xx, hy - hr * .5), (xx, hy - hr * .78)], shade(col, .8), max(2, int(4 * s)))
    p.rr([hx - w - 6, hy - hr * .5 - 4, hx + w + 6, hy - hr * .18 + 4], hr * .18, fill=OUT)
    p.rr([hx - w - 2, hy - hr * .5, hx + w + 2, hy - hr * .18], hr * .15, fill=bob_c)
    P.ocircle(p, hx, hy - hr * 1.2, hr * .26, bob_c, ow=4, shaded=False)

def heart(p, cx, cy, r, col=(255, 90, 120)):
    p.circle(cx - r * .5, cy - r * .2, r * .58, fill=col)
    p.circle(cx + r * .5, cy - r * .2, r * .58, fill=col)
    p.poly([(cx - r * 1.05, cy - r * .02), (cx + r * 1.05, cy - r * .02), (cx, cy + r * 1.05)], col)

def rot(cx, cy, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    return lambda px, py: (cx + px * ca - py * sa, cy + px * sa + py * ca)

def opoly(p, pts, fill, ow=5):
    cx = sum(x for x, _ in pts) / len(pts)
    cy = sum(y for _, y in pts) / len(pts)
    big = []
    for x, y in pts:
        dx, dy = x - cx, y - cy
        d = math.hypot(dx, dy) or 1
        big.append((x + dx / d * ow, y + dy / d * ow))
    p.poly(big, OUT)
    p.poly(pts, fill)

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
def kanga_crumbs(p, x, yf, s, t, hop=0.0, ears_k=1.0, mood="happy", snowy=0.0):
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
            if snowy > 0:
                p.ell([ex - 22 * s, top - 2, ex + 22 * s, top + 34 * s], fill=SNOW)
    P.crumbs(p, x, y, s, mood, t)
    if ears_k > 0.5:
        p.ell([x - 62 * s - 4, y - 112 * s - 4, x + 8 * s + 4, y - 52 * s + 4], fill=OUT)
        p.ell([x - 62 * s, y - 112 * s, x + 8 * s, y - 52 * s], fill=ROO_IN)
        p.arc([x - 56 * s, y - 108 * s, x + 2 * s, y - 70 * s], 200, 340, shade(ROO_IN, .7), max(3, 5 * s))
    if snowy > 0:   # snow on his back and head
        p.ell([x - 60 * s, y - 168 * s, x + 90 * s, y - 138 * s], fill=SNOW)
        p.ell([hx - 46 * s, hy - 76 * s, hx + 40 * s, hy - 46 * s], fill=SNOW)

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
    E(x - 60 * s, y - 80 * s, 18 * s, 13 * s, KEV_BELLY, 0)
    p.circle(x - 74 * s, y - 84 * s, 6 * s, fill=INK)
    p.circle(x - 37 * s, y - 98 * s, 7 * s, fill=INK)
    p.circle(x - 35 * s, y - 100 * s, 2.5 * s, fill=WHITE)
    p.arc([x - 70 * s, y - 82 * s, x - 48 * s, y - 66 * s], 20, 150, OUT, max(2, 3 * s))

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

def home(p, t, level=None):
    P.living_room(p, t, (FUND if level is None else level) / 1000)
    ceiling_beans(p, t)

# ---------------- Day 19: snow ----------------
FLAKES = [(random.Random(k).uniform(20, 1060), random.Random(k + 99).uniform(0, 1), random.Random(k + 7).uniform(0.6, 1.3)) for k in range(44)]

def snowfall(p, t, y0=300, y1=1160, n=44):
    for i, (x, ph, sp) in enumerate(FLAKES[:n]):
        y = y0 + ((ph + t * 0.075 * sp) % 1) * (y1 - y0)
        xx = x + 16 * math.sin(t * 1.3 + i)
        p.circle(xx, y, 3 + 3 * sp, fill=(250, 252, 255))

def sky(p, top, bot, y0=300, y1=900):
    n = 10
    for i in range(n):
        c = mix(top, bot, i / (n - 1))
        p.rect([0, y0 + (y1 - y0) * i / n, 1080, y0 + (y1 - y0) * (i + 1) / n + 1], fill=c)

STREET = [(165, "22", (150, 170, 196)), (405, "27", (210, 180, 120)), (645, "33", (200, 140, 160)), (885, "40", (170, 190, 140))]

def snow_street(p, t, ground=900):
    """The Pennys' street, snowed in: snowy roofs, lit windows, white pavement."""
    sky(p, (176, 192, 214), (222, 230, 242), 300, ground)
    for i, (cx, num, col) in enumerate(STREET):
        w = 216
        x0, x1 = cx - w / 2, cx + w / 2
        p.poly([(x0 - 14, 606), (cx, 486), (x1 + 14, 606)], OUT)
        p.poly([(x0 - 6, 600), (cx, 496), (x1 + 6, 600)], (150, 92, 82))
        # snow on the roof
        p.poly([(x0 - 16, 604), (cx, 480), (x1 + 16, 604), (x1 - 6, 590), (cx, 506), (x0 + 6, 590)], OUT)
        p.poly([(x0 - 10, 598), (cx, 486), (x1 + 10, 598), (x1 - 8, 586), (cx, 512), (x0 + 8, 586)], SNOW)
        for k in range(4):   # icicles
            ix = x0 + 20 + k * 58
            p.poly([(ix - 6, 604), (ix + 6, 604), (ix, 604 + 18 + (k % 2) * 10)], (220, 236, 250))
        p.rect([x0, 604, x1, ground], fill=col)
        p.rect([x1 - 8, 604, x1, ground], fill=shade(col, .85))
        for wx in (x0 + 24, x1 - 84):
            p.rr([wx - 4, 626, wx + 64, 704], 6, fill=OUT)
            p.rect([wx, 630, wx + 60, 700], fill=(255, 226, 150))
            p.rect([wx + 28, 630, wx + 32, 700], fill=OUT)
            p.rr([wx - 6, 700, wx + 66, 712], 4, fill=SNOW)   # snow on the sill
        p.rr([x0 + 18, 786, cx - 46, 852], 6, fill=OUT)
        p.rect([x0 + 22, 790, cx - 50, 848], fill=(255, 226, 150))
        p.rr([cx - 36, 772, cx + 36, ground], 8, fill=OUT)
        p.rr([cx - 32, 776, cx + 32, ground], 6, fill=shade(col, .6))
        p.circle(cx + 20, 842, 5, fill=YEL)
        p.rr([cx - 28, 728, cx + 28, 762], 8, fill=(236, 230, 216))
        p.text((cx, 746), num, f2("anton", 28), INK)
    # deep snow on the ground, with soft blue drifts
    p.rect([0, ground - 14, 1080, 1170], fill=SNOW)
    with p.flat():
        for i, (x, w) in enumerate([(120, 260), (430, 300), (760, 280), (1000, 240)]):
            p.ell([x - w / 2, ground - 40, x + w / 2, ground + 10], fill=SNOW)
        for i in range(6):
            x = (i * 211 + 60) % 1080
            p.ell([x - 120, 1030 + (i % 3) * 40, x + 120, 1060 + (i % 3) * 40], fill=SNOW_S)

def snowed_car(p, x, yf, s, t, col=CAR_RED, dug=0.0):
    """A small hatchback buried in snow (dug = 0..1 how much has been cleared)."""
    car(p, x, yf, s, t, col)
    k = 1 - clamp(dug)
    if k <= 0: return
    # a thick white blanket on the roof and bonnet, and a drift over the wheels
    p.ell([x - 120 * s, yf - (262 + 40 * k) * s, x + 160 * s, yf - 200 * s], fill=SNOW_D)
    p.ell([x - 114 * s, yf - (258 + 40 * k) * s, x + 154 * s, yf - 206 * s], fill=SNOW)
    p.ell([x - 230 * s, yf - (190 + 30 * k) * s, x - 40 * s, yf - 130 * s], fill=SNOW)
    p.ell([x - 260 * s, yf - 70 * s * k - 10 * s, x + 260 * s, yf + 30 * s], fill=SNOW)
    p.ell([x - 200 * s, yf - 40 * s * k - 10 * s, x + 120 * s, yf + 10 * s], fill=SNOW_S)

def car(p, x, yf, s, t, col=CAR_RED):
    """A small hatchback, side view, facing left. x = centre, yf = ground."""
    opoly(p, [(x - 120 * s, yf - 146 * s), (x - 70 * s, yf - 232 * s), (x + 130 * s, yf - 232 * s), (x + 180 * s, yf - 146 * s)], shade(col, .92), 5)
    p.poly([(x - 98 * s, yf - 150 * s), (x - 60 * s, yf - 218 * s), (x + 20 * s, yf - 218 * s), (x + 20 * s, yf - 150 * s)], (170, 214, 240))
    p.poly([(x + 34 * s, yf - 150 * s), (x + 34 * s, yf - 218 * s), (x + 122 * s, yf - 218 * s), (x + 160 * s, yf - 150 * s)], (170, 214, 240))
    P.orr(p, [x - 210 * s, yf - 156 * s, x + 210 * s, yf - 44 * s], 38 * s, col, ow=5)
    p.rr([x - 200 * s, yf - 100 * s, x + 200 * s, yf - 88 * s], 6 * s, fill=shade(col, .8))
    p.circle(x - 196 * s, yf - 124 * s, 15 * s, fill=(255, 236, 150))
    for wx in (x - 128 * s, x + 128 * s):
        P.ocircle(p, wx, yf - 44 * s, 44 * s, (40, 42, 50), ow=4, shaded=False)
        p.circle(wx, yf - 44 * s, 20 * s, fill=SILVER)

def drift_mound(p, x, yf, s, t, shake=0.0):
    """A snowdrift big enough to hide a kanga-dog."""
    dx = shake * 5 * math.sin(t * 40)
    p.ell([x - 190 * s + dx - 5, yf - 150 * s - 5, x + 190 * s + dx + 5, yf + 40 * s + 5], fill=SNOW_D)
    p.ell([x - 190 * s + dx, yf - 150 * s, x + 190 * s + dx, yf + 40 * s], fill=SNOW)
    p.ell([x - 120 * s + dx, yf - 136 * s, x + 30 * s + dx, yf - 96 * s], fill=WHITE)
    p.ell([x - 170 * s + dx, yf - 20 * s, x + 170 * s + dx, yf + 40 * s], fill=SNOW_S)

def ears_out(p, x, y, s, t, k):
    """Just the kanga-dog's tall costume ears poking out of the snow."""
    if k <= 0: return
    k = eback(clamp(k))
    for sx in (-1, 1):
        wig = math.sin(t * 9 + sx) * 5 * s
        ex = x + sx * 34 * s
        top = y - 190 * s * k + wig
        p.ell([ex - 26 * s - 5, top - 5, ex + 26 * s + 5, y + 5], fill=OUT)
        p.ell([ex - 26 * s, top, ex + 26 * s, y], fill=ROO)
        p.ell([ex - 13 * s, top + 22 * s, ex + 13 * s, y - 10 * s], fill=ROO_IN)
        p.ell([ex - 22 * s, top - 2, ex + 22 * s, top + 30 * s], fill=SNOW)
    p.ell([x - 90 * s, y - 20 * s, x + 90 * s, y + 24 * s], fill=SNOW)

def shovel(p, hx, hy, s, ang=-0.9):
    """A snow shovel held at (hx, hy); ang = handle direction from the hand to the blade."""
    bx, by = hx + math.cos(ang) * 230 * s, hy - math.sin(ang) * 230 * s
    tx, ty = hx - math.cos(ang) * 60 * s, hy + math.sin(ang) * 60 * s
    P.oline(p, (tx, ty), (bx, by), WOOD, 14 * s, ow=4)
    R = rot(bx, by, -ang + math.pi / 2)
    blade = [R(-70 * s, 0), R(70 * s, 0), R(60 * s, 100 * s), R(-60 * s, 100 * s)]
    opoly(p, blade, (90, 130, 200), 4)
    p.poly([R(-50 * s, 72 * s), R(50 * s, 72 * s), R(56 * s, 96 * s), R(-56 * s, 96 * s)], SNOW)
    p.rr([tx - 30 * s, ty - 10 * s, tx + 30 * s, ty + 10 * s], 6 * s, fill=OUT)

def snow_kangaroo(p, x, yf, s, t, k=1.0):
    """Alfie's snow kangaroo, facing left: big feet, a long fat tail, short arms, a long snout, tall ears."""
    if k <= 0: return
    q = eback(clamp(k))
    s = s * q
    def E(cx, cy, rx, ry, col=SNOW, ow=5):
        p.ell([cx - rx - ow, cy - ry - ow, cx + rx + ow, cy + ry + ow], fill=SNOW_D)
        p.ell([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
    # the long tail along the ground, tapering to the right
    tail = [(x + 40 * s, yf - 120 * s), (x + 230 * s, yf - 30 * s), (x + 236 * s, yf - 6 * s), (x + 40 * s, yf - 30 * s)]
    opoly(p, tail, SNOW, 5)
    E(x - 70 * s, yf - 26 * s, 90 * s, 26 * s)                       # big hind foot, pointing left
    E(x + 10 * s, yf - 110 * s, 96 * s, 90 * s)                      # haunch
    E(x - 20 * s, yf - 230 * s, 80 * s, 110 * s)                     # body
    p.arc([x - 70 * s, yf - 250 * s, x + 10 * s, yf - 160 * s], 30, 170, SNOW_D, max(3, int(6 * s)))   # pouch
    for sx in (-1, 1):
        E(x - 10 * s + sx * 26 * s, yf - 470 * s, 20 * s, 64 * s)      # tall ears
    E(x - 30 * s, yf - 380 * s, 58 * s, 52 * s)                        # head
    E(x - 96 * s, yf - 362 * s, 44 * s, 26 * s)                        # snout, pointing left
    p.circle(x - 34 * s, yf - 396 * s, 9 * s, fill=INK)               # coal eye
    p.circle(x - 134 * s, yf - 366 * s, 8 * s, fill=INK)              # coal nose tip
    p.poly([(x - 124 * s, yf - 356 * s), (x - 124 * s, yf - 340 * s), (x - 170 * s, yf - 346 * s)], ORANGE)   # carrot
    E(x - 96 * s, yf - 270 * s, 30 * s, 14 * s)                        # short arms
    E(x - 90 * s, yf - 236 * s, 28 * s, 13 * s)
    for j in range(2):
        p.circle(x - 10 * s, yf - 250 * s + j * 40 * s, 7 * s, fill=INK)   # coal buttons

def sledge(p, x, yf, s, t):
    """A wooden sledge, side view, with a rope at the front (left)."""
    p.line([(x - 150 * s, yf - 20 * s), (x + 130 * s, yf - 20 * s)], OUT, max(4, int(16 * s)))
    p.line([(x - 150 * s, yf - 20 * s), (x + 130 * s, yf - 20 * s)], SILVER, max(2, int(8 * s)))
    p.arc([x - 190 * s, yf - 80 * s, x - 110 * s, yf - 10 * s], 90, 270, OUT, max(4, int(16 * s)))
    p.arc([x - 190 * s, yf - 80 * s, x - 110 * s, yf - 10 * s], 90, 270, SILVER, max(2, int(8 * s)))
    for xx in (x - 100 * s, x + 80 * s):
        p.rect([xx - 8 * s, yf - 60 * s, xx + 8 * s, yf - 20 * s], fill=OUT)
    P.orr(p, [x - 140 * s, yf - 84 * s, x + 140 * s, yf - 56 * s], 10 * s, WOOD, ow=4)

def beans_on_toast(p, cx, cy, s, t, cheese=0.0):
    """A plate of Dave's beans on toast."""
    p.ell([cx - 110 * s - 4, cy - 34 * s - 4, cx + 110 * s + 4, cy + 34 * s + 4], fill=OUT)
    p.ell([cx - 110 * s, cy - 34 * s, cx + 110 * s, cy + 34 * s], fill=WHITE)
    p.ell([cx - 80 * s, cy - 22 * s, cx + 80 * s, cy + 22 * s], fill=(230, 232, 236))
    P.orr(p, [cx - 70 * s, cy - 44 * s, cx + 70 * s, cy + 6 * s], 12 * s, TOAST, ow=4)
    p.rr([cx - 60 * s, cy - 38 * s, cx + 60 * s, cy], 10 * s, fill=tint(TOAST, .3))
    for i in range(9):
        bx = cx - 46 * s + (i % 5) * 23 * s
        by = cy - 30 * s + (i // 5) * 16 * s
        bean(p, bx, by, 1.1 * s, i * 0.9)
    # steam
    for j in range(2):
        q = (t * 0.9 + j * 0.5) % 1
        pts = [(cx - 20 * s + j * 40 * s + 8 * s * math.sin(q * 9 + k), cy - 60 * s - k * 12 * s - 30 * s * q) for k in range(5)]
        p.line(pts, (250, 250, 255), max(2, int(5 * s)))

def cheese_wedge(p, cx, cy, s):
    pts = [(cx - 50 * s, cy + 30 * s), (cx + 50 * s, cy + 30 * s), (cx + 50 * s, cy - 10 * s), (cx - 50 * s, cy + 10 * s)]
    opoly(p, pts, CHEESE, 4)
    p.poly([(cx - 50 * s, cy + 10 * s), (cx + 50 * s, cy - 10 * s), (cx + 40 * s, cy - 30 * s), (cx - 50 * s, cy + 4 * s)], tint(CHEESE, .3))
    for hx, hy, r in [(-20, 18, 7), (16, 14, 9), (34, 22, 5)]:
        p.circle(cx + hx * s, cy + hy * s, r * s, fill=shade(CHEESE, .85))

def sulk_cloud(p, cx, cy, s, t):
    """A little grey rain cloud over Ellie's head."""
    dx = 6 * math.sin(t * 2)
    for ox, oy, r in [(-40, 6, 34), (0, -12, 44), (44, 4, 34), (0, 14, 34)]:
        p.circle(cx + dx + ox * s, cy + oy * s, (r + 4) * s, fill=OUT)
    for ox, oy, r in [(-40, 6, 34), (0, -12, 44), (44, 4, 34), (0, 14, 34)]:
        p.circle(cx + dx + ox * s, cy + oy * s, r * s, fill=(150, 156, 170))
    for j in range(5):
        q = (t * 1.6 + j * 0.37) % 1
        x = cx + dx - 50 * s + j * 25 * s
        y = cy + 40 * s + q * 80 * s
        p.line([(x, y), (x - 4 * s, y + 16 * s)], (120, 180, 255), max(2, int(5 * s)))

def notes_fly(p, t, t0, x0, y0, x1, y1, n=3):
    """£50 notes flying from (x0, y0) into the jar at (x1, y1)."""
    for j in range(n):
        q = prog(t, t0 + j * 0.25, t0 + 0.7 + j * 0.25)
        if 0 < q < 1:
            x = lerp(x0, x1, eo(q)); y = lerp(y0, y1, q) - 120 * math.sin(math.pi * q)
            R = rot(x, y, 0.6 * math.sin(q * 6 + j))
            pts = [R(-46, -24), R(46, -24), R(46, 24), R(-46, 24)]
            opoly(p, pts, (150, 210, 160), 4)
            p.text(R(0, 2), "£50", f2("anton", 26), MONEY_G)

def chat_phone(p, cx, cy, k, t, msgs, times):
    """Sue's phone, open on the street group chat (big). msgs = [(name, text, mine)], times = pop-in times."""
    k = eback(clamp(k))
    if k <= 0.02: return
    w, h = 640 * k, 560 * k
    p.rr([cx - w / 2 - 6, cy - h / 2 - 6, cx + w / 2 + 6, cy + h / 2 + 6], 46 * k, fill=OUT, shadow=True)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40 * k, fill=(30, 34, 44))
    if k < 0.9: return
    p.rr([cx - w / 2 + 16, cy - h / 2 + 16, cx + w / 2 - 16, cy + h / 2 - 16], 28, fill=(240, 244, 250))
    p.rr([cx - w / 2 + 16, cy - h / 2 + 16, cx + w / 2 - 16, cy - h / 2 + 86], 28, fill=(60, 140, 90))
    p.rect([cx - w / 2 + 16, cy - h / 2 + 60, cx + w / 2 - 16, cy - h / 2 + 86], fill=(60, 140, 90))
    p.text((cx, cy - h / 2 + 51), "STREET CHAT · 94", f2("anton", 40), WHITE)
    for i, ((name, txt, col), t1) in enumerate(zip(msgs, times)):
        q = eback(prog(t, t1, t1 + 0.3))
        if q <= 0: continue
        y = cy - h / 2 + 150 + i * 104
        bw = 540 * q
        x0 = cx - w / 2 + 34
        p.rr([x0, y - 40, x0 + bw, y + 40], 24, fill=col)
        if q > 0.9:
            p.text((x0 + 24, y - 16), name, f2("dm", 24), (70, 70, 90), anchor="lm")
            p.text((x0 + 24, y + 16), txt, f2("anton", 34), INK, anchor="lm")

def scale_beam(p, t, ang, top=520):
    """A balance: post, beam tilted by ang (positive = right side down), two pans."""
    cx = 540
    p.rr([cx - 120, 1050, cx + 120, 1090], 16, fill=OUT)
    p.rr([cx - 110, 1054, cx + 110, 1086], 14, fill=GOLD)
    p.rect([cx - 14, top, cx + 14, 1054], fill=OUT)
    p.rect([cx - 8, top, cx + 8, 1054], fill=GOLD)
    R = rot(cx, top, ang)
    pans = []
    for sx in (-1, 1):
        ex, ey = R(sx * 320, 0)
        pans.append((ex, ey))
    p.line([R(-330, 0), R(330, 0)], OUT, 22)
    p.line([R(-326, 0), R(326, 0)], GOLD, 12)
    P.ocircle(p, cx, top, 22, GOLD, ow=4, shaded=False)
    out = []
    for ex, ey in pans:
        py = ey + 190
        p.line([(ex, ey), (ex - 110, py)], OUT, 4)
        p.line([(ex, ey), (ex + 110, py)], OUT, 4)
        p.d.chord([(ex - 140) * S, (py - 50) * S, (ex + 140) * S, (py + 50) * S], 0, 180, fill=OUT)
        p.d.chord([(ex - 134) * S, (py - 44) * S, (ex + 134) * S, (py + 44) * S], 0, 180, fill=GOLD)
        out.append((ex, py))
    return out

def vote_bubble(p, cx, cy, s, letter, label="1 VOTE"):
    """A comment bubble with a letter in it."""
    w, h = 170 * s, 110 * s
    p.rr([cx - w / 2 - 5, cy - h / 2 - 5, cx + w / 2 + 5, cy + h / 2 + 5], 30 * s, fill=OUT)
    p.poly([(cx - 30 * s, cy + h / 2 - 2), (cx - 2 * s, cy + h / 2 - 2), (cx - 36 * s, cy + h / 2 + 34 * s)], OUT)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 26 * s, fill=P.OPT_COLS[letter])
    p.text((cx, cy - 12 * s), letter, f2("anton", int(54 * s)), INK)
    p.text((cx, cy + 32 * s), label, f2("dm", int(22 * s)), INK)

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
        snowed_car(p, x + 10 * s, y + 70 * s, 0.32 * s, t, CAR_COLS[0], dug=0.0)
        pill(p, x, y - 64 * s, "£10", 1.0, bg=GREEN, fg=WHITE, size=int(28 * s))
    elif L_ == "B":
        snow_kangaroo(p, x - 10 * s, y + 82 * s, 0.3 * s, t)
        pill(p, x + 64 * s, y - 50 * s, "£50?", 1.0, bg=GREEN, fg=WHITE, size=int(24 * s))
    else:
        sledge(p, x + 20 * s, y + 70 * s, 0.42 * s, t)
        kanga_crumbs(p, x + 30 * s, y + 44 * s, 0.24 * s, t, hop=0)
        pill(p, x - 40 * s, y - 64 * s, "£2", 1.0, bg=GREEN, fg=WHITE, size=int(26 * s))

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    pill(p, 850, 192, "SNOW DAY: £369 TO GO", 1.0, bg=(90, 150, 220), fg=WHITE, size=24)

# ---------------- timings ----------------
def T():
    return dict(
        snow=at(0, "Snow day"),
        eleven=at(0, "Eleven"),
        need=at(0, "three hundred"),
        crumbs=V.L(1)[1] + 0.05,
        money=at(2, "money"),
        pick=at(2, "You pick"),
        follow=at(2, "Follow") - 0.45,
        tie=at(3, "tie"),
        onea=at(3, "One vote"),
        oneb=at(3, "one for B"),
        first=at(4, "first letter"),
        soA=at(4, "So it's A"),
        jar=at(4, "holiday jar"),
        over=at(6, "over"),
        beans=at(7, "beans"),
        cheese=at(8, "cheese"),
        push=at(9, "push"),
        more=at(10, "One more"),
        bwon=at(10, "B would"),
        counts=at(10, "Your comment"),
        ten=at(12, "Ten pounds"),
        dig=at(12, "dig"),
        shovel=at(14, "shovel"),
        dream=at(14, "dream"),
        kevin=at(15, "snow Kevin"),
        twins=at(16, "twins"),
        second=at(16, "second"),
        notdig=at(17, "not digging"),
    )

@V.sounds
def sounds(L):
    tm = T()
    out = [(0.02, "thud"), (0.3, "pop"), (0.55, "pop"), (0.8, "pop"), (tm["need"], "cash"), (2.4, "whoosh")]
    out += [(L(1)[0] + 0.05, "pop"), (tm["crumbs"], "boing"), (tm["crumbs"] + 0.5, "boing")]
    out += [(tm["pick"], "pop"), (tm["follow"], "ding")]
    out += [(L(3)[0] + 0.3, "pop"), (tm["tie"], "boing"), (tm["onea"], "pop"), (tm["oneb"], "pop")]
    out += [(tm["first"], "ding"), (tm["jar"], "cash")]
    out += [(L(5)[0] + 0.05, "cash"), (L(6)[0] + 0.05, "thud"), (tm["over"], "boing")]
    out += [(tm["beans"], "ding"), (tm["cheese"], "pop"), (tm["push"], "thud")]
    out += [(L(10)[0] + 0.1, "pop"), (tm["bwon"], "thud"), (tm["counts"], "ding")]
    out += [(at(11, "Fund"), "ding"), (at(11, "Happiness") + 0.6, "pop"), (at(11, "House"), "pop")]
    out += [(L(12)[0] + 0.1, "pop"), (L(12)[0] + 0.6, "pop"), (L(12)[0] + 1.1, "pop"), (tm["ten"], "cash"), (L(12)[1] - 0.3, "pop")]
    out += [(L(13)[0] + 0.1, "pop"), (at(13, "A:"), "pop"), (at(13, "B:"), "pop"), (at(13, "Or C"), "pop"), (at(13, "if Crumbs"), "boing")]
    out += [(L(14)[0] + 0.05, "ding"), (tm["dream"], "boing"), (L(15)[0] + 0.05, "ding"), (tm["kevin"], "pop")]
    out += [(tm["second"], "ding"), (L(17)[0] + 0.05, "ding"), (tm["notdig"], "thud")]
    out += [(L(18)[0] + 0.1, "pop"), (at(18, "or Crumbs"), "boing"), (at(18, "Day twenty"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0, 2)
def hook(p, t, L):
    tm = T()
    a1, e1 = L(1)
    yf = 1150
    snow_street(p, t)
    snowed_car(p, 470, 1000, 0.62, t, CAR_COLS[0])
    # Alfie in his bobble hat, looking for Crumbs
    ax, as_ = 210, 0.95
    P.alfie(p, ax, yf, as_, "shock" if a1 - 0.2 < t < tm["crumbs"] else "grin", t, wave=1 if t > tm["crumbs"] else 0,
            talk=V.talk(t, "alfie"))
    hat(p, "alfie", ax, yf, as_, t)
    if t > tm["crumbs"]:
        hx, hy = wave_hand(ax, yf, as_, t, ALFIE_DIMS)
        fist(p, (hx, hy), ALFIE_DIMS, as_)
    # the drift Crumbs is hiding in; his ears pop out, then he hops out
    dxm, dym = 800, 1150
    hop_out = prog(t, tm["crumbs"] + 0.5, tm["crumbs"] + 1.1)
    drift_mound(p, dxm, dym, 0.95, t, shake=prog(t, a1, a1 + 0.2) * (1 - prog(t, tm["crumbs"], tm["crumbs"] + 0.1)))
    if hop_out <= 0:
        ears_out(p, dxm - 30, dym - 130, 0.8, t, prog(t, tm["crumbs"], tm["crumbs"] + 0.35))
    else:
        cx_ = lerp(dxm, 860, eo(hop_out))
        kanga_crumbs(p, cx_, yf - 10, 0.55, t, hop=hop_y(t, 70, 5.0) + 160 * math.sin(math.pi * hop_out) * (hop_out < 1), snowy=1.0)
    if t > tm["crumbs"]:
        pill(p, 800, 1128, "FOUND HIM!", prog(t, tm["crumbs"], tm["crumbs"] + 0.3), bg=YEL, size=34)
    snowfall(p, t)
    # title card with the A/B/C choice inside it from the first frames, then the rows rise to the top
    slide = eio(prog(t, 2.4, 2.9))
    hi = {}
    for L_, off in (("A", 0.0), ("B", 0.35), ("C", 0.7)):
        tt = tm["pick"] + off
        hi[L_] = prog(t, tt - 0.05, tt + 0.1) * (1 - prog(t, tt + 0.35, tt + 0.5))
    if slide < 1:
        y0, dx2 = 330, -1200 * slide
        p.rect([0 + dx2, y0, 1080 + dx2, 900], fill=(11, 18, 32, 235))
        p.text((540 + dx2, y0 + 62), "DAY 19", f2("anton", 104), YEL)
        p.text((540 + dx2, y0 + 158), "SNOW DAY! £369 TO GO", f2("anton", 72), WHITE)
        p.text((540 + dx2, y0 + 238), "TURN SNOW INTO MONEY. PICK ONE:", f2("dm", 42), (170, 210, 255))
    fol = t >= tm["follow"]
    choice_rows(p, t, [2.55, 0.25, 0.5, 0.75], "FOLLOW SO YOU NEVER MISS A VOTE" if fol else "YOU PICK HOW",
                hdr_bg=YEL if fol else (20, 30, 50), hdr_fg=INK if fol else YEL,
                dy=176 * (1 - slide), hi=hi, size=44 if fol else 50)

@V.scene(3, 4)
def result(p, t, L):
    tm = T()
    a3, e3 = L(3)
    p.text((540, 365), "LAST TIME, YOU VOTED...", f2("anton", 76), YEL)
    P.result_bars(p, t, tm["onea"] - 0.3, VOTES, top=440)
    labels = ["ALL IN THE JAR", "SPLIT IT 50/50", "ELLIE KEEPS IT"]
    for i, lab in enumerate(labels):
        q = prog(t, tm["onea"] - 0.1 + i * 0.2, tm["onea"] + 0.2 + i * 0.2)
        if q > 0:
            p.text((200, 440 + i * 150 + 55), lab, f2("dm", 36), INK if i < 2 else MUTED, anchor="lm")
    if t > tm["tie"]:
        pill(p, 540, 930, "IT'S A TIE! 1 VOTE EACH", prog(t, tm["tie"], tm["tie"] + 0.3), bg=RED, fg=WHITE, size=40)
    if t > tm["first"]:
        pill(p, 540, 1030, "A TIE GOES TO THE FIRST LETTER: A WINS", prog(t, tm["first"], tm["first"] + 0.3), bg=P.OPT_COLS["A"], size=34)
    if t > tm["jar"] + 0.3:
        pill(p, 540, 1120, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, tm["jar"] + 0.3, tm["jar"] + 0.6), bg=WHITE, size=28)
    for j, (sx_, sy_) in enumerate([(110, 365), (970, 365)]):
        sparkle(p, sx_, sy_, 14 + 6 * math.sin(t * 5 + j * 1.7), fill=YEL)

@V.scene(5, 9)
def jar_scene(p, t, L):
    tm = T()
    a5, e5 = L(5); a6, e6 = L(6); a7, e7 = L(7); a8, e8 = L(8); a9, e9 = L(9)
    yf = 1150
    lvl = FUND_BEFORE + (FUND - FUND_BEFORE) * eo(prog(t, a5 + 0.2, a5 + 1.4))
    home(p, t, lvl if t < a7 - 0.3 else FUND)
    ex, es = 830, 0.9
    if t < a7 - 0.3:
        # Sue drops three £50 notes in the jar on the shelf
        sx, ss = 300, 0.9
        P.sue(p, sx, yf, ss, "grin", t, wave=1, talk=V.talk(t, "sue"))
        notes_fly(p, t, a5 - 0.1, sx + 120, 640, 760, 460)
        P.money_pop(p, t, a5 + 0.4, "+£150", x=600, y=680)
        if t > a5 + 0.2:
            pill(p, sx, 520, "EVERY PENNY COUNTS!", prog(t, a5 + 0.2, a5 + 0.5), bg=YEL, size=32)
        if t > a5 + 1.0:
            pill(p, 790, 385, "JAR: £631", prog(t, a5 + 1.0, a5 + 1.3), bg=GREEN, fg=WHITE, size=34)
    else:
        # Dad brings beans on toast
        dx, ds = 280, 0.9
        P.dave(p, dx, yf, ds, "grin" if t < a9 - 0.1 else "happy", t, talk=V.talk(t, "dave"))
        hx, hy = rest_hand(dx, yf, ds, t, DAVE_DIMS)
        beans_on_toast(p, hx + 60, hy - 40, 0.95, t)
        fist(p, (hx, hy), DAVE_DIMS, ds)
        if t > tm["beans"]:
            pill(p, dx, 520, "BEANS ON TOAST", prog(t, tm["beans"], tm["beans"] + 0.3), bg=ORANGE, size=34)
        if a8 - 0.1 < t:
            q = eback(prog(t, a8 - 0.1, a8 + 0.25))
            bx, by = ex - 230, 560
            p.circle(bx, by, 86 * q + 6, fill=OUT)
            p.circle(bx, by, 86 * q, fill=WHITE)
            p.circle(bx + 70 * q, by + 90 * q, 16 * q, fill=WHITE)
            if q > 0.9:
                cheese_wedge(p, bx, by, 1.0)
                if t > tm["push"]:
                    cross(p, bx, by, 70, prog(t, tm["push"], tm["push"] + 0.3))
    # Ellie sulks on the right, under her own rain cloud
    sulking = t > a6 - 0.2
    mood = "sad" if sulking else "neutral"
    if a8 - 0.1 < t < e8 + 0.2:
        mood = "happy"
    if t > tm["push"]:
        mood = "angry"
    P.ellie(p, ex, yf, es, mood, t, talk=V.talk(t, "ellie"))
    if sulking:
        hx, hy, hr = heads("ellie", ex, yf, es, t)
        k = eback(prog(t, a6 - 0.2, a6 + 0.2))
        if k > 0.9:
            sulk_cloud(p, ex, hy - hr * 1.9, 1.0, t)
    if a6 < t < a7 - 0.3:
        pill(p, ex, 1128, "MY LIFE IS OVER", prog(t, tm["over"] - 0.2, tm["over"] + 0.1), bg=ELLIE_P, fg=WHITE, size=34)
    if t > tm["push"]:
        pill(p, ex, 1128, "NO CHEESE", prog(t, tm["push"], tm["push"] + 0.3), bg=RED, fg=WHITE, size=34)

@V.scene(10)
def counts(p, t, L):
    tm = T()
    a10, e10 = L(10)
    tip = eio(prog(t, tm["bwon"] - 0.2, tm["bwon"] + 0.4))
    ang = 0.16 * tip + 0.015 * math.sin(t * 3) * (1 - tip)
    pans = scale_beam(p, t, ang, top=560)
    (ax_, ay_), (bx_, by_) = pans
    vote_bubble(p, ax_, ay_ - 70, 1.0, "A")
    vote_bubble(p, bx_, by_ - 70, 1.0, "B")
    # one more vote drops onto B
    q = prog(t, tm["more"] + 0.2, tm["bwon"] - 0.2)
    if q > 0:
        yy = lerp(380, by_ - 190, eo(q)) if q < 1 else by_ - 190
        vote_bubble(p, bx_ + 30, yy, 0.9, "B", "YOUR VOTE?")
    p.text((540, 380), "ONE MORE VOTE...", f2("anton", 72), YEL)
    if t > tm["bwon"]:
        pill(p, 540, 470, "...AND B WOULD HAVE WON", prog(t, tm["bwon"], tm["bwon"] + 0.3), bg=P.OPT_COLS["B"], size=40)
    if t > tm["counts"]:
        pill(p, 540, 1130, "YOUR COMMENT REALLY COUNTS", prog(t, tm["counts"], tm["counts"] + 0.3), bg=YEL, size=36)

@V.scene(11)
def stats(p, t, L):
    a11, e11 = L(11)
    tf = at(11, "Fund") - 0.3
    P.stats_panel(p, t, tf, [("MONEY", 63.1, GREEN, "£631.00"), ("HAPPINESS", 80, YEL, "80/100"), ("HOUSE", 65, ORANGE, "65/100")])
    tu = at(11, "Fund") + 0.4
    pill(p, 540, 990, "+£150 IN THE JAR: £369 TO GO", prog(t, tu, tu + 0.3), bg=GREEN, fg=WHITE, size=32)
    th = at(11, "Happiness") + 0.6
    pill(p, 540, 1085, "HAPPINESS -5: ELLIE SULKS", prog(t, th, th + 0.3), bg=YEL, size=32)

@V.scene(12)
def chat(p, t, L):
    tm = T()
    a12, e12 = L(12)
    yf = 1150
    snow_street(p, t)
    snowed_car(p, 260, 1010, 0.6, t, CAR_COLS[1])
    snowed_car(p, 820, 1010, 0.6, t, CAR_COLS[0])
    sx, ss = 190, 0.85
    P.sue(p, sx, yf, ss, "shock" if t < tm["ten"] else "grin", t, hold="phone", talk=V.talk(t, "sue"))
    hat(p, "sue", sx, yf, ss, t)
    msgs = [("NO. 14", "DIG MY CAR OUT? £10", (214, 222, 234)),
            ("BEV, NO. 9", "ME TOO! £10", (214, 222, 234)),
            ("NO. 40", "MY TAXI'S BURIED!", (214, 222, 234)),
            ("NO. 22", "SNOWMAN CONTEST: £50!", (255, 236, 160))]
    times = [a12 + 0.1, a12 + 0.6, a12 + 1.1, e12 - 0.3]
    snowfall(p, t, n=30)
    chat_phone(p, 650, 660, prog(t, a12 - 0.25, a12 + 0.1), t, msgs, times)
    if t > tm["ten"]:
        pill(p, 650, 1010, "12 CARS STUCK", prog(t, tm["ten"], tm["ten"] + 0.3), bg=RED, fg=WHITE, size=36)

@V.scene(13)
def vote(p, t, L):
    a13, e13 = L(13)
    tA, tB, tC = at(13, "A:"), at(13, "B:"), at(13, "Or C")
    top = 306
    k = eback(prog(t, a13 - 0.1, a13 + 0.3))
    if k > 0:
        p.rr([540 - 470 * k, top, 540 + 470 * k, top + 150], 36, fill=(20, 30, 50))
        if k > 0.9:
            p.text((540, top + 75), "HOW DO WE CASH IN?", f2("anton", 64), WHITE)
    for i, ((letter, title, eff), t1) in enumerate(zip(OPTIONS, (tA, tB, tC))):
        q = eback(prog(t, t1 - 0.1, t1 + 0.3))
        if q <= 0: continue
        y = top + 176 + i * 200
        p.rr([540 - 470 * q, y, 540 + 470 * q, y + 176], 40, fill=P.OPT_COLS[letter])
        if q > 0.9:
            p.circle(160, y + 88, 58, fill=WHITE)
            p.text((160, y + 90), letter, f2("anton", 80), INK)
            p.text((250, y + 60), title, f2("dm", 46), INK, anchor="lm")
            p.text((250, y + 126), eff, f2("dm", 28), (40, 40, 50), anchor="lm")
            option_icon(p, letter, 905, y + 92, q, t)
    th = at(13, "if Crumbs")
    pill(p, 540, 1112, "THE JAR STILL NEEDS £369", prog(t, th, th + 0.3), bg=RED, fg=WHITE, size=32)
    snowfall(p, t, n=20)

@V.scene(14, 17)
def pitches(p, t, L):
    tm = T()
    a14, e14 = L(14); a15, e15 = L(15); a16, e16 = L(16); a17, e17 = L(17)
    yf = 1150
    snow_street(p, t)
    if t < a16 - 0.2:
        # Dad (team A) with his shovel, and Alfie (team B) by his snow kangaroo
        dx, ds = 250, 0.9
        P.dave(p, dx, yf, ds, "grin", t, talk=V.talk(t, "dave"))
        hat(p, "dave", dx, yf, ds, t)
        hx, hy = rest_hand(dx, yf, ds, t, DAVE_DIMS)
        shovel(p, hx, hy, 1.0, ang=1.25 + 0.08 * math.sin(t * 4))
        fist(p, (hx, hy), DAVE_DIMS, ds)
        pill(p, dx, 450, "TEAM A!", prog(t, a14 + 0.1, a14 + 0.4), bg=P.OPT_COLS["A"], size=48)
        if t > tm["shovel"]:
            pill(p, dx, 540, "A SHOVEL AND A DREAM", prog(t, tm["shovel"], tm["shovel"] + 0.3), bg=YEL, size=30)
        if t > a15 - 0.3:
            snow_kangaroo(p, 900, 1140, 0.8, t, prog(t, a15 - 0.3, a15 + 0.2))
            ax, as_ = 600, 0.95
            ay = yf - hop_y(t, 24, 7.0)
            P.alfie(p, ax, ay, as_, "grin", t, wave=1, talk=V.talk(t, "alfie"))
            hat(p, "alfie", ax, ay, as_, t)
            hx2, hy2 = wave_hand(ax, ay, as_, t, ALFIE_DIMS)
            fist(p, (hx2, hy2), ALFIE_DIMS, as_)
            pill(p, ax, 450, "TEAM B!", prog(t, a15 + 0.1, a15 + 0.4), bg=P.OPT_COLS["B"], size=48)
            if t > tm["kevin"]:
                pill(p, 880, 540, "SNOW KEVIN", prog(t, tm["kevin"], tm["kevin"] + 0.3), bg=(88, 178, 100), fg=WHITE, size=30)
        snowfall(p, t, n=30)
        return
    # Sue (the twins always come second) and Ellie (team C) with the kanga-dog and the sledge
    sx, ss = 230, 0.88
    P.sue(p, sx, yf, ss, "grin", t, wave=1 if t < a17 else 0, talk=V.talk(t, "sue"))
    hat(p, "sue", sx, yf, ss, t)
    if t > tm["twins"] - 0.1:
        q = eback(prog(t, tm["twins"] - 0.1, tm["twins"] + 0.25))
        mx, my = 520, 560
        p.circle(mx, my, 70 * q + 6, fill=OUT)
        p.circle(mx, my, 70 * q, fill=SILVER)
        if q > 0.9:
            p.text((mx, my + 4), "2ND", f2("anton", 50), INK)
            p.poly([(mx - 40, my - 64), (mx - 10, my - 64), (mx - 30, my - 130), (mx - 60, my - 130)], (90, 150, 220))
            p.poly([(mx + 40, my - 64), (mx + 10, my - 64), (mx + 30, my - 130), (mx + 60, my - 130)], RED)
        if t > tm["second"]:
            pill(p, sx + 60, 450, "THE TWINS: ALWAYS 2ND", prog(t, tm["second"], tm["second"] + 0.3), bg=YEL, size=32)
    if t > a17 - 0.3:
        sledge(p, 820, 1150, 0.9, t)
        kanga_crumbs(p, 640, 1150, 0.5, t, hop=hop_y(t, 18, 6.0), snowy=1.0)
        p.line([(820 - 150 * 0.9, 1150 - 60 * 0.9), (600, 1150 - 90)], OUT, 6)
        ex, es = 880, 0.85
        P.ellie(p, ex, yf - 40, es, "angry" if t > tm["notdig"] else "neutral", t, talk=V.talk(t, "ellie"))
        hat(p, "ellie", ex, yf - 40, es, t)
        pill(p, ex - 40, 450, "TEAM C!", prog(t, a17 + 0.1, a17 + 0.4), bg=P.OPT_COLS["C"], size=48)
        if t > tm["notdig"]:
            pill(p, ex - 60, 540, "I'M NOT DIGGING", prog(t, tm["notdig"], tm["notdig"] + 0.3), bg=ELLIE_P, fg=WHITE, size=30)
    snowfall(p, t, n=30)

@V.scene(18)
def final(p, t, L):
    a18, _ = L(18)
    snow_street(p, t)
    tcr, td = at(18, "or Crumbs") - 0.3, at(18, "Day twenty") - 0.5
    xs, yf2, sc = (130, 320, 510, 700), 1150, 0.7
    P.sue(p, xs[1], yf2, sc, "grin", t)
    hat(p, "sue", xs[1], yf2, sc, t)
    P.dave(p, xs[0], yf2, sc, "grin", t)
    hat(p, "dave", xs[0], yf2, sc, t)
    P.ellie(p, xs[2], yf2, sc * .95, "neutral", t, hold="phone")
    hat(p, "ellie", xs[2], yf2, sc * .95, t)
    P.alfie(p, xs[3], yf2, sc * .95, "grin", t, wave=1)
    hat(p, "alfie", xs[3], yf2, sc * .95, t)
    hx, hy = wave_hand(xs[3], yf2, sc * .95, t, ALFIE_DIMS)
    fist(p, (hx, hy), ALFIE_DIMS, sc * .95)
    kanga_crumbs(p, 940, yf2, 0.5, t, hop=hop_y(t, 30 if t > tcr else 10, 6.0), snowy=1.0)
    snowfall(p, t, n=30)
    hdr = "COMMENT A, B OR C!" if t < tcr else ("OR CRUMBS CHOOSES" if t < td else "DAY 20 TOMORROW")
    choice_rows(p, t, [a18 - 0.1, a18, a18 + 0.15, a18 + 0.3], hdr, hdr_bg=WHITE if t < tcr else (RED if t < td else YEL),
                hdr_fg=INK if t >= td or t < tcr else WHITE, top=340)

if __name__ == "__main__":
    V.main()
