"""The letters for the panel, the title and the text pages, all our own: 7 pixels by 7 lines of MODE 1, with a heavy left side"""
ORDER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!-:.'"
def cut(text, w):
    out = []
    for block in text.strip().split("\n\n"):
        rows = block.split("\n"); n = (len(rows[0]) + 1) // (w + 1)
        for i in range(n): out.append([r.ljust(200, ".")[i * (w + 1):i * (w + 1) + w] for r in rows])
    return dict(zip(ORDER, out))
FONT = cut("""
.XXXXX. XXXXXX. .XXXXX. XXXXXX. XXXXXXX XXXXXXX .XXXXX. XXX..XX .XXXXX.
XXX..XX XXX..XX XXX..XX XXX..XX XXX.... XXX.... XXX..XX XXX..XX ..XXX..
XXX..XX XXX..XX XXX.... XXX..XX XXX.... XXX.... XXX.... XXX..XX ..XXX..
XXXXXXX XXXXXX. XXX.... XXX..XX XXXXXX. XXXXXX. XXX.XXX XXXXXXX ..XXX..
XXX..XX XXX..XX XXX.... XXX..XX XXX.... XXX.... XXX..XX XXX..XX ..XXX..
XXX..XX XXX..XX XXX..XX XXX..XX XXX.... XXX.... XXX..XX XXX..XX ..XXX..
XXX..XX XXXXXX. .XXXXX. XXXXXX. XXXXXXX XXX.... .XXXXX. XXX..XX .XXXXX.

..XXXXX XXX..XX XXX.... XX...XX XX...XX .XXXXX. XXXXXX. .XXXXX. XXXXXX.
....XXX XXX.XX. XXX.... XXX.XXX XXX..XX XXX..XX XXX..XX XXX..XX XXX..XX
....XXX XXXXX.. XXX.... XXXXXXX XXXX.XX XXX..XX XXX..XX XXX..XX XXX..XX
....XXX XXXX... XXX.... XXXXXXX XXXXXXX XXX..XX XXXXXX. XXX..XX XXXXXX.
XX..XXX XXXXX.. XXX.... XX.X.XX XX.XXXX XXX..XX XXX.... XXX.XXX XXXXX..
XX..XXX XXX.XX. XXX.... XX...XX XX..XXX XXX..XX XXX.... XXX..X. XXX.XX.
.XXXXX. XXX..XX XXXXXXX XX...XX XX...XX .XXXXX. XXX.... .XXXX.X XXX..XX

.XXXXX. XXXXXXX XXX..XX XXX..XX XX...XX XXX..XX XX..XXX XXXXXXX .XXXXX.
XXX..XX ..XXX.. XXX..XX XXX..XX XX...XX XXX..XX XX..XXX ....XXX XXX..XX
XXX.... ..XXX.. XXX..XX XXX..XX XX.X.XX .XXXXX. XX..XXX ...XXX. XXX.XXX
.XXXXX. ..XXX.. XXX..XX XXX..XX XXXXXXX ..XXX.. .XXXXX. ..XXX.. XXXXXXX
....XXX ..XXX.. XXX..XX XXX..XX XXXXXXX .XXXXX. ..XXX.. .XXX... XXXX.XX
XX..XXX ..XXX.. XXX..XX .XXXXX. XXX.XXX XXX..XX ..XXX.. XXX.... XXX..XX
.XXXXX. ..XXX.. .XXXXX. ..XXX.. XX...XX XXX..XX ..XXX.. XXXXXXX .XXXXX.

..XXX.. .XXXXX. .XXXXX. ...XXXX XXXXXXX .XXXXX. XXXXXXX .XXXXX. .XXXXX.
.XXXX.. XXX..XX XX..XXX ..XXXXX XXX.... XXX.... ....XXX XXX..XX XXX..XX
..XXX.. ....XXX ....XXX .XX.XXX XXXXXX. XXX.... ....XX. XXX..XX XXX..XX
..XXX.. ..XXXX. ..XXXX. XX..XXX ....XXX XXXXXX. ...XXX. .XXXXX. .XXXXXX
..XXX.. .XXX... ....XXX XXXXXXX ....XXX XXX..XX ...XX.. XXX..XX ....XXX
..XXX.. XXX.... XX..XXX ....XXX XX..XXX XXX..XX ..XXX.. XXX..XX ....XXX
.XXXXX. XXXXXXX .XXXXX. ....XXX .XXXXX. .XXXXX. ..XXX.. .XXXXX. .XXXXX.

..XXX.. ....... ....... ....... ..XXX..
..XXX.. ....... ..XXX.. ....... ..XXX..
..XXX.. ....... ..XXX.. ....... ..XX...
..XXX.. .XXXXX. ....... ....... .......
..XX... ....... ..XXX.. ....... .......
....... ....... ..XXX.. ..XXX.. .......
..XXX.. ....... ....... ..XXX.. .......
""", 7)
assert len(FONT) == len(ORDER)
FONT[" "] = ["." * 7] * 7
FONT[";"] = ".XX.XX. XXXXXXX XXXXXXX XXXXXXX .XXXXX. ..XXX.. ...X...".split()          # a heart, for the lives
FONT["#"] = ["XXXXXX."] * 6 + ["......."]                                                 # a full cell of the charge, and an empty one
FONT["="] = ["XXXXXX.", "X....X.", "X....X.", "X....X.", "X....X.", "XXXXXX.", "......."]
def glyph(ch): return [sum((v == "X") << (7 - i) for i, v in enumerate(q)) for q in FONT[ch]] + [0]
