"""The panel's still parts, in MODE 1: 320 by 56 pixels, four colours in any one band. Also what the interrupt needs to know
about the bands: the first has black, red, yellow and green (white at Christmas), the second black, cyan, yellow and white"""
import math
from font import FONT
k, r, g, y, b, m, c, w = range(8)
def shade(cols, x, yy, t):
    t = min(.999, max(0, t)) * (len(cols) - 1); i = int(t); return cols[i + 1] if t - i > (((x & 1) ^ (yy & 1)) + .5) / 2 * .9 else cols[i]
def orange(x, yy):
    u, v = x - 7.5, yy - 9
    if v < -5 and abs(u + .5) < 1 and v > -8: return k
    if v < -4 and 0 < u < 7 and abs(v + 6.5 + (u - 3) * .25) < 2 - abs(u - 3.5) * .35: return g
    d = math.hypot(u, v * 1.08)
    if d > 7.4: return None
    return shade((y, y, r, r), x, yy, math.hypot(u + 2.5, v + 2.5) / 9.5)
def melon(x, yy):
    u, v = x - 7.5, yy - 8
    if math.hypot(u / 7.9, v / 7.2) > 1: return None
    if -5 < u < -2 and -5 < v < -3: return y
    q = u / math.sqrt(max(.05, 1 - (v / 7.6) ** 2))
    return k if int(abs(q) + 1.4 + .8 * math.sin(yy * 1.6)) % 4 == 0 else g
def banana(x, yy):
    d = math.hypot(x - 8.5, (yy + 1) * 1.02); a = math.atan2(yy + 1, x - 8.5)
    if not 6.3 + 1.7 * abs(math.cos(a)) ** 2 < d < 12.6 or yy < 3: return None
    if yy < 5: return g if x < 8 else k
    return r if d > 11.6 and (x + yy) % 2 else y
def pome(x, yy):
    u, v = x - 7.5, yy - 9.3
    if yy < 4: return y if yy >= abs((x % 4) - 1.5) and 3 < x < 12 else None
    if math.hypot(u, v * 1.1) > 7.2: return None
    if -4 < u < -1 and -4 < v < -1: return y
    return shade((r, r, r, k), x, yy, math.hypot(u + 2.5, v + 2.5) / 11)
def drawn(q): q = q.split(); return lambda x, yy: {".": None, "#": k, "r": r, "g": g, "y": y, "Y": y, "w": w, "c": c, "p": r if (x + yy) % 2 else w}[(q[yy] + "." * 16)[x]]
DEER = drawn("""w..w......w..w.. w.ww......ww.w.. .www......www... ..ww......ww.... ...w.wwww.w..... .rr.rrrrrr.rr... rrrrrrrrrrrrrr.. .rrrrrrrrrrrr... ...rwwrrwwr.....
 ...r#wrrw#r..... ...rrrrrrrr..... ....rrwwrr...... ....rwwwwr...... ....wwrrww...... ....wwrrww...... .....wwww.......""")
SANTA = drawn(""".......rrrr..... .....rrrrrrr.... ....rrrrrrrrr... ...rrrrrrrrr.ww. ..rrrrrrrrrr.ww. ..wwwwwwwwwwww.. ..wwwwwwwwwwww.. ...pppppppppp...
 ...p#pppp#pp.... ...pppprrppp.... ..wwwwwrrwwwww.. ..wwwwwwwwwwww.. ..wwww####wwww.. ...wwwwwwwwww... ....wwwwwwww.... ......wwww......""")
SLED = drawn("""................ ................ ................ .............ww. ..............ww rrrrrrrrrrr...w rwrrwrrwrrr..ww rrrrrrrrrrrrrw.. rrrrrrrrrrrrr...
 .w.....w....w... .w.....w....w... .w.....w....w..w .w.....w....w..w wwwwwwwwwwwwwww. .wwwwwwwwwwwww.. ................""")
BAUBLE = drawn("""......www....... .....w...w...... .....w...w...... .....wwwww...... ....rrrrrrr..... ..rrrrrrrrrrr... .rrwwrrrrrrrrr.. .rwwrrrrrrrrrr..
 wwwwwwwwwwwwwww. w#w#w#w#w#w#w#w. wwwwwwwwwwwwwww. .rrrrrrrrrrrrr.. .rrrrrrrrrrrrr.. ..rrrrrrrrrrr... ....rrrrrrr..... ................""")
def bands(xmas): return (k, r, y, w if xmas else g), (k, c, y, w)
def palette(cols):
    """sixteen bytes for the ULA, which looks up a MODE 1 pixel with two bits of its own and two of its neighbours'"""
    return [i << 4 | cols[(i >> 2 & 2) | (i >> 1 & 1)] ^ 7 for i in range(16)]
SECOND = 28                                                     # lines down to where the second band begins
def still(xmas):
    """the panel with no numbers in it, as screen memory"""
    p = [[k] * 320 for _ in range(56)]; one, two = bands(xmas)
    def text(q, x, yy, col):
        for i, ch in enumerate(q):
            for j, row in enumerate(FONT[ch]):
                for u, v in enumerate(row):
                    if v == "X": p[yy + j][x + i * 8 + u] = col
    for i, f in enumerate((DEER, SANTA, SLED, BAUBLE) if xmas else (orange, melon, banana, pome)):
        for yy in range(16):
            for x in range(16):
                v = f(x, yy)
                if v is not None: p[8 + yy][4 + i * 28 + x] = v
    for q, x in (("LEFT" if xmas else "JARS", 124), ("LIVES", 168), ("LEVEL", 216), ("SCORE", 272)): text(q, x, 8, one[3])
    text("ANGLE", 4, 32, y); text("POWER", 84, 32, y)
    for key, word, x in (("F", "SWAP", 4), ("R", "RESTART", 76), ("S", "SOUND", 172), ("I", "INFO", 256)): text(key, x, 48, y); text(word, x + 16, 48, c)
    out = bytearray()
    for t in range(0, 56, 8):
        cols = one if t < SECOND else two
        for x in range(0, 320, 4):
            for yy in range(8):
                q = [cols.index(v) for v in p[t + yy][x:x + 4]]
                out.append(sum((v >> 1) << (7 - i) | (v & 1) << (3 - i) for i, v in enumerate(q)))
    return bytes(out)
