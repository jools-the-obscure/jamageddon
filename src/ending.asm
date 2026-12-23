\ What a level's end says, in a black box across the play area, so in MODE 2: twice as wide as the panel's letters, and twice as
\ high to match. Nothing moves by then. One line goes on at a time, first on one screen and then on the other, and then PRESS SPACE
\ flashes. Space does nothing until it has all come up, so a Space meant for the shot can't skip it.

OVERAT   = 8                            \ frames from the last splinter or dust to the first line
OVERLOOP = OVERAT + 8                   \ all four are on both screens: from here on it goes round
OVEROFF  = 12                           \ PRESS SPACE is there for this many frames
OVERON   = 20                           \ and back after this many
BOXL     = 4                            \ columns, of 80
BOXW     = 72
.over   EQUB 0
.ending
    LDA state : CMP #2 : BCS en_on
    STZ over
.en_x
    RTS
.en_on
    LDX over : BNE en_go
    LDA dust : BNE en_x
    LDX #NPART-1
.en_p
    LDA palife,X : BNE en_x : DEX : BPL en_p
    LDX #0
.en_go
    INX : CPX #OVERLOOP + OVERON : BCC en_s : LDX #OVERLOOP
.en_s
    STX over
    TXA : SEC : SBC #OVERAT : BCC en_x
    CMP #8 : BCS en_flash
    LSR A : TAX
    JSR enbox
    LDA eninks,X : BRA en_line
.en_flash
    LDX #2 : LDY #0
    AND #&FE : CMP #OVEROFF + 8 : BEQ en_off
    CMP #8 : BNE en_x
    LDY eninks+2
.en_off
    TYA
\ Line X of the four in ink A, on the hidden screen
.en_line
    STA en_i+1
    STX stx
    LDA state : LSR A : LDA #0 : ROL A : ASL A : ASL A : STA tmp       \ 0 won, 4 lost
    BNE en_lost
    LDA levelno : CMP #NLEVELS-1 : BNE en_kind : BEQ en_more
.en_lost
    LDA lives : BNE en_kind
.en_more
    LDA tmp : ORA #8 : STA tmp          \ 8 the last level won, 12 game over
.en_kind
    LDA lives : STA entext+ENLIVES
    LDA shots : LSR A : BNE P%+4 : LDA #SPACE       \ 500 for each fruit left
    STA entext+ENSPARE
    LDA #0 : ROR A                      \ (C is still the bit that LSR took)
    BPL P%+4 : LDA #5
    STA entext+ENSPARE+1
    LDA tmp : ORA stx : TAX : LDY enline,X
    CPX #1 : BEQ en_spare : CPX #9 : BNE en_some
.en_spare
    LDA shots : BNE en_some : LDY #ENLAST
.en_some
    LDX stx
    LDA entext,Y : STA rows : INY : STY col
    \ in the middle: 40 columns, less two for each letter
    LDA #20 : SEC : SBC rows : ASL A : STA scr : STZ scr+1
    ASL scr : ASL scr : ROL scr+1 : ASL scr : ROL scr+1
    LDA scr : CLC : ADC enlo,X : STA scr : LDA scr+1 : ADC enhi,X : STA scr+1
.en_ch
    LDX col : LDA entext,X : INC col
    STZ ptr+1
    ASL A : ASL A : ASL A : ROL ptr+1
    CLC : ADC #LO(glyphs) : STA ptr : LDA ptr+1 : ADC #HI(glyphs) : STA ptr+1
    LDA scr : CLC : ADC #LO(640) : STA scr2 : LDA scr+1 : ADC #HI(640) : STA scr2+1
    LDX #0
.en_row                                 \ line X of the letter twice, from the top half on scr to the bottom one on scr2
    STX tries
    TXA : TAY : LDA (ptr),Y : STA bits
    TXA : ASL A : AND #7 : ORA #24 : TAY
.en_b
    LDA bits : AND #3 : TAX : LDA pairs,X
.en_i
    AND #&3F : STA (scr),Y : INY : STA (scr),Y
    LSR bits : LSR bits
    TYA : SEC : SBC #9 : TAY : BCS en_b
    LDX tries : INX : CPX #4 : BNE en_same
    LDA scr : PHA : LDA scr+1 : PHA
    LDA scr2 : STA scr : LDA scr2+1 : STA scr+1
.en_same
    CPX #8 : BNE en_row
    PLA : STA scr+1 : PLA : CLC : ADC #32 : STA scr : BCC en_n : INC scr+1
.en_n
    DEC rows : BNE en_ch
    RTS
\ The part of the box behind line X, three rows. Keeps X
.enbox
    LDA #3 : STA rows
    LDA enboxlo,X : STA scr : LDA enboxhi,X : STA scr+1
.eb_row
    LDA #0 : TAY
.eb_1
    STA (scr),Y : INY : BNE eb_1
    INC scr+1
.eb_2
    STA (scr),Y : INY : BNE eb_2
    INC scr+1
.eb_3
    STA (scr),Y : INY : CPY #BOXW*8-512 : BNE eb_3
    LDA scr : CLC : ADC #128 : STA scr : BCC eb_n : INC scr+1
.eb_n
    DEC rows : BNE eb_row
    RTS
.pairs  EQUB 0, &15, &2A, &3F           \ in white
.eninks EQUB &0F, &3F, &0F, &3F         \ yellow, white
BOXT = 2                                \ the box's top row. In it are a row, a line, a row, a line, a row, two lines and a row
.enlo   EQUB LO(&3000 + (BOXT+1)*640), LO(&3000 + (BOXT+4)*640), LO(&3000 + (BOXT+7)*640), LO(&3000 + (BOXT+9)*640)
.enhi   EQUB HI(&3000 + (BOXT+1)*640), HI(&3000 + (BOXT+4)*640), HI(&3000 + (BOXT+7)*640), HI(&3000 + (BOXT+9)*640)
BOXAT = &3000 + BOXT*640 + BOXL*8
.enboxlo EQUB LO(BOXAT), LO(BOXAT + 3*640), LO(BOXAT + 6*640), LO(BOXAT + 9*640)
.enboxhi EQUB HI(BOXAT), HI(BOXAT + 3*640), HI(BOXAT + 6*640), HI(BOXAT + 9*640)
