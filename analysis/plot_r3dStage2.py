"""Stage 2 of the 3D strike sweep (kb/model/3d-strike-sweep.md, "Stage 2 as approved (r3dS2)"): the struck fraction f
of the width (f 0.75 / 0.90 / 0.95, with stage 1's f 0.5), a tiling of the width by two strikes, and the z-mesh check,
in a FANGS 3D slice (rectangles, STRUMPACK, reflecting side walls, so a strike over z 0..fW is a row of stripes of
width 2fW with clean strips of width 2(1-f)W between them), SiN lean c3d mesh, 28 V stress state, Vg +1 V, Vd 0-2 V,
fill_iters 4, Vd step 0.025 V, against FANGS 2D on rectangles (R, init_2d=quad, full-width strikes; R equals the 3D
slice for z-uniform damage). p = Vd_step / fillIters: dv0.025 is p 0.00625, dv0.00625 p 0.0016. Files are
<label>_IdVd.csv (Vd, Id_dev, Id_ext, peak Te; Id_dev used), <label>_zprof_y<y>_Vd<x.xxxxxx>.csv (z_um, n2deg_cm3,
trapfill_x0.008_cm3, Te_K, Ey_Vcm) and run.json (the FANGS argv), found by glob on the label.
  r3dS2a 54968356 (results/fangs_r3d/20261209_r3dS2a): task 0 = S2-c75 (S2-c75_B_W1_dv0.025), B over z 0..0.75 of W 1;
      task 1 = S2-c90 (S2-c90_B_W1_dv0.025), B over 0..0.9; task 2 = S2-c95 (S2-c95_B_W1_dv0.025), B over 0..0.95
      (z_spacing_at_width 0.0125 in this one only); task 3 = S2-tile (S2-tile_B_P_W1_dv0.025), B over 0..0.5 and the
      partner (y 0.485 um, 2.4e18) over 0.5..1; task 5 = S2-7 (S2-7_B_half_W0.25_zhalf_dv0.025), S1-1 with 13 z planes
      (6.9 nm at the strike edge) instead of 9 (15.4 nm), W 0.25.
      S2-tile logged IDVD GAVE UP at Vd 1.3, so its data end at 1.275 V (52 points). S2-c90 logged 3 and S2-c95 1
      recovered RETRY bisections (D 1.2->1.225, 1.2->1.2125, 1.375->1.4; 1.925->1.95); their 81 points are checked.
  r3dS2q 54968358 (results/fangs_r3d/20261209_r3dS2q): the partner full width on R,
      q_conv_map_dv0.025_sin_c3d_y0.485_b2.4e18 (task 0) and q_conv_map_dv0.00625_sin_c3d_y0.485_b2.4e18 (task 1).
  Stage 1: r3dS1b 54639708 (results/fangs_r3d/20261208_r3dS1b) task 1 = S1-2 (S1-2_B_half_W1_dv0.025), f 0.5; r3dS1a
      54639707 (results/fangs_r3d/20261208_r3dS1a) task 0 = S1-1 (S1-1_B_half_W0.25_dv0.025), the 9-plane case.
  R references: r3dPquad 54551704 (results/fangs_r3d/20261207_r3dPquad): N0 pq_dv0.025_f4_N0 (task 7); B
      pq_dv0.025_f4_B (12) and pq_dv0.00625_f4_B (19).
Left out: S1-3x (54968357 task 4, still running on 2026-12-10) and S2-7b (17 z planes, not run yet).
Damage: N0 = band 2e17 (field-scaled stress damage), no strike; B = N0 + strike at y 0.60 um, 3.2e18, sigma 0.03 um;
the partner = N0 + y 0.485 at 2.4e18; erf edges in z, sigma_z 0.03 um. The script prints, from run.json, the arguments
in which each 3D case differs from its references.
Metrics as plot_r3dStage1.py, whose helpers it imports: DD = the largest fall from the running maximum (mA/mm); onset =
the Vd of the running peak before it; v50 = the 50% crossing; floor = the minimum after the peak; depth =
log10(peak / floor), an upper bound; the hyst rule on the native and the 0.1 V grid; f_eff at matched p where Id_N0 -
Id_full >= 20 mA/mm. Parallel columns (H1): f_eff = f and Id = (1 - f) N0 + f B. All 3D cases are at one p.
Panels: (a) Id-Vd of the coverage series with R N0 and B; (b) the same on a log axis with the tile (its data stop at
1.275 V); (c) Id/N0 at 0.75 and 2 V against f with the 1 - f line, the full-width B (off the axis) and the tile;
(d) the tile against B, the partner and (B + partner)/2 on a log axis; (e) n2DEG z profiles at y 0.60 um and Vd 1 V of
the coverage cases and the tile (the tile also at y 0.55, dashed) against z/W, the strike edges marked; (f) the z-mesh
check, Id of S2-7 over S1-1. 3D solid, R references dashed grey, parallel columns dotted. Hatched strip: Vd above B's
full-width fall, where the current after a fall is not converged in p; it is shown only to 2 V. The numbers behind the
figure are printed. Model output only; readings are inference.
usage: python3 analysis/plot_r3dStage2.py [out.png]
    (default figures/rad3d/stage2.png)"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

sys.path.insert(0, "analysis")
from common import GREY_DARK, GREY_PRE, RAD_EDGE, RAD_LABEL, RAD_TICK, SEQ_COLORS, STRIKE_SIN_28, axes_rc, cli  # noqa: E402
from plot_r3dStage1 import (ALLOWED, DIRS, DMIN, G_FULL, G_FULL2, G_N0, G_PC, HATCH, LS_PC, LS_R, PQ, S1A, S1B,  # noqa: E402
                            VMAX, ZCOLS, at, fall, feff, hyst, legend, load, note, on, pc, plot, runargs, style,
                            subgrid)

S2A, S2Q = "results/fangs_r3d/20261209_r3dS2a", "results/fangs_r3d/20261209_r3dS2q"
COVER = {"f50": 0.50, "c75": 0.75, "c90": 0.90, "c95": 0.95}   # case -> struck fraction f
COL = dict(zip(COVER, STRIKE_SIN_28), tile=SEQ_COLORS[3])
NAME = {"f50": "S1-2", "c75": "S2-c75", "c90": "S2-c90", "c95": "S2-c95", "tile": "S2-tile", "S2-7": "S2-7",
        "S1-1": "S1-1"}
LAB = {"f50": (S1B, "S1-2_B_half_W1_dv0.025"), "c75": (S2A, "S2-c75_B_W1_dv0.025"),
       "c90": (S2A, "S2-c90_B_W1_dv0.025"), "c95": (S2A, "S2-c95_B_W1_dv0.025"),
       "tile": (S2A, "S2-tile_B_P_W1_dv0.025"), "S2-7": (S2A, "S2-7_B_half_W0.25_zhalf_dv0.025"),
       "S1-1": (S1A, "S1-1_B_half_W0.25_dv0.025")}
RL = {"N0": (PQ, "pq_dv0.025_f4_N0"), "B": (PQ, "pq_dv0.025_f4_B"), "B_16": (PQ, "pq_dv0.00625_f4_B"),
      "P": (S2Q, "q_conv_map_dv0.025_sin_c3d_y0.485_b2.4e18"),
      "P_16": (S2Q, "q_conv_map_dv0.00625_sin_c3d_y0.485_b2.4e18")}
LS_ZY = (0, (3, 1.6))   # the tile's second z profile
VC = (0.75, 2.0)        # the biases of (c)


def get(d, v):
    """Id_dev at v, or nan past the last point (the tile stops at 1.275 V; at() would hold its last value)."""
    return at(d, v) if v <= d[-1, 0] + 1e-9 else np.nan


def zprof(label, y, vd=1.0):
    """The z profile at cut y (um) and Vd, z in units of the slice width W (from run.json)."""
    w = float(runargs(label)["width"])
    with open(os.path.join(DIRS[label], f"{label}_zprof_y{y:.3f}_Vd{vd:.6f}.csv")) as fh:
        head = [t.strip() for t in fh.readline().split(",")]
        if head != ZCOLS:
            raise SystemExit(f"{label} zprof columns {head}, expected {ZCOLS}")
        d = np.array([[float(t) for t in l.split(",") if t.strip()] for l in fh if l.strip()])
    d[:, 0] /= w
    return d


def strip(ax, v0, v1):
    """A hatched strip along the top of an Id-Vd panel where post-fall currents are unconverged in p."""
    ax.axvspan(v0, v1, 0.965, 1.0, facecolor="white", edgecolor=HATCH, hatch="//////", lw=0, zorder=1)


def tag(ax, x, y, text, ha="center", va="center", size=7.6, **kw):
    ax.text(x, y, text, fontsize=size, ha=ha, va=va, color=RAD_LABEL, zorder=9, **kw)


def main(out="figures/rad3d/stage2.png"):
    plt.rcParams.update(axes_rc(9, RAD_LABEL, RAD_EDGE, RAD_TICK,
                                {"font.family": "DejaVu Sans", "hatch.linewidth": 0.7}))
    s = {k: load(*v) for k, v in LAB.items()}
    r = {k: load(*v) for k, v in RL.items()}
    n0, b = r["N0"], r["B"]
    pcf = {k: pc(n0, b, f) for k, f in COVER.items()}
    pcT = pc(b, r["P"])
    fl = {k: fall(s[k]) for k in s}
    vB = hyst(b)[0][1]            # the end of B's full-width fall
    zp = {k: zprof(LAB[k][1], 0.60) for k in ("c75", "c90", "c95", "tile")}
    zt55 = zprof(LAB["tile"][1], 0.55)
    vend = s["tile"][-1, 0]

    fig, axs = plt.subplots(2, 3, figsize=(16, 9.5))

    # (a) the coverage series, linear
    ax = axs[0, 0]
    strip(ax, vB, VMAX)
    plot(ax, n0, G_N0, LS_R, 2.4, z=2)
    plot(ax, b, G_FULL, LS_R, 1.7, z=2)
    for k in COVER:
        plot(ax, s[k], COL[k], z=4)
    ax.set_ylim(0, 640)
    style(ax, "(a) B over a fraction f of the width (W 1 um, p 0.00625)")
    for k, f in COVER.items():
        tag(ax, 1.97, at(s[k], 1.97) + 7, f"f {f:g}", ha="right", va="bottom")
    tag(ax, 1.97, at(n0, 1.97) - 22, "N0", ha="right", va="top")
    legend(ax, [(G_N0, 2.4, LS_R, "f 0 (R, N0: no strike)")] +
           [(COL[k], 2.0, "-", f"f {f:.2f}:  " + (f"DD {fl[k]['dd']:.0f} from {fl[k]['onset']:.3f} V" if fl[k]
                                                  else "no fall")) for k, f in COVER.items()] +
           [(G_FULL, 1.7, LS_R, f"f 1 (R, B full width):  DD {fall(b)['dd']:.0f} from {fall(b)['onset']:.3f} V")],
           loc="upper left", bbox_to_anchor=(0.0, 0.955))

    # (b) the same on a log axis, with the tile
    ax = axs[0, 1]
    strip(ax, vB, VMAX)
    plot(ax, n0, G_N0, LS_R, 2.4, z=2)
    plot(ax, b, G_FULL, LS_R, 1.7, z=2)
    for k in (*COVER, "tile"):
        plot(ax, s[k], COL[k], z=5 if k == "tile" else 4)
    ax.plot([vend], [s["tile"][-1, 1]], marker="x", ms=7, mew=2, color=COL["tile"], zorder=6)
    ax.set_yscale("log", nonpositive="mask")
    ax.set_ylim(1e-4, 2e3)
    style(ax, "(b) the same on a log axis, with the tile")
    tag(ax, vend + 0.04, s["tile"][-1, 1], f"tile: data stop at {vend:.3f} V\n(solver gave up)", ha="left", va="top")
    for k in ("c90", "c95"):
        tag(ax, 1.97, at(s[k], 1.97) * 0.78, f"f {COVER[k]:g}", ha="right", va="top")
    tag(ax, 1.97, at(b, 1.9) * 0.45, "f 1 (B, R)", ha="right", va="top")

    # (c) Id/N0 against f
    ax = axs[0, 2]
    fx = np.linspace(0, 0.995, 400)
    ax.plot(fx, 1 - fx, color=G_PC, ls=LS_PC, lw=1.7, zorder=2)
    fs = np.array([0.0, *COVER.values()])
    for v, mk, c, w in ((VC[0], "s", GREY_DARK, 1.2), (VC[1], "o", RAD_LABEL, 1.8)):
        q = [1.0] + [at(s[k], v) / at(n0, v) for k in COVER]
        ax.plot(fs, q, color=c, lw=w, zorder=3)
        ax.plot(fs[:1], q[:1], marker=mk, ms=6.5, color=G_N0, ls="", zorder=4, clip_on=False)
        for k, x, y in zip(COVER, fs[1:], q[1:]):
            ax.plot([x], [y], marker=mk, ms=7, mfc=COL[k], mec="white", mew=0.8, ls="", zorder=5)
    ax.plot([1.0], [at(s["tile"], VC[0]) / at(n0, VC[0])], marker="D", ms=6.5, mfc=COL["tile"], mec="white", mew=0.8,
            ls="", zorder=5, clip_on=False)
    ax.plot([1.0], [0.0125], marker="v", ms=8, color=G_FULL, ls="", zorder=5, clip_on=False)
    ax.set_yscale("log")
    ax.set_ylim(0.01, 1.4)
    style(ax, "(c) current left at fraction f, against no strike", ylabel="Id / N0 (R, same p)",
          xlabel="struck fraction f of the width", xlim=(0, 1.0))
    ax.set_xticks([0, 0.25, 0.5, 0.75, 0.9, 1.0])
    ax.set_yticks([0.01, 0.1, 1], ["0.01", "0.1", "1"])
    tag(ax, 0.965, 0.0128, "B full width (R): off the axis, < 1e-5", ha="right")
    tag(ax, 0.965, at(s["tile"], VC[0]) / at(n0, VC[0]), "the tile, 0.75 V", ha="right")
    tag(ax, 0.03, 0.50, "dotted: 1 - f, parallel columns (H1)", ha="left", va="top")
    h = [Line2D([], [], color=GREY_DARK, lw=1.2, marker="s", ms=6, mfc=COL["c75"], mec="white"),
         Line2D([], [], color=RAD_LABEL, lw=1.8, marker="o", ms=6, mfc=COL["c75"], mec="white")]
    ax.legend(h, [f"Vd {v:g} V" for v in VC], loc="lower left", fontsize=7.6, frameon=False, labelcolor=RAD_LABEL,
              bbox_to_anchor=(0.02, 0.12))

    # (d) the tile against B, the partner and their mean
    ax = axs[1, 0]
    strip(ax, vB, 1.3)
    for k in ("B_16", "P_16"):
        plot(ax, r[k], GREY_PRE, LS_R, 1.0, z=2)
    plot(ax, b, G_FULL, LS_R, 1.7, z=3)
    plot(ax, r["P"], G_FULL2, (0, (6, 1.6, 1.2, 1.6)), 1.7, z=3)
    plot(ax, pcT, G_PC, LS_PC, 1.7, z=3)
    plot(ax, s["tile"], COL["tile"], lw=2.2, z=5)
    ax.plot([vend], [s["tile"][-1, 1]], marker="x", ms=7, mew=2, color=COL["tile"], zorder=6)
    ax.set_yscale("log", nonpositive="mask")
    ax.set_ylim(1e-4, 2e3)
    style(ax, "(d) the tile: B on one half, the partner on the other", xlim=(0, 1.3))
    f = fl["tile"]
    tag(ax, 0.68, 14, f"onset {f['onset']:.3f} V, v50 {f['v50']:.3f} V, DD {f['dd']:.0f}\n"
        f"still {s['tile'][-1, 1]:.1f} mA/mm at {vend:.3f} V", ha="left", va="bottom")
    legend(ax, [(COL["tile"], 2.2, "-", "tile (data stop at 1.275 V)"),
                (G_FULL, 1.7, LS_R, "B full width (R)"),
                (G_FULL2, 1.7, (0, (6, 1.6, 1.2, 1.6)), "partner full width (R)"),
                (GREY_PRE, 1.0, LS_R, "B, partner at p 0.0016 (R)"),
                (G_PC, 1.7, LS_PC, "(B + partner)/2: parallel columns")],
           loc="upper right", bbox_to_anchor=(1.0, 0.585))

    # (e) n2DEG z profiles at y 0.60
    ax = axs[1, 1]
    edge = {"tile": 0.5, "c75": 0.75, "c90": 0.90, "c95": 0.95}
    for k, x in edge.items():
        ax.axvline(x, color=COL[k], lw=1.0, ls=(0, (3, 2)), zorder=1)
    for x, t, ha in ((0.49, "strike edge: tile", "right"), (0.74, "f 0.75", "right"), (0.893, "0.9", "right"),
                     (0.957, "0.95", "left")):
        tag(ax, x, 0.985, t, ha=ha, va="top", size=7.0, transform=ax.get_xaxis_transform())
    plot(ax, zt55, COL["tile"], ls=LS_ZY, lw=1.3, z=3, x=0, y=1)
    for k, d in zp.items():
        plot(ax, d, COL[k], lw=2.0, z=4, x=0, y=1, marker="o", ms=2.8)
    ax.set_yscale("log")
    ax.set_ylim(1e9, 1e22)
    style(ax, "(e) n2DEG across the width at y 0.60 um, Vd 1 V", ylabel="n2DEG (cm^-3)",
          xlabel="z / W (0 and 1: reflecting side walls)", xlim=(0, 1))
    legend(ax, [(COL[k], 2.0, "-", f"f {COVER[k]:g}") for k in ("c75", "c90", "c95")] +
           [(COL["tile"], 2.0, "-", "tile, y 0.60 (B's centre)"), (COL["tile"], 1.3, LS_ZY, "tile, y 0.55")],
           loc="lower left", bbox_to_anchor=(0.0, 0.02))
    low = zp["tile"][zp["tile"][:, 1] < 1e9, 0]
    tag(ax, 0.515, 2.5e9, f"tile below the axis\nnear z/W {low[0]:.2f}-{low[-1]:.2f}", ha="left", size=7.0)

    # (f) the z-mesh check
    ax = axs[1, 2]
    a7, a1 = s["S2-7"], s["S1-1"]
    if len(a7) != len(a1) or not np.allclose(a7[:, 0], a1[:, 0]):
        raise SystemExit("S2-7 and S1-1 are not on the same Vd grid")
    rat = np.column_stack([a7[1:, 0], 100 * (a7[1:, 1] / a1[1:, 1] - 1)])
    ax.axhline(0, color=RAD_EDGE, lw=1.0, zorder=1)
    plot(ax, rat, RAD_LABEL, z=4)
    ax.set_ylim(-1, 1)
    style(ax, "(f) z mesh: S2-7 (13 planes) against S1-1 (9), f 0.5, W 0.25", ylabel="Id difference, S2-7 - S1-1 (%)")
    j = int(np.argmax(np.abs(rat[:, 1])))
    ax.plot(*rat[j], marker="o", ms=6, color=RAD_LABEL, zorder=5)
    tag(ax, rat[j, 0], rat[j, 1] - 0.06, f"largest: {rat[j, 1]:.2f}% at {rat[j, 0]:.3f} V", va="top")

    fig.suptitle("3D strike sweep stage 2: struck fraction, tiling and z mesh in a FANGS 3D slice (rectangles, SiN, "
                 "28 V stress, Vg +1 V, Vd 0-2 V; jobs 54968356 / 54968358)", fontsize=11.5, x=0.01, y=0.995,
                 ha="left", va="top", color=RAD_LABEL)
    handles = [Line2D([], [], color=RAD_LABEL, lw=2.0), Line2D([], [], color=GREY_DARK, ls=LS_R, lw=1.8),
               Line2D([], [], color=G_PC, ls=LS_PC, lw=1.8),
               plt.Rectangle((0, 0), 1, 1, fc="white", ec=HATCH, hatch="//////", lw=0)]
    names = ["3D slice", "R: FANGS 2D rectangles, full width (= 3D slice when z-uniform)",
             "parallel columns from R curves (H1)", f"past B's full-width fall ({vB:.2f} V): current after a fall "
             "is unconverged in p"]
    fig.legend(handles, names, loc="upper left", bbox_to_anchor=(0.005, 0.968), ncol=4, frameon=False, fontsize=8.3,
               handlelength=2.8, columnspacing=1.6, labelcolor=RAD_LABEL)
    fig.text(0.01, 0.938, "DD: largest fall (mA/mm); partner: strike at y 0.485 um, 2.4e18; p = Vd step / 4 fill passes; "
             "model output only. Left out: S1-3x (still running) and S2-7b (17 z planes, not run).", fontsize=8.0,
             ha="left", va="top", color=RAD_LABEL)
    fig.tight_layout(rect=(0, 0, 1, 0.925), w_pad=2.0)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")

    # ---- the numbers behind the figure
    print("\nprovenance (run.json): each 3D case against its references; keys that differ outside the 3D geometry")
    for k, keys in {**{c: ("N0", "B") for c in COVER}, "tile": ("B", "P"), "S2-7": ("S1-1",)}.items():
        a3 = runargs(LAB[k][1])
        print(f"{NAME[k]}: {os.path.relpath(DIRS[LAB[k][1]], 'results/fangs_r3d')} {LAB[k][1]} dim {a3.get('dim')} W "
              f"{a3.get('width')} mesh_z '{a3.get('mesh_z')}' at_0/at_W {a3.get('z_spacing_at_0')}/"
              f"{a3.get('z_spacing_at_width')} vd_step {a3['vd_step']} fill_iters {a3.get('fill_iters')} zprof_y "
              f"'{a3.get('zprof_y')}' dam_gauss_f '{a3['dam_gauss_f']}'")
        for rk in keys:
            lb = (RL[rk] if rk in RL else LAB[rk])[1]
            a2 = runargs(lb)
            diff = {q: (a3.get(q), a2.get(q)) for q in sorted(set(a3) | set(a2))
                    if a3.get(q) != a2.get(q) and q not in ALLOWED and q != "dam_gauss_f"}
            print(f"    vs {rk:4s} {os.path.relpath(DIRS[lb], 'results/fangs_r3d')} {lb}: dim {a2.get('dim', '2')} "
                  f"init_2d {a2.get('init_2d')} vd_step {a2['vd_step']} fill_iters {a2.get('fill_iters')} dam_gauss_f "
                  f"'{a2['dam_gauss_f']}'; other diffs {diff or 'none'}")
    for k in s:
        v = s[k][:, 0]
        print(f"{NAME[k]} grid: {len(v)} points to {v[-1]} V, uniform 0.025 V: {bool(np.allclose(np.diff(v), 0.025))}")

    def row(name, d, ref=None):
        f = fall(d)
        fs = (f"DD {f['dd']:.4g}, onset {f['onset']:.4g} V, v50 " +
              (f"{f['v50']:.4f} V" if np.isfinite(f["v50"]) else "not reached") + f", peak {f['peak']:.4g}, floor "
              f"{f['floor']:.3g} @ {f['vfloor']:.4g} V, depth {f['depth']:.3f} dec") if f else "no fall (DD 0)"
        hn = "; ".join(f"{a:.4g}-{c:.4g} V ({x:.1f})" for a, c, x in hyst(d)) or "none"
        hs = "; ".join(f"{a:.4g}-{c:.4g} V ({x:.1f})" for a, c, x in hyst(subgrid(d))) or "none"
        vs = (0.25, 0.5, 0.75, 1, 1.275, 2)
        ids = " / ".join(f"{get(d, v):.4g}" for v in vs)
        rr = ("; / N0 " + " / ".join(f"{get(d, v) / at(ref, v):.3f}" for v in vs)) if ref is not None else ""
        print(f"{name}: {fs}; hyst native {hn}, sub-grid {hs}; Id 0.25/0.5/0.75/1/1.275/2 V {ids}{rr}")

    print("\n3D cases (Id_dev, mA/mm; ratios against R N0 at the same p)")
    for k in s:
        row(NAME[k], s[k], n0)
    print("R references and parallel columns")
    for k in r:
        row(f"{k} {RL[k][1]}", r[k])
    for k, f in COVER.items():
        row(f"{1 - f:.2f} N0 + {f:.2f} B", pcf[k], n0)
    row("(B + partner)/2", pcT, n0)
    print(f"\nf_eff against (N0, B), where N0 - B >= {DMIN:.0f} mA/mm; and Id over the parallel columns")
    for k, f in COVER.items():
        v, fe = feff(s[k], n0, b)
        print(f"{NAME[k]} (f {f}): from {v[0]:.3f} V; " +
              ", ".join(f"{q} V {np.interp(q, v, fe):.3f}" for q in (0.2, 0.35, 0.45, 0.5, 0.75, 1, 1.5, 2)) +
              "; Id/PC at 0.5 / 0.75 / 1 / 2 V " + " / ".join(f"{at(s[k], q) / at(pcf[k], q):.2f}"
                                                              for q in (0.5, 0.75, 1, 2)))
    print(f"B (R) / N0 at {VC[0]} / {VC[1]} V: " + " / ".join(f"{at(b, v) / at(n0, v):.2g}" for v in VC))
    print("\nz profiles at Vd 1 V: n2DEG at the z = 0 wall / z = W wall, minimum, planes")
    for k, d in [*((f"{NAME[q]} y 0.60", d) for q, d in zp.items()), ("S2-tile y 0.55", zt55)]:
        m = int(np.argmin(d[:, 1]))   # below ~1e9 cm^-3 only "pinched" is meant, not a value
        print(f"{k}: {d[0, 1]:.3g} / {d[-1, 1]:.3g} cm^-3, min {d[m, 1]:.3g} at z/W {d[m, 0]:.3f} (Te {d[m, 3]:.0f} K), "
              f"{len(d)} planes")
    print(f"\nz mesh: S2-7 - S1-1 {rat[:, 1].min():+.3f}% to {rat[:, 1].max():+.3f}%, largest {rat[j, 1]:+.3f}% at "
          f"{rat[j, 0]:.3f} V; within {np.abs(rat[rat[:, 0] <= 1, 1]).max():.3f}% to 1 V")
    print("Post-fall current quoted only to 2 V and unconverged; depths are upper bounds at one p; model output only")


if __name__ == "__main__":
    main(*cli(__doc__, 0))
