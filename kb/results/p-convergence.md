---
title: Converged sweep protocol (p-convergence of the collapse)
tags: [results, numerics, rad-model]
date: 2026-12-08
source: progress.md 2026-12-07 and 2026-12-08 10:09; vdStep 54545785, pConv 54551690, FANGS r3dPquad 54551704, convBatch 54566907, FANGS r3dBatchQ 54567288; references costLeanLoad 54341307, r3dG1 54379369, r3dMap 54373873, fpFixScale28 52354341/52385669, fpFixScale28b 52585664, fxFsMeshLoad 54018786; checked reads wf_7c4d286d-d93 (Dec 7) and wf_accb8cb6-87c (Dec 8, every number recomputed by a skeptic); analysis/plot_pConv.py (6f99397); Ian's decisions and the queued checks, progress.md 2026-12-08 10:13-10:19 (convChk 54639674, `sweeps/params_convChk.txt` ddd2913; FANGS r3dChkQ 54639706; stage 1 54639707 / 54639708)
---
# Converged sweep protocol: p-convergence of the collapse

The 2D collapse in the rad model depends on how the Id-Vd sweep is discretised. This note holds the convergence study of Dec 7-8 (five runs, two element types, p down to 0.00078), what converges and what does not, and how numbers are quoted since Ian adopted the converged protocol (Dec 7). Ian's decisions of Dec 8 and the checks they queued are in section 11. Other notes summarise it and link here.

**Abbreviations used in this note.**
- **p** = `Vd_step` / `fillIters`, the drain voltage added per fill pass (V). `fillIters` is 4 in every run here except the equal-p checks (2 and 16 passes, section 1), so p = `Vd_step` / 4.
- **T** = triangles: FLOOXS 2D (`init`). FANGS 2D on triangles gives the same curves (r3dG1 54546990, largest difference 2.7e-6 mA/mm).
- **R** = rectangles: FANGS 2D with `init_2d=quad`. These equal the 3D slice to the printed digit ([[3d-strike-sweep]]).
- **DD** = drawdown, the largest fall from the running maximum (mA/mm). Unlike the hyst rule, its definition has no per-step threshold.
- **Onset** = the Vd of the peak before the fall. **Floor** = the minimum after it. **Depth** = log10(peak / floor), in decades (dec).
- **Sub-grid rule** = the 8 mA/mm hyst rule (`drop_episodes(v, i, 8, 'hyst')`, `analysis/common.py`) applied to the 0.1 V points. On the native grid its per-step thresholds scale with the step, so at small p it misses real dips.

**Cases.** All are SiN on the lean c3d mesh with the 28 V stress state, Vg +1 V, trap 0.30 eV unless stated. Strikes are field-scaled Gaussians (`damGaussF`, σ 30 nm; [[damage-model]]). Densities are in cm⁻³.
- **Band 6e17:** stress damage only (`damPeak` 6e17), the 28 V stress-only fit of the p 0.025 protocol ([[rad-model]]); since Dec 8 (decision A, section 11) it is read as a smooth current loss.
- **N0:** band 2e17, no strike.
- **N1:** band 2e17 plus one strike at y 0.55 µm, 8e17. This is strike A of the 3D sweep.
- **N2:** band 2e17 plus two strikes at y 0.50 and 0.60 µm, 8e17 each.
- **0.40 eV strike:** band 3e17, trap 0.40 eV, one strike at y 0.55 µm, 8e17.
- **B:** band 2e17 plus a strike at y 0.60 µm, 3.2e18.
- **B′:** band 2e17 plus a strike at y 0.485 µm, 1.6e18.
- **HighK (HK):** the HfO2 deck with the same damage.

Model output only. Curves are cut at 4 V (the map runs at 2 V). p 0.0031, 0.0016 and 0.00078 stand for 0.003125, 0.0015625 and 0.00078125.

## Current answer (2026-12-08)

- **Every rad-era result before Dec 7 used p 0.025** (0.1 V steps × 4 passes). That protocol is now called the "fixed-pass protocol". At p 0.025, the presence of moderate drops, the collapse depth and the current after a collapse are protocol numbers.
- **The stress-only band 6e17 drop is gone as a drop at p 0.00078.**
  - DD is 3.6 (T) and 8.0 (R), against 128.3 and 163.6 at p 0.025.
  - The sub-grid rule finds nothing on either element type. On R this is marginal (DD 7.96 against the 8 mA/mm threshold), and its limit is unconstrained (at most 8.0).
  - The curve becomes a smooth current loss: on T at p 0.0016 it is 19.1 / 35.4 / 53.7% below the SiN pre curve at 1 / 2 / 4 V.
- **N1 and N2 shrink to residual dips** of 10.9 / 24.2 and 13.5 / 31.2 mA/mm (T / R).
  - They are still shrinking, so these values are upper bounds.
  - The N2 runaway is gone.
- **B's fall is converged; its depth is not.**
  - Fall: DD 92.6 / 91.1, changing 0.2% or less per halving of p. Onset 0.397 / 0.378 V.
  - Depth: 2.96 / 4.42 dec, still falling by about 0.3 dec per halving.
  - The recovery after the fall keeps growing as p shrinks.
- **The 0.40 eV strike gives a steep but shallow fall:** 0.61 / 1.17 dec. Its floor is not converged.
- **The element type is now the largest uncertainty.**
  - R dips are about 2.2× the T dips.
  - The T-R gap in B's depth is 1.46 dec and growing.
  - Away from the falls, the T and R currents agree within about 1%.
- **HighK stays flat with B, B′ and the 0.40 eV strike** at p 0.0016, on T and R.
- **Damage-scale scan (T only):** with convergence, the deep-collapse threshold rose to between 1e18 and 1.5e18. At p 0.0016, SiN 1.5e18 collapses 5.0 dec at 0.57 V (extrapolated limit 3.4-4.9 dec) while HighK 1.5e18 stays flat.
- **fs5 agrees with the lean mesh** within about 1.5%.
- **Decided (Ian, 2026-12-08 10:13; section 11):**
  - (A) Dense strikes carry the SiN collapse: band 2e17 + B. The band 6e17 becomes a smooth current loss. A damage-scale check on R and T runs alongside, so a band-only collapse stays open for the paper.
  - (B) 3D stage 1 as planned: five tasks at Vg +1 V to 2 V, p 0.00625, with one step bracket at p 0.0016.
  - (C) A converged check at Vg −2 V on T and R.
- **Queued (Dec 8, about 10:25, waiting on priority):** convChk 54639674 (T), r3dChkQ 54639706 (R), and stage 1 54639707 / 54639708 (3D). No run at the target Vg −2 V uses the converged protocol until convChk and r3dChkQ finish.
- **Waiting on:** only these results, read with a checked read after every task's logs are checked. No decision is pending with Ian.

## 1. What p is and why the collapse depends on it

- **Definition.** p = `Vd_step` / `fillIters` is the drain voltage added per fill pass.
  - `fillIters` defaults to 4 (`drivers/radIV.tcl:236`; FANGS `fill_iters` 4).
  - The runs here used `Vd_step` 0.1 / 0.05 / 0.025 / 0.0125 / 0.00625 / 0.003125 V, which gives p 0.025 / 0.0125 / 0.00625 / 0.0031 / 0.0016 / 0.00078.
- **The ratchet.** Each Id-Vd point runs `fillIters` FillStep passes.
  - Capture is fill-only during a sweep (`CaptureTraps` keeps the maximum, so traps fill but never empty; [[trap-model]]).
  - Hot electrons fill the traps through an effective level shift of `hotEb`·(1 − T/TeTrap). Each `UpdateTe` moves the data field TeTrap a fraction of the way toward its local-field target ([[hot-electron-capture]]).
  - So the drain voltage added between passes sets how much extra charge a damaged cell keeps while it is hot. The collapse depth and the current after it therefore depend on p.
- **Mechanism (hypothesis, not shown).** TeTrap moves half way to its local-field target per pass, one solve late. The runs so far cannot tell a frozen overshoot from a pure lag-rate effect; a `fillRelax` change at fixed p could.
- **Equal p at large p.** 0.05 V × 2 passes matches 0.1 V × 4 within 3% in drop size: N1 100.8 vs 103.6, N2 297.7 vs 296.0 (vdStep 54545785).
- **Equal p is not enough at small p: the converged limit needs small Vd steps, not just more passes.**
  - At p 0.00625, 0.1 V × 16 passes (pConv) gives N1 278 → 237 and N2 305 → 57 mA/mm.
  - 0.025 V × 4 passes at the same p gives drops of only 25 and 175.
  - So the fill within one point is not settled at 16 passes.
- **Controls.** N0 and HighK N1 have zero DD at every p, and their Id at 1-4 V does not change with p (T and R). So the residual dips are trap features above the baseline, not self-heating negative differential resistance.
- **The pulsedIV finding does not carry over.** There, `fillIters` 4 and 8 agreed (job 46462234, [[trap-sensitivity]], [[run-cost]]), and fewer passes gave a shallower collapse. That is the opposite sign to the rad model.

## 2. Runs

| Run | Job | Element | What it covered | Results folder |
|---|---|---|---|---|
| costLeanLoad (reference) | 54341307 | T | N0, N1, N2, 0.40 eV strike and its no-strike line, HighK at p 0.025 | `results/20261205_costLeanLoad` |
| r3dG1 (reference) | 54379369 | T | pre (0.25 V steps), B, B′, A+B, A+B′ at p 0.025 | `results/20261205_r3dG1` |
| r3dMap (reference) | 54373873 | T | old strike map at p 0.025 | `results/20261205_r3dMap` |
| vdStep | 54545785 | T | 12 tasks to 6 V: N0, N1, N2, 0.40 eV strike, HighK N1 at p 0.0125 and 0.00625; N1 and N2 at 0.05 V × 2 passes | `results/20261207_vdStep` |
| pConv | 54551690 | T | 14 tasks to 4 V: N1, N2, 0.40 eV strike at p 0.0031 / 0.0016; B at p 0.0125 / 0.00625 / 0.0016; band 6e17 at p 0.025 / 0.00625 / 0.0016; N1, N2 at 0.1 V × 16 passes | `results/20261207_pConv` |
| r3dPquad | 54551704 | R | 21 tasks to 4 V: N0, N1, N2, 0.40 eV strike, HighK N1, B, band 6e17 at p 0.025 (tasks 0-6), 0.00625 (7-13), 0.0016 (14-20) | `results/fangs_r3d/20261207_r3dPquad` |
| convBatch | 54566907 | T | 33 tasks, listed below | `results/20261207_convBatch` |
| r3dBatchQ | 54567288 | R | 11 tasks, listed below | `results/fangs_r3d/20261207_r3dBatchQ` |
| fpFixScale28 / 28b (reference) | 52354341, 52385669 / 52585664 | T, library mesh | damage-scale scans at p 0.025 | `results/20261122_fpFixScale28`, `results/20261124_fpFixScale28b` |
| fxFsMeshLoad (reference) | 54018786 | T, fs5 | N0 and N1 on fs5 at p 0.025 | `results/20261203_fxFsMeshLoad` |

**convBatch 54566907 tasks:**
- 0-4: the limit check at p 0.00078 to 4 V (N1, N2, 0.40 eV strike, B, band 6e17);
- 5-13: the dense-strike map at p 0.00625 to 2 V (task 13 is B);
- 14: B+B′ at p 0.00625;
- 15 and 16: B′ and B+B′ at p 0.0016;
- 17-19: HighK with B, B′ and the 0.40 eV strike at p 0.0016;
- 20-24 and 25-29: the scale scan at p 0.025 and 0.0016;
- 30-32: the fs5 spot checks.

**r3dBatchQ 54567288 tasks:**
- 0-4: the limit check (the same cases as convBatch 0-4);
- 5 and 6: B′ and B+B′ at p 0.00625 to 2 V;
- 7: the 0.40 eV no-strike line at p 0.00625;
- 8-10: HighK with B, B′ and the 0.40 eV strike at p 0.0016.

**Logs: all clean.**
- All 44 batch tasks print `RADIV DONE` at their Vd_max, with no `GAVE UP`, no non-RETRY `failed` lines, no Tcl errors and no cores. Neither batch has any RETRY line.
- Every reference run used is clean over the range used.
  - In the limit-check series only two runs retried, both after their collapse: r3dG1 B (T, p 0.025) once at 2.4 → 2.5 V, and r3dPquad task 5 (B, R, p 0.025) five times at 1.6-2.7 V.
  - Elsewhere, r3dG1 task 3 (A+B) has 14 RETRY lines and is otherwise clean, and the library-mesh SiN 1e18 and 1.5e18 scans retry from 4.1 and 3.1 V, after their drops.
  - SiN pre (r3dG1 task 0) and HighK (costLeanLoad 6-7) give up above 9 V, so they are used only to 4 V.
  - fpFixScale28b task 3 was cancelled at 11.0 V and is context only.
- convBatch task 13 (B) is bit-identical to pConv task 7 up to 2 V. That shows reproducibility. Both runs are LOAD_FAST, so it does not test LOAD_FAST itself; that rests on the C1 test ([[levers]]) and the FANGS r3dG1 check.
- The longest batch tasks were the fs5 runs at 0.00625 V steps: 3.8 and 4.2 h.

**Cost.** Newton iterations grow about 1.8× per halving of the step, not 4× ([[run-cost]]). For B on R, the iterations to 2 V were 617 / 1436 / 4466 / 8026 at p 0.025 / 0.00625 / 0.0016 / 0.00078. For N0 on R they were 605 at p 0.00625 and 1970 at p 0.0016.

## 3. The limit at p 0.00078

Sources: T is convBatch 0-4, R is r3dBatchQ 0-4. The "last halving" column runs from p 0.0016 to 0.00078. Values are T / R.

| Case | DD (mA/mm) | Onset (V) | Floor (mA/mm) @ V | Depth (dec) | Last halving |
|---|---|---|---|---|---|
| Band 6e17 | 3.6 / 8.0 | 1.700 / 1.656 | 401.4 @1.90 / 395.0 @1.86 | dip of 0.9% / 2.0% of the 405 / 403 peak | DD −1.3 / −2.3. The sub-grid rule finds nothing on either; R gave 8.9 at p 0.0016 |
| N1 | 10.9 / 24.2 | 1.088 / 1.047 | 283.4 @1.25 / 265.3 @1.23 | 0.02 / 0.04 | DD −1.8 / −4.5 |
| N2 | 13.5 / 31.2 | 1.584 / 1.566 | 310.9 @1.80 / 289.4 @1.66 | 0.02 / 0.04 | DD −3.3 / −7.8 |
| 0.40 eV strike | 83.0 / 100.8 | 0.450 / 0.434 | 27.3 @0.70 / 7.39 @0.67 | 0.61 / 1.17 | DD −6% / −1.8%; depth −0.10 / −0.15; floor 21.4 → 27.3 / 5.23 → 7.39 |
| B | 92.6 / 91.1 | 0.397 / 0.378 | 0.101 @0.64 / 3.4e-3 @0.78 | 2.96 / 4.42 | DD change ≤ 0.2%; depth −0.34 / −0.26; Id at 4 V +42% / +132% (now 48.9 / 6.6) |

- **Band 6e17, converged curve:** about 396-402 mA/mm at 2 V and 414-416 at 4 V.
  - On R the "no drop" call is marginal: the full-resolution DD (7.96) sits at the 8 mA/mm threshold.
  - The dip spans 1.70-1.90 V on T and 1.66-1.86 V on R.
- **B is a near-jump.**
  - The 10-90% width is 6.25 mV on T and 3.1 mV on R by grid points (interpolated: 7.2 and 5.6 mV).
  - R is grid-limited, at about 1.8 steps. T is not clearly grid-limited: it went from 11.2 to 7.2 mV as the grid halved.
  - The 50% point is at 0.425 V (T) and 0.403 V (R).
- **The 0.40 eV floor positions are not comparable.**
  - On R the "floor @ V" jumps between two nearly equal local minima, at about 0.50 V and 0.67 V.
  - On T the current sags slowly after the fall, from about 31 at 0.53 V to 27.3 at 0.70 V.
  - So the floor is not the level just after the fall.

### Series against p

The sources, case by case:
- p 0.025: T costLeanLoad 1 / 2 / 5 (N1, N2, 0.40 eV), pConv 9 (band), r3dG1 2 (B); R r3dPquad 1 / 2 / 3 / 6 / 5.
- p 0.0125: T vdStep 1 / 2 / 3, pConv 6 (B).
- p 0.00625: T vdStep 6 / 7 / 8, pConv 10 (band), pConv 7 (B); R r3dPquad 8 / 9 / 10 / 13 / 12.
- p 0.0031: T pConv 0 / 1 / 2.
- p 0.0016: T pConv 3 / 4 / 5 / 11 / 8; R r3dPquad 15 / 16 / 17 / 20 / 19.
- p 0.00078: T convBatch 0-4; R r3dBatchQ 0-4.

Rectangles have no runs at p 0.0125 or 0.0031; T has no B run at p 0.0031.

**Drawdown (mA/mm):**

| Case | El | 0.025 | 0.0125 | 0.00625 | 0.0031 | 0.0016 | 0.00078 |
|---|---|---|---|---|---|---|---|
| Band 6e17 | T | 128.3 | — | 20.1 | — | 4.9 | 3.6 |
| | R | 163.6 | — | 48.7 | — | 10.2 | 8.0 |
| N1 | T | 103.6 | 52.5 | 25.8 | 16.4 | 12.6 | 10.9 |
| | R | 138.8 | — | 55.5 | — | 28.7 | 24.2 |
| N2 | T | 296.0 | 273.7 | 175.6 | 25.0 | 16.8 | 13.5 |
| | R | 300.4 | — | 265.2 | — | 38.9 | 31.2 |
| 0.40 eV strike | T | 104.1 | 105.6 | 102.6 | 96.2 | 88.5 | 83.0 |
| | R | 104.4 | — | 105.9 | — | 102.7 | 100.8 |
| B | T | 86.8 | 87.8 | 90.4 | — | 92.4 | 92.6 |
| | R | 86.0 | — | 89.9 | — | 91.0 | 91.1 |

**Onset (V):**

| Case | El | 0.025 | 0.0125 | 0.00625 | 0.0031 | 0.0016 | 0.00078 |
|---|---|---|---|---|---|---|---|
| Band 6e17 | T | 1.600 | — | 1.650 | — | 1.694 | 1.700 |
| | R | 1.600 | — | 1.600 | — | 1.644 | 1.656 |
| N1 | T | 1.000 | 1.050 | 1.075 | 1.088 | 1.088 | 1.088 |
| | R | 1.000 | — | 1.025 | — | 1.050 | 1.047 |
| N2 | T | 1.200 | 1.200 | 1.275 | 1.562 | 1.556 | 1.584 |
| | R | 1.200 | — | 1.225 | — | 1.525 | 1.566 |
| 0.40 eV strike | T | 0.400 | 0.450 | 0.450 | 0.450 | 0.450 | 0.450 |
| | R | 0.400 | — | 0.425 | — | 0.431 | 0.434 |
| B | T | 0.400 | 0.400 | 0.375 | — | 0.394 | 0.397 |
| | R | 0.400 | — | 0.375 | — | 0.381 | 0.378 |

**Depth (dec) / floor (mA/mm) / Id at 4 V (mA/mm) of the two collapses:**

| Case | El | 0.025 | 0.0125 | 0.00625 | 0.0031 | 0.0016 | 0.00078 |
|---|---|---|---|---|---|---|---|
| 0.40 eV depth | T | 2.56 | 1.87 | 1.29 | 0.92 | 0.71 | 0.61 |
| | R | 2.94 | — | 1.92 | — | 1.31 | 1.17 |
| 0.40 eV floor | T | 0.285 | 1.46 | 5.6 | 13.0 | 21.4 | 27.3 |
| | R | 0.121 | — | 1.27 | — | 5.23 | 7.39 |
| B depth | T | 6.31 | 5.26 | 4.57 | — | 3.30 | 2.96 |
| | R | 6.68 | — | 5.45 | — | 4.68 | 4.42 |
| B floor | T | 4.3e-5 | 4.8e-4 | 2.4e-3 | — | 0.047 | 0.101 |
| | R | 1.8e-5 | — | 3.2e-4 | — | 1.9e-3 | 3.4e-3 |
| B Id at 4 V | T | ≈0 (2e-3) | 0.14 | 3.3 | — | 34.5 | 48.9 |
| | R | ≈0 (6e-4) | — | 0.13 | — | 2.9 | 6.6 |

- **N2's runaway** (a near-full collapse at 1.2 V) ends at p ≤ 0.0031 on T and p ≤ 0.0016 on R. After that, only the dip at about 1.56-1.58 V remains.
- **The 0.40 eV fall keeps steepening as p shrinks.** Its 10-90% width is 138 → 24 mV on T and 154 → 11 mV on R. So the shape of the fall is not converged either, not just the floor.

### Extrapolations to p → 0 (labelled extrapolations; most are unstable)

Two fits are used: a linear fit through the last two points, and a power law Q0 + C·p^a through the last three. The skeptic refitted the power law through successive triplets, and its stability verdict overrides the bare values.

| Quantity | T: linear / power (a) | R: linear / power (a) | Stability (skeptic) |
|---|---|---|---|
| Band DD | 2.4 / 3.0 (1.6) | 5.7 / 7.1 (1.9) | T reasonably stable (triplets 2.46, 2.99). R unconstrained (triplets −9.2, then 7.1): only "at most 8.0" is supported on R |
| N1 DD | 9.1 / 9.4 (1.1) | 19.8 / 19.8 (1.0) | Drifting down on T (triplets 11.3 → 10.1 → 9.35) and not stable on R (16.0 → 19.8). "Does not reach zero" is an extrapolation, not a verdict |
| N2 DD | 10.3 / 11.3 (1.3) | 23.4, linear only | T rests on one triplet (the one before it includes the runaway). R cannot be checked |
| 0.40 eV depth | 0.50 / 0.51 (1.0) | 1.02 / 0.91 (0.7) | Drifting up on T (triplets 0.32 → 0.41 → 0.51) |
| 0.40 eV floor | not in an asymptotic range; do not quote 33-42 | ≥ 9.5 linear; power n/a | If a T value is needed, the self-consistent one is about 34 (from depth 0.5), and it is still drifting |
| 0.40 eV DD | not asymptotic; do not quote 68.7 | 99.0 linear; power n/a | |
| B depth | 2.63 / 2.31 (0.6) | 4.16 / 3.48 (0.35) | T unstable (triplets 3.22, −7.5, 2.31). 2.6 is an upper bound, and a fit to all five points gives about 1.2. R consistent (3.47, 3.48), so about 3.5 is the better-supported R value |
| B DD | 92.7 / 92.6 | 91.3 / 91.2 | converged |

## 4. What converges and what does not

- **Onset:** converged within 0.03 V at p ≤ 0.00625 for:
  - B (0.022 V on T, 0.003 on R);
  - the 0.40 eV strike (0.000 / 0.009);
  - N1 (0.0125 / 0.022).

  It is not converged for:
  - the band: 0.050 V on T and 0.056 on R, although a dip of about 1% barely has a defined onset;
  - N2 on T: it needs p ≤ 0.0031 and still wobbles there (1.562 → 1.556 → 1.584);
  - N2 on R, which still moves 0.041 V between p 0.0016 and 0.00078, so R needs a p that has not been verified.
- **Fall size:**
  - B is converged at p ≤ 0.00625: within 2.3% (T) and 1.3% (R) of p 0.00078, and within 0.2% over the last halving.
  - The 0.40 eV strike is converged on R at p ≤ 0.0016 (within 1.8%). It is not converged on T, where DD still moves 6% per halving and sits 18% below R.
  - B′ is not converged (section 6).
- **Residual dips (band, N1, N2):** the p 0.00078 values are upper bounds, since each dip falls monotonically with p.
  - They still move 1.3-3.3 (T) and 2.3-7.8 (R) mA/mm per halving.
  - Quote them at p ≤ 0.0016, as bounds. Give the extrapolated limits only as drifting extrapolations.
- **Depth and floor:** no tested p is converged for B or the 0.40 eV strike.
  - At the finest p, the depth is an upper bound (it falls monotonically as p decreases) and the floor is a lower bound (it rises monotonically).
  - Both bounds assume the monotone trend continues (inference).
- **Current after the fall:**
  - Moderate cases at 3 V and above are converged at p ≤ 0.0016 (≤ 0.15% per halving). At 2.5 V, N2 on R still moves 1.75%.
  - At p 0.00625, N1 and the band are off by up to 1.1% (T) and 4.9% (R); for example band R at 3 V gives 389.8 against 409.8. N2 at p 0.00625 is still on the runaway branch: −38% (T) and −70% (R) at 3 V.
  - After a full collapse, the current is not converged at p 0.00078. Over the last halving, B's Id at 4 V rose 42% (T) and 132% (R), and the 0.40 eV Id at 2 V rose 12% / 21%.
  - On T, B recovers to 53% of its peak by 4 V. That is no longer slight.
- **TeTrap:**
  - On T at 2 V, N1, the band and the 0.40 eV strike move 0.1-1.2% over the last halving, but B moves 3.8% and N2 2.4%.
  - On R at 2 V, every case still moves 1.9-6.2% per halving.
  - At 4 V the change is ≤ 1.8% on R (B 1.8%, 0.40 eV 1.1%).

**Is p 0.00625 (the stage-1 3D protocol) adequate on R?**
- **Yes, for whether a fall exists, its onset and its size.**
  - B: onset 0.375 vs 0.378 V, DD 89.9 vs 91.1.
  - 0.40 eV strike: onset 0.425 vs 0.434 V, DD 105.9 vs 100.8.
- **No, for the depth, the floor and the current after the fall.**
  - B: depth 5.45 vs 4.42 dec; Id at 2 V 0.0016 vs 0.041.
  - 0.40 eV strike: depth 1.92 vs 1.17 dec, about 0.75 dec too deep; floor 1.3 vs 7.4; Id at 1 V 2.3 vs 12.3 and at 2 V 12.0 vs 41.4.

## 5. Element type: triangles vs rectangles

At small p, the element type is a larger uncertainty than p for dips, depths and floors (inference). The T-R gap exceeds the change still left per halving at the finest p:

| Quantity | T-R gap | Change per halving (T / R) |
|---|---|---|
| N1 dip | 13.3 mA/mm | 1.8 / 4.5 |
| B depth | 1.46 dec | 0.34 / 0.26 |
| 0.40 eV depth | 0.56 dec | 0.10 / 0.15 |

The code is not a confounder: FANGS on triangles equals FLOOXS, and FANGS on rectangles equals the 3D slice ([[3d-strike-sweep]]).

- **Away from the falls the currents agree.**
  - Id at 1 V agrees within 0.2%.
  - The B and 0.40 eV peaks differ by 1.7-1.9%, but only because R's onset comes earlier. At a fixed Vd of 0.2-0.375 V, T and R agree within 0.1-0.4%.
  - At 3-4 V the moderate cases agree within 0.4-1.3% (N1 at 3 V: 316.8 vs 314.9; band at 4 V: 415.6 vs 413.8). The offset is stable in p.
  - At 2 V, N1 and the band agree within about 1.2-1.3%. N2 differs by 5.0% at 2 V (315.0 vs 299.2) and 2.9% at 2.5 V, because R's larger dip has not yet recovered.
- **Dips are about 2.2× larger on R**, and the ratio does not shrink with p. At p 0.0016 / 0.00078 the ratios are:
  - band 2.08 / 2.19;
  - N1 2.28 / 2.23;
  - N2 2.32 / 2.30.
- **Every SiN collapse is deeper on R at the same p.**
  - B depth gap: 0.88 dec at p 0.00625, 1.38 at p 0.0016 and 1.46 at p 0.00078, so it is growing.
  - B floor 0.10 vs 0.0034 mA/mm; Id at 2 V 2.48 vs 0.041; Id at 4 V 48.9 vs 6.6.
  - 0.40 eV strike: DD 83 vs 101, depth 0.61 vs 1.17, floor 27.3 vs 7.4, Id at 1 V 35.5 vs 12.3.
  - B′ at p 0.00625: DD 120 vs 159, and Id 91.7 vs 28.1 at 0.8 V and 115 vs 68.6 at 2 V.
- **TeTrap is higher on R:** by 8-24% at 2 V (B 1676 vs 2078) and by 3-28% at 4 V (B +27.9%).
- **Rule:**
  - Quote depths, floors and dips as a T-R bracket.
  - Read the 3D sweep against R (Ian, Dec 7). T stays as the FANGS = FLOOXS check and for onsets.
  - Inference: for B at p 0.00078 the two element types bracket the target's ~1000× (2.96 < 3 < 4.42 dec). The T limit is not robust, though, and every run here is at Vg +1 V, not the target's Vgs −2 V. So the comparison is qualitative only ([[step-search-28v]], [[rad-model]]).

## 6. Dense-strike map and the stage-1 references (p 0.00625)

**Map** (convBatch 5-13, T, to 2 V). Each cell gives the onset, DD (mA/mm), depth (dec) and group:

| y (µm) | 1.6e18 | 2.4e18 | 3.2e18 |
|---|---|---|---|
| 0.485 | B′: 0.700 V, 120.3, 0.43 (partial) | 0.375 V, 94.2, 3.89 (full) | 0.250 V, 49.9, 7.11 (early kill) |
| 0.55 | 0.425 V, 107.6, 3.33 (full) | 0.225 V, 45.4, 7.48 (early kill) | 0.150 V, 18.8, 10.5 (early kill) |
| 0.60 | 1.025 V, 31.1, 0.05 (residual dip) | 0.575 V, 141.0, 1.12 (partial) | B: 0.375 V, 90.4, 4.57 (full) |

- **Full collapses near 0.4 V:** y 0.55 at 1.6e18, y 0.485 at 2.4e18 and B.
  - Each falls 3.3-4.6 dec from 90-108 mA/mm.
  - Most of the fall happens in one or two 0.025 V steps; the largest single steps are 55-77 mA/mm.
- **Early channel kills:** y 0.485 at 3.2e18, and y 0.55 at 2.4e18 and 3.2e18.
  - They fall at 0.15-0.25 V, from only 19-50 mA/mm, by 7-10 dec.
  - Their Id at 0.1 V is already 16-25 mA/mm, against 42.5 for N0. Every strike lowers it to some degree (B to 68% of N0, B′ to 83%). Call this a reduced low-field conductance (inference), not depletion.
- **Partial falls with recovery:** B′ and y 0.60 at 2.4e18. For y 0.60 at 2.4e18 the peak before the fall is 152.5 at 0.575 V.
- **Residual dip:** y 0.60 at 1.6e18.
- **Pattern (inference):**
  - The onset moves earlier as the strike gets stronger, and y 0.55 is the strongest position.
  - Every onset at or below 0.425 V falls more than 3.3 dec, and every onset at or above 0.575 V falls 1.12 dec or less.
- **Against the old p 0.025 map** (r3dMap 54373873):
  - B′ shrinks from DD 173 to 120.
  - y 0.60 at 1.6e18 shrinks from 113 to a 31 dip.
  - y 0.485 at 3.2e18 is essentially the same.
  - B is close but not equal: DD 86.8 vs 90.4, onset 0.40 vs 0.375 V.
  - The r3dMap y 0.55 strikes at 2.4e18 used σx 0.01, so they are a different strike.
- **Not run at a finer p:**
  - y 0.55 at 1.6e18 (convBatch 8): onset 0.425 V, inside the target window, and shallower than B at the same p.
  - y 0.485 at 2.4e18 (convBatch 6).

  Calling them converged is only an inference from B. B is the closest to the target among the strikes with a convergence check, not necessarily overall.

**B′ is not converged.**
- T: DD 173 / 120 / 80, depth 1.23 / 0.43 / 0.23 dec and Id at 2 V 33 / 115 / 154 at p 0.025 / 0.00625 / 0.0016 (r3dG1 4, convBatch 5, convBatch 15). The onset stays put: 0.700 / 0.700 / 0.706 V.
- R at p 0.00625 (r3dBatchQ 5): 185.9 → 26.8 at 0.675-0.825 V, DD 159, 0.84 dec, 68.6 at 2 V. There is no R run of B′ at a finer p.
- B′ shrinks by a steady factor of about 0.68 per 4× drop in p and shows no flattening, so its limit is unknown (extrapolation). It is not like N1, which flattens into a residual dip.

**Full-width B+B′ is a separate device, not a coupling bound.**
- It gives one collapse and no second step:
  - R, p 0.00625 (r3dBatchQ 6): 89.0 → 0.015 at 0.425-0.475 V, 5.40 dec, 0.0018 at 2 V.
  - T, p 0.00625 (convBatch 14): 90.5 → 0.03, 4.52 dec.
  - T, p 0.0016 (convBatch 16): peak 91.7 at 0.431 V, down to 0.325 by 0.469 V, minimum 0.039 at 0.69 V (3.37 dec), 0.8 at 2 V.
- It falls 0.05 V after B alone at p 0.00625, and 0.0375 V after at p 0.0016. That B′ delays it by lowering the current before the fall is an inference.
- It puts both strikes over the whole width, which is twice the damage of the half-width B|B′ pair. So it does not bound the 3D result.
- A strongly coupled 3D result could fall less than either reference (inference). The strong-coupling (laterally averaged) limit is roughly half of each strike over the whole width, and y 0.60 at 1.6e18 (half of B's peak) alone gives only a 31 mA/mm dip. No bound is established.

**Half-width references:** the parallel-column curve 0.5·(Id_a + Id_b), which is the no-coupling limit.
- **½(B+B′), R, p 0.00625** (r3dPquad 12 + r3dBatchQ 5): two steps.
  - Step 1: 107.6 → 68.7 at 0.40-0.425 V (39).
  - Step 2: 93.0 → 13.4 at 0.675-0.825 V (80).
  - The curve then recovers to 16.4 at 1 V and 34.3 at 2 V.
  - DD (94.1) spans both steps, so compare 3D with this curve step by step, not by DD.
- **½(B+B′) on T:** the second step (B′'s half) shrinks with p. The first step grows from 38.2 to 41.5 (+9%) between p 0.00625 and 0.0016.

| ½(B+B′) on T, p | Step 1 | Step 2 |
|---|---|---|
| 0.025 | 108.1 → 77.9 | 91.8 → 5.35 (86) |
| 0.00625 | 109.8 → 71.7 | 95.2 → 35.3 (60) |
| 0.0016 | 111.4 → 69.9 | 96.7 → 56.8 (40) |

- **½(N0+B), R:** 37.9 at p 0.00625, 41.0 at p 0.0016 and 41.8-42.1 at p 0.00078. It converges near 41-42.
- **So p 0.00625 understates a half-width step by about 10%**, and a 3D step compared at p 0.00625 inherits that offset.
- **½(0.40 eV no-strike + 0.40 eV strike), R, p 0.00625** (r3dBatchQ 7 + r3dPquad 10): one step, 135.4 → 95.6 at 0.45-0.50 V (39.8).
  - The 0.40 eV no-strike line itself rises monotonically: 182 at 0.5 V and 530 at 2 V, the same as costLeanLoad 4.
- **½(B + y 0.60 at 2.4e18), T, p 0.00625:** two steps, 105.2 → 66.2 at 0.40-0.45 V and 76.3 → 5.8 at 0.575-0.725 V. Its convergence is untested. It was the alternative partner B2, not chosen (section 11).
- **The early kills are not usable as partners.** Their halves give only about 20 mA/mm (19.5 and 17.2) at 0.25-0.30 V, just 0.125-0.15 V before B's step.

**R references for stage 1:**
- They exist at p 0.00625:
  - N0 (r3dPquad 7);
  - B (r3dPquad 12);
  - B′ (r3dBatchQ 5);
  - B+B′ (r3dBatchQ 6);
  - the 0.40 eV strike (r3dPquad 10);
  - the 0.40 eV no-strike line (r3dBatchQ 7).
- They also exist at finer p: N0 (r3dPquad 14), B (r3dPquad 19, r3dBatchQ 3) and the 0.40 eV strike (r3dPquad 17, r3dBatchQ 2).
- Missing at p 0.0016, about 2 CPU-h each: B′, B+B′ and the 0.40 eV no-strike line. They are needed only if the pair or the 0.40 eV case gets a bracket. Stage 1 brackets only W 0.25 B, so they were not run on Dec 8 and stay open (section 11).

## 7. HighK with dense damage

Runs: convBatch 17-19 (T) and r3dBatchQ 8-10 (R), at p 0.0016 to 4 V.
- **No drop in any of the six curves.** DD is 0: every native step rises (the smallest by +0.21 mA/mm per 6.25 mV, HK B at 4.0 V), and the hyst rule finds nothing on either grid.
- **T and R agree within 0.42 mA/mm.**

Loss is measured against HighK pre (r3dG1 task 1): 376.2 / 615.3 / 888.7 mA/mm at 1 / 2 / 4 V.

| Case | Id at 1 / 2 / 4 V, T | Id at 1 / 2 / 4 V, R | Loss vs pre at 1 / 2 / 4 V |
|---|---|---|---|
| HK B | 341.0 / 559.3 / 765.1 | 340.9 / 559.2 / 765.2 | 9.4 / 9.1 / 13.9% |
| HK B′ | 351.7 / 576.1 / 830.2 | 351.5 / 575.9 / 830.5 | 6.5 / 6.4 / 6.6% |
| HK 0.40 eV strike | 347.4 / 569.6 / 819.6 | 347.2 / 569.4 / 820.1 | 7.7 / 7.4 / 7.8% |
| HK N1, reference (costLeanLoad 7, p 0.025) | 351.6 / 575.6 / 829.5 | — | 6.6 / 6.4 / 6.7% |

- **B′ and the 0.40 eV strike** cost HighK at most about 1 point more than N1.
- **B costs about 3 points more at 1-2 V and 7 points more at 4 V.** That loss is a gradual knee, not a drop.
  - The slope falls 177 → 108 → 34 mA/mm/V at 2 / 3 / 4 V.
  - It is still positive near 4 V: 44 / 37 / 34 at 3.75 / 3.9 / 4.0 V.
  - The runs stop at 4 V. Extrapolated, a linear fit of the slope over 3-4 V would cross zero at 4.3-4.5 V, so a turnover just above 4 V is not excluded and remains untested.
- **Peak Te at 4 V is higher on R** (565-572 K against 498-528 K on T), yet the currents are the same.
- **No HighK pre exists on R**, so the R loss uses the T pre. SiN pre on T and on the 3D slice differ by at most 0.10%; that HighK behaves the same way is an inference.
- **The HighK strike cases ran at p 0.0016 only.** That they do not depend on p is inferred from:
  - HK N1, which is identical at three p on R (829.8 at 4 V);
  - HK band 1e18 and 1.5e18, which agree within 0.014 between two p.
- **SiN with the same damage collapses at p 0.0016.**
  - B: DD 92.4 at 0.394 V, 3.30 dec (pConv 8); on R 91.0 and 4.68 dec.
  - B′: 79.8 at 0.706 V, 0.23 dec (convBatch 15); on R it was run only at p 0.00625.
  - 0.40 eV strike: 88.5 at 0.450 V, 0.71 dec (pConv 5); on R 102.7 and 1.31 dec.

  So the SiN vs HighK contrast holds at the converged protocol on both element types.
- **Against the damage-law exponent** (convExp 54642442, T, p 0.0016, with the SiN placed peaks refitted at each m; details in [[damage-model]], "Exponent scan"): SiN band + B collapses and HighK band + B never drops at m = 2, 4 and 6.
  - At m = 2, HighK loses 36.5% at 2 V and 53.6% at 4 V. The loss is gradual, through a hot knee at 1.25-1.5 V (Te 735 K at 2 V).
  - That curve is the only hot HighK case. Its p and element-type dependence is untested.

## 8. Damage-scale scan

Runs: T only, lean mesh, convBatch 20-24 at p 0.025 and 25-29 at p 0.0016, to 4 V. The band 6e17 values come from pConv 9 / 11 and convBatch 4. Loss is measured against SiN pre (r3dG1 task 0): 377.8 / 618.9 / 896.8 mA/mm at 1 / 2 / 4 V.

| Scale | p 0.025: DD, onset, depth | p 0.0016: DD, onset, depth | p 0.0016: Id at 1 / 2 / 4 V (loss vs pre) |
|---|---|---|---|
| SiN 6e17 | 128.3, 1.600 V, 0.17 | 4.9, 1.694 V, 0.01; no rule hit (3.6 at p 0.00078) | 305.5 / 400.0 / 415.3 (19.1 / 35.4 / 53.7%) |
| SiN 7e17 | 212.1, 1.300 V, 0.44 | 19.4, 1.400 V, 0.03; a gradual dip (sub-grid 19.1 at 1.40-1.70 V, native none) | 291.6 / 324.8 / 348.1 (22.8 / 47.5 / 61.2%) |
| SiN 1e18 | 200.5, 0.800 V, 3.86 | 157.8, 0.894 V, 0.62; an abrupt partial fall at 0.944-0.963 V, minimum 49.6 at 1.056 V, recovers ×2.2 by 4 V | 49.8 / 74.2 / 109.4 (86.8 / 88.0 / 87.8%) |
| SiN 1.5e18 | 93.1, 0.500 V, 7.15 | 102.9, 0.531 V, 5.01; collapses at 0.569-0.575 V | 1.5e-3 / 2.6e-3 / 6.75e-3 (100%) |
| HK 1e18 | flat | flat; the two p agree within 0.001 | 342.3 / 560.4 / 809.0 (9.0 / 8.9 / 9.0% vs HK pre) |
| HK 1.5e18 | flat | flat; the two p agree within 0.014 | 334.8 / 548.6 / 789.7 (11.0 / 10.8 / 11.1% vs HK pre) |

- **The deep-collapse threshold rises with convergence.**
  - At p 0.025 it lies between 7e17 and 1e18; at p 0.0016, between 1e18 and 1.5e18.
  - No scale between 1e18 and 1.5e18 was run. 1.25e18 is in the Dec 8 scale check (section 11).
  - At p 0.0016, only SiN 1.5e18 gives an abrupt, deep collapse while HighK at the same scale stays flat.
- **SiN 1.5e18 at p 0.0016 is already strongly degraded before it falls.**
  - It is 44% below SiN pre at 0.25 V and 52% below at 0.5 V. For comparison, at 0.25 V: 6e17 is 20% below, 1e18 30% and B 40%.
  - It peaks at 102.9 at 0.531 V, then rolls off: 100.4 at 0.556 V, 96.7 at 0.5625 V and 79.75 at 0.569 V.
  - It then falls to 0.29 at 0.575 V and 7.5e-3 at 0.594 V: about 4.1 dec in the 0.04 V from 0.556 to 0.594 V.
- **After the fall it is not a monotonic slight creep.**
  - The current keeps falling about 0.86 dec to 1.0e-3 at 1.094 V: first a smooth 0.5 dec decline, then sawtooth steps of 0.31, 0.19, 0.11 and 0.05 dec about 0.21 V apart.
  - It then recovers 0.82 dec, to 6.75e-3 at 4 V. That is roughly back to its level just after the fall: a net −0.04 dec over 0.6-4 V.
  - The sawtooth period is about 34 native steps and is resolved at one p only, so whether it is numerical or physical is untested.
  - The floor is the least converged quantity: about 1e-5 at p 0.025 against 1e-3 to 7e-3 at p 0.0016.
- **Against the target.** The 1.5e18 fall at 0.57 V sits just above the target's ~0.4-0.5 V window, while B falls inside it. All runs are at Vg +1 V, so onsets do not transfer anyway.
- **Extrapolated limit depth of 1.5e18: 3.4-4.9 dec.** The two-point fits give 4.87 / 4.51 / 4.30 / 3.44 for a = 1.0 / 0.6 / 0.5 / 0.31. "Too deep against about three decades" is probable but not established. A p 0.00078 run would pin it down; the Dec 8 scale check runs one on T and R (section 11).
- **What probably converges for 1.5e18 (inference by analogy with B):** the onset and fall voltage (about ±0.01 V) and the pre-fall current (≤ 1%).
  - But 1.5e18's peak current moved +10.5% between its two p (93.1 → 102.9), against B's +6.5% over the same range, so it is more sensitive to p.
- **1e18's partial fall** (158, 0.62 dec) is probably an upper bound. By analogy with the 0.40 eV strike it is about 0.45-0.5 dec in the limit (inference).
- **7e17's 19.4 dip probably keeps shrinking** (inference from N2 and the band).
- **Rectangles were not scanned.** Every SiN collapse is deeper on R at the same p (section 5), so on R the deep-collapse threshold may sit below 1.5e18, possibly at 1e18 (inference). The Dec 8 scale check scans R (r3dChkQ 0-5, section 11).
- **The lean mesh reproduces the library-mesh scans at p 0.025** (fpFixScale28 / 28b). Onsets are identical and drawdowns agree within 3.5. HighK on the lean mesh reads 4.7-6.7 mA/mm (0.75-1.44%) above the library mesh.

| SiN scale, p 0.025 | DD, library mesh | DD, lean mesh |
|---|---|---|
| 6e17 | 131.5 | 128.3 |
| 7e17 | 212.0 | 212.1 |
| 1e18 | 200.5 (3.80 dec) | 200.5 (3.86 dec) |
| 1.5e18 | 96.6 (7.38 dec) | 93.1 (7.15 dec) |

## 9. fs5 spot checks

Runs: convBatch 30-32, against the lean mesh. fs5 has a true 5 nm spacing over y 0.40-2.56 µm ([[mesh]]).
- **Band 6e17, p 0.025:** fs5 395.9 → 266.7 at 1.60-2.00 V (129.2). Lean gives 128.3 and the library mesh 131.5, all with the same onset.
- **Band 6e17, p 0.0016:** fs5 DD 5.1 with the peak at 1.713 V; lean gives 4.9 at 1.694 V. The rule fires on neither, so the stress-only drop vanishes on fs5 too.
- **N1, p 0.0016:** fs5 has a 13.0 dip, 292.7 → 279.6 at 1.100-1.263 V (sub-grid 13.0, native none). Lean gives 12.6 (sub-grid 12.2).
  - At p 0.025, fs5 N1 dropped 104.6 at 1.0-1.4 V (fxFsMeshLoad 1).
  - Inference from the lean trend: about 9-10 on fs5 in the limit.
- **Offset:** fs5 reads 1.6-3.9 mA/mm below lean at 1-2.5 V, up to 1.3% at 1 V and 1.5% at 0.25 V. So lean reads about 1% high. Onsets and drop sizes agree within about 1 mA/mm.
- **Not checked at converged p:** the late p 0.025 drops (fs5: 23.5 at 10.1-10.8 V and 24.9 at 11.5-12.0 V; lean: 22.8 and 25.7). The fs5 p 0.0016 runs stop at 2.5 V.

## 10. How to quote numbers under the converged protocol

Ian decided on Dec 7 to adopt the converged protocol for quoted 2D and 3D numbers: about 0.00625-0.025 V steps × 4 passes (p 0.0016-0.00625), checked against the finest step. p 0.025 results are labelled "fixed-pass protocol". Rules that follow from this read:
- **Labels:**
  - State p (or `Vd_step` and `fillIters`) with every number.
  - Label older p 0.025 results "fixed-pass protocol". These include the mesh series 131 / 105 / 90 mA/mm, the G3 +34%, the damage-scale fits and the field-scaled "one SiN drop" ([[step-search-28v]], [[model-caveats]]).
- **Compare drops by DD**, not by the native-grid hyst rule. If the rule is used, apply it on the 0.1 V sub-grid.
  - The Dec 7 readings "none at p 0.0016" for N1 (T) and for the stress-only band (R) were native-grid artifacts. On the sub-grid those drops are 12.2 and 8.9 mA/mm.
- **Onsets, and the fall sizes of dense collapses** (B; the 0.40 eV strike on R): quote them from p ≤ 0.00625, checked against p 0.0016 / 0.00078.
- **Residual dips:** quote the finest-p value as an upper bound. Extrapolated limits only as labelled, drifting extrapolations.
- **Depths and floors:**
  - At the finest p, give the depth as an upper bound and the floor as a lower bound.
  - Give them as a T-R bracket, for example B 2.96-4.42 dec at p 0.00078.
  - At p 0.00625 on R, depths read 1 dec or more too deep (B 5.45 against 4.42).
- **Current after the fall:**
  - After a full collapse, quote it only up to 2 V and mark it unconverged. The recovery grows as p → 0.
  - For moderate cases at 3 V and above, quote it from p ≤ 0.0016.
- **Half-width steps at p 0.00625 read about 10% small** (½(N0+B) 37.9 against about 42).
- **3D:** compare at matched p against the R references (section 6).
- **Bias:** every number here is at Vg +1 V. Comparisons with the target (Vgs −2 V) are qualitative, and neither onset nor depth can be carried over (inference). The converged Vg −2 V check (convChk 3-13, r3dChkQ 6-16) is queued (section 11).

## 11. Decisions (2026-12-08), queued checks and open items

### Decided (Ian, 2026-12-08 10:13)

Source: progress.md 2026-12-08 10:13. Ian approved the sbatch for (A)-(C).
- **(A) Dense strikes carry the SiN collapse** (option A1): band 2e17 + strike B (y 0.60 µm, σ 0.03 µm, base 3.2e18 at 5e5 V/cm, field-scaled).
  - The 28 V stress-only band 6e17 becomes a smooth current loss under the converged protocol.
  - A damage-scale check runs alongside, so a band-only collapse stays open for the paper:
    - R: SiN 1e18 / 1.25e18 / 1.5e18 and HighK 1.5e18 at p 0.0016; SiN 1.25e18 and 1.5e18 at p 0.00078.
    - T: SiN 1.25e18 at p 0.0016; SiN 1.25e18 and 1.5e18 at p 0.00078.
- **(B) 3D stage 1 as planned** ([[3d-strike-sweep]]). Vg +1 V, to 2 V, p 0.00625 except S1-5:
  - S1-1: B half-width, W 0.25.
  - S1-2: B half-width, W 1.
  - S1-3: the 0.40 eV strike half-width, W 1.
  - S1-4: B | B′ at W 1, a coupling test only.
  - S1-5: S1-1 at p 0.0016, the step bracket.
- **(C) A converged check at Vg −2 V,** to 4 V, on T and R:
  - SiN B, the 0.40 eV strike and HighK B, at p 0.00625 and 0.0016;
  - references at p 0.00625 (0.025 V steps): SiN and HighK pre; no-strike SiN 2e17, SiN 3e17 at 0.40 eV and HighK 2e17.
- **Not chosen:** A2 (refit the band to 1.5e18 now), A3 alone (check first, then decide), B2 (swap the B′ partner), B3 (all of stage 1 at p 0.0016). The finer-p map runs and the missing R references were not run either; they stay open (below).

### Queued jobs (Dec 8, about 10:25, all waiting on priority)

- **convChk 54639674:** FLOOXS, T, 14 tasks, `sweeps/params_convChk.txt` (ddd2913), `results/20261208_convChk`.
  - Tasks 0-2: the T scale check.
  - Tasks 3-5: Vg −2 V at p 0.00625 (0.025 V steps): SiN B, the 0.40 eV strike, HighK B.
  - Tasks 6-8: the same at p 0.0016 (0.00625 V steps).
  - Tasks 9-13: the Vg −2 V references.
  - The first submit, 54639305, failed at once on a wrong PARAMS path. Nothing ran.
- **r3dChkQ 54639706:** FANGS 2D, R, 17 tasks, `fangs-r3d/runs/20261208_r3dChkQ`, labels `q_` + the FLOOXS label.
  - Tasks 0-5: the R scale check.
  - Tasks 6-16: the same cases as convChk 3-13.
- **Stage 1 (FANGS 3D):** `params/r3dS1.csv`, STRUMPACK, 8 CPU, LOAD_FAST, fill_iters 4, Vd 0-2 V at Vg +1 V, a 15 nm z line at W/2, zprof at y 0.55 µm as in G3.
  - 54639707 (`20261208_r3dS1a`, 32 GB): task 0 = S1-1, task 4 = S1-5.
  - 54639708 (`20261208_r3dS1b`, 64 GB): tasks 1-3 = S1-2, S1-3, S1-4.

**Waiting on:** only the results of these jobs, read with a checked read after every task's logs are checked. No decision is pending with Ian.

### Open items (not run)

- **Finer-p runs of the map candidates:** y 0.55 at 1.6e18, y 0.485 at 2.4e18, y 0.60 at 2.4e18, and B′ on R.
- **Missing R references at p 0.0016:** B′, B+B′ and the 0.40 eV no-strike line (section 6).
- **Recovery after B.** The model recovers more as p → 0, which does not match the target's slight creep. That is a physics question for Ian, not a parameter to tune.
- **Mechanism test.** The `fillRelax`-at-fixed-p test of the mechanism was not run.
- **Untested at converged p:** HighK B above 4 V, and the late fs5 drops.

### Options as weighed (decided 2026-12-08 at 10:13)

The read's option write-up, kept as the record of what was weighed. Ian chose A1 with the A3 runs alongside, stage 1 as listed below, and the Vg −2 V check (Decided, above).

**Decision A: the damage scale.**
- **A1: dense strikes carry the collapse.** The model is band 2e17 + B, and 6e17 is relabelled a smooth current loss.
  - B is the only collapse with a convergence check, it falls inside the window, and HighK stays flat.
  - Stage 1 is unaffected.
  - The read recommended A1. Chosen.
- **A2: refit the band to about 1.5e18.** This gives a stress-only collapse with HighK flat. Against it:
  - it was checked on T only;
  - the fall sits just above the window;
  - Id is about half of pre before the fall;
  - the depth is not converged;
  - R may collapse at a lower scale (inference).
- **A3: check the scale on rectangles first.** Not chosen as a first step; its runs (plus SiN 1.25e18 on T at p 0.0016) became the scale check run alongside A1.
  - Runs: SiN 1e18, 1.25e18 and 1.5e18 plus HighK 1.5e18 on R at p 0.0016; and 1.25e18 and 1.5e18 at p 0.00078 on T and R.
  - Cost: about 8-10 2D tasks at 3-15 CPU-h each.

**Decision B: the re-targeted 3D stage 1** ([[3d-strike-sweep]]). All tasks run to 2 V, at p 0.00625 except the step bracket (p 0.0016). Chosen as listed.
- Tasks:
  - B half-width at W 0.25 and at W 1;
  - the 0.40 eV strike half-width at W 1;
  - B|B′ as a coupling test only, read as one step or two against ½(B+B′), without quoting the B′ step's size;
  - a W 0.25 B step bracket at p 0.0016. It gives the trend and a lower bound on the p 0.00625 error, not a converged depth.
- Cost: about 200-370 CPU-h, or 560 or less with a 50% bisection margin. The longest task is about 13 h. W 1 needs about 36 GB and W 0.25 about 18 GB.
  - The estimate uses 10.7 s per Newton iteration at W 0.25 and 25 s at W 1 (8 CPUs), with iteration counts from the R logs.
  - It assumes 3D needs about as many iterations as 2D R. That is an inference, supported by one case: W 0.25 N1 at p 0.025 took 707 iterations in 3D and 706 in 2D R.
- Alternatives (not chosen):
  - **B2:** replace B′ with y 0.60 at 2.4e18, after 2-3 convergence runs.
  - **B3:** run all of stage 1 at p 0.0016, for about 500-860 CPU-h (scaled, so an inference). The depths would still not converge.

**Further 2D checks:**
- **A converged check at Vg −2 V.** No converged-protocol run exists at the target bias, and the Vg −2 V curve-tracer checks were not rerun on the fixed contact ([[fp-contact-fix]]). It needs about 12 short tasks: SiN B, the 0.40 eV strike and HighK B, at p 0.00625 and 0.0016, on T and R. Chosen as (C), with pre and no-strike references added.
- **A rectangle scale check** (A3 above). Run alongside A1.
- **Finer-p runs of the map candidates:** y 0.55 at 1.6e18, y 0.485 at 2.4e18, y 0.60 at 2.4e18, and B′ on R. Not run; open.

## Figures

Both are made by `analysis/plot_pConv.py` ([[analysis-scripts]]) and were updated for p 0.00078 in 6f99397:
- `figures/rad/fpfix/pconv_series.png`: T series from p 0.025 to 0.00078 for the band, N1, N2, the 0.40 eV strike and B. It includes the equal-p check (0.1 V × 16 passes, dashed) and a panel of drop size (DD) against p.
- `figures/rad/fpfix/pconv_tri_quad.png`: T (solid) against R (dashed) at the four common p (0.025, 0.00625, 0.0016, 0.00078), with the N0 and HighK N1 controls and DD against p for both element types.

Related: [[current-status]], [[model-caveats]], [[step-search-28v]], [[3d-strike-sweep]], [[rad-model]], [[run-cost]], [[trap-model]], [[hot-electron-capture]], [[damage-model]], [[mesh]], [[levers]], [[trap-sensitivity]], [[retry-bisection]].
