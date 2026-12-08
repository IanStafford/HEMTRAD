---
title: 3D strike sweep (plan)
tags: [model, plan, 3d, strikes]
date: 2026-12-07
source: Ian 2026-12-05 ("we accept the [2D] results ... a sweep of 3d strikes to find locations, depth, etc. maybe multiple 1/2 width strikes"); drafted by workflow wf_26bee5ca-f48 (4 read-only surveys, 2 drafts, a merge, a red-team review), checked by wf_12b8a894-68e (facts, feasibility, science and rules) and corrected
---
# 3D strike sweep (plan approved 2026-12-05; under way)

**Status (2026-12-07):** S0-1, S0-2, S0-3, the M maps, G1, G2a (with the G1 cases) and G2b pass. G3: the 3D slice equals FANGS 2D on rectangles to the printed digit, so the 3D code is right; against the triangle references it fails for N1 because of the element type (Results so far). **Ian (Dec 7): the 3D sweep is read against FANGS 2D on rectangles.** The Vd-step series showed that the collapse depth is set by p = Vd_step / fillIters; **Ian chose a p-convergence series** (FLOOXS pConv 54551690 on triangles, FANGS on rectangles) and **holds stage 1** until it is read. Stripe currents are skipped for now (Ian, Dec 7). Stage 1 (batch C) waits for the G2/G3 results and Ian's approval. Ian's decisions are at the end.

## Why, and what 3D can show

The 2D results are accepted (Ian, 2026-12-05). With field-scaled strikes on the 28 V stress, SiN drops once and HighK stays flat. The first SiN drop holds on the library, 5 nm and 2.5 nm meshes. The single-strike second drop does not, so 2D gives no staircase ([[step-search-28v]]). The fs2p5 check (2026-12-06) adds: onsets are the same on all three meshes, and a near-full collapse (the 2-strike and 0.40 eV cases, and by analogy B) has a converged size, but a partial drop like A's (the 1-strike case, y 0.55 at 8e17) gets shallower from 5 to 2.5 nm (105 → 90 mA/mm). Stage 1 therefore reads onsets and drop counts (fs5 and fs2p5 agree on both below 10 V); A's drop size in 3D, with 5 nm at the strike as on fs5, is at least 14% too deep (the fs5 → fs2p5 change) and 20-31% too deep if the extrapolation to 72-84 mA/mm holds (inference).

A 2D strike spans the whole gate width. The 3D question is what happens when a strike covers only part of it:
- its position y along the channel;
- its depth x;
- the fraction f of the width it covers;
- several half-width strikes together.

**Geometry.** The run is a slice of width W with reflecting side walls. A strike over z 0..fW is therefore a row of stripes of width 2fW with period 2W.

**Measure.** A partial drop is hard to see in the total current, because the undamaged part of the width keeps rising through the drop. On the accepted 5 nm curves, the parallel-column estimate gives only a 23 mA/mm drop at f 0.5, and at f 0.25 the drop falls below the 8 mA/mm rule. The 3D runs are therefore judged by three things:
- **The effective switched fraction** f_eff(Vd) = (Id_N0 − Id_3D) / (Id_N0 − Id_full). Id_N0 is the band with no strike and Id_full the full-width strike, both on the same mesh and stress. It is used only where the denominator is at least 20 mA/mm.
- **The onset Vd.**
- **The current per z stripe:** Jn,y integrated over depth at a y cut in the drift, for each z. It shows directly whether the struck stripe drops and whether its neighbour takes over. Skipped for now (Ian, 2026-12-07: FANGS exposes only contact currents); the multi-strike cases are read from the contact current, f_eff and the z profiles, and stripes are reconsidered if stage 1 shows a staircase.

**What each picture predicts.** The 2D mechanism: a damaged pocket switches once about 0.5 V sits across it ([[step-mechanism]]).

| | Picture | Signature in 3D |
|---|---|---|
| H0 | the 3D model equals 2D | a z-uniform strike reproduces the 2D curve |
| H1 | parallel columns | f_eff ≈ f at every W; onset as in 2D |
| H2 | current spreading: the undamaged neighbour holds the pocket below 0.5 V | f_eff < f, rising with W; later onset |
| H3 | the collapse spreads sideways | f_eff > f; trap fill and 2DEG depletion spread far past the strike edge (≫ 30 nm) |
| H4 | staircase from partial strikes | two half-width strikes in opposite halves, with separate 2D onsets, each drop their own stripe at their own Vd; this needs W large next to the coupling length λ_z |
| H5 | position and depth | the 2D y and depth maps carry over, weighted by f_eff |

**Prior (old FP box, plain rods, FANGS, Nov 19).** A 3e18 rod (σ 40 nm) at y 0.8 µm in a 0.5 µm slice, with no stress damage. At 4 V the current was 758 mA/mm with the rod over the full width, 876 over half and 885 over a quarter. A half-width rod acted almost like no rod, which points to H2 at small W. This is not the accepted model; it is the reason the W scan matters.

## Route

**3D runs: FANGS on HPG.**
- FANGS is Ian's private Python port of FLOOXS. Its tree `fangs-3af77fc` has the brick-gradient fix and STRUMPACK, and it is already built on HPG.
- Measured (track only): 136k / 187k / 356k points ran to 6 V in 1.0 / 1.5 / 6.8 h at 11 / 15 / 35 GB, with no bisections.
- The HEMTRAD-FANGS agent does the work in its own project (`~/HEMTRAD-FANGS`). This repo never holds FANGS code. Curves come back as CSVs to `data/rad3d_fangs/`, as on Nov 18.
- HPG's stock FLOOXS gets 3D gradients wrong ([[flooxs-builds]]). A brick-fixed FLOOXS on HPG would have only BiCGSTAB above about 50k points: 4-25× slower, and at 356k points (W 1, track only) it gave up at 1.75 V. It is the fallback.

**2D (stresses, references, maps): stock FLOOXS through `sweeps/radIV.slurm`,** as now.

**Independent 3D check: brick-fixed FLOOXS on the workstation** (`~/flooxs-brickfix`), on one small coarse case (G4 below).

**Stress: no 3D stress ramp.**
- No 3D stress has reached 28 V. The furthest was a 3 V ramp on a 3-plane slice (Nov 17), and a full ramp would take about two weeks.
- None is needed. The stress comes before any strike, so with reflecting walls it is uniform along z.
- A loaded state carries only the four fields that place damage: Estress, EstressT, EstressNE and ElecStress. DevPsi, Qfn and Qfp are zeroed (`drivers/radIV.tcl:345`), and the traps start at rest.
- So each deck gets one FLOOXS 2D 28 V stress on the 3D mesh's (x, y) lines, and its four fields are copied onto every z plane. FANGS `stress_load` matches nodes by (x, y) and refuses any node it cannot match.

**Mesh "c3d"** (the same x and y lines in the 2D stress, the 2D references and every 3D plane):
- **x:** buffer 1.5 µm (`bot2d`/`bot3d` 1.5), 97 x lines.
- **y:** `yCoarse` 2; 5 nm over y 0.42-0.71 µm, with 5 nm lines at 0.48 and 0.49 to cancel the 10 nm the DrainT line sets at 0.485 (as fs5 does); then 6-9 nm up to the rightFP line at 0.725, which keeps the deck's 20 nm, 18-20 nm cells beyond it, and 10 nm again only at 0.90. That is 239 y lines, 23.2k points per plane. So strikes beyond about y 0.67 reach coarse cells; the M1 points y 0.70 and 0.725 run on the fs5 state instead (Ian, 2026-12-05).
  - The 3D strike positions are kept within y 0.485-0.65, so every strike ± 2σ sits on 5 nm.
  - 5 nm, not 10: after the first drop, the library mesh (10 nm at the strike) and fs5 differ by 12-17% at 1.5-4 V, and the 0.40 eV case by 2-3× at 12 V. From 5 to 2.5 nm (fs2p5, 2026-12-06) the onsets stay, the 1-strike drop shrinks by 14%, and the level after a full collapse moves by 6.5-12% with 2 strikes (3-12 V) and by 11-17% (2-3 mA/mm) at 3-4 V with the trap 0.40 strike.
- **z:** a z line of 15 nm at each strike edge, graded by FLOOXS (ratio ≤ 1.5) to the walls. The walls need no refinement (see C1). Plane counts from FLOOXS's line rule: 9 / 13 / 15 / 19 / 21 at W 0.25 / 0.5 / 1 / 2 / 4. That gives 0.21 / 0.30 / 0.35 / 0.44 / 0.49M points.
  - Far from the edge the z spacing grows to 0.3-1 µm at W 2-4. That is enough for the stripe currents and f_eff. A sideways front (H3) would be checked with the halved-z case S2-7.
  - S0-2 confirms these counts by building the meshes.

**Bias:** Vg +1 V, Vd 0-4 V in 0.1 V steps (the step of the accepted runs, which went to 12 V). Every first drop is at 0.4-1.7 V. A case with a step near 4 V is extended to 6 V.

## Code changes (all new options off by default)

**HEMTRAD** (branch `r3d`, merged after the regression):
- **C1, strike entry** (`StrikeSum`, `drivers/radIV.tcl:781`).
  - `damGauss` / `damGaussF` entries take either the old `{y x σ N}` or `{y x σ N zlo zhi σz σx}`.
  - **z profile:** ½[erf((z−zlo)/(√2 σz)) − erf((z−zhi)/(√2 σz))].
  - **Walls:** a limit on or beyond a side wall (zlo ≤ 0 or zhi ≥ W, or written `*`) is not an edge, because the wall mirrors the strike. Its erf term is set to ∓1, so the strike is at full strength up to the wall, and z 0..W is exactly 1. Away from the walls the profile integrates to zhi − zlo, and two strikes that touch sum to 1.
  - **Spot:** zlo = zhi = z0 is a single ion-track-like column, exp(−(z−z0)²/(2σz²)).
  - **Depth:** σx is a separate depth width.
  - **2D:** only the 4-element form (or `*` limits) is allowed, and it builds the same sel string as today.
  - Also drop `damRod` from `NeedsStressField` (`:550`). damRod is never field-scaled, and only `stressSkip` reads that check, so no result changes.
- **C2, state checks** (`StateStamp` / `CheckStateInfo`, `:356-396`).
  - Before C2 only the stress Vd and Vg, the deck and the FP box were compared, and `meshY` was recorded but not compared (done, c7e7486).
  - Also compare `meshY`, `occSafe`, `deviceDim`, `bot2d`/`bot3d`, `yCoarse`, `passMat`, `W3d`, `meshZ` and `zSpac0`/`zSpac1`, skipping any key a file lacks.
  - `rfdevice3d.tcl` also checks `passMat`, as `rfdevice.tcl` does.
- **C3, `analysis/rad3d.py`:** f_eff, onset, the parallel-column curve, stripe currents, z profiles and figures; plus the c3d mesh strings in `analysis/radparams.py`.

**HEMTRAD-FANGS** (private, done by its agent; the port spec is sent from here: [[fangs-port-spec]]):
- **Geometry:** the fixed FP box (FANGS `fp_box` lever, built 2026-12-07 in HEMTRAD-FANGS 4eb8d58; fixed-box pre curves match fpFixPre to 1.4e-7).
- **Strikes:** field-scaled `damGaussF` strikes in the C1 format.
- **The accepted model's levers:**
  - the calibration (`radparams.CAL`);
  - band damPeak 2e17 (3e17 in the 0.40 eV cases), E⁴ at damEref 5e5 V/cm, for y ≥ 0.30 µm and x 0-0.05 µm, damMax 1e20;
  - strikes 8e17 × (E/5e5)^gaussFieldMF with gaussFieldMF 4;
  - trap level 0.30 / 0.40 eV;
  - hot-electron capture, fill-only (hotEb 1.0, hotTau 1e-14);
  - occSafe 1;
  - dam2 5e17 at x 0-0.014 µm, y −0.125 to 0.125 µm;
  - surfCharge −4e11.
- **Stress:** a converter from the plain-text FLOOXS `.str` to its `stress_load` `.npz`.
- **Mesh:** the c3d lines.
- **Outputs:** z profiles (2DEG n, trap fill at x 0.008 µm, Te, Ey); VTK at chosen Vd (current per z stripe dropped 2026-12-07).
- **Where runs write:** an HPG-home project copy, because `/blue` is full. The 3D job script sets `ulimit -c 0`: a core from a 32-160 GB task would fill the home quota.
- **Regression:** FANGS's own 2D comparison against FLOOXS on the accepted cases.

## Validation ladder

A failed gate stops the ladder. Fixes are solver-side only (CLAUDE.md §5).

| Step | Where | What | Pass |
|---|---|---|---|
| S0-1 regression | HPG, 2D | the radIV set of `params_cleanupVerify.txt`, plus a stress save → load pair and a load on a mismatched `meshY` | `cleanupCompare.py` byte-identical against 54247315 / 54300382, except the new keys in the state `.txt` files; the mismatched load must fail |
| S0-2 build | local | build c3d in 2D, and the 3D meshes (brick fix, no solve) | point counts as above, ± 10% |
| S0-3 transfer | local | a short FLOOXS 2D stress on c3d, converted, then loaded by FANGS into a 3D slice | damage at rest equals FLOOXS 2D to 1e-6 on every plane |
| S0-4 stress | HPG, 2D | c3d 28 V stress, SiN and HighK (2 tasks) | reaches 28 V; a stall is resumed as fxFsMeshResume did |
| M maps | HPG, 2D, existing fs5 states | full-width single strikes. M1, y: 0.45 / 0.485 / 0.50 / 0.55 / 0.60 / 0.65 / 0.70 / 0.725 µm. M2, depth: x0 0 / 0.008 / 0.016 / 0.03 / 0.05 µm with σx 0.01 µm at y 0.55. M3, density: y 0.485, 0.60 and 0.65 at 1.6e18 and 3.2e18 | the (y, N) pairs that drop at full width, which sets the 3D positions. A pair A, B (default A = y 0.55 at 8e17) that each drop alone, with drop intervals that do not overlap, and with a drop of at least 8 mA/mm in each one's f 0.5 parallel-column curve ½(Id_N0 + Id_X). A+B at full width is recorded (2D strikes at y 0.47-0.65 have so far acted as one pocket) |
| G1 | HPG, 2D | FLOOXS on c3d: pre-irradiation; N0 and N1; N0 and N1 at 0.40 eV (band 3e17); A, B, A+B; HighK N0 and N1 | N1 onset within 0.1 V of fs5 and drop within 15%; the 0.40 eV N1 collapses at 0.4-0.7 V as on fs5; HighK flat; N0 within 2% |
| G2a | HPG, FANGS 2D, UMFPACK | the G1 cases | within 0.1% away from the drops, same onset step, within 5% or 3 mA/mm after them |
| G2b | HPG, FANGS 2D | STRUMPACK against UMFPACK on the same cases (STRUMPACK's first run through a collapse) | as G2a |
| G3 | HPG, FANGS 3D | z-uniform (`* *`) pre-irradiation, N0 and N1 at W 0.25; pre-irradiation at W 1 | within 1% of G2 to 3 V and 1.5% above (the old rod check gave 0.989-0.995 at 3.25-4 V), floor 3 mA/mm; same onset step; drop within 10%. W 1 within 0.2% of W 0.25 |
| G4 | local | brick-fixed FLOOXS 3D (BiCGSTAB) against FANGS 3D on a coarse slice (bot3d 1.0, yCoarse 3, W 0.5, about 13 planes). Half-width plain strike (no stress needed), to Vd 1 V | TrapN equal at every node; Id within 0.5% |

## Sweep

**Defaults:**
- SiN, `damGaussF` 8e17 × (E/5e5)⁴, band 2e17, trap 0.30 eV;
- y 0.55 µm, x0 0, σ = σz = 30 nm.

f is the struck fraction of the width, starting at the z = 0 wall. The 0.40 eV cases use band 3e17, as in 2D.

**Stage 1** (decisive, 5 tasks). Submitted together as batch C once the gates pass and Ian approves it.

| ID | Case | W (µm) | Tests | Reference |
|---|---|---|---|---|
| S1-1 | N1, z 0..W/2 | 0.25 | H1-H3 at small W | N0, N1 |
| S1-2 | N1, z 0..W/2 | 1 | W trend | N0, N1 |
| S1-3 | N1 at 0.40 eV (band 3e17), z 0..W/2 | 1 | does half a full collapse collapse? | N0, N1 at 0.40 eV |
| S1-4 | A over z 0..W/2, B over W/2..W | 1 | staircase (H4), read from the contact current and z profiles (stripes skipped, Dec 7) | A, B alone |
| S1-5 | A and B both over z 0..W/2 | 1 | H4 control: one stripe, two strikes | A+B |

After stage 1: a progress entry and a notification with f_eff, the onsets and the stripe currents. Ian then picks from stage 2.

**Stage 2** (menu, 16 tasks; Ian picks):

| ID | Case | W (µm) | Answers |
|---|---|---|---|
| S2-1 | S1-2 at W 0.5, 2 and 4 | 0.5-4 | the coupling length λ_z |
| S2-2 | f 0.25, 0.75, and a spot at the wall | 1 | f_eff against f |
| S2-3 | half-width strikes at the M positions that drop at full width (head drain edge 0.485, 0.60, 0.65), each at its M3 density | 1 | **location** |
| S2-4 | depth x0 0, 0.016 and 0.03 µm with σx 0.01 µm | 1 | **depth** |
| S2-5 | S1-4 at W 2 (or ≥ 2 λ_z) | 2 | staircase at larger W |
| S2-6 | three strikes, one third of the width each, read from the contact current and z profiles (stripes skipped, Dec 7) | 1.5 | three steps? |
| S2-7 | the conclusion case with the z spacing halved | as the case | z convergence; runs before any conclusion. y convergence rests on the 2D mesh check |
| S2-8 | HighK N1, z 0..W/2 | 1 | does HighK stay flat? |

**Stage 3** (optional, only if stages 1-2 point to it): plain strikes, the other strike law.
- Settings from the plain-strike pack: band 6e17, trap 0.40 eV, 7e18 at y 0.8 µm, σ 40 nm.
- Both decks: full width at W 0.25, half width at W 1.
- They need a c3d variant with 5 nm over y 0.72-0.88 and its own two stresses.

## Cost

**Model.** STRUMPACK at 8 threads, fitted to the measured runs: 10.9 s per Newton step at 218k points, scaling as N^2.3. Memory is about 5.5 GB plus 16 B per factor nonzero, with the nonzeros growing as N^1.8.

| W (µm) | Points | s per Newton | RSS | h per 0-4 V curve | Ask |
|---|---|---|---|---|---|
| 0.25 | 0.21M | 10 | 17 GB | 1.4-2.4 | 8 CPU, 32 GB, 12 h |
| 0.5 | 0.30M | 23 | 26 GB | 3.2-5.4 | 8 CPU, 48 GB, 24 h |
| 1 | 0.35M | 32 | 33 GB | 4.4-7.5 | 8 CPU, 64 GB, 24 h |
| 2 | 0.44M | 55 | 47 GB | 7.6-13 | 8 CPU, 96 GB, 2 d |
| 4 | 0.49M | 69 | 55 GB | 9.6-16 | 8 CPU, 96 GB, 2 d |
| 1, z halved (S2-7) | about 0.67M | 144 | 94 GB | 20-34 | 8 CPU, 160 GB, 4 d |

**Newton steps:** 500-850 per 0-4 V curve, from the fs5 SiN 2D collapse runs (506-852 to 4 V; 807-1186 to 6 V). Add 50% for 3D bisections.

| Set | Tasks | CPU-h |
|---|---|---|
| FLOOXS 2D: S0-1, S0-4, M, G1 | about 45 | about 170 |
| FANGS 2D: G2a, G2b | about 26 | about 150 |
| G3 | 4 | about 120 |
| **Stage 1** | 5 | 250-400 |
| Stage 2 (all 16) | 16 | 1,200-2,000 |
| Stage 3 | 4 + 2 stresses | about 200 |

**Totals:**
- about 850 CPU-h to the stage 1 answer, and about 3,000 CPU-h in all;
- every task fits the 4-day limit, and stage 1 runs at once on ee1-b (5 × 8 CPUs, ≤ 64 GB each);
- these are estimates: G3 gives the first measured 3D time per Newton step on c3d, and the table is updated then.

**Storage:** under 3 GB in the HPG home (23 GB free). That covers CSVs, the 2D states (about 15 MB each) and a few VTK snapshots (about 0.1 GB each), deleted after the rsync. No 3D states are kept.

**Time to the stage 1 answer:** about 1-2 weeks. Most of it is the code changes, the FANGS port and the gates; stage 1 itself takes under a day.

## Risks and fallbacks

- **STRUMPACK diverges in a collapse.** It diverged on 2D stress ramps, which this plan avoids. Try a smaller step, damping and the retries first, then BiCGSTAB at W ≤ 0.5, or a brick-fixed FLOOXS on HPG.
- **G2 fails (FANGS ≠ FLOOXS).** Compare TrapN and the field cuts, and fix the port. Stop before any 3D science.
- **The c3d stress stalls** (fs2p5 stalled at 8 V). Resume with a smaller stress step and deeper retries.
- **Cost over 2× the estimate.** Drop W 4.
- **λ_z not reached at W 4.** The full-device answer (about 93 tracks over 200 µm) is then an extrapolation. W 8 would be one more task of 1-2 days.
- **No checkpoints inside a 3D Id-Vd.** A task that hits its time limit is lost, so the asks above carry a margin.

## Where things go

- **This note** becomes the results note as the stages finish.
- **Figures** in `figures/rad3d/`: f_eff against W and f, stripe currents, z profiles, the two-strike curves, the y and depth map, renders.
- **Run records:**
  - `sweeps/params_r3dRegress.txt`, `params_r3dMap.txt`, `params_r3dG1.txt` (and `params_costLeanLoad.txt` / `params_costLeanStress.txt`) for the 2D runs;
  - FANGS tables stay private and are cited by commit and job ID;
  - `progress.md` entries by case ID.
- **Measured comparisons** stay in untracked notes.

## Decisions for Ian

**Ian's answers (2026-12-05):** every item as recommended. FANGS on HPG; send the port spec to the existing HEMTRAD-FANGS session; C1-C3 on branch `r3d`; copy the 2D stress (from the lean mesh, which is now the 2D reference); 5 nm; Vd 0-4 V; stage 1 as listed; stage 3 only if stages 1-2 point to it; batches A and B approved, ask before C, D and E; the Dec 4 deletion list approved.


1. **Simulator for 3D.** Recommended: FANGS on HPG, run by the HEMTRAD-FANGS agent, with FLOOXS for every 2D reference and the local cross-check. It is the only fast solver on HPG with correct 3D gradients. The alternative is a brick-fixed FLOOXS built on HPG with BiCGSTAB: 4-25× slower, and it gave up at W 1.
2. **The FANGS port-up:** fixed box, field-scaled z-limited strikes, the accepted levers, the stress copy, stripe currents, runs in the HPG home. Approve it, and say whether to message the HEMTRAD-FANGS session or start one.
3. **C1-C3 on HEMTRAD main.** Recommended: approve. No existing lever gives a field-scaled strike over part of the width.
4. **Stress.** Recommended: copy the 2D 28 V stress onto every z plane (exact by symmetry). The alternative, a 3D ramp, has never reached 28 V and would take about two weeks.
5. **y mesh at the strikes.** Recommended: 5 nm. 10 nm has 17% fewer points (about a third less time per 3D task), but is 12-17% off after the drop.
6. **Bias.** Recommended: Vd 0-4 V in 0.1 V steps. The alternative is 0-12 V, at about 3× the cost.
7. **Stage 1.** Recommended: as listed (5 tasks, W 0.25 and 1). W 0.25 alone would save about 300 CPU-h but gives no W trend.
8. **Stage 3 (plain strikes).** Recommended: only if stages 1-2 point to it. The alternative is to run it with stage 2.
9. **sbatch batches:**
   - A: S0-1, S0-4 and the maps;
   - B: G1-G3 and the FANGS 2D runs;
   - C: stage 1;
   - D: stage 2 as chosen;
   - E: stage 3.
10. **HPG home space:** the 3D runs write there. The Dec 4 deletion list would free about 9 GB, including the merged clean-up worktree in `HEMTRAD-wt`.

**Settled on 2026-12-05 (evening), after the code was written ([[fangs-port-spec]] section 12):**
- **Ian (2026-12-07):** skip the stripe currents for now. FANGS exposes only contact currents, so G2/G3 and stage 1 use the contact current and z profiles; stripes are reconsidered if stage 1 shows a staircase. The port runs in the HEMTRAD-FANGS session (restarted Dec 7).
- **Ian:** M1's y 0.70 and 0.725 run on the fs5 SiN state; M2 runs at both 8e17 and 2.4e18 (2.4e18 matches the standard strike's depth integral); stripe currents cut at y 0.80 only; radIV jobs may run on Milan or Turin.
- **Lead's defaults (engineering):**
  - state checks: an unset lever counts as the deck's default, old files are checked on `occSafe`/`meshY`, and `meshY` is compared entry by entry; no mirror terms at the walls (as specified);
  - z mesh: a midway line between two refined lines (`c3d3`);
  - f_eff over every Vd where Id_N0 − Id_X ≥ 20 mA/mm, with `--from-onset` reported as well;
  - r3dRegress: tasks 0-9 submitted with `params_cleanupVerify.txt` so `cleanupCompare` can be byte-identical; task 11 without LOAD_FAST;
  - r3dMap with `vdCuts` 1; the M2 anchor (task 23) checks C1's 2D path;
  - port-spec items 2-9 at their defaults (a).
- The stub harness of C1/C2 is kept outside the repo in `~/r3d-harness/` (workstation).

## Results so far

**S0-1 (r3dRegress 54373870-54373872, 2026-12-05): passes.** The 10 clean-up tasks under the r3d driver are byte-identical to the baselines 54247315 / 54300382, outputs and normalised logs: `cleanupCompare.py` gives 73 PASS, 0 FAIL. The 2 V save writes C2's new keys, the load of it reproduces the inline Id-Vd byte for byte, and a load with the fs5 meshY is refused. Branch r3d was merged into main (c7e7486).

**S0-2 (local, 2026-12-05): passes.** c3d 3D slices with a half-width edge build without error in 11-36 s and 0.6-1.0 GB. W 0.25 / 0.5 / 1 / 2 / 4 µm give 9 / 13 / 15 / 19 / 21 planes, exactly as planned. They have 189k / 273k / 316k / 400k / 442k VTK points, 21,035 per plane: 0.90-0.91× the grid-point estimates in the Cost table. In a 3D `sel`, the erf z profile matches the formula to 5e-6.

**M maps (r3dMap 54373873, 24 tasks, 5-15 min each, to 6 V; all logs clean).** Full-width 2D single strikes on the SiN lean state (y 0.70 and 0.725 on fs5). A drop is `drop_episodes`, 8 mA/mm hyst. The f 0.5 column is the drop of ½(Id_N0 + Id_X).

| Case | Drop (Vd, mA/mm) | f 0.5 drop |
|---|---|---|
| A = base N1, y 0.55 at 8e17 | 1.0-1.4 V, 283 → 180 | 20 |
| M1 y 0.45 / 0.60 / 0.65 / 0.70 / 0.725 at 8e17 | none (y 0.60 lowers Id: 557 against 813 at 4 V) | none |
| M1 y 0.485 at 8e17 | 1.6 V, 412 → 390 | none |
| M1 y 0.50 at 8e17 | 1.2-1.5 V, 321 → 250 | none |
| M2 8e17 (σx 10 nm), x0 0 / 0.03 / 0.05 | none | none |
| M2 8e17, x0 0.008 | 1.4 V, 361 → 333 | none |
| M2 8e17, x0 0.016 | 0.9 V, 249 → 176 | none |
| M2 2.4e18, x0 0 | 1.2 V, 322 → 232 | 14 |
| M2 2.4e18, x0 0.008 / 0.016 | 0.2-0.3 V, to 0 | 16 / none |
| M2 2.4e18, x0 0.03 | 0.7-1.0 V, 196 → 76 | 24 |
| M2 2.4e18, x0 0.05 | none | none |
| M3 y 0.485 at 1.6e18 | 0.7-1.0 V, 184 → 11 | 55 |
| M3 y 0.485 at 3.2e18 | 0.2 V, to 0 | none |
| M3 y 0.60 at 1.6e18 | 1.0-1.3 V, 268 → 155 | 27 |
| M3 y 0.60 at 3.2e18 | 0.4-0.5 V, 87 → 0 | 26 |
| M3 y 0.65 at 1.6e18 | none | none |
| M3 y 0.65 at 3.2e18 | 1.3 V, 333 → 297 | none |
| M2 anchor (base strike, 8-element form) | identical to A to 6 V | 20 |

- **Position (8e17):** only a narrow band drops at full width, y about 0.49-0.57 µm. That band runs from the T-gate head's drain edge (0.485) to just past the strike default.
- **Depth:** strikes centred at 8-30 nm, around the AlGaN/GaN interface at 15 nm, act most strongly; strikes at 50 nm do nothing.
- **Density:** about 2× extends the dropping band to y 0.60; 4× collapses the channel outright.
- **Pair for stage 1 (the plan's rule):** **B = y 0.60 at 3.2e18.** It is the only mapped strike that drops alone, has a drop interval (0.4-0.5 V) that does not touch A's (1.0-1.4 V), and has an f 0.5 drop of 8 mA/mm or more (26). The runner-up B′ = y 0.485 at 1.6e18 (0.7-1.0 V, f 0.5 55) ends where A starts.
- **G1 (r3dG1 54379369, with costLeanLoad 54341307): passes.** N1 onset as on fs5 (1.0 V), drop within 1%; the 0.40 eV N1 collapses at 0.4-0.7 V; HighK flat; N0 within 2%.
  - **Pre-irradiation:** HighK to 12 V; SiN stops at 10.75 V with the same untrapped two-cycle as the HighK give-ups ([[run-cost]]).
  - **B alone:** collapses to 0 at 0.4-0.5 V.
  - **A+B at full width:** one collapse at 0.3-0.5 V (one pocket).
  - **½(A + B), each on its own half with no coupling:** two steps, at 0.4-0.5 V and 1.0-1.4 V. Stage 1's S1-4 tells which of these 3D gives.
  - **B′ alone:** 184 → 11 at 0.7-1.0 V; A+B′ collapses at 0.5-0.7 V.

**Batch B (FANGS gates, jobs 54530403-54530407, 2026-12-07; judged on the HEMTRAD side by workflow wf_c5f080c9-ee2, four judges each re-checked by a skeptic, and separately by HEMTRAD-FANGS; outputs copied to `results/fangs_r3d/20261207_r3d*`).** All 25 tasks completed with `RADIV DONE`; the only `GAVE UP` lines are the HighK stops at 9.2 / 11.1 V that FLOOXS also has. 3D cost on c3d with STRUMPACK at 8 threads: W 0.25 about 9-10 s per Newton iteration (pre 36 min, N0 1.5 h, N1 2.1 h to 4 V, MaxRSS 16-18 GB), W 1 about 24 s (pre 1.7 h, 36 GB).
- **G2a (FANGS 2D UMFPACK against FLOOXS 54341307): pass.** All 9 curves equal FLOOXS to the printed 7 digits (worst 1 unit in the 7th digit); same drops at the same steps, summary peaks and cuts identical, the HighK retry paths step for step. The G1 part (pre-irradiation, B, A+B, B′, A+B′; FLOOXS r3dG1 54379369) was not submitted, so that part is open.
- **G2b (STRUMPACK against UMFPACK): pass,** identical through every collapse. STRUMPACK is not bit-reproducible run to run (fill differs), at the 1e-7 level.
- **G3 (3D z-uniform W 0.25 against FANGS 2D): pass for pre-irradiation (worst 0.18%), N0 (0.08%) and W 1 = W 0.25 (5e-7); fail for N1.** N1 starts its drop at the same step (1.0 V) but drops deeper: 281.9 → 143.2 mA/mm at 1.0-1.3 V against 283.1 → 179.5 at 1.0-1.4 V in 2D (+34% in drop size, limit 10%); Id is up to 24% low (1.2 V) and still 1.7% low at 4 V. The z profiles are uniform to 8e-11, the damage is identical, and no solve exceeded 6 Newton iterations.
- **The cause is systematic, not noise:** the peak electron temperature rise in 3D is 1.35-1.5× the 2D one from the first 0.1 V step in N0 and N1 (N0 at 4 V: 569 against 496 K), while Id agrees within 0.1%. A deeper collapse follows from the hotter capture. At rest (Vg = Vd = 0) the solved IonAcceptor at x 0.001 µm also differs (+1% at y 0.55, +7.6% at the FP edge). Leading hypothesis: element type. The 2D runs use triangles (`init`), the 3D slice bricks (`init quad nogas`), so the node gradients behind Te (|∇Qfn|) differ; [[3d-plan]] recorded the same Te excess after the brick fix (rod: 450 against 404 K). Test under way: FANGS 2D on rectangles (HEMTRAD-FANGS, local).
- **Element type confirmed (HEMTRAD-FANGS, local, new lever init_2d=quad):** FANGS 2D on rectangles equals the 3D W 0.25 slice to the printed digit in pre, N0 and N1: Id, peak Te, the N1 drop 281.9 → 143.2 and the rest-state IonAcceptor. So the 3D machinery is right, and the G3 gap is the triangle (`init`) vs rectangle (`init quad`) discretisation of the 2D reference. Every FLOOXS 2D result uses triangles.
- **G1 cases in FANGS 2D (r3dG1 54546990, triangles): pass,** equal to FLOOXS 54379369 (largest difference 2.7e-6 mA/mm, where the current has collapsed to about 2e-4); every drop identical, also where LOAD_FAST made the retry path differ.
- **Vd-step sensitivity (HEMTRAD-FANGS, local 2D N1 at Vd_step 0.05):** the drop becomes 287.6 → 235.1 mA/mm instead of 283.1 → 179.5 at 0.1 V, so the collapse depth also moves with the Vd step, by more than the 3D-2D gap. Known qualitatively ([[retry-bisection]], [[run-cost]]: post-collapse Id depends on step history); first quantified on the current model.

**p-convergence series (2026-12-07; pConv 54551690 on triangles, FANGS r3dPquad 54551704 on rectangles; figures `figures/rad/fpfix/pconv_series.png`, `pconv_tri_quad.png`).** Strike A's (N1) full-width drop shrinks to a residual dip (rectangles 139 / 55 / 29 mA/mm at p 0.025 / 0.00625 / 0.0016, extrapolated about 16-20), so a half-width A would measure a protocol artifact. Strike B keeps an abrupt fall of about 90 mA/mm at 0.38-0.41 V at every p on both element types (depth and recovery not converged); the 0.40 eV strike falls steeply at 0.43-0.47 V. On rectangles at p 0.00625, B's and the 0.40 eV strike's onsets and fall sizes match p 0.0016 within about 0.01 V and 4 mA/mm. 3D cost scales with Newton iterations, about 1.8x per halving of the step. Stage 1's strike choice and p are with Ian.

## First steps (done)

Branch r3d written and merged (c7e7486, Dec 5); batch A Dec 5; port spec sent (to HEMTRAD-FANGS on Dec 7); S0-3 passed Dec 7; batch B submitted Dec 7.

Related: [[fangs-port-spec]] (what FANGS must build, levers, output contract, gates), [[3d-plan]] (FLOOXS 3D support, the brick-gradient fix, the Nov 12-18 runs), [[step-search-28v]], [[step-mechanism]], [[damage-region-map]], [[critical-strike]], [[damage-model]], [[levers]], [[mesh]], [[flooxs-builds]], [[stress-library]], [[hpg-workflow]].
