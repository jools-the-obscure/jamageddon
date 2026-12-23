#!/usr/bin/env python3
"""Replay a check.mjs trace in sim.py and report the first difference."""
import json, sys
import sim
from sim import *
bad = steps = 0
for fn in sys.argv[1:]:
    d = json.load(open(fn)); E = {n: i for i, n in enumerate(d["E"])}
    w = None
    for k, sh in enumerate(d["shots"]):
        if sh["fresh"]: w = World(sh["level"], sh.get("skill", 0)); was = 0 if not k or sh["level"] == 0 and d["shots"][k - 1]["level"] else score if d["shots"][k - 1]["state"] == 2 else base; base = was; score = was
        assert w.basket[sh["fruit"]] > 0, "wrong fruit"
        jars, blocks = w.jars(), sum(w.st[i] != GONE for i in range(1, N) if w.k[i] in (PLANK, CRATE))
        w.fire(sh["a"], sh["p"], sh["fruit"], sh["c"])
        ok = True
        for n, st in enumerate(sh["trace"]):
            w.step(); steps += 1
            for i in range(NB):
                g = lambda f: st[E[f]][i]
                a = [w.st[i]]; b = [g("est")]
                if w.st[i] != GONE:
                    a += [w.x[i], w.y[i], w.ang[i], w.hp[i] if i else 0, w.tum[i], w.slip[i]]
                    b += [g("exf") | g("exi") << 8, g("eyf") | g("eyi") << 8, g("eang"), g("ehp") if i else 0, g("etum"), g("eslip")]
                if w.st[i] == LOOSE:
                    a += [w.vx[i] & 65535, w.vy[i] & 65535, w.spin[i] & 255, w.life[i]]
                    b += [g("evxf") | g("evxi") << 8, g("evyf") | g("evyi") << 8, g("espin"), g("elife")]
                if w.st[i] == REST: a += list(w.box[i]); b += [g(f) for f in ("bL", "bR", "bT", "bB")]
                if a != b: ok = False; print(f"{fn} shot {k} ({sh['a']},{sh['p']}) step {n} entity {i}: sim {a} beeb {b}"); break
            if not ok: break
        if not ok: bad += 1; break
        if not w.quiet(): print(f"{fn} shot {k}: Beeb stopped early"); bad += 1; break
        if w.jars() != sh["jars"]: print("jar count differs"); bad += 1; break
        n = jars - w.jars(); blocks -= sum(w.st[i] != GONE for i in range(1, N) if w.k[i] in (PLANK, CRATE))
        score += (sh.get("skill", 0) + 1) * (50 * n * (n + 1) + 10 * blocks + (500 * sum(w.basket) if not w.jars() else 0))
        if score != sh.get("score", score): print(f"{fn} shot {k}: score {sh['score']}, should be {score}"); bad += 1; break
print(f"{steps} steps compared, {bad} runs differ"); sys.exit(bad > 0)
