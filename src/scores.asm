\ The high score table. In bank 5 for the orchard game and in HAZEL for the Christmas one, wherever there is room.
\ sc_tab, over the used-up start code, has eight entries, best first: eight letters, the score (BCD, highest first), the difficulty.
SCRATCH = &5400                         \ where the table is loaded, and saved from, on the main screen
.sc_title                               \ the title: fetch what was loaded, and draw it on the main screen, out of sight
    LDA #&09 : STA ACCCON
    LDX #SCORES*ENTRY-1
.sct_l
    LDA SCRATCH,X : STA sc_tab,X : DEX : BPL sct_l
    STX sc_at
    JMP sc_page
\ Draw the table on the screen that is paged in, with entry sc_at picked out
.sc_page
    LDA #LO(scorehead) : LDX #HI(scorehead)
    BIT sc_at : BMI sg_head
    LDA #LO(scorewell) : LDX #HI(scorewell)
.sg_head
    STA src : STX src+1
    JSR drawfrom
    LDX #SCORES-1
.sg_l
    PHX : JSR sc_row : PLX
    DEX : BPL sg_l
    RTS
.sc_row                                 \ entry X
    STX sc_n
    TXA : ASL A : ASL A : ASL A : ASL A : ADC #40 : TAY
    LDA linelo,Y : CLC : ADC #128 : STA scr : LDA linehi,Y : ADC #0 : STA scr+1
    LDA #1
    CPX sc_at : BNE sr_ink : INC A
.sr_ink
    JSR setink
    LDA sc_n : INC A : JSR sr_gap
    LDX sc_n : JSR sc_entry
    LDY #0
.sr_name
    LDA (src),Y : JSR sr_glyph
    INY : CPY #8 : BNE sr_name
    JSR sr_space
    LDY #8
.sr_score
    LDA (src),Y : LSR A : LSR A : LSR A : LSR A : JSR sr_glyph
    LDA (src),Y : AND #15 : JSR sr_glyph
    INY : CPY #11 : BNE sr_score
    JSR sr_space
    LDA (src),Y : ASL A : ADC (src),Y : ASL A : TAY       \ six letters each
    LDX #6
.sr_skill
    LDA skills,Y : PHX : JSR sr_glyph : PLX
    INY : DEX : BNE sr_skill
    LDA #3 : JMP setink
.sr_gap
    JSR sr_glyph
.sr_space
    LDA #SPACE
.sr_glyph
    PHY : JSR glyph : PLY
    RTS
.sc_entry                               \ src = entry X
    TXA : ASL A : ADC sc_n : ASL A : ASL A                 \ (X is sc_n)
    ADC #LO(sc_tab) : STA src : LDA #HI(sc_tab) : ADC #0 : STA src+1
    RTS

\ The end of a score, made on difficulty X. If it is good enough, ask for a name. The score starts again from nothing
.sc_record
    STX sc_skill
    LDA #3 : STA lives
    BANK 5
    LDA state : CMP #2 : BNE sc_lost    \ a level just won counts
    JSR sc_bank
.sc_lost
    LDA score0 : ORA score0+1 : ORA score0+2 : BEQ sc_x
    LDX #0
.sc_find
    STX sc_n : JSR sc_entry
    LDY #10 : LDA (src),Y : CMP score0
    DEY : LDA (src),Y : SBC score0+1
    DEY : LDA (src),Y : SBC score0+2
    BCC sc_good
    INX : CPX #SCORES : BNE sc_find
.sc_zero
    LDA #0 : STA score0 : STA score0+1 : STA score0+2
.sc_x
    RTS
.sc_good
    STX sc_at
    LDA src : SEC : SBC #LO(sc_tab) : CLC : ADC #ENTRY : STA tmp
    LDY #SCORES*ENTRY
.sc_shift                               \ those below move down
    DEY : CPY tmp : BCC sc_shifted
    LDA sc_tab-ENTRY,Y : STA sc_tab,Y : BRA sc_shift
.sc_shifted
    LDY #7 : LDA #SPACE
.sc_blank
    STA (src),Y : DEY : BPL sc_blank
    LDY #8 : LDA score0+2 : STA (src),Y
    INY : LDA score0+1 : STA (src),Y
    INY : LDA score0 : STA (src),Y
    INY : LDA sc_skill : STA (src),Y
    JSR sc_zero
    LDA mute : PHA : LDA #15 : STA mute : JSR sound : PLA : STA mute
    JSR dark
    LDA #&0F : STA ACCCON               \ show the shadow screen and draw on it
    JSR sc_page
    LDA #1 : STA view : STA newview
    STZ sc_len
    LDA #254 : STA sc_last              \ the key that got us here must come up first
.se_l
    LDA vc
.se_v
    CMP vc : BEQ se_v
    LDY #29                             \ Return, Delete, space, A to Z, Escape
.se_key
    LDA sc_keys,Y : JSR keydown : BMI se_down
    DEY : BPL se_key
.se_down
    CPY sc_last : BEQ se_l
    LDA sc_last : STY sc_last
    CMP #255 : BNE se_l                 \ a key counts once nothing was down before it
    TYA : BEQ sc_done : CPY #29 : BEQ sc_done
    LDX sc_at : STX sc_n : JSR sc_entry
    CPY #1 : BNE se_type
    LDA sc_len : BEQ se_l
    DEC sc_len : LDY sc_len
    LDA #SPACE : BRA se_put
.se_type
    TYA : CLC : ADC #LETTER_A-3 : CPY #2 : BNE se_letter : LDA #SPACE
.se_letter
    LDY sc_len : CPY #8 : BCS se_l
    INC sc_len
.se_put
    STA (src),Y
    LDX sc_at : JSR sc_row
    BRA se_l
.sc_done
    JSR sc_stash
    LDA #0 : JSR sc_disc                \ save it
    LDA #&09 : STA ACCCON
    STZ buf
    RTS
\ Escape: offer the score for the table, then back to the title. Its picture has to come off the disc again
.quit
    LDX skill : JSR sc_record
    JSR sc_stash
    JSR dark
    LDA #&0F : STA ACCCON               \ the picture comes back a line at a time
    JSR clear
    JSR plain
    LDA #&09 : STA ACCCON
    LDA #1 : JSR sc_disc
    JMP title_in
.sc_disc
    JSR disc
    LDA #255 : STA built
    RTS
.sc_stash                               \ the table to the main screen, with the shadow one showing
    LDA #&09 : STA ACCCON
    LDX #SCORES*ENTRY-1
.sv_tab
    LDA sc_tab,X : STA SCRATCH,X : DEX : BPL sv_tab
    RTS
.sc_bank                                \ the level's score is safe now
    LDX #2
.sb_l
    LDA score,X : STA score0,X : DEX : BPL sb_l
    RTS

INCLUDE "build/scoretext.asm"
.sc_keys EQUB &49, &59, &62, &41, &64, &52, &32, &22, &43, &53, &54, &25, &45, &46, &56
    EQUB &65, &55, &36, &37, &10, &33, &51, &23, &35, &63, &21, &42, &44, &61, &70
.sc_at   EQUB 255
.sc_n    EQUB 0
.sc_len  EQUB 0
.sc_last EQUB 0
.sc_skill EQUB 0
