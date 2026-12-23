// Every field of a tour through all the changes between screens: node tools/tour.mjs jsbeebdir disc out [xmas]
// Writes out.png, a strip of each picture that differs a good deal from the one before, to look at, and out.json, a line for each field.
// Says whether any sound was left on while the MOS and the disc had the machine. Run it with jsbeeb as it is and with a copy that has
// BeebEm's rule for the screen (docs/screen.md): the third number of every line of out.json must be the same for both.
import { writeFileSync, readFileSync } from "fs"; import { createRequire } from "module"; import path from "path";
const [lib, disc, out, x] = process.argv.slice(2); const require = createRequire(lib + "/package.json"); const sharp = require("sharp");
const { MachineSession } = await import(lib + "/src/machine-session.js");
const s = new MachineSession("Master"); await s.initialise(); await s.bootDisc("file:" + path.resolve(disc)); const c = s._machine.processor;
const v = s._video, W = 1024, T = v.topBorder + 52, L = v.leftBorder + 120, H = 512, WD = 640; let last = null, n = 0; const log = [], strip = []; let label = "boot";
const field = async () => { await s.runFrames(1); n++; const fb = new Uint32Array(s._completeFb8.buffer); let h = 0, d = 0; const now = new Uint32Array(WD * H / 8);
    let q = 0; for (let y = 0; y < H; y += 2) for (let i = 0; i < WD; i += 4) { const p = fb[(T + y) * W + L + i + 1] & 0xffffff; h = (Math.imul(h, 31) + p) | 0; now[q] = p; if (!last || last[q] !== p) d++; q++; }
    const vol = [...s._soundChip.volume].map((a) => a > 0 ? 1 : 0).join(""); const mos = (c.readmem(0x205) >= 0xe0 ? 1 : 0);
    log.push([n, label, h, vol, mos]);
    if (d > q / 40 && strip.length < 160) { const b = Buffer.alloc(q * 3); for (let i = 0; i < q; i++) { b[i * 3] = now[i]; b[i * 3 + 1] = now[i] >> 8; b[i * 3 + 2] = now[i] >> 16; } strip.push([n, label, b]); }
    last = now; };
const run = async (k) => { for (let i = 0; i < k; i++) await field(); };
const press = async (l, k, n = 6, then = 0) => { label = l; s.keyDown(k); await run(n); s.keyUp(k); await run(6 + then); };
await s.runFrames(120); await run(730); if (x) { await press("C", "KeyC", 10, 700); }
label = "title"; await run(560);
await press("info", "KeyI", 6, 200); await press("play", "Space", 6, 160); await press("fire", "Space", 6, 480); await press("next", "Space", 6, 200);
await press("fire2", "Space", 6, 60); await press("quit", "Escape", 6, 60); for (const k of "TEST") await press("name", "Key" + k); await press("enter", "Enter", 6, 700);
if (!x) await press("C", "KeyC", 10, 500);
writeFileSync(out + ".json", JSON.stringify(log));
const cols = 10, rw = 160, rh = 264, rows = Math.ceil(strip.length / cols); const comp = [];
strip.forEach(([k, l, b], i) => { comp.push({ input: b, raw: { width: 160, height: 256, channels: 3 }, left: i % cols * (rw + 4), top: (i / cols | 0) * (rh + 14) + 12 });
    comp.push({ input: Buffer.from(`<svg width="160" height="12"><text x="0" y="10" font-size="11" fill="#fff">${k} ${l}</text></svg>`), left: i % cols * (rw + 4), top: (i / cols | 0) * (rh + 14) }); });
await sharp({ create: { width: cols * (rw + 4), height: rows * (rh + 14), channels: 3, background: "#444" } }).composite(comp).png().toFile(out + ".png");
const bad = log.filter((q) => q[4] && q[3] !== "0000"); console.log(out, "fields", n, "sounding while the MOS has the machine:", bad.length, JSON.stringify([...new Set(bad.map((q) => q[1] + q[3]))]), "strip", strip.length); process.exit(0);
