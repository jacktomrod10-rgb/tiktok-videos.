"""Episode 31 (long): Why do bikes tick when you stop pedalling? Posts 19:00 on 10 Dec 2026.
    python3 -I videos/2026-12-10-bike-freewheel/make.py tts | stills ... | render videos/2026-12-10-bike-freewheel.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "bike-freewheel", episode=31, title="Why do bikes *tick* when you freewheel?",
    lines=[
        "That ticking when you stop pedalling is a hidden ratchet.",
        "Inside the back hub, little spring-loaded catches called pawls lock into a ring of teeth when you pedal, and click over them when you stop.",
        "Pedal, and the pawls jam against the steep side of each tooth, so the chain drives the wheel. No ticking at all.",
        "Stop, and the wheel keeps spinning. Each sloped tooth pushes the pawls down, and their springs snap them back up. Tick, tick, tick.",
        "It's the same one-way trick as a ratchet spanner.",
        "Hubs like this usually have two to six pawls, and more teeth means the drive catches sooner when you pedal again.",
        "Penny-farthings had no ratchet. The pedals were fixed to the front wheel, so they spun whenever it did.",
        "Coasting downhill, riders simply took their feet off.",
        "Yet a ratchet hub had already been patented, in eighteen sixty-nine, so your feet could rest while the bike rolled on.",
        "Track racing bikes still have no freewheel, and no brakes. Riders slow down by pushing back on the pedals.",
        "Does your bike tick loudly, or is it nearly silent? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "That *ticking* when you stop pedalling is a hidden *ratchet*.",
        "Inside the back *hub*, little *spring-loaded* catches called *pawls* lock into a ring of *teeth* when you pedal, and *click* over them when you stop.",
        "*Pedal*, and the pawls *jam* against the steep side of each tooth, so the chain *drives* the wheel. No ticking at *all*.",
        "*Stop*, and the wheel keeps *spinning*. Each *sloped* tooth pushes the pawls down, and their *springs* snap them back up. *Tick*, *tick*, *tick*.",
        "It's the same *one-way* trick as a ratchet *spanner*.",
        "Hubs like this usually have *2 to 6* pawls, and more *teeth* means the drive catches *sooner* when you pedal again.",
        "*Penny-farthings* had no ratchet. The pedals were *fixed* to the front wheel, so they *spun* whenever it did.",
        "Coasting *downhill*, riders simply took their *feet* off.",
        "Yet a ratchet hub had already been *patented*, in *1869*, so your feet could *rest* while the bike rolled on.",
        "*Track* racing bikes still have no freewheel, and no *brakes*. Riders slow down by pushing *back* on the pedals.",
        "Does your bike tick *loudly*, or is it nearly *silent*? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)


from PIL import ImageDraw as _ID
from studio.kit import _phrase_spans, _phrases

# ---------------- a ticking sound (added to the kit's effects) ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    if kind == "tick":
        rng = np.random.default_rng(5)
        n = int(0.028 * sr); tt = np.arange(n) / sr
        click = (0.6 * np.sin(2 * np.pi * 3100 * tt) + 0.35 * np.sin(2 * np.pi * 5200 * tt) + 0.25 * rng.standard_normal(n))
        return 0.5 * click * np.exp(-tt / 0.0045)
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
TYRE, TYRE_L = (34, 38, 46), (70, 76, 88)
SPOKE = (168, 178, 192)
FRAME, FRAME_D = (52, 196, 186), (30, 140, 134)
STEEL, STEEL_D, STEEL_L = (176, 184, 198), (110, 120, 138), (226, 232, 240)
CAVITY = (16, 26, 44)
BODY, BODY_D = (88, 106, 136), (58, 72, 96)
CHAIN = (132, 140, 156)
PAPER, PAPER_D = (244, 236, 214), (200, 188, 160)
WOOD, WOOD_D = (196, 140, 86), (150, 100, 58)
GRASS = (44, 120, 84)
LEATHER = (120, 72, 44)
SHOE, SHOE_D = (230, 232, 236), (150, 156, 168)
TOP = 372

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

def polar(cx, cy, r, a):
    return (cx + r * math.cos(a), cy + r * math.sin(a))

def zigzag(p, a, b, col, w, n=6, amp=9):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l = math.hypot(dx, dy) or 1
    nx, ny = -dy / l, dx / l
    pts = [a]
    for i in range(1, n):
        u = i / n
        s = amp * (1 if i % 2 else -1)
        pts.append((a[0] + dx * u + nx * s, a[1] + dy * u + ny * s))
    pts.append(b)
    p.line(pts, col, w)

def curved_arrow(p, cx, cy, r, a0, a1, col, w=9, head=28):
    n = 24
    pts = [polar(cx, cy, r, lerp(a0, a1, i / n)) for i in range(n + 1)]
    p.line(pts[:-1], col, w)
    p.arrow(pts[-3], pts[-1], col, w, head)

def speaker(p, cx, cy, k, loud=1.0, muted=False, t=0.0):
    if k <= 0: return
    s = eback(clamp(k))
    with p.flat():
        p.rect([cx - 46 * s, cy - 22 * s, cx - 18 * s, cy + 22 * s], fill=WHITE)
        p.poly([(cx - 20 * s, cy - 22 * s), (cx + 14 * s, cy - 50 * s), (cx + 14 * s, cy + 50 * s), (cx - 20 * s, cy + 22 * s)], WHITE)
        if not muted:
            for i in range(3):
                if i < round(loud * 3):
                    r = (38 + 26 * i) * s
                    p.arc([cx + 4 * s - r, cy - r, cx + 4 * s + r, cy + r], -45, 45, YEL, 7 * s)
    if muted:
        cross(p, cx + 56 * s, cy, 26 * s, k)

# ---------------- the hub (circular cut-away) ----------------
def hub(p, cx, cy, sc, beta, psi, N=18, npawl=3, delta=0.42, glow_pawl=0.0, glow_spring=0.0,
        glow_teeth=0.0, steep=0.0, axle=True):
    """beta: angle of the inner body (turns with the pedals); psi: ring of teeth relative to the body."""
    r_shell, r_root, r_tip, r_up, r_b = 270 * sc, 225 * sc, 192 * sc, 219 * sc, 182 * sc
    Pt = 2 * math.pi / N
    ring = beta + psi
    p.circle(cx, cy, r_shell, fill=STEEL)
    out = []
    with p.flat():
        p.circle(cx, cy, r_shell, outline=STEEL_D, width=max(2, 5 * sc))
        pts = []
        for k in range(N):
            a = ring + k * Pt
            pts.append(polar(cx, cy, r_root, a))
            pts.append(polar(cx, cy, r_tip, a))
            for s in (0.25, 0.5, 0.75):
                pts.append(polar(cx, cy, r_tip + (r_root - r_tip) * s, a + s * Pt))
        p.poly(pts, CAVITY)
        if glow_teeth > 0:
            p.line(pts + [pts[0]], mix(STEEL_D, YEL, glow_teeth), max(2, 5 * sc))
        if steep > 0:
            for k in range(N):
                a = ring + k * Pt
                p.line([polar(cx, cy, r_root + 2, a), polar(cx, cy, r_tip - 1, a)], mix(STEEL_D, YEL, steep), max(2, 7 * sc))
    p.circle(cx, cy, r_b, fill=BODY)
    with p.flat():
        for j in range(npawl):
            th = beta + j * 2 * math.pi / npawl
            th_tip = th + delta
            g = ((th_tip - ring) % Pt) / Pt
            R = r_tip + (r_root - r_tip) * g
            rt = max(r_b - 2 * sc, min(r_up, R - 3 * sc))
            # recess cut into the body
            rec = [polar(cx, cy, r_b + 1, th - 0.13 + (delta + 0.22) * i / 8) for i in range(9)]
            rec += [polar(cx, cy, r_b - 36 * sc, th + delta + 0.09), polar(cx, cy, r_b - 36 * sc, th - 0.13)]
            p.poly(rec, BODY_D)
            pv = polar(cx, cy, r_b - 16 * sc, th)
            tp = polar(cx, cy, rt, th_tip)
            # spring under the pawl
            us = 0.62
            base = polar(cx, cy, r_b - 36 * sc, th + delta * us)
            top = polar(cx, cy, lerp(r_b - 16 * sc, rt, us) - 9 * sc, th + delta * us)
            zigzag(p, base, top, mix(ORANGE, WHITE, glow_spring * 0.6), max(2, 5 * sc), n=6, amp=8 * sc)
            col = mix(YEL, WHITE, glow_pawl * 0.55)
            p.line([pv, tp], col, max(3, 24 * sc))
            p.circle(tp[0], tp[1], max(2, 9 * sc), fill=col)
            p.circle(pv[0], pv[1], max(3, 17 * sc), fill=col)
            p.circle(pv[0], pv[1], max(1.5, 6 * sc), fill=INK)
            out.append({"pivot": pv, "tip": tp, "spring": top, "mid": polar(cx, cy, r_b, th + delta / 2)})
        if axle:
            p.circle(cx, cy, 46 * sc, fill=STEEL_D)
            p.circle(cx, cy, 26 * sc, fill=INK)
    return out

def engaged_g(psi, N, delta):
    Pt = 2 * math.pi / N
    return ((delta - psi) % Pt) / Pt

def sim_hub(t, t0, segs, N=18, delta=0.42, psi0=0.0, beta0=0.0, wc=1.0, wd=1.2, wcatch=1.6, dt=1 / 120):
    """segs: [(t_start, 'coast'|'drive'|'still')]. Returns (beta, psi, tick_times)."""
    Pt = 2 * math.pi / N
    beta, psi, ticks = beta0, psi0, []
    tt = t0
    while tt < t:
        h = min(dt, t - tt)
        mode = "still"
        for ts, m in segs:
            if tt >= ts: mode = m
        if mode == "coast":
            before = math.floor((delta - psi) / Pt)
            psi += wc * h
            if math.floor((delta - psi) / Pt) != before:
                ticks.append(tt + h)
        elif mode == "drive":
            beta += wd * h
            if engaged_g(psi, N, delta) < 0.95:
                psi -= wcatch * h
        tt += h
    return beta, psi, ticks

# ---------------- asks (comment + follow), top slot ----------------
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

ASK = (4.0, 8.0)
FOLLOW = (8.4, 12.4)
QTEXT = "YOUR BIKE: LOUD TICK OR QUIET?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 140, TOP, kq, t, sc0=0.36)
        pill(p, 590, TOP, QTEXT, kq, bg=WHITE, size=34)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- a spoked wheel ----------------
def wheel(p, cx, cy, R, rot, spokes=20, tyre=30, blur=0.0, hub_r=None):
    with p.flat():
        p.circle(cx, cy, R, outline=TYRE, width=tyre)
        p.circle(cx, cy, R - tyre * 0.5 - 4, outline=EDGE, width=max(2, tyre * 0.26))
        for i in range(12):
            a = rot + i * 2 * math.pi / 12
            p.line([polar(cx, cy, R - tyre * 0.32, a), polar(cx, cy, R + tyre * 0.32, a + 0.04)], TYRE_L, max(1.5, tyre * 0.16))
        hr = hub_r if hub_r is not None else max(8, R * 0.09)
        for i in range(spokes):
            a = rot + i * 2 * math.pi / spokes
            p.line([polar(cx, cy, hr * 0.8, a + (0.25 if i % 2 else -0.25)), polar(cx, cy, R - tyre * 0.5 - 6, a)], SPOKE, max(1.2, R * 0.008))
        if blur > 0:
            for i in range(3):
                r = R * (0.45 + 0.17 * i)
                a0 = math.degrees(rot) + i * 70
                p.arc([cx - r, cy - r, cx + r, cy + r], a0, a0 + 70, mix(BG2, WHITE, 0.35 * blur), max(2, R * 0.012))
        p.circle(cx, cy, hr, fill=STEEL)

def gear(p, cx, cy, r, rot, teeth, col=STEEL, col_d=STEEL_D):
    with p.flat():
        pts = []
        for i in range(teeth * 2):
            a = rot + i * math.pi / teeth
            rr = r + (r * 0.12 if i % 2 == 0 else -r * 0.02)
            pts.append(polar(cx, cy, rr, a - 0.08 * (1 if i % 2 else -1) * (8 / teeth)))
        p.poly(pts, col)
        p.circle(cx, cy, r * 0.78, outline=col_d, width=max(2, r * 0.06))

# ---------------- the back half of a bike (drive side, facing right) ----------------
def bike_rear(p, ox, oy, sc, wrot, crank, t, blur=0.0, chain_off=0.0, reach=1000):
    X = lambda x: ox + x * sc
    Y = lambda y: oy + y * sc
    W = (X(400), Y(760)); R = 285 * sc
    BB = (X(800), Y(815)); S = (X(718), Y(478))
    with p.flat():
        # far crank and pedal (behind)
        fa = crank + math.pi
        fp = polar(BB[0], BB[1], 135 * sc, fa)
        p.line([BB, fp], mix(STEEL_D, BG1, 0.4), 18 * sc)
        p.rr([fp[0] - 34 * sc, fp[1] - 9 * sc, fp[0] + 34 * sc, fp[1] + 9 * sc], 5 * sc, fill=mix(DARK, BG1, 0.3))
    wheel(p, W[0], W[1], R, wrot, tyre=32 * sc, blur=blur, hub_r=30 * sc)
    with p.flat():
        # frame
        p.line([W, BB], FRAME_D, 30 * sc)
        p.line([W, S], FRAME_D, 24 * sc)
        p.line([BB, (X(700), Y(420))], FRAME, 34 * sc)
        p.line([S, (X(reach), Y(478 - 23 * (reach - 718) / 282))], FRAME, 32 * sc)
        p.line([BB, (X(reach), Y(815 - 215 * (reach - 800) / 200))], FRAME, 40 * sc)
        p.line([W, BB], FRAME, 22 * sc)
        p.line([W, S], FRAME, 16 * sc)
        # seat post and saddle
        p.line([(X(700), Y(420)), (X(690), Y(385))], STEEL, 18 * sc)
        p.poly([(X(600), Y(372)), (X(770), Y(368)), (X(760), Y(392)), (X(640), Y(398))], DARK)
        # chain
        top_a, top_b = (BB[0], BB[1] - 80 * sc), (W[0], W[1] - 50 * sc)
        bot_a, bot_b = (BB[0], BB[1] + 80 * sc), (W[0], W[1] + 50 * sc)
        for a, b in ((top_a, top_b), (bot_a, bot_b)):
            p.line([a, b], CHAIN, 12 * sc)
            l = math.dist(a, b)
            for i in range(int(l / (22 * sc))):
                u = ((i * 22 * sc + chain_off * sc) % l) / l
                x, y = lerp(a[0], b[0], u), lerp(a[1], b[1], u)
                p.circle(x, y, 4.5 * sc, fill=STEEL_D)
    gear(p, W[0], W[1], 50 * sc, wrot * 0 + crank * 0.4, 14)
    gear(p, BB[0], BB[1], 78 * sc, crank, 26)
    with p.flat():
        pp = polar(BB[0], BB[1], 135 * sc, crank)
        p.line([BB, pp], STEEL_L, 22 * sc)
        p.circle(BB[0], BB[1], 20 * sc, fill=STEEL_L)
        p.rr([pp[0] - 40 * sc, pp[1] - 12 * sc, pp[0] + 40 * sc, pp[1] + 12 * sc], 6 * sc, fill=DARK)
        p.rr([pp[0] - 34 * sc, pp[1] - 6 * sc, pp[0] + 34 * sc, pp[1] + 6 * sc], 4 * sc, fill=TYRE_L)
    return {"hub": W, "R": R, "bb": BB, "pedal": polar(BB[0], BB[1], 135 * sc, crank)}

def ground(p, y, off, x0=60, x1=1020, col=None):
    col = col or mix(BG2, WHITE, 0.25)
    with p.flat():
        p.line([(x0, y), (x1, y)], col, 6)
        for i in range(12):
            x = x1 - ((i * 110 + off) % (x1 - x0 + 110))
            if x0 < x < x1 - 40:
                p.line([(x, y + 18), (x + 40, y + 18)], mix(BG2, WHITE, 0.15), 5)

# ---------------- scene 1: the tick (hook) ----------------
TICKS_HOOK = [0.12 + 0.19 * i for i in range(17)]
TICK_SPOTS = [(560, 610), (250, 640), (560, 900), (250, 880)]

@V.scene(0)
def hook(p, t, L):
    a0, e0 = L(0)
    wrot = 4.2 * t
    ground(p, 1062, 420 * t)
    # speed streaks behind the wheel
    with p.flat():
        for i in range(4):
            y = 560 + i * 120
            x = 60 + ((t * 600 + i * 170) % 140)
            p.line([(x, y), (x + 50, y)], mix(BG2, WHITE, 0.3), 6)
    k = bike_rear(p, 0, 0, 1.0, wrot, math.radians(60), t, blur=1.0)
    hx, hy = k["hub"]
    # TICK pills popping round the hub
    for j, ts in enumerate(TICKS_HOOK[::2]):
        kk = bump(t, ts, ts + 0.12, ts + 0.42, ts + 0.55)
        if kk > 0:
            x, y = TICK_SPOTS[j % 4]
            pill(p, x, y, "TICK", kk, bg=YEL, size=40)
    kw = prog(t, 0.55, 0.85)
    pill(p, 300, 1112, "WHEEL: SPINNING", kw, bg=GREEN, fg=INK, size=36)
    if kw > 0:
        curved_arrow(p, hx, hy, 325, -2.2, -2.2 + 1.3 * eo(kw), GREEN, 9, 30)
    kp = prog(t, 1.05, 1.35)
    pill(p, 800, 1112, "PEDALS: STILL", kp, bg=WHITE, size=36)
    if kp > 0:
        pp = k["pedal"]
        with p.flat():
            p.circle(pp[0] + 90, pp[1] - 60, 30 * eback(kp), fill=WHITE)
            for s in (-1, 1):
                p.rr([pp[0] + 90 + s * 10 - 5, pp[1] - 74, pp[0] + 90 + s * 10 + 5, pp[1] - 46], 2, fill=INK)
    # the hidden ratchet in the hub
    kh = prog(t, 2.0, 2.3)
    if kh > 0:
        ring_r = lerp(40, 70, pulse(t, 0.6))
        p.circle(hx, hy, ring_r, outline=mix(BG1, YEL, kh), width=7)
        pill(p, 400, 455, "HIDDEN RATCHET", kh, bg=YEL, size=44)
        p.arrow((400, 495), (hx, hy - 78), mix(BG1, YEL, kh), 8, 26)

# ---------------- scene 2: inside the hub ----------------
HX, HY = 540, 700

def s2_segs():
    p11, p12 = P(1, 1), P(1, 2)
    d0 = lerp(p11, p12, 0.5)
    return [(-1, "coast"), (d0, "drive"), (p12 + 0.1, "coast")], d0
S2_T0 = None
def s2_state(t):
    segs, d0 = s2_segs()
    t0 = V.L(1)[0] - 0.3
    return sim_hub(t, t0, segs, psi0=0.0, beta0=-math.pi / 3, wc=math.radians(55), wd=math.radians(65), wcatch=math.radians(140))

def crank_icon(p, cx, cy, ang, k, label):
    if k <= 0: return
    s = eback(clamp(k))
    gear(p, cx, cy, 40 * s, ang, 16)
    with p.flat():
        pp = polar(cx, cy, 62 * s, ang)
        p.line([(cx, cy), pp], STEEL_L, 12 * s)
        p.rr([pp[0] - 22 * s, pp[1] - 7 * s, pp[0] + 22 * s, pp[1] + 7 * s], 3, fill=DARK)
        p.circle(cx, cy, 10 * s, fill=STEEL_L)
    p.text((cx, cy + 92 * s), label, f2("dm", 28), MUTED)

def wheel_icon(p, cx, cy, ang, k, label):
    if k <= 0: return
    s = eback(clamp(k))
    wheel(p, cx, cy, 62 * s, ang, spokes=8, tyre=12 * s, hub_r=8 * s)
    p.text((cx, cy + 92 * s), label, f2("dm", 28), MUTED)

@V.scene(1)
def inside(p, t, L):
    a1, e1 = L(1)
    p11, p12 = P(1, 1), P(1, 2)
    segs, d0 = s2_segs()
    beta, psi, ticks = s2_state(t)
    kz = eback(prog(t, a1 - 0.3, a1 + 0.15))
    sc = lerp(0.25, 1.0, kz)
    gp = bump(t, p11 + 0.9, p11 + 1.2, d0 - 0.2, d0 + 0.1)
    gs = bump(t, p11 + 0.5, p11 + 0.8, d0 - 0.4, d0 - 0.1) * (0.6 + 0.4 * pulse(t, 0.5))
    rt = lerp(p11, p12, 0.32)
    gt = bump(t, rt, rt + 0.3, d0 + 0.2, d0 + 0.5)
    info = hub(p, HX, HY, sc, beta, psi, glow_pawl=gp, glow_spring=gs, glow_teeth=gt)
    if kz < 0.99:
        return
    # labels
    kp = bump(t, p11 + 0.9, p11 + 1.2, d0 - 0.2, d0 + 0.1)
    if kp > 0:
        pill(p, 830, 470, "PAWLS", kp, bg=YEL, size=42)
        p.arrow((800, 505), info[0]["mid"], mix(BG1, YEL, kp), 8, 26)
    ks = bump(t, p11 + 0.5, p11 + 0.8, d0 - 0.4, d0 - 0.1)
    if ks > 0:
        pill(p, 165, 640, "SPRINGS", ks, bg=ORANGE, fg=INK, size=36)
        p.arrow((175, 678), info[2]["spring"], mix(BG1, ORANGE, ks), 7, 24)
    pill(p, 540, 1062, "RING OF TEETH", gt, bg=WHITE, size=36)
    if gt > 0:
        p.arrow((540, 1028), (540, 942), mix(BG1, WHITE, gt), 7, 24)
    # pedal: locked together
    kd = bump(t, d0 + 0.3, d0 + 0.55, p12 - 0.1, p12 + 0.2)
    pill(p, 540, 1062, "PEDAL: LOCKED", kd, bg=GREEN, fg=INK, size=38)
    if kd > 0:
        curved_arrow(p, HX, HY, 300, -0.9, -0.9 + 0.9 * eo(kd), GREEN, 10, 32)
    # stop: the ring keeps going, pawls click
    kc = prog(t, p12 + 0.1, p12 + 0.4)
    pill(p, 540, 1062, "STOP: CLICK, CLICK", kc, bg=RED, fg=WHITE, size=38)
    for ts in ticks:
        if ts > p12:
            kk = bump(t, ts, ts + 0.08, ts + 0.3, ts + 0.4)
            if kk > 0:
                for j in (0, 1, 2):
                    tx, ty = info[j]["tip"]
                    ox, oy = (tx - HX) * 0.35, (ty - HY) * 0.35
                    sparkle(p, tx + ox, ty + oy, 20 * eback(kk), YEL)
    # pedals and wheel icons
    ki = prog(t, a1 + 0.3, a1 + 0.6)
    crank_icon(p, 170, 1050, beta * 1.0 + 0.6, ki, "PEDALS")
    wheel_icon(p, 910, 1050, beta + psi, ki, "WHEEL")
    early_asks(p, t)

# ---------------- scene 3: one pawl, close up (unrolled) ----------------
SR0, SR1 = 550, 630           # tooth root / tip (teeth hang down from the strip)
PT = 150                      # tooth pitch
PV_Y = 706                    # pawl pivot height
PL = 150                      # pawl horizontal reach
Y_UP = SR0 + 6

def strip_y(x, off):
    u = ((x - off) % PT) / PT
    return SR1 - (SR1 - SR0) * u

def s3_px(t):
    a2 = V.L(2)[0]
    stop = P(3, 0) + 0.1
    return 220 + 30 * (min(t, stop) - (a2 - 0.3))

def s3_off(t):
    """Strip offset. Moves with the pawl while pedalling; keeps going after the stop, with a snap at each spoken tick."""
    stop = P(3, 0) + 0.1
    px = s3_px(t)
    if t <= stop:
        return px + PL + 6
    off_c = s3_px(stop) + PL + 6
    tipx = s3_px(stop) + PL
    first = P(3, 1) + 0.5
    k4 = P(3, 4)
    n = max(1, round((k4 - first) / 0.95))
    snaps = [lerp(first, k4, i / n) for i in range(n + 1)] + [P(3, 5), P(3, 6)]
    for i in range(1, 8):
        snaps.append(P(3, 6) + 0.5 * i)
    keys = [(stop, off_c)] + [(s, off_c + (PT - 6) + i * PT) for i, s in enumerate(snaps)]
    for (ta, oa), (tb, ob) in zip(keys, keys[1:]):
        if t <= tb:
            return lerp(oa, ob, eio(prog(t, ta, tb)) * 0.35 + prog(t, ta, tb) * 0.65)
    return keys[-1][1] + (t - keys[-1][0]) * PT / 0.5

def s3_snaps():
    stop = P(3, 0) + 0.1
    first = P(3, 1) + 0.5
    k4 = P(3, 4)
    n = max(1, round((k4 - first) / 0.95))
    return [lerp(first, k4, i / n) for i in range(n + 1)] + [P(3, 5), P(3, 6)]

@V.scene(2, 3)
def closeup(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    p21, p22, p23 = P(2, 1), P(2, 2), P(2, 3)
    p30, p31, p32, p33, p34 = P(3, 0), P(3, 1), P(3, 2), P(3, 3), P(3, 4)
    stop = p30 + 0.1
    px = s3_px(t)
    off = s3_off(t)
    tipx = px + PL
    tip_y = max(Y_UP, strip_y(tipx, off) + 4)
    with p.flat():
        # the strip of teeth (part of the wheel)
        p.rr([50, SR0 - 80, 1030, SR0 + 2], 10, fill=STEEL)
        pts = [(50, SR0)]
        x = 50
        faces = sorted(off + k * PT for k in range(-12, 12) if 50 < off + k * PT < 1030)
        pts.append((50, strip_y(50.0001, off)))
        for xf in faces:
            pts += [(xf, SR0), (xf, SR1)]
        pts += [(1030, strip_y(1030, off)), (1030, SR0)]
        p.poly(pts, STEEL)
        p.line(pts[1:-1], STEEL_D, 4)
        # base (part of the sprocket side)
        p.rr([50, PV_Y + 14, 1030, PV_Y + 74], 10, fill=BODY)
        for i in range(10):
            rx = 50 + ((i * 120 + (px - 220)) % 1000)
            if 70 < rx < 1010:
                p.circle(rx, PV_Y + 44, 9, fill=BODY_D)
    # steep face highlight (pedalling)
    ksf = bump(t, p21 + 1.2, p21 + 1.5, p22 + 0.6, p22 + 0.9)
    if ksf > 0:
        with p.flat():
            for xf in faces:
                p.line([(xf, SR0 + 2), (xf, SR1)], mix(STEEL_D, YEL, ksf), 9)
        pill(p, tipx + 190, 672, "STEEP SIDE", ksf, bg=YEL, size=32)
    # sloped face highlight (coasting)
    ksl = bump(t, p32, p32 + 0.3, p33 + 0.2, p33 + 0.5)
    if ksl > 0:
        with p.flat():
            for xf in faces:
                if xf <= tipx < xf + PT:
                    p.line([(xf, SR1), (xf + PT, SR0)], mix(STEEL_D, ORANGE, ksl), 14)
    # spring and pawl
    us = 0.62
    sx = px + PL * us
    sy_top = lerp(PV_Y, tip_y, us) + 12
    gsp = bump(t, p33, p33 + 0.2, p34 - 0.2, p34)
    with p.flat():
        zigzag(p, (sx, PV_Y + 14), (sx, sy_top), mix(ORANGE, WHITE, gsp * 0.7), 7, n=7, amp=12)
        ang = math.atan2(tip_y - PV_Y, PL)
        nx, ny = -math.sin(ang), math.cos(ang)
        poly = [(px + nx * 20, PV_Y + ny * 20), (tipx + nx * 7, tip_y + ny * 7), (tipx - nx * 7, tip_y - ny * 7), (px - nx * 20, PV_Y - ny * 20)]
        p.poly(poly, YEL)
        p.circle(tipx, tip_y, 7, fill=YEL)
        p.circle(px, PV_Y, 24, fill=YEL)
        p.circle(px, PV_Y, 8, fill=INK)
    # labels: what each part turns with
    kl = prog(t, p21 - 0.2, p21 + 0.1)
    pill(p, 540, 430, "TEETH: TURN WITH THE WHEEL", kl, bg=WHITE, size=32)
    pill(p, 540, 832, "PAWL: TURNS WITH YOUR PEDALS", kl, bg=YEL, size=32)
    # pedalling
    kped = bump(t, a2 - 0.1, a2 + 0.2, stop - 0.1, stop + 0.1)
    pill(p, 540, 960, "PEDALLING", kped, bg=GREEN, fg=INK, size=40)
    kj = bump(t, p21 + 0.5, p21 + 0.8, stop - 0.2, stop)
    if kj > 0:
        off2 = 8 * pulse(t, 0.5)
        p.arrow((tipx - 70 + off2, tip_y + 40), (tipx - 10 + off2, tip_y + 6), mix(BG1, YEL, kj), 9, 26)
    kt = bump(t, p22, p22 + 0.3, stop - 0.2, stop)
    if kt > 0:
        for y in (SR0 - 40, PV_Y + 44):
            x0 = 640 + 40 * ((t * 1.2) % 1.0)
            p.arrow((x0, y), (x0 + 220, y), mix(BODY_D, GREEN, kt), 12, 32)
        pill(p, 540, 1080, "MOVE TOGETHER", kt, bg=GREEN, fg=INK, size=36)
    ksil = bump(t, p23, p23 + 0.3, stop - 0.2, stop)
    speaker(p, 860, 960, ksil, muted=True)
    pill(p, 860, 1080, "SILENT", ksil, bg=WHITE, size=36) if False else None
    # stop pedalling
    kst = prog(t, stop - 0.05, stop + 0.25)
    pill(p, 540, 960, "STOP PEDALLING", kst, bg=RED, fg=WHITE, size=40)
    kw = bump(t, p31, p31 + 0.3, p32 + 0.6, p32 + 0.9)
    if kw > 0:
        x0 = 640 + 60 * ((t * 1.5) % 1.0)
        p.arrow((x0, SR0 - 40), (x0 + 240, SR0 - 40), mix(STEEL_D, BLUE, kw), 12, 32)
        pill(p, 540, 1080, "WHEEL KEEPS GOING", kw, bg=BLUE, fg=INK, size=36)
    kdn = bump(t, p32 + 0.2, p32 + 0.5, p33 - 0.2, p33)
    if kdn > 0:
        pill(p, 540, 1080, "TOOTH PUSHES IT DOWN", kdn, bg=ORANGE, fg=INK, size=36)
        o = 10 * pulse(t, 0.5)
        p.arrow((tipx + 70, SR0 - 10 + o), (tipx + 70, SR1 + 30 + o), mix(BG1, ORANGE, kdn), 10, 28)
    kup = bump(t, p33 + 0.05, p33 + 0.35, p34 - 0.2, p34)
    if kup > 0:
        pill(p, 540, 1080, "SPRING SNAPS IT UP", kup, bg=ORANGE, fg=INK, size=36)
        o = 10 * pulse(t, 0.5)
        p.arrow((sx + 70, PV_Y - 10 - o), (sx + 70, sy_top - 50 - o), mix(BG1, ORANGE, kup), 10, 28)
    # ticks at each snap after the stop
    for i, ts in enumerate(s3_snaps()):
        kk = bump(t, ts, ts + 0.06, ts + 0.3, ts + 0.42)
        if kk > 0:
            big = ts >= p34 - 0.05
            pill(p, tipx + 175, 672, "TICK!", kk, bg=YEL, size=54 if big else 42)
            burst_lines(p, tipx, tip_y, kk)

def burst_lines(p, x, y, k):
    if not 0 < k < 1: return
    for i in range(7):
        a = math.radians(200 + i * 22)
        ra = 30 + 50 * eo(k)
        p.line([polar(x, y, ra, a), polar(x, y, ra + 26 * (1 - k) + 6, a)], YEL, 5)

# ---------------- scene 4: a ratchet spanner, then teeth and pawls ----------------
def spanner(p, bx, by, ang, bolt_rot, sc=1.0):
    hw, Lh = 38 * sc, 500 * sc
    ca, sa = math.cos(ang), math.sin(ang)
    nx, ny = -sa, ca
    a0 = (bx + ca * 80 * sc, by + sa * 80 * sc)
    a1 = (bx + ca * Lh, by + sa * Lh)
    with p.flat():
        p.poly([(a0[0] + nx * hw, a0[1] + ny * hw), (a1[0] + nx * hw * 0.8, a1[1] + ny * hw * 0.8),
                (a1[0] - nx * hw * 0.8, a1[1] - ny * hw * 0.8), (a0[0] - nx * hw, a0[1] - ny * hw)], STEEL)
        p.circle(a1[0], a1[1], hw * 0.8, fill=STEEL)
        p.line([(a0[0] + nx * hw * 0.4, a0[1] + ny * hw * 0.4), (a1[0] + nx * hw * 0.3, a1[1] + ny * hw * 0.3)], STEEL_L, 6 * sc)
        p.rr([a1[0] - 90 * sc * ca - 26 * sc, a1[1] - 90 * sc * sa - 26 * sc, a1[0] - 90 * sc * ca + 26 * sc, a1[1] - 90 * sc * sa + 26 * sc], 8, fill=RED)
        p.circle(bx, by, 112 * sc, fill=STEEL_D)
        p.circle(bx, by, 98 * sc, fill=STEEL)
        # little ratchet teeth inside the head
        for i in range(16):
            a = ang + i * 2 * math.pi / 16
            p.line([polar(bx, by, 72 * sc, a), polar(bx, by, 88 * sc, a + 0.18)], STEEL_D, 5 * sc)
        hexp = [polar(bx, by, 62 * sc, bolt_rot + i * math.pi / 3) for i in range(6)]
        p.poly(hexp, BRASS)
        p.line(hexp + [hexp[0]], BRASS_D, 5 * sc)
        p.circle(bx, by, 22 * sc, fill=BRASS_D)

def spanner_state(t, t0):
    """Handle swings back and forth; the bolt only turns on the forward (downward) stroke."""
    per = 1.3
    u = max(0.0, t - t0) / per
    n, f = int(u), u % 1.0
    amp = math.radians(22)
    if f < 0.5:
        ang = -amp + 2 * amp * eio(f / 0.5)
        fwd = True
    else:
        ang = amp - 2 * amp * eio((f - 0.5) / 0.5)
        fwd = False
    bolt = n * 2 * amp + (2 * amp * eio(f / 0.5) if fwd else 2 * amp)
    return ang, bolt, fwd, f

@V.scene(4, 5)
def ratchets(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5)
    p51 = P(5, 1)
    sw = a5 - 0.35
    if t < sw + 0.25:
        ks = 1 - eio(prog(t, sw, sw + 0.25))
        if ks > 0:
            ang, bolt, fwd, f = spanner_state(t, a4 - 0.3)
            spanner(p, 290, 760, ang, bolt, sc=1.2 * ks)
            pill(p, 540, 470, "RATCHET SPANNER", prog(t, a4 - 0.2, a4 + 0.1) * ks, bg=WHITE, size=42)
            if fwd and 0.08 < f < 0.45:
                curved_arrow(p, 290, 760, 175, -0.5, 0.5, mix(BG1, GREEN, ks), 10, 30)
                pill(p, 600, 1060, "TURNS THE BOLT", ks, bg=GREEN, fg=INK, size=36)
            if not fwd and 0.58 < f < 0.95:
                pill(p, 600, 1060, "CLICK, CLICK", ks, bg=YEL, size=36)
            kow = prog(t, a4 + 0.5, a4 + 0.8) * ks
            pill(p, 800, 570, "ONE-WAY", kow, bg=YEL, size=46)
    if t < sw:
        return
    kin = eback(prog(t, sw, sw + 0.4))
    # 2 to 6 pawls
    kp = bump(t, a5 + 0.1, a5 + 0.4, p51 - 0.2, p51 + 0.1)
    if kp > 0:
        pill(p, 540, 470, "2 TO 6 PAWLS", kp, bg=YEL, size=44)
    # two hubs: 12 teeth vs 36 teeth
    demo0 = p51 + 0.4
    res = []
    for cx, N, dl in ((290, 12, 0.42), (790, 36, 0.3)):
        Pt = 2 * math.pi / N
        w = math.radians(24)
        psi0 = dl - 0.02 * Pt                       # worst case: just past a tooth
        dtt = max(0.0, t - demo0)
        travel = 0.96 * Pt
        tcatch = travel / w
        if dtt < tcatch:
            beta = -math.pi / 2 + w * dtt
            psi = psi0 - w * dtt
            caught = False
        else:
            beta = -math.pi / 2 + w * dtt
            psi = psi0 - travel
            caught = True
        sc = 0.66 * kin
        npw = 3 if t > p51 - 0.1 else [2, 3, 4, 6][min(3, int(max(0.0, t - a5 - 0.2) / 0.55))]
        hub(p, cx, 790, sc, beta, psi, N=N, npawl=npw, delta=dl, axle=True, glow_pawl=kp)
        res.append((cx, N, beta, caught, min(dtt, tcatch) * w))
    if t > p51 - 0.3:
        kt = prog(t, p51 - 0.3, p51)
        pill(p, 290, 470, "12 TEETH", kt, bg=WHITE, size=40)
        pill(p, 790, 470, "36 TEETH", kt, bg=YEL, size=40)
    for cx, N, beta, caught, swept in res:
        if t > demo0 and swept > 0.01:
            a0 = -math.pi / 2
            col = GREEN if caught else WHITE
            n = 20
            pts = [polar(cx, 790, 212, a0 + swept * i / n) for i in range(n + 1)]
            p.line(pts, col, 16)
            p.line([polar(cx, 790, 196, a0), polar(cx, 790, 230, a0)], WHITE, 5)
            deg = int(round(360 / N))
            if caught:
                pill(p, cx, 1040, f"CATCHES AFTER {deg}°", prog(t, demo0 + swept / math.radians(24), demo0 + swept / math.radians(24) + 0.3), bg=GREEN, fg=INK, size=32)
    kso = prog(t, demo0 + 0.6, demo0 + 0.9)
    if kso > 0:
        tick(p, 940, 600, 36, kso)
        pill(p, 790, 1112, "SOONER", kso, bg=GREEN, fg=INK, size=36)

# ---------------- scene 5: penny-farthing, then the 1869 patent ----------------
def penny(p, cx, cy, sc, rot, tilt=0.0, glow=0.0, shoes=None):
    """Front hub at (cx, cy). rot turns the wheels and the pedals (they are fixed to the hub)."""
    ct, st = math.cos(tilt), math.sin(tilt)
    T = lambda x, y: (cx + (x * ct - y * st) * sc, cy + (x * st + y * ct) * sc)
    R1, R2 = 300 * sc, 80 * sc
    rear = T(-450, 220)
    wheel(p, rear[0], rear[1], R2, rot * 300 / 80, spokes=12, tyre=18 * sc, hub_r=10 * sc)
    wheel(p, cx, cy, R1, rot, spokes=28, tyre=26 * sc, hub_r=22 * sc)
    with p.flat():
        bb = [T(-20, -318)]
        for i in range(1, 11):
            a = math.radians(-96 - 50 * i / 10)
            bb.append(T(330 * math.cos(a), 330 * math.sin(a)))
        bb.append(T(-450, 220))
        p.line(bb, FRAME_D, 26 * sc)
        p.line(bb, FRAME, 18 * sc)
        p.line([T(-10, -330), T(0, 0)], FRAME, 22 * sc)
        p.line([T(-70, -352), T(70, -352)], STEEL, 12 * sc)
        p.line([T(-10, -352), T(-10, -330)], STEEL, 12 * sc)
        for s in (-1, 1):
            p.circle(*T(s * 74, -352), 10 * sc, fill=LEATHER)
        sd = T(-110, -330)
        p.poly([T(-170, -330), T(-60, -334), T(-70, -316), T(-160, -312)], LEATHER)
    # cranks fixed to the front hub
    for k, a in enumerate((rot, rot + math.pi)):
        pp = polar(cx, cy, 100 * sc, a)
        with p.flat():
            col = mix(STEEL_L, YEL, glow) if k == 0 else mix(STEEL_D, YEL, glow * 0.6)
            p.line([(cx, cy), pp], col, 14 * sc)
            p.rr([pp[0] - 28 * sc, pp[1] - 9 * sc, pp[0] + 28 * sc, pp[1] + 9 * sc], 4, fill=DARK)
    with p.flat():
        p.circle(cx, cy, 22 * sc, fill=mix(STEEL, YEL, glow))
    return {"bar": T(0, -352), "pedals": [polar(cx, cy, 100 * sc, rot), polar(cx, cy, 100 * sc, rot + math.pi)], "hub": (cx, cy)}

def shoe(p, x, y, sc=1.0, flip=False):
    s = -1 if flip else 1
    with p.flat():
        p.poly([(x - 40 * sc * s, y - 12 * sc), (x + 22 * sc * s, y - 16 * sc), (x + 48 * sc * s, y + 2 * sc),
                (x + 48 * sc * s, y + 14 * sc), (x - 40 * sc * s, y + 14 * sc)], SHOE)
        p.line([(x - 40 * sc * s, y + 14 * sc), (x + 48 * sc * s, y + 14 * sc)], SHOE_D, 7 * sc)
        p.rr([x - 44 * sc, y - 46 * sc, x - 18 * sc, y - 10 * sc] if not flip else [x + 18 * sc, y - 46 * sc, x + 44 * sc, y - 10 * sc], 6, fill=SHOE_D)

def velocipede(p, x, y, sc, rot, glow=0.0):
    R = 100 * sc
    rear, front = (x - 150 * sc, y), (x + 150 * sc, y)
    wheel(p, rear[0], rear[1], R, rot, spokes=12, tyre=12 * sc, hub_r=10 * sc)
    wheel(p, front[0], front[1], R, rot, spokes=12, tyre=12 * sc, hub_r=10 * sc)
    with p.flat():
        p.line([rear, (x - 60 * sc, y - 130 * sc), (x + 130 * sc, y - 140 * sc), front], FRAME, 14 * sc)
        p.line([(x + 130 * sc, y - 140 * sc), (x + 120 * sc, y - 180 * sc)], STEEL, 10 * sc)
        p.line([(x + 80 * sc, y - 182 * sc), (x + 160 * sc, y - 182 * sc)], STEEL, 9 * sc)
        p.poly([(x - 90 * sc, y - 150 * sc), (x - 10 * sc, y - 152 * sc), (x - 20 * sc, y - 138 * sc), (x - 84 * sc, y - 136 * sc)], LEATHER)
        a = math.radians(70)
        pp = polar(front[0], front[1], 60 * sc, a)
        p.line([front, pp], STEEL_L, 10 * sc)
        p.rr([pp[0] - 20 * sc, pp[1] - 6 * sc, pp[0] + 20 * sc, pp[1] + 6 * sc], 3, fill=DARK)
        p.circle(front[0], front[1], 18 * sc, fill=mix(STEEL, YEL, glow))
        if glow > 0:
            p.circle(front[0], front[1], 26 * sc + 8 * pulse(rot, 0.5), outline=mix(BG1, YEL, glow), width=5)
    return {"front": front}

def penny_rot(t, a6, a7):
    """Wheel angle: steady on the flat, faster downhill."""
    w0, w1 = 1.6, 4.2
    if t < a7:
        return w0 * (t - a6)
    u = t - a7
    ramp = 0.8
    if u < ramp:
        return w0 * (a7 - a6) + w0 * u + (w1 - w0) * u * u / (2 * ramp)
    return w0 * (a7 - a6) + w0 * ramp + (w1 - w0) * ramp / 2 + w1 * (u - ramp)

@V.scene(6, 8)
def history(p, t, L):
    a6, e6 = L(6); a7, e7 = L(7); a8, e8 = L(8)
    p61, p62, p71 = P(6, 1), P(6, 2), P(7, 1)
    p81, p82 = P(8, 1), P(8, 2)
    rot = penny_rot(t, a6 - 0.3, a7 - 0.2)
    tilt = 0.2 * eio(prog(t, a7 - 0.3, a7 + 0.4))
    out = eio(prog(t, a8 - 0.35, a8 + 0.5))
    if out < 1:
        cx = 640 - 1100 * out
        cy = 720 + 40 * eio(prog(t, a7 - 0.3, a7 + 0.4))
        with p.flat():
            gx0, gy0 = cx - 700, cy + 300 + 10
            ct, st = math.cos(tilt), math.sin(tilt)
            g0 = (cx + (-760 * ct - 312 * st), cy + (-760 * st + 312 * ct))
            g1 = (cx + (560 * ct - 312 * st), cy + (560 * st + 312 * ct))
            p.line([g0, g1], mix(BG2, WHITE, 0.25), 6)
            for i in range(9):
                u = ((i * 0.13 + rot * 0.05) % 1.17)
                q = (lerp(g1[0], g0[0], u / 1.17), lerp(g1[1], g0[1], u / 1.17))
                p.line([(q[0], q[1] + 18), (q[0] + 40 * ct, q[1] + 18 + 40 * st)], mix(BG2, WHITE, 0.15), 5)
        glow = bump(t, p61, p61 + 0.3, p62 + 0.6, p62 + 0.9)
        k = penny(p, cx, cy, 1.0, rot, tilt, glow=glow)
        hx, hy = k["hub"]
        # no ratchet
        kn = bump(t, a6 + 0.2, a6 + 0.5, p61 - 0.15, p61 + 0.05)
        if kn > 0:
            pill(p, 640 - 1100 * out, 470, "PENNY-FARTHING", kn, bg=WHITE, size=40)
            pill(p, 540, 1110, "NO RATCHET", kn, bg=RED, fg=WHITE, size=40)
            cross(p, hx, hy, 34, kn, (t - a6 - 0.2) if t > a6 + 0.2 else 0)
        kf = bump(t, p61 + 0.1, p61 + 0.4, p62 - 0.15, p62 + 0.05)
        pill(p, 540, 1110, "PEDALS FIXED TO THE WHEEL", kf, bg=YEL, size=36)
        if kf > 0:
            p.arrow((470, 1076), (hx - 40, hy + 60), mix(BG1, YEL, kf), 8, 26)
        kspin = bump(t, p62 + 0.1, p62 + 0.4, a7 - 0.3, a7)
        if kspin > 0:
            curved_arrow(p, hx, hy, 150, rot % (2 * math.pi), rot % (2 * math.pi) + 1.6, mix(BG1, YEL, kspin), 10, 30)
            pill(p, 540, 1110, "SPIN TOGETHER", kspin, bg=YEL, size=40)
        # downhill: feet off
        kd = prog(t, a7 - 0.1, a7 + 0.2) * (1 - out)
        if kd > 0:
            pill(p, 250, 560, "DOWNHILL", kd, bg=BLUE, fg=INK, size=40)
            for i in range(4):
                y = 520 + i * 90
                x = 120 + ((t * 700 + i * 150) % 160)
                with p.flat():
                    p.line([(x, y + 200), (x + 70, y + 214)], mix(BG2, WHITE, 0.35 * kd), 6)
        kfo = prog(t, p71 - 0.2, p71 + 0.4)
        if t > a7 - 0.1:
            bx, by = k["bar"]
            for j, (px_, py_) in enumerate(k["pedals"]):
                tx, ty = bx + (-60 if j == 0 else 40), by - 40
                x = lerp(px_, tx, eio(kfo)); y = lerp(py_ - 16, ty, eio(kfo))
                shoe(p, x, y, 0.9)
            if kfo > 0:
                pill(p, 820, 520, "FEET OFF!", kfo * (1 - out), bg=YEL, size=46)
                for j in range(2):
                    curved_arrow(p, hx, hy, 130, (rot + j * math.pi) % (2 * math.pi), (rot + j * math.pi) % (2 * math.pi) + 1.2, mix(BG1, WHITE, kfo * 0.6), 7, 22)
    if t < a8 - 0.35:
        return
    # the patent card
    kc = eio(prog(t, a8 - 0.2, a8 + 0.4))
    x0 = lerp(1100, 90, kc)
    with p.flat():
        p.shadow([x0, 430, x0 + 520, 860], 18)
        p.rr([x0, 430, x0 + 520, 860], 18, fill=PAPER)
        p.rr([x0 + 14, 444, x0 + 506, 846], 12, outline=PAPER_D, width=3)
        p.text((x0 + 260, 486), "PATENT", f2("anton", 44), INK)
        p.text((x0 + 260, 534), "No. 88,238", f2("dm", 30), (90, 80, 60))
        p.line([(x0 + 60, 566), (x0 + 460, 566)], PAPER_D, 3)
        p.text((x0 + 260, 812), "W. VAN ANDEN", f2("dm", 30), (90, 80, 60))
    hub(p, x0 + 150, 690, 0.36, -math.pi / 2 + 0.3, 0.15 * math.sin(t * 2) + 0.2, N=18, npawl=3)
    ky = prog(t, p81 - 0.05, p81 + 0.3)
    if ky > 0:
        p.text((x0 + 390, 690), "1869", f2("anton", int(110 * eback(ky)) + 1), RED)
    kr = prog(t, a8 + 0.4, a8 + 0.7)
    pill(p, 800, 500, "RATCHET HUB", kr, bg=YEL, size=40)
    # the bike rolls on, feet still
    kv = prog(t, p82 - 0.3, p82)
    if kv > 0:
        vx = lerp(-260, 700, eo(prog(t, p82 - 0.3, e8 + 0.2)))
        vel = velocipede(p, vx, 1000, 1.0, (vx + 260) / 100, glow=prog(t, p82 + 0.4, p82 + 0.7))
        ground(p, 1104, 0, col=mix(BG2, WHITE, 0.2))
        kr2 = prog(t, p82 + 0.6, p82 + 0.9)
        pill(p, 810, 650, "PEDALS STILL", kr2, bg=WHITE, size=36)
        tick(p, 660, 650, 26, kr2)
        pill(p, 810, 760, "BIKE ROLLS ON", prog(t, p82 + 1.2, p82 + 1.5), bg=GREEN, fg=INK, size=36)

# ---------------- scene 6: track bikes ----------------
def track_speed(t, t0):
    """Wheel angle for a bike that slows down from t0."""
    w0 = 5.0
    if t < t0:
        return w0 * t
    u = t - t0
    dur = 2.4
    if u < dur:
        return w0 * t0 + w0 * (u - u * u / (2 * dur) * 0.8)
    return w0 * t0 + w0 * (dur - dur * 0.4) + w0 * 0.2 * (u - dur)

def track_bike(p, x, y, sc, rot, crank_rot, push=0.0, t=0.0):
    X = lambda u: x + u * sc
    Y = lambda v: y + v * sc
    R = 112 * sc
    rear, front = (X(-230), Y(0)), (X(230), Y(0))
    wheel(p, rear[0], rear[1], R, rot, spokes=16, tyre=16 * sc, hub_r=12 * sc)
    wheel(p, front[0], front[1], R, rot, spokes=16, tyre=16 * sc, hub_r=12 * sc)
    BB = (X(-20), Y(18))
    seat, head = (X(-70), Y(-170)), (X(190), Y(-160))
    with p.flat():
        p.line([rear, BB, seat, rear], FRAME, 14 * sc)
        p.line([seat, head, BB], FRAME, 16 * sc)
        p.line([head, (X(205), Y(-120)), front], FRAME, 12 * sc)
        p.line([seat, (X(-80), Y(-200))], STEEL, 10 * sc)
        p.poly([(X(-140), Y(-210)), (X(-30), Y(-214)), (X(-40), Y(-196)), (X(-130), Y(-194))], DARK)
        p.line([head, (X(180), Y(-190))], STEEL, 10 * sc)
        p.arc([X(170), Y(-200), X(250), Y(-120)], -90, 120, STEEL, 9 * sc)
        p.line([(BB[0], BB[1] - 50 * sc), (rear[0], rear[1] - 22 * sc)], CHAIN, 6 * sc)
        p.line([(BB[0], BB[1] + 50 * sc), (rear[0], rear[1] + 22 * sc)], CHAIN, 6 * sc)
    gear(p, BB[0], BB[1], 52 * sc, crank_rot, 22)
    gear(p, rear[0], rear[1], 22 * sc, rot, 10)
    with p.flat():
        pp = polar(BB[0], BB[1], 90 * sc, crank_rot)
        p.line([BB, pp], STEEL_L, 12 * sc)
        p.rr([pp[0] - 26 * sc, pp[1] - 8 * sc, pp[0] + 26 * sc, pp[1] + 8 * sc], 4, fill=DARK)
        p.circle(BB[0], BB[1], 12 * sc, fill=STEEL_L)
    if push > 0:
        a = crank_rot % (2 * math.pi)
        curved_arrow(p, BB[0], BB[1], 130 * sc, a + 1.2, a + 0.1, mix(BG1, RED, push), 10, 30)
    return {"rear": rear, "front": front, "bb": BB}

@V.scene(9)
def track(p, t, L):
    a9, e9 = L(9)
    p91, p92 = P(9, 1), P(9, 2)
    slow0 = p92 + 0.4
    rot = track_speed(t, slow0)
    # the velodrome
    with p.flat():
        p.ell([110, 430, 970, 760], fill=WOOD)
        p.ell([150, 455, 930, 735], outline=WOOD_D, width=3)
        p.ell([210, 490, 870, 700], fill=(110, 190, 230))
        p.ell([230, 502, 850, 688], fill=GRASS)
        p.ell([128, 442, 952, 748], outline=RED, width=3)
        a = -rot * 0.18
        bx, by = 540 + 395 * math.cos(a), 595 + 150 * math.sin(a)
        for i in range(5):
            aa = a + 0.05 * (i + 1)
            p.circle(540 + 395 * math.cos(aa), 595 + 150 * math.sin(aa), 12 - 2 * i, fill=mix(WOOD, YEL, 0.5 - i * 0.1))
        p.circle(bx, by, 16, fill=YEL)
    p.text((540, 600), "TRACK", f2("anton", 70), mix(GRASS, WHITE, 0.35))
    ground(p, 1118, rot * 40)
    push = prog(t, p92 + 0.2, p92 + 0.5)
    k = track_bike(p, 540, 1000, 1.0, rot, rot * 0.4, push=push * (0.6 + 0.4 * pulse(t, 0.6)), t=t)
    k1 = bump(t, a9 + 1.0, a9 + 1.3, p92 - 0.1, p92 + 0.2)
    pill(p, 300, 800, "NO FREEWHEEL", k1, bg=RED, fg=WHITE, size=36)
    k2 = bump(t, p91, p91 + 0.3, p92 - 0.1, p92 + 0.2)
    pill(p, 790, 800, "NO BRAKES", k2, bg=RED, fg=WHITE, size=36)
    if k2 > 0:
        cross(p, k["front"][0], k["front"][1] - 150, 26, k2, (t - p91) if t > p91 else 0)
    pill(p, 540, 800, "PUSH BACK ON THE PEDALS", push, bg=RED, fg=WHITE, size=36)
    ksl = prog(t, slow0 + 0.6, slow0 + 0.9)
    pill(p, 880, 1000 - 0, "SLOWS DOWN", ksl, bg=WHITE, size=32) if False else None

# ---------------- scene 7: the question, follow ----------------
@V.scene(10, 11)
def ending(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    p101, p102 = P(10, 1), P(10, 2)
    wrot = 3.0 * t
    ground(p, 1080, 260 * t, x0=60, x1=700)
    k = bike_rear(p, -40, 230, 0.72, wrot, math.radians(60), t, blur=0.6, reach=880)
    hx, hy = k["hub"]
    # loud ticks vs nearly silent
    loud = t < p101 + 0.1
    kw = prog(t, a10 + 0.2, a10 + 0.5) * (1 - prog(t, a11 - 0.2, a11))
    if kw > 0:
        n = 3 if loud else 1
        for i in range(n):
            u = (t * 1.6 + i / n) % 1.0
            r = lerp(30, 150 if loud else 60, u)
            p.circle(hx, hy, r, outline=mix(BG1, YEL if loud else MUTED, kw * (1 - u)), width=8 if loud else 4)
    pill(p, 800, 890, "LOUD TICK?", bump(t, a10 + 0.6, a10 + 0.9, p101, p101 + 0.2), bg=YEL, size=42)
    pill(p, 800, 890, "NEARLY SILENT?", bump(t, p101 + 0.1, p101 + 0.4, a11 - 0.2, a11), bg=WHITE, size=40)
    kq = prog(t, a10 - 0.1, a10 + 0.25)
    comment_bubble(p, 800, 620, kq * (1 - prog(t, a11 - 0.2, a11)), t, sc0=0.62)
    if kq > 0 and t < a11:
        q = prog(t, p102, p102 + 0.3)
        if q > 0:
            p.text((800, 750), "?", f2("anton", int(100 * eback(q)) + 1), YEL)
    pill(p, 590, TOP, QTEXT, bump(t, a10 - 0.2, a10 + 0.05, a11 - 0.15, a11 + 0.05), bg=YEL, size=34)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a11 + 0.05)
    if fk > 0:
        p.text((800, 600), "EVERYDAY", f2("anton", int(76 * eback(fk)) + 1), WHITE)
        p.text((800, 690), "GENIUS", f2("anton", int(76 * eback(fk)) + 1), YEL)

@V.sounds
def cues(L):
    out = [(ts, "tick") for ts in TICKS_HOOK]
    out += [(ASK[0], "pop"), (FOLLOW[0], "pop"), (2.0, "ding")]
    # scene 2: real snaps of the simulated hub (coast phases)
    segs, d0 = s2_segs()
    _, _, ticks = s2_state(L(2)[0] - 0.3)
    out += [(ts, "tick") for ts in ticks]
    out += [(P(1, 1) + 0.9, "pop"), (d0 + 0.3, "pop"), (P(1, 2) + 0.1, "pop")]
    # scene 3
    out += [(P(2, 1) + 1.2, "pop"), (P(2, 2), "whoosh"), (P(2, 3), "pop"), (P(3, 0) + 0.1, "thud"), (P(3, 1), "whoosh")]
    out += [(ts, "tick") for ts in s3_snaps()]
    out += [(P(3, 2) + 0.2, "pop"), (P(3, 3) + 0.1, "boing")]
    # scene 4: spanner clicks on the back strokes
    t0 = L(4)[0] - 0.3
    for n in range(3):
        for j in range(4):
            ts = t0 + n * 1.3 + 0.65 + j * 0.15
            if ts < L(5)[0] - 0.35:
                out.append((ts, "tick"))
    out += [(L(4)[0] + 0.5, "pop"), (L(5)[0] + 0.1, "pop"), (P(5, 1) - 0.3, "pop")]
    demo0 = P(5, 1) + 0.4
    out += [(demo0 + (math.radians(30) * 0.96) / math.radians(24), "ding"), (demo0 + (math.radians(10) * 0.96) / math.radians(24), "ding")]
    # scene 5
    out += [(L(6)[0] + 0.2, "boing"), (P(6, 1) + 0.1, "pop"), (P(6, 2), "whoosh"), (L(7)[0] - 0.1, "whoosh"), (P(7, 1) - 0.2, "boing")]
    out += [(L(8)[0] - 0.2, "whoosh"), (P(8, 1), "thud"), (L(8)[0] + 0.4, "pop"), (P(8, 2) - 0.3, "whoosh"), (P(8, 2) + 0.6, "ding")]
    # scene 6
    out += [(L(9)[0] + 1.0, "pop"), (P(9, 1), "pop"), (P(9, 2) + 0.2, "thud")]
    # scene 7
    out += [(L(10)[0] - 0.1, "pop"), (P(10, 1) + 0.1, "pop"), (L(11)[0] + 0.05, "pop")]
    return out

if __name__ == "__main__":
    V.main()
