---
title: Repo and tool locations
tags: [workflow, reference]
date: 2026-12-07
---
# Where things live

## Repo layout (since 2026-10-12)
| Folder | Contents |
|---|---|
| `model/` | model files and device decks, sourced together: `rfdevice.tcl` (lever `passMat`: HighK/HfO2 by default, or Nitride), `rfdevice_SiN.tcl` (a wrapper that sets `passMat Nitride` and sources `rfdevice.tcl` from the same folder, since 2026-12-05), `rfdevice3d.tcl` (3D slice, [[3d-plan]]); 3 CRLF files |
| `drivers/` | Tcl drivers ([[drivers]]): `radIV.tcl` (all HPG runs since 2026-10-23), `seeIV.tcl`, `pulsedIV.tcl` (Sep-Oct curve tracer), `calibIdVg.tcl`, `fieldPlate.tcl`, `render3d_build.tcl`; `biasRetry.tcl` is not a driver but the bias-step retry procs that radIV and seeIV source from their own folder ([[retry-bisection]]); `drivers/trim/` holds the SRIM TRIM input files ([[trim]]) |
| `sweeps/` | `radIV.slurm`, `pulsedIV_eTemp.slurm` and the current `params_*.txt` (fixed FP contact, 2026-11-20 on, and the regression sets); earlier params files and the October one-shot templates are in `archive/sweeps/` since 2026-12-07 ([[sweep-pattern]]) |
| `analysis/` | Python analysis, plotting and the params generators `genRadStudy.py` / `genRad3d.py` ([[analysis-scripts]]) |
| `data/` | tracked: the measured HfO2 Id–Vg calibration curve (`rfDeviceHFO2_Experimental.csv`, raw `.xlsx`), TRIM track tables `data/trim/*_track.json` (model input), FANGS 3D curves `data/rad3d_fangs/` (model output). Local only and gitignored: the measured radiation data `data/rad_y2/`, `data/rad_y3/` ([[git-conventions]]) |
| `figures/` | outputs: the root holds frozen October outputs, each study since November has its own folder (`figures/README.md`) |
| `bin/` | workflow helpers: `hpg_reconnect.sh` ([[hpg-workflow]]), `trim_run.sh` ([[trim]]) |
| `dashboard/` | artifact sources and web figures ([[dashboard]]) |
| `kb/` | this KB |
| `archive/` | superseded work, each folder with a README: `static_mobility/` (HEMTRAD static-mobility era; also `stressFreeze.tcl`, archived 2026-11-20, and `trapPlot.tcl`, `analyze_mobCompare.py` and `figures.ipynb` ([[notebook]]), archived 2026-11-21); `energy_balance/` (the eTempDebug tools and `plot_eTemp.py`, [[energy-balance]]); `trim_smoke/` (the 20-ion TRIM inputs, [[trim]]); `analysis_dayfigs/` (one-off dashboard and deck figure scripts, [[analysis-scripts]]); `fangs-hpg-tests/` and `fangs-hpg-first-run/` (FANGS HPG test campaigns, not HEMTRAD physics); `sweeps/` (pre-fix params files and one-shot templates, 2026-12-07, index `archive/sweeps/README.md`) |
| `results/` | raw sweep results (gitignored) |

Before 2026-10-12 everything sat flat in the root; `progress.md` and old commits use those paths. `README.md` summarises the layout.

## Machines and checkouts

**Two different places on HPG** (checked 2026-11-04): `/home/ianstafford/blue/ee1/ianstafford` is an ordinary folder in the home directory (NFS, 40 GB quota, 12 GB used), not a link to `/blue`. `/blue/ee1/ianstafford` is the real `/blue` storage. The HEMTRAD checkout, its worktrees, every sweep's `results/` and stock FLOOXS are on the home path. Large state files (the stress library) and FANGS / HEMTRAD-FANGS are on `/blue`. The two prefixes are not interchangeable: write each path exactly as this table gives it. The `stressLoad=/blue/ee1/ianstafford/stress/...` paths in the params files are correct.

| What | Path |
|---|---|
| HEMTRAD working copy (agent edits here) | workstation `/home/staffian/HEMTRAD` |
| HEMTRAD on HPG (only `git pull`) | `/home/ianstafford/blue/ee1/ianstafford/HEMTRAD`. Queued and held `radIV.slurm` tasks read `model/` and `drivers/` from this checkout when they start, but run the template saved at submission, so check them before a pull that changes which files a driver needs ([[sweep-pattern]]). From 2026-12-05 it was left at the pre-merge code (before 45b9c31, which added `drivers/biasRetry.tcl`) until the held fxFsMeshLoad tasks 54018786_6-11 had started; pulled to main (568500a) on 2026-12-06 |
| HEMTRAD on Ian's laptop | read-only clone, pull only, never pushes |
| GitHub | `IanStafford/HEMTRAD` (`main`; `static-mobility` frozen) |
| Obsidian vault | `~/notes/HEMTRAD-vault` — symlinks only: `CLAUDE.md`, `progress.md`, `RESULTS.md`, and `kb/` (this knowledge base). Never copy repo files in; `.obsidian/` stays out of the repo |
| Sweep results (not in git) | `results/` on both machines; static era in `results/archive_static_mobility/` |
| HPG stress states | `/blue/ee1/ianstafford/stress/fpfix/` (`sin_Vg-10`, `hk_Vg-10` to 28 V; `meshchk/{sin_m5fix,sin_m2p5,sin_m10}`), fixed FP box, the only states left on /blue. HPG home `/home/ianstafford/blue/ee1/ianstafford/stress/` (`radparams.HOMELIB`): `fsmesh/` (fs5, fs2p5 and the resumes) and `lean/` (the c3d lean-mesh 28 V states, the 3D references). The old-box library (`sin_Vg-10/`, `hk_Vg-10/`, to 84 V) and old `meshchk/` were deleted from /blue on 2026-12-05; copies are in `~/hpg-archive/2026-12-05/blue_stress/` on the workstation ([[stress-library]]) |
| Stock FLOOXS on HPG | `/home/ianstafford/blue/ee1/ianstafford/flooxs` (home, `release/flooxs`) — HEMTRAD jobs use it; don't modify |
| flooxs-pyplot (FANGS) on HPG | `/blue/ee1/ianstafford/flooxs-pyplot` with `build-hpg`, env `/blue/ee1/ianstafford/conda/envs/fangs`, runs in `/blue/ee1/ianstafford/runs`. Copied as a git bundle (HPG has no GitHub access) since 2026-11-04. The bundle's ref is remote-tracking, so `git clone` alone gives an empty repo: fetch `+refs/remotes/origin/main-gucs79:refs/remotes/origin/main-gucs79` from it. Older checkout (da619c4c) deleted 2026-10-15 |
| FLOOXS source (workstation) | `~/flooxs/src` |
| Crash-fix build | `~/flooxs-crashfix` (branch `crash-fix`; the fix is commit bddf6092, with the matplotlib renderer 350e41d4 on top; no patch file exists) |
| Brick-fix build | `~/flooxs-brickfix` (branch `brick-gradient-fix`): FLOOXS with the 3D brick gradients fixed, local only ([[flooxs-builds]], [[3d-plan]]) |
| SRIM / TRIM (workstation) | `~/.wine-srim/drive_c/SRIM` (Wine prefix `~/.wine-srim`), package in `~/opt/srim-2013/`; run with `bin/trim_run.sh` ([[trim]]) |
| HEMTRAD-FANGS | separate private repo `IanStafford/HEMTRAD-FANGS`: the HEMTRAD model ported to FANGS (Python). Workstation `~/HEMTRAD-FANGS`, worked on by its own Claude session; HPG `/blue/ee1/ianstafford/HEMTRAD-FANGS` (`repo/` the old checkout, `proj/` the reorganised project). Used for the 3D brick-gradient work ([[3d-plan]]; curves copied to `data/rad3d_fangs/`) and, since 2026-12-07, the FANGS port of the 3D strike sweep: Claude session in tmux `fangs` on the workstation, runs from the HPG home `/home/ianstafford/blue/ee1/ianstafford/fangs-r3d/` (batch B 54530403-54530407; [[fangs-port-spec]], [[3d-strike-sweep]]) |
| flooxs-pyplot (workstation) | `~/flooxs-pyplot` (private `IanStafford/flooxs-pyplot`; matplotlib plot windows, regression suite; `Test/SimpDev/GaNSuite` = GaN starter decks) |
| GaN regression results | `~/flooxs-pyplot/Test/Regression/hpg_results/20261008/` and `20261015-fangs*` (FANGS HPG campaign, runs 1-3; not committed) |
| FANGS HPG campaign scripts | `archive/fangs-hpg-tests/` (finished 2026-10-15; HPG folder `fangs-hpg-20261015` deleted) |
| FANGS first HPG run inputs | `archive/fangs-hpg-first-run/` (finished 2026-11-04, at FANGS 6570d19) |
| HPG SSH key / config | workstation `~/.ssh/id_ed25519_hpg` (no passphrase), `~/.ssh/config` hosts `hpg`, `hpg-login7`, `hpg-tmux` ([[hpg-workflow]]) |
| HPG persistent tmux | session `hemtrad` on `login7` |
| Exploratory worktrees | workstation `~/HEMTRAD-wt/{field-capture,gate-injection}` (branches `explore/*`) and `~/HEMTRAD-wt/rad-model` (branch `explore/rad-model`, merged into `main` 2026-11-04; removing it is Ian's call), HPG `/home/ianstafford/blue/ee1/ianstafford/HEMTRAD-wt/` (created with `git worktree add`; pull only) ([[vg-dependence]]). The old HPG worktrees (cleanup, cost, field-capture, gate-injection, rad-model) and the dam-threshold clone were deleted on 2026-12-05 (Ian); HPG-only run dirs are in `~/hpg-archive/2026-12-05/` on the workstation ([[hpg-workflow]]). HPG worktrees from Dec 5: `HEMTRAD-wt/dec5` (detached at 8d14643, the cost follow-ups), `HEMTRAD-wt/smooth` (6749826, smoothMax 54370115) and `HEMTRAD-wt/r3d` (c952915, batch A); r3d is merged (c7e7486), so they can go when Ian agrees. Workstation `~/HEMTRAD-r3d` is the worktree of branch `r3d` (merged). Branch `explore/dam-threshold` is on GitHub (unmerged) and in `~/HEMTRAD-threshold` |
| Start-up script | workstation `~/bin/agent-up` (not in the repo): local tmux `agent`, HPG link via key + Duo push, login7 tmux, Claude ([[hpg-workflow]]) |
| Dashboard | [[dashboard]] |
| Static-era write-ups | `archive/static_mobility/RESULTS.md` |
| Progress-report deck (Sep 30) | https://claude.ai/artifact/4RfyrQi58v7pD8NH6aFLqc |
| Progress deck (Sep 30 – Oct 13, 16 slides) | https://claude.ai/artifact/GXaJFrxHnuC97g8SzKPvjN |
| Trap-model physics reference (equations, functions, references) | https://claude.ai/artifact/4KLdks2Sd8t9zs8wb8wWJ9 |
