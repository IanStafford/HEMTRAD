#!/bin/bash
# Pre/post-irradiation characterisation sweeps with drivers/radIV.tcl.
# One line per task in sweeps/$PARAMS:
#   label|lever=value;lever=value;...
# DRV (env, default radIV) picks drivers/$DRV.tcl, e.g. DRV=seeIV.
# Submit from the repo root, e.g.
#   RUN=20261205_r3dG1 PARAMS=params_r3dG1.txt; mkdir -p results/$RUN   (archived files: PARAMS=../archive/sweeps/params_<name>.txt)
#   sbatch --array=0-5%6 --export=ALL,RUN=$RUN,PARAMS=$PARAMS \
#          --output=results/$RUN/slurm_%A_%a.out --error=results/$RUN/slurm_%A_%a.err sweeps/radIV.slurm
#
#SBATCH --job-name=radIV
#SBATCH --account=ee1
#SBATCH --qos=ee1-b
#SBATCH --cpus-per-task=1
#SBATCH --mem=4gb
#SBATCH --time=24:00:00
# Milan or Turin nodes (Ian, 2026-12-05): the same task ran in 0.56x the time of a Rome (hpg-default) node on Milan
# and 0.82x Milan's solver time on Turin (hpg4), with identical numbers (kb/numerics/run-cost.md); a task starts on
# whichever partition has room first. Override with sbatch --partition=... .
#SBATCH --partition=hpg-milan,hpg-turin

set -euo pipefail

REPO=${REPO:-/home/ianstafford/blue/ee1/ianstafford/HEMTRAD}   # override (--export) to run from an HPG worktree
RUN_DIR=$REPO/results/$RUN
TASK_DIR=$RUN_DIR/task_${SLURM_ARRAY_TASK_ID}

module restore flooxsenv
eval "$(conda shell.bash hook)"
conda activate flooxs
# BLAS / OpenMP threads (UMFPACK calls OpenBLAS) = the task's CPUs, 1 unless sbatch --cpus-per-task says more
# (2026-12-05, kb/numerics/run-cost.md test C2)
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-1}
export OPENBLAS_NUM_THREADS=$OMP_NUM_THREADS

export FLXSHOME=/home/ianstafford/blue/ee1/ianstafford/flooxs
export PL_LIBRARY=$(find "$CONDA_PREFIX/share" -maxdepth 3 -type d -name "tcl" | grep -i plplot | head -1)
export PATH=$HOME/.local/flooxs/bin:$PATH

mkdir -p "$TASK_DIR"

LINE=$(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" "$REPO/sweeps/$PARAMS")
LABEL=${LINE%%|*}
PAIRS=${LINE#*|}

for f in GaN_modelfile_masterD GaN.tcl AlGaN.tcl Insulator.tcl Metal.tcl Continuity.tcl Poisson.tcl ETemp.tcl rfdevice.tcl rfdevice_SiN.tcl rfdevice3d.tcl; do
    cp "$REPO/model/$f" "$TASK_DIR/$f"
done
# the bias-step retry procs that radIV.tcl and seeIV.tcl source from their own folder (2026-12-03)
cp "$REPO/drivers/biasRetry.tcl" "$TASK_DIR/biasRetry.tcl"

DRIVER="$TASK_DIR/radIV_task.tcl"
JSON="\"label\": \"$LABEL\", \"task_id\": $SLURM_ARRAY_TASK_ID, \"params\": \"$PARAMS\""
{
    echo "set tag $LABEL"
    IFS=';' read -ra KV <<< "$PAIRS"
    for kv in "${KV[@]}"; do
        [ -z "$kv" ] && continue
        echo "set ${kv%%=*} ${kv#*=}"
        JSON="$JSON, \"${kv%%=*}\": \"${kv#*=}\""
    done
    sed 's/^window.*//; s/^\(\s*\)chart /\1#chart /' "$REPO/drivers/${DRV:-radIV}.tcl"
} > "$DRIVER"
echo "{ $JSON }" > "$TASK_DIR/params.json"

cd "$TASK_DIR"
"$FLXSHOME/release/flooxs" radIV_task.tcl
