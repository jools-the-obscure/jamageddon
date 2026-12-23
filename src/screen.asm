\ What puts the screen together, all in HAZEL, which stays paged in: the interrupt, the panel, the letters and the pages of text.
\ The top 200 lines are in MODE 2 and the panel under them in MODE 1. Each has its own palette, and the panel has two, so timer 1
\ of the user VIA is started at every vsync and then runs on by itself: the first time it runs out the panel begins, and the
\ second time its lower half does. Both come where the lines are blank, with several to spare.
\ In MODE 1 colour 0 is black, 2 yellow, 3 white (green in the top half of the orchard's panel) and 1 red above, cyan below.

ROW25   = 14630                         \ microseconds from vsync to just before the end of line 199 (see docs/screen.md)
SECOND  = 28                            \ lines from there to the panel's lower half
INFOTOP = ROW25 - (200 - INFOROW*8)*64
TITLETOP = ROW25 + 20*64
\ views: 0 the game, 1 the scores, 2 the instructions, 3 the title, 4 black
.view    EQUB 0
.newview EQUB 0                         \ from the next flip
.phase   EQUB 0
.t1lo   EQUB LO(ROW25), LO(ROW25), LO(INFOTOP), LO(TITLETOP), LO(ROW25)
.t1hi   EQUB HI(ROW25), HI(ROW25), HI(INFOTOP), HI(TITLETOP), HI(ROW25)
T2 = SECOND*64 - 2
T2I = (200 - INFOROW*8 + SECOND)*64 - 2
.t2lo   EQUB LO(T2), LO(T2), LO(T2I), LO(T2), LO(T2)
.t2hi   EQUB HI(T2), HI(T2), HI(T2I), HI(T2), HI(T2)
.first  EQUB 0, 32, 32, 0, 0            \ where in pals each part of the screen begins
.then   EQUB 16, 16, 16, 32, 0
.last   EQUB 32, 32, 32, 32, 0

.irq
    BIT &FE6D : BMI ir_split
    LDA &FE4D : AND #2 : BEQ ir_x
    STA &FE4D
    PHX
    LDX view : JSR ir_timer
    STZ phase
    INC vs : INC vc : INC vtotal
    LDA pend : BEQ ir_noflip
    LDA vs : CMP #2 : BCC ir_noflip
    LDA newacc : STA ACCCON
    LDA #0 : STA vs : STA pend
    INC flips
    LDX newview : CPX view : BEQ ir_noflip
    STX view : JSR ir_timer
.ir_noflip
    LDA #6 : STA &FE00 : LDA #32 : STA &FE01    \ all the rows (the disc calls hide the panel)
    JSR showing
    PLX
.ir_x
    LDA &FC
    RTI
.ir_timer
    LDA t1lo,X : STA &FE64 : LDA t1hi,X : STA &FE65
    LDA t2lo,X : STA &FE66 : LDA t2hi,X : STA &FE67
    RTS
.ir_split
    LDA &FE64                           \ (which also says we have seen it)
    PHX
    LDX view
    INC phase : LDA phase
    CMP #2 : BCC ir_1 : BNE ir_not
    LDA last,X : BRA ir_2
.ir_1
    LDA then,X
.ir_2
    TAX : JSR ir_pal
.ir_not
    PLX
    LDA &FC
    RTI
.showing                                \ the top of the screen
    LDX view : LDA first,X : TAX
\ A palette, and the mode that goes with it. Colour 0 goes first: the blank lines under the play area are that
.ir_pal
    PHX
.ip_l
    LDA pals,X : STA &FE21
    INX : TXA : AND #15 : BNE ip_l
    PLX
    LDA #&F4 : CPX #16 : BCC ip_m : LDA #&D8
.ip_m
    STA &FE20
    RTS
.plain                                  \ the eight plain colours, and 8 black
    LDX #15
.pl_c
    TXA : AND #7 : EOR #7 : STA pals,X
    TXA : ASL A : ASL A : ASL A : ASL A : ORA pals,X : STA pals,X
    DEX : BPL pl_c
    RTS

\ ================================================================ panel
MACRO AT row, column
    LDA #LO(&3000 + (row)*640 + (column)*8) : STA scr : LDA #HI(&3000 + (row)*640 + (column)*8) : STA scr+1
ENDMACRO
.panel
    \ hudd and msgd have a bit for each screen that still shows the old ones. When
    \ this frame has already taken a vsync, leave them for one with less to do.
    LDA vc : CMP vlast : BNE pn_x1
    LDA buf : CLC : ADC #1
    BIT baskd : BEQ pn_nobask
    EOR baskd : STA baskd
    JMP basket
.pn_nobask
    BIT hudd : BNE pn_go
    BIT scored : BNE pn_score
    JMP pn_msg
.pn_all                                 \ every part at once
    LDA vc : STA vlast : JSR panel
    LDA vc : STA vlast : JSR panel
    LDA vc : STA vlast : RTS
.pn_score
    EOR scored : STA scored
    LDA #2 : JSR setink
    AT 27, 67
    LDX #2
.pn_sk
    STX rows
    LDA score,X : LSR A : LSR A : LSR A : LSR A : JSR glyph
    LDX rows
    LDA score,X : AND #15 : JSR glyph
    LDX rows : DEX : BPL pn_sk
.pn_x1
    RTS
.pn_go
    EOR hudd : STA hudd
    LDA #2 : JSR setink
    AT 27, 34
    LDA jars : JSR glyph
    AT 27, 57
    LDX levelno : INX : TXA : JSR two
    AT 27, 47
    LDA lives : JSR glyph
    AT 27, 44
    LDA bonus : AND #4 : LSR A : LSR A : INC A : JSR setink    \ red, and yellow by turns for a new one
    LDA #HEART : JSR glyph
    LDA #3 : JSR setink
    AT 29, 12
    LDX angle : LDY #10
    LDA aimS,X : BEQ pn_pos
    LDY #12
.pn_pos
    TYA : JSR glyph
    LDX angle : LDA aimD,X : JSR two
    AT 29, 33
    LDA power : JSR two
    \ the power as sixteen bars, taller as they go: white past twelve
    AT 29, 39
    LDX #0
.pb_l
    LDY #&E0 : CPX #12 : BCC pb_c : LDY #&EE
.pb_c
    CPX power : BCC pb_on : LDY #0
.pb_on
    STY tmp
    TXA : LSR A : EOR #7 : STA tmp2     \ lines left clear at the top, 7 to 0
    LDY #0 : LDA #0
.pb_b
    CPY tmp2 : BNE pb_s : LDA tmp
.pb_s
    CPY #7 : BNE pb_t : LDA #&E0        \ and a line under them all
.pb_t
    STA (scr),Y : INY : CPY #8 : BNE pb_b
    LDA scr : CLC : ADC #8 : STA scr : BCC pb_n : INC scr+1
.pb_n
    INX : CPX #16 : BNE pb_l
.pn_msg
    LDA buf : CLC : ADC #1
    BIT msgd : BNE P%+3 : RTS
    EOR msgd : STA msgd
    LDA #3 : JSR setink
    \ words at the left, and more at the right. Clear what may be between them
    AT 30, 25
    LDA #0 : LDY #0
.pn_c1
    STA (scr),Y : INY : BNE pn_c1
    INC scr+1
.pn_c2
    STA (scr),Y : INY : CPY #42*8-256 : BNE pn_c2
    LDX msg
    LDA msglo,X : CLC : ADC #LO(messages) : STA src
    LDA msghi,X : ADC #HI(messages) : STA src+1
    AT 30, 1
    LDX #0
.pn_ch
    STX col
    LDY #12 : LDA msg : CMP #12 : BCC pn_gap : LDY #20       \ (the level's name is longer)
.pn_gap
    CPY col : BNE pn_nogap
    LDA #LO(&3000 + 30*640 + 51*8) : LDX #HI(&3000 + 30*640 + 51*8)     \ so that it ends at column 79
    CPY #12 : BEQ pn_right
    LDA #LO(&3000 + 30*640 + 67*8) : LDX #HI(&3000 + 30*640 + 67*8)
.pn_right
    STA scr : STX scr+1
.pn_nogap
    LDY col
    LDA msg : CMP #8 : BCC pn_plain : CMP #12 : BCS pn_name
    TYA : SBC #17 : BCC pn_plain : CMP chg : BCS pn_plain     \ (C clear: less 18)
    LDA #13 : BNE pn_put                \ a full cell of the charge
.pn_name
    CPY #20 : BCC pn_plain
    LDA skill : ASL A : STA tmp : ASL A : ADC tmp : STA tmp
    TYA : ADC tmp : TAX : LDA skills-20,X : BNE pn_put
.pn_plain
    LDA (src),Y
.pn_put
    JSR glyph
    LDX col : INX : CPX #26 : BNE pn_ch
    RTS
\ The basket: how many of each fruit, and a line under the one in use. The pictures are always there
.basket
    LDA #2 : JSR setink
    LDX #3
.bs_l
    STX stx
    LDA bs_lo,X : STA scr : LDA #HI(&3000 + 28*640) : STA scr+1
    LDY #0 : CPX fruit : BNE bs_dark : LDY #&F0
.bs_dark
    STY tmp : LDY #5*8+2
.bs_bar
    LDA tmp : STA (scr),Y : INY : STA (scr),Y
    TYA : SEC : SBC #9 : TAY : BPL bs_bar
    LDA scr : SEC : SBC #LO(640-32) : STA scr : LDA scr+1 : SBC #HI(640-32) : STA scr+1
    LDA fruits,X : BNE bs_some : LDA #12        \ a dash
.bs_some
    JSR glyph
    LDX stx : DEX : BPL bs_l
    RTS
.bs_lo  EQUB 8, 64, 120, 176
    ASSERT LO(&3000 + 28*640) = 0
.two
    LDX #0
.tw_l
    CMP #10 : BCC tw_1 : SBC #10 : INX : BNE tw_l
.tw_1
    PHA : TXA : JSR glyph : PLA
\ Glyph A at scr, in MODE 1, then move on 2 bytes. A nibble of a row is four pixels of one byte
.glyph
    STZ ptr+1
    ASL A : ASL A : ASL A : ROL ptr+1
    CLC : ADC #LO(glyphs) : STA ptr
    LDA ptr+1 : ADC #HI(glyphs) : STA ptr+1
    LDA scr : CLC : ADC #8 : STA scr2 : LDA scr+1 : ADC #0 : STA scr2+1
    LDY #7
.gl_r
    LDA (ptr),Y : TAX
    AND #&F0 : STA bits : LSR A : LSR A : LSR A : LSR A : ORA bits
.gl_i1
    AND #&FF : STA (scr),Y
    TXA : AND #&0F : STA bits : ASL A : ASL A : ASL A : ASL A : ORA bits
.gl_i2
    AND #&FF : STA (scr2),Y
    DEY : BPL gl_r
    CLC : LDA scr : ADC #16 : STA scr : BCC gl_x : INC scr+1
.gl_x
    RTS
.setink                                 \ glyphs in colour A, 1 to 3, from now on
    TAX : LDA inks-1,X : STA gl_i1+1 : STA gl_i2+1
    RTS
.inks   EQUB &0F, &F0, &FF

\ ================================================================ pages of text, all in MODE 1
.clear                                  \ the play area of the screen that is paged in
    LDA #0 : STA scr : LDA #&30 : STA scr+1
    LDX #62 : LDY #0 : TYA
.dw_clr
    STA (scr),Y : INY : BNE dw_clr
    INC scr+1 : DEX : BNE dw_clr
.dw_half
    STA (scr),Y : INY : BPL dw_half
    RTS
\ The instructions on the hidden screen, from page: a letter, or 225 up for an ink, 232 up for a fruit,
\ 236 up for spaces, 255 for a new line and 254 at the end
.drawpage
    LDA #LO(page) : STA src : LDA #HI(page) : STA src+1
.drawfrom                               \ or from src
    JSR clear
    STZ stx
.dw_line
    LDX stx : LDA linelo,X : STA scr : LDA linehi,X : STA scr+1
.dw_ch
    LDA (src) : INC src : BNE dw_n : INC src+1
.dw_n
    CMP #224 : BCS dw_code
    JSR glyph : BRA dw_ch
.dw_code
    CMP #255 : BNE dw_notnl
    LDA stx : CLC : ADC #8 : STA stx : BRA dw_line
.dw_notnl
    CMP #254 : BEQ dw_end
    SBC #223 : CMP #8 : BCC dw_ink      \ (C was clear)
    CMP #12 : BCC dw_fruit
    SBC #10 : TAX
.dw_sp
    LDA scr : CLC : ADC #16 : STA scr : BCC dw_s1 : INC scr+1
.dw_s1
    DEX : BNE dw_sp
    BRA dw_ch
.dw_ink
    JSR setink : BRA dw_ch
.dw_end
    LDA #3 : JMP setink
.dw_fruit                               \ the picture that is in the panel
    SBC #7 : TAX                        \ (C clear)
    LDA scr : STA bgp : LDA scr+1 : STA bgp+1
    LDA bs_lo,X : CLC : ADC #LO(26*640) : STA scr2 : LDA #HI(&3000 + 26*640) : ADC #0 : STA scr2+1
    LDX #2
.df_row
    LDY #31
.df_l
    LDA (scr2),Y : STA (bgp),Y : DEY : BPL df_l
    LDA scr2 : CLC : ADC #LO(640) : STA scr2 : LDA scr2+1 : ADC #HI(640) : STA scr2+1
    LDA bgp : CLC : ADC #LO(640) : STA bgp : LDA bgp+1 : ADC #HI(640) : STA bgp+1
    DEX : BNE df_row
    JMP dw_ch
\ The words round the title, from gbuf: A = where in it, YX = the screen address
.prompt
    STX scr : STY scr+1
    STA src : LDA #HI(gbuf) : STA src+1
    JMP dw_ch
.titlerows
    LDX #10 : LDA #0 : TAY : STA scr : LDA #HI(&3000 + 28*640) : STA scr+1
.tr_c
    TYA : LDY #0
.tr_c1
    STA (scr),Y : INY : BNE tr_c1
    INC scr+1 : DEX : BNE tr_c
    LDA #0 : TAX : LDY #HI(&3000 + 28*640) : JMP prompt

