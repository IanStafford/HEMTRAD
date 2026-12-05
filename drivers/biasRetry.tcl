# Shared bias-step retry for radIV.tcl and seeIV.tcl (2026-12-03, clean-up DRV-12; kb/numerics/retry-bisection.md).
# Not a driver: the two drivers source it from their own folder (drivers/ in the repo; sweeps/radIV.slurm copies
# it into every task folder next to the task driver). Before 2026-12-03 each driver had its own copy of these
# procs; the outputs of both drivers are byte-identical with this file.
#
# A step that fails restores the state stored before it (device store / device restore, which also clears the
# solver queues a failed solve leaves behind, kb/numerics/munmap-crash.md) and is bisected up to retryDepth levels.
# With traps in use (the driver sets ::useTraps 1; radIV) the trap memory TrapFrozen and the trap electron
# temperature TeTrap are saved and restored with the solution, and fill = 1 runs the hot-electron FillStep after the
# solve (::fillIters, ::fillRelax; peak Te to ::te). Without ::useTraps (seeIV) it is a plain store / restore and
# solve. Every converged attempt records its bias in ::lastOK(<contact>).
# Log lines: "RETRY <c> <a> -> <b> failed (depth <d>)", and "RAMP GAVE UP <c> at <v>" when a Ramp stops.
# pulsedIV.tcl and fieldPlate.tcl keep their own variants (the table in kb/numerics/retry-bisection.md).

proc RetryUsesTraps {} { return [expr {[info exists ::useTraps] && $::useTraps}] }
proc SaveState {} {
    if {[RetryUsesTraps]} { sel z=TrapFrozen name=TFsave; sel z=TeTrap name=TEsave }
    device store
}
proc RestoreState {} {
    device restore
    if {[RetryUsesTraps]} { sel z=TFsave name=TrapFrozen; sel z=TEsave name=TeTrap }
}
# One solve at contact c = v; fill = 1 runs the hot-electron FillStep (with traps only). 1 = converged.
proc TryBias {c v {fill 0}} {
    if {[catch {
        contact name=$c supply=$v
        device
        if {$fill && [RetryUsesTraps]} { set ::te [FillStep $::fillIters $::fillRelax] }
    }]} { return 0 }
    set ::lastOK($c) $v
    return 1
}
# Reach contact c = v from the converged vPrev, bisecting on failure. A failed Reach leaves the device at the
# furthest converged bisection point (::lastOK(c)) with the contact set back to the start of the failed step.
proc Reach {c vPrev v depth {fill 0}} {
    SaveState
    if {[TryBias $c $v $fill]} { return 1 }
    puts "RETRY $c $vPrev -> $v failed (depth $depth)"
    RestoreState
    contact name=$c supply=$vPrev
    if {$depth <= 0} { return 0 }
    set mid [expr {0.5 * ($vPrev + $v)}]
    if {![Reach $c $vPrev $mid [expr {$depth - 1}] $fill]} { return 0 }
    return [Reach $c $mid $v [expr {$depth - 1}] $fill]
}
# Ramp contact c from a to b in equal steps of at most st (plain solves), each step by Reach with ::retryDepth.
proc Ramp {c a b st} {
    set n [expr {max(1, int(ceil(abs($b - $a) / $st - 1e-9)))}]
    set prev $a
    for {set i 1} {$i <= $n} {incr i} {
        set v [expr {$a + ($b - $a) * $i / double($n)}]
        if {![Reach $c $prev $v $::retryDepth 0]} { puts "RAMP GAVE UP $c at $v"; return 0 }
        set prev $v
    }
    return 1
}
