---
title: Damage-region map
tags: [results, radiation, model]
date: 2026-12-04
source: progress.md 2026-11-04 to 2026-11-07 (fixed-contact comparison 2026-11-21/22); radGauss / radGauss2 later-drop comparison read from the synced results on 2026-11-20
---
# Damage-region map

Empirical map of what a damaged section does, by position, on both decks. Two mesh results set the picture:
- **Uniform sites give no real step.** The steps and the position dependence at high Vd in radMap1 were mesh artifacts (radMesh, job 49606872, corrected 2026-11-05). Vth, Ron and gm stand. On a fine mesh, a dense site acts as a current limit set by its density, independent of Vg and mostly of position (radFine Nov 5, job 49735196), and each extra site adds a fixed series resistance (radMulti, job 49735488). These sites used hotEb 0.5.
- **Gaussian traps at hotEb 1.0 do collapse, converged.** A σ 40 nm Gaussian drops abruptly on 5 nm and 2.5 nm alike (radGauss 50128863, radGauss2 50148046, 2026-11-07). Its later drops (7-9 V) still move with the mesh.

All runs here used the old FP contact box ([[fp-contact-fix]]), and none of the damaged runs was rerun with the fixed box (only radMap1's undamaged references, as fpFixPre). Most had no stress solve, so the effect is smaller: the drain half of the T-gate head sat near the FP's 0 V instead of at the gate bias (+1 V for most curves); with the fixed box, pre-irradiation and non-biased curves at Vg +1 moved by under 1%. Two results here rest on a stress solve and are pre-fix: the biased deck check (radChk2, marked below) and the final SiN curve at 10 nm (radFine `sin_final_m10`).

## Mesh check (radMesh, job 49606872, 11 tasks, no crashes)

Figure: `figures/rad/radMesh_curves.png`. HighK, Vg +1 V, Id in mA/mm.

| Site | Mesh in the site | Largest step | Id at 4 V | Id at 10 V |
|---|---|---|---|---|
| 0.3 µm, 4e18, y 3.0 | standard (about 50 nm) | 100 at 4 V | 399 | 369 |
| | 10 nm | 3.8 | 540 | 562 |
| | 5 nm | 3.7 | 542 | 562 |
| 0.3 µm, 4e18, y −0.9 | standard | 157 at 4.5 V | 552 | 250 |
| | 10 nm | 7.8 | 555 | 526 |
| | 5 nm | none | 556 | 558 |
| 0.3 µm, 4e18, y 1.5 | standard | 84 at 3.75 V | 437 | 565 |
| | 5 nm | 4.1 | 547 | 566 |
| 0.1 µm, 1.2e19, y 1.5 | standard | 110 at 1 V | 0.1 | 0.1 |
| | 10 nm | 126 at 1 V | 3.0 | 26 |
| | 5 nm | 103 at 1 V | 124 | 76 |

- **At 0.3 µm and 4e18 there is no real step.** At 10 and 5 nm the curve saturates smoothly near 560 mA/mm, 0.55 of the undamaged current, the same at all three positions. The two meshes agree.
- **Halving the Vd step doesn't remove the coarse-mesh steps** (0.1 V, same mesh), which is why this needed a mesh test.
- **Likely mechanism (not shown directly):** a sharp-edged site on 25–50 nm cells fills about one cell at a time, so each cell flips as a step.
- **The 0.1 µm, 1.2e19 site looked like a collapse, but the drop shrinks as the mesh refines:** from about 139 mA/mm down to 12, 36 and 96 at Vd 1 V for 10, 5 and 2.5 nm. The level after it does settle at 5 and 2.5 nm (below), so the drop may be numerical too. It isn't converged at 2.5 nm.
- **The final SiN two-step curve has the same problem** ([[rad-model]]): both steps vanish at 10 nm.
- **Earlier position maps** used Gaussians, and the Sep 27 check there found onset shifts of about 0.1 V. They haven't been rechecked for the current limit picture.

## Setup

radMap1 (job 49570571, 58 tasks, all finished, no crashes; 3 stopped before 10 V). One uniform acceptor site, 0.3 µm wide, top 50 nm (x 0–0.05 µm), level 0.30 eV, no stress solve, Vg +1 V for Id–Vd. It covers 14 positions from y = −0.9 to 3.0 µm at 1e18 and 4e18 cm⁻³. A 2D site spans the full device width, so this is a whole-width section, not one ion track.

Figures: `figures/rad/radMap1.png`, `figures/rad/radMap1_curves.png`. Table: `results/20261104_radMap1/map.csv` (not committed; rebuild with `analysis/radMap.py`).

## What holds up from radMap1

Standard-mesh numbers; the fine-mesh runs confirm them at the three positions checked (Ron 1.27–1.28 and gm 0.88–0.92 at 4e18).

| Site | ΔVth (V) | gm ratio | Ron ratio |
|---|---|---|---|
| Under the gate (y 0), 1e18 / 4e18 | +0.78 / +1.96 | 0.78 / 0.59 | 1.07 / 1.32 |
| Gate edge, source side (y −0.3), 1e18 / 4e18 | 0 / −0.005 | 0.96 / 0.80 | 1.07 / 1.28 |
| Source access (y −0.9), 1e18 / 4e18 | −0.002 / −0.006 | 0.97 / 0.90 | 1.06 / 1.25 |
| Gate edge, drain side (y 0.3), 1e18 / 4e18 | 0 / −0.003 | 0.97 / 0.89 | 1.06 / 1.28 |
| Mid drift (y 1.5), 1e18 / 4e18 | −0.002 / −0.005 | 0.98 / 0.93 | 1.06 / 1.25 |
| Drain edge (y 3.0), 1e18 / 4e18 | −0.002 / −0.005 | 0.98 / 0.92 | 1.07 / 1.27 |

- **Vth is set only under the gate.** A site that doesn't overlap the gate foot moves Vth by at most 0.007 V.
- **Ron barely depends on position.** The wiggle with y was mesh aliasing: it mostly goes away on the fine mesh.
- **Current at high Vd no longer distinguishes positions** at 0.3 µm and 4e18: 0.54–0.55 at 10 V on the fine mesh. The earlier claim that the source side is worst, and the Id(4 V) and Id(10 V) panels of `figures/rad/radMap1.png`, are withdrawn.
- **The decks barely differ here.** Without a stress solve the deck's main route to the damage is gone, so this says nothing about how irradiation would place damage in each deck.

## A dense site is a current limit (radFine Nov 5, job 49735196)

Figure: `figures/rad/radFine.png`. 5 nm in the site, y 1.5, top 50 nm. All 19 tasks ended with no crashes (the 2 Vg-family tasks finished after the first reading, every Vg curve to 10 V). This is not the Oct 24 radFine (job 47562303, params at commit 0fbf0ce), which [[rad-model]] cites. Id is the mean from 3 to 10 V, in mA/mm.

| Density (cm⁻³) | 0.3 µm wide | 0.1 µm wide |
|---|---|---|
| 4e18 | 558 | 595 |
| 6e18 | 346 | 374 |
| 8e18 | 229 | 254 |
| 1.2e19 | stopped at 4 V (near 100) | 121 (5 nm), 128 (2.5 nm) |

- **Density sets the level; width barely matters.** Undamaged is about 1000 mA/mm over the same range. Wiggles of up to 30–60 mA/mm remain at 6e18 and above, and are not to be read as steps.
- **The level doesn't depend on Vg.** Fresh curves with no trap memory (SiN, 0.1 µm, 1.2e19) sit on the same 125–140 mA/mm line at Vg −2, −1, 0 and +1, even at Vg −2, where the undamaged device reaches 250. This is the series-limit idea from [[rad-literature]], now in the model. Our inference is a section that can pass only so much current; field cuts haven't been checked.
- **The line here is flat**, unlike the rising line in the measured R33 data, and onset doesn't move later at higher Vg as measured.
- **Position matters only on the source side.** At y 0.3–3.0 the level is about 130–140 mA/mm; at y −0.3 about 68, and at y −0.6 and −0.9 between 69 and 121. HighK and SiN differ at y −0.6 (94 and 69), which should not be a deck effect, so these aren't tightly converged.

## Trap memory gives a rising, Vg-independent line

With curves run in the order Vg +1, then −2 upward, traps stay filled, because capture is fill-only.

- **It survives 5 nm (radFine Nov 5, job 49735196).** At y 3.0, 0.3 µm, 4e18, the Vg −1 and −0.5 curves agree within 8% over the whole sweep, from nearly zero at low Vd up to about 500 mA/mm at 10 V. Curves at lower Vg leave that line when the gate limits them (244 at Vg −2, 378 at −1.5). The first +1 V curve doesn't show this; it stays at about 557.
- **A denser site blocks almost completely, then turns on.** At 0.1 µm and 1.2e19, Vg −2 to 0 pass nearly no current to 7 V, then rise together to 129–137 mA/mm at 10 V.
- **Unlike R33, low Vd is dead here.** R33 curves start normally and then drop onto their line. The model has no emission, so it overstates memory. A real device may sit between the two.
- **The earlier standard-mesh results (radFam, job 49606874) agree in kind but not in numbers.**
- **A test on real devices:** the model predicts a strong difference between a first and a repeated sweep, and dependence on Vg order.

## Multiple strikes (radMulti, job 49735488)

61 tasks: 0.1 µm, 1.2e19, 5 nm in each site, both decks, no site under the gate. 8 ran out of memory at 4 GB (mostly 4–5 sites). 13 stopped at the current limit. All 33 tasks with 1 or 2 sites reached 10 V, against 7 of 25 with 3 or more; 3 of the large tasks have no data.

| Sites | Vd/Id at 0.25 V (Ω·mm, mean) | Spread across sets | Vd at the current peak |
|---|---|---|---|
| 0 | 2.25 | | |
| 1 | 3.46 | 3.44–3.52 | 0.75 V |
| 2 | 4.56 | 4.53–4.60 | 1 V |
| 3 | 5.62 | 5.60–5.66 | about 1.5 V |
| 4 | 6.68 | 6.65–6.71 | 1.5–2 V |
| 5 | 7.73 | 7.70–7.76 | about 2 V |

- **Resistance simply adds:** +1.21 Ω·mm for the first site, then +1.05–1.09 for each more, whatever the location or deck. So in this 2D model the low-Vd resistance counts strikes.
- **Extra sites don't lower the current limit.** The peak stays at about 130–139 mA/mm from 1 to 5 sites. It just takes more Vd to reach it. Where the runs reach 10 V, the level is 100–140, or lower with source-side sites.
- **No separate step per strike can be claimed.** The dips at higher Vd are the same kind as those that shrink with the mesh.
- **Caveat:** each site spans the whole device width and is far denser than TRIM gives at 1e7 cm⁻². This shows how sections combine, not what a real fluence does.

## Partial width (2026-11-05, no solver)

`analysis/radPartialWidth.py`: Id_total = f·Id_damaged + (1−f)·Id_undamaged, with parallel columns and no current spreading between them. At 1e7 cm⁻² about 93 ions land on the 200 µm device, and one 0.16 µm track covers 0.08% of the width, so 7.5% if every track has its own column.

| Columns damaged | 0.3 µm, 4e18: resistance, Id(10 V) | 0.1 µm, 1.2e19: resistance, Id(10 V) |
|---|---|---|
| 0.08% (one track) | 1.000, 1.000 | 1.000, 0.999 |
| 7.4% (all tracks) | 1.016, 0.967 | 1.027, 0.931 |
| 20% | 1.045, 0.910 | 1.075, 0.815 |
| 50% | 1.121, 0.775 | 1.212, 0.537 |
| 100% | 1.274, 0.550 | 1.538, 0.074 |

- **Isolated tracks can't move the device much.** One track changes the current by at most about 0.1%, and all tracks by 3–7%. Even a column that passes nothing gives only +8% resistance at 7.5%.
- **So an abrupt step can't be one track switching.** A step's size is the fraction of the width that switches. The measured steps are many times what one track's column could give, and larger than all the tracks together, which needs damage or switching that spreads across a large part of the width, or a measurement effect.
- **Limits:** this leaves out current spreading, which would shrink the effect further, and lateral spread of damage under bias, which would enlarge it. 0.16 µm is the estimate from [[critical-strike]].

## Trap emission (radEmit, job 49834170, 2026-11-05)

Crude levers, with no time constant: `emitFrac` releases a fraction of the excess charge per capture. SiN, 5 nm in the site, Id–Vd at Vg +1 V. 15 tasks, no crashes; 11 stopped before 10 V.

| Site | Fill-only, 10 V | With `emitFrac` 0.01 to 1 |
|---|---|---|
| y 3.0, 0.3 µm, 4e18 | smooth, 557 | same to about 7 V (574 at 7 V for 0.3 and 1), wiggles of 15–26 at 0.01–0.03, solver stops at 7.5–8 V for 0.1 and above |
| y 1.5, 0.3 µm, 8e18 | about 240 | same limit near 243, solver stops at 2.25–3.75 V |
| y 1.5, 0.1 µm, 1.2e19 | about 130 | level 120–150, with single-point spikes to 12–38 that recover at the next point |

- **No clean step onto a lower line.** The current limit doesn't move with emission. The spikes recover at once, so they look numerical.
- **Removing memory makes the solver stop sooner**, so what lies past those points is unknown. A last drop of about 45 mA/mm just before stopping at site A hasn't been followed.
- **`emitRest` had a bug:** it left TeTrap hot from the previous curve, which refilled the traps at the next capture. Those 6 tasks were cancelled and rerun with the fix.

### Release at rest (radEmit2, job 49853997, 8 tasks, no crashes)

SiN, 5 nm in the site, all reached 10 V. Curves run in the order Vg +1, −1.5, −0.5, +0.5, with electrons cold at rest. Id in mA/mm.

| Site, released | Vd 0.25 V (Vg +0.5) | Vd 4 V | Vd 10 V | Shape |
|---|---|---|---|---|
| A (y 3.0, 0.3 µm, 4e18), none | 0.0 | 285 | 554 | rising line, same for all Vg until the gate limits it |
| A, 50% | 83 | 527 | 560 | near normal |
| A, 90%, 99% | 86 | 539–541 | 558–560 | normal |
| B (y 1.5, 0.3 µm, 8e18), none | 0.0 | 0 | 152 | blocked to about 6.5 V, then a shared rising line |
| B, 50% | 18 | 242 | 250 | low Vd depressed, smooth rise to the limit |
| B, 90% | 66 | 236 | 250 | normal low Vd, at limit by 2 V, drop near 5.5 V, recovers by 10 V |
| B, 99% | 66 | 247 | 242 | normal low Vd, shallower drops near 7–8 V |

- **Trap memory holds with cold electrons:** the rising, Vg-independent line is not from the stale TeTrap.
- **Low Vd switches between dead and normal somewhere under 50% released.** radEmit3 then tested 10-30% (below); 30-50% is untested.
- **Site B's drops (24–52 mA/mm per point) don't count yet.** They come at about the same Vd for every Vg, return to the same limit rather than settling on a lower line, and look like the wiggles already seen at this density. Measured onset moves with Vg; these don't. The 2.5 nm check (radEmit3) found they persist (below).

## Refined position map (radMap2, job 50128864, 56 tasks, no crashes, 2 stopped before 10 V)

Figures: `figures/rad/placement_4e18.png`, `figures/rad/placement_8e18.png`. One 0.3 µm site, 5 nm, hotEb 0.5, Vg +1 V. The 4e18 map is clean; the 8e18 map isn't settled.

| Site | 4e18: ΔVth, gm, Ron, Id(10 V) | 8e18: ΔVth, gm, Ron, Id(4 V) |
|---|---|---|
| Under the gate | +1.96, 0.59, 1.32, 0.38 | +2.74, 0.50, 2.00, 0.20 |
| y −0.3 | 0, 0.78, 1.28, 0.50 | +0.03, 0.22, 1.80, 0.25 |
| y 0.3 | 0, 0.89, 1.29, 0.50 | −0.02, 0.64, 1.84, 0.26 |
| Elsewhere | 0, 0.86–0.92, 1.27–1.29, 0.53–0.55 | −0.01, 0.72–0.86, 1.75–1.81, 0.24–0.28 |

- **Three zones at 4e18:** under the gate, its two neighbours, and everywhere else. Steps are 16 mA/mm or less, and the decks agree.
- **At 8e18, drain-side curves drop by 30–120 mA/mm at about 7–8.5 V, and the source side doesn't.** Size and Vd differ between decks and positions. At y 1.5 a drop near 9.5 V stayed about the same at 2.5 nm (60 against 65 mA/mm, radEmit3), so these may not all be numerical. Unresolved.

## Gaussian traps do collapse on a fine mesh (radGauss, job 50128863, 2026-11-07)

Figure: `figures/rad/gauss_mesh.png`. σ 40 nm at the surface, hotEb 1.0, Vd step 0.1 V, Vg +1 V. This corrects the claim above that no abrupt behaviour survives a fine mesh; that was only tested on uniform sites at hotEb 0.5.

| Set | Standard mesh | 5 nm |
|---|---|---|
| 0.30 eV, 5e18, y 1.0 | 154 to about 0.05 mA/mm at 1.5 V, stays down | 157 to 10 mA/mm over 1.2–1.3 V, back to about 150 by 5 V |
| 0.30 eV, 5e18, y 2.4 | 158 to about 0 at 1.7 V, stays down | same drop at 1.2 V, same recovery |
| 0.55 eV, 4e18, y 1.0 and 2.4 | 26 to 0.05 at 0.4–0.5 V | 17 to 0.06 at 0.3–0.4 V, then creeps up (41–51 at 10 V) |

- **The collapse itself survives; its depth and recovery don't.** About 15× at 0.30 eV and about 300× at 0.55 eV, then a recovery.
- **The onset no longer depends on position**, at least between these two sites (1.2–1.3 V, not 1.5 and 1.7 V).
- **The 0.55 eV shape resembles the original collapse target:** sharp drop at low Vd, then creep. That target is at Vg −2; this is Vg +1.
- **The Oct 29 slide's "only the recovery differs":** at 5 nm SiN recovers higher above 6 V (about 180 against 115–123 at 10 V), the reverse of the standard-mesh result.
- **Settled by radGauss2 (next section):** the capture barrier decides it (these use hotEb 1.0, the uniform sites 0.5), the first drop converges at 2.5 nm, and onset barely moves with Vg.

## Converged collapse, and what it needs (radGauss2 job 50148046, radChk2 job 50128862, radEmit3 job 50128200)

All three finished with no crashes. Id in mA/mm, Vg +1 unless stated.

- **The Gaussian collapse is converged.** At 2.5 nm, 0.30 eV drops near 1.2 V to 36 at 2 V and recovers to about 160 by 5 V, matching 5 nm. 0.55 eV drops at 0.3–0.4 V to 0 at 0.5 V, then creeps to 42 at 10 V, again matching 5 nm.
- **The later drops are not converged.** HighK, 0.30 eV, 5e18 at y 1.0: on 5 nm (radGauss) two drops at 7.2–7.8 V (166 → 145) and 8.2–9.1 V (147 → 120); on 2.5 nm (radGauss2) one drop at 7.8–9.1 V (168 → 130). Id at 10 V is the same (123 and 124).
- **The capture barrier decides it.** The same Gaussian at hotEb 0.5 (the final model's value) loses only 25 mA/mm at 1.8 V, with no collapse. A wider Gaussian (σ 0.1 µm, more charge) at hotEb 1.0 collapses at 1.4 V to about 0 and stays below 4 by 10 V.
- **Onset barely moves with Vg** (SiN, 0.30 eV): 1.4 V at Vg −1.5, 1.3 V at −0.5 and 0, 1.2–1.3 V at +1. The level after recovery is the same at every Vg, 178–180 at 10 V. That shared, gate-independent level resembles R33. R33's onset moves later at higher Vg; this one doesn't.
- **The deck contrast survives a fine mesh** (biased, 10 nm over y 0.3–2.0): HighK 952 at 10 V, no collapse (standard mesh 953); SiN one site 503 (standard 500). The difference comes from where the stress field puts damage, not from the mesh (pre-fix, not rerun). On the fixed contact the refit Nov 11 model gives the same contrast: SiN 376 → 223 mA/mm at 1.5-2.0 V, HighK flat at 955 mA/mm at 10 V (fpFixScaleEB1 52223190, [[fp-contact-fix]]).
- **Site B's drops (8e18, hotEb 0.5) persist at 2.5 nm:** 38–102 mA/mm at 5–9.75 V depending on Vg, and they recover within a volt or two. Real, or at least not removed by refinement, but they're dips rather than drops onto a lower line.
- **Partial release at rest (5 nm):** site A at 10–30% released starts low and rises smoothly to the limit, with no drop. Site B at 10–20% is blocked to 3–4 V, then rises. Site B at 30% and Vg +0.5 drops from 251 to 79 at 7.5 V and then rises (92, 103): the closest thing to R33's shape so far, but one curve, and at a density where dips are common.

## Open

- Release between 30 and 50% (radEmit3 covered 10-30%).
- Whether the later Gaussian drops (7-9 V) converge below 2.5 nm.
- What produces abrupt steps in the measured curves, since neither the 2D sites nor isolated tracks do. The 28 V strike search continues this in [[step-search-28v]].

Related: [[rad-model]], [[ron-increase]], [[rad-literature]], [[critical-strike]], [[mesh]], [[hot-electron-capture]], [[step-search-28v]], [[fp-contact-fix]].
