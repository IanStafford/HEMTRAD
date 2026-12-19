"""Onset of the strike-B collapse against gate bias (SiN, band 2e17 + B, triangles, p 1.6 mV).

usage: python3 analysis/plot_vgTrend.py [out.png]

Runs: vgTrend 56035633 (Vg -1.5, -1, -0.5, 0 V with N0 references, and +1 V with cuts, all to Vd <= 1.5 V) and
convChk 54639674 task 6 (Vg -2 V, cut here at 1.5 V). Metrics as in plot_convChk.fall: onset = Vd of the running peak
before the largest fall, v50 = first Vd point at or below half that peak, DD = the fall. Model output only.
"""
import glob
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import IDVD, cli, read_csv  # noqa: E402
import plot_convChk as cc  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
VT = "results/20261219_vgTrend"
CASES = [(-2.0, "results/20261208_convChk", "conv_vgm2_dv0.00625_sin_c3d_B", None),
         (-1.5, VT, "vgt_vg-1.5_sin_c3d_B", "vgt_vg-1.5_sin_c3d_N0"),
         (-1.0, VT, "vgt_vg-1.0_sin_c3d_B", "vgt_vg-1.0_sin_c3d_N0"),
         (-0.5, VT, "vgt_vg-0.5_sin_c3d_B", "vgt_vg-0.5_sin_c3d_N0"),
         (0.0, VT, "vgt_vg0.0_sin_c3d_B", "vgt_vg0.0_sin_c3d_N0"),
         (1.0, VT, "vgt_vg1.0_sin_c3d_B_cuts", None)]


def load(run, lab):
    d = read_csv(glob.glob(f"{run}/task_*/{lab}_IdVd.csv")[0])
    return d[d[:, IDVD["vd"]] <= 1.5 + 1e-9]


def main(out="figures/rad/fpfix/vgtrend.png"):
    out = os.path.abspath(out)
    os.chdir(ROOT)
    cmap = plt.get_cmap("viridis")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4))
    rows = []
    for k, (vg, run, lab, _) in enumerate(CASES):
        d = load(run, lab)
        v, i = d[:, IDVD["vd"]], d[:, IDVD["id_dev"]]
        f = cc.fall(d)
        j0 = int(np.argmax(v >= f["onset"]))
        v50 = v[j0 + int(np.argmax(i[j0:] <= f["peak"] / 2))]
        rows.append((vg, f["onset"], v50, f["dd"], f["depth"]))
        a1.semilogy(v, np.clip(i, 1e-4, None), color=cmap(k / (len(CASES) - 1)), lw=1.4, label=f"Vg {vg:+.1f} V")
    a1.set_xlim(0, 1.5)
    a1.set_ylim(1e-3, 5e2)
    a1.set_xlabel("Vd (V)")
    a1.set_ylabel("Id (mA/mm)")
    a1.set_title("SiN, band 2e17 + strike B (T, p 1.6 mV)", fontsize=10)
    a1.legend(fontsize=8, loc="upper right", ncol=2)
    r = np.array(rows)
    a2.plot(r[:, 0], r[:, 1], "o-", color="#1f5fae", label="onset (peak before the fall)")
    a2.plot(r[:, 0], r[:, 2], "s--", color="#c2410c", label="half-way point (v50)")
    a2.set_xlabel("Vg (V)")
    a2.set_ylabel("Vd (V)")
    a2.set_title("Model: onset comes earlier at more positive Vg", fontsize=10)
    a2.legend(fontsize=8)
    for ax in (a1, a2):
        ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out, dpi=160)
    print("wrote", out)
    print("Vg, onset, v50, DD (mA/mm), depth to 1.5 V (dec)")
    for vg, o, h, dd, dp in rows:
        print(f"  {vg:+.1f}  {o:.4f}  {h:.4f}  {dd:.1f}  {dp:.2f}")


if __name__ == "__main__":
    main(*cli(__doc__, 0))
