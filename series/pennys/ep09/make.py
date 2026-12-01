import os, sys, math, json, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P

DAY = 9
FUND_BEFORE = 313.00
FUND_MID = 273.00     # after £40 of new lights
FUND = 373.00         # A won 1-0-0: went all out (-£40 lights), won the street's £100 lights contest: +£60
VOTES = {"A": 1, "B": 0, "C": 0}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "One minute till the judging, and the Pennys' brand new lights won't turn on.", "*1 minute* till the judging, and the Pennys' brand new lights *won't turn on.*"),
    ("narrator", "You voted A, so they went all out: forty pounds of new lights.", "You voted *A*, so they went *all out*: *£40* of new lights."),
    ("narrator", "But they only work with the remote. And Crumbs eats remotes.", "But they only work with the *remote*. And Crumbs *eats remotes*."),
    ("alfie", "He's buried it! Somewhere in the garden!", "He's *buried* it! Somewhere in the *garden!*"),
    ("sue", "Nobody dig! Bev's new grass has only just come up!", "*Nobody dig!* Bev's new grass has only just come up!"),
    ("ellie", "Or, there's a button on the plug. It's in the manual.", "Or, there's a *button* on the plug. It's in the *manual*."),
    ("dave", "Manuals are for... actually, press it.", "Manuals are for... *actually*, press it."),
    ("narrator", "Click! The whole house lit up, glowing kangaroo and all, just as the judge came round the corner: Bev.", "*Click!* The whole house *lit up*, glowing *kangaroo* and all, just as the judge came round the corner: *Bev*."),
    ("narrator", "Down to two: the Pennys, or the twins, and their nine glowing tablets.", "Down to *two*: the Pennys, or the *twins*, and their *9 glowing tablets*."),
    ("narrator", "And the winner is... the Pennys! Minus forty for lights, plus a hundred pound prize: up sixty pounds!", "And the winner is... *the Pennys!* Minus £40 for lights, plus a *£100 prize*: *up £60!*"),
    ("alfie", "My kangaroo won! He's famous!", "My *kangaroo* won! He's *famous!*"),
    ("narrator", "The fund climbs to three hundred and seventy-three pounds. Happiness: up to sixty out of a hundred. House: seventy. And Ellie's no-phone week? Day two, survived.", "The fund climbs to *£373*. Happiness: up to *60/100*. House: *70/100*. And Ellie's no-phone week? *Day 2*, survived."),
    ("sue", "Lovely. So, Dave, what's tomorrow?", "Lovely. So, Dave, what's *tomorrow?*"),
    ("dave", "Er... Wednesday?", "Er... *Wednesday?*"),
    ("ellie", "It's your wedding anniversary. I haven't got a phone, and even I knew.", "It's your *wedding anniversary*. I haven't got a phone, and *even I knew*."),
    ("narrator", "A: a posh dinner out, fifty pounds. B: Dave cooks at home, ten pounds. Or C: the kids plan a surprise. Free, but chaos.", "*A*: a posh dinner out, *£50*. *B*: Dave cooks at home, *£10*. Or *C*: the kids plan a *surprise*. Free, but *chaos*."),
    ("dave", "Pick B. I do a lovely beans on toast.", "Pick *B*. I do a lovely *beans on toast*."),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day ten, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 10*, tomorrow."),
]

V = Video(
    "pennys-ep09", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
)


OPTIONS = [("A", "Posh dinner out", "-£50, SUE VERY HAPPY"),
           ("B", "Dave cooks", "-£10, BEANS ON TOAST?"),
           ("C", "Kids' surprise", "FREE, TOTAL CHAOS")]

OUT = P.OUT
PURPLE = (128, 92, 200)
TEAL = P.OPT_COLS["A"]
BULBS = [(255, 90, 95), (255, 210, 63), (61, 220, 151), (90, 170, 255), (255, 140, 200)]
BEV_JUMPER, BEV_TROUSERS, BEV_BOOTS = (92, 140, 74), (112, 86, 62), (52, 96, 62)
BEV_HAT, BEV_HAIR = (240, 130, 50), (196, 196, 204)
SKY_TOP, SKY_BOT = (12, 20, 46), (40, 58, 104)
WARM = (255, 214, 140)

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

def ellie_head(x, yf, s, t):
    hr = 72 * s
    top = yf - 160 * s - 200 * s
    return x, top - hr * .82 + math.sin(t * 2.0 + 2) * 3 * s, hr

def dave_head(x, yf, s, t):
    hr = 92 * s
    top = yf - 150 * s - 240 * s * (1 + 0.012 * math.sin(t * 2.4))
    return x, top - hr * .82 + math.sin(t * 2.0) * 4 * s, hr

def bev_hand(x, yf, s, t, side="l"):
    return hand(x, yf, s, t, (210, 220, 150), side)

def bev(p, x, yf, s=1.0, mood="happy", t=0.0, wave=0.0):
    """Bev the gardener (Day 4): green jumper, wellies, grey curls and an orange bobble hat. Non-speaking."""
    bob = math.sin(t * 2.0 + 0.5) * 4 * s
    top = P._body(p, x, yf, s, BEV_JUMPER, BEV_TROUSERS, 210 * s, 220 * s, 150 * s, wave=wave, t=t, shoe=BEV_BOOTS)
    p.line([(x, top + 10 * s), (x, yf - 150 * s)], P.shade(BEV_JUMPER, .75), 5 * s)
    for sx in (-1, 1):
        p.rr([x + sx * 55 * s - 26 * s, top + 120 * s, x + sx * 55 * s + 26 * s, top + 160 * s], 8 * s, fill=P.shade(BEV_JUMPER, .85))
    hr = 80 * s
    hy = top - hr * .82 + bob
    for sx in (-1, 1):
        P.ocircle(p, x + sx * hr * .92, hy + hr * .1, hr * .3, BEV_HAIR, ow=4, shaded=False)
    P._head(p, x, hy, hr, mood, t, 1.9, ears=False, iris=(90, 70, 50))
    p.d.chord([(x - hr * 1.06) * S, (hy - hr * 1.12) * S, (x + hr * 1.06) * S, (hy + hr * .3) * S], 180, 360, fill=OUT)
    p.d.chord([(x - hr) * S, (hy - hr * 1.06) * S, (x + hr) * S, (hy + hr * .24) * S], 180, 360, fill=BEV_HAT)
    P.orr(p, [x - hr * 1.04, hy - hr * .5, x + hr * 1.04, hy - hr * .26], hr * .1, P.shade(BEV_HAT, .85), ow=4)
    for k in range(4):
        p.line([(x - hr * .6 + k * hr * .4, hy - hr * .95), (x - hr * .6 + k * hr * .4, hy - hr * .55)], P.shade(BEV_HAT, .88), max(3, hr * .06))
    P.ocircle(p, x, hy - hr * 1.12, hr * .24, WHITE, ow=4)
    return hy, hr

def clipboard(p, x, y, s=1.0):
    p.rr([x - 46 * s, y - 62 * s, x + 46 * s, y + 62 * s], 8 * s, fill=OUT)
    p.rr([x - 41 * s, y - 57 * s, x + 41 * s, y + 57 * s], 6 * s, fill=(176, 128, 82))
    p.rect([x - 32 * s, y - 44 * s, x + 32 * s, y + 50 * s], fill=(250, 248, 238))
    p.rr([x - 18 * s, y - 66 * s, x + 18 * s, y - 46 * s], 5 * s, fill=(190, 196, 206), outline=OUT, width=2)
    for k in range(4):
        p.line([(x - 22 * s, y - 26 * s + k * 18 * s), (x + 22 * s, y - 26 * s + k * 18 * s)], (170, 170, 180), max(2, 4 * s))

def bev_with_board(p, x, yf, s, mood, t):
    hy, hr = bev(p, x, yf, s, mood, t)
    hx_, hy_ = bev_hand(x, yf, s, t, "l")
    clipboard(p, hx_ + 6 * s, hy_ - 40 * s, s * 1.1)
    P.ocircle(p, hx_, hy_, 210 * s * .18 * .6, P.SKIN, ow=4, shaded=False)
    return hy, hr

# ---------------- props ----------------
def heart(p, x, y, r, col=RED):
    for pad, c in ((4, OUT), (0, col)):
        p.circle(x - r * .5, y - r * .25, r * .55 + pad, fill=c)
        p.circle(x + r * .5, y - r * .25, r * .55 + pad, fill=c)
        p.poly([(x - r * 1.03 - pad, y - r * .05), (x + r * 1.03 + pad, y - r * .05), (x, y + r * 1.05 + pad)], c)

def remote(p, x, y, s=1.0):
    """The lights' remote (upright)."""
    p.rr([x - 28 * s - 4, y - 80 * s - 4, x + 28 * s + 4, y + 80 * s + 4], 18 * s, fill=OUT)
    p.rr([x - 28 * s, y - 80 * s, x + 28 * s, y + 80 * s], 16 * s, fill=(240, 242, 246))
    p.circle(x, y - 50 * s, 13 * s, fill=RED)
    for r in range(3):
        for cc in (-1, 1):
            p.circle(x + cc * 12 * s, y - 12 * s + r * 22 * s, 6 * s, fill=BULBS[(r * 2 + cc + 1) % 5])
    p.rr([x - 16 * s, y + 52 * s, x + 16 * s, y + 64 * s], 4 * s, fill=(190, 196, 206))

def remote_h(p, x, y, s=1.0):
    """The remote held sideways (in Crumbs' mouth)."""
    p.rr([x - 62 * s - 4, y - 18 * s - 4, x + 62 * s + 4, y + 18 * s + 4], 12 * s, fill=OUT)
    p.rr([x - 62 * s, y - 18 * s, x + 62 * s, y + 18 * s], 10 * s, fill=(240, 242, 246))
    p.circle(x - 40 * s, y, 8 * s, fill=RED)
    for k in range(3):
        p.circle(x - 10 * s + k * 18 * s, y, 5 * s, fill=BULBS[k + 1])

def manual(p, x, y, s=1.0):
    """An open instruction manual held at (x, y)."""
    p.poly([(x - 110 * s, y - 50 * s), (x, y - 36 * s), (x + 110 * s, y - 50 * s), (x + 116 * s, y + 30 * s), (x, y + 42 * s), (x - 116 * s, y + 30 * s)], OUT)
    p.poly([(x - 102 * s, y - 42 * s), (x - 4 * s, y - 30 * s), (x - 4 * s, y + 32 * s), (x - 106 * s, y + 22 * s)], (250, 248, 238))
    p.poly([(x + 4 * s, y - 30 * s), (x + 102 * s, y - 42 * s), (x + 106 * s, y + 22 * s), (x + 4 * s, y + 32 * s)], (250, 248, 238))
    for k in range(3):
        p.line([(x - 88 * s, y - 20 * s + k * 16 * s), (x - 20 * s, y - 14 * s + k * 16 * s)], (170, 170, 180), max(2, 4 * s))
    # a little plug-with-a-button diagram on the right page
    p.rr([x + 30 * s, y - 24 * s, x + 80 * s, y + 16 * s], 6 * s, outline=(120, 130, 150), width=max(2, 3 * s))
    p.circle(x + 55 * s, y - 4 * s, 10 * s, fill=RED)

def spade(p, x, yb, s=1.0, lift=0.0):
    yb = yb - lift
    P.oline(p, (x, yb - 60 * s), (x, yb - 270 * s), (176, 124, 72), 12 * s, ow=4)
    p.rr([x - 30 * s - 4, yb - 290 * s - 4, x + 30 * s + 4, yb - 268 * s + 4], 8 * s, fill=OUT)
    p.rr([x - 30 * s, yb - 290 * s, x + 30 * s, yb - 268 * s], 6 * s, fill=(176, 124, 72))
    blade = [(x - 34 * s, yb - 74 * s), (x + 34 * s, yb - 74 * s), (x + 30 * s, yb - 10 * s), (x, yb + 8 * s), (x - 30 * s, yb - 10 * s)]
    big = [(x - 40 * s, yb - 80 * s), (x + 40 * s, yb - 80 * s), (x + 36 * s, yb - 7 * s), (x, yb + 15 * s), (x - 36 * s, yb - 7 * s)]
    p.poly(big, OUT)
    p.poly(blade, (184, 190, 200))

def digital_clock(p, cx, cy, text, t, colour=RED, w=300, h=120):
    p.rr([cx - w / 2 - 6, cy - h / 2 - 6, cx + w / 2 + 6, cy + h / 2 + 6], 28, fill=OUT)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 22, fill=(24, 22, 28))
    if (t % 1.0) < 0.5:
        p.text((cx, cy + 4), text, f2("anton", int(h * 0.75)), colour)
    else:
        a, b = text.split(":")
        p.text((cx, cy + 4), a + " " + b, f2("anton", int(h * 0.75)), colour)

def mound(p, x, y, s=1.0):
    p.ell([x - 62 * s - 4, y - 30 * s - 4, x + 62 * s + 4, y + 16 * s + 4], fill=OUT)
    p.ell([x - 62 * s, y - 30 * s, x + 62 * s, y + 16 * s], fill=(110, 78, 52))
    p.ell([x - 30 * s, y - 26 * s, x + 10 * s, y - 12 * s], fill=(134, 98, 66))

def dirt_spray(p, x, y, t, d=1):
    for i in range(12):
        ph = (t * 1.8 + i / 12) % 1
        px = x + d * (20 + 200 * ph)
        py = y - 260 * ph + 300 * ph * ph
        p.circle(px, py, 9 + 5 * ((i * 7) % 3), fill=(110, 78, 52) if i % 2 else (86, 60, 40))

def sweat(p, x, y, s, t):
    for j, (dx, dy) in enumerate([(0, 0), (34, 30)]):
        yy = y + dy + ((t * 1.3 + j * .4) % 1) * 30 * s
        p.poly([(x + dx, yy - 18 * s), (x + dx - 9 * s, yy), (x + dx + 9 * s, yy)], (140, 200, 255))
        p.circle(x + dx, yy + 2 * s, 9 * s, fill=(140, 200, 255))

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

def rosette(p, cx, cy, r, k):
    """A gold winner's rosette that pops in."""
    if k <= 0: return
    r *= eback(clamp(k))
    for sx, col in ((-1, (220, 60, 70)), (1, (70, 110, 210))):
        tail = [(cx + sx * r * .15, cy + r * .4), (cx + sx * r * .65, cy + r * 1.7), (cx + sx * r * .4, cy + r * 1.55),
                (cx + sx * r * .25, cy + r * 1.8), (cx - sx * r * .1, cy + r * .5)]
        p.poly([(x + (3 if x > cx else -3), y + 3) for x, y in tail], OUT)
        p.poly(tail, col)
    for i in range(16):
        a = i / 16 * math.tau + t_glob[0] * 0.4
        p.circle(cx + math.cos(a) * r * .82, cy + math.sin(a) * r * .82, r * .3 + 4, fill=OUT)
    for i in range(16):
        a = i / 16 * math.tau + t_glob[0] * 0.4
        p.circle(cx + math.cos(a) * r * .82, cy + math.sin(a) * r * .82, r * .3, fill=YEL if i % 2 else (240, 180, 50))
    p.circle(cx, cy, r * .62 + 5, fill=OUT)
    p.circle(cx, cy, r * .62, fill=(255, 236, 160))
    if r > 40:
        p.text((cx, cy - r * .12), "1ST", f2("anton", int(r * .5)), INK)
        p.text((cx, cy + r * .3), "BEST-LIT", f2("dm", max(8, int(r * .17))), INK)

t_glob = [0.0]

def takings(p, t, x0, y0, x1, rows, total, k):
    c = eback(clamp(k))
    if c <= 0: return
    y1 = y0 + 400 * c
    p.rr([x0, y0, x1, y1], 26, fill=(250, 248, 238), shadow=True)
    if c < 0.9: return
    p.text(((x0 + x1) / 2, y0 + 50), "TONIGHT", f2("anton", 46), INK)
    p.line([(x0 + 30, y0 + 92), (x1 - 30, y0 + 92)], (190, 186, 176), 4)
    for i, (tr, lab, val, col) in enumerate(rows):
        q = eback(prog(t, tr, tr + 0.3))
        if q <= 0: continue
        y = y0 + 145 + i * 80
        p.text((x0 + 40, y), lab, f2("dm", int(38 * q) + 1), INK, anchor="lm")
        p.text((x1 - 40, y), val, f2("anton", int(46 * q) + 1), col, anchor="rm")
    tt, txt = total
    if t > tt - 0.2:
        p.line([(x0 + 30, y0 + 292), (x1 - 30, y0 + 292)], INK, 5)
    q = eback(prog(t, tt, tt + 0.35))
    if q > 0:
        p.text((x0 + 40, y0 + 345), "TOTAL", f2("anton", int(50 * q) + 1), INK, anchor="lm")
        p.text((x1 - 40, y0 + 345), txt, f2("anton", int(64 * q) + 1), (30, 160, 90), anchor="rm")

def calendar(p, cx, cy, k, heart_k=0.0):
    k = eback(clamp(k))
    if k <= 0: return
    w, h = 300 * k, 270 * k
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 22, fill=(250, 248, 238), shadow=True)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 70 * k], 22, fill=RED)
    p.rect([cx - w / 2, cy - h / 2 + 40 * k, cx + w / 2, cy - h / 2 + 70 * k], fill=RED)
    if k < 0.9: return
    for sx in (-1, 1):
        p.rr([cx + sx * 80 - 8, cy - h / 2 - 22, cx + sx * 80 + 8, cy - h / 2 + 18], 6, fill=(150, 156, 170), outline=OUT, width=3)
    p.text((cx, cy - h / 2 + 37), "TOMORROW", f2("dm", 32), WHITE)
    p.text((cx, cy + 20), "WED", f2("anton", 104), INK)
    q = eback(clamp(heart_k))
    if q > 0:
        heart(p, cx + 108, cy - 40, 34 * q)
        p.text((cx, cy + 102), "ANNIVERSARY", f2("dm", int(30 * q) + 1), RED)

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
        p.ell([bx - 9 * s, by - 6 * s, bx + 9 * s, by + 6 * s], fill=(222, 92, 44))
    for j in range(3):   # steam
        q = (t_glob[0] * 0.8 + j / 3) % 1
        sx = x - 30 * s + j * 30 * s
        p.line([(sx, y - 50 * s - q * 70 * s), (sx + 8 * s, y - 70 * s - q * 70 * s)], (230, 230, 236), max(3, 6 * s))

# ---------------- lights ----------------
def bulb(p, x, y, col, t, i, r=11, on=1.0):
    p.circle(x, y, r + 3, fill=OUT)
    if on <= 0:
        p.circle(x, y, r, fill=(72, 74, 88))
        return
    tw = 0.6 + 0.4 * math.sin(t * 6 + i * 2.1)
    c = mix((72, 74, 88), mix(shade(col, .6), col, tw), on)
    p.circle(x, y, r, fill=c)
    p.circle(x - r * .3, y - r * .3, r * .3, fill=tint(c, .7))

def along(pts, step):
    """Points every `step` px along a polyline."""
    out = []
    carry = step / 2
    for a, b in zip(pts[:-1], pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        d = carry
        while d < seg:
            u = d / seg
            out.append((lerp(a[0], b[0], u), lerp(a[1], b[1], u)))
            d += step
        carry = d - seg
    return out

def light_run(p, pts, t, on_fn, r=10, step=42, behind=(70, 60, 72), seed=0, sag=0.0, wire=True):
    """A string of bulbs along a polyline. on_fn(x) -> 0..1 for each bulb."""
    bulbs = along(pts, step)
    if sag:
        bulbs = [(x, y + sag * abs(math.sin(math.pi * k / 3))) for k, (x, y) in enumerate(bulbs)]
    if wire and len(bulbs) > 1:
        p.line(bulbs, OUT, 6)
        p.line(bulbs, (40, 96, 60), 3)
    with p.flat():
        for k, (x, y) in enumerate(bulbs):
            o = on_fn(x)
            if o > 0:
                col = BULBS[(k + seed) % 5]
                p.circle(x, y, r * 2.7, fill=mix(behind, col, 0.22 * o))
                p.circle(x, y, r * 1.8, fill=mix(behind, col, 0.42 * o))
    for k, (x, y) in enumerate(bulbs):
        bulb(p, x, y, BULBS[(k + seed) % 5], t, k + seed, r, on_fn(x))

ROO = [(-190, -170), (-150, -197), (-120, -214), (-104, -226), (-95, -300), (-72, -222), (-55, -196), (-40, -150),
       (20, -110), (90, -40), (120, 40), (130, 90), (290, 168), (272, 186), (110, 132), (90, 166), (80, 182),
       (-60, 186), (-62, 166), (10, 150), (-10, 80), (-60, 30), (-90, -40), (-110, -58), (-152, -28), (-154, -50),
       (-116, -86), (-110, -120), (-150, -150), (-190, -158)]

def bulb_kangaroo(p, cx, cy, s, t, k=1.0, on=1.0, behind=(40, 82, 56)):
    """Alfie's glowing kangaroo made of fairy lights."""
    if k <= 0: return
    s *= eback(clamp(k))
    pts = [(cx + x * s, cy + y * s) for x, y in ROO]
    loop = pts + [pts[0]]
    p.line(loop, OUT, max(4, 16 * s))
    p.poly(pts, mix((70, 70, 80), (255, 228, 160), on))
    p.poly([(cx + x * s * .82 + 8 * s, cy + y * s * .82 + 10 * s) for x, y in ROO], mix((84, 84, 96), (255, 240, 196), on))
    p.line(loop, (40, 110, 60), max(2, 5 * s))
    n = 0
    for a, b in zip(loop[:-1], loop[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        m = max(1, int(seg / (46 * s)))
        for j in range(m):
            u = j / m
            bulb(p, lerp(a[0], b[0], u), lerp(a[1], b[1], u), BULBS[n % len(BULBS)], t, n, r=max(3, 9 * s), on=on)
            n += 1
    p.circle(cx - 128 * s, cy - 182 * s, 10 * s, fill=OUT)

def light_string(p, x0, x1, y, t, sag=36, n=15):
    pts = [(lerp(x0, x1, k / 24), y + sag * math.sin(math.pi * (k / 24 * 3 % 1))) for k in range(25)]
    p.line(pts, OUT, 8)
    p.line(pts, (40, 110, 60), 4)
    for i in range(n):
        u = (i + 0.5) / n
        x = lerp(x0, x1, u)
        yy = y + sag * math.sin(math.pi * (u * 3 % 1)) + 14
        bulb(p, x, yy, BULBS[i % len(BULBS)], t, i, r=10)

# ---------------- the street at night ----------------
STARS = [(90, 340), (230, 430), (330, 350), (470, 420), (600, 340), (700, 410), (880, 470), (1000, 350), (420, 520), (980, 520)]

def sky(p, top, bot, y0=300, y1=1000):
    n = 12
    with p.flat():
        for i in range(n):
            c = mix(top, bot, i / (n - 1))
            p.rect([0, y0 + (y1 - y0) * i / n, 1080, y0 + (y1 - y0) * (i + 1) / n + 1], fill=c)

def night_sky(p, t, y1=1000):
    sky(p, SKY_TOP, SKY_BOT, 300, y1)
    for i, (sx, sy) in enumerate(STARS):
        sparkle(p, sx, sy, 4 + 5 * pulse(t + i * 0.37, 1.4), fill=(250, 240, 200))
    p.circle(160, 390, 40, fill=(240, 236, 212))
    for dx, dy, rr in [(-0.3, -0.25, 0.22), (0.25, 0.1, 0.16), (-0.1, 0.38, 0.12)]:
        p.circle(160 + dx * 40, 390 + dy * 40, rr * 40, fill=(214, 208, 184))

GRASS_TUFTS = [(80, 1060), (190, 1120), (300, 1040), (420, 1100), (520, 1150), (800, 1050), (900, 1130), (990, 1070), (360, 1140), (240, 1030)]

def lawn(p, t, glow=0.0):
    g = mix((38, 78, 54), (70, 120, 70), glow * 0.5)
    p.rect([0, 1000, 1080, 1170], fill=g)
    p.poly([(626, 1000), (714, 1000), (770, 1170), (570, 1170)], mix((80, 82, 94), (130, 120, 110), glow * .5))
    for i, (gx, gy) in enumerate(GRASS_TUFTS):          # Bev's new grass, just come up
        c = mix((80, 150, 84), (120, 200, 110), glow * .5)
        for dx, h in ((-8, 16), (0, 22), (8, 15)):
            p.line([(gx + dx, gy), (gx + dx * 1.4, gy - h)], c, 4)

def house_front(p, t, lit=0.0, tc=None, sweep=0.6):
    """The Pennys' terraced house at night with all its new lights.
    lit: 0..1 for every bulb, or tc: the click time (bulbs come on left to right over `sweep` s)."""
    def on_fn(x):
        if tc is None: return lit
        return clamp((t - tc - sweep * (x - 100) / 880) / 0.12)
    glow = lit if tc is None else clamp((t - tc) / (sweep + 0.12))
    night_sky(p, t)
    wall = mix((104, 72, 76), (168, 112, 98), glow * 0.55)
    roof = mix((50, 44, 60), (84, 66, 80), glow * 0.5)
    # the neighbours either side (it's a terrace)
    for x0, x1, col in ((0, 130, (78, 70, 92)), (950, 1080, (90, 80, 70))):
        p.rect([x0, 560, x1, 600], fill=(46, 40, 54))
        p.rect([x0, 598, x1, 1000], fill=col)
        p.rr([x0 + 22, 650, x1 - 22, 750], 6, fill=(30, 40, 70))
        p.rr([x0 + 22, 810, x1 - 22, 920], 6, fill=(30, 40, 70))
    # chimney + roof
    p.rect([742, 404, 806, 474], fill=OUT)
    p.rect([748, 410, 800, 474], fill=shade(wall, .85))
    for cxp in (762, 786):
        p.rect([cxp - 8, 392, cxp + 8, 412], fill=(150, 90, 70))
    p.poly([(102, 600), (224, 460), (856, 460), (978, 600)], OUT)
    p.poly([(112, 594), (230, 468), (850, 468), (968, 594)], roof)
    for y in range(492, 594, 24):
        u = (y - 468) / 126
        p.line([(230 - 118 * u + 6, y), (850 + 118 * u - 6, y)], shade(roof, .82), 3)
    # walls
    p.rect([130, 594, 950, 1000], fill=wall)
    for y in range(628, 1000, 34):
        p.line([(132, y), (948, y)], shade(wall, .9), 2)
    glass = mix((36, 52, 90), WARM, 0.18 + 0.62 * glow)
    frame = mix((150, 146, 140), (236, 230, 216), glow)
    for (x0, y0, x1, y1) in ((220, 640, 420, 750), (660, 640, 860, 750), (190, 790, 480, 930)):
        p.rr([x0 - 8, y0 - 8, x1 + 8, y1 + 8], 6, fill=frame)
        p.rect([x0, y0, x1, y1], fill=glass)
        p.rect([(x0 + x1) / 2 - 4, y0, (x0 + x1) / 2 + 4, y1], fill=frame)
        p.rect([x0, (y0 + y1) / 2 - 4, x1, (y0 + y1) / 2 + 4], fill=frame)
        p.rect([x0 - 14, y1 + 4, x1 + 14, y1 + 18], fill=frame)
    # door
    p.rr([606, 778, 734, 1004], 10, fill=OUT)
    p.rr([614, 786, 726, 1000], 8, fill=mix((34, 70, 58), (50, 110, 90), glow))
    p.rect([630, 806, 710, 880], fill=shade(mix((34, 70, 58), (50, 110, 90), glow), .8))
    p.circle(708, 900, 7, fill=YEL)
    p.rr([636, 744, 704, 774], 6, fill=glass)
    lawn(p, t, glow)
    # the new lights
    light_run(p, [(112, 594), (230, 468), (850, 468), (968, 594)], t, on_fn, r=10, step=44, behind=roof, seed=0)
    light_run(p, [(118, 604), (962, 604)], t, on_fn, r=10, step=40, behind=wall, seed=2, sag=16)
    light_run(p, [(598, 1000), (598, 770), (742, 770), (742, 1000)], t, on_fn, r=9, step=38, behind=wall, seed=1)
    for (x0, y0, x1) in ((212, 630, 428), (652, 630, 868), (182, 778, 488)):
        light_run(p, [(x0, y0), (x1, y0)], t, on_fn, r=8, step=36, behind=wall, seed=3, wire=False)
    return on_fn, glow

def mini_house(p, x0, x1, top, base, wall, t, kind, lit=1.0, pings=0.0):
    """A small house front for the side-by-side final. kind: 'pennys' or 'twins'."""
    w = x1 - x0
    cx = (x0 + x1) / 2
    wall = mix(shade(wall, .7), wall, lit)
    p.poly([(x0 - 14, top + 80), (x0 + 50, top), (x1 - 50, top), (x1 + 14, top + 80)], OUT)
    p.poly([(x0 - 6, top + 76), (x0 + 54, top + 8), (x1 - 54, top + 8), (x1 + 6, top + 76)], (64, 54, 70))
    p.rect([x0, top + 76, x1, base], fill=wall)
    for y in range(int(top + 106), int(base), 30):
        p.line([(x0 + 2, y), (x1 - 2, y)], shade(wall, .9), 2)
    p.rr([cx - 34, base - 150, cx + 34, base], 8, fill=OUT)
    p.rr([cx - 28, base - 144, cx + 28, base], 6, fill=(40, 80, 66) if kind == "pennys" else (70, 60, 120))
    if kind == "pennys":
        for (wx0, wx1) in ((x0 + 30, cx - 50), (cx + 50, x1 - 30)):
            p.rr([wx0 - 6, top + 110, wx1 + 6, top + 210], 6, fill=(236, 230, 216))
            p.rect([wx0, top + 116, wx1, top + 204], fill=WARM)
        p.rr([x0 + 24, base - 160, cx - 50, base - 50], 6, fill=(236, 230, 216))
        p.rect([x0 + 30, base - 154, cx - 56, base - 56], fill=WARM)
        on = lambda x: lit
        light_run(p, [(x0 - 6, top + 76), (x0 + 54, top + 8), (x1 - 54, top + 8), (x1 + 6, top + 76)], t, on, r=8, step=34, behind=(64, 54, 70))
        light_run(p, [(x0 + 4, top + 86), (x1 - 4, top + 86)], t, on, r=8, step=32, behind=wall, seed=2, sag=12)
        light_run(p, [(cx - 44, base), (cx - 44, base - 160), (cx + 44, base - 160), (cx + 44, base)], t, on, r=7, step=30, behind=wall, seed=1)
    else:
        # one big window full of glowing tablets
        wx0, wy0, wx1, wy1 = x0 + 30, top + 110, x1 - 30, base - 170
        p.rr([wx0 - 8, wy0 - 8, wx1 + 8, wy1 + 8], 8, fill=(236, 230, 216))
        p.rect([wx0, wy0, wx1, wy1], fill=(30, 40, 66))
        gw, gh = (wx1 - wx0) / 3, (wy1 - wy0) / 3
        for i in range(9):
            r_, c_ = divmod(i, 3)
            tcx, tcy = wx0 + gw * (c_ + .5), wy0 + gh * (r_ + .5)
            tablet(p, tcx, tcy, gw * .72, gh * .72, t, i, glow=1.0, bg=(30, 40, 66), ping=clamp(pings - i * 0.08) if pings else 0)
        p.rr([x0 + 24, base - 140, cx - 50, base - 40], 6, fill=(236, 230, 216))
        p.rect([x0 + 30, base - 134, cx - 56, base - 46], fill=(200, 210, 255))

def tablet(p, cx, cy, w, h, t, i, glow=1.0, ping=0.0, bg=(176, 190, 214)):
    """A glowing tablet with a little cartoon bouncing on its screen (from Day 8)."""
    col = BULBS[i % len(BULBS)]
    if glow > 0:
        a = glow * (0.85 + 0.15 * math.sin(t * 5 + i))
        with p.flat():
            for j, g in enumerate((14, 8)):
                p.rr([cx - w / 2 - g, cy - h / 2 - g, cx + w / 2 + g, cy + h / 2 + g], 10 + g, fill=mix(bg, tint(col, .45), a * (0.3 + 0.2 * j)))
    p.rr([cx - w / 2 - 3, cy - h / 2 - 3, cx + w / 2 + 3, cy + h / 2 + 3], 8, fill=OUT)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 6, fill=(30, 34, 44))
    m = max(4, min(w, h) * .1)
    sx0, sy0, sx1, sy1 = cx - w / 2 + m, cy - h / 2 + m, cx + w / 2 - m, cy + h / 2 - m
    p.rect([sx0, sy0, sx1, sy1], fill=mix(tint(col, .55), (255, 255, 255), 0.25 * glow))
    r = min(w, h) * .13
    bx = cx + (w / 2 - m - r) * math.sin(t * 2.3 + i * 1.7)
    by = sy1 - r - abs(math.sin(t * 4.6 + i)) * (sy1 - sy0) * .5
    p.circle(bx, by, r, fill=col)
    if ping > 0:
        q = eback(clamp(ping))
        p.circle(cx + w / 2, cy - h / 2, 12 * q + 3, fill=OUT)
        p.circle(cx + w / 2, cy - h / 2, 12 * q, fill=RED)

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    t1 = at(1, "forty")
    t2 = at(9, "plus a hundred")
    f = FUND_BEFORE + (FUND_MID - FUND_BEFORE) * eo(prog(t, t1, t1 + 0.8))
    f += (FUND - FUND_MID) * eo(prog(t, t2, t2 + 1.2))
    P.hud(p, DAY, f)
    kb = prog(t, 2.6, 3.0)
    if kb > 0:
        pill(p, 820, 192, "ELLIE: NO PHONE, DAY 3/7", kb, bg=PURPLE, fg=WHITE, size=24)

# ---------------- timings ----------------
def T_CLICK():
    return V.L(7)[0] + 0.05

def MOUNDS():
    a3, _ = V.L(3)
    return [(a3 + 0.3 + k * 0.4, x, y) for k, (x, y) in enumerate([(330, 1105), (560, 1050), (470, 1150), (760, 1120)])]

@V.sounds
def sounds(L):
    out = [(0.02, "thud"), (0.36, "pop"), (0.8, "pop"), (2.2, "whoosh")]
    out += [(at(0, "won't"), "thud"), (at(0, "won't") + 0.3, "boing")]
    a1, _ = L(1)
    out += [(a1 + 0.2, "pop"), (a1 + 0.4, "pop"), (a1 + 0.6, "pop"), (at(1, "all out"), "ding"), (at(1, "forty"), "cash")]
    out += [(at(2, "remote"), "pop"), (at(2, "Crumbs"), "whoosh"), (at(2, "eats"), "boing")]
    out += [(L(3)[0] + 0.05, "thud")] + [(m[0], "pop") for m in MOUNDS()]
    out += [(L(4)[0] + 0.05, "thud"), (at(4, "grass"), "ding")]
    out += [(at(5, "button"), "ding"), (at(5, "manual"), "whoosh"), (at(5, "manual") + 0.2, "pop")]
    out += [(L(6)[0] + 0.1, "boing"), (at(6, "actually"), "pop")]
    tc = T_CLICK()
    out += [(tc, "pop"), (tc + 0.1, "ding"), (tc + 0.35, "ding"), (tc + 0.6, "ding"), (at(7, "kangaroo"), "pop"), (at(7, "judge"), "whoosh"), (at(7, "Bev"), "ding")]
    out += [(L(8)[0] + 0.1, "whoosh"), (at(8, "twins"), "pop"), (at(8, "tablets"), "ding")]
    out += [(L(9)[0] + 0.1, "thud"), (L(9)[0] + 0.6, "thud"), (at(9, "the Pennys"), "ding"), (at(9, "the Pennys") + 0.1, "cash"),
            (at(9, "Minus"), "pop"), (at(9, "plus"), "pop"), (at(9, "up sixty"), "cash")]
    out += [(L(10)[0] + 0.05, "boing"), (at(10, "famous"), "ding")]
    out += [(at(11, "climbs"), "cash"), (at(11, "Happiness") + 0.6, "ding"), (at(11, "House"), "pop"), (at(11, "survived"), "ding")]
    out += [(L(12)[0] + 0.1, "pop"), (at(12, "tomorrow"), "ding")]
    out += [(L(13)[0] + 0.05, "boing")]
    out += [(at(14, "anniversary"), "thud"), (at(14, "anniversary") + 0.3, "pop"), (at(14, "even I"), "ding")]
    out += [(at(15, "A:"), "pop"), (at(15, "B:") - 0.1, "pop"), (at(15, "Or C") - 0.1, "pop")]
    out += [(L(16)[0] + 0.1, "ding"), (at(16, "beans"), "pop")]
    out += [(L(17)[0] + 0.1, "pop"), (at(17, "or Crumbs"), "boing"), (at(17, "Day ten"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0)
def hook(p, t, L):
    t_glob[0] = t
    tw = at(0, "won't")
    house_front(p, t, lit=0.0)
    digital_clock(p, 840, 380, "6:59", t, w=250, h=110)
    # the family on the lawn, waiting
    k = eback(prog(t, 2.3, 2.7))
    s = 0.55 * max(0.01, k)
    yf = 1150
    mood = "worried" if t > tw else "neutral"
    P.sue(p, 330, yf, s, mood, t)
    P.dave(p, 180, yf, s, mood, t)
    P.ellie(p, 480, yf, s * .95, "shock" if t > tw else "neutral", t, hold=None)
    P.alfie(p, 860, yf, s * .95, "worried" if t > tw else "grin", t)
    P.crumbs(p, 990, yf, s * .55, "happy", t)
    pill(p, 400, 400, "JUDGING AT 7PM", prog(t, 2.8, 3.1) * (1 - prog(t, tw - 0.2, tw)), bg=YEL, size=34)
    if t > tw:
        pill(p, 400, 400, "LIGHTS: OFF", prog(t, tw, tw + 0.3), bg=RED, fg=WHITE, size=44)
    # title card: on screen from the first frame, then it slides away
    out_k = eio(prog(t, 2.2, 2.7))
    if out_k < 1:
        y0, dx2 = 560, -1200 * out_k
        p.rect([0 + dx2, y0, 1080 + dx2, y0 + 430], fill=(11, 18, 32, 235))
        k1 = eback(prog(t, 0.0, 0.35)); k2 = eback(prog(t, 0.3, 0.65)); k3 = eback(prog(t, 0.8, 1.15))
        if k1 > 0: p.text((540 + dx2, y0 + 110), "DAY 9", f2("anton", max(10, int(180 * k1))), YEL)
        if k2 > 0: p.text((540 + dx2, y0 + 250), "JUDGING NIGHT", f2("anton", max(10, int(96 * k2))), WHITE)
        if k3 > 0: p.text((540 + dx2, y0 + 355), "1 MINUTE TO GO. THE LIGHTS WON'T WORK.", f2("dm", max(8, int(40 * k3))), (255, 190, 120))

@V.scene(1)
def result(p, t, L):
    t_glob[0] = t
    a1, e1 = L(1)
    p.text((540, 360), "YOUR VOTES", f2("anton", 72), YEL)
    P.result_bars(p, t, a1 - 0.1, VOTES, top=440)
    labels = ["GO ALL OUT", "HOMEMADE LIGHTS", "HOT CHOCOLATE STALL"]
    for i, lab in enumerate(labels):
        k = prog(t, a1 + 0.1 + i * 0.2, a1 + 0.4 + i * 0.2)
        if k > 0:
            p.text((560, 440 + i * 150 + 55), lab, f2("dm", 36), INK if i == 0 else WHITE)
    pill(p, 540, 925, "A WINS: 1 VOTE TO 0", prog(t, a1 + 0.9, a1 + 1.2), bg=TEAL, size=40)
    pill(p, 540, 1025, "FOLLOW: A NEW EPISODE EVERY DAY", prog(t, a1 + 0.5, a1 + 0.8), bg=YEL, size=36)
    pill(p, 540, 1110, "NEW HERE? START AT DAY 1 ON MY PROFILE", prog(t, a1 + 1.4, a1 + 1.7), bg=WHITE, size=30)

@V.scene(2, 4)
def remote_gone(p, t, L):
    t_glob[0] = t
    a2, e2 = L(2); a3, e3 = L(3); a4, e4 = L(4)
    house_front(p, t, lit=0.0)
    yf = 1150
    tr, tcr = at(2, "remote"), at(2, "Crumbs")
    # Crumbs dashes in and takes the remote
    cq = eo(prog(t, tcr - 0.2, tcr + 0.4))
    cs = 0.5
    cx = lerp(1250, 640, cq)
    if t >= a3:
        cx = 640 + math.sin(t * 9) * 6
    hx, hy = cx - 110 * cs, yf - 190 * cs
    # mounds of earth: buried somewhere
    for (tm, mx, my) in MOUNDS():
        q = eback(prog(t, tm, tm + 0.3))
        if q > 0:
            mound(p, mx, my, 0.8 * q)
            if t < a4:
                pill(p, mx, my - 60, "?", prog(t, tm + 0.1, tm + 0.35), bg=WHITE, size=34)
    # the remote: big, then in Crumbs' mouth
    rk = eback(prog(t, tr - 0.2, tr + 0.2))
    fly = eio(prog(t, tcr + 0.2, tcr + 0.6))
    if rk > 0 and t < a3 + 0.2:
        if fly < 1:
            remote(p, lerp(540, hx, fly), lerp(720, hy + 50 * cs, fly), lerp(1.7, 0.4, fly) * rk)
    if a3 <= t < a3 + 1.6:
        dirt_spray(p, hx - 10, yf - 40, t, d=-1)
    if cq > 0:
        P.crumbs(p, cx, yf, cs, "happy", t)
        if fly >= 1 and t < a3 + 0.2:
            remote_h(p, hx, hy + 52 * cs, 0.8)
    pill(p, 540, 395, "LIGHTS: REMOTE ONLY", prog(t, tr, tr + 0.3) * (1 - prog(t, tcr, tcr + 0.2)), bg=WHITE, size=40)
    pill(p, 540, 395, "REMOTES TAKEN THIS YEAR: 4", prog(t, at(2, "eats"), at(2, "eats") + 0.3) * (1 - prog(t, a3 - 0.2, a3)), bg=RED, fg=WHITE, size=36)
    # Alfie
    if t >= a3 - 0.4:
        q = eo(prog(t, a3 - 0.4, a3))
        P.alfie(p, lerp(-150, 170, q), yf, 0.72, "shock", t, wave=1 if t < a4 else 0, talk=V.talk(t, "alfie"))
        pill(p, 540, 395, "BURIED. SOMEWHERE.", prog(t, at(3, "Somewhere"), at(3, "Somewhere") + 0.3) * (1 - prog(t, a4 - 0.2, a4)), bg=(150, 230, 160), size=40)
    # Sue and Dave
    if t >= a4 - 0.35:
        q = eo(prog(t, a4 - 0.35, a4))
        P.sue(p, 410, yf, 0.72 * max(0.01, q), "shock", t, wave=1, talk=V.talk(t, "sue"))
        dx_ = lerp(1200, 875, q)
        ds = 0.7
        rh = hand(dx_, yf, ds, t, DAVE_DIMS, "r")
        spade(p, rh[0] + 8, rh[1] + 150 * ds, ds, lift=0)
        P.dave(p, dx_, yf, ds, "shock" if t > a4 + 0.3 else "grin", t)
        pill(p, 540, 395, "NOBODY DIG!", prog(t, a4, a4 + 0.3), bg=RED, fg=WHITE, size=50)
        tg = at(4, "grass")
        if t > tg:
            pill(p, 540, 500, "BEV'S NEW GRASS", prog(t, tg, tg + 0.3), bg=(150, 230, 160), size=34)

@V.scene(5, 6)
def plug(p, t, L):
    t_glob[0] = t
    a5, e5 = L(5); a6, e6 = L(6)
    # close-up by the front door: brick wall, the outdoor socket, the lights' plug with its button
    wall = (104, 72, 76)
    p.rect([0, 300, 1080, 1010], fill=wall)
    for i, y in enumerate(range(330, 1010, 44)):
        p.line([(0, y), (1080, y)], shade(wall, .88), 3)
        off = 0 if i % 2 else 60
        for x in range(off, 1080, 120):
            p.line([(x, y), (x, y + 44)], shade(wall, .88), 3)
    p.rect([0, 1010, 1080, 1170], fill=(70, 70, 80))
    light_run(p, [(40, 340), (1040, 340)], t, lambda x: 0.0, r=12, step=56, behind=wall, sag=22)
    # socket + cable + plug box
    bx, by = 540, 700
    P.orr(p, [bx - 70, 450, bx + 70, 560], 12, (220, 222, 228), ow=5)
    for sx in (-20, 20):
        p.rect([bx + sx - 6, 488, bx + sx + 6, 512], fill=OUT)
    p.line([(bx, 560), (bx, by - 80)], OUT, 14)
    p.line([(bx, 560), (bx, by - 80)], (40, 96, 60), 8)
    P.orr(p, [bx - 110, by - 80, bx + 110, by + 80], 22, (236, 238, 244), ow=6)
    p.line([(bx + 110, by), (1080, by + 40)], OUT, 14)
    p.line([(bx + 110, by), (1080, by + 40)], (40, 96, 60), 8)
    tb = at(5, "button")
    pulse_k = prog(t, tb, tb + 0.3)
    ring = 46 + 10 * pulse_k * (0.5 + 0.5 * math.sin(t * 8))
    if pulse_k > 0:
        with p.flat():
            p.circle(bx, by, ring + 22, fill=mix((236, 238, 244), YEL, 0.5 * pulse_k))
    p.circle(bx, by, 48, fill=OUT)
    p.circle(bx, by, 42, fill=RED)
    p.arc([bx - 30, by - 30, bx + 30, by + 30], 200, 250, tint(RED, .5), 6)
    p.text((bx, by + 2), "ON", f2("anton", 38), WHITE)
    pill(p, bx, 620, "ON / OFF", 1.0, bg=WHITE, size=24)
    # Ellie with the manual
    ex, yf = 230, 1150
    tm = at(5, "manual")
    P.ellie(p, ex, yf, 0.9, "neutral" if t < tm else "happy", t, hold=None, talk=V.talk(t, "ellie"))
    if t >= tm:
        hl = hand(ex, yf, 0.9, t, ELLIE_DIMS, "l"); hr_ = hand(ex, yf, 0.9, t, ELLIE_DIMS, "r")
        q = eback(prog(t, tm, tm + 0.3))
        if q > 0:
            manual(p, (hl[0] + hr_[0]) / 2, hl[1] - 14, 0.8 * q)
            P.ocircle(p, hl[0], hl[1], 9, P.SKIN, ow=4, shaded=False)
            P.ocircle(p, hr_[0], hr_[1], 9, P.SKIN, ow=4, shaded=False)
        pill(p, 265, 640, "THE MANUAL. AGAIN.", prog(t, tm, tm + 0.3), bg=WHITE, size=30)
    # Dave
    dx = 860
    dmood = "neutral" if t < a6 else ("grin" if t < at(6, "actually") else "shock")
    if t > at(6, "press"):
        dmood = "happy"
    P.dave(p, dx, yf, 0.85, dmood, t, talk=V.talk(t, "dave"))
    pill(p, 540, 395, "A BUTTON ON THE PLUG", prog(t, tb, tb + 0.3) * (1 - prog(t, a6 - 0.2, a6)), bg=YEL, size=40)
    if t >= a6:
        hx, hy, hr = dave_head(dx, yf, 0.85, t)
        ta = at(6, "actually")
        pill(p, 540, 395, "MANUALS ARE FOR...", prog(t, a6, a6 + 0.3) * (1 - prog(t, ta - 0.1, ta)), bg=WHITE, size=40)
        pill(p, 540, 395, "...ACTUALLY, PRESS IT!", prog(t, ta, ta + 0.3), bg=YEL, size=40)
        tp = at(6, "press")
        if t > tp:
            q = eio(prog(t, tp, tp + 0.5))
            p.arrow((lerp(330, 420, q), 820), (lerp(380, 478, q), 740), WHITE, width=12, head=36)

@V.scene(7)
def lights_on(p, t, L):
    t_glob[0] = t
    a7, e7 = L(7)
    tc = T_CLICK()
    house_front(p, t, tc=tc)
    tk = at(7, "kangaroo")
    on_k = clamp((t - tc - 0.5) / 0.3)
    bulb_kangaroo(p, 330, 1015, 0.48, t, 1.0, on_k)
    if t > tc:
        for j in range(6):
            ang = t * 1.6 + j * 1.05
            sparkle(p, 540 + 420 * math.cos(ang), 720 + 260 * math.sin(ang), 10 + 6 * pulse(t + j, 0.9), fill=WHITE)
    yf = 1150
    P.crumbs(p, 140, yf, 0.4, "happy", t)
    P.alfie(p, 560, yf, 0.6, "shock" if t < tc + 0.3 else "grin", t, wave=1 if t > tc else 0)
    pill(p, 540, 395, "CLICK!", prog(t, tc, tc + 0.25) * (1 - prog(t, tk - 0.3, tk)), bg=YEL, size=56)
    pill(p, 330, 810, "GLOWING KANGAROO", prog(t, tk, tk + 0.3), bg=YEL, size=30)
    tj, tb = at(7, "judge"), at(7, "Bev")
    if t > tj - 0.3:
        q = eo(prog(t, tj - 0.3, tj + 0.5))
        bev_with_board(p, lerp(1200, 880, q), yf, 0.56, "happy", t)
        pill(p, 540, 395, "THE JUDGE: BEV", prog(t, tb, tb + 0.3), bg=(240, 130, 50), fg=WHITE, size=44)

@V.scene(8)
def final_two(p, t, L):
    t_glob[0] = t
    a8, e8 = L(8)
    night_sky(p, t, 1010)
    p.rect([0, 1000, 1080, 1170], fill=(38, 78, 54))
    p.rect([0, 990, 1080, 1010], fill=(80, 82, 94))
    kl = eback(prog(t, a8 - 0.2, a8 + 0.2))
    kr = eback(prog(t, at(8, "twins") - 0.2, at(8, "twins") + 0.2))
    if kl > 0:
        mini_house(p, 80, 500, 520 + 400 * (1 - kl), 990, (168, 112, 98), t, "pennys", 1.0)
    if kr > 0:
        tt = at(8, "tablets")
        mini_house(p, 580, 1000, 520 + 400 * (1 - kr), 990, (150, 170, 196), t, "twins", 1.0, pings=prog(t, tt, tt + 1.2) if t > tt else 0.0)
    vs = eback(prog(t, at(8, "or"), at(8, "or") + 0.3))
    if vs > 0:
        p.circle(540, 700, 56 * vs + 5, fill=OUT)
        p.circle(540, 700, 56 * vs, fill=YEL)
        if vs > 0.8: p.text((540, 702), "VS", f2("anton", 56), INK)
    pill(p, 290, 1070, "THE PENNYS", kl, bg=WHITE, size=34)
    pill(p, 790, 1070, "THE TWINS, No. 22", kr, bg=WHITE, size=30)
    pill(p, 540, 395, "DOWN TO 2", prog(t, a8, a8 + 0.3), bg=YEL, size=44)
    tt = at(8, "tablets")
    pill(p, 790, 470, "9 GLOWING TABLETS", prog(t, tt, tt + 0.3), bg=RED, fg=WHITE, size=30)
    bev_with_board(p, 540, 1160, 0.4, "neutral", t)

@V.scene(9, 10)
def winner(p, t, L):
    t_glob[0] = t
    a9, e9 = L(9); a10, e10 = L(10)
    tw, tm, tp, tu = at(9, "the Pennys"), at(9, "Minus"), at(9, "plus"), at(9, "up sixty")
    if t < a10 - 0.2:
        house_front(p, t, lit=1.0)
        yf = 1150
        bev_with_board(p, 540, yf, 0.6, "neutral" if t < tw else "grin", t)
        if t < tw:
            pill(p, 540, 395, "AND THE WINNER IS...", prog(t, a9, a9 + 0.3), bg=WHITE, size=44)
        else:
            confetti(p, t, tw)
            rk = prog(t, tw, tw + 0.4)
            up = eio(prog(t, tm - 0.3, tm + 0.2))
            rosette(p, lerp(540, 850, up), lerp(660, 510, up), lerp(150, 85, up), rk)
            pill(p, lerp(540, 380, up), lerp(395, 430, up), "THE PENNYS WIN!", prog(t, tw, tw + 0.3), bg=YEL, size=lerp(50, 40, up))
            rows = [(tm, "NEW LIGHTS", "-£40", RED), (tp, "LIGHTS PRIZE", "+£100", (30, 160, 90))]
            takings(p, t, 110, 690, 970, rows, (tu, "+£60"), prog(t, tm - 0.2, tm + 0.3))
            P.money_pop(p, t, tu, "+£60", x=430, y=670)
        return
    # Alfie and his famous kangaroo
    house_front(p, t, lit=1.0)
    yf = 1150
    bulb_kangaroo(p, 730, 990, 0.62, t, 1.0, 1.0)
    rosette(p, 700, 920, 46, 1.0)
    for j in range(7):
        ang = t * 2 + j * .9
        sparkle(p, 730 + 230 * math.cos(ang), 880 + 170 * math.sin(ang), 12, fill=YEL)
    P.alfie(p, 290, yf, 0.92, "grin", t, wave=1, talk=V.talk(t, "alfie"))
    tf = at(10, "famous")
    pill(p, 730, 640, "MY KANGAROO WON!", prog(t, a10, a10 + 0.3), bg=(150, 230, 160), size=36)
    pill(p, 540, 395, "FAMOUS KANGAROO", prog(t, tf, tf + 0.3), bg=YEL, size=44)

@V.scene(11)
def stats(p, t, L):
    t_glob[0] = t
    a11, e11 = L(11)
    P.stats_panel(p, t, a11 - 0.2, [("MONEY", 37.3, GREEN, "£373.00"), ("HAPPINESS", 60, YEL, "60/100"), ("HOUSE", 70, ORANGE, "70/100")])
    tj = at(11, "climbs")
    pill(p, 540, 400, "+£60: BEST-LIT HOUSE", prog(t, tj, tj + 0.3), bg=GREEN, size=40)
    th = at(11, "Happiness") + 0.6
    pill(p, 540, 1000, "HAPPINESS +10  ·  HOUSE +5", prog(t, th, th + 0.3), bg=YEL, size=34)
    ts = at(11, "Day two")
    pill(p, 540, 1095, "ELLIE'S NO-PHONE DAY 2/7: SURVIVED", prog(t, ts, ts + 0.3), bg=PURPLE, fg=WHITE, size=30)

@V.scene(12, 14)
def anniversary(p, t, L):
    t_glob[0] = t
    a12, e12 = L(12); a13, e13 = L(13); a14, e14 = L(14)
    P.living_room(p, t, FUND / 1000)
    yf = 1150
    ta = at(14, "anniversary")
    calendar(p, 540, 500, prog(t, at(12, "tomorrow") - 0.2, at(12, "tomorrow") + 0.2), prog(t, ta, ta + 0.4))
    P.sue(p, 190, yf, 0.86, "grin" if t < ta else "happy", t, hold="phone", talk=V.talk(t, "sue"))
    dx, ds = 840, 0.85
    dmood = "happy" if t < a13 else ("worried" if t < ta else "shock")
    P.dave(p, dx, yf, ds, dmood, t, talk=V.talk(t, "dave"))
    hx, hy, hr = dave_head(dx, yf, ds, t)
    if t >= a13:
        sweat(p, hx + hr * 1.05, hy - hr * .7, 1.0, t)
        pill(p, dx, hy - hr - 50, "ER...", prog(t, a13, a13 + 0.3) * (1 - prog(t, a14 - 0.2, a14)), bg=WHITE, size=40)
    if t >= a14 - 0.35:
        q = eo(prog(t, a14 - 0.35, a14))
        P.ellie(p, lerp(-150, 470, q), yf, 0.82, "grin", t, hold=None, talk=V.talk(t, "ellie"))
        pill(p, 540, 700, "DAVE FORGOT", prog(t, ta + 0.3, ta + 0.6), bg=RED, fg=WHITE, size=40)
        tk = at(14, "even I")
        pill(p, 470, 1110, "NO PHONE. STILL KNEW.", prog(t, tk, tk + 0.3), bg=PURPLE, fg=WHITE, size=32)

@V.scene(15, 17)
def vote(p, t, L):
    t_glob[0] = t
    a15, e15 = L(15); a16, e16 = L(16); a17, _ = L(17)
    if t < a16 - 0.2:
        tA, tB, tC = at(15, "A:"), at(15, "B:"), at(15, "Or C")
        P.vote_card(p, t, tA - 0.6, "HOW DOES DAVE MAKE IT UP?", OPTIONS, gap=(tC - tA) / 2)
        return
    P.living_room(p, t, FUND / 1000)
    if t < a17 - 0.2:
        k = eback(prog(t, a16 - 0.25, a16 + 0.15))
        dx, ds = 330, 0.95
        P.dave(p, dx, 1150, ds * max(0.01, k), "grin", t, wave=1, talk=V.talk(t, "dave"))
        rh = hand(dx, 1150, ds, t, DAVE_DIMS, "l")
        tb = at(16, "beans")
        if k > 0.9:
            beans_on_toast(p, rh[0] + 20, rh[1] - 30, 1.0)
            P.ocircle(p, rh[0], rh[1], 250 * ds * .18 * .6, P.SKIN, ow=4, shaded=False)
        P.sue(p, 820, 1150, 0.86, "worried", t)
        pill(p, dx, 470, "TEAM B!", prog(t, a16 + 0.1, a16 + 0.4), bg=P.OPT_COLS["B"], size=44)
        pill(p, 820, 640, "SUE: NOT SURE", prog(t, tb + 0.4, tb + 0.7), bg=WHITE, size=32)
        pill(p, 540, 395, "DAVE'S SPECIALITY: BEANS ON TOAST", prog(t, tb, tb + 0.3), bg=YEL, size=30)
        return
    light_string(p, 0, 1080, 318, t)
    m = {"dave": "worried", "sue": "happy", "ellie": "grin", "alfie": "grin", "crumbs": "happy"}
    xs, yf, sc = (170, 390, 610, 800, 975), 1130, 0.82
    P.sue(p, xs[1], yf, sc, m["sue"], t, hold="phone")
    P.dave(p, xs[0], yf, sc, m["dave"], t)
    P.ellie(p, xs[2], yf, sc * .95, m["ellie"], t, hold=None)
    P.alfie(p, xs[3], yf, sc * .95, m["alfie"], t)
    P.crumbs(p, xs[4], yf, sc * .55, m["crumbs"], t)
    pill(p, 540, 410, "COMMENT A, B OR C!", prog(t, a17 + 0.1, a17 + 0.5), bg=WHITE, size=54)
    tcr = at(17, "or Crumbs")
    if t > tcr:
        pill(p, 540, 500, "OR CRUMBS CHOOSES", prog(t, tcr, tcr + 0.3), bg=RED, fg=WHITE, size=36)
    td = at(17, "Day ten")
    pill(p, 540, 590, "DAY 10 TOMORROW", prog(t, td, td + 0.4), bg=YEL, size=40)

if __name__ == "__main__":
    V.main()
