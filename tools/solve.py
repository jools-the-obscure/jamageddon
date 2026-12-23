#!/usr/bin/env python3
"""What can each fruit do on each level, and can the level be won with the fruit in its basket, in any order?"""
import sys
from multiprocessing import Pool
from sim import *
NAMES = ["orange", "melon", "banana", "pomegranate"]
CHARGES = (0, 3, 5, 8)
SHOTS = [(a, p, c) for a in range(0, 30) for p in range(8, 17) for c in CHARGES]
def one(t):
    w, s, f = t; w = w.copy(); w.fire(s[0], s[1], f, s[2]); n = run(w)
    return w, (*s, f), n
def score(w): return (w.jars(), sum(w.st[i] == REST for i in range(1, N)))
if __name__ == "__main__":
    pick = [int(v) - 1 for v in sys.argv[1:]] or range(len(LEVELS)); longest = 0
    with Pool(4) as pool:
        for L in pick:
            w = World(L); w.unst = 64
            for _ in range(64): w.step()
            jars = w.jars()
            print(f"{L+1} {LEVELS[L]['name']}: {len(LEVELS[L]['things'])} things, {jars} jars, {'stands' if not w.events else 'FALLS ' + str(w.events)}")
            for f in range(4):
                r = pool.map(one, [(World(L), t, f) for t in SHOTS], 32); longest = max([longest] + [x[2] for x in r])
                out = []
                for c in CHARGES:
                    q = [jars - x[0].jars() for x in r if x[1][2] == c]; out.append(f"{sum(q)/len(q):.2f} (best {max(q)})")
                print(f"   {NAMES[f]:12s} jars smashed a shot at charge {CHARGES}: " + "  ".join(out))
            beam = [(World(L), [])]; q = LEVELS[L]["fruit"]
            for k in range(len(q)):
                r = [(x, w0) for w0 in beam for x in pool.map(one, [(w0[0], t, f) for f in range(4) if w0[0].basket[f] > 0 for t in SHOTS], 32)]
                wins = [(x[1], w0[1]) for x, w0 in r if x[0].jars() == 0]
                if wins:
                    tap = [v for v in wins if not v[0][2]]
                    print(f"   won with fruit {k+1} of {len(q)}: {len(wins)} last shots, {len(tap)} uncharged, e.g. {wins[len(wins) // 2][1] + [wins[len(wins) // 2][0]]}"); break
                r.sort(key=lambda t: score(t[0][0])); beam = [(x[0], w0[1] + [x[1]]) for x, w0 in r[:3]]
            else: print("   NOT WON, best leaves", beam[0][0].jars())
    print("longest shot", longest)
