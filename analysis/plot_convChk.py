"""Dec 8 checks (2026-12-08): the damage-scale check, the converged Vg -2 V check and the HighK m = 2 check, against
p = Vd_step / fillIters (fillIters 4, so a label "dvX" is p X/4: dv0.025 p 0.00625, dv0.00625 p 0.0016, dv0.003125
p 0.00078). T = FLOOXS 2D on triangles (solid); R = FANGS 2D with init_2d=quad on rectangles (dashed; labels "q_" + the
FLOOXS label; R equals the 3D slice). Lean c3d mesh, 28 V stress states, field-scaled damage, to 4 V
(kb/results/p-convergence.md, sections 8, 10 and 11). Files are <label>_IdVd.csv, found by glob on the label.
  convChk 54639674 (T, results/20261208_convChk): conv_scale_dv0.00625_sin_c3d_band1.25e18,
      conv_scale_dv0.003125_sin_c3d_band1.25e18 / band1.5e18; conv_vgm2_dv0.025_* and conv_vgm2_dv0.00625_* for
      sin_c3d_B, sin_c3d_lev0.4_N1 and hk_c3d_B (Vg -2 V); the Vg -2 V references conv_vgm2_dv0.025_sin_pre, hk_pre,
      sin_c3d_N0, sin_c3d_lev0.4_N0, hk_c3d_N0.
  r3dChkQ 54639706 (R, results/fangs_r3d/20261208_r3dChkQ): q_conv_scale_dv0.00625_sin_c3d_band1e18 / 1.25e18 /
      1.5e18, q_conv_scale_dv0.00625_hk_c3d_band1.5e18, q_conv_scale_dv0.003125_sin_c3d_band1.25e18 / 1.5e18, and the
      q_ copy of every convChk Vg -2 V label.
  convBatch 54566907 (T, results/20261207_convBatch, p 0.0016): conv_scale_dv0.00625_sin_c3d_band1e18 / 1.5e18,
      conv_scale_dv0.00625_hk_c3d_band1e18 / 1.5e18, and conv_hk_dv0.00625_hk_c3d_B (HighK band + B at m = 4).
  convExp 54642442 (T, p 0.0016, results/20261208_convExp): conv_exp_m2_hk_c3d_B; convExpChk 54654341 (T, p 0.00078,
      results/20261208_convExpChk): conv_expchk_dv0.003125_m2_hk_c3d_B; r3dExpQ 54654646 (R, p 0.0016,
      results/fangs_r3d/20261208_r3dExpQ): q_conv_exp_m2_hk_c3d_B.
  r3dG1 54379369 (T, 0.25 V steps, results/20261205_r3dG1): r3dg1_sin_pre and r3dg1_hk_pre, the Vg +1 V pre curves.
      No rectangle pre exists at Vg +1 V: the R loss vs pre at Vg +1 V uses the T pre (an approximation).
Damage: band = field-scaled stress damage (damPeak at 5e5 V/cm, exponent damM 4 unless stated); N0 = band 2e17, no
strike; B = band 2e17 + strike at y 0.60 um (sigma 0.03 um, base 3.2e18); 0.40 eV strike = band 3e17, trap 0.40 eV,
strike at y 0.55 um, 8e17 (no-strike line lev0.4_N0); m = 2 = band + B with the bases refitted (convExp).
Panels: (a) SiN band only at Vg +1 V, log Id; (b) the same at 0-1.2 V, linear, markers at the onsets (the running peak
before the drawdown) of the p 0.0016 curves; (c) HighK band only at Vg +1 V; (d) SiN B and the 0.40 eV strike at
Vg -2 V, log Id; (e) HighK B at Vg -2 V; (f) HighK m = 2 band + B at Vg +1 V. Shaded 0.4-0.5 V: the target onset
window (measured at Vgs -2 V; words only). Hatched above 2 V: the current after a full collapse is not converged in p
and is quoted only to 2 V. The numbers behind the figure (drawdown, onset, floor, depth, Id, loss vs pre, peak Te) are
printed. Model output only.
usage: python3 analysis/plot_convChk.py [out.png]
    (default figures/rad/fpfix/convchk.png)"""
import glob
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

sys.path.insert(0, "analysis")
from common import (GREY_DARK, GREY_PRE, GREY_REF, GRID_LIGHT, IDVD, RAD_EDGE, RAD_LABEL, RAD_TICK,  # noqa: E402
                    STRIKE_HK_28, STRIKE_SIN_28, axes_rc, cli, drop_episodes, read_csv, seq_cmap)

CC, CQ = "results/20261208_convChk", "results/fangs_r3d/20261208_r3dChkQ"
CB, G1 = "results/20261207_convBatch", "results/20261205_r3dG1"
CE, CEC, EQ = "results/20261208_convExp", "results/20261208_convExpChk", "results/fangs_r3d/20261208_r3dExpQ"
VMAX = 4.0
PLAB = {"0.025": "0.00625", "0.00625": "0.0016", "0.003125": "0.00078"}   # Vd_step -> p (4 fill passes)
# line style and width by element type and p: T solid, R dashed; the p 0.00078 checks thin (T dotted, R dash-dot)
LS = {"T": "-", "R": (0, (4, 2.2)), "T8": (0, (1, 1.4)), "R8": (0, (5, 1.6, 1.2, 1.6))}
LW = {"T": 2.0, "R": 1.7, "T8": 1.4, "R8": 1.3}
WIN = "#e4e9f1"       # the target onset window
HATCH = "#cfd3d9"     # the unconverged post-collapse region
SCALE_SIN = {"1e18": STRIKE_SIN_28[1], "1.25e18": STRIKE_SIN_28[2], "1.5e18": STRIKE_SIN_28[3]}   # dark = larger
SCALE_HK = {"1e18": STRIKE_HK_28[1], "1.5e18": STRIKE_HK_28[3]}
CASE_COL = {("B", "0.025"): STRIKE_SIN_28[1], ("B", "0.00625"): STRIKE_SIN_28[3],                  # light = p 0.00625
            ("lev", "0.025"): "#9b7fd1", ("lev", "0.00625"): "#4a2a84"}                            # dark = p 0.0016
HKB_COL = {"0.025": STRIKE_HK_28[0], "0.00625": STRIKE_HK_28[3]}
M2_COL = {"T": seq_cmap()(0.45), "R": seq_cmap()(0.75), "T8": seq_cmap()(1.0)}


def load(run, label):
    g = sorted(glob.glob(f"{run}/task_*/{label}_IdVd.csv"))
    if not g:
        print(f"missing: {run} {label}")
        return None
    if len(g) > 1:
        print(f"warning: {label} in {len(g)} tasks of {run}; using {g[0]}")
    d = read_csv(g[0])
    return d[d[:, IDVD["vd"]] <= VMAX + 1e-9]


def at(d, v, col="id_dev"):
    return float(np.interp(v, d[:, IDVD["vd"]], d[:, IDVD[col]]))


def fall(d):
    """Drawdown (largest fall from the running maximum), onset (Vd of the running peak before it), peak, floor (Id at
    the drawdown point), its Vd and depth log10(peak / floor); None if the curve never falls."""
    v, i = d[:, IDVD["vd"]], d[:, IDVD["id_dev"]]
    dd = np.maximum.accumulate(i) - i
    k = int(np.argmax(dd))
    if dd[k] <= 0:
        return None
    pk = int(np.argmax(i[:k + 1]))
    return dict(dd=float(dd[k]), onset=v[pk], peak=i[pk], floor=i[k], vfloor=v[k], depth=float(np.log10(i[pk] / i[k])))


def r3(x):
    """x to 3 decimals, halves rounded up (onsets on the 0.00625 V grid such as 0.5125 sit on the half)."""
    return f"{np.floor(x * 1000 + 0.5 + 1e-9) / 1000:.3f}"


def subgrid(d):
    """The points on the 0.1 V grid (for the hyst rule, whose per-step thresholds scale with the step)."""
    return d[np.isclose(d[:, 0] * 10, np.round(d[:, 0] * 10), atol=1e-6)]


def hyst(d):
    v, i = d[:, IDVD["vd"]], d[:, IDVD["id_dev"]]
    return [(v[a], v[b], i[a] - i[b]) for a, b in drop_episodes(v, i, 8.0, "hyst")]


def style(ax, title, vg, log=False, xmax=VMAX):
    ax.set_title(title, fontsize=10, loc="left", color=RAD_LABEL)
    ax.set_xlim(0, xmax)
    ax.grid(color=GRID_LIGHT, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel("Vd (V)")
    ax.set_ylabel(f"Id at Vg {vg} V (mA/mm)" + ("  (log)" if log else ""))
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def window(ax):
    ax.axvspan(0.4, 0.5, color=WIN, lw=0, zorder=0)


def unconverged(ax, y, va="top"):
    """Hatch above 2 V and say why (y in axes fractions)."""
    ax.axvspan(2.0, VMAX, facecolor="none", edgecolor=HATCH, hatch="////", lw=0, zorder=0)
    ax.text(3.0, y, "above 2 V: post-collapse current\nunconverged (collapsed curves)", transform=ax.get_xaxis_transform(),
            fontsize=7.4, ha="center", va=va, color=RAD_LABEL,
            bbox=dict(boxstyle="square,pad=0.25", fc="white", ec="none", alpha=0.9))


def note(ax, lines, x0, y0, ha="left", va="top", size=7.4):
    ax.text(x0, y0, "\n".join(lines), transform=ax.transAxes, fontsize=size, ha=ha, va=va, family="DejaVu Sans Mono",
            multialignment="left", color=RAD_LABEL, linespacing=1.35,
            bbox=dict(boxstyle="square,pad=0.3", fc="white", ec="none", alpha=0.85))


def plot(ax, d, col, el, log=False, z=3, lw=None, **kw):
    dd = d[d[:, IDVD["id_dev"]] > 0] if log else d
    ax.plot(dd[:, IDVD["vd"]], dd[:, IDVD["id_dev"]], color=col, ls=LS[el], lw=lw or LW[el], zorder=z, **kw)


def legend(ax, items, **kw):
    """Colour legend of a panel: (colour, line width, name); the line style is in the figure legend."""
    h = [c if isinstance(c, Line2D) else Line2D([], [], color=c, lw=w) for c, w, _ in items]
    kw = dict(dict(fontsize=7.4, frameon=True, framealpha=0.92, edgecolor="none", handlelength=2.0, borderaxespad=0.4,
                   labelcolor=RAD_LABEL), **kw)
    return ax.legend(h, [n for _, _, n in items], **kw)


def main(out="figures/rad/fpfix/convchk.png"):
    plt.rcParams.update(axes_rc(9, RAD_LABEL, RAD_EDGE, RAD_TICK, {"font.family": "DejaVu Sans", "hatch.linewidth": 0.6}))
    pre1 = {"sin": load(G1, "r3dg1_sin_pre"), "hk": load(G1, "r3dg1_hk_pre")}
    # ---- the scale check, Vg +1 V: (scale, element) -> curve
    sc = {}
    for s, run in (("1e18", CB), ("1.25e18", CC), ("1.5e18", CB)):
        sc[(s, "T")] = load(run, f"conv_scale_dv0.00625_sin_c3d_band{s}")
        sc[(s, "R")] = load(CQ, f"q_conv_scale_dv0.00625_sin_c3d_band{s}")
    for s in ("1.25e18", "1.5e18"):
        sc[(s, "T8")] = load(CC, f"conv_scale_dv0.003125_sin_c3d_band{s}")
        sc[(s, "R8")] = load(CQ, f"q_conv_scale_dv0.003125_sin_c3d_band{s}")
    hks = {("1e18", "T"): load(CB, "conv_scale_dv0.00625_hk_c3d_band1e18"),
           ("1.5e18", "T"): load(CB, "conv_scale_dv0.00625_hk_c3d_band1.5e18"),
           ("1.5e18", "R"): load(CQ, "q_conv_scale_dv0.00625_hk_c3d_band1.5e18")}
    # ---- Vg -2 V: (case, dv, element) -> curve; references at p 0.00625
    vg2 = {}
    for case, tail in (("B", "sin_c3d_B"), ("lev", "sin_c3d_lev0.4_N1"), ("hkB", "hk_c3d_B")):
        for dv in ("0.025", "0.00625"):
            vg2[(case, dv, "T")] = load(CC, f"conv_vgm2_dv{dv}_{tail}")
            vg2[(case, dv, "R")] = load(CQ, f"q_conv_vgm2_dv{dv}_{tail}")
    ref2 = {}
    for k in ("sin_pre", "hk_pre", "sin_c3d_N0", "sin_c3d_lev0.4_N0", "hk_c3d_N0"):
        ref2[(k, "T")] = load(CC, f"conv_vgm2_dv0.025_{k}")
        ref2[(k, "R")] = load(CQ, f"q_conv_vgm2_dv0.025_{k}")
    # ---- HighK m = 2 band + B, Vg +1 V
    m2 = {"T": load(CE, "conv_exp_m2_hk_c3d_B"), "T8": load(CEC, "conv_expchk_dv0.003125_m2_hk_c3d_B"),
          "R": load(EQ, "q_conv_exp_m2_hk_c3d_B")}
    m4 = load(CB, "conv_hk_dv0.00625_hk_c3d_B")

    fig, axs = plt.subplots(2, 3, figsize=(16, 9.2))

    # (a) scale check, log
    ax = axs[0, 0]
    unconverged(ax, 0.985)
    plot(ax, pre1["sin"], GREY_PRE, "T", log=True, z=1, lw=2.4)
    for (s, el), d in sc.items():
        if d is not None:
            plot(ax, d, SCALE_SIN[s], el, log=True, z=4 if el in ("T", "R") else 5)
    ax.set_yscale("log")
    ax.set_ylim(1e-6, 3e4)
    style(ax, "(a) SiN band only (scale check), Vg +1 V, p 0.0016 / 0.00078", "+1", log=True)
    legend(ax, [(SCALE_SIN["1e18"], 2.2, "band 1e18 (no p 0.00078 run)"), (SCALE_SIN["1.25e18"], 2.2, "band 1.25e18"),
                (SCALE_SIN["1.5e18"], 2.2, "band 1.5e18"), (GREY_PRE, 2.4, "SiN pre (T, 0.25 V steps)")],
           loc="lower right", ncol=2, columnspacing=1.0)

    # (b) the same, linear, 0-1.2 V
    ax = axs[0, 1]
    window(ax)
    plot(ax, pre1["sin"], GREY_PRE, "T", z=1, lw=2.4)
    for (s, el), d in sc.items():
        if d is not None:
            plot(ax, d, SCALE_SIN[s], el, z=4 if el in ("T", "R") else 5)
    rows = ["onset (V) and DD (mA/mm), T / R",
            f"{'scale':8s} {'p 0.0016':20s}  p 0.00078"]
    for s in ("1e18", "1.25e18", "1.5e18"):
        cells = []
        for a, b in (("T", "R"), ("T8", "R8")):
            fa, fb = (fall(sc[(s, e)]) if sc.get((s, e)) is not None else None for e in (a, b))
            cells.append(f"{r3(fa['onset'])}/{r3(fb['onset'])}  {fa['dd']:3.0f}/{fb['dd']:3.0f}" if fa and fb else
                         "not run" + " " * 17)
        for e, mk, fc in (("T", "o", None), ("R", "o", "white")):
            f = fall(sc[(s, e)])
            ax.plot([f["onset"]], [f["peak"]], mk, ms=5.5, color=SCALE_SIN[s], mfc=fc or SCALE_SIN[s],
                    mec=SCALE_SIN[s] if fc else "white", mew=1.2, zorder=6)
        rows.append(f"{s:8s} {cells[0]}  {cells[1].rstrip()}")
    note(ax, rows, 0.985, 0.985, ha="right", size=7.1)
    ax.set_ylim(0, 620)
    style(ax, "(b) SiN band only, Vg +1 V: falls and onsets (linear, 0-1.2 V)", "+1", xmax=1.2)
    ax.text(0.45, 365, "target onset window\n(Vgs -2 V)", fontsize=7.2, rotation=90, ha="center", va="center",
            color=RAD_LABEL, multialignment="center")
    on_t = Line2D([], [], ls="none", marker="o", ms=5.5, color=RAD_LABEL, mec="white", mew=1.2)
    on_r = Line2D([], [], ls="none", marker="o", ms=5.5, color=RAD_LABEL, mfc="white", mew=1.2)
    legend(ax, [(SCALE_SIN["1e18"], 2.2, "band 1e18"), (SCALE_SIN["1.25e18"], 2.2, "band 1.25e18"),
                (SCALE_SIN["1.5e18"], 2.2, "band 1.5e18"), (GREY_PRE, 2.4, "SiN pre (T)"),
                (on_t, 0, "onset, T p 0.0016"), (on_r, 0, "onset, R p 0.0016")],
           loc="upper left")

    # (c) HighK band only, Vg +1 V
    ax = axs[0, 2]
    plot(ax, pre1["hk"], GREY_PRE, "T", z=1, lw=2.4)
    for (s, el), d in hks.items():
        plot(ax, d, SCALE_HK[s], el, z=4 if el == "T" else 5)
    lines = ["no fall in any curve (DD 0)", "loss vs HighK pre at 1 / 2 / 4 V:"]
    for (s, el), d in hks.items():
        lines.append(f"  {s:7s} {el}  " + " / ".join(f"{100 * (1 - at(d, v) / at(pre1['hk'], v)):4.1f}" for v in (1, 2, 4))
                     + " %")
    lines.append("R against the T pre (no R pre at")
    lines.append("Vg +1 V): an approximation")
    note(ax, lines, 0.985, 0.03, ha="right", va="bottom")
    ax.set_ylim(0, 960)
    style(ax, "(c) HighK band only, Vg +1 V, p 0.0016", "+1")
    legend(ax, [(SCALE_HK["1e18"], 2.2, "band 1e18 (T only)"), (SCALE_HK["1.5e18"], 2.2, "band 1.5e18"),
                (GREY_PRE, 2.4, "HighK pre (T, 0.25 V steps)")], loc="upper left")

    # (d) SiN, Vg -2 V, log
    ax = axs[1, 0]
    window(ax)
    unconverged(ax, 0.985)
    for k, col, lw in (("sin_pre", GREY_PRE, 2.6), ("sin_c3d_N0", GREY_REF, 1.6), ("sin_c3d_lev0.4_N0", GREY_DARK, 1.0)):
        plot(ax, ref2[(k, "T")], col, "T", log=True, z=2, lw=lw)
    for case in ("lev", "B"):
        for dv in ("0.025", "0.00625"):
            for el in ("T", "R"):
                plot(ax, vg2[(case, dv, el)], CASE_COL[(case, dv)], el, log=True, z=4 if dv == "0.025" else 5)
    ax.set_yscale("log")
    ax.set_ylim(1e-7, 1e4)
    ax.text(0.53, 2.5e3, "target onset window\n(0.4-0.5 V, Vgs -2 V)", fontsize=7.2, ha="left", va="center",
            color=RAD_LABEL)
    style(ax, "(d) SiN, Vg -2 V: strike B and the 0.40 eV strike, p 0.00625 / 0.0016", "-2", log=True)
    legend(ax, [(CASE_COL[("B", "0.025")], 2.2, "B, p 0.00625"), (CASE_COL[("B", "0.00625")], 2.2, "B, p 0.0016"),
                (CASE_COL[("lev", "0.025")], 2.2, "0.40 eV strike, p 0.00625"),
                (CASE_COL[("lev", "0.00625")], 2.2, "0.40 eV strike, p 0.0016"),
                (GREY_PRE, 2.6, "SiN pre (T, p 0.00625)"), (GREY_REF, 1.6, "SiN N0 (T, p 0.00625)"),
                (GREY_DARK, 1.0, "0.40 eV no-strike (T, p 0.00625)")], loc="lower right", ncol=2, fontsize=7.0,
           columnspacing=1.0)

    # (e) HighK, Vg -2 V
    ax = axs[1, 1]
    window(ax)
    plot(ax, ref2[("hk_pre", "T")], GREY_PRE, "T", z=1, lw=2.6)
    for dv in ("0.025", "0.00625"):
        for el in ("T", "R"):
            plot(ax, vg2[("hkB", dv, el)], HKB_COL[dv], el, z=3 if dv == "0.025" else 4,
                 lw=3.4 if dv == "0.025" else 1.4)
    plot(ax, ref2[("hk_c3d_N0", "T")], GREY_DARK, "T", z=5, lw=0.9)
    lines = ["no fall in any curve (DD 0)", "loss vs HighK pre (same element)", "at 1 / 2 / 4 V:"]
    for dv in ("0.025", "0.00625"):
        for el in ("T", "R"):
            d, p = vg2[("hkB", dv, el)], ref2[("hk_pre", el)]
            lines.append(f"  B, p {PLAB[dv]:7s} {el}  " +
                         " / ".join(f"{100 * (1 - at(d, v) / at(p, v)):4.1f}" for v in (1, 2, 4)) + " %")
    n0 = ref2[("hk_c3d_N0", "T")]
    dmax = max(abs(1 - at(vg2[("hkB", dv, "T")], v) / at(n0, v)) for dv in ("0.025", "0.00625") for v in (1, 2, 4))
    lines.append(f"B within {100 * dmax:.2f}% of N0 at 1-4 V (T)")
    note(ax, lines, 0.985, 0.03, ha="right", va="bottom")
    ax.set_ylim(0, 300)
    ax.text(0.53, 40, "target onset window\n(0.4-0.5 V, Vgs -2 V)", fontsize=7.2, ha="left", va="center",
            color=RAD_LABEL)
    style(ax, "(e) HighK, Vg -2 V: strike B, p 0.00625 / 0.0016", "-2")
    legend(ax, [(HKB_COL["0.025"], 3.4, "B, p 0.00625 (wide)"), (HKB_COL["0.00625"], 1.4, "B, p 0.0016 (narrow)"),
                (GREY_DARK, 0.9, "HighK N0 (T, p 0.00625)"), (GREY_PRE, 2.6, "HighK pre (T, p 0.00625)")],
           loc="upper left")

    # (f) HighK m = 2 band + B, Vg +1 V
    ax = axs[1, 2]
    plot(ax, pre1["hk"], GREY_PRE, "T", z=1, lw=2.4)
    plot(ax, m4, GREY_DARK, "T", z=2, lw=1.5)
    plot(ax, m2["T"], M2_COL["T"], "T", z=3, lw=3.0)
    plot(ax, m2["R"], M2_COL["R"], "R", z=4)
    plot(ax, m2["T8"], M2_COL["T8"], "T8", z=5, lw=1.5)
    lines = ["m = 2 at 2 V:        peak Te   loss vs pre"]
    for el, name in (("T", "T, p 0.0016 "), ("T8", "T, p 0.00078"), ("R", "R, p 0.0016 ")):
        d = m2[el]
        lines.append(f"  {name}       {at(d, 2.0, 'te'):4.0f} K    {100 * (1 - at(d, 2) / at(pre1['hk'], 2)):4.1f} %")
    dds = " / ".join(f"{(fall(m2[e]) or {'dd': 0.0})['dd']:.3g}" for e in ("T", "T8", "R"))
    lines += [f"DD (same order): {dds} mA/mm", "R loss against the T pre (approximation)"]
    note(ax, lines, 0.985, 0.03, ha="right", va="bottom")
    ax.set_ylim(0, 960)
    style(ax, "(f) HighK band + B at m = 2, Vg +1 V, p 0.0016 / 0.00078", "+1")
    legend(ax, [(M2_COL["T"], 3.0, "m = 2, T p 0.0016"),
                (Line2D([], [], color=M2_COL["T8"], ls=LS["T8"], lw=1.5), 0, "m = 2, T p 0.00078 (dotted)"),
                (Line2D([], [], color=M2_COL["R"], ls=LS["R"], lw=LW["R"]), 0, "m = 2, R p 0.0016 (dashed)"),
                (GREY_DARK, 1.5, "m = 4 band + B (T, p 0.0016)"),
                (GREY_PRE, 2.4, "HighK pre (T, 0.25 V steps)")], loc="upper left")

    fig.suptitle("Dec 8 checks: damage scale, Vg -2 V, HighK m = 2 (FLOOXS T solid, FANGS R dashed; 28 V stress; "
                 "lean mesh)", fontsize=11.5, x=0.01, y=0.995, ha="left", va="top", color=RAD_LABEL)
    handles = [Line2D([], [], color=RAD_LABEL, ls=LS[e], lw=LW[e] + 0.3) for e in ("T", "R", "T8", "R8")]
    names = ["T: FLOOXS 2D triangles", "R: FANGS 2D rectangles (= 3D slice)", "T at p 0.00078 (a, b, f)",
             "R at p 0.00078 (a, b)"]
    handles += [plt.Rectangle((0, 0), 1, 1, fc=WIN, ec="none"),
                plt.Rectangle((0, 0), 1, 1, fc="white", ec=HATCH, hatch="////", lw=0)]
    names += ["target onset window 0.4-0.5 V (measured at Vgs -2 V)", "post-collapse current unconverged in p"]
    fig.legend(handles, names, loc="upper left", bbox_to_anchor=(0.01, 0.962), ncol=6, frameon=False, fontsize=8.3,
               handlelength=2.8, columnspacing=1.6, labelcolor=RAD_LABEL)
    fig.text(0.99, 0.962, "p = Vd step / 4 fill passes; colours per panel; model output only", fontsize=8.0,
             ha="right", va="bottom", color=RAD_LABEL)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")

    # the numbers behind the figure
    def row(name, d, pre=None):
        f = fall(d)
        fs = (f"DD {f['dd']:.4g}, onset {f['onset']:.6g} V, peak {f['peak']:.4g}, floor {f['floor']:.3g} @ "
              f"{f['vfloor']:.4f} V, depth {f['depth']:.3g} dec") if f else "no fall (DD 0)"
        hn = "; ".join(f"{a:.4g}-{b:.4g} V ({s:.1f})" for a, b, s in hyst(d)) or "none"
        hs = "; ".join(f"{a:.4g}-{b:.4g} V ({s:.1f})" for a, b, s in hyst(subgrid(d))) or "none"
        ids = " / ".join(f"{at(d, v):.4g}" for v in (0.5, 1, 2, 4))
        loss = ("; loss vs pre 1/2/4 V " + " / ".join(f"{100 * (1 - at(d, v) / at(pre, v)):.1f}%" for v in (1, 2, 4))
                if pre is not None else "")
        print(f"{name}: {fs}; hyst native {hn}, sub-grid {hs}; Id 0.5/1/2/4 V {ids}{loss}; "
              f"peak Te 2/4 V {at(d, 2, 'te'):.0f} / {at(d, 4, 'te'):.0f} K")

    pl = {"T": "p 0.0016", "R": "p 0.0016", "T8": "p 0.00078", "R8": "p 0.00078"}
    for (s, el), d in sc.items():
        row(f"Vg +1 SiN band {s} {el[0]} {pl[el]}", d, pre1["sin"])
    for (s, el), d in hks.items():
        row(f"Vg +1 HighK band {s} {el} p 0.0016", d, pre1["hk"])
    for el, d in m2.items():
        row(f"Vg +1 HighK m2 band+B {el[0]} {pl[el]}", d, pre1["hk"])
    row("Vg +1 HighK m4 band+B T p 0.0016", m4, pre1["hk"])
    for (case, dv, el), d in vg2.items():
        row(f"Vg -2 {case} {el} p {PLAB[dv]}", d, ref2[("hk_pre" if case == "hkB" else "sin_pre", el)])
    for (k, el), d in ref2.items():
        row(f"Vg -2 ref {k} {el} p 0.00625", d, ref2[("hk_pre" if k.startswith("hk") else "sin_pre", el)])


if __name__ == "__main__":
    main(*cli(__doc__, 0))
