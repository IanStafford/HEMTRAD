---
title: Where 2D run time goes
tags: [numerics, cost, solver, hpg]
date: 2026-12-05
source: workflow wf_18f7084b-168 (4 read-only investigations of 3,882 HPG SLURM logs and sacct since 2026-09-01, a synthesis, a red-team recount); node partitions checked with sinfo 2026-12-05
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
2. **Node type.** Milan (partition `hpg-milan`, 64 cores, e.g. c0709a-c0711a) runs the same work in 0.56× the time of Rome (`hpg-default`), with identical Newton tables: clean-up task 4 took 6,815 s on Rome (54247315_4) against 3,822 s on Milan (54300382_4). `sweeps/radIV.slurm` sets no partition, so a task lands on either.
3. **FillStep:** four extra solves per Vd point (`fillIters` 4, `drivers/radIV.tcl:210`). This is the capture ratchet that makes the collapse.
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
| FillStep × 4 | **required in kind** | `fillIters` 4 and 8 agree within one step; 2 moves the onset 0.3 V and the depth 20× (job 46462234, [[trap-sensitivity]]). Whether 3 is enough needs a test. Ending FillStep after a one-iteration solve changes the capture (TeTrap still relaxing), so it is a model change |
| Vd_step 0.1 V | **required for now** | Post-collapse Id depends on the step history ([[retry-bisection]]) |
| Vd_max 12 V | **scope decision** | Screening runs could stop at 6 V. Mesh checks (fs2p5 counts drops at 10-12 V) and the data pack (it quotes 12 V currents) keep 12 V |
| Stress step restarting at full size | **reducible** (solver only) | Starting each step at the last size that worked would skip most failed attempts |

## Proposed tests (each sbatch needs Ian's approval)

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

**Turin:** HPG also has `hpg-turin` (hpg4 GPU nodes, 96 cores). None of our jobs has run there, so its speed is unknown. With no partition set, a job could land on Rome, Milan or Turin.

**Projection** (estimates, Milan):
- SiN fs5-type run: 2.2 h now; about 1.2 h on Milan alone; about 0.3 h on the lean mesh as well.
- HighK: 4.1 h now; about 1.3 h with C1.

## Related

[[retry-bisection]], [[flooxs-solver]], [[flooxs-gotchas]], [[mesh]], [[stress-library]], [[hpg-workflow]], [[levers]], [[3d-strike-sweep]].
