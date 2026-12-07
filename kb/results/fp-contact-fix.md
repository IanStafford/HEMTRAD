---
title: FP contact covered the T-gate head (fixed 2026-11-20)
tags: [results, device, bug, rad-model]
date: 2026-12-06
source: progress.md 2026-11-20 to 2026-12-06; survey finding MOD-1 (kb/workflow/cleanup-plan.md); local checks in the session scratchpad; commits 1f022cd, a8a105c, c77b59f, 55bbe89; analysis/radparams.py (R_NOV11, R_28V)
---
# The FP contact covered the drain half of the T-gate head (fixed 2026-11-20)

**What was wrong.** In all three decks (`model/rfdevice.tcl`, `rfdevice_SiN.tcl`, `rfdevice3d.tcl`) the field-plate contact box went past the FP metal.
- **The box:** x −0.571..−0.150 µm, y 0.284..0.886 µm. Its xhi used `-(SiN_Thick+HPD_Thick)` and its yhi `Gtr+FP_Offset+FP2`.
- **The FP metal itself:** x −0.57..−0.30, y 0.285..0.725.
- **What the box caught:** FLOOXS puts every border node of a material inside a contact box on the contact (`~/flooxs/src/BasePDE/Boundary/Bound.cc:99-121`). So the T-gate head's top surface (x −0.20, y 0.285..0.485) and the top of its drain-side wall were FP contact nodes.
- **Local check (mesh build only):** a test contact on that part of the head panics with "node on two contacts", while a control box on the head outside the FP box is accepted. The FP contact measures 3.61e-8, against 3.06e-8 for the FP metal alone.

**Effect.** Metal is modelled with RelEps 1e12, so a metal body with two different fixed potentials carries a smooth potential gradient. The FP is at 0 V in every driver. At the 28 V stress (Vg −10 V), the DC snapshot of the seeMap28 runs (SiN and HighK identical) gives these metal potentials relative to the FP:

| Where in the metal | Potential vs FP |
|---|---|
| Gate foot | −9.8 V |
| Head, source side (y −0.3 µm) | −9.6 V |
| Head, y 0.3 µm | −1.2 to −2.4 V |
| Head drain corner (y 0.48 µm) | −0.5 to −0.6 V |

So during the stress the head's drain edge sat near 0 V instead of the gate potential. That is the region where the SiN E⁴ stress damage concentrates (y 0.45-0.65 µm, [[step-search-28v]]) and where SiN and HighK differ. Every rad-era result that uses the stress field changed ([[rad-model]], [[step-search-28v]], [[step-mechanism]], [[see-plan]]); results below. Results with placed damage and no stress solve ([[damage-region-map]], the 3D track runs of [[3d-plan]]) ran with the old box and were not rerun; they are class B checks in [[fpfix-rerun-list]]. Pre-irradiation curves at Vg +1 had the head drain half near 0 V instead of +1 V, a smaller effect.

With the fixed box the head-edge DC field at Vg −10 / Vd 28 V is 8.8e5 V/cm on SiN and 5.1e5 on HighK, against 7.0e5 and 3.5e5 with the old box (fxSeeMap28 snapshots, [[see-plan]]). On SiN that is a factor 2.5 in E⁴, the same factor as the 28 V scale refit below.

**Fix (Ian, 2026-11-20).**
- **The decks:** the box now matches the FP metal (xhi = −(Gate_Thick+HPD_Thick)+buf, yhi = Gtr+FP2+buf). The new deck lever `fpBoxOld` (default 0) rebuilds the old box, only to reproduce pre-fix runs. This default deliberately departs from the rule that new options keep the old behaviour, because Ian asked for the bug to be fixed. Since the clean-up merge (45b9c31, 2026-12-05) the 2D box is written once, in `model/rfdevice.tcl`: `rfdevice_SiN.tcl` only sets `passMat Nitride` and sources it.
- **Local verification:** with the fix the head box is accepted and FP measures 3.06e-8; `fpBoxOld 1` reproduces the old 3.614441e-8. The 0.55e-8 difference is the head piece.
- **Saved states:** a state carries its own contacts (`B FP Metal` lines in the .str file), so every library and mesh-check state saved before the fix still has the old box. `drivers/radIV.tcl` now writes `fpBox=fixed|old` into each state's settings file. On stressLoad or stressResume it refuses a state whose box differs from the run's `fpBoxOld`; a settings file without the entry counts as old.
  - The old-box library (2.3 GB) and the old mesh-check states (1.2 GB) were copied to the workstation (`~/hpg-archive/2026-12-05/`) and deleted from `/blue/ee1/ianstafford/stress/` on 2026-12-05 (Ian approved); `/blue/ee1/ianstafford/stress` keeps only the fixed library `fpfix/` (2.1 GB). The archived states load only with `fpBoxOld=1`.

**Tests of the effect (params from `analysis/genRadStudy.py`, block 2026-11-20).**

| Set | What | Compare with | Status (2026-12-04) |
|---|---|---|---|
| fpFixPre | Pre-irradiation Id-Vg / Id-Vd, both decks | radMap1 sin_ref / hk_ref (calibration) | Done, 52134553 |
| fpFixStress | The 28 V stress library with the fixed box, both decks, saved every volt to `/blue/ee1/ianstafford/stress/fpfix/` | The old library: lateral field along y under the head drain edge, (E_SiN/E_HK)⁴ over y 0.45-0.65 (old: 17 / 30 / 17 / 8.3 / 3.7) | Done, 52134552 (SiN reached 28 V after 47.8 h) |
| fpFixLoad (after fpFixStress) | SiN stress-only at scale 1.5 / 1.6 / 1.8e18; mesh-robust 8e18 series N1-3 (with vdCuts); row A 6e18 N1-3; field-scaled band b N1-3; HighK N0, 8e18 N1-3, band b N1-3 | Rounds A-C, I; does SiN still collapse and HighK not, and do the steps survive? | Never run: replaced by the scale refit (fpFixScale28) and the 28 V remakes at 6e17 |
| fpFixEB1 | The Nov 11 model (17.66 V stress), all six cases | radEB1, the reference curve in every old-box step figure | Done, 52134554, plus fpFixEB1p 52140899 (stress pinned at 17.66 V) |
| fpFixMesh, fxMeshStressM10 | The SiN 28 V stresses on the m5fix (5 nm) and m2p5 (2.5 nm) meshes, and on m10 (10 nm uniform) | The old mesh-check states | Done: 52135538 reached 28 V on both meshes; 52357005 saved the m10 28 V state |

## Results (2026-11-21 to 2026-12-04)

- **Pre-irradiation curves: nearly the same, and identical at Vg 0** (fpFixPre 52134553 against radMap1; fxRadHV 52357001 against radHV; figure `figures/rad/fpfix/pre_contact.png`, `analysis/plot_fpFixPre.py`).
  - Id-Vd at Vg +1: +0.3 to +0.8% (SiN 884 → 890, HighK 875 → 882 mA/mm at Vd 4 V).
  - Id-Vd at Vg 0: identical to the last printed digit (at most 1e-4 mA/mm), because the gate and FP are both at 0 V. It is the control that nothing else changed between the runs.
  - Id-Vg at Vd 0.1 V, above 1 mA/mm: −1.2 to +0.7%. The change has the sign of Vg (negative below 0 V, positive above), as expected when the head's drain half follows Vg instead of 0 V. It is largest at Vg −2.2 (SiN −1.0%, HighK −1.2%). Vth −2.997 → −2.998 V; peak gm −0.7% (SiN) and −0.8% (HighK).
  - Off-state Id at Vg −4 (~1e-9 mA/mm): HighK unchanged, SiN 2.6e-9 → 4.3e-10.
  - **Not the same: the field in the off state.** At the 17.66 V stress (Vg −10) the peak field in the damage region (y ≥ 0.3) is about 1.5× higher on SiN and 1.6× on HighK, from the 4.7× and 6.4× damage ratios and the E⁴ scaling. The device is still unirradiated when that field is taken.
  - The Vd 10 V transfer curve of the HfO2 calibration moves more than the Vd 0.1 V one: −2.4% at Vg −2 and +1.6% at +1 V, rms against experiment 1.8 → 2.6% ([[calibration]]). Not measured yet with the fixed box: pre-irradiation sweeps at Vg −2 (curve tracer).
  - Non-biased curves (fpFixEB1 nb cases) moved by under 1%.
- **Biased, Nov 11 levers (damPeak 7e18):** the fixed box gives about 5× more damage at the 2DEG row (fpFixEB1 52134554, fpFixEB1p 52140899).

| Deck | Peak acceptors, GaN side (old → fixed) | AlGaN side (old → fixed) |
|---|---|---|
| SiN | 5.9e18 → 2.7e19 | 1.2e19 → 5.4e19 |
| HighK | 6.6e17 → 4.2e18 | 1.0e18 → 6.5e18 |

- **The curves:**
  - **SiN biased** now collapses completely at 0.1-0.4 V (old: a 375 → 248 mA/mm step at 1.4-1.8 V, then 370 at 10 V).
  - **HighK biased** drops 489 → 409 at 2.2-2.7 V and ends near 500 at 10 V (old: flat, 951).
  - The free stress ramp stopped at 17.77 V (SiN) and 17.93 V (HighK), against 17.66 V before; the pinned 17.66 V runs give the same curves.
- **Read:** the old box held the head's drain edge near 0 V and shielded the field at the gate edge. Every damage scale fitted with the bug (7e18 at 17.66 V, 1.5e18 at 28 V) is about 5× too strong with the fixed geometry. The SiN/HighK damage ratio falls from about 9× to 7×.
- **Refit of the Nov 11 model (fpFixScaleEB1 52223190, 2026-11-22; figure `figures/rad/fpfix_scale_eb1.png`):** damage scale 1.5e18 with the fixed box reproduces the old-box 7e18 curves.
  - SiN biased: 376 → 223 mA/mm at 1.5-2.0 V and 397 at 10 V (old 375 → 248 at 1.4-1.8 V and 370).
  - HighK biased: flat, 955 at 10 V (old 951). It stays flat up to 3e18 (889 at 10 V), so the SiN-vs-HighK contrast is fully back.
  - The scale is 4.7× lower, matching the extra damage. The old curve's small second SiN dip near 7 V does not appear.
  - The same factor would put the 28 V scale near 3e17. The scan below shows that is wrong: it is about 6e17.
- **28 V scale scan (fpFixScale28, HighK 52354341 and SiN 52385669, 2026-11-24).** SiN stress damage only, against the old-box C_p1.5_N0 (395 → 281 mA/mm at 1.6-2.0 V, 432 at 12 V):

| damPeak | SiN drop | Id at 12 V | rms vs old |
|---|---|---|---|
| 1e17, 2e17, 3e17 | none | 796 at 3e17 | - |
| 5e17 | 481 → 421 at 2.0-2.4 V | 523 | 105 (lowest) |
| 7e17 | 332 → 120 at 1.3-1.7 V | 316 | 153 |
| 1e18, 1.5e18 | collapse to ~0 | ~0 | - |

  - The old curve lies between 5e17 and 7e17 (about 6e17): a factor 2.5, not the 4.7 found at 17.66 V.
  - HighK has no drop at any of these scales; 7e17 is closest (rms 1.1), and 1.5e18 is slightly low (921 at 12 V).
  - **Refined (fpFixScale28b 52585664, 2026-11-24): the 28 V SiN scale is 6e17, a ratio of 0.4 to the old 1.5e18.** SiN 6e17 gives 398 → 266 mA/mm at 1.6-2.0 V and 428 at 11.9 V (rms 11.8 against the old curve); 5.5e17 gives 437 → 345 (rms 50.6), 6.5e17 361 → 190 (rms 78.8). HighK 6e17 is flat (961 at 11.0 V). `R_28V` in `analysis/radparams.py`. The head-edge DC field ratio to the fourth power is 2.5 on SiN ([[see-plan]]), the same factor.
- **Nov 11-based remakes (2026-11-24, scale ×1.5/7):**
  - fxRadStrikeN 52357003: the SiN drop is 414 → 306 with no strike and 413-414 → 341-346 with 1-3 strikes, moving from 1.6-2.0 V to 1.9-2.3 V. HighK has no drops, and its 10 V currents are within 1% of the old.
  - fxRadStrike2 52357002: strikes from y 1.2 to 3.1 µm leave the drop at 414-415 → 307; at y 0.8 it is 413 → 341.
  - fxRadHV 52357001: SiN biased to 23 V has further dips at 10.2-11.4 V (456 → 413) and 12.6-14.2 V (429 → 413). Four tasks gave up early, at 10.6, 12.2, 14.8 and 23.2 V.
  - fxSeeMap28 52357004 (figures `figures/see/map28_fix_holeJ.png`, `map28_fix_elecJ.png`): the strike transient barely changes. Drain current at 1 ns is 1.910 against 1.913 mA (SiN) and 1.947 against 1.957 (HighK), substrate hole current 0.338 in both decks. The old box showed a spurious 4.5e-5 A/µm between the gate and FP contacts through the head metal; with the fix it is ~1e-14. Figures for the rest: `figures/rad/fpfix/{nov11_IdVd,strikeN_IdVd,strike2_radHV}.png` (`analysis/plot_fpFixRemakes.py`).
- **The y ≥ 0.30 µm damage cut-off is no longer needed (fxNoCut28 52605290, 2026-11-24).** Stress-only Id-Vd with the cut-off moved to y 0.0 (so the gate foot is included, 1.2e17 at y 0.16, 2% of the 5.3e18 head peak on SiN) is the same as with y ≥ 0.30: rms 0.2 and 0.1 mA/mm on SiN (N0 6e17 and 5e17: drops 398 → 266 and 481 → 421 in both), 0.7 and 0.6 on HighK (no drop; 6e17 to 11.9 V, 5e17 to 10.6 V). With the old contact the foot field was as large as the head field, so the cut-off mattered; with the fixed one it doesn't. It can be dropped as a fitted choice.
- **28 V round remakes (commit c77b59f; 19 studies, 262 tasks, jobs 52610347-52610365, 2026-11-24/25).** Ian's instructions: refit the scale first (Nov 21), then remake everything after the Nov 11 model (Nov 22). Rounds S and A-K, the m10 / m5fix / m2p5 mesh checks and the vdCuts runs, each loading its fixed-box state, with every field-dependent density ×0.4 (`R_28V`: damPeak, dam2 if field-scaled, damGauss when gaussFieldM > 0, damGaussF; plain strikes unchanged). Row E vs30 (3 cases) was dropped: no fixed-box state above 28 V. 260 completed and 2 cancelled (52610350_9 and 52610356_10, flat HighK curves stuck in a Newton loop at 11.0 and 11.5 V; the curves up to there are kept). Figures (commit 55bbe89): `figures/rad/fpfix/series_{A..K}.png`, `series_overview.png`, `series_best3.png`, `strike28_fixed.png`, `fieldscaled_fixed.png`, `fieldscaled_segments_fixed.png`, `mesh_series_fixed.png`, `mesh_deliverable_fixed.png`, `meshchk_steps_fixed.png` (`analysis/plot_fxSeries28.py`, `plot_fxStrike28.py`, `plot_fxFieldScaled.py`, `plot_fxMeshSeries.py`). Details: [[step-search-28v]].
  - **Plain-strike steps survive the mesh check.** Trap 0.40 eV / 7e18: 1 / 2 / 3 drops for 1 / 2 / 3 strikes on 5 nm (m5fix) and 2.5 nm (m2p5); trap 0.30 / 8e18: 1 / 2 / 3 at 2.5 nm and 2 / 3 / 3 at 5 nm; one drop without strikes (`figures/rad/fpfix/step_series_fixed.png`, `analysis/plot_fxStepSeries.py`).
  - **No deck contrast with plain strikes.** HighK drops with the same strikes (library: 6e18 2 / 1 / 1, 8e18 3 / 4 / 1 drops). No strike density gives SiN steps with HighK flat: SiN's extra steps start at 5e18, where HighK starts to drop too (`figures/rad/fpfix/contrast_density.png`, `analysis/plot_fxContrast.py`).
  - **Field-scaled and hybrid rounds H-K** (full stress band at 6e17): SiN has one drop for every strike count; HighK is flat or nearly (round K hyb_far4e18 and n4e18 give HighK 1 / 1 / 0).
- **Field-scaled strikes on a weak stress band (fxFieldStrike1 52761027, 2026-11-25; `figures/rad/fpfix/fieldstrike1.png`).** Band 2e17-4.5e17 plus 1-3 field-scaled strikes (σ 30 nm, y 0.47-0.65 µm): HighK flat in all 36 runs; SiN one drop in most runs, two only with a single strike at base density 8e17. This is the model of the data pack Ian asked for on Nov 30 (band 2e17, strikes 8e17, trap 0.30; its 8 curves, 6 from job 53609574 and 2 run locally, equal the study runs: N1-3 fxFieldStrike1, N0 fpFixScale28). Current model: [[rad-model]].
- **Step mechanism re-checked on the fixed contact** (vdCuts runs fxRadStepDiag 52610361 and fxRadStepDiag5 52610362; commit 55bbe89). The voltage across a damaged spot ("pocket") when it first switches comes out at 0.46-0.60 V over 13 first switches (commit 55bbe89); the old-box range drawn in the figure is 0.46-0.59 V. Figures `figures/rad/fpfix/pocket_threshold_fixed.png` (`analysis/plot_pocketThreshold.py`, `analysis/pocketSwitches.py`), `pocket_volts_fixed.png`, `pocket_volts_fixed_m5.png` (`analysis/plot_pocketVolts.py`, old-box runs drawn dashed) and the channel profiles in `figures/rad/fpfix/diag/`. Earlier check on the stress band alone: 0.46-0.57 V at the start of the drop for 5e17-7e17 ([[step-mechanism]]).
- **Strike transients on the fixed deck** (the fxSeeMap28 snapshots, `figures/see/strike_field_28V.png`; fxStrikeField28 52605291, 7 of 8 runs, `figures/see/strike_field_bias.png`). A gate-only stress (Vg −10, Vd 0) leaves a head-edge field of 7.8e3 V/cm (SiN) and 5.4e3 (HighK), so it gives essentially no damage in this model ([[see-plan]]).
- **Status (2026-12-06):** every current result of the A1 list is remade, and the figures are committed ([[fpfix-rerun-list]]). Not rerun: the class B checks (Vg −2 curve-tracer studies, field-plate cuts, Vg +1 placed damage, 3D track-only) and the superseded models of A2. The old-scale fpFixLoad set was never run. The mesh check of the field-scaled single-strike cases runs on the fixed contact: fs5 is done (fxFsMeshStress 54018785, fxFsMeshLoad 54018786 tasks 0-5 and 12-13; first SiN drop mesh-robust, single-strike second drop not, HighK flat), fs2p5 is done (fxFsMeshResume 54243913 variant b, then fxFsMeshLoad tasks 6-11, read 2026-12-06: the first drop keeps its onset, and no second drop of 8 mA/mm or more remains; [[step-search-28v]]). Related: [[cleanup-plan]], [[levers]], [[device-structure]].

Which figures and published pages were remade, marked pre-fix or still need a check: [[fpfix-rerun-list]].
