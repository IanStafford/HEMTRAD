"""Round S remade on the corrected FP contact (fxRad28strikeL 52610347, 2026-11-24): the fixed-geometry version of
figures/rad/strike28/strike28_1.5e18.png and strike28_2e18.png. 28 V stress (Vg -10 / Vd 28 V) loaded from the fixed
library, stress damage scale 6e17 and 8e17 (labels p1.5e+18 / p2e+18, the pre-fix names; x 0.4), plus 0-3 plain
Gaussian strikes of 3e18 (sigma 40 nm) at y 0.8 / 1.6 / 2.4 um; Id-Vd at Vg +1 V to 10 V, SiN and HighK. The
pre-irradiation curves are the fixed-contact fpFixPre 52134553 runs. Drops: common.drop_episodes(v, i, DROP_MIN_TABLE,
'hyst'), marked with arrows and counted in the legend. Model output only.
usage: python3 analysis/plot_fxStrike28.py [out.png, default figures/rad/fpfix/strike28_fixed.png]
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, "analysis")
from common import STRIKE_HK_28, STRIKE_SIN_28, read_glob  # noqa: E402
from plot_fxSeries28 import PRE, fx_curves, mark_drops, ndrops  # noqa: E402

RUN = "results/20261124_fxRad28strikeL/task_*"
SCALES = (("1.5e+18", "6e17"), ("2e+18", "8e17"))
DECKS = (("sin", "SiN", STRIKE_SIN_28), ("hk", "HighK", STRIKE_HK_28))


def main(out="figures/rad/fpfix/strike28_fixed.png"):
    C = fx_curves([RUN])
    fig, axs = plt.subplots(2, 2, figsize=(12.5, 9.0), sharex=True, sharey=True)
    for r, (p, real) in enumerate(SCALES):
        for c, (deck, name, ramp) in enumerate(DECKS):
            ax = axs[r][c]
            pre = read_glob(PRE[deck], min_rows=3)
            ax.plot(pre[:, 0], pre[:, 1], color="#9aa0a8", lw=1.6, ls=(0, (5, 3)), label="pre-irradiation (fixed contact)")
            for n in range(4):
                d = C.get(f"fx_{deck}28_p{p}_N{n}")
                if d is None:
                    continue
                k = ndrops(d)
                ax.plot(d[:, 0], d[:, 1], color=ramp[n], lw=3.0 if n == 3 else 1.6, zorder=3 if n == 3 else 2,
                        label=f"{n} strike{'s' if n != 1 else ''}: {k} drop{'s' if k != 1 else ''}, {d[-1, 1]:.0f} mA/mm at 10 V")
                mark_drops(ax, d, ramp[n], vend=10.0)   # round S ran to 10 V
            ax.set_title(f"{name}, stress scale {real} (label p{p})", fontsize=11.5, loc="left")
            ax.set_xlim(0, 10.2)
            ax.set_ylim(0, 1100)
            ax.grid(color="#e3e5e8", lw=0.8)
            ax.spines[["top", "right"]].set_visible(False)
            ax.tick_params(labelbottom=True)
            ax.legend(frameon=False, fontsize=8.5, loc="center right" if deck == "sin" else "lower right")
        axs[r][0].set_ylabel("Id (mA/mm) at Vg +1 V")
    for ax in axs[1]:
        ax.set_xlabel("Vd (V)")
    fig.suptitle("Round S on the corrected contact (fxRad28strikeL): 28 V stress + 0-3 strikes of 3e18 at y 0.8 / 1.6 / 2.4 um."
                 "\nDrops >= 8 mA/mm, table rule (hyst), arrows. Model output.", fontsize=11.5, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    print("wrote", out)


if __name__ == "__main__":
    main(*sys.argv[1:])
