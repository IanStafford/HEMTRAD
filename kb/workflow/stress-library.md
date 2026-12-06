---
title: Stress library (saved off-state stress states)
tags: [workflow, radiation, stress]
date: 2026-12-05
source: drivers/radIV.tcl (SaveAtBias, StructIn, StressInfo, CheckFpBox, the stress branch); analysis/radparams.py (LIB, FIXLIB, HOMELIB, FSMESH) and analysis/genRadStudy.py (fxFsMeshStress, fxFsMeshLoad, fxFsMeshResume); sweeps/params_stressLib.txt, params_stressLibResume.txt, params_meshChkStress*.txt, params_fpFix*.txt, params_fxMeshStressM10.txt, params_fxFsMesh*.txt; progress.md 2026-11-14 to 2026-12-05
---
# Stress library

The off-state stress solve (Vg -10 V, drain ramped to 28 V) is the slow part of a radIV post run. On the 93k-point strike mesh it climbs about 0.6-0.7 V/h; the SiN stress of the fixed-box library (fpFixStress 52134552) needed 47.8 h to reach 28 V. A saved state lets many damage variants share one stress: in radStressIO (2026-11-15, a 17 V SiN stress) the load run took 1 h 14 min against 9 h 07 min for the run that saved it, with identical Id-Vd, Vth, gm and peakN. Damage laws: [[damage-model]]. Levers: [[levers]].

## Levers (radIV, all off by default)

| Lever | What it does |
|---|---|
| `stressSave=<file>` | After the stress and the ramp back to rest, `struct outfile` writes the whole structure, plus `<file>.txt` with the stress settings (2026-11-14) |
| `stressSaveEvery` (V) | During the drain ramp, at every multiple of it, compute the stress fields and write the state at bias to `<stressSaveDir>/<stressSavePrefix>_Vd<Vd>.str.gz` plus `<...>.str.txt` (2026-11-15). Vd is printed as `%06.2f`, e.g. `sin_Vg-10_Vd028.00.str.gz`. `stressSavePrefix` "" = `tag`; `stressSaveDir` default "." |
| `stressLoad=<file>` | Build the deck, replace the structure with the file (a `.gz` is unpacked into the working directory first), re-issue the five contacts, start DevPsi/Qfn/Qfp from zero, skip the stress solve, then place damage as usual |
| `stressResume=<file>` | Continue a stress ramp from a state saved at bias: read its Vd from the settings file, restore its DevPsi/Qfn/Qfp, solve at (Vg_stress, that Vd), then ramp on in `stressStep` steps to `Vd_stress`. stressLoad and stressResume together stop with an error |
| `stressOnly 1` | Stop after the stress ramp (no ramp-down, damage or curves). A ramp that stalls first saves its last converged point, so it can be resumed. Ends with `RADIV DONE tag=<tag> (stress only)` |
| `stressStep`, `Vd_stressMin` | 1.0 V drain step (bisected on failure); in a full run a ramp that stops below 12 V is an error |

**Loading rules.**
- The mesh comes from the file. Mesh levers of the loading run (`meshY`, `yCoarse`, `bot2d`) are ignored; the generated load lines still carry the library's meshY.
- The settings file is checked: `Vd_stress`, `Vg_stress` and `deviceDeck` of the loading run must match it. `occSafe` and `meshY` are recorded but not checked.
- A load needs a damage lever (`useTraps`). With `stressSkip 1` the stress-skip branch runs first and zeroes the loaded fields.
- Written for the 2D decks. stressSaveEvery and stressResume were also checked on the 3D deck (2026-11-17: a 2 to 3 V resume matched the uninterrupted ramp; [[3d-plan]]).

**Settings file.** A state saved at bias carries one line: `stress file (at bias) written by tag=… deviceDeck=… Vg_stress=… Vd_stress=<Vd> field_at=<Vd> atBias=1 occSafe=… meshY=… fpBox=fixed|old`. The `stressSave` variant adds `Vd_reached`.

**FP box stamp (2026-11-20).** A saved state carries its own contacts (the `B FP Metal` lines in the .str file), so a state saved before the fix keeps the old FP contact box ([[fp-contact-fix]]). radIV now writes `fpBox=fixed|old` into every settings file. stressLoad and stressResume refuse a state whose box differs from the run's `fpBoxOld`, and a file without the entry counts as old. With the default `fpBoxOld 0` an old state is refused; set `fpBoxOld=1` only to reproduce a pre-fix run. Local smoke test: a fixed-box 1 V state loaded to RADIV DONE; the same load with `fpBoxOld=1` was refused.

**Checks of the machinery.** Local (SiN, 3 V): resuming from the 2 V state gave the same 3 V field (5.322858e5), and loading the 3 V state at bias gave the same peakN and Id-Vd as a normal 3 V run. HPG: radStressIO, above.

## States on HPG

Not in the repo; each library state is about 13.7 MB gzipped. Two places ([[repo-locations]]):
- **`/blue/ee1/ianstafford/stress/`** (`analysis/radparams.LIB`; the fixed-box states under `fpfix/`, `radparams.FIXLIB`). Every library and mesh-check state up to 2026-11-24.
- **`/home/ianstafford/blue/ee1/ianstafford/stress/`** in the HPG home (`analysis/radparams.HOMELIB`, the NFS home, not `/blue`). The ee1 group's `/blue` has been at its 1 TB quota since 2026-11-30 (still full on Dec 3 and Dec 4), so nothing new can be written there. The fsmesh states of 2026-12-03 on are saved here ([[hpg-workflow]]).

| Directory | Contents | Job | FP box |
|---|---|---|---|
| `fpfix/sin_Vg-10/`, `fpfix/hk_Vg-10/` | Both decks, a state every 1 V to 28 V, library mesh, prefix `fpfix_<deck>_Vg-10` | fpFixStress 52134552 (`params_fpFixStress.txt`), done 2026-11-22: SiN reached 28 V after 47.8 h, HighK earlier | fixed |
| `fpfix/meshchk/sin_m5fix/`, `fpfix/meshchk/sin_m2p5/` | SiN, a state every 1 V to 28 V, m5fix and m2p5, prefix `fpfix_sin_<mesh>` | fpFixMesh 52135538 (`params_fpFixMesh.txt`), both reached 28 V (2026-11-22) | fixed |
| `fpfix/meshchk/sin_m10/` | SiN, a state every 1 V to 28 V, m10, prefix `fpfix_sin_m10` | fxMeshStressM10 52357005 (`params_fxMeshStressM10.txt`), 28 V state saved (2026-11-24) | fixed |
| HPG home: `stress/fsmesh/sin_fs5/`, `hk_fs5/`, `sin_fs2p5/` | SiN on fs5 and fs2p5, HighK on fs5 ([[mesh]]), a state every 1 V to 28 V, prefix `fx_<deck>_<mesh>`, fpFixStress levers | fxFsMeshStress 54018785 (`params_fxFsMeshStress.txt`), submitted 2026-12-03: HighK fs5 reached 28 V in 19.2 h; SiN fs5 reached 28 V in 31.7 h (`fx_sin_fs5_Vd028.00`, loaded by fxFsMeshLoad 54018786 tasks 0-5 and, for HighK, 12-13); SiN fs2p5 stopped at Vd 8.0 (states saved to 8 V; SLURM shows COMPLETED). `sin_fs2p5/` gets its 28 V state copied in from a resume folder (next row) before fxFsMeshLoad tasks 6-11 are released | fixed |
| HPG home: `stress/fsmesh/sin_fs2p5a/`, `sin_fs2p5b/` | SiN fs2p5 resumed from `fx_sin_fs2p5_Vd007.00`, prefixes `fx_sin_fs2p5a` / `b` | fxFsMeshResume 54243913 (`params_fxFsMeshResume.txt`), running: a = `dampValue` 0.02 (was 0.05) and `stressStep` 0.5, states to 13 V; b = `stressStep` 0.25 and `retryDepth` 10, states to 19 V (2026-12-05 09:43, about 1.5 h per volt) | fixed |
| `sin_Vg-10/`, `hk_Vg-10/` | SiN and HighK decks, Vg -10 V, a state every 1 V to 84 V, library mesh | stressLib 51459840 (`params_stressLib.txt`). HighK finished in that job; SiN hit the 4-day limit and was resumed from its Vd 60 state (stressLibResume 51998839, `params_stressLibResume.txt`), completed to 84 V | old (pre-fix box) |
| `meshchk/sin_m10/`, `meshchk/sin_m5fix/` | SiN, 28 V, the m10 and m5fix meshes | meshChkStress 51883722 | old (pre-fix box) |
| `meshchk/sin_m2p5/` | SiN, 2.5 nm patches | meshChkStress2p5 52044407, cancelled at Vd 20 after 21.6 h | old, incomplete |

- **Fixed-box library (current).** Every 28 V study since the FP contact fix loads these states ([[fp-contact-fix]]): fpFixScale28 (14 tasks) and fpFixScale28b (4), which set the 28 V scale 6e17 (R_28V 0.4); fxNoCut28 (4); the 262 28 V round remakes of 2026-11-24 (19 studies, 260 completed, 2 cancelled; [[step-search-28v]], [[step-mechanism]]); fxFieldStrike1 52761027 (72); and the field-scaled data pack (job 53609574, Nov 30 - Dec 1), which loaded the library's 28 V states. The remakes load `fpfix_<deck>_Vg-10_Vd028.00` on the library mesh, except fxRadStepE's three 24 V cases (`fpfix_sin_Vg-10_Vd024.00`); fxMeshChkLoad_m10 / m5fix, fxRadStepM / M2 / M3 and four of the five fxRadStepDiag5 tasks load the `fpfix/meshchk/` states. fpFixLoad (19 tasks, the old-scale load set) was never run; fpFixScale28 replaced it.
- **fsmesh states (HPG home).** fxFsMeshLoad 54018786 (14 tasks, `--dependency=afterok:54018785`) loads `<HOMELIB>/fsmesh/<deck>_<mesh>/fx_<deck>_<mesh>_Vd028.00.str.gz`. Its tasks 6-11 (the fs2p5 strike runs) are held (`scontrol hold 54018786_[6-11]`). When one resume variant reaches 28 V, its Vd028 state and `.txt` are copied to `stress/fsmesh/sin_fs2p5/fx_sin_fs2p5_Vd028.00.str.gz` and the tasks are released ([[mesh]]).
- **Old library (pre-fix box; loadable only with `fpBoxOld=1`).** Rounds A-K, rad28strikeL, radStepDiag and one radStepDiag5 task loaded its states (28 V; round E also 24 and 30 V), as did the branch-only radEth1 run (52000451). meshChkLoad_m10 / m5fix, radStepM / M2 and the other radStepDiag5 tasks loaded the old mesh-check states. All of these were remade on the fixed-box states, except round E's three 30 V cases (dropped) and radEth1 (branch-only, never analysed, not rerun). The old-box runs are history.
- **Storage (Dec 4).** Ian's `/blue` share is 13.4 GB, of which stress 5.4 GB: `fpfix/` 2.1 GB (current), the old-box library 2.3 GB and the old `meshchk/` 1.2 GB (both loadable only with `fpBoxOld=1`). Ian approved deleting the old-box library and `meshchk/` on 2026-12-05; they were copied to `~/hpg-archive/2026-12-05/blue_stress/` on the workstation (488 files, 3.4 GB) and deleted from `/blue`, so old-box runs can no longer be reproduced on HPG without copying them back. `/blue/ee1/ianstafford/stress` now holds only `fpfix/` (2.1 GB).
- **Other saved states.** rad28strike tasks 0 and 1 saved their own 28 V states with `stressSave` (`stress_sin28.str`, `stress_hk28.str` in the run's task directories); the other rad28strike tasks loaded them. rad28strike (Nov 15, old box) was superseded by round S and not remade.

**Making or extending a library.** A stress-only line sets `stressOnly=1;stressSaveEvery=1.0;stressSaveDir=<dir>;stressSavePrefix=<prefix>;Vd_stress=28.0;stressStep=1.0;occSafe=1` on top of the rad baseline block, `radState=post`, the mesh (`meshY`, `deviceDeck`) and at least one damage lever. Without a damage lever `useTraps` is 0 and radIV skips the stress branch. The library lines carry the 28 V base-line damage levers (`params_fpFixStress.txt`); they don't change the stress solve, because TrapN stays ~0 until `DamageIn`. `occSafe 1` is needed above Vd ~17.7 V ([[levers]]). While the ee1 `/blue` is at quota, `stressSaveDir` goes under `radparams.HOMELIB` (`params_fxFsMeshStress.txt`). To continue a stalled or timed-out ramp, add `stressResume=<last state>` with the same directory and prefix (`params_stressLibResume.txt`). For a solver-side retry of a stalled ramp, give each variant its own `stressSaveDir` and prefix, so the original states stay untouched (`params_fxFsMeshResume.txt`). A load line sets `stressLoad=<state>` and the matching `Vd_stress`. Submit through `sweeps/radIV.slurm` ([[sweep-pattern]], [[hpg-workflow]]).

## Mesh

- **Library mesh.** `meshY={0.3 0.01 2.6 0.01 0.64 0.005 0.96 0.005 1.44 0.005 1.76 0.005 2.24 0.005 2.56 0.005}` on top of the deck: 10 nm over y 0.3-2.6 µm, with 5 nm patches around the strike sites at 0.8, 1.6 and 2.4. It has 93,080 points (179 x 520), the same for SiN and HighK.
- **True spacing.** From a VTK export of locally built meshes, the library has 520 y lines: 9.5-17.2 nm at y 0.76-0.90 and 5 nm at 1.6 and 2.4. The deck's rightFP line (y 0.725, 20 nm) breaks the 0.64-0.96 patch, so the strike at 0.8 sits on ~15 nm ([[levers]], meshY).
- **Check meshes.** m5fix adds helper lines at 0.72 and 0.73 (5 nm): 554 y lines, a clean 5 nm over 0.64-0.96, identical elsewhere. m10 is 10 nm uniform over 0.3-2.6 with helper lines at 0.715 / 0.735 (~64k points). m2p5 uses 2.5 nm patches with m5fix's helper lines (157k points).
- **fsmesh meshes (2026-12-03, `radparams.FSMESH`).** For the field-scaled strikes at y 0.47-0.65, which sit on the 10 nm part of every mesh above: fs5 = m5fix plus 0.40 / 0.48 / 0.49 at 5 nm (a true 5 nm over y 0.40-2.56; 576 y lines, 95,774 VTK points) and fs2p5 = 2.5 nm over y 0.40-0.70, then 5 nm to 2.56 (641 y lines, 106,931 VTK points). The VTK point counts come from the `struct vtk` export, not from the 179 × y-line grid count used for the library's 93,080 above, so the two are not comparable. Definitions and the true-node check: [[mesh]].
- **print1d caveat.** `print1d` resamples to at most 500 points per direction. Spacings read from cuts are therefore wrong on these meshes, and the rows of `_cuts.txt` / `_vdcuts.txt` are not mesh nodes ([[flooxs-gotchas]]).
- **Cost of a mesh change.** The mesh is part of the state, so a new mesh needs a new stress. Estimates were ~22 h (m10), ~51 h (m5fix) and ~90 h (2.5 nm). In practice the old-box m5fix took about 24 h, and the old-box 157k-point 2.5 nm stress reached Vd 20 in 21.6 h. On the fsmesh meshes HighK fs5 took 19.2 h to 28 V; SiN fs5 took 31.7 h; SiN fs2p5 stalled at 8 V (bisection down to 8.0 -> 8.0039 V failed; peak lateral field 3.1e5 -> 4.1e5 V/cm over 6-8 V), so fxFsMeshResume retries it from the 7 V state with solver-side changes only (table above).
- **Refine before saving.** A strike variant loaded from a stress saved without refinement round the strike differs near the ~2 V drop (399 vs 426 mA/mm at 2.3 V, radStressIO `sin_load_g0.8` against radStrikeN). Save the stress on a mesh already refined at every strike position.

Related: [[levers]], [[damage-model]], [[step-search-28v]], [[fp-contact-fix]], [[flooxs-commands]], [[mesh]], [[drivers]].
