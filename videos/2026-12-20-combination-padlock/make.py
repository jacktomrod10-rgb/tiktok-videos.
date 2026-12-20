"""Episode 52 (long): How does a combination padlock know your code? Posts 16:00 on 20 Dec 2026.
    python3 -I videos/2026-12-20-combination-padlock/make.py tts | stills ... | render videos/2026-12-20-combination-padlock.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "combination-padlock", episode=52, title="How does a padlock *know* your code?", music="pluck", holds={9: 0.7},
    lines=[
        "Your combination lock can't read a single number.",
        "Inside, there are three wheels, one for each number, and every wheel has one notch.",
        "Dial the right code, and those three notches line up in a row.",
        "A metal bar, called the fence, drops into the gap, and that frees the shackle.",
        "But there's only one dial. So how does it set three separate wheels?",
        "Behind the dial, a little pin turns. It catches the first wheel, which catches the second, which catches the third.",
        "That's why you spin right three times to start. It grabs every wheel, and stopping on your first number sets the wheel at the back.",
        "Then turn left, one full turn past it, and stop on number two.",
        "Each wheel has to be caught all over again, so the back wheel stays put, and that sets the middle one.",
        "Finally, turn right to number three. That sets the front wheel.",
        "Every notch is now under the fence. Pull the shackle, and it opens.",
        "Have you ever forgotten your padlock code? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Your combination lock can't *read* a single *number*.",
        "Inside, there are *three* wheels, one for each number, and every wheel has one *notch*.",
        "Dial the right code, and those three notches *line* *up* in a row.",
        "A metal bar, called the *fence*, drops into the gap, and that *frees* the shackle.",
        "But there's only *one* dial. So how does it set *three* separate wheels?",
        "Behind the dial, a little *pin* turns. It *catches* the first wheel, which catches the second, which catches the third.",
        "That's why you spin *right* *three* times to start. It *grabs* every wheel, and stopping on your first number sets the wheel at the *back*.",
        "Then turn *left*, one full turn past it, and stop on number *two*.",
        "Each wheel has to be *caught* all over *again*, so the back wheel *stays* *put*, and that sets the *middle* one.",
        "Finally, turn *right* to number *three*. That sets the *front* wheel.",
        "Every notch is now under the *fence*. Pull the shackle, and it *opens*.",
        "Have you ever *forgotten* your padlock code? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)

from PIL import ImageChops

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(52)
    if kind == "click":                     # one dial detent: a small dry tick
        n = int(0.025 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(4) / 4, "same")
        return (0.22 * hi + 0.18 * np.sin(2 * np.pi * 3100 * tt)) * np.exp(-tt / 0.005)
    if kind == "clunk":                     # the fence dropping into the gates
        n = int(0.2 * sr); tt = np.arange(n) / sr
        f = 260 * np.exp(-tt * 20) + 90
        body = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt / 0.04)
        noise = rng.standard_normal(n) * np.exp(-tt / 0.006)
        return 0.7 * body + 0.3 * noise
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- helpers ----------------
_WT = []
def WT(i, w):
    """Start time of word w (0-based) of line i, as the captions time it."""
    if not _WT:
        chunks = K.build_chunks(V.display, V.timing["lines"], V.timing["total"])
        flat = [wt for c in chunks for wt in c[3]]
        k = 0
        for dsp in V.display:
            n = len(dsp.split())
            _WT.append([a for a, b in flat[k:k + n]]); k += n
    return _WT[i][min(w, len(_WT[i]) - 1)]

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def mix(c1, c2, k):
    return tuple(int(lerp(a, b, clamp(k))) for a, b in zip(c1, c2))

def rot(cx, cy, r, ang):
    a = math.radians(ang)
    return (cx + math.sin(a) * r, cy - math.cos(a) * r)

def comment_bubble(p, cx, cy, k, t, sc0=1.0):
    if k <= 0: return
    sc = eback(clamp(k)) * sc0
    w, h = 300 * sc, 170 * sc
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40 * sc, fill=WHITE, shadow=True)
    p.poly([(cx - w * 0.25, cy + h / 2 - 4), (cx - w * 0.38, cy + h / 2 + 50 * sc), (cx - w * 0.05, cy + h / 2 - 4)], WHITE)
    for i in range(3):
        jy = -12 * max(0.0, math.sin(t * 7 - i * 0.9)) * sc
        p.circle(cx + (i - 1) * 64 * sc, cy + jy, 18 * sc, fill=INK)

def plus_button(p, cx, cy, k, t, t0):
    if k <= 0: return
    r = 40 * eback(clamp(k))
    p.circle(cx, cy, r, fill=RED)
    p.line([(cx - r * .45, cy), (cx + r * .45, cy)], fill=WHITE, width=10)
    p.line([(cx, cy - r * .45), (cx, cy + r * .45)], fill=WHITE, width=10)
    if t > t0 + 0.4:
        u = (t - t0 - 0.4) % 1.1 / 1.1
        p.circle(cx, cy, lerp(44, 70, u), outline=YEL, width=7 * (1 - u) + 1)

# ---------------- palette ----------------
BODY = (52, 122, 204)
PANEL = (14, 22, 38)
STEEL, STEEL_D = (204, 210, 220), (120, 130, 148)
WHL, WHL_D, WHL_R = (218, 224, 234), (122, 132, 150), (176, 184, 198)
DIAL_C, DIAL_RIM, KNOB = (26, 29, 36), (156, 164, 178), (60, 64, 74)
FENCE_C = ORANGE

# ---------------- parts ----------------
def wheel(p, cx, cy, r, notch, label=None, ring=0.0, notch_col=PANEL, sc=1.0):
    """Face-on combination wheel. notch: degrees clockwise from 12 o'clock."""
    r = r * sc
    if r < 2: return
    if ring > 0:
        p.circle(cx, cy, r + 12 + 8 * ring, outline=YEL, width=int(9 * ring) + 1)
    p.circle(cx, cy, r, fill=WHL, outline=WHL_D, width=5)
    p.circle(cx, cy, r * 0.64, outline=WHL_R, width=3)
    a = math.radians(notch)
    ux, uy, vx, vy = math.sin(a), -math.cos(a), math.cos(a), math.sin(a)
    hw, o, i_ = r * 0.2, r + 1, r * 0.68
    p.poly([(cx + ux * o + vx * hw, cy + uy * o + vy * hw), (cx + ux * o - vx * hw, cy + uy * o - vy * hw),
            (cx + ux * i_ - vx * hw, cy + uy * i_ - vy * hw), (cx + ux * i_ + vx * hw, cy + uy * i_ + vy * hw)], notch_col)
    px, py = rot(cx, cy, r * 0.8, notch + 150)
    p.circle(px, py, max(5, r * 0.1), fill=YEL, outline=BRASS_D, width=2)
    p.circle(cx, cy, r * 0.22, fill=WHL_D)
    if label: p.text((cx, cy), label, f2("anton", max(10, int(r * 0.3))), WHITE)

def dial(p, cx, cy, r, ang, nums=True, pin=False):
    """Dial face. ang: clockwise rotation in degrees; numbers rise clockwise, so the top reads (-ang/9) mod 40."""
    p.circle(cx, cy, r * 1.07, fill=DIAL_RIM)
    with p.flat():
        p.circle(cx, cy, r, fill=DIAL_C)
    for k in range(40):
        long = k % 5 == 0
        p.line([rot(cx, cy, r * (0.8 if long else 0.88), ang + k * 9), rot(cx, cy, r * 0.96, ang + k * 9)], WHITE,
               max(2, r * 0.025) if long else max(1, r * 0.012))
        if nums and k % 10 == 0:
            p.text(rot(cx, cy, r * 0.62, ang + k * 9), str(k), f2("dm", max(12, int(r * 0.2))), WHITE)
    p.circle(cx, cy, r * 0.3, fill=KNOB, outline=(96, 102, 114), width=3)
    if pin:
        x, y = rot(cx, cy, r * 0.3, ang + 180)
        p.circle(x, y, max(6, r * 0.08), fill=YEL, outline=BRASS_D, width=2)

def pointer(p, cx, top):
    p.poly([(cx - 22, top - 36), (cx + 22, top - 36), (cx, top - 4)], RED)

def reading(theta):
    return int(round(-theta / 9.0)) % 40

def turn_arrow(p, cx, cy, r, sign, k):
    """Curved arrow over the top of a dial. sign +1 = right (clockwise), -1 = left."""
    if k <= 0: return
    span = 70
    a0, a1 = (-span, span) if sign > 0 else (span, -span)
    pts = [rot(cx, cy, r, lerp(a0, a1, u / 20)) for u in range(21)]
    w = int(12 * k) + 1
    p.line(pts, YEL, w)
    tip = pts[-1]; back = pts[-3]
    ang = math.atan2(tip[1] - back[1], tip[0] - back[0])
    h = 36 * k
    p.poly([(tip[0] + math.cos(ang) * h * 0.6, tip[1] + math.sin(ang) * h * 0.6),
            (tip[0] + math.cos(ang + 2.3) * h, tip[1] + math.sin(ang + 2.3) * h),
            (tip[0] + math.cos(ang - 2.3) * h, tip[1] + math.sin(ang - 2.3) * h)], YEL)

def front_lock(p, cx, cy, sc, dial_ang, up=0.0, xray=0.0, wangs=(0, 120, 240)):
    """Front view of a dial padlock. cy = body centre."""
    bw, bh = 300 * sc, 225 * sc
    R, lw = 165 * sc, 62 * sc
    cyA = cy - bh - 60 * sc - up
    p.arc([cx - R - lw / 2, cyA - R - lw / 2, cx + R + lw / 2, cyA + R + lw / 2], 180, 360, STEEL, lw)
    p.rect([cx - R - lw / 2, cyA - 1, cx - R + lw / 2, cy - bh + 40 * sc], fill=STEEL)
    p.rect([cx + R - lw / 2, cyA - 1, cx + R + lw / 2, cy - bh + 40 * sc - up], fill=STEEL)
    p.rr([cx - bw, cy - bh, cx + bw, cy + bh], 80 * sc, fill=BODY)
    p.rr([cx - bw + 26 * sc, cy + bh - 46 * sc, cx + bw - 26 * sc, cy + bh - 30 * sc], 8 * sc, fill=(40, 98, 170))
    if xray > 0:
        with p.flat():
            p.rr([cx - bw + 30 * sc, cy - bh + 34 * sc, cx + bw - 30 * sc, cy + bh - 56 * sc], 50 * sc, fill=mix(BODY, PANEL, xray))
    ds = 1 - eio(clamp(xray * 1.4))
    if ds > 0.02:
        dial(p, cx, cy + 10 * sc, 172 * sc * ds, dial_ang)
        if ds > 0.5: pointer(p, cx, cy + 10 * sc - 172 * sc * 1.07 * ds + 2)
    ws = eback(prog(xray, 0.35, 1.0))
    if ws > 0:
        for i, dx in enumerate((-150, 0, 150)):
            wheel(p, cx + dx * sc, cy + 10 * sc, 66 * sc, wangs[i], sc=ws)

# ---- cut-away padlock (scenes 1 and 4) ----
CW = [(330, 965), (545, 965), (760, 965)]          # front, middle, back
CR = 92
def cutaway(p, angs, drop=0.0, slide=0.0, up=0.0, fence_hi=0.0, rings=(0, 0, 0), wsc=(1, 1, 1), labels=True):
    p.rr([140, 690, 940, 1120], 70, fill=BODY)
    with p.flat():
        p.rr([178, 738, 902, 1084], 44, fill=PANEL)
    # shackle: long left leg (passes behind the wheels), short right leg with a notch
    R, lw, cyA = 210, 60, 700 - up
    p.arc([540 - R - lw / 2, cyA - R - lw / 2, 540 + R + lw / 2, cyA + R + lw / 2], 180, 360, STEEL, lw)
    p.rect([300, cyA - 1, 360, 905 - up], fill=STEEL)
    rb = 805 - up
    p.rect([720, cyA - 1, 780, rb], fill=STEEL)
    with p.flat():
        p.rect([719, rb - 38, 746, rb - 12], fill=PANEL if rb - 38 > 738 else BG2)
    # fence: a bar with one tooth over each wheel, plus the latch arm whose tooth sits in the leg's notch
    dy = 26 * drop
    col = mix(FENCE_C, YEL, fence_hi)
    tx = -40 * slide
    p.line([(706 + tx, 822 + dy), (706 + tx * 0.4, 780 + dy * 0.3)], (196, 98, 36), 16)
    p.rr([700 + tx, 770 + dy * 0.3, 746 + tx, 790 + dy * 0.3], 5, fill=col)
    p.rr([236, 812 + dy, 856, 836 + dy], 8, fill=col)
    for (x, y) in CW:
        p.rect([x - 15, 834 + dy, x + 15, 868 + dy], fill=col)
    for i, (x, y) in enumerate(CW):
        wheel(p, x, y, CR, angs[i], label=("1", "2", "3")[i] if labels else None, ring=rings[i], sc=wsc[i])

# ---------------- asks (comment + follow), top slot ----------------
TOP = 372
ASK = (4.4, 8.4)
FOLLOW = (8.9, 12.8)
QTEXT = "EVER FORGOTTEN YOUR CODE?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.34)
        pill(p, 585, TOP, QTEXT, kq, bg=WHITE, size=32)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- dial paths and the pickup simulation ----------------
COMBO = (12, 34, 38)
SLACK = 110.0          # each driver catches the next wheel after 2 x 110 degrees of free travel
DT = 1 / 240

def s0_dial(t):
    return 140 * math.sin(t * 2.6) + 260 * eio(prog(t, 0.05, 1.3))

def s2_theta(t):
    return float(np.interp(t, [WT(5, 6) - 0.3, WT(5, 10), WT(5, 15), WT(5, 19), L5end() + 0.3],
                           [0, 220, 440, 660, 760]))

def L5end():
    a, b = V.L(5); return b

def s3_segs():
    th1 = 3 * 360 + ((0 - COMBO[0]) % 40) * 9
    th2 = th1 - (360 + ((COMBO[1] - COMBO[0]) % 40) * 9)
    th3 = th2 + ((COMBO[1] - COMBO[2]) % 40) * 9
    return [(WT(6, 3) - 0.1, WT(6, 18) + 0.35, 0.0, th1),
            (WT(7, 1) - 0.05, WT(7, 12) + 0.3, th1, th2),
            (WT(9, 1) - 0.05, WT(9, 5) + 0.3, th2, th3)]

def s3_theta(t):
    segs = s3_segs()
    th = 0.0
    for (a, b, f, g) in segs:
        if t >= a: th = lerp(f, g, eio(prog(t, a, b)))
    return th

_SIM = {}
def run_sim(key, fn, t0, t1, start):
    if key in _SIM: return _SIM[key]
    ts = np.arange(t0, t1 + DT, DT)
    th = np.array([fn(t) for t in ts])
    w = np.zeros((len(ts), 3)); cur = list(start)
    for k, a in enumerate(th):
        cur[0] = min(max(cur[0], a - SLACK), a + SLACK)
        cur[1] = min(max(cur[1], cur[0] - SLACK), cur[0] + SLACK)
        cur[2] = min(max(cur[2], cur[1] - SLACK), cur[1] + SLACK)
        w[k] = cur
    moving = np.vstack([np.zeros((1, 3), bool), np.abs(np.diff(w, axis=0)) > 1e-6])
    catches = []
    for i in range(3):
        still = 0
        for k in range(len(ts)):
            if moving[k, i]:
                if still * DT > 0.12: catches.append((float(ts[k]), i))
                still = 0
            else:
                still += 1
    _SIM[key] = dict(ts=ts, th=th, w=w, catches=sorted(catches), t0=t0)
    return _SIM[key]

def sim_at(S, t):
    k = int(round((t - S["t0"]) / DT)); k = max(0, min(len(S["ts"]) - 1, k))
    return S["th"][k], S["w"][k]

def sim2():
    return run_sim("s2", s2_theta, V.L(4)[0] - 0.5, V.L(5)[1] + 0.5, (110.0, 220.0, 330.0))

def sim3():
    S = run_sim("s3", s3_theta, V.L(6)[0] - 0.5, V.timing["total"], (100.0, 200.0, 290.0))
    if "gates" not in S:
        segs = s3_segs()
        S["gates"] = [(-S["w"][-1][i]) % 360 for i in range(3)]
        S["set"] = [segs[2][1], segs[1][1], segs[0][1]]            # front, middle, back
        _, wb = sim_at(S, segs[0][1]); _, wm = sim_at(S, segs[1][1])
        assert abs(wb[2] - S["w"][-1][2]) < 1e-6, "back wheel moved after it was set"
        assert abs(wm[1] - S["w"][-1][1]) < 1e-6, "middle wheel moved after it was set"
    return S

def catch_ring(S, t, i, dur=0.55):
    k = 0.0
    for (tc, j) in S["catches"]:
        if j == i and tc <= t < tc + dur:
            k = max(k, 1 - (t - tc) / dur)
    return k

# ---------------- scene 0: hook (front view, numbers bounce off, x-ray) ----------------
PILLS0 = [("12", 160, 560), ("34", 920, 560), ("38", 905, 1050)]
@V.scene(0)
def hook(p, t, L):
    t_hit = WT(0, 3); t_x = WT(0, 6) - 0.15
    xr = eio(prog(t, t_x, t_x + 0.7))
    front_lock(p, 540, 885, 1.0, s0_dial(t), xray=xr, wangs=(40 + 160 * t, 200 - 120 * t, 300 + 90 * t))
    for j, (s, x0, y0) in enumerate(PILLS0):
        ti = 0.15 + 0.12 * j
        k_in = eio(prog(t, ti, t_hit))
        k_out = eo(prog(t, t_hit, t_hit + 0.5))
        x = lerp(x0, 540, 0.62 * k_in - 0.62 * k_out * 1.15)
        y = lerp(y0, 890, 0.62 * k_in - 0.62 * k_out * 1.15)
        pop = prog(t, ti - 0.1, ti + 0.2) * (1 - prog(t, t_x - 0.1, t_x + 0.2))
        pill(p, x, y, s, pop, bg=WHITE, size=54)
    cross(p, 540, 895, 74, prog(t, t_hit + 0.05, t_hit + 0.25) * (1 - prog(t, t_x - 0.1, t_x + 0.1)), shake_t=t - t_hit)
    pill(p, 540, 1150 - 40, "3 HIDDEN WHEELS", prog(t, t_x + 0.45, t_x + 0.75), bg=YEL, size=40)

# ---------------- scene 1: cut-away, notches line up, fence drops, shackle frees ----------------
SPIN1 = [(30.0, 95.0), (160.0, -70.0), (250.0, 120.0)]     # (phase, degrees per second)
def s1_angles(t):
    a2, _ = V.L(2)
    starts = [(WT(2, 5) - 0.1, WT(2, 8) + 0.1), (WT(2, 3) - 0.1, WT(2, 6)), (WT(2, 0) - 0.1, WT(2, 3))]
    out = []
    for i in range(3):
        ph, rate = SPIN1[i]
        s0, s1 = starts[i]
        ws = ph + rate * (min(t, s0) - V.L(1)[0])
        if rate > 0:
            tgt = 360 * math.ceil(ws / 360);  tgt += 360 if tgt - ws < 120 else 0
        else:
            tgt = 360 * math.floor(ws / 360); tgt -= 360 if ws - tgt < 120 else 0
        out.append(lerp(ws, tgt, eio(prog(t, s0, s1))))
    return out

@V.scene(1, 3)
def inside(p, t, L):
    a1, _ = L(1); a3, _ = L(3)
    angs = s1_angles(t)
    t_drop = WT(3, 6) - 0.05; t_free = WT(3, 12) - 0.1
    drop = eback(prog(t, t_drop, t_drop + 0.3))
    slide = eio(prog(t, t_free - 0.05, t_free + 0.25))
    up = 120 * eback(prog(t, t_free + 0.15, t_free + 0.6))
    wsc = [eback(prog(t, WT(1, 3) - 0.3 + 0.15 * i, WT(1, 3) + 0.1 + 0.15 * i)) for i in range(3)]
    wsc = [max(w, 1.0 if t > a1 + 2.5 else 0.0) for w in wsc] if t > a1 else [1, 1, 1]
    lined = prog(t, WT(2, 8), WT(2, 8) + 0.3)
    rings = [max(lined * (1 - prog(t, t_drop + 0.2, t_drop + 0.6)), bump(t, WT(1, 13), WT(1, 13) + 0.15, WT(1, 14) + 0.2, WT(1, 14) + 0.5))] * 3
    hi = bump(t, WT(3, 1), WT(3, 1) + 0.25, t_free, t_free + 0.4)
    cutaway(p, angs, drop=drop, slide=slide, up=up, fence_hi=hi, rings=rings, wsc=wsc)
    # "notch" arrows during line 1, "line up" bar during line 2
    kn = bump(t, WT(1, 13) - 0.1, WT(1, 13) + 0.2, WT(2, 0) - 0.3, WT(2, 0))
    if kn > 0:
        for i, (x, y) in enumerate(CW):
            nx, ny = rot(x, y, CR + 46, angs[i])
            p.circle(nx, ny, 16 * eback(kn), fill=YEL)
    pill(p, 545, 1110 - 6, "ALL 3 IN A ROW", bump(t, WT(2, 9), WT(2, 9) + 0.3, t_drop + 0.6, t_drop + 0.9), bg=GREEN, size=34)
    pill(p, 545, 775, "FENCE", bump(t, WT(3, 4), WT(3, 4) + 0.3, t_free - 0.2, t_free), bg=WHITE, size=32)
    pill(p, 880, 520, "FREE!", prog(t, t_free + 0.4, t_free + 0.7), bg=GREEN, size=48)
    if t > t_free + 0.3:
        u = (t - t_free - 0.3) % 0.9 / 0.9
        p.arrow((880, 640 - 30 * u), (880, 590 - 30 * u), YEL, width=10, head=26)
    early_asks(p, t)

# ---------------- scene 2: one dial, three wheels, a chain of pins ----------------
S2W = [(440, 700), (650, 700), (860, 700)]
S2R = 90
CHIPS = [("DIAL", 150), ("FRONT", 382), ("MIDDLE", 628), ("BACK", 885)]
@V.scene(4, 5)
def chain(p, t, L):
    a4, _ = L(4); a5, e5 = L(5)
    S = sim2()
    th, w = sim_at(S, t)
    p.line([(200, 700), (870, 700)], STEEL_D, 18)
    kd = eback(prog(t, a4 + 0.05, a4 + 0.5))
    dial(p, 200, 700, 118 * kd, th, pin=True) if kd > 0.02 else None
    if kd > 0.9: pointer(p, 200, 700 - 118 * 1.07 + 2)
    gates = (40.0, 200.0, 300.0)
    for i, (x, y) in enumerate(S2W):
        ks = eback(prog(t, WT(4, 10) - 0.1 + 0.12 * i, WT(4, 10) + 0.3 + 0.12 * i))
        if t > WT(4, 12): ks = 1.0
        wheel(p, x, y, S2R, w[i] + gates[i], label=("1", "2", "3")[i], ring=catch_ring(S, t, i), notch_col=INK, sc=ks)
        if ks > 0.5:
            p.text((x, 830), ("FRONT", "MIDDLE", "BACK")[i], f2("dm", 30), MUTED)
    p.text((200, 860), "DIAL", f2("dm", 30), MUTED)
    pill(p, 200, 480, "ONE DIAL", bump(t, WT(4, 3), WT(4, 3) + 0.3, a5 - 0.3, a5), bg=YEL, size=40)
    pill(p, 650, 480, "THREE WHEELS?", bump(t, WT(4, 10), WT(4, 10) + 0.3, a5 - 0.3, a5), bg=WHITE, size=40)
    kp = bump(t, WT(5, 5) - 0.1, WT(5, 5) + 0.2, WT(5, 8), WT(5, 8) + 0.3)
    if kp > 0:
        x, y = rot(200, 700, 118 * 0.3, th + 180)
        p.circle(x, y, 26 + 10 * pulse(t, 0.5), outline=YEL, width=6)
        pill(p, 200, 520, "PIN", kp, bg=YEL, size=38)
    # chain of chips: lights up as each wheel is caught
    lit = [WT(5, 6) - 0.3] + [tc for (tc, i) in S["catches"]][:3]
    kc = prog(t, a5 - 0.2, a5 + 0.2)
    if kc > 0:
        for j, (s, x) in enumerate(CHIPS):
            on = j < len(lit) and t >= lit[j]
            pill(p, x, 1030, s, kc, bg=YEL if on else SLATE_L, fg=INK if on else MUTED, size=34)
            if j > 0:
                xa = CHIPS[j - 1][1] + (58 if j == 1 else 80)
                xb = x - (78 if j < 3 else 64)
                p.arrow((xa, 1030), (xb, 1030), YEL if on else SLATE_L, width=8, head=20)
    for (tc, i) in S["catches"][:3]:
        k = bump(t, tc, tc + 0.15, tc + 0.9, tc + 1.1)
        if k > 0:
            x, y = S2W[i]
            pill(p, x, 575, "CAUGHT!", k, bg=GREEN, size=32)

# ---------------- scene 3: the opening sequence ----------------
D3 = (540, 548, 148)
W3 = [(290, 950), (540, 950), (790, 950)]
R3 = 104
NAMES = ("FRONT", "MIDDLE", "BACK")
@V.scene(6, 9)
def sequence(p, t, L):
    a6, _ = L(6); a8, e8 = L(8); a9, e9 = L(9)
    S = sim3(); segs = s3_segs()
    th, w = sim_at(S, t)
    cx, cy, r = D3
    dial(p, cx, cy, r, th)
    pointer(p, cx, cy - r * 1.07 + 2)
    # direction + turn count
    sign, kd, lab = 0, 0.0, ""
    for n, (a, b, f, g) in enumerate(segs):
        if a - 0.2 <= t < b + 0.6:
            sign = 1 if g > f else -1
            kd = bump(t, a - 0.2, a + 0.1, b + 0.3, b + 0.6)
            lab = ("RIGHT x3", "LEFT", "RIGHT")[n]
            if n == 0 and t < b:
                lab = "RIGHT  %d" % min(3, int(max(0.0, th) // 360) + 1) if th < 1080 else "TO %d" % COMBO[0]
    if kd > 0:
        turn_arrow(p, cx, cy, r + 46, sign, kd)
        pill(p, 175, 450, lab, kd, bg=YEL, size=40)
    pill(p, 905, 450, "%02d" % reading(th), prog(t, a6 - 0.1, a6 + 0.25), bg=WHITE, size=52)
    # fence (dim, just for context)
    p.rr([150, 812, 930, 832], 8, fill=(150, 84, 40))
    p.text((150, 790), "FENCE", f2("dm", 26), MUTED, anchor="lm")
    # chain pulse during line 8: dial -> front -> middle, then a cross before the back wheel
    t_c = WT(8, 3)
    for i in range(3):
        sets = S["set"][i]
        ring = catch_ring(S, t, i)
        if i < 2: ring = max(ring, bump(t, t_c + 0.3 * (i + 1), t_c + 0.3 * (i + 1) + 0.1, t_c + 0.3 * (i + 1) + 0.4, t_c + 0.3 * (i + 1) + 0.7))
        if t >= sets: ring = max(ring, 0.35 + 0.25 * pulse(t, 0.9))
        x, y = W3[i]
        wheel(p, x, y, R3, w[i] + S["gates"][i], label=("1", "2", "3")[i], ring=ring, notch_col=INK)
        stays = i == 2 and a8 <= t < a9 + 0.2
        if not stays or t < WT(8, 10) - 0.2:
            p.text((x, 1100), NAMES[i], f2("dm", 32), YEL if t >= sets else MUTED)
        ks = prog(t, sets, sets + 0.3)
        if ks > 0:
            pill(p, x, 750, "%d" % COMBO[2 - i], ks, bg=GREEN, size=40)
            tick(p, x + 62, 735, 22, prog(t, sets + 0.15, sets + 0.4))
    kx = bump(t, WT(8, 9) - 0.1, WT(8, 9) + 0.15, a9 - 0.1, a9 + 0.2)
    if kx > 0:
        cross(p, 665, 950, 34, kx, shake_t=t - WT(8, 9))
        pill(p, 790, 1100, "STAYS PUT", kx, bg=RED, fg=WHITE, size=34)
    kr = bump(t, t_c - 0.1, t_c + 0.2, t_c + 1.6, t_c + 1.9)
    if kr > 0:
        pill(p, 222, 640, "CAUGHT AGAIN", kr, bg=YEL, size=30)

# ---------------- scene 4: every notch under the fence, pull, open ----------------
@V.scene(10)
def opens(p, t, L):
    a, e = L(10)
    t_pull = WT(10, 7) - 0.05
    drop = eback(prog(t, t_pull + 0.05, t_pull + 0.35))
    slide = eio(prog(t, t_pull + 0.2, t_pull + 0.5))
    up = 120 * eback(prog(t, t_pull + 0.4, t_pull + 0.9))
    rings = [bump(t, WT(10, 1) - 0.1 + 0.12 * i, WT(10, 1) + 0.15 + 0.12 * i, t_pull + 0.3, t_pull + 0.6) for i in range(3)]
    hi = bump(t, WT(10, 5), WT(10, 5) + 0.25, t_pull + 0.5, t_pull + 0.8)
    wob = [2.5 * math.sin(t * 5 + i) * (1 - prog(t, t_pull, t_pull + 0.1)) for i in range(3)]
    cutaway(p, wob, drop=drop, slide=slide, up=up, fence_hi=hi, rings=rings)
    kp = bump(t, t_pull - 0.3, t_pull, e + 0.2, e + 0.4)
    if kp > 0:
        u = (t * 1.4) % 1.0
        p.arrow((190, 660 + 20 * (1 - u)), (190, 600 + 20 * (1 - u)), YEL, width=12, head=30)
        pill(p, 190, 530, "PULL", kp, bg=YEL, size=44)
    ko = prog(t, WT(10, 11) - 0.1, WT(10, 11) + 0.2)
    if ko > 0:
        pill(p, 830, 560, "OPEN!", ko, bg=GREEN, size=52)
        tick(p, 830, 450, 34, prog(t, WT(10, 11), WT(10, 11) + 0.3))
    for i, (x, y) in enumerate(CW):
        ks = prog(t, WT(10, 1) + 0.12 * i, WT(10, 1) + 0.12 * i + 0.3) * (1 - prog(t, t_pull + 0.4, t_pull + 0.7))
        if ks > 0: tick(p, x, 1110 - 10, 22, ks)

# ---------------- scene 5: comment ask + follow ----------------
@V.scene(11, 12)
def outro(p, t, L):
    a11, e11 = L(11); a12, e12 = L(12)
    gone = eio(prog(t, a12 - 0.25, a12 + 0.15))
    if gone < 1:
        dy = -1300 * gone
        spin = 420 * math.sin((t - a11) * 1.7) + 90 * math.sin((t - a11) * 5.3)
        front_lock(p, 540, 760 + dy, 0.8, spin)
        for j, (x, y) in enumerate([(185, 520), (895, 520), (895, 870)]):
            k = prog(t, WT(11, 3) + 0.15 * j, WT(11, 3) + 0.15 * j + 0.3)
            pill(p, x, y + dy + 8 * math.sin(t * 4 + j), "?", k, bg=YEL, size=64)
        kc = prog(t, WT(11, 7), WT(11, 7) + 0.3)
        comment_bubble(p, 860, 1035 + dy, kc, t, sc0=0.5)
        pill(p, 470, 1095 + dy, "TELL ME IN THE COMMENTS", kc, bg=WHITE, size=38)
    fk = prog(t, a12 + 0.05, a12 + 0.4)
    if fk > 0:
        pill(p, 575, 560, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 560, fk, t, a12 + 0.05)
        p.text((540, 720), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 850), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        zs = 0.3 * eback(fk)
        if zs > 0.02:
            front_lock(p, 540, 1060, zs, 200 * eio(prog(t, a12 + 0.3, a12 + 1.2)),
                       up=40 * eback(prog(t, a12 + 1.25, a12 + 1.6)))
        tick(p, 690, 1010, 30, prog(t, a12 + 1.5, a12 + 1.8))

# ---------------- sounds ----------------
def dial_clicks(fn, t0, t1, step=18.0):
    out, prev, t = [], None, t0
    while t <= t1:
        k = int(math.floor(fn(t) / step))
        if prev is not None and k != prev: out.append((t, "click"))
        prev = k; t += 1 / 120
    return out

@V.sounds
def cues(L):
    out = [(0.1, "pop"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += dial_clicks(s0_dial, 0.05, WT(0, 6))
    out += [(WT(0, 3), "thud"), (WT(0, 6) + 0.3, "whoosh"), (WT(0, 6) + 0.6, "ding")]
    out += [(WT(1, 3) - 0.3 + 0.15 * i, "pop") for i in range(3)] + [(WT(1, 13), "pop")]
    out += [(WT(2, 0), "click"), (WT(2, 3), "click"), (WT(2, 6), "click"), (WT(2, 9), "ding")]
    out += [(WT(3, 4), "pop"), (WT(3, 6), "clunk"), (WT(3, 12) + 0.15, "boing"), (WT(3, 12) + 0.45, "ding")]
    out += [(WT(4, 3), "pop"), (WT(4, 10), "pop")]
    S2 = sim2(); out += dial_clicks(s2_theta, WT(5, 6) - 0.3, L(5)[1] + 0.3)
    out += [(tc, "pop") for (tc, i) in S2["catches"][:3]]
    S3 = sim3(); segs = s3_segs()
    for (a, b, f, g) in segs: out += dial_clicks(s3_theta, a, b)
    out += [(tc, "pop") for (tc, i) in S3["catches"]]
    out += [(st, "ding") for st in S3["set"]]
    out += [(WT(8, 9), "thud")]
    t_pull = WT(10, 7) - 0.05
    out += [(t_pull + 0.1, "clunk"), (t_pull + 0.45, "boing"), (WT(10, 11), "ding")]
    out += [(WT(11, 3), "pop"), (WT(11, 7), "pop"), (L(12)[0] + 0.05, "pop"), (L(12)[0] + 1.3, "boing"), (L(12)[0] + 1.5, "ding")]
    return out

if __name__ == "__main__":
    V.main()
