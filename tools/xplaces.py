"""The Christmas game's scenery: a village, a living room and a forest, each once by night and once in another light. All original.
See brush.py for how they are painted. Snow, lights and the northern sky are dots that change in turn."""
import math, random
from brush import *
FALL = [(w, None, None), (None, w, None), (None, None, w)]
def spin(*cols, hold=3): return tuple(v for v in cols for _ in range(hold))

def snow(s, n, low, seed=4, on=(b,)):
    """flakes that fall: each is drawn three times, five lines apart, and shown in turn"""
    q = random.Random(seed)
    for _ in range(n):
        x, yy = q.randrange(6, 154), q.randrange(10, low); spots = [(x + d, yy + 5 * i) for i, d in enumerate((0, 0, 1))]
        if all(s.p[v][u] in on and s.p[v + 1][u] in on for u, v in spots):
            for (u, v), seq in zip(spots, FALL): s.twinkle(u, v, seq); s.twinkle(u, v + 1, seq)
def drifts(s, f, cols=(w, w, w, c), deep=40, foot=GROUND):
    """snow lying on the land"""
    for x in range(160):
        a = int(f(x // 2 * 2)); s.box(x, a, x + 1, foot, lambda u, v: ramp(cols, (v - a) / deep, u, v, flat))
def lit(s, x0, yy0, x1, yy1, seq):
    for yy in range(int(yy0), int(yy1)):
        for x in range(int(x0), int(x1)): s.dot(x, yy, k); s.twinkle(x, yy, seq)
def house(s, x0, x1, eave, foot, wall, door, wins, glass):
    mid = (x0 + x1) / 2; high = (x1 - x0) * 1.05
    s.box(x1 - 8, eave - high * .8, x1 - 3, eave - 6, lambda x, yy: k if yy % 5 == 0 or x == x1 - 4 else r); s.box(x1 - 9, eave - high * .8 - 3, x1 - 2, eave - high * .8, w)
    s.box(x0, eave, x1, foot, lambda x, yy: k if x in (x0, x1 - 1) else k if (yy - eave) % 6 == 0 and (x + yy // 6 * 2) % 4 else ramp(wall, (x - x0) / (x1 - x0), x, yy))
    s.poly([(x0 - 3, eave + 3), (mid, eave - high), (x1 + 3, eave + 3)], lambda x, yy: ramp((w, w, c, b), (x - x0) / (x1 - x0) * .9 + ((yy - eave) % 9 == 0) * .3, x, yy), k)
    for i in range(int(x0) - 2, int(x1) + 3, 2): s.box(i, eave + 3, i + 1, eave + 5 + i * 5 % 4, w)                 # icicles
    for u in wins: s.box(u - 1, eave + 9, u + 7, eave + 22, k); s.box(u, eave + 10, u + 6, eave + 20, glass) if not isinstance(glass, tuple) else lit(s, u, eave + 10, u + 6, eave + 20, glass); s.box(u + 3, eave + 10, u + 4, eave + 20, k); s.box(u - 1, eave + 21, u + 7, eave + 23, w)
    s.box(door, foot - 17, door + 6, foot, k); s.box(door + 1, foot - 15, door + 5, foot, g); s.box(door + 2, foot - 13, door + 4, foot - 9, r)
def church(s, x, foot, wall, glass):
    s.box(x - 6, foot - 72, x + 6, foot, lambda u, v: k if u in (x - 6, x + 5) else ramp(wall, (u - x + 6) / 12 + (v % 8 == 0) * .3, u, v))
    s.poly([(x - 8, foot - 70), (x, foot - 116), (x + 8, foot - 70)], lambda u, v: ramp((w, w, c, b), (u - x + 7) / 13, u, v), k)
    s.box(x - 1, foot - 128, x + 1, foot - 113, y); s.box(x - 3, foot - 124, x + 3, foot - 122, y)
    s.box(x - 3, foot - 62, x + 3, foot - 44, k); s.box(x - 2, foot - 60, x + 2, foot - 45, glass); s.disc(x, foot - 32, 6, k); s.disc(x, foot - 32, 4.5, w)

def village(sky, hills, night):
    s = Pic(b, 4)
    s.box(0, 0, 160, 150, down(sky, 0, 150)); 
    if night: stars(s, 46, 90, 11, big=((22, 30), (104, 26))); moon(s, 134, 40, 18, (w, w, w, c), c)
    else: s.disc(134, 44, 16, ball((w, y, y), 134, 44, 16)); [streak(s, *v, (w, y, r)) for v in ((88, 122, 30), (8, 40, 44), (116, 158, 64))]
    drifts(s, lambda x: 132 + 8 * math.sin(x / 24 + 1) + 4 * math.sin(x / 9), hills, 30)
    for x, f, h in ((104, 142, 28), (113, 146, 34), (145, 144, 30), (152, 148, 38), (36, 142, 26)): fir(s, x, f, h, h * .22, 4, snow=True)
    church(s, 71, 164, (m, m, b) if not night else (m, b, k), y)
    house(s, 78, 106, 138, 172, (r, r, m, k), 90, (81, 98), y); house(s, 34, 60, 146, 176, (y, r, r, k) if not night else (r, r, k), 45, (37, 52), y)
    low = lambda x: 170 + 4 * math.sin(x / 17)
    drifts(s, low, deep=26)
    fir(s, 66, 181, 58, 13, 4, lights=((r, r, r, y, y, y, c, c, c), (y, y, y, c, c, c, r, r, r), (c, c, c, r, r, r, y, y, y)))
    s.box(65, 119, 68, 126, y); s.box(64, 121, 69, 123, y)
    s.box(0, 184, 160, 200, lambda x, yy: c if (x * 7 + yy * 13) % 23 < 2 else w); s.box(0, 184, 160, 185, b)
    return s
def streak(s, x0, x1, yy, col):
    for i in range(3): s.box(x0 + (3, 0, 5)[i], yy + 2 * i, x1 - (6, 0, 3)[i], yy + 2 * i + 2, col[i])
def village_night():
    s = village((k, b, b, b), (c, b, b), True); snow(s, 90, 125); rope(s); return s.finish()
def village_dusk():
    s = village((b, b, m, m, r), (w, m, m), False); snow(s, 110, 125, 7, (m,)); return s.finish()

CLOCK = 84, 40
def fireplace(s, x):
    """in dark stone, 36 wide, so that a pale or red thing shows up in front of it"""
    s.box(x, 114, x + 36, 184, k)
    for yy in range(115, 184):
        for u in range(1, 35):
            v = (yy - 115) % 10; n = (yy - 115) // 10; z = (u + 1 + n % 2 * 5) % 10
            s.dot(x + u, yy, k if v == 9 or z == 9 else c if v == 0 and z < 7 else ramp((b, b, k), .15 + v / 14 + (n * 5 + (u + n % 2 * 5) // 10 * 3) % 4 * .12, u, yy))
    s.box(x - 3, 104, x + 39, 114, k); s.box(x - 2, 105, x + 38, 113, wood(x)); s.box(x - 2, 105, x + 38, 107, w)
    s.box(x + 7, 138, x + 29, 184, k); a = x + 18
    s.box(x + 8, 140, x + 28, 182, lambda u, yy: r if math.hypot((u - a) * 2, yy - 182) < 38 * lvl(u, yy) - 2 else k)
    for i, (cx, hi, wd) in enumerate(((a - 6, 14, 3), (a - 1, 24, 5), (a + 5, 17, 4))):                              # flames: red, then yellow, then white inside
        for col, q in ((r, 1), (y, .68), (w, .32)):
            for v in range(int(hi * q)):
                half = wd * q * math.sin(math.pi * min(1, .25 + v / (hi * q) * .75)); sway = 1.3 * math.sin(v / 5 + cx)
                if col == r and v > hi * .6: lit(s, cx + sway - half / 1.6, 178 - v, cx + sway + half / 1.6 + 1, 179 - v, (r, k) * 3 if i % 2 else (k, r) * 3)
                else: s.box(cx + sway - half / 1.6, 178 - v, cx + sway + half / 1.6 + 1, 179 - v, col)
    for u in range(x + 9, x + 27): s.box(u, 177, u + 1, 181, y if u % 7 == 0 else r if u % 7 < 5 else k)
    s.box(x + 2, 181, x + 34, 184, k)
    for u in (x + 2, x + 30): s.box(u - 1, 114, u + 5, 137, k); s.box(u, 116, u + 4, 136, r); s.box(u, 131, u + 5, 136, r); s.box(u, 114, u + 4, 119, w)      # stockings
def room(s, paper, spots, fire=None):
    def wall(x, yy):
        d = math.hypot((x - fire) * 2, yy - 160) if fire else 999
        if d < 100 and lvl(x, yy) < .5 - d / 190: return m
        if (x % 16, yy % 28 // 2) in ((4, 1), (3, 2), (5, 2), (4, 3), (4, 5), (12, 8), (11, 9), (13, 9), (12, 10), (12, 12)): return spots
        return ramp(paper, abs(x - 70) / 115 + (yy < 20) * .1, x, yy)
    s.box(0, 0, 160, 150, wall); s.box(0, 0, 160, 5, w); s.box(0, 5, 160, 7, c); s.box(0, 7, 160, 8, k)
    s.box(0, 146, 160, 148, w); s.box(0, 148, 160, 150, c); s.box(0, 150, 160, 151, k)       # dado and panelling
    s.box(0, 151, 160, 184, lambda x, yy: c if (yy == 157 and 3 <= x % 20 <= 17) or (x % 20 == 3 and 157 < yy < 178) else k if x % 20 == 0 or (yy == 178 and 3 <= x % 20 <= 17) or (x % 20 == 17 and 157 < yy < 178) else ramp((b, k), .5 if 3 < x % 20 < 17 else .25, x, yy))
    for x in range(160):                                                                     # a swag of holly
        yy = 11 + 15 * abs(math.sin(x / 160 * math.pi * 3))
        for v in range(8): s.dot(x, yy + v, k if v in (0, 7) else g if (x * 3 + v * 2) % 7 < 5 else k)
        if x % 9 == 4: s.box(x, yy + 3, x + 2, yy + 6, r); s.dot(x, yy + 3, w)
    for x in (53, 106): s.box(x - 3, 9, x + 4, 15, k); s.box(x - 2, 10, x + 3, 14, r); s.box(x - 2, 14, x, 22, r); s.box(x + 1, 14, x + 3, 22, r)
    s.box(0, 184, 160, 200, lambda x, yy: ramp((y, r, r, k), (yy - 184) / 22 + ((x - yy // 2) % 12 == 0) * .5, x, yy)); s.box(0, 184, 160, 185, w); s.box(0, 185, 160, 186, k)
def snowy_window(s, x0):
    """with snow falling outside"""
    X = lambda x: x0 + x
    s.box(X(0), 46, X(31), 114, k); s.box(X(1), 47, X(30), 113, lambda x, yy: ramp((w, y, r), (x - x0 - 1) / 40 + (yy - 47) / 160, x, yy)); s.box(X(3), 51, X(28), 109, k)
    s.box(X(4), 52, X(27), 108, b); s.disc(X(21), 64, 7, ball((w, w, c), X(21), 64, 7))
    for x in range(4, 27): s.box(X(x), 94 - 5 * math.sin(x / 6), X(x) + 1, 108, down((w, w, c), 90, 118))
    for x, f in ((8, 98), (12, 101), (23, 99)):
        for v in range(16): s.box(X(x) - v // 6, f - 16 + v, X(x) + v // 6 + 1, f - 15 + v, g if v % 5 else w)
    q = random.Random(3)
    for _ in range(26):
        x, yy = X(q.randrange(4, 26)), q.randrange(53, 86)
        if all(s.p[yy + 5 * i + v][x] == b for i in range(3) for v in (0, 1)):
            for i in range(3): s.twinkle(x, yy + 5 * i, FALL[i]); s.twinkle(x, yy + 5 * i + 1, FALL[i])
    s.box(X(15), 52, X(16), 108, w); s.box(X(16), 52, X(17), 108, k); s.box(X(4), 78, X(27), 80, w); s.box(X(4), 80, X(27), 81, k)
    s.box(X(-2), 112, X(33), 117, w); s.box(X(-2), 117, X(33), 119, k)
def tree(s, x, wide, seqs):
    s.box(x - 6, 174, x + 7, 184, k); s.box(x - 5, 175, x + 6, 184, lambda u, yy: ramp((y, r, r, k), (u - x + 5) / 11, u, yy)); s.box(x - 6, 174, x + 7, 177, y)
    fir(s, x, 176, 122, wide, lights=seqs)
    s.poly([(x, 42), (x + 2, 51), (x + 7, 52), (x + 3, 57), (x + 5, 65), (x, 60), (x - 5, 65), (x - 3, 57), (x - 7, 52), (x - 2, 51)], y, k); s.box(x, 48, x + 1, 58, w)
def clockface(s):
    x, yy = CLOCK
    s.disc(x, yy, 19, k); s.disc(x, yy, 17.5, ball((y, y, r), x, yy, 17)); s.disc(x, yy, 15.5, k); s.disc(x, yy, 14.5, w)
    for a in range(12): u, v = x + .5 + 5.6 * math.sin(a * math.pi / 6), yy - 11.4 * math.cos(a * math.pi / 6); s.box(u - .5, v, u + .5, v + 1, b)
def parlour_fire():
    s = Pic(k, 4); room(s, (b, b, k), c, 139); snowy_window(s, 5); fireplace(s, 121); tree(s, 54, 30, (r, spin(m, y), c, w)); clockface(s); return s.finish()
def parlour_tree():
    """the sling is on the right here, under the window, with nothing but dark panelling behind it"""
    s = Pic(k, 4); room(s, (b, b, k), m); snowy_window(s, 124); tree(s, 102, 21, (r, spin(w, y), c, y)); clockface(s)
    s.box(20, 50, 48, 92, k); s.box(21, 51, 47, 91, lambda x, yy: ramp((w, y, r), (x - 21) / 40 + (yy - 51) / 90, x, yy)); s.box(24, 56, 44, 86, down((c, c, w), 56, 80))       # a picture of the orchard
    s.box(24, 76, 44, 86, g); s.disc(34, 68, 8, k); s.disc(34, 68, 7, g); s.box(33, 74, 35, 80, r); [s.box(x, yy, x + 1, yy + 2, r) for x, yy in ((32, 66), (35, 64), (34, 70))]
    return s.finish()

def forest(sky, bands, hills, night):
    s = Pic(sky[0], 12)
    s.box(0, 0, 160, 150, down(sky, 0, 170)); base = set(sky)
    for i in range(6):                                         # curtains of light in the sky, which change places
        for x in range(160):
            z = x // 2 * 2; top = 22 + i * 9 + 14 * math.sin(z / 23 + .5) + 7 * math.sin(z / 9 + 1)
            for yy in range(int(top), int(top + 10)):
                if (x + yy) % 2 == 0 or yy < top + 4: s.p[yy][x] = 0; s.twinkle(x, yy, bands[i % 3:] + bands[:i % 3])
    if night: stars(s, 70, 116, 11, big=((132, 96), (52, 104)))
    drifts(s, lambda x: 124 - 14 * math.sin(x / 38 + .4) + 5 * math.sin(x / 13), hills, 36)
    for x, f, h in ((60, 150, 44), (90, 150, 36), (112, 150, 30), (134, 152, 38), (146, 158, 54), (156, 160, 60), (74, 158, 60)): fir(s, x, f, h, h * .24, 5, snow=True)
    drifts(s, lambda x: 160 + 5 * math.sin(x / 19 + 2), deep=30)
    s.disc(48, 180, 28, k); s.disc(48, 180, 26, lambda x, yy: b if yy % 8 == 0 or (x + yy // 8 % 2 * 3) % 7 == 0 else ramp((w, w, c), math.hypot(x - 43, (yy - 166) / 2) / 14, x, yy))       # an igloo
    s.disc(48, 184, 17, k); s.disc(48, 184, 14, lambda x, yy: ramp((w, y, y, r), math.hypot((x - 48) * 2, yy - 184) / 15, x, yy))
    s.box(0, 184, 160, 200, lambda x, yy: b if (x * 7 + yy * 13) % 29 < 2 else w); s.box(0, 184, 160, 185, b)
    return s
def forest_night(): s = forest((k, k, b), (g, c, b), (c, b, b, k), True); rope(s); return s.finish()
def forest_dawn(): return forest((b, b, m, m, r), (c, m, b), (w, m, b, b), False).finish()

PLACES = [village_night, parlour_fire, forest_night, village_dusk, parlour_tree, forest_dawn]
CLOCKS = 1, 4
DRIFT = {}
def tile(rows): return [[".rgybmcw".index(ch) or 8 for ch in q] for q in rows]
ICE = tile(["cccc", "cwcc", "cccb", "ccbb", "cccc", "bccc", "bbcc", "ccwc", "wwww", "wwww"])
SHELF = tile(["yyyy", "yryy", "yyyy", "yyyr", "yyyy", "ryyy", "yyyy", "yyry", "wwww", "...."])
TILES = [ICE, SHELF, ICE, ICE, SHELF, ICE]
if __name__ == "__main__":
    import sys, brush; brush.sheet(PLACES, sys.argv[1], 2)
