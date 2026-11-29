import os, sys, math, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
from studio.kit import *
from studio import pennys as P

DAY = 7
FUND = 233.00         # C won 2-0-0: sponsored no-phone week. £90 pledged (£45 ticket, £45 jar), paid only if she lasts 7 days
VOTES = {"A": 0, "B": 0, "C": 2}

SCRIPT = [
    # (speaker, spoken text, caption text)
    ("narrator", "Yesterday, you voted C. Now Ellie has to survive seven days with no phone.", "Yesterday, you voted *C*. Now Ellie has to survive *7 days* with *no phone*."),
    ("sue", "Hand it over, love. It's going in the holiday jar.", "Hand it *over*, love. It's going in the *holiday jar*."),
    ("ellie", "Goodbye. I'll never forget you.", "*Goodbye.* I'll *never* forget you."),
    ("sue", "Posted in the street chat! Thirty-one neighbours have sponsored you. Ninety pounds!", "Posted in the *street chat!* *31 neighbours* have sponsored you. *£90!*"),
    ("narrator", "Forty-five for the concert ticket, forty-five for the holiday jar. But only if she lasts all seven days.", "*£45* for the concert *ticket*, *£45* for the *holiday jar*. But only if she lasts all *7 days*."),
    ("narrator", "Hour one. For the first time in years, Ellie looked up.", "*Hour 1.* For the first time in *years*, Ellie looked *up*."),
    ("ellie", "Dad, have you always had a moustache?", "Dad, have you *always* had a *moustache?*"),
    ("dave", "Since nineteen ninety-nine, love.", "Since *1999*, love."),
    ("alfie", "Mum! Ellie's talking to the toaster!", "*Mum!* Ellie's talking to the *toaster!*"),
    ("ellie", "It's a really good listener, actually.", "It's a *really good* listener, *actually*."),
    ("narrator", "The fund stays at two hundred and thirty-three pounds, plus forty-five if she makes it. Happiness drops to fifty-five out of a hundred. House: still sixty-five.", "The fund stays at *£233*, plus *£45* if she *makes it*. Happiness drops to *55/100*. House: still *65/100*."),
    ("narrator", "But Ellie is so bored, she'll do anything. So how does she spend day one?", "But Ellie is *so bored*, she'll do *anything*. So how does she spend *day 1?*"),
    ("narrator", "A: help Dad's repair round, on his day off. B: a hot chocolate stall with Alfie, one pound a cup. Or C: babysit the twins at number twenty-two, for twenty-five pounds. But their house is full of tablets.", "*A*: help Dad's *repair round*, on his *day off*. *B*: a *hot chocolate* stall with Alfie, *£1* a cup. Or *C*: *babysit* the twins at number 22, for *£25*. But their house is full of *tablets*."),
    ("alfie", "If it's B, I'm wearing my kangaroo ears!", "If it's *B*, I'm wearing my *kangaroo ears!*"),
    ("narrator", "Comment A, B or C, or Crumbs chooses. Day eight, tomorrow.", "Comment *A*, *B* or *C*, or *Crumbs* chooses. *Day 8*, tomorrow."),
]

V = Video(
    "pennys-ep07", episode=DAY, series="THE PENNYS", voice=P.NARRATOR, music="pluck",
    cast=P.CAST, speaker_colours=P.SPEAKER_COLOURS,
    lines=[(sp, txt) for sp, txt, _ in SCRIPT],
    display=[cap for _, _, cap in SCRIPT],
)

OPTIONS = [("A", "Dad's assistant", "+£30 A JOB, DAVE'S DAY OFF GONE"),
           ("B", "Hot chocolate stall", "£1 A CUP, -£12 SUPPLIES, MIGHT FLOP"),
           ("C", "Babysit the twins", "+£25, HOUSE FULL OF TABLETS")]

OUT = P.OUT
PURPLE = (128, 92, 200)

def at(i, sub):
    """Approximate time the substring `sub` starts in spoken line i (by character position)."""
    a, b = V.L(i)
    txt = V.lines[i][1]
    k = txt.find(sub)
    return a + (b - a) * max(0, k) / max(1, len(txt))

def shade(c, k=0.82):
    return tuple(int(v * k) for v in c)

def tint(c, k=0.3):
    return tuple(int(v + (255 - v) * k) for v in c)

# ---------------- props ----------------
def ellie_head(x, yf, s, t):
    """Where Ellie's head is drawn (matches pennys.ellie)."""
    hr = 72 * s
    top = yf - 160 * s - 200 * s
    return x, top - hr * .82 + math.sin(t * 2.0 + 2) * 3 * s, hr

def dave_head(x, yf, s, t):
    """Where Dave's head is drawn (matches pennys.dave)."""
    hr = 92 * s
    top = yf - 150 * s - 240 * s * (1 + 0.012 * math.sin(t * 2.4))
    return x, top - hr * .82 + math.sin(t * 2.0) * 4 * s, hr

def ellie_phone_pos(x, yf, s):
    """Centre of the phone in Ellie's hand (matches pennys._body hold='phone')."""
    torso_w = 170 * s
    aw = torso_w * .18
    top = yf - 160 * s - 200 * s
    lx, ly = x - torso_w / 2 - aw * .55, top + 200 * s * .8
    return lx, ly - 22 * s

def tears(p, x, y, hr, t, t0):
    """Sad tears running from Ellie's eyes."""
    if t < t0: return
    for sx in (-1, 1):
        ex, ey = x + sx * hr * .34, y + hr * .16
        for j in range(3):
            q = ((t - t0) * 1.4 + j / 3) % 1
            p.circle(ex + sx * 8 * q, ey + 110 * hr / 72 * q, (9 - 4 * q) * hr / 72 * 1.4, fill=(120, 190, 255))

def mini_phone(p, cx, cy, s=1.0, ang=0.0):
    w, h = 54 * s, 96 * s
    ca, sa = math.cos(ang), math.sin(ang)
    def quad(hw, hh):
        return [(cx + px * ca - py * sa, cy + px * sa + py * ca) for px, py in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]
    p.poly(quad(w / 2 + 5, h / 2 + 5), OUT)
    p.poly(quad(w / 2, h / 2), (120, 190, 255))
    p.poly(quad(w / 2 - 8 * s, h / 2 - 14 * s), (160, 210, 255))

def stool(p, cx, ytop):
    for dx in (-60, 60):
        p.rr([cx + dx - 9, ytop, cx + dx + 9, 1150], 6, fill=OUT)
        p.rect([cx + dx - 5, ytop, cx + dx + 5, 1146], fill=(150, 110, 80))
    p.rr([cx - 95, ytop - 22, cx + 95, ytop + 6], 10, fill=OUT)
    p.rr([cx - 90, ytop - 18, cx + 90, ytop + 2], 8, fill=(176, 128, 92))

def padlock(p, cx, cy, s, k):
    if k <= 0: return
    s *= eback(clamp(k))
    p.arc([cx - 26 * s, cy - 56 * s, cx + 26 * s, cy - 4 * s], 180, 360, OUT, 12 * s)
    p.arc([cx - 26 * s, cy - 56 * s, cx + 26 * s, cy - 4 * s], 180, 360, (175, 182, 192), 7 * s)
    p.rr([cx - 40 * s, cy - 30 * s, cx + 40 * s, cy + 34 * s], 10 * s, fill=OUT)
    p.rr([cx - 35 * s, cy - 25 * s, cx + 35 * s, cy + 29 * s], 8 * s, fill=YEL)
    p.circle(cx, cy, 8 * s, fill=OUT)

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

def chat_bubble(p, x0, y, w, k, lines, col, size=38, right=False):
    if k <= 0: return
    q = eback(clamp(k))
    h = 30 + 58 * len(lines)
    if right:
        p.rr([x0 + w * (1 - q), y, x0 + w, y + h], 28, fill=col)
    else:
        p.rr([x0, y, x0 + w * q, y + h], 28, fill=col)
    if q < 0.9: return
    for j, ln in enumerate(lines):
        p.text((x0 + 26, y + 44 + j * 58), ln, f2("dm", size), INK, anchor="lm")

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

def day_tracker(p, t, t0, y=1060, today=0):
    """Seven day circles; `today` (0-based) pulses."""
    for i in range(7):
        q = eback(prog(t, t0 + i * 0.08, t0 + 0.3 + i * 0.08))
        if q <= 0: continue
        x = 210 + i * 110
        r = 42 * q
        p.circle(x, y, r + 5, fill=OUT)
        on = i == today and (t % 0.8) < 0.5
        p.circle(x, y, r, fill=YEL if on else (50, 62, 86))
        if q > 0.8:
            p.text((x, y + 2), str(i + 1), f2("anton", 44), INK if on else WHITE)

def toaster(p, cx, yb, s, t, pop=0.0):
    """A chrome toaster; pop 0..1 shoots two slices of toast up."""
    for j, dx in enumerate((-45, 45)):
        h = 30 + 90 * math.sin(math.pi * clamp(pop)) if pop > 0 else 30
        ty = yb - 170 * s - h * s
        p.rr([cx + dx * s - 34 * s - 4, ty - 4, cx + dx * s + 34 * s + 4, ty + 80 * s], 20 * s, fill=OUT)
        p.rr([cx + dx * s - 34 * s, ty, cx + dx * s + 34 * s, ty + 80 * s], 18 * s, fill=(220, 170, 100))
        p.rr([cx + dx * s - 26 * s, ty + 8 * s, cx + dx * s + 26 * s, ty + 70 * s], 14 * s, fill=(240, 205, 140))
    P.orr(p, [cx - 120 * s, yb - 180 * s, cx + 120 * s, yb], 40 * s, (196, 204, 216), shade_side="r")
    for dx in (-45, 45):
        p.rr([cx + dx * s - 38 * s, yb - 186 * s, cx + dx * s + 38 * s, yb - 170 * s], 8 * s, fill=(40, 44, 56))
    p.rr([cx + 120 * s, yb - 120 * s, cx + 150 * s, yb - 96 * s], 8 * s, fill=OUT)     # lever
    p.rect([cx - 90 * s, yb - 120 * s, cx - 30 * s, yb - 110 * s], fill=WHITE)           # shine
    for sx in (-1, 1):                                                                     # little face
        p.circle(cx + sx * 40 * s, yb - 70 * s, 9 * s, fill=OUT)
    p.arc([cx - 30 * s, yb - 66 * s, cx + 30 * s, yb - 30 * s], 20, 160, OUT, 5 * s)

def kitchen(p, t):
    p.rect([0, 300, 1080, 1010], fill=(236, 214, 150))
    for xx in range(0, 1080, 60):                       # tiled splashback
        for yy in range(700, 860, 60):
            p.rect([xx + 3, yy + 3, xx + 57, yy + 57], fill=(250, 244, 230))
    for x0 in (60, 330, 600):                            # wall cupboards
        P.orr(p, [x0, 330, x0 + 240, 560], 14, (110, 170, 160), ow=4)
        p.circle(x0 + 200, 520, 9, fill=YEL)
    p.rr([850, 360, 1040, 600], 14, fill=OUT)            # window
    p.rect([858, 368, 1032, 592], fill=(150, 205, 245))
    p.rect([942, 368, 948, 592], fill=(236, 230, 216))
    p.ell([870 + (t * 14) % 120, 400, 930 + (t * 14) % 120, 430], fill=WHITE)
    p.rect([0, 860, 1080, 900], fill=OUT)                # worktop
    p.rect([0, 864, 1080, 896], fill=(176, 128, 92))
    p.rect([0, 900, 1080, 1010], fill=(110, 170, 160))   # base units
    for x0 in range(0, 1080, 180):
        p.rect([x0 + 8, 912, x0 + 172, 1000], fill=(124, 184, 174))
        p.rect([x0 + 80, 930, x0 + 100, 940], fill=YEL)
    p.rect([0, 1010, 1080, 1170], fill=(214, 214, 222))  # floor
    for xx in range(0, 1080, 90):
        for yy in (1010, 1090):
            if ((xx // 90) + (yy // 80)) % 2:
                p.rect([xx, yy, xx + 90, yy + 80], fill=(196, 196, 206))

def tumbleweed(p, cx, cy, r, ang):
    p.circle(cx, cy + r * .95, r * .9, fill=(70, 48, 36, 0))
    for k in range(7):
        a = ang + k * 0.9
        ox, oy = cx + r * .3 * math.cos(a), cy + r * .3 * math.sin(a)
        rr = r * (0.55 + 0.1 * (k % 3))
        p.arc([ox - rr, oy - rr, ox + rr, oy + rr], math.degrees(a) % 360, math.degrees(a) % 360 + 230, OUT, 9)
        p.arc([ox - rr, oy - rr, ox + rr, oy + rr], math.degrees(a) % 360, math.degrees(a) % 360 + 230, (190, 150, 90), 5)

def wall_clock(p, cx, cy, r, t, speed=1.0):
    P.ocircle(p, cx, cy, r, WHITE, ow=6, shaded=False)
    for k in range(12):
        a = k * math.pi / 6
        p.line([(cx + r * .8 * math.cos(a), cy + r * .8 * math.sin(a)), (cx + r * .9 * math.cos(a), cy + r * .9 * math.sin(a))], OUT, 4)
    am = t * speed * 2 * math.pi / 6 - math.pi / 2
    ah = am / 12 - math.pi / 3
    p.line([(cx, cy), (cx + r * .5 * math.cos(ah), cy + r * .5 * math.sin(ah))], OUT, 9)
    p.line([(cx, cy), (cx + r * .78 * math.cos(am), cy + r * .78 * math.sin(am))], RED, 6)
    p.circle(cx, cy, 8, fill=OUT)

def mug(p, cx, yb, s, t):
    P.orr(p, [cx - 60 * s, yb - 130 * s, cx + 60 * s, yb], 18 * s, (255, 120, 160), ow=5)
    p.arc([cx + 40 * s, yb - 105 * s, cx + 100 * s, yb - 35 * s], 270, 90, OUT, 18 * s)
    p.arc([cx + 40 * s, yb - 105 * s, cx + 100 * s, yb - 35 * s], 270, 90, (255, 120, 160), 9 * s)
    p.ell([cx - 50 * s, yb - 140 * s, cx + 50 * s, yb - 118 * s], fill=(120, 70, 40))
    for j in range(3):                                   # steam
        q = (t * 0.8 + j / 3) % 1
        x = cx - 30 * s + j * 30 * s + math.sin(t * 4 + j) * 8 * s
        y = yb - 150 * s - q * 120 * s
        p.circle(x, y, (14 - 8 * q) * s, fill=(255, 255, 255, int(200 * (1 - q))))

def kangaroo_ears(p, x, yf, s, t):
    """Alfie's kangaroo costume ears (copied from Day 6), drawn just before P.alfie."""
    bob = abs(math.sin(t * 3.0)) * 8 * s
    th = 150 * s * (1 + 0.012 * math.sin(t * 2.4))
    top = yf - bob - 110 * s - th
    hr = 70 * s
    hy = top - hr * .82
    brown, inner = (186, 124, 72), (236, 176, 150)
    for sx in (-1, 1):
        wig = math.sin(t * 6 + sx) * 4 * s
        ex = x + sx * hr * .62
        p.ell([ex - 30 * s - 5, hy - hr * 2.25 + wig - 5, ex + 30 * s + 5, hy - hr * .55 + 5], fill=OUT)
        p.ell([ex - 30 * s, hy - hr * 2.25 + wig, ex + 30 * s, hy - hr * .55], fill=brown)
        p.ell([ex - 15 * s, hy - hr * 2.0 + wig, ex + 15 * s, hy - hr * .8], fill=inner)

def kangaroo_alfie(p, x, yf, s, mood, t, wave=0.0, talk=0.0):
    kangaroo_ears(p, x, yf, s, t)
    P.alfie(p, x, yf, s, mood, t, wave=wave, talk=talk)

# ---------------- fixed HUD ----------------
@V.fixed
def hud_band(p, t):
    P.hud(p, DAY, FUND)
    k = prog(t, 2.6, 3.0)
    if k > 0:
        pill(p, 820, 192, "ELLIE: NO PHONE, DAY 1/7", k, bg=PURPLE, fg=WHITE, size=24)

# ---------------- timings ----------------
def TOSS():
    """Ellie's phone floats into the jar during her goodbye."""
    a2 = V.L(2)[0]
    return at(1, "holiday jar") - 0.1, a2 + 0.55

def PLEDGES():
    a3, e3 = V.L(3)
    t0 = at(3, "Thirty")
    return [t0 + k * 0.45 for k in range(3)]

@V.sounds
def sounds(L):
    out = [(0.02, "thud"), (0.36, "pop"), (0.8, "pop"), (2.2, "whoosh")]
    out += [(at(0, "seven"), "ding"), (at(0, "no phone"), "thud")]
    a1, e1 = L(1)
    out += [(a1 + 0.1, "pop"), (at(1, "holiday jar"), "ding")]
    t0, t1 = TOSS()
    out += [(t0, "whoosh"), (t1, "thud"), (t1 + 0.3, "ding"), (at(2, "never"), "boing")]
    a3, _ = L(3)
    out += [(a3 + 0.2, "ding")] + [(x, "pop") for x in PLEDGES()] + [(at(3, "Ninety"), "cash")]
    a4, _ = L(4)
    out += [(a4 + 0.1, "pop"), (at(4, "forty-five for the holiday"), "pop"), (at(4, "But only"), "thud"), (at(4, "seven"), "ding")]
    out += [(L(5)[0] + 0.1, "ding"), (at(5, "looked up"), "boing")]
    out += [(L(6)[0] + 0.1, "pop"), (at(6, "moustache"), "ding")]
    out += [(L(7)[0] + 0.1, "pop"), (at(7, "nineteen"), "ding")]
    out += [(L(8)[0] + 0.05, "boing"), (at(8, "toaster"), "pop"), (at(8, "toaster") + 0.3, "ding")]
    out += [(L(9)[0] + 0.1, "pop"), (at(9, "listener"), "ding")]
    out += [(L(10)[0] + 0.2, "pop"), (at(10, "plus"), "cash"), (at(10, "Happiness") + 0.6, "thud"), (at(10, "House"), "pop")]
    out += [(L(11)[0] + 0.2, "boing"), (at(11, "anything"), "thud")]
    out += [(at(12, "A:"), "pop"), (at(12, "B:") - 0.1, "pop"), (at(12, "Or C") - 0.1, "pop"), (at(12, "tablets"), "thud")]
    out += [(L(13)[0] + 0.1, "boing"), (at(13, "kangaroo"), "ding")]
    out += [(L(14)[0] + 0.1, "pop"), (at(14, "or Crumbs"), "boing"), (at(14, "Day eight"), "ding")]
    return out

# ---------------- scenes ----------------
@V.scene(0)
def hook(p, t, L):
    a0, e0 = L(0)
    p.text((540, 360), "YOUR VOTES", f2("anton", 72), YEL)
    P.result_bars(p, t, 0.2, VOTES, top=440)
    labels = ["PAY FROM THE JAR", "SAY NO", "NO-PHONE WEEK"]
    for i, lab in enumerate(labels):
        k = prog(t, 0.3 + i * 0.2, 0.6 + i * 0.2)
        if k > 0:
            p.text((560, 440 + i * 150 + 55), lab, f2("dm", 36), INK if i == 2 else WHITE)
    ts = at(0, "seven")
    k = eback(prog(t, ts - 0.6, ts - 0.2))
    if k > 0:
        P.ellie(p, 840, 1150, 0.55 * max(0.01, k), "shock" if t > at(0, "no phone") else "worried", t, hold="phone")
    pill(p, 360, 960, "C WINS: 2 VOTES", prog(t, 2.6, 2.9), bg=P.OPT_COLS["C"], size=40)
    tn = at(0, "no phone")
    pill(p, 360, 1070, "7 DAYS. NO PHONE.", prog(t, tn, tn + 0.3), bg=RED, fg=WHITE, size=40)
    # title card: on screen from the first frame, then it slides away
    out_k = eio(prog(t, 2.2, 2.7))
    if out_k < 1:
        y0, dx = 560, -1200 * out_k
        p.rect([0 + dx, y0, 1080 + dx, y0 + 430], fill=(11, 18, 32, 235))
        k1 = eback(prog(t, 0.0, 0.35)); k2 = eback(prog(t, 0.3, 0.65)); k3 = eback(prog(t, 0.8, 1.15))
        if k1 > 0: p.text((540 + dx, y0 + 110), "DAY 7", f2("anton", max(10, int(180 * k1))), YEL)
        if k2 > 0: p.text((540 + dx, y0 + 250), "NO PHONE FOR 7 DAYS", f2("anton", max(10, int(84 * k2))), WHITE)
        if k3 > 0: p.text((540 + dx, y0 + 355), "YOU VOTED C. CAN ELLIE SURVIVE?", f2("dm", max(8, int(40 * k3))), (200, 170, 255))

@V.scene(1, 2)
def handover(p, t, L):
    a1, e1 = L(1); a2, e2 = L(2)
    P.living_room(p, t, FUND / 1000)
    stool(p, 480, 1070)
    t0, t1 = TOSS()
    landed = t >= t1
    P.jar(p, 480, 1048, 1.5, FUND / 1000)
    if landed:
        mini_phone(p, 480, 990, 0.9, ang=0.25)
    # Sue points at the jar
    k = eback(prog(t, a1 - 0.25, a1 + 0.15))
    P.sue(p, 190, 1150, 0.82 * max(0.01, k), "grin" if t < a2 else "happy", t, wave=1 if t < a2 else 0, talk=V.talk(t, "sue"))
    # Ellie, phone in hand until it floats away
    ex, ey = 800, 1150
    mood = "worried" if t < t0 else "sad"
    P.ellie(p, ex, ey, 0.85, mood, t, hold="phone" if t < t0 else None, wave=1 if t > at(2, "I'll") else 0, talk=V.talk(t, "ellie"))
    hx, hy, hr = ellie_head(ex, ey, 0.85, t)
    tears(p, hx, hy, hr, t, t0 + 0.2)
    if t0 <= t < t1:
        q = eio(prog(t, t0, t1))
        sx, sy = ellie_phone_pos(ex, ey, 0.85)
        x = lerp(sx, 480, q); y = lerp(sy, 960, q) - 260 * math.sin(math.pi * q)
        mini_phone(p, x, y, 0.9, ang=q * 6.3 * 0.75)
        for j in range(4):
            sparkle(p, x + 50 * math.cos(t * 6 + j * 1.6), y + 50 * math.sin(t * 6 + j * 1.6), 10, fill=WHITE)
    tj = at(1, "holiday jar")
    if t < t0:
        pill(p, 480, 760, "THE HOLIDAY JAR", prog(t, tj, tj + 0.3), bg=YEL, size=36)
    if landed:
        padlock(p, 560, 900, 1.0, prog(t, t1 + 0.1, t1 + 0.4))
        pill(p, 480, 700, "LOCKED IN FOR 7 DAYS", prog(t, t1 + 0.2, t1 + 0.5), bg=WHITE, size=36)
    tg = a2 + 0.05
    pill(p, 800, 560, "GOODBYE...", prog(t, tg, tg + 0.3), bg=PURPLE, fg=WHITE, size=40)
    # follow ask, on screen before the 10-second mark
    pill(p, 540, 395, "FOLLOW: A NEW EPISODE EVERY DAY", prog(t, a1 + 0.3, a1 + 0.7), bg=YEL, size=36)

@V.scene(3, 4)
def sponsors(p, t, L):
    a3, e3 = L(3); a4, e4 = L(4)
    if t < a4 - 0.2:
        P.living_room(p, t, FUND / 1000)
        k = eback(prog(t, a3 - 0.25, a3 + 0.15))
        P.sue(p, 200, 1150, 0.85 * max(0.01, k), "grin", t, hold="phone", talk=V.talk(t, "sue"))
        ok = phone_frame(p, 690, 730, 540, 760, eback(prog(t, a3 - 0.1, a3 + 0.3)), "STREET CHAT (94)")
        if ok:
            chat_bubble(p, 470, 490, 410, prog(t, a3 + 0.2, a3 + 0.5), ["Sponsor Ellie!", "7 days, NO phone"], (255, 190, 210), right=True)
            names = (["Bev: £5!"], ["No. 14: £10"], ["No. 40: £3"])
            for j, (ln, tp) in enumerate(zip(names, PLEDGES())):
                chat_bubble(p, 450, 655 + j * 94, 330, prog(t, tp, tp + 0.3), ln, (120, 210, 140))
            tn = at(3, "Ninety")
            if t > PLEDGES()[-1] + 0.4:
                p.text((690, 958), "+28 MORE", f2("dm", 30), (110, 120, 140))
            big_number(p, t, tn - 0.2, 90, cx=690, cy=1035, size=72, start=18, dur=0.9, fill=GREEN, fmt="£{} PLEDGED")
        tt = at(3, "Thirty")
        pill(p, 200, 470, "31 NEIGHBOURS", prog(t, tt, tt + 0.3), bg=WHITE, size=30)
        return
    # the split: £45 ticket, £45 jar, only if she lasts 7 days
    P.living_room(p, t, FUND / 1000)
    p.rr([90, 360, 990, 1000], 40, fill=(20, 30, 50, 230))
    p.text((540, 430), "£90 PLEDGED", f2("anton", 80), GREEN)
    tt = a4 + 0.1
    tj = at(4, "forty-five for the holiday")
    q1, q2 = prog(t, tt, tt + 0.4), prog(t, tj, tj + 0.4)
    if q1 > 0:
        p.arrow((470, 490), (lerp(470, 300, eo(q1)), lerp(490, 560, eo(q1))), WHITE, 8, 26)
    if q2 > 0:
        p.arrow((610, 490), (lerp(610, 780, eo(q2)), lerp(490, 560, eo(q2))), WHITE, 8, 26)
    ticket(p, 300, 680, 1.0, q1)
    pill(p, 300, 810, "£45 TICKET", q1, bg=PURPLE, fg=WHITE, size=34)
    if q2 > 0:
        P.jar(p, 780, 760, 1.2 * eback(q2), FUND / 1000)
    pill(p, 780, 810, "£45 HOLIDAY JAR", q2, bg=YEL, size=34)
    to = at(4, "But only")
    pill(p, 540, 920, "ONLY IF SHE LASTS 7 DAYS", prog(t, to, to + 0.3), bg=RED, fg=WHITE, size=38)
    day_tracker(p, t, to + 0.2, y=1080, today=0)

@V.scene(5, 9)
def hour_one(p, t, L):
    a5, e5 = L(5); a6, e6 = L(6); a7, e7 = L(7); a8, e8 = L(8)
    if t < a8 - 0.2:
        P.living_room(p, t, FUND / 1000)
        ex, dx, yf = 300, 790, 1150
        sm = "shock" if t < a6 else ("neutral" if t < a7 else "shock")
        P.ellie(p, ex, yf, 0.95, sm, t, hold=None, talk=V.talk(t, "ellie"))
        dm_ = "happy" if t < a7 else "grin"
        k = eback(prog(t, a5 - 0.2, a5 + 0.2))
        P.dave(p, dx, yf, 0.85 * max(0.01, k), dm_, t, talk=V.talk(t, "dave"))
        pill(p, 540, 380, "NO PHONE: HOUR 1 OF 168", prog(t, a5, a5 + 0.3), bg=PURPLE, fg=WHITE, size=34)
        tu = at(5, "looked up")
        if t > tu and t < a6:
            q = eo(prog(t, tu, tu + 0.4))
            p.arrow((ex, 640), (ex, 640 - 90 * q), YEL, 12, 34)
            pill(p, ex, 500, "LOOKING UP!", prog(t, tu, tu + 0.3), bg=YEL, size=38)
            hx, hy, hr = ellie_head(ex, yf, 0.95, t)
            for j in range(6):
                ang = t * 2 + j * 1.05
                sparkle(p, hx + 120 * math.cos(ang), hy + 120 * math.sin(ang), 13, fill=WHITE)
        if t >= a6:
            hx, hy, hr = dave_head(dx, yf, 0.85, t)
            tm = at(6, "moustache")
            q = eback(prog(t, tm, tm + 0.3))
            if q > 0:
                my = hy + hr * .3
                p.ell([dx - 60 * q, my - 36 * q, dx + 60 * q, my + 36 * q], outline=YEL, width=7)
                p.arrow((ex + 120, 760), (lerp(ex + 120, dx - 70, eo(q)), lerp(760, my, eo(q))), YEL, 8, 28)
            if t < a7:
                pill(p, dx, 600, "?!", prog(t, tm, tm + 0.3), bg=WHITE, size=48)
            else:
                t9 = at(7, "nineteen")
                pill(p, dx, 560, "SINCE 1999", prog(t, t9, t9 + 0.3), bg=YEL, size=44)
                pill(p, ex, 560, "27 YEARS?!", prog(t, e7 - 0.3, e7), bg=WHITE, size=38)
        return
    # the kitchen: Ellie chatting to the toaster
    kitchen(p, t)
    tt = at(8, "toaster")
    toaster(p, 860, 862, 0.9, t, pop=prog(t, tt + 0.2, tt + 0.9))
    a9, e9 = L(9)
    fake = 0.5 * (0.5 + 0.5 * math.sin(t * 14)) if a8 + 0.3 < t < a9 - 0.1 else 0.0
    P.ellie(p, 620, 1150, 0.8, "happy" if t < a9 else "grin", t, hold=None, talk=max(fake, V.talk(t, "ellie")))
    chat_bubble(p, 470, 590, 330, prog(t, a8 + 0.3, a8 + 0.6) * (1 - prog(t, a9 - 0.2, a9)), ["So... how", "was your day?"], WHITE, size=34)
    tl = at(9, "listener")
    if t > tl:
        pill(p, 620, 640, "GREAT LISTENER", prog(t, tl, tl + 0.3), bg=PURPLE, fg=WHITE, size=40)
        pulse_k = 1 + 0.1 * math.sin(t * 8)
        for pad, c in ((4, OUT), (0, RED)):      # a little heart over the toaster
            r = 26 * pulse_k
            hx, hy = 860, 700
            p.circle(hx - r * .5, hy - r * .25, r * .55 + pad, fill=c)
            p.circle(hx + r * .5, hy - r * .25, r * .55 + pad, fill=c)
            p.poly([(hx - r * 1.03 - pad, hy - r * .05), (hx + r * 1.03 + pad, hy - r * .05), (hx, hy + r * 1.05 + pad)], c)
    k = eback(prog(t, a8 - 0.3, a8 + 0.1))
    P.alfie(p, 220, 1150, 0.9 * max(0.01, k), "shock", t, wave=1, talk=V.talk(t, "alfie"))
    pill(p, 220, 470, "MUM!", prog(t, a8, a8 + 0.3), bg=(150, 230, 160), size=48)
    if tt + 0.3 < t < a9:
        pill(p, 860, 560, "POP!", prog(t, tt + 0.3, tt + 0.6), bg=YEL, size=48)

@V.scene(10)
def stats(p, t, L):
    a10, e10 = L(10)
    P.stats_panel(p, t, a10 - 0.2, [("MONEY", 23.3, GREEN, "£233.00"), ("HAPPINESS", 55, YEL, "55/100"), ("HOUSE", 65, ORANGE, "65/100")])
    tp = at(10, "plus")
    pill(p, 540, 1000, "+£45 IF SHE LASTS 7 DAYS", prog(t, tp, tp + 0.3), bg=GREEN, size=36)
    th = at(10, "Happiness") + 0.6
    pill(p, 540, 1095, "HAPPINESS -5: ELLIE IS NOT OK", prog(t, th, th + 0.3), bg=YEL, size=32)
    tp2 = at(10, "House")
    pill(p, 540, 400, "HOUSE: NO CHANGE", prog(t, tp2, tp2 + 0.3), bg=WHITE, size=32)

@V.scene(11)
def bored(p, t, L):
    a11, e11 = L(11)
    P.living_room(p, t, FUND / 1000)
    wall_clock(p, 300, 470, 80, t, speed=0.6)
    k = eback(prog(t, a11 - 0.25, a11 + 0.15))
    P.ellie(p, 540, 1150, 1.0 * max(0.01, k), "tired", t, hold=None)
    # tumbleweed rolls across the floor
    q = prog(t, a11, e11)
    x = lerp(-80, 1160, q)
    tumbleweed(p, x, 1105 - abs(math.sin(q * 18)) * 30, 46, -t * 6)
    # boredom meter fills up
    g = eo(prog(t, a11 + 0.2, at(11, "anything") + 0.4))
    p.rr([880, 600, 960, 1000], 30, fill=OUT)
    p.rr([886, 606 + 388 * (1 - g), 954, 994], 26, fill=RED)
    p.text((920, 565), "BORED", f2("anton", 44), WHITE)
    p.text((920, 1030), f"{int(100 * g)}%", f2("anton", 44), RED if g > 0.9 else WHITE)
    tb = at(11, "so bored")
    pill(p, 540, 400, "SO. BORED.", prog(t, tb, tb + 0.3), bg=WHITE, size=44)
    ta = at(11, "anything")
    pill(p, 540, 620, "SHE'LL DO ANYTHING", prog(t, ta, ta + 0.3), bg=YEL, size=40)

@V.scene(12, 14)
def vote(p, t, L):
    a12, e12 = L(12); a13, e13 = L(13); a14, _ = L(14)
    if t < a13 - 0.2:
        tA, tB, tC = at(12, "A:"), at(12, "B:"), at(12, "Or C")
        P.vote_card(p, t, tA - 0.6, "WHAT SHOULD ELLIE DO?", OPTIONS, gap=(tC - tA) / 2)
        tt = at(12, "tablets")
        if t > tt:
            pill(p, 840, 985, "TEMPTATION!", prog(t, tt, tt + 0.3), bg=RED, fg=WHITE, size=32)
        return
    P.living_room(p, t, FUND / 1000)
    if t < a14 - 0.2:
        k = eback(prog(t, a13 - 0.25, a13 + 0.15))
        kangaroo_alfie(p, 300, 1150, 1.0 * max(0.01, k), "grin", t, wave=1, talk=V.talk(t, "alfie"))
        mug(p, 760, 1000, 1.3, t)
        pill(p, 760, 660, "£1 A CUP!", prog(t, a13 + 0.2, a13 + 0.5), bg=(255, 120, 160), size=44)
        tk = at(13, "kangaroo")
        pill(p, 300, 470, "KANGAROO EARS ON", prog(t, tk, tk + 0.3), bg=YEL, size=36)
        return
    m = {"dave": "happy", "sue": "grin", "ellie": "worried", "alfie": "grin", "crumbs": "happy"}
    xs, yf, sc = (170, 390, 610, 800, 975), 1130, 0.82
    P.sue(p, xs[1], yf, sc, m["sue"], t, hold="phone")
    P.dave(p, xs[0], yf, sc, m["dave"], t, hold="wrench")
    P.ellie(p, xs[2], yf, sc * .95, m["ellie"], t, hold=None)
    kangaroo_alfie(p, xs[3], yf, sc * .95, m["alfie"], t)
    P.crumbs(p, xs[4], yf, sc * .55, m["crumbs"], t)
    pill(p, 540, 400, "COMMENT A, B OR C!", prog(t, a14 + 0.1, a14 + 0.5), bg=WHITE, size=54)
    tcr = at(14, "or Crumbs")
    if t > tcr:
        pill(p, 540, 490, "OR CRUMBS CHOOSES", prog(t, tcr, tcr + 0.3), bg=RED, fg=WHITE, size=36)
    td = at(14, "Day eight")
    pill(p, 540, 580, "DAY 8 TOMORROW", prog(t, td, td + 0.4), bg=YEL, size=40)

if __name__ == "__main__":
    V.main()
