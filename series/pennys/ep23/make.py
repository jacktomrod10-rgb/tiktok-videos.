import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P


DAY = 23
FUND_BEFORE = 727.00
FUND = 727.00         # vote B (1-0-0): the whole street searched with torches; the sack was in hole 15, found free
VOTES = {"A": 0, "B": 1, "C": 0}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "Crumbs just chewed up Santa's beard.", "*Crumbs* just chewed up *Santa's beard.*"),
    ("dave", "Crumbs! I'm Santa in an hour!", "*Crumbs!* I'm *Santa* in an *hour!*"),
    ("sue", "The garden centre's paying a hundred pounds!", "The *garden centre's* paying *£100!*"),
    ("narrator", "You pick what happens. Follow, so you never miss a vote.", "*You* pick what happens. *Follow*, so you never miss a *vote*."),
    ("narrator", "But first: you voted B. The whole street searched!", "But first: you voted *B*. The *whole street* searched!"),
    ("narrator", "Forty torches. Two hours. Twelve very cold kids.", "*40 torches*. *2 hours*. *12* very *cold* kids."),
    ("ellie", "Two hours in the snow, and my friends still think Dad's cool.", "*2 hours* in the snow, and my *friends* still think Dad's *cool.*"),
    ("narrator", "Then the cat sat down on a brand-new hole. In the Pennys' garden.", "Then the *cat* sat down on a *brand-new hole*. In the Pennys' *garden.*"),
    ("alfie", "Hole fifteen!", "*Hole 15!*"),
    ("dave", "He buried Christmas!", "He *buried* *Christmas!*"),
    ("narrator", "At ten o'clock, twelve frozen kids got their presents.", "At *10 o'clock*, *12 frozen kids* got their *presents.*"),
    ("sue", "And not a penny spent!", "And *not a penny* spent!"),
    ("narrator", "Fund: seven hundred and twenty-seven pounds. Happiness: eighty out of a hundred. House: sixty-five.", "Fund: *£727*. Happiness: *80/100*. House: *65/100*."),
    ("narrator", "A: a new beard from the party shop. Fifteen pounds. B: cotton wool from the bathroom. Free, but it might fall off. Or C: no beard, but Crumbs goes as Santa's reindeer. Fifty pounds extra, if he behaves.", "*A*: a *new beard* from the party shop. *£15*. *B*: *cotton wool* from the bathroom. *Free*, but it might *fall off*. Or *C*: no beard, but *Crumbs* goes as Santa's *reindeer*. *£50 extra*, if he *behaves*."),
    ("sue", "Pick A! Fifteen pounds. It's in my spreadsheet!", "Pick *A!* *£15*. It's in my *spreadsheet!*"),
    ("dave", "Pick B! Cotton wool. What could go wrong?", "Pick *B!* *Cotton wool.* What could go *wrong?*"),
    ("ellie", "Pick B. If it falls off, I'm filming it.", "Pick *B*. If it *falls off*, I'm *filming* it."),
    ("alfie", "Pick C! Crumbs is a reindeer now!", "Pick *C!* Crumbs is a *reindeer* now!"),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day twenty-four, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 24*, tomorrow."),
]

V = Video(
    "pennys-ep23", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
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

OPTIONS = [("A", "New beard", "-£15, THEN £100 AT THE GROTTO"),
           ("B", "Cotton wool", "FREE, BUT IT MIGHT FALL OFF"),
           ("C", "Crumbs as reindeer", "+£50 EXTRA, IF HE BEHAVES")]
MINI = [("A", "NEW BEARD", "-£15"),
        ("B", "COTTON WOOL", "FREE, MIGHT FALL OFF"),
        ("C", "CRUMBS AS REINDEER", "+£50, IF HE BEHAVES")]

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

# ==== DAY 23 ====
from PIL import Image as _Image, ImageDraw as _ImageDraw

COTTON = (250, 250, 252)
COTTON_S = (222, 226, 236)
DIRT = (110, 78, 56)
T_SNAP = 0.55          # the beard snaps off Dave's chin into Crumbs' mouth

def shiver(t, seed=0.0, amp=2.5):
    return amp * math.sin(t * 38 + seed * 3)

def santa_dave(p, x, yf, s, mood, t, talk=0.0, wave=0.0, beard=1.0, pull=0.0, cotton=0.0):
    """Dave in the Santa suit. beard: 1 = the cotton-wool beard, 0 = gone (chewed). pull: 0..1, the beard
    being yanked to the right by its bottom edge. cotton: cotton-wool balls stuck to his chin instead."""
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
    if beard > 0:
        dx = pull * (34 + 10 * math.sin(t * 26)) * s
        dy = pull * 16 * s
        bw = hr * 1.04 * (0.6 + 0.4 * beard)
        b0, b1 = hy + hr * .05, hy + hr * (0.05 + 1.75 * beard)
        if pull > 0:   # the elastic, stretched from behind his ears
            for sx in (-1, 1):
                p.line([(x + sx * hr * .9, hy + hr * .05), (x + dx + sx * bw * .9, b0 + dy + hr * .25)], (40, 40, 48), max(2, 4 * s))
        p.ell([x + dx - bw - 5, b0 + dy - 5, x + dx + bw + 5, b1 + dy + 5], fill=OUT)
        p.ell([x + dx - bw, b0 + dy, x + dx + bw, b1 + dy], fill=WHITE)
        for k in range(5):
            p.circle(x + dx - bw * .66 + k * bw * .33, b1 + dy - hr * .2 * beard, hr * .2 * (0.6 + 0.4 * beard), fill=(234, 234, 240))
    P._head(p, x, hy, hr, mood, t, 0.3, ears=False, iris=(80, 110, 150), talk=talk)
    if beard <= 0 and cotton <= 0:   # a few wisps left on his chin
        for k, (ox, oy) in enumerate([(-.35, .72), (.05, .8), (.4, .7)]):
            p.circle(x + ox * hr, hy + oy * hr, hr * .07, fill=COTTON)
    p.rr([x - hr * .4 - 3, hy + hr * .22 - 3, x + hr * .4 + 3, hy + hr * .38 + 3], hr * .1, fill=OUT)
    p.rr([x - hr * .4, hy + hr * .22, x + hr * .4, hy + hr * .38], hr * .08, fill=(110, 75, 50))   # his real moustache
    if cotton > 0:   # cotton-wool balls from the bathroom, stuck on one by one
        balls = [(-.55, .95), (-.2, 1.05), (.18, 1.0), (.55, .92), (-.38, 1.32), (0.0, 1.4), (.38, 1.3), (-.1, 1.66), (.22, 1.62)]
        n = int(round(len(balls) * clamp(cotton)))
        for k, (ox, oy) in enumerate(balls[:n]):
            bx_, by_ = x + ox * hr, hy + oy * hr
            p.circle(bx_, by_, hr * .23, fill=OUT)
            p.circle(bx_, by_, hr * .2, fill=COTTON)
            p.circle(bx_ - hr * .06, by_ - hr * .06, hr * .08, fill=WHITE)
    santa_hat(p, x, hy - hr * .9, hr / 70)
    return x, hy, hr

def crumbs_mouth(x, yf, s, hop=0.0):
    return x - 110 * s - 4 * s, yf - hop - 190 * s + 52 * s

def beard_clump(p, x, y, k, t, s=1.0):
    """A chewed mouthful of Santa's beard."""
    if k <= 0: return
    r = 30 * k * s
    pts = [(-1.2, 0), (-0.4, -0.6), (0.5, -0.5), (1.1, 0.1), (0.3, 0.6), (-0.6, 0.5)]
    for j, (ox, oy) in enumerate(pts):
        wob = math.sin(t * 20 + j) * 3 * s
        p.circle(x + ox * r * 1.3 + wob, y + oy * r, r * .75 + 4, fill=OUT)
    for j, (ox, oy) in enumerate(pts):
        wob = math.sin(t * 20 + j) * 3 * s
        p.circle(x + ox * r * 1.3 + wob, y + oy * r, r * .75, fill=COTTON if j % 2 else (236, 236, 242))

FLUFF = [(random.Random(k * 3).uniform(-1, 1), random.Random(k * 3 + 1).uniform(0.4, 1.0), random.Random(k * 3 + 2).uniform(0.6, 1.4)) for k in range(18)]

def fluff_burst(p, t, t0, x, y, spread=1.0, life=2.6, base=0.5, arc=1.2, size=1.0):
    """Cotton-wool fluff bursting out (around angle `base`), then drifting down and melting away."""
    q = t - t0
    if q <= 0 or q > life: return
    for j, (ux, sp, sz) in enumerate(FLUFF):
        a = base + ux * arc
        out = eo(clamp(q / 0.45)) * 200 * sp * spread
        fx = x + math.cos(a) * out + 14 * math.sin(q * 2.2 + j)
        fy = y + math.sin(a) * out * 0.8 + 60 * max(0, q - 0.35) * sp
        r = (7 + 6 * sz) * size * (1 - clamp(q / life) ** 2)
        if r < 1.5: continue
        p.circle(fx, fy, r + 3, fill=COTTON_S)
        p.circle(fx, fy, r, fill=COTTON)

def chew_tufts(p, t, x, y, k=1.0):
    """Little tufts spat out while Crumbs chews."""
    if k <= 0: return
    for j in range(4):
        q = (t * 0.8 + j / 4) % 1
        fx = x - 30 - 90 * q + 20 * math.sin(q * 9 + j)
        fy = y - 40 * math.sin(math.pi * q) + 90 * q
        p.circle(fx, fy, 9 * (1 - 0.5 * q) * k + 2, fill=COTTON_S)
        p.circle(fx, fy, 7 * (1 - 0.5 * q) * k, fill=COTTON)

def wall_clock(p, cx, cy, r, t, hour=9, minute=0.0, spin=1.0):
    """A round kitchen clock; the second hand sweeps (fast, for panic)."""
    p.circle(cx, cy, r + 8, fill=OUT)
    p.circle(cx, cy, r, fill=(250, 248, 240))
    for k in range(12):
        a = k * math.pi / 6
        p.line([(cx + math.cos(a) * r * .8, cy + math.sin(a) * r * .8), (cx + math.cos(a) * r * .92, cy + math.sin(a) * r * .92)], OUT, 5 if k % 3 == 0 else 3)
    ah = -math.pi / 2 + (hour % 12 + minute / 60) * math.pi / 6
    am = -math.pi / 2 + minute * math.pi / 30
    p.line([(cx, cy), (cx + math.cos(ah) * r * .5, cy + math.sin(ah) * r * .5)], OUT, 9)
    p.line([(cx, cy), (cx + math.cos(am) * r * .74, cy + math.sin(am) * r * .74)], OUT, 6)
    asec = -math.pi / 2 + t * 6.0 * spin
    p.line([(cx, cy), (cx + math.cos(asec) * r * .82, cy + math.sin(asec) * r * .82)], RED, 3)
    p.circle(cx, cy, 7, fill=RED)

def room(p, t, clock=True, minute=0.0, spin=1.0):
    P.living_room(p, t, jar_level=FUND / 1000)
    if clock:
        wall_clock(p, 590, 430, 60, t, 9, minute, spin)

def beams(p, specs, col=BEAM, alpha=80, y0=300, y1=1170):
    """Soft see-through torch beams. specs: [(x, y, angle, length, end width)]."""
    if not specs: return
    W_, H_ = p.img.size
    oy = int(y0 * S)
    ov = _Image.new("RGBA", (W_, int((y1 - y0) * S)), (0, 0, 0, 0))
    d = _ImageDraw.Draw(ov)
    for (x, y, ang, ln, w) in specs:
        ex, ey = x + math.cos(ang) * ln, y + math.sin(ang) * ln
        nx, ny = -math.sin(ang), math.cos(ang)
        pts = [(x + nx * 6, y + ny * 6), (x - nx * 6, y - ny * 6), (ex - nx * w / 2, ey - ny * w / 2), (ex + nx * w / 2, ey + ny * w / 2)]
        d.polygon([(px * S, py * S - oy) for px, py in pts], fill=col + (alpha,))
        d.ellipse([(ex - w * .55) * S, (ey - w * .2) * S - oy, (ex + w * .55) * S, (ey + w * .2) * S - oy], fill=col + (min(255, alpha + 50),))
    p.img.alpha_composite(ov, (0, oy))

def kid2(p, x, yf, s, t, coat, hat_c, mood="grin", wave=0.0, seed=0.0, snowy=0.0, hold=None):
    """A neighbour's kid in a puffy coat and bobble hat (snow on the hat once they've waited a while)."""
    top = P._body(p, x, yf, s, coat, (60, 70, 100), 140 * s, 130 * s, 100 * s, wave=wave, t=t, shoe=(70, 60, 60))
    p.rr([x - 56 * s, top + 4 * s, x + 56 * s, top + 24 * s], 10 * s, fill=hat_c)   # scarf
    hr = 62 * s
    hy = top - hr * .82 + math.sin(t * 2.2 + seed) * 3 * s
    P._head(p, x, hy, hr, mood, t, seed)
    hat_at(p, x, hy - hr * .15, hr, hat_c, WHITE, 1.1, snowy=snowy)
    if hold is not None:
        hx, hy2 = wave_hand(x, yf, s, t, KID_DIMS)
        present(p, hx + 4, hy2 - 30 * s / .5, 70 * s, 60 * s, hold)
        fist(p, (hx, hy2), KID_DIMS, s)
    return hy, hr

def mince_pie(p, x, y, s=1.0):
    p.ell([x - 44 * s - 4, y - 14 * s - 4, x + 44 * s + 4, y + 26 * s + 4], fill=OUT)
    p.ell([x - 44 * s, y - 14 * s, x + 44 * s, y + 26 * s], fill=(214, 160, 90))
    p.ell([x - 34 * s, y - 20 * s, x + 34 * s, y + 10 * s], fill=(236, 196, 128))
    sparkle(p, x, y - 6 * s, 12 * s, fill=(250, 240, 220))

def spreadsheet(p, cx, cy, s, k):
    """Sue's spreadsheet, on her phone: the new beard has its own row."""
    k = eback(clamp(k))
    if k <= 0: return
    w, h = 300 * s * k, 200 * s * k
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 16, fill=WHITE, outline=OUT, width=4, shadow=True)
    if k < 0.9: return
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 46 * s], 16, fill=GREEN)
    p.text((cx, cy - h / 2 + 24 * s), "SANTA BUDGET", f2("dm", int(26 * s)), INK)
    rows = [("BEARD", "£15"), ("GROTTO", "+£100")]
    for i, (a, b) in enumerate(rows):
        y = cy - h / 2 + 80 * s + i * 52 * s
        p.line([(cx - w / 2 + 10, y + 26 * s), (cx + w / 2 - 10, y + 26 * s)], (200, 206, 214), 2)
        p.text((cx - w / 2 + 20 * s, y), a, f2("dm", int(28 * s)), INK, anchor="lm")
        p.text((cx + w / 2 - 20 * s, y), b, f2("anton", int(32 * s)), RED if i == 0 else (30, 150, 90), anchor="rm")

def rec_badge(p, x, y, t):
    p.rr([x - 62, y - 24, x + 62, y + 24], 24, fill=(30, 30, 36))
    if (t * 2) % 1 < 0.6:
        p.circle(x - 34, y, 10, fill=RED)
    p.text((x + 12, y + 1), "REC", f2("dm", 28), WHITE)

def snow_garden(p, t):
    """The Pennys' back garden at night: the house wall, the fence, deep snow."""
    sky(p, (22, 28, 62), (64, 76, 124), 300, 1010)
    for j, (sx_, sy_) in enumerate([(520, 360), (640, 420), (760, 350), (930, 470), (590, 520), (980, 380), (700, 560)]):
        sparkle(p, sx_, sy_, 6 + 3 * math.sin(t * 3 + j * 1.9), fill=(255, 246, 200))
    p.circle(880, 560, 50, fill=(250, 240, 200))
    p.circle(902, 548, 46, fill=(64, 76, 124))   # crescent moon
    for k in range(10):
        x = 360 + k * 72
        p.rect([x, 780, x + 64, 1010], fill=(124, 86, 60))
        p.rect([x + 4, 784, x + 60, 1010], fill=(150, 106, 74))
        p.ell([x - 4, 768, x + 68, 796], fill=SNOW)
    # the back of the house, kitchen window lit (the heating works again)
    p.rect([0, 300, 340, 1010], fill=(170, 96, 80))
    for r_, yy in enumerate(range(300, 1010, 30)):
        off = 0 if r_ % 2 == 0 else 34
        for xx in range(-68 + off, 340, 68):
            p.rect([max(0, xx + 3), yy + 3, min(340, xx + 65), min(1010, yy + 27)], fill=(186, 108, 90))
    p.rr([66, 430, 290, 650], 10, fill=OUT)
    p.rect([76, 440, 280, 640], fill=(255, 214, 120))
    p.rect([174, 440, 182, 640], fill=(236, 230, 216)); p.rect([76, 536, 280, 544], fill=(236, 230, 216))
    p.rr([56, 646, 300, 664], 6, fill=SNOW)
    p.rect([0, 1000, 1080, 1170], fill=SNOW)
    with p.flat():
        for i in range(6):
            x = (i * 211 + 60) % 1080
            p.ell([x - 120, 1060 + (i % 3) * 30, x + 120, 1090 + (i % 3) * 30], fill=SNOW_S)

HOLE_X, HOLE_Y = 640, 1060

def mound(p, t, open_k=0.0):
    """Hole 15: a fresh heap of earth in the snow (Crumbs dug it). open_k: the dig, 0..1."""
    w = 150
    p.ell([HOLE_X - w - 5, HOLE_Y - 70 - 5, HOLE_X + w + 5, HOLE_Y + 30 + 5], fill=OUT)
    p.ell([HOLE_X - w, HOLE_Y - 70, HOLE_X + w, HOLE_Y + 30], fill=SNOW)
    for j, (ox, oy, r) in enumerate([(-70, -30, 26), (-20, -50, 30), (40, -38, 28), (90, -16, 20), (-100, 0, 16), (10, -6, 22)]):
        p.ell([HOLE_X + ox - r * 1.4, HOLE_Y + oy - r * .7, HOLE_X + ox + r * 1.4, HOLE_Y + oy + r * .7], fill=DIRT)
    if open_k > 0:
        k = eo(clamp(open_k))
        p.ell([HOLE_X - 110 * k, HOLE_Y - 40 * k, HOLE_X + 110 * k, HOLE_Y + 10 * k], fill=(60, 42, 32))

def hole_front(p):
    """The near lip of the hole (drawn over the rising sack)."""
    p.ell([HOLE_X - 160, HOLE_Y - 14, HOLE_X + 160, HOLE_Y + 50], fill=SNOW)
    for j, (ox, r) in enumerate([(-90, 18), (-30, 22), (40, 20), (100, 16)]):
        p.ell([HOLE_X + ox - r * 1.4, HOLE_Y + 4 - r * .6, HOLE_X + ox + r * 1.4, HOLE_Y + 4 + r * .6], fill=DIRT)

def dirt_spray(p, t, t0, x, y):
    q = prog(t, t0, t0 + 0.8)
    if q <= 0 or q >= 1: return
    for j in range(12):
        a = -math.pi / 2 + (j / 11 - 0.5) * 2.2
        d = 220 * eo(q)
        p.circle(x + math.cos(a) * d, y + math.sin(a) * d * .9 + 260 * q * q, (14 - 6 * q) + (j % 3) * 3, fill=DIRT if j % 2 else SNOW)

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    pill(p, 850, 192, "NO BEARD · £273 TO GO", 1.0, bg=RED, fg=WHITE, size=24)

# ---------------- timings ----------------
def T():
    return dict(
        chewed=at(0, "chewed"), beard0=at(0, "beard"),
        crumbs1=at(1, "Crumbs"), santa1=at(1, "Santa"), hour=at(1, "hour"),
        garden=at(2, "garden"), hundred=at(2, "hundred"),
        pick=at(3, "You pick"), follow=at(3, "Follow") - 0.15,
        voted=at(4, "you voted B"), whole=at(4, "whole street"),
        forty=at(5, "Forty"), twoh=at(5, "Two hours"), twelve=at(5, "Twelve"), cold=at(5, "cold"),
        snow6=at(6, "snow"), friends=at(6, "friends"), cool=at(6, "cool"),
        cat7=at(7, "cat"), sat=at(7, "sat down"), newhole=at(7, "brand-new"), garden7=at(7, "garden"),
        fifteen=at(8, "fifteen"),
        buried=at(9, "buried"), xmas=at(9, "Christmas"),
        ten=at(10, "ten o'clock"), frozen=at(10, "frozen"), presents10=at(10, "presents"),
        penny=at(11, "penny"), spent=at(11, "spent"),
        picka=at(14, "Pick A"), fifteen14=at(14, "Fifteen"), spread=at(14, "spreadsheet"),
        pickb=at(15, "Pick B"), cotton=at(15, "Cotton"), wrong=at(15, "wrong"),
        pickb2=at(16, "Pick B"), falls=at(16, "falls off"), filming=at(16, "filming"),
        pickc=at(17, "Pick C"), crumbs17=at(17, "Crumbs"), reindeer=at(17, "reindeer"),
    )

@V.sounds
def sounds(L):
    tm = T()
    out = [(0.05, "boing"), (T_SNAP, "thud"), (T_SNAP + 0.05, "pop"), (tm["chewed"], "pop"), (tm["beard0"], "boing")]
    out += [(tm["crumbs1"], "thud"), (tm["hour"], "ding"), (tm["garden"], "pop"), (tm["hundred"], "cash")]
    out += [(tm["pick"], "pop"), (L(3)[0] + 0.15, "pop"), (L(3)[0] + 0.3, "pop"), (L(3)[0] + 0.45, "pop"), (tm["follow"], "ding")]
    out += [(L(4)[0] + 0.3, "pop"), (tm["voted"] + 0.6, "ding"), (tm["whole"], "pop")]
    out += [(tm["forty"], "whoosh"), (tm["twoh"], "pop"), (tm["twelve"], "pop"), (tm["cold"], "thud"), (tm["friends"], "pop"), (tm["cool"], "ding")]
    out += [(tm["cat7"], "pop"), (tm["newhole"], "boing"), (tm["fifteen"], "ding"), (L(9)[0] + 0.05, "whoosh"), (tm["xmas"], "thud")]
    out += [(tm["ten"], "ding"), (tm["presents10"], "pop"), (tm["presents10"] + 0.3, "pop"), (tm["penny"], "cash")]
    out += [(at(12, "Fund"), "ding"), (at(12, "Happiness") + 0.6, "pop"), (at(12, "House"), "pop")]
    out += [(L(13)[0] + 0.05, "pop"), (at(13, "B:"), "pop"), (at(13, "Or C"), "pop"), (at(13, "if he behaves"), "boing")]
    out += [(L(14)[0] + 0.05, "ding"), (tm["spread"], "pop"), (L(15)[0] + 0.05, "ding"), (tm["cotton"], "pop"), (tm["wrong"], "boing"),
            (L(16)[0] + 0.05, "ding"), (tm["filming"], "pop"), (L(17)[0] + 0.05, "ding"), (tm["crumbs17"] + 0.3, "boing")]
    out += [(L(18)[0] + 0.1, "pop"), (at(18, "or Crumbs"), "boing"), (at(18, "Day twenty"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0, 3)
def hook(p, t, L):
    """Cold open on the problem, already moving: Crumbs yanks Santa's beard off and chews it."""
    tm = T()
    a1, e1 = L(1); a2, e2 = L(2); a3, e3 = L(3)
    panic = 1.0 + 3.0 * prog(t, a1, a1 + 0.3)
    room(p, t, minute=prog(t, 0, 60) * 2, spin=panic)
    yf = 1150
    # Santa Dad, beard yanked to the right, then gone
    dx, ds = 255, .9
    snapped = t >= T_SNAP
    pull = 0.0 if snapped else 0.6 + 0.4 * abs(math.sin(t * 9))
    dmood = "shock" if t < a1 else ("angry" if t < e1 + 0.2 else "worried")
    santa_dave(p, dx, yf, ds, dmood, t, talk=V.talk(t, "dave"), wave=1 if (snapped and t < e1 + 0.3) else 0,
               beard=0.0 if snapped else 1.0, pull=pull)
    hx_, hy_, hr_ = heads("dave", dx, yf, ds, t)
    # Crumbs the kanga-deer (still in last night's antlers), tugging, then chewing
    tug = 0 if snapped else 14 * math.sin(t * 18)
    back = 30 * eo(prog(t, T_SNAP, T_SNAP + 0.3)) * (1 - prog(t, T_SNAP + 0.3, T_SNAP + 1.2))
    chew = 5 * math.sin(t * 24) if snapped else 0
    cx, cs = 760 + tug + back + chew, .7
    kanga_deer(p, cx, yf, cs, t, mood="grin", antler_k=1.0)
    mx, my = crumbs_mouth(cx, yf, cs)
    if not snapped:
        # the beard stretched from Dave's chin to Crumbs' teeth
        bx0, by0 = dx + hr_ * .55 + pull * 34 * ds, hy_ + hr_ * 1.45 + pull * 16 * ds
        P.oline(p, (bx0, by0), (mx - 6, my), COTTON, 34, ow=5)
        beard_clump(p, mx, my, 0.8, t)
    else:
        fly = prog(t, T_SNAP, T_SNAP + 0.18)
        k = lerp(1.25, 0.45, eo(prog(t, T_SNAP + 0.2, 3.2)))
        beard_clump(p, mx, my, k, t)
        fluff_burst(p, t, T_SNAP, hx_ + hr_ * .6, hy_ + hr_ * 1.2, 1.0, base=0.6, arc=1.1)
        fluff_burst(p, t, T_SNAP + 0.05, mx, my - 30, 0.45, life=1.6, base=-math.pi / 2, arc=1.0, size=0.7)
        chew_tufts(p, t, mx - 10, my, 1.0 if t > T_SNAP + 0.4 else 0.0)
    # Sue, phone in hand
    sx, ss = 952, .8
    P.sue(p, sx, yf, ss, "shock" if t < a2 else ("grin" if t < e2 + 0.2 else "worried"), t, hold="phone",
          wave=1 if a2 < t < e2 else 0, talk=V.talk(t, "sue"))
    # labels
    if T_SNAP + 0.1 < t < a1:
        pill(p, 680, 640, "SANTA'S BEARD: CHEWED!", prog(t, T_SNAP + 0.1, T_SNAP + 0.4), bg=RED, fg=WHITE, size=40)
    elif a1 <= t < a2 - 0.1:
        pill(p, 660, 640, "SANTA IN 1 HOUR!", prog(t, tm["hour"] - 0.25, tm["hour"] + 0.05), bg=YEL, size=44)
    if a2 - 0.1 < t < a3 + 0.3:
        pill(p, 540, 340, "GARDEN CENTRE SANTA: £100", prog(t, tm["garden"] - 0.1, tm["garden"] + 0.2) * (1 - prog(t, a3, a3 + 0.3)),
             bg=GREEN, fg=INK, size=44)
    fol = t >= tm["follow"]
    if t > a3 - 0.15:
        choice_rows(p, t, [a3 - 0.15, a3, a3 + 0.15, a3 + 0.3], "FOLLOW SO YOU NEVER MISS A VOTE" if fol else "YOU PICK WHAT HAPPENS",
                    hdr_bg=YEL if fol else (20, 30, 50), hdr_fg=INK if fol else YEL, size=44 if fol else 50)

@V.scene(4)
def result(p, t, L):
    tm = T()
    a4, e4 = L(4)
    p.text((540, 362), "YOU VOTED...", f2("anton", 80), YEL)
    P.result_bars(p, t, a4 + 0.2, VOTES, top=440)
    labels = ["NEW PRESENTS", "STREET SEARCH", "CRUMBS, FIND!"]
    for i, lab in enumerate(labels):
        if t > a4 + 0.4 + i * 0.2:
            p.text((560, 440 + i * 150 + 55), lab, f2("dm", 34), INK if i == 1 else WHITE)
    pill(p, 540, 930, "1 VOTE, AND IT WAS B: THE STREET SEARCH", prog(t, tm["voted"] + 0.6, tm["voted"] + 0.9), bg=P.OPT_COLS["B"], size=32)
    k = eback(prog(t, tm["whole"] - 0.1, tm["whole"] + 0.25))
    if k > 0:
        torch_icon(p, 540, 1000, 0.8 * k + 0.01, beam=0)
    if t > tm["voted"] + 1.1:
        pill(p, 540, 1100, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, tm["voted"] + 1.1, tm["voted"] + 1.4), bg=WHITE, size=28)
    for j, (sx_, sy_) in enumerate([(160, 370), (920, 370)]):
        sparkle(p, sx_, sy_, 14 + 6 * math.sin(t * 5 + j * 1.7), fill=YEL)

@V.scene(5, 6)
def search(p, t, L):
    """Saturday night: forty torches search the snowy street; twelve kids wait, getting colder."""
    tm = T()
    a5, e5 = L(5); a6, e6 = L(6)
    street(p, t)
    yf = 1150
    # the searchers: Ellie, two classmates and Santa Dad, torches sweeping the snow
    ex, es = 140, .74
    specs = []
    people = [(ex, es, ELLIE_DIMS, 0.0), (275, .58, (160, 190, 150), 1.1), (385, .58, (160, 190, 150), 2.3)]
    for i, (px, ps, dims, ph) in enumerate(people):
        lh = left_hand(px, yf, ps, t, dims)
        ang = math.radians(-15 + 40 * math.sin(t * 1.6 + ph))
        specs.append((lh[0], lh[1] - 40, ang, 340, 170))
    # far-off torches all along the street (the other neighbours)
    for j in range(6):
        bx = 90 + j * 180 + 30 * math.sin(t * .7 + j)
        specs.append((bx, 880, math.radians(-90 + 70 * math.sin(t * 1.3 + j * 1.7)), 260, 120))
    dxs, dss = 535, .66
    rh = wave_hand(dxs, yf, dss, t, DAVE_DIMS)
    specs.append((rh[0] + 4, rh[1] - 40, math.radians(-40 + 35 * math.sin(t * 1.1)), 420, 190))
    for j in range(6):
        bx = 90 + j * 180 + 30 * math.sin(t * .7 + j)
        p.circle(bx, 880, 9, fill=OUT)
        p.circle(bx, 880, 6, fill=BEAM)
    P.ellie(p, ex, yf, es, "neutral" if t < a6 else "grin", t, hold="phone", talk=V.talk(t, "ellie"))
    hat(p, "ellie", ex, yf, es, t)
    teen(p, 275, yf, .58, t, (60, 160, 200), (92, 62, 44), seed=0.4, mood="grin")
    teen(p, 385, yf, .58, t, (230, 140, 60), (40, 34, 40), seed=1.3, mood="grin", hat_c=(220, 60, 70))
    santa_dave(p, dxs, yf, dss, "worried", t, wave=1)
    torch_icon(p, rh[0] + 4, rh[1] - 30, 0.7, beam=0)
    fist(p, rh, DAVE_DIMS, dss)
    # the kids, waiting by the wall and getting colder (snow piling on their hats)
    cold = prog(t, tm["twoh"], tm["cold"] + 0.5)
    for i, kx in enumerate((690, 785, 880, 975)):
        coat, hc = KIDS[i + 1]
        kxx = kx + shiver(t, i, 1.0 + 3.0 * cold)
        hy, hr = kid2(p, kxx, yf, .5, t, coat, hc, mood="grin" if cold < 0.3 else ("worried" if cold < 0.8 else "sad"), seed=i * 0.8, snowy=cold)
        breath(p, kxx + 8, hy + hr * .44, t, i * 0.3, 0.55, side=1 if i % 2 else -1, d0=24)
    beams(p, specs, col=(255, 236, 150), alpha=80)
    # the clock running on, eight o'clock to ten o'clock
    k = prog(t, tm["twoh"] - 0.2, tm["twoh"] + 1.6)
    mins = int(k * 120 / 10) * 10
    if t > tm["twoh"] - 0.2:
        pill(p, 830, 440, f"{8 + mins // 60}:{mins % 60:02d} PM", 1.0, bg=(20, 30, 50), fg=YEL, size=52)
    if t < a6 - 0.1:
        pill(p, 300, 340, "40 TORCHES", prog(t, tm["forty"] - 0.15, tm["forty"] + 0.15), bg=BEAM, size=44)
        pill(p, 800, 340, "12 VERY COLD KIDS", prog(t, tm["twelve"] - 0.1, tm["twelve"] + 0.2), bg=(90, 150, 230), fg=WHITE, size=40)
    else:
        pill(p, 300, 340, "DAD'S STILL COOL", prog(t, tm["cool"] - 0.2, tm["cool"] + 0.1), bg=(200, 170, 255), size=40)
        pill(p, 800, 340, "SACK: STILL LOST", prog(t, a6, a6 + 0.3), bg=RED, fg=WHITE, size=40)
    snowfall(p, t, n=20)

@V.scene(7, 9)
def hole15(p, t, L):
    """The cat sits on a brand-new hole in the Pennys' garden. Hole 15. The sack was in it all along."""
    tm = T()
    a7, e7 = L(7); a8, e8 = L(8); a9, e9 = L(9)
    snow_garden(p, t)
    yf = 1150
    dig = a9 - 0.05
    mound(p, t, open_k=prog(t, dig, dig + 0.3))
    # torches swing round onto the mound
    focus = eo(prog(t, tm["newhole"] - 0.3, tm["newhole"] + 0.6))
    specs = []
    for j, (bx, by) in enumerate([(-30, 760), (430, 300), (860, 300), (1110, 720)]):
        wander = math.radians(20 * math.sin(t * 1.4 + j * 1.9)) * (1 - focus)
        aim = math.atan2(HOLE_Y - 40 - by, HOLE_X - bx)
        specs.append((bx, by, aim + wander + (1 - focus) * (0.35 if j % 2 else -0.35), math.hypot(HOLE_X - bx, HOLE_Y - 40 - by) + 20, 170))
    beams(p, specs, alpha=55 + int(30 * focus))
    # the cat walks in and sits down on the mound, then leaps off when they dig
    sit = prog(t, tm["cat7"] - 0.3, tm["sat"] + 0.2)
    if t < dig:
        if sit < 1:
            cat(p, lerp(1150, HOLE_X + 10, eo(sit)), HOLE_Y - 30, .55, t, run=1)
        else:
            cat(p, HOLE_X + 10, HOLE_Y - 64, .55, t)
    else:
        q = prog(t, dig, dig + 0.7)
        if q < 1:
            cat(p, lerp(HOLE_X, -150, q), HOLE_Y - 64 - 160 * math.sin(math.pi * min(1, q * 1.4)), .55, t, run=1)
    # the sack rises out of the hole, presents and all
    if t > dig:
        rise = eback(prog(t, dig + 0.1, dig + 0.55))
        sack(p, HOLE_X, lerp(HOLE_Y + 150, HOLE_Y - 30, rise) - 6 * math.sin(t * 6), 0.85, t)
        hole_front(p)
        dirt_spray(p, t, dig, HOLE_X, HOLE_Y - 20)
        if rise > 0.8:
            for j in range(4):
                a = t * 1.5 + j * math.pi / 2
                sparkle(p, HOLE_X + 150 * math.cos(a), HOLE_Y - 110 + 70 * math.sin(a), 13 + 5 * math.sin(t * 6 + j), fill=YEL)
    else:
        hole_front(p)
    # Alfie points; Crumbs looks guilty; Santa Dad can't believe it
    ax, as_ = 150, .74
    P.alfie(p, ax, yf, as_, "shock" if t < a8 else "grin", t, wave=1 if t > a8 - 0.1 else 0, talk=V.talk(t, "alfie"))
    hat(p, "alfie", ax, yf, as_, t)
    kanga_deer(p, 400, yf, .4, t, mood="neutral" if t > a8 else "happy", antler_k=1.0, snowy=1.0)
    dx, ds = 912, .72
    santa_dave(p, dx, yf, ds, "shock" if t > a9 - 0.1 else "worried", t, talk=V.talk(t, "dave"), wave=1 if t > a9 - 0.1 else 0, beard=1.0)
    # labels
    if t < a8 - 0.1:
        pill(p, 540, 340, "A BRAND-NEW HOLE", prog(t, tm["newhole"] - 0.1, tm["newhole"] + 0.2), bg=WHITE, size=46)
    elif t < a9 - 0.1:
        pill(p, 540, 340, "HOLE 15!", prog(t, a8 - 0.1, a8 + 0.2), bg=YEL, size=60)
        pill(p, 540, 436, "(HOLES 1 TO 14: FILLED IN ON DAY 15)", prog(t, tm["fifteen"], tm["fifteen"] + 0.3), bg=WHITE, size=26)
    else:
        pill(p, 540, 340, "SANTA'S SACK: FOUND!", prog(t, dig + 0.3, dig + 0.6), bg=GREEN, size=50)
        pill(p, 400, 935, "CRUMBS: GUILTY", prog(t, tm["xmas"] - 0.1, tm["xmas"] + 0.2), bg=RED, fg=WHITE, size=30)
    snowfall(p, t, n=14)

@V.scene(10, 11)
def presents(p, t, L):
    """Ten o'clock: twelve frozen kids get their presents. Free."""
    tm = T()
    a10, e10 = L(10); a11, e11 = L(11)
    street(p, t)
    yf = 1150
    dx, ds = 180, .74
    santa_dave(p, dx, yf, ds, "grin", t, wave=1)
    hx, hy = wave_hand(dx, yf, ds, t, DAVE_DIMS)
    present(p, hx + 6, hy - 40, 62, 50, (90, 150, 220))
    fist(p, (hx, hy), DAVE_DIMS, ds)
    sledge(p, 380, yf, .4, t)
    sack(p, 380, yf - 34, .5, t)
    p.ell([330, yf - 150, 430, yf - 130], fill=SNOW)          # still snowy from the hole
    got = [tm["presents10"] + i * 0.25 for i in range(4)]
    cols = [(255, 120, 160), (120, 200, 140), (90, 150, 220), (250, 180, 60)]
    for i, kx in enumerate((530, 625, 720, 815)):
        coat, hc = KIDS[i]
        happy = t > got[i]
        kxx = kx + shiver(t, i, 2.5 if not happy else 0.6)
        hy2, hr2 = kid2(p, kxx, yf, .5, t, coat, hc, mood="grin" if happy else "sad", seed=i * 0.8, snowy=1.0,
                        wave=1 if happy else 0, hold=cols[i] if happy else None)
        breath(p, kxx + 8, hy2 + hr2 * .44, t, i * 0.3, 0.5, side=-1, d0=22)
        for j in range(3):   # icicles on the frozen ones
            if not happy:
                ix = kxx - 20 + j * 20
                p.poly([(ix - 5, hy2 - hr2 * .55), (ix + 5, hy2 - hr2 * .55), (ix, hy2 - hr2 * .55 + 16)], (200, 228, 250))
    sx, ss = 965, .7
    P.sue(p, sx, yf, ss, "grin", t, hold="phone", wave=1 if a11 < t < e11 + 0.2 else 0, talk=V.talk(t, "sue"))
    hat(p, "sue", sx, yf, ss, t)
    pill(p, 540, 340, "10:00 PM", prog(t, tm["ten"] - 0.15, tm["ten"] + 0.15), bg=(20, 30, 50), fg=YEL, size=52)
    if t < a11 - 0.1:
        pill(p, 640, 440, "12 FROZEN KIDS: PRESENTS!", prog(t, tm["presents10"] - 0.1, tm["presents10"] + 0.2), bg=GREEN, size=36)
    else:
        pill(p, 640, 440, "£0 SPENT", prog(t, tm["penny"] - 0.2, tm["penny"] + 0.1), bg=GREEN, size=52)
        P.money_pop(p, t, tm["spent"], "£0", x=880, y=620, colour=GREEN)
    snowfall(p, t, n=16)

@V.scene(12)
def stats(p, t, L):
    tf = at(12, "Fund") - 0.3
    P.stats_panel(p, t, tf, [("MONEY", 72.7, GREEN, "£727.00"), ("HAPPINESS", 80, YEL, "80/100"), ("HOUSE", 65, ORANGE, "65/100")])
    tu = at(12, "Fund") + 0.4
    pill(p, 540, 990, "£0 SPENT ON THE SEARCH. £273 TO GO", prog(t, tu, tu + 0.3), bg=GREEN, fg=INK, size=30)
    th = at(12, "Happiness") + 0.6
    pill(p, 540, 1085, "HAPPINESS -5: 2 HOURS IN THE COLD", prog(t, th, th + 0.3), bg=YEL, size=30)

def option_icon(p, L_, x, y, s, t):
    if L_ == "A":
        p.ell([x - 54 * s - 5, y - 40 * s - 5, x + 54 * s + 5, y + 60 * s + 5], fill=OUT)
        p.ell([x - 54 * s, y - 40 * s, x + 54 * s, y + 60 * s], fill=WHITE)
        for k in range(4):
            p.circle(x - 36 * s + k * 24 * s, y + 50 * s, 13 * s, fill=(234, 234, 240))
        p.ell([x - 30 * s, y - 34 * s, x + 30 * s, y - 4 * s], fill=SANTA_R)
        pill(p, x, y - 62 * s, "-£15", 1.0, bg=RED, fg=WHITE, size=int(24 * s))
    elif L_ == "B":
        for k, (ox, oy) in enumerate([(-34, 20), (0, 0), (34, 20), (-16, 48), (20, 50)]):
            p.circle(x + ox * s, y + oy * s, 26 * s, fill=OUT)
            p.circle(x + ox * s, y + oy * s, 22 * s, fill=COTTON)
        pill(p, x, y - 52 * s, "FREE?", 1.0, bg=GREEN, fg=INK, size=int(24 * s))
    else:
        antlers(p, x, y + 70 * s, 0.7 * s, 1.0)
        pill(p, x, y + 64 * s, "+£50", 1.0, bg=GREEN, fg=INK, size=int(24 * s))

@V.scene(13)
def vote(p, t, L):
    a13, e13 = L(13)
    tA, tB, tC = a13, at(13, "B:"), at(13, "Or C")
    top = 306
    k = eback(prog(t, a13 - 0.1, a13 + 0.3))
    if k > 0:
        p.rr([540 - 470 * k, top, 540 + 470 * k, top + 150], 36, fill=(20, 30, 50))
        if k > 0.9:
            p.text((540, top + 75), "SANTA'S BEARD: WHAT NOW?", f2("anton", 60), WHITE)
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
    th = at(13, "if he behaves")
    pill(p, 540, 1112, "THE JAR STILL NEEDS £273", prog(t, th, th + 0.3), bg=RED, fg=WHITE, size=32)

@V.scene(14, 17)
def pitches(p, t, L):
    tm = T()
    a14, e14 = L(14); a15, e15 = L(15); a16, e16 = L(16); a17, e17 = L(17)
    room(p, t, minute=12 + prog(t, a14, e17) * 4)
    yf = 1150
    # Sue (team A) and her spreadsheet
    sx, ss = 140, .76
    P.sue(p, sx, yf, ss, "grin", t, hold="phone", wave=1 if a14 < t < e14 + 0.2 else 0, talk=V.talk(t, "sue"))
    # Santa Dad (team B), sticking on cotton wool, one ball at a time
    dx, ds = 345, .76
    cot = prog(t, tm["cotton"] - 0.2, tm["wrong"])
    santa_dave(p, dx, yf, ds, "grin" if t < e15 + 0.2 else "happy", t, talk=V.talk(t, "dave"), wave=1 if a15 < t < e15 + 0.2 else 0,
               beard=0.0, cotton=cot)
    # Ellie (team B), filming
    ex, es = 560, .74
    P.ellie(p, ex, yf, es, "grin" if a16 < t < e16 + 0.3 else "neutral", t, hold="phone", talk=V.talk(t, "ellie"))
    # Alfie (team C) and the kanga-deer
    ax, as_ = 750, .7 * .95
    P.alfie(p, ax, yf, as_, "grin", t, wave=1 if a17 < t < e17 + 0.3 else 0, talk=V.talk(t, "alfie"))
    alarm_t = tm["crumbs17"] + 0.3
    alarm = prog(t, alarm_t, alarm_t + 0.15)
    kanga_deer(p, 905, yf, .45, t, hop=hop_y(t, 34, 6.0) if a17 < t < alarm_t else 0, mood="happy", alarm=alarm)
    # labels
    if a14 - 0.1 < t < e14 + 0.3:
        pill(p, 200, 340, "TEAM A!", prog(t, a14, a14 + 0.3), bg=P.OPT_COLS["A"], size=48)
        spreadsheet(p, 330, 520, 1.0, prog(t, tm["spread"] - 0.4, tm["spread"] - 0.1))
    if a15 - 0.1 < t < e15 + 0.3:
        pill(p, 380, 340, "TEAM B!", prog(t, a15, a15 + 0.3), bg=P.OPT_COLS["B"], size=48)
        pill(p, 400, 436, "WHAT COULD GO WRONG?", prog(t, tm["wrong"] - 0.2, tm["wrong"] + 0.1), bg=WHITE, size=32)
    if a16 - 0.1 < t < e16 + 0.3:
        pill(p, 560, 340, "TEAM B, TOO!", prog(t, a16, a16 + 0.3), bg=P.OPT_COLS["B"], size=46)
        lh = left_hand(ex, yf, es, t, ELLIE_DIMS)
        if t > tm["falls"] - 0.2:
            rec_badge(p, lh[0], lh[1] - 110, t)
    if a17 - 0.1 < t:
        pill(p, 760, 340, "TEAM C!", prog(t, a17, a17 + 0.3), bg=P.OPT_COLS["C"], size=48)
        if alarm > 0:
            pill(p, 600, 610, "GARDEN CENTRE CAFÉ: 300 MINCE PIES", prog(t, alarm_t - 0.1, alarm_t + 0.2), bg=WHITE, size=30)
            mince_pie(p, 955, 690, 0.9 * eback(prog(t, alarm_t, alarm_t + 0.3)) + 0.01)
            p.text((978, yf - 190), "!", f2("anton", 90), RED)

@V.scene(18)
def final(p, t, L):
    a18, _ = L(18)
    room(p, t, minute=17)
    tcr, td = at(18, "or Crumbs") - 0.1, at(18, "Day twenty") - 0.15
    xs, yf2, sc = (165, 360, 555, 750), 1150, 0.7
    P.sue(p, xs[1], yf2, sc, "grin", t)
    santa_dave(p, xs[0], yf2, sc, "grin", t, beard=0.0)
    P.ellie(p, xs[2], yf2, sc * .95, "neutral", t, hold="phone")
    P.alfie(p, xs[3], yf2, sc * .95, "grin", t, wave=1)
    hx, hy = wave_hand(xs[3], yf2, sc * .95, t, ALFIE_DIMS)
    fist(p, (hx, hy), ALFIE_DIMS, sc * .95)
    kanga_deer(p, 940, yf2, 0.38, t, hop=hop_y(t, 30 if t > tcr else 8, 6.0))
    beard_clump(p, *crumbs_mouth(940, yf2, 0.38, hop_y(t, 30 if t > tcr else 8, 6.0)), 0.3, t)
    hdr = "COMMENT A, B OR C!" if t < tcr else ("OR CRUMBS CHOOSES" if t < td else "DAY 24 TOMORROW")
    choice_rows(p, t, [a18 - 0.1, a18, a18 + 0.15, a18 + 0.3], hdr, hdr_bg=WHITE if t < tcr else (RED if t < td else YEL),
                hdr_fg=INK if t >= td or t < tcr else WHITE, top=340)

if __name__ == "__main__":
    V.main()
