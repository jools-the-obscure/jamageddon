#!/usr/bin/env python3
"""How forgiving is each level? A pretend player thinks of IDEAS shots at random, with any fruit in the basket, picks the one that would do
best on average when the angle, the power and the charge can each be one notch out, then fires with that much error.
Prints how often that player wins, and how many of all the opening shots smash each jar.
With "careful" the player thinks of 40 shots and fires them exactly: that one should nearly always win, or the level is down to luck.
Usage: fair.py [medium | hard] [careful] [games [level ...]]"""
import random, sys
from multiprocessing import Pool
from sim import *
AN, PO, CH = range(0, 32), range(6, 17), (0, 2, 4, 6, 8)
IDEAS = 12
def shoot(t):
    w, f, a, p, c = t; w = w.copy(); w.fire(a, p, f, c); run(w); return w
def left(w): return [i for i in range(1, N) if w.k[i] == JAR and w.st[i] != GONE]
def hits(t):
    row = []
    w, f, a = t
    for p in PO:
        for c in CH: row.append(((f, a, p, c), tuple(left(shoot((w, f, a, p, c))))))
    return row
def survey(pool, w): return dict(v for r in pool.map(hits, [(w, f, a) for f in range(4) if w.basket[f] > 0 for a in AN]) for v in r)
def near(f, a, p, c):
    k = CH.index(c)
    return [(f, x, y, CH[z]) for x in (a - 1, a, a + 1) if x in AN for y in (p - 1, p, p + 1) if y in PO
            for z in ((0,) if c == 0 else (k - 1, k, k + 1)) if 0 <= z < len(CH)]     # a tap is always a tap
def best(got, ideas): return max(random.sample(sorted(got), min(ideas, len(got))), key=lambda s: (-sum(len(got[n]) for n in near(*s)) / len(near(*s)), s[3] == 0))
if __name__ == "__main__":
    args = sys.argv[1:]; skill = 2 if "hard" in args else 1 if "medium" in args else 0; careful = "careful" in args
    args = [v for v in args if v.isdigit()]; games = int(args[0]) if args else 12
    random.seed(1)
    with Pool(4) as pool:
        for L in [int(v) - 1 for v in args[1:]] or range(len(LEVELS)):
            first = World(L, skill); fruit = sum(first.basket); jars = left(first); start = survey(pool, first); won = []; over = 0; seen = {}
            for _ in range(games):
                w = first; path = ()
                for k in range(fruit):
                    if path not in seen: seen[path] = survey(pool, w) if path else start
                    s = best(seen[path], 40 if careful else IDEAS); s = s if careful else random.choice(near(*s)); path += (s,); w = shoot((w, *s))
                    if not left(w): won.append(k + 1); break
                else: over += len(left(w))
            reach = [sum(j not in v for v in start.values()) * 100 / len(start) for j in jars]
            print(f"{L+1:2} {LEVELS[L]['name']:16s} wins {len(won) * 100 // games}%"
                  + (f" in {sum(won) / len(won):.1f} of {fruit} fruit" if won else "") + (f", {over / (games - len(won)):.1f} jars left when lost" if len(won) < games else "")
                  + f"; opening shots that smash each jar: " + " ".join(f"{v:.0f}%" for v in reach), flush=True)
