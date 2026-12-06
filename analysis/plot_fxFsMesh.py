"""Mesh check of the field-scaled strike cases (Dec 3-6): the fxFieldStrike1 / data-pack cases on the library mesh (10 nm at
the strikes) against the same cases on fs5 (true 5 nm over y 0.40-2.56 um) and fs2p5 (2.5 nm over y 0.40-0.70 um), each
from its own 28 V stress (fxFsMeshStress 54018785, fxFsMeshResume 54243913) loaded by fxFsMeshLoad 54018786.
Band 2e17 / trap 0.30 with 0-3 strikes of 8e17, band 3e17 / trap 0.40 with 0-1 strike, HighK band 2e17 with 0-1 strike.
Drop episodes by the table rule (common.drop_episodes, hyst, 8 mA/mm) are marked with dots at their start and end.
Model output only. Cases without a run (HighK on fs2p5, the band 3e17 no-strike case on the library mesh) are left out; the table lists every case.
usage: python3 analysis/plot_fxFsMesh.py [out.png]"""
import glob
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, "analysis")
from common import CAT, DROP_MIN_TABLE, GREY_REF, GRID_LIGHT, cli, drop_episodes, read_csv  # noqa: E402

LIB = "results/20261125_fxFieldStrike1"
N0LIB = "results/20261122_fpFixScale28"
LOAD = "results/20261203_fxFsMeshLoad"
# (deck, case) -> library-mesh label and run folder (None: no library run of that case)
CASES = [("sin", "d2e17_b8e17_N0", "fpscale28_sin_d2e17", N0LIB), ("sin", "d2e17_b8e17_N1", "fx_fs1_sin_d2e17_b8e17_N1", LIB),
         ("sin", "d2e17_b8e17_N2", "fx_fs1_sin_d2e17_b8e17_N2", LIB), ("sin", "d2e17_b8e17_N3", "fx_fs1_sin_d2e17_b8e17_N3", LIB),
         ("sin", "d3e17_b8e17_lev0.4_N0", None, None), ("sin", "d3e17_b8e17_lev0.4_N1", "fx_fs1_sin_d3e17_b8e17_lev0.4_N1", LIB),
         ("hk", "d2e17_b8e17_N0", "fpscale28_hk_d2e17", N0LIB), ("hk", "d2e17_b8e17_N1", "fx_fs1_hk_d2e17_b8e17_N1", LIB)]
MESHES = (("library (10 nm)", GREY_REF, "-", 2.6), ("fs5 (5 nm)", CAT[0], "-", 1.6), ("fs2p5 (2.5 nm)", CAT[1], "--", 1.6))


def find(run, label):
    if run is None:
        return None
    g = glob.glob(f"{run}/task_*/{label}_IdVd.csv")
    d = read_csv(g[0]) if g else None
    return d if d is not None and len(d) > 4 else None


def episodes(d):
    return drop_episodes(d[:, 0], d[:, 1], DROP_MIN_TABLE, "hyst")


def describe(d):
    if d is None:
        return "not run / not finished"
    eps = episodes(d)
    s = "; ".join(f"{d[a, 1]:.0f}->{d[b, 1]:.0f} at {d[a, 0]:.2f}-{d[b, 0]:.2f} V" for a, b in eps)
    return f"{len(eps)} drop{'s' if len(eps) != 1 else ''}, {d[-1, 1]:.0f} mA/mm at {d[-1, 0]:.1f} V" + (f" | {s}" if s else "")


def title(deck, case):
    band, _, rest = case.partition("_b8e17")
    n = rest.rsplit("_N", 1)[1]
    trap = "0.40" if "lev0.4" in rest else "0.30"
    return f"{'SiN' if deck == 'sin' else 'HighK'}, band {band[1:]}, trap {trap} eV, {n} strike{'s' if n != '1' else ''}"


def main(out="figures/rad/fpfix/fsmesh_check.png"):
    fig, axs = plt.subplots(2, 4, figsize=(17, 8.2), sharex=True, sharey=True)
    for ax, (deck, case, lib_label, lib_run) in zip(axs.flat, CASES):
        curves = (find(lib_run, lib_label), find(LOAD, f"fx_fsm_{deck}_fs5_{case}"), find(LOAD, f"fx_fsm_{deck}_fs2p5_{case}"))
        print(title(deck, case))
        for (name, col, ls, lw), d in zip(MESHES, curves):
            print(f"  {name:16s} {describe(d)}")
            if d is None:
                continue
            ax.plot(d[:, 0], d[:, 1], color=col, ls=ls, lw=lw, label=f"{name}: {len(episodes(d))} drop{'s' if len(episodes(d)) != 1 else ''}")
            for a, b in episodes(d):
                ax.plot(d[[a, b], 0], d[[a, b], 1], "o", ms=4.5, color=col, mec="white", mew=0.8, zorder=3)
        ax.set_title(title(deck, case), fontsize=10.5, loc="left")
        ax.set_xlim(0, 12)
        ax.set_ylim(0, 1000)
        ax.grid(color=GRID_LIGHT, lw=0.8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False, fontsize=8.5, loc="center right")
    for ax in axs[:, 0]:
        ax.set_ylabel("Id at Vg +1 V (mA/mm)")
    for ax in axs[-1]:
        ax.set_xlabel("Vd (V)")
    fig.suptitle("Mesh check of the field-scaled strikes (28 V stress, strikes 8e17 at 5e5 V/cm x (E/5e5)$^4$, sigma 30 nm; "
                 "dots: start and end of each drop of 8 mA/mm or more)", x=0.01, ha="left", fontsize=12)
    fig.tight_layout()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig.savefig(out, dpi=130)
    print("wrote", out)


if __name__ == "__main__":
    cli(__doc__)
    main(*sys.argv[1:])
