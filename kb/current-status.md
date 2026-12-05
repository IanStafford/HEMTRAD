---
title: Current status
tags: [status]
date: 2026-12-05
---
# Current status (as of 2026-12-05)

What is running, what is open, and the current answer on each topic, with a link to the note that owns it.

**Repo:** reorganised 2026-10-12 into `model/`, `drivers/`, `sweeps/`, `analysis/`, `data/` ([[repo-locations]]); FLOOXS internals in [[flooxs-overview]]. The repo is public, so measured numbers stay in untracked files. Clean-up ([[cleanup-plan]]): stages 1-4 were done on Nov 20-21, except the deck fold (stage 3d), which was held. The CLI convention and the shared plot style (AN-12, AN-14) are on main since Dec 4 (d6fcfbf, [[analysis-scripts]]). The rest of the code clean-up (branch `cleanup-dec03`, c8e83aa) passed its verification on HPG and was merged into main on 2026-12-05 (45b9c31):
- the deck fold: `model/rfdevice.tcl` takes the lever `passMat` (HighK, the default, or Nitride), and `rfdevice_SiN.tcl` is a thin wrapper that sets `passMat Nitride` (any other value is an error) and sources `rfdevice.tcl` from its own folder; `rfdevice3d.tcl` gets the same named literals and the shared contact proc `HEMT_ContactBias`;
- the shared bias-step retry helper `drivers/biasRetry.tcl` (TryBias, Reach, Ramp), which radIV.tcl and seeIV.tcl source from their own folder; `sweeps/radIV.slurm` copies it into each task folder;
- the damList loop no longer overwrites the model's global `k` (Boltzmann constant); the 2D DamageIn `print1d` cut is in a catch like the other cuts; the archived `trapPlot.tcl` writes into its archive folder.

The code is described in [[drivers]], [[retry-bisection]] and [[levers]]. The HPG main checkout is not pulled to the merged code yet (Now).

**Geometry: every current result uses the fixed FP contact** (2026-11-20, deck lever `fpBoxOld`, default 0). The old box held the drain half of the T-gate head at the FP's 0 V, so during the stress the head's drain edge sat near 0 V instead of −10 V. With the fixed box the damage scales were refit: 1.5e18 instead of 7e18 at the 17.66 V stress, and 6e17 instead of 1.5e18 at 28 V (`R_28V` 0.4, `analysis/radparams.py`). Every current result after the Nov 11 model (the A1 list of [[fpfix-rerun-list]]) was rerun and its figures remade (`figures/rad/fpfix/`, commit 55bbe89). Pre-irradiation curves moved by at most 1.2% (Vth −2.997 → −2.998 V). Results that were not rerun keep their old-box numbers and say so: placed damage with no stress solve, the pulsedIV era, 3D, the superseded explorations (radExp1-3, rad28strike, round E's 30 V rows) and the branch-only radEth1 ([[fp-contact-fix]], [[fpfix-rerun-list]]).

## Now

**On HPG (2026-12-05):**
- **Mesh check of the field-scaled single-strike two-drop SiN cases** (research option 1 of Nov 25, resumed by Ian on Dec 3; [[step-search-28v]]). Their strikes (y 0.47-0.65 µm) sit on the 10 nm part of every earlier mesh, so the check needs new 28 V stresses on two new meshes ([[mesh]]): **fs5** is a true 5 nm over y 0.40-2.56 (576 y lines, 95,774 VTK points); **fs2p5** is 2.5 nm over y 0.40-0.70 and 5 nm on to 2.56 (641 y lines, 106,931 VTK points). VTK point counts are not comparable with the 179 × y-line grid counts such as the library's 93,080.
  - **fs5 result (Dec 5, all 8 fs5 tasks read):** the first SiN drop holds on 5 nm, the single-strike second drop does not (the library's 6.8-8.0 V drop is gone; two ~25 mA/mm drops at 10.1-12.0 V instead; the trap 0.40 case keeps only its first drop). 0, 2 and 3 strikes give the same drops as the library mesh (same count and onset; after the 3-strike drop 149 vs 128 mA/mm). HighK (tasks 12-13, 0 and 1 strike) is flat at 961 mA/mm, within 0.1 mA/mm of the library curves, and stops where the library runs stopped (last points 9.0 and 10.5 V, `IDVD GAVE UP` at Vd 9.1 and 10.6 V). So the field-scaled model gives SiN one robust drop and HighK flat. `figures/rad/fpfix/fsmesh_check.png` (all fs5 curves); details in [[step-search-28v]].
  - **fxFsMeshStress 54018785** (3 tasks, done). HighK fs5 reached 28 V in 19.2 h, SiN fs5 in 31.7 h. SiN fs2p5 stopped at Vd 8.0: every retry failed, and its states are saved to 8 V.
  - **fxFsMeshResume 54243913** (2 tasks, commit 5a7f2ef, Ian approved): solver-side resumes of the SiN fs2p5 stress from its 7 V state, each saving into its own folder. At 09:43 on Dec 5, variant a (dampValue 0.02, stressStep 0.5) had states to 13 V and variant b (stressStep 0.25, retryDepth 10) to 19 V; since 01:00 variant b took about 1.5 h per volt and variant a about 3 h per volt. At that pace variant b needs about 14 h more to reach 28 V.
  - **fxFsMeshLoad 54018786** (14 tasks): the fxFieldStrike1 lines on fs5 and fs2p5. Tasks 0-5 (SiN fs5) and 12-13 (HighK fs5, 3.9 and 4.2 h) are done. Tasks 6-11 (the fs2p5 runs) are held. When a resume variant reaches 28 V, its Vd028 state is copied to `stress/fsmesh/sin_fs2p5/fx_sin_fs2p5_Vd028.00.str.gz` and the tasks are released (`scontrol release 54018786_[6-11]`).
  - States are saved in the HPG home (`/home/ianstafford/blue/ee1/ianstafford/stress/fsmesh/`, `analysis/radparams.HOMELIB`), because the ee1 `/blue` is at quota ([[stress-library]]).
- **The HPG main checkout stays at the pre-merge code until tasks 54018786_6-11 have all started.** A queued or held array task runs the batch script saved at submission, but `sweeps/radIV.slurm` copies the `model/` files and builds `radIV_task.tcl` from `$REPO/drivers/radIV.tcl` when the task starts. Tasks 6-11 were submitted on Dec 3 with the old `radIV.slurm`, which does not copy `biasRetry.tcl`; the merged `radIV.tcl` sources it, so after a pull they would crash at once. General rule: before a `git pull` on HPG, check for queued or held radIV.slurm tasks whose saved batch script predates a change in the files the driver needs.

**Next:** when a resume variant reaches 28 V, copy its Vd028 state and release tasks 6-11; once all six have started, pull the HPG main checkout; then read fs2p5 against fs5 and the library. After that the research moves to 3D: Ian accepted the 2D results on Dec 5 and asked for a 3D strike sweep, planned in [[3d-strike-sweep]] and waiting on his decisions (Open decisions).

**Storage (Dec 4,** [[hpg-workflow]]**):** the ee1 group's `/blue` is at its 1 TB quota (1024 G; Ian's share 13.4 GB), so nothing new can be written there. New run folders and states go to the HPG home, which had 17 of 40 GB used. Deletion candidates were put to Ian (below); nothing has been deleted.

**Done Nov 20 to Dec 5:**
- the FP contact fix and both damage-scale refits;
- the fixed-box library, the mesh stresses and every remake: the Nov 11-based set, the 262 tasks of the 28 V rounds (260 completed, 2 cancelled), fxNoCut28, the strike maps and fields;
- the HfO2 calibration recheck (no refit);
- the contrast analysis and fxFieldStrike1;
- the data pack (Nov 30; revision Dec 1);
- the fixed-contact figure remakes and the step-mechanism re-check (55bbe89);
- the dashboard's repo copy, with day pages to Dec 5 (9cd39be; Dec 5 page 0bf6e17, published as Version 24);
- the fs5 half of the field-scaled mesh check (fxFsMeshLoad 54018786 tasks 0-5 and 12-13, read Dec 5);
- the code clean-up, merged Dec 5 (45b9c31). A pass meant every output file and normalised SLURM log byte-identical (`analysis/cleanupCompare.py`, test sets `sweeps/params_cleanupVerify*.txt`). The Dec 4 baseline on main (54247315 / 54247316 / 54247317: radIV, seeIV, pulsedIV) against the branch (54247318 / 54247319 / 54247320), 2 h limit: seeIV and pulsedIV 32 PASS; radIV tasks 0-2 and 6-9 PASS (task 6 gives up at Vd 2.75 on purpose); tasks 3-5 were cut by the 2 h limit (3 and 5 on both sides, 4 on the branch only; the baseline's task 4 finished in 1 h 54 min), with logs identical up to the cut. Their 6 h rerun on Dec 5 (baseline 54300382 against the branch 54300383) completed in 1.0-1.8 h: 22 PASS 0 FAIL. Task 3's four "UMFPACK ... out of memory" lines each sit inside a failed retry step (caught, restored, bisected), identical on both sides at a peak RSS of 4.0 of 8 GB: the normal 2D retry path, not a RAM limit or a crash.

The results are under Current answers below.

## Open decisions for Ian

- **2D run cost ([[run-cost]], 2026-12-05).** Ian asked to speed up the 2D runs before the 3D work. Since the under-an-hour era (36k-point mesh), the time per Newton iteration rose 2.4-3.6× (88-103k points) and the iterations per task 1.6× (120 Vd points).
  - **Where the time goes now:** FillStep is 61-69% of a SiN run. Failed attempts that run to `iterLimit` 300 are 70-77% of a HighK run, and 44% of fxFieldStrike1's 311 h. Rome nodes take 1.8× as long as Milan.
  - **Tests C1-C6, run on Dec 5 (Milan, jobs 54341304-54341309):**
    - C1 passes: `loadIterLimit` 50 with `retryDepth` 3 gives byte-identical HighK curves in 1.1-1.4 h against 3.9-4.2 h.
    - C2 is not worth it: 4 CPUs give 1.32×.
    - C3 passes with a known offset: the lean mesh (22,080 nodes) keeps every drop and runs a SiN load in 10-15 min against 1.6-2.7 h and a 28 V stress in 0.5-0.9 h against 19-32 h. It reads 1.6% high before the drops.
    - C4 passes: the adaptive stress step (`stressAdapt` 1) gives the same fields within 1e-5 in 18-36% less time.
    - C5 fails: `fillIters` 3 changes the capture after the collapse (SiN N1 drop 20% deeper).
    - C6 fails its aim: `updateLimit` 2e-3 leaves the HighK stop at 10.6 V. The two-cycle settles just above any limit, so the stop is not a tolerance problem; the likely cause is the kink in the fill-only max.
  - **Decisions for Ian:** adopt C1, C4 and Milan for new studies; where to use the lean mesh (screening and the 3D reference, or everywhere); whether to test the 7.5 µm-buffer variant to remove the 1.6% offset. Vd_max 6 for screening and 12 for final runs was decided on Dec 5.
- **The 3D strike sweep plan ([[3d-strike-sweep]], 2026-12-05).** Ian accepted the 2D results on Dec 5 (SiN one drop, HighK flat, no staircase in 2D) and asked for a 3D sweep of strike location, depth and partial width, including several half-width strikes. The plan is written and waiting on his decisions:
  - FANGS on HPG for the 3D runs, through the HEMTRAD-FANGS agent, with a port-up of the accepted model;
  - the new strike entry and state checks in HEMTRAD (C1-C3);
  - the 2D 28 V stress copied onto every z plane;
  - 5 nm in y at the strikes;
  - Vd 0-4 V;
  - stage 1 as listed;
  - the sbatch batches;
  - HPG home space.
- **The unbiased device's irradiation bias.** Ian recalls the gate at −10 V with no drain bias. The local data files hold no record of it, so it is unconfirmed. fxStrikeField28 used Vg −10 / Vd 0 for its control. In the model that bias leaves essentially no stress damage: the head-edge field is 7.8e3 V/cm on SiN, against 8.8e5 V/cm biased ([[see-plan]]).
- **SiN stress at the R35 bias.** The strike transients seeGen1 and seeGen2 use the slide-legend gate bias for R35; the rad model still stresses both decks at Vg −10. Rerun the SiN stress at the R35 bias? Open since Oct 29 ([[see-plan]]).
- **The unpushed branch `explore/dam-threshold`** (radEth1, job 52000451, Nov 19). It holds a threshold damage law (`damEth`, `damN0`) in 3 commits that exist only in the workstation clone `~/HEMTRAD-threshold`. The run used the old box and was never analysed. It is recorded in `sweeps/README.md` ("The radEth1 run"). The Nov 20 audit in [[cleanup-plan]] lists it as untraced; the trace is that `sweeps/README.md` entry. What to do with the branch is Ian's call.
- **HPG storage deletions** (put to Ian on Dec 4; [[hpg-workflow]], [[stress-library]]):
  - in the HPG home: four FLOOXS core files (5.0 GB; three in `HEMTRAD-wt/rad-model/results/20261102_seeSmoke3`, one in `sensitivityAnalysis`), the old worktrees `HEMTRAD-wt` (4.4 GB) and `sensitivityAnalysis` (1.5 GB). `HEMTRAD-wt` also holds the radEth1 run directory and, since Dec 4, the clean-up worktree `HEMTRAD-wt/cleanup` (branch `cleanup-dec03`, merged Dec 5) with its test results.
  - on `/blue`: the old-box stress library (2.3 GB) and the old mesh-check states (1.2 GB), which load only with `fpBoxOld=1`.

## Waiting on

- **A fs2p5 resume variant to reach 28 V.** That releases tasks 6-11.
- **All six of tasks 54018786_6-11 to start.** Then the HPG main checkout is pulled to the merged code (Now).
- **Ian: reset of the laptop clone** after the Nov 19 history purge (`git fetch origin && git reset --hard origin/main`). It is not logged as done.
- **A comprehensive measured dataset** (same-device pre/post). After it: a final summary of what in the rad model is empirical and what is fitted.

## Current answers

**Rad model (pre/post irradiation, HPD vs SiN):**
- **The model** (fixed contact; [[rad-model]], damage laws in [[damage-model]]).
  - **Setup:**
    - stress: off-state at Vg −10 / Vd 28 V (Ian, Nov 12), loaded from the fixed-box stress library;
    - damage: lateral-field E⁴ acceptor damage beyond the gate edge (y ≥ 0.30 µm, top 50 nm) at damPeak 6e17, trap level 0.30 eV;
    - capture: hot electrons, fill-only, with hotEb 1.0 eV;
    - Vth shift: surfCharge −4e11 and 5e17 AlGaN acceptors under the gate.
  - **28 V result:** SiN biased drops once, 398 → 266 mA/mm at 1.6-2.0 V, then creeps back to 428 at 11.9 V. The single drop holds on the library, 10 nm, 5 nm and 2.5 nm meshes. HighK biased stays flat (961 mA/mm at 11.0 V). Scale fit: fpFixScale28 52354341 / 52385669 and fpFixScale28b 52585664 (`figures/rad/fpfix/scale28_fit.png`).
  - **The y ≥ 0.30 cut-off no longer matters:** moving it to y 0.0 changes the stress-only curves by 0.1-0.7 mA/mm rms (fxNoCut28 52605290).
  - **The Nov 11 model (17.66 V stress)** needs damPeak 1.5e18 on the fixed contact. SiN drops 376 → 223 mA/mm at 1.5-2.0 V and reaches 397 at 10 V; HighK is flat, 955 mA/mm at 10 V (fpFixScaleEB1 52223190, `figures/rad/fpfix/nov11_IdVd.png`).
  - **Vth:** the +0.21 V on both decks was found with the old box (round S). No fixed-contact value is recorded.
  - **Not reproduced:** the stress damage alone gives no second SiN step. Onset moving later at higher Vg was not reproduced on the old box and has not been re-checked.
  - **Status:** Ian accepted the qualitative fit (goal closed Oct 27); the model was updated on Nov 11 and Nov 12.
- **The data-pack model** (Ian, Nov 30; the revision with the strike curves was sent Dec 1). It is the model in which HighK stays flat and SiN drops:
  - a weak E⁴ band at damPeak 2e17;
  - plus 1-3 field-scaled strikes (`damGaussF`, 8e17 at 5e5 V/cm × (E/5e5)⁴, σ 30 nm, at y 0.55 / 0.50+0.60 / 0.47+0.56+0.65 µm);
  - trap level 0.30 eV, on the library mesh. This is the fxFieldStrike1 study (52761027).

  All 8 pack curves (6 from job 53609574, 2 run locally) equal the study runs to 0.0000 mA/mm: N1-3 the fxFieldStrike1 curves, N0 fpFixScale28's `fpscale28_<deck>_d2e17`. SiN has 0 / 2 / 1 / 1 drops for 0-3 strikes (939 / 323 / 176 / 325 mA/mm at 12 V); HighK is flat (960). The earlier plain-strike pack (52800059) is kept outside the repo as `plain_strikes_pack` ([[rad-model]], [[step-search-28v]]).
- **Stepped collapse with strikes at the 28 V stress** ([[step-search-28v]]). Ian set the goal on Nov 17: 1-3 strikes on top of the stress damage, with HighK flat. The 262 round remakes on the fixed contact (19 studies, jobs 52610347-52610365, commit c77b59f) are plotted in `figures/rad/fpfix/series_{A..K}.png`, `series_overview.png`, `mesh_series_fixed.png` and others (55bbe89). They give:
  - **Plain strikes step SiN, robust to the mesh.** Trap 0.40 eV / 7e18 strikes (σ 40 nm at y 0.8 / 1.6 / 2.4 µm) give 1 / 2 / 3 drops for 1 / 2 / 3 strikes on 5 nm (m5fix) and 2.5 nm (m2p5). Trap 0.30 / 8e18 gives 1 / 2 / 3 at 2.5 nm and 2 / 3 / 3 at 5 nm. The stress damage alone gives one drop (`figures/rad/fpfix/step_series_fixed.png`).
  - **But HighK drops with the same plain strikes.** No strike density gives SiN extra steps with HighK flat (`figures/rad/fpfix/contrast_density.png`). HighK at 0.40 / 7e18 on m5fix steps 1 / 2 / 3 like SiN (52800059).
  - **Field-scaled strikes keep HighK flat but give SiN one drop** (rounds H-K). On a weak stress band (fxFieldStrike1 52761027, 72 runs, `figures/rad/fpfix/fieldstrike1.png`):
    - HighK is flat in all 36 runs;
    - SiN has one drop in most runs, and two only with a single strike at base 8e17 (band 2e17: 282 → 152 at 1.0-1.3 V and 328 → 231 at 6.8-8.0 V);
    - two or three strikes in y 0.47-0.65 µm act as one pocket.

    The two-drop case ran on the library mesh, which is not refined at its strike (5.5-10 nm over y 0.48-0.63, [[mesh]]). On the fs5 mesh (5 nm at the strike) its second drop does not hold; fs2p5 is running (see Now).
  - So neither strike law gives both a SiN staircase and a flat HighK ([[model-caveats]]).
- **Why the strike curves step** ([[step-mechanism]]).
  - **Pockets in series:** each damaged spot (the stress band at y 0.45-0.72 µm, and each strike) is a partly depleted pocket of the 2DEG. The pockets sit in series and share the drain voltage.
  - **About 0.5 V switches a pocket:** a pocket first switches once about 0.5 V sits across it. ∫|Ey| was 0.46-0.60 V at the 13 first switches with a drop of at least 8 mA/mm on the fixed contact, against 0.46-0.59 V at 14 on the old box; for the stress band alone it was 0.46-0.57 V.
  - **The drop:** the barrier traps over the pocket's drain flank then fill with hot electrons, and Id drops. Switches and drops are not one-to-one.
  - **Fixed-contact reruns:** the vdCuts runs fxRadStepDiag 52610361 and fxRadStepDiag5 52610362 (`figures/rad/fpfix/pocket_threshold_fixed.png`, `pocket_volts_fixed.png`) switch the same pockets in the same order, and the mesh effect on the later steps stays.
  - **Caveat:** FLOOXS `print1d` resamples cuts to 500 points, so spacings read from cuts are unreliable ([[flooxs-gotchas]]).
- **Stress library** ([[stress-library]]).
  - **Fixed-box library:** fpFixStress 52134552, `/blue/ee1/ianstafford/stress/fpfix/`. It holds a state every volt to 28 V at Vg −10 on both decks, on the 93,080-point library mesh; SiN took 47.8 h.
  - **Fixed-box mesh states:** m5fix and m2p5 (fpFixMesh 52135538), m10 (fxMeshStressM10 52357005), and in the HPG home fs5 (both decks, to 28 V) and fs2p5 (SiN, being resumed, see Now).
  - **Old box:** the old-box library (stressLib 51459840, to 84 V) and the old mesh-check states load only with `fpBoxOld=1`. radIV refuses a state whose box differs from the run's.
- **Strike count at the 17 V stress** (fxRadStrikeN 52357003: fixed contact, Nov 11 levers at the refit scale).
  - **SiN:** a strike adds no new step. It moves the one drop later and makes it smaller: 414 → 306 mA/mm at 1.6-2.0 V without strikes, 414 → 346 at 1.9-2.3 V with 3. Id at 10 V is 454-459 mA/mm.
  - **HighK:** no drops. The current at 10 V falls with each strike (956 / 812 / 770 / 744 mA/mm), within 1% of the old box.
  - fxRadStrike2 52357002 and fxRadHV 52357001 read as before the fix ([[rad-model]]).
- **Damage by region** (radMap1 49570571, radMesh 49606872, radFine Nov 5 49735196, radMulti 49735488). These runs use placed damage with no stress solve; they ran on the old box and were not rerun ([[damage-region-map]]).
  - **Vth** moves only under the gate (+0.78 V at 1e18, +1.96 V at 4e18).
  - **Series resistance:** each section adds about the same anywhere (0.1 µm at 1.2e19: about +1.1 Ω·mm per site, additive up to 5).
  - **Current saturates** at a level set by density (558, 346, 229 mA/mm at 4e18, 6e18, 8e18), independent of Vg.
  - **Mesh:** the uniform-site steps of the standard mesh did not survive 10/5 nm. A σ 40 nm Gaussian's first drop converges between 5 and 2.5 nm; its later drops move.
- **Ron candidates** (radRon 49606877; old box, not rerun). Dielectric charge, access acceptors and mobility loss all raise Ron without moving Vth; low-exponent field damage reaches only +9% ([[ron-increase]]).
- **Vth routes** (radVth 49570570; old box, not rerun). Barrier, polarization, AlGaN acceptors and surface charge all reach about +0.2 V; Ron and gm tell them apart. Back-gating works but needs about 1e13 cm⁻² for +0.1 V (radVth3 49614033) ([[rad-model]]).
- **HighK vs SiN with the same hand-placed traps** (Vg +1, Vd to 10 V, job 47062225; old box, not rerun).
  - **Same onsets:** both decks collapse at 1.3 / 1.5 / 1.7 V for traps at y 0.3 / 1.0 / 2.4 µm. Only the post-collapse recovery differs (SiN 20-60× lower at 10 V).
  - **So** the deck difference of the rad model comes from where the stress places the damage, not from the trap model.
  - **Field on the fixed contact:** the 28 V head-edge DC field is 8.8e5 V/cm on SiN and 5.1e5 on HighK (7.0e5 and 3.5e5 with the old box) ([[highk-vs-sin]]).
- **Literature:**
  - nothing at our fluence for Vth or Ron ([[rad-literature]]);
  - no published stepped collapse after heavy ions ([[rad-literature-steps]]);
  - [[rad-literature-paper]] (Nov 24): nobody reports a multi-step, Vd-triggered Id drop after irradiation (a search, not proof). Device or circuit instability (El Fatimy 2010) is the strongest rival, and no circuit-artifact check exists.

**Single-event transient** ([[see-plan]]). Generation-pulse strikes (`seeMethod gen`, `tranSign 1`) at Vd 28 V. The quasi-Fermi injection route was dropped, because FLOOXS's TR-BDF2 first step never converges.
- **seeGen1 49135298** (to 1 ns, old box): drain current ~2 mA/µm. The buffer and the gate barrier both collapse, and the peak field moves to the drain edge.
- **seeGen2 49511531** (old box): the current turns over near 0.7 ns. The run was cancelled at 22.9 h after bad steps at 1.39 / 1.47 ns, so the decay is not followed to the end. No lasting step or gate current yet.
- **Strike maps at Vg −10 / Vd 28 V on the fixed contact** (fxSeeMap28 52357004): the strike transient is unchanged from the old-box seeMap28, in which SiN and HighK are nearly identical and the holes leave through the p-type buffer to the substrate, none to the gate. The spurious gate-FP current of the old box is gone (`figures/see/map28_fix_holeJ.png`).
- **Field during the strike** (fixed contact, `figures/see/strike_field_28V.png`).
  - The strike adds 11% (SiN) and 19% (HighK) to the head-edge field for a few ps, then the plasma screens it away within about 30 ps.
  - The high field moves to the drain end and stays there to 1 ns: 6.8-8.2e5 V/cm at 1 ns on both decks, for strikes at y 0.2, 0.53 and 0.8 alike (fxStrikeField28 52605291, `figures/see/strike_field_bias.png`).
  - So the passivation contrast in the field exists only before the strike.

**Curve-tracer collapse (pulsedIV era, Sep 23 to Oct 23; the original goal, [[project-goal]]).** All of it ran with the old FP box (mostly at Vg −2; the gate-bias and Vg-dependence studies also at −1 and 0) and was not rerun; these are check families in [[fpfix-rerun-list]].
- **Model:** calibrated field mobility ([[calibration]]), local-field hot-electron capture ([[hot-electron-capture]]) and the Te-ramp stall rescue ([[te-ramp]]).
  - **Calibration with the fixed contact:** the HfO2 fit's rms goes from 1.8% to 2.6%; Ian decided on no refit (Nov 24).
  - **Standard since 2026-10-16 (Ian): the local-field model** (`eTemp 0`, the model-file default), to save computation time.
  - **The electron energy balance** (`eTemp 1`; standard Oct 13-16) is an option. It collapses at the measured voltage but costs ~1.9 s per Newton iteration ([[energy-balance]]).
- **With the energy balance** the late set collapses at **0.4–0.7 V** (set by τ). At y = 2.4 µm it gives a 60–4000× drop onto a creeping plateau, close to the measured shape (job 45768739, `figures/eTempStd_IdVd.png`, [[energy-balance]]).
- **Local-field model:** the latest deep collapse is at **3.5 V** (late-onset set at y = 2.4 µm), 177 → 0.0018 mA/mm in one step, then creep ([[late-onset-search]]).
- **Trap position** is the strongest onset lever near the charge threshold; deeper levels or more charge collapse early and uniformly ([[position-maps]]).
- **Lever sensitivity** (job 46462234, one lever at a time around the late set at y 1.0 µm, onset 2.3 V; [[trap-sensitivity]]).
  - `trapLevel`, `hotEb` and `hotTau` set onset and depth (1–2 V, orders of magnitude).
  - `hotMu` and `hotVsat` move the onset 1.4–1.7 V; `trapWidth`, `fillIters` and `fillRelax` move it ≤ 0.6 V.
  - Below a capture threshold (level ≤ 0.25 eV, `hotEb` ≤ 0.75, `hotTau` ≤ 7e-15) the collapse disappears. Sets just above it recover strongly after the drop.
- **The model's collapse is current-driven:** raising Vg moves it earlier ([[gate-bias]]).
- **Measured onset is later at higher Vg** (reported Oct 15). This is opposite to the model, also with the energy balance ([[vg-dependence]]):
  - Access-region traps: 0.3–0.4 V at every Vg at τ 1 ps; 0.7 / 0.7 / 0.6 V at Vg −2 / −1 / 0 for τ 0.1 ps. Gate-edge traps: 0.3–0.4 V at every Vg.
  - A field-driven **virtual gate** (surface trap sheet, Fowler–Nordheim lateral-field capture; branch `explore/field-capture`) gives the measured ordering. It collapses at 0.25 / 0.6 V for Vg −1.75 / −1.5, then jumps to ~3.8 V at −1.25 and ~4.1 V at −1 (job 46106674, `figures/vgOnset_virtGate4.png`).
  - Those late drops move with the Vd step and were step artifacts. With the fill iterated to convergence at each Vd (`fillConv`, jobs 46209709 / 46224198), Vg −2 and −1.5 are off from the first step, and Vg −1 never collapses (380 mA/mm at 4.2 V, the same at 0.1 and 0.05 V steps).

## Parked

- **3D slice (parked 2026-11-18; old FP box, not rerun).**
  - On FLOOXS's brick mesh the depth (x) gradient is wrong, so 3D runs with hot-electron capture or field mobility are invalid on stock FLOOXS.
  - The fix is in a local patched copy only (`~/flooxs-brickfix`; Ian: patch, don't modify the main repo). There a full-width rod matches 2D within 0.2% to 2.75 V.
  - HPG has stock FLOOXS, so 3D runs with traps there need a patched build first.
  - Single cascades, 2D vs 3D: strike probability in [[critical-strike]], the 3D route in [[3d-plan]]. Partial-width 3D is one of the research options above.
- **SEE decay and later effects (parked 2026-11-05).**
  - A seeGen2 rerun needs a maximum time step and over a day per task.
  - SRH (`srhTau`) is needed for times beyond ~1 ns.
  - The lasting leakage step needs a damage term in seeIV ([[see-plan]]).
- **Electron energy balance (parked 2026-10-16).**
  - **Defaults:** since Oct 16 `eTemp 0` is the default and `eTemp 1` is an option (standard Oct 13-16, without the thermoelectric term). When `eTemp 1` is used, `etStats 0` and `etThermo 0` are the defaults (`model/GaN_modelfile_masterD`).
  - **The thermoelectric term:** without it the model works (but inflates Id); with it, it fails at the first step. Three fixes were tried:
    - `negative damp` on ETemp (Oct 12) made it worse (fails at equilibrium);
    - a smaller ETemp damping (`etDamp` 0.5/1 with `etNeg 1`, job 45696870) reproduces the thermo-free result but does not fix the thermo term;
    - the consistent convective flux (`etConv 1`, job 45711842) makes the thermo case fail already at equilibrium.
  - **The eTempDebug "first Newton update" readings are unverified.** `iterLimit` is read once at solver build, so those dumps followed full solves (Ian, Nov 20; [[flooxs-gotchas]]).
  - **Runs are slow:** 1.9 s per Newton iteration and ~200 iterations per post-collapse Vd point. A lower Newton limit does not help (job 45801978: keep `sweepIterLimit 300`), so ETemp sweeps should stop at 1.5–2 V.
  - **Post-collapse Id depends on the step history** (up to ~10×, [[retry-bisection]]).
  - **On hold with it:** the energy-balance fit of trap position and τ to the measured ~1000× at 0.4–0.5 V. Remaining ideas are in [[energy-balance]] and `progress.md` ("PARKED").
- **Curve-tracer next steps (parked since Oct 17; the work moved to the rad model on Oct 23):**
  - a second one-at-a-time lever pass around a baseline nearer the measured onset (e.g. level 0.45 eV or `hotTau` 3e-14), to get ~1000× at 0.4–0.5 V ([[trap-sensitivity]]);
  - keep, drop or rework `fillConv` (Ian's call), and compare onset vs Vg once the measured onset at each Vg arrives ([[vg-dependence]]);
  - field-driven trapping tests proposed but not chosen: off-state pre-stress, Poole–Frenkel capture, field-filled surface traps ([[field-driven-trapping]]);
  - 6 runs still stall near y = 2.0 µm; try a lower `teRampMin` ([[te-ramp]]);
  - the HfO2 calibration covers saturation only (Vds = 10 V): the low-Vd region is unvalidated and gm above +0.5 V is too low ([[calibration]]);
  - the passivation fill fraction is unknown ([[insulator-traps]]), and the access-region mesh is too coarse for narrow traps ([[mesh]]);
  - is a trap blob ~2 µm into the access region physically plausible? ([[static-era-lessons]])

The history is in `progress.md` (the dated log) and in the work-log dashboard (https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd, [[dashboard]]; repo copy to Dec 5 in 0bf6e17). Update this note when a result changes the picture.
