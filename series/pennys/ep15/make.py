import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P

DAY = 15
FUND = 516.00         # C won 1-0-0: Alfie paid the £20 back with chores (496 -> 516)
VOTES = {"A": 0, "B": 0, "C": 1}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "Alfie could meet a real kangaroo tomorrow. But it costs sixty pounds.", "Alfie could *meet* a *real kangaroo* tomorrow. But it costs *£60*."),
    ("alfie", "It's Kevin! Please!", "It's *Kevin!* *Please!*"),
    ("narrator", "Go, save it, or Dad's washing-machine deal? You decide at the end. Follow, so you never miss a vote.", "*Go*, *save it*, or Dad's *washing-machine deal*? You decide at the end. *Follow*, so you never miss a *vote*."),
    ("narrator", "But first: this morning, you voted C. Alfie paid back the twenty pounds with chores.", "But first: this *morning*, you voted *C*. Alfie paid back the *£20* with *chores*."),
    ("narrator", "Ten chores, two pounds each. He hoovered the glitter, filled Crumbs' fourteen holes, and did the washing.", "*10 chores*, *£2* each. He hoovered the *glitter*, filled Crumbs' *14 holes*, and did the *washing*."),
    ("dave", "He read the manual! He's eight!", "He read the *manual!* He's *eight!*"),
    ("ellie", "He hoovered my room. I didn't know my carpet was beige.", "He hoovered *my room*. I didn't know my carpet was *beige*."),
    ("alfie", "And look! The lights remote, in hole fourteen!", "And look! The *lights remote*, in *hole 14!*"),
    ("sue", "Twenty pounds back. Goodbye, I-O-U!", "*£20* back. *Goodbye*, *IOU!*"),
    ("narrator", "Fund: five hundred and sixteen pounds. Happiness: eighty-five out of a hundred. House: sixty-five.", "Fund: *£516*. Happiness: *85/100*. House: *65/100*."),
    ("narrator", "Then the zoo wrote: adopters can feed their kangaroo tomorrow night. Fifteen pounds a ticket. And their washing machine's broken.", "Then the *zoo* wrote: adopters can *feed* their kangaroo *tomorrow night*. *£15* a ticket. And their *washing machine's broken*."),
    ("narrator", "A: everyone goes, for sixty pounds. B: save it for Australia. Or C: Dad fixes the zoo's washing machine for free tickets. But if he's slow, they miss the feeding.", "*A*: *everyone goes*, for *£60*. *B*: *save it* for *Australia*. Or *C*: Dad *fixes* the zoo's washing machine for *free tickets*. But if he's *slow*, they *miss the feeding*."),
    ("alfie", "Pick A! I've waited my whole life!", "Pick *A!* I've waited my *whole life!*"),
    ("sue", "Pick B. Australia's full of kangaroos!", "Pick *B*. Australia's *full* of *kangaroos!*"),
    ("dave", "Pick C. Washing machines? That's my thing!", "Pick *C*. *Washing machines?* That's *my thing!*"),
    ("ellie", "Dad. It's a zoo. Think what's in that washing.", "Dad. It's a *zoo*. Think what's *in* that washing."),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day sixteen, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 16*, tomorrow."),
]

V = Video(
    "pennys-ep15", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
)


OPTIONS = [("A", "Everyone goes", "-£60, ALFIE MEETS KEVIN"),
           ("B", "Save it", "£0, FOR AUSTRALIA"),
           ("C", "Dad's zoo repair", "FREE, IF HE'S QUICK")]
MINI = [("A", "EVERYONE GOES", "-£60"),
        ("B", "SAVE IT", "FOR AUSTRALIA"),
        ("C", "DAD'S ZOO REPAIR", "FREE IF HE'S QUICK")]

OUT = P.OUT
ROO = (176, 112, 64)          # kangaroo costume brown
ROO_IN = (236, 176, 150)
KEV = (204, 122, 70)          # Kevin, a real (red) kangaroo
KEV_BELLY = (242, 204, 160)
BULBS = [(255, 90, 95), (255, 210, 63), (61, 220, 151), (90, 170, 255), (255, 140, 200)]
GLITTER = [(255, 120, 200), (255, 214, 80), (120, 230, 255), (250, 250, 255), (190, 140, 255)]
BEAN = (222, 92, 44)
CREAM = (252, 244, 222)
GOLD = (214, 170, 60)
PEN_BLUE = (40, 60, 160)
MUD = (110, 76, 50)
GRASS, GRASS_D = (110, 180, 90), (90, 158, 74)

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

# ---------------- props ----------------
def bean(p, x, y, s=1.0, ang=0.0):
    w, h = 11 * s, 7 * s
    ca, sa = math.cos(ang), math.sin(ang)
    pts = [(x + w * math.cos(a) * ca - h * math.sin(a) * sa, y + w * math.cos(a) * sa + h * math.sin(a) * ca) for a in [k * math.tau / 12 for k in range(12)]]
    p.poly([(px + (2 if px > x else -2), py + (2 if py > y else -2)) for px, py in pts], OUT)
    p.poly(pts, BEAN)

CEIL = [(120, 318), (930, 324), (300, 330), (760, 316), (470, 322), (620, 334), (210, 340), (850, 338), (380, 314), (1000, 330)]

def ceiling_beans(p, t, n=10, sparkly=1.0):
    for i in range(min(n, len(CEIL))):
        x, y = CEIL[i]
        bean(p, x, y, 2.3, i * 0.7)
        if i % 3 == 0:     # a slow drip
            q = (t * 0.5 + i * 0.37) % 1
            p.line([(x, y + 12), (x, y + 12 + 30 * q)], BEAN, 5)
            p.circle(x, y + 16 + 30 * q, 7, fill=BEAN)
        if sparkly > 0:
            tw = 0.5 + 0.5 * math.sin(t * 7 + i * 1.9)
            sparkle(p, x + 14, y - 4, (10 + 10 * tw) * sparkly, fill=GLITTER[i % 5])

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

def kevin(p, x, y, s, t):
    """Kevin: a real (cartoon) red kangaroo, sitting up. (x, y) = middle of his body."""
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
    E(x - 60 * s, y - 80 * s, 18 * s, 13 * s, KEV_BELLY, 0)                                                    # snout
    p.circle(x - 74 * s, y - 84 * s, 6 * s, fill=INK)                                                           # nose
    blink = (t % 3.3) < 0.12
    if blink:
        p.line([(x - 44 * s, y - 98 * s), (x - 30 * s, y - 98 * s)], INK, max(2, 3 * s))
    else:
        p.circle(x - 37 * s, y - 98 * s, 7 * s, fill=INK)
        p.circle(x - 35 * s, y - 100 * s, 2.5 * s, fill=WHITE)
    p.arc([x - 70 * s, y - 82 * s, x - 48 * s, y - 66 * s], 20, 150, OUT, max(2, 3 * s))                     # smile
    E(x - 38 * s, y - 24 * s, 9 * s, 20 * s, KEV, ow)                                                          # little arms
    E(x - 18 * s, y - 20 * s, 9 * s, 20 * s, shade(KEV, .9), ow)

def zoo_letter(p, cx, cy, sc, k, t):
    """The zoo's letter: feed your kangaroo tomorrow night, £15 a ticket."""
    k = eback(clamp(k))
    if k <= 0: return
    w, h = 360 * sc * k, 250 * sc * k
    p.rr([cx - w / 2 - 5, cy - h / 2 - 5, cx + w / 2 + 5, cy + h / 2 + 5], 16 * sc, fill=OUT, shadow=True)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 14 * sc, fill=CREAM)
    if k < 0.9: return
    x0, y0 = cx - w / 2, cy - h / 2
    p.rr([x0, y0, x0 + w, y0 + 46 * sc], 14 * sc, fill=(60, 140, 90))
    p.rect([x0, y0 + 30 * sc, x0 + w, y0 + 46 * sc], fill=(60, 140, 90))
    p.text((cx, y0 + 24 * sc), "THE ZOO · CHRISTMAS EVENING", f2("anton", max(8, int(24 * sc))), WHITE)
    ph = [x0 + 18 * sc, y0 + 60 * sc, x0 + 140 * sc, y0 + h - 18 * sc]
    p.rect([ph[0] - 3, ph[1] - 3, ph[2] + 3, ph[3] + 3], fill=OUT)
    p.rect(ph, fill=(70, 80, 140))                                            # evening sky
    p.rect([ph[0], ph[3] - 36 * sc, ph[2], ph[3]], fill=(226, 150, 90))      # red ground
    for j in range(4):                                                         # fairy lights
        p.circle(ph[0] + 16 * sc + j * 30 * sc, ph[1] + 14 * sc + 6 * sc * (j % 2), 5 * sc, fill=BULBS[j])
    kevin(p, ph[0] + 62 * sc, ph[3] - 60 * sc, 0.46 * sc, t)
    tx = cx + 72 * sc
    p.text((tx, y0 + 84 * sc), "FEED YOUR", f2("anton", max(8, int(34 * sc))), INK)
    p.text((tx, y0 + 124 * sc), "KANGAROO", f2("anton", max(8, int(40 * sc))), (170, 90, 40))
    p.text((tx, y0 + 166 * sc), "TOMORROW, 5PM", f2("dm", max(8, int(22 * sc))), (90, 80, 90))
    p.rr([tx - 92 * sc, y0 + 188 * sc, tx + 92 * sc, y0 + 226 * sc], 18 * sc, fill=YEL)
    p.text((tx, y0 + 207 * sc), "£15 A TICKET", f2("anton", max(8, int(26 * sc))), INK)

def iou_half(p, cx, cy, sc, ang, side):
    """One half of Alfie's torn-up IOU."""
    w, h = 115 * sc, 150 * sc
    ca, sa = math.cos(ang), math.sin(ang)
    def R(px, py): return (cx + px * ca - py * sa, cy + px * sa + py * ca)
    if side < 0:
        pts = [(-w, -h / 2), (0, -h / 2), (-14 * sc, -h / 4), (8 * sc, 0), (-10 * sc, h / 4), (0, h / 2), (-w, h / 2)]
    else:
        pts = [(0, -h / 2), (w, -h / 2), (w, h / 2), (0, h / 2), (-10 * sc, h / 4), (8 * sc, 0), (-14 * sc, -h / 4)]
    p.poly([R(px + (3 if px > 0 else -3), py + (3 if py > 0 else -3)) for px, py in pts], OUT)
    p.poly([R(px, py) for px, py in pts], (255, 244, 160))
    txt = "IOU" if side < 0 else "£20"
    p.text(R(side * w * 0.5, -12 * sc), txt, f2("anton", max(8, int(46 * sc))), PEN_BLUE)

def hoover(p, hx, hy, s, t, on=True):
    """Upright hoover, handle in the hand at (hx, hy), base on the floor."""
    bx, by = hx + 70 * s, 1132
    P.oline(p, (hx, hy), (bx - 10 * s, by - 150 * s), (150, 156, 170), 12 * s, ow=4)
    P.orr(p, [bx - 48 * s, by - 230 * s, bx + 20 * s, by - 90 * s], 20 * s, (220, 70, 90), ow=4)   # bag
    p.rr([bx - 30 * s, by - 200 * s, bx + 2 * s, by - 120 * s], 10 * s, fill=tint((220, 70, 90), .3))
    P.orr(p, [bx - 80 * s, by - 52 * s, bx + 90 * s, by], 16 * s, (90, 96, 112), ow=4)              # base
    p.rect([bx - 70 * s, by - 10 * s, bx + 80 * s, by - 2 * s], fill=(50, 54, 64))
    if on:
        for j in range(3):   # motion lines
            q = (t * 3 + j / 3) % 1
            p.line([(bx + 100 * s + 30 * q * s, by - 40 * s + j * 14 * s), (bx + 130 * s + 30 * q * s, by - 40 * s + j * 14 * s)], WHITE, 4)
    return bx, by

GL = [(random.Random(k * 5).uniform(90, 990), random.Random(k * 5 + 1).uniform(1040, 1140), random.Random(k * 5 + 2).uniform(0.6, 1.3)) for k in range(40)]

def floor_glitter(p, t, sweep_x):
    """Glitter left on the floor: gone wherever the hoover has been (x < sweep_x)."""
    for i, (x, y, sp) in enumerate(GL):
        if x < sweep_x: continue
        tw = 0.55 + 0.45 * math.sin(t * 9 + i * 1.3)
        sparkle(p, x, y, (6 + 6 * sp) * tw + 2, fill=GLITTER[i % 5])

def washer_ok(p, cx, cy, s, t, spin=True):
    """The Pennys' washing machine, running fine this time."""
    P.orr(p, [cx - 70 * s, cy - 84 * s, cx + 70 * s, cy + 84 * s], 12 * s, (236, 236, 240), ow=4)
    p.rect([cx - 70 * s, cy - 84 * s, cx + 70 * s, cy - 52 * s], fill=(200, 204, 212))
    p.rr([cx + 2 * s, cy - 78 * s, cx + 62 * s, cy - 58 * s], 4 * s, fill=INK)
    p.text((cx + 32 * s, cy - 68 * s), "SPIN", f2("dm", max(8, int(15 * s))), GREEN)
    P.ocircle(p, cx, cy + 14 * s, 46 * s, (90, 96, 112), ow=4, shaded=False)
    p.circle(cx, cy + 14 * s, 34 * s, fill=(150, 200, 230))
    a0 = t * 9 if spin else 0
    for j in range(3):   # tea towels going round
        a = a0 + j * math.tau / 3
        px, py = cx + 18 * s * math.cos(a), cy + 14 * s + 18 * s * math.sin(a)
        p.circle(px, py, 11 * s, fill=[(214, 64, 70), (255, 210, 63), (90, 170, 255)][j])
    for j in range(4):   # bubbles
        q = (t * 0.9 + j / 4) % 1
        p.circle(cx - 30 * s + j * 20 * s, cy - 96 * s - 50 * s * q, (8 + 6 * q) * s, outline=(200, 230, 255), width=3)
    if spin:
        sh = 3 * math.sin(t * 40)
        p.line([(cx - 80 * s + sh, cy + 70 * s), (cx - 96 * s + sh, cy + 70 * s)], OUT, 4)
        p.line([(cx + 80 * s - sh, cy + 70 * s), (cx + 96 * s - sh, cy + 70 * s)], OUT, 4)

def washer_broken(p, cx, cy, s, t):
    """A broken washing machine (the zoo's), smoking."""
    P.orr(p, [cx - 70 * s, cy - 84 * s, cx + 70 * s, cy + 84 * s], 12 * s, (236, 236, 240), ow=4)
    p.rect([cx - 70 * s, cy - 84 * s, cx + 70 * s, cy - 52 * s], fill=(200, 204, 212))
    p.rr([cx + 8 * s, cy - 78 * s, cx + 62 * s, cy - 58 * s], 4 * s, fill=INK)
    if (t % 0.8) < 0.5:
        p.text((cx + 35 * s, cy - 68 * s), "ERR", f2("dm", max(8, int(16 * s))), RED)
    P.ocircle(p, cx, cy + 14 * s, 46 * s, (90, 96, 112), ow=4, shaded=False)
    p.circle(cx, cy + 14 * s, 34 * s, fill=(150, 200, 230))
    p.rect([cx - 24 * s, cy + 4 * s, cx + 24 * s, cy + 30 * s], fill=(214, 170, 110))   # a zoo blanket
    for j in range(3):   # smoke
        q = (t * 0.8 + j / 3) % 1
        p.circle(cx - 30 * s + j * 30 * s, cy - 96 * s - 60 * s * q, (14 + 10 * q) * s, fill=(170, 172, 180))

def manual(p, cx, cy, s, k=1.0):
    """The washing machine manual."""
    k = eback(clamp(k))
    if k <= 0: return
    w, h = 130 * s * k, 170 * s * k
    p.rr([cx - w / 2 - 4, cy - h / 2 - 4, cx + w / 2 + 4, cy + h / 2 + 4], 8 * s, fill=OUT)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 6 * s, fill=(90, 170, 255))
    p.rect([cx - w / 2, cy - h / 2, cx - w / 2 + 14 * s * k, cy + h / 2], fill=(60, 120, 200))
    if k < 0.9: return
    p.text((cx + 6 * s, cy - 30 * s), "MANUAL", f2("anton", max(8, int(30 * s))), WHITE)
    washer_icon_y = cy + 30 * s
    p.rr([cx - 22 * s, washer_icon_y - 26 * s, cx + 34 * s, washer_icon_y + 30 * s], 6 * s, fill=WHITE)
    p.circle(cx + 6 * s, washer_icon_y + 6 * s, 16 * s, fill=(90, 170, 255))

def remote(p, cx, cy, s, ang=0.0, muddy=True):
    """The Christmas lights remote, dug up from hole 14."""
    w, h = 54 * s, 140 * s
    ca, sa = math.cos(ang), math.sin(ang)
    def R(px, py): return (cx + px * ca - py * sa, cy + px * sa + py * ca)
    def box(x0, y0, x1, y1, col, grow=0):
        p.poly([R(x0 - grow, y0 - grow), R(x1 + grow, y0 - grow), R(x1 + grow, y1 + grow), R(x0 - grow, y1 + grow)], col)
    box(-w / 2, -h / 2, w / 2, h / 2, OUT, 4)
    box(-w / 2, -h / 2, w / 2, h / 2, (40, 44, 56))
    for j in range(5):
        p.circle(*R(0, -h / 2 + 24 * s + j * 24 * s), 8 * s, fill=BULBS[j])
    if muddy:
        for (dx, dy, r) in [(-14, 30, 14), (12, 50, 10), (-6, -40, 9), (16, -10, 8)]:
            p.circle(*R(dx * s, dy * s), r * s, fill=MUD)

def spade(p, x, yf, s):
    P.oline(p, (x, yf - 300 * s), (x, yf - 60 * s), (176, 128, 92), 12 * s, ow=4)
    p.rr([x - 34 * s, yf - 320 * s, x + 34 * s, yf - 296 * s], 8 * s, fill=OUT)
    p.poly([(x - 44 * s, yf - 70 * s), (x + 44 * s, yf - 70 * s), (x + 34 * s, yf + 10 * s), (x, yf + 26 * s), (x - 34 * s, yf + 10 * s)], OUT)
    p.poly([(x - 38 * s, yf - 64 * s), (x + 38 * s, yf - 64 * s), (x + 29 * s, yf + 4 * s), (x, yf + 18 * s), (x - 29 * s, yf + 4 * s)], (170, 176, 188))

HOLES = [(130, 960), (300, 940), (470, 955), (640, 942), (810, 958), (960, 946),
         (210, 1010), (380, 1000), (560, 1012), (730, 998), (900, 1010),
         (120, 1070), (470, 1075), (650, 1068)]

def garden(p, t, filled_k=1.0):
    p.rect([0, 300, 1080, 760], fill=(150, 205, 245))
    p.ell([120 + (t * 14) % 300, 380, 270 + (t * 14) % 300, 430], fill=WHITE)
    p.ell([620 + (t * 9) % 200, 420, 740 + (t * 9) % 200, 460], fill=WHITE)
    # the house wall and back door on the left
    p.rect([0, 300, 150, 900], fill=(214, 150, 120))
    for y in range(320, 900, 40):
        p.line([(0, y), (150, y)], (190, 128, 100), 3)
    p.rr([30, 600, 120, 900], 8, fill=OUT)
    p.rr([36, 606, 114, 900], 6, fill=(90, 140, 200))
    # fence
    for x in range(150, 1081, 62):
        p.poly([(x, 610), (x + 28, 586), (x + 56, 610), (x + 56, 900), (x, 900)], OUT)
        p.poly([(x + 4, 612), (x + 28, 592), (x + 52, 612), (x + 52, 900), (x + 4, 900)], (196, 150, 100))
    p.rect([150, 680, 1080, 694], fill=(150, 110, 76))
    p.rect([150, 820, 1080, 834], fill=(150, 110, 76))
    # the lawn
    p.rect([0, 880, 1080, 1170], fill=GRASS)
    with p.flat():
        for i in range(40):
            x = (i * 97) % 1080
            y = 900 + (i * 53) % 260
            p.line([(x, y), (x + 6, y - 16)], GRASS_D, 4)
    # Crumbs' 14 holes, all filled in (little mounds of fresh soil)
    for i, (x, y) in enumerate(HOLES):
        k = clamp(filled_k * 14 - i)
        if k <= 0:
            p.ell([x - 46, y - 16, x + 46, y + 16], fill=(70, 48, 34))
        else:
            p.ell([x - 48, y - 18 * k, x + 48, y + 14], fill=(120, 84, 56))
            p.ell([x - 30, y - 14 * k, x + 20, y - 4 * k], fill=(146, 104, 72))

def stink(p, x, y, s, t):
    for j in range(3):
        q = (t * 0.8 + j / 3) % 1
        pts = [(x + (j - 1) * 40 * s + 12 * s * math.sin(q * 8 + k), y - k * 14 * s - 50 * s * q) for k in range(6)]
        p.line(pts, (130, 190, 80), max(3, 6 * s))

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

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    pill(p, 830, 192, "KANGAROOS ADOPTED: 1", 1.0, bg=KEV, fg=WHITE, size=24)

# ---------------- timings ----------------
def T():
    return dict(
        roo=at(0, "kangaroo"),
        sixty=at(0, "sixty"),
        kevin=at(1, "Kevin"),
        follow=at(2, "Follow") - 0.45,
        glitter=at(4, "glitter"),
        holes=at(4, "filled"),
        washing=at(4, "did the washing"),
        beige=at(6, "beige"),
        remote=at(7, "The lights"),
        hole14=at(7, "hole"),
        goodbye=at(8, "Goodbye"),
    )

@V.sounds
def sounds(L):
    tm = T()
    out = [(0.02, "thud"), (0.36, "pop"), (0.8, "pop"), (1.2, "pop"), (1.6, "pop"), (tm["roo"], "boing"), (3.0, "whoosh")]
    out += [(tm["sixty"], "cash"), (tm["kevin"], "ding")]
    out += [(at(2, "Go"), "pop"), (at(2, "save"), "pop"), (at(2, "Dad's"), "pop"), (tm["follow"], "ding")]
    out += [(L(3)[0] + 0.2, "pop"), (L(3)[0] + 0.4, "pop"), (L(3)[0] + 0.6, "pop"), (at(3, "C."), "ding"), (at(3, "twenty"), "cash")]
    out += [(at(4, "two pounds"), "cash"), (tm["glitter"], "whoosh"), (tm["holes"], "thud"), (tm["washing"], "pop")]
    out += [(L(5)[0], "ding"), (at(5, "eight"), "boing")]
    out += [(L(6)[0] + 0.1, "pop"), (tm["beige"], "boing")]
    out += [(tm["remote"] - 0.1, "ding"), (tm["hole14"], "pop")]
    out += [(L(8)[0] + 0.1, "cash"), (tm["goodbye"], "whoosh")]
    out += [(at(9, "Fund"), "ding"), (at(9, "Happiness") + 0.6, "pop"), (at(9, "House"), "pop")]
    out += [(L(10)[0] + 0.05, "whoosh"), (at(10, "Fifteen"), "cash"), (at(10, "broken"), "thud")]
    out += [(at(11, "A:"), "pop"), (at(11, "B:") - 0.1, "pop"), (at(11, "Or C") - 0.1, "pop"), (at(11, "miss"), "thud")]
    out += [(L(12)[0] + 0.05, "ding"), (L(13)[0] + 0.05, "ding"), (at(13, "kangaroos"), "boing")]
    out += [(L(14)[0] + 0.05, "ding"), (L(15)[0] + 0.05, "thud"), (at(15, "Think"), "boing")]
    out += [(L(16)[0] + 0.1, "pop"), (at(16, "or Crumbs"), "boing"), (at(16, "Day sixteen"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0, 2)
def hook(p, t, L):
    tm = T()
    a1, e1 = L(1); a2, e2 = L(2)
    yf = 1150
    P.living_room(p, t, FUND / 1000)
    ceiling_beans(p, t, 10, sparkly=1.0)
    # Sue with the holiday jar: £60 is a lot
    sx, ss = 215, 0.84
    P.sue(p, sx, yf, ss, "worried", t)
    P.jar(p, sx + 185, 1060, 0.9, FUND / 1000)
    ts = tm["sixty"]
    pill(p, sx + 205, 868, "-£60?", prog(t, ts, ts + 0.3), bg=RED, fg=WHITE, size=40)
    # Alfie, hopping with the zoo's letter
    ax, as_ = 790, 0.88
    hop = 30 * abs(math.sin(math.pi * prog(t, tm["kevin"] - 0.1, tm["kevin"] + 0.5))) + 10 * abs(math.sin(t * 5))
    P.alfie(p, ax, yf - hop, as_, "grin", t, talk=V.talk(t, "alfie"))
    big = eback(prog(t, a1 - 0.15, a1 + 0.25))
    csc = 0.74 + 0.1 * big
    cy = 1040 - hop - 14 * big
    zoo_letter(p, ax - 20, cy, csc, 1.0, t)
    for sx_ in (-1, 1):
        fist(p, (ax - 20 + sx_ * 180 * csc, cy + 10), ALFIE_DIMS, as_)
    if a1 - 0.1 < t < a2:
        for j, hx_ in enumerate((ax - 175, ax - 120, ax + 125, ax + 180)):
            q = ((t - a1) * 1.4 + j / 4) % 1
            heart(p, hx_, 860 - 120 * q, 16 * (1 - q) + 4)
    # the A/B/C choice: inside the title card by 2 s, then it rises to the top; follow ask by ~10 s
    slide = eio(prog(t, 3.0, 3.5))
    hi = {}
    for L_, word in (("A", "Go"), ("B", "save"), ("C", "Dad's")):
        tt = at(2, word)
        hi[L_] = prog(t, tt - 0.05, tt + 0.1) * (1 - prog(t, tt + 0.6, tt + 0.8))
    out_k = slide
    if out_k < 1:
        y0, dx2 = 330, -1200 * out_k
        p.rect([0 + dx2, y0, 1080 + dx2, 900], fill=(11, 18, 32, 235))
        k1 = eback(prog(t, 0.0, 0.3)); k2 = eback(prog(t, 0.2, 0.5)); k3 = eback(prog(t, 0.45, 0.75))
        if k1 > 0: p.text((540 + dx2, y0 + 62), "DAY 15", f2("anton", max(10, int(104 * k1))), YEL)
        if k2 > 0: p.text((540 + dx2, y0 + 158), "MEET A REAL KANGAROO?", f2("anton", max(10, int(80 * k2))), WHITE)
        if k3 > 0: p.text((540 + dx2, y0 + 238), "TICKETS: £60. PICK ONE:", f2("dm", max(8, int(44 * k3))), (255, 190, 120))
    mini_vote(p, t, [3.15, 0.8, 1.15, 1.5], tm["follow"], dy=176 * (1 - slide), hi=hi)

@V.scene(3)
def result(p, t, L):
    a3, e3 = L(3)
    p.text((540, 360), "YOUR VOTE", f2("anton", 72), YEL)
    P.result_bars(p, t, a3 - 0.1, VOTES, top=440)
    labels = ["KEEP KEVIN", "CANCEL HIM", "ALFIE DOES CHORES"]
    for i, lab in enumerate(labels):
        k = prog(t, a3 + 0.1 + i * 0.2, a3 + 0.4 + i * 0.2)
        if k > 0:
            p.text((560, 440 + i * 150 + 55), lab, f2("dm", 36), INK if i == 2 else WHITE)
    pill(p, 540, 925, "C WINS: 1 VOTE TO 0", prog(t, a3 + 0.9, a3 + 1.2), bg=P.OPT_COLS["C"], size=40)
    pill(p, 540, 1025, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, a3 + 1.3, a3 + 1.6), bg=WHITE, size=30)
    for j, (sx, sy) in enumerate([(250, 345), (830, 345), (210, 395), (870, 395)]):
        sparkle(p, sx, sy, 14 + 6 * math.sin(t * 5 + j * 1.7), fill=YEL)

def chore_chart(p, t, t0, a4, tm, k_out=0.0):
    """Sue's chore spreadsheet: 10 boxes, £2 a tick."""
    k = eback(prog(t, t0, t0 + 0.4)) * (1 - eio(k_out))
    if k <= 0.02: return
    cx, top, w, h = 540, 345, 900 * k, 330 * k
    p.rr([cx - w / 2, top, cx + w / 2, top + h], 30, fill=(20, 30, 50), outline=YEL, width=5, shadow=True)
    if k < 0.9: return
    p.text((cx, top + 46), "ALFIE'S CHORES · £2 EACH", f2("anton", 50), YEL)
    n = int(10 * clamp(prog(t, at(4, "two pounds"), tm["washing"] + 0.8) * 1.0001))
    if t > L5_START: n = 10
    for i in range(10):
        bx = 135 + i * 84
        p.rr([bx - 32, top + 92, bx + 32, top + 156], 10, fill=(50, 62, 86))
        if i < n:
            tick(p, bx, top + 124, 26, 1.0)
    rows = [("HOOVER THE GLITTER", tm["glitter"]), ("FILL CRUMBS' 14 HOLES", tm["holes"]), ("THE WASHING", tm["washing"])]
    for i, (lab, tt) in enumerate(rows):
        y = top + 200 + i * 42
        if t < tt - 0.1: continue
        p.text((150, y), lab, f2("dm", 32), WHITE, anchor="lm")
        if i < 2 or t > L5_START:
            tick(p, 680, y, 17, prog(t, tt, tt + 0.3) if i < 2 else prog(t, L5_START, L5_START + 0.3))
        else:
            p.text((680, y), "?", f2("anton", 40), RED)
    p.text((910, top + 245), f"£{2 * n}", f2("anton", 84), GREEN, anchor="rm")

L5_START = 0.0

@V.scene(4, 6)
def chores(p, t, L):
    global L5_START
    tm = T()
    a4, e4 = L(4); a5, e5 = L(5); a6, e6 = L(6)
    L5_START = a5
    yf = 1150
    P.living_room(p, t, FUND / 1000)
    ceiling_beans(p, t, 10, sparkly=1.0)
    tw = tm["washing"]
    if t < tw - 0.15:
        # Alfie hoovers up the glitter, left to right
        u = prog(t, a4 - 0.3, tw - 0.15)
        ax, as_ = lerp(260, 640, eio(u)), 0.86
        P.alfie(p, ax, yf, as_, "grin", t)
        hx, hy = hand(ax, yf, as_, t, ALFIE_DIMS, "r")
        bx, by = hoover(p, hx, hy, 0.9, t)
        floor_glitter(p, t, bx + 90)
        for j in range(6):   # glitter flying into the hoover
            q = (t * 2.2 + j / 6) % 1
            sparkle(p, lerp(bx + 200, bx + 40, q), by - 20 - 30 * math.sin(q * 3 + j), 8 * (1 - q) + 3, fill=GLITTER[j % 5])
        chore_chart(p, t, a4 - 0.2, a4, tm)
        th = tm["holes"]
        pill(p, 820, 760, "14 HOLES: FILLED", prog(t, th, th + 0.3), bg=(146, 104, 72), fg=WHITE, size=34)
        return
    # the washing: everyone holds their breath... and it works
    k_out = prog(t, a5 - 0.1, a5 + 0.3)
    wx = 860 if t < a6 - 0.2 else lerp(860, 1300, eio(prog(t, a6 - 0.2, a6 + 0.2)))
    washer_ok(p, wx, 1010, 1.05, t, spin=t > tw + 0.5)
    if t < a5 + 0.1:
        if t > tw:
            p.text((wx + 40, 870 + 8 * math.sin(t * 9)), "?", f2("anton", 70), RED)
    else:
        pill(p, 880, 830, "SPIN: OK!", prog(t, a5 + 0.1, a5 + 0.4) * (1 - prog(t, a6 - 0.3, a6 - 0.1)), bg=GREEN, size=32)
    # Alfie with the manual
    ax, as_ = 560, 0.86
    P.alfie(p, ax, yf, as_, "grin", t, wave=1)
    mhx, mhy = wave_hand(ax, yf, as_, t, ALFIE_DIMS)
    manual(p, mhx + 30, mhy - 70, 0.9, prog(t, tw - 0.1, tw + 0.25))
    fist(p, (mhx, mhy), ALFIE_DIMS, as_)
    # Dave: amazed
    dx, ds = 230, 0.86
    P.dave(p, dx, yf, ds, "shock" if t < at(5, "He's") else "grin", t, talk=V.talk(t, "dave"))
    pill(p, 560, 560, "AGE: 8", prog(t, at(5, "eight"), at(5, "eight") + 0.3) * (1 - prog(t, a6 - 0.2, a6 + 0.1)), bg=YEL, size=40)
    # Ellie slides in: her room is clean
    if t > a6 - 0.3:
        sl = 1 - eo(prog(t, a6 - 0.3, a6 + 0.1))
        ex, es = 850 + 300 * sl, 0.88
        P.ellie(p, ex, yf, es, "neutral" if t < tm["beige"] else "shock", t, hold="phone", talk=V.talk(t, "ellie"))
        tb = tm["beige"]
        tc = at(6, "I didn't")
        k = eback(prog(t, tc - 0.1, tc + 0.25))
        if k > 0:
            p.rr([780 - 170 * k, 400, 780 + 170 * k, 560], 24, fill=(20, 30, 50), shadow=True)
            if k > 0.9:
                p.rr([640, 420, 740, 540], 10, fill=(222, 204, 170))
                p.text((850, 450), "MY CARPET:", f2("dm", 28), WHITE)
                if t > tb - 0.1:
                    q = eback(prog(t, tb - 0.1, tb + 0.2))
                    p.text((850, 505), "BEIGE?!", f2("anton", max(10, int(50 * q))), YEL)
                else:
                    p.text((850, 505), "...", f2("anton", 50), YEL)
    chore_chart(p, t, a4 - 0.2, a4, tm, k_out=k_out)
    pill(p, 540, 390, "CHORES: 10/10 · £20", prog(t, a5 + 0.2, a5 + 0.5), bg=GREEN, size=40)

@V.scene(7, 8)
def garden_scene(p, t, L):
    tm = T()
    a7, e7 = L(7); a8, e8 = L(8)
    yf = 1150
    garden(p, t, 1.0)
    pill(p, 600, 380, "CRUMBS' HOLES FILLED: 14/14", prog(t, a7 - 0.3, a7), bg=(146, 104, 72), fg=WHITE, size=34)
    # Alfie holds up the lights remote
    ax, as_ = 330, 0.9
    spade(p, ax - 150, yf - 10, 0.9)
    P.alfie(p, ax, yf, as_, "grin" if t < a8 else "happy", t, wave=1, talk=V.talk(t, "alfie"))
    rhx, rhy = wave_hand(ax, yf, as_, t, ALFIE_DIMS)
    tr = tm["remote"]
    up = eio(prog(t, tr - 0.4, tr))
    remote(p, rhx + 10, lerp(1120, rhy - 60, up), 1.1, 0.15 * math.sin(t * 6))
    fist(p, (rhx, rhy), ALFIE_DIMS, as_)
    for j in range(4):
        sparkle(p, rhx + 10 + 70 * math.cos(t * 2 + j * 1.6), rhy - 60 + 70 * math.sin(t * 2 + j * 1.6), 10 + 4 * math.sin(t * 6 + j), fill=YEL)
    pill(p, 300, 470, "THE LIGHTS REMOTE!", prog(t, tr, tr + 0.3), bg=YEL, size=36)
    th = tm["hole14"]
    pill(p, 300, 550, "FOUND IN HOLE 14", prog(t, th, th + 0.3), bg=WHITE, size=30)
    # Crumbs, the kanga-dog, looking guilty
    cx_ = 880
    kanga_crumbs(p, cx_, yf, 0.55, t, hop=0, ears_k=0.55, mood="sad")
    if t > th:
        p.text((cx_ - 60, 860 + 6 * math.sin(t * 8)), "?!", f2("anton", 60), WHITE)
    # Sue tears up the IOU: £20 back in the jar
    if t > a8 - 0.35:
        sl = 1 - eo(prog(t, a8 - 0.35, a8 + 0.05))
        sx, ss = 640 + 400 * sl, 0.86
        P.sue(p, sx, yf, ss, "grin", t, wave=1, talk=V.talk(t, "sue"))
        hx, hy = wave_hand(sx, yf, ss, t, SUE_DIMS)
        tg = tm["goodbye"]
        q = eio(prog(t, tg, tg + 0.5))
        iou_half(p, hx + 30 - 70 * q, hy - 150 + 20 * q, 0.7, -0.5 * q, -1)
        iou_half(p, hx + 30 + 70 * q, hy - 150 + 40 * q, 0.7, 0.6 * q, 1)
        fist(p, (hx, hy), SUE_DIMS, ss)
        P.money_pop(p, t, a8 + 0.1, "+£20", x=sx - 40, y=620, colour=GREEN)
        pill(p, 760, 470, "IOU: PAID", prog(t, tg, tg + 0.3), bg=GREEN, size=40)

@V.scene(9)
def stats(p, t, L):
    a9, e9 = L(9)
    string_lights(p, t, y=318)
    tf = at(9, "Fund") - 0.3
    P.stats_panel(p, t, tf, [("MONEY", 51.6, GREEN, "£516.00"), ("HAPPINESS", 85, YEL, "85/100"), ("HOUSE", 65, ORANGE, "65/100")])
    th = at(9, "Happiness") + 0.6
    pill(p, 540, 1000, "CHORES +£20 · IOU PAID", prog(t, th, th + 0.3), bg=YEL, size=32)
    ts = at(9, "House")
    pill(p, 540, 1095, "HOUSE +15: NO GLITTER, NO HOLES", prog(t, ts, ts + 0.3), bg=WHITE, size=30)

@V.scene(10, 16)
def vote(p, t, L):
    tm = T()
    a10, e10 = L(10); a11, e11 = L(11); a12, e12 = L(12); a13, e13 = L(13); a14, e14 = L(14); a15, e15 = L(15); a16, _ = L(16)
    yf = 1150
    if t < a11 - 0.2:
        # the zoo's letter, and their broken washing machine
        string_lights(p, t, y=330)
        zoo_letter(p, 540, 640, 2.2, prog(t, a10 - 0.3, a10 + 0.1), t)
        tb = at(10, "And their")
        k = eback(prog(t, tb, tb + 0.35))
        if k > 0:
            washer_broken(p, 210, 1040, 1.25 * k, t)
            pill(p, 650, 1040, "THEIR WASHING MACHINE: BROKEN", prog(t, tb + 0.1, tb + 0.4), bg=RED, fg=WHITE, size=28)
        return
    if t < a12 - 0.2:
        tA, tB, tC = at(11, "A:"), at(11, "B:"), at(11, "Or C")
        P.vote_card(p, t, tA - 0.6, "MEET KEVIN?", OPTIONS, gap=(tC - tA) / 2, top=306)
        for i, tt in enumerate([tA, tB, tC]):
            q = eback(prog(t, tt, tt + 0.4))
            if q <= 0: continue
            y = 306 + 190 + i * 210 + 90
            if i == 0:
                kevin(p, 905, y + 10, 0.42 * q, t)
            elif i == 1:
                P.jar(p, 905, y + 62, 0.75 * q, FUND / 1000, label=q > 0.9)
            else:
                washer_broken(p, 905, y + 4, 0.55 * q, t)
        tm_ = at(11, "miss")
        pill(p, 540, 1124, "TOO SLOW = NO FEEDING", prog(t, tm_, tm_ + 0.3), bg=RED, fg=WHITE, size=26)
        return
    P.living_room(p, t, FUND / 1000)
    ceiling_beans(p, t, 10, sparkly=1.0)
    if t < a14 - 0.2:
        # Alfie (team A) and Sue (team B)
        ax, as_ = 260, 0.92
        hop = hop_y(t, 26, 7.0) if t < a13 else 0
        P.alfie(p, ax, yf - hop, as_, "grin" if t < a13 else "worried", t, talk=V.talk(t, "alfie"))
        zoo_letter(p, ax, 1040 - hop, 0.72, 1.0, t)
        for sx_ in (-1, 1):
            fist(p, (ax + sx_ * 180 * 0.72, 1050 - hop), ALFIE_DIMS, as_)
        sx, ss = 790, 0.9
        P.sue(p, sx, yf, ss, "neutral" if t < a13 else "grin", t, talk=V.talk(t, "sue"))
        P.jar(p, sx + 160, 1080, 0.85, FUND / 1000)
        pill(p, ax, 560, "TEAM A!", prog(t, a12 + 0.1, a12 + 0.4), bg=P.OPT_COLS["A"], size=48)
        pill(p, sx - 60, 470, "TEAM B!", prog(t, a13 + 0.1, a13 + 0.4), bg=P.OPT_COLS["B"], size=48)
        tk = at(13, "kangaroos")
        if t > tk:
            for j in range(3):
                kevin(p, 640 + j * 120, 680 + 10 * math.sin(t * 6 + j), 0.32, t + j)
        return
    if t < a16 - 0.2:
        # Dave (team C, with his spanner) and Ellie
        dx, ds = 330, 0.95
        worried = t > a15
        P.dave(p, dx, yf, ds, "worried" if worried else "grin", t, wave=0, hold="wrench", talk=V.talk(t, "dave"))
        if worried:
            sweat(p, dx + 90, 640, 1.0, t)
        ex, es = 790, 0.92
        P.ellie(p, ex, yf, es, "neutral", t, hold="phone", talk=V.talk(t, "ellie"))
        pill(p, dx - 40, 470, "TEAM C!", prog(t, a14 + 0.1, a14 + 0.4), bg=P.OPT_COLS["C"], size=48)
        if t > a15 - 0.1:
            k = eback(prog(t, a15 - 0.1, a15 + 0.25))
            p.rr([540 - 440 * k, 360, 540 + 440 * k, 560], 30, fill=(20, 30, 50), shadow=True)
            if k > 0.9:
                washer_broken(p, 200, 470, 0.68, t)
                stink(p, 200, 412, 0.7, t)
                p.text((620, 430), "A ZOO WASHING MACHINE", f2("anton", 40), YEL)
                p.text((620, 500), "WHAT'S IN IT?!", f2("anton", 50), (170, 230, 110))
        return
    # everyone: comment A, B or C
    string_lights(p, t, y=430)
    m = {"dave": "happy", "sue": "grin", "ellie": "grin", "alfie": "grin"}
    xs, yf2, sc = (150, 355, 560, 760, 925), 1130, 0.82
    P.sue(p, xs[1], yf2, sc, m["sue"], t, hold="phone")
    P.dave(p, xs[0], yf2, sc, m["dave"], t)
    P.ellie(p, xs[2], yf2, sc * .95, m["ellie"], t, hold="phone")
    P.alfie(p, xs[3], yf2, sc * .95, m["alfie"], t, wave=1)
    hx, hy = wave_hand(xs[3], yf2, sc * .95, t, ALFIE_DIMS)
    zoo_letter(p, hx + 20, hy - 90, 0.5, 1.0, t)
    fist(p, (hx, hy), ALFIE_DIMS, sc * .95)
    kanga_crumbs(p, xs[4], yf2, sc * .5, t, hop=hop_y(t, 40, 6.0), ears_k=1.0)
    pill(p, 540, 490, "COMMENT A, B OR C!", prog(t, a16 + 0.1, a16 + 0.5), bg=WHITE, size=54)
    tcr = at(16, "or Crumbs")
    if t > tcr:
        pill(p, 540, 580, "OR CRUMBS CHOOSES", prog(t, tcr, tcr + 0.3), bg=RED, fg=WHITE, size=36)
    td = at(16, "Day sixteen")
    pill(p, 540, 660, "DAY 16 TOMORROW", prog(t, td, td + 0.4), bg=YEL, size=40)

if __name__ == "__main__":
    V.main()
