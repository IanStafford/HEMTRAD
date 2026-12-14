---
title: Drivers
tags: [tools, driver]
date: 2026-12-07
source: drivers/*.tcl, drivers/biasRetry.tcl, drivers/trim/, model/rfdevice*.tcl, sweeps/radIV.slurm, archive/sweeps/fieldPlate.slurm, sweeps/pulsedIV_eTemp.slurm, archive/sweeps/pulsedIV_*.slurm, archive/energy_balance/eTempDebug.slurm, progress.md
---
# Drivers (Tcl decks that run a measurement, in `drivers/`)

**Which driver.** `drivers/radIV.tcl` runs all the radiation work since 2026-10-23 (pre/post-irradiation curves, the stress library, the strike studies). `drivers/seeIV.tcl` runs the single-event transient. `drivers/pulsedIV.tcl` is the Sep-Oct curve-tracer driver of the trap-map and late-onset studies. Levers of every driver are in [[levers]].

**Finding the model:** each driver sets `modelDir` (unless already set) to `.` if `GaN_modelfile_masterD` is in the current directory (a flat sweep task dir), else `model` if the current directory has a `model/` folder (running from the repo root), else `../model` relative to the driver. It then sources `$modelDir/GaN_modelfile_masterD` and `$modelDir/$deviceDeck`; the model file sources its siblings from `$modelDir` (default: its own folder). Run from the repo root: `flooxs drivers/radIV.tcl`. `drivers/render3d_build.tcl` is the exception: it sources `model/` directly, so it runs from the repo root only.

**Shared retry helper.** `drivers/biasRetry.tcl` is not a driver: it holds the bias-step retry procs (`SaveState`, `RestoreState`, `TryBias`, `Reach`, `Ramp`; [[retry-bisection]]) that `radIV.tcl` and `seeIV.tcl` share since the clean-up merge (45b9c31, 2026-12-05). Both drivers `source [file join [file dirname [info script]] biasRetry.tcl]`, from the driver's own folder, not from `modelDir`. A local run (`flooxs drivers/radIV.tcl` from the repo root, or `flooxs ../../../drivers/radIV.tcl` from a scratch folder under `results/`, [[local-runs]]) finds it in `drivers/`. In a sweep, `sweeps/radIV.slurm` copies it into every task folder next to the generated `radIV_task.tcl`. A copy of radIV.tcl or seeIV.tcl run from anywhere else needs `biasRetry.tcl` beside it, or the driver stops at the `source` line.

**Headless runs.** pulsedIV and the archived trapPlot (`archive/static_mobility/trapPlot.tcl`) have GUI lines (`window`, `chart`; trapPlot also `plot1d`) that segfault without a display. The sweep templates strip the `window` and `chart` lines with `sed 's/^window.*//; s/^\(\s*\)chart /\1#chart /'` (CLAUDE.md §3); trapPlot has no template and its `plot1d` line is not covered by that sed.

## `drivers/radIV.tcl` (radiation study, current)

Pre/post-irradiation characterisation. `radState pre` is the trap-free device; `radState post` adds the stress and the damage. All levers have `info exists` defaults; radIV sets its own trap and solver defaults and forces `trapEn` / `trapShape` ([[levers]], "Driver overrides").

**Stages:**
1. **Build.** Source the model file and `$deviceDeck`. With `stressLoad` or `stressResume` the structure is replaced by the saved state, the five contact biases are re-issued by the deck's proc `HEMT_ContactBias` (one copy in `rfdevice.tcl`, which `rfdevice_SiN.tcl` sources; the same proc in `rfdevice3d.tcl`) and DevPsi/Qfn/Qfp start from zero ([[stress-library]]). Then `Initialize` and `device init`.
2. **Stress** (post with a damage lever; skipped with `stressSkip 1` or a loaded state). Gate ramp to `Vg_stress` in 0.5 V steps, then the drain in `stressStep` steps (or adaptive steps with `stressAdapt 1`, the default for new studies since 2026-12-05) to `Vd_stress`, each step with bisection (`RETRY`). A ramp that stops early is accepted from `Vd_stressMin` up. Optional states at bias every `stressSaveEvery` volts; `stressOnly 1` stops here. The stress fields (Estress, EstressT, EstressNE, ElecStress) are stored, then the device ramps back to rest; `stressSave` writes the state there.
3. **Damage.** `DamageIn` builds TrapN from the damage laws and switches it in at rest in seven scale steps (0 to 1), one solve each ([[damage-model]]). With `damList` stages 3-4 repeat per entry, with the traps reset in between; each entry's levers are set at global scope through the loop variables `damLever` / `damValue` (before the clean-up merge the loop used `k`, which overwrote the model's Boltzmann constant; [[levers]]).
4. **Measure.** Id-Vg at `Vd_lin` from `Vg_hi` down to `Vg_lo` (CaptureTraps at every point). Id-Vd at `Vg_out` from 0 to `Vd_max` (hot-electron FillStep at every point, fill-only). Then one Id-Vd curve per `VgFam` entry, each from rest.

**Outputs** (prefix `tag`; radIV.slurm sets it to the params label):
- `<tag>_summary.txt`: surfCharge, the stress (Vd reached, peak lateral field), damage peaks and settings, a loaded state's settings line, `done`.
- `<tag>_IdVg.csv` (Vg, Id_dev, Id_ext mA/mm); `<tag>_IdVd.csv` (Vd, Id_dev, Id_ext, peak Te); `<tag>_IdVdG<Vg>.csv` per VgFam entry. Id_ext differs from Id_dev only with `Rgd`.
- `<tag>_cuts.txt`: Estress, EstressT, EstressNE, TrapN and IonAcceptor along y at x -0.04, -0.01, 0.001 and 0.016 µm (IonAcceptor at x ≥ 0 only). These are `print1d` cuts, resampled to at most 500 points on fine meshes ([[flooxs-gotchas]]). Every cut goes through the proc `Cut`, which writes `{ cut failed }` under the header when `print1d` fails and carries on; since the clean-up merge this holds for the 2D cuts written by DamageIn too, which until then had no catch, so a failed 2D cut there stopped the run.
- `<tag>_vdcuts.txt` (`vdCuts 1`), `<tag>_stressDiag.txt` (`stressDiag 1`), saved states (`stressSave`, `stressSaveEvery`).
- With `damList` the damage-dependent outputs (`_IdVg`, `_IdVd`, `_IdVdG`, `_cuts`, `_vdcuts`) carry `<tag>_<suffix>`; the summary, `_stressDiag` and saved states keep `<tag>`.

**Log markers** (stdout, the SLURM `.out`):
- `RETRY <contact> <from> -> <to> failed (depth <n>)`: one bisection, harmless on its own. In 2D a failed step can print `ERROR: out of memory` / `Error in UMFPACK numeric factorization` just before its RETRY line: that is the failed solve, caught and bisected, not the job running out of RAM ([[retry-bisection]]).
- `IDVG <tag> Vg=… Id=…` and `IDVD <tag> Vg=… Vd=… Id=… peakTe=…`: progress lines.
- `RAMP GAVE UP <contact> at <v>`, `IDVG GAVE UP at Vg=…`, `IDVD GAVE UP at Vd=…`: a curve or ramp stopped early.
- `DAMAGE solve failed at scale <s>`, `emitRest solve failed`.
- `RADIV DONE tag=<tag>` at the end (`(stress only)` with `stressOnly`). It also follows any GAVE UP during the measurements (`IDVD`, `IDVG`, `RAMP`) and a failed damList entry, so check for GAVE UP as well.
- A Tcl error ends the task without RADIV DONE. Among them: `stress gate ramp failed`, `stress drain ramp failed at <Vd>`, `stress drain ramp-down failed`, `stress gate ramp-down failed`, `damage`, the stressLoad / stressResume checks (Vd_stress, Vg_stress, deviceDeck, FP box, and since c7e7486 the mesh and deck levers recorded in the state (meshY, occSafe, deviceDim, passMat, bot2d/bot3d, yCoarse, W3d, zSpac0/1, meshZ)) and `stressSkip with a damage law that needs the stress field`.
- The summary file adds `<tg> damage failed`, `<tg> measurement failed` and `reset solve failed` for damList runs. The per-driver check list is in [[sweep-pattern]].

**Template and params.** `sweeps/radIV.slurm`, one task per params line `label|lever=value;...`; `DRV=seeIV` (env) runs `drivers/seeIV.tcl` instead ([[sweep-pattern]]). When a task starts, the template copies the model files, the three decks and `drivers/biasRetry.tcl` from `$REPO` into the task folder and builds `radIV_task.tcl` from `$REPO/drivers/<DRV>.tcl`; SLURM, however, runs the template as it was saved at submission. A queued or held task submitted with a pre-merge template (no `biasRetry.tcl` copy) therefore stops at once if `$REPO` already has the merged driver, so check the queued and held tasks before a `git pull` on HPG ("Queued tasks keep their template" in [[sweep-pattern]]). `analysis/genRadStudy.py` writes many of the rad-era params files and `analysis/genRad3d.py` the 3D ones ([[analysis-scripts]]). Results: [[rad-model]], [[damage-region-map]], [[step-search-28v]], [[step-mechanism]], [[fp-contact-fix]].

## `drivers/seeIV.tcl` (single-event transient)

A heavy-ion strike on the trap-free deck at a DC bias; plan and results in [[see-plan]].
1. DC steady state at the strike bias: gate ramp to `Vg_bias`, drain ramp to `Vd_bias` in `Vd_rampStep` steps (with bisection: `Ramp` from `biasRetry.tcl`, a plain store / solve / restore because seeIV sets no `useTraps`).
2. Strike along a vertical track at `y = seeY0`. `seeMethod gen` (default) adds a Gaussian-in-time pair generation to both continuity equations through `seeGenExpr` (Continuity.tcl). `seeMethod qf` resets the quasi-Fermi levels at t = 0; it does not run, because FLOOXS's TR-BDF2 first step never converges from the reset state.
3. Transient to `seeTend` with log-growing steps; terminal fluxes every step.

Numerics: the trap model is on with an empty density (`trapEn 1`, `trapShape field`, TrapN ~1e-30), `occSafe 1`, `tranSign 1`, and DevPsi Abs/Rel.Error 0.1 as radIV has them. With `trapEn 0` the off-state drain ramp diverged above Vd ~8-10 V (job 48241815).

Outputs: `<tag>_see.csv` (t, then Qfn/Qfp/DevPsi flux per contact S D G FP B, A/µm), `<tag>_summary.txt`, `<tag>_cuts_<k>.txt` (Elec, Hole, DevPsi along y at x 0.016 / 0.5 µm at each `seeCutTimes`), `<tag>_map_<k>.vtk` plus `.txt` with the time at each `seeMapTimes` (current densities JnX/JnY/JnMag, JpX/JpY/JpMag, densities MapN/MapP), `<tag>_map_dc.vtk` with `seeMapDC 1`. Maps are drawn by `analysis/plot_seeMaps.py`.

Log: `RETRY`, `RAMP GAVE UP` (then a Tcl error), `SEEIV DONE tag=<tag>` at the end, `SEEIV INJECT-ONLY DONE` with `seeInjectOnly`. A transient that stops early writes `transient stopped: …` to the summary and still ends in SEEIV DONE. Params files: seeSmoke1, seeGen1, seeGen2, seeIso1, seeMap28 (in `archive/sweeps/`), fxSeeMap28 and fxStrikeField28 (fixed contact, `sweeps/`), run with `DRV=seeIV`. The seeMap28 DC snapshots showed the FP contact bug ([[fp-contact-fix]]).

## `drivers/pulsedIV.tcl` (Sep-Oct curve-tracer driver)

The curve-tracer model of the trap-map, late-onset and energy-balance studies. Sources `model/GaN_modelfile_masterD` and `$deviceDeck`, `Initialize`, ramps the gate to `Vg_meas` (traps at steady state, `CaptureTraps`), then sweeps Vd with `FillStep` at each point (fill-only, no emission). Each point is wrapped in [[retry-bisection]] with the [[te-ramp]] fallback. Writes `$ivCSV` (Vd, Id mA/mm, peak Te K) and, with `teProfile`, `<ivCSV root>_Te_Vd<Vd>.txt` ETemp cuts. Logs `PULSED`, `RETRY`, `TERAMP`, `ETEMP`, `PULSED GAVE UP`; there is no completion line, so check that the CSV reaches `Vd_max`. Trap defaults are the model file's, so sweeps always set [[run-F]]-style levers explicitly. Templates: the one-shot `archive/sweeps/pulsedIV_<study>.slurm` (records since 2026-12-07) and the generic `sweeps/pulsedIV_eTemp.slurm` (positional params columns); new pulsed runs go through `sweeps/radIV.slurm` with `DRV=pulsedIV`; the static-era ones are in `archive/static_mobility/`.

## `drivers/calibIdVg.tcl`

Trap-free transfer curve for [[calibration]] against `data/rfDeviceHFO2_Experimental.csv`. Ramps Vd to `Vd_cal` (10 V) at Vg 0 in 0.25 V steps, ramps the gate up to `Vg_max`, then sweeps it down to `Vg_min` in `Vg_step` and writes `calCSV` (Vg, Id mA/mm). `Rs_contact`/`Rd_contact` (Ω·mm) are solved by the SolveRc fixed-point iteration; `calHook` runs a Tcl script after the deck is sourced. Logs `CAL Vg=… Id=…` and `RC WARNING` when SolveRc does not converge. `deviceDeck`, `mobModel` as usual.

## `drivers/fieldPlate.tcl`

Trap-free HighK vs SiN field check (2026-10-16), a port of `archive/static_mobility/fieldPlateTest.tcl` with the field mobility. Vg ramps to -2 V, then Vd 0.5-20 V in 0.5 V steps with bisection. Levers: `deviceDeck`, `tag` (highk), `mobModel`, `eTemp`, `dampValue` 0.05, `retryDepth` 5, and `hotEb` 1.0 / `hotTau` 1e-14 for the local-field Te column only (`trapEn` forced 0). Writes `fp_<tag>.csv` (Vd, Id mA/mm, peak |∇Qfn| in the channel, its position, Te) and, at Vd 3 / 10 / 20 V, `cutE_<tag>_<Vd>.txt` and `cutPsi_<tag>_<Vd>.txt` along the 2DEG (x 0.016 µm). Logs `RETRY`, `FP Vd=…`, `FP GAVE UP at Vd=…`, `FP DONE tag=…`. Template `archive/sweeps/fieldPlate.slurm` (task 0 HighK, task 1 SiN); job 46241088 gave `figures/fieldPlateFM_sweep.csv` and `figures/fieldPlateFM_cuts.csv`. It ran with the pre-2026-11-20 FP contact box ([[fp-contact-fix]]). Result: [[highk-vs-sin]].

## `drivers/fpSlide.tcl`

The trap-free field-plate slide (2026-12-14, [[fp-slide]]). One run is one FP position (`fpY0`, `fpLen`) in one mode: grounded, or floating with `fpFloat 1`. These are `rfdevice.tcl` levers ([[levers]]); the 3D deck refuses them.
- **Bias:** it ramps the gate to `Vg_bias` (−10 V) with bisection, then the drain to `Vd_bias` (28 V) with radIV's adaptive step (`vdAdapt`).
- **Output:** `struct vtk=<tag>_map.vtk` at the last converged bias (DevPsi, Qfn, Qfp, MatID, …), and `<tag>_summary.txt`. The summary's line 1 holds the levers; line 2 holds `Vg_reached`, `Vd_reached`, `ok 0|1`, `Id_mA_mm` and `wall_s`.
- **Log lines:** `FPSLIDE D=…` after each drain step (the gate ramp prints only when it fails), `RETRY …` (normal bisections), then `FPSLIDE DONE tag=…` or `FPSLIDE GAVE UP …`.
- **Defaults:** `fpSpac` 0.02 and `yCoarse` 2 (coarse, since no damage is placed there), `dampValue` 0.05, field mobility, no ETemp. The `noHoles` option does not work (Qfp was still solved in a local test).
- **How it runs:** on HPG through `sweeps/radIV.slurm` with `DRV=fpSlide` and `PARAMS=params_fpSlide.txt` (20 positions × grounded and floating, plus the `dev_default` and `dev_lever` regression pair; job 55675568). Locally, `sweeps/fpSlide_local.sh <out dir>` runs the same set one FLOOXS at a time and skips runs whose summary says `ok 1`; it was not used.
- **Plots:** `analysis/plot_fpSlide.py` turns a results folder into the GIFs ([[analysis-scripts]]).
- **Known failure:** grounded plates whose left edge is at y ≥ 1.5 µm give up at Vd ≈ 13.1-13.3 V, where the plate pinches off the 2DEG under it ([[fp-slide]]).

## `drivers/render3d_build.tcl`

Builds the 3D SiN slice (`passMat Nitride`, `W3d` 1.0, `bot3d` 1.5, `yCoarse` 2.0, `zSpac0` 0.02, `zSpac1` 0.1) with one Gaussian ion track (σ 30 nm, 2e19 cm⁻³, at y 0.5 µm, z 0) as the data field `Track`, plus `LogDoping`, and writes `sin3d.vtk`. No solve: about 1 min and a 45 MB file. Prints `VTK WRITTEN`. The file is for `analysis/render3d.py` ([[3d-plan]]).

## Older drivers

- **`archive/static_mobility/trapPlot.tcl`** (archived 2026-11-21 from `drivers/`; README there): older dynamic-trap driver (Id-Vd plus trap profile dumps via `print1d`). It hard-codes `rfdevice.tcl` and uses the GUI. It writes its two CSVs, `radPlot2.csv` and `trapOccupation2.csv`, into `archive/static_mobility/figures/` beside it, over the tracked copies (until the clean-up merge of 2026-12-05 it wrote them into the root `figures/`).
- **`archive/energy_balance/eTempDebug_tail.tcl`** (+ `archive/energy_balance/eTempDebug.slurm` and its params file; archived 2026-11-21 from `drivers/` and `sweeps/`, README there with the job list): appended after `drivers/pulsedIV.tcl` with `Vd_max 0`; meant to attempt one bias step (`dbgVd`, 0.1 V) with Newton capped at 1 and 2 iterations and dump ETemp/Qfn/Elec/DevPsi/Δ peaks and cuts ([[energy-balance]]). The cap never took effect: FLOOXS reads `Math iterLimit` once, when it builds the solver at the first solve after `device init`, and the tail sets it later. So the dumps followed full solves, and the readings drawn from them are unverified (Ian, 2026-11-20; [[flooxs-gotchas]]).
- **`archive/static_mobility/stressFreeze.tcl`** (archived 2026-11-20): quiescent stress, `HotStress` at (VgQ, VdQ), `FreezeTraps`, measure Id-Vd at Vg -2. Static era; superseded by the stress stage of `drivers/radIV.tcl`.
- Archived drivers (`archive/static_mobility/`): `fieldpeak.tcl` (HighK εr bug; its "SiN" run was HighK), `fieldPlateTest.tcl`, `mobilityCompare.tcl`, `IV.tcl` (sources a missing `powerdevice.tcl`).
- A GaN starter copy (trap-free I-V focus, `quickIV.tcl`) lives in flooxs-pyplot `Test/SimpDev/GaNSuite` ([[repo-locations]]).

## `drivers/trim/` (TRIM inputs)

SRIM-2013 TRIM input files, run on the workstation with `bin/trim_run.sh <TRIM.IN> <out_dir>` ([[trim]]). `TRIM_HEMT_template.IN` holds the device stack (HfO2 / Si3N4 / AlGaN / GaN). `TRIM_HighK_Au2256.IN` and `TRIM_SiN_Au2256.IN` run Au ions at 2256 MeV, 200 ions; their 20-ion `_test20` smoke-test copies are in `archive/trim_smoke/` (archived 2026-11-21). `analysis/trimTrack.py` turns a full-cascade output into per-layer track parameters, and `analysis/genRad3d.py` reads them from `data/trim/<deck>_track.json` to build `damTube` lists ([[damage-model]]). Device-specific inputs are kept untracked.

## Device decks and model files

- **2D decks:** `model/rfdevice.tcl` builds either passivation from the lever `passMat` (`HighK`, the default, or `Nitride`); `model/rfdevice_SiN.tcl` is a thin wrapper that sets `passMat Nitride` and sources `rfdevice.tcl` from its own folder (since the clean-up merge, 2026-12-05), so a task folder needs both files ([[device-structure]]). Drivers still select the deck with `deviceDeck`. Levers `passMat`, `meshY`, `bot2d`, `yCoarse`, `fpBoxOld` ([[levers]]).
- **3D deck:** `model/rfdevice3d.tcl`, the 2D cross-section extruded along the gate width over 0..W3d with reflecting side walls (2026-11-12). It shares the coordinate table, the contact proc `HEMT_ContactBias` and the `passMat` lever with `rfdevice.tcl` (keep the two in sync). Levers `passMat`, `W3d`, `zSpac0`/`zSpac1`, `bot3d`, `yCoarse`, `init3d`, `mathDev3d`, `meshY`, `meshZ`, `fpBoxOld`; radIV uses it with `deviceDim 3` ([[3d-plan]]).
- **Model files:** `model/GaN_modelfile_masterD` (CRLF), `model/GaN.tcl`, `model/AlGaN.tcl`, `model/Insulator.tcl`, `model/Metal.tcl` (CRLF), `model/Continuity.tcl` (CRLF), `model/Poisson.tcl`, `model/ETemp.tcl`.
