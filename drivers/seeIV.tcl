# Single-event transient (heavy-ion strike) on the calibrated HEMT deck (written on branch
# explore/rad-model, merged to main 2026-11-04; plan kb/results/see-plan.md). Run per task by
# sweeps/radIV.slurm with DRV=seeIV.
#
# 1. DC steady state at the strike bias (Vg_bias, then Vd_bias; no traps: the trap model is on
#    with an empty trap density, see the numerics note below).
# 2. Strike along a vertical ion track at y = seeY0, two methods (seeMethod):
#    gen (default): pair generation G = dN(x,y) * exp(-((t-t0)/tau)^2)/(tau sqrt(pi)) in both
#      continuity equations (seeGenExpr, Continuity.tcl), t0 = 3 tau, tau = seeGenTau; the
#      transient starts from the converged DC state and the solver builds the plasma.
#    qf (kept for the record, does not converge): inject the plasma at t = 0 by resetting the
#      quasi-Fermi levels:
#      n = n_ss + dN, p = p_ss + dN,  Qfn = Econd + Vt*F12inv(n/Nc), Qfp = Eval - Vt*F12inv(p/Nv)
#    F12inv is Nilsson's closed form (<0.5% vs FLOOXS f12 for eta -30..25). Equal dN keeps
#    the charge neutral, so Poisson is consistent at t = 0. It does not run: FLOOXS's device
#    transient is TR-BDF2 (fixed), and the TR stage enforces F_new = -F_old on rows with no
#    effective time term (carrier-free regions), so from the reset state no first step
#    converges at any dt (down to 1e-75 s), even for a 1e-4 strike.
#    dN(x,y) = seePairs/(seeWeff*sqrt(2 pi)*seeSigma) * exp(-(y-y0)^2/(2 sigma^2)) for
#    seeXmin <= x <= seeXmax in GaN/AlGaN: a 2D slab of the track's charge per unit
#    depth spread over an effective width seeWeff (the 2D-normalisation lever).
# 3. Transient to seeTend with log-growing steps; terminal currents every step.
#
# Outputs (prefix $tag): <tag>_see.csv (t, then Qfn/Qfp/DevPsi flux per contact, A/um),
# <tag>_summary.txt, <tag>_cuts_<k>.txt (Elec, Hole, DevPsi along y at x 0.016 / 0.5 um, one per
# seeCutTimes entry), <tag>_map_<k>.vtk / <tag>_map_dc.vtk (+ .txt with the time; seeMapTimes, seeMapDC).
# seeStrike 0 runs the same transient without injection (control). seeInjectOnly 1 (unset = 0)
# stops after the injection and its checks, before the transient.
# Log: "SEEIV DONE tag=<tag>" at the end ("SEEIV INJECT-ONLY DONE" with seeInjectOnly); a failed
# ramp prints "RAMP GAVE UP" and stops with a Tcl error; a transient that stops early writes
# "transient stopped: ..." to the summary and still ends in SEEIV DONE.

if {![info exists tag]}        { set tag see }
if {![info exists deviceDeck]} { set deviceDeck rfdevice.tcl }
if {![info exists mobModel]}   { set mobModel field }
if {![info exists eTemp]}      { set eTemp 0 }
if {![info exists dampValue]}  { set dampValue 0.05 }
if {![info exists retryDepth]} { set retryDepth 6 }
if {![info exists Vg_bias]}    { set Vg_bias -10.0 }
if {![info exists Vd_bias]}    { set Vd_bias 28.0 }
if {![info exists Vd_rampStep]} { set Vd_rampStep 1.0 }
# strike
if {![info exists seeStrike]}  { set seeStrike 1 }
if {![info exists seeY0]}      { set seeY0 1.0 }      ;# um, strike position along the channel
if {![info exists seeSigma]}   { set seeSigma 0.05 }  ;# um, track radius (Gaussian sigma)
if {![info exists seeWeff]}    { set seeWeff 1.0 }    ;# um, effective width of the 2D slab
if {![info exists seePairs]}   { set seePairs 4.3e10 } ;# pairs/cm along the track (Au 2256 MeV, ~41 keV/nm, ~9.5 eV/pair)
if {![info exists seeMethod]}  { set seeMethod gen }
if {![info exists seeGenTau]}  { set seeGenTau 1.0e-12 } ;# s, Gaussian width of the generation pulse
# seeXmin (um): the track's top. gen: 0, the whole AlGaN and GaN. qf: 0.0155, just below the
# AlGaN/GaN interface (x 0.015): Qfn/Qfp are continuous there (an interface condition with no
# time term), and an injection that sets each side from its own Nc/Ec breaks it, so no time
# step converges. That leaves out the 15 nm AlGaN (~1% of the track).
if {![info exists seeXmin]}    { set seeXmin [expr {$seeMethod eq "qf" ? 0.0155 : 0.0}] }
if {![info exists seeXmax]}    { set seeXmax 1.4 }    ;# um, GaN:Fe buffer thickness (SiC below is not in the deck)
if {![info exists seeTinit]}   { set seeTinit 1.0e-15 }
if {![info exists seeTend]}    { set seeTend 1.0e-9 }
if {![info exists seeUserStep]} { set seeUserStep 0.0 } ;# 0 = no cap on the time step
if {![info exists seeCutTimes]} { set seeCutTimes {1e-13 1e-12 1e-11 1e-10 1e-9 1e-8 1e-7} }
# seeMapTimes (s, default none): at each listed time (and at the DC state when seeMapDC 1) write the
# whole 2D state as <tag>_map_<k>.vtk (struct vtk=, XML) with the carrier current densities in A/cm^2,
# JnX/JnY/JnMag and JpX/JpY/JpMag = q mu n grad(Qfn) and q mu p grad(Qfp) (Qfn, Qfp are the Fermi levels
# in V; with tranSign 1 these are the flux terms of Continuity.tcl, same mobility expressions), and the
# densities MapN, MapP (cm^-3). For Fig. 5-style maps (analysis/plot_seeMaps.py).
if {![info exists seeMapTimes]} { set seeMapTimes {} }
if {![info exists seeMapDC]}    { set seeMapDC 0 }
# srhAtStrike (default 0 = unchanged): with srhTau set, leave SRH out of the DC ramp and switch it on
# at the strike (t = 0) through the field SrhOn (model/Continuity.tcl srhSwitch). The HighK off-state
# ramp to 28 V fails with SRH on (seeDecay28, Dec 19); Ian OK 2026-12-19.
if {![info exists srhAtStrike]} { set srhAtStrike 0 }
if {$srhAtStrike && [info exists srhTau]} { set srhSwitch SrhOn }
# Numerics as in radIV's stress (which reaches Vd 28 V, job 48182110): the trap model is
# on with an empty trap density (TrapN = 1e-30*(1+x^2), physically no traps) and the
# overflow-safe occupancy. With trapEn 0 the off-state drain ramp diverges in Qfn/Qfp
# above Vd ~8-10 V even with matched DevPsi tolerances (job 48241815).
if {![info exists trapEn]}    { set trapEn 1 }
if {![info exists trapShape]} { set trapShape field }
if {![info exists occSafe]}   { set occSafe 1 }
# Continuity time terms with the sign that matches the deck's transport term (Continuity.tcl);
# with the old form even the no-strike control can't take a 1 fs step
if {![info exists tranSign]}  { set tranSign 1 }

if {![info exists modelDir]} {
    if {[file exists GaN_modelfile_masterD]} { set modelDir . } elseif {[file isdirectory model]} { set modelDir model } else { set modelDir [file join [file dirname [info script]] .. model] }
}
if {$seeStrike && $seeMethod eq "gen"} {
    set seeT0 [expr {3.0 * $seeGenTau}]
    set seeGenExpr "SeeGenOn*SeeDN*exp(-((time-$seeT0)/$seeGenTau)*((time-$seeT0)/$seeGenTau))/($seeGenTau*1.7724538509)"
}
source [file join $modelDir GaN_modelfile_masterD]
source [file join $modelDir $deviceDeck]
# track profile (cm^-3, total pairs per unit depth / seeWeff); SeeDN and the generation
# switch exist before device init (FLOOXS folds fields into the equations there; the switch
# starts at ~0 with a spatial variation so it is not folded as a constant)
set sem "(Material(GaN)+Material(AlGaN))"
set N0 [expr {$seePairs / ($seeWeff * 1.0e-4 * sqrt(2.0 * 3.14159265358979) * $seeSigma * 1.0e-4)}]
set dN "($N0*exp(-((y-($seeY0))*(y-($seeY0)))/(2.0*$seeSigma*$seeSigma))*(x>=$seeXmin)*(x<=$seeXmax)*$sem)"
sel z=$dN name=SeeDN
sel z=1.0e-30*(1.0+x*x) name=SeeGenOn
if {[info exists srhSwitch]} { sel z=1.0e-30*(1.0+x*x) name=SrhOn }
foreach m {GaN AlGaN Nitride} { pdbSetDouble $m DevPsi DampValue $dampValue }
pdbSetDouble GaN Qfn DampValue $dampValue
pdbSetDouble GaN Qfp DampValue $dampValue
if {[info exists qfnAbs]} { foreach m {GaN AlGaN} { pdbSetDouble $m Qfn Abs.Error $qfnAbs } }
# DevPsi tolerances 0.1 in GaN/AlGaN, as radIV has them (read when the solver is built, i.e.
# before device init). Added for seeSmoke1 (job 48227316), whose drain ramp crawled, on the
# reading that without traps these stay at FLOOXS's 1e-6 default. But Poisson.tcl (proc
# Poisson, called by the model file for GaN and AlGaN) already sets 0.1 whatever trapEn is,
# so this line looks redundant; it is kept because it is harmless. The crawl may have been the
# trapEn-0 divergence described above (job 48241815); recheck before relying on this rationale.
foreach m {GaN AlGaN} { pdbSetDouble $m DevPsi Abs.Error 1.0e-1; pdbSetDouble $m DevPsi Rel.Error 1.0e-1 }
Initialize
device init

# Bias steps: TryBias, Reach and Ramp with store/restore and bisection, shared with radIV.tcl in biasRetry.tcl next
# to this file (sweeps/radIV.slurm copies it into the task folder). seeIV sets no useTraps, so a step is a plain
# solve with a bare device store / device restore, as in seeIV's own copy before 2026-12-03.
source [file join [file dirname [info script]] biasRetry.tcl]
proc Flux {c s} {
    if {[catch {set f [contact name=$c sol=$s flux]}]} { return nan }
    return $f
}
# current-density fields and a VTK snapshot (seeMapTimes); mobility as in Continuity.tcl
proc MapDump {f t} {
    foreach {car qf mob} {n Qfn Elec p Qfp Hole} {
        # one sel per material and per step: the field-dependent electron mobility written out for both
        # materials in one expression overflows FLOOXS's parser buffer ("buffer overflow detected")
        sel z=([pdbDelayDouble GaN $mob mob]) name=MapMuG
        sel z=([pdbDelayDouble AlGaN $mob mob]) name=MapMuA
        sel z=1.602177e-19*(MapMuG*Material(GaN)+MapMuA*Material(AlGaN))*$mob name=MapQMuN
        set J "J$car"
        sel z=MapQMuN*gradx($qf) name=${J}X
        sel z=MapQMuN*grady($qf) name=${J}Y
        sel z=sqrt(${J}X*${J}X+${J}Y*${J}Y) name=${J}Mag
    }
    # the carrier densities themselves: struct vtk writes the const solutions Elec/Hole as placeholders
    sel z=Elec name=MapN
    sel z=Hole name=MapP
    struct vtk=$f
    set m [open $f.txt w]
    puts $m "t $t"
    close $m
}

set sf [open ${tag}_summary.txt w]
puts $sf "deck $deviceDeck Vg $Vg_bias Vd $Vd_bias strike $seeStrike method $seeMethod tau $seeGenTau y0 $seeY0 sigma $seeSigma Weff $seeWeff pairs/cm $seePairs x $seeXmin..$seeXmax"
flush $sf

# 1. DC steady state at the strike bias
if {![Ramp G 0.0 $Vg_bias 0.5]} { puts $sf "gate ramp failed"; close $sf; error "gate ramp" }
if {![Ramp D 0.0 $Vd_bias $Vd_rampStep]} { puts $sf "drain ramp failed"; close $sf; error "drain ramp" }
set contacts {S D G FP B}
set line "DC"
foreach c $contacts { foreach s {Qfn Qfp} { append line " $c.$s=[Flux $c $s]" } }
puts $sf $line; flush $sf
if {$seeMapDC} { MapDump ${tag}_map_dc.vtk 0.0 }

# 2. inject the plasma (and switch SRH on first with srhAtStrike)
if {[info exists srhSwitch]} {
    sel z=1.0+1.0e-30*x*x name=SrhOn
    puts $sf "SRH on at the strike (srhAtStrike, tau $srhTau s)"
    flush $sf
}
if {$seeStrike && $seeMethod eq "gen"} {
    sel z=1.0+1.0e-30*x*x name=SeeGenOn
    puts $sf "generation on: peak dN [format %.4e $N0] /cm3, t0 $seeT0 s, tau $seeGenTau s"
    flush $sf
} elseif {$seeStrike} {
    # qf method: kept for the record; no first transient step converges after this reset
    # (header, kb/results/see-plan.md)
    set other "(1.0-$sem)"
    set Nc "(([pdbDelayDouble GaN Elec Nc])*Material(GaN)+([pdbDelayDouble AlGaN Elec Nc])*Material(AlGaN)+$other)"
    set Nv "(([pdbDelayDouble GaN Hole Nv])*Material(GaN)+([pdbDelayDouble AlGaN Hole Nv])*Material(AlGaN)+$other)"
    sel z=Qfn name=QfnSS
    sel z=Qfp name=QfpSS
    sel z=Elec name=ElecSS
    sel z=Hole name=HoleSS
    # Nilsson inverse of the normalised F1/2: eta(u) = ln u/(1-u^2) + v/(1+(0.24+1.08 v)^-2),
    # v = (3 sqrt(pi) u/4)^(2/3). Built in stages through data fields: the expression written
    # out in one sel overflows FLOOXS's parser buffer ("buffer overflow detected", seeSmoke3).
    sel z=$Nc name=SeeNc
    sel z=$Nv name=SeeNv
    set Vt "($k*Temp/$q)"
    foreach {car ss nfld sgn edge sol} {Elec ElecSS SeeNc + Econd Qfn Hole HoleSS SeeNv - Eval Qfp} {
        sel z=(($car+SeeDN)/$nfld+1.0e-280) name=SeeU
        sel z=exp((2.0/3.0)*log(1.329340388*SeeU)) name=SeeV
        sel z=(log(SeeU)/(1.0-SeeU*SeeU+1.0e-9)+SeeV/(1.0+1.0/((0.24+1.08*SeeV)*(0.24+1.08*SeeV)))) name=SeeEta
        # Nilsson is good to ~0.4%; on a 3e19 plasma that leaves ~1e17 cm^-3 of net charge
        # (Poisson kick, first transient step never converged). Two Newton steps on
        # ln f12(eta) = ln u with FLOOXS's own f12 make n and p exact for the model.
        for {set it 0} {$it < 2} {incr it} {
            sel z=((log(f12(SeeEta))-log(SeeU))/((log(f12(SeeEta+0.01))-log(f12(SeeEta-0.01)))/0.02)) name=SeeDEta
            sel z=(SeeEta-SeeDEta) name=SeeEta
        }
        # only where the plasma is (SeeDN > 1 cm^-3): elsewhere keep the steady-state Qfn/Qfp,
        # since the round trip breaks where n or p underflows (p ~ 0 in the AlGaN gave Qfp
        # ~644 Vt off, and again no time step converged)
        set inj "($sem*(SeeDN>1.0))"
        sel z=($inj*($edge${sgn}$Vt*SeeEta)+(1.0-$inj)*${sol}SS) name=$sol
    }
    sel z=Elec-ElecSS name=dElecChk
    sel z=SeeDN name=z
    puts $sf "injected peak dN [lindex [peak GaN] 1] /cm3 (N0 $N0)"
    sel z=dElecChk
    puts $sf "check: peak Elec - Elec_ss after reset [lindex [peak GaN] 1] /cm3 (should be ~ peak dN)"
    sel z=Hole-HoleSS
    puts $sf "check: peak Hole - Hole_ss after reset [lindex [peak GaN] 1] /cm3 (should be ~ peak dN)"
    # net charge change, both signs, per semiconductor (0 for a neutral injection)
    foreach m {GaN AlGaN} {
        sel z=(Hole-HoleSS)-(Elec-ElecSS)
        set pk [lindex [peak $m] 1]
        sel z=(Elec-ElecSS)-(Hole-HoleSS)
        puts $sf "check: $m max d(p-n) $pk, max d(n-p) [lindex [peak $m] 1] /cm3"
    }
    flush $sf
}
if {[info exists seeInjectOnly] && $seeInjectOnly} { close $sf; puts "SEEIV INJECT-ONLY DONE tag=$tag"; return }

# 3. transient
set cf [open ${tag}_see.csv w]
set hdr "t"
foreach c $contacts { foreach s {Qfn Qfp DevPsi} { append hdr ",$c.$s" } }
puts $cf $hdr
set ::cutTimes [lsort -real $seeCutTimes]
set ::cutK 0
set ::mapTimes [lsort -real $seeMapTimes]
set ::mapK 0
proc LogStep {} {
    global cf contacts tag
    sel z=Time
    set t [lindex [peak GaN] 1]
    set line $t
    foreach c $contacts { foreach s {Qfn Qfp DevPsi} { append line ",[Flux $c $s]" } }
    puts $cf $line; flush $cf
    while {$::cutK < [llength $::cutTimes] && $t >= [lindex $::cutTimes $::cutK]} {
        set c2 [open ${tag}_cuts_$::cutK.txt w]
        puts $c2 "# t = $t"
        foreach fld {Elec Hole DevPsi} {
            sel z=$fld
            foreach xc {0.016 0.5} { puts $c2 "# $fld along y at x = $xc"; if {[catch {puts $c2 [print1d xv=$xc]}]} { puts $c2 "{ cut failed }" } }
        }
        close $c2
        incr ::cutK
    }
    while {$::mapK < [llength $::mapTimes] && $t >= [lindex $::mapTimes $::mapK]} {
        MapDump ${tag}_map_$::mapK.vtk $t
        incr ::mapK
    }
}
if {$seeUserStep > 0.0} {
    set rc [catch {device time=$seeTend t.init=$seeTinit userstep=$seeUserStep movie= {LogStep}} msg]
} else {
    set rc [catch {device time=$seeTend t.init=$seeTinit movie= {LogStep}} msg]
}
if {$rc} {
    puts $sf "transient stopped: $msg"
} else {
    puts $sf "transient done to $seeTend"
}
close $cf
puts $sf "done"
close $sf
puts "SEEIV DONE tag=$tag"
