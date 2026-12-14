---
title: Converged sweep protocol (p-convergence of the collapse)
tags: [results, numerics, rad-model]
date: 2026-12-10
source: progress.md 2026-12-07 and 2026-12-08 10:09; vdStep 54545785, pConv 54551690, FANGS r3dPquad 54551704, convBatch 54566907, FANGS r3dBatchQ 54567288; references costLeanLoad 54341307, r3dG1 54379369, r3dMap 54373873, fpFixScale28 52354341/52385669, fpFixScale28b 52585664, fxFsMeshLoad 54018786; checked reads wf_7c4d286d-d93 (Dec 7) and wf_accb8cb6-87c (Dec 8, every number recomputed by a skeptic); analysis/plot_pConv.py (6f99397); Ian's decisions and the queued checks, progress.md 2026-12-08 10:13-10:19 (`sweeps/params_convChk.txt` ddd2913; stage 1 54639707 / 54639708); the Dec 8 checks (progress.md 2026-12-08 12:06-14:04) convChk 54639674 (T), FANGS r3dChkQ 54639706 (R), convExp 54642442, convExpChk 54654341 (T), FANGS r3dExpQ 54654646 (R), read in the checked read wf_d4a010bb-b7c (Dec 8, every number recomputed by a skeptic); analysis/plot_convChk.py (bb55868); decisions D / E / F asked 2026-12-08 14:04 and answered 14:06 (D1, E1, F1), runs convFol 54680029 (T) and FANGS r3dFolQ 54680074 (R) submitted 14:08 and done 15:09 / 15:27, read in the checked reads wf_08f657c3-1f0 (F1) and wf_4a96d3d6-497 (D1 / E1) (progress.md 2026-12-08 15:32 and 15:45); analysis/plot_vgm2Cuts.py (53d13fb) and analysis/plot_convFol.py (ce6e509); decisions G / H / I asked 15:46 and answered 15:48 (G1, H1, I1; progress.md); 3D stage 1 status from the checked read wf_d2964947-5d7 (progress.md 2026-12-09 22:39); 3D stage 2 status and the R references of FANGS r3dS2q 54968358 from the checked read wf_055b6a20-be9 (progress.md 2026-12-10 14:17)
---
# Converged sweep protocol: p-convergence of the collapse

The 2D collapse in the rad model depends on how the Id-Vd sweep is discretised. This note holds the convergence study of Dec 7-8 (five runs, two element types, p down to 0.00078), what converges and what does not, and how numbers are quoted since Ian adopted the converged protocol (Dec 7). Ian's decisions of Dec 8 (A-C at 10:13, D-F at 14:06, G-I at 15:48), the checks they started and the follow-up runs are in section 11. The Dec 8 checks are read in section 8 (damage scale on T and R, and HighK 1.25e18), section 7 (HighK m = 2) and section 12 (the converged check at Vg −2 V, B at p 0.00078, the band only at Vg −2 V, and why the current recovers after the fall). Other notes summarise it and link here.

**Abbreviations used in this note.**
- **p** = `Vd_step` / `fillIters`, the drain voltage added per fill pass (V). `fillIters` is 4 in every run here except the equal-p checks (2 and 16 passes, section 1), so p = `Vd_step` / 4.
- **T** = triangles: FLOOXS 2D (`init`). FANGS 2D on triangles gives the same curves (r3dG1 54546990, largest difference 2.7e-6 mA/mm).
- **R** = rectangles: FANGS 2D with `init_2d=quad`. These equal the 3D slice to the printed digit ([[3d-strike-sweep]]).
- **DD** = drawdown, the largest fall from the running maximum (mA/mm). Unlike the hyst rule, its definition has no per-step threshold.
- **Onset** = the Vd of the peak before the fall. **Floor** = the minimum after it. **Depth** = log10(peak / floor), in decades (dec).
- **v50** = the Vd where the fall crosses 50% of the peak (linear-in-Id interpolation). Many peaks are flat-topped (within 0.5 mA/mm of the peak over 12-44 mV), so the onset can move by a few steps while v50 stays put; v50 is the stable fall voltage.
- **Sub-grid rule** = the 8 mA/mm hyst rule (`drop_episodes(v, i, 8, 'hyst')`, `analysis/common.py`) applied to the 0.1 V points. On the native grid its per-step thresholds scale with the step, so at small p it misses real dips.

**Cases.** All are SiN on the lean c3d mesh with the 28 V stress state, Vg +1 V, trap 0.30 eV unless stated (section 12 is at Vg −2 V). Strikes are field-scaled Gaussians (`damGaussF`, σ 30 nm; [[damage-model]]). Densities are in cm⁻³.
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
- **HighK stays flat with B, B′ and the 0.40 eV strike** at p 0.0016, on T and R, with B at Vg −2 V (section 12), and with band only 1.25e18 at Vg +1 V (section 8).
- **Damage-scale check (band only, Vg +1 V, T and R; section 8):**
  - At p 0.0016 the deep-collapse threshold lies between 1e18 and 1.25e18 on both element types. 1e18 is a partial fall: 0.62 (T) / 1.29 dec (R), single p.
  - 1.25e18 is a full collapse: DD 143.7 / 143.1, v50 0.713 / 0.682 V, depth 2.66-3.85 dec at p 0.00078 (T-R, upper bounds). Like B's 2.96-4.42, the bracket contains 3 dec only through its R end.
  - 1.5e18 is too deep: 4.82-5.76 dec at p 0.00078 (upper bounds; T limit about 4.4 dec, an extrapolation).
  - HighK 1.5e18 stays flat on R too (p 0.0016; 11% loss, T-R within 0.1%), and HighK 1.25e18 is flat on T and R (E1a, p 0.0016; 10% below HighK pre at 1-4 V, T and R within 0.5 mA/mm). At equal damPeak HighK carries about 9× less peak trap density, exactly the field⁴ input, so HighK staying flat on the band route follows from the damage law (inference).
- **Converged check at Vg −2 V (section 12):**
  - SiN B falls inside the target's 0.4-0.5 V window on T and R, and the fall is converged. At p 0.00078 (D1): onset 0.4531 / 0.4406 V, v50 0.4763 / 0.4575 V, DD 79.6 / 78.8 (T / R). Over the last halving the onset moved +3.1 mV, v50 about −2 mV and DD +0.2-0.5%.
  - Depth 3.72-5.25 dec at p 0.00078 (T-R, upper bounds), entirely above 3 dec but not converged: −0.24 / −0.14 dec over the last halving, and the T-R gap grows (0.91 → 1.43 → 1.53 dec from p 0.00625). Extrapolated limits (labelled; one triplet): T about 2.7-3.5 dec, undetermined; R about 4.7-5.0. Element type is the main depth uncertainty, and Ian stopped the p refinement here (H1).
  - The 0.40 eV strike falls in the window too but is shallow: 1.66-2.45 dec (p 0.0016).
  - The band only (SiN 1.25e18, p 0.0016, E1b) collapses but misses the window: v50 0.737 / 0.701 V, 0.20-0.24 V after it. Ian closed the band-only route as a collapse model (G1).
  - HighK B never drops. Against Vg +1 V (p 0.0016, T and R), B falls 0.056 V later, from a 14% lower peak, and 0.67-0.71 dec deeper.
  - After the fall the current sags further, then recovers from the floor to 2 V by 0.82-1.13 dec at p 0.0016 and 0.87-1.20 dec at p 0.00078 (B, R-T; unconverged; it grows as p shrinks), as at Vg +1 V. F1 shows why: no trap empties, and the drain lowers an electrostatic barrier over a pocket of fixed trapped charge (thermionic). Ian chose to state it as a model limitation (I1).
- **HighK m = 2 band + B is robust** (section 7): one p halving on T changes Id by ≤ 0.165%, and R differs from T by ≤ 1.14% at p 0.0016. It is a hot, gradual loss (36.5-36.8% at 2 V, Vg +1 V), with no drop.
- **fs5 agrees with the lean mesh** within about 1.5%.
- **Decided (Ian, 2026-12-08 10:13; section 11):**
  - (A) Dense strikes carry the SiN collapse: band 2e17 + B. The band 6e17 becomes a smooth current loss. A damage-scale check on R and T ran alongside, to keep a band-only collapse open for the paper (closed as a collapse model by G1).
  - (B) 3D stage 1 as planned: five tasks at Vg +1 V to 2 V, p 0.00625, with one step bracket at p 0.0016.
  - (C) A converged check at Vg −2 V on T and R.
- **Done (Dec 8, logs clean):** convChk 54639674 (T), r3dChkQ 54639706 (R), convExpChk 54654341 (T) and r3dExpQ 54654646 (R), read in the checked read wf_d4a010bb-b7c. r3dChkQ task 2 has 3 normal RETRY bisections after its collapse.
- **Stage 1 (54639707 / 54639708, 3D): done and read Dec 9** (checked read wf_d2964947-5d7; Vg +1 V, R, p 0.00625 unless stated; [[3d-strike-sweep]]). No half-width strike falls: B over half of W 0.25 and W 1 and the 0.40 eV strike over half of W 1 give DD 0 to 2 V, and the W 0.25 result is step-converged (S1-5 at p 0.0016 within 0.194% of S1-1). f_eff is 0.08-0.10 just after the full-width fall, against 0.5 for parallel columns.
- **Stage 2 (r3dS2, 3D): read Dec 10** (54968356 and the R references 54968358; checked read wf_055b6a20-be9; same conditions, W 1 µm; [[3d-strike-sweep]]). A fall comes back between 50% and 75% coverage and deepens to at most 0.56 dec at 95%; two strikes tiling the width give one fall of more than a decade (single-p upper bounds). S1-3x (54968357_4) and S2-7b (55121350) are still running.
- **Decided (Ian, 2026-12-08 14:06; section 11):** D1, E1 and F1, from the read's decisions D (depth at Vg −2 V), E (band-only route) and F (recovery after the fall). A1 stays. E1 (band 1.25e18 as the band-only alternative) is superseded by G1.
- **Done and read (Dec 8):** convFol 54680029 (T, 4 tasks, 15:09) and FANGS r3dFolQ 54680074 (R, 3 tasks, 15:27), all 7 logs clean: SiN B at Vg −2 V at p 0.00078 to 2 V (D1); HighK 1.25e18 at Vg +1 V and SiN 1.25e18 at Vg −2 V, p 0.0016 (E1); the vdCuts diagnostic of B at Vg −2 V, T only (F1). Checked reads wf_08f657c3-1f0 (F1) and wf_4a96d3d6-497 (D1 / E1); figures `figures/rad/fpfix/vgm2_cuts.png` and `figures/rad/fpfix/convfol.png`.
- **Decided (Ian, 2026-12-08 15:48; section 11):**
  - (G1) The band-only route is closed as a collapse model; the paper uses it as support for strikes (a band alone falls 0.2 V after the window at the target bias).
  - (H1) No further p refinement at Vg −2 V: quote B's depth as 3.72-5.25 dec (T-R upper bounds at p 0.00078), with element type as the main depth uncertainty.
  - (I1) The recovery after the fall is a stated model limitation, quoted with its mechanism (section 12); no runs.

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
| r3dS2q | 54968358 | R | 6 tasks to 2 V (task 5 to 4 V): y 0.485 at 2.4e18 at p 0.00625 / 0.0016 (0, 1); B′ (2), B+B′ (3) and the 0.40 eV no-strike line (4) at p 0.0016; the 0.40 eV no-strike line at p 0.00625 (5) | `results/fangs_r3d/20261209_r3dS2q` |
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
| B | 92.6 / 91.1 | 0.397 / 0.378 | 0.101 @0.64 / 3.4e-3 @0.78 | 2.96 / 4.42 | DD change ≤ 0.2%; depth −0.34 / −0.26; Id at 4 V +42% / +132% (now 48.9 / 6.6; unconverged) |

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
  - B depth gap: 0.88 dec at p 0.00625, 1.39 at p 0.0016 and 1.46 at p 0.00078, so it is growing.
  - B floor 0.10 vs 0.0034 mA/mm; Id at 2 V 2.48 vs 0.041; Id at 4 V 48.9 vs 6.6 (unconverged trends).
  - 0.40 eV strike: DD 83 vs 101, depth 0.61 vs 1.17, floor 27.3 vs 7.4, Id at 1 V 35.5 vs 12.3.
  - B′ at p 0.00625: DD 120 vs 159, and Id 91.7 vs 28.1 at 0.8 V and 115 vs 68.6 at 2 V.
- **TeTrap is higher on R:** by 8-24% at 2 V (B 1676 vs 2078) and by 3-28% at 4 V (B +27.9%).
- **Rule:**
  - Quote depths, floors and dips as a T-R bracket.
  - Read the 3D sweep against R (Ian, Dec 7). T stays as the FANGS = FLOOXS check and for onsets.
  - Inference: for B at p 0.00078 the two element types bracket the target's ~1000× (2.96 < 3 < 4.42 dec). The T limit is not robust, though, and every run in this section is at Vg +1 V, not the target's Vgs −2 V. So the comparison is qualitative only ([[step-search-28v]], [[rad-model]]). At Vg −2 V the B bracket is 3.72-5.25 dec at p 0.00078 (upper bounds, section 12), with a T-R gap of 1.53 dec (1.43 at p 0.0016).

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
- **At a finer p (Dec 10):** y 0.485 at 2.4e18 (convBatch 6) falls like B on R. From p 0.00625 to 0.0016 (r3dS2q 0 and 1) its onset goes 0.375 → 0.369 V, v50 0.411 → 0.396 V and DD 92.7 → 93.4 mA/mm; its depth is not converged.
- **Not run at a finer p:** y 0.55 at 1.6e18 (convBatch 8): onset 0.425 V, inside the target window, and shallower than B at the same p. Calling it converged is only an inference from B. B is the closest to the target among the strikes with a convergence check, not necessarily overall.

**B′ is not converged.**
- T: DD 173 / 120 / 80, depth 1.23 / 0.43 / 0.23 dec and Id at 2 V 33 / 115 / 154 at p 0.025 / 0.00625 / 0.0016 (r3dG1 4, convBatch 5, convBatch 15). The onset stays put: 0.700 / 0.700 / 0.706 V.
- R at p 0.00625 (r3dBatchQ 5): 185.9 → 26.8 at 0.675-0.825 V, DD 159, 0.84 dec, 68.6 at 2 V.
- R at p 0.0016 (r3dS2q 2): onset 0.675 V as at p 0.00625, v50 0.736 → 0.722 V, DD 159.1 → 130.9, 110.7 at 2 V. So its size is not converged on R either.
- On T, B′ shrinks by a steady factor of about 0.68 per 4× drop in p and shows no flattening, so its limit is unknown (extrapolation). It is not like N1, which flattens into a residual dip.

**Full-width B+B′ is a separate device, not a coupling bound.**
- It gives one collapse and no second step:
  - R, p 0.00625 (r3dBatchQ 6): 89.0 → 0.015 at 0.425-0.475 V, 5.40 dec, 0.0018 at 2 V.
  - R, p 0.0016 (r3dS2q 3): onset 0.425 → 0.419 V, v50 0.456 → 0.440 V, DD 89.0 → 90.4, like B.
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
- Since Dec 10 also at p 0.0016: B′, B+B′ and the 0.40 eV no-strike line (r3dS2q 54968358, tasks 2-4). The no-strike line does not depend on p (within 0.005%), and task 5 takes it to 4 V at p 0.00625. Stage 2's tiling partner, y 0.485 at 2.4e18, is tasks 0 and 1.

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
  - These runs stop at 4 V. Extrapolated, a linear fit of the slope over 3-4 V would cross zero at 4.3-4.5 V.
  - **Run to 8 V on Dec 14 (hk8V 55722082: the convBatch task 17 and convChk task 8 lines with only `Vd_max` 8; T, p 0.0016): no turnover.** At Vg +1 V, B rises at every one of the 1,280 steps (slope +28.8 / +23.5 / +13.5 mA/mm/V at 4.25 / 5 / 8 V) and is identical to the 4 V run up to 4 V; loss against HighK pre (r3dG1 task 1, to 12 V) 13.9 / 18.9 / 17.8% at 4 / 6 / 8 V. At Vg −2 V the loss stays 10.8-11.1% from 1 to 8 V (pre: hk8V task 2), with no falling step. Figure `figures/rad/fpfix/hk8v.png` (`analysis/plot_hk8V.py`).
- **Peak Te at 4 V is higher on R** (565-572 K against 498-528 K on T), yet the currents are the same.
- **No HighK pre exists on R at Vg +1 V**, so the R loss uses the T pre (at Vg −2 V R has its own pre, section 12). SiN pre on T and on the 3D slice differ by at most 0.10%; that HighK behaves the same way is an inference.
- **The HighK strike cases ran at p 0.0016 only.** That they do not depend on p is inferred from:
  - HK N1, which is identical at three p on R (829.8 at 4 V);
  - HK band 1e18 and 1.5e18, which agree within 0.014 between two p.
- **SiN with the same damage collapses at p 0.0016.**
  - B: DD 92.4 at 0.394 V, 3.30 dec (pConv 8); on R 91.0 and 4.68 dec.
  - B′: 79.8 at 0.706 V, 0.23 dec (convBatch 15); on R 130.9 at 0.675 V (r3dS2q 2).
  - 0.40 eV strike: 88.5 at 0.450 V, 0.71 dec (pConv 5); on R 102.7 and 1.31 dec.

  So the SiN vs HighK contrast holds at the converged protocol on both element types.
- **Against the damage-law exponent** (convExp 54642442, T, p 0.0016, with the SiN placed peaks refitted at each m; details in [[damage-model]], "Exponent scan"): SiN band + B collapses and HighK band + B never drops at m = 2, 4 and 6.
  - At m = 2, HighK loses 36.5% at 2 V and 53.6% at 4 V. The loss is gradual, through a hot knee at 1.25-1.5 V (Te 735 K at 2 V).
  - **It is robust** (convExpChk 54654341, T, p 0.00078; r3dExpQ 54654646, R, p 0.0016; Vg +1 V):
    - One p halving on T changes Id by ≤ 0.165% and the loss by ≤ 0.03 points; the knee centre stays at 1.4375 V. R/T ≥ 0.989 at p 0.0016, with the gap confined to the knee.
    - No drop on any curve: DD 0 (T, p 0.0016), 0.0036 (T, p 0.00078) and 0.0645 mA/mm (R, p 0.0016), ≤ 0.062% of the SiN m = 2 fall; no hyst hit on either grid.
    - Loss vs HighK pre (T-R bracket; R uses the T pre): 18.7% at 1 V, 36.5-36.8% at 2 V and 53.5-53.7% at 4 V.
  - Untested: above 4 V, at Vg −2 V, and the SiN m = 2 collapse on R or at a finer p.

## 8. Damage-scale scan and the Dec 8 scale check

Runs: band only (stress damage at the given damPeak, no strike), lean mesh, Vg +1 V, to 4 V.
- T scan: convBatch 20-24 at p 0.025 and 25-29 at p 0.0016. The band 6e17 values come from pConv 9 / 11 and convBatch 4.
- Dec 8 scale check (decision A, section 11):
  - convChk 54639674 tasks 0-2 (T): SiN 1.25e18 at p 0.0016; SiN 1.25e18 and 1.5e18 at p 0.00078.
  - r3dChkQ 54639706 tasks 0-5 (R): SiN 1e18 / 1.25e18 / 1.5e18 and HighK 1.5e18 at p 0.0016; SiN 1.25e18 and 1.5e18 at p 0.00078.
- E1a follow-up (decision E1, section 11): HighK 1.25e18 at p 0.0016, convFol 54680029 task 1 (T) and FANGS r3dFolQ 54680074 task 1 (R), logs clean.

Loss is measured against SiN pre (r3dG1 task 0): 377.8 / 618.9 / 896.8 mA/mm at 1 / 2 / 4 V. No rectangle pre exists at Vg +1 V, so every R loss uses the T pre (an approximation; before their falls T and R agree within 0.28%).

**T scan, p 0.025 against p 0.0016:**

| Scale | p 0.025: DD, onset, depth | p 0.0016: DD, onset, depth | p 0.0016: Id at 1 / 2 / 4 V (loss vs pre) |
|---|---|---|---|
| SiN 6e17 | 128.3, 1.600 V, 0.17 | 4.9, 1.694 V, 0.01; no rule hit (3.6 at p 0.00078) | 305.5 / 400.0 / 415.3 (19.1 / 35.4 / 53.7%) |
| SiN 7e17 | 212.1, 1.300 V, 0.44 | 19.4, 1.400 V, 0.03; a gradual dip (sub-grid 19.1 at 1.40-1.70 V, native none) | 291.6 / 324.8 / 348.1 (22.8 / 47.5 / 61.2%) |
| SiN 1e18 | 200.5, 0.800 V, 3.86 | 157.8, 0.894 V, 0.62; an abrupt partial fall at 0.944-0.963 V, minimum 49.6 at 1.056 V, recovers ×2.2 by 4 V | 49.8 / 74.2 / 109.4 (86.8 / 88.0 / 87.8%) |
| SiN 1.5e18 | 93.1, 0.500 V, 7.15 | 102.9, 0.531 V, 5.01; collapses at 0.569-0.575 V | 1.5e-3 / 2.6e-3 (both unconverged) / not quoted (100%) |
| HK 1e18 | flat | flat; the two p agree within 0.001 | 342.3 / 560.4 / 809.0 (9.0 / 8.9 / 9.0% vs HK pre) |
| HK 1.5e18 | flat | flat; the two p agree within 0.014 | 334.8 / 548.6 / 789.7 (11.0 / 10.8 / 11.1% vs HK pre) |

**Dec 8 scale check: SiN falls by scale, element type and p** (with the T p 0.0016 runs of the scan). DD and floor in mA/mm. At the finest p of each curve the depth is an upper bound and the floor a lower bound. 1e18 was run at p 0.0016 only, so it is unchecked in p.

| Scale | El | p | DD | Onset (V) | v50 (V) | Floor @ V | Depth (dec) | Source |
|---|---|---|---|---|---|---|---|---|
| 1e18 | T | 0.0016 | 157.8 | 0.894 | 0.9547 | 49.6 @1.056 | 0.62 (partial) | convBatch 26 |
| 1e18 | R | 0.0016 | 195.7 | 0.8625 | 0.9080 | 10.47 @1.0625 | 1.29 (partial) | r3dChkQ 0 |
| 1.25e18 | T | 0.0016 | 143.8 | 0.669 | 0.7146 | 0.155 @0.956 | 2.97 | convChk 0 |
| 1.25e18 | T | 0.00078 | 143.7 | 0.678 | 0.7130 | 0.314 @0.888 | 2.66 | convChk 1 |
| 1.25e18 | R | 0.0016 | 142.7 | 0.650 | 0.6831 | 0.0129 @0.994 | 4.04 | r3dChkQ 1 |
| 1.25e18 | R | 0.00078 | 143.1 | 0.650 | 0.6820 | 0.0200 @0.9375 | 3.85 | r3dChkQ 4 |
| 1.5e18 | T | 0.0016 | 102.9 | 0.531 | 0.5710 | 1.01e-3 @1.094 | 5.01 | convBatch 27 |
| 1.5e18 | T | 0.00078 | 102.7 | 0.516 | 0.5699 | 1.55e-3 @1.031 | 4.82 | convChk 2 |
| 1.5e18 | R | 0.0016 | 101.9 | 0.5125 | 0.5456 | 1.18e-4 @1.125 | 5.94 | r3dChkQ 2 |
| 1.5e18 | R | 0.00078 | 102.5 | 0.522 | 0.5461 | 1.77e-4 @1.0625 | 5.76 | r3dChkQ 5 |
| HighK 1.5e18 | R | 0.0016 | 0 (every step rises) | — | — | — | — | r3dChkQ 3 |

- **The deep-collapse threshold rises with convergence, and T and R agree on it.**
  - At p 0.025 (T) it lies between 7e17 and 1e18. At p 0.0016 it lies between 1e18 and 1.25e18 on both T and R (measured).
  - 1e18 is a partial fall: its floor is 23.9% (T) and 5.1% (R) of the peak. 1.25e18 is a full collapse on both: floor ≤ 0.22% of the peak.
  - The threshold looks sharp (0.62-1.29 dec at 1e18 against 2.97-4.04 dec at 1.25e18, p 0.0016). But 1e18 rests on a single p and no scale between 1e18 and 1.25e18 was run, so a band-only fit would sit near the threshold and be scale-sensitive (inference).
- **Correction of the Dec 8 inference "on R the threshold may sit below 1.5e18, possibly at 1e18":** it holds for "below 1.5e18" but not for "at 1e18". At p 0.0016, R 1e18 stops at 5% of its peak (1.29 dec, single p; probably an upper bound by analogy with the 0.40 eV strike on R, inference).
  - It is abrupt but partial: 90→10% width 17.7 mV, largest single step 92.0 mA/mm (0.55 dec), and it never reaches 1% of the peak.
  - After its floor (10.47 at 1.0625 V) it rises to 26.41 at 2 V and 51.69 at 4 V (a partial fall, so 4 V is quotable; single p).
- **What converges over the last halving** (p 0.0016 → 0.00078, 1.25e18 and 1.5e18, T and R; measured):
  - DD within 0.6%; v50 within 1.6 mV; the pre-fall current within 0.14% up to 0.5 V or the onset; the peak within 0.58%.
  - The onset (argmax) moves up to 15.6 mV (T 1.5e18: 0.531 → 0.516 V), only because the peaks are flat-topped: within 0.5 mA/mm of the peak over 22-44 mV for the scale curves and 12-19 mV for B. Quote v50 as the fall voltage.
- **What does not converge (measured):**
  - The depth falls 0.17-0.31 dec per halving. The floor rises ×1.5-2.0 and moves 0.056-0.069 V earlier.
  - Id at 2 V after the fall rises 62-103% per halving (unconverged).
  - The 90→10% width roughly halves on R and on T at 1.5e18 (5.4-5.6 mV at p 0.00078): grid-limited, a near-jump. On T at 1.25e18 it shrinks only ×0.64 (to 7.4 mV), like B on T.
- **T against R (measured):** R is deeper and earlier at every SiN scale.
  - 0.67-1.19 dec deeper, v50 24-47 mV earlier, floor 4.7-16× lower (1.25e18 at p 0.00078: 15.7×). For B the depth gap is 1.46 dec at p 0.00078 (section 5).
  - For the full collapses DD agrees within 1%. Before the fall T and R agree within 0.28% (0.1-0.5 V).
  - After the fall R's current is 74-93% below T's at 1 V and 64-91% at 2 V (unconverged).
- **1.25e18 against B (Vg +1 V):**
  - Its bracket of 2.66-3.85 dec at p 0.00078 is the only band-scale bracket that contains 3 dec. Like B's 2.96-4.42 it does so only through the R end; the T ends are below 3 dec and still falling.
  - Its T depth extrapolates to 1.4-2.4 dec (R 3.1-3.7), so whether T 1.25e18 stays a full collapse in the limit is not established (extrapolation, inference).
  - Its pre-fall loss is close to B's: 36.7% against 40.0% at 0.25 V, and 46.2-47.8% against 45.1-46.5% at the onset.
  - It falls 0.28-0.29 V later than B: v50 0.682-0.713 V against 0.401-0.423 V.
- **1.5e18 is too deep:** 4.82 (T) and 5.76 dec (R) at p 0.00078 (upper bounds), 1.8-2.8 dec more than 3 dec.
  - Refined extrapolation: the two-point fits through p 0.025 and 0.0016 predicted 4.70-4.93 dec at p 0.00078 on T, and the run gave 4.82. A three-point power fit gives a = 0.56 and a T limit of about 4.4 dec (4.43; a labelled extrapolation). This favours about 4.3-4.5 dec and argues against the old range's low end of 3.4 (inference). Every fit still gives at least 4.05 (T) and 5.04 dec (R).
  - Its peak moved +10.5% from p 0.025 to 0.0016 (93.1 → 102.9) but only −0.20% over the last halving.
- **SiN 1.5e18 is already strongly degraded before it falls** (p 0.0016, T).
  - It is 44% below SiN pre at 0.25 V and 52% below at 0.5 V. For comparison, at 0.25 V: 6e17 is 20% below, 1e18 30%, 1.25e18 37% and B 40%.
  - It peaks at 102.9 at 0.531 V, then rolls off: 100.4 at 0.556 V, 96.7 at 0.5625 V and 79.75 at 0.569 V.
  - It then falls to 0.29 at 0.575 V and 7.5e-3 at 0.594 V: about 4.1 dec in the 0.04 V from 0.556 to 0.594 V.
- **After a full collapse it is not a monotonic slight creep** (all unconverged; quoted only to 2 V).
  - T 1.5e18 at p 0.0016 keeps falling to 1.0e-3 at 1.094 V: first a smooth 0.5 dec decline, then sawtooth falls of 0.31, 0.19, 0.11 and 0.05 dec about 0.21 V apart. From that minimum it recovers 0.41 dec by 2 V.
  - On R every full collapse (p 0.0016 and 0.00078) first declines 0.72-1.44 dec below the end of the fall through a decaying sawtooth (the first fall 0.54-0.89 dec), then recovers 0.58-0.64 dec from its minimum by 2 V.
  - T 1.25e18 declines only 0.18-0.19 dec, then creeps (net +0.31-0.33 dec from the end of the fall to 2 V).
  - The floor is the least converged quantity: for T 1.5e18 it is 6.5e-6 at p 0.025, 1.0e-3 at p 0.0016 and 1.55e-3 at p 0.00078.
- **The post-fall sawtooth is fixed in Vd, not in steps.**
  - Its maxima are about 0.20-0.28 V apart at both p, so the period went from about 32-45 to about 64-90 native steps.
  - The amplitudes match across p within 0.009 dec for R 1.25e18 and 0.014 dec for T 1.5e18; R 1.5e18's grow 0.016-0.062 dec at the finer p. The positions move 0.04-0.09 V earlier at the finer p.
  - Two R 1.5e18 sawtooth falls at p 0.0016 needed RETRY bisections (r3dChkQ task 2), so they are abrupt events.
  - Inference: the fixed Vd spacing argues against a per-step artifact. Whether the sawtooth is physical is untested.
- **HighK 1.5e18 on R is flat** (p 0.0016): all 640 native steps rise and the hyst rule finds nothing on either grid.
  - Id 334.4 / 548.5 / 790.3 mA/mm at 1 / 2 / 4 V: 11.11 / 10.85 / 11.08% below HighK pre (the T pre).
  - T and R agree within 0.546 mA/mm (0.10% at most). R runs hotter at the same current: peak Te 567 against 495 K at 4 V.
  - No knee: the slope at 3.9-4.0 V is about 81 mA/mm/V on both, against 34 for HighK B (section 7).
- **Equal damPeak is not equal damage.** The damage is field-scaled, so at the same damPeak HighK carries about 9× less peak trap density than SiN.
  - Peak trap density in GaN: HighK 1.5e18 gives 1.52e18 (stress field 5.0e5 V/cm), SiN 1.5e18 gives 1.36e19 (8.7e5 V/cm) and SiN 1e18 gives 9.1e18.
  - So "HighK flat" compares equal damPeak, not equal damage.
- **HighK 1.25e18 is flat on T and R** (E1a, Vg +1 V, p 0.0016, to 4 V; checked read wf_4a96d3d6-497): DD 0, none of the 640 native steps falls, and no hyst episode on either grid.
  - Id on T 338.5 / 554.5 / 799.8 mA/mm at 1 / 2 / 4 V: 10.0 / 9.9 / 10.0% below HighK pre, at 0.50 / 0.50 / 0.48 of the current gap between HighK 1e18 and 1.5e18.
  - T and R agree within 0.49 mA/mm (largest at 4 V); the largest relative difference is 0.105%, at 0.00625 V.
  - **Qualifier:** at equal damPeak HighK gets 9.0× less trap density than SiN, exactly the field⁴ input ((8.681e5 / 5.014e5)⁴ = 8.98). So "HighK stays flat" on the band route holds only at Vg +1 V and at equal damPeak, and it follows from the damage law rather than from the device solve (inference).
- **Against the target.** At Vg +1 V every band-only fall sits above the target's ~0.4-0.5 V window (v50 at p 0.00078, T-R: 0.546-0.570 V at 1.5e18, 0.682-0.713 V at 1.25e18), while B falls inside it (0.401-0.423 V). Onsets do not transfer to Vg −2 V (B moves +0.056 V, section 12), but the band's barely does: at Vg −2 V SiN 1.25e18 still falls 0.20-0.24 V after the window (E1b, section 12), and Ian closed the band-only route as a collapse model (G1, section 11).
- **1e18's partial fall on T** (158, 0.62 dec) is probably an upper bound. By analogy with the 0.40 eV strike it is about 0.45-0.5 dec in the limit (inference).
- **7e17's 19.4 dip probably keeps shrinking** (inference from N2 and the band).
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
  - Where the peak is flat-topped (the band-only scale curves, section 8), quote v50 as the fall voltage: it moves ≤ 1.6 mV per halving while the onset moves up to 15.6 mV.
- **Residual dips:** quote the finest-p value as an upper bound. Extrapolated limits only as labelled, drifting extrapolations.
- **Depths and floors:**
  - At the finest p, give the depth as an upper bound and the floor as a lower bound.
  - Give them as a T-R bracket, for example B 2.96-4.42 dec at p 0.00078.
  - At p 0.00625 on R, depths read 1 dec or more too deep (B 5.45 against 4.42).
- **Current after the fall:**
  - After a full collapse, quote it only up to 2 V and mark it unconverged. The recovery grows as p → 0. Its mechanism (a drain-lowered barrier over fixed trapped charge, section 12) is quoted as a model limitation (I1).
  - For moderate cases at 3 V and above, quote it from p ≤ 0.0016.
- **Half-width steps at p 0.00625 read about 10% small** (½(N0+B) 37.9 against about 42).
- **3D:** compare at matched p against the R references (section 6).
- **Bias:** every number in sections 1-9 is at Vg +1 V. The converged check at Vg −2 V now exists (section 12, convChk 3-13 and r3dChkQ 6-16): quote target-bias onsets, v50 and depths from there, with the same rules (depth an upper bound at the finest p, T-R bracket, post-fall current only to 2 V). For B the finest p there is 0.00078: quote 3.72-5.25 dec, with element type as the main depth uncertainty (H1: no further p refinement).
  - 3D stages 1 and 2 and every Vg +1 V onset and depth still cannot be carried to the target bias. At Vg −2 V, B falls 0.056 V later and 0.67-0.71 dec deeper (p 0.0016); that 3D would shift the same way is an inference.
  - Comparisons with the measured target stay qualitative.

## 11. Decisions (2026-12-08), the checks run, the follow-up runs and open items

### Decided (Ian, 2026-12-08 10:13)

Source: progress.md 2026-12-08 10:13. Ian approved the sbatch for (A)-(C).
- **(A) Dense strikes carry the SiN collapse** (option A1): band 2e17 + strike B (y 0.60 µm, σ 0.03 µm, base 3.2e18 at 5e5 V/cm, field-scaled).
  - The 28 V stress-only band 6e17 becomes a smooth current loss under the converged protocol.
  - A damage-scale check runs alongside, so a band-only collapse stays open for the paper (read in section 8; the route was closed as a collapse model by G1 at 15:48, below):
    - R: SiN 1e18 / 1.25e18 / 1.5e18 and HighK 1.5e18 at p 0.0016; SiN 1.25e18 and 1.5e18 at p 0.00078.
    - T: SiN 1.25e18 at p 0.0016; SiN 1.25e18 and 1.5e18 at p 0.00078.
- **(B) 3D stage 1 as planned** ([[3d-strike-sweep]]). Vg +1 V, to 2 V, p 0.00625 except S1-5:
  - S1-1: B half-width, W 0.25.
  - S1-2: B half-width, W 1.
  - S1-3: the 0.40 eV strike half-width, W 1.
  - S1-4: B | B′ at W 1, a coupling test only.
  - S1-5: S1-1 at p 0.0016, the step bracket.
- **(C) A converged check at Vg −2 V,** to 4 V, on T and R (read in section 12):
  - SiN B, the 0.40 eV strike and HighK B, at p 0.00625 and 0.0016;
  - references at p 0.00625 (0.025 V steps): SiN and HighK pre; no-strike SiN 2e17, SiN 3e17 at 0.40 eV and HighK 2e17.
- **Not chosen:** A2 (refit the band to 1.5e18 now), A3 alone (check first, then decide), B2 (swap the B′ partner), B3 (all of stage 1 at p 0.0016). The finer-p map runs and the missing R references were not run then either; r3dS2q 54968358 has since run the R references and y 0.485 at 2.4e18 (section 6), and y 0.55 at 1.6e18 stays open (below).

### Jobs run for the decisions (Dec 8; all done, stage 1 on Dec 9)

All logs were checked before the read: `RADIV DONE` at 4 V, no `GAVE UP`, no non-RETRY `failed` lines, no Tcl errors and no cores. They were read in the checked read wf_d4a010bb-b7c (Dec 8 14:03; a skeptic recomputed every number: 86 claims confirmed, 23 corrected, 3 refuted, 1 unverifiable, no conclusion changed).
- **convChk 54639674:** FLOOXS, T, 14 tasks, `sweeps/params_convChk.txt` (ddd2913), `results/20261208_convChk`. Done Dec 8 12:06: all tasks COMPLETED in 3-106 min, with no RETRY lines.
  - Tasks 0-2: the T scale check (section 8).
  - Tasks 3-5: Vg −2 V at p 0.00625 (0.025 V steps): SiN B, the 0.40 eV strike, HighK B.
  - Tasks 6-8: the same at p 0.0016 (0.00625 V steps).
  - Tasks 9-13: the Vg −2 V references (section 12).
  - The first submit, 54639305, failed at once on a wrong PARAMS path. Nothing ran.
- **r3dChkQ 54639706:** FANGS 2D, R, 17 tasks, run in `fangs-r3d/runs/20261208_r3dChkQ` and rsynced to `results/fangs_r3d/20261208_r3dChkQ`, labels `q_` + the FLOOXS label. Done Dec 8 13:37; every run.json has status ok.
  - Tasks 0-5: the R scale check (section 8).
  - Tasks 6-16: the same cases as convChk 3-13 (section 12).
  - Task 2 (SiN 1.5e18, p 0.0016) has 3 normal RETRY bisections, at 1.79-2.05 V after its collapse (NEWTON MAX 36). Each half step runs the full 4 passes, so p is locally 0.00078 there; they coincide with two post-fall sawtooth falls. `run.json`'s retried = 0 does not count them.
- **The HighK m = 2 check** (Ian, Dec 8 12:00; section 7): convExpChk 54654341 (T, p 0.00078, 1 task, `results/20261208_convExpChk`, done 13:37, no retries) and FANGS r3dExpQ 54654646 (R, p 0.0016, 1 task, `results/fangs_r3d/20261208_r3dExpQ`, done 13:11 in 1:04 h, no retries). Not chosen: the exact-B refit rerun.
- **Stage 1 (FANGS 3D):** `params/r3dS1.csv`, STRUMPACK, 8 CPU, LOAD_FAST, fill_iters 4, Vd 0-2 V at Vg +1 V, a 15 nm z line at W/2, zprof at y 0.55 µm as in G3.
  - 54639707 (`20261208_r3dS1a`, 32 GB): task 0 = S1-1, task 4 = S1-5.
  - 54639708 (`20261208_r3dS1b`, 64 GB): tasks 1-3 = S1-2, S1-3, S1-4.
  - All five tasks reached `RADIV DONE` at 2 V (finished Dec 9; 431 CPU-h). Every task's log was checked: only S1-4 retried (three recovered bisections). Read with the checked read wf_d2964947-5d7 (progress.md 2026-12-09 22:39); results in [[3d-strike-sweep]].

### Decided (Ian, 2026-12-08 14:06): D1, E1 and F1

Asked at 14:04 (progress.md) from the Dec 8 checked read; Ian chose the recommended option of each at 14:06. The options, kept as the record of what was weighed:
- **(D) The depth at Vg −2 V.** B is 3.97-5.39 dec at p 0.0016 (upper bounds), still falling with p (section 12).
  - D1 (recommended; chosen): SiN B at p 0.00078 at Vg −2 V, T and R, to 2 V: 2 tasks, about 10 CPU-h.
  - D2: D1 plus the 0.40 eV strike: 4 tasks; it also tests the T 0.40 eV fall size.
  - D3: no more runs; quote 3.97-5.39 dec as upper bounds.
- **(E) The band-only route.** Band 1.25e18 collapses at Vg +1 V (2.66-3.85 dec at p 0.00078, T-R upper bounds; v50 0.68-0.71 V, about 0.28 V after B); the threshold is sharp between 1e18 and 1.25e18, and 1.5e18 is too deep (section 8).
  - E1 (recommended; chosen; superseded by G1 at 15:48, below): keep A1 and record 1.25e18 as the band-only alternative for the paper. Check it with HighK 1.25e18 at Vg +1 V (T, R) and SiN 1.25e18 at Vg −2 V (T, R), p 0.0016: 4 tasks, about 8 CPU-h.
  - E2: keep A1 and close the band-only route; no runs.
  - E3: switch the collapse model to band 1.25e18, after the E1 checks.
- **(F) The recovery after the fall** (0.8-1.1 dec by 2 V at Vg −2 V, growing as p → 0, against the target's slight creep; section 12).
  - F1 (recommended; chosen): a diagnostic run with no physics change: B at Vg −2 V, T, p 0.0016, vdCuts 1, to 2 V (1 task, about 1 CPU-h). Its cuts of filled traps, electrons, lateral field and TeTrap along the channel would show what releases the current.
  - F2: note it as a model limitation only.
  - F3: Ian proposes a physics change.

**Run (submitted Dec 8, 14:08; done and read; progress.md 15:09-15:45):** study convFol (`sweeps/params_convFol.txt`).
- convFol 54680029: FLOOXS, T, 4 tasks, `results/20261208_convFol`, done 15:09 (28-55 min each). Row 0: SiN B at Vg −2 V, p 0.00078, to 2 V (D1). Row 1: HighK band 1.25e18 at Vg +1 V, p 0.0016, to 4 V (E1a). Row 2: SiN band 1.25e18 at Vg −2 V, p 0.0016, to 4 V (E1b). Row 3: SiN B at Vg −2 V, p 0.0016, `vdCuts` 1, to 2 V (F1).
- FANGS r3dFolQ 54680074: R, 3 tasks (convFol rows 0-2 with `init_2d=quad`), `fangs-r3d/runs/20261208_r3dFolQ`, rsynced to `results/fangs_r3d/20261208_r3dFolQ`, done 15:27 (0.5-1.3 h each, NEWTON MAX ≤ 13).
- Logs: all 7 tasks clean (RADIV DONE at Vd_max; no RETRY, GAVE UP, failed lines, errors, NaN or cores). Each new comparison changes one lever against an earlier run, and F1 reproduces convChk task 6 bit for bit to 2 V.
- Read in the checked reads wf_08f657c3-1f0 (F1; section 12) and wf_4a96d3d6-497 (D1 / E1; sections 8 and 12).

Stage 1 (S1-1 to S1-5) finished and was read with a checked read on Dec 9, stage 2 (r3dS2) on Dec 10 ([[3d-strike-sweep]]).

### Decided (Ian, 2026-12-08 15:48): G1, H1 and I1

Asked at 15:46 (in session and by push) from the F1 and D1 / E1 reads; Ian chose the recommended option of each at 15:48, with no new runs (progress.md). The options, kept as the record of what was weighed:
- **(G) The band-only route.** At Vg −2 V band 1.25e18 falls 0.20-0.24 V after the window, while B falls inside it (section 12).
  - G1 (recommended; chosen): close it as a collapse model. The paper uses it as support for strikes: a band alone falls too late at the target bias. This supersedes E1's "band-only alternative".
  - G2: keep it as the alternative (as E1).
  - G3: a band scan at Vg −2 V (1.5e18 and 2e18, T + R, p 0.0016; 4 tasks, about 6 h), to test whether any band scale reaches the window.
- **(H) The depth at Vg −2 V.** B is 3.72-5.25 dec at p 0.00078 (T-R upper bounds), and the T-R gap of 1.53 dec dominates (section 12).
  - H1 (recommended; chosen): stop refining p; quote the bracket, with element type as the main depth uncertainty.
  - H2: one more halving, p 0.00039, B at Vg −2 V, T + R, to 1 V: 2 tasks, a few CPU-h.
- **(I) The recovery after the fall.** F1 shows a drain-lowered barrier over a fixed-charge pocket (thermionic), not trap release (section 12).
  - I1 (recommended; chosen): state it in the paper as a known model limitation, with its mechanism; no runs.
  - I2: locate the conduction path with a new default-off driver lever writing depth cuts across the pocket, then 1 T run (no physics change).
  - I3: Ian proposes a physics change.

### Open items (not run)

- **Finer-p runs of the map candidates:** y 0.55 at 1.6e18 and y 0.60 at 2.4e18. (y 0.485 at 2.4e18, and B′, B+B′ and the 0.40 eV no-strike line on R, were done at p 0.0016 in r3dS2q; section 6.)
- **Finer-p R references at Vg −2 V:** the references of section 12 exist at p 0.00625 only; more of them are of low value (inference).
- **Recovery after the fall** (both biases): the model sags further after the fall, then recovers about 1 dec/V (B at Vg −2 V, T, 0.975 / 1.016 dec/V over 1-2 V at p 0.0016 / 0.00078, unconverged), growing as p → 0, against the target's slight creep. F1 explains it (section 12), and by Ian's decision I1 it is a stated model limitation, not a parameter to tune. Not run: depth cuts to locate the conduction path (I2).
- **Scale-check follow-ups:** HighK 1.25e18 (Vg +1 V) and SiN 1.25e18 at Vg −2 V are done (E1, sections 8 and 12). With the band-only route closed (G1), 1e18 at p 0.00078, a band 1.1-1.2e18 scan and a band scan at Vg −2 V (G3) are not run. The first post-fall knock-backs coincide with the fill front opening a new 5 nm cell (F1, section 12); whether the sawtooth is physical is untested.
- **Vg −2 V follow-ups:** B at p 0.00078 is done (D1); by H1 there is no further p refinement (p 0.00039, H2, not run). A damage level between the 0.40 eV strike and B is not run.
- **3D at the target bias:** that strikes set the onset inside the window is a 2D, z-uniform result. In 3D stages 1 and 2 (Vg +1 V, R, p 0.00625, read Dec 9-10; [[3d-strike-sweep]]) no half-width strike falls and 95% of the width falls at most 0.56 dec; 3D has not run at Vg −2 V, so the 3D outcome at the target bias is open (inference).
- **Mechanism test.** The `fillRelax`-at-fixed-p test of the mechanism was not run.
- **Untested at converged p:** HighK m = 2 above 4 V, HighK m = 2 at Vg −2 V, and the late fs5 drops. (HighK B was run to 8 V on Dec 14 at Vg +1 and −2 V and stays flat, section 7.)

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
- **A converged check at Vg −2 V.** At the time no converged-protocol run existed at the target bias (it now does, section 12), and the Vg −2 V curve-tracer checks were not rerun on the fixed contact ([[fp-contact-fix]]). It needs about 12 short tasks: SiN B, the 0.40 eV strike and HighK B, at p 0.00625 and 0.0016, on T and R. Chosen as (C), with pre and no-strike references added.
- **A rectangle scale check** (A3 above). Run alongside A1.
- **Finer-p runs of the map candidates:** y 0.55 at 1.6e18, y 0.485 at 2.4e18, y 0.60 at 2.4e18, and B′ on R. Since done on R at p 0.0016 for y 0.485 at 2.4e18 and B′ (r3dS2q, section 6); the other two are open.

## 12. Converged check at Vg −2 V

Runs (decision C, section 11): convChk 54639674 tasks 3-13 (T) and r3dChkQ 54639706 tasks 6-16 (R), Vg −2 V, 4 fill passes, to 4 V, lean mesh, 28 V stress state.
- SiN B, the 0.40 eV strike and HighK B at p 0.00625 (0.025 V steps; convChk 3-5) and p 0.0016 (0.00625 V steps; convChk 6-8).
- References at p 0.00625: SiN pre, HighK pre, SiN N0, the 0.40 eV no-strike line (band 3e17) and HighK N0 (convChk 9-13). The R tasks are the same cases in the same order.
- R has its own pre at Vg −2 V (r3dChkQ 12 and 13), so the R losses here use the R pre.
- Logs: all 22 tasks clean, with no RETRY line at all.
- Follow-ups (decisions D1, E1, F1; section 11): convFol 54680029 (T) and FANGS r3dFolQ 54680074 (R), all 7 logs clean.
  - D1: SiN B at p 0.00078 (0.003125 V steps), to 2 V (convFol task 0, r3dFolQ task 0).
  - E1b: SiN band only 1.25e18 at p 0.0016, to 4 V (convFol task 2, r3dFolQ task 2).
  - F1: SiN B at p 0.0016 with `vdCuts` 1, T only, to 2 V (convFol task 3); its curve equals convChk task 6 on all 321 rows.

Model output only. The target is quoted in words: it drops about 1000× at about 0.4-0.5 V and then creeps up slightly.

**The four SiN collapses.** DD and floor in mA/mm. At the finest p (0.00078 for B, 0.0016 for the 0.40 eV strike) the depth is an upper bound and the floor a lower bound. Every floor lies at 0.556-0.975 V; for the runs to 4 V it is the same within 2 V and over the whole curve (the p 0.00078 runs stop at 2 V).

| Case | El | p | DD | Onset (V) | v50 (V) | Floor @ V | Depth (dec) |
|---|---|---|---|---|---|---|---|
| B | T | 0.00625 | 77.56 | 0.450 | 0.4849 | 7.17e-4 @0.875 | 5.034 |
| B | T | 0.0016 | 79.43 | 0.450 | 0.4786 | 8.60e-3 @0.7375 | 3.965 |
| B | T | 0.00078 | 79.61 | 0.4531 | 0.4763 | 1.50e-2 @0.709 | 3.724 |
| B | R | 0.00625 | 77.13 | 0.425 | 0.4622 | 8.78e-5 @0.975 | 5.944 |
| B | R | 0.0016 | 78.40 | 0.4375 | 0.4594 | 3.19e-4 @0.875 | 5.390 |
| B | R | 0.00078 | 78.75 | 0.4406 | 0.4575 | 4.40e-4 @0.856 | 5.253 |
| 0.40 eV strike | T | 0.00625 | 76.57 | 0.450 | 0.4981 | 0.316 @0.625 | 2.386 |
| 0.40 eV strike | T | 0.0016 | 75.93 | 0.450 | 0.4895 | 1.72 @0.556 | 1.655 |
| 0.40 eV strike | R | 0.00625 | 76.41 | 0.450 | 0.4855 | 0.0820 @0.650 | 2.970 |
| 0.40 eV strike | R | 0.0016 | 76.73 | 0.4375 | 0.4696 | 0.2725 @0.594 | 2.451 |

**What converged (p 0.00625 → 0.0016, measured):**
- **Onset within 0.0125 V:** B 0.450 → 0.450 (T) and 0.425 → 0.4375 (R); the 0.40 eV strike 0.450 → 0.450 (T) and 0.450 → 0.4375 (R). v50 moves 0.003-0.016 V. The p 0.00625 onset is resolved only to its 0.025 V grid.
- **Fall size within 2.4%:** B DD +2.4% (T) and +1.6% (R), as at Vg +1 V (+2.2% / +1.2% over the same range); the 0.40 eV strike −0.8% (T) and +0.4% (R).
  - The 0.40 eV DD on T is provisional: it rests on two p while its floor rises ×5.44, and at Vg +1 V it was not converged.
- **Before the fall** the two p agree within 0.29% below 0.4 V.
- **B over the last halving (p 0.0016 → 0.00078, D1; measured):** the onset moves +3.1 mV, v50 −2.3 (T) / −1.9 mV (R) and DD +0.23 / +0.45%. So B's fall voltage and fall size are converged at the target bias.
- **So both SiN collapses fall inside the target's 0.4-0.5 V window**, on T and R at every p run: at p 0.00078, B onset 0.4531 / 0.4406 V and v50 0.4763 / 0.4575 V (T / R); at p 0.0016 the 0.40 eV strike onset 0.450 / 0.4375 V and v50 0.4895 / 0.4696 V.
- **Every SiN fall has a short roll-off just before it,** resolved from p 0.0016 on. On T at p 0.0016, B goes 79.44 at 0.450 V → 77.32 at 0.4688 V → 72.04 at 0.475 V, then 15.88 and 0.0464. Peak to 1% of the peak takes 0.037 V (T) and 0.030 V (R); on R the 90→10% fall happens inside one native step at both p.
  - At p 0.00078 the peak-to-1% width is 27.2 (T) / 18.7 mV (R), but the roll-off does not steepen: the 99% and 97% crossings stay within 0.2 mV over the last halving (T 0.4635 / 0.4691 V, R 0.4500 / 0.4527 V). The width shrinks because the argmax moves +3.1 mV across a 15.6 mV flat top and the jump is grid-limited (97→1%: T 18.1 → 11.2 mV, R 15.3 → 6.6 mV).

**What did not converge (measured):**
- **Depth:** B 5.034 → 3.965 dec (T, −1.07) and 5.944 → 5.390 (R, −0.55), then → 3.724 (T, −0.241) and → 5.253 (R, −0.137) at p 0.00078, against −0.335 / −0.261 at Vg +1 V over the same halving. The 0.40 eV strike 2.386 → 1.655 (T) and 2.970 → 2.451 (R).
- **Floor:** B ×12.0 (T) and ×3.64 (R) from p 0.00625 to 0.0016; the 0.40 eV strike ×5.44 and ×3.33.
- **Current after the fall:** Id at 2 V grows ×27.4 (T) and ×5.0 (R) for B from p 0.00625 to 0.0016, then ×2.03 / ×1.52 to p 0.00078 (0.237 / 3.23e-3 mA/mm); ×3.7 and ×4.1 for the 0.40 eV strike (all unconverged).
- **Te after the fall:** it moves −5.0% to +2.6% at 2 V for the SiN collapses.

**Depth against the target, as a T-R bracket of upper bounds at the finest p:**
- B: 3.72-5.25 dec at p 0.00078 (3.97-5.39 at p 0.0016, 5.03-5.94 at p 0.00625), entirely above ~3 dec and 0.76 / 0.83 dec deeper than at Vg +1 V at the same p. It is not converged, and its limit is not determined:
  - Extrapolated limits (labelled extrapolations, one triplet): power law T 3.36 (a 0.73) and R 5.01 (a 0.65); linear through the last two points 3.48 / 5.12; fixed exponents 2.72-3.26 on T (a 0.31-0.6) and 4.68-4.92 on R.
  - At Vg +1 V the same-triplet T power fit (2.31) fell 0.65 dec below the finest value, and a five-point fit gave about 1.2 (section 3). So the T limit is undetermined: about 2.7-3.5 dec by labelled extrapolation, straddling ~3 dec. R stays about 4.7-5.0 (labelled).
  - The Vg −2 V decrements stay smaller than at Vg +1 V (−1.07 / −0.55 then −0.24 / −0.14, against −1.27 / −0.76 then −0.335 / −0.261), and the runs came out 0.09 / 0.12 dec deeper than the Dec 8 estimate from the Vg +1 V decrements (3.63 / 5.13).
  - The defensible statement: the upper bounds at the finest p lie above ~3 dec. Element type (T-R gap 1.53 dec and growing) is the largest depth uncertainty. Ian chose to stop refining p here (H1) and quote 3.72-5.25 dec.
- 0.40 eV strike: 1.66-2.45 dec at p 0.0016. Its upper bounds lie below ~3 dec, so if depths keep falling with p it is too shallow at the target bias (inference).
- Inference: the ~3 dec criterion does not separate strikes from a band (B's upper bounds lie above 3 dec, and so do band 1.25e18's, below); only the onset window does.

**T against R at matched p:**
- Before the fall R reads 0.36-0.56% higher on the collapse curves (0.1-0.4 V); on the references 0.33-0.80% higher at 0.25-4 V.
- Fall size agrees: DD ratio R/T 0.987-0.994 for B and 0.998-1.011 for the 0.40 eV strike. At Vg −2 V both falls are nearly complete (DD/peak 0.978-1.000), so the 0.40 eV fall size now agrees on T and R (R/T 1.032 / 1.159 at Vg +1 V, where the T fall was partial).
- R falls earlier: v50 0.019-0.023 V earlier for B and 0.013-0.020 V for the 0.40 eV strike.
- R is deeper and the gap grows as p shrinks: B 0.910 → 1.425 → 1.529 dec at p 0.00625 / 0.0016 / 0.00078 (at Vg +1 V 0.88 → 1.39 → 1.46), the 0.40 eV strike 0.584 → 0.797 dec. After the fall R reads 88.6-98.2% below T at 1-2 V for B at p 0.0016, and T/R is 73 at 2 V at p 0.00078 (unconverged).

**HighK B and the references never drop** (DD 0, every native step rises, no hyst episode on either grid, T and R).
- HighK B does not depend on p: the two p differ by at most 3.0e-4 mA/mm (T) and 2.0e-4 (R).
- HighK B is 10.95 / 11.00 / 10.82% below HighK pre at 1 / 2 / 4 V (T; R within 0.01 points). Against HighK N0 it is 4.22 / 3.66% below at 0.1 / 0.25 V and 0.51 / 0.19 / 0.18% at 1 / 2 / 4 V. So the B strike costs HighK about 4% at low field and 0.5% or less from 1 V up; most of the HighK loss is the no-strike damage (HighK N0 is 10.5-10.8% below HighK pre at 1-4 V).
- HighK B keeps rising to 4 V (slope 5.47 mA/mm/V at 4 V, T; 5.55 on R), with TeTrap 1012 K (T) and 1070 K (R) at 4 V, against 528 and 565 K at Vg +1 V.
- SiN N0 is 9.76 / 10.87 / 10.97 / 10.79% below SiN pre at 0.25 / 1 / 2 / 4 V (T), and the 0.40 eV no-strike line 15.09 / 15.43 / 15.33 / 15.09%; R is within 0.07 points.
- That the references do not depend on p is an inference (they ran at p 0.00625 only), from HighK B and from the Vg +1 V N0 on R (within 0.012 mA/mm between p 0.00625 and 0.0016).

**Vg −2 V against Vg +1 V** (same damage, element type and p; Vg +1 V from pConv 8 / 5, pConv 7, vdStep 8, r3dPquad 19 / 17 / 12 / 10). Related: [[vg-dependence]].
- **SiN B at p 0.0016:** the onset is 0.056 V later (0.3938 → 0.4500 on T, 0.3812 → 0.4375 on R; v50 +0.052 / +0.054). The peak before the fall is 14% lower (92.43 → 79.44, −14.1%, T; 91.04 → 78.40, −13.9%, R). The fall is 0.67-0.71 dec deeper (3.296 → 3.965 T, 4.685 → 5.390 R; upper bounds), and the floor ×0.18 / ×0.17 (lower bounds). At p 0.00625: onset +0.075 (T) and +0.050 V (R), depth +0.465 / +0.498.
- **0.40 eV strike at p 0.0016:** the onset barely moves (0.450 → 0.450 T, 0.4313 → 0.4375 R), the peak is about 29% lower, the fall becomes nearly complete (DD/peak 0.806 → 0.978 T, 0.952 → 0.997 R) and 0.94 (T) / 1.14 dec (R) deeper.
- The lower peak goes with a lower pre curve: its Vg −2 / Vg +1 ratio is 0.723 at 0.25 V and 0.537 at 1 V (T).

**Pre-fall loss.** At 0.1 V (both p) SiN B is 30.9% below SiN N0 and 37.8% below SiN pre, on T and R alike (31.7% below N0 at Vg +1 V). The 0.40 eV strike is 27.4% below its no-strike line and 38.6-38.7% below pre.
- The low-field conductance on T drops from 352.5 (pre) to 317.3 (N0) to 218.7 mS/mm (B).
- The loss against pre includes all the no-strike damage: the band, the dam2 gate site (5e17), surfCharge −4e11 and the stress state.
- Open: whether the measured curve, which runs normally before its drop, shows a comparable loss cannot be checked from these runs.

**The band only at Vg −2 V (E1b: SiN 1.25e18, no strike, p 0.0016, single p; convFol task 2 on T, r3dFolQ task 2 on R; checked read wf_4a96d3d6-497).**
- **It collapses, but after the window:** DD 102.6 / 102.1 mA/mm, v50 0.737 / 0.701 V, depth 3.72 / 4.83 dec (T / R; upper bounds, single p). It misses the 0.4-0.5 V window by 0.20-0.24 V (measured) and falls 0.24-0.26 V after B at the same p. That this will not change with p is an inference, but a safe one (v50 moved ≤ 1.6 mV per halving at Vg +1 V, section 8).
- **Against Vg +1 V** (same p and element type): v50 moves only +0.022 / +0.018 V, the peak is 28.7 / 28.5% lower and the fall 0.75 / 0.78 dec deeper.
- **Pre-fall loss** at 0.1 V: 32.4% below SiN N0 and 39.1% below SiN pre (the references ran at p 0.00625, so mixing p relies on the inference that they do not depend on p). The order against B flips with bias: at 0.25 V the band is 38.4% below pre against B's 36.8% at Vg −2 V, but 36.7% against B's 40.1% at Vg +1 V.
- **Decision G1** (Ian, 15:48; section 11): the band-only route is closed as a collapse model, and the paper uses this run as support for strikes: at the target bias a band alone falls too late, while dense strike B falls inside the window. That strikes set the onset is a 2D, z-uniform result (section 11, open items).

**After the fall: a sag, then a recovery** (all unconverged; quoted only to 2 V).
- For B the current sags another 0.38-1.04 dec over 0.21-0.46 V after v50 + 0.05 V, so the floor lies 0.26-0.51 V after v50. The sag is part of the depth: from the peak to v50 + 0.05 V, B falls 3.58 (T) / 4.35 dec (R) at p 0.0016, against 3.97 / 5.39 to the floor. The 0.40 eV strike sags only 0.01-0.21 dec.
- From the floor to 2 V at p 0.0016 the current rises 1.13 (T) / 0.82 dec (R) for B and 1.02 / 1.11 dec for the 0.40 eV strike. Id at 2 V grows as p shrinks in all four cases.
- After the floor the rise is nearly, not strictly, monotone (B, p 0.0016: 16 of 202 steps fall on T and 12 of 180 on R; largest cumulative fall 0.131 / 0.165 dec).
- At p 0.00078 (D1) B sags 0.38 (T) / 0.99 dec (R), then rises +1.20 / +0.87 dec from the floor to 2 V; Id at 2 V is 0.237 / 3.23e-3 mA/mm (T/R 73), ×2.03 / ×1.52 per halving. The sawtooth amplitudes match p 0.0016 within 0.04 dec; the positions shift 0.028-0.041 V on T and 0.009-0.025 V on R.
- Inference: this recovery is larger than "slight" and grows toward p → 0. F1 explains it (next subsection); by Ian's decision I1 it is a stated model limitation, not a parameter to tune.

**The 300 K Te of the pre curves is an unset value.** Te is not computed without traps: FillStep / UpdateTe runs only with traps, so the written value keeps its 300 K start (`drivers/radIV.tcl:997`, `drivers/biasRetry.tcl:29`). It is not evidence of cold electrons, and the pre R/T Te ratio is trivially 1.

### Why the current recovers after the fall (F1)

Run: convFol 54680029 task 3 (SiN B, Vg −2 V, T, p 0.0016, `vdCuts` 1, to 2 V), read in the checked read wf_08f657c3-1f0, figure `figures/rad/fpfix/vgm2_cuts.png`. Its curve is convChk task 6 (table above: v50 0.4786 V, floor 8.60e-3 at 0.7375 V, 3.965 dec; Id at 2 V 0.1163 mA/mm, unconverged). The cuts run along y at x 0.016 µm (the 2DEG row, 1 nm below the interface) and x 0.008 µm (mid-barrier), on 5-6 nm points over y 0.42-0.72 µm. Every number here is T at p 0.0016; inferences are labelled. Related: [[step-mechanism]].
- **The fall.** The GaN-row damage of the pocket is full from rest and never changes: 1.17e14 cm⁻² over y 0.45-0.75 µm at every Vd (IonAcceptor/TrapN ≥ 0.99987, peak 1.42e19 cm⁻³ at y 0.585). Before the fall it already pinches y 0.60 (n 3.98e17 against 2.07e19 cm⁻³ at y 0.45). The fall is the barrier cells at y 0.610-0.625 µm filling with hot electrons: between 0.475 and 0.4875 V, y 0.615 / 0.620 / 0.625 reach 3.72 / 6.33 / 3.53e18 cm⁻³ (x 0.008) while Id falls 72.04 → 0.0464 mA/mm. y 0.625 finishes in the sag (4.12 → 5.89e18) and is fixed from the floor on; y 0.605 never fills (2.9e17).
- **No trap empties, by construction.** The fill-only ratchet (IonAcceptor = max(TrapFrozen, live), `CaptureTraps` after every solve; [[trap-model]]) forbids it, and no decrease is seen beyond print precision.
- **An electrostatic barrier along the channel row sets the current.** The signed potential along the x 0.016 row must rise by exactly Vd, so B = (∫|Ey| over the row − Vd)/2 is the total uphill potential that electrons climb (the cuts do not write the sign of Ey; the identity holds, inference).
  - Over 0.50-2 V, log Id against B gives r −0.9996 and −15.4 dec/eV, 92% of the 300 K thermionic slope (−16.8 dec/eV), with 0.010 dec rms residual. 41 of the 42 falling steps after 0.50 V have B rising, and all 198 rising steps have B falling.
  - Sag: B rises 25.7 meV, which predicts −0.431 dec; −0.433 dec is observed.
  - Recovery, floor → 2 V: B falls 72.9 meV (57.8 meV/V), which predicts +1.23 dec; +1.13 dec is observed.
  - The slope is near the 300 K value because transport uses lattice-temperature statistics; Te enters only the trap occupancy. Mobile charge in the pocket (n ≤ 1e14 cm⁻³) is negligible against the trapped charge (1e18-1e19), so the field sets Id, not the reverse (inference).
- **The recovery is drain lowering of that barrier.** From the floor to 2 V about 0.99 V of each extra volt lands across y 0.45-0.75 µm. The only ∫|Ey| that shrinks is on the source side of the pocket, y 0.45-0.625 (−0.060 V/V), so the lowering sits there (inference). Net of the capture below, the observed recovery is about 1 dec/V: 0.975 dec/V over 1-2 V (regression; 1.016 at p 0.00078, unconverged). F1 does not give the bare drain-lowering rate: it cannot be separated from the capture term (Vd and the trapped charge correlate at r 0.986-0.991).
- **The fill front and the sawtooth.** New capture happens only mid-barrier at a fill front that steps drainward one 5 nm mesh cell at a time (y 0.625 → 0.650 µm): +6.24e12 cm⁻² (+39%) over the recovery, at 4.3-6.9e12 cm⁻²/V. Each new cell raises the barrier against the drain lowering: the first three openings after the floor knock Id back by −0.36, −0.13 and −0.03 dec, and the openings at 1.58 and 1.91 V give none. That makes the post-fall sawtooth; its period is probably the 5 nm mesh spacing (inference; 7 of the falls show no charge change on the cut rows).
- **The current probably passes under the newest front cell** (inference). At the density minimum one cell drainward of the front (|Ey| 5.3-5.5e5 V/cm) the x 0.016 row carries 4-620× too few electrons for vsat transport (11.7× at the floor, 26× at 2 V), and the hottest GaN (1800 K at 2 V) lies off the cut rows (at most 1203 K on x 0.016). No depth cut confirms it.
- **Why the recovery grows as p → 0** (inference; cuts at one p only): a coarser p captures more charge per front cell, so the barrier sits higher. On T, Id at 2 V is 4.24e-3 / 0.116 / 0.237 mA/mm and the rise from the floor to 2 V 0.77 / 1.13 / 1.20 dec at p 0.00625 / 0.0016 / 0.00078 (unconverged).
- **What a slight creep would need** (inference; no physics change proposed): ≤ 0.1 dec/V needs a net barrier fall of ≤ 6.5 meV/V. That means more sustained capture at the front (about 6-32e12 cm⁻²/V, poorly constrained, against 4.3e12 now), a longer fixed-charge barrier that the drain couples to weakly, or a pinch the current cannot pass under.
- **Limits of the read:** the cuts hold |Ey| only (no potential, band or current density), at two depths only, at 5 nm resolution; T only, one p, to 2 V.
- **Decision I1** (Ian, 15:48; section 11): the recovery is a stated model limitation, quoted with this mechanism; no runs ([[model-caveats]]).

## Figures

The first two are made by `analysis/plot_pConv.py` ([[analysis-scripts]]) and were updated for p 0.00078 in 6f99397:
- `figures/rad/fpfix/pconv_series.png`: T series from p 0.025 to 0.00078 for the band, N1, N2, the 0.40 eV strike and B. It includes the equal-p check (0.1 V × 16 passes, dashed) and a panel of drop size (DD) against p.
- `figures/rad/fpfix/pconv_tri_quad.png`: T (solid) against R (dashed) at the four common p (0.025, 0.00625, 0.0016, 0.00078), with the N0 and HighK N1 controls and DD against p for both element types.

The Dec 8 checks are in `figures/rad/fpfix/convchk.png`, made by `analysis/plot_convChk.py` (bb55868). T is solid and R dashed; the p 0.00078 checks are thin (T dotted, R dash-dot). The target's 0.4-0.5 V onset window is shaded, and the region above 2 V is hatched where the current after a full collapse is unconverged. Six panels:
- (a) SiN band only (1e18, 1.25e18, 1.5e18) at Vg +1 V, log Id, T and R at p 0.0016 plus the p 0.00078 checks, with SiN pre (section 8).
- (b) The same at 0-1.2 V, linear, with onset markers at p 0.0016 and a table of onsets and DD.
- (c) HighK band only (1e18 T; 1.5e18 T and R) at Vg +1 V, p 0.0016, with HighK pre.
- (d) SiN B and the 0.40 eV strike at Vg −2 V, log Id, p 0.00625 (light) and 0.0016 (dark), with the T references (section 12).
- (e) HighK B at Vg −2 V at both p, with HighK N0 and pre.
- (f) HighK m = 2 band + B at Vg +1 V (T at p 0.0016 and 0.00078, R at p 0.0016), with m = 4 band + B and HighK pre (section 7).

The R references at Vg −2 V are not drawn; they agree with T within 0.80%.

The Dec 8 follow-ups (D1, E1, F1) are in two figures:
- `figures/rad/fpfix/convfol.png`, made by `analysis/plot_convFol.py` (ce6e509). T solid, R dashed; the 0.4-0.5 V window shaded and the region above 2 V hatched. (a) SiN B at Vg −2 V, log Id to 2 V, at p 0.00625 / 0.0016 / 0.00078 (light → dark), with a table of onset, v50, DD and depth (section 12). (b) SiN band only 1.25e18 against SiN B at Vg −2 V, p 0.0016, with SiN pre and SiN N0 (E1b). (c) HighK band only at Vg +1 V, p 0.0016 (1e18 T; 1.25e18 and 1.5e18 T and R), linear, with HighK pre and the loss vs pre (E1a, section 8).
- `figures/rad/fpfix/vgm2_cuts.png`, made by `analysis/plot_vgm2Cuts.py` (53d13fb): the F1 cuts (section 12). (a) Id-Vd with the 8 profile points and the p 0.00625 curve in grey; (b) filled traps along y, mid-barrier at the 8 points and the 2DEG row; (c) electrons in the 2DEG row; (d) lateral field; (e) TeTrap, each of (b)-(e) with a zoom on y 0.585-0.675 µm; (f) against Vd, the mid-barrier trapped charge over the pocket, the lowest 2DEG density and the voltage across the pocket. Thin vertical lines mark each Vd at which the fill front moves one 5 nm cell.

Related: [[current-status]], [[model-caveats]], [[highk-vs-sin]], [[vg-dependence]], [[step-search-28v]], [[step-mechanism]], [[3d-strike-sweep]], [[rad-model]], [[run-cost]], [[trap-model]], [[hot-electron-capture]], [[damage-model]], [[mesh]], [[levers]], [[trap-sensitivity]], [[retry-bisection]].
