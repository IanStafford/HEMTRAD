# Thermoelectric coefficient of the electron current with a carrier temperature:
#   J = n mu grad(EFn) + n mu k Delta grad(Te),  Delta = 2.5 F3/2(eta)/F1/2(eta) - eta,
# eta = (EFn - Ec)/kTe (FLOOXS f12/f32 are normalized so F_j -> exp(eta)).
# Boltzmann limit: Delta = 5/2 - eta; degenerate 2DEG: Delta -> 0.
# The F3/2/F1/2 ratio uses eta smoothly clamped at -30 (softplus; the ratio is
# 1 to 1e-13 there) so a large negative Newton excursion can't make it 0/0. A
# max() via abs() has a kink that made Newton cycle where eta crosses -30.
proc ElecDelta {} {
    global k q
    set eta "((Qfn-Econd)/($k*ETemp/$q))"
    set etac "(-30.0+log(1.0+exp($eta+30.0)))"
    return "(2.5*f32($etac)/f12($etac)-$eta)"
}

# Sign of the transport term in the continuity equations ("+" for the old form when
# called with "+", flipped with tranSign 1); see tranSign below.
proc TranSign {old} {
    global tranSign
    if {[info exists tranSign] && $tranSign} { return [expr {$old eq "+" ? "-" : "+"}] }
    return $old
}

# srhSwitch (default unset = unchanged): name of a data field that multiplies the SRH term, so a
# driver can switch SRH on mid-run (drivers/seeIV.tcl srhAtStrike; Ian OK 2026-12-19)
proc SrhSw {} {
    global srhSwitch
    if {[info exists srhSwitch]} { return "$srhSwitch*" }
    return ""
}

proc ElecContinuity {Mat} {
    global Vt eTemp etStats etThermo etThermoJ srhTau seeGenExpr srhSwitch

    pdbSetDouble $Mat Qfn Rel.Error 1.0e-2
    pdbSetDouble $Mat Qfn Abs.Error 1.0e-2
    pdbSetDouble $Mat Qfn DampValue 0.1

    # tranSign (default 0 = old form): FLOOXS reads grad(S) as div(coef*grad S), so the transport
    # term here has the opposite sign to dn/dt = div(mu n grad Qfn) - R (FLOOXS's own decks write
    # ddt(Elec) - mob*Elec*grad(Qfn)). Steady state is unaffected; a transient is anti-diffusive.
    # tranSign 1 flips the transport (and thermoelectric) term to FLOOXS's form; recombination
    # keeps the sign of ddt and generation the opposite. DC solutions are unchanged; the
    # contact fluxes change sign. (A unary minus on ddt, -ddt(Elec), was tried first: the
    # control ran but any strike failed its first step at every dt.)
    set eqn "ddt(Elec) [TranSign +] ([pdbDelayDouble $Mat Elec mob]) * (Elec+1.0e2) * grad(Qfn)"
    # srhTau (s, default off; Ian OK 2026-10-29 for the single-event transient): SRH
    # recombination R = n p / (tau (n + p)) with n1 = p1 = ni neglected (ni ~ 1e-10 cm^-3
    # in GaN), added with the sign of ddt in both continuity equations
    if {[info exists srhTau]} { append eqn " + [SrhSw]Elec*Hole/($srhTau*(Elec+Hole+1.0e-10))" }
    # seeGenExpr (cm^-3 s^-1, default off): pair generation G (heavy-ion strike, drivers/seeIV.tcl),
    # with the sign opposite to recombination
    if {[info exists seeGenExpr]} { append eqn " - ($seeGenExpr)" }
    if {$eTemp && $etStats && $etThermo && $etThermoJ} {
        # thermal diffusion (Seebeck) part of the current, consistent with
        # electron statistics at ETemp. Uses Elec without the 1e2 floor: n*Delta
        # -> 0 in depletion, where Delta ~ -eta is large
        append eqn " [TranSign +] ([pdbDelayDouble $Mat Elec mob]) * Elec * 8.617e-5 * [ElecDelta] * grad(ETemp)"
    }
    pdbSetString $Mat Qfn Equation $eqn

    set e "([pdbDelayDouble $Mat Elec Ec])"
    solution add name=Econd solve $Mat const val = ($e)

    # electron statistics at the electron temperature ETemp (constant 300 K
    # unless the eTemp lever solves it); etStats 0 keeps them at the lattice Temp
    global etStats k q carFloor
    if {$etStats} {
        set VtE "($k*ETemp/$q)"
        set Nc "([pdbDelayDouble $Mat Elec Nc]) * exp(1.5*log(ETemp/Temp))"
    } else {
        set VtE $Vt
        set Nc "([pdbDelayDouble $Mat Elec Nc])"
    }
    set e "$Nc * f12( -(Econd-Qfn) / ($VtE) )"
    # carFloor (cm^-3, default off): tiny additive floor on the density, a floating-point
    # guard for fully depleted regions (Ian approved 2026-10-29); 1e-100 is physically zero
    if {[info exists carFloor]} { set e "($e + $carFloor)" }
    solution add name=Elec solve $Mat const val = "($e)"
}

proc HoleContinuity {Mat} {
    global Vt carFloor srhTau seeGenExpr srhSwitch

    pdbSetDouble $Mat Qfp Rel.Error 1.0e-2
    pdbSetDouble $Mat Qfp Abs.Error 1.0e-2
    pdbSetDouble $Mat Qfp DampValue 0.1

    set eqn "ddt(Hole) [TranSign -] ([pdbDelayDouble $Mat Hole mob]) * (Hole+1.0e2) * grad(Qfp)"
    if {[info exists srhTau]} { append eqn " + [SrhSw]Elec*Hole/($srhTau*(Elec+Hole+1.0e-10))" }
    # seeGenExpr (cm^-3 s^-1, default off): pair generation G (heavy-ion strike, drivers/seeIV.tcl),
    # with the sign opposite to recombination
    if {[info exists seeGenExpr]} { append eqn " - ($seeGenExpr)" }
    pdbSetString $Mat Qfp Equation $eqn

    set e "([pdbDelayDouble $Mat Hole Ev])"
    solution add name=Eval solve $Mat const val = ($e)

    set e "([pdbDelayDouble $Mat Hole Nv]) * f12( -(Qfp - Eval) / ($Vt) )"
    if {[info exists carFloor]} { set e "($e + $carFloor)" }
    solution name=Hole solve $Mat const val = "($e)"
}

