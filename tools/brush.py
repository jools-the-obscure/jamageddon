"""Paint for the scenery: a picture of 160 pixels by 200 lines (a pixel is twice as wide as a line is high), shaded by mixing dots of
the eight real colours. All of the art is original.
A picture is painted in real colours, 0 to 7. Dots that change by themselves are put on with twinkle(), which gives each different sequence
of colours a logical colour of its own from 9 up; finish() then turns black into logical colour 8, which never changes."""
import math, random
k, r, g, y, b, m, c, w = range(8)
SLOTS = [0, 9, 10, 11, 12, 13, 14, 15]                           # what may change: 1 to 8 are red to white, and black
GROUND = 184
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
PAIR = [[0, 4], [6, 2], [1, 5], [7, 3]]                          # repeats every two pixels, a byte: skies in this pack small, and a cloud can drift across them

class Pic:
    def __init__(s, back=k, every=5):
        s.p = [[back] * 160 for _ in range(200)]; s.seqs = []; s.every = every
    def dot(s, x, yy, col):
        x, yy = int(x), int(yy)
        if 0 <= x < 160 and 0 <= yy < 200:
            v = col(x, yy) if callable(col) else col
            if v is not None: s.p[yy][x] = v
    def twinkle(s, x, yy, seq):
        """a dot that goes through colours in turn; None is whatever is behind it"""
        x, yy = int(x), int(yy)
        if not (0 <= x < 160 and 0 <= yy < 200) or s.p[yy][x] > 7: return
        q = tuple(s.p[yy][x] if v is None else v for v in seq)
        if q not in s.seqs: s.seqs.append(q); assert len(s.seqs) <= 7, s.seqs
        s.p[yy][x] = 9 + s.seqs.index(q)
    def finish(s):
        s.p = [[v or 8 for v in q] for q in s.p]
        s.cols = [q[0] for q in s.seqs]; s.cols = [k] + s.cols + [k] * (7 - len(s.cols))
        n = math.lcm(*map(len, s.seqs)) if s.seqs else 0
        s.cycle = (s.every, SLOTS[1:1 + len(s.seqs)], [[q[i % len(q)] for q in s.seqs] for i in range(n)]) if n > 1 else None
        return s
    def box(s, x0, y0, x1, y1, col):
        for yy in range(int(y0), int(y1)):
            for x in range(int(x0), int(x1)): s.dot(x, yy, col)
    def disc(s, cx, cy, ry, col, edge=None, rx=None):
        """a round thing ry lines high from its middle; edge is an outline colour"""
        rx = rx or ry / 2
        for yy in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = math.hypot((x + .5 - cx) / rx, (yy + .5 - cy) / ry)
                if d <= 1: s.dot(x, yy, edge if edge is not None and d > 1 - 1.3 / rx else col)
    def poly(s, pts, col, edge=None):
        ys = [q[1] for q in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
                if (ya <= yy + .5) != (yb <= yy + .5): xs.append(xa + (yy + .5 - ya) * (xb - xa) / (yb - ya))
            xs.sort()
            for a, z in zip(xs[::2], xs[1::2]): s.box(round(a), yy, round(z), yy + 1, col)
        if edge is not None:
            for p, q in zip(pts, pts[1:] + pts[:1]): s.line(*p, *q, edge)
    def line(s, xa, ya, xb, yb, col, thick=1):
        n = int(max(abs(xb - xa), abs(yb - ya))) or 1
        for i in range(n + 1):
            for t in range(thick): s.dot(round(xa + (xb - xa) * i / n) + t, round(ya + (yb - ya) * i / n), col)
    def under(s, top, col, foot=GROUND, edge=None, step=1):
        """everything below a line that is a function of x"""
        for x in range(160):
            a = int(top(x // step * step)); s.box(x, a, x + 1, foot, col)
            if edge is not None: s.box(x, a, x + 1, a + 2, edge)

def mix(one, two): return lambda x, yy: one if (x + yy) % 2 else two
def lvl(x, yy): return (BAYER[yy // 2 % 4][x % 4] + .5) / 16
def flat(x, yy): return (PAIR[yy // 2 % 4][x % 2] + .5) / 8
def ramp(cols, t, x, yy, at=lvl):
    """t from 0 to 1 along a list of colours"""
    t = min(.9999, max(0, t)) * (len(cols) - 1); i = int(t)
    return cols[i + 1] if t - i > at(int(x), int(yy)) else cols[i]
def down(cols, a, z, at=flat): return lambda x, yy: ramp(cols, (yy - a) / (z - a), x, yy, at)
def across(cols, a, z): return lambda x, yy: ramp(cols, (x - a) / (z - a), x, yy)
def ball(cols, cx, cy, ry, lx=-.4, ly=-.45):
    return lambda x, yy: ramp(cols, math.hypot((x + .5 - cx) * 2 / ry - lx, (yy - cy) / ry - ly) / 1.55, x, yy)
def wood(x0): return lambda x, yy: ramp((y, y, r), .1 + .5 * ((x * 3 + yy * 7) % 11 / 11) + (yy % 8) / 14, x, yy)

# ---- things in more than one picture
def puff(s, x, yy, scale=1, cols=(w, w, c)):
    foot = yy + 9 * scale
    for dx, dy, q in ((0, 1, 8), (7, -5, 11), (15, -1, 10), (22, 2, 7)):
        cx, cy, q = x + dx * scale, yy + dy * scale, q * scale
        for v in range(int(cy - q), int(foot)):
            for u in range(int(cx - q / 2), int(cx + q / 2) + 1):
                if math.hypot((u + .5 - cx) * 2, v - cy) <= q or (v > cy and abs(u + .5 - cx) * 2 < q): s.dot(u, v, ramp(cols, (v - yy + 10 * scale) / (19 * scale), u, v, flat))
def glow(s, cx, cy, near, far, col, box=(0, 0, 160, 200)):
    """light round a thing, thinning out with the distance"""
    for yy in range(max(box[1], int(cy - far)), min(box[3], int(cy + far))):
        for x in range(max(box[0], int(cx - far / 2)), min(box[2], int(cx + far / 2))):
            d = math.hypot((x + .5 - cx) * 2, yy - cy)
            if near < d < far and (d - near) / (far - near) < lvl(x, yy): s.dot(x, yy, col)
def moon(s, cx, cy, q, cols=(w, w, y, y), spots=r):
    s.disc(cx, cy, q, ball(cols, cx, cy, q)); base = cols[-1]
    for dx, dy, z in ((3, -6, 5), (-5, 7, 4), (4, 10, 3), (-4, -8, 2)): s.disc(cx + dx * q / 19, cy + dy * q / 19, z * q / 19, lambda u, v: spots if (u + v // 2) % 2 else base)
def stars(s, n, low, seed, back=k, big=()):
    q = random.Random(seed)
    for _ in range(n):
        x, yy = q.randrange(160), q.randrange(8, low)
        if s.p[yy][x] == back: s.dot(x, yy, q.choice((w, c, c, b)))
    for x, yy in big: s.box(x, yy - 2, x + 1, yy + 3, w); s.dot(x - 1, yy, c); s.dot(x + 1, yy, c)
def rope(s, berry=r):
    """a bramble round the picture: a winding stem with leaves and berries, on black"""
    art = ".g.. .g.. g... g.g. gggg .ggg .g.. ..g. ..g. .rr. rmrr rrrr .rr. ..g. .g.. .g.. g.g. gggg ggg. .g.. ..g. ..g. ..g. .g..".split()
    for yy in range(200):
        for i in range(4): v = dict(g=g, r=berry, m=w).get(art[yy % 24][i], k); s.dot(i, yy, v); s.dot(159 - i, yy, v)
        s.dot(4, yy, k); s.dot(155, yy, k)
    for x in range(4, 156):
        n = x % 12; v = [2, 3, 4, 4, 3, 2, 1, 1, 2, 3, 3, 2][n]
        s.box(x, 0, x + 1, 9, k); s.box(x, v, x + 1, v + 2, g)
        if n in (0, 1): s.box(x, v - 1, x + 1, v + 4, berry); s.dot(x, v, w if n == 0 else berry)
        if n in (5, 6): s.box(x, v + 1, x + 1, v + 5 - (n == 6), g)
def fir(s, x, foot, high, wide, tiers=5, lights=(), snow=False, cols=(g, g, g, k, k)):
    """a fir tree: tiers of drooping boughs, lit from the left"""
    s.box(x - 1, foot - high * .1, x + 2, foot, r); s.box(x + 1, foot - high * .1, x + 2, foot, k)
    for i in range(tiers):
        top = foot - high + high * .875 / tiers * i; bot = top + high * 1.5 / tiers; half = wide * (.3 + .7 / tiers * (i + 1))
        for yy in range(int(top), int(bot) + 1):
            t = max(0, (yy - top) / (bot - top)); reach = half * t ** .85
            for u in range(int(-reach) - 1, int(reach) + 2):
                sag = min(5, high * .06); droop = bot - sag + sag * abs(math.sin(u * .9 + i))
                if yy > droop + 1: continue
                edge = yy >= droop or abs(u) > reach
                white = snow and (u < 0 and u < -reach + 2 + reach * .3 * (yy % 3 > 0) or t < .2)
                s.dot(x + u, yy, k if edge else w if white else ramp(cols, .5 + u / half * .45 + (t - .5) * .55 + .2 * math.sin(u * 1.7 + yy * .9), x + u, yy))
        for j in range(2 + i if lights and i < 3 else 0):                                       # glass balls on the boughs
            u = (j + .5) / (2 + i) * 2 - 1; cx = round(x + u * half * .78); cy = round(top + (bot - top) * (.62 + .2 * abs(u)))
            col = lights[(i * 2 + j) % len(lights)]
            s.box(cx - 1, cy - 1, cx + 3, cy + 5, k)
            for a, z, d, e in ((cx, cy - 1, 2, 6), (cx - 1, cy, 4, 4)):
                for v in range(z, z + e):
                    for h in range(a, a + d): s.dot(h, v, k); s.twinkle(h, v, col) if isinstance(col, tuple) else s.dot(h, v, col)
            s.box(cx, cy, cx + 1, cy + 2, w)

def sheet(places, name, wide):
    """all the pictures on one page, to look at"""
    from PIL import Image
    S = Image.new("RGB", (wide * 490, -(-len(places) // wide) * 310))
    for i, f in enumerate(places):
        q = f(); real = list(range(8)) + [0] * 8; real[8:16] = [0] + q.cols[1:]
        im = Image.new("RGB", (160, 200)); im.putdata([((v & 1) * 255, (v >> 1 & 1) * 255, (v >> 2 & 1) * 255) for z in q.p for v in (real[n] for n in z)])
        S.paste(im.resize((480, 300), 0), (i % wide * 490, i // wide * 310))
    S.save(name)
