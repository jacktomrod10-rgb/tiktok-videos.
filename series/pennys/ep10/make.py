import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P

DAY = 10
FUND = 373.00         # C won 2-0-0: the kids' surprise cost nothing; fund unchanged
VOTES = {"A": 0, "B": 0, "C": 2}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "Ten minutes till Mum's anniversary surprise, and Crumbs has just eaten the dinner.", "*10 minutes* till Mum's anniversary surprise, and Crumbs has just *eaten the dinner.*"),
    ("narrator", "You voted C, so the kids planned a posh restaurant, right here in the living room.", "You voted *C*, so the kids planned a *posh restaurant*, right here in the *living room*."),
    ("ellie", "No phone, so I cooked from an actual book. Four sausages. He ate the lot!", "No phone, so I cooked from an *actual book*. *4 sausages*. He ate *the lot!*"),
    ("dave", "Don't panic. I know one recipe off by heart.", "*Don't panic.* I know *one recipe* off by heart."),
    ("alfie", "Is it beans on toast?", "Is it *beans on toast?*"),
    ("dave", "It's beans on toast.", "It's *beans on toast.*"),
    ("alfie", "Welcome to Café Kangaroo! Tonight's special is beans!", "Welcome to *Café Kangaroo!* Tonight's special is *beans!*"),
    ("sue", "Beans on toast? That's what you made me on our first date!", "*Beans on toast?* That's what you made me on our *first date!*"),
    ("dave", "I remembered that. Just not the date.", "I remembered *that*. Just not *the date.*"),
    ("narrator", "It cost nothing, so the fund stays at three hundred and seventy-three pounds. Happiness: up to seventy out of a hundred. House: down to fifty-five. There are beans on the ceiling. And Ellie's no-phone week? Day three, survived.", "It cost *nothing*, so the fund stays at *£373*. Happiness: up to *70/100*. House: down to *55/100*. There are *beans on the ceiling*. And Ellie's no-phone week? *Day 3*, survived."),
    ("narrator", "Then Alfie tidied up. Tablecloth, twelve tea towels and his kangaroo costume, all in the washing machine at once.", "Then Alfie *tidied up*. Tablecloth, *12 tea towels* and his *kangaroo costume*, all in the washing machine *at once*."),
    ("alfie", "Is it meant to sound like a helicopter?", "Is it meant to sound like a *helicopter?*"),
    ("dave", "It's dead. Ellie, fetch the manual.", "It's *dead*. Ellie, fetch *the manual.*"),
    ("narrator", "A: Dave fixes it, twenty pounds of parts, if it's not the motor. B: a brand new one, two hundred and fifty pounds. Or C: the launderette all week, five pounds a load.", "*A*: Dave fixes it, *£20* of parts, if it's *not the motor*. *B*: a brand new one, *£250*. Or *C*: the launderette all week, *£5 a load*."),
    ("ellie", "Pick C. I'll carry the bags. I've got nothing else to hold.", "Pick *C*. I'll carry the bags. I've got *nothing else to hold.*"),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day eleven, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 11*, tomorrow."),
]

V = Video(
    "pennys-ep10", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
)


OPTIONS = [("A", "Dave fixes it", "-£20, IF IT'S NOT THE MOTOR"),
           ("B", "Brand new one", "-£250, SORTED TONIGHT"),
           ("C", "Launderette", "£5 A LOAD, ALL WEEK")]

OUT = P.OUT
PURPLE = (128, 92, 200)
BEAN = (222, 92, 44)
CHECK = (214, 64, 70)
BULBS = [(255, 90, 95), (255, 210, 63), (61, 220, 151), (90, 170, 255), (255, 140, 200)]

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

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(c1[j] + (c2[j] - c1[j]) * k) for j in range(3))

t_glob = [0.0]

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

def sue_head(x, yf, s, t):
    hr = 82 * s
    top = yf - 150 * s - 220 * s * (1 + 0.012 * math.sin(t * 2.4))
    return x, top - hr * .82 + math.sin(t * 2.0 + 1) * 4 * s, hr

def alfie_head(x, yf, s, t):
    hr = 70 * s
    top = yf - alfie_bob(t, s) - 110 * s - 150 * s * (1 + 0.012 * math.sin(t * 2.4))
    return x, top - hr * .82, hr

def kangaroo_ears(p, x, yf, s, t):
    """Alfie's kangaroo costume ears (Day 5), drawn just before P.alfie so they sit behind his hair."""
    hx, hy, hr = alfie_head(x, yf, s, t)
    brown, inner = (186, 124, 72), (236, 176, 150)
    for sx in (-1, 1):
        wig = math.sin(t * 6 + sx) * 4 * s
        ex = x + sx * hr * .62
        p.ell([ex - 30 * s - 5, hy - hr * 2.25 + wig - 5, ex + 30 * s + 5, hy - hr * .55 + 5], fill=OUT)
        p.ell([ex - 30 * s, hy - hr * 2.25 + wig, ex + 30 * s, hy - hr * .55], fill=brown)
        p.ell([ex - 15 * s, hy - hr * 2.0 + wig, ex + 15 * s, hy - hr * .8], fill=inner)

def roo_alfie(p, x, yf, s, mood, t, wave=0.0, talk=0.0, ears=True):
    if ears:
        kangaroo_ears(p, x, yf, s, t)
    P.alfie(p, x, yf, s, mood, t, wave=wave, talk=talk)

def hop_y(t, amp=60, speed=6.0):
    return abs(math.sin(t * speed)) * amp

# ---------------- props ----------------
def heart(p, x, y, r, col=RED):
    if r <= 0: return
    for pad, c in ((4, OUT), (0, col)):
        p.circle(x - r * .5, y - r * .25, r * .55 + pad, fill=c)
        p.circle(x + r * .5, y - r * .25, r * .55 + pad, fill=c)
        p.poly([(x - r * 1.03 - pad, y - r * .05), (x + r * 1.03 + pad, y - r * .05), (x, y + r * 1.05 + pad)], c)

def bean(p, x, y, s=1.0, ang=0.0):
    w, h = 11 * s, 7 * s
    ca, sa = math.cos(ang), math.sin(ang)
    pts = [(x + w * math.cos(a) * ca - h * math.sin(a) * sa, y + w * math.cos(a) * sa + h * math.sin(a) * ca) for a in [k * math.tau / 12 for k in range(12)]]
    p.poly([(px + (2 if px > x else -2), py + (2 if py > y else -2)) for px, py in pts], OUT)
    p.poly(pts, BEAN)

def beans_on_toast(p, x, y, s=1.0):
    p.ell([x - 95 * s - 4, y - 30 * s - 4, x + 95 * s + 4, y + 30 * s + 4], fill=OUT)
    p.ell([x - 95 * s, y - 30 * s, x + 95 * s, y + 30 * s], fill=(244, 244, 248))
    p.ell([x - 70 * s, y - 20 * s, x + 70 * s, y + 20 * s], fill=(226, 228, 236))
    p.rr([x - 58 * s - 3, y - 34 * s - 3, x + 58 * s + 3, y + 10 * s + 3], 10 * s, fill=OUT)
    p.rr([x - 58 * s, y - 34 * s, x + 58 * s, y + 10 * s], 9 * s, fill=(170, 112, 50))
    p.rr([x - 50 * s, y - 28 * s, x + 50 * s, y + 4 * s], 7 * s, fill=(226, 170, 96))
    rng = random.Random(3)
    for i in range(16):
        bx, by = x + rng.uniform(-42, 42) * s, y - 14 * s + rng.uniform(-12, 10) * s
        p.ell([bx - 9 * s, by - 6 * s, bx + 9 * s, by + 6 * s], fill=BEAN)
    for j in range(3):   # steam
        q = (t_glob[0] * 0.8 + j / 3) % 1
        sx = x - 30 * s + j * 30 * s
        p.line([(sx, y - 50 * s - q * 70 * s), (sx + 8 * s, y - 70 * s - q * 70 * s)], (230, 230, 236), max(3, 6 * s))

def empty_plate(p, x, y, s=1.0, licked=True):
    p.ell([x - 95 * s - 4, y - 30 * s - 4, x + 95 * s + 4, y + 30 * s + 4], fill=OUT)
    p.ell([x - 95 * s, y - 30 * s, x + 95 * s, y + 30 * s], fill=(244, 244, 248))
    p.ell([x - 70 * s, y - 20 * s, x + 70 * s, y + 20 * s], fill=(226, 228, 236))
    if licked:
        for k in range(3):
            p.arc([x - 50 * s + k * 18 * s, y - 14 * s, x + 10 * s + k * 18 * s, y + 14 * s], 200, 330, (200, 204, 214), max(2, 4 * s))

def sausage(p, x, y, s=1.0, ang=0.0, col=(170, 88, 56)):
    L, R = 70 * s, 17 * s
    ca, sa = math.cos(ang), math.sin(ang)
    a = (x - ca * L / 2, y - sa * L / 2); b = (x + ca * L / 2, y + sa * L / 2)
    for q in (a, b): p.circle(q[0], q[1], R + 4, fill=OUT)
    p.line([a, b], OUT, 2 * R + 8)
    for q in (a, b): p.circle(q[0], q[1], R, fill=col)
    p.line([a, b], col, 2 * R)
    p.line([(a[0] - sa * R * .4, a[1] - ca * R * .4 * -1 - R * .35), (b[0] - sa * R * .4, b[1] - R * .35)], tint(col, .35), max(2, R * .3))

def frying_pan(p, x, y, s=1.0):
    P.oline(p, (x + 90 * s, y), (x + 200 * s, y - 14 * s), (60, 60, 70), 16 * s, ow=4)
    p.ell([x - 96 * s - 4, y - 30 * s - 4, x + 96 * s + 4, y + 30 * s + 4], fill=OUT)
    p.ell([x - 96 * s, y - 30 * s, x + 96 * s, y + 30 * s], fill=(70, 72, 82))
    p.ell([x - 80 * s, y - 22 * s, x + 80 * s, y + 22 * s], fill=(50, 52, 60))

def bean_tin(p, x, y, s=1.0):
    w, h = 72 * s, 100 * s
    P.orr(p, [x - w / 2, y - h / 2, x + w / 2, y + h / 2], 10 * s, (196, 200, 210), ow=4, shade_side="r")
    p.rect([x - w / 2, y - h / 2 + 16 * s, x + w / 2, y + h / 2 - 16 * s], fill=(70, 140, 196))
    p.text((x, y - 10 * s), "BEANS", f2("anton", max(8, int(22 * s))), WHITE)
    for k in range(3):
        bean(p, x - 16 * s + k * 16 * s, y + 18 * s, s * .8, 0.3 * k)
    for k in range(3):
        p.line([(x - w / 2 + 4, y - h / 2 + 5 * s + k * 4 * s), (x + w / 2 - 4, y - h / 2 + 5 * s + k * 4 * s)], (160, 166, 178), max(1, 2 * s))

def recipe_book(p, x, y, s=1.0):
    p.poly([(x - 110 * s, y - 50 * s), (x, y - 36 * s), (x + 110 * s, y - 50 * s), (x + 116 * s, y + 30 * s), (x, y + 42 * s), (x - 116 * s, y + 30 * s)], OUT)
    p.poly([(x - 102 * s, y - 42 * s), (x - 4 * s, y - 30 * s), (x - 4 * s, y + 32 * s), (x - 106 * s, y + 22 * s)], (250, 248, 238))
    p.poly([(x + 4 * s, y - 30 * s), (x + 102 * s, y - 42 * s), (x + 106 * s, y + 22 * s), (x + 4 * s, y + 32 * s)], (250, 248, 238))
    for k in range(3):
        p.line([(x - 88 * s, y - 20 * s + k * 16 * s), (x - 20 * s, y - 14 * s + k * 16 * s)], (170, 170, 180), max(2, 4 * s))
    sausage(p, x + 55 * s, y - 4 * s, s * .55, -0.15)

def bunting(p, t, y=318, sag=30):
    pts = [(lerp(40, 1040, k / 40), y + sag * math.sin(math.pi * (k / 40 * 2 % 1))) for k in range(41)]
    p.line(pts, OUT, 5)
    for i in range(0, 40, 2):
        x0, y0 = pts[i]; x1, y1 = pts[i + 2] if i + 2 < len(pts) else pts[-1]
        sw = math.sin(t * 3 + i) * 4
        c = BULBS[(i // 2) % 5]
        p.poly([(x0 + 3, y0 + 2), (x1 - 3, y1 + 2), ((x0 + x1) / 2 + sw, (y0 + y1) / 2 + 46)], OUT)
        p.poly([(x0 + 6, y0 + 4), (x1 - 6, y1 + 4), ((x0 + x1) / 2 + sw, (y0 + y1) / 2 + 40)], c)

def cafe_sign(p, cx, cy, k=1.0):
    k = eback(clamp(k))
    if k <= 0: return
    w, h = 430 * k, 80 * k
    for sx in (-1, 1):
        p.line([(cx + sx * w * .3, cy - h / 2), (cx + sx * w * .3, cy - h / 2 - 30)], OUT, 4)
    p.rr([cx - w / 2 - 5, cy - h / 2 - 5, cx + w / 2 + 5, cy + h / 2 + 5], 18, fill=OUT)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 14, fill=(250, 240, 214))
    if k > 0.9:
        p.text((cx, cy + 2), "CAFÉ KANGAROO", f2("anton", 50), (196, 70, 60))

def candle(p, x, yb, t, i=0, s=1.0):
    P.orr(p, [x - 9 * s, yb - 70 * s, x + 9 * s, yb], 4 * s, (250, 246, 232), ow=3)
    f = 1 + 0.15 * math.sin(t * 13 + i * 2)
    with p.flat():
        p.circle(x, yb - 84 * s, 26 * s, fill=(255, 236, 170))
    p.poly([(x - 8 * s, yb - 76 * s), (x, yb - (102 + 6 * f) * s), (x + 8 * s, yb - 76 * s)], (255, 180, 60))
    p.circle(x, yb - 80 * s, 7 * s, fill=(255, 220, 110))

def table_for_two(p, cx, ytop, t, plates=None, candles=True):
    """A little restaurant table with a checked tablecloth. plates: None, 'empty' or 'beans'."""
    p.rect([cx - 14, ytop, cx + 14, ytop + 160], fill=OUT)
    # drape
    p.rr([cx - 214, ytop - 4, cx + 214, ytop + 130], 16, fill=OUT)
    p.rr([cx - 208, ytop, cx + 208, ytop + 124], 12, fill=(250, 248, 240))
    for k in range(9):
        x0 = cx - 208 + k * 46.2
        p.rect([x0 + 4, ytop + 96, x0 + 26, ytop + 124], fill=CHECK)
    # top
    p.ell([cx - 222, ytop - 44, cx + 222, ytop + 34], fill=OUT)
    p.ell([cx - 216, ytop - 38, cx + 216, ytop + 28], fill=(252, 250, 244))
    if candles:
        candle(p, cx - 26, ytop - 6, t, 0, 0.9)
        candle(p, cx + 26, ytop - 6, t, 1, 0.9)
    if plates == "empty":
        empty_plate(p, cx - 128, ytop - 4, 0.62)
        empty_plate(p, cx + 128, ytop - 4, 0.62)
    elif plates == "beans":
        beans_on_toast(p, cx - 128, ytop - 4, 0.62)
        beans_on_toast(p, cx + 128, ytop - 4, 0.62)

def digital_clock(p, cx, cy, text, t, colour=RED, w=300, h=120):
    p.rr([cx - w / 2 - 6, cy - h / 2 - 6, cx + w / 2 + 6, cy + h / 2 + 6], 28, fill=OUT)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 22, fill=(24, 22, 28))
    if (t % 1.0) < 0.5:
        p.text((cx, cy + 4), text, f2("anton", int(h * 0.75)), colour)
    else:
        a, b = text.split(":")
        p.text((cx, cy + 4), a + " " + b, f2("anton", int(h * 0.75)), colour)

def sweat(p, x, y, s, t):
    for j, (dx, dy) in enumerate([(0, 0), (34, 30)]):
        yy = y + dy + ((t * 1.3 + j * .4) % 1) * 30 * s
        p.poly([(x + dx, yy - 18 * s), (x + dx - 9 * s, yy), (x + dx + 9 * s, yy)], (140, 200, 255))
        p.circle(x + dx, yy + 2 * s, 9 * s, fill=(140, 200, 255))

def moon(p, x, y, r):
    p.circle(x, y, r, fill=(240, 236, 212))
    for dx, dy, rr in [(-0.3, -0.25, 0.22), (0.25, 0.1, 0.16), (-0.1, 0.38, 0.12), (0.35, -0.35, 0.09)]:
        p.circle(x + dx * r, y + dy * r, rr * r, fill=(214, 208, 184))

def stars(p, t, pts, r=4):
    for i, (sx, sy) in enumerate(pts):
        k = 0.6 + 0.4 * math.sin(t * 3 + i * 1.7)
        p.circle(sx, sy, r * k, fill=(250, 240, 200))

# ---------------- laundry ----------------
def rot_poly(x, y, ang, pts):
    ca, sa = math.cos(ang), math.sin(ang)
    return [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts]

def tablecloth(p, x, y, s=1.0, ang=0.0):
    w = 120 * s
    sq = [(-w / 2, -w / 2), (w / 2, -w / 2), (w / 2, w / 2), (-w / 2, w / 2)]
    p.poly(rot_poly(x, y, ang, [(px * 1.08, py * 1.08) for px, py in sq]), OUT)
    p.poly(rot_poly(x, y, ang, sq), (250, 248, 240))
    for i in range(4):
        for j in range(4):
            if (i + j) % 2 == 0:
                cx_, cy_ = -w / 2 + (i + .5) * w / 4, -w / 2 + (j + .5) * w / 4
                c = [(cx_ - w / 8, cy_ - w / 8), (cx_ + w / 8, cy_ - w / 8), (cx_ + w / 8, cy_ + w / 8), (cx_ - w / 8, cy_ + w / 8)]
                p.poly(rot_poly(x, y, ang, c), CHECK)

def tea_towel(p, x, y, s=1.0, ang=0.0, col=(90, 170, 255)):
    w, h = 70 * s, 100 * s
    r = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    p.poly(rot_poly(x, y, ang, [(px * 1.12, py * 1.08) for px, py in r]), OUT)
    p.poly(rot_poly(x, y, ang, r), (250, 248, 240))
    for yy in (-h * .3, h * .2):
        st = [(-w / 2, yy), (w / 2, yy), (w / 2, yy + h * .12), (-w / 2, yy + h * .12)]
        p.poly(rot_poly(x, y, ang, st), col)

def costume(p, x, y, s=1.0, ang=0.0):
    brown, inner = (186, 124, 72), (236, 176, 150)
    body = [(-50 * s, -30 * s), (50 * s, -30 * s), (60 * s, 50 * s), (-60 * s, 50 * s)]
    p.poly(rot_poly(x, y, ang, [(px * 1.1, py * 1.1) for px, py in body]), OUT)
    p.poly(rot_poly(x, y, ang, body), brown)
    for sx in (-1, 1):
        ear = [(sx * 22 * s, -30 * s), (sx * 44 * s, -100 * s), (sx * 8 * s, -36 * s)]
        p.poly(rot_poly(x, y, ang, [(px * 1.12, py * 1.06) for px, py in ear]), OUT)
        p.poly(rot_poly(x, y, ang, ear), brown)
        ein = [(sx * 22 * s, -40 * s), (sx * 36 * s, -84 * s), (sx * 14 * s, -42 * s)]
        p.poly(rot_poly(x, y, ang, ein), inner)

LOAD_COLS = [CHECK, (90, 170, 255), (255, 210, 63), (61, 200, 150), (186, 124, 72), (255, 140, 200)]

def washer(p, cx, yb, s=1.0, t=0.0, shake=0.0, spin=0.0, load=0.0, dead=False, lift=0.0):
    """The Pennys' own washing machine. load 0..1 fills the drum with laundry; dead shows ERR."""
    cx = cx + math.sin(t * 40) * 7 * shake
    yb = yb - lift
    tilt = math.sin(t * 31) * 5 * shake
    P.orr(p, [cx - 150 * s, yb - 340 * s, cx + 150 * s, yb], 26 * s, (236, 238, 242), shade_side="r")
    p.rr([cx - 140 * s, yb - 330 * s, cx + 140 * s, yb - 272 * s], 16 * s, fill=(204, 210, 218))
    p.rr([cx - 120 * s, yb - 318 * s, cx - 20 * s, yb - 286 * s], 8 * s, fill=(40, 46, 56))
    if dead:
        txt, col = "ERR", RED
    else:
        txt, col = ("ON", GREEN) if spin > 0 else ("OFF", (120, 126, 140))
    p.text((cx - 70 * s, yb - 302 * s), txt, f2("anton", max(8, int(24 * s))), col)
    P.ocircle(p, cx + 90 * s, yb - 301 * s, 18 * s, RED if dead else (GREEN if spin > 0 else (170, 176, 188)), ow=3, shaded=False)
    dy = yb - 150 * s + tilt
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

def smoke(p, x, y, t, t0):
    if t < t0: return
    for i in range(7):
        q = clamp((t - t0 - i * 0.07) / 1.4)
        if q <= 0 or q >= 1: continue
        r = (26 + 46 * q) * (1 - q ** 3)
        px = x + math.sin(i * 2.3) * 60 * q
        py = y - 170 * q - i * 6
        g = int(70 + 70 * q)
        p.circle(px, py, r, fill=(g, g, g + 8))
        p.circle(px - r * .3, py - r * .3, r * .45, fill=(g + 30, g + 30, g + 38))

def laundry_bag(p, x, y, s=1.0, col=(90, 130, 200)):
    """A stuffed laundry bag hanging from a hand at (x, y)."""
    p.ell([x - 74 * s - 5, y + 24 * s - 5, x + 74 * s + 5, y + 190 * s + 5], fill=OUT)
    p.ell([x - 74 * s, y + 24 * s, x + 74 * s, y + 190 * s], fill=col)
    p.ell([x - 54 * s, y + 40 * s, x - 10 * s, y + 120 * s], fill=tint(col, .25))
    p.poly([(x - 22 * s, y + 34 * s), (x - 10 * s, y - 4 * s), (x + 10 * s, y - 4 * s), (x + 22 * s, y + 34 * s)], shade(col, .8))
    p.rr([x - 26 * s, y + 18 * s, x + 26 * s, y + 32 * s], 5 * s, fill=OUT)
    tea_towel(p, x + 30 * s, y + 30 * s, s * .45, 0.5, (255, 210, 63))

# ---------------- the kitchen ----------------
CUP = (120, 170, 160)

def kitchen(p, t):
    p.rect([0, 300, 1080, 1010], fill=(236, 214, 170))
    # night window
    p.rr([96, 356, 344, 584], 14, fill=OUT)
    p.rect([104, 364, 336, 576], fill=(30, 40, 80))
    moon(p, 270, 420, 30)
    stars(p, t, [(140, 400), (200, 520), (310, 520), (160, 470)], 3)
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
        if 600 < x0 < 800:
            continue
        P.orr(p, [x0, 902, x0 + 160, 1004], 8, CUP, ow=3, shade_side="r")
        p.rr([x0 + 60, 914, x0 + 100, 924], 4, fill=(236, 230, 216))
    # cooker: oven door under the worktop, hob rings on top
    P.orr(p, [640, 902, 820, 1004], 8, (70, 74, 86), ow=3)
    p.rr([662, 928, 798, 990], 8, fill=(30, 34, 44))
    p.rect([672, 912, 788, 918], fill=(190, 196, 206))
    for hx in (690, 770):
        p.ell([hx - 34, 846, hx + 34, 864], fill=(40, 42, 50))
    # floor
    p.rect([0, 1010, 1080, 1170], fill=(150, 110, 80))
    for y in (1060, 1110):
        p.line([(0, y), (1080, y)], (166, 124, 92), 4)

# ---------------- beans on the ceiling ----------------
CEIL = [(120, 318), (930, 324), (300, 330), (760, 316), (470, 322), (620, 334), (210, 340), (850, 338), (380, 314), (1000, 330)]

def ceiling_beans(p, t, n=10):
    for i in range(min(n, len(CEIL))):
        x, y = CEIL[i]
        bean(p, x, y, 2.3, i * 0.7)
        if i % 3 == 0:     # a slow drip
            q = (t * 0.5 + i * 0.37) % 1
            p.line([(x, y + 12), (x, y + 12 + 30 * q)], BEAN, 5)
            p.circle(x, y + 16 + 30 * q, 7, fill=BEAN)

def FLIGHTS():
    a6, e6 = V.L(6)
    return [(a6 + 0.45 + i * 0.24, i) for i in range(10)]

ALFIE_CAFE_S = 0.72

def alfie_cafe_x(t):
    a6, _ = V.L(6)
    return lerp(1200, 860, eo(prog(t, a6 - 0.3, a6 + 0.45)))

def alfie_cafe_hop(t):
    a6, e6 = V.L(6)
    return hop_y(t, 42, 6.5) * (1 - prog(t, e6, e6 + 0.3))

def flying_beans(p, t):
    """Beans launched off Alfie's plate as he hops. Returns how many have reached the ceiling."""
    stuck = 0
    for (tl, i) in FLIGHTS():
        if t < tl: continue
        q = (t - tl) / 0.45
        if q >= 1:
            stuck += 1
            continue
        ax = alfie_cafe_x(tl)
        hx, hy = alfie_hand(ax, 1150 - alfie_cafe_hop(tl), ALFIE_CAFE_S, tl, "l")
        sx, sy = hx - 30, hy - 50
        tx, ty = CEIL[i]
        bean(p, lerp(sx, tx, q), lerp(sy, ty, eo(q)), 2.3, t * 12 + i)
    return stuck

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    kb = prog(t, 2.6, 3.0)
    if kb > 0:
        pill(p, 820, 192, "ELLIE: NO PHONE, DAY 4/7", kb, bg=PURPLE, fg=WHITE, size=24)

# ---------------- timings ----------------
def THROWS():
    return [(at(10, "Tablecloth"), "cloth"), (at(10, "twelve"), "towel"), (at(10, "twelve") + 0.25, "towel"),
            (at(10, "tea towels"), "towel"), (at(10, "kangaroo"), "costume")]

@V.sounds
def sounds(L):
    out = [(0.02, "thud"), (0.36, "pop"), (0.8, "pop"), (2.2, "whoosh")]
    te = at(0, "eaten")
    out += [(te, "boing"), (te + 0.35, "pop")]
    a1, _ = L(1)
    out += [(a1 + 0.2, "pop"), (a1 + 0.4, "pop"), (a1 + 0.6, "pop"), (at(1, "C"), "ding"), (at(1, "posh"), "pop")]
    out += [(at(2, "book"), "pop")] + [(at(2, "Four") + k * 0.12, "pop") for k in range(4)]
    out += [(at(2, "the lot") + k * 0.12, "thud" if k == 0 else "pop") for k in range(4)]
    out += [(L(3)[0] + 0.05, "whoosh"), (at(3, "one recipe"), "ding")]
    out += [(L(4)[0] + 0.05, "boing")]
    out += [(at(5, "beans"), "ding"), (at(5, "beans") + 0.1, "pop")]
    out += [(L(6)[0] + 0.05, "whoosh")] + [(tl, "boing") for tl, i in FLIGHTS()[::3]] + [(tl + 0.45, "pop") for tl, i in FLIGHTS()[1::2]]
    out += [(at(7, "first date"), "ding"), (at(7, "first date") + 0.2, "pop")]
    out += [(at(8, "Just not"), "boing")]
    out += [(at(9, "nothing"), "pop"), (at(9, "three hundred"), "ding"), (at(9, "Happiness") + 0.6, "ding"), (at(9, "House"), "thud"),
            (at(9, "beans on the ceiling"), "pop"), (at(9, "beans on the ceiling") + 0.15, "pop"), (at(9, "survived"), "ding")]
    out += [(tt, "whoosh") for tt, _ in THROWS()] + [(tt + 0.45, "pop") for tt, _ in THROWS()]
    out += [(at(10, "at once"), "thud")]
    a11, e11 = L(11)
    out += [(a11 + k * 0.3, "whoosh") for k in range(int((e11 - a11) / 0.3) + 1)]
    td = at(12, "dead")
    out += [(td, "thud"), (td + 0.1, "boing"), (at(12, "manual"), "ding")]
    out += [(at(13, "A:"), "pop"), (at(13, "B:") - 0.1, "pop"), (at(13, "Or C") - 0.1, "pop")]
    out += [(L(14)[0] + 0.1, "ding"), (at(14, "nothing else"), "pop")]
    out += [(L(15)[0] + 0.1, "pop"), (at(15, "or Crumbs"), "boing"), (at(15, "Day eleven"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0)
def hook(p, t, L):
    t_glob[0] = t
    te = at(0, "eaten")
    P.living_room(p, t, FUND / 1000)
    bunting(p, t)
    cafe_sign(p, 455, 392)
    digital_clock(p, 850, 640, "6:50", t, w=230, h=96)
    yf = 1150
    k = eback(prog(t, 2.3, 2.7))
    # Ellie in the doorway
    P.ellie(p, 150, yf, 0.82 * max(0.01, k), "neutral" if t < te else "shock", t, hold=None, wave=1 if t > te else 0)
    table_for_two(p, 540, 990, t, plates="empty")
    # Crumbs, the last sausage disappearing
    cx_, cs = 880, 0.5
    P.crumbs(p, cx_, yf, cs * max(0.01, k), "happy", t)
    hx, hy = cx_ - 110 * cs, yf - 190 * cs
    gulp = prog(t, te + 0.2, te + 0.9)
    if k > 0.9 and gulp < 1:
        sausage(p, hx - 10 - 30 * gulp, hy + 52 * cs, 0.9 * (1 - gulp * 0.8), 0.2)
    if gulp >= 1:
        for j in range(3):
            sparkle(p, hx - 70 + j * 60, hy - 60 - 10 * math.sin(t * 6 + j), 10, fill=WHITE)
    pill(p, 540, 560, "SURPRISE IN 10 MINUTES", prog(t, 2.8, 3.1) * (1 - prog(t, te - 0.2, te)), bg=YEL, size=36)
    if t > te:
        pill(p, 540, 560, "DINNER: EATEN", prog(t, te, te + 0.3), bg=RED, fg=WHITE, size=46)
    # title card: on screen from the first frame, then it slides away
    out_k = eio(prog(t, 2.2, 2.7))
    if out_k < 1:
        y0, dx2 = 560, -1200 * out_k
        p.rect([0 + dx2, y0, 1080 + dx2, y0 + 430], fill=(11, 18, 32, 235))
        k1 = eback(prog(t, 0.0, 0.35)); k2 = eback(prog(t, 0.3, 0.65)); k3 = eback(prog(t, 0.8, 1.15))
        if k1 > 0: p.text((540 + dx2, y0 + 110), "DAY 10", f2("anton", max(10, int(180 * k1))), YEL)
        if k2 > 0: p.text((540 + dx2, y0 + 250), "ANNIVERSARY NIGHT", f2("anton", max(10, int(96 * k2))), WHITE)
        if k3 > 0: p.text((540 + dx2, y0 + 355), "10 MINUTES TO GO. THE DOG ATE DINNER.", f2("dm", max(8, int(40 * k3))), (255, 190, 120))

@V.scene(1)
def result(p, t, L):
    t_glob[0] = t
    a1, e1 = L(1)
    p.text((540, 360), "YOUR VOTES", f2("anton", 72), YEL)
    P.result_bars(p, t, a1 - 0.1, VOTES, top=440)
    labels = ["POSH DINNER OUT", "DAVE COOKS", "THE KIDS' SURPRISE"]
    for i, lab in enumerate(labels):
        k = prog(t, a1 + 0.1 + i * 0.2, a1 + 0.4 + i * 0.2)
        if k > 0:
            p.text((560, 440 + i * 150 + 55), lab, f2("dm", 36), INK if i == 2 else WHITE)
    pill(p, 540, 925, "C WINS: 2 VOTES TO 0", prog(t, a1 + 0.9, a1 + 1.2), bg=P.OPT_COLS["C"], size=40)
    pill(p, 540, 1025, "FOLLOW: A NEW EPISODE EVERY DAY", prog(t, a1 + 0.5, a1 + 0.8), bg=YEL, size=36)
    pill(p, 540, 1110, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, a1 + 1.4, a1 + 1.7), bg=WHITE, size=30)

@V.scene(2, 5)
def panic(p, t, L):
    t_glob[0] = t
    a2, e2 = L(2); a3, e3 = L(3); a4, e4 = L(4); a5, e5 = L(5)
    kitchen(p, t)
    frying_pan(p, 690, 846, 0.7)
    yf = 1150
    # the sausage count
    tf, tl = at(2, "Four"), at(2, "the lot")
    ck = prog(t, tf - 0.2, tf + 0.1) * (1 - prog(t, a3 + 0.4, a3 + 0.7))
    if ck > 0:
        c = eback(clamp(ck))
        p.rr([540 - 300 * c, 560 - 80 * c, 540 + 300 * c, 560 + 80 * c], 30, fill=(250, 248, 238), shadow=True)
        if c > 0.9:
            for k in range(4):
                q = prog(t, tf + k * 0.12, tf + k * 0.12 + 0.25)
                if q > 0:
                    sausage(p, 345 + k * 130, 560, 1.15 * eback(q), -0.2)
                cross(p, 345 + k * 130, 560, 46, prog(t, tl + k * 0.12, tl + k * 0.12 + 0.25), t - tl - k * 0.12)
    pill(p, 540, 395, "4 SAUSAGES", prog(t, tf, tf + 0.3) * (1 - prog(t, tl - 0.2, tl)), bg=WHITE, size=44)
    if t > tl:
        pill(p, 540, 395, "EATEN: 4 OUT OF 4", prog(t, tl, tl + 0.3) * (1 - prog(t, a3 - 0.2, a3)), bg=RED, fg=WHITE, size=44)
    # Ellie with the recipe book
    ex, es = 190, 0.88
    tb = at(2, "book")
    P.ellie(p, ex, yf, es, "worried" if t < tl else "shock", t, hold=None, talk=V.talk(t, "ellie"))
    if t < a4:
        hl = hand(ex, yf, es, t, ELLIE_DIMS, "l"); hr_ = hand(ex, yf, es, t, ELLIE_DIMS, "r")
        q = eback(prog(t, a2, a2 + 0.3))
        if q > 0:
            recipe_book(p, (hl[0] + hr_[0]) / 2, hl[1] - 14, 0.78 * q)
            fist(p, hl, ELLIE_DIMS, es); fist(p, hr_, ELLIE_DIMS, es)
        pill(p, 200, 650, "AN ACTUAL BOOK", prog(t, tb, tb + 0.3) * (1 - prog(t, tf - 0.1, tf + 0.1)), bg=PURPLE, fg=WHITE, size=28)
    # Crumbs, very pleased with himself
    P.crumbs(p, 440, yf, 0.46, "happy", t)
    if t > tl:
        for j in range(3):
            sparkle(p, 380 + j * 50, 1000 - 8 * math.sin(t * 6 + j), 9, fill=WHITE)
    # Dave
    if t >= a3 - 0.35:
        q = eo(prog(t, a3 - 0.35, a3 + 0.1))
        dx, ds = lerp(1250, 880, q), 0.82
        dmood = "neutral" if t < a4 else ("grin" if t < a5 else "happy")
        P.dave(p, dx, yf, ds, dmood, t, talk=V.talk(t, "dave"))
        pill(p, 540, 395, "DON'T PANIC", prog(t, a3, a3 + 0.3) * (1 - prog(t, at(3, "one recipe") - 0.2, at(3, "one recipe"))), bg=YEL, size=48)
        tr = at(3, "one recipe")
        pill(p, 540, 395, "DAVE KNOWS 1 RECIPE", prog(t, tr, tr + 0.3) * (1 - prog(t, a4 - 0.2, a4)), bg=WHITE, size=44)
        if t >= a5 - 0.1:
            rh = hand(dx, yf, ds, t, DAVE_DIMS, "l")
            q2 = eback(prog(t, a5 - 0.1, a5 + 0.25))
            bean_tin(p, rh[0] - 6, rh[1] - 50, 1.3 * q2)
            fist(p, rh, DAVE_DIMS, ds)
            tbn = at(5, "beans")
            pill(p, 540, 395, "BEANS ON TOAST", prog(t, tbn, tbn + 0.3), bg=YEL, size=52)
    # Alfie in his kangaroo ears
    if t >= a4 - 0.35:
        q = eo(prog(t, a4 - 0.35, a4 + 0.1))
        ax = lerp(-150, 640, q)
        roo_alfie(p, ax, yf, 0.72, "grin" if t < a5 else "happy", t, talk=V.talk(t, "alfie"))
        hx, hy, hr = alfie_head(ax, yf, 0.72, t)
        pill(p, ax, 640, "IS IT...?", prog(t, a4 + 0.1, a4 + 0.4) * (1 - prog(t, a5 - 0.2, a5)), bg=(150, 230, 160), size=32)

@V.scene(6, 8)
def cafe(p, t, L):
    t_glob[0] = t
    a6, e6 = L(6); a7, e7 = L(7); a8, e8 = L(8)
    P.living_room(p, t, FUND / 1000)
    bunting(p, t)
    cafe_sign(p, 455, 392)
    yf = 1150
    # Dave, chef, behind the table
    dmood = "grin" if t < a7 else ("happy" if t < at(8, "Just not") else "grin")
    P.dave(p, 560, yf, 0.78, dmood, t, talk=V.talk(t, "dave"))
    served = t > e6 - 0.2
    table_for_two(p, 560, 1000, t, plates="beans" if served else None)
    # Sue
    smood = "neutral" if t < a7 else "happy"
    if t > at(8, "Just not") + 0.3:
        smood = "grin"
    P.sue(p, 190, yf, 0.84, smood, t, talk=V.talk(t, "sue"))
    # Alfie the waiter, hopping in with the plate
    ax, hop = alfie_cafe_x(t), alfie_cafe_hop(t)
    ayf = yf - hop
    roo_alfie(p, ax, ayf, ALFIE_CAFE_S, "grin", t, talk=V.talk(t, "alfie"))
    if not served:
        hl = alfie_hand(ax, ayf, ALFIE_CAFE_S, t, "l")
        beans_on_toast(p, hl[0] - 30, hl[1] - 26, 0.72)
        fist(p, hl, ALFIE_DIMS, ALFIE_CAFE_S)
    n = flying_beans(p, t)
    ceiling_beans(p, t, n)
    pill(p, 540, 520, "TONIGHT'S SPECIAL: BEANS", prog(t, at(6, "special"), at(6, "special") + 0.3) * (1 - prog(t, a7 - 0.2, a7)), bg=YEL, size=40)
    # the first date
    tfd = at(7, "first date")
    if t > tfd:
        sx, sy, sr = sue_head(190, yf, 0.84, t)
        for j in range(3):
            q = prog(t, tfd + j * 0.25, tfd + j * 0.25 + 1.6)
            if 0 < q < 1:
                heart(p, sx + 70 + j * 40, sy - 70 - 220 * q, 26 * eback(min(1, q * 4)))
        pill(p, 540, 520, "THEIR FIRST DATE MEAL!", prog(t, tfd, tfd + 0.3) * (1 - prog(t, a8 - 0.2, a8)), bg=(255, 160, 190), size=40)
    tj = at(8, "Just not")
    if t > a8:
        pill(p, 540, 580, "REMEMBERED THE BEANS...", prog(t, a8, a8 + 0.3), bg=WHITE, size=38)
    if t > tj:
        pill(p, 540, 668, "...FORGOT THE DATE", prog(t, tj, tj + 0.3), bg=RED, fg=WHITE, size=38)

@V.scene(9)
def stats(p, t, L):
    t_glob[0] = t
    a9, e9 = L(9)
    ceiling_beans(p, t, 10)
    P.stats_panel(p, t, a9 - 0.2, [("MONEY", 37.3, GREEN, "£373.00"), ("HAPPINESS", 70, YEL, "70/100"), ("HOUSE", 55, ORANGE, "55/100")])
    tn = at(9, "nothing")
    tb = at(9, "beans on the ceiling")
    pill(p, 540, 410, "£0 SPENT: FUND STAYS £373", prog(t, tn, tn + 0.3) * (1 - prog(t, tb - 0.2, tb)), bg=GREEN, size=38)
    if t > tb:
        pill(p, 540, 410, "BEANS ON THE CEILING", prog(t, tb, tb + 0.3), bg=(255, 170, 120), size=40)
    th = at(9, "Happiness") + 0.6
    pill(p, 540, 1000, "HAPPINESS +10  ·  HOUSE -15", prog(t, th, th + 0.3), bg=YEL, size=34)
    ts = at(9, "Day three")
    pill(p, 540, 1095, "ELLIE'S NO-PHONE DAY 3/7: SURVIVED", prog(t, ts, ts + 0.3), bg=PURPLE, fg=WHITE, size=30)

WX, WYB, WS = 580, 1100, 1.1

@V.scene(10, 12)
def machine(p, t, L):
    t_glob[0] = t
    a10, e10 = L(10); a11, e11 = L(11); a12, e12 = L(12)
    kitchen(p, t)
    yf = 1150
    tdead = at(12, "dead")
    tgo = at(10, "at once")
    throws = THROWS()
    load = sum(prog(t, tt + 0.4, tt + 0.5) for tt, _ in throws) / len(throws)
    spin = 1.0 if tgo < t < tdead else 0.0
    shake = 0.0
    lift = 0.0
    if t > tgo:
        shake = 0.35 + 0.65 * prog(t, a11 - 0.3, a11 + 0.3)
    if a11 - 0.2 < t < tdead:
        lift = abs(math.sin(t * 13)) * 22
    if t >= tdead:
        shake = max(0.0, 1 - prog(t, tdead, tdead + 0.3))
    dead = t >= tdead
    # helicopter lines
    if a11 - 0.2 < t < tdead:
        for k in range(4):
            ang = t * 18 + k * math.pi / 2
            a_ = (WX + math.cos(ang) * 40, 700 - lift + math.sin(ang) * 8)
            b_ = (WX + math.cos(ang) * 230, 700 - lift + math.sin(ang) * 36)
            p.line([a_, b_], OUT, 16)
            p.line([a_, b_], (150, 156, 170), 8)
        p.rr([WX - 14, 690 - lift, WX + 14, 718 - lift], 6, fill=OUT)
        for sx in (-1, 1):
            for k in range(3):
                yy = 780 + k * 90
                p.line([(WX + sx * 190, yy), (WX + sx * (230 + 20 * math.sin(t * 20 + k)), yy - 10)], OUT, 6)
    cx_, dy = washer(p, WX, WYB, WS, t, shake=shake, spin=spin, load=load, dead=dead, lift=lift)
    smoke(p, WX - 40, WYB - 350 * WS, t, tdead)
    if dead:
        cross(p, WX, dy, 70, prog(t, tdead + 0.1, tdead + 0.4), t - tdead)
    # flying laundry, from Alfie's hand into the drum
    for k, (tt, kind) in enumerate(throws):
        q = prog(t, tt, tt + 0.45)
        if 0 < q < 1:
            sx_, sy_ = 300, 860
            x = lerp(sx_, WX, q)
            y = lerp(sy_, WYB - 150 * WS, q) - 260 * math.sin(math.pi * q)
            ang = q * 6 + k
            if kind == "cloth": tablecloth(p, x, y, 0.9 * (1 - 0.4 * q), ang)
            elif kind == "towel": tea_towel(p, x, y, 1.0 * (1 - 0.4 * q), ang, BULBS[k % 5])
            else: costume(p, x, y, 0.9 * (1 - 0.4 * q), ang)
    # Alfie tidying up (no ears: the costume is in the wash)
    amood = "grin" if t < a11 else ("shock" if t < tdead else "worried")
    throwing = any(tt - 0.15 < t < tt + 0.3 for tt, _ in throws)
    P.alfie(p, 220, yf, 0.8, amood, t, wave=1 if throwing else 0, talk=V.talk(t, "alfie"))
    # labels
    tc, tw, tk = at(10, "Tablecloth"), at(10, "twelve"), at(10, "kangaroo")
    pill(p, 540, 395, "ALFIE TIDIES UP", prog(t, a10, a10 + 0.3) * (1 - prog(t, tc - 0.2, tc)), bg=(150, 230, 160), size=44)
    pill(p, 540, 395, "TABLECLOTH", prog(t, tc, tc + 0.3) * (1 - prog(t, tw - 0.2, tw)), bg=WHITE, size=44)
    if t > tw:
        cnt = 1 + int(11 * eo(prog(t, tw, at(10, "kangaroo") - 0.2)))
        pill(p, 540, 395, f"TEA TOWELS: {cnt}", prog(t, tw, tw + 0.3) * (1 - prog(t, tk - 0.2, tk)), bg=WHITE, size=44)
    pill(p, 540, 395, "+ KANGAROO COSTUME", prog(t, tk, tk + 0.3) * (1 - prog(t, tgo - 0.1, tgo + 0.1)), bg=(186, 124, 72), fg=WHITE, size=40)
    pill(p, 540, 395, "ALL AT ONCE", prog(t, tgo, tgo + 0.3) * (1 - prog(t, a11 - 0.2, a11)), bg=RED, fg=WHITE, size=48)
    th = at(11, "helicopter")
    pill(p, 540, 395, "HELICOPTER MODE", prog(t, th, th + 0.3) * (1 - prog(t, tdead - 0.2, tdead)), bg=YEL, size=48)
    if t > tdead:
        pill(p, 540, 395, "WASHING MACHINE: DEAD", prog(t, tdead, tdead + 0.3), bg=RED, fg=WHITE, size=44)
    # Dave arrives
    if t >= a12 - 0.4:
        q = eo(prog(t, a12 - 0.4, a12 + 0.1))
        dx, ds = lerp(1250, 900, q), 0.8
        P.dave(p, dx, yf, ds, "shock" if t < at(12, "Ellie") else "worried", t, talk=V.talk(t, "dave"))
        tm = at(12, "fetch")
        if t > tm:
            hx, hy, hr = dave_head(dx, yf, ds, t)
            sweat(p, hx + hr * 1.05, hy - hr * .7, 1.0, t)
            pill(p, 540, 500, "DAVE ASKED FOR THE MANUAL?!", prog(t, tm, tm + 0.3), bg=PURPLE, fg=WHITE, size=36)

@V.scene(13, 15)
def vote(p, t, L):
    t_glob[0] = t
    a13, e13 = L(13); a14, e14 = L(14); a15, _ = L(15)
    if t < a14 - 0.2:
        tA, tB, tC = at(13, "A:"), at(13, "B:"), at(13, "Or C")
        P.vote_card(p, t, tA - 0.6, "WHAT ABOUT THE WASHING?", OPTIONS, gap=(tC - tA) / 2)
        return
    if t < a15 - 0.2:
        kitchen(p, t)
        washer(p, 880, 1100, 0.85, t, load=1.0, dead=True)
        k = eback(prog(t, a14 - 0.25, a14 + 0.15))
        ex, es, yf = 420, 0.95, 1150
        P.ellie(p, ex, yf, es * max(0.01, k), "grin", t, hold=None, talk=V.talk(t, "ellie"))
        if k > 0.9:
            for side, col in (("l", (90, 130, 200)), ("r", (200, 110, 150))):
                h = hand(ex, yf, es, t, ELLIE_DIMS, side)
                laundry_bag(p, h[0], h[1], 0.9, col)
                fist(p, h, ELLIE_DIMS, es)
        tn = at(14, "nothing else")
        pill(p, ex, 575, "TEAM C!", prog(t, a14 + 0.1, a14 + 0.4), bg=P.OPT_COLS["C"], size=48)
        pill(p, 540, 395, "NO PHONE = FREE HANDS", prog(t, tn, tn + 0.3), bg=PURPLE, fg=WHITE, size=40)
        return
    P.living_room(p, t, FUND / 1000)
    ceiling_beans(p, t, 10)
    m = {"dave": "worried", "sue": "happy", "ellie": "grin", "alfie": "grin", "crumbs": "happy"}
    xs, yf, sc = (170, 390, 610, 800, 975), 1130, 0.82
    P.sue(p, xs[1], yf, sc, m["sue"], t, hold="phone")
    P.dave(p, xs[0], yf, sc, m["dave"], t)
    P.ellie(p, xs[2], yf, sc * .95, m["ellie"], t, hold=None)
    P.alfie(p, xs[3], yf, sc * .95, m["alfie"], t)
    P.crumbs(p, xs[4], yf, sc * .55, m["crumbs"], t)
    pill(p, 540, 430, "COMMENT A, B OR C!", prog(t, a15 + 0.1, a15 + 0.5), bg=WHITE, size=54)
    tcr = at(15, "or Crumbs")
    if t > tcr:
        pill(p, 540, 520, "OR CRUMBS CHOOSES", prog(t, tcr, tcr + 0.3), bg=RED, fg=WHITE, size=36)
    td = at(15, "Day eleven")
    pill(p, 540, 610, "DAY 11 TOMORROW", prog(t, td, td + 0.4), bg=YEL, size=40)

if __name__ == "__main__":
    V.main()
