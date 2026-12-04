"""Mesh check of the 28 V strike series on the corrected FP contact (fx* runs, 2026-11-24/25): the fixed-geometry versions
of figures/rad/step28/mesh_series.png, mesh_deliverable.png and meshchk_steps.png. SiN, 28 V stress (scale 6e17) plus
0-3 plain strikes at y 0.8 / 1.6 / 2.4 um, Id-Vd at Vg +1 V. Model output only.

Meshes: library (the 28 V stress library, 9.5-17 nm at y 0.76-0.90, 5 nm at 1.6 and 2.4), m10 (10 nm uniform over y
0.3-2.6 um; fixed-box stress fxMeshStressM10 52357005), m5fix (library with a true 5 nm over y 0.64-0.96) and m2p5 (2.5 nm
patches at all three strike sites); the m5fix and m2p5 states are fpFixMesh 52135538.
Runs: fxRadStepA-F 52610348-52610353 (library), fxMeshChkLoad_m10 52610359, fxMeshChkLoad_m5fix 52610360,
fxRadStepM 52610363, fxRadStepM2 52610364, fxRadStepM3 52610365.

Settings are the keys of plot_meshSeries.SETS (labels there with the prefix fx_ and the mesh prefix). Drops are counted
and marked with the table rule, common.drop_episodes(v, i, DROP_MIN_TABLE, 'hyst'); x: the curve stopped before 12 V.

Writes, into the out dir (default figures/rad/fpfix):
  mesh_series_fixed.png       every setting x mesh
  mesh_deliverable_fixed.png  the old deliverable rows (lev30_n8, lev40_n7) with pre-irradiation and the refit Nov 11 model
  meshchk_steps_fixed.png     the six meshchk cases on library / m10 / m5fix
and prints the drops of every curve.
usage: python3 analysis/plot_fxMeshSeries.py [out dir]
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, "analysis")
from common import DROP_MIN_TABLE, drop_values, read_glob  # noqa: E402
from plot_fxSeries28 import NOV11, PRE, RAMP, fx_curves, mark_drops, ndrops  # noqa: E402
from plot_meshSeries import SETS  # noqa: E402

RUNS = ["results/20261124_fxRadStep[A-F]/task_*", "results/20261124_fxMeshChkLoad_*/task_*",
        "results/20261124_fxRadStepM/task_*", "results/20261124_fxRadStepM2/task_*", "results/20261124_fxRadStepM3/task_*"]
MESHES = [("library (9.5-17 nm at y 0.8)", ("fx_",)), ("10 nm uniform (m10)", ("fx_M_m10_", "fx_m10_")),
          ("5 nm at y 0.8 (m5fix)", ("fx_M_m5fix_", "fx_m5fix_")), ("2.5 nm at the strikes (m2p5)", ("fx_M_m2p5_",))]
SETS_FX = {k: (t.replace(" (row A)", ", row A"), labs) for k, (t, labs) in SETS.items()}
CHK = [("C_p1.5_N0", "stress only"), ("A_p1.5e+18_n6e+18_N1", "1 strike, 6e18 (y 0.8)"),
       ("B_n6e18_N2", "2 strikes, 6e18 (0.8, 1.6)"), ("A_p1.5e+18_n6e+18_N3", "3 strikes, 6e18 (0.8, 1.6, 2.4)"),
       ("E_lev0.4_n6e18_N2", "2 strikes, 6e18, trap 0.40 eV"), ("C_p1.5_n8e18_N2", "2 strikes, 8e18")]


def find(C, prefixes, lab):
    for p in prefixes:
        if p + lab in C:
            return C[p + lab]
    return None


def pl(n):
    return "s" if n != 1 else ""


def series(C, out, keys, refs=False):
    pre, nov = read_glob(PRE["sin"], min_rows=3), read_glob(NOV11, min_rows=3)
    fig, axs = plt.subplots(len(keys), len(MESHES), figsize=(4.5 * len(MESHES), 3.5 * len(keys) + 0.6), squeeze=False,
                            sharex=True)
    for r, key in enumerate(keys):
        title, labs = SETS_FX[key]
        print(f"== {title}")
        for c, (mname, prefixes) in enumerate(MESHES):
            ax = axs[r][c]
            if refs:
                ax.plot(pre[:, 0], pre[:, 1], color="#c5c9ce", lw=1.2, ls="--", label="pre-irradiation")
                ax.plot(nov[:, 0], nov[:, 1], color="#7a808a", lw=1.1, ls=":", label="Nov 11 model, refit")
            got = 0
            for n in range(4):
                d = find(C, prefixes, labs[n])
                if d is None:
                    continue
                got += 1
                k = ndrops(d)
                ax.plot(d[:, 0], d[:, 1], color=RAMP["sin"][n], lw=2.0 if n else 1.5, ls="-" if n else "--",
                        label=f"{n} strike{pl(n)}: {k} drop{pl(k)}")
                mark_drops(ax, d, RAMP["sin"][n])
                ds = drop_values(d[:, 0], d[:, 1], DROP_MIN_TABLE, "hyst")
                txt = "; ".join(f"{a:.1f}-{b:.1f} V {x:.0f}->{y:.0f}" for a, b, x, y in ds)
                print(f"   {mname:30s} N{n}: {len(ds)} drops  {txt}   (to {d[-1, 0]:.1f} V)")
            if not got:
                ax.text(0.5, 0.5, "not run", ha="center", va="center", transform=ax.transAxes, color="#8a8f98")
            ax.set_xlim(0, 12.2)
            ax.set_ylim(0, 560)          # room for the legend above the curves
            ax.grid(color="#e3e5e8", lw=0.8)
            ax.spines[["top", "right"]].set_visible(False)
            ax.tick_params(labelbottom=True)
            ax.set_title(f"{title}\n{mname}", fontsize=9.5, loc="left")
            if got:
                ax.legend(loc="upper right", fontsize=7.5, frameon=False, ncol=2, columnspacing=1.0, handlelength=1.6)
            if c == 0:
                ax.set_ylabel("Id (mA/mm), Vg +1 V")
            if r == len(keys) - 1:
                ax.set_xlabel("Vd (V)")
    fig.suptitle("SiN, corrected FP contact, 28 V stress (scale 6e17) + 0-3 plain strikes at y 0.8 / 1.6 / 2.4 um on four "
                 "meshes.\nArrows and counts: drops >= 8 mA/mm (table rule, hyst); x: stopped before 12 V"
                 + ("; pre-irradiation runs off the top" if refs else "") + ".", fontsize=11, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.55 / (3.5 * len(keys) + 0.6)))
    fig.savefig(out, dpi=130)
    plt.close(fig)
    print("wrote", out)


def meshchk(C, out):
    cols = [("fx_", "library (9.5-17 nm at y 0.8)", "#9aa0a8"), ("fx_m10_", "10 nm uniform", "#2f62a8"),
            ("fx_m5fix_", "5 nm at y 0.8", "#b8460f")]
    fig, axs = plt.subplots(2, 3, figsize=(14.5, 7.8), sharex=True)
    for ax, (lab, title) in zip(axs.ravel(), CHK):
        for p, name, col in cols:
            d = C.get(p + lab)
            if d is None:
                continue
            k = ndrops(d)
            ax.plot(d[:, 0], d[:, 1], color=col, lw=2.0, label=f"{name}: {k} drop{pl(k)}")
            mark_drops(ax, d, col)
        ax.set_title(f"{title}  ({lab})", fontsize=10, loc="left")
        ax.set_xlim(0, 12.2)
        ax.set_ylim(0, None)
        ax.grid(color="#e3e5e8", lw=0.8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(loc="lower right", fontsize=8.5, frameon=False)
    for ax in axs[1]:
        ax.set_xlabel("Vd (V)")
    for ax in axs[:, 0]:
        ax.set_ylabel("Id (mA/mm), Vg +1 V")
    fig.suptitle("SiN, corrected FP contact, 28 V stress (scale 6e17) + strikes: the same cases on three meshes "
                 "(fxMeshChkLoad_m10 / _m5fix).\nDrops >= 8 mA/mm, table rule (hyst).", fontsize=11, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(out, dpi=140)
    plt.close(fig)
    print("wrote", out)


def main(outdir="figures/rad/fpfix"):
    C = fx_curves(RUNS)
    series(C, f"{outdir}/mesh_series_fixed.png", tuple(SETS_FX))
    series(C, f"{outdir}/mesh_deliverable_fixed.png", ("lev30_n8", "lev40_n7"), refs=True)
    meshchk(C, f"{outdir}/meshchk_steps_fixed.png")


if __name__ == "__main__":
    main(*sys.argv[1:])
