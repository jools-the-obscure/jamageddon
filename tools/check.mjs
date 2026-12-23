// Play shots in jsbeeb. After every physics step print the bodies, for
// comparing with sim.py; before every flip check the drawn buffer against the
// picture composed here; and time the frames.
//   node tools/check.mjs build "level: angle,power,charge[,fruit] angle,power,charge[,fruit] ..." out.json [shotprefix]
// The level moves on after a win and starts again after a loss.
import { readFileSync, writeFileSync } from "fs"; import path from "path";
const { MachineSession } = await import((process.env.JSBEEB || "/tmp/jsbeeb") + "/src/machine-session.js");
const [dir, plan, out, prefix] = process.argv.slice(2);
const L = {}; let pend = []; const Z = {};
for (const l of readFileSync(path.join(dir, "listing.txt"), "utf8").split("\n")) {
    const m = l.match(/^\.(\w+)/); if (m) { pend.push(m[1]); continue; }
    const a = l.match(/^\s+([0-9A-F]{4})\s+[0-9A-F]{2}/);
    if (a) { for (const n of pend) if (!(n in L)) L[n] = parseInt(a[1], 16); pend = []; }
}
// zero page and arrays, in the order the source declares them
let at = null; for (const l of readFileSync(new URL("../src/slice.asm", import.meta.url), "utf8").split("\n")) {
    if (l.startsWith("ORG 0") || l.startsWith("ORG &0900") || l.startsWith("ORG &0B00")) at = l.includes("&0900") ? 0x900 : l.includes("&0B00") ? 0xb00 : 0;
    else if (l.startsWith("ORG") || l.startsWith("PRINT")) at = null;
    const m = l.match(/^\.(\w+)\s+SKIP (\w+)/);
    if (m && at !== null) { Z[m[1]] = at; at += { NB: 22, MAXTR: 40, NPART: 8 }[m[2]] ?? +m[2]; }
}
const s = new MachineSession("Master"); await s.initialise();
await s.bootDisc("file:" + path.resolve(process.env.DISC || path.join(path.dirname(new URL(import.meta.url).pathname), "../build/windfall.ssd")));
const c = s._machine.processor, rd = (a) => c.readmem(a);
const now = () => c.cycleSeconds * 2e6 + c.currentCycles;
const images = JSON.parse(readFileSync(path.join(dir, "images.json"))), sprg = readFileSync(path.join(dir, "sprg.bin"));
const cracks = JSON.parse(readFileSync(path.join(dir, "cracks.json")));
const places = readFileSync(path.join(dir, "scenery.dat")), info = JSON.parse(readFileSync(path.join(dir, "scenery.json")));
const E = ["ekind", "est", "exf", "exi", "eyf", "eyi", "evxf", "evxi", "evyf", "evyi", "eang", "espin", "ehp", "etum", "elife", "eslip", "bL", "bR", "bT", "bB"];
const snap = () => E.map((n) => [...Array(22).keys()].map((i) => rd(Z[n] + i)));
const shape = (i) => { const k = rd(Z.ekind + i), a = rd(Z.eang + i) >> 5; const q = rd(Z.elife + i) >> 2 & 3; return [[12, 14, q && rd(Z.est) === 2 && !rd(Z.touched) ? 18 + q : 15, 16][rd(Z.fruit)], a, 8 + (a & 3), dir.includes("xmas") && i & 1 ? 22 : 13, 17][k]; };
const OVERAT = 8, OVERLOOP = 16;                       // as in src/ending.asm
let trace = null, bad = 0, badClean = 0, frames = 0, maxLoose = 0, hist = {}; const work = []; let t0 = null;
function compose(buf, i) {
    const g = shape(i) * 2, left = rd(Z.exi + i) - (images[g].pw >> 1), im = images[g + (left & 1)];
    const top = rd(Z.eyi + i) - (im.ph >> 1); let o = im.goff;
    for (let r = 0; r < im.ph; r++) for (let k = im.bw - 1; k >= 0; k--) {
        const v = sprg[o++], y = top + r, a = (y >> 3) * 640 + ((left >> 1) + k) * 8 + (y & 7);
        buf[a] = (buf[a] & ((v & 0xaa ? 0 : 0xaa) | (v & 0x55 ? 0 : 0x55))) | v;
    }
    if (rd(Z.est + i) === 1 && rd(Z.ehp + i) === 1 && rd(Z.ekind + i) < 3) for (const [dx, dy] of cracks) {
        const x = rd(Z.exi + i) + dx, y = rd(Z.eyi + i) + dy, a = (y >> 3) * 640 + (x >> 1) * 8 + (y & 7), m = x & 1 ? 0x55 : 0xaa;
        buf[a] = (buf[a] & ~m) | (192 & m);
    }
}
const px = (buf, x, y, v) => { if (y >= 198 || x >= 160) return; for (const yy of [y, y + 1]) { const a = (yy >> 3) * 640 + (x >> 1) * 8 + (yy & 7), m = x & 1 ? 0x55 : 0xaa; buf[a] = (buf[a] & ~m) | (v & m); } };
const colb = [0, 3, 12, 15, 48, 51, 60, 63, 192], bank4 = c.romOffset + 4 * 16384, bank7 = c.romOffset + 7 * 16384;
let bare = null;
function check() {
    if (!bare) return;
    // the clean picture is the landscape, trail dots (white), and resting blocks
    const clean = c.ramRomOs.subarray(bank4, bank4 + 16000), want = Uint8Array.from(bare.subarray(0, 16000));
    const dots = Uint8Array.from(want);
    const tn = rd(Z.tn), told = rd(Z.told);
    for (let i = 0; i < Math.max(tn, told); i++) px(dots, rd(Z.trx + i), rd(Z.try + i), 63);
    for (let i = 1; i < 16; i++) if (rd(Z.est + i) === 1 && rd(Z.ekind + i) !== 5) { compose(want, i); compose(dots, i); }
    const over = Uint8Array.from(want);     // a dot left where the fruit was touching a resting block lies on top of it
    for (let i = 0; i < Math.max(tn, told); i++) px(over, rd(Z.trx + i), rd(Z.try + i), 63);
    let d = 0; for (let a = 0; a < 16000; a++) if (clean[a] !== want[a] && clean[a] !== dots[a] && clean[a] !== over[a]) d++;
    if (d) { if (!badClean) console.log(`clean picture wrong at frame ${frames}: ${d} bytes`); badClean++; }
    // the screen is the clean picture plus loose bodies, splinters and the aiming marks
    if (rd(Z.state) === 0 || rd(Z.state) > 1 && rd(L.over) >= OVERAT) return;     // (the message has begun)
    const scr = Uint8Array.from(clean); let loose = 0;
    for (let i = 21; i >= 0; i--) if (rd(Z.est + i) === 2) { if ((rd(Z.exi + i) - 5 & 255) < 150) compose(scr, i); loose++; }       // (a banana can be out of sight)
    maxLoose = Math.max(maxLoose, loose);
    for (let i = 7; i >= 0; i--) if (rd(Z.palife + i)) px(scr, rd(Z.paxi + i), rd(Z.payi + i), colb[rd(Z.pacol + i)]);
    const far = rd(L.dust), level = rd(L.ths);          // the dust of a slam, as dusty draws it
    for (let i = 7; far && i >= 0; i--) {
        const k = i & 3, d = far - 4 * k, x = rd(L.thx) + (i < 4 ? -d : d), top = level - [6, 8, 11, 15][k], ink = dir.includes("xmas") ? 0x3c : k < 2 ? 0x0f : 0x3f;
        if (d < 0 || d > rd(L.thr) || x < 0 || x >= 158 || top < 0 || top >= 198) continue;
        if (level < 184 && ![...Array(15).keys()].some((j) => rd(Z.bT + j + 1) === level && x >= rd(Z.bL + j + 1) && x <= rd(Z.bR + j + 1))) continue;
        for (let y = 0; y < 6; y++) for (const q of [0, 1]) {
            const a = (top + y >> 3) * 640 + ((x >> 1) + q) * 8 + (top + y & 7), m = k > 1 ? (y & 1 ? 0x55 : 0xaa) : y ? 0xff : q ? 0xaa : 0x55;
            scr[a] = scr[a] & ~m | ink & m;
        }
    }
    const base = (rd(Z.buf) ? 0x8000 : 0) + 0x3000; d = 0;
    for (let a = 0; a < 16000; a++) if (c.ramRomOs[base + a] !== scr[a]) d++;
    if (d) { if (!bad) console.log(`screen wrong at frame ${frames}: ${d} bytes`); bad++; }
}
// The landscape in bank 7: the packed picture, ledges, cords and the sling, put together again here
function landscape() {
    const n = rd(Z.levelno), pl = info.levels[n], got = c.ramRomOs.slice(bank7, bank7 + 16000), want = new Uint8Array(16000);
    const at = (b, y) => (y >> 3) * 640 + b * 8 + (y & 7), t = info.tiles[pl.place];
    for (let b = 0; b < 80; b++) for (let y = 0; y < 200; y++) want[at(b, y)] = places[pl.place * 16000 + b * 200 + y];
    for (const [l, top, w, h] of pl.ledges) for (let y = 0; y < h; y++) for (let k = 0; k < w / 2; k++) {
        let v = t[(y < 2 ? 16 + y * 2 : (y & 7) * 2) + (k & 1)];
        if (y === h - 1) v = 0xc0;
        if (k === 0) v = v & 0x55 | 0x80;
        if (k === w / 2 - 1) v = v & 0xaa | 0x40;
        want[at(l / 2 + k, top + y)] = v;
    }
    for (const [x, a, z] of pl.cords) for (let y = a; y < z; y++) px(want, x, y, 15);
    const im = images[36]; let o = im.goff;
    for (let r = 0; r < im.ph; r++) for (let k = im.bw - 1; k >= 0; k--) {
        const v = sprg[o++], a = at((pl.sling[0] - 6) / 2 + k, pl.sling[1] - 6 + r);
        want[a] = (want[a] & ((v & 0xaa ? 0 : 0xaa) | (v & 0x55 ? 0 : 0x55))) | v;
    }
    const [cx, cy] = info.clock;            // the hands may be anywhere
    if (info.clocks.includes(pl.place)) for (let b = cx - 8 >> 1; b <= cx + 8 >> 1; b++) for (let y = cy - 16; y < cy + 17; y++) if (got[at(b, y)] !== want[at(b, y)]) want[at(b, y)] = got[at(b, y)];
    let d = 0; for (let a = 0; a < 16000; a++) if (got[a] !== want[a]) { if (!d) console.log(`landscape of level ${n + 1} wrong first at byte ${(a % 640) >> 3} line ${(a / 640 | 0) * 8 + (a & 7)}`); d++; }
    bare = got; bad += d;
}
let last = null;
c.debugInstruction.add((a) => {
    if (a === L.step_done && trace && rd(Z.state) === 1) trace.push(snap());
    else if (a === L.frame_start) { t0 = now(); if (last && trace) { const v = Math.round((t0 - last) / 40000); hist[v] = (hist[v] || 0) + 1; } last = t0; }
    else if (a === L.p_end && t0) { if (trace) work.push((now() - t0) / 2000); check(); frames++; }
    return false;
});
const press = async (k, n = 4) => { s.keyDown(k); await s.runFrames(n); s.keyUp(k); await s.runFrames(6); };
const told = async () => { for (let q = 0; rd(L.over) < OVERLOOP && q < 300; q++) await s.runFrames(1); };      // Space does nothing until then
const shots = [], skill = +(process.env.SKILL || 1);        // 1 easy, 2 medium, 3 hard
if (dir.includes("xmas")) { await s.runFrames(650); await press("KeyC", 10); await s.runFrames(150); await s.runUntilAddress(L.prompt, 60); await s.runFrames(30); }
else { await s.runUntilAddress(L.prompt, 60); await s.runFrames(30); }
if (!process.env.MOVING) c.writemem(L.frozen, 1);      // MOVING=1 leaves the clouds and clock going, to time them: the picture checks then complain
await press("Digit" + skill); await s.runUntilAddress(L.main_loop, 10); await s.runFrames(8);   // (keys held as a game starts are ignored)
let n = 0;
const [lev, todo] = plan.split(":");
if (+lev > 1) { c.writemem(Z.levelno, +lev - 1); await press("KeyR"); }
await s.runFrames(120);                // let the level finish drawing, or the first key is missed
let newLevel = true;
for (const p of todo.trim().split(" ")) {
    const [a, pw, ch = 0, fr = -1] = p.split(",").map(Number);
    if (rd(Z.state) >= 2) { newLevel = true; bare = null; await told(); await press("Space"); await s.runFrames(100); }
    let guard = 0;
    while (fr >= 0 && rd(Z.fruit) !== fr && guard++ < 9) await press("KeyF");
    while (rd(Z.angle) !== a && guard++ < 99) await press((rd(Z.angle) < a) !== !!rd(Z.flip) ? "ArrowLeft" : "ArrowRight");
    while (rd(Z.power) !== pw && guard++ < 99) await press(rd(Z.power) < pw ? "ArrowUp" : "ArrowDown");
    if (guard > 98) throw new Error(`aim keys: level ${rd(Z.levelno) + 1}, shot ${n}, state ${rd(Z.state)}, want ${p}, have ${rd(Z.angle)},${rd(Z.power)}`);
    if (prefix && !n) writeFileSync(`${prefix}_aim.png`, await s.screenshotActive({ scale: 1 }));
    const fresh = newLevel, level = rd(Z.levelno), fruit = rd(Z.fruit); newLevel = false; landscape(); s.keyDown("Space"); await s.runFrames(4);
    for (let q = 0; ch && rd(Z.chg) < ch && q < 200; q++) await s.runFrames(1);
    if (prefix && !n && ch) writeFileSync(`${prefix}_charge.png`, await s.screenshotActive({ scale: 1 }));
    trace = []; s.keyUp("Space"); for (let q = 0; rd(Z.state) === 0 && q < 20; q++) await s.runFrames(1);
    const chg = rd(Z.chg);
    let f = 0; while (rd(Z.state) === 1 && f++ < 900) { await s.runFrames(1); if (prefix && !n && f % 12 === 0 && f < 300) writeFileSync(`${prefix}_${String(f).padStart(3, "0")}.png`, await s.screenshotActive({ scale: 1 })); }
    shots.push({ a, p: pw, c: chg, fresh, level, skill: skill - 1, fruit, trace, state: rd(Z.state), jars: rd(Z.jars), score: [2, 1, 0].reduce((v, i) => v * 100 + (rd(L.score + i) >> 4) * 10 + (rd(L.score + i) & 15), 0) }); trace = null; n++;
    await s.runFrames(8);
}
if (process.env.LAST) { bare = null;               // the plan ends by winning the last level: sign the high score table
    await told(); await press("Space"); await s.runFrames(60);
    for (const k of "TEST") await press("Key" + k);
    if (prefix) writeFileSync(`${prefix}_table.png`, await s.screenshotActive({ scale: 1 }));
    await press("Enter"); await s.runFrames(300); console.log("level after the end", rd(Z.levelno) + 1, "state", rd(Z.state)); landscape(); await s.runFrames(20);
}
if (prefix) writeFileSync(`${prefix}_end.png`, await s.screenshotActive({ scale: 1 }));
writeFileSync(out, JSON.stringify({ E, shots }));
work.sort((a, b) => b - a);
console.log(`${shots.length} shots, ${frames} frames: bad screens ${bad}, bad clean ${badClean}, most loose at once ${maxLoose}, slowest frames ${work.slice(0, 5).map((v) => v.toFixed(1)).join(" ")}ms, 90th percentile ${work[work.length / 10 | 0].toFixed(1)}, vsyncs per frame ${JSON.stringify(hist)}`);
process.exit(0);
