import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P

DAY = 14
FUND = 496.00         # C won 1-0-0: the cuddly-toy stunt double, +£50 (466 -> 516); then Alfie's IOU, -£20 (516 -> 496)
VOTES = {"A": 0, "B": 0, "C": 1}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "Alfie's adopted a kangaroo. With twenty pounds from the holiday jar.", "Alfie's *adopted* a *kangaroo*. With *£20* from the *holiday jar*."),
    ("alfie", "His name's Kevin!", "His name's *Kevin!*"),
    ("narrator", "Keep Kevin, cancel him, or Alfie pays it back? You decide at the end. Follow, so you never miss a vote.", "*Keep* Kevin, *cancel* him, or Alfie *pays it back*? You decide at the end. *Follow*, so you never miss a *vote*."),
    ("narrator", "But first: this morning, you voted C, the cuddly-toy stunt double.", "But first: this *morning*, you voted *C*, the *cuddly-toy* stunt double."),
    ("narrator", "One hour, fifty sausages, and the toy didn't eat a single one. The real Crumbs watched through the window.", "*One hour*, *50 sausages*, and the toy didn't eat a *single one*. The *real Crumbs* watched through the *window*."),
    ("dave", "Fifty pounds, and it didn't even blink!", "*£50*, and it didn't even *blink!*"),
    ("ellie", "Great. Now a toy's more famous than me.", "Great. Now a *toy's* more *famous* than me."),
    ("narrator", "Fifty pounds went in the jar. Then Sue counted it.", "*£50* went in the *jar*. Then Sue *counted* it."),
    ("sue", "Four hundred and ninety-six? There's an IOU in here!", "*£496?* There's an *IOU* in here!"),
    ("alfie", "Kevin was lonely! He needed a family!", "Kevin was *lonely!* He needed a *family!*"),
    ("narrator", "Fund: four hundred and ninety-six pounds. Happiness: eighty out of a hundred. House: fifty.", "Fund: *£496*. Happiness: *80/100*. House: *50/100*."),
    ("narrator", "A: keep Kevin. Alfie's over the moon. B: cancel him, and get the twenty pounds back. Or C: Alfie earns it back doing chores. But his last tidy-up killed the washing machine.", "*A*: *keep Kevin*. Alfie's *over the moon*. *B*: *cancel* him, and get the *£20 back*. Or *C*: Alfie earns it back doing *chores*. But his last tidy-up *killed* the *washing machine*."),
    ("alfie", "Pick A! Kevin needs me!", "Pick *A!* *Kevin* needs me!"),
    ("sue", "Pick B. It's the holiday jar, Alfie!", "Pick *B*. It's the *holiday jar*, Alfie!"),
    ("dave", "Pick C. What's the worst that could happen?", "Pick *C*. What's the *worst* that could happen?"),
    ("ellie", "Dad. Twelve tea towels.", "Dad. *Twelve tea towels.*"),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day fifteen, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 15*, tomorrow."),
]

V = Video(
    "pennys-ep14", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
)


OPTIONS = [("A", "Keep Kevin", "ALFIE HAPPY, £20 STAYS GONE"),
           ("B", "Cancel him", "+£20 BACK, ALFIE HEARTBROKEN"),
           ("C", "Alfie does chores", "+£20 IF HE FINISHES. RISKY!")]
MINI = [("A", "KEEP KEVIN", "ALFIE HAPPY"),
        ("B", "CANCEL HIM", "+£20 BACK"),
        ("C", "ALFIE PAYS IT BACK", "CHORES!")]

OUT = P.OUT
PURPLE = (128, 92, 200)
BEAN = (222, 92, 44)
ROO = (176, 112, 64)          # kangaroo costume brown
ROO_IN = (236, 176, 150)
KEV = (204, 122, 70)          # Kevin, a real (red) kangaroo
KEV_BELLY = (242, 204, 160)
BULBS = [(255, 90, 95), (255, 210, 63), (61, 220, 151), (90, 170, 255), (255, 140, 200)]
SAUS = (190, 92, 62)
GLITTER = [(255, 120, 200), (255, 214, 80), (120, 230, 255), (250, 250, 255), (190, 140, 255)]
CREAM = (252, 244, 222)
GOLD = (214, 170, 60)
PEN_BLUE = (40, 60, 160)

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

def chest_y(yf, s, dims):
    """Middle of the torso."""
    return yf - dims[2] * s - dims[1] * s * .5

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
            sparkle(p, x - 16, y + 8, (6 + 8 * (1 - tw)) * sparkly, fill=GLITTER[(i + 2) % 5])

FALL = [(random.Random(k * 3).uniform(70, 1010), random.Random(k * 3 + 1).uniform(0, 1), random.Random(k * 3 + 2).uniform(0.5, 1.2)) for k in range(46)]

def glitter_fall(p, t, t0, k=1.0):
    """Leftover glitter from Day 13, drifting down."""
    if t < t0: return
    a = clamp((t - t0) / 0.5) * k
    n = int(len(FALL) * a)
    for i, (x, ph, sp) in enumerate(FALL[:n]):
        y = 300 + ((ph + t * 0.09 * sp) % 1) * 850
        xx = x + 18 * math.sin(t * 1.6 + i)
        tw = 0.55 + 0.45 * math.sin(t * 9 + i * 1.3)
        sparkle(p, xx, y, (5 + 6 * sp) * tw + 2, fill=GLITTER[i % 5])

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

def stool(p, cx, ytop):
    for dx in (-60, 60):
        p.rr([cx + dx - 9, ytop, cx + dx + 9, 1150], 6, fill=OUT)
        p.rect([cx + dx - 5, ytop, cx + dx + 5, 1146], fill=(150, 110, 80))
    p.rr([cx - 95, ytop - 22, cx + 95, ytop + 6], 10, fill=OUT)
    p.rr([cx - 90, ytop - 18, cx + 90, ytop + 2], 8, fill=(176, 128, 92))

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

def certificate(p, cx, cy, sc, k, t):
    """Alfie's adoption certificate, with Kevin's photo."""
    k = eback(clamp(k))
    if k <= 0: return
    w, h = 340 * sc * k, 240 * sc * k
    p.rr([cx - w / 2 - 5, cy - h / 2 - 5, cx + w / 2 + 5, cy + h / 2 + 5], 16 * sc, fill=OUT, shadow=True)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 14 * sc, fill=CREAM)
    if k < 0.9: return
    x0, y0 = cx - w / 2, cy - h / 2
    p.rr([x0 + 9 * sc, y0 + 9 * sc, x0 + w - 9 * sc, y0 + h - 9 * sc], 10 * sc, outline=GOLD, width=max(2, int(4 * sc)))
    p.text((cx, y0 + 34 * sc), "ADOPTION CERTIFICATE", f2("anton", max(8, int(27 * sc))), (170, 90, 40))
    ph = [x0 + 22 * sc, y0 + 58 * sc, x0 + 150 * sc, y0 + h - 22 * sc]
    p.rect([ph[0] - 3, ph[1] - 3, ph[2] + 3, ph[3] + 3], fill=OUT)
    p.rect(ph, fill=(150, 210, 245))
    p.rect([ph[0], ph[3] - 40 * sc, ph[2], ph[3]], fill=(226, 150, 90))      # red outback ground
    p.circle(ph[2] - 22 * sc, ph[1] + 22 * sc, 12 * sc, fill=YEL)
    kevin(p, ph[0] + 64 * sc, ph[3] - 64 * sc, 0.5 * sc, t)
    tx = cx + 72 * sc
    p.text((tx, y0 + 92 * sc), "KEVIN", f2("anton", max(8, int(52 * sc))), INK)
    p.text((tx, y0 + 134 * sc), "THE KANGAROO", f2("dm", max(8, int(17 * sc))), (90, 80, 90))
    p.text((tx, y0 + 166 * sc), "ADOPTED BY:", f2("dm", max(8, int(16 * sc))), (130, 120, 130))
    p.text((tx, y0 + 194 * sc), "ALFIE PENNY", f2("anton", max(8, int(26 * sc))), PEN_BLUE)

def iou_note(p, cx, cy, sc, k):
    """Alfie's IOU, found in the holiday jar."""
    k = eback(clamp(k))
    if k <= 0: return
    w, h = 230 * sc * k, 150 * sc * k
    p.rr([cx - w / 2 - 4, cy - h / 2 - 4, cx + w / 2 + 4, cy + h / 2 + 4], 8 * sc, fill=OUT, shadow=True)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 6 * sc, fill=(255, 244, 160))
    if k < 0.9: return
    for j in range(3):
        y = cy - h / 2 + 46 * sc + j * 36 * sc
        p.line([(cx - w / 2 + 12 * sc, y), (cx + w / 2 - 12 * sc, y)], (220, 200, 120), max(2, int(2 * sc)))
    p.line([(cx - w / 2 + 30 * sc, cy - h / 2), (cx - w / 2 + 30 * sc, cy + h / 2)], (240, 140, 140), max(2, int(2 * sc)))
    p.text((cx + 8 * sc, cy - 22 * sc), "IOU £20", f2("anton", max(8, int(58 * sc))), PEN_BLUE)
    p.text((cx + 8 * sc, cy + 42 * sc), "LOVE, ALFIE x", f2("dm", max(8, int(26 * sc))), PEN_BLUE)

def note50(p, cx, cy, s, k=1.0):
    k = eback(clamp(k))
    if k <= 0: return
    w, h = 170 * s * k, 90 * s * k
    p.rr([cx - w / 2 - 4, cy - h / 2 - 4, cx + w / 2 + 4, cy + h / 2 + 4], 10 * s, fill=OUT)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 8 * s, fill=(214, 96, 84))
    if k < 0.9: return
    p.ell([cx - w / 2 + 12 * s, cy - h / 2 + 12 * s, cx + w / 2 - 12 * s, cy + h / 2 - 12 * s], fill=(236, 140, 120))
    p.text((cx, cy + 1), "£50", f2("anton", max(8, int(48 * s))), WHITE)

def mop(p, hx, hy, s, t):
    """A mop held upright like a staff: hand at (hx, hy), head on the floor."""
    bx, by = hx + 30 * s, 1120
    P.oline(p, (hx - 6 * s, hy - 70 * s), (bx, by - 40 * s), (176, 128, 92), 12 * s, ow=4)
    p.rr([bx - 40 * s - 4, by - 52 * s - 4, bx + 40 * s + 4, by - 30 * s + 4], 6 * s, fill=OUT)
    p.rr([bx - 40 * s, by - 52 * s, bx + 40 * s, by - 30 * s], 5 * s, fill=(90, 170, 255))
    for j in range(9):
        x = bx - 44 * s + j * 11 * s
        wob = 4 * s * math.sin(t * 5 + j)
        p.line([(x, by - 32 * s), (x - 6 * s + wob, by + 26 * s)], OUT, 9 * s)
        p.line([(x, by - 32 * s), (x - 6 * s + wob, by + 26 * s)], (236, 236, 220), 5 * s)

def bucket(p, cx, yb, s, t):
    w = 90 * s
    p.poly([(cx - w - 5, yb - 120 * s - 5), (cx + w + 5, yb - 120 * s - 5), (cx + w * .75 + 5, yb + 4), (cx - w * .75 - 5, yb + 4)], OUT)
    p.poly([(cx - w, yb - 120 * s), (cx + w, yb - 120 * s), (cx + w * .75, yb), (cx - w * .75, yb)], (240, 120, 70))
    for j in range(5):
        r = (14 + 6 * math.sin(t * 4 + j)) * s
        p.circle(cx - w * .7 + j * w * .35, yb - 124 * s - 4 * math.sin(t * 3 + j), r, fill=(236, 246, 255))
    p.arc([cx - w, yb - 200 * s, cx + w, yb - 60 * s], 200, 340, OUT, max(3, int(5 * s)))

def washer(p, cx, cy, s, t):
    """The Pennys' washing machine, dead (Day 10)."""
    P.orr(p, [cx - 70 * s, cy - 84 * s, cx + 70 * s, cy + 84 * s], 12 * s, (236, 236, 240), ow=4)
    p.rect([cx - 70 * s, cy - 84 * s, cx + 70 * s, cy - 52 * s], fill=(200, 204, 212))
    p.rr([cx + 8 * s, cy - 78 * s, cx + 62 * s, cy - 58 * s], 4 * s, fill=INK)
    if (t % 0.8) < 0.5:
        p.text((cx + 35 * s, cy - 68 * s), "ERR", f2("dm", max(8, int(16 * s))), RED)
    P.ocircle(p, cx, cy + 14 * s, 46 * s, (90, 96, 112), ow=4, shaded=False)
    p.circle(cx, cy + 14 * s, 34 * s, fill=(150, 200, 230))
    for j in range(3):   # tea towels stuck in the drum
        p.rect([cx - 26 * s + j * 18 * s, cy + 2 * s, cx - 14 * s + j * 18 * s, cy + 30 * s], fill=[(214, 64, 70), (255, 210, 63), (90, 170, 255)][j])
    for j in range(3):   # smoke
        q = (t * 0.8 + j / 3) % 1
        p.circle(cx - 30 * s + j * 30 * s, cy - 96 * s - 60 * s * q, (14 + 10 * q) * s, fill=(170, 172, 180))

def confetti(p, t, t0, n=40, y0=330, y1=1150):
    if t < t0: return
    rng = random.Random(9)
    for i in range(n):
        x = rng.uniform(70, 1010)
        sp = rng.uniform(260, 420)
        y = y0 - rng.uniform(0, 300) + (t - t0) * sp
        if y < y0 or y > y1: continue
        x += math.sin(t * 3 + i) * 18
        a = t * 4 + i
        w, h = 14 * abs(math.cos(a)) + 4, 9
        p.rect([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=BULBS[i % 5])

# ---------------- the butcher's shop (the advert) ----------------
TILE, GROUT = (234, 240, 236), (212, 220, 216)
PILE = [10, 9, 8, 7, 6, 5, 3, 2]    # 50 sausages
WIN = (90, 400, 450, 640)

def butcher_shop(p, t):
    p.rect([0, 300, 1080, 1010], fill=TILE)
    with p.flat():
        for x in range(0, 1081, 72):
            p.rect([x - 2, 300, x + 1, 1010], fill=GROUT)
        for y in range(300, 1011, 72):
            p.rect([0, y - 2, 1080, y + 1], fill=GROUT)
    for k in range(12):
        p.rect([k * 90, 300, k * 90 + 90, 344], fill=(214, 64, 70) if k % 2 == 0 else WHITE)
    p.rect([0, 344, 1080, 352], fill=OUT)
    # strings of sausages hanging on the back wall
    p.rr([630, 380, 1000, 394], 6, fill=OUT)
    for j in range(3):
        x0 = 690 + j * 110
        sw = 0.08 * math.sin(t * 2 + j)
        for k in range(3):
            sausage(p, x0 + math.sin(sw) * k * 50, 430 + k * 56, 0.62, math.pi / 2 + sw)
    # chequered floor
    p.rect([0, 1010, 1080, 1170], fill=(226, 228, 232))
    with p.flat():
        for i in range(19):
            for j in range(3):
                if (i + j) % 2 == 0:
                    p.rect([i * 60, 1010 + j * 54, i * 60 + 60, 1010 + j * 54 + 54], fill=(70, 74, 86))

def window_face(p, cx, cy, s, t, sad=False):
    """Crumbs (kanga-dog ears) with his nose squashed on the shop window."""
    body_c, ear_c = (176, 120, 70), (120, 80, 45)
    for sx in (-1, 1):
        wig = math.sin(t * 7 + sx) * 5 * s
        ex = cx + sx * 34 * s
        top = cy - 170 * s + wig
        p.ell([ex - 24 * s - 4, top - 4, ex + 24 * s + 4, cy - 40 * s + 4], fill=OUT)
        p.ell([ex - 24 * s, top, ex + 24 * s, cy - 40 * s], fill=ROO)
        p.ell([ex - 11 * s, top + 18 * s, ex + 11 * s, cy - 58 * s], fill=ROO_IN)
    flap = math.sin(t * 5) * 5 * s
    for sx in (-1, 1):
        p.ell([cx + sx * 70 * s - 30 * s, cy - 36 * s + flap, cx + sx * 70 * s + 30 * s, cy + 70 * s + flap], fill=OUT)
        p.ell([cx + sx * 70 * s - 26 * s, cy - 32 * s + flap, cx + sx * 70 * s + 26 * s, cy + 66 * s + flap], fill=ear_c)
    P.ocircle(p, cx, cy, 66 * s, body_c, ow=4)
    p.ell([cx - 52 * s, cy + 4 * s, cx + 52 * s, cy + 58 * s], fill=(226, 194, 154))     # muzzle squashed flat
    p.ell([cx - 22 * s, cy + 6 * s, cx + 22 * s, cy + 32 * s], fill=INK)                 # nose on the glass
    p.circle(cx - 8 * s, cy + 12 * s, 5 * s, fill=WHITE)
    for sx in (-1, 1):
        ex, ey = cx + sx * 28 * s, cy - 22 * s
        p.circle(ex, ey, 13 * s, fill=INK)
        p.circle(ex + 4 * s, ey - 4 * s, 5 * s, fill=WHITE)
        if sad:
            p.line([(ex - sx * 16 * s, ey - 26 * s), (ex + sx * 14 * s, ey - 18 * s)], OUT, max(3, 4 * s))
    p.rr([cx - 12 * s, cy + 40 * s, cx + 12 * s, cy + 74 * s], 10 * s, fill=(240, 120, 140))  # tongue
    q = (t * 0.9) % 1
    p.line([(cx + 6 * s, cy + 70 * s), (cx + 6 * s, cy + 70 * s + 20 * s * q)], (190, 230, 255), max(3, 6 * s))
    with p.flat():   # his breath fogging the glass
        r = (60 + 8 * math.sin(t * 3)) * s
        p.ell([cx - r, cy + 4 * s, cx + r, cy + 60 * s], fill=(255, 255, 255, 70))

def shop_window(p, t, face_k=0.0, sad=False):
    x0, y0, x1, y1 = WIN
    p.rr([x0 - 12, y0 - 12, x1 + 12, y1 + 12], 12, fill=OUT)
    p.rr([x0 - 8, y0 - 8, x1 + 8, y1 + 8], 10, fill=(150, 110, 80))
    p.rect([x0, y0, x1, y1], fill=(176, 216, 245))
    for i, c in enumerate([(230, 200, 160), (200, 150, 140), (226, 214, 180)]):     # houses across the street
        hx = x0 + 14 + i * 120
        p.rect([hx, y0 + 70, hx + 100, y0 + 170], fill=c)
        p.poly([(hx - 6, y0 + 72), (hx + 50, y0 + 30), (hx + 106, y0 + 72)], (150, 90, 80))
        p.rect([hx + 38, y0 + 120, hx + 62, y0 + 170], fill=(90, 70, 60))
    p.rect([x0, y0 + 170, x1, y1], fill=(196, 200, 210))
    if face_k > 0:
        k = eback(clamp(face_k))
        window_face(p, (x0 + x1) / 2 + 10, y1 - 98, 0.78 * k, t, sad)
    p.line([(x0 + 26, y0 + 200), (x0 + 120, y0 + 16)], (236, 248, 255), 9)     # glare
    p.line([(x0 + 56, y0 + 214), (x0 + 140, y0 + 50)], (236, 248, 255), 4)
    p.rr([x0 - 20, y1 + 4, x1 + 20, y1 + 22], 6, fill=(150, 110, 80))         # sill

def counter_with_pile(p, t, eaten=0):
    P.orr(p, [62, 960, 540, 1150], 14, (250, 250, 246), ow=5, shade_side="r")
    p.rect([66, 990, 536, 1004], fill=(214, 64, 70))
    p.rr([110, 1026, 490, 1118], 14, fill=(40, 52, 48))
    p.text((300, 1072), f"SAUSAGES EATEN: {eaten}", f2("anton", 42), (240, 240, 230))
    p.ell([66, 936, 534, 986], fill=OUT)
    p.ell([72, 940, 528, 980], fill=(236, 236, 244))
    for r, n in enumerate(PILE):
        y = 946 - r * 22
        x0 = 300 - (n - 1) * 45 / 2
        for i in range(n):
            sausage(p, x0 + i * 45, y, 0.62, 0.06 * math.sin(i * 2.3 + r))
    for j in range(3):
        q = (t * 0.7 + j / 3) % 1
        x = 210 + j * 90
        p.line([(x, 770 - 70 * q), (x + 10 * math.sin(t * 5 + j), 740 - 70 * q)], (210, 214, 222), 6)

def crate(p, cx, ytop, label="STAR"):
    P.orr(p, [cx - 82, ytop, cx + 82, 1150], 8, (196, 150, 100), ow=5, shade_side="r")
    for y in (ytop + 50, ytop + 100):
        p.line([(cx - 80, y), (cx + 80, y)], (160, 118, 76), 5)
    p.rr([cx - 58, ytop + 18, cx + 58, ytop + 62], 10, fill=YEL)
    p.text((cx, ytop + 40), label, f2("anton", 30), INK)
    sparkle(p, cx - 70, ytop + 10, 14, fill=YEL)

def cuddly(p, x, y, s, t):
    """The cuddly-toy dog in little kangaroo ears: Crumbs' stunt double."""
    tan, tan_d = (210, 170, 120), (180, 140, 96)
    for sx in (-1, 1):
        ex = x + sx * 26 * s
        top = y - 150 * s + math.sin(t * 5 + sx) * 3 * s
        p.ell([ex - 16 * s - 4, top - 4, ex + 16 * s + 4, y - 70 * s + 4], fill=OUT)
        p.ell([ex - 16 * s, top, ex + 16 * s, y - 70 * s], fill=ROO)
        p.ell([ex - 7 * s, top + 14 * s, ex + 7 * s, y - 84 * s], fill=ROO_IN)
    p.ell([x - 64 * s - 4, y - 4, x + 64 * s + 4, y + 110 * s + 4], fill=OUT)
    p.ell([x - 64 * s, y, x + 64 * s, y + 110 * s], fill=tan)
    for sx in (-1, 1):
        p.ell([x + sx * 66 * s - 22 * s, y - 64 * s, x + sx * 66 * s + 22 * s, y + 10 * s], fill=OUT)
        p.ell([x + sx * 66 * s - 18 * s, y - 60 * s, x + sx * 66 * s + 18 * s, y + 6 * s], fill=tan_d)
    P.ocircle(p, x, y - 30 * s, 62 * s, tan, ow=4, shaded=False)
    for sx in (-1, 1):
        p.circle(x + sx * 22 * s, y - 42 * s, 10 * s, fill=INK)
        p.circle(x + sx * 22 * s + 3 * s, y - 45 * s, 3 * s, fill=WHITE)
    p.ell([x - 12 * s, y - 24 * s, x + 12 * s, y - 8 * s], fill=INK)
    p.arc([x - 16 * s, y - 16 * s, x + 16 * s, y + 6 * s], 20, 160, OUT, max(2, 4 * s))
    for j in range(5):
        p.line([(x - 2 * s, y + 20 * s + j * 16 * s), (x + 2 * s, y + 28 * s + j * 16 * s)], tan_d, max(2, 3 * s))
    p.rr([x + 40 * s, y + 60 * s, x + 86 * s, y + 84 * s], 6 * s, fill=WHITE)
    p.text((x + 63 * s, y + 72 * s), "TOY", f2("dm", max(8, int(16 * s))), INK)

def film_camera(p, x, y, t):
    for dx in (-50, 0, 50):
        p.line([(x, y + 40), (x + dx, 1150)], OUT, 10)
        p.line([(x, y + 40), (x + dx, 1150)], (120, 124, 140), 5)
    p.rr([x - 62, y - 40, x + 52, y + 44], 14, fill=OUT)
    p.rr([x - 57, y - 35, x + 47, y + 39], 10, fill=(60, 64, 78))
    for cx in (-30, 18):
        P.ocircle(p, x + cx, y - 66, 26, (60, 64, 78), ow=4, shaded=False)
        p.circle(x + cx, y - 66, 8, fill=(140, 144, 160))
        a = t * 4 + cx
        p.line([(x + cx, y - 66), (x + cx + 18 * math.cos(a), y - 66 + 18 * math.sin(a))], (140, 144, 160), 4)
    p.rr([x - 100, y - 18, x - 56, y + 22], 6, fill=OUT)
    p.rr([x - 96, y - 14, x - 60, y + 18], 4, fill=(90, 96, 112))
    if (t % 1.0) < 0.6:
        p.circle(x + 30, y - 18, 9, fill=RED)

def clapper(p, cx, cy, s, t, t_snap, k):
    """Clapperboard: TAKE 1. The arm snaps shut at t_snap."""
    k = eback(clamp(k))
    if k <= 0: return
    s *= k
    p.rr([cx - 120 * s - 5, cy - 30 * s - 5, cx + 120 * s + 5, cy + 100 * s + 5], 10 * s, fill=OUT)
    p.rr([cx - 120 * s, cy - 30 * s, cx + 120 * s, cy + 100 * s], 8 * s, fill=(40, 40, 48))
    if k > 0.9:
        p.text((cx, cy + 22 * s), "TAKE 1", f2("anton", max(8, int(44 * s))), WHITE)
        p.text((cx, cy + 72 * s), "STUNT DOUBLE", f2("dm", max(8, int(22 * s))), (200, 200, 210))
    ang = -0.55 * (1 - eo(prog(t, t_snap - 0.18, t_snap)))
    hx, hy = cx - 120 * s, cy - 34 * s
    ca, sa = math.cos(ang), math.sin(ang)
    def R(px, py):
        return (hx + px * ca - py * sa, hy + px * sa + py * ca)
    p.poly([R(-4, -34 * s), R(244 * s, -34 * s), R(244 * s, 4), R(-4, 4)], OUT)
    p.poly([R(0, -30 * s), R(240 * s, -30 * s), R(240 * s, 0), R(0, 0)], WHITE)
    for j in range(5):
        a0 = 10 * s + j * 48 * s
        p.poly([R(a0, -30 * s), R(a0 + 24 * s, -30 * s), R(a0 + 12 * s, 0), R(a0 - 12 * s, 0)], INK)

def mini_vote(p, t, times, tf, top=330):
    """The A/B/C choice, early: header then three compact rows. At tf the header asks for a follow."""
    k = eback(prog(t, times[0], times[0] + 0.35))
    if k <= 0: return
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
        y = top + 94 + i * 94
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
    pill(p, 830, 192, "KANGAROOS ADOPTED: 1", prog(t, 2.6, 3.0), bg=KEV, fg=WHITE, size=24)

# ---------------- timings ----------------
def T():
    return dict(
        roo=at(0, "kangaroo"),
        twenty=at(0, "twenty"),
        kevin=at(1, "Kevin"),
        follow=at(2, "Follow") - 0.45,
        real=at(4, "The real"),
        jar50=V.L(7)[0],
        counted=at(7, "counted"),
        iou=at(8, "IOU"),
        family=at(9, "family"),
    )

@V.sounds
def sounds(L):
    tm = T()
    out = [(0.02, "thud"), (0.36, "pop"), (0.8, "pop"), (tm["roo"], "boing"), (2.2, "whoosh")]
    out += [(tm["twenty"], "cash"), (2.65, "pop"), (tm["kevin"], "ding")]
    out += [(L(2)[0] - 0.1, "pop"), (at(2, "cancel"), "pop"), (at(2, "or Alfie"), "pop"), (tm["follow"], "ding")]
    out += [(L(3)[0] + 0.2, "pop"), (L(3)[0] + 0.4, "pop"), (L(3)[0] + 0.6, "pop"), (at(3, "C,"), "ding")]
    out += [(L(4)[0] - 0.05, "thud"), (at(4, "fifty"), "pop"), (at(4, "single one"), "ding"), (tm["real"], "boing")]
    out += [(L(5)[0], "cash"), (at(5, "blink"), "ding")]
    out += [(L(6)[0] + 0.1, "pop"), (at(6, "famous"), "boing")]
    out += [(tm["jar50"] + 0.4, "cash"), (tm["counted"], "pop")]
    out += [(at(8, "ninety"), "ding"), (tm["iou"] - 0.3, "whoosh"), (tm["iou"], "boing")]
    out += [(L(9)[0], "pop"), (tm["family"], "ding")]
    out += [(at(10, "Fund"), "ding"), (at(10, "Happiness") + 0.6, "thud"), (at(10, "House"), "pop")]
    out += [(at(11, "A:"), "pop"), (at(11, "B:") - 0.1, "pop"), (at(11, "Or C") - 0.1, "pop"), (at(11, "killed"), "thud")]
    out += [(L(12)[0] + 0.05, "ding"), (L(13)[0] + 0.05, "ding"), (at(13, "jar"), "cash")]
    out += [(L(14)[0] + 0.05, "ding"), (L(15)[0] + 0.05, "thud"), (at(15, "tea"), "boing")]
    out += [(L(16)[0] + 0.1, "pop"), (at(16, "or Crumbs"), "boing"), (at(16, "Day fifteen"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0, 2)
def hook(p, t, L):
    tm = T()
    a1, e1 = L(1); a2, e2 = L(2)
    yf = 1150
    P.living_room(p, t, FUND / 1000)
    ceiling_beans(p, t, 10, sparkly=1.0)
    glitter_fall(p, t, 0, 0.3)
    # the holiday jar, £20 lighter
    stool(p, 485, 1070)
    P.jar(p, 485, 1048, 1.25, FUND / 1000)
    tw = tm["twenty"]
    P.money_pop(p, t, tw, "-£20", x=485, y=860, colour=RED)
    # Sue, holding up the IOU she found in it
    sx, ss = 215, 0.84
    raise_note = t < a2 - 0.2
    P.sue(p, sx, yf, ss, "shock" if raise_note else "worried", t, wave=1 if raise_note else 0)
    if raise_note:
        hx, hy = wave_hand(sx, yf, ss, t, SUE_DIMS)
        iou_note(p, hx + 50, hy - 70, 0.78, 1.0)
        fist(p, (hx, hy), SUE_DIMS, ss)
    # Alfie, proudly holding Kevin's adoption certificate
    ax, as_ = 790, 0.88
    hop = 30 * abs(math.sin(math.pi * prog(t, tm["kevin"] - 0.1, tm["kevin"] + 0.5)))
    P.alfie(p, ax, yf - hop, as_, "grin", t, talk=V.talk(t, "alfie"))
    big = eback(prog(t, a1 - 0.15, a1 + 0.25))
    csc = 0.76 + 0.1 * big
    cy = 1040 - hop - 14 * big
    certificate(p, ax - 20, cy, csc, 1.0, t)
    for sx_ in (-1, 1):
        fist(p, (ax - 20 + sx_ * 170 * csc, cy + 10), ALFIE_DIMS, as_)
    if a1 - 0.1 < t < a2:
        for j in range(4):
            q = ((t - a1) * 1.4 + j / 4) % 1
            heart(p, ax - 130 + j * 70, 770 - 130 * q, 16 * (1 - q) + 4)
    # the choice on screen by ~7 s; the follow ask by ~10 s
    if t >= a2 - 0.2:
        mini_vote(p, t, [a2 - 0.2, at(2, "Keep") - 0.05, at(2, "cancel") - 0.05, at(2, "or Alfie") - 0.05], tm["follow"])
    # title card: on screen from the first frame, then it slides away
    out_k = eio(prog(t, 2.2, 2.7))
    if out_k < 1:
        y0, dx2 = 330, -1200 * out_k
        p.rect([0 + dx2, y0, 1080 + dx2, y0 + 340], fill=(11, 18, 32, 235))
        k1 = eback(prog(t, 0.0, 0.35)); k2 = eback(prog(t, 0.25, 0.6)); k3 = eback(prog(t, 0.7, 1.05))
        if k1 > 0: p.text((540 + dx2, y0 + 82), "DAY 14", f2("anton", max(10, int(130 * k1))), YEL)
        if k2 > 0: p.text((540 + dx2, y0 + 198), "ALFIE ADOPTED A KANGAROO", f2("anton", max(10, int(80 * k2))), WHITE)
        if k3 > 0: p.text((540 + dx2, y0 + 290), "WITH £20 FROM THE HOLIDAY JAR", f2("dm", max(8, int(46 * k3))), (255, 190, 120))

@V.scene(3)
def result(p, t, L):
    a3, e3 = L(3)
    p.text((540, 360), "YOUR VOTE", f2("anton", 72), YEL)
    P.result_bars(p, t, a3 - 0.1, VOTES, top=440)
    labels = ["JUST DO IT", "SAUSAGE TRAINING", "CUDDLY-TOY DOUBLE"]
    for i, lab in enumerate(labels):
        k = prog(t, a3 + 0.1 + i * 0.2, a3 + 0.4 + i * 0.2)
        if k > 0:
            p.text((560, 440 + i * 150 + 55), lab, f2("dm", 36), INK if i == 2 else WHITE)
    pill(p, 540, 925, "C WINS: 1 VOTE TO 0", prog(t, a3 + 0.9, a3 + 1.2), bg=P.OPT_COLS["C"], size=40)
    pill(p, 540, 1025, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, a3 + 1.3, a3 + 1.6), bg=WHITE, size=30)
    for j, (sx, sy) in enumerate([(250, 345), (830, 345), (210, 395), (870, 395)]):
        sparkle(p, sx, sy, 14 + 6 * math.sin(t * 5 + j * 1.7), fill=YEL)

@V.scene(4, 6)
def advert(p, t, L):
    tm = T()
    a4, e4 = L(4); a5, e5 = L(5); a6, e6 = L(6)
    yf = 1150
    butcher_shop(p, t)
    tr = tm["real"]
    if t < a5 - 0.15:
        # the shoot: the stunt double sits by fifty sausages for an hour
        shop_window(p, t, prog(t, tr - 0.2, tr + 0.2), sad=False)
        counter_with_pile(p, t, 0)
        crate(p, 690, 990)
        cuddly(p, 690, 878, 0.74, t)
        film_camera(p, 905, 850, t)
        clapper(p, 790, 650, 0.8, t, a4 + 0.25, prog(t, a4 - 0.35, a4 - 0.05) * (1 - prog(t, a4 + 1.0, a4 + 1.3)))
        if t > a4 + 1.3:
            m = int(60 * eio(prog(t, a4 + 1.4, at(4, "single one"))))
            pill(p, 800, 640, f"REC {m // 60}:{m % 60:02d}:00", prog(t, a4 + 1.3, a4 + 1.6), bg=RED, fg=WHITE, size=36)
        ts = at(4, "single one")
        if t > ts:
            tick(p, 478, 826, 40, prog(t, ts, ts + 0.3))
        pill(p, 270, 690, "THE REAL CRUMBS", prog(t, tr, tr + 0.3), bg=YEL, size=32)
        return
    # after the shoot: Dave gets paid, Ellie is outranked by a toy
    shop_window(p, t, 1.0, sad=True)
    crate(p, 210, 990)
    cuddly(p, 210, 878, 0.74, t)
    dx, ds = 530, 0.88
    P.dave(p, dx, yf, ds, "grin", t, wave=1, talk=V.talk(t, "dave"))
    hx, hy = wave_hand(dx, yf, ds, t, DAVE_DIMS)
    note50(p, hx + 40, hy - 50, 0.9, prog(t, a5 - 0.15, a5 + 0.15))
    fist(p, (hx, hy), DAVE_DIMS, ds)
    P.money_pop(p, t, a5, "+£50", x=hx + 40, y=hy - 120, colour=GREEN)
    ex, es = 840, 0.88
    P.ellie(p, ex, yf, es, "neutral" if t < at(6, "Now") else "worried", t, hold="phone", talk=V.talk(t, "ellie"))
    tb = at(5, "blink")
    pill(p, 210, 760, "BLINKS: 0", prog(t, tb, tb + 0.3), bg=WHITE, size=32)
    tf = at(6, "toy's")
    k = eback(prog(t, tf - 0.2, tf + 0.2))
    if k > 0:
        cx, cy, w, h = 560, 470, 760 * k, 250 * k
        p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 30, fill=(20, 30, 50), outline=YEL, width=5, shadow=True)
        if k > 0.9:
            p.text((cx, cy - 86), "FAME LEAGUE", f2("anton", 46), YEL)
            rows = [("1.  CRUMBS", "12,000 VIEWS"), ("2.  THE TOY", "1 ADVERT"), ("3.  ELLIE", "0")]
            for i, (a, b) in enumerate(rows):
                q = prog(t, tf + 0.1 + i * 0.25, tf + 0.35 + i * 0.25)
                if q <= 0: continue
                y = cy - 30 + i * 52
                col = (255, 160, 160) if i == 2 else WHITE
                p.text((cx - 330, y), a, f2("dm", 36), col, anchor="lm")
                p.text((cx + 330, y), b, f2("anton", 36), col, anchor="rm")

@V.scene(7, 9)
def jar_count(p, t, L):
    tm = T()
    a7, e7 = L(7); a8, e8 = L(8); a9, e9 = L(9)
    yf = 1150
    P.living_room(p, t, FUND / 1000)
    ceiling_beans(p, t, 10, sparkly=1.0)
    glitter_fall(p, t, 0, 0.25)
    stool(p, 540, 1070)
    P.jar(p, 540, 1048, 1.5, FUND / 1000)
    # £50 flies into the jar
    q = prog(t, a7 + 0.05, a7 + 0.6)
    if 0 < q < 1:
        note50(p, lerp(900, 540, eio(q)), lerp(420, 820, eio(q)) - 120 * math.sin(math.pi * q), 0.8 * (1 - 0.5 * q))
    P.money_pop(p, t, a7 + 0.55, "+£50", x=540, y=760, colour=GREEN)
    ti = tm["iou"]
    sue_mood = "neutral" if t < at(8, "ninety") else ("shock" if t < a9 else "worried")
    sx, ss = 230, 0.92
    holding = t > ti + 0.6
    P.sue(p, sx, yf, ss, sue_mood, t, wave=1 if holding else 0, talk=V.talk(t, "sue"))
    # Sue counts it
    tc = tm["counted"]
    if t > tc - 0.1 and t < ti + 0.5:
        n = int(496 * eio(prog(t, tc, at(8, "six") + 0.1)))
        k = eback(prog(t, tc - 0.1, tc + 0.2))
        p.rr([540 - 230 * k, 380, 540 + 230 * k, 520], 30, fill=(20, 30, 50), shadow=True)
        if k > 0.9:
            p.text((540, 452), f"£{n}", f2("anton", 110), YEL)
        tq = at(8, "?") if "?" in V.lines[8][1] else a8 + 1.5
        pill(p, 540, 580, "SHOULD BE £516", prog(t, tq - 0.2, tq + 0.1), bg=RED, fg=WHITE, size=40)
    # the IOU comes out of the jar
    if t > ti - 0.35:
        u = eio(prog(t, ti - 0.35, ti + 0.4))
        if not holding:
            iou_note(p, 540, lerp(900, 640, u), 0.5 + 0.8 * u, 1.0)
        else:
            hx, hy = wave_hand(sx, yf, ss, t, SUE_DIMS)
            v = eio(prog(t, ti + 0.6, ti + 1.0))
            iou_note(p, lerp(540, hx + 60, v), lerp(640, hy - 80, v), lerp(1.3, 0.8, v), 1.0)
            fist(p, (hx, hy), SUE_DIMS, ss)
    # Alfie, and Kevin
    if t > a9 - 0.4:
        sl = 1 - eo(prog(t, a9 - 0.4, a9))
        ax, as_ = 820 + 300 * sl, 0.9
        P.alfie(p, ax, yf, as_, "grin" if t < tm["family"] else "happy", t, talk=V.talk(t, "alfie"))
        certificate(p, ax - 10, 1040, 0.8, 1.0, t)
        for sx_ in (-1, 1):
            fist(p, (ax - 10 + sx_ * 170 * 0.8, 1050), ALFIE_DIMS, as_)
        if t > tm["family"] - 0.2:
            for j in range(5):
                q2 = ((t - tm["family"]) * 1.1 + j / 5) % 1
                heart(p, ax - 140 + j * 60, 900 - 160 * q2, 18 * (1 - q2) + 5)
        pill(p, 820, 420, "KEVIN THE KANGAROO", prog(t, a9 - 0.1, a9 + 0.2), bg=KEV, fg=WHITE, size=34)
        pill(p, 820, 500, "COST: £20 (FROM THE JAR)", prog(t, a9 + 0.4, a9 + 0.7), bg=WHITE, size=28)

@V.scene(10)
def stats(p, t, L):
    a10, e10 = L(10)
    string_lights(p, t, y=318)
    glitter_fall(p, t, 0, 0.35)
    tf = at(10, "Fund") - 0.3
    P.stats_panel(p, t, tf, [("MONEY", 49.6, GREEN, "£496.00"), ("HAPPINESS", 80, YEL, "80/100"), ("HOUSE", 50, ORANGE, "50/100")])
    th = at(10, "Happiness") + 0.6
    pill(p, 540, 1000, "HAPPINESS -5 (THE JAR ROW)", prog(t, th, th + 0.3), bg=YEL, size=32)
    ts = at(10, "House")
    pill(p, 540, 1095, "ADVERT +£50  ·  ALFIE'S IOU -£20", prog(t, ts, ts + 0.3), bg=WHITE, size=30)

@V.scene(11, 16)
def vote(p, t, L):
    a11, e11 = L(11); a12, e12 = L(12); a13, e13 = L(13); a14, e14 = L(14); a15, e15 = L(15); a16, _ = L(16)
    yf = 1150
    if t < a12 - 0.2:
        tA, tB, tC = at(11, "A:"), at(11, "B:"), at(11, "Or C")
        P.vote_card(p, t, tA - 0.6, "WHAT ABOUT KEVIN?", OPTIONS, gap=(tC - tA) / 2)
        for i, tt in enumerate([tA, tB, tC]):
            q = eback(prog(t, tt, tt + 0.4))
            if q <= 0: continue
            y = 330 + 190 + i * 210 + 90
            if i == 0:
                heart(p, 905, y - 6 + 4 * math.sin(t * 6), 34 * q)
            elif i == 1:
                P.ocircle(p, 905, y, 50 * q, YEL, ow=4, shaded=False)
                if q > 0.9: p.text((905, y + 2), "£20", f2("anton", 38), INK)
            else:
                bucket(p, 905, y + 56, 0.55 * q, t)
        return
    P.living_room(p, t, FUND / 1000)
    ceiling_beans(p, t, 10, sparkly=1.0)
    if t < a14 - 0.2:
        # Alfie (team A) and Sue (team B), the jar between them
        stool(p, 540, 1080)
        P.jar(p, 540, 1058, 1.1, FUND / 1000)
        ax, as_ = 260, 0.92
        P.alfie(p, ax, yf, as_, "grin" if t < a13 else "worried", t, talk=V.talk(t, "alfie"))
        certificate(p, ax, 1040, 0.72, 1.0, t)
        for sx_ in (-1, 1):
            fist(p, (ax + sx_ * 170 * 0.72, 1050), ALFIE_DIMS, as_)
        sx, ss = 810, 0.9
        P.sue(p, sx, yf, ss, "neutral" if t < a13 else "grin", t, wave=1 if t > a13 else 0, talk=V.talk(t, "sue"))
        if t > a13:
            hx, hy = wave_hand(sx, yf, ss, t, SUE_DIMS)
            iou_note(p, hx - 10, hy - 70, 0.62, 1.0)
            fist(p, (hx, hy), SUE_DIMS, ss)
        pill(p, ax, 560, "TEAM A!", prog(t, a12 + 0.1, a12 + 0.4), bg=P.OPT_COLS["A"], size=48)
        pill(p, sx - 60, 470, "TEAM B!", prog(t, a13 + 0.1, a13 + 0.4), bg=P.OPT_COLS["B"], size=48)
        return
    if t < a16 - 0.2:
        # Dave (team C, with a mop) and Ellie
        dx, ds = 330, 0.95
        worried = t > a15
        P.dave(p, dx, yf, ds, "worried" if worried else "grin", t, wave=1, talk=V.talk(t, "dave"))
        hx, hy = wave_hand(dx, yf, ds, t, DAVE_DIMS)
        mop(p, hx, hy, 0.95, t)
        fist(p, (hx, hy), DAVE_DIMS, ds)
        if worried:
            sweat(p, dx + 90, 640, 1.0, t)
        ex, es = 790, 0.92
        P.ellie(p, ex, yf, es, "neutral", t, hold="phone", talk=V.talk(t, "ellie"))
        pill(p, dx - 40, 470, "TEAM C!", prog(t, a14 + 0.1, a14 + 0.4), bg=P.OPT_COLS["C"], size=48)
        if t > a15 - 0.1:
            k = eback(prog(t, a15 - 0.1, a15 + 0.25))
            p.rr([540 - 440 * k, 360, 540 + 440 * k, 560], 30, fill=(20, 30, 50), shadow=True)
            if k > 0.9:
                washer(p, 200, 460, 0.68, t)
                p.text((620, 412), "DAY 10: ALFIE'S TIDY-UP", f2("anton", 40), YEL)
                p.text((620, 470), "12 TEA TOWELS", f2("anton", 44), WHITE)
                p.text((620, 522), "WASHING MACHINE: DEAD", f2("dm", 30), (255, 150, 150))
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
    certificate(p, hx + 20, hy - 90, 0.5, 1.0, t)
    fist(p, (hx, hy), ALFIE_DIMS, sc * .95)
    kanga_crumbs(p, xs[4], yf2, sc * .5, t, hop=hop_y(t, 40, 6.0), ears_k=1.0)
    pill(p, 540, 490, "COMMENT A, B OR C!", prog(t, a16 + 0.1, a16 + 0.5), bg=WHITE, size=54)
    tcr = at(16, "or Crumbs")
    if t > tcr:
        pill(p, 540, 580, "OR CRUMBS CHOOSES", prog(t, tcr, tcr + 0.3), bg=RED, fg=WHITE, size=36)
    td = at(16, "Day fifteen")
    pill(p, 540, 660, "DAY 15 TOMORROW", prog(t, td, td + 0.4), bg=YEL, size=40)

if __name__ == "__main__":
    V.main()
