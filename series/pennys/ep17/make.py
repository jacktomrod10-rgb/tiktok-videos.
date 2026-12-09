import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P

DAY = 17
FUND = 481.00         # nobody voted, Crumbs chose B: taxi home, -£35 (516 -> 481)
VOTES = {"A": 0, "B": 0, "C": 0}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "Ellie filmed Dad washing his car keys. Now it could win a hundred and fifty pounds.", "Ellie *filmed* Dad *washing his car keys*. Now it could win *£150*."),
    ("dave", "Nobody is seeing that video!", "*Nobody* is seeing *that video!*"),
    ("narrator", "Which video do we send? You decide at the end. Follow, so you never miss a vote.", "Which *video* do we send? You *decide* at the end. *Follow*, so you never miss a *vote*."),
    ("narrator", "But first: nobody voted, so Crumbs chose B. A taxi home, thirty-five pounds.", "But first: *nobody voted*, so *Crumbs* chose *B*. A *taxi home*, *£35*."),
    ("narrator", "Dad picked B so nobody would find out. Then he saw the driver.", "Dad picked *B* so *nobody* would find out. Then he saw the *driver*."),
    ("dave", "Number forty? The man whose washing machine was unplugged?", "*Number 40?* The man whose washing machine was *unplugged?*"),
    ("alfie", "Is this taxi going to Australia?", "Is this taxi going to *Australia?*"),
    ("narrator", "By bedtime, number forty had told the street chat. All ninety-four people.", "By *bedtime*, *number 40* had told the *street chat*. All *94 people*."),
    ("dave", "Thirty-five pounds, and the whole street knows anyway!", "*£35*, and the *whole street* knows *anyway!*"),
    ("sue", "Nobody leaves the group chat, Dave.", "*Nobody leaves* the *group chat*, Dave."),
    ("narrator", "Fund: four hundred and eighty-one pounds. Happiness: ninety out of a hundred. House: sixty-five.", "Fund: *£481*. Happiness: *90/100*. House: *65/100*."),
    ("ellie", "Everyone wants to see my video. I'm finally famous!", "*Everyone* wants to see *my video.* I'm *finally famous!*"),
    ("sue", "Look! The town's Christmas video contest. The funniest video wins a hundred and fifty pounds!", "*Look!* The town's *Christmas video contest.* The *funniest video* wins *£150!*"),
    ("narrator", "A: Dad washing his keys. Funniest, but the whole town sees it. B: Alfie feeding Kevin. Sweet, but is it funny? Or C: a new video starring Crumbs. Anything could happen.", "*A*: *Dad washing his keys.* *Funniest*, but the *whole town* sees it. *B*: *Alfie feeding Kevin.* *Sweet*, but is it *funny?* Or *C*: a *new video* starring *Crumbs.* *Anything* could happen."),
    ("ellie", "Pick A! It's comedy gold!", "Pick *A!* It's *comedy gold!*"),
    ("alfie", "Pick B! Kevin's a star!", "Pick *B!* *Kevin's* a *star!*"),
    ("dave", "Pick C! Anything but A!", "Pick *C!* *Anything* but *A!*"),
    ("narrator", "Comment A, B or C, or Crumbs chooses again. Day eighteen, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses *again*. *Day 18*, tomorrow."),
]

V = Video(
    "pennys-ep17", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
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
HAY = (232, 196, 90)
HAY_D = (196, 156, 60)
CARROT = (250, 140, 40)
CAR_RED = (214, 84, 74)
BLANKETS = [(214, 170, 110), (120, 170, 140), (200, 120, 110)]
NIGHT, NIGHT_L = (28, 36, 72), (48, 60, 110)
TARMAC = (64, 66, 76)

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

def opoly(p, pts, fill, ow=5):
    """Polygon with an outline: an expanded copy in OUT underneath."""
    mx = sum(x for x, _ in pts) / len(pts); my = sum(y for _, y in pts) / len(pts)
    big = []
    for x, y in pts:
        dx, dy = x - mx, y - my
        d = math.hypot(dx, dy) or 1
        big.append((x + dx / d * ow, y + dy / d * ow))
    p.poly(big, OUT)
    p.poly(pts, fill)

# ---------------- props ----------------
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
    p.poly([(x + 36 * s, y + 40 * s), (x + 114 * s, y + 96 * s), (x + 26 * s, y + 56 * s)], KEV)                 # tail
    E(x + 6 * s, y + 80 * s, 66 * s, 18 * s, shade(KEV, .85), ow)                                              # feet
    E(x, y, 56 * s, 78 * s, KEV, ow)                                                                            # body
    E(x - 6 * s, y + 14 * s, 32 * s, 50 * s, KEV_BELLY, 0)                                                     # belly
    wig = math.sin(t * 6) * 4 * s
    for k, sx in enumerate((-14, 14)):
        E(x - 30 * s + sx * s, y - 128 * s + (wig if k else -wig), 12 * s, 30 * s, KEV, ow)                    # ears
        p.ell([x - 30 * s + sx * s - 5 * s, y - 146 * s, x - 30 * s + sx * s + 5 * s, y - 112 * s], fill=KEV_BELLY)
    E(x - 30 * s, y - 90 * s, 36 * s, 30 * s, KEV, ow)                                                          # head
    jaw = 3 * s * abs(math.sin(t * 14)) * chew
    E(x - 60 * s, y - 80 * s + jaw, 18 * s, 13 * s, KEV_BELLY, 0)                                              # snout
    p.circle(x - 74 * s, y - 84 * s + jaw, 6 * s, fill=INK)                                                     # nose
    blink = (t % 3.3) < 0.12
    if blink:
        p.line([(x - 44 * s, y - 98 * s), (x - 30 * s, y - 98 * s)], INK, max(2, 3 * s))
    else:
        p.circle(x - 37 * s, y - 98 * s, 7 * s, fill=INK)
        p.circle(x - 35 * s, y - 100 * s, 2.5 * s, fill=WHITE)
    p.arc([x - 70 * s, y - 82 * s + jaw, x - 48 * s, y - 66 * s + jaw], 20, 150, OUT, max(2, 3 * s))           # smile
    E(x - 38 * s, y - 24 * s, 9 * s, 20 * s, KEV, ow)                                                          # little arms
    E(x - 18 * s, y - 20 * s, 9 * s, 20 * s, shade(KEV, .9), ow)
    return x - 74 * s, y - 80 * s                                                                               # his nose

def car_keys(p, cx, cy, s, ang=0.0):
    """Dave's car keys: a ring, a black fob and a silver key."""
    R = rot(cx, cy, ang)
    p.circle(*R(0, 0), 20 * s, outline=OUT, width=max(3, int(9 * s)))
    p.circle(*R(0, 0), 20 * s, outline=SILVER, width=max(2, int(5 * s)))
    def box(x0, y0, x1, y1, col, grow=0):
        p.poly([R(x0 - grow, y0 - grow), R(x1 + grow, y0 - grow), R(x1 + grow, y1 + grow), R(x0 - grow, y1 + grow)], col)
    box(14 * s, -16 * s, 70 * s, 16 * s, OUT, 4)                      # fob
    box(14 * s, -16 * s, 70 * s, 16 * s, (40, 44, 56))
    p.circle(*R(48 * s, 0), 7 * s, fill=RED)
    box(-14 * s, 14 * s, 10 * s, 76 * s, OUT, 3)                      # key blade
    box(-14 * s, 14 * s, 10 * s, 76 * s, SILVER)
    box(-14 * s, 40 * s, -4 * s, 48 * s, OUT)
    box(-14 * s, 58 * s, -6 * s, 64 * s, OUT)

def padlock(p, cx, cy, s, col=RED):
    p.arc([cx - 16 * s, cy - 34 * s, cx + 16 * s, cy + 2 * s], 180, 360, OUT, max(4, int(11 * s)))
    p.arc([cx - 16 * s, cy - 34 * s, cx + 16 * s, cy + 2 * s], 180, 360, SILVER, max(3, int(6 * s)))
    p.rr([cx - 24 * s - 3, cy - 14 * s - 3, cx + 24 * s + 3, cy + 22 * s + 3], 6 * s, fill=OUT)
    p.rr([cx - 24 * s, cy - 14 * s, cx + 24 * s, cy + 22 * s], 5 * s, fill=col)
    p.circle(cx, cy + 2 * s, 5 * s, fill=OUT)

def washer(p, cx, cy, s, t, broken=False, keys=False, spin=True, locked=False, filt=0.0, disp=None):
    """The zoo's front-loader. broken: smoke + ERR. keys: Dave's keys going round with the blankets."""
    P.orr(p, [cx - 70 * s, cy - 84 * s, cx + 70 * s, cy + 84 * s], 12 * s, (236, 236, 240), ow=4)
    p.rect([cx - 70 * s, cy - 84 * s, cx + 70 * s, cy - 52 * s], fill=(200, 204, 212))
    p.rr([cx + 2 * s, cy - 78 * s, cx + 62 * s, cy - 58 * s], 4 * s, fill=INK)
    if broken:
        if (t % 0.8) < 0.5:
            p.text((cx + 32 * s, cy - 68 * s), "ERR", f2("dm", max(8, int(16 * s))), RED)
    else:
        p.text((cx + 32 * s, cy - 68 * s), disp or "SPIN", f2("dm", max(8, int(15 * s))), GREEN)
    if locked:
        padlock(p, cx - 40 * s, cy - 66 * s, 0.42 * s)
    else:
        p.circle(cx - 50 * s, cy - 68 * s, 7 * s, fill=(150, 156, 166))
        p.circle(cx - 28 * s, cy - 68 * s, 7 * s, fill=(150, 156, 166))
    shake = 3 * math.sin(t * 40) if (spin and not broken) else 0
    dc = (cx + shake * 0.4, cy + 14 * s)
    P.ocircle(p, dc[0], dc[1], 46 * s, (90, 96, 112), ow=4, shaded=False)
    p.circle(dc[0], dc[1], 36 * s, fill=(150, 200, 230))
    a0 = t * 7 if (spin and not broken) else 0.4
    for j in range(3):   # zoo blankets going round
        a = a0 + j * math.tau / 3
        px, py = dc[0] + 17 * s * math.cos(a), dc[1] + 17 * s * math.sin(a)
        p.rr([px - 13 * s, py - 9 * s, px + 13 * s, py + 9 * s], 5 * s, fill=BLANKETS[j])
    if keys:
        a = a0 + math.pi / 3
        car_keys(p, dc[0] + 12 * s * math.cos(a), dc[1] + 12 * s * math.sin(a), 0.3 * s, a * 1.3)
    for j in range(2):   # glass shine
        p.arc([dc[0] - 30 * s, dc[1] - 30 * s, dc[0] + 30 * s, dc[1] + 30 * s], 200 + j * 12, 232 + j * 12, (235, 248, 252), max(2, int(4 * s)))
    # filter flap, bottom left
    fx0, fy0 = cx - 62 * s, cy + 66 * s
    p.rect([fx0, fy0, fx0 + 26 * s, fy0 + 14 * s], fill=(60, 64, 76))
    if filt > 0:
        ang = 1.4 * eo(clamp(filt))
        R = rot(fx0, fy0 + 14 * s, ang)
        p.poly([R(0, -14 * s), R(26 * s, -14 * s), R(26 * s, 0), R(0, 0)], (180, 184, 194))
    else:
        p.rect([fx0, fy0, fx0 + 26 * s, fy0 + 14 * s], fill=(180, 184, 194))
        p.line([(fx0 + 4 * s, fy0 + 7 * s), (fx0 + 22 * s, fy0 + 7 * s)], (120, 124, 134), max(2, int(2 * s)))
    if broken:
        for j in range(3):   # smoke
            q = (t * 0.8 + j / 3) % 1
            p.circle(cx - 30 * s + j * 30 * s, cy - 96 * s - 60 * s * q, (14 + 10 * q) * s, fill=(170, 172, 180))
    elif spin:
        p.line([(cx - 80 * s + shake, cy + 70 * s), (cx - 96 * s + shake, cy + 70 * s)], OUT, 4)
        p.line([(cx + 80 * s - shake, cy + 70 * s), (cx + 96 * s - shake, cy + 70 * s)], OUT, 4)
    return dc

def carrot(p, x, y, s, ang, k=1.0):
    """A carrot held at (x, y), pointing along ang; k = how much is left."""
    if k <= 0.02: return
    R = rot(x, y, ang)
    L_ = 120 * s * k
    for j, da in enumerate((-0.5, 0.0, 0.5)):   # leaves
        p.line([R(0, 0), R(-40 * s * math.cos(da), -40 * s * math.sin(da))], OUT, int(12 * s))
        p.line([R(0, 0), R(-40 * s * math.cos(da), -40 * s * math.sin(da))], (80, 170, 80), int(7 * s))
    opoly(p, [R(0, -17 * s), R(L_, -4 * s * k), R(L_, 4 * s * k), R(0, 17 * s)], CARROT, 4)
    for j in range(3):
        u = 0.25 + j * 0.22
        if u * 120 * s < L_:
            p.line([R(u * 120 * s, -10 * s), R(u * 120 * s + 8 * s, -4 * s)], shade(CARROT, .75), max(2, int(3 * s)))

def car(p, x, yf, s, t, col=CAR_RED, taxi=False):
    """A small hatchback, side view, facing left. x = centre, yf = ground."""
    if taxi:
        P.orr(p, [x - 40 * s, yf - 268 * s, x + 40 * s, yf - 236 * s], 8 * s, YEL, ow=4)
        p.text((x, yf - 252 * s), "TAXI", f2("anton", max(8, int(24 * s))), INK)
    opoly(p, [(x - 120 * s, yf - 146 * s), (x - 70 * s, yf - 232 * s), (x + 130 * s, yf - 232 * s), (x + 180 * s, yf - 146 * s)], shade(col, .92), 5)
    p.poly([(x - 98 * s, yf - 150 * s), (x - 60 * s, yf - 218 * s), (x + 20 * s, yf - 218 * s), (x + 20 * s, yf - 150 * s)], (170, 214, 240))
    p.poly([(x + 34 * s, yf - 150 * s), (x + 34 * s, yf - 218 * s), (x + 122 * s, yf - 218 * s), (x + 160 * s, yf - 150 * s)], (170, 214, 240))
    P.orr(p, [x - 210 * s, yf - 156 * s, x + 210 * s, yf - 44 * s], 38 * s, col, ow=5)
    p.rr([x - 200 * s, yf - 100 * s, x + 200 * s, yf - 88 * s], 6 * s, fill=shade(col, .8))
    p.line([(x + 26 * s, yf - 150 * s), (x + 26 * s, yf - 50 * s)], shade(col, .7), max(2, int(4 * s)))
    p.rr([x - 20 * s, yf - 128 * s, x + 6 * s, yf - 120 * s], 3 * s, fill=shade(col, .6))
    p.circle(x - 196 * s, yf - 124 * s, 15 * s, fill=(255, 236, 150))
    p.rr([x + 194 * s, yf - 140 * s, x + 208 * s, yf - 112 * s], 4 * s, fill=RED)
    for wx in (x - 128 * s, x + 128 * s):
        P.ocircle(p, wx, yf - 44 * s, 44 * s, (40, 42, 50), ow=4, shaded=False)
        p.circle(wx, yf - 44 * s, 20 * s, fill=SILVER)
        a = -t * 2
        p.line([(wx + 14 * s * math.cos(a), yf - 44 * s + 14 * s * math.sin(a)), (wx - 14 * s * math.cos(a), yf - 44 * s - 14 * s * math.sin(a))], (120, 124, 134), max(2, int(4 * s)))

def car_park(p, t, zoo_sign=True):
    p.rect([0, 300, 1080, 920], fill=NIGHT)
    for i in range(16):
        x = (i * 151) % 1060 + 10; y = 330 + (i * 83) % 260
        tw = 0.5 + 0.5 * math.sin(t * 3 + i * 1.7)
        p.circle(x, y, 2 + 2 * tw, fill=WHITE)
    if zoo_sign:
        p.rr([80, 500, 120, 920], 6, fill=(110, 80, 60)); p.rr([400, 500, 440, 920], 6, fill=(110, 80, 60))
        p.rr([60, 440, 460, 520], 16, fill=(60, 140, 90), shadow=True)
        p.text((260, 481), "THE ZOO", f2("anton", 54), WHITE)
        for i in range(9):
            on = 0.5 + 0.5 * math.sin(t * 4 + i)
            p.circle(80 + i * 45, 540 + 10 * math.sin(i * 1.1), 7, fill=BULBS[i % 5] if on > 0.3 else shade(BULBS[i % 5], .6))
    # lamp post with glow
    with p.flat():
        for i in range(10):
            k = 0.03 + i * 0.03
            p.circle(990, 520, 160 - i * 14, fill=tuple(int(a + (b - a) * k) for a, b in zip(NIGHT, (255, 226, 150))))
    p.rect([984, 520, 996, 920], fill=OUT)
    p.rr([950, 500, 1030, 530], 10, fill=(70, 74, 86))
    p.rect([0, 900, 1080, 1170], fill=TARMAC)
    for x in range(-20, 1080, 260):
        p.poly([(x, 1170), (x + 40, 920), (x + 52, 920), (x + 14, 1170)], (220, 220, 210))


# ---------------- Day 17 props ----------------
GLITTER = [(255, 120, 200), (255, 214, 80), (120, 230, 255), (250, 250, 255), (190, 140, 255)]
BEAN = (222, 92, 44)
TAXI_YEL = (255, 200, 60)
CHAT_G = (60, 140, 90)
CAP = (90, 96, 110)

OPTIONS = [("A", "Dad's key video", "FUNNIEST, BUT EVERYONE SEES"),
           ("B", "Alfie feeds Kevin", "SWEET, BUT IS IT FUNNY?"),
           ("C", "New Crumbs video", "ANYTHING COULD HAPPEN")]
MINI = [("A", "DAD WASHES HIS KEYS", "FUNNIEST"),
        ("B", "ALFIE FEEDS KEVIN", "SWEET"),
        ("C", "NEW CRUMBS VIDEO", "RISKY")]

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

def night_window(p, t):
    """Paint the living-room window as night (stars, moon)."""
    p.rect([110, 378, 380, 622], fill=NIGHT)
    for i in range(7):
        x = 125 + (i * 53) % 240; y = 392 + (i * 37) % 210
        p.circle(x, y, 2 + 1.5 * (0.5 + 0.5 * math.sin(t * 3 + i)), fill=WHITE)
    p.circle(330, 420, 22, fill=(250, 244, 220)); p.circle(320, 414, 22, fill=NIGHT)
    p.rect([240, 378, 250, 622], fill=(236, 230, 216)); p.rect([110, 495, 380, 505], fill=(236, 230, 216))
    for x0 in (50, 380):
        p.rr([x0, 340, x0 + 70, 700], 26, fill=(196, 84, 84))
        p.rr([x0 + 12, 340, x0 + 30, 700], 10, fill=(176, 70, 70))

def home(p, t, night=False):
    P.living_room(p, t, FUND / 1000)
    if night:
        night_window(p, t)
    ceiling_beans(p, t)

def big_phone(p, cx, cy, s, t, k=1.0, rec=True):
    """Ellie's phone, playing her video: Dad's keys going round in the zoo's washing machine."""
    k = eback(clamp(k))
    if k <= 0.02: return
    w, h = 250 * s * k, 400 * s * k
    p.rr([cx - w / 2 - 6, cy - h / 2 - 6, cx + w / 2 + 6, cy + h / 2 + 6], 34 * s * k, fill=OUT, shadow=True)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 30 * s * k, fill=(30, 34, 44))
    if k < 0.9: return
    sx0, sy0, sx1, sy1 = cx - w / 2 + 14 * s, cy - h / 2 + 40 * s, cx + w / 2 - 14 * s, cy + h / 2 - 40 * s
    p.rect([sx0, sy0, sx1, sy1], fill=(176, 212, 196))
    washer(p, cx, cy + 20 * s, 1.05 * s, t, keys=True, locked=True, disp="3:00")
    if rec:
        if (t % 1.0) < 0.6:
            p.circle(sx0 + 24 * s, sy0 + 26 * s, 10 * s, fill=RED)
        p.text((sx0 + 42 * s, sy0 + 26 * s), "REC", f2("anton", max(10, int(30 * s))), RED, anchor="lm")
    p.rr([sx0, sy1 - 44 * s, sx1, sy1], 0, fill=(20, 24, 34))
    p.text((cx, sy1 - 22 * s), "DAD WASHED HIS KEYS", f2("anton", max(10, int(22 * s))), YEL)

def driver_head(p, x, y, s, t):
    """The taxi driver: No. 40, flat cap, big grin (non-speaking)."""
    P.ocircle(p, x, y, 30 * s, P.SKIN, ow=4, shaded=False)
    p.rr([x - 34 * s, y - 34 * s, x + 30 * s, y - 14 * s], 8 * s, fill=CAP)          # flat cap
    p.rr([x - 48 * s, y - 22 * s, x - 10 * s, y - 12 * s], 5 * s, fill=shade(CAP, .8))  # peak (he faces left)
    p.circle(x - 12 * s, y - 4 * s, 4 * s, fill=INK)
    p.arc([x - 26 * s, y - 2 * s, x + 2 * s, y + 18 * s], 20, 160, OUT, max(2, int(4 * s)))

def unplugged_washer(p, cx, cy, s, t):
    """No. 40's washing machine (Days 5 and 8): it was just unplugged."""
    washer(p, cx, cy, s, t, spin=False, disp="OFF")
    # cord running out of the back, plug lying on the floor
    p.line([(cx + 70 * s, cy + 60 * s), (cx + 100 * s, cy + 80 * s), (cx + 130 * s, cy + 74 * s)], OUT, max(4, int(8 * s)))
    p.rr([cx + 126 * s, cy + 62 * s, cx + 156 * s, cy + 86 * s], 5 * s, fill=WHITE, outline=OUT, width=4)
    for dy in (-6, 6):
        p.line([(cx + 156 * s, cy + 74 * s + dy * s), (cx + 172 * s, cy + 74 * s + dy * s)], SILVER, max(3, int(5 * s)))

def meter(p, cx, cy, val, k=1.0):
    k = eback(clamp(k))
    if k <= 0.02: return
    w = 300 * k
    p.rr([cx - w / 2, cy - 42 * k, cx + w / 2, cy + 42 * k], 18 * k, fill=(20, 24, 34), outline=TAXI_YEL, width=5, shadow=True)
    if k > 0.9:
        p.text((cx, cy + 2), f"METER £{val:.2f}", f2("anton", 46), (255, 120, 90))

def chat_card(p, t, t0, msgs, seen, cx=540, top=350):
    """The street group chat, wide: [(time shown, sender, text)], plus a 'SEEN BY' counter."""
    k = eback(prog(t, t0, t0 + 0.4))
    if k <= 0: return
    w = 900 * k
    p.rr([cx - w / 2, top, cx + w / 2, top + 390], 34, fill=(240, 244, 250), outline=OUT, width=5, shadow=True)
    if k < 0.9: return
    p.rr([cx - 450, top, cx + 450, top + 80], 34, fill=CHAT_G)
    p.rect([cx - 450, top + 44, cx + 450, top + 80], fill=CHAT_G)
    p.text((cx, top + 42), "STREET CHAT · 94 PEOPLE", f2("anton", 44), WHITE)
    for i, (tm, who, txt) in enumerate(msgs):
        q = eback(prog(t, tm, tm + 0.3))
        if q <= 0: continue
        y = top + 140 + i * 92
        tw = (17 * len(txt) + 170) * q
        p.rr([cx - 420, y - 34, cx - 420 + tw, y + 34], 26, fill=(214, 222, 234))
        if q > 0.9:
            p.text((cx - 396, y), who, f2("anton", 30), CHAT_G, anchor="lm")
            p.text((cx - 396 + 120, y), txt, f2("dm", 30), INK, anchor="lm")
    if seen > 0:
        p.text((cx + 420, top + 362), f"SEEN BY {int(seen)}", f2("dm", 28), (90, 96, 110), anchor="rm")

def contest_card(p, t, t0, cx=540, top=350):
    k = eback(prog(t, t0, t0 + 0.4))
    if k <= 0: return
    w = 860 * k
    p.rr([cx - w / 2, top, cx + w / 2, top + 330], 36, fill=(150, 40, 60), outline=YEL, width=6, shadow=True)
    if k < 0.9: return
    p.text((cx, top + 58), "TOWN CHRISTMAS VIDEO CONTEST", f2("anton", 52), WHITE)
    p.text((cx, top + 128), "FUNNIEST VIDEO WINS", f2("dm", 40), (255, 220, 200))
    sc = 1 + 0.05 * math.sin(t * 5)
    p.text((cx, top + 206), "£150", f2("anton", int(104 * sc)), YEL)
    p.text((cx, top + 290), "ENTRIES CLOSE TOMORROW", f2("dm", 32), WHITE)
    for j, (sx, sy) in enumerate([(cx - 380, top + 206), (cx + 380, top + 206)]):
        sparkle(p, sx, sy, 18 + 8 * math.sin(t * 5 + j * 2), fill=YEL)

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
        washer(p, x, y, 0.62 * s, t, keys=True, locked=True, disp="3:00")
    elif L_ == "B":
        nose = kevin(p, x + 20 * s, y + 40 * s, 0.5 * s, t, chew=1.0)
        carrot(p, nose[0] - 70 * s, nose[1] + 10 * s, 0.5 * s, 0.0, 0.8)
    else:
        kanga_crumbs(p, x + 40 * s, y + 70 * s, 0.38 * s, t, hop=hop_y(t, 14, 6.0))

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    pill(p, 850, 192, "VIDEO CONTEST: £150", 1.0, bg=RED, fg=WHITE, size=24)

# ---------------- timings ----------------
def T():
    return dict(
        filmed=at(0, "filmed"),
        win=at(0, "win"),
        nobody1=at(1, "Nobody"),
        follow=at(2, "Follow") - 0.45,
        crumbs=at(3, "Crumbs chose"),
        b=at(3, "B."),
        taxi=at(3, "taxi"),
        driver=at(4, "driver"),
        unplugged=at(5, "unplugged"),
        australia=at(6, "Australia"),
        bedtime=at(7, "bedtime"),
        told=at(7, "told"),
        all94=at(7, "All"),
        anyway=at(8, "anyway"),
    )

@V.sounds
def sounds(L):
    tm = T()
    out = [(0.02, "thud"), (0.5, "pop"), (0.8, "pop"), (1.1, "pop"), (tm["win"], "cash"), (3.0, "whoosh")]
    out += [(tm["nobody1"], "boing")]
    out += [(at(2, "Which"), "pop"), (tm["follow"], "ding")]
    out += [(L(3)[0] + 0.3, "pop"), (tm["crumbs"], "boing"), (tm["b"], "ding"), (tm["taxi"] + 0.4, "cash")]
    out += [(L(4)[0] + 0.1, "whoosh"), (tm["driver"], "thud"), (L(5)[0] + 0.05, "boing"), (tm["unplugged"], "pop")]
    out += [(tm["australia"], "boing")]
    out += [(tm["bedtime"], "pop"), (tm["told"], "pop"), (tm["told"] + 0.9, "pop"), (tm["all94"], "thud")]
    out += [(L(8)[0] + 0.1, "cash"), (tm["anyway"], "thud"), (L(9)[0] + 0.05, "ding")]
    out += [(at(10, "Fund"), "ding"), (at(10, "Happiness") + 0.6, "pop"), (at(10, "House"), "pop")]
    out += [(L(11)[0] + 0.1, "ding"), (at(11, "famous"), "boing"), (L(12)[0] + 0.05, "ding"), (at(12, "a hundred"), "cash")]
    out += [(at(13, "A:"), "pop"), (at(13, "B:") - 0.1, "pop"), (at(13, "Or C") - 0.1, "pop"), (at(13, "Anything"), "boing")]
    out += [(L(14)[0] + 0.05, "ding"), (L(15)[0] + 0.05, "ding"), (L(16)[0] + 0.05, "thud")]
    out += [(L(17)[0] + 0.1, "pop"), (at(17, "or Crumbs"), "boing"), (at(17, "Day eighteen"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0, 2)
def hook(p, t, L):
    tm = T()
    a1, e1 = L(1); a2, e2 = L(2)
    yf = 1150
    home(p, t)
    # Dad, horrified, on the left
    dx, ds = 205, 0.78
    P.dave(p, dx, yf, ds, "shock" if t < a1 + 1.0 else "worried", t, wave=1, talk=V.talk(t, "dave"))
    sweat(p, dx + 90, 790, 0.85, t)
    # Ellie on the right, holding up her video
    ex, es = 860, 0.78
    P.ellie(p, ex, yf, es, "grin", t, talk=V.talk(t, "ellie"))
    big_phone(p, 560, 930, 1.0, t, 1.0)
    pill(p, 560, 722, "£150?", prog(t, tm["win"], tm["win"] + 0.3), bg=GREEN, fg=WHITE, size=40)
    if a1 - 0.1 < t < a2 + 0.6:
        pill(p, 300, 1112, "NOBODY SEES THAT!", prog(t, a1, a1 + 0.3), bg=RED, fg=WHITE, size=34)
    # title card with the A/B/C choice inside it from the very first frames, then the rows rise to the top
    slide = eio(prog(t, 3.0, 3.5))
    hi = {}
    for L_, word in (("A", "Which"), ("B", "decide"), ("C", "end.")):
        tt = at(2, word)
        hi[L_] = prog(t, tt - 0.05, tt + 0.1) * (1 - prog(t, tt + 0.6, tt + 0.8))
    if slide < 1:
        y0, dx2 = 330, -1200 * slide
        p.rect([0 + dx2, y0, 1080 + dx2, 900], fill=(11, 18, 32, 235))
        p.text((540 + dx2, y0 + 62), "DAY 17", f2("anton", 104), YEL)
        p.text((540 + dx2, y0 + 158), "£150 FOR THE FUNNIEST VIDEO", f2("anton", 68), WHITE)
        p.text((540 + dx2, y0 + 238), "WHICH ONE DO WE SEND? PICK ONE:", f2("dm", 42), (255, 190, 120))
    fol = t >= tm["follow"]
    choice_rows(p, t, [3.15, 0.3, 0.55, 0.8], "FOLLOW SO YOU NEVER MISS A VOTE" if fol else "YOU DECIDE AT THE END",
                hdr_bg=YEL if fol else (20, 30, 50), hdr_fg=INK if fol else YEL,
                dy=176 * (1 - slide), hi=hi, size=44 if fol else 50)

@V.scene(3)
def result(p, t, L):
    tm = T()
    a3, e3 = L(3)
    p.text((540, 362), "NOBODY VOTED...", f2("anton", 80), YEL)
    pill(p, 540, 442, "SO CRUMBS CHOSE", prog(t, a3 + 0.6, a3 + 0.9), bg=WHITE, size=40)
    # three cards on the floor; Crumbs hops in and sits on B
    cards = [("A", 220), ("B", 540), ("C", 860)]
    sat = prog(t, tm["b"] - 0.6, tm["b"])
    for i, (L_, x) in enumerate(cards):
        q = eback(prog(t, a3 + 0.1 + i * 0.15, a3 + 0.4 + i * 0.15))
        if q <= 0: continue
        lift = 16 * eback(prog(t, tm["b"], tm["b"] + 0.3)) if L_ == "B" else 0
        y = 800 - lift
        p.rr([x - 135 * q, y - 120 * q, x + 135 * q, y + 120 * q], 30, fill=P.OPT_COLS[L_], outline=WHITE if (L_ == "B" and t > tm["b"]) else None, width=8, shadow=True)
        if q > 0.9:
            p.text((x, y - 30), L_, f2("anton", 120), INK if not (L_ == "B" and t > tm["b"]) else (40, 40, 50))
    labels = ["WAIT IN CAFÉ", "TAXI HOME", "STREET CHAT"]
    for i, (L_, x) in enumerate(cards):
        q = prog(t, a3 + 0.5 + i * 0.15, a3 + 0.8 + i * 0.15)
        if q > 0:
            p.text((x, 885), labels[i], f2("dm", 30), INK)
    # Crumbs the kanga-dog: hops from the left and lands on B
    cx = lerp(-120, 575, eio(sat)) if t < tm["b"] else 575
    hop = (60 * abs(math.sin(math.pi * 3 * sat)) if sat < 1 else hop_y(t, 8, 3.0))
    kanga_crumbs(p, cx, 685 - (16 * eback(prog(t, tm["b"], tm["b"] + 0.3)) if t > tm["b"] else 0), 0.45, t, hop=hop)
    pill(p, 540, 975, "CRUMBS CHOSE B: TAXI HOME", prog(t, tm["b"] + 0.1, tm["b"] + 0.4), bg=P.OPT_COLS["B"], size=40)
    P.money_pop(p, t, tm["taxi"] + 0.4, "-£35", x=540, y=1170, colour=RED)
    if t > tm["taxi"] + 1.6:
        pill(p, 540, 1080, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, tm["taxi"] + 1.6, tm["taxi"] + 1.9), bg=WHITE, size=28)
    for j, (sx, sy) in enumerate([(160, 370), (920, 370)]):
        sparkle(p, sx, sy, 14 + 6 * math.sin(t * 5 + j * 1.7), fill=YEL)

@V.scene(4, 6)
def taxi(p, t, L):
    tm = T()
    a4, e4 = L(4); a5, e5 = L(5); a6, e6 = L(6)
    yf = 1150
    car_park(p, t)
    # the taxi pulls up, facing left
    cxp = lerp(1400, 600, eo(prog(t, a4 - 0.3, a4 + 0.9)))
    car(p, cxp, 1110, 1.25, t * (1 - prog(t, a4 + 0.6, a4 + 1.0)), col=TAXI_YEL, taxi=True)
    s = 1.25
    driver_head(p, cxp - 32 * s, 1110 - 180 * s, s, t)
    # the meter ticks up to £35
    val = 35.0 * eo(prog(t, a4 + 0.4, e6))
    meter(p, 790, 640, val, prog(t, a4 + 0.5, a4 + 0.8))
    if t > tm["driver"] - 0.1:
        q = eback(prog(t, tm["driver"] - 0.1, tm["driver"] + 0.25))
        p.circle(cxp - 32 * s, 1110 - 184 * s, 60 * q, outline=RED, width=7)
        pill(p, cxp - 40, 720, "DRIVER: NO. 40", prog(t, tm["driver"] + 0.1, tm["driver"] + 0.4), bg=RED, fg=WHITE, size=34)
    # Dad on the left, shocked
    dx, ds = 165, 0.8
    P.dave(p, dx, yf, ds, "shock" if t > tm["driver"] else "worried", t, talk=V.talk(t, "dave"))
    # flashback bubble: No. 40's machine (Days 5 and 8) was just unplugged
    tbub = at(5, "The man") - 0.2
    k = eback(prog(t, tbub, tbub + 0.35)) * (1 - prog(t, e5 + 0.1, e5 + 0.3))
    if k > 0:
        bx, by, br = 330, 500, 150 * k
        p.circle(bx, by, br + 7, fill=WHITE)
        p.circle(bx, by, br, fill=(214, 222, 234))
        if k > 0.9:
            unplugged_washer(p, bx - 30, by - 10, 0.95, t)
            pill(p, bx, by + 170, "UNPLUGGED. TWICE.", 1.0, bg=YEL, size=30)
    # Alfie pops up on the right: "Is this taxi going to Australia?"
    if t > a6 - 0.4:
        ax, as_ = 965, 0.7
        rise = 1 - eo(prog(t, a6 - 0.4, a6))
        hop = hop_y(t, 18, 7.0)
        P.alfie(p, ax, yf + 300 * rise - hop, as_, "grin", t, wave=1, talk=V.talk(t, "alfie"))
        q = eback(prog(t, tm["australia"], tm["australia"] + 0.3))
        if q > 0:
            bx, by = 800, 450
            p.rr([bx - 190 * q, by - 60 * q, bx + 190 * q, by + 60 * q], 30, fill=WHITE, shadow=True)
            if q > 0.9:
                p.text((bx, by), "AUSTRALIA?", f2("anton", 54), (214, 120, 60))

@V.scene(7, 9)
def chat(p, t, L):
    tm = T()
    a7, e7 = L(7); a8, e8 = L(8); a9, e9 = L(9)
    yf = 1150
    home(p, t, night=True)
    msgs = [(tm["told"], "NO. 40", "Just drove Dave home from the zoo"),
            (tm["told"] + 0.9, "NO. 40", "He WASHED his car keys!"),
            (tm["all94"] - 0.2, "BEV", "HA HA HA")]
    seen = 94 * eo(prog(t, tm["all94"] - 0.3, tm["all94"] + 0.6))
    chat_card(p, t, a7 - 0.1, msgs, seen)
    q = prog(t, tm["all94"] + 0.3, tm["all94"] + 0.6)
    pill(p, 540, 832, "94 PEOPLE KNOW", q, bg=RED, fg=WHITE, size=40)
    # Sue (phone) on the left, Dad on the right
    sx, ss = 230, 0.72
    P.sue(p, sx, yf, ss, "grin" if t > a9 - 0.1 else "neutral", t, hold="phone", talk=V.talk(t, "sue"))
    dx, ds = 830, 0.72
    P.dave(p, dx, yf, ds, "sad" if t > a8 else "worried", t, talk=V.talk(t, "dave"))
    if t > a8:
        sweat(p, dx + 84, 850, 0.85, t)
    P.money_pop(p, t, a8 + 0.1, "-£35", x=540, y=1080, colour=RED)
    if t > a8 + 1.3:
        pill(p, 540, 930, "£35 FOR NOTHING", prog(t, a8 + 1.3, a8 + 1.6), bg=WHITE, size=32)

@V.scene(10)
def stats(p, t, L):
    a10, e10 = L(10)
    tf = at(10, "Fund") - 0.3
    P.stats_panel(p, t, tf, [("MONEY", 48.1, GREEN, "£481.00"), ("HAPPINESS", 90, YEL, "90/100"), ("HOUSE", 65, ORANGE, "65/100")])
    th = at(10, "Happiness") + 0.6
    pill(p, 540, 990, "HAPPINESS -5: THE WHOLE STREET KNOWS", prog(t, th, th + 0.3), bg=YEL, size=30)
    ts = at(10, "House")
    pill(p, 540, 1085, "KEYS: BACK NEXT MORNING. VERY CLEAN.", prog(t, ts, ts + 0.3), bg=WHITE, size=30)

@V.scene(11, 12)
def contest(p, t, L):
    a11, e11 = L(11); a12, e12 = L(12)
    yf = 1150
    home(p, t)
    # Ellie on the left: everyone wants to see her video
    ex, es = 250, 0.82
    P.ellie(p, ex, yf, es, "grin", t, talk=V.talk(t, "ellie"))
    if t < a12 - 0.1:
        big_phone(p, 560, 620, 1.0, t, prog(t, a11 - 0.2, a11 + 0.2))
        tf = at(11, "famous")
        pill(p, 560, 380, "94 PEOPLE WANT TO SEE IT", prog(t, a11 + 0.3, a11 + 0.6), bg=YEL, size=34)
        if t > tf:
            for j, (sx_, sy_) in enumerate([(380, 470), (740, 470), (360, 760), (760, 760)]):
                sparkle(p, sx_, sy_, 16 + 8 * math.sin(t * 6 + j * 1.6), fill=YEL)
            pill(p, ex, 690, "FINALLY FAMOUS!", prog(t, tf, tf + 0.3), bg=(128, 92, 200), fg=WHITE, size=32)
    else:
        contest_card(p, t, a12 - 0.1)
    # Sue on the right, with the contest on her phone
    sx, ss = 830, 0.82
    P.sue(p, sx, yf, ss, "grin" if t > a12 else "neutral", t, hold="phone", wave=1 if t > a12 else 0, talk=V.talk(t, "sue"))

@V.scene(13, 17)
def vote(p, t, L):
    a13, e13 = L(13); a14, e14 = L(14); a15, e15 = L(15); a16, e16 = L(16); a17, _ = L(17)
    yf = 1150
    if t < a14 - 0.2:
        tA, tB, tC = at(13, "A:"), at(13, "B:"), at(13, "Or C")
        P.vote_card(p, t, tA - 0.6, "WHICH VIDEO DO WE SEND?", OPTIONS, gap=(tC - tA) / 2, top=306)
        for i, (tt, L_) in enumerate(zip([tA, tB, tC], "ABC")):
            q = eback(prog(t, tt + 0.1, tt + 0.5))
            if q <= 0: continue
            y = 306 + 190 + i * 210 + 90
            option_icon(p, L_, 900, y, q, t)
        tk = at(13, "Anything")
        pill(p, 540, 1124, "WINNER GETS £150", prog(t, tk, tk + 0.3), bg=GREEN, fg=WHITE, size=30)
        return
    home(p, t)
    if t < a16 - 0.2:
        # Ellie (team A) and Alfie (team B)
        ex, es = 260, 0.88
        P.ellie(p, ex, yf, es, "grin", t, talk=V.talk(t, "ellie"))
        pill(p, ex, 470, "TEAM A!", prog(t, a14 + 0.1, a14 + 0.4), bg=P.OPT_COLS["A"], size=48)
        if t > a14 + 0.6:
            pill(p, ex, 560, "COMEDY GOLD", prog(t, a14 + 0.6, a14 + 0.9), bg=YEL, size=32)
        if t > a15 - 0.2:
            ax, as_ = 800, 0.95
            hop = hop_y(t, 24, 7.0)
            P.alfie(p, ax, yf - hop, as_, "grin", t, wave=1, talk=V.talk(t, "alfie"))
            pill(p, ax, 470, "TEAM B!", prog(t, a15 + 0.1, a15 + 0.4), bg=P.OPT_COLS["B"], size=48)
            for j, hx_ in enumerate((660, 720, 880, 940)):
                q = ((t - a15) * 1.3 + j / 4) % 1
                heart(p, hx_, 640 - 110 * q, 16 * (1 - q) + 4)
        return
    if t < a17 - 0.2:
        # Dad (team C: anything but A!), with Crumbs
        dx, ds = 360, 0.95
        P.dave(p, dx, yf, ds, "worried", t, wave=1, talk=V.talk(t, "dave"))
        sweat(p, dx + 100, 600, 1.0, t)
        pill(p, dx - 20, 450, "TEAM C!", prog(t, a16 + 0.1, a16 + 0.4), bg=P.OPT_COLS["C"], size=48)
        tb = at(16, "Anything")
        pill(p, dx - 20, 540, "ANYTHING BUT A!", prog(t, tb, tb + 0.3), bg=RED, fg=WHITE, size=34)
        kanga_crumbs(p, 860, yf - 10, 0.62, t, hop=hop_y(t, 40, 6.0))
        return
    # everyone: comment A, B or C, with the choices on screen again
    tcr, td = at(17, "or Crumbs") - 0.3, at(17, "Day eighteen") - 0.5
    hdr = "COMMENT A, B OR C!" if t < tcr else ("OR CRUMBS CHOOSES AGAIN" if t < td else "DAY 18 TOMORROW")
    choice_rows(p, t, [a17 - 0.1, a17, a17 + 0.15, a17 + 0.3], hdr, hdr_bg=WHITE if t < tcr else (RED if t < td else YEL),
                hdr_fg=INK if t >= td or t < tcr else WHITE, top=340)
    xs, yf2, sc = (130, 320, 510, 700), 1150, 0.7
    P.sue(p, xs[1], yf2, sc, "grin", t, hold="phone")
    P.dave(p, xs[0], yf2, sc, "worried", t)
    P.ellie(p, xs[2], yf2, sc * .95, "grin", t, hold="phone")
    P.alfie(p, xs[3], yf2, sc * .95, "grin", t, wave=1)
    hx, hy = wave_hand(xs[3], yf2, sc * .95, t, ALFIE_DIMS)
    fist(p, (hx, hy), ALFIE_DIMS, sc * .95)
    kanga_crumbs(p, 940, yf2, 0.5, t, hop=hop_y(t, 30 if t > tcr else 10, 6.0))

if __name__ == "__main__":
    V.main()
