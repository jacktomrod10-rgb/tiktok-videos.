"""Episode 14 (long): How your phone knows where you are (satellite timing). Posts 07:00 on 1 Dec 2026.
    python3 -I videos/2026-12-01-gps/make.py tts | stills ... | render videos/2026-12-01-gps.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "gps", episode=14, title="How does your phone *find* you?",
    lines=[
        "Your phone finds you by timing signals from space.",
        "Satellites twenty thousand kilometres up keep broadcasting the exact time. Your phone checks how late each signal arrives, and that delay tells it how far away each satellite is.",
        "It needs at least four. Three to pin down where you are, and a fourth to correct your phone's own clock.",
        "The timing has to be incredibly precise, because light travels three hundred metres in a millionth of a second.",
        "So every satellite carries atomic clocks.",
        "And here's the weird part. Thanks to Einstein, clocks up there tick faster than ours, by thirty-eight millionths of a second a day.",
        "Left uncorrected, your location would drift about ten kilometres a day. So the clocks are set to tick slightly slow before launch.",
        "And your phone never talks back. It only listens, so any number of people can use it at once.",
        "So when you go somewhere new, what do you trust?",
        "A, phone maps.",
        "B, a paper map.",
        "Or C, asking someone.",
        "Comment A, B or C.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Your phone finds you by *timing* signals from *space*.",
        "Satellites *20,000 km* up keep broadcasting the *exact time*. Your phone checks how *late* each signal arrives, and that *delay* tells it how *far away* each satellite is.",
        "It needs at least *four*. *Three* to pin down where you are, and a *fourth* to correct your phone's own *clock*.",
        "The timing has to be incredibly *precise*, because light travels *300 metres* in a *millionth* of a second.",
        "So every satellite carries *atomic clocks*.",
        "And here's the *weird* part. Thanks to *Einstein*, clocks up there tick *faster* than ours, by *38 millionths* of a second a day.",
        "Left uncorrected, your location would *drift* about *10 km* a day. So the clocks are set to tick slightly *slow* before launch.",
        "And your phone never *talks back*. It only *listens*, so *any number* of people can use it at once.",
        "So when you go somewhere *new*, what do you *trust*?",
        "*A*, phone maps.",
        "*B*, a paper map.",
        "Or *C*, asking someone.",
        "Comment *A*, *B* or *C*.",
        "Follow for more everyday *genius*.",
    ],
)

# ---------------- palette ----------------
GOLD, GOLD_D = (232, 186, 84), (176, 132, 48)
PANEL, PANEL_L = (58, 104, 186), (124, 170, 236)
SIGNAL = (120, 222, 255)
EARTH, EARTH_L, LAND = (40, 104, 176), (90, 160, 230), (70, 160, 108)
PHONE, PHONE_E = (26, 30, 38), (96, 104, 120)
MAPBG, MAPRD, MAPPK, MAPWT = (222, 230, 212), (252, 252, 248), (160, 206, 140), (150, 196, 234)
CARD = (30, 46, 72)
TOP = 372

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def at(L, i, f):
    a, e = L(i)
    return a + (e - a) * f

# ---------------- drawings ----------------
def map_pin(p, x, y, r, col=RED):
    """Map pin whose tip sits at (x, y)."""
    if r <= 1: return
    p.poly([(x, y), (x - r * 0.82, y - r * 1.25), (x + r * 0.82, y - r * 1.25)], col)
    p.circle(x, y - r * 1.55, r, fill=col)
    p.circle(x, y - r * 1.55, r * 0.42, fill=WHITE)

def phone(p, cx, cy, s=1.0, pin=0.0, t=0.0):
    w, h = 200 * s, 380 * s
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 34 * s, fill=PHONE, outline=PHONE_E, width=max(2, 4 * s))
    x0, y0, x1, y1 = cx - w / 2 + 12 * s, cy - h / 2 + 30 * s, cx + w / 2 - 12 * s, cy + h / 2 - 30 * s
    with p.flat():
        p.rr([x0, y0, x1, y1], 14 * s, fill=MAPBG)
        p.rr([x0 + 8 * s, y0 + 8 * s, x0 + 70 * s, y0 + 90 * s], 8 * s, fill=MAPPK)
        p.ell([x1 - 80 * s, y1 - 70 * s, x1 + 10 * s, y1 + 10 * s], fill=MAPWT)
        p.line([(x0, cy - 40 * s), (x1, cy + 14 * s)], MAPRD, max(2, 12 * s))
        p.line([(cx - 34 * s, y0), (cx + 24 * s, y1)], MAPRD, max(2, 12 * s))
        p.line([(x0, cy + 84 * s), (x1, cy + 64 * s)], MAPRD, max(2, 7 * s))
        p.rr([cx - 26 * s, cy + h / 2 - 20 * s, cx + 26 * s, cy + h / 2 - 12 * s], 4 * s, fill=PHONE_E)
    if pin > 0:
        q = 0.5 + 0.5 * math.sin(t * 4)
        p.ell([cx - 26 * s * (1 + q * 0.3), cy - 2 * s - 9 * s, cx + 26 * s * (1 + q * 0.3), cy - 2 * s + 9 * s], outline=RED, width=max(2, 4 * s))
        map_pin(p, cx, cy - 2 * s - 20 * s * (1 - eback(clamp(pin))), 30 * s * eback(clamp(pin)))

def satellite(p, cx, cy, s=1.0, glow=0.0):
    if s <= 0.02: return
    if glow > 0:
        with p.flat():
            p.circle(cx, cy, 110 * s, fill=mix(BG2, SIGNAL, 0.25 * glow))
    for sg in (-1, 1):
        p.line([(cx + sg * 36 * s, cy), (cx + sg * 58 * s, cy)], EDGE, max(2, 7 * s))
        xa, xb = sorted((cx + sg * 56 * s, cx + sg * 172 * s))
        p.rect([xa, cy - 34 * s, xb, cy + 34 * s], fill=PANEL)
        with p.flat():
            for k in range(1, 4):
                x = xa + (xb - xa) * k / 4
                p.line([(x, cy - 34 * s), (x, cy + 34 * s)], PANEL_L, max(1, 3 * s))
            p.line([(xa, cy), (xb, cy)], PANEL_L, max(1, 3 * s))
    p.rr([cx - 40 * s, cy - 48 * s, cx + 40 * s, cy + 48 * s], 10 * s, fill=GOLD, outline=GOLD_D, width=max(1, 3 * s))
    p.poly([(cx - 28 * s, cy + 46 * s), (cx + 28 * s, cy + 46 * s), (cx, cy + 74 * s)], EDGE)
    p.line([(cx, cy - 48 * s), (cx, cy - 72 * s)], EDGE, max(1, 4 * s))
    p.circle(cx, cy - 74 * s, 6 * s, fill=YEL)

def waves(p, cx, cy, t, rmax=420, a0=55, a1=125, n=4, speed=0.7, col=SIGNAL, width=7, k=1.0):
    """Radio waves spreading out from (cx, cy)."""
    if k <= 0: return
    for j in range(n):
        u = (t * speed + j / n) % 1.0
        r = 30 + u * rmax
        p.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, mix(BG2, col, k * (1 - u) ** 0.8), max(2, width * (1 - 0.5 * u)))

def pulse_dot(p, a, b, u, col=YEL, r=16):
    """A bright pulse travelling from a to b (u 0..1), with a short tail."""
    if not 0 < u < 1: return
    for j in range(6, -1, -1):
        v = max(0.0, u - j * 0.025)
        x, y = lerp(a[0], b[0], v), lerp(a[1], b[1], v)
        p.circle(x, y, r * (1 - j * 0.11), fill=mix(BG2, col, 1 - j * 0.13))

def clock_face(p, cx, cy, r, ang, col=WHITE, hand=INK, ring=None):
    p.circle(cx, cy, r, fill=col, outline=ring or EDGE, width=max(2, r * 0.07))
    with p.flat():
        for k in range(12):
            a = math.radians(k * 30)
            p.line([(cx + r * 0.78 * math.cos(a), cy + r * 0.78 * math.sin(a)), (cx + r * 0.9 * math.cos(a), cy + r * 0.9 * math.sin(a))], hand, max(1, r * 0.04))
    p.line([(cx, cy), (cx + r * 0.72 * math.cos(ang - math.pi / 2), cy + r * 0.72 * math.sin(ang - math.pi / 2))], RED, max(2, r * 0.06))
    p.line([(cx, cy), (cx + r * 0.45 * math.cos(ang / 12 - math.pi / 2), cy + r * 0.45 * math.sin(ang / 12 - math.pi / 2))], hand, max(2, r * 0.08))
    p.circle(cx, cy, max(2, r * 0.07), fill=hand)

def atom(p, cx, cy, r, t):
    for k in range(3):
        rot = math.radians(k * 60)
        pts = []
        for j in range(49):
            a = 2 * math.pi * j / 48
            x, y = r * math.cos(a), r * 0.36 * math.sin(a)
            pts.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
        p.line(pts, BLUE, max(2, r * 0.06))
        a = t * 3 + k * 2.1
        x, y = r * math.cos(a), r * 0.36 * math.sin(a)
        p.circle(cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot), r * 0.09, fill=YEL)
    p.circle(cx, cy, r * 0.16, fill=RED)

def earth(p, top=1090, bottom=1150):
    """A slice of the Earth's curve, kept above the captions."""
    R = 1100
    cy = top + R
    def band(r, col):
        pts = []
        for x in range(40, 1041, 20):
            dx = x - 540
            y = cy - math.sqrt(max(0.0, r * r - dx * dx))
            pts.append((x, min(y, bottom)))
        p.poly(pts + [(1040, bottom), (40, bottom)], col)
    with p.flat():
        band(R + 14, mix(BG2, EARTH_L, 0.45))
        band(R, EARTH)
        p.ell([300, top + 22, 460, top + 50], fill=LAND)
        p.ell([600, top + 16, 790, top + 46], fill=LAND)

def time_str(t):
    return f"12:00:{int(t) % 60:02d}.{int((t % 1) * 1e6):06d}"

def plus_button(p, cx, cy, k, t, t0):
    if k <= 0: return
    r = 40 * eback(clamp(k))
    p.circle(cx, cy, r, fill=RED)
    p.line([(cx - r * .45, cy), (cx + r * .45, cy)], fill=WHITE, width=10)
    p.line([(cx, cy - r * .45), (cx, cy + r * .45)], fill=WHITE, width=10)
    if t > t0 + 0.4:
        u = (t - t0 - 0.4) % 1.1 / 1.1
        p.circle(cx, cy, lerp(44, 70, u), outline=YEL, width=7 * (1 - u) + 1)

def follow_badge(p, t, t0, t1, y=TOP):
    """On-screen follow ask (no spoken line), shown by the 10-second mark."""
    k = bump(t, t0, t0 + 0.3, t1 - 0.25, t1)
    pill(p, 575, y, "FOLLOW FOR 1 EVERYDAY GENIUS A DAY", k, bg=WHITE, size=36)
    plus_button(p, 112, y, k, t, t0)

def dbl_arrow(p, a, b, col, width=8, head=26, k=1.0):
    if k <= 0: return
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    p.arrow((mx, my), (lerp(mx, a[0], k), lerp(my, a[1], k)), col, width=width, head=head)
    p.arrow((mx, my), (lerp(mx, b[0], k), lerp(my, b[1], k)), col, width=width, head=head)

# ---------------- scene 1: timing signals from space ----------------
SAT = (540, 470)
PH = (540, 975)

@V.scene(0, 1)
def timing(p, t, L):
    a1, e1 = L(1)
    f = lambda x: at(L, 1, x)
    earth(p)
    k0 = eback(prog(t, -0.3, 0.1))
    # waves pour down all the time, except while the single timed pulse flies
    quiet = bump(t, f(0.38), f(0.42), f(0.6), f(0.66))
    waves(p, SAT[0], SAT[1] + 70, t, rmax=470, k=k0 * (1 - 0.85 * quiet))
    # extra satellites for "each satellite"
    ke = eback(prog(t, f(0.86), f(0.92)))
    for j, (sx, sy) in enumerate(((180, 600), (900, 600))):
        if ke > 0:
            satellite(p, sx, sy, 0.55 * ke)
            u = ((t - f(0.88)) * 0.9 + j * 0.4) % 1.0
            if t > f(0.88):
                p.line([(sx, sy + 40), (PH[0] + (j * 2 - 1) * 40, PH[1] - 60)], mix(BG2, SIGNAL, 0.35), 3)
                pulse_dot(p, (sx, sy + 40), (PH[0] + (j * 2 - 1) * 40, PH[1] - 60), u, col=SIGNAL, r=11)
    satellite(p, SAT[0], SAT[1] - 30 * (1 - k0), 0.9 * k0, glow=0.5 + 0.5 * pulse(t, 0.9))
    phone(p, PH[0], PH[1], 0.62 * k0, pin=prog(t, 0.6, 0.9), t=t)
    # 20,000 km
    kd = bump(t, f(0.0), f(0.04), f(0.15), f(0.18))
    dbl_arrow(p, (740, 520), (740, 930), YEL, width=8, head=26, k=eo(kd))
    pill(p, 860, 725, "20,000 KM", kd, bg=YEL, size=40)
    # the exact time, broadcast
    kt = bump(t, f(0.15), f(0.19), f(0.6), f(0.64))
    if kt > 0:
        sc = eback(kt)
        w, h = 200 * sc, 36 * sc
        p.rr([540 - w, 606 - h, 540 + w, 606 + h], h, fill=INK, outline=SIGNAL, width=3)
        p.text((540, 607), time_str(t), f2("dm", max(8, int(40 * sc))), YEL)
    # one timed pulse and the phone's stopwatch
    t0, t1 = f(0.42), f(0.6)
    pulse_dot(p, (SAT[0], SAT[1] + 76), (PH[0], PH[1] - 130), prog(t, t0, t1), col=YEL, r=18)
    ks = bump(t, f(0.36), f(0.4), f(0.84), f(0.88))
    if ks > 0:
        sc = eback(ks)
        run = prog(t, t0, t1)
        clock_face(p, 815, 930, 64 * sc, run * 2 * math.pi * 3, ring=YEL if 0 < run < 1 else EDGE)
        p.rr([815 - 14 * sc, 930 - 82 * sc, 815 + 14 * sc, 930 - 64 * sc], 4, fill=EDGE)
        p.text((815, 838), "TRAVEL TIME", f2("dm", max(8, int(26 * sc))), MUTED)
        if t > t1:
            p.text((815, 1040), "0.067 s", f2("anton", max(8, int(56 * eback(prog(t, t1, t1 + 0.3))))), YEL)
    # delay -> distance: the ring of places that far from the satellite
    kr = eo(prog(t, f(0.66), f(0.78)))
    if kr > 0:
        d = math.dist(SAT, PH)
        p.arc([SAT[0] - d, SAT[1] - d, SAT[0] + d, SAT[1] + d], 90 - 38 * kr, 90 + 38 * kr, YEL, 7)
        dbl_arrow(p, (SAT[0] - 40, SAT[1] + 80), (SAT[0] - 40, PH[1] - 20), YEL, width=6, head=20, k=kr)
    pill(p, 540, TOP, "IT'S TIMING SIGNALS FROM SPACE", bump(t, -0.3, 0.0, a1 - 0.25, a1), size=40)
    pill(p, 540, TOP, "SATELLITES BROADCAST THE TIME", bump(t, a1 - 0.1, a1 + 0.2, f(0.34), f(0.37)), bg=WHITE, size=40)
    follow_badge(p, t, f(0.37), f(0.78))
    pill(p, 540, TOP, "DELAY = DISTANCE", prog(t, f(0.79), f(0.83)), bg=YEL, size=46)

# ---------------- scene 2: four satellites ----------------
S = [(190, 575), (540, 505), (890, 575), (175, 880)]
P2 = (540, 930)
ARC_COL = (BLUE, GREEN, ORANGE)

@V.scene(2)
def four(p, t, L):
    a, e = L(2)
    f = lambda x: at(L, 2, x)
    earth(p, top=1110)
    # rings from satellites 1-3 cross at one spot
    for i in range(3):
        k = eo(prog(t, f(0.17) + i * 0.25, f(0.28) + i * 0.25))
        if k <= 0: continue
        sx, sy = S[i]
        d = math.dist(S[i], P2)
        a0 = math.degrees(math.atan2(P2[1] - sy, P2[0] - sx))
        p.arc([sx - d, sy - d, sx + d, sy + d], a0 - 26 * k, a0 + 26 * k, ARC_COL[i], 8)
        u = prog(t, f(0.17) + i * 0.25, f(0.28) + i * 0.25)
        pulse_dot(p, (sx, sy + 40), P2, u, col=ARC_COL[i], r=12)
    phone(p, P2[0], P2[1] + 10, 0.42, pin=prog(t, f(0.4), f(0.46)), t=t)
    # the phone's own clock, fixed by satellite 4
    fix = prog(t, f(0.72), f(0.8))
    kc = eback(prog(t, f(0.58), f(0.64)))
    if kc > 0:
        wob = (1 - fix) * 0.6 * math.sin(t * 7)
        ang = lerp(2.4 + wob, 0.0, eio(fix))
        clock_face(p, 700, 880, 52 * kc, ang, ring=GREEN if fix >= 1 else RED)
        u = prog(t, f(0.62), f(0.74))
        pulse_dot(p, (S[3][0] + 40, S[3][1] + 10), (650, 880), u, col=YEL, r=12)
        tick(p, 760, 830, 26, prog(t, f(0.82), f(0.87)))
    for i, (sx, sy) in enumerate(S):
        k = eback(prog(t, a - 0.2 + i * 0.28, a + 0.15 + i * 0.28))
        if k <= 0: continue
        dim = 0.0 if i < 3 else 1 - prog(t, f(0.56), f(0.6))
        satellite(p, sx, sy, 0.55 * k, glow=0.6 if i == 3 and t > f(0.58) else 0.0)
        p.circle(sx + 58, sy - 52, 24 * k, fill=mix(YEL, SLATE_L, 0.7 * dim))
        p.text((sx + 58, sy - 50), str(i + 1), f2("anton", max(8, int(32 * k))), INK)
    pill(p, 540, TOP, "AT LEAST 4 SATELLITES", bump(t, a - 0.2, a + 0.1, f(0.3), f(0.33)), bg=WHITE, size=44)
    pill(p, 540, TOP, "3 PIN DOWN WHERE YOU ARE", bump(t, f(0.33), f(0.37), f(0.55), f(0.58)), bg=YEL, size=42)
    pill(p, 540, TOP, "THE 4TH FIXES YOUR PHONE'S CLOCK", prog(t, f(0.58), f(0.62)), bg=GREEN, size=38)

# ---------------- scene 3: 300 m in a millionth of a second; atomic clocks ----------------
@V.scene(3, 4)
def precise(p, t, L):
    a3, e3 = L(3); a4, e4 = L(4)
    f = lambda x: at(L, 3, x)
    g = lambda x: at(L, 4, x)
    out = eio(prog(t, a4 - 0.35, a4 + 0.1))
    if out < 1:
        dx = -1100 * out
        mv = eio(prog(t, f(0.38), f(0.46)))
        k0 = eback(prog(t, a3 - 0.3, a3 + 0.15))
        cx, cy, r = lerp(540, 190, mv) + dx, lerp(720, 540, mv), lerp(190, 80, mv) * k0
        if r > 3:
            clock_face(p, cx, cy, r, t * 9.0, ring=YEL)
            p.rr([cx - r * 0.14, cy - r * 1.24, cx + r * 0.14, cy - r * 1.02], 6, fill=EDGE)
        # the 300 m track
        kt = eo(prog(t, f(0.4), f(0.48)))
        if kt > 0:
            x0, x1, y = 110 + dx, 110 + 860 * kt + dx, 830
            p.rr([x0 - 10, y - 18, x1 + 10, y + 18], 18, fill=SLATE)
            with p.flat():
                for m in range(4):
                    xm = 110 + dx + 860 * m / 3
                    if xm <= x1 + 1:
                        p.line([(xm, y - 34), (xm, y + 34)], MUTED, 5)
                        p.text((xm, y + 66), f"{m * 100} M", f2("anton", 40), WHITE)
            u = prog(t, f(0.5), f(0.68))
            if 0 < u:
                xl = 110 + dx + 860 * eio(u)
                p.line([(max(110 + dx, xl - 260), y), (xl, y)], mix(BG2, YEL, 0.85), 14)
                p.circle(xl, y, 22, fill=WHITE)
                p.circle(xl, y, 14, fill=YEL)
        big_number(p, t, f(0.5), 300, cx=620 + dx, cy=560, size=170, start=0, dur=1.0, fmt="{} M")
        pill(p, 540 + dx, 1050, "IN 1 MILLIONTH OF A SECOND", prog(t, f(0.66), f(0.7)), bg=YEL, size=40)
    pill(p, 540, TOP, "IT HAS TO BE PRECISE", bump(t, a3 - 0.2, a3 + 0.1, f(0.4), f(0.43)), bg=WHITE, size=44)
    pill(p, 540, TOP, "LIGHT IS FAST", bump(t, f(0.43), f(0.47), e3 + 0.05, e3 + 0.25), bg=YEL, size=44)
    # atomic clocks on board
    if out > 0:
        k = eback(prog(t, a4 - 0.2, a4 + 0.25))
        cx, cy = 540 + 1100 * (1 - out), 760
        satellite(p, cx, cy, 1.5 * k, glow=0.6 + 0.4 * pulse(t, 0.8))
        kb = eback(prog(t, g(0.4), g(0.55)))
        if kb > 0:
            p.circle(cx, cy, 120 * kb, fill=WHITE, outline=BLUE, width=6)
            atom(p, cx, cy, 96 * kb, t)
            for j, (sx, sy) in enumerate(((cx - 200, cy - 170), (cx + 210, cy - 150), (cx - 220, cy + 160), (cx + 200, cy + 170))):
                sparkle(p, sx, sy, 22 * kb * (0.5 + 0.5 * math.sin(t * 4 + j * 1.7)))
        pill(p, 540, TOP, "ATOMIC CLOCKS ON BOARD", prog(t, g(0.5), g(0.56)), bg=YEL, size=44)

# ---------------- scene 4: relativity, and the fix ----------------
@V.scene(5, 6)
def einstein(p, t, L):
    a5, e5 = L(5); a6, e6 = L(6)
    f = lambda x: at(L, 5, x)
    g = lambda x: at(L, 6, x)
    out = eio(prog(t, a6 - 0.35, a6 + 0.1))
    if out < 1:
        dx = -1100 * out
        k = eback(prog(t, a5 - 0.2, a5 + 0.3))
        fast = prog(t, f(0.45), f(0.55))
        hot = fast * (0.6 + 0.4 * pulse(t, 0.7))
        for j, (cx, lab) in enumerate(((300, "UP THERE"), (780, "DOWN HERE"))):
            x = cx + dx
            if j == 0:
                satellite(p, x, 470, 0.5 * k)
            else:
                phone(p, x, 470, 0.3 * k)
            ang = (t - a5) * (2.6 if j == 0 else 2.2) if t > f(0.4) else (t - a5) * 2.2
            if j == 0 and hot > 0:
                with p.flat():
                    p.circle(x, 760, 186 * k, fill=mix(BG2, YEL, 0.35 * hot))
            clock_face(p, x, 760, 150 * k, ang, ring=YEL if (j == 0 and fast > 0) else EDGE)
            p.text((x, 590), lab, f2("anton", max(8, int(40 * k))), WHITE)
        pill(p, 300 + dx, 950, "FASTER", prog(t, f(0.53), f(0.57)), bg=YEL, size=40)
        kn = prog(t, f(0.7), f(0.74))
        if kn > 0:
            big_number(p, t, f(0.7), 38, cx=540 + dx, cy=1010, size=110, start=0, dur=0.8, fmt="+{}")
        pill(p, 540 + dx, 1100, "MILLIONTHS OF A SECOND A DAY", prog(t, f(0.74), f(0.78)), bg=WHITE, size=34)
    pill(p, 540, TOP, "HERE'S THE WEIRD PART", bump(t, a5 - 0.2, a5 + 0.1, f(0.12), f(0.15)), bg=WHITE, size=42)
    pill(p, 540, TOP, "THANKS TO EINSTEIN", bump(t, f(0.15), f(0.19), f(0.4), f(0.43)), bg=YEL, size=44)
    pill(p, 540, TOP, "CLOCKS UP THERE TICK FASTER", bump(t, f(0.43), f(0.47), e5 + 0.05, e5 + 0.25), bg=WHITE, size=40)
    if out > 0:
        # A: the map pin drifts
        mo = eio(prog(t, g(0.47), g(0.54)))
        if mo < 1:
            dx = 1100 * (1 - out) - 1100 * mo
            with p.flat():
                p.rr([100 + dx, 440, 980 + dx, 1100], 30, fill=MAPBG)
                p.rr([140 + dx, 480, 360 + dx, 640], 20, fill=MAPPK)
                p.ell([730 + dx, 900, 950 + dx, 1070], fill=MAPWT)
                for yy in (560, 760, 960):
                    p.line([(100 + dx, yy), (980 + dx, yy + 30)], (188, 194, 182), 26)
                    p.line([(100 + dx, yy), (980 + dx, yy + 30)], MAPRD, 14)
                for xx in (300, 600, 860):
                    p.line([(xx + dx, 440), (xx - 40 + dx, 1100)], (188, 194, 182), 22)
                    p.line([(xx + dx, 440), (xx - 40 + dx, 1100)], MAPRD, 11)
            hx, hy = 330 + dx, 840
            p.ell([hx - 40, hy - 14, hx + 40, hy + 14], outline=GREEN, width=6)
            map_pin(p, hx, hy, 30, col=GREEN)
            dr = eio(prog(t, g(0.16), g(0.44)))
            if dr > 0:
                tx, ty = lerp(hx, 820 + dx, dr), lerp(hy, 580, dr)
                n = 14
                for j in range(n):
                    if j % 2 == 0:
                        p.line([(lerp(hx, tx, j / n), lerp(hy, ty, j / n)), (lerp(hx, tx, (j + 1) / n), lerp(hy, ty, (j + 1) / n))], RED, 6)
                map_pin(p, tx, ty, 34, col=RED)
            pill(p, 600 + dx, 1030, "10 KM OFF, EVERY DAY", prog(t, g(0.33), g(0.37)), bg=RED, fg=WHITE, size=40)
            cross(p, 880 + dx, 500, 40, prog(t, g(0.4), g(0.45)), shake_t=t - g(0.4))
        # B: set the clock slow, then launch
        if mo > 0:
            dx = 1100 * (1 - mo)
            lift = eio(prog(t, g(0.84), g(0.97)))
            cy = 830 - 300 * lift
            if lift > 0:
                for j in range(5):
                    fl = (t * 7 + j) % 1.0
                    p.circle(540 + dx + (j - 2) * 14, cy + 100 + fl * 120 * lift, (18 - fl * 12) * lift, fill=mix(ORANGE, YEL, fl))
            satellite(p, 540 + dx, cy, 1.25)
            slow = eio(prog(t, g(0.72), g(0.8)))
            spd = lerp(3.0, 1.4, slow)
            clock_face(p, 540 + dx, cy - 210 + 0 * lift, 74, (t - a6) * spd, ring=YEL if slow > 0 else EDGE)
            pill(p, 800 + dx, cy - 210, "SET SLOW", prog(t, g(0.72), g(0.76)), bg=YEL, size=36)
            tick(p, 300 + dx, cy - 210, 36, prog(t, g(0.92), g(0.97)))
        pill(p, 540, TOP, "LEFT UNCORRECTED...", bump(t, a6 - 0.1, a6 + 0.2, g(0.47), g(0.5)), bg=WHITE, size=44)
        pill(p, 540, TOP, "SO THEY'RE SET SLOW BEFORE LAUNCH", prog(t, g(0.5), g(0.54)), bg=GREEN, size=36)

# ---------------- scene 5: it only listens ----------------
GRID = [(x, y) for y in (760, 905, 1050) for x in (210, 430, 650, 870)]

@V.scene(7)
def listens(p, t, L):
    a, e = L(7)
    f = lambda x: at(L, 7, x)
    k0 = eback(prog(t, a - 0.3, a + 0.15))
    many = eio(prog(t, f(0.58), f(0.68)))
    lis = prog(t, f(0.38), f(0.44))
    waves(p, 540, 540, t, rmax=lerp(420, 640, many), a0=lerp(55, 25, many), a1=lerp(125, 155, many), k=lis)
    satellite(p, 540, 470, 0.85 * k0)
    s1 = lerp(0.6, 0.0, many)
    if s1 > 0.05:
        phone(p, 540, 900, s1 * k0, pin=lis, t=t)
    ku = bump(t, f(0.05), f(0.12), f(0.36), f(0.4))
    if ku > 0:
        p.arrow((540, 770), (540, lerp(770, 580, eo(ku))), mix(BG2, WHITE, 0.85), width=12, head=34)
        cross(p, 540, 680, 52, prog(t, f(0.18), f(0.24)) * ku, shake_t=t - f(0.18))
    for j, (x, y) in enumerate(GRID):
        kk = eback(prog(t, f(0.6) + j * 0.06, f(0.66) + j * 0.06))
        if kk > 0:
            phone(p, x, y, 0.3 * kk, pin=prog(t, f(0.66) + j * 0.06, f(0.7) + j * 0.06), t=t + j)
    pill(p, 540, TOP, "IT NEVER TALKS BACK", bump(t, a - 0.2, a + 0.1, f(0.36), f(0.39)), bg=WHITE, size=44)
    pill(p, 540, TOP, "IT ONLY LISTENS", bump(t, f(0.39), f(0.43), f(0.6), f(0.63)), bg=YEL, size=46)
    pill(p, 540, TOP, "ANY NUMBER OF USERS", prog(t, f(0.63), f(0.67)), bg=GREEN, size=44)

# ---------------- scene 6: A, B or C ----------------
COLS = (200, 540, 880)
NAMES = (("PHONE", "MAPS"), ("PAPER", "MAP"), ("ASK", "SOMEONE"))

def paper_map(p, cx, cy, t):
    w, h = 220, 190
    xs = [cx - w / 2 + w * k / 4 for k in range(5)]
    for k in range(4):
        off = 10 if k % 2 else -10
        col = MAPBG if k % 2 == 0 else (200, 210, 190)
        p.poly([(xs[k], cy - h / 2 + (0 if k % 2 else 10)), (xs[k + 1], cy - h / 2 + (10 if k % 2 else 0)),
                (xs[k + 1], cy + h / 2 + (10 if k % 2 else 0)), (xs[k], cy + h / 2 + (0 if k % 2 else 10))], col)
    pts = [(cx - 90, cy + 60), (cx - 40, cy + 10), (cx + 10, cy + 40), (cx + 70, cy - 40)]
    for i in range(len(pts) - 1):
        for j in range(4):
            if j % 2 == 0:
                a_, b_ = pts[i], pts[i + 1]
                p.line([(lerp(a_[0], b_[0], j / 4), lerp(a_[1], b_[1], j / 4)), (lerp(a_[0], b_[0], (j + 1) / 4), lerp(a_[1], b_[1], (j + 1) / 4))], RED, 6)
    p.line([(cx + 60, cy - 50), (cx + 80, cy - 30)], RED, 7)
    p.line([(cx + 80, cy - 50), (cx + 60, cy - 30)], RED, 7)

def bubble(p, cx, cy, t):
    p.rr([cx - 100, cy - 80, cx + 100, cy + 60], 40, fill=WHITE)
    p.poly([(cx - 40, cy + 54), (cx - 70, cy + 110), (cx + 4, cy + 54)], WHITE)
    p.text((cx, cy - 8 + math.sin(t * 3) * 4), "?", f2("anton", 100), INK)

@V.scene(8, 13)
def outro(p, t, L):
    a8, _ = L(8); a12, _ = L(12); a13, _ = L(13)
    act = (L(9)[0] - 0.1, L(10)[0] - 0.1, L(11)[0] - 0.1, a12 - 0.1)
    for i, cx in enumerate(COLS):
        k = eo(prog(t, a8 - 0.2 + i * 0.15, a8 + 0.25 + i * 0.15))
        if k <= 0: continue
        yo = lerp(760, 0, k) + math.sin(t * 2.4 + i) * 5
        active = act[i] <= t < act[i + 1]
        p.rr([cx - 150, 440 + yo, cx + 150, 1090 + yo], 30, fill=CARD, outline=YEL if active else SLATE_L, width=8 if active else 3, shadow=True)
        cy = 760 + yo
        if i == 0:
            phone(p, cx, cy, 0.55, pin=1.0, t=t)
        elif i == 1:
            paper_map(p, cx, cy, t)
        else:
            bubble(p, cx, cy, t)
        p.circle(cx, 520 + yo, 44, fill=YEL)
        p.text((cx, 523 + yo), "ABC"[i], f2("anton", 62), INK)
        for j, w in enumerate(NAMES[i]):
            p.text((cx, 985 + j * 54 + yo), w, f2("anton", 48), WHITE)
    pill(p, 540, TOP, "SOMEWHERE NEW: WHAT DO YOU TRUST?", bump(t, a8 - 0.3, a8 - 0.05, a12 - 0.2, a12), bg=WHITE, size=36)
    pill(p, 540, TOP, "COMMENT A, B OR C", bump(t, a12 - 0.1, a12 + 0.2, a13 - 0.1, a13 + 0.1), bg=YEL, size=46)
    fk = prog(t, a13 + 0.05, a13 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a13 + 0.05)

@V.sounds
def cues(L):
    f = lambda i, x: at(L, i, x)
    out = [(0.05, "pop"), (0.6, "ding")]
    out += [(f(1, 0.0), "pop"), (f(1, 0.15), "pop"), (f(1, 0.37), "pop"), (f(1, 0.42), "whoosh"), (f(1, 0.6), "ding"), (f(1, 0.66), "whoosh"), (f(1, 0.86), "pop")]
    out += [(L(2)[0] - 0.2 + i * 0.28, "pop") for i in range(4)]
    out += [(f(2, 0.4), "ding"), (f(2, 0.62), "whoosh"), (f(2, 0.82), "ding")]
    out += [(f(3, 0.4), "whoosh"), (f(3, 0.5), "whoosh"), (f(3, 0.5) + 1.0, "ding"), (f(3, 0.66), "pop")]
    out += [(f(4, 0.4), "pop"), (f(4, 0.5), "ding")]
    out += [(L(5)[0], "pop"), (f(5, 0.15), "pop"), (f(5, 0.53), "boing"), (f(5, 0.7) + 0.8, "ding")]
    out += [(f(6, 0.16), "whoosh"), (f(6, 0.33), "pop"), (f(6, 0.4), "thud"), (f(6, 0.5), "whoosh"), (f(6, 0.72), "pop"), (f(6, 0.84), "whoosh"), (f(6, 0.92), "ding")]
    out += [(f(7, 0.18), "thud"), (f(7, 0.39), "pop"), (f(7, 0.6), "pop"), (f(7, 0.8), "ding")]
    out += [(L(8)[0] - 0.2, "pop"), (L(9)[0], "pop"), (L(10)[0], "pop"), (L(11)[0], "pop"), (L(12)[0], "pop"), (L(13)[0] + 0.1, "pop")]
    return out

if __name__ == "__main__":
    V.main()
