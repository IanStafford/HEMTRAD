---
title: Retry with store/restore and Vd bisection
tags: [numerics, driver]
date: 2026-12-05
source: drivers/pulsedIV.tcl, drivers/biasRetry.tcl, drivers/radIV.tcl, drivers/seeIV.tcl, drivers/fieldPlate.tcl
---
# Retry: catch + store/restore + Vd bisection

Built into `drivers/pulsedIV.tcl` since 2026-09-27. radIV and seeIV share one copy, `drivers/biasRetry.tcl` (since the clean-up merge, 2026-12-05), and fieldPlate has its own variant (see the table below). In pulsedIV, each Vd point:
1. `SaveState`: `device store`, copy `TrapFrozen` → `TFsave`, `TeTrap` → `TEsave`.
2. `TryPoint`: set Vd, `device`, then `FillStep` (inside `catch`).
3. On failure: `RestoreState` (`device restore`, which also clears the solver queues ([[munmap-crash]]), plus the trap memory fields), then **bisect** the Vd step (`retryDepth` levels, default 5). `retrySubFill` 1 runs the full FillStep at the intermediate substeps, 0 a plain solve there; the measured Vd point always gets FillStep.
4. If bisection fails, try the [[te-ramp]]; if that fails too, print `PULSED GAVE UP at Vd=…` and stop cleanly (no crash).

Output is byte-identical when nothing fails. Log lines: `PULSED Vd=… Id=… peakTe=… retries=N ramps=M`, `RETRY Vd a -> b failed (depth d), bisecting`, `PULSED TERAMP rescued Vd=…`.

Limits: at the runaway, 18/19 round-3 stalls could not step even 0.8 mV past the stall from full current, even with `dampValue` 0.02 and `retryDepth` 7. That is a discontinuous jump, not a step-size problem, and [[te-ramp]] fixes it.

**Step-history dependence (2026-10-13, job 45801978):** after a collapse, each bisection adds accepted solves, and the trap fill and `TeTrap` relaxation are updated once per accepted solve. So a run that bisects more (e.g. with `sweepIterLimit 50`) reaches a different post-collapse Id: late24_t1e-12 gave 0.40 vs 0.13 mA/mm at 0.5 V and 9x at 1 V. Pre-collapse Id is unaffected. Compare post-collapse curves only at the same Vd step and Newton limit ([[levers]]).

## The variants (2026-11-20; radIV and seeIV shared since 2026-12-05)

Four drivers use the retry, from three copies: `pulsedIV.tcl` and `fieldPlate.tcl` carry their own, and `radIV.tcl` and `seeIV.tcl` source `drivers/biasRetry.tcl`. The core is the same in all: `device store`, try the step, on failure `device restore` and reset the contact, then bisect up to `retryDepth` levels. The differences:

| Driver | Contact | Saved with the solution | Substep solves | Fallback | Retry log line | Give-up line | `retryDepth` default |
|---|---|---|---|---|---|---|---|
| `pulsedIV.tcl` (`SaveState`, `RestoreState`, `TryPoint`, `Reach`) | D only | `TrapFrozen`, `TeTrap` | intermediate points: `retrySubFill` (1 = FillStep, 0 = plain solve); the target: the caller's `fill` | [[te-ramp]] (`teRamp 1`) | `RETRY Vd a -> b failed (depth d), bisecting`; counted in `::nRetry` (`retries=N`) | `PULSED GAVE UP at Vd=…` | 5 |
| `radIV.tcl` (`SaveState`, `RestoreState`, `TryBias`, `Reach`, `Ramp` from `biasRetry.tcl`; radIV's own `SolveOK` uses SaveState / RestoreState) | any contact | `TrapFrozen`, `TeTrap` when `useTraps` | the caller's `fill` at every point (like `retrySubFill 1`); FillStep only when `useTraps` | none | `RETRY <c> a -> b failed (depth d)`; not counted | `IDVD GAVE UP`, `IDVG GAVE UP`, `RAMP GAVE UP`; the stress drain ramp stops there (an error only below `Vd_stressMin`) | 6 |
| `seeIV.tcl` (`TryBias`, `Reach`, `Ramp` from `biasRetry.tcl`) | any contact | nothing: seeIV sets no `useTraps`, so SaveState / RestoreState are a bare `device store` / `device restore` | plain solve | none | `RETRY <c> a -> b failed (depth d)` | `RAMP GAVE UP` | 6 |
| `fieldPlate.tcl` (`Reach`) | D only | nothing | plain solve | none | `RETRY Vd a -> b failed (depth d), bisecting` | `FP GAVE UP at Vd=…` | 5 |

- In every variant a failed `Reach` leaves the device at the furthest converged bisection point (the last `device store`), not at the start of the step.
  - `biasRetry.tcl`'s `TryBias` records the bias of every converged attempt in `::lastOK($c)` (in seeIV too, which does not read it). radIV's stress ramp reports `::lastOK(D)` as the Vd actually reached (since 2026-11-13; the old final runs had stopped at 17.66 V and were labelled 17.0).
  - pulsedIV's `TeRampPoint` starts from that point too: its `RestoreState $dPrev` restores the last stored state and only resets the contact to dPrev.
- seeIV runs with `trapEn 1` but an empty trap density (TrapN 1e-30), and fieldPlate with `trapEn 0`, so neither has trap memory to save.
- seeIV's transient is not bisected by the driver; FLOOXS's own time-step control runs it, and a transient that stops early is written to the summary.
- **The shared copy, `drivers/biasRetry.tcl`** ([[cleanup-plan]], DRV-12; written 2026-12-03 on branch `cleanup-dec03`, merged into main as 45b9c31 on 2026-12-05). It replaced the two drivers' own copies with radIV's procs, log lines and `lastOK` bookkeeping; `fill` defaults to 0 and the trap fields are saved only with `useTraps`, so seeIV's calls do what its old copy did, and the bisection history of both drivers is unchanged. radIV.tcl and seeIV.tcl `source [file join [file dirname [info script]] biasRetry.tcl]`, from the driver's own folder: `drivers/` for a local run from the repo root or from a scratch folder under `results/`, and the task folder in a sweep, where `sweeps/radIV.slurm` copies `drivers/biasRetry.tcl` next to the generated `radIV_task.tcl`. A copied driver run from anywhere else needs `biasRetry.tcl` beside it ([[drivers]]). Verified on HPG with `analysis/cleanupCompare.py` (every output file and the normalised SLURM logs byte-identical): seeIV 54247316 vs 54247319, radIV 54247315 vs 54247318 (tasks 0-2 and 6-9; task 6 is the give-up test, which stops with `IDVD GAVE UP` at Vd 2.75 V on both sides) and tasks 3-5 (the short SiN and HighK stresses and the retry test), which the 2 h limit cut short (3 and 5 on both sides, 4 on the branch only) and were rerun with a 6 h limit, 54300382 vs 54300383 (22 PASS, 0 FAIL).
- **pulsedIV and fieldPlate keep their own copies.** Their log tags (`RETRY Vd … bisecting`, `PULSED GAVE UP`, `FP GAVE UP`) differ from biasRetry's, and the log checks grep for them ([[sweep-pattern]]); folding pulsedIV in could change its `retrySubFill 0` path and the [[te-ramp]] fallback, which changes results through the bisection history (above).
- **UMFPACK errors inside a retry are normal.** In 2D a failed Newton solve can print `ERROR: out of memory` and `Error in UMFPACK numeric factorization` just before its `RETRY … failed` line. The error is caught like any failed solve: `device restore`, then bisection. It is not the job running out of RAM: in the clean-up verification, radIV task 3 (54300382 and 54300383) logged four such errors, each inside a failed retry step and identical in both runs, at a peak RSS of 4.0 of 8 GB, and ended with `RADIV DONE`. On large 3D meshes the same message comes from UMFPACK's 32-bit index limit and fails every solve, so there it is fatal ([[flooxs-gotchas]]).
