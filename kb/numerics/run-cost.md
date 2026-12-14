---
title: Where 2D run time goes
tags: [numerics, cost, solver, hpg]
date: 2026-12-14
source: workflow wf_18f7084b-168 (4 read-only investigations of 3,882 HPG SLURM logs and sacct since 2026-09-01, a synthesis, a red-team recount); node partitions checked with sinfo 2026-12-05; small-p and 3D costs from the batch read of 2026-12-08 (workflow wf_accb8cb6-87c); the Dec 8 jobs (convChk 54639674, r3dChkQ 54639706) from progress.md 2026-12-08 10:17-10:19; measured stage-1 3D cost (54639707 / 54639708) from the checked read wf_d2964947-5d7 (run.json wall times, NEWTON sums) and the sacct MaxRSS logged in progress.md 2026-12-08 22:10 and 2026-12-09 17:06; measured stage-2 3D cost (54968356 / 54968358) from the checked read wf_055b6a20-be9; measured stage-3 3D cost (r3dS3a 55131181, r3dS3q 55131182, S1-3x 54968357_4, S2-7b 55121350_6) from the checked read wf_b6f2cb36-4f8 (`results/fangs_r3d/reads/s3read/final_s3.md`, Q1), with the MaxRSS values and the S3-tileov rerun 55425473_3 from progress.md 2026-12-12 08:46-11:04; the rerun's measured cost from its checked read wf_9bd73d84-6d5 (`results/fangs_r3d/reads/s3bread/final_s3b.md`, Q1), with its MaxRSS and MaxRSS polls from progress.md 2026-12-12 11:04-13:46 and 2026-12-14 09:45
---
# Where 2D run time goes (2026-12-05)

Ian, 2026-12-05: runs used to finish in under an hour and now take several hours. This note records where the time goes, how much each cause matters to the results, and the tests proposed to cut it. Parse scripts: `/tmp/claude-1000/-home-staffian-HEMTRAD/4302c099-402f-472b-bcca-0d3949364b31/scratchpad/` (session scratch, not kept).

## When it changed

The runs under an hour all used the 36-38k-point deck mesh with no stress solve inside the task:
- pulsedIV maps, Sep 24 to Oct 21: 0.1-0.8 h;
- radIV pre-irradiation and placed damage (radCal1 Oct 23, radMap1 49570571 Nov 4): 0.3-0.6 h.

Three changes followed:
1. **The 17 V stress was solved inside every task** (radDam1, Oct 23): 3.5-7.7 h.
2. **stressLoad (Nov 15)** took the stress out of the tasks, but the load runs kept the library mesh, 88-103k points (meshY since Nov 5).
3. **The sweep got longer:** 120 Id-Vd points (Vd_step 0.1 since Oct 27, Vd_max 12 since Nov 17).

**radMap1 (0.56 h) against fxFieldStrike1 (3.29 h), both on Rome nodes: 5.9× slower.**
- Seconds per Newton iteration rose ×3.6 (36k → 88k points).
- Newton iterations per task rose ×1.63: more Vd points, the 101-point Id-Vg dropped, and 11.2 → 14 iterations per point.

## Where the time goes now

Measured, per Newton iteration on fs5 (103,104 points):
- assembly 0.96 s;
- LU 2.6 s (72% of the iteration);
- update 0.36 s.

FLOOXS refactorises every iteration. It already reuses the symbolic analysis.

| | fs5 SiN (54018786_0-5, Milan) | fs5 HighK (_12, _13, Milan) | fxFieldStrike1 (52761027, Rome, 311 h of solver time) |
|---|---|---|---|
| Elapsed | 1.6-2.7 h | 3.9, 4.2 h | clean SiN 2.2-5.5 h; HighK give-ups 5.7-10.1 h |
| FillStep solves (4 per Vd point) | 61-69% | 13% | 34% |
| Bias steps | 31% | 12% | 20% |
| Failed attempts | 0 | 70-77% (9 attempts × 300 iterations) | 44% (137 h) |
| Setup, damage, ramp | ~5% | ~1% | ~5% |

**What drives it, largest first:**
1. **Points in the mesh.** The cost per iteration rises about as N^1.45 on the same nodes: 1.5 s at 36k, 2.2 s at 47k, 5.4 s at 88k, 9.5 s at 160k (Rome).
2. **Node type.** Milan (partition `hpg-milan`, 64 cores, e.g. c0709a-c0711a) runs the same work in 0.56× the time of Rome (`hpg-default`), with identical Newton tables: clean-up task 4 took 6,815 s on Rome (54247315_4) against 3,822 s on Milan (54300382_4). `sweeps/radIV.slurm` asks for `--partition=hpg-milan,hpg-turin` (Ian, 2026-12-05), so a task never lands on Rome unless `sbatch --partition` overrides it.
3. **FillStep:** four extra solves per Vd point (`fillIters` 4, `drivers/radIV.tcl:236`). This is the capture ratchet that makes the collapse.
4. **Failed attempts run to `Math iterLimit 300`** (`model/rfdevice.tcl:22`).
   - **Load runs.** Every one of the 251 attempts that hit 300 is a two-cycle that settles by iteration 2-15, with an update just above `updateLimit` 1e-3 (median 1.15e-3). The largest update is always Nitride DevPsi and the largest residual AlGaN Qfn. No converged Id-Vd solve in 48,315 took more than 22 iterations.
   - **Bisection works at once or not at all.** In the 53 tasks that did not give up, all 107 rescues came at the first halving. One give-up task needed two levels. The rest fail every level down to `retryDepth` 8.
   - **FLOOXS counts non-improving iterations but never stops on them** (`~/flooxs/src/diffuse/Newton.cc:232`).
5. **Vd range.** All 35 first drops in the 80 accepted curves start at 0.4-2.5 V. Six of 41 drops start above 4 V (6.8-11.5 V), all in single-strike SiN cases, and on fs5 those moved or vanished. The 0-6 V half is 46-54% of a SiN task and 15% of a HighK task.
6. **Stress solves** (19-48 h) are 75-92% failed attempts. Most diverge to a UMFPACK "out of memory" or NaN within 10-30 iterations; nine converged solves took 50-140. In fxFsMeshStress 54018785_0, failures by step size were 28 at 1 V, 56 at 0.5 V, 100 at 0.25 V and 193 at 0.125 V, because every step starts again from the full `stressStep`.

**Costs nothing now:** energy balance (off in every radIV run), Id-Vg (`doIdVg 0`), vdCuts, emitRest. occSafe costs at most a few %. Each task uses one CPU (TotalCPU = elapsed).

## How necessary each cause is

| Cause | Class | Evidence |
|---|---|---|
| 5 nm at the strikes | **required** | After the first drop (1.5-4 V), the library mesh (10 nm) differs from fs5 by 17% (N1), 34% (N2) and 18% (N3) ([[step-search-28v]]) |
| The rest of the fs5 mesh: 7.5 µm buffer, `yCoarse` 1, the 5 nm patches over y 0.96-2.56 µm | **reducible, needs a test** | The patches were made for the old plain strikes at y 0.8-2.4. The field-scaled strikes sit at y 0.47-0.65. Cutting the buffer to 1.5 µm with `yCoarse` 2 added 1.6% at 1 V in 2D ([[3d-plan]]) |
| Milan nodes | **free** | Measured 0.56×, identical numbers. It may mean a longer queue |
| iterLimit 300 in load runs | **removable** (solver only) | No converged load-run solve needs more than 22 iterations. Caution: in Oct (pulsedIV with energy balance, job 45801978) a limit of 50 changed post-collapse Id, because there converged solves needed more than 50 ([[retry-bisection]]). So a run with a low limit has to be checked for converged solves near the limit |
| retryDepth 8 | **reducible to 3** | Rescues come at the first or second halving |
| HighK stops at 9-11.5 V | **numerical; Ian decides** | The two-cycle sits just above `updateLimit`. A looser tolerance (`updateLimit` 2e-3, or insulator DevPsi Abs/Rel 1e-1 like the semiconductors) or a smooth max in the fill-only term (`Poisson.tcl:80`) would likely remove it. Both change the numbers slightly |
| FillStep × 4 | **required in kind** | `fillIters` 4 and 8 agree within one step; 2 moves the onset 0.3 V and the depth 20× (job 46462234, pulsedIV late set, [[trap-sensitivity]]). **This does not carry over to the rad model (2026-12-07, vdStep 54545785):** there the collapse depth is set by p = `Vd_step`/`fillIters`, the drain voltage added per fill pass, with the opposite sign (fewer passes per volt, deeper drop); the one-strike drop is 104 / 52 / 25 mA/mm at p 0.025 / 0.0125 / 0.00625 and 0.05 V with 2 passes equals 0.1 V with 4 ([[step-search-28v]], [[3d-strike-sweep]]). **The convergence series is done** (pConv 54551690 and convBatch 54566907 on triangles, FANGS r3dPquad 54551704 and r3dBatchQ 54567288 on rectangles, down to p 0.00078): the onsets of B, the 0.40 eV strike and N1, and strike B's fall size, converge; depths, floors and the recovery after a fall do not; the stress-only and one- and two-strike drops shrink to residual dips ([[p-convergence]], [[model-caveats]]). `fillIters` 3 failed test C5 (below). Ending FillStep after a one-iteration solve changes the capture (TeTrap still relaxing), so it is a model change |
| Vd_step 0.1 V | **smaller for quoted numbers** (Ian, 2026-12-07) | Because the collapse depends on p (row above), quoted numbers use the converged protocol: 0.025 V steps or finer with 4 passes (p 0.00625 or smaller), checked against the finest step. Results at 0.1 V (p 0.025) are labelled the fixed-pass protocol ([[p-convergence]]). Newton iterations grow about 1.8x per halving of the step (Cost of small p, below). Post-collapse Id also depends on the step history ([[retry-bisection]]) |
| Vd_max 12 V | **scope decision** | Screening runs could stop at 6 V. Mesh checks (the fs5 late drops sit at 10-12 V, and fs2p5 was judged up to 12 V) and the data pack (it quotes 12 V currents) keep 12 V |
| Stress step restarting at full size | **reducible** (solver only) | Starting each step at the last size that worked would skip most failed attempts |

## Tests (approved by Ian and run on 2026-12-05; results below)

**Pass criteria:**
- **identical:** the Id-Vd CSV is byte-identical to the original;
- **close:** over the Vd range both curves reach: the same number of drops (`common.drop_episodes`, 8 mA/mm hyst), each starting within one Vd step (0.1 V) and within 10% in size; Id within max(2%, 1 mA/mm) away from drops; Id at the last shared Vd within max(5%, 1 mA/mm); the same stop Vd, except C6, which must reach 12 V.
- `analysis/costCompare.py <test_run> [<ref_run>]` gives these verdicts and each task's Newton work. Its reference is the fs5 loads by default; for C2 it also needs a relative difference of at most 1e-9.

| # | Change | Cases | Pass | Expected |
|---|---|---|---|---|
| C1 | new radIV lever `loadIterLimit` (default 300, set between `Initialize` and `device init`, as pulsedIV's `sweepIterLimit`) at 50, with `retryDepth` 3, on `hpg-milan` | HighK fs5 N0 and N1 (54018786_12, _13) | identical, same stop Vd, no converged solve above 25 iterations | 3.9-4.2 h → about 1.3 h |
| C2 | 4 CPUs with threaded BLAS (`OPENBLAS_NUM_THREADS` 4) | SiN fs5 N1 (54018786_1) | identical, or 1e-9 relative | unknown; the LU is 72% of each iteration |
| C3 | lean 2D mesh (the 3D plan's c3d: buffer 1.5 µm, `yCoarse` 2, 5 nm over y 0.42-0.71 µm, about 23k points): two new 28 V stresses, then the fs5 load cases | SiN N0, N1, N1 at 0.40 eV; HighK N0, N1 | close, against fs5 | about 4-8× less time per iteration: a SiN run about 0.3-0.5 h |
| C4 | adaptive stress step (start at the last good size, double after two successes), a new lever off by default | the two c3d stresses of C3, run both ways | Estress within 1e-3 relative in the damage window; SiN N1 load close | stresses several times faster (estimate) |
| C5 (Ian) | `fillIters` 3 | SiN N1, 0.40 N1, HighK N1 | close | about 15% |
| C6 (Ian) | `updateLimit` 2e-3 | HighK N1, SiN N1 | close; HighK flat to 12 V | removes the HighK give-ups |

C3 is the same work as steps S0-4 and G1 of [[3d-strike-sweep]]. If it passes, 2D runs move to the lean mesh and the 3D sweep starts from validated 2D references.

**Lean mesh, measured:** 22,080 nodes against fs5's 97,502 (local build, 2026-12-05). A 2 V stress on it took about 2 min locally.

**Turin:** `hpg-turin` (hpg4 GPU nodes, 96 cores, L4). turinChk 54368310 (lean SiN N1) was byte-identical to Milan 54341307_1, in 11.2 min against 13.5 min; converged-solve time 0.82× Milan's (621 s against 761 s, the same 619 solves). Since 2026-12-05 `sweeps/radIV.slurm` asks for `hpg-milan,hpg-turin`, and a task starts on whichever has room first.

## Results (2026-12-05, all on Milan, from the worktree `HEMTRAD-wt/cost` at d6633ff)

All the test runs were judged with `analysis/costCompare.py`, after their logs were checked: no crashes, no cores, and no GAVE UP except the HighK stops that the references also have. The references are the fs5 loads (54018786; SiN N1 2.48 h, HighK N0/N1 3.94 / 4.20 h).

| # | Job | Result | Time | Verdict |
|---|---|---|---|---|
| C1 | costIter 54341304 | HighK N0, N1 byte-identical, with the same stops at 9.0 and 10.5 V. The most iterations in any converged solve: 20 of the limit of 50. Each give-up costs 4 attempts of 50 iterations, against 9 of 300 | 1.09, 1.42 h against 3.94, 4.20 h | **pass: adopt for load runs** |
| C2 | costThreads 54341305 | SiN N1 on 4 CPUs (threaded OpenBLAS), up to 3.0e-7 relative from the 1-CPU curve (rounding) | 1.88 h against 2.48 h: 1.32× faster for 5.4 CPU-h against 2.5 | **not worth it: keep 1 CPU** |
| C3 | costLeanStress 54341306 (fixed ramp), costLeanLoad 54341307 | The lean mesh (22,080 nodes). Every case has the same drops in count, onset (same Vd) and size (within about 2%), and its 12 V current within 0.5%. Before the drops it reads 1.5-1.7% high in every case (the 1.5 µm buffer and the coarse ends, [[3d-plan]]). CLOSE for SiN N0, N1, N3 and 0.40 eV N0. Formally DIFFERENT for N2 and 0.40 eV N1, only by 1.1-1.2 mA/mm at near-zero current after the collapse, and for HighK N0, whose give-up moved from 9.0 to 9.1 V (HighK N1: 11.0 against 10.5 V; both flat) | 28 V stresses 0.5-0.9 h against 19.2 h (HighK) and 31.7 h (SiN) on fs5; loads 10-15 min (SiN) and 26-33 min (HighK, with 300-iteration give-ups) against 1.6-4.2 h | **pass, with the 1.6% offset: Ian decides where to use it** |
| C4 | costLeanStress 54341306 (adaptive), costLeanLoad task 8 | `stressAdapt` 1 halves the failed steps (SiN 42 against 85; HighK 50 against 77). At 28 V, Estress agrees with the fixed-step state within 7.1e-6 relative (SiN) and 6.6e-8 (HighK) in the damage window, and the (E/5e5)⁴ damage within 1.6e-5. The SiN N1 load on it is CLOSE to the fixed-step lean run | SiN 29 min against 46; HighK 44 against 54 (18-36% less) | **pass: adopt for new stresses** |
| C5 | costFill 54341308 | `fillIters` 3 keeps the onsets and drop counts but changes the capture after the collapse. SiN N1's first drop goes to 157 mA/mm against 176 (20% deeper), and Id at 1.5-3 V is 8-12% lower. The 0.40 eV N1 creep is about half (0.6 against 1.4 mA/mm at 1.5 V; 4.9 against 10.1 at 3 V). HighK N1 is CLOSE and gives up at 10.6 V as before | SiN 1.91 h against 2.48 h; HighK 4.11 h against 4.20 h | **fails: keep `fillIters` 4** (4 and 8 agree, job 46462234) |
| C6 | costUpd 54341309 | `newtonUpdateLimit` 2e-3 reached the solver (5% fewer iterations), and SiN N1 moved by at most 5e-4 mA/mm (1.9e-6 relative). HighK N1 is byte-identical and **still gives up at 10.6 V**: in the bisection the two-cycles now settle just above the new limit (2.0-3.6e-3, against 1.0-1.7e-3 at 1e-3) | SiN 2.04 h; HighK 4.06 h | **fails its aim: keep 1e-3** |

**What C6 says about the HighK stops.** The two-cycle is not a fixed small residual that a looser tolerance lets through. When the limit doubles, the bisection still ends on cycles just above it, at the same Vd. So the stops at 9-11 V are a property of the equations at that state, not of the tolerance.

**Smooth max test (smoothMax 54370115, Ian approved, 2026-12-05): the fill-only max is not the cause.** The new lever `fillSmooth` (`model/Poisson.tcl`, default off) smooths the max in the solved trap charge; `CaptureTraps` keeps the exact max. On the lean mesh, HighK N1 still stops at 11.0 V at s 1e-3 and 1e-2, as without it, with the same two-cycle: AlGaN Qfn residual alternating 5.5e5 / 1.8e5, Nitride DevPsi update 1.86e-3. SiN N1 moves by at most 0.4% (1e-3) and 3.3% (1e-2). The cause of the cycle is open. It is not trap-related: an undamaged SiN run on the lean mesh (no traps; r3dG1 54379369 task 0) stops at 10.75 V with the same two-cycle, AlGaN Qfn residual 2.8e5 / 8.6e5 and Nitride DevPsi update 1.94e-3. Candidates are non-smooth terms in the AlGaN carrier equations (a mobility on |grad Qfn|, `abs(Doping)` at `AlGaN.tcl:53`). Locating the cycling node from the `Qfn_NewtonRHSError` field of a failed attempt would narrow it. The stops are above the range where the HighK curve does anything (flat to 9 V in every case), and C1 makes them cheap.

**Measured cost now (Milan, 1 CPU):**

| Run | fs5, as before | With the proposed defaults |
|---|---|---|
| SiN load to 12 V | 1.6-2.7 h | lean mesh: 10-15 min |
| HighK load to 12 V | 3.9-4.2 h | C1 on fs5: 1.1-1.4 h; lean mesh with C1: about 10 min (estimate: the lean runs took 26-33 min with 300-iteration give-ups) |
| A screening run to 6 V | | about half of the 12 V time for SiN; 15% for HighK |
| A new 28 V stress | 19-32 h | lean mesh with `stressAdapt`: 0.5-0.75 h |

All the load times above are at 0.1 V steps (p 0.025). Smaller steps cost more Newton iterations (next section).

## Cost of small p and of 3D (2026-12-08; 3D stages 1, 2 and 3 measured 2026-12-09, 12-10 and 12-12; the S3-tileov rerun 12-14)

From the batch read of 2026-12-08 ([[p-convergence]]) and the stage-1 read of 2026-12-09. p = `Vd_step` / `fillIters`, with `fillIters` 4. R = FANGS 2D on rectangles (`init_2d=quad`, equal to the 3D slice). Strike B = y 0.60, 3.2e18; B′ = y 0.485, 1.6e18; the 0.40 eV strike = band 3e17, trap 0.40 eV, strike at y 0.55.

**Newton iterations to 2 V on R** (summed NEWTON lines of the r3dPquad 54551704 and r3dBatchQ 54567288 logs):

| Case | p 0.025 | p 0.00625 | p 0.0016 | p 0.00078 |
|---|---|---|---|---|
| Strike B | 617 | 1436 | 4466 | 8026 |
| N0 (no strike) | | 605 | 1970 | |
| 0.40 eV strike | | 1287 | | |
| 0.40 eV no-strike | | 745 | | |
| B′ | | 1171 | | |
| B+B′ (full width) | | 1419 | | |

- Iterations grow about 1.8x per halving of the step.
- A collapse costs more than a smooth curve at the same p: B 4466 against N0 1970 at p 0.0016.

**3D (FANGS, c3d, STRUMPACK on 8 CPUs):**
- Batch B (G3, to 4 V at p 0.025): about 10.7 s per Newton iteration at W 0.25 and 25 s at W 1; memory about 18 GB at W 0.25 and 36 GB at W 1. W 0.25 pre 36 min, N0 1.5 h, N1 2.1 h; W 1 pre 1.7 h ([[3d-strike-sweep]]).
- 3D needed about as many iterations as 2D R in the one case compared there (W 0.25 N1 at p 0.025: 707 against 706).

**Stage 1, measured (decision B; 54639707 and 54639708, Dec 8-9; FANGS 3D, STRUMPACK, 8 CPU, LOAD_FAST, fill_iters 4; all to 2 V at Vg +1 V; [[3d-strike-sweep]]).** Wall time from run.json (the slurm logs print none), CPU-h = wall × 8, Newton iterations summed from the logs; MaxRSS from sacct as logged in progress.md (the read could not re-check it from the rsynced files).

| Task | Case | W (µm) | p | Wall (h) | CPU-h | Newton iterations | s / iteration | MaxRSS |
|---|---|---|---|---|---|---|---|---|
| S1-1 (54639707_0) | B over half | 0.25 | 0.00625 | 3.78 | 30 | 1358 | 10.0 | not logged |
| S1-5 (54639707_4) | B over half | 0.25 | 0.0016 | 11.70 | 94 | 4227 | 10.0 | 18.7 GB |
| S1-2 (54639708_1) | B over half | 1 | 0.00625 | 12.75 | 102 | 1513 | 30.3 | 39.2 GB |
| S1-3 (54639708_2) | 0.40 eV strike over half | 1 | 0.00625 | 10.77 | 86 | 1341 | 28.9 | 40.3 GB |
| S1-4 (54639708_3) | B \| B′ | 1 | 0.00625 | 14.86 | 119 | 1837 | 29.1 | 41.4 GB |

- **Stage 1 used 431 CPU-h (53.9 h × 8), against the Dec 8 estimate of 200-370 CPU-h** (560 or less with a 50% bisection margin, so inside the margin). The longest task, S1-4, took 14.9 h against the 13 h estimated.
- **W 1 ran 29-30 s per iteration, against the 25 s assumed** (from batch B), at 39-41 GB (asked 64 GB); W 0.25 ran 10.0 s, as assumed.
- **Iterations:** the half-width tasks stayed within about 5% of the full-strike 2D R count at the same p (S1-1 1358 and S1-5 4227 against B 1436 and 4466; S1-2 1513 against 1436; S1-3 1341 against the 0.40 eV strike's 1287), so the W 1 tasks ran just above the top of their 2D-based ranges. S1-4 took 1837, 29% above full-width B+B′ (1419), with three bisected intervals (8 fill passes each instead of 4).
- **p 0.0016 costs 3.1× p 0.00625** in 3D (S1-5 against S1-1: 4227 against 1358 iterations, same s per iteration).
- **Scaled from these (inference; not run):** W 0.5 about 10 h / 80 CPU-h, W 2 about 23 h / 180 CPU-h (96 GB ask), W 4 about 29 h / 230 CPU-h; a W 1 p bracket (S1-2 at p 0.0016) about 320 CPU-h. S1-3 to 4 V (S1-3x 54968357_4) was estimated at 220 CPU-h and used 151.2 (stage 3, below).
- Not run: all of stage 1 at p 0.0016 (B3, not chosen on Dec 8; estimated then at 500-860 CPU-h).

**Stage 2, measured (r3dS2a 54968356 and r3dS2q 54968358, Dec 9-10; as stage 1, to 2 V; [[3d-strike-sweep]]):**

| Task | Case | W (µm) | z planes | Wall (h) | CPU-h |
|---|---|---|---|---|---|
| S2-c75 (54968356_0) | B over 0.75 of W | 1 | 15 | 13.10 | 104.8 |
| S2-c90 (_1) | B over 0.90 | 1 | 13 | 11.25 | 90.0 |
| S2-c95 (_2) | B over 0.95 | 1 | 14 | 12.06 | 96.4 |
| S2-tile (_3) | B and the y 0.485 partner, half each | 1 | 15 | 10.33 (to 1.275 V) | 82.6 |
| S2-7 (_5) | B over half, finer z edge | 0.25 | 13 | 7.15 | 57.2 |
| six R references (54968358_0-5) | 2D, 4 CPU | – | – | 0.2-0.95 each | 13.1 in all |

- **r3dS2a 431.0 CPU-h plus r3dS2q 13.1** (that stage 1 also totals 431 is a coincidence). The stage-2 leftovers S1-3x and S2-7b ran with stage 3 and are listed in its table (below), but are booked to stage 2 (698 CPU-h in all).
- **A W 1 task to 2 V costs 86-119 CPU-h** (stages 1 and 2, 10.8-14.9 h). At W 0.25, 13 z planes (S2-7) cost 1.9× the 9 planes of S1-1 (57.2 against 30 CPU-h).

**Stage 3, measured (r3dS3a 55131181 and r3dS3q 55131182, Dec 10-11, with the stage-2 leftovers S1-3x 54968357_4 and S2-7b 55121350_6; as stage 1; [[3d-strike-sweep]]).** The r3dS3a tasks are at Vg −2 V to Vd 1 V, W 1, p 0.00625; the 2D partner reference (r3dS3q) runs to 2 V. Wall time from run.json (S3-tileov: its UTC start subtracted from the oom_kill time, which is logged in local time), CPU-h = wall × 8, Newton iterations summed from the logs. MaxRSS is not in the rsynced files; the three values below are from sacct as logged in progress.md. The S3-tileov rerun (55425473_3, Dec 12-13) is the same row of the same table, run alone.

| Task | Case | W (µm) | z planes; edge / wall cell (nm) | Wall (h) | CPU-h | Newton iterations | s / iteration | Data to | MaxRSS |
|---|---|---|---|---|---|---|---|---|---|
| S3-half (55131181_0) | B over half, Vg −2 V | 1 | 15; 15.5 / 177 | 4.04 | 32.3 | 502 | 29.0 | 1 V | not logged |
| S3-c95 (_1) | B over 0.95, Vg −2 V | 1 | 14; 13.7-14.4 / 313 (z 0) and 11.4 (z W) | 5.30 | 42.4 | 756 | 25.2 | 1 V | not logged |
| S3-tile (_2) | B and the partner, half each (touching), Vg −2 V | 1 | 15; 15.5 / 177 | 9.23 | 73.8 | 1253 | 26.5 | 1 V | not logged |
| S3-tileov (_3) | B to z 0.56, the partner from 0.44 (overlapping), Vg −2 V; hpg-milan (EPYC 75F3), 64 GB | 1 | 23; 15 / 152 | 6.74 to the kill | 53.9 | 352 (321 to 0.425 V) | 68.9 | 0.425 V, partial | 63.5 GiB, killed at 64 GB |
| S3-tileov rerun (55425473_3) | the same row; hpg-turin (EPYC 9655P), 128 GB, 2-day limit | 1 | 23; 15 / 152 | 19.84 | 158.7 | 1178 (254 solves) | 60.6 | 1 V | 62.4 GiB of 128 GB |
| the partner at Vg −2 V (55131182_0) | 2D R, 4 CPU | – | – | 0.25 | 1.0 | 1376 | – | 2 V | – |
| S1-3x (54968357_4) | the 0.40 eV strike over half, Vg +1 V | 1 | 15; 15.5 / 177 | 18.89 | 151.2 | 2622 | 25.9 | 4 V | not logged |
| S2-7b (55121350_6) | B over half, every z spacing of S1-1 halved, Vg +1 V | 0.25 | 17; 7.7 / 26.8 | 12.86 | 102.9 | 1292 | 35.8 | 2 V | 45.7 GB |

- **r3dS3a used 202.4 CPU-h, r3dS3q 1.0 and the S3-tileov rerun 158.7 (362.1 for stage 3); the stage-2 late runs S1-3x and S2-7b used 151.2 and 102.9, bringing stage 2 to 698.** M1 was estimated at about 200 CPU-h in all; with the rerun estimated at 200-215 CPU-h it was expected to come to about 400-420, and it came to 362.1, of which 53.9 went to the killed first try.
- **Against the Dec 10 estimate** (about 45-52 CPU-h and under 7 h per W 1 task, assuming Vg −2 V to 1 V costs as much as +1 V): S3-half (32.3 CPU-h, 4.0 h) and S3-c95 (42.4, 5.3 h) came in under it. S3-tile took 73.8 CPU-h and 9.2 h (1253 iterations, against 502 for S3-half and 756 for S3-c95). It had six failed retries (four of them 50-iteration Qfn limit cycles) and two bisected intervals that ran 16 fill passes each, which probably account for part of the excess (inference). S1-3x used 151.2 against the 220 estimated.
- **The memory lesson: 23 z planes need more than 64 GB.** S3-tileov's first try was killed OUT_OF_MEMORY at its 64 GB limit (65536 MB; MaxRSS 63.5 GiB) after 6.74 h, at the start of the 0.425 → 0.45 V solve. The 128 GB asked for on Dec 10 while it was pending was never applied before it started, so a resource change asked for on a pending task has to be checked as applied before it starts.
  - **The rerun, 55425473_3 (128 GB, 2-day limit), completed to 1 V in 19.84 h and 158.7 CPU-h with a MaxRSS of 62.4 GiB,** against an estimate of 24-27 h and 200-215 CPU-h. It ran 1178 Newton iterations at 60.6 s each, against 68.9 s for the first try on Milan; the touching tile (15 planes) needed 1253.
  - **Memory grows early in a run.** The rerun's MaxRSS read 42 GiB in its first solves, 55 GiB at 1:21 and 60.7 GiB at 2:42 (progress.md polls), and 62.4 GiB at the end, so most of the growth came in the first hours. A MaxRSS read early in a run understates the peak.
  - **Sampled MaxRSS can understate the peak (inference).** The rerun's 62.4 GiB is below the first try's 63.5 GiB at the kill and below the 64 GiB (65536 MB) limit that killed it. sacct samples RSS at intervals while the OOM killer acts on the instantaneous peak, so the true peaks may lie above the sampled values; the first try's kill shows that a 23-plane task's memory, as the job's limit counts it, exceeded 64 GiB. 128 GB left ample room.
- **The scaling rules against the new points** (all on the same lean 2D cross-section, so z planes stand for mesh size):
  - **Time per iteration as planes^2 fits.** S2-7b's 17 planes predict 10.0 × (17/9)² = 35.7 s from S1-1's 9 planes, against 35.8 measured. S3-tileov's 23 planes predict 26.5-29.0 × (23/15)² = 62-68 s from the 15-plane Vg −2 V tasks, against 68.9 s on the first try (Milan, to 0.425 V) and 60.6 s on the full rerun (Turin, to 1 V). Against the touching tile (the same Vg, W and p; only the strike z extents and the z mesh differ, 15 planes) at 26.5 s, the rerun's ratio is 2.29 against 2.35 predicted (3% below), with nearly the same iteration count (1178 against 1253), so the whole run took 2.15× the touching tile's time (19.84 against 9.23 h). The rule holds within the node-type difference: the rerun ran at 0.88× the first try's time per iteration (over a longer Vd range), and in 2D Turin ran at 0.82× Milan's solve time (Turin, above); the touching tile's node type is not recorded. S3-c95's 14 planes predict 23-25 s, against 25.2.
  - **MaxRSS as planes^1.5 overestimates at 23 planes.** From S1-5 (9 planes, 18.7 GB) it predicts 40.2 GB at 15 planes (stage 1 measured 39.2-41.4) and 48.5 GB at 17 planes, against S2-7b's 45.7 (6% below; an exponent of about 1.4 fits). From the 15-plane 39.2-41.4 GB it predicts about 74-79 GB at 23 planes; the rerun's full-run MaxRSS, 62.4 GiB, is 16-21% below that (14-19% if the 64 GiB at the kill is taken as the floor), taking the logged GB and GiB values as they stand (an exponent of about 1.0-1.1 fits that pair). So planes^1.5 does not fit the 23-plane point; it is a safe upper estimate for the memory ask, and the overestimate grows with the plane count. The 15-plane values come from stage 1 (Vg +1 V, to 2 V; no 15-plane MaxRSS was logged at Vg −2 V), and sampled MaxRSS can understate the peak (above), so the exponent is rough (inference). Its prediction that 23 planes need more than 64 GB agreed with the first try's kill.

**2D (planning estimates from the r3dPquad and r3dBatchQ timings, not measured wall times):**
- a 2D task at p 0.0016 or 0.00078 costs about 3-15 CPU-h;
- the six R references of stage 2 (r3dS2q: the tiling partner, B′, B+B′, the 0.40 eV no-strike) were estimated at about 2 CPU-h each; measured, 13.1 CPU-h in all.
- **Measured Dec 8 small-p 2D wall times** (logs clean, to 4 V unless stated):
  - convChk 54639674 (FLOOXS T, 14 tasks): 3-106 min per task. The Vg −2 V collapses at p 0.0016 took about 49 min (SiN B and the 0.40 eV strike), HighK B 34 min.
  - r3dChkQ 54639706 (FANGS R, 17 tasks): 4 min to 3.2 h. The p 0.00078 scale tasks (SiN 1.25e18 and 1.5e18) took 3.2 h each, and the Vg −2 V SiN B at p 0.0016 took 2.2 h.
  - convExp 54642442 (T, p 0.0016, 8 tasks): 28-52 min. convExpChk 54654341 (T, p 0.00078): 1.5 h. r3dExpQ 54654646 (R, p 0.0016, 4 CPU): 1.1 h.
  - So one 2D task at p ≤ 0.0016 takes about 0.5-3.2 h of wall time (FANGS R tasks run on 4 CPUs, so in CPU-h they reach the upper end of the 3-15 CPU-h planning range).

## Defaults (Ian decided on 2026-12-05)

Ian's answers: adopt C1 and C4 for new studies; the lean mesh for screening and the 3D reference, fs5 for quoted numbers; test the 7.5 µm-buffer variant; test a smooth max in place of the fill-only max (HighK stops); test hpg-turin once (done: turinChk 54368310, see Turin above). The list below was the proposal; items 1-5 are now the decided defaults.

Each lever keeps its old behaviour as its default in `drivers/radIV.tcl`. These would be set in the study generator (`analysis/genRadStudy.py`) for new studies:
1. **Load runs** (`stressLoad` or `stressSkip`): `loadIterLimit` 50 and `retryDepth` 3. Curves identical; HighK about 3× faster.
2. **New stresses:** `stressAdapt` 1.
3. **Nodes:** `hpg-milan` or `hpg-turin` (template default `--partition=hpg-milan,hpg-turin` since Ian's 2026-12-05 answer; Milan only from d6633ff until then).
4. **Mesh:** the lean mesh (`C3D` in `analysis/radparams.py`) for screening and as the 2D reference of the 3D sweep. fs5 stays the mesh for quoted numbers unless Ian accepts the 1.6% offset. **The 7.5 µm buffer does not remove the offset** (bufStress 54368306 / bufLoad 54368308, `C3DB`, 41,200 nodes): SiN N1 +1.29% against the lean +1.32% before the drops, HighK +1.54% against +1.52%, the same drops, at about twice the lean cost. The offset must come from `yCoarse` 2 or from 5 nm only over y 0.42-0.71; a `yCoarse` 1 variant would tell (not run).
5. **Vd range:** 6 V for screening, 12 V for final runs (Ian, 2026-12-05).
6. **Unchanged:** 1 CPU per task, `fillIters` 4, `updateLimit` 1e-3; `Vd_step` 0.1 until item 7.
7. **Since 2026-12-07 (Ian):** quoted 2D and 3D numbers use the converged protocol (0.025 V steps or finer with 4 passes, p 0.00625 or smaller, checked against the finest step). Results at 0.1 V steps are labelled the fixed-pass protocol ([[p-convergence]]).

## Related

[[retry-bisection]], [[flooxs-solver]], [[flooxs-gotchas]], [[mesh]], [[stress-library]], [[hpg-workflow]], [[levers]], [[3d-strike-sweep]], [[p-convergence]], [[model-caveats]].
