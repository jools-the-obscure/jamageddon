\ The title screen's own code and its music, and the code that calls the disc system. All of it comes in with SCREEN,
\ at &5800 on the main screen, and is copied to the top of bank 4. The first level's picture then covers the first part.
CLEAR &AA00, &C000
ORG &AA00
GUARD &BE80                             \ where the clean picture stops
.b4
\ A new start, and what is to be done when a key has been pressed
.title_set
    LDX #0 : TXA
.t_zp
    STA 0,X : INX : CPX #zp_end : BNE t_zp
    LDA #11 : STA angle : STA power
    LDX #0                              \ the words, where prompt can see them
.ts_l
    LDA titletext,X : STA gbuf,X : INX : BNE ts_l
    JSR plain
    LDA #3 : STA view : STA newview
    RTS
.title_go
    LDA #&FF : STA keyold               \ a Space that starts the game isn't a shot
    LDA #4 : STA view : STA newview     \ nothing at all, meanwhile
    JSR dark2
    \ the panel is on the main screen: put it on the other as well
    LDA #&80 : STA src : LDA #&6E : STA src+1
    LDY #0
.t_pan
    LDA #&09 : STA ACCCON
    LDA (src),Y : TAX
    LDA #&0F : STA ACCCON
    TXA : STA (src),Y
    INC src : BNE t_pan
    INC src+1 : BPL t_pan
    LDA #&0E : STA ACCCON
    LDA #1 : STA buf
    STZ view : STZ newview
    RTS

\ The title and the high score table take turns, five seconds each, to music, until a key is pressed.
\ Sets wantinfo for the instructions
.titleloop
    STZ tl_wait
    JSR mu_start
.title_wait
    LDA vc : CMP tl_vc : BEQ tl_keys
    STA tl_vc
    DEC tl_wait : BNE tl_music
    LDA ACCCON : EOR #1 : STA newacc
    LDA view : EOR #2 : STA newview     \ 3 and 1
    LDA #1 : STA pend
.tl_music
    JSR mu_tick
.tl_keys
    LDA #&52 : JSR keydown : BPL P%+5 : JMP again       \ C: the other game
    LDA #&65 : JSR keydown : AND #&80                   \ M: music
    CMP tl_m : STA tl_m : BEQ tl_same
    CMP #0 : BEQ tl_same
    LDA nomusic : EOR #&80 : STA nomusic
    JSR mu_start
.tl_same
    LDA #&25 : JSR keydown : BMI tl_info                \ I
    LDA #&62 : JSR keydown : BMI tl_x                   \ Space: start, as hard as last time
    JSR skillkey : BCC title_wait
.tl_x
    JSR quiet
    JMP title_go
.tl_info
    LDA #128 : STA wantinfo
    BNE tl_x
.tl_wait EQUB 0
.tl_vc   EQUB 0
.tl_m    EQUB 0

\ Rows of four bytes: a note for each voice (0 lets the last one go on) and what to do with the noise channel
.mu_start
    LDA #1 : STA mu_count
    LDA #LO(mu_rows) : STA bgp : LDA #HI(mu_rows) : STA bgp+1
    LDX #3 : LDA #15
.ms_l
    STA mu_vol,X : DEX : BPL ms_l
    JMP quiet
.mu_tick
    BIT nomusic : BMI mu_x
    DEC mu_count : BNE mu_env
    LDA #TEMPO : STA mu_count
    LDA (bgp) : CMP #255 : BNE mu_row
    LDA #LO(mu_rows) : STA bgp : LDA #HI(mu_rows) : STA bgp+1
.mu_row
    LDY #0
.mu_voice
    LDA (bgp),Y : BEQ mu_held
    TAX
    LDA mu_loud,Y : STA mu_vol,Y
    LDA perlo-1,X : ORA mu_latch,Y : JSR snd
    LDA perhi-1,X : JSR snd
.mu_held
    INY : CPY #3 : BNE mu_voice
    LDA (bgp),Y : BEQ mu_next
    JSR snd
    LDA mu_loud+3 : STA mu_vol+3
.mu_next
    LDA bgp : CLC : ADC #4 : STA bgp : BCC mu_env : INC bgp+1
.mu_env                                 \ notes fade
    INC mu_phase
    LDX #3
.mu_fade
    LDA mu_vol,X : CMP mu_floor,X : BCS mu_put
    LDA mu_phase : AND mu_rate,X : BNE mu_put
    INC mu_vol,X
.mu_put
    LDA mu_vol,X : ORA mu_vlatch,X : JSR snd
    DEX : BPL mu_fade
.mu_x
    RTS
.mu_latch  EQUB &80, &A0, &C0
.mu_vlatch EQUB &90, &B0, &D0, &F0
.mu_vol    EQUB 15, 15, 15, 15
.mu_count  EQUB 1
.mu_phase  EQUB 0
INCLUDE "build/tune.asm"
INCLUDE "build/titletext.asm"
.b4_tune
PRINT "REGION Bank 4 title and music from", ~b4, "to", ~b4_tune, "limit", ~&BE80

\ ---------------------------------------------------------------- the disc system, called from the middle of a game
\ A = 0 to save the high scores from SCRATCH, 1 to load the title again, 2 to load the landscape for place at &4300. This part stays, above the clean picture.
\ The disc system wants its part of HAZEL back, so what we have there goes on the main screen meanwhile, with the
\ shadow screen showing, and the code that does it runs from gbuf
CLEAR &BE80, &C000
ORG &BE80
GUARD &C000
.mosjob
    PHA
    SEI
    JSR showing                     \ the palette for the top of the picture, and no panel
    LDA #6 : STA &FE00 : LDA #25 : STA &FE01
    LDA #2 : STA phase                  \ and no change of palette afterwards until a vsync has set the timer going
    LDX #0
.mj_copy
    LDA mj_code,X : STA gbuf,X : INX : BNE mj_copy
    PLA : STA mj_job + MJ + 1
    LDA place : ORA #'0' : STA l_pic+L_NUM
    JMP gbuf
.mj_code
MJ = gbuf - mj_code                     \ add this to an address in here
    LDA #&09 : STA ACCCON
    LDA #&C6 : LDX #&30 : JSR mj_move + MJ
    LDA &FE4E : PHA
    LDA #&7F : STA &FE4E : STA &FE6E
    LDA os_irq : STA &204 : LDA os_irq+1 : STA &205
    LDA os_ier : ORA #&80 : STA &FE4E : LDA os_ier+1 : ORA #&80 : STA &FE6E
    LDA #&03 : STA ACCCON
    LDA os_f4 : STA &F4 : STA ROMSEL
    LDA &202 : PHA : LDA &203 : PHA
    LDA #LO(mj_err + MJ) : STA &202 : LDA #HI(mj_err + MJ) : STA &203
    TSX : STX mj_sp + MJ + 1
.mj_try
    CLI
.mj_job
    LDA #0 : BEQ mj_put : DEC A : BEQ mj_title
    LDX #LO(l_pic) : LDY #HI(l_pic) : JSR OSCLI
    BRA mj_done
.mj_put
    LDX #LO(mj_save + MJ) : LDY #HI(mj_save + MJ) : JSR OSCLI
    BRA mj_done
.mj_title
    LDA #&07 : STA ACCCON               \ straight on to the shadow screen, for all to see
    LDX #LO(l_title) : LDY #HI(l_title) : JSR OSCLI
    LDA #&03 : STA ACCCON
    LDX #LO(l_scr) : LDY #HI(l_scr) : JSR OSCLI
    BRA mj_done
.mj_err                                 \ if the disc is write protected, never mind. If the title won't load, keep trying
.mj_sp
    LDX #0 : TXS
    LDA mj_job + MJ + 1 : BNE mj_try
.mj_done
    SEI
    PLA : STA &203 : PLA : STA &202
    LDA #&7F : STA &FE4E : STA &FE6E
    PLA : STA &FE4E
    LDA #LO(irq) : STA &204 : LDA #HI(irq) : STA &205
    BANK 5
    LDA #&09 : STA ACCCON
    LDA #&30 : LDX #&C6 : JSR mj_move + MJ
    LDA #&C0 : STA &FE6E
    CLI                                 \ (the interrupt is in HAZEL)
    RTS
.mj_move                                \ 19 pages from page A to page X
    STA src+1 : STX scr+1 : STZ src : STZ scr
    LDX #19 : LDY #0
.mj_m
    LDA (src),Y : STA (scr),Y : INY : BNE mj_m
    INC src+1 : INC scr+1 : DEX : BNE mj_m
    RTS
IF XMAS
.mj_save EQUS "SAVE XSCORES 5400+60", 13
ELSE
.mj_save EQUS "SAVE SCORES 5400+60", 13
ENDIF
    ASSERT P% - mj_code <= 256
.b4_end
PRINT "REGION Bank 4 disc calls from", ~mosjob, "to", ~b4_end, "limit", ~&C000
\ on the disc it sits below the panel, in one file
CLEAR &5800, &8000
ORG &6E80
INCBIN "build/screen.bin"
COPYBLOCK b4, b4_end, &5800
IF XMAS
SAVE "XSCREEN", &5800, &8000, &5800, &5800
ELSE
SAVE "SCREEN", &5800, &8000, &5800, &5800
ENDIF
CLEAR &AA00, &C000
