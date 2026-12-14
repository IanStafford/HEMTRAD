# Field-plate slide (2026-12-14): the field cross-section of the unirradiated, trap-free device at one off-state
# bias, with the field plate (FP) moved along the channel and either grounded (the FP contact at 0 V, as in the
# device) or floating (no FP contact: the FP metal is an equipotential with zero net charge, rfdevice.tcl fpFloat).
# One run = one FP position and one FP mode; analysis/plot_fpSlide.py turns a set of runs into the GIFs.
#   set fpY0 0.3 ; set fpFloat 1 ; set tag fl_y0.300 ; source drivers/fpSlide.tcl
# Levers (info exists defaults):
#   deviceDeck  rfdevice.tcl (HighK passivation; rfdevice_SiN.tcl for SiN)   tag  fpslide
#   Vg_bias -10, Vd_bias 28 (V): the irradiation stress bias; vgStep 0.5, vdStep 1.0 (V), retryDepth 6
#   fpY0, fpLen, fpFloat, fpSpac: rfdevice.tcl's FP levers (fpSpac defaults to 0.02 here: no fine FP-edge mesh)
#   yCoarse 2 (rfdevice.tcl: coarser y spacing at the device ends), dampValue 0.05, mobModel field, eTemp 0
#   iterLimit (unset = the deck's 300): Newton limit, set before the solver is built, so a failing step gives up
#             sooner and is bisected (solver side only)
#   vdAdapt 1 (default): adaptive drain ramp as radIV's stressAdapt (halve the step on a failure, double it after
#             two successes, up to vdStep; give up below vdStep/2^retryDepth). 0 = fixed vdStep steps, bisected.
#   noHoles 0 (default) | 1: radIV's stressNoHoles (Ian, 2026-10-26, for the off-state stress solve): Qfp frozen at
#             +50 V above x = noHolesX (default 0.1 um), so there are no holes there. Does not work here: in a local
#             test (2026-12-14) Qfp was still solved; the fpSlide sweep does not use it
# No traps (trapEn 0) and no damage: this is the pre-irradiation device.
# Writes <tag>_map.vtk (struct vtk: DevPsi, Elec, Hole, MatID, ...) at the last converged bias and
# <tag>_summary.txt; prints "FPSLIDE DONE" or "FPSLIDE GAVE UP".
if {![info exists deviceDeck]} { set deviceDeck rfdevice.tcl }
if {![info exists tag]}        { set tag fpslide }
if {![info exists Vg_bias]}    { set Vg_bias -10.0 }
if {![info exists Vd_bias]}    { set Vd_bias 28.0 }
if {![info exists vgStep]}     { set vgStep 0.5 }
if {![info exists vdStep]}     { set vdStep 1.0 }
if {![info exists retryDepth]} { set retryDepth 6 }
if {![info exists dampValue]}  { set dampValue 0.05 }
if {![info exists mobModel]}   { set mobModel field }
if {![info exists eTemp]}      { set eTemp 0 }
if {![info exists fpSpac]}     { set fpSpac 0.02 }
if {![info exists yCoarse]}    { set yCoarse 2.0 }
if {![info exists fpFloat]}    { set fpFloat 0 }
if {![info exists vdAdapt]}    { set vdAdapt 1 }
if {![info exists noHoles]}    { set noHoles 0 }
if {![info exists noHolesX]}   { set noHolesX 0.1 }
set trapEn 0
if {![info exists hotTau]} { set hotTau 1.0e-14 }
if {![info exists hotEb]}  { set hotEb 1.0 }

if {![info exists modelDir]} {
    if {[file exists GaN_modelfile_masterD]} { set modelDir . } elseif {[file isdirectory model]} { set modelDir model } else { set modelDir [file join [file dirname [info script]] .. model] }
}
set t0 [clock seconds]
source [file join $modelDir GaN_modelfile_masterD]
source [file join $modelDir $deviceDeck]
foreach m {GaN AlGaN Nitride} { pdbSetDouble $m DevPsi DampValue $dampValue }
pdbSetDouble GaN Qfn DampValue $dampValue
pdbSetDouble GaN Qfp DampValue $dampValue
if {[info exists iterLimit]} { pdbSetDouble Math iterLimit $iterLimit }
Initialize
device init
if {$noHoles} {
    # as radIV StressSolve (stressNoHoles): no holes above noHolesX, Qfp frozen at +50 V there
    solution name=Qfp nosolve
    sel z=50.0*(x<$noHolesX)+1.0e-12*(1.0+x*x) name=Qfp
    device
}

# Move contact c from vPrev to v, bisecting on failure (device store / restore around every attempt).
proc Reach {c vPrev v depth} {
    device store
    if {![catch { contact name=$c supply=$v; device }]} { return 1 }
    puts "RETRY $c $vPrev -> $v failed (depth $depth), bisecting"
    device restore
    contact name=$c supply=$vPrev
    if {$depth <= 0} { return 0 }
    set mid [expr {0.5 * ($vPrev + $v)}]
    if {![Reach $c $vPrev $mid [expr {$depth - 1}]]} { return 0 }
    return [Reach $c $mid $v [expr {$depth - 1}]]
}

# Ramp contact c from 0 to target in steps of st; returns the last converged value.
proc Ramp {c target st} {
    global retryDepth
    set n [expr {int(ceil(abs($target) / $st - 1e-9))}]
    set prev 0.0
    for {set k 1} {$k <= $n} {incr k} {
        set v [expr {($k == $n) ? $target : $k * $st * ($target < 0 ? -1.0 : 1.0)}]
        if {![Reach $c $prev $v $retryDepth]} { puts "FPSLIDE GAVE UP $c at $v (last $prev)"; return $prev }
        set prev $v
    }
    return $prev
}

# Adaptive ramp of contact c from 0 to target (as radIV AdaptiveDrainRamp): halve the step on a failure, double it
# after two successes, up to st; stop when a failed step is <= st/2^retryDepth. Returns the last converged value.
proc AdaptRamp {c target st} {
    global retryDepth
    set sgn [expr {$target < 0 ? -1.0 : 1.0}]
    set h $st
    set hMin [expr {$st / pow(2.0, $retryDepth)}]
    set v 0.0
    set nOK 0
    while {abs($target - $v) > 1e-9} {
        set d [expr {$sgn > 0 ? min($v + $h, $target) : max($v - $h, $target)}]
        device store
        if {![catch { contact name=$c supply=$d; device }]} {
            set v $d
            incr nOK
            if {$nOK >= 2} { set h [expr {min(2.0 * $h, $st)}]; set nOK 0 }
            puts "FPSLIDE $c=$v"
        } else {
            set tried [expr {abs($d - $v)}]
            puts "RETRY $c $v -> $d failed (adaptive step $tried)"
            device restore
            contact name=$c supply=$v
            if {$tried <= $hMin * (1.0 + 1e-9)} { puts "FPSLIDE GAVE UP $c at $d (last $v)"; return $v }
            set h [expr {0.5 * $tried}]
            set nOK 0
        }
    }
    return $v
}

set vg [Ramp G $Vg_bias $vgStep]
set vd 0.0
if {abs($vg - $Vg_bias) < 1e-9} {
    set vd [expr {$vdAdapt ? [AdaptRamp D $Vd_bias $vdStep] : [Ramp D $Vd_bias $vdStep]}]
}
set id [expr {abs([contact name=D sol=Qfn flux])*1.0e6}]
struct vtk=${tag}_map.vtk
set ok [expr {abs($vg - $Vg_bias) < 1e-9 && abs($vd - $Vd_bias) < 1e-9}]
set f [open ${tag}_summary.txt w]
puts $f "tag $tag deviceDeck $deviceDeck fpY0 [expr {[info exists fpY0] ? $fpY0 : {default}}] fpLen [expr {[info exists fpLen] ? $fpLen : {default}}] fpFloat $fpFloat fpSpac $fpSpac yCoarse $yCoarse noHoles $noHoles noHolesX $noHolesX vdAdapt $vdAdapt iterLimit [pdbGetDouble Math iterLimit]"
puts $f "Vg_bias $Vg_bias Vd_bias $Vd_bias Vg_reached $vg Vd_reached $vd ok $ok Id_mA_mm $id wall_s [expr {[clock seconds] - $t0}]"
close $f
if {$ok} { puts "FPSLIDE DONE tag=$tag Vg=$vg Vd=$vd Id=$id" } else { puts "FPSLIDE GAVE UP tag=$tag Vg=$vg Vd=$vd" }
