"""Episode 41 (long): What's your stapler's second setting? Made 15 Dec 2026 for the 07:00 slot on 16 Dec.
    python3 -I videos/2026-12-16-stapler-plate/make.py tts | stills ... | render videos/2026-12-16-stapler-plate.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from studio.kit import *
import studio.kit as K

V = Video(
    "stapler-plate", episode=41, title="What's your stapler's *second* *setting*?",
    lines=[
        'Your stapler has a secret second setting.',
        "Twist the little metal plate on its base, and the staple's legs bend outwards, not in.",
        'That plate is called the anvil. It has two pairs of grooves, and it twists or slides to choose one.',
        'Press down, and a staple is pushed through the paper, straight into a groove.',
        "The usual grooves curl both legs in towards the middle, gripping the stack tight. That's a permanent staple.",
        'Switch to the other grooves, and they curl the legs outwards instead, away from each other.',
        'That holds the pages more loosely, but the staple pulls out as easily as a pin, with less damage to the paper.',
        "It's called pinning, and it's made for papers you only want to hold for now.",
        "And it's an old idea. A stapler patent filed in nineteen thirty already offered clinching or pinning.",
        'Some staplers hide a third trick, too. The base swings back, out of the way,',
        'so the staples go straight into a box or a board, like a gentler staple gun.',
        "Have you ever used your stapler's second setting? Tell me in the comments.",
        'Follow for more everyday genius.',
    ],
    display=[
        'Your stapler has a *secret* second *setting*.',
        "*Twist* the little metal plate on its base, and the staple's legs bend *outwards*, not in.",
        'That plate is called the *anvil*. It has two pairs of *grooves*, and it twists or slides to *choose* one.',
        'Press down, and a staple is pushed through the paper, straight into a *groove*.',
        "The usual grooves curl both legs *in* towards the middle, gripping the stack *tight*. That's a *permanent* staple.",
        'Switch to the other grooves, and they curl the legs *outwards* instead, away from each other.',
        'That holds the pages more *loosely*, but the staple pulls out as easily as a *pin*, with less *damage* to the paper.',
        "It's called *pinning*, and it's made for papers you only want to hold *for now*.",
        "And it's an *old* idea. A stapler patent filed in *1930* already offered clinching or *pinning*.",
        'Some staplers hide a *third* trick, too. The base swings *back*, out of the way,',
        'so the staples go *straight* into a box or a board, like a gentler *staple gun*.',
        "Have you ever used your stapler's *second setting*? Tell me in the *comments*.",
        'Follow for more everyday *genius*.',
    ],
)

from studio.kit import _phrase_spans, _phrases
from PIL import ImageChops

# ---------------- extra sounds ----------------
_old_sfx = K.sfx
def _env2(n, sr, a=0.02, r=0.12):
    tt = np.arange(n) / sr
    return np.minimum(1, tt / a) * np.minimum(1, (n / sr - tt) / r)

def _sfx(kind, sr=K.SR):
    rng = np.random.default_rng(41)
    if kind == "chunk":                     # a stapler press: low thump plus a metal snap
        n = int(0.32 * sr); tt = np.arange(n) / sr
        f = 140 * np.exp(-tt * 18) + 55
        low = 0.75 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.minimum(1, tt / 0.002) * np.exp(-tt / 0.07)
        snap = np.zeros(n)
        m = int(0.05 * sr); ts = np.arange(m) / sr
        snap[int(0.015 * sr):int(0.015 * sr) + m] += 0.5 * (np.sin(2 * np.pi * 3100 * ts) + 0.6 * np.sin(2 * np.pi * 4700 * ts)) * np.exp(-ts / 0.008)
        snap[:m] += 0.35 * rng.standard_normal(m) * np.exp(-ts / 0.004)
        return low + snap
    if kind == "click":                     # anvil detent clicks while it twists
        out = np.zeros(int(0.5 * sr))
        for j in range(4):
            a = int(j * 0.11 * sr); m = int(0.025 * sr); ts = np.arange(m) / sr
            out[a:a + m] += 0.45 * np.sin(2 * np.pi * (2400 + 300 * j) * ts) * np.exp(-ts / 0.004)
        return out
    if kind == "tink":                      # a staple sliding out / pinging free
        n = int(0.35 * sr); tt = np.arange(n) / sr
        return 0.35 * (np.sin(2 * np.pi * 3520 * tt) + 0.4 * np.sin(2 * np.pi * 5280 * tt)) * np.minimum(1, tt / 0.002) * np.exp(-tt / 0.08)
    if kind == "slide":                     # a short scrape
        n = int(0.35 * sr)
        noise = rng.standard_normal(n)
        sig = np.convolve(noise, np.ones(3) / 3, "same") - np.convolve(noise, np.ones(18) / 18, "same")
        return 0.28 * sig * _env2(n, sr, 0.05, 0.15)
    if kind == "paper":                     # pages rustling
        n = int(0.5 * sr)
        noise = rng.standard_normal(n)
        sig = noise - np.convolve(noise, np.ones(8) / 8, "same")
        tt = np.arange(n) / sr
        am = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 7 * tt))
        return 0.22 * sig * am * _env2(n, sr, 0.04, 0.2)
    if kind == "stamp":
        n = int(0.22 * sr); tt = np.arange(n) / sr
        f = 95 * np.exp(-tt * 10) + 40
        return 0.8 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.minimum(1, tt / 0.002) * np.exp(-tt / 0.06) + 0.2 * rng.standard_normal(n) * np.exp(-tt / 0.01)
    return _old_sfx(kind, sr)
K.sfx = _sfx

# ---------------- palette ----------------
COVER, COVER_D, COVER_L = (232, 84, 72), (170, 52, 48), (255, 150, 130)
METAL, METAL_D, METAL_L = (176, 186, 202), (112, 122, 140), (224, 230, 240)
BASEC, BASE_D, BASE_L = (58, 64, 80), (38, 42, 54), (84, 92, 112)
RUBBER = (24, 26, 32)
PAPER, PAPER_D = (248, 244, 232), (220, 212, 194)
STAPLE = (214, 222, 234)
GROOVE, GROOVE_L = (52, 58, 72), (88, 98, 118)
SKY = (110, 200, 255)
CARD, CARD_D, CARD_L = (196, 150, 96), (150, 110, 66), (222, 184, 132)
OLDPAPER, OLDPAPER_D = (238, 228, 204), (204, 190, 160)
BLUEINK = (40, 84, 160)
STAMP = (214, 60, 60)
PANEL = (30, 42, 62)
TOP = 372

def bump(t, a, b, c, d):
    return prog(t, a, b) * (1 - prog(t, c, d))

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

def rrpoly(x0, y0, x1, y1, r, n=5):
    r = max(0.0, min(r, (x1 - x0) / 2, (y1 - y0) / 2))
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def outline(p, pts, fill, width):
    p.line(list(pts) + [pts[0]], fill, width)

def dashed(p, a, b, fill, width=5, dash=22, gap=14, phase=0.0):
    L_ = math.dist(a, b)
    if L_ < 1: return
    ux, uy = (b[0] - a[0]) / L_, (b[1] - a[1]) / L_
    d = -(phase % (dash + gap))
    while d < L_:
        s0, s1 = max(0.0, d), min(L_, d + dash)
        if s1 > s0:
            p.line([(a[0] + ux * s0, a[1] + uy * s0), (a[0] + ux * s1, a[1] + uy * s1)], fill, width)
        d += dash + gap

def dashed_box(p, x0, y0, x1, y1, fill, width=5, phase=0.0):
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        dashed(p, a, b, fill, width, 18, 12, phase)

def curved_arrow(p, cx, cy, r, a0, a1, fill, width=10, head=30):
    """Arc from angle a0 to a1 (degrees, screen coords) with an arrow head at a1."""
    n = 24
    pts = [(cx + r * math.cos(math.radians(lerp(a0, a1, k / n))), cy + r * math.sin(math.radians(lerp(a0, a1, k / n)))) for k in range(n + 1)]
    p.line(pts, fill, width)
    p.arrow(pts[-3], pts[-1], fill, width, head)

def clipped(p, cx, cy, r, draw):
    """Draw with draw(q) into a circle of radius r (used for the zoom bubbles)."""
    if r <= 1: return
    lay = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    q = Pen(lay); q.shade = p.shade
    draw(q)
    box = [int((cx - r) * S), int((cy - r) * S), int((cx + r) * S), int((cy + r) * S)]
    piece = lay.crop(box)
    m = Image.new("L", piece.size, 0)
    ImageDraw.Draw(m).ellipse([0, 0, piece.size[0] - 1, piece.size[1] - 1], fill=255)
    piece.putalpha(ImageChops.multiply(piece.getchannel("A"), m))
    p.img.alpha_composite(piece, (box[0], box[1]))

def zoom_bubble(p, cx, cy, r, k, draw, anchor=None, inner=None):
    """A zoom-in bubble that pops in (k 0..1), with leader lines to anchor. inner: (k2, draw2) wipes in a second view."""
    if k <= 0: return
    rr_ = r * eback(clamp(k))
    if anchor and k > 0.3:
        ax, ay = anchor
        d = math.dist(anchor, (cx, cy))
        if d > rr_ + 5:
            base = math.atan2(ay - cy, ax - cx)
            half = math.acos(clamp(rr_ / d, -1, 1))
            for sgn in (-1, 1):
                tx, ty = cx + rr_ * math.cos(base + sgn * half), cy + rr_ * math.sin(base + sgn * half)
                p.line([(ax, ay), (tx, ty)], WHITE, 4)
        p.circle(ax, ay, 14, outline=WHITE, width=5)
    p.shadow([cx - rr_, cy - rr_, cx + rr_, cy + rr_], rr_, dy=10, blur=14, alpha=110)
    def bg_and(draw_fn):
        def f(q):
            with q.flat():
                q.circle(cx, cy, rr_ + 4, fill=PANEL)
            draw_fn(q)
        return f
    clipped(p, cx, cy, rr_, bg_and(draw))
    if inner and inner[0] > 0:
        clipped(p, cx, cy, rr_ * eo(clamp(inner[0])), bg_and(inner[1]))
        if inner[0] < 1:
            p.circle(cx, cy, rr_ * eo(clamp(inner[0])), outline=YEL, width=5)
    p.circle(cx, cy, rr_, outline=WHITE, width=10)

# ---------------- the stapler, side view ----------------
PIV = (556, -42)
COVER_PTS = [(0, -52), (0, -86), (10, -100), (40, -110), (200, -121), (420, -114), (540, -98), (588, -76), (596, -52)]

def stapler_side(p, ox, oy, sc, open_ang=0.0, base_ang=0.0, glow=0.0, t=0.0, paper=0.0):
    """Front (business end) at x=ox, base top at y=oy. open_ang raises the arm; base_ang swings the base round the hinge."""
    def T(pts, ang=0.0):
        c, s = math.cos(ang), math.sin(ang)
        return [(ox + (PIV[0] + (x - PIV[0]) * c - (y - PIV[1]) * s) * sc,
                 oy + (PIV[1] + (x - PIV[0]) * s + (y - PIV[1]) * c) * sc) for x, y in pts]
    b = base_ang
    p.poly(T(rrpoly(14, 36, 586, 58, 8), b), RUBBER)
    p.poly(T(rrpoly(0, 0, 600, 48, 18), b), BASEC)
    p.poly(T(rrpoly(6, 2, 594, 13, 6), b), BASE_L)
    anv = T(rrpoly(34, -8, 122, 3, 3), b)
    p.poly(anv, METAL_L)
    outline(p, anv, METAL_D, 2.5)
    ax = sum(x for x, _ in anv) / len(anv); ay = sum(y for _, y in anv) / len(anv)
    if glow > 0:
        u = (t * 1.3) % 1.0
        p.circle(ax, ay, lerp(18, 60, u) * sc, outline=YEL, width=(7 * (1 - u) + 1) * glow)
    if paper > 0:
        for j in range(4):
            y0 = -13 + j * 3.2
            p.poly(T(rrpoly(-165 + 3 * j, y0, 250 - 5 * j, y0 + 3.2, 0.5)), PAPER if j % 2 == 0 else PAPER_D)
    p.poly(T(rrpoly(506, -86, 606, 6, 24)), BASE_D)
    a = open_ang
    p.poly(T(rrpoly(8, -50, 566, -12, 8), a), METAL)
    p.poly(T(rrpoly(8, -24, 566, -12, 6), a), METAL_D)
    p.poly(T(COVER_PTS, a), COVER)
    p.line(T([(34, -104), (200, -115), (420, -108), (530, -94)], a), COVER_L, 6 * sc)
    p.poly(T(rrpoly(-6, -98, 26, -12, 8), a), COVER_D)
    px, py = T([PIV])[0]
    p.circle(px, py, 13 * sc, fill=METAL_L, outline=METAL_D, width=4 * sc)
    return (ax, ay)

# ---------------- the anvil, seen from above ----------------
def anvil_top(p, cx, cy, sc, ang, t, hl_in=0.0, hl_out=0.0):
    """Plate with two pairs of grooves: the 'in' pair (local y -62) and the 'out' pair (y +62), pivot in the middle."""
    c, s = math.cos(ang), math.sin(ang)
    def T(pts):
        return [(cx + (x * c - y * s) * sc, cy + (x * s + y * c) * sc) for x, y in pts]
    plate = rrpoly(-300, -122, 300, 122, 50, 7)
    p.poly([(x, y + 16 * sc) for x, y in T(plate)], METAL_D)
    p.poly(T(plate), METAL)
    p.poly(T(rrpoly(-276, -104, 276, 104, 40, 7)), (190, 199, 214))
    for row, kind, hl in ((-62, "in", hl_in), (62, "out", hl_out)):
        col = YEL if kind == "in" else SKY
        for side in (-1, 1):
            x = side * 150
            if hl > 0:
                g = 10 + 6 * pulse(t, 0.6)
                p.poly(T(rrpoly(x - 72 - g, row - 26 - g, x + 72 + g, row + 26 + g, 26 + g)), mix(METAL, col, 0.85 * clamp(hl)))
            p.poly(T(rrpoly(x - 72, row - 26, x + 72, row + 26, 24)), GROOVE)
            p.poly(T(rrpoly(x - 62, row - 4, x + 62, row + 20, 12)), GROOVE_L)
            d = side * (-1 if kind == "in" else 1)
            a0, a1 = T([(x - d * 44, row - 2), (x + d * 44, row - 2)])
            p.arrow(a0, a1, col, 8 * sc, 24 * sc)
    rv = T([(0, 0)])[0]
    p.circle(rv[0], rv[1], 26 * sc, fill=METAL_L, outline=METAL_D, width=5 * sc)
    p.line([(rv[0] - 14 * sc * c, rv[1] - 14 * sc * s), (rv[0] + 14 * sc * c, rv[1] + 14 * sc * s)], METAL_D, 5 * sc)

def mix(c1, c2, k):
    k = clamp(k)
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))

# ---------------- cross-section: paper, anvil, staple ----------------
E_LEG, R_LEG, A_LEG, WIRE = 92.0, 34.0, 10.0, 11.0
_PATH = None
def leg_path():
    """Groove path for a leg curling towards +x, from the underside of the paper (local units)."""
    global _PATH
    if _PATH is None:
        pts, x, y, s, ds = [(0.0, 0.0)], 0.0, 0.0, 0.0, 1.5
        turn = math.radians(108)
        while s < E_LEG + 40:
            if s < A_LEG: h = math.pi / 2
            else: h = math.pi / 2 - min(turn, (s - A_LEG) / R_LEG)
            x += math.cos(h) * ds; y += math.sin(h) * ds; s += ds
            pts.append((x, y))
        _PATH = pts
    return _PATH

def leg_points(x, yb, length, dirx, sc):
    pts = leg_path()
    n = int(clamp(length / 1.5, 0, len(pts) - 1))
    return [(x + dirx * px * sc, yb + py * sc) for px, py in pts[:n + 1]]

def draw_wire(p, pts, sc, col=STAPLE):
    p.line(pts, INK, (WIRE + 6) * sc)
    p.line(pts, col, WIRE * sc)
    if len(pts) > 2:
        p.line(pts, (255, 255, 255), 2.5 * sc)

def paper_stack(p, cx, y0, sc, pw, th, loose=0.0, t=0.0, n=5):
    sh = th / n
    for j in range(n):
        wob = loose * (j - (n - 1) / 2) * 7 + loose * 3 * math.sin(t * 6 + j)
        ya = y0 + (j * sh + wob) * sc
        col = PAPER if j % 2 == 0 else PAPER_D
        p.rect([cx - pw * sc + 3 * j * sc, ya, cx + pw * sc - 2 * j * sc, ya + (sh - 1.2) * sc], fill=col)
    return y0 + th * sc + loose * 14 * sc

def section(p, cx, y0, sc, w, th, drive, mode, pw=260, pull=0.0, loose=0.0, t=0.0, holes=False, grooves=None, before_wire=None):
    """Paper on an anvil block, with a staple driven by drive (0..1). mode: 'in' or 'out'. pull lifts it back out."""
    grooves = grooves or mode
    yb_rest = y0 + th * sc
    with p.flat():
        p.rr([cx - (pw - 16) * sc, yb_rest + 2 * sc, cx + (pw - 16) * sc, yb_rest + 96 * sc], 10 * sc, fill=METAL_D)
        p.rr([cx - (pw - 16) * sc, yb_rest + 2 * sc, cx + (pw - 16) * sc, yb_rest + 84 * sc], 10 * sc, fill=METAL)
        p.rect([cx - (pw - 24) * sc, yb_rest + 6 * sc, cx + (pw - 24) * sc, yb_rest + 14 * sc], fill=METAL_L)
        for side in (-1, 1):
            xl = cx + side * w / 2 * sc
            d = side * (-1 if grooves == "in" else 1)
            gx = xl + d * R_LEG * 0.9 * sc
            p.ell([gx - R_LEG * 1.25 * sc, yb_rest - R_LEG * 1.2 * sc, gx + R_LEG * 1.25 * sc, yb_rest + R_LEG * 1.2 * sc], fill=GROOVE)
            p.ell([gx - R_LEG * 1.05 * sc, yb_rest - R_LEG * 1.0 * sc, gx + R_LEG * 1.05 * sc, yb_rest + R_LEG * 1.0 * sc], fill=GROOVE_L)
            p.ell([gx - R_LEG * 0.92 * sc, yb_rest - R_LEG * 0.9 * sc, gx + R_LEG * 0.92 * sc, yb_rest + R_LEG * 0.82 * sc], fill=GROOVE)
    with p.flat():
        yb = paper_stack(p, cx, y0, sc, pw, th, loose, t)
    if holes:
        for side in (-1, 1):
            xl = cx + side * w / 2 * sc
            p.rect([xl - 3 * sc, y0, xl + 3 * sc, yb], fill=(150, 140, 122))
    lg = th + E_LEG
    yc = y0 - WIRE / 2 * sc - (1 - clamp(drive)) * (lg + 50) * sc - eio(clamp(pull)) * (lg + 8) * sc
    xl, xr = cx - w / 2 * sc, cx + w / 2 * sc
    dl, dr = (1, -1) if mode == "in" else (-1, 1)
    legs = []
    for x, d in ((xl, dl), (xr, dr)):
        end = yc + lg * sc
        if end <= yb:
            legs.append([(x, yc), (x, end)])
        else:
            pr = (end - yb) / sc
            legs.append([(x, yc), (x, yb)] + leg_points(x, yb, pr, d, sc)[1:])
    if before_wire: before_wire(yc)
    pts = list(reversed(legs[0])) + legs[1]
    draw_wire(p, pts, sc)
    return yc

def nose(p, cx, y_bottom, sc, w, blade_y):
    """Cut-away of the stapler's nose: two walls and the driver blade pushing the staple's crown down to blade_y."""
    half = w / 2 + 26
    with p.flat():
        p.rect([cx - half * sc, y_bottom - 170 * sc, cx + half * sc, y_bottom], fill=(36, 46, 66))
        p.rect([cx - (w / 2 + 6) * sc, y_bottom - 170 * sc, cx + (w / 2 + 6) * sc, blade_y], fill=METAL)
        p.rect([cx - (w / 2 + 6) * sc, y_bottom - 170 * sc, cx - (w / 2 - 4) * sc, blade_y], fill=METAL_L)
        p.rect([cx - (w / 2 + 6) * sc, blade_y - 10 * sc, cx + (w / 2 + 6) * sc, blade_y], fill=METAL_D)
        for side in (-1, 1):
            x0 = cx + side * half * sc
            p.rect([min(x0, x0 + side * 46 * sc), y_bottom - 170 * sc, max(x0, x0 + side * 46 * sc), y_bottom], fill=COVER)
            p.rect([min(x0, x0 + side * 10 * sc), y_bottom - 170 * sc, max(x0, x0 + side * 10 * sc), y_bottom], fill=COVER_D)
        p.rect([cx - (half + 46) * sc, y_bottom - 186 * sc, cx + (half + 46) * sc, y_bottom - 170 * sc], fill=COVER_D)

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

# ---------------- asks (comment + follow), top slot ----------------
ASK = (4.0, 8.0)
FOLLOW = (8.4, 12.4)
QTEXT = "HAVE YOU USED THE 2ND SETTING?"
def early_asks(p, t):
    kq = bump(t, ASK[0], ASK[0] + 0.3, ASK[1] - 0.25, ASK[1])
    if kq > 0:
        comment_bubble(p, 118, TOP, kq, t, sc0=0.34)
        pill(p, 590, TOP, QTEXT, kq, bg=WHITE, size=32)
    kf = bump(t, FOLLOW[0], FOLLOW[0] + 0.3, FOLLOW[1] - 0.25, FOLLOW[1])
    if kf > 0:
        pill(p, 575, TOP, "FOLLOW FOR MORE EVERYDAY GENIUS", kf, bg=WHITE, size=36)
        plus_button(p, 112, TOP, kf, t, FOLLOW[0])

# ---------------- scene 1: the secret second setting ----------------
SX, SY, SSC = 250, 1080, 1.15
ZC, ZR = (540, 640), 215

def hook_times():
    tw = WT(1, 0)                  # "Twist"
    tp = WT(1, 9) - 0.15           # press
    return tw, tp

@V.scene(0, 1)
def hook(p, t, L):
    a0, e0 = L(0); a1, e1 = L(1)
    tw, tp = hook_times()
    rise = 1 - eo(prog(t, 0.0, 0.4))
    press = eio(prog(t, tp, tp + 0.22)) * (1 - eio(prog(t, tp + 1.3, tp + 1.7)))
    open_ang = (0.19 + 0.012 * math.sin(t * 3)) * (1 - press)
    anchor = stapler_side(p, SX, SY + 260 * rise, SSC, open_ang=open_ang, glow=prog(t, 0.3, 0.6), t=t, paper=1.0)
    kz = prog(t, 0.35, 0.75)
    ang = math.pi * eio(prog(t, tw + 0.05, tw + 0.95)) + 0.06 * math.sin(t * 2.2) * (1 - prog(t, tw, tw + 0.3))
    def top_view(q):
        anvil_top(q, ZC[0], ZC[1] + 10, 0.62, ang, t, hl_in=bump(t, 0.9, 1.2, tw, tw + 0.3), hl_out=prog(t, tw + 0.9, tw + 1.2))
        u = prog(t, tw, tw + 1.0)
        if 0 < u < 1:
            curved_arrow(q, ZC[0], ZC[1] + 10, 178, -150, -150 + 250 * eo(u), YEL, 10, 30)
        ky = prog(t, tw + 0.95, tw + 1.25)
        if ky > 0:
            yr = ZC[1] + 10 - 62 * 0.62
            dashed_box(q, ZC[0] - 200, yr - 34, ZC[0] + 200, yr + 34, SKY, 5, phase=t * 40)
    kd = prog(t, tp + 0.05, WT(1, 13) + 0.35)
    def cut_view(q):
        section(q, ZC[0], ZC[1] - 45, 1.3, 190, 40, eo(kd), "out", pw=260, t=t)
    zoom_bubble(p, ZC[0], ZC[1], ZR, kz, top_view, anchor=anchor, inner=(prog(t, tp + 0.0, tp + 0.4), cut_view))
    ks = bump(t, WT(0, 3), WT(0, 3) + 0.3, tw - 0.1, tw + 0.15)
    if ks > 0:
        pill(p, 540, 905, "SECRET 2ND SETTING", ks, bg=YEL, size=44)
        for j, (sx, sy) in enumerate(((300, 890), (780, 896))):
            sparkle(p, sx, sy, 20 * pulse(t + j * 0.3, 0.6) + 6)
    kt = bump(t, tw + 0.1, tw + 0.4, tp - 0.1, tp + 0.1)
    if kt > 0:
        pill(p, 540, 905, "TWIST THE PLATE", kt, bg=WHITE, size=44)
    ko = prog(t, WT(1, 13) - 0.05, WT(1, 13) + 0.25)
    if ko > 0:
        pill(p, 440, 905, "LEGS BEND OUT", ko, bg=SKY, size=44)
        kn = prog(t, WT(1, 14), WT(1, 14) + 0.3)
        if kn > 0:
            pill(p, 790, 905, "NOT IN", kn, bg=WHITE, size=40)
            cross(p, 925, 905, 22, prog(t, WT(1, 14) + 0.2, WT(1, 14) + 0.45), t - WT(1, 14) - 0.2)
    early_asks(p, t)

# ---------------- scene 2: the anvil and its two pairs of grooves, then a press ----------------
AC = (540, 720)
ASC = 1.2

@V.scene(2, 3)
def anvil_scene(p, t, L):
    a2, e2 = L(2); a3, e3 = L(3)
    tw = WT(2, 14)
    sw = eio(prog(t, a3 - 0.45, a3 + 0.05))
    if sw < 1:
        dx = -1100 * sw
        ang = math.pi * eio(prog(t, tw, tw + 0.8))
        slide = 26 * math.sin((t - WT(2, 16)) * 9) * bump(t, WT(2, 16), WT(2, 16) + 0.1, WT(2, 18) - 0.2, WT(2, 18))
        k0 = eback(prog(t, a2 - 0.3, a2 + 0.15))
        sc = ASC * max(0.05, k0)
        hl_in = bump(t, WT(2, 8), WT(2, 8) + 0.3, tw - 0.2, tw)
        hl_out = bump(t, WT(2, 9), WT(2, 9) + 0.3, tw - 0.2, tw) + prog(t, WT(2, 18), WT(2, 18) + 0.3)
        anvil_top(p, AC[0] + dx, AC[1] + slide, sc, ang + 0.03 * math.sin(t * 1.7), t, hl_in=hl_in, hl_out=hl_out)
        kl = bump(t, WT(2, 5) - 0.1, WT(2, 5) + 0.2, WT(2, 11), WT(2, 11) + 0.25)
        if kl > 0:
            pill(p, 540 + dx, 500, "THE ANVIL", kl, bg=YEL, size=58)
        kp = bump(t, WT(2, 8), WT(2, 8) + 0.3, tw - 0.2, tw)
        if kp > 0:
            pill(p, 540 + dx, 500, "2 PAIRS OF GROOVES", kp, bg=WHITE, size=46)
            pill(p, 540 + dx, AC[1] - 62 * ASC, "IN", prog(t, WT(2, 8) + 0.1, WT(2, 8) + 0.4), bg=YEL, size=34)
            pill(p, 540 + dx, AC[1] + 62 * ASC, "OUT", prog(t, WT(2, 9) + 0.1, WT(2, 9) + 0.4), bg=SKY, size=34)
        u = prog(t, tw - 0.1, tw + 0.9)
        if 0 < u < 1:
            curved_arrow(p, AC[0] + dx, AC[1], 400, -40, -40 + 90 * eo(u), YEL, 12, 36)
        kt = bump(t, tw, tw + 0.3, WT(2, 16) - 0.1, WT(2, 16) + 0.1)
        if kt > 0:
            pill(p, 540 + dx, 500, "TWISTS...", kt, bg=YEL, size=50)
        ks = bump(t, WT(2, 16), WT(2, 16) + 0.3, WT(2, 18) - 0.1, WT(2, 18) + 0.1)
        if ks > 0:
            pill(p, 540 + dx, 500, "...OR SLIDES", ks, bg=WHITE, size=50)
            for side in (-1, 1):
                p.arrow((AC[0] + dx + side * 395, AC[1] - 40), (AC[0] + dx + side * 395, AC[1] - 40 + 70 * side), WHITE, 9, 26)
        kc = prog(t, WT(2, 18), WT(2, 18) + 0.3)
        if kc > 0:
            yb = AC[1] - 62 * ASC
            dashed_box(p, AC[0] - 300 + dx, yb - 52, AC[0] + 300 + dx, yb + 52, YEL, 6, phase=t * 40)
            pill(p, 540 + dx, 500, "STAPLE LANDS HERE", kc, bg=YEL, size=46)
            tick(p, 900 + dx, yb, 34, prog(t, WT(2, 19), WT(2, 19) + 0.3))
    if sw > 0:
        dx = 1100 * (1 - sw)
        cx, y0, sc, w, th = 540 + dx, 760, 1.45, 330, 64
        kn = eio(prog(t, WT(3, 0), WT(3, 1) + 0.1))
        kd = prog(t, WT(3, 6), WT(3, 13) + 0.2)
        drive = 0.62 * eo(kd) + 0.38 * eo(prog(t, WT(3, 12), WT(3, 13) + 0.35)) * 0.6
        ybot = y0 - lerp(90, 0, kn) * sc
        def bw(yc):
            nose(p, cx, ybot, sc, w, ybot - 75 * sc if kd <= 0 else yc - WIRE / 2 * sc)
        yc = section(p, cx, y0, sc, w, th, drive, "in", pw=300, t=t, before_wire=bw if kd > 0 else None)
        if kd <= 0:
            nose(p, cx, ybot, sc, w, ybot - 75 * sc)                                      # staple waiting in the nose
            yw = ybot - 70 * sc
            draw_wire(p, [(cx - w / 2 * sc, yw + 60 * sc), (cx - w / 2 * sc, yw), (cx + w / 2 * sc, yw), (cx + w / 2 * sc, yw + 60 * sc)], sc)
        kpd = bump(t, WT(3, 0), WT(3, 0) + 0.3, WT(3, 6) - 0.2, WT(3, 6))
        if kpd > 0:
            pill(p, 540 + dx, 430, "PRESS DOWN", kpd, bg=WHITE, size=50)
            for ax_ in (cx - 330, cx + 330):
                p.arrow((ax_, 470), (ax_, 470 + 90 * eo(kpd)), WHITE, 12, 34)
        kpp = prog(t, WT(3, 8), WT(3, 8) + 0.3)
        if kpp > 0:
            pill(p, 150 + dx + 20, 700, "PAPER", kpp, bg=WHITE, size=36)
        kg = prog(t, WT(3, 12), WT(3, 12) + 0.3)
        if kg > 0:
            pill(p, 540 + dx, 1040, "INTO A GROOVE", kg, bg=YEL, size=46)
            for side in (-1, 1):
                gx = cx + side * (w / 2 - R_LEG) * sc
                p.arrow((540 + dx + side * 120, 1000), (gx, y0 + th * sc + 58 * sc), YEL, 8, 26)
    early_asks(p, t)

# ---------------- scene 3: permanent vs pinned ----------------
LC, RC, Y3, SC3, W3, TH3, PW3 = 297, 777, 715, 1.3, 160, 50, 170

def panel(p, cx, hl, col):
    with p.flat():
        p.rr([cx - 222, 410, cx + 222, 1110], 36, fill=PANEL)
    if hl > 0:
        p.rr([cx - 222, 410, cx + 222, 1110], 36, outline=mix(PANEL, col, hl), width=6)

@V.scene(4, 6)
def compare(p, t, L):
    a4, e4 = L(4); a5, e5 = L(5); a6, e6 = L(6)
    kin = eback(prog(t, a4 - 0.3, a4 + 0.1))
    off = 500 * (1 - kin)
    panel(p, LC - off, bump(t, a4, a4 + 0.3, a5 - 0.3, a5), YEL)
    panel(p, RC + off, prog(t, a5, a5 + 0.3), SKY)
    # left: the usual grooves -> legs curl in
    kd = prog(t, a4 + 0.15, WT(4, 6) + 0.35)
    section(p, LC - off, Y3, SC3, W3, TH3, eo(kd), "in", pw=PW3, t=t)
    pill(p, LC - off, 470, "USUAL GROOVES", bump(t, a4, a4 + 0.3, WT(4, 16) - 0.2, WT(4, 16)), bg=YEL, size=34)
    pill(p, LC - off, 470, "PERMANENT", prog(t, WT(4, 16), WT(4, 16) + 0.3), bg=YEL, size=42)
    ki = bump(t, WT(4, 6), WT(4, 6) + 0.3, WT(4, 13), WT(4, 13) + 0.3)
    if ki > 0:
        yb = Y3 + TH3 * SC3 + 175
        for side in (-1, 1):
            p.arrow((LC + side * 160, yb), (LC + side * (160 - 80 * eo(ki)), yb), YEL, 9, 26)
        pill(p, LC, yb + 70, "IN", ki, bg=YEL, size=40)
    kg = bump(t, WT(4, 10), WT(4, 10) + 0.3, WT(4, 13), WT(4, 13) + 0.2)
    if kg > 0:
        for side in (-1, 1):
            x = LC + side * 70
            p.arrow((x, Y3 - 150), (x, Y3 - 150 + 70 * eo(kg)), WHITE, 9, 26)
    kt = prog(t, WT(4, 13), WT(4, 13) + 0.3)
    if kt > 0:
        pill(p, LC - off, 1000, "GRIPS TIGHT", kt, bg=WHITE, size=36)
        tick(p, LC - off, 1066, 28, prog(t, WT(4, 13) + 0.2, WT(4, 13) + 0.5))
    # right: switch grooves -> legs curl out, then the staple pulls out
    if t < a5:
        q = (t * 1.6) % 1.0
        p.text((RC + off, Y3 + 10 - 10 * math.sin(t * 4)), "?", f2("anton", 150), (70, 86, 112))
    else:
        u = prog(t, a5, WT(5, 4) + 0.2)
        if 0 < u < 1:
            curved_arrow(p, RC, Y3 + TH3 * SC3 + 120, 120, 200, 200 + 140 * eo(u), SKY, 9, 28)
        kd2 = prog(t, WT(5, 5), WT(5, 10) + 0.35)
        loose = eo(prog(t, WT(6, 4), WT(6, 5) + 0.3)) * (1 - eo(prog(t, WT(6, 9), WT(6, 9) + 0.4)))
        pull = prog(t, WT(6, 9), WT(6, 15) + 0.1)
        section(p, RC, Y3, SC3, W3, TH3, eo(kd2), "out", pw=PW3, pull=pull, loose=loose, t=t, holes=pull >= 1)
        pill(p, RC, 470, "OTHER GROOVES", bump(t, a5, a5 + 0.3, WT(5, 10) - 0.2, WT(5, 10)), bg=SKY, size=34)
        pill(p, RC, 470, "OUTWARDS", bump(t, WT(5, 10), WT(5, 10) + 0.3, WT(6, 9) - 0.2, WT(6, 9)), bg=SKY, size=42)
        ko = bump(t, WT(5, 12), WT(5, 12) + 0.3, WT(6, 4) - 0.2, WT(6, 4))
        if ko > 0:
            yb = Y3 + TH3 * SC3 + 175
            for side in (-1, 1):
                p.arrow((RC + side * 70, yb), (RC + side * (70 + 90 * eo(ko)), yb), SKY, 9, 26)
            pill(p, RC, yb + 70, "AWAY", ko, bg=SKY, size=40)
        kl = bump(t, WT(6, 5), WT(6, 5) + 0.3, WT(6, 17), WT(6, 17) + 0.2)
        if kl > 0:
            pill(p, RC, 1000, "LOOSER HOLD", kl, bg=WHITE, size=36)
        kp = prog(t, WT(6, 9), WT(6, 9) + 0.3)
        if kp > 0:
            pill(p, RC, 470, "PULLS OUT", bump(t, WT(6, 9), WT(6, 9) + 0.3, WT(6, 15) - 0.1, WT(6, 15) + 0.1), bg=YEL, size=42)
            p.arrow((RC + 175, 700), (RC + 175, 700 - 120 * eo(kp)), YEL, 10, 30)
        kpin = prog(t, WT(6, 15), WT(6, 15) + 0.3)
        if kpin > 0:
            pill(p, RC, 470, "EASY AS A PIN", kpin, bg=YEL, size=40)
        kdm = prog(t, WT(6, 18), WT(6, 18) + 0.3)
        if kdm > 0:
            pill(p, RC, 1000, "LESS DAMAGE", kdm, bg=GREEN, size=36)
            tick(p, RC, 1066, 28, prog(t, WT(6, 18) + 0.2, WT(6, 18) + 0.5))

# ---------------- scene 4: pinning is for now; a 1930 patent ----------------
def page(p, cx, cy, ang, sc=1.0, label=None):
    c, s = math.cos(ang), math.sin(ang)
    def T(pts): return [(cx + (x * c - y * s) * sc, cy + (x * s + y * c) * sc) for x, y in pts]
    p.poly([(x + 8, y + 10) for x, y in T(rrpoly(-190, -250, 190, 250, 10))], (14, 22, 38))
    p.poly(T(rrpoly(-190, -250, 190, 250, 10)), PAPER)
    for j in range(9):
        y = -150 + j * 40
        xe = 140 if j % 3 != 2 else 40
        p.line(T([(-140, y), (xe, y)]), (196, 190, 178), 12 * sc)
    if label:
        p.line(T([(-140, -205), (20, -205)]), (120, 130, 150), 20 * sc)

def hourglass(p, cx, cy, h, t, k):
    if k <= 0: return
    h *= eback(clamp(k))
    w = h * 0.62
    ang = 0.0
    p.rr([cx - w / 2 - 12, cy - h / 2 - 16, cx + w / 2 + 12, cy - h / 2 + 4], 6, fill=BRASS)
    p.rr([cx - w / 2 - 12, cy + h / 2 - 4, cx + w / 2 + 12, cy + h / 2 + 16], 6, fill=BRASS)
    glass = (205, 228, 245)
    p.poly([(cx - w / 2, cy - h / 2 + 4), (cx + w / 2, cy - h / 2 + 4), (cx + 6, cy), (cx + w / 2, cy + h / 2 - 4), (cx - w / 2, cy + h / 2 - 4), (cx - 6, cy)], glass)
    lvl = 0.3 + 0.5 * ((t * 0.25) % 1.0)
    top = lvl * (h / 2 - 8)
    p.poly([(cx - w / 2 * (1 - lvl) + 4, cy - h / 2 + 8 + top), (cx + w / 2 * (1 - lvl) - 4, cy - h / 2 + 8 + top), (cx, cy - 4)], (240, 200, 110))
    pile = (1 - lvl) * 0.8 + 0.2
    p.poly([(cx - w / 2 * pile + 6, cy + h / 2 - 6), (cx + w / 2 * pile - 6, cy + h / 2 - 6), (cx, cy + h / 2 - 6 - pile * h * 0.32)], (240, 200, 110))
    p.line([(cx, cy - 2), (cx, cy + h / 2 - 8)], (240, 200, 110), 4)

def mini_curl(p, cx, cy, sc, mode):
    """Tiny staple-in-paper icon (for the patent's two options)."""
    with p.flat():
        p.rect([cx - 70 * sc, cy, cx + 70 * sc, cy + 18 * sc], fill=PAPER_D)
    w = 90
    yc = cy - 6 * sc
    legs = []
    for x, d in ((cx - w / 2 * sc, 1 if mode == "in" else -1), (cx + w / 2 * sc, -1 if mode == "in" else 1)):
        pts = [(x, yc), (x, cy + 18 * sc)] + [(x + d * px * sc * 0.55, cy + 18 * sc + py * sc * 0.55) for px, py in leg_path()[1:int(80 / 1.5)]]
        legs.append(pts)
    pts = list(reversed(legs[0])) + legs[1]
    p.line(pts, BLUEINK, 6 * sc)

@V.scene(7, 8)
def pinning(p, t, L):
    a7, e7 = L(7); a8, e8 = L(8)
    out = eio(prog(t, a8 - 0.35, a8 + 0.1))
    if out < 1:
        dy = 1200 * out
        kw = prog(t, WT(7, 2) - 0.1, WT(7, 2) + 0.25)
        if kw > 0:
            p.text((540, 470 + dy * 0.2), "PINNING", f2("anton", int(150 * eback(kw)) + 1), SKY)
        fan = eio(prog(t, e7 - 0.35, e7 + 0.05))
        for j in range(3):
            ang = (j - 1) * 0.03 + fan * (j - 1) * 0.28
            ox = fan * (j - 1) * 150
            kj = eback(prog(t, a7 - 0.3 + j * 0.12, a7 + 0.1 + j * 0.12))
            page(p, 540 + ox, 810 + dy + (1 - kj) * 600 + 6 * math.sin(t * 2.2 + j), ang + 0.015 * math.sin(t * 1.7 + j), 1.0)
        # the pin (staple) across the top-left corner, popping off at the end
        kk = prog(t, a7 + 0.4, a7 + 0.6)
        if kk > 0:
            fly = eo(prog(t, e7 - 0.45, e7 - 0.05))
            sx, sy = 540 - 128 - 120 * fly, 810 - 200 + dy - 260 * fly + 400 * fly * fly
            a = -0.7 - 2.0 * fly
            hx, hy = 62 * math.cos(a), 62 * math.sin(a)
            p.line([(sx - hx, sy - hy), (sx + hx, sy + hy)], INK, 18)
            p.line([(sx - hx, sy - hy), (sx + hx, sy + hy)], STAPLE, 11)
            if fly <= 0:
                for d in (-1, 1):
                    ex, ey = sx + d * hx, sy + d * hy
                    p.line([(ex, ey), (ex + d * 16 * math.cos(a), ey + d * 16 * math.sin(a))], (150, 160, 176), 6)
        kf = prog(t, WT(7, 13), WT(7, 13) + 0.3)
        hourglass(p, 905, 640 + dy, 170, t, kf)
        if kf > 0:
            pill(p, 905, 790 + dy, "FOR NOW", kf, bg=SKY, size=40)
    if out > 0:
        dy = 1200 * (1 - out)
        x0, y0, x1, y1 = 200, 420 + dy, 880, 1120 + dy
        p.shadow([x0, y0, x1, y1], 16, dy=14, blur=16, alpha=120)
        with p.flat():
            p.rr([x0, y0, x1, y1], 16, fill=OLDPAPER)
            p.rr([x0 + 16, y0 + 16, x1 - 16, y1 - 16], 10, outline=OLDPAPER_D, width=3)
        p.text((540, y0 + 72), "PATENT", f2("anton", 76), INK)
        p.text((540, y0 + 128), "STAPLING MACHINE", f2("dm", 30), (90, 84, 70))
        # blueprint-style line drawing of a stapler
        bx, by, bs = 300, y0 + 275, 0.8
        def BT(pts): return [(bx + x * bs, by + y * bs) for x, y in pts]
        outline(p, BT(rrpoly(0, 0, 600, 48, 18)), BLUEINK, 4)
        outline(p, BT(COVER_PTS), BLUEINK, 4)
        outline(p, BT(rrpoly(8, -50, 566, -12, 8)), BLUEINK, 3)
        px, py = BT([PIV])[0]
        p.circle(px, py, 10, outline=BLUEINK, width=3)
        ax0, ay0 = BT([(78, -2)])[0]
        p.circle(ax0, ay0, 30 + 4 * math.sin(t * 5), outline=STAMP, width=4)
        for j in range(2):
            yy = y0 + 345 + j * 26
            p.line([(260, yy), (820 - 160 * j, yy)], OLDPAPER_D, 8)
        kf = prog(t, WT(8, 8) - 0.1, WT(8, 8) + 0.2)
        if kf > 0:
            p.text((420, y0 + 460), "FILED", f2("anton", int(60 * eback(kf)) + 1), STAMP)
            big_number(p, t, WT(8, 8), 1930, cx=640, cy=y0 + 460, size=110, start=2026, dur=0.9, fill=STAMP)
            kb = prog(t, WT(8, 8) + 0.9, WT(8, 8) + 1.1)
            if kb > 0:
                p.rr([300, y0 + 398, 780, y0 + 522], 14, outline=STAMP, width=int(7 * eback(kb)) + 1)
        for j, (word, mode, tw) in enumerate((("CLINCHING", "in", WT(8, 13)), ("PINNING", "out", WT(8, 15)))):
            kr = prog(t, tw - 0.15, tw + 0.15)
            if kr <= 0: continue
            yy = y0 + 590 + j * 78 + (1 - eback(kr)) * 30
            with p.flat():
                p.rr([250, yy - 26, 302, yy + 26], 8, fill=WHITE, outline=INK, width=4)
            tick(p, 276, yy, 24, prog(t, tw, tw + 0.3))
            p.text((330, yy + 2), word, f2("anton", 50), INK, anchor="lm")
            mini_curl(p, 720, yy - 12, 0.7, mode)

# ---------------- scene 5: the third trick, tacking ----------------
TX, TSC = 90, 0.8
BOX_TOP = 900

@V.scene(9, 10)
def tacking(p, t, L):
    a9, e9 = L(9); a10, e10 = L(10)
    sw0, sw1 = WT(9, 9) - 0.1, WT(9, 14) + 0.5
    TSC = lerp(1.05, 0.8, eio(prog(t, sw0, sw1)))
    base_ang = -math.pi * eio(prog(t, sw0, sw1))
    kin = eback(prog(t, a9 - 0.3, a9 + 0.15))
    land = eio(prog(t, a10 - 0.25, WT(10, 3)))
    oy_air = 760
    TX = lerp(250, 90, eio(prog(t, sw0, sw1)))
    oy_land = BOX_TOP + 12 * TSC
    oy = lerp(oy_air, oy_land, land) + 4 * math.sin(t * 2.4) * (1 - land) + (1 - kin) * 700
    tp = WT(10, 4) - 0.1
    press = eio(prog(t, tp, tp + 0.2)) * (1 - eio(prog(t, tp + 1.2, tp + 1.6)))
    open_ang = 0.0 if land >= 1 else 0.0
    # the box slides in under it
    kb = eo(prog(t, a10 - 0.5, a10 + 0.1))
    if kb > 0:
        yoff = (1 - kb) * 500
        x0, x1 = 70, 1000
        p.rr([x0, BOX_TOP + yoff, x1, 1150 + yoff], 10, fill=CARD, shadow=True)
        with p.flat():
            p.rect([x0, BOX_TOP + yoff, x1, BOX_TOP + 26 + yoff], fill=CARD_L)
            p.rect([x0 + 360, BOX_TOP + yoff, x0 + 520, 1150 + yoff], fill=(214, 190, 150))
            p.line([(x0 + 10, BOX_TOP + 70 + yoff), (x1 - 10, BOX_TOP + 70 + yoff)], CARD_D, 4)
            p.rect([TX - 30, BOX_TOP - 6 + yoff, TX + 170, BOX_TOP + yoff], fill=WHITE)
    yb_press = press * 10 * TSC
    stapler_side(p, TX, oy + yb_press, TSC, open_ang=-0.0, base_ang=base_ang, t=t)
    # pills
    k3 = bump(t, WT(9, 4) - 0.1, WT(9, 4) + 0.2, WT(9, 8) - 0.2, WT(9, 8))
    if k3 > 0:
        pill(p, 540, 470, "3RD TRICK", k3, bg=YEL, size=60)
        sparkle(p, 330, 440, 22 * pulse(t, 0.6) + 6); sparkle(p, 750, 500, 18 * pulse(t + 0.3, 0.6) + 6)
    kbk = bump(t, WT(9, 9), WT(9, 9) + 0.3, a10 - 0.1, a10 + 0.1)
    if kbk > 0:
        pill(p, 540, 470, "BASE SWINGS BACK", kbk, bg=WHITE, size=50)
        pvx, pvy = TX + PIV[0] * TSC, oy + PIV[1] * TSC
        u = prog(t, sw0, sw1)
        if 0 < u < 1:
            curved_arrow(p, pvx, pvy, 300 * TSC, 180, 180 - 170 * eo(u), WHITE, 9, 28)
    # zoom: straight in
    kz = prog(t, tp + 0.05, tp + 0.4)
    def straight_view(q):
        cx, y0, sc, w = 330, 590, 1.0, 200
        with q.flat():
            q.rect([cx - 260, y0, cx + 260, y0 + 10], fill=WHITE)
            q.rect([cx - 260, y0 + 10, cx + 260, y0 + 200], fill=CARD)
            q.rect([cx - 260, y0 + 10, cx + 260, y0 + 26], fill=CARD_L)
            pts = [(cx - 260 + k * 13, y0 + 100 + 22 * math.sin(k * 1.1)) for k in range(41)]
            q.line(pts, CARD_D, 6)
            q.rect([cx - 260, y0 + 176, cx + 260, y0 + 200], fill=CARD_L)
        dd = eo(prog(t, tp + 0.05, tp + 0.5))
        yc = y0 - 6 - (1 - dd) * 160
        draw_wire(q, [(cx - w / 2, yc + 110), (cx - w / 2, yc), (cx + w / 2, yc), (cx + w / 2, yc + 110)], sc)
    zoom_bubble(p, 330, 590, 165, kz, straight_view, anchor=(TX + 10, BOX_TOP + 2))
    pill(p, 750, 530, "STRAIGHT IN", bump(t, WT(10, 4) + 0.1, WT(10, 4) + 0.4, WT(10, 11) - 0.2, WT(10, 11)), bg=YEL, size=44)
    pill(p, 750, 620, "BOX OR BOARD", bump(t, WT(10, 7), WT(10, 7) + 0.3, WT(10, 11) - 0.2, WT(10, 11)), bg=CARD_L, size=44)
    pill(p, 750, 530, "GENTLER", prog(t, WT(10, 11), WT(10, 11) + 0.3), bg=WHITE, size=48)
    pill(p, 750, 620, "STAPLE GUN", prog(t, WT(10, 14), WT(10, 14) + 0.3), bg=WHITE, size=48)

# ---------------- scene 6: your stapler? + follow ----------------
@V.scene(11, 12)
def outro(p, t, L):
    a11, e11 = L(11); a12, e12 = L(12)
    gone = eio(prog(t, a12 - 0.2, a12 + 0.15))
    if gone < 1:
        dy = -1150 * gone
        kin = eback(prog(t, a11 - 0.3, a11 + 0.1))
        open_ang = 0.17 + 0.03 * math.sin(t * 3)
        anchor = stapler_side(p, 230, 1050 + dy + (1 - kin) * 500, 1.15, open_ang=open_ang, glow=1.0, t=t, paper=0.0)
        def tv(q):
            ang = math.pi * (0.5 + 0.5 * math.sin((t - a11) * 1.6))
            anvil_top(q, 560, 640 + dy, 0.5, ang, t, hl_in=0.0, hl_out=1.0)
        zoom_bubble(p, 560, 640 + dy, 170, prog(t, a11, a11 + 0.4), tv, anchor=(anchor[0], anchor[1]))
        bob = 14 * abs(math.sin((t - a11) * 4))
        kq = eback(prog(t, a11 + 0.2, a11 + 0.6))
        if kq > 0:
            p.text((850, 520 - bob + dy), "?", f2("anton", int(170 * kq) + 1), YEL)
        pill(p, 540, 870 + dy, "USED THE 2ND SETTING?", prog(t, WT(11, 5), WT(11, 5) + 0.3), bg=YEL, size=46)
        comment_bubble(p, 210, 470 + dy, prog(t, P(11, 1), P(11, 1) + 0.3), t, sc0=0.55)
    fk = prog(t, a12 + 0.05, a12 + 0.4)
    if fk > 0:
        pill(p, 575, 620, "FOLLOW FOR MORE", fk, bg=WHITE, size=56)
        plus_button(p, 236, 620, fk, t, a12 + 0.05)
        p.text((540, 770), "EVERYDAY", f2("anton", int(110 * eback(fk)) + 1), WHITE)
        p.text((540, 900), "GENIUS", f2("anton", int(110 * eback(fk)) + 1), YEL)
        for i in range(7):
            x = 150 + i * 130
            u = ((t * 0.8 + i * 0.37) % 1.0)
            y = 990 + 140 * u * u
            r = eback(fk)
            a = 0.4 + i * 0.7 + t * 2
            hx, hy = 26 * r * math.cos(a), 26 * r * math.sin(a)
            p.line([(x - hx, y - hy), (x + hx, y + hy)], INK, 12)
            p.line([(x - hx, y - hy), (x + hx, y + hy)], STAPLE, 7)

# ---------------- sounds ----------------
@V.sounds
def cues(L):
    tw, tp = hook_times()
    out = [(0.15, "whoosh"), (0.4, "pop"), (WT(0, 3), "pop"), (WT(0, 3) + 0.1, "ding"), (ASK[0], "pop"), (FOLLOW[0], "pop")]
    out += [(tw + 0.05, "click"), (tw + 0.1, "pop"), (tw + 0.95, "pop"), (tp, "chunk"), (WT(1, 13), "pop"), (WT(1, 14) + 0.2, "thud")]
    a2, _ = L(2)
    out += [(a2 - 0.2, "pop"), (WT(2, 5), "pop"), (WT(2, 8), "pop"), (WT(2, 9), "pop"), (WT(2, 14), "click"), (WT(2, 16), "slide"),
            (WT(2, 18), "pop"), (WT(2, 19), "ding")]
    out += [(WT(3, 0), "pop"), (WT(3, 1), "thud"), (WT(3, 6), "chunk"), (WT(3, 8), "pop"), (WT(3, 12), "pop")]
    a4, _ = L(4); a5, _ = L(5)
    out += [(a4 + 0.15, "chunk"), (WT(4, 6), "pop"), (WT(4, 13), "pop"), (WT(4, 13) + 0.2, "ding"), (WT(4, 16), "pop")]
    out += [(a5, "click"), (WT(5, 5), "chunk"), (WT(5, 10), "pop"), (WT(5, 12), "pop")]
    out += [(WT(6, 5), "paper"), (WT(6, 9), "slide"), (WT(6, 15), "tink"), (WT(6, 18), "pop"), (WT(6, 18) + 0.2, "ding")]
    a7, e7 = L(7); a8, _ = L(8)
    out += [(a7 - 0.2, "paper"), (a7 + 0.45, "chunk"), (WT(7, 2), "pop"), (WT(7, 13), "pop"), (e7 - 0.4, "tink"), (e7 - 0.3, "paper")]
    out += [(a8 - 0.3, "whoosh"), (WT(8, 8), "stamp"), (WT(8, 8) + 0.9, "pop"), (WT(8, 13), "ding"), (WT(8, 15), "ding")]
    a9, _ = L(9); a10, _ = L(10)
    out += [(WT(9, 4), "pop"), (WT(9, 9), "pop"), (WT(9, 9) + 0.1, "whoosh"), (WT(9, 14) + 0.4, "thud"), (a10 - 0.4, "slide"), (WT(10, 3), "thud"),
            (WT(10, 4) - 0.1, "chunk"), (WT(10, 4) + 0.1, "pop"), (WT(10, 7), "pop"), (WT(10, 11), "pop")]
    a11, _ = L(11); a12, _ = L(12)
    out += [(a11, "pop"), (a11 + 0.2, "boing"), (WT(11, 5), "pop"), (P(11, 1), "pop"), (a12 + 0.05, "pop")]
    return out

if __name__ == "__main__":
    V.main()
