---
title: FANGS port spec for the 3D strike sweep
tags: [model, plan, 3d, fangs, spec]
date: 2026-12-10
source: kb/model/3d-strike-sweep.md (plan, approved by Ian 2026-12-05); drivers/radIV.tcl, drivers/biasRetry.tcl, model/*.tcl, analysis/radparams.py, analysis/genRadStudy.py, sweeps/params_costLeanLoad.txt and params_costLeanStress.txt, all at 277f30a; results/20261205_costLeanLoad (job 54341307) and 20261205_costLeanStress (54341306) on the workstation; ~/HEMTRAD-FANGS kb/ and progress.md (read only, to 5ac617e); FLOOXS ~/flooxs/src (field/Utils/dvpram.cc, field/PermStore/Tensor.cc)
---
# FANGS port spec for the 3D strike sweep

**What this is.** The list of what the HEMTRAD-FANGS agent builds so that FANGS runs the accepted 2D model in a 3D slice, as step "HEMTRAD-FANGS" of [[3d-strike-sweep]] asks. It gives every setting with its value and where that value comes from in this repo, the mesh, the strike format, the stress transfer, the bias protocol, the output files, and the gates FANGS must pass. Written 2026-12-05. Built by HEMTRAD-FANGS on 2026-12-07 (4eb8d58, c990e84, 5155144): S0-3 passes, batch B (54530403-54530407) ran on Dec 7, stage 1 (54639707 / 54639708) ran Dec 8-9 and was read on Dec 9, and stage 2 (r3dS2: 54968356 and 54968358) was read on Dec 10, with S1-3x (54968357_4) and S2-7b (55121350) still running ([[3d-strike-sweep]]). The stripe output (section 8, decisions 1-2, the stripe checks in G2a/G3) was dropped by Ian on 2026-12-07. The points Ian still has to decide are at the end, each with options.

**Line numbers** refer to commit 277f30a, the base of branch `r3d`. origin/main has since moved on: 6749826 added the `fillSmooth` lever to `model/Poisson.tcl` (default off, section 2), which shifts the Poisson.tcl line numbers on main. Branch `r3d` is changing `drivers/radIV.tcl` (C1 strike entries, C2 state checks), so its line numbers will shift; the C1 definition below is the plan's and matches the r3d comments.

## 0. Ground rules

- **Port, don't change.** Every equation, constant and step below is FLOOXS radIV's. A FANGS result that differs from FLOOXS is fixed in the port, never by changing physics (CLAUDE.md §5). Convergence fixes are solver-side only: step size, damping, retries.
- **FANGS tree.** 3D runs need the brick-gradient fix: tree `fangs-3af77fc` (FANGS PR #2) or later. As of 2026-11-20 the `fangs` symlink on HPG and the local `fangs/` checkout point at `c385a37`, which has the bug ([[3d-plan]]). Any 3D result from a tree without the fix is invalid.
- **No FANGS code in this repo** (it is public). FANGS tables and code stay in `~/HEMTRAD-FANGS`. Results come back as CSV files (section 8).
- **New FANGS options default to the old behaviour**, with one exception that follows Ian's decision of 2026-11-20: the fixed FP contact box is the default in HEMTRAD (`fpBoxOld` 0). If FANGS's own rules require the old box as default, every r3d table sets the fixed box explicitly.
- **Approvals.** Ian approved batches A and B on 2026-12-05. Batch B covers G1-G3 and the FANGS 2D runs, so G2a, G2b and G3 may be submitted (S0-3 and G4 are local). Ian approved stage 1 (batch C), re-targeted after the 2D batch, on 2026-12-08; it was submitted that day as 54639707 and 54639708, finished on Dec 9 and was read the same day ([[3d-strike-sweep]]). He approved stage 2 (r3dS2, decision J1) on Dec 9; it was read on Dec 10. He approved the Vg −2 V set (r3dS3, decision M1) on Dec 10; it is submitted as 55131181 and 55131182. The rectangle half of the Dec 8 2D checks is r3dChkQ 54639706 ([[p-convergence]]). Ask before any `scancel`.
- **Workstation.** One simulation process at a time (FLOOXS or FANGS): check `pgrep -x flooxs` and any FANGS process before a local run.

## 1. What FANGS has and what it lacks

From `~/HEMTRAD-FANGS/kb` and `progress.md` (last entry 2026-11-20, commit 5ac617e).

**Has:**
- the radIV experiment rewritten in Python (`decks/radIV.py`, 2026-11-19), at the physics of HEMTRAD 0566fa0 plus 60c5b70 and `damRod` (6ee73d8), checked against the line-by-line port on its regression cases;
- `stress_save` / `stress_load`: the four stress fields per bulk region as (x, y, values) in a `.npz`, loaded by matching (x, y) within the region (5ac617e);
- the brick-gradient fix (`fangs-3af77fc`); 3D solvers UMFPACK, STRUMPACK and BiCGSTAB;
- reading and writing FLOOXS struct files (`struct infile` / `outfile`, 2026-11-14).

**Lacks** (HEMTRAD changes since the fork that the r3d runs need):

| Item | HEMTRAD commit | Section |
|---|---|---|
| Field-scaled strikes `damGaussF` / `gaussFieldMF`, and `useTraps` counting `damGaussF` | e99e44d, e6f4609 | 5 |
| The fixed FP contact box | 591715e | 4 |
| `loadIterLimit` (the Newton limit of load runs) | d6633ff | 7 |
| The C1 strike entry with z limits and its own depth width | r3d, merged c7e7486 | 5 |
| A converter from a FLOOXS `.str.gz` to the `stress_load` `.npz`, with the state checks | new | 6 |
| Stripe currents (skipped, Ian 2026-12-07), z profiles, VTK at chosen Vd | new | 8 |

Optional, for parity only: `gaussFieldM` (27e94a5; no planned case uses it). Not needed: `stressAdapt` and `newtonUpdateLimit` (no stress solve in FANGS; `updateLimit` stays 1e-3), `vdCuts` (the z profiles replace it), the stress-library levers, `damList`.

## 2. The model: every setting

The accepted 2D model is the data-pack model ([[rad-model]]) on the lean mesh: a weak E⁴ stress band, dam2 acceptors under the gate, surface charge, and field-scaled strikes, with hot-electron fill-only capture. Values below are the effective values of `sweeps/params_costLeanLoad.txt` (job 54341307). In those lines several levers are set twice and the last value wins: `hotEb` 0.5 then 1.0, `damPeak` 7e18, 1.5e18, then 2e17, `meshY` twice, `vdCuts` 1 then 0 ([[sweep-pattern]]).

| Setting | Value | Source |
|---|---|---|
| Calibration | `polCharge` 1.0e13 cm⁻², `phiB` 2.94 eV, `mobNref` 1e18, `mobVsat` 1.75e7 cm/s, `mobMumax` 2100 cm²/Vs | `radparams.CAL` (`analysis/radparams.py:36`); read at `GaN_modelfile_masterD:84-89`, `Metal.tcl:47`, `GaN.tcl:33-34, 67-68` ([[calibration]]) |
| Mobility, energy balance | `mobModel` field, `eTemp` 0 | `radIV.tcl:95-96` defaults |
| Surface charge | `surfCharge` −4.0e11 cm⁻² at the AlGaN/Nitride interface | `radparams.SURF` (`:47`); `GaN_modelfile_masterD:93` |
| State | `radState` post | `radparams.POST` (`:38`) |
| Deck | SiN: `deviceDeck=rfdevice_SiN.tcl` (passMat Nitride); HighK: `rfdevice.tcl` (passMat HighK) | `radparams.SIN_DECK` (`:52`); `model/rfdevice_SiN.tcl:16` |
| Stress bias | `Vg_stress` −10, `Vd_stress` 28.0 V | `radIV.tcl:122` default; params lines |
| Occupancy form | `occSafe` 1 | params lines (every 28 V study since 2026-11-12, first in `radparams.B_S28_1112`, `:77`); `Poisson.tcl:44-48` |
| Trap level | `trapLevel` 0.30 eV (0.40 in the 0.40 eV cases), `trapWidth` 0.1 eV | `radparams.DAM_LAW` (`:43`), params line suffix `trapLevel=0.40`; `radIV.tcl:213` |
| Capture | `hotEb` 1.0 eV, `hotTau` 1e-14 s, `hotMu` 600 cm²/Vs, `hotVsat` 1.9e7 cm/s | params lines (`radparams.B_RADEB1_1109`, `:73`, `HOT_TAU` `:46`); `GaN_modelfile_masterD:166-167` |
| FillStep | `fillIters` 4, `fillRelax` 0.5 | `radIV.tcl:216-217` defaults |
| Band (law 1) | `damPeak` 2e17 cm⁻³ (3e17 in the 0.40 eV cases), `damEref` 5.0e5 V/cm, `damM` 4, `damMax` 1e20, `damXmax` 0.05 µm, `damYmin` 0.30 µm, `damYmax` 1e3 (default), `damField` lat | `radparams.DAM_LAW` (`:43`); `genRadStudy.fxFieldStrike1` (`:976-994`) |
| dam2 (law 2) | `dam2Peak` 5e17, `dam2M` 0, `dam2Field` lat, `dam2Ymin` −0.125, `dam2Ymax` 0.125, `dam2Xmax` 0.014 µm | `radparams.DAM2_GATE` (`:45`) |
| Strikes (law 7) | `damGaussF` entries `{y 0.0 0.03 8e17}`, `gaussFieldMF` 4.0 | `genRadStudy.fxFieldStrike1` (`:984-993`) |
| Measurement | `Vg_out` 1.0, `Vd_step` 0.1, `doIdVg` 0, `noRampBack` 1; `Vd_max` 12 in the references, 4 in 3D (6 for a case with a drop near 4 V) | `radIV.tcl:107`; params lines; [[3d-strike-sweep]] |
| Solver, references | deck `Math iterLimit` 300, `retryDepth` 8, `dampValue` 0.05 | `rfdevice.tcl:22`, `rfdevice3d.tcl:26`; params lines; `radIV.tcl:97` |
| Solver, 3D | `loadIterLimit` 50, `retryDepth` 3 (LOAD_FAST, Ian's default for new studies; decision 5) | `radparams.LOAD_FAST` (`:162`); [[run-cost]] |
| Not used | `Rgd` 0 (so Id_ext = Id_dev), `emitRest` 0, `emitFrac` unset, `insTrapSign` 0, `damInsPeak` 0, `dam3Peak` 0, `damSites` none, `mobDamFac` unset, `stressNoHoles` 0 | `radIV.tcl` defaults |

`dampValue` 0.05 is set on DevPsi in GaN, AlGaN and Nitride and on Qfn and Qfp in GaN (`radIV.tcl:356-358`); HighK keeps the model's DevPsi damping (`Poisson.tcl:15`). The FANGS rewrite does not list `dampValue`, `hotMu` or `hotVsat` as levers: confirm they are 0.05, 600 and 1.9e7.

### Damage: TrapN, term by term

Written with the code's own forms: (q/ref)^m is `exp(m*log(q/ref+1e-30))` (`radIV.tcl:615`), min(a, damMax) is `0.5*(a+damMax-abs(a-damMax))` (`:617`), and [c] is 1 where c holds, else 0. E is the stored field **Estress** for every term: `damField lat`, `dam2Field lat`, and the strike scaling uses the same field (`StressFieldName`, `:611-613`; `DamageExpr`, `:639-713`). EstressT, EstressNE and ElecStress are not read by the accepted model.

- **Band:** B = min(damMax, damPeak·(E/damEref)^4) · [0 ≤ x ≤ 0.05] · [0.30 ≤ y ≤ 1e3] (`:646-648`).
- **dam2:** D = min(damMax, 5e17·(E/damEref)^0) · [0 ≤ x ≤ 0.014] · [−0.125 ≤ y ≤ 0.125] (`:649-656`). The exponent 0 gives exp(0) = 1, so D = 5e17 in its window.
- **Strikes:** S = min(damMax, (Σ_k N_k·G_k·Z_k·[x ≥ 0]) · (E/damEref)^4). The strikes are summed first (`StrikeSum`, `:623-630`), then the sum is multiplied by the field factor and capped once (`ScaleByField`, `:632-635`). G and Z are in section 5.
- **TrapN** = B + D + S. Each term is capped on its own, so TrapN can exceed damMax where terms overlap.

**Switching it in** (`DamageIn`, `:733-755`), at rest (Vg = Vd = 0):
1. `ThawTraps` (`Poisson.tcl:94-98`): FrozenFlag and TrapFrozen to ~0, TeTrap to 300 K.
2. TrapN = s·(B + D + S) + 1e-30·(1 + x²) for s = 0, 0.01, 0.03, 0.1, 0.3, 0.6, 1.0, one solve each (store before, restore on failure). A failure prints `DAMAGE solve failed at scale <s>` and stops the run.
3. `CaptureTraps`.

### Traps and capture (`model/Poisson.tcl` at 277f30a, unchanged since the FANGS fork at 0566fa0; main has since added only `fillSmooth`, off)

- **Where:** acceptor traps of density TrapN in GaN and AlGaN only (`GaN_modelfile_masterD:174-181`; `trapShape field`, `TrapConc_field` `:156`). TrapN in the insulators does nothing (`insTrapSign` 0).
- **Occupancy** (`IonizedAcceptor`, `Poisson.tcl:50-83`): level Et = Econd − trapLevel − hotEb·(1 − Temp/TeTrap); f = 1/(1 + g·exp((Et − Qfn)/Vt)) with g = 2, Vt = kT/q at Temp 300 K. The 0.1 eV FWHM spread is a 3-point Gauss-Hermite sum: weights 1/6, 2/3, 1/6 at Et + √3σ, Et, Et − √3σ, σ = FWHM/2.355. With `occSafe` 1 each term is w·e^−a/(e^−a + g) (`:44-48`).
- **Memory:** IonAcceptor = FrozenFlag·TrapFrozen + (1 − FrozenFlag)·max(TrapFrozen, N·f), with max written 0.5(a + b + |a − b|) (`:81`). FrozenFlag stays ~0 in radIV, so traps fill and never empty.
- **Hot electrons** (`HotTeExpr`, `:119-125`): Te target = Temp + (2/3)·hotTau·v·E/kev, with v = hotMu·E/(1 + hotMu·E/hotVsat), E = |∇Qfn| (V/cm) and kev = 8.617e-5.
- **`UpdateTe w`** (`:129-134`): TeTrap ← TeTrap + w·(target − TeTrap); returns the peak of TeTrap in GaN.
- **`CaptureTraps`** (`:104-111`): TrapFrozen ← IonAcceptor (`emitFrac` unset).
- **`FillStep 4 0.5`** (`:151-158`): four times {UpdateTe 0.5; solve; CaptureTraps}; returns the last UpdateTe peak.

**Not to port:** `fillSmooth` (6749826 on main; default 0 = the abs() max above, unchanged). It smooths the fill-only max in the solved trap charge. smoothMax 54370115 found that it does not remove the HighK stops, so it stays off (813f5c7; its row in [[levers]] on main). If Ian adopts it later, port both parts: the smoothed max in IonAcceptor, with the live occupancy in its own const solution `TrapLive`, and `CaptureTraps` recording the exact max.

## 3. Mesh c3d

**x and y: identical to `radparams.C3D`** (`analysis/radparams.py:154-155`): `bot2d=1.5;yCoarse=2.0;meshY={0.42 0.005 0.71 0.005 0.48 0.005 0.49 0.005 0.90 0.01}`, on the deck lines of `model/rfdevice.tcl:93-114` (2D) and `model/rfdevice3d.tcl:90-110` (3D, with `bot3d` 1.5 in place of `bot2d`).
- **Counts:** 97 x lines and 239 y lines, 23,183 grid points per plane (22,080 nodes in a local build, [[run-cost]]). A 2D FLOOXS job log says 99 × 239 = 23,661, because the 2D init adds a gas layer at x −1.1 to −1.0 µm. The 3D deck builds none (`init quad nogas`).
- **Spacing:** exactly 5 nm over y 0.42-0.71 µm. The 0.48 and 0.49 lines cancel the 10 nm the DrainT line sets at 0.485 ([[mesh]]). Over 0.71-0.90 the spacing is 6-20 nm, because the rightFP line at 0.725 keeps its 20 nm.
- **Lines the outputs use:**
  - every planned strike centre is a y line (0.45, 0.47, 0.485, 0.50, 0.55, 0.56, 0.60, 0.65, 0.70);
  - x 0.008 µm (mid-AlGaN) is an x line;
  - the first GaN line below the AlGaN/GaN interface is x 0.01601 µm (vdCuts's "x 0.016").
- **Check:** every AlGaN and GaN node of the FANGS mesh matches a node of the FLOOXS lean state, and the state has no unmatched node in those regions (section 6). That is the test that the meshes are the same.

**z (3D), the plan's rule:**
- the walls get no refinement: lines at z = 0 and z = W with spacing W (`zSpac0` = `zSpac1` = W3d; any value at least as large as the interval gives the same lines);
- one 15 nm line at every strike edge inside the slice (`meshZ={zedge 0.015 ...}`), and at the z0 of a spot; a spot on a wall sets that wall's spacing to 15 nm;
- FLOOXS's line rule grades between lines with a ratio of at most 1.5 (`dvpram`, `field/Utils/dvpram.cc`; `TensorProduct::LineExpand`, `field/PermStore/Tensor.cc:247-313`);
- between two refined lines more than 4 × 15 nm apart, a midway line with half their gap as spacing, so the spacing grades up and back down instead of staying at 15 nm. Without it, edges at 0.25 and 0.75 in W 1 would give 46 planes instead of 25.

**The z levers are generated on the HEMTRAD side** by `radparams.c3d3(W, edges)` on main (branch r3d, merged c7e7486), which also gives the planes (`c3d3_planes`): `W3d`, `zSpac0`, `zSpac1`, `meshZ`, plus the x/y string `C3D_XY3` (`bot3d=1.5;yCoarse=2.0;meshY={…}`). FANGS takes these levers from the case tables and must build the z lines FLOOXS builds from them.

A Python transcription of those two routines gives the plan's plane counts for one edge at W/2:

| W (µm) | Planes | z (µm) |
|---|---|---|
| 0.25 | 9 | 0, 0.0519, 0.0865, 0.1096, 0.125, 0.1404, 0.1635, 0.1981, 0.25 |
| 0.5 | 13 | |
| 1 | 15 | 0, 0.177, 0.295, 0.3737, 0.4262, 0.4611, 0.4845, 0.5, 0.5155, 0.5389, 0.5738, 0.6263, 0.705, 0.823, 1 |
| 2 | 19 | |
| 4 | 21 | the largest interval is 0.678 µm |

S0-2 (local, HEMTRAD side) confirms these on a real FLOOXS build. The FANGS meshes must give the same z lines.

**3D deck:** `model/rfdevice3d.tcl`.
- Every region spans z 0..W: a plain extrusion.
- Bricks without the gas region (`init quad nogas`).
- Every contact box is widened by 1 nm in z.
- The side walls reflect (no flux).

## 4. Fixed FP contact box

FANGS now builds the fixed box (`fp_box`, 2026-12-07; S0-3 contact nodes 168 = 168; [[3d-strike-sweep]]).

- **Fixed box** (`rfdevice.tcl:148-156`, `rfdevice3d.tcl:139-147`): x from −0.571 to −0.299 µm, y from 0.284 to 0.726 µm, with buf = 0.001 µm (xTopFP − buf to xBotFP + buf, yLeftFP − buf to yRightFP + buf). This is the FP metal itself (x −0.57..−0.30, y 0.285..0.725).
- **Old box:** xhi −0.15, yhi 0.886 (`rfdevice.tcl:150-151`). The T-gate head spans x −0.20..−0.05 and y up to 0.485, so the old box caught only its upper part: the head's top (x −0.20, y 0.285..0.485) and the upper drain wall (x −0.20..−0.15, y 0.485). So the head's drain corner sat near the FP potential (0 V) during the stress ([[fp-contact-fix]]).
- **Checks:**
  1. **Contact nodes.** FANGS's FP contact nodes equal the `B FP Metal` node list of the FLOOXS lean state (section 6). A test contact on the head inside the old box, e.g. a Metal box over x −0.201..−0.16, y 0.47..0.486 at the drain corner, is accepted with the fixed box and refused with "node on two contacts" with the old one. A test box lower on the head (x > −0.15) lies outside both boxes, so it does not tell them apart.
  2. **Contact measure.** FLOOXS's local check of 2026-11-20 gave 3.06e-8 for the fixed box and 3.614441e-8 for the old ([[fp-contact-fix]]). Compare on the deck that check used.
  3. **Pre-irradiation curves.** FANGS 2D on the standard deck with the `sweeps/params_fpFixPre.txt` lines reproduces fpFixPre 52134553 (workstation `results/20261120_fpFixPre/task_<0,1>/fpfix_<hk,sin>_ref_IdVd.csv`) within 0.1% for Vd ≥ 0.25 V. Id at Vd 4 V: 881.67 mA/mm (HighK), 889.67 (SiN). The old box gave about 875 and 884.

## 5. Strike entries (C1), exactly as the plan defines them

`damGaussF` (field-scaled) and `damGauss` (plain; stage 3 only) take a list of entries. Each entry has one of two forms, and a list may mix them.
- **`{y0 x0 σ N}`** (every run before 2026-12-05): G = exp(−((y−y0)² + (x−x0)²)/(2σ²)), Z = 1. It builds the same expression as today.
- **`{y0 x0 σ N zlo zhi σz σx}`:** G = exp(−(y−y0)²/(2σ²))·exp(−(x−x0)²/(2σx²)). σx is a separate depth width; σx = σ gives the 4-element G.
- **z profile:** Z(z) = ½[erf((z−zlo)/(√2·σz)) − erf((z−zhi)/(√2·σz))]. Its peak is 1 where the strike covers the full width. Away from the walls it integrates to zhi − zlo, and two strikes that touch sum to 1.
- **Walls.** A limit on or beyond a side wall (zlo ≤ 0, zhi ≥ W, or written `*`) is not an edge, because the reflecting wall mirrors the strike.
  - Its erf term takes its value at infinity: erf((z−zlo)/…) → +1 for zlo, erf((z−zhi)/…) → −1 for zhi.
  - So the strike is at full strength up to the wall, and `* *` (or 0..W) gives Z = 1 exactly, with no erf evaluated.
- **Spot (ion-track-like column):** zlo = zhi = z0, with 0 ≤ z0 ≤ W, gives Z = exp(−(z−z0)²/(2σz²)), peak N. A spot at the wall (z0 = 0) is half of a column centred on the wall.
- **2D:** only zlo = zhi = `*` is allowed (Z = 1), i.e. a (y, x) Gaussian with its own depth width. σz is not read when Z = 1.
- **Refused before any solve** (StrikeCheck on r3d; FANGS refuses the same entries, and must not refuse an entry FLOOXS runs, such as one with an unread σz):
  - a length other than 4 or 8;
  - y0, x0 or N not a number (StrikeCheck checks this for 8-element entries; a 4-element one fails at FLOOXS's `sel`);
  - σ or σx not a positive number (8-element entries);
  - σz not a positive number **only where Z uses it**: a spot, or a strike with at least one limit inside the slice. Where Z = 1 (`* *` in 2D; both limits on walls or `*` in 3D) σz is not read, so `{0.55 0 0.03 8e17 * * 0 0.03}` and a σz of `*` run;
  - z limits that are neither numbers nor `*`, or z limits other than `* *` in 2D;
  - zlo > zhi; a spot outside 0..W; zlo on or beyond W, or zhi on or below 0 (nothing struck; a limit within 1e-9 µm of a wall counts as on it);
  - the r3d commit (`StrikeExpr`, `StrikeZ`) is the reference for the exact list.
- **Field scaling** (`damGaussF`): unchanged. It multiplies the summed strikes by (E/5e5)^gaussFieldMF and caps the product at damMax once (section 2), whichever form the entries have.

**Sweep defaults** ([[3d-strike-sweep]]): y0 0.55 µm, x0 0, σ = σz = σx = 0.03 µm, N 8e17, f measured from the z = 0 wall. Stage-1 strike lists:

| Case | W (µm) | `damGaussF` |
|---|---|---|
| S1-1 | 0.25 | `{{0.55 0.0 0.03 8e17 * 0.125 0.03 0.03}}` |
| S1-2 | 1 | `{{0.55 0.0 0.03 8e17 * 0.5 0.03 0.03}}` |
| S1-3 | 1 | as S1-2, with trapLevel 0.40 and damPeak 3e17 |
| S1-4 | 1 | `{{yA 0.0 0.03 NA * 0.5 0.03 0.03} {yB 0.0 0.03 NB 0.5 * 0.03 0.03}}` |
| S1-5 | 1 | `{{yA 0.0 0.03 NA * 0.5 0.03 0.03} {yB 0.0 0.03 NB * 0.5 0.03 0.03}}` |

A is y 0.55 at 8e17 by default. B comes from the M maps (2D, HEMTRAD side). The final tables come from the HEMTRAD lead.

## 6. Stress transfer: FLOOXS 2D lean state → every z plane

**Why it is exact.** The stress comes before any strike, and the walls reflect, so the 3D stress solution is the 2D one on every z plane. A loaded state carries only the four fields that place damage ([[3d-strike-sweep]], [[stress-library]]).

**Input: the 28 V lean-mesh states** of costLeanStress (job 54341306), saved at bias (Vg −10, Vd 28 V) by `SaveAtBias` (`radIV.tcl:430-442`).

| Deck | Ramp | HPG (home) | Used by |
|---|---|---|---|
| SiN | fixed step | `/home/ianstafford/blue/ee1/ianstafford/stress/lean/sin_c3d/cost_sin_c3d_Vd028.00.str.gz` | 54341307 tasks 0-5 |
| SiN | adaptive (`stressAdapt` 1) | `…/stress/lean/sin_c3da/cost_sin_c3da_Vd028.00.str.gz` | task 8 |
| HighK | fixed step | `…/stress/lean/hk_c3d/cost_hk_c3d_Vd028.00.str.gz` | tasks 6-7 |
| HighK | adaptive | `…/stress/lean/hk_c3da/cost_hk_c3da_Vd028.00.str.gz` | none |

- Workstation copies of all four: `/home/staffian/HEMTRAD/results/20261205_costLeanStress/states/`. Copy them; never modify or delete them.
- Each state has a one-line settings file `<name>.str.txt` beside it (`radIV.tcl:437`). The workstation folder holds only the SiN fixed-step one. `SaveAtBias` writes one beside every state, so copy the other three from the HPG directories. SiN example: `deviceDeck=rfdevice_SiN.tcl Vg_stress=-10.0 Vd_stress=28.0 field_at=28.0 atBias=1 occSafe=1 meshY=0.42,0.005,0.71,0.005,0.48,0.005,0.49,0.005,0.90,0.01 fpBox=fixed`.

**File format** (gzip of a plain-text FLOOXS struct file):
- `c x y z` coordinate records in cm: 23,661 of them, x −1.1..1.5 µm (the 2D gas region lies above x −1.0), y −1.25..3.41 µm.
- One `s` line naming 44 fields (45 tokens with the leading `s`); the last four are Estress, EstressT, ElecStress, EstressNE.
- `r <id> <material> 1` region blocks with `n <node> <values>` records, `i` interface records and `B <contact> <material>` contact node lists.
- FANGS already reads this format through `struct infile`. Reading the state into a FANGS 2D build and then running `stress_save` is one way to convert.

**What to take:**
- Estress (|∂ψ/∂y|, V/cm), EstressT (|∇ψ|), EstressNE (n·Estress over its semiconductor peak) and ElecStress (n at stress, cm⁻³), as written by `StressFields` (`radIV.tcl:419-428`);
- per node per bulk region, keeping the separate per-region values at the interfaces (x 0 and 0.015 µm);
- AlGaN and GaN are required. The other regions are optional, but not because of [x ≥ 0]: the Nitride region (the 50 nm gate nitride, x −0.05..0 in both decks; in the SiN deck it is one region with the passivation, x −0.30..0) has nodes at x = 0, and FLOOXS gives them band, dam2 and strike TrapN from Nitride's own Estress. That TrapN is inert: IonizedAcceptor exists only in GaN and AlGaN, and `insTrapSign` is 0. Metal and gas lie at x < 0 and get none. So TrapN is compared in AlGaN and GaN only (S0-3, G4).

**What not to take:**
- DevPsi, Qfn, Qfp, Elec, TrapN, TrapFrozen, FrozenFlag, TeTrap, IonAcceptor. The state is at the stress bias.
- radIV zeroes DevPsi, Qfn and Qfp at load (`radIV.tcl:351`), and `Initialize` resets TrapN, TrapFrozen, FrozenFlag and TeTrap (`GaN_modelfile_masterD:184-210`).
- So the FANGS run starts from its own fresh deck at rest, with the traps at rest.

**Matching and checks:**
- **Matching:** by (x, y) within the region, to 1e-6 µm (a thousandth of the smallest spacing, 1 nm). Refuse a run node with no source value, or a source node in AlGaN/GaN with no run node.
- **Settings:** carry the settings line into the `.npz` and check it against fixed expectations on the state; refuse a state that fails any:
  - deviceDeck matching the run's passivation: rfdevice_SiN.tcl for passMat Nitride, rfdevice.tcl for HighK (a 3D run's own deck is rfdevice3d.tcl);
  - Vg_stress −10 and Vd_stress 28;
  - fpBox fixed;
  - occSafe 1;
  - meshY equal, as numbers, to `radparams.C3D`'s;
  - when present (r3d's `StateStamp` adds them to new states): deviceDim 2, passMat matching the deck, bot2d 1.5, yCoarse 2.0.
- **The run itself** must have the same meshY, yCoarse 2.0, the matching passMat, and bot2d 1.5 (2D) or bot3d 1.5 (3D).
- **Do not compare the state's line with the 3D run's settings literally:** the state is 2D (deviceDim 2, bot2d, a 2D deck), a 3D run has deviceDim 3, bot3d and rfdevice3d.tcl, so a literal comparison (what r3d's `CheckStateInfo` does with the run's deck and `StateLevers`) would refuse every 3D load: the deck always differs, and deviceDim too in states saved with C2. FLOOXS never meets this case: its `stressLoad` reads the state with `struct infile`, which brings the state's own mesh, so a state only ever loads into the dimension it was saved in.
- **Where the FLOOXS checks are:** at 277f30a, `CheckStateInfo` (`radIV.tcl:327-337`) compares only Vd_stress, Vg_stress, deviceDeck and the FP box; occSafe and meshY are recorded but not compared. r3d (C2 of [[3d-strike-sweep]]) also compares occSafe, meshY and the other `StateLevers` keys.
- **Contacts:** the FP contact node list (`B FP Metal`) equals FANGS's (section 4).
- **Peaks after loading** (FLOOXS `peak`, 54341307 summaries):

| Deck | Estress, GaN (V/cm) | Estress, AlGaN (V/cm) |
|---|---|---|
| SiN c3d | 8.681049e5, at the AlGaN/GaN interface | 9.994811e5 |
| HighK c3d | 5.014358e5 | 5.734858e5 |

- **3D:** the same (x, y) values are written on every z plane.

## 7. Bias protocol and retries (`IdVdCurve`, `radIV.tcl:775-804`; `drivers/biasRetry.tcl`)

The run order (`radIV.tcl` section 7, `:839-875`):
1. Build the deck and load the stress fields.
2. `DamageIn` (section 2).
3. Measure:
   1. Ramp the gate 0 → +1 V in 10 equal plain solves (`Ramp G 0.0 1.0 0.1`, no FillStep), each through `Reach` with bisection.
   2. `CaptureTraps`.
   3. Write the Vd 0 row: `0.0, Id, Id, 300.0`.
   4. For i = 1 … round(Vd_max/Vd_step), set Vd = i·Vd_step, computed as i × 0.1 in floating point. Run `Reach D <previous Vd> <Vd> retryDepth fill=1`, then write the row. On failure print `IDVD GAVE UP at Vd=<Vd>` and stop the curve.
   5. `noRampBack` 1: no ramp back.

**`Reach c vPrev v depth fill`** (`biasRetry.tcl:37-47`):
- `SaveState`: TrapFrozen → TFsave, TeTrap → TEsave, `device store`.
- `TryBias`: set the contact, solve, and with fill = 1 run `FillStep 4 0.5`. Any failed solve inside counts as a failure.
- On failure: print `RETRY <c> <vPrev> -> <v> failed (depth <d>)`, then `RestoreState` (`device restore`, TrapFrozen and TeTrap back), set the contact back to vPrev, and if depth > 0 reach the midpoint and then v, each with depth − 1.
- **Every converged sub-step runs its own FillStep, including the midpoints.** So a bisected step captures more than an unbisected one, and post-collapse Id depends on the step history ([[retry-bisection]]). The port must keep exactly this.

**Peak Te column:** `te` from the last FillStep of the last converged sub-step, i.e. the peak of TeTrap in GaN after the fourth update. In 3D it is the peak over the whole slice.

**Newton:**
- `Math iterLimit` 300 from the deck; `loadIterLimit` 50 replaces it for the whole run when set (set before the solver is built, `radIV.tcl:373-378`);
- `updateLimit` 1e-3 (FLOOXS default);
- the Abs/Rel errors of the model files;
- `dampValue` 0.05 as in section 2.

**Current:** Id = |drain Qfn flux| × 1e6 mA/mm (`IdDev`, `radIV.tcl:388-392`), divided by W3d in 3D, where the flux is the total through the slice.

**Log markers** (the sweep check in [[sweep-pattern]] reads these):
- `RETRY …`, `IDVD GAVE UP at Vd=`, `RAMP GAVE UP`, `DAMAGE solve failed at scale`;
- a final `RADIV DONE tag=<label>` (or the FANGS equivalent, named once in its kb);
- **new:** the Newton iteration count of every converged solve. With `loadIterLimit` 50, a converged solve that needs more than 25 iterations means rerunning that case at 300 (the test C1 criterion of [[run-cost]]).

## 8. Output file contract

Every file goes in the task folder, prefixed by the label (= tag). Values have at least 7 significant digits; separators are ", " as in FLOOXS's CSVs.

**`<label>_IdVd.csv`** (exactly radIV's columns, no header):
- columns: Vd (V), Id_dev (mA/mm), Id_ext (mA/mm, equal to Id_dev since Rgd is 0), peak Te (K);
- one row per converged Vd point, starting with the Vd 0 row with Te 300.0;
- in 3D, Id is divided by W3d.

**`<label>_stripes.csv`** (not built: stripes skipped by Ian on 2026-12-07; kept as the spec if they come back):
- **Header line:** `# z_edges_um: z0 z1 … zK` (space-separated, z0 = 0, zK = W).
- **Rows:** `Vd, I_1, …, I_K`, one per IdVd row, at the same Vd values.
- **I_k** is the electron current through stripe k of the plane y = y_cut. It is summed over the semiconductor depth from the discretised fluxes of the y-directed edges that cross y_cut, with y_j < y_cut ≤ y_j+1. Units: mA per mm of total slice width (current × 1e6 / W). The sign is positive in the direction of the drain current.
- **Splitting an edge's flux between stripes.** On the brick mesh every y-directed edge lies on a z plane, and its discretised flux is the flux density along the edge times the area of its dual face, which is the sum of the quarter faces (hx/2 · hz/2) of the bricks around it. Stripe k runs from z_(k−1) to z_k.
  - **Under 2a** the stripe edges are the z planes, z_0 … z_K. An edge on plane z_m gives stripe m the part of its dual face in z_(m−1)..z_m (half that interval) and stripe m+1 the part in z_m..z_(m+1) (half that one); an edge on a wall plane gives its one half-interval to the one stripe beside it. That is, sum the per-brick contributions to the edge flux by the brick's z layer. An edge on a stripe edge is split this way, never given whole to one side.
  - **Under 2b** (control volumes), each plane's whole dual face goes to its own stripe.
  - Any split gives the same Σ_k I_k, so only the z-uniform check below catches a wrong one.
- **Check:** Σ_k I_k equals Id within 1e-3 relative (above 1 mA/mm). The only possible loss is electron current to the buffer contact on the drain side of the cut. Log the largest mismatch per run.
- **Check (G3):** a z-uniform case gives I_k proportional to the stripe width, I_k / (z_k − z_(k−1)) the same for every k within 1e-6 relative (above 1 mA/mm).
- **In 2D (G2 runs):** K = 1, edges `0 1`, so I_1 = Id tests the integrator.
- **The cut y and the stripe edges** are run settings. Their values are decisions 1 and 2.

**`<label>_zprof_Vd<vd>.csv`** (`<vd>` printed `%.2f`, e.g. `_zprof_Vd1.30.csv`; since HEMTRAD-FANGS 2774496, a run with several y values writes `<label>_zprof_y0.550_Vd0.025000.csv`, so names at fine Vd steps no longer collide):
- **Header:** `z_um, n2deg_cm3, trapfill_x0.008_cm3, Te_K, Ey_Vcm`.
- **Rows:** one per z plane, node values (no z interpolation), at the strike-centre y.
- **Columns:**
  - n2deg = Elec at the first GaN line below the interface (x 0.01601 µm);
  - trapfill = IonAcceptor (filled acceptors, cm⁻³) at x 0.008 µm, mid-AlGaN, where the barrier traps fill with hot electrons ([[step-mechanism]]);
  - Te = TeTrap and Ey = |∂ψ/∂y| (V/cm), both at x 0.01601 µm.
  - These follow vdCuts (`radIV.tcl:761-773`).
- **Strike-centre y:** the y0 of the first strike entry. Every planned y0 is a y line (section 3); otherwise interpolate linearly between the two nearest y lines.
- **When:** the Vd points and the extra files for strikes at other y are decisions 3 and 4.

**VTK:**
- `<label>_Vd<vd>.vtk`, at the Vd values the case table lists (default none);
- fields DevPsi, Elec, IonAcceptor, TrapN, TeTrap and |∂ψ/∂y|;
- about 0.1 GB each; delete them from HPG after the rsync.

**`<label>_summary.txt`:** as radIV's:
- the stress file loaded and its settings line;
- the loaded Estress peaks in GaN and AlGaN;
- each strike entry;
- the field-scaled strike peak (`gaussF damage times (Estress/5.0e5)^4.0: peak …`);
- the damage line with peakN in GaN and AlGaN;
- ends with `done`.

**Hand-back:**
- the FANGS agent keeps the outputs in its own run folder (`~/HEMTRAD-FANGS/runs/<RUN>/` after the rsync) and tells the HEMTRAD session;
- the HEMTRAD side copies the CSVs to `data/rad3d_fangs/<RUN>/`, with a README giving the FANGS commit, the FANGS tree (e.g. `fangs-3af77fc`), the job IDs and the table name, as `data/rad3d_fangs/README.md` did on Nov 18;
- the FANGS agent never writes into this repo.

## 9. Where runs write, job scripts

- **Runs write in the HPG home.** The ee1 `/blue` has been at its 1 TB quota since 2026-11-30 ([[hpg-workflow]]). Use a project copy in the HPG home, e.g. `/home/ianstafford/blue/ee1/ianstafford/fangs-r3d/`: an rsync of the workstation project tree, as `proj/` is on `/blue`, with runs in its `runs/<RUN>/`.
  - Record the path in the FANGS kb (`repo-locations`).
  - A distinct name avoids confusion with `/blue/ee1/ianstafford/HEMTRAD-FANGS`.
- **Read only from `/blue`:** the FANGS trees and the conda env. Nothing may be written there.
  - Set `PYTHONDONTWRITEBYTECODE=1`.
  - Set `TMPDIR` to the run folder or the node's job scratch.
  - Do not rebuild FANGS under `/blue`.
- **Space:** the home is 40 GB, with about 22 GB free after the Dec 5 clean-up. The whole sweep needs under 3 GB: CSVs, the converted 2D states (about 15 MB each) and a few VTK files. No 3D states are kept.
- **Every 3D job script sets `ulimit -c 0`.** A core from a 32-160 GB task would fill the home quota.
- **SLURM:**
  - `--account=ee1 --qos=ee1-b`; check `squeue -A ee1` first;
  - partition `hpg-milan,hpg-turin` (as `sweeps/radIV.slurm` since 2026-12-05);
  - STRUMPACK at 8 threads;
  - resource asks from the plan's cost table: W 0.25 at 8 CPU, 32 GB, 12 h; W 1 at 8 CPU, 64 GB, 24 h; W 2-4 at 8 CPU, 96 GB, 2 d.
- **No checkpoints inside a 3D Id-Vd.** A task that hits its limit is lost.

## 10. Gates the FANGS side must pass

A failed gate stops the ladder ([[3d-strike-sweep]]). Each result goes to the HEMTRAD session with its numbers.

The drop rule throughout: drops are episodes of `analysis/common.drop_episodes(v, i, 8.0, "hyst")` (start a drop at a step falling more than 1.0 mA/mm, continue while each step falls more than 0.5 mA/mm). The HEMTRAD side judges with that function.

| Gate | Where | Runs | Pass |
|---|---|---|---|
| **S0-3** transfer | local | Convert the SiN c3d 28 V state (section 6). FANGS 2D and a 3D W 0.25 slice (9 planes) load it and place (a) N1 with `* *`. The 3D slice alone also places (b) N1 over z `*`..0.125 (σz 0.03, σx 0.03): C1 refuses z limits in 2D (section 5). Write TrapN per node after DamageIn: region, x, y, z, TrapN | The four fields equal the FLOOXS node values to 1e-12 relative on every plane. TrapN is compared in AlGaN and GaN only (section 6). (a) TrapN equals FLOOXS 2D on every plane to 1e-6 relative; no existing run wrote FLOOXS TrapN per node (54341307_1 wrote only its summary and `_cuts.txt`), so the reference is decision 9 (default: the section-2/5 formula evaluated from the FLOOXS Estress node values, as for (b)). Cross-check: the summary peaks of 54341307_1, peakN 7.609784e18 (GaN), 1.352597e19 (AlGaN), gaussF peak 5.911664e18, within 1e-6. (b) TrapN equals the section-2/5 formula evaluated from the FLOOXS Estress node values to 1e-6. The 8-element `* *` entry with σx = σ equals the 4-element entry to 1e-12 |
| **G2a** regression | HPG, FANGS 2D, UMFPACK | The 9 lines of `params_costLeanLoad.txt`, levers unchanged (iterLimit 300, retryDepth 8, Vd_max 12), each loading its converted state. The G1 cases when they exist (pre-irradiation; A, B, A+B), each with the levers of its own FLOOXS line: the r3d 2D tables (e.g. `params_r3dMap.txt`) use LOAD_FAST and Vd_max 6 | Against 54341307 / G1. Before the first drop: Id within 0.1% (Vd 0 excluded). Every drop starts at the same Vd step, with the same drop count. After the first drop starts: within max(5%, 3 mA/mm). Summary peaks within 1e-6 of FLOOXS's. Stripe I_1 = Id within 1e-3. Judged range: decision 6 |
| **G2b** solver | HPG, FANGS 2D | STRUMPACK against UMFPACK on the G2a cases, STRUMPACK's first run through a collapse | As G2a |
| **G3** 3D = 2D | HPG, FANGS 3D, STRUMPACK | z-uniform (`* *`, 8-element form) pre-irradiation, N0 and N1 at W 0.25; pre-irradiation at W 1; 3D settings (LOAD_FAST), the stage-1 z lines (W 0.25: 9 planes, W 1: 15) | Against FANGS 2D with the same settings: Id within max(1%, 3 mA/mm) to 3 V and max(1.5%, 3 mA/mm) above (the old rod check gave 0.989-0.995 at 3.25-4 V). Same onset step; drop size within 10%. W 1 pre-irradiation within 0.2% of W 0.25. Stripes sum to Id; in the z-uniform cases I_k is proportional to the stripe width within 1e-6 (section 8). No converged solve above 25 iterations |
| G4 (joint) | local | Brick-fixed FLOOXS 3D (BiCGSTAB, HEMTRAD side) against FANGS 3D on a coarse slice: bot3d 1.0, yCoarse 3, W 0.5, about 13 planes; a half-width plain strike, no stress, to Vd 1 V. Levers come with the HEMTRAD G4 params | TrapN equal at every AlGaN and GaN node (section 6); Id within 0.5% |

Earlier steps are on the HEMTRAD side: S0-1 regression, S0-2 mesh build, S0-4 stress (already made by costLeanStress) and G1 (FLOOXS c3d references, partly made by costLeanLoad).

## 11. FLOOXS 2D references (lean mesh, job 54341307)

- **Where:** workstation `/home/staffian/HEMTRAD/results/20261205_costLeanLoad/task_<i>/<label>_IdVd.csv` (read only). Line i+1 of `sweeps/params_costLeanLoad.txt` is task i.
- **Logs:** no crash, no core. The only `GAVE UP` lines are the two HighK stops (tasks 6 and 7), which the fs5 references also have.
- **Drop rule:** as section 10. "0.40" means trapLevel 0.40 with damPeak 3e17. "N1-N3" are 1-3 strikes at y 0.55 / 0.50 + 0.60 / 0.47 + 0.56 + 0.65 (8e17, σ 0.03).

| Task | Label | Case | Id at 1 / 2 / 4 / 12 V (mA/mm) | Drops | Last Vd |
|---|---|---|---|---|---|
| 0 | cost_lean_sin_c3d_d2e17_b8e17_N0 | SiN band only | 343.7 / 564.8 / 813.4 / 943.1 | none | 12.0 |
| 1 | cost_lean_sin_c3d_d2e17_b8e17_N1 | SiN N1 | 283.1 / 222.4 / 317.2 / 304.5 | 1.0-1.4 V 283.1→179.5; 10.0-10.7 V 351.3→328.5; 11.5-12.0 V 330.2→304.5 | 12.0 |
| 2 | cost_lean_sin_c3d_d2e17_b8e17_N2 | SiN N2 | 286.8 / 21.3 / 59.3 / 181.6 | 1.2-1.7 V 310.5→14.5 | 12.0 |
| 3 | cost_lean_sin_c3d_d2e17_b8e17_N3 | SiN N3 | 281.8 / 170.1 / 216.7 / 328.6 | 1.1-1.5 V 292.2→151.5 | 12.0 |
| 4 | cost_lean_sin_c3d_d3e17_b8e17_lev0.4_N0 | SiN 0.40, band only | 326.0 / 529.6 / 625.8 / 705.9 | none | 12.0 |
| 5 | cost_lean_sin_c3d_d3e17_b8e17_lev0.4_N1 | SiN 0.40, N1 | 0.5 / 3.1 / 26.3 / 136.1 | 0.4-0.7 V 104.4→0.3 | 12.0 |
| 6 | cost_lean_hk_c3d_d2e17_b8e17_N0 | HighK band only | 354.8 / 580.2 / 836.1 / – | none | 9.1 (IDVD GAVE UP 9.2) |
| 7 | cost_lean_hk_c3d_d2e17_b8e17_N1 | HighK N1 | 351.6 / 575.6 / 829.5 / – | none | 11.0 (IDVD GAVE UP 11.1) |
| 8 | cost_lean_sin_c3da_d2e17_b8e17_N1 | SiN N1 on the adaptive-step state | as task 1 to the printed digit | as task 1 | 12.0 |

Damage peaks from the summaries, for the S0-3 and G2a checks:

| Task | peakN, GaN | peakN, AlGaN | gaussF peak (GaN) |
|---|---|---|---|
| 0 | 1.817351e18 | 3.193364e18 | |
| 1 | 7.609784e18 | 1.352597e19 | 5.911664e18 |
| 2 | 7.271457e18 | 1.476741e19 | 5.605665e18 |
| 3 | 7.267387e18 | 1.264053e19 | 5.635626e18 |
| 4 | 2.726026e18 | 4.790045e18 | |
| 5 | 8.485707e18 | 1.493968e19 | 5.911664e18 |
| 6 | 2.023073e17 | 5.000000e17 | |
| 7 | 9.086824e17 | 1.480059e18 | 7.080897e17 |

The GaN peaks sit at the AlGaN/GaN interface (x 0.015 µm). All are model output, not measured data.

## 12. Settled points (2026-12-05)

**Ian (2026-12-07): skip the stripe currents for now; items 1-2 are not built.** Earlier: Ian chose item 1 (a), the stripe cut at y 0.80 only. The other items are engineering choices; the lead took the default (a) for each. The FANGS side still builds each as a run setting, so a later change only sets a value.

1. **Stripe cut y.**
   - (a) **y 0.80 µm (default):** 0.15 µm past the furthest planned strike (y 0.65 + 2σ ≈ 0.71) and just past the FP edge (0.725). The cut crosses the edges between the y lines 0.7985 and 0.8141 (16 nm).
   - (b) Also a second file at y 2.0 (mid-drift), `<label>_stripes_y2.00.csv`, to see how far the stripe pattern carries toward the drain.
2. **Stripe edges.**
   - (a) **Element layers between z planes (default):** edges = the z lines, K = planes − 1. A strike edge on a z line is a stripe edge, so the struck part is a sum of whole stripes. The flux of a y-edge on a z plane is split between the two layers beside it by brick (section 8).
   - (b) Control volumes around each plane: edges at the walls and the midpoints between planes, K = planes. This is simpler from node fluxes, but the plane at a strike edge straddles it.
3. **z-profile Vd points.**
   - (a) **Every Vd point (default):** 41 small files per 0-4 V curve, so no drop is missed.
   - (b) Only the Vd values listed per case.
4. **z profiles for strikes at several y** (S1-4, S1-5 when B ≠ A).
   - (a) **Also write `<label>_zprof_y<y0>_Vd<vd>.csv` for each further strike y0 (default).**
   - (b) Only at the first strike's y0.
5. **3D retries.**
   - (a) **LOAD_FAST as decided for new studies (default):** `loadIterLimit` 50, `retryDepth` 3. In 2D every rescue came at the first or second halving.
   - (b) `loadIterLimit` 50 with `retryDepth` 8. Each final give-up costs about 2-3 h more at W 1 (about five more failed attempts of 50 iterations at about 32 s each). In exchange, a step that needs a deeper rescue does not end the curve. A give-up ends the curve early, and rerunning a W 1 case costs 4-8 h.
6. **G2a judged range.**
   - (a) **Run to 12 V, judge 0-6 V, record 6-12 V (default):** the 3D runs stop at 4-6 V, and the 10-12 V SiN N1 drops are mesh sensitive (they appear on fs5 and are under 8 mA/mm on fs2p5).
   - (b) Judge 0-12 V.
7. **S0-3 input.**
   - (a) **The existing 28 V c3d SiN state (default):** it exists since test C3, so no new FLOOXS run is needed, and it tests the real fields.
   - (b) A new short FLOOXS 2D stress on c3d, as the plan wrote it before C3 ran.
8. **Stress state for the 3D runs.**
   - (a) **The fixed-step c3d states (default):** the 54341307 references loaded them.
   - (b) The adaptive-step c3da states (STRESS_ADAPT, the default for new stresses; same fields within 7e-6 in the damage window).
9. **S0-3 (a) reference** (TrapN per node for the `* *` case; no FLOOXS run has written it).
   - (a) **The section-2/5 formula evaluated from the state's FLOOXS Estress node values, as for (b) (default):** no new FLOOXS run; the 54341307_1 summary peaks (GaN, AlGaN, gaussF) are the cross-check against FLOOXS itself.
   - (b) A FLOOXS per-node dump: a short local 2D run of the 54341307_1 line on the HEMTRAD side that stops after DamageIn and writes TrapN per node. radIV has no such output, so this needs a small new lever (default off) and one local run; it checks FANGS against FLOOXS's own TrapN at every node, not only at the peaks.

Related: [[3d-strike-sweep]], [[3d-plan]], [[run-cost]], [[damage-model]], [[trap-model]], [[hot-electron-capture]], [[levers]], [[fp-contact-fix]], [[stress-library]], [[mesh]], [[retry-bisection]], [[rad-model]], [[step-search-28v]], [[step-mechanism]], [[hpg-workflow]], [[sweep-pattern]], [[flooxs-builds]], [[flooxs-gotchas]].
