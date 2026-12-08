---
title: Model caveats
tags: [model, caveat]
date: 2026-12-08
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
  - the damage scale `damPeak` absorbs the stress field magnitude. On the fixed contact it is 1.5e18 at the 17.66 V stress of the Nov 11 model and 6e17 at 28 V; with the old contact box it was 7e18 and 1.5e18. The fix changed the two scales by different factors (4.7 at 17.66 V, 2.5 at 28 V). Both fixed-contact scales were fitted at the fixed-pass protocol (p 0.025, see the sweep-discretisation caveat below). At the converged protocol 6e17 at 28 V no longer gives a drop. Ian decided on 2026-12-08 that dense strikes carry the SiN collapse (decision A, below).
- **Stress voltage:** without `occSafe` the stress ramp aims for 28 V and keeps the furthest converged point, accepted down to `Vd_stressMin` 12 V. The Nov 11 model was stressed at 17.66 V this way; with the fixed box the same free ramp stops at 17.77 V (SiN) and 17.93 V (HighK), so the fixed-contact refit pins `Vd_stress` at 17.66 V. The reached Vd is printed in the summary ("field taken at Vd=…", [[rad-model]]).
- **The collapse depends on the sweep discretisation (2026-12-07; limit check 2026-12-08; full tables in [[p-convergence]]).** It is set by p = `Vd_step`/`fillIters`, the drain voltage added per fill pass. Every rad-era curve before Dec 7 used p 0.025 (0.1 V steps, 4 passes), now called the fixed-pass protocol. Ian adopted the converged protocol for quoted numbers (Dec 7).
  - **Runs:** vdStep 54545785, pConv 54551690 and convBatch 54566907 on triangles (T, FLOOXS); FANGS r3dPquad 54551704 and r3dBatchQ 54567288 on rectangles (R, FANGS `init_2d=quad`). Lean mesh, Vg +1 V, read to 4 V, p down to 0.00078.
  - **Cases** (all strikes field-scaled): N1 / N2 = one / two 8e17 strikes on band 2e17; B = a dense strike (y 0.60, 3.2e18) on band 2e17; B′ = y 0.485, 1.6e18; the 0.40 eV strike = band 3e17, trap 0.40 eV, an 8e17 strike at y 0.55.
  - **Converges:**
    - the onsets: B, the 0.40 eV strike and N1 are within 0.03 V of their p 0.00078 values from p 0.00625 on. The N2 onset on R and the barely defined onset of the stress-only band's small dip still moved 0.04-0.06 V;
    - the fall size of strike B, the only dense collapse checked to p 0.00078: 92.6 (T) / 91.1 (R) mA/mm, changing 0.2% or less per halving of p.
  - **Does not converge: depths, floors and the current after a fall.**
    - B: depth 2.96 (T) / 4.42 (R) decades at p 0.00078, still falling about 0.3 decades per halving. Id at 4 V is 48.9 / 6.6 mA/mm, +42% / +132% over the last halving.
    - The 0.40 eV strike gives a steep but shallow fall: 83 (T) / 101 (R) mA/mm, depth 0.61 / 1.17 decades. Its floor (27.3 / 7.4 mA/mm) is still rising.
    - At the finest p, depths are upper bounds and floors lower bounds, if the monotone trend continues (inference). Most extrapolated limits drift from one fit to the next, so they are not quoted as values ([[p-convergence]]).
  - **Moderate damage leaves only residual dips, and these are upper bounds:**
    - The 28 V stress-only band 6e17 (the p 0.025 fit): drawdown 128 / 20 / 4.9 / 3.6 mA/mm on T and 164 / 49 / 10 / 8.0 on R at p 0.025 / 0.00625 / 0.0016 / 0.00078. At p 0.00078 the sub-grid rule finds no drop on either. On R this is marginal (8.0 sits at the rule's 8 mA/mm threshold), and the R limit is unconstrained: only "at most 8.0" is supported.
    - The converged SiN curve with this band flattens near 396-402 mA/mm at 2 V and 414-416 at 4 V, about 35% and 54% below pre-irradiation (T, p 0.0016). HfO2 with the same band (library mesh, p 0.025) stays about 7% below pre.
    - One and two strikes: N1 10.9 (T) / 24.2 (R) and N2 13.5 / 31.2 mA/mm at p 0.00078. The N2 runaway is gone at p ≤ 0.0031 (T) and ≤ 0.0016 (R); its dip sits at about 1.56-1.58 V, not 1.2 V.
    - The dips (band, N1, N2) still shrink by 1.3-3.3 (T) and 2.3-7.8 (R) mA/mm per halving.
    - The no-strike and HighK baselines have zero drawdown at every p, so the dips are trap features above the baseline.
  - **Native-grid artifact (corrects the Dec 7 reading):** "none at p 0.0016" for N1 on T and for the stress-only band on R came from the 8 mA/mm hyst rule applied on the native grid, where each 6.25 mV step falls by less than 0.5 mA/mm. On the 0.1 V sub-grid the drops are 12.2 and 8.9 mA/mm. At small p, compare drops by drawdown or on the 0.1 V sub-grid.
  - **Equal p is not enough:** 0.1 V with 16 passes is still deeper than 0.025 V with 4, so the converged limit needs small Vd steps.
  - **Unchanged by p:** HighK and the no-strike curves. HighK also stays flat with B, B′ and the 0.40 eV strike at p 0.0016 on T and R (loss against pre at 4 V 14 / 7 / 8%). With B the loss is a gradual knee; above 4 V is untested.
  - **The stage-1 protocol, p 0.00625 (0.025 V steps):**
    - on R it is adequate for whether the B and 0.40 eV falls exist, their onset and their size;
    - it is not adequate for the floor, the depth or the current after the fall up to 2 V (B depth 5.45 against 4.42 decades at p 0.00078);
    - half-width steps read about 10% small (½(N0+B) gives 37.9 against about 42 mA/mm at fine p).
  - **Recovery after a fall grows as p → 0** (B on T at p 0.00078: Id at 4 V is 53% of the peak), so it is no longer slight. Quote the current after a fall only up to 2 V, marked unconverged. Whether the model's recovery can match the measured slight creep is a physics question for Ian, not a parameter to tune.
  - **What it affects:** every drop depth quoted before Dec 7 and the damage-scale fits, all at the fixed-pass protocol ([[step-search-28v]], [[3d-strike-sweep]]).
    - In the scale scan (T only, p 0.0016) the deep-collapse threshold rose from between 7e17 and 1e18 (p 0.025) to between 1e18 and 1.5e18. Rectangles were not scanned; that check is queued (decision A, below).
    - SiN 1.5e18 (T, p 0.0016) collapses 5.0 decades at 0.57 V, just above the target's onset window. It is already 44-52% below pre before the fall, sinks another 0.9 decades after it, then recovers: not a monotonic creep. Its limit depth is 3.4-4.9 decades (extrapolation).
    - **Decision A (Ian, 2026-12-08 10:13): A1, dense strikes carry the SiN collapse.** The collapse case is band 2e17 + strike B (y 0.60, σ 0.03 µm, base 3.2e18 at 5e5 V/cm, field-scaled).
      - The 28 V stress-only band 6e17 becomes a smooth current loss under the converged protocol.
      - A damage-scale check runs alongside, so a band-only collapse stays open for the paper. Queued: on R (r3dChkQ 54639706, tasks 0-5) SiN 1e18 / 1.25e18 / 1.5e18 and HighK 1.5e18 at p 0.0016, SiN 1.25e18 and 1.5e18 at p 0.00078; on T (convChk 54639674, tasks 0-2) SiN 1.25e18 at p 0.0016, SiN 1.25e18 and 1.5e18 at p 0.00078.
      - Not chosen: A2 (refit the band to 1.5e18 now) and A3 alone (check first, then decide).
- **2D element type (2026-12-07; limit check 2026-12-08; [[p-convergence]]):** every FLOOXS 2D result uses triangles (`init`, T). FANGS 2D on rectangles (`init_2d=quad`, R) equals the 3D slice, so the 3D sweep is read against R (Ian, [[3d-strike-sweep]]). The code is not a confounder: FANGS 2D on triangles equals FLOOXS (r3dG1 54546990).
  - **Current away from the falls agrees within about 1%:** Id at 1 V within 0.2%, and moderate cases at 3-4 V within 0.4-1.3%, with an offset that is stable in p. N2 differs by 5.0% at 2 V, where R's bigger dip has not recovered.
  - **Fall features do not agree.**
    - Onsets agree within 0.02-0.04 V (R earlier), and so does B's fall size (92.6 against 91.1 mA/mm).
    - Every residual dip is about 2.2x larger on R at both of the finest p: band 3.6 against 8.0, N1 10.9 against 24.2, N2 13.5 against 31.2 mA/mm at p 0.00078. The ratio does not shrink with p.
    - B's depth is 2.96 (T) against 4.42 (R) decades at p 0.00078. The gap is 1.46 decades and growing: 0.88 / 1.38 / 1.46 at p 0.00625 / 0.0016 / 0.00078.
    - Floors differ widely: B 0.10 against 0.0034 mA/mm, the 0.40 eV strike 27.3 against 7.4. The current after the fall differs too: B at 4 V 48.9 against 6.6.
    - TeTrap is 8-24% higher on R at 2 V. The first sign, at the fixed-pass protocol, was the one-strike floor: 143 (R) against 180 (T) mA/mm.
  - **At small p the element type is now the larger uncertainty for dips, depths and floors** (inference). The T-R gap, e.g. 1.46 decades in B's depth, exceeds the last per-halving change of 0.34 (T) / 0.26 (R) decades.
  - **So quote depths, floors and dips as a T-R bracket.** At p 0.00078 (depths are upper bounds and floors lower bounds, see above):
    - B: depth 2.96-4.42 decades, floor 0.0034-0.10 mA/mm, Id at 4 V 6.6-48.9 mA/mm;
    - the 0.40 eV strike: depth 0.61-1.17 decades;
    - the N1 dip: 10.9-24.2 mA/mm.
- **Bias and the target comparison (2026-12-08):**
  - Every p-series and batch run is at Vg +1 V. **No run at the converged protocol exists at the target bias, Vgs −2 V**, and the Vg −2 V curve-tracer studies were not rerun on the fixed contact ([[fp-contact-fix]]).
  - The pre-fall current and the hot-electron filling that sets the onset both change with Vg, so neither onset nor depth carries over to Vgs −2 V (inference).
  - **The comparison with the measured target in CLAUDE.md is therefore qualitative.** That B's T-R depth bracket straddles the target's depth is an inference across biases.
  - **A converged Vg −2 V check is decided and queued** (Ian, 2026-12-08, decision C; results pending):
    - SiN B, the 0.40 eV strike and HighK B, at p 0.00625 and 0.0016, on T (convChk 54639674, tasks 3-8) and R (r3dChkQ 54639706, tasks 6-11);
    - references at 0.025 V steps: SiN and HighK pre-irradiation; no-strike SiN 2e17, SiN 3e17 at 0.40 eV and HighK 2e17 (convChk 9-13, r3dChkQ 12-16).
    - Until it is read, the target comparison stays qualitative.
- **Capture is fill-only during each Id–Vd sweep.** Release is crude: `emitRest` frees a fixed fraction of the captured charge at rest before each curve, and `emitFrac` releases a fraction before each capture ([[levers]]).
- **Gate–drain leakage** is a lumped `Rgd` added in post-processing (Id_ext = Id + (Vd − Vg)/Rgd), not a physical path ([[rad-model]]).
- **Strike steps are mesh-sensitive** ([[mesh]], [[step-search-28v]]; fixed contact, 28 V scale 6e17; everything in this paragraph is at the fixed-pass protocol, p 0.025). The stress-only curve has one drop at 1.6-2.0 V on the library, 10 nm, 5 nm and 2.5 nm meshes (397-398 → 261-266 mA/mm). With plain strikes, trap 0.40 eV / 7e18 gives 1 / 2 / 3 drops for 1 / 2 / 3 strikes on 5 nm and 2.5 nm, but 2 / 2 / 3 on 10 nm and 3 / 2 / 3 on the library (where the 2- and 3-strike runs stopped at 3.5 and 5.9 V); trap 0.30 / 8e18 gives 1 / 2 / 3 at 2.5 nm and 2 / 3 / 3 at 5 nm and 10 nm (`analysis/plot_fxMeshSeries.py`, `figures/rad/fpfix/mesh_series_fixed.png`). The field-scaled single-strike cases with two SiN drops (the data-pack model, [[rad-model]]) were checked on fs5, a true 5 nm at their strikes (fxFsMeshStress 54018785, fxFsMeshLoad 54018786; library mesh 10 nm there): the first SiN drop holds, the single-strike second drop does not (the library's 328 → 231 mA/mm at 6.8-8.0 V is gone on fs5), and HighK stays flat. On fs2p5 (2.5 nm, 2026-12-06) the first drop keeps its onset, no second drop of 8 mA/mm or more remains, and the partial 1-strike drop shrinks 131 → 105 → 90 mA/mm from the library mesh to 5 to 2.5 nm.
  - **At the converged protocol (p 0.0016, convBatch 31-32; convBatch 30 is the fs5 p 0.025 reference):**
    - the fs5 currents sit within about 1.5% of the lean mesh (fs5 lower);
    - the dips agree within 0.4 mA/mm: band 6e17 drawdown 5.1 against 4.9, N1 dip 13.0 against 12.6;
    - the late p 0.025 drops at 10-12 V were not checked at small p, because the fs5 p 0.0016 runs stop at 2.5 V.
- **Strike law and deck contrast (fixed-pass protocol, p 0.025):** on the fixed contact, plain strikes dense enough to step SiN (from 5e18) also make HighK drop; field-scaled strikes keep HighK flat but give SiN one drop whatever the strike count (two only with one dense strike on the library mesh, a mesh artifact gone on 2.5 nm; [[step-search-28v]]). Neither law gives both a SiN staircase with strike count and a flat HighK. At the converged protocol the field-scaled one- and two-strike SiN drops shrink to residual dips (checked with band 2e17, the N1 and N2 cases of the 3D sweep), while HighK stays flat even under B, B′ and the 0.40 eV strike (p 0.0016, on T and R; [[p-convergence]]). The plain strikes have no converged-protocol run.
- **2D full-width strikes:** in 2D each trap blob or strike spans the whole 200 µm gate width, while a real track is about 0.16 µm wide ([[critical-strike]]). With the brick-gradient fix, a full-width rod in a 3D slice (W 0.25 µm) matches 2D within 1.5% up to 6 V (3D/2D Id 0.986-1.002); that check ran with the old FP box (Vg +1, no stress) and was not rerun. Whether one strike can switch a large part of the width is open; the 3D strike sweep tests it ([[3d-strike-sweep]]).
- **3D needs the brick fix:** stock FLOOXS computes wrong gradients on brick meshes. The fix is in a patched copy (`~/flooxs-brickfix`) and in a FANGS pull request (not merged), not in HPG's stock FLOOXS ([[flooxs-builds]], [[3d-plan]]).

Related: [[p-convergence]], [[levers]], [[current-status]].
