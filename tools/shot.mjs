// node tools/shot.mjs disc.ssd frames out.png  (run from anywhere; JSBEEB=/tmp/jsbeeb)
import { writeFileSync } from "fs"; import path from "path";
const { MachineSession } = await import((process.env.JSBEEB || "/tmp/jsbeeb") + "/src/machine-session.js");
const s = new MachineSession("Master"); await s.initialise();
await s.bootDisc("file:" + path.resolve(process.argv[2]));
await s.runFrames(+process.argv[3]);
writeFileSync(process.argv[4], await s.screenshotActive());
const c = s._machine.processor;
console.log("pc", c.pc.toString(16), "zp", [...Array(48).keys()].map((i) => c.readmem(i).toString(16)).join(" "));
process.exit(0);
