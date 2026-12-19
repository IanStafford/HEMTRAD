"""SISPAD 2027 paper, figure F5 (2026-12-15): verification of the quasi-static sweep protocol. Model output only.

usage: python3 analysis/paper_F5.py [outdir]
    (default ~/HEMT-paper-draft/sispad2027/figs; writes paper_F5.pdf and a 600 dpi paper_F5.png there)

What it draws (IEEE double column, WIDE x 3.75 in). Every curve is the SiN deck with the 28 V stress state and
field-scaled damage, at Vgs +1 V. Panels (a)-(e) are on the lean c3d mesh, with the curves cut at Vd 4 V; panel (f) is
on the library (10 nm at the strikes), fs5 (5 nm) and fs2p5 (2.5 nm) meshes, with the curves to Vd 12 V (not cut).
p = Vd_step / fillIters (4 passes), shown in mV per pass. T = triangles (FLOOXS 2D; solid lines, filled markers);
R = rectangles (2D, the second implementation, init_2d=quad, equal to the 3D slice; dashed lines, open markers).
Cases (kb/results/p-convergence.md): B = band 2e17 + strike at y 0.60 um, 3.2e18; 0.40 eV strike = band 3e17, trap
0.40 eV, one strike at y 0.55 um, 8e17; band 6e17 = stress damage only; N1 = band 2e17 + strike at y 0.55 um, 8e17;
N2 = band 2e17 + strikes at y 0.50 and 0.60 um, 8e17.
  (a) drawdown DD (largest fall from the running maximum, mA/mm) of the two collapses (B, 0.40 eV) against p;
  (b) their onset (Vd of the running peak before the drawdown point) against p;
  (c) their depth log10(peak / floor) against p; at the finest p a depth is an upper bound (it falls monotonically
      with p), marked by a down-triangle placed a few points right of each finest-p marker, and the B T-R bracket;
  (d) Id-Vd of the stress-only band 6e17 at p 25 mV (0.1 V x 4 passes, the fixed-pass protocol) and at p 0.78 mV;
  (e) DD of the drops that shrink with p (band 6e17, N1, N2; log axis), with the equal-p check: x = 0.1 V steps with
      16 passes (p 6.25 mV, T) for N1 and N2, drawn beside p 6.25 mV where the R lines leave a gap (N2 at p x 0.74,
      N1 at p x 1.25), with a white halo, and joined by a thin line to the 0.025 V x 4 T point at the same p;
  (f) mesh check at the fixed-pass protocol (p 25 mV, T only, Vgs +1 V): first-drop size (8 mA/mm hyst rule) on the
      library, fs5 and fs2p5 meshes for N1, N2 and the 0.40 eV strike, and the later drops of N1 (sum of the falling
      0.1 V steps from 2 V to the end of the curve at 12 V). N1 (both series) and the 0.40 eV strike are dodged by
      x 1/1.06 and x 1.06 on the log spacing axis so their markers do not hide each other; N2 sits at the true spacing.
      The 28 V peak GaN field and the placed strike peak per mesh are read from the run summaries and printed. The
      two-path state check (cmpState) is text only. The lean-mesh first drops at p 25 mV (T) are printed for the link
      between (e) and (f).
Runs read (readers imported from plot_pConv, plot_convChk and plot_fxFsMesh):
  T: costLeanLoad 54341307 (results/20261205_costLeanLoad), r3dG1 54379369 (results/20261205_r3dG1), vdStep 54545785
     (results/20261207_vdStep), pConv 54551690 (results/20261207_pConv), convBatch 54566907 tasks 0-4
     (results/20261207_convBatch);
  R: r3dPquad 54551704 (results/fangs_r3d/20261207_r3dPquad), r3dBatchQ 54567288 tasks 0-4
     (results/fangs_r3d/20261207_r3dBatchQ);
  mesh: fxFieldStrike1 52761027 (results/20261125_fxFieldStrike1, library mesh), fxFsMeshLoad 54018786
     (results/20261203_fxFsMeshLoad, fs5 and fs2p5).
Prints every plotted value (and the Id-Vd points of (d) at 1, 2 and 4 V).
"""
import glob
import os
import re
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import plot_convChk as cc  # noqa: E402
import plot_fxFsMesh as fm  # noqa: E402
import plot_pConv as pc  # noqa: E402
from common import cli, drop_episodes  # noqa: E402
from paperstyle import COL, WIDE, HFO2, SIN, DECK, REF, INK, INK2, MUTED, GRID, LS_T, LS_R, OUT, letter, grid, save  # noqa: E402,F401

import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import NullLocator  # noqa: E402
from matplotlib.transforms import offset_copy  # noqa: E402

P_ALL = pc.P_ALL
PMV = {0.025: "25", 0.0125: "12.5", 0.00625: "6.25", 0.003125: "3.1", 0.0015625: "1.6", 0.00078125: "0.78"}
SIN_LIGHT = "#E3A283"           # SiN orange tinted toward white: the coarse protocol in (d), N1's later drops in (f)
MK = {"band": "o", "N1": "^", "N2": "v", "lev": "D", "B": "s"}
MS = {"o": 3.4, "^": 3.8, "v": 3.8, "D": 3.0, "s": 3.2}
NAME = {"band": "band 6e17", "N1": "N1", "N2": "N2", "lev": "0.40 eV strike", "B": "B"}
KEYS = ("band", "N1", "N2", "lev", "B")          # order of plot_pConv.CASES and plot_pConv.TQ[:5]
LW = 1.1


def series():
    """{(case, el): [(p, curve, fall dict)]} for T (plot_pConv.CASES) and R (plot_pConv.TQ: r3dPquad, r3dBatchQ)."""
    out = {}
    for key, (_, runs) in zip(KEYS, pc.CASES):
        for p, run, lab in runs:
            d = pc.load(run, lab)
            if d is None:
                print(f"missing T {key} p {p}: {run} {lab}")
                continue
            out.setdefault((key, "T"), []).append((p, d, cc.fall(d)))
    for key, (_, qk, _) in zip(KEYS, pc.TQ[:5]):
        for p in pc.P3:
            src = (pc.QB, f"q_conv_lim_dv0.003125_sin_c3d_{pc.LIMK[qk]}") if p == 0.00078125 else \
                (pc.QUAD, f"pq_dv{pc.DV[p]}_f4_{qk}")
            d = pc.load(*src)
            if d is None:
                print(f"missing R {key} p {p}: {src}")
                continue
            out.setdefault((key, "R"), []).append((p, d, cc.fall(d)))
    for k in out:
        out[k].sort(key=lambda t: -t[0])
    return out


def equal_p():
    """N1, N2 with 0.1 V steps x 16 passes (p 0.00625, pConv 12-13) and 0.05 V x 2 passes (p 0.025, vdStep 10-11)."""
    out = {}
    for key, k in (("N1", 1), ("N2", 2)):
        d = pc.load(*pc.EQUAL_P[k])
        out[(key, 16)] = (0.00625, cc.fall(d))
        d2 = pc.load(pc.VDS, f"vdstep_dv05_fill2_sin_c3d_d2e17_b8e17_{key}")
        out[(key, 2)] = (0.025, cc.fall(d2))
    return out


def late_loss(d, v0=2.0):
    """Sum of the falling steps that start at or above v0 (on the 0.1 V points of the run)."""
    v, i = d[:, 0], d[:, 1]
    k = v[:-1] >= v0 - 1e-9
    return float(np.sum(np.clip(i[:-1] - i[1:], 0, None)[k]))


def cut(path, name, x):
    """(y, value) of one print1d cut in a <label>_cuts.txt ('# <name> along y at x = <x>')."""
    rows, on = [], False
    for line in open(path):
        if line.startswith("#"):
            on = re.match(rf"# {name} along y at x = (\S+)", line) is not None and \
                abs(float(line.split("=")[-1]) - x) < 1e-9
            continue
        if on:
            f = line.strip("{} \n").split()
            if len(f) >= 2:
                try:
                    rows.append((float(f[0]), float(f[1])))
                except ValueError:
                    pass
    a = np.array(rows)
    _, idx = np.unique(a[:, 0], return_index=True)
    return a[idx, 0], a[idx, 1]


def summary_vals(path):
    txt = open(path).read()
    e = re.search(r"peakElat\(GaN\)=(\S+)", txt)
    s = re.search(r"gaussF damage times .*?: peak (\S+)", txt)
    return float(e.group(1)) if e else None, float(s.group(1)) if s else None


MESHES = (("library", 10.0), ("fs5", 5.0), ("fs2p5", 2.5))
MESH_CASES = (("N1", "d2e17_b8e17_N1", "fx_fs1_sin_d2e17_b8e17_N1"), ("N2", "d2e17_b8e17_N2", "fx_fs1_sin_d2e17_b8e17_N2"),
              ("lev", "d3e17_b8e17_lev0.4_N1", "fx_fs1_sin_d3e17_b8e17_lev0.4_N1"))


def mesh():
    """{case: [(h nm, first drop, onset V, late loss)]} and the per-mesh 28 V field, strike peak and integrated TrapN."""
    res, state = {}, []
    for key, case, liblab in MESH_CASES:
        for (mname, h) in MESHES:
            run, lab = (fm.LIB, liblab) if mname == "library" else (fm.LOAD, f"fx_fsm_sin_{mname}_{case}")
            d = fm.find(run, lab)
            if d is None:
                print(f"missing mesh {key} {mname}: {run} {lab}")
                continue
            eps = drop_episodes(d[:, 0], d[:, 1], 8.0, "hyst")
            a, b = eps[0]
            res.setdefault(key, []).append((h, d[a, 1] - d[b, 1], d[a, 0], d[b, 0], late_loss(d), len(eps),
                                            d[-1, 0]))
            if key == "N1":
                g = glob.glob(f"{run}/task_*/{lab}_summary.txt")[0]
                e, s = summary_vals(g)
                y, n = cut(g.replace("_summary.txt", "_cuts.txt"), "TrapN", 0.016)
                m = (y >= 0.30) & (y <= 1.00)
                state.append((mname, e, s, float(np.trapezoid(n[m], y[m]))))
    return res, state


def pax(ax):
    """Log p axis, coarse (25 mV) on the left, fine (0.78 mV) on the right."""
    ax.set_xscale("log")
    ax.set_xlim(0.033, 0.00058)
    ax.set_xticks(P_ALL)
    ax.set_xticklabels([PMV[p] for p in P_ALL])
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xlabel("p, Vd added per fill pass (mV)")


def draw(ax, pts, key, el, col=SIN, y="dd", lw=LW, z=3):
    x = [p for p, _, f in pts if f is not None]
    v = [f[y] for _, _, f in pts if f is not None]
    ax.plot(x, v, ls=LS_T if el == "T" else LS_R, color=col, lw=lw, zorder=z)
    ax.plot(x, v, MK[key], ms=MS[MK[key]], color=col, mfc=col if el == "T" else "white", mec=col, mew=0.9,
            zorder=z + 1, ls="none")
    return x, v


def main(out=OUT, rows=1):
    """rows 1 (Ian, 2026-12-19): one row of the drawdown, depth, shrinking-drop and mesh panels, lettered (a)-(d);
    rows 2: the earlier 2 x 3 layout with the onset (b) and band Id-Vd (d) panels."""
    rows = int(rows)
    out = os.path.abspath(os.path.expanduser(out))
    os.chdir(ROOT)
    S, EQ = series(), equal_p()
    M, ST = mesh()

    if rows == 2:
        fig = plt.figure(figsize=(WIDE, 3.75))
        gs = fig.add_gridspec(2, 3, left=0.075, right=0.985, top=0.885, bottom=0.105, wspace=0.42, hspace=0.62)
        axa, axb, axc = (fig.add_subplot(gs[0, k]) for k in range(3))
        axd, axe, axf = (fig.add_subplot(gs[1, k]) for k in range(3))
    else:
        fig = plt.figure(figsize=(WIDE, 2.3))
        gs = fig.add_gridspec(1, 4, left=0.06, right=0.985, top=0.80, bottom=0.18, wspace=0.45)
        axa, axc, axe, axf = (fig.add_subplot(gs[0, k]) for k in range(4))
        axb = axd = None

    # (a) fall size of the two collapses
    for key in ("B", "lev"):
        for el in ("T", "R"):
            draw(axa, S[(key, el)], key, el)
    pax(axa)
    axa.set_ylim(78, 111)
    axa.set_ylabel("drawdown DD (mA/mm)")
    axa.text(0.0105, 84.0, "B", color=INK, fontsize=7.5, ha="center", va="top")
    axa.text(0.0290, 107.0, "0.40 eV strike", color=INK, fontsize=7.5, ha="left", va="bottom")
    ft, fr = S[("B", "T")][-1][2]["dd"], S[("B", "R")][-1][2]["dd"]
    axa.text(0.00072, 96.6, f"{ft:.1f} / {fr:.1f}\n(T / R)", color=INK2, fontsize=6.5, ha="right", va="center",
             linespacing=0.95)

    if axb is not None:
        # (b) onset of the two collapses
        for key in ("B", "lev"):
            for el in ("T", "R"):
                draw(axb, S[(key, el)], key, el, y="onset")
        pax(axb)
        axb.set_ylim(0.355, 0.47)
        axb.set_ylabel("onset Vd (V)")
        axb.text(0.0105, 0.4605, "0.40 eV strike", color=INK, fontsize=7.5, ha="center", va="bottom")
        axb.text(0.0105, 0.362, "B", color=INK, fontsize=7.5, ha="center", va="bottom")

    # (c) depth of the two collapses, upper bounds at the finest p
    ub = offset_copy(axc.transData, fig=fig, x=4.6, y=0, units="points")   # bound marker: 4.6 pt right of its point
    for key in ("B", "lev"):
        for el in ("T", "R"):
            x, v = draw(axc, S[(key, el)], key, el, y="depth")
            axc.plot([x[-1]], [v[-1]], "v", ms=3.0, color=INK2, mec="none", transform=ub, clip_on=False, zorder=6)
    pax(axc)
    axc.set_ylim(0, 7.6)
    axc.set_ylabel("depth (decades)")
    bt, br = S[("B", "T")][-1][2]["depth"], S[("B", "R")][-1][2]["depth"]
    axc.text(0.0105, 6.55, "B", color=INK, fontsize=7.5, ha="center", va="bottom")
    axc.text(0.0105, 0.62, "0.40 eV strike", color=INK, fontsize=7.5, ha="center", va="center")
    axc.text(0.00086, br + 0.6, f"≤ {br:.2f} (R)", color=INK2, fontsize=6.5, ha="right", va="bottom")
    axc.text(0.00092, bt - 0.5, f"≤ {bt:.2f} (T)", color=INK2, fontsize=6.5, ha="right", va="center")
    axc.legend([Line2D([], [], ls="none", marker="v", ms=3.0, color=INK2, mec="none")], ["upper bound"],
               loc="upper right", borderaxespad=0.1, handletextpad=0.2, handlelength=0.8, fontsize=6.5,
               labelcolor=INK2)

    band = {(el, p): (d, f) for el in ("T", "R") for p, d, f in S[("band", el)]}
    if axd is not None:
        # (d) the stress-only band at the fixed-pass protocol and at the finest p
        for el in ("T", "R"):
            for p, col, lw in ((0.025, SIN_LIGHT, 1.2), (0.00078125, SIN, 1.1)):
                d, _ = band[(el, p)]
                axd.plot(d[:, 0], d[:, 1], ls=LS_T if el == "T" else LS_R, color=col, lw=lw, zorder=3 if p < 0.01 else 2)
        d, f = band[("T", 0.025)]
        k = int(np.argmin(np.abs(d[:, 0] - (f["onset"] + 0.2))))
        axd.annotate("", xy=(f["vfloor"], f["floor"]), xytext=(f["vfloor"], f["peak"]),
                     arrowprops=dict(arrowstyle="<|-|>", color=INK2, lw=0.7, mutation_scale=5, shrinkA=0, shrinkB=0))
        axd.text(f["vfloor"] + 0.08, (f["peak"] + f["floor"]) / 2, f"DD {f['dd']:.0f} (T)", color=INK2, fontsize=6.5,
                 ha="left", va="center")
        axd.text(2.45, 205, "p 25 mV\n(fixed-pass)", color=INK2, fontsize=7, ha="left", va="top", linespacing=1.0)
        axd.text(2.45, 428, "p 0.78 mV", color=INK, fontsize=7, ha="left", va="bottom")
        axd.set_xlim(0, 4)
        axd.set_ylim(0, 480)
        axd.set_xlabel("Vd (V)")
        axd.set_ylabel("Id at Vgs +1 V (mA/mm)")
        axd.text(0.10, 0.04, "band 6e17 (stress only)", transform=axd.transAxes, color=INK, fontsize=7, ha="left",
                 va="bottom")

    # (e) drops that shrink with p; equal-p check (crosses just right of p 6.25 mV, joined to the T point at that p)
    XSH = {"N2": 0.74, "N1": 1.25}   # where the R lines leave a gap: N2 on the fine side, N1 on the coarse side
    halo = [pe.withStroke(linewidth=2.6, foreground="white")]
    for key in ("N2", "N1", "band"):
        for el in ("T", "R"):
            draw(axe, S[(key, el)], key, el)
    for key in ("N1", "N2"):
        p16, f16 = EQ[(key, 16)]
        f4 = next(f for p, _, f in S[(key, "T")] if abs(p - p16) < 1e-9)
        axe.plot([p16, p16 * XSH[key]], [f4["dd"], f16["dd"]], color=SIN, lw=0.6, zorder=6, solid_capstyle="butt")
        axe.plot([p16 * XSH[key]], [f16["dd"]], "x", ms=4.2, mew=1.1, color=SIN, zorder=7, path_effects=halo)
    pax(axe)
    axe.set_yscale("log")
    axe.set_ylim(0.8, 700)
    axe.set_ylabel("drawdown DD (mA/mm)")
    hs = [Line2D([], [], ls="none", marker=MK[k], ms=MS[MK[k]], color=SIN) for k in ("N2", "N1", "band")]
    hs.append(Line2D([], [], ls="none", marker="x", ms=4.2, mew=1.1, color=SIN))
    axe.legend(hs, ["N2", "N1", "band 6e17", "0.1 V × 16\n(T, same p)"], loc="lower left",
               handletextpad=0.3, borderaxespad=0.2, labelspacing=0.25, fontsize=6.5, handlelength=1.0)

    # (f) mesh check at the fixed-pass protocol; N1 and the 0.40 eV strike dodged in x (DODGE) so they stay visible
    DODGE = {"N2": 1.0, "lev": 1.06, "N1": 1 / 1.06}
    for key in ("N2", "N1", "lev"):
        h = [r[0] * DODGE[key] for r in M[key]]
        axf.plot(h, [r[1] for r in M[key]], ls=LS_T, color=SIN, lw=LW, zorder=3)
        axf.plot(h, [r[1] for r in M[key]], MK[key], ms=MS[MK[key]], color=SIN, ls="none", zorder=4)
    h = [r[0] * DODGE["N1"] for r in M["N1"]]
    axf.plot(h, [r[4] for r in M["N1"]], ls=LS_T, color=SIN_LIGHT, lw=LW, zorder=2)
    axf.plot(h, [r[4] for r in M["N1"]], MK["N1"], ms=MS["^"], color=SIN_LIGHT, ls="none", zorder=2)
    axf.set_xscale("log")
    axf.set_xlim(12.5, 1.32 if rows == 2 else 1.0)
    axf.set_xticks([10, 5, 2.5])
    axf.set_xticklabels(["10", "5", "2.5"])
    axf.xaxis.set_minor_locator(NullLocator())
    axf.set_xlabel("mesh spacing at the strikes (nm)" if rows == 2 else "mesh at the strikes (nm)")
    axf.set_ylabel("first drop (mA/mm)")
    axf.set_ylim(0, 400)
    lab = {"N2": "N2", "lev": "0.40 eV", "N1": "N1"}
    for key, dy in (("N2", 0), ("lev", 14), ("N1", -14)):
        r = M[key][-1]
        axf.text(2.08, r[1] + dy, lab[key], color=INK, fontsize=6.5, ha="left", va="center")
    axf.text(6.6, 42, "N1, later drops", color=INK2, fontsize=6.5, ha="center", va="top")
    fs = [e for _, e, _, _ in ST]
    ds = [i for _, _, _, i in ST]
    sp = [k for _, _, k, _ in ST]
    dmax = max(100 * (max(ds) - min(ds)) / min(ds), 100 * (max(sp) - min(sp)) / min(sp))   # integral, strike peak
    axf.text(0.5, 0.535, f"28 V field within {100 * (max(fs) - min(fs)) / min(fs):.2f}%\n"
             f"placed damage within {dmax:.1f}%\nfirst-drop onset unchanged",
             transform=axf.transAxes, color=INK2, fontsize=6.5, ha="center", va="center", linespacing=1.15)
    axf.text(0.03, 0.985, "T, fixed-pass protocol (p 25 mV):\nchecks the mesh, not the drops" if rows == 2
             else "T, fixed-pass (p 25 mV):\nchecks mesh, not drops",
             transform=axf.transAxes, color=INK2, fontsize=6.5, ha="left", va="top", linespacing=1.05)

    axs = [ax for ax in (axa, axb, axc, axd, axe, axf) if ax is not None]
    for ax, s in zip(axs, "abcdef"):
        grid(ax)
        letter(ax, s, x=-0.17 if rows == 2 else -0.22, y=1.05)

    handles = [Line2D([], [], color=INK2, ls=LS_T, lw=LW, marker="s", ms=3.2, mfc=INK2),
               Line2D([], [], color=INK2, ls=LS_R, lw=LW, marker="s", ms=3.2, mfc="white")]
    leg = fig.legend(handles, ["T: triangles (FLOOXS 2D)", "R: rectangles (2D, second implementation)"],
                     loc="upper left", bbox_to_anchor=(0.07, 0.995), ncol=2, handlelength=2.6, columnspacing=1.3,
                     fontsize=7)
    cond = fig.text(0.985, 0.962, f"SiN, Vgs +1 V, 4 fill passes per Vd point (× in ({'e' if rows == 2 else 'c'}): 16)", color=INK2,
                    fontsize=7, ha="right", va="center")
    fig.canvas.draw()
    rl, rc = leg.get_window_extent(), cond.get_window_extent()
    print(f"top line: legend ends at x {rl.x1 / fig.dpi:.2f} in, conditions start at {rc.x0 / fig.dpi:.2f} in"
          + ("  OVERLAP" if rl.x1 > rc.x0 else ""))
    save(fig, "paper_F5", out)

    # the numbers behind the figure
    print("\n(a)-(c), (e): DD (mA/mm), onset (V), depth (dec), floor (mA/mm) @ Vd against p; T = triangles, R = rectangles")
    for key in KEYS:
        for el in ("T", "R"):
            print(f"  {NAME[key]:15s} {el}: " + "; ".join(
                f"p {p:g}: DD {f['dd']:.1f}, onset {f['onset']:.3f}, depth {f['depth']:.2f}, floor {f['floor']:.3g} @{f['vfloor']:.2f}"
                for p, _, f in S[(key, el)] if f is not None))
    print("(e) equal-p check (T):")
    for key in ("N1", "N2"):
        for n in (16, 2):
            p, f = EQ[(key, n)]
            print(f"  {key} {'0.1 V x 16' if n == 16 else '0.05 V x 2'} (p {p:g}): DD {f['dd']:.1f}, onset {f['onset']:.3f}")
    if rows == 1:
        print("(band 6e17 panel not drawn in the one-row layout; numbers below)")
    print("(d) band 6e17 Id (mA/mm) at 1 / 2 / 4 V:")
    for (el, p), (d, f) in sorted(band.items()):
        if p in (0.025, 0.00078125):
            print(f"  {el} p {p:g}: " + " / ".join(f"{np.interp(v, d[:, 0], d[:, 1]):.1f}" for v in (1, 2, 4))
                  + f"; DD {f['dd']:.1f} ({f['peak']:.1f} @{f['onset']:.3f} -> {f['floor']:.1f} @{f['vfloor']:.3f})")
    print("(a), (e): change over the last halving (p 0.0016 -> 0.00078) and R / T at p 0.00078")
    for key in KEYS:
        for el in ("T", "R"):
            ff = {p: f for p, _, f in S[(key, el)] if f is not None}
            if 0.0015625 in ff and 0.00078125 in ff:
                a1, a2 = ff[0.0015625]["dd"], ff[0.00078125]["dd"]
                print(f"  {NAME[key]:15s} {el}: DD {a1:.2f} -> {a2:.2f} ({100 * (a2 - a1) / a1:+.2f}%), onset "
                      f"{ff[0.0015625]['onset']:.3f} -> {ff[0.00078125]['onset']:.3f}")
        fT = {p: f for p, _, f in S[(key, "T")] if f is not None}.get(0.00078125)
        fR = {p: f for p, _, f in S[(key, "R")] if f is not None}.get(0.00078125)
        if fT and fR:
            print(f"  {NAME[key]:15s} R / T DD at p 0.00078: {fR['dd'] / fT['dd']:.2f}")
    print("(e)-(f) link: lean-mesh first drop at p 0.025 (T, 8 mA/mm hyst rule, curve cut at 4 V)")
    for key in ("N1", "N2", "lev"):
        d = next(d for p, d, _ in S[(key, "T")] if p == 0.025)
        fd = pc.first_drop(d)
        print(f"  {NAME[key]}: {fd[4]:.1f} ({fd[2]:.1f} -> {fd[3]:.1f} at {fd[0]:.1f}-{fd[1]:.1f} V)")
    print("(f) mesh check (T, p 0.025, Vgs +1 V): first drop by the 8 mA/mm hyst rule, later drops = falling steps"
          " from 2 V to the end of the curve")
    for key in ("N1", "N2", "lev"):
        print(f"  {NAME[key]}: " + "; ".join(f"{h:g} nm: {dd:.1f} ({a:.1f}-{b:.1f} V), later {ll:.1f}, {n} drops,"
                                           f" curve to {ve:.1f} V" for h, dd, a, b, ll, n, ve in M[key]))
    es = [e for _, e, _, _ in ST]
    ss = [s for _, _, s, _ in ST]
    ii = [i for _, _, _, i in ST]
    for m, e, s, i in ST:
        print(f"  {m}: 28 V peak GaN lateral field {e:.5e} V/cm, N1 strike peak {s:.4e} cm-3, "
              f"TrapN integral (x 0.016, y 0.30-1.00) {i:.4e} cm-3 um")
    for nm, v in (("field", es), ("strike peak", ss), ("TrapN integral", ii)):
        print(f"  spread of {nm}: {100 * (max(v) - min(v)) / min(v):.3f}%")


if __name__ == "__main__":
    main(*cli(__doc__, 0))
