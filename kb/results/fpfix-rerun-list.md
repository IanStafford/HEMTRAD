---
title: Figures to rerun after the FP contact fix
tags: [results, figures, plan, rad-model]
date: 2026-12-04
source: figure inventory workflow wf_66ec8acb-5c0 (four classifiers and a completeness critic over figures/, archive figures and dashboard/fig/); Nov 18 deck read 2026-11-22; status from progress.md to 2026-12-04 and commits 1f022cd, 0d1cbfd, 7e28150, 559567c, f962703, f770289, 576837b, b8f8497, 92b11c7, 55bbe89, 9cd39be, d6fcfbf
---
# Figures to rerun after the FP contact fix

Every simulation before 2026-11-20 used the FP contact box that also held the drain half of the T-gate head at the FP potential ([[fp-contact-fix]]). What changes depends on the bias:
- **Stress field at Vg −10 V (or another off-state bias):** about 5× more gate-edge damage at the same scale at 17.66 V. The scale refit restores the Nov 11 curves at 1.5e18 (was 7e18) and the old-box 28 V curve at 6e17 (was 1.5e18; `R_28V` 0.4).
- **Pre-irradiation and non-biased curves at Vg +1:** under 1% (pre Id-Vg at other Vg: up to 1.2%; identical at Vg 0).
- **Vg −2 curve-tracer studies:** not measured yet.

**Scope.** The inventory covers 118 figure items (frames folders counted as one), 36 archived static-era PNGs and the 63 web copies in `dashboard/fig/`.

| Class | Count |
|---|---|
| Must rerun (A) | 45 figures and data files, 19 with a dashboard copy |
| Check (B) | 84, plus their web copies |
| Unaffected (C) | 5 |

## A1. Current results to remake: all done (2026-12-04)

The old-box figures stay where they were (`figures/rad/step28/`, `figures/rad/strike28/`, `figures/rad/radFinalEB_IdVd.png`) as history. The 28 V remakes are the 262 tasks of commit c77b59f (jobs 52610347-52610365, field-dependent damage ×0.4; 260 completed, 2 cancelled). Fixed-contact figures are in `figures/rad/fpfix/` unless another folder is given.

| What | Old-box figures | Remade by | Fixed-contact figures (commit, script) |
|---|---|---|---|
| Nov 11 model (17.66 V stress) | `figures/rad/radFinalEB_IdVd.png` | fpFixScaleEB1 52223190 (scale 1.5e18); fpFixEB1 52134554 / fpFixEB1p 52140899 at the old 7e18 | Done: `figures/rad/fpfix_scale_eb1.png` (1f022cd, `analysis/plot_fpFixScale.py`), `nov11_IdVd.png` (0d1cbfd, `analysis/plot_fpFixRemakes.py`) |
| 28 V scale | `figures/rad/step28/rad28fit.png` (the Nov 18 deck slide "28 V stress, no strikes") | fpFixScale28 (HighK 52354341, SiN 52385669), fpFixScale28b 52585664: SiN 6e17 | Done: `scale28_fit.png` (55bbe89, `analysis/plot_fxScale28.py`) |
| 28 V strike series (rounds A-F; G-K also remade) | `figures/rad/step28/series_*.png` (9 files, including `series_deliverable.png` and `series_fs_bandb.png`), `step_best3.png`, `step_highlights.png` | fxRadStepA-K 52610348-52610358 | Done: `series_{A..K}.png` (one grid per round), `series_overview.png` (drops per strike count for every setting), `series_best3.png` (the three curves of `step_best3.png`) (55bbe89, `analysis/plot_fxSeries28.py`). No file of the same layout as `step_highlights.png` was made |
| Mesh-robust series | `figures/rad/step28/mesh_series.png`, `mesh_deliverable.png`, `meshchk_steps.png` | fxMeshChkLoad_m10 52610359, fxMeshChkLoad_m5fix 52610360, fxRadStepM / M2 / M3 52610363-52610365, on the fixed m10 (fxMeshStressM10 52357005), m5fix and m2p5 (fpFixMesh 52135538) states | Done: `mesh_series_fixed.png`, `mesh_deliverable_fixed.png`, `meshchk_steps_fixed.png` (55bbe89, `analysis/plot_fxMeshSeries.py`); `step_series_fixed.png` (b8f8497, `analysis/plot_fxStepSeries.py`) |
| Step mechanism | `figures/rad/step28/diag/pocket_volts.png`, `lib_{C_N0,A_N1,B_N2,A_N3}.png` | vdCuts runs fxRadStepDiag 52610361 (library) and fxRadStepDiag5 52610362 (m5fix, plus one library case) | Done: `pocket_volts_fixed.png`, `pocket_volts_fixed_m5.png` (`analysis/plot_pocketVolts.py`), `pocket_threshold_fixed.png` (`analysis/plot_pocketThreshold.py`, `analysis/pocketSwitches.py`), `diag/lib_{C_N0,A_N1,B_N2,A_N3}.png`, `diag/m5_E_lev0.4_N2.png` (55bbe89). First switches at 0.46-0.60 V over 13 switches ([[step-mechanism]]) |
| Field-scaled strikes (rounds H, I) | `figures/rad/step28/fieldstrike_H.png`, `fieldscaled_series.png`, `fieldscaled_segments.png` | fxRadStepH 52610355, fxRadStepI 52610356 (J, K: 52610357, 52610358) | Done: `fieldscaled_fixed.png`, `fieldscaled_segments_fixed.png`, `series_H.png`-`series_K.png` (55bbe89, `analysis/plot_fxFieldScaled.py`). New on the fixed contact: fxFieldStrike1 52761027, `fieldstrike1.png` (92b11c7, `analysis/plot_fxFieldStrike1.py`) |
| Round S strike count at 28 V | `figures/rad/strike28/strike28_1.5e18.png`, `strike28_2e18.png` | fxRad28strikeL 52610347 (stress scales 6e17 and 8e17) | Done: `strike28_fixed.png` (55bbe89, `analysis/plot_fxStrike28.py`) |
| Strike transients at 28 V | `figures/see/map28_holeJ.png`, `map28_elecJ.png` | fxSeeMap28 52357004 | Done: `figures/see/map28_fix_holeJ.png`, `map28_fix_elecJ.png` (0d1cbfd). Added since: `figures/see/strike_field_28V.png` (f962703) and `strike_field_bias.png` (fxStrikeField28 52605291, 576837b) |

Also made on the fixed contact, with no old-box counterpart: `pre_contact.png` (pre-irradiation, old vs fixed contact, 7e28150) and `contrast_density.png` (plain-strike density scan, f770289).

## A2. Superseded models: marked "pre-fix", not rerun

These plot models that were already replaced before the fix: the Oct 17 V finals, the hand-placed second site, the Nov 13 strike counts. Rerunning them adds nothing, so their captions are marked pre-fix instead. **Status (2026-12-04):** none rerun, except the Nov 12-13 checks that Ian asked to remake (below). [[rad-model]] marks all its dated sections as old box. In the repo copies of the dashboard pages (9cd39be) the older day pages carry pre-fix notes and the rad-week page has a note.
- **Oct 17 V final models:** `figures/radFinal_model.png` (radFinal 47693156), `figures/radFinal8_model.png` (radFinal8 47887339), `figures/radMech_SiN_IdVd.png`, `figures/radMech_damage.png` (radFinal8/11).
- **Rad-week exploration:** `figures/rad/hotEb_final.png` (radChk2 / radFine / radEB1), `figures/rad/radExp1.png` (radExp1/1c), `figures/rad/radFine.png` (radFine Nov 5, radMulti, radMesh).
- **Nov 12-13 checks and strike counts (remade, Ian 2026-11-22: "Remake everything post Nov 11 model"; fxRadHV 52357001, fxRadStrike2 52357002, fxRadStrikeN 52357003 at the refit scale ×1.5/7; figures `figures/rad/fpfix/strikeN_IdVd.png` and `strike2_radHV.png`, 0d1cbfd):** `figures/rad/radHV_28V.png` (radHV 51027334), `figures/rad/radStrike2_pos.png` (radStrike2 51027921), `figures/rad/strikeN/{sin_IdVd,hk_IdVd,summary}.png` and `metrics.json` (radStrikeN 51174895).
- **Strike-map proof of concept:** `figures/see/poc_holeJ.png`, `poc_elecJ.png` (local, Vg −5 / Vd 10 V; superseded by map28).

## B. Check: small effect expected, one representative rerun per family

Only the calibration check has been run (status 2026-12-04, from progress.md). The other families ran with the old box and were not rerun; their figures keep the old geometry.

| Family | Figures | Suggested check | Status |
|---|---|---|---|
| Oct curve-tracer trap studies at Vg −2 V (HighK, hand-placed traps; the head drain half was ~0 V instead of −2 V) | `onsetField{1,2,3}`, the six `posMap_*` sets with their GIFs and frames, `posMapLate*`, `posSlide_*`, `sensitivity*`, `lateOnset_IdVd`, `strikeSlide_*`, `trapMapF_field_*`, `mobCompare_F_*`, `eTemp*` and `eTempStd*`, `Vg_-1V/`, `vgOnset_*`, and the 36 archived static-era PNGs | Rerun Run F and the late set at y 0.2, 1.0 and 2.4 µm at Vg −2 with the fixed box (a few pulsedIV tasks). Traps at y 0.2-0.5 sit under the head and are the most exposed. If onsets move under ~0.1 V, mark the family unchanged | Not run |
| Field-plate field cuts, Vg −2, trap-free | `figures/fieldSlide_highk.png`, `fieldPlateFM_cuts.csv`, `fieldPlateFM_sweep.csv` | First to check: they plot the head/FP field peak itself. 2 tasks of ~7 min (`archive/sweeps/fieldPlate.slurm`) | Not run |
| Calibration (Oct 1, Id-Vg at Vd 10 V, trap-free) | `figures/calib_IdVg.png` and the `calib_IdVg_*.csv` | Rerun the HfO2 transfer curve with the fixed box | Done Nov 24 (559567c; `figures/calib_IdVg_fpfix.png`, [[calibration]]): rms 1.8 → 2.6%; no refit (Ian). fpFixPre already checked the rad-era Id-Vg at Vd 0.1 (within 1.2%) |
| Vg +1 V, no stress field (hand sites, Gaussian traps, deck comparison) | `figures/rad/radMap1.png`, `radMap1_curves.png`, `radMesh_curves.png`, `placement_{4e18,8e18,w0.1}.png`, `gauss_mesh.png`, `gaussFine_decks.png`, `figures/deckVg1_IdVd.png` | One damSites case and one deckVg1 trap case at Vg +1. The pre and nb curves already moved under 1% | Not run |
| Vg 0 | `figures/Vg_0V/` | Expected unchanged: gate and FP both at 0 V | Not run; fpFixPre found Id-Vd at Vg 0 identical to the printed digits |
| 3D track-only (Vg +1, no stress) | `figures/rad3d/rad3d_fix.png`, `half3d_render.png` | Rerun one full-width and one half-width track on the fixed 3D deck. The 3D-vs-2D match should hold, because both decks had the same box | Not run as a track-only check; the fixed-box 3D deck is in use in the 3D strike sweep (FANGS G3 54530406-54530407, submitted 2026-12-07, [[3d-strike-sweep]]) |

## C. Unaffected

`figures/README.md`, `figures/device_mesh.png` (geometry only), `figures/rad3d/sin3d_track_overview.png` and `sin3d_track_closeup.png` (TRIM-based track drawings), and every figure made after the fix (`figures/rad/fpfix_scale_eb1.png`, `figures/rad/fpfix/`, `figures/see/map28_fix_*.png`, `figures/see/strike_field_*.png`, `figures/calib_IdVg_fpfix.png`).

## Published pages that show A figures

Status from git (commits named) and progress.md, 2026-12-04. A page counts as updated here when its repo copy changed; whether a page was republished to its URL is not recorded in progress.md.

| Page | Affected parts | Status |
|---|---|---|
| Work-log dashboard https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd | Day pages Oct 24-27 (radFinal8, radMech), Nov 5 (radFine), Nov 7-11 (hotEb_final), Nov 12-13 (radHV, radStrike2), Nov 14-16 (strikeN summary), Nov 17-18 (step_best3, strike28_2e18, fieldstrike_H), Nov 19 (pocket_volts, meshchk_steps, series_deliverable, map28_holeJ), Nov 20 (mesh_deliverable, mesh_series). Add a pre-fix banner to those pages; the Nov 22 page carries the new curves | Repo copy updated (9cd39be): pre-fix notes on the older pages, new pages Nov 20-22, Nov 24-25 and Nov 30-Dec 4 with the fixed-contact figures |
| Rad-model explainer https://claude.ai/artifact/FArVrMfXX8JNvoFRqYWHLu (`dashboard/rad-model.html`) | "What the model reproduces" (radFinalEB_IdVd) and radMech_damage: swap in the refit curves | Repo copy updated (9cd39be): `nov11_IdVd` (scale 1.5e18) replaces radFinalEB_IdVd, the 28 V scale 6e17 is named; radMech_damage kept, with its text now giving 7× more traps with the corrected contact |
| Rad-week page https://claude.ai/artifact/5bSeoWJa483VtVGKZuPY31 (`dashboard/rad-week.html`) | hotEb_final, radExp1, radFinalEB: a pre-fix note (history) | Repo copy updated (9cd39be): note added |
| Nov 18 deck https://claude.ai/artifact/5gkYKv6DZjGL7PAuTvZxR6 | Slides "28 V stress" (rad28fit), "Steps" (step_best3), "Checks" (numbers), "Catch" (series_lev04_n6), "Field-scaled strikes" (fieldstrike_H), and the "Since the last deck" table. The 3D slides are class B; the literature, 3D bug, method and next-steps slides are unaffected | No update recorded |
| Strike-count slides https://claude.ai/artifact/JPnVbhvJAwrKyBm2XTFFLs | strikeN figures (A2): pre-fix note | No update recorded |
| Test register https://claude.ai/artifact/QEhm71DSp92bNCYGRHNXTm | Every round (A-H) is pre-fix; rebuild it from the new rounds | Not rebuilt from the fixed-contact rounds. `analysis/testRegister.py` was extended to rounds I-K with the old rounds unchanged (d6fcfbf) |

Related: [[fp-contact-fix]], [[step-search-28v]], [[rad-model]], [[cleanup-plan]].
