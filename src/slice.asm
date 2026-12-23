\ Jamageddon, for the BBC Master 128.
\ Everything a block does (body, landing, side, settle, support, wake, smash,
\ damage) follows tools/sim.py line for line; change both together.
\
\ Bank 4  clean picture: landscape plus every resting block (erasing copies it)
\ Bank 7  bare landscape, for uncovering where a block was
\ Banks 5,6  compiled sprite code; bank 5 also has the panel, aiming and levels

N       = 16            \ things that can be met; 0 is the fruit
NB      = 22            \ and up to six pomegranate seeds
GROUND  = 184
FRUIT  = 0 : PLANK = 1 : CRATE = 2 : JAR = 3 : SEED = 4 : SOLID = 5 : SLING = 6
Y_CORD  = 3             \ yellow
ORANGE  = 0 : MELON = 1 : BANANA = 2 : POM = 3
GONE    = 0 : REST = 1 : LOOSE = 2
HUNG    = 128           \ eslip of a ledge or a hanging jar: needs nothing under it
CHARGE  = 8             \ the most Space can charge a special
LIFT    = 12
LOW     = 168                           \ a banana lower than this won't be back before it lands
MAXRECT = 64            \ rectangles to put right, per buffer
MAXTR   = 40            \ trail dots
NPART   = 8
MAXBROKE = 2
SHOVE   = 192
SWING   = 96            \ a toppling plank: the speed of its middle
TIPPED  = 160           \ and the speed of its top that shifts a block
TIPCRACK = 256          \ or cracks it
SEEDSIDE = 176
SEEDDROP = 384

\ Bits 1 and 2 of this go together, always: code in HAZEL is at the VDU driver's addresses, and BeebEm sends what that code
\ writes to the screen by bit 1. The Master (and jsbeeb) goes by bit 2 there
ACCCON  = &FE34
ROMSEL  = &FE30
OSWRCH  = &FFEE
OSCLI   = &FFF7
OSBYTE  = &FFF4

ORG &70
.scr    SKIP 2          \ fixed: compiled sprites use &70
.bgp    SKIP 2
.src    SKIP 2
.ptr    SKIP 2
ORG 0
.zp
.vs     SKIP 1
.vc     SKIP 1          \ free-running vsync count
.vlast  SKIP 1
.vtotal SKIP 1
.flips  SKIP 1
.fps    SKIP 1
.pend   SKIP 1
.newacc SKIP 1
.buf    SKIP 1
.steps  SKIP 1
.state  SKIP 1          \ 0 aiming, 1 shot under way, 2 over
.unst   SKIP 1
.sweep  SKIP 1
.ci     SKIP 1          \ body being moved
.oi     SKIP 1          \ thing it has met
.sh     SKIP 1          \ shape: 0-7 plank, 8-11 crate, 12 fruit, 13 jar
.sbase  SKIP 1
.hw     SKIP 1
.hh     SKIP 1
.oldy   SKIP 1
.cl     SKIP 1
.cr     SKIP 1
.ct     SKIP 1
.cb     SKIP 1
.fl     SKIP 1
.fr     SKIP 1
.surf   SKIP 1
.land   SKIP 1
.vlo    SKIP 1
.vhi    SKIP 1
.tries  SKIP 1
.right  SKIP 1
.toward SKIP 1
.wvl    SKIP 1
.wvh    SKIP 1
.wspin  SKIP 1
.tmp    SKIP 1
.tmp2   SKIP 1
.rl     SKIP 1          \ region being uncovered, in pixels
.rr     SKIP 1
.rt     SKIP 1
.rb     SKIP 1
.ra     SKIP 2          \ its screen address
.rw     SKIP 1
.rh     SKIP 1
.ri     SKIP 1
.rows   SKIP 1
.img    SKIP 1
.angle  SKIP 1
.power  SKIP 1
.lvxl   SKIP 1
.lvxh   SKIP 1
.lvyl   SKIP 1
.lvyh   SKIP 1
.shots  SKIP 1
.jars  SKIP 1
.keynow SKIP 1
.keyold SKIP 1
.rep    SKIP 1
.hudd   SKIP 1
.msg    SKIP 1
.msgd   SKIP 1
.touched SKIP 1
.tcount SKIP 1
.tn     SKIP 1          \ trail dots laid this shot
.told   SKIP 1          \ and left over from the last
.dx     SKIP 1
.dy     SKIP 1
.dc     SKIP 1
.pxf    SKIP 1
.pxi    SKIP 1
.pyf    SKIP 1
.pyi    SKIP 1
.pvl    SKIP 1
.pvh    SKIP 1
.ex     SKIP 2
.ey     SKIP 2
.pnext  SKIP 1
.mute   SKIP 1          \ 0 or 15, ORed into every volume
.sper   SKIP 2
.sdel   SKIP 2
.svol   SKIP 1
.nvol   SKIP 1
.sdec   SKIP 1
.rn     SKIP 2          \ rectangles listed for each buffer
.full   SKIP 2          \ that buffer needs the whole playfield again
.col    SKIP 1
.bits   SKIP 1
.fruit  SKIP 1          \ which fruit is in the sling or the air
.fold   SKIP 1          \ was F down last time?
.fnew   SKIP 1          \ has it just gone down?
.levelno SKIP 1
.heavy  SKIP 1
.broke  SKIP 1          \ blocks broken by blocks this step
.tipped SKIP 1          \ has a toppling plank struck a block this step?
.bk     SKIP 1
.stx    SKIP 1
.chg    SKIP 1          \ how far the special is charged, 0 to CHARGE
.held   SKIP 1          \ frames Space has been down
.flip   SKIP 1          \ 1 if the sling throws to the left
.mid    SKIP 1          \ body is over or under the middle of a ledge
.slx    SKIP 1
.sly    SKIP 1
.scr2   SKIP 2          \ the next byte column, for glyph
.zp_end
    ASSERT zp_end <= &70

CPU 1                   \ the Master's 65C12
ORG &0E00
GUARD &3000
.begin
    JMP start           \ &0E00
.nextrow                \ &0E03, called by compiled sprites: down one character row
    LDA scr : BNE nr_same : INC scr+1   \ the INC that got here wrapped past a page
.nr_same
    CLC
    ADC #&78 : STA scr
    LDA scr+1 : ADC #2 : STA scr+1
    RTS

MACRO BANK n
    LDA #n : STA &F4 : STA ROMSEL
ENDMACRO

\ ================================================================ main loop
.main_loop
    LDA pend : BNE main_loop            \ nothing to do until the flip
.frame_start
    LDA lit : CMP #1 : BNE fs_keys
    JSR bright                          \ a new level's first screen has just come up
.fs_keys
    JSR animate
    JSR keys
    \ one physics step for each vsync since last time, at most 4
    LDA vc : TAX : SEC : SBC vlast : STX vlast
    CMP #5 : BCC ml_few : LDA #4
.ml_few
    STA steps
.ml_steps
    LDA steps : BEQ ml_stepped
    JSR step
.step_done
    JSR trail
    JSR particles
    JSR sound
    DEC steps : JMP ml_steps
.ml_stepped
    JSR referee
.p_erase
    JSR erase_all
.p_draw
    JSR draw_all
    BANK 5
    LDA lit : BEQ p_panel
    DEC lit                             \ the first two frames of a level draw the whole panel
    JSR pn_all
.p_panel
    JSR panel
    JSR ending
.p_end
    LDX buf : LDA accs,X : STA newacc
    TXA : EOR #1 : STA buf
    STZ newview
    LDA #1 : STA pend
.frame_end
    LDA vtotal : CMP #50 : BCC main_loop
    LDA #0 : STA vtotal
    LDA flips : LDX #0 : STX flips
    CMP fps : BNE P%+5 : JMP main_loop
    STA fps : LDA #3 : STA hudd
    JMP main_loop
.accs   EQUB &0E, &09           \ show main, draw shadow; show shadow, draw main

\ ================================================================ the rules
.referee
    LDA state : CMP #1 : BNE rf_x
    LDA unst : BNE rf_x
    LDX #NB-1
.rf_l
    LDA est,X : CMP #LOOSE : BEQ rf_x
    DEX : BPL rf_l
    \ all quiet
    LDA jars : BEQ rf_win
    LDA shots : BEQ rf_lose
    LDA #0 : STA state
.nextfruit                              \ put the next fruit in the sling
    LDX fruit : LDA fruits,X : BNE nf_have
    JSR nextkind
.nf_have
    LDA #FRUIT : STA ekind
    LDA #0 : STA eang
    JSR callaim
    LDA #0 : STA chg : STA held
    LDA fruit : JMP setmsg
.rf_win
    LDA #2 : STA state
    LDA shots : BEQ rf_nospare
    TAX
.rf_spare
    LDY #5 : LDA #0 : JSR addscore      \ 500 for each fruit left
    DEX : BNE rf_spare
.rf_nospare
    JSR sfx_win
    LDX #5
    LDA levelno : CMP #NLEVELS-1 : BNE rf_more
    LDX #7
.rf_more
    TXA : BNE setmsg
.rf_lose
    LDA #3 : STA state : STA hudd
    DEC lives
    JSR sfx_lose
    LDA #6
.setmsg
    STA msg : LDA #3 : STA msgd
.rf_x
    RTS

\ ================================================================ physics
.step
    LDA #0 : STA broke : STA tipped
    LDA unst : BEQ st_nosweep
    DEC unst
    LDX sweep : JSR support
    LDX sweep : INX : TXA : AND #N-1 : STA sweep
.st_nosweep
    LDA thump : BEQ st_still
    DEC thump
    LDX thump : JSR shake
.st_still
    LDX #0
.st_l
    LDA est,X : CMP #LOOSE : BNE st_n
    STX ci
    JSR body
    LDX ci
.st_n
    INX : CPX #NB : BNE st_l
    RTS

\ Does anything hold up resting block X? If only one side is held it tips.
.support
    LDA est,X : CMP #REST : BNE rf_x
    LDA eslip,X : BMI rf_x
    LDY bB,X : INY : CPY #GROUND : BCS rf_x
    STY tmp
    LDA #0 : STA fl : STA fr
    LDY #N-1
.su_l
    LDA bT,Y : CMP tmp : BNE su_n
    LDA bR,X : CMP bL,Y : BCC su_n
    LDA bR,Y : CMP bL,X : BCC su_n
    LDA exi,X : CMP bL,Y : BCC su_notl
    INC fl
.su_notl
    LDA bR,Y : CMP exi,X : BCC su_n
    INC fr
.su_n
    DEY : BPL su_l
    LDA fl : BEQ su_nol
    LDA fr : BNE su_x
    LDA #96 : LDY #0 : STA wvl : STY wvh : LDA #5 : BNE su_go
.su_nol
    LDA fr : BEQ su_none
    LDA #LO(-96) : LDY #HI(-96) : STA wvl : STY wvh : LDA #LO(-5) : BNE su_go
.su_none
    LDA #0 : STA wvl : STA wvh
.su_go
    STA wspin
    LDA #0 : STA vlo : STA vhi
    JMP wake
.su_x
    RTS

\ The ground shakes under block X after a charged melon lands
.shake
    LDA est,X : CMP #REST : BNE su_x
    LDA ekind,X : CMP #SOLID : BEQ su_x
    LDA bB,X : CLC : ADC #1 : CMP ths : BNE su_x
    LDA #5 : STA wspin
    LDA #64 : STA wvl : LDA #0 : STA wvh
    LDA exi,X : SEC : SBC thx : BCS sk_right
    EOR #&FF : ADC #1 : PHA
    LDA #LO(-5) : STA wspin
    LDA #LO(-64) : STA wvl : LDA #HI(-64) : STA wvh
    PLA
.sk_right
    CMP thr : BEQ sk_in : BCS su_x
.sk_in
    LDA ekind,X : CMP #JAR : BCS sk_wake
    LDA wspin : PHA : LDA wvl : PHA : LDA wvh : PHA
    JSR crush
    PLA : STA wvh : PLA : STA wvl : PLA : STA wspin
    LDA est,X : BEQ su_x
.sk_wake
    LDA kickl : STA vlo : LDA kickh : STA vhi
\ Set block X loose with velocity wv, vertical vlo/vhi, spin wspin
.wake
    LDA #32 : STA unst
    LDA #0 : STA eslip,X
    INC etum,X
    LDA etum,X : CMP #6 : BNE wk_ok
    JMP smash
.wk_ok
    LDA wvl : STA evxf,X : LDA wvh : STA evxi,X
    LDA vlo : STA evyf,X : LDA vhi : STA evyi,X
    LDA wspin : STA espin,X
    LDA #200 : STA elife,X
    LDA #0 : STA exf,X : STA eyf,X
    LDA #LOOSE : STA est,X
    JSR sfx_knock
    JMP uncover

\ Add points: Y hundreds and A tens and units, both BCD; twice over on medium, three times on hard. Keeps X
.addscore
    STA as_v+1 : PHX
    LDX skill
    SED
.as_l
    CLC
    LDA score
.as_v
    ADC #0 : STA score
    TYA : ADC score+1 : STA score+1
    LDA score+2 : ADC #0 : STA score+2
    DEX : BPL as_l
    CLD
    LDA #3 : STA scored
    PLX
    RTS

\ Entity X is no more
.smash
    LDA #32 : STA unst
    LDA est,X : PHA
    LDA #GONE : STA est,X
    LDA ekind,X : BEQ sm_quiet
    CMP #SEED : BEQ sm_quiet
    CMP #JAR : BNE sm_block
    DEC jars
    LDA #3 : STA hudd
    PHY                                 \ 100 for the first jar with this fruit, 200 for the second...
    INC shotjars : LDY shotjars : LDA #0 : JSR addscore
    PLY
    JSR sfx_glass
    LDA #1 : JMP sm_bits
.sm_block
    JSR sfx_break
    PHY : LDY #0 : LDA #&10 : JSR addscore : PLY
    LDA #3
.sm_bits
    STA dc
    JSR burst
.sm_quiet
    PLA : CMP #REST : BNE sm_x
    JMP uncover
.sm_x
    RTS

\ Take resting block X's box out of the world and its picture off the screen
.uncover
    JSR getbox
    JSR nobox
    JMP region
.showbox
    JSR getbox
    JMP region
.getbox
    LDA bL,X : STA rl : LDA bR,X : STA rr
    LDA bT,X : STA rt : LDA bB,X : STA rb
    RTS
.nobox
    LDA #255 : STA bL,X : STA bT,X
    LDA #0 : STA bR,X : STA bB,X
    RTS

.damage
    DEC ehp,X : BNE dm_x
    JMP smash
.dm_x
    RTS

\ Crack block X and show it
.nick
    JSR crush
    LDX bk
    LDA est,X : BEQ cs_x
    JMP showbox

\ Crack block X, from another block. No more than two may break in a step.
.crush
    STX bk
    LDA est,X : CMP #REST : BNE cs_x
    LDA ehp,X : CMP #1 : BNE cs_do
    LDA broke : CMP #MAXBROKE : BCS cs_x
.cs_do
    JSR damage
    LDX bk
    LDA est,X : BNE cs_x
    INC broke
.cs_x
    RTS

\ Which shape is entity X showing?
.shape
    LDY ekind,X
    LDA kbase,Y : BPL sh_thing
    LDY fruit : LDA fshape,Y
    CPY #BANANA : BNE sh_fruit
    LDA est : LSR A : BEQ sh_still      \ in the sling
    LDA touched : BNE sh_still
    LDA elife : LSR A : LSR A : AND #3 : BEQ sh_still
    CLC : ADC #18 : BNE sh_fruit        \ spinning: shapes 19 to 21
.sh_still
    LDA #15
.sh_fruit
    STA sbase : STA sh
    RTS
.sh_thing
IF XMAS
    CMP #13 : BNE sh_notbell            \ every other thing to hit is a bell, not a pie
    TXA : LSR A : LDA #13 : BCC sh_notbell
    LDA #22 : BNE sh_fruit
.sh_notbell
ENDIF
    STA sbase
    LDA eang,X : LSR A : LSR A : LSR A : LSR A : LSR A
    AND kand,Y : CLC : ADC sbase : STA sh
    RTS
.kbase  EQUB 255, 0, 8, 13, 17, 0, 18
.fshape EQUB 12, 14, 15, 16
.kand   EQUB 0, 7, 3, 0, 0, 0, 0

.kreW   EQUB 0, 8, 4, 4         \ half sizes at rest
.kreH   EQUB 0, 4, 8, 5
.kturn  EQUB 0, 4, 2, 0

.cbox
    LDX ci
    LDA exi,X : SEC : SBC hw : STA cl
    LDA exi,X : CLC : ADC hw : SEC : SBC #1 : STA cr
    LDA eyi,X : SEC : SBC hh : STA ct
    LDA eyi,X : CLC : ADC hh : SEC : SBC #1 : STA cb
    RTS

\ v = v - v/4 and v = v/2 and v = -v/4 and v = -v/2 for a velocity
MACRO QUARTER lo, hi                    \ vhi:A = quarter of it, rounded down
    LDA hi,X : STA vhi : LDA lo,X
    LSR vhi : ROR A : LSR vhi : ROR A
    PHA : LDA vhi
    CMP #32 : BCC P%+4 : ORA #&C0
    STA vhi : PLA
ENDMACRO
MACRO LESSQUARTER lo, hi
    QUARTER lo, hi
    STA vlo
    LDA lo,X : SEC : SBC vlo : STA lo,X
    LDA hi,X : SBC vhi : STA hi,X
ENDMACRO
MACRO MINUSQUARTER lo, hi
    QUARTER lo, hi
    STA vlo
    LDA #0 : SEC : SBC vlo : STA lo,X
    LDA #0 : SBC vhi : STA hi,X
ENDMACRO
MACRO HALF lo, hi
    LDA hi,X : CMP #&80 : ROR A : STA hi,X
    ROR lo,X
ENDMACRO
MACRO NEGATE lo, hi
    LDA #0 : SEC : SBC lo,X : STA lo,X
    LDA #0 : SBC hi,X : STA hi,X
ENDMACRO

.bd_end
    JMP smash
\ The fruit has come to the edge of the world, and that is the end of it, unless it is a banana at the far side from the
\ sling. That one flies on out of sight and comes back. If it has touched something, or is about to land out there,
\ it stops at the edge instead and is drawn back from that. A = the edge
.offedge
    TAY
    LDA fruit : CMP #BANANA : BNE oe_end
    LDA flip : BNE oe_flip
    CPY #147 : BEQ oe_far
.oe_end
    JMP bd_end
.oe_flip
    CPY #12 : BEQ oe_far
    LDA exi : CMP #200 : BCC oe_end     \ (less than nothing, so really off to the left)
    LDY #12
.oe_far
    LDA touched : BNE oe_stop
    LDA eyi : CMP #LOW : BCC oe_x
.oe_stop
    STY exi
    STZ exf : STZ touched : STZ evxf : STZ evxi
.oe_x
    JMP bd_inside
\ Move body ci one step
.body
    DEC elife,X : BEQ bd_end
    LDA eyi,X : STA oldy
    CLC : LDA evyf,X : ADC #20 : STA evyf,X : BCC bd_g : INC evyi,X
.bd_g
    CPX #0 : BNE bd_go : JMP special    \ (comes back to bd_go)
.bd_go
    CLC : LDA exf,X : ADC evxf,X : STA exf,X
    LDA exi,X : ADC evxi,X : STA exi,X
    CLC : LDA eyf,X : ADC evyf,X : STA eyf,X
    LDA eyi,X : ADC evyi,X : STA eyi,X
    CLC : LDA eang,X : ADC espin,X : STA eang,X
    JSR shape
    \ lined up: stop turning
    CMP sbase : BNE bd_turn
    LDA espin,X : CMP #8 : BEQ bd_stop : CMP #LO(-8) : BNE bd_turn
.bd_stop
    LDA #0 : STA espin,X
.bd_turn
    \ the edges of the world
    LDA exi,X : CMP #12 : BCC bd_left
    CMP #148 : BCC bd_inside
    LDA #147 : BNE bd_edge
.bd_left
    LDA #12
.bd_edge
    CPX #0 : BNE P%+5 : JMP offedge
    STA exi,X : LDA #0 : STA exf,X
    HALF evxf, evxi
    NEGATE evxf, evxi
.bd_inside
    LDA eyi,X : CMP #18 : BCS bd_nottop
    LDA #18 : STA eyi,X
    LDA #0 : STA eyf,X : STA evyf,X : STA evyi,X
.bd_nottop
    LDY sh
    LDA dimW,Y : STA hw
    LDA dimH,Y : STA hh
    LDA #0 : STA fl : STA fr
    LDA #255 : STA surf : STA land
    LDA eyi,X : CLC : ADC hh : CMP #GROUND+1 : BCC bd_air
    INC fl : INC fr
    LDA #GROUND : STA surf
.bd_air
    JSR cbox
    LDY #N
.bd_next
    DEY : BMI bd_met
    LDA cr : CMP bL,Y : BCC bd_next
    LDA bR,Y : CMP cl : BCC bd_next
    LDA cb : CMP bT,Y : BCC bd_next
    LDA bB,Y : CMP ct : BCC bd_next
    JSR meet
    LDY oi
    JMP bd_next
.bd_met
    LDX ci : BNE bd_notfr
    LDA surf : CMP #255 : BEQ bd_noland
    INC touched
.bd_noland
    LDA fruit : CMP #POM : BNE bd_notfr
    LDA touched : BNE bd_burst
    LDA chg : BEQ bd_notfr              \ charged: it bursts by itself on the way down
    LDA elife : CMP #238 : BCS bd_notfr
    LDA evyf : CMP fusel : LDA evyi : SBC fuseh
    BVC P%+4 : EOR #&80
    BMI bd_notfr
.bd_burst
    JMP seeds
.bd_notfr
    LDA surf : CMP #255 : BNE bd_down
    RTS
.bd_down
    LDA fl : BEQ bd_notl
    LDA fr : BEQ bd_pivr
    JMP landing
.bd_pivr                                \ held on its left: tip right
    LESSQUARTER evyf, evyi
    LDA #5 : STA espin,X
    LDA evxf,X : CMP #96 : LDA evxi,X : SBC #0
    BVC P%+4 : EOR #&80
    BPL bd_x
    CLC : LDA evxf,X : ADC #24 : STA evxf,X : BCC bd_x : INC evxi,X
.bd_x
    RTS
.bd_notl
    LESSQUARTER evyf, evyi
    LDA #LO(-5) : STA espin,X
    LDA evxf,X : CMP #LO(-96) : LDA evxi,X : SBC #HI(-96)
    BVC P%+4 : EOR #&80
    BMI bd_x
    SEC : LDA evxf,X : SBC #24 : STA evxf,X : BCS bd_x : DEC evxi,X
    RTS

\ |velocity| of entity X into vlo, vhi
.absvx
    LDA evxf,X : STA vlo : LDA evxi,X : STA vhi
.absv
    BPL av_x
    LDA #0 : SEC : SBC vlo : STA vlo
    LDA #0 : SBC vhi : STA vhi
.av_x
    RTS
.absvy
    LDA evyf,X : STA vlo : LDA evyi,X : STA vhi
    JMP absv

\ Body ci overlaps resting block Y
.meet
    STY oi
    LDX ci
    LDA ekind,Y : CMP #JAR : BNE me_notjar
    JSR absvy : LDA vhi : BNE me_squash
    JSR absvx : LDA vhi : BNE me_squash
    LDA vlo : BPL me_notjar
.me_squash
    LDX oi : JSR smash
    LDX ci : BNE me_slowed
    LDA fruit : CMP #BANANA : BEQ me_flies  \ it flies on through a jar
    INC touched
.me_slowed
    HALF evxf, evxi
.me_flies
    RTS
.me_notjar
    LDX ci : BNE me_notsp
    INC touched
.me_notsp
    LDY oi
    LDA #0 : STA mid
    LDA ekind,Y : CMP #SOLID : BNE me_block
    LDA exi,X : CMP bL,Y : BCC me_block
    LDA bR,Y : CMP exi,X : BCC me_block
    INC mid
.me_block
    LDA evyi,X : BMI me_rising
    \ did it come from above?
    LDA bT,Y : CLC : ADC #4 : STA tmp
    LDA oldy : CLC : ADC hh : CMP tmp : BEQ me_onto : BCS me_low
.me_onto
    LDA exi,X : CMP bL,Y : BCC me_nofl
    INC fl
.me_nofl
    LDA bR,Y : CMP exi,X : BCC me_nofr
    INC fr
.me_nofr
    LDA bT,Y : CMP surf : BCS me_x
    STA surf : STY land
    LDA ekind,Y : CMP #SOLID : BNE me_x
    LDA #255 : STA land                 \ a ledge is ground
.me_x
    RTS
.me_low
    LDA mid : BEQ me_side
    LDA bT,Y : CMP oldy : BCS me_onto
    RTS
.me_rising
    LDA oldy : SEC : SBC hh : CLC : ADC #4 : STA tmp
    LDA bB,Y : CMP tmp : BCS me_side
    SEC : ADC hh : STA eyi,X            \ just under it: bottom + 1 + hh
    LDA #0 : STA eyf,X
    MINUSQUARTER evyf, evyi
    JMP cbox
.me_side
    LDA mid : BNE me_x
    JSR side
    JMP cbox

\ The pomegranate splits on its first knock into four seeds
.seeds
    LDA evxi : CMP #&80 : ROR A : STA vhi
    LDA evxf : ROR A : STA vlo
    LDA chg : LSR A : LSR A : CLC : ADC #3 : TAY    \ four, or more if charged
.sd_seed
    LDA #SEED : STA ekind+N,Y
    LDA #LOOSE : STA est+N,Y
    LDA exf : STA exf+N,Y : LDA exi : STA exi+N,Y
    LDA eyf : STA eyf+N,Y : LDA eyi : SEC : SBC #4 : STA eyi+N,Y
    CLC : LDA vlo : ADC sdXL,Y : STA evxf+N,Y : LDA vhi : ADC sdXH,Y : STA evxi+N,Y
    LDA sdYL,Y : STA evyf+N,Y : LDA sdYH,Y : STA evyi+N,Y
    LDA #0 : STA eang+N,Y : STA espin+N,Y : STA eslip+N,Y
    LDA #120 : STA elife+N,Y
    DEY : BPL sd_seed
    JSR sfx_burst
    LDX #0
    JMP smash

.side
    LDA #0 : STA right : STA heavy
    LDA exi,X : CMP exi,Y : ROL right   \ 1 if we are to its right
    LDA ekind,X : CMP #PLANK : BEQ P%+5 : JMP sd_upright
    JSR shape                           \ (redrawing another block may have changed it)
    LDY oi
    AND #3 : BEQ sd_boxy
    \ The box round a tilted plank has two empty corners. Is block Y in one of them?
    ASL A : ASL A : ASL A : STA tmp
    LDA right : BEQ sd_leftof
    LDA exi,X : SEC : SBC bR,Y : JMP sd_rel
.sd_leftof
    LDA bL,Y : SEC : SBC exi,X
.sd_rel
    BCS P%+4 : LDA #0                   \ pixels from our middle to its edge, 0-7
    CMP #8 : BCC P%+4 : LDA #7
    ORA tmp : TAY
    LDA slope-8,Y : STA tmp             \ lines the plank rises or drops in that distance
    LDY oi
    LDA sh : CMP #5 : LDA #0 : ROL A
    CMP right : BEQ sd_low
    LDA eyi,X : CLC : ADC #5 : STA tmp2 \ our raised end is over it
    LDA bT,Y : CLC : ADC tmp
    CMP tmp2 : BEQ sd_boxy : BCC sd_boxy
    RTS
.sd_low                                 \ our low end is under it
    LDA eyi,X : CLC : ADC tmp : STA tmp2
    LDA bB,Y : CLC : ADC #5
    CMP tmp2 : BCS sd_boxy
.sd_missed
    RTS
.sd_boxy
    LDA ekind,Y : CMP #SOLID : BNE P%+5 : JMP sd_upright
    \ Is our top turning towards it? Then hit it as hard as the top is moving
    LDA espin,X : BNE P%+5 : JMP sd_upright
    ASL A : LDA #0 : ROL A : CMP right : BEQ P%+5 : JMP sd_upright
    LDA evxf,X : STA wvl : LDA evxi,X : STA wvh
    LDA right : BEQ sd_tip
    LDA #0 : SEC : SBC wvl : STA wvl
    LDA #0 : SBC wvh : STA wvh
.sd_tip
    LDA espin,X : BPL P%+7 : EOR #&FF : CLC : ADC #1
    TAY
    LDA wvl : CLC : ADC tipv,Y : STA wvl : BCC P%+4 : INC wvh
    LDY oi
    LDA wvh : BPL P%+5 : JMP sd_upright : BNE sd_tipcrack
    LDA wvl : CMP #TIPPED : BCS P%+5 : JMP sd_upright
.sd_tipcrack                            \ one a step, to spread the redrawing: the next step will do
    LDA tipped : BNE sd_missed
    INC tipped
    LDA wvh : BEQ sd_tipped             \ (TIPCRACK is 256)
    LDA ekind,Y : CMP #JAR : BCS sd_tipped
    LDA wvl : PHA : LDA wvh : PHA
    TYA : TAX : JSR crush
    PLA : STA wvh : PLA : STA wvl
.sd_tipped
    LDX ci
    HALF evxf, evxi
    HALF evxf, evxi
    LDX oi
    LDA est,X : CMP #REST : BEQ P%+5 : JMP sd_missed
    LSR wvh : ROR wvl                   \ half of it goes to a crate or a jar
    LDA ekind,X : CMP #PLANK : BNE sd_share
    LDA wvh : STA vhi : LDA wvl         \ five eighths to a plank
    LSR vhi : ROR A : LSR vhi : ROR A : STA vlo
    LDA wvl : CLC : ADC vlo : STA wvl
    LDA wvh : ADC vhi : STA wvh
.sd_share
    LDA right : STA wspin : BEQ sd_go
    LDA #0 : SEC : SBC wvl : STA wvl
    LDA #0 : SBC wvh : STA wvh
.sd_go
    JMP sd_wake
.sd_upright
    LDX ci
    LDA evxi,X : ASL A : LDA #0 : ROL A : STA wspin     \ 1 if moving left
    EOR right : EOR #1 : STA toward     \ closing if both or neither
    BEQ sd_push
    LDY oi
    LDA ekind,Y : CMP #SOLID : BEQ sd_push
    LDA ekind,X : CMP #SEED : BNE sd_notseed
    \ a seed can crack a block, but not shift it
    JSR absvx
    LDA vhi : BNE sd_nick
    LDA vlo : CMP #SEEDSIDE : BCC sd_push
.sd_nick
    LDX oi : LDA ekind,X : CMP #JAR : BCS sd_push
    JSR nick
    JMP sd_push
.sd_notseed
    JSR absvx
    LDY #160
    LDX ci : BNE sd_t
    LDX fruit : LDY pushT,X : LDX ci
.sd_t
    STY tmp
    LDA vhi : BNE sd_hard
    LDA vlo : CMP tmp : BCS sd_hard
.sd_push
    LDX ci
    LDA right : BEQ sd_left
    INC exi,X : BNE sd_pushed
.sd_left
    DEC exi,X
.sd_pushed
    LDA toward : BEQ sd_x
    HALF evxf, evxi
    NEGATE evxf, evxi
.sd_x
    RTS
.sd_hard
    LDX ci
    LDA evxf,X : STA wvl : LDA evxi,X : STA wvh
    CPX #0 : BEQ sd_byfruit
    \ a block flying into a block
    LDA vhi : BNE sd_shove
    LDA vlo : CMP #SHOVE : BCC sd_nodam
.sd_shove
    LDY oi
    LDA ekind,X : CMP #JAR : BCS sd_nodam
    LDA ekind,Y : CMP #JAR : BCS sd_nodam
    TYA : TAX
    JSR crush
    LDX ci
    JMP sd_nodam
.sd_byfruit
    LDA wspin : PHA
    LDA vlo : STA pvl : LDA vhi : STA pvh       \ (smash and wake use vlo)
    LDY fruit : CPY #MELON : BNE sd_light
    INC heavy
.sd_light
    LDA pvl : CMP sdckL,Y : LDA pvh : SBC sdckH,Y : BCC sd_hit
    LDX oi : JSR damage
    LDY fruit
    LDA pvl : CMP sdsmL,Y : LDA pvh : SBC sdsmH,Y : BCC sd_hit
    LDX oi : LDA est,X : BEQ sd_hit
    JSR damage
.sd_hit
    PLA : STA wspin
    LDX ci
    LDA evxf,X : STA wvl : LDA evxi,X : STA wvh
.sd_nodam
    LDA heavy : BEQ sd_halve
    \ the melon keeps seven eighths
    LDA wvh : STA vhi : LDA wvl
    LSR vhi : ROR A : LSR vhi : ROR A : LSR vhi : ROR A : STA vlo
    LDA vhi : CMP #16 : BCC P%+4 : ORA #&E0
    STA vhi
    LDA wvl : SEC : SBC vlo : STA evxf,X
    LDA wvh : SBC vhi : STA evxi,X
    JMP sd_slowed
.sd_halve
    HALF evxf, evxi
    CPX #0 : BNE sd_slowed
    LDA fruit : BNE sd_slowed           \ (ORANGE is 0)
    LDA chg : BEQ sd_slowed             \ a springy orange comes back
    NEGATE evxf, evxi
.sd_slowed
    LDY oi
    LDA est,Y : CMP #REST : BEQ P%+5 : JMP sd_x
    LDA heavy : BNE sd_wake             \ the melon passes on all its speed
    CPX #0 : BNE sd_half
    LDA fruit : CMP #BANANA : BEQ sd_half
    \ orange or pomegranate: three quarters
    LDA wvh : STA vhi : LDA wvl
    LSR vhi : ROR A : LSR vhi : ROR A : STA vlo
    LDA vhi : CMP #32 : BCC P%+4 : ORA #&C0
    STA vhi
    LDA wvl : SEC : SBC vlo : STA wvl
    LDA wvh : SBC vhi : STA wvh
    JMP sd_wake
.sd_half
    LDA wvh : CMP #&80 : ROR wvh : ROR wvl
.sd_wake
    LDY #6
    LDA wspin : BEQ sd_cw
    LDY #LO(-6)
.sd_cw
    STY wspin
    LDA #LO(-64) : STA vlo : LDA #HI(-64) : STA vhi
    LDX oi
    JSR wake
    LDA ci : BNE sd_dry
    LDX oi : LDA eslip : STA eslip,X    \ banana skin rubs off
.sd_dry
    RTS

\ Body ci has come down on a surface at line surf (block land, or the ground)
.landing
    LDA surf : SEC : SBC hh : STA eyi,X
    LDA #0 : STA eyf,X
    LDA evyf,X : STA wvl : LDA evyi,X : STA wvh
    LDA ekind,X : CMP #SEED : BNE P%+5 : JMP ln_seed
    LDA wvh : BPL P%+5 : JMP ln_soft1
    LDX land : BPL P%+5 : JMP ln_nodam
    LDY ci : BNE ln_onblock
    \ the fruit
    LDY fruit
    LDA wvl : CMP dpckL,Y : LDA wvh : SBC dpckH,Y : BCS P%+5 : JMP ln_nodam
    JSR damage
    LDY fruit
    LDA wvl : CMP dpsmL,Y : LDA wvh : SBC dpsmH,Y : BCC ln_struck
    LDX land : LDA est,X : BEQ ln_struck
    JSR damage
    JMP ln_struck
.ln_onblock                             \ a block on a block: weight and speed decide
    LDA ekind,X : CMP #JAR : BCC P%+5 : JMP ln_nodam
    LDA ekind,Y : CMP #JAR : BCC P%+5 : JMP ln_nodam
    TAY
    LDA wvl : CMP crackL-1,Y : LDA wvh : SBC crackH-1,Y : BCS P%+5 : JMP ln_nodam
    LDA wvl : CMP smashL-1,Y : LDA wvh : SBC smashH-1,Y : BCC ln_once
    JSR crush
.ln_once
    LDX land : JSR crush
.ln_struck
    LDX land
    LDA est,X : BEQ ln_through
    JSR showbox                         \ to show the crack
    JMP ln_nodam
.ln_through                             \ crash on through
    LDX ci
    HALF evyf, evyi
    RTS
.ln_soft1
    JMP ln_soft
.ln_seed                                \ seeds are bouncy, and gone when they stop
    LDA wvh : BMI ln_gone : BNE ln_hop
    LDA wvl : CMP #160 : BCS ln_hop
.ln_gone
    JMP smash
.ln_hop
    LDA wvl : CMP #LO(SEEDDROP) : LDA wvh : SBC #HI(SEEDDROP) : BCC ln_bounce
    LDX land : BMI ln_bounce
    LDA ekind,X : CMP #JAR : BCS ln_bounce
    JSR nick
    LDX land : LDA est,X : BEQ ln_through
.ln_bounce
    LDX ci
    HALF evyf, evyi
    NEGATE evyf, evyi
    RTS
.ln_nodam
    LDX ci
    LDA ekind,X : BEQ ln_soft
    CMP #JAR : BNE ln_block
    LDA wvl : CMP #LO(384) : LDA wvh : SBC #HI(384) : BCC ln_soft
    JMP smash
.ln_block
    LDA wvl : CMP #LO(900) : LDA wvh : SBC #HI(900) : BCC ln_soft
    JSR damage
    LDX ci
    LDA est,X : BNE ln_soft
    RTS
.ln_soft
    LDX ci
    JSR shape                           \ (redrawing another block may have changed it)
    CPX #0 : BNE ln_plain
    LDA chg : BEQ ln_plain
    LDA wvh : BMI ln_plain
    LDY fruit : BEQ ln_spring           \ (ORANGE is 0)
    CPY #MELON : BNE ln_plain
    TAY : BEQ ln_plain                  \ a charged melon shakes the ground, once
    LDA land : BPL ln_plain
    LDA ths : BNE ln_plain
    LDA surf : STA ths : LDA exi : STA thx
    LDA #N : STA thump
    LDA #DUSTV : STA dust
    JSR sfx_break
    JMP ln_plain
.ln_spring                              \ a charged orange bounces
    TAY : BNE ln_boing
    LDA wvl : CMP #160 : BCC ln_plain
.ln_boing
    LDA wvl
    LSR wvh : ROR A : LSR wvh : ROR A : LSR wvh : ROR A : STA wvl
    LDA #0 : STA evyf : STA evyi
    LDY chg : LDA bounce,Y : TAY
.ln_bo
    SEC : LDA evyf : SBC wvl : STA evyf : LDA evyi : SBC wvh : STA evyi
    DEY : BNE ln_bo
    JMP sfx_knock
.ln_plain
    LDA eslip,X : BEQ ln_grip
    LDA evxi,X : BMI ln_slipl           \ sliding: slows gently
    SEC : LDA evxf,X : SBC #8 : STA evxf,X : BCS ln_slowed : DEC evxi,X : JMP ln_slowed
.ln_slipl
    CLC : LDA evxf,X : ADC #8 : STA evxf,X : BCC ln_slowed : INC evxi,X
    JMP ln_slowed
.ln_grip
    LESSQUARTER evxf, evxi
.ln_slowed
    \ hard enough to bounce?
    LDA wvh : BMI ln_rest
    LDY #LO(160) : LDA #HI(160) : STY tmp : STA tmp2
    CPX #0 : BEQ ln_cmp
    LDA sh : CMP sbase : BNE ln_cmp
    LDY #LO(320) : LDA #HI(320) : STY tmp : STA tmp2
.ln_cmp
    LDA wvl : CMP tmp : LDA wvh : SBC tmp2 : BCC ln_rest
    MINUSQUARTER evyf, evyi
.ln_x
    RTS
.ln_rest
    LDA #0 : STA evyf,X : STA evyi,X
    LDY #0                              \ Y = 1 if as good as still
    CLC : LDA evxf,X : ADC #32 : STA tmp : LDA evxi,X : ADC #0 : BNE ln_moving
    LDA tmp : CMP #64 : BCS ln_moving
    INY
.ln_moving
    CPX #0 : BNE ln_notfr
    TYA : BEQ ln_on
    JMP smash
.ln_on
    RTS
.ln_notfr
    LDA sh : SEC : SBC sbase : BNE ln_turn
    LDA eslip,X : BEQ ln_settle
    TYA : BEQ ln_on
.ln_settle
    JMP settle
.ln_turn
    LDY ekind,X
    AND kturn,Y : BEQ ln_back
    LDA #8 : STA espin,X
    JSR ln_swings : BNE ln_swung
    LDA evxf,X : CMP #SWING : LDA evxi,X : SBC #0
    BVC P%+4 : EOR #&80
    BPL ln_swung
    LDA #SWING : STA evxf,X : LDA #0 : STA evxi,X
.ln_swung
    RTS
.ln_back
    LDA #LO(-8) : STA espin,X
    JSR ln_swings : BNE ln_swung
    LDA evxf,X : CMP #LO(-SWING) : LDA evxi,X : SBC #HI(-SWING)
    BVC P%+4 : EOR #&80
    BMI ln_swung
    LDA #LO(-SWING) : STA evxf,X : LDA #HI(-SWING) : STA evxi,X
    RTS
\ A plank with a grip swings about its foot, so its middle moves too: Z set if X is one
.ln_swings
    LDA ekind,X : EOR #PLANK : ORA eslip,X
    RTS

\ Come to rest flat, if there is room
.settle
    LDA #0 : STA eang,X : STA espin,X : STA eyf,X
    LDY ekind,X
    LDA kreW,Y : STA hw : LDA kreH,Y : STA hh
    LDA #4 : STA tries
.se_try
    LDX ci
    LDA surf : SEC : SBC hh : STA eyi,X
    JSR cbox
    LDY #N
.se_next
    DEY : BMI se_fits
    LDA cr : CMP bL,Y : BCC se_next
    LDA bR,Y : CMP cl : BCC se_next
    LDA cb : CMP bT,Y : BCC se_next
    LDA bB,Y : CMP ct : BCC se_next
    LDA surf : SEC : SBC bT,Y : CMP #11 : BCS se_tall
    LDA bT,Y : STA surf
.se_again
    DEC tries : BNE se_try
    BEQ se_no
.se_tall
    LDA ekind,Y : CMP #SOLID : BNE se_no
    LDA exi,X : CMP exi,Y : BCS se_right    \ a wall: shuffle away from it
    DEC exi,X : JMP se_again
.se_right
    INC exi,X : JMP se_again
.se_no
    LDX ci
    JMP smash
.se_fits
    LDX ci
    LDA cl : STA bL,X : LDA cr : STA bR,X
    LDA ct : STA bT,X : LDA cb : STA bB,X
    LDA #REST : STA est,X
    LDA #32 : STA unst
    JSR getbox
    JSR regrect
    LDX ci
    JSR stamp
    JMP addboth

\ ================================================================ the clean picture
\ Turn pixel box rl-rr, rt-rb into screen address ra and size rw (bytes), rh
.regrect
    LDA rl : LSR A : TAY
    STA tmp
    LDA rr : LSR A : SEC : SBC tmp : CLC : ADC #1 : STA rw
    LDA rb : SEC : SBC rt : CLC : ADC #1 : STA rh
    LDX rt
    CLC
    LDA linelo,X : ADC mul8lo,Y : STA ra
    LDA linehi,X : ADC mul8hi,Y : STA ra+1
    RTS

\ Put the landscape back in a box, then any resting block that overlaps it,
\ and have both screens copy the result
.region
    JSR regrect
    LDY rw : LDA rg_entry,Y : STA rg_r+1 : STA rg_w+1
    BANK 7
    JSR rg_start
.rg_r
    BNE rg_r                            \ (patched: into the column code; Z is always clear)
FOR c, 8, 0, -1
    LDY #c*8 : LDA (scr),Y : STA gbuf,X : INX
NEXT
    JSR down : BNE rg_r
    BANK 4
    JSR rg_start
.rg_w
    BNE rg_w
FOR c, 8, 0, -1
    LDY #c*8 : LDA gbuf,X : STA (scr),Y : INX
NEXT
    JSR down : BNE rg_w
    \ byte columns reach a pixel further than the box
    LDA rl : AND #&FE : STA rl
    LDA rr : ORA #1 : STA rr
    LDX #N-1
.rg_blk
    LDA rr : CMP bL,X : BCC rg_nb
    LDA bR,X : CMP rl : BCC rg_nb
    LDA rb : CMP bT,X : BCC rg_nb
    LDA bB,X : CMP rt : BCC rg_nb
    STX ri
    JSR stamp
    LDX ri
.rg_nb
    DEX : BPL rg_blk
.addboth
    LDX #0 : JSR addrect
    LDX #1
\ List rectangle ra, rw, rh for buffer X
.addrect
    LDA rn,X : CMP #MAXRECT : BCS ar_full
    INC rn,X
    CPX #0 : BEQ ar_0
    ORA #MAXRECT
.ar_0
    TAY
    LDA ra : STA qlo,Y : LDA ra+1 : STA qhi,Y
    LDA rw : STA qw,Y : LDA rh : STA qh,Y
    RTS
.ar_full
    INC full,X
    RTS
.rg_start
    LDA ra : STA scr
    LDA ra+1 : CLC : ADC #&50 : STA scr+1
    LDX #0
    LDA rh : STA rows                   \ (leaves Z clear)
    RTS
.rg_entry
    EQUB 0
FOR w, 1, 9
    EQUB (9-w)*8
NEXT
\ scr down a line; Z set after the last of rows
.down
    INC scr
    LDA scr : AND #7 : BNE dw_1
    JSR nextrow
.dw_1
    DEC rows
    RTS

\ Draw resting entity X into the clean picture
.stamp
    LDA ekind,X : CMP #SOLID : BNE P%+5 : JMP sp_no    \ ledges are part of the landscape
    STX stx
    JSR shape
    ASL A : STA img
    LDA exi,X : LDY img : SEC : SBC imgHW,Y
    LSR A : STA col
    TYA : ADC #0 : STA img : TAY
    LDA eyi,X : SEC : SBC imgHH,Y : TAX
    LDY col : CLC
    LDA linelo,X : ADC mul8lo,Y : STA scr
    LDA linehi,X : ADC mul8hi,Y : CLC : ADC #&50 : STA scr+1
    LDY img
    LDA restP,Y : CLC : ADC #HI(rest) : STA sp_a+2 : STA sp_b+2
    LDA imgH,Y : STA rows
    LDA imgW,Y : STA rw_s
    LDA restO,Y : TAX
.st_bank
    BANK 4
.sp_row
    LDY rw_s : DEY                      \ rows are stored right to left
    TYA : ASL A : ASL A : ASL A : TAY
.sp_a
    LDA rest,X : BEQ sp_skip
    STX tmp : TAX : LDA mask,X : LDX tmp
    AND (scr),Y
.sp_b
    ORA rest,X : STA (scr),Y
.sp_skip
    INX
    TYA : SEC : SBC #8 : TAY : BCS sp_a
    JSR down : BNE sp_row
    \ a cracked block shows it
    LDX stx
    LDA ehp,X : CMP #1 : BNE sp_x
    LDA ekind,X : CMP #JAR : BCS sp_x
    LDY #7
.sp_crack
    STY rows
    LDX stx
    LDA eyi,X : CLC : ADC ckY,Y : STA tmp
    LDA exi,X : CLC : ADC ckX,Y
    LDY #&AA
    LSR A : BCC sp_even
    LDY #&55
.sp_even
    STY dotmask
    TAY : LDX tmp
    CLC
    LDA linelo,X : ADC mul8lo,Y : STA scr
    LDA linehi,X : ADC mul8hi,Y : CLC : ADC #&50 : STA scr+1
    LDY #0
    LDA colb+8 : AND dotmask : STA tmp
    LDA (scr),Y : ORA dotmask : EOR dotmask : ORA tmp : STA (scr),Y
    LDY rows : DEY : BPL sp_crack
.sp_x
.sp_no
    RTS
.rw_s   EQUB 0
.baskd  EQUB 0                          \ like hudd, for the basket
.thump  EQUB 0                          \ blocks still to feel the ground shake
.dust   EQUB 0                          \ how far the dust of a slam has gone
.thx    EQUB 0                          \ where from
.ths    EQUB 0                          \ and on what level
.thr    EQUB 0                          \ how far
.kickl  EQUB 0
.kickh  EQUB 0
.pull   EQUB 0                          \ the special's push on the fruit, down and across
.curl   EQUB 0
.fusel  EQUB 0
.fuseh  EQUB 0
.place  EQUB 0
.ncords EQUB 0
.cordx  EQUB 0, 0, 0, 0, 0              \ from 1
.cordy  EQUB 0, 0, 0, 0, 0
.cordz  EQUB 0, 0, 0, 0, 0

\ ================================================================ erase and draw
.erase_all
    BANK 4
    LDX buf
    LDA full,X : BEQ er_list
    LDA #0 : STA full,X : STA rn,X
    LDA #&80 : LDY #&30 : JMP copypic   \ the whole playfield
.er_list
    LDA rn,X : BNE P%+5 : JMP er_done
    STA tmp
    LDA #0 : STA rn,X
    CPX #0 : BEQ er_b0
    LDA #MAXRECT
.er_b0
    TAX
.e_next
    STX e_savex+1
    LDA qlo,X : STA scr : STA bgp
    LDA qhi,X : STA scr+1 : CLC : ADC #&50 : STA bgp+1
    LDY qw,X
    LDA e_entry,Y : STA e_branch+1
    LDA qh,X : TAX
.e_row
.e_branch
    BNE e_row                           \ (patched: into the column code; X is never 0)
.e_base
FOR c, 8, 0, -1
    LDY #c*8 : LDA (bgp),Y : STA (scr),Y
NEXT
    DEX : BEQ e_savex
    INC bgp : INC scr
    LDA scr : AND #7 : BEQ e_cell : JMP e_row
.e_cell
    LDA scr : BNE e_same : INC scr+1    \ the INC wrapped past a page
.e_same
    CLC
    ADC #&78 : STA scr : STA bgp
    LDA scr+1 : ADC #2 : STA scr+1
    ADC #&50 : STA bgp+1
    TXA : JMP e_row                     \ (Z clear for the patched branch)
.e_savex
    LDX #0
    INX
    DEC tmp : BEQ er_done
    JMP e_next
.er_done
    RTS
.e_entry
    EQUB 0
FOR w, 1, 9
    EQUB (9-w)*6
NEXT

.draw_all
    LDX #NB-1
.da_l
    LDA est,X : CMP #LOOSE : BNE da_n
    STX ci
    JSR drawent
    LDX ci
.da_n
    DEX : BPL da_l
    JSR drawparts
    LDA dust : BEQ P%+5 : JSR dusty
    LDA state : BNE da_x
    JSR drawaim
.da_x
    RTS

\ Compiled sprite for entity X where it stands
.drawent
    LDA exi,X : SEC : SBC #5 : CMP #150 : BCS da_x        \ (a banana can be out of sight)
    JSR shape
    ASL A : TAY
    LDA exi,X : SEC : SBC imgHW,Y
    LSR A : STA col
    TYA : ADC #0 : STA img : TAY
    LDA eyi,X : SEC : SBC imgHH,Y : TAX
    LDY col : CLC
    LDA linelo,X : ADC mul8lo,Y : STA scr : STA ra
    LDA linehi,X : ADC mul8hi,Y : STA scr+1 : STA ra+1
    LDY img
    LDA imgW,Y : STA rw : LDA imgH,Y : STA rh
    LDX buf : JSR addrect
    LDY img
    LDA imgCB,Y : STA &F4 : STA ROMSEL
    LDA imgCL,Y : STA de_call+1
    LDA imgCH,Y : STA de_call+2
.de_call
    JMP &8000

\ One pixel, two lines tall, at dx, dy in colour dc on the buffer being drawn
.dot
    JSR dotaddr : BCS dt_x
    LDX buf : JSR addrect
    LDA ra : STA scr : LDA ra+1 : STA scr+1
.dotplot
    LDX dc : LDA colb,X : AND dotmask : STA tmp
    LDA #2 : STA rows
.dt_l
    LDY #0
    LDA (scr),Y : ORA dotmask : EOR dotmask : ORA tmp : STA (scr),Y
    JSR down : BNE dt_l
.dt_x
    RTS
.dotmask EQUB 0
.dotaddr                                \ C set if off the playfield
    LDA dy : CMP #198 : BCS dt_x
    LDA dx : CMP #160 : BCS dt_x
    LDA #&AA : STA dotmask
    LDA dx : LSR A : TAY : BCC dt_even
    LSR dotmask                         \ &55
.dt_even
    LDX dy : CLC
    LDA linelo,X : ADC mul8lo,Y : STA ra
    LDA linehi,X : ADC mul8hi,Y : STA ra+1
    LDA #1 : STA rw : LDA #2 : STA rh
    CLC
    RTS

\ ================================================================ trail
\ A dot every six steps until the fruit first touches something. The last
\ shot's dots go one by one as the new ones arrive.
.trail
    LDA est : CMP #LOOSE : BNE tr_flown
    LDA touched : BNE tr_flown
    DEC tcount : BNE tr_x
    LDA #6 : STA tcount
    LDA tn : CMP #MAXTR : BCS tr_x
    JSR tr_clear
    LDX tn
    LDA exi : STA trx,X : STA dx
    LDA eyi : STA try,X : STA dy
    INC tn
    LDA #7 : STA dc
    JSR dotaddr : BCS tr_x
    BANK 4
    LDA ra : STA scr : LDA ra+1 : CLC : ADC #&50 : STA scr+1
    JSR dotplot
    JMP addboth
.tr_flown
    \ old dots beyond the end of the new trail
    LDA state : CMP #1 : BNE tr_x
    LDA told : CMP tn : BEQ tr_x : BCC tr_x
    DEC told
    LDX told : JSR tr_wipe
.tr_x
    RTS
.tr_clear                               \ old dot number tn, if there is one
    LDX tn : CPX told : BCS tr_x
.tr_wipe
    LDA trx,X : STA rl : STA rr
    LDA try,X : CMP #198 : BCS tr_x
    STA rt : TAY : INY : STY rb
    JMP region

\ ================================================================ splinters
.burst                                  \ four bits, colour dc, from entity X
    TXA : PHA
    LDA exi,X : STA tmp : LDA eyi,X : STA tmp2
    LDY #3
.bu_l
    LDX pnext
    LDA tmp : STA paxi,X : LDA tmp2 : STA payi,X
    LDA #0 : STA paxf,X : STA payf,X
    LDA bu_vxl,Y : STA pavxl,X : LDA bu_vxh,Y : STA pavxh,X
    LDA bu_vyl,Y : STA pavyl,X : LDA bu_vyh,Y : STA pavyh,X
    LDA dc : STA pacol,X
    LDA #40 : STA palife,X
    INX : TXA : AND #NPART-1 : STA pnext
    DEY : BPL bu_l
    PLA : TAX
    RTS
.bu_vxl EQUB LO(-230), LO(-90), LO(110), LO(210)
.bu_vxh EQUB HI(-230), HI(-90), 0, 0
.bu_vyl EQUB LO(-300), LO(-520), LO(-460), LO(-250)
.bu_vyh EQUB HI(-300), HI(-520), HI(-460), HI(-250)
.particles
    LDX #NPART-1
.pt_l
    LDA palife,X : BEQ pt_n
    DEC palife,X
    CLC : LDA pavyl,X : ADC #20 : STA pavyl,X : BCC pt_g : INC pavyh,X
.pt_g
    CLC : LDA paxf,X : ADC pavxl,X : STA paxf,X : LDA paxi,X : ADC pavxh,X : STA paxi,X
    CLC : LDA payf,X : ADC pavyl,X : STA payf,X : LDA payi,X : ADC pavyh,X : STA payi,X
.pt_n
    DEX : BPL pt_l
    LDA dust : BEQ pt_nodust
    CLC : ADC #DUSTV : STA dust
    SBC #4*DUSTGAP-1 : BCC pt_nodust    \ (C clear, so that is 4*DUSTGAP)
    CMP thr : BCC pt_nodust
    STZ dust                            \ the last puff has been as far as the shake goes
.pt_nodust
    RTS
.drawparts
    LDX #NPART-1
.dp_l
    LDA palife,X : BEQ dp_n
    LDA paxi,X : STA dx : LDA payi,X : STA dy
    LDA pacol,X : STA dc
    STX ci : JSR dot : LDX ci
.dp_n
    DEX : BPL dp_l
    RTS

\ ================================================================ sound
\ One tone and one noise voice, stepped 50 times a second
.sfx_fire
    LDA #LO(500) : STA sper : LDA #HI(500) : STA sper+1
    LDA #LO(-26) : LDY #HI(-26) : BNE sf_set
.sfx_glass                              \ glass: hiss plus a quick high fall
    LDA #14 : STA nvol : LDA #&E4 : JSR snd
    LDA #60 : STA sper : LDA #0 : STA sper+1
    LDA #5 : LDY #0
.sf_set
    STA sdel : STY sdel+1
    LDA #15 : STA svol
    LDA #1 : STA sdec
    RTS
.sfx_win
    LDA #LO(900) : STA sper : LDA #HI(900) : STA sper+1
    LDA #LO(-14) : STA sdel : LDA #HI(-14) : STA sdel+1
    LDA #60 : STA svol                  \ (volume is svol/4 here)
    LDA #0 : STA sdec
    RTS
.sfx_life
    JSR sfx_win
    LDA #LO(400) : STA sper : LDA #HI(400) : STA sper+1
    LDA #LO(-6) : STA sdel
    RTS
.sfx_lose
    JSR sfx_win
    LDA #LO(300) : STA sper : LDA #HI(300) : STA sper+1
    LDA #10 : STA sdel : STZ sdel+1
    RTS
.sfx_knock
    LDA nvol : CMP #8 : BCS sn_x
    LDA #8 : STA nvol : LDA #&E6 : BNE sn_put
.sfx_burst
.sfx_break
    LDA #15 : STA nvol : LDA #&E5
.sn_put
    JMP snd
.sound
    LDA nvol : BEQ so_n : DEC nvol
.so_n
    LDA nvol : EOR #15 : ORA mute : ORA #&F0 : JSR snd
    LDA svol : BEQ so_off
    DEC svol
    LDA sper : AND #15 : ORA #&80 : JSR snd
    LDA sper+1 : STA tmp : LDA sper
    ASL A : ROL tmp : ASL A : ROL tmp : ASL A : ROL tmp : ASL A : ROL tmp
    LDA tmp : AND #&3F : JSR snd
    CLC : LDA sper : ADC sdel : STA sper : LDA sper+1 : ADC sdel+1 : STA sper+1
.so_off
    LDA svol
    LDY sdec : BNE so_v : LSR A : LSR A
.so_v
    EOR #15 : ORA mute : ORA #&90
.snd                                    \ byte A to the sound chip; keeps X and Y
    PHA
    LDA #&FF : STA &FE43
    PLA : STA &FE4F
    LDA #0 : STA &FE40
    NOP : NOP : NOP : NOP : NOP : NOP
    LDA #8 : STA &FE40
.sn_x
    RTS

\ ================================================================ setting up a level
.level
    LDX #2
.lv_sc
    LDA score0,X : STA score,X : DEX : BPL lv_sc
    BANK 5
    JSR unpack
    LDX #NPART-1 : LDA #0
.lv_p
    STA palife,X : DEX : BPL lv_p
    STA unst : STA sweep : STA tn : STA told : STA state : STA rn : STA rn+1
    STA thump : STA chg : STA dust
    LDA levelno : CMP built : BEQ lv_same
    JSR fetch                           \ the picture, while the screen stays as it was
.lv_same
    JSR dark
    LDA levelno : CMP built : BEQ lv_built
    STA built : JSR paint
.lv_built
    \ the bare landscape from bank 7 to the hidden screen, and from there to the clean picture
    BANK 7
    LDA #&80 : LDY #&30 : JSR copypic
    BANK 4
    LDA #&30 : LDY #&80 : JSR copypic
    LDX #N-1
.lv_s
    LDA est,X : BEQ lv_ns
    LDA ekind,X : CMP #SOLID : BEQ lv_ns
    STX ri : JSR getbox : JSR regrect
    LDX ri : JSR stamp
    LDX buf : JSR addrect
    LDX ri
.lv_ns
    DEX : BNE lv_s
    LDA buf : EOR #1 : TAX              \ the other screen gets a copy of everything
    LDA #1 : STA full,X
    LDA #3 : STA baskd : STA scored
    LDA #2 : STA lit                    \ show it once one screen has it
    JSR nextfruit
    STZ thrown
    LDA levelno : CLC : ADC #12 : JSR setmsg
    LDA bonus : BEQ lv_nobon : JSR sfx_life
.lv_nobon
    LDA #50 : STA naming                \ the level's name first, for two seconds
    LDA vc : STA vlast                  \ (that took a while: don't try to catch up)
    RTS
.built  EQUB 255                        \ the level bank 7 has
\ Give the machine back to the MOS and run a program from the disc
.os_f4  EQUB 0
.os_acc EQUB 0
.os_irq EQUW 0
.os_ier EQUW 0
.again
    JSR quiet
    SEI
    LDA #8 : STA &FE00 : LDA #&30 : STA &FE01       \ show nothing until the other program picks its mode
    LDA #&0F : STA ACCCON               \ an empty screen, or the last one is seen being wiped
    LDA #&30 : STA scr+1 : LDY #0 : STY scr : TYA
.ag_l
    STA (scr),Y : INY : BNE ag_l
    INC scr+1 : BPL ag_l
    LDA os_acc : STA ACCCON
    LDA os_irq : STA &204 : LDA os_irq+1 : STA &205
    LDA #&7F : STA &FE4E : STA &FE6E
    LDA os_ier : ORA #&80 : STA &FE4E : LDA os_ier+1 : ORA #&80 : STA &FE6E
    LDA os_f4 : STA &F4 : STA ROMSEL
    CLI
    LDX #LO(l_run) : LDY #HI(l_run) : JMP OSCLI
IF XMAS
.l_run  EQUS "RUN GAME", 13
ELSE
.l_run  EQUS "RUN XMAS", 13
ENDIF
.frozen EQUB 0                          \ for tools/check.mjs: nothing in the scenery moves
.ctick  EQUB 1                          \ frames to the next change of colours
.cstep  EQUB 0
.stick  EQUB 50                         \ frames to the next move of the clock or a cloud
.minute EQUB 2
.hour   EQUB 10
.dpos   EQUB 0                          \ how far the cloud has gone
.ddir   EQUB 0
.lit    EQUB 0
.wantinfo EQUB 0                       \ 128 to go to the instructions first
.pkplace EQUB 255                       \ the picture that is in ANDY
.lives  EQUB 3
.thrown EQUB 0                          \ 1 once a fruit has gone, and then starting again costs a life
.bonus  EQUB 0                          \ frames left of telling about an extra life
.skill  EQUB 0                          \ 0 easy, 1 medium, 2 hard
.scored EQUB 0                          \ like hudd, for the score
.score  EQUB 0, 0, 0                    \ BCD, lowest first
.score0 EQUB 0, 0, 0                    \ and what it was when the level began
.shotjars EQUB 0                        \ jars smashed by this fruit

\ 16000 bytes from page A to page Y
.copypic
    STA cp_1+2 : STA cp_2+2 : STA cp_3+2 : STA cp_4+2
    STY cp_1+5 : STY cp_2+5 : STY cp_3+5 : STY cp_4+5
    LDX #62
.cp_page
    LDY #63
.cp_1
    LDA &8000,Y : STA &3000,Y
.cp_2
    LDA &8040,Y : STA &3040,Y
.cp_3
    LDA &8080,Y : STA &3080,Y
.cp_4
    LDA &80C0,Y : STA &30C0,Y
    DEY : BPL cp_1
    INC cp_1+2 : INC cp_2+2 : INC cp_3+2 : INC cp_4+2
    INC cp_1+5 : INC cp_2+5 : INC cp_3+5 : INC cp_4+5
    DEX : BNE cp_page
    LDA cp_1+2 : STA cp_h+2 : LDA cp_1+5 : STA cp_h+5
    LDY #127                            \ and half a page
.cp_h
    LDA &8000,Y : STA &3000,Y
    DEY : BPL cp_h
    RTS
.naming EQUB 0

\ ================================================================ moving scenery
\ Most of it is only colours changing: sails, lights, snow and the like are drawn in slots that show in turn.
\ The clock and a cloud are redrawn, every two seconds and only while the player is aiming.
.animate
    LDA lit : ORA frozen : BEQ P%+5 : JMP an_x
    DEC ctick : BNE an_slow
    LDX place
    LDA cyclo,X : STA src : LDA cychi,X : STA src+1
    LDA (src) : BEQ an_slow             \ frames between changes, changes, slots, then palette bytes
    STA ctick
    INC cstep
    LDY #1 : LDA cstep : CMP (src),Y : BCC an_step
    STZ cstep
.an_step
    LDY #2 : LDA (src),Y : STA tmp
    LDX cstep : LDA #3
.an_mul
    CPX #0 : BEQ an_go
    CLC : ADC tmp : DEX : BRA an_mul
.an_go
    TAY
.an_l
    LDA (src),Y : PHA : LSR A : LSR A : LSR A : LSR A : TAX : PLA : STA pals,X : INY
    DEC tmp : BNE an_l
.an_slow
    LDA state : ORA held : BNE an_x
    DEC stick : BNE an_x
    LDA #50 : STA stick
    LDX place
    LDA driftn,X : BMI P%+5 : JMP drift    \ (128: a clock)
    \ the clock: a tick is five minutes
    LDA #7 : JSR hands
    INC minute : LDA minute : CMP #12 : BNE an_hands
    STZ minute
    INC hour : LDA hour : CMP #12 : BNE an_hands
    STZ hour
.an_hands
    LDA #1 : JSR hands
    LDA #CLOCKX-7 : STA rl : LDA #CLOCKX+7 : STA rr
    LDA #CLOCKY-13 : STA rt : LDA #CLOCKY+14 : STA rb
    JMP region
.an_x
    RTS
\ Both hands in bank 7, in colour A
.hands
    STA dc
    BANK 7
    LDX hour : LDY #3 : JSR hand
    LDX minute : LDY #5
.hand
    STY tries
    LDA #CLOCKX : STA pxi : LDA #CLOCKY : STA pyi
    LDA #128 : STA pxf : STA pyf
.ha_l
    CLC : LDA pxf : ADC handXL,X : STA pxf : LDA pxi : ADC handXH,X : STA pxi : STA dx
    CLC : LDA pyf : ADC handYL,X : STA pyf : LDA pyi : ADC handYH,X : STA pyi : STA dy
    PHX
    JSR dotaddr
    LDA ra : STA scr : LDA ra+1 : CLC : ADC #&50 : STA scr+1
    JSR dotplot
    PLX
    DEC tries : BNE ha_l
    RTS
\ A cloud goes two pixels along, or back once it has gone far enough: four character rows of 17 bytes
.drift
    LDA driftn,X : BEQ an_x
    LDY ddir : BNE dr_left
    CMP dpos : BNE dr_right
    INC ddir : RTS
.dr_left
    LDA dpos : BNE dr_go
    STZ ddir : RTS
.dr_go
    DEC dpos
.dr_right
    LDA dpos : ASL A : ASL A : ASL A    \ (at most 31 steps)
    CLC : ADC driftl,X : STA scr : LDA drifth,X : ADC #0 : STA scr+1
    CLC : LDA scr : ADC #8 : STA src : LDA scr+1 : ADC #0 : STA src+1
    BANK 7
    LDX #4
.dr_row
    LDA ddir : BEQ dr_r
    LDY #0
.dr_l1
    LDA (src),Y : STA (scr),Y : INY : CPY #136 : BNE dr_l1
    BEQ dr_next
.dr_r
    LDY #136
.dr_r1
    DEY : LDA (scr),Y : STA (src),Y : TYA : BNE dr_r1
.dr_next
    CLC : LDA scr : ADC #LO(640) : STA scr : LDA scr+1 : ADC #HI(640) : STA scr+1
    CLC : LDA src : ADC #LO(640) : STA src : LDA src+1 : ADC #HI(640) : STA src+1
    DEX : BNE dr_row
    \ put the change on the clean picture and the screens, in three pieces
    LDX place
    LDA dpos : ASL A : CLC : ADC driftx,X : STA dx
    LDA driftt,X : STA dy
    LDA ddir : BNE dr_moved : INC dpos
.dr_moved
    LDA #3
.dr_piece
    PHA
    LDA dx : STA rl : CLC : ADC #11 : STA rr : INC A : STA dx
    LDA dy : STA rt : CLC : ADC #31 : STA rb
    JSR region
    PLA : DEC A : BNE dr_piece
    RTS

\ The play area's palette, which the interrupt gives to the video ULA. 1-7 as usual, 8 black, and 0 and 9-15 are the scenery's
.dark                                   \ nothing to be seen but the panel
    STZ view : STZ newview
.dark2                                  \ the play area black, whatever the view
    LDX #15
.dk_l
    TXA : ASL A : ASL A : ASL A : ASL A : ORA #7 : STA pals,X
    DEX : BPL dk_l
    LDA vc                              \ for the interrupt to pass it on
.vw_l
    CMP vc : BEQ vw_l
    RTS
.bright
    BANK 5
    LDA place : ASL A : ASL A : ASL A : TAY
    LDX #0
    BEQ br_put
.br_l
    TXA : EOR #7 : CPX #8 : BCC br_own : LDA #7 : BCS br_own
.br_put
    LDA lights,Y : INY
.br_own
    STA tmp
    TXA : ASL A : ASL A : ASL A : ASL A : ORA tmp : STA pals,X
    INX : CPX #9 : BCC br_l
    CPX #16 : BCC br_put
    RTS

INCLUDE "build/tables.asm"

\ Used once. The line tables and the high scores go over it when it has done its work
.once
.vdu
    EQUB 22, 130, 23, 1, 0, 0, 0, 0, 0, 0, 0, 0   \ (the shadow screen shows, and files load into the other)
FOR i, 1, 15 : EQUB 19, i, 0, 0, 0, 0 : NEXT      \ all black while loading
.vdu_end
.vdu2   EQUB 20, 19, 8, 0, 0, 0, 0
IF XMAS
.l_best  EQUS "LOAD XSCORES 5400", 13
.l_sprc1 EQUS "LOAD XSPRC1 3000", 13
.l_bank5 EQUS "LOAD XBANK5 3000", 13
.l_hazel EQUS "LOAD XHAZEL 3000", 13
ELSE
.l_sprc1 EQUS "LOAD SPRC1 3000", 13
.l_bank5 EQUS "LOAD BANK5 3000", 13
.l_best  EQUS "LOAD SCORES 5400", 13
.l_hazel EQUS "LOAD HAZEL 3000", 13
ENDIF

\ copy 16K from &3000 to bank A
.tobank
    SEI
    STA &F4 : STA ROMSEL
    LDA #0 : STA src : STA scr : LDA #&30 : STA src+1 : LDA #&80 : STA scr+1
    LDY #0
.tb
    LDA (src),Y : STA (scr),Y : INY : BNE tb
    INC src+1 : INC scr+1 : LDA scr+1 : CMP #&C0 : BNE tb
    CLI
    RTS

\ copy X pages from page A of the main screen to the shadow one, which stays on show
.toshadow
    PHP : SEI
    STA src+1 : LDA #0 : STA src : TAY
.sh_loop
    LDA #3 : STA ACCCON
    LDA (src),Y : PHA
    LDA #7 : STA ACCCON
    PLA : STA (src),Y
    INY : BNE sh_loop
    INC src+1 : DEX : BNE sh_loop
    LDA #3 : STA ACCCON
    PLP
    RTS

.start
    LDA &F4 : STA os_f4
    LDA ACCCON : STA os_acc
    LDA &204 : STA os_irq : LDA &205 : STA os_irq+1
    LDA &FE4E : STA os_ier : LDA &FE6E : STA os_ier+1
    LDA #229 : LDX #1 : LDY #0 : JSR OSBYTE             \ Escape is only a key
    LDX #0
.s_vdu
    LDA vdu,X : JSR OSWRCH : INX : CPX #vdu_end-vdu : BNE s_vdu
    LDX #LO(l_title) : LDY #HI(l_title) : JSR OSCLI
    LDA #&30 : LDX #&50 : JSR toshadow
    LDX #0                              \ the colours come back, with 8 a steady black
.s_col
    LDA vdu2,X : JSR OSWRCH : INX : CPX #7 : BNE s_col
    LDX #LO(l_sprc1) : LDY #HI(l_sprc1) : JSR OSCLI : LDA #6 : JSR tobank
    LDX #LO(l_bank5) : LDY #HI(l_bank5) : JSR OSCLI : LDA #5 : JSR tobank
    LDX #LO(l_scr) : LDY #HI(l_scr) : JSR OSCLI
    LDX #LO(l_best) : LDY #HI(l_best) : JSR OSCLI
    LDX #LO(l_hazel) : LDY #HI(l_hazel) : JSR OSCLI     \ last: the MOS and the DFS have finished with HAZEL now
    SEI
    LDA #&09 : STA ACCCON
    STZ src : STZ scr : LDA #&30 : STA src+1 : LDA #&C6 : STA scr+1
    LDY #0
.s_hz
    LDA (src),Y : STA (scr),Y : INY : BNE s_hz
    INC src+1 : INC scr+1 : LDA scr+1 : CMP #&D9 : BNE s_hz
    LDX #0
.t_mask
    LDY #0
    TXA : AND #&AA : BNE t_l : LDY #&AA
.t_l
    STY tmp
    TXA : AND #&55 : BNE t_r : LDA tmp : ORA #&55 : STA tmp
.t_r
    LDA tmp : STA mask,X
    INX : BNE t_mask
.start2
    LDA #0 : STA src : LDA #&30 : STA src+1
.t_line
    LDA src : STA linelo,X : LDA src+1 : STA linehi,X
    INC src
    LDA src : AND #7 : BNE t_same
    LDA src : BNE t_nw : INC src+1
.t_nw
    CLC : ADC #&78 : STA src : LDA src+1 : ADC #2 : STA src+1
.t_same
    INX : CPX #200 : BNE t_line
    LDX #0 : STX src : STX src+1
.t_mul
    LDA src : STA mul8lo,X : LDA src+1 : STA mul8hi,X
    CLC : LDA src : ADC #8 : STA src : BCC t_m1 : INC src+1
.t_m1
    INX : CPX #80 : BNE t_mul
.title_in                               \ and back to here when a game is given up
    SEI
    LDX #&FF : TXS
    LDA #&09 : STA ACCCON
    BANK 4                              \ the code for the title, from the main screen
    STZ src : STZ scr : LDA #&58 : STA src+1 : LDA #HI(b4) : STA scr+1
    LDY #0
.t_b4
    LDA (src),Y : STA (scr),Y : INY : BNE t_b4
    INC src+1 : INC scr+1 : LDA scr+1 : CMP #&C0 : BNE t_b4
    JSR title_set
    BANK 5
    LDA #8 : STA &FE00 : STZ &FE01      \ no interlace, so that every field is timed alike
    LDA #LO(irq) : STA &204 : LDA #HI(irq) : STA &205
    LDA #&7F : STA &FE4E : STA &FE6E
    LDA #&40 : STA &FE6B : LDA #&C0 : STA &FE6E         \ timer 1 of the user VIA runs freely
    LDA #&82 : STA &FE4E
    CLI
    JSR sc_title                        \ the high scores on the main screen, out of sight
    LDA #PROMPT : LDX #LO(&3000 + 23*640) : LDY #HI(&3000 + 23*640) : JSR prompt
    LDA #&0F : STA ACCCON               \ and under the title, on the shadow screen
    JSR titlerows
    BANK 4
    JSR titleloop
    JSR level
    JMP main_loop

\ for going back to the title, so clear of the line tables
IF XMAS
.l_scr   EQUS "LOAD XSCREEN 5800", 13
.l_title EQUS "LOAD XTITLE 3000", 13
.l_pic   EQUS "LOAD XP0 4300", 13
L_NUM = 7
ELSE
.l_scr   EQUS "LOAD SCREEN 5800", 13
.l_title EQUS "LOAD TITLE 3000", 13
.l_pic   EQUS "LOAD P0 4300", 13
L_NUM = 6
ENDIF
.disc                                   \ see mosjob. The sound chip goes on with its last notes unless it is told to stop
    PHA : JSR quiet : STZ svol : STZ nvol : PLA
    LDY #4 : STY &F4 : STY ROMSEL
    JMP mosjob
.quiet
    LDA #&9F : JSR snd : LDA #&BF : JSR snd : LDA #&DF : JSR snd : LDA #&FF : JMP snd
.nomusic EQUB 0                         \ 128 when M has turned it off

.end
linelo = once
    ASSERT start2 - once >= 400
linehi = once + 200
sc_tab = once + 400                     \ and the high scores over the next
    ASSERT title_in - once >= 400 + SCORES*ENTRY
.bss_end

\ &0400-&07FF: the language's workspace, ours once we are running
CLEAR &0400, &0800
ORG &0400
GUARD &0800
.gbuf   SKIP 256        \ page aligned
.mask   SKIP 256
.qlo    SKIP MAXRECT*2
.qhi    SKIP MAXRECT*2
.qw     SKIP MAXRECT*2
.qh     SKIP MAXRECT*2
\ &0900-&0AFF: cassette, RS423 and soft key space
CLEAR &0900, &0B00
ORG &0900
GUARD &0B00
.ekind  SKIP NB
.est    SKIP NB
.exf    SKIP NB
.exi    SKIP NB
.eyf    SKIP NB
.eyi    SKIP NB
.evxf   SKIP NB
.evxi   SKIP NB
.evyf   SKIP NB
.evyi   SKIP NB
.eang   SKIP NB
.espin  SKIP NB
.ehp    SKIP NB
.etum   SKIP NB
.elife  SKIP NB
.bL     SKIP NB
.bR     SKIP NB
.bT     SKIP NB
.bB     SKIP NB
.eslip  SKIP NB
.paxf   SKIP NPART
.paxi   SKIP NPART
.payf   SKIP NPART
.payi   SKIP NPART
.pavxl  SKIP NPART
.pavxh  SKIP NPART
.pavyl  SKIP NPART
.pavyh  SKIP NPART
.pacol  SKIP NPART
CLEAR &0B00, &0C00
ORG &0B00
GUARD &0C00
.mul8lo SKIP 80
.mul8hi SKIP 80
.trx    SKIP MAXTR
.try    SKIP MAXTR
.fruits SKIP 4          \ how many of each are left
.palife SKIP NPART

\ read by tools/memmap.py
PRINT "REGION Zero page from", ~zp, "to", ~zp_end, "limit", ~&70
PRINT "REGION Main code and tables from", ~begin, "to", ~bss_end, "limit", ~&3000
PRINT "REGION Buffers and lists from", ~gbuf, "to", ~qh+MAXRECT*2, "limit", ~&800
PRINT "REGION Things from", ~ekind, "to", ~pacol+NPART, "limit", ~&B00
PRINT "REGION Column table, trail from", ~mul8lo, "to", ~palife+NPART, "limit", ~&C00
IF XMAS
SAVE "XMAS", begin, end, begin
ELSE
SAVE "GAME", begin, end, begin
ENDIF
IF XMAS
PUTFILE "build/title.bin", "XTITLE", &3000
PUTFILE "build/scores.bin", "XSCORES", &5400
ELSE
PUTTEXT "build/readme.txt", "README", 0
PUTFILE "build/title.bin", "TITLE", &3000
PUTFILE "build/scores.bin", "SCORES", &5400
ENDIF
IF XMAS
PUTFILE "build/sprc1.bin", "XSPRC1", &3000
ELSE
PUTFILE "build/sprc1.bin", "SPRC1", &3000
ENDIF

\ ================================================================ bank 5
INCLUDE "src/title.asm"
CLEAR &8000, &C000
ORG &8000
GUARD &C000
.b5
INCBIN "build/sprc2.bin"
.b5_code
\ ================================================================ aiming
\ Launch velocity = table (a quarter of full power) * power / 4
.setaim
    LDX angle
    LDA aimX,X : STA ex : LDA #0 : STA ex+1
    JSR times
    LDA pvl : STA lvxl : LDA pvh : STA lvxh
    LDX angle
    LDA aimYL,X : STA ex : LDA aimYH,X : STA ex+1
    BPL sa_up
    \ aiming down: positive y
    LDA #0 : SEC : SBC ex : STA ex : LDA #0 : SBC ex+1 : STA ex+1
    JSR times
    LDA pvl : STA lvyl : LDA pvh : STA lvyh
    JMP sa_x
.sa_up
    JSR times
    LDA #0 : SEC : SBC pvl : STA lvyl : LDA #0 : SBC pvh : STA lvyh
.sa_x
    LDA fruit : CMP #MELON : BNE sa_light
    \ heavy: seven eighths of the speed
    LDX #lvxl : JSR eighthoff
    LDX #lvyl : JSR eighthoff
.sa_light
    LDA fruit : CMP #BANANA : BNE sa_plain
    LDA lvxh : LSR A : STA pvh          \ half as fast again, along the ground
    LDA lvxl : ROR A : CLC : ADC lvxl : STA lvxl
    LDA lvxh : ADC pvh : STA lvxh
.sa_plain
    LDA flip : BEQ sa_right
    LDA #0 : SEC : SBC lvxl : STA lvxl : LDA #0 : SBC lvxh : STA lvxh
.sa_right
    LDA #3 : STA hudd
    RTS
.eighthoff                              \ zero page word at X: v = v - v/8
    LDA 1,X : STA pvh : LDA 0,X
    LSR pvh : ROR A : LSR pvh : ROR A : LSR pvh : ROR A : STA pvl
    LDA pvh : CMP #16 : BCC P%+4 : ORA #&E0
    STA pvh
    LDA 0,X : SEC : SBC pvl : STA 0,X
    LDA 1,X : SBC pvh : STA 1,X
    RTS
.times
    LDA #0 : STA pvl : STA pvh
    LDY power
.ti_l
    CLC : LDA pvl : ADC ex : STA pvl : LDA pvh : ADC ex+1 : STA pvh
    DEY : BNE ti_l
    LSR pvh : ROR pvl : LSR pvh : ROR pvl
    RTS

\ ================================================================ levels
\ Space is down: every third frame after the first few charges the special a point further
.charging
    LDA held : CMP #5+3*CHARGE : BCS cg_x
    INC held
    LDX chg
    LDA held : CMP cg_at,X : BCC cg_x
    INC chg
    LDA #0 : STA sper+1 : STA sdel : STA sdel+1
    LDA #250 : LDX chg
.cg_up
    SEC : SBC #22 : DEX : BNE cg_up
    STA sper
    LDA #5 : STA svol : LDA #1 : STA sdec
    LDA fruit : CLC : ADC #8 : JMP setmsg
.cg_x
    RTS
.cg_at
FOR i, 1, CHARGE : EQUB 5+3*i : NEXT
    EQUB 255

\ What the charge does to this fruit in flight
.loadup
    LDX chg
    LDA fuseLo,X : STA fusel : LDA fuseHi,X : STA fuseh
    LDA reach,X : STA thr
    LDA kickLo,X : STA kickl : LDA kickHi,X : STA kickh
    LDA #0 : STA pull : STA curl
    LDA fruit : CMP #MELON : BEQ lu_melon
    CMP #BANANA : BNE cg_x
    LDA #LO(-LIFT) : STA pull
    LDA flip : BEQ lu_left
    LDA curlB,X : STA curl
    RTS
.lu_left
    SEC : SBC curlB,X : STA curl
    RTS
.lu_melon
    LDA pullM,X : STA pull
    RTS

\ What paint needs from this bank: the place's tile at gbuf+232, and later the sling at gbuf
.props
    LDA place : ASL A : ASL A : ADC place : ASL A : ASL A : TAY
    LDX #0
.pr_t
    LDA tiles,Y : STA gbuf+232,X : INY : INX : CPX #20 : BNE pr_t
    LDA #&C0 : STA gbuf+252 : STA gbuf+253
    RTS
\ The level is won: start on the picture for the next one, if it isn't the one we have
.getsling
    LDX #0
.pr_s
    LDA slingim,X : STA gbuf,X : INX : CPX #240 : BNE pr_s
    RTS

\ Set out level levelno: count, jars, three baskets, place, sling x and y, flip,
\ then for each thing its kind, centre x, centre y and angle (a ledge: left, top and width, with
\ a quarter of its height in the top bits of its kind), then the cords, x, top and bottom
.unpack
    LDX #NB-1
.un_clr
    LDA #0 : STA exf,X : STA eyf,X : STA evxf,X : STA evxi,X : STA evyf,X : STA evyi,X
    STA espin,X : STA etum,X : STA elife,X : STA eslip,X : STA est,X : STA eang,X
    JSR nobox
    LDA #2 : STA ehp,X
    DEX : BPL un_clr
    LDX levelno
    LDA lvlo,X : STA src : LDA lvhi,X : STA src+1
    LDY #0
    LDA (src),Y : STA tries
    INY : LDA (src),Y : STA jars
    LDA skill : ASL A : ADC #2 : TAY    \ the basket for this difficulty: two bits for each kind
    LDA (src),Y : STA tmp
    INY : LDA (src),Y : STA fruit
    LDA #0 : STA shots
    LDX #0
.un_fr
    LDA tmp : AND #3 : STA fruits,X
    CLC : ADC shots : STA shots
    LSR tmp : LSR tmp
    INX : CPX #4 : BNE un_fr
    LDY #7
    INY : LDA (src),Y : STA place
    INY : LDA (src),Y : STA slx
    INY : LDA (src),Y : STA sly
    INY : LDA (src),Y : STA flip
    LDX #1
.un_l
    INY : LDA (src),Y : STA tmp2 : AND #7 : STA ekind,X
    CMP #SOLID : BNE P%+5 : JMP un_solid
    LDA tmp2 : AND #8 : BEQ un_stood
    LDA #HUNG : STA eslip,X
.un_stood
    INY : LDA (src),Y : STA exi,X
    INY : LDA (src),Y : STA eyi,X
    INY : LDA (src),Y : STA eang,X
    STY tmp
    LDY ekind,X
    LDA kreW,Y : STA hw : LDA kreH,Y : STA hh
    LDA eang,X : BEQ un_flat
    LDA #2 : STA hw : LDA #16 : STA hh
.un_flat
    LDA exi,X : SEC : SBC hw : STA bL,X
    LDA exi,X : CLC : ADC hw : SBC #0 : STA bR,X
    LDA eyi,X : SEC : SBC hh : STA bT,X
    LDA eyi,X : CLC : ADC hh : SBC #0 : STA bB,X
    LDY tmp
.un_set
    LDA #REST : STA est,X
    INX
    DEC tries : BEQ un_cords
    JMP un_l
.un_solid
    INY : LDA (src),Y : STA bL,X
    INY : LDA (src),Y : STA bT,X : STA eyi,X
    LDA tmp2 : AND #&F8 : LSR A : CLC : ADC bT,X : SBC #0 : STA bB,X
    INY : LDA (src),Y : LSR A : CLC : ADC bL,X : STA exi,X
    LDA (src),Y : CLC : ADC bL,X : SBC #0 : STA bR,X
    LDA #HUNG : STA eslip,X
    BNE un_set
.un_cords
    INY : LDA (src),Y : BEQ un_none
    STA tries
    LDX #0
.un_c
    INX
    INY : LDA (src),Y : STA cordx,X
    INY : LDA (src),Y : STA cordy,X
    INY : LDA (src),Y : STA cordz,X
    LDA tries : SEC : SBC #3 : STA tries : BNE un_c
    TXA
.un_none
    STA ncords
    RTS

IF XMAS = 0
INCLUDE "src/scores.asm"
ENDIF
INCLUDE "src/ending.asm"
INCLUDE "build/bank5.asm"
SCORES = 8                              \ the high score table, for scores.asm
ENTRY = 12
.b5_end
PRINT "REGION Bank 5 sprites, panel, levels from", ~b5, "to", ~b5_end, "limit", ~&C000
IF XMAS
SAVE "XBANK5", b5, b5_end, &3000, &3000
ELSE
SAVE "BANK5", b5, b5_end, &3000, &3000
ENDIF

\ ================================================================ HAZEL
\ The Master's private RAM under the MOS ROM. ACCCON bit 3 keeps it paged in from the end of the boot, so
\ this code can run with any bank in. The MOS's own interrupt entry is above it, at &E000 up.
CLEAR &C600, &D900
ORG &C600
GUARD &D900
.hz
INCLUDE "src/screen.asm"
\ ================================================================ keys
\ Bits of keynow, from 0: left right up down space R S
\ A charged melon falls harder on its way down. A banana is a boomerang: it floats, and is drawn back
\ The dust a slam raises, on the hidden screen: four puffs each way, one behind the other, each higher and thinner than the one in
\ front. They go along whatever the melon landed on, as far as the shake is felt
DUSTV   = 2                             \ pixels a step
DUSTGAP = 4                             \ and between puffs
PUFF    = 6                             \ lines
.dusty
    LDX #7
.du_l
    STX ci
    TXA : AND #3 : TAY
    LDA dust : SEC : SBC du_back,Y : BCC du_n
    CMP thr : BEQ du_in : BCS du_n
.du_in
    CPX #4 : BCS du_right
    EOR #&FF : SEC : ADC thx : BRA du_x
.du_n
    LDX ci : DEX : BPL du_l
    RTS
.du_right
    CLC : ADC thx
.du_x
    STA dx
    LDA ths : SEC : SBC du_up,Y : STA dy
    LDA ths : CMP #GROUND : BCS du_on
    LDX #N-1
.du_find                                \ is there still something to raise dust from?
    LDA bT,X : CMP ths : BNE du_f
    LDA dx : CMP bL,X : BCC du_f
    LDA bR,X : CMP dx : BCS du_on
.du_f
    DEX : BNE du_find
    BEQ du_n
.du_on
    LDA ci : AND #3 : TAY
    STY tmp2
    LDA du_ink,Y : STA dc
    LDA dx : CMP #158 : BCS du_n
    JSR dotaddr : BCS du_n
    INC rw : LDA #PUFF : STA rh : STA rows         \ four pixels wide
    LDX buf : JSR addrect
    LDA ra : STA scr : LDA ra+1 : STA scr+1
.du_b
    LDX #&55 : LDA tmp2 : CMP #2 : BCS du_thin
    LDA #&AA : LDY rows : CPY #PUFF : BEQ du_row    \ the top is rounded
    LDA #&FF : BRA du_same
.du_thin                                \ every other pixel
    LDA rows : LSR A : TXA : BCS du_same : ASL A
.du_same
    TAX
.du_row
    LDY #8 : JSR du_put
    TXA : LDY #0 : JSR du_put
    JSR down : BNE du_b
    JMP du_n
.du_put
    STA dotmask : AND dc : STA tmp
    LDA (scr),Y : ORA dotmask : EOR dotmask : ORA tmp : STA (scr),Y
    RTS
.du_back EQUB 0, DUSTGAP, 2*DUSTGAP, 3*DUSTGAP
.du_up  EQUB PUFF, PUFF+2, PUFF+5, PUFF+9
IF XMAS
.du_ink EQUB &3C, &3C, &3C, &3C         \ cyan, to show up on snow
ELSE
.du_ink EQUB &0F, &0F, &3F, &3F         \ yellow, then white
ENDIF
.special
    LDA fruit : CMP #BANANA : BEQ sp_boom
    CMP #MELON : BNE sp_go
    LDA evyi : BPL sp_pull
.sp_go
    JMP bd_go
.sp_boom
    LDA touched : BNE sp_go
.sp_pull
    LDY #0
    LDA pull : BPL P%+3 : DEY
    CLC : ADC evyf : STA evyf : TYA : ADC evyi : STA evyi
    LDY #0
    LDA curl : BPL P%+3 : DEY
    CLC : ADC evxf : STA evxf : TYA : ADC evxi : STA evxi
    BRA sp_go
.keys
    BANK 5                              \ for the score table (unpackmore leaves others in)
    LDA #&70 : JSR keydown : BPL k_noesc : JMP quit
.k_noesc
    STZ keynow
    LDA #&7F : STA &FE43
    LDA #3 : STA &FE40
    LDX #6
.k_scan
    LDA k_code,X : STA &FE4F
    LDA &FE4F : ASL A
    ROL keynow
    DEX : BPL k_scan
    LDA #&43 : STA &FE4F                \ F
    LDA &FE4F : AND #&80
    TAX : EOR fold : STX fold : AND fold : STA fnew
    LDA #&25 : STA &FE4F                \ I
    LDX &FE4F
    LDA #&0B : STA &FE40
    TXA : ORA wantinfo : BPL k_noinfo : JMP info
.k_noinfo
    LDA keynow
    EOR keyold : AND keynow : STA tmp   \ newly pressed
    LDX keyold : LDA keynow : STA keyold
    AND #15 : BEQ k_norep
    TXA : EOR keynow : AND #15 : BNE k_first
    DEC rep : BNE k_norep
    LDA #2 : STA rep                    \ held: every other frame
    LDA keynow : AND #15 : ORA tmp : STA tmp
    JMP k_norep
.k_first
    LDA #6 : STA rep
.k_norep
    LDA tmp : AND #&20 : BEQ k_notr
    LDA state : CMP #3 : BEQ k_lost
    LDA thrown : BEQ k_again            \ nothing thrown yet: free
    LDA lives : CMP #2 : BCC k_x        \ no giving up on the last life
    DEC lives
.k_again
    JMP level
.k_lost
    LDA lives : BNE k_again
    JMP quit
.k_notr
    LDA tmp : AND #&40 : BEQ k_nots
    LDA mute : EOR #15 : STA mute
.k_nots
    LDA state : BEQ k_aim
    CMP #2 : BCC k_x
    LDA tmp : AND #&10 : BEQ k_x
    LDA over : CMP #OVERLOOP : BCC k_x  \ not before it says so: this Space was meant for the shot
    LDA state : CMP #2 : BNE k_lost
    JSR fives : PHA                     \ another life for every 5000 points in levels won, up to nine
    JSR sc_bank
    JSR fives : STA tmp
    PLA : EOR #255 : SEC : ADC tmp : BEQ k_nolife
    CLC : ADC lives : CMP #10 : BCC k_life
    LDA #9
.k_life
    STA lives
    LDA #70 : STA bonus
.k_nolife
    LDX levelno : INX : CPX #NLEVELS : BCC k_lv
    LDX skill : JSR sc_record           \ a good score? Then round again
    LDX #0
.k_lv
    STX levelno
    JMP level
.k_x
    RTS
.fives                                  \ A = how many 5000s there are in score0, which is under 100,000
    LDA score0+1 : CMP #&50
    LDA score0+2 : ROL A
    RTS
.k_aim
    LDA bonus : BEQ k_nobon
    DEC bonus : LDA #3 : STA hudd       \ its heart flashes
.k_nobon
    LDA naming : BEQ k_named
    DEC naming
    LDX tmp : BEQ k_nm : LDA #0 : STA naming
.k_nm
    LDA naming : BNE k_named
    LDA fruit : JSR setmsg
.k_named
    LDA flip : BEQ k_a0                 \ facing left: swap left and right
    LDA tmp : AND #3 : BEQ k_a0 : CMP #3 : BEQ k_a0
    LDA tmp : EOR #3 : STA tmp
.k_a0
    LSR tmp : BCC k_a1
    LDA angle : CMP #31 : BCS k_a1 : INC angle      \ left: tip back, aim higher
.k_a1
    LSR tmp : BCC k_a2
    LDA angle : BEQ k_a2 : DEC angle
.k_a2
    LSR tmp : BCC k_a3
    LDA power : CMP #16 : BCS k_a3 : INC power
.k_a3
    LSR tmp : BCC k_a4
    LDA power : CMP #2 : BCC k_a4 : DEC power
.k_a4
    \ Space: a tap fires, holding it charges the fruit's special first
    LSR tmp : BCC k_a5
    LDA #1 : STA held
.k_a5
    LDA held : BNE k_a6
    LDA fnew : BNE P%+5 : JMP callaim
    LDA #0 : STA naming
    JSR nextkind                        \ F: another kind of fruit from the basket
    LDA fruit : JSR setmsg
    JMP callaim
\ Load the next kind that is left (at least one is)
.nextkind
    LDX fruit
.nk_l
    INX : TXA : AND #3 : TAX
    LDA fruits,X : BEQ nk_l
    STX fruit
    LDA #3 : STA baskd
    RTS
.k_a6
    LDA keynow : AND #&10 : BEQ k_fire
    BANK 5
    JSR charging
    JMP callaim
.k_fire
    STA held
    BANK 5
    JSR loadup
    LDA #LOOSE : STA est
    LDA slx : STA exi : LDA sly : STA eyi
    LDA #0 : STA exf : STA eyf : STA espin : STA eang : STA touched
    LDA lvxl : STA evxf : LDA lvxh : STA evxi
    LDA lvyl : STA evyf : LDA lvyh : STA evyi
    LDA #250 : STA elife
    LDA #0 : LDX fruit : CPX #BANANA : BNE k_dry : LDA #1
.k_dry
    STA eslip
    LDA tn : STA told : LDA #0 : STA tn
    LDA #6 : STA tcount
    DEC shots
    LDX fruit : DEC fruits,X
    LDA #3 : STA baskd
    LDA #1 : STA state : STA thrown
    STZ bonus : LDA #3 : STA hudd
    JSR sfx_fire
    LDA #0 : STA thump : STA ths : STA dust : STA shotjars
    LDA #3 : STA hudd
    LDA #4 : JMP setmsg

.callaim
    BANK 5
    JSR loadup
    JMP setaim
\ Is the key with number A down? N set if so
.keydown
    PHA
    LDA #&7F : STA &FE43
    LDA #3 : STA &FE40
    PLA : STA &FE4F
    LDX &FE4F
    LDA #&0B : STA &FE40
    TXA
    RTS
\ 1, 2 or 3 down? Sets skill, and C if so
.skillkey
    LDY #2
.sk_l
    LDA sk_code,Y : JSR keydown : BMI sk_got
    DEY : BPL sk_l
    CLC : RTS
.sk_got
    STY skill
    SEC : RTS
.sk_code EQUB &30, &31, &11

\ The instructions, over the playfield. The game stands still until Space, or 1 to 3 for a new difficulty
.info
    LDA #0 : STA wantinfo
    LDA mute : PHA : LDA #15 : STA mute : JSR sound : PLA : STA mute
    BANK 5
    JSR drawpage
    LDX buf : LDA accs,X : STA newacc
    TXA : EOR #1 : STA buf
    LDA #2 : STA newview
    LDA #1 : STA pend
.in_flip
    LDA pend : BNE in_flip
    JSR bright                          \ (dark still, if this is before the first level)
    LDA skill : STA sc_skill
.in_l
    JSR skillkey : BCS in_new
    LDA #&52 : JSR keydown : BPL in_noc \ C: the other set of levels
    LDX sc_skill : JSR sc_record
    JMP again
.in_noc
    LDA #&70 : JSR keydown : BPL in_noesc : JMP quit
.in_noesc
    LDA #&62 : JSR keydown : BPL in_l
    LDA #1 : STA full : STA full+1      \ both screens need the game again
    LDA #0 : STA rn : STA rn+1 : STA over
    LDA #&FF : STA keyold               \ this Space isn't a shot
    LDA vc : STA vlast
    RTS
.in_new
    LDX sc_skill : JSR sc_record        \ a new difficulty is a new score
    LDA #&FF : STA keyold
    JMP level
.k_code EQUB &19, &79, &39, &29, &62, &33, &51

\ The fruit in its sling, the elastic and the start of the path
.drawaim
    LDA lvxh : STA pvh : LDA lvxl : JSR sixtyfourth
    STA tmp : LDA slx : SEC : SBC tmp : STA exi
    LDA lvyh : STA pvh : LDA lvyl : JSR sixtyfourth
    STA tmp : LDA sly : SEC : SBC tmp : STA eyi
    LDA #1 : STA dc                     \ elastic, then the fruit in front of it
    LDA slx : CLC : ADC #4 : TAX : JSR band
    LDA slx : SEC : SBC #5 : TAX : JSR band
    LDX #0 : JSR drawent
    \ the first part of the flight
    LDA #3 : STA dc
    LDA #0 : STA pxf : STA pyf
    LDA slx : STA pxi : LDA sly : STA pyi
    LDA lvyl : STA pvl : LDA lvyh : STA pvh
    LDA lvxl : STA wvl : LDA lvxh : STA wvh
    LDX skill
    LDA dots,X : LDY #5                 \ dots, and steps between them
    LDX fruit : CPX #BANANA : BNE pa_short
    LDX skill : LDA longdots,X : LDY #8 \ the whole of the boomerang's arc
    BNE pa_long
.pa_short
    LDX pull : BEQ pa_long
    LDX skill : LDA longdots,X          \ and of a charged melon's
.pa_long
    STA tries : STY pa_dot+1
.pa_dot
    LDX #5
.pa_s
    CLC : LDA pvl : ADC #20 : STA pvl : BCC pa_g : INC pvh
.pa_g
    LDA fruit : CMP #BANANA : BEQ pa_pull
    LDA pvh : BMI pa_fly
.pa_pull
    LDY #0 : LDA pull : BPL P%+3 : DEY
    CLC : ADC pvl : STA pvl : TYA : ADC pvh : STA pvh
    LDY #0 : LDA curl : BPL P%+3 : DEY
    CLC : ADC wvl : STA wvl : TYA : ADC wvh : STA wvh
.pa_fly
    CLC : LDA pxf : ADC wvl : STA pxf : LDA pxi : ADC wvh : STA pxi
    CLC : LDA pyf : ADC pvl : STA pyf : LDA pyi : ADC pvh : CMP #18 : BCS pa_low1
    LDA #0 : STA pyf : STA pvl : STA pvh : LDA #18      \ as high as anything goes
.pa_low1
    STA pyi
    DEX : BNE pa_s
    LDA pyi : CMP #GROUND : BCS pa_out : STA dy
    LDA pxi : CMP #160 : BCC pa_in
    LDA fruit : CMP #BANANA : BNE pa_out
    BEQ pa_hid                          \ out of sight, but it comes back
.pa_in
    STA dx
    JSR bigdot
.pa_hid
    DEC tries : BEQ pa_out : JMP pa_dot
.pa_out
    \ the charge, as a bar behind the sling, yellow and then red
    LDA chg : BEQ pa_x : STA tries
.pa_pip
    LDA slx : LDY flip : BEQ pa_left : CLC : ADC #17
.pa_left
    SEC : SBC #9 : STA dx
    LDA tries : ASL A : ASL A : STA tmp
    LDA sly : CLC : ADC #32 : SEC : SBC tmp : STA dy
    LDY #3 : LDA tries : CMP #6 : BCC pa_low : LDY #1
.pa_low
    STY dc
    JSR bigdot
    DEC tries : BNE pa_pip
.pa_x
    RTS

\ An aiming dot round (dx, dy): two pixels by four in colour dc with a black edge, so that it is bigger than any star
\ or snowflake and shows on any scenery. It starts on an even pixel, to be two bytes wide
.bigdot
    LDA dy : SEC : SBC #2 : CMP #193 : BCS bg_x : STA dy
    LDA dx : BEQ bg_x : DEC A : AND #&FE : STA dx
    CMP #158 : BCS bg_x
    JSR dotaddr
    INC rw : LDA #6 : STA rh : STA rows
    LDX buf : JSR addrect
    LDA ra : STA scr : LDA ra+1 : STA scr+1
.bg_l
    LDY #8
    LDA rows : CMP #6 : BEQ bg_edge : DEC A : BEQ bg_edge
    LDX dc
    LDA colb,X : AND #&55 : ORA #&80 : STA (scr)
    LDA colb,X : AND #&AA : ORA #&40 : BRA bg_put
.bg_edge
    LDA (scr) : AND #&AA : ORA #&40 : STA (scr)
    LDA (scr),Y : AND #&55 : ORA #&80
.bg_put
    STA (scr),Y
    JSR down : BNE bg_l
.bg_x
    RTS
.dots     EQUB 7, 4, 2                  \ easy, medium, hard
.longdots EQUB 17, 9, 5

\ pvh:A / 64, signed, in A
.sixtyfourth
    ASL A : ROL pvh : ASL A : ROL pvh
    LDA pvh
    RTS

\ Eight dots from fork tip (X, sly-3) to the fruit
.band
    STX pxi : LDA sly : SEC : SBC #3 : STA pyi
    LDA #0 : STA pxf : STA pyf
    LDA exi : SEC : SBC pxi : JSR eighth : STA ex+1 : LDA tmp : STA ex
    LDA eyi : SEC : SBC pyi : JSR eighth : STA ey+1 : LDA tmp : STA ey
    LDA #8 : STA tries
.bn_l
    LDA pxi : STA dx : LDA pyi : STA dy
    JSR dot
    CLC : LDA pxf : ADC ex : STA pxf : LDA pxi : ADC ex+1 : STA pxi
    CLC : LDA pyf : ADC ey : STA pyf : LDA pyi : ADC ey+1 : STA pyi
    DEC tries : BNE bn_l
    RTS
.eighth                                 \ signed A / 8 as A:tmp
    LDX #0 : STX tmp
    LDX #3
.ei_l
    CMP #&80 : ROR A : ROR tmp
    DEX : BNE ei_l
    RTS

\ ================================================================ painting the landscape
\ Unpack the picture from bank 5 or 6 into bank 7, then ledges, cords and the sling
.fetch
    LDA place : CMP pkplace : BEQ pk_start
    LDA #2 : JSR disc                   \ comes back with the shadow screen showing and the picture at &4300 on the other
    STZ buf
    LDA #&85 : STA &F4 : STA ROMSEL
    STZ src : STZ scr : LDA #&43 : STA src+1 : LDA #&80 : STA scr+1
    LDY #0
.fe_l
    LDA (src),Y : STA (scr),Y : INY : BNE fe_l
    INC src+1 : INC scr+1 : LDA scr+1 : CMP #&90 : BNE fe_l
    LDA place : STA pkplace
\ Unpack it from ANDY to bank 7. gbuf is the last 256 bytes unpacked
.pk_start
    STZ src : STZ scr : STZ col
    LDA #&80 : STA src+1 : STA scr+1
    LDA #200 : STA rows
    LDX #0
.pt_tok
    JSR pt_get : BNE P%+3 : RTS
    BMI pt_far
    CMP #32 : BCS pt_left
    STA tries                           \ that many bytes follow
.pt_lit
    JSR pt_get : JSR pt_put
    DEC tries : BNE pt_lit : BEQ pt_tok
.pt_left
    SBC #31 : LDY #200 : BNE pt_copy    \ (C set)
.pt_far
    SBC #124 : PHA                      \ (C clear after pt_get)
    JSR pt_get : TAY : PLA
    CPY #201 : BCS pt_cols
.pt_copy
    STA tries : STY tmp
    TXA : SEC : SBC tmp : TAY
.pt_c
    LDA gbuf,Y : INY
    STA gbuf,X : INX
    STA (scr)
    DEC rows : BEQ pt_col
    INC scr : LDA scr : AND #7 : BNE pt_cn
    JSR nextrow
.pt_cn
    DEC tries : BNE pt_c : BEQ pt_tok
.pt_col
    STY tmp : INC col : JSR pt_top : LDY tmp
    JMP pt_cn
\ From Y-199 columns to the left, on the same line. Copy a byte at a time: bgp is that far behind scr
.pt_cols
    STA tries
    TYA : SBC #199 : STA tmp2           \ (C set)
.pt_cb
    STZ tmp                             \ 8 bytes a column
    LDA tmp2 : ASL A : ROL tmp : ASL A : ROL tmp : ASL A : ROL tmp : STA bgp
    LDA scr : SEC : SBC bgp : STA bgp
    LDA scr+1 : SBC tmp : STA bgp+1
.pt_c1
    LDA (bgp) : STA (scr) : STA gbuf,X : INX
    DEC rows : BEQ pt_c3
    INC scr : LDA scr : AND #7 : BNE pt_c2
    JSR nextrow
    DEC tries : BNE pt_cb : JMP pt_tok
.pt_c2
    INC bgp
    DEC tries : BNE pt_c1 : JMP pt_tok
.pt_c3
    INC col : JSR pt_top
    DEC tries : BNE pt_cb : JMP pt_tok
.pt_get                                 \ next packed byte, C clear, flags set; leaves bank 7 in
    BANK &85
    LDY #0 : LDA (src),Y : PHA
    INC src : BNE pt_g1 : INC src+1
.pt_g1
    BANK 7
    CLC : PLA
    RTS
.pt_put
    STA gbuf,X : INX
    STA (scr)
    JSR down : BNE pt_x
    INC col
.pt_top                                 \ to the top of byte column col
    LDY col
    LDA mul8lo,Y : STA scr : LDA mul8hi,Y : CLC : ADC #&80 : STA scr+1
    LDA #200 : STA rows
.pt_x
    RTS
.paint
    STZ dpos : STZ ddir
    LDX place : LDA driftn,X : BPL pt_noclock
    LDA #1 : JSR hands
.pt_noclock
    BANK 5
    JSR props
    BANK 7
    LDX #1
.pl_l
    LDA est,X : BEQ pl_n
    LDA ekind,X : CMP #SOLID : BNE pl_n
    STX ri : JSR getbox : JSR ledge : LDX ri
.pl_n
    INX : CPX #N : BNE pl_l
    LDX ncords : BEQ pl_nocord
.pl_cord
    LDA cordx,X : STA dx : LDA cordy,X : STA dy
.pl_down
    STX ri
    JSR dotaddr
    LDA ra : STA scr : LDA ra+1 : CLC : ADC #&50 : STA scr+1
    LDA #Y_CORD : STA dc : JSR dotplot
    LDX ri
    INC dy : LDA dy : CMP cordz,X : BCC pl_down
    DEX : BNE pl_cord
.pl_nocord
    BANK 5
    JSR getsling
    LDA #SLING : STA ekind : LDA slx : STA exi : LDA sly : CLC : ADC #14 : STA eyi
    LDA #7 : STA st_bank+1
    LDX #0 : JSR stamp
    LDA #4 : STA st_bank+1
    RTS

\ Fill box rl-rr, rt-rb with the place's tile: gbuf+232 has eight lines of two bytes, then two for the top
.ledge
    JSR regrect
    LDA ra : STA scr : LDA ra+1 : CLC : ADC #&50 : STA scr+1
    LDA rh : STA rows
    LDX #232+16
.le_row
    LDA rows : CMP #1 : BNE le_not
    LDX #232+20                         \ the last line is black
.le_not
    LDA rw : STA tries
    LDY #0
.le_b
    LDA tries : CMP rw : BEQ le_first
    LDA gbuf,X : JMP le_l
.le_first
    LDA gbuf,X : AND #&55 : ORA #&80
.le_l
    PHA : LDA tries : CMP #1 : BNE le_r
    PLA : AND #&AA : ORA #&40 : PHA
.le_r
    PLA : STA (scr),Y
    TXA : EOR #1 : TAX
    TYA : CLC : ADC #8 : TAY : BCC le_same
    INC scr+1                           \ past 32 bytes along
.le_same
    DEC tries : BNE le_b
    LDA rw : CMP #33 : BCC le_short
    DEC scr+1
.le_short
    \ next line: 248, 250, then round the eight
    LDA rh : SEC : SBC rows : TAY : INY
    LDX #232+18
    CPY #1 : BEQ le_x
    TYA : AND #7 : ASL A : ADC #232 : TAX
.le_x
    JSR down : BNE le_row
    RTS

IF XMAS
INCLUDE "src/scores.asm"
ENDIF
INCLUDE "build/hazel.asm"
.hz_end
PRINT "REGION HAZEL interrupt, panel, keys, painting from", ~hz, "to", ~hz_end, "limit", ~&D900
IF XMAS
SAVE "XHAZEL", hz, hz_end, &3000, &3000
ELSE
SAVE "HAZEL", hz, hz_end, &3000, &3000
ENDIF
\ the landscapes, packed: each is loaded when its level starts, and kept in ANDY, 4K of the MOS's own at &8000, over the
\ bottom of any bank when bit 7 of ROMSEL is set
IF XMAS
FOR i, 0, NPLACES-1 : PUTFILE "build/pic"+STR$(i)+".bin", "XP"+STR$(i), &4300 : NEXT
ELSE
FOR i, 0, NPLACES-1 : PUTFILE "build/pic"+STR$(i)+".bin", "P"+STR$(i), &4300 : NEXT
ENDIF
