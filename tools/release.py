"""The game's name, version and credit, in the one place that everything takes them from: the splash pictures,
the instructions, the disc's title, and the readme that goes out with it.
Usage: release.py title, or release.py readme WIDTH out.txt"""
import sys, textwrap
NAME = "JAMAGEDDON"
VERSION = "V1.0"
CREDIT = "BY JOOLS THE OBSCURE"
README = f"""{NAME}  {VERSION}
and {NAME} AT CHRISTMAS
A game for the BBC Master 128
{CREDIT.title().replace("The", "the")}, December 2026

There is jam to be smashed. Load the sling with fruit, take aim and bring the towers down until no jar is left. At Christmas the jars turn into mince pies and bells, and the fruit into reindeer, Father Christmas, sleds and baubles.

YOU NEED
A BBC Master 128, or an emulator set to be one. It will not run on a Model B, B+ or Master Compact. Put the disc in drive 0 and press Shift and Break.

KEYS
Left, Right   aim
Up, Down      power
Space         start the game, then tap to fire, or hold to charge
F             swap to another fruit
R             start the level again, which costs a life once you've thrown something
S             sound effects on or off, while playing
M             music on or off, on the title screen
Escape        give up and go back to the title screen
I             instructions
1, 2, 3       start on Easy, Medium or Hard. Space starts on Easy, or on the one you played last
C             on the title or instruction page, swap between the two games

THE FRUIT
Orange (reindeer): a good all-rounder. Charged, it bounces back.
Melon (Father Christmas): slow, but goes through blocks. Charged, it slams down and shakes the ground.
Banana (sled): a boomerang. It may fly out of sight, but it comes back. Charged, it turns sooner.
Pomegranate (bauble): bursts into seeds on its first knock. Charged, it bursts in the air.

LIVES
You start with three. Running out of fruit costs one, and you try the level again. There's an extra life for every 5000 points, added when you win a level, up to nine. R won't take your last life. When they're all gone the game is over, and a good enough score goes in the table.

SCORES
Several jars with one fruit score more, and so does fruit left over. Medium counts double and Hard triple. Each game keeps its own table of eight high scores on the disc, so leave the disc unprotected if you want to keep them.

THE MUSIC
The orchard tune was written for this game. The Christmas one is Deck the Halls, an old Welsh melody, in a new arrangement.

THIS VERSION
The first full release. It has been tested in the jsbeeb and BeebEm emulators, but not yet on a real Master 128. If you have one, please say how it goes.

WHO MADE IT
{CREDIT.title()[3:].replace('The', 'the')} came up with the game, steered it and tested it. Claude, an AI model made by Anthropic, wrote the code and the orchard tune, and drew the graphics and levels. Built with BeebAsm and tested with jsbeeb, with thanks to the people who made them.
"""
def readme(width):
    out = []
    for q in README.split("\n"):
        key = q.find("  ") if q[14:15].strip() and q[12:14] == "  " else 0          # a line about a key hangs from its second column
        out += textwrap.wrap(q, width, subsequent_indent=" " * (14 if key > 0 else 0), drop_whitespace=True) or [""]
    return "\n".join(out)
if __name__ == "__main__":
    if sys.argv[1] == "title": print(NAME[:12])
    else: open(sys.argv[3], "w").write(readme(int(sys.argv[2])))
