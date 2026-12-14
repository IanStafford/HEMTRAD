"""Stage 3 of the 3D strike sweep (kb/model/3d-strike-sweep.md, "Stage 3 as submitted (r3dS3)"): half-width, 95% and
tiled strikes at Vg -2 V, plus the two stage-2 leftovers (S1-3 to 4 V, a third z mesh), in a FANGS 3D slice
(rectangles, STRUMPACK, reflecting side walls), SiN lean c3d mesh, 28 V stress state, fill_iters 4, Vd step 0.025 V
(p = Vd_step / fillIters = 0.00625 throughout), against FANGS 2D on rectangles (R, init_2d=quad, full-width strikes; R
equals the 3D slice for z-uniform damage). Files are <label>_IdVd.csv (Vd, Id_dev, Id_ext, peak Te; Id_dev used),
<label>_zprof_y<y>_Vd<x.xxxxxx>.csv (z_um, n2deg_cm3, trapfill_x0.008_cm3, Te_K, Ey_Vcm), run.json (the FANGS argv) and
slurm-<job>_<task>.out one level up, found by glob on the label.
  r3dS3a 55131181 (results/fangs_r3d/20261210_r3dS3a), Vg -2 V (vg_out -2.0), Vd 0-1 V, W 1 um:
      task 0 = S3-half (S3-half_B_W1_vgm2_dv0.025), B over z 0..0.5; task 1 = S3-c95 (S3-c95_B_W1_vgm2_dv0.025), B over
      0..0.95 (z_spacing_at_width 0.0125); task 2 = S3-tile (S3-tile_B_P_W1_vgm2_dv0.025), B over 0..0.5 and the partner
      (y 0.485 um, 2.4e18) over 0.5..1 (the touching tile, 15 z planes), six RETRY-failed lines (bisections of
      0.525->0.55 and 0.9->0.925 V), recovered, 41 points; task 3 = S3-tileov's first try, killed OUT_OF_MEMORY (64 GB)
      at Vd 0.425 V, not used (the rerun reproduces it to 0.425 V).
  r3dS3b 55425473 task 3 (results/fangs_r3d/20261212_r3dS3b), the S3-tileov rerun at 128 GB (same label
      S3-tileov_B_P_W1_vgm2_dv0.025 and params): B over z 0..0.56 and the partner over 0.44..1 (the overlapping tile,
      120 nm nominal overlap), 23 z planes (15 nm cells over 0.44-0.56) against the touching tile's 15, so the
      touching/overlapping contrast mixes overlap with the z mesh. COMPLETED to 1 V on Dec 13 at 06:50 after 19:50:41
      elapsed (MaxRSS 62.4 GiB of 128 GB, 158.7 CPU-h), RADIV DONE, four RETRY-failed lines in three intervals
      (0.5->0.525, 0.825->0.85, 0.95->0.975 V), all recovered by bisection; its second steep stage on the log axis
      starts in the retried 0.5-0.525 V step.
  R references at Vg -2 V: N0 = r3dChkQ 54639706 task 14 (results/fangs_r3d/20261208_r3dChkQ,
      q_conv_vgm2_dv0.025_sin_c3d_N0); B = task 6 (q_conv_vgm2_dv0.025_sin_c3d_B); the partner at full width = r3dS3q
      55131182 task 0 (results/fangs_r3d/20261210_r3dS3q, q_conv_vgm2_dv0.025_sin_c3d_y0.485_b2.4e18).
  Vg +1 V counterparts: S1-2 (r3dS1b 54639708 task 1, S1-2_B_half_W1_dv0.025), S2-c95 (r3dS2a 54968356 task 2,
      S2-c95_B_W1_dv0.025), S2-tile (task 3, S2-tile_B_P_W1_dv0.025; data stop at 1.275 V); N0 and B at +1 V = r3dPquad
      54551704 tasks 7 and 12 (pq_dv0.025_f4_N0, pq_dv0.025_f4_B).
  S1-3x = r3dS2b 54968357 task 4 (results/fangs_r3d/20261209_r3dS2b, S1-3x_lev0.4_half_W1_dv0.025): the 0.40 eV strike
      over half of W 1 (band 3e17, trap 0.40 eV, strike y 0.55 at 8e17), Vg +1 V, to Vd 4 V. References: the 0.40 eV
      no-strike to 4 V = r3dS2q 54968358 task 5 (q_conv_map_dv0.025_sin_c3d_lev0.4_N0_v4); the 0.40 eV strike at full
      width = r3dPquad task 10 (pq_dv0.025_f4_lev0.4_N1). S1-3 (r3dS1b task 2, to 2 V) is checked against it.
  S2-7b = r3dS2c 55121350 task 6 (results/fangs_r3d/20261210_r3dS2c, S2-7b_B_half_W0.25_zfull_dv0.025): S1-1 (B over
      half of W 0.25, Vg +1 V) with every z spacing halved, 17 z planes; against S1-1 (r3dS1a 54639707 task 0, 9 planes)
      and S2-7 (r3dS2a task 5, 13 planes).
Damage: N0 = band 2e17 (field-scaled stress damage), no strike; B = N0 + strike at y 0.60 um, 3.2e18, sigma 0.03 um;
the partner = N0 + y 0.485 at 2.4e18; erf edges in z, sigma_z 0.03 um. The script prints, from run.json, vg_out and the
arguments in which each 3D case differs from its references, and the log markers of each task.
Metrics as plot_r3dStage1.py, whose helpers it imports: DD = the largest fall from the running maximum (mA/mm); onset =
the Vd of the running peak before it; v50 = the 50% crossing (linear in Id); floor = the minimum after the peak; depth =
log10(peak / floor), an upper bound at one p; the hyst rule on the native and the 0.1 V grid; f_eff = (N0 - 3D) /
(N0 - full) at matched p and matched Vg where N0 - full >= 20 mA/mm. Parallel columns (H1): f_eff = f and
Id = (1 - f) N0 + f full.
Panels: (a) Vg -2 V, linear: half and 95% with R N0 and B; (b) the same on a log axis with the touching tile (15 z
planes), the overlapping tile (23 z planes), the partner, B and (B + partner)/2, open rings on the overlapping tile at
the retried 0.5-0.525 V step; (c) Id/N0 (matched Vg) of half, 95% and the touching tile at Vg -2 V (thick) and +1 V
(thin), 0-1 V, B's v50 at each Vg marked; (d) n2DEG z profiles at y 0.60 um (both tiles also at 0.55, dashed),
Vd 0.75 V, Vg -2 V, against z/W, strike edges and the overlap zone (z/W 0.44-0.56) marked, the two tiles' z planes
(15, 23) stated; (e) S1-3x: f_eff and Id/N0 to 4 V with the parallel-column lines; (f) the z series at W 0.25: Id of
the 9- and 13-plane runs over the 17-plane run. 3D solid, R references dashed grey, parallel columns dotted. Top strip:
Vd past the full-width fall, where the current after a fall is not converged in p. 3D peak Te is not used. The numbers
behind the figure are printed. Model output only; readings are inference.
usage: python3 analysis/plot_r3dStage3.py [out.png]
    (default figures/rad3d/stage3.png)"""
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
from common import GREY_DARK, RAD_EDGE, RAD_LABEL, RAD_TICK, SEQ_COLORS, STRIKE_SIN_28, axes_rc, cli  # noqa: E402
from plot_r3dStage1 import (ALLOWED, DIRS, DMIN, G_FULL, G_FULL2, G_N0, G_PC, HATCH, LS_PC, LS_R, PQ, S1A, S1B,  # noqa: E402
                            ZCOLS, at, fall, feff, hyst, legend, load, pc, plot, runargs, style, subgrid)

R3 = "results/fangs_r3d"
S2A, S2B, S2C, S2Q = (f"{R3}/{x}" for x in ("20261209_r3dS2a", "20261209_r3dS2b", "20261210_r3dS2c",
                                            "20261209_r3dS2q"))
S3A, S3Q, CQ = f"{R3}/20261210_r3dS3a", f"{R3}/20261210_r3dS3q", f"{R3}/20261208_r3dChkQ"
S3B = f"{R3}/20261212_r3dS3b"   # the S3-tileov rerun (55425473_3); the first try (S3A task 3) was killed OOM at 0.425 V
VM = 1.0                     # Vd range of the Vg -2 V runs
F = {"half": 0.5, "c95": 0.95, "tile": None, "tileov": None}
COL = {"half": STRIKE_SIN_28[1], "c95": STRIKE_SIN_28[3], "tile": SEQ_COLORS[3], "tileov": SEQ_COLORS[2],
       "S1-3x": "#6a3d9a", "S1-1": STRIKE_SIN_28[1], "S2-7": STRIKE_SIN_28[3]}
NAME = {"half": "S3-half", "c95": "S3-c95", "tile": "S3-tile", "tileov": "S3-tileov", "half+": "S1-2",
        "c95+": "S2-c95", "tile+": "S2-tile", "S1-3x": "S1-3x", "S1-3": "S1-3", "S2-7b": "S2-7b", "S1-1": "S1-1",
        "S2-7": "S2-7"}
LAB = {"half": (S3A, "S3-half_B_W1_vgm2_dv0.025"), "c95": (S3A, "S3-c95_B_W1_vgm2_dv0.025"),
       "tile": (S3A, "S3-tile_B_P_W1_vgm2_dv0.025"), "tileov": (S3B, "S3-tileov_B_P_W1_vgm2_dv0.025"),
       "half+": (S1B, "S1-2_B_half_W1_dv0.025"), "c95+": (S2A, "S2-c95_B_W1_dv0.025"),
       "tile+": (S2A, "S2-tile_B_P_W1_dv0.025"), "S1-3x": (S2B, "S1-3x_lev0.4_half_W1_dv0.025"),
       "S1-3": (S1B, "S1-3_lev0.4_half_W1_dv0.025"), "S2-7b": (S2C, "S2-7b_B_half_W0.25_zfull_dv0.025"),
       "S1-1": (S1A, "S1-1_B_half_W0.25_dv0.025"), "S2-7": (S2A, "S2-7_B_half_W0.25_zhalf_dv0.025")}
RL = {"N0m": (CQ, "q_conv_vgm2_dv0.025_sin_c3d_N0"), "Bm": (CQ, "q_conv_vgm2_dv0.025_sin_c3d_B"),
      "Pm": (S3Q, "q_conv_vgm2_dv0.025_sin_c3d_y0.485_b2.4e18"),
      "N0p": (PQ, "pq_dv0.025_f4_N0"), "Bp": (PQ, "pq_dv0.025_f4_B"),
      "L4N0": (S2Q, "q_conv_map_dv0.025_sin_c3d_lev0.4_N0_v4"), "L4": (PQ, "pq_dv0.025_f4_lev0.4_N1")}
VMAXK = {"S1-3x": 4.0, "L4N0": 4.0, "L4": 4.0}    # loaded to 4 V; the rest to 2 V (the -2 V runs end at 1 V or later)
LS_ZY = (0, (3, 1.6))        # the tile's second z profile
LS_P = (0, (6, 1.6, 1.2, 1.6))   # the partner (R)
VZ = 0.75                    # Vd of the z profiles in (d)
OVZ = (0.44, 0.56)           # the overlapping tile's overlap zone (z/W at W 1)
RETRY_OV = (0.5, 0.525)      # S3-tileov's retried step where its second log stage starts (slurm-55425473_3.out)


def sci(x):
    """8.14e-04 -> '8.1e-4'."""
    m, e = f"{x:.1e}".split("e")
    return f"{m}e{int(e)}"


def strip(ax, v0, v1):
    """A hatched strip along the top of a panel where post-fall currents are unconverged in p."""
    ax.axvspan(v0, v1, 0.965, 1.0, facecolor="white", edgecolor=HATCH, hatch="//////", lw=0, zorder=1)


def tag(ax, x, y, text, ha="center", va="center", size=7.6, **kw):
    ax.text(x, y, text, fontsize=size, ha=ha, va=va, color=RAD_LABEL, zorder=9, **kw)


def zprof(label, y, vd=VZ):
    """The z profile at cut y (um) and Vd, z in units of the slice width W (from run.json)."""
    w = float(runargs(label)["width"])
    with open(os.path.join(DIRS[label], f"{label}_zprof_y{y:.3f}_Vd{vd:.6f}.csv")) as fh:
        head = [t.strip() for t in fh.readline().split(",")]
        if head != ZCOLS:
            raise SystemExit(f"{label} zprof columns {head}, expected {ZCOLS}")
        d = np.array([[float(t) for t in l.split(",") if t.strip()] for l in fh if l.strip()])
    d[:, 0] /= w
    return d


def nplanes(label):
    """The number of z planes: rows of the task's first z profile (stage 1 names them <label>_zprof_Vd<x.xx>.csv)."""
    g = sorted(glob.glob(os.path.join(DIRS[label], f"{label}_zprof_*.csv")))
    with open(g[0]) as fh:
        return sum(1 for l in fh if l.strip()) - 1


def ratio(d, ref, vmax=VM):
    """Id / ref on d's Vd grid, Vd > 0 and Vd <= vmax."""
    m = (d[:, 0] > 0) & (d[:, 0] <= vmax + 1e-9)
    return d[m, 0], d[m, 1] / np.interp(d[m, 0], ref[:, 0], ref[:, 1])


def logcheck(label):
    """(job_task, run.json status, RADIV DONE, RETRY-failed lines, GAVE UP lines, oom lines) of a task."""
    j = json.load(open(os.path.join(DIRS[label], "run.json")))
    job, task = j["slurm"]["SLURM_ARRAY_JOB_ID"], j["slurm"]["SLURM_ARRAY_TASK_ID"]
    g = glob.glob(os.path.join(os.path.dirname(DIRS[label]), f"slurm-{job}_{task}.out"))
    txt = open(g[0], errors="replace").read() if g else ""
    lines = txt.splitlines()
    return (f"{job}_{task}", j.get("status"), "RADIV DONE" in txt, sum("RETRY" in l and "failed" in l for l in lines),
            sum("GAVE UP" in l for l in lines), sum("oom" in l.lower() for l in lines), bool(g))


def main(out="figures/rad3d/stage3.png"):
    plt.rcParams.update(axes_rc(9, RAD_LABEL, RAD_EDGE, RAD_TICK,
                                {"font.family": "DejaVu Sans", "hatch.linewidth": 0.7}))
    s = {k: load(*v, vmax=VMAXK.get(k, 2.0)) for k, v in LAB.items()}
    r = {k: load(*v, vmax=VMAXK.get(k, 2.0)) for k, v in RL.items()}
    n0m, bm, pm, n0p, bp = r["N0m"], r["Bm"], r["Pm"], r["N0p"], r["Bp"]
    cut = {k: d[d[:, 0] <= VM + 1e-9] for k, d in (("N0m", n0m), ("Bm", bm), ("Pm", pm))}   # -2 V refs to 1 V
    pcT = pc(cut["Bm"], cut["Pm"])
    fl = {k: fall(s[k]) for k in ("half", "c95", "tile", "tileov")}
    fB, fP = fall(cut["Bm"]), fall(cut["Pm"])
    vBm, vBp, vL4 = hyst(cut["Bm"])[0][1], hyst(bp)[0][1], hyst(r["L4"])[0][1]   # ends of the full-width falls
    zp = {k: zprof(LAB[k][1], 0.60) for k in ("half", "c95", "tile", "tileov")}
    z55 = {k: zprof(LAB[k][1], 0.55) for k in ("tile", "tileov")}
    zpl = {k: nplanes(LAB[k][1]) for k in ("tile", "tileov")}

    fig, axs = plt.subplots(2, 3, figsize=(16, 9.5))

    # (a) Vg -2 V, linear: half and 95% with N0 and B
    ax = axs[0, 0]
    strip(ax, vBm, VM)
    plot(ax, cut["N0m"], G_N0, LS_R, 2.4, z=2)
    plot(ax, cut["Bm"], G_FULL, LS_R, 1.7, z=2)
    for k in ("half", "c95"):
        plot(ax, s[k], COL[k], z=4)
    ax.set_ylim(0, 205)
    style(ax, "(a) Vg -2 V: B over half and over 95% of W 1 um", ylabel="Id at Vg -2 V (mA/mm)", xlim=(0, VM))
    tag(ax, 0.985, at(s["half"], 0.985) - 6, "f 0.5", ha="right", va="top")
    tag(ax, 0.985, at(s["c95"], 0.985) + 5, "f 0.95", ha="right", va="bottom")
    tag(ax, 0.985, at(cut["Bm"], 0.985) + 5, "f 1 (B, R)", ha="right", va="bottom")
    legend(ax, [(G_N0, 2.4, LS_R, "f 0 (R, N0: no strike)")] +
           [(COL[k], 2.0, "-", f"f {F[k]:.2f}:  " + (f"DD {fl[k]['dd']:.0f} from {fl[k]['onset']:.3f} V" if fl[k]
                                                     else f"no fall; {at(s[k], VM) / at(n0m, VM):.2f} of N0 at 1 V"))
            for k in ("half", "c95")] +
           [(G_FULL, 1.7, LS_R, f"f 1 (R, B full width):  DD {fB['dd']:.0f} from {fB['onset']:.3f} V")],
           loc="upper left", bbox_to_anchor=(0.0, 0.955))

    # (b) the same on a log axis, with the tiles and the partner
    ax = axs[0, 1]
    strip(ax, vBm, VM)
    plot(ax, cut["N0m"], G_N0, LS_R, 2.4, z=2)
    plot(ax, cut["Bm"], G_FULL, LS_R, 1.7, z=2)
    plot(ax, cut["Pm"], G_FULL2, LS_P, 1.7, z=2)
    plot(ax, pcT, G_PC, LS_PC, 1.7, z=3)
    for k in ("half", "c95"):
        plot(ax, s[k], COL[k], z=4)
    plot(ax, s["tile"], COL["tile"], lw=2.2, z=5)
    plot(ax, s["tileov"], COL["tileov"], lw=2.0, z=6)
    ov = s["tileov"]
    rv = [np.isclose(ov[:, 0], v).nonzero()[0][0] for v in RETRY_OV]   # the retried step's end points
    ax.plot(ov[rv, 0], ov[rv, 1], ls="none", marker="o", ms=5.5, mfc="white", mew=1.4, color=COL["tileov"], zorder=8)
    ax.set_yscale("log", nonpositive="mask")
    ax.set_ylim(3e-6, 2e3)
    style(ax, "(b) Vg -2 V on a log axis, with the tiles", ylabel="Id at Vg -2 V (mA/mm)", xlim=(0, VM))
    ft, fo = fl["tile"], fl["tileov"]
    tag(ax, 0.985, at(s["tile"], 0.985) * 0.6,
        f"touching tile: v50 {ft['v50']:.3f} V,\n{s['tile'][-1, 1]:.2f} mA/mm at 1 V", ha="right", va="top", size=7.2)
    tail = ", still falling" if ov[-1, 1] < ov[-2, 1] else ""
    tag(ax, 0.985, 0.42, f"overlapping tile: v50 {fo['v50']:.3f} V,\n{sci(ov[-1, 1])} mA/mm at 1 V{tail};\n"
        f"rings: its 2nd log stage starts in\na retried step ({RETRY_OV[0]:g}-{RETRY_OV[1]:g} V)", ha="right", va="top",
        size=7.2)
    legend(ax, [(COL["tile"], 2.2, "-", f"touching tile, {zpl['tile']} z planes"),
                (COL["tileov"], 2.0, "-", f"overlapping tile, {zpl['tileov']} z planes"),
                (G_FULL, 1.7, LS_R, "B full width (R)"), (G_FULL2, 1.7, LS_P, "partner full width (R)"),
                (G_PC, 1.7, LS_PC, "(B + partner)/2")],
           loc="lower left", fontsize=6.8, labelspacing=0.4, handlelength=2.2)

    # (c) Id/N0 at both biases, matched Vg references
    ax = axs[0, 2]
    strip(ax, min(vBm, vBp), VM)
    for v50, t in ((fall(bp)["v50"], "B v50\n+1 V"), (fB["v50"], "B v50\n-2 V")):
        ax.axvline(v50, color=RAD_EDGE, lw=0.9, ls=(0, (2, 2)), zorder=1)
        tag(ax, v50 + (0.008 if "-2" in t else -0.008), 0.0125, t, ha="left" if "-2" in t else "right", va="bottom",
            size=7.0)
    for k in ("half", "c95", "tile"):
        x, q = ratio(s[k + "+"], n0p)
        ax.plot(x, q, color=COL[k], lw=1.1, zorder=3, marker="o", ms=3.2, mfc="white", mew=1.0, markevery=2)
        x, q = ratio(s[k], n0m)
        ax.plot(x, q, color=COL[k], lw=2.4, zorder=4)
    ax.set_yscale("log")
    ax.set_ylim(0.01, 1.5)
    ax.set_yticks([0.01, 0.1, 1], ["0.01", "0.1", "1"])
    style(ax, "(c) Vg -2 V against +1 V: current left, over N0", ylabel="Id / N0 (R, same Vg, same p)", xlim=(0, VM))
    h = [Line2D([], [], color=COL[k], lw=2.4) for k in ("half", "c95", "tile")] + \
        [Line2D([], [], color=GREY_DARK, lw=2.4), Line2D([], [], color=GREY_DARK, lw=1.1, marker="o", ms=3.2,
                                                         mfc="white", mew=1.0)]
    ax.legend(h, ["f 0.5 (half)", "f 0.95", "touching tile", "Vg -2 V (stage 3)", "Vg +1 V (stages 1-2)"],
              loc="lower left", bbox_to_anchor=(0.0, 0.13), fontsize=7.4, frameon=True, framealpha=0.92,
              edgecolor="none", labelcolor=RAD_LABEL, handlelength=2.6, ncol=1)

    # (d) n2DEG z profiles at Vd 0.75 V, Vg -2 V
    ax = axs[1, 0]
    ax.axvspan(*OVZ, facecolor=SEQ_COLORS[0], alpha=0.45, lw=0, zorder=0)
    for x, k in ((0.5, "tile"), (0.95, "c95")):
        ax.axvline(x, color=RAD_EDGE, lw=1.0, ls=(0, (3, 2)), zorder=1)
    tag(ax, 0.49, 0.985, "strike edge:\nhalf, touching tile", ha="right", va="top", size=7.0,
        transform=ax.get_xaxis_transform())
    tag(ax, OVZ[1] + 0.01, 0.985, "overlap zone\n(overlapping tile)", ha="left", va="top", size=7.0,
        transform=ax.get_xaxis_transform())
    tag(ax, 0.94, 0.985, "f 0.95", ha="right", va="top", size=7.0, transform=ax.get_xaxis_transform())
    for k, d in z55.items():
        plot(ax, d, COL[k], ls=LS_ZY, lw=1.3, z=3, x=0, y=1)
    for k, d in zp.items():
        plot(ax, d, COL[k], lw=2.0, z=5 if k == "tileov" else 4, x=0, y=1, marker="o", ms=2.8)
    ax.set_yscale("log")
    ax.set_ylim(1e9, 1e21)
    style(ax, f"(d) n2DEG across the width, Vg -2 V, Vd {VZ:g} V", ylabel="n2DEG (cm^-3)",
          xlabel="z / W (0 and 1: reflecting side walls)", xlim=(0, 1))
    lg = legend(ax, [(COL["half"], 2.0, "-", "f 0.5, y 0.60 (B's centre)"), (COL["c95"], 2.0, "-", "f 0.95, y 0.60"),
                     (COL["tile"], 2.0, "-", "touching tile, y 0.60"), (COL["tile"], 1.3, LS_ZY, "touching tile, y 0.55")],
                loc="lower right", bbox_to_anchor=(1.0, 0.02), fontsize=7.0)
    ax.add_artist(lg)
    lg = legend(ax, [(COL["tileov"], 2.0, "-", "overlapping tile, y 0.60"),
                     (COL["tileov"], 1.3, LS_ZY, "overlapping tile, y 0.55")],
                loc="center left", bbox_to_anchor=(0.0, 0.56), fontsize=7.0, alignment="left",
                title=f"z planes: touching tile {zpl['tile']},\noverlapping tile {zpl['tileov']}", title_fontsize=7.0)
    lg.get_title().set_color(RAD_LABEL)
    lows = []
    for k, t in (("tile", "touching tile"), ("tileov", "overlapping tile")):
        low = zp[k][zp[k][:, 1] < 1e9, 0]
        if len(low):
            lows.append(f"{t} near z/W " + (f"{low[0]:.2f}" if len(low) == 1 else f"{low[0]:.2f}-{low[-1]:.2f}"))
    if lows:
        tag(ax, 0.40, 1.3e9, "below the axis:\n" + ",\n".join(lows), ha="right", va="bottom", size=7.0)

    # (e) S1-3x: f_eff and Id/N0 to 4 V
    ax = axs[1, 1]
    x4 = s["S1-3x"]
    strip(ax, vL4, 4.0)
    ax.axhline(0.5, color=G_PC, lw=1.4, ls=LS_PC, zorder=2)
    v = x4[x4[:, 0] > 0, 0]
    ax.plot(v, 0.5 * (1 + np.interp(v, r["L4"][:, 0], r["L4"][:, 1]) / np.interp(v, r["L4N0"][:, 0],
                                                                                   r["L4N0"][:, 1])),
            color=G_PC, lw=1.4, ls=LS_PC, zorder=2)
    vf, fe = feff(x4, r["L4N0"], r["L4"])
    ax.plot(vf, fe, color=COL["S1-3x"], lw=2.4, zorder=4)
    x, q = ratio(x4, r["L4N0"], 4.0)
    ax.plot(x, q, color=COL["S1-3x"], lw=1.2, zorder=4, marker="s", ms=3.0, mfc="white", mew=1.0, markevery=4)
    ax.set_ylim(0, 1.05)
    style(ax, "(e) S1-3x: the 0.40 eV strike over half of W 1, Vg +1 V",
          ylabel="f_eff;  Id / N0 (0.40 eV, R, same p)", xlim=(0, 4.0))
    tag(ax, 3.95, np.interp(3.95, vf, fe) - 0.03, "f_eff", ha="right", va="top")
    tag(ax, 3.95, np.interp(3.95, x, q) + 0.03, "Id / N0", ha="right", va="bottom")
    tag(ax, 3.95, 0.95, "dotted: parallel columns (H1),\nf_eff = f = 0.5 and Id / N0 = (N0 + strike) / 2N0",
        ha="right", va="top", size=7.2)
    ax.axvline(2.0, color=RAD_EDGE, lw=0.8, ls=(0, (2, 2)), zorder=1)
    tag(ax, 2.03, 0.08, "S1-3 ended here;\nS1-3x is the same to 2 V", ha="left", va="bottom", size=7.0)

    # (f) the z series at W 0.25
    ax = axs[1, 2]
    ref = s["S2-7b"]
    zr = {}
    for k in ("S1-1", "S2-7"):
        a = s[k]
        if len(a) != len(ref) or not np.allclose(a[:, 0], ref[:, 0]):
            raise SystemExit(f"{k} and S2-7b are not on the same Vd grid")
        zr[k] = np.column_stack([a[1:, 0], 100 * (a[1:, 1] / ref[1:, 1] - 1)])
    ax.axhline(0, color=RAD_EDGE, lw=1.0, zorder=1)
    planes = {k: nplanes(LAB[k][1]) for k in ("S1-1", "S2-7", "S2-7b")}
    for k in ("S1-1", "S2-7"):
        plot(ax, zr[k], COL[k], z=4)
        j = int(np.argmax(np.abs(zr[k][:, 1])))
        ax.plot(*zr[k][j], marker="o", ms=5.5, color=COL[k], zorder=5)
        lft = k == "S2-7"   # S2-7's label on the left of its peak, clear of S1-1's curve
        tag(ax, zr[k][j, 0] + (-0.07 if lft else 0.05), zr[k][j, 1], f"{zr[k][j, 1]:+.2f}% at {zr[k][j, 0]:.3f} V",
            ha="right" if lft else "left", va="center" if lft else "bottom")
    ax.set_ylim(-1.2, 1.2)
    style(ax, f"(f) z mesh, f 0.5, W 0.25, Vg +1 V: against {planes['S2-7b']} planes",
          ylabel="Id over the 17-plane run (S2-7b) - 1 (%)")
    legend(ax, [(COL[k], 2.0, "-", f"{NAME[k]}: {planes[k]} z planes") for k in ("S1-1", "S2-7")], loc="lower left")

    fig.suptitle("3D strike sweep stage 3: coverage and tiling at Vg -2 V, the 0.40 eV strike to 4 V and a third z mesh "
                 "in a FANGS 3D slice (rectangles, SiN, 28 V stress)",
                 fontsize=11.5, x=0.01, y=0.995, ha="left", va="top", color=RAD_LABEL)
    handles = [Line2D([], [], color=RAD_LABEL, lw=2.0), Line2D([], [], color=GREY_DARK, ls=LS_R, lw=1.8),
               Line2D([], [], color=G_PC, ls=LS_PC, lw=1.8),
               plt.Rectangle((0, 0), 1, 1, fc="white", ec=HATCH, hatch="//////", lw=0)]
    names = ["3D slice", "R: FANGS 2D rectangles, full width (= 3D slice when z-uniform)",
             "parallel columns from R curves (H1)", "past the full-width fall: current after a fall is unconverged in p"]
    fig.legend(handles, names, loc="upper left", bbox_to_anchor=(0.005, 0.968), ncol=4, frameon=False, fontsize=8.3,
               handlelength=2.8, columnspacing=1.6, labelcolor=RAD_LABEL)
    fig.text(0.01, 0.938, "DD: largest fall (mA/mm); partner: strike at y 0.485 um, 2.4e18; p = Vd step / 4 fill passes "
             "= 0.00625 in every curve; depths are single-p upper bounds; model output only. Jobs 55131181 / 55131182 "
             "(Vg -2 V), 55425473_3 (S3-tileov), 54968357_4 (S1-3x), 55121350_6 (S2-7b).", fontsize=8.0,
             ha="left", va="top", color=RAD_LABEL)
    fig.tight_layout(rect=(0, 0, 1, 0.925), w_pad=2.0)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")

    # ---- the numbers behind the figure
    print("\nprovenance (run.json): vg_out and the keys in which each 3D case differs from its references "
          "(outside the 3D geometry)")
    refs = {"half": ("N0m", "Bm"), "c95": ("N0m", "Bm"), "tile": ("Bm", "Pm"), "tileov": ("Bm", "Pm"),
            "half+": ("N0p", "Bp"), "c95+": ("N0p", "Bp"), "tile+": ("Bp",), "S1-3x": ("L4N0", "L4", "S1-3"),
            "S2-7b": ("S1-1", "S2-7")}
    for k, keys in refs.items():
        a3 = runargs(LAB[k][1])
        print(f"{NAME[k]}: {os.path.relpath(DIRS[LAB[k][1]], R3)} {LAB[k][1]} vg_out {a3.get('vg_out', '(unset: +1)')} "
              f"W {a3.get('width')} mesh_z '{a3.get('mesh_z')}' at_0/at_W {a3.get('z_spacing_at_0')}/"
              f"{a3.get('z_spacing_at_width')} vd_step {a3['vd_step']} fill_iters {a3.get('fill_iters')} "
              f"dam_gauss_f '{a3['dam_gauss_f']}'")
        for rk in keys:
            lb = (RL[rk] if rk in RL else LAB[rk])[1]
            a2 = runargs(lb)
            diff = {q: (a3.get(q), a2.get(q)) for q in sorted(set(a3) | set(a2))
                    if a3.get(q) != a2.get(q) and q not in ALLOWED and q != "dam_gauss_f"}
            print(f"    vs {rk:5s} {os.path.relpath(DIRS[lb], R3)} {lb}: vg_out {a2.get('vg_out', '(unset: +1)')} "
                  f"dim {a2.get('dim', '2')} vd_step {a2['vd_step']} fill_iters {a2.get('fill_iters')} dam_gauss_f "
                  f"'{a2['dam_gauss_f']}'; other diffs {diff or 'none'}")
    print("\nlogs: job_task, run.json status, RADIV DONE, RETRY-failed lines, GAVE UP lines, oom lines (log found)")
    for k in ("half", "c95", "tile", "tileov", "S1-3x", "S2-7b"):
        print(f"{NAME[k]}: {logcheck(LAB[k][1])}")
    print(f"{'Pm':9s}: {logcheck(RL['Pm'][1])}")
    for k in ("half", "c95", "tile", "tileov", "S1-3x", "S2-7b"):
        v = s[k][:, 0]
        print(f"{NAME[k]} grid: {len(v)} points to {v[-1]} V, uniform 0.025 V: {bool(np.allclose(np.diff(v), 0.025))}")

    def row(name, d, ref=None, vs=(0.25, 0.4, 0.5, 0.75, 1.0)):
        i = d[:, 1]
        dd = np.maximum.accumulate(i) - i
        k = int(np.argmax(dd))
        if dd[k] > 0 and d[int(np.argmax(i[:k + 1])), 0] > 2.0 + 1e-9:   # fall() looks for the floor within 2 V
            fs = f"DD {dd[k]:.3g} at {d[k, 0]:.4g} V, its running peak past 2 V"
        else:
            f = fall(d)
            fs = (f"DD {f['dd']:.4g}, onset {f['onset']:.4g} V, v50 " +
                  (f"{f['v50']:.4f} V" if np.isfinite(f["v50"]) else "not reached") + f", peak {f['peak']:.4g}, "
                  f"floor {f['floor']:.3g} @ {f['vfloor']:.4g} V, depth {f['depth']:.3f} dec") if f else "no fall (DD 0)"
        hn = "; ".join(f"{a:.4g}-{c:.4g} V ({x:.1f})" for a, c, x in hyst(d)) or "none"
        hs = "; ".join(f"{a:.4g}-{c:.4g} V ({x:.1f})" for a, c, x in hyst(subgrid(d))) or "none"
        ids = " / ".join(f"{at(d, v):.4g}" if v <= d[-1, 0] + 1e-9 else "-" for v in vs)
        rr = ("; / N0 " + " / ".join(f"{at(d, v) / at(ref, v):.3f}" if v <= d[-1, 0] + 1e-9 else "-" for v in vs)
              if ref is not None else "")
        print(f"{name}: {fs}; hyst native {hn}, sub-grid {hs}; Id {'/'.join(f'{v:g}' for v in vs)} V {ids}{rr}")

    print("\nVg -2 V, to 1 V (Id_dev, mA/mm; ratios against R N0 at -2 V, same p)")
    for k in ("half", "c95", "tile", "tileov"):
        row(NAME[k] + (f" (rerun 55425473_3, {zpl['tileov']} z planes; touching tile {zpl['tile']})"
                       if k == "tileov" else ""), s[k], n0m)
    for k in ("N0m", "Bm", "Pm"):
        row(f"{k} {RL[k][1]} (to 1 V)", cut[k], n0m)
    row("(B + partner)/2 at -2 V", pcT, n0m)
    print("Vg +1 V counterparts (ratios against R N0 at +1 V)")
    for k in ("half+", "c95+", "tile+"):
        row(NAME[k], s[k], n0p)
    for k in ("Bp",):
        row(f"{k} {RL[k][1]}", bp, n0p)
    print(f"\nf_eff at Vg -2 V against (N0, B) at -2 V, where N0 - B >= {DMIN:.0f} mA/mm")
    for k in ("half", "c95"):
        v, fe2 = feff(s[k], n0m, cut["Bm"])
        print(f"{NAME[k]} (f {F[k]}): from {v[0]:.3f} V; " +
              ", ".join(f"{q} V {np.interp(q, v, fe2):.3f}" for q in (0.3, 0.4, 0.45, 0.5, 0.6, 0.75, 1)))
    print(f"B (R) v50 at -2 / +1 V: {fB['v50']:.4f} / {fall(bp)['v50']:.4f} V; partner (R) v50 at -2 V {fP['v50']:.4f} V;"
          f" ends of the full-width falls (hyst): B -2 V {vBm:.3f}, B +1 V {vBp:.3f}, 0.40 eV strike {vL4:.3f} V")
    print("\nS1-3x (Vg +1 V, to 4 V) against the 0.40 eV references")
    s13 = s["S1-3"]
    a = s["S1-3x"][:len(s13)]
    same = np.allclose(a[:, 0], s13[:, 0]) and np.allclose(a[:, 1], s13[:, 1], rtol=1e-9, atol=0)
    print(f"S1-3x equals S1-3 to {s13[-1, 0]:g} V: {same} (largest |difference| "
          f"{np.max(np.abs(a[:, 1] - s13[:, 1])):.3g} mA/mm)")
    row("S1-3x", x4, r["L4N0"], vs=(0.5, 1, 2, 2.5, 3, 3.5, 4))
    row("0.40 eV strike full width (R)", r["L4"], r["L4N0"], vs=(0.5, 1, 2, 2.5, 3, 3.5, 4))
    print(f"f_eff from {vf[0]:.3f} V: " + ", ".join(f"{q} V {np.interp(q, vf, fe):.3f}"
                                                   for q in (0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4)) +
          f"; range over 2.5-4 V {fe[vf >= 2.5].min():.3f}-{fe[vf >= 2.5].max():.3f}")
    print("\nz profiles at Vg -2 V, Vd 0.75 V: n2DEG at the z = 0 wall / z = W wall, minimum, planes")
    for k, d in [*((f"{NAME[q]} y 0.60", d) for q, d in zp.items()), *((f"{NAME[q]} y 0.55", d) for q, d in z55.items())]:
        m = int(np.argmin(d[:, 1]))   # below ~1e9 cm^-3 only "pinched" is meant, not a value
        print(f"{k}: {d[0, 1]:.3g} / {d[-1, 1]:.3g} cm^-3, min {d[m, 1]:.3g} at z/W {d[m, 0]:.3f}, {len(d)} planes")
    print("\nz mesh at W 0.25 (Vg +1 V, to 2 V): Id over S2-7b (17 planes) - 1")
    for k, d in zr.items():
        j = int(np.argmax(np.abs(d[:, 1])))
        print(f"{NAME[k]} ({planes[k]} planes): {d[:, 1].min():+.3f}% to {d[:, 1].max():+.3f}%, largest {d[j, 1]:+.3f}% "
              f"at {d[j, 0]:.3f} V; within {np.abs(d[d[:, 0] <= 1, 1]).max():.3f}% to 1 V")
    print(f"Post-fall current unconverged in p; depths are upper bounds at one p; S3-tileov's second log stage starts in "
          f"the retried {RETRY_OV[0]:g}-{RETRY_OV[1]:g} V step; S3-tileov ({zpl['tileov']} z planes) against S3-tile "
          f"({zpl['tile']}) mixes overlap with the z mesh; model output only")


if __name__ == "__main__":
    main(*cli(__doc__, 0))
