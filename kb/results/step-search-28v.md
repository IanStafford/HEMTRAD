---
title: Stepped collapse at the 28 V stress (fixed-contact remakes, field-scaled strikes, mesh checks)
tags: [results, rad-model, strikes]
date: 2026-12-10
source: progress.md 2026-11-17 to 2026-12-08; commits b8f8497, f770289, 92b11c7, bb531c0, 321ae69, 992ea67, 5a7f2ef, 55bbe89. Converged protocol - vdStep 54545785, pConv 54551690, FANGS r3dPquad 54551704, convBatch 54566907, FANGS r3dBatchQ 54567288 (checked read wf_accb8cb6-87c); Dec 8 checks - convChk 54639674, FANGS r3dChkQ 54639706 (checked read wf_d4a010bb-b7c, progress.md 2026-12-08 14:03-14:04); Ian's D1 / E1 / F1 and convFol 54680029, FANGS r3dFolQ 54680074 (progress.md 14:06-14:08), read by checked reads wf_08f657c3-1f0 and wf_4a96d3d6-497 (progress.md 15:32-15:45); Ian's G1 / H1 / I1 (progress.md 15:48). Fixed contact - fpFixScale28 52354341/52385669, fpFixScale28b 52585664, 28 V remakes 52610347-52610365, fxFieldStrike1 52761027, data pack 52800059 and 53609574, fxFsMeshStress 54018785, fxFsMeshResume 54243913, fxFsMeshLoad 54018786 (fs2p5 read by workflow wf_dc9e3342-36b). Old box - rad28strikeL 51763582, radStepA-K, radStepM 52044406, radStepM2 52072550, meshChkStress 51883722, meshChkLoad 51939191/51939192; test register https://claude.ai/artifact/QEhm71DSp92bNCYGRHNXTm
---
# Stepped SiN collapse at the 28 V stress with ion strikes

Goal set by Ian on 2026-11-17: reproduce stepped Id-Vd curves at the 28 V stress with 1, 2 and 3 strikes, qualitatively like the measured devices or the Nov 11 model, with HighK staying flat. All runs load a 28 V stress state (`stressLoad`, [[levers]], [[stress-library]]) and add Gaussian strikes (`damGauss`, σ 40 nm, at the AlGaN top) to the E⁴ stress damage ([[damage-model]]; trap level 0.30 eV unless stated, hotEb 1.0 eV, occSafe, Vd step 0.1 V, Vg +1 V). Model output only; the measured curves are compared qualitatively ([[rad-model]]).

**Two geometries.** Everything from 2026-11-24 on runs on the fixed FP contact box ([[fp-contact-fix]]) with the 28 V stress damage scale `damPeak` 6e17 (`R_28V` = 0.4 times the old 1.5e18; fpFixScale28b 52585664). The remakes keep the old labels with an `fx_` prefix. The stress scale in a label (p1.5 = 6e17) and the density of a field-scaled strike are the pre-fix values, and the runs used 0.4 times them; plain strike densities are as labelled. The rounds of 2026-11-17 to 11-20 ran on the old box at scale 1.5e18; they are kept below as history ("Old FP box"), each with its fixed-contact remake.

## Current answer (2026-12-08, fixed contact)

- **Converged-protocol check (2026-12-07/08; full tables in [[p-convergence]], see also [[model-caveats]]).** Every result below was computed at p = Vd_step / fillIters = 0.025 V per fill pass (0.1 V steps, 4 passes), and the drops depend on p. Ian adopted the converged protocol for quoted numbers on Dec 7.
  - Terms: T = triangles (FLOOXS), R = rectangles (FANGS init_2d=quad, equal to the 3D slice). Lean mesh, Vg +1 V. Drops are compared by drawdown, the largest fall from the running maximum.
  - Strikes: N1 / N2 are the field-scaled one- and two-strike lines (8e17 on the band 2e17). B is one dense strike at y 0.60 µm, 3.2e18; B′ is one at y 0.485 µm, 1.6e18 ([[3d-strike-sweep]]). The 0.40 eV strike is N1 at trap 0.40 eV on the band 3e17.
  - **Limit check at p 0.00078 (convBatch 54566907 and r3dBatchQ 54567288, tasks 0-4):**
    - The stress-only band 6e17 drop is gone: drawdown 3.6 (T) / 8.0 (R) mA/mm, and the sub-grid rule finds no drop on either. On R the 8.0 sits at the rule's 8 mA/mm threshold, and its limit is only known to be at most 8.0.
    - N1 and N2 are residual dips of 10.9 / 24.2 and 13.5 / 31.2 mA/mm (T / R). They are still shrinking, so these are upper bounds.
    - B's fall is converged (92.6 / 91.1 mA/mm, onset 0.397 / 0.378 V). Its depth is not: 2.96 / 4.42 decades are upper bounds, still falling about 0.3 per halving of p.
    - Correction: the Dec 7 readings "none at p 0.0016" for N1 (T) and the stress-only band (R) were artifacts of the native-grid rule. On the 0.1 V sub-grid they are 12.2 and 8.9 mA/mm.
  - **HighK with dense strikes (convBatch 17-19, r3dBatchQ 8-10, p 0.0016):** no drop with B, B′ or the 0.40 eV strike, on T or R. The loss against pre at 4 V is 14 / 7 / 8%; for B it is a gradual knee. Above 4 V is untested.
  - **Damage scale:** with convergence the deep-collapse threshold rose from between 7e17 and 1e18 (p 0.025) to between 1e18 and 1.25e18 at p 0.0016, on T and R (Dec 8 scale check; 28 V damage scale section below). Ian decided on Dec 8 (Decision A, progress.md 10:13): dense strikes carry the SiN collapse (band 2e17 + B). The scale check found a band-only collapse at 1.25e18 at Vg +1 V. Its checks (decision E1; convFol 54680029, r3dFolQ 54680074, p 0.0016, read Dec 8) found HighK 1.25e18 flat at Vg +1 V, but SiN 1.25e18 at Vg −2 V falling at v50 0.737 / 0.701 V (T / R), 0.20-0.24 V after the target window. So Ian closed the band-only route as a collapse model; the paper uses it as support for strikes (decision G1, Dec 8 15:48).
  - **Vg −2 V, the target bias (Decision C; convChk 54639674 tasks 3-13 on T, r3dChkQ 54639706 tasks 6-16 on R; read Dec 8, [[p-convergence]] section 12):**
    - SiN B collapses inside the target's 0.4-0.5 V window on T and R: at p 0.0016, onset 0.450 / 0.4375 V and DD 79.4 / 78.4 mA/mm, both converged (onset within 0.0125 V and DD within 2.4% of p 0.00625).
    - B's depth is 3.97-5.39 decades at p 0.0016 and 3.72-5.25 at p 0.00078 (D1; T-R upper bounds), where the fall is converged (onset 0.4531 / 0.4406 V, T / R). The target drops about 1000× (about 3 decades); the T limit is undetermined (labelled extrapolations about 2.7-3.5 decades), so Ian chose to quote the bracket as is, with element type as the main depth uncertainty (decision H1).
    - After the fall B sags another 0.4-1.0 decades, then recovers 0.8-1.1 decades by 2 V (p 0.0016, T-R, unconverged, growing as p shrinks). That is more than the target's slight creep. The F1 `vdCuts` run (T, p 0.0016) shows the drain lowering an electrostatic barrier over a fixed-charge pocket, with no trap emptying; Ian made the recovery a stated model limitation (decision I1; [[model-caveats]]).
    - The 0.40 eV strike also falls inside the window but only 1.66-2.45 decades deep (p 0.0016, T-R, upper bounds).
    - HighK B has no drop on T or R at either p, so the deck contrast holds at the target bias.
    - Against Vg +1 V (p 0.0016) B falls 0.056 V later and 0.67-0.71 decades deeper, so the Vg +1 V onsets and depths in this note do not carry to the target bias (inference).
    - Not run: the map candidate y 0.55 at 1.6e18 at a finer p. The other candidate, y 0.485 at 2.4e18, falls like B on R at p 0.00625 and 0.0016 (r3dS2q 54968358, read Dec 10), and the R references missing on Dec 8 (B′, B+B′, 0.40 eV no-strike at p 0.0016) ran in the same job.
  - **fs5:** within about 1.5% of lean at small p (mesh-check section below).
  - **Still holds below:**
    - HighK flat, now also with dense strikes, on both element types.
    - The onsets of the surviving falls (B, the 0.40 eV strike), converged within 0.03 V at p ≤ 0.00625.
    - The lean mesh reproduces the library scan at p 0.025.
  - **Holds for the p 0.025 protocol only:** the presence and depth of the stress-only band drop, and of the N1 and N2 drops. The other drop counts and sizes below (plain-strike staircases, data pack, mesh series) were not rerun at small p, except the fs5 spot checks.
- **Plain strikes give a SiN staircase that survives the mesh** (2026-11-25): trap 0.40 eV with 7e18 strikes gives 1 / 2 / 3 drops for 1 / 2 / 3 strikes on both the 5 nm (m5fix) and the 2.5 nm (m2p5) mesh; trap 0.30 eV with 8e18 gives 1 / 2 / 3 at 2.5 nm and 2 / 3 / 3 at 5 nm. Stress damage alone gives one drop. Figure `figures/rad/fpfix/step_series_fixed.png`.
- **But HighK also drops with plain strikes.** No strike density gives SiN extra steps with HighK flat (contrast analysis 2026-11-25, `figures/rad/fpfix/contrast_density.png`). HighK at 0.40 eV / 7e18 on the 5 nm mesh steps like SiN: 1 / 2 / 3 drops for 1 / 2 / 3 strikes, flat without strikes (data-pack check 52800059).
- **Field-scaled strikes give the deck contrast but no staircase** (fxFieldStrike1 52761027): HighK is flat in all 36 runs; SiN has one drop in most runs and two only with a single dense strike (base 8e17). Two or three strikes inside y 0.47-0.65 µm act as one pocket.
- **The data pack uses the field-scaled model** (Ian, 2026-11-30). Its 8 curves (6 from job 53609574, 2 run locally) equal the study runs to 0.0000 mA/mm (N1-3 = fxFieldStrike1, N0 = fpFixScale28; details below): SiN 0 / 2 / 1 / 1 drops for 0-3 strikes, HighK flat.
- **Mesh check of the field-scaled strikes: done (fs5 2026-12-05, fs2p5 2026-12-06).** On fs2p5 (2.5 nm at the strikes) the single-strike second drop is gone (no late fall of 8 mA/mm or more; the late loss shrinks 98 → 55 → 14 mA/mm from the library mesh to 5 to 2.5 nm), and the first drop keeps its onset in every case. Its size converges for near-full collapses (2 strikes, trap 0.40) but not for the partial 1-strike drop (131 → 105 → 90 mA/mm). The 28 V field (within 0.03%) and the integrated placed damage (within 0.5%) agree on all three meshes; damage peaks agree within about 1% and local values within a few percent. Details in the mesh-check section below.
- **Accepted (Ian):** the 2D results on 2026-12-05; on 2026-12-06 the unconverged 1-strike drop depth (131 / 105 / 90 mA/mm on library / fs5 / fs2p5) as is, recorded as at least 14% too deep on 5 nm, with no refinement series, because the onsets and counts are converged. Next step: the 3D strike sweep ([[3d-strike-sweep]]). Its stage 1 was re-targeted after the 2D batch, and Ian approved it as planned on Dec 8 (Decision B, progress.md 10:13). It ran as FANGS 54639707 (S1-1, S1-5) and 54639708 (S1-2 to S1-4) and was read on Dec 9 (checked read wf_d2964947-5d7): at Vg +1 V on rectangles, p 0.00625, a strike over half the width does not fall (B at W 0.25 and 1, the 0.40 eV strike at W 1), and B on one half with B′ on the other (W 1) gives one whole-width fall, not two steps. Stage 2 (54968356, read Dec 10; same conditions, W 1) found that the fall comes back between 50% and 75% coverage, to at most 0.56 decades at 95% (single p) ([[3d-strike-sweep]]).
- **fs5 (2026-12-05, all 8 fs5 tasks):** with the strike on a true 5 nm mesh the first drop holds (same voltage, similar size) but the second does not: the library's 6.8-8.0 V drop is gone, replaced by two drops of about 25 mA/mm at 10.1-12.0 V (trap 0.30), and the trap 0.40 case keeps only its first drop. 0, 2 and 3 strikes give the same drops as the library mesh (same count and onset; after the 3-strike drop 149 vs 128 mA/mm); HighK stays flat (961 mA/mm, within 0.1 mA/mm of the library curves, stopping at the same voltages). So the field-scaled model gives SiN one mesh-robust drop and HighK flat; fs2p5 (2.5 nm, 2026-12-06, bullet above) confirms it. Section below, `figures/rad/fpfix/fsmesh_check.png` (`analysis/plot_fxFsMesh.py`).
- Every old-box round below was remade on the fixed contact, except rad28strike (Nov 15, superseded by round S) and round E's three rows on the 30 V state (vs30).

## Fixed contact (2026-11-24 to 12-04)

### 28 V damage scale (fpFixScale28 52354341 / 52385669, fpFixScale28b 52585664)

At p 0.025, SiN stress-only at 6e17 is the fixed-contact curve closest to the old C_p1.5_N0 (395 → 281 mA/mm at 1.6-2.0 V, 432 at 12 V): 398 → 266 at 1.6-2.0 V, 428 at 11.9 V, rms 11.8. HighK has no drop at any scale from 1e17 to 1.5e18. Figure `figures/rad/fpfix/scale28_fit.png` (`analysis/plot_fxScale28.py`); the scan table is in [[fp-contact-fix]].

- **Converged-protocol scan (convBatch 54566907 tasks 20-29, read 2026-12-08; T = triangles only, lean mesh, p 0.025 and 0.0016, to 4 V; [[p-convergence]]):**
  - **The deep-collapse threshold rose with convergence:** from between 7e17 and 1e18 at p 0.025 to between 1e18 and 1.5e18 at p 0.0016. The Dec 8 scale check (below) narrowed it to between 1e18 and 1.25e18, on T and R.
  - At p 0.0016: 6e17 leaves no drop (drawdown 4.9 mA/mm), 7e17 a gradual 19 mA/mm dip, and 1e18 an abrupt partial fall at 0.94 V (158 mA/mm, 0.62 decades) that recovers ×2.2 by 4 V. By analogy with the 0.40 eV strike, the 1e18 fall size and depth are probably upper bounds (inference).
  - At p 0.0016, **1.5e18** peaks at 103 mA/mm at 0.53 V and falls about 4 decades within about 0.04 V at 0.57 V.
    - It then sinks another 0.9 decades to its floor at 1.09 V, 5.0 decades below the peak.
    - From that floor it recovers 0.41 decades by 2 V (unconverged; quoted only to 2 V, [[p-convergence]] section 10). So this is a further decline and a recovery, not a monotonic slight creep. The floor and the recovery are not converged.
    - At p 0.00078 (Dec 8 scale check) its depth is 4.82 (T) / 5.76 (R) decades, upper bounds; a three-point fit gives a T limit of about 4.4 decades (extrapolation), so it is too deep.
  - Caveats on 1.5e18:
    - its current before the fall is already 44-52% below pre (at 0.25-0.5 V);
    - the fall at 0.57 V sits just above the target window (~0.4-0.5 V in CLAUDE.md), and these runs are at Vg +1 V, not the target's −2 V. At Vg −2 V, B, the 0.40 eV strike, HighK B and SiN band 1.25e18 have been read (Current answer above); band 1.25e18 falls 0.20-0.24 V after the window there (p 0.0016, T-R).
  - HighK at 1e18 / 1.5e18 stays flat, 9 / 11% below pre, and does not depend on p.
  - The lean mesh reproduces the library scan at p 0.025: onsets identical, drawdowns within 3.5 mA/mm.
  - **Decision A (Ian, Dec 8, progress.md 10:13):** dense strikes carry the SiN collapse (band 2e17 + B), and the 6e17 band becomes a smooth current loss. Not chosen: A2 (refit the band to 1.5e18 now) and A3 alone (check first, then decide).
  - **Damage-scale check (run alongside A; read 2026-12-08; Vg +1 V; [[p-convergence]] section 8).** R: r3dChkQ 54639706 tasks 0-5 (SiN 1e18 / 1.25e18 / 1.5e18 and HighK 1.5e18 at p 0.0016; SiN 1.25e18 and 1.5e18 at p 0.00078). T: convChk 54639674 tasks 0-2 (SiN 1.25e18 at p 0.0016; SiN 1.25e18 and 1.5e18 at p 0.00078). Logs clean.
    - The threshold at p 0.0016 lies between 1e18 and 1.25e18 on both T and R. R 1e18 is an abrupt partial fall (1.29 decades, floor 5% of the peak; T 0.62 decades), run at one p only.
    - 1.25e18 collapses fully: DD 143.7 (T) / 143.1 (R) mA/mm at p 0.00078 (≤ 0.6% change per halving), 50% point 0.713 / 0.682 V, 0.28-0.29 V after B's; depth 2.66-3.85 decades (T-R, upper bounds). Its current before the fall is 36.7% below pre at 0.25 V (B 40.0%).
    - 1.5e18 is too deep (above). R is 0.67-1.19 decades deeper and 24-47 mV earlier than T at every SiN scale.
    - HighK 1.5e18 has no drop on R either (T-R within 0.1%). At equal damPeak HighK carries about 9× less peak trap density than SiN (field scaling), so "HighK flat" compares equal damPeak, not equal damage.
    - So a band-only collapse exists at about 1.25e18 at Vg +1 V. Ian first recorded it as the paper's band-only alternative (decision E1, Dec 8 14:06) and had it checked at p 0.0016 (convFol 54680029 rows 1-2, r3dFolQ 54680074; read Dec 8):
      - HighK 1.25e18 at Vg +1 V: no drop on T or R, 10% below HighK pre at 1-4 V. At equal damPeak HighK carries 9.0× less trap density, exactly the field⁴ input, so this follows from the damage law (inference; [[highk-vs-sin]]).
      - SiN 1.25e18 at Vg −2 V: DD 102.6 / 102.1 mA/mm (T / R), v50 0.737 / 0.701 V, only +0.02 V from Vg +1 V, so 0.20-0.24 V after the 0.4-0.5 V window and 0.24-0.26 V after B; depth 3.72-4.83 decades (T-R upper bounds, one p).
      - **Decision G1 (Ian, Dec 8 15:48):** the band-only route is closed as a collapse model and serves the paper as support for strikes. It supersedes E1.

### The 28 V remakes (2026-11-24/25, 262 tasks, jobs 52610347-52610365, commit c77b59f)

19 studies: rounds S and A-K, the mesh checks, the vdCuts diagnostics and the M series, on fixed-box states: the library (fpFixStress 52134552), m10 (fxMeshStressM10 52357005), m5fix and m2p5 (fpFixMesh 52135538). Field-dependent damage ×0.4 (`damPeak`, field-scaled `damGauss`, `damGaussF`); plain strikes unchanged. 260 completed and 2 were cancelled after hours in a Newton loop at the end of flat HighK curves (52610350_9 `fx_C_hk_p1.5_n6e18_N0` at 11.0 V, 52610356_10 `fx_I_hk_y0.5_n3e+17_N1` at 11.5 V); their curves up to there are kept.

Figures, the fixed-contact versions of the old-box figures further down:
- `figures/rad/fpfix/series_{A..K}.png`, `series_overview.png` (drops per curve for every setting, SiN and HighK) and `series_best3.png` (`analysis/plot_fxSeries28.py`);
- `figures/rad/fpfix/strike28_fixed.png` (round S, `analysis/plot_fxStrike28.py`);
- `figures/rad/fpfix/mesh_series_fixed.png`, `mesh_deliverable_fixed.png`, `meshchk_steps_fixed.png` (`analysis/plot_fxMeshSeries.py`);
- `figures/rad/fpfix/fieldscaled_fixed.png`, `fieldscaled_segments_fixed.png` (rounds H and I and the part-width what-if, `analysis/plot_fxFieldScaled.py`);
- `figures/rad/fpfix/step_series_fixed.png` (`analysis/plot_fxStepSeries.py`) and `contrast_density.png` (`analysis/plot_fxContrast.py`);
- the vdCuts reruns are in [[step-mechanism]].

What they show:
- **Plain strikes step SiN much as on the old box.** Row A on the library mesh gives 3 / 2 / 1 drops for 1 / 2 / 3 strikes. Its one-strike curve drops 387 → 276 mA/mm at 1.8-2.2 V, 403 → 337 at 6.2-6.7 V and 388 → 220 at 10.2-11.0 V (old box 388 → 283, 401 → 348, 398 → 222; table rule).
- **HighK drops with dense plain strikes** (`series_overview.png`): C_hk 6e18 2 / 1 / 1 drops, 8e18 3 / 4 / 1. With the stress damage alone HighK has none.
- **Field-scaled strikes (rounds H-K): SiN has one drop for every strike count; HighK is flat** in rounds H-J, and K's hybrid with far 4e18 strikes and the plain 4e18 strikes give HighK 1 / 1 / 0. Round I band b (`fieldscaled_fixed.png`): SiN 288 / 266 / 147 mA/mm at 12 V for 1 / 2 / 3 strikes (429 without), HighK 954-958.
- **Round S, 3e18 strikes (`strike28_fixed.png`):** SiN has one drop per curve at every strike count (413-421 mA/mm at 10 V at stress scale 6e17, 119-130 at 8e17); HighK has none (959 / 784 / 750 / 728 mA/mm at 10 V for 0-3 strikes at 6e17). So 3e18 strikes add no steps, as on the old box.

### Mesh result (2026-11-25): the stepped series survives 5 nm and 2.5 nm

Figure `figures/rad/fpfix/step_series_fixed.png` (`analysis/plot_fxStepSeries.py`). Drops by the table rule (hyst, at least 8 mA/mm), SiN, 0 / 1 / 2 / 3 strikes:

| Setting | Library (9.5-17 nm) | 10 nm | 5 nm (m5fix) | 2.5 nm (m2p5) |
|---|---|---|---|---|
| trap 0.40, 7e18 | 1 / 3 / 2 / 3 (2 and 3 strikes stopped before 12 V) | 1 / 2 / 2 / 3 | **1 / 1 / 2 / 3** | **1 / 1 / 2 / 3** |
| trap 0.30, 8e18 | 1 / 2 / 3 / 2 (3 strikes gave up at 6.6 V) | 1 / 2 / 3 / 3 | 1 / 2 / 3 / 3 | **1 / 1 / 2 / 3** |

(The first number is the stress damage alone, whose single drop is at 1.6-2.0 V for 0.30 eV and 1.0-1.4 V for 0.40 eV.)
- **Trap 0.40 eV with 7e18 strikes gives one drop per strike on both the 5 nm and the 2.5 nm mesh.** At 2.5 nm: 1 strike 173 → 40 at 0.8 V; 2 strikes 170 → 76 at 1.0 V and 119 → 84 at 2.2 V; 3 strikes 168 → 91 at 1.2 V, 163 → 123 at 3.0 V, 163 → 130 at 4.6 V. The current stays low (about 190-225 mA/mm at 12 V, against 277 without strikes).
- **Trap 0.30 eV with 8e18** gives 1 / 2 / 3 at 2.5 nm (262 → 108; 260 → 166 and 215 → 182; 257 → 184, 256 → 229, 261 → 239) but 2 / 3 / 3 at 5 nm. The 5 nm and 2.5 nm curves agree to 6-11 mA/mm rms over 0.2-12 V (3 for no strike), so the first drops are close to converged and the later ones move by a few tenths of a volt and 10-20% in size.

**Every setting on every mesh** (`figures/rad/fpfix/mesh_series_fixed.png`, the fixed-contact version of the old-box table further down; drops for 1 / 2 / 3 strikes, stress alone one drop on every mesh; — not run):

| Setting | Library (9.5-17 nm at y 0.76-0.90) | m10 | m5fix | m2p5 |
|---|---|---|---|---|
| trap 0.30, 8e18 | 2 / 3 / 2 (N3 gave up at 6.6 V) | 2 / 3 / 3 | 2 / 3 / 3 | **1 / 2 / 3** |
| trap 0.40, 7e18 | 3 / 2 / 3 (N2, N3 stopped before 12 V) | 2 / 2 / 3 | **1 / 2 / 3** | **1 / 2 / 3** |
| trap 0.40, 6e18 | 2 / 3 / 3 | 3 / 3 / 4 | 2 / 2 / 2 | 2 / 2 / 1 |
| trap 0.40, 5e18 | 2 / 2 / 2 | — | 1 / 1 / 1 | — |
| trap 0.30, 7e18 | 3 / 3 / 2 (N3 stopped before 12 V) | — | 3 / 2 / 3 | — |
| trap 0.30, 6e18 (row A) | 3 / 2 / 1 | 3 / 3 / 4 | 2 / 1 / 0 | — |

- Trap 0.30 / 8e18, the old box's mesh-robust series (2 / 3 / 3 on library, m10 and m5fix), keeps 2 / 3 / 3 on m10 and m5fix but gives 1 / 2 / 3 at 2.5 nm (its library N3 run gave up at 6.6 V). Trap 0.40 / 7e18 gives 1 / 2 / 3 at both 5 and 2.5 nm.
- Row A again loses its steps with refinement (library 3 / 2 / 1, m5fix 2 / 1 / 0), as on the old box.
- **The six mesh-check cases** (`figures/rad/fpfix/meshchk_steps_fixed.png`, fxMeshChkLoad_m10 52610359 and _m5fix 52610360; drops on library / m10 / m5fix): stress only 1 / 1 / 1; row A one strike 3 / 3 / 2, two strikes 2 / 3 / 1, three strikes 1 / 4 / 0; E_lev0.4_N2 3 / 3 / 2; C_n8e18_N2 3 / 3 / 3. The deliverable rows (trap 0.30 / 8e18 and 0.40 / 7e18) with the pre-irradiation curve and the refit Nov 11 model: `figures/rad/fpfix/mesh_deliverable_fixed.png`.

### Contrast analysis (2026-11-25, no new runs)

- **Density scan, plain strikes, base damage scale (library mesh, `figures/rad/fpfix/contrast_density.png`, `analysis/plot_fxContrast.py`; number of drops / size of the largest, % of the current before it):** trap 0.30 eV, SiN 4e18 1 / 32% (the stress drop alone; N2 not run), 5e18 N1-3 3 / 2 / 2 at 31 / 29 / 27%, 5.5e18 3 / 2 / 2 at 29 / 25 / 21%, 6e18 3 / 2 / 1 at 43 / 21 / 17%. HighK at the same densities: 4e18 1 / 1 / 0 at 3 / 2 / 0%; 5e18 2 / 2 / 1 at 23 / 17 / 9%; 5.5e18 2 / 1 / 1 at 39 / 19 / 17%; 6e18 2 / 1 / 1 at 55 / 32 / 28%. Trap 0.40: SiN has its extra steps from 5e18, and HighK drops 12% at 4e18 and 21-29% at 5e18.
- **So there is no density where SiN has extra steps and HighK is flat.** SiN's extra steps (beyond the stress drop) appear from 5e18, and HighK's first visible drops also appear there (tiny at 4e18). HighK at 0.40 / 6e18 already drops 64 / 62 / 52%, and at 0.40 / 7e18 it steps 1 / 2 / 3 (data-pack check 52800059, below). Tuning the strike density cannot give the contrast; a different strike law (or a passivation-dependent damage) is needed.
- **Contrast:** not recovered with plain strikes. The same plain strikes also make HighK drop (library: 6e18 2 / 1 / 1, 8e18 3 / 4 / 1); field-scaled and hybrid strikes keep HighK flat but give SiN one drop. HighK at 0.40 eV / 7e18 on the 5 nm mesh steps like SiN: 0 / 1 / 2 / 3 drops for 0-3 strikes.
- **Caveats:** 2D, full-width lines of damage, hand-placed at y 0.8 / 1.6 / 2.4; the drop count is a property of this spacing and density; 14 of the first 209 finished remakes (read on Nov 24) gave up before 12 V.

### Field-scaled strikes on a weak stress band (fxFieldStrike1 52761027, 2026-11-25)

Ian chose field-scaled strikes as the route to the contrast (2026-11-25). The earlier field-scaled strikes (rounds H-K) sat in a full-strength stress band, which acts as one wide pocket, so this study weakens the band. Figure `figures/rad/fpfix/fieldstrike1.png` (`analysis/plot_fxFieldStrike1.py`).
- **Setup:** stress band at 2e17 / 3e17 / 4.5e17 (trap 0.30 eV; 3e17 also at 0.40), too weak to drop on its own at 2e17 and 3e17 (fpFixScale28: 939 and 796 mA/mm at 12 V, no drop). On top, 1-3 field-scaled strikes (`damGaussF`, m 4, σ 30 nm, y 0.55 / 0.50+0.60 / 0.47+0.56+0.65 µm) at base density 2e17 / 4e17 / 8e17 at 5e5 V/cm; library mesh with 10 nm at the strikes. All 72 completed; the 25 that gave up before 12 V (at 9.2-11.9 V) are all HighK, flat when they stopped.
- **HighK is flat in all 36 runs:** no drop, no fall of more than 1 mA/mm, 946-961 mA/mm at the last point (its undamaged level).
- **SiN has one drop in most runs** (0.4-2.9 V), whose size grows with band and strike density from 3% to 100%; afterwards the current stays low (3-782 mA/mm at 12 V). With the weakest setting (band 2e17, strikes 2e17) there is no drop, only a lower current (744-782 against 939).
- **Two drops only with a single strike at the highest density:** band 2e17, b 8e17: 282 → 152 at 1.0-1.3 V and 328 → 231 at 6.8-8.0 V; band 3e17: 240 → 48 and a 3% drop at 10.0-10.6 V; trap 0.40 / band 3e17: 31% + 7% (b 4e17) and 100% + 29% at 9.1-10.1 V (b 8e17). Two or three strikes never add drops: inside y 0.47-0.65 µm they act as one pocket.
- So the field-scaled law gives the deck contrast at every setting, but the strike count does not step SiN, as expected from the field argument in round J below (SiN-favoured damage stays in one band near the gate). The success criterion set for this study (SiN with more than one drop, HighK flat) is met only by the single-strike runs at the highest density, on the library mesh, and their second drop does not hold on the 5 nm fs5 mesh and is under 8 mA/mm on the 2.5 nm fs2p5 mesh (mesh check below).

### Data pack (private, outside the repo)

- **Plain-strike check (52800059, 2026-11-25 to 11-28, both decks, 5 nm m5fix mesh, trap 0.40 eV, 7e18 strikes at y 0.8 / 1.6 / 2.4, scale 6e17).** The data pack's own script solved its own 28 V stress at 1 V steps and ran 0-3 strikes. SiN reproduces `fx_M_m5fix_F_lev0.4` (N0, n7e+18 N1-3) to 0.00 mA/mm at all 121 points: 1 / 1 / 2 / 3 drops, 277 / 221 / 199 / 181 mA/mm at 12 V. **HighK, first run at this setting:** no strikes flat (952 at 12 V, no drop); 1 / 2 / 3 strikes give 1 / 2 / 3 drops (163 → 21 at 0.7-1.0 V; 165 → 37 and 125 → 77 at 3.1-3.4 V; 166 → 56, 130 → 94 at 3.1-3.4 V and 132 → 98 at 4.5-4.8 V), 208 / 191 / 169 at 12 V. So with these plain strikes the stress field alone separates the decks (SiN drops, HighK flat), but every strike steps both decks. This pack is kept as `plain_strikes_pack`.
- **Pack as sent (field-scaled, Ian's choice on Nov 30; local + job 53609574, Dec 1).** The pack's `ionStrike.tcl` uses the fxFieldStrike1 model (band 2e17, strikes 8e17 at 5e5 V/cm scaled by (E/5e5)⁴, trap 0.30 eV, library mesh) and loads the library 28 V states. All 8 curves equal the study to 0.0000 mA/mm with the same end points: SiN and HighK N1-3 = `fx_fs1_<deck>_d2e17_b8e17_N<k>`, N0 = `fpscale28_<deck>_d2e17`. SiN 0 / 2 / 1 / 1 drops for 0-3 strikes (939 / 323 / 176 / 325 mA/mm at 12 V); HighK flat for all (960 mA/mm; N0, N1, N2 stop at 9.0, 10.5, 11.5 V, no convergence). The revision with the 8 strike CSVs was sent to Ian on Dec 1.

### Mesh check of the field-scaled strikes (done: fs5 2026-12-05, fs2p5 2026-12-06; fs5 converged-protocol spot check 2026-12-08)

Research option 1 of 2026-11-25, resumed by Ian on 2026-12-03: do the single-strike two-drop SiN cases of fxFieldStrike1 survive refinement? Their strikes (y 0.47-0.65 µm) sit on the 10 nm part of every earlier mesh (m5fix and m2p5 refine y 0.64-2.56, for the plain strikes), so the check needs new 28 V stresses.
- **Meshes** (`analysis/radparams.FSMESH`, commit 992ea67; true nodes read locally with `struct vtk`): **fs5** is m5fix plus lines at y 0.40 / 0.48 / 0.49 µm at 5 nm, a true 5 nm over y 0.40-2.56 (0.48 and 0.49 cancel the 10 nm that the DrainT line at 0.485 sets), 95,774 VTK points. **fs2p5** is 2.5 nm over y 0.40-0.70 and 5 nm on to 2.56, 106,931 VTK points. VTK point counts are not comparable with the grid counts of the job logs (library 93,080 = 179 × 520; [[mesh]]).
- **fxFsMeshStress 54018785** (3 tasks, 8 GB, 4 days; the fpFixStress levers, saved every volt): HighK fs5 reached 28 V in 19.2 h, SiN fs5 in 31.7 h (`RADIV DONE`, 2026-12-04 evening). SiN fs2p5 stopped at Vd 8.0: the retries from 7.25 V on, down to 8.0 → 8.0039 V, all failed, while the peak lateral field rose from 3.1e5 to 4.1e5 V/cm over 6-8 V. radIV ended that stress-only run normally (exit 0, states saved to 8 V), so SLURM shows COMPLETED.
- **fxFsMeshResume 54243913** (2 tasks, 8 GB, 4 days, commit 5a7f2ef; Ian approved): solver-side resumes of the SiN fs2p5 stress from its 7 V state, each saving into its own folder (`sin_fs2p5a`, `sin_fs2p5b`). Both first failed the step after the 7 V re-solve (7.0 → 7.125 V). On 2026-12-05 at 09:43 variant a (dampValue 0.02, stressStep 0.5) had saved states to 13 V and variant b (stressStep 0.25, retryDepth 10) to 19 V (at 01:00 they were at 10 and 13 V): variant b about 1.5 h per volt, variant a about 3 h per volt. **Variant b reached 28 V on 2026-12-06 at 02:06** (COMPLETED in 34.9 h; `RADIV DONE`, no `GAVE UP`, 256 normal `RETRY … failed` bisections); variant a was then at 19 V and keeps running. **Path check (2026-12-06, `analysis/cmpState.py`):** at 21 V the states of variants a and b agree node by node to Newton tolerance (DevPsi within 4.7 µV; in the damage window, AlGaN and GaN at x ≤ 0.05 µm, y ≥ 0.30 µm, Estress within 3.3e-7 relative and (E)⁴ within 1e-7), and the original run's 8 V state matches variant b's 8 V state there within 1.0e-4 (E⁴ within 4e-5; up to 11 mV in Qfn on the source side, outside the window). So the stress path does not change the state the damage is placed from. Variant a reached 28 V on 2026-12-07 (COMPLETED, 2 d 16.9 h); its 28 V state matches b's to Newton tolerance (DevPsi within 0.58 µV; window Estress within 2.8e-7, E⁴ within 2e-7), so the path check passes.
- **fxFsMeshLoad 54018786** (14 tasks, 8 GB, 2 days, `--dependency=afterok:54018785`): the fxFieldStrike1 lines with the state and `meshY` swapped. SiN fs5 and fs2p5: band 2e17 + 8e17 strikes (trap 0.30) N0-N3 and band 3e17 + 8e17 (trap 0.40) N0 / N1; HighK fs5: band 2e17 + 8e17 N0 / N1. N0 is the N1 line without the strike. Tasks 6-11 (the fs2p5 runs) were held until resume variant b reached 28 V; its Vd028 state (and .txt) was copied to `stress/fsmesh/sin_fs2p5/fx_sin_fs2p5_Vd028.00.str.gz` and the tasks released on 2026-12-06 at 02:15; all six COMPLETED by 08:19 (4.1-6.0 h). Tasks 0-5 (SiN fs5) completed on Dec 4-5 (1.6-2.7 h each), tasks 12-13 (HighK fs5) on Dec 5 (3.9 and 4.2 h).
- **fs5 result (2026-12-05; tasks 0-5 and 12-13; `figures/rad/fpfix/fsmesh_check.png` (`analysis/plot_fxFsMesh.py`)).** All six SiN runs reached 12 V with `RADIV DONE`, no RETRY, no GAVE UP, no errors or cores, and each loaded `fx_sin_fs5_Vd028.00` (103,104 grid points = 179 × 576). Drops by the table rule (hyst, 8 mA/mm):
  - Band 2e17 / trap 0.30, 1 strike: first drop 281 → 176 at 1.0-1.4 V (library 282 → 152 at 1.0-1.3 V). The library's second drop (328 → 231 at 6.8-8.0 V) is gone; instead two small drops at 10.1-10.8 V (350 → 326) and 11.5-12.0 V (329 → 304), 304 mA/mm at 12 V (library 323). The count is 3, but the library's 6.8-8.0 V drop is gone and the two late drops are a quarter of its size, so it is not mesh-robust (whether it moved or shrank in place cannot be told; fs2p5 result below).
  - Band 3e17 / trap 0.40, 1 strike: the full drop 103 → 0 at 0.4-0.7 V stays; the library's late drop (69 → 49 at 9.1-10.1 V) is gone; 135 mA/mm at 12 V (library 62).
  - 0, 2 and 3 strikes (trap 0.30) as on the library: no drop (939 mA/mm at 12 V, within 1 mA/mm); one drop 309 → 14 at 1.2-1.7 V (library 312 → 15); one drop 290 → 149 at 1.1-1.5 V (library 291 → 128). Band 3e17 / trap 0.40 without a strike (no library run): no drop, 704 mA/mm at 12 V.
  - HighK, 0 and 1 strike (tasks 12 and 13, `RADIV DONE`): flat, no drop, 961 mA/mm, within 0.1 mA/mm of the library curves at every common point. Both stop where the library runs stopped: last points at 9.0 and 10.5 V, then `IDVD GAVE UP` at Vd 9.1 and 10.6 V (library 961 mA/mm at 9.0 / 10.5 V, the same non-convergence at the end of a flat HighK curve).
  - **Reading (all of fs5 read):** the first drop of the field-scaled model is mesh-robust; the single-strike second drop is not. With fs5 the field-scaled model gives SiN one drop and HighK flat, the contrast without a staircase. fs2p5 (next bullet) settles it: no second drop of 8 mA/mm or more survives at 2.5 nm.
- **fs2p5 result (2026-12-06; tasks 6-11; read by workflow wf_dc9e3342-36b: three analyses, each number recomputed from the files by an independent checker; the scripts were not kept).** All six SiN runs reached 12 V with `RADIV DONE`, no RETRY, no GAVE UP, nothing in stderr but the module-restore line, and no cores, in 4.1-6.0 h each, on 114,739 grid points (179 × 641), loading `fx_sin_fs2p5_Vd028.00` (resume variant b). Same figure, `figures/rad/fpfix/fsmesh_check.png`.
  - **The 28 V state and the placed damage are mesh-converged.** Peak lateral GaN field 8.6905e5 / 8.6879e5 / 8.6893e5 V/cm (library / fs5 / fs2p5, within 0.03%). Field-scaled strike peaks within about 0.5% (N1: 5.913e18 / 5.931e18 / 5.941e18). TrapN integrated along the x 0.016 µm cut over y 0.30-1.00 µm within 0.3% (along x 0.001 within 0.42%; the strike part alone within 0.43%); locally about 2% at N3's strike at y 0.47 and up to about 4% on the steep flank at y 0.45-0.49 (N2), on cuts resampled to 5-10 nm. The no-strike curve matches fs5 within 0.12 mA/mm (939.1 mA/mm at 12 V; library 939.4), consistent with resume b's 28 V state matching a fresh one (the band 3e17 no-strike curve differs by up to 3.6 mA/mm, 0.5%, at 11.9 V; path and mesh are not separated).
  - **Drops (table rule):** 1 strike 280 → 189 at 1.0-1.3 V and no later drop of 8 mA/mm or more (357 mA/mm at 12 V); 2 strikes 306 → 10 at 1.2-1.6 V; 3 strikes 289 → 155 at 1.1-1.5 V; trap 0.40 with 1 strike 103 → 1 at 0.4-0.6 V and nothing after (141 mA/mm at 12 V); trap 0.40 without a strike no drop (707 mA/mm at 12 V).
  - **First drop, onset:** the same 0.1 V grid point on all three meshes in every case; the Vd at mid-drop moves by 0.031 V or less.
  - **First drop, size:** converged where the collapse is nearly full. 2 strikes 296.7 / 295.5 / 295.8 mA/mm (95-97% of the current); trap 0.40 with 1 strike 103.4 / 103.0 / 102.5 (within 0.9%). 3 strikes 163.9 / 141.1 / 133.8 (−14%, then −5%; a Richardson-style extrapolation gives about 130-133). **1 strike 130.7 / 104.6 / 90.1 (−20%, then −14%): not converged**; the extrapolation gives about 72-84 mA/mm (inference: it assumes the asymptotic range, which three meshes cannot check, and both refinement steps also re-solve the stress).
  - **After the first drop:** 1 strike within 2.7% of fs5 at 4-10 V; 3 strikes within about 5% of fs5 at 3-12 V. The level after the 2-strike collapse changes more from 5 to 2.5 nm than from the library to 5 nm: fs2p5 is 6.5-12% below fs5 at 3-12 V (Id at 1.5 V, still inside the drop, 60.0 / 39.8 / 22.9 mA/mm), while the library and fs5 agree within 2.5% at 4-10 V. So the level after a full collapse is not converged. Refinement deepens it with 2 strikes; with the trap 0.40 strike (1 strike, also a full collapse) fs2p5 is 11-17% below fs5 at 3-4 V but 5-22% above it at 6-12 V.
  - **The second drop:** no late fall of 8 mA/mm or more in any fs2p5 curve. The 1-strike curve keeps two small falls, 5.4 mA/mm at 8.9-9.1 V and 6.9 at 11.4-11.7 V (hyst rule), so at a 5 mA/mm threshold it counts 3 drops (fs5 4, library 2). The total late loss (the sum of the negative 0.1 V steps above 2 V) is 98.5 / 55.0 / 14.3 mA/mm for 1 strike (library / fs5 / fs2p5) and 22.3 / 7.1 / 0.5 for trap 0.40 with 1 strike. It shrinks with every refinement but is not yet converged for 1 strike (decrements 43.6, then 40.7). No late step was taken in a retry (0 RETRY in every fs SiN run; of the library late-drop runs, the trap 0.40 one has none and the 1-strike one has its only retry at 1.1-1.2 V, inside its first drop; the CSVs sample every 0.1 V). Whether the library's 6.8-8.0 V drop moved to 10-12 V on fs5 or shrank in place (fs5 also has a 5.8 mA/mm fall at 7.5-7.9 V) cannot be told from these runs.
  - **Caveat, library 1 strike:** its only retry is inside the first drop (UMFPACK out of memory in the fill solve at 1.2 V, bisected through 1.15 V, one extra fill step), so its library → fs5 change mixes mesh and Vd path. The library 3-strike run had no retry and shows the same low level after the drop (127.6 / 149.4 / 155.3 mA/mm at its end), so the mesh alone does this too.
  - **Cause (inference, no run isolates it):** the placed damage changes by under 0.5% when integrated, while the currents during and after the drop move by 4-43% (2 strikes at 1.5 V: 60.0 / 39.8 / 22.9 mA/mm). So the mesh dependence comes from solving the collapsed state (transport and fill-only capture on the mesh), not from the stress field or the damage placed from it. The peak trap Te at the drop onset rises with refinement (1 strike at 1.1 V: 408 / 428 / 474 K), but Te does not predict the sign of the change elsewhere (the current after the drop falls with refinement for 2 strikes and rises for 1 and 3 strikes).
  - **Reading (mesh check done):** the field-scaled model's first SiN drop is mesh-robust in onset and count on the 10, 5 and 2.5 nm meshes, and its size converges where the collapse is nearly full. A partial collapse (1 strike) gets shallower with each refinement (131 → 105 → 90 mA/mm), so its fs5 depth (105 mA/mm) is at least 14% above the 2.5 nm value, and 20-31% above the extrapolated 72-84 mA/mm (inference). The single-strike second drop is not mesh-robust and behaves as a discretisation effect: 97 mA/mm on the library mesh (5.5-10 nm at the strike), two drops of about 25 at 5 nm, none of 8 or more at 2.5 nm (inference: 14 mA/mm of late loss remains at 2.5 nm and is not yet converged). The field-scaled model therefore gives SiN one drop and HighK flat (HighK checked on fs5; no fs2p5 HighK run): the deck contrast without a staircase.
- **fs5 at the converged protocol (convBatch 54566907 tasks 30-32, 2026-12-08; [[p-convergence]]): fs5 agrees with lean within about 1.5%.** The drop sizes above are p 0.025 numbers.
  - Band 6e17, p 0.025: fs5 395.9 → 266.7 mA/mm at 1.60-2.00 V (129.2; lean 128.3, library 131.5), the same onset on all three.
  - Band 6e17, p 0.0016: drawdown 5.1 mA/mm on fs5 against 4.9 on lean. The drop rule finds nothing on either mesh, so the stress-only drop vanishes on fs5 too.
  - N1, p 0.0016: a residual dip of 13.0 mA/mm on fs5 (292.7 → 279.6 at 1.10-1.26 V) against 12.6 on lean, with the same onset.
  - fs5 sits 1.6-3.9 mA/mm below lean on the converged curves. The fs5 p 0.0016 runs stop at 2.5 V, so its late drops at 10-12 V are untested at small p.
- **States** are saved in the HPG home, `/home/ianstafford/blue/ee1/ianstafford/stress/fsmesh/` (`analysis/radparams.HOMELIB`), because the ee1 group's /blue is at its 1 TB quota.
- The load tasks copy `model/` and build their driver from the HPG main checkout when they start, but run the `radIV.slurm` saved at submission (Dec 3), which does not copy `drivers/biasRetry.tcl`. Since the clean-up merge (45b9c31, 2026-12-05) `radIV.tcl` sources that file, so the HPG main checkout stayed at the pre-merge code until tasks 6-11 had all started. They ran on fxFsMeshResume 54243913 variant b's 28 V state (stressStep 0.25, retryDepth 10; the first fs2p5 stress stopped at 8 V), were released on 2026-12-06 at 02:15, and the checkout was pulled to 568500a once all six were running ([[current-status]]).

## Labels

A case label is `<round>_<settings>_N<k>`. The leading letter is the HPG round in which the case first ran, not the series it belongs to. `N<k>` is the number of strikes. Plain strikes go to y 0.8, 1.6 and 2.4 µm in that order (N1: 0.8 only; N2: 0.8 and 1.6; N3: all three); rounds H-J, the field-plate-edge cases `E_fp` and the knock-out cases use the positions in the table, and `B_near` uses 0.5 / 0.8 / 1.1. Short forms in the text keep only the round, a distinguishing setting and N: A_N1 is `A_p1.5e+18_n6e+18_N1`, C_N0 is `C_p1.5_N0`, C_n8e18_N2 is `C_p1.5_n8e18_N2`, E_lev0.4_N2 is `E_lev0.4_n6e18_N2`. A matched 0-3 strike series therefore mixes rounds: **row A** (the Nov 18 deliverable's top row, set key `lev30_n6`) is C_N0, A_N1, B_N2 and A_N3. Series keys such as `lev30_n8` are defined in `SETS` of `analysis/plot_meshSeries.py`; `p15_n6` and `fs_bandb` in `analysis/plot_radStepSeries.py`. Params of the fixed-contact studies are in `sweeps/params_<run>.txt`; those of the old-box rounds (to 2026-11-20) are in `archive/sweeps/params_<run>.txt` (moved 2026-12-07).

**Fixed-contact remakes** put `fx_` in front of the same labels (`fx_A_p1.5e+18_n6e+18_N1`, `fx_m5fix_...`, `fx_M_m2p5_...`, `fx_D_...`, `fx_D5_...`, `fx_sin28_...`). In them the stress scale and any field-scaled strike density are 0.4 times the labelled value (p1.5 = 6e17, `radparams.R_28V`); plain strike densities are as labelled. The table below lists the old-box rounds; the fixed-contact studies are:

| Label | Study, job | Deck | Stress scale | Strikes | Trap level | Mesh |
|---|---|---|---|---|---|---|
| `fpscale28_<deck>_d<scale>` | fpFixScale28 52354341 (HighK) / 52385669 (SiN), fpFixScale28b 52585664 | both | as labelled, 1e17-1.5e18 | none | 0.30 | library |
| `fx_<old label>` | the 19 remake studies, 52610347-52610365 | as the old label | 0.4 × the label | plain as labelled; field-scaled 0.4 × the label | as the label | fixed-box library, m10, m5fix, m2p5 |
| `fx_fs1_<deck>_d<band>_b<base>[_lev0.4]_N<k>` | fxFieldStrike1 52761027 | both | band 2e17 / 3e17 / 4.5e17 | 1-3 field-scaled (`damGaussF`, m 4, σ 30 nm) at y 0.55 / 0.50+0.60 / 0.47+0.56+0.65, base 2e17 / 4e17 / 8e17 at 5e5 V/cm | 0.30; 0.40 with band 3e17 | library |
| `fx_fsm_<deck>_<mesh>_d<band>_b8e17[_lev0.4]_N<k>` | fxFsMeshLoad 54018786 | SiN (fs5, fs2p5), HighK (fs5) | band 2e17; 3e17 with lev0.4 | as `fx_fs1_..._b8e17`; N0 is N1 without the strike | 0.30; 0.40 | fs5, fs2p5 |

Old-box rounds (2026-11-17 to 11-20):

| Label | Round, job | Deck | Scale | Strikes (density at y in µm) | Trap level | Mesh |
|---|---|---|---|---|---|---|
| `sin28_p<P>_N<k>`, `hk28_p<P>_N<k>` | S, rad28strikeL 51763582 | SiN, HighK | 1.5e18, 2e18 | 3e18 at 0.8 / 1.6 / 2.4 | 0.30 | library |
| `C_p1.5_N0` (C_N0) | C, radStepC 51799741 | SiN | 1.5e18 | none | 0.30 | library |
| `A_p1.5e+18_n6e+18_N1` / `_N3`, `B_n6e18_N2` (row A) | A 51784676, B 51799601 | SiN | 1.5e18 | 6e18 | 0.30 | library |
| `A_p1.5e+18_n8e+18_N1` / `_N3`, `C_p1.5_n8e18_N2` (`lev30_n8`) | A, C 51799741 | SiN | 1.5e18 | 8e18 | 0.30 | library |
| `C_p1.5_n7e18_N1-3` (`lev30_n7`) | C 51799741 | SiN | 1.5e18 | 7e18 | 0.30 | library |
| `E_lev0.4_n6e18_N1-3` (`lev40_n6`) | E 51801897 | SiN | 1.5e18 | 6e18 | 0.40 | library |
| `E_fp_n6e18_N1-3` | E 51801897 | SiN | 1.5e18 | 6e18 at y 0.9, then 0.3, then 2.0 (field-plate edges) | 0.30 | library |
| `E_vs24_p2.8e+18_n6e18_N<k>`, `E_vs30_p1.15e+18_n6e18_N<k>` | E 51801897 | SiN | 2.8e18 on the 24 V state, 1.15e18 on the 30 V state | 6e18 | 0.30 | library |
| `F_lev0.4_N0`, `F_lev0.4_n5e+18_N1-3`, `F_lev0.4_n7e+18_N1-3` (`lev40_n5`, `lev40_n7`) | F 51811467 | SiN | 1.5e18 | none, 5e18, 7e18 | 0.40 | library |
| `C_hk_p1.5_n6e18_N0-3`, `C_hk_p1.5_n8e18_N1-3` (C_hk) | C 51799742 | HighK | 1.5e18 | 6e18, 8e18 | 0.30 | library |
| `G_hk_n5e+18_N1-3` (G_hk), `G_hk_lev0.4_n4e+18_N1-3`; `G_` without `hk` is SiN | G 51823696 | HighK, SiN | 1.5e18 | 4-5.5e18 | 0.30, 0.40 | library |
| `D_p1.5_n8e18_ko1`, `_ko2` | D 51801163 | SiN | 1.5e18 | 8e18 at 1.6 / 2.4 (ko1) or 0.8 / 2.4 (ko2) | 0.30 | library |
| `<label>_dv05` | D 51801163, F 51811468, J 51922589 | as the label | as the label | as the label, Vd step 0.05 V | as the label | library |
| `H_<deck>_fm<m>_n<N>_N<k>` | H 51871249 | both | 1.5e18 | N at y 0.5, then 0.35, then 0.65, times (E/E_ref)^m; `nofm` unscaled; `old` at 0.8 / 1.6 / 2.4 | 0.30 | library |
| `I_<deck>_bandb_N<k>` (band b) | I 51878761 | both | 1.5e18 | m 4, base 2e18 / 6e17 / 2e17 at y 0.65 / 0.6 / 0.55 (band a: 3e18 / 1e18 / 3e17) | 0.30 | library |
| `J_<deck>_lev<L>_bandb_N<k>`, `J_<deck>_depth_N<k>` | J 51922589 | both | 1.5e18 | band b at m 4; depth: 6e17 at y 0.55, x 0 / 30 / 60 nm, m 4 | 0.35, 0.40; depth 0.30 | library |
| `K_<deck>_hyb_far<N>_N<k>`, `K_hk_n4e18_N<k>` | K 51939558 | both | 1.5e18 | 2e18 at y 0.65 (`damGaussF`, m 4) plus k plain strikes of N; `K_hk_n4e18`: plain 4e18 only | 0.30 | library |
| `m10_<label>`, `m5fix_<label>` | meshChkLoad_m10 51939191, meshChkLoad_m5fix 51939192 | SiN | as the label | as the label | as the label | m10, m5fix |
| `M_m5fix_<label>`, `M_m10_<label>` | radStepM 52044406, radStepM2 52072550 | SiN | as the label | as the label | as the label | m5fix, m10 |
| `D_<label>` (a diagnostic rerun, not round D), `D5_m5fix_<label>`, `D5_lib_<label>` | radStepDiag 51998840, radStepDiag5b 52018703 (`vdCuts`) | SiN | as the label | as the label | as the label | library, m5fix |

**Meshes** (point counts from the run logs, y lines and spacings from a VTK export of locally built meshes). Fixed-box 28 V stresses: library fpFixStress 52134552 (`/blue/ee1/ianstafford/stress/fpfix/`), m10 fxMeshStressM10 52357005, m5fix and m2p5 fpFixMesh 52135538 (both reached 28 V by Nov 22), fs5 fxFsMeshStress 54018785 (both decks to 28 V), fs2p5 fxFsMeshStress 54018785 (SiN, to 8 V) and fxFsMeshResume 54243913 (variant b to 28 V). The old-box stresses are given per mesh below; m2p5 has none that finished.
- **library:** the 28 V stress library (old box: stressLib 51459840, SiN resumed to 84 V by 51998839), 93,080 points, 520 y lines. Its meshY asks for 10 nm over y 0.3-2.6 µm with 5 nm patches at 0.64-0.96, 1.44-1.76 and 2.24-2.56. The deck's rightFP line (y 0.725) breaks the first patch, so the true spacing is 9.5-17.2 nm (mean 13) at y 0.76-0.90; it is 5 nm at 1.6 and 2.4. The figure titles say "15 nm at y 0.8", from the Nov 18 cut-based audit.
- **m10:** 10 nm uniform over y 0.3-2.6 µm, 63,724 points (old box: meshChkStress 51883722 task 0).
- **m5fix:** the library mesh with a true 5 nm over y 0.64-0.96, identical elsewhere, 99,166 points, 554 y lines (old box: meshChkStress 51883722 task 1; its stress took about 24 h).
- **m2p5:** 2.5 nm patches at all three strike sites, 157k points (local grid check). Only on the fixed contact: the old-box stress (meshChkStress2p5 52044407) reached Vd 20 in 21.6 h and was cancelled on Nov 20, and the old-box radStepM3 was never submitted. The fixed-box stress is fpFixMesh 52135538 (`sweeps/params_fpFixMesh.txt`); its series is fxRadStepM3 52610365 (`fx_M_m2p5_` labels).
- **fs5, fs2p5** (fixed contact only, for the field-scaled strikes): fs5 is a true 5 nm over y 0.40-2.56, 576 y lines (95,774 VTK points); fs2p5 is 2.5 nm over y 0.40-0.70 and 5 nm on to 2.56, 641 y lines (106,931 VTK points) (`analysis/radparams.FSMESH`; section above).

## Old FP box (2026-11-17 to 11-20, pre-fix)

Everything below loaded 28 V stress states saved with the old FP contact box, at stress scale 1.5e18 ([[fp-contact-fix]]). Each round was remade on the fixed contact (section above; figures in `figures/rad/fpfix/`). The old-box figures stay in `figures/rad/step28/` and `figures/rad/strike28/`.

### Mesh-robust series (2026-11-20, radStepM 52044406, radStepM2 52072550)

Fixed-contact version: the "every setting on every mesh" table above (`figures/rad/fpfix/mesh_series_fixed.png`, `mesh_deliverable_fixed.png`).

Full 0-3 strike series of the settings that kept steps at 5 nm, rerun on m5fix and m10. Figures `figures/rad/step28/mesh_deliverable.png` and `mesh_series.png` (every setting × mesh). Reproduce them with:
- `python3 analysis/plot_meshDeliverable.py figures/rad/step28/mesh_deliverable.png lev30_n8 lev40_n7` (this key order made the committed figure);
- `python3 analysis/plot_meshSeries.py` (default output `figures/rad/step28/mesh_series.png`).

The committed figures have three mesh columns. Both scripts now add a fourth, 2.5 nm column (`M_m2p5_` runs), which stays empty for the old box: no old-box 2.5 nm series was run.

The table counts drops of at least 8 mA/mm (`common.drop_values(..., DROP_MIN_TABLE, "hyst")`, used by `plot_meshSeries.py`). The deliverable figure marks only drops of at least 10 mA/mm with an arrow, so a drop of 8-10 mA/mm counts here but has no arrow. Drops for 1 / 2 / 3 strikes:

| Setting | Library (9.5-17.2 nm at y 0.76-0.90) | m10 | m5fix |
|---|---|---|---|
| trap 0.30, 8e18 | 2 / 3 / 3 (N3 gave up at 7.0 V) | 2 / 3 / 3 | 2 / 3 / 3 |
| trap 0.40, 7e18 | 3 / 2 / 2 (N3 gave up at 6.1 V) | 2 / 3 / 3 | **1 / 2 / 3** |
| trap 0.40, 6e18 | 2 / 3 / 3 | 3 / 3 / 4 | 2 / 3 / 3 (later drops 10-12 mA/mm) |
| trap 0.40, 5e18 | 2 / 2 / 2 | — | 1 / 1 / 1 (stress drop only) |
| trap 0.30, 7e18 | 2 / 3 / 4 | — | 3 / 2 / 2 (later drops 8-18 mA/mm) |
| trap 0.30, 6e18 (row A) | 3 / 2 / 1 | 3 / 3 / 3 | 2 / 1 / 0 |

- **Trap 0.30 eV with 8e18 strikes is the mesh-robust stepped series.** Every 1-, 2- and 3-strike curve drops two or three times, 2 / 3 / 3 on all three meshes. The first drop starts at 1.1-1.2 / 1.4 / 1.6-1.7 V for 1 / 2 / 3 strikes, within 0.1 V on every mesh. The second moves with the mesh: for 2 and 3 strikes at 3.3-4.1 V on library and m5fix and 5.8-6.8 V on m10; for 1 strike at 4.5-6.1 / 5.6-7.2 / 8.8-9.1 V (library / m10 / m5fix). HighK with the same strikes collapses (library: one strike 262 → 7 mA/mm near 1 V), so the SiN vs HighK contrast is not part of this result.
- **Trap 0.40 eV with 7e18 gives one drop per strike only on m5fix** (3 strikes at 1.4, 3.3, 5.5 V).
- The 2.5 nm check was done only on the fixed contact, where trap 0.40 / 7e18 gives 1 / 2 / 3 drops at both 5 and 2.5 nm (Mesh result above).

### Mesh check result (2026-11-19): the stress drop converges, the strike steps don't

Fixed-contact version: `figures/rad/fpfix/meshchk_steps_fixed.png` (the six cases in the Mesh result above).

Same six cases on the library mesh, m10 (meshChkLoad_m10 51939191) and m5fix (51939192); figure `figures/rad/step28/meshchk_steps.png` (`analysis/plot_meshChkSteps.py`).
- **Stress only:** 1.6-2.0 V, 395 → 281 / 273 / 279 mA/mm on library / m10 / m5fix. Converged within 8 mA/mm.
- **What the check meshes change** (true nodes, from a VTK export of locally built meshes; 520 / 554 y lines):
  - m5fix is a clean 5 nm over y 0.64-0.96 (library 4.8-19.6 nm there) and identical elsewhere, including 5 nm at 1.6 and 2.4. So it isolates the y 0.8 refinement.
  - m10 is 10 nm uniform: finer at y 0.8, coarser at 1.6 and 2.4.
  - Spacings read from `print1d` cuts are not reliable on these meshes: the cut is resampled to 500 points ([[flooxs-gotchas]]).
- **Row A plain strikes:** from the library mesh to m5fix the drops shrink and fall in number (3 / 2 / 1 → 2 / 1 / 0 for 1 / 2 / 3 strikes). m10 instead gives three smaller drops for every strike count:

| Case | Library | m10 | m5fix |
|---|---|---|---|
| 1 strike | 3 drops (2.0 V 105, 6.3 V 53, 10.5 V 176 mA/mm) | 3 drops (2.0, 4.4, 10.7 V) | 2 drops: y 0.8 at 1.8-2.1 V (20 mA/mm), stress band at 3.1-3.6 V (56 mA/mm, moved from 6.3 V); the 10.5 V drop is gone |
| 2 strikes | 2 drops (2.2, 3.1 V) | 3 drops | one 22 mA/mm drop at 6.3-6.8 V |
| 3 strikes | 1 drop (4.4-4.8 V) | 3 small drops | no drop above 8 mA/mm |

- **Denser or deeper settings keep their steps on m5fix, smaller:** E_lev0.4_N2 drops at 1.4 / 2.4 / 6.3 V; C_n8e18_N2 at 1.4 / 3.3 V plus a dip at 11.4 V.
- **Why the steps move:** see [[step-mechanism]]. The first-switch threshold (~0.5 V across a damaged pocket) agrees within 0.04 V on both meshes. The switched region (22-35 nm) is only ~2 cells on the library mesh at y 0.84, so it holds more voltage there, and the next pocket switches later. Why the 10.5 V second-stage drop is missing on 5 nm is open.
- **Next level:** 2.5 nm at the strike sites, run on the fixed contact only (Mesh result above). The fixed-contact re-check of the mechanism is in [[step-mechanism]].

### Round S (rad28strikeL 51763582, 2026-11-17): 3e18 strikes on the 28 V stress

Fixed-contact remake: fxRad28strikeL 52610347, `figures/rad/fpfix/strike28_fixed.png` (summary in the remakes section above; same reading).

The starting point. SiN and HighK at damage scale 1.5e18 and 2e18, 0-3 strikes of 3e18 at y 0.8 / 1.6 / 2.4 µm, Vd to 10 V. Figures `figures/rad/strike28/strike28_1.5e18.png` and `strike28_2e18.png` (`python3 analysis/plot_rad28strike.py results/20261117_rad28strikeL 2e+18 <out.png>`).
- **SiN has one drop per curve at every strike count.** Scale 1.5e18: the stress drop only, 395 → 281-289 mA/mm at 1.6-2.3 V. Scale 2e18: a collapse, 275-278 → 38-41 mA/mm at 1.1-1.6 V, then a rise to 162-168 at 10 V. Strikes only delay it (onset 1.1 V with no strike, 1.3 V with three).
- **HighK never drops:** 954-956 mA/mm at 10 V with no strike, 718-780 with 1-3 strikes.
- So 3e18 strikes add no steps. Rounds A-G raised the strike density.

### SiN steps (rounds A-G, strikes at y 0.8 / 1.6 / 2.4 µm)

Fixed-contact remakes: fxRadStepA-G 52610348-52610354, `figures/rad/fpfix/series_{A..G}.png`, `series_overview.png`, `series_best3.png`.

- Stress damage alone (scale 1.5-1.8e18) gives one drop near 1.5-2 V (C_p1.5_N0: 395 → 281 mA/mm at 1.6-2.0 V, then a creep to ~430 at 12 V).
- Strikes of 5-8e18 add later steps. One 6e18 strike (A_N1) drops near 2, 6.3 and 10.5 V on the library mesh (the Nov 11 shape plus one). On m5fix only two drops remain (1.8-2.1 V at 20 mA/mm, 3.1-3.6 V) and the 10.5 V drop is gone (mesh check above). Trap level 0.40 eV with two 6e18 strikes: drops near 1.5, 2.8 and ~10.5-11 V. Figures `figures/rad/step28/step_best3.png`, `series_*.png`.
- Convergence at Vd step 0.05 V (rounds D/F): step counts hold, step positions move by up to ~0.7-1 V; steps under ~15 mA/mm are not robust (trap 0.40 with three strikes loses its small middle step).
- **Knock-out.** With three 8e18 strikes a step sits near 4 V whichever two strikes remain. Knock-out of strike 1 or 2 (radStepD 51801163) moves it from 3.7-4.0 to 3.5-4.1 V, and strikes 0.8 + 1.6 alone (C_p1.5_n8e18_N2, radStepC 51799741) give 3.9-4.1 V. The pockets share the drain voltage in series, so each strike shifts the others' switching Vd slightly ([[step-mechanism]]).

### HighK also drops with dense strikes (rounds C, F, G)

Strikes dense enough to step SiN (≥ 5e18) also step HighK (C_hk 6e18: 374 → 234 at 1.5-1.9 V; G_hk 5e18: 453 → 388 near 2 V; trap 0.40 with 4e18: 414 → 388). No strike density keeps HighK flat while SiN steps. At y 0.8-2.4 µm HighK's 28 V field is the larger one, so scaling strike damage by the field does not help there. The fixed contact gives the same answer (contrast analysis above).

### Field-scaled strikes (round H, radStepH 51871249)

Fixed-contact remake: fxRadStepH 52610355, `figures/rad/fpfix/fieldscaled_fixed.png` (top row). One strike at y 0.5: field-scaled SiN falls to 9.71e-05 mA/mm at 12 V (label 3e18, run 1.2e18) and 0.0871 (label 2e18, run 8e17); the unscaled 3e18 strike leaves SiN at 127 mA/mm at 12 V. HighK stays flat with the field-scaled strikes (952-956 at 12 V) and falls to 695 with the unscaled one, without a drop.

Lever `gaussFieldM` m multiplies strike damage by (E/E_ref)^m from the stored stress field (default 0). On the old box SiN's field exceeded HighK's only over y 0.45-0.65 µm, at the T-gate head's drain edge under the field plate: (E_SiN/E_HK)⁴ = 17 / 30 / 17 / 8.3 / 3.7 at y 0.45 / 0.5 / 0.55 / 0.6 / 0.65 µm, 10 nm below the AlGaN top; HighK's is larger from 0.7 µm on. This profile has not been recomputed on the fixed contact; only the head-edge DC peak on the 2DEG row has (from the strike-transient snapshots, [[see-plan]]).

- Strikes at y 0.5 (then 0.35, 0.65), partial at 10:30 on Nov 18: HighK with m 4 stays on its no-strike curve (932 mA/mm at 6.7 V); with m 2 and 4e18, 857 at 5.7 V.
- SiN collapses completely at 0.4-1.0 V: m 4 with 3e18 gives 88 → 5e-6 mA/mm, 2e18 gives 138 → 1.5e-3. Strikes 2 and 3 change nothing because the first one dominates, so there are no steps. The collapse is far deeper than the measured ~1000×.
- Unscaled 3e18 at y 0.5: SiN 240 → 8 near 1 V; HighK flattens to ~650.
- At 12 V: SiN with field-scaled strikes at y 0.5 (base 2-4e18) stays at ~0 after its 0.4-1.0 V collapse; HighK stays flat (m 4: 951-956 at 12 V; m 2 with 4e18: 860-902).
- Figure `figures/rad/step28/fieldstrike_H.png` (`analysis/plot_radStepH.py`).

### Round I (51878761, 2026-11-18): field-scaled strikes in the SiN-favoured band

Fixed-contact remake: fxRadStepI 52610356, `figures/rad/fpfix/fieldscaled_fixed.png` (bottom row) and `series_I.png`: SiN one drop per curve, HighK flat, as below.

Field-scaled (m 4) strikes at lower density inside y 0.5-0.65 µm, both decks, all to 12 V (no GAVE UP):
- HighK stays on its no-strike curve in every case (~955 mA/mm at 12 V).
- SiN has exactly one drop, near 0.9-2.1 V, whose depth follows strike density and count, then partly recovers. y 0.5 single strikes: 3e17 337 -> 164 at 1.3-1.7 V, 6e17 287 -> 68 at 1.1-1.5 V, 1e18 232 -> 5 at 0.9-1.3 V. Band b (0.65 / 0.6 / 0.55 at 2e18 / 6e17 / 2e17): 1 / 2 / 3 strikes 386 -> 174, 345 -> 91, 310 -> 38. No later steps: strikes in the band all act on the same first collapse.
- Figure `figures/rad/step28/fieldscaled_series.png` (`analysis/plot_radStepFS.py`): 0-3 strikes, SiN collapses deeper with each strike, HighK flat.

### Round J (51922589): trap level and depth with field-scaled strikes

Fixed-contact remake: fxRadStepJ 52610357, `figures/rad/fpfix/series_J.png`: SiN one drop per curve, HighK no drop, as below.

Follow-up, field-scaled m 4, both decks: a deeper trap level or depth-separated strikes don't split the drop. HighK flat in all 8 cases (946-956 mA/mm at 12 V). SiN: one drop per curve, earlier and deeper at 0.40 eV (band b 1/2/3 strikes 244 -> 45, 208 -> 5, 172 -> 0 near 0.8-1.5 V; 0.35 eV 311 -> 99, 272 -> 33, 239 -> 5); strikes at 0, 30 and 60 nm depth at y 0.55 also give one drop (287 -> 79 with one, ~0 with two or three). The halved Vd step reproduces the 3-strike drop (175 -> 5 at 0.8-1.1 V). So strikes confined to the SiN-favoured band act on one onset whatever the trap level or depth.

**Why no field-weighted strike law can give SiN-only steps far from the gate** (old-box 28 V library states, 2DEG row 1 nm below the interface; no runs; not recomputed on the fixed contact, where fxFieldStrike1 again gives one SiN onset): the stress-time n·E (ElecStress × Estress) peaks at each deck's depletion edge, y ~0.8 µm in SiN (n 5.4e17, SiN/HighK ratio ~5e13) and ~1.1-1.2 µm in HighK (ratio 0.40 at 1.2, 0.13 at 1.6, 0.09 at 2.4). Beyond SiN's depletion edge HighK's lateral field is larger at every position (it spreads the field toward the drain), so any damage law increasing with the stress field, or with field × electron density, favours HighK there. SiN-favoured strike damage stays in one band near the gate, which gives one onset (rounds H-J).

### Round K (radStepK 51939558, 2026-11-18/19): hybrid strikes

Fixed-contact remake: fxRadStepK 52610358, `figures/rad/fpfix/series_K.png`: SiN one drop per curve; HighK no drop with far 3e18 strikes, 1 / 1 / 0 drops with far 4e18 strikes with or without the near-gate strike.

Both decks: a field-scaled 2e18 strike at y 0.65 (`damGaussF`, m 4, band b's first strike) plus 1-3 plain far strikes of 3e18 or 4e18 at y 0.8 / 1.6 / 2.4 µm. Plain 4e18 HighK without the near-gate strike is the threshold check. All to 12 V except K_hk_n4e18_N1 (stopped at 10.3 V). No committed figure; plot with `python3 analysis/plot_radStep.py results/20261118_radStepK <out.png> 10`.
- **The hybrid fails.** SiN has only the near-gate drop (386-387 → 174-180 mA/mm at 1.7-2.5 V). The far strikes add no steps.
- **HighK:** far 3e18 strikes give no drop (735-795 mA/mm at 12 V). Far 4e18 strikes give one small drop of 9-19 mA/mm at 2.4-3.6 V (552 → 534-544), the same with or without the near-gate strike (within about 1 mA/mm at 10 V). So HighK's threshold for a strike drop is near 4e18 (round G: 5e18 drops 453 → 388).
- So no single strike model gave SiN steps with HighK flat.

### Where the goal stood before Ian's choice (2026-11-18 evening)

No single strike model yet gives both stepped SiN and flat HighK: plain strikes step SiN but drop HighK; field-scaled strikes keep HighK flat but give SiN one drop. A what-if (not a simulation): if each strike switched only its own share of the gate width and the columns carried current independently, the round I single strikes (whose onsets move with density) would add a small step each between ~0.9 and 2 V while HighK stays flat (`figures/rad/step28/fieldscaled_segments.png`, 25% of the width per strike; the same what-if on the fixed-contact curves is `figures/rad/fpfix/fieldscaled_segments_fixed.png`). Whether one strike can switch that much width was the 3D question (Ian accepted the 2D results on 2026-12-05). Stage 1 of the 3D strike sweep (read 2026-12-09; Vg +1 V, rectangles, p 0.00625) does not support the independent-columns premise: a half-width strike does not fall, and its effective switched fraction stays well below its share of the width. Stage 2 (read 2026-12-10, same conditions) rejects it at 75, 90 and 95% of the width too ([[3d-strike-sweep]]). The fixed contact leaves the same picture (Current answer above).

### Deliverable (Nov 18, superseded by `mesh_deliverable.png`, now `mesh_deliverable_fixed.png`)

Ian, 2026-11-18: option (b), the partial result is fine. Superseded by the mesh-checked figure in the mesh-robust series above: row A's steps shrink or vanish at 5 nm (2 / 1 / 0 drops).

`figures/rad/step28/series_deliverable.png` (`analysis/plot_radStepSeries.py figures/rad/step28/series p15_n6 fs_bandb`), 0-3 strikes on the 28 V stress damage, Vg +1 V, with the Nov 11 model as reference:
- **A. Plain strikes** (damage scale 1.5e18, 6e18 strikes at y 0.8 / 1.6 / 2.4 µm): stepped SiN curves, qualitatively like the Nov 11 model (one strike: drops near 2, 6.3 and 10.5 V). HighK with the same strikes drops too (near 1.5-2.5 V), unlike the measured HighK.
- **B. Field-scaled strikes** (damage × (E/E_ref)⁴, y 0.65 / 0.6 / 0.55 µm): HighK stays on its no-strike curve; SiN has one drop near 1.3-2.1 V that deepens with each strike (386 -> 174, 345 -> 91, 310 -> 38 mA/mm), then partly recovers.
- Mesh check (2026-11-19): row A's steps are not mesh-robust. With 5 nm at y 0.8, the 1-strike curve's y 0.8 drop shrinks from 105 to 20 mA/mm, its stress-band drop moves from 6.3 to 3.3 V and its 10.5 V drop is gone. The 2-strike curve keeps one 22 mA/mm drop at 6.5 V; the 3-strike curve has none. The mechanism is in [[step-mechanism]].

### Nov 18 mesh audit (spacings from `print1d` cuts; superseded by the VTK node check)

Every round S and A-K task runs on the 28 V library mesh (93,080 points, identical for SiN and HighK; stressLoad keeps the file's mesh). The depth (x) mesh is fine: 1 nm through the AlGaN, first GaN line 1 nm below the interface. The audit read these channel (y) spacings at the 2DEG from cuts, which resample to 500 points ([[flooxs-gotchas]]):
- y 0.8 (first strike of every A-G case): the audit read 15 nm. The true nodes are 9.5-17.2 nm (mean 13) at y 0.76-0.90, about 3 cells per σ. The deck's rightFP line (y 0.725) sits inside the 0.64-0.96 meshY patch, so the patch is not 5 nm there.
- y 1.6 and 2.4: a true 5 nm (8 cells per σ), confirmed by the node check.
- Rounds H/I (cut-based, approximate): 9.7 / 9.9 / 8.0 / 6.5 / 5.9 nm at y 0.35 / 0.5 / 0.55 / 0.6 / 0.65.
- The SiN E⁴ damage core (y 0.48-0.63 at 28 V) is on 6-10 nm (cut-based) on the library, m10, m5fix and m2p5 meshes: m5fix and m2p5 refine only from y 0.64. DrainT at 0.485 and rightFP at 0.725 fix the spacing between them. The fixed-contact fs5 and fs2p5 meshes (above) are the first to refine it (5 nm and 2.5 nm from y 0.40).

The dose is resolved (box integration of the Gaussian within 0.4% at every site); the transport response is the question. Existing evidence on related cases: the onset of the first stress drop holds across meshes (1.1-1.6 V), but its size and the level after it do not (28 V, 1.5e18: 141 vs 115 mA/mm drop and +10% after it; 2e18: post-collapse level ~3x apart at 2 V). A σ 40 nm Gaussian with no stress damage (HighK, 0.30 eV, 5e18, y 1.0; radGauss 50128863 at 5 nm, radGauss2 50148046 at 2.5 nm) converges its first drop (1.1-1.3 V, 156-157 → 10.5 mA/mm on both). Its later drops move: two drops at 7.2-7.8 and 8.2-9.1 V on 5 nm become one at 7.8-9.1 V on 2.5 nm, with the same Id at 10 V (123 vs 124 mA/mm) ([[damage-region-map]]). That is the kind of late step the staircases rely on.

Mesh-check stresses (meshChkStress 51883722, SiN, 28 V, saved every volt to `/blue/ee1/ianstafford/stress/meshchk/`, deleted from HPG on 2026-12-05 and kept on the workstation in `~/hpg-archive/2026-12-05/`; old box, so they load only with `fpBoxOld=1`): **m10** and **m5fix**. The audit estimated ~64k points / ~22 h and ~99k points / ~51 h; the logs give 63,724 and 99,166 points, and the m5fix stress took about 24 h. The best step cases and a no-strike reference were rerun on each (mesh check above). The 2.5 nm mesh was estimated at ~135k points and ~90 h; the local grid check gives 157k points (see Meshes under Labels).

Related: [[step-mechanism]] (why the curves step), [[rad-literature-steps]] (mechanisms and which tests ran), [[3d-plan]] (part-width tracks), [[rad-model]], [[fp-contact-fix]], [[stress-library]], [[damage-model]].
