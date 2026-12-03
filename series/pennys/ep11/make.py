import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P

DAY = 11
FUND = 353.00         # A won 1-0-0: Dave fixed it himself, -£20 for a new belt (373 -> 353)
VOTES = {"A": 1, "B": 0, "C": 0}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "Dave's got the washing machine in bits. If it's the motor, that's two hundred and fifty pounds.", "Dave's got the washing machine *in bits*. If it's the *motor*, that's *£250*."),
    ("narrator", "You voted A, so he's fixing it himself. Follow, so you never miss a vote.", "You voted *A*, so he's fixing it *himself*. *Follow*, so you never miss a *vote*."),
    ("ellie", "Page forty-two. If it smells like burning, it's the motor.", "*Page 42.* If it smells like *burning*, it's the *motor*."),
    ("dave", "It smells like... beans.", "It smells like... *beans.*"),
    ("narrator", "Not the motor! Just a snapped belt. A new one: twenty pounds.", "*Not the motor!* Just a *snapped belt*. A new one: *£20*."),
    ("dave", "Fixed! And only one screw left over.", "*Fixed!* And only *1 screw* left over."),
    ("sue", "I'll add it to the spreadsheet.", "I'll add it to the *spreadsheet*."),
    ("alfie", "My kangaroo costume! It's shrunk!", "My *kangaroo costume!* It's *shrunk!*"),
    ("narrator", "Then Crumbs tried it on.", "Then *Crumbs* tried it on."),
    ("alfie", "It fits! He's a kanga-dog!", "It *fits!* He's a *kanga-dog!*"),
    ("narrator", "Minus twenty pounds, so the fund drops to three hundred and fifty-three. Happiness: up to seventy-five out of a hundred. House: up to sixty. And Ellie's no-phone week? Day four, survived.", "Minus *£20*, so the fund drops to *£353*. Happiness: up to *75/100*. House: up to *60/100*. And Ellie's no-phone week? *Day 4*, survived."),
    ("sue", "I posted him in the street chat. Now everyone wants a photo with him at tomorrow's Christmas fair!", "I posted him in the *street chat*. Now everyone wants a *photo* with him at tomorrow's *Christmas fair!*"),
    ("narrator", "A: Sue's mince pie stall, twenty-five pounds to set up, a pound a pie. B: kanga-dog photos, free, two pounds a go, but the fair is full of food. Or C: Ellie wraps presents, fifteen pounds for a stall, two pounds a present.", "*A*: Sue's mince pie stall, *£25* to set up, *£1 a pie*. *B*: kanga-dog photos, *free*, *£2 a go*, but the fair is full of *food*. Or *C*: Ellie wraps presents, *£15* for a stall, *£2 a present*."),
    ("ellie", "Pick C. Wrapping is basically holding things.", "Pick *C*. Wrapping is basically *holding things.*"),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day twelve, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 12*, tomorrow."),
]

V = Video(
    "pennys-ep11", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
)


OPTIONS = [("A", "Mince pie stall", "-£25, £1 A PIE, SUE BAKES ALL NIGHT"),
           ("B", "Kanga-dog photos", "FREE, £2 A GO, CRUMBS NEAR FOOD"),
           ("C", "Ellie wraps presents", "-£15 STALL, £2 A PRESENT")]

OUT = P.OUT
PURPLE = (128, 92, 200)
BEAN = (222, 92, 44)
ROO = (176, 112, 64)          # kangaroo costume brown
ROO_IN = (236, 176, 150)
BULBS = [(255, 90, 95), (255, 210, 63), (61, 220, 151), (90, 170, 255), (255, 140, 200)]
STEEL = (175, 182, 192)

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

def alfie_bob(t, s):
    return abs(math.sin(t * 3.0)) * 8 * s

def alfie_hand(x, yf, s, t, side="l"):
    return hand(x, yf - alfie_bob(t, s), s, t, ALFIE_DIMS, side)

def dave_head(x, yf, s, t):
    hr = 92 * s
    top = yf - 150 * s - 240 * s * (1 + 0.012 * math.sin(t * 2.4))
    return x, top - hr * .82 + math.sin(t * 2.0) * 4 * s, hr

def ellie_head(x, yf, s, t):
    hr = 72 * s
    top = yf - 160 * s - 200 * s
    return x, top - hr * .82 + math.sin(t * 2.0 + 2) * 3 * s, hr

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

def manual(p, x, y, s=1.0):
    """The washing machine manual, open at page 42."""
    p.poly([(x - 110 * s, y - 50 * s), (x, y - 36 * s), (x + 110 * s, y - 50 * s), (x + 116 * s, y + 30 * s), (x, y + 42 * s), (x - 116 * s, y + 30 * s)], OUT)
    p.poly([(x - 102 * s, y - 42 * s), (x - 4 * s, y - 30 * s), (x - 4 * s, y + 32 * s), (x - 106 * s, y + 22 * s)], (250, 248, 238))
    p.poly([(x + 4 * s, y - 30 * s), (x + 102 * s, y - 42 * s), (x + 106 * s, y + 22 * s), (x + 4 * s, y + 32 * s)], (250, 248, 238))
    for k in range(3):
        p.line([(x - 88 * s, y - 20 * s + k * 16 * s), (x - 20 * s, y - 14 * s + k * 16 * s)], (170, 170, 180), max(2, 4 * s))
    # a tiny washing machine diagram on the right page
    p.rr([x + 30 * s, y - 26 * s, x + 80 * s, y + 22 * s], 6 * s, fill=(210, 216, 226))
    p.circle(x + 55 * s, y + 2 * s, 14 * s, fill=(110, 170, 220))
    p.text((x + 55 * s, y - 42 * s), "42", f2("dm", max(8, int(16 * s))), (120, 120, 130))

def manual_page(p, cx, cy, k):
    """Big close-up of page 42."""
    k = eback(clamp(k))
    if k <= 0: return
    w, h = 640 * k, 250 * k
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 26, fill=(250, 248, 238), shadow=True)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 62 * k], 26, fill=(70, 140, 196))
    if k < 0.9: return
    p.text((cx, cy - h / 2 + 32), "MANUAL  ·  PAGE 42", f2("dm", 32), WHITE)
    p.text((cx, cy + 10), "SMELLS LIKE BURNING?", f2("anton", 54), INK)
    p.text((cx, cy + 76), "IT'S THE MOTOR.", f2("anton", 54), RED)

def screw(p, x, y, s=1.0, ang=0.0):
    ca, sa = math.cos(ang), math.sin(ang)
    def R(px, py): return (x + px * ca - py * sa, y + px * sa + py * ca)
    L, w = 60 * s, 9 * s
    p.poly([R(-w - 3, -4), R(w + 3, -4), R(w + 3, L + 3), R(0, L + 16 * s), R(-w - 3, L + 3)], OUT)
    p.poly([R(-w, 0), R(w, 0), R(w, L), R(0, L + 12 * s), R(-w, L)], STEEL)
    for k in range(5):
        yy = 10 * s + k * 10 * s
        p.line([R(-w, yy), R(w, yy + 5 * s)], (130, 136, 148), max(2, 3 * s))
    a = R(0, -4 * s)
    p.ell([a[0] - 20 * s - 4, a[1] - 9 * s - 4, a[0] + 20 * s + 4, a[1] + 9 * s + 4], fill=OUT)
    p.ell([a[0] - 20 * s, a[1] - 9 * s, a[0] + 20 * s, a[1] + 9 * s], fill=tint(STEEL, .3))
    p.line([R(-12 * s, -4 * s), R(12 * s, -4 * s)], (110, 116, 128), max(2, 4 * s))

def toolbox(p, x, yb, s=1.0):
    P.orr(p, [x - 80 * s, yb - 70 * s, x + 80 * s, yb], 10 * s, (214, 64, 70), ow=4, shade_side="r")
    p.arc([x - 40 * s, yb - 110 * s, x + 40 * s, yb - 50 * s], 180, 360, OUT, max(4, 10 * s))
    p.rect([x - 80 * s, yb - 44 * s, x + 80 * s, yb - 36 * s], fill=shade((214, 64, 70), .7))

def costume(p, x, y, s=1.0, ang=0.0):
    """Alfie's kangaroo costume (body + ears), laid flat."""
    def rot(pts):
        ca, sa = math.cos(ang), math.sin(ang)
        return [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts]
    body = [(-50 * s, -30 * s), (50 * s, -30 * s), (60 * s, 50 * s), (-60 * s, 50 * s)]
    p.poly(rot([(px * 1.1, py * 1.1) for px, py in body]), OUT)
    p.poly(rot(body), ROO)
    pouch = [(-26 * s, 6 * s), (26 * s, 6 * s), (22 * s, 36 * s), (-22 * s, 36 * s)]
    p.poly(rot(pouch), ROO_IN)
    for sx in (-1, 1):
        ear = [(sx * 22 * s, -30 * s), (sx * 44 * s, -100 * s), (sx * 8 * s, -36 * s)]
        p.poly(rot([(px * 1.12, py * 1.06) for px, py in ear]), OUT)
        p.poly(rot(ear), ROO)
        ein = [(sx * 22 * s, -40 * s), (sx * 36 * s, -84 * s), (sx * 14 * s, -42 * s)]
        p.poly(rot(ein), ROO_IN)

def kanga_crumbs(p, x, yf, s, t, hop=0.0, ears_k=1.0):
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
    # P.crumbs draws its own shadow at yf; draw the dog at the hop height without a second shadow
    P.crumbs(p, x, y, s, "happy", t)
    if ears_k > 0.5:
        # the costume: a pouch on his chest and a kangaroo tail
        p.ell([x - 62 * s - 4, y - 112 * s - 4, x + 8 * s + 4, y - 52 * s + 4], fill=OUT)
        p.ell([x - 62 * s, y - 112 * s, x + 8 * s, y - 52 * s], fill=ROO_IN)
        p.arc([x - 56 * s, y - 108 * s, x + 2 * s, y - 70 * s], 200, 340, shade(ROO_IN, .7), max(3, 5 * s))

def present(p, x, y, s=1.0, col=(214, 64, 70), rib=(255, 210, 63)):
    w, h = 120 * s, 90 * s
    P.orr(p, [x - w / 2, y - h / 2, x + w / 2, y + h / 2], 8 * s, col, ow=4, shade_side="r")
    p.rect([x - 9 * s, y - h / 2, x + 9 * s, y + h / 2], fill=rib)
    p.rect([x - w / 2, y - 9 * s, x + w / 2, y + 9 * s], fill=rib)
    for sx in (-1, 1):
        p.ell([x + sx * 30 * s - 22 * s, y - h / 2 - 26 * s, x + sx * 30 * s + 22 * s, y - h / 2 + 6 * s], fill=OUT)
        p.ell([x + sx * 30 * s - 17 * s, y - h / 2 - 21 * s, x + sx * 30 * s + 17 * s, y - h / 2 + 1 * s], fill=rib)

def mince_pie(p, x, y, s=1.0):
    p.ell([x - 40 * s - 4, y - 16 * s - 4, x + 40 * s + 4, y + 22 * s + 4], fill=OUT)
    p.ell([x - 40 * s, y - 16 * s, x + 40 * s, y + 22 * s], fill=(226, 170, 96))
    p.ell([x - 30 * s, y - 14 * s, x + 30 * s, y + 10 * s], fill=(244, 206, 140))
    sparkle(p, x, y - 2 * s, 10 * s, fill=(250, 246, 232))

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

# ---------------- the washing machine ----------------
LOAD_COLS = [(214, 64, 70), (90, 170, 255), (255, 210, 63), (61, 200, 150), ROO, (255, 140, 200)]

def washer(p, cx, yb, s=1.0, t=0.0, shake=0.0, spin=0.0, load=0.0, dead=False, bits=False):
    """The Pennys' front-loader. bits=True: door hanging open, back panel off and leaning, screws on the floor."""
    cx = cx + math.sin(t * 40) * 7 * shake
    if bits:   # removed back panel leaning on the right
        pts = [(cx + 150 * s, yb - 300 * s), (cx + 214 * s, yb - 312 * s), (cx + 290 * s, yb), (cx + 196 * s, yb)]
        p.poly([(x + (4 if x > cx + 200 * s else -4), y + (4 if y > yb - 150 * s else -4)) for x, y in pts], OUT)
        p.poly(pts, (214, 220, 228))
        for k in range(3):
            q = (k + 0.5) / 3
            p.circle(lerp(cx + 182 * s, cx + 243 * s, q), lerp(yb - 300 * s, yb, q) - 6 * s, 6 * s, fill=(150, 156, 168))
    P.orr(p, [cx - 150 * s, yb - 340 * s, cx + 150 * s, yb], 26 * s, (236, 238, 242), shade_side="r")
    p.rr([cx - 140 * s, yb - 330 * s, cx + 140 * s, yb - 272 * s], 16 * s, fill=(204, 210, 218))
    p.rr([cx - 120 * s, yb - 318 * s, cx - 20 * s, yb - 286 * s], 8 * s, fill=(40, 46, 56))
    if dead:
        txt, col = "ERR", RED
    else:
        txt, col = ("ON", GREEN) if spin > 0 else ("OFF", (120, 126, 140))
    p.text((cx - 70 * s, yb - 302 * s), txt, f2("anton", max(8, int(24 * s))), col)
    P.ocircle(p, cx + 90 * s, yb - 301 * s, 18 * s, RED if dead else (GREEN if spin > 0 else (170, 176, 188)), ow=3, shaded=False)
    dy = yb - 150 * s
    if bits:
        # empty porthole, laundry heaped inside, door swung open on its hinge
        P.ocircle(p, cx, dy, 96 * s, (160, 168, 182), ow=5, shaded=False)
        p.circle(cx, dy, 76 * s, fill=(48, 52, 64))
        rng = random.Random(11)
        for i in range(int(round(load * 9))):
            bx, by = cx + rng.uniform(-44, 44) * s, dy + 20 * s + rng.uniform(-10, 34) * s
            p.ell([bx - 26 * s, by - 16 * s, bx + 26 * s, by + 16 * s], fill=LOAD_COLS[i % len(LOAD_COLS)])
        swing = math.sin(t * 1.6) * 4 * s
        p.ell([cx - 230 * s - 5 + swing, dy - 100 * s - 5, cx - 150 * s + 5 + swing, dy + 100 * s + 5], fill=OUT)
        p.ell([cx - 230 * s + swing, dy - 100 * s, cx - 150 * s + swing, dy + 100 * s], fill=(160, 168, 182))
        p.ell([cx - 218 * s + swing, dy - 74 * s, cx - 162 * s + swing, dy + 74 * s], fill=(110, 170, 220))
        return cx, dy
    P.ocircle(p, cx, dy, 96 * s, (160, 168, 182), ow=5, shaded=False)
    p.circle(cx, dy, 74 * s, fill=(110, 170, 220) if not dead else (90, 110, 130))
    n = int(round(load * 9))
    a0 = t * 9 * spin
    for i in range(n):
        a = a0 + i * 0.7
        rr = 40 * s if i % 2 else 24 * s
        bx, by = cx + math.cos(a) * rr, dy + math.sin(a) * rr + (0 if spin > 0 else 22 * s)
        p.ell([bx - 24 * s, by - 16 * s, bx + 24 * s, by + 16 * s], fill=LOAD_COLS[i % len(LOAD_COLS)])
    if spin > 0:
        for k in range(3):
            aa = (math.degrees(a0) + k * 120) % 360
            p.arc([cx - 60 * s, dy - 60 * s, cx + 60 * s, dy + 60 * s], aa, aa + 50, WHITE, max(3, 8 * s))
    p.arc([cx - 60 * s, dy - 60 * s, cx + 10 * s, dy + 10 * s], 200, 250, (236, 246, 255), max(3, 7 * s))
    return cx, dy

def floor_screws(p, t):
    for i, (x, y, a) in enumerate([(130, 1118, 0.3), (200, 1140, 1.4), (960, 1132, 2.2), (1010, 1104, 0.9)]):
        screw(p, x, y, 0.55, a)

def belt_inset(p, cx, cy, r, t, k, fixed=False, t_fix=0.0):
    """Close-up of the drive belt: the big drum pulley, the little motor pulley, and the belt between."""
    k = eback(clamp(k))
    if k <= 0: return
    R = r * k
    p.circle(cx, cy, R + 8, fill=OUT)
    p.circle(cx, cy, R, fill=(222, 228, 236))
    p.circle(cx, cy, R * .94, fill=(236, 240, 246))
    if k < 0.9: return
    bx, by, br = cx + 10, cy - 34, r * 0.40
    mx, my, mr = cx - 14, cy + r * 0.52, r * 0.12
    # motor
    P.orr(p, [mx - r * .30, my - r * .16, mx + r * .30, my + r * .26], 10, (120, 126, 140), ow=4)
    p.text((mx, my + r * .17), "MOTOR", f2("dm", 22), WHITE)
    if fixed or True:
        tick(p, mx + r * .42, my - r * .10, 24, prog(t, t_fix, t_fix + 0.3) if fixed else 0)
    # pulleys
    spin = (t - t_fix) * 4 if fixed else 0.0
    P.ocircle(p, bx, by, br, (160, 168, 182), ow=5, shaded=False)
    p.circle(bx, by, br * .32, fill=(110, 116, 128))
    for j in range(4):
        a = spin + j * math.pi / 2
        p.line([(bx + math.cos(a) * br * .32, by + math.sin(a) * br * .32), (bx + math.cos(a) * br * .86, by + math.sin(a) * br * .86)], (110, 116, 128), 10)
    P.ocircle(p, mx, my, mr, (160, 168, 182), ow=4, shaded=False)
    bw = 16
    rub = (34, 30, 36)
    if fixed:
        # whole belt round both pulleys, with dots running along it
        p.arc([bx - br - 3, by - br - 3, bx + br + 3, by + br + 3], 180, 360, rub, bw)
        p.arc([mx - mr - 3, my - mr - 3, mx + mr + 3, my + mr + 3], 0, 180, rub, bw)
        p.line([(bx - br - 3, by), (mx - mr - 3, my)], rub, bw)
        p.line([(bx + br + 3, by), (mx + mr + 3, my)], rub, bw)
        path = [(bx + br * math.cos(a), by + br * math.sin(a)) for a in [math.pi + j * math.pi / 12 for j in range(13)]]
        path += [(mx + mr * math.cos(a), my + mr * math.sin(a)) for a in [j * math.pi / 6 for j in range(7)]]
        path += [path[0]]
        flow_dots(p, path, t, speed=0.9, n=10, r=6, fill=YEL)
    else:
        # snapped: one end hangs off the drum pulley, the other droops from the motor
        p.arc([bx - br - 3, by - br - 3, bx + br + 3, by + br + 3], 180, 330, rub, bw)
        sw = math.sin(t * 3) * 10
        p.line([(bx - br - 3, by), (bx - br - 20 + sw, by + r * .34), (bx - br + 6 + sw, by + r * .48)], rub, bw)
        p.line([(mx + mr, my), (mx + mr + 34, my - r * .10 + sw * .4), (mx + mr + 70, my - r * .06 + sw * .4)], rub, bw)
        for e in [(bx - br + 6 + sw, by + r * .48), (mx + mr + 70, my - r * .06 + sw * .4)]:
            for j in range(3):
                a = j * 2.1 + t * 2
                p.line([e, (e[0] + math.cos(a) * 18, e[1] + math.sin(a) * 18)], RED, 4)

# ---------------- the kitchen (daytime) ----------------
CUP = (120, 170, 160)

def kitchen(p, t):
    p.rect([0, 300, 1080, 1010], fill=(236, 214, 170))
    # window, afternoon sky
    p.rr([96, 356, 344, 584], 14, fill=OUT)
    p.rect([104, 364, 336, 576], fill=(150, 205, 245))
    p.rect([104, 500, 336, 576], fill=(175, 220, 250))
    p.ell([120 + (t * 10) % 150, 400, 200 + (t * 10) % 150, 436], fill=WHITE)
    p.rect([216, 364, 224, 576], fill=OUT); p.rect([104, 466, 336, 474], fill=OUT)
    # wall cupboards
    for x0 in (470, 640, 810):
        P.orr(p, [x0, 346, x0 + 150, 540], 10, CUP, ow=4, shade_side="r")
        p.rr([x0 + 118, 496, x0 + 130, 528], 5, fill=(236, 230, 216))
    # tiled splashback
    for yy in range(700, 856, 39):
        for xx in range(0, 1080, 45):
            p.rect([xx + 2, yy + 2, xx + 43, yy + 37], fill=(236, 242, 246) if (xx // 45 + yy // 39) % 2 else (214, 226, 236))
    # worktop + base units
    p.rect([0, 852, 1080, 896], fill=OUT)
    p.rect([0, 856, 1080, 890], fill=(196, 150, 100))
    for k, x0 in enumerate(range(12, 1080, 176)):
        P.orr(p, [x0, 902, x0 + 160, 1004], 8, CUP, ow=3, shade_side="r")
        p.rr([x0 + 60, 914, x0 + 100, 924], 4, fill=(236, 230, 216))
    # floor
    p.rect([0, 1010, 1080, 1170], fill=(150, 110, 80))
    for y in (1060, 1110):
        p.line([(0, y), (1080, y)], (166, 124, 92), 4)

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    kb = prog(t, 2.6, 3.0)
    if kb > 0:
        pill(p, 820, 192, "ELLIE: NO PHONE, DAY 5/7", kb, bg=PURPLE, fg=WHITE, size=24)

# ---------------- timings ----------------
def T():
    return dict(
        motor=at(0, "If it's"), follow=at(1, "Follow"), page=V.L(2)[0], burn=at(2, "burning"),
        sniff=V.L(3)[0], beans=at(3, "beans"), notm=V.L(4)[0], belt=at(4, "snapped"), new=at(4, "A new one"),
        fixed=V.L(5)[0], screw=at(5, "one screw"), sheet=V.L(6)[0], shrunk=at(7, "It's shrunk"),
        tried=V.L(8)[0], fits=V.L(9)[0], kd=at(9, "kanga"),
    )

@V.sounds
def sounds(L):
    tm = T()
    out = [(0.02, "thud"), (0.36, "pop"), (0.8, "pop"), (2.2, "whoosh")]
    out += [(0.9 + k * 0.35, "thud" if k % 2 else "pop") for k in range(4)]          # spanner clanks
    out += [(tm["motor"], "boing"), (at(0, "two hundred"), "thud")]
    a1, _ = L(1)
    out += [(a1 + 0.2, "pop"), (a1 + 0.4, "pop"), (a1 + 0.6, "pop"), (at(1, "A,"), "ding"), (tm["follow"], "ding")]
    out += [(tm["page"] + 0.05, "whoosh"), (tm["burn"], "pop")]
    out += [(tm["sniff"] + 0.1, "pop"), (tm["sniff"] + 0.35, "pop"), (tm["beans"], "boing")]
    out += [(tm["notm"] + 0.1, "ding"), (tm["belt"], "thud"), (tm["new"], "cash")]
    out += [(tm["fixed"] + 0.05, "ding"), (tm["fixed"] + 0.3, "whoosh"), (tm["screw"], "boing"), (tm["screw"] + 0.25, "pop")]
    out += [(tm["sheet"] + 0.1, "pop"), (at(6, "spreadsheet"), "pop")]
    out += [(V.L(7)[0] + 0.05, "whoosh"), (tm["shrunk"], "boing")]
    out += [(tm["tried"] + 0.2, "whoosh"), (tm["tried"] + 0.7, "pop")]
    out += [(tm["fits"] + k * 0.26, "boing") for k in range(0, 5, 2)] + [(tm["kd"], "ding")]
    out += [(at(10, "Minus"), "cash"), (at(10, "three hundred"), "ding"), (at(10, "Happiness") + 0.6, "ding"), (at(10, "House"), "pop"),
            (at(10, "survived"), "ding")]
    out += [(V.L(11)[0] + 0.1, "pop"), (at(11, "everyone"), "ding")] + [(at(11, "everyone") + 0.2 + k * 0.15, "pop") for k in range(5)]
    out += [(at(12, "A:"), "pop"), (at(12, "B:") - 0.1, "pop"), (at(12, "Or C") - 0.1, "pop")]
    out += [(V.L(13)[0] + 0.1, "ding"), (at(13, "holding"), "pop")]
    out += [(V.L(14)[0] + 0.1, "pop"), (at(14, "or Crumbs"), "boing"), (at(14, "Day twelve"), "ding")]
    return out

# ---------------- scenes ----------------
WX, WYB, WS = 540, 1100, 0.95

@V.scene(0)
def hook(p, t, L):
    tm = T()
    kitchen(p, t)
    yf = 1150
    toolbox(p, 150, 1150, 0.9)
    floor_screws(p, t)
    washer(p, WX, WYB, WS, t, load=1.0, dead=True, bits=True)
    # Dave, spanner in hand, working on it
    dx, ds = 880, 0.8
    P.dave(p, dx, yf, ds, "worried" if t < tm["motor"] else "shock", t, hold="wrench")
    if t > tm["motor"]:
        hx, hy, hr = dave_head(dx, yf, ds, t)
        sweat(p, hx + hr * 1.05, hy - hr * .7, 1.0, t)
    t_m = max(tm["motor"], 2.6)
    if t > t_m:
        pill(p, 540, 395, "IF IT'S THE MOTOR: £250", prog(t, t_m, t_m + 0.3), bg=RED, fg=WHITE, size=44)
        t2 = max(at(0, "two hundred"), t_m + 0.5)
        pill(p, 540, 495, "= A NEW MACHINE", prog(t, t2, t2 + 0.3), bg=WHITE, size=36)
    # title card: on screen from the first frame, then it slides away
    out_k = eio(prog(t, 2.2, 2.7))
    if out_k < 1:
        y0, dx2 = 560, -1200 * out_k
        p.rect([0 + dx2, y0, 1080 + dx2, y0 + 430], fill=(11, 18, 32, 235))
        k1 = eback(prog(t, 0.0, 0.35)); k2 = eback(prog(t, 0.3, 0.65)); k3 = eback(prog(t, 0.8, 1.15))
        if k1 > 0: p.text((540 + dx2, y0 + 110), "DAY 11", f2("anton", max(10, int(180 * k1))), YEL)
        if k2 > 0: p.text((540 + dx2, y0 + 250), "IS IT THE MOTOR?", f2("anton", max(10, int(104 * k2))), WHITE)
        if k3 > 0: p.text((540 + dx2, y0 + 355), "£20 IF IT'S NOT. £250 IF IT IS.", f2("dm", max(8, int(44 * k3))), (255, 190, 120))

@V.scene(1)
def result(p, t, L):
    a1, e1 = L(1)
    tf = at(1, "Follow")
    p.text((540, 360), "YOUR VOTES", f2("anton", 72), YEL)
    P.result_bars(p, t, a1 - 0.1, VOTES, top=440)
    labels = ["DAVE FIXES IT", "BRAND NEW ONE", "LAUNDERETTE"]
    for i, lab in enumerate(labels):
        k = prog(t, a1 + 0.1 + i * 0.2, a1 + 0.4 + i * 0.2)
        if k > 0:
            p.text((560, 440 + i * 150 + 55), lab, f2("dm", 36), INK if i == 0 else WHITE)
    pill(p, 540, 925, "A WINS: 1 VOTE TO 0", prog(t, a1 + 0.9, a1 + 1.2), bg=P.OPT_COLS["A"], size=40)
    pill(p, 540, 1025, "FOLLOW SO YOU NEVER MISS A VOTE", prog(t, tf, tf + 0.3), bg=YEL, size=34)
    pill(p, 540, 1110, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, tf + 0.6, tf + 0.9), bg=WHITE, size=30)
    # twinkles by the title, so something always moves
    for j, (sx, sy) in enumerate([(230, 345), (850, 345), (190, 395), (890, 395)]):
        sparkle(p, sx, sy, 14 + 6 * math.sin(t * 5 + j * 1.7), fill=YEL)

@V.scene(2, 5)
def repair(p, t, L):
    tm = T()
    a2, e2 = L(2); a3, e3 = L(3); a4, e4 = L(4); a5, e5 = L(5)
    kitchen(p, t)
    yf = 1150
    floor_screws(p, t) if t < tm["fixed"] else None
    fixed = t >= tm["fixed"]
    washer(p, WX, WYB, WS, t, load=1.0, spin=1.0 if fixed else 0.0, dead=not fixed, bits=not fixed,
           shake=0.25 if fixed else 0.0)
    if fixed:
        for j in range(3):
            sparkle(p, WX - 160 + j * 160, 760 - 10 * math.sin(t * 6 + j), 12, fill=WHITE)
    # Ellie with the manual
    ex, es = 175, 0.86
    P.ellie(p, ex, yf, es, "neutral" if t < a3 else ("grin" if t < a4 else "happy"), t, hold=None, talk=V.talk(t, "ellie"))
    hl = hand(ex, yf, es, t, ELLIE_DIMS, "l"); hr_ = hand(ex, yf, es, t, ELLIE_DIMS, "r")
    manual(p, (hl[0] + hr_[0]) / 2, hl[1] - 14, 0.74)
    fist(p, hl, ELLIE_DIMS, es); fist(p, hr_, ELLIE_DIMS, es)
    # Dave
    dx, ds = 895, 0.8
    if t < a3:
        dmood = "worried"
    elif t < tm["notm"]:
        dmood = "neutral"
    elif t < tm["fixed"]:
        dmood = "happy"
    else:
        dmood = "grin"
    P.dave(p, dx, yf, ds, dmood, t, hold="wrench" if t < tm["fixed"] else None, talk=V.talk(t, "dave"),
           wave=1 if t >= tm["fixed"] else 0)
    hx, hy, hr = dave_head(dx, yf, ds, t)
    # the big manual page while Ellie reads it
    manual_page(p, 540, 560, prog(t, a2, a2 + 0.3) * (1 - prog(t, a3 - 0.1, a3 + 0.1)))
    # Dave sniffs: little smell lines drift up to his nose
    if a3 - 0.1 < t < tm["notm"]:
        for j in range(3):
            q = (t * 0.9 + j / 3) % 1
            x0 = WX + 120 + 140 * q
            y0 = 760 - 40 * q
            pts = [(x0, y0), (x0 + 14, y0 - 16 - 8 * math.sin(t * 8 + j)), (x0 + 28, y0 - 30)]
            p.line(pts, OUT, 12)
            p.line(pts, (255, 170, 120), 7)
        if t > tm["beans"]:
            for j in range(4):
                bean(p, hx - 150 + j * 46, hy - 150 - 10 * math.sin(t * 5 + j), 2.6, j + t)
        pill(p, 540, 395, "SNIFF TEST", prog(t, a3, a3 + 0.3) * (1 - prog(t, tm["beans"] - 0.2, tm["beans"])), bg=WHITE, size=44)
        if t > tm["beans"]:
            pill(p, 540, 395, "SMELLS LIKE: BEANS", prog(t, tm["beans"], tm["beans"] + 0.3) * (1 - prog(t, tm["notm"] - 0.2, tm["notm"])), bg=(255, 170, 120), size=44)
    # the belt close-up
    ik = prog(t, tm["notm"] - 0.1, tm["notm"] + 0.3) * (1 - prog(t, e5 + 0.1, e5 + 0.4))
    belt_inset(p, 540, 585, 185, t, ik, fixed=fixed, t_fix=tm["fixed"])
    if tm["notm"] <= t < tm["fixed"]:
        pill(p, 540, 395, "NOT THE MOTOR!", prog(t, tm["notm"], tm["notm"] + 0.3) * (1 - prog(t, tm["belt"] - 0.2, tm["belt"])), bg=GREEN, size=48)
        if t > tm["belt"]:
            pill(p, 540, 395, "SNAPPED BELT", prog(t, tm["belt"], tm["belt"] + 0.3) * (1 - prog(t, tm["new"] - 0.2, tm["new"])), bg=RED, fg=WHITE, size=48)
        if t > tm["new"]:
            pill(p, 540, 395, "NEW BELT: £20", prog(t, tm["new"], tm["new"] + 0.3), bg=YEL, size=48)
        P.money_pop(p, t, tm["new"] + 0.2, "-£20", x=840, y=560, colour=RED)
    if fixed:
        pill(p, 540, 395, "FIXED!", prog(t, tm["fixed"], tm["fixed"] + 0.3) * (1 - prog(t, tm["screw"] - 0.2, tm["screw"])), bg=GREEN, size=56)
        if t > tm["screw"]:
            pill(p, 540, 395, "1 SCREW LEFT OVER", prog(t, tm["screw"], tm["screw"] + 0.3), bg=WHITE, size=46)
            # the leftover screw, held up high
            q = eback(prog(t, tm["screw"], tm["screw"] + 0.35))
            sx, sy = 930, 560 + 6 * math.sin(t * 4)
            if q > 0:
                screw(p, sx, sy - 80 * q, 2.0 * q, 0.25 * math.sin(t * 3))
                for j in range(3):
                    sparkle(p, sx - 60 + j * 60, sy - 150 - 8 * math.sin(t * 6 + j), 10, fill=YEL)

@V.scene(6, 9)
def kangadog(p, t, L):
    tm = T()
    a6, e6 = L(6); a7, e7 = L(7); a8, e8 = L(8); a9, e9 = L(9)
    kitchen(p, t)
    yf = 1150
    washer(p, 905, 1100, 0.72, t, load=0.0 if t > a7 else 0.6, spin=0.0)
    # Sue, adding a screw to her spreadsheet
    sx_, ss = 175, 0.84
    smood = "neutral" if t < a6 else ("grin" if t < a7 else ("worried" if t < a8 else "happy"))
    P.sue(p, sx_, yf, ss, smood, t, hold="phone", talk=V.talk(t, "sue"))
    sk = eback(prog(t, a6, a6 + 0.35) * (1 - prog(t, a7 - 0.25, a7)))
    if sk > 0:
        w, h = 560 * sk, 300 * sk
        cx, cy = 560, 560
        p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 24, fill=(250, 250, 246), shadow=True)
        if sk > 0.9:
            p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 56], 24, fill=(61, 170, 110))
            p.text((cx, cy - h / 2 + 30), "SUE'S SPREADSHEET", f2("dm", 30), WHITE)
            rows = [("Belt", "-£20", (255, 214, 214)), ("Screws left over", "1", (214, 236, 255)), ("Dave's mood", "SMUG", (255, 244, 200))]
            for i, (a, b, c) in enumerate(rows):
                y = cy - 60 + i * 66
                q = prog(t, a6 + 0.3 + i * 0.25, a6 + 0.5 + i * 0.25)
                if q <= 0: continue
                p.rect([cx - w / 2 + 14, y - 28, cx + w / 2 - 14, y + 28], fill=c)
                p.text((cx - w / 2 + 34, y), a, f2("dm", 32), INK, anchor="lm")
                p.text((cx + w / 2 - 34, y), b, f2("anton", 38), INK, anchor="rm")
    # Alfie by the washing machine, pulling out the costume
    ax, as_ = 600, 0.8
    amood = "neutral" if t < a7 else ("shock" if t < a8 else ("worried" if t < a9 else "grin"))
    P.alfie(p, ax, yf, as_, amood, t, talk=V.talk(t, "alfie"), wave=1 if t > a9 else 0)
    if a7 - 0.2 < t < a8 + 0.4:
        hl = alfie_hand(ax, yf, as_, t, "l")
        q = prog(t, a7 - 0.2, a7 + 0.3)
        cx, cy = lerp(800, hl[0] - 10, eo(q)), lerp(1000, hl[1] - 40, eo(q)) - 40 * math.sin(math.pi * q)
        if t > a8:     # handed over to Crumbs
            q2 = prog(t, a8, a8 + 0.4)
            cx, cy = lerp(cx, 405, eo(q2)), lerp(cy, 960, eo(q2))
        costume(p, cx, cy, 0.55, 0.1 * math.sin(t * 5))
        fist(p, hl, ALFIE_DIMS, as_)
    ts = tm["shrunk"]
    if a7 <= t < a8:
        pill(p, 540, 395, "THE KANGAROO COSTUME", prog(t, a7, a7 + 0.3) * (1 - prog(t, ts - 0.2, ts)), bg=(186, 124, 72), fg=WHITE, size=40)
        if t > ts:
            pill(p, 540, 395, "HOT WASH: SHRUNK!", prog(t, ts, ts + 0.3), bg=RED, fg=WHITE, size=46)
            big = eback(prog(t, ts, ts + 0.4))
            if big > 0:
                # before and after sizes
                costume(p, 400, 620, 1.1 * big, -0.1)
                costume(p, 700, 660, 0.45 * big, 0.1)
                p.arrow((505, 640), (635, 652), INK, 10, 30)
    # Crumbs, in the shrunk costume
    if t >= a8:
        q = eo(prog(t, a8 + 0.3, a8 + 0.9))
        ck = prog(t, a8 + 0.5, a8 + 0.8)
        cx = lerp(-200, 405, q)
        hop = hop_y(t, 70, 6.5) if t > a9 - 0.1 else 0
        kanga_crumbs(p, cx, yf, 0.55, t, hop=hop, ears_k=ck)
        if t > a9:
            pill(p, 540, 395, "IT FITS!", prog(t, a9, a9 + 0.3) * (1 - prog(t, tm["kd"] - 0.2, tm["kd"])), bg=GREEN, size=52)
        if t > tm["kd"]:
            pill(p, 540, 395, "KANGA-DOG!", prog(t, tm["kd"], tm["kd"] + 0.3), bg=YEL, size=60)
            for j in range(4):
                sparkle(p, 200 + j * 90, 760 - 12 * math.sin(t * 6 + j), 12, fill=WHITE)
        elif t < a9:
            pill(p, 540, 395, "CRUMBS TRIES IT ON", prog(t, a8, a8 + 0.3), bg=WHITE, size=44)

@V.scene(10)
def stats(p, t, L):
    a10, e10 = L(10)
    ceiling_beans(p, t, 10)
    P.stats_panel(p, t, a10 - 0.2, [("MONEY", 35.3, GREEN, "£353.00"), ("HAPPINESS", 75, YEL, "75/100"), ("HOUSE", 60, ORANGE, "60/100")])
    tm_ = at(10, "Minus")
    P.money_pop(p, t, tm_, "-£20", x=540, y=520, colour=RED)
    th = at(10, "Happiness") + 0.6
    pill(p, 540, 1000, "HAPPINESS +5  ·  HOUSE +5", prog(t, th, th + 0.3), bg=YEL, size=36)
    ts = at(10, "Day four")
    pill(p, 540, 1095, "ELLIE'S NO-PHONE DAY 4/7: SURVIVED", prog(t, ts, ts + 0.3), bg=PURPLE, fg=WHITE, size=30)
    tl = at(10, "House")
    pill(p, 540, 410, "CLEAN TEA TOWELS. BEANS STILL ON THE CEILING.", prog(t, tl, tl + 0.3), bg=(255, 170, 120), size=26)

def phone_post(p, t, t0, cx=650, cy=720):
    """Sue's street-chat post: the kanga-dog photo, then the replies roll in."""
    k = eback(prog(t, t0, t0 + 0.45))
    if k <= 0: return
    w, h = 470 * k, 760 * k
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 56 * k, fill=(30, 34, 44), shadow=True)
    p.rr([cx - w / 2 + 16, cy - h / 2 + 16, cx + w / 2 - 16, cy + h / 2 - 16], 44 * k, fill=(240, 244, 250))
    if k < 0.95: return
    p.rect([cx - 219, cy - 344, cx + 219, cy - 290], fill=(61, 170, 110))
    p.text((cx, cy - 317), "STREET CHAT  ·  94", f2("dm", 28), WHITE)
    # the photo
    p.rr([cx - 200, cy - 276, cx + 200, cy - 40], 18, fill=(236, 214, 170))
    p.rect([cx - 200, cy - 100, cx + 200, cy - 40], fill=(150, 110, 80))
    kanga_crumbs(p, cx + 40, cy - 58, 0.42, t, hop=hop_y(t, 18, 6.5), ears_k=1.0)
    p.text((cx - 120, cy - 240), "SUE", f2("dm", 24), (61, 140, 90))
    replies = ["Photo with him at the fair?!", "Me too! x3", "Bev: I'll bring my wellies", "Can he do a hop?"]
    for i, r in enumerate(replies):
        q = eback(prog(t, t0 + 0.9 + i * 0.45, t0 + 1.2 + i * 0.45))
        if q <= 0: continue
        y = cy + 10 + i * 78
        bw = min(410, len(r) * 12.5 + 44) * q
        p.rr([cx - 200, y, cx - 200 + bw, y + 60 * q], 22, fill=(214, 226, 236))
        if q > 0.9:
            p.text((cx - 180, y + 30), r, f2("dm", 25), INK, anchor="lm")

@V.scene(11)
def post(p, t, L):
    a11, e11 = L(11)
    P.living_room(p, t, FUND / 1000)
    ceiling_beans(p, t, 10)
    yf = 1150
    P.sue(p, 185, yf, 0.86, "grin", t, hold="phone", talk=V.talk(t, "sue"))
    phone_post(p, t, a11 - 0.1)
    tf = at(11, "Christmas fair")
    pill(p, 250, 620, "FAIR: TOMORROW!", prog(t, tf, tf + 0.3), bg=RED, fg=WHITE, size=32)

@V.scene(12, 14)
def vote(p, t, L):
    a12, e12 = L(12); a13, e13 = L(13); a14, _ = L(14)
    if t < a13 - 0.2:
        tA, tB, tC = at(12, "A:"), at(12, "B:"), at(12, "Or C")
        P.vote_card(p, t, tA - 0.6, "WHAT DO THEY DO AT THE FAIR?", OPTIONS, gap=(tC - tA) / 2)
        # little icons beside each option once it is up
        for i, (tt, draw) in enumerate([(tA, "pie"), (tB, "dog"), (tC, "gift")]):
            q = eback(prog(t, tt, tt + 0.4))
            if q <= 0: continue
            y = 330 + 190 + i * 210 + 90
            if draw == "pie":
                mince_pie(p, 920, y, 0.9 * q)
            elif draw == "dog":
                for sx in (-1, 1):
                    ex = 920 + sx * 22
                    p.ell([ex - 16 * q - 4, y - 62 * q - 4, ex + 16 * q + 4, y + 10 * q + 4], fill=OUT)
                    p.ell([ex - 16 * q, y - 62 * q, ex + 16 * q, y + 10 * q], fill=ROO)
            else:
                present(p, 920, y + 10, 0.6 * q)
        return
    if t < a14 - 0.2:
        P.living_room(p, t, FUND / 1000)
        string_lights(p, t)
        k = eback(prog(t, a13 - 0.25, a13 + 0.15))
        ex, es, yf = 430, 0.95, 1150
        P.ellie(p, ex, yf, es * max(0.01, k), "grin", t, hold=None, talk=V.talk(t, "ellie"))
        if k > 0.9:
            hl = hand(ex, yf, es, t, ELLIE_DIMS, "l"); hr_ = hand(ex, yf, es, t, ELLIE_DIMS, "r")
            present(p, (hl[0] + hr_[0]) / 2, hl[1] - 40 + 6 * math.sin(t * 3), 1.15)
            fist(p, hl, ELLIE_DIMS, es); fist(p, hr_, ELLIE_DIMS, es)
            for i, c in enumerate([(90, 170, 255), (61, 200, 150), (255, 140, 200)]):
                present(p, 760 + i * 95, 1110 - (i % 2) * 20, 0.7, c, YEL if i != 1 else WHITE)
        th = at(13, "holding")
        pill(p, ex, 575, "TEAM C!", prog(t, a13 + 0.1, a13 + 0.4), bg=P.OPT_COLS["C"], size=48)
        pill(p, 540, 395, "NO PHONE = FREE HANDS", prog(t, th, th + 0.3), bg=PURPLE, fg=WHITE, size=40)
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
    td = at(14, "Day twelve")
    pill(p, 540, 700, "DAY 12 TOMORROW", prog(t, td, td + 0.4), bg=YEL, size=40)

if __name__ == "__main__":
    V.main()
