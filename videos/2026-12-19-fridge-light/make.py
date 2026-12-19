"""Episode 47 (long): How does your fridge light know the door is shut? Posts 19:00 on 19 Dec 2026.
    python3 -I videos/2026-12-19-fridge-light/make.py tts | stills ... | render videos/2026-12-19-fridge-light.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "fridge-light", episode=47, title="How does your *fridge light* know?", music="pluck",
    lines=[
        "Your fridge door is pressing a button right now.",
        "It's this little spring-loaded button in the frame. Shut the door, it gets pushed in, and the light goes off.",
        "Open the door, and the spring pops it back out, so the light comes on.",
        "Try it. With the door open, press the button with your finger, and the light goes out.",
        "And it does more than the light. On many fridges, it also stops the fan while the door's open.",
        "It's how lots of fridges know to beep when you leave the door open.",
        "If it sticks, the light can stay on in the dark, and the fridge can get too warm.",
        "The idea's old. A fridge patent filed in nineteen thirty-five used a spring button that the door pressed.",
        "Lots of newer fridges have no button at all. There's a magnet in the door, and a sensor in the frame that feels it.",
        "Fridge maker Meela warns that a gadget left on top can confuse it with its magnetic field, so the light won't come on.",
        "Does your fridge have the button, or a hidden magnet? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "Your fridge door is pressing a *button* right now.",
        "It's this little *spring-loaded* button in the *frame*. Shut the door, it gets *pushed in*, and the light goes *off*.",
        "Open the door, and the *spring* pops it back *out*, so the light comes *on*.",
        "*Try* it. With the door open, press the button with your *finger*, and the light goes *out*.",
        "And it does more than the light. On many fridges, it also stops the *fan* while the door's open.",
        "It's how lots of fridges know to *beep* when you leave the door *open*.",
        "If it *sticks*, the light can stay on in the *dark*, and the fridge can get too *warm*.",
        "The idea's *old*. A fridge *patent* filed in *1935* used a spring button that the door pressed.",
        "Lots of newer fridges have *no button* at all. There's a *magnet* in the door, and a *sensor* in the frame that feels it.",
        "Fridge maker *Miele* warns that a *gadget* left on top can confuse it with its *magnetic field*, so the light won't come on.",
        "Does your fridge have the *button*, or a hidden *magnet*? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)


# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(47)
    if kind == "click":                     # switch click
        n = int(0.06 * sr); tt = np.arange(n) / sr
        noise = rng.standard_normal(n)
        hi = noise - np.convolve(noise, np.ones(4) / 4, "same")
        return 0.6 * hi * np.exp(-tt * 120)
    if kind == "shut":                      # soft fridge-door thump
        n = int(0.22 * sr); tt = np.arange(n) / sr
        f = 95 * np.exp(-tt * 10) + 50
        body = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 22)
        noise = rng.standard_normal(n) * np.exp(-tt * 60) * 0.15
        return 0.8 * body + noise
    if kind == "beep":
        n = int(0.16 * sr); tt = np.arange(n) / sr
        env = np.minimum(1, tt / 0.005) * np.minimum(1, (0.16 - tt) / 0.02)
        return 0.28 * np.sin(2 * np.pi * 2400 * tt) * env
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
FR_BODY = (236, 240, 245)
FR_FRAME = (212, 220, 230)
FR_LINER = (222, 230, 238)
IN_ON, IN_OFF = (204, 224, 242), (26, 34, 48)
GLOW = (255, 238, 178)
SHELF = (150, 186, 214)
CAVITY = (52, 62, 80)
STEEL, STEEL_D = (156, 166, 182), (110, 120, 136)
SPRING_C = (176, 186, 200)
COPPER = (214, 128, 64)
GASKET = (70, 76, 88)
WIRE = (60, 66, 78)
SKIN, SKIN_D = (240, 196, 158), (206, 156, 118)
NAIL = (250, 226, 214)
MAG_N, MAG_S = (236, 76, 84), (84, 136, 236)
CREAM, CREAM_D = (242, 232, 206), (196, 182, 150)
CHROME = (200, 208, 218)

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

def ring(p, cx, cy, r, k, t, col=YEL, w=8):
    """Pulsing highlight ring."""
    if k <= 0: return
    rr_ = r * eback(clamp(k)) * (1 + 0.06 * math.sin(t * 7))
    p.circle(cx, cy, rr_, outline=col, width=w)

def zigzag_h(x0, x1, y, amp, n):
    pts = [(x0, y)]
    for i in range(1, 2 * n):
        pts.append((x0 + (x1 - x0) * i / (2 * n), y + (amp if i % 2 else -amp)))
    pts.append((x1, y))
    return pts

def glow(p, cx, cy, r, k, base=BG2, col=GLOW):
    if k <= 0.01: return
    with p.flat():
        for f, a in ((1.0, 0.22), (0.72, 0.38), (0.48, 0.6)):
            p.circle(cx, cy, r * f, fill=mix(base, col, a * k))

# ---------------- early asks (comment + follow), top slot ----------------
TOP = 372
ASK = (4.0, 8.0)
FOLLOW = (8.75, 12.6)
QTEXT = "BUTTON OR MAGNET? CHECK YOUR FRIDGE"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 118, TOP, kq, t, sc0=0.34)
        pill(p, 588, TOP, QTEXT, kq, bg=WHITE, size=30)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- fridge, front view ----------------
def dimc(c, light, k=0.78):
    return mix(mix(c, IN_OFF, k), c, light)

def contents(p, box, light, t):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    s = w / 380.0
    shelves = [y0 + h * 0.36, y0 + h * 0.68]
    for sy in shelves:
        p.rr([x0 + 6, sy, x1 - 6, sy + 10 * s], 4, fill=dimc(SHELF, light))
    # top shelf: milk bottle, jar, apples
    sy = shelves[0]
    bx = x0 + w * 0.16
    p.rr([bx - 30 * s, sy - 150 * s, bx + 30 * s, sy], 14 * s, fill=dimc((246, 246, 244), light))
    p.rr([bx - 18 * s, sy - 176 * s, bx + 18 * s, sy - 146 * s], 6 * s, fill=dimc((70, 140, 230), light))
    jx = x0 + w * 0.42
    p.rr([jx - 40 * s, sy - 100 * s, jx + 40 * s, sy], 14 * s, fill=dimc((250, 200, 70), light))
    p.rr([jx - 44 * s, sy - 118 * s, jx + 44 * s, sy - 96 * s], 6 * s, fill=dimc((220, 70, 70), light))
    for i, ax in enumerate((0.66, 0.8)):
        p.circle(x0 + w * ax, sy - 34 * s, 33 * s, fill=dimc((96, 196, 96) if i else (226, 74, 70), light))
    # middle shelf: cheese, eggs, bottle
    sy = shelves[1]
    cx = x0 + w * 0.22
    p.poly([(cx - 64 * s, sy), (cx + 64 * s, sy), (cx + 64 * s, sy - 62 * s)], dimc((252, 214, 92), light))
    for i in range(3):
        ex = x0 + w * (0.5 + 0.1 * i)
        p.ell([ex - 22 * s, sy - 58 * s, ex + 22 * s, sy], fill=dimc((246, 232, 212), light))
    gx = x0 + w * 0.86
    p.rr([gx - 22 * s, sy - 150 * s, gx + 22 * s, sy], 10 * s, fill=dimc((70, 170, 120), light))
    # bottom drawer
    p.rr([x0 + 10, shelves[1] + 40 * s, x1 - 10, y1 - 10], 14, fill=dimc((182, 210, 232), light))
    p.rr([x0 + w * 0.4, shelves[1] + 58 * s, x0 + w * 0.6, shelves[1] + 72 * s], 6, fill=dimc((140, 170, 196), light))

def fridge_front(p, cx, top, w, h, theta, light, t, btn=None, old=False):
    """Front view, door hinged on the right. theta: door angle in degrees (0 = shut, ~125 = wide open).
    btn: (pressed 0..1, highlight 0..1). Returns the button centre."""
    Lx, Rx, By = cx - w / 2, cx + w / 2, top + h
    body = CREAM if old else FR_BODY
    rad = 70 if old else 34
    if old:
        for lx in (Lx + 40, Rx - 70):
            p.rr([lx, By - 10, lx + 30, By + 40], 8, fill=STEEL_D)
    p.rr([Lx, top, Rx, By], rad, fill=body, shadow=True)
    f = 36
    inner = [Lx + f, top + f, Rx - f, By - f]
    col = mix(IN_OFF, IN_ON, light)
    with p.flat():
        p.rr(inner, 20, fill=col)
        if light > 0.02:
            gx, gy = cx, inner[1] + 8
            for f2_, a in ((1.0, 0.25), (0.66, 0.45), (0.36, 0.75)):
                rw, rh = (inner[2] - inner[0]) * 0.45 * f2_, 150 * f2_
                p.ell([gx - rw, gy - rh * 0.3, gx + rw, gy + rh], fill=mix(col, GLOW, a * light))
    contents(p, [inner[0], inner[1] + (inner[3] - inner[1]) * 0.05, inner[2], inner[3]], light, t)
    lamp = mix((90, 98, 110), (255, 250, 226), light)
    p.rr([cx - 46, inner[1], cx + 46, inner[1] + 18], 8, fill=lamp)
    bx, by = Lx + f / 2, top + 150 * h / 660
    if btn is not None:
        pr, hl = btn
        bh = 46 * h / 660
        p.rr([bx - 12, by - bh / 2, bx + 12, by + bh / 2], 7, fill=mix(WHITE, (150, 158, 170), pr), outline=(110, 118, 130), width=3)
        ring(p, bx, by, 46, hl, t)
    # door
    th = math.radians(theta)
    c, s_ = math.cos(th), math.sin(th)
    xe = Rx - w * c
    d = 30 * s_
    U = lambda u, v: (Rx + (xe - Rx) * u, lerp(top - d * u, By + d * u, v))
    if theta < 0.5:
        p.rr([Lx, top, Rx, By], rad, fill=body, outline=EDGE if not old else CREAM_D, width=4)
        hx = Lx + 48
        if old:
            p.rr([hx - 14, top + h * 0.38, hx + 70, top + h * 0.38 + 34], 14, fill=CHROME, outline=STEEL_D, width=3)
        else:
            p.rr([hx - 10, top + h * 0.16, hx + 10, top + h * 0.5], 10, fill=STEEL, outline=STEEL_D, width=3)
    elif c > 0:
        pts = [U(0, 0), U(1, 0), U(1, 1), U(0, 1)]
        p.poly(pts, fill=body, outline=EDGE)
        a0, a1 = U(0.88, 0.16), U(0.88, 0.5)
        p.line([a0, a1], STEEL_D, 22 * max(0.3, c))
    else:
        cc = -c
        pts = [U(0, 0), U(1, 0), U(1, 1), U(0, 1)]
        p.poly(pts, fill=CREAM_D if old else (200, 208, 220))
        q = [U(0.08, 0.04), U(0.92, 0.04), U(0.92, 0.96), U(0.08, 0.96)]
        p.poly(q, fill=mix(CREAM if old else FR_LINER, IN_OFF, 0.25 * (1 - light)))
        if not old:
            for v in (0.3, 0.55, 0.8):
                bins = [U(0.12, v - 0.02), U(0.88, v - 0.02), U(0.88, v + 0.05), U(0.12, v + 0.05)]
                for k_, (u0, u1, colb) in enumerate(((0.2, 0.36, (240, 240, 236)), (0.45, 0.6, (230, 90, 80)), (0.66, 0.8, (90, 170, 230)))):
                    top_v = v - 0.02 - (0.12 if k_ != 1 else 0.08)
                    bt = [U(u0, top_v), U(u1, top_v), U(u1, v), U(u0, v)]
                    p.poly(bt, fill=dimc(colb, light, 0.5))
                p.poly(bins, fill=mix((176, 204, 228), IN_OFF, 0.3 * (1 - light)))
    return bx, by

# ---------------- cross-section (scene 2 and 6) ----------------
FY0, FY1 = 600, 1120            # frame / door top and bottom
PY = 730                        # plunger centre line
FACE = 400                      # frame face x

def frame_block(p, cavity=True):
    p.rr([60, FY0, FACE, FY1], 26, fill=FR_BODY, shadow=True)
    with p.flat():
        p.rect([84, FY0 + 22, FACE - 22, FY1 - 22], fill=(238, 226, 178))         # insulation foam
        for i in range(9):
            yy = FY0 + 50 + i * 54
            p.line([(96, yy), (FACE - 34, yy + 26)], (226, 210, 156), 4)
        p.rect([FACE - 22, FY0, FACE, FY1], fill=FR_FRAME)                       # front skin
    if cavity:
        p.rr([150, PY - 70, FACE + 2, PY + 70], 10, fill=CAVITY)
    p.text((230, FY1 - 50), "FRAME", f2("dm", 34), (150, 138, 98))

def door_block(p, xd, magnet=False, hl=0.0, t=0.0):
    p.rr([xd, FY0, xd + 220, FY1], 24, fill=FR_BODY, shadow=True)
    with p.flat():
        p.rect([xd, FY0 + 18, xd + 18, FY1 - 18], fill=FR_LINER)
        for y0 in (FY0 + 10, FY1 - 60):
            p.rr([xd - 8, y0, xd + 16, y0 + 50], 10, fill=GASKET)
    if magnet:
        mx = xd + 30
        p.rect([mx, PY - 26, mx + 60, PY + 26], fill=MAG_N)
        p.rect([mx + 60, PY - 26, mx + 120, PY + 26], fill=MAG_S)
        p.text((mx + 30, PY + 2), "N", f2("dm", 32), WHITE)
        p.text((mx + 90, PY + 2), "S", f2("dm", 32), WHITE)
        ring(p, mx + 60, PY, 90, hl, t)
    p.text((xd + 120, FY1 - 50), "DOOR", f2("dm", 34), (150, 160, 176))

def bulb(p, cx, cy, light, base=BG2):
    glow(p, cx, cy, 100, light, base=base)
    p.circle(cx, cy, 44, fill=mix((120, 130, 146), (255, 238, 170), light))
    if light > 0.1:
        p.circle(cx - 12, cy - 12, 12, fill=mix((150, 160, 176), (255, 255, 236), light))
    p.rr([cx - 20, cy + 36, cx + 20, cy + 66], 6, fill=STEEL, outline=STEEL_D, width=3)

def light_pill(p, x, y, light, k):
    if k <= 0: return
    pill(p, x, y, "LIGHT ON" if light > 0.5 else "LIGHT OFF", k, bg=YEL if light > 0.5 else (70, 80, 98), fg=INK if light > 0.5 else WHITE, size=36)

# ---------------- scene 1: the hook ----------------
def s1_theta(t):
    th = 122.0
    th = lerp(th, 0.0, eio(prog(t, 0.45, 1.0)))
    th = lerp(th, 122.0, eio(prog(t, 2.05, 2.55)))
    return th

@V.scene(0)
def hook(p, t, L):
    th = s1_theta(t)
    light = clamp(th / 12.0)
    kin = eback(prog(t, 0.0, 0.3))
    s = lerp(0.9, 1.0, kin)
    cx, top, w, h = 430, 470, 440 * s, 640 * s
    pressed = clamp(1 - th / 6.0)
    bx, by = fridge_front(p, cx, top, w, h, th, light, t, btn=(pressed, 1.0 if th > 40 else 0.0))
    if th < 40:
        # the door hides the button: mark the spot
        k = prog(t, 1.0, 1.2) * (1 - prog(t, 2.05, 2.2))
        if k > 0:
            for i in range(12):
                a0 = i * 30 + t * 60
                p.arc([bx - 46, by - 46, bx + 46, by + 46], a0, a0 + 16, YEL, 8)
    k1 = bump(t, 0.05, 0.3, 0.45, 0.6)
    pill(p, 720, by - 40, "THIS BUTTON", k1, size=40)
    arrow_to(p, (600, by - 40), (bx + 52, by - 6), k1)
    k2 = bump(t, 1.0, 1.25, 2.0, 2.15)
    pill(p, 720, by - 40, "PRESSED IN", k2, bg=RED, fg=WHITE, size=40)
    arrow_to(p, (600, by - 40), (bx + 52, by - 6), k2, col=RED)
    k3 = prog(t, 2.5, 2.75)
    pill(p, 840, 1080, "LIGHT ON", k3, size=40)

# ---------------- scene 2: inside the switch ----------------
def s2_xd(t):
    xd = 760.0
    xd = lerp(xd, 400.0, eio(prog(t, WT(1, 8), WT(1, 13) + 0.15)))
    xd = lerp(xd, 760.0, eio(prog(t, WT(2, 0), WT(2, 2) + 0.4)))
    return xd

LOOP = [(311, 660), (311, 630), (250, 630), (250, 576), (250, 510), (206, 510), (100, 510), (100, 860), (311, 860), (311, 800)]

@V.scene(1, 2)
def switch_scene(p, t, L):
    a1, _ = L(1)
    xd = s2_xd(t)
    tip = clamp(xd, FACE, FACE + 70)
    press = (FACE + 70 - tip) / 70.0
    light = clamp(1 - (press - 0.12) / 0.12)
    kin = eback(prog(t, a1 - 0.3, a1 + 0.1))
    frame_block(p)
    # wires + bulb
    p.line(LOOP[:5], WIRE, 10)
    p.line(LOOP[5:], WIRE, 10)
    bulb(p, 250, 510, light)
    p.circle(100, 690, 34, fill=(40, 48, 64), outline=YEL, width=4)
    p.poly([(106, 664), (88, 694), (102, 694), (94, 718), (114, 684), (100, 684)], YEL)
    if light > 0.5:
        flow_dots(p, LOOP, t - a1, speed=0.5, n=10, r=9, fill=YEL)
    # contacts
    p.rect([296, PY - 70, 326, PY - 48], fill=BRASS)
    p.rect([296, PY + 48, 326, PY + 70], fill=BRASS)
    # plunger, spring, bridge
    back = tip - 170
    hl_spring = bump(t, WT(1, 3) - 0.1, WT(1, 3) + 0.2, WT(1, 5), WT(1, 6)) + bump(t, WT(2, 5) - 0.1, WT(2, 5) + 0.2, WT(2, 10), WT(2, 11))
    p.line(zigzag_h(154, back - 6, PY, 30, 6), mix(SPRING_C, YEL, hl_spring), 8)
    p.rect([back - 6, PY - 50, back + 14, PY + 50], fill=COPPER)
    hl_btn = bump(t, WT(1, 4) - 0.1, WT(1, 4) + 0.2, WT(1, 8), WT(1, 8) + 0.3)
    p.rr([back, PY - 28, tip, PY + 28], 14, fill=mix(WHITE, YEL, hl_btn), outline=(120, 128, 140), width=3)
    door_block(p, xd)
    # labels
    kb = bump(t, WT(1, 3) - 0.1, WT(1, 3) + 0.2, WT(1, 8), WT(1, 8) + 0.25)
    pill(p, 640, 990, "SPRING-LOADED BUTTON", kb, size=38)
    arrow_to(p, (560, 950), (tip + 12, PY + 34), kb)
    kf = bump(t, WT(1, 7) - 0.1, WT(1, 7) + 0.2, WT(1, 8) + 0.2, WT(1, 8) + 0.45)
    pill(p, 230, 1010, "IN THE FRAME", kf, bg=WHITE, size=34)
    kp = bump(t, WT(1, 13) - 0.05, WT(1, 13) + 0.25, WT(2, 0), WT(2, 0) + 0.25)
    pill(p, 600, 1080, "PUSHED IN", kp, bg=RED, fg=WHITE, size=40)
    ks = bump(t, WT(2, 5) - 0.1, WT(2, 5) + 0.2, WT(2, 10), WT(2, 10) + 0.3)
    pill(p, 230, 900, "SPRING PUSHES IT OUT", ks, size=34)
    kl = max(bump(t, WT(1, 17) - 0.1, WT(1, 17) + 0.2, WT(2, 0) + 0.4, WT(2, 0) + 0.6),
             prog(t, WT(2, 12) - 0.1, WT(2, 12) + 0.2))
    light_pill(p, 520, 470, light, kl)
    # bridge gap marker
    if press > 0.5 and t < WT(2, 0) + 0.5:
        kg = prog(t, WT(1, 15), WT(1, 15) + 0.3) * (1 - prog(t, WT(2, 0), WT(2, 0) + 0.3))
        cross(p, 311, PY - 96, 22, kg)
    early_asks(p, t)

# ---------------- scene 3: try it ----------------
def finger(p, tip, k, t):
    """Cartoon pointing finger coming from the lower left; tip = (x, y)."""
    if k <= 0: return
    dx, dy = -0.5, 0.86
    off = 260 * (1 - eo(clamp(k)))
    tx, ty = tip[0] + dx * off, tip[1] + dy * off
    bx, by = tx + dx * 190, ty + dy * 190
    p.line([(tx, ty), (bx, by)], SKIN_D, 58)
    p.line([(tx, ty), (bx, by)], SKIN, 46)
    p.circle(tx, ty, 23, fill=SKIN)
    nx, ny = tx + dx * 26, ty + dy * 26
    p.circle(nx, ny, 13, fill=NAIL)
    hx, hy = bx + dx * 40, by + dy * 40
    p.rr([hx - 80, hy - 70, hx + 70, hy + 80], 46, fill=SKIN)
    for i in range(3):
        p.line([(hx - 40 + i * 30, hy - 50), (hx - 52 + i * 30, hy + 10)], SKIN_D, 5)

@V.scene(3)
def try_it(p, t, L):
    a, e = L(3)
    tin = WT(3, 6) - 0.3
    tpress = WT(3, 10)
    trel = e + 0.05
    k = prog(t, tin, tin + 0.5)
    push = prog(t, tpress - 0.15, tpress) * (1 - prog(t, trel, trel + 0.15))
    light = 1 - clamp(push / 0.5)
    bx, by = fridge_front(p, 520, 450, 440, 660, 124, light, t, btn=(push, bump(t, WT(3, 8) - 0.2, WT(3, 8) + 0.1, tpress, tpress + 0.2)))
    finger(p, (bx + 8 + 6 * (1 - push), by + 6), k, t)
    pill(p, 520, 400, "TRY IT", prog(t, a - 0.2, a + 0.1) * (1 - prog(t, WT(3, 6), WT(3, 6) + 0.2)), size=48)
    ko = prog(t, WT(3, 14) - 0.2, WT(3, 14) + 0.1)
    if push > 0.5:
        pill(p, 520, 400, "LIGHT OUT!", ko, bg=RED, fg=WHITE, size=48)

# ---------------- scene 4: what else the switch does ----------------
HUB = (520, 700)
BULB_P, FAN_P, BEEP_P = (850, 470), (850, 730), (850, 990)

def s4_theta(t):
    th = 0.0
    th = lerp(th, 115.0, eio(prog(t, WT(4, 10), WT(4, 11) + 0.2)))
    th = lerp(th, 0.0, eio(prog(t, V.L(4)[1] - 0.3, V.L(4)[1] + 0.2)))
    th = lerp(th, 115.0, eio(prog(t, WT(5, 7), WT(5, 8) + 0.2)))
    th = lerp(th, 0.0, eio(prog(t, V.L(5)[1] + 0.05, V.L(5)[1] + 0.45)))
    return th

def fan_on(t):
    """Fan runs when the door is shut (except while the switch is stuck)."""
    stuck = t >= WT(6, 2)
    return 0.0 if (s4_theta(t) > 3 or stuck) else 1.0

def fan_angle(t, t0):
    ang, sp, dt = 0.0, 1.0, 1 / 60
    tt = t0
    while tt < t:
        target = fan_on(tt)
        sp += (target - sp) * min(1, dt * 3.0)
        ang += sp * 720 * dt
        tt += dt
    return ang, sp

def fan_icon(p, cx, cy, ang, sp):
    p.circle(cx, cy, 92, fill=(48, 58, 76), outline=STEEL, width=6)
    for i in range(4):
        a = math.radians(ang + i * 90)
        a2 = a + math.radians(40)
        p.poly([(cx, cy), (cx + 76 * math.cos(a), cy + 76 * math.sin(a)), (cx + 70 * math.cos(a2), cy + 70 * math.sin(a2))], mix((150, 200, 240), WHITE, 0.2))
    p.circle(cx, cy, 16, fill=STEEL_D)

def beeper(p, cx, cy, on, t):
    p.rr([cx - 70, cy - 40, cx - 20, cy + 40], 8, fill=STEEL)
    p.poly([(cx - 20, cy - 40), (cx + 30, cy - 80), (cx + 30, cy + 80), (cx - 20, cy + 40)], STEEL_D)
    if on > 0:
        for i in range(3):
            u = ((t * 2.2 + i / 3) % 1.0)
            r = 40 + 70 * u
            p.arc([cx + 30 - r, cy - r, cx + 30 + r, cy + r], -40, 40, mix(YEL, BG2, u), int(10 * (1 - u)) + 2)

def thermometer(p, cx, cy, level, k):
    if k <= 0: return
    s = eback(clamp(k))
    p.rr([cx - 22 * s, cy - 150 * s, cx + 22 * s, cy + 40 * s], 22 * s, fill=WHITE)
    p.circle(cx, cy + 60 * s, 44 * s, fill=WHITE)
    col = mix(BLUE, RED, level)
    p.circle(cx, cy + 60 * s, 32 * s, fill=col)
    hh = lerp(30, 170, level) * s
    p.rr([cx - 11 * s, cy + 40 * s - hh, cx + 11 * s, cy + 50 * s], 10 * s, fill=col)

@V.scene(4, 6)
def does_more(p, t, L):
    a4, _ = L(4)
    th = s4_theta(t)
    stuck = t >= WT(6, 2)
    light = 1.0 if stuck else clamp(th / 10.0)
    ang, sp = fan_angle(t, a4 - 0.3)
    # mini fridge
    bx, by = fridge_front(p, 210, 520, 200, 340, th, light, t, btn=(clamp(1 - th / 6.0), 0.0))
    # wires
    k_f = prog(t, WT(4, 14) - 0.2, WT(4, 14) + 0.2)
    k_b = prog(t, WT(5, 7) - 0.2, WT(5, 7) + 0.2)
    p.line([(bx, by), (bx, 470), (HUB[0], 470), (HUB[0], HUB[1] - 80)], WIRE, 9)
    p.line([(HUB[0] + 80, HUB[1]), (700, HUB[1]), (700, BULB_P[1]), (BULB_P[0] - 60, BULB_P[1])], WIRE, 9)
    if k_f > 0:
        p.line([(700, HUB[1]), (lerp(700, FAN_P[0] - 100, eo(k_f)), FAN_P[1])], WIRE, 9)
    if k_b > 0:
        p.line([(700, HUB[1]), (700, lerp(HUB[1], BEEP_P[1], eo(k_b))), (lerp(700, BEEP_P[0] - 80, eo(k_b)), BEEP_P[1])], WIRE, 9)
    # hub
    hub_col = RED if stuck else YEL
    p.circle(HUB[0], HUB[1], 84, fill=(36, 46, 64), outline=hub_col, width=8)
    pr = 0.0 if stuck else clamp(1 - th / 6.0)
    p.rr([HUB[0] - 50, HUB[1] - 14, HUB[0] + 20 - 26 * pr, HUB[1] + 14], 10, fill=WHITE)
    p.line(zigzag_h(HUB[0] - 66, HUB[0] - 50, HUB[1], 10, 2), SPRING_C, 5)
    p.text((HUB[0], HUB[1] + 118), "DOOR SWITCH", f2("dm", 34), WHITE)
    if stuck:
        ks = prog(t, WT(6, 2) - 0.1, WT(6, 2) + 0.2)
        pill(p, HUB[0], HUB[1] - 130, "STUCK", ks, bg=RED, fg=WHITE, size=40)
    # outputs
    bulb(p, BULB_P[0], BULB_P[1], light)
    if k_f > 0:
        s = eback(k_f)
        if s > 0.05:
            fan_icon(p, FAN_P[0], FAN_P[1], ang, sp)
        kfs = bump(t, WT(4, 12) - 0.1, WT(4, 12) + 0.2, V.L(4)[1] - 0.1, V.L(4)[1] + 0.2)
        if th > 3 and not stuck:
            pill(p, FAN_P[0] - 20, FAN_P[1] + 116, "FAN STOPS", max(kfs, 0.0) if kfs > 0 else prog(t, WT(4, 14), WT(4, 14) + 0.2) * (th > 3), bg=RED, fg=WHITE, size=36)
    beeping = 0.0
    if k_b > 0 and not stuck:
        tb = WT(5, 13) - 0.2
        beeping = 1.0 if (tb <= t < V.L(5)[1] + 0.1) else 0.0
        beeper(p, BEEP_P[0], BEEP_P[1], beeping, t)
        # timer ring while the door stays open
        if th > 3:
            u = prog(t, WT(5, 8), tb)
            p.arc([BEEP_P[0] - 98, BEEP_P[1] - 98, BEEP_P[0] + 98, BEEP_P[1] + 98], -90, -90 + 360 * u, YEL, 8)
        pill(p, BEEP_P[0] - 40, BEEP_P[1] + 140, "BEEP! BEEP!", beeping * prog(t, tb, tb + 0.2), size=40)
    if stuck:
        kt = prog(t, WT(6, 3), WT(6, 3) + 0.3)
        lvl = prog(t, WT(6, 11), WT(6, 17) + 0.3)
        thermometer(p, BEEP_P[0], BEEP_P[1] - 20, lvl, kt)
        pill(p, BEEP_P[0] - 40, BEEP_P[1] + 150, "TOO WARM", prog(t, WT(6, 17) - 0.1, WT(6, 17) + 0.2), bg=RED, fg=WHITE, size=40)
        kd = prog(t, WT(6, 7) - 0.1, WT(6, 7) + 0.2)
        pill(p, 220, 960, "DOOR SHUT", kd, bg=WHITE, size=34)
        pill(p, BULB_P[0] - 40, BULB_P[1] + 120, "STILL ON", kd, size=36)

# ---------------- scene 5: 1935 ----------------
def s5_theta(t):
    th = 0.0
    th = lerp(th, 118.0, eio(prog(t, WT(7, 9), WT(7, 10) + 0.2)))
    th = lerp(th, 0.0, eio(prog(t, WT(7, 14), WT(7, 16) + 0.1)))
    return th

@V.scene(7)
def patent(p, t, L):
    a, e = L(7)
    big_number(p, t, a - 0.1, 1935, cx=540, cy=470, size=190, start=2026, dur=1.4)
    th = s5_theta(t)
    light = clamp(th / 10.0)
    kh = bump(t, WT(7, 11) - 0.2, WT(7, 11) + 0.1, WT(7, 14) + 0.3, WT(7, 15))
    bx, by = fridge_front(p, 450, 640, 380, 470, th, light, t, btn=(clamp(1 - th / 6.0), kh), old=True)
    kp = prog(t, WT(7, 5) - 0.1, WT(7, 5) + 0.2)
    pill(p, 540, 608, "PATENT FILED", kp * (1 - prog(t, WT(7, 9) - 0.2, WT(7, 9))), bg=WHITE, size=38)
    pill(p, 330, 598, "SPRING BUTTON", kh, size=38)
    if kh > 0: arrow_to(p, (290, 626), (bx + 2, by - 34), kh)

# ---------------- scene 6: the magnet version ----------------
def s6_xd(t):
    xd = 760.0
    xd = lerp(xd, 420.0, eio(prog(t, WT(8, 21), WT(8, 23) + 0.3)))
    xd = lerp(xd, 760.0, eio(prog(t, WT(9, 17), WT(9, 19))))
    return xd

SENSOR = (368, PY)
GADGET_X = 230

def field_lines(p, src, dst, k, t, col=(255, 120, 200)):
    if k <= 0: return
    for i, bow in enumerate((-110, -60, 60, 110)):
        pts = []
        for j in range(25):
            u = j / 24
            x = lerp(src[0], dst[0], u)
            y = lerp(src[1], dst[1], u) + bow * math.sin(math.pi * u)
            pts.append((x, y))
        n = max(2, int(len(pts) * clamp(k)))
        p.line(pts[:n], mix(BG2, col, 0.55 + 0.35 * pulse(t + i * 0.2, 1.0)), 5)

@V.scene(8, 9)
def magnet_scene(p, t, L):
    a8, _ = L(8)
    xd = s6_xd(t)
    door_mag = clamp((560 - xd) / 120.0)          # field reaches the sensor as the door closes
    tg = WT(9, 6)
    gad = eo(prog(t, tg - 0.1, tg + 0.35))
    gad_field = prog(t, WT(9, 15) - 0.4, WT(9, 15) + 0.4)
    trig = max(door_mag, gad_field)
    light = clamp(1 - trig * 1.6)
    frame_block(p, cavity=False)
    # wire from the sensor up to the lamp
    p.line([(SENSOR[0] - 20, SENSOR[1]), (300, SENSOR[1]), (300, 556), (840, 556), (840, 536)], WIRE, 9)
    bulb(p, 840, 470, light)
    # sensor chip
    p.rr([SENSOR[0] - 34, SENSOR[1] - 30, SENSOR[0] + 30, SENSOR[1] + 30], 8, fill=mix(INK, (255, 120, 200), 0.6 * trig))
    for i in range(3):
        yy = SENSOR[1] - 18 + i * 18
        p.line([(SENSOR[0] - 46, yy), (SENSOR[0] - 34, yy)], STEEL, 4)
    # where the button used to be
    knb = bump(t, WT(8, 5) - 0.2, WT(8, 5) + 0.1, WT(8, 9), WT(8, 9) + 0.3)
    if knb > 0:
        p.rr([FACE - 2, PY - 100 - 28, FACE + 68, PY - 100 + 28], 14, fill=WHITE)
        cross(p, FACE + 33, PY - 100, 46, knb, shake_t=t - WT(8, 5))
        pill(p, 640, PY - 100, "NO BUTTON", knb, bg=RED, fg=WHITE, size=40)
    km = bump(t, WT(8, 11) - 0.2, WT(8, 11) + 0.1, WT(8, 17) - 0.2, WT(8, 17))
    door_block(p, xd, magnet=True, hl=km, t=t)
    pill(p, 640, 1060, "MAGNET IN THE DOOR", km, size=36)
    ksn = bump(t, WT(8, 17) - 0.2, WT(8, 17) + 0.1, WT(8, 23) + 0.4, WT(8, 23) + 0.7)
    ring(p, SENSOR[0], SENSOR[1], 60, ksn, t)
    pill(p, 230, 1000, "SENSOR", ksn, size=38)
    field_lines(p, (xd + 30, PY), (SENSOR[0] + 30, PY), door_mag, t)
    # the gadget on top
    if gad > 0:
        gy = lerp(FY0 - 380, FY0, gad)
        p.rr([GADGET_X - 90, gy - 140, GADGET_X + 90, gy], 20, fill=(54, 60, 74), outline=STEEL, width=4)
        p.circle(GADGET_X, gy - 70, 48, fill=(30, 34, 44), outline=STEEL_D, width=4)
        p.circle(GADGET_X, gy - 70, 18, fill=STEEL_D)
        field_lines(p, (GADGET_X + 60, gy - 40), (SENSOR[0], SENSOR[1] - 26), gad_field, t)
    kw = bump(t, WT(9, 2) - 0.2, WT(9, 2) + 0.1, WT(9, 16), WT(9, 16) + 0.3)
    pill(p, 560, 420, "MIELE'S WARNING", kw, bg=WHITE, size=40)
    kg = bump(t, tg - 0.1, tg + 0.2, WT(9, 15) - 0.3, WT(9, 15))
    pill(p, 560, 500, "GADGET ON TOP", kg, size=36)
    kx = prog(t, WT(9, 19) - 0.1, WT(9, 19) + 0.2)
    if kx > 0:
        pill(p, 540, 420, "LIGHT WON'T COME ON", kx, bg=RED, fg=WHITE, size=40)
        p.text((900, 600 + 6 * math.sin(t * 8)), "?", f2("anton", int(90 * eback(kx))), YEL)

# ---------------- scene 7: outro ----------------
def card(p, cx, cy, k, label):
    if k <= 0: return
    s = eback(clamp(k))
    p.rr([cx - 190 * s, cy - 200 * s, cx + 190 * s, cy + 200 * s], 36 * s, fill=(36, 48, 70), outline=YEL, width=6)
    p.text((cx, cy + 150 * s), label, f2("anton", int(60 * s)), WHITE)

@V.scene(10, 11)
def outro(p, t, L):
    a10, _ = L(10)
    a11, e11 = L(11)
    kb = prog(t, WT(10, 5) - 0.25, WT(10, 5) + 0.05)
    km = prog(t, WT(10, 9) - 0.25, WT(10, 9) + 0.05)
    dy = -lerp(0, 120, eio(prog(t, a11 - 0.2, a11 + 0.3)))
    card(p, 300, 720 + dy, kb, "BUTTON")
    card(p, 780, 720 + dy, km, "MAGNET")
    if kb > 0.6:
        pr = 0.5 + 0.5 * math.sin(t * 5)
        tip = 300 + 60 - 40 * pr
        y = 660 + dy
        p.rr([170, y - 70, 250, y + 70], 10, fill=FR_FRAME)
        p.line(zigzag_h(186, tip - 130, y, 16, 4), SPRING_C, 6)
        p.rr([tip - 130, y - 22, tip, y + 22], 12, fill=WHITE)
        p.rr([tip + 10 + 30 * (1 - pr) * 0, y - 90, tip + 40, y + 90], 10, fill=FR_LINER)
    if km > 0.6:
        y = 660 + dy
        p.rect([700, y - 30, 780, y + 30], fill=MAG_N)
        p.rect([780, y - 30, 860, y + 30], fill=MAG_S)
        for i, bow in enumerate((-70, -110)):
            pts = [(lerp(700, 860, j / 20), y - 30 + bow * math.sin(math.pi * j / 20) * (0.8 + 0.2 * pulse(t + i * 0.3, 1.0))) for j in range(21)]
            p.line(pts, (255, 120, 200), 5)
    kc = prog(t, WT(10, 10) - 0.2, WT(10, 10) + 0.1) * (1 - prog(t, a11 - 0.3, a11))
    comment_bubble(p, 540, 1040 + dy, kc, t, sc0=0.5)
    pill(p, 540, 460, "TELL ME IN THE COMMENTS", kc, bg=WHITE, size=40)
    fk = prog(t, a11 - 0.1, a11 + 0.2)
    if fk > 0:
        pill(p, 620, 1000, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 240, 1000, fk, t, a11)

@V.sounds
def cues(L):
    out = [(1.0, "shut"), (1.02, "click"), (2.08, "click")]
    out += [(WT(1, 13) + 0.1, "click"), (WT(1, 13) + 0.12, "shut"), (WT(2, 0) + 0.12, "click")]
    out += [(WT(3, 10) - 0.02, "click"), (L(3)[1] + 0.07, "click")]
    out += [(L(4)[1] + 0.15, "shut"), (L(5)[1] + 0.4, "shut")]
    tb = WT(5, 13) - 0.2
    out += [(tb + i * 0.34, "beep") for i in range(4)]
    out += [(WT(7, 16), "shut"), (WT(8, 23) + 0.25, "shut"), (WT(9, 6) + 0.33, "thud")]
    out += [(WT(10, 5) - 0.2, "pop"), (WT(10, 9) - 0.2, "pop"), (L(11)[0], "ding")]
    return out

if __name__ == "__main__":
    V.main()
