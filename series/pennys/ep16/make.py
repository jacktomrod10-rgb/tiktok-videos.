import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P

DAY = 16
FUND = 516.00         # C won 2-0-0: Dad fixed the zoo's washing machine for free tickets (£0, fund stays 516)
VOTES = {"A": 0, "B": 0, "C": 2}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "Dad's car keys are locked inside the zoo's washing machine. For three hours.", "Dad's *car keys* are locked inside the *zoo's washing machine*. For *3 hours*."),
    ("dave", "In my own test wash! And it's locked!", "In my *own test wash!* And it's *locked!*"),
    ("narrator", "Wait, taxi, or the street chat? You decide at the end. Follow, so you never miss a vote.", "*Wait*, *taxi*, or the *street chat*? You decide at the end. *Follow*, so you never miss a *vote*."),
    ("narrator", "But first: yesterday, you voted C. Dad fixed the zoo's washing machine for free tickets.", "But first: *yesterday*, you voted *C*. Dad fixed the *zoo's washing machine* for *free tickets*."),
    ("narrator", "Kevin's feeding was at five. At four fifty-eight, Dad found the problem in the filter.", "Kevin's *feeding* was at *5pm*. At *4:58*, Dad found the *problem* in the *filter*."),
    ("dave", "Hay, two feathers, and a rubber banana!", "*Hay*, *2 feathers*, and a *rubber banana!*"),
    ("ellie", "Told you. It's a zoo.", "*Told you.* It's a *zoo.*"),
    ("narrator", "It worked! They ran, and at five o'clock exactly, Alfie fed Kevin.", "It *worked!* They *ran*, and at *5 o'clock* exactly, *Alfie fed Kevin.*"),
    ("alfie", "Kevin! It's me! Your family!", "*Kevin!* It's *me!* Your *family!*"),
    ("sue", "Free tickets. That's sixty pounds we didn't spend!", "*Free tickets.* That's *£60* we *didn't spend!*"),
    ("narrator", "Fund: five hundred and sixteen pounds. Happiness: ninety-five out of a hundred. House: sixty-five.", "Fund: *£516*. Happiness: *95/100*. House: *65/100*."),
    ("narrator", "Then, back at the car: no keys. Dad had left them in the drum, and started a three-hour test wash.", "Then, back at the *car*: *no keys*. Dad had left them *in the drum*, and started a *3-hour test wash*."),
    ("narrator", "A: wait in the zoo cafe, twenty pounds on chips. B: a taxi home tonight, thirty-five pounds. Or C: ask the street chat for a free lift. But all ninety-four people will know.", "*A*: *wait* in the zoo *café*, *£20* on *chips*. *B*: a *taxi home* tonight, *£35*. Or *C*: ask the *street chat* for a *free lift*. But all *94 people* will *know*."),
    ("alfie", "Pick A! Chips!", "Pick *A!* *Chips!*"),
    ("sue", "Pick C. It's free! And it's my group chat.", "Pick *C*. It's *free!* And it's *my group chat.*"),
    ("dave", "Pick B! Nobody can know I washed my keys!", "Pick *B!* Nobody can know I *washed my keys!*"),
    ("ellie", "Dad. I filmed the whole thing.", "Dad. I *filmed* the *whole thing.*"),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day seventeen, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 17*, tomorrow."),
]

V = Video(
    "pennys-ep16", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
)


OPTIONS = [("A", "Wait in the café", "-£20 ON CHIPS, KEYS TONIGHT"),
           ("B", "Taxi home", "-£35, KEYS TOMORROW"),
           ("C", "Street chat lift", "FREE, BUT 94 PEOPLE KNOW")]
MINI = [("A", "WAIT IN THE CAFÉ", "-£20"),
        ("B", "TAXI HOME", "-£35"),
        ("C", "STREET CHAT LIFT", "FREE, 94 WILL KNOW")]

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

def hay(p, x, y, s, t=0.0):
    for col, wd in ((OUT, 9), (None, 5)):
        rng = random.Random(3)
        for k in range(11):
            a = -math.pi / 2 + rng.uniform(-1.1, 1.1)
            L_ = rng.uniform(28, 54) * s
            x0, y0 = x + rng.uniform(-14, 14) * s, y + rng.uniform(-6, 6) * s
            c = col or (HAY if k % 2 else HAY_D)
            p.line([(x0, y0), (x0 + math.cos(a) * L_, y0 + math.sin(a) * L_)], c, max(3, int(wd * s)))

def feather(p, x, y, s, ang, col=(250, 250, 255)):
    R = rot(x, y, ang)
    pts = [R(60 * s * math.cos(a), 16 * s * math.sin(a)) for a in [k * math.tau / 16 for k in range(16)]]
    opoly(p, pts, col, 4)
    p.line([R(-70 * s, 0), R(56 * s, 0)], (150, 150, 160), max(2, int(4 * s)))
    for k in range(-2, 3):
        p.line([R(k * 18 * s, 0), R(k * 18 * s + 10 * s, -13 * s)], (210, 210, 220), max(2, int(2 * s)))

def rubber_banana(p, x, y, s, ang):
    R = rot(x, y, ang)
    outer = [R(70 * s * math.cos(a), 40 * s * math.sin(a) - 10 * s) for a in [math.pi * (0.05 + 0.9 * k / 12) for k in range(13)]]
    inner = [R(58 * s * math.cos(a), 22 * s * math.sin(a) - 6 * s) for a in [math.pi * (0.95 - 0.9 * k / 12) for k in range(13)]]
    opoly(p, outer + inner, (255, 214, 60), 4)
    p.circle(*R(66 * s, 2 * s), 7 * s, fill=(110, 80, 40))
    p.circle(*R(-66 * s, 2 * s), 6 * s, fill=(110, 80, 40))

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

def chips(p, x, y, s):
    """A carton of chips, centred at (x, y)."""
    for j in range(7):
        cx_ = x - 42 * s + j * 14 * s
        top = y - 66 * s - (j % 3) * 12 * s
        p.rr([cx_ - 7 * s - 3, top - 3, cx_ + 7 * s + 3, y + 3], 4 * s, fill=OUT)
        p.rr([cx_ - 7 * s, top, cx_ + 7 * s, y], 3 * s, fill=(255, 214, 90))
    opoly(p, [(x - 56 * s, y - 24 * s), (x + 56 * s, y - 24 * s), (x + 40 * s, y + 60 * s), (x - 40 * s, y + 60 * s)], (214, 64, 70), 4)
    p.circle(x, y + 16 * s, 14 * s, fill=YEL)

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

def chat_phone(p, cx, cy, k, t, lines):
    """Sue's phone, open on the street group chat."""
    k = eback(clamp(k))
    if k <= 0.02: return
    w, h = 400 * k, 250 * k
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 30 * k, fill=(30, 34, 44), shadow=True)
    if k < 0.9: return
    p.rr([cx - w / 2 + 14, cy - h / 2 + 14, cx + w / 2 - 14, cy + h / 2 - 14], 20, fill=(240, 244, 250))
    p.rr([cx - w / 2 + 14, cy - h / 2 + 14, cx + w / 2 - 14, cy - h / 2 + 66], 20, fill=(60, 140, 90))
    p.rect([cx - w / 2 + 14, cy - h / 2 + 46, cx + w / 2 - 14, cy - h / 2 + 66], fill=(60, 140, 90))
    p.text((cx, cy - h / 2 + 41), "STREET CHAT · 94", f2("anton", 32), WHITE)
    for i, (txt, mine) in enumerate(lines):
        y = cy - 20 + i * 62
        tw = 18 * len(txt) + 40
        x0 = cx + w / 2 - 34 - tw if mine else cx - w / 2 + 34
        p.rr([x0, y - 24, x0 + tw, y + 24], 20, fill=(255, 160, 190) if mine else (214, 222, 234))
        p.text((x0 + tw / 2, y), txt, f2("dm", 26), INK)

def mini_vote(p, t, times, tf, top=330, dy=0.0, hi=None):
    """The A/B/C choice, early: header then three compact rows. At tf the header asks for a follow.
    dy pushes the rows down (they sit inside the title card first). hi = {letter: 0..1} highlight."""
    k = eback(prog(t, times[0], times[0] + 0.35))
    if k > 0:
        fol = t >= tf
        p.rr([540 - 450 * k, top, 540 + 450 * k, top + 80], 30, fill=YEL if fol else (20, 30, 50), shadow=True)
        if k > 0.9:
            if fol:
                p.text((540, top + 41), "FOLLOW SO YOU NEVER MISS A VOTE", f2("anton", 44), INK)
            else:
                p.text((540, top + 41), "YOU DECIDE AT THE END", f2("anton", 50), YEL)
    for i, (L_, title, eff) in enumerate(MINI):
        q = eback(prog(t, times[i + 1], times[i + 1] + 0.35))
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

def clock_pill(p, cx, cy, txt, k=1.0, urgent=False):
    k = eback(clamp(k))
    if k <= 0.02: return
    w = 300 * k
    p.rr([cx - w / 2, cy - 46 * k, cx + w / 2, cy + 46 * k], 22 * k, fill=(20, 24, 34), outline=RED if urgent else GREEN, width=5, shadow=True)
    if k > 0.9:
        p.text((cx, cy + 2), txt, f2("anton", 64), RED if urgent else GREEN)

# ---------------- backgrounds ----------------
def laundry_room(p, t):
    """The zoo's laundry room: tiled wall, a window onto the zoo's Christmas evening, blankets on a shelf."""
    p.rect([0, 300, 1080, 1010], fill=(176, 212, 196))
    for y in range(330, 1010, 60):
        p.line([(0, y), (1080, y)], (160, 196, 180), 3)
    for x in range(30, 1080, 60):
        p.line([(x, 300), (x, 1010)], (160, 196, 180), 3)
    # window onto the zoo at night
    p.rr([640, 340, 1010, 620], 14, fill=OUT)
    p.rect([652, 352, 998, 608], fill=NIGHT)
    p.rect([652, 540, 998, 608], fill=(40, 70, 60))
    for i in range(8):   # fairy lights outside
        x = 670 + i * 44
        on = 0.5 + 0.5 * math.sin(t * 4 + i)
        p.circle(x, 400 + 14 * math.sin(i * 1.3), 7, fill=BULBS[i % 5] if on > 0.3 else shade(BULBS[i % 5], .6))
    # a giraffe peeking in, chewing
    gx = 900
    p.rr([gx - 16, 470, gx + 16, 608], 10, fill=(230, 180, 80))
    p.ell([gx - 50, 432, gx + 24, 482], fill=(230, 180, 80))
    for (dx, dy) in [(-6, 500), (8, 540), (-4, 580)]:
        p.circle(gx + dx, dy, 7, fill=(170, 110, 50))
    p.circle(gx - 22, 448, 5, fill=INK)
    p.line([(gx + 6, 436), (gx + 12, 416)], (170, 110, 50), 5)
    p.rect([640, 476, 1010, 488], fill=OUT); p.rect([818, 340, 830, 620], fill=OUT)
    # sign
    p.rr([90, 350, 470, 426], 14, fill=(60, 140, 90), shadow=True)
    p.text((280, 389), "ZOO LAUNDRY", f2("anton", 52), WHITE)
    # shelf of folded animal blankets
    p.rr([80, 600, 470, 618], 5, fill=(150, 110, 80))
    for j in range(4):
        for k in range(3):
            c = BLANKETS[(j + k) % 3]
            p.rr([96 + j * 92, 590 - (k + 1) * 34, 176 + j * 92, 590 - k * 34], 8, fill=c, outline=shade(c, .8), width=3)
    # floor
    p.rect([0, 1010, 1080, 1170], fill=(150, 156, 166))
    for x in range(0, 1080, 90):
        p.line([(x, 1010), (x - 40, 1170)], (136, 142, 152), 3)
    p.rect([0, 1004, 1080, 1014], fill=(120, 126, 136))

def zoo_night(p, t):
    """The kangaroo enclosure at the zoo's Christmas evening."""
    p.rect([0, 300, 1080, 900], fill=NIGHT)
    for i in range(6):   # sky gets lighter towards the horizon
        p.rect([0, 560 + i * 56, 1080, 900], fill=tint(NIGHT, 0.04 + i * 0.03))
    for i in range(18):
        x = (i * 137) % 1060 + 10; y = 330 + (i * 71) % 300
        tw = 0.5 + 0.5 * math.sin(t * 3 + i)
        p.circle(x, y, 2 + 2 * tw, fill=WHITE)
    p.circle(900, 440, 50, fill=(250, 244, 220))
    p.circle(880, 430, 50, fill=NIGHT)   # crescent moon
    # gum trees, Australian section
    for (tx, th) in [(120, 300), (330, 250), (1000, 280)]:
        p.rect([tx - 10, 900 - th, tx + 10, 900], fill=(200, 190, 170))
        for (dx, dy, r) in [(-50, -th, 60), (40, -th + 10, 56), (0, -th - 40, 64)]:
            p.circle(tx + dx, 900 + dy, r, fill=(60, 110, 90))
    p.rect([0, 880, 1080, 1170], fill=(214, 140, 84))   # red earth
    with p.flat():
        for i in range(30):
            x = (i * 89) % 1080; y = 900 + (i * 47) % 250
            p.circle(x, y, 4, fill=(190, 120, 70))
    # low wooden fence between Alfie and Kevin
    p.rect([0, 960, 1080, 976], fill=OUT)
    p.rect([0, 962, 1080, 972], fill=(176, 128, 92))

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

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    pill(p, 840, 192, "KEYS: IN THE WASH", 1.0, bg=RED, fg=WHITE, size=24)

# ---------------- timings ----------------
def T():
    return dict(
        locked=at(0, "locked"),
        three=at(0, "three"),
        own=at(1, "own"),
        lockd=at(1, "locked"),
        follow=at(2, "Follow") - 0.45,
        fiftyeight=at(4, "four fifty"),
        filter=at(4, "filter"),
        hay=at(5, "Hay"),
        feathers=at(5, "two"),
        banana=at(5, "rubber"),
        worked=at(7, "It worked"),
        ran=at(7, "ran"),
        five=at(7, "five"),
        fed=at(7, "Alfie fed"),
        nokeys=at(11, "no keys"),
        drum=at(11, "in the drum"),
        threeh=at(11, "three-hour"),
    )

@V.sounds
def sounds(L):
    tm = T()
    out = [(0.02, "thud"), (0.36, "pop"), (0.8, "pop"), (1.2, "pop"), (1.6, "pop"), (tm["locked"], "thud"), (3.0, "whoosh")]
    out += [(tm["three"], "ding"), (tm["own"], "boing")]
    out += [(at(2, "Wait"), "pop"), (at(2, "taxi"), "pop"), (at(2, "street"), "pop"), (tm["follow"], "ding")]
    out += [(L(3)[0] + 0.2, "pop"), (L(3)[0] + 0.4, "pop"), (L(3)[0] + 0.6, "pop"), (at(3, "C."), "ding"), (at(3, "free"), "cash")]
    out += [(tm["fiftyeight"], "ding"), (tm["filter"], "thud")]
    out += [(tm["hay"], "pop"), (tm["feathers"], "pop"), (tm["banana"], "boing")]
    out += [(L(6)[0] + 0.05, "ding")]
    out += [(tm["worked"], "ding"), (tm["ran"], "whoosh"), (tm["five"], "ding"), (tm["fed"] + 0.4, "pop")]
    out += [(L(8)[0] + 0.1, "boing")]
    out += [(L(9)[0] + 0.1, "cash")]
    out += [(at(10, "Fund"), "ding"), (at(10, "Happiness") + 0.6, "pop"), (at(10, "House"), "pop")]
    out += [(tm["nokeys"], "thud"), (tm["drum"], "whoosh"), (tm["threeh"], "ding")]
    out += [(at(12, "A:"), "pop"), (at(12, "B:") - 0.1, "pop"), (at(12, "Or C") - 0.1, "pop"), (at(12, "know"), "thud")]
    out += [(L(13)[0] + 0.05, "ding"), (L(14)[0] + 0.05, "ding"), (at(14, "my group"), "pop")]
    out += [(L(15)[0] + 0.05, "ding"), (L(16)[0] + 0.05, "thud"), (at(16, "whole"), "boing")]
    out += [(L(17)[0] + 0.1, "pop"), (at(17, "or Crumbs"), "boing"), (at(17, "Day seventeen"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0, 2)
def hook(p, t, L):
    tm = T()
    a1, e1 = L(1); a2, e2 = L(2)
    yf = 1150
    laundry_room(p, t)
    # the zoo's washing machine, running Dad's test wash with his keys inside
    wcx, wcy, ws = 680, 1006, 1.72
    left = max(0, 3 * 3600 - int(t * 7))
    disp = f"{left // 3600}:{(left // 60) % 60:02d}"
    dc = washer(p, wcx, wcy, ws, t, keys=True, locked=True, disp=disp)
    tl = tm["locked"]
    if t > tl:
        q = eback(prog(t, tl, tl + 0.3))
        p.circle(dc[0], dc[1], 96 * q, outline=RED, width=8)
        pill(p, wcx, 830, "LOCKED: 3 HOURS", prog(t, tm["three"], tm["three"] + 0.3), bg=RED, fg=WHITE, size=36)
    # Dad, panicking
    dx, ds = 280, 0.78
    P.dave(p, dx, yf, ds, "shock" if t < a1 else "worried", t, wave=1, talk=V.talk(t, "dave"))
    sweat(p, dx + 88, 790, 0.85, t)
    if a1 - 0.1 < t < a2:
        pill(p, wcx, 752, "MY OWN TEST WASH!", prog(t, tm["own"], tm["own"] + 0.3), bg=YEL, size=32)
    # the A/B/C choice: inside the title card by 1.5 s, then it rises to the top; follow ask by ~10 s
    slide = eio(prog(t, 3.0, 3.5))
    hi = {}
    for L_, word in (("A", "Wait"), ("B", "taxi"), ("C", "street")):
        tt = at(2, word)
        hi[L_] = prog(t, tt - 0.05, tt + 0.1) * (1 - prog(t, tt + 0.6, tt + 0.8))
    if slide < 1:
        y0, dx2 = 330, -1200 * slide
        p.rect([0 + dx2, y0, 1080 + dx2, 900], fill=(11, 18, 32, 235))
        k1 = eback(prog(t, 0.0, 0.3)); k2 = eback(prog(t, 0.2, 0.5)); k3 = eback(prog(t, 0.45, 0.75))
        if k1 > 0: p.text((540 + dx2, y0 + 62), "DAY 16", f2("anton", max(10, int(104 * k1))), YEL)
        if k2 > 0: p.text((540 + dx2, y0 + 158), "DAD'S KEYS ARE IN THE WASH", f2("anton", max(10, int(70 * k2))), WHITE)
        if k3 > 0: p.text((540 + dx2, y0 + 238), "AT THE ZOO. PICK ONE:", f2("dm", max(8, int(44 * k3))), (255, 190, 120))
    mini_vote(p, t, [3.15, 0.8, 1.15, 1.5], tm["follow"], dy=176 * (1 - slide), hi=hi)

@V.scene(3)
def result(p, t, L):
    a3, e3 = L(3)
    p.text((540, 360), "YOUR VOTE", f2("anton", 72), YEL)
    P.result_bars(p, t, a3 - 0.1, VOTES, top=440)
    labels = ["EVERYONE GOES", "SAVE IT", "DAD'S ZOO REPAIR"]
    for i, lab in enumerate(labels):
        k = prog(t, a3 + 0.1 + i * 0.2, a3 + 0.4 + i * 0.2)
        if k > 0:
            p.text((560, 440 + i * 150 + 55), lab, f2("dm", 36), INK if i == 2 else WHITE)
    pill(p, 540, 925, "C WINS: 2 VOTES TO 0", prog(t, a3 + 0.9, a3 + 1.2), bg=P.OPT_COLS["C"], size=40)
    pill(p, 540, 1025, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, a3 + 1.3, a3 + 1.6), bg=WHITE, size=30)
    for j, (sx, sy) in enumerate([(250, 345), (830, 345), (210, 395), (870, 395)]):
        sparkle(p, sx, sy, 14 + 6 * math.sin(t * 5 + j * 1.7), fill=YEL)

@V.scene(4, 6)
def repair(p, t, L):
    tm = T()
    a4, e4 = L(4); a5, e5 = L(5); a6, e6 = L(6)
    yf = 1150
    laundry_room(p, t)
    # the broken machine; the filter opens and out comes the zoo
    wcx, wcy, ws = 560, 1028, 1.45
    filt = prog(t, tm["filter"], tm["filter"] + 0.4)
    washer(p, wcx, wcy, ws, t, broken=True, spin=False, filt=filt)
    # the clock: 4:58, feeding at 5
    t58 = tm["fiftyeight"]
    if t < t58 - 0.1:
        clock_pill(p, 540, 700, "4:51 PM", prog(t, a4 - 0.3, a4), urgent=False)
    else:
        clock_pill(p, 540, 700, "4:58 PM" if t < a5 + 1.4 else "4:59 PM", 1.0, urgent=True)
    pill(p, 540, 790, "KEVIN'S FEEDING: 5 PM", prog(t, a4 + 0.4, a4 + 0.7), bg=KEV, fg=WHITE, size=32)
    fx, fy = wcx - 50 * ws, wcy + 76 * ws
    items = [("hay", tm["hay"], (250, 470), "HAY"), ("feathers", tm["feathers"], (540, 450), "2 FEATHERS"),
             ("banana", tm["banana"], (820, 470), "RUBBER BANANA")]
    for name, t0, (tx, ty), lab in items:
        q = prog(t, t0 - 0.15, t0 + 0.35)
        if q <= 0: continue
        e = eo(q)
        x = lerp(fx, tx, e); y = lerp(fy, ty, e) - 180 * math.sin(math.pi * e) * (1 - e)
        bob = 6 * math.sin(t * 4 + tx)
        if name == "hay":
            hay(p, x, y + 30 + bob, 1.5)
        elif name == "feathers":
            feather(p, x - 40, y + bob, 0.9, -0.5 + 0.2 * math.sin(t * 3))
            feather(p, x + 50, y + 20 + bob, 0.8, 0.4 + 0.2 * math.sin(t * 3 + 1), col=(255, 190, 210))
        else:
            rubber_banana(p, x, y + bob, 1.1, 0.2 * math.sin(t * 3))
        pill(p, tx, ty + 96, lab, prog(t, t0 + 0.2, t0 + 0.45), bg=WHITE, size=28)
    # Dave on the left with his spanner
    dx, ds = 200, 0.84
    P.dave(p, dx, yf, ds, "grin" if t > tm["hay"] else "worried", t, hold="wrench", talk=V.talk(t, "dave"))
    if t < tm["hay"]:
        sweat(p, dx + 90, 780, 0.9, t)
    # Ellie on the right, filming
    ex, es = 900, 0.84
    P.ellie(p, ex, yf, es, "neutral" if t < a6 else "grin", t, hold="phone", talk=V.talk(t, "ellie"))
    pill(p, ex - 30, 620, "TOLD YOU.", prog(t, a6, a6 + 0.25), bg=(128, 92, 200), fg=WHITE, size=34)

@V.scene(7, 9)
def feeding(p, t, L):
    tm = T()
    a7, e7 = L(7); a8, e8 = L(8); a9, e9 = L(9)
    yf = 1150
    zoo_night(p, t)
    string_lights(p, t, y=318)
    # the clock hits 5 and the machine says OK
    if t < tm["five"] - 0.1:
        pill(p, 540, 450, "IT WORKED! SPIN: OK", prog(t, a7 - 0.1, a7 + 0.2), bg=GREEN, size=40)
        clock_pill(p, 540, 560, "4:59 PM", prog(t, a7, a7 + 0.3), urgent=True)
    elif t < a9 - 0.2:
        clock_pill(p, 540, 470, "5:00 PM", 1.0)
    # Kevin
    kx, ky, ks = 790, 1000, 1.55
    eaten = prog(t, a8, e9)
    nose = kevin(p, kx, ky, ks, t, chew=1.0 if eaten > 0 else 0.0)
    # Alfie, feeding him a carrot
    ax = 430 if t < a9 - 0.4 else lerp(430, 470, eio(prog(t, a9 - 0.4, a9)))
    as_ = 0.92
    hop = 18 * abs(math.sin(math.pi * prog(t, a8 - 0.1, a8 + 0.5)))
    P.alfie(p, ax, yf - hop, as_, "grin", t, wave=1, talk=V.talk(t, "alfie"))
    hx, hy = wave_hand(ax, yf - hop, as_, t, ALFIE_DIMS)
    fed = eio(prog(t, tm["fed"] - 0.3, tm["fed"] + 0.3))
    ang = lerp(-0.6, math.atan2(nose[1] - hy, nose[0] - hx), fed)
    carrot(p, hx, hy, 1.0, ang, 1 - 0.75 * eaten)
    fist(p, (hx, hy), ALFIE_DIMS, as_)
    if t > a8 - 0.1:
        for j, hx_ in enumerate((560, 620, 680, 740)):
            q = ((t - a8) * 1.2 + j / 4) % 1
            heart(p, hx_, 720 - 140 * q, 18 * (1 - q) + 5)
    pill(p, ax, 600, "KEVIN: FED!", prog(t, tm["fed"] + 0.3, tm["fed"] + 0.6) * (1 - prog(t, a9 - 0.4, a9 - 0.2)), bg=KEV, fg=WHITE, size=36)
    # Sue slides in: free tickets
    if t > a9 - 0.4:
        sl = 1 - eo(prog(t, a9 - 0.4, a9))
        sx, ss = 175 - 400 * sl, 0.84
        P.sue(p, sx, yf, ss, "grin", t, wave=1, talk=V.talk(t, "sue"))
        k = eback(prog(t, a9, a9 + 0.3))
        if k > 0:
            hx2, hy2 = wave_hand(sx, yf, ss, t, SUE_DIMS)
            for j in range(4):   # four free tickets fanned out
                R = rot(hx2 + 30, hy2 - 40, -0.5 + j * 0.28)
                tw_, th_ = 70 * k, 120 * k
                p.poly([R(-tw_ / 2 - 3, -th_ - 3), R(tw_ / 2 + 3, -th_ - 3), R(tw_ / 2 + 3, 3), R(-tw_ / 2 - 3, 3)], OUT)
                p.poly([R(-tw_ / 2, -th_), R(tw_ / 2, -th_), R(tw_ / 2, 0), R(-tw_ / 2, 0)], YEL if j % 2 else (255, 236, 150))
            fist(p, (hx2, hy2), SUE_DIMS, ss)
        pill(p, 540, 450, "4 TICKETS: FREE", prog(t, a9 + 0.2, a9 + 0.5), bg=YEL, size=40)
        P.money_pop(p, t, at(9, "sixty"), "£60 SAVED", x=560, y=720, colour=GREEN)

@V.scene(10)
def stats(p, t, L):
    a10, e10 = L(10)
    string_lights(p, t, y=318)
    tf = at(10, "Fund") - 0.3
    P.stats_panel(p, t, tf, [("MONEY", 51.6, GREEN, "£516.00"), ("HAPPINESS", 95, YEL, "95/100"), ("HOUSE", 65, ORANGE, "65/100")])
    th = at(10, "Happiness") + 0.6
    pill(p, 540, 1000, "HAPPINESS +10: ALFIE MET KEVIN", prog(t, th, th + 0.3), bg=YEL, size=32)
    ts = at(10, "House")
    pill(p, 540, 1095, "FREE TICKETS: £0 SPENT", prog(t, ts, ts + 0.3), bg=WHITE, size=30)

@V.scene(11, 17)
def vote(p, t, L):
    tm = T()
    a11, e11 = L(11); a12, e12 = L(12); a13, e13 = L(13); a14, e14 = L(14); a15, e15 = L(15); a16, e16 = L(16); a17, _ = L(17)
    yf = 1150
    if t < a12 - 0.2:
        # back at the car: no keys
        car_park(p, t)
        car(p, 740, 1110, 1.0, 0)
        dx, ds = 250, 0.9
        P.dave(p, dx, yf, ds, "shock" if t > tm["nokeys"] else "neutral", t)
        if t > tm["nokeys"]:
            for sx_ in (-1, 1):   # pockets turned out
                px = dx + sx_ * 96 * ds
                p.rr([px - 22, 1150 - 165 * ds, px + 22, 1150 - 120 * ds], 10, fill=WHITE, outline=OUT, width=4)
            p.text((dx + 130, 620 + 8 * math.sin(t * 9)), "?!", f2("anton", 80), WHITE)
        pill(p, 740, 840, "NO KEYS!", prog(t, tm["nokeys"], tm["nokeys"] + 0.3) * (1 - prog(t, tm["drum"] - 0.2, tm["drum"])), bg=RED, fg=WHITE, size=40)
        k = eback(prog(t, tm["drum"] - 0.1, tm["drum"] + 0.35))
        if k > 0:   # flashback bubble: the keys going round in the zoo's machine
            bx, by, br = 640, 560, 210 * k
            p.circle(bx, by, br + 8, fill=WHITE)
            p.circle(bx, by, br, fill=(176, 212, 196))
            if k > 0.9:
                washer(p, bx, by + 10, 1.75, t, keys=True, locked=True, disp="3:00")
                pill(p, bx, by + 230, "TEST WASH: 3 HOURS", prog(t, tm["threeh"], tm["threeh"] + 0.3), bg=YEL, size=34)
        return
    if t < a13 - 0.2:
        tA, tB, tC = at(12, "A:"), at(12, "B:"), at(12, "Or C")
        P.vote_card(p, t, tA - 0.6, "DAD'S KEYS?", OPTIONS, gap=(tC - tA) / 2, top=306)
        for i, tt in enumerate([tA, tB, tC]):
            q = eback(prog(t, tt, tt + 0.4))
            if q <= 0: continue
            y = 306 + 190 + i * 210 + 90
            if i == 0:
                chips(p, 905, y + 6, 0.95 * q)
            elif i == 1:
                car(p, 905, y + 60, 0.4 * q, t, col=(255, 200, 60), taxi=True)
            else:
                pr = [905 - 48 * q, y - 72 * q, 905 + 48 * q, y + 72 * q]
                p.rr([pr[0] - 4, pr[1] - 4, pr[2] + 4, pr[3] + 4], 14 * q, fill=OUT)
                p.rr(pr, 12 * q, fill=(240, 244, 250))
                if q > 0.9:
                    p.rr([873, y - 46, 925, y - 22], 10, fill=(214, 222, 234))
                    p.rr([885, y - 10, 937, y + 14], 10, fill=(255, 160, 190))
                    p.text((905, y + 46), "94", f2("anton", 34), (60, 140, 90))
        tk = at(12, "know")
        pill(p, 540, 1124, "ALL 94 PEOPLE WILL KNOW", prog(t, tk, tk + 0.3), bg=RED, fg=WHITE, size=26)
        return
    car_park(p, t, zoo_sign=False)
    if t < a15 - 0.2:
        # Alfie (team A: chips!) and Sue (team C: her group chat)
        ax, as_ = 250, 0.92
        hop = hop_y(t, 26, 7.0) if t < a14 else 0
        P.alfie(p, ax, yf - hop, as_, "grin", t, talk=V.talk(t, "alfie"))
        chips(p, ax, 620, 0.9)
        pill(p, ax, 470, "TEAM A!", prog(t, a13 + 0.1, a13 + 0.4), bg=P.OPT_COLS["A"], size=48)
        sx, ss = 800, 0.9
        P.sue(p, sx, yf, ss, "neutral" if t < a14 else "grin", t, hold="phone", talk=V.talk(t, "sue"))
        pill(p, 690, 380, "TEAM C!", prog(t, a14 + 0.1, a14 + 0.4), bg=P.OPT_COLS["C"], size=48)
        chat_phone(p, 690, 540, prog(t, at(14, "free"), at(14, "free") + 0.4), t,
                   [("LIFT FROM THE ZOO?", True), ("...", False)] if t > at(14, "my group") else [("LIFT FROM THE ZOO?", True)])
        return
    if t < a17 - 0.2:
        # Dave (team B: nobody can know) and Ellie (she filmed it)
        dx, ds = 300, 0.95
        P.dave(p, dx, yf, ds, "worried", t, talk=V.talk(t, "dave"))
        sweat(p, dx + 96, 620, 1.0, t)
        pill(p, dx - 30, 470, "TEAM B!", prog(t, a15 + 0.1, a15 + 0.4), bg=P.OPT_COLS["B"], size=48)
        ex, es = 800, 0.92
        P.ellie(p, ex, yf, es, "grin" if t > at(16, "whole") else "neutral", t, hold="phone", talk=V.talk(t, "ellie"))
        if t > a16 - 0.1:
            k = eback(prog(t, a16 - 0.1, a16 + 0.25))
            p.rr([540 - 440 * k, 360, 540 + 440 * k, 580], 30, fill=(20, 30, 50), shadow=True)
            if k > 0.9:
                washer(p, 220, 480, 0.9, t, keys=True, locked=True, disp="3:00")
                if (t % 1.0) < 0.6:
                    p.circle(420, 420, 14, fill=RED)
                p.text((500, 420), "REC", f2("anton", 40), RED, anchor="lm")
                p.text((660, 500), "DAD WASHED HIS KEYS", f2("anton", 46), YEL)
        return
    # everyone: comment A, B or C
    string_lights(p, t, y=430)
    m = {"dave": "worried", "sue": "grin", "ellie": "grin", "alfie": "grin"}
    xs, yf2, sc = (150, 345, 545, 740), 1130, 0.82
    P.sue(p, xs[1], yf2, sc, m["sue"], t, hold="phone")
    P.dave(p, xs[0], yf2, sc, m["dave"], t)
    P.ellie(p, xs[2], yf2, sc * .95, m["ellie"], t, hold="phone")
    P.alfie(p, xs[3], yf2, sc * .95, m["alfie"], t, wave=1)
    hx, hy = wave_hand(xs[3], yf2, sc * .95, t, ALFIE_DIMS)
    fist(p, (hx, hy), ALFIE_DIMS, sc * .95)
    # meanwhile, Crumbs at home
    bx, by, br = 950, 880, 105
    k = eback(prog(t, at(17, "or Crumbs") - 0.2, at(17, "or Crumbs") + 0.2))
    if k > 0:
        p.circle(bx, by, br * k + 6, fill=WHITE)
        p.circle(bx, by, br * k, fill=P.WALL)
        if k > 0.9:
            kanga_crumbs(p, bx + 30, by + 80, 0.42, t, hop=hop_y(t, 20, 6.0), ears_k=1.0)
            p.text((bx, by - br - 26), "AT HOME", f2("anton", 30), WHITE)
    pill(p, 540, 490, "COMMENT A, B OR C!", prog(t, a17 + 0.1, a17 + 0.5), bg=WHITE, size=54)
    tcr = at(17, "or Crumbs")
    if t > tcr:
        pill(p, 540, 580, "OR CRUMBS CHOOSES", prog(t, tcr, tcr + 0.3), bg=RED, fg=WHITE, size=36)
    td = at(17, "Day seventeen")
    pill(p, 540, 660, "DAY 17 TOMORROW", prog(t, td, td + 0.4), bg=YEL, size=40)

if __name__ == "__main__":
    V.main()
