"""The orchard game's scenery: nine pictures, some by day and some by night. All of it is original. See brush.py for how they are painted.
Things to hit are red, yellow and white with a black edge, so what stands behind them is kept to blues, greens and black, and calm."""
import math, random
from brush import *

def tuft(s, x, yy, col=g):
    for u, v in ((-2, -3), (-1, -5), (0, -4), (1, -6), (2, -2)): s.line(x, yy, x + u, yy + v, col)
def turf(s, night=False, soil=(r, r, k)):
    """the ground: grass over earth, with stones in it"""
    rnd = random.Random(8)
    s.box(0, 184, 160, 200, down(soil, 186, 204))
    for x in range(160): s.box(x, 184, x + 1, 187 + (x * 7 % 5) // 2, g); s.dot(x, 184, k if night else y if x % 3 else g)
    for _ in range(14): x, yy = rnd.randrange(158), rnd.randrange(191, 198); s.box(x, yy, x + 2, yy + 1, y if not night else m); s.box(x, yy + 1, x + 2, yy + 2, k)
def hill(s, f, cols, deep, edge=None, foot=GROUND):
    """rolling land, lit along the top"""
    for x in range(160):
        a = int(f(x // 2 * 2)); s.box(x, a, x + 1, foot, lambda u, v: ramp(cols, (v - a) / deep, u, v, flat))
        if edge is not None: s.box(x, a, x + 1, a + 1, edge)
def tree(s, cx, cy, q, foot, leaf, fruit, bark=(y, r, r, k), seed=2):
    """an apple tree, in clumps of leaves lit from the top left"""
    for yy in range(int(cy), foot):
        half = 3 + 2.5 * max(0, (yy - foot + 12) / 12) ** 2
        for x in range(int(cx - half) - 1, int(cx + half) + 2):
            d = (x + .5 - cx) / half; s.dot(x, yy, k if abs(d) > 1 else ramp(bark, .5 + d * .5 + .2 * math.sin(yy * .5 + x), x, yy))
    clumps = [(0, 12, .62), (-13, 8, .6), (13, 8, .6), (-9, -6, .62), (9, -5, .62), (0, -13, .66), (-3, 2, .66), (6, 5, .55)]
    for dx, dy, f in clumps: s.disc(cx + dx * q / 28, cy + dy * q / 28 * 1.2, q * f + 2.4, k)
    for dx, dy, f in clumps:
        u, v, z = cx + dx * q / 28, cy + dy * q / 28 * 1.2, q * f; s.disc(u, v, z, ball(leaf, u, v, z))
    rnd = random.Random(seed); put = []
    while len(put) < 9:
        x, yy = cx + rnd.randint(-int(q * .62), int(q * .62)), cy + rnd.randint(-int(q * .9), int(q * .95))
        if math.hypot((x - cx) * 1.25, yy - cy) < q * .95 and all(abs(x - u) > 5 or abs(yy - v) > 11 for u, v in put): put.append((x, yy))
    for x, yy in put: s.disc(x, yy, 5, k); s.box(x - 1, yy - 3, x + 1, yy + 3, fruit); s.box(x - 2, yy - 2, x + 2, yy + 2, fruit); s.dot(x - 1, yy - 2, w)
def fence(s, x0, x1, top, cols):
    for yy in (top + 7, top + 16): s.box(x0, yy, x1, yy + 3, cols[0]); s.box(x0, yy + 3, x1, yy + 4, k)
    for x in range(x0, x1, 8):
        for i in range(4): s.box(x + i, top + (2 if i in (0, 3) else 0), x + i + 1, 184, cols[1] if i == 3 else cols[0])
        s.box(x + 4, top + 3, x + 5, 184, k)
def sunset(s, foot, cols, sun=None):
    s.box(0, 0, 160, foot, down(cols, 0, foot))
    if sun:
        cx, cy, q = sun; s.disc(cx, cy, q, lambda x, yy: ramp((w, y, y), (yy - cy + q) / q / 2, x, yy, flat))
        for i, yy in enumerate((cy + 3, cy + 9, cy + 14)): s.box(cx - q / 2, yy, cx + q / 2, yy + 1 + i // 2, cols[-2])
def streak(s, x0, x1, yy, col):
    """a thin cloud at evening"""
    for i in range(3): s.box(x0 + (3, 0, 5)[i], yy + 2 * i, x1 - (6, 0, 3)[i], yy + 2 * i + 2, col[i])

def orchard_day():
    s = Pic(c)
    s.box(0, 0, 160, 150, down((b, b, c, c, c, w), 0, 170))
    glow(s, 142, 38, 15, 32, w); s.disc(142, 38, 15, ball((w, y, y), 142, 38, 15))
    puff(s, 58, 50, 1); puff(s, 114, 84, .8)
    hill(s, lambda x: 128 - 9 * math.sin(x / 21 + 2.4) - 3 * math.sin(x / 7), (c, b, b), 40)
    hill(s, lambda x: 148 - 10 * math.sin(x / 26 + .6) - 3 * math.sin(x / 11), (y, g, g, g, k), 46, g)
    for x in range(64, 160, 13):                                   # more trees, in rows far off
        yy = 146 - 10 * math.sin(x / 26 + .6) - 3 * math.sin(x / 11); s.disc(x, yy, 7, k); s.disc(x, yy - .5, 6, ball((g, g, k), x, yy, 6))
    fence(s, 0, 160, 162, (w, c))
    tree(s, 52, 112, 31, 184, (y, g, g, g, k), r)
    turf(s)
    return s.finish()
def orchard_dusk():
    s = Pic(b)
    sunset(s, 140, (b, m, r, r, y), (146, 96, 24))
    for a, z, yy in ((60, 104, 30), (92, 140, 44), (0, 36, 58), (72, 100, 64)): streak(s, a, z, yy, (m, y, r))
    hill(s, lambda x: 120 - 8 * math.sin(x / 18 + 5.4) - 3 * math.sin(x / 7), (m, b, b), 26)
    hill(s, lambda x: 134 - 9 * math.sin(x / 29 + 3.4) - 3 * math.sin(x / 12), (g, g, k, k), 60, y)
    for x in range(76, 160, 12):
        yy = 133 - 9 * math.sin(x / 29 + 3.4) - 3 * math.sin(x / 12); s.disc(x, yy, 7, k); s.disc(x + .5, yy - .5, 5, ball((y, g, k), x, yy, 5, .5, -.3))
    tree(s, 50, 108, 33, 184, (y, y, g, g, k, k), r, seed=5)
    for x, yy in ((40, 181), (59, 182), (65, 180)): s.disc(x, yy, 4, k); s.box(x - 1, yy - 2, x + 1, yy + 2, r); s.dot(x - 1, yy - 1, w)
    turf(s, True)
    return s.finish()

CLOCK = 100, 34
def clockface(s, rim):
    s.disc(*CLOCK, 19, k); s.disc(*CLOCK, 17.5, ball(rim, *CLOCK, 17)); s.disc(*CLOCK, 15.5, k); s.disc(*CLOCK, 14.5, w)
    for a in range(12): x, yy = CLOCK[0] + .5 + 5.6 * math.sin(a * math.pi / 6), CLOCK[1] - 11.4 * math.cos(a * math.pi / 6); s.box(x - .5, yy, x + .5, yy + 1, b)
def tiles(s, light, line, foot, near=None):
    """glazed wall tiles, each lit at the top left"""
    for yy in range(foot):
        for x in range(160):
            row = yy // 24; u, v = (x + 10 * (row % 2)) % 20, yy % 24
            s.p[yy][x] = line if u == 0 or v == 0 else light[0] if v == 1 or u == 1 else light[-1] if v == 23 or u == 19 else near(x, yy) if near else light[1]
def window(s, x0, y0, x1, y1, view, cloth):
    s.box(x0 - 3, y0 - 5, x1 + 3, y1 + 4, k); s.box(x0 - 2, y0 - 4, x1 + 2, y1 + 3, w)
    s.box(x0, y0, x1, y1, view); mid = (x0 + x1) // 2
    return lambda: (s.box(mid - 1, y0, mid + 1, y1, w), s.box(mid + 1, y0, mid + 2, y1, k), s.box(x0, y0 + 26, x1, y0 + 29, w), s.box(x0, y0 + 29, x1, y0 + 30, k),
        [s.box(e + (i if d > 0 else -i - 1), y0 - 6, e + (i if d > 0 else -i - 1) + 1, y1 - 8 - i * 3, lambda x, yy: k if i == n - 1 else cloth[(yy // 6 + (x - e) // 2) % 2])
            for e, d in ((x0 - 3, 1), (x1 + 3, -1)) for n in (10,) for i in range(n)],
        s.box(x0 - 7, y0 - 10, x1 + 7, y0 - 7, r), s.box(x0 - 7, y0 - 7, x1 + 7, y0 - 6, k), s.box(x0 - 6, y1 + 3, x1 + 6, y1 + 8, w), s.box(x0 - 6, y1 + 6, x1 + 6, y1 + 8, c), s.box(x0 - 6, y1 + 8, x1 + 6, y1 + 9, k))
def pans(s, x0, metal):
    s.box(x0, 40, x0 + 38, 42, k); s.box(x0, 41, x0 + 38, 42, w)
    for x, q in ((x0 + 7, 9), (x0 + 19, 13), (x0 + 31, 8)):
        s.box(x, 42, x + 2, 60, k); s.box(x, 44, x + 1, 58, w); s.disc(x + 1, 58 + q, q + 1.5, k); s.disc(x + 1, 58 + q, q, ball(metal, x + 1, 58 + q, q))
def worktop(s, cols):
    s.box(0, 184, 160, 187, w); s.box(0, 187, 160, 188, k)
    s.box(0, 188, 160, 200, lambda x, yy: k if x % 32 == 0 or yy == 199 else w if x % 32 == 1 or yy == 188 else ramp(cols, .2 + (yy - 188) / 16, x, yy))
    for x in range(16, 160, 32): s.box(x - 2, 191, x + 3, 193, k); s.box(x - 2, 191, x + 3, 192, y)
def plant(s, x, foot):
    for u, v in ((-6, -16), (-3, -22), (1, -25), (4, -20), (7, -14)):
        s.line(x, foot - 8, x + u, foot + v, g); s.disc(x + u, foot + v, 5, k); s.disc(x + u, foot + v, 4, ball((g, g, k), x + u, foot + v, 4))
    s.poly([(x - 5, foot - 10), (x + 6, foot - 10), (x + 4, foot), (x - 3, foot)], lambda u, v: ramp((y, r, r, k), (u - x + 5) / 11, u, v), k)

def kitchen_day():
    s = Pic(c)
    tiles(s, (w, c, c), b, 184)
    end = window(s, 48, 46, 76, 102, down((b, c, c, w), 40, 100), (r, w)); s.box(48, 84, 76, 102, lambda x, yy: ramp((y, g, g), (yy - 80 + 5 * math.sin(x / 5)) / 16, x, yy)); s.disc(66, 58, 8, ball((w, y), 66, 58, 8)); end()
    plant(s, 68, 105); clockface(s, (y, y, r)); pans(s, 0, (w, y, y, r, k))
    worktop(s, (g, g, k))
    return s.finish()
def kitchen_night():
    s = Pic(b)
    lamp = lambda x, yy: b if ((160 - math.hypot((x - 62) * 1.5, yy - 60)) / 150) > lvl(x, yy) else k
    tiles(s, (b, 0, k), k, 184, lamp)
    end = window(s, 48, 46, 76, 102, k, (r, y)); stars(s, 300, 84, 6); s.p[0:8] = [q[:] for q in s.p[0:8]]
    tiles_again = [(x, yy) for yy in range(8, 84) for x in range(160) if not 45 <= x < 79 and s.p[yy][x] in (w, c)]
    for x, yy in tiles_again: s.p[yy][x] = lamp(x, yy)
    s.box(48, 90, 76, 102, lambda x, yy: ramp((b, k), (yy - 88 + 4 * math.sin(x / 4)) / 10, x, yy)); moon(s, 67, 62, 10); end()
    plant(s, 68, 105); clockface(s, (y, r, r)); pans(s, 118, (w, y, r, r, k))
    s.box(23, 0, 24, 26, k)                                       # a lamp, and what it lights
    s.poly([(20, 26), (27, 26), (34, 42), (13, 42)], lambda x, yy: ramp((w, r, r, k), (x - 13) / 21, x, yy), k); s.disc(24, 43, 4, y)
    worktop(s, (r, r, k))
    return s.finish()

# ---- the harbour
def tower(s, night):
    """the lighthouse and its rock"""
    dark = k if night else b
    for x in range(36, 76):
        top = 122 - 13 * math.sin((x - 36) / 40 * math.pi) ** .6 - 2 * math.sin(x * 1.3)
        for yy in range(int(top), 124):
            t = (yy - top) / 14 + (x - 50) / 50
            s.dot(x, yy, k if yy < top + 1 else ramp((g, g, k), t + .1, x, yy) if yy < top + 5 + 2 * math.sin(x) else ramp((c if night else w, b, k), t + .25, x, yy))
    for yy in range(62, 111):
        half = 3.6 + (yy - 62) / 26; a, z = round(55 - half), round(55 + half)
        for x in range(a, z):
            s.dot(x, yy, ramp((r, r, m if night else r, k) if (yy - 62) // 9 % 2 else (w, w, c, dark), (x - a) / (z - a) * .95, x, yy))
        s.dot(a - 1, yy, k); s.dot(z, yy, k)
    s.box(53, 100, 56, 110, k); s.box(54, 84, 55, 88, k); s.box(54, 71, 55, 75, k)
    s.box(49, 58, 61, 60, k); s.box(49, 60, 61, 61, w); s.box(49, 61, 61, 63, k)      # the gallery
    for x in range(49, 61, 2): s.box(x, 54, x + 1, 58, k)
    s.box(51, 47, 59, 58, k); s.box(52, 48, 58, 58, y); s.box(54, 49, 56, 57, w)
    for i in range(6): s.box(55 - i, 41 + i * 1.3, 55 + i, 43 + i * 1.3, r)
    s.box(50, 47, 60, 48, k); s.box(55, 36, 56, 41, k)
def boat(s, x, yy, q, night):
    def sail(side, wide, high):
        for v in range(int(high)):
            reach = wide * (v / high) ** .8
            for u in range(int(reach) + 1): s.dot(x + (u + 1) * side, yy - 4 - high + v, ramp((w, w, c, b if night else c), u / wide * .8 + .1 * (side < 0), x + u, v))
            s.dot(x + (int(reach) + 2) * side, yy - 4 - high + v, k)
    sail(1, 9 * q, 32 * q); sail(-1, 6 * q, 25 * q)
    s.box(x, yy - 38 * q, x + 1, yy, k); s.box(x + 1, yy - 38 * q, x + 4, yy - 35 * q, r)
    for v in range(int(9 * q)):
        for u in range(int(-10 * q + v * .5), int(10 * q - v * .4)): s.dot(x + u, yy + v, k if v == 0 else w if v < 3 else ramp((r, r, k), (v / 9 / q + u / 40), x + u, yy + v))
    for v in range(3): s.box(x - 8 * q + v, yy + 9 * q + v * 2, x + 8 * q - v, yy + 9 * q + v * 2 + 1, c if v % 2 else w)
def gull(s, x, yy, col):
    for i in range(4): v = yy - (i if i < 3 else 1); s.dot(x - i, v, col); s.dot(x + i, v, col)
def sand(s, cols, top):
    rnd = random.Random(5)
    s.box(0, 184, 160, 200, down(cols, 184, 206)); s.box(0, 184, 160, 186, top)
    for _ in range(30): x, yy = rnd.randrange(159), rnd.randrange(188, 197); s.box(x, yy, x + 2, yy + 1, w); s.box(x, yy + 1, x + 2, yy + 2, k)
    for x, yy in ((60, 192), (112, 194), (150, 191)):            # starfish
        for u, v in ((0, -2), (0, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (0, 1), (-1, 2), (1, 2)): s.dot(x + u, yy + v, m if cols[0] == y else r)
def sea(s, cols, crests, top=118):
    s.box(0, top, 160, 184, down(cols, top - 4, 200))
    rnd = random.Random(9); yy = top + 3; gap = 3
    while yy < 183:                                              # crests get longer and further apart as they come near
        x = rnd.randrange(12)
        while x < 160:
            n = int(2 + gap * .8)
            for u in range(n): s.dot(x + u, yy - (1 if n > 4 and 0 < u < n - 1 else 0), crests[rnd.randrange(len(crests)) if u % 3 == 0 else 0])
            x += n + rnd.randrange(8, 14 + gap * 3)
        yy += gap; gap += 1
def coast(s, cols, base=118):
    for x in range(160):
        top = int(base - 9 - 7 * math.sin(x // 2 * 2 / 19 + 4) - 3 * math.sin(x // 2 * 2 / 7))
        s.box(x, top, x + 1, base, lambda u, v: ramp(cols, (v - top) / 16, u, v, flat))
FLASH = (y, y, None, y, y) + (None,) * 11
def beam(s, strong):
    """the lamp's beam, which flashes twice and waits"""
    for x in range(5, 51):
        spread = (51 - x) * .32 + 2
        for yy in range(int(53 - spread), int(53 + spread)):
            if lvl(x, yy) < strong + x / 90 - abs(yy - 53) / spread * .2: s.twinkle(x, yy, FLASH)

def harbour_day():
    s = Pic(c)
    s.box(0, 0, 160, 118, down((b, b, c, c, w), 0, 124))
    glow(s, 145, 40, 14, 30, w); s.disc(145, 40, 14, ball((w, y, y), 145, 40, 14))
    puff(s, 76, 50, 1); puff(s, 8, 80, .8); puff(s, 112, 84, .7)
    coast(s, (c, b, b)); sea(s, (c, b, b, b, k), (w, c)); tower(s, False); boat(s, 84, 130, 1, False); boat(s, 148, 124, .7, False)
    for x, yy in ((26, 58), (34, 64), (108, 72), (116, 78)): gull(s, x, yy, k)
    sand(s, (y, y, y, r), w)
    return s.finish()
def harbour_dusk():
    s = Pic(m)
    sunset(s, 118, (b, m, m, r, r, y), (112, 104, 30))
    for a, z, yy in ((76, 132, 26), (8, 40, 34), (100, 150, 52), (0, 26, 76), (70, 92, 70)): streak(s, a, z, yy, (m, y, r))
    coast(s, (m, b, k)); s.box(97, 88, 128, 118, lambda x, yy: None)
    sea(s, (m, b, b, k), (m, c))
    rnd = random.Random(3)
    for yy in range(119, 182, 3): n = 3 + (yy - 118) * .12 + rnd.random() * 3; s.box(112 - n, yy, 112 + n, yy + 1, y if yy % 2 else r)       # the sun on the water
    tower(s, True); boat(s, 84, 130, 1, True); boat(s, 144, 124, .7, True)
    for x, yy in ((92, 40), (100, 46), (30, 62)): gull(s, x, yy, k)
    sand(s, (r, r, k), y)
    return s.finish()
def harbour_night():
    s = Pic(k)
    s.box(0, 0, 160, 118, down((k, k, k, b, b), 0, 150)); stars(s, 60, 80, 4, big=((24, 22), (108, 30), (88, 58)))
    moon(s, 136, 40, 19)
    for yy, a, z in ((50, 122, 142), (52, 118, 146), (54, 126, 139)): s.box(a, yy, z, yy + 2, lambda x, v: b if (x + v // 2) % 2 else k)
    coast(s, (b, k, k, k)); sea(s, (b, b, k, k), (c, b))
    for i in range(18): s.box(136 - (i * 7 % 5) - 2, 120 + i * 3, 136 + (i * 5 % 7) - 1, 121 + i * 3, y if i % 3 else w)     # moonlight
    beam(s, .3); tower(s, True); boat(s, 80, 130, 1, True); boat(s, 106, 123, .6, True)
    sand(s, (y, r, k), y); rope(s)
    return s.finish()

# ---- the farm
def furrows(s, top, cols, line):
    """ploughed fields that meet far off"""
    for yy in range(top, 184):
        d = (yy - top + 8) / (184 - top + 8)
        for x in range(160):
            u = ((x - 84) / d / 15 + .5) % 1
            if u < .42: s.dot(x, yy, line if u < .16 else ramp(cols, .25 + u, x, yy))
def mill(s, cx, cy, foot, wall, sail, cap, lit, sky):
    """a windmill. The sails are drawn in three places, and shown in turn"""
    for a in range(12):
        t = a * math.pi / 6 + .2; ca, sa = math.cos(t), math.sin(t); seq = lambda col: tuple(col if a % 3 == i else None for i in range(3))
        for i in range(8, 86):
            u = i / 2
            for v in range(-1, 11 if u > 15 else 1):
                x, yy = int(cx + (u * ca - v * sa) / 2), int(cy + u * sa + v * ca)
                if v <= 0 or v == 10 or u > 42 or int(u) % 7 == 0: s.twinkle(x, yy, seq(sail)) if s.p[yy][x] in sky or s.p[yy][x] > 7 else None
    for yy in range(cy, foot):
        half = 4.6 + (yy - cy) / 17; a, z = round(cx - half), round(cx + half)
        for x in range(a, z): s.dot(x, yy, k if (yy - cy) % 12 == 0 and (x + yy) % 3 else ramp(wall, (x - a) / (z - a), x, yy))
        s.dot(a - 1, yy, k); s.dot(z, yy, k)
    s.disc(cx, cy, 13, k); s.disc(cx, cy, 11.5, ball(cap, cx, cy, 11)); s.box(cx - 7, cy + 8, cx + 7, cy + 11, k); s.box(cx - 6, cy + 9, cx + 6, cy + 10, w)
    s.disc(cx, cy, 4, k); s.box(cx - 1, cy - 2, cx + 1, cy + 2, w)
    s.box(cx - 3, foot - 20, cx + 3, foot, k); s.box(cx - 2, foot - 18, cx + 2, foot, r)
    for yy in (cy + 26, cy + 46): s.box(cx - 2, yy, cx + 2, yy + 9, k); s.box(cx - 1, yy + 1, cx + 1, yy + 8, lit)
def barn(s, x, foot, q, wall, lit):
    s.poly([(x, foot), (x, foot - 18 * q), (x + 3 * q, foot - 28 * q), (x + 9 * q, foot - 36 * q), (x + 15 * q, foot - 28 * q), (x + 18 * q, foot - 18 * q), (x + 18 * q, foot)], lambda u, v: k if u % 3 == 0 else ramp(wall, (u - x) / 18 / q, u, v), k)
    s.box(x + 6 * q, foot - 14 * q, x + 12 * q, foot, k); s.box(x + 8 * q, foot - 27 * q, x + 10 * q, foot - 21 * q, lit)

def farm_night():
    s = Pic(k)
    s.box(0, 0, 160, 160, down((k, k, k, b, b), 0, 160)); stars(s, 70, 100, 11, big=((86, 28), (110, 58), (18, 40)))
    q = [q_[:] for q_ in s.p]; moon(s, 132, 42, 20, (w, w, w, y), c)                      # a crescent
    for yy in range(18, 66):
        for x in range(116, 154):
            if math.hypot((x + .5 - 137) * 2, yy - 37) < 18: s.p[yy][x] = q[yy][x]
    hill(s, lambda x: 142 + 8 * math.sin(x / 31 + 2) + 2 * math.sin(x / 9), (g, g, k, k), 44, g); furrows(s, 156, (k, k, b), g)
    barn(s, 134, 156, .8, (r, r, k), y); mill(s, 52, 90, 170, (w, c, b, k), r, (r, r, k), y, (k, b))
    s.box(0, 184, 160, 200, down((g, k, k), 184, 200)); s.box(0, 184, 160, 186, g)
    for x in range(3, 160, 9): tuft(s, x, 187)
    rope(s)
    return s.finish()
def farm_dawn():
    s = Pic(m)
    s.box(0, 0, 160, 46, down((b, m), 0, 46)); s.box(0, 70, 160, 126, down((m, r), 70, 126)); s.box(0, 126, 160, 160, down((r, y), 126, 150)); s.disc(118, 124, 24, ball((w, y, y), 118, 124, 24))
    for a, z, yy in ((4, 30, 26), (86, 134, 34), (104, 156, 60), (0, 24, 72)): streak(s, a, z, yy, (y, w, m))
    hill(s, lambda x: 134 + 6 * math.sin(x / 23 + 4), (m, b, b), 26)
    hill(s, lambda x: 146 + 8 * math.sin(x / 31 + 2) + 2 * math.sin(x / 9), (y, g, g, k), 44, g); furrows(s, 158, (g, k, k), y)
    mill(s, 52, 90, 172, (w, w, c, b), w, (y, r, r, k), k, (m, r))
    turf(s)
    return s.finish()

PLACES = [orchard_day, orchard_dusk, kitchen_day, kitchen_night, harbour_day, harbour_dusk, harbour_night, farm_dawn, farm_night]
#  clouds that drift to and fro: left (even), top, width, height in pixels, with clear sky all round, and how many steps of two pixels
DRIFT = {0: (52, 32, 34, 32, 18), 4: (70, 32, 34, 32, 11)}
CLOCKS = 2, 3                                                    # who has one: the game draws the hands
#  how a ledge is painted in each place: eight lines of four pixels that repeat, then two for the top edge
def tile(rows): return [[".rgybmcw".index(ch) or 8 for ch in q] for q in rows]
EARTH = tile(["rrrr", "ryrr", "rrrr", "rrr.", "rrrr", ".rrr", "rrrr", "rr.r", "gggg", "gygg"])
STONE = tile(["wwww", "wccc", "wcbc", "....", "wwww", "ccwc", "bcwc", "....", "wwww", "...."])
TILES = [EARTH, EARTH, tile(["wwww", "ccww", "wwww", "wwcc", "wwww", "ccww", "wwww", "wwcc", "wwww", "...."]), tile(["yyyy", "ryyy", "yyyy", "yyrr", "yyyy", "yryy", "yyyy", "ryyy", "wwww", "...."]),
         STONE, STONE, STONE, EARTH, tile(["yyyy", "yrrr", "rrrr", "....", "yyyy", "rryr", "rryr", "....", "wwww", "...."])]
if __name__ == "__main__":
    import sys, brush; brush.sheet(PLACES, sys.argv[1], 3)
