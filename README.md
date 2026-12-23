<img width="660" height="544" alt="1-title" src="https://github.com/user-attachments/assets/0510bcbd-4a1f-4072-96b6-4125def81413" />
<img width="660" height="544" alt="2-orchard" src="https://github.com/user-attachments/assets/9312c396-457b-4cc8-94a2-e13fd2e13be7" />
<img width="660" height="544" alt="3-harbour-by-night" src="https://github.com/user-attachments/assets/ac9ac102-7a5a-4e6e-836c-e8cf22784f20" />
<img width="660" height="544" alt="4-christmas" src="https://github.com/user-attachments/assets/7d326c0d-68ff-4b15-a2a4-e2b8c0888438" />
# Jamageddon, BBC Master 128

It was called Windfall until step 12, and some files still are. By Jools the Obscure; Claude wrote the code. The name, version and credit all come from `tools/release.py`, which also writes the readme that goes out with the disc.

Version: V1.0, four fruits with specials, thrown in any order you like, ten levels in nine pictures, and a separate Christmas game with six levels, each with its own. Each game has a high score table. Smash every jar of jam with the fruit in the basket.

Keys: Space starts, on Easy or the difficulty last played, Escape goes back to the title, M turns the title music on and off, C on the title or instruction page swaps between the orchard and Christmas games, left/right angle, up/down power, F swaps to another fruit in the basket, tap Space to fire or hold it to charge the fruit's special first (and moves on after a win or loss, once PRESS SPACE has come up), R restarts, I shows the instructions, S sound on/off.

| Fruit | What it does on a tap |
| --- | --- |
| Orange | The all-rounder |
| Melon | Flies at seven eighths of the speed, but ploughs through blocks, breaking them and losing only an eighth of its speed each time |
| Banana | A boomerang: thrown flat and fast, it always curves back towards the sling until it touches a block, and flies straight through jars. At the edge furthest from the sling it isn't lost: it flies on out of sight and comes back, or, if it has hit something, stops at the edge and is drawn back from there. After that it slides instead of stopping. Breaks a block in fast flight, cracks it at any fair speed, and gives it a push when slow. It rubs off on whatever it hits, so those blocks slide too |
| Pomegranate | Bursts on its first knock into four bouncing seeds that smash jars and crack blocks, but can't shift them |

Holding Space charges the special over about a second, in eight steps, shown on the bottom line and beside the sling. `CHARGE`, `BOUNCE`, `PULL`, `THUMP`, `LIFT`, `TURN` and `FUSE` in `tools/sim.py` set how strong each is.

| Fruit | Held |
| --- | --- |
| Orange | Springy: keeps up to seven eighths of its speed in a bounce, and comes back off what it hits |
| Melon | Falls up to three times as hard once past the top of its flight. Where it lands the ground shakes, and blocks up to 48 pixels away crack and jump |
| Banana | Turns back sooner, up to about twice as hard, so the loop is smaller |
| Pomegranate | Bursts by itself on the way down, sooner the more it is charged, into up to six seeds |

Build: `make` with BeebAsm on the PATH gives `build/windfall.ssd`. The loading picture is drawn by `tools/title.py`.

| File | What it is |
| --- | --- |
| `src/slice.asm` | all the 6502 |
| `src/scores.asm` | the high score table |
| `src/screen.asm` | what puts the screen together: the split into two modes, the panel, the lettering and the pages of text (see `docs/screen.md`) |
| `src/ending.asm` | the message across the play area when a level ends |
| `src/title.asm` | the title loop, its music, and the calls to the disc system from inside a game |
| `tools/tune.py` | the two tunes. Give it a .wav name to hear one |
| `tools/levels.py` | the levels: things, ledges, hanging jars, where the sling stands, which way it throws, which picture |
| `tools/places.py` | the nine landscapes and how ledges are painted. Run it with a .png name to see them all |
| `tools/xlevels.py`, `tools/xplaces.py` | the same two for Christmas, with six landscapes |
| `tools/brush.py` | what the landscapes are painted with |
| `tools/font.py`, `tools/panel.py` | the lettering, and the panel's fixed parts |
| `tools/release.py` | the name, version, credit and the public readme |
| `tools/title.py` | the loading pictures |
| `tools/sim.py` | the physics in Python with the same integers |
| `tools/solve.py` | what each fruit does on each level, and whether the level can be won |
| `tools/fair.py` | how forgiving each level is: how often a clumsy pretend player wins, and how many opening shots reach each jar |
| `tools/damage.py` | how often each fruit damages the blocks it reaches |
| `tools/gen.py` | art, compiled sprites, tables, title |
| `tools/check.mjs` | plays shots in jsbeeb, checks every drawn frame, times them, records the bodies |
| `tools/tour.mjs` | goes through every change of screen and records each field |
| `tools/compare.py` | replays that record in `sim.py` and reports the first difference |

## Choosing fruit, and aiming

A level gives a basket: a count of each kind, and which is loaded first. The panel shows what is left with a white bar over the fruit in use. The aiming dots show the first part of the flight, all of a banana's loop, and all of a charged melon's drop, and they move as the charge builds. They are yellow with a black edge and bigger than any star or snowflake, because step 11's single white pixels got lost among the snow. The last shot's trail is still small and white. The charge is a bar beside the sling in the same style, and turns red at six.

## How hard is a level?

`tools/fair.py` plays each level 16 or more times. Its player thinks of 12 random shots with any fruit left, picks the one that would do best on average if every setting were one notch out, then fires it with that error. Aim for 70% wins or better, and for 5% or more of all opening shots to reach each jar. In step 7 level 6 came out at 6%, and Jools called it pure luck.

| Level | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Step 7 | 100 | 37 | 100 | 100 | 75 | 6 | 68 | 68 | 93 | 50 |
| Step 8 | 100 | 79 | 93 | 100 | 75 | 81 | 75 | 93 | 81 | 87 |

## Ledges, cords and landscapes

A ledge (`SOLID`) is any fixed box: a shelf, wall, step or quay. It takes one of the level's 15 places but is painted into the landscape, so it costs no drawing time. A hanging jar needs nothing under it until it is hit.

Each landscape is painted in the eight real colours, shaded by mixing dots. Colours 1-8 are the same in every picture. Dots that change by themselves (`twinkle` in `tools/brush.py`) get a logical colour from 9 up, at most seven a picture. Skies are mixed in a pattern that repeats every two pixels, which packs small and lets a cloud drift across. Things to hit are red, yellow and white, so what stands behind them is blue, green or black, and calm. Everything thrown or hit, and the sling, has a black edge (`outlined` in `tools/gen.py`). Things at rest must stay inside the box the physics gives them, edge and all.

A picture packs to between 1.2K and 3.7K. It must stay under 4096 bytes, because it is loaded into ANDY.

## Two games on one disc

`src/slice.asm` is assembled twice, with `XMAS` as 0 and 1, into the programs `WIND` and `XMAS`. The rules and the physics are shared. The Christmas one has its own levels, landscapes, sprites, splash and words: the orange becomes a reindeer, the melon Father Christmas, the banana a sled, the pomegranate a bauble, and jars become mince pies and bells. The Python tools use the Christmas levels when `SET=xmas` is set. C puts the machine back as the MOS left it and runs the other program.

| Clumsy player wins, Christmas level | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Easy | 93 | 75 | 100 | 87 | 100 | 87 |
| Medium | 100 | 62 | 100 | 81 | 62 | 75 |
| Hard, careful player | 100 | 100 | 93 | 100 | 87 | 87 |

## Things that move in the scenery

Most of it is colour changing (`twinkle`): three sets of windmill sails are in the picture and one shows at a time. The lighthouse, tree lights, fire, falling snow and northern lights work the same way, and cost almost nothing. The clock hands and the clouds (`CLOCK`, `DRIFT`) are really redrawn, one small box at a time, and only while the player is aiming.

## The title, Escape and music

`src/title.asm` is assembled for the top of bank 4 but travels in the SCREEN file, under the panel, and `title_in` copies it up from &5800. The first level's clean picture then covers most of it, so it costs no memory during play. The part from &BE80 stays: `mosjob` puts HAZEL aside on the main screen, gives the MOS and disc system back what they need, saves the scores or loads TITLE and SCREEN, and takes the machine over again. Escape ends in `title_in` too, after offering the score. A level that has just been won counts.

`tools/tune.py` holds both tunes as text, three voices and a noise channel with a row every half beat. The player is called from the loop that watches for vsync. The game is quiet apart from its effects.

## Lives

Three to begin with (`lives`). Running out of fruit costs one and the level starts again. So does R once something has been thrown, except on the last life, when R does nothing. With none left it says GAME OVER, and Space goes the same way as Escape: the high score table, if the score is good enough, and the title. Each 5000 points in `score0` earns another life, up to nine. `score0` only counts levels that have been won and left behind, so playing a level again earns nothing extra.

The 5000 comes from a pretend player, the clumsy one in `tools/fair.py`, playing all ten orchard levels. It earned about two extra lives on Easy, three or four on Medium and four on Hard, and finished 82%, 89% and 72% of its games. At one life for 10,000 points it finished 47% on Hard.

## High scores

Eight names for each game, kept in the files `SCORES` and `XSCORES`, with the difficulty each was made on. The table and the splash picture take turns, five seconds each. A score is offered when the last level is cleared, or when the player gives up: with Escape, or through the instruction page (1 to 3, or C). It counts levels won, not the one in progress. The table is saved as soon as Return is pressed. To save, the game hands the machine back to the MOS for a moment, with its own part of HAZEL kept on the hidden screen. If the disc is write protected the error is caught, and the table lasts until the game is loaded again.

## How a tower falls

Blocks rest (part of the background, free) or are loose. A hit, or losing support, makes a resting block loose. A block held on one side only tips that way. A loose block turns through 8 pre-drawn angles, bounces, lines up flat and rests again, and the support test runs on one block per step while anything is changing. Loose blocks pass through each other; they only meet resting ones. A block that has nowhere to settle, or gets knocked loose a sixth time, breaks. That guarantees every shot ends (the longest `solve.py` has met took 10 seconds).

## Blocks knock over blocks

A plank that tips swings about its foot, so its top moves sideways as well as down. When that top reaches a resting block it wakes it, passes on about half its speed, and cracks it if it was going fast enough (`topple` in `tools/sim.py`, `SWING`, `TIPPED` and `TIPCRACK`). A row of uprights goes down like dominoes. The box round a tilted plank has two empty corners, and `misses` stops those from counting as a touch. One such blow is dealt per step, to spread the redrawing; the next plank gets its turn a fiftieth of a second later.

## Blocks break blocks

A block that lands on another cracks it or breaks it, by speed and weight (`CRACK` and `SMASH` in `tools/sim.py`, in 1/256ths of a line per step).

| Falling block | Drop that cracks | Drop that breaks |
| --- | --- | --- |
| Plank | 10 lines | about 22 lines |
| Crate (heavier) | about 6 lines | about 14 lines |

Two cracks break a block, and a cracked one shows a black split. The falling block crashes on through at half speed. A block flying sideways at three quarters of a pixel a step or more also cracks what it hits. At most two blocks can be broken by other blocks in one step.

Fruit does the same, by the `SIDE` and `DROP` tables: the melon breaks most things it hits, the orange and pomegranate crack at ordinary speeds and break at high ones, and the banana cracks at low speeds and breaks at fairly high ones.

## Difficulty

1, 2 and 3 on the title picture or the instructions choose Easy, Medium or Hard. The towers are the same. Medium and Hard give fewer fruit (`medium` and `hard` in `tools/levels.py`) and fewer aiming dots (`dots` and `longdots` in the assembler: 7, 4 and 2 for a plain throw, 17, 9 and 5 for a banana or a charged melon).

`fair.py hard careful` measures Hard with a second pretend player, who thinks of 40 shots and fires them exactly. That one should win 85% or more, so that a loss comes from the aim and not the level. The effect of fewer dots on a person's aim isn't measured.

| Level | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Medium, clumsy | 100 | 87 | 91 | 75 | 68 | 87 | 87 | 91 | 87 | 87 |
| Hard, careful | 100 | 85 | 100 | 100 | 95 | 85 | 90 | 90 | 100 | 100 |

16 to 24 games each, so give or take ten.

## Score

100 for the first jar a fruit smashes, 200 for the second, 300 for the third and so on; 10 for a broken block; 500 for each fruit left when the last jar goes. Medium counts double and Hard triple. Restarting or losing goes back to the score the level began with. A new difficulty, or going round again after the last level, starts from nothing.

## Between levels

The next level's picture comes off the disc (`fetch`: files `P0` to `P8`, `XP0` to `XP5`) while the old level is still on show, then the screen is dark for as long as it takes to unpack. Starting the same level again reads nothing.

## Checked for step 9 (jsbeeb)

199 shots over the ten levels and three difficulties, with the fruit in random orders, tapped and charged: all physics steps (over 37,000) matched `sim.py`, as did the score, and every frame drawn during a shot matched the expected picture. All ran at 25fps, slowest 36.0ms of 40.

## Memory

See `docs/memory-map.md` (generated) and `docs/memory-plan.md`.
