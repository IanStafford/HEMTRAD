"""Byte-for-byte comparison of two runs of the same params file: the committed code (baseline) against the clean-up
branch (new). Written 2026-12-04 for the clean-up verification (kb/workflow/cleanup-plan.md: stage 3d deck fold,
drivers/biasRetry.tcl, the damList loop variables, the DamageIn cut catch), but it works for any pair of runs of one
params file through one SLURM template.

usage: python3 analysis/cleanupCompare.py <base_run_dir> <new_run_dir> [<base_run_dir> <new_run_dir> ...] [--quiet]
  Each pair is one study (e.g. results/20261204_cleanupBase and ../HEMTRAD-wt/cleanup/results/20261204_cleanupNew).
  --quiet: print only the FAIL lines and the totals.
  Exit status 0 if every check of every study passes, 1 otherwise, 2 on a usage error.

What is compared, per study:
  1. Every task folder (each subfolder of the run folder: task_<i> for sweeps/radIV.slurm, <tag> for
     sweeps/pulsedIV_eTemp.slurm), matched by name. In each, every file except the inputs the template copies in
     (GaN_modelfile_masterD and every *.tcl: the model files, the decks, biasRetry.tcl, the generated *_task.tcl
     driver). That is the CSVs, <tag>_summary.txt, the cuts / vdcuts / stressDiag files, the seeIV maps (.vtk,
     .vtk.txt) and params.json. A file present on one side only is a FAIL. A core file (core, core.<n>) is a FAIL.
     *.gz files are compared after gunzip (the gzip header carries a time stamp and a file name).
  2. The SLURM logs slurm_<jobid>_<i>.out and .err, matched by array index i, in two checks:
     markers: the driver's own lines (RETRY, RAMP GAVE UP, IDVD, IDVG, IDVD/IDVG GAVE UP, DAMAGE, emitRest,
              RADIV DONE, SEEIV, PULSED, TERAMP), in order; this checks the retry / bisection path step by step;
     log:     the whole log, with the wall-clock fields removed (below); this also checks every FLOOXS command the
              decks issue (FLOOXS echoes each line / region / contact / sel command with its numbers).

Normalisation (the only differences ignored):
  every file and log: the absolute run folder, the repository root (the folder above results/), the run name and
              the SLURM job ids of that run (from its slurm_<jobid>_<i>.out names) are replaced by <RUN_DIR>, <REPO>,
              <RUN> and <JOBID> before comparing (paths: a stressLoad / stressSave line; job ids: params.json of
              sweeps/pulsedIV_eTemp.slurm);
  logs only, wall-clock and memory lines dropped:
              "Total Device Solution Time ...", "Total Device Assembly Time ...", "Total Device Wall Clock time in sec ...",
              "total time in Time solve ...", "Device command started/finished with (used) memory usage: ...";
              in the Newton iteration rows ("<iter>\\t<time> <time>\\t<sparse>\\t<RHSNorm>\\t<Update>\\t..."), the second
              tab field (the two times under the header "Time L S") is dropped, the rest is compared;
              hexadecimal addresses (0x...; FLOOXS prints "built an interface pde for: AlGaN_GaN 0x...") become <ADDR>.
Nothing else is ignored: output files are compared byte for byte after the path / run-name / job-id substitution.

Output: one line per check, "PASS <study> <what>" or "FAIL <study> <what>: <reason>", with the first differing line
(line number, baseline text, new text). When a file differs only in its numbers, the reason also gives the largest
relative difference over the file, to tell floating-point noise from a real change (both are still a FAIL).
"""
import gzip
import os
import re
import sys

LOG_DROP = re.compile(r"^(Total Device (Solution|Assembly) Time|Total Device Wall Clock time in sec|"
                      r"total time in Time solve|Device command (started|finished) with (used )?memory usage)")
ITER_ROW = re.compile(r"^\s+\d+\t")
HEX = re.compile(r"0x[0-9a-fA-F]+")
MARKER = re.compile(r"^(RETRY |RAMP GAVE UP|IDVD|IDVG|DAMAGE|emitRest|RADIV DONE|SEEIV|PULSED|TERAMP)")
NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
LOG_RE = re.compile(r"^slurm_(\d+)_(\d+)\.(out|err)$")
INPUT_NAMES = {"GaN_modelfile_masterD"}


def usage_exit(code):
    lines = [l for l in __doc__.splitlines() if l.strip().startswith("usage:")]
    print("\n".join(lines), file=sys.stderr if code else sys.stdout)
    raise SystemExit(code)


class Run:
    """One run folder: its path, repo root, run name and job ids (the substitutions of the normalisation)."""

    def __init__(self, path):
        self.path = os.path.abspath(path)
        if not os.path.isdir(self.path):
            raise SystemExit(f"no run folder {path}")
        self.name = os.path.basename(self.path)
        parent = os.path.dirname(self.path)
        self.repo = os.path.dirname(parent) if os.path.basename(parent) == "results" else None
        self.logs = {}
        jobs = set()
        for f in os.listdir(self.path):
            m = LOG_RE.match(f)
            if m:
                jobs.add(m.group(1))
                self.logs.setdefault(int(m.group(2)), {})[m.group(3)] = os.path.join(self.path, f)
        self.jobs = sorted(jobs, key=len, reverse=True)
        self.tasks = sorted(d for d in os.listdir(self.path) if os.path.isdir(os.path.join(self.path, d)))

    def subst(self, text):
        # longest first: the run folder contains the repo root and the run name
        text = text.replace(self.path, "<RUN_DIR>")
        if self.repo:
            text = text.replace(self.repo, "<REPO>")
        text = text.replace(self.name, "<RUN>")
        for j in self.jobs:
            text = text.replace(j, "<JOBID>")
        return text


def read_text(path):
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rb") as f:
        return f.read().decode("utf-8", errors="surrogateescape")


def norm_log(text, run):
    out = []
    for line in run.subst(text).splitlines():
        if LOG_DROP.match(line):
            continue
        if ITER_ROW.match(line):
            parts = line.split("\t")
            line = "\t".join(parts[:1] + parts[2:])
        out.append(HEX.sub("<ADDR>", line))
    return out


def numeric_only(a_lines, b_lines):
    """Largest relative difference if the two line lists differ only in their numbers, else None."""
    if len(a_lines) != len(b_lines):
        return None
    worst = 0.0
    for a, b in zip(a_lines, b_lines):
        if a == b:
            continue
        if NUM.sub("#", a) != NUM.sub("#", b):
            return None
        for x, y in zip(NUM.findall(a), NUM.findall(b)):
            fx, fy = float(x), float(y)
            if fx != fy:
                worst = max(worst, abs(fx - fy) / max(abs(fx), abs(fy), 1e-300))
    return worst


def first_diff(a_lines, b_lines):
    for i, (a, b) in enumerate(zip(a_lines, b_lines)):
        if a != b:
            return f"line {i + 1}: base {a[:160]!r} | new {b[:160]!r}"
    if len(a_lines) != len(b_lines):
        n = min(len(a_lines), len(b_lines))
        extra = (a_lines if len(a_lines) > n else b_lines)[n]
        side = "base" if len(a_lines) > n else "new"
        return f"line {n + 1}: only in {side} ({len(a_lines)} vs {len(b_lines)} lines): {extra[:160]!r}"
    return "identical lines, different bytes (line endings or a final newline)"


def compare_lines(a_lines, b_lines, a_raw=None, b_raw=None):
    """None if equal, else the FAIL reason."""
    if a_lines == b_lines and (a_raw is None or a_raw == b_raw):
        return None
    reason = first_diff(a_lines, b_lines)
    rel = numeric_only(a_lines, b_lines)
    if rel is not None and rel > 0.0:
        reason += f" [numbers only; max rel diff {rel:.3e}]"
    return reason


def is_input(name):
    return name in INPUT_NAMES or name.endswith(".tcl")


def is_core(name):
    return name == "core" or re.match(r"^core\.\d+$", name) is not None


class Report:
    def __init__(self, quiet):
        self.quiet, self.n_pass, self.n_fail = quiet, 0, 0

    def result(self, study, what, reason):
        if reason is None:
            self.n_pass += 1
            if not self.quiet:
                print(f"PASS {study} {what}")
        else:
            self.n_fail += 1
            print(f"FAIL {study} {what}: {reason}")


def compare_study(base, new, rep):
    study = f"{base.name}~{new.name}"
    for t in sorted(set(base.tasks) | set(new.tasks)):
        if t not in base.tasks or t not in new.tasks:
            rep.result(study, t, f"task folder only in {'base' if t in base.tasks else 'new'}")
            continue
        da, db = os.path.join(base.path, t), os.path.join(new.path, t)
        fa = {f for f in os.listdir(da) if os.path.isfile(os.path.join(da, f))}
        fb = {f for f in os.listdir(db) if os.path.isfile(os.path.join(db, f))}
        for f in sorted(fa | fb):
            if is_core(f):
                rep.result(study, f"{t}/{f}", "core file (crash)")
                continue
            if is_input(f):
                continue
            if f not in fa or f not in fb:
                rep.result(study, f"{t}/{f}", f"file only in {'base' if f in fa else 'new'}")
                continue
            ta, tb = read_text(os.path.join(da, f)), read_text(os.path.join(db, f))
            sa, sb = base.subst(ta), new.subst(tb)
            rep.result(study, f"{t}/{f}", compare_lines(sa.splitlines(), sb.splitlines(), sa, sb))
    for i in sorted(set(base.logs) | set(new.logs)):
        for ext in ("out", "err"):
            pa, pb = base.logs.get(i, {}).get(ext), new.logs.get(i, {}).get(ext)
            what = f"slurm_{i}.{ext}"
            if pa is None or pb is None:
                rep.result(study, what, f"log only in {'base' if pa else 'new'}")
                continue
            la, lb = norm_log(read_text(pa), base), norm_log(read_text(pb), new)
            if ext == "out":
                ma = [l for l in la if MARKER.match(l)]
                mb = [l for l in lb if MARKER.match(l)]
                rep.result(study, f"{what} markers ({len(ma)} lines)", compare_lines(ma, mb))
            rep.result(study, f"{what} log", compare_lines(la, lb))


def main(argv):
    if "-h" in argv or "--help" in argv:
        print(__doc__.strip())
        raise SystemExit(0)
    quiet = "--quiet" in argv
    args = [a for a in argv if a != "--quiet"]
    if len(args) < 2 or len(args) % 2:
        usage_exit(2)
    rep = Report(quiet)
    for k in range(0, len(args), 2):
        compare_study(Run(args[k]), Run(args[k + 1]), rep)
    print(f"TOTAL {rep.n_pass} PASS, {rep.n_fail} FAIL")
    return 0 if rep.n_fail == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
