#!/usr/bin/env python3
"""Reference model of the falling tower, in the integers the 6502 uses.
x is 8.8 in MODE 2 pixels, y is 8.8 in lines, one step is 1/50s."""
import math
FRUIT, PLANK, CRATE, JAR, SEED, SOLID = 0, 1, 2, 3, 4, 5     # a solid is a ledge or a wall: part of the scenery
ORANGE, MELON, BANANA, POM = 0, 1, 2, 3
GONE, REST, LOOSE = 0, 1, 2
G, GROUND, N, NB = 20, 184, 16, 22      # N things can be met; NB counts six seeds too
PHH = [4, 9, 14, 16, 16, 16, 14, 9]; PHW = [7, 7, 6, 4, 2, 4, 6, 7]
CHH = [8, 10, 11, 10]
FHW, FHH = [3, 5, 4, 4], [7, 8, 4, 7]   # half sizes of the fruit
NEVER = 0x7FFF
LOW = 168                               # a banana lower than this won't be back before it lands
# speeds that crack a block and that break it outright, in 1/256ths a step
CRACK = {PLANK: 320, CRATE: 256}        # a block landing on a block; crates are heavier
SMASH = {PLANK: 480, CRATE: 384}
SHOVE = 192                             # sideways, a flying block only cracks
#            orange melon banana pomegranate
SIDECRACK = [176, 112, 96, 176]         # fruit flying into the side of a block (pixels)
SIDESMASH = [448, 192, 320, 448]
PUSH = [96, 96, 48, 96]                  # slower than this and the fruit just stops at it
DROPCRACK = [384, 256, 224, 384]        # fruit coming down on a block (lines)
DROPSMASH = [800, 448, 640, 800]
SEEDSIDE, SEEDDROP = 176, 384           # a pomegranate seed can crack a block, but not shift it
SWING, TIPPED, TIPCRACK = 96, 160, 256  # a toppling plank: its middle's speed, and its top's speed to shift or crack a block
SLOPE = [None] + [[int(m * r) for r in range(8)] for m in (.83, 2, 4.83)]     # lines a tilted plank rises, by pixels from its middle
MAXBROKE = 2                            # most blocks that blocks may break in one step
SEEDV = [(-150, -330), (40, -430), (170, -300), (300, -140), (-260, -180), (110, -190)]
# Space held down charges a fruit's special, 0 (a tap) to CHARGE
CHARGE = 8
BOUNCE = [2, 3, 4, 4, 5, 5, 6, 6, 7]    # orange: springy. Eighths of its speed kept in a bounce
PULL = 5                                # melon: falls harder by this much a step for each point, and the ground shakes
THUMP = 6                               # pixels each side of where it lands, for each point
LIFT = 12                               # banana: a boomerang. It floats, with this much less pull,
TURN = [10, 11, 12, 13, 14, 16, 18, 20, 22] # and is drawn back towards the sling by this much a step until it hits something
FUSE = 64                               # pomegranate: bursts in the air, this much falling speed sooner for each point; a seed more for four
HUNG = 128                              # slip of a ledge, and of a jar on a cord until it is hit: they need nothing under them
import os
XMAS = os.environ.get("SET") == "xmas"         # which of the two sets of levels: the same game with other art
if XMAS: from xlevels import LEVELS
else: from levels import LEVELS
def aim(a, p, fruit=0, flip=False):
    """a 0-31, p 1-16 -> launch velocity"""
    th = math.radians(-6 + a * 2.75)
    vx, vy = round(math.cos(th) * 152), round(math.sin(th) * 304)   # full power /4
    sx = -1 if vx < 0 else 1; sy = -1 if vy < 0 else 1
    f = lambda v: (abs(v) * p) >> 2
    vx, vy = sx * f(vx), -sy * f(vy)
    if fruit == MELON: vx -= vx >> 3; vy -= vy >> 3       # heavy: flies short
    if fruit == BANANA: vx += vx >> 1                     # thrown flat and fast
    return -vx if flip else vx, vy
def s16(v): return (v + 32768) % 65536 - 32768

EASY, MEDIUM, HARD = range(3)
def baskets(lv): return [lv["fruit"], lv.get("medium", lv["fruit"]), lv.get("hard", lv.get("medium", lv["fruit"]))]
class World:
    def __init__(s, level=0, skill=EASY):
        lv = LEVELS[level]; s.slx, foot = lv.get("sling", (20, GROUND)); s.sly = foot - 34; s.flip = lv.get("flip", False)
        e = [(FRUIT, s.slx, s.sly, 0)] + lv["things"]
        assert len(e) <= N; n = len(e); e += [(PLANK, 0, 0, 0)] * (NB - n)
        b = baskets(lv)[skill]; s.basket = [b.count(f) for f in range(4)]; s.fruit = b[0]
        s.k = [l[0] for l in e]; s.x = [l[1] << 8 for l in e]; s.y = [l[2] << 8 for l in e]
        s.ang = [0 if l[0] == SOLID else l[3] for l in e]; s.vx = [0] * NB; s.vy = [0] * NB; s.spin = [0] * NB
        s.st = [GONE] + [REST] * (n - 1) + [GONE] * (NB - n); s.hp = [2] * NB; s.tum = [0] * NB; s.life = [0] * NB
        s.slip = [0] * NB
        for i, l in enumerate(e):                       # a solid is given by its left, top, width and height
            if l[0] == SOLID: s.x[i], s.y[i] = (l[1] + (l[3] >> 1)) << 8, l[2] << 8
            if l[0] == SOLID or l[4:] == ("hung",): s.slip[i] = HUNG
        s.box = [None if s.st[i] != REST else (e[i][1], e[i][1] + e[i][3] - 1, e[i][2], e[i][2] + e[i][4] - 1) if s.k[i] == SOLID else s.full(i) for i in range(NB)]
        s.chg = s.thump = s.thx = s.ths = 0
        s.unst = 0; s.sweep = 0; s.events = []; s.touched = False; s.broke = 0; s.tipped = 0
    def jars(s): return sum(s.k[i] == JAR and s.st[i] != GONE for i in range(1, N))
    def copy(s):
        w = World.__new__(World); w.__dict__ = {k: list(v) if isinstance(v, list) else v for k, v in s.__dict__.items()}; return w
    def idx(s, i): return s.ang[i] >> 5 if s.k[i] == PLANK else (s.ang[i] >> 5) & 3 if s.k[i] == CRATE else 0
    def dims(s, i):
        k, j = s.k[i], s.idx(i)
        return (PHW[j], PHH[j]) if k == PLANK else (4, CHH[j]) if k == CRATE else (FHW[s.fruit], FHH[s.fruit]) if k == FRUIT else (2, 3) if k == SEED else (4, 5)
    def full(s, i):
        x, y = s.x[i] >> 8, s.y[i] >> 8
        hw, hh = {PLANK: (2, 16) if s.idx(i) == 4 else (8, 4), CRATE: (4, 8), JAR: (4, 5)}[s.k[i]]
        return (x - hw, x + hw - 1, y - hh, y + hh - 1)
    def fire(s, a, p, fruit=None, chg=0):
        s.chg = chg; s.thump = s.ths = 0
        s.fruit = s.fruit if fruit is None else fruit; s.basket[s.fruit] -= 1; s.touched = False; s.slip[0] = int(s.fruit == BANANA)
        s.st[0] = LOOSE; s.x[0], s.y[0] = s.slx << 8, s.sly << 8; s.vx[0], s.vy[0] = aim(a, p, s.fruit, s.flip); s.life[0] = 250; s.spin[0] = 0; s.ang[0] = 0
    def quiet(s): return s.unst == 0 and LOOSE not in s.st
    # ---- changes of state
    def smash(s, i, why="break"):
        s.st[i] = GONE; s.box[i] = None; s.unst = 32; s.events.append((why if s.k[i] != JAR else "splat", i))
    def damage(s, i):
        s.hp[i] -= 1
        if s.hp[i] == 0: s.smash(i)
    def wake(s, i, vx, vy, spin):
        s.unst = 32; s.tum[i] += 1; s.slip[i] = 0
        if s.tum[i] == 6: return s.smash(i)
        s.st[i] = LOOSE; s.box[i] = None; s.vx[i], s.vy[i], s.spin[i] = vx, vy, spin; s.life[i] = 200
        s.x[i] &= ~255; s.y[i] &= ~255
        s.events.append(("wake", i))
    def bash(s, b, v, crack, smash):
        """The fruit hits block b at speed v"""
        if v >= crack[s.fruit]: s.damage(b)
        if v >= smash[s.fruit] and s.st[b] != GONE: s.damage(b)
    def crush(s, b, n):
        """n cracks for block b from another block"""
        for _ in range(n):
            if s.st[b] != REST or s.hp[b] == 1 and s.broke == MAXBROKE: return
            s.damage(b)
            if s.st[b] == GONE: s.broke += 1; s.events.append(("crush", b))
    def step(s):
        s.broke = 0; s.tipped = 0
        if s.unst:
            s.unst -= 1; s.support(s.sweep); s.sweep = (s.sweep + 1) % 16
        if s.thump:
            s.thump -= 1; s.shake(s.thump)
        for i in range(NB):
            if s.st[i] == LOOSE: s.body(i)
    def shake(s, i):
        """The ground shakes under block i after a heavy melon lands"""
        if s.st[i] != REST or s.k[i] == SOLID or s.box[i][3] + 1 != s.ths: return
        d = (s.x[i] >> 8) - s.thx
        if abs(d) > s.chg * THUMP: return
        if s.k[i] in CRACK: s.crush(i, 1)
        if s.st[i] == REST: s.wake(i, 64 if d >= 0 else -64, -128 - s.chg * 32, 5 if d >= 0 else -5)
    def support(s, i):
        if s.st[i] != REST or s.slip[i] == HUNG: return
        L, R, T, B = s.box[i]
        if B + 1 >= GROUND: return
        x = s.x[i] >> 8; fl = fr = False
        for o in range(N):
            if s.box[o] and s.box[o][2] == B + 1 and s.box[o][0] <= R and s.box[o][1] >= L:
                fl |= s.box[o][0] <= x; fr |= s.box[o][1] >= x
        if fl and fr: return
        if fl: s.wake(i, 96, 0, 5)
        elif fr: s.wake(i, -96, 0, -5)
        else: s.wake(i, 0, 0, 0)
    def body(s, i):
        s.life[i] -= 1
        if s.life[i] == 0: return s.smash(i, "end")
        oldy = s.y[i] >> 8
        s.vy[i] += G
        if i == 0:
            if s.fruit == MELON and s.vy[0] >= 0: s.vy[0] += s.chg * PULL
            if s.fruit == BANANA and not s.touched: s.vy[0] -= LIFT; s.vx[0] += TURN[s.chg] if s.flip else -TURN[s.chg]
        s.x[i] = (s.x[i] + s.vx[i]) & 0xFFFF; s.y[i] = (s.y[i] + s.vy[i]) & 0xFFFF
        s.ang[i] = (s.ang[i] + s.spin[i]) & 255
        if abs(s.spin[i]) == 8 and s.idx(i) == 0: s.spin[i] = 0     # lined up: stop turning
        xi = s.x[i] >> 8
        if xi < 12 or xi >= 148:
            far = i == 0 and s.fruit == BANANA and ((xi < 12 or xi >= 200) if s.flip else xi >= 148)
            if i == 0 and not far: return s.smash(i, "end")
            edge = (12 if xi < 12 or xi >= 200 else 147) << 8
            if i: s.x[i] = edge; s.vx[i] = -(s.vx[i] >> 1)          # blocks bounce off the edge
            elif s.touched or s.y[0] >> 8 >= LOW: s.touched = False; s.x[0] = edge; s.vx[0] = 0     # a boomerang stops there if it has hit something or is about to land, and is drawn back
        if s.y[i] >> 8 < 18: s.y[i] = 18 << 8; s.vy[i] = 0
        hw, hh = s.dims(i)
        fl = fr = False; land = None; surf = 255
        if (s.y[i] >> 8) + hh > GROUND: fl = fr = True; surf = GROUND
        for b in range(N - 1, -1, -1):
            if not s.box[b]: continue
            x, y = s.x[i] >> 8, s.y[i] >> 8
            oL, oR, oT, oB = s.box[b]
            if x + hw - 1 < oL or oR < x - hw or y + hh - 1 < oT or oB < y - hh: continue
            if s.k[b] == JAR and (abs(s.vy[i]) >= 256 or abs(s.vx[i]) >= 128):
                s.smash(b)
                if i == 0 and s.fruit == BANANA: continue       # it flies on through a jar
                if i == 0: s.touched = True
                s.vx[i] >>= 1; continue
            if i == 0: s.touched = True
            mid = s.k[b] == SOLID and oL <= x <= oR         # well over or under a ledge, not beside it
            if s.vy[i] >= 0 and (oldy + hh <= oT + 4 or mid and oldy <= oT):
                fl |= oL <= x; fr |= oR >= x
                if oT < surf: surf = oT; land = None if s.k[b] == SOLID else b
            elif s.vy[i] < 0 and oldy - hh + 4 > oB:
                s.y[i] = (oB + 1 + hh) << 8; s.vy[i] = -(s.vy[i] >> 2)
            elif not mid: s.side(i, b)
        if surf != 255 and i == 0: s.touched = True
        if i == 0 and s.fruit == POM and (s.touched or s.chg and s.life[0] < 238 and s.vy[0] >= (CHARGE - s.chg) * FUSE): return s.burst()
        if surf == 255: return
        if fl and fr: s.landing(i, surf, land, hh)
        else:
            s.vy[i] -= s.vy[i] >> 2
            if fl:
                s.spin[i] = 5
                if s.vx[i] < 96: s.vx[i] += 24
            else:
                s.spin[i] = -5
                if s.vx[i] >= -96: s.vx[i] -= 24
    def burst(s):
        """The pomegranate splits into four seeds, or more if it was charged"""
        for j in range(4 + (s.chg >> 2)):
            i = N + j; s.k[i] = SEED; s.st[i] = LOOSE; s.x[i] = s.x[0]; s.y[i] = s.y[0] - 1024
            s.vx[i] = (s.vx[0] >> 1) + SEEDV[j][0]; s.vy[i] = SEEDV[j][1]
            s.ang[i] = s.spin[i] = s.slip[i] = 0; s.life[i] = 120
        s.smash(0, "burst")
    def misses(s, i, b):
        """The box round a tilted plank has two empty corners. Is block b in one of them?"""
        j = s.idx(i)
        if s.k[i] != PLANK or not j & 3: return False
        oL, oR, oT, oB = s.box[b]; x, y = s.x[i] >> 8, s.y[i] >> 8
        right = x >= s.x[b] >> 8
        off = SLOPE[j & 3][min(max(x - oR if right else oL - x, 0), 7)]     # how far the plank has risen or dropped there
        return oT > y + 5 - off if (j > 4) != right else oB < y - 5 + off
    def topple(s, i, b, right):
        """Plank i turns its top towards block b: hit it as hard as the top is moving"""
        v = -s.vx[i] if right else s.vx[i]
        v += abs(s.spin[i]) * 20
        if v < TIPPED: return False
        if s.tipped: return True                       # one a step: the next step will do
        s.tipped = 1
        if s.k[b] in CRACK and v >= TIPCRACK: s.crush(b, 1)
        s.vx[i] >>= 2
        if s.st[b] == REST:
            nv = (v >> 1) + (v >> 3) if s.k[b] == PLANK else v >> 1
            s.wake(b, -nv if right else nv, -64, -6 if right else 6)
        return True
    def side(s, i, b):
        if s.misses(i, b): return
        right = (s.x[i] >> 8) >= s.x[b] >> 8           # we are to its right
        solid = s.k[b] == SOLID
        if s.k[i] == PLANK and not solid and s.spin[i] and (s.spin[i] < 0) == right and s.topple(i, b, right): return
        v = s.vx[i]
        toward = v < 0 if right else v >= 0
        if s.k[i] == SEED or solid or not toward or abs(v) < (160 if i else PUSH[s.fruit]):
            if s.k[i] == SEED and toward and abs(v) >= SEEDSIDE and s.k[b] in CRACK: s.crush(b, 1)
            s.x[i] += 256 if right else -256
            if toward: s.vx[i] = -(v >> 1)
            return
        heavy = i == 0 and s.fruit == MELON
        if i == 0: s.bash(b, abs(v), SIDECRACK, SIDESMASH)
        if s.k[i] in CRACK and s.k[b] in CRACK and abs(v) >= SHOVE: s.crush(b, 1)
        s.vx[i] = v - (v >> 3) if heavy else -(v >> 1) if i == 0 and s.fruit == ORANGE and s.chg else v >> 1
        if s.st[b] == REST:
            nv = v if heavy else v - (v >> 2) if i == 0 and not s.slip[0] else v >> 1
            s.wake(b, nv, -64, 6 if v >= 0 else -6)
            s.slip[b] = s.slip[0] if i == 0 else 0    # banana skin rubs off
    def landing(s, i, surf, b, hh):
        v = s.vy[i]
        s.y[i] = (surf - hh) << 8
        if s.k[i] == SEED:
            if v < 160: return s.smash(i, "end")
            if v >= SEEDDROP and b is not None and s.k[b] in CRACK:
                s.crush(b, 1)
                if s.st[b] == GONE: s.vy[i] = v >> 1; return
            s.vy[i] = -(v >> 1); return
        if b is not None:
            if i == 0:
                s.bash(b, v, DROPCRACK, DROPSMASH)
            elif s.k[i] in CRACK and s.k[b] in CRACK:
                s.crush(b, 2 if v >= SMASH[s.k[i]] else 1 if v >= CRACK[s.k[i]] else 0)
            if s.st[b] == GONE: s.vy[i] = v >> 1; return       # crash on through
        if s.k[i] == JAR and v >= 384: return s.smash(i)
        if s.k[i] in (PLANK, CRATE) and v >= 900:
            s.damage(i)
            if s.st[i] == GONE: return
        if i == 0 and s.chg:
            if s.fruit == ORANGE and v >= 160: s.vy[0] = -(v >> 3) * BOUNCE[s.chg]; return
            if s.fruit == MELON and b is None and v >= 256 and not s.ths:
                s.thump = N; s.thx = s.x[0] >> 8; s.ths = surf
        if s.slip[i]: s.vx[i] -= 8 if s.vx[i] >= 0 else -8    # sliding: slows gently
        else: s.vx[i] -= s.vx[i] >> 2
        j = s.idx(i)
        if v >= (320 if i and j == 0 else 160): s.vy[i] = -(v >> 2); return
        s.vy[i] = 0
        still = 0 <= s.vx[i] + 32 < 64
        if i == 0:
            if still: s.smash(0, "end")
            return
        if j:
            s.spin[i] = 8 if j & (4 if s.k[i] == PLANK else 2) else -8
            if s.k[i] == PLANK and not s.slip[i]:       # it swings about its foot, so its middle moves too
                if s.spin[i] > 0: s.vx[i] = max(s.vx[i], SWING)
                else: s.vx[i] = min(s.vx[i], -SWING)
            return
        if s.slip[i] and not still: return
        s.settle(i, surf)
    def settle(s, i, surf):
        hh = {PLANK: 4, CRATE: 8, JAR: 5}[s.k[i]]
        s.ang[i] = 0; s.spin[i] = 0
        for t in range(4):
            s.y[i] = (surf - hh) << 8
            L, R, T, B = s.full(i)
            for o in range(N - 1, -1, -1):
                q = s.box[o]
                if q and L <= q[1] and q[0] <= R and T <= q[3] and q[2] <= B: break
            else:
                s.st[i] = REST; s.box[i] = (L, R, T, B); s.unst = 32; s.events.append(("rest", i)); return
            if surf - q[2] > 10:
                if s.k[o] != SOLID: break
                s.x[i] += 256 if s.x[i] >= s.x[o] else -256; continue       # a wall: shuffle away from it
            surf = q[2]
        s.smash(i)

def run(w, limit=3000):
    n = 0
    while not w.quiet() and n < limit: w.step(); n += 1
    assert n < limit
    return n
