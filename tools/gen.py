#!/usr/bin/env python3
"""Generate the art: background screen, generic sprite images,
compiled sprite code and the tables that index them. All art is original."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim
from release import CREDIT, NAME, VERSION
from sim import XMAS
if XMAS: import xplaces as places
else: import places
OUT = sys.argv[1]
K, R, G, Y, B, M, C, W, BLK = 0, 1, 2, 3, 4, 5, 6, 7, 8   # 0 = transparent in sprites, 8 = black

def mbyte(l, r):
    v = 0
    for b in range(4):
        v |= ((l >> b) & 1) << (2 * b + 1) | ((r >> b) & 1) << (2 * b)
    return v

# ---- sprites: designed in square units (1 unit = 1 line, 1 pixel = 2 units) ----
def rot(shape, hw, hh, ang, pw, ph):
    ca, sa = math.cos(ang), math.sin(ang)
    im = []
    for j in range(ph):
        row = []
        for i in range(pw):
            x, y = (i + .5) * 2 - pw, j + .5 - ph / 2
            u, v = x * ca + y * sa, -x * sa + y * ca
            row.append(shape(u, v) if abs(u) <= hw and abs(v) <= hh else 0)
        im.append(row)
    return im

def plank(u, v):
    if v > 3 or abs(u) > 14: return BLK
    if v < -2: return Y
    return R if int(u + 16) % 9 == 4 else (Y if (int(u + 40) // 2 + int(v + 8)) % 2 else R)
def crate(u, v):
    if max(abs(u), abs(v)) > 6: return BLK
    if abs(abs(u) - abs(v)) < 1.6: return R
    return Y
def fruit(u, v):           # the projectile: an orange (red and yellow dithered), stalk and leaf
    if v < -5:
        if abs(u) < 1.1: return BLK                                         # stalk
        if u > 0 and v > -8 - u / 8 and u < 7 - (v + 6) ** 2 / 2: return G  # leaf
    r = math.hypot(u / 8, (v - 1.5) / 6.5)
    if r > 1.02: return 0
    if r > .86: return BLK
    if -5 < u < -1 and -3 < v < 0: return W if v < -1 else Y                # shine
    return Y if (int(u + 16) // 2 + int(v + 16)) % 2 or v < -2 else R
def melon(u, v):           # heavy: a striped melon
    r = math.hypot(u / 10, v / 8)
    if r > 1.02: return 0
    if r > .88: return BLK
    if -6 < u < -2 and -5 < v < -3: return W
    return BLK if int(abs(u) * (1.2 + (v / 8) ** 2) + 1) % 5 == 0 else G
def banana(u, v):          # skids: a banana lying on its back
    d = math.hypot(u, (v + 9) * 1.15)
    if abs(u) > 7 and v < -1: return BLK if v > -4 else 0                   # ends
    if d < 8 or d > 15: return 0
    return BLK if d > 13.6 or d < 8.8 else Y
def pom(u, v):             # bursts: a pomegranate with its crown
    if v < -5: return R if abs(u) < 5 and (abs(u) > 2.5 or v > -7) else 0
    r = math.hypot(u / 8, (v - 1.5) / 6.5)
    if r > 1.02: return 0
    if r > .86: return BLK
    if -5 < u < -2 and -3 < v < 0: return W
    return M if (int(u + 16) // 2 + int(v + 16)) % 2 and u > 0 else R
def seed(u, v):
    r = math.hypot(u / 4, v / 3)
    return 0 if r > 1.1 else W if u < 0 and v < 0 else R
# the Christmas set: the same shapes and sizes in the same places, drawn as text. b is brown and p is pink
def drawn(rows, hw, hh):
    ink = dict(zip(".rgybmcw#", range(9))); rows = rows.split()
    def shape(u, v):
        i, j = min(len(rows[0]) - 1, max(0, int((u + hw) / 2))), min(len(rows) - 1, max(0, int(v + hh))); q = rows[j][i]
        return (R if (i + j) % 2 else Y) if q == "n" else (W if (i + j) % 2 else R) if q == "p" else ink[q]
    return shape
# the target: a jar of jam, with its black edge inside the 8 by 10 that the physics gives it, as things at rest must keep to their boxes
jar = drawn(".######. #yyyyyy# #yyyyyy# .#wwww#. #mrrrrr# #mwwwwr# #mwwwwr# #mrrrrr# #rrrrrr# .######.", 8, 5)
if XMAS:
    fruit = drawn("""y.y..y.y y.y..y.y yyy..yyy .yy..yy. ..#nn#.. ##nnnn## #nnnnnn# .#nnnn#. .##nn##. .#nnnn#. .#nwwn#. .#wrrw#. .#wrrw#.
        ..#ww#.. ..gggg.. ...##...""", 8, 8)                                        # a reindeer
    melon = drawn("""......ww.. ....rrrww. ...rrrrr.. ..rrrrrrr. .wwwwwwww. .wwwwwwww. ..p#pp#p.. ..pprrpp.. .wwwwwwww. rwwwwwwwwr rrwwwwwwrr
        rrrwwwwrrr ####yy#### rrrrrrrrrr .rrr##rrr. .###..###.""", 10, 8)             # Father Christmas
    banana = drawn(".......y rrrrrr.y rggrggry rrrrrrry .#...#.y .#...#.y yyyyyyyy .yyyyyy.", 8, 4)      # a sled
    pom = drawn("""...yy... ...yy... ..####.. .#mmmm#. #mwmmmm# #wwmmmm# #mmmmmm# #yyyyyy# #cycycy# #yyyyyy# #mmmmmm# #mmmmmm# #mmmmmm# .#mmmm#.
        ..####.. ...##...""", 8, 8)                                                 # a bauble
    jar = drawn("..####.. .#ywwy#. #yywyyy# #yyyyyy# #ryyyyr# #rrrrrr# #cwcwcw# #wcwcwc# .#cwcw#. ..####..", 8, 5)         # a mince pie
    bell = drawn("..#rr#.. ..#yy#.. .#ywyy#. .#ywyy#. .#ywyy#. #yywyyy# #yyyyyy# #rrrrrr# ######## ..#yy#..", 8, 5)
    def seed(u, v): r = math.hypot(u / 4, v / 3); return 0 if r > 1.1 else W if u < 0 and v < 0 else M
    def crate(u, v): return BLK if max(abs(u), abs(v)) > 6 else Y if min(abs(u), abs(v)) < 1.6 else B          # a present
    def plank(u, v): return BLK if v > 3 or abs(u) > 14 else R if (u + v * 1.5 + 64) % 9 < 4.5 else W          # a stick of rock

def trim(im):
    pw = len(im[0])
    while not any(im[0]): im = im[1:]
    while not any(im[-1]): im = im[:-1]
    while not any(r[0] for r in im) and not any(r[-1] for r in im):
        im = [r[1:-1] for r in im]
    return im

def outlined(q):
    """a black line round everything that hasn't one, so that it stands out from any scenery: a pixel wider each side, a line taller each way"""
    h, wd = len(q), len(q[0]); at = lambda i, j: q[j][i] if 0 <= i < wd and 0 <= j < h else 0
    return trim([[at(i, j) or (BLK if any(at(i + u, j + v) % 8 for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))) else 0) for i in range(-1, wd + 1)] for j in range(-1, h + 1)])

CRACKS = [(-1, -4), (0, -3), (-1, -2), (-1, -1), (0, 0), (1, 1), (0, 2), (0, 3)]   # black pixels about the centre of a damaged block
images = []   # (name, im)
for a in range(8): images.append((f"plank{a}", trim(rot(plank, 16, 4, a * math.pi / 8, 20, 36))))
for a in range(4): images.append((f"crate{a}", trim(rot(crate, 8, 8, a * math.pi / 8, 16, 26))))
images.append(("fruit", outlined(rot(fruit, 8, 8, 0, 8, 16))))
images.append(("jar", trim(rot(jar, 8, 5, 0, 8, 10))))
assert (len(images[-1][1][0]), len(images[-1][1])) == (8, 10)
images.append(("melon", outlined(rot(melon, 10, 8, 0, 10, 16))))
images.append(("banana", outlined(rot(banana, 8, 4, 0, 8, 8))))
images.append(("pomegranate", outlined(rot(pom, 8, 8, 0, 8, 16))))
images.append(("seed", trim(rot(seed, 4, 3, 0, 4, 6))))

# the sling: a forked twig in a flowerpot, 12 by 40. It is stamped into the scenery, so it has no compiled code
SL = [[0] * 12 for _ in range(40)]
for y in range(1, 28):
    d = 0 if y > 17 else min(4, (18 - y) // 2)
    for x in ((5, 6) if d == 0 else (5 - d, 6 - d, 5 + d, 6 + d)): SL[y][x] = (R if y % 6 < 2 else W) if XMAS else R if y % 6 == 0 else Y
for y in range(28, 39):
    d = 4 if y < 31 else 3
    for x in range(6 - d, 6 + d): SL[y][x] = BLK if y == 31 else W if x == 7 - d else G if XMAS else R
SL = [q[1:-1] for q in outlined([[0] + q + [0] for q in SL])] if len(outlined(SL)[0]) > 12 else outlined(SL)
assert (len(SL[0]), len(SL)) == (12, 40), (len(SL[0]), len(SL))
images.append(("sling", SL))
for i in (1, 2, 3): images.append((f"banana{i}", outlined(rot(banana, 8, 8, i * math.pi / 2, 8, 16))))      # spinning in flight

if XMAS: images.append(("bell", trim(rot(bell, 8, 5, 0, 8, 10))))                                             # shape 22
gen = bytearray()
comp = [bytearray(), bytearray()]
tab = []
for name, im in images:
    pw, ph = len(im[0]), len(im)
    for sh in (0, 1):
        if name == 'sling': sh = 0           # it always stands on an even pixel
        rows = [[0] * sh + r + [0] * ((-(pw + sh)) % 2) for r in im]
        bw = len(rows[0]) // 2
        data = [[mbyte(r[2 * i], r[2 * i + 1]) for i in range(bw)] for r in rows]
        # generic image: rows stored right to left, inside one page
        size = bw * ph
        assert size <= 256 and bw <= 9, (name, bw, ph)
        if len(gen) // 256 != (len(gen) + size - 1) // 256:
            gen += bytes(-len(gen) % 256)
        goff = len(gen)
        for d in data: gen += bytes(reversed(d))
        # compiled code; scr = &70
        code = bytearray()
        if name == 'sling': data = data[:0]
        for j, d in enumerate(data):
            solid, part = [], []
            for i, v in enumerate(d):
                if not v: continue
                l = any(v & b for b in (0x80, 0x20, 8, 2)); r = any(v & b for b in (0x40, 0x10, 4, 1))
                (solid if l and r else part).append((v, i, 0x55 if l else 0xAA))
            last = None
            for v, i, _ in sorted(solid):
                code += bytes([0xA0, i * 8])
                if v != last: code += bytes([0xA9, v])
                code += bytes([0x91, 0x70]); last = v
            for v, i, m in part:
                code += bytes([0xA0, i * 8, 0xB1, 0x70, 0x29, m, 0x09, v, 0x91, 0x70])
            if j == ph - 1: code += b"\x60"
            else:   # INC scr : LDA #7 : BIT scr : BNE +3 : JSR nextrow
                code += bytes([0xE6, 0x70, 0xA9, 7, 0x24, 0x70, 0xD0, 3, 0x20, 0x00, 0x19 + 0])
                fix = len(code) - 2
                code[fix:fix + 2] = bytes([0x03, 0x0E])
        if name == 'sling': code = b""
        bank = 0 if len(comp[0]) + len(code) <= 16384 else 1; base = 0x8000 + len(comp[bank])
        comp[bank] += code
        assert len(comp[bank]) <= 16384
        opaque = sum(1 for d in data for v in d if v)
        tab.append(dict(name=name, sh=sh, bw=bw, ph=ph, pw=pw, goff=goff, bank=bank, addr=base, code=len(code), opaque=opaque))

assert len(gen) <= 16384
open(f"{OUT}/sprg.bin", "wb").write(gen)

# ---- the panel under the scenery, and the title picture
import panel
from font import FONT, glyph
open(f"{OUT}/screen.bin", "wb").write(panel.still(XMAS))
import title
def mode2(p): return bytes(mbyte(p[row + y][bx * 2], p[row + y][bx * 2 + 1]) for row in range(0, len(p), 8) for bx in range(80) for y in range(8))
scr = (title.xdraw() if XMAS else title.draw()).p[6:226]                 # 220 lines, then text that the program writes in MODE 1
scr = [[v or BLK for v in q] for q in scr] + [[K] * 160 for _ in range(36)]
for i, ch in enumerate("LOADING"):                                       # until it has loaded, one big word in MODE 2
    for j, bits in enumerate(glyph(ch)):
        for x in range(8):
            if bits >> (7 - x) & 1: scr[232 + 2 * j][52 + i * 8 + x] = scr[233 + 2 * j][52 + i * 8 + x] = Y
open(f"{OUT}/title.bin", "wb").write(mode2(scr))

# ---- the scenery, packed: a byte column at a time, top to bottom ----
pics = [f() for f in places.PLACES]
def pack(d, cuts=()):
    """0 ends. 1-31: that many bytes follow. 32-127: n-31 bytes again from the column to the left, 200 back.
    128-255: n-125 bytes again from (the next byte) back, 1-200, or 201-255 for 2 to 56 columns to the left"""
    back = [0, *range(1, 201), *(200 * v for v in range(2, 57))]
    n = len(d); cost = [0] * (n + 1); how = [None] * n; runs = [0] * 256
    cost[n] = 1
    for i in range(n - 1, -1, -1):                      # the cheapest way to finish from each place
        for o in range(1, 256): runs[o] = min(runs[o] + 1, 130) if i >= back[o] and d[i] == d[i - back[o]] else 0
        o = max(range(1, 256), key=runs.__getitem__); c, h = 1 << 30, None
        for m in range(1, min(runs[200], 96) + 1):
            if 1 + cost[i + m] < c: c, h = 1 + cost[i + m], (m, 200)
        for m in range(3, runs[o] + 1):
            if 2 + cost[i + m] < c: c, h = 2 + cost[i + m], (m, o, 1)
        for m in range(1, min(31, n - i) + 1):
            if 1 + m + cost[i + m] < c: c, h = 1 + m + cost[i + m], (m, 0)
        cost[i], how[i] = c, h
    out = bytearray(); chk = bytearray(); i = 0; ends = [0]
    while i < n:
        m, o, *far = how[i]
        out += bytes([128 + m - 3, o]) if far else bytes([31 + m]) if o else bytes([m]) + bytes(d[i:i + m])
        for v in range(m): chk.append(chk[-back[o]] if o else d[i + v])
        i += m; ends.append(len(out))
    assert len(out) + 1 == cost[0] and chk == bytes(d)
    return out, ends
plain = [bytes(mbyte(p.p[y][x], p.p[y][x + 1]) for x in range(0, 160, 2) for y in range(200)) for p in pics]
packed = [pack(d) for d in plain]
order = "0123456789 !-#=ABCDEFGHIJKLMNOPQRSTUVWXYZ:;."
def eq(name, vals):
    vals = list(vals); return f".{name}\n" + "".join("    EQUB " + ",".join(map(str, vals[i:i + 16])) + "\n" for i in range(0, len(vals), 16))
b8 = lambda v: v & 255
with open(f"{OUT}/tables.asm", "w") as f:
    f.write("\\ generated by tools/gen.py\n")
    f.write(eq("imgW", [t["bw"] for t in tab]) + eq("imgH", [t["ph"] for t in tab]))
    f.write(eq("imgHW", [t["pw"] // 2 for t in tab]) + eq("imgHH", [t["ph"] // 2 for t in tab]))
    f.write(eq("imgCL", [t["addr"] & 255 for t in tab]) + eq("imgCH", [t["addr"] >> 8 for t in tab]) + eq("imgCB", [6 - t["bank"] for t in tab]))
    F = sim.FHW, sim.FHH        # shapes: 0-7 plank, 8-11 crate, 12 orange, 13 jar, 14 melon, 15 banana, 16 pomegranate, 17 seed
    f.write(eq("dimW", sim.PHW + [4] * 4 + [F[0][0], 4] + F[0][1:] + [2, 6, 4, 4, 4, 4]) + eq("dimH", sim.PHH + sim.CHH + [F[1][0], 5] + F[1][1:] + [3, 20, 4, 4, 4, 5]))
    f.write("ALIGN 256\n.rest\n"); blob = bytearray(); ro = [0] * len(tab); rp = [0] * len(tab)
    for sh in (0, 4, 8, 13) + (22,) * XMAS:    # resting pictures for stamping into the clean copy, each inside one page
        for i in (sh * 2, sh * 2 + 1):
            t = tab[i]; d = gen[t["goff"]:t["goff"] + t["bw"] * t["ph"]]
            if len(blob) // 256 != (len(blob) + len(d) - 1) // 256: blob += bytes(-len(blob) % 256)
            ro[i], rp[i] = len(blob) & 255, len(blob) >> 8; blob += d
    sl = tab[36]; sling = gen[sl["goff"]:sl["goff"] + sl["bw"] * sl["ph"]]; rp[36] = "(4-HI(rest))AND255"     # (copied to gbuf)
    f.write(eq("rest_data", list(blob)) + eq("restO", ro) + eq("restP", rp))
    f.write(eq("bounce", sim.BOUNCE) + f"    ASSERT CHARGE = {sim.CHARGE}\n    ASSERT HUNG = {sim.HUNG}\n")
    f.write(eq("colb", [mbyte(c, c) for c in range(9)]))
    for n, d in (("crack", sim.CRACK), ("smash", sim.SMASH)):      # plank, crate
        f.write(eq(n + "L", [d[k] & 255 for k in (1, 2)]) + eq(n + "H", [d[k] >> 8 for k in (1, 2)]))
    f.write(f"    ASSERT MAXBROKE = {sim.MAXBROKE}\n    ASSERT SHOVE = {sim.SHOVE}\n    ASSERT SWING = {sim.SWING}\n    ASSERT TIPPED = {sim.TIPPED}\n    ASSERT TIPCRACK = {sim.TIPCRACK}\n    ASSERT SEEDSIDE = {sim.SEEDSIDE}\n    ASSERT SEEDDROP = {sim.SEEDDROP}\n")
    for n, d in (("sdck", sim.SIDECRACK), ("sdsm", sim.SIDESMASH), ("dpck", sim.DROPCRACK), ("dpsm", sim.DROPSMASH)):  # by fruit
        f.write(eq(n + "L", [v & 255 for v in d]) + eq(n + "H", [v >> 8 for v in d]))
    f.write(eq("pushT", sim.PUSH) + eq("slope", sum(sim.SLOPE[1:], [])) + eq("tipv", [n * 20 for n in range(9)]))
    cx, cy = zip(*CRACKS)
    f.write(eq("ckX", map(b8, cx)) + eq("ckY", map(b8, cy)))
    vx, vy = zip(*sim.SEEDV)
    f.write(eq("sdXL", map(b8, vx)) + eq("sdXH", [b8(v >> 8) for v in vx]) + eq("sdYL", map(b8, vy)) + eq("sdYH", [b8(v >> 8) for v in vy]))
# The instructions: text, with numbers for changes of ink (1-7), pictures of fruit (8-11) and runs of spaces (12-27: 2-17)
def centre(q): return " " * ((40 - len(q)) // 2) + q
def key(name, what): return [1, "    " + name.ljust(13), 3, what + "\n"]
def fruit(n, name, tap, hold): return [" " * 4, 8 + n, " " * 6, 2, f"{name}  ", 3, tap + "\n", " " * 10, "CHARGE: " + hold + "\n\n"]
N = ("REINDEER", "FATHER XMAS", "SLED", "BAUBLE") if XMAS else ("ORANGE", "MELON", "BANANA", "POMEGRANATE")
PAGE = [2, centre("HOW TO PLAY " + ("AT CHRISTMAS" if XMAS else NAME)) + "\n", 3, centre("HIT THE PIES AND BELLS" if XMAS else "SMASH ALL THE JAM JARS") + "\n\n",
    *key("LEFT RIGHT", "AIM"), *key("UP DOWN", "POWER"), *key("SPACE", "TAP FIRE - HOLD CHARGE"), *key("F", "SWAP" if XMAS else "SWAP FRUIT"),
    *key("R", "RESTART - COSTS A LIFE"), *key("S", "SOUND ON OFF"), *key("ESCAPE", "QUIT"), *key("3 LIVES", "1 MORE EVERY 5000"), "\n",
    *fruit(0, N[0], "LEAPS AND LANDS" if XMAS else "THE ALL-ROUNDER", "BOUNCES BACK"), *fruit(1, N[1], "BREAKS BLOCKS", "SHAKES THE GROUND"),
    *fruit(2, N[2], "FLIES BACK", "TURNS SOONER"), *fruit(3, N[3], "SHATTERS" if XMAS else "BURSTS", "BREAKS IN THE AIR" if XMAS else "BURSTS IN THE AIR")[:-1], "CHARGE: " + ("BREAKS" if XMAS else "BURSTS") + " IN THE AIR\n\n",
    2, centre("1-3 START  SPACE PLAY  C " + ("ORCHARD" if XMAS else "CHRISTMAS"))]
SPLIT = 11                                                      # the row of the page that the fruit's colours begin in
def squeeze(page, wide=40):
    import re
    assert all(len(q) <= wide for q in "".join(v for v in page if isinstance(v, str)).split("\n"))
    assert "".join(v for v in page if isinstance(v, str)).count("\n") < 25
    parts = [q for v in page for q in ([v] if isinstance(v, int) else re.split("( {2,17})", v)) if q != ""]
    return [len(q) + 10 if isinstance(q, str) and len(q) > 1 and not q.strip(" ") else q for q in parts]
def codes(page, wide=40): return sum([[224 + v] if isinstance(v, int) else [order.index(c) if c != "\n" else 255 for c in v] for v in squeeze(page, wide)], []) + [254]
# the high score table: its headings, and what is in it to begin with
with open(f"{OUT}/scoretext.asm", "w") as f:
    f.write(f"SPACE = {order.index(' ')}\nLETTER_A = {order.index('A')}\n")
    f.write(eq("scorehead", codes([2, "\n\n" + centre("HIGH SCORES")])) + eq("scorewell", codes([2, "\n\n" + centre("A GOOD SCORE!") + "\n", 3, centre("TYPE YOUR NAME - RETURN")])))
def rows(*q): return [v for col, z in q for v in (col, z.center(40))]
CREDITS = codes(rows((1, CREDIT + "  " + VERSION), (3, "1 EASY   2 MEDIUM   3 HARD"), (3, "I INFO   M MUSIC   C " + ("ORCHARD" if XMAS else "CHRISTMAS")), (2, "PRESS SPACE TO START")), 160)      # (four full rows)
NAMES = "HOLLY IVY ROBIN CAROL NOEL TINSEL CLOVE NUTMEG" if XMAS else "BRAMLEY PIPPIN DAMSON QUINCE MEDLAR RUSSET SLOE CRAB"
open(f"{OUT}/scores.bin", "wb").write(b"".join(bytes([order.index(c) for c in n.ljust(8)] + [int(f"{v // 10000:02}", 16), int(f"{v // 100 % 100:02}", 16), 0, 0])
    for n, v in zip(NAMES.split(), (12000, 10000, 8000, 7000, 6000, 4000, 3000, 2000) if XMAS else (20000, 16000, 12000, 10000, 8000, 6000, 4000, 2000))))
with open(f"{OUT}/titletext.asm", "w") as f:
    more = codes(rows((2, "PRESS SPACE TO START"))); assert len(CREDITS) + len(more) <= 256
    f.write(eq("titletext", CREDITS + more) )
with open(f"{OUT}/tables.asm", "a") as f: f.write(f"PROMPT = {len(CREDITS)}\nINFOROW = {SPLIT}\n")
with open(f"{OUT}/bank5.asm", "w") as f:
    f.write("\\ generated by tools/gen.py\n")
    ax, ay = [], []
    for a in range(32):
        th = math.radians(-6 + a * 2.75); ax.append(round(math.cos(th) * 152)); ay.append(round(math.sin(th) * 304))
    assert min(ax) >= 0
    f.write(eq("aimX", ax) + eq("aimYL", [b8(v) for v in ay]) + eq("aimYH", [b8(v >> 8) for v in ay]))
    f.write(eq("aimD", [abs(round(-6 + a * 2.75)) for a in range(32)]) + eq("aimS", [int(-6 + a * 2.75 <= -.5) for a in range(32)]))
    f.write(f"HEART = {order.index(';')}\n")
    say = lambda a, z: a.ljust(12) + z.rjust(14)
    MSG = [say(a, z) for a, z in zip(N, ("HOLD TO BOUNCE", "HOLD TO SLAM", "HOLD TO CURVE", "HOLD TO BURST"))] + ["",
           "ALL SMASHED!", "SOME LEFT" if XMAS else "JARS LEFT", "YOU DID IT!"]
    MSG += [m.ljust(18) + "=" * 8 for m in ("BOUNCE", "SLAM", "TIGHT TURN", "AIR BURST")]      # 8 to 11: the charge
    MSG += [f"{i + 1}  {L['name']}" for i, L in enumerate(sim.LEVELS)]                      # from 12: the levels
    assert all(len(m) <= 26 for m in MSG) and all(m[20:].strip() == "" for m in MSG[12:])
    f.write(eq("messages", [order.index(c) for m in MSG for c in m.ljust(26)]))
    f.write(eq("msglo", [26 * i & 255 for i in range(len(MSG))]) + eq("msghi", [26 * i >> 8 for i in range(len(MSG))]))
    f.write(eq("page", codes(PAGE)))
    # The message across the play area when a level ends: four lines each for one won, one lost, the last one won and game over
    spare, left, last = "SPARE SHOTS 0000" if XMAS else "SPARE FRUIT 0000", "LIVES LEFT 0", "JUST IN TIME!"
    END = [("LEVEL CLEAR!", spare, "PRESS SPACE", "FOR NEXT LEVEL"), ("OUT OF SHOTS" if XMAS else "OUT OF FRUIT", left, "PRESS SPACE", "TO TRY AGAIN"),
           ("ALL LEVELS CLEAR", spare, "PRESS SPACE", "TO START AGAIN"), ("GAME OVER", "NO LIVES LEFT", "PRESS SPACE", "TO FINISH")]
    text, where = [], {}
    for m in [last] + [m for q in END for m in q]:
        if m not in where: where[m] = len(text); text += [len(m)] + [order.index(c) for c in m]
    assert max(map(len, where)) <= 16 and len(text) < 256
    f.write(eq("entext", text) + eq("enline", [where[m] for q in END for m in q]))
    f.write(f"ENLAST = {where[last]}\nENSPARE = {where[spare] + 13}\nENLIVES = {where[left] + 12}\n")
    f.write(eq("skills", [order.index(c) for m in ("  EASY", "MEDIUM", "  HARD") for c in m]))
    f.write(f"NLEVELS = {len(sim.LEVELS)}\n")
    shown = []
    for i, L in enumerate(sim.LEVELS):
        th = L["things"]; assert len(th) < sim.N
        w = sim.World(i); assert w.slx % 2 == 0
        for b in sim.baskets(L): assert len(b) <= 9 and max(map(b.count, b)) <= 3
        out = [len(th), w.jars()] + [v for b in sim.baskets(L) for v in (sum(b.count(k) << 2 * k for k in range(4)), b[0])] + [L["place"], w.slx, w.sly, int(w.flip)]
        cords = []
        for q in th:
            if q[0] == sim.SOLID:
                assert q[1] % 2 == q[3] % 2 == q[4] % 4 == 0 and q[4] < 128
                out += [q[0] | q[4] // 4 << 3, q[1], q[2], q[3]]
            else:
                hung = q[4:] == ("hung",); out += [q[0] | hung << 3, q[1], q[2], q[3]]
                if hung: cords += [q[1], max(u[2] + u[4] for u in th if u[0] == sim.SOLID and u[1] <= q[1] < u[1] + u[3] and u[2] < q[2]), q[2] - 5]
        assert len(cords) <= 12
        if XMAS: assert all(i % 2 for i, q in enumerate(th, 1) if q[4:] == ("hung",)), L["name"] + ": only a thing at an odd place can be a bell"
        shown.append(dict(place=L["place"], sling=(w.slx, w.sly), ledges=[q[1:] for q in th if q[0] == sim.SOLID], cords=[cords[k:k + 3] for k in range(0, len(cords), 3)]))
        f.write(eq(f"level{i}", out + [len(cords)] + cords))
    f.write(eq("lights", [v ^ 7 for p in pics for v in p.cols]))
    f.write(eq("tiles", [mbyte(q[x], q[x + 1]) for T in places.TILES for q in T for x in (0, 2)]))
    f.write(eq("slingim", sling))
    C = range(sim.CHARGE + 1)
    f.write(eq("pullM", [c * sim.PULL for c in C]) + f"    ASSERT LIFT = {sim.LIFT}\n" + eq("curlB", sim.TURN))
    f.write(eq("fuseLo", [(sim.CHARGE - c) * sim.FUSE & 255 for c in C]) + eq("fuseHi", [(sim.CHARGE - c) * sim.FUSE >> 8 for c in C]))
    f.write(eq("reach", [c * sim.THUMP for c in C]) + eq("kickLo", [b8(-128 - c * 32) for c in C]) + eq("kickHi", [b8((-128 - c * 32) >> 8) for c in C]))
    hazel = open(f"{OUT}/hazel.asm", "w")
    hazel.write(eq("glyphs", [v for c in order for v in glyph(c)]))
    hazel.write(".pals\n    SKIP 16\n" + eq("palone", panel.palette(panel.bands(XMAS)[0])) + eq("paltwo", panel.palette(panel.bands(XMAS)[1])))
    hazel.write(f"    ASSERT SECOND = {panel.SECOND}\n")
    for n, (q, _) in enumerate(packed):                 # each is a file of its own on the disc
        assert len(q) < 4096; open(f"{OUT}/pic{n}.bin", "wb").write(q + b"\0")
    f.write(f"NPLACES = {len(packed)}\n")
    # what moves in the scenery (see animate)
    for n, p in enumerate(pics):
        q = p.cycle; d = [0]
        if q:
            speed, slots, steps = q; assert 3 + len(steps) * len(slots) < 256
            d = [speed, len(steps), len(slots)] + [s << 4 | c ^ 7 for st in steps for s, c in zip(slots, st)]
        hazel.write(eq(f"cyc{n}", d))
    for n, h in (("cyclo", "LO"), ("cychi", "HI")): hazel.write(f".{n}\n    EQUB " + ",".join(f"{h}(cyc{i})" for i in range(len(pics))) + "\n")
    hazel.write(f"CLOCKX = {places.CLOCK[0]}\nCLOCKY = {places.CLOCK[1]}\n")
    hx = [round(math.sin(i * math.pi / 6) * 1.15 * 256) for i in range(12)]; hy = [round(-math.cos(i * math.pi / 6) * 2.3 * 256) for i in range(12)]
    for n, q in (("handX", hx), ("handY", hy)): hazel.write(eq(n + "L", map(b8, q)) + eq(n + "H", [b8(v >> 8) for v in q]))
    dr = [(0, 0, 0, 0, 128) if i in places.CLOCKS else places.DRIFT.get(i, (0, 0, 0, 0, 0)) for i in range(len(pics))]      # 128 is a clock instead
    for i, (x, top, wide, high, n) in enumerate(dr):
        if 0 < n < 128: assert x % 2 == top % 8 == 0 and (wide, high) == (34, 32) and n < 32 and all(pics[i].p[yy][u] == pics[i].p[yy][x + u % 2] for yy in range(top, top + 32) for u in range(x + 32, x + 36 + 2 * n)), "a cloud needs clear sky"
    at = [0x8000 + q[1] // 8 * 640 + q[0] * 4 for q in dr]
    hazel.write(eq("driftn", [q[4] for q in dr]) + eq("driftx", [q[0] for q in dr]) + eq("driftt", [q[1] for q in dr]) + eq("driftl", [v & 255 for v in at]) + eq("drifth", [v >> 8 for v in at]))
    hazel.close()
    for n, h in (("lvlo", "LO"), ("lvhi", "HI")): f.write(f".{n}\n    EQUB " + ",".join(f"{h}(level{i})" for i in range(len(sim.LEVELS))) + "\n")
for t in tab: print(t, file=sys.stderr)
print("generic", len(gen), "compiled", [len(c) for c in comp], file=sys.stderr)
import json; json.dump([{k: t[k] for k in ("bw", "ph", "pw", "goff")} for t in tab], open(f"{OUT}/images.json", "w"))
json.dump(CRACKS, open(f"{OUT}/cracks.json", "w"))
print("pictures", [len(q) for q, _ in packed], file=sys.stderr)
open(f"{OUT}/scenery.dat", "wb").write(b"".join(plain))      # for check.mjs
json.dump(dict(clocks=places.CLOCKS, clock=places.CLOCK, tiles=[[mbyte(q[x], q[x + 1]) for q in T for x in (0, 2)] for T in places.TILES], levels=shown), open(f"{OUT}/scenery.json", "w"))
for i in (0, 1): open(f"{OUT}/sprc{i+1}.bin", "wb").write(comp[i])
