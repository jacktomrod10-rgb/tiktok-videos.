"""Episode 46 (long): How does your toaster know when to pop? Posts 16:00 on 18 Dec 2026.
    python3 -I videos/2026-12-18-toaster-popup/make.py tts | stills ... | render videos/2026-12-18-toaster-popup.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "toaster-popup", episode=46, title="What makes your toast *pop up*?", music="pluck",
    lines=[
        "There's a magnet holding your toast down.",
        "Push the lever, and a metal plate on it sticks to an electromagnet. No power, no magnet, which is why many toasters won't stay down unplugged.",
        "The moment you push down, a little timer circuit starts counting.",
        "When time's up, it cuts the magnet's power. A spring yanks the toast up, and that same movement switches the heat off.",
        "So on these toasters, the browning dial doesn't turn up the heat. It just sets how long the magnet holds on.",
        "Older toasters do it with no electronics at all, just a strip of two metals stuck together.",
        "As it heats up, one metal grows more than the other, so the strip bends, until it trips the catch.",
        "And it all started with burnt toast. In a Minnesota factory canteen, busy cooks kept forgetting to switch the toaster off.",
        "So in nineteen nineteen, a worker there, Charles Strite, designed a toaster with a timer and springs. His patent came through in nineteen twenty-one.",
        "What number is your toaster's dial on? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "There's a *magnet* holding your toast *down*.",
        "Push the lever, and a *metal plate* on it sticks to an *electromagnet*. No power, no magnet, which is why many toasters *won't stay down* unplugged.",
        "The moment you push down, a little *timer* circuit starts *counting*.",
        "When *time's up*, it cuts the magnet's power. A *spring* yanks the toast up, and that same movement switches the *heat off*.",
        "So on these toasters, the *browning dial* doesn't turn up the *heat*. It just sets how *long* the magnet holds on.",
        "Older toasters do it with *no electronics* at all, just a strip of *two metals* stuck together.",
        "As it heats up, one metal *grows more* than the other, so the strip *bends*, until it trips the *catch*.",
        "And it all started with *burnt toast*. In a *Minnesota* factory canteen, busy cooks kept *forgetting* to switch the toaster off.",
        "So in *1919*, a worker there, *Charles Strite*, designed a toaster with a *timer* and *springs*. His *patent* came through in *1921*.",
        "What *number* is *your* toaster's dial on? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

from studio.kit import _phrase_spans, _phrases

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _env2(n, sr, a=0.01, r=0.05):
    tt = np.arange(n) / sr
    return np.minimum(1, tt / a) * np.minimum(1, np.maximum(0, (n / sr - tt)) / r)

def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(46)
    if kind == "clack":                     # lever pushed down / latching
        n = int(0.12 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        body = np.sin(2 * np.pi * np.cumsum(420 * np.exp(-tt * 25) + 160) / sr)
        return (0.35 * noise * np.exp(-tt * 70) + 0.5 * body * np.exp(-tt * 40)) * _env2(n, sr, 0.001, 0.02)
    if kind == "tick":                      # timer tick
        n = int(0.04 * sr); tt = np.arange(n) / sr
        return 0.35 * np.sin(2 * np.pi * 3200 * tt) * np.exp(-tt * 160)
    if kind == "click":                     # switch
        n = int(0.06 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(4) / 4, "same")
        return 0.6 * hi * np.exp(-tt * 120)
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
BODY, BODY_D, BODY_L = (204, 212, 222), (126, 134, 148), (232, 238, 244)
INSIDE = (26, 32, 44)
CRUMB, CRUST = (242, 218, 166), (200, 144, 76)
TOASTED, TOASTED_C = (186, 116, 52), (126, 74, 34)
BURNT, BURNT_C = (48, 36, 30), (30, 24, 22)
COPPER = (206, 122, 62)
CORE = (112, 120, 134)
WIRE_OFF = (118, 90, 82)
HOT, HOT2 = (255, 128, 44), (255, 196, 90)
KNOB = (40, 44, 52)
STEEL, STEEL_D = (156, 166, 182), (110, 120, 136)
SPRING_C = (176, 186, 200)
PAPER, PAPER_D, INKP = (242, 236, 220), (204, 194, 170), (46, 42, 36)
STAMP = (210, 50, 56)
SMOKE = (96, 104, 118)

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

_WT = []
def WT(i, w):
    """Start time of word w (0-based) of display line i, as the captions time it."""
    if not _WT:
        chunks = K.build_chunks(V.display, V.timing["lines"], V.timing["total"])
        flat = [wt for c in chunks for wt in c[3]]
        k = 0
        for d in V.display:
            n = len(d.split())
            _WT.append([a for a, b in flat[k:k + n]]); k += n
    return _WT[i][min(w, len(_WT[i]) - 1)]

def plus_button(p, cx, cy, k, t, t0):
    if k <= 0: return
    r = 40 * eback(clamp(k))
    p.circle(cx, cy, r, fill=RED)
    p.line([(cx - r * .45, cy), (cx + r * .45, cy)], fill=WHITE, width=10)
    p.line([(cx, cy - r * .45), (cx, cy + r * .45)], fill=WHITE, width=10)
    if t > t0 + 0.4:
        u = (t - t0 - 0.4) % 1.1 / 1.1
        p.circle(cx, cy, lerp(44, 70, u), outline=YEL, width=7 * (1 - u) + 1)

def comment_bubble(p, cx, cy, k, t, sc0=1.0):
    if k <= 0: return
    sc = eback(clamp(k)) * sc0
    w, h = 300 * sc, 170 * sc
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40 * sc, fill=WHITE, shadow=True)
    p.poly([(cx - w * 0.25, cy + h / 2 - 4), (cx - w * 0.38, cy + h / 2 + 50 * sc), (cx - w * 0.05, cy + h / 2 - 4)], WHITE)
    for i in range(3):
        jy = -12 * max(0.0, math.sin(t * 7 - i * 0.9)) * sc
        p.circle(cx + (i - 1) * 64 * sc, cy + jy, 18 * sc, fill=INK)

def arrow_to(p, a, b, k, col=YEL, width=9, head=28):
    if k <= 0: return
    e = (lerp(a[0], b[0], eo(clamp(k))), lerp(a[1], b[1], eo(clamp(k))))
    p.arrow(a, e, col, width, head)

# ---------------- drawing helpers ----------------
def zigzag_v(x, y0, y1, amp, n):
    pts = [(x, y0)]
    for i in range(1, 2 * n):
        pts.append((x + (amp if i % 2 else -amp), y0 + (y1 - y0) * i / (2 * n)))
    pts.append((x, y1))
    return pts

def zigzag_h(x0, x1, y, amp, n):
    pts = [(x0, y)]
    for i in range(1, 2 * n):
        pts.append((x0 + (x1 - x0) * i / (2 * n), y + (amp if i % 2 else -amp)))
    pts.append((x1, y))
    return pts

def bread(p, x0, y0, w, h, toast=0.0, burnt=0.0):
    """Front view of a slice: crust, crumb and a domed top. toast/burnt: 0..1."""
    crust = mix(mix(CRUST, TOASTED_C, toast), BURNT_C, burnt)
    crumb = mix(mix(CRUMB, TOASTED, toast), BURNT, burnt)
    r = w * 0.30
    for cx in (x0 + w * 0.30, x0 + w * 0.70):
        p.circle(cx, y0 + r * 0.9, r, fill=crust)
    p.rr([x0, y0 + r * 0.7, x0 + w, y0 + h], w * 0.14, fill=crust)
    m = max(6, w * 0.08)
    r2 = r - m
    for cx in (x0 + w * 0.30, x0 + w * 0.70):
        p.circle(cx, y0 + r * 0.9, r2, fill=crumb)
    p.rr([x0 + m, y0 + r * 0.8, x0 + w - m, y0 + h - m], w * 0.1, fill=crumb)

def element(p, x, y0, y1, heat, s=1.0):
    pts = zigzag_v(x, y0, y1, 11 * s, 7)
    if heat > 0.02:
        p.line(pts, mix(INSIDE, HOT, 0.55 * heat), 16 * s)
    p.line(pts, mix(WIRE_OFF, HOT2, heat), 6 * s)

def toaster(p, ox, oy, s, down=0.0, mag=0.0, heat=0.0, toast=0.0, bread_dy=0.0, hl_plate=0.0, hl_mag=0.0,
            hl_spring=0.0, unplug=None, t=0.0, switch_on=None):
    """Cut-away pop-up toaster. Local units: body 620 x 440 at (0, 0); s = scale."""
    X = lambda x: ox + x * s
    Y = lambda y: oy + y * s
    bar = lerp(180, 360, clamp(down))
    # plug and socket (scene 1 only)
    if unplug is not None:
        u = eio(clamp(unplug))
        p.rr([X(-130), Y(460), X(-30), Y(540)], 16 * s, fill=(236, 236, 230))
        p.rr([X(-112), Y(476), X(-48), Y(524)], 10 * s, fill=(206, 206, 200))
        for hx in (-94, -66):
            p.rr([X(hx - 5), Y(492), X(hx + 5), Y(510)], 3, fill=(60, 60, 64))
        py = -70 * u
        p.line([(X(-80), Y(404 + py)), (X(-80), Y(380 + py * 0.6)), (X(-55), Y(366)), (X(0), Y(366))], (52, 56, 64), 12 * s)
        for hx in (-94, -66):
            p.rect([X(hx - 4), Y(450 + py), X(hx + 4), Y(500 + py)], fill=(200, 200, 206))
        p.rr([X(-112), Y(404 + py), X(-48), Y(456 + py)], 12 * s, fill=(52, 56, 64))
    # body + window
    p.rr([X(0), Y(0), X(620), Y(440)], 60 * s, fill=BODY, shadow=True)
    win = mix(INSIDE, (74, 44, 34), 0.7 * heat)
    with p.flat():
        p.rr([X(30), Y(30), X(590), Y(424)], 28 * s, fill=win)
    # side slot for the lever
    p.rr([X(598), Y(150), X(614), Y(400)], 6 * s, fill=(70, 76, 88))
    # heating elements
    for ex in (64, 260, 452):
        element(p, X(ex), Y(52), Y(340), heat, s)
    # spring (anchor at top, hook on the carriage)
    sc = mix(SPRING_C, YEL, hl_spring)
    p.rect([X(492), Y(36), X(528), Y(48)], fill=STEEL_D)
    p.line(zigzag_v(X(510), Y(48), Y(bar), 18 * s, 9), sc, 6 * s)
    # bread on the carriage
    for bx in (100, 290):
        bread(p, X(bx), Y(bar - 290 - bread_dy), 130 * s, 290 * s, toast=toast)
    # carriage bar, plate, magnet
    p.rr([X(70), Y(bar), X(600), Y(bar + 18)], 8 * s, fill=(150, 158, 170))
    pc = mix((176, 184, 196), YEL, hl_plate)
    p.rect([X(480), Y(bar + 18), X(580), Y(bar + 30)], fill=pc)
    if hl_plate > 0.02:
        p.rr([X(468), Y(bar + 10), X(592), Y(bar + 38)], 8 * s, outline=YEL, width=5 * hl_plate)
    # electromagnet: core + copper coil
    p.rect([X(480), Y(392), X(580), Y(422)], fill=CORE)
    for i in range(9):
        cx = 488 + i * 10.5
        p.line([(X(cx), Y(392)), (X(cx), Y(422))], COPPER, 5 * s)
    if mag > 0.02:
        ph = (t * 2.2) % 1.0
        for j in range(3):
            u = (ph + j / 3) % 1.0
            rr_ = (60 + 70 * u) * s
            col = mix(win, YEL, mag * (1 - u))
            p.arc([X(530) - rr_, Y(407) - rr_ * 0.55, X(530) + rr_, Y(407) + rr_ * 0.55], 190, 350, col, 4 * s)
    if hl_mag > 0.02:
        p.rr([X(470), Y(384), X(590), Y(430)], 8 * s, outline=YEL, width=5 * hl_mag)
    # top lid (bread passes behind it)
    p.rr([X(-8), Y(-16), X(628), Y(30)], 20 * s, fill=BODY_L)
    # feet
    for fx in (60, 520):
        p.rr([X(fx), Y(436), X(fx + 50), Y(452)], 6 * s, fill=(70, 76, 88))
    # lever: stem through the slot + knob outside
    p.line([(X(596), Y(bar + 9)), (X(626), Y(bar + 9))], (150, 158, 170), 14 * s)
    p.rr([X(622), Y(bar - 18), X(722), Y(bar + 34)], 16 * s, fill=KNOB)
    return dict(bar=bar, X=X, Y=Y)

def mini_toaster(p, cx, cy, sc, pop=0.0, glow=0.0, toast=0.0):
    w, h = 220 * sc, 150 * sc
    up = 70 * sc * eback(clamp(pop))
    for dx in (-48, 48):
        bread(p, cx + dx * sc - 34 * sc, cy - h / 2 - 60 * sc - up + 50 * sc, 68 * sc, 110 * sc, toast=toast)
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 34 * sc, fill=BODY, shadow=True)
    p.rr([cx - w / 2 - 4 * sc, cy - h / 2 - 8 * sc, cx + w / 2 + 4 * sc, cy - h / 2 + 14 * sc], 10 * sc, fill=BODY_L)
    p.rr([cx + w / 2 - 2 * sc, cy - 20 * sc - (0 if pop > 0.5 else 0), cx + w / 2 + 26 * sc, cy], 6 * sc, fill=KNOB)
    p.circle(cx - w / 2 + 30 * sc, cy + h / 2 - 28 * sc, 9 * sc, fill=mix((70, 76, 88), (255, 90, 60), glow))

def dial(p, cx, cy, r, val, hl=0.0, nums=6, numsize=54, label=True):
    """Browning dial; val is a continuous setting 1..nums."""
    def ang(n): return math.radians(225 - (n - 1) * 270 / (nums - 1))
    if hl > 0.02:
        p.circle(cx, cy, r + 42 + 8 * hl, outline=YEL, width=7 * hl)
    p.circle(cx, cy, r + 30, fill=(58, 64, 78))
    p.circle(cx, cy, r, fill=(232, 236, 242))
    for n in range(1, nums + 1):
        a = ang(n)
        tx, ty = cx + (r + 62) * math.cos(a), cy - (r + 62) * math.sin(a)
        near = clamp(1 - abs(val - n) * 1.6)
        p.text((tx, ty), str(n), f2("anton", numsize), mix(WHITE, YEL, near))
    a = ang(val)
    # grip bar across the knob, pointer end marked
    gx, gy = math.cos(a), -math.sin(a)
    p.line([(cx - gx * r * 0.82, cy - gy * r * 0.82), (cx + gx * r * 0.82, cy + gy * r * 0.82)], (70, 78, 92), r * 0.34)
    p.circle(cx + gx * r * 0.62, cy + gy * r * 0.62, r * 0.09, fill=RED)
    p.circle(cx, cy, r * 0.12, fill=(96, 104, 118))

def flame(p, cx, cy, sc, t, ph=0.0):
    wob = 1 + 0.08 * math.sin(t * 9 + ph)
    h = 70 * sc * wob
    p.poly([(cx, cy - h), (cx + 26 * sc, cy - 14 * sc), (cx + 22 * sc, cy + 10 * sc), (cx, cy + 22 * sc),
            (cx - 22 * sc, cy + 10 * sc), (cx - 26 * sc, cy - 14 * sc)], ORANGE)
    p.poly([(cx, cy - h * 0.55), (cx + 12 * sc, cy), (cx, cy + 14 * sc), (cx - 12 * sc, cy)], YEL)

def clock_icon(p, cx, cy, r, t):
    p.circle(cx, cy, r, fill=WHITE)
    p.circle(cx, cy, r * 0.8, fill=(30, 36, 50))
    a = t * 3
    p.line([(cx, cy), (cx + r * 0.6 * math.sin(a), cy - r * 0.6 * math.cos(a))], YEL, max(3, r * 0.14))
    p.line([(cx, cy), (cx, cy - r * 0.4)], WHITE, max(3, r * 0.14))

def smoke(p, x, y, t, n=5, sc=1.0, k=1.0):
    if k <= 0: return
    for i in range(n):
        u = ((t * 0.45 + i / n) % 1.0)
        r = (18 + 40 * u) * sc
        xx = x + math.sin(u * 6 + i) * 22 * sc
        p.circle(xx, y - u * 220 * sc, r * k, fill=mix(SMOKE, BG2, u * 0.85))

# ---------------- early asks (comment + follow), top slot ----------------
TOP = 372
ASK = (4.0, 8.0)
FOLLOW = (8.75, 12.6)
QTEXT = "WHAT NUMBER IS YOUR TOASTER ON?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 118, TOP, kq, t, sc0=0.34)
        pill(p, 588, TOP, QTEXT, kq, bg=WHITE, size=30)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: the magnet ----------------
PUSH = (0.22, 0.55)
def s1_marks():
    return dict(magnet=WT(0, 2), down=WT(0, 6), metal=WT(1, 5), electro=WT(1, 12), nopower=WT(1, 13),
                why=WT(1, 17), push2=WT(1, 21), wont=WT(1, 22), end=V.L(1)[1])

def s1_down(t, m):
    d = eio(prog(t, *PUSH))
    if t >= m["nopower"]:
        d = 1 - eback(prog(t, m["nopower"] + 0.15, m["nopower"] + 0.55))
        # pushed down twice more, springs straight back each time
        for tp in (m["push2"] - 0.35, m["wont"] + 0.45):
            if tp <= t < tp + 0.8:
                d = eio(prog(t, tp, tp + 0.25)) * (1 - eback(prog(t, tp + 0.3, tp + 0.7)))
    return d

@V.scene(0, 1)
def magnet_scene(p, t, L):
    m = s1_marks()
    d = s1_down(t, m)
    mag = prog(t, PUSH[1], PUSH[1] + 0.12) * (1 - prog(t, m["nopower"], m["nopower"] + 0.1))
    heat = prog(t, PUSH[1], PUSH[1] + 1.2) * (1 - prog(t, m["nopower"], m["nopower"] + 0.6))
    unplug = prog(t, m["nopower"] - 0.15, m["nopower"] + 0.15)
    hl_plate = bump(t, m["metal"] - 0.1, m["metal"] + 0.2, m["nopower"] - 0.4, m["nopower"] - 0.1)
    hl_mag = bump(t, m["electro"] - 0.1, m["electro"] + 0.2, m["nopower"] - 0.4, m["nopower"] - 0.1) + bump(t, m["magnet"] - 0.1, m["magnet"] + 0.2, m["down"], m["down"] + 0.3)
    kin = eback(prog(t, 0.0, 0.3))
    s = lerp(0.85, 1.0, kin)
    ox, oy = 510 - 310 * s, 820 - 220 * s
    toaster(p, ox, oy, s, down=d, mag=mag, heat=heat, toast=0.15 * heat, hl_plate=hl_plate, hl_mag=clamp(hl_mag),
            unplug=unplug, t=t)
    # push arrow on the lever
    ka = bump(t, 0.0, 0.12, PUSH[1], PUSH[1] + 0.2)
    if ka > 0:
        y = lerp(700, 860, eio(prog(t, *PUSH)))
        p.arrow((872, y - 150), (872, y - 40), YEL, 14, 40)
    # labels (bottom slot)
    lab = None
    if m["magnet"] - 0.1 <= t < m["metal"] - 0.1: lab = ("MAGNET", m["magnet"] - 0.1, YEL, INK)
    elif t < m["electro"] - 0.1 and t >= m["metal"] - 0.1: lab = ("METAL PLATE", m["metal"] - 0.1, YEL, INK)
    elif m["electro"] - 0.1 <= t < m["nopower"] - 0.1: lab = ("ELECTROMAGNET", m["electro"] - 0.1, YEL, INK)
    elif m["nopower"] - 0.1 <= t < m["why"]: lab = ("NO POWER = NO MAGNET", m["nopower"] - 0.1, RED, WHITE)
    elif t >= m["why"]: lab = ("UNPLUGGED: WON'T STAY DOWN", m["why"], RED, WHITE)
    if lab:
        pill(p, 560, 1110, lab[0], prog(t, lab[1], lab[1] + 0.25), bg=lab[2], fg=lab[3], size=36)
    kar = bump(t, m["magnet"], m["magnet"] + 0.2, m["metal"] - 0.3, m["metal"] - 0.1) + bump(t, m["electro"], m["electro"] + 0.2, m["nopower"] - 0.3, m["nopower"] - 0.1)
    if kar > 0:
        arrow_to(p, (690, 1080), (722, 1040), clamp(kar))
    # "held down" tag near the lever
    kh = bump(t, m["down"] - 0.1, m["down"] + 0.2, ASK[0] - 0.3, ASK[0])
    pill(p, 840, 520, "HELD DOWN", kh, bg=YEL, size=38)
    if t >= m["why"]:
        cross(p, 900, 690, 40, prog(t, m["wont"], m["wont"] + 0.2), shake_t=t - m["wont"])
    early_asks(p, t)

# ---------------- scene 2: the timer ----------------
def s2_marks():
    a2, e2 = V.L(2)
    return dict(a=a2, push=a2 + 0.05, timer=WT(2, 7), up=WT(3, 1), cut=WT(3, 4), spring=WT(3, 9),
                yank=WT(3, 10), heatoff=WT(3, 20), end=V.L(3)[1])

@V.scene(2, 3)
def timer_scene(p, t, L):
    m = s2_marks()
    pushed = eio(prog(t, m["push"], m["push"] + 0.3))
    released = prog(t, m["yank"] - 0.15, m["yank"] + 0.35)
    d = pushed * (1 - eback(released))
    mag = prog(t, m["push"] + 0.3, m["push"] + 0.4) * (1 - prog(t, m["cut"], m["cut"] + 0.15))
    heat = prog(t, m["push"] + 0.3, m["push"] + 1.2) * (1 - prog(t, m["heatoff"], m["heatoff"] + 0.5))
    toast = 0.15 + 0.6 * prog(t, m["push"] + 0.3, m["up"])
    fly = 90 * math.sin(math.pi * prog(t, m["yank"], m["yank"] + 0.7)) if t > m["yank"] else 0.0
    s = 0.78
    ox, oy = 120, 640
    info = toaster(p, ox, oy, s, down=d, mag=mag, heat=heat, toast=toast, bread_dy=fly,
                   hl_mag=bump(t, m["cut"] - 0.1, m["cut"] + 0.15, m["spring"] - 0.3, m["spring"]),
                   hl_spring=bump(t, m["spring"] - 0.1, m["spring"] + 0.15, m["heatoff"] - 0.3, m["heatoff"]), t=t)
    # timer dial (top right)
    cx, cy, r = 830, 700, 130
    kin = eback(prog(t, m["a"] - 0.1, m["a"] + 0.25))
    if kin > 0:
        rr_ = r * kin
        fill_k = prog(t, m["push"] + 0.3, m["up"])
        done = t >= m["up"]
        flash = bump(t, m["up"], m["up"] + 0.08, m["up"] + 0.3, m["up"] + 0.6)
        p.circle(cx, cy, rr_ + 16, fill=mix((58, 64, 78), YEL, flash))
        p.circle(cx, cy, rr_, fill=(24, 30, 44))
        if fill_k > 0:
            p.arc([cx - rr_ + 14, cy - rr_ + 14, cx + rr_ - 14, cy + rr_ - 14], -90, -90 + 360 * fill_k,
                  GREEN if done else YEL, 22 * kin)
        for i in range(12):
            a = i * math.pi / 6
            p.line([(cx + (rr_ - 44) * math.sin(a), cy - (rr_ - 44) * math.cos(a)),
                    (cx + (rr_ - 32) * math.sin(a), cy - (rr_ - 32) * math.cos(a))], (110, 122, 140), 4)
        ha = 2 * math.pi * fill_k
        p.line([(cx, cy), (cx + (rr_ - 50) * math.sin(ha), cy - (rr_ - 50) * math.cos(ha))], WHITE, 8)
        p.circle(cx, cy, 10, fill=WHITE)
        # wire from the timer to the magnet
        mx0 = info["X"](580); my = info["Y"](407)
        path = [(cx, cy + rr_ + 16), (cx, my), (mx0 + 6, my)]
        p.line(path, mix((70, 78, 92), (120, 128, 140), 1 - mag), 8)
        if mag > 0.5:
            flow_dots(p, path, t, speed=0.9, n=6, r=8, fill=YEL)
    pill(p, 830, 495, "TIMER", bump(t, m["timer"] - 0.1, m["timer"] + 0.2, m["up"] - 0.2, m["up"]), bg=YEL, size=40)
    pill(p, 830, 495, "TIME'S UP!", prog(t, m["up"], m["up"] + 0.2), bg=GREEN, size=40)
    # labels (bottom slot)
    lab = None
    if m["cut"] - 0.1 <= t < m["spring"] - 0.1: lab = ("MAGNET OFF", m["cut"] - 0.1, RED, WHITE)
    elif m["spring"] - 0.1 <= t < m["heatoff"] - 0.1: lab = ("SPRING PULLS IT UP", m["spring"] - 0.1, YEL, INK)
    elif t >= m["heatoff"] - 0.1: lab = ("HEAT OFF", m["heatoff"] - 0.1, GREEN, INK)
    if lab:
        pill(p, 540, 1095, lab[0], prog(t, lab[1], lab[1] + 0.25), bg=lab[2], fg=lab[3], size=40)
    early_asks(p, t)

# ---------------- scene 3: the browning dial ----------------
def s3_marks():
    a4, e4 = V.L(4)
    return dict(a=a4, dial=WT(4, 5), doesnt=WT(4, 7), heat=WT(4, 11), sets=WT(4, 14), long=WT(4, 16), end=e4)

@V.scene(4)
def dial_scene(p, t, L):
    m = s3_marks()
    kin = eback(prog(t, m["a"] - 0.3, m["a"] + 0.1))
    turn = eio(prog(t, m["doesnt"], m["doesnt"] + 0.9))
    turn2 = eio(prog(t, m["sets"], m["sets"] + 0.9))
    val = 2 + 2 * turn + 2 * turn2 - 3 * eio(prog(t, m["long"] + 0.6, m["long"] + 1.2)) * 0
    hl = bump(t, m["dial"] - 0.1, m["dial"] + 0.2, m["doesnt"], m["doesnt"] + 0.3)
    if kin > 0:
        dial(p, 290, 660, 150 * kin, val, hl=hl, numsize=int(50 * kin) + 1)
    pill(p, 290, 392, "BROWNING DIAL", prog(t, m["a"], m["a"] + 0.3), bg=WHITE, size=34)
    # right panel: heat row and time row
    kh = prog(t, m["doesnt"] - 0.2, m["doesnt"] + 0.2)
    if kh > 0:
        p.text((600, 560), "HEAT", f2("anton", int(60 * eback(kh)) + 1), WHITE, anchor="lm")
        for i in range(3):
            flame(p, 780 + i * 80, 570, 0.8 * eback(kh), t, i)
    kx = prog(t, m["heat"] - 0.1, m["heat"] + 0.2)
    pill(p, 790, 665, "SAME HEAT", kx, bg=WHITE, size=36)
    kt = prog(t, m["sets"] - 0.2, m["sets"] + 0.2)
    if kt > 0:
        p.text((600, 790), "TIME", f2("anton", int(60 * eback(kt)) + 1), WHITE, anchor="lm")
        clock_icon(p, 950, 790, 34 * eback(kt), t)
        bl = lerp(60, 330, clamp((val - 2) / 4)) * eo(kt)
        p.rr([600, 840, 600 + bl, 880], 20, fill=YEL)
    pill(p, 790, 940, "MORE TIME = DARKER", prog(t, m["long"], m["long"] + 0.25), bg=YEL, size=34)
    # toast getting darker along the bottom (follows the dial)
    k4 = prog(t, m["a"] + 0.2, m["a"] + 0.6)
    if k4 > 0:
        for i in range(4):
            x = 110 + i * 120
            shade = clamp((val - 1) / 5) * (i + 1) / 4
            bread(p, x, 930, 96 * eback(k4), 120 * eback(k4), toast=clamp(shade * 1.4), burnt=clamp(shade * 1.4 - 1.0))

# ---------------- scene 4: the bimetal strip ----------------
SX, SY, SL = 200, 760, 600
KMAX = 0.62
KHIT = 0.5
def strip_pts(kL, off, n=36):
    pts = []
    for i in range(n + 1):
        th = kL * i / n
        sx = SL * i / n
        if abs(kL) < 1e-4:
            x, y = SX + sx, SY
        else:
            R = SL / kL
            x, y = SX + R * math.sin(th), SY - R * (1 - math.cos(th))
        pts.append((x + off * math.sin(th), y + off * math.cos(th)))
    return pts

def s4_marks():
    a5, e5 = V.L(5); a6, e6 = V.L(6)
    return dict(a5=a5, noel=WT(5, 5), strip=WT(5, 11), two=WT(5, 13), stuck=WT(5, 15), a6=a6, heats=WT(6, 2),
                grows=WT(6, 6), bends=WT(6, 14), trips=WT(6, 17), catch=WT(6, 19), end=e6)

@V.scene(5, 6)
def bimetal_scene(p, t, L):
    m = s4_marks()
    heat = prog(t, m["heats"] - 0.2, m["heats"] + 0.8)
    bend = eio(prog(t, m["grows"], m["trips"])) * KHIT + eo(prog(t, m["trips"], m["trips"] + 0.4)) * (KMAX - KHIT)
    # heater coil + rising heat
    if t >= m["a5"] - 0.3:
        kc = prog(t, m["a5"] - 0.2, m["a5"] + 0.2)
        p.line(zigzag_h(220, 760, 920, 14, 12), mix(WIRE_OFF, HOT2, heat), 8 * kc + 1)
        if heat > 0.05:
            for i in range(6):
                x = 270 + i * 90
                u = (t * 0.8 + i * 0.37) % 1.0
                ys = 890 - u * 70
                pts = [(x + 10 * math.sin(j * 0.9 + t * 6 + i), ys - j * 8) for j in range(6)]
                p.line(pts, mix(BG2, ORANGE, heat * (1 - u)), 5)
    # no electronics: a circuit chip, crossed out, before the strip arrives
    kchip = eback(prog(t, m["a5"] - 0.2, m["a5"] + 0.2)) * (1 - eio(prog(t, m["strip"] - 0.4, m["strip"])))
    if kchip > 0.01:
        cx, cy, hw = 560, 690, 105 * kchip
        for j in range(5):
            o = (j - 2) * hw * 0.38
            p.line([(cx - hw - 26 * kchip, cy + o), (cx + hw + 26 * kchip, cy + o)], (170, 178, 192), 10 * kchip)
            p.line([(cx + o, cy - hw - 26 * kchip), (cx + o, cy + hw + 26 * kchip)], (170, 178, 192), 10 * kchip)
        p.rr([cx - hw, cy - hw, cx + hw, cy + hw], 16 * kchip, fill=(36, 42, 56))
        p.rr([cx - hw * 0.55, cy - hw * 0.55, cx + hw * 0.55, cy + hw * 0.55], 8 * kchip, fill=(58, 66, 84))
        cross(p, cx, cy, 120 * kchip, prog(t, m["noel"], m["noel"] + 0.2), shake_t=t - m["noel"])
    # clamp block
    p.rr([110, 700, 210, 830], 14, fill=STEEL_D, shadow=True)
    p.rect([150, 690, 172, 840], fill=(80, 88, 102))
    # the strip: two layers slide together
    ks = prog(t, m["strip"] - 0.2, m["stuck"])
    if ks > 0:
        gap = 70 * (1 - eio(ks))
        kL = bend
        bot = mix(BRASS, HOT2, 0.25 * heat)
        p.line(strip_pts(kL, 12 + gap), bot, 24)
        p.line(strip_pts(kL, -12 - gap), STEEL, 24)
        # 'grows more' arrows along the bottom layer
        kg = bump(t, m["grows"] - 0.1, m["grows"] + 0.2, m["bends"], m["bends"] + 0.3)
        if kg > 0:
            pts = strip_pts(kL, 64)
            a, b = pts[6], pts[30]
            p.arrow(pts[18], b, YEL, 8 * kg, 26 * kg)
            p.arrow(pts[18], a, YEL, 8 * kg, 26 * kg)
    pill(p, 470, 1040, "THIS ONE GROWS MORE", bump(t, m["grows"] - 0.1, m["grows"] + 0.2, m["bends"], m["bends"] + 0.3), bg=YEL, size=34)
    # the catch: a red lever pivoting at its right end
    kcatch = eback(prog(t, m["trips"], m["trips"] + 0.35))
    phi = math.radians(32) * kcatch
    px, py = 905, 596
    def R(x, y):
        dx, dy = x - px, y - py
        return (px + dx * math.cos(phi) + dy * math.sin(phi), py - dx * math.sin(phi) + dy * math.cos(phi))
    kc_in = prog(t, m["a6"] - 0.3, m["a6"])
    if kc_in > 0:
        poly = [R(770, 584), R(915, 584), R(915, 606), R(770, 606)]
        p.poly(poly, RED)
        p.circle(px, py, 13, fill=(80, 88, 102))
        pill(p, 830, 525, "CATCH", bump(t, m["a6"] - 0.2, m["a6"] + 0.1, m["trips"] + 0.6, m["trips"] + 0.9), bg=WHITE, size=34)
    # little toaster pops when the catch goes
    kt = prog(t, m["a6"] - 0.3, m["a6"] + 0.1)
    if kt > 0:
        mini_toaster(p, 860, 1040, 0.62 * eback(kt), pop=prog(t, m["trips"] + 0.15, m["trips"] + 0.5),
                     glow=heat * (1 - prog(t, m["trips"], m["trips"] + 0.3)), toast=0.6 * heat)
    pill(p, 860, 840, "POP!", prog(t, m["trips"] + 0.25, m["trips"] + 0.5), bg=YEL, size=44)
    # top labels
    lab = None
    if t < m["noel"] - 0.1: lab = ("OLDER TOASTERS", m["a5"] - 0.1, WHITE, INK)
    elif t < m["strip"] - 0.1: lab = ("NO ELECTRONICS", m["noel"] - 0.1, RED, WHITE)
    elif t < m["a6"]: lab = ("TWO METALS, STUCK TOGETHER", m["strip"] - 0.1, YEL, INK)
    elif t < m["bends"]: lab = ("HEAT", m["heats"] - 0.1, ORANGE, INK)
    else: lab = ("IT BENDS", m["bends"] - 0.1, YEL, INK)
    pill(p, 470, 470, lab[0], prog(t, lab[1], lab[1] + 0.25), bg=lab[2], fg=lab[3], size=40)

# ---------------- scene 5: burnt toast and Strite ----------------
def s5_marks():
    a7, e7 = V.L(7); a8, e8 = V.L(8)
    return dict(a7=a7, burnt=WT(7, 5), minn=WT(7, 9), canteen=WT(7, 10), cooks=WT(7, 12), forget=WT(7, 15),
                a8=a8, y1919=WT(8, 2), name=WT(8, 6), timer=WT(8, 13), springs=WT(8, 15), patent=WT(8, 17),
                y1921=WT(8, 21), end=e8)

def old_toaster(p, cx, cy, sc, glow, t):
    w, h = 230 * sc, 190 * sc
    p.rr([cx - w / 2, cy + h / 2 - 16 * sc, cx + w / 2, cy + h / 2 + 10 * sc], 8 * sc, fill=(80, 70, 60))
    for dx in (-0.36, 0.0, 0.36):
        x = cx + dx * w
        p.line([(x, cy - h / 2), (x, cy + h / 2 - 10 * sc)], (150, 156, 168), 8 * sc)
    for j in range(4):
        y = cy - h / 2 + 30 * sc + j * 40 * sc
        p.line([(cx - w / 2 + 14 * sc, y), (cx + w / 2 - 14 * sc, y)], mix(WIRE_OFF, HOT2, glow), 7 * sc)
    p.rr([cx - w / 2, cy - h / 2 - 16 * sc, cx + w / 2, cy - h / 2 + 4 * sc], 8 * sc, fill=(150, 156, 168))
    # switch, stuck on
    p.rr([cx + w / 2 + 8 * sc, cy + 10 * sc, cx + w / 2 + 70 * sc, cy + 60 * sc], 10 * sc, fill=KNOB)
    p.text((cx + w / 2 + 39 * sc, cy + 36 * sc), "ON", f2("dm", int(26 * sc) + 1), mix(MUTED, RED, glow))

@V.scene(7, 8)
def history_scene(p, t, L):
    m = s5_marks()
    out = eio(prog(t, m["a8"] - 0.2, m["a8"] + 0.4))
    # line 7: plate with burning toast + an old toaster left on
    if out < 1:
        dy = -900 * out
        kin = eback(prog(t, m["a7"] - 0.3, m["a7"] + 0.1))
        burn = prog(t, m["burnt"] - 0.2, m["burnt"] + 0.8)
        p.ell([90, 960 + dy, 520, 1060 + dy], fill=(232, 232, 226))
        p.ell([140, 975 + dy, 470, 1045 + dy], fill=(214, 214, 208))
        if kin > 0:
            bread(p, 305 - 110 * kin, 720 + dy + 260 * (1 - kin), 220 * kin, 270 * kin, toast=0.6 + 0.4 * burn, burnt=burn)
        smoke(p, 305, 720 + dy, t, n=6, sc=1.0, k=burn)
        kt = eback(prog(t, m["cooks"] - 0.3, m["cooks"] + 0.1))
        if kt > 0:
            old_toaster(p, 770, 860 + dy, 1.0 * kt, glow=0.6 + 0.4 * pulse(t, 0.7), t=t)
            smoke(p, 770, 740 + dy, t, n=5, sc=0.8, k=prog(t, m["forget"] - 0.2, m["forget"] + 0.4))
        pill(p, 300, 1110 + dy, "BURNT TOAST", bump(t, m["burnt"] - 0.1, m["burnt"] + 0.2, m["a8"] + 5, m["a8"] + 6), bg=RED, fg=WHITE, size=36)
        lab = None
        if m["minn"] - 0.1 <= t < m["canteen"]: lab = ("MINNESOTA", m["minn"] - 0.1)
        elif t >= m["canteen"]: lab = ("FACTORY CANTEEN", m["canteen"] - 0.1)
        if lab:
            pill(p, 540, 470 + dy, lab[0], prog(t, lab[1], lab[1] + 0.25), bg=WHITE, size=40)
        pill(p, 770, 1110 + dy, "LEFT ON", prog(t, m["forget"] - 0.1, m["forget"] + 0.2), bg=YEL, size=36)
    # line 8: 1919, the patent
    if t >= m["a8"] - 0.2:
        k19 = eback(prog(t, m["y1919"] - 0.15, m["y1919"] + 0.2))
        if k19 > 0:
            p.text((540, 470), "1919", f2("anton", int(120 * k19) + 1), YEL)
        kc = eo(prog(t, m["a8"], m["a8"] + 0.5))
        if kc > 0:
            yy = lerp(1300, 0, kc)
            x0, y0, x1, y1 = 300, 580 + yy, 780, 1080 + yy
            p.rr([x0, y0, x1, y1], 18, fill=PAPER, shadow=True)
            p.text((540, y0 + 52), "BREAD-TOASTER", f2("anton", 44), INKP)
            p.line([(x0 + 40, y0 + 92), (x1 - 40, y0 + 92)], PAPER_D, 4)
            for j in range(3):
                p.line([(x0 + 40, y1 - 120 + j * 30), (x1 - 40 - 60 * (j % 2), y1 - 120 + j * 30)], PAPER_D, 6)
            # sketch: toaster outline, toast popping on a loop, spring and clock
            sx, sy = 540, y0 + 270
            u = (t - m["a8"]) % 1.6 / 1.6
            pop = math.sin(math.pi * clamp(u / 0.5)) if u < 0.5 else 0.0
            for dx in (-60, 20):
                p.rr([sx + dx, sy - 70 - 60 * pop, sx + dx + 50, sy + 20 - 60 * pop], 12, outline=INKP, width=4)
            p.rr([sx - 110, sy - 40, sx + 110, sy + 90], 22, fill=PAPER, outline=INKP, width=5)
            p.line(zigzag_v(sx + 140, sy - 30, sy + 80, 12, 5), INKP, 4)
            p.circle(sx - 150, sy + 20, 30, outline=INKP, width=4)
            p.line([(sx - 150, sy + 20), (sx - 150, sy)], INKP, 4)
            p.line([(sx - 150, sy + 20), (sx - 136, sy + 28)], INKP, 4)
            # stamp
            ks = eback(prog(t, m["y1921"] - 0.1, m["y1921"] + 0.2))
            if ks > 0:
                w, h = 210 * ks, 96 * ks
                cx, cy = 640, y1 - 150
                p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 14, outline=STAMP, width=8 * ks)
                p.text((cx, cy + 2), "1921", f2("anton", int(66 * ks) + 1), STAMP)
        pill(p, 540, 1120, "CHARLES STRITE", prog(t, m["name"] - 0.1, m["name"] + 0.2) * (1 - prog(t, m["timer"] - 0.3, m["timer"])), bg=WHITE, size=36)
        pill(p, 170, 760, "TIMER", prog(t, m["timer"] - 0.1, m["timer"] + 0.2), bg=YEL, size=36)
        pill(p, 890, 760, "SPRINGS", prog(t, m["springs"] - 0.1, m["springs"] + 0.2), bg=YEL, size=36)
        pill(p, 540, 1120, "PATENT", prog(t, m["patent"] - 0.1, m["patent"] + 0.2), bg=WHITE, size=40)

# ---------------- scene 6: comment ask + follow ----------------
@V.scene(9, 10)
def outro(p, t, L):
    a9, e9 = L(9); a10, e10 = L(10)
    gone = eio(prog(t, a10 - 0.25, a10 + 0.15))
    if gone < 1:
        dy = -1200 * gone
        k1 = eback(prog(t, a9 - 0.3, a9 + 0.1))
        val = 3.5 + 2.4 * math.sin((t - a9) * 2.2)
        if k1 > 0:
            dial(p, 540, 720 + dy, 170 * k1, val, numsize=int(56 * k1) + 1)
            p.text((540, 720 + dy), "?", f2("anton", int(110 * k1) + 1), YEL)
        pill(p, 540, 460 + dy, "WHAT NUMBER IS YOURS?", prog(t, WT(9, 1) - 0.1, WT(9, 1) + 0.2), bg=YEL, size=44)
        comment_bubble(p, 860, 960 + dy, prog(t, WT(9, 7), WT(9, 7) + 0.3), t, sc0=0.5)
        pill(p, 540, 1100 + dy, "TELL ME IN THE COMMENTS", prog(t, WT(9, 7), WT(9, 7) + 0.3), bg=WHITE, size=38)
    fk = prog(t, a10 + 0.05, a10 + 0.4)
    if fk > 0:
        pill(p, 575, 560, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 560, fk, t, a10 + 0.05)
        p.text((540, 720), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 850), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        mini_toaster(p, 540, 1040, 0.62 * eback(fk), pop=prog(t, a10 + 0.8, a10 + 1.1), toast=0.6)

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    m1 = s1_marks()
    out = [(0.05, "pop"), (PUSH[1] - 0.05, "clack"), (PUSH[1] + 0.05, "thud"), (m1["magnet"], "pop"), (m1["down"], "pop"),
           (ASK[0], "pop"), (FOLLOW[0], "pop"), (m1["metal"], "pop"), (m1["electro"], "pop"),
           (m1["nopower"] - 0.1, "click"), (m1["nopower"] + 0.2, "boing")]
    for tp in (m1["push2"] - 0.35, m1["wont"] + 0.45):
        out += [(tp + 0.2, "clack"), (tp + 0.35, "boing")]
    out += [(m1["wont"], "thud")]
    m2 = s2_marks()
    out += [(m2["push"] + 0.25, "clack"), (m2["push"] + 0.35, "thud"), (m2["timer"], "pop")]
    tt = m2["push"] + 0.6
    while tt < m2["up"] - 0.1:
        out.append((tt, "tick")); tt += 0.5
    out += [(m2["up"], "ding"), (m2["cut"], "click"), (m2["yank"] - 0.1, "boing"), (m2["heatoff"], "click")]
    m3 = s3_marks()
    out += [(m3["a"], "pop"), (m3["doesnt"], "tick"), (m3["doesnt"] + 0.3, "tick"), (m3["doesnt"] + 0.6, "tick"),
            (m3["heat"], "pop"), (m3["sets"], "tick"), (m3["sets"] + 0.3, "tick"), (m3["sets"] + 0.6, "tick"), (m3["long"], "pop")]
    m4 = s4_marks()
    out += [(m4["a5"], "pop"), (m4["noel"], "pop"), (m4["stuck"] - 0.05, "clack"), (m4["grows"], "pop"),
            (m4["bends"], "pop"), (m4["trips"], "click"), (m4["trips"] + 0.2, "boing"), (m4["trips"] + 0.3, "ding")]
    m5 = s5_marks()
    out += [(m5["burnt"], "pop"), (m5["minn"], "pop"), (m5["cooks"], "pop"), (m5["y1919"], "pop"), (m5["name"], "pop"),
            (m5["timer"], "pop"), (m5["springs"], "pop"), (m5["y1921"], "thud")]
    a9, _ = L(9); a10, _ = L(10)
    out += [(WT(9, 1), "pop"), (WT(9, 7), "pop"), (a10 + 0.05, "pop"), (a10 + 0.85, "boing"), (a10 + 1.0, "ding")]
    return out

if __name__ == "__main__":
    V.main()
