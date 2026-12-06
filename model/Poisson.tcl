proc Poisson {Mat} {
    global VtRoom k q eps0
    pdbSetDouble $Mat DevPsi DampValue $VtRoom
    pdbSetDouble $Mat DevPsi Abs.Error 1.0e-1
    pdbSetDouble $Mat DevPsi Rel.Error 1.0e-1

    set eqn "- ($eps0 * [pdbDelayDouble $Mat DevPsi RelEps] * grad(DevPsi) / $q) + Doping - IonAcceptor - Elec + Hole"
    solution name=IonAcceptor solve $Mat const val = 0.0
    # fillSmooth: TrapLive exists wherever IonAcceptor does (0 unless IonizedAcceptor redefines it), for CaptureTraps
    global fillSmooth
    if {[info exists fillSmooth] && $fillSmooth > 0.0} { solution name=TrapLive solve $Mat const val = 0.0 }
    pdbSetString $Mat DevPsi Equation $eqn
}

proc InsPoisson {Mat} {
    global VtRoom k q eps0

    pdbSetDouble $Mat DevPsi DampValue $VtRoom
    pdbSetDouble $Mat DevPsi Abs.Error 1.0e-2
    pdbSetDouble $Mat DevPsi Rel.Error 1.0e-2
    set eqn "- ($eps0 * [pdbDelayDouble $Mat DevPsi RelEps] * grad(DevPsi) / $q) + Doping" 
    pdbSetString $Mat DevPsi Equation $eqn
}

# Static trap charge in an insulator (no carriers or Qfn there, so no Fermi or
# hot-electron occupancy): sign = -1 puts the traps in fully filled (-q*Ntrap),
# +1 as fixed positive charge (+q*Ntrap, e.g. trapped holes). Rebuilds the
# InsPoisson equation with the extra term.
proc InsTrapCharge {Mat Ntrap sign} {
    global q eps0
    set eqn "- ($eps0 * [pdbDelayDouble $Mat DevPsi RelEps] * grad(DevPsi) / $q) + Doping + ($sign) * ($Ntrap)"
    pdbSetString $Mat DevPsi Equation $eqn
}

# Acceptor trap: neutral when empty, -q when filled with an electron.
# IonAcceptor = Ntrap * f, where f is the electron occupancy of a level Etrap
# below Econd (Gaussian energy spread Efwhm via 3-point Gauss-Hermite).
# The Poisson equation subtracts IonAcceptor as negative charge.
# occTerm w a g = w / (1 + g*exp(a)): one Fermi-occupancy term with exponent a.
# occSafe 1 (lever, default off) writes it as w*exp(-a)/(exp(-a) + g): mathematically
# identical, but it tends to 0 instead of evaluating exp(+a) when a is large and
# positive. Off-state stress above Vd ~17.7 V puts Qfn ~18 V below the trap level in
# the deep buffer, (Et - Qfn)/Vt > 709, and exp(a) = inf gave inf/inf in the
# derivative ("computed a nan or infinite", jobs 48125435-48161617). The form only
# needs a > -709 (Qfn < Et + 18 V), true here. (A min(a,700) cap via abs() was tried
# first, job 48174580, and slowed Newton ~10x; not used.)
proc occTerm {w a g} {
    global occSafe
    if {[info exists occSafe] && $occSafe} { return "($w * exp(-($a)) / (exp(-($a)) + $g))" }
    return "($w / (1.0 + $g * exp( $a )))"
}

proc IonizedAcceptor {Mat Ntrap Etrap Efwhm {g 2.0}} {
    global k q hotEb

    set Vt ($k*Temp/$q)
    pdbSetDouble $Mat DevPsi DampValue $Vt
    pdbSetDouble $Mat DevPsi Abs.Error 1.0e-1
    pdbSetDouble $Mat DevPsi Rel.Error 1.0e-1

    # Hot-electron capture over a barrier hotEb: capture ~ exp(-hotEb/kTe) while
    # emission stays at the lattice T, which is the same as lowering the trap
    # level by hotEb*(1 - T/Te). TeTrap is a data field set by UpdateTe; with
    # TeTrap = T this is plain Fermi-level occupancy.
    set Et "(Econd - $Etrap - $hotEb * (1.0 - Temp / TeTrap))"

    # f(E) = 1 / (1 + g*exp((E - Qfn)/Vt)), trap level E = Et
    if {$Efwhm == 0.0} {
        set occ [occTerm 1.0 "($Et - Qfn) / ($Vt)" $g]
    } else {
        set esig [expr $Efwhm/2.355]
        set Off  [expr sqrt(3.0)*$esig]
        set e1 [occTerm (1.0/6.0) "($Et + $Off - Qfn) / ($Vt)" $g]
        set e2 [occTerm (2.0/3.0) "($Et - Qfn) / ($Vt)" $g]
        set e3 [occTerm (1.0/6.0) "($Et - $Off - Qfn) / ($Vt)" $g]
        set occ "($e1 + $e2 + $e3)"
    }
    # TrapFrozen / FrozenFlag are data fields (read at solve time), so the
    # trapped charge can be switched between live and frozen without device init.
    # When not frozen the charge is max(TrapFrozen, live): TrapFrozen is ~0 after
    # ThawTraps (pure live occupancy), or the charge already captured during a
    # fill-only sweep (FillStep), which the traps can't emit on that time scale.
    set live "(($Ntrap) * $occ)"
    # fillSmooth s (lever, default 0 = the abs() max above, unchanged): the max's kink at TrapFrozen = live
    # can hold Newton in a two-cycle (HighK give-ups at 9-11 V; a looser updateLimit only moved the cycle,
    # kb/numerics/run-cost.md C6). With s > 0 the solved charge uses 0.5*(a + b + sqrt((a-b)^2 + e^2)) with
    # e = s*(a + b): smooth away from a = b = 0, at most s*a above max(a, b) where a = b, and within
    # O(s^2) of max(a, b) away from the crossing. CaptureTraps then records the EXACT max, so the captured
    # charge does not drift over repeated captures (a form that sits below the max, as tried first, leaks
    # by that amount at every capture and removed most of the collapse in a local check).
    # The live occupancy goes into its own const solution TrapLive (also used by CaptureTraps).
    global fillSmooth
    if {[info exists fillSmooth] && $fillSmooth > 0.0} {
        solution name=TrapLive solve $Mat const val = ($live)
        set d "(TrapFrozen - TrapLive)"
        set e "($fillSmooth * (TrapFrozen + TrapLive))"
        set IonAcceptor "FrozenFlag * TrapFrozen + (1.0 - FrozenFlag) * 0.5 * (TrapFrozen + TrapLive + sqrt($d * $d + $e * $e))"
    } else {
        set IonAcceptor "FrozenFlag * TrapFrozen + (1.0 - FrozenFlag) * 0.5 * (TrapFrozen + $live + abs(TrapFrozen - $live))"
    }
    solution name=IonAcceptor solve $Mat const val = ($IonAcceptor)
}

# Freeze the trapped charge at its present value. Deep traps (0.6-0.8 eV) emit
# on a ~s-100s time scale, so after a stress bias the occupancy is fixed for a
# measurement much faster than that (pulsed IV / quick DC sweep).
proc FreezeTraps {} {
    sel z=IonAcceptor name=TrapFrozen
    sel z=1.0+1.0e-30*x*x name=FrozenFlag
}

# Let the traps follow the local Fermi level again (steady state), cold electrons.
proc ThawTraps {} {
    sel z=1.0e-30*(1.0+x*x) name=FrozenFlag
    sel z=1.0e-30*(1.0+x*x) name=TrapFrozen
    ResetTe
}

# Record the present trapped charge as captured: from now on the traps can fill
# further but not empty (no emission) until ThawTraps.
# emitFrac (lever, default off): on each call, that fraction of the charge above the live
# occupancy is released first, a crude emission per step. 1 = no memory, live occupancy.
# fillSmooth (see IonizedAcceptor): record the exact max of TrapFrozen and the live occupancy, not the smoothed
# solved charge, so repeated captures cannot drift.
proc CaptureTraps {} {
    global emitFrac fillSmooth
    set cap IonAcceptor
    if {[info exists fillSmooth] && $fillSmooth > 0.0} {
        set cap "(FrozenFlag*TrapFrozen+(1.0-FrozenFlag)*0.5*(TrapFrozen+TrapLive+abs(TrapFrozen-TrapLive)))"
    }
    if {[info exists emitFrac] && $emitFrac > 0.0} {
        sel z=(1.0-$emitFrac)*$cap+1.0e-30*(1.0+x*x) name=TrapFrozen
    } else {
        sel z=$cap name=TrapFrozen
    }
}

# Local-field electron temperature, Te = T + (2/3) tau v(E) E / (k/q), with
# v(E) = mu E / (1 + mu E / vsat). E is the driving field |grad Qfn| (V/cm), not
# |grad DevPsi|, so the built-in polarization field doesn't heat electrons at
# equilibrium.
# With the eTemp lever on, the target is the solved electron temperature ETemp
# instead (clamped at the lattice T, so cooled electrons don't raise the level).
proc HotTeExpr {} {
    global hotTau hotMu hotVsat kev eTemp
    if {$eTemp} { return "(Temp + 0.5 * (ETemp - Temp + abs(ETemp - Temp)))" }
    set E "sqrt(dot(Qfn,Qfn))"
    set v "($hotMu * $E / (1.0 + $hotMu * $E / $hotVsat))"
    return "(Temp + (2.0/3.0) * $hotTau * $v * $E / $kev)"
}

# Move TeTrap a fraction w of the way to the local-field Te (under-relaxed so
# the trap charge change per solve stays small). Returns the peak Te.
proc UpdateTe {{w 0.5}} {
    sel z=[HotTeExpr] name=TeTarget
    sel z=TeTrap+$w*(TeTarget-TeTrap) name=TeTrap
    sel z=TeTrap
    return [lindex [peak GaN] 1]
}

proc ResetTe {} {
    sel z=Temp+1.0e-12*(1.0+x*x) name=TeTrap
}

# At the present bias, iterate Te <-> device solve until the traps settle.
proc HotStress {{iters 8} {w 0.5}} {
    for {set i 1} {$i <= $iters} {incr i} {
        set te [UpdateTe $w]
        device
        puts "HotStress iter $i peak Te(GaN) = $te K"
    }
}

# One pulse-train bias point of a fill-only sweep: iterate Te <-> device solve,
# keeping every electron captured along the way. Returns the final peak Te.
proc FillStep {{iters 4} {w 0.5}} {
    for {set i 1} {$i <= $iters} {incr i} {
        set te [UpdateTe $w]
        device
        CaptureTraps
    }
    return $te
}
