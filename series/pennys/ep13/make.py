import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P

DAY = 13
FUND = 466.00         # C won 1-0-0: homemade presents (free); Ellie finished her no-phone week, the street paid £45 into the jar (421 -> 466)
VOTES = {"A": 0, "B": 0, "C": 1}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "Fifty sausages. One hundred pounds. And Crumbs can't eat a single one.", "*50 sausages*. *£100*. And Crumbs can't eat a *single one*."),
    ("narrator", "You pick the plan at the end: A, B or C. Follow, so you never miss a vote.", "You pick the *plan* at the end: *A*, *B* or *C*. *Follow*, so you never miss a *vote*."),
    ("narrator", "This morning, you voted C: homemade presents.", "This *morning*, you voted *C*: *homemade presents*."),
    ("dave", "Done! One voucher, for beans on toast.", "*Done!* One *voucher*, for *beans on toast*."),
    ("sue", "I've made a calendar. Every month's a spreadsheet.", "I've made a *calendar*. Every month's a *spreadsheet*."),
    ("alfie", "And I'm making a glitter kangaroo!", "And I'm making a *glitter kangaroo!*"),
    ("ellie", "Great. Now the beans on the ceiling are sparkly.", "Great. Now the *beans* on the ceiling are *sparkly*."),
    ("dave", "Crumbs ate my present! To be fair, it was food.", "*Crumbs* ate my *present!* To be fair, it was *food*."),
    ("narrator", "Then, seven o'clock: hour one hundred and sixty-eight. Ellie did it. A whole week with no phone!", "Then, *7 o'clock*: hour *168*. Ellie *did it*. A whole *week* with *no phone!*"),
    ("narrator", "The street paid for her concert ticket, and forty-five pounds into the jar. Fund: four hundred and sixty-six. Happiness: eighty-five out of a hundred. House: down to fifty.", "The street paid for her *concert ticket*, and *£45* into the jar. Fund: *£466*. Happiness: *85/100*. House: down to *50/100*."),
    ("ellie", "Twelve thousand views? One week without my phone, and the dog's more famous than me!", "*12,000 views?* One week without my *phone*, and the *dog's* more *famous* than me!"),
    ("narrator", "It's the sausage heist. And the butcher wants Crumbs in his Christmas advert, tomorrow.", "It's the *sausage heist*. And the *butcher* wants Crumbs in his *Christmas advert*, tomorrow."),
    ("narrator", "A: just do it. A hundred pounds, or nothing if he eats one. B: sausage training tonight. Ten pounds of treats, better odds. Or C: a cuddly-toy stunt double. A safe fifty pounds.", "*A*: just *do it*. *£100*, or *nothing* if he eats one. *B*: sausage *training* tonight. *£10* of treats, *better odds*. Or *C*: a *cuddly-toy* stunt double. A safe *£50*."),
    ("alfie", "Pick B! I'll train him. Crumbs, sit!", "Pick *B!* I'll *train* him. *Crumbs, sit!*"),
    ("dave", "Pick C. A cuddly toy never ate my voucher.", "Pick *C*. A *cuddly toy* never ate my *voucher*."),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day fourteen, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 14*, tomorrow."),
]

V = Video(
    "pennys-ep13", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
)


OPTIONS = [("A", "Just do it", "£100, OR £0 IF HE EATS ONE"),
           ("B", "Sausage training", "-£10 OF TREATS, BETTER ODDS"),
           ("C", "Cuddly-toy double", "A SAFE £50, NO RISK")]
MINI = [("A", "JUST DO IT", "£100 OR £0"),
        ("B", "SAUSAGE TRAINING", "-£10, BETTER ODDS"),
        ("C", "CUDDLY-TOY DOUBLE", "SAFE £50")]

OUT = P.OUT
PURPLE = (128, 92, 200)
BEAN = (222, 92, 44)
ROO = (176, 112, 64)          # kangaroo costume brown
ROO_IN = (236, 176, 150)
BULBS = [(255, 90, 95), (255, 210, 63), (61, 220, 151), (90, 170, 255), (255, 140, 200)]
SAUS = (190, 92, 62)
GLITTER = [(255, 120, 200), (255, 214, 80), (120, 230, 255), (250, 250, 255), (190, 140, 255)]
CARD = (196, 150, 100)        # cardboard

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

# ---------------- props ----------------
def bean(p, x, y, s=1.0, ang=0.0):
    w, h = 11 * s, 7 * s
    ca, sa = math.cos(ang), math.sin(ang)
    pts = [(x + w * math.cos(a) * ca - h * math.sin(a) * sa, y + w * math.cos(a) * sa + h * math.sin(a) * ca) for a in [k * math.tau / 12 for k in range(12)]]
    p.poly([(px + (2 if px > x else -2), py + (2 if py > y else -2)) for px, py in pts], OUT)
    p.poly(pts, BEAN)

CEIL = [(120, 318), (930, 324), (300, 330), (760, 316), (470, 322), (620, 334), (210, 340), (850, 338), (380, 314), (1000, 330)]

def ceiling_beans(p, t, n=10, sparkly=0.0):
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

def crumbs_mouth(x, yf, s, hop=0.0):
    return x - 110 * s, yf - hop - 190 * s + 52 * s

def drool(p, x, y, s, t):
    q = (t * 0.9) % 1
    L = 20 * s + 60 * s * q
    p.line([(x, y), (x, y + L)], (190, 230, 255), max(3, 7 * s))
    p.circle(x, y + L, (7 + 5 * q) * s, fill=(190, 230, 255))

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

def voucher(p, cx, cy, sc, k, t, ang=0.0):
    """Dave's homemade present: 1 x BEANS ON TOAST."""
    k = eback(clamp(k))
    if k <= 0: return
    w, h = 400 * k * sc, 200 * k * sc
    p.rr([cx - w / 2 - 5, cy - h / 2 - 5, cx + w / 2 + 5, cy + h / 2 + 5], 18 * sc, fill=OUT)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 16 * sc, fill=(252, 244, 222))
    if k < 0.9 or sc < 0.3: return
    for j in range(16):   # dashed border
        x = lerp(cx - w / 2 + 20 * sc, cx + w / 2 - 20 * sc, j / 15)
        p.rect([x - 7 * sc, cy - h / 2 + 12 * sc, x + 7 * sc, cy - h / 2 + 18 * sc], fill=(214, 64, 70))
        p.rect([x - 7 * sc, cy + h / 2 - 18 * sc, x + 7 * sc, cy + h / 2 - 12 * sc], fill=(214, 64, 70))
    p.text((cx, cy - 58 * sc), "VOUCHER", f2("anton", int(52 * sc)), (214, 64, 70))
    p.text((cx, cy + 8 * sc), "1 x BEANS ON TOAST", f2("anton", int(44 * sc)), INK)
    p.text((cx, cy + 58 * sc), "LOVE, DAVE x", f2("dm", int(30 * sc)), (90, 80, 90))
    for j, (bx, by) in enumerate([(cx - 160 * sc, cy - 56 * sc), (cx + 160 * sc, cy - 56 * sc)]):
        bean(p, bx, by + 3 * math.sin(t * 4 + j), 2.4 * sc, j + t * 0.5)

def calendar(p, cx, cy, sc, k, t):
    """Sue's homemade present: a calendar where every month is a spreadsheet."""
    k = eback(clamp(k))
    if k <= 0: return
    w, h = 300 * k * sc, 260 * k * sc
    x0, y0 = cx - w / 2, cy - h / 2
    p.rr([x0 - 5, y0 - 5, x0 + w + 5, y0 + h + 5], 14, fill=OUT)
    p.rr([x0, y0, x0 + w, y0 + h], 12, fill=(250, 250, 246))
    if k < 0.9: return
    for j in range(6):    # spiral binding
        p.circle(x0 + 30 * sc + j * (w - 60 * sc) / 5, y0 + 4, 8 * sc, fill=(170, 176, 186))
    p.rect([x0, y0 + 14 * sc, x0 + w, y0 + 62 * sc], fill=(214, 64, 70))
    p.text((cx, y0 + 38 * sc), "JANUARY 2027", f2("anton", int(34 * sc)), WHITE)
    cols = [(214, 236, 255), (214, 246, 224), (255, 244, 200)]
    rows = [("BEANS", "£4"), ("HOLS", "£1,000"), ("SCREWS", "1")]
    p.rect([x0 + 12 * sc, y0 + 74 * sc, x0 + w - 12 * sc, y0 + 104 * sc], fill=(61, 170, 110))
    p.text((x0 + 26 * sc, y0 + 89 * sc), "ITEM", f2("dm", int(20 * sc)), WHITE, anchor="lm")
    p.text((x0 + w - 26 * sc, y0 + 89 * sc), "£", f2("dm", int(20 * sc)), WHITE, anchor="rm")
    for i, (a, b) in enumerate(rows):
        y = y0 + 110 * sc + i * 46 * sc
        q = prog(t, 0.0, 99)   # always on once shown
        p.rect([x0 + 12 * sc, y, x0 + w - 12 * sc, y + 40 * sc], fill=cols[i])
        p.line([(x0 + w * .62, y), (x0 + w * .62, y + 40 * sc)], (180, 186, 196), 2)
        p.text((x0 + 26 * sc, y + 20 * sc), a, f2("dm", int(24 * sc)), INK, anchor="lm")
        p.text((x0 + w - 26 * sc, y + 20 * sc), b, f2("anton", int(26 * sc)), INK, anchor="rm")

def cardboard_roo(p, x, y, s, t):
    """Alfie's cardboard kangaroo (centre of the body at x, y)."""
    def E(cx, cy, rx, ry, col):
        p.ell([cx - rx - 4, cy - ry - 4, cx + rx + 4, cy + ry + 4], fill=OUT)
        p.ell([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
    p.poly([(x + 40 * s, y + 30 * s), (x + 150 * s, y + 90 * s), (x + 140 * s, y + 104 * s), (x + 30 * s, y + 56 * s)], OUT)
    p.poly([(x + 40 * s, y + 34 * s), (x + 146 * s, y + 94 * s), (x + 30 * s, y + 52 * s)], CARD)       # tail
    E(x + 10 * s, y + 70 * s, 70 * s, 22 * s, shade(CARD, .9))                                     # feet
    E(x, y, 60 * s, 78 * s, CARD)                                                                    # body
    for sx in (-14, 14):
        E(x - 30 * s + sx * s, y - 128 * s, 12 * s, 30 * s, CARD)                                   # ears
    E(x - 30 * s, y - 92 * s, 34 * s, 28 * s, CARD)                                                  # head
    p.circle(x - 44 * s, y - 98 * s, 6 * s, fill=INK)
    p.arc([x - 24 * s, y - 12 * s, x + 24 * s, y + 30 * s], 20, 160, shade(CARD, .7), max(2, 4 * s))  # pouch
    for j in range(3):
        sparkle(p, x - 20 * s + j * 22 * s, y - 20 * s + 14 * j * s, (8 + 4 * math.sin(t * 8 + j)) * s, fill=GLITTER[j])

def glitter_tub(p, x, y, s):
    p.rr([x - 30 * s - 4, y - 44 * s - 4, x + 30 * s + 4, y + 30 * s + 4], 10 * s, fill=OUT)
    p.rr([x - 30 * s, y - 44 * s, x + 30 * s, y + 30 * s], 8 * s, fill=(255, 120, 200))
    p.rr([x - 34 * s, y - 54 * s, x + 34 * s, y - 38 * s], 6 * s, fill=(250, 250, 255))
    p.text((x, y - 6 * s), "GLITTER", f2("anton", max(8, int(16 * s))), WHITE)

BURST = [(random.Random(k).uniform(-2.6, -0.5), random.Random(k + 50).uniform(500, 1150), k % 5, random.Random(k + 9).uniform(10, 22)) for k in range(90)]

def glitter_burst(p, t, t0, ox, oy):
    """A cloud of glitter thrown up from (ox, oy) at t0."""
    dt = t - t0
    if dt <= 0 or dt > 1.6: return
    for ang, sp, c, r in BURST:
        x = ox + math.cos(ang) * sp * dt
        y = oy + math.sin(ang) * sp * dt + 700 * dt * dt
        if not (60 < x < 1020 and 300 < y < 1160): continue
        tw = 0.6 + 0.4 * math.sin(t * 20 + r)
        sparkle(p, x, y, r * tw, fill=GLITTER[c])

FALL = [(random.Random(k * 3).uniform(70, 1010), random.Random(k * 3 + 1).uniform(0, 1), random.Random(k * 3 + 2).uniform(0.5, 1.2)) for k in range(46)]

def glitter_fall(p, t, t0, k=1.0):
    """Glitter drifting down over the whole room after the burst."""
    if t < t0: return
    a = clamp((t - t0) / 0.5) * k
    n = int(len(FALL) * a)
    for i, (x, ph, sp) in enumerate(FALL[:n]):
        y = 300 + ((ph + t * 0.09 * sp) % 1) * 850
        xx = x + 18 * math.sin(t * 1.6 + i)
        tw = 0.55 + 0.45 * math.sin(t * 9 + i * 1.3)
        sparkle(p, xx, y, (5 + 6 * sp) * tw + 2, fill=GLITTER[i % 5])

def scraps(p):
    """Craft mess on the rug."""
    for i, (x, y, w, h, c) in enumerate([(240, 1100, 70, 40, (255, 120, 160)), (520, 1128, 60, 34, (90, 170, 255)),
                                         (700, 1096, 64, 38, (255, 210, 63)), (380, 1140, 50, 30, (61, 200, 150))]):
        p.poly([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2 + 6), (x + w / 2 - 6, y + h / 2), (x - w / 2 + 4, y + h / 2 - 4)], c)
    # a glue stick
    p.rr([840, 1112, 930, 1138], 8, fill=OUT)
    p.rr([844, 1116, 900, 1134], 6, fill=(250, 250, 255))
    p.rr([900, 1116, 926, 1134], 6, fill=(90, 170, 255))

def treat_bag(p, x, y, s):
    p.rr([x - 46 * s - 4, y - 60 * s - 4, x + 46 * s + 4, y + 60 * s + 4], 14 * s, fill=OUT)
    p.rr([x - 46 * s, y - 60 * s, x + 46 * s, y + 60 * s], 12 * s, fill=(90, 170, 255))
    p.rr([x - 50 * s, y - 70 * s, x + 50 * s, y - 52 * s], 6 * s, fill=(60, 120, 200))
    p.text((x, y - 18 * s), "DOG", f2("anton", max(8, int(26 * s))), WHITE)
    p.text((x, y + 16 * s), "TREATS", f2("anton", max(8, int(24 * s))), WHITE)
    p.circle(x, y + 44 * s, 10 * s, fill=(176, 112, 64))

def cuddly(p, x, y, s, t):
    """A cuddly-toy dog wearing little kangaroo ears: Crumbs' stunt double."""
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
    for j in range(5):   # stitching
        p.line([(x - 2 * s, y + 20 * s + j * 16 * s), (x + 2 * s, y + 28 * s + j * 16 * s)], tan_d, max(2, 3 * s))
    p.rr([x + 40 * s, y + 60 * s, x + 86 * s, y + 84 * s], 6 * s, fill=WHITE)
    p.text((x + 63 * s, y + 72 * s), "TOY", f2("dm", max(8, int(16 * s))), INK)

def stool(p, cx, ytop):
    for dx in (-60, 60):
        p.rr([cx + dx - 9, ytop, cx + dx + 9, 1150], 6, fill=OUT)
        p.rect([cx + dx - 5, ytop, cx + dx + 5, 1146], fill=(150, 110, 80))
    p.rr([cx - 95, ytop - 22, cx + 95, ytop + 6], 10, fill=OUT)
    p.rr([cx - 90, ytop - 18, cx + 90, ytop + 2], 8, fill=(176, 128, 92))

def padlock(p, cx, cy, s, k, open_k=0.0):
    if k <= 0: return
    s *= eback(clamp(k))
    lift = 26 * s * eback(clamp(open_k))
    box = [cx - 26 * s + 10 * s * clamp(open_k), cy - 56 * s - lift, cx + 26 * s + 10 * s * clamp(open_k), cy - 4 * s - lift]
    p.arc(box, 180, 360, OUT, 12 * s)
    p.arc(box, 180, 360, (175, 182, 192), 7 * s)
    p.rr([cx - 40 * s, cy - 30 * s, cx + 40 * s, cy + 34 * s], 10 * s, fill=OUT)
    p.rr([cx - 35 * s, cy - 25 * s, cx + 35 * s, cy + 29 * s], 8 * s, fill=YEL)
    p.circle(cx, cy, 8 * s, fill=OUT)

def mini_phone(p, cx, cy, s=1.0, ang=0.0):
    w, h = 54 * s, 96 * s
    ca, sa = math.cos(ang), math.sin(ang)
    def quad(hw, hh):
        return [(cx + px * ca - py * sa, cy + px * sa + py * ca) for px, py in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]
    p.poly(quad(w / 2 + 5, h / 2 + 5), OUT)
    p.poly(quad(w / 2, h / 2), (120, 190, 255))
    p.poly(quad(w / 2 - 8 * s, h / 2 - 14 * s), (160, 210, 255))

def ellie_phone_pos(x, yf, s):
    """Centre of the phone in Ellie's hand (matches pennys._body hold='phone')."""
    torso_w = 170 * s
    aw = torso_w * .18
    top = yf - 160 * s - 200 * s
    lx, ly = x - torso_w / 2 - aw * .55, top + 200 * s * .8
    return lx, ly - 22 * s

def ticket(p, cx, cy, s, k):
    if k <= 0: return
    s *= eback(clamp(k))
    w, h = 250 * s, 140 * s
    p.rr([cx - w / 2 - 5, cy - h / 2 - 5, cx + w / 2 + 5, cy + h / 2 + 5], 18 * s, fill=OUT)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 16 * s, fill=PURPLE)
    for sx in (-1, 1):
        p.circle(cx + sx * w / 2, cy, 18 * s, fill=OUT)
    p.line([(cx + w * .22, cy - h / 2 + 12 * s), (cx + w * .22, cy + h / 2 - 12 * s)], tint(PURPLE, .4), 4 * s)
    if s > 0.5:
        p.text((cx - w * .1, cy - 18 * s), "CONCERT", f2("anton", max(8, int(40 * s))), WHITE)
        p.text((cx - w * .1, cy + 30 * s), "ADMIT ONE", f2("dm", max(8, int(22 * s))), tint(PURPLE, .6))
        sparkle(p, cx + w * .36, cy, 16 * s, fill=YEL)

def day_tracker(p, t, t0, y=600):
    """Seven day circles, all ticked: the no-phone week is done."""
    for i in range(7):
        q = eback(prog(t, t0 + i * 0.08, t0 + 0.3 + i * 0.08))
        if q <= 0: continue
        x = 210 + i * 110
        r = 40 * q
        p.circle(x, y, r + 5, fill=OUT)
        p.circle(x, y, r, fill=GREEN)
        if q > 0.8:
            p.line([(x - 16, y), (x - 4, y + 13), (x + 17, y - 13)], INK, 7)

def confetti(p, t, t0, n=46, y0=330, y1=1150):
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

def phone_frame(p, cx, cy, w, h, k, header, head_col=(70, 160, 100)):
    """A phone that pops in; returns True once it is fully open."""
    if k <= 0: return False
    ww, hh = w * k, h * k
    p.rr([cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2], 60 * k, fill=(30, 34, 44), shadow=True)
    p.rr([cx - ww / 2 + 18, cy - hh / 2 + 18, cx + ww / 2 - 18, cy + hh / 2 - 18], 46 * k, fill=(240, 244, 250))
    if k < 0.95: return False
    p.rr([cx - w / 2 + 28, cy - h / 2 + 28, cx + w / 2 - 28, cy - h / 2 + 118], 40, fill=head_col)
    p.text((cx, cy - h / 2 + 74), header, f2("dm", 34), WHITE)
    return True

def chat_bubble(p, x0, y, w, k, lines, col, size=34):
    if k <= 0: return
    q = eback(clamp(k))
    h = 26 + 50 * len(lines)
    p.rr([x0, y, x0 + w * q, y + h], 26, fill=col)
    if q < 0.9: return
    for j, ln in enumerate(lines):
        p.text((x0 + 24, y + 38 + j * 50), ln, f2("dm", size), INK, anchor="lm")

# ---------------- the butcher's shop (tomorrow's test) ----------------
TILE, GROUT = (234, 240, 236), (212, 220, 216)
PILE = [10, 9, 8, 7, 6, 5, 3, 2]    # 50 sausages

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
    p.rr([590, 380, 1000, 394], 6, fill=OUT)
    for j in range(4):
        x0 = 640 + j * 105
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

def counter_with_pile(p, t, eaten=0):
    # the counter
    P.orr(p, [62, 960, 540, 1150], 14, (250, 250, 246), ow=5, shade_side="r")
    p.rect([66, 990, 536, 1004], fill=(214, 64, 70))
    p.rr([110, 1026, 490, 1118], 14, fill=(40, 52, 48))
    p.text((300, 1072), f"SAUSAGES EATEN: {eaten}", f2("anton", 42), (240, 240, 230))
    # the platter and the pile
    p.ell([66, 936, 534, 986], fill=OUT)
    p.ell([72, 940, 528, 980], fill=(236, 236, 244))
    for r, n in enumerate(PILE):
        y = 946 - r * 22
        x0 = 300 - (n - 1) * 45 / 2
        for i in range(n):
            sausage(p, x0 + i * 45, y, 0.62, 0.06 * math.sin(i * 2.3 + r))
    # steam
    for j in range(3):
        q = (t * 0.7 + j / 3) % 1
        x = 210 + j * 90
        p.line([(x, 770 - 70 * q), (x + 10 * math.sin(t * 5 + j), 740 - 70 * q)], (210, 214, 222), 6)

def film_camera(p, x, y, t):
    for dx in (-50, 0, 50):
        p.line([(x, y + 40), (x + dx, 1150)], OUT, 10)
        p.line([(x, y + 40), (x + dx, 1150)], (120, 124, 140), 5)
    p.rr([x - 62, y - 40, x + 52, y + 44], 14, fill=OUT)
    p.rr([x - 57, y - 35, x + 47, y + 39], 10, fill=(60, 64, 78))
    for cx in (-30, 18):
        P.ocircle(p, x + cx, y - 66, 26, (60, 64, 78), ow=4, shaded=False)
        p.circle(x + cx, y - 66, 8, fill=(140, 144, 160))
    p.rr([x - 100, y - 18, x - 56, y + 22], 6, fill=OUT)
    p.rr([x - 96, y - 14, x - 60, y + 18], 4, fill=(90, 96, 112))
    if (t % 1.0) < 0.6:
        p.circle(x + 30, y - 18, 9, fill=RED)

def mini_vote(p, t, times, top=340):
    """The A/B/C choice, early: header then three compact rows."""
    k = eback(prog(t, times[0], times[0] + 0.35))
    if k <= 0: return
    p.rr([540 - 450 * k, top, 540 + 450 * k, top + 86], 30, fill=(20, 30, 50), shadow=True)
    if k > 0.9:
        p.text((540, top + 44), "YOU PICK THE PLAN", f2("anton", 50), YEL)
    for i, (L_, title, eff) in enumerate(MINI):
        q = eback(prog(t, times[i + 1], times[i + 1] + 0.35))
        if q <= 0: continue
        y = top + 104 + i * 104
        p.rr([540 - 450 * q, y, 540 + 450 * q, y + 90], 28, fill=P.OPT_COLS[L_], shadow=True)
        if q > 0.9:
            p.circle(140, y + 45, 34, fill=WHITE)
            p.text((140, y + 47), L_, f2("anton", 50), INK)
            p.text((192, y + 45), title, f2("anton", 42), INK, anchor="lm")
            p.text((968, y + 45), eff, f2("dm", 28), (40, 40, 50), anchor="rm")

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    kb = prog(t, 2.6, 3.0)
    td = at(8, "Ellie did it")
    if kb > 0 and t < td:
        pill(p, 820, 192, "ELLIE: NO PHONE, DAY 7/7", kb, bg=PURPLE, fg=WHITE, size=24)
    if t >= td:
        pill(p, 820, 192, "NO-PHONE WEEK: DONE!", prog(t, td, td + 0.3), bg=GREEN, size=24)

# ---------------- timings ----------------
def T():
    return dict(
        burst=at(5, "kangaroo") - 0.05,
        eat=V.L(7)[0] - 0.05,
        did=at(8, "Ellie did it"),
        week=at(8, "A whole week"),
    )

@V.sounds
def sounds(L):
    tm = T()
    out = [(0.02, "thud"), (0.36, "pop"), (0.8, "pop"), (1.0, "cash"), (2.2, "whoosh")]
    out += [(2.65, "pop"), (at(0, "One hundred"), "cash"), (at(0, "single one"), "boing")]
    a1, _ = L(1)
    out += [(a1 + 0.05, "pop"), (at(1, "A,"), "pop"), (at(1, "B or"), "pop"), (at(1, "C."), "pop"), (at(1, "Follow"), "ding")]
    out += [(L(2)[0] + 0.2, "pop"), (L(2)[0] + 0.4, "pop"), (L(2)[0] + 0.6, "pop"), (at(2, "C:"), "ding")]
    out += [(L(3)[0] + 0.05, "ding"), (at(3, "beans"), "pop")]
    out += [(L(4)[0] - 0.1, "whoosh"), (at(4, "calendar"), "pop"), (at(4, "spreadsheet"), "ding")]
    out += [(L(5)[0] - 0.1, "whoosh"), (at(5, "glitter"), "pop"), (tm["burst"], "boing"), (tm["burst"] + 0.1, "whoosh")]
    out += [(L(6)[0] - 0.1, "whoosh"), (at(6, "sparkly"), "ding")]
    out += [(L(7)[0] - 0.1, "whoosh")] + [(tm["eat"] + 0.3 + k * 0.25, "pop") for k in range(4)] + [(at(7, "food"), "boing")]
    out += [(at(8, "seven"), "ding"), (at(8, "hour one"), "pop"), (tm["did"], "cash"), (tm["did"] + 0.1, "boing"), (tm["week"], "ding")]
    out += [(at(9, "concert"), "pop"), (at(9, "forty-five"), "cash"), (at(9, "Fund"), "ding"),
            (at(9, "Happiness") + 0.6, "ding"), (at(9, "House"), "thud")]
    out += [(L(10)[0] + 0.05, "pop"), (L(10)[0] + 0.25, "pop"), (L(10)[0] + 0.45, "pop"), (at(10, "views"), "ding"), (at(10, "famous"), "boing")]
    out += [(at(11, "sausage heist"), "pop"), (at(11, "butcher"), "ding"), (at(11, "advert"), "cash")]
    out += [(at(12, "A:"), "pop"), (at(12, "B:") - 0.1, "pop"), (at(12, "Or C") - 0.1, "pop")]
    out += [(L(13)[0] + 0.1, "ding"), (at(13, "sit"), "boing")]
    out += [(L(14)[0] + 0.1, "ding"), (at(14, "voucher"), "pop")]
    out += [(L(15)[0] + 0.1, "pop"), (at(15, "or Crumbs"), "boing"), (at(15, "Day fourteen"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0, 1)
def hook(p, t, L):
    a1, e1 = L(1)
    butcher_shop(p, t)
    counter_with_pile(p, t, 0)
    film_camera(p, 940, 760, t)
    # Crumbs, in the kanga-dog costume, sitting very still next to fifty sausages
    cx, cs, yf = 760, 0.86, 1150
    wob = 4 * math.sin(t * 11) if t > 3.0 else 0
    kanga_crumbs(p, cx + wob, yf, cs, t, hop=0, ears_k=1.0)
    mx, my = crumbs_mouth(cx + wob, yf, cs)
    drool(p, mx + 6, my + 14, cs, t)
    sweat(p, cx - 10, 820, 1.0, t)
    # the smell drifting from the pile to his nose
    for j in range(3):
        q = (t * 0.8 + j / 3) % 1
        x0 = lerp(480, mx - 40, q)
        y0 = 860 - 60 * math.sin(math.pi * q)
        pts = [(x0, y0), (x0 + 16, y0 - 14 - 8 * math.sin(t * 8 + j)), (x0 + 32, y0 - 4)]
        p.line(pts, OUT, 12)
        p.line(pts, (255, 170, 120), 7)
    # the stakes, then the choice on screen by ~6 s
    if t < a1 - 0.1:
        t50, t100 = 2.55, max(2.85, at(0, "One hundred"))
        out = 1 - prog(t, a1 - 0.3, a1 - 0.1)
        pill(p, 540, 420, "50 SAUSAGES", prog(t, t50, t50 + 0.3) * out, bg=WHITE, size=50)
        pill(p, 540, 520, "£100 IF HE EATS NONE", prog(t, t100, t100 + 0.3) * out, bg=GREEN, size=48)
        ts = at(0, "single one")
        pill(p, 540, 620, "NOT EVEN ONE?!", prog(t, ts, ts + 0.3) * out, bg=RED, fg=WHITE, size=40)
    else:
        mini_vote(p, t, [a1 - 0.1, at(1, "A,") - 0.05, at(1, "B or") - 0.05, at(1, "C.") - 0.05])
        tf = at(1, "Follow")
        pill(p, 540, 775, "FOLLOW SO YOU NEVER MISS A VOTE", prog(t, tf, tf + 0.3), bg=YEL, size=34)
    # title card: on screen from the first frame, then it slides away
    out_k = eio(prog(t, 2.2, 2.7))
    if out_k < 1:
        y0, dx2 = 560, -1200 * out_k
        p.rect([0 + dx2, y0, 1080 + dx2, y0 + 430], fill=(11, 18, 32, 235))
        k1 = eback(prog(t, 0.0, 0.35)); k2 = eback(prog(t, 0.3, 0.65)); k3 = eback(prog(t, 0.8, 1.15))
        if k1 > 0: p.text((540 + dx2, y0 + 110), "DAY 13", f2("anton", max(10, int(180 * k1))), YEL)
        if k2 > 0: p.text((540 + dx2, y0 + 250), "THE SAUSAGE TEST", f2("anton", max(10, int(100 * k2))), WHITE)
        if k3 > 0: p.text((540 + dx2, y0 + 355), "£100 IF CRUMBS EATS NONE", f2("dm", max(8, int(44 * k3))), (255, 190, 120))

@V.scene(2)
def result(p, t, L):
    a2, e2 = L(2)
    p.text((540, 360), "YOUR VOTE", f2("anton", 72), YEL)
    P.result_bars(p, t, a2 - 0.1, VOTES, top=440)
    labels = ["NORMAL PRESENTS", "SECRET SANTA", "HOMEMADE ONLY"]
    for i, lab in enumerate(labels):
        k = prog(t, a2 + 0.1 + i * 0.2, a2 + 0.4 + i * 0.2)
        if k > 0:
            p.text((560, 440 + i * 150 + 55), lab, f2("dm", 36), INK if i == 2 else WHITE)
    pill(p, 540, 925, "C WINS: 1 VOTE TO 0", prog(t, a2 + 0.9, a2 + 1.2), bg=P.OPT_COLS["C"], size=40)
    pill(p, 540, 1025, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, a2 + 1.3, a2 + 1.6), bg=WHITE, size=30)
    for j, (sx, sy) in enumerate([(250, 345), (830, 345), (210, 395), (870, 395)]):
        sparkle(p, sx, sy, 14 + 6 * math.sin(t * 5 + j * 1.7), fill=YEL)

@V.scene(3, 7)
def crafts(p, t, L):
    tm = T()
    a3, e3 = L(3); a4, e4 = L(4); a5, e5 = L(5); a6, e6 = L(6); a7, e7 = L(7)
    yf = 1150
    tb = tm["burst"]
    P.living_room(p, t, FUND / 1000)
    ceiling_beans(p, t, 10, sparkly=prog(t, a6 - 0.1, a6 + 0.4))
    xmas_tree(p, 880, 1010, 0.72, t)
    scraps(p)
    if t < a4 - 0.15:
        # Dave: done in ten seconds
        dx, ds = 400, 0.95
        P.dave(p, dx, yf, ds, "grin", t, talk=V.talk(t, "dave"))
        hl = hand(dx, yf, ds, t, DAVE_DIMS, "l"); hr_ = hand(dx, yf, ds, t, DAVE_DIMS, "r")
        voucher(p, dx, 880, 0.75, prog(t, a3 - 0.1, a3 + 0.3), t)
        fist(p, hl, DAVE_DIMS, ds); fist(p, hr_, DAVE_DIMS, ds)
        kanga_crumbs(p, 790, yf, 0.5, t, hop=0, ears_k=1.0)
        mx, my = crumbs_mouth(790, yf, 0.5)
        drool(p, mx + 4, my + 10, 0.5, t)
        pill(p, 540, 395, "PRESENT 1: DAVE'S VOUCHER", prog(t, a3, a3 + 0.3), bg=WHITE, size=38)
        tb_ = at(3, "beans")
        pill(p, 540, 485, "TIME TAKEN: 10 SECONDS", prog(t, tb_, tb_ + 0.3), bg=YEL, size=32)
        return
    if t < a5 - 0.15:
        # Sue: a spreadsheet calendar
        P.dave(p, 170, yf, 0.8, "happy", t)
        sx, ss = 520, 0.92
        P.sue(p, sx, yf, ss, "grin", t, wave=1, talk=V.talk(t, "sue"))
        hx, hy = wave_hand(sx, yf, ss, t, SUE_DIMS)
        calendar(p, hx + 130, hy - 150, 1.0, prog(t, a4, a4 + 0.4), t)
        fist(p, (hx, hy), SUE_DIMS, ss)
        pill(p, 540, 395, "PRESENT 2: SUE'S CALENDAR", prog(t, a4, a4 + 0.3), bg=WHITE, size=38)
        return
    if t < a6 + 0.35:
        # Alfie: a glitter kangaroo... and the glitter tub (Ellie's "Great." lands over the glitter)
        ax, as_ = 430, 1.0
        P.alfie(p, ax, yf, as_, "grin" if t < tb else "shock", t, wave=1, talk=V.talk(t, "alfie"))
        hx, hy = wave_hand(ax, yf, as_, t, ALFIE_DIMS)
        cardboard_roo(p, hx + 60, hy - 70, 0.85, t)
        fist(p, (hx, hy), ALFIE_DIMS, as_)
        hl = hand(ax, yf, as_, t, ALFIE_DIMS, "l")
        if t < tb:
            glitter_tub(p, hl[0], hl[1] - 30, 1.0)
        else:   # lid off, tub upside down
            glitter_tub(p, hl[0] - 10, hl[1] - 30, 1.0)
        fist(p, hl, ALFIE_DIMS, as_)
        kanga_crumbs(p, 820, yf, 0.5, t, hop=60 * math.sin(math.pi * prog(t, tb, tb + 0.5)), ears_k=1.0)
        glitter_burst(p, t, tb, hl[0], hl[1] - 70)
        glitter_fall(p, t, tb + 0.3)
        if t < tb:
            pill(p, 540, 395, "PRESENT 3: GLITTER KANGAROO", prog(t, a5, a5 + 0.3), bg=WHITE, size=38)
        else:
            pill(p, 540, 395, "GLITTER: EVERYWHERE", prog(t, tb, tb + 0.3), bg=(255, 120, 200), size=48)
        return
    if t < a7 - 0.15:
        # Ellie, deadpan, looks up at the beans on the ceiling
        P.alfie(p, 230, yf, 0.85, "grin", t)
        for j in range(6):
            sparkle(p, 160 + (j * 53) % 150, 840 + (j * 71) % 260, 10 + 4 * math.sin(t * 8 + j), fill=GLITTER[j % 5])
        P.ellie(p, 580, yf, 0.95, "neutral", t, hold=None, talk=V.talk(t, "ellie"))
        kanga_crumbs(p, 860, yf, 0.5, t, hop=0, ears_k=1.0)
        for j in range(5):
            sparkle(p, 760 + (j * 41) % 160, 1010 + (j * 37) % 110, 9 + 4 * math.sin(t * 9 + j), fill=GLITTER[(j + 1) % 5])
        glitter_fall(p, t, a6 - 0.6)
        ts = at(6, "sparkly")
        p.arrow((580, 640), (580, 420), YEL, width=12, head=34) if prog(t, a6 + 0.2, a6 + 0.5) > 0 else None
        pill(p, 540, 455, "BEANS ON THE CEILING: NOW SPARKLY", prog(t, ts - 0.2, ts + 0.1), bg=WHITE, size=34)
        return
    # Crumbs takes Dave's voucher and hops off chewing it
    te = tm["eat"]
    P.dave(p, 800, yf, 0.92, "shock", t, talk=V.talk(t, "dave"))
    q = eo(prog(t, te, te + 1.8))
    cx = lerp(640, 300, q)
    hop = hop_y(t, 46, 6.5)
    kanga_crumbs(p, cx, yf, 0.6, t, hop=hop, ears_k=1.0)
    mx, my = crumbs_mouth(cx, yf, 0.6, hop)
    left = 1 - prog(t, te + 0.4, te + 1.6)
    if left > 0.05:
        voucher(p, mx - 12, my + 6, 0.32 * (0.45 + 0.55 * left), 1.0, t)
    for j in range(6):   # bits of chewed voucher
        k2 = prog(t, te + 0.3 + j * 0.2, te + 1.0 + j * 0.2)
        if 0 < k2 < 1:
            p.rect([mx - 10 - 60 * k2 * math.cos(j), my + 20 + 120 * k2, mx - 10 - 60 * k2 * math.cos(j) + 16, my + 32 + 120 * k2], fill=(252, 244, 222))
    glitter_fall(p, t, a7 - 1.0, 0.6)
    pill(p, 540, 395, "DAVE'S VOUCHER: EATEN", prog(t, te + 0.4, te + 0.7), bg=RED, fg=WHITE, size=42)
    tf = at(7, "food")
    pill(p, 540, 490, "PRESENTS LEFT: 2", prog(t, tf, tf + 0.3), bg=WHITE, size=40)

@V.scene(8)
def jar_open(p, t, L):
    tm = T()
    a8, e8 = L(8)
    td = tm["did"]
    yf = 1150
    P.living_room(p, t, FUND / 1000)
    ceiling_beans(p, t, 10, sparkly=1.0)
    glitter_fall(p, t, 0, 0.4)
    stool(p, 540, 1070)
    P.jar(p, 540, 1048, 1.5, FUND / 1000)
    ok = prog(t, td - 0.1, td + 0.2)
    padlock(p, 620, 920, 1.0, 1.0 * (1 - prog(t, td + 0.5, td + 0.8)), open_k=ok)
    P.sue(p, 240, yf, 0.88, "grin", t, wave=1 if t > td else 0)
    ex, es = 840, 0.88
    got = t >= td + 0.9
    P.ellie(p, ex, yf, es, "shock" if t < td + 0.9 else "grin", t, hold="phone" if got else None, wave=0)
    if t < td:
        mini_phone(p, 540, 990, 0.9, ang=0.25)
    elif not got:
        q = eio(prog(t, td, td + 0.9))
        sx, sy = ellie_phone_pos(ex, yf, es)
        x = lerp(540, sx, q); y = lerp(990, sy, q) - 280 * math.sin(math.pi * q)
        mini_phone(p, x, y, 0.9, ang=0.25 + q * 6.3)
        for j in range(4):
            sparkle(p, x + 50 * math.cos(t * 6 + j * 1.6), y + 50 * math.sin(t * 6 + j * 1.6), 10, fill=WHITE)
    pill(p, 540, 395, "7:00 PM  ·  HOUR 168 OF 168", prog(t, a8 + 0.2, a8 + 0.5), bg=WHITE, size=38)
    pill(p, 540, 490, "ELLIE DID IT!", prog(t, td, td + 0.3), bg=GREEN, size=52)
    day_tracker(p, t, tm["week"] - 0.2, y=600)
    confetti(p, t, td)

@V.scene(9)
def stats(p, t, L):
    a9, e9 = L(9)
    string_lights(p, t, y=318)
    glitter_fall(p, t, 0, 0.5)
    tf = at(9, "Fund") - 0.4
    if t < tf + 0.3:
        tc = at(9, "concert")
        ticket(p, 320, 780, 1.7, prog(t, tc - 0.2, tc + 0.2))
        pill(p, 540, 420, "CONCERT TICKET: PAID BY THE STREET", prog(t, tc - 0.2, tc + 0.1), bg=PURPLE, fg=WHITE, size=32)
        P.jar(p, 770, 960, 2.0, FUND / 1000)
        t45 = at(9, "forty-five")
        for j in range(4):
            q = prog(t, t45 + j * 0.12, t45 + 0.4 + j * 0.12)
            if 0 < q < 1:
                P.ocircle(p, 770 + 40 * (j - 1.5) * (1 - q), lerp(520, 720, q), 20, YEL, ow=3, shaded=False)
        P.money_pop(p, t, t45, "+£45", x=770, y=600, colour=GREEN)
    P.stats_panel(p, t, tf, [("MONEY", 46.6, GREEN, "£466.00"), ("HAPPINESS", 85, YEL, "85/100"), ("HOUSE", 50, ORANGE, "50/100")])
    th = at(9, "Happiness") + 0.6
    pill(p, 540, 1000, "HAPPINESS +5  ·  HOUSE -10 (GLITTER)", prog(t, th, th + 0.3), bg=YEL, size=32)
    ts = at(9, "House")
    pill(p, 540, 1095, "PRESENTS: £0  ·  NO-PHONE WEEK: +£45", prog(t, ts, ts + 0.3), bg=WHITE, size=30)

@V.scene(10, 11)
def famous(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    yf = 1150
    P.living_room(p, t, FUND / 1000)
    ceiling_beans(p, t, 10, sparkly=1.0)
    glitter_fall(p, t, 0, 0.35)
    ex, es = 230, 0.95
    mood = "shock" if t < at(10, "One week") else ("worried" if t < a11 else "neutral")
    P.ellie(p, ex, yf, es, mood, t, hold="phone", talk=V.talk(t, "ellie"))
    # buzzing in her hand
    if t < a10 + 1.2:
        bx, by = ellie_phone_pos(ex, yf, es)
        for j in range(3):
            q = ((t - a10) * 3 + j / 3) % 1
            p.arc([bx - 40 - 30 * q, by - 50 - 30 * q, bx + 40 + 30 * q, by + 50 + 30 * q], 300, 60, YEL, 5)
    cx, cy, w, h = 690, 735, 440, 780
    shake = 6 * math.sin(t * 60) * (1 - prog(t, a10 + 0.3, a10 + 1.0))
    if phone_frame(p, cx + shake, cy, w, h, eback(prog(t, a10 - 0.2, a10 + 0.2)), "STREET CHAT"):
        x0 = cx + shake - w / 2 + 34
        # the sausage heist video
        p.rr([x0, 470, x0 + w - 68, 700], 22, fill=(24, 34, 72))
        for i in range(5):
            p.circle(x0 + 40 + i * 70, 500 + (i % 2) * 18, 4, fill=(236, 236, 250))
        kanga_crumbs(p, cx + shake + 70, 690, 0.36, t, hop=hop_y(t, 16, 6.0), ears_k=1.0)
        mx, my = crumbs_mouth(cx + shake + 70, 690, 0.36, hop_y(t, 16, 6.0))
        for i in range(3):
            sausage(p, mx + 30 + i * 36, my + 16 + 8 * i, 0.5, 0.2)
        p.circle(x0 + 60, 640, 30, fill=(255, 255, 255, 200))
        p.poly([(x0 + 50, 624), (x0 + 50, 656), (x0 + 76, 640)], INK)
        p.text((cx + shake, 732), "THE SAUSAGE HEIST", f2("anton", 34), INK)
        n = int(12000 * eo(prog(t, a10 + 0.1, at(10, "views") + 0.3)))
        p.text((cx + shake, 778), f"{n:,} VIEWS", f2("anton", 44), (214, 64, 70))
        if t < a11 - 0.1:
            chat_bubble(p, x0, 828, w - 68, prog(t, at(10, "One week"), at(10, "One week") + 0.3), ["312 new messages", "about the kanga-dog"], (214, 236, 255), size=30)
        else:
            chat_bubble(p, x0, 828, w - 68, prog(t, at(11, "butcher") - 0.2, at(11, "butcher") + 0.1),
                        ["BUTCHER: £100 for the", "kanga-dog in my advert.", "Rule: NO eating sausages!"], (255, 236, 200), size=27)
    ts = at(10, "famous")
    if t < a11 - 0.1:
        pill(p, 250, 470, "ELLIE: 0 VIEWS", prog(t, ts - 0.4, ts - 0.1), bg=PURPLE, fg=WHITE, size=34)
        pill(p, 250, 560, "CRUMBS: 12,000", prog(t, ts, ts + 0.3), bg=YEL, size=34)
    else:
        tad = at(11, "advert")
        pill(p, 250, 470, "CHRISTMAS ADVERT", prog(t, tad - 0.3, tad), bg=GREEN, size=32)
        pill(p, 250, 560, "TOMORROW!", prog(t, tad + 0.2, tad + 0.5), bg=WHITE, size=36)

@V.scene(12, 15)
def vote(p, t, L):
    a12, e12 = L(12); a13, e13 = L(13); a14, e14 = L(14); a15, _ = L(15)
    yf = 1150
    if t < a13 - 0.2:
        tA, tB, tC = at(12, "A:"), at(12, "B:"), at(12, "Or C")
        P.vote_card(p, t, tA - 0.6, "HOW DOES CRUMBS DO IT?", OPTIONS, gap=(tC - tA) / 2)
        for i, (tt, draw) in enumerate([(tA, "saus"), (tB, "bag"), (tC, "toy")]):
            q = eback(prog(t, tt, tt + 0.4))
            if q <= 0: continue
            y = 330 + 190 + i * 210 + 90
            if draw == "saus":
                sausage(p, 900, y + 10, 1.1 * q, -0.3)
                p.text((958, y - 34), "?", f2("anton", int(64 * q) + 1), (214, 64, 70))
            elif draw == "bag":
                treat_bag(p, 905, y, 0.85 * q)
            else:
                cuddly(p, 905, y + 6, 0.5 * q, t)
        return
    P.living_room(p, t, FUND / 1000)
    ceiling_beans(p, t, 10, sparkly=1.0)
    if t < a14 + 0.25:
        # Alfie: team B, sausage training
        k = eback(prog(t, a13 - 0.25, a13 + 0.15))
        ax, as_ = 380, 0.95
        P.alfie(p, ax, yf, as_ * max(0.01, k), "grin", t, talk=V.talk(t, "alfie"))
        if k > 0.9:
            hl = hand(ax, yf, as_, t, ALFIE_DIMS, "l")
            treat_bag(p, hl[0], hl[1] - 40, 0.8)
            fist(p, hl, ALFIE_DIMS, as_)
        tsit = at(13, "sit")
        hop = 120 * math.sin(math.pi * prog(t, tsit - 0.15, tsit + 0.35))
        kanga_crumbs(p, 760, yf, 0.62, t, hop=hop, ears_k=1.0)
        pill(p, ax, 520, "TEAM B!", prog(t, a13 + 0.1, a13 + 0.4), bg=P.OPT_COLS["B"], size=48)
        pill(p, 760, 760, "THAT'S A HOP, NOT A SIT", prog(t, tsit + 0.1, tsit + 0.4), bg=WHITE, size=28)
        return
    if t < a15 - 0.2:
        # Dave: team C, the cuddly toy
        k = eback(prog(t, a14 + 0.25, a14 + 0.6))
        dx, ds = 430, 0.95
        P.dave(p, dx, yf, ds * max(0.01, k), "grin", t, wave=1, talk=V.talk(t, "dave"))
        if k > 0.9:
            hx, hy = wave_hand(dx, yf, ds, t, DAVE_DIMS)
            cuddly(p, hx + 70, hy - 40, 0.75, t)
            fist(p, (hx, hy), DAVE_DIMS, ds)
        kanga_crumbs(p, 860, yf, 0.5, t, hop=0, ears_k=1.0, mood="sad")
        pill(p, 330, 520, "TEAM C!", prog(t, a14 + 0.1, a14 + 0.4), bg=P.OPT_COLS["C"], size=48)
        tv = at(14, "voucher")
        pill(p, 540, 395, "VOUCHERS EATEN BY TOYS: 0", prog(t, tv - 0.3, tv), bg=WHITE, size=34)
        return
    string_lights(p, t, y=430)
    m = {"dave": "happy", "sue": "grin", "ellie": "grin", "alfie": "grin"}
    xs, yf2, sc = (150, 355, 560, 745, 920), 1130, 0.82
    P.sue(p, xs[1], yf2, sc, m["sue"], t, hold="phone")
    P.dave(p, xs[0], yf2, sc, m["dave"], t)
    P.ellie(p, xs[2], yf2, sc * .95, m["ellie"], t, hold="phone")
    P.alfie(p, xs[3], yf2, sc * .95, m["alfie"], t)
    kanga_crumbs(p, xs[4], yf2, sc * .55, t, hop=hop_y(t, 40, 6.0), ears_k=1.0)
    pill(p, 540, 520, "COMMENT A, B OR C!", prog(t, a15 + 0.1, a15 + 0.5), bg=WHITE, size=54)
    tcr = at(15, "or Crumbs")
    if t > tcr:
        pill(p, 540, 610, "OR CRUMBS CHOOSES", prog(t, tcr, tcr + 0.3), bg=RED, fg=WHITE, size=36)
    td = at(15, "Day fourteen")
    pill(p, 540, 700, "DAY 14 TOMORROW", prog(t, td, td + 0.4), bg=YEL, size=40)

if __name__ == "__main__":
    V.main()
