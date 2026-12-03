"""Episode 17 (long): How contactless payment works. Posts 19:00 on 3 Dec 2026.
    python3 -I videos/2026-12-03-contactless/make.py tts | stills ... | render videos/2026-12-03-contactless.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "contactless", episode=17, title="How does *contactless* work?",
    lines=[
        "Your contactless card has no battery.",
        "The card machine powers it. Its magnetic field reaches into a coil of wire hidden inside your card, and that's enough to wake up the chip.",
        "No battery means nothing to charge, and nothing to go flat.",
        "But it only works within about four centimetres, which is why you have to tap so close.",
        "Inside that space, the field flips back and forth over thirteen million times a second.",
        "So how does the card answer? It switches a tiny load on and off. The reader feels those flickers in its own field, and reads them as data.",
        "And it never says the same thing twice. For every payment, the chip makes a brand new, one-time code.",
        "So if someone recorded your tap, they couldn't just replay it to pay again.",
        "With Apple Pay or Google Wallet, your phone doesn't even hold your full card number. It pays with a stand-in number instead.",
        "And the whole conversation is designed to finish in under half a second.",
        "What's the oddest thing you've ever paid for with a tap? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Your *contactless* card has *no battery*.",
        "The *card machine* powers it. Its *magnetic field* reaches into a *coil* of wire hidden inside your card, and that's enough to *wake up* the chip.",
        "No battery means nothing to *charge*, and nothing to go *flat*.",
        "But it only works within about *4 cm*, which is why you have to tap so *close*.",
        "Inside that space, the field *flips* back and forth over *13 million* times a second.",
        "So how does the card *answer*? It switches a tiny *load* on and off. The reader feels those *flickers* in its own field, and reads them as *data*.",
        "And it never says the same thing *twice*. For every payment, the chip makes a brand new, *one-time code*.",
        "So if someone *recorded* your tap, they couldn't just *replay* it to pay again.",
        "With *Apple Pay* or *Google Wallet*, your phone doesn't even hold your full *card number*. It pays with a *stand-in* number instead.",
        "And the whole conversation is designed to finish in under *half a second*.",
        "What's the *oddest* thing you've ever paid for with a *tap*? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)


# ---------------- palette ----------------
CARD, CARD_X = (46, 96, 190), (20, 36, 66)
COPPER = (222, 140, 70)
GOLD, GOLD_D, GOLD_L = (226, 184, 92), (160, 120, 46), (255, 238, 160)
TERM, TERM_K = (56, 64, 80), (82, 94, 116)
SCREEN = (16, 26, 40)
DIAL = (26, 38, 58)
TOP = 372

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

def at(L, i, f):
    a, e = L(i)
    return a + (e - a) * f

def dashed(p, x0, y0, x1, y1, col, w=4, dash=22, gap=14):
    ln = math.dist((x0, y0), (x1, y1))
    d = 0.0
    while d < ln:
        a, b = d / ln, min(1.0, (d + dash) / ln)
        p.line([(lerp(x0, x1, a), lerp(y0, y1, a)), (lerp(x0, x1, b), lerp(y0, y1, b))], col, w)
        d += dash + gap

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
    """On-screen follow ask by the 10-second mark."""
    k = bump(t, t0, t0 + 0.3, t1 - 0.25, t1)
    pill(p, 575, y, "FOLLOW FOR MORE EVERYDAY GENIUS", k, bg=WHITE, size=36)
    plus_button(p, 112, y, k, t, t0)

def waves_sym(p, cx, cy, s, col, w):
    """The four curved lines of the contactless mark."""
    for k in range(4):
        r = (10 + 11 * k) * s
        p.arc([cx - r, cy - r, cx + r, cy + r], -42, 42, col, w)

def card(p, x0, y0, w, t, xray=0.0, glow=0.0, chip_on=0.0, number="•••• •••• •••• 4821"):
    """A bank card seen face on. xray shows the coil inside; glow lights the coil; chip_on lights the chip."""
    if w < 6: return
    s = w / 560
    h = w * 0.63
    x1, y1 = x0 + w, y0 + h
    body = mix(CARD, CARD_X, xray * 0.85)
    p.rr([x0, y0, x1, y1], 30 * s, fill=body, shadow=True)
    with p.flat():
        if xray < 1:
            p.poly([(x0 + w * 0.56, y0 + 2), (x0 + w * 0.74, y0 + 2), (x0 + w * 0.46, y1 - 2), (x0 + w * 0.28, y1 - 2)],
                   mix(mix(CARD, WHITE, 0.09), body, xray))
        cw, ch = 92 * s, 70 * s
        cx0, cy0 = x0 + 74 * s, y0 + h * 0.36
        if xray > 0:
            col = mix(mix(body, COPPER, xray), YEL, glow)
            for m in (22, 36, 50):
                p.rr([x0 + m * s, y0 + m * s, x1 - m * s, y1 - m * s], (30 - m * 0.3) * s, outline=col, width=max(2, 5 * s))
            p.line([(x0 + 50 * s, cy0 + 20 * s), (cx0, cy0 + 20 * s)], col, max(2, 5 * s))
            p.line([(x0 + 50 * s, cy0 + ch - 20 * s), (cx0, cy0 + ch - 20 * s)], col, max(2, 5 * s))
            if glow > 0.05:
                m = 36 * s
                path = [(x0 + m, y0 + m), (x1 - m, y0 + m), (x1 - m, y1 - m), (x0 + m, y1 - m), (x0 + m, y0 + m)]
                for k in range(12):
                    x, y = path_point(path, t * 0.35 + k / 12)
                    p.circle(x, y, 7 * s * glow, fill=YEL)
        if chip_on > 0:
            p.circle(cx0 + cw / 2, cy0 + ch / 2, (70 + 10 * math.sin(t * 6)) * s * chip_on, fill=mix(body, YEL, 0.35 * chip_on))
        p.rr([cx0, cy0, cx0 + cw, cy0 + ch], 12 * s, fill=mix(GOLD, GOLD_L, chip_on))
        lc = mix(GOLD_D, YEL, chip_on * 0.4)
        p.line([(cx0, cy0 + ch / 3), (cx0 + cw, cy0 + ch / 3)], lc, max(1, 3 * s))
        p.line([(cx0, cy0 + 2 * ch / 3), (cx0 + cw, cy0 + 2 * ch / 3)], lc, max(1, 3 * s))
        p.line([(cx0 + cw / 2, cy0), (cx0 + cw / 2, cy0 + ch)], lc, max(1, 3 * s))
        waves_sym(p, x1 - 120 * s, y0 + 78 * s, s, mix(WHITE, MUTED, xray * 0.6), max(2, 6 * s))
        if number and s > 0.4 and xray < 0.3:
            p.text((x0 + 44 * s, y1 - 58 * s), number, f2("dm", int(36 * s)), mix(WHITE, MUTED, xray * 0.6), anchor="lm")
    return (cx0 + cw / 2, cy0 + ch / 2)

def terminal(p, cx, top, w, h, t, screen="", scol=WHITE, sbg=SCREEN, tsize=None):
    """A card machine seen face on: screen on top, keypad below."""
    x0, x1, y1 = cx - w / 2, cx + w / 2, top + h
    p.rr([x0, top, x1, y1], 36, fill=TERM, shadow=True)
    with p.flat():
        sx0, sy0, sx1, sy1 = x0 + 24, top + 24, x1 - 24, top + 24 + h * 0.38
        p.rr([sx0, sy0, sx1, sy1], 14, fill=sbg)
        waves_sym(p, sx1 - 34, sy0 + 30, 0.55, mix(sbg, WHITE, 0.5), 3)
        if screen:
            p.text(((sx0 + sx1) / 2, (sy0 + sy1) / 2 + 6), screen, f2("anton", tsize or int(h * 0.1)), scol)
        ky0 = sy1 + 22
        kw = (w - 48 - 2 * 14) / 3
        kh = (y1 - 24 - ky0 - 2 * 12) / 3
        for r in range(3):
            for c in range(3):
                kx = x0 + 24 + c * (kw + 14)
                ky = ky0 + r * (kh + 12)
                p.rr([kx, ky, kx + kw, ky + kh], 8, fill=GREEN if (r, c) == (2, 2) else TERM_K)

def rings(p, t, cx, cy, k, rmax=520, n=4, col=BLUE, a0=195, a1=345):
    """The reader's field spreading out (arcs)."""
    if k <= 0: return
    for j in range(n):
        u = (t * 0.6 + j / n) % 1.0
        r = 50 + rmax * u
        p.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, mix(BG2, col, k * (1 - u) ** 0.7), 9)

def battery(p, cx, cy, w, h, level, col, bolt=False):
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 18, outline=WHITE, width=8)
    p.rr([cx + w / 2 + 2, cy - h * 0.2, cx + w / 2 + 20, cy + h * 0.2], 6, fill=WHITE)
    if level > 0.02:
        with p.flat():
            p.rr([cx - w / 2 + 14, cy - h / 2 + 14, cx - w / 2 + 14 + (w - 28) * level, cy + h / 2 - 14], 8, fill=col)
    if bolt:
        sc = h / 130
        pts = [(10, -50), (-26, 6), (-2, 6), (-12, 50), (26, -8), (2, -8)]
        p.poly([(cx + x * sc, cy + y * sc) for x, y in pts], YEL)

# ---------------- scene 1: no battery; the reader powers it ----------------
@V.scene(0, 2)
def power(p, t, L):
    a1, e1 = L(1); a2, e2 = L(2)
    f = lambda x: at(L, 1, x)
    g = lambda x: at(L, 2, x)
    kt = eo(prog(t, a1 - 0.3, a1 + 0.4))
    ty = lerp(1420, 870, kt)
    kr = prog(t, a1 + 0.1, a1 + 0.7)
    rings(p, t, 540, ty, kr, rmax=470)
    # the battery that isn't there (hook)
    kb = 1 - prog(t, a1 - 0.3, a1 + 0.2)
    if kb > 0:
        by = 980 + 520 * (1 - kb)
        battery(p, 540, by, 280, 140, 0, RED)
        cross(p, 540, by, 96, prog(t, 0.3, 0.6), shake_t=t - 0.3)
    if kt > 0:
        terminal(p, 540, ty, 380, 280, t, screen="TAP")
    # the card
    kc = eback(prog(t, 0.0, 0.35))
    bob = 6 * math.sin(t * 2.2)
    w = 560 * kc
    xray = eio(prog(t, f(0.33), f(0.45)))
    glow = prog(t, f(0.5), f(0.6))
    chip_on = eback(prog(t, f(0.84), f(0.94)))
    chip = card(p, 540 - w / 2, 600 - w * 0.63 / 2 + bob, w, t, xray=xray, glow=glow, chip_on=chip_on)
    pill(p, 560, 640 + bob, "HIDDEN COIL", bump(t, f(0.45), f(0.5), f(0.8), f(0.84)), bg=YEL, size=40)
    if chip and chip_on > 0:
        for j in range(4):
            ang = t * 1.5 + j * math.pi / 2
            sparkle(p, chip[0] + 92 * math.cos(ang), chip[1] + 70 * math.sin(ang), 16 * chip_on * (0.7 + 0.3 * math.sin(t * 7 + j)), fill=YEL)
    pill(p, 600, 640 + bob, "CHIP AWAKE", bump(t, f(0.88), f(0.93), e2 + 0.2, e2 + 0.4), bg=GREEN, size=40)
    # line 2: nothing to charge, nothing to go flat
    k2 = prog(t, a2 - 0.2, a2 + 0.2)
    if k2 > 0:
        battery(p, 200, 1000, 180, 96, 0.55, GREEN, bolt=True)
        cross(p, 200, 1000, 64, prog(t, g(0.4), g(0.5)), shake_t=t - g(0.4))
        p.text((200, 1098), "CHARGE", f2("anton", int(44 * k2) + 1), WHITE)
        battery(p, 868, 1000, 180, 96, 0.08, RED)
        cross(p, 868, 1000, 64, prog(t, g(0.82), g(0.92)), shake_t=t - g(0.82))
        p.text((878, 1098), "GO FLAT", f2("anton", int(44 * k2) + 1), WHITE)
    pill(p, 540, TOP, "NO BATTERY", bump(t, -1.0, 0.0, a1 - 0.15, a1 + 0.05), bg=RED, fg=WHITE, size=50)
    pill(p, 540, TOP, "THE READER POWERS IT", bump(t, a1 - 0.05, a1 + 0.25, f(0.56) - 0.2, f(0.56)), bg=YEL, size=42)
    follow_badge(p, t, f(0.58), a2 + 0.6)
    pill(p, 540, TOP, "NOTHING TO CHARGE OR GO FLAT", prog(t, a2 + 0.65, a2 + 0.95), bg=WHITE, size=38)

# ---------------- scene 2: about 4 cm; 13 million flips a second ----------------
PAD, BAND = 980, 750

@V.scene(3, 4)
def reach(p, t, L):
    a3, e3 = L(3); a4, e4 = L(4)
    f = lambda x: at(L, 3, x)
    g = lambda x: at(L, 4, x)
    k0 = eo(prog(t, a3 - 0.3, a3 + 0.2))
    dy = 520 * (1 - k0)
    # the 4 cm zone
    kz = prog(t, f(0.12), f(0.3))
    if kz > 0:
        p.rect([300, BAND, 780, PAD], fill=(255, 210, 63, int(34 * kz)))
        dashed(p, 300, BAND, lerp(300, 780, eo(kz)), BAND, YEL, 5)
        ka = eo(kz)
        p.arrow((240, lerp(865, BAND + 4, ka)), (240, BAND + 4), YEL, width=8, head=24)
        p.arrow((240, lerp(865, PAD - 4, ka)), (240, PAD - 4), YEL, width=8, head=24)
        p.text((150, 866), "4 cm", f2("anton", int(64 * ka) + 1), YEL)
    # field loops above the pad
    kf = prog(t, a3, a3 + 0.5)
    for j, r in enumerate((60, 120, 180, 230, 300, 370, 440)):
        strong = r <= PAD - BAND
        c = mix(BG2, BLUE, kf * (0.95 if strong else 0.28) * (0.7 + 0.3 * math.sin(t * 4 - j)))
        p.arc([540 - r * 1.3, PAD - r + dy, 540 + r * 1.3, PAD + r + dy], 180, 360, c, 6)
    # the card machine, side on
    p.rr([330, PAD + dy, 750, 1140 + dy], 30, fill=TERM, shadow=True)
    with p.flat():
        p.rr([380, PAD - 8 + dy, 700, PAD + 8 + dy], 8, fill=mix(TERM_K, BLUE, 0.5 + 0.5 * pulse(t, 0.9) * kf))
    # the card, side on: too far, then close enough
    cy = lerp(520, 868, eio(prog(t, f(0.38), f(0.56))))
    inz = prog(t, f(0.54), f(0.6))
    with p.flat():
        p.rr([330, cy - 10, 750, cy + 10], 10, fill=CARD)
        p.rr([380, cy - 20, 456, cy - 8], 4, fill=mix(GOLD, GOLD_L, inz))
    if inz > 0:
        for j in range(3):
            sparkle(p, 418 + (j - 1) * 46, cy - 44 - 8 * math.sin(t * 6 + j), 14 * inz, fill=YEL)
    cross(p, 860, 520, 34, bump(t, f(0.14), f(0.2), f(0.38), f(0.44)), shake_t=t - f(0.14))
    pill(p, 860, 600, "TOO FAR", bump(t, f(0.16), f(0.22), f(0.38), f(0.44)), bg=RED, fg=WHITE, size=34)
    tick(p, 870, cy, 32, bump(t, f(0.58), f(0.64), e4 - 0.2, e4))
    pill(p, 540, 620, "CLOSE ENOUGH: IT WAKES UP", bump(t, f(0.6), f(0.66), a4 - 0.1, a4 + 0.15), bg=GREEN, size=40)
    # line 4: the field flips back and forth
    kw = prog(t, a4 - 0.1, a4 + 0.4)
    if kw > 0:
        amp = 30 * kw
        pts = [(x, 926 + amp * math.sin(x / 16 - t * 22)) for x in range(340, 742, 5)]
        p.line(pts, YEL, 6)
        big_number(p, t, g(0.32), 13, cx=540, cy=560, size=140, start=0, dur=1.3, fill=YEL, fmt="{} MILLION+")
        pill(p, 540, 680, "FLIPS EVERY SECOND", prog(t, g(0.5), g(0.6)), bg=WHITE, size=38)
    pill(p, 540, TOP, "ONLY WORKS WITHIN ABOUT 4 CM", bump(t, a3 - 0.25, a3 + 0.05, a4 - 0.2, a4), bg=WHITE, size=40)
    pill(p, 540, TOP, "THE FIELD FLIPS BACK AND FORTH", prog(t, a4, a4 + 0.3), bg=YEL, size=38)

# ---------------- scene 3: the card answers by load modulation ----------------
BITS = [1, 0, 1, 1, 0, 0, 1, 0, 1, 1]
BIT = 0.5

def bit_state(t, t0):
    """Load on (1) or off (0) at time t, with short ramps."""
    i = int(math.floor((t - t0) / BIT))
    if i < 0 or i >= len(BITS): return 0.0
    u = (t - t0) / BIT - i
    cur = BITS[i]
    prev = BITS[i - 1] if i > 0 else 0
    return lerp(prev, cur, clamp(u / 0.15))

@V.scene(5)
def answer(p, t, L):
    a, e = L(5)
    f = lambda x: at(L, 5, x)
    k0 = eo(prog(t, a - 0.3, a + 0.2))
    dl, dr = -420 * (1 - k0), 420 * (1 - k0)
    T0 = f(0.24)
    st = bit_state(t, T0)
    done = [b for i, b in enumerate(BITS) if t > T0 + (i + 1) * BIT]
    # reader on the left
    scr = "".join(str(b) for b in done)
    terminal(p, 210 + dl, 540, 270, 420, t, screen=scr, scol=YEL, tsize=34)
    # the field between them
    amp = 62 * (1 - 0.55 * st)
    pts = [(x + dl * 0.3, 660 + amp * math.sin(x / 15 - t * 18)) for x in range(360, 690, 5)]
    p.line(pts, mix(BLUE, YEL, st), 8)
    # the card on the right
    card(p, 700 + dr, 560, 280, t, xray=1.0, glow=0.35 + 0.65 * st, chip_on=1.0, number="")
    # the switch
    sx, sy = 840 + dr, 820
    on = st > 0.5
    p.rr([sx - 80, sy - 36, sx + 80, sy + 36], 36, fill=mix(SLATE_L, GREEN, st))
    p.circle(lerp(sx - 44, sx + 44, st), sy, 28, fill=WHITE)
    pill(p, sx, sy + 80, "LOAD ON" if on else "LOAD OFF", prog(t, f(0.2), f(0.26)), bg=GREEN if on else WHITE, size=32)
    # the bits, as the reader reads them
    for i, b in enumerate(BITS):
        kb = eback(prog(t, T0 + (i + 1) * BIT, T0 + (i + 1) * BIT + 0.2))
        if kb > 0:
            x = 150 + i * 86
            p.rr([x - 34, 1060, x + 34, 1130], 14, fill=mix(BG2, YEL if b else WHITE, 0.25))
            p.text((x, 1098), str(b), f2("anton", int(56 * kb) + 1), YEL if b else WHITE)
    pill(p, 540, TOP, "HOW DOES THE CARD ANSWER?", bump(t, a - 0.25, a + 0.05, f(0.2), f(0.24)), bg=WHITE, size=40)
    pill(p, 540, TOP, "IT SWITCHES A TINY LOAD", bump(t, f(0.24), f(0.28), f(0.48), f(0.52)), bg=YEL, size=42)
    pill(p, 540, TOP, "THE READER FEELS THE FLICKERS", bump(t, f(0.52), f(0.56), f(0.78), f(0.82)), bg=WHITE, size=38)
    pill(p, 540, TOP, "AND READS THEM AS DATA", prog(t, f(0.82), f(0.86)), bg=GREEN, size=42)

# ---------------- scene 4: a new one-time code every payment; replay fails ----------------
CODES = ["A7F3 91C2", "4B0E 7D15", "E92C 3A68"]

@V.scene(6, 7)
def codes(p, t, L):
    a6, e6 = L(6); a7, e7 = L(7)
    f = lambda x: at(L, 6, x)
    g = lambda x: at(L, 7, x)
    k0 = eo(prog(t, a6 - 0.3, a6 + 0.2))
    ry = 700 + 520 * (1 - k0)
    taps = [f(0.44), f(0.62), f(0.8)]
    # reader screen
    scr, sbg, scol = "TAP", SCREEN, WHITE
    for tp in taps:
        if tp <= t < tp + 0.7: scr, scol = "APPROVED", GREEN
    rx = 0.0
    rec_go = eio(prog(t, g(0.52), g(0.72)))
    declined = prog(t, g(0.72), g(0.76))
    if declined > 0:
        scr, scol, sbg = "DECLINED", WHITE, mix(SCREEN, RED, 0.85)
    terminal(p, 270, ry, 300, 410, t, screen=scr, scol=scol, sbg=sbg, tsize=40)
    # the card tapping
    d = 0.0
    for tp in taps:
        d = max(d, math.sin(math.pi * prog(t, tp - 0.25, tp + 0.25)))
    out = eio(prog(t, a7 - 0.1, a7 + 0.4))
    cyy = 430 + 130 * d - 700 * out
    card(p, 120, cyy, 300, t, chip_on=d, number="")
    # the codes
    fade = 1 - prog(t, a7 - 0.1, a7 + 0.2)
    for i, (tp, code) in enumerate(zip(taps, CODES)):
        k = prog(t, tp, tp + 0.25) * fade
        if k > 0:
            pill(p, 720, 540 + i * 116, code, k, bg=WHITE, size=40)
            tick(p, 925, 540 + i * 116, 26, prog(t, tp + 0.15, tp + 0.4) * fade)
    if fade > 0:
        pill(p, 720, 450, "NEW CODE EACH TIME", prog(t, taps[1] + 0.1, taps[1] + 0.3) * fade, bg=YEL, size=32)
    # line 7: someone records the tap, then tries to replay it
    kr = eback(prog(t, a7 - 0.1, a7 + 0.3))
    if kr > 0:
        bx = lerp(790, 590, rec_go)
        by = 930
        bw, bh = 300 * kr, 160 * kr
        p.rr([bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2], 30 * kr, fill=DARK, outline=MUTED, width=4, shadow=True)
        p.circle(bx - 80 * kr, by, 22 * kr * (0.8 + 0.2 * pulse(t, 0.6)), fill=RED)
        p.text((bx + 30 * kr, by + 4), "REC", f2("anton", int(64 * kr) + 1), WHITE)
        # the copied code flies from the reader into the recorder
        kc = eio(prog(t, g(0.18), g(0.4)))
        if kc > 0:
            cx = lerp(270, bx, kc)
            cy = lerp(ry + 100, by - 130, kc)
            pill(p, cx, cy, CODES[2], 1.0, bg=WHITE, size=36)
        if rec_go > 0 and declined <= 0:
            p.arrow((bx - 160, by), (lerp(bx - 160, 440, rec_go), by), YEL, width=10, head=28)
        cross(p, 270, 560, 70, declined, shake_t=t - g(0.72))
    pill(p, 540, TOP, "NEVER THE SAME THING TWICE", bump(t, a6 - 0.25, a6 + 0.05, f(0.4), f(0.44)), bg=WHITE, size=40)
    pill(p, 540, TOP, "A NEW ONE-TIME CODE EVERY PAYMENT", bump(t, f(0.44), f(0.48), a7 - 0.2, a7), bg=YEL, size=34)
    pill(p, 540, TOP, "RECORD A TAP, REPLAY IT?", bump(t, a7, a7 + 0.3, g(0.7), g(0.74)), bg=WHITE, size=40)
    pill(p, 540, TOP, "REJECTED: CODE ALREADY USED", prog(t, g(0.74), g(0.78)), bg=RED, fg=WHITE, size=38)

# ---------------- scene 5: phones pay with a stand-in number ----------------
def phone(p, x0, y0, x1, y1):
    p.rr([x0, y0, x1, y1], 54, fill=DARK, outline=EDGE, width=6, shadow=True)
    with p.flat():
        p.rr([x0 + 18, y0 + 18, x1 - 18, y1 - 18], 40, fill=SCREEN)
        cx = (x0 + x1) / 2
        p.rr([cx - 50, y0 + 34, cx + 50, y0 + 58], 12, fill=DARK)

@V.scene(8)
def wallet(p, t, L):
    a, e = L(8)
    f = lambda x: at(L, 8, x)
    k0 = eo(prog(t, a - 0.3, a + 0.25))
    dl, dr = -520 * (1 - k0), 520 * (1 - k0)
    # the real card
    card(p, 64 + dl, 640, 420, t)
    pill(p, 274 + dl, 580, "YOUR REAL NUMBER", prog(t, a + 0.1, a + 0.4), bg=WHITE, size=34)
    # the phone
    X0, Y0, X1, Y1 = 600 + dr, 440, 900 + dr, 1100
    phone(p, X0, Y0, X1, Y1)
    cxp = (X0 + X1) / 2
    with p.flat():
        p.rr([X0 + 40, 560, X1 - 40, 720], 18, fill=CARD)
        p.rr([X0 + 62, 610, X0 + 112, 650], 8, fill=GOLD)
        waves_sym(p, X1 - 90, 600, 0.6, WHITE, 3)
    # the real number tries to go in, and isn't there
    kg = eio(prog(t, f(0.22), f(0.42)))
    gone = prog(t, f(0.5), f(0.62))
    if kg > 0 and gone < 1:
        gx, gy = lerp(274, cxp, kg), lerp(860, 830, kg)
        col = mix(WHITE, MUTED, gone)
        p.text((gx, gy), "•••• 4821", f2("anton", 48), col)
    cross(p, cxp, 830, 56, bump(t, f(0.44), f(0.5), f(0.6), f(0.64)), shake_t=t - f(0.44))
    # the stand-in number scrambles in
    ks = prog(t, f(0.64), f(0.66))
    if ks > 0:
        settle = f(0.82)
        if t < settle:
            n = int(t * 14)
            digits = "".join(str((n * 7 + k * 3 + (n // 3) * k) % 10) for k in range(4))
        else:
            digits = "7302"
        p.text((cxp, 830), "•••• " + digits, f2("anton", 48), YEL if t >= settle else WHITE)
        pill(p, cxp, 930, "STAND-IN", prog(t, settle, settle + 0.25), bg=YEL, size=34)
        tick(p, cxp, 1020, 32, prog(t, settle + 0.1, settle + 0.35))
    pill(p, 540, TOP, "YOUR PHONE: NO FULL CARD NUMBER", bump(t, a - 0.25, a + 0.05, f(0.6), f(0.64)), bg=WHITE, size=36)
    pill(p, 540, TOP, "IT PAYS WITH A STAND-IN", prog(t, f(0.64), f(0.68)), bg=YEL, size=42)

# ---------------- scene 6: under half a second ----------------
STEPS = [("POWER UP", 300, 1010), ("HELLO", 780, 1010), ("ONE-TIME CODE", 300, 1094), ("APPROVED", 780, 1094)]

@V.scene(9)
def stopwatch(p, t, L):
    a, e = L(9)
    f = lambda x: at(L, 9, x)
    k0 = eback(prog(t, a - 0.3, a + 0.2))
    cx, cy, R = 540, 690, 230 * k0
    if R < 4: return
    p.rr([cx - 30 * k0, cy - R - 46 * k0, cx + 30 * k0, cy - R + 4], 8, fill=EDGE)
    p.circle(cx, cy, R + 14 * k0, fill=EDGE)
    with p.flat():
        p.circle(cx, cy, R, fill=DIAL)
        hk = eio(prog(t, f(0.12), f(0.72)))
        ang = -90 + 172 * hk
        if hk > 0.01:
            pts = [(cx, cy)] + [(cx + (R - 6) * math.cos(math.radians(a_)), cy + (R - 6) * math.sin(math.radians(a_)))
                                for a_ in np.linspace(-90, ang, 40)]
            p.poly(pts, mix(DIAL, YEL, 0.3))
        for k in range(20):
            aa = math.radians(-90 + k * 18)
            r0 = R - (34 if k % 5 == 0 else 20) * k0
            p.line([(cx + r0 * math.cos(aa), cy + r0 * math.sin(aa)), (cx + (R - 6) * math.cos(aa), cy + (R - 6) * math.sin(aa))], MUTED, 4)
        # the half-second mark
        dashed(p, cx, cy + 40 * k0, cx, cy + R - 4, RED, 6, 14, 10)
        p.text((cx, cy + R + 50 * k0), "0.5 s", f2("anton", int(46 * k0) + 1), RED)
        rad = math.radians(ang)
        p.line([(cx, cy), (cx + (R - 40) * math.cos(rad), cy + (R - 40) * math.sin(rad))], YEL, 10)
        p.circle(cx, cy, 20 * k0, fill=YEL)
    for i, (s, x, y) in enumerate(STEPS):
        ts = f(0.12 + 0.15 * (i + 1))
        pill(p, x, y, s, prog(t, ts, ts + 0.2), bg=GREEN if s == "APPROVED" else WHITE, size=34)
    pill(p, 540, TOP, "UNDER HALF A SECOND", prog(t, a - 0.2, a + 0.1), bg=YEL, size=44)

# ---------------- scene 7: comment ask, follow ----------------
def comment_bubble(p, cx, cy, k, t):
    if k <= 0: return
    sc = eback(clamp(k))
    w, h = 300 * sc, 170 * sc
    p.rr([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40 * sc, fill=WHITE, shadow=True)
    p.poly([(cx - w * 0.25, cy + h / 2 - 4), (cx - w * 0.38, cy + h / 2 + 50 * sc), (cx - w * 0.05, cy + h / 2 - 4)], WHITE)
    for i in range(3):
        jy = -12 * max(0.0, math.sin(t * 7 - i * 0.9)) * sc
        p.circle(cx + (i - 1) * 64 * sc, cy + jy, 18 * sc, fill=INK)

@V.scene(10, 11)
def outro(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11)
    n = lambda x: at(L, 10, x)
    k0 = eo(prog(t, a10 - 0.3, a10 + 0.2))
    dl = -520 * (1 - k0)
    rings(p, t, 260 + dl, 790, prog(t, a10, a10 + 0.5), rmax=300)
    terminal(p, 260 + dl, 790, 280, 340, t, screen="TAP")
    d = abs(math.sin(t * 2.4)) ** 3
    card(p, 120 + dl, 470 + 90 * d, 280, t, chip_on=d, number="")
    for j, (qx, qy) in enumerate(((520, 500), (500, 760), (540, 1040))):
        kq = eback(prog(t, a10 + 0.2 + j * 0.2, a10 + 0.6 + j * 0.2))
        if kq > 0:
            p.text((qx, qy + 12 * math.sin(t * 3 + j)), "?", f2("anton", int(110 * kq) + 1), YEL)
    comment_bubble(p, 790, 640, prog(t, n(0.55), n(0.68)), t)
    pill(p, 790, 840, "TELL ME BELOW", prog(t, n(0.6), n(0.72)), bg=YEL, size=38)
    pill(p, 540, TOP, "ODDEST THING YOU'VE TAPPED FOR?", bump(t, a10 - 0.3, a10 - 0.05, a11 - 0.15, a11 + 0.05), bg=WHITE, size=36)
    fk = prog(t, a11 + 0.05, a11 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a11 + 0.05)

@V.sounds
def cues(L):
    f = lambda i, x: at(L, i, x)
    out = [(0.05, "pop"), (0.3, "thud"), (L(1)[0], "whoosh"), (f(1, 0.45), "pop"), (f(1, 0.5), "ding"), (f(1, 0.86), "ding"),
           (f(1, 0.58), "pop"), (f(2, 0.4), "thud"), (f(2, 0.82), "thud")]
    out += [(f(3, 0.14), "thud"), (f(3, 0.38), "whoosh"), (f(3, 0.58), "ding"), (f(4, 0.32), "pop"), (f(4, 0.5), "pop")]
    t0 = f(5, 0.24)
    out += [(f(5, 0.2), "pop")] + [(t0 + (i + 1) * BIT, "pop") for i in range(len(BITS))] + [(f(5, 0.82), "ding")]
    out += [(f(6, x), "pop") for x in (0.44, 0.62, 0.8)] + [(f(6, 0.46), "ding")]
    out += [(L(7)[0], "pop"), (f(7, 0.18), "whoosh"), (f(7, 0.52), "whoosh"), (f(7, 0.72), "thud")]
    out += [(f(8, 0.22), "whoosh"), (f(8, 0.44), "thud"), (f(8, 0.82), "ding")]
    out += [(f(9, 0.12 + 0.15 * (i + 1)), "pop") for i in range(4)] + [(f(9, 0.72), "ding")]
    out += [(L(10)[0] + 0.2, "pop"), (f(10, 0.55), "pop"), (f(10, 0.6), "pop"), (L(11)[0] + 0.1, "pop")]
    return out

if __name__ == "__main__":
    V.main()
