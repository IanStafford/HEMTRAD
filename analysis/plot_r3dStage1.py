"""Stage 1 of the 3D strike sweep (kb/model/3d-strike-sweep.md, "Sweep"): half-width strikes in a FANGS 3D slice
(rectangles, STRUMPACK, reflecting side walls, so a strike over z 0..W/2 is a row of stripes of width W with period
2W), SiN lean c3d mesh, 28 V stress state, Vg +1 V, Vd 0-2 V, fill_iters 4, against FANGS 2D on rectangles (R,
init_2d=quad, full-width strikes; R equals the 3D slice for z-uniform damage). p = Vd_step / fillIters, so a label
"dvX" is p X/4: dv0.025 p 0.00625, dv0.00625 p 0.0016, dv0.003125 p 0.00078. Files are <label>_IdVd.csv (Vd, Id_dev,
Id_ext, peak Te; Id_dev used), <label>_zprof_Vd<x.xx>.csv (z_um, n2deg_cm3, trapfill_x0.008_cm3, Te_K, Ey_Vcm, at the
y = zprof_y of run.json) and run.json (the FANGS argv), found by glob on the label.
  r3dS1a 54639707 (results/fangs_r3d/20261208_r3dS1a): task 0 = S1-1 (S1-1_B_half_W0.25_dv0.025), B over z 0..W/2,
      W 0.25 um, p 0.00625; task 4 = S1-5 (S1-5_B_half_W0.25_dv0.00625), the same at p 0.0016 (the step bracket).
  r3dS1b 54639708 (results/fangs_r3d/20261208_r3dS1b): task 1 = S1-2 (S1-2_B_half_W1_dv0.025), B half width, W 1;
      task 2 = S1-3 (S1-3_lev0.4_half_W1_dv0.025), the 0.40 eV strike half width, W 1; task 3 = S1-4
      (S1-4_B_Bp_W1_dv0.025), B over z 0..W/2 and B' over W/2..W, W 1 (a coupling test only). All at p 0.00625.
      S1-4 logged three recovered RETRY bisections (D 0.675->0.7, 0.95->0.975, 1.7->1.725); its 81 points are checked.
  R references (full width, 2D): r3dPquad 54551704 (results/fangs_r3d/20261207_r3dPquad): N0 pq_dv0.025_f4_N0 (task 7)
      and pq_dv0.00625_f4_N0 (14); B pq_dv0.025_f4_B (12) and pq_dv0.00625_f4_B (19); the 0.40 eV strike
      pq_dv0.025_f4_lev0.4_N1 (10) and pq_dv0.00625_f4_lev0.4_N1 (17). r3dBatchQ 54567288
      (results/fangs_r3d/20261207_r3dBatchQ): B' q_conv_map_dv0.025_sin_c3d_y0.485_b1.6e18 (task 5), the 0.40 eV
      no-strike q_conv_map_dv0.025_sin_c3d_lev0.4_N0 (7), the 0.40 eV strike at p 0.00078
      q_conv_lim_dv0.003125_sin_c3d_lev0.4_N1 (2), B at p 0.00078 q_conv_lim_dv0.003125_sin_c3d_B (3; numbers only)
      and full-width B+B' q_conv_map_dv0.025_sin_c3d_BBp (6; numbers only: a separate device with twice the damage,
      not a coupling bound). Not on R (not drawn, not invented): B', B+B' and the 0.40 eV no-strike at p 0.0016.
Damage: N0 = band 2e17 (field-scaled stress damage), no strike; B = N0 + strike at y 0.60 um, 3.2e18, sigma 0.03 um;
B' = N0 + y 0.485 at 1.6e18; the 0.40 eV cases = band 3e17, trap 0.40 eV, strike y 0.55 at 8e17. Every case also has
the dam2 gate site, surfCharge -4e11 and the 28 V stress state. The script prints, from run.json, the arguments in
which each 3D case differs from its references (allowed: the 3D geometry, the z extent of the strike, vd_max,
retry_depth, load_iter_limit, gauss_field_mf on no-strike runs).
Metrics (as p-convergence.md): DD = the largest fall from the running maximum (mA/mm); onset = the Vd of the running
peak before it; v50 = the 50% crossing (linear in Id); floor = the minimum after the peak within 2 V; depth =
log10(peak / floor), an upper bound; the hyst rule drop_episodes(v, i, 8, 'hyst') on the native grid and on the 0.1 V
sub-grid. f_eff(Vd) = (Id_N0 - Id_3D) / (Id_N0 - Id_full), N0 and full on R at the 3D run's p, drawn only where the
denominator is at least 20 mA/mm. Parallel columns (H1) predict f_eff = f = 0.5 and Id = (N0 + full) / 2.
Panels: (a) Id-Vd of S1-1, S1-5 and S1-2 with R N0, B and (N0 + B)/2; (b) f_eff of S1-1, S1-5 (against its p 0.0016
references), S1-2 and S1-3 (against the 0.40 eV references); (c) S1-3 against the 0.40 eV no-strike, strike and their
mean; (d) S1-4 against B, B', (B + B')/2 and N0, linear (one step or two), the retry intervals marked; (e) n2DEG z
profiles at Vd 1 V (0.5 V dashed) of S1-1 to S1-4 against z/W, the strike edge at z/W 0.5; (f) trap fill at x 0.008 um,
Vd 1 V, same cases. 3D solid, R references dashed grey, parallel-column curves dotted. Hatched from the end of the
fall (the hyst episode; in (d) S1-4's, the earlier one): the current after a fall is not converged in p; it is shown
only to 2 V. The numbers behind the figure are printed. Model output only; readings are inference.
usage: python3 analysis/plot_r3dStage1.py [out.png]
    (default figures/rad3d/stage1.png)"""
import glob
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

sys.path.insert(0, "analysis")
from common import (GREY_DARK, GREY_PRE, GREY_REF, GRID_LIGHT, IDVD, RAD_EDGE, RAD_LABEL, RAD_TICK,  # noqa: E402
                    STRIKE_SIN_28, axes_rc, cli, drop_episodes, read_csv)

S1A, S1B = "results/fangs_r3d/20261208_r3dS1a", "results/fangs_r3d/20261208_r3dS1b"
PQ, BQ = "results/fangs_r3d/20261207_r3dPquad", "results/fangs_r3d/20261207_r3dBatchQ"
VMAX = 2.0
DMIN = 20.0           # mA/mm: smallest Id_N0 - Id_full at which f_eff is drawn (3d-strike-sweep.md, "Measure")
RETRY = ((0.675, 0.7), (0.95, 0.975), (1.7, 1.725))   # S1-4's recovered RETRY bisections (slurm-54639708_3.out)
HATCH = "#cfd3d9"     # the unconverged post-collapse region
RETRY_COL = "#f7e0e8"  # S1-4's retry intervals (marked lightly)
STRUCK = "#f6efe8"    # the struck half z/W 0-0.5 in (e) and (f)
LS_R = (0, (4, 2.2))  # R references
LS_PC = (0, (1.2, 1.5))   # parallel-column curves built from R references
COL = {"S1-1": STRIKE_SIN_28[1], "S1-5": STRIKE_SIN_28[3], "S1-2": "#16775a", "S1-3": "#6a3d9a", "S1-4": "#c0306b"}
LW = {"S1-1": 3.2, "S1-5": 1.3, "S1-2": 2.0, "S1-3": 2.0, "S1-4": 2.0}   # S1-1 wide under the thin S1-5
G_N0, G_FULL, G_FULL2, G_PC = GREY_REF, GREY_DARK, "#7d838c", "#2b2f36"   # N0 / full strike / B' / parallel columns
CASE = {"S1-1": "B half, W 0.25, p 0.00625", "S1-5": "B half, W 0.25, p 0.0016", "S1-2": "B half, W 1, p 0.00625",
        "S1-3": "0.40 eV strike half, W 1", "S1-4": "B | B', W 1"}
ZNAME = {"S1-1": "B, W 0.25", "S1-2": "B, W 1", "S1-3": "0.40 eV, W 1", "S1-4": "B | B', W 1"}   # (e), (f) legends
ALLOWED = {"label", "tag", "--outdir", "dim", "width", "z_spacing_at_0", "z_spacing_at_width", "mesh_z", "solver_3d",
           "zprof", "zprof_y", "init_2d", "vd_max", "retry_depth", "load_iter_limit", "gauss_field_mf"}
ZCOLS = ["z_um", "n2deg_cm3", "trapfill_x0.008_cm3", "Te_K", "Ey_Vcm"]   # the zprof header
DIRS = {}             # label -> task directory


def load(run, label, vmax=VMAX):
    g = sorted(glob.glob(f"{run}/task_*/{label}_IdVd.csv"))
    if not g:
        print(f"missing: {run} {label}")
        return None
    if len(g) > 1:
        print(f"warning: {label} in {len(g)} tasks of {run}; using {g[0]}")
    DIRS[label] = os.path.dirname(g[0])
    d = read_csv(g[0])
    return d[d[:, IDVD["vd"]] <= vmax + 1e-9]


def runargs(label):
    """The --set key=value pairs (and --flag value pairs) of a task's run.json argv."""
    a, out, k = json.load(open(os.path.join(DIRS[label], "run.json")))["argv"], {}, 0
    while k < len(a):
        if a[k] == "--set":
            key, val = a[k + 1].split("=", 1)
            out[key] = val
            k += 2
        elif a[k].startswith("--") and k + 1 < len(a):
            out[a[k]] = a[k + 1]
            k += 2
        else:
            k += 1
    return out


def zprofs(label, vds=(0.5, 1.0)):
    """{Vd: data} of the z profiles at the given Vd, z in units of the slice width W (from run.json)."""
    w, out = float(runargs(label)["width"]), {}
    for v in vds:
        with open(os.path.join(DIRS[label], f"{label}_zprof_Vd{v:.2f}.csv")) as fh:
            head = [t.strip() for t in fh.readline().split(",")]
            if head != ZCOLS:
                raise SystemExit(f"{label} zprof columns {head}, expected {ZCOLS}")
            d = np.array([[float(t) for t in l.split(",") if t.strip()] for l in fh if l.strip()])
        if abs(d[-1, 0] - w) > 1e-6:
            print(f"warning: {label} zprof ends at z {d[-1, 0]} um, W {w}")
        d = d.copy()
        d[:, 0] /= w
        out[v] = d
    return out


def at(d, v):
    return float(np.interp(v, d[:, IDVD["vd"]], d[:, IDVD["id_dev"]]))


def on(d, v):
    """d's Id_dev on the Vd points v (the grids coincide where they overlap)."""
    return np.interp(v, d[:, IDVD["vd"]], d[:, IDVD["id_dev"]])


def pc(n0, x, f=0.5):
    """Parallel columns: (1 - f) Id_N0 + f Id_X on N0's Vd grid."""
    v = n0[:, IDVD["vd"]]
    return np.column_stack([v, (1 - f) * n0[:, IDVD["id_dev"]] + f * on(x, v)])


def fall(d):
    """DD, onset, peak, v50, floor (within 2 V), its Vd and depth; None if the curve never falls."""
    v, i = d[:, IDVD["vd"]], d[:, IDVD["id_dev"]]
    dd = np.maximum.accumulate(i) - i
    k = int(np.argmax(dd))
    if dd[k] <= 0:
        return None
    pk = int(np.argmax(i[:k + 1]))
    after = np.where((v >= v[pk]) & (v <= 2.0 + 1e-9))[0]
    j = after[int(np.argmin(i[after]))]
    below = np.where(i[pk:] < 0.5 * i[pk])[0]
    v50 = np.nan
    if len(below):
        q = pk + int(below[0])
        v50 = v[q - 1] + (0.5 * i[pk] - i[q - 1]) * (v[q] - v[q - 1]) / (i[q] - i[q - 1])
    return dict(dd=float(dd[k]), onset=v[pk], peak=i[pk], v50=float(v50), floor=i[j], vfloor=v[j],
                depth=float(np.log10(i[pk] / i[j])) if i[j] > 0 else np.inf)


def subgrid(d):
    """The points on the 0.1 V grid (for the hyst rule, whose per-step thresholds scale with the step)."""
    return d[np.isclose(d[:, 0] * 10, np.round(d[:, 0] * 10), atol=1e-6)]


def hyst(d):
    v, i = d[:, IDVD["vd"]], d[:, IDVD["id_dev"]]
    return [(v[a], v[b], i[a] - i[b]) for a, b in drop_episodes(v, i, 8.0, "hyst")]


def feff(s, n0, x):
    """(Vd, f_eff) on the 3D grid where Id_N0 - Id_full >= DMIN."""
    v = s[:, IDVD["vd"]]
    den = on(n0, v) - on(x, v)
    m = den >= DMIN
    return v[m], (on(n0, v)[m] - s[m, IDVD["id_dev"]]) / den[m]


def style(ax, title, ylabel="Id at Vg +1 V (mA/mm)", xlabel="Vd (V)", xlim=(0, VMAX)):
    ax.set_title(title, fontsize=10, loc="left", color=RAD_LABEL)
    ax.set_xlim(*xlim)
    ax.grid(color=GRID_LIGHT, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def unconverged(ax, v0, text, y=0.5, x=None):
    """Hatch from v0 to 2 V (after a full-width fall) and say why (y in axes fractions; no text if empty)."""
    ax.axvspan(v0, VMAX, facecolor="none", edgecolor=HATCH, hatch="////", lw=0, zorder=0)
    if text:
        ax.text((v0 + VMAX) / 2 if x is None else x, y, text, transform=ax.get_xaxis_transform(), fontsize=7.2,
                ha="center", va="center", color=RAD_LABEL,
                bbox=dict(boxstyle="square,pad=0.25", fc="white", ec="none", alpha=0.9))


def note(ax, lines, x0, y0, ha="left", va="top", size=7.0):
    ax.text(x0, y0, "\n".join(lines), transform=ax.transAxes, fontsize=size, ha=ha, va=va, family="DejaVu Sans Mono",
            multialignment="left", color=RAD_LABEL, linespacing=1.35, zorder=8,
            bbox=dict(boxstyle="square,pad=0.3", fc="white", ec="none", alpha=0.88))


def plot(ax, d, col, ls="-", lw=2.0, z=3, x=IDVD["vd"], y=IDVD["id_dev"], **kw):
    ax.plot(d[:, x], d[:, y], color=col, ls=ls, lw=lw, zorder=z, **kw)


def legend(ax, items, **kw):
    """Legend of a panel: (colour, line width, line style, name)."""
    h = [Line2D([], [], color=c, lw=w, ls=s) for c, w, s, _ in items]
    kw = dict(dict(fontsize=7.4, frameon=True, framealpha=0.92, edgecolor="none", handlelength=2.6, borderaxespad=0.4,
                   labelcolor=RAD_LABEL), **kw)
    return ax.legend(h, [n for *_, n in items], **kw)


def halves(ax, edge=True):
    """Label the struck and clean halves at the top and (edge) the strike edge at the bottom."""
    for x, t in ((0.25, "struck half: B (S1-1, S1-2, S1-4)\nor the 0.40 eV strike (S1-3)"),
                 (0.75, "clean half (S1-1 to S1-3)\nB' (S1-4)")):
        ax.text(x, 0.985, t, fontsize=6.9, ha="center", va="top", color=RAD_LABEL, transform=ax.get_xaxis_transform())
    if edge:
        ax.text(0.51, 0.015, "strike edge", fontsize=6.9, ha="left", va="bottom", color=RAD_LABEL,
                transform=ax.get_xaxis_transform())


def zpanel(ax, title, ylabel):
    ax.axvspan(0, 0.5, color=STRUCK, lw=0, zorder=0)
    ax.axvline(0.5, color=RAD_EDGE, lw=1.0, ls=(0, (3, 2)), zorder=1)
    ax.set_yscale("log")
    style(ax, title, ylabel=ylabel, xlabel="z / W (0 and 1: reflecting side walls)", xlim=(0, 1))


def main(out="figures/rad3d/stage1.png"):
    plt.rcParams.update(axes_rc(9, RAD_LABEL, RAD_EDGE, RAD_TICK,
                                {"font.family": "DejaVu Sans", "hatch.linewidth": 0.6}))
    lab = {"S1-1": (S1A, "S1-1_B_half_W0.25_dv0.025"), "S1-5": (S1A, "S1-5_B_half_W0.25_dv0.00625"),
           "S1-2": (S1B, "S1-2_B_half_W1_dv0.025"), "S1-3": (S1B, "S1-3_lev0.4_half_W1_dv0.025"),
           "S1-4": (S1B, "S1-4_B_Bp_W1_dv0.025")}
    s = {k: load(*r) for k, r in lab.items()}
    rl = {"N0": (PQ, "pq_dv0.025_f4_N0"), "N0_16": (PQ, "pq_dv0.00625_f4_N0"), "B": (PQ, "pq_dv0.025_f4_B"),
          "B_16": (PQ, "pq_dv0.00625_f4_B"), "B_078": (BQ, "q_conv_lim_dv0.003125_sin_c3d_B"),
          "Bp": (BQ, "q_conv_map_dv0.025_sin_c3d_y0.485_b1.6e18"), "BBp": (BQ, "q_conv_map_dv0.025_sin_c3d_BBp"),
          "L4": (PQ, "pq_dv0.025_f4_lev0.4_N1"), "L4_16": (PQ, "pq_dv0.00625_f4_lev0.4_N1"),
          "L4_078": (BQ, "q_conv_lim_dv0.003125_sin_c3d_lev0.4_N1"),
          "L4N0": (BQ, "q_conv_map_dv0.025_sin_c3d_lev0.4_N0")}
    r = {k: load(*v) for k, v in rl.items()}
    pcB, pcB16 = pc(r["N0"], r["B"]), pc(r["N0_16"], r["B_16"])
    pcBBp, pcL4 = pc(r["B"], r["Bp"]), pc(r["L4N0"], r["L4"])
    refs = {"S1-1": ("N0", "B"), "S1-5": ("N0_16", "B_16"), "S1-2": ("N0", "B"), "S1-3": ("L4N0", "L4")}
    fe = {k: feff(s[k], r[a], r[b]) for k, (a, b) in refs.items()}
    zp = {k: zprofs(lab[k][1]) for k in ("S1-1", "S1-2", "S1-3", "S1-4")}
    zy = {k: runargs(lab[k][1])["zprof_y"] for k in zp}

    fig, axs = plt.subplots(2, 3, figsize=(16, 9.5))

    # (a) B half width at W 0.25 (two p) and W 1 against R N0, B and the parallel columns
    ax = axs[0, 0]
    plot(ax, r["N0"], G_N0, LS_R, 2.4, z=2)
    plot(ax, r["B"], G_FULL, LS_R, 1.7, z=2)
    plot(ax, pcB, G_PC, LS_PC, 1.7, z=2)
    for k in ("S1-1", "S1-5", "S1-2"):
        plot(ax, s[k], COL[k], lw=LW[k], z={"S1-1": 3, "S1-2": 4, "S1-5": 5}[k])
    ax.set_ylim(0, 620)
    style(ax, "(a) B over half the width: W 0.25 and W 1 against R")
    rows = [f"{'Id / N0 (R, same p)':22s} 0.5 V 1 V   2 V   DD"]
    short = {"S1-1": "W 0.25, p .00625", "S1-5": "W 0.25, p .0016", "S1-2": "W 1,    p .00625"}
    for k in ("S1-1", "S1-5", "S1-2"):
        n0 = r[refs[k][0]]
        f = fall(s[k])
        rows.append(f"{k:5s} {short[k]:16s} " +
                    " ".join(f"{at(s[k], v) / at(n0, v):.3f}" for v in (0.5, 1, 2)) + f" {f['dd'] if f else 0:.0f}")
    hp = hyst(pcB)
    b45 = max(at(r[k], 0.45) for k in ("B", "B_16", "B_078"))
    rows += [f"(N0+B)/2 steps {hp[0][2]:.1f} mA/mm at {hp[0][0]:.3f}-{hp[0][1]:.3f} V" if hp else "(N0+B)/2: no step",
             f"B (R) at 0.45 V: {b45:.2g} mA/mm or less at all three p",
             "(its depth is not converged; invisible here)"]
    note(ax, rows, 0.015, 0.985)
    legend(ax, [(COL[k], LW[k], "-", f"{k} {CASE[k]}") for k in ("S1-1", "S1-5", "S1-2")] +
               [(G_N0, 2.4, LS_R, "N0 (R, no strike)"), (G_FULL, 1.7, LS_R, "B full width (R, p 0.00625)"),
                (G_PC, 1.7, LS_PC, "(N0 + B)/2: parallel columns, f 0.5")],
           loc="lower right")

    # (b) f_eff
    ax = axs[0, 1]
    ax.axhline(0.5, color=G_PC, lw=1.4, ls=LS_PC, zorder=2)
    ax.text(1.98, 0.515, "parallel columns (H1): f_eff = f = 0.5", fontsize=7.4, ha="right", va="bottom",
            color=RAD_LABEL)
    ax.text(1.98, 0.485, "H2 (spreading): f_eff < f", fontsize=7.2, ha="right", va="top", color=RAD_LABEL)
    for name, x, x16, ha in (("B", r["B"], r["B_16"], "right"), ("0.40 eV strike", r["L4"], None, "left")):
        v50 = fall(x)["v50"]
        ax.axvline(v50, color=RAD_EDGE, lw=0.9, ls=(0, (2, 2)), zorder=1)
        ax.text(v50 + (0.012 if ha == "left" else -0.012), 0.43, f"{name}\n(R, full width)\nv50 {v50:.3f} V",
                fontsize=6.8, ha=ha, va="center", color=RAD_LABEL, multialignment=ha)
    for k in ("S1-1", "S1-5", "S1-2", "S1-3"):
        v, f = fe[k]
        ax.plot(v, f, color=COL[k], lw=LW[k], zorder={"S1-1": 3, "S1-5": 5}.get(k, 4))
    ax.set_ylim(0, 0.8)
    style(ax, "(b) effective switched fraction f_eff (R references at the run's p)", ylabel="f_eff")
    rows = [f"{'f_eff at':10s} 0.35  0.45  1     2 V   from"]
    for k in ("S1-1", "S1-5", "S1-2", "S1-3"):
        v, f = fe[k]
        rows.append(f"{k:10s} " + " ".join(f"{np.interp(x, v, f):.3f}" if v[0] <= x + 1e-9 else "  -  "
                                          for x in (0.35, 0.45, 1, 2)) + f" {v[0]:.3f}")
    rows += [f"drawn where N0 - full >= {DMIN:.0f} mA/mm", f"B v50 at p 0.0016: {fall(r['B_16'])['v50']:.3f} V",
             "S1-3 past 0.5 V: uses the strike's", "post-fall current (unconverged, c)"]
    note(ax, rows, 0.985, 0.985, ha="right", size=6.8)
    legend(ax, [(COL[k], LW[k], "-", f"{k} " + ("(N0, B at p 0.0016)" if k == "S1-5" else
                                                 "(0.40 eV N0, strike)" if k == "S1-3" else "(N0, B)"))
                for k in ("S1-1", "S1-5", "S1-2", "S1-3")], loc="upper left", fontsize=6.8, handlelength=1.8)

    # (c) S1-3 against the 0.40 eV references
    ax = axs[0, 2]
    fl = fall(r["L4"])
    unconverged(ax, hyst(r["L4"])[0][1], "after the full-width fall: the strike's current is\nunconverged in p "
                "(rises as p shrinks: thin dashed)", y=0.12, x=1.3)
    plot(ax, r["L4N0"], G_N0, LS_R, 2.4, z=2)
    for k, w in (("L4_16", 0.9), ("L4_078", 0.9)):
        plot(ax, r[k], GREY_PRE, LS_R, w, z=2)
    plot(ax, r["L4"], G_FULL, LS_R, 1.7, z=2)
    plot(ax, pcL4, G_PC, LS_PC, 1.7, z=2)
    plot(ax, s["S1-3"], COL["S1-3"], lw=LW["S1-3"], z=4)
    ax.set_ylim(0, 640)
    style(ax, "(c) the 0.40 eV strike over half the width (W 1, p 0.00625)")
    f3, hp = fall(s["S1-3"]), hyst(pcL4)
    rows = ["S1-3: DD " + (f"{f3['dd']:.1f}" if f3 else "0") +
            ", hyst none (native, 0.1 V grid)" * (not hyst(s["S1-3"]) and not hyst(subgrid(s["S1-3"]))),
            "  Id / N0 (R) at 0.5 / 1 / 2 V " +
            " / ".join(f"{at(s['S1-3'], v) / at(r['L4N0'], v):.2f}" for v in (0.5, 1, 2)),
            f"strike (R): onset {fl['onset']:.3f} V, v50 {fl['v50']:.3f} V, DD {fl['dd']:.1f} mA/mm",
            "mean: " + (f"one step {hp[0][2]:.1f} mA/mm at {hp[0][0]:.3f}-{hp[0][1]:.3f} V" if hp else "no step"),
            "strike at 2 V, p 0.00625 / 0.0016 / 0.00078: " +
            " / ".join(f"{at(r[k], 2):.1f}" for k in ("L4", "L4_16", "L4_078"))]
    note(ax, rows, 0.015, 0.985, size=6.8)
    legend(ax, [(COL["S1-3"], 2.0, "-", "S1-3 " + CASE["S1-3"]), (G_N0, 2.4, LS_R, "0.40 eV no strike (R, band 3e17)"),
                (G_FULL, 1.7, LS_R, "0.40 eV strike full width (R)"),
                (GREY_PRE, 0.9, LS_R, "the same, p 0.0016 / 0.00078"),
                (G_PC, 1.7, LS_PC, "mean: parallel columns, f 0.5")], loc="upper left", bbox_to_anchor=(0.0, 0.81))

    # (d) S1-4 against B, B', (B + B')/2 and N0
    ax = axs[1, 0]
    f4, fBp = fall(s["S1-4"]), fall(r["Bp"])
    unconverged(ax, min(hyst(s["S1-4"])[0][1], hyst(r["Bp"])[-1][1]), "", y=0.5)   # after S1-4's or B''s fall
    for a, b in RETRY:
        ax.axvspan(a, b, color=RETRY_COL, lw=0, zorder=1)
    plot(ax, r["N0"], G_N0, LS_R, 2.4, z=2)
    plot(ax, r["B"], G_FULL, LS_R, 1.7, z=2)
    plot(ax, r["Bp"], G_FULL2, LS_R, 1.7, z=2)
    plot(ax, pcBBp, G_PC, LS_PC, 1.7, z=3)
    plot(ax, s["S1-4"], COL["S1-4"], lw=LW["S1-4"], z=4)
    ax.set_ylim(0, 330)
    style(ax, "(d) S1-4: B on one half, B' on the other (W 1): one step or two?")
    hp = hyst(pcBBp)
    h4 = hyst(s["S1-4"])
    rows = [f"S1-4: {len(h4)} fall{'s' * (len(h4) != 1)} (hyst), " + ", ".join(f"{a:.3f}-{b:.3f} V" for a, b, _ in h4),
            f"  onset {f4['onset']:.3f} V, v50 {f4['v50']:.3f} V, DD {f4['dd']:.1f}",
            f"  floor {f4['floor']:.1f} @ {f4['vfloor']:.3f} V, depth {f4['depth']:.2f} dec",
            "  (upper bound, single p)",
            f"(B+B')/2: {len(hp)} steps (hyst), " + f"{hp[0][0]:.3f}-{hp[0][1]:.3f} V",
            f"  ({hp[0][2]:.1f}) and " + ", ".join(f"{a:.3f}-{b:.3f} V" for a, b, _ in hp[1:]),
            f"B' (R): onset {fBp['onset']:.3f} V, v50 {fBp['v50']:.3f} V",
            "  its step size: a protocol number",
            "hatched: post-fall Id unconverged in p"]
    note(ax, rows, 0.985, 0.235, ha="right", va="bottom", size=6.8)
    leg = legend(ax, [(COL["S1-4"], 2.0, "-", "S1-4: B over z/W 0-0.5, B' over 0.5-1"),
                      (G_N0, 2.4, LS_R, f"N0 (R; off the axis, {at(r['N0'], 2):.0f} at 2 V)"),
                      (G_FULL, 1.7, LS_R, "B full width (R)"), (G_FULL2, 1.7, LS_R, "B' full width (R)"),
                      (G_PC, 1.7, LS_PC, "(B + B')/2: parallel columns")], loc="upper right", fontsize=7.0)
    ax.add_artist(leg)
    ax.legend([plt.Rectangle((0, 0), 1, 1, fc=RETRY_COL, ec="none")], ["S1-4 RETRY bisections (recovered)"],
              loc="upper right", bbox_to_anchor=(1.0, 0.63), fontsize=7.0, frameon=True, framealpha=0.92,
              edgecolor="none", labelcolor=RAD_LABEL, borderaxespad=0.4)

    # (e) n2DEG z profiles
    ax = axs[1, 1]
    zpanel(ax, f"(e) n2DEG across the width at y {zy['S1-1']} um: Vd 1 V (0.5 V dashed)", "n2DEG (cm^-3)")
    for k, p in zp.items():
        plot(ax, p[0.5], COL[k], ls=(0, (3, 1.6)), lw=1.2, z=3, x=0, y=1)
        plot(ax, p[1.0], COL[k], lw=2.0, z=4, x=0, y=1, marker="o", ms=2.6)
    ax.set_ylim(3e14, 3e20)
    halves(ax)
    legend(ax, [(COL[k], 2.0, "-", f"{k} {ZNAME[k]}") for k in zp] +
           [(RAD_LABEL, 2.0, "-", "Vd 1 V"), (RAD_LABEL, 1.2, (0, (3, 1.6)), "Vd 0.5 V")],
           loc="center right", bbox_to_anchor=(1.0, 0.47), fontsize=7.0, handlelength=2.2)
    note(ax, [f"zprof_y {', '.join(sorted(set(zy.values())))} um (run.json)", "strike centres: B y 0.60,",
              "B' y 0.485, 0.40 eV strike y 0.55", "edge at W/2: erf, sigma_z 0.03 um",
              f"W 0.25: {len(zp['S1-1'][1.0])} z planes, W 1: {len(zp['S1-2'][1.0])}"], 0.015, 0.02, va="bottom",
         size=6.8)

    # (f) trap fill at x 0.008 um
    ax = axs[1, 2]
    zpanel(ax, "(f) trap fill at x 0.008 um across the width, Vd 1 V", "trap fill (cm^-3)")
    for k, p in zp.items():
        plot(ax, p[1.0], COL[k], lw=2.0, z=4, x=0, y=2, marker="o", ms=2.6)
    ax.set_ylim(1e17, 2e19)
    halves(ax, edge=False)
    rows = [f"Vd 1 V, y {zy['S1-1']} um: Te (K)   trap fill (cm^-3)"]
    for k, p in zp.items():
        d = p[1.0]
        rows.append(f"  {k}   {d[:, 3].min():4.0f}-{d[:, 3].max():<4.0f}   {d[:, 2].min():.2e}-{d[:, 2].max():.2e}")
    note(ax, rows, 0.985, 0.02, ha="right", va="bottom", size=6.8)
    legend(ax, [(COL[k], 2.0, "-", f"{k} {ZNAME[k]}") for k in zp], loc="upper left", bbox_to_anchor=(0.0, 0.86),
           fontsize=7.0, handlelength=2.2)

    fig.suptitle("3D strike sweep stage 1: half-width strikes in a FANGS 3D slice (rectangles, SiN, 28 V stress, "
                 "Vg +1 V, Vd 0-2 V; jobs 54639707 / 54639708)", fontsize=11.5, x=0.01, y=0.995, ha="left", va="top",
                 color=RAD_LABEL)
    handles = [Line2D([], [], color=RAD_LABEL, lw=2.0), Line2D([], [], color=GREY_DARK, ls=LS_R, lw=1.8),
               Line2D([], [], color=G_PC, ls=LS_PC, lw=1.8),
               plt.Rectangle((0, 0), 1, 1, fc="white", ec=HATCH, hatch="////", lw=0)]
    names = ["3D slice, strike over part of the width",
             "R: FANGS 2D rectangles, full width (= 3D slice when z-uniform)",
             "parallel columns from R curves (H1)", "after a full-width fall: current unconverged in p"]
    fig.legend(handles, names, loc="upper left", bbox_to_anchor=(0.01, 0.962), ncol=4, frameon=False, fontsize=8.3,
               handlelength=2.8, columnspacing=1.6, labelcolor=RAD_LABEL)
    fig.text(0.99, 0.962, "p = Vd step / 4 fill passes; model output only", fontsize=8.0, ha="right", va="top",
             color=RAD_LABEL)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")

    # ---- the numbers behind the figure
    print("\nprovenance (run.json): each 3D case against its references; keys that differ outside the 3D geometry")
    rmap = {"S1-1": ("N0", "B"), "S1-5": ("N0_16", "B_16"), "S1-2": ("N0", "B"),
            "S1-3": ("L4N0", "L4", "L4_16", "L4_078"),
            "S1-4": ("N0", "B", "Bp")}
    for k, keys in rmap.items():
        a3 = runargs(lab[k][1])
        print(f"{k}: {lab[k][1]} dim {a3.get('dim')} W {a3.get('width')} vd_step {a3['vd_step']} fill_iters "
              f"{a3.get('fill_iters')} vd_max {a3['vd_max']} zprof_y {a3.get('zprof_y')} "
              f"dam_gauss_f '{a3['dam_gauss_f']}'")
        for rk in keys:
            a2 = runargs(rl[rk][1])
            diff = {q: (a3.get(q), a2.get(q)) for q in sorted(set(a3) | set(a2))
                    if a3.get(q) != a2.get(q) and q not in ALLOWED and q != "dam_gauss_f"}
            print(f"    vs {rk:6s} {rl[rk][1]}: dim {a2.get('dim', '2')} init_2d {a2.get('init_2d')} vd_step "
                  f"{a2['vd_step']} fill_iters {a2.get('fill_iters')} dam_gauss_f '{a2['dam_gauss_f']}'; other diffs "
                  f"{diff or 'none'}")
    v4 = s["S1-4"][:, 0]
    print(f"S1-4 grid: {len(v4)} points, {v4[0]}-{v4[-1]} V, uniform 0.025 V: {bool(np.allclose(np.diff(v4), 0.025))}; "
          "retry end points present: " + ", ".join(f"{b}: {bool(np.any(np.isclose(v4, b)))}" for _, b in RETRY))

    def row(name, d, n0=None):
        f = fall(d)
        fs = (f"DD {f['dd']:.4g}, onset {f['onset']:.6g} V, v50 {f['v50']:.4f} V, peak {f['peak']:.4g}, floor "
              f"{f['floor']:.3g} @ {f['vfloor']:.4f} V, depth {f['depth']:.3f} dec") if f else "no fall (DD 0)"
        hn = "; ".join(f"{a:.4g}-{b:.4g} V ({x:.1f})" for a, b, x in hyst(d)) or "none"
        hs = "; ".join(f"{a:.4g}-{b:.4g} V ({x:.1f})" for a, b, x in hyst(subgrid(d))) or "none"
        vs = (0.25, 0.45, 0.5, 1, 2)
        ids = " / ".join(f"{at(d, v):.4g}" for v in vs)
        rat = ("; / N0 " + " / ".join(f"{at(d, v) / at(n0, v):.3f}" for v in vs)) if n0 is not None else ""
        print(f"{name}: {fs}; hyst native {hn}, sub-grid {hs}; Id 0.25/0.45/0.5/1/2 V {ids}{rat}")

    print("\n3D cases (Id_dev, mA/mm; ratios against R N0 at the same p)")
    for k in lab:
        row(f"{k} ({CASE[k]})", s[k], r[{"S1-5": "N0_16", "S1-3": "L4N0"}.get(k, "N0")])
    print("R references and parallel columns")
    for k in rl:
        row(f"{k} {rl[k][1]}", r[k])
    for name, d in (("(N0+B)/2 p 0.00625", pcB), ("(N0+B)/2 p 0.0016", pcB16), ("(B+B')/2 p 0.00625", pcBBp),
                    ("(L4N0+L4)/2 p 0.00625", pcL4)):
        row(name, d)
    print(f"\nf_eff (drawn where N0 - full >= {DMIN:.0f} mA/mm)")
    for k, (v, f) in fe.items():
        x = fall(r[refs[k][1]])["v50"]
        pre, post = f[v < x - 0.05], f[v > x + 0.05]
        print(f"{k} vs {refs[k]}: from {v[0]:.4f} V; " +
              ", ".join(f"{q} V {np.interp(q, v, f):.3f}" for q in (0.2, 0.3, 0.35, 0.4, 0.45, 0.5, 0.75, 1, 1.5, 2)
                        if q >= v[0]) +
              f"; before the full-width v50 {x:.3f} V: {pre.min():.3f}-{pre.max():.3f}; after: {post.min():.3f}-"
              f"{post.max():.3f}")
    print("\nz profiles (zprof_y from run.json): n2DEG at the z = 0 wall / z = W wall, trap fill at x 0.008, Te")
    for k, p in zp.items():
        for vd, d in p.items():
            print(f"{k} Vd {vd}: n2DEG {d[0, 1]:.3g} / {d[-1, 1]:.3g} (min {d[:, 1].min():.3g} at z/W "
                  f"{d[np.argmin(d[:, 1]), 0]:.3f}); trap fill {d[0, 2]:.3g} / {d[-1, 2]:.3g} "
                  f"(max {d[:, 2].max():.3g}); "
                  f"Te {d[0, 3]:.1f} / {d[-1, 3]:.1f} K (max {d[:, 3].max():.1f})")
    print("Post-fall current quoted only to 2 V and unconverged; depths are upper bounds; model output only")


if __name__ == "__main__":
    main(*cli(__doc__, 0))
