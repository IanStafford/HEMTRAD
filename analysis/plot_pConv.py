"""p-convergence of the SiN collapse (2026-12-07): Id-Vd at Vg +1 V on the lean mesh (FLOOXS 2D, triangles) for the
cases of vdStep 54545785, pConv 54551690 and convBatch 54566907 (the limit check at p 0.00078), against p = Vd_step / fillIters, the drain voltage added per fill pass.
p 0.025 (0.1 V steps, 4 fill passes) is the protocol of every earlier rad-era result. Panels: the accepted 28 V
stress-only model (band 6e17), one strike (N1, strike A of the 3D sweep), two strikes (N2), one strike at trap 0.40 eV,
the dense strike B (y 0.60 um at 3.2e18), and the drop size against p as the drawdown (largest fall from the running
maximum, to 4 V), which does not depend on the step (the 8 mA/mm hyst rule has per-step thresholds). Colour runs light
(p 0.025) to dark (p 0.00078). The dashed curve is the equal-p check: 0.1 V steps with 16 passes
(p 0.00625). Dots mark the start and end of each drop by the hyst rule. Model output only.
References (0.1 V, 4 passes): costLeanLoad 54341307 (N1, N2, 0.40 eV N1), r3dG1 54379369 (B).
Second figure (when the FANGS rectangle runs are present, r3dPquad 54551704 under QUAD): every case on triangles
(FLOOXS, solid) and on rectangles (FANGS 2D init_2d=quad, dashed; r3dBatchQ 54567288 for p 0.00078) at the four common
p (0.025, 0.00625, 0.0016, 0.00078), with
the no-strike N0 and HighK N1 controls, and the drop size against p for both element types.
usage: python3 analysis/plot_pConv.py [out.png] [out2.png]
    (defaults figures/rad/fpfix/pconv_series.png and figures/rad/fpfix/pconv_tri_quad.png)"""
import glob
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, "analysis")
from common import (CAT, GREY_REF, GRID_LIGHT, RAD_EDGE, RAD_LABEL, RAD_TICK, axes_rc, cli, drop_episodes,  # noqa: E402
                    read_csv, seq_cmap)

LEAN, VDS, PCV, G1 = ("results/20261205_costLeanLoad", "results/20261207_vdStep", "results/20261207_pConv",
                      "results/20261205_r3dG1")
CB, QB = "results/20261207_convBatch", "results/fangs_r3d/20261207_r3dBatchQ"
VMAX = 4.0
P_ALL = (0.025, 0.0125, 0.00625, 0.003125, 0.0015625, 0.00078125)
# case -> list of (p, run dir, label); the first entry of each case is the 0.1 V / 4-pass reference
CASES = [
    ("Stress only (band 6e17, the accepted 28 V model)", [
        (0.025, PCV, "pconv_dv0.1_f4_sin_c3d_band6e17"), (0.00625, PCV, "pconv_dv0.025_f4_sin_c3d_band6e17"),
        (0.0015625, PCV, "pconv_dv0.00625_f4_sin_c3d_band6e17"), (0.00078125, CB, "conv_lim_dv0.003125_sin_c3d_band6e17")]),
    ("One strike (N1 = strike A; band 2e17)", [
        (0.025, LEAN, "cost_lean_sin_c3d_d2e17_b8e17_N1"), (0.0125, VDS, "vdstep_dv05_sin_c3d_d2e17_b8e17_N1"),
        (0.00625, VDS, "vdstep_dv025_sin_c3d_d2e17_b8e17_N1"), (0.003125, PCV, "pconv_dv0.0125_f4_sin_c3d_N1"),
        (0.0015625, PCV, "pconv_dv0.00625_f4_sin_c3d_N1"), (0.00078125, CB, "conv_lim_dv0.003125_sin_c3d_N1")]),
    ("Two strikes (N2; band 2e17)", [
        (0.025, LEAN, "cost_lean_sin_c3d_d2e17_b8e17_N2"), (0.0125, VDS, "vdstep_dv05_sin_c3d_d2e17_b8e17_N2"),
        (0.00625, VDS, "vdstep_dv025_sin_c3d_d2e17_b8e17_N2"), (0.003125, PCV, "pconv_dv0.0125_f4_sin_c3d_N2"),
        (0.0015625, PCV, "pconv_dv0.00625_f4_sin_c3d_N2"), (0.00078125, CB, "conv_lim_dv0.003125_sin_c3d_N2")]),
    ("One strike, trap 0.40 eV (band 3e17)", [
        (0.025, LEAN, "cost_lean_sin_c3d_d3e17_b8e17_lev0.4_N1"),
        (0.0125, VDS, "vdstep_dv05_sin_c3d_d3e17_b8e17_lev0.4_N1"),
        (0.00625, VDS, "vdstep_dv025_sin_c3d_d3e17_b8e17_lev0.4_N1"),
        (0.003125, PCV, "pconv_dv0.0125_f4_sin_c3d_lev0.4_N1"), (0.0015625, PCV, "pconv_dv0.00625_f4_sin_c3d_lev0.4_N1"),
        (0.00078125, CB, "conv_lim_dv0.003125_sin_c3d_lev0.4_N1")]),
    ("Dense strike B (y 0.60 um, 3.2e18)", [
        (0.025, G1, "r3dg1_sin_c3d_B_y0.600_b3.2e18"), (0.0125, PCV, "pconv_dv0.05_f4_sin_c3d_B"),
        (0.00625, PCV, "pconv_dv0.025_f4_sin_c3d_B"), (0.0015625, PCV, "pconv_dv0.00625_f4_sin_c3d_B"),
        (0.00078125, CB, "conv_lim_dv0.003125_sin_c3d_B")]),
]
EQUAL_P = {1: (PCV, "pconv_dv0.1_f16_sin_c3d_N1"), 2: (PCV, "pconv_dv0.1_f16_sin_c3d_N2")}   # panel -> 0.1 V x 16


def load(run, label):
    g = sorted(glob.glob(f"{run}/task_*/{label}_IdVd.csv"))
    if not g:
        return None
    d = read_csv(g[0])
    return d[d[:, 0] <= VMAX + 1e-9]


def first_drop(d):
    """(start Vd, end Vd, Id start, Id end, size) of the first drop by the table rule, or None."""
    eps = drop_episodes(d[:, 0], d[:, 1], 8.0, "hyst")
    if not eps:
        return None
    a, b = eps[0]
    return d[a, 0], d[b, 0], d[a, 1], d[b, 1], d[a, 1] - d[b, 1]


def ptick(p):
    """Short tick label for p."""
    return {0.00078125: "0.00078", 0.0015625: "0.0016"}.get(p, f"{p:g}")


def drawdown(d):
    """Largest fall from the running maximum (mA/mm): a drop size that does not depend on the step."""
    return float(np.max(np.maximum.accumulate(d[:, 1]) - d[:, 1]))


def colour(p):
    """Light (p 0.025) to dark (p 0.00078) on the shared one-hue blue ramp, skipping its palest step."""
    k = P_ALL.index(p) / (len(P_ALL) - 1)
    return seq_cmap()(0.3 + 0.7 * k)


QUAD = "results/fangs_r3d/20261207_r3dPquad"
P3 = (0.025, 0.00625, 0.0015625, 0.00078125)
DV = {0.025: "0.1", 0.00625: "0.025", 0.0015625: "0.00625", 0.00078125: "0.003125"}
LIMK = {"stressonly_d6e17": "band6e17", "N1": "N1", "N2": "N2", "lev0.4_N1": "lev0.4_N1", "B": "B"}   # quad key -> conv label
# case title, FANGS quad case key, triangle runs at the common p (None where not run)
TQ = [
    ("Stress only (band 6e17)", "stressonly_d6e17", {0.025: (PCV, "pconv_dv0.1_f4_sin_c3d_band6e17"),
                                                     0.00625: (PCV, "pconv_dv0.025_f4_sin_c3d_band6e17"),
                                                     0.0015625: (PCV, "pconv_dv0.00625_f4_sin_c3d_band6e17")}),
    ("One strike (N1 = A)", "N1", {0.025: (LEAN, "cost_lean_sin_c3d_d2e17_b8e17_N1"),
                                   0.00625: (VDS, "vdstep_dv025_sin_c3d_d2e17_b8e17_N1"),
                                   0.0015625: (PCV, "pconv_dv0.00625_f4_sin_c3d_N1")}),
    ("Two strikes (N2)", "N2", {0.025: (LEAN, "cost_lean_sin_c3d_d2e17_b8e17_N2"),
                                0.00625: (VDS, "vdstep_dv025_sin_c3d_d2e17_b8e17_N2"),
                                0.0015625: (PCV, "pconv_dv0.00625_f4_sin_c3d_N2")}),
    ("One strike, trap 0.40 eV", "lev0.4_N1", {0.025: (LEAN, "cost_lean_sin_c3d_d3e17_b8e17_lev0.4_N1"),
                                               0.00625: (VDS, "vdstep_dv025_sin_c3d_d3e17_b8e17_lev0.4_N1"),
                                               0.0015625: (PCV, "pconv_dv0.00625_f4_sin_c3d_lev0.4_N1")}),
    ("Dense strike B", "B", {0.025: (G1, "r3dg1_sin_c3d_B_y0.600_b3.2e18"), 0.00625: (PCV, "pconv_dv0.025_f4_sin_c3d_B"),
                             0.0015625: (PCV, "pconv_dv0.00625_f4_sin_c3d_B")}),
    ("No strike N0 (band 2e17)", "N0", {0.025: (LEAN, "cost_lean_sin_c3d_d2e17_b8e17_N0"),
                                        0.00625: (VDS, "vdstep_dv025_sin_c3d_d2e17_b8e17_N0"), 0.0015625: None}),
    ("HighK, one strike", "hk_N1", {0.025: (LEAN, "cost_lean_hk_c3d_d2e17_b8e17_N1"),
                                    0.00625: (VDS, "vdstep_dv025_hk_c3d_d2e17_b8e17_N1"), 0.0015625: None}),
]


def tri_quad(out):
    """Triangles (solid) against rectangles (dashed) at the common p; last panel the drop size against p."""
    if not glob.glob(f"{QUAD}/task_*/pq_*_IdVd.csv"):
        print(f"no rectangle runs under {QUAD}; second figure skipped")
        return
    fig, axs = plt.subplots(2, 4, figsize=(19, 8.8))
    drops = {}
    for k, (ax, (title, qk, tri)) in enumerate(zip(axs.flat, TQ)):
        ymax = 0.0
        for p in P3:
            if p == 0.00078125:
                tsrc = (CB, f"conv_lim_dv0.003125_sin_c3d_{LIMK[qk]}") if qk in LIMK else None
                qsrc = (QB, f"q_conv_lim_dv0.003125_sin_c3d_{LIMK[qk]}") if qk in LIMK else None
            else:
                tsrc, qsrc = tri.get(p), (QUAD, f"pq_dv{DV[p]}_f4_{qk}")
            for el, src, ls in (("tri", tsrc, "-"), ("quad", qsrc, (0, (4, 2.2)))):
                if src is None:
                    continue
                d = load(*src)
                if d is None:
                    print(f"missing: {src}")
                    continue
                ymax = max(ymax, d[:, 1].max())
                ax.plot(d[:, 0], d[:, 1], color=colour(p), lw=2.0 if el == "tri" else 1.7, ls=ls)
                drops.setdefault((k, el), []).append((p, drawdown(d)))
        ax.set_title(title, fontsize=10, loc="left", color=RAD_LABEL)
        ax.set_xlim(0, VMAX)
        ax.set_ylim(0, ymax * 1.1)
        ax.grid(color=GRID_LIGHT, lw=0.8)
        ax.set_xlabel("Vd (V)")
        ax.set_ylabel("Id at Vg +1 V (mA/mm)")
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    ax = axs.flat[7]
    for k, (title, _, _) in enumerate(TQ[:5]):
        for el, mk, ls in (("tri", "o", "-"), ("quad", "s", (0, (4, 2.2)))):
            pts = sorted(drops.get((k, el), []))
            if not pts:
                continue
            x, y = zip(*pts)
            ax.plot(x, y, ls=ls, color=CAT[k], lw=1.8, label=title if el == "tri" else None)
            ax.plot(x, y, mk, ms=5, color=CAT[k], mfc="white" if el == "quad" else CAT[k], mec=CAT[k], mew=1.3)
    ax.set_xscale("log")
    ax.set_xlim(0.0006, 0.032)
    ax.set_xticks(P3)
    ax.set_xticklabels([ptick(p) for p in P3])
    ax.set_xlabel("p = Vd step / fill passes (V per pass)")
    ax.set_ylabel("drawdown (mA/mm)")
    ax.set_title("Drop size (drawdown) against p (solid, filled:\ntriangles; dashed, open: rectangles)", fontsize=10, loc="left",
                 color=RAD_LABEL)
    ax.grid(color=GRID_LIGHT, lw=0.8)
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], color=colour(p), lw=2.4) for p in P3]
    names = [f"p {ptick(p)}" + ("  (0.1 V steps x 4 passes)" if p == 0.025 else f"  ({DV[p]} V x 4)") for p in P3]
    handles += [Line2D([], [], color=RAD_LABEL, lw=2.0), Line2D([], [], color=RAD_LABEL, lw=1.7, ls=(0, (4, 2.2)))]
    names += ["triangles (FLOOXS 2D)", "rectangles (FANGS 2D quad = 3D slice)"]
    fig.suptitle("Triangles against rectangles at the same p (lean mesh, 28 V stress, field-scaled damage; to 4 V)",
                 fontsize=11, x=0.01, ha="left", color=RAD_LABEL)
    fig.legend(handles, names, loc="upper left", bbox_to_anchor=(0.01, 0.962), ncol=6, frameon=False, fontsize=8,
               handlelength=2.6, columnspacing=1.6)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")
    for k, (title, _, _) in enumerate(TQ):
        for el in ("tri", "quad"):
            if (k, el) in drops:
                print(f"{title} [{el}]: " + ", ".join(f"p {p:g} {sz:.1f}" for p, sz in sorted(drops[(k, el)], reverse=True)))


def main(out="figures/rad/fpfix/pconv_series.png", out2="figures/rad/fpfix/pconv_tri_quad.png"):
    plt.rcParams.update(axes_rc(9, RAD_LABEL, RAD_EDGE, RAD_TICK, {"font.family": "DejaVu Sans"}))
    fig, axs = plt.subplots(2, 3, figsize=(15, 8.6))
    sizes = {}
    for k, (ax, (title, runs)) in enumerate(zip(axs.flat, CASES)):
        ymax = 0.0
        for p, run, lab in runs:
            d = load(run, lab)
            if d is None:
                print(f"missing: {run} {lab}")
                continue
            ymax = max(ymax, d[:, 1].max())
            fd = first_drop(d)
            sizes.setdefault(k, []).append((p, drawdown(d)))
            ax.plot(d[:, 0], d[:, 1], color=colour(p), lw=2.0, label=f"p {p:g}" + ("  (0.1 V x 4: old protocol)" if p == 0.025 else ""))
            for a, b, ia, ib, _ in [fd] if fd else []:
                ax.plot([a, b], [ia, ib], "o", ms=4.5, color=colour(p), mec="white", mew=0.8, zorder=5)
        if k in EQUAL_P:
            d = load(*EQUAL_P[k])
            if d is not None:
                ax.plot(d[:, 0], d[:, 1], color=colour(0.00625), lw=1.6, ls=(0, (4, 2.5)),
                        label="p 0.00625 as 0.1 V x 16 passes")
                fd = first_drop(d)
                sizes.setdefault(f"eq{k}", []).append((0.00625, drawdown(d)))
        ax.set_title(title, fontsize=10, loc="left", color=RAD_LABEL)
        ax.set_xlim(0, VMAX)
        ax.set_ylim(0, ymax * 1.12)
        ax.grid(color=GRID_LIGHT, lw=0.8)
        ax.set_xlabel("Vd (V)")
        ax.set_ylabel("Id at Vg +1 V (mA/mm)")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    # drop size against p
    ax = axs.flat[5]
    for k, (title, _) in enumerate(CASES):
        pts = sorted(sizes.get(k, []))
        if not pts:
            continue
        x, y = zip(*pts)
        ax.plot(x, y, "-", color=CAT[k], lw=2.0, label=title.split(" (")[0].replace(", trap", " trap"))
        ax.plot(x, y, "o", color=CAT[k], ms=5, mec="white", mew=0.8)
        for xi, yi in sizes.get(f"eq{k}", []):
            ax.plot([xi], [yi], "D", ms=5.5, mfc="white", mec=CAT[k], mew=1.4)
    ax.set_xscale("log")
    ax.set_xlim(0.0006, 0.032)
    ax.set_xticks(P_ALL)
    ax.set_xticklabels([ptick(p) for p in P_ALL], rotation=30, ha="right")
    ax.set_xlabel("p = Vd step / fill passes (V per pass)")
    ax.set_ylabel("drawdown (mA/mm)")
    ax.set_title("Drop size (drawdown) against p\n(diamond: 0.1 V x 16 passes)",
                 fontsize=10, loc="left", color=RAD_LABEL)
    ax.grid(color=GRID_LIGHT, lw=0.8)
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.suptitle("SiN collapse against the sweep discretisation (FLOOXS 2D, lean mesh, triangles; 28 V stress, "
                 "field-scaled damage)", fontsize=11, x=0.01, ha="left", color=RAD_LABEL)
    # one legend for the p colours (the same in every Id-Vd panel)
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], color=colour(p), lw=2.4) for p in P_ALL]
    names = [f"p {ptick(p)}" + ("  (0.1 V steps x 4 passes: every earlier result)" if p == 0.025 else "") for p in P_ALL]
    handles.append(Line2D([], [], color=colour(0.00625), lw=1.8, ls=(0, (4, 2.5))))
    names.append("p 0.00625 as 0.1 V steps x 16 passes")
    fig.legend(handles, names, loc="upper left", bbox_to_anchor=(0.01, 0.962), ncol=7, frameon=False, fontsize=8.5,
               handlelength=2.6, columnspacing=1.4)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")
    for k, (title, _) in enumerate(CASES):
        print(f"{title}: " + ", ".join(f"p {p:g} {s:.1f}" for p, s in sorted(sizes.get(k, []), reverse=True)))
    tri_quad(out2)


if __name__ == "__main__":
    main(*cli(__doc__, 0))
