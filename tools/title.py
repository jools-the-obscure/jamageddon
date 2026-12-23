"""The loading screen: 160 pixels by 256 lines in the eight plain colours, a pixel twice as wide as a line is high.
All of it is original and drawn here. Run it by itself to get a look: title.py out.png (needs PIL)."""
import math, sys
from release import NAME
from brush import Pic, mix, k, r, g, y, b, m, c, w
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def fade(one, two, y0, y1):
    """one at line y0 turning into two at y1"""
    return lambda x, yy: two if (yy - y0) / (y1 - y0) * 16 > BAYER[yy // 2 % 4][x % 4] + .5 else one
def ball(cx, cy, ry, lit, mid, dark):
    """round shading, light from the top left"""
    def col(x, yy):
        d = math.hypot((x - cx) * 2 + ry * .4, yy - cy + ry * .45) / ry; t = BAYER[yy // 2 % 4][x % 4] / 16
        return lit if d < .22 else (mid if d + t * .5 < 1.12 else dark)
    return col
class Big(Pic):
    def __init__(s): s.p = [[k] * 160 for _ in range(256)]
    def dot(s, x, yy, col):
        if 0 <= x < 160 and 0 <= yy < 256:
            v = col(x, yy) if callable(col) else col
            if v is not None: s.p[yy][x] = v
    def blob(s, pts, col, edge=k):
        s.poly(pts, col)
        for p, q in zip(pts, pts[1:] + pts[:1]): s.line(*p, *q, edge)
def bez(p0, p1, p2, n=12): return [tuple((1 - t) ** 2 * u + 2 * t * (1 - t) * v + t * t * z for u, v, z in zip(p0, p1, p2)) for t in (i / n for i in range(n + 1))]

# the letters, in a box 16 wide and 44 high: outlines, then holes
LETTERS = dict(
    W=[[(0, 0), (4, 0), (5, 27), (7, 12), (10, 12), (12, 27), (13, 0), (17, 0), (14, 44), (10, 44), (8.5, 28), (7, 44), (3, 44)]],
    I=[[(1, 0), (9, 0), (9, 8), (7, 8), (7, 36), (9, 36), (9, 44), (1, 44), (1, 36), (3, 36), (3, 8), (1, 8)]],
    N=[[(0, 0), (4, 0), (11, 25), (11, 0), (15, 0), (15, 44), (11, 44), (4, 19), (4, 44), (0, 44)]],
    D=[[(0, 0), (9, 0), (15, 11), (15, 33), (9, 44), (0, 44)], [(4, 9), (8, 9), (11, 15), (11, 29), (8, 35), (4, 35)]],
    F=[[(0, 0), (14, 0), (14, 9), (4, 9), (4, 18), (11, 18), (11, 27), (4, 27), (4, 44), (0, 44)]],
    A=[[(5, 0), (11, 0), (16, 44), (12, 44), (11, 34), (5, 34), (4, 44), (0, 44)], [(8, 10), (10, 26), (6, 26)]],
    L=[[(0, 0), (4, 0), (4, 35), (13, 35), (13, 44), (0, 44)]],
    B=[[(0, 0), (9, 0), (14, 7), (14, 16), (11, 21), (15, 27), (15, 37), (10, 44), (0, 44)], [(4, 9), (8, 9), (10, 12), (8, 17), (4, 17)], [(4, 26), (9, 26), (11, 30), (9, 35), (4, 35)]],
    C=[[(5, 0), (14, 0), (14, 9), (7, 9), (4, 14), (4, 30), (7, 35), (14, 35), (14, 44), (5, 44), (0, 34), (0, 10)]],
    E=[[(0, 0), (13, 0), (13, 9), (4, 9), (4, 18), (11, 18), (11, 26), (4, 26), (4, 35), (13, 35), (13, 44), (0, 44)]],
    G=[[(5, 0), (14, 0), (14, 9), (7, 9), (4, 14), (4, 30), (7, 35), (10, 35), (10, 29), (7, 29), (7, 21), (14, 21), (14, 44), (5, 44), (0, 34), (0, 10)]],
    H=[[(0, 0), (4, 0), (4, 18), (11, 18), (11, 0), (15, 0), (15, 44), (11, 44), (11, 27), (4, 27), (4, 44), (0, 44)]],
    J=[[(8, 0), (12, 0), (12, 35), (8, 44), (3, 44), (0, 38), (0, 29), (4, 29), (4, 34), (6, 35), (8, 32)]],
    K=[[(0, 0), (4, 0), (4, 16), (10, 0), (15, 0), (9, 20), (15, 44), (10, 44), (6, 28), (4, 32), (4, 44), (0, 44)]],
    M=[[(0, 0), (4, 0), (8.5, 17), (13, 0), (17, 0), (17, 44), (13, 44), (13, 18), (10, 31), (7, 31), (4, 18), (4, 44), (0, 44)]],
    O=[[(5, 0), (10, 0), (15, 11), (15, 33), (10, 44), (5, 44), (0, 33), (0, 11)], [(6, 9), (9, 9), (11, 14), (11, 30), (9, 35), (6, 35), (4, 30), (4, 14)]],
    P=[[(0, 0), (10, 0), (14, 8), (14, 20), (10, 28), (4, 28), (4, 44), (0, 44)], [(4, 9), (8, 9), (10, 12), (10, 16), (8, 19), (4, 19)]],
    Q=[[(5, 0), (10, 0), (15, 11), (15, 44), (11, 44), (10, 40), (8, 44), (5, 44), (0, 33), (0, 11)], [(6, 9), (9, 9), (11, 14), (11, 30), (9, 35), (6, 35), (4, 30), (4, 14)]],
    R=[[(0, 0), (10, 0), (14, 8), (14, 18), (11, 25), (15, 44), (11, 44), (7, 27), (4, 27), (4, 44), (0, 44)], [(4, 9), (8, 9), (10, 12), (10, 15), (8, 18), (4, 18)]],
    S=[[(5, 0), (14, 0), (14, 9), (6, 9), (4, 12), (6, 17), (10, 18), (14, 25), (14, 36), (9, 44), (0, 44), (0, 35), (8, 35), (10, 32), (8, 27), (4, 26), (0, 19), (0, 8)]],
    T=[[(0, 0), (14, 0), (14, 9), (9, 9), (9, 44), (5, 44), (5, 9), (0, 9)]],
    U=[[(0, 0), (4, 0), (4, 31), (6, 35), (9, 35), (11, 31), (11, 0), (15, 0), (15, 34), (10, 44), (5, 44), (0, 34)]],
    V=[[(0, 0), (4, 0), (8, 29), (12, 0), (16, 0), (10, 44), (6, 44)]],
    X=[[(0, 0), (5, 0), (8, 14), (11, 0), (16, 0), (11, 22), (16, 44), (11, 44), (8, 30), (5, 44), (0, 44), (5, 22)]],
    Y=[[(0, 0), (4, 0), (7.5, 17), (11, 0), (15, 0), (9.5, 27), (9.5, 44), (5.5, 44), (5.5, 27)]],
    Z=[[(0, 0), (14, 0), (14, 9), (5, 35), (14, 35), (14, 44), (0, 44), (0, 35), (9, 9), (0, 9)]])
WIDTH = dict(W=17, I=10, N=15, D=15, F=14, A=16, L=13, B=15, C=14, E=13, G=14, H=15, J=12, K=15, M=17, O=15, P=14, Q=15, R=15, S=14, T=14, U=15, V=16, X=16, Y=15, Z=14)
def inside(pts, x, yy):
    v = False
    for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
        if (ya <= yy) != (yb <= yy) and x < xa + (yy - ya) * (xb - xa) / (yb - ya): v = not v
    return v
def logo(s, word, top, face=((w, y), (y, g)), side=(r, m)):
    # a long name gets narrower letters, closer together
    squash, gap = next((q, v) for q, v in ((1, 4), (1, 3), (.92, 3), (.85, 2), (.75, 2)) if sum(round(WIDTH[z] * q) for z in word) + v * (len(word) - 1) <= 148)
    wide = sum(round(WIDTH[q] * squash) for q in word) + gap * (len(word) - 1); left = (160 - wide) // 2; ink = set()
    for q in word:
        for x in range(round(WIDTH[q] * squash) + 1):
            rise = round(9 * math.sin(math.pi * (left + x) / 160))       # the word arches
            for yy in range(44):
                hit = [inside(z, (x + .5) / squash, yy + .5) for z in LETTERS[q]]
                if hit[0] and not any(hit[1:]): ink.add((left + x, top + yy - rise))
        left += round(WIDTH[q] * squash) + gap
    deep = {(x + d, yy + 2 * d) for x, yy in ink for d in (0, 1, 2, 3)}
    for x, yy in deep:                                                    # black round everything
        for dx in (-1, 0, 1):
            for dy in (-2, -1, 0, 1, 2): s.dot(x + dx, yy + dy, k)
    for x, yy in deep: s.dot(x, yy, mix(*side))
    for x, yy in ink:
        for dx, dy in ((1, 0), (0, 1), (0, 2), (1, 1), (1, 2)): s.dot(x + dx, yy + dy, k)
    for x, yy in ink:
        rise = round(9 * math.sin(math.pi * x / 160)); v = yy + rise - top
        s.dot(x, yy, w if (x - 1, yy) not in ink or (x, yy - 2) not in ink else fade(*face[0], 0, 16)(x, v) if v < 16 else fade(*face[1], 20, 46)(x, v))
    return ink

def orange(s, cx, cy, ry):
    s.disc(cx, cy, ry + 1.5, k); s.disc(cx, cy, ry, lambda x, yy: (w if math.hypot((x - cx) * 2 + ry * .4, yy - cy + ry * .5) < ry * .2 else
        ((y if (x + yy // 2) % 2 else r) if math.hypot((x - cx) * 2 + ry * .35, yy - cy + ry * .4) < ry * (.75 + BAYER[yy // 2 % 4][x % 4] / 40) else (r if (x + yy // 2) % 4 else y))))
    s.blob([(cx, cy - ry + 1), (cx + ry * .25, cy - ry - 7), (cx + ry * .65, cy - ry - 8), (cx + ry * .45, cy - ry)], g)
def melon(s, cx, cy, ry):
    rx = ry * .62
    def col(x, yy):
        u = (x + .5 - cx) / rx; v = (yy - cy) / ry; q = u / max(.15, math.sqrt(max(0, 1 - v * v)))
        band = math.sin(q * 7 + math.sin(yy / 2.5) * .5)
        return w if math.hypot(u + .4, v + .5) < .13 else g if band > -.1 else (k if u > .1 or band < -.75 else mix(g, k)(x, yy // 2))
    s.disc(cx, cy, ry + 1.5, k, rx=rx + 1); s.disc(cx, cy, ry, col, rx=rx)
def pomegranate(s, cx, cy, ry):
    s.blob([(cx - 3, cy - ry + 3), (cx - 6, cy - ry - 11), (cx - 2, cy - ry - 5), (cx, cy - ry - 13), (cx + 2, cy - ry - 5), (cx + 6, cy - ry - 11), (cx + 3, cy - ry + 3)], r)
    s.disc(cx, cy, ry + 1.5, k); s.disc(cx, cy, ry, ball(cx, cy, ry, w, r, m))
def banana(s, cx, cy, size, turn=0):
    q = bez((-15, -9), (0, 25), (15, -9)) + bez((13, -11), (0, 6), (-13, -11))[0:]
    a = math.cos(turn) * size, math.sin(turn) * size
    pts = [(cx + (u * a[0] - v * a[1]) / 2, cy + u * a[1] + v * a[0]) for u, v in q]
    s.blob(pts, y)
    low = [(cx + (u * a[0] - v * a[1]) / 2, cy + u * a[1] + v * a[0]) for u, v in bez((-12, -5), (0, 21), (12, -5))]
    for p, z in zip(low, low[1:]): s.line(*p, *z, lambda x, yy: r if (x + yy) % 2 else y)
    for u, v in ((-14, -9), (14, -9)):
        x, yy = cx + (u * a[0] - v * a[1]) / 2, cy + u * a[1] + v * a[0]; s.box(x - 1, yy - 1, x + 1, yy + 2, k)
def jar(s, cx, bottom, wide, high):
    x0, x1, top = cx - wide // 2, cx + wide // 2, bottom - high
    s.box(x0 - 1, top + 5, x1 + 1, bottom + 1, k); s.box(x0, top + 7, x1, bottom - 1, lambda x, yy: r if (x + yy // 2) % 3 else m)
    s.box(x0 + 1, top + 9, x0 + 2, bottom - 4, w)
    s.box(x0 + 2, top + high * .45, x1 - 1, bottom - 5, w); s.box(x0 + 3, top + high * .6, x1 - 2, top + high * .6 + 2, k)
    s.box(x0 - 1, top - 2, x1 + 1, top + 7, k); s.box(x0, top, x1, top + 5, lambda x, yy: w if (x + yy // 2) % 2 else c)
def wood(x, yy): return y if (yy // 2 + (x // 5) * 3) % 5 else r
def plank(s, pts): s.blob(pts, wood)
def crate(s, x0, y0, x1, y1):
    s.box(x0, y0, x1, y1, k); s.box(x0 + 1, y0 + 2, x1 - 1, y1 - 2, wood)
    s.box(x0 + 3, y0 + 6, x1 - 3, y1 - 6, r)
    for d in (0, 1): s.line(x0 + 3 + d, y0 + 6, x1 - 5 + d, y1 - 7, y); s.line(x1 - 5 + d, y0 + 6, x0 + 3 + d, y1 - 7, y)
def star(s, cx, cy, big, col, points=9, spin=0):
    pts = []
    for i in range(points * 2):
        a = i * math.pi / points + spin; q = big if i % 2 == 0 else big * .5; pts.append((cx + math.cos(a) * q / 2, cy + math.sin(a) * q))
    s.blob(pts, col)

def draw():
    s = Big()
    # sunset
    for y0, y1, one, two in ((0, 40, k, b), (40, 84, b, m), (84, 122, m, r), (122, 176, r, y)): s.box(0, y0, 160, y1, fade(one, two, y0, y1))
    for i in range(26):
        x, yy = (i * 61 + 7) % 160, (i * 29) % 34 + 1; s.dot(x, yy, w)
    s.disc(104, 146, 44, lambda x, yy: None if yy > 128 and (yy - 128) % 12 < (yy - 122) / 9 else fade(w, y, 100, 140)(x, yy))
    # hills and an orchard far away
    for x in range(160):
        h = 170 - 9 * math.sin(x / 21 + 2) - 4 * math.sin(x / 8); s.box(x, h, x + 1, 224, mix(b, k)); s.box(x, h, x + 1, h + 2, k)
    for x in range(160):
        h = 188 - 8 * math.sin(x / 30 + .4); s.box(x, h, x + 1, 224, fade(g, k, 176, 240)); s.box(x, h, x + 1, h + 2, k)
    for x, yy in ((4, 176), (92, 184)):
        s.box(x - 1, yy, x + 1, yy + 13, k); s.disc(x, yy - 5, 11, k); s.disc(x, yy - 6, 9, mix(g, k)); s.disc(x - 1, yy - 9, 5, g)
    # the tower, coming down
    crate(s, 104, 194, 120, 222); crate(s, 138, 194, 154, 222)
    plank(s, [(100, 185), (158, 185), (158, 194), (100, 194)])
    jar(s, 129, 221, 12, 22)
    plank(s, [(108, 144), (112, 143), (113, 185), (109, 185)]); plank(s, [(141, 141), (146, 143), (141, 185), (136, 184)])
    jar(s, 125, 184, 14, 28)
    plank(s, [(104, 143), (152, 126), (154, 133), (106, 151)])
    # the jar on top gets it
    star(s, 126, 113, 34, r, 11, .1); star(s, 126, 113, 27, y, 11, .3); star(s, 126, 113, 15, w, 8)
    for x, yy, d in ((104, 92, 2), (146, 88, 2), (150, 108, 3), (139, 80, 2), (112, 80, 3), (103, 122, 2), (148, 122, 2)):
        s.blob([(x, yy), (x + d, yy - 5), (x + d + 1, yy + 3)], c)
    s.blob([(135, 90), (145, 82), (147, 89), (137, 97)], mix(w, c))                 # its lid
    # where the orange came from
    for i in range(1, 17):
        t = i / 17; x, yy = 30 + 74 * t, 142 - 118 * t * (1 - t) * 1.05 - 26 * t
        if i > 5: s.disc(x, yy, 1.2 + t * 2.2, w if i % 2 else y)
    orange(s, 109, 108, 17)
    # the banana on its way back
    for i in range(7): s.box(42 + i * 6, 108 + i * i * .8, 43 + i * 6, 110 + i * i * .8, c if i % 2 else w)
    banana(s, 25, 96, 1.15, .5)
    # the sling
    fork = lambda x, yy: y if (x * 3 + yy // 3) % 7 < 3 else r
    s.blob([(24, 224), (24, 186), (12, 160), (10, 132), (15, 130), (18, 154), (28, 172), (38, 152), (40, 128), (45, 130), (43, 158), (33, 186), (33, 224)], fork)
    s.line(25, 188, 25, 222, y); s.line(12, 134, 14, 158, y); s.line(41, 132, 40, 154, y)
    for d in range(4): s.line(12, 137 + d, 27, 151 + d, k if d in (0, 3) else w); s.line(43, 135 + d, 28, 151 + d, k if d in (0, 3) else w)
    s.blob([(23, 147), (33, 147), (31, 158), (25, 158)], m)
    # the rest of the crop, waiting
    melon(s, 58, 204, 19); pomegranate(s, 80, 210, 13); banana(s, 8, 211, 1.0, -.25); orange(s, 45, 214, 9)
    for x in range(0, 160, 3): h = 5 + (x * 7) % 6; s.line(x, 224, x + (x % 3) - 1, 224 - h, g if x % 2 else k)
    logo(s, NAME, 24)
    s.box(0, 224, 160, 256, k); s.box(0, 224, 160, 226, g)
    return s
def stamp(s, rows, x, yy, sx, sy):
    """a small drawing made of letters, each sx pixels by sy lines"""
    for j, q in enumerate(rows.split()):
        for i, ch in enumerate(q):
            if ch != ".": s.box(x + i * sx, yy + j * sy, x + (i + 1) * sx, yy + (j + 1) * sy, mix(r, y) if ch == "n" else mix(w, r) if ch == "p" else dict(zip("krgybmcw", range(8)))[ch])
def cane(s, pts):
    s.blob(pts, lambda x, yy: r if (x * 2 + yy) // 5 % 2 else w)
def present(s, x0, y0, x1, y1, box, ribbon):
    s.box(x0, y0, x1, y1, k); s.box(x0 + 1, y0 + 2, x1 - 1, y1 - 2, box); mid = (x0 + x1) // 2
    s.box(mid - 1, y0 + 2, mid + 1, y1 - 2, ribbon); s.box(x0 + 1, (y0 + y1) // 2 - 2, x1 - 1, (y0 + y1) // 2 + 2, ribbon)
def pie(s, cx, bottom, wide, high):
    top = bottom - high
    s.blob([(cx - wide / 2, top + high * .45), (cx + wide / 2, top + high * .45), (cx + wide * .36, bottom), (cx - wide * .36, bottom)], lambda x, yy: w if x % 3 else c)
    s.blob([(cx - wide / 2 - 1, top + high * .48), (cx - wide * .38, top + high * .2), (cx - wide * .15, top + high * .06), (cx + wide * .15, top + high * .06), (cx + wide * .38, top + high * .2), (cx + wide / 2 + 1, top + high * .48)], mix(y, r))
    star(s, cx, top + high * .22, high * .2, y, 5, -math.pi / 2)
SANTA = """......rrrr...... ....rrrrrrrr.... ...rrrrrrrrww... ..rrrrrrrrrwww.. .wwwwwwwwww.ww.. .wwwwwwwwwwk.... .kppkppkppk..... .kpppprrppk.....
    .wwwwwwwwww..... .wwwwkkwwww..... krwwwwwwwwrk.... krrwwwwwwrrrk... krrrwwwwrrrrkw.. krrrrwwrrrrrrwwk krrrrwwrrrrkkwwk kkkkkyykkkkk.kk."""
DEER = """y..y..y..y.. yy.y..y.yy.. .yyy..yyy... ...y..y..... ..kkkkkk.... knnnnnnnnk.. .knnnnnnk... .knwknwknk.. .knnnnnnnk.. ..knnnnnnk.. ..knwwrrwk..
    ..kwwwrrwk.. ...kwwwwk... ....kkkk...."""
def pine(s, x, foot, high, white=True):
    s.box(x - 1, foot - high * .12, x + 2, foot, r)
    n = 4
    for i in range(n):
        top = foot - high + high * .2 * i; bot = top + high * (.24 + .05 * i); half = high * (.1 + .062 * i)
        s.poly([(x, top), (x + half, bot), (x - half, bot)], g, 8)
        if white:
            s.line(x, top, x - half, bot, w); s.line(x, top + 1, x - half, bot + 1, w)
def xdraw():
    from font import glyph
    s = Big()
    for y0, y1, one, two in ((0, 70, k, b), (70, 150, b, m), (150, 190, m, r)): s.box(0, y0, 160, y1, fade(one, two, y0, y1))
    s.disc(134, 98, 24, w); s.disc(130, 92, 5, c); s.disc(139, 106, 6, c); s.disc(137, 88, 3, c)
    for x in range(160):
        h = 172 - 10 * math.sin(x / 23 + 1) - 4 * math.sin(x / 7); s.box(x, h, x + 1, 224, mix(b, c)); s.box(x, h, x + 1, h + 4, w)
    for x in range(160): h = 196 - 7 * math.sin(x / 27 + .4); s.box(x, h, x + 1, 224, lambda u, v: c if (u * 5 + v * 3) % 13 == 0 else w)
    for x, f, q in ((57, 196, 40), (70, 200, 50), (92, 196, 34)):                         # trees
        s.box(x - 1, f - 6, x + 1, f, r)
        for i in range(4):
            top = f - q + q * .2 * i; bot = top + q * .3; half = q * (.1 + .06 * i)
            s.blob([(x, top), (x + half, bot), (x - half, bot)], g); s.line(x, top + 1, x - half + 1, bot, w)
            for u in range(int(x - half + 3), int(x + half), 4): s.box(u, bot - 4, u + 1, bot - 2, (r, y, m, c)[(u + i) % 4])
    # the tower of presents, coming down
    present(s, 104, 196, 121, 224, m, y); present(s, 137, 196, 154, 224, b, y); pie(s, 129, 223, 13, 17)
    cane(s, [(100, 187), (158, 187), (158, 196), (100, 196)])
    cane(s, [(108, 150), (112, 149), (113, 187), (109, 187)]); cane(s, [(142, 147), (147, 149), (142, 187), (137, 186)])
    pie(s, 125, 186, 20, 24); cane(s, [(104, 148), (152, 132), (154, 139), (106, 156)])
    star(s, 126, 122, 30, r, 11, .1); star(s, 126, 122, 24, y, 11, .3); star(s, 126, 122, 13, w, 8)
    for x, yy in ((108, 100), (146, 104), (152, 122), (117, 92), (104, 134)): s.blob([(x, yy), (x + 3, yy - 5), (x + 5, yy + 2)], mix(y, r))
    # Father Christmas arrives by sled
    for i in range(9): s.box(38 + i * 5, 150 - 5.2 * i + i * i * .12, 39 + i * 5, 153 - 5.2 * i + i * i * .12, (y, w, c)[i % 3])
    stamp(s, SANTA, 80, 84, 2, 2.6)
    s.blob([(74, 118), (108, 118), (113, 108), (116, 109), (112, 130), (78, 130), (72, 112), (75, 111)], r); s.line(77, 122, 111, 122, y); s.line(77, 123, 111, 123, y)
    s.line(74, 137, 114, 137, y); s.line(74, 138, 114, 138, y); s.line(114, 137, 118, 131, y); s.line(82, 130, 82, 137, y); s.line(104, 130, 104, 137, y)
    # the sling, in seaside rock
    cane(s, [(24, 224), (24, 186), (12, 160), (10, 132), (15, 130), (18, 154), (28, 172), (38, 152), (40, 128), (45, 130), (43, 158), (33, 186), (33, 224)])
    for d in range(4): s.line(12, 137 + d, 27, 151 + d, k if d in (0, 3) else y); s.line(43, 135 + d, 28, 151 + d, k if d in (0, 3) else y)
    s.blob([(23, 147), (33, 147), (31, 158), (25, 158)], g)
    # a reindeer and some baubles
    stamp(s, DEER, 46, 178, 2, 3.2)
    for x, q, a, z in ((80, 13, r, m), (92, 10, c, b), (8, 13, g, k)):
        s.box(x - 1, 214 - q * 2, x + 2, 216 - q, y); s.disc(x, 223 - q, q + 1.5, k); s.disc(x, 223 - q, q, ball(x, 223 - q, q, w, a, z)); s.box(x - q / 2 + 1, 222 - q, x + q / 2 - 1, 225 - q, y)
    import random
    q = random.Random(12)
    for _ in range(150):                                                                       # snow
        x, yy = q.randrange(160), q.randrange(190)
        if s.p[yy][x] in (k, b, m, r): s.box(x, yy, x + 1, yy + 2, w)
    ink = logo(s, NAME, 20, ((w, c), (c, r)), (g, k))
    for x in range(160):                                                                       # snow lies on the letters
        tops = [yy for u, yy in ink if u == x and (x, yy - 1) not in ink]
        if tops:
            yy = min(tops); deep = 3 + (x * 5 % 7 > 3) + (x % 5 == 0) * 2
            s.box(x, yy - 3, x + 1, yy + deep, w); s.box(x, yy - 4, x + 1, yy - 3, w if x % 3 else k)
    word = "AT CHRISTMAS"
    for i, ch in enumerate(word):
        for j, bits in enumerate(glyph(ch)):
            for u in range(8):
                if bits >> (7 - u) & 1:
                    for dx, dy, col in ((1, 2, k), (0, 0, y)):
                        for t in (0, 1): s.dot(33 + i * 8 + u + dx, 72 + j * 2 + t + dy, col)
    s.box(0, 224, 160, 256, k); s.box(0, 224, 160, 226, r)
    return s
if __name__ == "__main__":
    from PIL import Image
    s = draw(); i = Image.new("RGB", (160, 256)); i.putdata([(v & 1 and 255, (v >> 1 & 1) * 255, (v >> 2 & 1) * 255) for q in s.p for v in q])
    i.resize((960, 768), 0).save(sys.argv[1])
