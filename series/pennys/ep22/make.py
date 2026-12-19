import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P

DAY = 22
FUND_BEFORE = 667.00
FUND = 727.00         # vote B (1-0-0): Bev's van, two jobs (+£60); Dad played Santa at the street party
VOTES = {"A": 0, "B": 1, "C": 0}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "Crumbs just ran off with Santa's presents.", "*Crumbs* just ran off with *Santa's presents.*"),
    ("dave", "Crumbs! Come back! That's Christmas!", "*Crumbs!* Come *back!* That's *Christmas!*"),
    ("sue", "Twelve kids, and no presents!", "*12 kids*, and *no presents!*"),
    ("narrator", "You pick what happens. Follow, so you never miss a vote.", "*You* pick what happens. *Follow*, so you never miss a *vote*."),
    ("narrator", "But first: you voted B. Bev's van, and Dad plays Santa!", "But first: you voted *B*. *Bev's van*, and Dad plays *Santa!*"),
    ("narrator", "Bev's van got Dad to two jobs. Sixty pounds!", "*Bev's van* got Dad to *two jobs*. *£60!*"),
    ("dave", "Lovely van. Smells of compost.", "*Lovely* van. Smells of *compost.*"),
    ("narrator", "That night, Santa Dad was a hit.", "That night, *Santa Dad* was a *hit.*"),
    ("sue", "Ninety-four likes! That's the whole street!", "*94 likes!* That's the *whole street!*"),
    ("ellie", "My whole class came. And they love him.", "My *whole class* came. And they *love* him."),
    ("dave", "Ho, ho... actually, I love this.", "*Ho, ho...* actually, I *love* this."),
    ("alfie", "And Crumbs is a kanga-deer!", "And Crumbs is a *kanga-deer!*"),
    ("narrator", "Then Crumbs saw the cat. He came back. The presents didn't.", "Then Crumbs saw the *cat*. He came *back*. The *presents* didn't."),
    ("narrator", "Fund: seven hundred and twenty-seven pounds. Happiness: eighty-five out of a hundred. House: sixty-five.", "Fund: *£727*. Happiness: *85/100*. House: *65/100*."),
    ("narrator", "A: new presents from the corner shop. Forty-eight pounds. B: the whole street searches with torches. Free, but the kids wait in the cold. Or C: Crumbs sniffs it out. Free and fast, if the cat stays away.", "*A*: *new presents* from the corner shop. *£48*. *B*: the whole street *searches* with *torches*. *Free*, but the kids wait in the *cold*. Or *C*: *Crumbs* sniffs it out. *Free* and *fast*, if the *cat* stays away."),
    ("dave", "Pick A! Santa never lets the kids down!", "Pick *A!* *Santa* never lets the kids *down!*"),
    ("ellie", "Pick B. My friends will help. Apparently, Dad's cool now.", "Pick *B*. My *friends* will help. Apparently, Dad's *cool* now."),
    ("alfie", "Pick C! Crumbs, find!", "Pick *C!* Crumbs, *find!*"),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day twenty-three, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 23*, tomorrow."),
]

V = Video(
    "pennys-ep22", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
)


OUT = P.OUT
ROO = (176, 112, 64)          # kangaroo costume brown
ROO_IN = (236, 176, 150)
SILVER = (196, 202, 212)
GOLD = (255, 200, 60)
SNOW = (246, 249, 253)
SNOW_S = (208, 222, 240)
SNOW_D = (184, 202, 226)
NSNOW = (214, 224, 244)       # snow at night
NSNOW_S = (178, 194, 226)
WOOD = (170, 112, 66)
CAT = (128, 132, 146)
SANTA_R = (204, 44, 56)
SACK_R = (166, 34, 46)
ANTLER = (150, 100, 56)
BEAM = (255, 244, 186)
BEV_JUMPER, BEV_TROUSERS, BEV_BOOTS = (92, 140, 74), (112, 86, 62), (52, 96, 62)
BEV_HAT, BEV_HAIR = (240, 130, 50), (196, 196, 204)
KIDS = [((230, 90, 90), (255, 220, 90)), ((90, 150, 230), (240, 240, 250)), ((250, 180, 60), (120, 90, 200)),
        ((120, 200, 140), (255, 120, 160)), ((200, 110, 220), (255, 230, 120))]

OPTIONS = [("A", "New presents", "-£48, KIDS HAPPY TONIGHT"),
           ("B", "Street search", "FREE, KIDS WAIT IN THE COLD"),
           ("C", "Crumbs, find!", "FREE + FAST, IF NO CAT")]
MINI = [("A", "NEW PRESENTS", "-£48"),
        ("B", "STREET SEARCH", "FREE, KIDS WAIT"),
        ("C", "CRUMBS, FIND!", "FREE, IF NO CAT")]

from studio import kit as K

def at(i, sub):
    """Approximate time the substring `sub` starts in spoken line i: by character position across the
    audible speech of the line (the clip's trailing silence is left out, as the captions do)."""
    a, b = V.L(i)
    sa, sb = K._speech_bounds(V.timing["lines"][i])
    txt = V.lines[i][1]
    k = txt.find(sub)
    assert k >= 0, (i, sub)
    return a + sa + (sb - sa) * max(0, k) / max(1, len(txt))

def shade(c, k=0.82):
    return tuple(int(v * k) for v in c)

def tint(c, k=0.3):
    return tuple(int(v + (255 - v) * k) for v in c)

def mix(c1, c2, k):
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

# ---------------- body landmarks (match studio/pennys.py) ----------------
ALFIE_DIMS = (150, 150, 110)
DAVE_DIMS = (250, 240, 150)
SUE_DIMS = (200, 220, 150)
ELLIE_DIMS = (170, 200, 160)
BEV_DIMS = (210, 220, 150)
KID_DIMS = (140, 130, 100)

def breathe(t):
    return 1 + 0.012 * math.sin(t * 2.4)

def wave_hand(x, yf, s, t, dims):
    tw, th, lh = dims[0] * s, dims[1] * s * breathe(t), dims[2] * s
    top = yf - lh - th
    aw = tw * .18
    r0 = (x + tw / 2 - aw * .7, top + aw * .9)
    ang = -1.05 + 0.3 * math.sin(t * 9)
    return r0[0] + math.cos(ang) * th * .75, r0[1] + math.sin(ang) * th * .75

def left_hand(x, yf, s, t, dims):
    tw, th, lh = dims[0] * s, dims[1] * s * breathe(t), dims[2] * s
    top = yf - lh - th
    aw = tw * .18
    return x - tw / 2 - aw * .55, top + th * .8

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
HAT_LIFT = {"dave": 0.0, "sue": 0.22, "ellie": 0.12, "alfie": 0.28}

def hat_at(p, hx, hy, hr, col, bob_c, w_k=1.1, snowy=0.0):
    w = hr * w_k
    p.d.chord([(hx - w - 5) * S, (hy - hr * 1.18 - 5) * S, (hx + w + 5) * S, (hy + hr * .2 + 5) * S], 180, 360, fill=OUT)
    p.d.chord([(hx - w) * S, (hy - hr * 1.18) * S, (hx + w) * S, (hy + hr * .2) * S], 180, 360, fill=col)
    for k in range(5):   # knit ribs
        xx = hx - w * .6 + k * w * .3
        p.line([(xx, hy - hr * .5), (xx, hy - hr * .78)], shade(col, .8), max(2, int(hr * .05)))
    p.rr([hx - w - 6, hy - hr * .5 - 4, hx + w + 6, hy - hr * .18 + 4], hr * .18, fill=OUT)
    p.rr([hx - w - 2, hy - hr * .5, hx + w + 2, hy - hr * .18], hr * .15, fill=bob_c)
    P.ocircle(p, hx, hy - hr * 1.2, hr * .26, bob_c, ow=4, shaded=False)
    if snowy > 0:
        p.ell([hx - w * .8, hy - hr * 1.22, hx + w * .7, hy - hr * .86], fill=SNOW)

def hat(p, who, x, yf, s, t, snowy=0.0):
    """A woolly bobble hat (it's snowing)."""
    hx, hy, hr = heads(who, x, yf, s, t)
    col, bob_c = HATS[who]
    hat_at(p, hx, hy - hr * HAT_LIFT[who], hr, col, bob_c, 1.1 if who != "sue" else 1.2, snowy)

def breath(p, x, y, t, phase=0.0, big=1.0, side=1, d0=60):
    for j in range(3):
        q = (t * 0.9 + phase + j / 3) % 1
        r = (9 + 22 * q) * big * (1 - 0.3 * q)
        c = mix((252, 253, 255), (222, 232, 242), q)
        bx, by = x + side * (d0 + 70 * q * big), y - 10 - 46 * q * big
        p.circle(bx, by, r + 3, fill=(150, 176, 206))
        p.circle(bx, by, r, fill=c)

def mouth(who, x, yf, s, t):
    hx, hy, hr = heads(who, x, yf, s, t)
    return hx, hy + hr * .44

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

# ---------------- reused from earlier episodes ----------------
def kanga_crumbs(p, x, yf, s, t, hop=0.0, ears_k=1.0, mood="happy", snowy=0.0, alarm=0.0):
    """Crumbs in Alfie's shrunk kangaroo costume: tall ears, a pouch and a hop."""
    y = yf - hop
    P.ground_shadow(p, x, yf, 140 * s * (1 - 0.3 * clamp(hop / 80)))
    hx, hy = x - 110 * s, y - 190 * s
    if ears_k > 0:
        k = eback(clamp(ears_k)) * (1 + 0.3 * alarm)
        for sx in (-1, 1):
            wig = math.sin(t * 7 + sx) * 6 * s * (1 - alarm)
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
    if snowy > 0:
        p.ell([x - 60 * s, y - 168 * s, x + 90 * s, y - 138 * s], fill=SNOW)
        p.ell([hx - 46 * s, hy - 76 * s, hx + 40 * s, hy - 46 * s], fill=SNOW)
    return hx, hy

def antlers(p, hx, hy, s, k):
    """A pair of felt reindeer antlers on a headband, beside the kangaroo ears."""
    if k <= 0: return
    k = eback(clamp(k))
    w = max(4, 13 * s)
    for sx in (-1, 1):
        b = (hx + sx * 54 * s, hy - 40 * s)
        tip = (hx + sx * (60 + 70 * k) * s, hy - (40 + 150 * k) * s)
        P.oline(p, b, tip, ANTLER, w, ow=4)
        m1 = (lerp(b[0], tip[0], .4), lerp(b[1], tip[1], .4))
        P.oline(p, m1, (m1[0] + sx * 56 * k * s, m1[1] - 30 * k * s), ANTLER, w * .85, ow=4)
        m2 = (lerp(b[0], tip[0], .72), lerp(b[1], tip[1], .72))
        P.oline(p, m2, (m2[0] - sx * 34 * k * s, m2[1] - 44 * k * s), ANTLER, w * .8, ow=4)

def kanga_deer(p, x, yf, s, t, hop=0.0, antler_k=1.0, mood="happy", snowy=0.0, alarm=0.0):
    """Crumbs the kanga-deer: kangaroo costume plus reindeer antlers (Santa's helper for the night)."""
    y = yf - hop
    antlers(p, x - 110 * s, y - 190 * s, s, antler_k)
    return kanga_crumbs(p, x, yf, s, t, hop, 1.0, mood, snowy, alarm)

FLAKES = [(random.Random(k).uniform(20, 1060), random.Random(k + 99).uniform(0, 1), random.Random(k + 7).uniform(0.6, 1.3)) for k in range(44)]

def snowfall(p, t, y0=300, y1=1160, n=44, x0=0, x1=1080):
    for i, (x, ph, sp) in enumerate(FLAKES[:n]):
        y = y0 + ((ph + t * 0.075 * sp) % 1) * (y1 - y0)
        xx = x0 + (x / 1080) * (x1 - x0) + 16 * math.sin(t * 1.3 + i)
        if x0 - 10 < xx < x1 + 10:
            p.circle(xx, y, 3 + 3 * sp, fill=(250, 252, 255))

def sky(p, top, bot, y0=300, y1=900, x0=0, x1=1080):
    n = 10
    for i in range(n):
        c = mix(top, bot, i / (n - 1))
        p.rect([x0, y0 + (y1 - y0) * i / n, x1, y0 + (y1 - y0) * (i + 1) / n + 1], fill=c)

STREET = [(165, "22", (150, 170, 196)), (405, "27", (210, 180, 120)), (645, "33", (200, 140, 160)), (885, "40", (170, 190, 140))]
NIGHT_TOP, NIGHT_BOT = (20, 26, 60), (58, 70, 118)
BULBS = [RED, YEL, GREEN, (90, 150, 220), (255, 120, 160)]

def street(p, t, night=True, ground=900):
    """The Pennys' snowy street. At night: dark sky, lit windows and the street party's string lights."""
    if night:
        sky(p, NIGHT_TOP, NIGHT_BOT, 300, ground)
        for j, (sx_, sy_) in enumerate([(110, 350), (290, 420), (470, 345), (600, 440), (760, 365), (960, 430), (1010, 335)]):
            sparkle(p, sx_, sy_, 5 + 3 * math.sin(t * 3 + j * 1.9), fill=(255, 246, 200))
        p.circle(880, 400, 38, fill=(250, 240, 200))
        p.circle(898, 390, 35, fill=mix(NIGHT_TOP, NIGHT_BOT, 1 / 9))
    else:
        sky(p, (176, 192, 214), (222, 230, 242), 300, ground)
    snow_c = NSNOW if night else SNOW
    for i, (cx, num, col) in enumerate(STREET):
        col = shade(col, .62) if night else col
        w = 216
        x0, x1 = cx - w / 2, cx + w / 2
        p.poly([(x0 - 14, 606), (cx, 486), (x1 + 14, 606)], OUT)
        p.poly([(x0 - 6, 600), (cx, 496), (x1 + 6, 600)], shade((150, 92, 82), .62) if night else (150, 92, 82))
        p.poly([(x0 - 16, 604), (cx, 480), (x1 + 16, 604), (x1 - 6, 590), (cx, 506), (x0 + 6, 590)], OUT)
        p.poly([(x0 - 10, 598), (cx, 486), (x1 + 10, 598), (x1 - 8, 586), (cx, 512), (x0 + 8, 586)], snow_c)
        for k in range(4):
            ix = x0 + 20 + k * 58
            p.poly([(ix - 6, 604), (ix + 6, 604), (ix, 604 + 18 + (k % 2) * 10)], (200, 220, 246) if night else (220, 236, 250))
        p.rect([x0, 604, x1, ground], fill=col)
        p.rect([x1 - 8, 604, x1, ground], fill=shade(col, .85))
        for wx in (x0 + 24, x1 - 84):
            p.rr([wx - 4, 626, wx + 64, 704], 6, fill=OUT)
            p.rect([wx, 630, wx + 60, 700], fill=(255, 214, 120) if night else (255, 226, 150))
            p.rect([wx + 28, 630, wx + 32, 700], fill=OUT)
            p.rr([wx - 6, 700, wx + 66, 712], 4, fill=snow_c)
        p.rr([x0 + 18, 786, cx - 46, 852], 6, fill=OUT)
        p.rect([x0 + 22, 790, cx - 50, 848], fill=(255, 214, 120) if night else (255, 226, 150))
        p.rr([cx - 36, 772, cx + 36, ground], 8, fill=OUT)
        p.rr([cx - 32, 776, cx + 32, ground], 6, fill=shade(col, .6))
        p.circle(cx + 20, 842, 5, fill=YEL)
        p.rr([cx - 28, 728, cx + 28, 762], 8, fill=(236, 230, 216))
        p.text((cx, 746), num, f2("anton", 28), INK)
    if night:   # the street party's string lights, eave to eave
        anchors = [45, 285, 525, 765, 1005]
        for a0, a1 in zip(anchors, anchors[1:]):
            pts = [(lerp(a0, a1, u / 12), 612 + 34 * math.sin(math.pi * u / 12)) for u in range(13)]
            p.line(pts, (30, 30, 36), 3)
            for j in range(1, 12, 2):
                bx, by = pts[j]
                on = (math.sin(t * 4 + j * 1.7 + a0) > -0.4)
                col = BULBS[(j + a0 // 240) % len(BULBS)]
                p.circle(bx, by + 8, 9, fill=OUT)
                p.circle(bx, by + 8, 7, fill=col if on else shade(col, .45))
    p.rect([0, ground - 14, 1080, 1170], fill=snow_c)
    with p.flat():
        for i, (x, w) in enumerate([(120, 260), (430, 300), (760, 280), (1000, 240)]):
            p.ell([x - w / 2, ground - 40, x + w / 2, ground + 10], fill=snow_c)
        for i in range(6):
            x = (i * 211 + 60) % 1080
            p.ell([x - 120, 1030 + (i % 3) * 40, x + 120, 1060 + (i % 3) * 40], fill=NSNOW_S if night else SNOW_S)

def sledge(p, x, yf, s, t):
    """A wooden sledge, side view, with the curled front on the left."""
    p.line([(x - 150 * s, yf - 20 * s), (x + 130 * s, yf - 20 * s)], OUT, max(4, int(16 * s)))
    p.line([(x - 150 * s, yf - 20 * s), (x + 130 * s, yf - 20 * s)], SILVER, max(2, int(8 * s)))
    p.arc([x - 190 * s, yf - 80 * s, x - 110 * s, yf - 10 * s], 90, 270, OUT, max(4, int(16 * s)))
    p.arc([x - 190 * s, yf - 80 * s, x - 110 * s, yf - 10 * s], 90, 270, SILVER, max(2, int(8 * s)))
    for xx in (x - 100 * s, x + 80 * s):
        p.rect([xx - 8 * s, yf - 60 * s, xx + 8 * s, yf - 20 * s], fill=OUT)
    P.orr(p, [x - 140 * s, yf - 84 * s, x + 140 * s, yf - 56 * s], 10 * s, WOOD, ow=4)

def sledge_front(x, yf, s):
    return x - 150 * s, yf - 50 * s

def present(p, cx, cy, w, h, col, rib=YEL):
    p.rr([cx - w / 2 - 4, cy - h / 2 - 4, cx + w / 2 + 4, cy + h / 2 + 4], 7, fill=OUT)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 5, fill=col)
    p.rect([cx - w * .09, cy - h / 2, cx + w * .09, cy + h / 2], fill=rib)
    p.rect([cx - w / 2, cy - h * .09, cx + w / 2, cy + h * .09], fill=rib)
    for sx in (-1, 1):
        p.ell([cx + min(0, sx) * w * .32, cy - h / 2 - h * .3, cx + max(0, sx) * w * .32, cy - h / 2 + 2], fill=rib, outline=OUT, width=2)

def sack(p, cx, yb, s, t):
    """Santa's sack: red, tied with gold rope, presents poking out of the top."""
    present(p, cx - 28 * s, yb - 146 * s, 56 * s, 46 * s, (90, 150, 220))
    present(p, cx + 24 * s, yb - 156 * s, 46 * s, 62 * s, (120, 200, 140), rib=(255, 120, 160))
    P.orr(p, [cx - 74 * s, yb - 132 * s, cx + 74 * s, yb], 56 * s, SACK_R, ow=5, shade_side="r")
    p.rr([cx - 40 * s, yb - 140 * s, cx + 40 * s, yb - 114 * s], 10 * s, fill=OUT)
    p.rr([cx - 36 * s, yb - 136 * s, cx + 36 * s, yb - 118 * s], 8 * s, fill=GOLD)
    star_pts = [(cx + 30 * s * math.cos(-math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else .45),
                 yb - 62 * s + 30 * s * math.sin(-math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else .45)) for k in range(10)]
    p.poly(star_pts, GOLD)

def santa_hat(p, x, y, s=1.0):
    pts = [(x - 56 * s, y + 24 * s), (x + 6 * s, y - 66 * s), (x + 66 * s, y - 40 * s), (x + 56 * s, y + 24 * s)]
    p.poly([(px + (6 if px > x else -6), py + (-6 if py < y else 4)) for px, py in pts], OUT)
    p.poly(pts, (214, 50, 60))
    p.rr([x - 72 * s, y + 12 * s, x + 72 * s, y + 46 * s], 16 * s, fill=OUT)
    p.rr([x - 68 * s, y + 16 * s, x + 68 * s, y + 42 * s], 13 * s, fill=WHITE)
    p.circle(x + 66 * s, y - 40 * s, 22 * s, fill=OUT)
    p.circle(x + 66 * s, y - 40 * s, 18 * s, fill=WHITE)

def santa_dave(p, x, yf, s, mood, t, talk=0.0, wave=0.0):
    """Dave as the street party's Santa: red suit, black belt, cotton-wool beard (his own moustache still shows)."""
    top = P._body(p, x, yf, s, SANTA_R, SANTA_R, 250 * s, 240 * s, 150 * s, wave=wave, t=t, shoe=(34, 30, 34))
    bot = yf - 150 * s + 14 * s
    p.rr([x - 125 * s, bot - 34 * s, x + 125 * s, bot + 2 * s], 16 * s, fill=WHITE)      # fur hem
    p.rect([x - 15 * s, top + 8 * s, x + 15 * s, bot - 34 * s], fill=WHITE)              # fur down the front
    by = top + 150 * s
    p.rect([x - 124 * s, by - 15 * s, x + 124 * s, by + 15 * s], fill=(34, 30, 34))
    p.rr([x - 24 * s, by - 20 * s, x + 24 * s, by + 20 * s], 5 * s, fill=GOLD)
    p.rr([x - 13 * s, by - 10 * s, x + 13 * s, by + 10 * s], 3 * s, fill=(34, 30, 34))
    hr = 92 * s
    hy = top - hr * .82 + math.sin(t * 2.0) * 4 * s
    p.ell([x - hr * 1.04 - 5, hy + hr * .05 - 5, x + hr * 1.04 + 5, hy + hr * 1.8 + 5], fill=OUT)
    p.ell([x - hr * 1.04, hy + hr * .05, x + hr * 1.04, hy + hr * 1.8], fill=WHITE)
    for k in range(5):
        p.circle(x - hr * .68 + k * hr * .34, hy + hr * 1.6, hr * .2, fill=(234, 234, 240))
    P._head(p, x, hy, hr, mood, t, 0.3, ears=False, iris=(80, 110, 150), talk=talk)
    p.rr([x - hr * .4 - 3, hy + hr * .22 - 3, x + hr * .4 + 3, hy + hr * .38 + 3], hr * .1, fill=OUT)
    p.rr([x - hr * .4, hy + hr * .22, x + hr * .4, hy + hr * .38], hr * .08, fill=(110, 75, 50))   # his real moustache
    santa_hat(p, x, hy - hr * .9, hr / 70)
    return x, hy, hr

def kid(p, x, yf, s, t, coat, hat_c, mood="grin", wave=0.0, seed=0.0):
    """A neighbour's kid in a puffy coat and bobble hat."""
    top = P._body(p, x, yf, s, coat, (60, 70, 100), 140 * s, 130 * s, 100 * s, wave=wave, t=t, shoe=(70, 60, 60))
    p.rr([x - 56 * s, top + 4 * s, x + 56 * s, top + 24 * s], 10 * s, fill=hat_c)   # scarf
    hr = 62 * s
    hy = top - hr * .82 + math.sin(t * 2.2 + seed) * 3 * s
    P._head(p, x, hy, hr, mood, t, seed)
    hat_at(p, x, hy - hr * .15, hr, hat_c, WHITE, 1.1)
    return hy, hr

def teen(p, x, yf, s, t, hoodie, hair, seed=0.0, mood="grin", hat_c=None):
    """One of Ellie's classmates, phone out, filming Santa Dad."""
    tw, th, lh = 160 * s, 190 * s, 150 * s
    top = yf - lh - th
    hr = 68 * s
    hy = top - hr * .82 + math.sin(t * 2.0 + seed) * 3 * s
    p.rr([x - hr * 1.05 - 5, hy - hr * .6 - 5, x + hr * 1.05 + 5, hy + hr * 1.0 + 5], hr * .6, fill=OUT)
    p.rr([x - hr * 1.05, hy - hr * .6, x + hr * 1.05, hy + hr * 1.0], hr * .55, fill=hair)
    P._body(p, x, yf, s, hoodie, (50, 58, 80), tw, th, lh, t=t, hold="phone", shoe=(235, 235, 240))
    P._head(p, x, hy, hr, mood, t, seed, iris=(90, 70, 50))
    if hat_c:
        hat_at(p, x, hy - hr * .1, hr, hat_c, WHITE, 1.1)
    else:
        p.d.chord([(x - hr * 1.02) * S, (hy - hr * 1.06) * S, (x + hr * 1.02) * S, (hy + hr * .2) * S], 180, 360, fill=hair)

def cat(p, x, y, s, t, run=0.0):
    """A grey cat (sitting on a window sill, or running off to the left)."""
    if run <= 0:
        tail = math.sin(t * 3) * 0.4
        P.oline(p, (x + 40 * s, y - 10 * s), (x + 40 * s + 60 * s * math.cos(-1.2 + tail), y - 10 * s + 60 * s * math.sin(-1.2 + tail)), CAT, 12 * s, ow=4)
        p.ell([x - 46 * s - 4, y - 90 * s - 4, x + 50 * s + 4, y + 4], fill=OUT)
        p.ell([x - 46 * s, y - 90 * s, x + 50 * s, y], fill=CAT)
        hx, hy = x - 6 * s, y - 108 * s
    else:
        bob = abs(math.sin(t * 18)) * 10 * s
        y -= bob
        P.oline(p, (x + 50 * s, y - 40 * s), (x + 120 * s, y - 70 * s), CAT, 12 * s, ow=4)
        for k, lx in enumerate((-30, -10, 30, 50)):
            sw = 18 * s * math.sin(t * 22 + k * 1.6)
            P.oline(p, (x + lx * s, y - 30 * s), (x + lx * s + sw, y), CAT, 10 * s, ow=3)
        p.ell([x - 50 * s - 4, y - 66 * s - 4, x + 64 * s + 4, y - 20 * s + 4], fill=OUT)
        p.ell([x - 50 * s, y - 66 * s, x + 64 * s, y - 20 * s], fill=CAT)
        hx, hy = x - 60 * s, y - 70 * s
    for sx in (-1, 1):
        p.poly([(hx + sx * 30 * s, hy - 54 * s), (hx + sx * 8 * s, hy - 30 * s), (hx + sx * 36 * s, hy - 22 * s)], OUT)
        p.poly([(hx + sx * 28 * s, hy - 46 * s), (hx + sx * 12 * s, hy - 30 * s), (hx + sx * 32 * s, hy - 25 * s)], CAT)
    P.ocircle(p, hx, hy, 34 * s, CAT, ow=4, shaded=False)
    for sx in (-1, 1):
        p.ell([hx + sx * 13 * s - 6 * s, hy - 8 * s, hx + sx * 13 * s + 6 * s, hy + 6 * s], fill=(160, 220, 120))
        p.ell([hx + sx * 13 * s - 2 * s, hy - 6 * s, hx + sx * 13 * s + 2 * s, hy + 4 * s], fill=INK)
    p.poly([(hx - 5 * s, hy + 10 * s), (hx + 5 * s, hy + 10 * s), (hx, hy + 16 * s)], (240, 140, 160))
    for sx in (-1, 1):
        for k in (-1, 1):
            p.line([(hx + sx * 12 * s, hy + 16 * s), (hx + sx * 44 * s, hy + 12 * s + k * 7 * s)], (230, 230, 236), max(2, int(3 * s)))

def speed_lines(p, t, y0, y1, n=7, k=1.0):
    if k <= 0: return
    for i in range(n):
        y = y0 + (y1 - y0) * i / max(1, n - 1)
        x = (1200 - ((t * 2600 + i * 377) % 1500))
        p.line([(x, y), (x + 220 * k, y)], WHITE, 6)

def snow_kick(p, t, x, y, k=1.0):
    """Snow thrown up behind a running kanga-deer."""
    if k <= 0: return
    for j in range(7):
        q = (t * 3.0 + j / 7) % 1
        p.circle(x + 40 + 200 * q, y - 110 * math.sin(math.pi * q), (9 + 5 * (j % 3)) * k * (1 - 0.4 * q), fill=NSNOW if j % 2 else SNOW)

def bev(p, x, yf, s=1.0, mood="happy", t=0.0, wave=0.0):
    """Bev the gardener: green jumper, wellies, grey hair and an orange bobble hat."""
    bob = math.sin(t * 2.0 + 0.5) * 4 * s
    top = P._body(p, x, yf, s, BEV_JUMPER, BEV_TROUSERS, 210 * s, 220 * s, 150 * s, wave=wave, t=t, shoe=BEV_BOOTS)
    p.line([(x, top + 10 * s), (x, yf - 150 * s)], P.shade(BEV_JUMPER, .75), 5 * s)
    for sx in (-1, 1):
        p.rr([x + sx * 55 * s - 26 * s, top + 120 * s, x + sx * 55 * s + 26 * s, top + 160 * s], 8 * s, fill=P.shade(BEV_JUMPER, .85))
    hr = 80 * s
    hy = top - hr * .82 + bob
    for sx in (-1, 1):
        P.ocircle(p, x + sx * hr * .92, hy + hr * .1, hr * .3, BEV_HAIR, ow=4, shaded=False)
    P._head(p, x, hy, hr, mood, t, 1.9, ears=False, iris=(90, 70, 50))
    p.d.chord([(x - hr * 1.06) * S, (hy - hr * 1.12) * S, (x + hr * 1.06) * S, (hy + hr * .3) * S], 180, 360, fill=OUT)
    p.d.chord([(x - hr) * S, (hy - hr * 1.06) * S, (x + hr) * S, (hy + hr * .24) * S], 180, 360, fill=BEV_HAT)
    P.orr(p, [x - hr * 1.04, hy - hr * .5, x + hr * 1.04, hy - hr * .26], hr * .1, P.shade(BEV_HAT, .85), ow=4)
    for k in range(4):
        p.line([(x - hr * .6 + k * hr * .4, hy - hr * .95), (x - hr * .6 + k * hr * .4, hy - hr * .55)], P.shade(BEV_HAT, .88), max(3, hr * .06))
    P.ocircle(p, x, hy - hr * 1.12, hr * .24, WHITE, ow=4)
    return hy, hr

def keys_icon(p, x, y, s=1.0, ang=0.0):
    P.ocircle(p, x, y, 16 * s, (40, 40, 48), ow=3, shaded=False)
    p.circle(x, y, 6 * s, fill=RED)
    c, si = math.cos(ang), math.sin(ang)
    P.oline(p, (x + 14 * s * c, y + 14 * s * si), (x + 58 * s * c, y + 58 * s * si), SILVER, 9 * s, ow=3)

def van2(p, x, yf, s, t, driver=True, talk=0.0, mood="happy", shake=0.0):
    """Bev's little green garden van, facing left, with Dave at the wheel."""
    col = (92, 140, 74)
    bx = x + shake * 5 * math.sin(t * 40)
    by = yf + shake * 4 * abs(math.sin(t * 23))
    P.orr(p, [bx - 150 * s, by - 210 * s, bx + 170 * s, by - 50 * s], 22 * s, col, ow=5, shade_side="r")
    p.ell([bx - 140 * s, by - 228 * s, bx + 166 * s, by - 200 * s], fill=SNOW)   # snow on the roof
    p.poly([(bx - 140 * s, by - 130 * s), (bx - 110 * s, by - 196 * s), (bx - 46 * s, by - 196 * s), (bx - 46 * s, by - 130 * s)], (170, 214, 240))
    if driver:
        hx, hy, hr = bx - 84 * s, by - 156 * s, 26 * s
        P._head(p, hx, hy, hr, mood, t, 0.3, ears=False, iris=(80, 110, 150), talk=talk)
        p.rr([hx - hr * .4 - 3, hy + hr * .22 - 3, hx + hr * .4 + 3, hy + hr * .38 + 3], hr * .1, fill=OUT)
        p.rr([hx - hr * .4, hy + hr * .22, hx + hr * .4, hy + hr * .38], hr * .08, fill=(110, 75, 50))
        hat_at(p, hx, hy, hr, *HATS["dave"], 1.1)
    p.rr([bx - 20 * s, by - 176 * s, bx + 150 * s, by - 112 * s], 10 * s, fill=(240, 130, 50))
    p.text((bx + 65 * s, by - 144 * s), "BEV", f2("anton", max(10, int(40 * s))), WHITE)
    p.circle(bx - 146 * s, by - 86 * s, 11 * s, fill=(255, 236, 150))   # headlight
    for wx in (x - 90 * s, x + 110 * s):
        P.ocircle(p, wx, yf - 44 * s, 38 * s, (40, 42, 50), ow=4, shaded=False)
        p.circle(wx, yf - 44 * s, 16 * s, fill=SILVER)
        if shake > 0:
            a = t * 14
            p.line([(wx + math.cos(a) * 14 * s, yf - 44 * s + math.sin(a) * 14 * s), (wx - math.cos(a) * 14 * s, yf - 44 * s - math.sin(a) * 14 * s)], (120, 124, 132), max(2, 4 * s))
    return bx, by

def stink(p, t, x, y, k=1.0):
    """Wavy compost whiffs and a couple of flies."""
    if k <= 0: return
    for j in range(3):
        q = (t * 0.9 + j / 3) % 1
        xx = x + j * 28
        pts = [(xx + 9 * math.sin(q * 8 + i * 1.3), y - i * 18 - 70 * q) for i in range(5)]
        p.line(pts, mix((130, 170, 70), (200, 220, 160), q), 6)
    for j in range(2):
        a = t * (7 + j * 2) + j * 2
        p.circle(x + 30 + 34 * math.cos(a), y - 90 + 18 * math.sin(a * 1.3), 5, fill=INK)

def heart(p, x, y, r, col=(255, 90, 120)):
    p.circle(x - r * .5, y - r * .2, r * .58, fill=col)
    p.circle(x + r * .5, y - r * .2, r * .58, fill=col)
    p.poly([(x - r * 1.05, y), (x + r * 1.05, y), (x, y + r * 1.1)], col)

def paw(p, x, y, s=1.0, col=(110, 76, 50)):
    p.ell([x - 22 * s, y - 8 * s, x + 22 * s, y + 24 * s], fill=col)
    for k, (dx, dy) in enumerate([(-24, -22), (-8, -34), (8, -34), (24, -22)]):
        p.ell([x + dx * s - 8 * s, y + dy * s - 10 * s, x + dx * s + 8 * s, y + dy * s + 10 * s], fill=col)

def torch_icon(p, x, y, s=1.0, beam=1.0):
    if beam > 0:
        p.poly([(x - 20 * s, y - 20 * s), (x + 20 * s, y - 20 * s), (x + 64 * s, y - 86 * s), (x - 64 * s, y - 86 * s)], BEAM)
    p.poly([(x - 26 * s, y - 24 * s), (x + 26 * s, y - 24 * s), (x + 16 * s, y + 4 * s), (x - 16 * s, y + 4 * s)], OUT)
    p.poly([(x - 21 * s, y - 20 * s), (x + 21 * s, y - 20 * s), (x + 13 * s, y), (x - 13 * s, y)], (90, 96, 110))
    P.orr(p, [x - 13 * s, y, x + 13 * s, y + 64 * s], 6 * s, (60, 66, 80), ow=4)
    p.rr([x - 5 * s, y + 16 * s, x + 5 * s, y + 30 * s], 3 * s, fill=YEL)

def choice_rows(p, t, times, header, hdr_bg=(20, 30, 50), hdr_fg=YEL, top=330, dy=0.0, size=50):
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
        p.rr([540 - 450 * q, y, 540 + 450 * q, y + 82], 28, fill=P.OPT_COLS[L_], shadow=True)
        if q > 0.9:
            p.circle(140, y + 41, 31, fill=WHITE)
            p.text((140, y + 43), L_, f2("anton", 46), INK)
            p.text((190, y + 41), title, f2("anton", 40), INK, anchor="lm")
            p.text((968, y + 41), eff, f2("dm", 28), (40, 40, 50), anchor="rm")

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    pill(p, 850, 192, "SACK: LOST · £273 TO GO", 1.0, bg=RED, fg=WHITE, size=24)

# ---------------- timings ----------------
def T():
    return dict(
        ran=at(0, "ran off"), presents0=at(0, "presents"),
        come=at(1, "Come back"), xmas=at(1, "Christmas"),
        twelve=at(2, "Twelve"), nopres=at(2, "no presents"),
        pick=at(3, "You pick"), follow=at(3, "Follow") - 0.15,
        voted=at(4, "you voted B"), bevvan=at(4, "Bev's van"), santa4=at(4, "Santa"),
        van5=at(5, "van"), jobs=at(5, "two jobs"), sixty=at(5, "Sixty"),
        lovely=at(6, "Lovely"), compost=at(6, "compost"),
        night=at(7, "That night"), hit=at(7, "hit"),
        likes=at(8, "likes"), whole=at(8, "whole street"),
        cls=at(9, "whole class"), lovehim=at(9, "love him"),
        hoho=at(10, "Ho, ho"), actually=at(10, "actually"), lovethis=at(10, "love this"),
        kanga=at(11, "kanga-deer"),
        cat12=at(12, "cat"), back12=at(12, "He came back"), pres12=at(12, "The presents"),
        picka=at(15, "Pick A"), down=at(15, "down"),
        pickb=at(16, "Pick B"), friends=at(16, "friends"), cool=at(16, "cool"),
        pickc=at(17, "Pick C"), find=at(17, "find"),
    )

@V.sounds
def sounds(L):
    tm = T()
    out = [(0.05, "whoosh"), (0.35, "boing"), (tm["ran"], "whoosh"), (tm["come"], "thud"), (tm["xmas"], "boing")]
    out += [(tm["twelve"], "pop"), (tm["nopres"], "thud")]
    out += [(tm["pick"], "pop"), (L(3)[0] + 0.15, "pop"), (L(3)[0] + 0.3, "pop"), (L(3)[0] + 0.45, "pop"), (tm["follow"], "ding")]
    out += [(L(4)[0] + 0.3, "pop"), (tm["voted"] + 0.6, "ding"), (tm["bevvan"], "pop")]
    out += [(tm["van5"], "whoosh"), (tm["jobs"], "pop"), (tm["jobs"] + 0.5, "pop"), (tm["sixty"], "cash"), (tm["compost"], "boing")]
    out += [(tm["hit"], "ding"), (tm["likes"], "pop"), (tm["whole"], "pop")]
    out += [(tm["cls"], "pop"), (tm["lovehim"], "thud"), (tm["hoho"], "pop"), (tm["lovethis"], "ding"), (tm["kanga"], "boing")]
    out += [(tm["cat12"], "pop"), (tm["cat12"] + 0.45, "whoosh"), (tm["back12"], "pop"), (tm["pres12"], "thud")]
    out += [(at(13, "Fund"), "ding"), (at(13, "Happiness") + 0.6, "pop"), (at(13, "House"), "pop")]
    out += [(L(14)[0] + 0.05, "pop"), (at(14, "B:"), "pop"), (at(14, "Or C"), "pop"), (at(14, "if the cat"), "boing")]
    out += [(L(15)[0] + 0.05, "ding"), (tm["down"], "pop"), (L(16)[0] + 0.05, "ding"), (tm["cool"], "pop"),
            (L(17)[0] + 0.05, "ding"), (tm["find"] + 0.2, "boing")]
    out += [(L(18)[0] + 0.1, "pop"), (at(18, "or Crumbs"), "boing"), (at(18, "Day twenty"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0, 3)
def hook(p, t, L):
    """Cold open on the problem, already moving: Crumbs bolts with Santa's sack."""
    tm = T()
    a1, e1 = L(1); a2, e2 = L(2); a3, e3 = L(3)
    street(p, t)
    yf = 1150
    # the kids waiting for Santa, on the pavement at the back
    gone = t > 1.0
    for i, kx in enumerate((110, 215, 320, 425)):
        coat, hc = KIDS[i]
        kid(p, kx, 1010, .46, t, coat, hc, mood="shock" if gone else "grin", seed=i * 0.7)
        if t > 2.0:
            q = prog(t, 2.0 + i * 0.12, 2.3 + i * 0.12)
            p.text((kx + 4, 830 - 8 * math.sin(t * 4 + i)), "?", f2("anton", int(46 * eback(q)) + 1), WHITE)
    # Sue
    sx, ss = 585, .72
    P.sue(p, sx, yf, ss, "shock" if t < a2 else "worried", t, hold="phone", wave=1 if a2 < t < e2 else 0, talk=V.talk(t, "sue"))
    hat(p, "sue", sx, yf, ss, t)
    mx, my = mouth("sue", sx, yf, ss, t)
    breath(p, mx, my, t, 0.3, 0.7, side=1, d0=40)
    # Santa Dad lunges after him
    run = eo(prog(t, a1 - 0.2, a1 + 0.6))
    dx = lerp(890, 800, run)
    santa_dave(p, dx, yf, .72, "shock" if t < a1 else ("angry" if t < e1 else "worried"), t, talk=V.talk(t, "dave"), wave=1)
    # the cat, then Crumbs with the sledge and the sack, racing off to the left
    cx = 640 - 470 * t
    cat_x = cx - 330 - 120 * t
    if cat_x > -200:
        cat(p, cat_x, yf - 4, .6, t, run=1)
    if cx > -560:
        cs = .56
        hop = hop_y(t, 50, 9.0)
        lx = cx + 300
        sledge(p, lx, yf, .5, t)
        sack(p, lx, yf - 42 - abs(math.sin(t * 13)) * 14, .62, t)
        f = sledge_front(lx, yf, .5)
        p.line([(cx + 100 * cs, yf - hop - 100 * cs), f], (60, 40, 30), 6)
        snow_kick(p, t, lx + 60, yf - 10, 1.2)
        kanga_deer(p, cx, yf, cs, t, hop=hop, antler_k=1.0, mood="grin")
        speed_lines(p, t, 980, 1130, 4, 1.0)
    # labels
    if t < a2 - 0.1:
        pill(p, 540, 342, "CRUMBS TOOK SANTA'S SACK!", 0.7 + 0.3 * prog(t, 0.0, 0.3), bg=RED, fg=WHITE, size=44)
    elif t < a3 - 0.15:
        pill(p, 540, 340, "12 KIDS · 0 PRESENTS", prog(t, tm["twelve"] - 0.1, tm["twelve"] + 0.2), bg=YEL, fg=INK, size=48)
    fol = t >= tm["follow"]
    if t > a3 - 0.15:
        choice_rows(p, t, [a3 - 0.15, a3, a3 + 0.15, a3 + 0.3], "FOLLOW SO YOU NEVER MISS A VOTE" if fol else "YOU PICK WHAT HAPPENS",
                    hdr_bg=YEL if fol else (20, 30, 50), hdr_fg=INK if fol else YEL, size=44 if fol else 50)
    snowfall(p, t, n=20)

@V.scene(4)
def result(p, t, L):
    tm = T()
    a4, e4 = L(4)
    p.text((540, 362), "YOU VOTED...", f2("anton", 80), YEL)
    P.result_bars(p, t, a4 + 0.2, VOTES, top=440)
    labels = ["NEW BATTERY", "BEV'S VAN", "CRUMBS + SLEDGE"]
    for i, lab in enumerate(labels):
        if t > a4 + 0.4 + i * 0.2:
            p.text((560, 440 + i * 150 + 55), lab, f2("dm", 34), INK if i == 1 else WHITE)
    pill(p, 540, 930, "1 VOTE, AND IT WAS B: BEV'S VAN", prog(t, tm["voted"] + 0.6, tm["voted"] + 0.9), bg=P.OPT_COLS["B"], size=36)
    k = eback(prog(t, tm["santa4"] - 0.1, tm["santa4"] + 0.25))
    if k > 0:
        santa_hat(p, 540, 1020, 0.75 * k + 0.01)
    if t > tm["voted"] + 1.1:
        pill(p, 540, 1100, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, tm["voted"] + 1.1, tm["voted"] + 1.4), bg=WHITE, size=28)
    for j, (sx_, sy_) in enumerate([(160, 370), (920, 370)]):
        sparkle(p, sx_, sy_, 14 + 6 * math.sin(t * 5 + j * 1.7), fill=YEL)

@V.scene(5, 6)
def vanscene(p, t, L):
    """The afternoon: Bev lends the van, two jobs, sixty pounds (and a whiff of compost)."""
    tm = T()
    a5, e5 = L(5); a6, e6 = L(6)
    street(p, t, night=False)
    yf = 1150
    drive = tm["van5"] + 0.5 < t < a6 - 0.15
    if drive:
        speed_lines(p, t, 760, 1060, 5, 1.0)
    bx, bs = 150, .74
    bev(p, bx, yf, bs, "grin", t, wave=1 if t < tm["van5"] + 0.4 else 0)
    vx, vy, vs = 610, 1110, 1.9
    van2(p, vx, vy, vs, t, driver=True, talk=V.talk(t, "dave"), mood="grin", shake=1.0 if drive else 0.0)
    # the keys fly from Bev to Dave
    q = prog(t, tm["van5"] - 0.15, tm["van5"] + 0.45)
    hx, hy = wave_hand(bx, yf, bs, t, BEV_DIMS)
    if q <= 0:
        keys_icon(p, hx + 6, hy - 22, 1.1, -0.9)
    elif q < 1:
        kx = lerp(hx, vx - 84 * vs, eio(q))
        ky = lerp(hy - 22, vy - 156 * vs, eio(q)) - 160 * math.sin(math.pi * q)
        keys_icon(p, kx, ky, 1.1, -0.9 + 7 * q)
    if t < tm["van5"] + 0.2:
        pill(p, 330, 350, "BEV'S VAN", prog(t, a5 - 0.1, a5 + 0.2), bg=(92, 140, 74), fg=WHITE, size=44)
    if t < a6 - 0.15:
        j1 = tm["jobs"]
        for i in range(2):
            y = 360 + i * 96
            pill(p, 440, y, f"JOB {i + 1}: £30", prog(t, j1 + i * 0.5, j1 + i * 0.5 + 0.25), bg=WHITE, size=40)
            tick(p, 620, y, 30, prog(t, j1 + i * 0.5 + 0.1, j1 + i * 0.5 + 0.35))
        P.money_pop(p, t, tm["sixty"], "+£60", x=800, y=560, colour=GREEN)
    else:
        stink(p, t, vx + 150 * vs - 30, vy - 214 * vs, 1.0)
        pill(p, 560, 360, "SMELLS OF: COMPOST", prog(t, at(6, "Smells") - 0.1, at(6, "Smells") + 0.2), bg=(110, 160, 70), fg=WHITE, size=44)
        pill(p, 560, 456, "+£60 · 2 JOBS DONE", prog(t, a6 - 0.1, a6 + 0.2), bg=GREEN, fg=INK, size=34)

@V.scene(7, 8)
def party(p, t, L):
    """That night: Santa Dad at the street party, a queue of kids, Sue posts it."""
    tm = T()
    a7, e7 = L(7); a8, e8 = L(8)
    street(p, t)
    yf = 1150
    # Santa Dad hands out presents
    dx, ds = 205, .76
    santa_dave(p, dx, yf, ds, "grin", t, wave=1)
    hx, hy = wave_hand(dx, yf, ds, t, DAVE_DIMS)
    present(p, hx + 6, hy - 40, 62, 50, (90, 150, 220))
    fist(p, (hx, hy), DAVE_DIMS, ds)
    sledge(p, 395, yf, .4, t)
    sack(p, 395, yf - 34, .5, t)
    # the queue
    for i, kx in enumerate((545, 650, 755)):
        coat, hc = KIDS[i + 1]
        kid(p, kx, yf, .56, t, coat, hc, mood="grin", wave=1 if i == 0 else 0, seed=i * 0.9)
    # Sue, filming it for the street chat
    sx, ss = 925, .72
    P.sue(p, sx, yf, ss, "grin", t, hold="phone", wave=1 if a8 < t < e8 else 0, talk=V.talk(t, "sue"))
    hat(p, "sue", sx, yf, ss, t)
    if t > tm["likes"] - 0.2:
        lh = left_hand(sx, yf, ss, t, SUE_DIMS)
        for j in range(5):
            q = (t * 0.7 + j / 5) % 1
            heart(p, lh[0] - 10 + 26 * math.sin(q * 6 + j), lh[1] - 60 - 300 * q, 16 * (1 - 0.4 * q))
    pill(p, 540, 346, "SANTA DAD: A HIT!", prog(t, tm["hit"] - 0.25, tm["hit"] + 0.05), bg=YEL, size=46)
    for j in range(4):
        a = t * 1.4 + j * math.pi / 2
        sparkle(p, dx + 150 * math.cos(a), 760 + 90 * math.sin(a), 12 + 5 * math.sin(t * 6 + j), fill=YEL)
    pill(p, 720, 440, "94 LIKES", prog(t, tm["likes"] - 0.15, tm["likes"] + 0.15), bg=(255, 120, 160), fg=WHITE, size=48)
    pill(p, 700, 530, "THAT'S THE WHOLE STREET", prog(t, tm["whole"] - 0.1, tm["whole"] + 0.2), bg=WHITE, size=32)
    snowfall(p, t, n=16)

@V.scene(9, 11)
def fans(p, t, L):
    """Ellie's whole class came, and they love Santa Dad; Crumbs becomes a kanga-deer."""
    tm = T()
    a9, e9 = L(9); a10, e10 = L(10); a11, e11 = L(11)
    street(p, t)
    yf = 1150
    # Ellie, mortified
    ex, es = 140, .78
    P.ellie(p, ex, yf, es, "angry" if a9 < t < e9 + 0.4 else "neutral", t, hold="phone", talk=V.talk(t, "ellie"))
    hat(p, "ellie", ex, yf, es, t)
    # two of her classmates, filming
    teen(p, 285, yf, .6, t, (60, 160, 200), (92, 62, 44), seed=0.4, mood="grin")
    teen(p, 395, yf, .6, t, (230, 140, 60), (40, 34, 40), seed=1.3, mood="grin", hat_c=(220, 60, 70))
    # Santa Dad, loving it
    dx, ds = 625, .74
    santa_dave(p, dx, yf, ds, "grin", t, talk=V.talk(t, "dave"), wave=1 if t > a10 - 0.1 else 0)
    # Alfie and the kanga-deer
    ax, as_ = 812, .7 * .95
    P.alfie(p, ax, yf, as_, "grin", t, wave=1 if a11 < t < e11 + 0.3 else 0, talk=V.talk(t, "alfie"))
    hat(p, "alfie", ax, yf, as_, t)
    ak = prog(t, tm["kanga"] - 0.2, tm["kanga"] + 0.25)
    kanga_deer(p, 948, yf, .34, t, hop=hop_y(t, 26 if ak > 0 else 6, 6.0), antler_k=ak, mood="happy")
    # labels
    if t < e9 + 0.25:
        pill(p, 270, 340, "MY WHOLE CLASS CAME", prog(t, tm["cls"] - 0.1, tm["cls"] + 0.2), bg=(200, 170, 255), size=38)
        pill(p, 330, 430, "\"SANTA DAD IS ICONIC\"", prog(t, tm["lovehim"] - 0.1, tm["lovehim"] + 0.2), bg=WHITE, size=30)
    elif t < a11 - 0.1:
        pill(p, 625, 340, "HO, HO, HO!", prog(t, tm["hoho"] - 0.05, tm["hoho"] + 0.25), bg=RED, fg=WHITE, size=48)
        pill(p, 600, 430, "SANTA DAD: LOVING IT", prog(t, tm["lovethis"] - 0.15, tm["lovethis"] + 0.15), bg=YEL, size=32)
    else:
        pill(p, 820, 340, "KANGA-DEER!", prog(t, tm["kanga"] - 0.1, tm["kanga"] + 0.2), bg=GREEN, size=42)
        if ak > 0.5:
            for j in range(3):
                sparkle(p, 900 + j * 40, 760 - 30 * math.sin(t * 5 + j), 10, fill=YEL)
    snowfall(p, t, n=16)

@V.scene(12)
def catscene(p, t, L):
    """Then Crumbs saw the cat. He came back. The sack didn't."""
    tm = T()
    a12, e12 = L(12)
    street(p, t)
    yf = 1150
    saw = at(12, "saw")
    c0 = tm["cat12"]
    crun = saw + 0.05                     # the cat jumps off the sill
    b0 = saw + 0.25                       # ...and Crumbs bolts after it
    r0 = max(tm["back12"] + 0.1, b0 + 0.6)
    # the cat: on No. 33's sill, then off and away
    if t < crun:
        k = eback(prog(t, a12 - 0.2, a12 + 0.1))
        cat(p, 700, 704 + 30 * (1 - k), .55 * max(0.05, k), t)
    else:
        cxc = 640 - 1300 * (t - crun)
        if cxc > -200:
            cat(p, cxc, yf - 4, .5, t, run=1)
    # Alfie and Santa Dad watch it happen
    ax, as_ = 150, .72
    P.alfie(p, ax, yf, as_, "grin" if t < saw else ("shock" if t < r0 else "worried"), t)
    hat(p, "alfie", ax, yf, as_, t)
    santa_dave(p, 900, yf, .72, "grin" if t < saw else ("shock" if t < tm["pres12"] else "sad"), t, wave=1 if saw < t < r0 else 0)
    cs, lxo = .42, 240
    if t < b0:
        cx = 470
        alarm = prog(t, saw, saw + 0.15)
        sledge(p, cx + lxo, yf, .4, t)
        sack(p, cx + lxo, yf - 34, .5, t)
        p.line([(cx + 100 * cs, yf - 100 * cs), sledge_front(cx + lxo, yf, .4)], (60, 40, 30), 5)
        kanga_deer(p, cx, yf, cs, t, alarm=alarm, mood="happy")
        if alarm > 0:
            p.text((cx - 60, yf - 380), "!", f2("anton", 100), RED)
    elif t < r0:
        cx = 470 - 1600 * (t - b0)
        if cx > -420:
            sledge(p, cx + lxo, yf, .4, t)
            sack(p, cx + lxo, yf - 34 - abs(math.sin(t * 13)) * 12, .5, t)
            p.line([(cx + 100 * cs, yf - 100 * cs), sledge_front(cx + lxo, yf, .4)], (60, 40, 30), 5)
            kanga_deer(p, cx, yf, cs, t, hop=hop_y(t, 46, 9.0), mood="grin")
            speed_lines(p, t, 980, 1130, 4, 1.0)
    else:
        q = eo(prog(t, r0, r0 + 0.9))
        cx = lerp(-260, 440, q)
        sledge(p, cx + lxo, yf, .4, t)
        p.line([(cx + 100 * cs, yf - 100 * cs), sledge_front(cx + lxo, yf, .4)], (60, 40, 30), 5)
        kanga_deer(p, cx, yf, cs, t, hop=hop_y(t, 20, 6.0) * (1 - q * 0.8), mood="neutral", snowy=1.0)
        if t > tm["pres12"]:
            k = prog(t, tm["pres12"], tm["pres12"] + 0.3)
            qy = 860 - 10 * math.sin(t * 4)
            fnt = f2("anton", int(120 * eback(k)) + 1)
            for ox, oy in ((-4, 0), (4, 0), (0, -4), (0, 4)):
                p.text((cx + lxo + ox, qy + oy), "?", fnt, OUT)
            p.text((cx + lxo, qy), "?", fnt, YEL)
    if t < b0 + 0.6:
        pill(p, 700, 540, "...A CAT.", prog(t, saw - 0.1, saw + 0.2), bg=WHITE, size=40)
    if t > r0 - 0.1:
        pill(p, 540, 340, "HE CAME BACK...", prog(t, r0 - 0.1, r0 + 0.2), bg=WHITE, size=44)
        pill(p, 540, 436, "...THE SACK DIDN'T", prog(t, tm["pres12"] - 0.1, tm["pres12"] + 0.2), bg=RED, fg=WHITE, size=44)
    snowfall(p, t, n=16)

@V.scene(13)
def stats(p, t, L):
    tf = at(13, "Fund") - 0.3
    P.stats_panel(p, t, tf, [("MONEY", 72.7, GREEN, "£727.00"), ("HAPPINESS", 85, YEL, "85/100"), ("HOUSE", 65, ORANGE, "65/100")])
    tu = at(13, "Fund") + 0.4
    pill(p, 540, 990, "+£60 FROM BEV'S VAN. £273 TO GO", prog(t, tu, tu + 0.3), bg=GREEN, fg=INK, size=32)
    th = at(13, "Happiness") + 0.6
    pill(p, 540, 1085, "HAPPINESS -5: 12 KIDS, NO PRESENTS", prog(t, th, th + 0.3), bg=YEL, size=30)

def option_icon(p, L_, x, y, s, t):
    if L_ == "A":
        present(p, x - 30 * s, y + 30 * s, 60 * s, 50 * s, (90, 150, 220))
        present(p, x + 32 * s, y + 34 * s, 50 * s, 42 * s, (120, 200, 140), rib=(255, 120, 160))
        present(p, x, y - 16 * s, 52 * s, 44 * s, (255, 120, 160))
        pill(p, x, y - 62 * s, "-£48", 1.0, bg=RED, fg=WHITE, size=int(24 * s))
    elif L_ == "B":
        torch_icon(p, x, y + 10 * s, 0.9 * s, beam=0.6 + 0.4 * abs(math.sin(t * 3)))
    else:
        paw(p, x - 34 * s, y + 40 * s, 0.9 * s)
        paw(p, x + 26 * s, y - 4 * s, 0.9 * s)
        pill(p, x, y - 60 * s, "FREE?", 1.0, bg=GREEN, fg=INK, size=int(24 * s))

@V.scene(14)
def vote(p, t, L):
    a14, e14 = L(14)
    tA, tB, tC = a14, at(14, "B:"), at(14, "Or C")
    top = 306
    k = eback(prog(t, a14 - 0.1, a14 + 0.3))
    if k > 0:
        p.rr([540 - 470 * k, top, 540 + 470 * k, top + 150], 36, fill=(20, 30, 50))
        if k > 0.9:
            p.text((540, top + 75), "SANTA'S SACK: WHAT NOW?", f2("anton", 60), WHITE)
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
    th = at(14, "if the cat")
    pill(p, 540, 1112, "THE JAR STILL NEEDS £273", prog(t, th, th + 0.3), bg=RED, fg=WHITE, size=32)

@V.scene(15, 17)
def pitches(p, t, L):
    tm = T()
    a15, e15 = L(15); a16, e16 = L(16); a17, e17 = L(17)
    street(p, t)
    yf = 1150
    # Ellie's phone torch lights up the snow
    ex, es = 548, .76
    if t > a16 - 0.1:
        lh = left_hand(ex, yf, es, t, ELLIE_DIMS)
        k = eo(prog(t, a16 - 0.1, a16 + 0.3))
        p.poly([(lh[0] - 8, lh[1] - 30), (lh[0] + 14, lh[1] - 30), (lh[0] + 30 - 20 * k, 1160), (lh[0] - 30 - 200 * k, 1160)], BEAM)
    # Santa Dad (team A), present held high
    dx, ds = 170, .74
    santa_dave(p, dx, yf, ds, "grin", t, talk=V.talk(t, "dave"), wave=1 if a15 - 0.1 < t < e15 + 0.3 else 0)
    if a15 - 0.1 < t < e15 + 0.3:
        hx, hy = wave_hand(dx, yf, ds, t, DAVE_DIMS)
        present(p, hx + 6, hy - 40, 60, 50, (90, 150, 220))
        fist(p, (hx, hy), DAVE_DIMS, ds)
    # Sue, doing the sums
    sx, ss = 358, .7
    P.sue(p, sx, yf, ss, "worried" if tm["down"] - 0.3 < t < e15 + 0.4 else "happy", t, hold="phone")
    hat(p, "sue", sx, yf, ss, t)
    # Ellie (team B)
    P.ellie(p, ex, yf, es, "neutral", t, hold="phone", talk=V.talk(t, "ellie"))
    hat(p, "ellie", ex, yf, es, t)
    # Alfie (team C) and the kanga-deer, nose to the snow
    ax, as_ = 750, .7 * .95
    P.alfie(p, ax, yf, as_, "grin", t, wave=1 if a17 < t < e17 + 0.3 else 0, talk=V.talk(t, "alfie"))
    hat(p, "alfie", ax, yf, as_, t)
    hopping = t > tm["find"] + 0.1
    kanga_deer(p, 925, yf, .34, t, hop=hop_y(t, 60, 6.0) if hopping else 0, mood="happy", snowy=1.0)
    if not hopping:
        for j in range(3):
            q = (t * 1.5 + j / 3) % 1
            p.text((925 - 34 * .34 - 110 * .34 - 40 - 30 * q, 1110 - 40 * q), "~", f2("anton", 34), (70, 84, 120))
    # labels
    if a15 - 0.1 < t < e15 + 0.3:
        pill(p, 220, 340, "TEAM A!", prog(t, a15, a15 + 0.3), bg=P.OPT_COLS["A"], size=48)
        pill(p, 380, 440, "-£48?!", prog(t, tm["down"] - 0.2, tm["down"] + 0.1), bg=WHITE, size=36)
    if a16 - 0.1 < t < e16 + 0.3:
        pill(p, 548, 340, "TEAM B!", prog(t, a16, a16 + 0.3), bg=P.OPT_COLS["B"], size=48)
        pill(p, 548, 436, "PHONE TORCH: ON", prog(t, tm["friends"] - 0.2, tm["friends"] + 0.1), bg=BEAM, size=32)
    if a17 - 0.1 < t:
        pill(p, 800, 340, "TEAM C!", prog(t, a17, a17 + 0.3), bg=P.OPT_COLS["C"], size=48)
        if hopping:
            pill(p, 820, 440, "...THAT'S A HOP.", prog(t, tm["find"] + 0.2, tm["find"] + 0.45), bg=WHITE, size=34)
    snowfall(p, t, n=16)

@V.scene(18)
def final(p, t, L):
    a18, _ = L(18)
    street(p, t)
    tcr, td = at(18, "or Crumbs") - 0.1, at(18, "Day twenty") - 0.15
    xs, yf2, sc = (150, 340, 530, 720), 1150, 0.7
    P.sue(p, xs[1], yf2, sc, "grin", t)
    hat(p, "sue", xs[1], yf2, sc, t)
    santa_dave(p, xs[0], yf2, sc, "grin", t)
    P.ellie(p, xs[2], yf2, sc * .95, "neutral", t, hold="phone")
    hat(p, "ellie", xs[2], yf2, sc * .95, t)
    P.alfie(p, xs[3], yf2, sc * .95, "grin", t, wave=1)
    hat(p, "alfie", xs[3], yf2, sc * .95, t)
    hx, hy = wave_hand(xs[3], yf2, sc * .95, t, ALFIE_DIMS)
    fist(p, (hx, hy), ALFIE_DIMS, sc * .95)
    sledge(p, 958, yf2, 0.3, t)
    kanga_deer(p, 880, yf2, 0.38, t, hop=hop_y(t, 30 if t > tcr else 8, 6.0), snowy=1.0)
    hdr = "COMMENT A, B OR C!" if t < tcr else ("OR CRUMBS CHOOSES" if t < td else "DAY 23 TOMORROW")
    choice_rows(p, t, [a18 - 0.1, a18, a18 + 0.15, a18 + 0.3], hdr, hdr_bg=WHITE if t < tcr else (RED if t < td else YEL),
                hdr_fg=INK if t >= td or t < tcr else WHITE, top=340)
    snowfall(p, t, n=16)

if __name__ == "__main__":
    V.main()
