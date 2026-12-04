"""28 V damage-scale refit on the corrected FP contact (2026-11-24): the fixed-geometry version of
figures/rad/step28/rad28fit.png. Stress-only Id-Vd at Vg +1 V after the Vg -10 / Vd 28 V stress for every damage scale
(damPeak) of fpFixScale28 (HighK 52354341, SiN 52385669: 1e17-1.5e18) and fpFixScale28b (52585664: SiN 5.5e17 / 6e17 /
6.5e17, HighK 6e17), against the old-contact reference at 1.5e18 (round C, radStepC 51799741: C_p1.5_N0 for SiN,
C_hk_p1.5_n6e18_N0 for HighK), with the fixed-contact pre-irradiation curves (fpFixPre 52134553). Model output only.

The legend gives each curve's drops (common.drop_episodes, DROP_MIN_TABLE, 'hyst': first drop Vd and Id before -> after)
and its rms difference from the old-contact curve over the Vd range both cover. 6e17 is the chosen scale (R_28V = 0.4).
A curve that stopped before 12 V ends with an x.
usage: python3 analysis/plot_fxScale28.py [out.png, default figures/rad/fpfix/scale28_fit.png]
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, "analysis")
from plot_fxSeries28 import PRE, drops, fx_curves  # noqa: E402
from common import read_glob  # noqa: E402

RUNS = ["results/20261122_fpFixScale28/task_*", "results/20261124_fpFixScale28b/task_*",
        "results/20261117_radStepC/task_*"]
OLD = {"sin": "C_p1.5_N0", "hk": "C_hk_p1.5_n6e18_N0"}
SCALES = {"sin": ("1e17", "2e17", "3e17", "5e17", "5.5e17", "6e17", "6.5e17", "7e17", "1e18", "1.5e18"),
          "hk": ("1e17", "2e17", "3e17", "5e17", "6e17", "7e17", "1e18", "1.5e18")}
CHOSEN = "6e17"


def ramp(deck, n):
    cmap = plt.get_cmap("Oranges" if deck == "sin" else "Blues")
    return [cmap(x) for x in np.linspace(0.32, 0.97, n)]


def rms(d, ref):
    vmax = min(d[-1, 0], ref[-1, 0])
    v = np.arange(0.1, vmax + 1e-9, 0.1)
    return float(np.sqrt(np.mean((np.interp(v, d[:, 0], d[:, 1]) - np.interp(v, ref[:, 0], ref[:, 1])) ** 2)))


def main(out="figures/rad/fpfix/scale28_fit.png"):
    C = fx_curves(RUNS)
    fig, axs = plt.subplots(1, 2, figsize=(14.5, 6.6), sharey=True)
    for ax, deck, name in zip(axs, ("sin", "hk"), ("SiN", "HighK")):
        pre = read_glob(PRE[deck], min_rows=3)
        ax.plot(pre[:, 0], pre[:, 1], color="#c5c9ce", lw=1.4, ls="--", label="pre-irradiation (fixed contact)")
        old = C[OLD[deck]]
        e = drops(old)
        txt = f"; drop {old[e[0][0], 1]:.0f} -> {old[e[0][1], 1]:.0f} at {old[e[0][0], 0]:.1f}-{old[e[0][1], 0]:.1f} V" if e else ""
        ax.plot(old[:, 0], old[:, 1], color="#14171F", lw=2.0, ls=(0, (2, 1.5)),
                label=f"old contact, 1.5e18 ({OLD[deck]}){txt}", zorder=4)
        print(f"== {name}")
        for col, s in zip(ramp(deck, len(SCALES[deck])), SCALES[deck]):
            d = C.get(f"fpscale28_{deck}_d{s}")
            if d is None:
                continue
            e = drops(d)
            dtxt = (f"{len(e)} drop, {d[e[0][0], 1]:.0f} -> {d[e[0][1], 1]:.0f} at {d[e[0][0], 0]:.1f}-{d[e[0][1], 0]:.1f} V"
                    if len(e) == 1 else f"{len(e)} drops")
            r = rms(d, old)
            stop = f", stops {d[-1, 0]:.1f} V" if d[-1, 0] < 11.95 else ""
            lab = f"fixed, {s}{' (chosen)' if s == CHOSEN else ''}: {dtxt}, rms {r:.0f}{stop}"
            print("  ", lab, f"Id end {d[-1, 1]:.0f}")
            ax.plot(d[:, 0], d[:, 1], color=col, lw=3.0 if s == CHOSEN else 1.5, label=lab, zorder=5 if s == CHOSEN else 3)
            if stop:
                ax.plot([d[-1, 0]], [d[-1, 1]], marker="x", ms=7, mew=1.8, color=col, zorder=6)
        ax.set_title(f"{name}, 28 V off-state stress (Vg -10 V), stress damage only", fontsize=11.5, loc="left")
        ax.set_xlabel("Vd (V)")
        ax.set_xlim(0, 12.2)
        ax.set_ylim(0, 1100)
        ax.grid(color="#e3e5e8", lw=0.8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False, fontsize=7.8, loc="upper center", bbox_to_anchor=(0.5, -0.11), ncol=1)
    axs[0].set_ylabel("Id (mA/mm) at Vg +1 V")
    fig.suptitle("28 V damage scale with the corrected FP contact: 6e17 reproduces the old-contact 1.5e18 curve "
                 "(SiN rms 12 mA/mm, HighK 2).\nDrops >= 8 mA/mm, table rule (hyst); rms over the common Vd range.",
                 fontsize=11, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    print("wrote", out)


if __name__ == "__main__":
    main(*sys.argv[1:])
