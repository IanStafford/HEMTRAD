---
title: 3D strike sweep (plan)
tags: [model, plan, 3d, strikes]
date: 2026-12-08
source: Ian 2026-12-05 ("we accept the [2D] results ... a sweep of 3d strikes to find locations, depth, etc. maybe multiple 1/2 width strikes"); drafted by workflow wf_26bee5ca-f48 (4 read-only surveys, 2 drafts, a merge, a red-team review), checked by wf_12b8a894-68e (facts, feasibility, science and rules) and corrected; stage 1 re-targeted from the checked batch read of 2026-12-08 (workflow wf_accb8cb6-87c); Ian's decisions and the submitted jobs from progress.md 2026-12-08 10:13-10:19; the Dec 8 checks (scale, Vg −2 V) and decisions D-F from progress.md 2026-12-08 14:03-14:08 (checked read wf_d4a010bb-b7c; Ian chose D1, E1, F1; convFol 54680029, FANGS r3dFolQ 54680074), their reads and Ian's decisions G1 / H1 / I1 (progress.md 15:32-15:48); the S1-1 first look (progress.md 2026-12-08 14:21 and 15:28, unverified)
---
# 3D strike sweep (plan approved 2026-12-05; under way)

**Status (2026-12-08):**
- **Gates:** S0-1, S0-2, S0-3, the M maps, G1, G2a (with the G1 cases) and G2b pass. G3: the 3D slice equals FANGS 2D on rectangles to the printed digit, so the 3D code is right; against the triangle references it fails for N1 because of the element type (Results so far). **Ian (Dec 7): the 3D sweep is read against FANGS 2D on rectangles.**
- **p series and 2D batch: done and read.** p = Vd_step / fillIters (fillIters 4) is the drain voltage added per fill pass; every result before Dec 7 used p 0.025 (0.1 V steps). The series (vdStep 54545785, pConv 54551690, r3dPquad 54551704) and the 2D batch (convBatch 54566907 on triangles, r3dBatchQ 54567288 on rectangles) are read (Dec 7 and Dec 8); Ian adopted the converged protocol for quoted numbers (Dec 7). The 3D-relevant findings are under Results so far; the full tables are in [[p-convergence]].
- **Stage 1 (batch C) is running; S1-1 is done** (Ian, Dec 8, decision B as proposed; progress.md 2026-12-08 10:13 and 10:19). The HEMTRAD-FANGS session submitted it at 10:19. S1-1 completed by 14:21; the other four tasks were about 5 h in at 15:28:
  - **54639707** (`fangs-r3d/runs/20261208_r3dS1a`): task 0 = S1-1, B (y 0.60 µm at 3.2e18) half-width at W 0.25 (done; first look under Results so far: no drop, f_eff about 0.08, unverified); task 4 = S1-5, the same at p 0.0016 (the step bracket).
  - **54639708** (`fangs-r3d/runs/20261208_r3dS1b`): task 1 = S1-2, B half-width at W 1; task 2 = S1-3, the 0.40 eV strike half-width at W 1; task 3 = S1-4, B|B′ at W 1 (B′ = y 0.485 µm at 1.6e18 on the other half), a coupling test only.
  - S1-1 to S1-4 run at p 0.00625. All run Vd 0-2 V at Vg +1 V. FANGS settings and memory asks are under Sweep.
- **Damage scale (decision A, Dec 8): A1.** Dense strikes carry the SiN collapse (band 2e17 + B). The damage-scale check that ran alongside (convChk 54639674 tasks 0-2 on T, r3dChkQ 54639706 tasks 0-5 on R) was read on Dec 8: band 1.25e18 also collapses at Vg +1 V. Its 2D checks (decision E1; convFol 54680029 / r3dFolQ 54680074, read Dec 8) found that at Vg −2 V it falls 0.20-0.24 V after the 0.4-0.5 V window (p 0.0016, T-R), so Ian closed the band-only route as a collapse model (decision G1, Dec 8 15:48; [[current-status]]). Stage 1 is unaffected.
- **Vg −2 V check (decision C, Dec 8): done and read** (convChk 54639674 tasks 3-13 on T, r3dChkQ 54639706 tasks 6-16 on R; [[p-convergence]] section 12). B collapses inside the target's 0.4-0.5 V window on T and R, and HighK B stays flat. At p 0.00078 (decision D1, read Dec 8) B's fall is converged and its depth is 3.72-5.25 decades (T-R upper bounds), quoted as is (decision H1). Its recovery after the fall is a stated model limitation (decision I1). These are 2D, z-uniform results.
  - **Bias note for stage 1:** stage 1 runs at Vg +1 V. At the converged 2D protocol (p 0.0016, T and R), B's onset is 0.056 V later and its fall 0.67-0.71 decades deeper at Vg −2 V than at Vg +1 V. So 3D onsets and depths at Vg +1 V do not carry to the target bias (inference).
- **Waiting on:** S1-5 and the W 1 tasks (54639707_4, 54639708_1-3); then the whole of stage 1 is read with a checked read after every task's logs are checked. The 2D follow-ups D1, E1 and F1 (convFol 54680029 on T, r3dFolQ 54680074 on R) are done and read, and Ian's decisions G1, H1 and I1 (15:48) need no runs; none of them is a 3D run ([[current-status]]).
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

**Bias:** Vg +1 V. Planned on Dec 5 as Vd 0-4 V in 0.1 V steps (p 0.025, the step of the accepted runs, which went to 12 V). Under Ian's Dec 7 and Dec 8 decisions, stage 1 runs at 0.025 V steps × 4 fill passes (p 0.00625) to 2 V, with one step bracket at p 0.0016 (Sweep). The target bias is Vg −2 V; the 2D check there (read Dec 8) moves B's onset and depth, so stage 1 at Vg +1 V does not give target-bias onsets or depths (bias note under Status).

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

**Re-targeted strikes (Dec 8).** Same strike law, x0 and σ as the defaults; band 2e17 and trap 0.30 eV unless stated:
- **B** = y 0.60 µm at 3.2e18;
- **B′** = y 0.485 µm at 1.6e18 (coupling test only);
- **the 0.40 eV strike** = y 0.55 µm at 8e17 on band 3e17, trap 0.40 eV (the 2D "0.40 eV N1").

**Stage 1, re-targeted** (5 tasks, all to Vd 2 V). Proposed on Dec 8 after the 2D batch, **approved by Ian the same day (decision B, as proposed) and submitted at 10:19** as batch C by the HEMTRAD-FANGS session. T = triangles (FLOOXS), R = rectangles (FANGS init_2d=quad, which equal the 3D slice); the 3D runs are read against R.

| ID | Case | W (µm) | p | Job / task | Tests | Read against (R) |
|---|---|---|---|---|---|---|
| S1-1 | B, z 0..W/2 | 0.25 | 0.00625 | 54639707 / 0 | H1-H3 at small W | ½(N0 + B), N0, B |
| S1-2 | B, z 0..W/2 | 1 | 0.00625 | 54639708 / 1 | W trend | as S1-1 |
| S1-3 | 0.40 eV strike, z 0..W/2 | 1 | 0.00625 | 54639708 / 2 | does half a deep-trap collapse collapse? | ½(0.40 eV no-strike + 0.40 eV strike) |
| S1-4 | B over z 0..W/2, B′ over W/2..W | 1 | 0.00625 | 54639708 / 3 | coupling test only: one step or two | ½(B + B′) |
| S1-5 | S1-1 repeated | 0.25 | 0.0016 | 54639707 / 4 | step bracket: the p trend of S1-1 | ½(N0 + B) at p 0.0016 |

**Submission (Dec 8, 10:19; S1-1 completed by 14:21 in 3:47 h, the rest running at 15:28).** Study file `params/r3dS1.csv` in HEMTRAD-FANGS.
- **54639707:** `fangs-r3d/runs/20261208_r3dS1a`, 32 GB, 2 d; tasks 0 (S1-1, 0.025 V steps) and 4 (S1-5, 0.00625 V steps).
- **54639708:** `fangs-r3d/runs/20261208_r3dS1b`, 64 GB, 2 d; tasks 1-3 (S1-2, S1-3, S1-4, all at 0.025 V steps).
- **FANGS settings:** 3D, STRUMPACK, 8 CPU, LOAD_FAST, fill_iters 4; Vd 0-2 V at Vg +1 V; a 15 nm z line at W/2 (the strike edge); z profiles (zprof) at y 0.55 µm, as in G3.
- The 09:08 workstation reboot on Dec 8 killed the HEMTRAD-FANGS tmux session. It was restarted (tmux `fangs`) before the submission. HEMTRAD-FANGS reports each job with its task check; the outputs are rsynced from HPG.

How to read stage 1:
- **S1-4** is read as one step or two against ½(B + B′) on R, which has a step of 39 mA/mm at 0.40 V and one of 80 at 0.70 V.
  - The second step is B′'s half. Its size is a protocol number: on T it shrinks 86 / 60 / 40 mA/mm at p 0.025 / 0.00625 / 0.0016. Do not quote the B′ step's size as a result, in 2D or 3D.
  - Full-width B+B′ is a separate device, not a coupling bound (Results so far).
- **Bias at p 0.00625:** half-width steps read about 10% small (½(N0 + B) on R gives 37.9 mA/mm, against about 42 at fine p); depths read 1 decade or more too deep on R.
- **S1-5** gives the trend and a lower bound on the p 0.00625 error, not a converged depth: B's depth on R is 4.68 decades at p 0.0016 and 4.42 at p 0.00078, still falling.
- **Depths, floors and dips** are quoted as a T-R bracket. The current after a fall is quoted only up to 2 V and marked unconverged.

**R references for stage 1** (Pq = r3dPquad 54551704, BQ = r3dBatchQ 54567288; task numbers after the `/`):

| Reference | p 0.00625 | p 0.0016 | p 0.00078 |
|---|---|---|---|
| N0 | Pq/7 | Pq/14 | (N0 does not depend on p) |
| B | Pq/12 | Pq/19 | BQ/3 |
| B′ | BQ/5 | **missing** | |
| B+B′ (full width) | BQ/6 | **missing** | |
| 0.40 eV strike | Pq/10 | Pq/17 | BQ/2 |
| 0.40 eV no-strike (band 3e17) | BQ/7 | **missing** | |

- The three missing runs cost about 2 CPU-h each. They are needed only if the pair or the 0.40 eV case gets a bracket. They were not in Ian's Dec 8 decisions and stay open.
- A possible replacement partner, y 0.60 at 2.4e18, has no R runs yet (T only, at p 0.00625).

After stage 1 (every task's logs checked, then a checked read): a progress entry and a notification with f_eff, the onsets and the z profiles (stripe currents skipped, Dec 7). Ian then picks from stage 2.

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

**Measured 3D cost (batch B):** about 10.7 s per Newton iteration at W 0.25 and about 24-25 s at W 1, on 8 CPUs; memory about 18 GB at W 0.25 and 36 GB at W 1. The Dec 8 estimate below uses 10.7 s and 25 s; the Dec 7 batch B read (Results so far) had given about 9-10 s at W 0.25.

**Newton steps (Dec 5 basis, p 0.025):** 500-850 per 0-4 V curve, from the fs5 SiN 2D collapse runs (506-852 to 4 V; 807-1186 to 6 V). Add 50% for 3D bisections. At smaller p the iteration count grows about 1.8× per halving of the step (p series).

| Set | Tasks | CPU-h |
|---|---|---|
| FLOOXS 2D: S0-1, S0-4, M, G1 | about 45 | about 170 |
| FANGS 2D: G2a, G2b | about 26 | about 150 |
| G3 | 4 | about 120 |
| **Stage 1** (Dec 5 plan, p 0.025 to 4 V) | 5 | 250-400 |
| **Stage 1, re-targeted** (Dec 8, submitted; below) | 5 | 200-370 (≤ 560 with margin) |
| Stage 2 (all 16) | 16 | 1,200-2,000 |
| Stage 3 | 4 + 2 stresses | about 200 |

**Re-targeted stage 1 (Dec 8 estimate).** All tasks to 2 V.
- **Iterations are inferred from the 2D R logs** (NEWTON sums to 2 V), assuming 3D needs about as many as 2D R. One case supports it: W 0.25 N1 at p 0.025 took 707 iterations in 3D and 706 in 2D R.
- Each range runs from the N0-like count to the full-strike count. 2D R counts to 2 V: B 617 / 1436 / 4466 / 8026 at p 0.025 / 0.00625 / 0.0016 / 0.00078; N0 605 at p 0.00625 and 1970 at p 0.0016; the 0.40 eV strike 1287 and its no-strike case 745 at p 0.00625; B′ 1171 and B+B′ 1419 at p 0.00625.

| Task | Case | p | Newton iterations to 2 V | CPU-h |
|---|---|---|---|---|
| S1-1 | B half-width, W 0.25 | 0.00625 | 605-1436 | 14-34 |
| S1-2 | B half-width, W 1 | 0.00625 | 605-1436 | 34-80 |
| S1-3 | 0.40 eV strike half-width, W 1 | 0.00625 | 745-1287 | 41-72 |
| S1-4 | B on one half, B′ on the other, W 1 | 0.00625 | 1171-1419 | 65-80 |
| S1-5 | S1-1 repeated as the step bracket | 0.0016 | 1970-4466 | 47-106 |

- **Total:** 200-370 CPU-h, or 560 or less with the plan's 50% bisection margin.
- **Longest task:** about 13 h. **Memory:** about 36 GB at W 1 and 18 GB at W 0.25.
- **Not chosen on Dec 8:** B2 (replace B′ with y 0.60 at 2.4e18) and B3 (all of stage 1 at p 0.0016, about 500-860 CPU-h, inference).
- **Asks as submitted:** 32 GB for the W 0.25 job (54639707) and 64 GB for the W 1 job (54639708), 2 d each, 8 CPU.

**Totals (Dec 5 plan):**
- about 850 CPU-h to the stage 1 answer, and about 3,000 CPU-h in all;
- every task fits the 4-day limit, and stage 1 runs at once on ee1-b (5 × 8 CPUs, ≤ 64 GB each);
- these were estimates; G3 has since measured the 3D time per Newton iteration on c3d (above: close to the table at W 0.25, lower at W 1).

**Storage:** under 3 GB in the HPG home (23 GB free). That covers CSVs, the 2D states (about 15 MB each) and a few VTK snapshots (about 0.1 GB each), deleted after the rsync. No 3D states are kept.

**Time to the stage 1 answer (Dec 5 estimate):** about 1-2 weeks. Most of it is the code changes, the FANGS port and the gates; stage 1 itself takes under a day.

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
  - `sweeps/params_r3dRegress.txt`, `params_r3dMap.txt`, `params_r3dG1.txt` (and `params_costLeanLoad.txt` / `params_costLeanStress.txt`) for the 2D runs; `params_vdStep.txt`, `params_pConv.txt` and `params_convBatch.txt` for the p series and the 2D batch on triangles; `params_convChk.txt` (ddd2913) for the Dec 8 scale and Vg −2 V checks on triangles;
  - FANGS tables stay private and are cited by commit and job ID (stage 1: `params/r3dS1.csv` in HEMTRAD-FANGS; outputs rsynced to `results/fangs_r3d/`, as for batch B);
  - `progress.md` entries by case ID.
- **Measured comparisons** stay in untracked notes.

## Decisions for Ian

**Ian's decisions (2026-12-08, after the batch read; progress.md 10:13).** Put to him at 10:09. He approved the sbatch of all three items below, and all three were submitted the same morning (progress.md 10:17-10:19). A and C were read on Dec 8 (Status); Ian answered decisions D-F from that read (Vg −2 V depth, band-only route, recovery after the fall) at 14:06 with D1, E1 and F1, and decisions G-I from their results at 15:48 with G1 (band-only route closed), H1 (depth quoted as 3.72-5.25 decades) and I1 (recovery a stated limitation) ([[current-status]]); none of them is a 3D run.
- **Decision B, the re-targeted stage 1** (Sweep, Cost): **approved as proposed and submitted** (54639707, 54639708; task map under Sweep).
  - The set: S1-1 B half-width at W 0.25; S1-2 the same at W 1; S1-3 the 0.40 eV strike half-width at W 1; S1-4 B|B′ at W 1, as a coupling test only; S1-5 = S1-1 at p 0.0016, the step bracket.
  - All other tasks run at p 0.00625 to 2 V, Vg +1. Estimate: about 200-370 CPU-h (≤ 560 with margin); the longest task is about 13 h.
  - Not chosen: B2 (replace B′ with y 0.60 at 2.4e18) and B3 (all of stage 1 at p 0.0016).
- **Decision A, the damage scale: A1.**
  - Dense strikes carry the SiN collapse (band 2e17 + B). Under the converged protocol the 28 V stress-only band 6e17 becomes a smooth current loss.
  - A damage-scale check ran alongside, so a band-only collapse stayed open for the paper: R in r3dChkQ 54639706 tasks 0-5, T in convChk 54639674 tasks 0-2 (case list in [[p-convergence]] section 11; read Dec 8; decision G1 then closed the band-only route as a collapse model, superseding E1). Stage 1 is unaffected.
  - Not chosen: A2 (refit the band to 1.5e18 now) and A3 alone (check first, then decide).
- **Decision C, a converged Vg −2 V check: submitted, done and read on Dec 8** (Status).
  - SiN B, the 0.40 eV strike and HighK B, at p 0.00625 and 0.0016, on T (convChk tasks 3-5 at 0.025 V steps, 6-8 at 0.00625 V steps) and R.
  - References at 0.025 V steps: SiN and HighK pre-irradiation; no-strike SiN 2e17, SiN 3e17 at 0.40 eV and HighK 2e17 (convChk tasks 9-13).
  - On R, r3dChkQ tasks 6-16 are the same cases as convChk 3-13.
- **Jobs (all pending on priority at about 10:25, Dec 8; convChk and r3dChkQ done and read the same day; stage 1: S1-1 done by 14:21, the rest still running at 15:28):**
  - convChk 54639674: FLOOXS T, 14 tasks, `sweeps/params_convChk.txt` (ddd2913), `results/20261208_convChk`. The first submit, 54639305, failed at once on a wrong PARAMS path; nothing ran.
  - r3dChkQ 54639706: FANGS 2D R, 17 tasks, `fangs-r3d/runs/20261208_r3dChkQ`, labels `q_` + the FLOOXS label.
  - Stage 1: 54639707 and 54639708 (Sweep).
- **Still open (not in Ian's Dec 8 answer):** finer-p runs of the dense-map candidates (y 0.55 at 1.6e18, y 0.485 at 2.4e18), and the three missing R references at p 0.0016 (B′, B+B′, the 0.40 eV no-strike case; about 2 CPU-h each, needed only if the pair or the 0.40 eV case gets a bracket).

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
- **Ian (2026-12-07):** skip the stripe currents for now. FANGS exposes only contact currents, so G2/G3 and stage 1 use the contact current and z profiles; stripes are reconsidered if stage 1 shows a staircase. The port runs in the HEMTRAD-FANGS session (restarted Dec 7, and again Dec 8 after the workstation reboot).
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
- **B′ (y 0.485 at 1.6e18) is not converged:** DD 173 / 120 / 80 on T at p 0.025 / 0.00625 / 0.0016 (r3dG1 4, convBatch 5, convBatch 15). Its onset stays at 0.70 V. On R it exists only at p 0.00625 (BQ/5: DD 159, 0.84 decades). It shrinks by a steady factor with no sign of flattening, so its limit is unknown (unlike A, which flattens into a dip).
- **The 0.40 eV strike: onset and fall size converged on R, depth not.** On R, onset 0.425 / 0.434 V and DD 105.9 / 100.8 at p 0.00625 / 0.00078; depth 1.92 / 1.17 decades, still falling. On T its fall size is not converged (83 at p 0.00078, still −6% per halving). Extrapolated, it is a fall of about 1 decade or less on R (about 0.6 or less on T) with strong recovery, not a collapse of about 3 decades.
- **Dense-strike map (T, p 0.00625, convBatch 5-13), four groups:**
  - full collapses near 0.4 V: y 0.55 at 1.6e18 (0.425 V, 3.3 decades), y 0.485 at 2.4e18 (0.375 V, 3.9) and B (0.375 V, 4.6). The first two have not been run at finer p; calling them converged is an inference from B;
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
- **Bias:** every run here, and stage 1, is at Vg +1 V. The converged 2D check at the target Vg −2 V (convChk 54639674 tasks 3-13 on T, r3dChkQ 54639706 tasks 6-16 on R, read Dec 8; [[p-convergence]] section 12) puts B's onset 0.056 V later and its fall 0.67-0.71 decades deeper at p 0.0016 than at Vg +1 V, so onsets and depths cannot be carried over to the target bias (inference).
- **Cost:** Newton iterations grow about 1.8× per halving of the step (the re-targeted stage-1 estimate is in Cost).

**Stage 1, S1-1 first look (progress.md 2026-12-08 15:28; unverified: one task, no checked read).** S1-1 = 54639707_0: B over z 0..W/2 at W 0.25, p 0.00625, Vg +1 V, FANGS 3D (rectangles). COMPLETED by 14:21 in 3:47 h with RADIV DONE, NEWTON MAX 12, and a clean FANGS task check; rsynced to `results/fangs_r3d/20261208_r3dS1a/task_0` with its 81 zprof files.
- **No drop at all:** DD 0, no negative step and no hyst hit. Id 93.9 / 160.8 / 311.5 / 439.1 mA/mm at 0.25 / 0.45 / 1 / 2 V.
- **Against the R references at p 0.00625:** S1-1/N0 holds at 0.919 from 0.1 to 0.5 V, then falls slowly to 0.907 at 1 V and 0.778 at 2 V. The parallel-column curve ½(N0+B) instead steps 121.6 → 83.7 mA/mm at 0.40-0.425 V.
- **f_eff** is about 0.08 at 0.45 V, which is the pre-fall conductance offset only, against 0.5 for parallel columns (hypothesis H1 in the table above); it is about 0.22 at 2 V.
- **z profiles at y 0.55 µm:** the struck half stays depleted but not pinched off (n2DEG 6.0e18 at the struck wall against 1.8e19 at the clean wall at 2 V) and stays cold (Te 300 K against 332 K on the clean wall).
- **Inference:** at W 0.25 the clean neighbour holds the struck half below its switching point, as H2 (current spreading) predicts.
- The full checked read waits for the other four tasks: S1-5 (54639707_4, the p 0.0016 bracket of S1-1) and the W 1 tasks S1-2 to S1-4 (54639708_1-3).

## First steps (done)

Branch r3d written and merged (c7e7486, Dec 5); batch A Dec 5; port spec sent (to HEMTRAD-FANGS on Dec 7); S0-3 passed Dec 7; batch B submitted Dec 7; the p series run and read Dec 7; the 2D batch (convBatch, r3dBatchQ) submitted Dec 7 and read Dec 8; the re-targeted stage 1 approved and submitted Dec 8 (54639707, 54639708; S1-1 completed the same day), with the 2D scale and Vg −2 V checks (convChk 54639674, r3dChkQ 54639706; read Dec 8) and their 2D follow-ups (convFol 54680029, r3dFolQ 54680074; read Dec 8).

Related: [[p-convergence]] (the converged-limit tables of the p series and the 2D batch), [[fangs-port-spec]] (what FANGS must build, levers, output contract, gates), [[3d-plan]] (FLOOXS 3D support, the brick-gradient fix, the Nov 12-18 runs), [[step-search-28v]], [[step-mechanism]], [[damage-region-map]], [[critical-strike]], [[damage-model]], [[levers]], [[mesh]], [[flooxs-builds]], [[stress-library]], [[hpg-workflow]].
