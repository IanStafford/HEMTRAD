---
title: Model caveats
tags: [model, caveat]
date: 2026-12-07
---
# Known model caveats

## Whole model
- **FP contact (fixed 2026-11-20):** until then the FP contact box in every deck also covered the drain half of the T-gate head, so that part of the gate metal sat near the FP potential. During the 28 V stress the head's drain corner was at about −0.5 to −0.6 V instead of −10 V, right where the SiN stress damage concentrates. Every stress state saved before the fix carries the old box and loads only with `fpBoxOld 1`.
  - **Rerun:** the stress library, the mesh-check stresses, the Nov 11 model, the 28 V scale and every strike round after it, on fixed-box states, with the damage scales refitted (Nov 11 model 7e18 → 1.5e18; 28 V 1.5e18 → 6e17) ([[fp-contact-fix]], [[stress-library]], [[fpfix-rerun-list]]).
  - **Not rerun (old box):** the pulsed-IV era at Vg −2 V, placed damage with no stress solve (damage-region maps, Vth and Ron routes), the 3D track runs, and the models superseded before the fix. Pre-irradiation curves moved by at most 1.2% with the fix, so the old-box results without a stress field are expected to change little; that has not been checked (class B in [[fpfix-rerun-list]]).
- **Calibration, per baseline** ([[calibration]]):
  - The Oct 1 fit covers saturation only (Vds 10 V); its low-Vd linear region, where the pulsed-IV collapses occur, is unvalidated; gm above +0.5 V is too low; off-state drain leakage isn't modelled. With the fixed FP contact its rms against the measured HfO2 curve rises from 1.8% to 2.6%; Ian kept the Oct 1 parameters (no refit, 2026-11-24).
  - The rad-device baseline (2026-10-23) fits Id–Vg at Vd 0.1 V and Id–Vd at Vg +1 V, so it covers low Vd, but its peak gm is too high.
- **Passivation thickness:** the deck has 250 nm of HighK beside the T-gate head and 100 nm over it, while the calibration device is described as 100 nm HfO2 (open question, [[device-structure]]).
- **Mesh:** the deck's access region is 20-50 nm laterally (y 0.725 → 3.285), which doesn't resolve narrow traps. Rad-era steps need `meshY` refinement and are mesh-sensitive ([[mesh]]).
- **Not modelled:** self-heating (lattice `Temp` is a constant 300 K); dielectric fixed/interface charge by default (`surfCharge` exists, unset); dynamic surface or dielectric trapping (insulator traps are static, [[insulator-traps]]); gate injection / field-driven capture ([[field-driven-trapping]]); non-local electron heating (Te is local-field; the solved [[energy-balance]] is optional and its thermo term parked).
- **Te parameters:** the local-field Te uses fixed `hotMu` 600 cm²/V·s and `hotVsat` 1.9e7 cm/s whatever `mobModel` or the mob* levers are set to. Transport uses ~1160 cm²/V·s in the 2DEG on the Oct 1 deck, and mumax 2100 / vsat 1.75e7 in the rad baseline ([[mobility-models]]). This is a documented inconsistency, not a change request.
- **Hot-electron fit parameter:** `hotTau` 1e-14 s, used in the late-onset fits and in the rad model, is unphysically small ([[hot-electron-capture]]).

## Pulsed-IV era (Sep–Oct)
- **Numerics:** the runaway is a discontinuous jump; stalled devices are rescued by the [[te-ramp]] (6 still stall); rescued points sit closer to the fill-only steady state than normal points.

## Rad era (since 2026-10-23)
- **Damage laws are phenomenological** ([[damage-model]]):
  - stress damage N = `damPeak`·(E_lat/`damEref`)^4 in the top 50 nm, as acceptors at 0.30 eV; the y ≥ 0.30 µm window that keeps it off the gate edge was a fitting choice with the old contact; on the fixed contact it makes no difference (fxNoCut28, [[fp-contact-fix]]);
  - strikes are Gaussians with hand-set density and position (σ 40 nm for the plain strikes, 30 nm for the field-scaled strikes of fxFieldStrike1 and the data pack);
  - field-scaled strikes multiply by (E/E_ref)^m from the stored stress field;
  - the damage scale `damPeak` absorbs the stress field magnitude. On the fixed contact it is 1.5e18 at the 17.66 V stress of the Nov 11 model and 6e17 at 28 V; with the old contact box it was 7e18 and 1.5e18. The fix changed the two scales by different factors (4.7 at 17.66 V, 2.5 at 28 V).
- **Stress voltage:** without `occSafe` the stress ramp aims for 28 V and keeps the furthest converged point, accepted down to `Vd_stressMin` 12 V. The Nov 11 model was stressed at 17.66 V this way; with the fixed box the same free ramp stops at 17.77 V (SiN) and 17.93 V (HighK), so the fixed-contact refit pins `Vd_stress` at 17.66 V. The reached Vd is printed in the summary ("field taken at Vd=…", [[rad-model]]).
- **Capture is fill-only during each Id–Vd sweep.** Release is crude: `emitRest` frees a fixed fraction of the captured charge at rest before each curve, and `emitFrac` releases a fraction before each capture ([[levers]]).
- **Gate–drain leakage** is a lumped `Rgd` added in post-processing (Id_ext = Id + (Vd − Vg)/Rgd), not a physical path ([[rad-model]]).
- **Strike steps are mesh-sensitive** ([[mesh]], [[step-search-28v]]; fixed contact, 28 V scale 6e17). The stress-only curve has one drop at 1.6-2.0 V on the library, 10 nm, 5 nm and 2.5 nm meshes (397-398 → 261-266 mA/mm). With plain strikes, trap 0.40 eV / 7e18 gives 1 / 2 / 3 drops for 1 / 2 / 3 strikes on 5 nm and 2.5 nm, but 2 / 2 / 3 on 10 nm and 3 / 2 / 3 on the library (where the 2- and 3-strike runs stopped at 3.5 and 5.9 V); trap 0.30 / 8e18 gives 1 / 2 / 3 at 2.5 nm and 2 / 3 / 3 at 5 nm and 10 nm (`analysis/plot_fxMeshSeries.py`, `figures/rad/fpfix/mesh_series_fixed.png`). The field-scaled single-strike cases with two SiN drops (the data-pack model, [[rad-model]]) were checked on fs5, a true 5 nm at their strikes (fxFsMeshStress 54018785, fxFsMeshLoad 54018786; library mesh 10 nm there): the first SiN drop holds, the single-strike second drop does not (the library's 328 → 231 mA/mm at 6.8-8.0 V is gone on fs5), and HighK stays flat. On fs2p5 (2.5 nm, 2026-12-06) the first drop keeps its onset, no second drop of 8 mA/mm or more remains, and the partial 1-strike drop shrinks 131 → 105 → 90 mA/mm from the library mesh to 5 to 2.5 nm.
- **Strike law and deck contrast:** on the fixed contact, plain strikes dense enough to step SiN (from 5e18) also make HighK drop; field-scaled strikes keep HighK flat but give SiN one drop whatever the strike count (two only with one dense strike on the library mesh, a mesh artifact gone on 2.5 nm; [[step-search-28v]]). Neither law gives both a SiN staircase with strike count and a flat HighK.
- **2D full-width strikes:** in 2D each trap blob or strike spans the whole 200 µm gate width, while a real track is about 0.16 µm wide ([[critical-strike]]). With the brick-gradient fix, a full-width rod in a 3D slice (W 0.25 µm) matches 2D within 1.5% up to 6 V (3D/2D Id 0.986-1.002); that check ran with the old FP box (Vg +1, no stress) and was not rerun. Whether one strike can switch a large part of the width is open; the 3D strike sweep tests it ([[3d-strike-sweep]]).
- **3D needs the brick fix:** stock FLOOXS computes wrong gradients on brick meshes. The fix is in a patched copy (`~/flooxs-brickfix`) and in a FANGS pull request (not merged), not in HPG's stock FLOOXS ([[flooxs-builds]], [[3d-plan]]).

Related: [[levers]], [[current-status]].
