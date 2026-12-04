import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P

DAY = 12
FUND = 421.00         # B won 2-0-0: kanga-dog photos, 40 x £2 = £80, minus £12 for 6 sausages Crumbs ate (353 -> 421)
VOTES = {"A": 0, "B": 2, "C": 0}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "Six sausages, gone in ten seconds. And the thief was dressed as a kangaroo.", "*6 sausages*, gone in *10 seconds*. And the thief was dressed as a *kangaroo*."),
    ("narrator", "You voted B: kanga-dog photos at the Christmas fair. Follow, so you never miss a vote.", "You voted *B*: *kanga-dog photos* at the Christmas fair. *Follow*, so you never miss a *vote*."),
    ("alfie", "Kanga-dog photos! Two pounds! He does a hop!", "*Kanga-dog photos!* *£2!* He does a *hop!*"),
    ("ellie", "Everyone here has got a phone. I've got a sign.", "Everyone here has got a *phone*. I've got a *sign*."),
    ("sue", "Twenty photos! That's forty pounds. I'm adding a column.", "*20 photos!* That's *£40*. I'm adding a *column*."),
    ("narrator", "Then Crumbs smelled the sausage stall.", "Then *Crumbs* smelled the *sausage stall*."),
    ("alfie", "Crumbs, no! Stay!", "*Crumbs, no!* *Stay!*"),
    ("dave", "Six sausages? That dog eats better than I do.", "*6 sausages?* That dog eats *better* than I do."),
    ("narrator", "But the whole queue filmed the sausage heist, and the queue doubled. Forty photos: eighty pounds.", "But the whole queue *filmed* the sausage heist, and the queue *doubled*. *40 photos*: *£80*."),
    ("narrator", "Minus twelve for the sausages, that's plus sixty-eight. The fund's up to four hundred and twenty-one. Happiness: up to eighty out of a hundred. House: still sixty. And Ellie's no-phone week? Day five, survived.", "Minus *£12* for the sausages, that's *+£68*. The fund's up to *£421*. Happiness: up to *80/100*. House: still *60/100*. And Ellie's no-phone week? *Day 5*, survived."),
    ("alfie", "Can I have a real kangaroo for Christmas?", "Can I have a *real kangaroo* for *Christmas?*"),
    ("sue", "Christmas! We haven't bought a single present!", "*Christmas!* We haven't bought a *single present!*"),
    ("narrator", "A: normal presents, minus eighty pounds, everyone happy. B: Secret Santa, one ten-pound present each, minus forty. Or C: homemade presents only. Free, but total chaos.", "*A*: normal presents, *-£80*, everyone *happy*. *B*: Secret Santa, one *£10* present each, *-£40*. Or *C*: *homemade* presents only. *Free*, but total *chaos*."),
    ("dave", "Pick C. I do a lovely beans on toast voucher.", "Pick *C*. I do a lovely *beans on toast* voucher."),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day thirteen, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 13*, tomorrow."),
]

V = Video(
    "pennys-ep12", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
)


OPTIONS = [("A", "Normal presents", "-£80, EVERYONE HAPPY"),
           ("B", "Secret Santa", "-£40, ONE £10 PRESENT EACH"),
           ("C", "Homemade presents", "FREE, TOTAL CHAOS")]

OUT = P.OUT
PURPLE = (128, 92, 200)
BEAN = (222, 92, 44)
ROO = (176, 112, 64)          # kangaroo costume brown
ROO_IN = (236, 176, 150)
BULBS = [(255, 90, 95), (255, 210, 63), (61, 220, 151), (90, 170, 255), (255, 140, 200)]
SAUS = (190, 92, 62)
NIGHT = (24, 34, 72)
STREET = (66, 70, 90)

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
DAVE_DIMS = (250, 240, 150)
ELLIE_DIMS = (170, 200, 160)
SUE_DIMS = (200, 220, 150)
ALFIE_DIMS = (150, 150, 110)

def hand(x, yf, s, t, dims, side="l"):
    tw, th, lh = dims[0] * s, dims[1] * s * (1 + 0.012 * math.sin(t * 2.4)), dims[2] * s
    top = yf - lh - th
    aw = tw * .18
    if side == "l":
        return x - tw / 2 - aw * .55, top + th * .8
    return x + tw / 2 + aw * .55, top + th * .8

def fist(p, xy, dims, s):
    P.ocircle(p, xy[0], xy[1], dims[0] * s * .18 * .6, P.SKIN, ow=4, shaded=False)

def hop_y(t, amp=60, speed=6.0):
    return abs(math.sin(t * speed)) * amp

def sweat(p, x, y, s, t):
    for j, (dx, dy) in enumerate([(0, 0), (34, 30)]):
        yy = y + dy + ((t * 1.3 + j * .4) % 1) * 30 * s
        p.poly([(x + dx, yy - 18 * s), (x + dx - 9 * s, yy), (x + dx + 9 * s, yy)], (140, 200, 255))
        p.circle(x + dx, yy + 2 * s, 9 * s, fill=(140, 200, 255))

# ---------------- props ----------------
def bean(p, x, y, s=1.0, ang=0.0):
    w, h = 11 * s, 7 * s
    ca, sa = math.cos(ang), math.sin(ang)
    pts = [(x + w * math.cos(a) * ca - h * math.sin(a) * sa, y + w * math.cos(a) * sa + h * math.sin(a) * ca) for a in [k * math.tau / 12 for k in range(12)]]
    p.poly([(px + (2 if px > x else -2), py + (2 if py > y else -2)) for px, py in pts], OUT)
    p.poly(pts, BEAN)

CEIL = [(120, 318), (930, 324), (300, 330), (760, 316), (470, 322), (620, 334), (210, 340), (850, 338), (380, 314), (1000, 330)]

def ceiling_beans(p, t, n=10):
    for i in range(min(n, len(CEIL))):
        x, y = CEIL[i]
        bean(p, x, y, 2.3, i * 0.7)
        if i % 3 == 0:     # a slow drip
            q = (t * 0.5 + i * 0.37) % 1
            p.line([(x, y + 12), (x, y + 12 + 30 * q)], BEAN, 5)
            p.circle(x, y + 16 + 30 * q, 7, fill=BEAN)

def sausage(p, x, y, s=1.0, ang=0.0, col=SAUS):
    L, r = 30 * s, 11 * s
    ca, sa = math.cos(ang), math.sin(ang)
    def pts(rr):
        out = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 9
            out.append((L + rr * math.cos(a), rr * math.sin(a)))
        for k in range(10):
            a = math.pi / 2 + k * math.pi / 9
            out.append((-L + rr * math.cos(a), rr * math.sin(a)))
        return [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in out]
    p.poly(pts(r + 4), OUT)
    p.poly(pts(r), col)
    a0 = (x + (-L * .55) * ca - (-r * .35) * sa, y + (-L * .55) * sa + (-r * .35) * ca)
    a1 = (x + (L * .55) * ca - (-r * .35) * sa, y + (L * .55) * sa + (-r * .35) * ca)
    p.line([a0, a1], tint(col, .4), max(2, 4 * s))

def sausage_string(p, mx, my, s, t, n=6):
    """A string of sausages hanging from Crumbs' mouth, trailing behind him (to the right)."""
    prev = (mx, my)
    for i in range(n):
        x = mx + 30 * s + i * 62 * s
        y = my + 26 * s + 22 * s * math.sin(t * 9 - i * 0.9) + i * 10 * s
        p.line([prev, (x - 26 * s, y)], OUT, max(3, 6 * s))
        sausage(p, x, y, 0.95 * s, 0.25 * math.sin(t * 9 - i * 0.9))
        prev = (x + 26 * s, y)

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

def crumbs_mouth(x, yf, s, hop=0.0):
    return x - 110 * s, yf - hop - 190 * s + 52 * s

def present(p, x, y, s=1.0, col=(214, 64, 70), rib=(255, 210, 63)):
    w, h = 120 * s, 90 * s
    P.orr(p, [x - w / 2, y - h / 2, x + w / 2, y + h / 2], 8 * s, col, ow=4, shade_side="r")
    p.rect([x - 9 * s, y - h / 2, x + 9 * s, y + h / 2], fill=rib)
    p.rect([x - w / 2, y - 9 * s, x + w / 2, y + 9 * s], fill=rib)
    for sx in (-1, 1):
        p.ell([x + sx * 30 * s - 22 * s, y - h / 2 - 26 * s, x + sx * 30 * s + 22 * s, y - h / 2 + 6 * s], fill=OUT)
        p.ell([x + sx * 30 * s - 17 * s, y - h / 2 - 21 * s, x + sx * 30 * s + 17 * s, y - h / 2 + 1 * s], fill=rib)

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

FLAKES = [(random.Random(k).uniform(70, 1010), random.Random(k + 99).uniform(0, 1), random.Random(k + 7).uniform(0.6, 1.2)) for k in range(34)]

def snow(p, t, y0=300, y1=1150):
    for i, (x, ph, sp) in enumerate(FLAKES):
        y = y0 + ((ph + t * 0.07 * sp) % 1) * (y1 - y0)
        xx = x + 14 * math.sin(t * 1.3 + i)
        p.circle(xx, y, 3 + 2 * sp, fill=(236, 242, 250))

# ---------------- the street fair (night) ----------------
STARS = [(140, 330), (330, 360), (520, 322), (690, 372), (980, 344), (250, 420), (610, 430), (430, 390), (760, 330), (90, 450)]

def stall(p, x0, x1, yb, title, col, t, h=300, sign_size=34, counter=(196, 150, 100)):
    top = yb - h
    for x in (x0 + 16, x1 - 16):
        p.rect([x - 8, top, x + 8, yb], fill=OUT)
        p.rect([x - 4, top, x + 4, yb], fill=(150, 110, 80))
    P.orr(p, [x0, yb - 120, x1, yb], 8, counter, ow=4, shade_side="r")
    p.rect([x0, yb - 120, x1, yb - 106], fill=shade(counter, .75))
    aw_top, aw_bot = top - 10, top + 60
    p.rr([x0 - 26, aw_top - 5, x1 + 26, aw_bot + 5], 10, fill=OUT)
    n = 8
    wseg = (x1 - x0 + 40) / n
    for k in range(n):
        xa = x0 - 20 + k * wseg
        p.rect([xa, aw_top, xa + wseg, aw_bot], fill=col if k % 2 == 0 else WHITE)
    for k in range(n):
        xa = x0 - 20 + (k + .5) * wseg
        p.circle(xa, aw_bot, wseg / 2, fill=col if k % 2 == 0 else WHITE)
    sw = len(title) * sign_size * 0.5 + 44
    cx = (x0 + x1) / 2
    p.rr([cx - sw / 2 - 4, aw_top - 66, cx + sw / 2 + 4, aw_top - 2], 12, fill=OUT)
    p.rr([cx - sw / 2, aw_top - 62, cx + sw / 2, aw_top - 6], 10, fill=(250, 240, 210))
    p.text((cx, aw_top - 34), title, f2("anton", sign_size), INK)
    for k in range(9):
        x = lerp(x0 - 6, x1 + 6, k / 8)
        on = 0.5 + 0.5 * math.sin(t * 5 + k * 1.7)
        p.circle(x, aw_bot + wseg / 2 + 12, 7, fill=BULBS[k % 5] if on > 0.3 else shade(BULBS[k % 5], .55))
    return yb - 120   # counter top

def grill(p, x0, x1, y, left, t, s=0.75):
    """Hot plate on the counter; `left` = which of the 6 sausages are still on it."""
    p.rr([x0 - 4, y - 30, x1 + 4, y + 4], 8, fill=OUT)
    p.rr([x0, y - 26, x1, y], 6, fill=(60, 62, 70))
    for k in range(7):
        xx = lerp(x0 + 14, x1 - 14, k / 6)
        p.line([(xx, y - 22), (xx, y - 4)], (90, 92, 102), 3)
    for i, (sx, sy) in enumerate(GRILL_POS):
        if i in left:
            sausage(p, lerp(x0, x1, sx), y - 26 + sy, s, 0.0)
    # sizzle
    for j in range(3):
        q = (t * 0.8 + j / 3) % 1
        xx = lerp(x0 + 40, x1 - 40, j / 2)
        p.line([(xx, y - 40 - 50 * q), (xx + 8 * math.sin(t * 6 + j), y - 60 - 50 * q)], (230, 230, 236), 4)

GRILL_POS = [(0.2, 8), (0.5, 8), (0.8, 8), (0.35, -4), (0.65, -4), (0.9, -4)]

def night_fair(p, t, back_stalls=True):
    p.rect([0, 300, 1080, 1010], fill=NIGHT)
    with p.flat():
        for i in range(5):
            p.rect([0, 640 + i * 50, 1080, 1010], fill=tint(NIGHT, 0.04 + i * 0.03))
    for i, (x, y) in enumerate(STARS):
        r = 2.5 + 2 * (0.5 + 0.5 * math.sin(t * 3 + i * 1.9))
        sparkle(p, x, y, r * 2.2, fill=(236, 236, 250))
    P.ocircle(p, 880, 420, 44, (250, 238, 196), ow=0, shaded=False)
    p.circle(864, 408, 9, fill=(232, 220, 176)); p.circle(894, 436, 6, fill=(232, 220, 176))
    # terraced houses along the back
    for i in range(6):
        x0 = -30 + i * 190
        c = (44, 54, 94) if i % 2 else (52, 62, 106)
        p.poly([(x0 - 4, 640), (x0 + 95, 560), (x0 + 194, 640)], OUT)
        p.poly([(x0, 640), (x0 + 95, 566), (x0 + 190, 640)], shade(c, .8))
        p.rect([x0, 636, x0 + 190, 900], fill=c)
        for j, wx in enumerate((x0 + 30, x0 + 120)):
            lit = (i * 3 + j) % 4 != 0
            on = 0.85 + 0.15 * math.sin(t * 2 + i + j)
            col = tuple(int(v * on) for v in (255, 214, 120)) if lit else (34, 42, 74)
            p.rect([wx - 4, 676, wx + 44, 740], fill=OUT)
            p.rect([wx, 680, wx + 40, 736], fill=col)
        if i % 2 == 0:   # Christmas lights on every other roof
            for k in range(7):
                q = k / 6
                x, y = lerp(x0 + 6, x0 + 184, q), 640 - 80 * (1 - abs(q - .5) * 2) + 4
                p.circle(x, y, 6, fill=BULBS[(k + i) % 5] if math.sin(t * 4 + k + i) > -0.3 else shade(BULBS[(k + i) % 5], .5))
    # street
    p.rect([0, 896, 1080, 1170], fill=STREET)
    p.rect([0, 896, 1080, 910], fill=(120, 124, 140))
    for x in range(40, 1080, 220):
        p.rr([x, 1100, x + 110, 1112], 6, fill=(96, 100, 120))
    string_lights(p, t, y=318)
    if back_stalls:
        stall(p, 80, 330, 960, "MINCE PIES", (61, 160, 110), t, h=280, sign_size=30)
        stall(p, 740, 990, 960, "HOT DOGS", (214, 64, 70), t, h=280, sign_size=30)

# ---------------- neighbours ----------------
SKINS = [(241, 196, 160), (198, 140, 100), (150, 100, 70), (226, 176, 136)]
COATS = [(60, 140, 80), (70, 120, 200), (200, 80, 90), (230, 170, 60), (140, 100, 190), (60, 160, 170), (210, 120, 60), (90, 96, 120)]
HATS = [(255, 140, 66), (255, 210, 63), (61, 200, 150), (255, 120, 160), (90, 170, 255), (240, 240, 240), (214, 64, 70), (128, 92, 200)]

def neighbour(p, x, yf, s, i, t, phone=True, rate=0.8):
    """A neighbour in the queue: bobble hat, winter coat, phone held up (flashes when it takes a photo).
    i = 0 is Bev (orange bobble hat, green jumper, grey curls)."""
    coat, hat, skin = COATS[i % len(COATS)], HATS[i % len(HATS)], SKINS[(i * 3 + 1) % len(SKINS)] if i else P.SKIN
    for sx in (-1, 1):
        p.rr([x + sx * 24 * s - 15 * s, yf - 110 * s, x + sx * 24 * s + 15 * s, yf - 6 * s], 8 * s, fill=(46, 50, 66))
        p.ell([x + sx * 24 * s - 24 * s, yf - 22 * s, x + sx * 24 * s + 24 * s, yf + 6 * s], fill=OUT)
    if i == 0:   # Bev's wellies
        for sx in (-1, 1):
            p.rr([x + sx * 24 * s - 18 * s, yf - 70 * s, x + sx * 24 * s + 18 * s, yf], 8 * s, fill=(40, 110, 70))
    P.orr(p, [x - 72 * s, yf - 300 * s, x + 72 * s, yf - 96 * s], 34 * s, coat, ow=4, shade_side="r")
    hx, hy = x, yf - 360 * s + math.sin(t * 2 + i) * 3 * s
    if i == 0:
        for sx in (-1, 1):
            for k in range(3):
                p.circle(hx + sx * 56 * s, hy - 6 * s + k * 22 * s, 16 * s, fill=(190, 190, 196))
    P.ocircle(p, hx, hy, 58 * s, skin, ow=4)
    for sx in (-1, 1):
        p.circle(hx + sx * 20 * s, hy - 2 * s, 6.5 * s, fill=INK)
    p.arc([hx - 18 * s, hy + 8 * s, hx + 18 * s, hy + 30 * s], 20, 160, OUT, max(2, 4 * s))
    dome = [(hx + 62 * s * math.cos(a), hy - 10 * s + 60 * s * math.sin(a)) for a in [math.pi + k * math.pi / 12 for k in range(13)]]
    p.poly([(px, py - 4) for px, py in dome] + [(hx + 66 * s, hy - 6 * s), (hx - 66 * s, hy - 6 * s)], OUT)
    p.poly(dome, hat)
    p.rr([hx - 66 * s, hy - 26 * s, hx + 66 * s, hy - 2 * s], 10 * s, fill=shade(hat, .78))
    p.circle(hx, hy - 76 * s, 21 * s, fill=OUT)
    p.circle(hx, hy - 76 * s, 17 * s, fill=tint(hat, .5))
    if phone:
        sh = (x + 58 * s, yf - 272 * s)
        hd = (x + 92 * s, yf - 450 * s + math.sin(t * 2 + i) * 4 * s)
        P.oline(p, sh, hd, shade(coat, .9), 30 * s, ow=4)
        p.rr([hd[0] - 22 * s, hd[1] - 40 * s, hd[0] + 22 * s, hd[1] + 30 * s], 8 * s, fill=OUT)
        p.rr([hd[0] - 17 * s, hd[1] - 35 * s, hd[0] + 17 * s, hd[1] + 25 * s], 6 * s, fill=(120, 190, 255))
        P.ocircle(p, hd[0], hd[1] + 18 * s, 17 * s, skin, ow=3, shaded=False)
        ph = (t * rate + i * 0.37) % 1
        if ph < 0.14:
            k = 1 - ph / 0.14
            with p.flat():
                p.circle(hd[0], hd[1] - 10 * s, 70 * s * k, fill=(255, 255, 240, int(150 * k)))
            sparkle(p, hd[0], hd[1] - 10 * s, 46 * s * k + 6, fill=WHITE)

def flash_count(t, t0, t1, queue, rate):
    """How many photos the queue has taken between t0 and t."""
    n = 0
    for i in queue:
        n += max(0, math.floor((t * rate + i * 0.37)) - math.floor((t0 * rate + i * 0.37)))
    return n

def placard(p, sx, y_hand, s, t):
    """Ellie's sign on a stick."""
    by = y_hand - 300 * s + 4 * math.sin(t * 2.5)
    p.rect([sx - 9 * s, by, sx + 9 * s, y_hand + 20 * s], fill=OUT)
    p.rect([sx - 5 * s, by, sx + 5 * s, y_hand + 20 * s], fill=(160, 120, 84))
    w, h = 340 * s, 170 * s
    p.rr([sx - w / 2 - 5, by - h - 5, sx + w / 2 + 5, by + 5], 16 * s, fill=OUT)
    p.rr([sx - w / 2, by - h, sx + w / 2, by], 14 * s, fill=(250, 246, 232))
    p.text((sx, by - h * 0.7), "KANGA-DOG PHOTOS", f2("anton", int(40 * s)), INK)
    p.text((sx, by - h * 0.3), "£2 A GO", f2("anton", int(58 * s)), (214, 64, 70))

# ---------------- Christmas bits ----------------
TREE_BAUBLES = [(-90, -80), (60, -100), (-20, -140), (100, -70), (-60, -190), (40, -210), (-30, -265), (40, -250), (0, -320), (-35, -320), (15, -362), (-100, -62)]

def xmas_tree(p, x, yb, s, t):
    P.orr(p, [x - 22 * s, yb - 70 * s, x + 22 * s, yb], 6 * s, (120, 80, 50), ow=4)
    green = (48, 150, 92)
    for (by, hw, h) in [(yb - 60 * s, 150 * s, 150 * s), (yb - 170 * s, 120 * s, 140 * s), (yb - 270 * s, 90 * s, 130 * s)]:
        p.poly([(x - hw - 7, by + 5), (x, by - h - 8), (x + hw + 7, by + 5)], OUT)
        p.poly([(x - hw, by), (x, by - h), (x + hw, by)], green)
        p.poly([(x, by - h), (x + hw, by), (x + hw * .35, by)], shade(green, .84))
    for i, (dx, dy) in enumerate(TREE_BAUBLES):
        on = math.sin(t * 4 + i * 1.3) > -0.2
        c = BULBS[i % 5] if on else shade(BULBS[i % 5], .55)
        P.ocircle(p, x + dx * s, yb + dy * s, 11 * s, c, ow=3, shaded=False)
    sparkle(p, x, yb - 404 * s, (36 + 6 * math.sin(t * 5)) * s, fill=YEL)

def wish_bubble(p, cx, cy, r, k, t, trail):
    k = eback(clamp(k))
    if k <= 0: return
    for j, (tx, ty, tr) in enumerate(trail):
        if k > 0.3 + j * 0.15:
            p.circle(tx, ty, tr + 4, fill=OUT); p.circle(tx, ty, tr, fill=WHITE)
    R = r * k
    p.circle(cx, cy, R + 5, fill=OUT)
    p.circle(cx, cy, R, fill=WHITE)
    if k < 0.9: return
    # a present with kangaroo ears poking out of it
    for sx in (-1, 1):
        wig = math.sin(t * 6 + sx) * 5
        ex = cx + sx * 26
        p.ell([ex - 19, cy - 120 + wig, ex + 19, cy - 20], fill=OUT)
        p.ell([ex - 15, cy - 116 + wig, ex + 15, cy - 24], fill=ROO)
        p.ell([ex - 7, cy - 100 + wig, ex + 7, cy - 36], fill=ROO_IN)
    present(p, cx, cy + 20, 1.0, (214, 64, 70), YEL)
    p.text((cx + 88, cy - 62), "?", f2("anton", 64), (214, 64, 70))

def santa_hat(p, x, y, s=1.0):
    pts = [(x - 56 * s, y + 24 * s), (x + 6 * s, y - 66 * s), (x + 66 * s, y - 40 * s), (x + 56 * s, y + 24 * s)]
    p.poly([(px + (6 if px > x else -6), py + (-6 if py < y else 4)) for px, py in pts], OUT)
    p.poly(pts, (214, 50, 60))
    p.rr([x - 72 * s, y + 12 * s, x + 72 * s, y + 46 * s], 16 * s, fill=OUT)
    p.rr([x - 68 * s, y + 16 * s, x + 68 * s, y + 42 * s], 13 * s, fill=WHITE)
    p.circle(x + 66 * s, y - 40 * s, 22 * s, fill=OUT)
    p.circle(x + 66 * s, y - 40 * s, 18 * s, fill=WHITE)

def star5(p, x, y, r, fill):
    def pts(rr):
        out = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            q = rr if k % 2 == 0 else rr * .46
            out.append((x + q * math.cos(a), y + q * math.sin(a)))
        return out
    p.poly(pts(r + 6), OUT)
    p.poly(pts(r), fill)

def crayon(p, x, y, s, ang, col):
    ca, sa = math.cos(ang), math.sin(ang)
    def R(px, py): return (x + px * ca - py * sa, y + px * sa + py * ca)
    L, w = 70 * s, 13 * s
    p.poly([R(-L - 4, -w - 4), R(L + 4, -w - 4), R(L + 34 * s, 0), R(L + 4, w + 4), R(-L - 4, w + 4)], OUT)
    p.poly([R(-L, -w), R(L, -w), R(L + 28 * s, 0), R(L, w), R(-L, w)], col)
    p.poly([R(-L * .5, -w), R(L * .2, -w), R(L * .2, w), R(-L * .5, w)], tint(col, .55))

def voucher(p, cx, cy, k, t):
    k = eback(clamp(k))
    if k <= 0: return
    w, h = 400 * k, 200 * k
    p.rr([cx - w / 2 - 5, cy - h / 2 - 5, cx + w / 2 + 5, cy + h / 2 + 5], 18, fill=OUT)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 16, fill=(252, 244, 222))
    if k < 0.9: return
    for j in range(16):   # dashed border
        x = lerp(cx - w / 2 + 20, cx + w / 2 - 20, j / 15)
        p.rect([x - 7, cy - h / 2 + 12, x + 7, cy - h / 2 + 18], fill=(214, 64, 70))
        p.rect([x - 7, cy + h / 2 - 18, x + 7, cy + h / 2 - 12], fill=(214, 64, 70))
    p.text((cx, cy - 58), "VOUCHER", f2("anton", 52), (214, 64, 70))
    p.text((cx, cy + 8), "1 x BEANS ON TOAST", f2("anton", 44), INK)
    p.text((cx, cy + 58), "LOVE, DAVE x", f2("dm", 30), (90, 80, 90))
    for j, (bx, by) in enumerate([(cx - 160, cy - 56), (cx + 160, cy - 56)]):
        bean(p, bx, by + 3 * math.sin(t * 4 + j), 2.4, j + t * 0.5)

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    kb = prog(t, 2.6, 3.0)
    if kb > 0:
        pill(p, 820, 192, "ELLIE: NO PHONE, DAY 6/7", kb, bg=PURPLE, fg=WHITE, size=24)

# ---------------- timings ----------------
def T():
    a6, e6 = V.L(6)
    return dict(
        thief=at(0, "And the thief"), roo=at(0, "kangaroo"), follow=at(1, "Follow"),
        twop=at(2, "Two pounds"), hop=at(2, "hop"), sign=at(3, "I've got"), col=at(4, "column"),
        smell=at(5, "sausage stall"), eat0=a6 + 0.05, better=at(7, "better"),
        filmed=at(8, "filmed"), doubled=at(8, "doubled"), forty=at(8, "Forty photos"), eighty=at(8, "eighty pounds"),
    )

EAT_DT = 0.22

@V.sounds
def sounds(L):
    tm = T()
    out = [(0.02, "thud"), (0.36, "pop"), (0.8, "pop"), (1.0, "cash"), (2.2, "whoosh")]
    out += [(0.5 + k * 0.52, "boing") for k in (0, 2, 4, 6)]
    out += [(2.65, "thud"), (tm["thief"] + 0.6, "pop"), (tm["roo"], "ding")]
    a1, _ = L(1)
    out += [(a1 + 0.2, "pop"), (a1 + 0.4, "pop"), (a1 + 0.6, "pop"), (at(1, "B:"), "ding"), (tm["follow"], "ding")]
    out += [(L(2)[0] + 0.05, "pop"), (tm["twop"], "cash"), (tm["hop"], "boing")]
    out += [(L(2)[0] + 0.6 + k * 0.9, "pop") for k in range(8)]          # camera clicks
    out += [(tm["sign"], "pop"), (L(4)[0] + 0.05, "ding"), (tm["col"], "pop")]
    out += [(L(5)[0] + 0.3, "pop"), (L(5)[0] + 0.6, "pop"), (tm["smell"], "boing")]
    out += [(tm["eat0"] - 0.2, "whoosh")] + [(tm["eat0"] + k * EAT_DT + 0.2, "pop") for k in range(6)]
    out += [(L(7)[0] + 0.1, "thud"), (L(7)[0] + 0.5, "cash"), (tm["better"], "boing")]
    out += [(L(8)[0] - 0.1, "whoosh"), (tm["filmed"], "pop"), (tm["filmed"] + 0.3, "pop"), (tm["filmed"] + 0.6, "pop"),
            (tm["doubled"], "ding"), (tm["forty"], "pop"), (tm["eighty"], "cash")]
    out += [(at(9, "Minus"), "thud"), (at(9, "that's plus"), "cash"), (at(9, "The fund's"), "ding"),
            (at(9, "Happiness") + 0.6, "ding"), (at(9, "House"), "pop"), (at(9, "survived"), "ding")]
    out += [(L(10)[0] + 0.1, "pop"), (at(10, "real kangaroo"), "ding")]
    out += [(L(11)[0] + 0.05, "thud"), (at(11, "single present"), "boing")]
    out += [(at(12, "A:"), "pop"), (at(12, "B:") - 0.1, "pop"), (at(12, "Or C") - 0.1, "pop")]
    out += [(L(13)[0] + 0.1, "ding"), (at(13, "voucher"), "pop")]
    out += [(L(14)[0] + 0.1, "pop"), (at(14, "or Crumbs"), "boing"), (at(14, "Day thirteen"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0)
def hook(p, t, L):
    tm = T()
    night_fair(p, t, back_stalls=False)
    snow(p, t)
    yf = 1150
    ctop = stall(p, 650, 980, 1010, "SAUSAGES £2", (214, 64, 70), t, h=340, sign_size=34)
    grill(p, 680, 950, ctop, [], t)
    # Alfie running after him
    ax = lerp(1160, 840, eo(prog(t, 0.6, 2.4)))
    P.alfie(p, ax, yf, 0.74, "shock", t, wave=1)
    # the thief: the kanga-dog, hopping away with a string of sausages
    cs = 0.62
    cx = lerp(620, 330, prog(t, 0.0, 4.6))
    hop = hop_y(t, 64, 6.0)
    kanga_crumbs(p, cx, yf, cs, t, hop=hop, ears_k=1.0)
    mx, my = crumbs_mouth(cx, yf, cs, hop)
    sausage_string(p, mx, my, 0.9, t)
    t_c = 2.6
    pill(p, 540, 395, "6 SAUSAGES = -£12", prog(t, t_c, t_c + 0.3), bg=RED, fg=WHITE, size=46)
    t_w = max(tm["thief"] + 0.5, 2.9)
    pill(p, 540, 495, "WHO DID IT?", prog(t, t_w, t_w + 0.3) * (1 - prog(t, tm["roo"] - 0.2, tm["roo"])), bg=WHITE, size=40)
    if t > tm["roo"]:
        pill(p, 540, 495, "THE KANGA-DOG!", prog(t, tm["roo"], tm["roo"] + 0.3), bg=YEL, size=48)
    # title card: on screen from the first frame, then it slides away
    out_k = eio(prog(t, 2.2, 2.7))
    if out_k < 1:
        y0, dx2 = 560, -1200 * out_k
        p.rect([0 + dx2, y0, 1080 + dx2, y0 + 430], fill=(11, 18, 32, 235))
        k1 = eback(prog(t, 0.0, 0.35)); k2 = eback(prog(t, 0.3, 0.65)); k3 = eback(prog(t, 0.8, 1.15))
        if k1 > 0: p.text((540 + dx2, y0 + 110), "DAY 12", f2("anton", max(10, int(180 * k1))), YEL)
        if k2 > 0: p.text((540 + dx2, y0 + 250), "SAUSAGE HEIST!", f2("anton", max(10, int(104 * k2))), WHITE)
        if k3 > 0: p.text((540 + dx2, y0 + 355), "6 SAUSAGES GONE. -£12.", f2("dm", max(8, int(46 * k3))), (255, 190, 120))

@V.scene(1)
def result(p, t, L):
    a1, e1 = L(1)
    tf = at(1, "Follow")
    p.text((540, 360), "YOUR VOTES", f2("anton", 72), YEL)
    P.result_bars(p, t, a1 - 0.1, VOTES, top=440)
    labels = ["MINCE PIE STALL", "KANGA-DOG PHOTOS", "ELLIE WRAPS"]
    for i, lab in enumerate(labels):
        k = prog(t, a1 + 0.1 + i * 0.2, a1 + 0.4 + i * 0.2)
        if k > 0:
            p.text((560, 440 + i * 150 + 55), lab, f2("dm", 36), INK if i == 1 else WHITE)
    pill(p, 540, 925, "B WINS: 2 VOTES TO 0", prog(t, a1 + 0.9, a1 + 1.2), bg=P.OPT_COLS["B"], size=40)
    pill(p, 540, 1025, "FOLLOW SO YOU NEVER MISS A VOTE", prog(t, tf, tf + 0.3), bg=YEL, size=34)
    pill(p, 540, 1110, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, tf + 0.6, tf + 0.9), bg=WHITE, size=30)
    for j, (sx, sy) in enumerate([(230, 345), (850, 345), (190, 395), (890, 395)]):
        sparkle(p, sx, sy, 14 + 6 * math.sin(t * 5 + j * 1.7), fill=YEL)

QUEUE = [(690, 1000, .5, 0), (775, 990, .48, 1), (855, 980, .46, 2), (930, 970, .44, 3)]

@V.scene(2, 4)
def photos(p, t, L):
    tm = T()
    a2, e2 = L(2); a3, e3 = L(3); a4, e4 = L(4)
    night_fair(p, t)
    snow(p, t)
    yf = 1150
    for (x, y, s, i) in reversed(QUEUE):
        neighbour(p, x, y, s, i, t, rate=0.85)
    # Ellie with her sign
    ex, es = 165, 0.84
    P.ellie(p, ex, yf, es, "neutral" if t < tm["sign"] else "grin", t, hold=None, talk=V.talk(t, "ellie"))
    hr_ = hand(ex, yf, es, t, ELLIE_DIMS, "r")
    placard(p, hr_[0], hr_[1], 0.82, t)
    fist(p, hr_, ELLIE_DIMS, es)
    # Alfie, the photo host
    ax, as_ = 395, 0.78
    P.alfie(p, ax, yf, as_, "grin", t, talk=V.talk(t, "alfie"), wave=1 if t < e2 else 0)
    # the kanga-dog, posing (big hop on "hop")
    hop = hop_y(t, 30, 5.0) + 90 * math.sin(math.pi * prog(t, tm["hop"], tm["hop"] + 0.5))
    kanga_crumbs(p, 610, yf, 0.55, t, hop=hop, ears_k=1.0)
    # Sue arrives with her spreadsheet
    if t > a4 - 0.5:
        sx_ = lerp(1160, 905, eo(prog(t, a4 - 0.5, a4 + 0.1)))
        P.sue(p, sx_, yf, 0.8, "grin", t, hold="phone", talk=V.talk(t, "sue"))
    n = int(round(20 * prog(t, a2 + 0.3, a4)))
    if t < a4 - 0.25:
        pill(p, 540, 395, f"PHOTOS: {n}  ·  £{2 * n}", prog(t, a2 + 0.2, a2 + 0.5) * (1 - prog(t, a4 - 0.45, a4 - 0.25)), bg=WHITE, size=40)
    if a3 - 0.1 < t < a4:
        pill(p, 560, 480, "ELLIE'S PHONE: STILL IN THE JAR", prog(t, tm["sign"], tm["sign"] + 0.3) * (1 - prog(t, a4 - 0.3, a4 - 0.1)), bg=PURPLE, fg=WHITE, size=30)
    sk = eback(prog(t, a4, a4 + 0.35))
    if sk > 0:
        w, h = 470 * sk, 300 * sk
        cx, cy = 665, 560
        p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 24, fill=(250, 250, 246), shadow=True)
        if sk > 0.9:
            p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 56], 24, fill=(61, 170, 110))
            p.text((cx, cy - h / 2 + 30), "SUE'S SPREADSHEET", f2("dm", 30), WHITE)
            rows = [("Photos", "20", (214, 236, 255)), ("Money", "£40", (214, 246, 224)), ("Sausages eaten", "0", (255, 244, 200))]
            for i, (a, b, c) in enumerate(rows):
                y = cy - 60 + i * 66
                q = prog(t, a4 + 0.3 + i * 0.3, a4 + 0.5 + i * 0.3)
                if q <= 0: continue
                p.rect([cx - w / 2 + 14, y - 28, cx + w / 2 - 14, y + 28], fill=c)
                p.text((cx - w / 2 + 34, y), a, f2("dm", 32), INK, anchor="lm")
                p.text((cx + w / 2 - 34, y), b, f2("anton", 38), INK, anchor="rm")

CROWD1 = [(640, 985, .5, 4), (720, 975, .48, 0), (800, 990, .5, 5), (880, 978, .47, 6), (955, 988, .49, 1)]
CROWD2 = [(600, 1045, .54, 2), (690, 1055, .55, 7), (780, 1040, .53, 3), (870, 1050, .55, 4), (958, 1044, .54, 5)]

@V.scene(5, 8)
def heist(p, t, L):
    tm = T()
    a5, e5 = L(5); a6, e6 = L(6); a7, e7 = L(7); a8, e8 = L(8)
    yf = 1150
    if t < a8 - 0.1:
        night_fair(p, t, back_stalls=False)
        snow(p, t)
        ctop = stall(p, 80, 470, 1010, "SAUSAGES £2", (214, 64, 70), t, h=340, sign_size=34)
        t0 = tm["eat0"]
        eaten = [i for i in range(6) if t >= t0 + i * EAT_DT + 0.25]
        grill(p, 110, 440, ctop, [i for i in range(6) if t < t0 + i * EAT_DT], t)
        # Dave arrives to pay
        if t > a7 - 0.6:
            dx = lerp(1180, 790, eo(prog(t, a7 - 0.6, a7)))
            P.dave(p, dx, yf, 0.76, "shock" if t < tm["better"] else "neutral", t, talk=V.talk(t, "dave"))
            if t > tm["better"]:
                hx, hy, hr = dx, 0, 0
        # Alfie
        ax, as_ = (935, 0.66)
        amood = "neutral" if t < a6 else ("shock" if t < a7 else "worried")
        P.alfie(p, ax, yf, as_, amood, t, talk=V.talk(t, "alfie"), wave=1 if a6 <= t < e6 + 0.3 else 0)
        # Crumbs: sniffs, hops to the stall, eats
        cs = 0.6
        if t < a6 - 0.15:
            cx, hop = 760, 0.0
        else:
            q = prog(t, a6 - 0.15, a6 + 0.3)
            cx, hop = lerp(760, 590, eo(q)), 110 * math.sin(math.pi * q) + (hop_y(t, 14, 9.0) if t < e7 else 0)
        kanga_crumbs(p, cx, yf, cs, t, hop=hop, ears_k=1.0, mood="happy")
        mx, my = crumbs_mouth(cx, yf, cs, hop)
        # sniff lines drifting from the grill to his nose
        if a5 - 0.2 < t < a6:
            for j in range(3):
                q = (t * 0.8 + j / 3) % 1
                x0 = lerp(440, mx - 20, q)
                y0 = ctop - 40 - 60 * math.sin(math.pi * q)
                pts = [(x0, y0), (x0 + 16, y0 - 14 - 8 * math.sin(t * 8 + j)), (x0 + 32, y0 - 4)]
                p.line(pts, OUT, 12)
                p.line(pts, (255, 170, 120), 7)
        # sausages fly from the grill into his mouth
        for i in range(6):
            q = prog(t, t0 + i * EAT_DT, t0 + i * EAT_DT + 0.25)
            if 0 < q < 1:
                gx, gy = lerp(110, 440, GRILL_POS[i][0]), ctop - 26 + GRILL_POS[i][1]
                x = lerp(gx, mx, q)
                y = lerp(gy, my, q) - 140 * math.sin(math.pi * q)
                sausage(p, x, y, 0.75, q * 6)
        if t > t0:
            for j in range(3):
                sparkle(p, mx - 30 + j * 30, my - 70 - 10 * math.sin(t * 9 + j), 8, fill=YEL)
        # pills
        if t < a6 - 0.1:
            pill(p, 540, 395, "SMELLS LIKE: SAUSAGES", prog(t, tm["smell"], tm["smell"] + 0.3) * (1 - prog(t, a6 - 0.3, a6 - 0.1)), bg=(255, 170, 120), size=44)
        elif t < a7 - 0.1:
            left = 6 - len(eaten)
            pill(p, 540, 395, f"SAUSAGES LEFT: {left}", prog(t, a6 - 0.1, a6 + 0.2) * (1 - prog(t, a7 - 0.3, a7 - 0.1)), bg=WHITE if left else RED, fg=INK if left else WHITE, size=48)
        else:
            pill(p, 540, 395, "6 SAUSAGES x £2 = -£12", prog(t, a7, a7 + 0.3), bg=RED, fg=WHITE, size=44)
            P.money_pop(p, t, a7 + 0.4, "-£12", x=640, y=720, colour=RED)
        return
    # the whole queue films it, and the queue doubles
    night_fair(p, t)
    snow(p, t)
    td = tm["doubled"]
    for (x, y, s, i) in reversed(CROWD1):
        neighbour(p, x, y, s, i, t, rate=1.6)
    for j, (x, y, s, i) in enumerate(reversed(CROWD2)):
        q = eo(prog(t, td + j * 0.12, td + j * 0.12 + 0.45))
        if q > 0:
            neighbour(p, x + 520 * (1 - q), y, s, i, t, rate=1.6)
    P.alfie(p, 200, yf, 0.78, "grin", t, wave=1)
    kanga_crumbs(p, 470, yf, 0.6, t, hop=hop_y(t, 50, 6.0), ears_k=1.0)
    pill(p, 540, 395, "THE WHOLE QUEUE FILMED IT", prog(t, tm["filmed"], tm["filmed"] + 0.3) * (1 - prog(t, td - 0.2, td)), bg=WHITE, size=40)
    if t > td:
        pill(p, 540, 395, "QUEUE DOUBLED!", prog(t, td, td + 0.3) * (1 - prog(t, tm["forty"] - 0.2, tm["forty"])), bg=YEL, size=52)
    if t > tm["forty"]:
        pill(p, 540, 395, "40 PHOTOS = £80", prog(t, tm["forty"], tm["forty"] + 0.3), bg=GREEN, size=52)
        P.money_pop(p, t, tm["eighty"], "+£80", x=540, y=640, colour=GREEN)
    # camera-flash transition into this shot
    fk = 1 - prog(t, a8 - 0.1, a8 + 0.25)
    if fk > 0:
        with p.flat():
            p.rect([0, 300, 1080, 1170], fill=(255, 255, 255, int(220 * fk)))

@V.scene(9)
def stats(p, t, L):
    a9, e9 = L(9)
    string_lights(p, t, y=318)
    snow(p, t)
    P.stats_panel(p, t, a9 - 0.2, [("MONEY", 42.1, GREEN, "£421.00"), ("HAPPINESS", 80, YEL, "80/100"), ("HOUSE", 60, ORANGE, "60/100")])
    P.money_pop(p, t, at(9, "Minus"), "-£12", x=330, y=540, colour=RED)
    tp = at(9, "that's plus")
    P.money_pop(p, t, tp, "+£68", x=750, y=540, colour=GREEN)
    pill(p, 540, 410, "£80 PHOTOS - £12 SAUSAGES = +£68", prog(t, tp, tp + 0.3), bg=WHITE, size=30)
    th = at(9, "Happiness") + 0.6
    pill(p, 540, 1000, "HAPPINESS +5  ·  HOUSE: NO CHANGE", prog(t, th, th + 0.3), bg=YEL, size=34)
    ts = at(9, "Day five")
    pill(p, 540, 1095, "ELLIE'S NO-PHONE DAY 5/7: SURVIVED", prog(t, ts, ts + 0.3), bg=PURPLE, fg=WHITE, size=30)

@V.scene(10, 11)
def christmas(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    P.living_room(p, t, FUND / 1000)
    ceiling_beans(p, t, 10)
    xmas_tree(p, 870, 1010, 0.9, t)
    yf = 1150
    P.sue(p, 650, yf, 0.82, "neutral" if t < a11 else "shock", t, hold="phone", talk=V.talk(t, "sue"))
    kanga_crumbs(p, 470, yf, 0.5, t, hop=0, ears_k=1.0)
    P.alfie(p, 230, yf, 0.82, "grin" if t < a11 else "shock", t, talk=V.talk(t, "alfie"))
    tk = at(10, "real kangaroo")
    wish_bubble(p, 430, 540, 125, prog(t, tk - 0.3, tk + 0.1) * (1 - prog(t, a11 - 0.2, a11)), t,
                trail=[(285, 790, 12), (318, 740, 18), (360, 690, 24)])
    pill(p, 540, 395, "ALFIE'S LIST: 1 REAL KANGAROO", prog(t, tk, tk + 0.3) * (1 - prog(t, a11 - 0.2, a11)), bg=WHITE, size=36)
    if t > a11:
        pill(p, 540, 395, "21 DAYS TO CHRISTMAS", prog(t, a11, a11 + 0.3), bg=RED, fg=WHITE, size=46)
        tsp = at(11, "single present")
        pill(p, 540, 490, "PRESENTS BOUGHT: 0", prog(t, tsp, tsp + 0.3), bg=WHITE, size=44)
        hx, hy = 650, 1150 - 0.82 * (150 + 220) - 82 * 0.82 * .82
        sweat(p, hx + 80, hy - 70, 1.0, t)

@V.scene(12, 14)
def vote(p, t, L):
    a12, e12 = L(12); a13, e13 = L(13); a14, _ = L(14)
    if t < a13 - 0.2:
        tA, tB, tC = at(12, "A:"), at(12, "B:"), at(12, "Or C")
        P.vote_card(p, t, tA - 0.6, "HOW DO THEY DO PRESENTS?", OPTIONS, gap=(tC - tA) / 2)
        for i, (tt, draw) in enumerate([(tA, "pile"), (tB, "hat"), (tC, "home")]):
            q = eback(prog(t, tt, tt + 0.4))
            if q <= 0: continue
            y = 330 + 190 + i * 210 + 90
            if draw == "pile":
                present(p, 885, y + 30, 0.5 * q, (90, 170, 255), WHITE)
                present(p, 955, y + 34, 0.42 * q, (61, 200, 150), (214, 64, 70))
                present(p, 918, y - 18, 0.46 * q, (214, 64, 70), YEL)
            elif draw == "hat":
                santa_hat(p, 915, y + 4, 0.8 * q)
            else:
                star5(p, 900, y - 4, 46 * q, YEL)
                crayon(p, 930, y + 34, 0.6 * q, -0.5, (214, 64, 70))
        return
    if t < a14 - 0.2:
        P.living_room(p, t, FUND / 1000)
        ceiling_beans(p, t, 10)
        xmas_tree(p, 870, 1010, 0.9, t)
        k = eback(prog(t, a13 - 0.25, a13 + 0.15))
        dx, ds, yf = 430, 0.95, 1150
        P.dave(p, dx, yf, ds * max(0.01, k), "grin", t, talk=V.talk(t, "dave"))
        if k > 0.9:
            hl = hand(dx, yf, ds, t, DAVE_DIMS, "l"); hr_ = hand(dx, yf, ds, t, DAVE_DIMS, "r")
            tv = at(13, "voucher")
            voucher(p, dx, hl[1] - 88, prog(t, a13 + 0.1, a13 + 0.5), t)
            fist(p, hl, DAVE_DIMS, ds); fist(p, hr_, DAVE_DIMS, ds)
        pill(p, dx, 520, "TEAM C!", prog(t, a13 + 0.1, a13 + 0.4), bg=P.OPT_COLS["C"], size=48)
        tv = at(13, "voucher")
        pill(p, 540, 395, "HOMEMADE = FREE", prog(t, tv - 0.6, tv - 0.3), bg=WHITE, size=40)
        return
    P.living_room(p, t, FUND / 1000)
    ceiling_beans(p, t, 10)
    string_lights(p, t, y=430)
    m = {"dave": "happy", "sue": "grin", "ellie": "grin", "alfie": "grin"}
    xs, yf, sc = (170, 390, 610, 800, 975), 1130, 0.82
    P.sue(p, xs[1], yf, sc, m["sue"], t, hold="phone")
    P.dave(p, xs[0], yf, sc, m["dave"], t)
    P.ellie(p, xs[2], yf, sc * .95, m["ellie"], t, hold=None)
    P.alfie(p, xs[3], yf, sc * .95, m["alfie"], t)
    kanga_crumbs(p, xs[4], yf, sc * .55, t, hop=hop_y(t, 40, 6.0), ears_k=1.0)
    pill(p, 540, 520, "COMMENT A, B OR C!", prog(t, a14 + 0.1, a14 + 0.5), bg=WHITE, size=54)
    tcr = at(14, "or Crumbs")
    if t > tcr:
        pill(p, 540, 610, "OR CRUMBS CHOOSES", prog(t, tcr, tcr + 0.3), bg=RED, fg=WHITE, size=36)
    td = at(14, "Day thirteen")
    pill(p, 540, 700, "DAY 13 TOMORROW", prog(t, td, td + 0.4), bg=YEL, size=40)

if __name__ == "__main__":
    V.main()
