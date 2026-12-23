#!/usr/bin/env python3
"""How often does an opening shot damage the blocks it reaches, for each fruit on each level?"""
from solve import *
TAPS = [t for t in SHOTS if not t[2]]      # uncharged
def go(t):
    L, (a, p, c), f = t; w = World(L); w.fire(a, p, f, c); run(w)
    ids = [i for i in range(1, len(LEVELS[L]["things"]) + 1) if w.k[i] in (PLANK, CRATE)]
    broken = {i for e, i in w.events if e in ("break", "crush")} & set(ids)
    cracked = [i for i in ids if w.st[i] != GONE and w.hp[i] == 1]
    return any(w.tum[i] or w.hp[i] < 2 or w.st[i] == GONE for i in ids), len(broken), len(cracked)
if __name__ == "__main__":
    with Pool(4) as pool:
        for L in range(len(LEVELS)):
            for f in range(4):
                h = [x for x in pool.map(go, [(L, t, f) for t in TAPS], 16) if x[0]]
                print(f"{L+1} {NAMES[f]:12s} {len(h)} of {len(TAPS)} shots reach a block: {sum(x[1] > 0 for x in h)} break one, "
                      f"{sum(x[1] + x[2] > 0 for x in h)} break or crack one, {sum(x[1] for x in h) / len(h):.1f} broken on average" + ("  <- first fruit" if f == LEVELS[L]["fruit"][0] else ""))
