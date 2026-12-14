# 3D slice of the HEMT in rfdevice.tcl (2026-11-12, kb/model/3d-plan.md): the same 2D cross-section
# extruded along z (the gate-width direction) over 0..W3d um. Every region spans the full z range
# (a plain extrusion, which avoids FLOOXS's MakeInterfaces failure for uneven 3-material corners).
# The side walls z = 0 and z = W3d are reflecting (zero normal flux), so a track at z = 0 stands for a
# row of tracks spaced 2*W3d apart along the width. Contact current is the total through the slice;
# the driver divides by W3d (deviceDim 3).
# Levers (info exists defaults):
#   passMat   HighK | Nitride   passivation above the gate nitride (HighK deck or SiN deck); any other value stops
#   W3d       slice width (um)
#   zSpac0    z spacing at the track wall z = 0 (um); zSpac1 at z = W3d
#   bot3d     buffer depth (um); the 2D deck uses 7.5
#   yCoarse   factor on the y spacing away from the gate, field plate and drain edge
#   init3d    init options ("quad nogas": bricks, no gas region)
#   meshY     as in rfdevice.tcl
# Keep in sync with rfdevice.tcl: the geometry variables (meanings commented there), the coordinate table, mesh
# lines, regions, contact boxes (here widened by buf along z too), HEMT_ContactBias and the doping. The 2D deck's
# passMat lever is the same lever with the same values (since 2026-12-03; rfdevice_SiN.tcl sets it to Nitride), and
# both decks refuse any other value (this one since 2026-12-05).
if {![info exists passMat]} { set passMat HighK }
if {[lsearch -exact {HighK Nitride} $passMat] < 0} { error "rfdevice3d.tcl: passMat must be HighK or Nitride, not '$passMat'" }
# the 2D deck's FP levers (fpY0, fpLen, fpSpac, fpFloat; fpSlide) are not built here
foreach v {fpY0 fpLen fpSpac fpFloat} { if {[info exists ::$v]} { error "rfdevice3d.tcl: $v is a 2D lever (rfdevice.tcl)" } }
if {![info exists W3d]}     { set W3d 0.5 }
if {![info exists zSpac0]}  { set zSpac0 0.02 }
if {![info exists zSpac1]}  { set zSpac1 0.1 }
if {![info exists bot3d]}   { set bot3d 7.5 }
if {![info exists yCoarse]} { set yCoarse 1.0 }
if {![info exists init3d]}  { set init3d "quad nogas" }

pdbSetDouble Math iterLimit 300
if {![info exists mathDev3d]} { set mathDev3d "col umf none scale" }   ;# 3D device solver; UMFPACK fails above ~50k points
eval math device dim=3 $mathDev3d

mater add name=Metal
mater add name=Nitride
mater add name=GaN
mater add name=AlGaN
mater add name=HighK alias=highk
mater add name=HighK alias=Highk

math diffuse dim=3 umf none col !scale

set Gate_Length 0.250
set SourceGate 1.0
set DrainGate 3.16
set SourceT 0.200
set DrainT 0.360
set FP2 0.6
set FP_Offset 0.160

set SiN_Thick 0.05
set HPD_Thick 0.100
set FP_Thick 0.420
set Gate_Thick 0.200
set Al_Thick 0.015
set GateIns_Thick 0.005 ;# gate insulator under the stem (rfdevice.tcl)
set SD_Ext 0.125        ;# device ends beyond the S/D doping edges (rfdevice.tcl)

# The five contact biases, identical to rfdevice.tcl's proc (radIV.tcl calls it after a struct infile): keep in sync.
proc HEMT_ContactBias {} {
    contact name=G current=(Hole_Nitride-Elec_Nitride) voltage supply=0.0
    contact name=B current=(Hole_GaN-Elec_GaN) voltage supply=0.0
    contact name=D current=(Hole_GaN-Elec_GaN) voltage supply=0.0
    contact name=S current=(Hole_GaN-Elec_GaN) voltage supply=0.0
    if {![info exists ::fpFloat] || !$::fpFloat} { contact name=FP voltage supply=0.0 }
}

proc HEMT_Struct3d { } {
    global Gate_Length Al_Thick SourceGate SourceT DrainGate DrainT FP2 FP_Offset FP_Thick Gate_Thick SiN_Thick HPD_Thick
    global GateIns_Thick SD_Ext
    global passMat W3d zSpac0 zSpac1 bot3d yCoarse init3d
    set P $passMat
    set c $yCoarse
    set Mid_Point 0.0
    set Gtl [expr {$Mid_Point - ($Gate_Length/2.0)}]
    set Gtr [expr {$Mid_Point + ($Gate_Length/2.0)}]
    set bot $bot3d

    # Coordinate table (um), as in rfdevice.tcl. x, top down:
    set xTopFP   [expr 0.0-$SiN_Thick-$HPD_Thick-$FP_Thick] ;# -0.57  FP metal top (tag topFP)
    set xBotFP   [expr 0.0-$Gate_Thick-$HPD_Thick]          ;# -0.30  FP metal bottom, passivation top (bottomFP)
    set xTopT    [expr 0.0-$Gate_Thick]                     ;# -0.20  T-gate head top (topT)
    set xTopGate [expr 0.0-$SiN_Thick]                      ;# -0.05  head bottom, stem top, gate nitride top (topGate)
    set xGateIns [expr 0.0-$GateIns_Thick]                  ;# -0.005 stem bottom, gate insulator top (topGateIns)
    # y, source to drain:
    set yLeft    [expr $Gtl-$SourceGate-$SD_Ext]  ;# -1.25  device left end, S contact (tag left)
    set ySrcT    [expr $Gtl-$SourceT]             ;# -0.325 head left edge (SourceT)
    set yLeftFP  [expr $Gtr+$FP_Offset]           ;#  0.285 FP left edge (leftFP)
    set yDrainT  [expr $Gtr+$DrainT]              ;#  0.485 head right edge (DrainT)
    set yRightFP [expr $Gtr+$FP2]                 ;#  0.725 FP right edge (rightFP)
    set yDrain   [expr $Gtr+$DrainGate]           ;#  3.285 drain doping edge
    set yRight   [expr $Gtr+$DrainGate+$SD_Ext]   ;#  3.41  device right end, D contact (right)

    line x loc=-1.0 spac=0.05 tag=toptop
    line x loc=$xTopFP spac=0.05 tag=topFP
    line x loc=$xBotFP spac=0.05 tag=bottomFP
    line x loc=$xTopT spac=0.025 tag=topT
    line x loc=$xTopGate spac=0.01 tag=topGate
    line x loc=$xGateIns spac=0.001 tag=topGateIns
    line x loc=0.0 spac=0.001 tag=AlGaNTop
    line x loc=$Al_Thick spac=0.001 tag=AlGaNBottom
    line x loc=0.1 spac=0.01
    line x loc=$bot spac=0.25 tag=BBottom

    line y loc=$yLeft spac=[expr 0.05*$c] tag=left
    line y loc=$ySrcT spac=0.03 tag=SourceT
    line y loc=$Gtl spac=0.01 tag=GateL
    line y loc=$Gtr spac=0.005 tag=GateR
    line y loc=$yLeftFP spac=0.01 tag=leftFP
    line y loc=$yDrainT spac=0.01 tag=DrainT
    line y loc=$yRightFP spac=0.02 tag=rightFP
    line y loc=$yDrain spac=[expr 0.05*$c]
    line y loc=$yRight spac=0.05 tag=right
    if {[info exists ::meshY]} { foreach {yl sl} $::meshY { line y loc=$yl spac=$sl } }

    line z loc=0.0 spac=$zSpac0 tag=zlo
    line z loc=$W3d spac=$zSpac1 tag=zhi
    if {[info exists ::meshZ]} { foreach {zl sl} $::meshZ { line z loc=$zl spac=$sl } }

    set Z "zlo=zlo zhi=zhi"
    eval region Metal xlo=topFP xhi=bottomFP ylo=leftFP yhi=rightFP $Z
    eval region $P xlo=bottomFP xhi=topT ylo=left yhi=right $Z
    eval region $P xlo=topT xhi=topGate ylo=left yhi=SourceT $Z
    eval region Metal xlo=topT xhi=topGate ylo=SourceT yhi=DrainT $Z
    eval region $P xlo=topT xhi=topGate ylo=DrainT yhi=right $Z
    eval region Nitride xlo=topGate xhi=AlGaNTop ylo=left yhi=GateL $Z
    eval region Metal   xlo=topGate xhi=topGateIns ylo=GateL yhi=GateR $Z
    eval region Nitride xlo=topGateIns xhi=AlGaNTop ylo=GateL yhi=GateR $Z
    eval region Nitride xlo=topGate xhi=AlGaNTop ylo=GateR yhi=right $Z
    eval region AlGaN xlo=AlGaNTop xhi=AlGaNBottom ylo=left yhi=right $Z
    eval region GaN xlo=AlGaNBottom xhi=BBottom ylo=left yhi=right $Z

    eval init $init3d

    set buf 0.001
    set zb "zlo=[expr -$buf] zhi=[expr $W3d+$buf]"
    # FP contact box (fixed 2026-11-20). The old box (xhi = -(SiN_Thick+HPD_Thick) = -0.15 um,
    # yhi = Gtr+FP_Offset+FP2 = 0.886 um) reached past the FP metal (x topFP..bottomFP = -0.57..-0.30,
    # y leftFP..rightFP = 0.285..0.725) into the T-gate head (x -0.20..-0.05, y to 0.485), so the head's top and
    # upper drain wall were FP contact nodes: at Vg -10 / FP 0 the head's drain corner sat near 0 V instead of the
    # gate potential (kb/results/fp-contact-fix.md). Default: the box matches the FP metal. fpBoxOld 1 rebuilds the
    # old box, only to reproduce pre-2026-11-20 runs.
    if {![info exists ::fpBoxOld]} { set ::fpBoxOld 0 }
    if {$::fpBoxOld} {
        set fpXhi [expr 0.0-$SiN_Thick-$HPD_Thick]
        set fpYhi [expr $Gtr+$FP_Offset+$FP2+$buf]
    } else {
        set fpXhi [expr $xBotFP+$buf]
        set fpYhi [expr $yRightFP+$buf]
    }
    eval contact name=FP Metal xlo=[expr $xTopFP-$buf] xhi=$fpXhi ylo=[expr $yLeftFP-$buf] yhi=$fpYhi $zb add
    eval contact name=G Metal xlo=[expr $xTopGate-$buf] xhi=[expr $xGateIns+$buf] ylo=$Gtl yhi=$Gtr $zb add
    eval contact name=S AlGaN ylo=[expr $yLeft-$buf] yhi=[expr $yLeft+$buf] xlo=[expr 0.0-$buf] xhi=[expr $Al_Thick-$buf] $zb add
    eval contact name=D AlGaN ylo=[expr $yRight-$buf] yhi=[expr $yRight+$buf] xlo=[expr 0.0-$buf] xhi=[expr $Al_Thick-$buf] $zb add
    eval contact name=B GaN xlo=[expr $bot-$buf] xhi=[expr $bot+$buf] ylo=$yLeft yhi=$yRight $zb add

    HEMT_ContactBias

    # doping, as in rfdevice.tcl (meanings commented there)
    set NA_GaN 8e16
    set N_bg 1e12
    set N_sdIn 1.0e19
    set N_sdOut 1e18
    set sdLat 0.02
    set sdDep 0.03
    sel z=-$NA_GaN*Mater(GaN) name=GaN_Doping
    sel z=$N_bg name=AlGaN_Doping
    set le [expr $Gtl-$SourceGate]
    set re $yDrain
    sel z=($N_sdOut*(y>$re)+(y<=$re)*$N_sdIn*exp(-(y-$re)*(y-$re)/(1.5*$sdLat*$sdLat)))*(exp(-(x*x)/(2.0*$sdDep*$sdDep)))*(x>=0.0) name=Drain_Doping
    sel z=($N_sdOut*(y<$le)+(y>=$le)*$N_sdIn*exp(-(y-$le)*(y-$le)/(1.5*$sdLat*$sdLat)))*(exp(-(x*x)/(2.0*$sdDep*$sdDep)))*(x>=0.0) name=Source_Doping
    sel z=GaN_Doping+AlGaN_Doping+Drain_Doping+Source_Doping name=Doping
    sel z=0.22 name=AlN_Ratio
}
HEMT_Struct3d
