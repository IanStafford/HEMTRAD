"""HfO2 (HighK deck) with band 2e17 + strike B to Vd 8 V (hk8V, 2026-12-14): does the HfO2 device stay flat above 4 V,
where every earlier HfO2 run with B stopped? Model output only (FLOOXS triangles, lean mesh, 28 V stress state
loaded, p = Vd_step / fillIters = 0.00625 / 4 = 0.0016, the converged protocol of kb/results/p-convergence.md).

usage: ~/venvs/render/bin/python analysis/plot_hk8V.py [out.png]   (default figures/rad/fpfix/hk8v.png)

Runs (files <label>_IdVd.csv: Vd, Id mA/mm, ...):
  hk8V 55722082 (results/20261214_hk8V): task 0 = hk8_conv_hk_dv0.00625_hk_c3d_B (Vg +1 V, the convBatch 54566907
      task 17 line with Vd_max 8), task 1 = hk8_conv_vgm2_dv0.00625_hk_c3d_B (Vg -2 V, the convChk 54639674 task 8
      line), task 2 = hk8_conv_vgm2_dv0.025_hk_pre (HfO2 pre-irradiation at Vg -2 V, the convChk task 10 line).
  HfO2 pre at Vg +1 V: r3dG1 54379369 task 1 (results/20261205_r3dG1, r3dg1_hk_pre, 0.25 V steps to 12 V).
  The earlier 4 V runs (convBatch task 17, convChk task 8) are overlaid as a check: they should coincide to 4 V.
Top: Id-Vd, B against pre, at each Vg. Bottom: the loss against pre in %, and dId/dVd of B (a collapse would make
it negative). Prints the losses, the number of falling steps and the smallest slope.
"""
import glob
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from common import cli

SURF, INK, INK2, MUTED, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
C_B, C_PRE = "#2a78d6", "#898781"
R = "results/"
CASES = [("Vg +1 V", R + "20261214_hk8V/task_0/hk8_conv_hk_dv0.00625_hk_c3d_B_IdVd.csv",
          R + "20261205_r3dG1/task_1/r3dg1_hk_pre_IdVd.csv", R + "20261207_convBatch/task_17/*_IdVd.csv"),
         ("Vg −2 V", R + "20261214_hk8V/task_1/hk8_conv_vgm2_dv0.00625_hk_c3d_B_IdVd.csv",
          R + "20261214_hk8V/task_2/hk8_conv_vgm2_dv0.025_hk_pre_IdVd.csv", R + "20261208_convChk/task_8/*_IdVd.csv")]
plt.rcParams.update({"font.family": ["Nimbus Sans", "DejaVu Sans"], "font.size": 10, "axes.edgecolor": AXIS,
                     "axes.labelcolor": INK2, "xtick.color": MUTED, "ytick.color": MUTED, "figure.facecolor": SURF,
                     "axes.facecolor": SURF, "savefig.facecolor": SURF})


def rd(p):
    a = np.loadtxt(p, delimiter=",", comments="#", ndmin=2, usecols=(0, 1))
    return a[:, 0], a[:, 1]


def main(argv):
    args = cli(__doc__, 0, argv)
    out = args[0] if args else "figures/rad/fpfix/hk8v.png"
    fig, axs = plt.subplots(2, 2, figsize=(13, 8.2), dpi=110, gridspec_kw=dict(height_ratios=[1.3, 1], hspace=0.38,
                                                                             wspace=0.22, top=0.84, bottom=0.08,
                                                                             left=0.07, right=0.97))
    fig.text(0.07, 0.95, "HfO₂ with strike B stays flat to Vd 8 V", fontsize=18, color=INK, weight="bold")
    fig.text(0.07, 0.915, "After the 28 V stress: band 2e17 + strike B, converged protocol (p 0.0016, triangles); "
             "earlier runs stopped at 4 V (dotted line).", fontsize=11, color=INK2)
    for j, (name, fb, fp, old) in enumerate(CASES):
        vb, ib = rd(fb)
        vp, ip = rd(fp)
        a, b = axs[0, j], axs[1, j]
        a.plot(vp, ip, color=C_PRE, lw=2, label="pre-irradiation")
        a.plot(vb, ib, color=C_B, lw=2, label="band 2e17 + B, to 8 V (hk8V)")
        olds = glob.glob(old)
        if olds:
            vo, io = rd(olds[0])
            a.plot(vo, io, color=INK, lw=1, ls=(0, (2, 2)), label="earlier run, to 4 V")
            m = vo <= 4.0
            print(f"{name}: max |B - earlier| to 4 V = {np.max(np.abs(np.interp(vo[m], vb, ib) - io[m])):.2e} mA/mm")
        a.set_xlim(0, 8.05)
        a.set_ylim(0, None)
        a.set_title(f"{name}: Id–Vd", loc="left", fontsize=11, color=INK)
        a.set_xlabel("Vd (V)")
        a.set_ylabel("Id (mA/mm)")
        a.legend(loc="lower right", frameon=False, fontsize=9)
        loss = 100.0 * (1.0 - ib / np.interp(vb, vp, ip))
        slope = np.gradient(ib, vb)
        ok = vb >= 0.5
        b.plot(vb[ok], loss[ok], color=C_B, lw=2)
        b.set_ylabel("loss against pre (%)", color=C_B)
        b.set_xlim(0, 8.05)
        b.set_ylim(0, max(25, 1.15 * loss[ok].max()))
        b.set_xlabel("Vd (V)")
        falls = int((np.diff(ib) < 0).sum())
        b.set_title(f"{name}: loss {loss[np.argmin(abs(vb - 4))]:.1f}% at 4 V, {loss[-1]:.1f}% at 8 V; "
                    f"falling steps: {falls}; dId/dVd at 8 V {slope[-1]:+.1f} mA/mm/V", loc="left", fontsize=10,
                    color=INK)
        print(f"{name}: loss at 1/2/4/6/8 V = " + " / ".join(f"{np.interp(v, vb, loss):.1f}" for v in (1, 2, 4, 6, 8))
              + f" %; falling steps {falls} of {len(ib) - 1}; min slope {slope[ok].min():+.2f} mA/mm/V at "
              f"{vb[ok][np.argmin(slope[ok])]:.3f} V")
        for ax in (a, b):
            ax.axvline(4.0, color=MUTED, lw=1, ls=":")
            ax.grid(True, color=GRID, lw=0.6)
            ax.set_axisbelow(True)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
    fig.savefig(out)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1:])
