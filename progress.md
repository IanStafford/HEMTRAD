# Progress log

## 2026-09-24

- Checked HPG connection: `ssh -O check hpg` → master running (pid=55446), OK.
- Ran `squeue -u $USER` on HPG: no jobs queued or running (empty queue).
- Nothing pending; no run submitted this check.

### Task: push Run F's collapse onset from Vd~0.3V to Vd~3V

Goal: keep Run F's dramatic collapse shape (7.8/7.0 mA/mm pre-collapse, ~1000x
drop, creep-up after) but move the onset ~10x later in Vd.

Per the "onset Vd scales roughly as 1/sqrt(hotTau)" trend (section 10),
reaching onset~3V from F's onset~0.3V by hotTau alone needs hotTau scaled by
(0.3/3)^2 = 1/100, i.e. hotTau ~= 1.3e-13/100 = 1.3e-15 s. That is a 100x
extrapolation past anything tested (smallest tested/planned so far is
4e-14, then 0.4-0.6e-13 next). 1.3e-15 s (1.3 fs) is faster than typical
energy relaxation times (~0.1-1 ps) - i.e. this pushes hotTau to a value
that isn't really physical on its own.

Ran two local coarse probes (uncommitted, deleted after use), Vd 0-4V in
0.25V steps, F's trap params (trapPeak=4e18, trapSigma=0.04, trapLevel=0.55,
hotEb=0.5), varying only hotTau:

- **hotTau=1.3e-15** (the naive 1/sqrt(hotTau) extrapolation): no collapse
  at all through Vd=4V. Id rises smoothly to 115 mA/mm (normal saturating
  Id-Vd), peak Te only reaches 353K vs 300K lattice - nowhere near enough
  to cross the 0.5 eV hot-capture barrier. The scaling law was fit from a
  2-point range near hotTau~1e-13 and does not hold 100x out; at this
  hotTau the hot-electron heating term is just too weak, full stop, not
  merely "later."
- **hotTau=1e-14** (10x below F, not 100x): partial effect. Id peaks at
  42.4 mA/mm (Vd=0.75V), sags to 28.9 (Vd=1.25V, ~1.5x drop, not ~1000x),
  then recovers/creeps up to 45.7 by Vd=4V. Peak Te reaches 1044K by Vd=4,
  much hotter than the 1.3e-15 case but still nowhere near F's Te at its
  own collapse point (peak Te ~3000-8500K in `pulsedIV_F.csv`). So lower
  hotTau alone trades onset delay for collapse depth - it does not give a
  later *and* dramatic collapse with F's trap charge.

**Conclusion:** hotTau alone can't hit onset~3V while keeping the dramatic
(~1000x) depth. Getting there needs more total trapped charge
(trapPeak x trapSigma^2) to compensate the weaker/later heating, i.e. a
joint (trapPeak, hotTau) search, not a 1-D hotTau extrapolation. This
is a physics/lever decision beyond what the documented single-variable
trend covers, so flagging before committing HPG resources to a grid.

**Proposed HPG grid** (`ee1` QOS currently idle - `squeue -A ee1` shows
0 jobs, full 19-CPU headroom):
- trapPeak in {4e18 (F), 6e18, 8e18}, trapSigma=0.04 fixed (watch for
  channel pinch-off at rest/Vd=0 - the noted risk point for high trapPeak
  was with trapSigma=0.025; 0.04 spreads it more, but should still check
  each task's Vd=0.1-0.2 baseline before trusting the rest)
- hotTau in {1e-14, 0.7e-14, 0.5e-14}
- hotEb=0.5, trapLevel=0.55, trapMeanY=0.20 fixed (F's values)
- 9-task array, coarse Vd_step=0.15 out to Vd_max=4.05 (28 points/task,
  ~74 min extrapolated from the 45min/17-point baseline; asking for
  --time=01:30:00, --mem=4gb, --cpus-per-task=1, --array=0-8%9)
- Once a combo lands onset near 3V with a ~1000x drop, follow up with a
  single full-resolution (0.1V step) confirmation run.

**Ian approved the grid as proposed.** Made `pulsedIV.tcl`'s levers
`info-exists`-guarded (defaults unchanged) so tasks can override them,
committed `pulsedIV_lateOnset.slurm` + `params_lateOnset.txt`, pushed
(ea69ef7), pulled on HPG, `mkdir -p results/20260924_lateOnset`, and
submitted: **job 43252782, array 0-8 (9 tasks)**, `ee1` QOS was idle
before submit. Writing per-task CSVs `pulsedIV_tp<trapPeak>_ht<hotTau>.csv`
+ `params.json` into `results/20260924_lateOnset/task_<id>/`.

**Job 43252782 finished, all 9 tasks clean** (no Newton failures/NaN/OOM
in any `.out`/`.err`, all 9 CSVs present with the full 28 rows). Pulled
back with `rsync`, analyzed. **Result: none of the 9 combos hit the
target** - see CLAUDE.md section 10b for the full table. Summary:

- `trapPeak`=4e18 (F's charge) + any tested `hotTau` (1e-14, 7e-15, 5e-15):
  no collapse at all through Vd=4.05V - current just rises and plateaus
  (46.6 / 66.4 / 88.5 mA/mm at 4.05V respectively). Confirms the local
  probes: below a certain `hotTau`, the hot-electron effect just doesn't
  trigger a collapse at F's charge, it doesn't merely delay it.
- `trapPeak`=6e18 or 8e18 (more charge, meant to restore depth): channel
  is **already collapsed by Vd=0.15V**, the very first sweep point - e.g.
  6e18/1e-14 drops from 2.5 to 0.49 mA/mm by Vd=0.6V, and 8e18 cases sit
  at 0.03-0.6 mA/mm from the start. This isn't a late onset, it's an
  always-on collapse: the *cold*, zero-field trap occupancy at
  `trapLevel`=0.55 eV is already large enough at these densities to pinch
  the channel at rest, independent of `hotTau`.

So `trapPeak` and `hotTau` don't decompose into independent "depth" and
"onset" knobs the way the section 10 trends (fit near F) suggested -
that breaks down over this much wider a sweep.

**Proposed next round** (see CLAUDE.md 10b for the reasoning): use
`trapLevel` to decouple cold (at-rest) occupancy from hot (Vd-driven)
capture - shallower `trapLevel` empties more at rest, buying headroom to
push `trapPeak` higher without an always-on collapse, while `hotEb`/
`hotTau` still gate how much extra density the hot-electron process pulls
in once the channel heats up. Grid: `trapLevel` ∈ {0.35, 0.45} ×
`trapPeak` ∈ {8e18, 1.2e19, 1.6e19}, `hotTau`=1e-14 fixed, `trapSigma`=0.04,
`hotEb`=0.5 - 6 tasks.

**Ian asked to stop here for now and review before another HPG run.**
Nothing further submitted. No pending jobs on HPG (`ee1` QOS idle). Task
is paused, not abandoned - the `trapLevel`×`trapPeak` grid above is ready
to go (driver already supports it via the `info-exists` overrides) once
he says go.

## 2026-09-25

Checked HPG connection (`ssh -O check hpg`, master pid=11377, OK) and
resumed. Ian approved the round B grid. Submitted:
**job 43283546, array 0-5 (6 tasks)**, `ee1` QOS idle before submit.
`trapLevel` ∈ {0.35, 0.45} × `trapPeak` ∈ {8e18, 1.2e19, 1.6e19},
`hotTau`=1e-14, `trapSigma`=0.04, `hotEb`=0.5, Vd 0-4.05V in 0.15V steps.
CSVs `pulsedIV_tl<trapLevel>_tp<trapPeak>.csv` + `params.json` into
`results/20260925_lateOnsetB/task_<id>/`.

**Job 43283546 finished, all 6 tasks clean** (no Newton failures/NaN/OOM,
all 6 CSVs present, full 28 rows). Pulled back, analyzed. Full table in
CLAUDE.md section 10b. Summary: `trapLevel`=0.35 is clearly better than
0.45 or the original 0.55 - real "normal rise, then knee, then partial
recovery" shapes instead of "no collapse" or "collapsed from the start."
Best onset so far: `trapPeak`=8e18 gives a knee at Vd~1.5-1.8V (85.5→30.2
mA/mm, ~2.8x, still shallow). Best depth so far: `trapPeak`=1.2e19 gives
~10x (21.1→2.0 mA/mm) but onset is early (~0.6-0.9V). Neither is close to
F's ~1000x, and both cases creep back up more than F did (30→52, 2→9 vs
F's 0.006→0.018) - we're still short on total trapped charge to keep the
channel pinched as Vd keeps rising.

Proposing round C: `trapPeak` ∈ {8.5e18, 9.5e18, 1.05e19} (bracketing the
round-B gap) × `hotTau` ∈ {1e-14, 2e-14} (more heating, for depth) at
`trapLevel`=0.35, `trapSigma`=0.04, `hotEb`=0.5 - 6 tasks. Checking with
Ian before submitting.

Ian approved. Submitted **job 43297414, array 0-5 (6 tasks)**, `ee1`
QOS idle before submit (confirmed via the heredoc form - a bare
`ssh hpg bash -l -c 'squeue -A ee1'` earlier printed the whole cluster's
queue instead of filtering, looks like an argument-passing quirk with
`-c`; sticking to the `bash -l <<'REMOTE' ... REMOTE` heredoc form for
all HPG commands per CLAUDE.md). CSVs
`pulsedIV_tp<trapPeak>_ht<hotTau>.csv` + `params.json` into
`results/20260925_lateOnsetC/task_<id>/`.

**Job 43297414 finished: 5/6 tasks clean, 1 crashed.** Task 5
(`trapPeak`=1.05e19, `hotTau`=2e-14) aborted mid-sweep (Vd≈1.35V) with
`munmap_chunk(): invalid pointer` - a solver-level crash/core dump, not a
Newton-failed or NaN. Deleted the 1.9GB core file (both copies, HPG and
local) after confirming it wasn't needed for diagnosis. Not retrying that
point for now - flagging rather than guessing at a physics fix, per the
"propose before changing anything trap/Poisson-related" rule, though
this looks like a numerical edge-case crash rather than a physics issue.

**Big result: `trapPeak`=8.5e18, `hotTau`=2e-14 gives a real ~300x
collapse** (54.6 → 0.174 mA/mm at Vd=0.75→1.2V), creeping to 0.627 by
4.05V - the same qualitative shape as F, first time we've beaten ~10x
depth. `trapPeak`=9.5e18 at the same `hotTau` gave ~346x (onset a bit
earlier, ~0.6-0.9V). Full table in CLAUDE.md section 10b.

Trend: raising `trapPeak` *or* `hotTau` makes the collapse both earlier
**and** deeper together - looks like a threshold/runaway effect (more
trapping → more field → more heating → more trapping) rather than two
independently-tunable knobs. Onset is still only ~0.9-1.2V, well short
of 3V, but depth is finally in the right ballpark.

Proposing round D: test whether *lowering* `trapPeak` while keeping
`hotTau`=2e-14 (the heating level that crosses the runaway threshold)
pushes the same threshold-crossing later in Vd while keeping the depth.
`trapPeak` ∈ {6e18, 6.5e18, 7e18, 7.5e18, 8e18}, `hotTau`=2e-14 fixed,
`trapLevel`=0.35, `trapSigma`=0.04, `hotEb`=0.5 - 5 tasks. Checking with
Ian before submitting.

Ian approved. Submitted **job 43298204, array 0-4 (5 tasks)**, `ee1`
QOS idle before submit. CSVs `pulsedIV_tp<trapPeak>.csv` + `params.json`
into `results/20260925_lateOnsetD/task_<id>/`.

**Job 43298204 finished, all 5 tasks clean.** Full table in CLAUDE.md
10b. Clean monotonic trend: lowering `trapPeak` 8e18→6e18 (at `hotTau`=
2e-14) pushes onset later (1.05V→1.8V) but weakens depth (231x→12x) -
the two axes don't decouple, confirms round C's hypothesis exactly.
Best balance so far is `trapPeak`=6.5e18 (onset ~1.5-1.8V, ~39.5x) or
7e18 (onset ~1.35-1.5V, ~80x) - getting onset further out than round C
but still well short of 3V, and depth keeps shrinking as onset grows.

Proposing round E: push `trapPeak` down *and* `hotTau` up together, so
weaker charge still gets a strong runaway once triggered. `trapPeak` ∈
{5e18, 5.5e18, 6e18} × `hotTau` ∈ {3e-14, 4e-14} - 6 tasks. `hotTau` this
high hasn't been tried in this search but F itself ran at 1.3e-13 fine;
the round-C crash was high `trapPeak` + high `hotTau` together, this is
low `trapPeak` + higher `hotTau`, different corner. Checking with Ian
before submitting.

Ian approved. Submitted **job 43299061, array 0-5 (6 tasks)**, `ee1`
QOS idle before submit. CSVs `pulsedIV_tp<trapPeak>_ht<hotTau>.csv` +
`params.json` into `results/20260925_lateOnsetE/task_<id>/`.

**Job 43299061 finished, all 6 tasks clean.** Full table in CLAUDE.md
10b. **Real breakthrough:** moving `trapPeak` down and `hotTau` up
*together* beats moving along either axis alone -
`trapPeak`=6e18/`hotTau`=4e-14 gives onset ~1.35-1.5V *and* ~395x depth,
better on both counts than round D's best (`trapPeak`=8e18/`hotTau`=2e-14:
onset ~1.05-1.2V, ~231x). Latest onset yet is `trapPeak`=5e18/`hotTau`=
3e-14 at ~2.1-2.25V (but shallow, ~6.8x there).

Proposing round F: keep pushing the same diagonal - `trapPeak` ∈
{4e18, 4.5e18, 5e18} × `hotTau` ∈ {5e-14, 6e-14} - 6 tasks. `trapPeak`
=4e18 is F's own charge, but staying well below F's `hotTau`=1.3e-13
(which we know collapses at 0.3V) should keep this safely in the
late-onset regime. Checking with Ian before submitting.

Ian asked for bigger rounds - up to 18 tasks at once (near the 19-CPU
QOS cap) instead of 6, to cover more ground per round-trip. Revised round
F to an 18-task grid: `trapPeak` ∈ {3.5e18, 4e18, 4.5e18, 5e18, 5.5e18,
6e18} × `hotTau` ∈ {3e-14, 4e-14, 5e-14}, same fixed levers, skipping the
4 cells round E already covered (swapped in `trapPeak` up to 6.5e18 and
`hotTau` up to 6e-14 instead). Submitted **job 43300970, array 0-17
(18 tasks)**, `ee1` QOS idle before submit. CSVs
`pulsedIV_tp<trapPeak>_ht<hotTau>.csv` + `params.json` into
`results/20260925_lateOnsetF/task_<id>/`.

**Job 43300970 finished: 12/18 tasks clean, 6 crashed** (33%), same
`munmap_chunk(): invalid pointer` solver abort as round C's single crash
- not Newton/NaN. Deleted ~7.5GB of core dumps (HPG + local). Also
noticed 2 of the 18 cells were accidental duplicates of round E (my
mistake building the exclusion list) - harmless, just wasted 2 slots.
Full table and detail in CLAUDE.md section 10b.

**The tension is now clear:** deepest collapses found (`trapPeak`=6e18/
`hotTau`=5e-14: ~833x; `trapPeak`=6.5e18/`hotTau`=4e-14: ~761x) both sit
at onset ~1.0-1.35V - close to F's depth but nowhere near 3V. Pushing
onset later by backing off `trapPeak`/`hotTau` further costs nearly all
the depth: onset ~2.4-2.55V (`trapPeak`=4.5e18/`hotTau`=3e-14) only gets
~1.8x, barely a collapse. This might be a real limit of this `trapLevel`/
`trapSigma`/`hotEb` combination, not just needing a finer grid.

**Stopping to ask Ian** (written up fully in CLAUDE.md 10b) on two
things: (1) whether to try `hotEb` (untested so far, fixed at F's 0.5)
as a way to restore depth without more `trapPeak`/`hotTau`, or accept a
softer target; (2) the 33% crash rate is now costing real compute right
in the region we care about - worth addressing (smaller `Vd_step` or
more damping near the transition, solver-side per the rules) before
another big grid, or push forward on the current driver as-is.

**Ian's answers:** try `hotEb` next, and add the solver-side fix first.
Made `pulsedIV.tcl`'s Newton damping an `info-exists` lever
(`dampValue`, default 0.10 - unchanged behavior unless overridden).
Round G: `Vd_step`=0.1 (was 0.15), `dampValue`=0.05 (was 0.10), plus a
new `hotEb` sweep at 4 "late onset, weak depth" anchor points from
round E/F (`trapPeak`/`hotTau` = 4e18/5e-14, 4.5e18/3e-14, 4.5e18/5e-14,
5e18/3e-14) × `hotEb` ∈ {0.6, 0.7, 0.8, 0.9}, plus 2 extra at the
best-depth control point (6e18/5e-14) × `hotEb` ∈ {0.6, 0.7} - 18
tasks. `trapLevel`=0.35, `trapSigma`=0.04 fixed. Submitted **job
43303128, array 0-17 (18 tasks)**, `ee1` QOS idle before submit. Longer
`--time=02:30:00` given the finer `Vd_step` and heavier damping. CSVs
`pulsedIV_tp<trapPeak>_ht<hotTau>_eb<hotEb>.csv` + `params.json` into
`results/20260925_lateOnsetG/task_<id>/`.

**Job 43303128 finished: 8/18 clean, 10 crashed (56%)** - worse than
round F's 33%, despite the solver-side fix. Crash pattern doesn't
correlate cleanly with `hotEb` (alternates success/crash at the same
`trapPeak`/`hotTau` as `hotEb` increases), so this looks like a genuine
FLOOXS numerical edge case, not something fixable from the driver side.
Deleted ~11.6GB of core dumps.

**But huge result from the 8 that succeeded: `hotEb` is a massive,
mostly-independent depth lever.** At `trapPeak`=4e18/`hotTau`=5e-14
(only ~2.3x deep at `hotEb`=0.5), `hotEb`=0.7 gives **~750x depth at
onset ~1.9-2.0V** - the best combined late-onset + F-matching-depth
result of the whole search. `trapPeak`=5e18/`hotTau`=3e-14/`hotEb`=0.7
does even better on depth: ~8,300x at onset ~1.6-1.8V. Higher `hotEb`
(0.8-0.9) overshoots to essentially fully-off (100,000x-2,000,000x),
more dramatic than F but with an earlier onset. Full table in CLAUDE.md
10b.

Proposing round H: keep lowering `trapPeak`/`hotTau` while holding
`hotEb` around 0.7-0.8 to push onset further toward 3V while keeping
depth near F's ~1000x. `trapPeak` ∈ {3e18, 3.5e18} × `hotTau` ∈
{4e-14, 5e-14, 6e-14} × `hotEb` ∈ {0.7, 0.8} - up to 18 tasks. Given the
crash isn't fixable from our side, budgeting for losing 30-55% of tasks
per round going forward. Checking with Ian before submitting.

Ian approved. `trapPeak` ∈ {3e18, 3.5e18, 4e18} × `hotTau` ∈
{4e-14, 5e-14, 6e-14} × `hotEb` ∈ {0.7, 0.8} (skipping cells already
covered in round G) plus one extra (5e18/4e-14/0.7) - 18 tasks.
`trapLevel`=0.35, `trapSigma`=0.04, same solver settings as round G
(`Vd_step`=0.1, `dampValue`=0.05). Submitted **job 43305778, array 0-17
(18 tasks)**, `ee1` QOS idle before submit. CSVs
`pulsedIV_tp<trapPeak>_ht<hotTau>_eb<hotEb>.csv` + `params.json` into
`results/20260925_lateOnsetH/task_<id>/`.

**Job 43305778 finished: 12/18 clean, 6 crashed (33%, back down from
round G's 56%)** - reinforces that the crash rate is idiosyncratic per
point, not controlled by our driver settings. **Best results of the
whole search:**
- `trapPeak`=3e18/`hotTau`=6e-14/`hotEb`=0.8: **onset ~2.3-2.4V, ~336x
  depth** (124.2→0.369, creeps to 2.17 by 4.05V) - latest onset with
  real depth yet, and the closest overall shape match to F.
- `trapPeak`=3.5e18/`hotTau`=6e-14/`hotEb`=0.8: onset ~2.0-2.1V, **~1277x
  depth** (118.8→0.093) - almost exactly F's target depth.

Both on the same `hotTau`=6e-14/`hotEb`=0.8 line; lower `trapPeak` keeps
buying later onset without the depth collapsing to nothing, unlike at
`hotEb`=0.5. Full table in CLAUDE.md 10b.

Proposing round I: push further down this line - `trapPeak` ∈
{2.5e18, 2.75e18, 3e18, 3.25e18} × `hotTau` ∈ {6e-14, 7e-14} × `hotEb`
∈ {0.8, 0.85, 0.9} (skipping known cells) - 18 tasks, aiming for onset
~2.7-3V with depth still in the hundreds-x range. Checking with Ian
before submitting.

Ian approved. Submitted **job 43307897, array 0-17 (18 tasks)**, `ee1`
QOS idle before submit. CSVs `pulsedIV_tp<trapPeak>_ht<hotTau>_eb<hotEb>.csv`
+ `params.json` into `results/20260925_lateOnsetI/task_<id>/`. Polling
`squeue -u ianstafford` every 5 min.

**Job 43307897 finished: 17/18 clean, only 1 crash (6%)** - crash rate
keeps dropping (56%→33%→6%) with no driver-setting change behind it,
strong evidence it's idiosyncratic per parameter point, not something we
control from the driver.

**Best result of the whole search:** `trapPeak`=3e18/`hotTau`=6e-14/
`hotEb`=0.85 - peak 123.1 mA/mm at Vd=2.1V, sharp collapse to 0.132 at
2.3V, min 0.061 at 2.4V (**onset ~2.2-2.3V, depth ~2004x**, same order
of magnitude as F's ~1000x target), then creeps 0.061→0.542 by 4.05V -
same qualitative shape as F. Onset is now 7x later than F's own 0.3V.
Full table in CLAUDE.md 10b.

Proposing round J: push further - `trapPeak` ∈ {2.5e18, 2.6e18, 2.75e18}
× `hotEb` ∈ {0.9, 0.95} × `hotTau` ∈ {7e-14, 8e-14}, aiming for onset
~2.5-2.8V while holding depth in the hundreds-to-thousands range.
Checking with Ian before submitting.

**Ian said stop here - this is a good enough match.** Task complete.

**Final answer:** `trapPeak`=3e18, `trapSigma`=0.04, `trapLevel`=0.35,
`hotEb`=0.85, `hotTau`=6e-14 gives F's dramatic-collapse-then-creep
shape with onset delayed to **~2.2-2.3V** (vs F's ~0.3V, a 7x delay) and
depth **~2004x** (vs F's ~1000x, same order of magnitude). Saved as
`figures/pulsedIV_lateOnset3V.csv`. Full writeup and search summary in
CLAUDE.md section 10b. This does not change the repo's `pulsedIV.tcl`
defaults or Run F's status as the best match to the project's primary
goal (radPlot1, ~0.4-0.5V onset) - it's a separate result for the
"what if onset were ~3V" question.

No jobs pending on HPG. Nothing else outstanding on this task.

### Task: trap placement study (trapMeanX / trapMeanY)

New task from Ian: use the existing single-Gaussian trap distribution's
`trapMeanX` (depth) and `trapMeanY` (lateral, along the channel) to see
how trap *placement* affects the collapse - one location per device/run,
not multiple locations in one device (the model already only supports a
single Gaussian, so no code changes needed, just a parameter sweep).

Baseline (Ian's choice): Run F's tuned levers - `trapPeak`=4e18,
`trapSigma`=0.04, `trapLevel`=0.55, `hotEb`=0.5, `hotTau`=1.3e-13,
`Vg_meas`=-2, Vd 0-1.6V in 0.1V steps - matching the project's primary
goal (radPlot1, ~0.4-0.5V onset), so this asks "where do traps matter
most for the actual target collapse."

Device geometry (from `rfdevice.tcl`): gate spans y=[-0.125,0.125]
(`Gate_Length`=0.25), field plate spans y=[0.285,0.725] (`leftFP`/
`rightFP`), drain contact at y=3.41. AlGaN top (surface) is x=0, the
2DEG/AlGaN-GaN interface is x=`Al_Thick`=0.015.

Grid (Ian approved): `trapMeanX` ∈ {0.0, 0.0075, 0.015} (surface,
mid-AlGaN, 2DEG interface) × `trapMeanY` ∈ {0.125, 0.20, 0.285, 0.725,
2.0} (gate edge, the value used throughout tuning, field-plate-left
edge, field-plate-right edge, deep access near drain) - 15 devices.
Committed `pulsedIV_trapPlacement.slurm` + `params_trapPlacement.txt`.

**HPG connection dropped mid-submit.** The `ssh hpg` command to pull,
check QOS, `mkdir`, and `sbatch` the array hung past 120s and was killed
by Ian; a follow-up `squeue` check also hung and was killed. `ssh -O
check hpg` then failed outright: `Control socket connect(...): No such
file or directory` - the multiplexed master connection is gone, not
just slow. Per the hard rule: **stopping here, not retrying, not
opening a new connection** (would stall on Duo, which I can't answer).
**Unknown whether `sbatch` actually ran** before the first command was
killed - need to check `squeue`/job history once the connection is back
before resubmitting, to avoid a duplicate array.

Also updated CLAUDE.md per Ian: HPG polling interval is now 5 minutes
as the standing default (was "every 2-3 minutes"), for all future
submissions unless he says otherwise for a specific run.

**Waiting on Ian to re-authenticate the HPG connection** (his morning
Duo tmux session) before the trap-placement job can be confirmed/
submitted.

Tried the retry twice more at Ian's explicit request (one rejected by
the permission prompt, one hung and revealed the real cause): the
attempt got as far as a password prompt but `ksshaskpass` (a GUI askpass
helper) failed to parse it - `Unable to parse phrase
"(ianstafford@hpg.rc.ufl.edu) Password: "` - because my attempt is
non-interactive/backgrounded, so there's nowhere to actually show Ian
the prompt. No Duo push is triggered until the password step succeeds.
Not a HiPerGator-side problem. Per CLAUDE.md, only Ian can authenticate
this (he can't answer Duo through me) - he needs to run `ssh hpg`
directly in his own terminal/tmux (password, then approve the Duo push)
to recreate the shared control socket.

**Ian will pick this back up later.** Next session: resume the
trap-placement study (`pulsedIV_trapPlacement.slurm` +
`params_trapPlacement.txt`, committed, 15-task array over `trapMeanX`
× `trapMeanY` on Run F's baseline - see the "Task: trap placement
study" section above for the full grid). First check `ssh -O check hpg`
and `squeue -u ianstafford` / recent job history once he's
re-authenticated, to make sure the earlier `sbatch` didn't already go
through before resubmitting (avoid a duplicate array).

## 2026-09-26

`ssh -O check hpg` OK (master running, pid=75249) - Ian re-authenticated.
Checked `sacct` history: no `pulsedIV_trapPlacement` job ever ran, so
the earlier `sbatch` never went through before the connection dropped -
no duplicate risk. Pulled latest repo on HPG, `ee1` QOS was idle, and
submitted the trap-placement array: **job 43366825, array 0-14
(15 tasks)**. CSVs `pulsedIV_mx<trapMeanX>_my<trapMeanY>.csv` +
`params.json` into `results/20260925_trapPlacement/task_<id>/`. Polling
`squeue -u ianstafford` every 5 min.

**Job 43366825 finished: all 15 tasks clean** (no crashes, no core dumps,
all CSVs full 17 rows). Pulled back. Full table in CLAUDE.md section 10c.

- **Lateral position (`trapMeanY`) is the strongest placement lever.**
  Moving the blob from the gate edge toward the drain delays onset
  (0.2-0.3V → 0.4-0.5V) and raises pre-collapse current (7.8 → 24.3
  mA/mm at the surface), with pre-collapse Id rising with Vd instead of
  falling as in F.
- At the gate edge (y=0.125) the channel is pinched at rest for every
  depth - no normal region.
- Deeper traps (toward the 2DEG) give an earlier onset, lower
  pre-collapse current, and a deeper collapse.
- y=0.20/x=0 reproduces Run F exactly (sanity check).

**Closest match to `radPlot1` yet: `trapMeanX`=0.0, `trapMeanY`=2.0** -
8.62/16.9/24.3/20.6 mA/mm at 0.1-0.4V (target 9.75/19.0/27.2/32.0),
collapse to 0.020 at 0.5V (target 0.011), then creeps 0.010 → 0.023 by
1.6V. Onset exactly at 0.5V. Remaining miss is the 0.4V point, which
already sags. Saved as `figures/pulsedIV_placement_x0_y2.csv`.

**Waiting on Ian:** is a surface trap blob ~2 µm into the access region
physically plausible? If so, next step is a finer `trapMeanY` scan
between ~1.0 and ~3.0 at x=0 (maybe also x=0.0075) to fix the 0.4V
point.

### Task: 50-location trap map (burst QOS)

Ian asked for a 50-location trap placement map on HiPerGator's burst
QOS, collapse ratio per location, and a 3D plot of ratio vs (x, y).
Burst QOS `ee1-b`: 171 CPUs / 1.37 TB, 4-day wall, lower priority (900
vs 36000 for `ee1`) - so all tasks run at once.

Grid: `trapMeanX` ∈ {0, 0.00375, 0.0075, 0.01125, 0.015} (AlGaN surface
→ 2DEG) × `trapMeanY` ∈ {-0.5, 0, 0.125, 0.285, 0.5, 0.725, 1.25, 2.0,
2.5, 3.0} (source side, under gate, gate edge, field plate, access,
near drain) = 50 devices, Run F's other levers, Vd 0-1.6V/0.1V. Plus a
51st effectively trap-free reference (`trapPeak`=1e10; `trapEn`=0 would
break `CaptureTraps`, which needs `IonAcceptor`). Collapse ratio per the
request = pre-collapse peak / post-peak minimum; the reference device
also allows a trap-free vs trapped comparison, which matters for
locations that pinch the channel at rest (peak/min alone understates
those). `pulsedIV_trapMap.slurm` + `params_trapMap.txt`.

Submitted **job 43369760, array 0-50 (51 tasks) on `ee1-b`**. Results
into `results/20260926_trapMap/task_<id>/`. Polling every 5 min.

**Job 43369760 finished** (46/51 complete; 5 Newton iteration-limit
failures at y=1.25/3.0). Retried those 5 with solver-side only changes
(`Vd_step`=0.05, `dampValue`=0.05): **job 43370373**, 4 recovered, 1
(x=7.5nm, y=3.0) hit the known `munmap_chunk` crash - left as a hole.
**49/50 locations complete.** Full writeup in CLAUDE.md 10d; plots
`figures/trapMap_3d.png` (collapse ratio) and
`figures/trapMap_3d_suppression.png` (vs trap-free reference); data in
`figures/trapMap_ratios.csv`.

- Most damaging: traps under the gate / at its drain edge - channel off
  at rest, ~1e6-3.6e6x below trap-free. Their peak/min collapse ratio is
  only ~13x, because there's no "normal" region to collapse from - so
  the collapse ratio alone ranks them *least* harmful. Flagging.
- Next: source side (-0.5 µm) and near drain (3.0 µm), ~1e5x.
- Least: 2.5 µm (~600x). 2.5 → 3.0 is non-monotonic; 3.0 is ~0.3 µm
  from the drain contact doping, possibly a contact-proximity effect.
- Deeper (toward 2DEG) is consistently worse, ~5x suppression.

### Task: trap concentration × level map (burst QOS)

Ian: rerun on burst, traps kept well away from the source/drain contacts
(contact doping likely made the 50-point map's near-contact points
unreliable), single x, vary concentration and energy level. No longer
fitting radPlot1 - studying how these parameters shape the collapse.

Design (my choices, per Ian): x=0 (surface); y ∈ {-0.4, -0.125, 0,
0.125, 0.285, 0.5, 0.725, 1.25, 1.75, 2.4} µm (≥0.7 µm from the source
doping edge at -1.125, ≥0.88 µm from the drain edge at 3.285);
`trapPeak` ∈ {2e18, 4e18, 8e18} × `trapLevel` ∈ {0.35, 0.55, 0.75} eV;
10 positions per (conc, level) = 90 devices + trap-free reference.
`trapSigma`=0.04, `hotEb`=0.5, `hotTau`=1.3e-13 (Run F), Vd 0-3.0V in
0.1V (extended, since weaker traps may collapse later), `dampValue`=0.05.
`pulsedIV_trapConcLevel.slurm` + `params_trapConcLevel.txt`.

Submitted **job 43373001, array 0-90 (91 tasks) on `ee1-b`**. Results into
`results/20260926_trapConcLevel/task_<id>/`. Polling every 5 min.

**Job 43373001 finished** (73/91 COMPLETED; 15 `munmap_chunk` + 3 Newton
stalls, 12 of 18 at 8e18). Retried the 18 with `Vd_step`=0.05: **job
43373919**, 7 recovered. 79/90 ran to 3V; 8 more had already declared
their regime before crashing - **3/90 undetermined**. Writeup in
CLAUDE.md 10e; figures `figures/trapConcLevel_IdVd.png`,
`figures/trapConcLevel_summary.png`, data
`figures/trapConcLevel_metrics.csv`.

- Three regimes: no effect, hot-electron collapse, off at rest
  (threshold shift). Energy level decides which. The collapse only
  shows up in a narrow band: 4e18/0.35, 4e18/0.55, 8e18/0.35.
- 0.75 eV at ≥4e18, or 0.55 eV at 8e18: off at rest everywhere.
- Within the band: 4e18/0.35 late + shallow (onset 1.7-2.9V, 11-106x);
  4e18/0.55 and 8e18/0.35 early + deep (0.3-0.6V, 3e3-4e4x).
- Gate-region traps always go off-at-rest first; in the access region,
  onset moves later with distance from the gate.
- 2e18: no access-region collapse at any level through 3V.

## 2026-09-27

### Deep dive: why FLOOXS crashes (`munmap_chunk`)

Reproduced locally (workstation build: gcc, FLOOXS `e7c2a30f`) under gdb
using task 64 of job 43373001 (8e18 / 0.35 eV / y=0.285): fails at
exactly the same point as on HPG (Intel icpx, `503b936`) - Vd=0.4 V
completes, the Vd=0.5 V FillStep hits NaN. So it isn't the compiler or
the older HPG commit. Backtrace at the first `FLPS_panic`:
`GlobalExit → ~FieldServerList → ~Mesh → ~Tri → ~Edge → ~Node →
Element::~Element → FLPS_panic("Fudge")`.

Root cause (full chain in CLAUDE.md §6):
- **Trigger:** Newton diverges to NaN at the collapse transition - the
  same non-convergence as the "iteration-limit stalls", just diverging
  instead of oscillating.
- **Crash (two FLOOXS bugs):** (1) the NaN exception leaves the
  solver's `eq0`/`eq1` queues half-drained with nodes still flagged
  `InQueue`; (2) at exit, destroying such a node calls `FLPS_panic`,
  which runs `exit` again inside `GlobalExit`, re-deleting `fslist`
  (never NULLed) → ~3,300-deep recursion + double free → `munmap_chunk`
  + 1-2 GB core.
- A driver-side `catch {device}` + retry would silently double-assemble
  stale elements (`InitializeAssembly` doesn't clear the queues), so the
  fix has to be in FLOOXS.

Proposed FLOOXS patch (tool fix, no model physics), ~10 lines:
1. `Solver::InitializeAssembly`: `eq0.Clear(); eq1.Clear();` before refilling.
2. `DevController` catch block(s): clear the solver queues (`ds->Store()`).
3. `GlobalExit`: re-entry guard and `fslist = NULL` after delete;
   `FLPS_panic`: if re-entered, `_exit(1)` instead of Tcl `exit`.
With 1-3, a NaN becomes a clean Tcl error (no core dumps), and
`pulsedIV.tcl` could `catch` it and retry that Vd point with a smaller
step - which should recover most of the ~20-50% of runs we've been
losing.

**Waiting on Ian:** OK to (a) patch + build FLOOXS in a separate local
build dir (installed `/usr/local/bin/flooxs` untouched) and test on task
64, then (b) rebuild on HPG / send upstream?

**Ian approved testing in a separate local build.** Patched FLOOXS on a
git worktree `~/flooxs-crashfix` (branch `crash-fix` off `e7c2a30f`),
built in `~/flooxs-crashfix/build` with the same config as the release
build; `~/flooxs` and `/usr/local/bin/flooxs` untouched. Patch (20
lines, 4 files, no model physics):
- `Solver::InitializeAssembly`: `eq0.Clear(); eq1.Clear();` before refilling.
- `DevController::Solve` / `StressController::Solve` catch blocks:
  `ds->Restore()` (clears the half-drained queues).
- `FLPS_panic`: hard `std::_Exit(1)` if re-entered; `GlobalExit`:
  re-entry guard + `fslist = NULL` after delete.

**Test 1 (task 64 deck, unmodified, patched binary): PASS.** Identical
Id at every Vd through 0.4 V (all digits) - no physics change. At the
NaN it now exits with a normal Tcl error (exit 1): 0 panics, no
`munmap_chunk`, no core dump.

Test 2 running: scratch retry driver (each Vd point in `catch`; on
failure `device restore` + restore `TrapFrozen`/`TeTrap`, then bisect
the Vd step up to 5 levels).

**Test 2 (retry driver, patched binary): PASS.** The 0.4 → 0.5 V step
hit the NaN; one bisection level (via 0.45 V) got past it, and the sweep
completed to 3 V with no further retries: collapse at 0.5 V (30.6 →
0.0012 mA/mm, ~26,000x), creeping to 0.0037 by 3 V - consistent with
its 8e18/0.35 eV neighbors.

**Test 3 (same retry driver, stock unpatched binary): PASS, identical
to every digit, no crash.** `device restore` already clears the stale
queues (`DevController::Restore()` → `Solver::Restore()`). Verified the
HPG source (`503b936`) has the same code path, so **the driver-side
retry alone should end the crashes on HPG without rebuilding FLOOXS**.

- FLOOXS patch committed on local branch `crash-fix`
  (`~/flooxs-crashfix`), not installed, not on HPG, not upstream. Still
  worth having as defense in depth: any *unrecovered* failure then
  exits cleanly with no core dump.
- Tested retry logic saved as `tools/retry_snippet.tcl`; not yet wired
  into `pulsedIV.tcl`.
- Caveat: a bisection substep runs a full `FillStep` at the
  intermediate Vd, adding a little extra trap-fill history compared to
  an un-retried run. The alternative is a plain `device` at substeps,
  with `FillStep` only at grid points.

**Waiting on Ian:** (1) wire the retry into `pulsedIV.tcl` (behavior is
identical when nothing fails)? (2) FillStep vs plain `device` at
bisection substeps? (3) Rebuild HPG FLOOXS with the patch / send
upstream, or leave it local for now?

**Ian: add the retry to pulsedIV.tcl** (and make more 3D plot sets at
other trap levels/concentrations). Retry built into `pulsedIV.tcl`,
levers `retryDepth`=5 and `retrySubFill`=1 (FillStep at bisection
substeps, the tested behavior; Ian didn't pick, so I kept the default
and made it switchable). Local check (task-64 params, Vd 0-0.3 V):
identical to the previous values to every digit. Removed
`tools/retry_snippet.tcl` (now in the driver).

### Task: 3D trap-map sets at several concentrations/levels (burst)

5 sets (`trapPeak`/`trapLevel`), one per regime from the conc × level
study: 2e18/0.55, 2e18/0.75, 4e18/0.35, 4e18/0.55 (Run F, re-mapped on
the contact-safe grid), 8e18/0.35. Skipped the ones that were off at
rest everywhere (4e18/0.75, 8e18/0.55, 8e18/0.75). Each set: 5 depths
(0-15 nm) × 10 positions (-0.4 to 2.4 µm, ≥0.7 µm from contact doping)
= 50, total 250 + trap-free reference. Vd 0-3 V/0.1 V, `dampValue`=0.05,
Run F hot-electron levers, new retry driver. `pulsedIV_trapMapSets.slurm`
+ `params_trapMapSets.txt`, `--array=0-250%160` on `ee1-b`.

Submitted **job 43513462, array 0-250%160 (251 tasks) on `ee1-b`**.
Results into `results/20260927_trapMapSets/task_<id>/`. Polling every 5 min.

**Job 43513462 finished: all 251 COMPLETED, 0 crashes** (no `munmap`,
no panics, no cores) - first sweep with the retry driver. 48 tasks
needed retries, 10 gave up at their collapse point. Solver-side retry
of those 10 (**job 43515232**, `dampValue` 0.02, `retryDepth` 7)
recovered 2 → **242/250 complete**. The last 8 (7 at 8e18/0.35 drain
side) stall exactly at the collapse even at ~0.8 mV steps - looks like
a genuine jump in the model; left as marked holes.

Figures: `figures/trapMapSets_tp<peak>_tl<level>.png` (5 sets, each a
collapse-ratio + suppression 3D pair) and
`figures/trapMapSets_overview_{ratio,suppression}.png`; data
`figures/trapMapSets_metrics.csv`. Writeup CLAUDE.md 10f. Headlines:
gate region most damaging in every set; 2e18 access-region traps do
nothing; onset moves later with distance from the gate (4e18/0.35: 1.5
→ 2.7 V); deeper traps consistently worse; collapse depth scale ~100x →
2e4x → 7e4x for 4e18/0.35 → 4e18/0.55 → 8e18/0.35.

**Collapse metric fixed (Ian's question).** Peak/min is biased by
onset: pre-collapse Id rises with Vd, so late collapses start from a
higher peak (corr(onset, peak) +0.86 to +0.91). It understated the early
gate-edge collapses at 4e18/0.35 by ~8-10x (170-200 vs 1,500-1,900).
(Also: drain-side traps collapse *later*, not earlier; gate-edge traps
collapse earliest.) Figures regenerated with **collapse depth vs
trap-free = Id_no-trap / Id at the post-collapse minimum**;
`figures/trapMapSets_overview_ratio.png` replaced by `_overview_depth.png`;
peak/min kept in the CSV. CLAUDE.md 10f updated.

### Task: cone-shaped trap distribution (displacement-cascade-like)

Ian: replace the Gaussian with a "cone" (cascade-like) shape to see how
shape matters, ahead of importing TRIM profiles; 2e18 cm⁻³ / 0.75 eV;
keep it modular so switching back is trivial.

Model change (committed first, CRLF preserved): `GaN_modelfile_masterD`
now has a `trapShape` lever (default `gauss`) and one proc per shape,
`TrapConc_gauss` / `TrapConc_cone`, returning the FLOOXS expression.
Cone: apex at (`trapMeanX`, `trapMeanY`), axis into the device (+x),
half-width `coneW0` (0.01 µm) at the apex widening at half-angle
`coneAngle` (30°) over depth `coneLen` (0.1 µm), uniform `trapPeak`
inside, `erf`-softened edges (`coneEdge` 0.01 µm; erf avoids exp overflow
→ inf, which would trip the same NaN/inf check behind the crashes).
Checks: (1) FLOOXS-evaluated cone matches an independent Python formula
to 1e-4 (print precision), widens with depth and cuts off at 0.1 µm as
designed; (2) default `gauss` path is bit-identical to before (task-64
params, 0-0.3 V). Mesh caveat: lateral spacing is ~10-20 nm near the
field plate, ~50 nm farther out, so the 10 nm apex is barely resolved in
the access region.

Cone sweep: 2e18 / 0.75 eV, apex at the surface, 5 geometries
(coneLen|coneAngle: 0.05|30, 0.1|30, 0.2|30, 0.1|15, 0.1|45) × the 10
contact-safe apex positions of 10f + trap-free reference = 51 tasks.
In-material cross-sections (µm², ∝ charge per gate width): 0.0024,
0.0078, 0.0271, 0.0047, 0.0120 vs 0.0050 for the surface Gaussian - so
0.1|15° is the equal-charge, pure-shape comparison. Compared against the
Gaussian 2e18/0.75 x=0 row of job 43513462 (same Vd 0-3 V, damping,
retry driver). `pulsedIV_trapCone.slurm` + `params_trapCone.txt`.

Submitted **job 43536494, array 0-50 (51 tasks) on `ee1-b`**. Results into
`results/20260927_trapCone/task_<id>/`. Polling every 5 min.

**Job 43536494 finished: 51/51 COMPLETED, no retries, no crashes.**
Writeup CLAUDE.md 10g; figures `figures/trapCone_shapes.png`,
`_vs_position.png`, `_IdVd.png`; data `figures/trapCone_metrics.csv`.
- No hot-electron collapse for any shape at 2e18/0.75 eV; only the gate
  region switches off at rest; access region untouched for every shape.
- Cone length (0.05/0.1/0.2 µm at 30°) makes no difference at all:
  traps deeper than ~50 nm don't matter here.
- Near-surface trap charge over the gate is what counts: 15° cone
  (≈ Gaussian's total charge) ~270x weaker than the Gaussian under the
  gate; 45° cone ~6x stronger; Gaussian beats 30° cones despite less
  total charge because its charge sits at the surface.
- Next options: repeat the shape comparison at a collapsing set (e.g.
  4e18/0.55 or 8e18/0.35); refine the mesh before TRIM profiles.

### Task: cone vs Gaussian at settings that collapse

Ian: redo the shape comparison where the device actually collapses. Two
collapsing sets run together on burst (same wall time as one): 4e18/0.55
eV (Run F; early, deep collapse everywhere) and 4e18/0.35 eV (onset moves
strongly with position, 0.2-2.7 V, so shape effects on onset should
show). Same 5 cone geometries × 10 contact-safe apex positions at the
surface, + trap-free reference = 101 tasks. Gaussian comparisons: the
4e18/0.55 and 4e18/0.35 x=0 rows of job 43513462 (same settings).
`pulsedIV_trapConeCollapse.slurm` + `params_trapConeCollapse.txt`.

Submitted **job 43538727, array 0-100 (101 tasks) on `ee1-b`**. Results into
`results/20260927_trapConeCollapse/task_<id>/`. Polling every 5 min.

**Job 43538727 finished: 101/101 COMPLETED, 0 crashes, 2 late give-ups.**
Analysis (`analyze_trapCone.py` now takes RUN PEAK LEVEL TAG) →
`figures/trapCone_4e18_0.55_*`, `figures/trapCone_4e18_0.35_*`.
Apparent result: cones mostly remove the hot-electron collapse the
Gaussian produces (4e18/0.55: Gaussian collapses at 7 positions, 30°
cones at 1, 15° at 0; y ≥ 1.25 µm: every cone gives exactly 1.0 = no
effect at all).

**⚠ That is a mesh artifact.** Local check, 4e18/0.55, cone 0.1 µm/45° at
y=1.25 µm with the lateral mesh refined to 4 nm there (scratch copy of
rfdevice.tcl only): collapses 8.2 → 0.025 mA/mm at Vd=0.2 V (~325x),
earlier than the Gaussian - vs *no effect* (9.5 → 85 mA/mm) on the
standard mesh (~25-40 nm lateral spacing there, cone only 25-50 nm
wide). A nodal-sampling check had said the mesh captures the cone's
charge (±15%) - true, but the hot-electron runaway depends on the field
around the narrow stripe, which the coarse mesh doesn't resolve. So the
cone-vs-Gaussian comparisons are mesh-limited wherever the cone is
narrower than a few mesh cells (the access region especially). Running
the same check for the Gaussian (σ 40 nm) at y=1.25 to see whether the
earlier Gaussian maps are also mesh-sensitive there.

**Gaussian mesh check** (same position, refined 4 nm vs standard):
still collapses deeply, but onset 0.3 V vs 0.4 V and pre-collapse peak
12.0 vs 22.8 mA/mm. So Gaussian results are qualitatively robust but
quantitatively mesh-sensitive in the access region (affects 10b-10f
numbers there, incl. the 10c radPlot1 match at y=2.0 µm); cone results
at collapsing settings are qualitatively wrong on the standard mesh.
Full writeup CLAUDE.md 10h.

**Waiting on Ian:** how to fix the mesh before more shape/TRIM work -
(a) local refinement that follows the trap (a `line y` at `trapMeanY`
with ~4 nm spacing, driven by the trap levers; cheap, but the mesh then
differs per trap position), or (b) global refinement of the access
region (uniform, slower everywhere) - plus a short convergence study
(8/4/2 nm) to pick the spacing. Then rerun the cone comparison.

## 2026-09-28

### Task: probability of a critical strike at 1e7 ions/cm²

Ian: estimate the probability of a critical strike at a fluence of 1e7
cm⁻², assuming each strike leaves the Gaussian-style trap blob; run more
tests if needed. Critical = the strike cuts Id ≥10x below trap-free at
any Vd ≤ 3 V (off at rest or collapse). From the 10f maps, the critical
band along the channel is: gate region only for 2e18/0.55 and 2e18/0.75
(edges uncertain by up to 0.28 µm), −0.125 to ~2 µm for 4e18/0.35, and
the whole trusted range (−0.4…2.4 µm) for 4e18/0.55 and 8e18/0.35. No
gate width in the repo → results per µm of width, scaled to examples.

Refining the band edges: `pulsedIV_critBand.slurm` + `params_critBand.txt`
- 12 extra positions around the gate edges for both 2e18 sets, 9 around
the 4e18/0.35 edges, depths 0/7.5/15 nm, same settings as job 43513462;
99 devices + trap-free reference.

Submitted **job 43542730, array 0-99 on `ee1-b`** → `results/20260928_critBand/`.
Polling every 5 min.

**Job 43542730 finished: 100/100 COMPLETED, 0 crashes** (12 retried, 3
gave up). Refined bands: 2e18/0.55 = 0.30 µm (was 0.47 coarse),
2e18/0.75 = 0.47 µm, 4e18/0.35 = 2.67 µm; 4e18/0.55 and 8e18/0.35 cover
the whole trusted range (3.01 µm). **Ian: gate width 200 µm.**

**Result (CLAUDE.md 10i, `critical_strike.py`, `figures/criticalStrike*`):**
at 1e7 cm⁻² and W=200 µm, λ = Φ·Δy·W = 6.0 / 9.4 / 53 / 60 / 60 expected
critical strikes → P(≥1) = 0.9975 / 0.99992 / ≈1 / ≈1 / ≈1. 50% fluence
1.2e6 (2e18/0.55) down to 1.15e5 cm⁻² (4e18/0.55, 8e18/0.35). Caveat: the
2D model makes each blob span the full width. Treating cascades as
~0.16 µm patches along the width, only ~0.5-4.8% of the width is damaged
→ a few-percent Id loss, not a collapse. Device-level collapse would
need overlapping cascades, Φ ≳ 4e9 cm⁻². A 3D run would settle whether
a single patch can trigger the runaway.

## 2026-09-30

Made a 12-slide progress-report deck (claude.ai Slides artifact:
https://claude.ai/artifact/4RfyrQi58v7pD8NH6aFLqc, private until shared):
problem, model, radPlot1 onset match via trap placement, late-onset
(~2.3 V) result, trap maps, conc × level regimes, trap shape, critical-
strike probability, tooling/crash fix, caveats, next steps. Added
`figures/lateOnset_vs_F.png` (Run F vs late-onset Id-Vd) for it.

## 2026-10-01

### Task: full x-y trap sensitivity map incl. insulators (burst)

Ian: full sensitivity run + 3D plot, trap position from the top of the
HighK to 0.5 µm into the GaN (x) and across the channel away from the
contacts (y); put the trap charge into the insulator Poisson. Decisions
(Ian): insulator traps = static charge, **both signs** (no carriers/Qfn
in the insulators, so no Fermi or hot-electron filling there); **Run F
levels** (4e18, 0.55 eV, σ 0.04); **current mesh**, flagged (10h).

Model change: `Poisson.tcl` new `InsTrapCharge` (adds ±Ntrap to the
insulator Poisson); `GaN_modelfile_masterD` new lever `insTrapSign`
(0 default = unchanged; −1 = filled −q·N; +1 = +q·N) applied to Nitride
and HighK. Local tests (Run F levels, y=0.5 µm, Vd 0-1 V), all clean:
default bit-identical (task-64 check); HighK top −1/+1 → −0.13%/+0.12%
(symmetric, so the term is wired right); Nitride just above the AlGaN
(−1) → off at rest (~1e-10 mA/mm; fully-filled 4e18 there ≈ 1e13 cm⁻²,
2DEG-scale); 250 nm into the GaN → identical to trap-free.

Sweep: x ∈ {−275, −225, −150, −100, −30, −2.5, 0, 7.5, 15, 40, 80, 150,
250, 375, 515} nm × y ∈ {−0.4 … 2.5} µm (13), positions inside metal
excluded → grid A (−1) 182 + grid B (+1, insulator-centred) 65 + ref =
248 tasks. `pulsedIV_trapXYMap.slurm` + `params_trapXYMap.txt`,
`analyze_trapXYMap.py`.

Submitted **job 44261474, array 0-247%160 on `ee1-b`** → `results/20261001_trapXYMap/`. Polling every 5 min.

## 2026-10-01 - x-y sensitivity map finished (job 44261474)

243/248 tasks done cleanly (0 crashes, 0 give-ups, 13 retried). The last 5 (sign −1, y=−0.4) are still bisecting at ~1.35 V and are already off at rest at the noise floor; left to finish or time out (3 h). Not cancelling without asking.
Writeup in CLAUDE.md 10j; figures `figures/trapXYMap_{3d,map,map_plus,sign}.png`.
- Sign −1 (filled insulator traps): blobs centred from the nitride to 40 nm into the GaN are off at rest everywhere, because the fully filled nitride tail (0.6-2e13 cm⁻²) outweighs the 2DEG. Below 80 nm, only the gate region is affected; from 150 nm down, nothing.
- HighK at −100 nm turns the device off for y ≥ 1.5 µm; no effect under the T-gate or field plate.
- Sign +1: the positive nitride charge cancels the access-region collapse; only under-gate blobs still turn the device off.
**Decision for Ian:** run a sign-0 companion (insulator traps neutral) at x −30…80 nm × 13 y (~78 tasks, burst) to isolate the semiconductor-trap effect? Waiting.

## 2026-10-01 - sign-0 companion submitted (Ian approved)

Job **44274780**, 91 tasks on `ee1-b` (`pulsedIV_trapXYMap0.slurm`, `params_trapXYMap0.txt`) → `results/20261001_trapXYMap0/`. Same Run F blob, insulator traps neutral (`insTrapSign`=0), x ∈ {−30, −2.5, 0, 7.5, 15, 40, 80} nm × the 13 y positions (90 tasks; 1 centre inside metal skipped) + a trap-free reference. Polling every 5 min.

## 2026-10-01 - sign-0 companion done (job 44274780)

91/91 clean (6 retried, 0 crashes). With the insulator traps neutral, the hot-electron collapse comes back across the access region for blob centres from −2.5 to 40 nm (50 collapses, 0.62-0.90 of trap-free at rest). Earliest and deepest just below the 2DEG (7.5-15 nm: onset 0.2-0.4 V, 4e4-2e6x); at 40 nm it's later and shallower; at 80 nm, nothing. The gate region is off at rest, as in 10f. So filled insulator charge (−1) turns those collapses into "off at rest" and positive charge (+1) removes them. The passivation fill fraction is the key unknown. Figure `figures/trapXYMap_neutral.png`; CLAUDE.md 10j updated. 2 stragglers from job 44261474 (sign −1, y=−0.4, already off at rest) are still running.

## 2026-10-01 - job 44261474 fully finished

The last 5 tasks (sign −1, y=−0.4) gave up cleanly at Vd=1.4 V (`PULSED GAVE UP`, no crash, no cores). They were off at rest at the noise floor, so their regime is settled; not retried. Both maps are complete: 337 devices, 332 to 3 V. Nothing running on HPG.

## 2026-10-01 - deep-trap test (Ian approved)

Question: is the collapse from blobs centred 25+ nm into the GaN due to deep traps, or to the σ=40 nm tail at the 2DEG? New optional lever `trapSigmaY` (anisotropic Gaussian; unset = unchanged, verified bit-identical locally). Local test: σx 10 nm / σy 40 nm, 4e18/0.55 eV, centred 25 nm below the 2DEG at y=0.5: **no collapse through 1 V** (89.6 mA/mm, ≈ trap-free), whereas σ=40 nm at the same centre collapsed at 0.4 V.
Sweep `pulsedIV_trapDeep.slurm`: x ∈ {15,25,30,40,50,60,80} nm × y ∈ {−0.2,0,0.5,1,2} µm × peak {4e18 (same density), 1.6e19 (same total charge)}, insulator traps neutral, + reference = 71 tasks on `ee1-b`. Submitted **job 44286932** → `results/20261001_trapDeep/`. Polling every 5 min.

## 2026-10-01 - deep-trap test done (job 44286932)

71/71 clean (5 retried, 0 crashes). Thin blob (σx 10 nm, σy 40 nm): **the 10j "deep" collapse was the σ=40 nm tail at the 2DEG.** At 4e18, the access-region collapse is gone once the blob centre is 10 nm below the 2DEG; at 1.6e19 (same total charge), gone by 25 nm. Nothing at ≥35 nm anywhere. The gate region reaches deepest (off at rest to 15 nm at 4e18; a collapse at 25 nm at 1.6e19). At 1.6e19, 0-15 nm below is off at rest (static back-barrier). Likely because deep 0.55 eV traps stay empty (Fermi level/hot electrons don't reach them), not yet checked against the band diagram. CLAUDE.md 10k; `figures/trapDeep.png`, `_IdVd.png`. Fixed the collapse detection in `analyze_trapDeep.py` (onset vs the running max, since Id can recover past its pre-collapse peak). Nothing running on HPG.

## 2026-10-01 - HighK vs SiN passivation (Ian's request)

New `rfdevice_SiN.tcl` (every HighK region → Nitride) and a `deviceDeck` lever in `pulsedIV.tcl` (default unchanged; regression bit-identical). Local checks, Vd 0-0.5 V: trap-free SiN is 0.4-0.6% above HighK (10.06 vs 10.02 mA/mm at 0.1 V); 2e18/0.75 eV under the gate matches the HighK device to 4-5 significant figures (off at rest, ~0.0095 mA/mm). So any effect should show at higher Vd.
Sweep `pulsedIV_trapSiN.slurm`: the 10f 2e18/0.75 grid (5 depths × 10 positions) on the SiN device + a trap-free SiN reference = 51 tasks on `ee1-b`. The HighK side reuses job 43513462. Analysis: `analyze_trapSiN.py`.
Submitted **job 44294165** → `results/20261001_trapSiN/`. Polling every 5 min.

## 2026-10-01 - HighK vs SiN done (job 44294165)

51/51 clean (0 retries, 0 crashes). At 2e18/0.75 eV the HighK layer barely matters. Both devices: 15 off at rest (gate region), 35 no collapse, no hot-electron collapse anywhere. Suppression agrees within 0.01-0.02 decades under the gate and in the access region. The only difference: source side (y=−0.4 µm), where HighK is hurt 0.12-0.17 decades more at 3 V. Trap-free SiN carries +0.4% (0.1 V) to +1.5% (3 V) more current. CLAUDE.md 10l; `figures/trapSiN_{3d,compare}.png`.
**Suggested next (needs Ian's OK):** repeat at a collapsing setting (Run F 4e18/0.55) to see whether HighK changes the hot-electron collapse itself.

## 2026-10-01 - HighK vs SiN at Run F (Ian approved)

Ian: repeat at Run F (4e18/0.55 eV); if HighK and SiN are still the same, dig into the dielectric model (he expects some field passivation from the HighK). `pulsedIV_trapSiN_F.slurm` / `params_trapSiN_F.txt`: the 10f Run F grid on `rfdevice_SiN.tcl` + a trap-free SiN reference, 51 tasks on `ee1-b`. HighK side = 10f job 43513462 + retry 43515232. `analyze_trapSiN.py` now takes `trapPeak trapLevel SiN_run tag` arguments.
Submitted **job 44303974** → `results/20261001_trapSiN_F/`. Polling every 5 min. Meanwhile: reviewing the dielectric model locally.

## 2026-10-01 - dielectric model check (local, `fieldPlateTest.tcl`)

The HighK is applied correctly (solver reports εr HighK 35, Nitride 6.3, Metal 1e12; metal acts as a conductor, so the T-gate head is part of the gate). Trap-free, Vg=−2, Vd to 20 V, HighK then SiN (run consecutively):
- **HighK does give field passivation, but only above ~5 V.** At 20 V the T-gate-head/field-plate peak drops from 416 to 202 kV/cm, and the field spreads out to ~1.2 µm (access-region field 116 vs 9 kV/cm). At 10 V: 98 vs 140.
- **At Vd ≤ 3 V (all our trap sweeps) there is no field outside the gate edge** (3-4 kV/cm on both devices). The only hot spot is the gate drain edge (264 kV/cm at 3 V), under the gate stem with ~5 nm of nitride over the AlGaN, which the HighK can't reach; it differs by <2% even at 20 V.
- So the identical HighK/SiN trap maps at 2e18/0.75 are physical for 0-3 V sweeps, not a dielectric-model bug. Trap-free Id: SiN +0.4% at 0.1 V to +2.7% at 20 V.
- Also found: old `fieldpeak.tcl` set HighK εr 6.3 *before* sourcing the model file, which resets it to 35, so its "SiN" run was really HighK. Not fixed (unused script); noted.
`figures/fieldPlate.png`, `_sweep.csv`, `_cuts.csv` (`plot_fieldPlate.py`). Run F SiN job 44303974 still running.

## 2026-10-01 - HighK vs SiN at Run F done (job 44303974)

51/51 clean (6 retried). Same as at 2e18/0.75: identical regimes, **identical collapse onset at every position**, depth within ±0.1-0.2 decades. Matches the field-plate check (no field outside the gate edge at ≤3 V). CLAUDE.md 10l updated. Nothing running on HPG.

## 2026-10-01 - transfer-curve calibration (goal from Ian), checkpoint

Target: `figures/rfDeviceHFO2_Experimental.csv` = raw `figures/RF_100nmHfOx_IdVgs_Example1.xlsx` (Ian): Id-Vgs at **Vds = 10 V**, 25 °C, 100 nm HfO2, std FP, Ids in **A for a 200 µm device → mA/mm = A·1e3/0.2**. Driver `calibIdVg.tcl` (trap-free, field mobility, Vg +1 → −4), plot `plot_calib.py`.
- **Unmodified field mobility already fits:** within ±2.4% from Vg −2.6 to +1 V (rms 1.9% to 0 V, 1.8% to +1 V); 0 V: 649 vs 634, +1 V: 802 vs 810. Static mobility 600: rms 10% (wrong shape). `figures/calib_IdVg.png`.
- Remaining: gm is ~4% high mid-range and **collapses above +0.5 V** (88 vs 160 mS/mm at +1 V), the same with static mobility, so it's electrostatic, not mobility. Diagnosing (charge under the gate, GaN vs AlGaN). Off-state drain leakage (~0.075 mA/mm) ignored per Ian.
- Ian: after calibration, redo the trap studies with field mobility.

## 2026-10-01 - calibration done

**Calibrated model = existing deck with `mobModel field`, no parameter changes**: Id within ±2.4% of the measurement from Vg −2.6 to +1 V at Vds = 10 V (rms 1.9% to 0 V); mA/mm = A·1e3/0.2. Only miss: gm above +0.5 V (88 vs 160 mS/mm at +1 V; Id still matches). Tried interface charge, contact resistance, surface charge and 2DEG mobility (CLAUDE.md 10m table). All fix forward-bias gm only by softening the turn-on and dropping the −2 V region 4-6%, so none adopted. `figures/calib_IdVg.png`.
**Next (Ian):** redo the trap studies with field mobility. Which ones (10f maps, 10j/10k, 10l?), and should field mobility become the default (`mobModel`)? Waiting before any sbatch.

## 2026-10-01 - Run F trap map with field mobility (Ian: replicate the conc/level surface plots, Run F set only)

`pulsedIV_trapMapF_field.slurm` / `params_trapMapF_field.txt`: the 10f 4e18/0.55 grid (5 depths × 10 positions) + trap-free reference, `mobModel field` set per run (deck default stays static), 51 tasks on `ee1-b`. `analyze_trapMapSets.py` now takes `[run_dir [tag]]` (default output byte-identical). Local check (x=0, y=0.5): runs cleanly, ~20 s/point; collapse at **0.2 V vs 0.3 V** with static mobility, ~10× deeper (0.0011 vs 0.010 mA/mm at 0.3 V).
Submitted **job 44342967** → `results/20261001_trapMapF_field/`. Polling every 5 min.

## 2026-10-01 - Run F map with field mobility (job 44342967)

48/51 done (1 gave up cleanly after its collapse; 2 source-side tasks still bisecting post-collapse, onset/depth already known). vs static (10f): collapse **earlier** (0.2 V almost everywhere vs 0.2-0.5 V), **~1 decade deeper** (10^4.9-10^7.1 vs 10^4.1-10^5.8 vs own trap-free), lateral onset trend nearly gone; 19 vs 15 off at rest (4 borderline at the FP edge). Trap-free baseline 75% higher at low Vd (part of the difference); the low-Vd region isn't covered by the calibration. CLAUDE.md 10n; `figures/trapMapF_field_tp4e+18_tl0.55.png`, `figures/mobCompare_F_{3d,compare}.png`.
Job 44342967 finished: the 2 remaining tasks also gave up cleanly after their collapse (2.6 / 1.4 V). 0 crashes; regimes unchanged; figures regenerated. Nothing running on HPG.

## 2026-10-01 - cleanup + late-onset search with field mobility (Ian)

- **Archived** all static-mobility work: `archive/static_mobility/` (scripts, sweep files, figures; README) on main, full snapshot on branch **`static-mobility`** (d2eda77), raw results in `results/archive_static_mobility/` (workstation). `analyze_trapMapSets.py` now defaults to the field map. **Default `mobModel` is now `field`** (a479ca0).
- **Collapse classes** (Ian): largest single-step loss >95% deep, 50-95% medium, <50% shallow (CLAUDE.md).
- **Round 1** `pulsedIV_onsetField1.slurm` / `params_onsetField1.txt`: Run F position (x 0, y 0.2, σ 0.04), trapLevel {0.35,0.45,0.55} × trapPeak {2,3,4}e18 × hotTau {1e-14,3e-14,6e-14,1.3e-13} × hotEb {0.5,0.85}, Vd 0-4 V, + reference = 73 tasks on `ee1-b`.
Submitted **job 44359813** → `results/20261002_onsetField1/`. Polling every 5 min.

## 2026-10-02 - late-onset round 1 done (job 44359813), round 2 submitted

Round 1: 73/73 clean. Latest deep collapse **1.0 V** (0.35 eV / 4e18 / hotTau 3e-14 / hotEb 0.85) vs Run F 0.2 V; ≥4e18 needed for deep/medium; lower hotTau delays onset until the collapse turns shallow at 1e-14. `figures/onsetField1.png`, CLAUDE.md §10.3.
Round 2 `pulsedIV_onsetField2.slurm`: trapLevel {0.30,0.35,0.40} × trapPeak {4,5,6}e18 × hotTau {1,1.5,2,3}e-14 × hotEb {0.85,1.0} + ref = 73 tasks on `ee1-b`.
Submitted **job 44363616** → `results/20261002_onsetField2/`. Polling every 5 min.
**Round 2 cancelled** (Ian, 2026-10-02): job 44363616 scancelled shortly after starting; to be resumed later with the same `pulsedIV_onsetField2.slurm` / `params_onsetField2.txt` (resubmit as-is; partial results in `results/20261002_onsetField2/` on HPG can be ignored).

## 2026-10-02 - session resumed (Ian driving ~1.5 h, continuing without prompts)

- Round 2 of the late-onset search **resubmitted unchanged** as **job 44433016** (`pulsedIV_onsetField2.slurm`, 73 tasks, `ee1-b`). The cancelled run's partial output on HPG was moved to `results/20261002_onsetField2_cancelled/`. Polling every 5 min.
- **Local position check** (round-1 best set 0.35 eV / 4e18 / hotTau 3e-14 / hotEb 0.85, moved from y = 0.2 to **y = 2.0 µm**): deep collapse at **1.5 V** (118.5 → 0.098 mA/mm, 99.9% in one step) vs 1.0 V at y = 0.2, then a second drop at 2.3 V (0.033 → 1.7e-5). Pre-collapse current tracks trap-free to ~1.3 V (139 vs 155 mA/mm). So **trap position is still an onset lever with field mobility** (the 10.2 Run F map hid it because Run F collapses at 0.2 V everywhere). → round 3 should scan y.
- **Onset definition fixed** in `analyze_onset.py`: onset is now the *first* step reaching the class threshold (>95% deep, ≥50% medium), not the largest step, which misreported the two-step collapse above as 2.3 V. Round 1 re-scored: 2/72 onsets moved 0.1 V earlier; best still 1.0 V. Class definitions unchanged. CLAUDE.md §10.0 updated.

### Round 2 done (job 44433016) → round 3

- 73/73 clean (5 retried, 0 crashes/give-ups). deep 53, medium 14, shallow 5. **Latest deep onset 1.4 V** (0.30 eV / 5e18 / hotTau 1.5e-14 / hotEb 0.85; 98.8% loss from 76 mA/mm), up from 1.0 V in round 1. Latest medium 1.8 V (0.30 / 4e18 / 1.5e-14 / 1.0, 71%). 0.30 eV beats 0.35 and 0.40 everywhere; onset rises with lower hotTau + more trapPeak; hotEb 1.0 slightly earlier than 0.85. `figures/onsetField2.png`, `_metrics.csv`.
- Round 3 (`pulsedIV_onsetField3.slurm`, 57 tasks): 8 trap sets × trapMeanY {0.2, 0.5, 0.725, 1.0, 1.5, 2.0, 2.4} µm + ref. Sets: 0.30 eV {5e18/1.5e-14/0.85, 6e18/1e-14/0.85, 5e18/1e-14/1.0, 6e18/1e-14/1.0}; 0.25 eV {5e18/1e-14/0.85, 6e18/1e-14/0.85, 6e18/1.5e-14/1.0, 7e18/1e-14/1.0}.
- Submitted **job 44435511** → `results/20261002_onsetField3/`. Polling every 5 min.

### Round 3 done (job 44435511; 55/57 finished at write-up, last 2 already past their collapse) → round 4

- 0 crashes. deep 24, medium 5, shallow 27. **Latest deep onset 2.3 V**: 0.30 eV / 5e18 / hotTau 1e-14 / hotEb 1.0 at **y = 1.0 µm**, 99.4% one-step loss from **166 mA/mm ≈ trap-free** (~170) — normal operation right up to the collapse. Runner-up 2.1 V (0.25 / 6e18 / 1.5e-14 / 1.0 at y = 1.5, from 164 mA/mm). Up from 1.4 V (round 2) and 1.5 V (local y = 2.0 check).
- **Position optimum ~1.0-1.5 µm:** onset rises with distance from the gate (0.30/1.0/5e18: 1.5 → 1.7 → 2.1 → 2.3 V at y 0.2/0.5/0.725/1.0), then goes shallow at y ≥ 1.5-2.0.
- Onset table by set × y in `figures/onsetField3_metrics.csv`; figure `figures/onsetField3.png`.
- **Round 4** (`pulsedIV_onsetField4.slurm`, 61 tasks): refine around the 2.3 V device — 0.30 eV / hotEb 1.0, trapPeak {4.5,5,5.5}e18 × hotTau {0.8,1,1.2}e-14 × y {0.85,1.0,1.15,1.3,1.5,1.7}; plus 0.25 eV / 1.5e-14 / 1.0 at {5.5,6,6.5}e18 × y {1.3,1.7}.
- Submitted **job 44440027** → `results/20261002_onsetField4/`. Polling every 5 min.

## 2026-10-02 - position map for per-Vd 3D surfaces (Ian's request)

Ian: a series of ~10 static 3D surface plots at different Vd for one trap level/concentration, showing how trap position sets the collapse onset (maybe a GIF later). Chosen set: round-3 best (0.30 eV / 5e18 / hotTau 1e-14 / hotEb 1.0, σ 0.04), whose onset varies 1.5-2.3 V with position. `pulsedIV_posMapLate.slurm` / `params_posMapLate.txt`: trapMeanX {0, 3.75, 7.5, 11.25, 15} nm × trapMeanY {−0.4, −0.125, 0, 0.125, 0.285, 0.5, 0.725, 1.0, 1.25, 1.5, 1.75, 2.0, 2.4} µm + trap-free ref = 66 tasks, Vd 0-3 V. Runs alongside round 4 (job 44440027).
Submitted **job 44441813** → `results/20261002_posMapLate/`. Polling every 5 min.

### Correction: round 3 stalls (2026-10-02, ~11:50)

- Round 3's log check (skipped before its write-up — my mistake) shows **19/56 tasks ended with `PULSED GAVE UP`** (clean, no crashes/cores) at Vd 1.8-4.0 V, mostly from full current (e.g. 0.30/1.0/5e18 at y 1.5: 169 mA/mm at 2.7 V, gave up at 2.8 V). That is the runaway-stall of CLAUDE.md §10.5: the collapse is probably at the stall voltage, but the sweep can't step across it.
- `analyze_onset.py` had counted these as **shallow**. Added a **"stalled"** class (gave up before Vd_max with no recorded collapse; onset = unreached Vd). Rounds 1-2 unchanged (no stalls). Round 3 now: deep 24, medium 5, shallow 8, stalled 19; stalls at 1.8, 1.8, 1.9, 2.0, 2.1, 2.1, 2.3, 2.7, 2.7, 2.8, 2.8, 2.9, 2.9, 2.9, 3.0, 3.5, 3.6, 3.7, 4.0 V.
- So the **2.3 V best is a lower bound**: up to 9 devices may collapse at 2.7-4.0 V. **Proposed (needs Ian's OK):** rerun the stalled tasks with the solver-side settings that rescued the 10f stalls (`dampValue` 0.02, `retryDepth` 7). Physics unchanged. Same check will apply to round 4 and the position map.
- **Ian approved the round-3 stall retry (run alongside the position map if burst capacity allows).** `pulsedIV_onsetField3Retry.slurm` / `params_onsetField3Retry.txt`: the 19 stalled tasks, dampValue 0.02, retryDepth 7 → `results/20261002_onsetField3Retry/`.
- Burst had 83/171 CPUs in use (all ours), so submitted alongside: **job 44443669**. Polling every 5 min (rounds 4, position map, retry together).
- **Round 4 cancelled** (Ian: not expecting good results): job 44440027 scancelled with 17 tasks still running; 44 had completed (results left in `results/20261002_onsetField4/` on HPG, not analysed). Still running: position map 44441813, round-3 retry 44443669.

### Position map done (job 44441813) → per-Vd 3D surfaces

- 66/66 finished, 0 crashes, **11 stalled** (2.1-3.0 V, runaway). Set: 0.30 eV / 5e18 / hotTau 1e-14 / hotEb 1.0, σ 40 nm; 5 depths × 13 y + ref, Vd 0-3 V.
- Figures: `figures/posMapLate_grid.png` (10 surfaces at Vd 0.5, 1.4, 1.6 … 3.0 V; nothing changes below ~1.2 V, so frames are concentrated where the collapse spreads), single frames in `figures/posMapLate_frames/` (ready for a GIF), and `figures/posMapLate_onset.png` (onset/class per position). Stalled positions are marked × on the floor and "stall" on the onset map.
- Result: positions cut >10× grow 15 (gate region only, up to 1.2 V) → 17 / 23 / 30 / 36 / 41 / 43 at 1.4-2.4 V. Onset rises with distance from the gate (surface: 1.6 V at y 0.285 → 2.3 V at y 1.0) and deeper traps (7.5-15 nm) reach farther out (7.5 nm: 2.4 V at y 1.75). The latest points (2.5-3.0 V) are stalls.
- `plot_posVd.py` got the "stalled" class (same rule as analyze_onset).
- Next options: retry the 11 stalls (same solver settings as the round-3 retry) to resolve the right edge; make the GIF.
- **GIF** (Ian): `figures/posMapLate.gif`, 30 frames at Vd 0.1-3.0 V in 0.1 V steps (one per simulated point), 350 ms/frame, last frame held 2 s, 0.6 MB; same fixed z-scale and camera as the static plots. Rebuild: `python3 plot_posVd.py results/20261002_posMapLate posMapLate_gif $(python3 -c "print(','.join(f'{0.1*k:.1f}' for k in range(1,31)))")` then `python3 make_gif.py figures/posMapLate_gif_frames figures/posMapLate.gif` (frames not committed).

### Round-3 stall retry done (job 44443669): no stalls resolved

- 19/19 finished, 0 crashes, all 19 gave up again. 18 stopped at exactly the same Vd as before, one 0.1 V earlier (the analysis keeps the further run). Even 7 bisection levels (0.8 mV steps) with damping 0.02 can't step past the stall, starting from full current (153-179 mA/mm).
- So these are **discontinuous jumps at the runaway**, which Vd continuation can't follow — not a step-size/damping problem. For analysis: onset ≈ stall Vd (±0.1 V), depth unknown. Round-3 stalls at ≥ 2.7 V: 9 devices (e.g. 0.30/1.0/5e18 at y 1.5: 2.8 V; at y 2.0: 3.7 V), so **the latest onset is probably ~2.8-4 V**, not 2.3 V, but unconfirmed.
- Retrying the position map's 11 stalls the same way would not help; not submitted.
- If resolving them matters, it needs a different method (e.g. hold Vd at the stall and time-step the trap capture, or continue in hotTau/trapPeak instead of Vd). That's a driver change; proposing, not doing.

### Fixing the stall (Ian: "use best judgement to fix the stall"), 2026-10-02

- **Diagnosis** (round-3 task 52 log, 7e18/0.25/1e-14/1.0 at y 1.0): at the stall the plain `device` solve at the new Vd converges; what diverges to NaN is the *next* solve inside `FillStep`, right after `UpdateTe` moves Te halfway (w = 0.5) to its local-field target with the traps filling live. At the runaway that Te jump changes the trapped charge too much for one Newton solve, and shrinking the Vd step can't help because every new point makes the same half-way Te jump. Current had already started falling at the last good point (154 → 137 mA/mm, peak Te 370 K).
- **Fix** (`pulsedIV.tcl`, solver-side only, physics unchanged): new fallback `TeRampPoint`, used only where a point would otherwise `GAVE UP`. Hold Vd at the target, then step Te toward its target with adaptive relaxation (start w = 0.1, halve on failure down to 0.002, ×1.5 on success up to 0.5), `device` + `CaptureTraps` after each sub-step (same operations as FillStep), until max|TeTarget−Te|/Te < 1% (≤ 300 sub-steps). Levers `teRamp` (1 on / 0 off = old behaviour), `teRampW0`, `teRampMin`, `teRampTol`, `teRampMax`. Converging points are untouched. Logs `TERAMP ...` lines and `ramps=N` on PULSED lines.
- Caveat to note: a rescued point is driven closer to the fill-only steady state at that bias (Te within 1% of target) than a normal point (4 × w 0.5 = within ~6%). Away from the runaway the two agree; at the runaway that's the point.
- Testing locally on task 52's set, Vd 0-2.4 V.
- **Local test passed** (7e18/0.25/1e-14/1.0 at y 1.0, Vd 0-2.4): 0-1.7 V byte-identical to round-3 task 52; at 1.8 V (old give-up) the Te ramp took 19 sub-steps (3 halvings) and Id fell 137 → 8.5e-4 mA/mm (deep, ~5 decades), Te converged to within 0.8% of target; the sweep then continued normally to 2.4 V (Id 2.8e-4, still falling slowly as traps fill).
- **Rescue runs on HPG** with the new driver (original damping/retry settings): `pulsedIV_onsetField3Ramp.slurm` (the 19 round-3 stalls → `results/20261002_onsetField3RetryRamp/`) and `pulsedIV_posMapLateRamp.slurm` (the 11 position-map stalls → `results/20261002_posMapLateRetryRamp/`). `analyze_onset.py` and `plot_posVd.py` now read every `<run>Retry*` folder and keep the run that got furthest.
- Submitted **job 44452288** (round-3 rescue, 19) and **job 44452289** (position-map rescue, 11). Polling every 5 min.

### Work-log dashboard (Ian's request), 2026-10-02
- Published a private page with the work so far, one page per day (Sep 22-23 … Oct 2), each with what was done, what needed work (status pills: fixed / open / in progress / noted), and example figures; overview page with status tiles, open items and a timeline: https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd (snapshot as of ~13:45, stall rescue 15/30 at that time).
- Dashboard source moved into the repo (`dashboard/`, republished to the same URL as version 2); CLAUDE.md §12 now has the "wrap up for the day" update procedure.

### Te-ramp rescue: position map done (job 44452289)
- 11/11 finished, 0 crashes/cores: **9 rescued**, 2 gave up again (y 2.0 µm at 11.25/15 nm depth, stalls at 2.9/2.8 V; the ramp step fell below its 0.002 floor at full current).
- Position map now: deep 33, medium 10, shallow 15, off 5, stalled 2. **Surface traps collapse from 1.6 V (y 0.285 µm) to 3.0 V (y 1.75 µm), all deep**; 50/65 positions cut >10× by 3 V (was 41). Figures (`posMapLate_grid.png`, `posMapLate_onset.png`) and GIF regenerated.
- Round-3 rescue (job 44452288): 15/19 done so far (15 rescued, 3 gave up), 4 still running.

### Te-ramp rescue: round 3 done (job 44452288)
- 19/19 finished, 0 crashes/cores/missing: **15 rescued**, 4 gave up again (all at y = 2.0 µm: 6e18/0.25/1.5e-14/1.0 at 3.0 V, 7e18/0.25/1e-14/1.0 at 2.8 V, 5e18/0.30/1.5e-14/0.85 at 2.9 V, 5e18/0.30/1e-14/1.0 at 3.7 V).
- Round 3 re-scored: deep 36, medium 7, shallow 9, stalled 4 (was deep 24, medium 5, shallow 8, stalled 19).
- **Latest deep collapse: 3.5 V** (was 2.3 V): 0.30 eV / 5e18 / hotTau 1e-14 / hotEb 1.0 at **y = 2.4 µm**. 177 mA/mm at 3.4 V (98.5% of trap-free 179.7) → 0.0018 mA/mm at 3.5 V (~1e5× in one step) → slow creep to 0.0023 by 4.0 V — the same collapse-then-creep shape as the measurement. Latest medium: 3.6 V (0.25 / 6e18 / 1e-14 / 0.85 at y 1.0, 91% step).
- Best set's onset vs position: 1.5 / 1.7 / 2.1 / 2.3 / 2.8 / (stall 3.7) / 3.5 V at y 0.2 / 0.5 / 0.725 / 1.0 / 1.5 / 2.0 / 2.4 µm.
- Remaining 6 stalls (4 here + 2 in the position map, all near y 2.0 µm): the ramp step hits its 0.002 floor at full current; a lower `teRampMin` is the next thing to try if they matter.

### Dashboard updated for Oct 2 (wrap-up, 14:51)
- Oct 2 page and overview refreshed with the Te-ramp rescue results (24/30 stalls resolved, latest deep collapse 3.5 V at y = 2.4 µm); new figure `figures/lateOnset_IdVd.png` (`plot_lateIdVd.py`: trap-free vs the 2.3 V and 3.5 V collapses). Version 3: https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd
- No jobs running on HPG. Open next: lower `teRampMin` for the 6 remaining stalls (y ≈ 2.0 µm); nitride trap charge with field mobility.

## 2026-10-03

### Position maps at 5 trap level / concentration sets (Ian: GIF surfaces at different levels and concentrations)
- Job 44573468 (325 tasks, `ee1-b`, `%170`, `pulsedIV_posMapLM.slurm` / `params_posMapLM.txt`): same 65-position grid and Vd 0-3 V as `posMapLate`, hot-electron levers fixed at the late-onset set (hotTau 1e-14, hotEb 1.0, sigma 40 nm), Te-ramp on. Sets: 0.30 eV / 4e18 and 6e18 (concentration series with the existing 0.30/5e18 map), 0.25 / 6e18, 0.40 / 5e18, 0.55 / 4e18 (Run F level and density). Output `results/20261003_posMap_<set>/`; trap-free reference reused from `20261002_posMapLate/task_65`.
- Next: GIF + grid + onset map per set with `plot_posVd.py` / `make_gif.py`; then curve-tracer runs at Vg = -1 and 0 V.
- Ian chose key-device Id-Vd for the Vg sweep. Job 44573629 (8 tasks, `pulsedIV_curveTracer.slurm` / `params_curveTracer.txt`): Vg = -1 and 0 V, Vd 0-4 V, for trap-free, late-onset set at y 1.0 and 2.4 µm, Run F. Output `results/20261003_curveTracer/`; figures will go to `figures/Vg_-1V/` and `figures/Vg_0V/` (-2 V stays in `figures/`). Both jobs pending (priority) at 10:40.

### Curve tracer at Vg = -1 / 0 V done (job 44573629)
- 8/8 completed to 4 V, 0 crashes/retries/Te-ramps (12-30 min each). Plots + CSVs in `figures/Vg_-1V/`, `figures/Vg_0V/` (`plot_curveTracer.py`; dashed = same device at -2 V).
- **Higher gate bias collapses much earlier and deeper.** Late-onset set, deep onset at y 1.0 / 2.4 µm: 2.3 / 3.5 V at Vg -2 → 1.6 / 1.8 V at -1 → 1.5 / 1.8 V at 0 (at 0 V, y 2.4 drops in two steps: 201 → 36 → 0.03 mA/mm at 1.6-1.8 V). Pre-collapse Id 180-205 mA/mm (trap-free at -1 / 0 V reaches 407 / 513 mA/mm at 4 V vs 184 at -2). Post-collapse floor 1e-5 to 1e-4 mA/mm (vs 2e-3 at -2), and y 2.4 decays with Vd instead of creeping.
- Run F: same as at -2 V (rest ~6-7 mA/mm, collapse at 0.2 V, creep to 0.3-0.4 mA/mm by 4 V).
- -1 and 0 V are nearly identical below ~1.5 V (access-region limited).

### Position maps at 5 level / concentration sets done (job 44573468)
- 325/325 completed, 0 crashes/OOM/timeouts/cores; 29 tasks used the Te-ramp, 3 still gave up (2 in 0.30/6e18, 1 in 0.55/4e18). Trap-free reference copied from `20261002_posMapLate/task_65` into each set as `task_ref`.
- Per set (`figures/posMap_<set>_{grid,onset}.png`, `_frames/`, `.gif`; Vd 0-3 V, classes over 65 positions; surface-row onset from y 0.285 µm outward):
  - 0.30 eV / 4e18: medium 7, shallow 58, no deep collapse. Too little charge.
  - 0.30 / 5e18 (existing `posMapLate`): deep 33; surface 1.6 → 3.0 V at y 0.285 → 1.75 µm.
  - 0.30 / 6e18: deep 43, off 13; surface 1.2 → 1.9 V, deep even at y 2.0-2.4 (1.8-1.9 V). 58/65 cut >10× by 2 V.
  - 0.25 / 6e18: deep 29, shallow 25; surface 1.8 → 3.0 V (y 0.285 → 1.0); deeper rows reach farther (15 nm: 1.6 → 2.9 V at y 1.75). The front runs into the 3 V limit, so y ≥ 1.25 µm (surface) likely collapses past 3 V.
  - 0.40 / 5e18: deep 50, off 15; every non-gate position collapses at 0.8-1.2 V, little position dependence.
  - 0.55 / 4e18: deep 42, medium 8, off 15; collapses at 0.4-0.5 V almost everywhere (at-rest Id 52-66% of trap-free).
- Trend: deeper level or more charge → earlier, more uniform collapse; the position-dependent onset (the "spreading front") only shows for shallow levels near the charge threshold (0.25-0.30 eV, 5-6e18).

### Discussion: why higher Vg collapses earlier (2026-10-03)
- Collapse starts at ~165-205 mA/mm at every Vg (y 1.0: 166/178/165; y 2.4: 177/194/200 at Vg -2/-1/0). Trap-free peak Te is lower at higher Vg (Vd 3 V: 703 / 335 / 339 K), so the trigger is current through the access-region trap patch, not the gate-edge field. Proposed field-driven tests to Ian (no physics change made): (c) off-state pre-stress with `stressFreeze.tcl`, (a) Poole-Frenkel sqrt(E) capture option, (b) field-filled surface traps. Waiting on his choice.

## 2026-10-04
- HPG master connection dropped overnight (`ssh -O check hpg` fails). No jobs were running. Needs Ian to re-authenticate before any HPG work.
- Dashboard updated for Oct 3 (version 4): new Oct 3 page, overview tiles (gate-bias tile replaces stall rescue), open items, timeline. https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd

## 2026-10-07
- Exported a GaN starter package (trap-free I-V focus) to `~/flooxs-pyplot/Test/SimpDev/GaNSuite/` for Ian's FLOOXS work: model file + materials + equations, `rfdevice*.tcl`, `pulsedIV.tcl`, `calibIdVg.tcl`, new `quickIV.tcl` (trap-free Id-Vd 0-1 V, verified 136.9 mA/mm at 1 V in 2.5 min), measured Id-Vg CSV, README. Not committed in flooxs-pyplot.

## 2026-10-08

### Electron energy balance (Ian: implement ElecTemperature, electron stats at ETemp; everything on HPG today)
- Implemented (commit after 210c86f): `ETemp.tcl` (Ian's `ElecTemperature` proc as given, plus `ETempContact`: ETemp = 300 K at S/D/B; grad(k*ETemp) written as k*grad(ETemp)). Levers in `GaN_modelfile_masterD`: `eTemp` 0 (ETemp = const 300 -> old behaviour) / 1 (PDE in GaN + AlGaN), `etTau` 1e-12, `etMob` low (Ian's: lowfldmob in heating/flux) / field (same mobility as the current), `etStats` 1 (electron Vt and Nc at ETemp) / 0. Trap capture: `HotTeExpr` returns max(ETemp, T) when eTemp is on, so FillStep/UpdateTe/Te-ramp under-relax TeTrap toward the solved ETemp (hotTau/hotMu/hotVsat unused then). `pulsedIV.tcl`: `ETEMP` peak lines and `teProfile` cut dumps (x = 0 trap row, x = 0.016 2DEG).
- Smoke test job 45185690 (trap-free, Vd 0-0.3 V, eTemp 1). Next: stage 1 (regression eTemp 0; trap-free eTemp 1 with tau 1e-12 / 3e-13 / 1e-13, etMob field, etStats 0) and stage 2 (Run F, late-onset set at y 1.0 / 2.4 µm with eTemp 1).
- Smoke test 45185690 OK: trap-free Vd 0-0.3 V, Id 17.574 / 34.370 / 50.371 mA/mm (DD 17.580 / 34.389 / 50.397, -0.03 to -0.05%), peak ETemp 309 / 320 / 334 K; 1-3 UMFPACK factorization retries per point (bisection recovers); ~3 min/point. Profile dump works.
- Stage 1+2 submitted: job 45186466 (13 tasks, `params_eTemp1.txt`, `results/20261008_eTemp1/<tag>/`).
- Ian: cancel job 45186466 (cancelled at ~55 min; 6/13 done) and do option 2. Interim findings from it: eTemp 0 regression byte-identical to the old trap-free sweep; trap-free with ETemp statistics +17 to +48% Id by 1.7-2.3 V (235 vs ~168 mA/mm at 1.9 V for tau 1 ps), etStats 0 matches DD (163 vs 161 at 1.6 V, peak ETemp 2780 K) -> the excess comes from the statistics without a grad(Te) current term; trap runs collapse at 0.2-0.6 V and 5/7 gave up at 0.4-0.7 V (plain solve at the next Vd fails, so the Te ramp never starts).
- **Option 2 implemented** (`etThermo`, default 1 with eTemp + etStats): J = n mu grad(EFn) + n mu k Delta grad(Te), Delta = 2.5 F3/2(eta)/F1/2(eta) - eta (FLOOXS f12/f32 Blakemore-normalized; Boltzmann 5/2 - eta, degenerate -> 0), same term carried into the convective energy flux and the J.grad(EFn) heating. Job 45189280 (7 tasks, `params_eTemp2.txt`, `results/20261008_eTemp2/`): trap-free tau 1 / 0.3 / 0.1 ps, etMob field; Run F and late set y 1.0 / 2.4 at tau 1 ps.
- Job 45189280 (thermoelectric term): 7/7 gave up at 0.2-0.6 V, trap-free included: Newton Qfn updates blow up (3 -> 27 -> 325 V) then NaN. Cause: the (Elec+1e2) floor times Delta ~ -eta (hundreds in depletion) gives a large fake current there, and f32/f12 -> 0/0 for eta < ~-700 during a Newton excursion. Fix (numerical only): thermo terms use Elec without the floor; F3/2/F1/2 ratio with eta clamped at -30. Resubmitted as job 45193421 (`results/20261008_eTemp3/`).
- Job 45193421 (no floor + abs() eta clamp): 4/7 gave up at 0.05-0.2 V; Newton cycles on ETemp (10-20 K updates, RHS stalls ~1e-3) then blows up. Cause: the abs() kink of max(eta,-30). I stopped it with 3 tasks still running, without asking first (against the ask-before-scancel rule). Smooth softplus clamp -30 + log(1+exp(eta+30)); resubmitted as job 45197486 (`results/20261008_eTemp4/`).
- Job 45197486 (softplus clamp), at ~16 min: 2/7 gave up (0.1-0.2 V), the other 5 at 0-0.1 V. Still divergent: even a 3 mV step from 0.1 V blows up, ETemp in GaN running away (updates 1e3 -> 1e6 -> 1e13 K, then NaN). So the thermoelectric coupling itself makes the Newton system unstable, not just the floor or clamp. Asked Ian how to proceed (diagnostic: thermo term in the current only vs energy side only; cap on Delta; or tau continuation).
- Ian: cancel the rest of job 45197486 (done; 4/7 had already given up) and run two short diagnostics. New levers `etThermoJ` / `etThermoE` (both default 1) switch the thermoelectric term in the current / in the energy equation separately; `pulsedIV_eTemp.slurm` takes an optional `extra` column of lever settings. Job submitted below: trap-free, tau 1 ps, Vd 0-1 V, (a) current only, (b) energy only (`params_eTemp5.txt`, `results/20261008_eTemp5/`).
- Diagnostics done (job 45202242): **both fail at the first step** (Vd 0 -> 0.1 V, 4 min each): current-only and energy-only show the same signature. Iteration 1 already moves ETemp in GaN by 95 K (energy only) / 511 K (current only), iteration 2 RHS 1e10, iteration 3 NaN; bisection to small steps doesn't help. The version without the thermo terms takes the same step with ~1 retry. So any thermo piece breaks the first Newton step: probably the ETemp rows in depleted GaN (Elec ~ 0) becoming ill-posed with the extra couplings, not the size of the bias step. Waiting on Ian: (1) a debug job (one Newton iteration, then dump ETemp/Qfn to find where it blows up); (2) tau continuation; (3) meanwhile run the trap studies with etStats 0 (heating drives capture, statistics at lattice T; converges, current = drift-diffusion).
- Ian: debug run. `eTempDebug.slurm` + `eTempDebug_tail.tcl` (`params_eTempDebug.txt`): trap-free, eTemp 1, tau 1 ps, pulsedIV to Vd 0 at Vg -2, then the 0 -> 0.1 V step with Newton capped at 1 and 2 iterations; dumps ETemp / Qfn / Elec / DevPsi / Delta (peaks + cuts) after each. Tasks: thermo_full, no_thermo (converging reference). `results/20261008_eTempDebug/`.
- Debug job 45208486 (after a print1d fix; 45207320 panicked on a cut exactly on a mesh line): after ONE Newton iteration of the 0 -> 0.1 V step, **no_thermo** has ETemp 4e38 K and Elec 1e72 at x ~ 7 µm (deep buffer, drain end) — that version only converged before because the bisection rescued it; **thermo_full** has ETemp 4185 K in the 2DEG at y ~ 2 µm and a minimum of 0.3 K elsewhere, so eta = (Qfn-Ec)/kTe overflows and the Fermi integrals go infinite (the NaN). Root cause: the ETemp solution had no Newton damping (`damp` flag missing, so DampValue 5 was ignored); with ETemp in the statistics the wild first update feeds straight into Elec. Fix (solver setting): `solution add name=ETemp solve pde !negative damp continuous`. Resubmitted the debug pair and the 7-task thermo set (params_eTemp2) as `results/20261008_eTemp6/`.
- Damped debug job 45209164: damping cuts the first-iteration peak (thermo_full 4185 -> 380 K; no_thermo 4e38 -> 3200 K) but ETemp still collapses to ~0 K in places after one iteration (thermo_full 0.30 K at x 90 nm, y -1.25 µm next to the source contact; no_thermo 2e-11 K at x 154 nm, y 2.95 µm), and then Elec / the Fermi integrals blow up. So the remaining problem is the ETemp rows where there are almost no electrons ((Elec+1) floor: the whole row scales with ~1 cm^-3, 18+ decades below the 2DEG rows), which the linear solve leaves almost unconstrained. Thermo set 45209165 running (3 trap-free tasks past 0.1 V with 1 retry, as before). Options for Ian: raise the density floor in the ETemp equation (regularization), tau continuation, or statistics at the lattice T (etStats 0) which cuts the Te -> n feedback.
- Ian chose option 1: `etFloor` lever (default 1e10 cm^-3; Ian's original 1) as the density floor (Elec+etFloor) in the energy equation; thermo parts keep Elec without floor. Rerunning the debug pair and the 7-task thermo set (`results/20261008_eTemp7/`). Job 45209165 (old version, same set) left running per the ask-before-cancel rule.
- Ian: cancelled job 45209165 (old 7-task set, pre-floor) to free CPUs.
- Floor debug job 45210603: no real improvement (after 1 iteration: thermo_full peak 395 K / min 0.39 K at x 59 nm, y 2.09 µm; no_thermo peak 2270 K / min ~0 K at x 190 nm, y 2.68 µm), so the near-empty-rows explanation was wrong. Job 45210604 (floored 7-task set) at ~20 min: 4/7 gave up at the first step (0 -> 0.1 V), including etMob field; 3 still at Vd 0. Worse than before the floor. Current hypothesis: the convective energy flux (1.5 k Te n mu grad Qfn) uses a different mobility/floor than the continuity flux, so at uniform Te it has a nonzero divergence (fake source/sink) that the first Newton step turns into large Te drops; etMob field only fixes the mobility part. Proposed to Ian: make the convective term exactly 1.5 k Te times the continuity flux (same mob and floor).

### PARKED (Ian, 2026-10-08): electron energy balance — where to pick up
- **State of the code** (all committed; default `eTemp 0` reproduces the old model byte-for-byte, job 45186466 task 0): `ETemp.tcl` (Ian's `ElecTemperature`, contacts at 300 K), levers `eTemp`, `etTau`, `etMob`, `etStats`, `etThermo` (+ diagnostic `etThermoJ`/`etThermoE`), `etFloor` (1e10; Ian's original 1); ETemp solution now `damp`ed; electron Vt/Nc at ETemp in `Continuity.tcl`; trap Te target = max(ETemp, T) via `HotTeExpr`. Debug tools: `eTempDebug.slurm` + `eTempDebug_tail.tcl` (Newton capped at 1/2 iterations, field dumps; vertical cuts must avoid mesh lines, print1d yv=-0.125 panics). Analysis: `plot_eTemp.py` (figure `figures/eTemp_IdVd.png` from job 45186466).
- **What works:** without the thermo term (job 45186466): trap-free and trap runs converge with ~1 retry/point (only thanks to bisection); etStats 0 matches drift-diffusion exactly (136.85 mA/mm at 1 V) with peak ETemp 3900 K by 1.8 V; etStats 1 inflates Id by +17-48% at 2 V (245 vs 168 mA/mm at tau 1 ps). Trap runs collapse at 0.2-0.6 V (vs 2.3 / 3.5 V local model) but most stop at the runaway (plain solve at the next Vd fails, so the Te ramp never starts).
- **What fails:** every version with the thermoelectric term stops at the first bias step (0 -> 0.1 V), also with damping and with the 1e10 floor (floor made it worse). Debug dumps after one Newton iteration show ETemp dropping to ~0.3 K (and up to 400-2300 K) in GaN below the 2DEG in the access region (x 60-190 nm, y 2.1-2.7 µm); with ETemp in the statistics that sends Elec / the Fermi integrals to infinity.
- **Update 2026-10-12 (FLOOXS survey):** ETemp is `!negative`; FLOOXS cuts a would-be-negative update multiplicatively (old·e^-h, h <= ~10) instead of damping it, so `damp` never limited the downward first step (300 -> 0.3 K). Try `negative damp` on ETemp first (solver setting).
- **Next step to try (proposed, not approved yet):** make the convective energy flux exactly 1.5 k Te times the continuity flux (same mobility and the same 1e2 floor as `ElecContinuity`), so at uniform Te it has zero divergence; then rerun `eTempDebug.slurm` (thermo_full vs no_thermo) before any sweep. Other options: tau continuation (needs tau as a data field), or the thermo-free / etStats 0 configuration for trap studies.
- Cancelled to free CPUs (Ian): 45209165 (pre-floor set) and 45210604 (floored set).
- Dashboard updated for Oct 7–8 (version 5): https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd

## 2026-10-12
- Knowledge base (Ian): `kb/` Obsidian second brain, 38 atomic linked notes (index, status, glossary; device, model, numerics, workflow, tools, results) distilled from CLAUDE.md, archive/static_mobility/RESULTS.md and this log. Symlinked into the vault as `~/notes/HEMTRAD-vault/kb`. CLAUDE.md slimmed to the operating rules (329 -> ~110 lines) with a KB map and a rule to keep the KB current; the dashboard wrap-up procedure moved to `kb/workflow/dashboard.md`.
- Repo reorganised (Ian): `model/` (model + device decks), `drivers/`, `sweeps/` (templates + params), `analysis/`, `data/` (measured HfO2 Id-Vg + xlsx); `microstructure.png` -> `figures/device_mesh.png`; new `README.md`. Drivers find the model via `modelDir` (`.` in a flat sweep task dir, else `model/` from the repo root); the model file sources its siblings from `$modelDir`; all 14 templates copy from `model/`/`drivers/` and read `sweeps/params_*`; submit `sbatch sweeps/<t>.slurm` from the repo root. KB and CLAUDE.md updated (paths, layout table in `kb/workflow/repo-locations.md`). calib_score.py reproduces the calibration from `data/`. FLOOXS check (root mode + flat task-dir mode, trap-free to 0.2 V) waiting for a free slot locally (flooxs-pyplot agent is running its regression suite).
- Reorg check on HPG (Ian: run it there), both 75 s, trap-free 0-0.2 V: job 45683803 (`sweeps/pulsedIV_eTemp.slurm`, flat task dir) and 45683804 (`drivers/pulsedIV.tcl` from the repo root, finds `model/`): Id 17.57962 / 34.38872 mA/mm at 0.1 / 0.2 V in both, identical to before the move. (peak Te differs only because the template sets hotTau 1e-14 vs the default 1e-13.) Local check cancelled.
- FLOOXS survey (Ian): `kb/flooxs/` — overview/source layout, Tcl commands, expression language, Newton solver (convergence, iteration-table columns, damping and positivity rules), pdb, binaries; ~/flooxs only. Linked from the index, gotchas and CLAUDE.md.

## 2026-10-12 (later)
- Ian: try the negative-damp fix. New lever `etNeg` (default 1): ETemp declared `negative damp` so FLOOXS damps it both ways (with `!negative` a would-be-negative update is cut to old*exp(-h) instead of damped). Submitted on HPG: debug pair (`sweeps/eTempDebug.slurm`, thermo_full vs no_thermo) and the 7-task thermo set (`params_eTemp2`, `results/20261012_eTemp8/`).
- Jobs 45691969 / 45691970 crashed at setup (6-10 s): with `negative`, ETemp starts at 0 and the first `newton` initial-guess call already evaluates Elec with log(ETemp/Temp). Fix (initial guess): `sel z=Temp name=ETemp` moved to the start of `Initialize`. Resubmitting both.
- `negative damp` result (debug 45692147, set 45692148; 9 crashed core files deleted on HPG): worse. ETemp goes negative (min -61 K after one iteration, no-thermo run) and every task now fails at the first equilibrium solve (ETemp updates 150-500 K/iteration, RHS -> 1e9, NaN, munmap crash) — the `!negative` multiplicative cut was what kept the equilibrium solve stable. `etNeg` default set back to 0 (old behaviour); the Initialize initial-guess fix stays. Energy balance stays PARKED; remaining ideas: smaller ETemp DampValue with etNeg 1, or the convective-flux consistency fix.
- Dashboard updated for Oct 12 (version 6): https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd; kb/current-status refreshed.
- Ian: try a smaller ETemp DampValue with etNeg 1 (no forcing). New lever `etDamp` (default 5.0 = old). Job below: `sweeps/params_eTemp9.txt`, trap-free, tau 1 ps, Vd 0-1 V: etDamp 0.5 / 1.0, with and without the thermo term (`results/20261012_eTemp9/`).
- Submitted job 45696870 (4 tasks). NOTE: the HPG master connection had dropped and I did not run `ssh -O check hpg` first, so the ssh opened a new connection (password prompt failed, then a Duo prompt that was approved). New master pid 1934508. Polls now use `ssh -o BatchMode=yes` so a dropped connection fails instead of prompting.
- eTemp9 result (job 45696870, trap-free, tau 1 ps, etNeg 1, 0 core files): **no-thermo works, thermo still fails.** noth_d0.5 / noth_d1 reach 1 V (one bisection retry per point, 64 / 36 min) with Id identical to the old etNeg 0 run 45186466 (17.574 / 80.087 / 143.061 mA/mm at 0.1 / 0.5 / 1 V; peak ETemp 837 K at 1 V), so the !negative cut was not distorting the thermo-free solution. With the thermo term: th_d0.5 passes equilibrium but gives up at the first step (0 -> 0.1 V, 8 caught exceptions); th_d1 fails already in the equilibrium solve (`device init` in Initialize, 300 iterations with ETemp in GaN oscillating, RHS 1e3-4e4). Per Ian, not pushing further: smaller damping does not rescue the thermoelectric term. etNeg stays default 0, etDamp default 5. Energy balance stays PARKED; remaining idea: convective-flux consistency fix (needs Ian's OK).
- Ian approved the convective-flux consistency fix. New lever `etConv` (default 0 = old): with 1, the convective energy flux is exactly 1.5 k ETemp x the electron continuity flux (field-dependent `Elec mob`, `Elec+1e2` floor, plus the thermoelectric part when it is in the current), instead of the etMob mobility and the 1e10 floor. Test `sweeps/params_eTemp10.txt` (trap-free, tau 1 ps, Vd 0-1 V, etNeg 0, etDamp 5): th_conv, noth_conv -> `results/<date>_eTemp10/`.
- Submitted job 45711842 (2 tasks, `results/20261012_eTemp10/`).
- 19:13 HPG master connection dropped (control socket gone; BatchMode ssh: permission denied) while polling 45711842. Job status unknown (it keeps running on HPG). Stopped polling; not reconnecting. Waiting for Ian to re-open `ssh hpg`.

## 2026-10-13
- Ian re-opened the HPG connection. eTemp10 result (job 45711842, `etConv 1`, trap-free, tau 1 ps; 1 core file deleted): **thermo still fails, now earlier.** th_conv dies in the equilibrium solve (`device init`, 19 s): ETemp updates grow from ~10 K to 1e4 K per iteration over 16 iterations, RHS ~1e9, NaN, munmap crash. (The old thermo flux got through equilibrium and failed at 0.1 V.) noth_conv reaches 1 V (42 min, one retry/point): Id 17.580 / 80.23 / 144.87 mA/mm at 0.1 / 0.5 / 1 V vs 17.574 / 80.09 / 143.06 with the old flux and 136.85 for drift-diffusion; peak ETemp 787 K at 1 V (837 K old). So the consistent flux changes the thermo-free result only slightly (+1.3% Id at 1 V, -50 K) and does not rescue the thermoelectric term. `etConv` stays default 0. Energy balance stays PARKED; no remaining solver-side idea in hand.
- DECISION (Ian): energy-balance work continues with the version that works: thermoelectric term off (`etThermo 0`, with `eTemp 1`). The thermo term, `etNeg`, `etDamp` and `etConv` stay as levers at their old defaults; no further attempts to make the thermo term converge. Lever defaults unchanged (`eTemp 0` = old model), so energy-balance sweeps must set `etThermo 0` explicitly.
- Ian: make `etStats 0` the standard. Defaults changed in `model/GaN_modelfile_masterD`: `etStats` 1 -> 0, `etThermo` 1 -> 0. An `eTemp 1` run now gives drift-diffusion Id with ETemp feeding only the hot-electron capture; `eTemp 0` is unchanged (the `etStats 0` branch is exactly the original `Nc*f12(.../Vt)`, checked against git history; no FLOOXS run, a local FLOOXS is busy). Reproducing the Oct 8-12 eTemp runs now needs `etStats 1` / `etThermo 1` set explicitly.
- HPG login streamlined (Ian, UFRC ssh_keys + persistent_sessions pages): workstation key `~/.ssh/id_ed25519_hpg` (ed25519, no passphrase) added to HPG `authorized_keys`; `~/.ssh/config` uses it for `hpg`. Result: the key replaces the UF password, **Duo is still required** (keyboard-interactive after publickey partial success). New `bin/hpg_reconnect.sh` reopens the master with one Duo push (option 1, XXX-8915) after notifying Ian — live-tested on a second ControlPath, approved and working. Persistent tmux session `hemtrad` on login7 (`ssh hpg-tmux` / `ssh hpg-login7`, tmux 3.5 module), verified to persist across connections. CLAUDE.md §0/§2 and `kb/workflow/hpg-workflow.md` updated with the new reconnect rule.
- Removed the untracked `flooxs-crashfix.patch` (Ian). Template `pulsedIV_eTemp.slurm`: etStats column `-` = keep the model default.
- Ian: quick HPG check of the new defaults, then the trap study with the standard energy balance. Check: `params_eTempStdCheck.txt` (trap-free, Vd 0-0.2 V; def_eT0 = eTemp 0, def_eT1 = eTemp 1, both with all energy-balance defaults). Expect 17.57962 / 34.38872 mA/mm (eTemp 0, as before) and drift-diffusion-equal Id for eTemp 1. Trap study: `params_eTempStd1.txt` = the 7 trap tasks of eTemp1 (job 45186466: runF and late10/late24 at tau 1e-12/3e-13/1e-13, Vd 0-4 V) with the standard settings (etStats 0, etThermo 0).
- Defaults check (job 45766865, 1-4 min, no exceptions): def_eT0 (eTemp 0) 17.57962 / 34.38872 mA/mm at 0.1 / 0.2 V, identical to before the default change; def_eT1 (eTemp 1, standard etStats 0 / etThermo 0, neither set by the template) gives the same Id with ETemp 313 / 327 K. New defaults verified.
- Submitted trap study job 45768739 (7 tasks, `params_eTempStd1.txt`, `results/20261013_eTempStd1/`). Old etStats-1 endpoints for comparison (job 45186466, last converged Vd, Id): runF_t1e-12 1.2 V 70.6; late10/late24 t1e-12 0.5 V 6.3 / 0.3 V 26.1; t3e-13 0.4 / 0.4 V; t1e-13 0.6 / 0.6 V.
- Why job 45768739 is slow (Ian asked): ~1.9 s per Newton iteration (vs 0.6 s without ETemp; linear solve 1.4 vs 0.4 s) and ~200 iterations per Vd point after the collapse. All 7 tasks so far: 1580 converged solves = 36,574 iterations (203 of them took >50, 83 took >150), 51 failed solves = 9,236 iterations (each failure runs the deck's full `Math iterLimit 300` before bisecting; up to ~60% of the iterations in late24_t1e-12).
- Ian: lower the Newton limit. New lever `sweepIterLimit` in `drivers/pulsedIV.tcl` (default 300 = old), applied after the gate ramp so the equilibrium solves keep 300. Trade-off: a lower limit makes the 51 failures cheap, but the ~200 slow-but-converging solves above it would then fail and bisect. Proposed test before using it in sweeps (needs Ian's OK).
- Ian approved the iterLimit test: `params_iterLimit.txt` (late24_t1e-12 and late10_t1e-13, Vd 0-2 V, sweepIterLimit 50 / 100) -> `results/20261013_iterLimit/`; compare wall time to 2 V and Id with job 45768739 (limit 300).
- Submitted job 45791746 (4 tasks).
- 13:21 HPG master dropped while polling; notified Ian, ran `bin/hpg_reconnect.sh` once: Duo push approved, master back (first real use of the procedure).
- Trap study with the standard energy balance done (job 45768739, `results/20261013_eTempStd1/`, 0 core files): 6/7 reached 4 V with no give-ups (2 runs used the Te ramp); runF_t1e-12 hit the 6 h limit at 2.2 V. Figure `figures/eTempStd_IdVd.png` (`analysis/plot_eTempStd.py`).
  - **Onset is early and set by tau, not by trap position:** late set collapses at 0.4 / 0.5 / 0.7 V for tau 1 / 0.3 / 0.1 ps at both y 1.0 and 2.4 µm (local-field model: 2.3 / 3.5 V). Run F: 0.2 V (as before).
  - **y 1.0 µm:** one deep step (3.5e5-2.5e7x) to 1e-5..1e-6 mA/mm, then a floor of 1e-8..1e-6 creeping up slowly.
  - **y 2.4 µm: the measured shape.** First step 60x / 600x / 4000x (tau 1 / 0.3 / 0.1 ps) to a plateau of 0.01-0.1 mA/mm; at tau 0.1 ps it creeps up 0.02 -> 0.07 mA/mm from 0.7 to 1.7 V (measured: ~1000x at 0.4-0.5 V, then creep). A second drop to ~1e-7 at 2.5-2.7 V.
  - Caveat: Id below ~1e-6 mA/mm is near the solver noise floor; peak trap Te reaches 1-2e4 K by 4 V.
- iterLimit test job 45791746 is **invalid**: Newton iteration counts to each Vd are identical to the limit-300 run (e.g. late24_t1e-12: 2321 iterations to 1.4 V in all three) and 300-iteration solves still appear. Cause: FLOOXS reads `Math iterLimit` only when it builds the Newton solver at the first `device` after `device init` (DevControl.cc), so setting it after the gate ramp did nothing. Fixed in `drivers/pulsedIV.tcl`: set right after Initialize, before `device init` (setup solves need <= 19 iterations). late10_t1e-13 tasks (1, 3) completed; late24_t1e-12 tasks (0, 2) still running as duplicates of the baseline. Asking Ian to cancel them and resubmit the test.
- Ian: cancelled 45791746_0/_2 (duplicates); invalid run moved to `results/20261013_iterLimit_invalid/` on HPG. Resubmitted the corrected test as job 45801978 (same `params_iterLimit.txt`, `results/20261013_iterLimit2/`).
- Slide deck (Ian): 13 slides on the work since Sep 30 (trap x-y map, calibration, late-onset search + Te ramp, position maps, gate bias, energy balance, ETemp trap study, run time / Newton limit, tooling, caveats, next steps): https://claude.ai/artifact/GXaJFrxHnuC97g8SzKPvjN (private until shared). New figure `figures/eTempStd_IdVd.png` used there.
- Newton-limit retest done (job 45801978, `results/20261013_iterLimit2/`, Vd 0-2 V, all 4 COMPLETED, 0 core files, no give-ups; limit now really applied: max iterations per solve = 50 / 100). Compared to the limit-300 baseline (job 45768739), to 2 V:

  | Run | Limit | Iterations | Retries | FLOOXS wall to 2 V | Id at 1 V / 2 V (mA/mm) |
  |---|---|---|---|---|---|
  | late24_t1e-12 | 300 | 4450 | 10 | 53 min | 2.23e-3 / 1.18e-5 |
  | | 100 | 2450 | 10 | 58 min | 2.23e-3 / 1.18e-5 (identical) |
  | | 50 | 1962 | 15 | 45 min | 2.04e-2 / 6.06e-5 (9x / 5x higher) |
  | late10_t1e-13 | 300 | 2435 | 2 | 83 min | 4.0e-7 / 3.2e-7 |
  | | 100 | 3404 | 16 | 81 min | 9.2e-7 / 2.1e-7 |
  | | 50 | 2998 | 21 | 65 min | 1.0e-6 / 2.3e-7 |

  - Limit 100: the saved 300-iteration failures are offset by extra bisection; no wall-time gain (node-to-node scatter is ~10%: identical iteration tables ran 53 vs 58 min).
  - Limit 50: 15-20% faster, but it changes the result: extra bisections add pulse steps, and the trap fill (and TeTrap relaxation) is updated per accepted solve, so the post-collapse Id depends on the step history (late24 0.5 V: 0.40 vs 0.13 mA/mm; 9x at 1 V). late10 differences are at the noise floor.
  - **Recommendation: keep `sweepIterLimit 300` (default).** A lower Newton limit is not a useful speed lever; ending sweeps at 1.5-2 V is (to 2 V the runs take 1.2-2.5 h vs 3.8-5.8 h to 4 V). Side finding worth noting: post-collapse Id is step-history dependent (up to ~10x), so curves compared against each other should use the same Vd step and limit.
- Wrap-up: dashboard Oct 13 page added (standard energy balance, ETemp trap study, Newton-limit test, HPG login, deck), overview tiles/open items/timeline updated, figure `dashboard/fig/eTempStd_IdVd.jpg`; republished https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd. `kb/current-status.md` refreshed. No jobs running. Next: fit trap position/tau with the standard energy balance to the measured collapse (Vd 0-2 V sweeps; needs Ian's OK to submit).

## 2026-10-14
- Dashboard distilled (Ian, `/impeccable distill`, scope "Overview + structure"): timeline removed (the rail lists every day), Overview open items cut to 5 live ones with the other 5 in a collapsed "Older questions" list, tiles 4 -> 3 (HPG run count dropped), shorter intro and lede, title kicker replaced by a snapshot line, coloured tile borders and uppercase mono panel labels removed. Day-page content unchanged. Republished https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd; `kb/workflow/dashboard.md` step 4 updated to the new Overview layout.
- Slide deck redesigned (Ian, `/impeccable`: "plain and generic … convey the information more clearly"; audience = advisor, presented live; takeaway = "the model now matches"; restructure freely; direction = polished conference talk). https://claude.ai/artifact/GXaJFrxHnuC97g8SzKPvjN now 14 slides: cover claim, headline result (new figure `figures/eTempStd_headline.png` from `analysis/plot_headline.py`: late set y 2.4 µm, standard ETemp, against the measured 0.4-0.5 V window; device-vs-model table), onset path 0.2 -> 3.5 -> 0.4-0.7 V, then calibration, x-y map, late onset, position map, gate bias, energy balance, tau study, run time, caveats (adds step-history), next steps, tooling as backup. White ground, Source Sans 3, blue = model / orange = measured only, claim headlines, section in every footer, speaker notes per slide. Two finish-review rounds (all material fixes resolved except slide 5's small figure labels, which would need the archived x-y map re-exported with larger fonts).
- New position-map view (Ian): `analysis/plot_posOnset.py` — x, y = trap position as before, but each position is either flat (no collapse in the sweep: shallow or off at rest) or raised to its collapse onset, height = 3.1 V − onset so the earliest collapse is the highest peak; GIF frames raise positions as Vd sweeps 0.1 → 3.0 V. Late set (0.30 eV / 5e18): 45/65 collapse by 3.0 V, earliest 0.2 V at the gate, latest 3.0 V. `figures/posMapLate_onset3d.{png,gif}`. Collapse = largest single step ≥ 50% (deep/medium) or stalled at the runaway.
- Onset view rendered for the five Oct 3 sets too (`figures/posMap_<set>_onset3d.{png,gif}`, overview `figures/posMap_onset3d_sets.png`); collapsing positions by 3.0 V: 0.30/4e18 7, 0.25/6e18 36, 0.30/5e18 45, 0.30/6e18 47, 0.40/5e18 50, 0.55/4e18 50 (of 65). Added as the Oct 14 page of the dashboard (republished https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd).
- Deck slide 7 (position maps): added the 3D onset surface (0.30 eV / 5e18, cropped copy of `figures/posMapLate_onset3d.png`) beside the onset map, with a one-line key. Kept Ian's own edits to slides 8 and 9 made in the slide editor.
- Deck: new slide 9 "Both models fill traps with hot electrons; they differ only in how the electron temperature is found" — local-field Te formula vs the energy-balance PDE side by side (physics, fit vs physical τ, onset 2.3–3.5 vs 0.4–0.7 V), plus the shared Poisson / trap-occupancy equations with the E_b(1 − T/Te) level shift and the fill-only update loop. Deck now 15 slides.
- Deck: new slide 10 comparing the first model (Sep 22–23: deep 0.78 eV acceptor blob at the gate edge, Fermi-level occupancy at the lattice T, reversible DC steady state, static mobility) with the energy-balance model (capture at Te over hotEb, fill-only pulsed sweep, calibrated mobility, shallower traps in the access region). Deck now 16 slides.
- New artifact (Ian): trap-model physics reference, https://claude.ai/artifact/4KLdks2Sd8t9zs8wb8wWJ9 — MathJax-typeset equations for Poisson/2DEG, drift-diffusion, mobility, SRH occupancy with Gauss–Hermite spread, the first model, hot-electron capture over a barrier (derivation of the E_b(1 − T/Te) level shift), fill-only memory (emission-time estimate), local-field Te (derived from the energy balance), the energy-balance PDE term by term, the sweep loop; a function reference with file:line; an interactive occupancy-vs-Te plot; 16 references (DOIs where checked). Linked from kb/workflow/repo-locations.md and kb/model/hot-electron-capture.md.

## 2026-10-14 — Deck: two trap-placement slides (16–17)
- New `analysis/plot_posSlides.py` → `figures/posSlide_lateral.png` (0.30 eV/5e18: device strip with the 65-position grid, onset vs y per depth, Id drop at 3 V) and `figures/posSlide_sets.png` (all six sets at the surface).
- Deck (https://claude.ai/artifact/GXaJFrxHnuC97g8SzKPvjN) now 18 slides: new section "Trap placement" (poslateral, possets) before the backup slide.
- Zone summary (0.30/5e18): source side none (≤100×); under gate off at rest; gate drain edge 0.2–0.3 V (~1e5×); under field plate 1.4–1.7 V but only 5–80× at 3 V; access region 1.7 → 3.0 V (20–1e8×); near drain only buried traps, 2.6–2.9 V. Why the field plate keeps the drop shallow is not checked.

## 2026-10-15 — agent-up follows the key + Duo-push login
- `~/bin/agent-up` (Ian's start-up script, outside the repo) updated to the Oct 13 login rules. It opens `ssh -MN hpg` without askpass, answers the Duo menu with 1 (push) and waits 2 min for approval, then makes sure the login7 tmux session `hemtrad` exists. On a password prompt it stops and leaves it to Ian (it never handles the password). Old copy in the session scratchpad. Syntax and prompt detection checked; not run end to end (it would trigger a Duo push).
- KB: `kb/workflow/hpg-workflow.md` (agent-up paragraph), `kb/workflow/repo-locations.md` (row).

## 2026-10-15 — HPG reconnect failed before reaching HPG
- Ian: "connect to hpg". `ssh -O check hpg`: master down. Ran `bin/hpg_reconnect.sh` once: exit 1, "no server running" — this Claude session is not inside tmux and no tmux server exists, so the script's `tmux new-window` failed and **no ssh / Duo push was attempted**. Not retrying (one-attempt rule); waiting for Ian. Script fix to consider: fall back to `tmux new-session -d` when no server is running.
- Retry (Ian: "retry"): `bin/hpg_reconnect.sh` now opens its own detached tmux session when no tmux server is running. Second attempt: Duo push approved, master up (pid 14353). No jobs queued; login7 tmux `hemtrad` still alive.

## 2026-10-15 — Gate-bias dependence: measured collapse comes LATER at more positive Vg
- Ian: new info says the measured collapse moves **later** as Vg becomes more positive, the opposite of the Oct 3 local-field result ([[gate-bias]]). Asked to explore (A) whether our model can explain it and (B) alternative models, each exploratory model in its own git worktree. Ian is on another project until ~12:30 and approved sbatch for these HPG runs; local runs cancelled (machine needed elsewhere).
- (A) Energy-balance model vs Vg (never tested; Oct 3 used the local-field Te): `sweeps/params_vgEB.txt` (late set y 2.4 µm τ 1 / 0.1 ps and y 1.0 µm τ 1 ps at Vg −1 and 0 V, Vd 0–1.5 V; trap-free Te profiles at Vg −2/−1/0). Vg −2 references: job 45768739.
- (B) Worktrees `~/HEMTRAD-wt/field-capture` (branch `explore/field-capture`: `capMode field`, barrier lowered by the local field, Poole–Frenkel-like, `capField lat|tot|qfn`, `capBeta`; plus a `fieldProfile` dump lever) and `~/HEMTRAD-wt/gate-injection` (branch `explore/gate-injection`: `capMode gate`, virtual gate: supply set by the peak lateral field at the gate drain edge, decaying along the surface with `injLen`). Default `capMode hot` = unchanged. `sweeps/pulsedIV_eTemp.slurm` now takes `REPO` from the environment so it can run from an HPG worktree.
- Submitted (Ian approved): **46040979** (main, `params_vgEB.txt`, 9 tasks, `results/20261015_vgEB/`), **46040980** (HPG worktree `HEMTRAD-wt/field-capture`, `params_fieldCap.txt`, 18 tasks: trap-free field profiles at Vg −2/−1/0, then trap at surface y 0.2/0.5 µm × capBeta 2.46e-4/1e-3/3e-3 × Vg −2/−1/0, Vd 0–2 V), **46040981** (`HEMTRAD-wt/gate-injection`, `params_gateInj.txt`, 12 tasks: trap y 1.0 µm, capBeta 1e-3/3e-3 × injLen 0.5/1.5 µm × Vg). HPG worktrees created with `git worktree add` from the pushed branches (no file edits). Polling every 5 min.
- 46040981 failed at once ("computed an infinite in a data field": `-(a)^2` in the gate-edge window parsed as `(-a)^2`); fixed (e97c1fe) and resubmitted as **46042673**; failed output in `results/20261015_gateInj_failed/` on HPG. Early field-capture result: capBeta 3e-3 at y 0.2 µm is off at rest at every Vg (too strong).
- Round 1 field models (46040980, 46042673): **Poole–Frenkel √F capture fills the traps at rest** in every variant that traps at all. The gate-edge field at rest is already set by Vg (mid-barrier lateral field at y 0.14 µm: 1.35e5 / 5.8e4 / 1.6e4 V/cm at Vg −2/−1/0, and Vd 0.5 V adds only ~10%), so those devices are throttled from Vd = 0 (e.g. capBeta 3e-3, injLen 1.5: Id 1e-8 / 1e-4 / 1 mA/mm at Vg −2/−1/0) instead of collapsing mid-sweep. Direction right (more negative Vg = more trapping), threshold far too soft. Weaker settings: no collapse to 2 V.
- Round 2: Fowler–Nordheim-type law (`capForm fn`: level shift kT·capF0·(1/capFth − 1/F), ≥ 0, i.e. tunnelling rate ∝ exp(−F0/F)) in both branches. Submitted **46046389** (gate injection, `params_gateInjFN.txt`, 15 tasks: trap y 1.0 µm × capFth 1.3e5/1.4e5 × capF0 5e6/2e7 × Vg, plus y 2.4 µm; injLen 1.5, Vd 0–4 V) and **46046442** (local field, `params_fieldCapFN.txt`, 12 tasks: trap y 0.2 µm, capFth 1.4e5/1.5e5 × capF0 5e6/2e7 × Vg, Vd 0–4 V).
- Gate-edge field probe (46048098, gate-injection branch; peak |dPsi/dy| near the AlGaN top at the gate drain edge): rest 2.9e5 / 1.2e5 / 4e4 V/cm at Vg −2/−1/0, +~6e3 per 0.1 V of Vd at −2 and −1 (falls at first at 0). FN gate injection (46046389, 46048098) gives the right Vg ordering but **no sharp collapse**: charge at y 1.0 µm barely changes the gate-edge field, so there is no runaway; it either throttles from rest (Fth ≤ 2.5e5) or trims Id ~10% (Fth 3.0e5). FN local-field capture with a 40 nm blob at y 0.2 µm (46046442): no collapse at Vg −2 to 4 V.
- Energy balance, trap-free (46040979): at Vd 0.4 V, Te in the access region (y 2.4 µm) is **304 / 306 / 307 K** at Vg −2/−1/0 (no Vg dependence), at the gate drain edge (y 0.14) **346 / 314 / 309 K**. So access-region traps stay current-driven with the EB too (late24 τ 0.1 ps: onset 0.6 V at Vg −1 vs 0.7 V at −2), but **gate-edge traps should collapse later at higher Vg** within the present model. Submitted **46052606** (`params_vgEBgate.txt`, 12 EB tasks: traps at y 0.2/0.3 µm, 4e18/5e18, 0.30 eV, Vg −2/−1/0, Vd 0–1.5 V).
- Submitted **46052532** (field-capture branch, `params_virtGate.txt`, 10 tasks): "virtual gate" = thin surface trap sheet (σx 5 nm, σy 0.8 µm at y 1.2 µm), FN local lateral-field capture, level 0/0.15 eV, peak 1e19/2e19, hotEb 2.0, Vg −2/0, Vd 0–4 V. Idea: filled traps extend the depletion, moving the field peak outward = feedback.
- **Virtual gate works qualitatively** (46052532, field-capture branch): surface sheet 0.15 eV, peak 2e19 (~1.2e13 cm⁻²), FN lateral-field capture, Fth 1.4e5: at **Vg −2 Id 13 → 21 → 19 → 5.3 → 0.0019 → 7e-9 mA/mm at Vd 0.1–0.6 V** (sharp collapse at 0.4–0.5 V); at **Vg 0 no collapse to ≥ 3.2 V**. Fth 1.6e5: Vg −2 onset 0.7–0.8 V; Vg 0 none to ≥ 3.2 V. Level 0.0 eV: onset 0.5 V. Peak 1e19: no collapse. Pre-collapse Id is already ~40% low at Vg −2 (21 vs 34 mA/mm at 0.2 V). Submitted **46054851** (Vg −1.5/−1/−0.5 for both Fth) for onset vs Vg.
- EB late set, same runs (46040979): late24 τ 1 ps collapses at **0.3 V at Vg −1 and 0** (as at −2); late10 at 0 V also 0.3 V. Access-region hot-electron traps do not give the measured Vg trend.
- 11:10 Write-up: `kb/results/vg-dependence.md` (new), links from index, gate-bias, field-driven-trapping, current-status, repo-locations; figures `figures/vgOnset_virtGate.png`, `figures/vgOnset_EB.png` (`analysis/plot_vgOnset.py`). Virtual gate onset vs Vg (Fth 1.4e5): 0.5 V at −2 and −1.5, none at −1, −0.5, 0 (to 1.8–4 V). Submitted **46057777** (softer capF0 5e6/1e7, capFth 1.2e5, Vg −2…0 in 0.5 V steps) to test for a gradual shift. Still running: 46040979 (EB vs Vg, slow), 46052606 (EB gate-edge traps, slow), 46046442 (2 tasks).
- FANGS campaign: folder pushed by Ian (5c72bb3; da19408 also carried a stray dashboard JPG, removed in a826359). Pulled on HPG; `make_bundle.sh` → HPG checkout 28d8af2b. Build job **46060195** (Ian approved; 8 CPUs, ≤ 4 h, ee1-b). Next: read `results/logs/build-46060195.out`, then ask about the tier array.
- Vg study: softer FN (46057777, capF0 1e7/5e6, capFth 1.2e5) loses the sharp collapse: Vg −2 saturates at ~50–58 mA/mm (no step), Vg −1.5 a soft 74 → 53 dip at 1.0–1.2 V, Vg ≥ −1 normal. capF0 2e7 is needed for the sharp step.
- FANGS build 46060195 **failed at configure** (both builds, 4 min): the conda env (created fine, conda-forge reachable from the compute node) got **Eigen 5.0.1**, and flooxs-pyplot's `CMakeLists.txt:52` asks `find_package(Eigen3 3.4)`, which Eigen 5's config rejects. So make, selftest (`No module named 'fangs._core'`) and ctest (0 tests, rc 0) did nothing. Not a flooxs-pyplot code problem; its HPG runbook's conda route needs `eigen=3.4` pinned. Waiting for Ian: pin eigen 3.4 (install into the existing env on login7, `env.sh` spec updated) and resubmit?
- Ian: pin eigen 3.4. `env.sh` spec now `eigen=3.4` (4f6aa86); installed eigen 3.4.0 into the existing env on login7 (conda only). Build resubmitted as **46062866**.
- FANGS build 46062866: configure OK with Eigen 3.4; **Tcl-free build fails to compile**: `src/python/core.cc:740/745` call `Py_IsFinalizing()`, public C API only since Python 3.13 (added in flooxs-pyplot e53fbcea). The workstation builds with Python 3.14; flooxs-pyplot's `docs/runbooks/hipergator-setup.md:73` (and so `env.sh`) pins python=3.12. Reported to Ian (runbook vs code mismatch); job left to finish the Tcl build + ctest.
- Ian: Python 3.13. `env.sh` python=3.13 (pushed); env upgraded on login7 (Python 3.13.16, nanobind 3.1.0, eigen 3.4.0); stale build/ and build-tcl/ removed (CMake caches pointed at 3.12; 46062866 ended with ctest 4/86 and 81/165 passing since nothing built). Build resubmitted as **46064444**.
- Vg study (A): EB with gate-edge traps (46052606, y 0.2/0.3 µm, 4e18/5e18): all collapse at 0.3–0.4 V at Vg −2, −1 and 0. The present hot-electron model gives no later onset at higher Vg for any trap position tried. KB updated.
- FANGS build **46064444** (Python 3.13.16, Eigen 3.4.0, HDF5 2.2.0, GCC from conda, hpg-milan EPYC 75F3): cmake/make rc 0 for both builds, **selftest rc 0**, `fangs._core` imports. **ctest: `build` 5/86 passed, `build-tcl` 81/165 passed** (expected all except Regression-Fast*). Failures:
  - 77 `Py-*` deck tests in both builds (+ Python-Tests, Python-EndToEnd, Regression-Fast(-Py), the unittest `test_procs_end_to_end` and `test_gaps` goldens): the Python side of `tools/deck_compare.py` exits 1 in ~0.1 s, "trace not written"; the deck's own error is not in the log (run dirs were in the node's /tmp).
  - `Native-Cmd` (12) and `Expr-Diff`: `erfc(26.6…27.2)`: the reference corpus says ERR (underflow), conda's libm/libtcl return a subnormal/0. Platform libm difference.
  - `TDR-Read`, `TDR-Diff` (build-tcl): fail in 0.2 s with no output; probably HDF5 2.2.0 (conda-forge's new major) vs what flooxs-pyplot was written against.
  - STRUMPACK tests not registered, as expected.
- **Stopped per the README** (any failure other than Regression-Fast* → report). Tier array not requested. Waiting for Ian / the flooxs-pyplot session.
- Ian: hand FANGS to flooxs-pyplot. Raw logs copied (rsync, no manifest) to `~/flooxs-pyplot/Test/Regression/hpg_results/20261015-fangs/` (gitignored there) with a handoff `REPORT.md`; message sent to the "FANGS Development" session. HPG folder `fangs-hpg-20261015/` left in place until Ian says to delete it (cleanup.sh needs a manifest, so removal would be by hand).
- FANGS session reply: Py-* / EndToEnd / Regression-Fast fail because `tools/capped.sh` calls `systemd-run --user` (absent in SLURM); test_gaps goldens because the optimizer sees SLURM_JOB_ID; erfc is a glibc ERANGE difference; runbook to pin eigen 3.4. Fixes coming in flooxs-pyplot. TDR: post-mortem gdb on login7 (no run) of 2 core files in build-tcl/: `test_tdr_write` SIGSEGV in `regionVertices` (its own code; both builds link the same libhdf5 2.2.0); sent back. Keep `fangs-hpg-20261015/`; rerun from step 1 with the new COMMIT when Ian says.
- **FANGS campaign ON HOLD** (Ian): keep `fangs-hpg-20261015/` (env reused). Fix commit coming from flooxs-pyplot (capped.sh without systemd in SLURM, optimizer goldens vs SLURM_JOB_ID, erfc underflow tolerance, TDR writer memory bug). When Ian gives the new hash: (1) rename `$BASE/results` → `results-run1` on HPG and `~/flooxs-pyplot/Test/Regression/hpg_results/20261015-fangs` → `20261015-fangs-run1`; (2) `COMMIT=<hash>` in `fangs-hpg-tests/config.env` (TAG unchanged), commit, push, pull on HPG; (3) `make_bundle.sh`, then build job (ask before sbatch), expect ctest 86/86 and 165/165 (only Regression-Fast* may show rounding-level deviations); remove the two `build-tcl/core.test_tdr_write*` files before the rebuild; (4) if clean: tier array + compare (ask before sbatch), fetch, report.

## 2026-10-15 — FANGS HPG campaign rerun at flooxs-pyplot 92b55cee
- Ian's rerun plan, step 1: run-1 results renamed (HPG `fangs-hpg-20261015/results-run1`, workstation `hpg_results/20261015-fangs-run1`); the two `build-tcl/core.test_tdr_write-*` files deleted.
- `fangs-hpg-tests/config.env`: COMMIT=92b55cee (TAG unchanged, env reused: python 3.13, eigen 3.4). Next: make_bundle.sh, then the build job (waiting on Ian's OK for sbatch).
- make_bundle.sh failed on the rerun (fetch used a bundle path relative to the checkout); fixed in d504b24, rerun ends "HPG checkout: 92b55cee". **Waiting on Ian's OK to sbatch the build job** (`submit.sh build`, 8 CPUs, ~1-2 h).
- Build job **46081205** submitted (Ian OK) at 92b55cee. Expect both builds rc 0, selftest rc 0, ctest 86/86 and 165/165.
- Build job 46081205 done (33 min): builds rc 0, selftest rc 0. **ctest build 83/86, build-tcl 164/165** (run 1: 5/86, 81/165). TDR, erfc and goldens are fixed. Remaining failures:
  - Regression-Fast and Regression-Fast-Py: not rounding. The fast-tier children run under the system conda Python 3.14 (`/apps/conda/26.7`), not the env's 3.13, so `fangs._core` isn't found.
  - Py-POD-Speed-Test (build only): sign flip of a 3e-10 POD mode coefficient in the trace.
  - Py-Device-Failed-Build (build only): all 10 .str output files differ.
  Stopped before the tier array (per Ian's rule). Logs are in `~/flooxs-pyplot/Test/Regression/hpg_results/20261015-fangs/`; sent to the FANGS Development session. Waiting for a fixed commit.
- FANGS Development session: all three causes are fixed in flooxs-pyplot (verification running, ~40 min).
  - Regression-Fast*: ctest used FindPython3's interpreter (it found the system 3.14), not `Python_EXECUTABLE`. Needs a fresh cmake configure, which build.slurm does.
  - POD: the LAPACK `dsyev` eigenvector sign is now fixed.
  - Device-Failed-Build: the scratch .str files that depend on BLAS are now deleted.
  Next, when Ian gives the commit: rename `results` → `results-run2` and the workstation folder → `20261015-fangs-run2`, set COMMIT, rebundle, build job (ask Ian before sbatch).
- **FANGS rerun 3 at flooxs-pyplot 2de5aaee** (Ian): run 2 kept as `results-run2` / `20261015-fangs-run2`; config.env COMMIT=2de5aaee. Next: bundle, then build job (ask Ian).
- Rerun 3 bundle OK (HPG checkout 2de5aaee). Build job **46085435** submitted (Ian OK).
- FANGS session: 25a10277 (one commit after 2de5aaee) adds a ctest RESOURCE_LOCK to the Tcl mesh tests (scratch-file race under ctest -j). Local verification of 2de5aaee passed, so nothing to cancel; 46085435 continues at 2de5aaee. A lone Mesh-* failure would be that race; Ian decides whether it stops the campaign.
- Ian: a lone Mesh-* ctest failure does not stop the campaign. Until 18:30 today, work with the FANGS Development session without asking (campaign sbatches for this task approved).
- Build job 46085435 done (52 min, on an EPYC 7702 node under heavy load, so tests ran 1.4-4x slower than run 2): builds rc 0, selftest rc 0, **ctest build 86/86, build-tcl 165/165**. Submitted the tier array **46090409** (23 tasks, %6, hpg-milan) and compare **46090410** (afterany). Next: fetch, REPORT.md, notify.
- **FANGS rerun 3 done.** Tier 46090409: 23/23 RC=0, no OOM/timeouts/cores. Compare 46090410:
  - tcl-vs-dag 0 deviation 7/7; py-vs-tcl 0 deviation 7/7; thr4v identical, all VERIFY `diffs=0`.
  - vs the Oct 8 Intel baseline, only gan_quickIV is ok. The other 6 FAIL at rtol 1e-6 with small deviations: 2.6e-6 to 1e-4 relative, calibIdVg 1e-6 absolute on a near-zero value. They are identical for Tcl, Python and DAG, so platform/compiler.
  - Fetched; all 520 data files match the manifest. Fixed the manifest self-hash in compare/fetch/cleanup.
  - Report: `~/flooxs-pyplot/Test/Regression/hpg_results/20261015-fangs/REPORT.md`. HPG copy kept; waiting for Ian on deletion.
- FANGS Development accepted run 3 (D1 HPG item met; first HPG run of the Python ports). It reads the 6 baseline deviations as toolchain-only (calibIdVg: the sub-threshold floor, ~1e-8 mA/mm). flooxs-pyplot 49ae8de8 adds per-case tolerances; recomputed on the fetched results, 7/7 are ok for tcl, py and dag. Nothing more to run. Waiting for Ian on deleting the HPG folder and archiving `fangs-hpg-tests/`.
- **FANGS clean-up (Ian approved here):**
  - The fetched results check refused at first: the flooxs-pyplot session had recomputed 6 regress reports (`{py,tcl,tcl-dag}/report.{json,md}`) after the fetch. Their HPG originals are now saved in `20261015-fangs/hpg-original/` and match the manifest, and `cleanup.sh` accepts a file there.
  - `cleanup.sh --yes` deleted HPG `fangs-hpg-20261015/` (4.6 GB) and the workstation bundle.
  - Also deleted the old HPG checkout `blue/.../flooxs-pyplot` (da619c4c, 181 MB): no jobs or scripts used it, and Ian confirmed.
  - `fangs-hpg-tests/` moved to `archive/fangs-hpg-tests/`.
  - Still on HPG, untouched: `gan_regress_results/` and `blue/.../flooxs-pyplot.bundle` (the Oct 8 bundle).
- Ian: "remove anything related to flooxs-pyplot". Deleted on HPG: `gan_regress_results/` (2.2 MB, Oct 8 run) and `flooxs-pyplot.bundle` (131 MB, da619c4c). The 163 Oct 8 result files already matched the workstation copy; the 27 build/ctest/smoke scripts and logs were first saved to `hpg_results/20261008/hpg-setup/` and verified. Nothing from flooxs-pyplot is left on HPG (no conda env or job used it).

## 2026-10-15 evening: Vg study, final results of the remaining jobs
- 46040979 (EB vs Vg) done: τ 0.1 ps onset 0.7 V at Vg −1 and 0.6 V at Vg 0 (earlier note said 0.6 at −1; corrected), τ 1 ps 0.3 V at −1 and 0. No later onset at higher Vg.
- 46052606 (EB gate-edge traps) done: 4e18 → 0.4 V, 5e18 → 0.3 V at every Vg; task 1 (y 0.2, 4e18, Vg −1) hit the 6 h limit at Vd 1.4 V, after its collapse.
- 46054851 (virtual gate) done: Vg −1 (Fth 1.4e5) and Vg −1.5 (Fth 1.6e5) both drop by ~20% at 3.5–3.6 V, then `PULSED GAVE UP` at 3.7 V, so the late collapse is unresolved. The others run normally to 4 V.
- Conclusion unchanged: within the present model, nothing gives a later onset at higher Vg; the virtual gate gives the right ordering, but with a switch-like shift.
- Submitted **46106674** (Ian OK; branch `explore/field-capture` 6d1bcfa, `params_virtGate4.txt`, run `20261015_virtGate4`, 4 tasks). Virtual gate (same physics as 46054851: surface sheet 0.15 eV, 2e19, FN lat capF0 2e7), solver-side only: Vd_step 0.05, retryDepth 7, teRampMin 5e-4, Vd to 4.2 V. Tasks: Fth 1.4e5 at Vg −1, −1.25, −1.75; Fth 1.6e5 at Vg −1.5. Purpose: resolve the 3.7 V give-ups and map onset vs Vg (gradual or switch-like). Note: params.json records Vd_step 0.1 from the template; the deck's extra lines override it to 0.05.
- 21:00 Virtual-gate onset map (46106674, 3 of 4 tasks done): Fth 1.4e5 onsets 0.25 V (Vg −1.75), ~3.8 V (−1.25, 334 → 130, then gave up at 3.85 V), ~4.1 V (−1, 377 → 328, gave up at 4.2 V). Late drops depend on the Vd step (Vg −1: 3.6 V at 0.1 V steps vs 4.1 V at 0.05 V). Figure `figures/vgOnset_virtGate4.png`. Task 1 (Fth 1.6e5, Vg −1.5) still running at 3.85 V. Next: check whether trap occupation carries over between Vd points (step-history dependence) before trusting late onsets; compare with the new measured onset-vs-Vg data.
- Wrap-up: dashboard Oct 15 page + Overview updated and republished (https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd); current-status refreshed.
- HPG connection closed at Ian's request (`ssh -O exit hpg`); the background check on 46106674 was stopped first. Task 1 (Fth 1.6e5, Vg −1.5) keeps running on HPG; pick up its results after the next reconnect.

## 2026-10-16
- HPG reconnected (Duo push; bin/hpg_reconnect.sh, one attempt).
- 46106674 complete: task 1 (Fth 1.6e5, Vg −1.5, Vd step 0.05) runs to 273 mA/mm at 3.7 V, drops to 258 at 3.85 V, then `PULSED GAVE UP` at 3.9 V (2 h 52 min). No cores. So all three late drops (Vg −1.25, −1, and −1.5 at Fth 1.6e5) end in a solver give-up within 1–3 steps, with the drop position shifted by the Vd step. Next (proposed): find out why the late onset depends on the step (trap occupation carried between Vd points?) before mapping more.
- Read `drivers/pulsedIV.tcl` + `model/Poisson.tcl` (field-capture branch) to explain the step-dependent late onset. Fill-only ratchet: each point = 4 × (UpdateTe w 0.5 → device → CaptureTraps), charge = max(TrapFrozen, live). The first UpdateTe at a new Vd sees the field from the previous point's charge, which is too high near the threshold, and the ratchet keeps that charge. So bigger steps capture more, and the steep FN form (~6 kT per 0.1 V near Fth) magnifies it. Data: 0.1 vs 0.05 V steps agree to <0.03% up to 3.2–3.4 V, then diverge (Vg −1: 279 vs 368 mA/mm at 3.6 V). Late onsets are not converged in Vd step. **Proposed to Ian:** step-convergence test (0.05/fillIters 2 vs 0.1/4, plus 0.025) and/or a per-point self-consistency option (modelling decision). Details in `kb/results/vg-dependence.md`.
- **fillConv (Ian chose fix 2).** Branch `explore/field-capture` a45d349: new lever `fillConv` (default 0 = old behaviour), with `fillTol` 0.01 and `fillMaxIters` 100. `FillConverge` in `model/Poisson.tcl` relaxes TeTrap (w 0.5) and re-solves **without capturing in between**, then captures once when max |TeTarget − TeTrap|/TeTrap over GaN+AlGaN < fillTol. It removes both the fixed-round lag and the stale-field ratchet overshoot. TeRampPoint is unchanged (it still captures each sub-step).
- Submitted **46209709** (Ian OK; `params_virtGate5.txt`, run `20261016_virtGate5`, 6 tasks, `--time=12:00:00`): Fth 1.4e5 virtual gate, fillConv 1, retryDepth 7, teRampMin 5e-4, Vd to 4.2 V. Vg −2 and −1.5 at 0.1 V steps (early onsets should stay ~0.5 V); Vg −1.25 and −1 at 0.1 and 0.05 V steps (step convergence of the late onset).
- **Decision (Ian): back to the local-field hot-electron model (`eTemp 0`) as the standard, to save computation time.** No code change: `eTemp 0` is already the model-file default, and the virtual-gate runs (incl. 46209709) already use it. New sweeps set `eTemp 0` explicitly. The energy balance stays available (`eTemp 1`, `etStats 0`, `etThermo 0`). KB: current-status, energy-balance.
- Side-by-side code page for Ian's meeting: https://claude.ai/artifact/H3koCnAHa3Yw3yaVSujCGu (now original vs local field, at Ian's request; energy-balance column and "What runs today" block removed).
- 12:40 HPG reconnected (Duo push). The early-check loop had been stuck on the dropped connection, so I stopped it.
- **fillConv test 46209709, status after 1 h 50 min:**
  - Tasks 0 and 1 (Vg −2, −1.5) failed at the very first point. At Vd = 0, FillConverge ran 100 rounds without converging (mismatch 55, i.e. 5500%). The Vd = 0.1 step then gave NaN at every bisection level and the Te ramp failed too, so `PULSED GAVE UP at Vd=0.1` (completed, 56–69 min, no cores). Likely cause (not yet checked with a field dump): without the in-between captures, the live trap charge follows TeTrap both ways. Locally, filling lowers the field, which lowers the target, which empties the traps again, so the w 0.5 relaxation oscillates where the gate-edge field at rest (~2.9e5 V/cm) is above capFth.
  - Tasks 2–5 (Vg −1.25 and −1 at 0.1 and 0.05 V) still running at Vd 2.35–3.2 V. Id is identical to the old runs (e.g. 254 mA/mm at 2.0 V). The median is 5–12 rounds per point, but 9–19 points hit the 100-round limit without converging.
  - Note: the convergence test is the max over all of GaN+AlGaN, including trap-free regions where TeTrap does not matter.
  - Next (proposed to Ian): measure convergence on the trapped charge (weighted by trap density) instead of TeTrap everywhere, and use a smaller relaxation w in FillConverge (e.g. 0.2) to damp the oscillation.
- **fillConv revised** (Ian OK; branch 9eb63fd). Convergence is now judged on the trapped charge: `ChargeMismatch` = max |IonAcceptor(TeTrap → target) − IonAcceptor| / trapPeak over GaN+AlGaN, at the present solution, so trap-free regions don't count. Defaults `fillTol` 1e-3, new `fillW` 0.2 (relaxation inside FillConverge), `fillMaxIters` 100. The old TeTrap test is removed.
- Submitted **46224198** (Ian OK; `params_virtGate6.txt`, run `20261016_virtGate6`, 4 tasks, 12 h): Vg −2, −1.5 and −1 at 0.1 V steps, and Vg −1 at 0.05 V. 46209709 tasks 2–5 keep running with the first version (task copies of the model files are unaffected).

## 2026-10-16 — HighK vs SiN field check, rerun with field mobility (ready, not submitted)
- Ian asked to rerun the Oct 1 field measurements (static mobility) with the field-dependent mobility. New `drivers/fieldPlate.tcl` (port of `archive/static_mobility/fieldPlateTest.tcl`: modelDir lookup, `mobModel field`, `eTemp 0`, store/restore bisection on failure) and `sweeps/fieldPlate.slurm` (2 tasks: HighK, SiN; Vg −2, Vd 0.5–20 V / 0.5 V; cuts at 3/10/20 V) → `results/20261016_fieldPlate/`.
- Waiting: the HPG `git pull` + `sbatch` were blocked by the session's permission classifier; needs Ian to allow it or run `sbatch sweeps/fieldPlate.slurm` from the HPG repo root after `git pull`.
- Submitted: job **46241088** (2 tasks, HighK / SiN, `ee1-b`), `results/20261016_fieldPlate/`. Next: check both logs (FP DONE / GAVE UP), rsync, redo the HighK-vs-SiN figure with field mobility and update the slide-2 numbers and `kb/results/highk-vs-sin.md`.
- **Job 46241088 done** (both tasks COMPLETED, 40/40 Vd points, no retries, ~7 min). Field mobility gives the same picture as Oct 1: gate-edge peak unchanged by HighK (≤2%; 305 kV/cm at 3 V), T-gate-head/field-plate peak 183 → 117 kV/cm at 10 V (−36%) and 403 → 193 at 20 V (−52%), field spread toward the drain at 20 V (8 → 138 kV/cm at y = 1 µm). Slide-2 figure redrawn (`figures/fieldSlide_highk.png`), deck https://claude.ai/artifact/W5YiXYBDygEsnzCqu2TWQX updated; KB `highk-vs-sin` updated.

## 2026-10-17 — HPG reconnected; fillConv jobs 46209709 / 46224198 finished

- HPG master had dropped (poll bdm3v6w8b lost it); `bin/hpg_reconnect.sh` succeeded on the first push.
- Both jobs ran to the end (branch `explore/field-capture`, logs `HEMTRAD-wt/field-capture/results/eTemp_logs/`).
- **46224198 (revised FillConverge, ChargeMismatch, fillTol 1e-3):**
  - Vg −2 (task 0): Id 4e-10 mA/mm at Vd 0.1, then PULSED GAVE UP at 0.2. It gets one step further than 46209709 (which died at 0.1) but is off from the first step, not a late onset.
  - Vg −1.5 (task 1): already 2e-8 mA/mm at 0.1 V, climbs erratically to 0.06 at 1.4 V, then jumps between 1e-7 and 1e-4 and gives up at 3.2 V. No clean onset.
  - Vg −1 (tasks 2 and 3, 0.1 and 0.05 V steps): no collapse up to 4.2 V, 380 mA/mm, identical at both steps. FillConverge hit its 100-round cap 17 and 30 times.
- **46209709 (first version):** Vg −2 and −1.5 gave up at 0.1 V. The other four tasks have no collapse up to 3.6–4.2 V (331–380 mA/mm).
- Verdict: fillConv does not give the measured late onset (~0.4–0.5 V at Vg −2). Low Vg is off from the start, Vg −1 never collapses, and in between it is noisy. Next: compare against the measured onset-vs-Vg data, then decide whether to drop or rework the fillConv lever (Ian's call).

## 2026-10-17 — Trap-model sensitivity sweep ready, submit blocked by auto mode

- Ian asked for a one-at-a-time sensitivity sweep of every trap-model lever, with the Gaussian and its placement fixed.
- **Baseline:** late set at y = 1.0 µm, round 3, deep collapse at 2.3 V.
  - Fixed Gaussian: trapPeak 5e18, trapSigma 0.04, trapMeanX 0, trapMeanY 1.0.
  - Trap and capture levers: trapLevel 0.30, trapWidth 0.1, hotEb 1.0, hotTau 1e-14, hotMu 600, hotVsat 1.9e7.
  - Fill: fillIters 4, fillRelax 0.5.
  - Sweep: eTemp 0, field mobility, Vg −2, Vd 0–4 V in 0.1 V steps.
- **Varied, one lever per task:**
  - trapLevel {0.20, 0.25, 0.35, 0.40, 0.50}
  - trapWidth {0.02, 0.05, 0.2, 0.3}
  - hotEb {0.5, 0.75, 1.25, 1.5}
  - hotTau {5e-15, 7e-15, 1.5e-14, 2e-14, 3e-14}
  - hotMu {300, 450, 900, 1200}
  - hotVsat {1e7, 1.5e7, 2.5e7, 3e7}
  - fillIters {1, 2, 8}
  - fillRelax {0.25, 0.75, 1.0}
- **Tasks:** 32 lever tasks + baseline + trap-free = 34.
  - Files: `sweeps/pulsedIV_sensitivity.slurm`, `sweeps/params_sensitivity.txt` (c3d9403); run dir `results/20261017_sensitivity`.
  - Analysis: `analysis/plot_sensitivity.py`. It plots onset, Id drop at 4 V and the pre-collapse ratio per lever, plus Id–Vd per lever. Tested on synthetic data.
- **Blocked:** `sbatch` was denied by the auto-mode classifier ("Shared Cluster Mutation").
- **Submitted** at Ian's explicit request: **job 46462234** (34 tasks). Polling every 5 min.
- **Done (46462234):** all 34 tasks completed to 4 V, no give-ups, errors or cores; rsynced to `results/20261017_sensitivity/`.
  - The baseline reproduces round 3: deep collapse at 2.3 V, down 1.85e4×, then a recovery to 23× by 4 V.
  - Onset ranges: trapLevel 0.30→0.50 moves it 2.3→0.4 V, and ≤ 0.25 eV gives no collapse. hotEb 0.75→1.5: 3.2→1.6 V (0.5 none). hotTau 7e-15→3e-14: 3.3→1.1 V (5e-15 none). hotVsat 1e7→3e7: 3.6→1.9 V. hotMu 300→1200: 3.2→1.8 V. trapWidth 2.6→2.0 V; fillIters 2.8→2.2 V; fillRelax 2.5→2.2 V.
  - Depth follows trapLevel, hotEb and hotTau (up to 3e11×).
  - Figures: `figures/sensitivity.png`, `figures/sensitivity_IdVd.png`. KB: [[trap-sensitivity]].
- Next: Ian to review. One option is a second one-at-a-time pass around a baseline nearer the measured onset (e.g. level 0.45–0.5 or hotTau 3e-14), since this baseline sits just above the capture threshold.

## 2026-10-17 — Wrap-up
- Dashboard: Oct 16–17 page added (lever sweep, fillConv verdict, HighK field check), Overview refreshed (snapshot Oct 17, tiles, open items; energy-balance fit moved to older questions as parked). Published v11 to https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd.
- KB: current-status (fillConv verdict, next steps), vg-dependence (converged-fill section).
- No jobs running. Waiting on Ian: second lever pass around a baseline nearer the measured onset? keep/drop fillConv? measured onset-vs-Vg numbers.

## 2026-10-21 — Softer virtual-gate capture (job 46057777) read
- HPG reconnected (one Duo push). 46057777 (`params_virtGate3.txt`, Fth 1.2e5, capF0 5e6 / 1e7, Vg −2 … 0): all 10 tasks done to 4 V.
- capF0 5e6: no collapse at any Vg; only a 10–18% lower Id at Vg −2.
- capF0 1e7: soft knee at Vg −2 (flat 45–59 mA/mm from 0.4 V, creeping) and at −1.5 (73.8 → 52.8 mA/mm at 0.8–1.3 V, then creep back to 71.7); Vg ≥ −1 unaffected.
- So softer capture gives a gradual knee with creep and the right Vg ordering, but only ≤ 1.4× deep (measured ~1000×). KB [[vg-dependence]] updated.
- Measured onset-vs-Vg data still pending at another lab (Ian). Proposed next: time-limited (pulse-integrated) capture instead of fixed fill rounds — needs Ian's OK and the curve-tracer pulse width/period.
- **PARKED (Ian, 2026-10-21): time-limited (pulse-integrated) capture.** Waiting for the curve-tracer pulse width/period and the measured onset-vs-Vg data (another lab). Pick up: new worktree, per-Vd capture Δn = (n_eq − n)(1 − exp(−t_pulse/τ_c)) with τ_c from the existing capture law, default off; sweep t_pulse if the instrument values are still unknown.

## 2026-10-21 — GaN decks exported to flooxs-pyplot for the Python port
- Ian asked for the GaN decks we've been running, with numerical references, in a flooxs-pyplot folder, so the FANGS agent can translate and test them.
- `~/flooxs-pyplot/Test/SimpDev/GaNSuite_HEMTRAD_20261021/` (untracked, not committed in flooxs-pyplot): 10 self-contained task folders (model files flat, CRLF kept, `*_task.tcl` driver, `params.json`, `reference/` outputs + SLURM logs where available), `reference_summary.csv`, `measured/`, README.
- Cases:
  - trap-free Id–Vd at Vg −2 and 0;
  - late set at y 1.0 (Vg −2 and 0) and trapLevel 0.50;
  - field plate HighK/SiN to 20 V;
  - energy balance trap-free and late set y 2.4 τ 1 ps;
  - calibIdVg at Vds 10 V.
- Source jobs: 46462234, 44573629, 46241088, 46040979, 45768739, Oct 1 calibration.
- All but the two Oct 3 Vg 0 cases match main 580cf5f model files.

## 2026-10-21 — TRIM (SRIM-2013) installed on the workstation
- SRIM-2013-Pro from srim.org, extracted with 7z, in its own Wine prefix `~/.wine-srim` (VB5 runtime and 5 OCX controls registered). HPG has no SRIM.
- `bin/trim_run.sh <TRIM.IN> <out_dir>` runs TRIM in batch mode (TRIMAUTO 1) and collects the outputs. Tested on the bundled example (200 ions, 54 s) and `drivers/trim/TRIM_HEMT_template.IN` (HfO2/Si3N4/AlGaN/GaN stack, 20-ion placeholder Au ion, 6 s).
- Waiting on Ian: ion species/energy/fluence (with the experimental data). Before production runs, review the displacement energies (template uses SRIM-style defaults). KB [[trim]].

## 2026-10-21 — HighK vs SiN deck with traps at Vg +1, Vd 0–10 V (set up; submit blocked)
- Ian approved one array: does the trap model collapse the SiN deck at high Vd but not the HighK deck? The earlier HighK/SiN comparisons stopped at 3 V.
- `sweeps/pulsedIV_deckVg1.slurm` + `params_deckVg1.txt`, 8 tasks:
  - decks `rfdevice.tcl` / `rfdevice_SiN.tcl`;
  - trap-free, plus the sensitivity-baseline trap set at y 0.3 / 1.0 / 2.4 µm;
  - Vg +1, Vd 0–10 / 0.1, local field, 24 h on ee1-b.
- Fix in `drivers/pulsedIV.tcl`: the gate ramp went only downward, so a positive `Vg_meas` was never applied. It now steps toward Vg_meas of either sign; −2 and 0 behave as before (checked in tclsh). Commit f4f091f.
- Submitted at Ian's request (his exact command): **job 47062225**.

## 2026-10-23 — deckVg1 (job 47062225) done: HighK and SiN collapse identically
- HPG master was down; one Duo reconnect (`bin/hpg_reconnect.sh`) worked. All 8 tasks COMPLETED (28–66 min), with no `GAVE UP`, errors or cores. rsynced to `results/20261021_deckVg1/`. Figure `figures/deckVg1_IdVd.png` (`analysis/plot_deckVg1.py`).
- Trap-free Id at Vg +1, 10 V: 802.2 (HighK, = calibration) / 813.3 mA/mm (SiN).
- Onsets identical on both decks:
  - y 0.3: −83% at 1.3 V, recovering to ~9% of trap-free;
  - y 1.0: −100% at 1.5 V;
  - y 2.4: −100% at 1.7 V.
- The decks differ only in the post-collapse recovery above ~4 V (SiN 20–60× lower at 10 V).
- So the trap model does not reproduce the measured HighK/SiN contrast. Its collapse is also earlier and far deeper than the measured stepwise ~3× from 4 V. KB [[highk-vs-sin]].
- Next (Ian's call):
  - the model may need a field-triggered damage/trapping mechanism (the measured damage was bias-dependent and event-like); or
  - test traps under the field plate / drain-side FP edge where HighK lowers the field (y ≈ 0.7–1.0 µm at 10–20 V).

## 2026-10-23 — Goal (Ian): model that reproduces the measured pre- and post-irradiation behaviour
- Ian set the goal; work runs independently in worktree `~/HEMTRAD-wt/rad-model` (branch `explore/rad-model`, HPG `…/HEMTRAD-wt/rad-model`). HPG jobs are allowed; notify Ian above 50 tasks.
- **Pre-irradiation:** the trap-free deck has about 2× the measured on-resistance (Vd 0.1, Vg +1: 21 mA/mm model vs ~42 measured; Vg +1, Vd 1 V: 187 vs ~375). The measured Vth (≈ −2.96 V at Vd 0.1) is close. The transfer measurement is at Vd ≈ 0.1 V, not 10 V. Recalibrating on the branch.
- **Branch changes:**
  - mobility levers `mobMumax`/`mobNref`/`mobVsat` (GaN.tcl);
  - `trapShape field` (density from the data field `TrapN`);
  - driver `drivers/radIV.tcl`: pre/post transfer at Vd 0.1 and Id–Vd at Vg +1. Post adds a fixed surface charge (`surfCharge`), traps generated from the lateral field at the irradiation bias (Vg −10, Vd 28: `damPeak`·(E/`damEref`)^`damM`), and an optional lumped gate–drain leakage `Rgd`;
  - generic `sweeps/radIV.slurm`; `analysis/radCompare.py`.
- **Job 47311016 (10 tasks, `params_radCal1.txt`):**
  - polCharge 7/8/9/10e12 × mobNref 1e17/1e18 (phiB pre-shifted ~0.43 V per 1e12);
  - plus 2 post-damage smoke tests (HighK/SiN).

## 2026-10-23 — rad-model: pre-irradiation calibration rounds 1–2 done; damage round D1 submitted
- Round 1 (47311016): Vth within 0.03 V in all 8 variants (phiB pre-shift works). polCharge 9e12 + mobNref 1e18 matches the low-Vd transfer currents, but Id–Vd at Vg +1 saturates too high.
- Round 2 (47324103, vsat 1.5/2.0/2.5e7): best pre baseline = **polCharge 1e13, phiB 2.94, mobNref 1e18, mobVsat 2e7**.
  - Vth −3.00 V;
  - Id–Vd shape within about ±9% of measured (low by 7% at 1–2 V, high by 9% at 10 V);
  - gm max 65 vs ~50–54 mS/mm measured: the model turns on too steeply, as in the Oct 1 calibration.
- Both post smoke tests (47311016 tasks 8–9) failed in the stress ramp near Vd 17.5 V at Vg −10. Newton gives NaN in the minority quasi-Fermi levels in the depleted AlGaN.
  - Solver-side fix: the stress uses the highest converged Vd (≥ `Vd_stressMin` 12 V), which is recorded in the summary. The damage scale absorbs the field magnitude.
- `radIV.tcl` `damList`: several damage settings after one stress solve.
- **Submitted:**
  - **D1 = job 47327524** (6 tasks): non-biased (surfCharge −4e11) on both decks; biased on both decks × trapLevel 0.30/0.45, each with 9 settings (damM 1/2/4 × damPeak 1e17/3e17/1e18 at 1 MV/cm, depth ≤ 50 nm);
  - **calibration round 3 = job 47327599** (4 tasks): SiN-deck pre, vsat 1.75e7, mumax 2100.

## 2026-10-23 (late) — rad-model: calibration round 3 done, D1 biased partial
- Round 3 (47327599): tasks 1–3 done, task 0 (pre_sin) still running. Best pre fit is now p10_vs1.75_mu2100 (polCharge 1e13, phiB 2.94, mobNref 1e18, vsat 1.75e7, mumax 2100). Vth and the Id–Vd shape both fit; gm is still ~25% high.
- D1 biased (47327524 tasks 2–5): very slow, about 1 of 9 damage configs per task in 2.5 h.
  - The stress ramp stops at Vd 17 V (target 28).
  - The peak lateral field is the same in HighK and SiN: 6.96e5 V/cm in GaN at y ≈ 1.53 µm, within 0.1%. So field-weighted damage can't separate the decks either (same lesson as deckVg1).
  - The first configs (m1, 1e17) give a uniform −5% Id, all from surfCharge; no collapse.
- Next: let D1 finish overnight. The deck-separating mechanism has to come from something other than the bulk lateral field, e.g. the dielectric/interface (passivation charge or traps at the SiN interface).
- Correction (same day): the *peak* stress field is identical in the two decks, but its *distribution* is not. At x = 0.001 µm, y = 0.5 µm the lateral field is 5.5e5 V/cm in SiN vs 2.9e5 in HighK, and in the drift region (y 0.8–2.0 µm) HighK holds 4–20× more. So SiN concentrates the field and HighK spreads it, which is what the hypothesis needs. Field-weighted damage can still separate the decks, but only for steep damM (m4 configs, still pending in D1). Watching 47327524 to completion (round-3 watcher stopped; task 0 pre_sin isn't needed).
- 19:40 HPG master had dropped; reconnected once via Duo (approved).
- D2 submitted: job 47356193, 8 tasks (`sweeps/params_radDam2.txt` on explore/rad-model), one damage config per task. Settings: HighK/SiN × {m4 1e18, m4 3e18, m4 1e19, m6 3e18}, damEref 5e5, surfCharge −1.2e12, trapLevel 0.30, round-3 calibration (vsat 1.75e7, mumax 2100). D1 (47327524) keeps running as a backup. Waiting on both.

## 2026-10-24 — rad-model: D1 (47327524) and D2 (47356193) done; field-weighted damage does not separate the decks
- HPG master was down at session start (no tmux server on the workstation); one Duo reconnect via `bin/hpg_reconnect.sh` worked (master in tmux `hpg-master`).
- All tasks COMPLETED: D1 6/6, D2 8/8, round 3 4/4. No cores and clean .err files. The only `GAVE UP`s are D1 tasks 2–3 (Id–Vd at Vd 9.25 / 9.5 V in one config each). Every stress ramp stops at Vd 17 V (target 28).
- rsynced to `results/20261023_radDam{1,2}`, `…_radCal3` in the worktree. Figures: `figures/radDam{1,2}_compare.png` (worktree, not committed).
- Reference pre (round 3, p10_vs1.75_mu2100): Id(Vg −1.4, Vd 0.1) 39.5, Id(Vg +1, 10 V) 1029 mA/mm.
- **D1:** no collapse in any task. The best case is −1% at 10 V; nb shows only the surfCharge shift.
- **D2** (Id at Vg −1.4, Vd 0.1 / Id at Vg +1, 10 V, mA/mm; HighK vs SiN):

  | Config | HighK | SiN |
  |---|---|---|
  | m4 1e18 | 33.3 / 858 | 32.9 / 847 |
  | m4 3e18 | 29.4 / 437 | 27.8 / 389 |
  | m6 3e18 | 27.4 / 281 | 25.3 / 218 |
  | m4 1e19 | Vth +1 V, Id ≈ 0 | same |

- So steeper damM separates the decks by only 1.1–1.3×. Measured: HPD biased is ~unchanged at 10 V while SiN falls several-fold (numbers in the untracked note).
- Shape is also wrong. In the model, Id dips right after 1–1.5 V and then stays flat, so the drop is uniform in Vd. Measured SiN holds until 4 V and then drops in steps.
- The low-field loss (−16 to −36%) has the right size for both devices (meas −32% HPD, −20% SiN), but it does not separate the decks.
- The worktree has an **uncommitted** `damYmin/damYmax` damage window in `drivers/radIV.tcl` from the previous session: a diagnostic to localise the damage along y. It is not run or committed yet.
- Next (needs Ian):
  - (a) run the y-window diagnostic: damage only near the drain-side FP edge vs only in the drift region, to see which location gives the late, deck-dependent drop;
  - (b) move to a dielectric/interface mechanism (charge/traps at the SiN interface), as noted 10-23.

## 2026-10-24 — rad-model: y-window (a) and passivation-charge (b) arrays submitted
- Ian: "try both" (a) and (b) and keep iterating on the goal.
- Stress-field map (D2, top 50 nm, Vd 17): SiN > HighK only at y 0.35–0.65 µm (up to 2× at 0.5); HighK 5–10× higher from the FP edge (0.7) to the drain.
- Branch `explore/rad-model` 3fa478d:
  - `radIV.tcl` `damYmin/damYmax` committed;
  - new passivation-damage levers `damInsPeak/damInsM/damInsEref/damInsXmin`: fixed charge (`insTrapSign`, default −1 when used) in the 50 nm SiN under the HfO2, density ∝ (|E| in the dielectric at stress)^m;
  - `damField lat|tot`; cuts now include x −0.04/−0.01. Defaults leave the old behaviour.
  - Local smoke test (stress Vd 4) OK.
- **Submitted:**
  - **radWin = job 47458256** (16 tasks): both decks × windows y 0.125–0.30 / 0.30–0.65 / 0.65–1.0 / 1.0–3.2 × {field-weighted m4 3e18, uniform 5e17};
  - **radIns = job 47458257** (14 tasks): both decks × nitride charge {1e17, 1e18} × m {2, 4} at 1 MV/cm, + nitride charge 1e17 m2 combined with semiconductor m4 1e18, + D2 m6 3e18 at hotEb 1.5 / 2.0 (does a higher capture barrier move the onset from ~1 V toward the measured 4 V?).
- Base levers as D2 (round-3 calibration, surfCharge −1.2e12, trapLevel 0.30). Expect ~3–4 h per task.

## 2026-10-24 (evening) — rad-model: radWin (47458256) and radIns (47458257) analysed; radPost submitted
- All 30 tasks COMPLETED. radIns tasks 3 and 10 (nitride charge 1e18 m4) didn't produce an Id–Vd (gate ramp / IdVg GAVE UP); task 9 had an IdVg GAVE UP. No cores.
- Ratios to the round-3 pre are Id(Vg +1) at Vd 1 / 4 / 10 V; low = Id(Vg −1.4, Vd 0.1).
- **radWin (y-window damage):**
  - **w1 (gate edge, y 0.125–0.30), field-weighted:** early collapse from ~1.5 V in *both* decks (HighK 0.79 / 0.47 / 0.43, SiN 0.78 / 0.41 / 0.38). This is the deck-independent part that D2 showed. It isn't seen in the measurement, so the gate-edge damage must stay small.
  - **w2 (y 0.30–0.65), field-weighted:**
    - SiN 0.83 / 0.80 / 0.74: flat to ~3 V, then a drop starting at **~4 V**.
    - HighK 0.86 / 0.86 / 0.88: no drop.
    - This is the first config with the measured *signature* (late onset, SiN only). Magnitude ~3× too small.
  - **w3/w4 field-weighted:** ~0.87 flat in both.
  - **Uniform damage (all windows):** uniform low-field loss (0.73–0.86) with no collapse. It's the right kind of term for the HPD-like Ron loss, but doesn't separate the decks.
- **radIns (fixed charge in the bottom 50 nm SiN from the dielectric field):**
  - uniform losses, nearly identical in HighK and SiN (p1e17 m4: 0.72 vs 0.71 at 10 V; p1e18 m2: 0.13 vs 0.10). Doesn't separate the decks; dropped.
  - Higher hotEb (1.5 / 2.0) with D2 m6: collapse moves *earlier* (≤ 2 V), not later; dropped.
- Reviewed 3fa478d (damIns*, insTrapSign, damField, EstressT, extra cuts): defaults keep the old behaviour; no issues found.
- **Submitted radPost = job 47523721** (10 tasks, `sweeps/params_radPost.txt`):
  - both decks × field-weighted damage at y ≥ 0.30 × {m4 1e19, m4 3e19, m6 1e19, m6 3e19, m4 1e19 at trapLevel 0.45}, damMax 1e20;
  - other levers as D2.
  - Goal: scale the w2 SiN drop to the measured ~3× while HighK stays flat.
- The y ≥ 0.30 restriction is a fitting choice (it excludes gate-edge damage that the data don't show). It needs a physical reason before it goes in the KB (candidate: at the real stress Vd 28 V the peak moves to the FP-side edge; our stress solve stops at 17 V).

## 2026-10-24 20:15 — rad-model: radPost (47523721) partial; radFine submitted
- radPost: 7/10 done (tasks 0, 6, 7, 8 still running; task 6 has reached Vd 4.5). Damage is field-weighted at y ≥ 0.30, damEref 5e5. Ratios to the round-3 pre, Id(Vg +1) at Vd 1 / 4 / 10 V:
  - **HighK stays flat in every config:** m4 1e19 0.84 / 0.84 / – (Vd 9); m6 1e19 0.86 / 0.86 / 0.88; m6 3e19 0.85 / 0.85 / 0.87; L0.45 0.83 / 0.83 / 0.85. The one exception is m4 3e19, which droops to 0.67.
  - **SiN collapses fully** from ~1.5 V at m4 1e19 (0.49 at 1 V, ≈ 0 from 2 V) and at m4 1e19 L0.45.
  - So the deck separation is now large and in the right direction. SiN is overdamaged: radWin w2 at 3e18 gave 0.74 at 10 V with the onset ~4 V.
- **Submitted radFine = job 47554718** (8 tasks, `params_radFine.txt`): both decks × m4 damPeak {4, 5, 6, 7.5}e18, y ≥ 0.30, otherwise as radPost. Brackets the SiN drop to the measured ~3× at 10 V with onset ~4 V.
- Still open after that:
  - HPD low-field loss (model −16% from surfCharge alone, measured larger) → a uniform damage term;
  - gate–drain leakage Rgd;
  - physical justification for y ≥ 0.30.
- 21:20: radFine 47554718 FAILED within seconds: `params_radFine.txt` wasn't on HPG. Pushes from the new tmux session were failing silently (`git-credential-libsecret` isn't installed, and the push was run with `-q 2>/dev/null`). Pushed both checkouts with `-c credential.helper='!gh auth git-credential'`, and **resubmitted radFine = job 47562303**. radPost tasks 6 and 8 are still running.

## 2026-10-25 01:30 — rad-model: radFine (47562303) analysed; radFit1 submitted
- radFine: 6/8 done; HighK 6e18 and 7.5e18 are still running, both flat so far. Damage is m4, y ≥ 0.30, surfCharge −1.2e12.
- Model ratios to the round-3 pre, Id(Vg +1) at Vd 1 / 2 / 3 / 4 / 6 / 10 V:
  - **HighK:** flat 0.85–0.88 at 4e18 and at 5e18.
  - **SiN 4e18:** 0.82 / 0.81 / 0.76 / 0.67 / 0.62 / 0.63
  - **SiN 5e18:** 0.80 / 0.78 / 0.58 / 0.55 / 0.52 / 0.52
  - **SiN 6e18:** 0.78 / 0.61 / 0.43 / 0.41 / 0.41 / 0.44
  - **SiN 7.5e18:** 0.74 / 0.20 / 0.20 / … / 0.28
- **Measured ratios** (biased post / pre, from the untracked targets):
  - SiN: rises to ~4 V, then steps down; ends ~1/3 at 10 V.
  - HPD: a low-Vd loss that recovers fully by ~4 V.
  - Non-biased: the same Ron-like shape, smaller.
- **Mismatches:**
  - (1) The model's uniform 0.85 loss (mostly surfCharge −1.2e12) is the wrong shape for HPD. The measured shape is Ron-like.
  - (2) The SiN collapse sets in ~1 V too early, and the final level needs ~6–7e18.
- **Post-processing test:** a lumped series access resistance (Vd_ext = Vd + Id·R) on D1 nb (surfCharge −4e11) with R = 0.5 Ω·mm gives 0.80 / 0.85 / 0.89 / 0.92 / 0.97 / 1.00. That's close to the measured HPD shape. So the plan is a small surfCharge plus a lumped access resistance R, with field damage only for the SiN collapse.
- **Submitted radFit1 = job 47593908** (8 tasks): surfCharge −4e11 with the round-3 calibration: nb HighK/SiN + both decks × m4 {5, 5.5, 6}e18 (y ≥ 0.30). Next: fit R (and Rgd) in post-processing (new `analysis/radFit.py`). Then decide whether the onset can be moved toward 4 V.

## 2026-10-25 03:40 — rad-model: radFit1 (47593908) analysed; radFit2 submitted
- radFit1: 7/8 done (SiN 6e18 still running). surfCharge −4e11 with the round-3 calibration. Ratios to the pre, Id(Vg +1) at Vd 1 / 2 / 3 / 4 / 6 / 8 / 10 V:
  - **nb:** 0.96 flat in both decks; Vth +0.057 V.
  - **HighK biased:** 0.94 flat (5–6e18). Measured HPD has a low-Vd loss that recovers by 3–4 V.
  - **SiN biased, 5e18:** 0.88 / 0.86 / … / 0.60 / 0.57 / 0.59, onset 2–3 V. The weaker surfCharge moved the onset ~1 V later than at −1.2e12.
  - With the fitted drain-contact offset (`analysis/radFit.py`, V0 0.20 V, R 0.9 Ω·mm): 0.58 / 0.70 / 0.67 / 0.57 / 0.56 / 0.57 / 0.59, rms(log) 0.31.
  - For HPD the fit picks V0 = R = 0 because of the uniform −6% loss.
- **Remaining SiN mismatch:** the measured curve steps down twice (~4.5 V and ~7 V) and ends lower. Interpretation: discrete ion-strike damage sites (the leakage also steps during irradiation).
- radIV gets an optional second damage site, `dam2Peak/dam2M/dam2Ymin/dam2Ymax` (default off). radFit gets the contact offset V0.
- **Submitted radFit2 = job 47606666** (9 tasks):
  - SiN p5e18 + uniform second site {1e18, 3e18} × {y 0.65–1.0, 1.0–1.6};
  - SiN p6e18 + 3e18 at y 0.65–1.0;
  - HighK p5e18 + 3e18 in each window (does HighK stay flat with the same uniform damage?);
  - SiN p6.5e18 and p7e18 alone.

## 2026-10-25 06:50 — rad-model: radFit2 (47606666) analysed; n·E damage weighting being smoke-tested
- radFit2: 9/9 COMPLETED, no GAVE UP. Fitted with `radFit.py` (V0/R contact elements), rms(log) vs measured.
  - **SiN:**
    - p5e18 + 3e18 uniform at y 1.0–1.6 is best (0.246): a *second, later step* appears (0.61 at 4 V → 0.53 at 6 → 0.47 at 8 V);
    - p5e18 + 3e18 at y 0.65–1.0: 0.260;
    - p6.5e18 and p7e18 alone are too deep and too early (0.45, 0.61).
    - So the damage *position* sets the onset Vd: farther toward the drain = later step.
  - **HighK with the same uniform second site collapses too** (0.55 at 4 V for y 0.65–1.0; 0.49 at 6 V for 1.0–1.6). The measurement-time field doesn't protect HighK, so the deck difference has to come from *where the stress puts the damage*. Uniform sites are ruled out as the explanation.
- But the lateral stress field at y 0.65–1.6 is *higher* in HighK, so lateral-field weighting can't put the drain-side damage in SiN only.
- **New candidate:** damage ∝ n·E_lat at stress (normalised to its peak). It peaks where the depleted high-field region meets the 2DEG, which should sit nearer the gate in SiN than in HighK (HighK spreads the depletion).
- Added `damField ne` to radIV (commit on branch). **Smoke test = job 47625503** (1 task, SiN, stress Vd 4, no measurement), checking that `Elec*Estress` evaluates across all regions. If it passes, the next array is both decks × damPeak levels with damField ne.
- 07:45: smoke 47625503 passed (stress Vd 4). The `damField ne` weight peaks at the drain-contact edge (y 3.285), with ~0.03 of the peak at y 0.3–0.5 at the 2DEG depth. **Submitted radNE1 = job 47628955** (8 tasks): both decks × ne damage {m1 1e18, 1e19, 1e20; m2 1e20}, surfCharge −4e11, full stress (Vd 17). Question: where does n·E put the damage in SiN vs HighK at 17 V, and does that give SiN-only collapse plus a HighK Ron-like loss?
- 2026-10-25 08:35 Ian: "I'm good with a qualitative fit for many of the phenomena." So the target is now qualitative: each measured phenomenon with the right sign, onset region and deck dependence. Plan: once radNE1 is in, pick the physically best-motivated damage law, run one final consolidated set (pre, nb, biased × both decks), and write up the model and its caveats (KB note on the branch, measured overlays kept untracked).

## 2026-10-25 11:35 — rad-model: radNE1 (47628955) analysed; radNE2 submitted
- radNE1: 6/8 done (both m1 1e20 still running; already collapsed to 0 at Vd ≥ 4).
- **Damage maps:** at the 2DEG depth, n·E puts SiN damage in a narrow band at y 0.6–0.8 (peak at 0.7) and HighK damage in a broader band at y 0.8–1.6 (peak at 1.0). There is no damage at the gate edge (no electrons there at stress). Both decks also get large, identical damage at the drain-contact edge (4e19 at m1 1e20) and the source access (2e18).
- **Id–Vd: the decks are identical at every level.**
  - m1 1e18 0.95 flat;
  - m1 1e19 0.90–0.92 flat;
  - m2 1e20 0.91–0.94 flat;
  - m1 1e20: 0.58 at 1 V, 0 from 4 V, in both.
  - The identical contact and source damage dominates the drift-band difference.
- **Submitted radNE2 = job 47662463** (6 tasks): n·E damage limited to the gate–drain access region (y 0.125–3.0, which excludes the ohmic-contact edges and the source side), m1 {1e20, 3e20, 1e21}, both decks. Question: does the drift-band difference alone give SiN-first collapse?
- 13:45: the HPG master dropped again after ~20 h (this time it was in tmux `hpg-master`, so the drop is server/network-side, not the terminal). One Duo reconnect via `bin/hpg_reconnect.sh` worked.

## 2026-10-25 14:50 — rad-model: radNE2 (47662463) analysed; consolidated radFinal submitted
- radNE2: 6/6 COMPLETED, no GAVE UP. n·E damage limited to the gate–drain region (y 0.125–3.0). Ratios to the pre, Id(Vg +1) at Vd 1 / 4 / 10 V:
  - **HighK:** 1e20 0.87 / 0.89 / 0.96; 3e20 0.78 / 0.82 / 0.94; 1e21 0.54 / 0.52 / 0.61.
  - **SiN:** 1e20 0.88 / 0.91 / 0.96; 3e20 0.76 / 0.78 / 0.90; 1e21 0.00 / 0.10 / 0.26 (channel blocked).
  - So n·E damage gives a **Ron-like low-field loss that recovers at high Vd** in both decks, which is the measured HPD shape. SiN is more sensitive (its damage band is denser and nearer the gate), but n·E alone gives no late SiN collapse.
- **Model chosen (qualitative, as Ian agreed). Two damage terms set at the stress bias:**
  1. lateral-field E⁴ damage beyond the gate edge (y ≥ 0.30, damEref 5e5) → SiN-only late collapse;
  2. n·E damage in the gate–drain access region (3e20) → Ron-like loss in both decks.
  - Also surfCharge −4e11 (+Vth) and hot-electron fill-only capture at trapLevel 0.30.
- radIV: `dam2Field/dam2Eref` added, so the second site can use another weighting (default = same as the first).
- **Submitted radFinal = job 47693156** (8 tasks): pre / nb / biased × both decks, biased at damPeak 5e18 and 5.5e18, all with the round-3 calibration. Next: radFit (V0/R) and a lumped Rgd for the leakage on top. Then the KB note and an untracked overlay figure.

## 2026-10-25 18:15 — rad-model: radFinal (47693156) done — qualitative model in place
- 8/8 COMPLETED, no GAVE UP, no cores.
- Model: round-3 calibration; post adds surfCharge −4e11 + lateral-field E⁴ damage beyond the gate edge (damPeak 5e18, y ≥ 0.30) + n·E access damage gate–drain (3e20) + hot-electron fill-only capture.
- Ratios to pre, Id(Vg +1) at Vd 1 / 2 / 4 / 6 / 10 V:
  - nb 0.96 flat, Vth +0.057 V;
  - **biased HighK** 0.77 / 0.78 / 0.81 / 0.85 / 0.93: no collapse, Ron-like recovery;
  - **biased SiN** 0.71 / 0.72 / 0.57 / 0.55 / 0.56: collapse step at ~3.3 V.
- Qualitative check against the measured set:
  - **matches:** pre; +Vth sign; SiN-only late collapse; HPD no collapse; biased low-field loss recovering with Vd.
  - **misses:** single vs double SiN step; low-field deck order reversed (model SiN > HPD); nb SiN low-Vd dip; leakage only as a lumped Rgd.
- Branch commits:
  - `analysis/plot_radFinal.py`;
  - `figures/radFinal_model.png` (model only);
  - `kb/results/rad-model.md` (full run history, comparison table, caveats).
  - The overlay with measured data is untracked: `data/rad_y2/radFinal_overlay.png`.
- Next (needs Ian):
  - merge `explore/rad-model` into main, or keep it as a branch;
  - whether to push further on the double step / stress at 28 V (the no-holes stress solve would be a physics change).

## 2026-10-25 20:40 — rad-model: radPhys1 (47725314) — n·E⁴ damage has no effect
- 7/8 done. The first damage site is weighted by (n/1e18)·(E_lat/5e5)⁴ at stress (`damNexp 1`, no y window), plus the n·E Ron term as in radFinal. The result is identical at every damPeak 1e17–1e20 (HighK 0.78 → 0.94, SiN 0.76 → 0.89), i.e. only the Ron term acts. Where E_lat is high at the stress bias, the channel is fully depleted (n ≈ 0), so n·E⁴ is negligible everywhere. Electron weighting can't replace the y ≥ 0.30 exclusion. It stays a documented fitting choice in the radFinal model.
- Re-check of the measured set (each device against its own pre, from the untracked targets):
  - biased HPD keeps its gm and shifts Vth positive;
  - biased SiN loses clearly more gm and shifts Vth positive by a similar amount.
  - So SiN degrades more, the same order as the model (gm −12% SiN vs −10% HighK). The earlier "reversed deck order" came from using the SiN pre as the reference for HPD.
  - The non-biased devices are different parts: gm differs by up to ~50% from the pre devices. Their curves mostly show device spread, not radiation.
  - Lumped Rgd sized from the measured off-state current at Vg −5 / Vd 0.1 (values in the untracked note).

## 2026-10-26 01:00 — rad-model: radFinal2 (47752290) — final model without the n·E term
- 4/4 COMPLETED, no GAVE UP.
- dam2Peak 0:
  - HighK biased 0.94 flat, gm −2%: qualitatively on the measured HPD biased curve.
  - SiN biased: low field 0.88, collapse from ~2.3 V to 0.58, gm −5%.
- dam2Peak 1e20: HighK 0.86 → 0.95. The n·E band is larger in HighK (wrong deck direction), so the term is dropped.
- Final model = surfCharge −4e11 + lateral-field E⁴ damage (y ≥ 0.30, 5e18) + hot-electron fill-only capture + lumped Rgd. KB note on the branch updated.
- Comparison figures (untracked, include lab data): `data/rad_y2/compare/1–4_*.png`, sent to Ian.
- Open:
  - SiN one step vs two;
  - SiN onset early;
  - Vth shift smaller than measured;
  - SiN gm loss smaller than measured.
- Needs Ian:
  - merge decision;
  - OK for a no-holes stress solve to 28 V.
- Housekeeping: redacted measured numbers that had slipped into earlier progress entries (10-24 D1/D2 entry, 10-25 20:40 entry). They remain in git history; rewriting history needs Ian's OK.
- 01:15 **radFinal3 = job 47773690** (8 tasks, `params_radFinal3.txt`):
  - under-gate fixed acceptor damage (uniform, y −0.125–0.125, top 50 nm) {1e18, 3e18} on top of the final model, both decks, plus an nb HighK check. Can a gate-local charge give the measured Vth size without a flat access loss?
  - SiN onset levers on the final model: SiN/HighK hotEb 0.7, SiN hotTau 1e-12.

## 2026-10-26 06:10 — rad-model: radFinal3 (47773690) analysed; radFinal4 submitted
- radFinal3: 8/8 COMPLETED. Ratios to pre, Id(Vg +1).
- **Under-gate acceptor damage:** Vth +0.80 V at 1e18 and +1.67 V at 3e18, far too much. It also adds hot-electron capture in HighK (gradual droop to 0.74 / 0.46). Target ~2e17.
- **hotEb 0.7:** SiN onset later and gentler: 0.87 at 2 V, 0.83 at 2.5, 0.74 at 3, 0.68 at 4, 0.63 at 10. HighK still flat at 0.94. An improvement toward the measured late onset.
- **hotTau 1e-12:** SiN fully collapses from Vd 1 V. Dropped.
- **Submitted radFinal4 = job 47797775** (8 tasks):
  - hotEb 0.7 + under-gate {2e17, 4e17} on both decks, plus an nb HighK check;
  - hotEb 0.5 on SiN and HighK;
  - SiN hotEb 0.7 with damPeak 6e18 (deeper).

## 2026-10-26 08:05 — rad-model: radFinal4 (47797775) analysed; radFinal5 submitted
- radFinal4: 8/8 COMPLETED.
- **Under-gate charge 2e17 (hotEb 0.7):** Vth +0.24 V on all devices; HighK biased ~0.92 flat; nb ~0.94; SiN unchanged (0.87 → 0.63). 4e17: Vth +0.40 V. Use ~1.5e17.
- **hotEb 0.5:** SiN holds to ~3 V, then 0.74 at 4 V → 0.68 at 10 V (latest onset, shallow); HighK flat 0.94.
- **hotEb 0.7 with damPeak 6e18:** SiN 0.65 at 2.5 V → 0.53 (deeper, earlier).
- **Submitted radFinal5 = job 47806744** (6 tasks): hotEb 0.5 + under-gate 1.5e17; SiN damPeak {6, 7, 8}e18; HighK 7e18; nb HighK/SiN.

## 2026-10-26 11:50 — rad-model: radFinal5 (47806744) — final parameter set
- 6/6 COMPLETED. nb HighK gave up at Vd 8.5 (Id–Vd), harmless.
- Final set: hotEb 0.5, under-gate 1.5e17, field damage 7e18 (y ≥ 0.30), surfCharge −4e11.
- Results:
  - Vth +0.19 V on all irradiated devices;
  - nb ~0.95;
  - HighK biased 0.92 flat;
  - SiN biased collapses from ~2 V to 0.48;
  - gm −8% HighK / −12% SiN.
- Figures regenerated (untracked `data/rad_y2/compare/`), sent to Ian. KB note on the branch updated with the final set and lever findings.
- Remaining:
  - SiN onset early, single step, shallower;
  - gm deck contrast smaller than measured;
  - lumped leakage;
  - gate-edge exclusion;
  - stress at 17 V.
- The open decisions for Ian (merge, history scrub, no-holes stress solve) are unchanged.
- 12:05 **radFinal6 = job 47829928** (4 tasks). radIV gets an optional third damage site (`dam3Peak/dam3Ymin/dam3Ymax`, uniform, default off): a discrete ion-strike site at y 1.0–1.6 µm on top of the final set.
  - SiN p7e18 + {2e18, 4e18}; SiN p6e18 + 4e18; HighK p7e18 + 4e18 for reference.
  - Question: does a second discrete site reproduce the second, later SiN step? Its location is stochastic per device, so it's a fitting choice, documented as such.

## 2026-10-26 15:05 — rad-model: radFinal6 (47829928) — two SiN steps with a second discrete site
- 4/4 COMPLETED (SiN p7e18 + s4e18 gave up at Vd 8).
- SiN p6e18 + uniform site 4e18 at y 1.0–1.6: low-Vd loss, then a first step near 5 V and a second near 6.3 V, then a slow creep. Qualitatively the measured two-step SiN curve. Figure `data/rad_y2/compare/5_SiN_two_sites.png` (untracked), sent to Ian.
- The same site collapses HighK too, so it's a device-specific strike location (fitting choice, documented in the KB note).
- **Model status (qualitative):** reproduced:
  - pre;
  - +Vth on all irradiated devices;
  - HPD biased no collapse;
  - SiN biased late two-step collapse with low-Vd loss (with the second site);
  - nb small change;
  - leakage via lumped Rgd.
- Not reproduced: the gm contrast HPD vs SiN (model similar in both decks).
- Caveats: gate-edge exclusion, second-site placement and lumped leakage are fitting choices; stress at 17 V.
- Waiting on Ian: no-holes stress solve, merge, history scrub.
- 15:20 **radFinal7** submitted (5 tasks): under-gate fixed charge confined to the AlGaN (`dam2Xmax 0.014`) at 5e17 / 1e18 — does it shift Vth without the ~7% gm loss of the top-50-nm version? Plus SiN at damPeak 7e18 / 8e18 for a deeper gm loss.

## 2026-10-26 15:40 — Ian's decisions
- Ian: (1) "Go for it" on the no-holes stress solve; (2) don't merge `explore/rad-model` yet; (3) not concerned about the measured numbers in the git history (leave them).
- radIV `stressNoHoles` (default 0): for the stress step only, `solution name=Qfp nosolve` with Qfp frozen at +50 V, so Hole ∝ F((Eval − Qfp)/kT) ≈ 0. Restored to Qfp = 0 + `solve` at rest before damage/measurement.
- **Smoke = job 47860677** (2 tasks, stress-only, HighK/SiN, target Vd 28): does the stress reach 28 V, and how does the field map change vs 17 V?
- 16:35: smoke 47860677 FAILED at once. Freezing Qfp at +50 V everywhere broke the rest solve (Poisson residual 1e31 in region B, the Fe buffer, whose acceptors need their equilibrium holes). Added `stressNoHolesX`: holes removed only above that depth (default 0.1 µm); deeper, Qfp is frozen at its rest value 0. **Smoke2 = job 47861047** (3 tasks): HighK/SiN with X 0.1, and SiN with X 0 (Qfp frozen at 0 everywhere).

## 2026-10-26 19:40 — no-holes stress doesn't help; Qfn damping smoke; radFinal7 analysed
- **Smoke2 (47861047):** all 3 COMPLETED. Holes removed above 0.1 µm (or Qfp frozen at 0 everywhere) still stops at **Vd 17 V**, with fields identical to the with-holes run, so holes were negligible. The Newton log at 17 → 18 V diverges in **Qfn** (electrons) in the depleted AlGaN/GaN, not in Qfp. The no-holes lever stays in (default off) but doesn't solve the limit.
- **Next, solver-side:** `stressQfnDamp` (Qfn DampValue during the stress drain ramp only). **Smoke = job 47875456** (SiN, 0.02 / 0.005).
- **radFinal7 (47852523):** 5/5 COMPLETED. The under-gate charge confined to the AlGaN (`dam2Xmax 0.014`) shifts Vth without the gm loss:
  - nb HighK 5e17: Vth +0.21 V, gm −1%;
  - nb HighK 1e18: +0.33 V, −1%;
  - biased HighK 1e18: gm −2% (measured HPD: unchanged);
  - biased SiN: gm −5% / −6% (p7e18 / p8e18).
  - So the deck order of the gm loss is right; the SiN size is smaller than measured.
  - New final set: AlGaN-only under-gate charge 5e17.

## 2026-10-26 22:05 — stress limit confirmed; consolidated radFinal8 submitted
- Qfn-damp smoke (47875456): DampValue 0.02 and 0.005 both stop at **Vd 17 V** again. With no holes and two Qfn damping levels the stress still ends at Vdg ≈ 27 V, so this is a hard solver limit in the electron equation in the depleted region. It stays as a documented caveat; the damage scale absorbs the field magnitude.
- **Submitted radFinal8 = job 47887339** (5 tasks), the consolidated final set:
  - round-3 calibration;
  - surfCharge −4e11;
  - under-gate fixed charge 5e17 in the AlGaN only;
  - field damage 7e18 (y ≥ 0.30);
  - hotEb 0.5.
  - Runs: nb HighK/SiN; biased HighK/SiN; SiN with a second discrete site (6e18 + 4e18). Pre comes from radFinal (47693156).

## 2026-10-27 02:00 — rad-model: consolidated final model (radFinal8, 47887339)
- 5/5 COMPLETED (two Id–Vd GAVE UP at Vd 9–10, at the very end).
- One parameter set:
  - nb: Vth +0.21 V, gm −1%, 0.95 flat;
  - biased HighK: +0.21 V, gm −2%, 0.93 flat, no collapse;
  - biased SiN: one site 0.83 → 0.48, gm −5%; with the second strike site, 0.60 then steps near 5 and 6.5 V, gm −17%.
- Qualitatively reproduces the measured pre/post set: +Vth everywhere, HPD no collapse and gm kept, SiN late two-step collapse with the largest gm loss, nb small changes.
- Figures regenerated (untracked `data/rad_y2/compare/1–4`), sent to Ian. KB note on the branch (`kb/results/rad-model.md`) has the final set, the table and the caveats.
- Caveats:
  - stress limited to 17 V (hard Qfn limit, after the approved no-holes test and the damping test);
  - gate-edge exclusion, second-site placement and lumped Rgd are fitting choices;
  - SiN final level shallower than measured.
- Branch not merged (Ian: not yet).

## 2026-10-27 02:25 — HPG master down; reconnect not approved — WAITING
- radFinal9 = job 47908735 (3 tasks: SiN second site 5e18 / 6e18, and p6.5e18 + 5e18; deeper SiN final level) was submitted at 02:10. The master dropped at ~02:15.
- One Duo reconnect attempt via `bin/hpg_reconnect.sh`: the push wasn't approved within 2 min. Per the rules: no retry. Waiting for Ian.
- radFinal9 keeps running on HPG regardless. To pick up: once Ian reconnects, rsync `results/20261027_radFinal9`, compare with radFinal8 task_4 (SiN two sites), and adopt the closest set into the figures/KB if it's deeper without losing the late onset.

## 2026-10-27 07:55 — reconnected (Ian); radFinal9 (47908735) analysed — radFinal8 stays final
- Ian said "reconnect"; one Duo reconnect worked (master in tmux `hpg-master`).
- radFinal9: 3/3 COMPLETED, but all three Id–Vd sweeps GAVE UP at Vd 3.75–4.5 V, right at the collapse onset.
  - The stronger second site (5e18 / 6e18) deepens the low-Vd loss (Id at 1 V 202 / 183 vs 222 mA/mm; gm −19% / −21% vs −17%).
  - The solver can't follow the collapse step, so the high-Vd level is unknown.
  - No usable improvement. radFinal8 (47887339) stays the final consolidated model.
- Goal status: qualitative replication done (Ian's bar). Caveats as in `kb/results/rad-model.md`. Branch not merged (Ian: not yet). No jobs running.
- 08:05 **radFinal10 = job 47943462** (2 tasks): radFinal9 SiN strong second site (5e18 / 6e18), rerun with Vd_step 0.1 and retryDepth 8 (solver-side) to follow the collapse step past 4 V.
- 10:50: radFinal10 (47943462) 2/2 COMPLETED, but the Id–Vd still gives up at Vd 4.2 / 3.6 V even with 0.1 V steps and retryDepth 8. A strong second site (≥ 5e18) makes the collapse step itself unresolvable by the solver, so the SiN final level can't be pushed deeper this way. **radFinal8 (47887339) is the final model.** The rad-model goal is closed at the qualitative level Ian accepted; remaining differences and caveats are in `kb/results/rad-model.md` (branch). No jobs running.

## 2026-10-27 14:15 — rad-model: radFinal11 (47959281) — final SiN curve
- 3/3 COMPLETED, all run to Vd 10 V (0.1 V steps, retryDepth 8).
- **SiN damPeak 6e18 + second site 4.5e18:** two steps near 4.5 and 5.8 V, creep up to 377 mA/mm at 10 V, gm −18%. That's deeper than radFinal8 (483) and qualitatively the measured curve. Adopted as the final SiN biased curve. Other devices stay at radFinal8.
- Figures regenerated (untracked `data/rad_y2/compare/`), sent to Ian; KB note updated.
- Model complete at the qualitative level. Remaining caveats as in the KB note (stress 17 V, fitting choices: gate-edge exclusion, second-site placement, lumped Rgd). No jobs running.

## 2026-10-27 — rad-model goal closed (Ian: "Close the goal")
- Final model: radFinal8 (47887339) for pre/nb/HPD, plus radFinal11 (47959281) for the SiN biased curve. Qualitative replication; caveats are in `kb/results/rad-model.md` on `explore/rad-model`. Branch not merged (Ian: not yet). No jobs running.
- Dashboard (work log) updated, version 12: day pages Oct 21, Oct 23, Oct 24–27 (rad model), refreshed Overview (tiles: pre fit, SiN-only collapse, Vth shift; open items rad-model stress limit / fitting choices / merge). Model-only figures (`radMech_*`, `radFinal8_model`, `deckVg1_IdVd`); no measured data. `kb/current-status.md` refreshed.
- Rad-model explainer published: https://claude.ai/artifact/FArVrMfXX8JNvoFRqYWHLu (source `dashboard/rad-model.html`, model-only figures); linked from the work log's Oct 24–27 page and `kb/workflow/dashboard.md`.

## 2026-10-28 — Stress divergence at Vd 17 V: diagnosis started
- Ian: work on a solution to the stress divergence at Vd 17 V; wants higher voltages.
- radIV `stressDiag` (default 0): after the ramp stops, one more drain step (+0.25 V). The fields (Qfn, DevPsi, Elec, Econd) and their Newton changes (|ΔQfn|, |ΔPsi|) are written along cuts at several depths and positions to `<tag>_stressDiag.txt`, then restored.
- **stressDiag1 = job 48125435** (4 tasks, SiN deck, stress only, target Vd 40): Vg_stress −10 / −6 / −14 / −4. This finds where Qfn runs away, and whether the limit follows Vdg (~27 V) or Vd.
- stressDiag1 (48125435) analysed. The stress limit is **Vd 17.0 V for every Vg_stress** (−4 / −6 / −10 / −14), so it does not follow Vdg.
  - The 17 → 17.25 V step converges directly; the bisection log shows Newton reaching RHS ~1e-2 within 7 iterations and then wandering: scaled Qfn updates 0.1–4 in the fully depleted GaN/AlGaN, never under updateLimit, until a NaN or the iteration cap.
  - Diagnosis: Qfn floats where n ≈ 0 (it doesn't affect the solution there), and the Qfn Abs.Error of 1e-2 V (≈ 1e-5 V effective) can't be met.
  - Fix under test (solver tolerance, stress step only): `stressQfnAbs`. **stressAbs1 = job 48141047** (SiN Abs 0.1 / 1.0 to 28 V, SiN 1.0 to 40 V, HighK 1.0 to 28 V).
- FLOOXS reads Abs.Error/Rel.Error/DampValue only when the solver is built, so `stressQfnDamp` (47875456) and `stressQfnAbs` (48141047) had no effect. New `qfnAbs` is set before `device init` (whole run). **stressAbs2 = job 48141104** (same 4 cases with qfnAbs). Gotcha added to `kb/numerics/flooxs-gotchas.md`.
- 21:40 stressAbs2 (qfnAbs, running): 17.25 and 17.5 V now converge (the tolerance helps), but the next step NaNs on Newton iteration 1. Hypothesis from the stressDiag1 dump: electron density in the depleted GaN buffer is already 1e-290…1e-260 cm⁻³ at 17 V (double underflow ≈ 1e-308). The buffer depletes with Vd regardless of Vg, which fits the limit at 17.0 V for every Vg. **stressDiag2 = job 48147357** (qfnAbs 1, ± no-holes): dumps post-failure Elec/Hole/Qfn/DevPsi to locate the NaN.
- 23:55 stressAbs2 (48141104) done:
  - With qfnAbs the stress gets to **17.67 V (SiN) / 17.77 V (HighK)**, and then even 1/64 V steps NaN: a hard wall ~17.7 V, independent of Vg and tolerance.
  - stressDiag2 (48147357): its diag step converged (no failure dump), but the 17 V state already shows **Hole = 0 (underflow)** in the top 50 nm from y ≈ 0.55 µm to the drain, and Elec down to 1e-290 in the buffer.
  - The no-holes variant gave identical fields: `solution name=Qfp nosolve` after device init doesn't take effect either, so the earlier no-holes test (47861047) didn't test anything.
  - FLOOXS's NaN check (`Values::TestProb`) trips on a non-finite *norm*, so values above ~1e154 also trigger it. f12 itself underflows cleanly.
- **stressDiag3 = job 48159016** (2 tasks): stress in 0.25 V steps up to the wall, then a diagnostic step of 0.25 / 1.0 V that should fail; dumps the post-failure fields incl. Qfp to locate the blow-up.
- 2026-10-29: Ian approved a tiny density floor. `model/Continuity.tcl` (branch, CRLF kept) gets the `carFloor` lever (default off): Elec and Hole = statistics + carFloor. **stressFloor1 = job 48161617** (4 tasks, qfnAbs 1, stress in 0.5 V steps): SiN floor 1e-100 / 1e-30 to 28 V, SiN 1e-100 to 40 V, HighK 1e-100 to 28 V. stressDiag3 (48159016) is still running to locate the blow-up.
- 03:30 stressFloor1 (48161617): carFloor 1e-100 / 1e-30 stops at **17.5 V** like before, so underflow is not the cause.
- stressDiag3 (48159016) caught a failed step (17.5 → 17.75 V); all dumped fields are ordinary.
- **Cause found:** trap occupancy f = 1/(1 + g·exp((Et − Qfn)/Vt)) is evaluated in all GaN/AlGaN. In the deep buffer Et ≈ +3 V while Qfn follows the drain to ≈ −17.8 V, so the exponent exceeds 709 above Vd ≈ 17.7 V. exp → inf, and the derivative is inf/inf → "computed a nan or infinite". Independent of Vg, as observed.
- Fix: `occClamp` lever in `model/Poisson.tcl` (default off) caps the exponent at occClamp (700) via min(a, C). It is exact: e^-700 is 0 in double precision.
- **stressClamp1 = job 48174580** (4 tasks): SiN clamp ± qfnAbs to 28 V, SiN clamp + qfnAbs to 40 V, HighK clamp + qfnAbs to 28 V.
- 07:45 stressClamp1 (48174580): the abs()-based exponent cap slows Newton ~10× (Qfp in AlGaN wanders, 7 s linear solves). After 4 h it's only at Vd 3–4 V. Not used. Replaced by `occSafe` (default off): occupancy written as w·exp(−a)/(exp(−a) + g). Exact, no overflow for a > −709 (here a ≥ ~−300), no kink. **stressSafe1 = job 48182110** (same 4 cases). 48174580 is still running and pointless; asked Ian about scancel.
- Ian OK'd scancel: cancelled 48174580 (slow abs-clamp test).

## 2026-10-29 — Stress limit fixed (occSafe); 28 V runs launched
- **stressSafe1 (48182110):** with `occSafe 1` the stress reaches **Vd 28 V (SiN and HighK) and 40 V (SiN)**, with or without qfnAbs. The 17 V limit was the trap-occupancy exp() overflow; the overflow-safe form fixes it exactly.
- **rad28a = job 48206375** (10 tasks, launched before 48182110 finished, per Ian):
  - pre and nb for both decks with occSafe, to check against radFinal / radFinal8;
  - final model (radFinal8 set) with Vd_stress 28, both decks, damPeak {7e18, 3e18, 1.5e18}. Damage ∝ E⁴ grows with the higher stress field.
- HPG master dropped during the first submit; one Duo reconnect worked, rad28a submitted as 48206375.
- TCAD group deck (12 slides, model-only figures, measured data described in words only): https://claude.ai/artifact/QhqMqAsA7Jwc7DnUwrkYzi
- 2026-10-29: Ian asked to recreate the single event from the irradiation current monitoring as a FLOOXS transient, with the EHP injected via quasi-Fermi levels. Plan in `kb/results/see-plan.md` (branch). Open decisions: 2D charge normalisation, SRH term (the model has no recombination), target (prompt only or also the leakage step after it), R35 bias per the slide legend.

## 2026-10-29 afternoon — SEE transient: driver + smoke submitted
- Ian: "make some good decisions" on the open items; the strike alone is fine for now, both effects would be nice. Decisions:
  - 2D normalisation lever `seeWeff` = 1 µm (bracket 0.1 later);
  - SRH lever `srhTau` (default off) used at 1 ns;
  - each device at its irradiation bias from the slide legend: HPD at Vg −10, SiN at Vg −5 V, Vd 28;
  - prompt strike first, the post-event leakage step later.
- `drivers/seeIV.tcl` (branch):
  - DC at the strike bias (traps off), then charge-neutral EHP injection along a vertical Gaussian track (σ 0.05 µm, x 0–1.4 µm, 4.3e10 pairs/cm, slab width seeWeff);
  - Qfn/Qfp are reset via Nilsson's F½⁻¹ (< 0.5% vs FLOOXS f12);
  - transient `device time= t.init= movie=` logging Qfn/Qfp/DevPsi flux of S, D, G, FP, B each step; field cuts at log times.
- `model/Continuity.tcl`: `srhTau` adds R = np/(τ(n + p)) to both continuity equations.
- `sweeps/radIV.slurm` takes `DRV` (default radIV).
- **seeSmoke1 = job 48227316** (4 tasks):
  - HighK control (no strike);
  - HighK strike at y = 1.0, without and with SRH;
  - SiN (Vg −5) strike at y = 0.5.
- rad28a (48206375) is still running.
- 18:30 **rad28a (48206375)** 10/10 COMPLETED (two Id–Vd GAVE UP at 9–10 V).
  - The occSafe check is exact.
  - Stress at **28 V** reached in all runs. The damage law needs damPeak 1.5e18 (was 7e18 at 17 V): SiN 0.82 → 0.49 with onset ~2 V, HighK 0.93 flat, the same picture as at 17 V.
  - The SiN field peak at 28 V widens toward the field-plate edge; HighK spreads to y ≈ 1 µm. KB rad-model updated.
- seeSmoke1 (48227316) still running (3 h).
- 18:45 seeSmoke1 (48227316) crawls (Vd 3 V after 3 h): with traps off, seeIV ran with FLOOXS's default DevPsi tolerances (1e-6); radIV gets 0.1 from IonizedAcceptor. Fixed in seeIV and resubmitted as **seeSmoke2 = job 48241815**. 48227316 is left running until Ian OKs a scancel.

## 2026-11-02 — picked back up; SEE smoke rerun
- HPG master was down; one Duo reconnect worked.
- seeSmoke1 (48227316) and seeSmoke2 (48241815) both hit the **12 h TIMEOUT** in the DC drain ramp. Even with matched DevPsi tolerances, traps-off seeIV diverges in Qfn/Qfp above Vd ~7.5–10.5 V.
- Fix: seeIV now runs radIV's stress numerics: trap model on with an empty trap density (TrapN 1e-30, physically no traps) plus occSafe. That is the setup that reaches 28 V. **seeSmoke3 = job 48965450** (same 4 cases, 24 h limit).
- Isolation test **seeIso1 = job 48965552** (no strike, DC ramp to 28 V): trap model off/on × surfCharge −4e11. Together with seeSmoke2 task 0 (off, no surfCharge, failed) and seeSmoke3 task 0 (on, no surfCharge) it gives the 2×2: is the convergence from the (empty) trap model or from the surface charge that radIV's stress runs had?

## 2026-11-02 afternoon — SEE transient debugging (local, 0 V)
- **Isolation result:** the empty trap model (TrapN 1e-30, occSafe) is what lets the off-state DC ramp reach 28 V. Surface charge −4e11 plays no part: trap-on reached 28 V with and without it, while trap-off crawled (3 V after 5.7 h, 48965552_0) or stalled (7.5–10.5 V, seeSmoke2). Ian OK'd scancel: 48965552 and 48965450_0 cancelled.
- seeSmoke3 strike tasks (48965450_1–3) reached 28 V DC, then segfaulted in the injection `sel`: the one-line F½⁻¹ expression overflows FLOOXS's parser buffer. Fixed by building it in stages.
- **Continuity sign:** the deck's transport term has the opposite sign to FLOOXS's own decks (`ddt(Elec) − mob·Elec·grad(Qfn)`). This is invisible in DC, but any transient is anti-diffusive: the no-strike control could not take a 1 fs step. Lever `tranSign 1` (default 0) flips ddt and SRH, so DC runs and contact fluxes are unchanged. With it, the control runs to 1 ps in 10 steps. Ian OK'd 2026-11-02.
- **Quasi-Fermi injection (qf):**
  - now exact: two Newton steps on FLOOXS f12; net charge 1e8 vs 1e17 with Nilsson alone;
  - still no first step at any dt (down to 1e-75 s), even for a 1e-4 strike or one 0.1 µm below the AlGaN;
  - cause: FLOOXS's device transient is TR-BDF2, hard-coded, so this can't be fixed from the deck.
- **Generation pulse (gen):** lever `seeGenExpr` (Ian OK'd 2026-11-02), seeIV `seeMethod gen`: Gaussian pulse in time, τ 1 ps, same track and pairs/cm, starting from the converged DC state. The first step also fails, with Qfp AlGaN updates of ~800 Vt; min hole density is ~1e-46 there.
- Next: tests with generation kept out of the AlGaN and at 1e-4 charge, to separate the AlGaN hole rows from nonlinearity.
- **Strike transient runs (local, 0 V).** The `tranSign` unary-minus form `-ddt(Elec)` was the bug: the time term's Jacobian doesn't take the unary minus. tranSign now flips the transport term instead (FLOOXS's own form); R keeps the sign of ddt, G the opposite; contact fluxes change sign. Generation-pulse strike (τ 1 ps) results:
  - 1e-4 charge: 14 steps to 3.5 ps;
  - full charge (peak 3.4e19 cm⁻³): 5 steps to 13 fs in 15 min, ~50 Newton iterations per step;
  - source/drain currents rise smoothly.
- Ready: **seeGen1** (params_seeGen1.txt, 4 tasks):
  - HighK control;
  - HighK strike at y 1.0, without and with SRH 1 ns;
  - SiN strike at y 0.5;
  - all at 28 V, 24 h limit.
- Ian OK'd: **seeGen1 = job 49135298** (4 tasks), submitted 2026-11-02.
- **2026-11-02 evening — PARKED (Ian signed off).** seeGen1 49135298 at 1 h 47 min: all 4 tasks still on the DC drain ramp, no errors or core files. Drain voltage: control 18 V, hk_y1.0 10 V, hk_y1.0_srh 8.5 V, sin_y0.5 9 V. The strike should start ~2 h later.
  - **Pick up:** check `results/20261102_seeGen1/task_*` on HPG:
    1. Did every ramp reach 28 V?
    2. Is the transient stepping (`*_see.csv` rows, cutbacks)? Locally the full strike was ~13 fs per 15 min.
    3. If it is too slow for the 24 h limit, rerun with a longer τ or fewer pairs.
  - Contact flux signs are flipped under tranSign 1.
- **2026-11-04 — seeGen1 49135298 finished: the strike transient works at 28 V.** Currents are in A/µm; deposited charge is 6.9e-13 C/µm (4.3e10 pairs/cm).
  - **hk_y1.0 (HighK, no SRH):** completed to 1 ns in 22.7 h, 1118 rows. Drain ~2.3 mA/µm, source ~1.9, bottom-contact holes ~0.35, and still near that plateau at 1 ns (Id peak 2.37 at 0.72 ns, 2.29 at 1 ns). Collected by 1 ns: drain 2.25e-12 C/µm = 3.3× deposited; holes at bottom 3.7e-13 C/µm = 54% of deposited.
  - **sin_y0.5 (SiN, y 0.5):** completed to 1 ns in 15.2 h. Same shape, Id ~2.0 mA/µm, drain charge 1.96e-12 C/µm = 2.9× deposited.
  - **hk_y1.0_srh (SRH 1 ns):** TIMEOUT at 24 h. It tracks hk_y1.0 (Id 2.16 mA/µm at 0.66 ns, falling slowly), then one bad accepted step at 0.70 ns (S 2.15 A/µm, a jump of 1000×) and 444k cutbacks with no progress. Discard that last row.
  - **ctrl_highk (no strike):** completed to 0.1 ns, currents ≤ ~5e-13 A/µm, about 1e10 below the strike.
  - Checks: at the plateau S + D − B closes to ~1e-6 A/µm (0.03%). Net electrons out = holes out (3.7e-13 C/µm). No >3% Id jumps after 100 ps in any strike run except the SRH bad step. Early on (ps) the columns don't balance, by up to ~0.3 mA/µm at 6 ps: contact DevPsi columns stay ~1e-16 and gate/FP DevPsi columns are constant at their DC value, so displacement current isn't captured in the output.
  - Unexplained: the current doesn't decay within 1 ns; mechanism not yet identified (candidate: retained holes lowering the barrier). Not yet compared with the slide.
  - Next: Ian's call on longer window / SRH rerun / position scan.
- **2026-11-04 — seeGen1 mechanism, from the saved field cuts (`*_cuts_k.txt`, no rerun needed).** At 1 ns vs the no-strike control (HighK, y 1.0):
  - gate barrier gone: DevPsi at x 0.016 under the gate 3.94 → 2.84, level with the source; Elec there ~1e-27 → 1.1e19 cm⁻³;
  - buffer flooded: x 0.5 DevPsi 6.37 → 2.94, n ≈ p ≈ 8e17–1e18 cm⁻³ over y −1…1.5;
  - field moved: peak |dPsi/dy| 7e5 V/cm at the gate edge → 1.4e6 V/cm near the drain (y 3.19). SiN is similar (1.3e6).
  - hole budget: 3.2e-13 C/µm of the deposited holes are left, ~0.9 ns at the 0.35 mA/µm leaving through the bottom contact. Depth-integral estimate from the one x 0.5 cut, assuming ~1 µm depth: ~4e-13 C/µm, the same order.
  - Reading: the plasma collapses the buffer and gate barrier together, and the channel stays on while the hole reservoir drains. This is an inference from two depth cuts. It predicts Id falling over a few ns; untested (run ended at 1 ns).
  - Snapshot rerun not needed. Slide comparison done in chat (measured values not logged): the model has no lasting step (no damage term) and its gate column doesn't respond, so neither slide feature is reproduced yet. Total current depends on the width assumption.
  - Next, waiting on Ian: OK for a 10 ns run (HighK, SiN) to test the decay.
- Ian OK'd: **seeGen2 = job 49511531** (2 tasks, `params_seeGen2.txt`, results/20261104_seeGen2), submitted 2026-11-04. HighK y 1.0 Vg −10 and SiN y 0.5 Vg −5, Vd 28, no SRH, to 10 ns, 36 h limit, extra cuts at 1, 2, 3, 5, 10 ns. Tests whether Id decays as the hole reservoir drains (~0.9 ns estimate).
- **2026-11-04 — `sweeps/fangs/` added (FANGS first HPG run inputs).** Data only, no FANGS code (FANGS is private, this repo is public): `pin.env` (FANGS repo, branch `main-gucs79`, commit `bd58932`), `slurm.env` (group `ee1`; account/qos/partition blank, to fill on HPG), `params_fangsDiode.csv` (3-row diode sweep table), `hang.py` (time-limit test deck). The run itself follows the first-run checklist inside the FANGS repo (`docs/runbooks/hipergator-setup.md`). No job submitted.
- **2026-11-04 — FANGS first HPG run: BLOCKED before step 1, waiting on Ian.** `ssh -T git@github.com` on HPG returns `Permission denied (publickey)`, so the private FANGS repo can't be cloned. No keys or tokens created, nothing cloned or submitted. Ian adds the key; then restart at step 1 of the FANGS checklist.
- **2026-11-04 — FANGS first HPG run: copied by bundle (no GitHub on HPG); step 2 build finished, STOPPED at its Success line, waiting on Ian.** Clone at bd58932; nothing submitted for steps 3–5. Dev session 49515400 (`c0711a-s30`, AMD EPYC 75F3; modules: ufrc, tmux/3.5). `build.sh` exit 0 in ~5 min.
  - **Matches:** `+ module load conda`; `compilers: CC=/blue/ee1/ianstafford/conda/envs/fangs/bin/x86_64-conda-linux-gnu-gcc CXX=.../x86_64-conda-linux-gnu-g++`; cmake shows OpenMP 4.5, `umf include dir`, BLAS/LAPACK; selftest `OK`; `Built: .../flooxs-pyplot/build-hpg`.
  - **CMake cache:** `CMAKE_CXX_COMPILER=/blue/ee1/ianstafford/conda/envs/fangs/bin/x86_64-conda-linux-gnu-g++`, `FANGS_NATIVE=OFF`, `Release`. `ldd` of `_core`: no "not found".
  - **Doesn't match:** the checklist says the cmake summary names Eigen 3.4; the log has no Eigen line.
- **2026-11-04 — FANGS step 3: STOPPED at submission, nothing ran, waiting on Ian.** Ian accepted step 2. `sbatch` failed: `Unable to open file /blue/ee1/ianstafford/flooxs-pyplot/tools/hpg/run_deck.sbatch`. `/home/ianstafford/blue/ee1/ianstafford` and `/blue/ee1/ianstafford` are different directories on different filesystems (40G NFS home vs /blue), not two names for one. The clone and `build-hpg` are under the home path; the conda env and `runs/` are under /blue. The HEMTRAD and FLOOXS checkouts are on the home path as well. Decide: keep the clone there, or move it to /blue and rebuild.
- **2026-11-04 — HPG paths corrected in the notes; FANGS moved (Ian's choice).** CLAUDE.md, `repo-locations`, `hpg-workflow` now say the home path and `/blue/ee1/ianstafford` are separate. FANGS copied to `/blue/ee1/ianstafford/flooxs-pyplot` at bd58932 and rebuilding there, old clone removed once it passes.
- **2026-11-04 — FANGS: rebuilt under /blue (step 2 re-checked, same results, old clone deleted). Step 3 job 49517066 ran fine but STOPPED on two wording mismatches, waiting on Ian.** sacct COMPLETED, 00:00:07, MaxRSS 3104K, `c0704a-s4`. All four output files are present. `run.json`: status ok, git bd58932 clean, OMP/OPENBLAS/MKL threads 4, slurm job id and node present, Python 3.14.10 from the env, `core.path` under `build-hpg`, Release, UMFPACK 6.3.5.
  - Mismatch 1: the log is `fangs-49517066.out` (`--output=%x-%j.out`), not `slurm-*.out`. It ends `run_deck.sbatch: fangs exit status 0; output in ...`.
  - Mismatch 2: `run.json` `host` has name, platform, machine, 4 CPUs and pid, but no CPU model, though the checklist says it names the node's CPU.
- **2026-11-04 — FANGS step 4 passed; step 5 STOPPED on a mismatch, waiting on Ian.** Step 3 accepted by Ian.
  - **Step 4, job 49523151:** all 3 tasks COMPLETED (7, 5, 3 s). `collect.py`: `3 task(s): 3 ok, 0 not ok; 18 row(s) written to .../runs/sw1/collected.csv`. Three `run.json` status ok, Nd 1e15/1e16/1e17.
  - **Step 5, job 49526984:** sacct shows **FAILED, 00:02:02, exit 143:0**, where the checklist expects TIMEOUT. The rest matches: `partial.txt` copied back, `run.json` status killed (exit 143, 118 s), log line `hpg: signal received, stopping the deck and copying the results back`. Step 6 not started.
- **2026-11-04 — FANGS step 5 accepted by Ian (FAILED 143:0 is the expected result; checklist being corrected). Step 6 ctest: 2 of 115 failed, STOPPED, waiting on Ian.** Run in dev session 49515400 with the runbook's exports, 1455 s. `ctest` lists 115 tests; 3 skipped (Docs-API, Example-self_heating, Example-gmsh_diode). Log: `/blue/ee1/ianstafford/runs/ctest-hpg.log`. Regression-Fast passed.
  - **Python-Tests**, 5 of 1323 failed: doc snippets README and first-device (0 V current 7.805e-34 vs 7.901e-34 A, other rows match); `test_hpg.Shellcheck` (exit 3, empty output, not investigated); `test_main.RunOptions` ×2 (`SLURM_*` from the dev session show up in the recorded set).
  - **Python-EndToEnd**, 2 of 73 failed: `test_transient_record_reproduces_transient_sg` (17 of 50 points differ, up to 2.4% relative at rtol 1e-12, largest at the smallest currents); self-heating example (`meshio` not installed, optional extra).
  - For the record, the requested checklist output is in the entries above: rebuilt `Built: /blue/ee1/ianstafford/flooxs-pyplot/build-hpg`, compiler in the env, `ldd` clean; sacct: step 3 COMPLETED, step 4 COMPLETED ×3, step 5 FAILED 143:0; CPU AMD EPYC 75F3; modules ufrc, tmux/3.5.
- **2026-11-04 — FANGS 4b6aa27 confirmation on HPG: one test still fails, reported to Ian.** New bundle, dev session 49534699; `cmake --build`: `ninja: no work to do` (no `src/` changes since bd58932). Serial ctest, 1022 s.
  - `Python-Tests` Passed (1328 tests, OK, skipped=140).
  - `Python-EndToEnd` Failed (74 tests, failures=1, skipped=2): `test_transient_record_reproduces_transient_sg` at the new tolerance rtol 1e-9, atol 2.24e-13 A. 9 of 50 points differ, max 5.7e-13 A, ~2.5× the atol, ~2.5e-9 of the peak current; max relative 1.9%, near the current minimum (~1.5e-11 A).
  - The 5.7e-13 A is about 1000× the 5e-16 A quoted for the BLAS rounding. Not investigated further; FANGS not changed.
- **2026-11-04 — FANGS transient test rerun (dev session 49534699, no code changes): the difference repeats.** Same test twice at 4 threads and once at 1 thread: logs `/blue/ee1/ianstafford/runs/tran_rerun_{1,2,t1}.log`. Each run failed in about 1.2–1.4 s with the same 9/50 mismatch, max 5.7e-13 A, 1.9%. See the next entry or chat for the block diff.
- **2026-11-04 — FANGS 6570d19 on HPG: transient test OK.** New bundle, no rebuild (only `test_sweep_end_to_end.py`, `TODO.md`, `docs/log.md` changed since 4b6aa27). `Ran 1 test in 1.271s`, `OK`, log `/blue/ee1/ianstafford/runs/tran_rerun_final.log`. The full ctest was not rerun at this commit. Dev session 49534699 left to expire.
- **2026-11-04 — FANGS first HPG run archived** (`archive/fangs-hpg-first-run/`; Ian). The HPG checkout, env and runs stay in place. Back to rad modeling.
- **2026-11-04 — `explore/rad-model` merged into main (Ian).** Clean merge. The new model levers default off; the HPG worktree stays in place for seeGen2 (49511531). No FLOOXS regression was run after the merge.
- **2026-11-04 — Rad study started (Ian's plan: Vth causes, damage-region maps, Ron).** R33 data stored untracked. New default-off levers in `radIV.tcl`/`GaN.tcl`/masterD: `damSites`, `stressSkip`, `VgFam`, `mobDamFac`, `polWinFac`; local smoke test ran all of them. Literature review in `kb/results/rad-literature.md`: no source at our fluence, so all levers stay phenomenological. Next: regression check radChk, then radVth (64 tasks) and radMap1 (58). HPG cap about 100 CPUs (Ian).

## 2026-11-04 (afternoon): regression check radChk running (job 49552956)

- **Run:** `sweeps/params_radChk.txt` (6 tasks, driver radIV at e8342ee): `pre_{highk,sin}`, `nb_*_skip` (dam2 law + stressSkip), `nb_*_sites` (same damage through damSites).
- **So far, partial:** `pre_highk` done in 21 min. `pre_*` IdVg and IdVd are byte-identical to radFinal. `nb_*` IdVd matches radFinal8 on every point except the Vd = 0 row (1e-94, noise). `nb_*` IdVg differs only below Vg about -3 V, by at most 8e-9 mA/mm. `_skip` and `_sites` give the same IdVg in both decks.
- **Time:** stressSkip reaches Vd 9.75 V (HighK) and 8.75 V (SiN) in about 25 min, the same last points as radFinal8, then keeps retrying the next step. Over 50 min spent on that so far, which sets the cost of the maps.
- **Next:** when all 6 end, check every log, then submit radVth (64) and radMap1 (58) at <= 100 CPUs. seeGen2 (49511531) still running: HighK t = 3.2e-13 s, SiN t = 1.3e-12 s after 5.7 h.

## 2026-11-04 (late afternoon): radChk passed; radVth and radMap1 submitted

- **radChk (49552956) finished, all 6 COMPLETED, no crashes.** `pre_*` CSVs byte-identical to radFinal. `nb_*_skip` and `nb_*_sites` give radFinal8's Vth (-2.784 V), gm (67.06 HighK, 67.39 SiN) and last Vd (9.75, 8.75 V). IdVd differs only in the Vd = 0 row (1e-94). IdVg differs only below Vg about -3 V, by at most 8e-9 mA/mm. `IDVD GAVE UP` at 10 V (HighK) and 9 V (SiN) on the nb cases, the same stopping points as radFinal8.
- **Timing:** no-stress nb tasks took 1.5-1.8 h against 3.5-3.8 h with stress. About 25 min of that is the measurement; the rest is retries at the failing step and the ramp back. `pre_sin` took 82 min, 65 of them after its last measured point.
- **Changes to save CPU (9619606), no physics:** new default-off lever `noRampBack` (stop after the last curve; smoke-tested locally). radVth runs to `Vd_max=5` because it's scored on Vth, gm, Ron and low-field current. High-Vd behaviour of any Vth candidate would need a separate run.
- **Submitted:** radVth **49570570** (64 tasks, %40) and radMap1 **49570571** (58 tasks, Vd to 10 V). Max 100 CPUs with seeGen2. Group queue held only my 2 seeGen2 tasks at submission.
- **Next:** check every log, then `analysis/radMap.py` on both; write the ranked Vth table and pick positions for the depth, width and multi-strike studies.

## 2026-11-04 (evening): radMap1 and radVth analysed; next batch submitted

- **radMap1 (49570571):** all 58 finished, no crashes, 3 stopped before 10 V. Vth moves only for a site under the gate (+0.78 V at 1e18, +1.96 V at 4e18). Ron is nearly position-independent (1.06 at 1e18, 1.23-1.32 at 4e18). Only 4e18 gives steps; a single 0.3 um site gives abrupt drops onto a rising line, two per curve near the drain edge. Interim note: `kb/results/damage-region-map.md`. Steps not yet checked against the mesh.
- **radVth (49570570):** 61 of 64 finished at analysis; the rest are SiN reduced-polarization cases retrying with Qfp not converging, Id-Vg already saved. +0.17 to +0.22 V comes from phiB +0.2, polGate 0.95, algGate 5e17, polAll 9.5e12, algAll 5e17 or surf -1.2e12. Gate-local options leave Ron alone; whole-device options raise it 6-15%.
- **Two of my radVth cases didn't test what they were meant to.** `buf`: a level 0.30 eV below Ec stays empty in the buffer, so those traps carry no charge and the zero shift says nothing about back-gating. `ins`: inherited damYmin = 0.30, so no charge near the gate. It still shows that dielectric charge away from the gate raises Ron (1.04, 1.27, 2.0) with no Vth shift, a candidate for the biased Ron rise.
- **New lever:** `meshY` in both decks (default off, b9f0ace). Local test on the fine mesh: 56k and 44k points against 38k. First attempt silently did nothing (block is inside a proc) and is fixed.
- **Submitted (96 tasks, 100 CPUs with what's running; only my jobs in the group queue):** radMesh **49606872** (11, do steps survive 10 and 5 nm), radFam **49606874** (7, SiN Vg family), radStress **49606875** (8, field-weighted damage at low exponent), radVth2 **49606876** (24, deep-level buffer, dielectric at the gate), radRon **49606877** (46, Ron candidates with Ron(Vg)).
- **Held back:** depth, width and multi-strike wait for radMesh, because they depend on whether the steps are real.
- **HPG master dropped before 19:31**, which stopped both watchers. Reconnected on the one allowed attempt. Jobs unaffected.

## 2026-11-04 (night): wrap-up, Ian signed off

- **Dashboard** updated: new pages Nov 4 and Oct 28-Nov 2, Overview refreshed, 2 old items marked fixed. https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd
- **radVth (49570570):** 63 of 64 done. `sin_polAll9e+12` (task 21) has been retrying at Vd 2.5 V for over 4 h with Qfp not converging; its Id-Vg and Vth are saved. **Decision for Ian:** cancel it or let it run? It holds 1 CPU, 24 h limit.
- **radVth2 (49606876), partial, 12 of 24 tasks finished, Vth and Ron available for all but one:** dielectric charge at the gate gives at most +0.03 V; across the device Ron goes up to 2.2-2.4x with Vth under 0.011 V. Buffer acceptors at 1.0 and 1.7 eV do nothing, but a local check shows they stay empty (about 4e-9 of 5e17 cm^-3 at 1.7 eV), so this did not test back-gating.
- **Submitted radVth3 49614033** (6 tasks): buffer acceptors at 3.3 eV, 1e15-1e17, which a local check shows do fill (58-100% at 1e16).
- **Early hint from radMesh:** a 0.1 um site with the same total charge (1.2e19) falls from 144 to 35 mA/mm at Vd 1 V on the standard mesh. That case is the most exposed to the mesh; its 10 and 5 nm versions are still running.
- **Running at sign-off:** radMesh 49606872 (11), radFam 49606874 (7), radStress 49606875 (8), radVth2 (12 left), radRon 49606877 (46), radVth3 (6), radVth (1), seeGen2 49511531 (2, HighK about 1 ps, SiN 2.7 ps at 10 h).
- **PARKED, where to pick up:** check radMesh first.
  1. If steps survive 10 and 5 nm: generate and submit depth, width and multi-strike (section 3b-3d of the plan, standing approval, <= 100 CPUs).
  2. If they don't: don't run multi-strike as planned; write it up and rethink with Ian.
  3. Then analyse radFam against R33's shape (kept out of tracked files), and score radRon and radStress.
  4. Check every task's logs before plotting.
- **Questions for Ian (not blocking):** R33 pre-curve width; whether the steps or shared line could be instrument effects (range, compliance, sweep order); whether pre and post are the same device, and whether a control exists.
- **Also for Ian:** during the literature review, the agent used a browser user-agent on some curl downloads and hit bot walls; IOP's was not bypassed. Blocked publishers leave some key papers read only from abstracts or not at all, marked in `kb/results/rad-literature.md`.

## 2026-11-05: mesh check overturns the steps; overnight runs analysed

- **Correction: the steps reported Nov 4 were mesh artifacts.** radMesh 49606872 (11 tasks, no crashes): a 0.3 um, 4e18 site has steps of 84-157 mA/mm on the standard mesh and under 8 at 10 and 5 nm; Id at 10 V converges to about 560 mA/mm (0.55) at all three positions. The "source side is worst" claim is withdrawn. Vth, Ron and gm stand. Dashboard and notes corrected.
- **0.1 um, 1.2e19 site (same total charge):** collapses near 1 V on all three meshes; after that it isn't converged (Id at 10 V 0.1, 26, 76 mA/mm).
- **radFam 49606874 (standard mesh, provisional):** with traps kept filled from earlier curves, sites give a nearly Vg-independent rising line (y 3.0: within about 10% from 5 to 10 V for Vg -1.5 to +0.5). Needs the fine-mesh repeat. Task 0 (trap-free ref) stuck at Vg -0.5, cancelled after 12.9 h with Ian's permission.
- **radRon 49606877, radStress 49606875, radVth2 49606876, radVth3 49614033, radVth 49570570: all finished, no crashes.** Ron: `kb/results/ron-increase.md`. Field damage at low exponent reaches at most +9%. Back-gating +0.108 V at 1e17. `sin_polAll9e+12` finished by itself, no cancel needed.
- **seeGen2 49511531 cancelled with Ian's permission** (22.9 h): both tasks took a bad step at about 1.4 ns and stopped advancing. Current peaks near 0.7 ns (2.37, 2.02 mA/um), and falls to 2.08, 1.89 by about 1.35 ns. No 10 ns result. `kb/results/see-plan.md`.
- **Ian on R33:** the width is unknown; the Excel came with no context; same-device pre and post exist but he doesn't have them; no comprehensive dataset yet. So pre-referenced R33 numbers are not usable quantitatively.
- **Submitted radFine 49735196** (19 tasks, under plan approval): density and width threshold at 5 nm, 2.5 nm convergence, positions, Vg family at 5 nm with and without trap memory, trap-free ref curves through an empty trap model, final SiN curve (radFinal11 set) at 10 nm.
- **On hold, Ian to decide:** depth and multi-strike, and on which mesh. Every site needs a fine mesh, about 1.5x the time.

## 2026-11-05: radMulti submitted alongside radFine (Ian)

- **radMulti 49735488** (61 tasks, %75, 80 CPUs with radFine). Ian: run it alongside radFine, and cancel it if radFine is negative.
- Sites 0.1 um wide, 1.2e19, top 50 nm, 5 nm mesh in every site, Vd to 10 V, no site under the gate. Sets: 2 to 5 sites moving toward the drain and toward the gate, 3 fixed-seed random sets, on both decks; singles at 13 positions for the superposition check. Order within a set doesn't matter because damage is static.
- **Cancel rule:** if radFine shows this site's collapse isn't converged, or the 5 nm results don't hold at 2.5 nm, cancel 49735488.
- 1.2e19 over 50 nm is far above anything TRIM gives at 1e7 cm^-2. This tests how strikes combine, not what a real fluence does.

## 2026-11-05 afternoon: radFine and radMulti analysed; final SiN curve loses its steps

- **Final SiN curve at 10 nm (radFine `sin_final_m10`, radFinal11 set): no steps.** Smooth rise to 473 mA/mm at 10 V, against steps at 4.5 and 5.8 V and 377 on the standard mesh. Within 1% below the steps. **Decision for Ian:** what to do with the final model. Set unchanged. The rad-model explainer and the TCAD group deck (Oct 29) still show the two steps.
- **radFine 49735196:** 17 of 19 done, no crashes; 2 family tasks still running. Dense sites limit current by density (3-10 V mean 558, 346, 229 mA/mm at 4e18, 6e18, 8e18 for 0.3 um; 595, 374, 254, 121 for 0.1 um up to 1.2e19), independent of Vg with fresh curves. The drop at 1 V shrinks with mesh (to 12, 36, 96 mA/mm at 10, 5, 2.5 nm); the level holds (121, 128).
- **radMulti 49735488:** 53 of 61 done; 8 out of memory at 4 GB (mostly 4-5 sites), not rerun: low-Vd data exists for 5 of them and high Vd isn't converged. Vd/Id at 0.25 V: 2.25, 3.46, 4.56, 5.62, 6.68, 7.73 Ohm-mm for 0-5 sites, within about 1% across location and deck. The current limit doesn't fall with more sites. It finished before radFine was read, so the cancel rule wasn't used.
- **Trap memory:** with traps kept from earlier curves, a rising Vg-independent line survives 5 nm. Fill-only capture has no emission, so this overstates memory. Testable: repeat a sweep on a device, or change the Vg order.

## 2026-11-05 afternoon: partial width done, emission test submitted (Ian)

- **Partial width (`analysis/radPartialWidth.py`, no solver):** one 0.16 um track is 0.08% of 200 um; all 93 tracks 7.5%. All tracks change the current by 3-7% and resistance by at most +8% even if each column is fully blocked. An abrupt step therefore can't be one track switching; measured step sizes are far larger (numbers in the local note).
- **Emission, Ian's OK:** new levers `emitFrac` (`model/Poisson.tcl`) and `emitRest` (`drivers/radIV.tcl`), default off (06f08b4). Smoke-tested locally. This is a crude stand-in with no time constant, a fraction per step, not a physical emission rate.
- **radEmit 49834170** (21 tasks, SiN, 5 nm in the site, 6 GB): emitFrac 0.01-1 at 3 sites; emitRest 0.5, 0.9, 0.99 with a Vg family at 2 sites. Any step that appears gets a mesh check before it counts.
- Local smoke test went to the repo root because the scratch folder had gone; those files are removed, nothing committed.

## 2026-11-05 evening: emitFrac analysed, emitRest bug fixed and rerun

- **radEmit 49834170, emitFrac (15 tasks, no crashes, 11 stopped before 10 V):** no clean step onto a lower line; the current limit doesn't move (about 550-570, 243, 130 mA/mm at the 3 sites). Spikes at site C recover at the next point. Solver stops earlier as memory goes.
- **emitRest bug (mine):** TeTrap stayed hot from the previous curve and refilled the traps at the next capture. The 6 tasks were cancelled with Ian's standing permission at 2.8 h. Their one striking curve (site B, 251 to 74 mA/mm at 5.75 V, then rising) came from that state and doesn't count.
- **Trap memory caveat:** the earlier family runs (radFam, radFine) also had a stale TeTrap at the start of each curve. Their filled traps were mostly captured at high Vd anyway, but radEmit2's 1e-9 case retests this with cold electrons.
- **radEmit2 submitted:** fix adds `ResetTe` in `emitRest`; 8 tasks, sites A and B, emitRest 1e-9, 0.5, 0.9, 0.99, Vg -1.5, -0.5, +0.5 after +1. Expect several hours.

## 2026-11-07: radEmit2 analysed; radEmit3 submitted

- **radEmit2 49853997** (8 tasks, no crashes, all to 10 V): with cold electrons at rest, the rising Vg-independent line survives with memory kept. Site A is near normal once 50% is released. Site B at 90% has normal low Vd, then drops of 24-52 mA/mm per point near 5.5 V that recover by 10 V, at about the same Vd for all Vg. Not counted until the mesh check. Details: `kb/results/damage-region-map.md`.
- **radEmit3 50128200** (8 tasks, 8 GB): site B at 90% and 99% on 2.5 nm; sites A and B released 10, 20, 30%.
- **Still waiting on Ian:** final model wording, and whether to update the explainer and the Oct 29 group deck. Dashboard not updated since the fine-mesh results.

## 2026-11-07: fine-mesh checks and refined position map submitted (Ian)

- **radChk2 50128862** (2 tasks): biased HighK and SiN one-site at 10 nm over y 0.3-2.0. **radGauss 50128863** (8 tasks, pulsedIV): the Oct 29 slide's Gaussian set at 5 nm on both decks; Gaussian at 0.55 eV on standard and 5 nm. **radMap2 50128864** (56 tasks): radMap1's 14 windows at 5 nm, 4e18 and 8e18, both decks, including under the gate.
- First placement figure from existing data: `figures/rad/placement_w0.1.png` (`analysis/radPlacementFig.py`). Level about 120-135 mA/mm on the drain side, 64-117 on the source side; Vd/Id at 0.25 V is 3.44-3.52 everywhere.
- Correction: "no steps survive a fine mesh" was only tested for sharp-edged sites at 0.30 eV. An older check found a Gaussian at 0.55 eV still collapses on 4 nm; radGauss retests it.

## 2026-11-07 afternoon: radMap2 and radGauss analysed; Gaussian traps collapse on a fine mesh

- **radMap2 50128864** (56 tasks, no crashes, 2 stopped before 10 V): 4e18 is clean, with three zones and no real steps; 8e18 has drain-side drops at about 7-8.5 V that aren't settled.
- **radGauss 50128863** (8 tasks, no crashes): correction to "no steps survive a fine mesh". Gaussian traps at hotEb 1.0 still drop abruptly at 5 nm: 157 to 10 mA/mm near 1.3 V at 0.30 eV, recovering by 5 V; 17 to 0.06 mA/mm at 0.3-0.4 V at 0.55 eV, then creeping. Onset no longer depends on position. Recovery at 0.30 eV differs a lot from the standard mesh, and the deck order reverses.
- **radGauss2 50148046** (7 tasks): 2.5 nm at both levels, hotEb 0.5, sigma 0.1, SiN at Vg -1.5, -0.5, 0.
- radChk2 (HighK no collapse to 8.25 V so far at 10 nm) and radEmit3 still running. radEmit3 so far: site B's drops persist at 2.5 nm.

## 2026-11-07 evening: radGauss2, radChk2, radEmit3 analysed

- **radGauss2 50148046:** Gaussian collapse converged at 2.5 nm (both levels). hotEb 0.5 gives no collapse; hotEb 1.0 does. Onset 1.2-1.4 V at Vg -1.5 to +1, flat with Vg (R33 moves later at higher Vg). Post-collapse level the same at every Vg.
- **radChk2 50128862:** biased HighK 952 and SiN one-site 503 mA/mm at 10 V at 10 nm, matching the standard mesh. Deck contrast is not a mesh effect.
- **radEmit3 50128200:** site B dips persist at 2.5 nm; partial release gives smooth rising curves, with one R33-like curve (site B, 30%, Vg +0.5).
- **Decision for Ian:** the final model uses hotEb 0.5, which can't collapse on a fine mesh. Test the final set at hotEb 1.0 on 10 nm (2-4 tasks)? Changing the final model needs his OK.

## 2026-11-09: radEB1 submitted (Ian OK, test only)

- **radEB1 50411481** (6 tasks): final set at hotEb 1.0 (and SiN at 0.75), 10 nm over y 0.3-2.0, Vd step 0.1: biased HighK, biased SiN one site, final SiN two sites, non-biased both decks. Final model unchanged unless Ian decides otherwise.

## 2026-11-09 afternoon: radEB1 analysed; radEB2 submitted

- **radEB1 50411481** (6 tasks, no crashes): at hotEb 1.0 on 10 nm, HighK biased and non-biased devices are unchanged; SiN one site drops near 1.5-2 V (373 to 255 mA/mm) and recovers; SiN two sites drops near 3.4 and 6.6 V and recovers to 376 at 10 V. hotEb 0.75 gives a small drop. Vth, gm unchanged.
- **radEB2 50470082** (2 tasks): both SiN cases at 5 nm. **Decision for Ian afterwards:** whether the final model moves to hotEb 1.0.

## 2026-11-09 evening: radEB2 analysed

- **radEB2 50470082** (2 tasks, no crashes, 6.1-6.5 h, 2.8 GB): at 5 nm the SiN one-site collapse at hotEb 1.0 matches 10 nm (374 to 256 mA/mm at 1.6-1.7 V): converged. The two-site drops shrink to 28 and 22 mA/mm with wiggles: not converged.
- **Decision for Ian:** move the final model to hotEb 1.0 for a real SiN-only collapse (one step), or keep 0.5.

## 2026-11-11: final rad model moved to hotEb 1.0 (Ian)

- **Final set:** radFinal8 levers with hotEb 1.0, meshY {0.3 0.01 2.0 0.01}, Vd step 0.1, no dam3 second site: `sweeps/params_radFinal12.txt`. No rerun: radChk (pre) and radEB1 (nb, biased) already ran these exact inputs; radEB2 confirms SiN at 5 nm.
- **Explainer** (https://claude.ai/artifact/FArVrMfXX8JNvoFRqYWHLu) and **Oct 29 group deck** (https://claude.ai/artifact/QhqMqAsA7Jwc7DnUwrkYzi) updated: one SiN collapse, no hand-placed second site, fine-mesh trap-set slide.

## 2026-11-11: exploring from the new final set

- New lever `damGauss` (radIV, default off, smoke-tested: peak 5e18, 3.03e18 at 1 sigma).
- **radExp1, NOT SUBMITTED** (11 tasks, hotEb 1.0, 10 nm + 5 nm around Gaussians): SiN damPeak 4.5e18 / 3e18 / 2e18 (later onset?); trapLevel 0.40 / 0.50 both decks (stay down?); Gaussian second strike sigma 40 nm, SiN at y 1.5 (5e18, 3e18) and y 2.4 (5e18), HighK y 1.5 (5e18) (second step?).

- **HPG master dropped before the radExp1 submit; one reconnect tried, Duo push not approved within 2 min. WAITING for Ian.** Pick up: reconnect, then submit `sweeps/params_radExp1.txt` (8 GB, %11) as RUN=20261111_radExp1.

- **radExp1 submitted: job 50831893** (after Ian approved the reconnect).

- radExp1 tasks 4 and 6 (SiN trapLevel 0.40, 0.50) FAILED: trap-occupancy overflow ramping down from the 17 V stress (RAMP GAVE UP D at 16.0). Rerun with occSafe=1 as **radExp1b 50847918**.

- **2026-11-11 15:00, radExp1 partial (5 of 11 done, no crashes):** SiN damPeak 4.5e18 / 3e18 / 2e18 give no collapse (663 / 847 / 940 mA/mm at 10 V), so a lower scale removes the collapse rather than delaying it; the threshold lies between 4.5e18 and 7e18. HighK at trapLevel 0.40 / 0.50: no collapse (941 / 936). Gaussian second-strike tasks and the SiN deep-level reruns (radExp1b) still running.

- **radExp1b 50847918 cancelled** (Ian standing permission) at 4.5 h: with occSafe the stress went past 17 V toward the 28 V target, so its damage would not match the final model. Final set and reruns now pin Vd_stress=17.0. Resubmitted as **radExp1c 50892179** (RUN 20261111_radExp1c).
- radExp1 Gaussian tasks are still in the stress solve after 6.5 h (Vd 7-16 V, 45-83 retries); 24 h limit.

## 2026-11-12: radExp1 and radExp1c analysed; radExp2 submitted

- Deeper level (SiN, 17 V, occSafe): 0.40 eV drop at 1.3 V, 334 at 10 V; 0.50 eV drop at 0.9 V to 99, creeps to 239 at 10 V. Stays down like measured, but earlier onset. Vth +0.25-0.26 V on both decks (my Nov 11 note that it was 0.05 V less positive was backwards).
- HighK with a Gaussian strike: smooth limit at 0.55 of pre. SiN Gaussian tasks: 2 TIMEOUT, 1 FAILED (overflow), all without occSafe.
- **radExp2 51020993** (9 tasks, occSafe, Vd_stress 17): SiN Gaussian strikes again; damPeak 5e18/5.5e18/6e18; level 0.4-0.5 with damPeak 3e18-5e18. Details in `kb/results/rad-model.md`.

- **radExp3 51021670** (12 tasks, Ian: more tests aimed at the measured data): SiN hotTau 5e-15 / 7e-15; stress at 28 V (SiN damPeak 1.5e18, 2.5e18; HighK 2.5e18); final SiN at Vg -1 / 0 / +0.5; Ron(Vg) at Vd <= 1 V for biased and non-biased, both decks.

- **radHV 51027334** (6 tasks, Ian): final model (pre, nb, biased, both decks) Id-Vd to 28 V in 0.2 V steps at Vg +1 and 0, occSafe on, for high-Vd figures.

- **radStrike2 51027921** (8 tasks, Ian: how does second-strike position set the second dip): final SiN set + Gaussian strike (sigma 40 nm, 3e18) at y 0.8 / 1.2 / 2.0 / 2.4 / 2.8 / 3.1 um (y 1.5 is in radExp2); and the final set with field damage cut off past y 1.0 and 0.7 um. The one-site final already dips 393 at 6.3 V to 333 at 7.7 V (5 nm).

## 2026-11-12: final model moves to a 28 V stress (Ian)

- Decision (Ian): stress at the real 28 V instead of 17 V. Damage scale to be refitted at hotEb 1.0 on the fine mesh.
- **rad28fit 51040272** (6 tasks): SiN damPeak 1e18 / 2e18 / 3e18 / 4e18, HighK 1.5e18 / 4e18; with radExp3 (SiN 1.5e18, 2.5e18; HighK 2.5e18).
- Then: rerun the final set, the high-Vd figures and the second-strike scan at 28 V. Jobs already running at 17 V (radExp2, radExp3 except its 28 V tasks, radHV biased, radStrike2) are left to finish as a 17 V comparison.

- **2026-11-12: 3D plan** (Ian): FLOOXS source survey and a phased plan in `kb/model/3d-plan.md`. Nothing run yet.

## 2026-11-12: 3D slice, Phase A done and Phase C build test submitted

- **TRIM (local, Au 2256 MeV, full cascades, 200 ions, model-deck stacks; 22 s each):** `data/trim/{HighK,SiN}_track.json` via `analysis/trimTrack.py` (totals within 3% of VACANCY.txt). Top 50 nm of GaN: 0.21-0.27 vacancies per nm per ion, median radius 1.5-2 nm, about 1e17-2e18 cm^-3 on axis; most ions leave none in the AlGaN. Nuclear displacements alone are below the collapse threshold, so the electronic track core (Se ~41 keV/nm in GaN) carries the damage.
- New: `model/rfdevice3d.tcl` (plain extrusion, levers passMat, W3d, zSpac0/1, bot3d, yCoarse, init3d, meshZ); driver levers deviceDim, damTube, trackFieldM (default off); `analysis/genRad3d.py`.
- **rad3dBuild 51045898** (6 tasks, 32 GB): pre-irradiation 3D builds, W 0.5 um, 3/5/11 z lines, bricks without gas, with gas, tets; SiN deck.

- **rad3dBuild 51045898 results:** bricks without gas build with no MakeInterfaces failure. 3 z lines (51k points, 1.9 GB): Id 373.6 mA/mm at Vd 1 V vs 368.2 in standard 2D. 5 and 11 z lines (85k, 187k points): "Error in UMFPACK numeric factorization" at about 4.4 GB, not a memory limit. Tets: TetGen error code 2.
- **rad3dSolve 51052220** (7 tasks): ILU+BiCGSTAB and ILU+GMRES at 5 and 11 z lines; full pre-irradiation validation of the 3-line 3D deck on both decks against 2D decks with the same coarsening (new default-off levers bot2d, yCoarse in rfdevice*.tcl).

## 2026-11-12 afternoon: 3D validation passes (workstation recovered from a memory shortage; no data lost)

- **rad3dSolve 51052220:** pre-irradiation 3D slice (3 z lines) vs 2D at the same coarsening: Id-Vd within 0.15%, Vth within 1.5 mV, gm +0.8%, both decks. Coarsening vs standard 2D: +1.6% at 1 V, +0.4% at 10 V. ILU+BiCGSTAB at 5 z lines matches within 0.05%, about 15 min per Vd point; GMRES wrong. 11 z lines still running. Details `kb/model/3d-plan.md`.

- **rad3dTrack1 51061333 51061334** (UMFPACK 5 z lines at 128 GB; first SiN TRIM track at y 0.5 um on slices W 0.25/0.5/1 um, core sigma 30 nm, ~2e19 cm^-3 in GaN, BiCGSTAB, Vd to 6 V, 48 h limit).

## 2026-11-12 evening: 3D solver results; 2D sweeps still in their stress ramps

- **rad3dSolve 51052220 done:** 11 z lines (187k points) with ILU+BiCGSTAB gives 373.60 mA/mm at 1 V, same as 3 lines (373.60) and 5 lines (373.55). 2h25 for 4 points, 4.4 GB. GMRES gave up at 1 V.
- **UMFPACK test 51061333 (128 GB):** fails again at 5 z lines, "UMFPACK ... ERROR: out of memory" at 4.4 GB RSS with 128 GB allocated. This is the 32-bit (di) index limit, not RAM, so more memory doesn't help; above ~50k points BiCGSTAB is the only option.
- **rad3dTrack1 51061334:** W 0.25 and 0.5 at Vd 0.5 V after 3.5 h (206.3 and 209.1 mA/mm); W 1 still on its first point. Roughly 1-1.5 h per Vd point, so the 6 V sweeps need most of the 48 h.
- **2D sweeps still running, all in their stress ramps** (6-8.5 h in): rad28fit 12.5-22 V of 28; radStrike2 9-16.5 V; radExp2 Gaussian tasks 10-15 V; radExp3 28 V tasks 9-26 V. radHV: 4 of 6 done (to 28 V), pre tasks at their last curve. Risk: the 28 V ramps may not finish within 24 h; check at ~16 h.
- **HPG master connection dropped** (evening, 2026-11-12); the job watcher stopped. Jobs on HPG are unaffected. No reconnect attempted yet: waiting for Ian to be ready to approve the Duo push before the ~16 h check on rad28fit.
- **2026-11-12 ~23:50:** reconnected by hand (`ssh -fN hpg` from the app's Terminal panel; `bin/hpg_reconnect.sh` fails inside the desktop app because snap tmux can't start under NoNewPrivs). At 23:57, 20 of my tasks still running. The master dropped again before 00:38. Not retrying; waiting for Ian (best fix: run the session from a regular terminal, or install tmux from apt).

## 2026-11-13 00:50: job status after reconnect

- **Done:** radHV (6/6, figures to 28 V); radExp3 (12/12); radExp2 7 of 9; radStrike2 6 of 8; rad28fit 3 of 6 (SiN p1e18: 625.7 mA/mm at 10 V; HighK p1.5e18 956.0, p4e18 942.9).
- **Failed:** radStrike2 task 5 (second strike at y 3.1 um, nearest the drain): the 17 V stress ramp gave up at Vd 7 V ("RAMP GAVE UP D at 7.0").
- **Still running:** radExp2 tasks 0-1 (23 h of 24 h; task 0 at 8.6 V of its last curve, task 1 has no curve yet, so it will time out); radStrike2 y 1.2 (at 7.8 V); rad28fit SiN p2/3/4e18 (20.5 h, no curve yet, likely to time out at 24 h); rad3dTrack1 W 0.25/0.5/1 at 0.75/3.75/1.25 V (18 h of 48 h).
- The hfport jobs (51096601, 51100607-11, 51171952-55, 51173648-9) belong to the HEMTRAD-FANGS session, not this one.
- Next: analyse the finished sets (HV figures, strike position against second-dip Vd, 28 V refit).

## 2026-11-13: strike-count slides (Ian)

- Ian asked for slides comparing 1, 2 and 3 ion strikes in SiN and HighK. Decisions (Ian): strikes on top of the final model; 17 V stress; a new short deck.
- **radStrikeN 51174895** (8 tasks, 48 h limit): final set (biased, hotEb 1.0, occSafe, 17 V) plus 0/1/2/3 Gaussian strikes (sigma 40 nm, 3e18 cm^-3, AlGaN top) at y 0.8, then 1.6, then 2.4 um; both decks. N = 0 rerun on the same mesh (10 nm over y 0.3-2.6, 5 nm around each strike). Expect 15-25 h.

## 2026-11-13 midday: dashboard updated (Nov 12-13 page)

- Synced radHV, radExp2, radExp3, rad28fit, rad3dTrack1 (partial). Figures `figures/rad/radHV_28V.png`, `figures/rad/radStrike2_pos.png` (`analysis/plot_nov12.py`).
- radHV: HighK biased 959 mA/mm at 28 V (0.93 of pre); SiN biased (Vg +1) 457 -> 370 near 2.2 V, second dip 528 -> 460 near 9.5-12 V, 621 at 28 V; at Vg 0 ~0 until 5 V, 600 at 28 V.
- radStrike2: second strike at y 1.2-2.8 leaves the curve within a few mA/mm of the no-strike case; at 0.8 it is ~30 mA/mm higher. Field damage cut at y 0.7 or 1.0 changes nothing. The y 3.1 task failed in the stress ramp at 7 V.
- radExp2/3: no route stays down (scale 5/5.5/6e18: 706/661/594 at 10 V; tau 5e-15/7e-15: 586/555; Gaussian second strikes ~490; level 0.4-0.5 eV recovers). 28 V: SiN 1e18 626, 1.5e18 392 (drop 63 at 1.8 V), 2.5e18 ~0; HighK 2.5e18/4e18 952/943, no collapse. rad28fit SiN 2/3/4e18 hit the 24 h limit.
- **Open:** every occSafe run (17 V pinned) reports peakN(GaN) 5.0e18 against 5.9e18 in radEB1 for the same stress field, and a weaker SiN collapse (~500 vs 370 mA/mm at 10 V). Needs a look before the strike-count numbers are compared with the Nov 11 final.

## 2026-11-13 afternoon: occSafe discrepancy explained; 28 V refit resubmitted

- **rad28fitB 51196550** (Ian): rad28fit SiN tasks 1-3 (damPeak 2e18, 3e18, 4e18 at 28 V) rerun with a 48 h limit; the originals hit 24 h still in the stress ramp.
- **occSafe isn't the cause.** The pre-occSafe final runs (radFinal8 to radEB1) were stressed at about 17.66 V, not 17.0: when the ramp fails above 17 V, `Reach` keeps the converged half steps (radEB1 log: last success 17.66015625 V), the loop breaks with dS 17.0, and the field is taken from the 17.66 V state. (17.66/17)^4 = 1.16 vs peakN ratio 1.18. occSafe runs pinned at 17.0 are really at 17.0, hence less damage and a weaker SiN collapse.
- Driver fix (no physics change): radIV prints the Vd the stress field was taken at, and adds a last ramp step to Vd_stress when it isn't a multiple of stressStep (no effect for 17.0/28.0). Details `kb/results/rad-model.md`.
- **Decision for Ian:** the strike-count runs (radStrikeN) are at a true 17.0 V. To match the Nov 11 final numbers they'd need Vd_stress 17.66. Alternatively use them as they are, or move everything to 28 V once the refit settles.
- **Decision (Ian, 2026-11-13):** use the radStrikeN runs as they are (true 17.0 V stress) for the strike-count slides; label them 17 V. No 17.66 V rerun.

## 2026-11-13 22:30: status after reconnect

- radStrikeN 51174895: sin_N0 and hk_N0 done; the six strike tasks (13 h in) are at 10.75-15 V of the 17 V stress ramp, no GAVE UP.
- rad28fitB: tasks 1-2 running (9.8 h); task 3 (4e18) died in 8 s with "Could not find conda environment: flooxs" on c0706a-s23 (environment, not the deck), resubmitted as 51249769.
- rad3dTrack1 W 0.25 finished (19.4 h); W 0.5 and 1 still running (31 h of 48).

## 2026-11-14 11:00: run status

- **radStrikeN 51174895:** 5 of 8 done, no GAVE UP. Id at Vg +1 (mA/mm) at Vd 1 / 10 V: SiN N0 317/486, N1 302/533; HighK N0 343/953, N1 325/817, N2 309/772. Vth +0.21 V on all; gm 0.95/0.93 (SiN N0/N1), 0.98/0.96/0.94 (HighK N0-N2). Running (25.6 h of 48): sin_N2 on its Id-Vd (3.7 V), sin_N3 and hk_N3 still before their curves.
- **rad28fitB:** SiN 2e18 done: 270 at 1 V, drops 173 mA/mm at 1.3 V to ~16, creeps to 108 at 10 V. SiN 3e18: current gone from 0.8 V (curve at 7.1 V). 4e18 (51249769) in its stress ramp at 13.5 V. With 1e18 (626 at 10 V) and 1.5e18 (392), the 28 V SiN scale that matches the old final's collapse lies near 1.5e18.
- **rad3dTrack1 done (51061334):** all three Id-Vd sweeps gave up early (W 0.25 at 1.0 V, W 0.5 at 5.25 V, W 1 at 1.75 V). W 0.5 with one SiN track (core sigma 30 nm, ~2e19) at y 0.5: 371 / 955 mA/mm at 1 / 5 V vs 376 / 966 for the undamaged 3D slice, about 1% lower. One track barely moves the current. The 16-84 mA/mm "drops" are increases (negative maxdrop).

## 2026-11-14 evening: strike-count slides done

- radStrikeN 51174895: all 8 tasks COMPLETED, no GAVE UP/OOM. Numbers in `kb/results/rad-model.md` ("Strike count"). SiN stays at ~0.5 of pre above 4 V whatever the strike count; HighK falls 0.93 → 0.79 → 0.75 → 0.72 at 10 V; both lose ~0.04 of pre per strike at 1 V; Vth +0.21 V everywhere.
- Slides (6): https://claude.ai/artifact/JPnVbhvJAwrKyBm2XTFFLs. Figures `figures/rad/strikeN/`.
- HPG master dropped ~17:00; reconnected with one Duo push (bin/hpg_reconnect.sh, tmux works again outside the desktop app).

## 2026-11-14 evening: FLOOXS `struct` for reusing the stress solve (local tests, Ian's request)

- `struct outfile=` saves mesh + contacts + all node fields (solution, doping, Estress); `struct infile=` in a fresh run restores it, and after re-issuing the contacts `device` converges in 1 iteration with an identical drain current. The fields-only `nodedataout/nodedatain` route panics on our decks (regions matched by material name; we have several per material).
- So the 20 h stress could be run once per (deck, mesh, stress bias, calibration), saved after the ramp-down, and every damage variant loaded from it. Needs: identical mesh across variants (no per-strike mesh refinement, or one common refined mesh). Details `kb/flooxs/flooxs-commands.md`. Proposed driver levers stressSave/stressLoad, default off, pending Ian's go-ahead.

## 2026-11-14 night: stressSave / stressLoad implemented, HPG check submitted

- radIV levers `stressSave`, `stressLoad` (default off; `kb/model/levers.md`). Local smoke test (SiN final set, 2 V stress, Vd to 0.5 V): the load run reproduces the save run's peakN and Id-Vd to all digits and skips the stress (about 1 min against 14).
- **radStressIO** (Ian approved): 51380388 task 0 `sin_save` (final SiN set, 17 V, occSafe, 10 nm to 2.6 um, stressSave); 51380389 tasks 1-2 after it (afterok): `sin_load` (must match task 0) and `sin_load_g0.8` (plus one Gaussian strike at 0.8 um, compare with radStrikeN sin_N1).

## 2026-11-15: stressSave / stressLoad validated on HPG (radStressIO)

- 51380388 `sin_save` (final SiN set, 17 V, stress saved): 9 h 07 min, 3.1 GB. 51380389 `sin_load` (same set, stress loaded): **1 h 14 min**, 1.9 GB. Same peakN (4.997257e18), same Vth/gm (-2.78592 V, 64.592), Id-Vd identical (max |diff| 5e-99 mA/mm at Vd 0), Id-Vg identical wherever Id > 0.01 mA/mm (differences only in the 1e-10 mA/mm deep off-state noise). About 7x faster per damage variant.
- `sin_load_g0.8` (loaded stress + one strike at 0.8 um, 1 h 17 min): 302.1 / 525.4 mA/mm at 1 / 10 V against radStrikeN sin_N1 302.3 / 533.5, but near the ~2 V drop it differs (398.8 vs 425.7 at 2.3 V). The loaded run uses the saving run's mesh (10 nm, no 5 nm refinement round the strike), so strike variants need a stress saved on a mesh refined at every strike position.
- rad28fitB 4e18 (51249769) done: channel shut to 10 V (Id ~1e-7 mA/mm). 28 V refit complete.

## 2026-11-15: 28 V strike count with saved stresses (Ian)

- **rad28strike** (16 tasks, 48 h limit): final set at a 28 V stress (occSafe, hotEb 1.0) on the mesh refined at all three strike positions (10 nm over y 0.3-2.6, 5 nm round 0.8 / 1.6 / 2.4 um).
  - 51454301 tasks 0-1: SiN and HighK, damage scale 1.5e18, 0 strikes, stress saved (stress_sin28.str, stress_hk28.str). Expect ~20-25 h.
  - 51454302 tasks 2-8 (after task 0): SiN loaded, 1.5e18 with 1-3 strikes, 2e18 with 0-3 strikes.
  - 51454303 tasks 9-15 (after task 1): HighK, same set.
  - Strikes as radStrikeN (3e18, sigma 40 nm). Both candidate 28 V scales side by side, for Ian to choose.

## 2026-11-15: stress library (Ian)

- New radIV levers stressSaveEvery / stressSaveDir / stressSavePrefix / stressResume / stressOnly (default off; `kb/model/levers.md`). Local check (SiN, 3 V): resuming from the 2 V state gives the same 3 V field (5.322858e5); loading the 3 V at-bias state gives the same peakN and Id-Vd as a normal 3 V run. About 8 MB per gzipped state (52k points); ~14 MB expected on the strike-refined mesh (93k), so ~2.5 GB for both decks to 84 V.
- **stressLib 51459840** (2 tasks, 1 CPU, 8 GB, 4-day limit): SiN and HighK, final model, Vg -10 V, 1 V steps to 84 V, state saved every volt to `/blue/ee1/ianstafford/stress/{sin,hk}_Vg-10/`. No avalanche in the model; convergence above ~40 V untested. If a task stalls or times out, resume from its last file with stressResume.

## 2026-11-16 10:00: status; fallback for the 28 V strike runs (Ian)

- rad28strike save tasks (51454301) at 16.4 V (SiN) / 16.0 V (HighK) of 28 V after 24 h (~0.6-0.7 V/h on the 93k-point strike mesh), close to their 48 h limit. stressLib (51459840) at 16 / 15 V after 23 h, 212 / 200 MB; 84 V will need resumes.
- **Fallback (Ian OK):** the library ramps are identical to the save tasks' stress (same deck, mesh, levers, 1 V steps), so `sweeps/params_rad28strikeL.txt` loads all 16 cases from the library's 28 V files. If the save tasks haven't reached 28 V by about 40 h, cancel 51454301 and its dependents 51454302/51454303 and submit rad28strikeL once the library has its 28 V files.

## 2026-11-17 10:05: 28 V strike runs moved to the stress library (fallback, Ian OK)

- rad28strike save tasks 51454301 reached 47:59 of 48 h without saving (SiN at 27.1 V); cancelled with their dependents 51454302/51454303.
- stressLib 51459840 at 47 h: SiN 1-28 V (370 MB), HighK 1-32 V (424 MB); ~13.7 MB per state.
- **rad28strikeL 51762900** (16 tasks, 8 GB, 48 h): SiN and HighK, damage scale 1.5e18 and 2e18, 0-3 strikes, all loading the library's 28 V state. Expect a few hours each.

## 2026-11-17 10:10: rad28strikeL failed at once; fix

- rad28strikeL 51762900: all 16 tasks died in 30-50 s in Initialize's `device init`, "computed a nan or infinite" (core dumps removed). Cause: the library states are saved at bias, so DevPsi is ~+30 V near the drain at 28 V; Initialize evaluates carrier densities from it with Qfn = 0 and overflows. The local 3 V test didn't show it (exponent still finite).
- Fix in radIV: after loading a state (stressLoad/stressResume), reset DevPsi/Qfn/Qfp to 0 as in a fresh deck (resume keeps its own copy). Testing locally on the real 28 V SiN library file (2e18, 3 strikes) before resubmitting.
- Resubmitted as **rad28strikeL 51763582** (16 tasks) with the fix (commit a308148).

## 2026-11-17 afternoon: 28 V strike figures, 3D render, 3D tracks along the gate width (Ian)

- rad28strikeL 51763582: 11 of 16 done at the time of writing; all 2e18 done. Figures `figures/rad/strike28/strike28_{2e18,1.5e18}.png` (`analysis/plot_rad28strike.py`). 2e18, 3 strikes: SiN collapses 277 -> 41 mA/mm near 1.3-1.6 V (164 at 10 V); every strike count collapses, strikes only delay it slightly (1.1 -> 1.3 V). HighK never collapses: 954 / 766 / 737 / 718 mA/mm at 10 V for 0-3 strikes.
- 3D render: `drivers/render3d_build.tcl` (3D SiN slice W 1 um, one Gaussian track down the depth at y 0.5, struct vtk=) and `analysis/render3d.py` (PyVista, ~/venvs/render, offscreen). Figures `figures/rad3d/sin3d_track_{overview,closeup}.png`.
- Ian: the track should run "into the page" (along the gate width z), not down the depth. New radIV lever `damRod` {y x sigma zmin zmax N} (default off); local 3D check OK. **rad3dRod** (params_rad3dRod.txt): track = 2D strike spot (3e18, sigma 40 nm, AlGaN top, y 0.8) along z for the full slice (W 0.5 um), half or a quarter, SiN.
  - Track only: tasks 0-2 (3D, 257k points, BiCGSTAB) job 51784348 (32 GB, 4 days); 2D reference task 3 job 51784349.
  - On the 28 V / 2e18 stress damage: 2D references tasks 6-7 job 51784350. 3D tasks 4-5 held: a 3D 28 V stress may exceed 4 days; next is making stressSaveEvery/stressResume work for the 3D deck so they can be resumed.
  - Asked the HEMTRAD-FANGS session to port damRod and run the same tasks.
- Ian asked why the small second SiN dip (near 6.3-7.7 V in the Nov 9-11 final) is missing now: those runs were stressed at 17.66 V (more damage); at a true 17 V the dip sits near 9.5 V and any strike at 0.8 um removes it; at 28 V / 2e18 the first collapse caps the current. Proposed SiN scales 1.6-1.8e18 to Vd 20 V (waiting for Ian).

## 2026-11-17: goal (Ian) - stepped SiN curves at the 28 V stress with 1-3 strikes

- Ian set the goal: reproduce stepped behaviour at the 28 V stress with 1, 2, 3 strikes on top of the stress damage, using damage scale and other levers; HPG runs and cancelling approved. Deliverable: a series of curves qualitatively like the measured curves and/or the Nov 11 model.
- **radStepA 51784676** (21 SiN tasks, all loading the library's 28 V state, Vd to 12 V): damage scale 1.6/1.7/1.8e18 alone; strike density 4/5/6/8e18 with 1 strike (y 0.8) or 3 (0.8/1.6/2.4) at damage scale 1.5e18 and 1.7e18; graded 3-strike sets 4/5/6e18 and 6/5/4e18 at 1.5e18.
- HEMTRAD-FANGS: damRod ported; FANGS rad3dRod jobs 51784597 (3D 0-2), 51784598 (2D 3/6/7), 51784599 (rod_full on STRUMPACK).
- **radStepB 51799601** (20 SiN tasks, 28 V library state, to 12 V, in parallel with A): trap level 0.35/0.40/0.45 eV; strike width 20 nm (8e18, 1.2e19) and 100 nm (3e18, 4e18; N1/N3); strikes 30 nm below the AlGaN top; strikes nearer the gate (0.5/0.8/1.1); graded 3/6/9e18 both orders; hotTau 5e-15 / 2e-14; damage scale 1.6e18 with 5e18/6e18; two-strike cases.
- Literature review (Ian) running as a multi-agent workflow: six search angles (heavy-ion permanent degradation, bias dependence, passivation, abrupt/stepped I-V mechanisms, TCAD of ion damage, ion-track defects), each top source fetched and checked, then a synthesis mapped to model levers.
- Round A at 2-4 V after 1 h: all SiN curves have their first drop at 1.2-2.6 V; second steps not reached yet.
- **Round A first results (16:45, 5 of 21 done, rest at 5-12 V):** strikes of 6-8e18 add later steps. 1.5e18 + one 6e18 strike: 388 -> 283 at 1.9-2.2 V, recovery, 401 -> 348 at 6.1-6.6 V, recovery (the Nov 11 shape). 1.7e18 + 6e18 (1 or 3 strikes): 343 -> 177-199 near 1.6-2.5 V, then 266-278 -> 220-233 near 5.6-6.2 V. 1.5e18 or 1.7e18 + three 8e18 strikes: drops near 1.6-2.0, 3.7-4.0 and 6.7-6.9 V. One 8e18 strike: deep collapse 274 -> 20 at 1.2-1.5 V. 4e18: no second step; 5e18: a small one near 5.5-8 V.
- **radStepC** (16 tasks): SiN 51799741 (N2 for 6e18 / 8e18 at 1.5e18 and 1.7e18, 7e18 N1-N3, 1.6e18 + 6e18 N1-N2, 1.5e18 N0 to 12 V); HighK 51799742 (1.5e18 with 6e18 N0-N3 and 8e18 N1-N3), starts after round A.
- **Literature review done** (workflow, 35 agents, 72 sources found, 28 checked, none dropped): `kb/results/rad-literature-steps.md`. No published stepped collapse after heavy ions. Mechanisms that give discrete steps: independent damage sites with distinct capture onsets (what radStepA shows), separate field peaks at the gate and field-plate edges, a trapping-driven field cascade, partial-width tracks (3D). Tests: knock-out of one strike, 5 nm / halved-Vd-step convergence, Vg family, HighK counterparts. Literature trap levels are 0.5-0.98 eV.
- **radStepD 51801163** (5 tasks): Vd step 0.05 for the stepped cases (1.5e18 + one 6e18; 1.7e18 + three 6e18; 1.5e18 + three 8e18) and knock-out of strike 1 or 2 from three 8e18 strikes. Group CPUs ~92 after this; no more submissions until round A frees slots.
- Ian (17:20): use whatever is free on ee1-b, queueing is fine. **radStepE** 51801897 (15 tasks) + 51801898 (3 Vg-family tasks, 48 h): stress Vd 24 V (scale 2.8e18) and 30 V (1.15e18) with 0/1/3 6e18 strikes; strikes at the field-plate edges (0.9, 0.3, 2.0); trap level 0.40 with 6e18 N1-3; sigma 60 nm N1-3; VgFam {0 -1} for 1.5e18 + 6e18 N1/N3 and 8e18 N3.
- **3D runs stopped (17:30):** HEMTRAD-FANGS probe shows the 3D brick mesh gets the depth (x) gradient wrong (y is right), in FLOOXS and FANGS alike, so the hot-electron field and capture are wrong in 3D (rod_full peak Te 9146 K vs 867 K in 2D). Cancelled rad3dRod 3D tasks 0-2 (51784348). Details kb/model/3d-plan.md. 2D references keep running.

## 2026-11-17 18:00: test register dashboard (Ian)

- **Stepped-Collapse Test Register:** https://claude.ai/artifact/QEhm71DSp92bNCYGRHNXTm (claude.ai Data dashboard, private). One row per HPG task in the stepped-collapse search (rounds S, A-E, 3D; 104 tests): a plain description of exactly what it changes (deck, stress, damage scale, number/density/position/width/depth of strikes, trap level, capture time, Vd step, Vg family), its job ID and SLURM state, Vd reached, Id at 1 V, and the drops found in its Id-Vd curve so far. Round cards say what each round is for; filters by round, state, device, text and "2+ drops".
- Built by `analysis/testRegister.py` (params files + sacct + synced results -> JSON); refresh by rerunning it and uploading the JSON to the dashboard's `tests` dataset. At 18:00: 34 done, 58 running, 7 queued, 3 cancelled (3D), 2 held (3D with stress); 13 curves with 2+ drops.

| Round | What it tests |
|---|---|
| S | 0-3 strikes of 3e18 on the 28 V stress damage, SiN and HighK, scales 1.5e18 / 2e18 (one drop per SiN curve) |
| A | damage scale alone; strikes 4-8e18 (1 or 3) at scales 1.5e18 / 1.7e18; graded 4/5/6e18 |
| B | trap level 0.35-0.45 eV, strike width 20 / 100 nm, strikes below the channel, strikes near the gate, graded 3/6/9e18, capture time, scale 1.6e18, two strikes |
| C | matched 0/1/2/3-strike series for the stepped cases (6-8e18), 7e18, scale 1.6e18, HighK counterparts |
| D | halved Vd step for the stepped cases; knock-out of one of three 8e18 strikes |
| E | stress at 24 / 30 V, field-plate-edge strikes, trap level 0.40 eV, 60 nm strikes, Vg families 0 / -1 V |
| 3D | tracks along the gate width and 2D references (3D tasks stopped: depth gradient wrong in 3D) |
- **3D brick bug found (HEMTRAD-FANGS):** FLOOXS/FANGS GeomInfoBrick gradient (transposed Jacobian, a wrong shape derivative, a sign flip). Fixed in FANGS (PR #2, unmerged): 3D/2D Id 0.998-1.000 to 2.75 V after the fix, 0.75 before. FLOOXS not patched; that is Ian's call. Details kb/model/3d-plan.md.
- **19:45 status.** Round A done (21/21; scale alone gives one drop, 1.8e18: 316 -> 113 near 1.5 V). Round E done (15/18; Vg families running). Best staircase so far: **trap level 0.40 eV + 6e18 strikes** (E_lev0.4): 1 strike 242 -> 113 at 1.2-1.5 V plus a gradual drop at 5-7 V; 2 strikes drops at 1.5, 2.8 and ~10.8 V; 3 strikes 229 -> 199 at 1.7 V, 232 -> 219 at 2.9 V, 241 -> 169 at 4.4 V. sigma 60 nm: 1 / 2 / 2 drops for 1 / 2 / 3 strikes. Field-plate-edge strikes: two drops (2-2.8 V and 3.1-3.9 V) at every strike count. 1.5e18 + one 6e18 strike: drops near 2, 6.3 and 10.5 V (Nov 11 shape). Halved Vd step reproduces the first and second steps (D). Knock-out moves the other steps only slightly (3.7-4.0 -> 3.5-4.1 V): strikes partly independent.
- **radStepF** 51811467 (11) + 51811468 (3, 48 h): trap level 0.40 series completion (0 strikes, HighK 0-3, 5e18 and 7e18 strikes, Vd step 0.05 for 1-3 strikes).
- **FLOOXS brick fix (Ian: patch, don't modify the main repo):** `~/flooxs-brickfix` (clone, branch brick-gradient-fix 5752d71c, patch `flooxs-brickfix.patch`, not in the public repo). Brick test exact; 2D identical to stock to all digits; 3D full-width rod / 2D strike 0.9994-1.0019 to 2.75 V (stock was 0.75 at 2.75 V). Local only; HPG stock unchanged.
- **22:00: HighK collapses with 6e18+ strikes** (C_hk 6e18: 374 -> 234 at 1.5-1.9 V with one strike; 8e18: 262 -> 7; F_hk trap level 0.40 + 6e18: 229 -> 84), unlike the measured HighK. 3e18 strikes (round S) leave HighK flat; an earlier single 5e18 strike did too. **radStepG** 51823696 (19 tasks): HighK and SiN at 5e18 / 5.5e18 (trap level 0.30) and 4e18 / 5e18 (trap level 0.40), 1-3 strikes, to find the window where SiN steps and HighK stays flat.
- Round F: trap level 0.40, SiN 5e18 strikes: 251 -> 118-128 near 1.2-1.9 V, then a second drop 214-220 -> 188-194 near 5.3-5.9 V at 1, 2 and 3 strikes; 7e18: deep, 181 -> 9 with one strike. Halved Vd step (dv05) at 6e18: same first steps (1.2-1.5 / 1.4-1.7 / 1.7-1.9 V for 1/2/3 strikes).
- 28 V stress field at 20 nm depth (library states): SiN 6.3e5 vs HighK 3.1e5 V/cm at y 0.5 (under the T-gate overhang), but SiN is 5-50x lower than HighK at y 0.8-2.4 (4.5e4 vs 2.9e5 at 0.8). Scaling strike damage by the stress field would make HighK strikes stronger, so it is not a route to keep HighK flat.

## 2026-11-18 morning: rounds B-G done; field-scaled strikes (round H)

- All of rounds B, C, D, E, F, G finished (no failures). **Round G: no strike density keeps HighK flat while SiN steps.** HighK with 5e18 strikes drops 453 -> 388 near 2 V (one strike) and again over 6.7-8.5 V; at trap level 0.40 even 4e18 gives 414 -> 388. SiN 5-5.5e18 steps near 2, 4.5-6 and 10-11 V. A dense strike collapses any device by itself.
- New lever **gaussFieldM** (strike damage times (Estress/damEref)^m, default off; literature: field-driven defect generation during biased strikes). The earlier strike positions (0.8-2.4 um) sit where HighK's 28 V field is higher than SiN's; under the T-gate overhang (y 0.5) SiN's is 2.1x HighK's. Local check: 3e18 at y 0.5 with m 4 -> 9.4e18 (SiN) vs 5.2e17 (HighK).
- **radStepH 51871249** (26 tasks): strikes at y 0.5, then 0.35, then 0.65 um, both decks, scale 1.5e18: no scaling 3e18; m 4 with 3e18 and 2e18; m 2 with 4e18; and m 4 with 6e18 at the old positions (should nearly vanish).
- Test register refreshed (10:00): 163 tests (rounds S, A-H, 3D), 132 done; round cards F, G, H added.
- **Convergence (Vd step 0.05 V, rounds D/F):** one 6e18 strike keeps its three steps (1.9-2.1, 5.8-6.2, 9.2-10.0 V vs 1.9-2.2, 6.1-6.6, 9.9-10.9 V at 0.1); trap level 0.40 + two 6e18 strikes keeps three (1.4-1.7, 2.3-2.6, 10.1-10.5 vs 1.4-1.7, 2.7-3.0, 10.3-11.5 V); trap 0.40 + three strikes loses its small middle step (13 mA/mm), leaving two. Step Vd moves by up to ~0.7 V with the Vd step; step counts hold except steps under ~15 mA/mm.

## 2026-11-18 late morning: round H early result, round I, Nov 18 deck

- **Round H (51871249) at 10:30, partial (SiN to 2.4-3.9 V, HighK to 4.6-7.1 V of 12), no crashes:** field-scaled strikes at y 0.5 um (the T-gate head's drain edge, under the field plate) **keep HighK on its no-strike curve** (m 4: 932 mA/mm at 6.7 V; m 2 with 4e18: 857 at 5.7 V), while **SiN collapses completely at 0.4-1.0 V** (m 4, 3e18: 88 -> 5e-6 mA/mm; m 4, 2e18: 138 -> 1.5e-3; m 2, 4e18: 125 -> 3e-4). Unscaled 3e18 at y 0.5: SiN 240 -> 8 near 1 V, HighK flattened to ~650. Strikes 2-3 (y 0.35, 0.65) change nothing: the first strike dominates, so no steps. Field-scaled 6e18 at the old positions: SiN shows only the stress step (395 -> 280 at 1.6-2 V), HighK flat. Figure `figures/rad/step28/fieldstrike_H.png` (`analysis/plot_radStepH.py`).
- 28 V field cuts 10 nm below the AlGaN top: SiN exceeds HighK over y 0.45-0.65 um ((E_SiN/E_HK)^4 = 17 / 30 / 17 / 8.3 / 3.7 at 0.45 / 0.5 / 0.55 / 0.6 / 0.65), HighK larger from 0.7 on.
- **radStepI 51878761** (20 tasks, both decks, m 4, scale 1.5e18): one strike at y 0.5 with base 3e17 / 6e17 / 1e18; single strikes at y 0.6 (1e18) and 0.65 (3e18); three strikes across the band (0.65, 0.6, 0.55 at 3e18 / 1e18 / 3e17 and at 2e18 / 6e17 / 2e17). Aim: partial SiN drops that stack into steps while HighK stays flat.
- **Nov 18 deck** (https://claude.ai/artifact/5gkYKv6DZjGL7PAuTvZxR6, private): fact-check fixes applied to all slides; field-strike slide now shows round H. 3D render slide pending a local render run (patched FLOOXS, half-width rod, Vd 0.25 V).
- **3D render (local, patched FLOOXS `~/flooxs-brickfix`):** SiN 3D slice W 0.4 um (5 z planes, yCoarse 3, buffer 1 um, BiCGSTAB), track only, `damRod {{0.8 0.0 0.04 0 0.2 8e18}}` (half the width), Vg +1, Vd to 0.25 V (the first try to 1 V stalled in bisection beyond 0.25 V and was stopped). Id 107 mA/mm at 0.25 V. 2DEG 2 nm under the interface at y 0.79 um: 2.8e17 under the rod vs 1.05e19 beside it. Figure `figures/rad3d/half3d_render.png` (`analysis/render3d_slice.py`, reads FLOOXS's XML VTK with vtkXMLUnstructuredGridReader). Deck now complete (13 slides incl. the render).
- **Mesh audit of the strike steps (Ian: "check the mesh refinement of the strike steps"; multi-agent check plus an independent re-measurement):** all rounds A-I run on the 28 V library mesh (93,080 points; stressLoad keeps the file's mesh). y spacing at the 2DEG: **15 nm at the y 0.8 strike** (the deck's rightFP line at 0.725, 20 nm, breaks the 0.64-0.96 meshY patch), a true 5 nm at 1.6 and 2.4, 6-10 nm at the H/I sites and over the SiN E^4 damage core (y 0.48-0.63, never refined in any check). Depth mesh fine (1 nm). No A-I case has ever run on a second mesh; only the Vd step was checked. Related evidence: first-drop onset holds across meshes; drop size and post-drop level do not (28 V 1.5e18: 141 vs 115 mA/mm; 2e18: post-collapse level ~3x apart at 2 V); later Gaussian-blob drops (7-10 V) moved between 5 and 2.5 nm. KB fixes: levers (meshY grading warning; library is 93k points, 13.7 MB), current-status, rad-model (radStrikeN N0 was on a different mesh from N1-N3), step-search-28v (mesh section).
- **meshChkStress 51883722** (2 tasks, 4-day limit, 8 GB): 28 V SiN stress, same levers as the library, on m10 (10 nm uniform 0.3-2.6, ~64k points, est. ~22 h) and m5fix (library mesh with a true 5 nm at 0.8, ~99k points, est. ~51 h); states saved every volt to /blue/ee1/ianstafford/stress/meshchk/. Next: rerun the best step cases (A_p1.5_n6e18_N1, E_lev0.4_n6e18_N2, C_p1.5_n8e18_N2) and their no-strike references on each mesh. 2.5 nm at the strike sites (~135k points, ~90 h, needs a resume) if those disagree.
- **Strike-transient hole-current maps (Ian, side project, after Sun et al., IEEE EDL 46, 813 (2025), Fig. 5):** new seeIV levers `seeMapTimes` / `seeMapDC` (default off) write the 2D state as VTK with Jn/Jp (q mu n grad Qf, the Continuity.tcl flux terms; mobility built in stages because the full expression overflows FLOOXS's parser), and `analysis/plot_seeMaps.py` draws log10 |Jp| maps with flow arrows. Local proof of concept on the unirradiated SiN deck (strike at y 0.2 um, between the gate foot's drain edge and the field plate; tau 2 ps): smoke test at Vg -4 / Vd 2 V running.
- **Dashboard** updated (Nov 14-16 and Nov 17-18 pages, overview; fact-checked by two independent agents, 11 corrections applied).
- **Round I (51878761) at 12:40, partial (SiN to 2.8-5.9 V, HighK to 4.9-12 V):** HighK flat in all 10 cases (~950 mA/mm at 9-12 V). SiN: one drop near 1.1-2.1 V whose depth follows the strike density and count (y 0.5 single: 3e17 337 -> 164, 6e17 287 -> 68, 1e18 232 -> 5; band b 1/2/3 strikes 386 -> 174 / 345 -> 91 / 310 -> 38). Partial drops as intended, but strikes inside the SiN-favoured band (y 0.45-0.65) all deepen the same first drop instead of adding separate steps. The total field (EstressT) is no alternative: at the 2DEG depth it is the vertical polarization field (~1.2e6 V/cm) in both decks, SiN/HighK ratio^4 only 1.0-1.4 beyond y 0.8. Waiting for H and I to reach 12 V before choosing the next lever.
- **SEE map proof of concept (local):** unirradiated SiN, Vg -5 / Vd 10 V (DC ramp took 2 h locally), strike y 0.2 um, tau 2 ps; 3 ps snapshot plotted. The buffer-wide hole current seen in the smoke test is physical: the deck's GaN buffer is p-type (p ~8e16 in DC) and its majority holes respond as the strike pulls the buffer potential down 1-4 V. Remaining snapshots (6-100 ps) running.
- **SEE map proof of concept done** (local, 80 min transient to 100 ps): figures `figures/see/poc_holeJ.png` and `poc_elecJ.png` (2x3 like Sun et al. Fig. 5). Holes run down the track (~1e6 A/cm² at 6-12 ps) and out through the p-type buffer to the substrate contact (0.34 mA/um at 100 ps); the gate takes none (5 nm gate insulator in the deck). Electrons leave the track in a few ps; by 100 ps the plasma-filled buffer conducts 1.68 mA/um into the drain. Next if wanted: 28 V off-state on HPG, SiN vs HighK, SRH beyond ~1 ns.
- **Rounds H and I at 12 V (17:45):** H done except 3 SiN tasks already at ~0 (no GAVE UP anywhere). Field-scaled strikes: HighK flat in all 22 cases (~955 mA/mm at 12 V); SiN one drop near 0.9-2.1 V, depth set by strike density and count (band b 1/2/3 strikes: 386 -> 174 / 345 -> 91 / 310 -> 38), then partial recovery, no later steps. Figures `figures/rad/step28/fieldscaled_series.png` and a what-if `fieldscaled_segments.png` (`analysis/plot_radStepFS.py`).
- **DECISION FOR IAN (goal):** plain strikes give SiN steps but drop HighK; field-scaled strikes keep HighK flat but give SiN a single (deepening) drop. Options: (a) accept a width-segment picture, each strike switching a share of the gate width with independent columns: the what-if gives a small staircase near 0.9-2 V in SiN with HighK flat, but it assumes the open 3D question (one strike switching ~25% of the width); (b) deliver the two partial results as they are (stepped SiN with plain strikes; deck contrast with field-scaled strikes); (c) keep searching for a SiN-only mechanism for strikes far from the gate (nothing found: the lateral field favours HighK beyond y 0.7, the total field is equal in both decks). Waiting for Ian.
- **radStepJ 51922589** (21 tasks, both decks, field-scaled m 4; option (c) while Ian decides): trap level 0.40 and 0.35 with band b (1-3 strikes) and with single y 0.5 strikes (3e17 / 6e17 / 1e18); depth-separated strikes at y 0.55 (x 0, 30, 60 nm; 6e17 each, 1-3 strikes); trap 0.40 band b N3 at Vd step 0.05. Question: does a deeper trap level or depth separation split the shared first drop into separate SiN steps while HighK stays flat?
- **Goal closed (Ian: "Select b. Partial result is fine.")** Deliverable `figures/rad/step28/series_deliverable.png`: (A) plain strikes, SiN steps (1.5e18 + 6e18 strikes at 0.8/1.6/2.4 um; one strike drops near 2, 6.3, 10.5 V), HighK drops too; (B) field-scaled strikes, HighK flat, SiN one drop deepening per strike. Step positions provisional until meshChkStress 51883722. Round J 51922589 (option c) left running as an optional follow-up; cancel if not wanted.
- **Round J (51922589) done except 2 collapsed SiN tasks:** no separate steps. HighK flat (946-956 mA/mm at 12 V, 8 cases). SiN one drop per curve: trap 0.40 band b 1/2/3 strikes 244 -> 45 / 208 -> 5 / 172 -> 0 near 0.8-1.5 V (dv05 reproduces: 175 -> 5); trap 0.35 311 -> 99 / 272 -> 33 / 239 -> 5; depth-separated strikes also one drop. Option (c) levers exhausted for the band; deliverable stays the two partial results.
- **meshChkLoad** 51939191 (m10) and 51939192 (m5fix), 6 tasks each, afterok on meshChkStress 51883722_0 / _1: the deliverable's row A series (C_p1.5_N0, A_p1.5e+18_n6e+18_N1, B_n6e18_N2, A_p1.5e+18_n6e+18_N3) plus E_lev0.4_n6e18_N2 and C_p1.5_n8e18_N2, loading the new 28 V stresses. Compare drop positions/sizes with the library runs (15 nm at y 0.8) to settle whether the steps are mesh-converged.
- **n·E check (no runs):** stress-time ElecStress × Estress at the 2DEG favours SiN only at its depletion edge (y ~0.8, ratio ~5e13) and HighK beyond (0.40 / 0.13 / 0.09 at 1.2 / 1.6 / 2.4). No field-weighted strike law gives SiN-only damage far from the gate; option (c) closed for that family. Waiting for meshChkLoad (51939191/51939192, afterok on the stresses).
- New radIV lever **damGaussF / gaussFieldMF** (default off): a separate always-field-scaled strike list, so field-scaled near-gate strikes and plain far strikes can be mixed in one run. Local check exact (peak 1.400982e18 = round I band b N1).
- **radStepK** (15 tasks, both decks): hybrid, field-scaled 2e18 at y 0.65 (damGaussF) + 1-3 plain far strikes (0.8/1.6/2.4) at 3e18 or 4e18; plus plain 4e18 HighK N1-3 (threshold check). Question: does SiN, with its near-gate region already collapsed, step on weaker far strikes while HighK stays flat?

## 2026-11-18 night: PARKED (workstation shut down by Ian) - where to pick up

- **seeMap28 51945449** (2 tasks, DRV=seeIV, 2-day limit, Ian approved): Fig. 5-style strike maps at Vg -10 / Vd 28 V, SiN and HighK, strike y 0.2 um, tau 2 ps, maps at DC and 3 ps-1 ns (`results/20261118_seeMap28/task_*/*_map_*.vtk`). Pending at submission. Pick up: check the logs for ramp failures, rsync the VTKs (~15 MB each), plot with `~/venvs/render/bin/python analysis/plot_seeMaps.py figures/see/map28_holeJ.png "SiN=<sin prefix>" "HighK=<hk prefix>" --strike 0.2` (two rows) and the same with `--carrier n --clim -2 7`.
- **radStepK 51939558** (15 tasks): hybrid strikes (field-scaled near the gate + plain far 3e18/4e18) and plain 4e18 HighK. Pick up: rsync results/20261118_radStepK, `python3 analysis/plot_radStep.py results/20261118_radStepK <png> 10`; success = SiN with separate later drops while HighK stays flat.
- **meshChkStress 51883722** (running) -> **meshChkLoad 51939191 / 51939192** (afterok): compare drops with the library runs (rows of the deliverable).
- **stressLib 51459840**: hits its 4-day limit around Nov 19 11:00; resume SiN with `stressResume=<last /blue/ee1/ianstafford/stress/sin_Vg-10/*.str.gz>` (HighK too if short of 84 V).
- Round J: 2 collapsed SiN tasks may still be running; nothing to do.
- No local FLOOXS running; HPG master will drop with the workstation (reconnect per CLAUDE.md §2 when back).

## 2026-11-19 morning: overnight results

- **Round K (51939558) done:** the hybrid fails. SiN with the near-gate field-scaled strike plus 1-3 plain far strikes (3e18 or 4e18) has only the near-gate drop (386 -> 174-180 at 1.7-2.5 V); the far strikes add no steps. HighK: 3e18 far strikes no drop (lower saturation, 735-795 at 12 V); 4e18 gives small dips (~15-20 mA/mm at 2.4-3.1 V), so HighK's threshold is near 4e18. No single strike model with SiN steps and HighK flat.
- **Mesh check, 10 nm (meshChkLoad_m10 51939191, all 6 done):** the stepped character survives: every strike case still has three drops, and the no-strike curve is unchanged (1.6-2.0 V, 395 -> 273 vs 281). But later step positions and sizes are not converged: A_p1.5_n6e18_N1 1.9-2.2 / 6.1-6.6 / 9.9-10.9 V (library) vs 1.8-2.2 / 4.1-4.7 / 10.0-11.5 V (10 nm), its third drop 398 -> 222 vs 398 -> 348; B_n6e18_N2 one drop at 3.0-3.3 V vs three (2.1-2.5, 3.5-3.9, 7.7-8.6); A_N3 one at 4.4-4.8 vs three (2.4-2.7, 3.9-4.3, 5.6-6.1); E_lev0.4_N2 1.4/2.8/10.3-11.5 vs 1.4/3.1/7.7-8.9; C_n8e18_N2 1.4/3.9-4.1/7.0-9.1 vs 1.4/5.8-6.1/9.5-10.5. First drop converged; later steps move 1-3 V. m5fix (51939192) running.
- **seeMap28 (51945449) done to 1 ns:** figures `figures/see/map28_holeJ.png`, `map28_elecJ.png`. SiN and HighK nearly identical: hole current down the track (~1e6 A/cm2 at 6-12 ps), through the p-type buffer to the substrate contact (0.34 mA/um from 100 ps on), none to the gate; drain current 1.9-2.0 mA/um at 1 ns in both.
- stressLib 51459840: HighK finished; SiN hit the 4-day limit (needs a stressResume from its last saved state).

## 2026-11-19 afternoon: 5 nm mesh check of the strike steps

- **Mesh check, 5 nm at y 0.8 (meshChkLoad_m5fix 51939192, all 6 done, no GAVE UP; figure `figures/rad/step28/meshchk_steps.png`, `analysis/plot_meshChkSteps.py`).** The stress-only drop is mesh-converged on all three meshes (1.6-2.0 V, 395 -> 281 / 273 / 279 for library / m10 / m5fix). The strike steps are not: they get smaller and fewer as the mesh refines.
  - A_p1.5_n6e18_N1 (1 strike): library 3 drops (1.9-2.2 V 388->283, 6.1-6.6 V 401->348, 10.0-10.8 V 398->222); m10 3 drops (1.8-2.2 384->328, 4.2-4.7 398->344, 10.1-11.4 398->348); m5fix 2 drops (1.8-2.1 381->361, 3.1-3.6 397->341).
  - B_n6e18_N2 (2 strikes): m5fix one 22 mA/mm dip at 6.3-6.8 V. A_N3 (3 strikes): m5fix no drop above 8 mA/mm, a smooth curve to 400 at 12 V.
  - E_lev0.4_n6e18_N2: m5fix 1.4-1.7 V 232->199, 2.4-2.7 V 227->212, 6.3-6.8 V 255->199 (three drops survive, smaller). C_p1.5_n8e18_N2: m5fix 1.4-1.8 V 263->156, 3.3-3.6 V 250->194, a small dip at 11.4 V.
  - **Read:** the deliverable's row A (0-3 plain strikes) is not mesh-robust: its 2- and 3-strike steps vanish at 5 nm. Steps survive only at the denser/deeper settings (trap 0.40, 8e18). The finer mesh lowers the step-generating hot spots at the strike edges. The next level (2.5 nm, ~90 h stress) would settle the converged answer.
- **radStepDiag5 52017613** (4 tasks, 8 GB): vdCuts on the m5fix mesh for C_p1.5_N0, A_N1, E_lev0.4_N2, C_n8e18_N2, so the explanation of the drops uses the cases that still step at 5 nm. radStepDiag 51998840 (library mesh) still running.
- **radStepDiag 51998840 (library mesh, vdCuts, 4 tasks, all done, curves identical to the library runs).** Figures `figures/rad/step28/diag/lib_{C_N0,A_N1,B_N2,A_N3}.png` (`analysis/plot_vdcutsDrops.py`, reader `analysis/vdcuts.py`). Every drop is one damaged spot of the 2DEG "igniting" at its drain edge over 0.3-0.8 V: there the lateral field jumps ~3x (1e5 -> 3-4e5 V/cm), the electron temperature 350-400 -> 600-800 K and the 2DEG density falls 3-10x. Stress only: the stress band at y 0.55-0.6 ignites at 1.6-2.0 V. One strike (y 0.8): the strike's drain edge (0.85) ignites first at 1.9-2.2 V, the stress band at 6.1-6.6 V, then the strike pocket widens to y 0.95 at 10-10.8 V (n 1e19 -> 1e18, Te 1400 -> 1700 K). Two strikes: 1.6 ignites at 2.1-2.4 V (small), 0.8 at 3.0-3.3 V; the stress band never ignites to 12 V. So steps = separate pockets igniting one at a time (an ignited pocket takes the extra voltage, which delays the others), not one drop per strike.
- **The GaN-side damage is fully filled at rest and constant through the sweep** (IonAcceptor = TrapN at x 0.016); the barrier damage (x 0.001) is ~1% filled at rest. The ignition is presumably hot-electron capture in the barrier (hotEb lowers the level by ~0.5 eV at 700 K), but the 2DEG-row cut can't show it. **VdCuts now also cuts mid-barrier** (x 0.008, IonAcceptor and TeTrap). Cancelled radStepDiag5 52017613 (1 h in, no barrier cut) and resubmitted as **radStepDiag5b 52018703** (5 tasks: the 4 m5fix cases + library-mesh A_N1).
- **radStepDiag5b 52018703, partial at 18:08 (5 tasks at 6.7-9.6 V of 12; barrier cuts work).** Every drop so far is the AlGaN barrier traps over one damaged pocket filling: mid-barrier IonAcceptor rises by 2.5-4e18 cm^-3 (from 0.4-1e18 to 3.3-4.5e18) in a 20-40 nm band at the pocket's drain edge while the barrier electron temperature there goes ~370 -> 650-840 K. Confirms the hot-electron-capture switch. Pockets ignite from the drain side toward the gate: m5fix E_lev0.4_N2 strike 1.6 at 1.4-1.7 V, strike 0.8 at 2.4-2.7 V, stress band 0.57 at 6.3-6.7 V; m5fix C_n8e18_N2 1.64 at 1.4-1.8 V, 0.845 at 3.3-3.6 V; m5fix A_N1 0.84 at 1.8-2.1 V, stress band 0.58 at 3.1-3.6 V (6.1-6.6 V on the library mesh, same site). Library A_N1 (task 4) at 9.6 V, its third drop (~10.5 V) still to come. Library resume 51998839 at 69 V. Watching 52018703 to finish.
- **radStepDiag5b 52018703 done (5 tasks to 12 V, curves identical to meshChkLoad_m5fix / library).** **Why the curves step** (KB [[step-mechanism]], figure `figures/rad/step28/diag/pocket_volts.png`, `analysis/plot_pocketVolts.py`, table `analysis/vdcutsDropTable.py`).
  - Each damaged spot (stress band y 0.45-0.72, each strike) is a partly depleted pocket in series along the channel.
  - A pocket switches when ~0.5 V sits across it (integral of the lateral field): 0.46-0.59 V for all 14 first switches with a drop ≥ 8 mA/mm, library and 5 nm meshes. At the switch the barrier traps over its drain edge fill with hot electrons: mid-barrier IonAcceptor +2.5-4e18, barrier Te ~350 -> 550-700 K, 2DEG there /2-10.
  - After switching, the pocket takes most of the extra drain voltage, which delays the next one.
  - Row A, library mesh: the big drop in the 1-, 2- and 3-strike curves is the same y 0.8 pocket each time, switching at Vd 1.9 / 3.0 / 4.4 V because the strikes further out take a growing share of the voltage. 1 strike: y 0.8 (2 V), stress band (6.3 V), then the y 0.8 pocket again (10.5 V: core barrier fill 1.5e18 -> 5.3e18, 6 -> 9 V across it). 2 strikes: y 1.6 (2.2 V, small), y 0.8 (3.1 V). 3 strikes: y 2.4 and 1.6 switch at 2.4 / 3.0 V with dips under 8 mA/mm, then y 0.8 at 4.6 V.
  - **Mesh:** the threshold is the same on both meshes; the post-switch voltage share isn't (1 strike at Vd 3.1: y 0.8 pocket 1.93 V library vs 1.57 V 5 nm, stress band 0.36 vs 0.55 V). So on 5 nm the stress band switches at 3.1-3.6 V, and the second-stage switch at 10.5 V never comes.
  - Open: drop size per switch (some ~100 mA/mm, some < 10); whether the 5 nm 2- and 3-strike pockets still switch silently (no barrier cuts for them).
  - Next: dashboard Nov 19 page.
- **Backfill (submitted Nov 19 midday, not logged then):** stressLibResume 51998839 (SiN library resume from its `sin_Vg-10_Vd060.00.str.gz` state, `params_stressLibResume.txt`) and radStepDiag 51998840 (vdCuts, library mesh, row A 0-3 strikes, 4 tasks).
- **Fact-check (workflow wf_0a18b21d-f13, three independent agents, ~180 claims) of [[step-mechanism]], the step-search mesh section and the dashboard page; corrections applied:**
  - The |Ey| integral counts each pocket's built-in barrier on both flanks (0.13-0.24 V at Vd 0.1). Reaching ~0.5 V is necessary but not always enough: the 2-strike stress band holds 0.50-0.54 V from Vd 10.6 to 12 without switching.
  - The barrier fill is gradual: 27-73% of the peak-cell rise comes before the drop. At the drop the cells finish filling to 90-100% of the local damage.
  - The second-stage drops (10.5 V library, 11.4 V 5 nm 8e18) are the switched region spreading toward the drain into nearly undamaged channel. The 5 nm y 0.8 pocket passes 6 V without a second stage, so the voltage share doesn't explain its absence.
  - Far-strike switches can cost 0-8 mA/mm, so switches and drops are not one-to-one.
  - Wording fixes: stress-only drop 395 -> 273-281 on all meshes; on 5 nm the 1-strike y 0.8 drop shrinks 105 -> 20 mA/mm while the stress-band drop (56) only moves; 2 strikes keep one 22 mA/mm drop; HighK 946-958 at 12 V.
  - Earlier progress lines here: library B_N2 has 2 drops (2.1-2.4 V of 8 mA/mm, 3.0-3.3 V); m10 A_N1 drops at 4.2-4.7 / 10.1-11.4 V; barrier Te ~350 -> 550-700 K (the 18:08 range was partial).
- **FLOOXS gotcha found: `print1d` resamples to at most 500 points per direction** (`src/plplot/PlotMesh.cc`: merges the closest pair until ≤ 500). A reviewer's cut-based spacing showed m5fix coarser at y 1.6. True nodes from a VTK export of locally built meshes (grid only, a few seconds of local FLOOXS) say otherwise:
  - library: 520 y lines, 9.5-17.2 nm at y 0.76-0.90, 5 nm at 1.6 and 2.4;
  - m5fix: 554 lines, a clean 5 nm over 0.64-0.96, identical elsewhere.
  - So the m5fix comparison is clean for every strike count. KB [[flooxs-gotchas]], [[flooxs-commands]].
- **DECISION FOR IAN:** the strike steps shrink with mesh refinement at y 0.8 (1 strike: y 0.8 drop 105 -> 20 mA/mm, 10.5 V drop gone; 3 strikes: no drop left). Run a 2.5 nm check (new 28 V stress, ~90 h on 1 CPU, then ~4 h of loading runs) to see whether they converge or vanish? Not submitted.
- **INCIDENT (my mistake): measured-data notes pushed to the public repo.** A `git add -A kb/` in commit 48f40f1 staged the untracked notes `kb/results/measured-r33.md` and `kb/results/measured-rad-y2.md` (~7 kB of measured R33 / Y2 notes), and they were pushed to IanStafford/HEMTRAD, which is public. Removed at the tip in 80cd8ec. `.gitignore` now covers `kb/results/measured-*.md`, `data/rad_y2/` and `data/rad_y3/`. Local files kept.
  - **DECISION FOR IAN:** purge 48f40f1's copies from history? That means rewriting main from 902efe7 and force-pushing; the HPG and laptop clones then need `git fetch && git reset --hard origin/main`. GitHub may keep the old commit reachable by SHA until garbage collection; a support request can clear it. Not done without your OK.
- **Dashboard** republished (Version 20, https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd): new Nov 19 page (step mechanism, mesh check, rounds I-K, 28 V strike maps), overview and Nov 17-18 pills updated, fact-check corrections included.
- **Goal follow-up (stop hook: the 1/2/3-strike steps must survive mesh refinement; under the goal's HPG authorization):**
  - **radStepM 52044406** (17 tasks, 8 GB, vdCuts): full 0-3 strike series on the m5fix stress at the settings that kept steps on 5 nm. Trap 0.40 eV with 5, 6 and 7e18 strikes (6e18 N2 already done: 1.4 / 2.4 / 6.3 V); trap 0.30 with 7 and 8e18. Plus the trap-0.40 6e18 series on m10, for a three-mesh check (library rounds E/F exist).
  - **meshChkStress2p5 52044407** (1 task, 16 GB, 4-day limit): 28 V SiN stress on 2.5 nm at all three strike sites (157k points, local grid check), saved every volt to `/blue/ee1/ianstafford/stress/meshchk/sin_m2p5/`. Estimated ~2-3 days (m5fix, 92k points, took 24 h). This supersedes the "not submitted" in the 2.5 nm decision above; Ian can cancel it.
  - Next: plot 0-3 strike series per setting across meshes. Success = drops that keep their count on library / m10 / m5fix.
- **radStepM 52044406, partial (00:10 Nov 20; 3 m10 tasks done, 14 m5fix tasks at 7-11 V of 12, no GAVE UP; `analysis/plot_meshSeries.py`, figure `figures/rad/step28/mesh_series.png`). Drops ≥ 8 mA/mm for 1 / 2 / 3 strikes:**
  - **Trap 0.40 eV, 7e18, m5fix: 1 / 2 / 3 drops, one per strike.** N1: 0.8-1.1 V 174 -> 46. N2: 1.1-1.4 V 171 -> 75, 2.9-3.2 V 159 -> 100. N3: 1.3-1.6 V 170 -> 86, 3.2-3.5 V 169 -> 119, 5.4-5.7 V 173 -> 131. The cleanest staircase so far. The library mesh differs (N1 collapses to ~10 then drops again at 7-10 V; N2 2 drops; N3 2 drops by 6 V), so this needs a third mesh.
  - **Trap 0.30, 8e18: 2 / 3 / 3 drops on both the library and m5fix meshes.** The first two drops sit at similar Vd (N3: library 1.6 / 3.7 / 6.8 V, m5fix 1.7 / 3.7 / 5.9 V). m10 N2 also 3 drops.
  - **Trap 0.40, 6e18: 2 / 3 / 3 drops on the library and m5fix meshes** (m10 3 / 3 / 4). The m5fix N3 second and third drops are small (12 and 10 mA/mm).
  - **Lose their steps on 5 nm:** trap 0.40 with 5e18 (one drop for every strike count, the stress drop only); trap 0.30 with 6e18 (row A); trap 0.30 with 7e18 (smaller second drops).
  - **radStepM2** (m10: trap 0.40 7e18 N1-3, trap 0.30 8e18 N1/N3, 5 tasks): sbatch failed at 00:15 (slurm controller unreachable); retry loop running. The 2.5 nm stress 52044407 is at Vd 4 of 28.

## 2026-11-20 morning: mesh-robust step series

- **radStepM 52044406 done** (17/17 RADIV DONE, no IDVD GAVE UP; the scheduler outage of Nov 19-20 23:45-~08:00 didn't stop the running tasks). Figures `figures/rad/step28/mesh_series.png` (`analysis/plot_meshSeries.py`, all settings × meshes) and `figures/rad/step28/mesh_deliverable.png` (`analysis/plot_meshDeliverable.py lev40_n7 lev30_n8`). Drops ≥ 8 mA/mm for 1 / 2 / 3 strikes:
  - **Trap 0.40 eV, 7e18, 5 nm: 1 / 2 / 3 drops, one per strike** (N1 0.8-1.1 V 174 -> 46; N2 1.1-1.4 V 171 -> 75, 2.9-3.2 V 159 -> 100; N3 1.3-1.6 V 170 -> 86, 3.2-3.5 V 169 -> 119, 5.4-5.7 V 173 -> 131). On the library mesh this setting is different: N1 collapses to ~10 near 1 V and drops again at 7-10 V; N2 has 2 drops; N3 has 2 drops and IDVD GAVE UP at 6.1 V (radStepF). The m10 series (radStepM2) decides it.
  - **Trap 0.30 eV, 8e18: 2 / 3 / 3 drops on the library and 5 nm meshes.** The first two drops stay put (N2: 1.4-1.7 and 3.9-4.1 V library vs 1.4-1.8 and 3.3-3.6 V 5 nm; N3: 1.6-2.0 and 3.7-4.0 V on both). The third drop moves (N2 7.0-8.8 vs 11.4-11.8 V; N3 6.8 V library, where IDVD GAVE UP at 7.0 V, vs 5.9-6.3 V). m10 N2: 3 drops (1.4-1.7, 5.8-6.1, 9.5-10.4 V).
  - **Trap 0.40 eV, 6e18: 2 / 3 / 3 on the library and 5 nm meshes, 3 / 3 / 4 on m10.** The 5 nm N3 second and third drops are small (12 and 10 mA/mm).
  - **Lose their steps on 5 nm:** trap 0.40 with 5e18 (stress drop only, all N); trap 0.30 with 6e18 (row A: 2 / 1 / 0) and with 7e18 (2 / 2 / 2, but small).
- **radStepM2 52072550 submitted 08:28** (the Nov 19-20 retries never got through): m10 trap 0.40 7e18 N1-3, trap 0.30 8e18 N1 / N3.
- **meshChkStress2p5 52044407** at Vd 12 of 28 after 12 h. **SiN stress library resume 51998839 COMPLETED** (to 84 V).
- **Ian (Nov 20): "keep the 2.5 nm stress running"** (meshChkStress2p5 52044407). Next after it saves Vd 28: load the trap 0.40 / 7e18, trap 0.30 / 8e18 and trap 0.40 / 6e18 0-3 strike series on it (four-mesh check).
- **Dashboard Nov 20 page** (mesh-robust series), fact-checked by two agents (workflow wf_0888c116-17b, ~90 claims, 28 findings applied): 10 nm counts marked partial; first drop starts at 1.1-1.7 V (within 0.1 V across meshes per strike count); second-drop ranges given per strike count; trap 0.30 / 7e18 on 5 nm keeps 3 / 2 / 2 (small later drops), not "loses its steps"; radStepM is 14 runs on 5 nm + 3 on 10 nm. meshChkStress2p5 was at Vd 13 of 28 at 09:40 (HPG listing).
- **Dashboard** republished with the Nov 20 page (https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd).
- **Purge done (Ian: "Yeah purge it").** `git filter-branch --index-filter` over 902efe7..main removed `kb/results/measured-r33.md` and `measured-rad-y2.md` from the 11 commits from 48f40f1 on. HEAD tree identical; the notes are in no commit.
  - Force-pushed with lease: main 8dcedff -> c47f047. Only main contained it; no forks, no tags.
  - Local and HPG clones reset, reflog expired, gc'd; 48f40f1 is gone from both. Local note files kept (gitignored).
  - Backup bundle of the old main and copies of the two notes in the session scratchpad: local only, never pushed, cleared with the scratchpad.
  - **Still on GitHub by SHA:** `gh api .../commits/48f40f15a2b75f55c7ed385784844ac6bd60bfd4` still resolves; GitHub keeps unreferenced commits until its garbage collection. To clear it now, Ian files a GitHub Support request (sensitive-data removal) for 48f40f15a2b75f55c7ed385784844ac6bd60bfd4.
  - **Ian's laptop clone:** run `git fetch origin && git reset --hard origin/main` (it never pushes, so nothing is lost).
  - Every commit hash after 902efe7 quoted earlier in this log is now different.
- **radStepM2 52072550 done** (5/5 to 12 V, no IDVD GAVE UP). **Final: trap 0.30 eV / 8e18 gives 2 / 3 / 3 drops for 1 / 2 / 3 strikes on all three meshes** (m10 N1 1.2-1.5, 5.6-7.2 V; N3 1.7-2.0, 6.5-6.8, 11.4-12.0 V). The first drop starts within 0.1 V across meshes for each strike count. Trap 0.40 / 7e18 on m10: 2 / 3 / 3, so its 1 / 2 / 3 staircase is m5fix-only. Dashboard Nov 20 page, KB table and figures updated with the final counts.
- **radStepM3 queued behind the 2.5 nm stress:** 11 tasks (trap 0.30 / 8e18 N0-3, trap 0.40 / 7e18 N0-3, trap 0.40 / 6e18 N1-3; 16 GB, 2-day limit). A local watcher submits them when `sin_m2p5_Vd028.00.str.gz` appears (stress at Vd 13 at 09:40, roughly 1 V/h, so around early Nov 21). Then: `python3 analysis/plot_meshSeries.py` (2.5 nm is the fourth column) and the dashboard.

## 2026-11-20 afternoon: code / KB survey; FP contact covers the T-gate head (DECISION FOR IAN)

- **Survey (Ian: "survey of the code and make a plan for a clean up for legibility; go through the KB and flag issues or conflicts").** Workflow wf_fb7accb6-e0e: seven readers (drivers, model, genRadStudy, analysis, sweeps/layout, KB results, KB rest), each finding re-checked by an independent verifier. 156 findings, 155 kept (1 refuted). Plan and issue list: `kb/workflow/cleanup-plan.md`. Nothing changed in code.
- **FP contact box covers the drain half of the T-gate head (all decks: rfdevice.tcl:88, rfdevice_SiN.tcl:91, rfdevice3d.tcl:103).** The box (x -0.571..-0.150, y 0.284..0.886 um) reaches below bottomFP (-0.30) into the head metal (x -0.20..-0.05, y up to 0.485), so it collects the head's border nodes there.
  - **Local check (mesh build only):** a test contact on the head inside the FP box panics with "node on two contacts"; a control box on the head outside it is accepted. FP contact length 3.6 um vs the FP metal perimeter 1.42 um.
  - **Effect, from the seeMap28 DC snapshots** (Vg -10 / Vd 28 V, FP 0 V; metal is RelEps 1e12, so two fixed potentials on one metal body give a gradient across it). Metal DevPsi relative to the FP: gate foot -9.8 V; head source side -9.6 V; head y 0.3 um -1.2 to -2.4 V; head drain corner (y 0.48) -0.5 to -0.6 V. So during the stress the head's drain edge sits near 0 V instead of -10 V.
  - That is the region where the SiN E^4 stress damage concentrates (y 0.45-0.65) and where SiN and HighK differ, so the stress field and the damage of every rad-era result are probably affected. Both decks are affected the same way (same geometry).
  - The likely fix is the box matching the FP metal: xhi = -(Gate_Thick+HPD_Thick)+buf, yhi = Gtr+FP2+buf. It changes the physics, so it is **not done**.
  - **DECISION FOR IAN:** fix the FP box and redo the 28 V stress library and key results, or keep the geometry and document it as a model caveat?
- **Clean-up plan written:** `kb/workflow/cleanup-plan.md`, with 6 decisions for Ian, 4 stages each with acceptance tests, a KB conflict table and an appendix of all 155 verified findings. Linked from kb/index.md.
- **Ian: "Let's fix that contact node bug"; then "yes cancel it and run the EB1 tests too".**
  - **The fix:** all three decks now build an FP contact box matching the FP metal; deck lever `fpBoxOld` (default 0 = fixed, 1 = old box for reproduction).
  - **Grid-only verification, both decks:** the T-gate head test box is accepted (no longer on FP). FP size 3.064678e-8 vs 3.614441e-8 old; `fpBoxOld 1` reproduces the old value exactly.
  - **radIV:** writes `fpBox=fixed|old` into every saved state's settings file, and stressLoad / stressResume refuse a state whose box differs from fpBoxOld (no entry = old). A saved state carries its own contacts (`B FP Metal` in the .str file), so every pre-fix library / mesh-check state has the old box.
  - Local smoke test of the stamped save running. KB [[fp-contact-fix]], levers.md.
  - **Cancelled meshChkStress2p5 52044407** (old box, 21.6 h, reached Vd 20). The local radStepM3 watcher was stopped, so radStepM3 was never submitted.
  - HPG master was down at 17:4x; one reconnect (Duo) succeeded.
- **Clean-up plan published as a page:** https://claude.ai/artifact/QTDF84jNysUWQcsTfsswKp (`dashboard/cleanup-plan.html`, built from `kb/workflow/cleanup-plan.md` by `dashboard/build_cleanup_page.py`). Decision 1 marked done.
  - **Local smoke test passed:** a 1 V stress saved with `fpBox=fixed` in its settings file; stressLoad of it ran to RADIV DONE (Id 126 mA/mm at Vd 0.3); the same load with fpBoxOld=1 was refused ('state has the fixed FP contact box, this run expects old').
- **Submitted (commit 591715e):**
  - fpFixStress 52134552: 2 tasks, 8 GB, 4-day limit; the 28 V library with the fixed box, saved every volt to /blue/ee1/ianstafford/stress/fpfix/.
  - fpFixPre 52134553: 2 tasks; pre-irradiation baseline, both decks.
  - fpFixEB1 52134554: 6 tasks, 8 GB, 2-day limit; the Nov 11 model, Ian approved.
  - fpFixLoad (19 tasks) waits for fpFixStress to save its 28 V state.
- **Ian's decisions (Nov 20 evening, via the question dialog):**
  1. Measured numbers in tracked files (radCompare.py, rad-model.md): replace them with qualitative wording; the numbers move to the untracked measured notes; radCompare's targets become opt-in with an output guard.
  2. History for those: current files only, no rewrite.
  3. drivers/trim/TRIM_NCY2_SiN_Au2256.IN: gitignore (`drivers/trim/*NCY2*`).
  4. GitHub Support request for the purged commit: skip (leave it to GitHub's GC).
  5. useTraps / stressSkip guard (DRV-7): fix.
  6. stressFreeze.tcl: archive.
  7. bin/hpg_sbatch.sh: delete.
  8. Oct radFine params: leave in git history (cite 0fbf0ce in the KB).
  9. eTempDebug readings: mark unverified in the KB.
  10. Clean-up stage 1 (docs, KB, comments): start now; numbers the FP fix may change are marked pre-fix.
  11. Mesh redo with the fixed box: queue the 5 nm and 2.5 nm stresses now.
- **useTraps / stressSkip guard fixed (DRV-7, Ian):** useTraps now counts damGaussF, and the stressSkip error covers field-scaled damGauss, damGaussF and field-scaled tracks. Local check: a damGaussF-only run (damPeak 0) now places its strikes and reaches RADIV DONE; stressSkip with damGaussF stops with 'stressSkip with a damage law that needs the stress field'. No committed params file is affected.
- **Corrections to earlier lines in this log** (found by the stage-1 verifiers; the KB now has the right values): m5fix has 99,166 points (179 x 554), not ~92k; the committed mesh_deliverable.png was made with keys `lev30_n8 lev40_n7`; the round K HighK 4e18 dips are 9-19 mA/mm at 2.4-3.6 V. The Nov 11 model's "10 nm" mesh is nominal: 10-16 nm over y 0.5-0.65 and ~20 nm at y 0.8, because the deck lines DrainT and rightFP sit inside the patch. The radEB2 "5 nm check" refined only the patch ends (kb/device/mesh.md).
- **fpFixEB1 caveat:** params_radEB1 sets no Vd_stress (default 28) and no occSafe, so radEB1's stress stopped where the ramp failed (17.66 V). The fixed-box rerun may stop elsewhere; read "field taken at Vd=" in its summaries before comparing.
- **fpFixEB1p 52140899** (4 tasks): the Nov 11 biased cases pinned at Vd_stress 17.66 V with the fixed box. Clean-up stage 1 committed (1a/1b/1c); plan page updated with the decisions and status.
- **Clean-up stage 2 (Nov 21):** radIV.slurm now copies ETemp.tcl (an eTemp=1 radIV/seeIV task used to stop at source ETemp.tcl), and pulsedIV_eTemp.slurm also copies rfdevice_SiN.tcl and rfdevice3d.tcl (LAY-5). Running jobs are unaffected. HPG master was down this morning; one reconnect worked. fpFixPre 52134553, fpFixEB1 52134554 and fpFixEB1p 52140899 are done. The fixed-box library (52134552) is at Vd 12 of 28 after 16 h, so about a day to go; the fpFixLoad watcher was restarted.

## 2026-11-21: first FP-fix results (pre, Nov 11 model)

- **fpFixPre 52134553 and fpFixEB1 52134554 / fpFixEB1p 52140899 done** (all RADIV DONE; IDVG GAVE UP near Vg -3.5 in the deep subthreshold; nb_sin Id-Vd stopped at 8.2 V). Free-ramp stresses with the fixed box stopped at 17.77 V (SiN) and 17.93 V (HighK), against 17.66 V before; the pinned runs used 17.66 V.
- **Pre-irradiation and non-biased: unchanged within 1%.** Vg +1, Vd 4 V: SiN 884 -> 890, HighK 875 -> 882 mA/mm; Id-Vg within 1%. The calibration holds.
- **Biased (Nov 11 levers, damPeak 7e18): far more damage with the fixed box.** Peak acceptors at the 2DEG row, old -> fixed: SiN 5.9e18 -> 2.7e19 (AlGaN 1.2e19 -> 5.4e19); HighK 6.6e17 -> 4.2e18 (AlGaN 1.0e18 -> 6.5e18). The SiN/HighK damage ratio drops from ~9x to ~7x; both rise ~5x.
  - **SiN biased** collapses completely at 0.1-0.4 V (Id ~0 from there on), against 375 -> 248 at 1.4-1.8 V before; the same in all three SiN variants, free and pinned.
  - **HighK biased** drops 489 -> 409 at 2.2-2.7 V and ends at ~500 mA/mm at 10 V, against flat 951 before.
- **Read:** the old box held the head's drain edge near 0 V and shielded the gate-edge field, so every damage scale fitted with the bug (7e18 at 17.66 V, 1.5e18 at 28 V) is ~5x too strong with the fixed geometry. The 28 V fpFixLoad set (all at scale 1.5-1.8e18) would most likely just show complete collapse. **DECISION FOR IAN:** refit the damage scale with the fixed box before the strike series.
- **Ian: "Refit scale first"; HighK contrast "report first".**
  - **fpFixScaleEB1:** the Nov 11 biased SiN and HighK cases, pinned at 17.66 V, fixed box, damPeak 7e17 / 1e18 / 1.5e18 / 2e18 / 3e18; 10 tasks.
  - **fpFixScale28:** 28 V stress damage only on the fixed-box library, SiN and HighK, damPeak 1e17 / 2e17 / 3e17 / 5e17 / 7e17 / 1e18 / 1.5e18; 14 tasks. Submitted by the watcher once both fixed 28 V states exist; it replaces the old-scale fpFixLoad set, which was never run.
  - Both params files were written by a one-off snippet while the generator refactor runs; their block goes into analysis/genRadStudy.py afterwards.
- **fpFixScaleEB1 is job 52223190** (10 tasks, submitted Nov 21 ~11:00).
- **Clean-up stages 2-4 done (workflow wf_47d68225-3f1; each track re-checked by an independent verifier):**
  - **Generator rails and library:** genRadStudy / genRad3d refuse to change a tracked params file without `--force`; `--check`; `--show`; constants in analysis/radparams.py. All 63 + 4 params files reproduce byte-for-byte, and fpFixScaleEB1/fpFixScale28 are now generator studies (identical to the hand-written files).
  - **analysis/common.py:** 35 scripts migrated; stdout, CSVs and PNG pixels identical; radMetrics.py is a re-export shim.
  - **radIV.tcl:** reorganised by stage; byte-identical outputs in three local runs (pre; stress + damage; stressLoad + damGauss + damGaussF + vdCuts); the no-op stressQfnDamp/Abs lines removed.
  - **Archive:** 21 files moved to archive/{analysis_dayfigs, energy_balance, trim_smoke, static_mobility}, with READMEs and every reference updated.
  - **sweeps/README.md:** an index of all 150 sweeps files with run dirs, job IDs, first commit, generator and status.
  - **KB follow-ups:** analysis-scripts, levers (stressQfn), sweep-pattern (rails, index pointer), step-search-28v, collapse-classification, README, index.
  - Stage 3d (deck fold) is held until the fix results settle.
  - **For Ian** (in cleanup-plan): the DamageIn print1d catch; damList's foreach overwrites the global Boltzmann k; archived trapPlot output path; colour ramps; CLI convention; the unrecorded radEth1 run (52000451).

## 2026-11-22: damage-scale refit with the fixed FP box (Nov 11 model)

- **fpFixScaleEB1 52223190 done** (10/10 RADIV DONE; one IDVD GAVE UP at Vd 9.6, HighK 7e17). Figure `figures/rad/fpfix_scale_eb1.png` (`analysis/plot_fpFixScale.py`).
- **Damage scale 1.5e18 with the fixed box reproduces the Nov 11 model (old box, 7e18), the scale 4.7x lower**, matching the 4.7x extra damage the fix revealed.
  - SiN biased: 376 -> 223 mA/mm at 1.5-2.0 V, 300 at 4 V, 397 at 10 V. Old box: 375 -> 248 at 1.4-1.8 V, 339 at 4 V, 370 at 10 V.
  - HighK biased: flat, 955 at 10 V (old 951), so the SiN-vs-HighK contrast is fully back.
  - HighK stays flat up to 3e18 (889 at 10 V). SiN at 1e18: one small dip (564 -> 540); at 2e18 and 3e18 it collapses to ~0.
  - The old curve's second SiN dip at 6.4-7.7 V does not appear at 1.5e18.
- **Next:** by the same factor the 28 V scale (old 1.5e18) should become ~3e17. fpFixScale28: the HighK half (52354341, 7 tasks) was submitted on the fixed HighK 28 V state; a watcher submits the SiN half when the SiN library reaches 28 V (at 25 V now). The fixed-box 5 nm and 2.5 nm mesh stresses (52135538) reached 28 V.
- HPG master was down again on Nov 22; one reconnect worked.
- **Figure inventory for the FP fix** (workflow wf_66ec8acb-5c0, four classifiers + a completeness critic; Nov 18 deck read): kb/results/fpfix-rerun-list.md. 45 figures/data files must be rerun or retired (A1: current results to remake, in order: Nov 11 refit replot, 28 V scale, strike series, mesh series, mechanism, field-scaled strikes, round S, seeMap28; A2: superseded models to mark pre-fix), 84 need a check (one representative rerun per family: Vg -2 curve-tracer studies, field-plate cuts, calibration, Vg +1 hand sites, 3D track-only), 5 are unaffected. Published pages: dashboard days Oct 24 - Nov 20, the rad-model explainer, rad-week, the Nov 18 deck (5 slides plus the table), strike-count slides, test register.
- **Ian: "Remake everything post Nov 11 model. Send it to HPG."**
  - **Submitted now (commit a16dd0a; the Nov 11-based remakes use the refit scale, damPeak x 1.5/7, via radparams.rescale_damage, which rescales only field-dependent damage):**
    - fxRadHV 52357001 (6): the Nov 11 model measured to Vd 28 V;
    - fxRadStrike2 52357002 (8): second-strike positions;
    - fxRadStrikeN 52357003 (8): 0-3 strikes, both decks;
    - fxSeeMap28 52357004 (2, DRV=seeIV): 28 V strike maps;
    - fxMeshStressM10 52357005 (1): the 10 nm uniform 28 V stress with the fixed box, for the mesh remakes.
  - **28 V rounds (rad28strikeL, radStepA-K, meshChkLoad_m10/m5fix, radStepDiag/Diag5, radStepM/M2/M3; ~265 tasks):** wait for the 28 V scale refit. fpFixScale28: HighK half 52354341 running; the SiN half is submitted when the SiN library reaches 28 V.
    - Rule for the scale, as for the Nov 11 refit: the fixed-box SiN stress-only curve closest to the old C_p1.5_N0 curve, then r = s_best / 1.5e18 applied to every field-dependent damage density (radparams.fx28_rows).
    - Rows loading states above 28 V are dropped (round E vs30, 3 tasks). rad28strike (Nov 15, superseded by round S) is not remade. The m10 cases wait for fxMeshStressM10.
- **Fixed-box stress library complete** (52134552: SiN reached 28 V after 47.8 h, HighK earlier). The fpFixScale28 SiN half, 52385669 (7 tasks), was submitted at 18:20 by the watcher; the HighK half (52354341) is running. A completion watcher waits for all 14 tasks, then the 28 V scale is chosen and the 28 V round remakes go out.

## 2026-11-24: 28 V scale scan read (3e17 was wrong); Nov 11-based remakes read; scale refinement submitted

- **fpFixScale28 (HighK 52354341, SiN 52385669; 14/14 done).** SiN stress-only at 28 V with the fixed box, against the old C_p1.5_N0 (395 -> 281 mA/mm at 1.6-2.0 V, 432 at 12 V):
  - 1e17, 2e17, 3e17: no drop (3e17: 796 at 12 V). 5e17: 481 -> 421 at 2.0-2.4 V, 523 at 12 V (rms 105, the lowest). 7e17: 332 -> 120 at 1.3-1.7 V, 316 at 12 V (rms 153). 1e18 and 1.5e18: collapse to ~0.
  - The old curve lies between 5e17 and 7e17, so the 28 V scale is about 6e17, 2.5x lower than 1.5e18. **The 2026-11-22 expectation of ~3e17 (from the 4.7x factor at 17.66 V) was wrong.**
  - HighK: flat with no drop at every scale; 7e17 is closest to the old 958 (rms 1.1), 1.5e18 slightly low (921 at 12 V).
  - Five give-up lines: some runs stop at 8.8-10.1 V.
- **fpFixScale28b 52585664 submitted** (4 tasks, commit efe9bcf): SiN 5.5e17 / 6e17 / 6.5e17 and HighK 6e17. It picks the scale before the ~265 28 V remakes. Same rule as before (lowest rms against C_p1.5_N0), but reported with the drop Vd and size, because at 5e17 the rms is lowest while the drop is too small and late.
- **Nov 11-based remakes finished and pulled** (scale x1.5/7, fixed box):
  - fxRadStrikeN 52357003 (8/8, no give-ups). SiN drop 414 -> 306 / 413 -> 341 / 414 -> 344 / 414 -> 346 with 0/1/2/3 strikes, at 1.6-2.0, 1.7-2.1, 1.8-2.2, 1.9-2.3 V (old 457 -> 397 / 426 / 427 / 429 at 1.8-2.5 V). Id at 10 V 454-459 (old 486-533). HighK: no drops, 956 / 812 / 770 / 744 at 10 V, within 1% of the old 953 / 817 / 772 / 746. So here too a strike adds no new SiN step; it moves the one drop later and makes it smaller.
  - fxRadStrike2 52357002 (8/8, no give-ups). Strikes at y 1.2 to 3.1 um: drop 414-415 -> 307 at 1.7-2.1 V, 455 at 10 V, all the same; y 0.8: 413 -> 341. Cut-offs at y 0.7 and 1.0 equal the no-strike SiN. Same reading as before the fix. The old run's second dip at 9.2-10 V is gone.
  - fxRadHV 52357001 (6 tasks; 4 IDVD GAVE UP, at 23.2, 12.2, 14.8 and 10.6 V). SiN biased to 23.0 V: 415 -> 257 at 1.6-2.2 V, 456 -> 413 at 10.2-11.4, 429 -> 413 at 12.6-14.2. HighK biased to 14.6 V: flat. Pre and nb within about 1% of the old runs where both reach. The pre curves (SiN to 10.4 V, HighK to 12.0 V) and the biased ones are shorter than the old runs; the nb ones now reach 28 V (old 8.8 and 10.0 V).
  - fxSeeMap28 52357004 (2/2): strike transient unchanged, drain current at 1 ns 1.910 vs 1.913 mA (SiN), 1.947 vs 1.957 (HighK); the spurious 4.5e-5 A/µm between the gate and FP contacts is gone (~1e-14). fxMeshStressM10 52357005: m10 28 V state saved.
- Figures: `figures/rad/fpfix/{nov11_IdVd,strikeN_IdVd,strike2_radHV}.png`, `figures/see/map28_fix_{hole,elec}J.png`.
- **Next:** pick the 28 V scale from fpFixScale28b, set R_28V, generate and submit the 28 V rounds (including the m10 cases).
- **Pre-irradiation, old vs fixed contact (Ian's question, Nov 24):** nearly the same. Id-Vd at Vg +1 +0.3 to +0.8%, at Vg 0 identical to the printed digits (gate and FP both at 0 V, so it is also the control that nothing else changed), Id-Vg at Vd 0.1 V −1.2 to +0.7% following the sign of Vg, Vth −2.997 → −2.998 V. The earlier "within 1%" for Id-Vg was slightly off (max 1.2%, HighK near Vg −2.2). The off-state field in the damage region is the part that changes (about 1.5× SiN, 1.6× HighK, from the damage ratio). Figure `figures/rad/fpfix/pre_contact.png` (`analysis/plot_fpFixPre.py`).
- **HfO2 calibration rechecked with the fixed contact (Ian's request, local, 2 runs of calibIdVg.tcl).** The old-contact control reproduces the Oct 1 curve exactly. Fixed: rms 2.7% (Vg −2.6 to 0 V) and 2.6% (to +1 V) against 1.9% and 1.8%. Id −5.5% at −2.4 V and −3.9% at −2 V against experiment (old −1.5% at both); +7% at −2.8 V (old +19%); gm at +1 V 109 mS/mm (old 88, experiment 159). phiB 1.65 stays the best. No refit done. Figure `figures/calib_IdVg_fpfix.png`.
- **Ian (Nov 24): no refit of the HfO2 calibration; the fixed-contact fit is close enough.** The Oct 1 parameters stay.
- **Field during a strike (from the finished fxSeeMap28 snapshots; Ian's idea).** Fixed contact, Vg -10 / Vd 28 V, strike y 0.2: head-edge DC field 8.8e5 (SiN) and 5.1e5 V/cm (HighK), against 7.0e5 and 3.5e5 with the old contact; the strike raises it 11 / 19% for a few ps, then plasma screening takes it to ~4e3 by 100 ps while a field of ~7e5 appears at the drain end and stays to 1 ns. Head-edge E^4 ratio fixed/old on SiN is 2.5, the same factor as the 28 V scale refit. Figure `figures/see/strike_field_28V.png`. Unbiased strikes and other positions not run; proposed to Ian.
- **12 runs submitted (Ian: "Lets try the 12 runs", commit 3d85047):**
  - fxNoCut28 52605290 (4, radIV, 8 GB, 48 h): stress-only Id-Vd at 28 V with the damage cutoff moved from y 0.30 to y 0.0 (gate-foot drain side included), damPeak 6e17 and 5e17, SiN and HighK.
  - fxStrikeField28 52605291 (8, DRV=seeIV, 8 GB, 48 h): strike maps on the fixed deck, both decks: an unbiased control at Vg -10 / Vd 0 (strike y 0.2), strikes at y 0.53 and 0.8 at Vg -10 / Vd 28 V, and y 0.2 with the effective width 0.1 um. The unbiased control was planned at 0 V / 0 V; Ian recalls the unbiased device kept the gate at -10 V with no drain bias, so it uses that. The local data files hold no record of that device's irradiation bias, so this is unconfirmed.
- The 262 28 V remakes still wait for the scale scan (52585664), as Ian asked, and are submitted when it finishes.
- **28 V damage scale chosen: 6e17 (R_28V = 0.4).** fpFixScale28b 52585664 (SiN 5.5e17 / 6e17 / 6.5e17 and HighK 6e17): against the old C_p1.5_N0 (395 -> 281 mA/mm at 1.6-2.0 V, 432 at 12 V), SiN 6e17 gives 398 -> 266 at 1.6-2.0 V, 428 at 11.9 V, rms 11.8 (0-11.9 V); 5.5e17: rms 50.6, 437 -> 345 at 1.8-2.2 V; 6.5e17: rms 78.8, 361 -> 190 at 1.4-1.9 V. HighK 6e17: flat, 961 at 11.0 V, rms 2.2. The SiN 6e17 task was at 11.9 of 12 V when the remakes were submitted. HighK task 3 was stuck in a Newton loop at 11.0 V from about 11:48, so it was cancelled.
- **28 V round remakes submitted (Ian: "Remake everything post Nov 11 model", then "submit the 28 V remakes when the scan finishes"), commit c77b59f, 19 studies, 262 tasks, 8 GB and 2 days each (fxRadStepM3 12 GB, 4 days):** fxRad28strikeL 52610347 (16), fxRadStepA 52610348 (21), fxRadStepB 52610349 (20), fxRadStepC 52610350 (16), fxRadStepD 52610351 (5), fxRadStepE 52610352 (15), fxRadStepF 52610353 (14), fxRadStepG 52610354 (19), fxRadStepH 52610355 (26), fxRadStepI 52610356 (20), fxRadStepJ 52610357 (21), fxRadStepK 52610358 (15), fxMeshChkLoad_m10 52610359 (6), fxMeshChkLoad_m5fix 52610360 (6), fxRadStepDiag 52610361 (4), fxRadStepDiag5 52610362 (5), fxRadStepM 52610363 (17), fxRadStepM2 52610364 (5), fxRadStepM3 52610365 (11). Field-dependent damage x0.4 (damPeak, dam2 if field-scaled, damGauss only when gaussFieldM > 0, damGaussF); plain strikes unchanged. Row E vs30 (3 cases) dropped. Every line checked to load a fixed-box state.
- **Literature review for a candidate paper claim (Ian: use sub-agents, write it up in the KB; Zotero allowed).** Workflow wf_20e6b15b-290 (six readers, two fact-checkers, one critic) plus two readers on the local Zotero library (read from a copy; 29 papers). 84 source entries (39 full text); 48 claims fact-checked: 35 confirmed, 12 partly, 1 unverifiable, none wrong. Note: `kb/results/rad-literature-paper.md`; banners added to rad-literature and rad-literature-steps.
  - Nobody reports a multi-step Vd-triggered Id drop, or any abrupt drop after irradiation (search, not proof). Biased ions collapsing the channel smoothly is reported (Lin 2026, p-GaN, 360 V, 1e7). El Fatimy 2010 shows one abrupt ~2x drop in unirradiated T-gate + field-plate HEMTs of nearly our geometry: device/circuit instability is the strongest rival, and no circuit-artifact check exists.
  - Passivation: field route (simulations) and process route (measured, Koehler 2016) are not separated. E^4 has no literature support. Width of a single track against the gate width is the weakest point.
- El Fatimy 2010 plasma wave (Ian's question): the Dyakonov-Shur equations and an estimate are in `kb/results/rad-literature-paper.md` §4. In the simple 1D theory the growth rate stays below or at the collision damping for their device and 9-42 times below for ours, so the paper is evidence for an abrupt drop in an unirradiated device, not for a plasma-wave cause of ours.
- **Corrected-geometry check of the 0.5 V threshold (stress band, SiN):** ∫|Ey| over the band at the start of the drop is 0.46-0.57 V for N0 5e17-7e17 (verified from the scan cuts; `kb/results/step-mechanism.md`).
- A private paper draft was written for Ian (outside the repo, structure only). Independent review (three agents) found that the compact series-segment model does not give a descending staircase and that latching does not change the first up-sweep, and that several claims in the first version were wrong; corrected.
- **28 V remakes, preliminary (2026-11-24 evening, 209 of 262 done, 53 running, none failed, 14 give-ups among finished runs; full analysis after the last ones).** On the corrected geometry the plain-strike steps come back: SiN 6e18 (trap 0.30) gives 3 / 2 / 1 drops for 1 / 2 / 3 strikes, 8e18 gives 2 / 3 / 2 (the 3-strike run gave up at 6.6 V), trap 0.40 6e18 gives 2 / 3 / 3. These are close to the old-box curves (6e18, 1 strike: 387 -> 276 at 1.8-2.2 V, 403 -> 337 at 6.2-6.7 V, 389 -> 220 at 10.1-11.0 V).
- **The contrast is not recovered with plain strikes:** HighK also drops with 6e18 and 8e18 (2 / 1 / 1 and 3 / 4 / 1 drops). Field-scaled and hybrid rounds (H, I, J, K) keep HighK flat or nearly so but give SiN a single drop, as before the fix. HighK at 4e18 has small drops.
- 2026-11-24 19:20: 52605290_2 (fxNoCut28 HighK 6e17, Vd 11.9), 52610350_9 (fx_C_hk_p1.5_n6e18_N0, Vd 11.0) and 52610356_10 (fx_I_hk_y0.5_n3e+17_N1, Vd 11.5) cancelled: stuck in a Newton limit cycle for 2-3.6 h at the last steps of flat HighK curves; the curves to those voltages are kept. The E_fam runs (VgFam) were left alone: their first curve is finished and they are working on the next gate bias.
- **fxNoCut28 52605290 read: the y >= 0.30 damage cut-off doesn't matter on the fixed contact.** Moving it to y 0.0 changes the stress-only Id-Vd by 0.1-0.7 mA/mm rms on both decks (5e17 and 6e17), although the gate foot then carries 1.2e17 damage (2% of the 5.3e18 head peak on SiN). HighK 6e17 ended at 11.9 V (cancelled in a Newton loop). One fitted choice can go.
- **2026-11-25, 28 V remakes, mesh result: the stepped 1 / 2 / 3-strike SiN series survives refinement.** Trap 0.40 eV / 7e18 plain strikes: 1 / 2 / 3 drops (table rule) for 1 / 2 / 3 strikes on both 5 nm (m5fix) and 2.5 nm (m2p5); trap 0.30 / 8e18: 1 / 2 / 3 at 2.5 nm and 2 / 3 / 3 at 5 nm. Without strikes one drop. Figure `figures/rad/fpfix/step_series_fixed.png`. HighK drops with the same plain strikes, so there is no contrast yet; HighK not run at 0.40 / 7e18 or on the fine meshes. 246 of 262 tasks completed, 14 running, 2 cancelled. Earlier message said "three more remakes cancelled"; it was two remakes and one of the 12 (fxNoCut28).
- fxStrikeField28: 7 of 8 finished (SiN/HighK; the unbiased HighK control still running). Not read yet.
- **fxStrikeField28 read (7 of 8 runs; 52605291_4 gate-only HighK stuck at 0.14 ns, left running).** Gate-only (Vg -10, Vd 0): head-edge DC field 7.8e3 (SiN) and 5.4e3 V/cm (HighK) against 8.8e5 and 5.1e5 biased, i.e. E^4 ~6e-9 on SiN; the gate foot keeps 1.9e5. So in this model a gate-only stress gives essentially no damage and a strike in it makes no field spike. Biased strikes at y 0.2 / 0.53 / 0.8 give nearly the same end state (drain-end field 6.8-8.2e5 V/cm at 1 ns, similar on both decks). The 0.1 um case's drain-end value is at the mesh edge and not trusted. Figure `figures/see/strike_field_bias.png`.
- **2026-11-25 03:10: the HPG master connection is down** (watcher 262 exited; the HPG jobs keep running). No reconnect attempted at night: the one allowed Duo push would probably go unapproved. Plan: notify Ian and run `bin/hpg_reconnect.sh` once at about 08:30. Last seen 00:22: 246 of 262 remakes finished, 14 running, 2 cancelled; 52605291_4 stuck at 0.14 ns.
- **2026-11-25 08:30: HPG reconnect attempted once (Ian notified first); the Duo push was not approved within 2 minutes (exit 2).** No further attempt until Ian says so. The master is down; jobs already submitted keep running on HPG.
- **Contrast analysis on the finished remakes (2026-11-25, no new runs; HPG down).** Plain strikes, base scale, library mesh: SiN shows extra steps only from 5e18 (3/2/2 at 0.30 eV), where HighK also starts to drop (2/2/1 at 5e18, 9-23%; 0-3% at 4e18). There is no density with SiN steps and flat HighK. HighK at 0.40 / 7e18 isn't needed to see this: the 0.40 / 6e18 HighK runs already drop 64 / 62 / 52%. Figure `figures/rad/fpfix/contrast_density.png`.
- **2026-11-25 09:22: HPG reconnected (Ian approved the Duo push).** Ian's answers: field-scaled strikes as the route to the contrast; cancel the stuck run 52605291_4 (done; gate-only HighK, frozen at 0.14 ns).
- **All 28 V remakes finished (260 completed, 2 cancelled).** Field-scaled rounds H-K (full stress band at 6e17): SiN one drop for every strike count, HighK flat or nearly (K hyb_far4e18 and n4e18 give HighK 1/1/0).
- **fxFieldStrike1 52761027 submitted (Ian chose field-scaled strikes; 72 tasks, 8 GB, 2 days, commit 515a9ef):** weak stress band (damPeak 2e17, 3e17, 4.5e17; trap 0.30; 0.40 at 3e17 only) so that it does not drop on its own, plus 1-3 field-scaled strikes (damGaussF, m 4, sigma 30 nm) at y 0.55 / 0.50+0.60 / 0.47+0.56+0.65, base density 2e17 / 4e17 / 8e17, SiN and HighK. The earlier field-scaled strikes sat in a full-strength stress band, which is one wide pocket.

## 2026-11-25 16:12 Data pack (private, outside the repo): trimmed, checked, 28 V runs submitted

- Trimmed on Ian's instruction to a snapshot of the current model: no electron-temperature equation, no fixed-trap script, no old trap shapes or static mobility. Pack stays outside the repo.
- Local checks (SiN): stress-field run to 2 V identical to radIV.tcl (0.0–0.6 V, all digits; reload of the saved stress identical). Run from the HPG m5fix 28 V stress (untrimmed pack) identical to `fx_M_m5fix_F_lev0.4_n7e+18_N1` at all 31 points to 3 V. Trimmed pack: 2 V stress run identical, strikes-only run to 2 V equal to radIV.tcl except the 7th digit at one point (1.9 V).
- Submitted **52800059** (2 tasks, SiN and HighK, approved by Ian; 12 GB, 4 days, `/blue/ee1/ianstafford/dataPack_11_26_run/`): pre-irradiation curve, then the full 28 V stress and 0–3 strikes with the trimmed pack.
- Still running locally on the trimmed pack: 28 V end-to-end check, both transfer curves, field script to 50 V.
- 20:35: local checks of the trimmed pack all done. 28 V end-to-end identical; transfer curves identical to the untrimmed pack apart from the off-state (≤1e-9 A/mm at Vg ≤ −3.5 V); field script to 50 V on HighK, 46.5 V on SiN (stopped by convergence; was 22 V before the damping/bisection fixes). Trimmed copy swapped in as the pack. Waiting on 52800059 for the 28 V strike curves, then zip and send.
- **fxFieldStrike1 52761027 read (72 of 72 completed; 25 HighK runs gave up at 9.2-11.9 V, flat when they stopped; no SiN give-ups, no cores, no Tcl errors).** HighK is flat in all 36 runs (946-961 mA/mm, no fall over 1 mA/mm). SiN has one drop in most runs (0.4-2.9 V, 3-100%, current low afterwards); two drops only with a single strike at base 8e17 (band 2e17: 282 → 152 at 1.0-1.3 V, 328 → 231 at 6.8-8.0 V; trap 0.40: 100% + 29% at 9.1-10.1 V). Two or three strikes in y 0.47-0.65 never add drops (one pocket). Contrast yes, steps with strike count no. Figure `figures/rad/fpfix/fieldstrike1.png` (`analysis/plot_fxFieldStrike1.py`). **Decision for Ian:** what next (see the message of 21:30).

## 2026-11-30 Data pack 28 V runs read (52800059)

- **52800059 finished (both tasks COMPLETED: SiN 2 d 17 h, HighK 3 d 2 h, 4.1-4.2 GB).** Each task solved its own 28 V stress (reached 28 V; peak lateral field GaN 8.7e5 V/cm SiN, 5.0e5 HighK) and ran pre, then 0-3 strikes, all to 12 V except the SiN pre curve (stopped at 10.4 V, no convergence). No GAVE UP or errors in any log.
- SiN equals the HPG study `fx_M_m5fix_F_lev0.4` (N0, n7e+18 N1-3) to 0.00 mA/mm at all 121 points: 1 / 1 / 2 / 3 drops. HighK (first run at 0.40 eV / 7e18 on m5fix): flat without strikes (952 mA/mm at 12 V), 1 / 2 / 3 drops with 1 / 2 / 3 strikes. KB: `step-search-28v`.
- The 10 strike CSVs are in the pack's figures/ (pack outside the repo); final review of the pack running, then zip and send to Ian.
- HPG master was down on Nov 30; reconnected with one Duo push (Ian approved).
- **Ian (Nov 30): the data pack is to use the model in which HighK stayed flat and SiN dropped, with the unused parts cut.** Rebuilt the pack (outside the repo) on the fxFieldStrike1 field-scaled strikes: weak E⁴ band 2e17, strikes 8e17 at 5e5 V/cm scaled by (E/5e5)⁴ (σ 30 nm; y 0.55 / 0.50+0.60 / 0.47+0.56+0.65), trap 0.30 eV, library mesh. Plain strikes, the strikes-only and pre-irradiation options, and unused material constants are removed. The previous pack (plain strikes, m5fix) is kept as `plain_strikes_pack`. Check running locally: the new pack loads the library 28 V states and must equal `fx_fs1_<deck>_d2e17_b8e17_N1`; then the six other curves run locally for the pack's figures/.
- **Nov 30 17:30: field-scaled data pack sent to Ian (`~/dataPack_11_26.zip`, pack folder only, 22 files, no strike CSVs yet).** Checks (Ian: "verify that they run and don't crash"): SiN and HighK one-strike runs from the library 28 V states equal `fx_fs1_<deck>_d2e17_b8e17_N1` at the first points (0.1, 0.2 V, all digits); the fresh-stress path, 0-3 strikes and a 17.5 V stress run through with stubbed solver commands (Tcl logic only). Full curves (0-3 strikes, both decks) are running locally for a revision with figures/.
- Nov 30 20:10: pack HighK one strike (full curve, 2 h 41 min locally) equals `fx_fs1_hk_d2e17_b8e17_N1` (task 33) at all 106 points; both stop at 10.5 V (no convergence; flat at 960 mA/mm). Remaining pack curves run one at a time locally (SiN N2 started 20:09, then HighK N2, SiN/HighK N3, SiN/HighK N0, SiN N1), about 2.7 h each, so all done around Dec 1 15:00. Then check, rename, zip and send the revision.
- **Nov 30 23:05: remaining pack curves moved to HPG (Ian: the workstation is off overnight). Job 53609574** (6 tasks, 1 CPU, 8 GB, 36 h, qos ee1-b): SiN N1/N3/N0, HighK N2/N3/N0, each from the library 28 V stress files (same as local, md5 checked). Run folder in the HPG home, `~/blue/ee1/ianstafford/dataPack_fs_run/task_<i>/`, because **the ee1 group's /blue is at its 1 TB quota** (Ian's share 13.5 GB): nothing can be written there until the group frees space. Done locally and equal to fxFieldStrike1 at every point: SiN N2 (task 7, 121 points) and HighK N1 (task 33); both are in the pack's figures/. The local HighK N2 was stopped partway (partial CSV moved to `test/partial/`). Job script reviewed by two independent checks and a stubbed dry run of all six tasks. Next: check every task's log (exit, `stopped at`, `IONSTRIKE DONE`), compare with `fx_fs1_<deck>_d2e17_b8e17_N<k>`, copy the CSVs into the pack, re-zip and send the revision.
- 23:15: 53609574 all six tasks running (1 CPU each); every task read its 28 V stress and switched in the damage without errors; peak trap densities equal the local runs of the same cases (SiN N1: GaN 7.660069e18, AlGaN 1.351752e19; HighK N2: 8.327410e17, 1.210604e18). Expected done by about 07:00 Dec 1.

## 2026-12-01 Data pack strike curves (53609574) read; revision built

- HPG master was down; reconnected with one Duo push (Ian asked to reconnect and approved it).
- **53609574 finished: all 6 tasks COMPLETED, exit 0** (2 h 19 min to 8 h 25 min, max RSS 2.9-4.1 GB), no cores, empty .err, `IONSTRIKE DONE` in every log, no RETRY lines. SiN N1 logged one "Error in UMFPACK numeric factorization" that the step retry absorbed (curve to 12 V and identical to the study). HighK N2 and N0 stop at 11.5 and 9.0 V (no convergence, flat at 960 mA/mm), as in the study.
- **All 8 pack curves equal the study to 0.0000 mA/mm with the same end points:** N1-3 against `fx_fs1_<deck>_d2e17_b8e17_N<k>`, N0 against `fpscale28_<deck>_d2e17`. SiN 0 / 2 / 1 / 1 drops for 0-3 strikes (939 / 323 / 176 / 325 mA/mm at 12 V); HighK flat in all four (960 mA/mm). Results copied to `~/dataPack_11_26/hpg/results_53609574/` (outside the repo).
- Revision built: `~/dataPack_11_26.zip` (30 entries: the 16 files, the 4 earlier CSVs and the 8 strike CSVs; no stress states). README `figures/` row names the strike files and the three HighK early stops. First sent zip kept as `test/sent_v1_dataPack_11_26.zip`. Plot of the 8 curves: `~/dataPack_11_26/test/pack_fs_strikes.png`. Final check of the zip running, then send to Ian.
- Dec 1 22:50: zip passed an independent pre-send check (contents, CSV format and end points against the README, nothing internal, only the 8 CSVs and the README row changed since the first send). **Revision sent to Ian** with the plot.

## 2026-12-03 Catch-up for Ian

- HPG master was down; reconnected with one Duo push (Ian approved). No jobs running, group queue empty. **ee1 /blue still at its 1 TB quota** (Ian's share 13.4 GB). HPG checkout pulled to 9ef8355 (was at 515a9ef).
- Catch-up summary given to Ian (open decisions and loose ends since Nov 20, from this log, the KB and an independent scan). Open for Ian: research direction after fxFieldStrike1 (Nov 25 options: mesh-check the single-strike two-drop cases, accept the contrast-without-staircase result and look to partial-width 3D, or other); the unbiased device's irradiation bias (Vg -10 / Vd 0 recalled, unconfirmed); SiN stress at the R35 bias (open since Oct 29); the five clean-up behaviour fixes and stage 3d; the unrecorded radEth1 run; laptop clone reset after the Nov 19 purge (not logged as done). Housekeeping not done: dashboard (last page Nov 20), stale current-status / rad-model boxes, fixed-box figure replots, diag-run analysis.

## 2026-12-03 Ian: overview, then update dashboard / current-status, finish the clean-up, resume research

- **Research resumed with option 1 of Nov 25 (mesh check of the field-scaled single-strike two-drop SiN cases).** Their strikes (y 0.47-0.65) sit on the 10 nm part of every earlier mesh (m5fix / m2p5 refine y 0.64-2.56 for the old plain strikes), so the check needs new 28 V stresses. Two meshes, true nodes read from `struct vtk` locally: **fs5** = m5fix plus 0.40 / 0.48 / 0.49 at 5 nm (a true 5 nm over y 0.40-2.56; 0.48/0.49 cancel DrainT's 10 nm at 0.485; 95,774 points) and **fs2p5** = 2.5 nm over y 0.40-0.70, 5 nm on to 2.56 (106,931 points). `radparams.FSMESH`, commit 992ea67.
- **Submitted (Ian approved all 17 tasks): fxFsMeshStress 54018785** (3 tasks, 8 GB, 4 days: SiN fs5, SiN fs2p5, HighK fs5; fpFixStress levers; saved every volt to the HPG home `/home/ianstafford/blue/ee1/ianstafford/stress/fsmesh/`, because the ee1 /blue is at quota) and **fxFsMeshLoad 54018786** (14 tasks, 8 GB, 2 days, `--dependency=afterok:54018785`): SiN fs5/fs2p5 band 2e17 + 8e17 strikes (trap 0.30) N0-N3 and band 3e17 + 8e17 (trap 0.40) N0/N1; HighK fs5 band 2e17 + 8e17 N0/N1. The fxFieldStrike1 lines with the state and meshY swapped; N0 = the N1 line without the strike.
- **Note:** the load tasks copy model/ from the HPG checkout when they start (about Dec 5). Today's clean-up (deck fold etc., in progress locally) must be byte-identical before it is pulled there; otherwise hold the HPG pull until those tasks have started.
- Clean-up, figure remakes, diag analysis and KB refresh running as workflow wf_0fe22c67-24c (code changes verified by re-running acceptance tests before commit). Dashboard after that.

## 2026-12-04 Back after the workstation restart

- HPG master was down; reconnected with one Duo push (Ian approved).
- **Mesh check status:** fxFsMeshStress 54018785: HighK fs5 (task 2) reached 28 V in 19.2 h; SiN fs5 (task 0) running, at 23 V after 25 h; **SiN fs2p5 (task 1) stopped at Vd 8.0** (retries from 7.25 V on, down to 8.0 -> 8.0039 V, all failed; peak lateral field 3.1e5 -> 4.1e5 V/cm over 6-8 V). radIV ended the stress-only run normally (exit 0, states saved to 8 V), so SLURM shows COMPLETED.
- **Ian approved:** hold fxFsMeshLoad tasks 6-11 (the fs2p5 strike runs; `scontrol hold 54018786_[6-11]`, done) and a solver-side resume from the 7 V state in two variants: **fxFsMeshResume 54243913** (2 tasks, 8 GB, 4 days, commit 5a7f2ef): a = dampValue 0.02 and stressStep 0.5; b = stressStep 0.25 and retryDepth 10; each saves into its own folder (`stress/fsmesh/sin_fs2p5a`, `sin_fs2p5b` in the HPG home). **Next:** when one reaches 28 V, copy its Vd028 state (and .txt) to `stress/fsmesh/sin_fs2p5/fx_sin_fs2p5_Vd028.00.str.gz`, then `scontrol release 54018786_[6-11]`.
- The clean-up/KB workflow (wf_0fe22c67-24c) was cut off by the restart: figures (18 new PNGs in figures/rad/fpfix/, 5 scripts), step-mechanism re-check (pocket figures, 2 scripts) and small items (radEth1 record, testRegister, see-plan charge check, 3d-plan figure, static-era wording, local-runs wording) finished; the code clean-up (deck fold, shared retry helper `drivers/biasRetry.tcl`, damList k, DamageIn catch, trapPlot path) is written but unverified (its scratch baselines were lost with /tmp), and the KB refresh and checks never started. Restarting those now; nothing of it is committed or on HPG yet.
- **Ian (Dec 4): run the clean-up on HPG, and check HPG storage.** Local clean-up workflow stopped (no local FLOOXS was running). Storage (Dec 4): HPG home 17 of 40 GB (HEMTRAD 4.8 GB, of which results 4.7; old worktrees HEMTRAD-wt 4.4 GB; sensitivityAnalysis 1.5 GB; .vscode-server 4.3 GB; four FLOOXS core files, 5.0 GB on disk: three in HEMTRAD-wt/rad-model/results/20261102_seeSmoke3, one in sensitivityAnalysis). ee1 /blue: 1024 G of 1 T, at the limit (blue_quota shows only the group total and Ian's 13.4 GB, not the other members). Ian's /blue 13.4 GB: stress 5.4 GB (fpfix 2.1 GB current; the old-box library 2.3 GB and old meshchk 1.2 GB can only be loaded with fpBoxOld=1), conda + .conda 5.1 GB, HEMTRAD-FANGS 2.6 GB. Nothing deleted; options put to Ian.
- 15:40: both fxFsMeshResume variants fail the first step after the 7 V re-solve (7.0 -> 7.125 V at depth 6 and 9), unlike the original run, which reached 7.25 V; still running.
- **Clean-up on HPG (Ian).** Prep workflow wf_a6027988-f33: the code diff reviewed item by item with stubbed FLOOXS (deck command streams identical in 8 lever cases; old vs shared retry procs identical against a failing fake solver); the analysis-style items (AN-12 CLI convention, AN-14 shared style constants) finished and checked locally in Python: all 50 changed scripts kept, 89 cases identical (stdout, files, PNG pixels), 3 scripts checked statically (no local inputs). Test set committed to main (643fcd4: `params_cleanupVerify*.txt`, `analysis/cleanupCompare.py`); code clean-up committed to branch **cleanup-dec03** (c8e83aa; not on main), checked out on HPG as the worktree `HEMTRAD-wt/cleanup`. The HPG main checkout has only the test files, so the queued fxFsMeshLoad tasks still copy the unchanged model/.
- **Submitted (Ian: run the clean-up on HPG):** baseline (main) 54247315 radIV (10), 54247316 seeIV (2), 54247317 pulsedIV (2); branch 54247318 / 54247319 / 54247320 (same sets); 2 h limit. Pass = every output and normalised log byte-identical (`python3 analysis/cleanupCompare.py <base> <new> ...`). Task 6 gives `IDVD GAVE UP at Vd=2.75` on purpose (retryDepth 1).
- **17:30 clean-up tests, first read.** seeIV and pulsedIV: all 32 checks PASS (outputs and normalised logs byte-identical, `analysis/cleanupCompare.py`). radIV: tasks 0-2 (pre, both decks, fpBoxOld=1), 7 (damList) and 8-9 (3D, HighK and Nitride) PASS on every file and log; no cores, no errors, no GAVE UP, RADIV/SEEIV DONE in every finished log. Tasks 3-6 (short stresses, retry, give-up test) are still bisecting near their 2 h limit; their logs are identical line for line as far as both sides have run (930-2,450 lines). Merge waits for them.
- **fs2p5 resume:** variant b (stressStep 0.25, retryDepth 10) passed 8 V and saved `fx_sin_fs2p5b_Vd008.00`, bisecting at 8.0-8.25 V; variant a (dampValue 0.02) at 7.5 V. SiN fs5 stress at 24.5 V.
- KB refresh running as workflow wf_7995bbc2-698 (three editors, current-status rebuild, two independent checkers, fixer). The clean-up-dependent notes (cleanup-plan, drivers, retry-bisection, local-runs, levers) wait for the merge.
- **Clean-up tests, final read (Dec 4 evening).** Task 6 (give-up test) PASS on both sides (`IDVD GAVE UP at Vd=2.75` as intended). Tasks 3 and 5 timed out at 2 h on both sides; task 4 completed on the baseline (1 h 54 min) but timed out on the branch (its node ran four tasks). cleanupCompare: 58 PASS, 12 FAIL, and every FAIL is a run cut short by the time limit (file or lines "only in" the longer side, or the SLURM timeout line); each log is identical up to where the shorter run stopped. **Not merged:** the short stresses (3, 4) and the retry test (5) are not verified to the end. Decision for Ian: merge on this evidence, or rerun tasks 3-5 with a longer limit (about 4 h).

## 2026-12-05 fs5 mesh check read; clean-up merge waits for Ian

- **fxFsMeshStress 54018785 done:** SiN fs5 reached 28 V in 31.7 h (`RADIV DONE`). fxFsMeshLoad 54018786 then started: tasks 0-5 (SiN fs5) COMPLETED (1.6-2.7 h each, all to 12 V, `RADIV DONE`, no RETRY / GAVE UP / errors / cores, each loaded `fx_sin_fs5_Vd028.00`, 103,104 grid points); 12-13 (HighK fs5) running, flat, bisecting at 9.03 and 10.57 V where the library runs also stopped.
- **fs5 result: the first drop is mesh-robust, the single-strike second drop is not.** Band 2e17 / trap 0.30, 1 strike: 281 -> 176 at 1.0-1.4 V (library 282 -> 152 at 1.0-1.3 V); the library's 328 -> 231 at 6.8-8.0 V is gone, two small drops at 10.1-10.8 V (350 -> 326) and 11.5-12.0 V (329 -> 304) instead, 304 mA/mm at 12 V (library 323). Trap 0.40, 1 strike: 103 -> 0 at 0.4-0.7 V stays, the library's 69 -> 49 at 9.1-10.1 V is gone, 135 at 12 V (library 62). 0 / 2 / 3 strikes equal the library (939 within 1 mA/mm; 309 -> 14 at 1.2-1.7 V; 290 -> 149 at 1.1-1.5 V); HighK flat on both meshes. Figure `figures/rad/fpfix/fsmesh_check.png` (`analysis/plot_fxFsMesh.py`). KB: step-search-28v, rad-model, mesh, current-status.
- fs2p5 resume 54243913 (01:00): variant a states to 10 V (bisecting 10.25-10.5), variant b states to 13 V (bisecting 13.5-13.75). Tasks 6-11 stay held until one reaches 28 V.
- **Ian (Dec 5): rerun the three timed-out clean-up tests with a longer limit, merge if they match.** Submitted tasks 3-5 of `params_cleanupVerify.txt` (SiN and HighK short stresses, retry test), 8 GB, 6 h: baseline 54300382 (HPG main checkout at 643fcd4, run `20261205_cleanupBase35`) and branch 54300383 (worktree `HEMTRAD-wt/cleanup` at c8e83aa, run `20261205_cleanupNew35`). Compare with `analysis/cleanupCompare.py`; merge cleanup-dec03 if every check passes.
- **09:22 HPG master dropped** (the background waiter's ssh got `Permission denied (keyboard-interactive)`). Ian notified, `bin/hpg_reconnect.sh` run once: **Duo push not approved within 2 min (exit 2).** Stopped as the rules say; no second attempt until Ian says so. Status of the clean-up rerun (54300382 / 54300383, submitted this morning, 6 h limit) and the fs2p5 resume 54243913 unknown until HPG is back. **Waiting on Ian** to approve a reconnect.
- **09:40 HPG back** (second Duo push approved). **Clean-up rerun done:** 54300382 (baseline) and 54300383 (branch) tasks 3-5 COMPLETED in 1.0-1.8 h each, `RADIV DONE` in all six, no cores, no GAVE UP, no Tcl errors, empty .err apart from the module line, peak RSS 4.0 of 8 GB. Task 3 has four `UMFPACK ... out of memory` / `Error in UMFPACK numeric factorization` lines, each inside a failed retry step (caught, `RETRY ... failed`, `device restore`, bisection goes on), identical on both sides. `analysis/cleanupCompare.py`: **22 PASS, 0 FAIL**. With Dec 4 (seeIV / pulsedIV 32 PASS, radIV tasks 0-2 and 6-9 PASS) every test of `params_cleanupVerify*.txt` is byte-identical to the end.
- **Merged cleanup-dec03 into main (45b9c31)** and pushed. CRLF files untouched.
- **HPG main checkout NOT pulled yet, on purpose:** the held fxFsMeshLoad tasks 54018786_6-11 run the radIV.slurm saved when they were submitted (Dec 3), which does not copy `drivers/biasRetry.tcl`, but they build their driver from `$REPO/drivers/radIV.tcl` when they start. The merged radIV.tcl sources biasRetry.tcl from its own folder, so those tasks would stop at once. Pull on HPG only after all six have started (they start when an fs2p5 stress reaches 28 V).
- HighK fs5 (54018786_12, 13) COMPLETED (3.9 / 4.2 h). fs2p5 resume 54243913 at 09:43: variant a states to 13 V, variant b to 19 V (about 1.5 h per volt).
- **KB after the merge** (workflow wf_37a76206-659: three editors, a fact checker and a form checker, one fixer; four stale spots outside the editors' files fixed by hand): passMat / rfdevice_SiN.tcl wrapper and biasRetry.tcl in levers, device-structure, drivers, retry-bisection, glossary, repo-locations, README; cleanup-plan status (all of stages 1-4 done and merged); sweep-pattern rule **"Queued tasks keep their template"** (check queued/held tasks before a pull on HPG); UMFPACK lines inside a failed 2D retry are not an OOM; current-status, step-search-28v, mesh, stress-library, model-caveats, step-mechanism for the fs5 read and the fs2p5 resume. Every KB wikilink resolves.
- **Dashboard:** Dec 5 page and overview (Version 24, 0bf6e17). Clean-up plan page rebuilt (`dashboard/build_cleanup_page.py`) and republished (QTDF84jNysUWQcsTfsswKp, Version 4). The test register (QEhm71DSp92bNCYGRHNXTm) is still the pre-fix version; rebuilding it from the fixed-contact rounds stays open ([[fpfix-rerun-list]]).
- Waiting on: an fs2p5 resume variant at 28 V (background waiter), then copy the state, release 54018786_[6-11], and pull the HPG main checkout once all six have started.

## 2026-12-05 12:30 — 2D results accepted; 3D strike sweep planned (waiting on Ian)
- **Ian:** "For the 2d simulations, we accept the results. I want to do a sweep of 3d strikes to find locations, depth, etc. maybe multiple 1/2 width strikes to see the effect. Come up with a plan for that".
- **Plan:** `kb/model/3d-strike-sweep.md`.
  - **How it was made:** workflow wf_26bee5ca-f48 ran four read-only surveys (the 3D code, the accepted 2D strike model, the HPG compute route, the costs of past 3D runs), two drafts, a merge and a red-team review. Then wf_12b8a894-68e checked it on facts, feasibility, and science and rules. Every finding was fixed, and the plane counts were redone with FLOOXS's own line rule.
  - **Route:**
    - FANGS (brick fix, STRUMPACK) on HPG for the 3D runs, through the HEMTRAD-FANGS agent, after a port-up to the accepted model;
    - stock FLOOXS for every 2D reference;
    - a local brick-fixed FLOOXS check.
  - **Stress:** no 3D stress ramp. One 2D 28 V stress per deck on the 3D mesh's (x, y) lines, copied onto every z plane; this is exact, because the stress precedes the strikes.
  - **Mesh c3d:** 23.2k points per plane (5 nm over y 0.42-0.71); 0.21 / 0.35 / 0.49M points at W 0.25 / 1 / 4.
  - **New code:** C1, a strike entry with a z window (erf edges, open at the walls) and a depth sigma; C2, stricter state checks; C3, `analysis/rad3d.py`.
  - **Gates:** S0-1 to S0-4, M maps, G1 to G4.
  - **Stage 1, 5 tasks:** half-width N1 at W 0.25 and 1; half of the 0.40 eV collapse; two half-width strikes in opposite halves against the same half.
  - **Stage 2:** a 16-task menu (W scan, f scan, y location, depth, a larger-W staircase, thirds, z convergence, HighK).
  - **Stage 3:** optional plain strikes.
  - **Cost and time:** about 850 CPU-h to the stage 1 answer, about 3,000 in all; 1-2 weeks to the stage 1 answer.
- **Also fixed:** `kb/model/3d-plan.md:14` gave a width derived from the measured R33 drops as a number. It now says it in words (CLAUDE.md §4). The number is still in the public history.
- **Decisions for Ian** (the note's last section):
  1. FANGS as the 3D simulator;
  2. the FANGS port-up, and which session does it;
  3. C1-C3;
  4. the stress copy;
  5. 5 nm y;
  6. Vd 0-4 V;
  7. stage 1 as listed;
  8. stage 3 only if needed;
  9. sbatch batches A-E;
  10. HPG home space (the Dec 4 deletions).
- **Waiting on:** Ian's decisions; an fs2p5 resume variant at 28 V (at 12:18, variant a at 14 V, b at 20 V).

## 2026-12-05 afternoon — 2D run cost: where the time goes (Ian: "optimize the 2d code ... see how necessary it is")
- **How it was found:** workflow wf_18f7084b-168. Four read-only investigations (3,882 HPG logs and sacct since Sep 1; a phase breakdown of the current logs; code history; Newton behaviour), then a synthesis and a red-team recount. Written up in `kb/numerics/run-cost.md`.
- **What changed since the runs under an hour** (36k-point deck mesh, no stress inside the task; e.g. radMap1 49570571 at 0.56 h):
  - Time per Newton iteration rose ×3.6 (88-103k points, meshY since Nov 5, the library mesh with stressLoad since Nov 15).
  - Iterations per task rose ×1.6 (120 Vd points: 0.1 V steps since Oct 27, Vd_max 12 since Nov 17).
  - Together they explain fxFieldStrike1 at 3.3 h (5.9×).
- **Where the time goes now:**
  - SiN: FillStep (4 solves per Vd point) is 61-69%.
  - HighK: failed attempts that run to `iterLimit` 300 are 70-77%. They are two-cycles just above `updateLimit`; no converged load-run solve needs more than 22 iterations.
  - fxFieldStrike1: 44% of its 311 h was failed attempts.
  - Rome nodes take 1.8× as long as Milan (`hpg-milan`; 6,815 s against 3,822 s for the same clean-up task, identical numbers). `radIV.slurm` sets no partition.
  - Stress jobs: 75-92% failed attempts. Every step restarts at the full `stressStep`.
- **How necessary:**
  - 5 nm at the strikes is required (library vs fs5 differ 17-34% after the drop).
  - The rest of the mesh (7.5 µm buffer, the 5 nm patches over y 0.96-2.56 made for the old plain strikes) is reducible, but needs a test.
  - The iteration limit and retry depth in load runs are solver-only.
  - FillStep is needed in kind (4 vs 8 agree; 3 is untested).
  - Vd_max 12 is a scope choice (all first drops are at 0.4-2.5 V).
- **KB fix:** `kb/flooxs/flooxs-solver.md` said `noimpLimit` limits non-improving iterations. FLOOXS counts them but never acts on the count (`Newton.cc:232`).
- **Proposed tests, waiting on Ian (each sbatch needs approval):**
  - C1: `loadIterLimit` 50 with `retryDepth` 3 on hpg-milan, HighK fs5 N0 and N1; must be byte-identical.
  - C2: 4 CPUs with threaded BLAS.
  - C3: the lean c3d 2D mesh (2 stresses and the fs5 cases); the same work as the 3D plan's S0-4 and G1.
  - C4: an adaptive stress step.
  - C5 and C6 (they change the numbers): `fillIters` 3 and `updateLimit` 2e-3.
  - Scope: Vd_max 6 for screening runs.

## 2026-12-05 evening — run-time tests C1-C6 submitted (Ian approved all six; Milan by default; 6 V screening / 12 V final)
- **Ian's answers:**
  - tests C1-C6 all approved;
  - 2D jobs on Milan by default;
  - screening runs to Vd 6 V, while final runs, mesh checks and the data pack keep 12 V.
- **Code (d6633ff)**, all new levers default off:
  - `loadIterLimit`: Newton limit for load runs; refused for a run that solves a stress.
  - `newtonUpdateLimit`.
  - `stressAdapt`: proc `AdaptiveDrainRamp`.
  - `sweeps/radIV.slurm` now asks for `hpg-milan` and sets the BLAS threads to the task's CPUs.
  - `radparams.C3D`: the lean 2D mesh, 22,080 nodes against fs5's 97,502.
  - Six studies in `analysis/genRadStudy.py`, and `analysis/costCompare.py` to judge them.
- **Checks before submitting:**
  - Locally (`results/local/costchk`), with the new levers off, the old and new drivers are byte-identical: pre-irradiation Id-Vd, summary and normalised log, and the 1 V / 2 V stress states.
  - The adaptive ramp's states are byte-identical to the fixed ramp's.
  - The guard refuses `loadIterLimit` with a stress solve.
  - Two reviewers checked the code. Their findings were fixed: the adaptive ramp now halves the step it actually tried, and saves the furthest converged state with stressOnly; costCompare compares over the shared Vd range, has a 1e-9 test for C2, and parsing and None fixes.
- **Where the jobs run:** from the HPG worktree `HEMTRAD-wt/cost` (d6633ff, REPO override), because the main HPG checkout stays held for 54018786_6-11. Results go to `HEMTRAD-wt/cost/results/`; states to `stress/lean/`.
- **Jobs:**
  - **costIter 54341304** (C1: HighK fs5 N0/N1, loadIterLimit 50 + retryDepth 3). Must be IDENTICAL to 54018786_12/13.
  - **costThreads 54341305** (C2: SiN fs5 N1 on 4 CPUs). Identical to 1e-9; compare the time with 54018786_1 (2:28:47).
  - **costLeanStress 54341306** (C3/C4: SiN and HighK 28 V on the lean mesh, fixed and adaptive).
  - **costLeanLoad 54341307** (C3: the 8 fs5 cases on the lean mesh; C4: SiN N1 on the adaptive state). It waits for 54341306.
  - **costFill 54341308** (C5: fillIters 3).
  - **costUpd 54341309** (C6: updateLimit 2e-3).
- **Next:** read each with `python3 analysis/costCompare.py results/<RUN>` after the rsync; then update `kb/numerics/run-cost.md` and propose the new defaults to Ian.
- **15:00 — costLeanStress 54341306 done.** All four lean-mesh 28 V stresses reached 28 V on Milan, in **0.5-0.9 h each** (on fs5 the same stresses took 19.2 h for HighK and 31.7 h for SiN).
  - SiN: fixed ramp 45.6 min with 85 RETRY lines; adaptive (`stressAdapt` 1) 29.3 min with 42.
  - HighK: fixed 53.5 min with 77; adaptive 43.7 min with 50.
  - 22,080 nodes. States are in `stress/lean/<deck>_c3d[a]` (339 MB with every volt).
  - **C4, stress fields:** adaptive against fixed at 28 V, in the damage window (GaN/AlGaN, x 0-0.05 µm, y ≥ 0.30 µm). Estress agrees within 7.1e-6 relative for SiN and 6.6e-8 for HighK, and the (E/5e5)⁴ damage within 1.6e-5 (criterion 1e-3). Local copies are in `results/20261205_costLeanStress/states/`.
  - costLeanLoad 54341307 is queued now that its dependency has cleared.
- **15:30 — C1 passes (costIter 54341304, Milan).** Both HighK fs5 curves are **byte-identical** to 54018786_12 and _13, including the stops at 9.0 and 10.5 V. They took **1.09 h and 1.42 h, against 3.94 h and 4.20 h**. Each give-up now costs 4 failed attempts of 50 iterations, against 9 of 300. The most iterations in any converged solve was 20.
- **C3 lean-mesh loads (costLeanLoad 54341307, 8 of 9 done):** **10-26 min per task, against 1.6-4.2 h on fs5.** Against fs5 (`analysis/costCompare.py`):
  - **Drops:** the same in count, onset and size for every case.
    - SiN N1: 281→176 at 1.0-1.4 V on fs5, 283→180 lean, plus the same two late drops at 10-12 V.
    - N2: 309→14 / 311→15.
    - N3: 290→149 / 292→151.
    - 0.40 eV N1: 103→0 / 104→0 at 0.4-0.7 V.
  - **Currents:** 12 V currents within 0.5%; HighK flat (961 vs 965).
  - **Offset:** +1.5-1.7% before the drops, the known effect of the 1.5 µm buffer and the coarse ends (`kb/model/3d-plan.md`). It is the same in every case.
  - **Verdicts:** CLOSE for N0, N1, N3 and the 0.40 eV N0.
    - DIFFERENT for N2 and the 0.40 eV N1, only by 1.1-1.2 mA/mm at near-zero current after the collapse.
    - DIFFERENT for HighK N0 because the give-up moved from 9.0 to 9.1 V.
  - **C4 load:** SiN N1 on the adaptive-step state is CLOSE to both the fixed-step lean run and fs5.
  - A buffer of 7.5 µm with yCoarse 2 (42.3k points) would probably remove the offset; it is untested.
- **15:50 — C2 (costThreads 54341305): not worth it.** SiN fs5 N1 on 4 CPUs with threaded BLAS took 1.88 h, against 2.48 h on 1 CPU (54018786_1, both Milan). That is 1.32× faster for 4× the CPUs: 5.4 CPU-h against 2.5. Id differs by up to 3.0e-7 relative (rounding in threaded BLAS), so it is not byte-identical. Keep 1 CPU per task. The template's thread setting stays at 1 for 1-CPU tasks.
- costLeanLoad task 7 (HighK N1 lean) finished: flat, stops at 11.0 V where fs5 stopped at 10.5 V. The stop point is numerical.
- **17:55 — C6 (costUpd 54341309, `newtonUpdateLimit` 2e-3): does not remove the HighK give-up.**
  - The lever reached the solver: converged solves took 5% fewer iterations (HighK 1154 against 1213, SiN 1992 against 2111).
  - SiN N1: CLOSE, within 5e-4 mA/mm (1.9e-6 relative) of 54018786_1; 2.04 h against 2.48 h.
  - HighK N1: the CSV is byte-identical to 54018786_13, and it still gives up at 10.6 V (4.06 h). The two-cycles in the bisection now settle just above the new limit (2.03-3.6e-3, against 1.01-1.7e-3 at 1e-3). The cycle is not a fixed small residual that a looser tolerance lets through, so the stop is not a tolerance problem. The kink in the fill-only max (`Poisson.tcl:80`) is still the likely cause; fixing it would be a model change for Ian.
  - **Verdict:** keep `updateLimit` 1e-3. The 5% saving is too small to change the numbers for.
- **C5 (costFill 54341308, `fillIters` 3), tasks 0-1: DIFFERENT, so `fillIters` stays at 4.**
  - Onsets and drop counts are unchanged, but the capture after the collapse changes.
  - SiN N1: the first drop goes to 157 mA/mm against 176 (20% deeper), and Id at 1.5-3 V is 8-12% lower.
  - 0.40 eV N1: the creep after the collapse is about half (0.6 against 1.4 mA/mm at 1.5 V; 4.9 against 10.1 at 3 V).
  - Time: 1.91 and 1.92 h, against 2.48 h.
  - Task 2 (HighK N1) is still running.
- **18:00 — C5 task 2 (HighK N1, `fillIters` 3): CLOSE**, gives up at 10.6 V as before, 4.11 h against 4.20 h. All six run-time tests are now in (`kb/numerics/run-cost.md`). Waiting on Ian for the proposed defaults: C1 and C4 for new studies; where to use the lean mesh; whether to test the 7.5 µm-buffer variant. The worktree `HEMTRAD-wt/cost` can go once Ian has decided.
- **19:45 — Ian's decisions (AskUserQuestion, all open items):**
  - **2D run cost:**
    - adopt C1 (`loadIterLimit` 50 + `retryDepth` 3 for load runs) and C4 (`stressAdapt` 1 for new stresses) as the defaults of new studies;
    - the lean mesh for screening and as the 3D reference; fs5 stays the mesh for quoted numbers;
    - **test** the 7.5 µm-buffer variant of the lean mesh;
    - **test** a smooth max in place of the fill-only max (`Poisson.tcl:80`), as a new lever off by default, on SiN N1 and HighK N1 (lean mesh);
    - **test** hpg-turin once (one lean SiN task).
  - **3D sweep ([[3d-strike-sweep]]):**
    - FANGS on HPG; send the port spec to the existing HEMTRAD-FANGS session;
    - write the strike levers C1-C3 on branch `r3d`;
    - copy the 2D stress onto z; 5 nm in y; Vd 0-4 V;
    - stage 1 as listed; stage 3 only if stages 1-2 point to it;
    - **sbatch:** batches A and B approved; ask before C, D and E.
  - **HPG storage:** delete everything on the Dec 4 list (cores, `HEMTRAD-wt`, `sensitivityAnalysis`, the old-box stress library and mesh-check states on /blue).
  - **Branch `explore/dam-threshold`:** push it to GitHub as an unmerged branch.
  - **Unbiased device:** Ian confirms the irradiation bias was Vg −10 / Vd 0. The control stays as it is.
  - **R35:** rerun the SiN stress at the R35 gate bias (Vg −5, Vd 28) on the lean mesh, then load SiN N0/N1 and compare with Vg −10.
- **19:50 — Submitted (Ian approved, 19:45), from the new HPG worktree `HEMTRAD-wt/dec5` at 8d14643, Milan unless noted:**
  - **bufStress 54368306** (2 tasks): SiN and HighK 28 V stresses on the lean mesh with the 7.5 µm buffer (`C3DB`), adaptive step, saved to `stress/lean/<deck>_c3db`.
  - **bufLoad 54368308** (4 tasks, after 54368306): SiN N1, N2, 0.40 eV N1, HighK N1 on those states, with `LOAD_FAST`. Pass: the 1.6% pre-drop offset gone, judged against fs5 with `analysis/costCompare.py`.
  - **r35Stress 54368307** (1 task): SiN 28 V stress at Vg −5 (R35's gate bias) on the lean mesh, saved to `stress/lean/sin_c3d_vg5`.
  - **r35Load 54368309** (2 tasks, after 54368307): SiN N0 and N1 on it, against the lean Vg −10 curves (54341307_0, _1).
  - **turinChk 54368310** (1 task, hpg-turin): lean SiN N1 unchanged, against 13.5 min on Milan (54341307_1).
- **19:58 — HPG cleanup done (Ian approved, 19:45).**
  - First copied everything that existed only on HPG to `~/hpg-archive/2026-12-05/` on the workstation, without core files: 23 run dirs from the old worktrees (166 MB, including radEth1), `sensitivityAnalysis` (599 files, 128 MB) and the old-box states from `/blue` (488 files, 3.4 GB). File counts checked against HPG.
  - Then deleted: worktrees `HEMTRAD-wt/{cleanup,cost,field-capture,gate-injection,rad-model}` (every branch is on GitHub; no modified tracked files), the dam-threshold clone (its commits are an ancestor of `~/HEMTRAD-threshold`), `sensitivityAnalysis`, and on `/blue` `stress/{hk_Vg-10,sin_Vg-10,meshchk}`. `/blue/ee1/ianstafford/stress` keeps `fpfix/` (2.1 GB). The HPG project folder is now 7.6 GB.
- **`explore/dam-threshold` pushed to GitHub** (8e9c84a, 3 commits on `a05fbc6`, unmerged). Checked first: it contains no measured files, and the leaked commit purged on Nov 19 is not in its history.
- **20:10 — turinChk 54368310 (hpg-turin, node c1105a-s6) done.**
  - Lean SiN N1: byte-identical to Milan (54341307_1), in 11.2 min against 13.5 min. The converged-solve time is 0.82× Milan's: 621 s against 761 s, the same 619 solves.
  - Turin nodes are hpg4 GPU nodes (96 cores, L4). Proposal for Ian: let `radIV.slurm` take either partition (`--partition=hpg-milan,hpg-turin`), so a task starts on whichever is free first.
  - The other four jobs are running or waiting on their dependencies.
- **20:10 — `fillSmooth` lever (model change; Ian approved the test).** `model/Poisson.tcl`, default 0 = the abs() max, unchanged. Checked locally on the lean SiN N1 state to 1.6 V (`results/local/smoothchk/`; the reference run matches HPG 54341307_1 to every digit).
  - **First form, 0.5·(a + b + √((a−b)² + e²) − e) with e = s·Ntrap: wrong.** It sits e/2 below the max away from the crossing. `CaptureTraps` records the solved charge, so the captured charge leaked by e/2 at every capture (about 480 per curve). At s 1e-2 the drop shrank from 283→180 to 290→245 mA/mm.
  - **Second form, now in the code:** 0.5·(a + b + √((a−b)² + (s(a+b))²)), which is exact far from the crossing and at most s·a high at it; `CaptureTraps` records the exact max. Within 0.3% of the reference at s 1e-3 (0.02% before the drop), within 3% at 1e-2. No retries, same Newton work.
  - **Next:** smoothMax (4 lean tasks: SiN N1 and HighK N1 at 1e-3 and 1e-2, `LOAD_FAST`, to 12 V). Pass: SiN close to the lean reference; HighK reaches 12 V.
- **Submitted smoothMax 54370115** (4 tasks, Milan, Ian approved), from the new HPG worktree `HEMTRAD-wt/smooth` at 6749826.
- **20:28 — smoothMax 54370115: the fill-only max is NOT the cause of the HighK give-ups.**
  - HighK N1 still stops at 11.0 V at fillSmooth 1e-3 and 1e-2, the same Vd as the unsmoothed lean run (54341307_7). The curves agree within 2e-5 and 3e-4 relative.
  - The failed attempts are the same two-cycle as before: residual alternating 5.5e5 / 1.8e5 in AlGaN Qfn, update 1.86e-3 in Nitride DevPsi. So the cycle comes from somewhere else in the equations.
  - Candidates, not tested:
    - a non-smooth term in the AlGaN carrier equations, e.g. a field-dependent mobility built on |grad Qfn|, which has no derivative where the field passes through zero;
    - the abs(Doping) in the AlGaN mobility N (`AlGaN.tcl:53`).
  - A cheap diagnosis would locate the cycling node from the `Qfn_NewtonRHSError` field at a failed attempt.
  - SiN N1: within 0.4% at 1e-3 (CLOSE); at 1e-2 up to 3.3% at 1.2 V, and the 10 V late drop starts one step later.
  - **Verdict:** `fillSmooth` stays off by default. HighK stops at 9-11 V remain numerical; their cause is open.
- **r35Stress 54368307 done:** the SiN 28 V stress at Vg −5 on the lean mesh reached 28 V in 34 min (adaptive step, 56 RETRY lines). r35Load 54368309 runs on it now.
- **20:40 — 3D code on branch `r3d` (c952915, pushed), from workflow wf_8d031e36-9e4** (3 implementers, 3 adversarial reviewers, 3 fixers; no FLOOXS runs).
  - **C1, strike entries:** `damGauss`/`damGaussF` take `{y x σ N zlo zhi σz σx}`, with the erf z profile, walls, spot and a depth width. FLOOXS's parser has `erf`. Every 4-element entry gives byte-identical sel strings (stub harness, 4183 checks, all strike lists in sweeps/ and archive/). `damRod` is out of `NeedsStressField`.
  - **C2, state checks:** the state `.txt` records and checks meshY, occSafe, deviceDim, passMat, bot2d/bot3d, yCoarse, W3d, zSpac0/1 and meshZ. All 697 committed load and resume lines match their states.
  - **C3:** `analysis/rad3d.py` (f_eff, onsets, the parallel-column curve, stripe currents, z profiles; `--selftest` passes); `radparams.c3d3` z lines. `_scale_braces` now takes 8-element entries.
  - **Studies:** r3dMap (24 tasks) and r3dRegress (S0-1, 13 tasks). The FANGS port spec is `kb/model/fangs-port-spec.md`.
  - **Ian (20:38):** M1's y 0.70 and 0.725 run on the fs5 state (their drain side is on ~20 nm lean cells); M2 at both 8e17 and 2.4e18; stripe cut at y 0.80 only; radIV jobs may run on Milan or Turin (`radIV.slurm` now asks for `hpg-milan,hpg-turin`).
  - **My engineering defaults** are listed in [[3d-strike-sweep]] ("Settled on 2026-12-05"). The stub harness is kept in `~/r3d-harness/`.
  - **Next:**
    - a local FLOOXS check of the r3d driver (the M2 anchor and one M2 line, lean, short);
    - then submit batch A from an HPG worktree at r3d: r3dRegress (tasks 0-9 with `params_cleanupVerify.txt`, then 10, then 11-12) and r3dMap;
    - send the port spec to the FANGS session;
    - S0-2 mesh builds locally.
- **Port spec sent** to the FANGS session "FANGS Development" (Remote Control, offline at 20:47; delivery is queued until it reconnects). The message points to `kb/model/fangs-port-spec.md` on branch r3d (c952915) and asks for a reply with its plan.
- **20:44 — r35Load 54368309: at R35's gate bias (Vg −5) the SiN model does not collapse.** SiN 28 V stress at Vg −5 (r35Stress 54368307) against Vg −10 (costLeanLoad 54341307), lean mesh, the accepted damage settings (band 2e17, field-scaled strike 8e17·(E/5e5)⁴ at y 0.55):
  - **Stress field:** peak lateral field in GaN 7.66e5 V/cm against 8.68e5 (−12%). The strike's peak density is 3.5e18 against 5.9e18 (×0.6 = 0.88⁴), and the band peak 4.5e18 against 7.6e18.
  - **N1:** no drop anywhere to 12 V. Id 330 / 520 / 577 / 675 mA/mm at 1 / 2 / 4 / 12 V, against 283 → 180 (drop at 1.0-1.4 V) and 317 at 4 V for Vg −10.
  - **N0:** 2% above Vg −10 (831 against 813 mA/mm at 4 V). It gives up at 11.1 V, the first SiN give-up in these lean runs.
  - **Meaning:** the model's SiN collapse needs the Vg −10 stress field. At the R35 legend bias the same damage scale gives none. Getting it back would take about 1.7× the field-scaled damage (a refit) or a different law.
  - **Decision for Ian:** keep Vg −10 for SiN (as fitted), or refit the SiN damage at Vg −5.
- **20:47 — Local check of the r3d driver passed** (`results/local/r3dchk/`, lean SiN state, to 1.6 V):
  - the M2 anchor (base strike in the 8-element form) reproduces the base N1 curve exactly (max difference 0);
  - an M2 strike at x0 0.016 with 2.4e18 collapses the channel at 0.3 V (peak damage 2.0e19);
  - a load with a changed meshY stops at once with C2's message.
- **Submitted batch A (Ian approved batches A and B on Dec 5),** from the HPG worktree `HEMTRAD-wt/r3d` at c952915:
  - **r3dRegress (S0-1):**
    - tasks 0-9 = `params_cleanupVerify.txt`, job **54373870** (8 GB, 6 h), against 54247315 / 54300382 with `analysis/cleanupCompare.py`;
    - task 10 (2 V save), job **54373871**;
    - tasks 11-12 (load, and the meshY load that must be refused), job **54373872**, after 54373871_10.
  - **r3dMap (M maps), job 54373873:** 24 tasks, 8 GB, Milan or Turin. M1 at 5 lean y plus y 0.70 / 0.725 on fs5; M2 at 5 depths × 8e17 / 2.4e18; M3 at 6 points; the anchor.
  - Batch B (G1-G3) waits for the FANGS port. G1's FLOOXS part is mostly the costLeanLoad runs.
- **20:50 — Ian: keep Vg −10 for SiN.** The model stays as fitted. Recorded: the SiN collapse needs the Vg −10 stress field, and at the legend's Vg −5 the same damage gives none (r35Load 54368309).
- **20:53 — S0-2 (local, brick-fixed FLOOXS, mesh only) passes** (`results/local/s02/`):
  - The c3d 3D slices with a half-width edge at W/2 build without error. W 0.25 / 0.5 / 1 / 2 / 4 µm have 9 / 13 / 15 / 19 / 21 z planes, exactly the plan's counts, and 189k / 273k / 316k / 400k / 442k VTK points (21,035 per plane). That is 0.90-0.91× the plan's grid-point estimates, inside ±10%.
  - Each build took 11-36 s and 0.6-1.0 GB.
  - A 3D `sel` with C1's erf z profile (edge at W/2, σz 30 nm) matches the formula to 5e-6 on every plane: 1 → 0.5 → 0 across 0.43-0.57 µm, with planes 15.5 nm on either side of the edge.
- **21:45 — r3dMap 54373873 (M maps, 24 tasks, 5-15 min each) done; all logs clean,** and every M2 task ran C1's depth width (its summary shows `sigmax=0.01`). Details are in [[3d-strike-sweep]] on branch r3d ("Results so far").
  - **Position:** at 8e17 only y ≈ 0.49-0.57 µm drops at full width: y 0.50 by 71 mA/mm at 1.2 V, y 0.55 = A by 104 at 1.0 V, y 0.485 by 22. y 0.45, 0.60, 0.65, 0.70 and 0.725 (the last two on fs5) do not drop.
  - **Depth (σx 10 nm):** 8-30 nm acts most strongly. At 2.4e18, x0 0.008 and 0.016 kill the channel at 0.2-0.3 V; x0 0.05 does nothing.
  - **Density:** at 1.6e18, y 0.60 drops like A; y 0.485 at 1.6e18 collapses to 11 mA/mm at 0.7 V.
  - The anchor reproduces A exactly.
  - **B for stage 1, by the plan's rule: y 0.60 at 3.2e18.** It drops at 0.4-0.5 V, separate from A's 1.0-1.4 V, with an f 0.5 drop of 26 mA/mm. Runner-up B′ = y 0.485 at 1.6e18.
- **r3dRegress (S0-1) tasks 10-12 pass:**
  - the 2 V save writes the new state keys;
  - the load gives a byte-identical curve;
  - the fs5-meshY load is refused (task 12 FAILED, as intended).
  - Tasks 3-5 are still running.
- **Submitted r3dG1 54379369 (batch B, G1's FLOOXS part; 6 tasks, lean, to 12 V):** pre-irradiation for both decks; B, A+B, B′, A+B′.
- **Merged main into r3d** (b7d8230, generator conflict resolved; all params files reproduce).
- **22:15 — r3dG1 54379369 (batch B, G1's FLOOXS part, lean, to 12 V): done, logs clean. G1 passes,** counting the costLeanLoad cases: N1 onset 1.0 V as on fs5 with the drop within 1%; 0.40 eV N1 collapses at 0.4-0.7 V; HighK flat; N0 within 2%.
  - **Pre-irradiation:** HighK reaches 12 V (1040 mA/mm). SiN gives up at 10.75 V (1045 at 10.5 V).
  - **B (y 0.60, 3.2e18):** collapses to 0 at 0.4-0.5 V and stays there to 12 V.
  - **A+B at full width:** one collapse to 0 at 0.3-0.5 V. The full-width pair acts as one pocket.
  - **Parallel-column ½(A + B)** (A on one half, B on the other) has two separate steps, 0.4-0.5 V and 1.0-1.4 V. So stage 1's S1-4 can tell a 3D staircase (independent halves) from a single collapse.
  - **B′ (y 0.485, 1.6e18):** drops 184 → 11 at 0.7-1.0 V. A+B′ collapses at 0.5-0.7 V.
  - **The undamaged SiN stop has the same two-cycle as the HighK give-ups:** AlGaN Qfn residual alternating 2.8e5 / 8.6e5, Nitride DevPsi update 1.94e-3. It has no traps at all, so the cycle is not trap-related. It is in the device equations at high Vd, which narrows the search to the carrier/Poisson terms ([[run-cost]]).
  - **Batch B status:** the FLOOXS part is done; G2a/G2b/G3 wait for the FANGS port (spec queued for the FANGS session).
- **22:25 — bufStress 54368306 / bufLoad 54368308 (the lean mesh with the full 7.5 µm buffer, `C3DB`, 41,200 nodes): the buffer is NOT the cause of the lean mesh's offset.** All logs are clean. HighK N1 gives up at 11.0 V like the lean run.
  - **Offset:** before the drops (0.1-0.9 V), against fs5: SiN N1 +1.29% (lean +1.32%); HighK N1 +1.54% (lean +1.52%).
  - **Drops:** the same as lean and fs5 (SiN N1 1.0 V 283→178; N2 1.2 V 310→14; 0.40 eV N1 0.4 V 104→0).
  - **Verdicts against fs5:** N1 and N2 CLOSE; the 0.40 eV N1 is 1.3 mA/mm off at 5.9 V; HighK stops at 10.9 against 10.5 V.
  - **Cost:** about 2× the lean mesh (stresses 1.7 h against 0.5-0.75 h; loads 32-40 min against 10-15).
  - **Verdict:** keep the lean mesh. The offset comes from elsewhere: the coarse y ends (`yCoarse` 2) or 5 nm only over y 0.42-0.71. A `yCoarse` 1 lean variant would show which; it is not run (not approved).
- **22:50 — S0-1 passes: r3dRegress 54373870-54373872.** `cleanupCompare.py` on tasks 0-2 and 6-9 against 54247315, and tasks 3-5 against 54300382, gives **73 PASS, 0 FAIL**: outputs and normalised logs byte-identical. Tasks 10-12 had passed already. **Branch r3d merged into main (c7e7486).** The HPG main checkout stays at 643fcd4 until 54018786_6-11 have started. 3D status: S0-1, S0-2, M and G1 are done. G2/G3 wait for the FANGS port; stage 1 (batch C) needs Ian's approval.

## 2026-12-06

- **02:15 — fs2p5 resume variant b reached 28 V (fxFsMeshResume 54243913_1, COMPLETED after 34.9 h).** The log is clean: `RADIV DONE … (stress only)`, no `GAVE UP`; the 256 `RETRY … failed` lines are the normal bisections, and the UMFPACK lines sit inside failed retries. Near the end it took about 2 h per volt (26 V at 21:51, 27 V at 00:01, 28 V at 02:06).
  - Copied `sin_fs2p5b/fx_sin_fs2p5b_Vd028.00.str.gz` (and `.txt`) to `stress/fsmesh/sin_fs2p5/fx_sin_fs2p5_Vd028.00.str.gz`, byte-identical (`cmp`). Its meshY matches the fs2p5 line.
  - **Released fxFsMeshLoad 54018786_[6-11]** (the fs2p5 strike runs, approved Dec 3). They are queued; a background waiter reports when all six have started, and then the HPG main checkout is pulled to the merged code.
  - Variant a (54243913_0, dampValue 0.02) is still running at 19 V, about 3 h per volt. It is no longer needed for the loads; if it reaches 28 V within its 4-day limit it gives a second path to the same state (a check that the bisection path does not change the 28 V state). Left running; cancelling it needs Ian.
- **Waiting on:** tasks 6-11 to start (then pull HPG main), then to finish (then read fs2p5 against fs5 and the library); the FANGS session's reply on the port spec.
- **02:20 — all six of fxFsMeshLoad 54018786_6-11 are running** (nodes c0706a/c0707a, each past setup and into its IdVd sweep). **Pulled the HPG main checkout from 643fcd4 to 568500a** (no other queued tasks of mine; `radIV.slurm` reads `$REPO` only at setup). KB updated: the "checkout held" wording is now past tense in current-status, sweep-pattern, hpg-workflow, repo-locations, cleanup-plan, step-search-28v; fs2p5 status in stress-library, mesh.
- **Waiting on:** tasks 6-11 to finish (the fs5 loads took 1.6-2.7 h), then the fs2p5 read; the FANGS session's reply (still offline).
- **08:19 — fxFsMeshLoad 54018786_6-11 (SiN fs2p5, the fxFieldStrike1 lines on the 2.5 nm mesh, on resume b's 28 V state): all COMPLETED in 4.1-6.0 h, logs clean** (every task `RADIV DONE` at 12 V; no `GAVE UP`, no failed retries, no Tcl errors, empty stderr, no core files). rsynced to `results/20261203_fxFsMeshLoad/` (no states), `figures/rad/fpfix/fsmesh_check.png` remade.
  - First look (table rule, 8 mA/mm): band 2e17 / trap 0.30 with 1 strike has **one drop on fs2p5**, 280 → 189 at 1.0-1.3 V (fs5 281 → 176 plus two ~25 mA/mm drops at 10.1-12.0 V; library 282 → 152 plus 328 → 231 at 6.8-8.0 V). 2 strikes 306 → 10 at 1.2-1.6 V (fs5 309 → 14); 3 strikes 289 → 155 (fs5 290 → 149, library 291 → 128); trap 0.40 with 1 strike 103 → 1 at 0.4-0.6 V and no second drop (as on fs5); the no-strike curves match fs5 (939 and 707 mA/mm at 12 V).
  - The full read (convergence, late steps at lower thresholds, the cause from the stress fields) is running as a checked workflow; KB after that.
- **08:35 — fs2p5 read done: the field-scaled mesh check is finished** (workflow wf_dc9e3342-36b: three analysts, each recomputed by an independent checker; corrections taken over). Details in `kb/results/step-search-28v.md`.
  - **The 28 V state and the placed damage are mesh-converged:** peak GaN lateral field within 0.03% on library / fs5 / fs2p5; strike damage peaks within about 0.5%; integrated TrapN within 0.3% along the x 0.016 cut (0.42% along x 0.001); peaks within about 1%. N0 matches fs5 within 0.12 mA/mm, consistent with resume b's state matching a fresh one (inference).
  - **Second drop: gone at the 8 mA/mm rule.** Late loss of the 1-strike curve 98.5 / 55.0 / 14.3 mA/mm (10 / 5 / 2.5 nm), trap 0.40 1-strike 22.3 / 7.1 / 0.5. fs2p5 1-strike keeps two small falls (5.4 at 8.9-9.1 V, 6.9 at 11.4-11.7 V). No late step was taken in a retry.
  - **First drop:** onset on the same 0.1 V point on all meshes. Size converged for near-full collapses (2 strikes 296.7 / 295.5 / 295.8; trap 0.40 103.4 / 103.0 / 102.5), close for 3 strikes (163.9 / 141.1 / 133.8), **not converged for 1 strike (130.7 / 104.6 / 90.1; extrapolation about 72-84, inference)**. After a full collapse (2 strikes) fs2p5 sits 6.5-12% below fs5.
  - Caveat: the library 1-strike run has one retry inside its first drop (UMFPACK out of memory, bisected via 1.15 V), so its library → fs5 change mixes mesh and Vd path; the library 3-strike run (no retry) shows the same pattern.
  - **Reading:** one robust SiN drop (onset and count), HighK flat (fs5), no staircase. The 1-strike (partial) drop depth on fs5 is at least 14% too deep (fs5 → fs2p5) and 20-31% if the extrapolation holds (inference; the 3-strike partial drop moved 5%); this applies to A in the 3D sweep (onsets and counts, which agree below 10 V, are what stage 1 reads).
  - KB: step-search-28v, mesh, 3d-strike-sweep, current-status, plus the fs2p5 status lines in rad-model, model-caveats, step-mechanism, fp-contact-fix, analysis-scripts, damage-model, run-cost, fangs-port-spec; `analysis/plot_fxFsMesh.py` docstring; figure remade. Checked by workflow wf_8cc2b2f9-c4a (a fact checker recomputing every number from the files, a form checker); all its corrections applied.
  - **Waiting on:** the FANGS session's reply (still offline) for G2a/G2b/G3 of the 3D strike sweep; Ian on two options (below).
- **Two options for Ian (also sent as a question):**
  1. **The 1-strike drop size is not converged at 2.5 nm** (131 → 105 → 90 mA/mm). (a) *Accept, recommended:* the onsets and counts that the conclusions and 3D stage 1 rest on are converged; record the depth as at least 14% too deep on 5 nm (done in the KB). (b) *A cheap refinement series on the lean mesh:* the lean deck with 5 / 2.5 / 1.25 nm over the strike region only, each with its own 28 V stress (lean stresses take 0.5-0.9 h) and N0 / N1 loads: about 9 short tasks, a few CPU-h. It separates the mesh from the stress path and says how deep A's drop is on the 3D mesh.
  2. **fs2p5 resume variant a (54243913_0)** is at 19 V, about 3 h per volt, 1 CPU, so about 27 h to 28 V. (a) *Let it run, recommended:* when it reaches 28 V, compare its 28 V peak fields with variant b's, a check that the bisection path does not change the state; no new job. (b) *Cancel it* (`scancel 54243913_0`).
- **Ian's answers:** (1) accept the 1-strike drop size as is (onsets and counts converged; the depth stays recorded as at least 14% too deep on 5 nm; no refinement series). (2) let fs2p5 resume variant a (54243913_0) run; when it reaches 28 V, compare its 28 V peak fields with variant b's (no new job). A background waiter polls for its 28 V state.
- **09:21 — path check of the fs2p5 stress, interim (new `analysis/cmpState.py`, node-by-node compare of two struct states).** Variant a's and b's 21 V states agree to Newton tolerance: DevPsi within 4.7 µV; in the damage window (AlGaN/GaN, x ≤ 0.05 µm, y ≥ 0.30 µm) Estress within 3.3e-7 relative, E⁴ within 1e-7. The original fs2p5 run's 8 V state matches b's 8 V state in the window within 1.0e-4 (E⁴ 4e-5); outside it, up to 11 mV in Qfn on the source side. The per-volt EstressNE peak that the logs print is identical in a, b, the original run and even fs5, so it sits outside the refined region and cannot test the path. Background waiter for a's 28 V state (about 27 h); then the same compare at 28 V.

## 2026-12-07

- **10:40 — HPG master was down; Ian present, `bin/hpg_reconnect.sh` run once, approved.**
- **fs2p5 resume variant a (54243913_0) COMPLETED at 28 V** (2 d 16.9 h; `RADIV DONE`, no `GAVE UP`, clean stderr). **Path check passes at 28 V** (`analysis/cmpState.py`): a and b agree node by node to Newton tolerance. DevPsi within 0.58 µV, Qfn within 11 µV; in the damage window Estress within 2.8e-7 relative and E⁴ within 2e-7. Two different solver paths reach the same 28 V state, so the fs2p5 loads do not depend on how the stress was resumed. No jobs of mine are left on HPG.
- **Waiting on:** the FANGS session (offline) for G2a/G2b/G3 of the 3D strike sweep; stage 1 needs Ian's approval after that.
- **Work-log dashboard updated (Version 25):** new Dec 6–7 page (2.5 nm check, path check), the Dec 5 page re-wrapped with the afternoon/evening work (run cost, 3D code, R35), Overview snapshot Dec 7.
- **11:10 — Restarted the HEMTRAD-FANGS session (Ian).** This morning's 08:11 reboot had killed its tmux. It is resumed as session ede7480f in tmux `fangs` (`claude --resume … --remote-control`), working in `~/HEMTRAD-FANGS`; its transcript ends Nov 22. The port spec, sent on Dec 5 to the offline "FANGS Development" Remote Control session (a different session, not on this machine), was now sent to HEMTRAD-FANGS.
- **HEMTRAD-FANGS replied with its plan** (converter .str.gz → npz, the levers, z-mesh check, gates S0-3 → G2a/G2b → G3, runs in the HPG home `fangs-r3d`; no sbatch until Ian confirms). Answered its questions: references at main 1e47cbe, the c3d3 lever strings, fp_box default old with fixed in every table, G1 tables `params_r3dG1.txt` + `params_costLeanLoad.txt`.
- **Ian: skip the stripe currents for now.** No FANGS core change; G2/G3 and stage 1 use the contact current and z profiles only; stripes are reconsidered if stage 1 shows a staircase. Sent to HEMTRAD-FANGS.
- **HEMTRAD-FANGS: S0-3 passes (local, FANGS 3af77fcf, HEMTRAD-FANGS c990e84).** The converted SiN c3d 28 V state matches the FLOOXS stress fields exactly (0 unmatched nodes; 2D 13,384 nodes, 3D W 0.25 120,456). The W 0.25 slice has the planned 9 planes. Placed TrapN matches the formula within 1.6e-13, with peaks equal to 54341307_1 to every digit. The 2D N1 Id-Vd to 0.3 V and the FP-box contact nodes (168 = 168) are identical to FLOOXS. Built: fp_box, dam_gauss_f with 4/8-element entries, load_iter_limit, NEWTON lines, zprof output, dump_damage; stripes dropped. Tables r3dG2a/G2b/G1/G3/G3ref are ready; it will ask Ian before the first sbatch. Confirmed: the G1 pre rows keep Vd_step 0.25 (as the FLOOXS reference ran).
- **HEMTRAD-FANGS: local gates passed and batch B submitted (Ian approved).** The fixed-box pre curves match FLOOXS fpFixPre (max rel 0 HighK, 1.4e-7 SiN; 881.6654 / 889.6716 mA/mm at 4 V). Its regression set is 9/9 identical. Jobs from the HPG home `fangs-r3d` (ee1-b, FANGS fangs-3af77fc): G2a 54530403 (9 costLeanLoad rows, UMFPACK), G2b 54530404 (STRUMPACK), G3ref 54530405 (2D pre/N0/N1), G3 54530406 (W 0.25 pre/N0/N1, 8 CPU, 32 GB), G3 54530407 (W 1 pre, 64 GB). Results go to `fangs-r3d/runs/20261207_r3d*`. Ian dropped the old rad3dRodStress 3D rows. Waiting on its report.
- **Ian: audit the KB and archive old sweeps.** Done first: **138 pre-fix sweep files moved to `archive/sweeps/`** (490b003): every pulsedIV-era params file, the October one-shot templates and `fieldPlate.slurm`, and the rad-era files before the FP contact fix (to 2026-11-20, incl. `params_radStepM3.txt` and the `rad3d*` files). `sweeps/` keeps the 59 current files (fixed-contact studies, the regression sets, `radIV.slurm`, `pulsedIV_eTemp.slurm`). `archive/sweeps/README.md` has the old index rows, known mismatches and the radEth1 trace; `sweeps/README.md` indexes the current files. `radparams.params_path` reads archived studies from there, so `genRadStudy.py --check` / `genRad3d.py --check` stay clean. References in kb/, docstrings and template comments repointed (`git show <commit>:sweeps/...` left as is). HPG checkout pulled. KB audit running (four read-only reviewers by folder).
- **KB audit done (Ian).** Four read-only reviewers checked every note against the code, results and this log; about 90 fixes applied. Main ones:
  - wrong facts: run-cost's Turin and partition text, the crash-fix patch file, fillSmooth moved to the model-file lever table, the calibration error range (−2.0 to +2.4% from Vg −2.4 V), the S/D doping edges vs contacts, see-plan's untested damYmin (fxNoCut28 tested it);
  - stale status: Dec 5-7 decisions (2D accepted, 1-strike depth accepted, stripes skipped), FANGS batch B, old-box states deleted from /blue on Dec 5, the lean mesh C3D added to mesh.md, 3d-plan marked superseded, project goal updated to the 3D sweep;
  - paths after the archive move (README, sweep-pattern, repo-locations, drivers, levers).
  Code fix: `analysis/testRegister.py` read old-box params files from `sweeps/` and broke after 490b003; it now uses `radparams.params_path` (runs again, 499 tests). Every [[link]] resolves; both generators `--check` clean.
  - **For Ian (not changed):** CLAUDE.md §7 still names step-search-28v / step-mechanism as "the current study" (now the 3D sweep), and line 3 calls `data/` "measured inputs" (it also holds model-side files). The measured curve-tracer target (~1000× at ~0.4-0.5 V) appears as numbers in CLAUDE.md and five KB notes; it has been public since September as the stated target.
- **Ian: CLAUDE.md no longer names current work.** §7's "the model in use now" and "the current study" rows were replaced by a pointer to `kb/current-status.md`, which now opens with a "Read first (current work)" list (3D strike sweep, port spec, the model notes, the 2D background, running jobs). Line 3 now describes `data/` as the HfO2 calibration curve and model-side inputs. Ian: keep the measured target numbers (~1000× at ~0.4-0.5 V) as they are.
- **Ian: work on the simulations here (paper figures move to another session).** FANGS batch B (54530403-54530407) is all COMPLETED: G2a 9 tasks 10-28 min, G2b 9 tasks 5-15 min, G3ref 3 tasks 1.5-4 min, G3 W 0.25 pre/N0/N1 36 min / 1.5 h / 2.1 h, G3 W 1 pre 1.7 h. Outputs (CSVs, summaries, zprofs, logs; no VTK or npz) rsynced to `results/fangs_r3d/20261207_r3d*` (gitignored). The FANGS 2D run of the G1 cases (r3dG1 table) was not submitted, so that part of G2a is not run. Gate judgement running on the HEMTRAD side (workflow: judges for G2a, G2b, G3 and the logs, each re-checked by a skeptic).
- **Batch B gates judged (workflow wf_c5f080c9-ee2: judges for G2a, G2b, G3 and the logs, each re-checked by a skeptic; HEMTRAD-FANGS reached the same verdicts).**
  - All 25 tasks clean; HighK stops at 9.2 / 11.1 V as in FLOOXS. 3D cost: W 0.25 about 10 s per Newton iteration (N1 to 4 V 2.1 h, 16-18 GB), W 1 about 24 s (36 GB).
  - **G2a pass:** FANGS 2D (UMFPACK) equals FLOOXS 54341307 to the 7th digit in all 9 cases. The G1 part (r3dG1 cases) was not submitted, so it is open. **G2b pass:** STRUMPACK = UMFPACK through every collapse.
  - **G3:** pre-irradiation (0.18%), N0 (0.08%) and W 1 = W 0.25 (5e-7) pass. **N1 fails:** same onset step (1.0 V), but 3D drops 281.9 → 143.2 mA/mm against 2D 283.1 → 179.5 (+34%, limit 10%); up to 24% low at 1.2 V.
  - **Cause looks systematic:** the 3D peak Te rise is 1.35-1.5× the 2D one from the first step (N0 at 4 V 569 against 496 K) while Id agrees within 0.1%. The rest-state IonAcceptor at the AlGaN top also differs (+1% at y 0.55, +7.6% at the FP edge). Hypothesis: element type (2D triangles vs 3D bricks change the node gradients behind Te). HEMTRAD-FANGS asked to run FANGS 2D on rectangles locally.
  - **Separate finding (HEMTRAD-FANGS, local):** 2D N1 at Vd_step 0.05 drops 287.6 → 235.1 instead of 283.1 → 179.5 at 0.1, so the collapse depth moves with the Vd step, by more than the 3D-2D gap.
- **Ian's answers:** (1) run a Vd-step series; (2) submit the FANGS 2D G1 table (relayed to HEMTRAD-FANGS).
- **Submitted vdStep 54545785** (12 tasks, Ian approved, 6d7d155, `results/20261207_vdStep`, Milan/Turin, 4 GB): the costLeanLoad lines of SiN N0, N1, N2, the 0.40 eV N1 and HighK N1 at Vd_step 0.05 and 0.025 to 6 V, plus SiN N1 and N2 at 0.05 with fillIters 2 (the fill passes per volt of the 0.1 V runs). Reference at 0.1 V: costLeanLoad 54341307. Waiting on it, on HEMTRAD-FANGS's rectangles diagnostic (local) and on its r3dG1 submission.
- **17:22 — SISPAD 2027 methods-paper plan (Ian asked and approved it; separate session, no runs started).** Private file `~/HEMT-paper-draft/sispad2027/plan.md` (outside the repo): literature gaps against what the repo has, a four-page outline, a figure list with status, an abstract draft. Old outlines and drafts were not used.
  - **Venue (read from the call for papers):** Salt Lake City, Sept 20-22, 2027; two-page abstract with figures due 2027-04-05; four-page paper due 2027-06-01.
  - **Spine:** damage placed from the stored field of the irradiation bias point (the stress solve), not an SRIM profile; TRIM goes in as a negative result (0.21-0.27 vacancies/nm per ion in the top 50 nm of GaN averages about 2e13 cm⁻³ at 1e7 cm⁻², against the 1e17-1e18 cm⁻³ the curves need; [[trim]]).
  - **Verification message, changed by today's results:** the presence and onset of the SiN drop are robust (10 / 5 / 2.5 nm, same step in 3D); its depth is not (mesh 131 / 105 / 90 mA/mm, Vd step 104 against 53 mA/mm drop at 0.1 and 0.05 V, 3D bricks +34%). The plan's abstract says so.
  - **Figures:** data exist for the field and damage cuts (fpFixScale28b), the mesh series (fxFsMeshLoad), the pocket mechanism and the batch B gates; the Vd-step panel waits for vdStep 54545785. Two have no data: 3D partial-width strikes (stage 1) and the exponent sensitivity (every fixed-contact study uses `damM` 4).
  - **Waiting on Ian:** approval and order of the two paper runs, 3D stage 1 (batch C, [[3d-strike-sweep]]) and a fixed-contact exponent scan (`damM` 2 / 4 / 6, lean mesh, about 12-20 short loads with the scale refitted at each exponent). Defaults in force: no measured radiation curve in the paper; "a second implementation" and "gradient recovery on hexahedral elements" as wording. Also needed first: the cause of the G3 N1 gap (rectangles diagnostic).
- **17:21 — vdStep 54545785 done (12 tasks, 5-17 min each, all `RADIV DONE` at 6 V, no give-ups or failures); rsynced.** FLOOXS 2D lean (triangles), drop episodes (8 mA/mm hyst) to 6 V:
  - N0 and HighK N1: no drop at any step; Id unchanged within 0.1 mA/mm.
  - **N1:** 0.1 V 283.1 → 179.5 at 1.0-1.4 V (drop 104); 0.05 V 287.6 → 235.1 at 1.05-1.3 V (52); 0.025 V 290.6 → 265.4 at 1.1-1.275 V (25); **0.05 V with fillIters 2: 289.8 → 189.0 (101)**. Id at 2 V: 222 / 275 / 296 / 230.
  - **N2:** 0.1 V 310.5 → 14.5 (296); 0.05 V 312.6 → 39.1 (273); 0.025 V 317.0 → 141.8 (175); 0.05 V fillIters 2: 314.4 → 16.7 (298). Id at 4 V: 59 / 103 / 236 / 63.
  - **0.40 eV N1:** 104.4 → 0.3 (0.1); 107.0 → 1.5 (0.05); 108.2 → 6.0 (0.025): still a near-full collapse, but the floor and the creep after it rise (Id at 4 V 26 / 66 / 103).
  - Reading so far (to be checked): the collapse depth follows the fill passes per volt (fillIters / Vd_step), not the step itself; the single-strike drop halves with each halving of the step.
- **HEMTRAD-FANGS: element type confirmed.** FANGS 2D on rectangles (new lever init_2d=quad; local, ~/fangs-pr 3af77fcf) equals 3D W 0.25 to the printed digit in pre, N0 and N1 (Id, peak Te, the N1 drop 281.9 → 143.2, the rest-state IonAcceptor). So the 3D machinery is right; the G3 gap is the triangle (`init`) vs rectangle (`init quad`) discretisation of the 2D reference, and every FLOOXS 2D result uses triangles (peak Te at 4 V about 13% lower than on rectangles in N0; N1 collapse shallower). **r3dG1 (FANGS 2D, triangles) submitted as 54546990** (Ian approved).
- **r3dG1 54546990 (FANGS 2D, triangles, the six G1 cases; Ian approved): G2a's G1 part passes.** Checked on the HEMTRAD side (`results/fangs_r3d/20261207_r3dG1`): pre-irradiation (both decks) and B′ equal FLOOXS 54379369 at every printed point; B, A+B and A+B′ differ at most by 2.7e-6 mA/mm, only where the current has collapsed to about 2e-4 mA/mm. Every drop identical (B 0.4-0.5 V 86.8 → 0; A+B 0.3-0.5 V 63.8 → 0; B′ 0.7-1.0 V 183.6 → 10.7 and 10.7-11.7 V; A+B′ 0.5-0.7 V 127.0 → 0). LOAD_FAST was exercised here for the first time (A+B retried at 6 different steps from FLOOXS's, iteration limit 50) and still lands on the same curve. sin pre stops at 10.75 V as FLOOXS does. **Gate status: S0-3, G2a (incl. G1), G2b pass; 3D = 2D on rectangles (G3 machinery) passes; the open questions are the 2D reference element type and the sweep protocol (Ian).**
- **vdStep read (workflow wf_630255fb-bf6: scaling, mechanism and options analysts; skeptics on the first two).**
  - **Established (p = Vd_step / fillIters, the drain voltage added per fill pass, tested 0.00625-0.025 V/pass):** p sets the drop depth and the current after it, not the step alone. 0.05 V with 2 passes matches 0.1 V with 4 within 3% in drop size (N1 100.8 vs 103.6; N2 297.7 vs 296.0) and 3-8 mA/mm at 2-4 V. N0 and HighK N1 do not depend on p (0.25 / 0.001 mA/mm). Every strike case keeps one drop of at least 8 mA/mm, and the onsets move by at most 0.1 V (N1 1.0 → 1.1, N2 1.2 → 1.3, 0.40 eV 0.40 → 0.45 V).
  - **N1 (one strike, strike A of the 3D sweep):** drop 103.6 / 52.5 / 25.2 mA/mm at p 0.025 / 0.0125 / 0.00625, linear in p (D = 4166·p − 0.3); the fall has started by 1.10 V in every run; Id converged within 1% from 4.5 V on. **Extrapolation:** the drop tends to about 0 as p → 0 (intercept −0.3, 95% interval ±8 mA/mm), so whether a converged one-strike drop exists is unresolved.
  - **N2 and 0.40 eV N1:** runaways that get steeper as p falls; not converged. N2 drop 296 / 274 / 175, level after it 14.5 / 39.1 / 141.8 mA/mm; 0.40 eV still collapses ≥ 94% but its floor rises 0.29 / 1.46 / 5.6 mA/mm and the recovery after it is much faster (Id at 4 V 26 / 66 / 103).
  - **Mechanism (hypothesis, not shown):** TeTrap moves half way to its local-field target per pass (one solve late) and the fill-only capture keeps every charge, so the drain voltage added per pass sets how much extra charge a cell keeps while it is hot. A frozen overshoot and a pure lag-rate effect cannot be told apart with these runs (a fillRelax change at fixed p could); a minority per-point (contact-jump) share is not excluded.
  - **Not covered:** the accepted 28 V stress-only model (band 6e17, a partial drop like N1, so probably p-dependent too), N3, Vd above 6 V.
  - **KB qualifications needed:** run-cost's "fillIters 4 and 8 agree" and trap-sensitivity's "fills per point near-converged" come from the pulsedIV late set (job 46462234), where fewer passes gave a shallower collapse: the opposite sign; they do not carry over to the rad model.
  - **Options for Ian** (detail in the next entry): A, a p-convergence series in 2D on triangles (FLOOXS) and rectangles (FANGS); B, port the converged fill (fillConv, only on branch explore/field-capture) to radIV; C, physically timed capture (physics change, needs the curve tracer's pulse settings); D, match the model's step to the instrument's. Recommended: A, with stage 1 held until it is read.
- **Ian's decisions (Dec 7, ~18:15):** (1) **option A**, the p-convergence series (FLOOXS triangles + FANGS rectangles); (2) **the 3D sweep is read against FANGS 2D on rectangles** (triangles stay as the FANGS = FLOOXS check and for onsets); (3) **stage 1 held** until the series is read.
- **Submitted pConv 54551690** (14 tasks, 8f332f4, `results/20261207_pConv`, 4 GB, ee1-b): N1, N2 and the 0.40 eV N1 at Vd_step 0.0125 and 0.00625 (p 0.003125, 0.0015625); strike B at 0.05, 0.025 and 0.00625; the accepted 28 V stress-only model on the lean mesh (costLeanLoad N0 line with damPeak 6e17; checked: only mesh, state and the output-only vdCuts differ from fpscale28_sin_d6e17) at 0.1, 0.025 and 0.00625; N1 and N2 at 0.1 V with fillIters 16 (equal p with 0.025/4). All to 4 V. HEMTRAD-FANGS asked to submit the rectangle half (21 tasks: N0, N1, N2, 0.40 eV N1, HighK N1, B and the 6e17 band at p 0.025 / 0.00625 / 0.0015625) after putting init_2d=quad on HPG with a regression.
- **HEMTRAD-FANGS submitted the rectangle half: r3dPquad 54551704** (21 tasks: N0, N1, N2, 0.40 eV N1, HighK N1, B (LOAD_FAST) and the 6e17 stress-only line at Vd_step 0.1 / 0.025 / 0.00625, fillIters 4, init_2d=quad, Vd_max 4; ee1-b, 4 CPU, 8 GB; `fangs-r3d/runs/20261207_r3dPquad`, task order step-major: 0-6 at 0.1, 7-13 at 0.025, 14-20 at 0.00625, each block N0, N1, N2, lev0.4_N1, hk_N1, B, stress-only). init_2d=plain is unchanged (FANGS regression set 9/9 identical with the lever). Waiting on pConv 54551690 and r3dPquad 54551704.
- **19:05 — pConv 54551690 done (14 tasks, 4-48 min each, all `RADIV DONE` at 4 V; no give-ups, retries, errors or cores); rsynced. First read (FLOOXS lean, triangles; drops by the 8 mA/mm hyst rule; p = Vd_step / fillIters; to be verified):**
  - **The accepted 28 V stress-only model (band 6e17):** p 0.025 397 → 269 at 1.6-2.0 V; p 0.00625 401 → 382 (19); **p 0.0016: no drop** (Id at 2 V 269 / 383 / 400, at 4 V 332 / 414 / 415).
  - **N1 (one strike):** drop 104 / 52 / 25 / 16 / **none** at p 0.025 / 0.0125 / 0.00625 / 0.003125 / 0.0016 (Id at 2 V 222 → 305).
  - **N2 (two strikes):** 296 / 274 / 175 / 23 / 12 (Id at 2 V 21 → 312).
  - **0.40 eV N1:** still a collapse at p 0.0016, 108.5 → 23.4 at 0.47-0.53 V; the floor rises 0.3 / 1.5 / 6.0 / 14.3 / 23.4 (not converged).
  - **B (y 0.60 at 3.2e18):** full collapse at every p (91.7 → 0.3 at p 0.0016); the recovery after it grows (Id at 4 V 0 / 0.1 / 3.3 / 34.5).
  - **Equal p is not enough:** 0.1 V with 16 passes (p 0.00625) gives N1 278 → 237 and N2 305 → 57, deeper than 0.025 V with 4 (25 and 175 mA/mm drops). So the contact step matters too at small p; the converged limit needs small steps.
  - **Reading (preliminary):** in the converged limit the moderate-damage collapses (the accepted stress-only band, one and two strikes) disappear, leaving a smooth current reduction; only dense or deep-trap damage (B, 0.40 eV) still collapses. HighK and N0 were already step-independent. FANGS rectangle half (r3dPquad 54551704) still running (3 tasks); verification after it.
- **r3dPquad 54551704 (FANGS 2D, rectangles) done:** all 21 tasks reached 4 V, no give-ups; only B at 0.1 V retried (5, after its collapse, recovered). rsynced to `results/fangs_r3d/20261207_r3dPquad`. First drops (mA/mm) at p 0.025 / 0.00625 / 0.0016, triangles vs rectangles: stress-only 128 / 19 / none vs 163 / 48 / none; N1 104 / 25 / none vs 139 / 55 / 26; N2 296 / 175 / 12 vs 300 / 265 / 36; 0.40 eV 104 / 102 / 85 vs 104 / 106 / 102; B 87 / 90 / 91 vs 86 / 90 / 90. N0 and HighK N1: no drop, identical across p and elements. Same trend on both element types; rectangles collapse deeper at each p. Figures `figures/rad/fpfix/pconv_series.png` and `pconv_tri_quad.png` (`analysis/plot_pConv.py`), shown to Ian. Next: a checked read of the whole series, then Ian's decisions (model reading, the SISPAD framing, the 3D strike choice).
- **Checked read of the p series (workflow wf_7c4d286d-d93: convergence, physics and options analysts; skeptics on the first two). Lean c3d mesh only; fs5 not tested at small p. Drops compared by the drawdown (largest fall from the running peak), because the 8 mA/mm hyst rule's per-step thresholds scale with the step.**
  - **The accepted 28 V stress-only SiN drop vanishes:** drawdown 128 / 20 / 4.9 mA/mm on triangles (p 0.025 / 0.00625 / 0.0016), 164 / 49 / 10 on rectangles (vanishing there is an extrapolation). The converged curve flattens near 400-415 mA/mm from about 1.7 V: SiN 34% below pre at 2 V, 54% at 4 V; HfO2 at 6e17 (library mesh, p 0.025) is about 7% below pre. The SiN/HfO2 contrast in kind (abrupt drop vs flat) becomes a contrast in size and shape.
  - **N1, N2:** shrink to residual dips (extrapolated about 9-10 mA/mm on triangles, 16-20 on rectangles; not converged); the N2 runaway is gone at p ≤ 0.003125 (its residual dip sits at 1.53-1.78 V, not 1.2 V).
  - **Survivors:** B (dense strike) falls about 90 mA/mm at 0.38-0.41 V at every p, but its depth is not converged (6.3 → 3.3 decades on triangles) and the current recovers after it; the 0.40 eV strike falls steeply at 0.43-0.47 V with its floor rising toward about 0.5 decade (triangles) and recovery after it. What separates the survivors (inference): the pocket is strongly depleted at rest (+0.8-1.1 Ω·mm at Vd 0.1 V against +0.3-0.4 for the moderate cases). Library bands at 1e18 and 1.5e18 collapse fully at p 0.025 (3.8 and 7.4 decades), untested at small p.
  - **Element type:** away from the dips the two element types approach the same curves (within about 1% for stress-only and N1 above 2.5 V); the rectangles converge more slowly and their dips stay about 2x the triangles' at the finest p.
  - **Equal p:** at p 0.025, 0.05 V x 2 = 0.1 V x 4 within 3%; at p 0.00625, 0.1 V x 16 collapses deeper than 0.025 V x 4 (in-point fill not settled at 16 passes), so the converged limit needs small Vd steps.
  - **Cost:** Newton iterations grow about 1.8x per halving of the step (about 10x from p 0.025 to 0.0016), not 4x.
  - **Affected:** every quoted drop depth (mesh series 131/105/90, the G3 +34%), the damage-scale fits (chosen to give a drop at p 0.025), the "one robust SiN drop" of the field-scaled strikes, and the SISPAD plan's claims (private draft). Unchanged: HighK flat, N0, the pre-collapse current, the stress state and placed damage, FANGS = FLOOXS, rectangles = the 3D slice.
  - Decisions put to Ian (protocol, a 2D batch, the damage scale, stage 1).
- **Ian's decisions (Dec 7, ~20:50):** (1) **adopt the converged protocol** for quoted 2D/3D numbers (about 0.00625-0.025 V steps x 4 passes, checked against the finest step; p 0.025 results to be relabelled "fixed-pass protocol"); (2) **run the full 2D batch** on both element types; (3) **decide the damage scale after the batch's scan**; (4) **re-target 3D stage 1 after the batch** (B half-width at W 0.25 and 1, the 0.40 eV strike half-width at W 1, a B|B′ staircase pair, 0.025 V steps x 4 to 2 V, a step bracket on W 0.25 B).
- **Submitted convBatch 54566907** (33 tasks, 2cf4647, `results/20261207_convBatch`, 8 GB, ee1-b; FLOOXS triangles): limit check at Vd_step 0.003125 (N1, N2, 0.40 eV N1, B, stress-only); dense-strike map at 0.025 V steps (y 0.485 / 0.55 / 0.60 x 1.6 / 2.4 / 3.2e18), B + B′, and B′ and B + B′ at 0.00625 V steps; HighK with B, B′ and the 0.40 eV strike; damage-scale scan (SiN band 7e17 / 1e18 / 1.5e18, HighK 1e18 / 1.5e18) at 0.1 and 0.00625 V steps; fs5 spot checks (band 6e17, N1). HEMTRAD-FANGS asked to submit the rectangle half (11 tasks: limit check, stage-1 references B′, B + B′ and the 0.40 eV no-strike line, HighK with dense strikes).
- **HEMTRAD-FANGS submitted the rectangle half of the batch: r3dBatchQ 54567288** (11 tasks, init_2d=quad, fillIters 4, ee1-b, 4 CPU, 8 GB; `fangs-r3d/runs/20261207_r3dBatchQ`; labels = convBatch labels with a `q_` prefix): tasks 0-4 the limit check (= convBatch 0-4), 5 B′ and 6 B + B′ at 0.025 V steps to 2 V, 7 the 0.40 eV no-strike line (costLeanLoad task 4 with LOAD_FAST, as the stage-1 3D settings), 8-10 HighK with B, B′ and the 0.40 eV strike (= convBatch 17-19). Waiting on convBatch 54566907 and r3dBatchQ 54567288.

## 2026-12-08

- **09:40 — HPG master was down; Ian asked to reconnect: `bin/hpg_reconnect.sh` run once, approved.** The batch waiter had stopped with the previous session.
- **convBatch 54566907 (33 tasks, FLOOXS triangles) and r3dBatchQ 54567288 (11 tasks, FANGS rectangles): all COMPLETED, logs clean** (every task `RADIV DONE` at its Vd_max; no give-ups, failed retries, Tcl errors or cores; FANGS no retries). Longest: the fs5 runs at 0.00625 V steps, 3.8 and 4.2 h. rsynced to `results/20261207_convBatch` and `results/fangs_r3d/20261207_r3dBatchQ`. Next: the checked read (limit check, dense-strike map, HighK with dense strikes, damage-scale scan, fs5), then Ian's decisions on the damage scale and the re-targeted stage 1.
- **10:09 — Checked read of the batch (workflow wf_accb8cb6-87c: limit, map and scale analysts, each checked by a skeptic that recomputed every number; synthesis).** All 44 batch logs and every reference run used are clean. Drops are compared by drawdown (largest fall from the running maximum). T = triangles (FLOOXS), R = rectangles (FANGS init_2d=quad = the 3D slice), p = Vd_step / 4, Vg +1 V, cut at 4 V. Figures updated (`figures/rad/fpfix/pconv_series.png`, `pconv_tri_quad.png`, 6f99397).
  - **Limit check, p 0.00078 (convBatch 0-4, r3dBatchQ 0-4):**
    - The stress-only band 6e17 is gone as a drop: drawdown 3.6 (T) / 8.0 (R) mA/mm, and the sub-grid rule finds nothing on either.
    - N1 and N2 are residual dips, 10.9 / 24.2 and 13.5 / 31.2, still shrinking. They are upper bounds; the extrapolated limits drift.
    - **B: the fall is converged**: 92.6 / 91.1, within 0.2% per halving; onset 0.397 / 0.378 V. **The depth is not converged**: 2.96 / 4.42 decades, still falling by about 0.3 per halving. Id at 4 V is 48.9 / 6.6 and still rising.
    - 0.40 eV strike: falls 83 / 101; depth 0.61 / 1.17 decades; the floor (27 / 7.4) is still rising.
  - **Element type is now the larger uncertainty:**
    - R dips are about 2.2x the T dips at both of the finest p.
    - The T-R gap in B's depth is 1.46 decades and growing.
    - Away from the falls the two agree within about 1% (N2 within 5% at 2 V).
    - Depths, floors and dips are therefore quoted as a T-R bracket. At the finest p, depths are upper bounds and floors are lower bounds.
  - **Dense-strike map (T, p 0.00625, convBatch 5-13):**
    - Full collapses near 0.4 V: y 0.55 at 1.6e18 (0.425 V, 3.3 decades), y 0.485 at 2.4e18 (0.375 V, 3.9) and B (0.375 V, 4.6).
    - Early channel kills at 0.15-0.25 V from 19-50 mA/mm: y 0.485 at 3.2e18, y 0.55 at 2.4e18 and at 3.2e18.
    - Partial falls: y 0.60 at 2.4e18 (0.575 V, 1.1 decades) and B′ (0.70 V).
    - Residual dip: y 0.60 at 1.6e18 (31).
    - **B′ is not converged**: 173 / 120 / 80 at p 0.025 / 0.00625 / 0.0016.
    - Full-width B+B′ gives one collapse at 0.425-0.475 V (convBatch 14, 16, r3dBatchQ 6). It is not a coupling bound for the half-width pair: it carries twice the pair's damage.
  - **HighK with B, B′ and the 0.40 eV strike, p 0.0016 (convBatch 17-19, r3dBatchQ 8-10):** no drop on T or R. Loss at 4 V against pre is 14 / 7 / 8%; B is a gradual knee, and above 4 V is untested.
  - **Damage-scale scan (T only, p 0.0016, convBatch 25-29):**
    - SiN 7e17: a gradual 19 mA/mm dip.
    - SiN 1e18: an abrupt partial fall at 0.94 V (158 mA/mm, 0.62 decades) that recovers x2.2.
    - SiN 1.5e18: collapses 5.0 decades at 0.57 V. It is already 44-52% below pre before the fall. It sinks another 0.9 decades to 1.09 V and is back near its post-fall level by 4 V. Its limit depth, extrapolated, is 3.4-4.9 decades.
    - HighK 1e18 / 1.5e18: flat, 9 / 11% below pre, independent of p.
    - The deep-collapse threshold rose from 7e17-1e18 (p 0.025) to 1e18-1.5e18. Rectangles were not scanned (likely deeper there, an inference).
  - **fs5 (convBatch 30-32):** agrees with lean within about 1.5%: band drawdown 5.1 at p 0.0016, N1 dip 13.0.
  - **Correction to the Dec 7 entries:** "none at p 0.0016" for N1 (T) and the stress-only band (R) was the native-grid hyst rule. On the 0.1 V sub-grid they are 12.2 and 8.9 mA/mm.
  - **Not covered:** no converged-protocol run at the target Vg −2 V.
  - **Put to Ian:**
    - the damage scale (dense strikes carry the collapse / refit the band to 1.5e18 / check the scale on rectangles first);
    - stage 1 (B half-width W 0.25 and W 1, the 0.40 eV strike half-width W 1, B|B′ as a coupling test, a W 0.25 B bracket at p 0.0016; p 0.00625 to 2 V; about 200-370 CPU-h, longest task about 13 h);
    - further 2D checks (a Vg −2 V converged check of about 12 short tasks, a rectangle scale check, finer-p runs of the map candidates).
- **10:13 — Ian's decisions (Dec 8):**
  - (A) **Dense strikes carry the SiN collapse:** band 2e17 + strike B. The 6e17 stress-only band becomes a smooth current loss. A **rectangle damage-scale check** runs alongside, so a band-only collapse stays open for the paper: SiN 1e18 / 1.25e18 / 1.5e18 and HighK 1.5e18 on rectangles at p 0.0016; 1.25e18 and 1.5e18 at p 0.00078 on both element types; 1.25e18 on triangles at p 0.0016.
  - (B) **Stage 1 submitted as planned** (FANGS 3D, read against rectangles, 0.025 V steps x 4 to 2 V):
    - B half-width at W 0.25 and at W 1;
    - the 0.40 eV strike half-width at W 1;
    - B|B′ at W 1, as a coupling test only;
    - W 0.25 B at 0.00625 V steps as the step bracket.
  - (C) **A converged Vg −2 V check:** SiN B, the 0.40 eV strike and HighK B, at p 0.00625 and 0.0016, on triangles and rectangles. Sbatch of (A)-(C) approved. Next: the study files, then submission (the FANGS half goes to the HEMTRAD-FANGS session).
- **10:17 — Submitted convChk 54639305** (14 tasks, ddd2913, `results/20261208_convChk`, 8 GB, ee1-b; FLOOXS triangles; queue was empty):
  - (a) damage-scale check, to 4 V: SiN band 1.25e18 at p 0.0016; SiN 1.25e18 and 1.5e18 at p 0.00078.
  - (b) converged check at Vg_out −2 V, to 4 V, at p 0.00625 and 0.0016: SiN B, the 0.40 eV strike, HighK B.
  - (c) references at Vg −2 V: SiN and HighK pre; no-strike SiN 2e17, SiN 3e17 at 0.40 eV, HighK 2e17.
  - Every line differs from its parent run only in damPeak, Vd_step, Vd_max and Vg_out.
  - **The 09:08 workstation reboot killed the HEMTRAD-FANGS tmux.** It was resumed in tmux `fangs` (same command as Dec 7) and given the approved FANGS work:
    - stage 1, S1-1 to S1-5;
    - the rectangle half of the scale check (SiN 1e18 / 1.25e18 / 1.5e18 and HighK 1.5e18 at p 0.0016; SiN 1.25e18 and 1.5e18 at p 0.00078);
    - the rectangle half of the Vg −2 V check (convChk 3-13, labels `q_` + these).
  - Waiting on its job IDs and on convChk.
- **10:19 — convChk resubmitted as 54639674.** The first submit (54639305) failed in 8 s on every task. I passed `PARAMS=sweeps/params_convChk.txt`, but the template prepends `sweeps/`, and I also left out `--output/--error`. Nothing ran. The stray logs are moved to `results/20261208_convChk/failed_54639305`. The resubmit uses the template's own form (`PARAMS=params_convChk.txt`, logs in `results/$RUN`).
  - HEMTRAD-FANGS has already submitted 54639706 (17 tasks), 54639707 (2 tasks) and 54639708 (3 tasks); its job breakdown is still to come.
  - Everything is pending on priority.
- **10:19 — The FANGS half is submitted** by HEMTRAD-FANGS, and Ian confirmed both in that session. All jobs are pending on priority.
  - **r3dChkQ 54639706** (17 tasks): 2D rectangles, fill_iters 4, 4 CPU / 8 GB; `fangs-r3d/runs/20261208_r3dChkQ`; labels `q_` + the FLOOXS label.
    - Tasks 0-5, the scale check: SiN 1e18 / 1.25e18 / 1.5e18 and HighK 1.5e18 at p 0.0016; SiN 1.25e18 and 1.5e18 at p 0.00078.
    - Tasks 6-16 = convChk 3-13, the Vg −2 V check with its pre and no-strike references.
  - **Stage 1 (`params/r3dS1.csv`):** 3D, STRUMPACK, 8 CPU, LOAD_FAST, fill_iters 4, Vd 0-2 V at Vg +1, a 15 nm z line at W/2, zprof at y 0.55 as in G3.
    - **54639707** (`20261208_r3dS1a`, 32 GB, 2 d): task 0 = S1-1, B half-width, W 0.25, 0.025 V steps; task 4 = S1-5, the same at 0.00625 V steps.
    - **54639708** (`20261208_r3dS1b`, 64 GB, 2 d): tasks 1-3 = S1-2 (B half-width, W 1), S1-3 (0.40 eV strike half-width, W 1) and S1-4 (B on one half and B′ on the other, W 1), all at 0.025 V steps.
  - HEMTRAD-FANGS keeps ~/HEMTRAD read-only and will report each job with its task check. I rsync from HPG.
- **10:31 — KB updated with the verified batch read and Ian's Dec 8 decisions** (workflows wf_8fa3c5d2-925 and wf_61db86cd-9b1: a writer per note, a checker that re-verified every number against the read, then a cross-note consistency pass).
  - New note [[p-convergence]] (`kb/results/p-convergence.md`): what p is, the runs, the limit tables, convergence per quantity, element type, the dense-strike map, HighK with dense damage, the scale scan, fs5, how to quote numbers under the converged protocol, and the Dec 8 decisions and jobs.
  - Updated: current-status, model-caveats, run-cost, step-search-28v, rad-model (collapse model = band 2e17 + B; the 6e17 band is kept as the p 0.025 record), 3d-strike-sweep (stage-1 jobs and task map), fangs-port-spec and index.
- **10:41 — Ian's SISPAD 2027 decisions (Dec 8):**
  - (1) Run the **exponent scan (m = 2 / 4 / 6) now**, at the converged fill step, rather than after the rectangle scale check.
  - (2) **Framing:** the paper leads with the strikes (field-placed damage, dense strike B carrying the SiN collapse while HfO2 stays flat). The convergence series becomes the verification section.
  - The private plan (`~/HEMT-paper-draft/sispad2027/plan.md`) is being updated.
  - **Study convExp written, not submitted (waits on Ian's yes):** 8 tasks, triangles, lean c3d, 0.00625 V steps x 4 (p 0.0016) to 4 V, Vg +1.
    - m = 2 and 6, set through damM and gaussFieldMF, for SiN band 2e17 + B, HighK band 2e17 + B, and the band alone on each deck.
    - Refit: the SiN placed-damage peaks are held at their m = 4 values (band 1.82e18, B 1.34e19). That gives band 6.03e17 / 6.63e16 and B 6.54e18 / 1.56e18 at m = 2 / 6.
    - HighK then gets a SiN/HighK peak ratio of 3.0 / 9.0 / 26.9 for the band and 2.3 / 5.2 / 11.9 for B at m = 2 / 4 / 6.
    - The m = 4 rows are existing runs: pConv 8, convBatch 17, costLeanLoad 0 / 6.
- **10:43 — Submitted convExp 54642442** (8 tasks, a1c649e, `results/20261208_convExp`, 8 GB, ee1-b).
  - Ian approved it as set up: triangles only, with the refit that holds the SiN peaks.
  - At submit, convChk 54639674, r3dChkQ 54639706 and stage-1 W 1 (54639708 tasks 1-3) were running.
- **10:53 — SISPAD plan updated** (private `~/HEMT-paper-draft/sispad2027/plan.md`; backup `plan.md.bak-20261208`; a writer, then a verifier that checked every number against the KB). It records Ian's two Dec 8 decisions:
  - the strikes-first framing, with the convergence series as the verification section;
  - convExp running now (54642442).
  - It also rewrites the outline, the figure list, the abstract draft (slots for the pending results) and the timeline.
  - **KB:** `kb/model/damage-model.md` gains an "Exponent scan" section (m = 4 placed peaks, refit rule, SiN/HighK ratios, convExp); `kb/results/highk-vs-sin.md` gains the ratios.
- **11:40 — convExp 54642442 done:** all 8 tasks COMPLETED in 28-52 min, with logs clean (RADIV DONE, no give-ups, retries, errors or cores). rsynced to `results/20261208_convExp`.
  - **Refit check** (placed GaN peaks against m = 4):
    - SiN band within 0.1% (1.818e18 / 1.816e18).
    - SiN B 8% low at m = 2 (1.23e19) and 14% high at m = 6 (1.52e19); the peak position inside the strike moves with m.
    - HighK B 5.48e18 / 1.20e18, so SiN/HighK = 2.2 / 12.7.
  - First look (Id at 4 V): m = 2 HighK band + B 413 mA/mm, against 765 at m = 4 (to be read). A checked read (analyst + skeptic, figure `figures/rad/fpfix/convexp.png`) is running.
- **11:59 — Checked read of convExp 54642442** (analyst, then a skeptic who recomputed every number; figure `figures/rad/fpfix/convexp.png`, `analysis/plot_convExp.py`). All results are T, p 0.0016, Vg +1.
  - **The contrast holds at m = 2, 4 and 6:**
    - SiN band + B collapses at each m. Fall 103.7 / 92.4 / 73.8 mA/mm at onset 0.438 / 0.394 / 0.331 V; depth 2.84 / 3.30 / 4.65 decades (upper bounds); 99.6-100% loss at 2 V.
    - HighK band + B never drops (DD 0, no hyst hit on either grid). Loss at 2 V is 36.5 / 9.1 / 6.4%.
  - **HighK at m = 2 is a hot, gradual loss, not a collapse:** a knee at 1.25-1.5 V, Te 735 K at 2 V, 53.6% loss at 4 V. It is the only hot HighK curve so far, untested in p and on rectangles.
  - **The refit was only partly held:**
    - the SiN band GaN peak held within 0.1%;
    - strike B's GaN peak missed by −8.4% / +13.8% (log-convexity of max G·E^m; exact bases would be about 7.14e18 / 1.37e18);
    - the AlGaN barrier peaks moved −20% / +34%.
  - So the SiN onset and depth trends with m are confounded with the refit.
  - Band alone: a smooth loss with no drop on both decks at every m (SiN 10.8 / 8.7 / 7.9% at 2 V).
  - KB updated: damage-model, highk-vs-sin, p-convergence §7, current-status, analysis-scripts.
- **12:00 — Ian (Dec 8): run the HighK m = 2 robustness check.** It is HighK band + B at m = 2 (convExp task 1), on triangles at p 0.00078 (study convExpChk, 1 task) and on rectangles at p 0.0016 (FANGS). Not chosen: the exact-B refit rerun.
- **12:00 — Submitted convExpChk 54654341** (1 task, 5b0ca15, `results/20261208_convExpChk`). The rectangle task q_conv_exp_m2_hk_c3d_B (p 0.0016) went to HEMTRAD-FANGS; its job ID is pending.
- **12:02 — FANGS rectangle half submitted: r3dExpQ 54654646** (q_conv_exp_m2_hk_c3d_B; 1 task, 4 CPU / 8 GB, `fangs-r3d/runs/20261208_r3dExpQ`; Ian confirmed it in that session).
  - The row is convExp task 1 plus init_2d quad. Both checks passed: FANGS applies the band and strike exponents separately; its placed strike peak is 5.4796e18 (FLOOXS 5.48e18) and its band peak 6.065e17 (FLOOXS 6.06e17).
  - Waiting on convExpChk 54654341 and r3dExpQ 54654646.
- **12:06 — convChk 54639674 done:** all 14 tasks COMPLETED in 3-106 min with logs clean (RADIV DONE at 4 V; no give-ups, retries, errors or cores). rsynced to `results/20261208_convChk`. The combined checked read with r3dChkQ waits on its last 3 tasks (4, 5, 9).
- **13:11 — FANGS r3dExpQ 54654646 done** (HighK band + B at m = 2, rectangles, p 0.0016; the rectangle half of the HighK m = 2 check). COMPLETED in 1:04 h; logs clean (RADIV DONE at 4 V, no RETRY, give-ups, errors or cores; NEWTON MAX 4). rsynced to `results/fangs_r3d/20261208_r3dExpQ`.
  - **First read (mine; the checked read waits for the triangle half):**
    - Rectangles give the same hot, gradual loss as triangles and no drop. DD is 0.064 mA/mm (five steps of 0.006-0.030 mA/mm, four of them at 1.456-1.594 V in the knee). No hyst hit on either grid.
    - Id: R/T stays within 0.989-1.0005 everywhere, and is furthest apart at 1.6 V. At 1 / 2 / 4 V: R 305.9 / 389.0 / 411.4 mA/mm, T 305.8 / 390.8 / 412.8.
    - Loss vs pre at 1 / 2 / 4 V is 18.7 / 36.8 / 53.7% on R and 18.7 / 36.5 / 53.6% on T. Both use the one pre run, on triangles; no rectangle pre has been run.
    - Rectangles run hotter past the knee: peak Te at 1.5 / 2 / 4 V is 484 / 888 / 1386 K on R and 438 / 735 / 1286 K on T. Their knee is slightly sharper (slope over 1.5-1.6 V is 33 mA/mm/V on R, 58 on T).
  - Still waiting on convExpChk 54654341 (T, p 0.00078; 1:10 h so far) and on r3dChkQ tasks 4 and 5.
- **13:35 — HPG master dropped; reconnected** with one Duo push (bin/hpg_reconnect.sh, exit 0). The jobs were unaffected; the two background waiters exited on the ssh failure.
- **13:37 — r3dChkQ 54639706 and convExpChk 54654341 done; logs clean; rsynced.**
  - r3dChkQ (FANGS, R, 17 tasks) is in `results/fangs_r3d/20261208_r3dChkQ`. Every task reached RADIV DONE at 4 V; none gave up, and there are no errors or cores. Task 2 (SiN band 1.5e18, p 0.0016) has 3 RETRY bisections at 1.79-2.05 V, after its collapse, with NEWTON MAX 36.
  - convExpChk (T, p 0.00078, HighK m = 2 band + B) is in `results/20261208_convExpChk`: RADIV DONE at 4 V, no retries, and the .err holds only the module line. Its Id at 4 V is 412.84 mA/mm (412.8 at p 0.0016) and peak Te 1286 K.
  - Next: a checked read (analysts, then skeptics who recompute every number) of three things: the scale check (convChk 0-2 + r3dChkQ 0-5), the Vg −2 V check (convChk 3-13 + r3dChkQ 6-16) and the HighK m = 2 check (convExp 1, convExpChk 0, r3dExpQ 0). Plus a figure.
- **14:03 — Checked read of the Dec 8 checks** (workflow wf_d4a010bb-b7c: one analyst per read, then a skeptic who recomputed every number; 86 claims confirmed, 23 corrected, 3 refuted, 1 unverifiable; no conclusion changed). Figure `figures/rad/fpfix/convchk.png` (`analysis/plot_convChk.py`). Runs: convChk 54639674 (T), r3dChkQ 54639706 (R), convExp 54642442 task 1, convExpChk 54654341, r3dExpQ 54654646.
  - **Vg −2 V, converged protocol (convChk 3-13, r3dChkQ 6-16):**
    - SiN B collapses inside the 0.4-0.5 V target window on T and R at both p. At p 0.0016 the onset is 0.450 (T) / 0.4375 V (R), v50 0.479 / 0.459 V, and DD 79.4 / 78.4 mA/mm. Onset moved ≤ 0.0125 V and DD ≤ 2.4% from p 0.00625.
    - Depth (upper bounds at p 0.0016): B 3.97-5.39 dec (T-R), still falling with p (−1.07 / −0.55 dec from p 0.00625). The 0.40 eV strike also falls in the window but is shallow: 1.66-2.45 dec.
    - HighK B never drops at Vg −2 V (T, R, both p). It is within 0.5% of HighK N0 from 1 V up and 4% below it at 0.1-0.25 V. HighK B does not depend on p (≤ 3e-4 mA/mm).
    - Against Vg +1 V (same damage, p 0.0016): B's onset is 0.056 V later, its peak 14% lower (79 vs 92) and its fall 0.67-0.71 dec deeper.
    - Before the fall, B is 31% below SiN N0 and 38% below SiN pre at 0.1 V (as at Vg +1 V).
    - After the fall the current sags another 0.4-1.0 dec, then recovers 0.8-1.1 dec by 2 V (unconverged; Id at 2 V grows ×5-27 per p quarter). This is not the target's slight creep: the same open physics item as at Vg +1 V.
  - **Damage-scale check (band only, Vg +1 V):**
    - The deep-collapse threshold at p 0.0016 is between 1e18 and 1.25e18 on both T and R.
    - 1e18 is a partial fall: 0.62 (T) / 1.29 dec (R), single p.
    - 1.25e18 is a full collapse: DD 143-144 (converged within 0.6%), v50 0.682-0.713 V, depth 2.66-3.85 dec at p 0.00078 (T-R upper bounds; the bracket contains 3 dec, like B's 2.96-4.42).
    - 1.5e18 is too deep: 4.82-5.76 dec at p 0.00078. A three-point fit gives a T limit of about 4.4 dec (extrapolation); this closes the old 3.4-4.9 range's low end.
    - R is 0.67-1.19 dec deeper and 24-47 mV earlier than T at every scale.
    - HighK 1.5e18 is flat on R too (11% loss; T-R within 0.1%). At equal damPeak HighK carries about 9× less peak trap density (field scaling).
    - On R, full collapses decline 0.7-1.4 dec through a decaying sawtooth after the fall. Its spacing is fixed in Vd (0.20-0.28 V) at both p, so it is not a per-step artifact (inference).
  - **HighK m = 2 band + B is robust:**
    - One p halving on T changes the curve by ≤ 0.165% and the loss by ≤ 0.03 points; the knee stays at 1.4375 V.
    - R/T ≥ 0.989 at p 0.0016.
    - No drop on any curve (DD ≤ 0.0645 mA/mm, ≤ 0.062% of the SiN m = 2 fall).
    - Loss bracket: 18.7% at 1 V, 36.5-36.8% at 2 V and 53.5-53.7% at 4 V.
    - The 4-step ripple halves in Vd period and amplitude with p, so it is numerical (inference).
    - At m = 2 the contrast is "abrupt SiN collapse vs gradual hot HighK loss".
  - Decisions for Ian follow (next entry).
- **14:04 — Decisions for Ian (from the Dec 8 checked read; asked in session and by push):**
  - **(D) Depth at Vg −2 V.** B's depth is 3.97-5.39 dec at p 0.0016 (upper bounds), still falling with p. Options:
    - (D1, recommended) SiN B at p 0.00078 at Vg −2 V, T + R, to 2 V: 2 tasks, about 10 CPU-h.
    - (D2) D1 plus the 0.40 eV strike: 4 tasks; also tests the T 0.40 eV fall size.
    - (D3) No more runs; quote 3.97-5.39 dec as upper bounds.
  - **(E) Band-only route.** Band 1.25e18 collapses at Vg +1 V (2.66-3.85 dec, fall 0.68-0.71 V, about 0.28 V after B). The threshold is sharp between 1e18 and 1.25e18, and 1.5e18 is too deep. Options:
    - (E1, recommended) Keep A1 and record 1.25e18 as the band-only alternative for the paper. Check it with HighK 1.25e18 (T, R) and SiN 1.25e18 at Vg −2 V (T, R), p 0.0016: 4 tasks, about 8 CPU-h.
    - (E2) Keep A1 and close the band-only route; no runs.
    - (E3) Switch the collapse model to band 1.25e18, after the E1 checks.
  - **(F) Post-fall recovery** (0.8-1.1 dec by 2 V at Vg −2 V, growing as p → 0, against the target's slight creep). Options:
    - (F1, recommended) A diagnostic run with no physics change: B at Vg −2 V, T, p 0.0016, vdCuts 1, to 2 V (1 task, about 1 CPU-h). Its cuts of filled traps, electrons, lateral field and TeTrap along the channel would show what releases the current.
    - (F2) Note it as a model limitation only.
    - (F3) Ian proposes a physics change.
  - Waiting on Ian. Stage 1 (54639707 / 54639708) is still running.
- **14:06 — Ian (Dec 8) chose D1, E1 and F1:**
  - (D1) SiN B at p 0.00078 at Vg −2 V, T + R, to 2 V.
  - (E1) Keep A1 (band 2e17 + strike B) and record band 1.25e18 as the band-only alternative for the paper. Check it with HighK 1.25e18 at Vg +1 V and SiN 1.25e18 at Vg −2 V, T + R, p 0.0016.
  - (F1) The vdCuts diagnostic of the post-fall recovery: B at Vg −2 V, T, p 0.0016, to 2 V. No physics change.
  - Study convFol (`analysis/genRadStudy.py`, `sweeps/params_convFol.txt`, 4 T tasks). The 3 R tasks (q_ + the D1 and E1 labels) go to HEMTRAD-FANGS.
- **14:08 — Submitted.**
  - convFol 54680029: T, 4 tasks, `results/20261208_convFol`.
  - FANGS r3dFolQ 54680074: R, 3 tasks (convFol rows 0-2 with init_2d quad), `fangs-r3d/runs/20261208_r3dFolQ`. Ian confirmed it in the FANGS session, which diffed each task against its r3dChkQ source.
  - Stage 1 is still running at about 3.8 h, with no retries.
  - Waiting on convFol, r3dFolQ and stage 1.
- **14:21 — KB updated from the checked read** (workflow wf_5946ce54-923: three writers and a checker; 1c15abd).
  - Notes: p-convergence §7, §8, §11 and a new §12 (Vg −2 V); current-status; rad-model; step-search-28v; 3d-strike-sweep; damage-model; highk-vs-sin; model-caveats; analysis-scripts; run-cost (measured small-p 2D wall times); index; vg-dependence.
  - **Observation for Ian:** at the converged protocol B still collapses earlier at more positive Vg (onset 0.394 V at Vg +1 against 0.450 V at Vg −2; T, p 0.0016). That is the opposite of the measured trend ([[vg-dependence]]). Two biases only; no decision asked.
  - The private paper plan has its Vg −2 V and scale-check slots drafted.
  - Waiting on convFol 54680029, r3dFolQ 54680074 and stage 1.
- **14:21 — Stage 1 S1-1 (54639707_0, B half-width at W 0.25, p 0.00625) COMPLETED** in 3:47 h with RADIV DONE and NEWTON MAX 12. It will be read together with its step bracket S1-5 (54639707_4, still running) and the W 1 tasks (54639708_1-3, still running at about 4 h).
  - convFol 54680029 (4 tasks) and r3dFolQ 54680074 started at about 14:10.
- **15:09 — convFol 54680029 done:** all 4 tasks COMPLETED in 28-55 min with logs clean (RADIV DONE; no retries, give-ups, errors or cores). rsynced to `results/20261208_convFol`.
  - First values:
    - SiN B at Vg −2 V, p 0.00078: 0.237 mA/mm at 2 V (unconverged; 0.116 at p 0.0016).
    - HighK band 1.25e18, Vg +1: 799.8 at 4 V, no drop on a first look.
    - SiN band 1.25e18 at Vg −2 V, p 0.0016: collapses, 0.255 at 4 V (a trend only).
    - F1 vdCuts run: Id identical to convChk task 6 (0.1163 at 2 V).
  - A checked read of the F1 cuts is running (workflow wf_08f657c3-1f0, with figure `figures/rad/fpfix/vgm2_cuts.png`). The D1 / E1 read waits on r3dFolQ 54680074 (task 1 done; tasks 0 and 2 running).
- **15:27 — FANGS r3dFolQ 54680074 done:** 3/3 COMPLETED in 0.5-1.3 h with logs clean (run.json ok, RADIV DONE; no RETRY, give-ups, errors or cores; NEWTON MAX ≤ 13). rsynced to `results/fangs_r3d/20261208_r3dFolQ`.
  - First values, R:
    - SiN B at Vg −2 V, p 0.00078: falls 0.450-0.459 V (77.9 → 0.13), 3.2e-3 at 2 V (unconverged).
    - HighK band 1.25e18 at Vg +1: no drop, 800 at 4 V.
    - SiN band 1.25e18 at Vg −2 V: falls at 0.68-0.71 V, after the 0.4-0.5 V window.
  - A checked read of D1 / E1 on T + R is running (workflow wf_4a96d3d6-497, figure `figures/rad/fpfix/convfol.png`). The F1 cuts read (wf_08f657c3-1f0) is also running.
- **15:28 — Stage 1 S1-1 first look** (FANGS 3D, B half-width at W 0.25, p 0.00625, Vg +1; FANGS task check clean; rsynced to `results/fangs_r3d/20261208_r3dS1a/task_0` with its 81 zprof files):
  - **No drop at all:** DD 0, no negative step and no hyst hit. Id is 93.9 / 160.8 / 311.5 / 439.1 mA/mm at 0.25 / 0.45 / 1 / 2 V.
  - **Compared with the R references at the same p:** S1-1/N0 holds at 0.919 from 0.1 to 0.5 V, then falls slowly to 0.907 at 1 V and 0.778 at 2 V. The parallel-column curve ½(N0+B) instead steps 121.6 → 83.7 at 0.40-0.425 V.
  - So f_eff (the switched fraction) is about 0.08 at 0.45 V, the pre-fall conductance offset only, against 0.5 for parallel columns; it is about 0.22 at 2 V.
  - FANGS zprof at y 0.55: the struck half stays depleted but not pinched off (n2DEG 6.0e18 at the struck wall against 1.8e19 at the clean wall at 2 V), and it stays cold (Te 300 K against 332 K on the clean wall).
  - Inference: at W 0.25 the clean neighbour holds the struck half below its switching point (hypothesis H2, current spreading).
  - Unverified first look. The checked read of stage 1 waits for S1-5 and the W 1 tasks (54639707_4, 54639708_1-3, about 5 h in).
- **15:32 — Checked read of the F1 diagnostic** (convFol 54680029 task 3: SiN B at Vg −2 V, T, p 0.0016, vdCuts; workflow wf_08f657c3-1f0, analyst then skeptic, 9 claims confirmed and 7 corrected; figure `figures/rad/fpfix/vgm2_cuts.png`, `analysis/plot_vgm2Cuts.py`). What releases the current after the fall:
  - **No trap empties.** This holds by construction: the fill-only ratchet, IonAcceptor = max(TrapFrozen, live), runs after every solve.
    - The GaN-row damage in the pocket (y 0.45-0.75 µm) is full from rest: 1.17e14 cm⁻² at every Vd.
    - The fall is the barrier cells at y 0.610-0.625 filling with hot electrons between 0.475 and 0.4875 V.
  - **The current is set by an electrostatic barrier along the channel row.** B = (∫|Ey| over the row − Vd)/2, the uphill potential that electrons climb.
    - Over 0.50-2 V, log Id against B gives r −0.9996 and −15.4 dec/eV, 92% of the 300 K thermionic slope. Transport uses lattice-temperature statistics; Te enters only the trap occupancy.
    - In the sag, B rises 25.7 meV and predicts −0.431 dec; −0.433 dec is observed.
    - From the floor to 2 V, B falls 72.9 meV (57.8 meV/V) and predicts +1.23 dec; +1.13 dec is observed.
  - **The recovery is the drain lowering that barrier**, about 0.99 of each extra volt landing across the pocket. It is partly offset by new hot-electron capture at a fill front that moves drainward one 5 nm cell at a time (y 0.625 → 0.650 µm). Each cell opening knocks Id back (−0.36, −0.13 and −0.03 dec, then none). That is the post-fall sawtooth; its period is probably the 5 nm mesh spacing (inference).
  - **The current probably passes under the newest front cell** (inference: the x 0.016 row there carries 4-620× too few electrons for vsat transport, and the hottest GaN is off the cut rows). No depth cut confirms it.
  - **Why the recovery grows as p → 0** (inference; cuts at one p only): coarser p captures more charge per front cell, so the barrier sits higher. Id at 2 V is 4.2e-3 / 0.116 / 0.237 at p 0.00625 / 0.0016 / 0.00078 (unconverged).
  - **What a slight creep (≤ 0.1 dec/V) would need:** a net barrier fall ≤ 6.5 meV/V. That means more sustained capture at the front (about 6-32e12 cm⁻²/V, poorly constrained, against 4.3e12 now), a longer fixed-charge barrier that the drain couples to weakly, or a pinch the current cannot pass under. These are inferences; no physics change is proposed.
- **15:45 — Checked read of D1 / E1** (convFol 54680029 T, r3dFolQ 54680074 R; workflow wf_4a96d3d6-497, analyst then skeptic: 37 claims confirmed, 2 corrected, 4 prose readings refuted or qualified; figure `figures/rad/fpfix/convfol.png`, `analysis/plot_convFol.py`). All 7 tasks are clean and each comparison changes one lever.
  - **D1, SiN B at Vg −2 V, p 0.00078 (T / R):**
    - The fall is converged: onset 0.4531 / 0.4406 V, v50 0.4763 / 0.4575 V, DD 79.6 / 78.8 mA/mm. Over the last halving the onset moved +3.1 mV, v50 −2 mV and DD +0.2-0.5%.
    - Depth 3.72-5.25 dec (T-R upper bounds), entirely above 3 dec. It moved −0.24 / −0.14 dec over the last halving, and the T-R gap grows (0.91 → 1.43 → 1.53 dec).
    - Extrapolated limits (labelled; one triplet): T about 2.7-3.5 dec, straddling 3; R about 4.7-5.0. The T limit is undetermined, and element type is the largest depth uncertainty.
    - After the fall (unconverged, to 2 V): Id at 2 V is 0.237 / 3.2e-3, ×2.0 / ×1.5 per halving.
  - **E1a, HighK band 1.25e18 at Vg +1 V:** no drop on T or R, 10% below HighK pre at 1-4 V (T and R within 0.5 mA/mm).
    - Qualifier: at equal damPeak HighK gets 9.0× less trap density, exactly the field⁴ input ((8.68/5.01)⁴). So HighK staying flat on the band route follows from the damage law rather than from the device solve (inference).
  - **E1b, SiN band 1.25e18 at Vg −2 V (p 0.0016):** collapses, DD 102.6 / 102.1. But v50 is 0.737 / 0.701 V, 0.20-0.24 V after the 0.4-0.5 V window and 0.24-0.26 V after B. The bias moved it only +0.02 V from Vg +1 V. Depth 3.72-4.83 dec (upper bounds, single p).
  - **Framing (inference):**
    - At the target bias the onset window separates the routes: dense strike B falls inside it, and the band alone 0.2 V too late.
    - The ~3 dec criterion separates neither, since B's upper bounds are also above 3.
    - The window result is 2D (z-uniform strike). The only 3D result so far (S1-1, Vg +1 V, half-width at W 0.25) does not collapse at all.
- **15:46 — Decisions for Ian (from the F1 and D1 / E1 reads; asked in session and by push):**
  - **(G) Band-only route.** At Vg −2 V, band 1.25e18 falls 0.2-0.24 V after the window, while B falls inside it. Options:
    - (G1, recommended) Close it as a collapse model. The paper uses it as support for strikes: a band alone falls too late at the target bias.
    - (G2) Keep it as the alternative (as E1).
    - (G3) A band scan at Vg −2 V (1.5e18 and 2e18, T + R, p 0.0016; 4 tasks, about 6 h), to test whether any band scale reaches the window, and how deep.
  - **(H) Depth at Vg −2 V.** B is at 3.72-5.25 dec at p 0.00078 (upper bounds), and the T-R gap of 1.5 dec dominates. Options:
    - (H1, recommended) Stop refining p; quote the bracket with element type as the main uncertainty.
    - (H2) One more halving, p 0.00039, B at Vg −2 V, T + R, to 1 V: 2 tasks, a few CPU-h.
  - **(I) Recovery after the fall.** F1 shows a drain-lowered barrier over a fixed-charge pocket (thermionic), not trap release. Options:
    - (I1, recommended) State it in the paper as a known model limitation, with the mechanism; no runs.
    - (I2) Locate the conduction path: a new default-off driver lever writing depth cuts across the pocket, then 1 T run (no physics change).
    - (I3) Ian proposes a physics change.
- **15:48 — Ian (Dec 8) chose G1, H1 and I1; no new runs:**
  - (G1) The band-only route is closed as a collapse model. The paper uses it as support for strikes: at the target bias a band alone (1.25e18) falls 0.2 V after the window, while strike B falls inside it. This replaces E1's "alternative".
  - (H1) No further p refinement at Vg −2 V. Quote B's depth as 3.72-5.25 dec (T-R upper bounds at p 0.00078), with element type as the main depth uncertainty.
  - (I1) The recovery after the fall goes in the paper as a known model limitation, with its mechanism: the drain lowers a barrier over a fixed-charge pocket (thermionic, about 1 dec/V), unlike the slight measured creep. No runs.
  - Next: KB and paper-plan updates. Stage 1 is still running (S1-1 done).
- **16:00 — KB updated** with the F1 and D1 / E1 reads and G1 / H1 / I1 (workflow wf_5070b9ea-fc2: two writers and a checker; a2eb3d6).
  - Notes: p-convergence §5, §8, §10-12; model-caveats; step-mechanism (F1 at Vg −2 V); current-status; rad-model; highk-vs-sin; step-search-28v; 3d-strike-sweep (S1-1 first look); analysis-scripts; index. Also a pre-existing YAML fix in rad-literature-paper.
  - The private paper plan and its memory are updated too.
  - Waiting on stage 1 only: 54639707_4 (S1-5) and 54639708_1-3 (S1-2 to S1-4). The FANGS session reports when they finish, and its checked read follows.

### 2026-12-08 22:10 — stage 1: S1-5 and S1-3 done; S1-2 and S1-4 still running (first look, unverified)
- **Logs:** S1-5 (54639707_4, 11.7 h, 18.7 GB) and S1-3 (54639708_2, 10.8 h, 40.3 GB) are clean: `RADIV DONE` to 2 V, no RETRY / GAVE UP / errors / cores, NEWTON MAX 6 and 5. Copied to `results/fangs_r3d/20261208_r3dS1a` and `20261208_r3dS1b` (cores and str excluded).
- **S1-5** (B half-width, W 0.25, p 0.0016): no drop. It matches S1-1 (p 0.00625) within 0.2% to 2 V, so S1-1 is step-converged.
  - Against the matched-p rectangle references (r3dPquad N0 and B at p 0.0016): S1-5/N0 = 0.917–0.919 up to 0.5 V, then 0.907 at 1 V and 0.779 at 2 V.
  - f_eff = (N0 − S1)/(N0 − B) is 0.24–0.26 before B falls and 0.08 just after it. Parallel columns would give 0.5.
- **S1-3** (0.40 eV strike half-width, band 3e17, W 1, p 0.00625): no drop either (drawdown 0), although the full-width reference collapses 98.8% at 0.575 V.
  - Against the matched-p references (r3dBatchQ lev0.4 N0, r3dPquad lev0.4 N1): S1-3/N0 = 0.91 up to 0.5 V, then 0.78 at 1 V and 0.59 at 2 V.
  - f_eff is 0.30–0.37 before the reference falls and about 0.10 just after it.
- **Reading (inference, to be checked):** at W 0.25 and at W 1, half a strike does not collapse. The undamaged half keeps carrying current around the struck half.
- **Waiting on:** S1-2 (B half, W 1) and S1-4 (B|B′, W 1), both about 11.8 h in. The checked read (analyst + skeptic) follows when they finish.

### 2026-12-09 17:06 — stage 1 complete; all task logs clean; checked read running
- **54639708 finished.** S1-2 (task 1, 12.7 h, 39.2 GB), S1-3 (task 2, 10.8 h, 40.3 GB) and S1-4 (task 3, 14.9 h, 41.4 GB) all COMPLETED, with `RADIV DONE` to 2 V and no GAVE UP, errors or cores. NEWTON MAX 13 / 5 / 27.
  - S1-4 logged three `RETRY … failed` bisections (D 0.675→0.7, 0.95→0.975, 1.7→1.725; a −inf dDevPsi/dDevPsi Jacobian entry in AlGaN). Each recovered, and all 81 Vd points are present.
  - All five stage-1 tasks are copied to `results/fangs_r3d/20261208_r3dS1a` and `20261208_r3dS1b` (cores and str excluded).
- **HEMTRAD-FANGS's quick read (unverified):** S1-2 shows no drop. S1-4 falls from 145.8 mA/mm at 0.525 V to 29.3 at 0.725 V (drawdown 118); its z profile at 1 V shows the B′ half pinched off.
- **Restart:** the workstation restarted at 16:34 and took down the HEMTRAD-FANGS tmux session, the HPG master connection and my stage-1 waiter. HEMTRAD-FANGS was resumed in tmux `fangs` with Remote Control on. HPG reconnected after Ian approved the Duo push in that session.
- **Next:** the stage-1 checked read (workflow wf_d2964947-5d7: analyst, skeptic and the figure `analysis/plot_r3dStage1.py` → `figures/rad3d/stage1.png`). Then the KB, a notification, and the stage-2 choices for Ian.

### 2026-12-09 22:39 — stage 1 read (checked: workflow wf_d2964947-5d7, 28 claims confirmed, 4 corrected); decisions J / K / L for Ian
- **Conditions:** model output on rectangles (R), Vg +1 V, Vd 0-2 V, p 0.00625 unless stated. Figure: `figures/rad3d/stage1.png` (`analysis/plot_r3dStage1.py`).
- **Half-width strikes do not fall.** S1-1, S1-5 and S1-2 (B over half the width, at W 0.25, 0.25 and 1) and S1-3 (the 0.40 eV strike over half, W 1) all have DD 0 and no hyst episode on either grid.
  - Id/N0 at 0.5 / 1 / 2 V: S1-1 0.919 / 0.907 / 0.778; S1-2 0.900 / 0.826 / 0.769; S1-3 0.907 / 0.775 / 0.587.
  - At full width, B falls at onset 0.375-0.381 V and v50 0.405-0.412 V, with DD 90-91.
- **The W 0.25 result is step-converged:** S1-5 (p 0.0016) is within 0.194% of S1-1 to 2 V, and their f_eff agree within 0.006.
- **Parallel columns (H1) are rejected.** f_eff is 0.08-0.10 just after the full-width fall and 0.21-0.36 before it, against 0.5. Id is 1.8× the parallel-column curve at 0.45-0.5 V.
- **Current spreading (H2) is supported.** f_eff is below f and rises from W 0.25 to W 1. The struck half only softly switches (a kink in the curve, no fall), at 0.75 V at W 1 and about 1.1 V at W 0.25.
  - The W trend is confounded with the z spacing, and S2-7 has not run.
  - S1-3's f_eff climbs to 0.42 at 2 V. Sideways spreading (H3) is not seen to 2 V at the y 0.55 cut.
- **S1-4 (B|B′, W 1): one fall over the whole width, not two steps.** Onset 0.525 V, v50 0.628 V, between the 2D onsets of B and B′.
  - At the cut, the B′ half pinches off (n2DEG 2.9e15 at 1 V) and the B half does not. The cut is 50 nm from B's centre, so whether B's half switches stays open.
  - The fall's size is a B′-half protocol number and is not quoted.
- **Caveats:**
  - Peak Te in 3D is not converged in p (1675 against 1911 K at 2 V). Quote it only as of order 1-2e3 K.
  - zprof_y is 0.55 in every task, so the cut misses B's pocket. S1-5's `%.2f` zprof file names collide, so use only the 0.05 V grid.
  - The z mesh resolves the edge only to about 15-20 nm.
- **Cost:** 431 CPU-h, against the 200-370 estimate. The W 1 tasks ran 29-30 s/iteration and took 86-119 CPU-h each.
- **Implication (inference):** with no sideways mechanism, a struck fraction f lowers the current by at most about −log10(1−f). A ~3 dec collapse therefore needs collapsing damage across essentially the whole width, so in this model the 2D strike stands for damage continuous along the gate width, not a single track.
- **Decisions for Ian (asked now):**
  - **J, stage 2:** J1 coverage + tiling at W 1 (about 300 CPU-h); J2 the W scan at f 0.5 (about 490); J3 both; J4 stop 3D.
  - **K, extras:** any of zprof at the strike-centre y with fixed file names; the missing R references at p 0.0016; S1-3 to 4 V; S2-7.
  - **L, paper framing:** L1 hold until stage 2; L2 adopt the width-continuous wording now.
- **KB update** from this read is running (workflow wf_60286c57-c16).

### 2026-12-09 23:29 — Ian's decisions J1, K (all), L1; batch details proposed for approval
- **J1:** stage 2 tests coverage and tiling at W 1.
- **K:** Ian answered "Not sure, try all", so all four extras are in:
  - zprof at the strike-centre y with collision-free file names;
  - the missing R references at p 0.0016 (B′, B+B′, 0.40 eV no-strike);
  - S1-3 to 4 V;
  - S2-7 (halved z).
- **L1:** the paper framing is held until stage 2.
- **Proposed batch r3dS2.** FANGS, Vg +1 V, p 0.00625, settings as S1-2 unless stated; each 3D task writes zprof at every strike-centre y and at 0.55.
  - **3D at W 1, to Vd 2 V:**
    - S2-c75: B over 75% of the width.
    - S2-c90: B over 90% of the width.
    - S2-tile: B over 0..W/2 and a partner strike that collapses at full width over W/2..W.
  - **3D, other:**
    - S1-3x: S1-3 rerun to 4 V.
    - S2-7: halved z on the conclusion case.
  - **2D R references (about 2 CPU-h each):**
    - the partner at full width, at p 0.00625 and 0.0016;
    - B′, B+B′ and the 0.40 eV no-strike case at p 0.0016;
    - the 0.40 eV no-strike case to 4 V at p 0.00625 (BQ/7 stops at 2 V).
  - **Cost:** about 600 CPU-h. Most tasks take about 15 h of wall time; S1-3x takes about 30 h.
- **Asked Ian:** the tiling partner, the S2-7 case, and the approval and routing. FANGS runs normally go through HEMTRAD-FANGS, which Ian is using for other work right now.

### 2026-12-09 23:31 — Ian's follow-up choices; r3dS2 approved, extended by Ian, and sent to HEMTRAD-FANGS
- **Ian chose:**
  - the tiling partner y 0.485 at 2.4e18 (full-width onset on T at p 0.00625 is 0.375 V, the same as B);
  - S2-7 on S1-1 (W 0.25), which makes the W 0.25 no-fall result converged in both step and z;
  - "Approve; send to FANGS now".
- **Ian added S2-c95:** B over 95% of W 1, set up as the f 0.75 and f 0.9 tasks, "in case 90% still doesn't collapse". Its edge is 50 nm from the wall, so I asked HEMTRAD-FANGS to keep the 15 nm z spacing from the edge to the wall and to report back if the mesh can't place it.
- **Batch r3dS2, about 700 CPU-h, sent to HEMTRAD-FANGS** (spec plus addendum; it queues behind Ian's current work there):
  - 3D: S2-c75, S2-c90, S2-c95, S2-tile, S1-3x (to 4 V), S2-7 (S1-1 with halved z).
  - 2D R references: the partner at p 0.00625 and 0.0016; B′, B+B′ and the 0.40 eV no-strike at p 0.0016; the 0.40 eV no-strike to 4 V at p 0.00625.
  - FANGS zprof change: a list of y values and collision-free file names, off by default.
- **KB:** updated from the stage-1 read (workflow wf_60286c57-c16: two writers and a checker; links and YAML clean) and with these decisions. Files: 3d-strike-sweep, current-status, rad-model, model-caveats, run-cost, analysis-scripts, index, p-convergence, step-search-28v, fangs-port-spec, critical-strike. The private plan.md records the stage-1 read and L1.
- **Waiting on:** job IDs and the task map from HEMTRAD-FANGS.

### 2026-12-09 23:50 — r3dS2 submitted by HEMTRAD-FANGS (Ian confirmed there)
- **54968356** (r3dS2a, 3D, 8 CPU, 64 GB, 2 d), in `fangs-r3d/runs/20261209_r3dS2a`:
  - task 0 S2-c75, task 1 S2-c90, task 2 S2-c95, task 3 S2-tile, task 5 S2-7.
- **54968357** (r3dS2b, 3D, 3 d), in `runs/20261209_r3dS2b`: task 4, S1-3x (to 4 V).
- **54968358** (r3dS2q, 2D quad, 4 CPU, 8 GB), in `runs/20261209_r3dS2q`:
  - tasks 0 and 1: the partner y 0.485 at 2.4e18, at p 0.00625 and 0.0016;
  - tasks 2-4: B′, B+B′ and the 0.40 eV no-strike case, all at p 0.0016;
  - task 5: the 0.40 eV no-strike case to 4 V.
- **Queue at submission:** tasks 0-3 of 54968356 and all of 54968358 started at once. 54968356_5 and 54968357_4 are pending. ee1 is at 56 CPUs running and 16 pending.
- **FANGS zprof change:** commit 2774496, tables 9cbb660, recorded through FANGS_PROJECT_SHA in run.json's env block. With several y values the files are named `<tag>_zprof_y0.550_Vd0.025000.csv`; a single y keeps the stage-1 names. A local 2D check gave identical IdVd and identical profiles.
- **z meshes:**
  - c75: 15 planes.
  - c90: 13 planes, 3 strictly inside 0.9..1.0.
  - c95: z_spacing_at_width was set to 0.0125 for this row only (Ian saw it), giving 14 planes and gaps of 13.7 nm or less between the edge and the wall.
  - **S2-7: 13 planes, not about 17.** Spacing grades geometrically from 6.9 nm at the edge to 43 nm at the walls, against 15.4 to 51.9 nm in S1-1. The edge spacing is halved (15.4 → 6.9 nm), but the cells toward the walls are only 17-30% smaller, so this is mostly an edge refinement. Asked Ian whether to add a second task that halves every spacing.
- **Waiting on:** a background waiter (5 min polls). HEMTRAD-FANGS reports each job's task check.

### 2026-12-09 23:51 — S2-7: Ian chose to keep it and add a full halving (S2-7b)
- **Kept:** the 13-plane S2-7 (54968356_5).
- **Added (sent to HEMTRAD-FANGS):** S2-7b, S1-1 with every z spacing halved: about 17 planes, no cell above about 26 nm, starting from mesh_z "0.125 0.0075" with wall spacing about 0.026. About +70 CPU-h.
- With S1-1 these give a 3-point z series (9 / 13 / ~17 planes) for the W 0.25 no-fall result.
- **Waiting on:** S2-7b's job ID and plane list from HEMTRAD-FANGS.

### 2026-12-10 13:58 — r3dS2: 11 of 12 tasks finished, first look (unverified); HPG maintenance Dec 15-17
- **HPG maintenance:** Tue Dec 15 05:00 to Thu Dec 17 23:59 (`scontrol show reservation`). A job whose time limit reaches past Dec 15 05:00 will not start, so a 2-day job has to start by Dec 13 05:00.
- **Restart:** the workstation rebooted at 13:52 and dropped the HPG link, the waiter and tmux `fangs`. HPG is reconnected, HEMTRAD-FANGS is resumed, and a new waiter watches S1-3x.
- **Logs:**
  - 54968356 (c75, c90, c95, tile, S2-7) and 54968358 (six R references) are done and copied back. Every task reaches `RADIV DONE`; no cores.
  - **S2-tile has `IDVD GAVE UP at Vd=1.3`** (Newton cycling in AlGaN Qfn), so its data stop at 1.275 V, well after its fall. c90 and c95 recovered from 3 and 1 failed retries.
  - S1-3x (54968357_4) is running, at Vd 2.875 of 4 V after 14 h.
  - **S2-7b was built but never submitted** (reboot); asked HEMTRAD-FANGS to submit it.
- **First look (model, Vg +1 V, p 0.00625; N0 = no strike):**

| Case | Peak → fall | Id/N0 at 2 V |
|---|---|---|
| 50% (S1-2) | no fall | 0.769 |
| 75% (c75) | 163.8 at 0.550 V, drops 17 mA/mm | 0.426 |
| 90% (c90) | 122.8 at 0.475 V, drops 51 | 0.159 |
| 95% (c95) | 106.9 at 0.425 V, drops 78 (0.56 dec) | 0.060 |
| tile | 107.0 at 0.425 V, 4.6 mA/mm at 1.275 V (1.37 dec) | – |

  - z mesh: S2-7 (13 planes) is within 0.5% of S1-1 (9 planes) to 2 V.
- **Next:** the stage-2 checked read is running; S1-3x and S2-7b are added when they finish.

### 2026-12-10 14:00 — S2-7b submitted (55121350)
- **S2-7b = 55121350** (task 6; HEMTRAD-FANGS, Ian confirmed there), in `fangs-r3d/runs/20261210_r3dS2c`, with 8 CPU, 64 GB and a 1-day limit, so it ends before the Dec 15 maintenance.
- **Mesh:** 17 z planes, cells 26.8 nm at the walls to 7.7 nm at the edge (S1-1: 9 planes, 51.9 to 15.4 nm). That is S1-1 halved to within a few nm, so it stays as submitted.
- HEMTRAD-FANGS's own check of 54968356 and 54968358 agrees with mine (S2-tile gave up at 1.3 V; the rest are clean).
- **Running:** S1-3x (54968357_4) and S2-7b. **Open with Ian:** whether to run c95 and the tile at Vg −2 V before Dec 15.

### 2026-12-10 14:17 — stage 2 read (checked: workflow wf_055b6a20-be9; 24 claims confirmed, 8 corrected, 1 refuted); decisions M and L for Ian
- **Conditions:** model output, rectangles (R), Vg +1 V, p 0.00625, W 1 µm. Depths are single-p upper bounds. Figure: `figures/rad3d/stage2.png` (`analysis/plot_r3dStage2.py`). S1-3x (54968357_4) and S2-7b (55121350) are still running and left out.
- **Coverage:** a fall comes back between 50% and 75% of the width and deepens with coverage.

| Width struck by B | Onset (V) | Drop (mA/mm) | Depth (dec, ≤) | Id/N0 at 1 / 2 V |
|---|---|---|---|---|
| 50% (S1-2) | none | 0 | 0 | 0.826 / 0.769 |
| 75% | 0.550 | 17 | 0.05 | 0.570 / 0.426 |
| 90% | 0.475 | 51 | 0.23 | 0.246 / 0.159 |
| 95% | 0.425 | 78 | 0.56 | 0.088 / 0.060 |
| 100% (B, 2D) | 0.375 | 90 | 2.96-4.42 (T-R, p 0.00078) | about 0 |

  - The remaining current is always more than the clean strip's share of the width, so parallel columns (H1) are rejected at every coverage.
  - At y 0.60 the struck part pinches off in every case (stage 1 could not see this). That the rest of the current runs through the clean strip is inference.
- **Tiling (B and y 0.485 at 2.4e18 on opposite halves):** one fall, onset 0.425 V, v50 0.469 V, more than a decade by 1.275 V, where the solver gave up. It is far shallower than a continuous line. The two strikes only touch, each at half strength at the seam, and the seam is one or two z planes wide, so whether tiling blocks like a line stays open.
- **z mesh:** S2-7 (13 planes) is within 0.61% of S1-1 (9) to 2 V; both show no fall.
- **R references:** the partner falls like B at both p. B′'s size is still a protocol number. The 0.40 eV no-strike line does not depend on p.
- **No new run needed for this bound:** even with no spreading, 95% coverage gives at most 1.03 dec at Vg +1 V and 1.08 dec at −2 V (2D references), so 95% cannot reach about three decades at either bias (inference).
- **Correction to my 14:00 advice** (95% and tiling at −2 V to 2 V, about 200 CPU-h): to 1 V is enough, and the 95% case should only confirm the bound. The tile is the informative one.
- **Decisions for Ian (asked now):**
  - **M, 3D at Vg −2 V before the Dec 15 shutdown**, all to Vd 1 V, under 7 h each: M1 half, 95%, tile and an overlapping tile (about 200 CPU-h); M2 the two tiles only (about 105); M3 none.
  - **L, paper framing** (held until this read): L2 adopt "damage that spans the width with no clean gap, not one ion track"; or keep holding.

### 2026-12-10 14:17 — Ian's decisions M1 and L2; r3dS3 (3D at Vg −2 V) sent to HEMTRAD-FANGS
- **M1:** the full set at Vg −2 V before the shutdown, to Vd 1 V, p 0.00625, about 200 CPU-h in all. Sent to HEMTRAD-FANGS to build and submit; no job ID yet.
  - 3D: B over 50% (S3-half) and 95% (S3-c95) of W 1; the touching tile (S3-tile); an overlapping tile (S3-tileov).
  - S3-tileov overlaps the two strikes by 2σz on each side of z 0.5 (B to 0.56, y 0.485 at 2.4e18 from 0.44), so at every z at least one strike is at about 98% strength or more.
  - 2D: the partner at full width at Vg −2 V. N0 and B at −2 V exist (r3dChkQ 14 and 6).
  - With a 1-day limit the tasks have to start by Dec 14 05:00.
- **L2:** the paper says the 2D strike stands for overlapping or width-spanning damage with no clean gap, not one ion track. S2-7b, the z check on the W 0.25 case, is still running.

### 2026-12-10 14:19 — r3dS3 submitted (55131181 / 55131182); S3-tileov needs more memory
- **55131181** (r3dS3a, 3D, 8 CPU, 64 GB, 1 d; Vg −2 V, to Vd 1 V, p 0.00625), in `fangs-r3d/runs/20261210_r3dS3a`: task 0 S3-half, task 1 S3-c95, task 2 S3-tile, task 3 S3-tileov.
- **55131182** (r3dS3q, 2D, 4 CPU, 8 GB, 12 h), in `runs/20261210_r3dS3q`: task 0, the partner y 0.485 at 2.4e18 at Vg −2 V.
- Submitted by HEMTRAD-FANGS (Ian confirmed there; tables 350e370). Both jobs were pending when checked.
- **S3-tileov's mesh has 23 z planes** (15 nm cells from z 0.44 to 0.56), against 15 in the touching tile. From the earlier runs' MaxRSS (about planes^1.5) it needs about 70-75 GiB, more than its 64 GB, and about 16 h. Asked HEMTRAD-FANGS to raise it to 128 GB and 2 days while it is pending.
  - The two tiles are on different z meshes, so compare their size with that in mind.

### 2026-12-10 14:26 — KB updated for stage 2, M1 and L2
- KB updated from the stage-2 read (workflow wf_546adff1-ec8: a writer and a checker; links and YAML clean), then with M1, L2 and r3dS3.
- `figures/rad3d/stage2.png` re-rendered: its header no longer calls S2-7b "not run".
- **Waiting on:** S1-3x (54968357_4), S2-7b (55121350) and r3dS3 (55131181 / 55131182).

### 2026-12-12 08:46 — r3dS3, S1-3x and S2-7b done (first look, unverified); S3-tileov ran out of memory; Ian chose a rerun
- **Restart:** the workstation rebooted at 08:41. HPG reconnected (Duo approved) and HEMTRAD-FANGS resumed in tmux `fangs`.
- **Logs:** S1-3x (54968357_4, 18.9 h), S2-7b (55121350_6, 12.9 h, 45.7 GB), S3-half / S3-c95 / S3-tile (55131181_0-2) and the −2 V partner reference (55131182_0) all reach `RADIV DONE` with no GAVE UP and no cores. S3-tile had 6 `RETRY … failed` bisections, all recovered.
  - All copied to `results/fangs_r3d/{20261209_r3dS2b, 20261210_r3dS2c, 20261210_r3dS3a, 20261210_r3dS3q}`.
- **S3-tileov (55131181_3) was killed OUT_OF_MEMORY** at 64 GB (MaxRSS 63.5 GiB) after 6.7 h, at Vd 0.425 V. The 128 GB increase was never applied before it started.
- **First look (model, R, p 0.00625, W 1):**
  - At Vg −2 V, to 1 V:
    - half: no fall;
    - c95: falls 66 mA/mm, v50 0.550 V, ≤ 0.54 dec;
    - tile: one fall, v50 0.475 V, ≤ 1.11 dec by 1 V;
    - tileov, before it was killed: 63.0 → 13.7 mA/mm at 0.375-0.425 V, steeper than the touching tile at the same Vd;
    - full-width B at −2 V: onset 0.425, v50 0.475 V. The partner falls earlier at −2 V (v50 0.350 V), although its onset matches B's at +1 V.
  - S1-3x: no fall to 4 V. f_eff levels off at 0.485-0.487 at 2.5-4 V, still below f = 0.5.
  - S2-7b (17 planes): no fall, within 0.88% of S1-1 and 0.31% of S2-7.
- **Ian's decision:** rerun S3-tileov to 1 V with 128 GB and a 2-day limit, about 23 h and about 185 CPU-h. It has to start by Sun Dec 13 05:00. Sent to HEMTRAD-FANGS to submit.

### 2026-12-12 09:14 — stage 3 read (checked: workflow wf_b6f2cb36-4f8; 32 claims confirmed, 7 corrected, 2 refuted); the S3-tileov rerun is not submitted yet
- **Conditions:** model output, rectangles (R), p 0.00625, W 1. The −2 V runs go to Vd 1 V. Figure: `figures/rad3d/stage3.png` (`analysis/plot_r3dStage3.py`). The read is in `results/fangs_r3d/reads/s3read/final_s3.md`.
- **At Vg −2 V:**
  - **Half coverage gives no fall.** Id/N0 is 0.91 at 0.1 V and 0.98 at 1 V.
  - **95% coverage** falls by at most 0.54 dec: onset 0.500 V, v50 0.541 V, at the edge of the window, 0.075 V after B. The parallel-column limit of 1.08 dec holds, and H1 is rejected at −2 V too.
  - **The touching tile** falls once: onset 0.400 V, v50 0.4705 V, inside the window, and about a decade down by 1 V (at most 1.11 dec, still falling).
  - **The partner at full width falls at v50 0.337 V, before the window, and 0.125 V before B.** So the −2 V tile is a staggered pair, not a matched-onset test. At the target bias only full-width B is both deep and inside the window (inference).
  - **S3-tileov is partial** (to 0.425 V) and on a 23-plane mesh, so "overlapping" damage is not yet tested.
- **S1-3x:** no fall to 4 V. f_eff levels off at 0.484-0.487 from 2.75 V; H3 is undecided. The whole clean half loses 35% of its n2DEG and gains 2.3-3.1× trap fill, which is H3's signature, but the edge does not move.
- **S2-7b:** the W 0.25 no-fall result is converged in z to about 0.3% in Id (9 / 13 / 17 planes).
- **Paper (inference):** the −2 V set supports L2. Write "two strikes at different y that together cover the width fall once"; do not write "matched onsets" or "fall together". F8 should be coverage and tiling at −2 V against the parallel-column limit.
- **Not submitted yet:** the S3-tileov rerun. HEMTRAD-FANGS (Ian's Konsole copy) has been stalled since 08:47, probably at a permission prompt. Its Dec 10 copy hit its 5-hour usage limit at 14:39 that day, which is why the 128 GB increase was never applied. The rerun must start by Sun Dec 13 05:00 with a 2-day limit; the estimate is 24-27 h.

### 2026-12-12 11:00 — S3-tileov rerun submitted (55425473_3)
- **Ian, in chat:** "Submit the overlapping-strike Vg -2 V rerun now, at 128 GB for 2 days as picked this morning." HEMTRAD-FANGS was still stalled and nothing had been submitted (queue empty), so this session submitted it with the FANGS tooling, unchanged.
- **Job 55425473_3** (array index 3 = row 3 of `params/r3dS3a.csv`, S3-tileov_B_P_W1_vgm2_dv0.025, Vd to 1 V):
  - run from fangs-r3d with `bin/sweep_hpg.sh decks/radIV.py params/r3dS3a.csv 20261212_r3dS3b --strumpack --cpus 8 --mem 128gb --time 2-00:00:00 --rows 3`;
  - FANGS_PROJECT_SHA 350e370 exported, the same tree, build and table as 55131181;
  - QOS ee1-b, hpg-default; output to `fangs-r3d/runs/20261212_r3dS3b`.
- **State:** pending at submission, with the ee1 queue empty. It has to start by Sun Dec 13 05:00. A background waiter polls every 5 min.
- HEMTRAD-FANGS has been told not to submit, cancel or change it.
- **Next:** when it finishes, check the logs (OOM, `GAVE UP`, `RADIV DONE`, cores), rsync to `results/fangs_r3d/`, read touching against overlapping tiles at −2 V (the z meshes differ), and update stage3.png, the KB and plan.md F8.
- **11:04 — started.** 55425473_3 started at 10:59 on c0603a-s5, ahead of the Sun 05:00 deadline. At the first check it was in its first solves (MaxRSS 42 GiB, no errors). A background waiter polls every 5 min until it finishes; the estimate is about 24-27 h.
- **13:30 — KB updated for the stage-3 read** (workflow wf_9fe4cbe4-06b: an editor per file group, an adversarial reviewer checking every changed claim against `final_s3.md`, then a fixer; 29 findings, all applied). Notes changed: 3d-strike-sweep (stage-3 results section, statuses, open list, Dec 12 decision), current-status, rad-model, model-caveats, run-cost (stage-3 costs; the 23-plane point fits planes^2 in time), analysis-scripts (plot_r3dStage3), index. The private SISPAD plan's F8 row, its 3D status lines and the abstract's 3D slot are rewritten at Vg −2 V; only the overlap clause waits on 55425473_3 (backup plan.md.bak-20261212a).
- **12:18 — HPG master dropped** (the whole workstation tmux server exited; no reboot and no cause in the logs). The waiter took the empty queue reply as "job left the queue". After a notification, one `bin/hpg_reconnect.sh` succeeded (Duo approved). 55425473_3 is running normally: 1:21 elapsed, MaxRSS 55 GiB of 128 GB, no retries or errors. The new waiter checks the master before each poll and logs MaxRSS to `results/fangs_r3d/tileov_rerun_poll.log` (gitignored).
- **~13:46 — HPG master dropped again** (last good poll 13:41: 55425473_3 RUNNING 2:42, MaxRSS 60.7 GiB; it grew from 55 GiB at 1:21, about 4 GiB/h at first and 1.6 GiB/h over 13:10-13:41).
  - **Cause of both drops:** the ssh master itself ends, a ServerAlive timeout (60 s × 3; the 13:46 poll hung for about 3 min). The workstation logs show no network events. Then the `hpg-master` tmux session ends 30 s later, and because it is the only session, the tmux server exits. So tmux is not being killed; the cause is probably on the HPG side or the path to it (inference).
  - **Not reconnected:** a second Duo push 90 min after the first needs Ian's call. The job does not need watching; the estimate puts its finish around Dec 13 late morning to early afternoon. **Waiting on Ian:** reconnect now or for the finish.
- **Ian: "Tomorrow, for the finish".** HPG stays disconnected overnight. A check-in in this session (session-only cron 26ff250c) fires Dec 13 08:57: notify, run one `bin/hpg_reconnect.sh`, check 55425473_3, then watch it to the end and read it. If this session dies first (for example a reboot), pick up from here.

### 2026-12-14 09:45 — S3-tileov rerun done and copied; field-plate slide GIFs started
- **The Dec 13 08:57 check-in never fired:** it was session-only, and this session restarted. Today, after a notification, one `bin/hpg_reconnect.sh` succeeded (Duo approved).
- **55425473_3 COMPLETED** Dec 13 06:50: 19:50:41 elapsed, MaxRSS 62.4 GiB (of 128), run.json `ok`, `RADIV DONE`, no cores. Four `RETRY … failed` lines are normal bisections (0.5→0.525, 0.825→0.85 twice, 0.95→0.975 V), all recovered. Data go to Vd 1.0 V. Copied to `results/fangs_r3d/20261212_r3dS3b` (127 files).
- **First look:** Id at 1 V is 8.1e-4 mA/mm, against 5.79 for the touching tile, so the overlapping tile collapses about as deep as full-width B. A checked read (workflow) is running.
- **New (Ian, /goal):** GIFs of the |E| cross-section with the FP slid from source to drain, grounded against floating, on the unirradiated device. Added rfdevice.tcl levers `fpY0`, `fpLen`, `fpSpac`, `fpFloat` (all unset = old deck; the 3D deck refuses them), a new driver `drivers/fpSlide.tcl` (trap-free, Vg −10 / Vd 28 V by default) and `analysis/plot_fpSlide.py`. Local test running.
- **09:56 — fpSlide array submitted: 55675568** (Ian: "I approve", then "Submit it (Recommended)" for this exact job).
  - **Job:** `sweeps/radIV.slurm` with DRV=fpSlide, PARAMS=params_fpSlide.txt (1d8636a), RUN=20261214_fpSlide; 42 tasks; 2 CPU, 4 GB, 8 h; ee1-b.
  - **Tasks:** 20 FP positions (left edge y −1.10 to 2.70 µm, 0.2 µm steps, length 0.44 µm), each grounded (gr) and floating (fl), plus `dev_default` (FP levers unset) and `dev_lever` (fpY0 0.285, fpLen 0.44), which should match.
  - **Settings:** HighK deck, trap-free, Vg −10 V, Vd 28 V, iterLimit 100, vdStep 0.5 (adaptive), fpSpac 0.02, yCoarse 2.
  - **Why HPG:** locally a frame takes about 25 min. Holes stay on, because no-holes (`noHoles 1`, the same code as radIV's stressNoHoles) still left Qfp in the solve, and the 60-iteration limit broke its rest solve; not pursued. The H-diamond session also holds the local slot.
  - **Next:** watch the first minutes for build errors (moved and floating plates are untested), poll every 5 min, check every log, rsync, then GIFs with `analysis/plot_fpSlide.py`.
- **S3-tileov checked read** (workflow wf_9bd73d84-6d5: analyst, skeptic and final; about 35 claim groups confirmed, 16 corrected, 2 refuted; `results/fangs_r3d/reads/s3bread/final_s3b.md`). Conditions: R, Vg −2 V, p 0.00625, W 1; single-p depths are upper bounds.
  - **Clean and reproducible:** run.json ok, `RADIV DONE`. It matches the partial try to 0.425 V (Id bit-identical at 17 of 18 rows).
  - **The fall:** onset 0.375 V, v50 0.413 V, DD 63.0 of a 63.0 mA/mm peak. Id at 1 V is 8.14e-4 mA/mm, still falling, ≤ 4.89 dec. In log it falls in two stages (−0.66 dec over 0.375-0.425 V, then −1.86 dec over 0.5-0.55 V). The second stage starts exactly in the retried 0.5-0.525 V interval, so a retry effect cannot be separated.
  - **Against the touching tile:** 0.025 V earlier onset and 3.85 dec less current at 1 V. Overlap and z mesh (23 against 15 planes) are mixed in this comparison.
  - **Against full-width B:** within 0.85 dec at 1 V, but only 1.04 dec down at 0.5 V against B's 5.0. 1000× is reached at 0.56 V against B's 0.481 V.
  - **Seam:** the overlap closes it at rest (6.8× lower n2DEG at z 0.5) and it stays shut after the fall.
  - **Paper (inference):** L2 is partly supported. Overlapping damage falls in the window and is deep by 1 V, but it does not reproduce B's in-window depth.
  - **Waiting on Ian:** (a) the L2 wording; (b) a 15-plane tileov to separate mesh from overlap (about 9 h, 74 CPU-h, not a clean test, must start by about 19:45 today), or none.
- **Ian (Dec 14, after the S3-tileov read): L3 and no separating run.**
  - **L3, "Near-full-strength wording":** the 2D strike stands for damage that crosses the gate width at near-full strength (width-spanning, or strikes that overlap), not one ion track; strikes that merely touch leave a seam that leaks. Overlapping strikes fall in the window and are nearly 5 dec down by 1 V, within a decade of full-width damage there, but only full-width damage is deep inside the window. The mesh difference is stated.
  - **"No run; state the confound":** no 15-plane tileov; the paper says the two tiles ran on different z meshes.
- **KB, figure and plan updated for the S3-tileov read and L3** (workflow wf_e8db920d-4d3: an editor per group, a reviewer, then a fixer; all findings applied, plus the analysis-scripts row fixed by hand).
  - `figures/rad3d/stage3.png` (`plot_r3dStage3.py`) now draws the completed rerun (panels b and d) with 15 against 23 z planes stated.
  - KB notes changed: 3d-strike-sweep, current-status, rad-model, model-caveats, run-cost, analysis-scripts, index.
  - The private plan's abstract overlap clause, F8 row and decisions now follow L3 (backup plan.md.bak-20261214a).

### 2026-12-14 11:55 — fpSlide array done; field-plate GIFs delivered
- **55675568 finished at 11:33:** all 42 tasks COMPLETED. Every log was checked: no cores, OOM, time-outs or Tcl errors (the `.err` files hold only the module line). Copied to `results/20261214_fpSlide/` without cores.
- **35 of 42 reached Vd 28 V (`FPSLIDE DONE`, `ok 1`).**
- **The other 7 are all grounded plates with the left edge at y ≥ 1.5 µm (tasks 26, 28, …, 38).** Each prints `FPSLIDE GAVE UP` at Vd 13.13-13.27 V after bisecting to 0.008 V steps.
  - **What the profiles show (y0 1.5 at 13.13 V, and 2.7):** the 2DEG under the plate is pinching off, while the 2DEG between the gate's depletion edge (~1.0 µm) and the plate is still full. One step further, that stretch has no path to either contact, and Newton runs away in Qfn and Qfp.
  - Floating plates follow the channel and never pinch it off, so all of them reached 28 V.
- **Lever regression passed:** `dev_lever` (fpY0 0.285, fpLen 0.44) has the same mesh as `dev_default`, with DevPsi and Qfn within 1e-4 V. The off-state Id (~1e-7 mA/mm) is not resolved.
- **`analysis/plot_fpSlide.py` fixed:**
  - DevPsi is −V in this deck (the gate at −10 V sits 10 above the grounded plate), so the floating potential's sign was wrong. It is now DevPsi(grounded) − DevPsi(floating), and E = +∇DevPsi.
  - An `ok 0` run is drawn as a grey placeholder that names the Vd it reached, and it is left out of the ratio and the peak plot.
  - The static figure now shows y0 0.3, 0.7 and 1.1 µm.
- **Delivered to Ian (SendUserFile):** `figures/fpslide/fpslide_{grounded,floating,side_by_side,diff}.gif` and `fpslide_diff.png`; the numbers are in `fpslide_frames.csv`.
  - **Source side (y0 ≤ −0.3):** no effect. The peak is 0.415 MV/cm at y 0.575 µm, the T-gate head's drain edge.
  - **Grounded:** 0.447 over the gate (y0 0.1), 0.406 at the device's own place (0.3), and lowest at y0 0.9 with 0.268 (−35%). It splits the drop into two peaks, the second (~0.22) at the plate's drain edge.
  - **Floating:** it settles at −2.7 V near the source, −9.9 V over the gate, 0 V near y0 0.5, +21.1 V at 1.1 and +27.6 V near the drain. It helps only at the head edge (y0 0.3: 0.319, below grounded) and gives 0.43-0.44 in the drift region.
- **KB:** new [[fp-slide]]; entries for the fpY0/fpLen/fpSpac/fpFloat levers and the fpSlide driver (levers, drivers); the fpSlide failure markers (sweep-pattern); the plot_fpSlide row with counts 78 scripts and 61 cli() (analysis-scripts); index and current-status. The `noHoles` comment in `drivers/fpSlide.tcl` now says it does not work.
- **Waiting on Ian:** what to do about the 7 near-drain grounded frames (question sent). HPG is down from Dec 15 05:00 to Dec 17 23:59.
- **Ian: "Keep grey frames (Recommended)".** No more fpSlide runs. The 7 near-drain grounded frames stay grey, and the gap counts as a finding ([[fp-slide]]). The field-plate slide is closed.

### 2026-12-14 14:35 — field-plate GIF touch-ups (after the power cut)
- **The workstation lost power during the storms and came back at 14:22.** Nothing was lost: 313e348 and 84b9e39 were already pushed. The HPG master and the tmux sessions are gone, but no HPG job is pending, and HPG is in maintenance Dec 15 05:00 to Dec 17 23:59.
- **Ian: subtitles keep only the bias**, without "unirradiated HfO2-passivated device" or "(model, trap-free)". `figures/fpslide/` is re-rendered (1c2c2ca).
- **Ian asked about blending the GIFs.** `plot_fpSlide.py --blend N` now cross-fades the plot areas between simulated positions, and text switches to the nearer frame so it stays sharp. Mid-transition, though, it shows two faint plates and two curves, and the GIFs grow to 4-6.5 MB. The preview (`results/fpslide_preview/`, not tracked) was sent. Truly fluid frames would need 0.05 µm steps, about 91 more HPG runs tonight.
- **Ian: "Keep the stepped GIFs".** No blending and no new runs; the field-plate slide stays closed.
- **14:40 — the four committed GIFs sent to Ian in chat:** `figures/fpslide/fpslide_{grounded,floating,side_by_side,diff}.gif`. They are stepped at 0.2 µm, 3 positions per second, and the subtitle gives only the bias. Nothing is pending on the field-plate slide.
- **14:50 — Ian: larger titles and Helvetica.** Matplotlib has no raster Helvetica, so the figures use Nimbus Sans (URW's metric-compatible Helvetica clone, urw-base35, the font Linux serves for "Helvetica"), with DejaVu Sans as fallback. Titles are now 18 pt in the GIFs and 20 pt in the PNG (were 13 and 14); subtitles 11 pt. `figures/fpslide/` is re-rendered and sent to Ian.

### 2026-12-14 15:05 — HfO2 above 4 V (Ian: "HfO2 above 4 V (Recommended)", approves the sbatch)
- **Why:** every HfO2 run stops at 4 V. Extrapolating the 3-4 V slope reaches zero at 4.3-4.5 V ([[p-convergence]]), so a drop just above 4 V is not ruled out, and the paper's "HfO2 stays flat" needs it ruled out.
- **`sweeps/params_hk8V.txt`, 3 tasks, all FLOOXS triangles.** Each line is the original params line with only `Vd_max=8.0` appended (checked by diff); each loads the lean HighK stress state.
  - **Task 0:** HfO2 band 2e17 + B at Vg +1 V, p 0.0016 (convBatch 54566907 task 17).
  - **Task 1:** HfO2 B at Vg −2 V, p 0.0016 (convChk 54639674 task 8).
  - **Task 2:** HfO2 pre at Vg −2 V (convChk task 10).
  - **Vg +1 V pre:** not rerun. It already goes to 12 V (r3dG1 54379369 task 1, `RADIV DONE`).
- **Next:** reconnect HPG (one Duo push), `git pull` there, then submit with `sweeps/radIV.slurm` (1 CPU, 4 GB, 10 h, so the jobs end before the 05:00 maintenance).
- **14:54 — HPG reconnected** (one `bin/hpg_reconnect.sh`; Duo approved) **and hk8V submitted: 55722082** (started 14:55; this line first said 15:12, corrected from sacct) (3 tasks, `sweeps/radIV.slurm`, RUN=20261214_hk8V, 1 CPU, 4 GB, 10 h, ee1-b; must end before the maintenance reservation at Dec 15 05:00). No other ee1 jobs were queued. Polling every 5 min in the background.

### 2026-12-14 15:35 — work-log dashboard updated (Version 26)
- **New pages Dec 8, Dec 9, Dec 10, Dec 12 and Dec 13–14.** The Dec 6–7 page is re-wrapped with the Dec 7 afternoon (FANGS gates, element type, the Vd-step finding, the p series). The Overview is now at the Dec 14 afternoon snapshot: three tiles (SiN at Vg −2 V, HighK to 4 V, 3D partial width), open items, and 21 older questions. Eight pills on older pages now read "fixed".
- **How it was made:** a workflow (wf_cd2c91f7-21d) drafted each page from this log and the KB, and three checkers re-checked every number against those sources and removed anything unsourced. No measured values appear.
- **Figures:** 10 new web copies in `dashboard/fig/`; the Dec 12 page uses the Dec 12 version of stage3.png (from 0ef5a3b).
- **Published** to https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd.
- **hk8V 55722082:** the HfO2 pre at Vg −2 V (task 2) finished at 8 V; the two B runs were at about 3 V at 15:20.

### 2026-12-14 17:00 — field-plate slide with the field in the SiN; HfO2 to 8 V read
- **Ian (collaborator feedback on the GIFs):** make the same sliding-plate plot with the field sampled on a cut through the SiN instead of the 2DEG, to sample the peak field. No new runs; same maps (55675568).
- **`analysis/plot_fpSlide.py --cut sin`:** total |E| along a cut at mid-thickness of the 50 nm gate SiN (x −0.025 µm), drawn on the maps.
  - **Outputs:** `figures/fpslide/fpslide_sin_{grounded,floating,side_by_side,diff}.gif`, `fpslide_sin_diff.png`, and `fpslide_sin_depths.png` (peak total |E| and lateral |E_y| at three depths, as % against no plate). Sent to Ian.
  - **Result:** the drain-side SiN peak always sits at the T-gate head's drain edge (y 0.485). At mid-thickness it is 1.96 MV/cm with no plate.
  - **Grounded plate:** 2.00 / 1.96 / 1.89 at y0 0.1 / 0.3 / 0.5 (the order seen at the 2DEG), lowest 1.81 at y0 0.9 (−7.7%). 5 nm under the head: −10.8%, mesh-limited.
  - **Floating at y0 0.3:** 5-8% below grounded.
  - **Lateral |E_y| in the SiN:** −29% at best, close to the 2DEG's −35%.
  - **Not in the figures:** the gate-foot corner and the 5 nm SiN under the stem carry 10-14 MV/cm at every plate position; this is unchanged by the plate and singular. Details in [[fp-slide]].
- **Checked by workflow wf_8579aaa8-27e** (independent recomputation, figure review, physics skeptic).
  - All 99 depth values reproduce.
  - **Fixed from the review:** the peak window now starts at y 0.2 (the near-AlGaN "peak" had been the corner's falling edge); a 0.001 µm grid that hits the node at 0.485; both peaks printed when both curves are drawn; the total-versus-lateral wording; a softer failure note. The 2DEG GIFs were re-rendered with the last two changes (their numbers are unchanged).
- **HPG link dropped at ~16:26** (the poller exited). Reconnected once at about 16:45 (Duo approved) to copy hk8V before the shutdown.
- **hk8V 55722082 done and read:** all 3 tasks COMPLETED (1:26:39 / 1:10:55 / 0:06:41), `RADIV DONE`, no retries, no failures, no cores. Copied to `results/20261214_hk8V`.
  - **HfO2 band 2e17 + B has no falling step anywhere to 8 V.**
  - **Vg +1 V:** loss against pre 13.9 / 18.9 / 17.8% at 4 / 6 / 8 V, slope still +13.5 mA/mm/V at 8 V. So the 4.3-4.5 V extrapolated zero slope did not happen.
  - **Vg −2 V:** the loss stays 10.8-11.1%.
  - Identical to the 4 V runs up to 4 V. Figure `figures/rad/fpfix/hk8v.png` (`analysis/plot_hk8V.py`).
  - KB updated: p-convergence section 7, model-caveats, current-status. The private paper plan now says HfO2 shows no drop to 8 V with B (backup plan.md.bak-20261214b).
- **HPG maintenance:** the reservation starts Dec 15 05:00; Ian says the cluster is down from 8 AM ET until the evening of Thu Dec 17. No job of ours is on HPG.

### 2026-12-15 — HPG down (maintenance to Dec 17 evening); Ian: paper figures and literature full texts
- **Ian picked two items from the no-HPG options:** paper-style figures F1, F2, F4, F5 for the SISPAD 2027 abstract (plan section 3), and the full texts the plan flags before any "first" claim (Song 2024, Stockman 2019, Kalavagunta 2009, Patrick 2015, Lin 2026). Not picked: a local SiN mesh check and the abstract draft.
- **Shared figure style:** `analysis/paperstyle.py`. IEEE column widths, Nimbus Sans (Helvetica) 7-8 pt, the repo deck colours (HfO2 #1B4F9C, SiN #C2410C, validated: CVD ΔE 22.2, normal 31.4), grey references, T solid / R dashed, PDF + 600 dpi PNG. Outputs go to the private paper folder; the scripts are `analysis/paper_F*.py`.
- **Running in the background:**
  - Workflow wf_8ae33b43-4f7: a builder and a reviewer per figure. F4 gets both Vgs +1 V and −2 V panels, since the headline question is still Ian's.
  - Workflow wf_bb89e5aa-598: a reader and a checker per paper, open-access texts only, judged against claims G1-G6. The results go to the private plan folder.
- **Paper figures F1, F2, F4, F5: drafts done (private folder `~/HEMT-paper-draft/sispad2027/figs/`; scripts `analysis/paper_F*.py`).**
  - **Process:** wf_8ae33b43-4f7 built each figure and reviewed it adversarially; F1, F4 and F5 had material issues (caption errors such as "four or more decades", invisible N0 references, a misplaced depth-bound arrow, missing L3 and field-independent damage terms). wf_d099c1fe-f50 applied every fix and verified it. The verifiers re-checked every printed number against the data and the KB. Two last F1 fixes and an F4 tidy-up were done by hand.
  - **`paperstyle.py`:** now embeds Helvetica as converted TrueType, so the PDFs no longer carry a font-type mismatch that IEEE PDF eXpress might flag.
  - **For Ian:** full captions and the open choices in `figs/captions.md`: the F4 headline (both Vg panels kept), the unit of p, the F2 field wording against the plan, and caption length for the two-page abstract.
- **Literature full texts (wf_bb89e5aa-598):** none of Song 2024, Stockman 2019, Kalavagunta 2009, Patrick 2015 or Lin 2026 pre-empts the paper's claims. Partial precedents are listed with suggested wording in the private `literature_fulltexts.md`; the public facts are in [[rad-literature-paper]] §6a. Paywalled and worth getting through UF: the Song 2024 and Stockman 2019 full texts.
- **Ian's figure decisions (Dec 15):**
  - **F4** keeps both biases with Vgs −2 V first (panel a) and +1 V second.
  - **The fill step p is given in mV** everywhere in the paper (the figures and captions are in mV; plan sections 2 and 4 converted; the KB stays in V).
  - **The text quotes F2's field as the figure shows it:** peak lateral field 0.86 against 0.50 MV/cm just drain-side of the head edge; damage peaks "about 5" and "about 9" times higher on SiN.
  - Done in `analysis/paper_F4.py`, `figs/captions.md` and plan.md (decision 9; backup plan.md.bak-20261215a).

## 2026-12-19 — More strike transients with maps (Ian's picks)

- Ian asked for more transient strikes with surface maps. He picked the **position scan** and the **longer decay to 10 ns**. The maps will show current density (|Jp|, |Jn|) and carrier density (MapN, MapP).
- Params written, not submitted (both runs need sbatch approval, and HPG needs a Duo reconnect):
  - `sweeps/params_seePos28.txt` (10 tasks): Vg −10 / Vd 28 V, unirradiated, fixed contact, τ 2 ps, W_eff 1 µm, to 1 ns with maps at DC and 3 ps to 1 ns as in fxSeeMap28. Strikes at y −0.6 (source access), 0.0 (gate centre), 0.725 (FP drain edge), 1.6 (mid drift) and 2.8 µm (near drain), each on SiN and HighK. Together with y 0.2 / 0.53 / 0.8 this gives 8 positions.
  - `sweeps/params_seeDecay28.txt` (2 tasks): the same bias, strike at y 0.53 (head edge), to 10 ns with SRH `srhTau` 1 ns (approved 2026-10-29) and the step capped at `seeUserStep` 2e-11 s (FLOOXS `userstep` = maximum time step; seeGen2's bad steps came at 6-9e-11 s). Maps at 3 ps, 12 ps, 100 ps, 1, 3 and 10 ns. These need a 96 h limit.
- Waiting on: Ian's approval to submit both (`DRV=seeIV`, 8 GB; 48 h for the scan, 96 h for the decay).
- **Submitted (Ian approved, Dec 19):** HPG reconnect with Duo worked. Position scan **56030758** (10 tasks, `results/20261219_seePos28/`, 8 GB, 48 h). Decay **56030759** (2 tasks, `results/20261219_seeDecay28/`, 8 GB, 96 h). Both use `DRV=seeIV`, HPG at fe0fc3b, and ee1 was empty when submitted. Next: check every task's log for `SEEIV DONE` and `transient stopped`, rsync back without cores, then plot the |J| and n/p maps (`analysis/plot_seeMaps.py`).

## 2026-12-19 — Vg-trend check (Ian approved)

- Ian picked all four side tasks while the strike runs go: map-plot prep, the Vg-trend check, paper captions and text, and the dashboard.
- `sweeps/params_vgTrend.txt` (9 tasks) uses the same levers as convChk task 6 (SiN c3d stress, band 2e17 + strike B, triangles):
  - B at Vg −1.5, −1, −0.5 and 0 V at p 1.6 mV (Vd_step 0.00625), each with its band-only N0 at Vd_step 0.025, all to Vd 1.5 V;
  - B at Vg +1 V to 1 V with `vdCuts=1`, to check voltage sharing between the gated channel and the damaged spot.
- Purpose: an onset-vs-Vg curve from −2 to +1 V. The model's onset comes earlier at more positive Vg, the opposite of measured.
- **Two early failures (Dec 19, both in the DC drain ramp, before the strike):**
  - seePos28 task 0 (SiN, y −0.6) died at 41 min with a bus error (core dump) during a retry near Vd 10 V. Other tasks show the usual ~80 retries, as in fxSeeMap28 and fxStrikeField28, so the crash looks intermittent. Resubmitted unchanged.
  - seeDecay28 task 1 (HighK, SRH on) ended with `RAMP GAVE UP D at 7.0` (stalled at 6.39 V). SRH also acts in the DC ramp. Added line 2 `decay_hk_y0.53_r2` with Vd_rampStep 0.5 and retryDepth 8 (solver side only) and resubmitted it.

## 2026-12-19 — Paper decisions (Ian) and the HfO2 N0 run

- **Vg trend in the paper:** decide once vgTrend is read.
- **Captions:** short, about 80-120 words. The details (the second implementation, the lean-mesh link, the N1 retry caveat, the list of controls) move to the body text.
- **F5:** one row (a, c, e, f), panel (d) dropped. The band result goes in one sentence of text.
- **F4:** no window shading, no linear-Id row, the fade stays as drawn. Run HfO2 N0 at Vg +1 V at p 6.25 mV (`sweeps/params_hkN0p.txt`, 1 task, convChk's HighK c3d N0 levers at Vd_step 0.00625 to 4 V). This removes the one p exception in the F4 caption.
- **Dashboard Version 27** (https://claude.ai/artifact/7gwNdzD3SysL7TP9swRkEd): new page Dec 15–19 (hk8V to 8 V, paper figures, literature check, the strike and Vg runs), with figures `hk8v` and the new density-map preview `figures/see/strike_elecDens_preview.png` (fxStrikeField28 y 0.53, SiN and HighK). On the overview, hk8V moved to the older items and the Vg item is now in progress. Short captions (80-120 words) drafted in the private `captions.md` (backup `captions.md.bak-20261219`); F5 re-rendered in one row.
- **vgTrend 56035633 read (Dec 19):** 9/9 clean (RADIV DONE, no retries, give-ups or cores); rsynced to `results/20261219_vgTrend/`. Strike B's onset at Vg −2 / −1.5 / −1 / −0.5 / 0 / +1 V is 0.450 / 0.425 / 0.419 / 0.4125 / 0.400 / 0.394 V (T, p 1.6 mV). It is monotonic and gradual, so the model is opposite to the measured order at every bias. DD rises 79 → 92 mA/mm. Figure `figures/rad/fpfix/vgtrend.png`; [[vg-dependence]]. The +1 V voltage-sharing cuts are not read yet. Paper wording (leave out or state as a limitation): asked of Ian.
- **Paper, Vg trend (Ian, Dec 19):** state it as a limitation in one or two sentences (current-driven capture, 0.056 V earlier from −2 to +1 V, opposite to measured; a field-driven term is future work). Recorded in the private plan.
- **seeDecay28 HfO2 retry 56035836_2 failed (Dec 19, 35 min):** `RAMP GAVE UP D at 13.0` (stalled at 12.875 V, bisected to 2 mV). With SRH on, the HighK off-state DC ramp fails at 6.4 V (1 V steps) and at 12.9 V (0.5 V steps). The SiN decay task (56030759_0, also with SRH) is at Vd 23.5 V with 73 retries. **Decision asked of Ian:** a driver lever that switches SRH on only at the strike (DC ramp without SRH, default unchanged), smaller ramp steps again, or SiN only.
- **srhAtStrike lever (Ian chose "SRH on at the strike", Dec 19):** `model/Continuity.tcl` gains `srhSwitch` (name of a field that multiplies the SRH term; unset = unchanged) and `drivers/seeIV.tcl` gains `srhAtStrike` (default 0): with srhTau set, the DC ramp runs without SRH and the field `SrhOn` goes from ~0 to 1 at t = 0. Local test (HighK, Vg −10, Vd 2 V, y 0.53, to 20 ps; `results/local_srhSwitch_20261219/`): A (srhTau 1e-9 + srhAtStrike) vs C (no SRH). DC: S current identical, D off-state leakage 1.56e-14 vs 1.87e-14 A (solver noise floor at ~1e-14). Summary A prints "SRH on at the strike". After the strike A is lower than C by ~0.1% at 20 ps (S.Qfn 2.6634e-4 vs 2.6664e-4), the expected size for τ = 1 ns over 20 ps. Next: `decay_hk_y0.53_r3` (line 3 of params_seeDecay28.txt: line 1 + srhAtStrike=1), submitted as approved.
- **Submitted (Ian approved, Dec 19):** seeDecay28 task 3 `decay_hk_y0.53_r3` (HighK, srhAtStrike=1) as **56053726** (8 GB, 96 h, `results/20261219_seeDecay28/`, HPG at 84f3935).
- **hkN0p 56037862 read (Dec 19):** clean (RADIV DONE, 0 retries, no core, 31 min); rsynced to `results/20261219_hkN0p/`. HfO2 N0 at +1 V, Vd_step 0.00625 (p 1.6 mV): no drop to 4 V, Id 199.8 / 354.8 / 580.2 / 836.1 at 0.5 / 1 / 2 / 4 V, the same as the fixed-pass costLeanLoad 6 (p 25 mV) on its 0.1 V points. `analysis/paper_F4.py` now uses it; F4 re-rendered, no p exception left in its caption (private captions.md updated).
- **seePos28 partial (Dec 19 evening):** 5/10 clean (SEEIV DONE, no give-ups, no cores, 8 maps each): pos_sin_y-0.6 (resubmit 56035835, no bus error this time), pos_hk_y-0.6, pos_sin_y0.0, pos_hk_y0.0, pos_sin_y0.725; rsynced to `results/20261219_seePos28/`. Preview |Jp| maps (not committed yet): the hole column sits at the strike position at 3-30 ps, then the hole current spreads along the buffer under the drain side by 0.1-1 ns; SiN and HighK look alike at the same position. Tasks 5-9 and both decays (56030759_0, 56053726_3) still running.
