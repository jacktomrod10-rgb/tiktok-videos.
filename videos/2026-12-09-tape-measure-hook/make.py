"""Episode 28 (long): Why is the hook on a tape measure loose? Posts 19:00 on 9 Dec 2026.
    python3 -I videos/2026-12-09-tape-measure-hook/make.py tts | stills ... | render videos/2026-12-09-tape-measure-hook.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *

V = Video(
    "tape-measure-hook", episode=28, title="Why is your *tape measure* hook *loose*?",
    lines=[
        "That wobbly hook on your tape measure isn't broken.",
        "It's loose on purpose. It slides by exactly its own thickness.",
        "Hook it over the end of a plank and pull. It slides out, so the measuring starts right where the wood begins.",
        "Now push it against a wall. It slides in, so the hook's own thickness gets counted too.",
        "If the hook were riveted tight, one of those would always be out by its thickness.",
        "That's why the first inch on many tapes is printed short, by exactly the hook's thickness.",
        "The hook hides more tricks. Its little slot grabs a nail or a screw head, so you can measure on your own.",
        "And its jagged edge can scratch a mark when you've lost your pencil.",
        "That number on the case is the case's own length. Measuring inside a window? Read the tape, then add the case.",
        "Even the tape is curved, so it stays stiff when it sticks out, then flattens to roll up inside.",
        "Back in eighteen sixty-eight, Alvin Fellows patented a spring tape measure, the forerunner of the one in your drawer.",
        "Grab your tape measure. Does its hook wiggle? Tell me in the comments.",
        "Follow for more everyday genius.",
    ],
    display=[
        "That *wobbly* hook on your tape measure isn't *broken*.",
        "It's loose on *purpose*. It slides by exactly its own *thickness*.",
        "Hook it over the end of a *plank* and pull. It slides *out*, so the measuring starts right where the *wood* begins.",
        "Now *push* it against a wall. It slides *in*, so the hook's own *thickness* gets counted too.",
        "If the hook were riveted *tight*, one of those would always be *out* by its thickness.",
        "That's why the first *inch* on many tapes is printed *short*, by exactly the hook's thickness.",
        "The hook hides more *tricks*. Its little *slot* grabs a *nail* or a screw head, so you can measure on your own.",
        "And its *jagged* edge can scratch a *mark* when you've lost your *pencil*.",
        "That *number* on the case is the case's own *length*. Measuring inside a window? Read the tape, then *add* the case.",
        "Even the tape is *curved*, so it stays *stiff* when it sticks out, then *flattens* to roll up inside.",
        "Back in *1868*, Alvin *Fellows* patented a *spring* tape measure, the forerunner of the one in your drawer.",
        "Grab your tape measure. Does its hook *wiggle*? Tell me in the *comments*.",
        "Follow for more everyday *genius*.",
    ],
)


from PIL import ImageDraw as _ID, ImageChops as _IC
from studio.kit import _phrase_spans, _phrases

# ---------------- palette ----------------
BLADE, BLADE_D = (255, 204, 54), (190, 146, 24)
STEEL, STEEL_D, STEEL_L = (196, 204, 216), (118, 130, 148), (236, 240, 246)
HOLE = (30, 36, 48)
CASE, CASE_D, GRIP = (255, 140, 66), (200, 96, 40), (38, 42, 52)
WOOD, WOOD_D, WOOD_L = (190, 140, 92), (138, 96, 58), (214, 170, 120)
PANEL, PANEL_D = (28, 40, 64), (20, 28, 44)
GLASS, GLASS_L = (64, 112, 170), (120, 170, 220)
FRAME = (222, 226, 232)
PAPER = (238, 224, 190)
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

def wobble(t, period=0.5):
    v = math.sin(2 * math.pi * t / period)
    return 0.5 + 0.5 * math.tanh(3.5 * v) / math.tanh(3.5)

# ---------------- drawing helpers ----------------
def blade_band(p, x0, x1, yc, h, zero, step, every=4, big=16, nums=None, num_size=40, col=BLADE):
    """Tape blade seen from above: yellow band with ticks counted from `zero`."""
    if x1 - x0 < 1: return
    with p.flat():
        p.rect([x0, yc - h / 2, x1, yc + h / 2], fill=col)
        p.rect([x0, yc + h / 2 - max(2, h * 0.08), x1, yc + h / 2], fill=BLADE_D)
    k0, k1 = math.ceil((x0 - zero) / step), math.floor((x1 - zero) / step)
    for k in range(k0, k1 + 1):
        x = zero + k * step
        ln = h * (0.55 if k % big == 0 else 0.36 if k % every == 0 else 0.2)
        p.line([(x, yc - h / 2), (x, yc - h / 2 + ln)], INK, 3 if h > 40 else 2)
        if nums and k % big == 0 and k > 0:
            lab = nums(k)
            if lab and x + 30 < x1 + 20:
                p.text((x + 26, yc + h * 0.18), lab, f2("anton", num_size), INK)

def hook_top(p, hx, yc, T, rx, slide_T, hx_in=None, tab_w=170, tab_h=150, lip_h=190, rr_=12, edge=None):
    """Hook seen from above. hx = inner face of the lip; the lip is [hx-T, hx].
    Rivets are fixed to the blade at x=rx (where they sit when the hook is pushed in, hx=hx_in);
    slots in the tab let the hook slide out by slide_T."""
    hx_in = hx if hx_in is None else hx_in
    a = rx - hx_in
    p.rr([hx, yc - tab_h / 2, hx + tab_w, yc + tab_h / 2], 16, fill=STEEL)
    for dy in (-tab_h * 0.24, tab_h * 0.24):
        with p.flat():
            p.rr([hx + a - rr_ - 5, yc + dy - rr_ - 5, hx + a + slide_T + rr_ + 5, yc + dy + rr_ + 5], rr_ + 5, fill=HOLE)
            p.circle(rx, yc + dy, rr_ + 2, fill=STEEL_D)
            p.circle(rx, yc + dy, rr_, fill=STEEL_L)
    with p.flat():
        p.rr([hx - T, yc - lip_h / 2, hx, yc + lip_h / 2], 6, fill=STEEL_D)
        p.line([(hx - T + 5, yc - lip_h / 2 + 10), (hx - T + 5, yc + lip_h / 2 - 10)], STEEL_L, 3)
    if edge:
        p.rr([hx - T - 6, yc - lip_h / 2 - 6, hx + 6, yc + lip_h / 2 + 6], 10, outline=edge, width=5)

def tape_side(p, end_x, gap, y, x_to, bh=16, T=22, lip_up=8, lip_down=60, tab_w=80, zero_step=None,
              rivet_col=None, dirn=-1):
    """Side view. Blade top at y, from the blade end (end_x) to x_to. The lip's inner face sits `gap`
    beyond the blade end (gap 0 = pushed in, gap T = pulled out). dirn=-1: hook on the left."""
    s = -dirn
    lip_in = end_x - s * gap
    lip_out = lip_in - s * T
    xa, xb = sorted((end_x, x_to))
    blade_band(p, xa, xb, y + bh / 2, bh, end_x - s * T, zero_step or T, every=4, big=16)
    with p.flat():
        p.rect(sorted_box(lip_in, y - 8, lip_in + s * tab_w, y), fill=STEEL)
        for k in (28, 52):
            p.circle(end_x + s * k, y - 7, 6, fill=rivet_col or STEEL_D)
        p.rect(sorted_box(lip_out, y - lip_up, lip_in, y + lip_down), fill=STEEL_D)
        p.line([(lip_out + s * 3, y - lip_up + 4), (lip_out + s * 3, y + lip_down - 4)], STEEL_L, 2)

def sorted_box(x0, y0, x1, y1):
    return [min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)]

def case_side(p, fx, by, w=220, h=190, dirn=-1, label=None, label_glow=0.0, t=0.0):
    """Tape measure case, side view. dirn=-1: blade leaves to the left at the front (fx)."""
    x0, x1 = (fx, fx + w) if dirn < 0 else (fx - w, fx)
    y0 = by - h
    p.rr([x0, y0, x1, by], min(56, h * 0.3), fill=CASE)
    with p.flat():
        p.rr([x0 + w * 0.14, y0 + h * 0.15, x1 - w * 0.14, by - h * 0.24], h * 0.2, fill=GRIP)
        lx = fx - dirn * w * 0.22
        p.rr([lx - w * 0.09, y0 - h * 0.07, lx + w * 0.09, y0 + h * 0.06], 8, fill=GRIP)
        bx = x1 - 10 if dirn < 0 else x0 + 10
        p.rr([bx - 10, y0 + h * 0.2, bx + 10, by - h * 0.25], 8, fill=CASE_D)
        mx = fx + (6 if dirn < 0 else -6)
        p.rr([mx - 12, by - h * 0.3, mx + 12, by - h * 0.12], 6, fill=GRIP)
    if label:
        cx, cy = (x0 + x1) / 2, y0 + h * 0.15 + (h * 0.61) / 2
        if label_glow > 0:
            u = (t * 1.2) % 1.0
            p.circle(cx, cy, lerp(h * 0.32, h * 0.52, u), outline=mix(GRIP, YEL, label_glow * (1 - u)), width=6)
        p.text((cx, cy), label, f2("anton", int(h * 0.27)), YEL if label_glow > 0 else WHITE)

def case_exit_y(by, h=190):
    return by - h * 0.21

def bracket(p, x0, x1, y, col, k=1.0, legs=1, label=None, size=28, lab_col=None, lw=5):
    if k <= 0: return
    c = (x0 + x1) / 2
    k = eo(clamp(k))
    a, b = c - (c - x0) * k, c + (x1 - c) * k
    d = 16 * legs
    p.line([(a, y + d), (a, y), (b, y), (b, y + d)], col, lw)
    if label and k > 0.6:
        p.text((c, y - 26 * legs), label, f2("dm", size), lab_col or col)

def zero_mark(p, x, y, col, label="0"):
    p.poly([(x - 14, y - 20), (x + 14, y - 20), (x, y)], col)
    p.text((x, y - 42), label, f2("anton", 34), col)

def dashed_v(p, x, y0, y1, col, w=3, dash=16, gap=12):
    y = y0
    while y < y1:
        p.line([(x, y), (x, min(y1, y + dash))], col, w)
        y += dash + gap

def clip_circle(p, cx, cy, r, draw):
    layer = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    q = Pen(layer)
    q.shade = p.shade
    draw(q)
    box = (int((cx - r) * S), int((cy - r) * S), int((cx + r) * S), int((cy + r) * S))
    piece = layer.crop(box)
    m = Image.new("L", piece.size, 0)
    _ID.Draw(m).ellipse([0, 0, piece.size[0] - 1, piece.size[1] - 1], fill=255)
    piece.putalpha(_IC.multiply(piece.getchannel("A"), m))
    p.img.alpha_composite(piece, (box[0], box[1]))

def wood_grain(p, box, t=0.0, col=WOOD_D, n=5):
    x0, y0, x1, y1 = box
    for i in range(n):
        y = y0 + (i + 0.6) * (y1 - y0) / (n + 0.4)
        pts = [(x, y + 4 * math.sin(x / 70 + i * 1.7)) for x in range(int(x0 + 14), int(x1 - 14), 24)]
        if len(pts) > 1: p.line(pts, col, 3)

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
QTEXT = "GRAB YOURS: DOES THE HOOK WIGGLE?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 112, TOP, kq, t, sc0=0.36)
        pill(p, 592, TOP, QTEXT, kq, bg=WHITE, size=32)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: the wobbly hook, magnified ----------------
MC, MR = (540, 650), 230
A_T, A_HXIN, A_YC, A_RX = 34, 470, 650, 470 + 112

def a_slide(t):
    p11 = P(1, 1)
    return lerp(wobble(t), 1.0, eio(prog(t, p11, p11 + 0.45)))

@V.scene(0, 1)
def hook_intro(p, t, L):
    a1, e1 = L(1)
    p11 = P(1, 1)
    s = a_slide(t)
    ann = prog(t, p11 + 0.5, p11 + 0.9)
    # the whole tape measure along the bottom
    by = 1112
    ey = case_exit_y(by, 200)
    end_x = 214
    tape_side(p, end_x, 10 * s, ey - 6, 720, bh=12, T=10, lip_up=6, lip_down=50, tab_w=44)
    case_side(p, 720, by, w=240, h=200)
    # ring round the hook, joined to the magnifier
    with p.flat():
        p.line([(158, 1050), (MC[0] - MR * 0.707, MC[1] + MR * 0.707)], STEEL_D, 4)
        p.line([(248, 1058), (MC[0] - MR * 0.34, MC[1] + MR * 0.94)], STEEL_D, 4)
        p.circle(204, 1088, 52, outline=STEEL_D, width=5)
    # the magnifier
    def inside(q):
        with q.flat():
            q.rect([MC[0] - MR, MC[1] - MR, MC[0] + MR, MC[1] + MR], fill=(24, 34, 54))
        blade_band(q, A_HXIN, MC[0] + MR + 10, A_YC, 120, A_HXIN - A_T, 22, every=4, big=16)
        hx = A_HXIN - A_T * s
        if ann > 0:
            with q.flat():
                q.rr([A_HXIN - A_T, A_YC - 95, A_HXIN, A_YC + 95], 6, outline=mix((24, 34, 54), MUTED, ann), width=4)
        hook_top(q, hx, A_YC, A_T, A_RX, A_T, hx_in=A_HXIN, tab_w=170, tab_h=150, lip_h=190)
        if ann > 0:
            with q.flat():
                q.rect([A_HXIN - A_T + 3, A_YC - 60, A_HXIN - 3, A_YC + 60], fill=mix((24, 34, 54), YEL, ann))
            bracket(q, A_HXIN - A_T, A_HXIN, A_YC - 122, YEL, ann, legs=1, label="GAP", size=30)
            bracket(q, A_HXIN - 2 * A_T, A_HXIN - A_T, A_YC + 122, YEL, ann, legs=-1, label="HOOK", size=30)
    clip_circle(p, MC[0], MC[1], MR, inside)
    with p.flat():
        p.circle(MC[0], MC[1], MR + 8, outline=STEEL_D, width=12)
        p.circle(MC[0], MC[1], MR, outline=STEEL_L, width=4)
    # motion streaks either side of the hook while it rattles
    rk = 1 - prog(t, p11, p11 + 0.3)
    if rk > 0 and abs(math.sin(2 * math.pi * t / 0.5)) > 0.6:
        for dy in (-60, 0, 60):
            p.line([(A_HXIN - A_T - 70, A_YC + dy), (A_HXIN - A_T - 40, A_YC + dy)], mix((24, 34, 54), WHITE, rk), 5)
    # labels under the magnifier
    k_q = bump(t, 0.25, 0.55, 2.05, 2.25)
    pill(p, 470, 958, "BROKEN?", k_q, bg=RED, fg=WHITE, size=40)
    k_nb = bump(t, 2.2, 2.5, a1 - 0.15, a1 + 0.05)
    pill(p, 470, 958, "NOT BROKEN", k_nb, bg=GREEN, size=40)
    k_op = bump(t, a1 + 0.05, a1 + 0.35, p11 + 0.5, p11 + 0.7)
    pill(p, 470, 958, "LOOSE ON PURPOSE", k_op, bg=GREEN, size=38)
    pill(p, 470, 958, "SLIDE = ITS THICKNESS", prog(t, p11 + 0.7, p11 + 1.0), bg=YEL, size=36)
    tick(p, 880, 560, 52, prog(t, 2.2, 2.5))
    early_asks(p, t)

# ---------------- scene 2: pull (outside) and push (inside) ----------------
B_T = 22
B_PLANK = (300, 620, 790, 702)
B_WALL = 200

@V.scene(2, 4)
def push_pull(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3); a4, e4 = L(4)
    kt = eo(prog(t, a2 - 0.4, a2 + 0.1))
    kb = eo(prog(t, a3 - 0.5, a3))
    with p.flat():
        p.rr([70, 430, 1010, 765], 30, fill=PANEL)
        p.rr([70, 790, 1010, 1130], 30, fill=mix(PANEL_D, PANEL, kb))
    pill(p, 255, 476, "OUTSIDE: PULL", kt, bg=WHITE, size=30)
    pill(p, 390, 836, "INSIDE: PUSH", kb if t > a3 - 0.5 else 0, bg=YEL, size=30)
    tight = prog(t, a4 + 0.1, a4 + 0.4)
    rcol = mix(STEEL_D, RED, tight) if tight > 0 else None
    # --- top: hooked over the end of a plank, then pulled
    tp = P(2, 1) - 0.55
    pull = B_T * eio(prog(t, tp, tp + 0.45))
    with p.flat():
        p.rect(list(B_PLANK), fill=WOOD)
        p.rect([B_PLANK[0], B_PLANK[1], B_PLANK[2], B_PLANK[1] + 8], fill=WOOD_L)
    wood_grain(p, (B_PLANK[0], B_PLANK[1] + 10, B_PLANK[2], B_PLANK[3]), n=3)
    by_t = 652
    ey_t = case_exit_y(by_t, 150)
    end_t = B_PLANK[0] + pull
    tape_side(p, end_t, pull, B_PLANK[1] - 16, 812 + pull, bh=16, T=B_T, lip_up=10, lip_down=58, tab_w=84, rivet_col=rcol)
    case_side(p, 812 + pull, by_t + 10, w=170, h=150)
    pk = bump(t, tp - 0.2, tp + 0.1, tp + 1.2, tp + 1.6)
    if pk > 0:
        p.arrow((560, 566), (560 + 140 * eo(clamp(pk * 1.4)), 566), YEL, 10, 30)
    z_ok = prog(t, tp + 0.5, tp + 0.7)
    zx = end_t - B_T
    if t > a2 + 0.6:
        if z_ok > 0:
            dashed_v(p, B_PLANK[0], 540, 740, GREEN)
        zero_mark(p, zx, B_PLANK[1] - 26, GREEN if z_ok > 0 else MUTED)
    pill(p, 560, 736, "ZERO = END OF THE WOOD", prog(t, P(2, 2), P(2, 2) + 0.3) * (1 - prog(t, a4 - 0.1, a4 + 0.1)), bg=GREEN, size=30)
    tick(p, 920, 480, 34, prog(t, P(2, 2) + 0.3, P(2, 2) + 0.6))
    # --- bottom: pushed against a wall
    if True:
        tpu = P(3, 1) - 0.55
        gap = B_T * (1 - eio(prog(t, tpu, tpu + 0.45)))
        retry = P(4, 1) + 0.1
        if t > a4:
            gap = B_T                                 # riveted tight: the hook can't slide in
        shove = 0.0
        if t > retry:
            shove = 8 * math.sin(clamp((t - retry) / 0.5) * math.pi)
        with p.flat():
            p.rect([82, 800, B_WALL, 1120], fill=(118, 124, 136))
            for i, y in enumerate(range(800, 1120, 40)):
                p.line([(82, y), (B_WALL, y)], (92, 98, 110), 3)
                xo = 140 if i % 2 else 110
                p.line([(xo, y), (xo, min(1120, y + 40))], (92, 98, 110), 3)
            p.line([(B_WALL, 800), (B_WALL, 1120)], (150, 156, 168), 4)
        lip_in = B_WALL + B_T
        end_b = lip_in + gap - shove * 0
        by_b = 1036
        fx_b = 720 + (gap - B_T) - shove
        tape_side(p, end_b - shove * 0.0, gap, 958, fx_b, bh=16, T=B_T, lip_up=10, lip_down=60, tab_w=84, rivet_col=rcol)
        case_side(p, fx_b, by_b, w=170, h=150)
        pu = bump(t, tpu - 0.2, tpu + 0.1, tpu + 1.2, tpu + 1.6) + bump(t, retry - 0.2, retry, retry + 0.6, retry + 0.9)
        if pu > 0:
            p.arrow((660, 916), (660 - 140 * eo(clamp(pu * 1.4)), 916), YEL, 10, 30)
        zx_b = end_b - B_T
        ok_b = prog(t, tpu + 0.5, tpu + 0.7) * (1 - prog(t, a4 - 0.05, a4 + 0.05))
        bad = prog(t, retry + 0.5, retry + 0.8)
        if ok_b > 0:
            dashed_v(p, B_WALL, 880, 1100, GREEN)
        zero_mark(p, zx_b, 930, RED if bad > 0 else (GREEN if ok_b > 0 else MUTED))
        pill(p, 600, 1090, "HOOK COUNTED TOO", prog(t, P(3, 2), P(3, 2) + 0.3) * (1 - prog(t, a4 - 0.1, a4 + 0.1)), bg=GREEN, size=30)
        tick(p, 920, 840, 34, prog(t, P(3, 2) + 0.3, P(3, 2) + 0.6) * (1 - prog(t, a4 - 0.1, a4 + 0.1)))
        if bad > 0:
            with p.flat():
                p.rect([B_WALL + 2, 1030, B_WALL + B_T - 2, 1052], fill=RED)
            bracket(p, B_WALL, B_WALL + B_T, 1066, RED, bad, legs=-1)
        pill(p, 600, 1090, "OUT BY ONE HOOK", bad, bg=RED, fg=WHITE, size=30)
        cross(p, 920, 840, 30, prog(t, retry + 0.6, retry + 0.8), shake_t=t - retry - 0.6)
    pill(p, 560, 736, "IF IT WERE RIVETED TIGHT", tight, bg=WHITE, size=30)
    early_asks(p, t)

# ---------------- scene 3: the first inch is short ----------------
C_X0, C_IN, C_T = 200, 640, 40

@V.scene(5)
def short_inch(p, t, L):
    a5, e5 = L(5)
    p51 = P(5, 1)
    k = eo(prog(t, a5 - 0.3, a5 + 0.3))
    pill(p, 540, 452, "THE FIRST INCH", k, bg=WHITE, size=34)
    # a true inch for reference
    kr = prog(t, a5 + 0.6, a5 + 1.2)
    bracket(p, C_X0, C_X0 + C_IN, 580, WHITE, kr, legs=1, label="A REAL INCH", size=30, lab_col=WHITE)
    if kr > 0.5:
        for x in (C_X0, C_X0 + C_IN):
            dashed_v(p, x, 590, 880, MUTED)
    # the blade, starting short
    blade_end = C_X0 + C_T
    nums = lambda kk: str(kk // 16)
    bx = lerp(1100, blade_end, k)
    blade_band(p, bx, 1060, 760, 130, bx - C_T, C_T, every=4, big=16, nums=nums, num_size=56)
    ksh = prog(t, p51 - 0.9, p51 - 0.6)
    hin = eo(prog(t, p51 + 0.1, p51 + 0.8))
    if ksh > 0 and hin < 1:
        with p.flat():
            u = (t * 1.5) % 1.0
            p.rect([C_X0 + 3, 700, C_X0 + C_T - 3, 820], fill=mix((20, 30, 50), RED, ksh * (0.6 + 0.4 * u)))
    bracket(p, C_X0, C_X0 + C_T, 860, RED, ksh * (1 - hin), legs=-1)
    pill(p, 220, 930, "SHORT", ksh * (1 - prog(t, p51 + 0.6, p51 + 0.8)), bg=RED, fg=WHITE, size=34)
    # the hook slides in and fills the gap exactly
    if hin > 0:
        off = lerp(-420, 0, hin)
        hx = blade_end + off
        hook_top(p, hx, 760, C_T, hx + 96, 0, tab_w=150, tab_h=160, lip_h=200, rr_=11,
                 edge=YEL if t > p51 + 0.8 else None)
    bracket(p, C_X0, C_X0 + C_T, 878, YEL, prog(t, p51 + 0.8, p51 + 1.0), legs=-1, label=None)
    pill(p, 240, 930, "THE HOOK", prog(t, p51 + 0.8, p51 + 1.1), bg=YEL, size=34)
    kok = prog(t, p51 + 1.1, p51 + 1.4)
    tick(p, 900, 580, 40, kok)
    pill(p, 600, 1060, "HOOK + SHORT INCH = 1 INCH", kok, bg=GREEN, size=32)

# ---------------- scene 4: the slot and the jagged edge ----------------
LIPX, LIPY, LIPW, LIPH = 540, 620, 400, 220

def lip_front(p, cx, cy, glow_slot=0.0, glow_teeth=0.0, t=0.0):
    x0, x1, y0, y1 = cx - LIPW / 2, cx + LIPW / 2, cy - LIPH / 2, cy + LIPH / 2
    # the blade, seen end-on: a thin curved band
    pts = [(cx + u, y0 - 6 - 22 * (1 - (u / 170) ** 2)) for u in range(-170, 171, 10)]
    p.line(pts, BLADE_D, 16)
    p.line(pts, BLADE, 10)
    # teeth along the bottom edge
    n = 14
    tw = LIPW / n
    tooth = [(x0, y1 - 2)]
    for i in range(n):
        tooth += [(x0 + i * tw + tw / 2, y1 + 18), (x0 + (i + 1) * tw, y1 - 2)]
    tooth += [(x1, y1 - 20), (x0, y1 - 20)]
    p.poly(tooth, STEEL_D)
    if glow_teeth > 0:
        u = (t * 1.6) % 1.0
        p.line(tooth[:-2], mix(STEEL_D, YEL, glow_teeth * (0.55 + 0.45 * u)), 6)
    p.rr([x0, y0, x1, y1], 18, fill=STEEL)
    with p.flat():
        p.rr([cx - 26, cy - 8, cx + 26, cy + 62], 26, fill=HOLE)
        for rx in (cx - 130, cx + 130):
            p.circle(rx, cy - 50, 12, fill=STEEL_D)
            p.circle(rx, cy - 50, 9, fill=STEEL_L)
    if glow_slot > 0:
        u = (t * 1.4) % 1.0
        p.rr([cx - 26 - 18 * u - 8, cy - 8 - 18 * u - 8, cx + 26 + 18 * u + 8, cy + 62 + 18 * u + 8], 40,
             outline=mix(STEEL, YEL, glow_slot * (1 - u)), width=6)

def nail_head(p, x, y, r):
    if r <= 1: return
    with p.flat():
        p.circle(x, y, r + 3, fill=(110, 118, 130))
        p.circle(x, y, r, fill=(200, 206, 214))
        p.circle(x - r * 0.3, y - r * 0.3, r * 0.3, fill=(236, 240, 246))

def pencil(p, cx, cy, k):
    if k <= 0: return
    sc = eback(clamp(k))
    w = 300 * sc
    with p.flat():
        p.rr([cx - w / 2, cy - 22 * sc, cx + w / 2 - 50 * sc, cy + 22 * sc], 6, fill=(255, 196, 60))
        p.rect([cx - w / 2 + 40 * sc, cy - 22 * sc, cx - w / 2 + 56 * sc, cy + 22 * sc], fill=(180, 184, 192))
        p.rr([cx - w / 2 - 6 * sc, cy - 22 * sc, cx - w / 2 + 40 * sc, cy + 22 * sc], 10, fill=(255, 140, 160))
        p.poly([(cx + w / 2 - 50 * sc, cy - 22 * sc), (cx + w / 2, cy), (cx + w / 2 - 50 * sc, cy + 22 * sc)], (232, 200, 150))
        p.poly([(cx + w / 2 - 16 * sc, cy - 7 * sc), (cx + w / 2, cy), (cx + w / 2 - 16 * sc, cy + 7 * sc)], INK)

@V.scene(6, 7)
def tricks(p, t, L):
    a6, e6 = L(6); a7, e7 = L(7)
    p61, p62 = P(6, 1), P(6, 2)
    kin = eo(prog(t, a6 - 0.2, a6 + 0.4))
    # the board behind the hook
    with p.flat():
        p.rr([130, 440, 950, 850], 28, fill=WOOD)
    wood_grain(p, (130, 450, 950, 840), n=6)
    # scratch mark left by the teeth
    scr = prog(t, a7 + 0.7, a7 + 2.0)
    if scr > 0:
        with p.flat():
            p.line([(LIPX - 120, LIPY + 126), (LIPX - 120 + 240 * scr, LIPY + 126 + 3 * math.sin(scr * 9))], (92, 60, 32), 7)
            p.line([(LIPX - 116, LIPY + 122), (LIPX - 120 + 240 * scr, LIPY + 122)], WOOD_L, 2)
    # the nail the slot catches
    nr = 22 * prog(t, p61 - 0.2, p61 + 0.1) * (1 - prog(t, a7 - 0.15, a7 + 0.15))
    nail_head(p, LIPX, LIPY + 34, nr) if t < p61 + 0.95 else None
    drop = lerp(-150, 0, eo(prog(t, p61 + 0.5, p61 + 1.0)))
    lift = 0.0
    sx = 0.0
    if t > a7 - 0.2:
        drop = lerp(0, 26, eo(prog(t, a7 - 0.2, a7 + 0.3)))
        sx = 34 * math.sin((t - a7) * 14) * bump(t, a7 + 0.5, a7 + 0.7, a7 + 2.0, a7 + 2.2)
        lift = -100 * eo(prog(t, a7 + 2.2, a7 + 2.7))
    cy = LIPY + drop + lift + lerp(-700, 0, kin)
    lip_front(p, LIPX + sx, cy, glow_slot=bump(t, p61, p61 + 0.3, p61 + 1.2, p61 + 1.5),
              glow_teeth=bump(t, a7, a7 + 0.3, a7 + 2.4, a7 + 2.7), t=t)
    if p61 + 0.95 <= t:
        nail_head(p, LIPX, LIPY + 34, nr)
    if scr > 0 and lift < -60:
        sparkle(p, LIPX + 140, LIPY + 110, 20 * (0.6 + 0.4 * math.sin(t * 7)))
    pill(p, 540, 900, "MORE HOOK TRICKS", bump(t, a6 + 0.1, a6 + 0.4, p61 - 0.2, p61), bg=WHITE, size=34)
    pill(p, 540, 470, "SLOT GRABS A NAIL", bump(t, p61 + 0.9, p61 + 1.2, a7 - 0.2, a7), bg=YEL, size=34)
    pill(p, 540, 900, "JAGGED EDGE", bump(t, a7 + 0.1, a7 + 0.4, a7 + 2.3, a7 + 2.5), bg=YEL, size=34)
    pill(p, 540, 900, "SCRATCH A MARK", prog(t, a7 + 2.5, a7 + 2.8), bg=GREEN, size=34)
    # lower half: the tape hooked on the nail, case walking away on its own
    off = -1100 * eio(prog(t, a7 - 0.1, a7 + 0.4))
    kl = prog(t, p62 - 0.5, p62 - 0.1)
    if kl > 0 and off > -1090:
        bx0 = 110 + off
        with p.flat():
            p.rect([bx0, 1062, bx0 + 880, 1130], fill=WOOD)
            p.rect([bx0, 1062, bx0 + 880, 1070], fill=WOOD_L)
            nx = bx0 + 110
            p.rect([nx - 4, 1018, nx + 4, 1062], fill=(170, 176, 186))
        run = eio(prog(t, p62, p62 + 1.4))
        fx = lerp(nx + 140, nx + 700, run)
        tape_side(p, nx + 6, 0, 1018, fx, bh=12, T=10, lip_up=6, lip_down=38, tab_w=40)
        with p.flat():
            p.rect([nx - 14, 1012, nx + 14, 1020], fill=(200, 206, 214))
        case_side(p, fx, 1060, w=150, h=128)
        pill(p, 600 + off, 930, "MEASURE ON YOUR OWN", prog(t, p62 + 0.9, p62 + 1.2), bg=GREEN, size=32)
    # pencil, not needed
    pk = prog(t, a7 + 0.2, a7 + 0.6)
    if pk > 0:
        pencil(p, 470, 1010, pk)
        cross(p, 470, 1010, 50, prog(t, a7 + 2.3, a7 + 2.5), shake_t=t - a7 - 2.3)
        pill(p, 540, 1100, "NO PENCIL? NO PROBLEM", prog(t, a7 + 2.4, a7 + 2.7), bg=WHITE, size=30)

# ---------------- scene 5: inside a window, add the case ----------------
W_L, W_R = 160, 920

@V.scene(8)
def window(p, t, L):
    a8, e8 = L(8)
    p81, p82, p83 = P(8, 1), P(8, 2), P(8, 3)
    with p.flat():
        p.rr([100, 450, 980, 1112], 22, fill=FRAME)
        p.rect([W_L, 510, W_R, 1052], fill=GLASS)
        for i, x in enumerate((260, 380)):
            p.line([(x, 1040), (x + 300, 530)], GLASS_L, 16 - 6 * i)
        p.rect([92, 1094, 988, 1124], fill=(200, 204, 212))
    by = 886
    h = 190
    fx = W_R - 230
    ey = case_exit_y(by, h)
    ext = eo(prog(t, p81 - 0.1, p81 + 0.8))
    T = 14
    end_x = lerp(fx - 20, W_L + T, ext)
    tape_side(p, end_x, 0, ey - 7, fx, bh=14, T=T, lip_up=8, lip_down=56, tab_w=52)
    glow = bump(t, a8 + 0.2, a8 + 0.5, p81 - 0.1, p81 + 0.2) + bump(t, p83, p83 + 0.2, e8, e8 + 1)
    case_side(p, fx, by, w=230, h=h, label="8 CM", label_glow=clamp(glow), t=t)
    pill(p, 805, 640, "CASE LENGTH", bump(t, a8 + 0.3, a8 + 0.6, p83 - 0.2, p83), bg=YEL, size=30)
    pill(p, 805, 640, "+ 8 CM", prog(t, p83, p83 + 0.3), bg=YEL, size=38)
    kr = prog(t, p82, p82 + 0.3)
    if kr > 0:
        pill(p, 410, 720, "TAPE READS 84 CM", kr, bg=WHITE, size=32)
        if kr > 0.7:
            p.arrow((600, 744), (fx - 6, ey - 16), WHITE, 7, 24)
    ks = prog(t, p83 + 0.7, p83 + 1.0)
    bracket(p, W_L, W_R, 968, YEL, ks, legs=-1)
    if ks > 0:
        big_number(p, t, p83 + 0.7, 92, cx=540, cy=1022, size=92, start=84, dur=0.6, fmt="= {} CM")
        tick(p, 860, 1020, 34, prog(t, p83 + 1.0, p83 + 1.3))

# ---------------- scene 6: the curved tape ----------------
def cross_section(p, cx, cy, sag, col=BLADE, w=130):
    pts = [(cx + u, cy - sag * (1 - (u / (w / 2)) ** 2)) for u in range(-int(w / 2), int(w / 2) + 1, 8)]
    p.line(pts, BLADE_D, 16)
    p.line(pts, col, 10)

@V.scene(9)
def curved(p, t, L):
    a9, e9 = L(9)
    p91, p92 = P(9, 1), P(9, 2)
    grow = eo(prog(t, a9 - 0.1, a9 + 1.2))
    back = eio(prog(t, p92 + 0.1, p92 + 1.1))
    Ltop = 620 * grow * (1 - back)
    Lbot = 620 * grow
    # top: curved blade stays straight
    by1, h1 = 650, 170
    ey1 = case_exit_y(by1, h1)
    if Ltop > 4:
        blade_band(p, 300, 300 + Ltop, ey1, 14, 300, 22, every=4, big=16)
        with p.flat():
            p.rect([300 + Ltop, ey1 - 10, 300 + Ltop + 10, ey1 + 40], fill=STEEL_D)
    case_side(p, 300, by1, w=220, h=h1, dirn=1)
    # bottom: a flat strip flops
    by2, h2 = 960, 170
    ey2 = case_exit_y(by2, h2)
    droop = 175 * prog(Lbot, 160, 620)
    pts = []
    for i in range(41):
        u = i / 40
        x = 300 + Lbot * u
        pts.append((x, ey2 + droop * u ** 2.2))
    if Lbot > 4:
        p.line(pts, BLADE_D, 16)
        p.line(pts, BLADE, 12)
        ex, ey = pts[-1]
        with p.flat():
            p.circle(ex, ey + 10, 9, fill=STEEL_D)
    case_side(p, 300, by2, w=220, h=h2, dirn=1)
    # labels with cross-section icons
    k1 = prog(t, a9 + 0.2, a9 + 0.5)
    pill(p, 600, 476, "CURVED", k1 * (1 - prog(t, p92 - 0.1, p92 + 0.1)), bg=YEL, size=36)
    pill(p, 560, 476, "FLATTENS TO ROLL UP", prog(t, p92 + 0.1, p92 + 0.4), bg=WHITE, size=32)
    if k1 > 0:
        cross_section(p, 880, 500, 30 * (1 - back), w=130 * eback(k1))
    pill(p, 600, 800, "FLAT", prog(t, a9 + 0.6, a9 + 0.9), bg=WHITE, size=36)
    k2 = prog(t, a9 + 0.6, a9 + 0.9)
    if k2 > 0:
        cross_section(p, 880, 812, 0, w=130 * eback(k2))
    pill(p, 600, 720, "STAYS STIFF", bump(t, p91 + 0.2, p91 + 0.5, p92 - 0.1, p92 + 0.1), bg=GREEN, size=32)
    tick(p, 430, 720, 30, bump(t, p91 + 0.3, p91 + 0.6, p92 - 0.1, p92 + 0.1))
    cross(p, 560, 1080, 34, prog(t, p91 + 0.6, p91 + 0.8), shake_t=t - p91 - 0.6)
    pill(p, 760, 1080, "FLOPS", prog(t, p91 + 0.7, p91 + 1.0), bg=RED, fg=WHITE, size=32)

# ---------------- scene 7: 1868, the question, follow ----------------
def old_tape(p, cx, cy, r, t):
    with p.flat():
        p.circle(cx, cy, r + 8, fill=BRASS_D)
        p.circle(cx, cy, r, fill=BRASS)
        p.circle(cx, cy, r * 0.78, outline=BRASS_D, width=5)
        for i in range(12):
            a = i * math.pi / 6 + t * 0.4
            p.line([(cx + r * 0.62 * math.cos(a), cy + r * 0.62 * math.sin(a)), (cx + r * 0.7 * math.cos(a), cy + r * 0.7 * math.sin(a))], BRASS_D, 4)
        p.circle(cx, cy, r * 0.22, fill=BRASS_D)
        p.circle(cx, cy, r * 0.12, fill=(255, 226, 150))
        p.rr([cx - 22, cy - r - 34, cx + 22, cy - r + 6], 10, fill=BRASS_D)
        p.rr([cx + r * 0.55, cy + r * 0.62, cx + r * 0.95, cy + r * 0.86], 6, fill=BRASS_D)

@V.scene(10, 12)
def ending(p, t, L):
    a10, e10 = L(10); a11, e11 = L(11); a12, e12 = L(12)
    p101, p102 = P(10, 1), P(10, 2)
    out = eio(prog(t, a11 - 0.4, a11 + 0.1))
    dx = -900 * out
    ko = eo(prog(t, a10 - 0.2, a10 + 0.4))
    # the old brass tape and its date
    if out < 1:
        ox, oy = 300 + dx + lerp(-400, 0, ko), 720
        old_tape(p, ox, oy, 150, t)
        ln = 300 * eo(prog(t, a10 + 0.3, a10 + 1.3))
        if ln > 2:
            blade_band(p, ox + 140, ox + 140 + ln, oy + 135, 26, ox + 140, 18, every=4, big=16, col=PAPER)
        big_number(p, t, a10 + 0.2, 1868, cx=740 + dx, cy=560, size=130, start=1800, dur=1.0)
        kn = prog(t, p101 - 0.1, p101 + 0.25)
        if kn > 0:
            p.text((740 + dx, 670), "ALVIN FELLOWS", f2("anton", int(54 * eback(kn)) + 1), WHITE)
            p.text((740 + dx, 722), "PATENTED A SPRING TAPE", f2("dm", int(26 * eback(kn)) + 1), MUTED)
        if t > p102 - 0.1:
            ka = eo(prog(t, p102, p102 + 0.4))
            p.arrow((340 + dx, 900), (340 + dx + 220 * ka, 900 + 60 * ka), YEL, 9, 30)
    # the modern tape slides in, then its hook rattles for the question
    km = eo(prog(t, p102 - 0.1, p102 + 0.5))
    if km > 0:
        mx = lerp(1300, 620, km)
        by = 1010
        ey = case_exit_y(by, 230)
        ext = eo(prog(t, a11 - 0.2, a11 + 0.5))
        end_x = lerp(mx - 24, 200, ext)
        g = 12 * wobble(t, 0.45) if t > a11 + 0.4 else 0
        tape_side(p, end_x, g, ey - 7, mx, bh=14, T=12, lip_up=8, lip_down=58, tab_w=50)
        case_side(p, mx, by, w=280, h=230)
        if t > a11 + 0.4:
            u = (t * 1.3) % 1.0
            p.circle(end_x - 6, ey + 20, lerp(50, 84, u), outline=mix(BG1, YEL, 1 - u), width=6)
    pill(p, 540, 1100, "THE ONE IN YOUR DRAWER", bump(t, p102 + 0.3, p102 + 0.6, a11 - 0.4, a11 - 0.2), bg=YEL, size=32)
    # the question
    kq = prog(t, a11 - 0.1, a11 + 0.25)
    comment_bubble(p, 780, 560, kq * (1 - prog(t, a12 - 0.2, a12)), t, sc0=0.62)
    if kq > 0 and t < a12:
        q = prog(t, P(11, 1), P(11, 1) + 0.3)
        if q > 0:
            p.text((600, 600), "?", f2("anton", int(120 * eback(q)) + 1), YEL)
    pill(p, 560, TOP, QTEXT, bump(t, a11 - 0.2, a11 + 0.05, a12 - 0.15, a12 + 0.05), bg=YEL, size=32)
    fk = prog(t, a12 + 0.05, a12 + 0.4)
    pill(p, 575, TOP, "FOLLOW FOR MORE", fk, bg=WHITE, size=44)
    plus_button(p, 296, TOP, fk, t, a12 + 0.05)
    if fk > 0:
        p.text((540, 600), "EVERYDAY GENIUS", f2("anton", int(80 * eback(fk)) + 1), WHITE)

@V.sounds
def cues(L):
    out = [(0.02, "whoosh")] + [(0.12 + 0.25 * i, "pop") for i in range(4)] + [(0.3, "boing"), (2.2, "ding"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(L(1)[0] + 0.05, "pop"), (P(1, 1) + 0.1, "thud"), (P(1, 1) + 0.6, "pop"), (P(1, 1) + 0.7, "ding")]
    tp = P(2, 1) - 0.55
    out += [(L(2)[0] - 0.3, "pop"), (tp, "whoosh"), (tp + 0.45, "thud"), (P(2, 2), "pop"), (P(2, 2) + 0.3, "ding")]
    tpu = P(3, 1) - 0.55
    out += [(L(3)[0] - 0.4, "pop"), (tpu, "whoosh"), (tpu + 0.45, "thud"), (P(3, 2), "pop"), (P(3, 2) + 0.3, "ding")]
    out += [(L(4)[0] + 0.1, "pop"), (P(4, 1) + 0.1, "thud"), (P(4, 1) + 0.6, "boing")]
    out += [(L(5)[0] + 0.6, "pop"), (P(5, 1) - 0.9, "boing"), (P(5, 1) + 0.1, "whoosh"), (P(5, 1) + 0.8, "thud"), (P(5, 1) + 1.1, "ding")]
    out += [(L(6)[0] + 0.1, "pop"), (P(6, 1) + 1.0, "thud"), (P(6, 1) + 0.9, "pop"), (P(6, 2), "whoosh"), (P(6, 2) + 0.9, "ding")]
    out += [(L(7)[0] + 0.1, "pop"), (L(7)[0] + 0.7, "whoosh"), (L(7)[0] + 1.4, "whoosh"), (L(7)[0] + 2.3, "boing"), (L(7)[0] + 2.5, "ding")]
    out += [(L(8)[0] + 0.3, "pop"), (P(8, 1) - 0.1, "whoosh"), (P(8, 1) + 0.8, "thud"), (P(8, 2), "pop"), (P(8, 3), "pop"), (P(8, 3) + 1.0, "ding")]
    out += [(L(9)[0], "whoosh"), (P(9, 1) + 0.3, "ding"), (P(9, 1) + 0.6, "boing"), (P(9, 2) + 0.1, "whoosh")]
    out += [(L(10)[0] + 0.2, "pop"), (P(10, 1), "pop"), (P(10, 2), "whoosh"), (L(11)[0] - 0.2, "whoosh"), (L(11)[0] + 0.5, "pop"), (P(11, 1), "pop"), (L(12)[0] + 0.05, "pop")]
    return out

if __name__ == "__main__":
    V.main()
