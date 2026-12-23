"""The Christmas levels, in the same form as levels.py. Things to hit are mince pies, or bells at odd places in the list, which is where hanging ones must be.
Thrown: O reindeer (springy), M Father Christmas (heavy), B sled (comes back), S bauble (shatters)."""
from levels import P, C, J, L, O, M, B, S, up, flat, crate, jar, hung, ledge
VILLAGE, PARLOUR, FOREST, VILLAGE_DUSK, PARLOUR_TREE, FOREST_DAWN = range(6)
LEVELS = [
 dict(name="SILENT NIGHT", place=VILLAGE, fruit=[O, M, O], medium=[O, O], hard=[O], things=[
  up(96, 184), up(112, 184), flat(104, 152), jar(104, 184), crate(104, 144), jar(104, 128),
  up(124, 184), up(140, 184), flat(132, 152), jar(132, 184), jar(133, 144)]),
 dict(name="DECK THE HALLS", place=PARLOUR, fruit=[S, O, B, M, O], medium=[S, O, B, O], hard=[S, S], things=[
  ledge(96, 124, 44), jar(103, 124), hung(99, 156), crate(122, 124),
  crate(84, 184), jar(84, 168), up(112, 184), jar(122, 184)]),
 dict(name="NORTHERN LIGHTS", place=FOREST, fruit=[M, B, O], medium=[M, O], hard=[B], things=[
  up(88, 184), up(104, 184), flat(96, 152), up(96, 144), jar(97, 112), jar(96, 184), up(120, 184), up(136, 184), flat(128, 152),
  crate(128, 144), jar(128, 184), jar(128, 128)]),
 dict(name="ROOFTOPS", place=VILLAGE_DUSK, sling=(20, 144), fruit=[B, S, M, O], medium=[B, S, O], hard=[S, M], things=[
  ledge(0, 144, 36, 40), ledge(76, 136, 28, 48), ledge(120, 104, 32, 80),
  crate(82, 136), jar(94, 136), up(126, 104), up(144, 104), flat(135, 72), jar(134, 104), jar(135, 64), jar(111, 184)]),
 dict(name="GIFT WRAPPED", place=PARLOUR_TREE, sling=(138, 184), flip=True, fruit=[M, O, S, O], medium=[M, O, S], hard=[M, S], things=[
  ledge(12, 136, 40), crate(18, 136), jar(40, 136), crate(22, 184), hung(45, 166),
  jar(34, 184), up(56, 184), up(72, 184), flat(64, 152), jar(64, 184)]),
 dict(name="THE LAST PIE", place=FOREST_DAWN, fruit=[S, B, M, O, O], medium=[S, M, O, O], hard=[S, O, O], things=[
  ledge(100, 128, 56), up(80, 184), hung(107, 156), up(94, 184), jar(118, 128), flat(87, 152), jar(87, 144), jar(86, 184),
  up(118, 184), jar(130, 184), crate(132, 128)]),
]
