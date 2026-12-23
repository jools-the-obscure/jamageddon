# How the screen is put together

The top 200 lines are MODE 2. The panel under them is MODE 1, so its letters are twice as fine. `src/screen.asm` does it.

Every vsync starts timer 1 of the user VIA, which then runs on by itself. The first time it runs out, `ir_split` sets the panel's mode and palette. The second time, 28 lines later, it sets the palette of the panel's lower half. Both fall in blank lines. Interlace is off (R8 is 0), so that every field is timed alike. `ROW25` is the time to the first split. In jsbeeb 14600 microseconds is a little early (two dots flicker at the bottom right) and 14630 is steady. In the trial 14660 was steady and 14700 wasn't.

`view` says what the parts of the screen are: the game, the scores, the instructions, the title or nothing. Change it by setting `newview` with `pend`, so that it goes with the flip. Never write to the ULA except from the interrupt. Change the copy in `pals`, and the next vsync passes it on.

## ACCCON

Bits 1 and 2 must always be equal once HAZEL is paged in. Our code in HAZEL runs at the VDU driver's addresses, &C000-&DFFF. BeebEm sends what code there writes at &3000-&7FFF to the shadow screen when bit 1 is set, whatever is paged in. jsbeeb goes by bit 2 if HAZEL is paged in. We haven't tried a real Master. With the bits equal it makes no difference.

To check, copy jsbeeb and in `writeAcccon` in `src/6502.js` change `bitY ? normal : bitE ? 0x8000 : 0` to `bitX || bitE ? 0x8000 : 0`. Then run `tools/tour.mjs` with both.

## While the disc is busy

`disc` silences the sound, then `mosjob` hides the panel (R6 is 25), moves HAZEL to the main screen and lets the MOS have its interrupts back. There is no split until our own vsync comes round again, so only one mode can show.
