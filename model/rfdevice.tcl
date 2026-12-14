# 2D cross-section of the AlGaN/GaN HEMT (kb/device/device-structure.md): a T-gate whose stem stands on 5 nm of
# nitride inside the 50 nm gate nitride, a field plate (FP) above the drain side of the T-gate head, and passMat
# passivation around the head and between the head and the FP. Coordinates in um: x = depth below the AlGaN top
# (x < 0 is the nitride, passivation and metal above it), y = along the channel (gate foot centre at 0, drain side
# positive).
#
# Levers (info exists defaults):
#   passMat   HighK (default, the HfO2 deck) | Nitride (the SiN deck): the material of the three passivation regions
#             above the gate nitride (around the T-gate head, and the layer between the head and the FP).
#             rfdevice_SiN.tcl sets Nitride and sources this file; until 2026-12-03 it was a full copy of it
#             that differed only in those three region lines.
#   fpBoxOld  0 (default) | 1: the FP contact box (see Contacts below)
#   bot2d     buffer depth (um, default 7.5); yCoarse: factor on the y spacing at the device ends (3D comparisons)
#   meshY     extra y mesh lines, {y spacing y spacing ...} (um)
#   fpY0, fpLen  the FP's left edge y and its length (um). Default unset: y 0.285 to 0.725 (length 0.44), the
#             device's FP. Used by drivers/fpSlide.tcl (2026-12-14) to slide the FP between source and drain.
#             2D only; not with fpBoxOld 1.
#   fpSpac    mesh spacing at the two FP edges (um; default 0.01 left, 0.02 right)
#   fpFloat   0 (default) | 1: no FP contact, so the FP metal floats. Metal is solved as InsPoisson with RelEps
#             1e12 (Metal.tcl), so a Metal region without a contact is an equipotential with zero net charge.
#
# Keep in sync with rfdevice3d.tcl (the same cross-section extruded along z): the geometry variables, the
# coordinate table, mesh lines, regions, contact boxes, HEMT_ContactBias and the doping.

if {![info exists passMat]} { set passMat HighK }
if {[lsearch -exact {HighK Nitride} $passMat] < 0} { error "rfdevice.tcl: passMat must be HighK or Nitride, not '$passMat'" }

pdbSetDouble Math iterLimit 300
math device dim=2 col umf none scale

mater add name=Metal
mater add name=Nitride
mater add name=GaN
mater add name=AlGaN
mater add name=HighK alias=highk
mater add name=HighK alias=Highk

math diffuse dim=2 umf none col !scale

# Geometry (um). The names are the original deck's; several do not say what they measure, so each line says it.
# Gtl, Gtr = the gate foot's left and right edges (-0.125, 0.125). Coordinates: the table in HEMT_Struct.
set Gate_Length 0.250   ;# gate foot (stem) length along y
set SourceGate 1.0      ;# foot left edge to the source doping edge (y -1.125); the device edge is SD_Ext further out
set DrainGate 3.16      ;# foot right edge to the drain doping edge (y 3.285); the device edge is SD_Ext further out
set SourceT 0.200       ;# T-gate head overhang on the source side, from the foot's left edge (head from y -0.325)
set DrainT 0.360        ;# T-gate head extent on the drain side, from the foot's right edge (head to y 0.485)
set FP2 0.6             ;# an offset, not a length: the FP's right edge, from the foot's right edge (y 0.725)
set FP_Offset 0.160     ;# the FP's left edge, from the foot's right edge (y 0.285); FP length = FP2 - FP_Offset = 0.44
set SiN_Thick 0.05      ;# gate nitride, AlGaN top to the head bottom (x -0.05..0)
set HPD_Thick 0.100     ;# passivation between the head top and the FP bottom (x -0.30..-0.20)
# FP_Thick is not the FP metal thickness: the FP top is at -(SiN_Thick+HPD_Thick+FP_Thick) = -0.57 and its bottom
# at -(Gate_Thick+HPD_Thick) = -0.30, so the metal is 0.27 um thick.
set FP_Thick 0.420
set Gate_Thick 0.200    ;# the T-gate head top is at x = -Gate_Thick (head x -0.20..-0.05, stem x -0.05..-0.005)
set Al_Thick 0.015 ;# 15nm AlGaN thickness
set GateIns_Thick 0.005 ;# gate insulator: the nitride under the gate stem (x -0.005..0)
set SD_Ext 0.125        ;# the device ends (and the S and D contacts) lie SD_Ext beyond the source and drain doping edges

# The five contact biases and current expressions (G: gate; B: buffer bottom; D, S: drain, source; FP: field
# plate). One copy, called by HEMT_Struct and by radIV.tcl after a struct infile (which clears them).
# rfdevice3d.tcl defines the same proc: keep the two identical.
proc HEMT_ContactBias {} {
    contact name=G current=(Hole_Nitride-Elec_Nitride) voltage supply=0.0
    contact name=B current=(Hole_GaN-Elec_GaN) voltage supply=0.0
    contact name=D current=(Hole_GaN-Elec_GaN) voltage supply=0.0
    contact name=S current=(Hole_GaN-Elec_GaN) voltage supply=0.0
    if {![info exists ::fpFloat] || !$::fpFloat} { contact name=FP voltage supply=0.0 }
}

proc HEMT_Struct { } {
    global Gate_Length Al_Thick SourceGate SourceT DrainGate DrainT FP2 FP_Offset FP_Thick Gate_Thick SiN_Thick HPD_Thick
    global GateIns_Thick SD_Ext passMat

    #Structure definition (AlGaN is Al_Thick = 15 nm, below the ~65 nm critical thickness for relaxation, Ambacher)
    set Mid_Point 0.0
    set Gtl [expr {$Mid_Point - ($Gate_Length/2.0)}]
    set Gtr [expr {$Mid_Point + ($Gate_Length/2.0)}]

    set bot 7.5
    # coarsening levers for 3D comparisons (2026-11-12), default = old mesh: buffer depth and y spacing factor
    if {[info exists ::bot2d]} { set bot $::bot2d }
    set c [expr {[info exists ::yCoarse] ? $::yCoarse : 1.0}]

    # Coordinate table (um), used by the mesh lines, regions and contacts. x, top down:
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
    # FP position and edge spacing levers (fpSlide, 2026-12-14); unset = the values above
    if {[info exists ::fpY0]} {
        if {[info exists ::fpBoxOld] && $::fpBoxOld} { error "rfdevice.tcl: fpY0 does not work with fpBoxOld 1" }
        set yLeftFP $::fpY0
        set yRightFP [expr {$::fpY0 + ([info exists ::fpLen] ? $::fpLen : $FP2 - $FP_Offset)}]
    }
    set sFPL 0.01; set sFPR 0.02
    if {[info exists ::fpSpac]} { set sFPL $::fpSpac; set sFPR $::fpSpac }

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
    line y loc=$yLeftFP spac=$sFPL tag=leftFP
    line y loc=$yDrainT spac=0.01 tag=DrainT
    line y loc=$yRightFP spac=$sFPR tag=rightFP
    line y loc=$yDrain spac=[expr 0.05*$c]
    line y loc=$yRight spac=0.05 tag=right
    # optional local refinement, {y spacing y spacing ...} in um (default none)
    if {[info exists ::meshY]} { foreach {yl sl} $::meshY { line y loc=$yl spac=$sl } }

    #work layers top down, left to right
    region Metal xlo=topFP xhi=bottomFP ylo=leftFP yhi=rightFP

    # passivation between the head and the FP (HPD_Thick)
    region $passMat xlo=bottomFP xhi=topT ylo=left yhi=right

    #t gate layer: passivation, head, passivation
    region $passMat xlo=topT xhi=topGate ylo=left yhi=SourceT
    region Metal xlo=topT xhi=topGate ylo=SourceT yhi=DrainT
    region $passMat xlo=topT xhi=topGate ylo=DrainT yhi=right

    #gate layer: gate nitride, stem, gate insulator under the stem
    region Nitride xlo=topGate xhi=AlGaNTop ylo=left yhi=GateL
    region Metal   xlo=topGate xhi=topGateIns ylo=GateL yhi=GateR
    region Nitride xlo=topGateIns xhi=AlGaNTop ylo=GateL yhi=GateR
    region Nitride xlo=topGate xhi=AlGaNTop ylo=GateR yhi=right

    #AlGaN GaN under gate
    region AlGaN xlo=AlGaNTop xhi=AlGaNBottom ylo=left yhi=right
    region GaN xlo=AlGaNBottom xhi=BBottom ylo=left yhi=right

    init

    set buf 0.001

    #Contacts: boxes (each widened by buf), then the biases (HEMT_ContactBias)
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
    if {![info exists ::fpFloat] || !$::fpFloat} {
        contact name=FP Metal xlo=[expr $xTopFP-$buf] xhi=$fpXhi ylo=[expr $yLeftFP-$buf] yhi=$fpYhi add depth=1.0 width=1.0
    }
    # gate: the stem (x topGate..topGateIns, y GateL..GateR)
    contact name=G Metal xlo=[expr $xTopGate-$buf] xhi=[expr $xGateIns+$buf] ylo=$Gtl yhi=$Gtr add depth=1.0 width=1.0

    # source and drain: the AlGaN at the device ends; buffer: the bottom of the GaN
    contact name=S AlGaN ylo=[expr $yLeft-$buf] yhi=[expr $yLeft+$buf] xlo=[expr 0.0-$buf] xhi=[expr $Al_Thick-$buf] add depth=1.0 width=1.0
    contact name=D AlGaN ylo=[expr $yRight-$buf] yhi=[expr $yRight+$buf] xlo=[expr 0.0-$buf] xhi=[expr $Al_Thick-$buf] add depth=1.0 width=1.0
    contact name=B GaN xlo=[expr $bot-$buf]  xhi=[expr $bot+$buf] ylo=$yLeft yhi=$yRight add depth=1.0 width=1.0

    HEMT_ContactBias

    # Doping (cm^-3), after Heller's Dessis deck (the pfmos_qf method):
    set NA_GaN 8e16    ;# GaN buffer acceptors (p-type)
    set N_bg 1e12      ;# uniform background in every region (Heller: equivalent donor and acceptor doping for traps)
    set N_sdIn 1.0e19  ;# S/D doping at the doping edge, falling off toward the gate
    set N_sdOut 1e18   ;# S/D doping beyond the doping edge, toward the contact
    set sdLat 0.02     ;# lateral fall-off exp(-dy^2/(1.5*sdLat^2)) (um; a Gaussian sigma of 0.017 um)
    set sdDep 0.03     ;# depth fall-off exp(-x^2/(2*sdDep^2)) below the AlGaN top (um)
    #GaN Doping-from Dessis file from Heller-acceptor-p-type
    sel z=-$NA_GaN*Mater(GaN) name=GaN_Doping

    #AlGaN Doping-from Dessis file from Heller-he puts equivalent donor and acceptor doping in region to signify traps
    # (the sel has no material factor, so it is 1e12 everywhere, not only in the AlGaN)
    sel z=$N_bg name=AlGaN_Doping

    #Source and Drain contact doping-from contact to 2DEG like Heller-just to make contacts ohmic
    # le, re = the source and drain doping edges
    set le [expr $Gtl-$SourceGate]
    set re $yDrain
    sel z=($N_sdOut*(y>$re)+(y<=$re)*$N_sdIn*exp(-(y-$re)*(y-$re)/(1.5*$sdLat*$sdLat)))*(exp(-(x*x)/(2.0*$sdDep*$sdDep)))*(x>=0.0) name=Drain_Doping
    sel z=($N_sdOut*(y<$le)+(y>=$le)*$N_sdIn*exp(-(y-$le)*(y-$le)/(1.5*$sdLat*$sdLat)))*(exp(-(x*x)/(2.0*$sdDep*$sdDep)))*(x>=0.0) name=Source_Doping

    #Total doping
    sel z=GaN_Doping+AlGaN_Doping+Drain_Doping+Source_Doping name=Doping

    sel z=0.22 name=AlN_Ratio
}
HEMT_Struct
