"""The levels. A thing is (kind, x, y, angle) by its centre; x in MODE 2 pixels, y in lines, ground at 184.
A plank is 16 pixels by 8 lines flat, 4 by 32 upright; a crate 8 by 16; a jar 8 by 10.
A ledge is (SOLID, left, top, width, height), with left and width even: it never moves, and it is painted into the scenery.
x is only packed into a byte by gen.py, so a wider world needs a new packing there and nothing here.

fruit, medium, hard: the basket for each difficulty, the one loaded first at the front.
place: which picture (places.py). sling: (x, the line it stands on). flip: it throws to the left.
At most 15 things, ledges and all."""
P, C, J, L = 1, 2, 3, 5
O, M, B, S = 0, 1, 2, 3                  # orange, melon, banana, pomegranate
ORCHARD, ORCHARD_DUSK, KITCHEN, KITCHEN_NIGHT, HARBOUR, HARBOUR_DUSK, HARBOUR_NIGHT, FARM_DAWN, FARM_NIGHT = range(9)
def up(x, bottom): return (P, x, bottom - 16, 128)
def flat(x, bottom): return (P, x, bottom - 4, 0)
def crate(x, bottom): return (C, x, bottom - 8, 0)
def jar(x, bottom): return (J, x, bottom - 5, 0)
def hung(x, bottom): return (J, x, bottom - 5, 0, "hung")      # on a cord from the ledge above it
def ledge(left, top, width, height=8): return (L, left, top, width, height)
LEVELS = [
 dict(name="FIRST PICK", place=ORCHARD, fruit=[O, O, O], medium=[O, O], hard=[O], things=[
  up(96, 184), up(112, 184), up(128, 184), flat(104, 152), flat(120, 152), up(104, 144), up(120, 144), flat(112, 112),
  crate(84, 184), jar(104, 184), jar(120, 184), jar(112, 144), jar(112, 104)]),
 dict(name="TOP SHELF", place=KITCHEN, fruit=[S, O, M, S], medium=[S, O, S], hard=[S, S], things=[      # jars on shelves up the wall
  ledge(70, 148, 28), ledge(112, 120, 32),
  jar(76, 148), jar(118, 120), crate(134, 120),
  up(116, 184), up(132, 184), flat(124, 152), jar(124, 184)]),
 dict(name="LOW TIDE", place=HARBOUR, sling=(20, 144), fruit=[M, O, B], medium=[M, O], hard=[O, O], things=[   # from the quay down on to the beach
  ledge(0, 144, 40, 40),
  crate(76, 184), crate(76, 168), up(92, 184), up(108, 184), flat(100, 152), crate(100, 144), up(124, 184), up(140, 184), flat(132, 152),
  jar(100, 184), jar(132, 184), jar(132, 144)]),
 dict(name="DOMINOES", place=ORCHARD_DUSK, fruit=[S, O, S], medium=[S, S], hard=[S, O], things=[
  up(80, 184), up(94, 184), up(94, 152), up(110, 184), up(124, 184), up(124, 152), up(140, 184),
  jar(80, 152), jar(94, 120), jar(110, 152), jar(124, 120), jar(140, 152)]),
 dict(name="HANGING ABOUT", place=FARM_NIGHT, fruit=[O, S, B, O], medium=[S, O, O], hard=[S, S], things=[     # jars on cords from a beam
  ledge(76, 72, 68), ledge(140, 80, 4, 104),
  hung(82, 116), hung(98, 140), hung(122, 124),
  crate(90, 184), crate(90, 168), up(108, 184), up(124, 184), flat(116, 152), jar(116, 184)]),
 dict(name="ROUND THE BACK", place=HARBOUR_DUSK, fruit=[B, B, O, S], medium=[B, O, S], hard=[B, S], things=[       # a wall to get over or behind
  ledge(60, 144, 8, 40),
  crate(84, 184), jar(84, 168), jar(98, 184), up(116, 184), up(132, 184), flat(124, 152), jar(124, 184), jar(124, 144)]),
 dict(name="THE STEPS", place=FARM_DAWN, fruit=[M, O, S, O], medium=[O, S, S], hard=[S, S], things=[         # terraces up a hill
  ledge(72, 168, 28, 16), ledge(100, 148, 26, 36), ledge(126, 128, 34, 56),
  up(78, 168), up(92, 168), flat(85, 136), jar(107, 148), crate(119, 148), up(132, 128), up(146, 128), flat(139, 96),
  jar(85, 168), jar(139, 128), jar(85, 128)]),
 dict(name="LEFT HANDED", place=KITCHEN_NIGHT, sling=(138, 184), flip=True, fruit=[O, M, O, S], medium=[O, M, S], hard=[O, S], things=[
  ledge(12, 128, 34),
  crate(18, 128), up(30, 128), jar(40, 128), up(20, 184), up(36, 184), jar(28, 184), up(56, 184), up(72, 184), flat(64, 152),
  crate(64, 144), jar(64, 184)]),
 dict(name="ISLANDS", place=HARBOUR_NIGHT, sling=(20, 120), fruit=[S, B, M], medium=[S, O], hard=[S, M], things=[
  ledge(0, 120, 36, 64), ledge(70, 152, 24, 32), ledge(118, 128, 28, 56),
  crate(76, 152), jar(87, 152), up(122, 128), up(138, 128), flat(130, 96), jar(130, 128), jar(130, 88), up(106, 184), jar(106, 152)]),
 dict(name="HARVEST", place=FARM_NIGHT, sling=(20, 164), fruit=[M, B, S, O, O], medium=[M, S, O, O], hard=[S, O, O], things=[
  ledge(0, 164, 38, 20), ledge(98, 112, 30),
  hung(108, 144), jar(122, 112), up(76, 184), up(92, 184), flat(84, 152), jar(84, 184),
  up(124, 184), up(140, 184), flat(132, 152), jar(132, 184)]),
]
