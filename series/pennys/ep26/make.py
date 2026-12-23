import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P


DAY = 26
FUND_BEFORE = 847.00
FUND = 917.00         # vote A (2-0-0): Mum baked all 100 (+20 spare); 20 burnt on Dad's night shift; +£100 sales, -£30 ingredients
VOTES = {"A": 2, "B": 0, "C": 0}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "Crumbs just pulled down the Christmas tree.", "*Crumbs* just pulled down the *Christmas tree.*"),
    ("alfie", "He's glowing! A glowing kanga-deer!", "He's *glowing!* A *glowing kanga-deer!*"),
    ("dave", "Not the tree! Christmas is in a week!", "Not the *tree!* *Christmas* is in a *week!*"),
    ("narrator", "You pick what happens. Follow, so you never miss a vote.", "*You* pick what happens. *Follow*, so you never miss a *vote*."),
    ("narrator", "But first: you voted A. A hundred pies, in one night!", "But first: you voted *A*. *100 pies*, in *one night!*"),
    ("dave", "Go to bed, love. I'm on the night shift!", "Go to *bed*, love. I'm on the *night shift!*"),
    ("narrator", "He lasted five minutes.", "He lasted *five minutes.*"),
    ("narrator", "At two in the morning, the smoke alarm went off. Twenty pies, burnt.", "At *2 in the morning*, the *smoke alarm* went off. *20 pies*, *burnt.*"),
    ("ellie", "Night shift. Five minutes. Called it.", "*Night shift*. *Five minutes*. *Called it.*"),
    ("sue", "That's why I baked twenty spare!", "That's why I baked *20 spare!*"),
    ("narrator", "By eight, the whole street had its pies. A hundred pounds!", "By *8*, the *whole street* had its pies. *£100!*"),
    ("narrator", "But the windows were still open. So the cat walked in.", "But the *windows* were still *open*. So the *cat* walked in."),
    ("narrator", "Fund: nine hundred and seventeen pounds. Happiness: sixty-five out of a hundred. House: fifty.", "Fund: *£917*. Happiness: *65/100*. House: *50/100*."),
    ("narrator", "A: a new tree. Forty pounds. B: Dad fixes the old one. Free, but it might fall again. Or C: Bev's spare tree. Free, but Crumbs has to pull it home.", "*A*: a *new tree*. *£40*. *B*: *Dad fixes* the old one. *Free*, but it might *fall again*. Or *C*: *Bev's spare tree*. *Free*, but *Crumbs* has to *pull it home.*"),
    ("sue", "Pick A! Forty pounds, and I'm going to bed!", "Pick *A!* *£40*, and I'm going to *bed!*"),
    ("dave", "Pick B! I can fix anything!", "Pick *B!* I can fix *anything!*"),
    ("ellie", "Dad. You burnt twenty pies. Last night.", "Dad. You *burnt 20 pies*. *Last night.*"),
    ("alfie", "Pick C! Crumbs can pull it! He's a kanga-deer!", "Pick *C!* *Crumbs* can *pull it!* He's a *kanga-deer!*"),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day twenty-seven, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 27*, tomorrow."),
]

V = Video(
    "pennys-ep26", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
    holds={6: 0.4, 11: 0.5},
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

OPTIONS = [("A", "A new tree", "-£40, SAFE"),
           ("B", "Dad fixes the old one", "FREE, BUT IT MIGHT FALL AGAIN"),
           ("C", "Bev's spare tree", "FREE, BUT CRUMBS PULLS IT HOME")]
MINI = [("A", "A NEW TREE", "-£40, SAFE"),
        ("B", "DAD FIXES IT", "FREE, MIGHT FALL"),
        ("C", "BEV'S SPARE TREE", "FREE, CRUMBS PULLS IT")]
LAST_LABELS = ["MUM BAKES ALL 100", "BAKE 40, SAY SORRY", "STREET BAKING PARTY"]
CAT = (128, 132, 146)
NEEDLE = (48, 150, 92)
BURNT, BURNT_L = (58, 42, 38), (86, 62, 52)
SMOKE = (168, 170, 178)
FRAME = (236, 230, 216)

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

# ---------------- kitchen (from Day 25) ----------------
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


# ==== DAY 26: the night shift, the smoke alarm, the cat and the Christmas tree ====
def rot(px, py, ox, oy, ang):
    """Rotate (px, py) about (ox, oy) by ang radians (+ = clockwise on screen)."""
    c, sn = math.cos(ang), math.sin(ang)
    dx, dy = px - ox, py - oy
    return ox + dx * c - dy * sn, oy + dx * sn + dy * c

TREE = dict(x=215, yb=1005, s=0.95)
FALLEN = math.pi / 2 - 0.04
TIERS = [(-100, 150, 150), (-200, 120, 140), (-290, 92, 125)]
BAUBLES = [(-100, -114, 0), (-40, -136, 1), (30, -120, 2), (96, -112, 3), (0, -180, 4), (-55, -172, 1),
           (-70, -214, 3), (10, -232, 0), (72, -216, 2), (-20, -272, 4), (36, -290, 1),
           (-46, -304, 2), (40, -306, 0), (0, -350, 3)]
BAUBLE_COLS = [RED, (90, 150, 220), GOLD, (200, 90, 200), (240, 240, 250)]
LOOSE = (3, 8, 12, 4)            # baubles knocked off when it lands
GARLAND = [(-132, -118), (124, -150), (-104, -214), (98, -244), (-74, -304), (68, -330), (0, -402)]

def tpt(dx, dy, ang, x=None, yb=None, s=None):
    x = TREE["x"] if x is None else x
    yb = TREE["yb"] if yb is None else yb
    s = TREE["s"] if s is None else s
    return rot(x + dx * s, yb + dy * s, x, yb, ang)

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

def xmas_tree(p, t, ang=0.0, garland=True, loose_gone=False, wobble=0.0):
    """The Pennys' Christmas tree in a red pot, rotated about the pot's base (FALLEN = lying on the floor)."""
    ang = ang + wobble
    R = lambda dx, dy: tpt(dx, dy, ang)
    if ang < 0.3:
        P.ground_shadow(p, TREE["x"], TREE["yb"], 80)
    p.poly([R(-58, 6), R(58, 6), R(72, -86), R(-72, -86)], OUT)
    p.poly([R(-50, 0), R(50, 0), R(62, -80), R(-62, -80)], (200, 70, 70))
    p.poly([R(-68, -66), R(68, -66), R(68, -88), R(-68, -88)], (168, 54, 56))
    p.poly([R(-16, -86), R(16, -86), R(16, -112), R(-16, -112)], (120, 80, 50))
    green = NEEDLE
    for (by, hw, h) in TIERS:
        p.poly([R(-hw - 9, by + 7), R(0, by - h - 11), R(hw + 9, by + 7)], OUT)
        p.poly([R(-hw, by), R(0, by - h), R(hw, by)], green)
        p.poly([R(0, by - h), R(hw, by), R(hw * .35, by)], shade(green, .84))
        for j in range(5):    # little branch tips along the bottom edge
            bx = -hw + (j + .5) * 2 * hw / 5
            p.poly([R(bx - 16, by - 2), R(bx, by + 12), R(bx + 16, by - 2)], green if bx < 0 else shade(green, .84))
    if garland:
        wire_bulbs(p, [R(dx, dy) for dx, dy in GARLAND], t, step=40, r=7, seed=1)
    for i, (bx, by, c) in enumerate(BAUBLES):
        if loose_gone and i in LOOSE:
            continue
        x, y = R(bx, by)
        P.ocircle(p, x, y, 13, BAUBLE_COLS[c], ow=3, shaded=True)
    sx, sy = R(0, -428)
    sparkle(p, sx, sy, 34 + 5 * math.sin(t * 5), fill=OUT)
    sparkle(p, sx, sy, 28 + 5 * math.sin(t * 5), fill=GOLD)

def tree_fall_ang(t, t0, t1, a0=0.42):
    """Accelerating fall from a0 at t0 to FALLEN at t1, then a little bounce."""
    if t <= t1:
        q = prog(t, t0, t1)
        return lerp(a0, FALLEN, q * q)
    q = t - t1
    return FALLEN - 0.07 * math.exp(-6 * q) * abs(math.sin(16 * q))

def loose_baubles(p, t, ti, settled=False):
    """The baubles knocked off when the tree lands: they bounce and roll across the floor."""
    for j, i in enumerate(LOOSE):
        bx, by, c = BAUBLES[i]
        x0, y0 = tpt(bx, by, FALLEN)
        vx = (90, 150, 210, 60)[j]
        floor = (1132, 1120, 1140, 1108)[j]
        q = 9.0 if settled else max(0.0, t - ti)
        x = x0 + vx * (1 - math.exp(-1.4 * q))
        hgt = (floor - y0 + 90) * math.exp(-2.6 * q) * abs(math.cos(7 * q + j))
        y = floor - 13 - hgt
        P.ocircle(p, x, y, 13, BAUBLE_COLS[c], ow=3, shaded=True)

NEEDLES = [(random.Random(k).uniform(-150, 430), random.Random(k + 50).uniform(-1, 1), random.Random(k + 99).uniform(0.5, 1.2)) for k in range(26)]

def needle_burst(p, t, ti, settled=False):
    """Pine needles thrown up when the tree hits the floor, then lying on the rug."""
    q = 9.0 if settled else t - ti
    if q < 0: return
    for j, (dx, u, sp) in enumerate(NEEDLES):
        x = TREE["x"] + dx + u * 60 * eo(clamp(q / 0.5))
        y0 = TREE["yb"] - 10
        up = 160 * sp * math.sin(math.pi * clamp(q / 0.7)) if q < 0.7 else 0
        y = y0 + 90 * sp * eo(clamp(q / 0.7)) - up
        a = u * 2 + q * 3 * (1 - clamp(q / 0.7))
        p.line([(x, y), (x + 14 * math.cos(a), y + 14 * math.sin(a))], NEEDLE, 4)

def lights_on_crumbs(p, t, x, yf, s, hop=0.0, anchor=None, glow=True):
    """Fairy lights tangled round the kanga-deer (antlers, head, body), trailing back to the tree."""
    y = yf - hop
    hx, hy = x - 110 * s, y - 190 * s
    pts = [(hx - 130 * s, hy - 186 * s), (hx - 60 * s, hy - 70 * s), (hx + 30 * s, hy - 40 * s), (hx + 60 * s, hy + 10 * s),
           (x - 60 * s, y - 150 * s), (x + 10 * s, y - 70 * s), (x + 60 * s, y - 158 * s), (x + 110 * s, y - 70 * s), (x + 150 * s, y - 120 * s)]
    if anchor is not None:
        mid = ((anchor[0] + pts[0][0]) / 2, max(anchor[1], pts[0][1]) + 50)
        wire_bulbs(p, [anchor, mid, pts[0]], t, step=46, r=7, seed=2, glow=glow)
    wire_bulbs(p, pts, t, step=30, r=8, seed=0, glow=glow)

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

SNOWFLAKES = [(random.Random(k * 7).uniform(0, 1), random.Random(k * 7 + 1).uniform(0, 1)) for k in range(14)]

def sill(p):
    P.orr(p, [76, 644, 414, 664], 6, (196, 160, 118), ow=4)

def lounge_window_open(p, t, k=1.0):
    """The living-room window with its right-hand pane swung open: cold air and snow blowing in."""
    if k <= 0: return
    q = eo(clamp(k))
    with p.flat():
        p.rect([250, 378, 380, 622], fill=(186, 214, 238))
        p.rect([250, 586, 380, 622], fill=SNOW)
        for j in range(3):
            rx = 270 + j * 46
            p.poly([(rx - 30, 600), (rx, 576), (rx + 30, 600)], (230, 236, 246))
    for j, (u, v) in enumerate(SNOWFLAKES):
        qq = (t * 0.35 + u) % 1
        fx = 360 - 300 * qq + 20 * math.sin(t * 2 + j)
        fy = 390 + 230 * v + 200 * qq
        if fy < 700:
            p.circle(fx, fy, 4 + (j % 3), fill=WHITE)
    hx = 380
    sw = lerp(0, 70, q)
    p.poly([(hx, 372), (hx, 628), (hx - sw - 6, 652), (hx - sw - 6, 348)], OUT)
    p.poly([(hx - 4, 378), (hx - 4, 622), (hx - sw, 644), (hx - sw, 356)], FRAME)
    p.poly([(hx - 10, 392), (hx - 10, 608), (hx - sw + 8, 626), (hx - sw + 8, 374)], (206, 232, 246))
    for j in range(3):   # cold air swirls
        qq = (t * 0.6 + j / 3) % 1
        y = 430 + j * 60
        p.arc([300 - 160 * qq, y - 14, 380 - 160 * qq, y + 14], 200, 340, WHITE, 4)

def kitchen_window_open(p, t, k=1.0, night=True):
    """The kitchen window (left) with its right-hand pane swung open."""
    if k <= 0: return
    q = eo(clamp(k))
    with p.flat():
        p.rect([244, 350, 400, 610], fill=(30, 36, 72) if night else (186, 214, 238))
    hx = 400
    sw = lerp(0, 76, q)
    p.poly([(hx, 344), (hx, 616), (hx - sw - 6, 640), (hx - sw - 6, 320)], OUT)
    p.poly([(hx - 4, 350), (hx - 4, 610), (hx - sw, 632), (hx - sw, 328)], FRAME)
    p.poly([(hx - 10, 364), (hx - 10, 596), (hx - sw + 8, 614), (hx - sw + 8, 344)], (90, 110, 150) if night else (206, 232, 246))

def smoke_alarm(p, x, y, t, ring=0.0):
    """A smoke alarm on the wall; when ringing, its red light flashes and it beeps."""
    P.ocircle(p, x, y, 32, (246, 246, 242), ow=4, shaded=False)
    p.circle(x, y, 20, fill=(226, 226, 222))
    for k in range(6):
        a = k * math.pi / 3
        p.circle(x + math.cos(a) * 11, y + math.sin(a) * 11, 3, fill=(180, 180, 176))
    on = ring > 0 and (t * 4) % 1 < 0.55
    p.circle(x + 20, y + 16, 7, fill=RED if on else (130, 70, 70))
    if ring > 0:
        with p.flat():
            if on:
                p.circle(x + 20, y + 16, 16, fill=(255, 150, 150))
                p.circle(x + 20, y + 16, 7, fill=RED)
        for r_ in (50, 72):
            for sx in (-1, 1):
                p.arc([x - r_, y - r_, x + r_, y + r_], -40 if sx > 0 else 140, 40 if sx > 0 else 220, RED, 5)
        if (t * 2) % 1 < 0.6:
            p.text((x - 120, y + 6), "BEEP!", f2("anton", 44), RED)
            p.text((x + 124, y + 6), "BEEP!", f2("anton", 44), RED)

def oven_smoke(p, t, t0, k=1.0, drift=1.0):
    """Grey smoke curling up from the oven door and drifting left to the window."""
    if k <= 0 or t < t0: return
    with p.flat():
        for j in range(16):
            q = ((t - t0) * 0.42 + j / 16) % 1
            if (t - t0) * 0.42 < j / 16 - 0.0: continue   # puffs start one by one
            x = 870 + 40 * math.sin(j * 2.3 + q * 4) - 480 * q * drift
            y = 790 - 430 * q
            r = (22 + 46 * q) * k * (1 - 0.5 * clamp((q - .75) / .25))
            p.circle(x, y, r + 3, fill=shade(SMOKE, .88))
            p.circle(x, y, r, fill=mix(SMOKE, (210, 212, 218), q))

def burnt_tray(p, x, y, s=1.0, n=6, smoke_t=None):
    P.orr(p, [x - 80 * s, y - 8 * s, x + 80 * s, y + 8 * s], 4 * s, (90, 92, 100), ow=4)
    for k in range(n):
        cx, cy = x - 62 * s + k * 25 * s, y - 14 * s
        p.ell([cx - 14 * s - 3, cy - 5 * s - 3, cx + 14 * s + 3, cy + 8 * s + 3], fill=OUT)
        p.ell([cx - 14 * s, cy - 5 * s, cx + 14 * s, cy + 8 * s], fill=BURNT)
        p.ell([cx - 9 * s, cy - 7 * s, cx + 9 * s, cy + 2 * s], fill=BURNT_L)
    if smoke_t is not None:
        with p.flat():
            for j in range(4):
                q = (smoke_t * 0.8 + j / 4) % 1
                p.circle(x - 40 * s + j * 26 * s + 10 * math.sin(q * 6), y - 30 * s - 80 * s * q, (8 + 14 * q) * s, fill=mix(SMOKE, (220, 220, 226), q))

def right_hand(x, yf, s, t, dims, waving):
    if waving:
        return wave_hand(x, yf, s, t, dims)
    tw, th, lh = dims[0] * s, dims[1] * s * breathe(t), dims[2] * s
    top = yf - lh - th
    aw = tw * .18
    return x + tw / 2 + aw * .55, top + th * .8

def oven_glove(p, xy, s=1.0):
    x, y = xy
    p.rr([x - 26 * s - 4, y - 30 * s - 4, x + 26 * s + 4, y + 26 * s + 4], 20 * s, fill=OUT)
    p.rr([x - 26 * s, y - 30 * s, x + 26 * s, y + 26 * s], 18 * s, fill=(220, 60, 70))
    p.rr([x - 26 * s, y + 10 * s, x + 26 * s, y + 26 * s], 8 * s, fill=WHITE)

def soot(p, hx, hy, hr):
    """Smudges of soot on Dave's face from the burnt pies."""
    with p.flat():
        p.ell([hx - hr * .62, hy + hr * .06, hx - hr * .32, hy + hr * .24], fill=(110, 96, 96))
        p.ell([hx + hr * .2, hy - hr * .62, hx + hr * .5, hy - hr * .46], fill=(110, 96, 96))

def pie_plan(p, cx, cy, k, t, t_cross):
    """Sue's spreadsheet: the 20 spare pies saved the 100 orders."""
    k = eback(clamp(k))
    if k <= 0: return
    w, h = 440 * k, 236 * k
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 18, fill=WHITE, outline=OUT, width=4, shadow=True)
    if k < 0.9: return
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 54], 18, fill=GREEN)
    p.rect([cx - w / 2, cy - h / 2 + 30, cx + w / 2, cy - h / 2 + 54], fill=GREEN)
    p.text((cx, cy - h / 2 + 28), "SUE'S PIE PLAN", f2("dm", 30), INK)
    rows = [("ORDERS", "100"), ("SPARE", "20")]
    for i, (a, b) in enumerate(rows):
        y = cy - 22 + i * 70
        p.line([(cx - w / 2 + 14, y + 34), (cx + w / 2 - 14, y + 34)], (200, 206, 214), 2)
        p.text((cx - w / 2 + 28, y), a, f2("dm", 34), INK, anchor="lm")
        p.text((cx + 40, y), b, f2("anton", 42), INK, anchor="mm")
    tick(p, cx + 150, cy - 22, 24, prog(t, t_cross - 0.4, t_cross - 0.15))
    if t > t_cross:
        p.text((cx + 150, cy + 48), "BURNT", f2("anton", 34), RED)
        p.line([(cx + 10, cy + 48), (cx + 74, cy + 48)], RED, 6)

def tape_roll(p, x, y, s=1.0):
    """A fat roll of silver tape with its loose end hanging straight down."""
    p.rect([x + 22 * s - 3, y, x + 46 * s + 3, y + 74 * s + 3], fill=OUT)        # the loose end
    p.rect([x + 22 * s, y, x + 46 * s, y + 74 * s], fill=(214, 216, 220))
    p.poly([(x + 22 * s, y + 74 * s), (x + 28 * s, y + 66 * s), (x + 34 * s, y + 76 * s), (x + 40 * s, y + 66 * s), (x + 46 * s, y + 74 * s)], OUT)
    p.circle(x, y, 46 * s + 4, fill=OUT)
    p.circle(x, y, 46 * s, fill=(176, 180, 188))
    p.circle(x - 4 * s, y - 4 * s, 40 * s, fill=(214, 216, 220))
    p.circle(x, y, 20 * s + 4, fill=OUT)
    p.circle(x, y, 20 * s, fill=(196, 150, 100))
    p.circle(x, y, 13 * s, fill=(110, 80, 60))
    p.text((x - 2 * s, y - 28 * s), "TAPE", f2("anton", int(18 * s)), INK)

def taped_tree(p, x, yb, s, t):
    """The old tree, stood back up and held together with tape."""
    mini_tree(p, x, yb, s, t, pot=(200, 70, 70))
    for (dy, a) in ((-80, 0.5), (-80, -0.5), (-140, 0.0)):
        cx, cy = x, yb + dy * s
        dx_, dy_ = 46 * s * math.cos(a), 46 * s * math.sin(a)
        p.line([(cx - dx_, cy - dy_), (cx + dx_, cy + dy_)], OUT, int(20 * s))
        p.line([(cx - dx_, cy - dy_), (cx + dx_, cy + dy_)], (214, 216, 220), int(13 * s))

def sledge(p, x, yf, s, t):
    """Alfie's wooden sledge, side view, with the curled front on the left."""
    p.line([(x - 150 * s, yf - 20 * s), (x + 130 * s, yf - 20 * s)], OUT, max(4, int(16 * s)))
    p.line([(x - 150 * s, yf - 20 * s), (x + 130 * s, yf - 20 * s)], SILVER, max(2, int(8 * s)))
    p.arc([x - 190 * s, yf - 80 * s, x - 110 * s, yf - 10 * s], 90, 270, OUT, max(4, int(16 * s)))
    p.arc([x - 190 * s, yf - 80 * s, x - 110 * s, yf - 10 * s], 90, 270, SILVER, max(2, int(8 * s)))
    for xx in (x - 100 * s, x + 80 * s):
        p.rect([xx - 8 * s, yf - 60 * s, xx + 8 * s, yf - 20 * s], fill=OUT)
    P.orr(p, [x - 140 * s, yf - 84 * s, x + 140 * s, yf - 56 * s], 10 * s, WOOD, ow=4)

def mini_tree(p, x, yb, s, t, pot=(120, 90, 60)):
    """A small potted fir (Bev's spare tree, or the shop's new one)."""
    P.orr(p, [x - 34 * s, yb - 50 * s, x + 34 * s, yb], 8 * s, pot, ow=4)
    for (by, hw, h) in [(-44, 70, 70), (-90, 56, 64), (-132, 42, 58)]:
        p.poly([(x - hw * s - 6, yb + by * s + 5), (x, yb + (by - h) * s - 7), (x + hw * s + 6, yb + by * s + 5)], OUT)
        p.poly([(x - hw * s, yb + by * s), (x, yb + (by - h) * s), (x + hw * s, yb + by * s)], NEEDLE)

def bev_tag(p, x, y, s=1.0):
    p.rr([x - 50 * s, y - 20 * s, x + 50 * s, y + 20 * s], 10 * s, fill=(240, 150, 60), outline=OUT, width=3)
    p.text((x, y + 1), "BEV'S", f2("dm", int(22 * s)), INK)

def price_tag(p, x, y, txt, s=1.0, col=WHITE):
    p.poly([(x - 60 * s, y - 24 * s), (x + 44 * s, y - 24 * s), (x + 66 * s, y), (x + 44 * s, y + 24 * s), (x - 60 * s, y + 24 * s)], OUT)
    p.poly([(x - 56 * s, y - 20 * s), (x + 42 * s, y - 20 * s), (x + 60 * s, y), (x + 42 * s, y + 20 * s), (x - 56 * s, y + 20 * s)], col)
    p.circle(x + 38 * s, y, 6 * s, fill=OUT)
    p.text((x - 8 * s, y + 1), txt, f2("anton", int(30 * s)), INK)

THANKS = ["THANKS SUE!", "BEST PIES EVER · BEV", "NO. 40: GOT MY 6!", "THE TWINS: 24, YUM!", "WAS THAT YOUR ALARM AT 2AM?", "SO GOOD!", "12 FOR US, THANKS!", "MORE NEXT YEAR?"]
PHONE_MSGS = ["THANKS SUE!", "YUM! · BEV", "NO. 40: GOT 6!", "TWINS: GOT 24!", "2AM ALARM? HA!", "SO GOOD!", "MORE PLEASE!"]
THANK_XY = [(760, 540), (320, 560), (740, 640), (330, 660), (680, 470), (400, 470)]

def thank_pops(p, t, t_start, t_end, step=0.36, life=1.5):
    j = 0
    tt = t_start
    while tt < t_end:
        if tt <= t < tt + life:
            k = eback(prog(t, tt, tt + 0.22)) * (1 - prog(t, tt + life - 0.18, tt + life))
            x, y = THANK_XY[j % len(THANK_XY)]
            notif(p, x, y - 30 * prog(t, tt, tt + life), THANKS[j % len(THANKS)], k)
        j += 1
        tt += step

def lounge(p, t):
    P.living_room(p, t, jar_level=FUND / 1000)
    sill(p)

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    pill(p, 790, 192, "£83 TO GO · 4 DAYS LEFT", 1.0, bg=RED, fg=WHITE, size=26)

# ---------------- timings ----------------
def T():
    return dict(
        tree0=at(0, "Christmas tree"),
        glow1=at(1, "glowing!"), kd1=at(1, "A glowing"),
        tree2=at(2, "tree!"), week2=at(2, "week"),
        pick=at(3, "You pick"), follow=at(3, "Follow") - 0.15,
        voted=at(4, "voted"), a4=at(4, "A."), hundred4=at(4, "hundred"), night4=at(4, "one night"),
        bed5=at(5, "bed"), shift5=at(5, "night shift"),
        five6=at(6, "five"),
        two7=at(7, "two"), alarm7=at(7, "smoke alarm"), off7=at(7, "went off"), twenty7=at(7, "Twenty"), burnt7=at(7, "burnt"),
        shift8=at(8, "Night shift"), five8=at(8, "Five"), called8=at(8, "Called"),
        why9=at(9, "That's"), twenty9=at(9, "twenty"), spare9=at(9, "spare"),
        eight10=at(10, "eight"), street10=at(10, "whole street"), pounds10=at(10, "hundred pounds"),
        win11=at(11, "windows"), open11=at(11, "open."), cat11=at(11, "cat"), walked11=at(11, "walked"),
        picka=at(14, "Pick A"), forty14=at(14, "Forty"), bed14=at(14, "bed"),
        pickb=at(15, "Pick B"), any15=at(15, "anything"),
        dad16=at(16, "Dad."), burnt16=at(16, "burnt"), last16=at(16, "Last night"),
        pickc=at(17, "Pick C"), pull17=at(17, "pull it"), kd17=at(17, "kanga-deer"),
    )

@V.sounds
def sounds(L):
    tm = T()
    out = [(0.02, "whoosh"), (0.12, "boing"), (0.5, "thud"), (0.62, "pop"), (0.8, "pop"), (0.98, "pop"), (1.2, "pop")]
    out += [(tm["glow1"], "ding"), (tm["kd1"], "pop"), (tm["tree2"], "boing"), (tm["week2"], "thud")]
    out += [(tm["pick"], "pop"), (L(3)[0] + 0.15, "pop"), (L(3)[0] + 0.3, "pop"), (L(3)[0] + 0.45, "pop"), (tm["follow"], "ding")]
    out += [(tm["voted"] + 0.2, "pop"), (tm["a4"], "ding"), (tm["hundred4"], "cash")]
    out += [(tm["bed5"], "pop"), (tm["shift5"], "ding"), (L(6)[0] + 0.1, "whoosh"), (tm["five6"], "boing")]
    out += [(tm["two7"], "pop")]
    for k in range(6):
        out.append((tm["off7"] - 0.25 + k * 0.42, "ding"))
    out += [(tm["burnt7"], "thud"), (tm["called8"], "ding"), (tm["twenty9"], "pop"), (tm["spare9"], "cash")]
    out += [(tm["eight10"] + k * 0.36, "pop") for k in range(6)]
    out += [(tm["pounds10"], "cash")]
    out += [(tm["open11"], "whoosh"), (tm["cat11"], "boing"), (tm["walked11"] + 0.5, "pop")]
    out += [(at(12, "Fund"), "ding"), (at(12, "Happiness") + 0.6, "pop"), (at(12, "House"), "pop")]
    out += [(L(13)[0] + 0.05, "pop"), (at(13, "B:"), "pop"), (at(13, "Or C"), "pop"), (at(13, "pull it home"), "boing")]
    out += [(L(14)[0] + 0.05, "ding"), (tm["bed14"], "pop"), (L(15)[0] + 0.05, "ding"), (tm["any15"], "pop"),
            (tm["burnt16"], "boing"), (L(17)[0] + 0.05, "ding"), (tm["kd17"], "pop")]
    out += [(L(18)[0] + 0.1, "pop"), (at(18, "or Crumbs"), "boing"), (at(18, "Day twenty"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0, 3)
def hook(p, t, L):
    """Cold open on the problem, already moving: the tree crashing down, the cat leaping off, Crumbs tangled in the lights."""
    tm = T()
    a1, e1 = L(1); a2, e2 = L(2); a3, e3 = L(3)
    ti = 0.5
    lounge(p, t)
    lounge_window_open(p, t, 1.0)
    ang = tree_fall_ang(t, 0.0, ti)
    xmas_tree(p, t, ang, garland=False, loose_gone=t > ti)
    needle_burst(p, t, ti)
    if t > ti:
        loose_baubles(p, t, ti)
    # the cat: leaps off the top of the falling tree onto the window sill, then sits there, smug
    q = prog(t, 0.0, 0.55)
    if q < 1:
        sx0, sy0 = tpt(0, -400, 0.42)
        cx = lerp(sx0, 300, eo(q))
        cy = lerp(sy0, 648, q) - 140 * math.sin(math.pi * q)
        cat(p, cx, cy, .62, t, run=1.0)
    else:
        cat(p, 290, 648, .62, t)
    # Crumbs the kanga-deer, tangled in the tree's fairy lights, glowing
    cxk, s_k = 665, .58
    hop = hop_y(t, 34 if t < e2 else 20, 6.0)
    kanga_deer(p, cxk, 1145, s_k, t, hop=hop, mood="happy", alarm=1.0 if t < 1.0 else 0.0)
    lights_on_crumbs(p, t, cxk, 1145, s_k, hop, anchor=tpt(0, -330, ang))
    # Alfie (pointing) and Dad
    P.alfie(p, 800, 1150, .62, "shock" if t < a1 - 0.2 else "grin", t, wave=1 if a1 - 0.3 < t < e1 + 0.3 else 0, talk=V.talk(t, "alfie"))
    dx, ds = 950, .72
    P.dave(p, dx, 1150, ds, "shock" if t < a2 + 0.5 else "worried", t, wave=1 if a2 < t < e2 else 0, talk=V.talk(t, "dave"))
    hx, hy, hr = heads("dave", dx, 1150, ds, t)
    soot(p, hx, hy, hr)
    # labels
    if t < a3 - 0.15:
        pill(p, 540, 352, "THE CHRISTMAS TREE: DOWN!", prog(t, ti - 0.05, ti + 0.2), bg=RED, fg=WHITE, size=50)
    if a1 - 0.1 < t < a2 - 0.1:
        pill(p, 560, 448, "A GLOWING KANGA-DEER!", prog(t, tm["glow1"] - 0.2, tm["glow1"] + 0.1), bg=YEL, size=42)
    elif a2 - 0.1 <= t < a3 - 0.15:
        pill(p, 560, 448, "CHRISTMAS: 7 DAYS AWAY", prog(t, tm["tree2"] - 0.2, tm["tree2"] + 0.1), bg=WHITE, fg=RED, size=42)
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
            p.text((560, 440 + i * 150 + 55), lab, f2("dm", 34), INK if i == 0 else WHITE)
    pill(p, 540, 930, "2 VOTES, BOTH A: MUM BAKES ALL 100", prog(t, tm["a4"], tm["a4"] + 0.3), bg=P.OPT_COLS["A"], size=34)
    k = eback(prog(t, tm["hundred4"] - 0.1, tm["hundred4"] + 0.25))
    if k > 0:
        for j in range(3):
            mince_pie(p, 400 + j * 90, 1012 - (j % 2) * 16, 0.8 * k + 0.01)
        if k > 0.9:
            p.text((700, 1004), "100 PIES", f2("anton", 54), WHITE, anchor="lm")
    if t > tm["night4"] + 0.2:
        pill(p, 540, 1100, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, tm["night4"] + 0.2, tm["night4"] + 0.5), bg=WHITE, size=28)
    for j, (sx_, sy_) in enumerate([(160, 370), (920, 370)]):
        sparkle(p, sx_, sy_, 14 + 6 * math.sin(t * 5 + j * 1.7), fill=YEL)

@V.scene(5, 9)
def night(p, t, L):
    """1 am: Dad takes the night shift and falls asleep; at 2 am the smoke alarm goes off; 20 spare pies burnt."""
    tm = T()
    a5, e5 = L(5); a6, e6 = L(6); a7, e7 = L(7); a8, e8 = L(8); a9, e9 = L(9)
    if t < a6:
        hours = 1.0
    elif t < a7 - 0.3:
        hours = lerp(1.0, 1.0 + 5 / 60, prog(t, a6, e6))
    else:
        hours = 2.0 + 0.004 * (t - a7)
    alarm = t > tm["off7"] - 0.3
    kitchen(p, t, "night", hours=hours, oven=1.0 if t < tm["twenty7"] else 0.35)
    win = prog(t, tm["burnt7"], tm["burnt7"] + 0.5)
    kitchen_window_open(p, t, win, night=True)
    p.rr([540, 520, 700, 572], 26, fill=(20, 30, 50))
    p.text((620, 547), time_text(hours), f2("dm", 30), RED if alarm else YEL)
    smoke_alarm(p, 760, 352, t, ring=1.0 if alarm else 0.0)
    racks(p, 60, t)
    oven_smoke(p, t, a7 - 0.6, k=clamp((t - (a7 - 0.6)) / 1.2), drift=1.0 if win > 0 else 0.4)
    yf = 1150
    # Mum heads up to bed
    if t < e5 + 1.2:
        sx = lerp(330, -170, eio(prog(t, tm["shift5"], e5 + 1.1)))
        P.sue(p, sx, yf, .74, "tired", t)
        apron(p, sx, yf, .74, t)
        shx, shy, shr = heads("sue", sx, yf, .74, t)
        flour_on(p, shx, shy, shr)
    # Dad: night shift, asleep in five minutes, woken by the alarm, holding the burnt tray
    dx, ds = 660, .76
    asleep = a6 + 0.2 < t < tm["off7"] - 0.1
    if t < a6 + 0.2:
        dmood = "grin"
    elif asleep:
        dmood = "tired"
    elif t < e7 + 0.2:
        dmood = "shock"
    elif t < e8 + 0.2:
        dmood = "worried"
    else:
        dmood = "happy"
    dhop = hop_y(t, 26, 9.0) if tm["off7"] - 0.1 < t < tm["off7"] + 0.6 else 0
    waving = a5 < t < e5 + 0.2 or t > tm["twenty7"] - 0.2
    P.dave(p, dx, yf - dhop, ds, dmood, t, wave=1 if waving else 0, talk=V.talk(t, "dave"))
    hand = right_hand(dx, yf - dhop, ds, t, DAVE_DIMS, waving)
    if t > tm["twenty7"] - 0.2:
        burnt_tray(p, hand[0] - 20, hand[1] - 34, 1.0, smoke_t=t)
    oven_glove(p, hand, ds)
    hx, hy, hr = heads("dave", dx, yf - dhop, ds, t)
    if t > tm["burnt7"]:
        soot(p, hx, hy, hr)
    if asleep:
        snooze(p, hx + 70, hy - 40, t)
    # Crumbs: sitting guard, then hopping when the alarm goes
    chop = hop_y(t, 30, 7.0) if tm["off7"] - 0.2 < t < tm["off7"] + 1.6 else 0
    kanga_deer(p, 470, yf, .4, t, hop=chop, mood="happy", alarm=1.0 if tm["off7"] - 0.2 < t < e7 else 0.0)
    # Ellie in the doorway
    if t > a8 - 0.5:
        ex = lerp(-130, 140, eo(prog(t, a8 - 0.5, a8 - 0.05)))
        P.ellie(p, ex, yf, .7, "grin" if t > tm["called8"] - 0.1 else "neutral", t, hold="phone", talk=V.talk(t, "ellie"))
    # Mum comes back down with her spreadsheet
    if t > a9 - 0.5:
        sx = lerp(-150, 320, eo(prog(t, a9 - 0.5, a9 - 0.05)))
        P.sue(p, sx, yf, .74, "grin", t, wave=1 if a9 < t < e9 + 0.2 else 0, talk=V.talk(t, "sue"))
        shx, shy, shr = heads("sue", sx, yf, .74, t)
        flour_on(p, shx, shy, shr)
        pie_plan(p, 300, 506, prog(t, a9 - 0.2, a9 + 0.15), t, tm["twenty9"])
    # labels
    if t < a6 - 0.1:
        pill(p, 300, 340, "PIES BAKED: 100/100", prog(t, a5 - 0.2, a5 + 0.1), bg=GREEN, size=38)
        if t > tm["shift5"] - 0.2:
            pill(p, 300, 430, "NIGHT SHIFT: DAD", prog(t, tm["shift5"] - 0.2, tm["shift5"] + 0.1), bg=(20, 30, 50), fg=YEL, size=38)
    elif t < a7 - 0.1:
        pill(p, 300, 340, "NIGHT SHIFT: 5 MINUTES", prog(t, tm["five6"] - 0.2, tm["five6"] + 0.1), bg=YEL, size=38)
    elif t < a8 - 0.1:
        if t > tm["alarm7"] - 0.1:
            pill(p, 300, 430, "THE SMOKE ALARM DID ITS JOB", prog(t, tm["alarm7"] - 0.1, tm["alarm7"] + 0.2), bg=GREEN, size=30)
        if t > tm["twenty7"] - 0.1:
            pill(p, 300, 520, "20 SPARE PIES: BURNT", prog(t, tm["twenty7"] - 0.1, tm["twenty7"] + 0.2), bg=RED, fg=WHITE, size=36)
    elif t < a9 - 0.1:
        pill(p, 300, 430, "\"CALLED IT.\"", prog(t, tm["called8"] - 0.2, tm["called8"] + 0.1), bg=(200, 170, 255), size=42)
        pill(p, 300, 520, "ELLIE 1 · DAD 0", prog(t, tm["called8"] + 0.3, tm["called8"] + 0.6), bg=WHITE, size=36)
    else:
        if t > tm["spare9"] - 0.1:
            pill(p, 300, 680, "100 ORDERS: SAFE!", prog(t, tm["spare9"] - 0.1, tm["spare9"] + 0.2), bg=GREEN, size=40)

@V.scene(10)
def morning(p, t, L):
    """8 am: the whole street has its pies, the thank-yous roll in, and Mum is asleep in the flour again."""
    tm = T()
    a10, e10 = L(10)
    kitchen(p, t, "day", hours=8.0 + 0.02 * max(0, t - a10))
    kitchen_window_open(p, t, 1.0, night=False)
    sue_seated(p, 440, 900, .92, t, slump=1.0, mood="tired", asleep=True, draw_table=lambda: table_cloth(p, t))
    snooze(p, 500, 700, t)
    msgs = PHONE_MSGS[:2 + int(max(0, t - a10) / 0.5)]
    chat_phone(p, 690, 752, t, msgs, buzz=1.0 if t > tm["eight10"] else 0.0)
    kanga_deer(p, 160, 1150, .42, t, hop=0, mood="happy")
    thank_pops(p, t, tm["eight10"], tm["pounds10"] - 1.2, step=0.3, life=1.1)
    n = int(100 * eo(prog(t, tm["eight10"], tm["street10"] + 0.8)))
    pill(p, 540, 345, f"PIES DELIVERED: {n}/100", prog(t, a10 - 0.2, a10 + 0.1), bg=GREEN, size=44)
    if t > tm["pounds10"] - 0.1:
        P.money_pop(p, t, tm["pounds10"], "+£100", x=540, y=660, colour=GREEN)
        pill(p, 540, 440, "+£100 PIES · -£30 INGREDIENTS (120 PIES)", prog(t, tm["pounds10"] + 0.2, tm["pounds10"] + 0.5), bg=WHITE, size=28)

@V.scene(11)
def catwalk(p, t, L):
    """The windows were still open: the grey cat walks in along the sill and sits on top of the tree. Crumbs sees it."""
    tm = T()
    a11, e11 = L(11)
    lounge(p, t)
    lounge_window_open(p, t, 1.0)
    t_on = tm["walked11"] - 0.2
    sitting = t > t_on + 0.75
    wob = 0.04 * math.sin(t * 9) * clamp((t - t_on - 0.6) / 0.3) if t > t_on + 0.6 else 0.0
    xmas_tree(p, t, 0.0, garland=True, wobble=wob)
    # the cat: in through the open pane, along the sill, then up onto the tree
    if t < tm["cat11"]:
        cat(p, 300, 600, .5, t)   # waiting outside on the snowy sill
    elif t < t_on:
        q = prog(t, tm["cat11"], t_on)
        cat(p, lerp(300, 255, q), lerp(600, 648, min(1, q * 2)), .55, t, run=1.0)
    elif not sitting:
        q = prog(t, t_on, t_on + 0.75)
        top = tpt(0, -400, 0)
        cat(p, lerp(255, top[0] + 10, q), lerp(648, top[1] + 6, q) - 90 * math.sin(math.pi * q), .55, t, run=1.0)
    else:
        top = tpt(0, -400, wob)
        cat(p, top[0] + 10, top[1] + 6, .55, t)
    # Crumbs hops in from the right, sees the cat
    if t > e11 - 0.6:
        kx = lerp(1180, 760, eo(prog(t, e11 - 0.6, e11 + 0.1)))
        kanga_deer(p, kx, 1145, .48, t, hop=hop_y(t, 40, 7.0), mood="happy", alarm=1.0)
        if t > e11 + 0.1:
            p.text((kx - 120, 860), "!", f2("anton", 110), RED)
    # labels
    pill(p, 600, 350, "WINDOWS: STILL OPEN", prog(t, tm["win11"] - 0.2, tm["win11"] + 0.1), bg=(90, 150, 220), fg=WHITE, size=40)
    if t > tm["cat11"] - 0.1:
        pill(p, 640, 446, "THE CAT: IN", prog(t, tm["cat11"] - 0.1, tm["cat11"] + 0.2), bg=YEL, size=44)
    if t > e11 + 0.1:
        pill(p, 640, 542, "...AND CRUMBS SAW IT", prog(t, e11 + 0.1, e11 + 0.35), bg=RED, fg=WHITE, size=36)

@V.scene(12)
def stats(p, t, L):
    tf = at(12, "Fund") - 0.3
    P.stats_panel(p, t, tf, [("MONEY", 91.7, GREEN, "£917.00"), ("HAPPINESS", 65, YEL, "65/100"), ("HOUSE", 50, ORANGE, "50/100")])
    tu = at(12, "Fund") + 0.4
    pill(p, 540, 990, "+£70 TODAY: £100 OF PIES, -£30 INGREDIENTS", prog(t, tu, tu + 0.3), bg=GREEN, fg=INK, size=28)
    th = at(12, "Happiness") + 0.6
    pill(p, 540, 1085, "HAPPINESS -10: NO SLEEP · HOUSE -10: SMOKE + TREE", prog(t, th, th + 0.3), bg=YEL, size=26)

def option_icon(p, L_, x, y, s, t):
    if L_ == "A":
        mini_tree(p, x - 16 * s, y + 66 * s, 0.72 * s, t, pot=(200, 70, 70))
        price_tag(p, x + 40 * s, y + 20 * s, "£40", 0.8 * s)
    elif L_ == "B":
        taped_tree(p, x - 10 * s, y + 66 * s, 0.72 * s, t)
        p.text((x + 52 * s, y + 10 * s), "?", f2("anton", int(54 * s)), INK)
    else:
        sledge(p, x + 6 * s, y + 70 * s, .48 * s, t)
        mini_tree(p, x + 6 * s, y + 34 * s, 0.55 * s, t)
        bev_tag(p, x - 30 * s, y - 58 * s, 0.8 * s)

@V.scene(13)
def vote(p, t, L):
    a13, e13 = L(13)
    tA, tB, tC = a13, at(13, "B:"), at(13, "Or C")
    top = 306
    k = eback(prog(t, a13 - 0.1, a13 + 0.3))
    if k > 0:
        p.rr([540 - 470 * k, top, 540 + 470 * k, top + 150], 36, fill=(20, 30, 50))
        if k > 0.9:
            p.text((540, top + 75), "THE TREE: WHAT NOW?", f2("anton", 64), WHITE)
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
    th = at(13, "pull it home")
    pill(p, 540, 1112, "THE JAR STILL NEEDS £83", prog(t, th, th + 0.3), bg=RED, fg=WHITE, size=32)

def fallen_room(p, t):
    """The living room after the crash: the tree on the floor, baubles and needles on the rug."""
    lounge(p, t)
    lounge_window_open(p, t, 1.0)
    xmas_tree(p, t, FALLEN, garland=False, loose_gone=True)
    needle_burst(p, t, 0, settled=True)
    loose_baubles(p, t, 0, settled=True)
    cat(p, 290, 648, .62, t)

@V.scene(14, 17)
def pitches(p, t, L):
    tm = T()
    a14, e14 = L(14); a15, e15 = L(15); a16, e16 = L(16); a17, e17 = L(17)
    fallen_room(p, t)
    yf = 1150
    sx, ss = 150, .74
    P.sue(p, sx, yf, ss, "tired", t, hold="phone", wave=1 if a14 < t < e14 + 0.2 else 0, talk=V.talk(t, "sue"))
    shx, shy, shr = heads("sue", sx, yf, ss, t)
    flour_on(p, shx, shy, shr)
    dx, ds = 355, .72
    dmood = "grin" if t < a16 else ("worried" if t < e16 + 0.3 else "happy")
    P.dave(p, dx, yf, ds, dmood, t, talk=V.talk(t, "dave"), wave=1 if a15 < t < e15 + 0.2 else 0)
    dhx, dhy, dhr = heads("dave", dx, yf, ds, t)
    soot(p, dhx, dhy, dhr)
    if a15 - 0.1 < t < e15 + 0.3:
        hx, hy = wave_hand(dx, yf, ds, t, DAVE_DIMS)
        tape_roll(p, hx + 6, hy - 52, 0.9)
    ex, es = 565, .72
    P.ellie(p, ex, yf, es, "grin" if a16 < t < e16 + 0.3 else "neutral", t, hold="phone", talk=V.talk(t, "ellie"))
    ax, as_ = 750, .66
    P.alfie(p, ax, yf, as_, "grin", t, wave=1 if a17 < t < e17 + 0.3 else 0, talk=V.talk(t, "alfie"))
    kx, ks = 900, .42
    khop = hop_y(t, 30, 6.0) if a17 < t < e17 + 0.3 else hop_y(t, 8, 6.0)
    if t > tm["pull17"] - 0.1:
        sledge(p, kx + 20, yf + 2, .5, t)
    kanga_deer(p, kx, yf, ks, t, hop=khop, mood="happy")
    lights_on_crumbs(p, t, kx, yf, ks, khop, anchor=None)
    # labels
    if a14 - 0.1 < t < e14 + 0.3:
        pill(p, 200, 340, "TEAM A!", prog(t, a14, a14 + 0.3), bg=P.OPT_COLS["A"], size=48)
        if t > tm["forty14"] - 0.2:
            pill(p, 330, 436, "£40, THEN BED", prog(t, tm["forty14"] - 0.2, tm["forty14"] + 0.1), bg=WHITE, size=40)
        snooze(p, shx + 40, shy - 50, t, 0.8)
    if a15 - 0.1 < t < e15 + 0.3:
        pill(p, 380, 340, "TEAM B!", prog(t, a15, a15 + 0.3), bg=P.OPT_COLS["B"], size=48)
        if t > tm["any15"] - 0.2:
            pill(p, 430, 436, "\"I CAN FIX ANYTHING!\"", prog(t, tm["any15"] - 0.2, tm["any15"] + 0.1), bg=(20, 30, 50), fg=YEL, size=38)
    if a16 - 0.1 < t < e16 + 0.3:
        pill(p, 565, 340, "HE BURNT 20 PIES", prog(t, tm["burnt16"] - 0.2, tm["burnt16"] + 0.1), bg=(200, 170, 255), size=40)
        pill(p, 565, 436, "(LAST NIGHT. 2 AM)", prog(t, tm["last16"] - 0.1, tm["last16"] + 0.2), bg=WHITE, size=32)
        if t > tm["burnt16"]:
            k = eback(prog(t, tm["burnt16"], tm["burnt16"] + 0.3))
            burnt_tray(p, 830, 650, 1.5 * k + 0.01, smoke_t=t)
    if a17 - 0.1 < t:
        pill(p, 760, 340, "TEAM C!", prog(t, a17, a17 + 0.3), bg=P.OPT_COLS["C"], size=48)
        if t > tm["kd17"] - 0.2:
            pill(p, 700, 436, "KANGA-DEER POWER!", prog(t, tm["kd17"] - 0.2, tm["kd17"] + 0.1), bg=WHITE, size=38)

@V.scene(18)
def final(p, t, L):
    a18, _ = L(18)
    fallen_room(p, t)
    tcr, td = at(18, "or Crumbs") - 0.1, at(18, "Day twenty") - 0.15
    xs, yf2, sc = (165, 360, 555, 750), 1150, 0.7
    P.sue(p, xs[1], yf2, sc, "tired", t, hold="phone")
    shx, shy, shr = heads("sue", xs[1], yf2, sc, t)
    flour_on(p, shx, shy, shr)
    P.dave(p, xs[0], yf2, sc, "grin", t)
    dhx, dhy, dhr = heads("dave", xs[0], yf2, sc, t)
    soot(p, dhx, dhy, dhr)
    P.ellie(p, xs[2], yf2, sc * .95, "neutral", t, hold="phone")
    P.alfie(p, xs[3], yf2, sc * .95, "grin", t, wave=1)
    hx, hy = wave_hand(xs[3], yf2, sc * .95, t, ALFIE_DIMS)
    fist(p, (hx, hy), ALFIE_DIMS, sc * .95)
    hop = hop_y(t, 30 if t > tcr else 8, 6.0)
    kanga_deer(p, 920, yf2, 0.4, t, hop=hop)
    lights_on_crumbs(p, t, 920, yf2, 0.4, hop, anchor=None)
    hdr = "COMMENT A, B OR C!" if t < tcr else ("OR CRUMBS CHOOSES" if t < td else "DAY 27 TOMORROW")
    choice_rows(p, t, [a18 - 0.1, a18, a18 + 0.15, a18 + 0.3], hdr, hdr_bg=WHITE if t < tcr else (RED if t < td else YEL),
                hdr_fg=INK if t >= td or t < tcr else WHITE, top=340)


if __name__ == "__main__":
    V.main()
