#!/usr/bin/env bash
# Field-plate slide (2026-12-14): run drivers/fpSlide.tcl locally for every FP position, grounded (gr) and floating
# (fl), one FLOOXS at a time (CLAUDE.md section 3). Resumable: a run whose summary says "ok 1" is skipped.
#   sweeps/fpSlide_local.sh <out dir> [extra Tcl lines ...]
#   e.g. sweeps/fpSlide_local.sh results/fpslide/sweep "set iterLimit 60"
# Positions: the FP's left edge from y -1.10 to 2.70 um in 0.2 um steps (length 0.44 um, so its right edge goes to
# 3.14 um; source doping edge -1.125, drain doping edge 3.285). Each position runs gr then fl on the same mesh.
# Before each run it waits while any flooxs process is running (Ian or another session may be using it).
set -u
out=${1:?usage: sweeps/fpSlide_local.sh <out dir> [extra Tcl lines ...]}
shift
repo=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$out"
out=$(cd "$out" && pwd)
for y in $(seq -1.10 0.20 2.71); do
    y0=$(printf "%+.3f" "$y")
    for mode in gr fl; do
        name=${mode}_y$y0
        d=$out/$name
        if grep -qs " ok 1 " "$d/${name}_summary.txt"; then echo "skip $name (done)"; continue; fi
        mkdir -p "$d"
        {
            echo "set modelDir $repo/model"
            echo "set tag $name"
            echo "set fpY0 $y"
            echo "set fpFloat $([ "$mode" = fl ] && echo 1 || echo 0)"
            for line in "$@"; do echo "$line"; done
            echo "source $repo/drivers/fpSlide.tcl"
        } > "$d/run.tcl"
        while pgrep -x flooxs >/dev/null; do sleep 30; done
        echo "$(date +%T) start $name"
        (cd "$d" && flooxs run.tcl > log.txt 2>&1)
        echo "$(date +%T) end $name: $(grep -h -E 'FPSLIDE (DONE|GAVE UP)' "$d/log.txt" | tail -1)"
    done
done
echo "FPSLIDE SWEEP DONE $out"
