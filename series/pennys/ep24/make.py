import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P


DAY = 24
FUND_BEFORE = 727.00
FUND = 862.00         # no single-letter votes, so Crumbs chose C; one comment said "A+C", so both: beard -£15, grotto +£100, reindeer +£50
VOTES = {"A": 0, "B": 0, "C": 0}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "Crumbs just sat on sixty mince pies.", "*Crumbs* just *sat* on *60 mince pies.*"),
    ("alfie", "I said sit! Not there!", "I said *sit!* *Not there!*"),
    ("sue", "The café wants ninety pounds!", "The *café* wants *£90!*"),
    ("narrator", "You pick what happens. Follow, so you never miss a vote.", "*You* pick what happens. *Follow*, so you never miss a *vote*."),
    ("narrator", "But first: one of you wrote Eh plus C. So we did both!", "But first: one of you wrote *A plus C*. So we did *both!*"),
    ("narrator", "The party shop's last beard cost fifteen pounds.", "The party shop's *last beard* cost *£15.*"),
    ("dave", "It's down to my knees!", "It's down to my *knees!*"),
    ("narrator", "At the grotto, the kids loved the reindeer. And he behaved, all day.", "At the *grotto*, the kids *loved* the *reindeer*. And he *behaved*, all day."),
    ("ellie", "Every kid wanted a photo with the dog. Not Santa. The dog.", "Every kid wanted a *photo* with the *dog*. Not *Santa*. The *dog.*"),
    ("sue", "A hundred and fifty pounds, minus the beard!", "*£150*, minus the *beard!*"),
    ("narrator", "Then Alfie said sit. And for the first time ever, Crumbs sat.", "Then *Alfie* said *sit*. And for the *first time ever*, Crumbs *sat.*"),
    ("narrator", "Fund: eight hundred and sixty-two pounds. Happiness: eighty-five out of a hundred. House: sixty-five.", "Fund: *£862*. Happiness: *85/100*. House: *65/100*."),
    ("narrator", "A: pay the café ninety pounds. B: Mum bakes sixty new mince pies tonight. Fifteen pounds, and no sleep. Or C: Dad fixes the café's broken dishwasher instead. Free, if he can.", "*A*: *pay the café* *£90*. *B*: *Mum bakes* *60* new mince pies tonight. *£15*, and *no sleep*. Or *C*: *Dad fixes* the café's broken *dishwasher* instead. *Free*, if he *can*."),
    ("sue", "Pick B! Fifteen pounds beats ninety. It's maths!", "Pick *B!* *£15* beats *£90*. It's *maths!*"),
    ("dave", "Pick C! A dishwasher's basically a washing machine!", "Pick *C!* A *dishwasher's* basically a *washing machine!*"),
    ("ellie", "Dad. You said that about the boiler.", "Dad. You said that about the *boiler.*"),
    ("alfie", "Pick A! Sixty mince pies at home, with Crumbs? No way!", "Pick *A!* *60 mince pies* at home, with *Crumbs?* *No way!*"),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day twenty-five, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 25*, tomorrow."),
]

V = Video(
    "pennys-ep24", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
    holds={6: 0.5, 10: 1.1},
)


OUT = P.OUT
ROO = (176, 112, 64)          # kangaroo costume brown
ROO_IN = (236, 176, 150)
SILVER = (196, 202, 212)
GOLD = (255, 200, 60)
SNOW = (246, 249, 253)
SANTA_R = (204, 44, 56)
ANTLER = (150, 100, 56)
COTTON = (250, 250, 252)
COTTON_S = (222, 226, 236)
PASTRY, PASTRY_L = (214, 160, 90), (236, 196, 128)
FILLING = (112, 52, 46)
KIDS = [((230, 90, 90), (255, 220, 90)), ((90, 150, 230), (240, 240, 250)), ((250, 180, 60), (120, 90, 200)),
        ((120, 200, 140), (255, 120, 160)), ((200, 110, 220), (255, 230, 120))]
BULBS = [RED, YEL, GREEN, (90, 150, 220), (255, 120, 160)]

OPTIONS = [("A", "Pay the café", "-£90, SORTED"),
           ("B", "Mum bakes 60 tonight", "-£15, AND NO SLEEP"),
           ("C", "Dad fixes the dishwasher", "FREE IF HE CAN. IF NOT, -£90")]
MINI = [("A", "PAY THE CAFÉ", "-£90"),
        ("B", "MUM BAKES 60", "-£15, NO SLEEP"),
        ("C", "DAD FIXES THE DISHWASHER", "FREE, IF HE CAN")]
LAST = [("A", "NEW BEARD", "-£15"),
        ("B", "COTTON WOOL", "FREE"),
        ("C", "CRUMBS AS REINDEER", "+£50")]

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

def hat_at(p, hx, hy, hr, col, bob_c, w_k=1.1):
    w = hr * w_k
    p.d.chord([(hx - w - 5) * S, (hy - hr * 1.18 - 5) * S, (hx + w + 5) * S, (hy + hr * .2 + 5) * S], 180, 360, fill=OUT)
    p.d.chord([(hx - w) * S, (hy - hr * 1.18) * S, (hx + w) * S, (hy + hr * .2) * S], 180, 360, fill=col)
    for k in range(5):   # knit ribs
        xx = hx - w * .6 + k * w * .3
        p.line([(xx, hy - hr * .5), (xx, hy - hr * .78)], shade(col, .8), max(2, int(hr * .05)))
    p.rr([hx - w - 6, hy - hr * .5 - 4, hx + w + 6, hy - hr * .18 + 4], hr * .18, fill=OUT)
    p.rr([hx - w - 2, hy - hr * .5, hx + w + 2, hy - hr * .18], hr * .15, fill=bob_c)
    P.ocircle(p, hx, hy - hr * 1.2, hr * .26, bob_c, ow=4, shaded=False)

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

def antler_tip(hx, hy, s, sx=-1):
    return hx + sx * 130 * s, hy - 190 * s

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

def kanga_deer(p, x, yf, s, t, hop=0.0, antler_k=1.0, mood="happy", alarm=0.0):
    """Crumbs the kanga-deer: kangaroo costume plus reindeer antlers."""
    y = yf - hop
    antlers(p, x - 110 * s, y - 190 * s, s, antler_k)
    return kanga_crumbs(p, x, yf, s, t, hop, 1.0, mood, alarm)

def santa_hat(p, x, y, s=1.0):
    pts = [(x - 56 * s, y + 24 * s), (x + 6 * s, y - 66 * s), (x + 66 * s, y - 40 * s), (x + 56 * s, y + 24 * s)]
    p.poly([(px + (6 if px > x else -6), py + (-6 if py < y else 4)) for px, py in pts], OUT)
    p.poly(pts, (214, 50, 60))
    p.rr([x - 72 * s, y + 12 * s, x + 72 * s, y + 46 * s], 16 * s, fill=OUT)
    p.rr([x - 68 * s, y + 16 * s, x + 68 * s, y + 42 * s], 13 * s, fill=WHITE)
    p.circle(x + 66 * s, y - 40 * s, 22 * s, fill=OUT)
    p.circle(x + 66 * s, y - 40 * s, 18 * s, fill=WHITE)

def santa_dave(p, x, yf, s, mood, t, talk=0.0, wave=0.0, beard=1.0, length=1.0, hold=None):
    """Dave in the Santa suit with the party shop's beard. beard: 0..1 pops it on; length: 1 = chest,
    2.4 = down to his knees (the party shop's last beard is a giant one)."""
    top = P._body(p, x, yf, s, SANTA_R, SANTA_R, 250 * s, 240 * s, 150 * s, wave=wave, t=t, shoe=(34, 30, 34), hold=hold)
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
        k = eback(clamp(beard))
        big = clamp((length - 1) / 1.4)
        bw = hr * 1.04 * (1 + 0.14 * big) * k
        sway = math.sin(t * 2.6) * 8 * s * big
        b0, b1 = hy + hr * .05, hy + hr * (0.05 + 1.75 * length * k)
        p.rr([x - bw - 5 + sway, b0 - 5, x + bw + 5 + sway, b1 + 5], bw * .95, fill=OUT)
        p.rr([x - bw + sway, b0, x + bw + sway, b1], bw * .9, fill=WHITE)
        # curls down the sides and along the bottom
        n = 3 + int(5 * big)
        for j in range(n):
            yy = lerp(b0 + hr * .9, b1 - hr * .3, j / max(1, n - 1))
            for sx in (-1, 1):
                p.circle(x + sway + sx * bw * .78, yy, hr * .16, fill=(234, 234, 240))
        for j in range(5):
            p.circle(x + sway - bw * .62 + j * bw * .31, b1 - hr * .18, hr * .19, fill=(234, 234, 240))
        if big > 0.3:
            for j in range(3):
                p.arc([x + sway - bw * .5, b0 + hr * (1.2 + j * 1.1), x + sway + bw * .5, b0 + hr * (1.7 + j * 1.1)], 20, 160, COTTON_S, max(3, hr * .05))
    P._head(p, x, hy, hr, mood, t, 0.3, ears=False, iris=(80, 110, 150), talk=talk)
    p.rr([x - hr * .4 - 3, hy + hr * .22 - 3, x + hr * .4 + 3, hy + hr * .38 + 3], hr * .1, fill=OUT)
    p.rr([x - hr * .4, hy + hr * .22, x + hr * .4, hy + hr * .38], hr * .08, fill=(110, 75, 50))   # his real moustache
    santa_hat(p, x, hy - hr * .9, hr / 70)
    return x, hy, hr

def present(p, cx, cy, w, h, col, rib=YEL):
    p.rr([cx - w / 2 - 4, cy - h / 2 - 4, cx + w / 2 + 4, cy + h / 2 + 4], 7, fill=OUT)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 5, fill=col)
    p.rect([cx - w * .09, cy - h / 2, cx + w * .09, cy + h / 2], fill=rib)
    p.rect([cx - w / 2, cy - h * .09, cx + w / 2, cy + h * .09], fill=rib)

def kid2(p, x, yf, s, t, coat, hat_c, mood="grin", wave=0.0, seed=0.0):
    """A neighbour's kid in a puffy coat and bobble hat."""
    top = P._body(p, x, yf, s, coat, (60, 70, 100), 140 * s, 130 * s, 100 * s, wave=wave, t=t, shoe=(70, 60, 60))
    p.rr([x - 56 * s, top + 4 * s, x + 56 * s, top + 24 * s], 10 * s, fill=hat_c)   # scarf
    hr = 62 * s
    hy = top - hr * .82 + math.sin(t * 2.2 + seed) * 3 * s
    P._head(p, x, hy, hr, mood, t, seed)
    hat_at(p, x, hy - hr * .15, hr, hat_c, WHITE, 1.1)
    return hy, hr

def mince_pie(p, x, y, s=1.0):
    p.ell([x - 44 * s - 4, y - 14 * s - 4, x + 44 * s + 4, y + 26 * s + 4], fill=OUT)
    p.ell([x - 44 * s, y - 14 * s, x + 44 * s, y + 26 * s], fill=PASTRY)
    p.ell([x - 34 * s, y - 20 * s, x + 34 * s, y + 10 * s], fill=PASTRY_L)
    sparkle(p, x, y - 6 * s, 12 * s, fill=(250, 240, 220))

def squashed_pie(p, x, y, s=1.0, seed=0):
    """A flattened mince pie: wide, thin, with filling squeezed out."""
    w = 56 * s * (1 + 0.15 * math.sin(seed * 2.3))
    p.ell([x - w - 4, y - 12 * s - 4, x + w + 4, y + 12 * s + 4], fill=OUT)
    p.ell([x - w, y - 12 * s, x + w, y + 12 * s], fill=PASTRY)
    for j in range(3):
        fx = x + (j - 1) * w * .55 + 6 * math.sin(seed + j)
        p.ell([fx - 14 * s, y - 6 * s, fx + 14 * s, y + 8 * s], fill=FILLING)
    p.ell([x - w * .7, y - 12 * s, x + w * .3, y - 2 * s], fill=PASTRY_L)

def rec_badge(p, x, y, t):
    p.rr([x - 62, y - 24, x + 62, y + 24], 24, fill=(30, 30, 36))
    if (t * 2) % 1 < 0.6:
        p.circle(x - 34, y, 10, fill=RED)
    p.text((x + 12, y + 1), "REC", f2("dm", 28), WHITE)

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

# ==== DAY 24 ====
CREAM = (236, 220, 190)
PANEL = (168, 118, 80)
TILE, TILE_L = (196, 112, 78), (210, 128, 92)

def string_lights(p, t, y=318, x0=0, x1=1080, n=4):
    anchors = [lerp(x0, x1, i / n) for i in range(n + 1)]
    for a0, a1 in zip(anchors, anchors[1:]):
        pts = [(lerp(a0, a1, u / 12), y + 30 * math.sin(math.pi * u / 12)) for u in range(13)]
        p.line(pts, (60, 60, 64), 3)
        for j in range(1, 12, 2):
            bx, by = pts[j]
            on = (math.sin(t * 4 + j * 1.7 + a0) > -0.4)
            col = BULBS[(j + int(a0) // 200) % len(BULBS)]
            p.circle(bx, by + 8, 9, fill=OUT)
            p.circle(bx, by + 8, 7, fill=col if on else shade(col, .45))

def floor_tiles(p, y0=900):
    p.rect([0, y0, 1080, 1170], fill=TILE)
    for k, yy in enumerate(range(y0, 1170, 70)):
        p.line([(0, yy), (1080, yy)], shade(TILE, .85), 3)
        off = 0 if k % 2 == 0 else 60
        for xx in range(-120 + off, 1080, 120):
            p.line([(xx, yy), (xx, min(1170, yy + 70))], shade(TILE, .85), 3)
            p.rect([xx + 8, yy + 8, xx + 40, yy + 16], fill=TILE_L)

def potted_plant(p, x, yb, s=1.0, t=0.0):
    P.orr(p, [x - 50 * s, yb - 90 * s, x + 50 * s, yb], 12 * s, (190, 100, 70), ow=4)
    p.rect([x - 56 * s, yb - 96 * s, x + 56 * s, yb - 76 * s], fill=(170, 86, 60))
    for j in range(7):
        a = math.radians(-160 + j * 23) + 0.04 * math.sin(t * 1.5 + j)
        tip = (x + math.cos(a) * 150 * s, yb - 90 * s + math.sin(a) * 170 * s)
        p.line([(x, yb - 90 * s), tip], (54, 120, 70), max(3, int(10 * s)))
        p.ell([tip[0] - 26 * s, tip[1] - 14 * s, tip[0] + 26 * s, tip[1] + 14 * s], fill=(70, 150, 84) if j % 2 else (60, 134, 76))

def cafe(p, t):
    """The garden centre café: cream wall, wood panelling, a chalkboard menu, a snowy window, fairy lights."""
    p.rect([0, 300, 1080, 900], fill=CREAM)
    with p.flat():
        for i in range(5):
            p.circle(560, 560, 520 - i * 80, fill=tint(CREAM, 0.05 + i * 0.03))
    p.rect([0, 0, 1080, 299], fill=(0, 0, 0, 0))
    p.rect([0, 760, 1080, 900], fill=PANEL)
    for xx in range(0, 1080, 60):
        p.line([(xx, 766), (xx, 900)], shade(PANEL, .85), 3)
    p.rect([0, 752, 1080, 766], fill=(236, 230, 216))
    # chalkboard menu
    p.rr([70, 360, 370, 620], 12, fill=(120, 86, 60))
    p.rect([84, 374, 356, 606], fill=(46, 58, 52))
    p.text((220, 410), "CAFÉ", f2("anton", 46), WHITE)
    p.text((220, 470), "MINCE PIES £1.50", f2("dm", 26), YEL)
    p.text((220, 515), "TEA £2 · CAKE £3", f2("dm", 24), WHITE)
    p.text((220, 565), "NO DOGS ON TABLES", f2("dm", 20), (255, 160, 170))
    # snowy window with the garden centre's car park
    p.rr([700, 372, 1000, 640], 10, fill=OUT)
    p.rect([710, 382, 990, 630], fill=(170, 200, 230))
    p.rect([710, 560, 990, 630], fill=SNOW)
    for j, x in enumerate((760, 860, 950)):
        p.poly([(x - 34, 570), (x, 480 - j * 10), (x + 34, 570)], (60, 120, 80))
        p.poly([(x - 22, 520), (x, 480 - j * 10), (x + 22, 520)], SNOW)
    p.rect([846, 382, 854, 630], fill=(236, 230, 216)); p.rect([710, 502, 990, 510], fill=(236, 230, 216))
    for j in range(8):
        sx = 720 + ((j * 97 + t * 30) % 260)
        sy = 390 + ((j * 53 + t * 60) % 230)
        p.circle(sx, sy, 4, fill=WHITE)
    string_lights(p, t, y=318)
    floor_tiles(p, 900)

# ---- the sit: Crumbs jumps onto the mince-pie table and, for the first time ever, sits ----
TABLE = (470, 960, 860, 990)
CRUMBS_SIT = (650, 986)
CRUMBS_TAKEOFF = (400, 1150)
SIT_S = 0.68
PYRAMID = [(665 + (j - (5 - r) / 2) * 46, 946 - r * 22) for r in range(6) for j in range(6 - r)]
FLY = [(-560, -900), (-300, -1150), (380, -1050), (620, -820), (160, -1300), (-140, -1350), (820, -560), (-760, -520)]
G = 2600

def table(p):
    x0, y0, x1, y1 = TABLE
    for lx in (x0 + 24, x1 - 44):
        P.orr(p, [lx, y1, lx + 20, 1150], 4, shade(PANEL, .8), ow=4)
    P.orr(p, [x0, y0, x1, y1], 8, PANEL, ow=5, shade_side="r")
    p.ell([x0 + 30, y0 - 18, x1 - 30, y0 + 8], fill=WHITE)              # the cake board
    p.rr([x0 + 60, y0 + 34, x0 + 160, y0 + 80], 8, fill=WHITE, outline=OUT, width=3)
    p.text((x0 + 110, y0 + 57), "£1.50", f2("dm", 24), INK)

def crumbs_jump(t, T_imp):
    """Crumbs' position (x, feet y, hop) for the jump that ends sitting on the pies at T_imp."""
    u = prog(t, T_imp - 0.8, T_imp)
    if t < T_imp - 0.8:
        return CRUMBS_TAKEOFF[0], CRUMBS_TAKEOFF[1], hop_y(t, 30, 6.0)
    if u < 1:
        x = lerp(CRUMBS_TAKEOFF[0], CRUMBS_SIT[0], u)
        y = lerp(CRUMBS_TAKEOFF[1], CRUMBS_SIT[1], u) - 430 * math.sin(math.pi * u)
        return x, y, 0.0
    q = t - T_imp
    bounce = 14 * math.exp(-q * 6) * abs(math.cos(q * 18))
    return CRUMBS_SIT[0], CRUMBS_SIT[1] - bounce, 0.0

def pastry_burst(p, t, t0, x, y):
    q = t - t0
    if q <= 0 or q > 1.4: return
    for j in range(16):
        a = -math.pi * (0.1 + 0.8 * j / 15)
        d = 260 * eo(clamp(q / 0.5)) * (0.6 + 0.4 * ((j * 7) % 5) / 4)
        r = (6 + (j % 3) * 3) * (1 - clamp(q / 1.4))
        if r < 1: continue
        p.circle(x + math.cos(a) * d, y + math.sin(a) * d * .7 + 220 * q * q, r, fill=PASTRY_L if j % 2 else PASTRY)

def pie_scene(p, t, T_imp, sit_mood="grin"):
    """Table, mince pies and Crumbs: the jump, the sit, the flying pies. Returns Crumbs' head (hx, hy)."""
    table(p)
    hit = t >= T_imp
    if not hit:
        for (px, py) in PYRAMID:
            mince_pie(p, px, py, 0.5)
    else:
        for j, px in enumerate((520, 580, 720, 790)):
            squashed_pie(p, px, 972, 0.7, j)
    x, y, hop = crumbs_jump(t, T_imp)
    flying = T_imp - 0.8 <= t < T_imp
    mood = "shock" if flying else ("grin" if hit else "happy")
    if hit:
        mood = sit_mood
    hx, hy = kanga_deer(p, x, y, SIT_S, t, hop=hop, mood=mood)
    if hit:
        for j, px in enumerate((560, 620, 690, 750)):    # squashed pies in front of his paws
            squashed_pie(p, px, 990, 0.62, j + 4)
        q = t - T_imp
        for j, (vx, vy) in enumerate(FLY):
            ql = (-vy + math.sqrt(vy * vy + 2 * G * 170)) / G
            qq = min(q, ql)
            fx, fy = CRUMBS_SIT[0] + vx * qq, 960 + vy * qq + 0.5 * G * qq * qq
            if fx < -60 or fx > 1140: continue
            if q < ql:
                mince_pie(p, fx, fy, 0.45)
            else:
                squashed_pie(p, fx, 1130, 0.5, j)
        pastry_burst(p, t, T_imp, CRUMBS_SIT[0] - 20, 960)
        if q > 0.55:   # one pie landed on his antler
            ax, ay = antler_tip(hx, hy, SIT_S)
            mince_pie(p, ax + 6, ay - 6 - 10 * math.exp(-(q - 0.55) * 8), 0.42)
    return hx, hy

# ---- the grotto ----
def grotto_bg(p, t):
    p.rect([0, 300, 1080, 900], fill=(56, 92, 74))
    with p.flat():
        for i in range(5):
            p.circle(330, 620, 520 - i * 80, fill=tint((56, 92, 74), 0.05 + i * 0.035))
    p.rect([0, 0, 1080, 299], fill=(0, 0, 0, 0))
    # Christmas trees for sale along the back
    for j, x in enumerate((640, 760, 880, 1000)):
        yb = 900 - (j % 2) * 20
        for k in range(3):
            w = 90 - k * 22
            p.poly([(x - w - 4, yb - 60 - k * 70 + 4), (x, yb - 200 - k * 70 - 4), (x + w + 4, yb - 60 - k * 70 + 4)], OUT)
            p.poly([(x - w, yb - 60 - k * 70), (x, yb - 200 - k * 70), (x + w, yb - 60 - k * 70)], (54, 128, 74) if k % 2 else (64, 146, 84))
        p.rect([x - 10, yb - 60, x + 10, yb], fill=(110, 76, 50))
        for k in range(4):
            on = math.sin(t * 3 + j + k) > 0
            p.circle(x - 40 + k * 26, yb - 100 - (k % 2) * 60, 6, fill=BULBS[(j + k) % 5] if on else shade(BULBS[(j + k) % 5], .5))
    # the grotto hut: logs, a snowy roof, a warm doorway
    x0, x1, y0, y1 = 60, 470, 560, 900
    p.rect([x0, y0, x1, y1], fill=(120, 80, 52))
    for k, yy in enumerate(range(y0, y1, 34)):
        p.rr([x0, yy, x1, yy + 30], 14, fill=(140, 96, 62) if k % 2 else (128, 86, 56))
        p.circle(x0 + 8, yy + 15, 12, fill=(196, 150, 104))
        p.circle(x1 - 8, yy + 15, 12, fill=(196, 150, 104))
    p.poly([(x0 - 40, y0 + 4), (265, 410), (x1 + 40, y0 + 4)], OUT)
    p.poly([(x0 - 30, y0), (265, 420), (x1 + 30, y0)], (150, 60, 50))
    p.poly([(x0 - 30, y0), (265, 420), (x1 + 30, y0), (x1 + 10, y0 + 20), (265, 448), (x0 - 10, y0 + 20)], SNOW)
    p.rr([170, 640, 360, 900], 90, fill=OUT)
    p.rr([180, 650, 350, 900], 84, fill=(255, 206, 120))
    p.rr([150, 488, 380, 548], 10, fill=OUT)
    p.rr([156, 494, 374, 542], 8, fill=(240, 226, 190))
    p.text((265, 518), "SANTA'S GROTTO", f2("anton", 32), (150, 40, 50))
    string_lights(p, t, y=318)
    floor_tiles(p, 900)

def camera_flash(p, t, t0, x, y):
    q = prog(t, t0, t0 + 0.35)
    if q <= 0 or q >= 1: return
    r = 40 + 120 * q
    with p.flat():
        p.circle(x, y, r, fill=mix(WHITE, (255, 250, 220), q))
    sparkle(p, x, y, 70 * (1 - q), fill=WHITE)

# ---- the options ----
def dishwasher(p, x, y, s=1.0, t=0.0):
    """The café's broken dishwasher: a steel box, a drop-down door, ERR flashing."""
    w, h = 130 * s, 150 * s
    P.orr(p, [x - w / 2, y - h / 2, x + w / 2, y + h / 2], 10 * s, SILVER, ow=4)
    p.rect([x - w / 2 + 6 * s, y - h / 2 + 6 * s, x + w / 2 - 6 * s, y - h / 2 + 34 * s], fill=(150, 156, 168))
    p.rr([x - 30 * s, y - h / 2 + 10 * s, x + 30 * s, y - h / 2 + 30 * s], 4 * s, fill=(30, 30, 36))
    if (t * 2) % 1 < 0.6:
        p.text((x, y - h / 2 + 21 * s), "ERR", f2("dm", max(8, int(16 * s))), RED)
    p.rr([x - 40 * s, y - h / 2 + 44 * s, x + 40 * s, y - h / 2 + 56 * s], 5 * s, fill=(110, 116, 128))
    for j in range(3):
        p.line([(x - w / 2 + 16 * s, y + j * 22 * s), (x + w / 2 - 16 * s, y + j * 22 * s)], (176, 182, 194), max(2, int(3 * s)))

def receipt(p, x, y, s=1.0):
    w, h = 110 * s, 150 * s
    pts = [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2)]
    for j in range(6):
        pts.append((x + w / 2 - (j + .5) * w / 6, y + h / 2 - (10 * s if j % 2 == 0 else 0)))
    pts.append((x - w / 2, y + h / 2))
    p.poly([(px + (4 if px > x else -4), py + (4 if py > y else -4)) for px, py in pts], OUT)
    p.poly(pts, WHITE)
    p.text((x, y - h / 2 + 24 * s), "CAFÉ", f2("anton", max(8, int(24 * s))), INK)
    p.text((x, y - 4 * s), "60 PIES", f2("dm", max(8, int(18 * s))), INK)
    p.text((x, y + 34 * s), "£90", f2("anton", max(8, int(32 * s))), RED)

def option_icon(p, L_, x, y, s, t):
    if L_ == "A":
        receipt(p, x, y, 0.85 * s)
    elif L_ == "B":
        mince_pie(p, x - 18 * s, y + 20 * s, 0.75 * s)
        P.oline(p, (x - 70 * s, y - 30 * s), (x + 70 * s, y - 60 * s), (220, 180, 130), 18 * s, ow=4)   # rolling pin
        pill(p, x + 40 * s, y + 66 * s, "-£15", 1.0, bg=RED, fg=WHITE, size=int(22 * s))
    else:
        dishwasher(p, x, y + 6 * s, 0.7 * s, t)
        pill(p, x, y - 62 * s, "FREE?", 1.0, bg=GREEN, fg=INK, size=int(22 * s))

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    pill(p, 790, 192, "£138 TO GO · CAFÉ BILL £90", 1.0, bg=RED, fg=WHITE, size=24)

# ---------------- timings ----------------
def T():
    return dict(
        just=at(0, "just"), sat0=at(0, "sat"), sixty=at(0, "sixty"),
        sit1=at(1, "sit"), there=at(1, "Not there"),
        cafe2=at(2, "café"), ninety=at(2, "ninety"),
        pick=at(3, "You pick"), follow=at(3, "Follow") - 0.15,
        wrote=at(4, "wrote"), aplus=at(4, "Eh plus"), plusc=at(4, "plus C"), both=at(4, "both"),
        last5=at(5, "last beard"), fifteen5=at(5, "fifteen"),
        knees=at(6, "knees"),
        grotto=at(7, "grotto"), loved=at(7, "loved"), reindeer=at(7, "reindeer"), behaved=at(7, "behaved"),
        photo8=at(8, "photo"), dog8=at(8, "dog"), santa8=at(8, "Not Santa"), dog8b=at(8, "The dog."),
        hundred9=at(9, "hundred"), minus9=at(9, "minus"), beard9=at(9, "beard"),
        said10=at(10, "said sit"), first10=at(10, "first time"), sat10=at(10, "sat."),
        pickb=at(13, "Pick B"), fifteen13=at(13, "Fifteen"), maths=at(13, "maths"),
        pickc=at(14, "Pick C"), dish14=at(14, "dishwasher"), wash14=at(14, "washing machine"),
        dad15=at(15, "Dad."), boiler15=at(15, "boiler"),
        picka=at(16, "Pick A"), sixty16=at(16, "Sixty"), crumbs16=at(16, "Crumbs"), noway=at(16, "No way"),
    )

T_HOOK = 0.45          # Crumbs lands on the pies in the cold open

@V.sounds
def sounds(L):
    tm = T()
    out = [(0.05, "whoosh"), (T_HOOK, "thud"), (T_HOOK + 0.04, "pop"), (T_HOOK + 0.12, "pop"), (T_HOOK + 0.22, "pop"),
           (T_HOOK + 0.6, "boing"), (tm["sixty"], "pop")]
    out += [(tm["sit1"], "ding"), (tm["there"], "boing"), (tm["cafe2"], "pop"), (tm["ninety"], "cash")]
    out += [(tm["pick"], "pop"), (L(3)[0] + 0.15, "pop"), (L(3)[0] + 0.3, "pop"), (L(3)[0] + 0.45, "pop"), (tm["follow"], "ding")]
    out += [(tm["wrote"], "pop"), (tm["aplus"], "ding"), (tm["plusc"], "ding"), (tm["both"], "cash")]
    out += [(tm["last5"], "boing"), (tm["fifteen5"], "pop"), (L(6)[0] + 0.05, "whoosh"), (tm["knees"], "boing")]
    out += [(tm["grotto"], "ding"), (tm["loved"], "pop"), (tm["reindeer"], "pop"), (tm["behaved"], "ding")]
    out += [(tm["photo8"], "pop"), (tm["santa8"], "thud"), (tm["dog8b"], "pop")]
    out += [(tm["hundred9"], "cash"), (tm["minus9"], "pop"), (tm["beard9"], "ding")]
    out += [(tm["said10"], "ding"), (tm["sat10"] - 0.8, "whoosh"), (tm["sat10"], "thud"), (tm["sat10"] + 0.06, "pop"),
            (tm["sat10"] + 0.15, "pop"), (tm["sat10"] + 0.6, "boing"), (tm["sat10"] + 0.9, "pop")]
    out += [(at(11, "Fund"), "ding"), (at(11, "Happiness") + 0.6, "pop"), (at(11, "House"), "pop")]
    out += [(L(12)[0] + 0.05, "pop"), (at(12, "B:"), "pop"), (at(12, "Or C"), "pop"), (at(12, "if he can"), "boing")]
    out += [(L(13)[0] + 0.05, "ding"), (tm["maths"], "pop"), (L(14)[0] + 0.05, "ding"), (tm["dish14"], "pop"),
            (tm["boiler15"], "boing"), (L(16)[0] + 0.05, "ding"), (tm["crumbs16"], "boing")]
    out += [(L(17)[0] + 0.1, "pop"), (at(17, "or Crumbs"), "boing"), (at(17, "Day twenty"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0, 3)
def hook(p, t, L):
    """Cold open on the problem, already moving: Crumbs lands, sitting, on the café's mince pies."""
    tm = T()
    a1, e1 = L(1); a2, e2 = L(2); a3, e3 = L(3)
    cafe(p, t)
    yf = 1150
    # Alfie, pointing: he said sit
    ax, as_ = 190, .82
    amood = "shock" if t < a1 else ("angry" if t < e1 + 0.2 else "worried")
    P.alfie(p, ax, yf, as_, amood, t, wave=1, talk=V.talk(t, "alfie"))
    hx, hy = pie_scene(p, t, T_HOOK)
    # Sue, phone in hand: the café's bill
    sx, ss = 915, .78
    P.sue(p, sx, yf, ss, "shock" if t < a2 else ("worried" if t > e2 + 0.2 else "shock"), t, hold="phone",
          wave=1 if a2 < t < e2 else 0, talk=V.talk(t, "sue"))
    # labels
    if T_HOOK + 0.15 < t < a1:
        pill(p, 540, 640, "CRUMBS SAT IN THE MINCE PIES!", prog(t, T_HOOK + 0.15, T_HOOK + 0.4), bg=RED, fg=WHITE, size=40)
    elif a1 <= t < a2 - 0.1:
        pill(p, 540, 640, "HIS FIRST SIT. EVER.", prog(t, tm["sit1"] - 0.2, tm["sit1"] + 0.1), bg=YEL, size=44)
    if a2 - 0.1 < t < a3 + 0.3:
        pill(p, 540, 640, "60 SQUASHED × £1.50 = £90", prog(t, tm["ninety"] - 0.3, tm["ninety"]) * (1 - prog(t, a3, a3 + 0.3)),
             bg=WHITE, fg=RED, size=44)
    fol = t >= tm["follow"]
    if t > a3 - 0.15:
        choice_rows(p, t, [a3 - 0.15, a3, a3 + 0.15, a3 + 0.3], "FOLLOW SO YOU NEVER MISS A VOTE" if fol else "YOU PICK WHAT HAPPENS",
                    hdr_bg=YEL if fol else (20, 30, 50), hdr_fg=INK if fol else YEL, size=44 if fol else 50)

@V.scene(4)
def result(p, t, L):
    """One comment: 'A+C'. Crumbs hopped onto C; the comment added A. So, both."""
    tm = T()
    a4, e4 = L(4)
    p.text((540, 362), "ONE COMMENT...", f2("anton", 80), YEL)
    # the comment bubble
    k = eback(prog(t, tm["wrote"] - 0.1, tm["wrote"] + 0.25))
    if k > 0:
        w, h = 300 * k, 140 * k
        p.rr([540 - w / 2, 520 - h / 2, 540 + w / 2, 520 + h / 2], 40 * k, fill=WHITE, shadow=True)
        p.poly([(470, 520 + h / 2 - 2), (430, 520 + h / 2 + 40 * k), (510, 520 + h / 2 - 2)], WHITE)
        if k > 0.9:
            p.text((540, 524), "A+C", f2("anton", 110), INK)
    # yesterday's three options; A and C get ticks, B stays grey
    times = [None, a4 + 0.2, a4 + 0.35, a4 + 0.5]
    for i, (L_, title, eff) in enumerate(LAST):
        q = eback(prog(t, times[i + 1], times[i + 1] + 0.3))
        if q <= 0: continue
        y = 640 + i * 100
        on = (L_ == "A" and t > tm["aplus"]) or (L_ == "C" and t > tm["plusc"])
        col = P.OPT_COLS[L_] if (on or L_ != "B") else (110, 116, 128)
        if L_ != "B" and not on:
            col = mix(P.OPT_COLS[L_], (60, 70, 90), 0.5)
        p.rr([540 - 450 * q, y, 540 + 450 * q, y + 86], 28, fill=col, shadow=True)
        if q > 0.9:
            p.circle(140, y + 43, 32, fill=WHITE)
            p.text((140, y + 45), L_, f2("anton", 46), INK)
            p.text((192, y + 43), title, f2("anton", 40), INK, anchor="lm")
            p.text((900, y + 43), eff, f2("dm", 28), (40, 40, 50), anchor="rm")
            if on:
                tick(p, 948, y + 43, 30, prog(t, tm["aplus"] if L_ == "A" else tm["plusc"], (tm["aplus"] if L_ == "A" else tm["plusc"]) + 0.25))
    # Crumbs, hopping beside the comment (he picked C)
    kanga_deer(p, 250, 600, 0.3, t, hop=hop_y(t, 26 if t > tm["plusc"] - 0.2 else 6, 6.0), mood="grin")
    if t > tm["both"] - 0.1:
        pill(p, 540, 1000, "CRUMBS PICKED C. YOU ADDED A. SO, BOTH!", prog(t, tm["both"] - 0.1, tm["both"] + 0.2), bg=YEL, size=30)
        for j, (sx_, sy_) in enumerate([(840, 450), (930, 540), (760, 590), (120, 450)]):
            sparkle(p, sx_, sy_, 14 + 6 * math.sin(t * 5 + j * 1.7), fill=YEL)
    if t > tm["both"] + 0.4:
        pill(p, 540, 1100, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, tm["both"] + 0.4, tm["both"] + 0.7), bg=WHITE, size=28)

@V.scene(5, 6)
def beard(p, t, L):
    """The party shop's last beard: £15, and it goes down to Dave's knees."""
    tm = T()
    a5, e5 = L(5); a6, e6 = L(6)
    P.living_room(p, t, jar_level=FUND_BEFORE / 1000)
    yf = 1150
    dx, ds = 380, .86
    pop_k = prog(t, tm["last5"] - 0.2, tm["last5"] + 0.15)
    length = 1.0 + 1.4 * eback(prog(t, a6 - 0.3, tm["knees"] + 0.1))
    dmood = "happy" if t < a6 - 0.3 else ("shock" if t < tm["knees"] else "grin")
    santa_dave(p, dx, yf, ds, dmood, t, talk=V.talk(t, "dave"), wave=1 if t > a6 else 0, beard=pop_k, length=length)
    # Ellie films it
    ex, es = 810, .74
    P.ellie(p, ex, yf, es, "grin", t, hold="phone")
    lh = left_hand(ex, yf, es, t, ELLIE_DIMS)
    rec_badge(p, lh[0], lh[1] - 110, t)
    # labels
    pill(p, 540, 340, "THE PARTY SHOP'S LAST BEARD", prog(t, tm["last5"] - 0.1, tm["last5"] + 0.2), bg=WHITE, size=40)
    if t > tm["fifteen5"]:
        P.money_pop(p, t, tm["fifteen5"], "-£15", x=700, y=640, colour=RED)
    if t > tm["knees"] - 0.1:
        pill(p, 540, 436, "BEARD LENGTH: KNEES", prog(t, tm["knees"] - 0.1, tm["knees"] + 0.2), bg=YEL, size=40)
        pill(p, 585, yf - 70 * ds, "KNEES!", prog(t, tm["knees"], tm["knees"] + 0.25), bg=YEL, size=30)

@V.scene(7, 9)
def grotto(p, t, L):
    """The garden centre grotto: every kid wants a photo with the reindeer. He behaves all day. +£150."""
    tm = T()
    a7, e7 = L(7); a8, e8 = L(8); a9, e9 = L(9)
    grotto_bg(p, t)
    yf = 1150
    # Santa Dad by the grotto door
    dx, ds = 200, .64
    dmood = "grin" if t < tm["santa8"] else ("worried" if t < a9 else "grin")
    santa_dave(p, dx, yf, ds, dmood, t, wave=1 if t < tm["santa8"] else 0, beard=1.0, length=2.4)
    # the queue (at the back), then the kid having a photo with the reindeer
    for i, (qx, qy) in enumerate(((690, 1080), (760, 1066))):
        coat, hc = KIDS[(i + 2) % 5]
        kid2(p, qx, qy, .38, t, coat, hc, mood="grin", seed=i * .9)
    # each kid in turn: a new coat every 1.4 s, a flash for the photo
    turn = int(max(0, t - a7) / 1.4)
    coat, hc = KIDS[turn % 5]
    kid2(p, 565, yf, .5, t, coat, hc, mood="grin", wave=1, seed=turn)
    crx, crs = 420, .42
    kanga_deer(p, crx, yf, crs, t, hop=hop_y(t, 10, 5.0), mood="happy")
    for j in range(8):
        camera_flash(p, t, a7 + 0.6 + j * 1.4, 500, 840)
    # Ellie and Sue
    ex, es = 815, .6
    P.ellie(p, ex, yf, es, "neutral" if t < a8 else "grin", t, hold="phone", talk=V.talk(t, "ellie"))
    sx, ss = 945, .56
    P.sue(p, sx, yf, ss, "grin", t, hold="phone", wave=1 if a9 < t < e9 + 0.2 else 0, talk=V.talk(t, "sue"))
    # labels
    n = int(clamp(prog(t, a7 + 0.3, e8)) * 50)
    if t < a9 - 0.1:
        pill(p, 540, 340, f"PHOTOS WITH THE REINDEER: {n}", prog(t, tm["reindeer"] - 0.2, tm["reindeer"] + 0.1), bg=WHITE, size=38)
    if tm["behaved"] - 0.1 < t < a8 - 0.1:
        pill(p, 540, 436, "MINCE PIES EATEN: 0", prog(t, tm["behaved"] - 0.1, tm["behaved"] + 0.2), bg=GREEN, size=40)
    elif a8 - 0.1 <= t < a9 - 0.1:
        pill(p, 540, 436, "SANTA: 3 PHOTOS. THE DOG: 50", prog(t, tm["santa8"] - 0.2, tm["santa8"] + 0.1), bg=(200, 170, 255), size=38)
    elif t >= a9 - 0.1:
        pill(p, 540, 340, "GROTTO £100 + REINDEER £50", prog(t, tm["hundred9"] - 0.2, tm["hundred9"] + 0.1), bg=GREEN, size=40)
        P.money_pop(p, t, tm["hundred9"], "+£150", x=700, y=700, colour=GREEN)
        P.money_pop(p, t, tm["minus9"], "-£15", x=900, y=740, colour=RED)
        pill(p, 540, 436, "+£135 FOR THE JAR!", prog(t, tm["beard9"] - 0.1, tm["beard9"] + 0.2), bg=YEL, size=44)

@V.scene(10)
def the_sit(p, t, L):
    """Closing time, in the café: Alfie said sit. For the first time ever, Crumbs sat."""
    tm = T()
    a10, e10 = L(10)
    cafe(p, t)
    yf = 1150
    T_imp = tm["sat10"] + 0.05
    ax, as_ = 190, .82
    P.alfie(p, ax, yf, as_, "grin" if t < T_imp else "shock", t, wave=1 if t > tm["said10"] - 0.2 else 0)
    pie_scene(p, t, T_imp)
    dx, ds = 915, .7
    santa_dave(p, dx, yf, ds, "happy" if t < T_imp else "shock", t, beard=1.0, length=2.4)
    if tm["said10"] - 0.1 < t < T_imp:
        pill(p, 540, 640, "\"CRUMBS, SIT!\"", prog(t, tm["said10"], tm["said10"] + 0.3), bg=WHITE, size=48)
        pill(p, 540, 340, "CLOSING TIME, IN THE CAFÉ", prog(t, a10, a10 + 0.3), bg=(20, 30, 50), fg=YEL, size=40)
    if t >= T_imp:
        pill(p, 540, 340, "FIRST SIT EVER: DAY 24", prog(t, T_imp + 0.1, T_imp + 0.35), bg=YEL, size=46)
        pill(p, 540, 436, "60 SQUASHED × £1.50 = £90", prog(t, T_imp + 0.5, T_imp + 0.75), bg=WHITE, fg=RED, size=40)
        pill(p, 540, 640, "HE DIDN'T EAT ONE (MINCE PIES ARE BAD FOR DOGS)", prog(t, T_imp + 0.8, T_imp + 1.05), bg=GREEN, size=26)

@V.scene(11)
def stats(p, t, L):
    tf = at(11, "Fund") - 0.3
    P.stats_panel(p, t, tf, [("MONEY", 86.2, GREEN, "£862.00"), ("HAPPINESS", 85, YEL, "85/100"), ("HOUSE", 65, ORANGE, "65/100")])
    tu = at(11, "Fund") + 0.4
    pill(p, 540, 990, "+£135 TODAY. BUT THE CAFÉ WANTS £90", prog(t, tu, tu + 0.3), bg=GREEN, fg=INK, size=30)
    th = at(11, "Happiness") + 0.6
    pill(p, 540, 1085, "HAPPINESS +5: THE KIDS LOVED IT", prog(t, th, th + 0.3), bg=YEL, size=30)

@V.scene(12)
def vote(p, t, L):
    a12, e12 = L(12)
    tA, tB, tC = a12, at(12, "B:"), at(12, "Or C")
    top = 306
    k = eback(prog(t, a12 - 0.1, a12 + 0.3))
    if k > 0:
        p.rr([540 - 470 * k, top, 540 + 470 * k, top + 150], 36, fill=(20, 30, 50))
        if k > 0.9:
            p.text((540, top + 75), "60 MINCE PIES: WHAT NOW?", f2("anton", 60), WHITE)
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
    th = at(12, "if he can")
    pill(p, 540, 1112, "THE JAR STILL NEEDS £138", prog(t, th, th + 0.3), bg=RED, fg=WHITE, size=32)

@V.scene(13, 16)
def pitches(p, t, L):
    tm = T()
    a13, e13 = L(13); a14, e14 = L(14); a15, e15 = L(15); a16, e16 = L(16)
    cafe(p, t)
    yf = 1150
    sx, ss = 150, .74
    P.sue(p, sx, yf, ss, "grin", t, hold="phone", wave=1 if a13 < t < e13 + 0.2 else 0, talk=V.talk(t, "sue"))
    dx, ds = 355, .72
    dmood = "grin" if t < a15 else ("worried" if t < e15 + 0.3 else "happy")
    santa_dave(p, dx, yf, ds, dmood, t, talk=V.talk(t, "dave"), wave=1 if a14 < t < e14 + 0.2 else 0, beard=1.0, length=2.4,
               hold="wrench" if t > a14 - 0.2 else None)
    ex, es = 565, .72
    P.ellie(p, ex, yf, es, "grin" if a15 < t < e15 + 0.3 else "neutral", t, hold="phone", talk=V.talk(t, "ellie"))
    ax, as_ = 750, .66
    P.alfie(p, ax, yf, as_, "shock" if a16 < t < e16 else "grin", t, wave=1 if a16 < t < e16 + 0.3 else 0, talk=V.talk(t, "alfie"))
    alarm_t = tm["crumbs16"]
    alarm = prog(t, alarm_t, alarm_t + 0.15)
    kanga_deer(p, 910, yf, .42, t, hop=hop_y(t, 30, 6.0) if a16 < t < alarm_t else 0, mood="happy", alarm=alarm)
    # labels
    if a13 - 0.1 < t < e13 + 0.3:
        pill(p, 200, 340, "TEAM B!", prog(t, a13, a13 + 0.3), bg=P.OPT_COLS["B"], size=48)
        k = eback(prog(t, tm["fifteen13"] - 0.3, tm["fifteen13"]))
        if k > 0:
            p.rr([170, 430, 560 * k + 170 * (1 - k), 600], 18, fill=WHITE, outline=OUT, width=4, shadow=True)
            if k > 0.9:
                p.rr([170, 430, 560, 478], 18, fill=GREEN)
                p.text((365, 455), "MINCE PIE MATHS", f2("dm", 28), INK)
                p.text((200, 515), "BAKE 60", f2("dm", 30), INK, anchor="lm"); p.text((530, 515), "£15", f2("anton", 36), (30, 150, 90), anchor="rm")
                p.text((200, 565), "PAY", f2("dm", 30), INK, anchor="lm"); p.text((530, 565), "£90", f2("anton", 36), RED, anchor="rm")
    if a14 - 0.1 < t < e14 + 0.3:
        pill(p, 380, 340, "TEAM C!", prog(t, a14, a14 + 0.3), bg=P.OPT_COLS["C"], size=48)
        k = eback(prog(t, tm["dish14"] - 0.2, tm["dish14"] + 0.1))
        if k > 0:
            dishwasher(p, 600, 540, 1.05 * k + 0.01, t)
    if a15 - 0.1 < t < e15 + 0.3:
        pill(p, 565, 340, "HE SAID THAT ABOUT THE BOILER", prog(t, tm["boiler15"] - 0.2, tm["boiler15"] + 0.1), bg=(200, 170, 255), size=36)
        pill(p, 565, 436, "(DAY 20. IT WASN'T.)", prog(t, tm["boiler15"] + 0.2, tm["boiler15"] + 0.5), bg=WHITE, size=30)
    if a16 - 0.1 < t:
        pill(p, 760, 340, "TEAM A!", prog(t, a16, a16 + 0.3), bg=P.OPT_COLS["A"], size=48)
        if t > tm["sixty16"]:
            pill(p, 640, 436, "60 MINCE PIES AT HOME + CRUMBS?", prog(t, tm["sixty16"], tm["sixty16"] + 0.3), bg=WHITE, size=32)
        if alarm > 0:
            kb = eback(prog(t, alarm_t, alarm_t + 0.3))
            if kb > 0.05:   # Crumbs dreams of mince pies
                for j, (bx_, by_, br_) in enumerate([(850, 800, 12), (870, 752, 18)]):
                    p.circle(bx_, by_, br_ * kb + 3, fill=OUT); p.circle(bx_, by_, br_ * kb, fill=WHITE)
                p.rr([890 - 110 * kb, 640 - 60 * kb, 890 + 110 * kb, 640 + 60 * kb], 50 * kb, fill=WHITE, outline=OUT, width=4)
            for j in range(3):
                mince_pie(p, 830 + j * 60, 648 - (j % 2) * 26, 0.5 * eback(prog(t, alarm_t + j * 0.1, alarm_t + 0.3 + j * 0.1)) + 0.01)
            p.text((990, yf - 230), "!", f2("anton", 90), RED)

@V.scene(17)
def final(p, t, L):
    a17, _ = L(17)
    cafe(p, t)
    tcr, td = at(17, "or Crumbs") - 0.1, at(17, "Day twenty") - 0.15
    xs, yf2, sc = (165, 360, 555, 750), 1150, 0.7
    P.sue(p, xs[1], yf2, sc, "grin", t, hold="phone")
    santa_dave(p, xs[0], yf2, sc, "grin", t, beard=1.0, length=2.4)
    P.ellie(p, xs[2], yf2, sc * .95, "neutral", t, hold="phone")
    P.alfie(p, xs[3], yf2, sc * .95, "grin", t, wave=1)
    hx, hy = wave_hand(xs[3], yf2, sc * .95, t, ALFIE_DIMS)
    fist(p, (hx, hy), ALFIE_DIMS, sc * .95)
    hop = hop_y(t, 30 if t > tcr else 8, 6.0)
    chx, chy = kanga_deer(p, 920, yf2, 0.4, t, hop=hop)
    ax_, ay_ = antler_tip(chx, chy, 0.4)
    mince_pie(p, ax_ + 4, ay_ - 4, 0.3)
    hdr = "COMMENT A, B OR C!" if t < tcr else ("OR CRUMBS CHOOSES" if t < td else "DAY 25 TOMORROW")
    choice_rows(p, t, [a17 - 0.1, a17, a17 + 0.15, a17 + 0.3], hdr, hdr_bg=WHITE if t < tcr else (RED if t < td else YEL),
                hdr_fg=INK if t >= td or t < tcr else WHITE, top=340)

if __name__ == "__main__":
    V.main()
