"""Judge the run-time tests of 2026-12-05 (kb/numerics/run-cost.md, studies costIter, costThreads, costLeanLoad,
costFill, costUpd from analysis/genRadStudy.py) against their reference curves, and report each task's Newton work.

usage: python3 analysis/costCompare.py <test_run_dir> [<ref_run_dir> ...] [--quiet]
  test_run_dir  a results/<RUN> folder of one of the cost studies (task_<i>/<label>_IdVd.csv, slurm_<job>_<i>.out)
  ref_run_dir   folders searched for the reference curves (default results/20261203_fxFsMeshLoad, the fs5 loads)
  --quiet       only the verdict lines

Reference of a test label (model output only):
  cost_iter_<L>, cost_threads_<L>, cost_fill3_<L>, cost_upd_<L>   ->  <L>
  smooth3_<L>, smooth2_<L> (fillSmooth 1e-3 / 1e-2)               ->  <L> (give the cost_lean run as a ref dir)
  cost_lean_<deck>_c3d_<case>                                     ->  fx_fsm_<deck>_fs5_<case>
  cost_lean_sin_c3da_<case>                                       ->  fx_fsm_sin_fs5_<case> and cost_lean_sin_c3d_<case>
Verdicts:
  IDENTICAL  the Id-Vd CSV is byte-identical to the reference.
  CLOSE      not identical, but, over the Vd range both curves reach: the same number of drops (common.drop_episodes,
             DROP_MIN_TABLE 8 mA/mm, 'hyst'), each starting within one Vd step (0.1 V) of the reference's and within
             10% of its size; Id within max(2%, 1 mA/mm) away from drops (points within one step of a drop of either
             curve are skipped); Id at the reference's last Vd within max(5%, 1 mA/mm). Stop point: the same last Vd,
             except for cost_upd_ and smooth* HighK runs (meant to remove the HighK give-ups), which must reach 12 V.
  DIFFERENT  anything else; the reason is printed.
  cost_threads_ (test C2) also prints the largest relative Id difference and passes only at 1e-9 or less.
Newton work per task, from the SLURM log: converged device calls, the most iterations in a converged call (a run with
loadIterLimit must stay well below its limit, else rerun it at 300), failed attempts and their iterations, and the
summed wall clock of the converged calls.
"""
import filecmp
import glob
import os
import re
import sys

import numpy as np

sys.path.insert(0, "analysis")
from common import DROP_MIN_TABLE, cli, drop_episodes, read_csv  # noqa: E402

DEFAULT_REFS = ["results/20261203_fxFsMeshLoad"]
ITER_ROW = re.compile(r"^\s+(\d+)\t")
WALL = re.compile(r"^Total Device Wall Clock time in sec\s+(\S+)")


def ref_labels(label):
    for p in ("cost_iter_", "cost_threads_", "cost_fill3_", "cost_upd_", "smooth3_", "smooth2_", "turin_"):
        if label.startswith(p):
            return [label[len(p):]]
    m = re.match(r"cost_lean_(sin|hk)_c3d(a?)_(.+)$", label)
    if m:
        deck, adapt, case = m.groups()
        out = [f"fx_fsm_{deck}_fs5_{case}"]
        if adapt:
            out.append(f"cost_lean_{deck}_c3d_{case}")
        return out
    return []


def find_curve(dirs, label):
    for d in dirs:
        g = glob.glob(os.path.join(d, "task_*", f"{label}_IdVd.csv"))
        if g:
            return g[0]
    return None


def close(ref, test, stop="same"):
    """None if the curves are CLOSE, else the reason. stop: "same" (the same last Vd) or "12" (the test reaches 12 V)."""
    if stop == "same" and abs(ref[-1, 0] - test[-1, 0]) > 1e-6:
        return f"last Vd {test[-1, 0]:.3f} vs {ref[-1, 0]:.3f}"
    if stop == "12" and test[-1, 0] < 12.0 - 1e-6:
        return f"stops at {test[-1, 0]:.3f} V, before 12 V"
    vmax = min(ref[-1, 0], test[-1, 0]) + 1e-6
    ref, test = ref[ref[:, 0] <= vmax], test[test[:, 0] <= vmax]
    step = np.median(np.diff(ref[:, 0]))
    er, et = drop_episodes(ref[:, 0], ref[:, 1], DROP_MIN_TABLE, "hyst"), drop_episodes(test[:, 0], test[:, 1], DROP_MIN_TABLE, "hyst")
    if len(er) != len(et):
        return f"{len(et)} drops vs {len(er)}"
    for (a, b), (c, d) in zip(er, et):
        if abs(ref[a, 0] - test[c, 0]) > step + 1e-6:
            return f"drop onset {test[c, 0]:.2f} vs {ref[a, 0]:.2f} V"
        sr, st = ref[a, 1] - ref[b, 1], test[c, 1] - test[d, 1]
        if abs(st - sr) > 0.10 * sr:
            return f"drop size {st:.1f} vs {sr:.1f} mA/mm at {ref[a, 0]:.2f} V"
    near = set()
    for eps, cur in ((er, ref), (et, test)):
        for a, b in eps:
            near.update(np.round(cur[max(a - 1, 0):b + 2, 0], 6))
    n = min(len(ref), len(test))
    worst = 0.0
    for k in range(n):
        v = round(ref[k, 0], 6)
        if abs(ref[k, 0] - test[k, 0]) > 1e-6 or v in near:
            continue
        tol = max(0.02 * abs(ref[k, 1]), 1.0)
        dev = abs(test[k, 1] - ref[k, 1])
        worst = max(worst, dev / tol)
        if dev > tol:
            return f"Id {test[k, 1]:.1f} vs {ref[k, 1]:.1f} mA/mm at {ref[k, 0]:.2f} V"
    if abs(test[-1, 1] - ref[-1, 1]) > max(0.05 * abs(ref[-1, 1]), 1.0):
        return f"Id {test[-1, 1]:.1f} vs {ref[-1, 1]:.1f} at the last shared Vd {ref[-1, 0]:.2f}"
    return None


def newton_work(log):
    """(converged calls, max iterations in a converged call, failed attempts, iterations in failed attempts, summed
    wall clock s of the converged calls) of one SLURM .out log."""
    conv = fail = fail_it = 0
    max_it = 0
    wall = 0.0
    cur = 0
    in_call = False
    with open(log, errors="replace") as fh:
        for line in fh:
            if line.lstrip().startswith("Iter\t"):
                if in_call:
                    fail += 1
                    fail_it += cur
                in_call, cur = True, 0
                continue
            if in_call and ITER_ROW.match(line):
                cur = int(ITER_ROW.match(line).group(1))
                continue
            m = WALL.match(line)
            if m and in_call:
                conv += 1
                max_it = max(max_it, cur)
                wall += float(m.group(1))
                in_call, cur = False, 0
    if in_call:
        fail += 1
        fail_it += cur
    return conv, max_it, fail, fail_it, wall


def main(argv):
    quiet = "--quiet" in argv
    args = [a for a in argv if a != "--quiet"]
    test_dir, refs = args[0], args[1:] or DEFAULT_REFS
    logs, jobs = {}, {}
    for f in os.listdir(test_dir):
        m = re.match(r"slurm_(\d+)_(\d+)\.out$", f)
        if m and int(m.group(1)) >= jobs.get(int(m.group(2)), -1):   # a resubmitted task: the latest job
            jobs[int(m.group(2))] = int(m.group(1))
            logs[int(m.group(2))] = os.path.join(test_dir, f)
    n_bad = 0
    for t in sorted(glob.glob(os.path.join(test_dir, "task_*")), key=lambda p: int(p.rsplit("_", 1)[1])):
        idx = int(t.rsplit("_", 1)[1])
        curves = glob.glob(os.path.join(t, "*_IdVd.csv"))
        if not curves:
            print(f"task_{idx}: no Id-Vd curve (a stress task, or not finished)")
            continue
        label = os.path.basename(curves[0])[:-len("_IdVd.csv")]
        test = read_csv(curves[0], min_rows=3)
        for rl in ref_labels(label):
            rp = find_curve(refs + [test_dir], rl)
            if rp is None:
                print(f"task_{idx} {label}: reference {rl} not found")
                n_bad += 1
                continue
            if filecmp.cmp(rp, curves[0], shallow=False):
                verdict = "IDENTICAL"
            else:
                ref = read_csv(rp, min_rows=3)
                stop = "12" if label.startswith(("cost_upd_", "smooth")) and "_hk_" in label else "same"
                why = close(ref, test, stop) if ref is not None and test is not None else "curve too short"
                if why is None and label.startswith("cost_threads_"):
                    n = min(len(ref), len(test))
                    rel = np.max(np.abs(test[:n, 1] - ref[:n, 1]) / np.maximum(np.abs(ref[:n, 1]), 1e-12))
                    why = None if rel <= 1e-9 and len(ref) == len(test) else f"max relative Id difference {rel:.2e}"
                verdict = "CLOSE" if why is None else f"DIFFERENT ({why})"
                n_bad += why is not None
            print(f"task_{idx} {label} vs {rl}: {verdict}")
        if idx in logs and not quiet:
            conv, mx, fail, fit, wall = newton_work(logs[idx])
            print(f"    Newton: {conv} converged calls (max {mx} iterations), {fail} failed attempts "
                  f"({fit} iterations), converged wall clock {wall / 3600:.2f} h"
                  + (f"; last Vd {test[-1, 0]:.2f}" if test is not None else ""))
    return 1 if n_bad else 0


if __name__ == "__main__":
    sys.exit(main(cli(__doc__, nmin=1)))
