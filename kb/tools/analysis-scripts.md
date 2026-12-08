---
title: Analysis scripts
tags: [tools, analysis]
date: 2026-12-07
source: module docstrings and code of every tracked analysis/*.py (git ls-files analysis, 70 scripts on 2026-12-07), dashboard/webfig.py and dashboard/build_cleanup_page.py; generator rerun in a clean git archive copy (2026-11-20) and `--check` in the working tree (2026-12-04); commits 55bbe89, d6fcfbf and 643fcd4 (git show --stat); survey findings AN-KB-1, KBC-12, LAY-3, AN-KB-2, AN-4, AN-12, AN-14 ([[cleanup-plan]])
---
# Analysis and plotting scripts

**How to run.** From the repo root, after rsyncing the results: `python3 analysis/<script>.py <args>`. The Usage columns below give only the arguments.

**Command-line convention (AN-12, commit d6fcfbf, 2026-12-04).** Written down in the docstring of `analysis/common.py`:
- Every script states its arguments on a line of its module docstring that starts with `usage:`: `<name>` is required, `[name]` optional, `--flag VALUE` an option; defaults follow in parentheses or on the next lines. Positional arguments keep a fixed order and the defaults they always had.
- A script calls `common.cli(__doc__, nmin)` before it reads `sys.argv` (inside `if __name__ == "__main__":` when other scripts import it). `-h` or `--help` prints the docstring and exits 0; fewer than `nmin` arguments print the usage lines (`common.usage(doc)`) to stderr and exit 2 instead of an IndexError. An invocation that already worked is unchanged.
- 53 of the 70 scripts call `cli()`. The others: the imported modules `common`, `radparams`, `radMetrics` and `vdcuts` (the last two have a `usage: imported ...; no command line.` line), the generators `genRadStudy` and `genRad3d` (own options), `cleanupCompare` (own `-h` and argument check, exit 2 on a usage error), and ten scripts that have a usage line but read `sys.argv` directly: `testRegister`, `plot_pocketVolts`, `plot_vdcutsDrops` and the seven scripts of commit 55bbe89 (`plot_fx{FieldScaled,MeshSeries,Scale28,Series28,Strike28}`, `plot_pocketThreshold`, `pocketSwitches`).
- The clean-up kept every output: 89 cases identical to the previous commit (stdout, files, PNG pixels).

**Shared helpers** live in `analysis/common.py` (stage 3a of [[cleanup-plan]], 2026-11-21): CSV readers and column constants (`read_csv`, `read_glob`, `IDVD`, `IDVG`, `PULSED`), the task index `label_index`, the drop finders `drop_episodes` / `drop_values` with `DROP_MIN_TABLE = 8` and `DROP_MIN_FIG = 10`, the collapse classifier `classify_collapse` (see [[collapse-classification]]), the reference-curve registry `REF` (pre-fix curves, each with its job ID), the rad metrics `vth_gm` / `ron_step`, the measured-data guard, the plot palettes and shared style constants (below), and the command-line helpers `usage` / `cli` (above). `radMetrics.py` is a re-export shim kept for `radFit.py` and `plot_radFinal.py`. Scripts import by module name (`common`, `plot_meshSeries`, `plot_radStepSeries`, `vdcuts`, and since 2026-12-04 `plot_fxSeries28`, `plot_pocketVolts` and `pocketSwitches`); that works because Python puts `analysis/` on the path when it runs a script there (not under `python3 -I`).

**Python.** The system `python3` (numpy, matplotlib; Pillow for `make_gif.py` and `webfig.py`) runs everything except `render3d.py`, `render3d_slice.py`, `plot_seeMaps.py`, `plot_seeField.py` and `plot_seeFieldPositions.py`. Those five need `~/venvs/render/bin/python` (pyvista, vtk); their usage lines say so.

**Scope.** 70 tracked scripts in `analysis/` plus 2 in `dashboard/`, one row each, and the 11 scripts archived on 2026-11-21 ("Archived scripts" at the end). Every script has a module docstring, and all but `common.py` and `radparams.py` have a `usage:` line in it. When you add a script, give it a docstring and add its row here. Static-era scripts are in `archive/static_mobility/` (`analyze_trap{ConcLevel,Cone,Deep,Map,SiN,XYMap}.py`, `critical_strike.py`, `plot_fieldPlate.py`, `plot_trapPlacement.py`, and since 2026-11-21 `analyze_mobCompare.py`).

## Conventions

**CSV columns.**
- radIV writes `<label>_IdVd.csv` as (Vd, Id_dev, Id_ext, peak Te) and `<label>_IdVg.csv` as (Vg, Id_dev, Id_ext), in V and mA/mm. pulsedIV writes (Vd, Id, peak Te).
- The rad metrics read their currents from Id_ext (column 2): `radMetrics.ron_step`, `radCompare`, `radMap`, `radFit`, `plot_radFinal`, `plot_radMechanism`. Their Vth and gm (`vth_gm`) use Id_dev (column 1), and so do the step, strike and cut scripts.
- The two columns are equal while the lumped leakage `Rgd` is 0. That is radIV's default (`Rgd 0.0`), and no params file sets it.

**Two drop rules.** They gave different counts on 3 of the 66 mesh-series curves checked on 2026-11-20 (survey AN-1).
- *Table rule, 8 mA/mm* (`common.drop_values(v, i, DROP_MIN_TABLE, "hyst")`). An episode starts when Id falls more than 1 mA/mm in one step and continues while each step falls more than 0.5 mA/mm. It counts if the total fall is at least 8 mA/mm. Used by `plot_meshSeries`, `plot_pocketVolts`, `plot_vdcutsDrops`, `vdcutsDropTable`, the fixed-contact scripts (`plot_fxContrast`, `plot_fxFieldStrike1`, `plot_fxFsMesh`, `plot_fxStepSeries` and the five `plot_fx*` of commit 55bbe89), `pocketSwitches` and `plot_pocketThreshold`. The drop counts in the [[step-search-28v]] and [[step-mechanism]] tables use this rule.
- *Figure rule, 10 mA/mm* (`common.drop_values(v, i, DROP_MIN_FIG, "any")`, which `plot_radStep.drops` wraps). It takes any run of strictly falling Id and keeps it if the total fall is at least `min_drop`. The default is 10 mA/mm in `plot_radStep`. `plot_radStepSeries` (and through it the arrows of `plot_meshDeliverable`), `testRegister` and the archived `plot_radStepHighlights` call it with 10.

**Three meanings of `onset_Vd`.** Five committed metrics CSVs have an `onset_Vd` column. Don't compare onsets across these scripts.
- `analyze_onset.py` (`figures/onsetField{1,2,3}_metrics.csv`): the Vd after the first single step whose loss reaches the device's class threshold (> 95% deep, ≥ 50% medium, the largest step for shallow). Stalled runs get the last Vd + 0.1 V, and off-at-rest devices get NaN ([[collapse-classification]]).
- `analyze_trapMapSets.py` (`figures/trapMapF_field_metrics.csv`): the first Vd after the Id peak where Id < peak / 10.
- `archive/static_mobility/analyze_mobCompare.py` (`figures/mobCompare_F_metrics.csv`): the first Vd where Id < running maximum / 10.
- The last two are static-era metrics from before the class rule of 2026-10-01. The committed CSVs keep the column name `onset_Vd` for all three.
- `plot_sensitivity.py` writes the class-rule onset under the column name `onset` (`figures/sensitivity_metrics.csv`). Its stalled onset is the last Vd + Vd_step, and its shallow onset is NaN.

**Copies of the collapse-class rule.** `analyze_onset`, `plot_posVd`, `plot_posOnset`, `plot_posSlides` and `plot_sensitivity` each implement the rule. `plot_strikeSlides` has no stalled class. `plot_vgOnset` (deep or medium only), the archived `plot_eTemp` (deep only) and `plot_eTempStd` use simpler rules on purpose.

**Measured data (public repo).**
- `radCompare.py` (since 2026-11-20) and `plot_radFinal.py` overlay measured curves only when given `--targets`.
- `radFit.py` always reads the targets, because it fits to them. Its default path is `~/HEMTRAD/data/rad_y2/targets.csv`.
- `radCompare.py` reads the measured pre-irradiation scalars from `pre_scalars.csv` beside the targets file.
- All three call `radMetrics.guard_private_output()`, which refuses to write a figure with measured data under `figures/` or `dashboard/`.
- The targets and scalars stay in `data/rad_y2/`, which is gitignored.

**Reference curves.** Many rad-era scripts, and `common.REF`, hard-code the pre-irradiation curves `results/20261104_radMap1/task_*/{sin,hk}_ref_IdVd.csv` and the Nov 11 model `results/20261109_radEB1/task_*/sin_b_eb1_IdVd.csv`. Both ran with the old FP contact box. The fixed-contact scripts use the reruns instead: pre-irradiation `results/20261120_fpFixPre/task_*/fpfix_{sin,hk}_ref_IdVd.csv` (fpFixPre 52134553) and the refit Nov 11 model `results/20261121_fpFixScaleEB1/task_*/fpscale_sin_b_eb1_d1.5e18_IdVd.csv` (fpFixScaleEB1 52223190, SiN biased, damPeak 1.5e18), as `PRE` and `NOV11` in `plot_fxSeries28.py` ([[fp-contact-fix]]).

**Plot style.** The October trap-map and position-map figures (`analyze_onset`, `analyze_trapMapSets`, the archived `analyze_mobCompare`, `plot_posVd`, `plot_posOnset`) share one style. It uses a recessive grid and axes, a one-hue sequential blue ramp (`SEQ`) for magnitude, text in ink colours and legends off the data. Later scripts use their own palettes: viridis in `radCurves` and `radPlacementFig`, jet in `plot_seeMaps`, matplotlib's default cycle in `radCompare` and `radFit`, and 0-3 strike ramps in the step scripts (orange for SiN, blue for HighK).

**Shared style constants (AN-14, commit d6fcfbf, 2026-12-04).** Colours that several scripts used are now named in `analysis/common.py`, with their values unchanged, so no figure changed: the strike ramps `STRIKE_SIN_28`, `STRIKE_HK_28`, `STRIKE_SIN_STEP` and `STRIKE_HK_STEP`; the rad-era greys and axes colours `GRID_LIGHT`, `GREY_REF`, `GREY_PRE`, `GREY_DARK`, `RAD_EDGE` / `RAD_LABEL` / `RAD_TICK` and `FONT_PLAIN`; `BLUE_BRIGHT` / `ORANGE_BRIGHT` (Nov 4-7 rad maps); `GREY_NOTRAP` (October curve tracer); the slide shades `SLIDE_BLUES`, `SLIDE_SPAN`, `SLIDE_BAND`, `SLIDE_BARRIER`, `SLIDE_METAL`; the 3D-render colours `RENDER_REGION`, `RENDER_TRACK`, `RENDER_BG`, `RENDER_INK`, `RENDER_LABEL_BG`; and `axes_rc(size, ink, muted, tick, extra)`, which builds the rcParams for font size and axes colours. Ramps that differ in even one colour stay separate, because merging them would change figures.

## Curve-tracer era (pulsedIV.tcl, Sep-Oct)

| Script | Usage | Inputs | Outputs | KB note |
|---|---|---|---|---|
| `analyze_onset.py`: collapse class and onset per device | `<run_dir> <tag> [rows cols xpar ypar]` (default trapLevel, hotEb, hotTau, trapPeak) | `<run_dir>` and `<run_dir>Retry*`, `task_*/pulsedIV_*.csv` + `params.json`; keeps each device's furthest run | `figures/<tag>.png`, `figures/<tag>_metrics.csv` | [[collapse-classification]], [[late-onset-search]] |
| `analyze_trapMapSets.py`: 3D depth and suppression surfaces over (depth, y) | `[run tag]` (default `results/20261001_trapMapF_field`, `trapMapF_field`) | a trap map with a trap-free task | `figures/<tag>_metrics.csv`, `<tag>_tp<peak>_tl<level>.png`, `<tag>_overview_{depth,suppression}.png` | [[field-mobility-trap-map]] |
| `plot_posVd.py`: per-Vd 3D suppression surfaces with a shared z scale; stalled points as orange × | `<run_dir> <tag> [Vd list]` (default 0.3, 0.6 ... 3.0) | a position map (trapMeanX x trapMeanY) | `figures/<tag>_grid.png`, `figures/<tag>_frames/Vd_<v>.png`, `figures/<tag>_onset.png` | [[position-maps]] |
| `plot_posOnset.py`: 3D onset surface, earliest collapse highest | `<run_dir> <tag>` | a position map | `figures/<tag>_onset3d.png`, `figures/<tag>_onset3d_frames/` | [[position-maps]] |
| `make_gif.py`: GIF from `Vd_*.png` frames, shared palette, last frame held | `<frames_dir> <out.gif> [ms_per_frame [hold_last_ms]]` (default 350, 2000) | frames of `plot_posVd` or `plot_posOnset` | `out.gif` | [[position-maps]] |
| `plot_lateIdVd.py`: latest deep collapses vs trap-free | none | `results/20261002_onsetField3` | `figures/lateOnset_IdVd.png` | [[late-onset-search]] |
| `plot_curveTracer.py`: Id-Vd at other Vg, one folder per Vg | `[run_dir]` (default `results/20261003_curveTracer`, job 44573629) | the run, plus reference curves from onsetField1 and onsetField3 | `figures/Vg_<Vg>V/curveTracer_Vg<Vg>V.png` and copies of the CSVs | [[gate-bias]] |
| `plot_sensitivity.py`: one-at-a-time trap-lever sensitivity | `[run_dir]` (default `results/20261017_sensitivity`) | a `archive/sweeps/pulsedIV_sensitivity.slurm` run | `figures/sensitivity_metrics.csv`, `sensitivity.png`, `sensitivity_IdVd.png` | [[trap-sensitivity]] |
| `plot_vgOnset.py`: collapse onset vs gate bias | `<out.png> "<title>" label=csv ...` | pulsedIV CSVs | `out.png`; prints the onset per curve | [[vg-dependence]] |
| `plot_deckVg1.py`: HighK vs SiN Id-Vd at Vg +1 per trap position | `[run_dir]` (default `results/20261021_deckVg1`, job 47062225) | a `archive/sweeps/pulsedIV_deckVg1.slurm` run | `figures/deckVg1_IdVd.png` | [[highk-vs-sin]] |

GIF recipe: `python3 analysis/plot_posVd.py <run> <tag>_gif $(python3 -c "print(','.join(f'{0.1*k:.1f}' for k in range(1,31)))")`, then `python3 analysis/make_gif.py figures/<tag>_gif_frames figures/<tag>.gif`.

Frame folders: the six `figures/posMap*_frames/` folders of `plot_posVd` (60 PNGs) are committed. The `plot_posOnset` frames (`*_onset3d_frames/`) and the GIF-recipe frames (`figures/<tag>_gif_frames/`) are not committed; since 2026-11-21 both patterns are gitignored at any depth under `figures/` (`figures/README.md`). Stage figures by explicit path all the same.

## Calibration and energy balance

| Script | Usage | Inputs | Outputs | KB note |
|---|---|---|---|---|
| `calib_score.py`: rigid gate shift dv that minimises the rms % error over Vg -2.6..+1 V | `[--phiB 1.65] label=sim.csv ...` | `figures/calib_IdVg_*.csv` (written by `drivers/calibIdVg.tcl`) and `data/rfDeviceHFO2_Experimental.csv` | prints a dv / phiB / rms table; writes no files | [[calibration]] |
| `plot_calib.py`: transfer-curve calibration plot | `<out.png> label=sim.csv ...` | as calib_score | `out.png` (Id-Vg linear and log, % error, gm) | [[calibration]] |
| `plot_eTempStd.py`: trap study with eTemp 1, etStats 0, etThermo 0 | `[run_dir]` (default `results/20261013_eTempStd1`, job 45768739) | the run, `results/20261008_eTemp1`, onsetField1 and onsetField3 | `figures/eTempStd_IdVd.png` | [[energy-balance]] |

The model standard has been `eTemp 0` since 2026-10-16 ([[energy-balance]]).

## Rad model (radIV.tcl)

| Script | Usage | Inputs | Outputs | KB note |
|---|---|---|---|---|
| `radMetrics.py`: shared helpers | imported | - | `vth_gm` (linear extrapolation at max gm), `ron_step` (Ron from the slope for 0 < Vd ≤ 0.5 V, largest neighbour drop), `guard_private_output`, `load_pre_scalars` | [[rad-model]] |
| `radCompare.py`: per task Vth, gm, Id at Vg -2.6 / -2.0 / -1.4 (Vd 0.1), Id at Vg +1 at 1 / 2 / 4 / 6 / 10 V, Ron, largest step, Ioff | `<run_or_task_dir>... [--targets t.csv] [--plot out.png] [--ref LABEL]` | radIV task dirs (`params.json`, `*_IdVg.csv`, `*_IdVd.csv`) | table on stdout (`--ref` adds post/pre ratios); optional 3-panel plot | [[rad-model]] |
| `radFit.py`: fits lumped drain-access elements (series R, offset V0) to post/pre ratios | `<pre_task> <post_task>:<curve> ... [--targets t.csv] [--plot out.png]` | radIV tasks and the untracked measured targets | best (V0, R) and the rms of the log ratios over Vd 0.5-10 V | [[rad-model]] |
| `radMap.py`: damage-region map from uniform-site runs (`damSites`) | `<run_dir>... --csv out.csv [--plot out.png] [--xlabel TEXT]` | each deck's `*_ref` task is the reference | CSV per task (Vth, gm, Ron, Id at 1 / 4 / 10 V, largest step, give-up Vd); e.g. `figures/rad/radMap1.png` | [[damage-region-map]] |
| `radCurves.py`: Id-Vd of a position map, one panel per deck | `<run_dir> <out.png>` | radMap1-style labels | e.g. `figures/rad/radMap1_curves.png` | [[damage-region-map]] |
| `radMeshFig.py`: damaged sections on the standard and fine meshes | `<radMap1_dir> <radMesh_dir> <out.png>` | radMap1, radMesh | `figures/rad/radMesh_curves.png` | [[damage-region-map]] |
| `radPlacementFig.py`: strike placement on a fine mesh | `<out.png> <title> <run> <pattern with {d} and {y}> y1 y2 ...` | the run, plus fixed radFine and radMesh extras | `figures/rad/placement_{w0.1,4e18,8e18}.png` | [[damage-region-map]] |
| `radPartialWidth.py`: partial-width estimate, parallel columns, no solver | none | radMap1 `hk_ref`; radMesh `hk_y1.50_m05` and `hk_w0.1_m05` | prints only | [[damage-region-map]] |
| `plot_radFinal.py`: consolidated pre/post model, 3 panels | `[run_dir] [--pre pre_run_dir] [--targets t.csv] [--out fig.png] [--damPeak 5e18\|""]` (default `results/20261025_radFinal`, job 47693156) | radFinal-style labels `pre_`, `nb_`, `b_` + `{highk,sin}` | default `figures/radFinal_model.png` | [[rad-model]] |
| `plot_radMechanism.py`: model-only mechanism figures | none | radFinal8, radFinal11, radFinal | `figures/radMech_damage.png`, `figures/radMech_SiN_IdVd.png` | [[rad-model]] |
| `plot_radStrikeN.py`: 0-3 strikes on the 17 V stress model | `<run dir> <out dir>` | `task_*/{sin,hk}_N{0..3}_IdVd.csv` (and `_IdVg.csv`) | `<out dir>/{sin,hk}_IdVd.png`, `summary.png`, `metrics.json` (committed in `figures/rad/strikeN/`) | [[rad-model]] |
| `plot_rad28strike.py`: 0-3 strikes on the 28 V stress library | `<run dir> <P> <out.png>` | rad28strikeL (51763582) | `figures/rad/strike28/strike28_<P>.png` | [[rad-model]], [[stress-library]] |

## Step search and mesh checks (28 V stress)

These read the old-box runs (before the FP contact fix of 2026-11-20); the fixed-contact versions of their figures come from the scripts in "Fixed FP contact" below.

| Script | Usage | Inputs | Outputs | KB note |
|---|---|---|---|---|
| `plot_radStep.py`: every Id-Vd of a run, one panel per group, drops listed | `<run dir> <out.png> [min_drop mA/mm] [group regex]` | labels like `A_p1.5e+18_n5e+18_N3` (the panel is the label without `_N<k>`) | `out.png`, `<out>_drops.json` | [[step-search-28v]] |
| `plot_radStepSeries.py`: matched 0-3 strike series, SiN and HighK | `<out prefix> [key ...]` | hard-coded radStep runs (keys of `SERIES`) | `<prefix>_<key>.png`, `<prefix>_all.png`, with keys also `<prefix>_deliverable.png` (committed as `figures/rad/step28/series_*.png`) | [[step-search-28v]] |
| `plot_radStepFS.py`: field-scaled strike series and a what-if width estimate | `[out prefix] [f]` (default `figures/rad/step28/fieldscaled`, 0.25) | radStepC, radStepI | `<prefix>_series.png`, `<prefix>_segments.png` | [[step-search-28v]] |
| `plot_radStepH.py`: round H, SiN and HighK side by side | `[out.png]` (default `figures/rad/step28/fieldstrike_H.png`) | radStepC, radStepH | `out.png` | [[step-search-28v]] |
| `plot_meshSeries.py`: 0-3 strike series, one column per mesh; prints every drop | `[out.png] [set key ...]` (default `figures/rad/step28/mesh_series.png`) | radStep A-F, meshChkLoad_m10 and m5fix, radStepM, radStepM2, radStepM3 (never submitted, so the 2.5 nm column is empty) | `out.png`; drop table on stdout | [[step-search-28v]] |
| `plot_meshDeliverable.py`: the mesh-checked deliverable, drops marked by arrows | `<out.png> <key> [<key> ...]` (e.g. `lev30_n8 lev40_n7`) | keys of `plot_meshSeries.SETS` | `figures/rad/step28/mesh_deliverable.png` | [[step-search-28v]] |
| `plot_meshChkSteps.py`: the first mesh check of the strike steps; superseded by plot_meshSeries | `[out.png]` (default `figures/rad/step28/meshchk_steps.png`) | radStep runs, meshChkLoad_m10 51939191, meshChkLoad_m5fix 51939192 | `out.png` | [[step-search-28v]] |
| `testRegister.py`: register of the stepped-collapse tests | `<out.json> [--no-hpg]` | the params files, read through `radparams.params_path` (`sweeps/` or `archive/sweeps/`), synced `results/<dir>/task_*/`, and sacct over `ssh -o BatchMode=yes hpg` unless `--no-hpg`. `ROUNDS` (extended 2026-12-03, commit d6fcfbf): rad28strikeL (S), rounds A-K and rad3dRod (old box), the fixed-box remakes fx-S and fx-A to fx-K, and fxFieldStrike1 (FS1). Not in it: rounds M-M3, the meshChk and radStepDiag runs and their fx remakes. Rounds S-H and 3D give the same rows as before | JSON for the `tests` dataset of the Stepped-Collapse Test Register dashboard | [[step-search-28v]] |

## Cuts from vdCuts runs (radIV `vdCuts 1`)

| Script | Usage | Inputs | Outputs | KB note |
|---|---|---|---|---|
| `vdcuts.py`: reader | imported: `load(path) -> {Vd: {label: (y, value)}}` | `<label>_vdcuts.txt`: cuts along y at x 0.016 µm (1 nm below the AlGaN/GaN interface) of IonAcceptor, Elec, Ey and TeTrap, plus IonAcceptor and TeTrap at x 0.008 µm (labels `*_x0.008`) | - | [[step-mechanism]] |
| `vdcutsDropTable.py`: what switches at each drop | `<task dir> [<task dir> ...]` | vdCuts task dirs | table on stdout | [[step-mechanism]] |
| `plot_vdcutsDrops.py`: channel profiles before and after each drop | `[--linfill] <task dir> <out.png> [title]`; `--linfill` (2026-12-03) draws the mid-barrier filled-trap row on a linear scale | a vdCuts task dir | e.g. `figures/rad/step28/diag/lib_*.png` (old box); the fixed-contact `figures/rad/fpfix/diag/` has figures of the same names plus `m5_E_lev0.4_N2.png` | [[step-mechanism]] |
| `plot_pocketVolts.py`: voltage across each damaged spot vs Vd | `[--ref=<dir>,...] [--reflabel=<text>] [--suptitle=<text>] <out.png> <title>=<task dir> ...` (the title's leading digit is the strike count). `--ref` (2026-12-03) draws one reference task per column dashed behind the main curves, e.g. the old-box run under its fixed-box remake; without the flags the output is unchanged | vdCuts task dirs | e.g. `figures/rad/step28/diag/pocket_volts.png`; fixed contact `figures/rad/fpfix/pocket_volts_fixed.png`, `pocket_volts_fixed_m5.png` | [[step-mechanism]] |
| `pocketSwitches.py`: which damaged spot ("pocket") switches when, and whether every switch is a drop (step-mechanism re-check on the fixed contact, 2026-12-03) | `[--nstr k] <task dir> [<task dir> ...]` | vdCuts task dirs; pockets from `plot_pocketVolts.POCKETS` (stress band plus the first N strikes, N from `--nstr` or the label's `_N<k>`) | table on stdout per pocket: its voltage at Vd 0.1 V and where it reaches 0.5 V; its switch (the first Vd where the pocket voltage rises at least 0.7 V per V of Vd on two consecutive 0.1 V steps) with the barrier fill and the Id dip; where the barrier fill reaches 3.3e18 cm⁻³; then every drop (table rule) with the pocket that jumps most | [[step-mechanism]] |
| `plot_pocketThreshold.py`: pocket voltage at the first switch, old FP box against the fixed one | `<out.png> <title>=<old task dir>,<new task dir> [...]` | pairs of vdCuts runs of the same case (old box, fixed box) | `figures/rad/fpfix/pocket_threshold_fixed.png` (0.46-0.60 V at 13 first switches, commit 55bbe89) | [[step-mechanism]] |

## Fixed FP contact (2026-11-21 on)

Model output only. Results dirs as named in each docstring; job IDs in [[fp-contact-fix]] and [[step-search-28v]]. Labels of the 28 V remakes keep the pre-fix densities; field-dependent damage ran at 0.4 times them (`radparams.R_28V`), plain strikes as labelled.

| Script | Usage | Inputs | Outputs | KB note |
|---|---|---|---|---|
| `plot_fpFixPre.py`: pre-irradiation, percent change fixed against old FP box | `[out.png]` | fpFixPre, radMap1, fxRadHV, radHV | `figures/rad/fpfix/pre_contact.png` | [[fp-contact-fix]] |
| `plot_fpFixScale.py`: damage-scale refit of the Nov 11 model, SiN and HighK biased Id-Vd after the 17.66 V stress, old box at 7e18 against the fixed box at 7e17-3e18 | `[out.png]` (default `figures/rad/fpfix_scale_eb1.png`) | radEB1 50411481, fpFixScaleEB1 52223190, fpFixPre 52134553 | `figures/rad/fpfix_scale_eb1.png` | [[fp-contact-fix]] |
| `plot_fpFixRemakes.py`: Nov 11-based remakes on the fixed FP box, old against new | `[out dir]` | fxRadStrikeN, fxRadStrike2, fxRadHV, fpFixScaleEB1, fpFixPre, fpFixEB1 | `figures/rad/fpfix/{nov11_IdVd,strikeN_IdVd,strike2_radHV}.png` | [[fp-contact-fix]] |
| `plot_fxScale28.py`: 28 V damage-scale refit, stress-only Id-Vd for every scale against the old-box C_p1.5_N0 (SiN) and C_hk_p1.5_n6e18_N0 (HighK); legend gives each curve's first drop and rms difference | `[out.png]` (default `figures/rad/fpfix/scale28_fit.png`) | fpFixScale28 (52354341, 52385669), fpFixScale28b 52585664, radStepC 51799741, fpFixPre | `figures/rad/fpfix/scale28_fit.png` (6e17 chosen, R_28V 0.4) | [[fp-contact-fix]] |
| `plot_fxSeries28.py`: rounds A-K remade, one grid per round; drop table on stdout. Its helpers (`fx_curves`, `ndrops`, `drops`, `mark_drops`, `PRE`, `NOV11`) are imported by the other `plot_fx*28` scripts | `[out dir]` (default `figures/rad/fpfix`) | `results/20261124_fxRadStep{A..K}/task_*`, fpFixPre, fpFixScaleEB1 | `series_{A..K}.png`, `series_overview.png` (drops per strike count, SiN and HighK side by side), `series_best3.png` | [[step-search-28v]] |
| `plot_fxStrike28.py`: round S remade, 0-3 plain 3e18 strikes on the 28 V stress at labels p1.5e+18 / p2e+18 (run 6e17 / 8e17) | `[out.png]` (default `figures/rad/fpfix/strike28_fixed.png`) | fxRad28strikeL 52610347, fpFixPre | `figures/rad/fpfix/strike28_fixed.png` | [[step-search-28v]] |
| `plot_fxMeshSeries.py`: the mesh series remade (library, m10, m5fix, m2p5); prints every curve's drops | `[out dir]` (default `figures/rad/fpfix`) | fxRadStepA-F, fxMeshChkLoad_m10 / m5fix, fxRadStepM, M2, M3; settings = keys of `plot_meshSeries.SETS` | `mesh_series_fixed.png`, `mesh_deliverable_fixed.png` (rows lev30_n8, lev40_n7), `meshchk_steps_fixed.png` | [[step-search-28v]], [[mesh]] |
| `plot_fxStepSeries.py`, `plot_fxContrast.py`: corrected-geometry stepped series on three meshes; SiN vs HighK drops against strike density | `[out.png]` | the fx* remakes | `figures/rad/fpfix/step_series_fixed.png`, `contrast_density.png` | [[step-search-28v]] |
| `plot_fxFieldScaled.py`: field-scaled strikes, rounds H and I remade; and the partial-width what-if (not a simulation) of `plot_radStepFS` | `[out prefix] [f]` (default `figures/rad/fpfix/fieldscaled`, 0.25) | fxRadStepH 52610355, fxRadStepI 52610356, fxRadStepC 52610350 | `<prefix>_fixed.png`, `<prefix>_segments_fixed.png` | [[step-search-28v]] |
| `plot_fxFieldStrike1.py`: field-scaled strikes on a weak stress band, SiN against HighK, one panel per band scale and strike density | `[out.png]` (default `figures/rad/fpfix/fieldstrike1.png`) | fxFieldStrike1 52761027, fpFixScale28 | `figures/rad/fpfix/fieldstrike1.png` | [[step-search-28v]] |
| `plot_fxFsMesh.py`: mesh check of the field-scaled strikes, eight panels (SiN band 2e17 N0-N3, SiN band 3e17 / trap 0.40 N0 and N1, HighK band 2e17 N0 and N1), library (10 nm) against fs5 and fs2p5 per case (SiN band 3e17 N0 has no library run), drop episodes by the table rule marked; prints the drop table. Cases without a run are left out (HighK on fs2p5; SiN band 3e17 N0 on the library mesh); every fs5 and fs2p5 curve has been in since 2026-12-06 (tasks 0-13) | `[out.png]` (default `figures/rad/fpfix/fsmesh_check.png`) | fxFsMeshLoad 54018786 (`results/20261203_fxFsMeshLoad`), fxFieldStrike1 52761027 (`results/20261125_fxFieldStrike1`), fpFixScale28 (`results/20261122_fpFixScale28`, the N0 library curves) | `figures/rad/fpfix/fsmesh_check.png` | [[step-search-28v]], [[mesh]] |
| `plot_pConv.py`: the SiN collapse against p = Vd step / fill passes (2026-12-07): Id-Vd at Vg +1 V on the lean mesh (FLOOXS 2D, triangles) for the stress-only band 6e17, one strike, two strikes, the 0.40 eV one strike and strike B at p 0.025 to 0.0016, plus the drop size against p | `[out.png]` (default `figures/rad/fpfix/pconv_series.png`) | the runs of costLeanLoad 54341307, r3dG1 54379369, vdStep 54545785 and pConv 54551690 under `results/` | the figure; the first-drop sizes per case and p on stdout | [[step-search-28v]], [[3d-strike-sweep]] |

## 3D, TRIM and SEE

| Script | Usage | Inputs | Outputs | KB note |
|---|---|---|---|---|
| `trimTrack.py`: per-ion track parameters per layer | `<trim_out_dir> <HighK\|SiN> <out.json>` | `COLLISON.txt` of a full-cascade TRIM run (`bin/trim_run.sh`) | `data/trim/<deck>_track.json` | [[trim]], [[3d-plan]] |
| `render3d.py`: 3D slice render (render venv) | `<file.vtu> <out prefix> [track field] [iso cm^-3]` | `struct vtk=` output of `drivers/render3d_build.tcl` | `<prefix>_overview.png`, `<prefix>_track.png` (committed as `figures/rad3d/sin3d_track_{overview,closeup}.png`) | [[3d-plan]] |
| `render3d_slice.py`: damaged 3D slice render (render venv) | `<file.vtu> <out.png> [ymin ymax um] [label]` | a radIV `damRod` slice with LogElec and LogTrap fields | e.g. `figures/rad3d/half3d_render.png` | [[3d-plan]] |
| `rad3d.py`: one 3D strike case of the 3D strike sweep (item C3, 2026-12-05): f_eff, the drop onsets (table rule, 8 mA/mm hyst), the parallel-column curve, the stripe currents against Vd and along z, and the z profiles. f_eff is the f for which (1 − f)·Id_N0 + f·Id_X best matches the 3D curve in least squares over the Vd where Id_N0 − Id_X ≥ 20 mA/mm, the D²-weighted mean of the plan's pointwise f_eff(Vd); `--from-onset` keeps only the Vd after X's onset. The docstring holds the file format contract that the FANGS port spec uses (`<label>_IdVd.csv` as radIV; `<label>_stripes.csv` with a `# z_edges_um:` line and stripe currents per mm of total width; `<label>_zprof_Vd<vd>.csv`). `--selftest` builds synthetic curves and files: f_eff recovers f within 1e-3, and `radparams.c3d3` gives 9 / 13 / 15 / 19 / 21 z planes at W 0.25-4 | `<case_IdVd.csv> --n0 <IdVd.csv> --full <IdVd.csv> [--f F] [--strike ZLO ZHI] [--vmax V] [--from-onset] [--out PREFIX]`, or `--selftest` | FANGS 3D outputs (stripes and z profiles read when present); the 2D references N0 and X (full-width strike) on the same mesh and stress, as paths or globs | `<PREFIX>_IdVd.png`, `_stripes.png`, `_zprof.png`, `_summary.json` (default prefix `figures/rad3d/<label>`); summary on stdout | [[3d-strike-sweep]] |
| `plot_seeFieldPositions.py`: biased vs gate-only DC field, and head / drain-end peaks over time for three strike positions (render venv) | `[out.png]` | fxStrikeField28, fxSeeMap28 | `figures/see/strike_field_bias.png` | [[see-plan]] |
| `plot_seeField.py`: lateral field on the 2DEG row during a strike transient (render venv; `--check` cross-checks the gradient) | `[out.png]` | `drivers/seeIV.tcl` snapshots | `figures/see/strike_field_28V.png` | [[see-plan]] |
| `plot_seeMaps.py`: current-density maps of a strike transient (render venv) | `<out.png> <row label>=<prefix> ... [--carrier p\|n] [--y ymin ymax] [--x xmin xmax] [--clim lo hi] [--strike y0] [--ncol k]` | `drivers/seeIV.tcl` snapshots (`seeMapTimes`, `seeMapDC`) | e.g. `figures/see/map28_{hole,elec}J.png`, `poc_{hole,elec}J.png` | [[see-plan]] |

## Params generators (they write sweeps/params_*.txt)

| Script | Usage | Inputs | Outputs | KB note |
|---|---|---|---|---|
| `genRadStudy.py`: the Nov rad studies, the stress library, the step rounds, the mesh checks, seeMap28, the fpFix sets, the fixed-contact fx* remakes, the fsmesh check, the run-time tests of Dec 5 and their follow-ups, and the FLOOXS studies of the 3D strike sweep (r3dMap, r3dRegress, r3dG1) | `[--check] [--force <name>] [--show <study or params name> [label]]` | constants and builders in `analysis/radparams.py`; one function per study, registered in `STUDIES` | 109 params files (listed below; 54 in `sweeps/`, 55 in `archive/sweeps/`) | [[sweep-pattern]], [[step-search-28v]], [[fp-contact-fix]] |
| `radparams.py`: constants and line builders for the generators (calibration prefix, damage blocks, deck table, mesh patches, Gaussian strikes, the 28 V load paths, the emit / check / show machinery); since 2026-12-05 also the lean mesh on the 3D deck (`C3D_XY3`, `c3d3(W, edges, spots)`, `c3d3_planes`; a strike limit on a wall or `*` is dropped, a spot on a wall refines that wall) and `line_rule`, a Python copy of FLOOXS's line-spacing rule that reproduces the grid-line counts of the job logs | imported | - | - | [[sweep-pattern]], [[3d-strike-sweep]] |
| `genRad3d.py`: the 3D slice studies | `[--check] [--force <name>]` | `data/trim/SiN_track.json` (the `damTube` columns of rad3dTrack1) | `params_rad3d{Build,Solve,Track1,Rod}.txt` | [[3d-plan]] |

- **The generated files are the HPG record.** A rerun of both generators in a clean `git archive HEAD` copy reproduced every committed file byte for byte (63 of 63 and 4 of 4 on 2026-11-21, after the library refactor). On 2026-12-04 `--check` in the working tree reported all 94 genRadStudy and 4 genRad3d files unchanged; on 2026-12-05 (branch r3d) 107 and 4; on 2026-12-07, after the archive move, 109 and 4.
- **genRadStudy.py writes:** fpFixEB1, fpFixEB1p, fpFixLoad (never run; superseded by fpFixScale28), fpFixScale28, fpFixScale28b, fpFixScaleEB1, fpFixMesh, fpFixPre, fpFixStress; the fixed-contact remakes fxFieldStrike1, fxMeshChkLoad_m10, fxMeshChkLoad_m5fix, fxMeshStressM10, fxNoCut28, fxRad28strikeL, fxRadHV, fxRadStepA to fxRadStepK (11 files), fxRadStepDiag, fxRadStepDiag5, fxRadStepM, fxRadStepM2, fxRadStepM3, fxRadStrike2, fxRadStrikeN, fxSeeMap28, fxStrikeField28; the fsmesh check fxFsMeshStress, fxFsMeshLoad and fxFsMeshResume (2026-12-03/04, states in `radparams.HOMELIB`, meshes `radparams.FSMESH`); the run-time tests costIter, costThreads, costLeanStress, costLeanLoad, costFill and costUpd and the follow-ups bufStress, bufLoad, turinChk, r35Stress and r35Load, smoothMax (2026-12-05, [[run-cost]]); the 3D strike sweep's r3dMap, r3dRegress (batch A) and r3dG1 (batch B) (2026-12-05, [[3d-strike-sweep]]); meshChkLoad_m10, meshChkLoad_m5fix, meshChkStress, meshChkStress2p5, rad28fit, rad28strike, rad28strikeL, radChk, radChk2, radEB1, radEB2, radEmit, radEmit2, radEmit3, radExp1, radExp1b, radExp2, radExp3, radFam, radFinal12, radFine, radGauss, radGauss2, radHV, radMap1, radMap2, radMesh, radMulti, radRon, radStepA to radStepK (11 files), radStepDiag, radStepDiag5, radStepM, radStepM2, radStepM3, radStress, radStressIO, radStrike2, radStrikeN, radVth, radVth2, radVth3, seeMap28, stressLib and stressLibResume.
- **Overwrite rail (2026-11-21).** Both generators write a file only when it is new or unchanged. If a tracked params file would change (for example after an edit to a shared constant in `radparams.py`), they print the diff and refuse unless `--force <name>` is given. Run `--check` first; it writes nothing. `--show` prints a study's effective levers (last value wins) against its base set. Add a new study as a new function and `Study(...)` entry; never edit the rows of a study whose job ran (rules in `sweeps/README.md`). Don't rename the scripts.
- **Format.** Each line of a generated file is `label|lever=value;lever=value;...` (read by `sweeps/radIV.slurm`). The pulsedIV-era files use positional columns instead. When a lever repeats on one line, the last value wins. Damage sites are `{ymin ymax xmin xmax N}` (µm along the channel, µm below the AlGaN top, cm⁻³). Gaussian strikes are `{y x sigma N}`, or since item C1 of [[3d-strike-sweep]] (branch r3d) `{y x sigma N zlo zhi sigmaz sigmax}`, with `* *` for the full width in 2D.
- **radFine names two studies.** `archive/sweeps/params_radFine.txt` (moved from `sweeps/` on 2026-12-07) holds radFine Nov 5 (job 49735196). The radFine Oct 24 params (job 47562303) are only in git history: `git show 0fbf0ce:sweeps/params_radFine.txt`.
- **Hand-written params files** are the other 68 of the 181 tracked params files in `sweeps/` and `archive/sweeps/` (109 from genRadStudy, 4 from genRad3d; counted 2026-12-07: 3 in `sweeps/`, 65 in `archive/sweeps/`; `params_eTempDebug.txt` moved to `archive/energy_balance/` on 2026-11-21). Only the three clean-up test files are in `sweeps/`; the rest are in `archive/sweeps/`. They are the Sep-Oct curve-tracer files (curveTracer, deckVg1, eTemp*, eTempStd*, iterLimit, onsetField*, posMap*, reorgCheck, sensitivity, trapMapF_field, vgEB*) and rad28a, radCal1-3, radDam1-2, radFinal and radFinal2-11, radFit1-2, radIns, radNE1-2, radNEsmoke, radNHsmoke, radPhys1, radPost, radQDsmoke, radWin, seeGen1-2, seeIso1, seeSmoke1, the stress* checks, and the three clean-up test files `params_cleanupVerify.txt`, `params_cleanupVerifySee.txt` and `params_cleanupVerify_pulsedIV_eTemp.txt` (2026-12-04).

## Clean-up verification

| Script | Usage | Inputs | Outputs | KB note |
|---|---|---|---|---|
| `costCompare.py`: verdicts on the run-time tests of 2026-12-05 (studies costIter, costThreads, costLeanLoad, costFill, costUpd) | `<test_run_dir> [<ref_run_dir> ...] [--quiet]` (default reference `results/20261203_fxFsMeshLoad`) | maps each test label to its reference curve (cost_lean_<deck>_c3d_* → fx_fsm_<deck>_fs5_*; the others strip their prefix) and gives IDENTICAL (byte-identical CSV), CLOSE (drops, onsets, sizes and Id within the [[run-cost]] criteria over the shared Vd range) or DIFFERENT with the reason; per task the Newton work from the SLURM log (converged calls, most iterations in one, failed attempts and their iterations) | one verdict line per test and reference, a Newton line per task; exit 1 if any is not IDENTICAL or CLOSE | [[run-cost]] |
| `cleanupCompare.py`: byte-for-byte comparison of two runs of one params file through one SLURM template (written for the clean-up verification, commit 643fcd4, 2026-12-04; works for any such pair) | `<base_run_dir> <new_run_dir> [<base_run_dir> <new_run_dir> ...] [--quiet]` (`--quiet`: only FAIL lines and totals) | each pair is one study: task folders matched by name, every file except the copied inputs (`GaN_modelfile_masterD`, every `*.tcl`), `*.gz` compared after gunzip; SLURM `.out` / `.err` logs matched by array index: the whole log of each, and for the `.out` also the driver's marker lines in order. Normalised: run folder, repo root, run name and job IDs; in logs only, the wall-clock and memory lines, the Newton-row times and hex addresses. A core file or a file on one side only is a FAIL | one `PASS` / `FAIL <study> <what>` line per check with the first differing line (and the largest relative difference when only numbers differ), then `TOTAL n PASS, m FAIL`; exit 0 all pass, 1 any FAIL, 2 usage error | [[cleanup-plan]] |
| `cmpState.py`: node-by-node comparison of two FLOOXS struct states on the same mesh, e.g. one stress solved along two Vd paths (written for the fs2p5 resume path check, 2026-12-06) | `<state_a> <state_b> [fields] [--window]` (fields comma-separated, default `DevPsi,Qfn,Estress,EstressT`; `--window`: AlGaN and GaN at x ≤ 0.05 µm, y ≥ 0.30 µm, radIV's damage window) | reads the `.str` / `.str.gz` text format (`c` coordinates, `s` solution names, `r` regions, `n` node rows), matches fields by name, refuses different coordinates or node sets | per field and region: largest absolute difference, largest and rms relative difference (floored at 1e-3 of the region maximum, or 10% in the window) and where; in the window also the largest \|(a/b)⁴ − 1\| where b is at least half the maximum (what the E⁴ damage sees) | [[step-search-28v]], [[stress-library]] |

The test set it compares is `sweeps/params_cleanupVerify*.txt` (radIV, seeIV and pulsedIV through `pulsedIV_eTemp.slurm`; run names and job IDs in `sweeps/README.md`). The verification is done: Dec 4 (54247315-54247320) seeIV and pulsedIV 32 PASS and radIV tasks 0-2 and 6-9 PASS, tasks 3-5 cut by the 2 h limit; Dec 5 rerun of tasks 3-5 with 6 h (54300382 against 54300383) 22 PASS, 0 FAIL. The branch `cleanup-dec03` was merged as 45b9c31 on 2026-12-05 ([[cleanup-plan]]).

## Talk and dashboard-day figures

Each makes fixed figures from hard-coded results paths. Nine more one-off day-figure scripts moved to `archive/analysis_dayfigs/` on 2026-11-21 (stage 4 of [[cleanup-plan]]); their rows are under "Archived scripts" below.

| Script | Usage | Inputs | Outputs | KB note |
|---|---|---|---|---|
| `plot_headline.py`: talk headline, the late set at y 2.4 µm against the measured collapse window | `[run_dir]` (default `results/20261013_eTempStd1`); `HEADLINE_FONT_DIR` for Source Sans 3 | eTempStd1 (job 45768739), onsetField3RetryRamp | `figures/eTempStd_headline.png` | [[energy-balance]] |
| `plot_posSlides.py`: trap-placement talk figures | none; `HEADLINE_FONT_DIR` | the six position maps | `figures/posSlide_lateral.png`, `posSlide_sets.png` | [[position-maps]] |
| `plot_strikeSlides.py`: the Oct 16 two-slide deck | none; `HEADLINE_FONT_DIR` | `results/20261002_posMapLate`, `figures/fieldPlateFM_cuts.csv` (job 46241088; no script in `analysis/` makes it) | `figures/strikeSlide_IV.png`, `strikeSlide_placement.png`, `fieldSlide_highk.png` | [[highk-vs-sin]] |
| `plot_radFinalEB.py` | `<out.png>` | radMap1, radEB1 | `figures/rad/radFinalEB_IdVd.png` | [[rad-model]] |

## Archived scripts (2026-11-21)

Moved out of `analysis/` in stage 4 of [[cleanup-plan]], with only their usage lines edited. Run them from the repo root as `python3 archive/<folder>/<script>.py <args>`. Each folder's README says why it was archived and which runs and jobs it belongs to; `archive/analysis_dayfigs/README.md` also gives each figure's dashboard day. The archived `plot_radStepHighlights.py` still imports `plot_radStep.drops` from `analysis/`, through its own `sys.path.insert(0, "analysis")`.

| Script | Usage | Inputs | Outputs | KB note |
|---|---|---|---|---|
| `archive/static_mobility/analyze_mobCompare.py`: static vs field Run F maps, each against its own trap-free device | `[trapPeak trapLevel field_run tag]` (default 4e18, 0.55, `results/20261001_trapMapF_field`, `mobCompare_F`) | static map `results/archive_static_mobility/20260927_trapMapSets{,Retry}` | `figures/<tag>_metrics.csv`, `<tag>_3d.png`, `<tag>_compare.png` | [[field-mobility-trap-map]] |
| `archive/energy_balance/plot_eTemp.py`: energy-balance runs vs the local-field model; ETemp profiles | `[run_dir]` (default `results/20261008_eTemp1`, the etStats-1 run) | the run, plus onsetField1 and onsetField3 | `figures/eTemp_IdVd.png`, `figures/eTemp_profiles.png` | [[energy-balance]] |
| `archive/analysis_dayfigs/plot_gaussFine.py` | `<out.png>` | deckVg1, radGauss | `figures/rad/gaussFine_decks.png` | [[damage-region-map]] |
| `archive/analysis_dayfigs/plot_radExp1.py` | `<out.png>` | radMap1, radEB1, radExp1, radExp1c | `figures/rad/radExp1.png` | [[rad-model]] |
| `archive/analysis_dayfigs/radEBFig.py` | `<out.png>` | radMap1, radChk2, radFine (Nov 5), radEB1, radEB2 | `figures/rad/hotEb_final.png` | [[rad-model]] |
| `archive/analysis_dayfigs/radGaussFig.py` | `<out.png>` | radGauss, deckVg1 | `figures/rad/gauss_mesh.png` | [[damage-region-map]] |
| `archive/analysis_dayfigs/radFineFig.py` | `<out.png>`; needs `FINAL_REF` in the environment (path to a CSV of the standard-mesh final SiN curve) | radFine (Nov 5), radMulti, radMesh, radFam, radMap1 | `figures/rad/radFine.png` | [[damage-region-map]] |
| `archive/analysis_dayfigs/plot_nov12.py` | `<out dir>` | radHV, radStrike2 | `<out dir>/radHV_28V.png`, `radStrike2_pos.png` | [[rad-model]] |
| `archive/analysis_dayfigs/plot_rad28fit.py` | `<out.png>` | rad28fit, radExp3, rad28fitB, radMap1 | `figures/rad/step28/rad28fit.png` | [[rad-model]] |
| `archive/analysis_dayfigs/plot_rad3dFix.py` | `<out.png>` | `data/rad3d_fangs` (FANGS model output), `results/20261112_rad3dSolve/task_6` | `figures/rad3d/rad3d_fix.png` | [[3d-plan]] |
| `archive/analysis_dayfigs/plot_radStepHighlights.py` | `<out.png> [best]` | radStep runs, radMap1, radEB1 | `figures/rad/step28/step_highlights.png`; with `best`, `step_best3.png` | [[step-search-28v]] |

## Dashboard helpers

| Script | Usage | Inputs | Outputs | KB note |
|---|---|---|---|---|
| `dashboard/webfig.py`: web-sized copies of figures | `python3 dashboard/webfig.py figures/a.png ...` | figures | `dashboard/fig/<name>.jpg` (max 1600 px wide, JPEG q86, `+` dropped from names; GIFs copied unchanged) | [[dashboard]] |
| `dashboard/build_cleanup_page.py`: the clean-up plan page | `python3 dashboard/build_cleanup_page.py` | `kb/workflow/cleanup-plan.md` | `dashboard/cleanup-plan.html` | [[cleanup-plan]] |
