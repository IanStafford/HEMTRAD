"""Field-scaled strikes, rounds H and I remade on the corrected FP contact (fxRadStepH 52610355, fxRadStepI 52610356;
stress-only references from fxRadStepC 52610350): the fixed-geometry versions of figures/rad/step28/fieldstrike_H.png,
fieldscaled_series.png and fieldscaled_segments.png. 28 V stress (scale 6e17), Vg +1 V, library mesh. Model output only.

Field-scaled strike damage is the Gaussian density times (E/E_ref)^m (gaussFieldM m, E_ref 5e5 V/cm, the stored 28 V
stress field). The labels keep the pre-fix densities; the runs used 0.4 times them for field-scaled strikes
(radparams.R_28V), and the unscaled ('nofm') strike as labelled.

Writes:
  <prefix>_fixed.png           top row: one strike at y 0.5 um (round H): none, 3e18 unscaled, field-scaled m 4 at
                               label 3e18 and 2e18 (run 1.2e18 and 8e17); bottom row: 0-3 field-scaled strikes over
                               y 0.65 / 0.6 / 0.55 um (round I band b: label 2e18 / 6e17 / 2e17, run 8e17 / 2.4e17 / 8e16).
                               SiN left, HighK right.
  <prefix>_segments_fixed.png  the WHAT-IF of plot_radStepFS.segments (not a simulation), same method: if each strike
                               switched only its own share f of the gate width and the columns carried current
                               independently, Id = (1 - k f) Id_0 + f sum_i Id_i for k strikes, with Id_0 the stress-only
                               curve and Id_i the full-width 2D curve of single field-scaled strike i at y 0.5 um
                               (round I, label 1e18, 6e17, 3e17 in that order; run 4e17, 2.4e17, 1.2e17). The sum is
                               drawn only up to the shortest of the curves it uses.
Drops are counted and marked with common.drop_episodes(v, i, DROP_MIN_TABLE, 'hyst'); the sums are evaluated on the runs' 0.1 V
grid, so their counts use the same rule on that grid.
usage: python3 analysis/plot_fxFieldScaled.py [out prefix, default figures/rad/fpfix/fieldscaled] [f, default 0.25]
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, "analysis")
from common import BLUE, ORANGE  # noqa: E402
from plot_fxSeries28 import RAMP, drops, fx_curves, mark_drops, ndrops  # noqa: E402

RUNS = ["results/20261124_fxRadStepC/task_*", "results/20261124_fxRadStepH/task_*", "results/20261124_fxRadStepI/task_*"]
N0 = {"sin": "fx_C_p1.5_N0", "hk": "fx_C_hk_p1.5_n6e18_N0"}
NAME = {"sin": "SiN", "hk": "HighK"}
H_KEYS = (("none", "no strike (stress only)", "#9aa0a8", "--", 1.8),
          ("nofm_n3e18", "3e18, unscaled", None, ":", 2.4),
          ("fm4_n2e18", "label 2e18 (run 8e17) x (E/E_ref)^4", None, "-", 1.5),
          ("fm4_n3e18", "label 3e18 (run 1.2e18) x (E/E_ref)^4", None, "-", 2.6))


def pl(n):
    return "s" if n != 1 else ""


def style(ax):
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 1100)
    ax.grid(color="#e3e5e8", lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)


def series(C, out):
    fig, axs = plt.subplots(2, 2, figsize=(13.0, 9.6), sharex=True, sharey=True)
    for c, deck in enumerate(("sin", "hk")):
        col = ORANGE if deck == "sin" else BLUE
        ax = axs[0][c]
        for key, name, cc, ls, lw in H_KEYS:
            d = C.get(N0[deck] if key == "none" else f"fx_H_{deck}_{key}_N1")
            if d is None:
                continue
            k = ndrops(d)
            ax.plot(d[:, 0], d[:, 1], ls=ls, color=cc or col, lw=lw, alpha=0.75 if key == "fm4_n2e18" else 1.0,
                    label=f"{name}: {k} drop{pl(k)}, {d[-1, 1]:.3g} mA/mm at {d[-1, 0]:.0f} V")
            mark_drops(ax, d, cc or col)
        ax.set_title(f"{NAME[deck]}: one strike at y 0.5 um, T-gate head edge (round H)", fontsize=11, loc="left")
        ax = axs[1][c]
        for n in range(4):
            d = C.get(N0[deck] if n == 0 else f"fx_I_{deck}_bandb_N{n}")
            if d is None:
                continue
            k = ndrops(d)
            ax.plot(d[:, 0], d[:, 1], color=RAMP[deck][n], lw=2.4 if n else 1.8, ls="-" if n else "--",
                    label=f"{n} strike{pl(n)}: {k} drop{pl(k)}, {d[-1, 1]:.0f} mA/mm at {d[-1, 0]:.0f} V")
            mark_drops(ax, d, RAMP[deck][n])
        ax.set_title(f"{NAME[deck]}: 0-3 field-scaled strikes at y 0.65 / 0.6 / 0.55 um (round I, band b)",
                     fontsize=11, loc="left")
        for a in axs[:, c]:
            style(a)
            a.tick_params(labelbottom=True)
            a.legend(loc="center right" if deck == "sin" else "lower right", fontsize=8.5, frameon=False)
    lows = []
    for key in ("fm4_n3e18", "fm4_n2e18"):
        m = C[f"fx_H_sin_{key}_N1"]
        lows.append(float(np.min(m[m[:, 0] >= 0.5, 1])))
    axs[0][0].annotate(f"field-scaled: falls to {lows[0]:.0e} (label 3e18)\nand {lows[1]:.0e} mA/mm (label 2e18)",
                       xy=(4.0, 2), xytext=(2.6, 170), fontsize=9.5, color="#5a1d04",
                       arrowprops=dict(arrowstyle="->", color="#5a1d04", lw=1))
    for a in axs[1]:
        a.set_xlabel("Vd (V)")
    for a in axs[:, 0]:
        a.set_ylabel("Id (mA/mm), Vg +1 V")
    fig.suptitle("Field-scaled strikes on the corrected contact (fxRadStepH / I), 28 V stress, scale 6e17: HighK stays on its "
                 "stress-only curve, SiN has one drop that deepens with the strikes.\nDrops >= 8 mA/mm, table rule (hyst), "
                 "arrows. Field-scaled densities: label x 0.4 = run value. Model output.", fontsize=10.5, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("wrote", out)


def segments(C, out, f):
    fig, axs = plt.subplots(1, 2, figsize=(13.0, 5.4))
    for ax, deck in zip(axs, ("sin", "hk")):
        base = C[N0[deck]]
        parts = [C[f"fx_I_{deck}_y0.5_n{n}_N1"] for n in ("1e+18", "6e+17", "3e+17")]
        vmax = min(d[-1, 0] for d in [base] + parts)
        v = np.round(np.arange(0.0, vmax + 1e-9, 0.1), 3)
        i0 = np.interp(v, base[:, 0], base[:, 1])
        ip = [np.interp(v, d[:, 0], d[:, 1]) for d in parts]
        print(f"== {NAME[deck]} (to {vmax:.1f} V)")
        for k in range(4):
            tot = (1.0 - k * f) * i0 + f * sum(ip[:k])
            d = np.column_stack([v, tot])
            nd = ndrops(d)
            ax.plot(v, tot, color=RAMP[deck][k], lw=2.4 if k else 1.8, ls="-" if k else "--",
                    label=f"{k} strike{pl(k)}: {nd} drop{pl(nd)}")
            mark_drops(ax, d, RAMP[deck][k], vend=vmax)
            ep = "; ".join(f"{v[a]:.1f}-{v[b]:.1f} V {tot[a]:.0f}->{tot[b]:.0f}" for a, b in drops(d))
            print(f"   {k} strikes: {nd} drops, Id at {v[-1]:.1f} V {tot[-1]:.0f}   {ep}")
        ax.set_title(f"{NAME[deck]}: what-if, each strike switches {f:.0%} of the width", fontsize=11.5, loc="left")
        ax.set_xlabel("Vd (V)")
        style(ax)
        if deck == "sin":
            ax.set_ylim(0, 450)          # SiN zoomed: the steps all sit below 400 mA/mm
        ax.legend(loc="lower right", fontsize=9.5, frameon=False)
    for ax in axs:
        ax.set_ylabel("Id (mA/mm), Vg +1 V")
    fig.suptitle("Corrected contact, 28 V stress (scale 6e17). NOT a simulation: weighted sum of full-width 2D curves, "
                 "independent columns.\nStrikes: single field-scaled strikes at y 0.5 um, label 1e18 / 6e17 / 3e17 (run "
                 "4e17 / 2.4e17 / 1.2e17), fxRadStepI. Drops >= 8 mA/mm, table rule (hyst), on the 0.1 V grid of the runs.",
                 fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("wrote", out)


def main(prefix="figures/rad/fpfix/fieldscaled", f="0.25"):
    C = fx_curves(RUNS)
    series(C, f"{prefix}_fixed.png")
    segments(C, f"{prefix}_segments_fixed.png", float(f))


if __name__ == "__main__":
    main(*sys.argv[1:])
