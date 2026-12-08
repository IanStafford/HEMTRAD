---
title: Damage model (radIV damage laws)
tags: [model, radiation, damage]
date: 2026-12-08
source: drivers/radIV.tcl (StressFields, DamageIn), model/GaN_modelfile_masterD (TrapConc_field), model/Poisson.tcl, sweeps/params_*.txt, analysis/radparams.py (rescale_damage, R_NOV11, R_28V), progress.md
---
# Damage model (`drivers/radIV.tcl`)

In a post run (`radState post`) radIV writes the radiation damage into the data field **TrapN** at rest (Vg = Vd = 0), after the stress solve or after loading a saved stress state ([[stress-library]]). The trap model reads it through `trapShape field` (`TrapConc_field` returns `TrapN`). In GaN and AlGaN it becomes acceptor traps at `trapLevel` (radIV default 0.30 eV) with hot-electron fill-only capture ([[trap-model]], [[hot-electron-capture]]). In Nitride and HighK it is fixed charge `insTrapSign`·q·TrapN when `insTrapSign` is not 0; radIV sets -1 when `damInsPeak` > 0 ([[insulator-traps]]). Levers and defaults: [[levers]].

Coordinates are in µm. x is depth: 0 = AlGaN top, the AlGaN is 0 to 0.015, x < 0 is the passivation (the 50 nm SiN layer is -0.05 to 0). y runs along the channel: the gate foot is -0.125 to 0.125.

**FP contact fix.** Every law that reads the stress field depends on the T-gate head potential during the stress, which the 2026-11-20 fix changed ([[fp-contact-fix]]). With the fixed box the same damPeak gives about 5× more damage at the 17.66 V stress, so the scales were refitted: the Nov 11 model at 17.66 V goes from 7e18 to 1.5e18 (`R_NOV11` = 1.5/7) and the 28 V model from 1.5e18 to 6e17 (`R_28V` = 0.4), both in `analysis/radparams.py`. The fixed-contact remakes (label prefix `fx_`) multiply every field-dependent density by that ratio through `radparams.rescale_damage`: damPeak; dam2Peak and damInsPeak only when their exponent is non-zero; damGauss only when gaussFieldM ≠ 0; damGaussF always. Plain strikes, uniform dam2 (dam2M 0) and damSites are field-independent and keep their values; a line with dam3Peak, damList, damTube, damRod or trackFieldM set is refused, so no law is skipped silently. Damage built on a stress state saved before the fix is old-box (pre-fix); the studies that were not remade keep that geometry.

## Stress fields

`StressFields` stores four data fields at the stress bias (`Vg_stress`, and `Vd_stress` or the highest converged Vd at or above `Vd_stressMin`):

| Field | Expression | Selected by |
|---|---|---|
| `Estress` | lateral field \|∂ψ/∂y\| (V/cm) | `damField lat` (default), `damInsField lat` |
| `EstressT` | total field \|∇ψ\| (V/cm) | `tot`; the default for `damInsField` |
| `EstressNE` | Elec·Estress, divided by its peak in GaN/AlGaN (dimensionless; use `damEref 1`) | `ne` |
| `ElecStress` | Elec at the stress bias (cm⁻³) | `damNexp` |

With `stressSkip 1` all four are ~0 (1e-30). On the stock FLOOXS 3D brick mesh every gradient with a depth component is wrong (a brick-gradient bug), and a stored 3D Estress also came out wrong in the 2026-11-17 test, so field-placed damage can't be used in 3D on stock FLOOXS ([[3d-plan]]).

## The laws (`DamageIn`)

TrapN is the sum of the terms below. F is the field picked by `damField`, and min(a, damMax) is written 0.5(a + damMax - |a - damMax|).

1. **Field damage, first site.** N₁ = min(damMax, damPeak·(F/damEref)^damM·(ElecStress/damNref)^damNexp) for 0 ≤ x ≤ damXmax and damYmin ≤ y ≤ damYmax. `damNexp 0` (default) means field only. Defaults: damPeak 0, damEref 1e6 V/cm, damM 2, damMax 1e19, damXmax 0.05, the whole device in y.
2. **Second site** (`dam2Peak > 0`). N₂ = min(damMax, dam2Peak·(F₂/E₂)^dam2M) for 0 ≤ x ≤ dam2Xmax and dam2Ymin ≤ y ≤ dam2Ymax (default 0.65 to 1.0). F₂ is `dam2Field` and E₂ is `dam2Eref`; their "" defaults mean damField and damEref, and dam2Xmax "" means damXmax. `dam2M 0` makes the site uniform.
3. **Third site** (`dam3Peak > 0`). A uniform dam3Peak for 0 ≤ x ≤ damXmax and dam3Ymin ≤ y ≤ dam3Ymax (default 1.0 to 1.6). Not capped.
4. **Insulator damage** (`damInsPeak > 0`). N_ins = min(damMax, damInsPeak·(F_i/damInsEref)^damInsM) for damInsXmin ≤ x < 0 (default -0.05) and damYmin ≤ y ≤ damYmax. F_i is Estress with `damInsField lat` and EstressT otherwise (default `tot`). The charge sign is `insTrapSign`, -1 by default when damInsPeak > 0.
5. **`damSites`.** Each `{ymin ymax xmin xmax N}` adds a uniform N inside its box. The sites are summed one at a time into the data field SiteSum, because FLOOXS's parser has a fixed buffer. Not field dependent, not capped.
6. **`damGauss`.** Each `{y x sigma N}` adds N·exp(-((y-y₀)² + (x-x₀)²)/(2σ²)) for x ≥ 0. With `gaussFieldM` m ≠ 0 the summed strikes are multiplied by (F/damEref)^m and capped at damMax, so a strike leaves dense damage only where the field was high during the biased irradiation ([[rad-literature-steps]]). Since 2026-12-05 (C1, merged c7e7486) an entry may also be `{y x sigma N zlo zhi sigmaz sigmax}`: a z-limited strike (erf z profile, own depth width σx; in 2D only `* *` limits); details in [[levers]] and [[3d-strike-sweep]].
7. **`damGaussF`.** The same 4- or 8-element entries, always multiplied by (F/damEref)^gaussFieldMF (default 4) and capped at damMax. It can run next to an unscaled damGauss list.
8. **`damTube`** (3D). Each `{y z sigma xmin xmax N}` adds N·exp(-((y-y₀)² + (z-z₀)²)/(2σ²)) for xmin ≤ x ≤ xmax: a column along the depth. With `trackFieldM` m ≠ 0 the sum is multiplied by (F/damEref)^m and capped at damMax.
9. **`damRod`** (3D). Each `{y x sigma zmin zmax N}` adds N·exp(-((y-y₀)² + (x-x₀)²)/(2σ²)) for x ≥ 0 and zmin ≤ z ≤ zmax: a track along the gate width. A rod over the whole slice (zmin 0, zmax W3d) is the 2D damGauss site. Not field-scaled; trackFieldM acts on damTube only.

**Switching it in.** TrapN = s·N for s = 0, 0.01, 0.03, 0.1, 0.3, 0.6 and 1.0, with one solve per step (device store / restore around each). A failed step prints `DAMAGE solve failed at scale <s>`. Then `CaptureTraps` records the filled charge, and `<tag>_cuts.txt` gets Estress, EstressT, EstressNE, TrapN and IonAcceptor along y at x -0.04, -0.01, 0.001 and 0.016. The summary file gets the peak of TrapN in GaN and AlGaN.

**`damList`.** Several damage settings after one stress solve. Each entry `{suffix {lever value ...}}` sets its levers, places the damage and measures, with outputs `<tag>_<suffix>`. The traps are thawed and TrapN reset between entries.

**Not part of TrapN** but set with the damage: `surfCharge` (fixed charge at the AlGaN/passivation surface, model file), `mobDamFac` (low-field mobility factor in a window, GaN.tcl; radRon, [[ron-increase]]), `polWinFac` (polarization charge factor in a y window; radVth), `emitRest` / `emitFrac` (release of captured charge; radEmit, radEmit2, radEmit3), and `Rgd` (lumped gate-drain leakage, post-processing only; no committed params file sets it).

## Which studies used which law

| Law | Settings | Studies (params files) | Notes |
|---|---|---|---|
| 1, lateral field | damM 2 (radCal1), 1 / 2 / 4 (radDam1, 2026-10-23), 4 / 6 (radDam2, radPost), then 4 in nearly every study from radWin and radFine (2026-10-24) on (radIns also 6; radStress, 2026-11-04, 1 / 2 / 4); damEref 5e5 everywhere except radCal1 and radDam1 (the 1e6 default) | Nearly every post study: radCal1, radDam1/2, radWin, radPost, radFit1/2, radFinal-radFinal12, radEB1/2, rad28*, radExp*, radStrike*, radStep*, meshChk*, fpFix*, and the fixed-contact fx* studies (fxRad*, fxMeshChkLoad*, fxNoCut28, fxFieldStrike1, fxFsMeshLoad). Also the Oct 24 radFine (job 47562303, params at commit 0fbf0ce) | The final setting is damYmin 0.30, damXmax 0.05, damMax 1e20, m 4 ([[rad-model]]). On the fixed contact damPeak is 6e17 at 28 V (1.5e18 for the Nov 11 model at 17.66 V), and 2e17 under the field-scaled strikes of the data-pack model. fxNoCut28 moved damYmin to 0.0 with no effect on the fixed contact (0.1-0.7 mA/mm rms) |
| 1, `damField ne` | damEref 1.0, damM 1-2 | radNE1, radNE2, radNEsmoke | n·E damage in the access region ([[rad-model]]) |
| 1 with `damNexp` | damNexp 1 | radPhys1 | Hot-electron rate ~ n·E^m |
| 2, n·E | dam2Field ne, dam2M 1, dam2Eref 1.0 | radFinal, radFinal2, radPhys1 | Ron-like loss that recovers toward high Vd |
| 2, uniform under the gate | dam2M 0, y -0.125 to 0.125; 1e18 / 3e18 to damXmax in radFinal3, 1.5e17-4e17 in radFinal4-6, 5e17 to x 0.014 (AlGaN only) from radFinal7 on | radFinal3-radFinal12, the Nov 11 model (radEB1/2, fpFixEB1, fpFixScaleEB1) and the strike-era base line (radExp*, radStrike*, rad28*, radStep*, meshChkLoad*, fpFixLoad, fpFixScale28/28b, every fx* load study including fxFieldStrike1 and fxFsMeshLoad) | Hand-placed site under the gate; field-independent, so the fixed-contact remakes keep 5e17 |
| 2, uniform drain-side site | dam2M 0 (default), y 0.65-1.0 or 1.0-1.6, 1e18 / 3e18 | radFit2 | The first use of dam2, a second strike site toward the drain (the source of the 0.65-1.0 defaults) |
| 3, uniform | dam3Peak 2e18-6e18 | radFinal6, radFinal8-radFinal11; the SiN final-set tasks of radEB1, radEB2, fpFixEB1 and the Nov 5 radFine (4.5e18) | The hand-placed second SiN site at y 1.0-1.6 (plus one HighK task in radFinal6); dropped from the final model on Nov 11 ([[rad-model]]) |
| 4, insulator | damInsM 2 / 4 (radIns); damInsM 0 = uniform charge in the 50 nm SiN layer (radFam, radRon, radVth, radVth2); insTrapSign -1 | radIns, radFam, radRon, radVth, radVth2 | [[insulator-traps]], [[ron-increase]] |
| 5, `damSites` | uniform boxes, with `stressSkip 1` | radChk, radEmit/2/3, radFam, radMap1/2, radMesh, radMulti, radRon, radVth/2/3, and the Nov 5 radFine (job 49735196) | [[damage-region-map]] |
| 6, plain strikes | Mostly σ 40 nm at the AlGaN top (radStepB, E and J also vary σ or depth), with the E⁴ stress damage | radStrike2, radStrikeN, rad28strike, rad28strikeL, radExp1, radExp2, radStressIO, radStepA-G, radStepDiag/5, radStepM/M2/M3, meshChkLoad_m10/m5fix; rad3dRod (2D reference). Fixed contact: fxRadStrike2, fxRadStrikeN, fxRad28strikeL, fxRadStepA-G, fxRadStepDiag/Diag5, fxRadStepM/M2/M3, fxMeshChkLoad_m10/m5fix (densities unchanged by the refit). fpFixLoad has such lines but was never run | [[step-search-28v]], [[step-mechanism]] |
| 6, field-scaled | gaussFieldM 2 / 4 | radStepH (2, 4), radStepI, radStepJ; fixed contact fxRadStepH-J (densities ×0.4). fpFixLoad (band b) was never run | One SiN drop per curve, HighK flat or nearly ([[step-search-28v]]) |
| 7, `damGaussF` | gaussFieldMF 4 near the gate, plain far strikes (radStepK, fxRadStepK); gaussFieldMF 4 for every strike, σ 30 nm, base density 2e17 / 4e17 / 8e17 at 5e5 V/cm on a weak stress band (fxFieldStrike1; fxFsMeshLoad 8e17 only) | radStepK, fxRadStepK, fxFieldStrike1, fxFsMeshLoad | The hybrid: no extra steps from the far strikes. fxFieldStrike1 with band 2e17 and 8e17 strikes is the data-pack model: HighK flat, SiN one drop, two only with one dense strike on the library mesh (a mesh artifact, gone at 2.5 nm: [[step-search-28v]]; [[rad-model]]) |
| 8, `damTube` | TRIM-built tracks from `analysis/genRad3d.py` | rad3dTrack1 | [[3d-plan]], [[trim]] |
| 9, `damRod` | y 0.8, σ 40 nm, 3e18, z 0 to 0.125 / 0.25 / 0.5 | rad3dRod | [[3d-plan]] |
| `trackFieldM` | | no committed params file | |

The two radFine studies share a name: the Oct 24 one (job 47562303, field damage via damList, m 4 at 4e18-7.5e18) lives only in git history at commit 0fbf0ce; `archive/sweeps/params_radFine.txt` now holds the Nov 5 damSites study (job 49735196).

## Exponent scan on the fixed contact (convExp, 2026-12-08)

- **Why:** m = 4 is a fit with no literature support. For the SISPAD 2027 plan, Ian asked on Dec 8 to run m = 2 / 4 / 6 at once, at the converged fill step, without waiting for the rectangle scale check.
- **Placed peaks at m = 4** (GaN, lean c3d, 28 V states; from the run summaries):

  | Term | SiN peak | HighK peak | SiN/HighK | Run |
  |---|---|---|---|---|
  | Band, damPeak 2e17 | 1.82e18 cm⁻³ (E/5e5 = 1.736) | 2.02e17 | 9.0 | costLeanLoad 0 / 6 |
  | Strike B, base 3.2e18 | 1.34e19 (E/5e5 = 1.430) | 2.57e18 | 5.2 | pConv 8 / convBatch 17 |

- **Refit:** at each m the SiN peaks are held at their m = 4 values, so base_m = base_4 (E_SiN/5e5)^(4−m). That gives:
  - band 6.03e17 at m = 2 and 6.63e16 at m = 6;
  - B 6.54e18 at m = 2 and 1.56e18 at m = 6.
- **HighK** then gets (E_HighK/E_SiN)^m times SiN. The SiN/HighK peak ratio at m = 2 / 4 / 6 is 3.0 / 9.0 / 26.9 for the band and 2.3 / 5.2 / 11.9 for B.
- **The runs:** convExp 54642442, 8 tasks, all clean.
  - Triangles, p 0.0016, to 4 V, Vg +1.
  - Per m: SiN and HighK band + B, and each band alone.
  - The m = 4 rows are pConv 8, convBatch 17 and costLeanLoad 0 / 6.
  - Figure: `figures/rad/fpfix/convexp.png` (`analysis/plot_convExp.py`).
  - Checked read on 2026-12-08: an analyst, then a skeptic who recomputed every number.
  - **HighK m = 2 robustness check** (Ian, Dec 8; the convExp task 1 case, HighK band + B at m = 2): convExpChk 54654341 (T, p 0.00078, 1 task) and FANGS r3dExpQ 54654646 (R, `init_2d=quad`, p 0.0016, 1 task). Both clean: `RADIV DONE` at 4 V, no RETRY, give-ups or errors. The placed damage is identical in the three runs (band + B peak 6.05e18 in GaN, 7.77e18 in AlGaN). Checked read 2026-12-08; panel (f) of `figures/rad/fpfix/convchk.png` (`analysis/plot_convChk.py`).
- **What the refit actually held** (placed peaks from the run summaries):
  - **SiN band GaN peak:** within 0.1%.
  - **SiN strike B GaN peak:** −8.4% at m = 2 and +13.8% at m = 6. The strike Gaussian is centred at the AlGaN top, so the GaN peak at x ≈ 0.016 µm sits where the Gaussian factor is about 0.87. The refit read that attenuation as field. The maximum of G·(E/5e5)^m is log-convex in m, so the miss follows from the formula (predicted 0.919 / 1.139 of plan, got 0.916 / 1.138). Bases that hold it exactly: about 7.14e18 at m = 2 and 1.37e18 at m = 6.
  - **AlGaN barrier peaks were not held:** SiN band + B −20% at m = 2 and +34% at m = 6; band alone −25% and +32%. The integrated AlGaN damage moves −13% and +26%; the integrated GaN damage stays within +4-6%. One base cannot hold the GaN and AlGaN peaks together.
  - **Realised SiN/HighK peak ratios** at m = 2 / 4 / 6: band 3.0 / 9.0 / 26.9, B 2.24 / 5.21 / 12.7.
- **Results** (T, p 0.0016, Vg +1; DD = drawdown, the largest fall from the running maximum):

  | | m = 2 | m = 4 | m = 6 |
  |---|---|---|---|
  | SiN band + B: fall (DD), onset | 103.7 mA/mm at 0.438 V | 92.4 at 0.394 V | 73.8 at 0.331 V |
  | SiN band + B: depth (upper bound), loss at 2 V | 2.84 dec, 99.6% | 3.30 dec, 99.8% | 4.65 dec, 100.0% |
  | HighK band + B: drop; loss at 1 / 2 / 4 V | none; 18.7 / 36.5 / 53.6% | none; 9.4 / 9.1 / 13.9% | none; 6.6 / 6.4 / 6.7% |
  | HighK band + B: peak Te at 2 / 4 V | 735 / 1286 K | 371 / 528 K | 372 / 498 K |
  | Band only, loss at 2 V: SiN / HighK | 10.8 / 8.6% (no drop) | 8.7 / 5.7% | 7.9 / 5.0% |

- **The contrast holds at m = 2, 4 and 6:** SiN band + B collapses abruptly (one fall, 1-2 native steps wide), and HighK band + B never drops. HighK has DD 0, no negative step and no hyst hit on either grid. Three points do not establish every m from 2 to 6.
- **The HighK m = 2 curve is a hot, gradual loss, not a collapse** (Vg +1 V):
  - It runs at about 0.90 of the m = 4 curve to 1 V. Then a knee at 1.25-1.5 V: the slope falls 161 → 33 mA/mm/V while Te rises 347 → 438 K. It saturates near 380-413 mA/mm.
  - It resembles the SiN stress-only 6e17 smooth loss (pConv 11): within 0.4% to 1 V, at most 3.7% at 1.5 V. It knees about 0.25 V earlier, without pConv 11's dip, and both reach about 53.6-53.7% loss at 4 V.
  - It is the only HighK curve with a sharp knee so far.
  - **Robust in p (T, p 0.0016 → 0.00078):** the curve changes by ≤ 0.165% (largest +0.632 mA/mm at 1.650 V) and the loss by ≤ 0.03 points at 1 / 2 / 4 V. The knee centre stays at 1.4375 V (Te 404 K).
  - **Robust in element type (p 0.0016):**
    - R/T ≥ 0.989 everywhere; the largest gap, 1.14%, is at 1.619 V in the knee.
    - R heats first (400 K reached 25 mV earlier) and has a sharper knee, with two near-flat shoulders at 1.4625 and 1.581 V. Its negative steps sit there and give DD 0.0645 mA/mm, an upper bound by inference (R at p 0.00078 was not run).
    - No curve has a hyst hit on either grid. T has DD 0 at p 0.0016 and 0.0036 at p 0.00078 (two ripple troughs). Every DD is ≤ 0.062% of the SiN m = 2 fall (103.7 mA/mm).
    - R runs hotter past the knee: peak Te 888 against 735 K at 2 V, 1386 against 1286 K at 4 V.
    - Inference: the R-T gap (4.38 mA/mm) is 6.9× T's last-halving change, so here element type matters more than p.
  - **Loss vs pre, T-R bracket** (p 0.0016; T also at p 0.00078): 18.7% at 1 V, 36.5-36.8% at 2 V, 53.5-53.7% at 4 V. The R losses use the T pre; no rectangle pre exists at Vg +1 V.
  - **Knee and Te.** The knee lies at Te about 400-435 K (centre 404 K on T, 417 K on R; end 433-435 K). But HighK B at m = 4 (T and R) and the HighK band alone at m = 2 pass 400 K with only weak curvature and bend at 406-488 K, so reaching about 400 K is not sufficient. Inference: hot capture becomes effective around 400-490 K, and the trap density sets the size of the knee.
  - **Ripple.** A regular ripple with a period of about 4 native steps runs over about 2.0-3.0 V. Read as peak-to-peak in 2.0-2.7 V (the earlier "about 0.07 mA/mm"), its amplitude is about 0.05-0.1 mA/mm (median 0.052, largest 0.099; T, p 0.0016). At p 0.00078 the period stays 3.8-4.0 steps, so in Vd it halves (23.9 → 11.9 mV), and the amplitude about halves (rms 0.0188 → 0.0105 mA/mm). Inference: a numerical stepping signature. Whether it is tied to fillIters = 4 is untested. pConv 11 has a similar ripple, not the same one: 4.8 steps (30.1 mV), placed at 2.56-3.94 V.
  - **Untested:** above 4 V (the slope at 4 V is still +7.8 (T) and +6.4 (R) mA/mm/V and rising; a turnover is neither indicated nor excluded); any Vg other than +1 V (HighK m = 2 is not in the Vg −2 V check); whether the hot knee comes from the shape of the law or from the refit (below).
- **The SiN trends with m are confounded:** onset earlier and fall deeper as m rises. The B miss (−8% / +14%) and the AlGaN shift (−20% / +34%) point the same way, so these runs cannot separate the shape of the law from the refit. The m = 2 vs m = 4 depth gap (0.45 dec) is about one halving of p at m = 4 (0.34 dec) and well inside the T-R gap.
- **Quoting:** after a full fall, the current is quoted only to 2 V ([[p-convergence]] §10). Onset and fall size are converged for B at m = 4; at m = 2 and 6 that is an inference. The SiN m = 2 collapse exists on T at p 0.0016 only: no R run, no finer p.
- **At m = 2 the deck contrast is "abrupt SiN collapse vs gradual hot HighK loss"** (inference for the paper): HighK loses as much as SiN band 6e17 by 4 V, so it is not "collapse vs nearly flat" as at m = 4 ([[highk-vs-sin]]).

Related: [[levers]], [[stress-library]], [[trap-model]], [[rad-model]], [[fp-contact-fix]].
