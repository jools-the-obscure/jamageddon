# Bugs

## Open

- Jools couldn't break the blocks on level 2 (reported 22 Dec 2026, probably step 4). Replaying 270 opening shots found no fault: 196 reached a block and 191 of those damaged one, but only about two blocks broke a shot. Step 5 raises the damage. Reopen if it still happens.
- Not tested on a real Master 128.
- The FPS figure dips for a second after a restart, because setting up a level takes a fraction of a second. Harmless.

## Fixed

| Symptom | Cause | Fix |
| --- | --- | --- |
| Sprites cut in half along one line | INC of the screen address lost its carry when a character cell ended a page | `nextrow` and `e_cell` repair the high byte |
| Fallen planks jittered until they expired | They turned past level before landing | Stop turning as soon as the shape is level |
| `make` said nothing to do after a failed build | BeebAsm leaves a partial disc | `.DELETE_ON_ERROR` in the Makefile |
| Toppling planks passed through their neighbours | They turned on the spot, and a side touch under a set speed did nothing | They swing about the foot, and the speed of the top counts |
| Banana slid along without breaking blocks | It could only crack, and only above 176/256 pixels a step. 167 of 1,286 opening shots that reached a block did nothing | New speeds for crack, break and push. Now 39 of 1,286, all slow |
| Some frames took 45ms in the biggest collapses (found before step 6 went out) | Panel redraw and several knocks in one frame | Panel waits for a lighter frame, one toppling blow a step |
| Sprite code overwritten after a level with ledges (found before step 7 went out) | Ledges painted with bank 5 paged in | Page bank 7 first |
| Level 6 of step 7 was pure luck (Jools) | Two jars sat where no opening shot could reach, and nothing measured that | `tools/fair.py`, and levels 2, 5, 6, 7, 8 and 10 changed |
| Two 42ms frames when the basket was drawn with the rest of the panel (found before step 8 went out) | Too much in one frame | The basket gets a frame of its own |
| The black of step 9's splash screen flashed white (found just after step 9 went out) | Logical colour 8 is black flashing with white until told otherwise, and the picture uses it for black | Make 8 steady before the picture shows |
| Two seconds of flashing rubbish when swapping between the two games (found before step 10 went out) | The other program loads over the screen memory while it shows | Turn the display off in the CRTC before `*RUN` |
| Aiming dots got lost among the stars and snow (Jools, step 11) | One white pixel with a black line over it, the same as a snowflake | Yellow dots four times the size with a black edge (`bigdot`), and about a third fewer snowflakes than step 10 |

## Fixed after the first disc with the new look (Jools, BeebEm, 23 Dec 2026)

| Symptom | Cause | Fix |
| --- | --- | --- |
| Coloured noise instead of the score table, and the table drawn over the title in the wrong mode | Code in HAZEL is at the VDU driver's addresses, and BeebEm goes by bit 1 of ACCCON for what such code writes to the screen, where jsbeeb goes by bit 2. The two bits disagreed | They are always set together now. Checked with a jsbeeb changed to BeebEm's rule |
| A tone that went on while the disc was busy | C swapped the games without stopping the title music | `disc` and `again` silence the chip themselves |
| The old title seen being wiped when the games swap (found by the same check) | The other program picks its mode, which turns the display on before clearing it | `again` clears the screen first |
| A strip of the wrong colours for one field after a disc load (likewise) | A timer interrupt that had been waiting ran before any vsync | `mosjob` sets `phase` so that it is ignored |
| Two dots at the bottom right flickering (likewise) | The split came a few microseconds early | `ROW25` is 30 later |

## Ruled out

- Tearing: the buffers only ever flip in the vsync interrupt. Jools saw none in BeebEm.
