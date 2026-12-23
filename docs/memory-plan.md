# Memory plan for the whole game

Written before step 3, so nothing gets squeezed out later. Figures marked "estimate" haven't been built.

| Area | Size | Now | For the finished game |
| --- | --- | --- | --- |
| Main &0E00-&2FFF | 8.5K | Everything, 1.5K free | Only what runs every step or switches banks: interrupt, physics, erase, draw, stamp, sound player |
| Bank 4 | 16K | Title code and music (from &AA00) until a level is drawn, then the clean picture. The code that calls the disc system above it, from &BE80 | The same |
| Bank 5 | 16K | 5.4K of sprites | Fruit and seed sprites (about 10K, estimate), then code and data that needs no other bank: panel, font, messages, aim tables, levels |
| Bank 6 | 16K | Plank and crate sprites, 1.4K free | The same |
| Bank 7 | 16K | Bare landscape, 384 bytes spare | The same. A new world loads a new landscape from disc |
| HAZEL &C600-&D8FF | 4.8K | Empty | Music and its player (3K, estimate), then new block behaviours |
| ANDY &8000-&8FFF | 4K | Empty, untested | Spare. Nothing may depend on it until it has been tried |
| Disc, 200K a side | | About 50K | 20K per extra landscape, and the title picture |

Since V0.93 the landscapes are files on the disc, loaded one at a time into ANDY, which both games now use. `docs/memory-map.md` and `docs/memory-map-xmas.md` have what is left: 1K to 2K in bank 5, and in HAZEL about 950 bytes for the orchard game and 190 for Christmas. The disc has about 10K free, and DFS allows 31 files, of which all are used but one or two.

Left at V0.92, in bytes: orchard game 244 in main memory, 18 in bank 5 and 69 in HAZEL; Christmas game 84, 7 and 23. Also free in both: 133 above the clean picture in bank 4, 384 above the bare landscape in bank 7 (nothing loads anything there yet), and 4000 in bank 4 for anything only the title needs. `ROOM` in `tools/gen.py` shifts packed pictures between HAZEL and bank 5. The orchard game's `src/lives.asm` is in main memory and the Christmas one's in bank 5, wherever there was room.

Rules that follow from it:

- A level is at most 15 things at 4 bytes each, so about 70 bytes. Fifty levels are 3.5K, which fits bank 5 only if the fruit stays under 10K. Past that, levels load from disc with their landscape.
- A new fruit costs 0.5K to 1.1K of compiled sprite. Six or seven kinds is the comfortable limit.
- Title, instructions and high scores run between levels, so they are overlays loaded from disc into &3000 in the hidden screen.
- The start-up code is used once. When main memory gets tight, it goes first.

## After step 3

The panel, font, messages, aiming and levels moved to bank 5, so main memory has 2.2K free even with three more fruits. Bank 5 has 5.9K free. Four fruits and the seed take 8.7K of sprites there with the jar, inside the 10K allowed.

## After step 7

Main memory, bank 5 and bank 6 are nearly full: 59, 272 and 41 bytes free. The one-off start-up code sits at the end of main and the line table is laid over it once it has run. Four packed landscapes take 5.6K of banks 5 and 6. The next things to go are the landscapes (load them from disc, or move them to HAZEL) and `paint`, which only runs between levels and could live in bank 7's spare 384 bytes.

## After step 8

HAZEL is in use: keys, aiming, `paint` and three of the packed landscapes, loaded from the disc file `HAZEL` through &3000 at the start. ACCCON bit 3 stays set from then on. That leaves about 1K free in main memory, 0.8K in bank 5 and 0.5K in HAZEL. Music no longer fits in HAZEL without moving the pictures to disc.

## After step 9

Bank 5 is full (42 bytes free), HAZEL has about 370 bytes and main memory about 600. The loading picture is a plain 20K file, shown on the shadow screen while everything else loads through the main one, and is not kept. New art or levels must go somewhere new: ANDY (4K at &8000 with bit 7 of &FE30, still untried), or the sideways banks that hold landscapes.

## After step 10

The orchard and Christmas games are separate programs, so each has the whole machine. Pictures pack about a third smaller than before and can be cut into pieces kept in different places (`linkbank`, `linklo`, `linkhi`). `docs/memory-map.md` and `docs/memory-map-xmas.md` show what is left. The Christmas game is the first to use ANDY, tried only in jsbeeb so far. The disc has about 57K free.

## After step 11

The high score code is in bank 5 for the orchard game and in HAZEL for the Christmas one, and both programs are now full: under 100 bytes free in most regions. Anything new has to replace something, use ANDY in the orchard game (unused there), or load from disc.
