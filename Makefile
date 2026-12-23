# make            build/windfall.ssd      (needs beebasm on PATH and python3)
# Two programs go on the disc from one source: GAME, and XMAS with the Christmas art and levels.
ART = tools/gen.py tools/sim.py tools/title.py tools/places.py tools/brush.py tools/release.py tools/font.py tools/panel.py
all: build/windfall.ssd
build/tables.asm: $(ART) tools/levels.py
	mkdir -p build
	python3 tools/gen.py build 2> build/images.txt
build/xmas/build/tables.asm: $(ART) tools/levels.py tools/xlevels.py tools/xplaces.py
	mkdir -p build/xmas/build
	SET=xmas python3 tools/gen.py build/xmas/build 2> build/xmas/build/images.txt
build/windfall.ssd: src/slice.asm src/scores.asm src/title.asm src/screen.asm src/ending.asm tools/tune.py tools/release.py build/tables.asm build/xmas/build/tables.asm
	python3 tools/release.py readme 39 build/readme.txt
	python3 tools/tune.py build/tune.asm
	SET=xmas python3 tools/tune.py build/xmas/build/tune.asm
	beebasm -D XMAS=0 -i src/slice.asm -do build/one.ssd -boot GAME -title "`python3 tools/release.py title`" -v > build/listing.txt
	mkdir -p build/xmas/src && cp src/scores.asm src/title.asm src/screen.asm src/ending.asm build/xmas/src/
	cd build/xmas && beebasm -D XMAS=1 -i ../../src/slice.asm -di ../one.ssd -do ../windfall.ssd -v > build/listing.txt
	python3 tools/memmap.py build docs/memory-map.md
	python3 tools/memmap.py build/xmas/build docs/memory-map-xmas.md
.PHONY: all
.DELETE_ON_ERROR:
