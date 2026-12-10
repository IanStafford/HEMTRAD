---
title: 3D strike sweep (plan, stage 1 and stage 2 results)
tags: [model, plan, results, 3d, strikes]
date: 2026-12-10
source: Ian 2026-12-05 ("we accept the [2D] results ... a sweep of 3d strikes to find locations, depth, etc. maybe multiple 1/2 width strikes"); drafted by workflow wf_26bee5ca-f48 (4 read-only surveys, 2 drafts, a merge, a red-team review), checked by wf_12b8a894-68e (facts, feasibility, science and rules) and corrected; stage 1 re-targeted from the checked batch read of 2026-12-08 (workflow wf_accb8cb6-87c); Ian's decisions and the submitted jobs from progress.md 2026-12-08 10:13-10:19; the Dec 8 checks (scale, Vg −2 V) and decisions D-F from progress.md 2026-12-08 14:03-14:08 (checked read wf_d4a010bb-b7c; Ian chose D1, E1, F1; convFol 54680029, FANGS r3dFolQ 54680074), their reads and Ian's decisions G1 / H1 / I1 (progress.md 15:32-15:48); stage 1 runs and logs from progress.md 2026-12-08 22:10 and 2026-12-09 17:06; the stage-1 checked read (workflow wf_d2964947-5d7, analyst + skeptic recompute; progress.md 2026-12-09 22:39) and its figure figures/rad3d/stage1.png (analysis/plot_r3dStage1.py); the stage-2 checked read (workflow wf_055b6a20-be9; progress.md 2026-12-10 14:17) and its figure figures/rad3d/stage2.png (analysis/plot_r3dStage2.py)
---
# 3D strike sweep (plan approved 2026-12-05; stage 1 read 2026-12-09; stage 2 read 2026-12-10, two runs still going)

**Status (2026-12-10):**
- **Gates:** S0-1, S0-2, S0-3, the M maps, G1, G2a (with the G1 cases) and G2b pass. G3: the 3D slice equals FANGS 2D on rectangles to the printed digit, so the 3D code is right; against the triangle references it fails for N1 because of the element type (Results so far). **Ian (Dec 7): the 3D sweep is read against FANGS 2D on rectangles.**
- **p series and 2D batch: done and read.** p = Vd_step / fillIters (fillIters 4) is the drain voltage added per fill pass; every result before Dec 7 used p 0.025 (0.1 V steps). The series (vdStep 54545785, pConv 54551690, r3dPquad 54551704) and the 2D batch (convBatch 54566907 on triangles, r3dBatchQ 54567288 on rectangles) are read (Dec 7 and Dec 8); Ian adopted the converged protocol for quoted numbers (Dec 7). The 3D-relevant findings are under Results so far; the full tables are in [[p-convergence]].
- **Stage 1 (batch C): complete and read (Dec 9).** 54639707 (S1-1, S1-5) and 54639708 (S1-2, S1-3, S1-4) all reached `RADIV DONE` at 2 V; every task's log was checked (S1-4's three RETRY bisections recovered); outputs are in `results/fangs_r3d/20261208_r3dS1a` and `20261208_r3dS1b`; read with a checked read (wf_d2964947-5d7). Headline (model output, Vg +1 V, R, p 0.00625): **half-width strikes do not fall** (DD 0 for half of B at W 0.25 and 1 and half of the 0.40 eV strike at W 1; step-converged at W 0.25), H1 rejected, H2 supported, and S1-4 (B|B′) gives one whole-width fall, not two steps. Details under Results so far; figure `figures/rad3d/stage1.png`.
- **Damage scale (decision A, Dec 8): A1.** Dense strikes carry the SiN collapse (band 2e17 + B). The damage-scale check that ran alongside (convChk 54639674 tasks 0-2 on T, r3dChkQ 54639706 tasks 0-5 on R) was read on Dec 8: band 1.25e18 also collapses at Vg +1 V. Its 2D checks (decision E1; convFol 54680029 / r3dFolQ 54680074, read Dec 8) found that at Vg −2 V it falls 0.20-0.24 V after the 0.4-0.5 V window (p 0.0016, T-R), so Ian closed the band-only route as a collapse model (decision G1, Dec 8 15:48; [[current-status]]). Stage 1 is unaffected.
- **Vg −2 V check (decision C, Dec 8): done and read** (convChk 54639674 tasks 3-13 on T, r3dChkQ 54639706 tasks 6-16 on R; [[p-convergence]] section 12). B collapses inside the target's 0.4-0.5 V window on T and R, and HighK B stays flat. At p 0.00078 (decision D1, read Dec 8) B's fall is converged and its depth is 3.72-5.25 decades (T-R upper bounds), quoted as is (decision H1). Its recovery after the fall is a stated model limitation (decision I1). These are 2D, z-uniform results.
  - **Bias note for stages 1 and 2:** both ran at Vg +1 V. At the converged 2D protocol (p 0.0016, T and R), B's onset is 0.056 V later and its fall 0.67-0.71 decades deeper at Vg −2 V than at Vg +1 V. So 3D onsets and depths at Vg +1 V do not carry to the target bias (inference).
- **Stage 2 (r3dS2): read Dec 10** (54968356: c75, c90, c95, the tile, S2-7; 54968358: six R references; every log checked; checked read wf_055b6a20-be9). Headline (model output, Vg +1 V, R, W 1 µm, p 0.00625, to 2 V): **a fall comes back between 50% and 75% coverage and deepens with coverage, to at most 0.56 dec at 95%**; **two strikes at different y that tile the width give one fall of more than a decade**, far shallower than a continuous line; parallel columns (H1) are rejected at every coverage. Details under Results so far; figure `figures/rad3d/stage2.png`.
  - **Still running:** S1-3x (54968357_4, to 4 V) and S2-7b (55121350, 17 z planes). HPG is down Dec 15 05:00 to Dec 17 23:59 ([[hpg-workflow]]).
  - **Decided by Ian (Dec 10):** M1 (a 3D set at Vg −2 V before the shutdown, r3dS3: 55131181 and 55131182) and L2 (the paper wording). See Decisions.
- Stripe currents are skipped for now (Ian, Dec 7). Ian's decisions are at the end.

## Why, and what 3D can show

The 2D results are accepted (Ian, 2026-12-05). With field-scaled strikes on the 28 V stress, SiN drops once and HighK stays flat. The first SiN drop holds on the library, 5 nm and 2.5 nm meshes. The single-strike second drop does not, so 2D gives no staircase ([[step-search-28v]]). The fs2p5 check (2026-12-06) adds: onsets are the same on all three meshes, and a near-full collapse (the 2-strike and 0.40 eV cases, and by analogy B) has a converged size, but a partial drop like A's (the 1-strike case, y 0.55 at 8e17) gets shallower from 5 to 2.5 nm (105 → 90 mA/mm). Stage 1 therefore reads onsets and drop counts (fs5 and fs2p5 agree on both below 10 V); A's drop size in 3D, with 5 nm at the strike as on fs5, is at least 14% too deep (the fs5 → fs2p5 change) and 20-31% too deep if the extrapolation to 72-84 mA/mm holds (inference).

**Update (Dec 7-8, [[p-convergence]]):** all of the above was at p 0.025. Under the converged protocol the stress-only band's drop is gone (drawdown 3.6 mA/mm on triangles, 8.0 on rectangles at p 0.00078) and A shrinks to a residual dip (10.9 / 24.2 mA/mm, upper bounds), so a half-width A would measure a protocol artifact. The dense strike B still collapses with a converged onset and fall size. Stage 1 was therefore re-targeted to B and the 0.40 eV strike (Sweep).

A 2D strike spans the whole gate width. The 3D question is what happens when a strike covers only part of it:
- its position y along the channel;
- its depth x;
- the fraction f of the width it covers;
- several half-width strikes together.

**Geometry.** The run is a slice of width W with reflecting side walls. A strike over z 0..fW is therefore a row of stripes of width 2fW with period 2W.

**Measure.** A partial drop is hard to see in the total current, because the undamaged part of the width keeps rising through the drop. On the accepted 5 nm curves (strike A, p 0.025), the parallel-column estimate gives only a 23 mA/mm drop at f 0.5, and at f 0.25 the drop falls below the 8 mA/mm rule. The 3D runs are therefore judged by three things:
- **The effective switched fraction** f_eff(Vd) = (Id_N0 − Id_3D) / (Id_N0 − Id_full). Id_N0 is the band with no strike and Id_full the full-width strike, both on the same mesh and stress. It is used only where the denominator is at least 20 mA/mm.
- **The onset Vd.**
- **The current per z stripe:** Jn,y integrated over depth at a y cut in the drift, for each z. It shows directly whether the struck stripe drops and whether its neighbour takes over. Skipped for now (Ian, 2026-12-07: FANGS exposes only contact currents); the multi-strike cases are read from the contact current, f_eff and the z profiles. Stripes were to be reconsidered if stage 1 showed a staircase; it did not (S1-4 gave one fall). Stage 2 wrote z profiles at each strike-centre y instead (decision K).

**What each picture predicts.** The 2D mechanism: a damaged pocket switches once about 0.5 V sits across it ([[step-mechanism]]).

| | Picture | Signature in 3D |
|---|---|---|
| H0 | the 3D model equals 2D | a z-uniform strike reproduces the 2D curve |
| H1 | parallel columns | f_eff ≈ f at every W; onset as in 2D |
| H2 | current spreading: the undamaged neighbour holds the pocket below 0.5 V | f_eff < f, rising with W; later onset |
| H3 | the collapse spreads sideways | f_eff > f; trap fill and 2DEG depletion spread far past the strike edge (≫ 30 nm) |
| H4 | staircase from partial strikes | two half-width strikes in opposite halves, with separate 2D onsets, each drop their own stripe at their own Vd; this needs W large next to the coupling length λ_z |
| H5 | position and depth | the 2D y and depth maps carry over, weighted by f_eff |

**Verdicts after stages 1 and 2 (Dec 10, Vg +1 V, R; details under Results so far):** H0 rests on G3 and was not retested; H1 rejected at every f tested (0.5-0.95); H2 supported; H3 not seen to 2 V; H4 tested only by S1-4 (one fall at W 1); H5 untested.

**Prior (old FP box, plain rods, FANGS, Nov 19).** A 3e18 rod (σ 40 nm) at y 0.8 µm in a 0.5 µm slice, with no stress damage. At 4 V the current was 758 mA/mm with the rod over the full width, 876 over half and 885 over a quarter. A half-width rod acted almost like no rod, which points to H2 at small W. This is not the accepted model; stage 1 is consistent with it (Results so far).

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
  - Far from the edge the z spacing grows to 0.3-1 µm at W 2-4. That is enough for the stripe currents and f_eff. z convergence is checked at W 0.25 only (S2-7, S2-7b); W 1 is untested in z.
  - S0-2 confirms these counts by building the meshes. In stage 1 the z spacing runs from 15.4 nm at the edge to 51.9 nm at the walls at W 0.25 and from 15.5 nm to 177 nm at W 1.

**Bias:** Vg +1 V. Planned on Dec 5 as Vd 0-4 V in 0.1 V steps (p 0.025, the step of the accepted runs, which went to 12 V). Under Ian's Dec 7 and Dec 8 decisions, stage 1 ran at 0.025 V steps × 4 fill passes (p 0.00625) to 2 V, with one step bracket at p 0.0016 (Sweep). The target bias is Vg −2 V; the 2D check there (read Dec 8) moves B's onset and depth, so stages 1 and 2 at Vg +1 V do not give target-bias onsets or depths (bias note under Status).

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

**Re-targeted strikes (Dec 8).** Same strike law, x0 and σ (σ = σz = σx = 30 nm) as the defaults; band 2e17 and trap 0.30 eV unless stated:
- **B** = y 0.60 µm at 3.2e18;
- **B′** = y 0.485 µm at 1.6e18 (coupling test only);
- **the 0.40 eV strike** = y 0.55 µm at 8e17 on band 3e17, trap 0.40 eV (the 2D "0.40 eV N1"). At full width on R it is a steep but shallow fall (0.61-1.17 dec, T-R upper bounds at p 0.00078), not a collapse.

**Stage 1, re-targeted** (5 tasks, all to Vd 2 V). Proposed on Dec 8 after the 2D batch, approved by Ian the same day (decision B, as proposed), submitted at 10:19 as batch C by the HEMTRAD-FANGS session, completed on Dec 9 and read the same day (checked read wf_d2964947-5d7). T = triangles (FLOOXS), R = rectangles (FANGS init_2d=quad, which equal the 3D slice); the 3D runs are read against R. Results are model output at Vg +1 V on R.

| ID | Case | W (µm) | p | Job / task | Tests | Read against (R) | Result (Dec 9) |
|---|---|---|---|---|---|---|---|
| S1-1 | B, z 0..W/2 | 0.25 | 0.00625 | 54639707 / 0 | H1-H3 at small W | ½(N0 + B), N0, B | no fall (DD 0); f_eff 0.081 just after B's full-width fall, 0.222 at 2 V; soft switch about 1.1 V |
| S1-2 | B, z 0..W/2 | 1 | 0.00625 | 54639708 / 1 | W trend | as S1-1 | no fall; f_eff 0.098 / 0.231; soft switch 0.75 V |
| S1-3 | 0.40 eV strike, z 0..W/2 | 1 | 0.00625 | 54639708 / 2 | does half of the 0.40 eV fall fall? | ½(0.40 eV no-strike + 0.40 eV strike) | no fall; f_eff 0.096-0.098 / 0.422, still rising; soft switch 0.775 V |
| S1-4 | B over z 0..W/2, B′ over W/2..W | 1 | 0.00625 | 54639708 / 3 | coupling test only: one step or two | ½(B + B′) | one whole-width fall, onset 0.525 V, v50 0.628 V (size not quoted) |
| S1-5 | S1-1 repeated | 0.25 | 0.0016 | 54639707 / 4 | step bracket: the p trend of S1-1 | ½(N0 + B) at p 0.0016 | within 0.194% of S1-1 to 2 V: the no-fall result is step-converged |

**Run (Dec 8 10:19 to Dec 9).** Study file `params/r3dS1.csv` in HEMTRAD-FANGS.
- **54639707:** `fangs-r3d/runs/20261208_r3dS1a`, 32 GB, 2 d; task 0 (S1-1, 0.025 V steps, 3.8 h) and task 4 (S1-5, 0.00625 V steps, 11.7 h).
- **54639708:** `fangs-r3d/runs/20261208_r3dS1b`, 64 GB, 2 d; tasks 1-3 (S1-2 12.75 h, S1-3 10.8 h, S1-4 14.9 h; all at 0.025 V steps).
- **FANGS settings:** FANGS 3af77fcf, 3D, STRUMPACK, 8 CPU, LOAD_FAST, fill_iters 4; Vd 0-2 V at Vg +1 V; a 15 nm z line at W/2 (the strike edge); z profiles (zprof) at y 0.55 µm in every task, as in G3, not at the strike-centre y (caveats under Results so far).
- **Logs (every task checked):** all five reach `RADIV DONE` at 2 V with every Vd point (CSV equal to the IDVD log lines); no GAVE UP, error, Tcl or core lines; NEWTON MAX 12 / 6 / 13 / 5 / 27 (S1-1 / S1-5 / S1-2 / S1-3 / S1-4). Only S1-4 has `RETRY D … failed (depth 3)` bisections, three of them (0.675→0.7, 0.95→0.975, 1.7→1.725 V: two −inf dDevPsi/dDevPsi Jacobian entries in AlGaN, in the B′ half and in the B half 39 nm from W/2, and one 50-iteration two-cycle). Each recovered with `device restore` plus TrapFrozen and TeTrap; each bisected interval ran 8 fill passes, so p was locally 0.003125 there, and the first lies inside S1-4's fall.
- **Outputs** rsynced to `results/fangs_r3d/20261208_r3dS1a` and `20261208_r3dS1b` (cores and str excluded).
- Workstation restarts on Dec 8 (09:08) and Dec 9 (16:34) took down the HEMTRAD-FANGS tmux session; it was restarted in tmux `fangs` each time.

**Quoting rules for stage-1 numbers** (from [[p-convergence]] section 10 and the checked read):
- State p and R with every number. Stage-1 numbers are Vg +1 V model output and do not carry to Vg −2 V (bias note under Status).
- **S1-4's fall size is a B′-half protocol number:** B′ is not converged in p (on T its full-width DD is 173 / 120 / 80 mA/mm and its half-width parallel-column step 86 / 60 / 40 at p 0.025 / 0.00625 / 0.0016; on R its DD goes 159.1 → 130.9 from p 0.00625 to 0.0016), so do not quote it, in 2D or 3D. Full-width B+B′ is a separate device, not a coupling bound (Results so far).
- At p 0.00625 half-width steps read about 10% small (½(N0 + B) on R gives 37.9 mA/mm, against about 42 at fine p) and depths on R read 1 decade or more too deep.
- Depths, floors and dips are quoted as a T-R bracket (depths upper bounds at the finest p). The current after a fall is quoted only up to 2 V and marked unconverged.
- Peak Te in 3D is not converged in p: quote it only as "of order 1-2×10³ K after the soft switch", plus the Vd where it first exceeds 450 K.
- S1-5's zprof files: use only the 0.05 V grid (its `%.2f` file names collide; stage 2's do not).

**R references** (Pq = r3dPquad 54551704, BQ = r3dBatchQ 54567288, Sq = r3dS2q 54968358; task numbers after the `/`; values under Stage 2 in Results so far):

| Reference | p 0.00625 | p 0.0016 | p 0.00078 |
|---|---|---|---|
| N0 | Pq/7 | Pq/14 | (N0 does not depend on p) |
| B | Pq/12 | Pq/19 | BQ/3 |
| B′ | BQ/5 | Sq/2 | |
| B+B′ (full width) | BQ/6 | Sq/3 | |
| the tiling partner, y 0.485 at 2.4e18 | Sq/0 | Sq/1 | |
| 0.40 eV strike | Pq/10 | Pq/17 | BQ/2 |
| 0.40 eV no-strike (band 3e17) | BQ/7; Sq/5 to 4 V | Sq/4 | (does not depend on p) |

- All references are 2D quads (UMFPACK, 4 CPU) with the same physics levers as the 3D tasks (checked read). Their retry settings differ (retry_depth 8 or 3, load_iter_limit unset or 50), but no reference retried, so this had no effect. Pq refs, BQ/2-3 and Sq/5 run to 4 V, the others to 2 V.
- No R reference is missing at p 0.00625 or 0.0016 any more. S1-4 itself has no p bracket, so its fall's p dependence stays open.
- The other possible partner, y 0.60 at 2.4e18, has no R runs (T only, at p 0.00625).

Stage 1 was read on Dec 9; Ian chose stage 2 the same day (J1 and all K extras; Stage 2 as approved, below).

**Stage 1 as planned on Dec 5 (superseded by the re-target above; kept for the record).** It used strike A (N1, y 0.55 at 8e17) at p 0.025; in the p series A's drop shrinks to a residual dip.

| ID | Case | W (µm) | Tests | Reference |
|---|---|---|---|---|
| S1-1 | N1, z 0..W/2 | 0.25 | H1-H3 at small W | N0, N1 |
| S1-2 | N1, z 0..W/2 | 1 | W trend | N0, N1 |
| S1-3 | N1 at 0.40 eV (band 3e17), z 0..W/2 | 1 | does half a full collapse collapse? | N0, N1 at 0.40 eV |
| S1-4 | A over z 0..W/2, B over W/2..W | 1 | staircase (H4), read from the contact current and z profiles (stripes skipped, Dec 7) | A, B alone |
| S1-5 | A and B both over z 0..W/2 | 1 | H4 control: one stripe, two strikes | A+B |

**Stage 2** (menu, 16 tasks; Ian picks). Written on Dec 5 around strike A and the p 0.025 maps, before the p series. For S2-3, the dense-strike map at p 0.00625 (Results so far) is the newer source of positions that collapse at full width.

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

**How the Dec 9 options map onto the menu** (costs scaled from stage 1's measured cost, inference; decisions under Decisions for Ian):
- **J1** (coverage and tiling at W 1, about 300 CPU-h) = S2-2 extended to f 0.75 and f 0.9 with B (about 90-120 CPU-h each), plus a tiling case not in the menu: two strikes that each collapse at full width, on complementary halves of W 1 (chosen Dec 9: B over 0..W/2 and y 0.485 at 2.4e18 over W/2..W, whose full-width onset is 0.375 V like B's). It asks how much coverage brings a fall back, and whether tiling the width gives a deep collapse.
- **J2** (about 490 CPU-h) = S2-1: W 0.5 / 2 / 4 at f 0.5, about 80 / 180 / 230 CPU-h (about 10 / 23 / 29 h; 96 GB ask at W 2). It asks where the soft switch moves, whether a fall comes back, and λ_z.
- **J3** = J1 and J2; **J4** = no stage 2.
- **K** holds S2-7 and two runs outside the menu (S1-3 to 4 V; the p 0.0016 R references).
- S2-3, S2-4 and S2-8 are lower value now (the Dec 9 read); S2-5 and S2-6 are in no J option.

**Stage 2 as approved (r3dS2; Ian, Dec 9), with results.** FANGS 3D, Vg +1 V, Vd step 0.025 V (p 0.00625), fill_iters 4, settings as the matching stage-1 row unless stated. Results (Dec 10) are model output on R; depths are single-p upper bounds.

| Task | Job / task | What | W (µm) | Vd max | Question | Result |
|---|---|---|---|---|---|---|
| S2-c75 | 54968356 / 0 | B over z 0..0.75 | 1 | 2 | does 75% coverage bring a fall back? | only a dip: onset 0.550 V, DD 17.4 mA/mm, ≤ 0.05 dec |
| S2-c90 | 54968356 / 1 | B over z 0..0.9 | 1 | 2 | does 90%? | a fall: onset 0.475 V, DD 50.6, ≤ 0.23 dec |
| S2-c95 | 54968356 / 2 | B over z 0..0.95 (added by Ian on Dec 9) | 1 | 2 | does 95%? | a fall: onset 0.425 V, DD 77.5, ≤ 0.56 dec |
| S2-tile | 54968356 / 3 | B over 0..W/2, the partner (y 0.485 at 2.4e18) over W/2..W | 1 | 2 (stopped at 1.275) | do two strikes with matched onsets, tiling the width, give a deep collapse? | one fall: onset 0.425 V, v50 0.469 V, more than a decade by 1.275 V; far shallower than a line |
| S2-7 | 54968356 / 5 | S1-1 with 13 z planes (S1-1: 9); mostly an edge refinement | 0.25 | 2 | z convergence of the no-fall result | no fall; within 0.61% of S1-1 to 2 V |
| S2-7b | 55121350 / 6 | S1-1 with every z spacing halved: 17 planes, 7.7 nm at the edge to 26.8 nm at the walls (added by Ian on Dec 9) | 0.25 | 2 | third point of the z series 9 / 13 / 17 | **running** |
| S1-3x | 54968357 / 4 | S1-3 continued | 1 | 4 | does f_eff pass 0.5 above 2 V (H3)? | **running** |
| R refs | 54968358 / 0-5 | the partner at p 0.00625 and 0.0016 (0, 1); B′ (2), B+B′ (3) and the 0.40 eV no-strike (4) at p 0.0016; the 0.40 eV no-strike to 4 V (5) | 2D | 2 or 4 | references | the partner and B+B′ fall like B; B′'s size is not converged; the no-strike line does not depend on p |

- **Where:** `fangs-r3d/runs/20261209_r3dS2{a,b,q}` and `runs/20261210_r3dS2c` (S2-7b) on HPG; `results/fangs_r3d/20261209_r3dS2a` and `20261209_r3dS2q` here. FANGS 3af77fcf; zprof change in HEMTRAD-FANGS 2774496 (a list of y values, collision-free names), tables 9cbb660. Apart from the strike (and the 0.40 eV levers) no physics setting differs from the references.
- **z planes; edge / wall cell:** c75 15; 14-15 / 86 nm. c90 13; 14-18 / 39 nm. c95 14; 14 / 11 nm (`z_spacing_at_width` 0.0125 in this row only). Tile 15; 15.5 / 177 nm. S2-7 13; 6.9 / 43 nm.
- **z profiles:** at y 0.55 and 0.60 µm; the tile also at 0.485.
- **Logs (all read; every CSV equals its log on an unbroken grid):** c75, S2-7 and the references have no retries. c90 (three, at 1.2-1.225 and 1.375-1.4 V) and c95 (one, at 1.925-1.95 V) recovered, all after their falls, with no visible step. **The tile gave up at 1.3 V** (four Newton limit cycles in Qfn, down to a 3 mV step; probably a solver stall, inference), which limits only its post-fall range.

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
| 1, z halved (Dec 5 idea of S2-7; not run, S2-7 ran at W 0.25) | about 0.67M | 144 | 94 GB | 20-34 | 8 CPU, 160 GB, 4 d |

**Measured 3D cost.**
- **Batch B (Dec 7):** about 10.7 s per Newton iteration at W 0.25 and about 24-25 s at W 1, on 8 CPUs; memory about 18 GB at W 0.25 and 36 GB at W 1 (the Dec 7 batch B read had given about 9-10 s at W 0.25).
- **Stage 1 (Dec 8-9):** 10.0 s per iteration at W 0.25 and 29-30 s at W 1, on 8 CPUs. MaxRSS 18.7 GB at W 0.25 (S1-5) and 39-41 GB at W 1 (HEMTRAD-FANGS's reports in progress.md; MaxRSS is not in the rsynced files, so the checked read could not confirm them). The 32 and 64 GB asks fit.
- **Stage 2 (Dec 9-10, 8 CPUs, to 2 V):** c75 13.10 h / 104.8 CPU-h, c90 11.25 / 90.0, c95 12.06 / 96.4, the tile 10.33 / 82.6 (to 1.275 V), S2-7 (W 0.25) 7.15 / 57.2. The six 2D R references took 0.2-0.95 h each, 13.1 CPU-h in all ([[run-cost]]). That r3dS2a and stage 1 both total 431 CPU-h is a coincidence.

**Newton steps (Dec 5 basis, p 0.025):** 500-850 per 0-4 V curve, from the fs5 SiN 2D collapse runs (506-852 to 4 V; 807-1186 to 6 V). Add 50% for 3D bisections. At smaller p the iteration count grows about 1.8× per halving of the step (p series).

| Set | Tasks | CPU-h |
|---|---|---|
| FLOOXS 2D: S0-1, S0-4, M, G1 | about 45 | about 170 |
| FANGS 2D: G2a, G2b | about 26 | about 150 |
| G3 | 4 | about 120 |
| **Stage 1** (Dec 5 plan, p 0.025 to 4 V) | 5 | 250-400 |
| **Stage 1, re-targeted** (Dec 8 estimate; run Dec 8-9) | 5 | 200-370 (≤ 560 with margin); **measured 431** |
| Stage 2 (all 16; Dec 5 estimate) | 16 | 1,200-2,000 |
| **Stage 2 as approved** (r3dS2; estimate about 770 with S2-c95 and S2-7b) | 7 + 6 R refs | **measured 444 so far:** 431.0 (r3dS2a, 5 tasks) + 13.1 (r3dS2q); S1-3x and S2-7b still to come |
| Stage 3 | 4 + 2 stresses | about 200 |

**Re-targeted stage 1: the Dec 8 estimate against the measured run.** All tasks to 2 V.
- **Iterations were inferred from the 2D R logs** (NEWTON sums to 2 V), assuming 3D needs about as many as 2D R. One case supported it: W 0.25 N1 at p 0.025 took 707 iterations in 3D and 706 in 2D R.
- Each range runs from the N0-like count to the full-strike count. 2D R counts to 2 V: B 617 / 1436 / 4466 / 8026 at p 0.025 / 0.00625 / 0.0016 / 0.00078; N0 605 at p 0.00625 and 1970 at p 0.0016; the 0.40 eV strike 1287 and its no-strike case 745 at p 0.00625; B′ 1171 and B+B′ 1419 at p 0.00625.

| Task | Case | p | Estimated iterations to 2 V | Estimated CPU-h | Measured iterations | Measured CPU-h (wall) |
|---|---|---|---|---|---|---|
| S1-1 | B half-width, W 0.25 | 0.00625 | 605-1436 | 14-34 | 1358 | 30 (3.8 h) |
| S1-2 | B half-width, W 1 | 0.00625 | 605-1436 | 34-80 | 1513 | 102 (12.75 h) |
| S1-3 | 0.40 eV strike half-width, W 1 | 0.00625 | 745-1287 | 41-72 | 1341 | 86 (10.8 h) |
| S1-4 | B on one half, B′ on the other, W 1 | 0.00625 | 1171-1419 | 65-80 | 1837 | 119 (14.9 h) |
| S1-5 | S1-1 repeated as the step bracket | 0.0016 | 1970-4466 | 47-106 | 4227 | 94 (11.7 h) |

- **Total:** estimated 200-370 CPU-h (560 or less with the plan's 50% bisection margin); measured **431 CPU-h** (53.9 h × 8 CPU), above the range and inside the margin.
- **Why it ran over:** the 2D-R iteration basis held at W 0.25 (S1-1 and S1-5 inside their ranges) but not at W 1, where all three tasks took more iterations than the top of their ranges, and W 1 ran at 29-30 s per iteration against the 25 s assumed.
- **Longest task:** estimated about 13 h; measured 14.9 h (S1-4). **Memory:** estimated about 36 GB at W 1 and 18 GB at W 0.25; 39-41 GB and 18.7 GB as reported in progress.md (not re-checked by the read).
- **Not chosen on Dec 8:** B2 (replace B′ with y 0.60 at 2.4e18) and B3 (all of stage 1 at p 0.0016, about 500-860 CPU-h, inference). On the measured cost, a p 0.0016 run costs about 3.1× its p 0.00625 run (S1-5 against S1-1).
- **Asks as submitted:** 32 GB for the W 0.25 job (54639707) and 64 GB for the W 1 job (54639708), 2 d each, 8 CPU.

**Totals (Dec 5 plan):**
- about 850 CPU-h to the stage 1 answer, and about 3,000 CPU-h in all;
- every task fits the 4-day limit, and stage 1 runs at once on ee1-b (5 × 8 CPUs, ≤ 64 GB each);
- these were estimates; G3 and stage 1 have since measured the 3D time per Newton iteration on c3d (above).

**Storage:** under 3 GB in the HPG home (23 GB free). That covers CSVs, the 2D states (about 15 MB each) and a few VTK snapshots (about 0.1 GB each), deleted after the rsync. No 3D states are kept.

**Time to the stage 1 answer (Dec 5 estimate):** about 1-2 weeks. Most of it was to be the code changes, the FANGS port and the gates; stage 1 itself was to take under a day. The answer came on Dec 9, with the stage-1 jobs running from Dec 8 10:19 into Dec 9 (longest task 14.9 h).

## Risks and fallbacks

- **STRUMPACK diverges in a collapse.** It diverged on 2D stress ramps, which this plan avoids. Try a smaller step, damping and the retries first, then BiCGSTAB at W ≤ 0.5, or a brick-fixed FLOOXS on HPG. In stage 1 only S1-4 needed bisections (three, all recovered). In stage 2 c90 and c95 recovered, and the tile gave up at 1.3 V, after its fall.
- **G2 fails (FANGS ≠ FLOOXS).** Compare TrapN and the field cuts, and fix the port. Stop before any 3D science.
- **The c3d stress stalls** (fs2p5 stalled at 8 V). Resume with a smaller stress step and deeper retries.
- **Cost over 2× the estimate.** Drop W 4. (Stage 1 came in above its 200-370 CPU-h range but inside the ≤ 560 margin.)
- **λ_z not reached at W 4.** The full-device answer (about 93 tracks over 200 µm) is then an extrapolation. W 8 would be one more task of 1-2 days.
- **No checkpoints inside a 3D Id-Vd.** A task that hits its time limit is lost, so the asks above carry a margin.

## Where things go

- **This note** becomes the results note as the stages finish.
- **Figures** in `figures/rad3d/`: stage 1 is `stage1.png` (`analysis/plot_r3dStage1.py`), stage 2 is `stage2.png` (`analysis/plot_r3dStage2.py`); later: f_eff against W and f, stripe currents, z profiles, the two-strike curves, the y and depth map, renders.
- **Run records:**
  - `sweeps/params_r3dRegress.txt`, `params_r3dMap.txt`, `params_r3dG1.txt` (and `params_costLeanLoad.txt` / `params_costLeanStress.txt`) for the 2D runs; `params_vdStep.txt`, `params_pConv.txt` and `params_convBatch.txt` for the p series and the 2D batch on triangles; `params_convChk.txt` (ddd2913) for the Dec 8 scale and Vg −2 V checks on triangles;
  - FANGS tables stay private and are cited by commit and job ID (stage 1: `params/r3dS1.csv` in HEMTRAD-FANGS; stage 2: tables 9cbb660; outputs rsynced to `results/fangs_r3d/`, as for batch B);
  - `progress.md` entries by case ID.
- **Measured comparisons** stay in untracked notes.

## Decisions for Ian

**Decided 2026-12-10 (after the stage-2 read; progress.md): M1 and L2.**

**Stage 3 as submitted (r3dS3; HEMTRAD-FANGS, Ian confirmed there).** Vg −2 V, Vd step 0.025 V (p 0.00625), to Vd 1 V, W 1, fill_iters 4; the R references N0 and B at −2 V are r3dChkQ 14 and 6.

| Case | Job_task | What | z planes |
|---|---|---|---|
| S3-half | 55131181_0 | B over z 0..0.5 | 15 |
| S3-c95 | 55131181_1 | B over z 0..0.95 | 14 |
| S3-tile | 55131181_2 | B over 0..0.5, y 0.485 at 2.4e18 over 0.5..1 | 15 |
| S3-tileov | 55131181_3 | B over 0..0.56, y 0.485 at 2.4e18 over 0.44..1: the strikes overlap by 2σz on each side of z 0.5, so at every z at least one is at about 98% strength or more | 23 (15 nm cells from 0.44 to 0.56) |
| partner | 55131182_0 | 2D, y 0.485 at 2.4e18 at full width, to 2 V | – |

- **M, 3D at Vg −2 V before the Dec 15 05:00 shutdown: M1.** The options as put to Ian, all to Vd 1 V; costs are inferred from the stage-2 logs and assume −2 V costs the same as +1 V.
  - **M1:** half-width, 95%, the tile, and a tile whose two strikes overlap (for example z 0..0.53 and 0.47..1); about 200 CPU-h.
  - **M2:** the two tiles only; about 105 CPU-h.
  - **M3:** none now (the outage is three days, and the +1 V figure needs no more runs).
  - The tile is the informative case; half and 95% should only confirm the bound (inference). The overlapping tile asks whether the tile leaks because the strikes sit at different y or because they only touch. The R references N0 and B at −2 V exist (r3dChkQ 14 and 6); the partner's would take about 1 CPU-h. With a 1-day limit a run can start as late as Dec 14 05:00.
- **L, the paper wording: L2.** The 2D strike stands for overlapping or width-spanning damage with no clean gap, not one ion track. The stage-2 evidence is under Results so far.

**Decided 2026-12-09 (after the stage-1 read): J1, all four K extras (Ian: "Not sure, try all") and L1;** the same evening the tiling partner y 0.485 at 2.4e18, S2-7 on S1-1, S2-c95, S2-7b and the r3dS2 batch (Sweep).
- **J, stage 2 direction: J1** (coverage and tiling at W 1). Not chosen: J2 (the W scan at f 0.5, W 0.5 / 2 / 4; about 490 CPU-h, estimate), J3 (both), J4 (stop 3D and write up).
- **K, extras: all four** (z profiles at each strike-centre y, the R references at p 0.0016, S1-3 to 4 V, S2-7).
- **L, paper framing: L1** (hold until stage 2 is read; replaced by L2 on Dec 10, above). Not chosen then: L2 (adopt that the 2D strike stands for damage continuous along the gate width).

**Ian's decisions (2026-12-08, after the batch read; progress.md 10:13).** Put to him at 10:09. He approved the sbatch of all three items below, and all three were submitted the same morning (progress.md 10:17-10:19). A and C were read on Dec 8 (Status); Ian answered decisions D-F from that read (Vg −2 V depth, band-only route, recovery after the fall) at 14:06 with D1, E1 and F1, and decisions G-I from their results at 15:48 with G1 (band-only route closed), H1 (depth quoted as 3.72-5.25 decades) and I1 (recovery a stated limitation) ([[current-status]]); none of them is a 3D run.
- **Decision B, the re-targeted stage 1** (Sweep, Cost): **approved as proposed, submitted (54639707, 54639708), done Dec 9 and read the same day** (Results so far).
  - The set: S1-1 B half-width at W 0.25; S1-2 the same at W 1; S1-3 the 0.40 eV strike half-width at W 1; S1-4 B|B′ at W 1, as a coupling test only; S1-5 = S1-1 at p 0.0016, the step bracket.
  - All other tasks ran at p 0.00625 to 2 V, Vg +1. Estimate about 200-370 CPU-h (≤ 560 with margin); measured 431 CPU-h, longest task 14.9 h.
  - Not chosen: B2 (replace B′ with y 0.60 at 2.4e18) and B3 (all of stage 1 at p 0.0016).
- **Decision A, the damage scale: A1.**
  - Dense strikes carry the SiN collapse (band 2e17 + B). Under the converged protocol the 28 V stress-only band 6e17 becomes a smooth current loss.
  - A damage-scale check ran alongside, so a band-only collapse stayed open for the paper: R in r3dChkQ 54639706 tasks 0-5, T in convChk 54639674 tasks 0-2 (case list in [[p-convergence]] section 11; read Dec 8; decision G1 then closed the band-only route as a collapse model, superseding E1). Stage 1 is unaffected.
  - Not chosen: A2 (refit the band to 1.5e18 now) and A3 alone (check first, then decide).
- **Decision C, a converged Vg −2 V check: submitted, done and read on Dec 8** (Status).
  - SiN B, the 0.40 eV strike and HighK B, at p 0.00625 and 0.0016, on T (convChk tasks 3-5 at 0.025 V steps, 6-8 at 0.00625 V steps) and R.
  - References at 0.025 V steps: SiN and HighK pre-irradiation; no-strike SiN 2e17, SiN 3e17 at 0.40 eV and HighK 2e17 (convChk tasks 9-13).
  - On R, r3dChkQ tasks 6-16 are the same cases as convChk 3-13.
- **Jobs (all done and read: convChk and r3dChkQ on Dec 8, stage 1 on Dec 9):**
  - convChk 54639674: FLOOXS T, 14 tasks, `sweeps/params_convChk.txt` (ddd2913), `results/20261208_convChk`. The first submit, 54639305, failed at once on a wrong PARAMS path; nothing ran.
  - r3dChkQ 54639706: FANGS 2D R, 17 tasks, `fangs-r3d/runs/20261208_r3dChkQ`, labels `q_` + the FLOOXS label.
  - Stage 1: 54639707 and 54639708 (Sweep).
- **Still open (not in Ian's Dec 8 answer):** a finer-p run of the dense-map candidate y 0.55 at 1.6e18. The other one, y 0.485 at 2.4e18, and the three R references at p 0.0016 ran in r3dS2q (Results so far, Stage 2).

**Ian's decisions (2026-12-07):**
- the 3D sweep is read against FANGS 2D on rectangles (triangles stay as the FANGS = FLOOXS check and for onsets);
- a p-convergence series, with stage 1 held until it is read;
- adopt the converged protocol for quoted 2D and 3D numbers (p 0.025 results to be relabelled "fixed-pass protocol"); this replaces the 0.1 V step of item 6 below;
- run the full 2D batch on both element types; decide the damage scale after the batch's scan;
- re-target stage 1 after the batch (replaces item 7's stage 1).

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
- **Ian (2026-12-07):** skip the stripe currents for now. FANGS exposes only contact currents, so G2/G3 and stage 1 use the contact current and z profiles; stripes are reconsidered if stage 1 shows a staircase (it did not). The port runs in the HEMTRAD-FANGS session (restarted Dec 7, and again Dec 8 and Dec 9 after workstation restarts).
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

**M maps (r3dMap 54373873, 24 tasks, 5-15 min each, to 6 V; all logs clean; p 0.025, so drop sizes are fixed-pass-protocol numbers; the dense-strike map at p 0.00625 is under the p series below).** Full-width 2D single strikes on the SiN lean state (y 0.70 and 0.725 on fs5). A drop is `drop_episodes`, 8 mA/mm hyst. The f 0.5 column is the drop of ½(Id_N0 + Id_X).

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
  - **½(A + B), each on its own half with no coupling:** two steps, at 0.4-0.5 V and 1.0-1.4 V. The Dec 5 S1-4 was to tell which of these 3D gives; since A is a residual dip at converged p, the re-targeted S1-4 pairs B with B′ instead.
  - **B′ alone:** 184 → 11 at 0.7-1.0 V; A+B′ collapses at 0.5-0.7 V.

**Batch B (FANGS gates, jobs 54530403-54530407, 2026-12-07; judged on the HEMTRAD side by workflow wf_c5f080c9-ee2, four judges each re-checked by a skeptic, and separately by HEMTRAD-FANGS; outputs copied to `results/fangs_r3d/20261207_r3d*`).** All 25 tasks completed with `RADIV DONE`; the only `GAVE UP` lines are the HighK stops at 9.2 / 11.1 V that FLOOXS also has. 3D cost on c3d with STRUMPACK at 8 threads: W 0.25 about 9-10 s per Newton iteration (pre 36 min, N0 1.5 h, N1 2.1 h to 4 V, MaxRSS 16-18 GB), W 1 about 24 s (pre 1.7 h, 36 GB).
- **G2a (FANGS 2D UMFPACK against FLOOXS 54341307): pass.** All 9 curves equal FLOOXS to the printed 7 digits (worst 1 unit in the 7th digit); same drops at the same steps, summary peaks and cuts identical, the HighK retry paths step for step. The G1 part (pre-irradiation, B, A+B, B′, A+B′; FLOOXS r3dG1 54379369) was not submitted, so that part is open.
- **G2b (STRUMPACK against UMFPACK): pass,** identical through every collapse. STRUMPACK is not bit-reproducible run to run (fill differs), at the 1e-7 level.
- **G3 (3D z-uniform W 0.25 against FANGS 2D): pass for pre-irradiation (worst 0.18%), N0 (0.08%) and W 1 = W 0.25 (5e-7); fail for N1.** N1 starts its drop at the same step (1.0 V) but drops deeper: 281.9 → 143.2 mA/mm at 1.0-1.3 V against 283.1 → 179.5 at 1.0-1.4 V in 2D (+34% in drop size, limit 10%); Id is up to 24% low (1.2 V) and still 1.7% low at 4 V. The z profiles are uniform to 8e-11, the damage is identical, and no solve exceeded 6 Newton iterations.
- **The cause is systematic, not noise:** the peak electron temperature rise in 3D is 1.35-1.5× the 2D one from the first 0.1 V step in N0 and N1 (N0 at 4 V: 569 against 496 K), while Id agrees within 0.1%. A deeper collapse follows from the hotter capture. At rest (Vg = Vd = 0) the solved IonAcceptor at x 0.001 µm also differs (+1% at y 0.55, +7.6% at the FP edge). Leading hypothesis: element type. The 2D runs use triangles (`init`), the 3D slice bricks (`init quad nogas`), so the node gradients behind Te (|∇Qfn|) differ; [[3d-plan]] recorded the same Te excess after the brick fix (rod: 450 against 404 K). Test under way: FANGS 2D on rectangles (HEMTRAD-FANGS, local).
- **Element type confirmed (HEMTRAD-FANGS, local, new lever init_2d=quad):** FANGS 2D on rectangles equals the 3D W 0.25 slice to the printed digit in pre, N0 and N1: Id, peak Te, the N1 drop 281.9 → 143.2 and the rest-state IonAcceptor. So the 3D machinery is right, and the G3 gap is the triangle (`init`) vs rectangle (`init quad`) discretisation of the 2D reference. Every FLOOXS 2D result uses triangles.
- **G1 cases in FANGS 2D (r3dG1 54546990, triangles): pass,** equal to FLOOXS 54379369 (largest difference 2.7e-6 mA/mm, where the current has collapsed to about 2e-4); every drop identical, also where LOAD_FAST made the retry path differ.
- **Vd-step sensitivity (HEMTRAD-FANGS, local 2D N1 at Vd_step 0.05):** the drop becomes 287.6 → 235.1 mA/mm instead of 283.1 → 179.5 at 0.1 V, so the collapse depth also moves with the Vd step, by more than the 3D-2D gap. Known qualitatively ([[retry-bisection]], [[run-cost]]: post-collapse Id depends on step history); first quantified on the current model.

**p series and 2D batch (read 2026-12-07 and 2026-12-08).** Sources: vdStep 54545785, pConv 54551690 and convBatch 54566907 (FLOOXS, triangles = T); r3dPquad 54551704 (Pq) and r3dBatchQ 54567288 (BQ) (FANGS init_2d=quad, rectangles = R, which equal the 3D slice); plus r3dG1 54379369 and costLeanLoad 54341307 at p 0.025. All 44 batch logs and every reference used are clean. Drops are compared by drawdown (DD, the largest fall from the running maximum, mA/mm), at Vg +1 V. Figures `figures/rad/fpfix/pconv_series.png`, `pconv_tri_quad.png`; full tables in [[p-convergence]]. What matters for 3D:
- **Strike A (N1) is a residual dip:** 10.9 (T) / 24.2 (R) mA/mm at p 0.00078, still shrinking, so these are upper bounds. A half-width A would measure a protocol artifact. The Dec 7 "none at p 0.0016" for N1 (T) and the stress-only band (R) were native-grid artifacts of the hyst rule; on the 0.1 V sub-grid they are 12.2 and 8.9 mA/mm.
- **B is the only strike with a converged onset and fall size on both element types.**
  - Fall 92.6 (T) / 91.1 (R) mA/mm, changing 0.2% or less per halving of p; onset 0.397 / 0.378 V.
  - Its depth is not converged: 2.96 (T) / 4.42 (R) decades at p 0.00078, still falling by about 0.3 decades per halving (upper bounds). The recovery after the fall grows as p shrinks (Id at 4 V 48.9 T / 6.6 R).
  - At p 0.00625 on R (the stage-1 protocol): onset 0.375 V and DD 89.9, but depth 5.45 decades, 1 decade or more too deep (against 4.42 at p 0.00078).
- **B′ (y 0.485 at 1.6e18) is not converged:** DD 173 / 120 / 80 on T at p 0.025 / 0.00625 / 0.0016 (r3dG1 4, convBatch 5, convBatch 15). Its onset stays at 0.70 V. On R its DD is 159.1 at p 0.00625 (BQ/5, 0.84 decades) and 130.9 at p 0.0016 (r3dS2q). It shrinks by a steady factor with no sign of flattening, so its limit is unknown (unlike A, which flattens into a dip).
- **The 0.40 eV strike: onset and fall size converged on R, depth not.** On R, onset 0.425 / 0.434 V and DD 105.9 / 100.8 at p 0.00625 / 0.00078; depth 1.92 / 1.17 decades, still falling. On T its fall size is not converged (83 at p 0.00078, still −6% per halving). Extrapolated, it is a fall of about 1 decade or less on R (about 0.6 or less on T) with strong recovery, not a collapse of about 3 decades.
- **Dense-strike map (T, p 0.00625, convBatch 5-13), four groups:**
  - full collapses near 0.4 V: y 0.55 at 1.6e18 (0.425 V, 3.3 decades), y 0.485 at 2.4e18 (0.375 V, 3.9) and B (0.375 V, 4.6). y 0.485 at 2.4e18 has since fallen like B on R at p 0.00625 and 0.0016 (stage 2); y 0.55 at 1.6e18 has not been run at finer p, so calling it converged is an inference from B;
  - early channel kills at 0.15-0.25 V, from only 19-50 mA/mm, by 7-10 decades: y 0.485 at 3.2e18, y 0.55 at 2.4e18 and at 3.2e18. Their current at Vd 0.1 V is already only 38-60% of N0's, a reduced low-field conductance (inference);
  - partial falls with recovery: B′ (0.70 V) and y 0.60 at 2.4e18 (0.575 V, 1.12 decades);
  - a residual dip: y 0.60 at 1.6e18 (31 mA/mm).
  - Inference from the pattern: a fall reaches full depth only when its onset is at or below about 0.43 V.
- **Pair references:**
  - Full-width B+B′ gives one collapse at 0.425-0.475 V (BQ/6 on R, 5.40 decades; convBatch 14 and 16 on T). It carries twice the half-width pair's damage, so it is a separate device, not a coupling bound for S1-4. No bound on a strongly coupled 3D result is established.
  - The parallel-column ½(B + B′) on R at p 0.00625 (Pq/12 + BQ/5) has two steps: 39 mA/mm at 0.40-0.425 V and 80 at 0.675-0.825 V. The second is B′'s half, a protocol number: do not quote its size.
  - ½(N0 + B) on R is 37.9 mA/mm at p 0.00625 against about 42 at fine p (41.0 at p 0.0016, 41.8-42.1 at p 0.00078), so half-width steps at p 0.00625 read about 10% small.
  - ½(0.40 eV no-strike + 0.40 eV strike) on R at p 0.00625 (BQ/7 + Pq/10): one step of 40 mA/mm at 0.45-0.50 V.
- **Partners for B:**
  - the early channel kills are not suitable: their halves give only about 20 mA/mm at 0.25-0.30 V, only 0.125-0.15 V before B's step, and the strikes themselves fall from just 45-50 mA/mm;
  - y 0.60 at 2.4e18 (convBatch 12) is a possible replacement for B′. ½(B + it) on T at p 0.00625 gives two steps, 105.2 → 66.2 at 0.40-0.45 V and 76.3 → 5.8 at 0.575-0.725 V. Its convergence is untested, and partial falls have shrunk with p so far (inference).
- **HighK stays flat with B, B′ and the 0.40 eV strike at p 0.0016, on both element types** (convBatch 17-19, BQ 8-10): no drop; loss against pre at 4 V 14 / 7 / 8%. With B it is a gradual knee; above 4 V is untested.
- **Element type is now the larger uncertainty:** R dips are about 2.2× the T dips at the two finest p, and the T-R gap in B's depth is 1.46 decades and growing. Away from the falls T and R agree within about 1%. Depths, floors and dips are quoted as a T-R bracket; the 3D runs stay read against R.
- **Bias:** every run here, and stages 1 and 2, is at Vg +1 V. The converged 2D check at the target Vg −2 V (convChk 54639674 tasks 3-13 on T, r3dChkQ 54639706 tasks 6-16 on R, read Dec 8; [[p-convergence]] section 12) puts B's onset 0.056 V later and its fall 0.67-0.71 decades deeper at p 0.0016 than at Vg +1 V, so onsets and depths cannot be carried over to the target bias (inference).
- **Cost:** Newton iterations grow about 1.8× per halving of the step (the stage-1 estimate and its measured cost are in Cost).

### Stage 1 (checked read, Dec 9)

**Sources.** 54639707 (S1-1, S1-5) and 54639708 (S1-2 to S1-4), every task's log checked (Sweep); read by workflow wf_d2964947-5d7 (an analyst and a skeptic recompute; 28 claims confirmed, 4 corrected; progress.md 2026-12-09 22:39). All numbers are model output: FANGS 3D slice on rectangles with reflecting walls, Vg +1 V, Vd 0-2 V, p 0.00625 unless stated, read against the R references at the same p (table under Sweep). A strike over z 0..W/2 is a row of stripes of width W with period 2W. **Figure:** `figures/rad3d/stage1.png` (`analysis/plot_r3dStage1.py`): (a) Id-Vd of S1-1, S1-5 and S1-2 with N0, B and ½(N0 + B); (b) f_eff of S1-1, S1-5, S1-2 and S1-3; (c) S1-3 against the 0.40 eV references and their mean; (d) S1-4 against B, B′, ½(B + B′) and N0, retry intervals marked; (e) n2DEG z profiles at Vd 1 V (0.5 V dashed); (f) trap fill at x 0.008 µm at 1 V. Hatching marks the unconverged current after a fall.

**Full-width R references.** B falls at onset 0.375 / 0.381 V and v50 0.412 / 0.405 V, DD 89.9 / 91.0 mA/mm (p 0.00625 / 0.0016); its quotable depth is 2.96-4.42 dec (T-R, upper bounds at p 0.00078). The 0.40 eV strike falls at onset 0.425 V, v50 0.484 V, DD 105.9 (p 0.00625), a steep but shallow fall (0.61-1.17 dec, T-R upper bounds at p 0.00078). The parallel-column (PC) curves step: ½(N0 + B) 37.94 mA/mm at 0.40-0.425 V (p 0.00625) and 41.03 at 0.394-0.4125 V (p 0.0016); ½(0.40 eV no-strike + strike) 39.8 at 0.45-0.50 V; ½(B + B′) 38.9 at 0.40-0.425 V, then B′'s half at 0.675-0.825 V (a protocol size).

**Per task.** Id/N0 is against the no-strike reference at the same p (band 3e17 at 0.40 eV for S1-3). f_eff is drawn only where Id_N0 − Id_full ≥ 20 mA/mm (from 0.15 V for B, 0.225 V for S1-3). The soft switch is a kink, not a fall: a local minimum of the slope ratio dId/dVd(3D) / dId/dVd(N0) (value in brackets), together with a jump in the peak TeTrap.

| Task | Id/N0 at 0.5 / 1 / 2 V | f_eff before the reference onset | f_eff just after the full-width fall | f_eff at 2 V | DD (mA/mm) | Soft switch Vd | Peak Te first > 450 K |
|---|---|---|---|---|---|---|---|
| S1-1 (B half, W 0.25) | 0.919 / 0.907 / 0.778 | 0.217-0.259 | 0.081 | 0.222 | 0 | 1.10 V (0.61) | 1.075 V |
| S1-5 (S1-1 at p 0.0016) | 0.919 / 0.907 / 0.779 | 0.208-0.259 | 0.081 | 0.221 | 0 | 1.081 V (0.55) | 1.069 V |
| S1-2 (B half, W 1) | 0.900 / 0.826 / 0.769 | 0.261-0.305 | 0.098 | 0.231 | 0 | 0.75 V (0.27) | 0.70-0.75 V |
| S1-3 (0.40 eV half, W 1) | 0.907 / 0.775 / 0.587 | 0.301-0.355 | 0.096-0.098 | 0.422 | 0 | 0.775 V (0.16) | 0.70-0.75 V |
| S1-4 (B and B′, W 1) | 0.75-0.78 before the fall; about 0.08-0.11 after it | – | – | – | one fall, size not quoted | fall: onset 0.525 V, v50 0.628 V | – |

- **No fall in four tasks:** S1-1, S1-5, S1-2 and S1-3 have DD 0 and no hyst episode on the native or the 0.1 V grid to 2 V; every native step rises.
- **Before the fall** f_eff is well below 0.5 and not constant: it falls steadily toward the reference onset and follows the ratio of low-field conductance deficits ((1 − Id/N0)/(1 − Id_full/N0) at 0.1 V is 0.26 / 0.31 / 0.37 for S1-1 / S1-2 / S1-3).
- **Just after the full-width fall** Id_full ≈ 0, so f_eff = 1 − Id/N0 is only the 8-10% conductance offset. Id is 1.80-1.84× the PC curve at 0.45-0.5 V, and there is no step where the PC curve steps 38-41 mA/mm.
- **After that f_eff climbs with Vd.** S1-3's climbs almost linearly (0.098 / 0.227 / 0.321 / 0.422 at 0.5 / 1 / 1.5 / 2 V), and its current nearly stops rising at 1.5-2 V (300.9 → 311.0 mA/mm). S1-3's post-fall f_eff uses the unconverged recovery of the 0.40 eV reference, which adds about ±0.02 at 2 V.
- The global slope-ratio minima lie near 1.9-2 V (S1-1 0.31, S1-5 0.30, S1-3 0.033), where the 3D current saturates more than N0's. The y 0.55 cut cannot see B's pocket; S2-7's cut at y 0.60 later showed it pinching gradually at W 0.25 (Stage 2, below). For W 1 it stays inference.

**Step bracket (S1-1 at p 0.00625 against S1-5 at p 0.0016).** Id agrees within 0.194% to 2 V (0.001% up to 0.75 V, 0.053% at 1 V, 0.107% at 1.5 V); f_eff within 0.006 (at 0.40 V, inside B's fall) and 0.001 elsewhere; both have DD 0 and no hyst episode; the soft switch is at 1.075 / 1.069 V (first Vd with peak Te above 450 K). The zprofs on the 0.05 V grid from 0.25 to 2 V agree within 0.59% in n2DEG, 0.37% in trap fill and 0.06% in Te at the cut. So **the no-fall result at W 0.25 is step-converged** across two halvings of p. The W 1 tasks have no p bracket; that they are converged too is inference (a W 1 bracket, S1-2 at p 0.0016, would cost about 320 CPU-h).

**W trend (S1-1 at W 0.25 against S1-2 at W 1).**
- S1-2/S1-1 in Id: 0.98 up to 0.5 V, 0.95 at 0.75 V, 0.91 at 1 V, 0.95 at 1.5 V, 0.99 at 2 V. Id/N0 up to 0.5 V is 0.900-0.904 at W 1 against 0.917-0.919 at W 0.25.
- f_eff(W 1) − f_eff(W 0.25) is +0.009 to +0.082 at every common Vd, largest at 0.95-1 V (0.174 against 0.093 at 1 V).
- The soft switch moves from about 1.1 V at W 0.25 to 0.75 V at W 1; the full-width fall is at 0.375-0.41 V (onset to v50).
- **Caveat:** the W trend is confounded with the z spacing away from the edge (at most 52 nm at W 0.25, 177 nm at W 1); S2-7 tests z at W 0.25 only.
- **Inference:** at larger W the switch should move toward about 0.4 V and its step toward the PC size (about 38 mA/mm at p 0.00625, 41-42 at fine p). Nothing beyond W 1 has run.

**S1-4 (B over z 0..W/2, B′ over W/2..W, W 1): one fall, not two.**
- **The fall:** from 145.84 mA/mm at 0.525 V to a floor of 27.6 at 0.875 V, v50 0.628 V; one hyst episode per grid (native 0.525-0.725 V, 0.1 V sub-grid 0.5-0.9 V); unimodal, largest single step at 0.600 → 0.625 V. There is no step at 0.40-0.425 V, where ½(B + B′) steps 38.9 (S1-4/PC 1.85-1.86 at 0.425-0.475 V), and no separate second step.
- **Timing:** onset and v50 are 0.15 / 0.11 V earlier than B′ alone (0.675 / 0.736 V) and 0.15 / 0.22 V later than B alone. B′'s onset is p-stable on T (0.700-0.706 V) and on R (0.675 V at p 0.00625 and 0.0016).
- **Size:** not quoted. It is the B′ half's fall, a protocol number; p was also locally 0.003125 in 0.675-0.7 V (a recovered bisection).
- **Before the fall** S1-4/N0 is 0.75-0.78 (0.727 at 0.525 V), and S1-4 is 0.90-0.93 of B′ alone. **After it** (unconverged, single p, to 2 V) S1-4/N0 is about 0.08-0.11, about 2× the PC curve (S1-4/PC 2.0 at 0.8-0.875 V, 1.7 at 1 V); at 2 V S1-4 is 42.1 mA/mm, against 34.3 for ½(B + B′) and 68.6 for B′ alone. These levels inherit B′'s non-convergence (on T, B′'s Id at 2 V is 33 / 115 / 154 mA/mm at p 0.025 / 0.00625 / 0.0016).
- **Which half pinches at the y 0.55 cut:** the B′ half. Its wall n2DEG falls 1.58e19 / 1.28e19 / 3.83e18 / 5.87e17 / 2.9e15 cm⁻³ at 0.525 / 0.6 / 0.65 / 0.7 / 1 V (9.8e16 at 2 V), with |Ey| 385-502 kV/cm there. The pinch edge sits 40-75 nm inside the B′ half (at 1 V, n relative to the B wall is 0.83 at W/2, 0.53 at z 0.539 µm and 0.022 at z 0.574 µm). The B half is not pinched: it is mildly depleted within 75 nm of the edge (0.88-0.94 of its wall value at 1 V), and its wall n dips 6.5% at 0.525-0.6 V and recovers to 98% of rest by 2 V, unlike S1-2's struck wall, which falls monotonically to 83% of rest. The return toward rest is weak indirect evidence that B's half carries little current at the cut after the fall (inference).
- **Switching at the cut starts at the edge:** the first barrier trap fill appears at z = W/2 to W/2 + 39 nm (5.5e17 → 1.9e18 cm⁻³ at 0.65 V, 3.6e18 at 0.7 V), while the B′ wall keeps its rest fill until 0.75 V and reaches 3.2e18 only by 1.5-2 V (inference: current crowding at the edge).
- **What the cut cannot decide:** whether B's half switches, since the cut lies 50 nm on the source side of B's centre (and 65 nm on the drain side of B′'s); which half carries S1-4's current after the fall; and where the hot spot is. Stage 2's cuts at y 0.60 do not cover S1-4, so this stays open. S1-4 has no p bracket, and the p dependence of its fall is open.

**z profiles at y 0.55** (struck-wall over clean-wall n2DEG):

| Case | Rest | 0.25 V | 0.5 V | 0.75 V | 1 V | 2 V |
|---|---|---|---|---|---|---|
| S1-1 | 0.366 | 0.363 | 0.358 | 0.352 | 0.346 | 0.333 |
| S1-2 | 0.365 | 0.362 | 0.355 | 0.342 | 0.318 | 0.345 |
| S1-3 | 0.130 | 0.115 | 0.075 | 0.022 | 0.009 | 0.024 |

- **The B half (S1-1, S1-2)**, cut 50 nm on the source side of B's centre (Gaussian y-factor 0.249 there): depleted about 2.7× against the clean half already at rest, barely changing with Vd, and cold (struck wall ≤ 302 K, clean wall 331-332 K at 2 V).
- **The 0.40 eV half (S1-3)**, cut at the strike centre: it pinches progressively, from ×7.7 at rest to about ×110 at 1 V, and stays cold (≤ 312 K); at 2 V the lowest n sits 74 nm inside the struck half, not at its wall. The total current shows no fall.
- **Barrier trap fill (x 0.008 µm) at the current-carrying wall rises:** S1-1 5.29e17 → 9.10e17 cm⁻³ at 2 V, S1-2 9.02e17, S1-3 9.86e17 → 2.3e18. Inference: hot-electron capture in the half that carries the crowded current, which is why f_eff keeps rising with Vd. S1-4's B′ wall (3.2e18 at 2 V) is different: it is the pinched, switched half.
- **Edge transition (n2DEG 10-90%):** 83-88 nm for B (S1-1, S1-2, 0.25-1 V; 50% point 5-6 nm past W/2 into the clean half) and 82-87 nm for the 0.40 eV strike (up to 1 V; 50% point moving from +9 to +19 nm), against 77 nm for the damage erf (σz 30 nm). In S1-3 at 1 V a weak tail of 2-4% depletion reaches 0.13-0.2 µm past the edge.
  - **Mesh caveat:** the n2DEG crossings fall in the 23 nm and 35 nm cells next to the edge, not the 15 nm cells, so the 6-11 nm excess over the erf is smaller than a cell and the width is resolved only to about ±15-20 nm (inference). At this cut the depletion follows the damage edge and does not spread ≫ 30 nm past it.
- **zprof caveats:** zprof_y is 0.55 µm in all five tasks (the port-spec default would have been the strike-centre y plus one file per extra strike y), so the cut misses B's pocket (B at y 0.60; in 2D, F1 at Vg −2 V on T put B's switching cells at y 0.61-0.625, not yet cut at Vg +1 V on R) and lies 65 nm from B′ (y 0.485); only the 0.40 eV strike is cut at its centre. S1-5's `%.2f` file names collide (201 files for 321 Vd), so only its 0.05 V grid is used. The device hot spot is off the cut: peak TeTrap at y 0.55 stays at 332-393 K in S1-1 to S1-3 (1107 K in S1-4).

**Te caveat.** Peak Te in 3D is not converged in p: S1-1 against S1-5 differ by a ratio of 0.80-1.20 over 1.1-2 V, crossing 1 eight times, and S1-1 alone jumps up to 185 K between steps. Quote it only as **of order 1-2×10³ K after the soft switch** (S1-4 runs hotter after its fall; no value quoted), with the Vd where it first exceeds 450 K (table above).

**Hypotheses (Vg +1 V, R).**
- **H0 (3D equals 2D):** rests on G3, already passed (z-uniform 3D equals FANGS 2D on rectangles to the printed digit at W 0.25; W 1 = W 0.25 was checked pre-irradiation only). Stage 1 has no z-uniform case and does not retest it.
- **H1 (parallel columns): rejected at W 0.25 and W 1.** f_eff is 0.08-0.10 just after the full-width fall and 0.21-0.36 before it, against 0.5; Id is 1.80-1.84× the PC curve at 0.45-0.5 V; there is no step where the PC curve steps 38-41 mA/mm.
- **H2 (current spreading): supported.** f_eff < f, f_eff rises with W, and the struck stripe only soft-switches, at 0.75 V at W 1 and about 1.1 V at W 0.25, against 0.375-0.41 V at full width. That the clean neighbour holds the pocket below its ~0.5 V threshold is inference.
- **H3 (sideways spreading): not seen to 2 V at the y 0.55 cut** (not "rejected"). f_eff never exceeds f to 2 V, and the edge transition stays within about one damage width. But S1-3's f_eff climbs about +0.2 per V from 1 V to 0.42 at 2 V and would reach 0.5 near 2.4 V if the trend continued (extrapolation, inference); the cut misses B's centre, and the edge is resolved only by 23-35 nm cells. S1-3x (to 4 V) is running.
- **H4 (staircase): not seen at W 1.** S1-4 gives one whole-width fall between the two 2D onsets. Inference: either W 1 is not large next to λ_z, or the staggered pair blocks the width jointly. S1-4 was a coupling test, not a full H4 test.
- **H5 (the 2D maps carry over, weighted by f_eff): untested.** f_eff is not a constant weight (0.08 → 0.42 with Vd), and half-width strikes give soft switches, not falls (inference: the 2D fall map does not carry over as falls).
- **Nov 19 prior** (plain rods, old FP box; a half-width rod acted almost like no rod, an f_eff analogue of (885 − 876)/(885 − 758) = 0.07 at 4 V): stage 1 is **consistent** with it for the accepted model's dense field-scaled strikes (f_eff 0.08-0.23 for half of B).

**Implication (inference).** With no sideways mechanism, a struck fraction f can lower the total current by at most about −log10(1 − f) (parallel columns; 0.3 dec at f 0.5), and current spreading makes the loss smaller. So the target's ~3 dec collapse at 0.4-0.5 V ([[project-goal]]) needs collapsing damage that blocks essentially every z path, at least 99.9% of the width: width-spanning or overlapping strikes, strikes that tile the width at nearby y, or a sideways mechanism this model lacks. Stage 2 tested coverage and tiling (next).

### Stage 2 (checked read, Dec 10)

**Sources and conditions.** r3dS2a 54968356 (c75, c90, c95, the tile, S2-7) and r3dS2q 54968358 (six R references), logs checked (Sweep); read by workflow wf_055b6a20-be9 (24 claims confirmed, 8 corrected, 1 refuted). Model output: FANGS 3D slice on rectangles (R) with reflecting walls, Vg +1 V, Vd 0-2 V, p 0.00625, W 1 µm unless stated. Every 3D case has one p, so **depths are single-p upper bounds**, and the current after a fall is unconverged and quoted only to 2 V. S1-3x and S2-7b are still running and left out. **Figure:** `figures/rad3d/stage2.png` (`analysis/plot_r3dStage2.py`): (a) Id-Vd of the coverage series with N0 and B; (b) the same on a log axis with the tile; (c) Id/N0 against f; (d) the tile against B, the partner and their mean; (e) n2DEG z profiles at y 0.60 and 1 V; (f) S2-7 over S1-1.

**Coverage: a fall comes back between 50% and 75% of the width, and deepens with coverage.**

| f | Onset (V) | Peak (mA/mm) | DD (mA/mm) | v50 (V) | Floor (mA/mm) | Depth (dec, ≤) | hyst drop, native / 0.1 V grid | Id/N0 at 0.5 / 1 / 2 V | f_eff at 1 / 2 V |
|---|---|---|---|---|---|---|---|---|---|
| 0.50 (S1-2) | none | – | 0 | – | – | 0 | none / none | 0.900 / 0.826 / 0.769 | 0.174 / 0.231 |
| 0.75 (c75) | 0.550 | 163.8 | 17.4 | not reached | 146.3 at 0.625 V | 0.05 | 17.2 / none | 0.801 / 0.570 / 0.426 | 0.430 / 0.574 |
| 0.90 (c90) | 0.475 | 122.8 | 50.6 | not reached | 72.2 at 0.550 V | 0.23 | 50.5 / 39.5 | 0.489 / 0.246 / 0.159 | 0.754 / 0.841 |
| 0.95 (c95) | 0.425 | 106.9 | 77.5 | 0.468 | 29.4 at 0.650 V | 0.56 | 77.2 / 75.7 | 0.161 / 0.088 / 0.060 | 0.912 / 0.940 |
| 1 (B, 2D R) | 0.375 | 89.9 | 89.9 | 0.412 | – | 2.96-4.42 (T-R, p 0.00078) | 89.9 / 85.8 | about 0 after the fall | 1 by definition |

- By the 0.1 V hyst rule the first fall is between 75% and 90%. c75 is only a dip: it passes its own peak again at 0.75 V. The onset moves toward B's 0.375 V as f rises.
- **The current left is always more than the clean strip's share.** At 1 V Id/N0 corresponds to a clean width of 826 / 570 / 246 / 88 nm at f 0.50 / 0.75 / 0.90 / 0.95, against 500 / 250 / 100 / 50 nm nominal (at 2 V: 769 / 426 / 159 / 60 nm). Id is 3.2-4.9× the parallel-column curve at 0.5 V and still 1.2-1.7× at 2 V (c75-c95).
- **The damage edge narrows the strip.** At y 0.60 and 1 V the n2DEG-weighted open width is 211 / 59 / 19 nm (c75 / c90 / c95) against the undamaged rest level; each 30 nm edge takes about 25-40 nm.
- **Why the strip carries so much (inference):** the pinch is short in y. After the fall the struck part keeps 87-91% of its rest n2DEG at y 0.55, so the gap is a short constriction. There is no current output, so "the current goes through the strip" is inference too.
- It is not only the gap width: a 125 nm half-gap at f 0.5 (S1-1) keeps 0.91 of N0 at 1 V, a 100 nm half-gap at f 0.90 keeps 0.25.
- After the floor the current rises at every step, by 21.4 / 5.0 / 3.4 mA/mm per V over 1.5-2 V (c75 / c90 / c95, unconverged), while Id/N0 keeps falling.

**The 95% bound (inference, needs no new runs).** Even with no spreading, 95% coverage gives at most 1.03 dec at Vg +1 V and 1.08 dec at −2 V (parallel columns from the 2D references on R, p 0.00625), and no 3D case has fallen below that limit. So 95% cannot reach about three decades at either bias. How much coverage would is an extrapolation and not quoted; every version agrees with stage 1's "at least 99.9%" of the width.

**Tiling: B over z 0..0.5, the partner (y 0.485 at 2.4e18) over 0.5..1.**
- **One fall** to 1.275 V, where the solver gave up: onset 0.425 V, v50 0.469 V, from 107.0 mA/mm. **Quote it as "more than a decade"**: the number is single-p and carried by a seam one or two z planes wide.
- Against B, the partner or ½(B + partner): 0.05 V later in onset and 0.06 V in v50, and about three decades more current after the fall than ½(B + partner) (p 0.00625, unconverged).
- Against c95: the same to 0.45 V (within 0.7%), 11% higher at 0.475 V, then 0.87 / 0.29 / 0.17 / 0.15× at 0.5 / 0.6 / 1 / 1.275 V. Against S1-4: 0.10 V earlier in onset, 0.16 V in v50.
- **Where it leaks (inference):** at the seam. At 1 V B's half is pinched at y 0.60 for z ≤ 0.50 µm and the partner's at y 0.55 for z ≥ 0.574 µm; B's half stays open at y 0.55 and the partner's at y 0.60, so current can cross sideways between the two lines.
- **The two strikes only touch,** each at half strength at the seam, so the tile never reached full coverage. Whether tiling blocks like a continuous line is open (S3-tileov, submitted).

**z profiles at B's centre, y 0.60: the struck part does switch off in every case.**

| Case | Struck-wall n2DEG below 1% / 0.1% of the open wall at Vd | Open-wall n2DEG at 1 V (cm⁻³) |
|---|---|---|
| c75 | 0.575 / 0.625 V | 2.2e19 |
| c90 | 0.475 / 0.525 V | 2.0e19 |
| c95 | 0.450 / 0.475 V | 1.7e19 |
| tile (B half) | 0.450 / 0.475 V | 2.0e19 |
| S2-7 (half, W 0.25) | 1.025 / 1.175 V | 2.2e19 |

- **This answers stage 1's question at W 0.25:** B's pocket pinches gradually (50% of rest at 0.65 V, 1% at 1.2 V) while the total current never falls. For S1-2 and S1-4 it stays inference.
- **The partner pinches at y 0.55, not at its own centre:** below 50 / 10 / 1% of rest at 0.475 / 0.55 / 0.70 V there, but never below 54% at y 0.485.
- **c95's strip is not clean.** Its wall gets 4.8% of B (true mirrored stripes would give 9.6%, so c95 slightly understates the blocking). Its wall n2DEG at rest is 94% (y 0.55) and 89% (y 0.60) of undamaged, and 74-76% at y 0.60 after the fall; its trap fill goes 4.3e17 → 1.7e18 cm⁻³.
- **The edge:** at y 0.60 the 50% point sits 7-11 nm past the strike edge at rest and 22-33 nm past it at 2 V (the tile 39 nm at 1.275 V), one or two z cells. At y 0.55 it does not move out.
- **c75's clean strip changes 250 nm past the edge:** by 2 V the wall's trap fill at y 0.55 is 3.3× its rest value and its n2DEG is down 22% (N0: unchanged, and 6%).

**z mesh (W 0.25).** S2-7 (13 planes) is within 0.02% of S1-1 (9 planes) to 0.5 V and 0.08% at 1 V; the largest difference is 0.61%, at 1.125 V. Both have DD 0. So the no-fall at W 0.25 is z-converged as far as this tests, mostly at the edge (wall cells 52 → 43 nm); S2-7b is pending. **W 1 is untested in z**, and its weakest spot is the tile's seam.

**R references, p 0.00625 → 0.0016 (2D, full width):**

| Case | Onset (V) | v50 (V) | DD (mA/mm) | Reading |
|---|---|---|---|---|
| partner, y 0.485 at 2.4e18 | 0.375 → 0.369 | 0.411 → 0.396 | 92.7 → 93.4 | falls like B: voltage and size stable |
| B′ | 0.675 → 0.675 | 0.736 → 0.722 | 159.1 → 130.9 | size not converged |
| B+B′ | 0.425 → 0.419 | 0.456 → 0.440 | 89.0 → 90.4 | like B |

- None of the depths at these p are quotable. S1-4's caveat stands: B′'s size is a protocol number on R too (2 V current 68.6 → 110.7 mA/mm).
- The 0.40 eV no-strike line does not depend on p (within 0.005%).

**Hypotheses after stage 2 (Vg +1 V, R):**
- **H0 (3D = 2D):** not retested.
- **H1 (parallel columns): rejected at every f.** Always more current, and always a later and shallower fall (parallel columns would fall at 0.375 V, by 0.39 / 0.74 / 1.03 dec at f 0.75 / 0.90 / 0.95).
- **H2 (current spreading): supported.** More clean width means a later, shallower fall. Its W trend was not tested here.
- **H3 (sideways spreading): not seen to 2 V.** f_eff never exceeds f, though c75's clean strip changes 250 nm past the edge (above).
- **H4 (staircase):** still only S1-4. The tile is not a test, because its two strikes have the same 2D onset.
- **H5 (the 2D maps carry over):** not tested.

**What the 2D strike stands for (inference; the paper wording, decision L2).** In this model it stands for damage that blocks the gate width with no clean gap, not a single ion track: half coverage gives no fall, 75% a dip and 95% about half a decade, because a narrow clean gap carries far more than its share. The blocking need not be one straight line: two lines 115 nm apart in y fall together and lose more than a decade.

**These runs do not show:** the target bias; any W but 1 µm for coverage and tiling; a second p for a partial fall; z convergence at W 1; track-like spots; whether a real dose gives such coverage.

**Open:** 3D at Vg −2 V and the overlapping tile (r3dS3, submitted); S1-3x and S2-7b (running); a p bracket at W 1 (c95 at p 0.0016 to 0.75 V would cost about 100 CPU-h, inference); W > 1 (J2, not chosen); the p dependence of S1-4's fall (about 370 CPU-h) and which of its halves carries the current; H5. A 20 nm gap (f 0.98) is not worth running as coded: the wall would get only 25% of B, so it would test the wall rule.

## First steps (done)

Branch r3d written and merged (c7e7486, Dec 5); batch A Dec 5; port spec sent (to HEMTRAD-FANGS on Dec 7); S0-3 passed Dec 7; batch B submitted Dec 7; the p series run and read Dec 7; the 2D batch (convBatch, r3dBatchQ) submitted Dec 7 and read Dec 8; the re-targeted stage 1 approved and submitted Dec 8 (54639707, 54639708), completed Dec 9 and read the same day (wf_d2964947-5d7); stage 2 (r3dS2) submitted Dec 9 and read Dec 10 (wf_055b6a20-be9); alongside stage 1, the 2D scale and Vg −2 V checks (convChk 54639674, r3dChkQ 54639706; read Dec 8) and their 2D follow-ups (convFol 54680029, r3dFolQ 54680074; read Dec 8).

Related: [[p-convergence]] (the converged-limit tables of the p series and the 2D batch), [[fangs-port-spec]] (what FANGS must build, levers, output contract, gates), [[3d-plan]] (FLOOXS 3D support, the brick-gradient fix, the Nov 12-18 runs), [[current-status]], [[project-goal]], [[step-search-28v]], [[step-mechanism]], [[damage-region-map]], [[critical-strike]], [[damage-model]], [[levers]], [[mesh]], [[flooxs-builds]], [[stress-library]], [[hpg-workflow]].
