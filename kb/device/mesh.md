---
title: Mesh
tags: [device, numerics, caveat]
date: 2026-12-07
source: model/rfdevice.tcl; ~/flooxs/src/field/PermStore/Tensor.cc (LineExpand), ~/flooxs/src/field/Utils/dvpram.cc; analysis/radparams.py (MESHCHK, M2P5, FSMESH); progress.md 2026-11-19 to 2026-12-06; archive/sweeps/params_meshChk*.txt, sweeps/params_fpFix*.txt, sweeps/params_fx*.txt
---
# Mesh

## Deck lines (`model/rfdevice.tcl`, no `meshY`)

- **Depth (`line x`):** 1 nm from x −0.005 to 0.015 µm (the 5 nm nitride under the gate stem and the 15 nm AlGaN), so the first GaN line is 1 nm below the interface. It grades to 10 nm at x −0.05 and x 0.1, then to 0.25 µm at the buffer bottom (x 7.5). Above the SiN: 10-25 nm through the T-gate head layer, about 50 nm in the FP.
- **Lateral (`line y`), spacing at each deck line:** 50 nm at the mesh edges (−1.25, 3.41, where the S and D contacts sit) and the drain doping edge (3.285); 30 nm at `SourceT` (−0.325); 10 nm at the gate source edge; **5 nm at the gate drain edge** (0.125); 10 nm at `leftFP` (0.285) and `DrainT` (0.485); 20 nm at `rightFP` (0.725).
- So the gate-drain access region grades from 20 nm at y 0.725 to 50 nm at 3.285: about 21 / 30 / 40 nm at y 0.8 / 1.6 / 2.4 (computed with the line rule below).
- `bot2d` and `yCoarse` (2026-11-12, default off) coarsen the buffer depth and the y spacing at the device ends, for 3D comparisons ([[3d-plan]]). Since 2026-12-05 they also define the lean 2D mesh `radparams.C3D` (table below).

## How FLOOXS places lines

Each `line` sets the wanted spacing at that line. Between two neighbouring lines FLOOXS grades the spacing geometrically from one value to the other, with the ratio capped at 1.5 (`dvpram.cc`). Two neighbours with the same spacing give a uniform interval. A line's spacing acts only on the two intervals next to it.

## `meshY` refinement (all decks)

`meshY={y spacing y spacing ...}` in µm adds y lines ([[levers]]). Rules:
- Order doesn't matter; FLOOXS sorts the lines.
- **A deck line inside a patch keeps its own spacing.** `rightFP` (0.725, 20 nm) and `DrainT` (0.485, 10 nm) break any patch around them. Cancel them with helper lines just beside them, for example 0.72 and 0.73 at 5 nm (as m5fix does).
- **A `meshY` line exactly on a deck line** makes zero-area faces and FLOOXS aborts.
- Two patch lines with the same spacing make everything between them uniform. The library's 0.96 and 1.44 lines at 5 nm make y 0.96-1.44 a uniform 5 nm.
- Check a new mesh from its true nodes (`struct vtk=`, read with vtkXMLUnstructuredGridReader). **Don't read spacings from `print1d` cuts:** FLOOXS resamples a cut to at most 500 points per direction by merging the closest pairs (`src/plplot/PlotMesh.cc`). The library (520), m5fix (554), fs5 (576), fs2p5 (641) and m2p5 (947, computed; see the table below) meshes have more than 500 y lines, so a cut shows their fine patches coarser than they are ([[flooxs-gotchas]]).

## Meshes in use

Lines marked * are computed with a Python port of the FLOOXS line rule. The port reproduces the VTK counts of the library (520) and m5fix (554) and the m10 count implied by its job log exactly, but the starred values were not checked against a VTK export.

| Name | `meshY` | y lines | Spacing at the 2DEG | Used by |
|---|---|---|---|---|
| deck | none | 211* | ~21 nm at y 0.8, 30 at 1.6, 40 at 2.4* | pulsedIV era, Oct runs without meshY |
| Nov 11 model | {0.3 0.01 2.0 0.01} | 273* | 10 nm over y 0.3-0.485 and near 2.0; 10-16 nm over y 0.5-0.65 and ~20 nm at y 0.8, because `rightFP` (0.725, 20 nm) sits inside the patch (`DrainT` has the patch's 10 nm)* | radFinal12, radEB1 50411481, fpFixEB1 52134554 |
| library | {0.3 0.01 2.6 0.01 0.64 0.005 0.96 0.005 1.44 0.005 1.76 0.005 2.24 0.005 2.56 0.005} | 520 (VTK) | 9.5-17.2 nm at y 0.76-0.90 (15 nm at 0.8); 5 nm over 0.96-2.56; 5.5-10 nm over the SiN damage core (y 0.48-0.63)*, which only fs5, fs2p5 and the lean mesh refine | the 28 V stress library (old box: stressLib 51459840; fixed box: fpFixStress 52134552) and every strike round loaded from it, including fxFieldStrike1 52761027 and the field-scaled data pack ([[stress-library]]) |
| m10 | {0.3 0.01 0.715 0.01 0.735 0.01 2.6 0.01} | 356 (the job log's 63,724 points = 179 x lines × 356) | 10 nm uniform over y 0.3-2.6 | old box: meshChkStress 51883722, meshChkLoad_m10 51939191, radStepM 52044406 (3 tasks), radStepM2 52072550; fixed box: fxMeshStressM10 52357005, fxMeshChkLoad_m10 52610359, fxRadStepM 52610363 (3 tasks), fxRadStepM2 52610364 |
| m5fix | the library plus 0.72 and 0.73 at 5 nm | 554 (VTK) | a true 5 nm over y 0.64-2.56; identical to the library elsewhere | old box: meshChkStress 51883722, meshChkLoad_m5fix 51939192, radStepM 52044406 (14 tasks); fixed box: fpFixMesh 52135538, fxMeshChkLoad_m5fix 52610360, fxRadStepM 52610363 (14 tasks), fxRadStepDiag5 52610362 (4 tasks), the data-pack check 52800059 (its own stress) |
| m2p5 | m5fix with 2.5 nm patches | 947* | 2.5 nm over y 0.64-2.56 | old-box stress meshChkStress2p5 52044407 cancelled at Vd 20; fixed box: fpFixMesh 52135538 (reached 28 V, 2026-11-22), fxRadStepM3 52610365 (11 tasks) |
| fs5 (2026-12-03) | m5fix plus 0.40, 0.48 and 0.49 at 5 nm | 576 (VTK) | a true 5 nm over y 0.40-2.56; 0.48 and 0.49 cancel DrainT's 10 nm at 0.485 (as 0.72 / 0.73 cancel rightFP) | fxFsMeshStress 54018785 (SiN, HighK; both to 28 V), fxFsMeshLoad 54018786 (tasks 0-5 SiN, 12-13 HighK; all done 2026-12-05) |
| fs2p5 (2026-12-03) | {0.3 0.01 2.6 0.01 0.40 0.0025 0.4825 0.0025 0.4875 0.0025 0.64 0.0025 0.70 0.0025 0.72 0.005 0.73 0.005 0.96 0.005 1.44 0.005 1.76 0.005 2.24 0.005 2.56 0.005} | 641 (VTK) | 2.5 nm over y 0.40-0.70 (helpers 0.4825 / 0.4875 around DrainT), then 5 nm on to 2.56 | fxFsMeshStress 54018785 (SiN; stopped at Vd 8.0), fxFsMeshResume 54243913 (variant b to 28 V on 2026-12-06; variant a to 28 V on 2026-12-07, the same state to Newton tolerance, `analysis/cmpState.py`), fxFsMeshLoad 54018786 (tasks 6-11, done 2026-12-06; 114,739 grid points = 179 × 641) |
| lean, C3D (2026-12-05) | `bot2d=1.5;yCoarse=2.0;meshY={0.42 0.005 0.71 0.005 0.48 0.005 0.49 0.005 0.90 0.01}` (`radparams.C3D`; `C3DB` is the same with the full 7.5 µm buffer) | 239 (22,080 nodes in a local build) | 5 nm over y 0.42-0.71 (0.48 / 0.49 cancel DrainT); 6-9 nm up to 0.725, then rightFP's 20 nm grading back to 10 nm at 0.90; end spacings ×2 | costLeanStress 54341306, costLeanLoad 54341307 (test C3), bufStress 54368306 / bufLoad 54368308 (C3DB), smoothMax 54370115, turinChk 54368310, r35Stress / r35Load, r3dMap 54373873, r3dG1 54379369, and the 2D references of the 3D strike sweep ([[run-cost]], [[3d-strike-sweep]]) |

The radEB2 "5 nm check" of the Nov 11 model (job 50470082, meshY {0.3 0.005 2.0 0.005}) has the same problem as the Nov 11 and library rows: DrainT and rightFP sit inside the patch, so y 0.5-0.65 stays at 10-16 nm and y 0.8 at ~19 nm*. That check refined only the two ends of the patch, not the SiN damage region.

**fs5 and fs2p5** (`analysis/radparams.FSMESH`, commit 992ea67) are the meshes of the mesh check of the field-scaled strikes (research option 1, started 2026-12-03). The fxFieldStrike1 strikes sit at y 0.47-0.65, on the 10 nm part of every earlier mesh (m5fix and m2p5 refine y 0.64-2.56, for the old plain strikes at 0.8 / 1.6 / 2.4), so the check needs new 28 V stresses. Both meshes were built locally and checked from their true nodes (`struct vtk=` export, read with vtkXMLUnstructuredGridReader): 576 and 641 y lines, 95,774 and 106,931 points in the VTK export. Those point counts are VTK points, not the 179 x lines × y lines grid counts that the job logs give (library 93,080, m5fix 99,166, m10 63,724), so they are not comparable with them; the fs5 load logs give 103,104 grid points (179 × 576). Their stress states are in the HPG home ([[stress-library]]).

The library, m10 and m5fix states of the stressLib and meshChkStress jobs have the old FP contact box (deleted from /blue on 2026-12-05; copies in `~/hpg-archive/2026-12-05/blue_stress/` on the workstation). Fixed-box states exist for the library, m10, m5fix, m2p5, fs5 and fs2p5 (SiN, via fxFsMeshResume variant b); every mesh result below that is not marked old box comes from them ([[fp-contact-fix]], [[stress-library]]).

## Convergence status (fixed FP contact, 2026-11-25; fs5 2026-12-05; fs2p5 2026-12-06)

- **Plain-strike steps survive 5 nm and 2.5 nm** (28 V stress damage at scale 6e17; table rule, at least 8 mA/mm). Trap 0.40 eV with 7e18 strikes: 1 / 2 / 3 drops for 1 / 2 / 3 strikes on both m5fix and m2p5. Trap 0.30 eV with 8e18: 1 / 2 / 3 at 2.5 nm and 2 / 3 / 3 at 5 nm. Without strikes, one drop (the stress drop) on every mesh. Figures `figures/rad/fpfix/step_series_fixed.png`, `mesh_series_fixed.png` (every setting × mesh), `mesh_deliverable_fixed.png` and `meshchk_steps_fixed.png` (`analysis/plot_fxStepSeries.py`, `analysis/plot_fxMeshSeries.py`). Per-curve drops and the mechanism: [[step-search-28v]], [[step-mechanism]].
- **Those plain strikes have no deck contrast:** HighK drops with them too ([[step-search-28v]]). The field-scaled strikes that keep HighK flat give SiN two drops only with a single strike at base 8e17 on the library mesh (fxFieldStrike1 52761027). Those cases are what fs5 and fs2p5 check (fxFsMeshLoad 54018786). On fs5 (2026-12-05, all 8 tasks read) the first drop holds and the second does not (the library's 6.8-8.0 V drop is gone; fs5 has two drops of about a quarter of its size at 10.1-12.0 V instead, and whether they are the same drop moved cannot be told from these runs); HighK stays flat at 961 mA/mm, within 0.1 mA/mm of the library curves, up to where the library runs also stopped (9.0 and 10.5 V). **On fs2p5 (2026-12-06, tasks 6-11)** no late fall of 8 mA/mm or more remains (late loss of the 1-strike curve 98 → 55 → 14 mA/mm from the library mesh (5.5-10 nm at the strike) to 5 to 2.5 nm), so the second drop is not mesh-robust and behaves as a discretisation effect (inference: 14 mA/mm of late loss remains at 2.5 nm and is not yet converged). The first drop keeps its onset (same 0.1 V point on all three meshes). Its size converges for near-full collapses (2 strikes 297 / 296 / 296 mA/mm, trap 0.40 103 / 103 / 102) but not for the partial 1-strike drop (131 / 105 / 90). The 28 V stress field (within 0.03%) and the integrated placed damage (within 0.5%; peaks within about 1%) agree on all three meshes, so the mesh dependence comes from solving the collapsed state (inference; [[step-search-28v]]).

- **Lean mesh (C3, 2026-12-05; [[run-cost]]).** Against fs5 the 8 load cases keep their drops in count, onset and size, and read 1.3-1.7% high before the drops; the 7.5 µm buffer (C3DB) does not remove this. **Ian (2026-12-05): the lean mesh is for screening and the 3D reference; fs5 stays the mesh for quoted numbers.**

**Old-box checks (history, superseded by the remakes above).**
- 28 V stress damage alone (scale 1.5e18): the drop at 1.6-2.0 V, 395 → 273-281 mA/mm, agreed within 8 mA/mm on the library, m10 and m5fix meshes.
- Row A (6e18 strikes, trap 0.30 eV) gave 3 / 2 / 1 drops for 1 / 2 / 3 strikes on the library mesh and 2 / 1 / 0 on m5fix. Trap 0.30 eV with 8e18 strikes kept 2 / 3 / 3 drops on the library, m10 and m5fix; its first drop started within 0.1 V across meshes, the later drops moved with the mesh. The old-box 2.5 nm check never ran (meshChkStress2p5 cancelled).

**Placed-damage checks (old box, not rerun).** These place the damage by hand, with no stress solve, which is the part the FP fix changed most ([[fp-contact-fix]]):
- **Hand-placed Gaussian traps** (σ 40 nm, no stress damage): the first drop converges between 5 and 2.5 nm; later drops (7-9 V) move and change size ([[damage-region-map]]).
- **Uniform sharp-edged sites** (radMesh, job 49606872, 2026-11-05): a 0.3 µm, 4e18 site gives steps of 84-157 mA/mm on the deck mesh and under 8 at 10 and 5 nm. The SiN two-step curve of the Nov 5 radFine run (job 49735196) lost its steps at 10 nm. So steps from sharp-edged sites were mesh artifacts ([[damage-region-map]]).
- **Rule of thumb from these checks:** use `meshY` for any sharp-edged site before trusting a step, and 5 nm or finer above about 6e18. It is not sufficient for strikes: row A (6e18) still changed between 10 and 5 nm on the old box, and strikes must sit on the refined part of the mesh (the reason for fs5 / fs2p5). From fs5 / fs2p5: first-drop onsets hold at 5 nm, and so do drop counts at the 8 mA/mm rule below 10 V (the fs5 1-strike curve has two drops of about 25 mA/mm at 10.1-12.0 V that fs2p5 does not have). From 5 to 2.5 nm a partial collapse's depth moves by 5-14% (3 and 1 strikes), and the level after a full collapse by 6.5-12% with 2 strikes (3-12 V) and by up to 22% with the trap 0.40 strike (6-12 V).

## Static and field era (history)

Before `meshY` existed, traps narrower than a few cells in the access region were not resolved, though their total charge was (±15%). The runaway depends on the local field, which a coarse mesh smears (static §10h, `archive/static_mobility/RESULTS.md`). A local check (4e18 / 0.55 eV at the surface, y 1.25 µm, `line y loc=1.25 spac=0.004`) found:
- A 0.1 µm / 45° cone: no effect on the deck mesh, but a ~325× collapse at 0.2 V on the 4 nm mesh. So the static-era cone results in the access region are mesh artifacts.
- A Gaussian with σ 40 nm still collapses, but the onset comes ~0.1 V earlier and the pre-collapse peak roughly halves on the fine mesh.

So access-region Gaussian results of that era are qualitatively robust and quantitatively mesh-sensitive (onset ±0.1 V).

Gotcha: `print1d yv=` exactly on a mesh line at the gate edge (y = −0.125) panics FLOOXS ("WTF in PlotMesh"); offset cuts by ~1 nm ([[flooxs-gotchas]]).

Related: [[device-structure]], [[stress-library]], [[step-search-28v]], [[static-era-lessons]].
