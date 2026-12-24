import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P


DAY = 27
FUND_BEFORE = 917.00
FUND = 917.00         # vote C (1-0-0): Bev's spare tree, free; Crumbs sat on the way, so Dad pulled them all home
VOTES = {"A": 0, "B": 0, "C": 1}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "Crumbs just brought the cat home.", "*Crumbs* just brought the *cat* home."),
    ("sue", "It's Bev's cat! She'll pay us to cat-sit!", "It's *Bev's cat!* She'll *pay us* to *cat-sit!*"),
    ("narrator", "You pick what happens. Follow, so you never miss a vote.", "*You* pick what happens. *Follow*, so you never miss a *vote*."),
    ("narrator", "But first: you voted C. Crumbs pulled Bev's tree home!", "But first: you voted *C*. *Crumbs* pulled *Bev's tree* home!"),
    ("narrator", "Bev's spare tree was tiny. And Crumbs pulled it like a pro.", "*Bev's spare tree* was *tiny*. And *Crumbs* pulled it like a *pro.*"),
    ("alfie", "Go, Crumbs! Kanga-deer power!", "*Go, Crumbs!* *Kanga-deer power!*"),
    ("narrator", "Then the cat jumped on.", "Then the *cat* jumped *on.*"),
    ("dave", "Oh no. Crumbs plus a cat equals chaos!", "Oh no. *Crumbs* plus a *cat* equals *chaos!*"),
    ("alfie", "Crumbs, sit!", "*Crumbs, sit!*"),
    ("narrator", "He sat. And once he sits, he stays sat. So Dad pulled them all home.", "He *sat*. And once he sits, he *stays sat*. So *Dad* pulled them *all* home."),
    ("dave", "I'm the reindeer now?", "I'm the *reindeer* now?"),
    ("ellie", "Santa Dad's a reindeer now. Iconic.", "*Santa Dad's* a *reindeer* now. *Iconic.*"),
    ("sue", "A free tree! That's forty pounds, saved!", "A *free tree!* That's *£40*, *saved!*"),
    ("narrator", "And Crumbs didn't chase Sprout. He curled up next to her.", "And *Crumbs* didn't *chase* Sprout. He *curled up* next to her."),
    ("narrator", "Fund: still nine hundred and seventeen pounds. Happiness: seventy-five out of a hundred. House: fifty-five.", "Fund: still *£917*. Happiness: *75/100*. House: *55/100*."),
    ("narrator", "A: Ellie feeds Sprout at Bev's. Twenty pounds. B: Sprout stays here. Forty pounds. Or C: a pet hotel for the whole street. Eighty pounds, and total chaos.", "*A*: *Ellie feeds* Sprout at *Bev's*. *£20*. *B*: Sprout *stays here*. *£40*. Or *C*: a *pet hotel* for the *whole street*. *£80*, and *total chaos.*"),
    ("ellie", "Pick A. I'll feed her. For half.", "Pick *A*. I'll *feed* her. For *half.*"),
    ("dave", "Pick B! How much trouble can one cat be?", "Pick *B!* How much *trouble* can *one cat* be?"),
    ("sue", "Dave. One cat cost us a tree.", "Dave. *One cat* cost us a *tree.*"),
    ("alfie", "Pick C! A pet hotel! Crumbs can be the manager!", "Pick *C!* A *pet hotel!* *Crumbs* can be the *manager!*"),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day twenty-eight, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 28*, tomorrow."),
]

V = Video(
    "pennys-ep27", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
    holds={9: 0.3, 13: 0.4},
)



OUT = P.OUT
ROO = (176, 112, 64)          # kangaroo costume brown
ROO_IN = (236, 176, 150)
SILVER = (196, 202, 212)
GOLD = (255, 200, 60)
SNOW = (246, 249, 253)
SNOW_S = (208, 222, 240)
ANTLER = (150, 100, 56)
WOOD = (170, 112, 66)
PINK = (232, 116, 150)
CAT = (128, 132, 146)
CAT_D = (104, 108, 122)
NEEDLE = (48, 150, 92)
ROPE = (196, 160, 110)
BULBS = [RED, YEL, GREEN, (90, 150, 220), (255, 120, 160)]
BEV_JUMPER, BEV_TROUSERS, BEV_BOOTS = (92, 140, 74), (112, 86, 62), (52, 96, 62)
BEV_HAT, BEV_HAIR = (240, 130, 50), (196, 196, 204)
HEART = (240, 86, 120)

OPTIONS = [("A", "Ellie feeds her at Bev's", "+£20 (ELLIE KEEPS £20), SAFE"),
           ("B", "Sprout stays at ours", "+£40, BUT CRUMBS + A CAT + A TREE"),
           ("C", "A pet hotel for the street", "+£80: 8 PETS, TOTAL CHAOS")]
MINI = [("A", "ELLIE FEEDS HER", "+£20, SAFE"),
        ("B", "SPROUT STAYS HERE", "+£40, RISKY"),
        ("C", "PET HOTEL", "+£80, CHAOS")]
LAST_LABELS = ["A NEW TREE", "DAD FIXES IT", "BEV'S SPARE TREE"]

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

def breathe(t):
    return 1 + 0.012 * math.sin(t * 2.4)

def wave_hand(x, yf, s, t, dims):
    tw, th, lh = dims[0] * s, dims[1] * s * breathe(t), dims[2] * s
    top = yf - lh - th
    aw = tw * .18
    r0 = (x + tw / 2 - aw * .7, top + aw * .9)
    ang = -1.05 + 0.3 * math.sin(t * 9)
    return r0[0] + math.cos(ang) * th * .75, r0[1] + math.sin(ang) * th * .75

def right_hand(x, yf, s, t, dims, waving=False):
    if waving:
        return wave_hand(x, yf, s, t, dims)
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
    """A woolly bobble hat (it's snowing outside)."""
    hx, hy, hr = heads(who, x, yf, s, t)
    col, bob_c = HATS[who]
    hat_at(p, hx, hy - hr * HAT_LIFT[who], hr, col, bob_c, 1.1 if who != "sue" else 1.2, snowy)

def breath(p, x, y, t, phase=0.0, big=1.0, side=1, d0=60):
    """Frosty breath puffs from a mouth at (x, y)."""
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

# ---------------- reused from earlier episodes ----------------
def kanga_crumbs(p, x, yf, s, t, hop=0.0, ears_k=1.0, mood="happy", alarm=0.0):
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
    P.crumbs(p, x, y, s, mood, t)
    if ears_k > 0.5:
        p.ell([x - 62 * s - 4, y - 112 * s - 4, x + 8 * s + 4, y - 52 * s + 4], fill=OUT)
        p.ell([x - 62 * s, y - 112 * s, x + 8 * s, y - 52 * s], fill=ROO_IN)
        p.arc([x - 56 * s, y - 108 * s, x + 2 * s, y - 70 * s], 200, 340, shade(ROO_IN, .7), max(3, 5 * s))
    return hx, hy

def antlers(p, hx, hy, s, k):
    """A pair of felt reindeer antlers on a headband."""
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

def kanga_deer(p, x, yf, s, t, hop=0.0, antler_k=1.0, mood="happy", alarm=0.0):
    """Crumbs the kanga-deer: kangaroo costume plus reindeer antlers."""
    y = yf - hop
    antlers(p, x - 110 * s, y - 190 * s, s, antler_k)
    return kanga_crumbs(p, x, yf, s, t, hop, 1.0, mood, alarm)

def choice_rows(p, t, times, header, hdr_bg=(20, 30, 50), hdr_fg=YEL, top=330, dy=0.0, size=50, rows=None):
    """The A/B/C choice in three compact rows under a header. times = [header, A, B, C] appear times."""
    k = 1.0 if times[0] is None else eback(prog(t, times[0], times[0] + 0.35))
    if k > 0:
        p.rr([540 - 450 * k, top, 540 + 450 * k, top + 80], 30, fill=hdr_bg, shadow=True)
        if k > 0.9:
            p.text((540, top + 41), header, f2("anton", size), hdr_fg)
    for i, (L_, title, eff) in enumerate(rows or MINI):
        q = eback(prog(t, times[i + 1], times[i + 1] + 0.3))
        if q <= 0: continue
        y = top + 94 + i * 94 + dy
        p.rr([540 - 450 * q, y, 540 + 450 * q, y + 82], 28, fill=P.OPT_COLS[L_], shadow=True)
        if q > 0.9:
            p.circle(140, y + 41, 31, fill=WHITE)
            p.text((140, y + 43), L_, f2("anton", 46), INK)
            p.text((190, y + 41), title, f2("anton", 40), INK, anchor="lm")
            p.text((968, y + 41), eff, f2("dm", 28), (40, 40, 50), anchor="rm")

def bulb(p, x, y, r, col, on=True, glow=True):
    if on and glow:
        with p.flat():
            p.circle(x, y, r * 2.4, fill=tint(col, .55))
    p.ell([x - r - 3, y - r * 1.3 - 3, x + r + 3, y + r * 1.3 + 3], fill=OUT)
    p.ell([x - r, y - r * 1.3, x + r, y + r * 1.3], fill=col if on else shade(col, .5))
    if on:
        p.circle(x - r * .3, y - r * .5, r * .35, fill=tint(col, .7))

def wire_bulbs(p, pts, t, step=34, r=8, seed=0, glow=True):
    """A fairy-light wire through pts with a blinking bulb every `step` pixels."""
    for a, b in zip(pts, pts[1:]):
        p.line([a, b], (40, 70, 50), 5)
    total = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    n = max(1, int(total / step))
    for k in range(n):
        x, y = path_point(pts, (k + 0.5) / n * 0.999)
        col = BULBS[(k + seed) % len(BULBS)]
        on = math.sin(t * 5 + k * 1.7) > -0.3
        bulb(p, x, y, r, col, on, glow)

def lights_on_crumbs(p, t, x, yf, s, hop=0.0, glow=True):
    """The Christmas tree's fairy lights, still wound round the kanga-deer (since Day 26)."""
    y = yf - hop
    hx, hy = x - 110 * s, y - 190 * s
    pts = [(hx - 130 * s, hy - 186 * s), (hx - 60 * s, hy - 70 * s), (hx + 30 * s, hy - 40 * s), (hx + 60 * s, hy + 10 * s),
           (x - 60 * s, y - 150 * s), (x + 10 * s, y - 70 * s), (x + 60 * s, y - 158 * s), (x + 110 * s, y - 70 * s), (x + 150 * s, y - 120 * s)]
    wire_bulbs(p, pts, t, step=30, r=max(5, 8 * s / .45), seed=0, glow=glow)

def cat(p, x, y, s, t, run=0.0, flip=False):
    """A grey cat with green eyes (sitting, or running/leaping; flip = facing right)."""
    m = -1 if flip else 1
    X = lambda dx: x + m * dx
    if run <= 0:
        tail = math.sin(t * 3) * 0.4
        P.oline(p, (X(40 * s), y - 10 * s), (X(40 * s + 60 * s * math.cos(-1.2 + tail)), y - 10 * s + 60 * s * math.sin(-1.2 + tail)), CAT, 12 * s, ow=4)
        p.ell([min(X(-46 * s), X(50 * s)) - 4, y - 90 * s - 4, max(X(-46 * s), X(50 * s)) + 4, y + 4], fill=OUT)
        p.ell([min(X(-46 * s), X(50 * s)), y - 90 * s, max(X(-46 * s), X(50 * s)), y], fill=CAT)
        hx, hy = X(-6 * s), y - 108 * s
    else:
        bob = abs(math.sin(t * 18)) * 10 * s
        y -= bob
        P.oline(p, (X(50 * s), y - 40 * s), (X(120 * s), y - 70 * s), CAT, 12 * s, ow=4)
        for k, lx in enumerate((-30, -10, 30, 50)):
            sw = 18 * s * math.sin(t * 22 + k * 1.6)
            P.oline(p, (X(lx * s), y - 30 * s), (X(lx * s) + sw, y), CAT, 10 * s, ow=3)
        x0, x1 = sorted((X(-50 * s), X(64 * s)))
        p.ell([x0 - 4, y - 66 * s - 4, x1 + 4, y - 20 * s + 4], fill=OUT)
        p.ell([x0, y - 66 * s, x1, y - 20 * s], fill=CAT)
        hx, hy = X(-60 * s), y - 70 * s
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

def sledge(p, x, yf, s, t):
    """Alfie's wooden sledge, side view, with the curled front on the left."""
    p.line([(x - 150 * s, yf - 20 * s), (x + 130 * s, yf - 20 * s)], OUT, max(4, int(16 * s)))
    p.line([(x - 150 * s, yf - 20 * s), (x + 130 * s, yf - 20 * s)], SILVER, max(2, int(8 * s)))
    p.arc([x - 190 * s, yf - 80 * s, x - 110 * s, yf - 10 * s], 90, 270, OUT, max(4, int(16 * s)))
    p.arc([x - 190 * s, yf - 80 * s, x - 110 * s, yf - 10 * s], 90, 270, SILVER, max(2, int(8 * s)))
    for xx in (x - 100 * s, x + 80 * s):
        p.rect([xx - 8 * s, yf - 60 * s, xx + 8 * s, yf - 20 * s], fill=OUT)
    P.orr(p, [x - 140 * s, yf - 84 * s, x + 140 * s, yf - 56 * s], 10 * s, WOOD, ow=4)

def sledge_front(x, yf, s):
    return x - 150 * s, yf - 50 * s

def deck_y(yf, s):
    return yf - 88 * s

def mini_tree(p, x, yb, s, t, pot=(120, 90, 60)):
    """A small potted fir (Bev's spare tree)."""
    P.orr(p, [x - 34 * s, yb - 50 * s, x + 34 * s, yb], 8 * s, pot, ow=4)
    for (by, hw, h) in [(-44, 70, 70), (-90, 56, 64), (-132, 42, 58)]:
        p.poly([(x - hw * s - 6, yb + by * s + 5), (x, yb + (by - h) * s - 7), (x + hw * s + 6, yb + by * s + 5)], OUT)
        p.poly([(x - hw * s, yb + by * s), (x, yb + (by - h) * s), (x + hw * s, yb + by * s)], NEEDLE)
        p.poly([(x, yb + (by - h) * s), (x + hw * s, yb + by * s), (x + hw * s * .35, yb + by * s)], shade(NEEDLE, .84))

def tree_top(x, yb, s):
    return x, yb - 190 * s

def tiny_tree_lit(p, x, yb, s, t, star=True):
    """Bev's tiny tree, now wearing the Pennys' fairy lights and a gold star."""
    mini_tree(p, x, yb, s, t, pot=(200, 70, 70))
    pts = [(x - 62 * s, yb - 58 * s), (x + 58 * s, yb - 80 * s), (x - 48 * s, yb - 104 * s), (x + 40 * s, yb - 130 * s), (x - 26 * s, yb - 150 * s)]
    wire_bulbs(p, pts, t, step=max(18, 30 * s), r=max(4, 6 * s), seed=2)
    if star:
        sx, sy = x, yb - 196 * s
        sparkle(p, sx, sy, (30 + 4 * math.sin(t * 5)) * s, fill=OUT)
        sparkle(p, sx, sy, (24 + 4 * math.sin(t * 5)) * s, fill=GOLD)

def bev_tag(p, x, y, s=1.0):
    p.rr([x - 50 * s, y - 20 * s, x + 50 * s, y + 20 * s], 10 * s, fill=(240, 150, 60), outline=OUT, width=3)
    p.text((x, y + 1), "BEV'S", f2("dm", int(22 * s)), INK)

def notif(p, x, y, text, k):
    """A street-chat message popping out of a phone."""
    if k <= 0: return
    f = f2("dm", 28)
    w = 26 * k + len(text) * 15 * k
    h = 54 * k
    p.rr([x - w / 2 - 4, y - h / 2 - 4, x + w / 2 + 4, y + h / 2 + 4], 20 * k, fill=OUT)
    p.rr([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 18 * k, fill=WHITE)
    if k > 0.9:
        p.text((x, y + 1), text, f, INK)

def rec_badge(p, x, y, t):
    p.rr([x - 62, y - 24, x + 62, y + 24], 24, fill=(30, 30, 36))
    if (t * 2) % 1 < 0.6:
        p.circle(x - 34, y, 10, fill=RED)
    p.text((x + 12, y + 1), "REC", f2("dm", 28), WHITE)

# ---------------- the street (from Day 22), at dusk ----------------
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
DUSK_TOP, DUSK_BOT = (86, 82, 150), (248, 168, 132)

def street_dusk(p, t, ground=900):
    """The Pennys' snowy street at dusk: a pink-orange sky, warm lit windows, snow on every roof."""
    sky(p, DUSK_TOP, DUSK_BOT, 300, ground)
    for j, (sx_, sy_) in enumerate([(110, 350), (300, 400), (480, 340), (760, 365), (990, 420)]):
        sparkle(p, sx_, sy_, 4 + 2 * math.sin(t * 3 + j * 1.9), fill=(255, 246, 220))
    for i, (cx, num, col) in enumerate(STREET):
        col = shade(col, .8)
        w = 216
        x0, x1 = cx - w / 2, cx + w / 2
        p.poly([(x0 - 14, 606), (cx, 486), (x1 + 14, 606)], OUT)
        p.poly([(x0 - 6, 600), (cx, 496), (x1 + 6, 600)], shade((150, 92, 82), .8))
        p.poly([(x0 - 16, 604), (cx, 480), (x1 + 16, 604), (x1 - 6, 590), (cx, 506), (x0 + 6, 590)], OUT)
        p.poly([(x0 - 10, 598), (cx, 486), (x1 + 10, 598), (x1 - 8, 586), (cx, 512), (x0 + 8, 586)], SNOW)
        for k in range(4):
            ix = x0 + 20 + k * 58
            p.poly([(ix - 6, 604), (ix + 6, 604), (ix, 604 + 18 + (k % 2) * 10)], (220, 236, 250))
        p.rect([x0, 604, x1, ground], fill=col)
        p.rect([x1 - 8, 604, x1, ground], fill=shade(col, .85))
        for wx in (x0 + 24, x1 - 84):
            p.rr([wx - 4, 626, wx + 64, 704], 6, fill=OUT)
            p.rect([wx, 630, wx + 60, 700], fill=(255, 214, 120))
            p.rect([wx + 28, 630, wx + 32, 700], fill=OUT)
            p.rr([wx - 6, 700, wx + 66, 712], 4, fill=SNOW)
        p.rr([x0 + 18, 786, cx - 46, 852], 6, fill=OUT)
        p.rect([x0 + 22, 790, cx - 50, 848], fill=(255, 214, 120))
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

CAT_SILL = (700, 700)      # the grey cat waits on No. 33's window sill

def bev(p, x, yf, s=1.0, mood="happy", t=0.0, wave=0.0):
    """Bev the gardener: green jumper, wellies, grey hair and an orange bobble hat."""
    bob = math.sin(t * 2.0 + 0.5) * 4 * s
    top = P._body(p, x, yf, s, BEV_JUMPER, BEV_TROUSERS, 210 * s, 220 * s, 150 * s, wave=wave, t=t, shoe=BEV_BOOTS)
    p.line([(x, top + 10 * s), (x, yf - 150 * s)], P.shade(BEV_JUMPER, .75), 5 * s)
    hr = 80 * s
    hy = top - hr * .82 + bob
    for sx in (-1, 1):
        P.ocircle(p, x + sx * hr * .92, hy + hr * .1, hr * .3, BEV_HAIR, ow=4, shaded=False)
    P._head(p, x, hy, hr, mood, t, 1.9, ears=False, iris=(90, 70, 50))
    p.d.chord([(x - hr * 1.06) * S, (hy - hr * 1.12) * S, (x + hr * 1.06) * S, (hy + hr * .3) * S], 180, 360, fill=OUT)
    p.d.chord([(x - hr) * S, (hy - hr * 1.06) * S, (x + hr) * S, (hy + hr * .24) * S], 180, 360, fill=BEV_HAT)
    P.orr(p, [x - hr * 1.04, hy - hr * .5, x + hr * 1.04, hy - hr * .26], hr * .1, P.shade(BEV_HAT, .85), ow=4)
    P.ocircle(p, x, hy - hr * 1.12, hr * .24, WHITE, ow=4)

def snow_kick(p, t, x, y, k=1.0):
    """Snow thrown up behind the sledge runners."""
    if k <= 0: return
    for j in range(6):
        q = (t * 3.0 + j / 6) % 1
        p.circle(x + 30 + 120 * q, y - 60 * math.sin(math.pi * q), (8 + 4 * (j % 3)) * k * (1 - 0.4 * q), fill=SNOW if j % 2 else SNOW_S)

# ==== DAY 27: Bev's tiny tree, the cat that rode home, Reindeer Dad ====
def cat_curled(p, x, y, s, t):
    """A grey cat curled up asleep: nose tucked in, tail wrapped round the front, breathing slowly."""
    k = 1 + 0.035 * math.sin(t * 2.2)
    w, h = 84 * s, 58 * s * k
    p.ell([x - w - 4, y - h - 4, x + w + 4, y + 4], fill=OUT)
    p.ell([x - w, y - h, x + w, y], fill=CAT)
    p.ell([x - w * .55, y - h * .95, x + w * .7, y - h * .45], fill=tint(CAT, .12))
    # tail wrapped along the front
    pts = [(x + w * .9, y - h * .35), (x + w * .6, y - 6 * s), (x, y - 2 * s), (x - w * .55, y - 8 * s)]
    for a, b in zip(pts, pts[1:]):
        P.oline(p, a, b, CAT_D, 16 * s, ow=3)
    P.ocircle(p, pts[-1][0], pts[-1][1], 8 * s, CAT_D, ow=3, shaded=False)
    # head resting on the front paws, eyes closed
    hx, hy = x - w * .62, y - h * .55
    for sx in (-1, 1):
        p.poly([(hx + sx * 28 * s, hy - 46 * s), (hx + sx * 6 * s, hy - 24 * s), (hx + sx * 34 * s, hy - 18 * s)], OUT)
        p.poly([(hx + sx * 26 * s, hy - 38 * s), (hx + sx * 10 * s, hy - 24 * s), (hx + sx * 30 * s, hy - 21 * s)], CAT)
    P.ocircle(p, hx, hy, 32 * s, CAT, ow=4, shaded=False)
    for sx in (-1, 1):
        p.arc([hx + sx * 13 * s - 8 * s, hy - 6 * s, hx + sx * 13 * s + 8 * s, hy + 6 * s], 20, 160, OUT, max(2, int(4 * s)))
    p.poly([(hx - 5 * s, hy + 9 * s), (hx + 5 * s, hy + 9 * s), (hx, hy + 15 * s)], (240, 140, 160))
    for j in range(2):   # sleepy z's
        q = (t * 0.6 + j / 2) % 1
        p.text((hx + 30 * s + 30 * q * s, hy - 50 * s - 70 * q * s), "z", f2("anton", int((22 + 18 * q) * max(.6, s))), (60, 80, 140))

def dave_antlers(p, x, yf, s, t, k=1.0, lift=0.0):
    """Crumbs' felt antlers on Dave's head (Reindeer Dad), on a headband."""
    if k <= 0: return
    hx, hy, hr = heads("dave", x, yf, s, t)
    hy -= hr * lift
    sa = hr / 72 * .95
    antlers(p, hx, hy - hr * .18, sa, k)
    p.arc([hx - hr * .98, hy - hr * 1.05, hx + hr * .98, hy + hr * .55], 200, 340, OUT, max(6, int(hr * .16)))
    p.arc([hx - hr * .98, hy - hr * 1.05, hx + hr * .98, hy + hr * .55], 202, 338, (200, 50, 60), max(3, int(hr * .09)))

def heart(p, x, y, r, col=HEART):
    for fill, g in ((OUT, 4), (col, 0)):
        p.circle(x - r * .5, y - r * .1, r * .56 + g, fill=fill)
        p.circle(x + r * .5, y - r * .1, r * .56 + g, fill=fill)
        p.poly([(x - r * 1.04 - g, y + r * .06), (x + r * 1.04 + g, y + r * .06), (x, y + r * 1.08 + g * 1.4)], fill)

def hearts_up(p, t, x, y, k=1.0, n=3):
    if k <= 0: return
    for j in range(n):
        q = (t * 0.55 + j / n) % 1
        heart(p, x + 26 * math.sin(t * 2 + j * 2.1) + (j - 1) * 30, y - 150 * q, (12 + 8 * (1 - q)) * k)

def rope(p, a, b, sag=30):
    mid = ((a[0] + b[0]) / 2, max(a[1], b[1]) + sag)
    pts = [a, mid, b]
    for u, v in zip(pts, pts[1:]):
        p.line([u, v], OUT, 10)
    for u, v in zip(pts, pts[1:]):
        p.line([u, v], ROPE, 5)

def sweat(p, x, y, t):
    for j, (dx, dy) in enumerate([(0, 0), (34, 18)]):
        q = (t * 1.4 + j * .5) % 1
        yy = y + dy + 30 * q
        p.ell([x + dx - 8, yy - 12, x + dx + 8, yy + 10], fill=(150, 200, 250), outline=OUT, width=3)

def pet_bowl(p, x, y, s=1.0, label="SPROUT"):
    p.d.chord([(x - 60 * s - 4) * S, (y - 40 * s - 4) * S, (x + 60 * s + 4) * S, (y + 40 * s + 4) * S], 0, 180, fill=OUT)
    p.d.chord([(x - 60 * s) * S, (y - 40 * s) * S, (x + 60 * s) * S, (y + 40 * s) * S], 0, 180, fill=(90, 150, 220))
    p.ell([x - 60 * s - 4, y - 12 * s - 4, x + 60 * s + 4, y + 12 * s + 4], fill=OUT)
    p.ell([x - 60 * s, y - 12 * s, x + 60 * s, y + 12 * s], fill=(176, 120, 80))
    if label and s > .5:
        p.text((x, y + 24 * s), label, f2("dm", int(18 * s)), WHITE)

def key_icon(p, x, y, s=1.0):
    P.ocircle(p, x, y, 16 * s, GOLD, ow=3, shaded=False)
    p.circle(x, y, 6 * s, fill=OUT)
    P.oline(p, (x + 14 * s, y), (x + 56 * s, y), GOLD, 9 * s, ow=3)
    p.rect([x + 40 * s, y, x + 46 * s, y + 14 * s], fill=OUT)

def mini_house(p, x, y, s=1.0):
    p.poly([(x - 64 * s, y - 20 * s), (x, y - 76 * s), (x + 64 * s, y - 20 * s)], OUT)
    p.poly([(x - 54 * s, y - 24 * s), (x, y - 68 * s), (x + 54 * s, y - 24 * s)], (150, 92, 82))
    P.orr(p, [x - 50 * s, y - 24 * s, x + 50 * s, y + 50 * s], 4 * s, (240, 214, 170), ow=4)

def fishbowl(p, x, y, s=1.0, t=0.0):
    P.ocircle(p, x, y, 34 * s, (170, 220, 246), ow=4, shaded=False)
    p.rect([x - 30 * s, y - 34 * s, x + 30 * s, y - 22 * s], fill=(0, 0, 0, 0))
    fx = x + 8 * s * math.sin(t * 2)
    p.ell([fx - 14 * s, y - 6 * s, fx + 10 * s, y + 10 * s], fill=ORANGE)
    p.poly([(fx + 8 * s, y + 2 * s), (fx + 20 * s, y - 8 * s), (fx + 20 * s, y + 12 * s)], ORANGE)

def bunny(p, x, y, s=1.0):
    for sx in (-1, 1):
        p.ell([x + sx * 14 * s - 11 * s - 4, y - 74 * s - 4, x + sx * 14 * s + 11 * s + 4, y - 14 * s + 4], fill=OUT)
        p.ell([x + sx * 14 * s - 11 * s, y - 74 * s, x + sx * 14 * s + 11 * s, y - 14 * s], fill=WHITE)
        p.ell([x + sx * 14 * s - 5 * s, y - 64 * s, x + sx * 14 * s + 5 * s, y - 22 * s], fill=(244, 180, 190))
    P.ocircle(p, x, y, 30 * s, WHITE, ow=4, shaded=False)
    for sx in (-1, 1):
        p.circle(x + sx * 11 * s, y - 4 * s, 4 * s, fill=INK)
    p.circle(x, y + 8 * s, 4 * s, fill=(240, 140, 160))

def hamster(p, x, y, s=1.0):
    for sx in (-1, 1):
        P.ocircle(p, x + sx * 20 * s, y - 24 * s, 9 * s, (220, 160, 100), ow=3, shaded=False)
    P.ocircle(p, x, y, 28 * s, (230, 170, 110), ow=4, shaded=False)
    p.ell([x - 16 * s, y + 2 * s, x + 16 * s, y + 24 * s], fill=(250, 236, 214))
    for sx in (-1, 1):
        p.circle(x + sx * 10 * s, y - 6 * s, 4 * s, fill=INK)

def cat_head(p, x, y, s=1.0):
    for sx in (-1, 1):
        p.poly([(x + sx * 30 * s, y - 54 * s), (x + sx * 8 * s, y - 30 * s), (x + sx * 36 * s, y - 22 * s)], OUT)
        p.poly([(x + sx * 28 * s, y - 46 * s), (x + sx * 12 * s, y - 30 * s), (x + sx * 32 * s, y - 25 * s)], CAT)
    P.ocircle(p, x, y, 34 * s, CAT, ow=4, shaded=False)
    for sx in (-1, 1):
        p.ell([x + sx * 13 * s - 6 * s, y - 8 * s, x + sx * 13 * s + 6 * s, y + 6 * s], fill=(160, 220, 120))
        p.ell([x + sx * 13 * s - 2 * s, y - 6 * s, x + sx * 13 * s + 2 * s, y + 4 * s], fill=INK)
    p.poly([(x - 5 * s, y + 10 * s), (x + 5 * s, y + 10 * s), (x, y + 16 * s)], (240, 140, 160))

def manager_badge(p, x, y, k=1.0):
    k = eback(clamp(k))
    if k <= 0: return
    p.rr([x - 74 * k, y - 22 * k, x + 74 * k, y + 22 * k], 10 * k, fill=WHITE, outline=OUT, width=4)
    p.rect([x - 74 * k + 4, y - 22 * k + 4, x + 74 * k - 4, y - 8 * k], fill=(214, 50, 60))
    if k > 0.9:
        p.text((x, y + 6), "MANAGER", f2("anton", 24), INK)

def tree_card(p, cx, cy, k, t, t_tick):
    """Sue's sums: Bev's tree was free, so the £40 new tree never happened."""
    k = eback(clamp(k))
    if k <= 0: return
    w, h = 470 * k, 236 * k
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 18, fill=WHITE, outline=OUT, width=4, shadow=True)
    if k < 0.9: return
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 54], 18, fill=GREEN)
    p.rect([cx - w / 2, cy - h / 2 + 30, cx + w / 2, cy - h / 2 + 54], fill=GREEN)
    p.text((cx, cy - h / 2 + 28), "SUE'S TREE MATHS", f2("dm", 30), INK)
    rows = [("NEW TREE", "£40"), ("BEV'S TREE", "£0")]
    for i, (a, b) in enumerate(rows):
        y = cy - 22 + i * 70
        p.line([(cx - w / 2 + 14, y + 34), (cx + w / 2 - 14, y + 34)], (200, 206, 214), 2)
        p.text((cx - w / 2 + 26, y), a, f2("dm", 34), INK, anchor="lm")
        p.text((cx + 90, y), b, f2("anton", 42), INK, anchor="mm")
    cross(p, cx + 180, cy - 22, 22, prog(t, t_tick - 0.6, t_tick - 0.35))
    tick(p, cx + 180, cy + 48, 24, prog(t, t_tick - 0.2, t_tick + 0.05))

def lounge(p, t):
    P.living_room(p, t, jar_level=FUND / 1000)

SOFA_SEAT = 936           # y where something sits on the sofa seat

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    pill(p, 790, 192, "£83 TO GO · 3 DAYS LEFT", 1.0, bg=RED, fg=WHITE, size=26)

# ---------------- sounds ----------------
@V.sounds
def sounds(L):
    out = [(0.02, "whoosh"), (0.12, "boing"), (0.5, "pop"), (0.56, "ding"), (0.95, "pop"), (1.15, "boing")]
    a1, e1 = L(1)
    out += [(at(1, "Bev's cat") , "ding"), (a1 + 0.35, "pop"), (a1 + 0.5, "pop"), (a1 + 0.65, "pop"), (a1 + 0.8, "pop"), (at(1, "pay us"), "cash")]
    out += [(at(2, "Follow") - 0.15, "ding")]
    out += [(L(3)[0] + 0.2, "pop"), (at(3, "C."), "ding"), (at(3, "Bev's tree"), "pop")]
    out += [(L(4)[0] + 0.1, "whoosh"), (at(4, "tiny"), "boing"), (at(4, "pro"), "ding")]
    out += [(at(5, "Go"), "pop"), (at(5, "power"), "ding")]
    out += [(at(6, "jumped"), "boing"), (at(6, "on.") + 0.1, "thud")]
    out += [(at(7, "chaos"), "thud")]
    out += [(at(8, "sit"), "ding"), (at(8, "sit") + 0.2, "thud")]
    out += [(at(9, "stays sat"), "pop"), (at(9, "So Dad"), "whoosh"), (at(9, "all home"), "pop")]
    out += [(L(10)[0], "boing"), (at(10, "reindeer"), "pop")]
    out += [(at(11, "Iconic"), "ding")]
    out += [(at(12, "free tree"), "pop"), (at(12, "forty"), "cash"), (at(12, "saved"), "ding")]
    out += [(at(13, "curled"), "pop"), (at(13, "next to her"), "ding")]
    out += [(at(14, "Fund"), "ding"), (at(14, "Happiness") + 0.6, "pop"), (at(14, "House"), "pop")]
    out += [(L(15)[0] + 0.05, "pop"), (at(15, "B:"), "pop"), (at(15, "Or C"), "pop"), (at(15, "total chaos"), "boing")]
    out += [(L(16)[0] + 0.05, "ding"), (at(16, "half"), "cash"), (L(17)[0] + 0.05, "ding"), (at(17, "one cat"), "pop"),
            (at(18, "tree"), "boing"), (L(19)[0] + 0.05, "ding"), (at(19, "manager"), "pop")]
    out += [(L(20)[0] + 0.1, "pop"), (at(20, "or Crumbs"), "boing"), (at(20, "Day twenty"), "ding")]
    return out

# ---------------- scenes ----------------
HK = dict(sx=720, syf=1140, ss=1.0, tree_dx=80, tree_s=.88)

@V.scene(0, 2)
def hook(p, t, L):
    """Cold open on the new problem, already moving: the grey cat leaps off Bev's tiny tree onto the sofa and curls up;
    Crumbs hops off the sledge and sits beside her, calm; Reindeer Dad pants; Sue reads Bev's message."""
    a1, e1 = L(1); a2, e2 = L(2)
    lounge(p, t)
    sx, syf, ss = HK["sx"], HK["syf"], HK["ss"]
    dy = deck_y(syf, ss)
    # Dad, puffed out, at the right, still wearing Crumbs' antlers
    dx, ds = 940, .7
    P.dave(p, dx, 1150, ds, "tired" if t < a1 else "shock", t, talk=V.talk(t, "dave"))
    dave_antlers(p, dx, 1150, ds, t)
    dhx, dhy, dhr = heads("dave", dx, 1150, ds, t)
    sweat(p, dhx - dhr * 1.05, dhy - dhr * .5, t)
    # the sledge, the tiny tree on it
    sledge(p, sx, syf, ss, t)
    tx = sx + HK["tree_dx"]
    tiny_tree_lit(p, tx, dy, HK["tree_s"], t, star=False)
    # Crumbs: sat on the sledge, then hops down beside the sofa
    cs = .52
    if t < 0.9:
        kanga_deer(p, sx - 70, dy, cs, t, hop=0, mood="happy")
        lights_on_crumbs(p, t, sx - 70, dy, cs)
    else:
        q = prog(t, 0.9, 1.35)
        kx = lerp(sx - 70, 590, eo(q))
        ky = lerp(dy, 1138, q)
        hop = 90 * math.sin(math.pi * q) if q < 1 else hop_y(t, 6, 5.0)
        kanga_deer(p, kx, ky, cs, t, hop=hop, mood="happy")
        lights_on_crumbs(p, t, kx, ky, cs, hop)
        if t > 1.5:
            hearts_up(p, t, kx - 150, ky - 200, prog(t, 1.5, 1.8))
    # the cat: leaps from the top of the tree onto the sofa, then curls up
    top = tree_top(tx, dy, HK["tree_s"])
    q = prog(t, 0.0, 0.5)
    land = (330, SOFA_SEAT)
    if q < 1:
        cx = lerp(top[0], land[0], eo(q))
        cy = lerp(top[1] - 20, land[1], q) - 160 * math.sin(math.pi * q)
        cat(p, cx, cy, .75, t, run=1.0)
    elif t < 0.95:
        cat(p, land[0], land[1], .75, t)
        with p.flat():
            for j in range(5):
                qq = prog(t, 0.5, 0.9)
                p.circle(land[0] - 70 + j * 35, land[1] - 6 - 30 * qq, 9 * (1 - qq) + 1, fill=WHITE)
    else:
        cat_curled(p, land[0] + 20, land[1], .9, t)
    # Sue walks in with her phone: Bev's message
    if t > a1 - 0.5:
        sux = lerp(-150, 120, eo(prog(t, a1 - 0.5, a1 - 0.05)))
        P.sue(p, sux, 1150, .72, "shock" if t < at(1, "She'll") else "grin", t, hold="phone", talk=V.talk(t, "sue"))
        if t > at(1, "Bev's cat"):
            notif(p, 560, 738, "BEV: THAT'S MY SPROUT! CAT-SITTER? £10 A NIGHT", eback(prog(t, at(1, "Bev's cat"), at(1, "Bev's cat") + 0.25)))
    # labels
    if t < a1 + 0.3:
        pill(p, 540, 352, "THE CAT: MOVED IN!", prog(t, 0.45, 0.65), bg=RED, fg=WHITE, size=54)
        if t > 1.5:
            pill(p, 540, 448, "...AND CRUMBS DIDN'T CHASE IT", prog(t, 1.5, 1.75), bg=YEL, size=38)
    fol = t >= at(2, "Follow") - 0.15
    if t > a1 + 0.3:
        hdr = "BEV'S CAT: WHAT NOW?" if t < a2 - 0.1 else ("FOLLOW SO YOU NEVER MISS A VOTE" if fol else "YOU PICK WHAT HAPPENS")
        choice_rows(p, t, [a1 + 0.3, a1 + 0.45, a1 + 0.6, a1 + 0.75], hdr,
                    hdr_bg=YEL if fol else (20, 30, 50), hdr_fg=INK if fol else YEL, size=44 if fol else 50)

@V.scene(3)
def result(p, t, L):
    a3, e3 = L(3)
    p.text((540, 362), "YOU VOTED...", f2("anton", 80), YEL)
    P.result_bars(p, t, a3 + 0.2, VOTES, top=440)
    for i, lab in enumerate(LAST_LABELS):
        if t > a3 + 0.4 + i * 0.2:
            p.text((560, 440 + i * 150 + 55), lab, f2("dm", 34), INK if i == 2 else WHITE)
    tc = at(3, "C.")
    pill(p, 540, 912, "1 VOTE, AND IT WAS C: BEV'S TREE", prog(t, tc, tc + 0.3), bg=P.OPT_COLS["C"], size=34)
    tb = at(3, "Bev's tree")
    k = eback(prog(t, tb - 0.1, tb + 0.25))
    if k > 0:
        sledge(p, 470, 1080, .56 * k + 0.01, t)
        mini_tree(p, 490, deck_y(1080, .56 * k + .01), .42 * k + 0.01, t, pot=(200, 70, 70))
        if k > 0.9:
            p.text((640, 1030), "FREE!", f2("anton", 64), WHITE, anchor="lm")
    if t > e3 - 0.9:
        pill(p, 540, 1130, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, e3 - 0.9, e3 - 0.6), bg=WHITE, size=28)
    for j, (sx_, sy_) in enumerate([(160, 370), (920, 370)]):
        sparkle(p, sx_, sy_, 14 + 6 * math.sin(t * 5 + j * 1.7), fill=YEL)

ST = dict(yf=1112, ss=.9, cs=.55, gap=380, tree_dx=70, tree_s=.85)

def convoy_x(t, L):
    """Crumbs' x while he pulls the sledge in from the right, slowing to a stop by line 6."""
    a4, e4 = L(4)
    return lerp(1180, 340, eo(prog(t, a4 - 0.2, L(5)[1])))

@V.scene(4, 11)
def street_run(p, t, L):
    """Dusk in the snowy street: Crumbs pulls Bev's tiny tree on the sledge; the cat jumps on; Alfie says sit;
    Crumbs stays sat, so Reindeer Dad pulls them all home while Ellie films."""
    a4, e4 = L(4); a5, e5 = L(5); a6, e6 = L(6); a7, e7 = L(7); a8, e8 = L(8)
    a9, e9 = L(9); a10, e10 = L(10); a11, e11 = L(11)
    street_dusk(p, t)
    snowfall(p, t, n=30)
    yf, ss, cs = ST["yf"], ST["ss"], ST["cs"]
    t_jump, t_sit, t_dad = at(6, "jumped"), at(8, "sit"), at(9, "So Dad")
    dad_mode = t >= t_dad - 0.1
    # Bev waves them off at the right
    if t < a6:
        bx = 960 + 300 * eio(prog(t, e5 - 0.4, e5 + 0.3))
        bev(p, bx, 1150, .62, "happy", t, wave=1)
    # the cat waits on No. 33's sill until it jumps
    if t < t_jump:
        cat(p, CAT_SILL[0], CAT_SILL[1], .5, t)
    if not dad_mode:
        X = convoy_x(t, L)
        moving = t < e5 - 0.3
        sxl = X + ST["gap"]
        sledge(p, sxl, yf, ss, t)
        dy = deck_y(yf, ss)
        tx = sxl + ST["tree_dx"]
        mini_tree(p, tx, dy, ST["tree_s"], t, pot=(200, 70, 70))
        hop = hop_y(t, 26, 6.5) if moving else 0
        if t_jump - 0.1 < t < t_sit:
            hop = hop_y(t, 14, 9.0)
        rope(p, (X + 60 * cs, yf - hop - 110 * cs), sledge_front(sxl, yf, ss), sag=22)
        kanga_deer(p, X, yf, cs, t, hop=hop, mood="happy", alarm=1.0 if t_jump < t < t_sit else 0.0)
        lights_on_crumbs(p, t, X, yf, cs, hop)
        if moving:
            snow_kick(p, t, sxl + 140 * ss, yf - 10, 1.0)
        if t_jump < t < t_sit and (t * 3) % 1 < 0.7:
            p.text((X - 60, yf - 330 * cs - 90), "!", f2("anton", 100), RED)
        # the cat: leaps from the sill onto the treetop and rides there
        top = tree_top(tx, dy, ST["tree_s"])
        if t >= t_jump:
            q = prog(t, t_jump, t_jump + 0.45)
            if q < 1:
                cx = lerp(CAT_SILL[0], top[0], q)
                cy = lerp(CAT_SILL[1], top[1] + 8, q) - 110 * math.sin(math.pi * q)
                cat(p, cx, cy, .5, t, run=1.0)
            else:
                cat(p, top[0], top[1] + 8, .5, t)
        if t > t_sit + 0.1:
            hearts_up(p, t, X - 60, yf - 300, 0.0)
    else:
        # Dad pulls: Crumbs sat on the front of the sledge, the tree and the cat behind him
        X0 = 260
        drift = -10 * (t - t_dad)
        dxp = X0 + drift
        sxl = 680 + drift
        sledge(p, sxl, yf, ss, t)
        dy = deck_y(yf, ss)
        tx = sxl + 80
        mini_tree(p, tx, dy, ST["tree_s"], t, pot=(200, 70, 70))
        top = tree_top(tx, dy, ST["tree_s"])
        cat(p, top[0], top[1] + 8, .5, t)
        pop = eback(prog(t, t_dad - 0.1, t_dad + 0.2))
        kanga_deer(p, sxl - 76, dy, .42 * pop + .01, t, hop=0, mood="happy")
        lights_on_crumbs(p, t, sxl - 76, dy, .42 * pop + .01)
        snow_kick(p, t, sxl + 140 * ss, yf - 10, 0.7)
        ds = .7
        walk = abs(math.sin(t * 5)) * 8
        P.dave(p, dxp, 1150 - walk, ds, "tired" if t < a10 else ("shock" if t < e10 + 0.2 else "happy"), t,
               wave=0, talk=V.talk(t, "dave"))
        hat(p, "dave", dxp, 1150 - walk, ds, t, snowy=1.0)
        dave_antlers(p, dxp, 1150 - walk, ds, t, k=prog(t, a10 - 0.15, a10 + 0.25), lift=0.22)
        hand = right_hand(dxp, 1150 - walk, ds, t, DAVE_DIMS)
        rope(p, hand, sledge_front(sxl, yf, ss), sag=16)
        fist(p, hand, DAVE_DIMS, ds)
        mx, my = mouth("dave", dxp, 1150 - walk, ds, t)
        breath(p, mx, my, t, big=0.8, side=-1)
    # Alfie runs alongside on the left, cheering; then says sit
    if a5 - 0.4 < t < t_dad - 0.1:
        ax = lerp(-120, 130, eo(prog(t, a5 - 0.4, a5)))
        P.alfie(p, ax, 1150, .6, "grin" if t < a7 or t > t_sit else "shock", t,
                wave=1 if (a5 < t < e5 + 0.2 or a8 - 0.1 < t < e8 + 0.3) else 0, talk=V.talk(t, "alfie"))
        hat(p, "alfie", ax, 1150, .6, t, snowy=1.0)
    # Dad walking behind at the right (before he takes the rope)
    if a7 - 0.5 < t < t_dad - 0.1:
        dxx = lerp(1230, 930, eo(prog(t, a7 - 0.5, a7 - 0.05)))
        P.dave(p, dxx, 1150, .66, "shock" if t < e7 + 0.3 else "worried", t, wave=1 if a7 < t < e7 else 0, talk=V.talk(t, "dave"))
        hat(p, "dave", dxx, 1150, .66, t, snowy=1.0)
    # Ellie films at the right
    if t > a11 - 0.5:
        ex = lerp(1220, 930, eo(prog(t, a11 - 0.5, a11 - 0.05)))
        P.ellie(p, ex, 1150, .64, "grin" if t > at(11, "Iconic") - 0.1 else "neutral", t, hold="phone", talk=V.talk(t, "ellie"))
        hat(p, "ellie", ex, 1150, .64, t, snowy=1.0)
        rec_badge(p, ex - 150, 760, t)
    # labels
    if t < a6 - 0.1:
        pill(p, 540, 352, "BEV'S SPARE TREE: FREE!", prog(t, a4, a4 + 0.3), bg=GREEN, size=48)
        if t > at(4, "tiny") - 0.1:
            pill(p, 540, 448, "SIZE: TINY", prog(t, at(4, "tiny") - 0.1, at(4, "tiny") + 0.15), bg=WHITE, size=40)
        if t > a5 - 0.1:
            pill(p, 300, 544, "KANGA-DEER POWER!", prog(t, at(5, "power") - 0.3, at(5, "power")), bg=YEL, size=40)
    elif t < a8 - 0.1:
        pill(p, 540, 352, "THEN THE CAT JUMPED ON", prog(t, a6, a6 + 0.3), bg=RED, fg=WHITE, size=46)
        if t > a7 - 0.1:
            pill(p, 540, 448, "CRUMBS + A CAT = CHAOS", prog(t, at(7, "Crumbs plus") - 0.1, at(7, "Crumbs plus") + 0.2), bg=(20, 30, 50), fg=YEL, size=44)
            if t > at(7, "chaos") - 0.1:
                pill(p, 540, 532, "(DAYS 20, 22 AND 26)", prog(t, at(7, "chaos") - 0.1, at(7, "chaos") + 0.15), bg=WHITE, size=30)
    elif t < t_dad - 0.1:
        pill(p, 540, 352, "\"CRUMBS, SIT!\"", prog(t, t_sit - 0.1, t_sit + 0.15), bg=(150, 230, 160), size=50)
        if t > at(9, "stays sat") - 0.1:
            pill(p, 540, 448, "ONCE HE SITS, HE STAYS SAT", prog(t, at(9, "stays sat") - 0.1, at(9, "stays sat") + 0.15), bg=WHITE, size=40)
    elif t < a11 - 0.1:
        pill(p, 540, 352, "SO DAD PULLED THEM ALL HOME", prog(t, t_dad, t_dad + 0.3), bg=YEL, size=42)
        if t > a10 - 0.1:
            pill(p, 540, 448, "NEW REINDEER: DAD", prog(t, a10, a10 + 0.25), bg=RED, fg=WHITE, size=46)
    else:
        pill(p, 540, 352, "FROM SANTA DAD TO REINDEER DAD", prog(t, a11, a11 + 0.3), bg=(200, 170, 255), size=40)
        if t > at(11, "Iconic") - 0.1:
            pill(p, 540, 448, "\"ICONIC.\"", prog(t, at(11, "Iconic") - 0.1, at(11, "Iconic") + 0.15), bg=WHITE, size=44)

@V.scene(12, 13)
def home(p, t, L):
    """Home: Bev's tiny tree up and lit; Sue does the tree maths; Crumbs curls up next to Sprout under the tree."""
    a12, e12 = L(12); a13, e13 = L(13)
    lounge(p, t)
    tiny_tree_lit(p, 300, 1060, .95, t)
    t_curl = at(13, "curled")
    # Crumbs and Sprout under the tree
    cat_curled(p, 470, 1118, .72, t)
    kx = 690 if t < t_curl - 0.3 else lerp(690, 640, eo(prog(t, t_curl - 0.3, t_curl + 0.2)))
    kanga_deer(p, kx, 1140, .44, t, hop=0 if t > t_curl - 0.3 else hop_y(t, 8, 4.0), mood="happy")
    if t > t_curl - 0.1:
        hearts_up(p, t, 560, 980, prog(t, t_curl - 0.1, t_curl + 0.3))
    # Sue at the right, pleased with her sums
    sux, sus = 900, .72
    P.sue(p, sux, 1150, sus, "grin", t, hold="phone", wave=1 if a12 < t < e12 + 0.2 else 0, talk=V.talk(t, "sue"))
    if t < a13 - 0.1:
        tree_card(p, 600, 560, prog(t, a12 - 0.2, a12 + 0.15), t, at(12, "saved"))
        if t > at(12, "forty") - 0.1:
            pill(p, 600, 352, "+£0 SPENT · £40 SAVED", prog(t, at(12, "forty") - 0.1, at(12, "forty") + 0.2), bg=GREEN, size=44)
    else:
        pill(p, 540, 352, "SPROUT = BEV'S CAT", prog(t, a13 + 0.3, a13 + 0.6), bg=WHITE, size=46)
        if t > t_curl - 0.2:
            pill(p, 540, 448, "CRUMBS + A CAT = FRIENDS", prog(t, t_curl - 0.2, t_curl + 0.1), bg=(255, 160, 190), size=44)
            if t > t_curl + 0.4:
                pill(p, 540, 532, "(CHAOS: 0)", prog(t, t_curl + 0.4, t_curl + 0.6), bg=YEL, size=32)

@V.scene(14)
def stats(p, t, L):
    tf = at(14, "Fund") - 0.3
    P.stats_panel(p, t, tf, [("MONEY", 91.7, GREEN, "£917.00"), ("HAPPINESS", 75, YEL, "75/100"), ("HOUSE", 55, ORANGE, "55/100")])
    tu = at(14, "Fund") + 0.5
    pill(p, 540, 990, "+£0 TODAY: BEV'S TREE WAS FREE", prog(t, tu, tu + 0.3), bg=GREEN, fg=INK, size=30)
    th = at(14, "Happiness") + 0.6
    pill(p, 540, 1085, "HAPPINESS +10: REINDEER DAD · HOUSE +5: TREE UP", prog(t, th, th + 0.3), bg=YEL, size=26)

def option_icon(p, L_, x, y, s, t):
    if L_ == "A":
        pet_bowl(p, x - 10 * s, y + 40 * s, .75 * s)
        key_icon(p, x - 30 * s, y - 34 * s, .9 * s)
        p.text((x + 52 * s, y - 30 * s), "½", f2("anton", int(54 * s)), INK)
    elif L_ == "B":
        mini_house(p, x, y + 6 * s, .9 * s)
        cat_head(p, x, y + 30 * s, .62 * s)
    else:
        fishbowl(p, x - 44 * s, y + 34 * s, .8 * s, t)
        bunny(p, x + 28 * s, y + 40 * s, .7 * s)
        hamster(p, x - 8 * s, y - 32 * s, .7 * s)
        p.text((x + 56 * s, y - 36 * s), "x8", f2("anton", int(40 * s)), INK)

@V.scene(15)
def vote(p, t, L):
    a15, e15 = L(15)
    tA, tB, tC = a15, at(15, "B:"), at(15, "Or C")
    top = 306
    k = eback(prog(t, a15 - 0.1, a15 + 0.3))
    if k > 0:
        p.rr([540 - 470 * k, top, 540 + 470 * k, top + 150], 36, fill=(20, 30, 50))
        if k > 0.9:
            p.text((540, top + 75), "BEV'S CAT: WHAT NOW?", f2("anton", 64), WHITE)
    for i, ((letter, title, eff), t1) in enumerate(zip(OPTIONS, (tA, tB, tC))):
        q = eback(prog(t, t1 - 0.1, t1 + 0.3))
        if q <= 0: continue
        y = top + 176 + i * 200
        p.rr([540 - 470 * q, y, 540 + 470 * q, y + 176], 40, fill=P.OPT_COLS[letter])
        if q > 0.9:
            p.circle(160, y + 88, 58, fill=WHITE)
            p.text((160, y + 90), letter, f2("anton", 80), INK)
            p.text((248, y + 60), title, f2("dm", 42), INK, anchor="lm")
            p.text((248, y + 126), eff, f2("dm", 27), (40, 40, 50), anchor="lm")
            option_icon(p, letter, 912, y + 88, q, t)
    th = at(15, "total chaos")
    pill(p, 540, 1112, "THE JAR STILL NEEDS £83", prog(t, th, th + 0.3), bg=RED, fg=WHITE, size=32)

def lit_room(p, t):
    """The living room with Bev's tiny lit tree by the lamp and Sprout asleep on the sofa."""
    lounge(p, t)
    cat_curled(p, 652, 766, .56, t)      # asleep along the top of the sofa back
    tiny_tree_lit(p, 1010, 1040, .62, t)

@V.scene(16, 19)
def pitches(p, t, L):
    a16, e16 = L(16); a17, e17 = L(17); a18, e18 = L(18); a19, e19 = L(19)
    lit_room(p, t)
    yf = 1150
    sx, ss = 150, .72
    P.sue(p, sx, yf, ss, "worried" if a18 - 0.2 < t < e18 + 0.3 else "happy", t, hold="phone",
          wave=1 if a18 < t < e18 + 0.2 else 0, talk=V.talk(t, "sue"))
    dx, ds = 350, .7
    P.dave(p, dx, yf, ds, "grin" if t < a18 else ("worried" if t < e18 + 0.3 else "happy"), t, talk=V.talk(t, "dave"),
           wave=1 if a17 < t < e17 + 0.2 else 0)
    dave_antlers(p, dx, yf, ds, t)
    ex, es = 555, .7
    P.ellie(p, ex, yf, es, "grin" if a16 < t < e16 + 0.3 else "neutral", t, hold="phone", talk=V.talk(t, "ellie"))
    if a16 - 0.1 < t < e16 + 0.3:
        lh = left_hand(ex, yf, es, t, ELLIE_DIMS)
        pet_bowl(p, lh[0] + 10, lh[1] + 30, .55, label=None)
    ax, as_ = 740, .64
    P.alfie(p, ax, yf, as_, "grin", t, wave=1 if a19 < t < e19 + 0.3 else 0, talk=V.talk(t, "alfie"))
    kx, ks = 895, .4
    khop = hop_y(t, 28, 6.0) if a19 < t < e19 + 0.3 else 0
    kanga_deer(p, kx, yf, ks, t, hop=khop, mood="happy")
    if t > at(19, "manager") - 0.1:
        manager_badge(p, kx + 10, yf - khop - 92, prog(t, at(19, "manager") - 0.1, at(19, "manager") + 0.2))
    # labels
    if a16 - 0.1 < t < e16 + 0.3:
        pill(p, 300, 352, "TEAM A!", prog(t, a16, a16 + 0.3), bg=P.OPT_COLS["A"], size=48)
        if t > at(16, "half") - 0.2:
            pill(p, 500, 448, "£20 FOR ELLIE · £20 FOR THE JAR", prog(t, at(16, "half") - 0.2, at(16, "half") + 0.1), bg=WHITE, size=34)
    if a17 - 0.1 < t < e17 + 0.3:
        pill(p, 380, 352, "TEAM B!", prog(t, a17, a17 + 0.3), bg=P.OPT_COLS["B"], size=48)
        if t > at(17, "one cat") - 0.2:
            pill(p, 460, 448, "\"HOW MUCH TROUBLE?\"", prog(t, at(17, "one cat") - 0.2, at(17, "one cat") + 0.1), bg=(20, 30, 50), fg=YEL, size=38)
    if a18 - 0.1 < t < e18 + 0.3:
        pill(p, 420, 352, "ONE CAT = ONE TREE", prog(t, at(18, "One cat") - 0.2, at(18, "One cat") + 0.1), bg=(255, 160, 190), size=44)
        pill(p, 420, 448, "(YESTERDAY)", prog(t, at(18, "tree") - 0.1, at(18, "tree") + 0.2), bg=WHITE, size=32)
    if a19 - 0.1 < t:
        pill(p, 700, 352, "TEAM C!", prog(t, a19, a19 + 0.3), bg=P.OPT_COLS["C"], size=48)
        if t > at(19, "pet hotel") - 0.2:
            pill(p, 620, 448, "THE PENNYS' PET HOTEL", prog(t, at(19, "pet hotel") - 0.2, at(19, "pet hotel") + 0.1), bg=WHITE, size=38)

@V.scene(20)
def final(p, t, L):
    a20, _ = L(20)
    lit_room(p, t)
    tcr, td = at(20, "or Crumbs") - 0.1, at(20, "Day twenty") - 0.15
    xs, yf2, sc = (165, 360, 555, 750), 1150, 0.7
    P.sue(p, xs[1], yf2, sc, "happy", t, hold="phone")
    P.dave(p, xs[0], yf2, sc, "grin", t)
    dave_antlers(p, xs[0], yf2, sc, t)
    P.ellie(p, xs[2], yf2, sc * .95, "neutral", t, hold="phone")
    P.alfie(p, xs[3], yf2, sc * .95, "grin", t, wave=1)
    hx, hy = wave_hand(xs[3], yf2, sc * .95, t, ALFIE_DIMS)
    fist(p, (hx, hy), ALFIE_DIMS, sc * .95)
    hop = hop_y(t, 30 if t > tcr else 8, 6.0)
    kanga_deer(p, 905, yf2, 0.4, t, hop=hop)
    hdr = "COMMENT A, B OR C!" if t < tcr else ("OR CRUMBS CHOOSES" if t < td else "DAY 28 TOMORROW")
    choice_rows(p, t, [a20 - 0.1, a20, a20 + 0.15, a20 + 0.3], hdr, hdr_bg=WHITE if t < tcr else (RED if t < td else YEL),
                hdr_fg=INK if t >= td or t < tcr else WHITE, top=340)


if __name__ == "__main__":
    V.main()
