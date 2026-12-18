"""Episode 44 (long): Why is the red light on top? Posts 19:00 on 18 Dec 2026.
    python3 -I videos/2026-12-18-traffic-light-order/make.py tts | stills ... | render videos/2026-12-18-traffic-light-order.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "traffic-light-order", episode=44, title="Why is the *red* light on *top*?", music="pluck",
    lines=[
        "Can't tell red from green? Traffic lights still work.",
        "Red goes at the top. So if the top light's on, you stop, whatever colour it looks.",
        "About one in twelve men, and one in two hundred women, have colour vision deficiency.",
        "The most common kind makes red and green hard to tell apart. The two colours that matter most at a traffic light.",
        "Some can only tell the red and green lights apart by where they sit: red above green.",
        "That order is written into a treaty. Signed in Vienna in nineteen sixty-eight, it puts red uppermost, and amber in the middle.",
        "America's own rulebook agrees: red goes above yellow and green.",
        "Lay a light on its side, and red still has a fixed spot. In America, it's always on the left.",
        "It isn't perfect. On a dark, wet night, telling where the light sits can be hard.",
        "And in Britain, red and amber light up together, just before green. Top two on still means stop.",
        "Are the traffic lights where you live stacked up, or on their side? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Can't tell *red* from *green*? Traffic lights *still work*.",
        "Red goes at the *top*. So if the top light's on, you *stop*, whatever colour it *looks*.",
        "About *1 in 12* men, and *1 in 200* women, have colour vision *deficiency*.",
        "The most common kind makes *red* and *green* hard to tell apart. The two colours that matter *most* at a traffic light.",
        "Some can only tell the red and green lights apart by *where* they sit: *red above green*.",
        "That order is written into a *treaty*. Signed in *Vienna* in *1968*, it puts red *uppermost*, and amber in the *middle*.",
        "*America's* own rulebook agrees: red goes *above* yellow and green.",
        "Lay a light on its *side*, and red still has a *fixed* spot. In America, it's always on the *left*.",
        "It isn't *perfect*. On a *dark*, *wet* night, telling where the light sits can be *hard*.",
        "And in *Britain*, red and amber light up *together*, just before green. Top two on still means *stop*.",
        "Are the traffic lights where *you* live *stacked* up, or on their *side*? Tell me in the *comments*.",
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
    rng = np.random.default_rng(44)
    if kind == "click":                     # relay click as a lamp changes
        n = int(0.05 * sr); tt = np.arange(n) / sr
        return 0.45 * (np.sin(2 * np.pi * 1600 * tt) * np.exp(-tt / 0.004) + 0.5 * rng.standard_normal(n) * np.exp(-tt / 0.002))
    if kind == "rain":                      # soft rain on glass
        n = int(4.6 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(4) / 4, "same")
        drops = np.zeros(n)
        for k in range(120):
            a = int(rng.uniform(0, n - 400)); drops[a:a + 300] += rng.uniform(0.2, 0.6) * np.sin(np.arange(300) * rng.uniform(0.3, 0.6)) * np.exp(-np.arange(300) / 60)
        return (0.16 * hi + 0.18 * drops) * _env2(n, sr, 0.4, 0.6)
    if kind == "wipe":
        n = int(0.5 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        lo = np.convolve(noise, np.ones(30) / 30, "same")
        return 0.5 * lo * np.sin(np.pi * tt / 0.5)
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
HOUS, HOUS_E = (40, 44, 52), (78, 86, 100)
PLATE, PLATE_E = (16, 18, 22), (250, 204, 64)
VISOR = (22, 24, 30)
SOCKET = (18, 20, 24)
POLE = (126, 134, 148)
LAMP_ON = [(255, 52, 48), (255, 176, 0), (40, 215, 100)]
LAMP_OFF = [(80, 28, 30), (80, 60, 20), (20, 64, 42)]
PAPER, PAPER_D = (242, 236, 220), (204, 194, 170)
BOOK, BOOK_D = (40, 92, 176), (26, 62, 124)
NIGHT, NIGHT_L = (8, 12, 24), (22, 30, 50)
GLASSDROP = (150, 170, 200)
ROAD, ROAD_L = (52, 56, 64), (92, 98, 108)
FIG = (96, 116, 142)
CAR, CAR_D = (90, 170, 255), (50, 110, 190)

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

_PC = {}
def P(i, k=0):
    """Start time of phrase k (split at punctuation) of line i."""
    key = (i, k)
    if key not in _PC:
        li = V.timing["lines"][i]
        spans, _, _ = _phrase_spans(li, _phrases(V.display[i].split()))
        _PC[key] = li["start"] + spans[min(k, len(spans) - 1)][0]
    return _PC[key]

_WT = []
def WT(i, w):
    """Start time of word w (0-based) of line i, as the captions time it."""
    if not _WT:
        chunks = K.build_chunks(V.display, V.timing["lines"], V.timing["total"])
        flat = [wt for c in chunks for wt in c[3]]
        k = 0
        for d in V.display:
            n = len(d.split())
            _WT.append([a for a, b in flat[k:k + n]]); k += n
    return _WT[i][min(w, len(_WT[i]) - 1)]

# ---------------- colour-vision simulation (illustrative) ----------------
# Machado, Oliveira & Fernandes (2009) matrix for deuteranopia, the commonest red-green type, applied in linear RGB.
_DEUT = np.array([[0.367322, 0.860646, -0.227968],
                  [0.280085, 0.672501, 0.047413],
                  [-0.011820, 0.042940, 0.968881]], np.float32)
_c = np.arange(256, dtype=np.float32) / 255
_LUT = np.where(_c <= 0.04045, _c / 12.92, ((_c + 0.055) / 1.055) ** 2.4).astype(np.float32)

def sim_rgb(rgb):
    lin = _LUT[rgb]
    out = np.clip(lin @ _DEUT.T, 0, 1)
    enc = np.where(out <= 0.0031308, 12.92 * out, 1.055 * np.power(out, 1 / 2.4) - 0.055)
    return (enc * 255 + 0.5).astype(np.uint8)

def sim_col(c):
    return tuple(int(v) for v in sim_rgb(np.array([[c]], np.uint8))[0, 0])

def sim_image(im, k=1.0, box=None):
    """Simulate deuteranopia on an RGBA image in place (optionally only inside box, in 2x pixels)."""
    x0, y0, x1, y1 = box if box else (0, 0, im.width, im.height)
    x0, y0 = max(0, int(x0)), max(0, int(y0)); x1, y1 = min(im.width, int(x1)), min(im.height, int(y1))
    if x1 <= x0 or y1 <= y0 or k <= 0: return
    arr = np.array(im.crop((x0, y0, x1, y1)))
    rgb = arr[..., :3]
    s = sim_rgb(rgb)
    arr[..., :3] = s if k >= 0.999 else (rgb + (s.astype(np.float32) - rgb) * k).astype(np.uint8)
    im.paste(Image.fromarray(arr, "RGBA"), (x0, y0))

# ---------------- drawing helpers ----------------
def paste_clip(dst, im, x, y):
    cx0, cy0 = max(0, -x), max(0, -y)
    cx1, cy1 = min(im.width, dst.width - x), min(im.height, dst.height - y)
    if cx1 <= cx0 or cy1 <= cy0: return
    dst.alpha_composite(im.crop((cx0, cy0, cx1, cy1)), (x + cx0, y + cy0))

_GL = {}
def glow(p, cx, cy, r, col, a=0.5):
    if a <= 0.01 or r < 2: return
    key = (int(r), col, int(a * 40))
    if key not in _GL:
        n = int(2 * r * S) + 2
        yy, xx = np.mgrid[0:n, 0:n]
        d = np.hypot(xx - n / 2, yy - n / 2) / (r * S)
        arr = np.zeros((n, n, 4), np.uint8)
        arr[..., :3] = col
        arr[..., 3] = (np.clip(1 - d, 0, 1) ** 2.2 * 255 * (key[2] / 40)).astype(np.uint8)
        _GL[key] = Image.fromarray(arr, "RGBA")
    im = _GL[key]
    paste_clip(p.img, im, int(cx * S - im.width / 2), int(cy * S - im.height / 2))

def sub(p, cx, cy, w, h, fn, ang=0.0, sim=0.0):
    """Draw fn(q, w/2, h/2) into its own layer, optionally colour-simulate and rotate it, then composite at (cx, cy)."""
    im = Image.new("RGBA", (int(w * S), int(h * S)), (0, 0, 0, 0))
    q = Pen(im)
    fn(q, w / 2, h / 2)
    if sim > 0: sim_image(im, sim)
    if abs(ang) > 0.05: im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    paste_clip(p.img, im, int(cx * S - im.width / 2), int(cy * S - im.height / 2))

LS, LR = 170, 62

def lamp_y(cy, i, sc):
    return cy + (i - 1) * LS * sc

def draw_light(p, cx, cy, sc, lv, present=(1, 1, 1), plate=True, pole=0, glow_k=1.0):
    """A three-lamp signal head. lv: brightness 0..1 for red, amber, green (top to bottom)."""
    if pole:
        p.rect([cx - 15 * sc, cy + 300 * sc, cx + 15 * sc, cy + 300 * sc + pole], fill=POLE)
    if plate:
        p.rr([cx - 150 * sc, cy - 330 * sc, cx + 150 * sc, cy + 330 * sc], 28 * sc, fill=PLATE, outline=PLATE_E, width=max(2, 9 * sc))
    p.rr([cx - 100 * sc, cy - 282 * sc, cx + 100 * sc, cy + 282 * sc], 42 * sc, fill=HOUS, outline=HOUS_E, width=max(1, 4 * sc))
    for i in range(3):
        k = clamp(lv[i])
        if present[i] and k > 0.03 and glow_k > 0:
            glow(p, cx, lamp_y(cy, i, sc), 185 * sc, LAMP_ON[i], 0.62 * k * glow_k)
    for i in range(3):
        y = lamp_y(cy, i, sc)
        with p.flat():
            p.circle(cx, y, (LR + 8) * sc, fill=SOCKET)
            if present[i]:
                k = clamp(lv[i])
                c = mix(LAMP_OFF[i], LAMP_ON[i], k)
                p.circle(cx, y, LR * sc, fill=c)
                p.circle(cx, y, LR * 0.62 * sc, fill=mix(c, WHITE, 0.10 + 0.30 * k))
                p.circle(cx - 20 * sc, y - 22 * sc, 13 * sc, fill=mix(c, WHITE, 0.45 + 0.3 * k))
        p.arc([cx - (LR + 16) * sc, y - (LR + 16) * sc, cx + (LR + 16) * sc, y + (LR + 16) * sc], 192, 348, VISOR, max(2, 15 * sc))

def lv_of(state):
    return {"R": (1, 0, 0), "A": (0, 1, 0), "G": (0, 0, 1), "RA": (1, 1, 0), "OFF": (0, 0, 0)}[state]

def blend_lv(t, steps):
    """steps: [(time, state)], quick 0.12 s cross-fade between states."""
    cur = lv_of(steps[0][1])
    for (t0, st) in steps[1:]:
        if t >= t0:
            k = prog(t, t0, t0 + 0.12)
            nxt = lv_of(st)
            cur = tuple(lerp(a, b, k) for a, b in zip(cur, nxt))
    return cur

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

# ---------------- asks (comment + follow), top slot ----------------
TOP = 372
ASK = (4.0, 8.0)
FOLLOW = (8.75, 12.6)
QTEXT = "STACKED OR SIDEWAYS WHERE YOU LIVE?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 118, TOP, kq, t, sc0=0.34)
        pill(p, 588, TOP, QTEXT, kq, bg=WHITE, size=30)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: you see / some see ----------------
LX, RX, CY1, SC1 = 250, 830, 760, 0.85

def s1_steps():
    a1, e1 = V.L(1)
    return [(0.0, "R"), (WT(0, 4) - 0.05, "G"), (WT(0, 7) - 0.05, "R")]

@V.scene(0, 1)
def intro(p, t, L):
    a1, e1 = L(1)
    k = eback(prog(t, 0.05, 0.45))
    lv = blend_lv(t, s1_steps())
    yy = CY1 + 60 * (1 - k)
    draw_light(p, LX, yy, SC1 * max(0.05, k), lv, pole=200)
    sub(p, RX, yy, 320, 960, lambda q, x, y: draw_light(q, x, y, SC1 * max(0.05, k), lv, pole=200), sim=1.0)
    pill(p, LX, 1100, "YOU SEE", prog(t, 0.3, 0.6), bg=WHITE, size=38)
    pill(p, RX, 1100, "SOME SEE", prog(t, 0.45, 0.75), bg=YEL, size=38)
    # question then tick on the right
    kq = bump(t, WT(0, 4), WT(0, 4) + 0.25, P(0, 1) + 0.2, P(0, 1) + 0.4)
    if kq > 0:
        p.text((540, 740), "?", f2("anton", int(150 * eback(kq)) + 1), YEL)
    tick(p, 540, 740, 60, bump(t, WT(0, 7), WT(0, 7) + 0.3, a1 - 0.2, a1))
    # line 1: position tells you
    yt, yb = lamp_y(CY1, 0, SC1), lamp_y(CY1, 2, SC1)
    kt = prog(t, a1 + 0.1, a1 + 0.4)
    if kt > 0:
        arrow_to(p, (430, yt), (LX + 80, yt), kt)
        arrow_to(p, (650, yt), (RX - 80, yt), kt)
        lbl = "TOP = STOP" if t > P(1, 2) - 0.05 else "TOP"
        pill(p, 540, yt, lbl, kt, bg=RED if lbl != "TOP" else YEL, fg=WHITE if lbl != "TOP" else INK, size=40)
    tick(p, RX + 118, yt, 34, prog(t, P(1, 3), P(1, 3) + 0.3))
    early_asks(p, t)

# ---------------- scene 2: how many, and which colours ----------------
def person(p, cx, cy, col, sc=1.0):
    p.circle(cx, cy - 46 * sc, 24 * sc, fill=col)
    p.rr([cx - 34 * sc, cy - 14 * sc, cx + 34 * sc, cy + 62 * sc], 26 * sc, fill=col)

def eye(p, cx, cy, sc, t):
    w, h = 70 * sc, 36 * sc
    pts = [(cx + w * math.cos(a), cy + h * math.sin(a) * (1 if math.sin(a) > 0 else 1)) for a in np.linspace(0, 2 * math.pi, 40)]
    p.poly(pts, WHITE)
    look = 10 * sc * math.sin(t * 2.4)
    p.circle(cx + look, cy, 20 * sc, fill=(60, 120, 90))
    p.circle(cx + look, cy, 9 * sc, fill=INK)

@V.scene(2, 3)
def stats(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    out = eio(prog(t, a3 - 0.35, a3 + 0.25))
    if out < 1:
        dy = -950 * out
        k1 = eback(prog(t, a2, a2 + 0.35))
        if k1 > 0:
            p.text((540, 480 + dy), "1 IN 12 MEN", f2("anton", int(84 * k1) + 1), WHITE)
        hi = (1, 1)
        for r in range(2):
            for c in range(6):
                kk = prog(t, a2 + 0.1 + (r * 6 + c) * 0.05, a2 + 0.35 + (r * 6 + c) * 0.05)
                if kk <= 0: continue
                cx, cy = 175 + c * 146, 640 + r * 165 + dy
                lit = (r, c) == hi and t > WT(2, 3) - 0.05
                col = YEL if lit else FIG
                sc = eback(kk) * (1 + (0.08 * math.sin(t * 6) if lit else 0))
                person(p, cx, cy, col, sc)
        k2 = eback(prog(t, P(2, 1), P(2, 1) + 0.35))
        if k2 > 0:
            p.text((540, 945 + dy), "1 IN 200 WOMEN", f2("anton", int(64 * k2) + 1), WHITE)
        for idx in range(200):
            r, c = divmod(idx, 25)
            kk = prog(t, P(2, 1) + 0.1 + idx * 0.004, P(2, 1) + 0.3 + idx * 0.004)
            if kk <= 0: continue
            lit = (r, c) == (4, 16) and t > WT(2, 8) - 0.05
            rad = 8 * eo(kk) * (1.5 + 0.25 * math.sin(t * 6) if lit else 1)
            p.circle(162 + c * 31.5, 1010 + r * 19 + dy, rad, fill=YEL if lit else FIG)
        ke = bump(t, P(2, 2), P(2, 2) + 0.3, a3 - 0.5, a3 - 0.3)
        if ke > 0:
            eye(p, 175 + 146, 640 + 165 - 46 + dy, eback(ke) * 0.42, t)
    # part B: red and green through the lens
    if t > a3 - 0.3:
        RXD, GXD, YD, RD = 300, 780, 700, 150
        kin = eo(prog(t, a3 - 0.2, a3 + 0.4))
        p11 = P(3, 1)
        m = eio(prog(t, p11 + 0.15, p11 + 1.1))          # discs move into a traffic light
        cyl, scl = 700, 0.82
        hk = prog(t, p11 + 0.2, p11 + 0.7)
        if hk > 0:
            draw_light(p, 540, cyl, scl * eback(hk), (0, 0, 0), present=(0, 0, 0), pole=0)
        ka = prog(t, p11 + 0.95, p11 + 1.3)
        steps_on = t > p11 + 1.2
        if steps_on:
            ph = int((t - p11 - 1.2) / 0.8) % 2
            lv = (1, 0, 0) if ph == 0 else (0, 0, 1)
            draw_light(p, 540, cyl, scl, (lv[0], ka * 0.0, lv[2]), present=(1, 1, 1))
        else:
            rx, ry = lerp(RXD, 540, m), lerp(YD + 600 * (1 - kin), lamp_y(cyl, 0, scl), m)
            gx, gy = lerp(GXD, 540, m), lerp(YD + 600 * (1 - kin), lamp_y(cyl, 2, scl), m)
            rr = lerp(RD, LR * scl, m)
            glow(p, rx, ry, rr * 1.9, LAMP_ON[0], 0.45)
            glow(p, gx, gy, rr * 1.9, LAMP_ON[2], 0.45)
            with p.flat():
                p.circle(rx, ry, rr, fill=LAMP_ON[0]); p.circle(gx, gy, rr, fill=LAMP_ON[2])
            if ka > 0:
                with p.flat(): p.circle(540, lamp_y(cyl, 1, scl), LR * scl * eback(ka), fill=LAMP_OFF[1])
            # the lens sweeps across, then back
            sx = lerp(60, 1000, eio(prog(t, WT(3, 5) - 0.1, WT(3, 10))))
            sx = lerp(sx, 60, eio(prog(t, p11 - 0.35, p11 + 0.1)))
            if sx > 62:
                sim_image(p.img, 1.0, (60 * S, 500 * S, sx * S, 920 * S))
                with p.flat():
                    p.line([(sx, 505), (sx, 915)], WHITE, 6)
                p.rr([60, 500, sx, 920], 30, outline=WHITE, width=5)
                pill(p, clamp(sx - 130, 190, 890), 960, "SOME SEE", 1.0, bg=YEL, size=36)
            kh = bump(t, WT(3, 10) - 0.1, WT(3, 10) + 0.2, p11 - 0.4, p11 - 0.2)
            if kh > 0:
                p.text((540, YD), "?", f2("anton", int(130 * eback(kh)) + 1), WHITE)
                pill(p, 540, 1060, "HARD TO TELL APART", kh, bg=WHITE, size=38)
        km = prog(t, WT(3, 17) - 0.1, WT(3, 17) + 0.25)
        if km > 0:
            pill(p, 540, 1110, "THE TWO THAT MATTER MOST", km, bg=YEL, size=36)
    early_asks(p, t)

# ---------------- scene 3: position is the clue ----------------
@V.scene(4)
def position(p, t, L):
    a4, e4 = L(4)
    cx, cy, sc = 340, 740, 0.95
    steps = [(0.0, "R"), (a4 + 1.3, "G"), (a4 + 2.6, "R"), (P(4, 1) + 0.15, "R"), (P(4, 1) + 0.75, "G"), (e4 - 0.2, "R")]
    lv = blend_lv(t, steps)
    k = eback(prog(t, a4 - 0.3, a4 + 0.1))
    sub(p, cx, cy, 340, 800, lambda q, x, y: draw_light(q, x, y, sc * max(0.05, k), lv), sim=1.0)
    pill(p, cx, 1110, "SOME SEE", prog(t, a4 - 0.1, a4 + 0.2), bg=YEL, size=36)
    # position meter
    mx, y0, y1 = 640, lamp_y(cy, 0, sc), lamp_y(cy, 2, sc)
    km = eo(prog(t, a4, a4 + 0.4))
    if km > 0:
        p.rr([mx - 14, y0 - 60, mx + 14, lerp(y0 - 60, y1 + 60, km)], 14, fill=SLATE_L)
        for yy in (y0, lamp_y(cy, 1, sc), y1):
            if km > 0.6: p.circle(mx, yy, 10, fill=MUTED)
        on = 0 if lv[0] >= lv[2] else 2
        target = y0 if on == 0 else y1
        # marker eases to the lit lamp
        ym = y0 * lv[0] + y1 * lv[2] if (lv[0] + lv[2]) > 0.01 else y0
        ym /= max(0.01, lv[0] + lv[2])
        p.poly([(mx - 40, ym), (mx - 74, ym - 24), (mx - 74, ym + 24)], YEL)
        p.line([(cx + 120, ym), (mx - 76, ym)], YEL, 5)
        rb = prog(t, P(4, 1) - 0.1, P(4, 1) + 0.25)
        f = f2("anton", 64)
        if rb < 1:
            p.text((820, y0), "TOP", f, WHITE)
            p.text((820, y1), "BOTTOM", f, WHITE)
        if rb > 0:
            p.text((820, y0), "RED", f2("anton", int(72 * eback(rb)) + 1), LAMP_ON[0])
            p.text((820, y1), "GREEN", f2("anton", int(72 * eback(rb)) + 1), LAMP_ON[2])
            ka = prog(t, P(4, 1) + 0.3, P(4, 1) + 0.7)
            if ka > 0:
                p.arrow((820, y1 - 70), (820, lerp(y1 - 70, y0 + 70, eo(ka))), WHITE, 10, 32)
                pill(p, 820, (y0 + y1) / 2, "ABOVE", ka, bg=WHITE, size=34)
    kw = bump(t, WT(4, 11) - 0.1, WT(4, 11) + 0.2, P(4, 1) - 0.2, P(4, 1))
    if kw > 0:
        pill(p, 760, 460, "WHERE IT SITS", kw, bg=YEL, size=42)

# ---------------- scene 4: the treaty, the US rulebook, and sideways lights ----------------
def treaty(p, x0, y0, t, hl1, hl2, stamp):
    w, h = 400, 600
    p.rr([x0, y0, x0 + w, y0 + h], 14, fill=PAPER, shadow=True)
    f = f2("dm", 27)
    p.text((x0 + w / 2, y0 + 58), "CONVENTION ON", f, INK)
    p.text((x0 + w / 2, y0 + 94), "ROAD SIGNS AND SIGNALS", f2("dm", 25), INK)
    p.line([(x0 + 40, y0 + 128), (x0 + w - 40, y0 + 128)], PAPER_D, 3)
    p.text((x0 + 40, y0 + 168), "ARTICLE 23", f2("anton", 34), INK, anchor="lm")
    for i, ww in enumerate([300, 260, 310, 0, 0, 280, 220]):
        if ww: p.rr([x0 + 40, y0 + 205 + i * 42, x0 + 40 + ww, y0 + 219 + i * 42], 7, fill=PAPER_D)
    for j, (k, txt, col) in enumerate([(hl1, "RED: UPPERMOST", LAMP_ON[0]), (hl2, "AMBER: MIDDLE", (200, 130, 0))]):
        if k > 0:
            yy = y0 + 330 + j * 42
            p.rr([x0 + 30, yy - 20, x0 + 30 + 340 * eo(k), yy + 20], 10, fill=YEL)
            if k > 0.5: p.text((x0 + 46, yy), txt, f2("dm", 28), col if False else INK, anchor="lm")
    if stamp > 0:
        sc = lerp(1.6, 1.0, eo(stamp))
        cx, cy = x0 + w / 2, y0 + h - 90
        p.rr([cx - 150 * sc, cy - 44 * sc, cx + 150 * sc, cy + 44 * sc], 12 * sc, outline=RED, width=7)
        p.text((cx, cy), "VIENNA  1968", f2("anton", max(8, int(46 * sc))), RED)

def rulebook(p, x0, y0, k_tick, t, t0):
    w, h = 380, 520
    p.rr([x0 + 14, y0 + 10, x0 + w + 14, y0 + h + 10], 16, fill=WHITE)
    p.rr([x0, y0, x0 + w, y0 + h], 16, fill=BOOK)
    p.rect([x0, y0, x0 + 34, y0 + h], fill=BOOK_D)
    p.text((x0 + w / 2 + 16, y0 + 120), "US", f2("anton", 86), WHITE)
    p.text((x0 + w / 2 + 16, y0 + 210), "RULEBOOK", f2("anton", 58), WHITE)
    p.text((x0 + w / 2 + 16, y0 + 280), "TRAFFIC SIGNALS", f2("dm", 26), (200, 220, 250))
    sx, sy = x0 + w / 2 + 16, y0 + 400
    draw_light(p, sx - 60, sy, 0.17, (1, 0, 0), plate=False)
    p.text((sx + 40, sy - 29), "RED", f2("dm", 22), WHITE, anchor="lm")
    p.text((sx + 40, sy + 29), "ABOVE", f2("dm", 22), WHITE, anchor="lm")
    tick(p, x0 + w - 10, y0 + 20, 46, k_tick)

@V.scene(5, 7)
def rules(p, t, L):
    a5, e5 = L(5); a6, e6 = L(6); a7, e7 = L(7)
    gone = eio(prog(t, a7 - 0.3, a7 + 0.3))
    px = lerp(-460, 80, eo(prog(t, a5 - 0.3, a5 + 0.3))) - 620 * gone
    # the light, built lamp by lamp
    lx, ly, sc = 760, 760, 0.85
    tr, ta, tg = WT(5, 15) - 0.35, WT(5, 20) - 0.35, WT(5, 20) + 0.35
    present = (t > tr + 0.35, t > ta + 0.35, t > tg + 0.35)
    lvr = 1.0 if t > tr + 0.35 else 0
    lva = prog(t, ta + 0.35, ta + 0.45) * (1 - prog(t, a6 - 0.2, a6))
    lvg = 0.0
    # line 6: flash top to bottom, in order
    p61 = P(6, 1)
    if t > p61:
        ph = (t - p61) / 0.55
        j = int(ph) % 3
        lvr, lva, lvg = [(1, 0, 0), (0, 1, 0), (0, 0, 1)][j]
    if t > a7 - 0.3:
        lvr, lva, lvg = 0.85 + 0.15 * math.sin(t * 5), 0, 0
    lvs = (lvr, lva, lvg)
    # position and rotation (line 7: lay it on its side)
    mv = eio(prog(t, a7 - 0.2, a7 + 0.5))
    rot = 90 * eio(prog(t, a7 + 0.35, a7 + 1.5))
    cx, cy = lerp(lx, 540, mv), lerp(ly, 690, mv)
    hk = eback(prog(t, a5 - 0.1, a5 + 0.3))
    # mast arm for the sideways light
    karm = prog(t, a7 + 1.3, a7 + 1.7)
    if karm > 0:
        p.rect([60, 520, lerp(60, 540, eo(karm)), 540], fill=POLE)
        if karm > 0.9: p.rect([530, 520, 550, 600], fill=POLE)
    sub(p, cx, cy, 340, 720, lambda q, x, y: draw_light(q, x, y, sc * max(0.05, hk), lvs, present=present, pole=0), ang=rot)
    # lamps dropping in
    for (t0, i) in ((tr, 0), (ta, 1), (tg, 2)):
        u = prog(t, t0, t0 + 0.35)
        if 0 < u < 1:
            yy = lerp(300, lamp_y(ly, i, sc), u ** 2)
            with p.flat(): p.circle(lx, yy, LR * sc, fill=LAMP_ON[i])
    if gone < 1:
        k1 = prog(t, tr - 0.1, tr + 0.3)
        k2 = prog(t, ta - 0.1, ta + 0.3)
        treaty(p, px, 450, t, k1, k2, prog(t, WT(5, 11) - 0.1, WT(5, 11) + 0.25))
        if k1 > 0 and t < a6:
            arrow_to(p, (px + 380, 780), (lx - 92, lamp_y(ly, 0, sc) + 10), prog(t, tr, tr + 0.3), width=8)
        if k2 > 0 and t < a6:
            arrow_to(p, (px + 380, 822), (lx - 92, lamp_y(ly, 1, sc)), prog(t, ta, ta + 0.3), width=8)
        # line 6: the US rulebook slides over the treaty
        kb = eo(prog(t, a6 - 0.3, a6 + 0.25))
        if kb > 0:
            rulebook(p, lerp(-420, px + 10, kb), lerp(1300, 500, kb), prog(t, WT(6, 3) - 0.1, WT(6, 3) + 0.2), t, a6)
        kag = bump(t, WT(6, 3) - 0.05, WT(6, 3) + 0.25, a7 - 0.4, a7 - 0.2)
        if kag > 0: pill(p, 760, 1095, "SAME ORDER", kag, bg=GREEN, size=40)
    # line 7 labels
    if t > a7:
        kf = bump(t, WT(7, 11) - 0.1, WT(7, 11) + 0.2, P(7, 2) - 0.2, P(7, 2))
        if kf > 0: pill(p, 540, 940, "FIXED SPOT", kf, bg=YEL, size=46)
        kl = prog(t, P(7, 2) - 0.05, P(7, 2) + 0.3)
        if kl > 0:
            rxl = cx - LS * sc
            arrow_to(p, (rxl, 930), (rxl, 770), kl, col=WHITE, width=10, head=32)
            pill(p, 400, 980, "RED ON THE LEFT", kl, bg=RED, fg=WHITE, size=44)
            pill(p, 400, 1080, "IN AMERICA", prog(t, WT(7, 14) - 0.1, WT(7, 14) + 0.2), bg=WHITE, size=36)
        # a car underneath, waiting at red
        kc = prog(t, a7 + 0.8, a7 + 2.2)
        if kc > 0:
            p.rr([60, 1120, 1000, 1150], 6, fill=ROAD)
            cxr = lerp(1150, 830, eo(kc))
            p.rr([cxr - 90, 1050, cxr + 90, 1112], 22, fill=CAR)
            p.rr([cxr - 55, 1018, cxr + 45, 1060], 16, fill=CAR_D)
            p.circle(cxr - 52, 1114, 18, fill=DARK); p.circle(cxr + 52, 1114, 18, fill=DARK)

# ---------------- scene 5: a dark, wet night ----------------
DROPS = []
_rr = __import__("random").Random(44)
for _ in range(26):
    DROPS.append((_rr.uniform(100, 960), _rr.uniform(460, 1060), _rr.uniform(6, 13)))
PIV = (540, 1140)

def wiper_ang(t, t0):
    u = max(0.0, t - t0)
    return 270 + 58 * math.sin(2 * math.pi * u / 1.9 - math.pi / 2)

def ang_of(x, y):
    return math.degrees(math.atan2(y - PIV[1], x - PIV[0])) % 360

@V.scene(8)
def night(p, t, L):
    a8, e8 = L(8)
    t0 = a8 - 0.3
    k = prog(t, t0, t0 + 0.3)
    with p.flat():
        p.rr([60, 420, 1000, 1150], 40, fill=NIGHT)
        # faint street glow and road
        p.rect([60, 1000, 1000, 1150], fill=(14, 18, 30))
    # the light: housing barely visible, one lamp glowing (simulated colour)
    lx, ly, sc = 540, 690, 0.72
    on = 0 if (t - a8) % 2.4 < 1.2 else 2
    lv = (1, 0, 0) if on == 0 else (0, 0, 1)
    def head(q, x, y):
        with q.flat():
            q.rr([x - 100 * sc, y - 282 * sc, x + 100 * sc, y + 282 * sc], 40 * sc, fill=(14, 18, 30))
            q.rect([x - 12 * sc, y + 282 * sc, x + 12 * sc, y + 282 * sc + 300], fill=(14, 18, 30))
        for i in range(3):
            if lv[i] > 0:
                glow(q, x, lamp_y(y, i, sc), 260 * sc, LAMP_ON[i], 0.75)
                glow(q, x, lamp_y(y, i, sc), 120 * sc, LAMP_ON[i], 0.9)
                with q.flat(): q.circle(x, lamp_y(y, i, sc), LR * sc, fill=mix(LAMP_ON[i], WHITE, 0.25))
    sub(p, lx, ly, 520, 920, head, sim=1.0)
    # rain streaks
    for j in range(34):
        fr = (j * 0.6180339) % 1.0
        x = 90 + 880 * fr
        per = 0.55 + 0.35 * ((j * 0.414) % 1.0)
        ph = ((t + j * 0.37) % per) / per
        y = lerp(478, 1130, ph)
        p.line([(x, y - 46), (x - 8, y)], (110, 130, 170), 3)
    # drops on the glass, cleared by the wiper
    w = wiper_ang(t, t0)
    for (x, y, r) in DROPS:
        phi = ang_of(x, y)
        last = None
        for s in range(0, 70):
            tt = t - s / 30
            if tt < t0: break
            w0, w1 = wiper_ang(tt, t0), wiper_ang(tt - 1 / 30, t0)
            if min(w0, w1) - 2 <= phi <= max(w0, w1) + 2:
                last = tt; break
        age = (t - last) if last is not None else 3.0
        rad = r * clamp(age / 1.2)
        if rad > 1.5:
            with p.flat():
                p.circle(x, y, rad, fill=GLASSDROP)
                p.circle(x - rad * 0.3, y - rad * 0.3, rad * 0.35, fill=(220, 230, 245))
    # wiper arm
    if k > 0:
        a = math.radians(w)
        tip = (PIV[0] + 470 * math.cos(a), PIV[1] + 470 * math.sin(a))
        p.line([PIV, tip], (12, 14, 18), 18)
        mid = (PIV[0] + 200 * math.cos(a), PIV[1] + 200 * math.sin(a))
        p.line([mid, tip], (40, 44, 52), 8)
        p.circle(PIV[0], PIV[1], 26, fill=(30, 32, 38))
    pill(p, 540, 470, "NOT PERFECT", bump(t, a8, a8 + 0.3, P(8, 1) - 0.1, P(8, 1) + 0.1), bg=WHITE, size=42)
    pill(p, 540, 470, "DARK + WET", bump(t, P(8, 1), P(8, 1) + 0.3, P(8, 3) - 0.1, P(8, 3) + 0.1), bg=BLUE, fg=INK, size=42)
    kq = prog(t, P(8, 3) - 0.05, P(8, 3) + 0.3)
    if kq > 0:
        pill(p, 540, 470, "TOP OR BOTTOM?", kq, bg=YEL, size=46)

# ---------------- scene 6: Britain's red and amber ----------------
def brit_steps():
    a9, e9 = V.L(9)
    return [(0.0, "R"), (WT(9, 8) - 0.05, "RA"), (WT(9, 11) - 0.1, "G"), (P(9, 3) - 0.05, "RA")]

@V.scene(9)
def britain(p, t, L):
    a9, e9 = L(9)
    steps = brit_steps()
    lv = blend_lv(t, steps)
    cx, cy, sc = 300, 740, 0.9
    k = eback(prog(t, a9 - 0.3, a9 + 0.1))
    draw_light(p, cx, cy + 40 * (1 - k), sc * max(0.05, k), lv, pole=120)
    pill(p, 720, 460, "IN BRITAIN", prog(t, WT(9, 2) - 0.1, WT(9, 2) + 0.2), bg=WHITE, size=44)
    # the sequence strip
    seq = ["R", "RA", "G", "A"]
    names = ["STOP", "STILL STOP", "GO", "STOP"]
    cur = 0
    for j, (t0, st) in enumerate(steps):
        if t >= t0: cur = {"R": 0, "RA": 1, "G": 2}[st]
    xs = [580, 700, 820, 940]
    for j, st in enumerate(seq):
        kk = prog(t, a9 + 0.1 + j * 0.12, a9 + 0.4 + j * 0.12)
        if kk <= 0: continue
        if j == cur:
            p.rr([xs[j] - 52, 560, xs[j] + 52, 830], 20, fill=YEL)
        draw_light(p, xs[j], 690, 0.36 * eback(kk), lv_of(st), plate=False, glow_k=0.6)
        if j < 3 and kk > 0.9:
            p.arrow((xs[j] + 40, 880), (xs[j + 1] - 40, 880), MUTED, 5, 16)
    kp = prog(t, P(9, 3) - 0.05, P(9, 3) + 0.3)
    if kp > 0:
        yt, ym = lamp_y(cy, 0, sc), lamp_y(cy, 1, sc)
        p.rr([cx - 178, yt - 100, cx + 178, ym + 100], 34, outline=WHITE, width=8)
        arrow_to(p, (cx + 330, (yt + ym) / 2 + 300), (cx + 192, (yt + ym) / 2 + 40), kp, col=WHITE, width=9)
        pill(p, 720, 1000, "TOP TWO = STOP", kp, bg=RED, fg=WHITE, size=46)
    else:
        kg = bump(t, WT(9, 8) - 0.05, WT(9, 8) + 0.25, WT(9, 11) - 0.2, WT(9, 11))
        if kg > 0: pill(p, 720, 1000, "RED + AMBER: GET READY", kg, bg=ORANGE, size=36)
        kg2 = bump(t, WT(9, 11) - 0.05, WT(9, 11) + 0.25, P(9, 3) - 0.25, P(9, 3) - 0.1)
        if kg2 > 0: pill(p, 720, 1000, "THEN GREEN", kg2, bg=GREEN, size=44)

# ---------------- scene 7: comment ask + follow ----------------
@V.scene(10, 11)
def outro(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    gone = eio(prog(t, a11 - 0.25, a11 + 0.15))
    if gone < 1:
        dy = -1200 * gone
        ph = int((t - a10) / 0.9) % 3
        lv = [(1, 0, 0), (0, 1, 0), (0, 0, 1)][ph]
        k1 = eback(prog(t, a10 - 0.25, a10 + 0.15))
        k2 = eback(prog(t, P(10, 1) - 0.2, P(10, 1) + 0.15))
        if k1 > 0:
            draw_light(p, 270, 700 + dy, 0.62 * k1, lv)
            pill(p, 270, 990 + dy, "STACKED?", prog(t, WT(10, 7) - 0.1, WT(10, 7) + 0.2), bg=YEL, size=46)
        if k2 > 0:
            sub(p, 740, 700 + dy, 260, 620, lambda q, x, y: draw_light(q, x, y, 0.62 * k2, lv), ang=90)
            pill(p, 740, 990 + dy, "SIDEWAYS?", prog(t, WT(10, 12) - 0.1, WT(10, 12) + 0.2), bg=YEL, size=46)
        comment_bubble(p, 540, 1090 + dy, prog(t, P(10, 2), P(10, 2) + 0.3), t, sc0=0.5)
        kc = prog(t, P(10, 2) + 0.1, P(10, 2) + 0.4)
        if kc > 0: pill(p, 540, 470 + dy, "TELL ME IN THE COMMENTS", kc, bg=WHITE, size=40)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    if fk > 0:
        pill(p, 575, 560, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 560, fk, t, a11 + 0.05)
        p.text((540, 720), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 850), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        sc = 0.3 * eback(fk)
        lvf = (0, 0, 1) if t > a11 + 0.9 else (1, 0, 0)
        if sc > 0.05:
            draw_light(p, 540, 1020 + 4 * math.sin(t * 3), sc, lvf)
        tick(p, 640, 960, 38, prog(t, a11 + 0.9, a11 + 1.2))

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    out = [(0.1, "pop"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(t0, "click") for t0, st in s1_steps()[1:]]
    a1, e1 = L(1)
    out += [(WT(0, 7), "ding"), (a1 + 0.1, "pop"), (P(1, 2) - 0.05, "pop"), (P(1, 3), "ding")]
    a2, _ = L(2); a3, _ = L(3)
    out += [(a2, "pop"), (WT(2, 3), "ding"), (P(2, 1), "pop"), (WT(2, 8), "ding"), (WT(3, 5) - 0.1, "whoosh"),
            (WT(3, 10) - 0.1, "boing"), (P(3, 1) - 0.35, "whoosh"), (P(3, 1) + 1.0, "click"), (WT(3, 17), "pop")]
    a4, e4 = L(4)
    out += [(a4 + 1.3, "click"), (a4 + 2.6, "click"), (WT(4, 11), "pop"), (P(4, 1) + 0.75, "click"), (P(4, 1), "ding")]
    a5, _ = L(5); a6, _ = L(6); a7, _ = L(7)
    tr, ta, tg = WT(5, 15) - 0.35, WT(5, 20) - 0.35, WT(5, 20) + 0.35
    out += [(a5 - 0.2, "whoosh"), (WT(5, 11), "thud"), (tr + 0.35, "click"), (ta + 0.35, "click"), (tg + 0.35, "click")]
    out += [(a6 - 0.2, "whoosh"), (WT(6, 3), "ding")]
    out += [(a7 - 0.2, "whoosh"), (a7 + 0.4, "whoosh"), (WT(7, 11), "pop"), (P(7, 2), "pop")]
    a8, _ = L(8)
    out += [(a8 - 0.3, "rain"), (a8 + 0.4, "wipe"), (a8 + 1.35, "wipe"), (a8 + 2.3, "wipe"), (a8 + 3.25, "wipe"), (P(8, 3), "pop")]
    a9, _ = L(9)
    out += [(t0, "click") for t0, st in brit_steps()[1:]] + [(WT(9, 2), "pop"), (P(9, 3), "ding")]
    a10, _ = L(10); a11, _ = L(11)
    out += [(WT(10, 7), "pop"), (WT(10, 12), "pop"), (P(10, 2), "pop"), (a11 + 0.05, "pop"), (a11 + 0.9, "ding")]
    return out

if __name__ == "__main__":
    V.main()
