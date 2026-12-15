import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P

DAY = 20
FUND_BEFORE = 631.00
FUND = 667.00         # nobody voted, so Crumbs chose C: kanga-dog sledge rides, 18 rides x £2 = +£36 (631 -> 667)
VOTES = {"A": 0, "B": 0, "C": 0}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "The Pennys' boiler just died. In the snow.", "The Pennys' *boiler* just *died.* In the *snow.*"),
    ("alfie", "Mum! I can see my breath! Indoors!", "Mum! I can see my *breath!* *Indoors!*"),
    ("sue", "The engineer wants a hundred and twenty pounds. Tonight.", "The *engineer* wants *£120*. *Tonight.*"),
    ("narrator", "You pick what happens. Follow, so you never miss a vote.", "*You* pick what happens. *Follow*, so you never miss a *vote*."),
    ("narrator", "But first: nobody voted, so Crumbs chose C. His own sledge rides!", "But first: *nobody voted*, so *Crumbs* chose *C*. His own *sledge rides!*"),
    ("alfie", "Kanga-dog sledge rides! Two pounds a go!", "*Kanga-dog* sledge rides! *£2 a go!*"),
    ("sue", "Eighteen rides! That's thirty-six pounds!", "*18 rides!* That's *£36!*"),
    ("narrator", "Then Crumbs saw a cat.", "Then *Crumbs* saw a *cat.*"),
    ("dave", "Crumbs! Stop! Stop!", "*Crumbs!* *Stop!* *Stop!*"),
    ("narrator", "Straight into the snowman contest.", "Straight into the *snowman contest.*"),
    ("ellie", "Dad's a snowman.", "Dad's a *snowman.*"),
    ("narrator", "Bev, the judge, gave him second place. The twins finally came first!", "*Bev*, the judge, gave him *2nd place*. The *twins* finally came *first!*"),
    ("dave", "Second? I want a recount!", "*Second?* I want a *recount!*"),
    ("narrator", "Fund: six hundred and sixty-seven pounds. Happiness: eighty-five out of a hundred. House: sixty-five.", "Fund: *£667*. Happiness: *85/100*. House: *65/100*."),
    ("narrator", "A: an engineer tonight, a hundred and twenty pounds. B: wait till Monday. Sixty pounds, and a freezing weekend. Or C: Ellie's manual says it might be a frozen pipe outside. Free, if she's right.", "*A*: an *engineer tonight*, *£120*. *B*: *wait till Monday*. *£60*, and a *freezing weekend*. Or *C*: Ellie's *manual* says it might be a *frozen pipe* outside. *Free*, if she's *right*."),
    ("sue", "Pick A! I can't feel my spreadsheet!", "Pick *A!* I can't feel my *spreadsheet!*"),
    ("dave", "Let me look. It's basically a washing machine.", "Let me look. It's basically a *washing machine.*"),
    ("ellie", "Page one says: don't let Dad touch it. Pick C.", "*Page one* says: *don't let Dad touch it.* Pick *C*."),
    ("dave", "Pick B. I've got three vests on.", "Pick *B*. I've got *three vests* on."),
    ("alfie", "Can we just go to Australia now?", "Can we just go to *Australia* now?"),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day twenty-one, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 21*, tomorrow."),
]

V = Video(
    "pennys-ep20", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
)

OUT = P.OUT
ROO = (176, 112, 64)          # kangaroo costume brown
ROO_IN = (236, 176, 150)
SILVER = (196, 202, 212)
GOLD = (255, 200, 60)
MONEY_G = (40, 150, 90)
ELLIE_P = (128, 92, 200)
SNOW = (246, 249, 253)
SNOW_S = (208, 222, 240)      # snow in shadow
SNOW_D = (184, 202, 226)
WOOD = (170, 112, 66)
BOILER_W = (240, 242, 246)
COPPER = (206, 126, 72)
FROST = (232, 244, 255)
CAT = (128, 132, 146)
BEV_JUMPER, BEV_TROUSERS, BEV_BOOTS = (92, 140, 74), (112, 86, 62), (52, 96, 62)
BEV_HAT, BEV_HAIR = (240, 130, 50), (196, 196, 204)
KID_COATS = [((230, 90, 90), (255, 220, 90)), ((90, 150, 230), (240, 240, 250)), ((250, 180, 60), (120, 90, 200)),
             ((120, 200, 140), (255, 120, 160)), ((200, 110, 220), (255, 230, 120))]

OPTIONS = [("A", "Engineer tonight", "-£120, WARM TONIGHT"),
           ("B", "Wait till Monday", "-£60, A FREEZING WEEKEND"),
           ("C", "Ellie's manual", "FREE, IF IT'S A FROZEN PIPE")]
MINI = [("A", "ENGINEER TONIGHT", "-£120"),
        ("B", "WAIT TILL MONDAY", "-£60, FREEZING"),
        ("C", "ELLIE'S MANUAL", "FREE, IF RIGHT")]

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
SUE_DIMS = (200, 220, 150)
ELLIE_DIMS = (170, 200, 160)

def breathe(t):
    return 1 + 0.012 * math.sin(t * 2.4)

def wave_hand(x, yf, s, t, dims):
    tw, th, lh = dims[0] * s, dims[1] * s * breathe(t), dims[2] * s
    top = yf - lh - th
    aw = tw * .18
    r0 = (x + tw / 2 - aw * .7, top + aw * .9)
    ang = -1.05 + 0.3 * math.sin(t * 9)
    return r0[0] + math.cos(ang) * th * .75, r0[1] + math.sin(ang) * th * .75

def rest_hand(x, yf, s, t, dims):
    tw, th, lh = dims[0] * s, dims[1] * s * breathe(t), dims[2] * s
    top = yf - lh - th
    aw = tw * .18
    return x + tw / 2 + aw * .55, top + th * .8

def left_hand(x, yf, s, t, dims):
    tw, th, lh = dims[0] * s, dims[1] * s * breathe(t), dims[2] * s
    top = yf - lh - th
    aw = tw * .18
    return x - tw / 2 - aw * .55, top + th * .8

def fist(p, xy, dims, s):
    P.ocircle(p, xy[0], xy[1], dims[0] * s * .18 * .6, P.SKIN, ow=4, shaded=False)

def hop_y(t, amp=60, speed=6.0):
    return abs(math.sin(t * speed)) * amp

def shiver(t, seed=0.0, amp=2.5):
    return amp * math.sin(t * 47 + seed * 3.1)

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
    """A woolly bobble hat (the family wear them indoors too: the heating's off)."""
    hx, hy, hr = heads(who, x, yf, s, t)
    col, bob_c = HATS[who]
    hat_at(p, hx, hy - hr * HAT_LIFT[who], hr, col, bob_c, 1.1 if who != "sue" else 1.2, snowy)

def breath(p, x, y, t, phase=0.0, big=1.0, side=1, d0=60):
    """Little clouds of breath: it's cold enough indoors to see them."""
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

def collar_pt(x, yf, s, hop=0.0):
    return x - 92 * s, yf - hop - 132 * s

def blanket(p, x, yf, s, t):
    """A tartan blanket over Crumbs' back (no heating)."""
    y = yf
    p.rr([x - 96 * s - 4, y - 176 * s - 4, x + 132 * s + 4, y - 58 * s + 4], 30 * s, fill=OUT)
    p.rr([x - 96 * s, y - 176 * s, x + 132 * s, y - 58 * s], 26 * s, fill=(196, 64, 70))
    for k in range(4):
        xx = x - 70 * s + k * 52 * s
        p.rect([xx, y - 174 * s, xx + 10 * s, y - 60 * s], fill=(150, 44, 52))
    for k in range(2):
        yy = y - 150 * s + k * 46 * s
        p.rect([x - 94 * s, yy, x + 130 * s, yy + 9 * s], fill=(240, 200, 80))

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

def snow_street(p, t, ground=900):
    """The Pennys' street, snowed in: snowy roofs, lit windows, white pavement."""
    sky(p, (176, 192, 214), (222, 230, 242), 300, ground)
    for i, (cx, num, col) in enumerate(STREET):
        w = 216
        x0, x1 = cx - w / 2, cx + w / 2
        p.poly([(x0 - 14, 606), (cx, 486), (x1 + 14, 606)], OUT)
        p.poly([(x0 - 6, 600), (cx, 496), (x1 + 6, 600)], (150, 92, 82))
        p.poly([(x0 - 16, 604), (cx, 480), (x1 + 16, 604), (x1 - 6, 590), (cx, 506), (x0 + 6, 590)], OUT)
        p.poly([(x0 - 10, 598), (cx, 486), (x1 + 10, 598), (x1 - 8, 586), (cx, 512), (x0 + 8, 586)], SNOW)
        for k in range(4):
            ix = x0 + 20 + k * 58
            p.poly([(ix - 6, 604), (ix + 6, 604), (ix, 604 + 18 + (k % 2) * 10)], (220, 236, 250))
        p.rect([x0, 604, x1, ground], fill=col)
        p.rect([x1 - 8, 604, x1, ground], fill=shade(col, .85))
        for wx in (x0 + 24, x1 - 84):
            p.rr([wx - 4, 626, wx + 64, 704], 6, fill=OUT)
            p.rect([wx, 630, wx + 60, 700], fill=(255, 226, 150))
            p.rect([wx + 28, 630, wx + 32, 700], fill=OUT)
            p.rr([wx - 6, 700, wx + 66, 712], 4, fill=SNOW)
        p.rr([x0 + 18, 786, cx - 46, 852], 6, fill=OUT)
        p.rect([x0 + 22, 790, cx - 50, 848], fill=(255, 226, 150))
        p.rr([cx - 36, 772, cx + 36, ground], 8, fill=OUT)
        p.rr([cx - 32, 776, cx + 32, ground], 6, fill=shade(col, .6))
        p.circle(cx + 20, 842, 5, fill=YEL)
        p.rr([cx - 28, 728, cx + 28, 762], 8, fill=(236, 230, 216))
        p.text((cx, 746), num, f2("anton", 28), INK)
    p.rect([0, ground - 14, 1080, 1170], fill=SNOW)
    with p.flat():
        for i, (x, w) in enumerate([(120, 260), (430, 300), (760, 280), (1000, 240)]):
            p.ell([x - w / 2, ground - 40, x + w / 2, ground + 10], fill=SNOW)
        for i in range(6):
            x = (i * 211 + 60) % 1080
            p.ell([x - 120, 1030 + (i % 3) * 40, x + 120, 1060 + (i % 3) * 40], fill=SNOW_S)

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

# ---------------- Day 20: the cold kitchen and the dead boiler ----------------
def boiler(p, cx, top, t, dead=1.0, shake=0.0):
    """A white wall-mounted boiler: a little flame on the display, or a flashing ERR once it's died."""
    dx = shake * 7 * math.sin(t * 55)
    x0, x1 = cx - 135 + dx, cx + 135 + dx
    y0, y1 = top, top + 320
    for px in (cx - 90, cx - 40, cx + 30, cx + 90):
        p.rect([px - 10, y1 - 10, px + 10, 1010], fill=OUT)
        p.rect([px - 5, y1 - 10, px + 5, 1010], fill=COPPER)
    P.orr(p, [x0, y0, x1, y1], 26, BOILER_W, ow=6, shade_side="r")
    for k in range(4):
        p.rr([x0 + 50, y0 + 40 + k * 26, x1 - 50, y0 + 50 + k * 26], 5, fill=(204, 210, 220))
    p.rr([x0 + 24, y1 - 104, x1 - 24, y1 - 24], 16, fill=(60, 66, 80))
    p.rr([cx - 84 + dx, y1 - 92, cx + 30 + dx, y1 - 36], 8, fill=(18, 24, 32))
    if dead < 0.5:
        fl = 1 + 0.25 * math.sin(t * 31)
        fx, fy = cx - 27 + dx, y1 - 60
        p.poly([(fx, fy - 22 * fl), (fx + 13, fy + 4), (fx, fy + 16), (fx - 13, fy + 4)], ORANGE)
        p.poly([(fx, fy - 8 * fl), (fx + 6, fy + 6), (fx, fy + 12), (fx - 6, fy + 6)], YEL)
    elif t < 2.2 or (t * 2.2) % 1 < 0.62:
        p.text((cx - 27 + dx, y1 - 63), "ERR", f2("anton", 40), RED)
    for kx in (cx + 62, cx + 100):
        P.ocircle(p, kx + dx, y1 - 64, 14, (180, 186, 196), ow=3, shaded=False)
    p.text((cx + dx, y0 + 170), "BOILER", f2("dm", 30), (150, 156, 168))

def steam_puff(p, t, t0, x, y):
    """A sad little puff out of the boiler as it dies."""
    for j in range(5):
        q = prog(t, t0 + j * 0.06, t0 + 0.9 + j * 0.06)
        if 0 < q < 1:
            r = 16 + 40 * q
            p.circle(x + 30 * j * q + 20 * math.sin(j), y - 110 * q - j * 8, r * (1 - 0.3 * q), fill=mix((250, 252, 255), (214, 222, 232), q))

def frost_corners(p, x0, y0, x1, y1, k):
    """Frost creeping in from the window's corners (kept inside the glass)."""
    if k <= 0: return
    for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        sx = 1 if cx == x0 else -1
        sy = 1 if cy == y0 else -1
        for (ox, oy, r) in [(0, 0, 34), (52, 6, 22), (8, 52, 22), (84, 4, 13), (4, 84, 13)]:
            rr_ = r * k
            p.circle(cx + sx * (ox * k + rr_), cy + sy * (oy * k + rr_), rr_, fill=FROST)
        for j in range(3):
            sparkle(p, cx + sx * (24 + 26 * j) * k, cy + sy * (54 - 18 * j) * k, 7 * k, fill=WHITE)

def cold_kitchen(p, t, frost=1.0, dead=1.0, shake=0.0, thermo=None):
    """The Pennys' kitchen with the heating off: frosty window, icicles on the radiator, the boiler on the wall."""
    p.rect([0, 300, 1080, 1010], fill=(206, 214, 220))
    for yy in range(700, 1010, 60):
        for xx in range(0, 1080, 60):
            p.rect([xx + 2, yy + 2, xx + 58, yy + 58], fill=(196, 212, 226) if (xx // 60 + yy // 60) % 2 else (224, 234, 242))
    # window: snowy evening outside
    wx0, wy0, wx1, wy1 = 80, 350, 400, 640
    p.rr([wx0 - 10, wy0 - 10, wx1 + 10, wy1 + 10], 14, fill=OUT)
    sky(p, (52, 66, 112), (120, 132, 178), wy0, wy1, wx0, wx1)
    for i, (rx, rh) in enumerate([(140, 560), (250, 580), (350, 555)]):
        p.poly([(rx - 70, 640), (rx - 70, rh + 20), (rx, rh - 20), (rx + 70, rh + 20), (rx + 70, 640)], (70, 76, 110))
        p.poly([(rx - 74, rh + 22), (rx, rh - 24), (rx + 74, rh + 22), (rx + 60, rh + 24), (rx, rh - 6), (rx - 60, rh + 24)], SNOW)
        p.rect([rx - 20, rh + 40, rx + 4, rh + 64], fill=(255, 220, 140))
    p.rect([wx0, 616, wx1, wy1], fill=SNOW)
    snowfall(p, t, wy0, wy1 - 10, 18, wx0 + 10, wx1 - 10)
    p.rect([236, wy0, 244, wy1], fill=(236, 230, 216)); p.rect([wx0, 490, wx1, 498], fill=(236, 230, 216))
    frost_corners(p, wx0, wy0, wx1, wy1, frost)
    p.rr([wx0 - 24, wy1 + 6, wx1 + 24, wy1 + 24], 6, fill=(236, 230, 216))
    # radiator under the window, with icicles
    P.orr(p, [100, 760, 380, 900], 14, (236, 238, 242), ow=4)
    for k in range(7):
        xx = 124 + k * 38
        p.rr([xx, 770, xx + 22, 890], 10, fill=(214, 220, 230))
    for k in range(6):
        ix = 132 + k * 44
        p.poly([(ix - 7, 900), (ix + 7, 900), (ix, 900 + 24 + (k % 3) * 9)], (200, 228, 250))
    # thermometer
    if thermo is not None:
        tx = 560
        p.rr([tx - 18, 370, tx + 18, 570], 18, fill=OUT)
        p.rr([tx - 12, 376, tx + 12, 566], 12, fill=WHITE)
        lvl = clamp(thermo)
        p.rr([tx - 7, 560 - 170 * lvl, tx + 7, 566], 7, fill=RED)
        P.ocircle(p, tx, 584, 26, RED, ow=5, shaded=False)
        deg = int(round(9 + 12 * lvl))
        p.text((tx - 76, 470), f"{deg}°C", f2("anton", 46), (40, 70, 140) if deg < 15 else INK)
    boiler(p, 800, 360, t, dead, shake)
    p.rect([0, 1010, 1080, 1170], fill=(150, 110, 80))
    for y in (1060, 1110):
        p.line([(0, y), (1080, y)], (166, 124, 92), 4)

def kid_seated(p, x, yd, s, t, coat, hat_c, wave=1.0, seed=0.0):
    """A generic kid in a puffy coat and bobble hat, sitting on the sledge, arms up (wheee)."""
    tw, th = 150 * s, 120 * s
    top = yd - th
    aw = tw * .2
    for sx in (-1, 1):
        a0 = (x + sx * (tw / 2 - aw * .6), top + aw)
        ang = -1.9 if sx < 0 else -1.2
        ang += 0.25 * math.sin(t * 8 + seed + sx) * wave
        a1 = (a0[0] + math.cos(ang) * 95 * s, a0[1] + math.sin(ang) * 95 * s)
        P.oline(p, a0, a1, coat, aw, ow=4)
        P.ocircle(p, a1[0], a1[1], aw * .55, hat_c, ow=3, shaded=False)   # mittens
    P.orr(p, [x - tw / 2, top, x + tw / 2, yd], tw * .35, coat, ow=4, shade_side="r")
    p.rr([x - tw * .42, top + 6 * s, x + tw * .42, top + 26 * s], 10 * s, fill=hat_c)   # scarf
    hr = 54 * s
    hy = top - hr * .7
    P._head(p, x, hy, hr, "grin", t, seed)
    hat_at(p, x, hy - hr * .15, hr, hat_c, WHITE, 1.1)

def dave_seated(p, x, yd, s, mood, t, talk=0.0, arms=1.0, snowy=0.0):
    """Dave sitting on the sledge: shirt, overall bib, arms up in a panic, navy bobble hat."""
    blue = (64, 96, 160); shirt = (225, 225, 215)
    tw, th = 250 * s, 190 * s
    top = yd - th
    aw = tw * .18
    for sx in (-1, 1):
        a0 = (x + sx * (tw / 2 - aw * .7), top + aw * .9)
        flail = 0.25 * math.sin(t * 14 + sx)
        ang = (-math.pi / 2 - sx * 0.55 + flail) * arms + (math.pi / 2 - sx * 0.2) * (1 - arms)
        a1 = (a0[0] + math.cos(ang) * 150 * s, a0[1] + math.sin(ang) * 150 * s)
        P.oline(p, a0, a1, shirt, aw, ow=4)
        P.ocircle(p, a1[0], a1[1], aw * .6, P.SKIN, ow=4, shaded=False)
    P.orr(p, [x - tw / 2, top, x + tw / 2, yd], tw * .3, shirt, ow=5, shade_side="r")
    p.rr([x - 95 * s - 5, top + 50 * s - 5, x + 95 * s + 5, yd + 5], 30 * s, fill=OUT)
    p.rr([x - 95 * s, top + 50 * s, x + 95 * s, yd], 26 * s, fill=blue)
    for sx in (-1, 1):
        p.rr([x + sx * 70 * s - 13 * s, top - 2, x + sx * 70 * s + 13 * s, top + 60 * s], 8 * s, fill=blue)
        p.circle(x + sx * 70 * s, top + 60 * s, 9 * s, fill=YEL)
    hr = 92 * s
    hy = top - hr * .82 + math.sin(t * 2.0) * 4 * s
    for sx in (-1, 1):
        p.ell([x + sx * hr * .9 - hr * .2, hy - hr * .38, x + sx * hr * .9 + hr * .2, hy + hr * .32], fill=OUT)
        p.ell([x + sx * hr * .9 - hr * .16, hy - hr * .34, x + sx * hr * .9 + hr * .16, hy + hr * .28], fill=(110, 75, 50))
    P._head(p, x, hy, hr, mood, t, 0.3, ears=False, iris=(80, 110, 150), talk=talk)
    p.rr([x - hr * .4 - 3, hy + hr * .22 - 3, x + hr * .4 + 3, hy + hr * .38 + 3], hr * .1, fill=OUT)
    p.rr([x - hr * .4, hy + hr * .22, x + hr * .4, hy + hr * .38], hr * .08, fill=(110, 75, 50))
    hat_at(p, x, hy, hr, *HATS["dave"], 1.1, snowy)

def cat(p, x, y, s, t, run=0.0):
    """A grey cat (sitting on a wall, or running off to the left)."""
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

def garden_wall(p, x0, x1, top, bot):
    p.rect([x0, top, x1, bot], fill=(170, 96, 80))
    for r_, yy in enumerate(range(int(top), int(bot), 26)):
        off = 0 if r_ % 2 == 0 else 30
        for xx in range(int(x0) - 60 + off, int(x1), 60):
            p.rect([max(x0, xx + 2), yy + 2, min(x1, xx + 58), min(bot, yy + 24)], fill=(186, 108, 90))
    p.rr([x0 - 10, top - 22, x1 + 10, top + 8], 12, fill=SNOW)

def speed_lines(p, t, y0, y1, n=7, k=1.0):
    if k <= 0: return
    for i in range(n):
        y = y0 + (y1 - y0) * i / max(1, n - 1)
        x = (1200 - ((t * 2600 + i * 377) % 1500))
        p.line([(x, y), (x + 220 * k, y)], WHITE, 6)

def snow_poof(p, t, t0, x, y, big=1.0):
    """The crash: a big burst of snow."""
    q = prog(t, t0, t0 + 0.7)
    if q <= 0: return
    if q < 1:
        for j in range(14):
            a = j / 14 * math.tau + 0.3
            d = 230 * eo(q) * big
            r = (60 - 30 * q) * big
            p.circle(x + math.cos(a) * d, y + math.sin(a) * d * 0.6 - 60 * q, r, fill=mix(SNOW, SNOW_S, j % 2 * 0.5))
    g = eback(prog(t, t0, t0 + 0.35))
    p.ell([x - 200 * g * big, y - 210 * g * big, x + 200 * g * big, y + 50 * big], fill=SNOW_D)
    p.ell([x - 190 * g * big, y - 200 * g * big, x + 190 * g * big, y + 40 * big], fill=SNOW)
    p.ell([x - 120 * g * big, y - 180 * g * big, x + 20 * g * big, y - 130 * g * big], fill=WHITE)

def dizzy(p, cx, cy, t, r=70):
    for j in range(3):
        a = t * 5 + j * math.tau / 3
        star(p, cx + math.cos(a) * r, cy + math.sin(a) * r * .35, 16, YEL, a)

def snowman(p, x, yf, s, t, scarf=(90, 150, 220), tag="No. 22", tablet=True):
    """The twins' snowman: three snowballs, coal eyes, carrot nose, scarf, and (of course) a tablet."""
    def E(cx, cy, r):
        p.circle(cx, cy, r + 5, fill=SNOW_D)
        p.circle(cx, cy, r, fill=SNOW)
    E(x, yf - 110 * s, 110 * s)
    E(x, yf - 270 * s, 80 * s)
    # stick arms
    P.oline(p, (x - 70 * s, yf - 280 * s), (x - 170 * s, yf - 340 * s), (120, 80, 50), 10 * s, ow=3)
    P.oline(p, (x + 70 * s, yf - 280 * s), (x + 160 * s, yf - 250 * s), (120, 80, 50), 10 * s, ow=3)
    E(x, yf - 400 * s, 62 * s)
    p.rr([x - 74 * s, yf - 352 * s, x + 74 * s, yf - 326 * s], 12 * s, fill=scarf)
    p.rr([x + 30 * s, yf - 340 * s, x + 58 * s, yf - 270 * s], 10 * s, fill=scarf)
    for sx in (-1, 1):
        p.circle(x + sx * 22 * s, yf - 414 * s, 8 * s, fill=INK)
    p.poly([(x, yf - 400 * s), (x, yf - 384 * s), (x - 60 * s, yf - 394 * s)], ORANGE)
    for k in range(5):
        a = math.pi * (0.2 + 0.6 * k / 4)
        p.circle(x + math.cos(a) * 32 * s, yf - 400 * s + math.sin(a) * 26 * s, 4 * s, fill=INK)
    for j in range(3):
        p.circle(x, yf - 300 * s + j * 36 * s, 7 * s, fill=INK)
    if tablet:
        tx, ty = x + 166 * s, yf - 262 * s
        p.rr([tx - 34 * s, ty - 46 * s, tx + 34 * s, ty + 46 * s], 8 * s, fill=OUT)
        p.rr([tx - 28 * s, ty - 40 * s, tx + 28 * s, ty + 36 * s], 5 * s, fill=(120, 190, 255))
    if tag:
        p.rr([x - 58 * s, yf - 70 * s, x + 58 * s, yf - 30 * s], 8 * s, fill=WHITE, outline=OUT, width=3)
        p.text((x, yf - 50 * s), tag, f2("anton", int(30 * s)), INK)

def snow_dave(p, x, yf, s, t, talk=0.0, mood="shock"):
    """Dave, head to toe in snow: only his face (and moustache) shows."""
    P.dave(p, x, yf, s, mood, t, talk=talk)
    hx, hy, hr = heads("dave", x, yf, s, t)
    # a big snow body over him
    p.ell([x - 175 * s - 5, hy + hr * .75 - 5, x + 175 * s + 5, yf + 10 * s + 5], fill=SNOW_D)
    p.ell([x - 175 * s, hy + hr * .75, x + 175 * s, yf + 10 * s], fill=SNOW)
    p.ell([x - 120 * s, hy + hr * .9, x + 30 * s, hy + hr * 2.2], fill=WHITE)
    for j in range(3):
        p.circle(x - 4 * s, hy + hr * 1.6 + j * 60 * s, 9 * s, fill=(60, 64, 76))   # snow "buttons"
    # snow hat on his head
    hat_at(p, hx, hy, hr, *HATS["dave"], 1.1, 1.0)
    p.ell([hx - hr * 1.15, hy - hr * .55, hx + hr * 1.15, hy - hr * .2], fill=SNOW)
    for sx in (-1, 1):
        p.circle(hx + sx * hr * 1.0, hy + hr * .25, hr * .3, fill=SNOW)

def bev_hand(x, yf, s, t, side="l"):
    tw, th, lh = 210 * s, 220 * s * (1 + 0.012 * math.sin(t * 2.4)), 150 * s
    top = yf - lh - th
    aw = tw * .18
    if side == "l":
        return x - tw / 2 - aw * .55, top + th * .8
    return x + tw / 2 + aw * .55, top + th * .8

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

def clipboard(p, x, y, s=1.0):
    p.rr([x - 46 * s, y - 62 * s, x + 46 * s, y + 62 * s], 8 * s, fill=OUT)
    p.rr([x - 41 * s, y - 57 * s, x + 41 * s, y + 57 * s], 6 * s, fill=(176, 128, 82))
    p.rect([x - 32 * s, y - 44 * s, x + 32 * s, y + 50 * s], fill=(250, 248, 238))
    p.rr([x - 18 * s, y - 66 * s, x + 18 * s, y - 46 * s], 5 * s, fill=(190, 196, 206), outline=OUT, width=2)
    for k in range(4):
        p.line([(x - 22 * s, y - 26 * s + k * 18 * s), (x + 22 * s, y - 26 * s + k * 18 * s)], (170, 170, 180), max(2, 4 * s))

def rosette(p, cx, cy, r, k, t, label, sub, ring=(YEL, (240, 180, 50)), tails=((220, 60, 70), (70, 110, 210))):
    if k <= 0: return
    r *= eback(clamp(k))
    for sx, col in ((-1, tails[0]), (1, tails[1])):
        tail = [(cx + sx * r * .15, cy + r * .4), (cx + sx * r * .65, cy + r * 1.7), (cx + sx * r * .4, cy + r * 1.55),
                (cx + sx * r * .25, cy + r * 1.8), (cx - sx * r * .1, cy + r * .5)]
        p.poly([(x + (3 if x > cx else -3), y + 3) for x, y in tail], OUT)
        p.poly(tail, col)
    for i in range(16):
        a = i / 16 * math.tau + t * 0.4
        p.circle(cx + math.cos(a) * r * .82, cy + math.sin(a) * r * .82, r * .3 + 4, fill=OUT)
    for i in range(16):
        a = i / 16 * math.tau + t * 0.4
        p.circle(cx + math.cos(a) * r * .82, cy + math.sin(a) * r * .82, r * .3, fill=ring[i % 2])
    p.circle(cx, cy, r * .62 + 5, fill=OUT)
    p.circle(cx, cy, r * .62, fill=(255, 246, 214))
    if r > 30:
        p.text((cx, cy - r * .1), label, f2("anton", int(r * .5)), INK)
        p.text((cx, cy + r * .32), sub, f2("dm", max(8, int(r * .17))), INK)

def contest_banner(p, t, cx=540, y=380):
    p.line([(cx - 440, y - 40), (cx + 440, y - 40)], OUT, 4)
    for k in range(12):   # bunting
        x = cx - 420 + k * 76
        p.poly([(x, y - 40), (x + 40, y - 40), (x + 20, y - 10)], [RED, YEL, (90, 150, 220)][k % 3])
    p.rr([cx - 330, y, cx + 330, y + 84], 24, fill=(20, 30, 50), shadow=True)
    p.text((cx, y + 43), "SNOWMAN CONTEST · £50", f2("anton", 54), WHITE)

def confetti(p, t, t0, cx, cy, n=24):
    q = prog(t, t0, t0 + 1.6)
    if q <= 0 or q >= 1: return
    for j in range(n):
        r_ = random.Random(j)
        a = r_.uniform(-math.pi, 0)
        sp = r_.uniform(200, 420)
        x = cx + math.cos(a) * sp * q
        y = cy + math.sin(a) * sp * q + 500 * q * q
        p.rect([x - 7, y - 4, x + 7, y + 4], fill=[RED, YEL, GREEN, (90, 150, 220), (255, 120, 160)][j % 5])

def toolbox(p, cx, cy, s=1.0):
    w, h = 120 * s, 66 * s
    top = cy - h / 2
    p.line([(cx - 26 * s, top), (cx - 20 * s, top - 22 * s), (cx + 20 * s, top - 22 * s), (cx + 26 * s, top)], OUT, max(3, 9 * s))
    P.orr(p, [cx - w / 2, top, cx + w / 2, top + h], 10 * s, (214, 64, 56), ow=4, shade_side="r")
    p.rect([cx - w / 2, top + h * .34, cx + w / 2, top + h * .44], fill=(160, 44, 40))
    p.rr([cx - 14 * s, top + 4 * s, cx + 14 * s, top + 16 * s], 4 * s, fill=(200, 200, 210))

def calendar_page(p, cx, cy, s, label="MON"):
    w, h = 120 * s, 130 * s
    p.rr([cx - w / 2 - 4, cy - h / 2 - 4, cx + w / 2 + 4, cy + h / 2 + 4], 12 * s, fill=OUT)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 10 * s, fill=WHITE)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 40 * s], 10 * s, fill=RED)
    p.rect([cx - w / 2, cy - h / 2 + 24 * s, cx + w / 2, cy - h / 2 + 40 * s], fill=RED)
    p.text((cx, cy - h / 2 + 21 * s), label, f2("anton", int(28 * s)), WHITE)
    p.text((cx, cy + 22 * s), "14", f2("anton", int(60 * s)), INK)

def manual(p, x, y, s=1.0, snowflake=True):
    """An open instruction manual."""
    p.poly([(x - 110 * s, y - 50 * s), (x, y - 36 * s), (x + 110 * s, y - 50 * s), (x + 116 * s, y + 30 * s), (x, y + 42 * s), (x - 116 * s, y + 30 * s)], OUT)
    p.poly([(x - 102 * s, y - 42 * s), (x - 4 * s, y - 30 * s), (x - 4 * s, y + 32 * s), (x - 106 * s, y + 22 * s)], (250, 248, 238))
    p.poly([(x + 4 * s, y - 30 * s), (x + 102 * s, y - 42 * s), (x + 106 * s, y + 22 * s), (x + 4 * s, y + 32 * s)], (250, 248, 238))
    for k in range(3):
        p.line([(x - 88 * s, y - 20 * s + k * 16 * s), (x - 20 * s, y - 14 * s + k * 16 * s)], (170, 170, 180), max(2, 4 * s))
    if snowflake:
        for a in range(3):
            ang = a * math.pi / 3
            p.line([(x + 55 * s - math.cos(ang) * 22 * s, y - 4 * s - math.sin(ang) * 22 * s),
                    (x + 55 * s + math.cos(ang) * 22 * s, y - 4 * s + math.sin(ang) * 22 * s)], (90, 150, 220), max(2, int(5 * s)))

def manual_card(p, cx, cy, k):
    """Big close-up of page 1 of the boiler manual."""
    k = eback(clamp(k))
    if k <= 0: return
    w, h = 720 * k, 300 * k
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 26, fill=(250, 248, 238), shadow=True)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 62 * k], 26, fill=(70, 140, 196))
    if k < 0.9: return
    p.text((cx, cy - h / 2 + 32), "BOILER MANUAL  ·  PAGE 1", f2("dm", 32), WHITE)
    p.text((cx, cy + 4), "DO NOT OPEN.", f2("anton", 58), INK)
    p.text((cx, cy + 66), "ENGINEERS ONLY.", f2("anton", 58), RED)
    p.text((cx + 200, cy + 118), "(that means you, Dad)", f2("dm", 28), (128, 92, 200))

def spreadsheet_card(p, cx, cy, s, t):
    """Sue's spreadsheet on her phone, frozen solid."""
    w, h = 170 * s, 220 * s
    p.rr([cx - w / 2 - 6, cy - h / 2 - 6, cx + w / 2 + 6, cy + h / 2 + 6], 22 * s, fill=OUT)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 18 * s, fill=(236, 246, 255))
    for r_ in range(5):
        for c_ in range(3):
            x0 = cx - w / 2 + 14 * s + c_ * 48 * s
            y0 = cy - h / 2 + 22 * s + r_ * 36 * s
            p.rect([x0, y0, x0 + 42 * s, y0 + 28 * s], fill=(120, 200, 140) if c_ == 0 else (200, 220, 240))
    for k in range(5):
        ix = cx - w / 2 + 16 * s + k * 34 * s
        p.poly([(ix - 7 * s, cy + h / 2), (ix + 7 * s, cy + h / 2), (ix, cy + h / 2 + (22 + (k % 2) * 12) * s)], (200, 228, 250))
    p.ell([cx - w / 2 - 8, cy - h / 2 - 14, cx + w / 2 + 8, cy - h / 2 + 18], fill=FROST)

def vests(p, cx, cy, s):
    """Three vests, stacked."""
    for k in range(3):
        y = cy - 50 * s + k * 34 * s
        col = [(240, 240, 236), (200, 220, 240), (240, 210, 220)][k]
        pts = [(cx - 60 * s, y), (cx - 34 * s, y - 40 * s), (cx - 16 * s, y - 40 * s), (cx, y - 18 * s), (cx + 16 * s, y - 40 * s),
               (cx + 34 * s, y - 40 * s), (cx + 60 * s, y), (cx + 60 * s, y + 70 * s), (cx - 60 * s, y + 70 * s)]
        opoly(p, pts, col, 4)

def oz_bubble(p, cx, cy, r, k, t, trail):
    """Alfie's daydream: Australia, sunny and warm."""
    k = eback(clamp(k))
    if k <= 0: return
    for j, (tx, ty, tr) in enumerate(trail):
        if k > 0.3 + j * 0.15:
            p.circle(tx, ty, tr + 4, fill=OUT); p.circle(tx, ty, tr, fill=WHITE)
    R = r * k
    p.circle(cx, cy, R + 6, fill=OUT)
    p.circle(cx, cy, R, fill=WHITE)
    if k < 0.9: return
    p.circle(cx, cy, R - 16, fill=(130, 200, 250))
    p.d.chord([(cx - R + 16) * S, (cy - R + 16) * S, (cx + R - 16) * S, (cy + R - 16) * S], 20, 160, fill=(214, 120, 60))
    p.rect([cx - R * .72, cy + R * .3, cx + R * .72, cy + R * .36], fill=(214, 120, 60))
    for j in range(8):
        a = j / 8 * math.tau + t
        p.line([(cx - R * .4 + math.cos(a) * 40, cy - R * .4 + math.sin(a) * 40), (cx - R * .4 + math.cos(a) * 56, cy - R * .4 + math.sin(a) * 56)], YEL, 6)
    p.circle(cx - R * .4, cy - R * .4, 30, fill=YEL)
    # a kangaroo silhouette hopping across
    hx = cx + R * .2 + 20 * math.sin(t * 2)
    hy = cy + R * .25 - abs(math.sin(t * 5)) * 24
    p.ell([hx - 34, hy - 30, hx + 22, hy + 22], fill=(150, 70, 40))
    p.ell([hx - 54, hy - 64, hx - 22, hy - 36], fill=(150, 70, 40))
    p.ell([hx - 46, hy - 92, hx - 36, hy - 58], fill=(150, 70, 40))
    p.line([(hx + 14, hy + 6), (hx + 62, hy + 26)], (150, 70, 40), 12)
    p.ell([hx - 30, hy + 12, hx + 6, hy + 28], fill=(150, 70, 40))

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    pill(p, 850, 192, "NO HEATING: £333 TO GO", 1.0, bg=(90, 150, 220), fg=WHITE, size=24)

# ---------------- timings ----------------
def T():
    return dict(
        died=at(0, "died"),
        snow=at(0, "snow"),
        breath=at(1, "breath"),
        indoors=at(1, "Indoors"),
        eng=at(2, "engineer"),
        pounds=at(2, "a hundred"),
        tonight=at(2, "Tonight"),
        pick=at(3, "You pick"),
        follow=at(3, "Follow") - 0.4,
        nobody=at(4, "nobody"),
        c=at(4, "chose C") + 0.4,
        own=at(4, "His own"),
        two=at(5, "Two pounds"),
        n18=at(6, "Eighteen"),
        n36=at(6, "thirty-six"),
        cat=at(7, "cat"),
        stop=at(8, "Stop"),
        contest=at(9, "snowman"),
        second=at(11, "second place"),
        twins=at(11, "The twins"),
        first=at(11, "first!"),
        recount=at(12, "recount"),
        sheet=at(15, "spreadsheet"),
        washer=at(16, "washing machine"),
        touch=at(17, "don't let Dad"),
        pickc=at(17, "Pick C"),
        vests=at(18, "three vests"),
        oz=at(19, "Australia"),
    )

@V.sounds
def sounds(L):
    tm = T()
    out = [(0.02, "thud"), (0.62, "thud"), (0.7, "boing"), (tm["snow"], "whoosh")]
    out += [(tm["breath"], "pop"), (tm["indoors"], "pop"), (tm["pounds"], "cash"), (tm["tonight"], "thud")]
    out += [(tm["pick"], "pop"), (L(3)[0] + 0.15, "pop"), (L(3)[0] + 0.3, "pop"), (L(3)[0] + 0.45, "pop"), (tm["follow"], "ding")]
    out += [(L(4)[0] + 0.3, "pop"), (tm["nobody"], "thud"), (tm["c"] - 0.6, "boing"), (tm["c"] - 0.3, "boing"), (tm["c"], "ding")]
    out += [(L(5)[0] + 0.1, "ding"), (tm["two"], "cash"), (tm["n18"], "pop"), (tm["n36"], "cash")]
    out += [(tm["cat"], "boing"), (L(8)[0], "whoosh"), (tm["stop"], "boing"), (tm["contest"] + 0.1, "thud")]
    out += [(L(10)[0] + 0.1, "pop"), (tm["second"], "ding"), (tm["twins"], "cash"), (tm["first"], "ding"), (tm["recount"], "boing")]
    out += [(at(13, "Fund"), "ding"), (at(13, "Happiness") + 0.6, "pop"), (at(13, "House"), "pop")]
    out += [(L(14)[0] + 0.05, "pop"), (at(14, "B:"), "pop"), (at(14, "Or C"), "pop"), (at(14, "Free"), "ding")]
    out += [(L(15)[0] + 0.05, "ding"), (tm["sheet"], "pop"), (tm["washer"], "pop"), (tm["touch"], "thud"), (tm["pickc"], "ding")]
    out += [(L(18)[0] + 0.05, "ding"), (tm["vests"], "pop"), (tm["oz"], "boing")]
    out += [(L(20)[0] + 0.1, "pop"), (at(20, "or Crumbs"), "boing"), (at(20, "Day twenty"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0, 3)
def hook(p, t, L):
    """Cold open on the problem, already moving: the boiler dies, the house freezes."""
    tm = T()
    a1, e1 = L(1); a2, e2 = L(2); a3, e3 = L(3)
    dead = 1.0 if t > 0.62 else 0.0
    cold_kitchen(p, t, frost=eo(prog(t, 0.3, 3.4)), dead=dead, shake=1 - prog(t, 0.0, 0.7),
                 thermo=1 - eo(prog(t, 0.7, 3.0)))
    steam_puff(p, t, 0.62, 930, 380)
    yf = 1150
    # Crumbs (kanga-dog) under a blanket by the boiler pipes
    cx_, cs_ = 880, 0.5
    kanga_crumbs(p, cx_, yf, cs_, t, hop=0, mood="sad")
    blanket(p, cx_, yf, cs_, t)
    hx, hy = cx_ - 110 * cs_, yf - 190 * cs_
    breath(p, hx - 30, hy + 20, t, 0.5, 0.6, side=-1, d0=30)
    # Alfie and Sue, shivering in bobble hats indoors
    ax, as_ = 230 + shiver(t, 1), 0.95
    P.alfie(p, ax, yf, as_, "shock" if t < e1 + 0.3 else "worried", t, wave=1 if a1 < t < e1 else 0, talk=V.talk(t, "alfie"))
    hat(p, "alfie", ax, yf, as_, t)
    if a1 < t < e1:
        hx2, hy2 = wave_hand(ax, yf, as_, t, ALFIE_DIMS)
        fist(p, (hx2, hy2), ALFIE_DIMS, as_)
    mx, my = mouth("alfie", ax, yf, as_, t)
    breath(p, mx + 10, my, t, 0.0, 1.5 if a1 < t < e1 + 0.4 else 0.8)
    sx, ss = 530 + shiver(t, 2), 0.9
    P.sue(p, sx, yf, ss, "shock" if t < a2 else "worried", t, hold="phone", talk=V.talk(t, "sue"))
    hat(p, "sue", sx, yf, ss, t)
    mx, my = mouth("sue", sx, yf, ss, t)
    breath(p, mx + 10, my, t, 0.3, 0.9)
    if t > 0.7:
        pill(p, 800, 742, "BOILER: DEAD", prog(t, 0.7, 1.0), bg=RED, fg=WHITE, size=40)
    if a2 - 0.1 < t < a3 + 0.3:
        pill(p, 540, 330, "ENGINEER: £120 TONIGHT", prog(t, tm["pounds"] - 0.2, tm["pounds"] + 0.1) * (1 - prog(t, a3, a3 + 0.3)), bg=RED, fg=WHITE, size=46)
    fol = t >= tm["follow"]
    if t > a3 - 0.15:
        choice_rows(p, t, [a3 - 0.15, a3, a3 + 0.15, a3 + 0.3], "FOLLOW SO YOU NEVER MISS A VOTE" if fol else "YOU PICK WHAT HAPPENS",
                    hdr_bg=YEL if fol else (20, 30, 50), hdr_fg=INK if fol else YEL, size=44 if fol else 50)

@V.scene(4)
def result(p, t, L):
    tm = T()
    a4, e4 = L(4)
    p.text((540, 362), "NOBODY VOTED...", f2("anton", 80), YEL)
    pill(p, 540, 442, "SO CRUMBS CHOSE", prog(t, tm["nobody"] + 0.5, tm["nobody"] + 0.8), bg=WHITE, size=40)
    cards = [("A", 220), ("B", 540), ("C", 860)]
    sat = prog(t, tm["c"] - 1.0, tm["c"])
    for i, (L_, x) in enumerate(cards):
        q = eback(prog(t, a4 + 0.1 + i * 0.15, a4 + 0.4 + i * 0.15))
        if q <= 0: continue
        on = L_ == "C" and t > tm["c"]
        lift = 16 * eback(prog(t, tm["c"], tm["c"] + 0.3)) if L_ == "C" else 0
        y = 800 - lift
        p.rr([x - 135 * q, y - 120 * q, x + 135 * q, y + 120 * q], 30, fill=P.OPT_COLS[L_], outline=WHITE if on else None, width=8, shadow=True)
        if q > 0.9:
            p.text((x, y - 30), L_, f2("anton", 120), INK)
    labels = ["DIG OUT CARS", "SNOW KANGAROO", "SLEDGE RIDES"]
    for i, (L_, x) in enumerate(cards):
        q = prog(t, a4 + 0.5 + i * 0.15, a4 + 0.8 + i * 0.15)
        if q > 0:
            p.text((x, 885), labels[i], f2("dm", 30), INK)
    # Crumbs the kanga-dog hops in from the left, over A and B, and lands on C
    cx = lerp(-120, 895, eio(sat)) if t < tm["c"] else 895
    hop = (70 * abs(math.sin(math.pi * 3 * sat)) if sat < 1 else hop_y(t, 8, 3.0))
    kanga_crumbs(p, cx, 685 - (16 * eback(prog(t, tm["c"], tm["c"] + 0.3)) if t > tm["c"] else 0), 0.45, t, hop=hop, snowy=1.0)
    pill(p, 540, 985, "CRUMBS CHOSE C: HIS OWN SLEDGE RIDES", prog(t, tm["c"] + 0.1, tm["c"] + 0.4), bg=P.OPT_COLS["C"], size=36)
    if t > tm["own"] + 0.6:
        pill(p, 540, 1090, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, tm["own"] + 0.6, tm["own"] + 0.9), bg=WHITE, size=28)
    for j, (sx, sy) in enumerate([(160, 370), (920, 370)]):
        sparkle(p, sx, sy, 14 + 6 * math.sin(t * 5 + j * 1.7), fill=YEL)

@V.scene(5, 6)
def rides(p, t, L):
    tm = T()
    a5, e5 = L(5); a6, e6 = L(6)
    yf = 1150
    snow_street(p, t)
    # sign stuck in the snow
    p.rect([164, 560, 176, 900], fill=OUT)
    p.rr([40, 470, 300, 600], 18, fill=OUT)
    p.rr([46, 476, 294, 594], 14, fill=WOOD)
    p.text((170, 512), "KANGA-DOG", f2("anton", 38), WHITE)
    p.text((170, 560), "SLEDGE £2", f2("anton", 38), YEL)
    # Alfie at the sign, Sue counting
    ax, as_ = 170, 0.92
    P.alfie(p, ax, yf - 60, as_, "grin", t, wave=1, talk=V.talk(t, "alfie"))
    hat(p, "alfie", ax, yf - 60, as_, t)
    hx, hy = wave_hand(ax, yf - 60, as_, t, ALFIE_DIMS)
    fist(p, (hx, hy), ALFIE_DIMS, as_)
    sx2, ss = 910, 0.86
    P.sue(p, sx2, yf - 60, ss, "grin", t, hold="phone", wave=1 if t > tm["n36"] else 0, talk=V.talk(t, "sue"))
    hat(p, "sue", sx2, yf - 60, ss, t)
    # the sledge goes past in front, again and again, a new kid each time (Crumbs pulls it to the left)
    period = 1.7
    k_ = (t - (a5 - 0.5)) / period
    n_pass = int(math.floor(k_))
    q = k_ - n_pass
    sx_ = 1450 - 1900 * q
    ys = 1150
    coat, hc = KID_COATS[n_pass % len(KID_COATS)]
    cxr = sx_ - 250
    hp = hop_y(t, 26, 9.0)
    kanga_crumbs(p, cxr, ys, 0.48, t, hop=hp, snowy=1.0)
    fx, fy = sledge_front(sx_, ys, 0.85)
    hx_c, hy_c = collar_pt(cxr, ys, 0.48, hp)
    p.line([(fx, fy), (hx_c, hy_c)], OUT, 5)
    kid_seated(p, sx_ + 10, ys - 70, 0.7, t, coat, hc, seed=n_pass)
    sledge(p, sx_, ys, 0.85, t)
    with p.flat():
        for j in range(6):   # snow spray behind the runners
            r_ = 12 + 8 * math.sin(t * 20 + j)
            p.circle(sx_ + 130 + j * 28, ys - 10 - 10 * math.sin(t * 15 + j * 2), r_, fill=SNOW_S)
    # ride counter
    n = min(18, int(18 * prog(t, a5 + 0.2, tm["n36"])))
    p.rr([300, 330, 780, 430], 30, fill=(20, 30, 50), shadow=True)
    p.text((540, 381), f"RIDES: {n}  ·  £{2 * n}", f2("anton", 60), YEL if n < 18 else GREEN)
    if t > tm["two"]:
        pill(p, 540, 470, "£2 A GO", prog(t, tm["two"], tm["two"] + 0.3), bg=GREEN, fg=WHITE, size=34)
    P.money_pop(p, t, tm["n36"], "+£36", x=760, y=700)
    if q > 0.35 and q < 0.6 and t < tm["n36"]:
        p.text((sx_ - 40, ys - 300), "£2", f2("anton", 50), GREEN)
    snowfall(p, t, n=26)

@V.scene(7, 9)
def chase(p, t, L):
    tm = T()
    a7, e7 = L(7); a8, e8 = L(8); a9, e9 = L(9)
    yf = 1150
    snow_street(p, t)
    if t < a9 - 0.25:
        # Dad takes ride 19; a cat sits on the wall; Crumbs sees it and bolts (to the left)
        garden_wall(p, 0, 300, 920, 1010)
        go = eio(prog(t, a8 - 0.1, e8 + 0.1))
        run_cat = t > a8 - 0.2
        if not run_cat:
            cat(p, 150, 914, 0.8, t)
        else:
            cat(p, 150 - 900 * prog(t, a8 - 0.2, a8 + 0.6), 1005, 0.8, t, run=1.0)
        off = -1500 * go
        shake = 6 * math.sin(t * 40) * prog(t, a8 - 0.1, a8 + 0.2)
        cx_ = 470 + off + shake
        sx_ = 800 + off * 1.05
        ys = 1120
        alarm = prog(t, tm["cat"], tm["cat"] + 0.2)
        hop = hop_y(t, 40, 9.0) if go > 0 else 0
        kanga_crumbs(p, cx_, ys, 0.55, t, hop=hop, alarm=alarm, snowy=1.0)
        if alarm > 0 and go < 0.2:
            p.text((cx_ - 60, ys - 420), "!", f2("anton", 110), RED)
        fx, fy = sledge_front(sx_, ys, 0.95)
        hx_c, hy_c = collar_pt(cx_, ys, 0.55, hop)
        p.line([(fx, fy), (hx_c, hy_c)], OUT, 6)
        dave_seated(p, sx_ + 20, ys - 76, 0.62, "shock" if t > tm["cat"] else "grin", t,
                    talk=V.talk(t, "dave"), arms=prog(t, tm["cat"], tm["cat"] + 0.3))
        sledge(p, sx_, ys, 0.95, t)
        if go > 0:
            with p.flat():
                for j in range(8):
                    p.circle(sx_ + 140 + j * 30, ys - 10 - 14 * math.sin(t * 15 + j * 2), 16 + 6 * math.sin(t * 20 + j), fill=SNOW_S)
            speed_lines(p, t, 940, 1130, 6, go)
        pill(p, 760, 450, "RIDE 19: DAD", prog(t, a7 - 0.2, a7 + 0.1) * (1 - prog(t, a8, a8 + 0.2)), bg=YEL, size=40)
        if t > a8:
            pill(p, 540, 450, "STOP!", prog(t, a8, a8 + 0.2), bg=RED, fg=WHITE, size=60)
        return
    # the snowman contest: the sledge flies in from the right and hits a drift by the twins' snowman
    contest_banner(p, t)
    snowman(p, 650, 1100, 0.95, t)
    bx, bs = 150, 0.8
    bev(p, bx, yf, bs, "shock" if t > tm["contest"] + 0.1 else "happy", t)
    hlx, hly = bev_hand(bx, yf, bs, t, "r")
    clipboard(p, hlx + 10, hly - 40, 0.9)
    P.ocircle(p, hlx, hly, 210 * bs * .18 * .6, P.SKIN, ow=4, shaded=False)
    tp = tm["contest"] + 0.1
    arr = eio(prog(t, a9 - 0.25, tp))
    if t < tp:
        sx_ = lerp(1500, 520, arr)
        cx_ = sx_ - 330
        ys = 1130
        kanga_crumbs(p, cx_, ys, 0.5, t, hop=hop_y(t, 40, 9.0), snowy=1.0)
        fx, fy = sledge_front(sx_, ys, 0.9)
        hx_c, hy_c = collar_pt(cx_, ys, 0.5, hop_y(t, 40, 9.0))
        p.line([(fx, fy), (hx_c, hy_c)], OUT, 6)
        dave_seated(p, sx_ + 20, ys - 72, 0.6, "shock", t, talk=V.talk(t, "dave"), arms=1.0)
        sledge(p, sx_, ys, 0.9, t)
        speed_lines(p, t, 960, 1130, 6, 1.0)
    else:
        snow_poof(p, t, tp, 390, 1120, 0.8)
        # Dad's legs and boots sticking out of the heap, kicking, with stars round them
        if t > tp + 0.3:
            k = eback(prog(t, tp + 0.3, tp + 0.6))
            for sx in (-1, 1):
                kick = 10 * math.sin(t * 12 + sx)
                b0 = (390 + sx * 26, 980)
                b1 = (390 + sx * (60 + kick), 980 - 120 * k)
                P.oline(p, b0, b1, (64, 96, 160), 30, ow=5)
                p.ell([b1[0] - 30 - 4, b1[1] - 22 - 4, b1[0] + 30 + 4, b1[1] + 18 + 4], fill=OUT)
                p.ell([b1[0] - 30, b1[1] - 22, b1[0] + 30, b1[1] + 18], fill=(60, 52, 52))
            p.ell([300, 960, 480, 1000], fill=SNOW)
            dizzy(p, 390, 820, t, 90)
            kanga_crumbs(p, 860, yf, 0.45, t, hop=hop_y(t, 20, 6.0), snowy=1.0)
        pill(p, 390, 740, "POOF!", prog(t, tp, tp + 0.2), bg=WHITE, size=56)
    snowfall(p, t, n=26)

@V.scene(10, 12)
def judged(p, t, L):
    tm = T()
    a10, e10 = L(10); a11, e11 = L(11); a12, e12 = L(12)
    yf = 1150
    snow_street(p, t)
    contest_banner(p, t)
    bx, bs = 140, 0.78
    bev(p, bx, yf, bs, "happy", t)
    hlx, hly = bev_hand(bx, yf, bs, t, "r")
    clipboard(p, hlx + 10, hly - 40, 0.9)
    P.ocircle(p, hlx, hly, 210 * bs * .18 * .6, P.SKIN, ow=4, shaded=False)
    snowman(p, 650, 1100, 0.9, t, tablet=False)
    dx, ds = 400, 0.8
    snow_dave(p, dx, yf, ds, t, talk=V.talk(t, "dave"), mood="angry" if t > a12 else ("shock" if t < a11 else "worried"))
    ex, es = 880, 0.8
    P.ellie(p, ex, yf, es, "grin" if t > a10 else "neutral", t, hold="phone", talk=V.talk(t, "ellie"))
    hat(p, "ellie", ex, yf, es, t)
    if a10 - 0.1 < t:
        lx, ly = left_hand(ex, yf, es, t, ELLIE_DIMS)
        p.rr([lx - 46, ly - 110, lx + 30, ly - 76], 12, fill=RED)
        p.text((lx - 8, ly - 93), "REC", f2("dm", 22), WHITE)
    # rosettes: 2nd for snow-Dad, 1st for the twins' snowman
    rosette(p, dx + 30, 900, 62, prog(t, tm["second"], tm["second"] + 0.35), t, "2ND", "SNOWMAN?", ring=((200, 206, 216), (160, 168, 180)))
    rosette(p, 650, 884, 56, prog(t, tm["twins"], tm["twins"] + 0.35), t, "1ST", "No. 22")
    kanga_crumbs(p, 600, yf + 6, 0.34, t, hop=hop_y(t, 18, 6.0), snowy=1.0)
    confetti(p, t, tm["first"], 650, 720)
    if t > tm["first"]:
        pill(p, 650, 470, "THE TWINS: 1ST! FINALLY!", prog(t, tm["first"], tm["first"] + 0.3), bg=YEL, size=38)
    if t > tm["recount"]:
        pill(p, dx, 540, "RECOUNT?!", prog(t, tm["recount"], tm["recount"] + 0.3), bg=RED, fg=WHITE, size=40)
    snowfall(p, t, n=24)

@V.scene(13)
def stats(p, t, L):
    tf = at(13, "Fund") - 0.3
    P.stats_panel(p, t, tf, [("MONEY", 66.7, GREEN, "£667.00"), ("HAPPINESS", 85, YEL, "85/100"), ("HOUSE", 65, ORANGE, "65/100")])
    tu = at(13, "Fund") + 0.4
    pill(p, 540, 990, "+£36 FROM 18 SLEDGE RIDES: £333 TO GO", prog(t, tu, tu + 0.3), bg=GREEN, fg=WHITE, size=30)
    th = at(13, "Happiness") + 0.6
    pill(p, 540, 1085, "HAPPINESS +5: DAD THE SNOWMAN", prog(t, th, th + 0.3), bg=YEL, size=32)

def option_icon(p, L_, x, y, s, t):
    if L_ == "A":
        toolbox(p, x, y + 30 * s, 0.9 * s)
        pill(p, x, y - 54 * s, "-£120", 1.0, bg=RED, fg=WHITE, size=int(26 * s))
    elif L_ == "B":
        calendar_page(p, x, y + 16 * s, 0.75 * s)
        for j in range(3):
            sparkle(p, x - 60 * s + j * 60 * s, y - 60 * s + 10 * math.sin(t * 3 + j), 10 * s, fill=(170, 210, 255))
    else:
        manual(p, x, y + 10 * s, 0.6 * s)
        pill(p, x, y - 52 * s, "FREE?", 1.0, bg=GREEN, fg=WHITE, size=int(24 * s))

@V.scene(14)
def vote(p, t, L):
    a14, e14 = L(14)
    tA, tB, tC = a14, at(14, "B:"), at(14, "Or C")
    top = 306
    k = eback(prog(t, a14 - 0.1, a14 + 0.3))
    if k > 0:
        p.rr([540 - 470 * k, top, 540 + 470 * k, top + 150], 36, fill=(20, 30, 50))
        if k > 0.9:
            p.text((540, top + 75), "THE BOILER: WHAT NOW?", f2("anton", 64), WHITE)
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
    th = at(14, "Free")
    pill(p, 540, 1112, "THE JAR STILL NEEDS £333", prog(t, th, th + 0.3), bg=RED, fg=WHITE, size=32)

@V.scene(15, 19)
def pitches(p, t, L):
    tm = T()
    a15, e15 = L(15); a16, e16 = L(16); a17, e17 = L(17); a18, e18 = L(18); a19, e19 = L(19)
    yf = 1150
    cold_kitchen(p, t)
    xs = {"sue": 160, "ellie": 390, "alfie": 600, "dave": 850}
    sc = 0.8
    # Sue (team A)
    sx = xs["sue"] + shiver(t, 1)
    P.sue(p, sx, yf, sc, "grin" if a15 < t < e15 else "worried", t, wave=1 if a15 < t < e15 else 0, talk=V.talk(t, "sue"))
    hat(p, "sue", sx, yf, sc, t)
    mx, my = mouth("sue", sx, yf, sc, t)
    if V.talk(t, "sue") > 0 or a15 < t < e15: breath(p, mx, my, t, 0.2, 0.8)
    # Ellie (team C) with the manual
    ex = xs["ellie"] + shiver(t, 2)
    P.ellie(p, ex, yf, sc, "grin" if a17 < t < e17 else "neutral", t, hold=None, talk=V.talk(t, "ellie"))
    hat(p, "ellie", ex, yf, sc, t)
    rh = rest_hand(ex, yf, sc, t, ELLIE_DIMS)
    manual(p, rh[0] + 10, rh[1] - 30, 0.55, snowflake=True)
    fist(p, rh, ELLIE_DIMS, sc)
    mx, my = mouth("ellie", ex, yf, sc, t)
    if a17 < t < e17: breath(p, mx, my, t, 0.6, 0.8)
    # Alfie
    ax = xs["alfie"] + shiver(t, 3)
    P.alfie(p, ax, yf, sc, "grin" if t > a19 else "worried", t, wave=1 if a19 < t < e19 else 0, talk=V.talk(t, "alfie"))
    hat(p, "alfie", ax, yf, sc, t)
    if a19 < t < e19:
        hx2, hy2 = wave_hand(ax, yf, sc, t, ALFIE_DIMS)
        fist(p, (hx2, hy2), ALFIE_DIMS, sc)
    mx, my = mouth("alfie", ax, yf, sc, t)
    if a19 < t < e19: breath(p, mx, my, t, 0.9, 0.8)
    # Dave (team B) under the boiler, with a wrench until Ellie stops him
    dx = xs["dave"] + shiver(t, 4)
    wrench = a16 - 0.2 < t < tm["touch"] + 0.4
    P.dave(p, dx, yf, sc, "grin" if t < tm["touch"] else ("sad" if t < a18 else "happy"), t,
           wave=1 if wrench else 0, hold="wrench" if wrench else None, talk=V.talk(t, "dave"))
    hat(p, "dave", dx, yf, sc, t)
    mx, my = mouth("dave", dx, yf, sc, t)
    if a16 < t < e16 or a18 < t < e18: breath(p, mx, my, t, 0.4, 0.8, side=-1)
    # ---- overlays per line
    if a15 - 0.1 < t < e15 + 0.3:
        pill(p, xs["sue"] + 40, 330, "TEAM A!", prog(t, a15, a15 + 0.3), bg=P.OPT_COLS["A"], size=48)
        if t > tm["sheet"] - 0.2:
            spreadsheet_card(p, xs["sue"] + 250, 520, 0.9 * eback(prog(t, tm["sheet"] - 0.2, tm["sheet"] + 0.1)) + 0.01, t)
    if a16 - 0.1 < t < a17:
        pill(p, 560, 330, "IT'S BASICALLY A WASHING MACHINE", prog(t, tm["washer"] - 0.2, tm["washer"] + 0.1), bg=(150, 190, 255), size=30)
    if t > tm["touch"] - 0.2 and t < e17 + 0.3:
        manual_card(p, 540, 520, prog(t, tm["touch"] - 0.3, tm["touch"]))
        if wrench:
            wx_, wy_ = wave_hand(dx, yf, sc, t, DAVE_DIMS)
            cross(p, wx_ + 40, wy_ - 40, 56, prog(t, tm["touch"] + 0.2, tm["touch"] + 0.5))
    if t > tm["pickc"] - 0.1 and t < e17 + 0.3:
        pill(p, xs["ellie"], 330, "TEAM C!", prog(t, tm["pickc"] - 0.1, tm["pickc"] + 0.2), bg=P.OPT_COLS["C"], size=48)
    if a18 - 0.1 < t < e18 + 0.3:
        pill(p, xs["dave"] - 60, 330, "TEAM B!", prog(t, a18, a18 + 0.3), bg=P.OPT_COLS["B"], size=48)
        if t > tm["vests"] - 0.1:
            vests(p, 620, 520, eback(prog(t, tm["vests"] - 0.1, tm["vests"] + 0.2)) + 0.01)
            pill(p, 620, 640, "VESTS: 3", prog(t, tm["vests"], tm["vests"] + 0.3), bg=WHITE, size=32)
    if a19 - 0.1 < t:
        oz_bubble(p, 620, 500, 170, prog(t, a19 - 0.1, a19 + 0.3), t, [(610, 720, 14), (625, 685, 20)])
        if t > tm["oz"]:
            pill(p, 620, 330, "AUSTRALIA. IT'S WARM THERE.", prog(t, tm["oz"], tm["oz"] + 0.3), bg=YEL, size=30)

@V.scene(20)
def final(p, t, L):
    a20, _ = L(20)
    cold_kitchen(p, t)
    tcr, td = at(20, "or Crumbs") - 0.3, at(20, "Day twenty") - 0.5
    xs, yf2, sc = (150, 340, 530, 720), 1150, 0.7
    P.sue(p, xs[1] + shiver(t, 1), yf2, sc, "grin", t)
    hat(p, "sue", xs[1] + shiver(t, 1), yf2, sc, t)
    P.dave(p, xs[0] + shiver(t, 2), yf2, sc, "grin", t)
    hat(p, "dave", xs[0] + shiver(t, 2), yf2, sc, t)
    P.ellie(p, xs[2] + shiver(t, 3), yf2, sc * .95, "neutral", t, hold="phone")
    hat(p, "ellie", xs[2] + shiver(t, 3), yf2, sc * .95, t)
    P.alfie(p, xs[3], yf2, sc * .95, "grin", t, wave=1)
    hat(p, "alfie", xs[3], yf2, sc * .95, t)
    hx, hy = wave_hand(xs[3], yf2, sc * .95, t, ALFIE_DIMS)
    fist(p, (hx, hy), ALFIE_DIMS, sc * .95)
    kanga_crumbs(p, 950, yf2, 0.48, t, hop=hop_y(t, 30 if t > tcr else 8, 6.0))
    if t < tcr:
        blanket(p, 950, yf2 - hop_y(t, 8, 6.0), 0.48, t)
    hdr = "COMMENT A, B OR C!" if t < tcr else ("OR CRUMBS CHOOSES" if t < td else "DAY 21 TOMORROW")
    choice_rows(p, t, [a20 - 0.1, a20, a20 + 0.15, a20 + 0.3], hdr, hdr_bg=WHITE if t < tcr else (RED if t < td else YEL),
                hdr_fg=INK if t >= td or t < tcr else WHITE, top=340)

if __name__ == "__main__":
    V.main()
