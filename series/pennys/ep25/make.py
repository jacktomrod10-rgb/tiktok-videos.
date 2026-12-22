import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P


DAY = 25
FUND_BEFORE = 862.00
FUND = 847.00         # vote B (1-0-0): Mum baked 60 new mince pies overnight for the café (-£15 of ingredients); café bill paid in pies
VOTES = {"A": 0, "B": 1, "C": 0}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "The street just ordered a hundred mince pies.", "The *street* just ordered *100 mince pies.*"),
    ("alfie", "And Mum's asleep in the flour!", "And *Mum's asleep* in the *flour!*"),
    ("dave", "A hundred pies? We've got one oven!", "*100 pies?* We've got *one oven!*"),
    ("narrator", "You pick what happens. Follow, so you never miss a vote.", "*You* pick what happens. *Follow*, so you never miss a *vote*."),
    ("narrator", "But first: you voted B. Mum baked all night!", "But first: you voted *B*. *Mum baked* all *night!*"),
    ("narrator", "Sixty pies, one oven, and one dog, watching every tray.", "*60 pies*, *one oven*, and *one dog*, watching every *tray.*"),
    ("alfie", "Crumbs, sit!", "*Crumbs, sit!*"),
    ("narrator", "And he sat. All night. He didn't eat a single one.", "And he *sat*. *All night*. He didn't eat a *single one.*"),
    ("sue", "Fifteen pounds, not ninety! Told you. Maths!", "*£15*, not *£90!* Told you. *Maths!*"),
    ("narrator", "At five in the morning, she posted one photo. Then fell asleep.", "At *5 in the morning*, she posted *one photo*. Then fell *asleep.*"),
    ("narrator", "Fund: eight hundred and forty-seven pounds. Happiness: seventy-five out of a hundred. House: sixty.", "Fund: *£847*. Happiness: *75/100*. House: *60/100*."),
    ("narrator", "A: Mum bakes them all tonight. Seventy-five pounds, but no sleep, again. B: bake forty, and say sorry to the rest. Thirty pounds, and bed. Or C: the whole street bakes at ours. A hundred pounds, but twelve kids and Crumbs, in one kitchen.", "*A*: *Mum bakes* them *all* tonight. *£75*, but *no sleep*, again. *B*: *bake 40*, and say *sorry* to the rest. *£30*, and *bed*. Or *C*: the *whole street* bakes at ours. *£100*, but *12 kids* and *Crumbs*, in *one kitchen.*"),
    ("sue", "Pick B! It's not maths. It's sleep.", "Pick *B!* It's not *maths*. It's *sleep.*"),
    ("dave", "Pick A! I'll do the night shift!", "Pick *A!* I'll do the *night shift!*"),
    ("ellie", "Dad. You fell asleep in your cornflakes. This morning.", "Dad. You fell asleep in your *cornflakes*. *This morning.*"),
    ("alfie", "Pick C! A baking party! Crumbs can guard the pies!", "Pick *C!* A *baking party!* *Crumbs* can *guard* the pies!"),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day twenty-six, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 26*, tomorrow."),
]

V = Video(
    "pennys-ep25", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
    holds={7: 0.6, 9: 0.9},
)



OUT = P.OUT
ROO = (176, 112, 64)          # kangaroo costume brown
ROO_IN = (236, 176, 150)
SILVER = (196, 202, 212)
GOLD = (255, 200, 60)
SNOW = (246, 249, 253)
ANTLER = (150, 100, 56)
PASTRY, PASTRY_L = (214, 160, 90), (236, 196, 128)
FLOUR = (252, 250, 244)
WOOD = (170, 112, 66)
WALL_K = (224, 226, 212)
TILE_A, TILE_B = (196, 212, 226), (234, 240, 246)
CUP = (150, 186, 200)
APRON = (250, 250, 246)
FLAKE = (232, 170, 64)
CHECK = (214, 72, 84)
PINK = (232, 116, 150)
HAIR, HAIR_D = (196, 84, 52), (160, 64, 40)
BULBS = [RED, YEL, GREEN, (90, 150, 220), (255, 120, 160)]

OPTIONS = [("A", "Mum bakes all 100", "+£75, BUT NO SLEEP AGAIN"),
           ("B", "Bake 40, say sorry", "+£30, AND BED"),
           ("C", "Street baking party", "+£100, BUT 12 KIDS + CRUMBS")]
MINI = [("A", "MUM BAKES ALL 100", "+£75, NO SLEEP"),
        ("B", "BAKE 40, SAY SORRY", "+£30, BED"),
        ("C", "STREET BAKES AT OURS", "+£100, CHAOS?")]
LAST_LABELS = ["PAY THE CAFÉ", "MUM BAKES 60", "DAD FIXES IT"]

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

def mince_pie(p, x, y, s=1.0):
    p.ell([x - 44 * s - 4, y - 14 * s - 4, x + 44 * s + 4, y + 26 * s + 4], fill=OUT)
    p.ell([x - 44 * s, y - 14 * s, x + 44 * s, y + 26 * s], fill=PASTRY)
    p.ell([x - 34 * s, y - 20 * s, x + 34 * s, y + 10 * s], fill=PASTRY_L)
    sparkle(p, x, y - 6 * s, 12 * s, fill=(250, 240, 220))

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

# ==== DAY 25 ====
def sky(p, top, bot, y0, y1, x0, x1):
    n = 10
    for i in range(n):
        p.rect([x0, y0 + (y1 - y0) * i / n, x1, y0 + (y1 - y0) * (i + 1) / n + 1], fill=mix(top, bot, i / (n - 1)))

SKIES = {"day": ((150, 200, 240), (196, 224, 246)), "night": ((22, 28, 62), (54, 62, 108)), "dawn": ((116, 104, 168), (255, 168, 128))}

def wall_clock(p, cx, cy, r, hours):
    """A round wall clock; hours is a float on a 12-hour dial (11.0 = 11 o'clock)."""
    P.ocircle(p, cx, cy, r, WHITE, ow=6, shaded=False)
    for k in range(12):
        a = math.radians(k * 30 - 90)
        p.line([(cx + math.cos(a) * r * .78, cy + math.sin(a) * r * .78), (cx + math.cos(a) * r * .9, cy + math.sin(a) * r * .9)], INK, 4)
    ha = math.radians((hours % 12) * 30 - 90)
    ma = math.radians((hours % 1) * 360 - 90)
    p.line([(cx, cy), (cx + math.cos(ha) * r * .5, cy + math.sin(ha) * r * .5)], INK, 9)
    p.line([(cx, cy), (cx + math.cos(ma) * r * .78, cy + math.sin(ma) * r * .78)], INK, 5)
    p.circle(cx, cy, 7, fill=RED)

def time_text(h24):
    h = int(h24) % 24
    m = int((h24 % 1) * 60)
    ap = "AM" if h < 12 else "PM"
    hh = h % 12 or 12
    return f"{hh}:{m:02d} {ap}"

def cooker(p, t, oven=0.0):
    """White cooker at the right: four rings on the hob, an oven door that glows when it's baking."""
    x0, x1, y0, y1 = 756, 1012, 704, 1010
    P.orr(p, [x0, y0, x1, y1], 12, (240, 240, 236), ow=5, shade_side="r")
    p.rect([x0, y0, x1, y0 + 34], fill=(60, 62, 70))
    for k in range(4):
        P.ocircle(p, x0 + 40 + k * 59, y0 + 17, 14, (90, 92, 100), ow=2, shaded=False)
    p.rr([x0 + 20, y0 + 50, x1 - 20, y0 + 70], 8, fill=(196, 198, 204))
    for k in range(4):
        p.circle(x0 + 50 + k * 52, y0 + 60, 7, fill=INK)
    gx0, gy0, gx1, gy1 = x0 + 34, y0 + 98, x1 - 34, y1 - 44
    p.rr([gx0 - 6, gy0 - 6, gx1 + 6, gy1 + 6], 14, fill=OUT)
    glow = clamp(oven) * (0.85 + 0.15 * math.sin(t * 5))
    p.rr([gx0, gy0, gx1, gy1], 10, fill=mix((40, 40, 48), (255, 150, 60), glow))
    if oven > 0:
        p.rect([gx0 + 14, gy1 - 60, gx1 - 14, gy1 - 52], fill=(80, 70, 70))
        for k in range(4):
            mince_pie(p, gx0 + 40 + k * 44, gy1 - 72, 0.36)
    p.rr([x0 + 30, y0 + 80, x1 - 30, y0 + 92], 6, fill=(180, 184, 192))   # door handle

def kitchen(p, t, mode="day", hours=None, oven=0.0, snow=True):
    """The Pennys' kitchen: pale wall, blue-and-white tiles, the window on the left, the boiler (working),
    a wall clock, the worktop and cupboards, the cooker on the right, a wooden floor."""
    wall = WALL_K if mode == "day" else (shade(WALL_K, .72) if mode == "night" else mix(WALL_K, (250, 200, 170), 0.25))
    p.rect([0, 300, 1080, 1010], fill=wall)
    with p.flat():
        cx, cy = (880, 820) if mode == "night" else (560, 560)
        glow = (255, 200, 140) if mode == "night" else WHITE
        for i in range(5):
            p.circle(cx, cy, 520 - i * 80, fill=mix(wall, glow, 0.05 + i * 0.035))
    p.rect([0, 0, 1080, 299], fill=(0, 0, 0, 0))
    for yy in range(650, 1010, 60):
        for xx in range(0, 1080, 60):
            p.rect([xx + 2, yy + 2, xx + 58, yy + 58], fill=TILE_A if (xx // 60 + yy // 60) % 2 else TILE_B)
    # window: snowy roofs outside
    wx0, wy0, wx1, wy1 = 80, 350, 400, 610
    p.rr([wx0 - 10, wy0 - 10, wx1 + 10, wy1 + 10], 14, fill=OUT)
    sky(p, *SKIES[mode], wy0, wy1, wx0, wx1)
    if mode == "night":
        for j, (sx, sy) in enumerate([(120, 380), (190, 410), (330, 372), (370, 430), (280, 400)]):
            p.circle(sx, sy, 3 + (j % 2), fill=(250, 245, 200))
        p.circle(350, 392, 20, fill=(250, 246, 220)); p.circle(358, 386, 18, fill=SKIES["night"][0])
    if mode == "dawn":
        p.circle(300, 560, 40, fill=(255, 214, 120))
    for i, (rx, rh) in enumerate([(140, 530), (250, 548), (350, 525)]):
        roof = (70, 76, 110) if mode != "day" else (150, 110, 110)
        p.poly([(rx - 70, 610), (rx - 70, rh + 20), (rx, rh - 20), (rx + 70, rh + 20), (rx + 70, 610)], roof)
        p.poly([(rx - 74, rh + 22), (rx, rh - 24), (rx + 74, rh + 22), (rx + 60, rh + 24), (rx, rh - 6), (rx - 60, rh + 24)], SNOW)
        p.rect([rx - 20, rh + 40, rx + 4, rh + 62], fill=(255, 220, 140) if mode != "day" else (200, 220, 240))
    p.rect([wx0, 592, wx1, wy1], fill=SNOW)
    p.rect([236, wy0, 244, wy1], fill=(236, 230, 216)); p.rect([wx0, 476, wx1, 484], fill=(236, 230, 216))
    p.rr([wx0 - 24, wy1 + 6, wx1 + 24, wy1 + 24], 6, fill=(236, 230, 216))
    # the boiler on the right wall, working since Day 21 (a little flame)
    P.orr(p, [868, 340, 1000, 520], 18, (242, 244, 248), ow=5, shade_side="r")
    p.rr([886, 452, 982, 500], 8, fill=(60, 66, 80))
    fl = 1 + 0.25 * math.sin(t * 31)
    fx, fy = 914, 478
    p.poly([(fx, fy - 16 * fl), (fx + 9, fy + 3), (fx, fy + 12), (fx - 9, fy + 3)], ORANGE)
    p.poly([(fx, fy - 6 * fl), (fx + 4, fy + 4), (fx, fy + 9), (fx - 4, fy + 4)], YEL)
    p.text((954, 477), "OK", f2("dm", 20), GREEN)
    if hours is not None:
        wall_clock(p, 620, 450, 58, hours)
    # worktop + cupboards
    P.orr(p, [40, 812, 740, 840], 6, WOOD, ow=5)
    p.rect([46, 846, 734, 1010], fill=CUP)
    for k in range(4):
        x0 = 56 + k * 170
        p.rr([x0, 858, x0 + 156, 1000], 8, fill=tint(CUP, .12), outline=shade(CUP, .8), width=3)
        p.rr([x0 + 66, 874, x0 + 90, 884], 4, fill=(120, 126, 138))
    cooker(p, t, oven)
    p.rect([0, 1010, 1080, 1170], fill=(150, 110, 80))
    for y in (1060, 1110):
        p.line([(0, y), (1080, y)], (166, 124, 92), 4)

RACK_POS = [(96 + j * 44, y) for y in (800, 734, 668) for j in range(9)]

def racks(p, n, t, x0=74, x1=500):
    """A three-tier cooling rack on the worktop; n pies (out of 60), shown as one pie per two baked."""
    for y in (812, 746, 680):
        p.line([(x0, y - 4), (x1, y - 4)], (150, 156, 168), 5)
        for xx in range(int(x0), int(x1), 22):
            p.line([(xx, y - 8), (xx, y)], (170, 176, 188), 2)
    for xx in (x0, x1):
        p.line([(xx, 680 - 6), (xx, 812)], (150, 156, 168), 6)
    shown = int(round(min(60, n) / 60 * len(RACK_POS)))
    for (px, py) in RACK_POS[:shown]:
        mince_pie(p, px, py - 16, 0.42)

def table_cloth(p, t, x0=250, x1=830, top=900, bottom=1100, flour=True):
    """The kitchen table under a red-and-white check cloth that reaches nearly to the floor."""
    p.rr([x0 - 16, top - 6, x1 + 16, bottom + 6], 16, fill=OUT)
    p.rect([x0 - 10, top, x1 + 10, bottom], fill=(250, 242, 238))
    with p.flat():
        for xx in range(int(x0) + 10, int(x1), 48):
            p.rect([xx, top + 34, xx + 20, bottom], fill=(236, 170, 176))
        for yy in range(int(top) + 50, int(bottom), 48):
            p.rect([x0 - 10, yy, x1 + 10, yy + 20], fill=(236, 170, 176))
        for xx in range(int(x0) + 10, int(x1), 48):
            for yy in range(int(top) + 50, int(bottom), 48):
                p.rect([xx, yy, xx + 20, yy + 20], fill=CHECK)
    p.rr([x0 - 10, top - 4, x1 + 10, top + 34], 10, fill=(250, 238, 234), outline=OUT, width=4)
    for k in range(int((x1 - x0) / 40) + 1):
        p.circle(x0 + k * 40, bottom + 2, 14, fill=OUT)
        p.circle(x0 + k * 40, bottom, 11, fill=(250, 242, 238))
    if flour:
        with p.flat():
            p.ell([x0 + 20, top - 30, x0 + 170, top + 14], fill=FLOUR)
            for j in range(12):
                p.circle(x0 + 30 + j * 46 + 10 * math.sin(j * 3.1), top + 8 + 8 * math.sin(j * 1.7), 6 + (j % 3) * 3, fill=FLOUR)
        P.oline(p, (x0 + 30, top - 16), (x0 + 200, top - 30), (220, 180, 130), 18, ow=4)   # rolling pin

def snooze(p, x, y, t, k=1.0):
    """Three z's floating up from a sleeper."""
    for i in range(3):
        q = ((t * 0.7 + i / 3) % 1)
        p.text((x + 40 * q + i * 6, y - 110 * q), "z", f2("anton", int((30 + 26 * q) * k)), (50, 70, 140))

def sue_seated(p, x, top, s, t, slump=0.0, mood="tired", talk=0.0, asleep=False, flour=1.0, draw_table=None, wave=0.0):
    """Sue sitting at the table (behind the cloth); slump 0 = upright, 1 = asleep, head on her folded arms."""
    sl = eio(clamp(slump))
    tw = 200 * s
    ttop = lerp(top - 175 * s, top - 96 * s, sl)
    xx = x + 10 * s * sl
    P.orr(p, [xx - tw / 2, ttop, xx + tw / 2, top + 80], tw * .3, PINK, ow=5, shade_side="r")
    p.rr([xx - 34 * s, ttop + 4, xx + 34 * s, top + 80], 16 * s, fill=(245, 236, 222))
    for i in range(2):
        p.circle(xx - 46 * s, ttop + 50 * s + i * 50 * s, 8 * s, fill=YEL)
    if draw_table:
        draw_table()
    aw = tw * .18
    hr = 82 * s
    if sl < 0.5:
        for sx in (-1, 1):
            sh = (xx + sx * (tw / 2 - aw * .6), ttop + aw)
            if sx > 0 and wave > 0:
                ang = -1.1 + 0.3 * math.sin(t * 9)
                hand = (sh[0] + math.cos(ang) * 130 * s, sh[1] + math.sin(ang) * 130 * s)
                P.oline(p, sh, hand, PINK, aw, ow=4)
            else:
                el = (xx + sx * (tw / 2 + 6 * s), top - 14 * s)
                hand = (xx + sx * 30 * s, top - 18 * s)
                P.oline(p, sh, el, PINK, aw, ow=4)
                P.oline(p, el, hand, PINK, aw, ow=4)
            P.ocircle(p, hand[0], hand[1], aw * .6, P.SKIN, ow=4, shaded=False)
        hy = ttop - hr * .82 + math.sin(t * 2.0 + 1) * 4 * s
    else:
        with p.flat():   # asleep in the flour: a flour mound under her arms, puffing as she snores
            p.ell([xx - tw * .95, top - 30 * s, xx + tw * .95, top + 18 * s], fill=FLOUR)
            for j in range(6):
                q = (t * 0.6 + j / 6) % 1
                p.circle(xx - tw * .5 + j * tw * .2 + 10 * math.sin(t * 2 + j), top - 40 * s - 90 * s * q, (5 + 4 * (j % 2)) * (1 - q), fill=FLOUR)
        p.rr([xx - tw * .62 - 5, top - 46 * s - 5, xx + tw * .62 + 5, top + 4 * s + 5], 22 * s, fill=OUT)
        p.rr([xx - tw * .62, top - 46 * s, xx + tw * .62, top + 4 * s], 20 * s, fill=PINK)
        for sx in (-1, 1):
            P.ocircle(p, xx + sx * tw * .62, top - 22 * s, aw * .6, P.SKIN, ow=4, shaded=False)
        hy = top - 46 * s - hr * .62 + math.sin(t * 2.2) * 3 * s     # breathing in her sleep
    hx = xx
    # hair behind
    for k in range(12):
        a = math.radians(180 + k * 16 - 8)
        p.circle(hx + math.cos(a) * hr * 1.02, hy + math.sin(a) * hr * .95 + hr * .2, hr * .4, fill=OUT)
    for sx in (-1, 1):
        p.circle(hx + sx * hr * .95, hy + hr * .5, hr * .36, fill=OUT)
    for k in range(12):
        a = math.radians(180 + k * 16 - 8)
        p.circle(hx + math.cos(a) * hr * 1.02, hy + math.sin(a) * hr * .95 + hr * .2, hr * .35, fill=HAIR_D if k % 2 else HAIR)
    for sx in (-1, 1):
        p.circle(hx + sx * hr * .95, hy + hr * .5, hr * .31, fill=HAIR)
    P._head(p, hx, hy, hr, mood, t, 1.3, glasses=True, ears=False, iris=(70, 130, 90), talk=talk)
    if asleep:
        ex, ey, ew, eh = hr * .34, hy - hr * .06, hr * .17, hr * .21
        for sx in (-1, 1):
            cx = hx + sx * ex
            p.ell([cx - ew - 5, ey - eh - 5, cx + ew + 5, ey + eh + 5], fill=P.SKIN)
            p.arc([cx - ew, ey - eh * .7, cx + ew, ey + eh * .7], 20, 160, OUT, max(3, hr * .06))
            p.circle(cx, ey, hr * .25, outline=(70, 50, 60), width=max(3, hr * .05))
        p.line([(hx - ex + hr * .25, ey), (hx + ex - hr * .25, ey)], (70, 50, 60), max(3, hr * .05))
        o = 0.5 + 0.5 * math.sin(t * 2.2)
        my = hy + hr * .44
        p.ell([hx - hr * .1, my - hr * .02, hx + hr * .1, my + hr * (0.08 + 0.1 * o)], fill=(110, 40, 50), outline=OUT, width=3)
    for k in range(5):
        p.circle(hx - hr * .55 + k * hr * .28, hy - hr * .8, hr * .27, fill=HAIR if k % 2 else HAIR_D)
    if flour > 0:
        with p.flat():
            for (fx, fy, fr) in [(-.5, -.75, .1), (-.2, -.95, .08), (.3, -.85, .12), (.62, -.6, .08), (-.45, .3, .12), (.1, .05, .07), (.5, .25, .09)]:
                p.circle(hx + fx * hr, hy + fy * hr, fr * hr * flour, fill=FLOUR)
    return hx, hy, hr

def flour_on(p, hx, hy, hr, k=1.0):
    with p.flat():
        for (fx, fy, fr) in [(-.5, -.75, .1), (.3, -.85, .12), (-.45, .3, .12), (.5, .25, .09)]:
            p.circle(hx + fx * hr, hy + fy * hr, fr * hr * k, fill=FLOUR)

def cornflakes(p, hx, hy, hr):
    """A few cornflakes stuck in Dave's moustache (he fell asleep in his cornflakes this morning)."""
    for j, (fx, fy, ang) in enumerate([(-.32, .3, .3), (-.05, .36, -.5), (.26, .28, 1.1), (.4, .4, -.2)]):
        cx, cy = hx + fx * hr, hy + fy * hr
        r = hr * .11
        pts = [(cx + math.cos(ang + a) * r * (1 if k % 2 else .7), cy + math.sin(ang + a) * r * (1 if k % 2 else .7))
               for k, a in enumerate([i * math.pi / 3 for i in range(6)])]
        p.poly([(px + (px - cx) * .25, py + (py - cy) * .25) for px, py in pts], OUT)
        p.poly(pts, FLAKE)

def cereal_bowl(p, x, y, k):
    """Dad's bowl of cornflakes (he fell asleep in it this morning)."""
    if k <= 0.05: return
    w = 120 * k
    for j in range(7):
        fx = x - w * .7 + j * w * .23
        p.ell([fx - 18 * k, y - 30 * k - (j % 2) * 10 * k, fx + 18 * k, y - 6 * k], fill=FLAKE, outline=OUT, width=3)
    p.d.chord([(x - w - 5) * S, (y - 60 * k - 5) * S, (x + w + 5) * S, (y + 70 * k + 5) * S], 0, 180, fill=OUT)
    p.d.chord([(x - w) * S, (y - 60 * k) * S, (x + w) * S, (y + 70 * k) * S], 0, 180, fill=WHITE)
    p.rr([x - w * .9, y + 2 * k, x + w * .9, y + 14 * k], 6 * k, fill=(90, 150, 220))
    if k > 0.9:
        p.text((x, y + 40 * k), "CORNFLAKES", f2("dm", 20), INK)

def apron(p, x, yf, s, t):
    """A white apron over Sue's cardigan."""
    top = yf - 150 * s - 220 * s * breathe(t)
    p.rr([x - 64 * s - 4, top + 50 * s - 4, x + 64 * s + 4, yf - 150 * s + 18 * s], 18 * s, fill=OUT)
    p.rr([x - 64 * s, top + 50 * s, x + 64 * s, yf - 150 * s + 14 * s], 16 * s, fill=APRON)
    p.line([(x - 40 * s, top + 52 * s), (x - 30 * s, top + 4 * s)], APRON, 8 * s)
    p.line([(x + 40 * s, top + 52 * s), (x + 30 * s, top + 4 * s)], APRON, 8 * s)
    p.rr([x - 30 * s, top + 120 * s, x + 30 * s, top + 160 * s], 8 * s, fill=(236, 236, 230))

def baking_tray(p, x, y, s=1.0, n=6):
    P.orr(p, [x - 80 * s, y - 8 * s, x + 80 * s, y + 8 * s], 4 * s, (110, 112, 122), ow=4)
    for k in range(n):
        mince_pie(p, x - 62 * s + k * 25 * s, y - 14 * s, 0.3 * s)

def notif(p, x, y, text, k, who=None):
    """A street-chat message popping out of the phone."""
    if k <= 0: return
    f = f2("dm", 28)
    w = 26 * k + len(text) * 15 * k
    h = 54 * k
    p.rr([x - w / 2 - 4, y - h / 2 - 4, x + w / 2 + 4, y + h / 2 + 4], 20 * k, fill=OUT)
    p.rr([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 18 * k, fill=WHITE)
    if k > 0.9:
        p.text((x, y + 1), text, f, INK)

def chat_phone(p, cx, cy, t, msgs, buzz=0.0, w=180, h=300):
    """Sue's phone standing on the table, the street chat on screen."""
    dx = buzz * 5 * math.sin(t * 70)
    x0, y0, x1, y1 = cx - w / 2 + dx, cy - h / 2, cx + w / 2 + dx, cy + h / 2
    p.rr([x0 - 6, y0 - 6, x1 + 6, y1 + 6], 30, fill=OUT)
    p.rr([x0 + 6, y0 + 12, x1 - 6, y1 - 12], 18, fill=(240, 244, 250))
    p.rr([x0 + 6, y0 + 12, x1 - 6, y0 + 56], 18, fill=(60, 170, 110))
    p.text((cx + dx, y0 + 35), "STREET CHAT", f2("dm", 20), WHITE)
    for j, m in enumerate(msgs[-5:]):
        yy = y0 + 84 + j * 44
        mine = m.startswith("SUE")
        bw = min(w - 30, 20 + len(m) * 9)
        bx0 = x1 - 14 - bw if mine else x0 + 14
        p.rr([bx0, yy - 17, bx0 + bw, yy + 17], 12, fill=(200, 236, 200) if mine else (222, 228, 240))
        p.text((bx0 + bw / 2, yy), m, f2("dm", 16), INK)
    if buzz > 0:
        for sx in (-1, 1):
            for r in (24, 40):
                p.arc([cx + sx * (w / 2 + 6) - r + dx, cy - 60 - r, cx + sx * (w / 2 + 6) + r + dx, cy - 60 + r],
                      -40 if sx > 0 else 140, 40 if sx > 0 else 220, OUT, 4)

ORDERS = ["12 PLEASE!", "6 FOR NO. 40", "ME TOO! · BEV", "24 FOR THE TWINS", "CAN I BUY 10?", "8 PLS!", "SIX FOR US!", "ANY LEFT?", "12 MORE!"]
NOTIF_XY = [(860, 550), (290, 560), (880, 650), (300, 660), (700, 540), (470, 530)]

def order_pops(p, t, t_start, t_end, step=0.34, life=1.4):
    j = 0
    tt = t_start
    while tt < t_end:
        if tt <= t < tt + life:
            k = eback(prog(t, tt, tt + 0.22)) * (1 - prog(t, tt + life - 0.18, tt + life))
            x, y = NOTIF_XY[j % len(NOTIF_XY)]
            notif(p, x, y - 30 * prog(t, tt, tt + life), ORDERS[j % len(ORDERS)], k)
        j += 1
        tt += step

def pie_post(p, cx, cy, k, t, t_sent):
    """Sue's 5am post in the street chat: a photo of the 60 pies."""
    if k <= 0: return
    w, h = 400 * k, 520 * k
    p.rr([cx - w / 2 - 8, cy - h / 2 - 8, cx + w / 2 + 8, cy + h / 2 + 8], 40 * k, fill=OUT, shadow=True)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 34 * k, fill=(240, 244, 250))
    if k < 0.95: return
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 64], 34, fill=(60, 170, 110))
    p.rect([cx - w / 2, cy - h / 2 + 30, cx + w / 2, cy - h / 2 + 64], fill=(60, 170, 110))
    p.text((cx, cy - h / 2 + 34), "STREET CHAT · 94", f2("dm", 28), WHITE)
    # the photo: a tray of pies
    p.rr([cx - 170, cy - 170, cx + 170, cy + 10], 16, fill=(250, 220, 180))
    for r in range(3):
        for c in range(5):
            mince_pie(p, cx - 120 + c * 60, cy - 130 + r * 52, 0.55)
    p.text((cx, cy + 50), "BAKED ALL NIGHT!", f2("anton", 40), INK)
    p.text((cx, cy + 98), "60 MINCE PIES", f2("dm", 32), INK)
    sent = t > t_sent
    p.text((cx, cy + 150), "SENT · 5:02 AM" if sent else "SENDING...", f2("dm", 24), (60, 170, 110) if sent else (130, 136, 150))
    if sent:
        tick(p, cx + 150, cy + 150, 20, prog(t, t_sent, t_sent + 0.25))

def thought_pie(p, x, y, k, t):
    if k <= 0.05: return
    for j, (bx_, by_, br_) in enumerate([(x - 40, y + 90, 10), (x - 20, y + 56, 16)]):
        p.circle(bx_, by_, br_ * k + 3, fill=OUT); p.circle(bx_, by_, br_ * k, fill=WHITE)
    p.rr([x - 80 * k, y - 50 * k, x + 80 * k, y + 40 * k], 40 * k, fill=WHITE, outline=OUT, width=4)
    if k > 0.6:
        mince_pie(p, x, y, 0.7 * k)

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    pill(p, 790, 192, "£153 TO GO · 100 PIES ORDERED", 1.0, bg=RED, fg=WHITE, size=24)

# ---------------- timings ----------------
def T():
    return dict(
        street=at(0, "street"), hundred0=at(0, "hundred"),
        asleep1=at(1, "asleep"), flour1=at(1, "flour"),
        hundred2=at(2, "hundred"), oven2=at(2, "one oven"),
        pick=at(3, "You pick"), follow=at(3, "Follow") - 0.15,
        voted=at(4, "voted"), b4=at(4, "B."), mum4=at(4, "Mum baked"),
        sixty5=at(5, "Sixty"), oven5=at(5, "one oven"), dog5=at(5, "one dog"), tray5=at(5, "every tray"),
        sit6=at(6, "sit"),
        sat7=at(7, "sat."), night7=at(7, "All night"), single7=at(7, "single"),
        fifteen8=at(8, "Fifteen"), ninety8=at(8, "ninety"), maths8=at(8, "Maths"),
        five9=at(9, "five"), photo9=at(9, "one photo"), asleep9=at(9, "fell asleep"),
        pickb=at(12, "Pick B"), maths12=at(12, "maths"), sleep12=at(12, "sleep."),
        picka=at(13, "Pick A"), shift13=at(13, "night shift"),
        dad14=at(14, "Dad."), corn14=at(14, "cornflakes"), morning14=at(14, "This morning"),
        pickc=at(15, "Pick C"), party15=at(15, "baking party"), guard15=at(15, "guard"),
    )

@V.sounds
def sounds(L):
    tm = T()
    out = [(0.05, "ding"), (0.3, "pop"), (0.6, "pop"), (0.9, "pop"), (1.2, "pop"), (1.5, "pop"), (1.8, "pop"), (2.1, "cash")]
    out += [(tm["asleep1"], "boing"), (tm["flour1"], "pop"), (tm["hundred2"], "pop"), (tm["oven2"], "thud")]
    out += [(tm["pick"], "pop"), (L(3)[0] + 0.15, "pop"), (L(3)[0] + 0.3, "pop"), (L(3)[0] + 0.45, "pop"), (tm["follow"], "ding")]
    out += [(tm["voted"] + 0.2, "pop"), (tm["b4"], "ding"), (tm["mum4"], "cash")]
    out += [(tm["sixty5"], "pop"), (tm["oven5"], "ding"), (tm["dog5"], "boing"), (tm["tray5"], "pop")]
    out += [(tm["sit6"], "ding"), (tm["sat7"], "thud"), (tm["night7"], "whoosh"), (tm["single7"], "ding")]
    out += [(tm["fifteen8"], "pop"), (tm["ninety8"], "boing"), (tm["maths8"], "cash")]
    out += [(tm["photo9"], "pop"), (tm["photo9"] + 0.6, "ding"), (tm["asleep9"], "thud")]
    e9 = L(9)[1]
    out += [(e9 + 0.1, "pop"), (e9 + 0.35, "pop"), (e9 + 0.6, "pop"), (e9 + 0.85, "pop")]
    out += [(at(10, "Fund"), "ding"), (at(10, "Happiness") + 0.6, "pop"), (at(10, "House"), "pop")]
    out += [(L(11)[0] + 0.05, "pop"), (at(11, "B:"), "pop"), (at(11, "Or C"), "pop"), (at(11, "twelve kids"), "boing")]
    out += [(L(12)[0] + 0.05, "ding"), (tm["sleep12"], "pop"), (L(13)[0] + 0.05, "ding"), (tm["shift13"], "pop"),
            (tm["corn14"], "boing"), (L(15)[0] + 0.05, "ding"), (tm["guard15"], "pop")]
    out += [(L(16)[0] + 0.1, "pop"), (at(16, "or Crumbs"), "boing"), (at(16, "Day twenty"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0, 3)
def hook(p, t, L):
    """Cold open on the problem, already moving: Mum asleep in the flour, her phone buzzing, orders racing in."""
    tm = T()
    a1, e1 = L(1); a2, e2 = L(2); a3, e3 = L(3)
    kitchen(p, t, "day", hours=12.5)
    yf = 1150
    # Mum, asleep at the table
    sue_seated(p, 440, 900, .92, t, slump=1.0, mood="tired", asleep=True, draw_table=lambda: table_cloth(p, t))
    snooze(p, 500, 700, t)
    n_msgs = 3 + int(t / 0.34)
    msgs = [ORDERS[j % len(ORDERS)] for j in range(n_msgs)]
    chat_phone(p, 690, 752, t, msgs, buzz=1.0)
    # Alfie points at Mum; Dad and Crumbs on the right
    P.alfie(p, 120, yf, .74, "shock" if t < e1 + 0.2 else "grin", t, wave=1 if t > a1 - 0.3 else 0, talk=V.talk(t, "alfie"))
    dx, ds = 950, .74
    P.dave(p, dx, yf, ds, "shock" if t < a2 + 0.4 else "worried", t, wave=1 if a2 < t < e2 else 0, talk=V.talk(t, "dave"))
    hx, hy, hr = heads("dave", dx, yf, ds, t)
    cornflakes(p, hx, hy, hr)
    kanga_deer(p, 810, yf, .36, t, hop=hop_y(t, 18, 6.0), mood="happy")
    order_pops(p, t, 0.15, a3 - 0.2)
    # labels
    n = int(lerp(37, 100, eo(prog(t, 0.05, 2.1))))
    pill(p, 540, 350, f"ORDERS: {n} MINCE PIES", eback(prog(t, 0.0, 0.25)) if t < a3 - 0.15 else 0, bg=RED, fg=WHITE, size=54)
    if a1 - 0.1 < t < a2 - 0.1:
        pill(p, 540, 446, "MUM: ASLEEP IN THE FLOUR", prog(t, tm["asleep1"] - 0.2, tm["asleep1"] + 0.1), bg=YEL, size=40)
    elif a2 - 0.1 <= t < a3 - 0.15:
        pill(p, 540, 446, "100 PIES. 1 OVEN.", prog(t, tm["oven2"] - 0.2, tm["oven2"] + 0.1), bg=WHITE, fg=RED, size=44)
    fol = t >= tm["follow"]
    if t > a3 - 0.15:
        choice_rows(p, t, [a3 - 0.15, a3, a3 + 0.15, a3 + 0.3], "FOLLOW SO YOU NEVER MISS A VOTE" if fol else "YOU PICK WHAT HAPPENS",
                    hdr_bg=YEL if fol else (20, 30, 50), hdr_fg=INK if fol else YEL, size=44 if fol else 50)

@V.scene(4)
def result(p, t, L):
    tm = T()
    a4, e4 = L(4)
    p.text((540, 362), "YOU VOTED...", f2("anton", 80), YEL)
    P.result_bars(p, t, a4 + 0.2, VOTES, top=440)
    for i, lab in enumerate(LAST_LABELS):
        if t > a4 + 0.4 + i * 0.2:
            p.text((560, 440 + i * 150 + 55), lab, f2("dm", 34), INK if i == 1 else WHITE)
    pill(p, 540, 930, "1 VOTE, AND IT WAS B: MUM BAKES 60", prog(t, tm["b4"], tm["b4"] + 0.3), bg=P.OPT_COLS["B"], size=34)
    k = eback(prog(t, tm["mum4"] - 0.1, tm["mum4"] + 0.25))
    if k > 0:
        mince_pie(p, 470, 1010, 0.9 * k + 0.01)
        P.oline(p, (560, 1000), (690, 975), (220, 180, 130), 20 * k + 1, ow=4)
    if t > tm["mum4"] + 0.4:
        pill(p, 540, 1100, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, tm["mum4"] + 0.4, tm["mum4"] + 0.7), bg=WHITE, size=28)
    for j, (sx_, sy_) in enumerate([(160, 370), (920, 370)]):
        sparkle(p, sx_, sy_, 14 + 6 * math.sin(t * 5 + j * 1.7), fill=YEL)

@V.scene(5, 7)
def night(p, t, L):
    """All night in the kitchen: Mum bakes sixty pies; Crumbs watches every tray, until Alfie says sit."""
    tm = T()
    a5, e5 = L(5); a6, e6 = L(6); a7, e7 = L(7)
    t0, t1 = a5 - 0.3, e7 + 0.6
    u = prog(t, t0, t1)
    hours = lerp(23.0, 29.0, u)             # 11 pm -> 5 am
    baked = int(60 * u)
    kitchen(p, t, "night", hours=hours, oven=1.0)
    p.rr([540, 520, 700, 572], 26, fill=(20, 30, 50))
    p.text((620, 547), time_text(hours), f2("dm", 30), YEL)
    racks(p, baked, t)
    yf = 1150
    # Mum, in her apron, carrying trays from the oven to the racks
    sx, ss = 600 + 50 * math.sin(t * 1.9), .78
    P.sue(p, sx, yf, ss, "happy" if u < 0.5 else "tired", t, talk=V.talk(t, "sue"))
    apron(p, sx, yf, ss, t)
    shx, shy, shr = heads("sue", sx, yf, ss, t)
    flour_on(p, shx, shy, shr, clamp(u * 1.5))
    baking_tray(p, sx + 120, yf - 150 * ss - 120 * ss, 0.9)
    # Crumbs: watching every tray, then sitting (all night)
    sat = t > tm["sit6"]
    cx_ = 330
    hop = hop_y(t, 26, 6.0) if not sat else 0.0
    chx, chy = kanga_deer(p, cx_, yf, .48, t, hop=hop, mood="happy")
    if not sat and t > tm["dog5"] - 0.2:
        thought_pie(p, chx + 40, chy - 230, eback(prog(t, tm["dog5"] - 0.2, tm["dog5"] + 0.2)), t)
        p.text((chx - 70, chy - 100), "!", f2("anton", 80), RED)
    # Alfie in the doorway: "Crumbs, sit!"
    if t > a6 - 0.4:
        ax = lerp(-120, 110, eo(prog(t, a6 - 0.4, a6)))
        amood = "grin" if t < e6 + 0.6 else "tired"
        P.alfie(p, ax, yf, .7, amood, t, wave=1 if a6 - 0.2 < t < e6 + 0.4 else 0, talk=V.talk(t, "alfie"))
        if t > e6 + 0.8:
            ahx, ahy, ahr = heads("alfie", ax, yf, .7, t)
            snooze(p, ahx + 30, ahy - 40, t, 0.8)
    # labels
    pill(p, 540, 340, f"PIES BAKED: {baked}/60", prog(t, tm["sixty5"] - 0.2, tm["sixty5"] + 0.1), bg=WHITE, size=40)
    if tm["dog5"] - 0.1 < t < a6 - 0.1:
        pill(p, 300, 436, "WATCHING: EVERY TRAY", prog(t, tm["dog5"], tm["dog5"] + 0.3), bg=RED, fg=WHITE, size=34)
    elif a6 - 0.1 <= t < a7:
        pill(p, 300, 436, "\"CRUMBS, SIT!\"", prog(t, tm["sit6"] - 0.2, tm["sit6"] + 0.1), bg=YEL, size=44)
    elif t >= a7:
        pill(p, 300, 436, "SITTING: ALL NIGHT", prog(t, tm["night7"] - 0.2, tm["night7"] + 0.1), bg=YEL, size=40)
        if t > tm["single7"] - 0.1:
            pill(p, 540, 640, "MINCE PIES EATEN: 0", prog(t, tm["single7"] - 0.1, tm["single7"] + 0.2), bg=GREEN, size=46)
        if t > tm["single7"] + 0.6:
            pill(p, 540, 718, "(MINCE PIES ARE BAD FOR DOGS)", prog(t, tm["single7"] + 0.6, tm["single7"] + 0.9), bg=WHITE, size=28)

@V.scene(8, 9)
def dawn(p, t, L):
    """5 am: sixty pies done for £15, not £90. Mum posts one photo in the street chat, then falls asleep."""
    tm = T()
    a8, e8 = L(8); a9, e9 = L(9)
    kitchen(p, t, "dawn", hours=5.0 + 0.02 * max(0, t - a8))
    racks(p, 60, t)
    slump = prog(t, tm["asleep9"], tm["asleep9"] + 0.6)
    asleep = slump > 0.5
    sue_seated(p, 440, 900, .92, t, slump=slump, mood="grin" if t < e8 + 0.3 else "tired", talk=V.talk(t, "sue"),
               asleep=asleep, wave=1 if a8 < t < e8 else 0, draw_table=lambda: table_cloth(p, t))
    if asleep:
        snooze(p, 500, 700, t)
    # Crumbs, still sitting guard by the racks
    kanga_deer(p, 160, 1150, .42, t, hop=0, mood="happy")
    # the pie maths
    if a8 - 0.1 < t < e8 + 0.4:
        k = eback(prog(t, tm["fifteen8"] - 0.3, tm["fifteen8"]))
        if k > 0:
            p.rr([600, 360, 600 + 400 * k, 560], 18, fill=WHITE, outline=OUT, width=4, shadow=True)
            if k > 0.9:
                p.rr([600, 360, 1000, 410], 18, fill=GREEN)
                p.text((800, 386), "MINCE PIE MATHS", f2("dm", 28), INK)
                p.text((630, 452), "BAKE 60", f2("dm", 32), INK, anchor="lm"); p.text((970, 452), "£15", f2("anton", 40), (30, 150, 90), anchor="rm")
                p.text((630, 512), "PAY THE CAFÉ", f2("dm", 32), INK, anchor="lm"); p.text((970, 512), "£90", f2("anton", 40), RED, anchor="rm")
                if t > tm["ninety8"]:
                    cross(p, 870, 512, 22, prog(t, tm["ninety8"], tm["ninety8"] + 0.25))
                    tick(p, 870, 452, 22, prog(t, tm["ninety8"], tm["ninety8"] + 0.25))
        if t > tm["fifteen8"]:
            P.money_pop(p, t, tm["fifteen8"], "-£15", x=300, y=560, colour=RED)
        if t > tm["maths8"] - 0.1:
            pill(p, 540, 640, "CAFÉ BILL: PAID IN PIES", prog(t, tm["maths8"] - 0.1, tm["maths8"] + 0.2), bg=GREEN, size=40)
    # the 5 am post
    if t > tm["five9"] - 0.2:
        pill(p, 300, 340, "5:02 AM", prog(t, tm["five9"] - 0.2, tm["five9"] + 0.1), bg=(20, 30, 50), fg=YEL, size=40)
        k = eback(prog(t, tm["photo9"] - 0.25, tm["photo9"] + 0.15)) * (1 - prog(t, e9 + 0.1, e9 + 0.35))
        pie_post(p, 790, 640, k, t, tm["photo9"] + 0.5)
    if t > e9 + 0.1:
        order_pops(p, t, e9 + 0.1, e9 + 3.0, step=0.22, life=1.0)
        pill(p, 540, 436, "BY LUNCH: 100 ORDERS · £1 EACH", prog(t, e9 + 0.2, e9 + 0.45), bg=RED, fg=WHITE, size=38)

@V.scene(10)
def stats(p, t, L):
    tf = at(10, "Fund") - 0.3
    P.stats_panel(p, t, tf, [("MONEY", 84.7, GREEN, "£847.00"), ("HAPPINESS", 75, YEL, "75/100"), ("HOUSE", 60, ORANGE, "60/100")])
    tu = at(10, "Fund") + 0.4
    pill(p, 540, 990, "-£15 TODAY. CAFÉ BILL: PAID IN PIES", prog(t, tu, tu + 0.3), bg=GREEN, fg=INK, size=30)
    th = at(10, "Happiness") + 0.6
    pill(p, 540, 1085, "HAPPINESS -10: NO SLEEP · HOUSE -5: FLOUR", prog(t, th, th + 0.3), bg=YEL, size=28)

def option_icon(p, L_, x, y, s, t):
    if L_ == "A":
        mince_pie(p, x - 20 * s, y + 24 * s, 0.8 * s)
        p.circle(x + 40 * s, y - 40 * s, 34 * s, fill=(250, 240, 190))
        p.circle(x + 54 * s, y - 50 * s, 30 * s, fill=P.OPT_COLS["A"])     # a crescent moon: no sleep
        pill(p, x, y + 70 * s, "×100", 1.0, bg=WHITE, fg=INK, size=int(22 * s))
    elif L_ == "B":
        p.rr([x - 70 * s, y - 20 * s, x + 70 * s, y + 40 * s], 26 * s, fill=WHITE, outline=OUT, width=4)
        p.text((x + 40 * s, y - 50 * s), "z", f2("anton", int(40 * s)), INK)
        p.text((x + 66 * s, y - 74 * s), "z", f2("anton", int(30 * s)), INK)
        pill(p, x, y + 70 * s, "×40", 1.0, bg=WHITE, fg=INK, size=int(22 * s))
    else:
        for j in range(3):
            mince_pie(p, x - 50 * s + j * 50 * s, y + 10 * s - (j % 2) * 20 * s, 0.6 * s)
        pill(p, x, y + 66 * s, "12 KIDS!", 1.0, bg=RED, fg=WHITE, size=int(22 * s))

@V.scene(11)
def vote(p, t, L):
    a11, e11 = L(11)
    tA, tB, tC = a11, at(11, "B:"), at(11, "Or C")
    top = 306
    k = eback(prog(t, a11 - 0.1, a11 + 0.3))
    if k > 0:
        p.rr([540 - 470 * k, top, 540 + 470 * k, top + 150], 36, fill=(20, 30, 50))
        if k > 0.9:
            p.text((540, top + 75), "100 MINCE PIES: WHAT NOW?", f2("anton", 60), WHITE)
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
            option_icon(p, letter, 905, y + 88, q, t)
    th = at(11, "twelve kids")
    pill(p, 540, 1112, "THE JAR STILL NEEDS £153", prog(t, th, th + 0.3), bg=RED, fg=WHITE, size=32)

@V.scene(12, 15)
def pitches(p, t, L):
    tm = T()
    a12, e12 = L(12); a13, e13 = L(13); a14, e14 = L(14); a15, e15 = L(15)
    kitchen(p, t, "day", hours=13.0 + 0.02 * max(0, t - a12))
    yf = 1150
    sx, ss = 150, .74
    P.sue(p, sx, yf, ss, "tired", t, hold="phone", wave=1 if a12 < t < e12 + 0.2 else 0, talk=V.talk(t, "sue"))
    shx, shy, shr = heads("sue", sx, yf, ss, t)
    flour_on(p, shx, shy, shr)
    dx, ds = 355, .72
    dmood = "grin" if t < a14 else ("worried" if t < e14 + 0.3 else "happy")
    P.dave(p, dx, yf, ds, dmood, t, talk=V.talk(t, "dave"), wave=1 if a13 < t < e13 + 0.2 else 0)
    dhx, dhy, dhr = heads("dave", dx, yf, ds, t)
    cornflakes(p, dhx, dhy, dhr)
    ex, es = 565, .72
    P.ellie(p, ex, yf, es, "grin" if a14 < t < e14 + 0.3 else "neutral", t, hold="phone", talk=V.talk(t, "ellie"))
    ax, as_ = 750, .66
    P.alfie(p, ax, yf, as_, "grin", t, wave=1 if a15 < t < e15 + 0.3 else 0, talk=V.talk(t, "alfie"))
    guard = t > tm["guard15"] - 0.1
    kanga_deer(p, 920, yf, .42, t, hop=hop_y(t, 30, 6.0) if a15 < t < tm["guard15"] else 0, mood="happy")
    # labels
    if a12 - 0.1 < t < e12 + 0.3:
        pill(p, 200, 340, "TEAM B!", prog(t, a12, a12 + 0.3), bg=P.OPT_COLS["B"], size=48)
        if t > tm["sleep12"] - 0.2:
            pill(p, 330, 436, "IT'S NOT MATHS. IT'S SLEEP.", prog(t, tm["sleep12"] - 0.2, tm["sleep12"] + 0.1), bg=WHITE, size=34)
        snooze(p, shx + 40, shy - 50, t, 0.8)
    if a13 - 0.1 < t < e13 + 0.3:
        pill(p, 380, 340, "TEAM A!", prog(t, a13, a13 + 0.3), bg=P.OPT_COLS["A"], size=48)
        if t > tm["shift13"] - 0.2:
            pill(p, 420, 436, "NIGHT SHIFT: DAD", prog(t, tm["shift13"] - 0.2, tm["shift13"] + 0.1), bg=(20, 30, 50), fg=YEL, size=40)
    if a14 - 0.1 < t < e14 + 0.3:
        pill(p, 565, 340, "HE FELL ASLEEP IN HIS CORNFLAKES", prog(t, tm["corn14"] - 0.2, tm["corn14"] + 0.1), bg=(200, 170, 255), size=34)
        pill(p, 565, 436, "(THIS MORNING. 7:42 AM)", prog(t, tm["morning14"] - 0.1, tm["morning14"] + 0.2), bg=WHITE, size=30)
        if t > tm["corn14"]:
            k = eback(prog(t, tm["corn14"], tm["corn14"] + 0.3))
            p.circle(dhx + dhr * .05, dhy + dhr * .32, dhr * .75 * k + 1, outline=YEL, width=6)
            cereal_bowl(p, 360, 600, k)
    if a15 - 0.1 < t:
        pill(p, 760, 340, "TEAM C!", prog(t, a15, a15 + 0.3), bg=P.OPT_COLS["C"], size=48)
        if t > tm["party15"] - 0.2:
            pill(p, 700, 436, "A BAKING PARTY!", prog(t, tm["party15"] - 0.2, tm["party15"] + 0.1), bg=WHITE, size=38)
        if guard:
            pill(p, 900, 760, "GUARD-DEER", prog(t, tm["guard15"] - 0.1, tm["guard15"] + 0.2), bg=YEL, size=32)

@V.scene(16)
def final(p, t, L):
    a16, _ = L(16)
    kitchen(p, t, "day", hours=13.2)
    tcr, td = at(16, "or Crumbs") - 0.1, at(16, "Day twenty") - 0.15
    xs, yf2, sc = (165, 360, 555, 750), 1150, 0.7
    P.sue(p, xs[1], yf2, sc, "tired", t, hold="phone")
    shx, shy, shr = heads("sue", xs[1], yf2, sc, t)
    flour_on(p, shx, shy, shr)
    P.dave(p, xs[0], yf2, sc, "grin", t)
    dhx, dhy, dhr = heads("dave", xs[0], yf2, sc, t)
    cornflakes(p, dhx, dhy, dhr)
    P.ellie(p, xs[2], yf2, sc * .95, "neutral", t, hold="phone")
    P.alfie(p, xs[3], yf2, sc * .95, "grin", t, wave=1)
    hx, hy = wave_hand(xs[3], yf2, sc * .95, t, ALFIE_DIMS)
    fist(p, (hx, hy), ALFIE_DIMS, sc * .95)
    hop = hop_y(t, 30 if t > tcr else 8, 6.0)
    kanga_deer(p, 920, yf2, 0.4, t, hop=hop)
    hdr = "COMMENT A, B OR C!" if t < tcr else ("OR CRUMBS CHOOSES" if t < td else "DAY 26 TOMORROW")
    choice_rows(p, t, [a16 - 0.1, a16, a16 + 0.15, a16 + 0.3], hdr, hdr_bg=WHITE if t < tcr else (RED if t < td else YEL),
                hdr_fg=INK if t >= td or t < tcr else WHITE, top=340)

if __name__ == "__main__":
    V.main()
