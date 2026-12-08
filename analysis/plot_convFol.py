"""Dec 8 follow-ups (decisions D1 and E1, 2026-12-08): SiN B at Vg -2 V at p 0.00078, the SiN band-only 1.25e18 at
Vg -2 V, and HighK band-only 1.25e18 at Vg +1 V, against p = Vd_step / fillIters (fillIters 4, so a label "dvX" is
p X/4: dv0.025 p 0.00625, dv0.00625 p 0.0016, dv0.003125 p 0.00078). T = FLOOXS 2D on triangles (solid); R = FANGS 2D
with init_2d=quad on rectangles (dashed; labels "q_" + the FLOOXS label; R equals the 3D slice). Lean c3d mesh, 28 V
stress states, field-scaled damage (kb/results/p-convergence.md, sections 8, 10, 11 and 12). Files are
<label>_IdVd.csv, found by glob on the label.
  convFol 54680029 (T, results/20261208_convFol): conv_vgm2_dv0.003125_sin_c3d_B (D1, to 2 V),
      conv_scale_dv0.00625_hk_c3d_band1.25e18 (E1a, Vg +1 V) and conv_vgm2_dv0.00625_sin_c3d_band1.25e18 (E1b).
      Task 3 (conv_vgm2cuts_*, the F1 cuts run) is not drawn here.
  r3dFolQ 54680074 (R, results/fangs_r3d/20261208_r3dFolQ): the q_ copies of the three convFol labels above.
  convChk 54639674 (T, results/20261208_convChk) and r3dChkQ 54639706 (R, results/fangs_r3d/20261208_r3dChkQ):
      conv_vgm2_dv0.025_sin_c3d_B and conv_vgm2_dv0.00625_sin_c3d_B (SiN B at Vg -2 V, p 0.00625 / 0.0016); the
      Vg -2 V references conv_vgm2_dv0.025_sin_pre and conv_vgm2_dv0.025_sin_c3d_N0 (p 0.00625);
      conv_scale_dv0.00625_sin_c3d_band1.25e18 (SiN band 1.25e18 at Vg +1 V, p 0.0016; numbers only) and
      r3dChkQ q_conv_scale_dv0.00625_hk_c3d_band1.5e18 (HighK 1.5e18 R).
  convBatch 54566907 (T, results/20261207_convBatch, p 0.0016): conv_scale_dv0.00625_hk_c3d_band1e18 / 1.5e18.
  r3dG1 54379369 (T, 0.25 V steps, results/20261205_r3dG1): r3dg1_hk_pre, the HighK pre at Vg +1 V. No rectangle pre
      exists at Vg +1 V: the R loss vs pre at Vg +1 V uses the T pre (an approximation).
Damage: band = field-scaled stress damage (damPeak at 5e5 V/cm, exponent damM 4); N0 = band 2e17, no strike;
B = band 2e17 + strike at y 0.60 um (sigma 0.03 um, base 3.2e18). Every damaged case also carries the dam2 gate
site (5e17), surfCharge -4e11 and the 28 V stress state.
Fall metrics (as in the Dec 8 reads): DD = the largest fall from the running maximum; onset = Vd of the running peak
before it; v50 = the 50% crossing (linear in Id; the stable fall voltage, since the peaks are flat-topped); floor =
the minimum after the peak within 2 V; depth = log10(peak / floor), an upper bound at the finest p (the floor a lower
bound).
Panels: (a) SiN B at Vg -2 V, log Id, 0-2 V, p 0.00625 / 0.0016 / 0.00078 (light -> dark), with a table of onset,
v50, DD and depth; (b) SiN band only 1.25e18 against SiN B at Vg -2 V, p 0.0016, log Id, with SiN pre and SiN N0
(T, p 0.00625) as grey references; (c) HighK band only at Vg +1 V, p 0.0016 (1e18 T; 1.25e18 and 1.5e18 T and R),
linear, with HighK pre and the loss vs pre. Shaded 0.4-0.5 V: the target onset window (measured at Vgs -2 V; words
only). Hatched above 2 V: the current after a full collapse is not converged in p and is quoted only to 2 V. The
numbers behind the figure are printed. Model output only.
usage: python3 analysis/plot_convFol.py [out.png]
    (default figures/rad/fpfix/convfol.png)"""
import glob
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

sys.path.insert(0, "analysis")
from common import (GREY_PRE, GREY_REF, GRID_LIGHT, IDVD, RAD_EDGE, RAD_LABEL, RAD_TICK, STRIKE_HK_28,  # noqa: E402
                    STRIKE_SIN_28, axes_rc, cli, drop_episodes, read_csv)

CF, FQ = "results/20261208_convFol", "results/fangs_r3d/20261208_r3dFolQ"
CC, CQ = "results/20261208_convChk", "results/fangs_r3d/20261208_r3dChkQ"
CB, G1 = "results/20261207_convBatch", "results/20261205_r3dG1"
VMAX = 4.0
PLAB = {"0.025": "0.00625", "0.00625": "0.0016", "0.003125": "0.00078"}   # Vd_step -> p (4 fill passes)
LS = {"T": "-", "R": (0, (4, 2.2))}       # T solid, R dashed
WIN = "#e4e9f1"       # the target onset window
HATCH = "#cfd3d9"     # the unconverged post-collapse region
P_COL = {"0.025": STRIKE_SIN_28[1], "0.00625": STRIKE_SIN_28[2], "0.003125": STRIKE_SIN_28[3]}   # light = coarse p
P_LW = {"0.025": 3.2, "0.00625": 2.1, "0.003125": 1.25}                                           # wide under narrow
B_COL = P_COL["0.00625"]          # SiN B at p 0.0016, the same colour in (a) and (b)
BAND_COL = "#16775a"              # SiN band only 1.25e18 (b)
HK_COL = {"1e18": STRIKE_HK_28[1], "1.25e18": STRIKE_HK_28[2], "1.5e18": STRIKE_HK_28[3]}   # dark = larger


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
    """DD (largest fall from the running maximum), onset (Vd of the running peak before it), peak, v50 (the 50%
    crossing after the peak, linear in Id), floor (the minimum after the peak within 2 V), its Vd and depth
    log10(peak / floor); None if the curve never falls."""
    v, i = d[:, IDVD["vd"]], d[:, IDVD["id_dev"]]
    dd = np.maximum.accumulate(i) - i
    k = int(np.argmax(dd))
    if dd[k] <= 0:
        return None
    pk = int(np.argmax(i[:k + 1]))
    after = np.where((v >= v[pk]) & (v <= 2.0 + 1e-9))[0]
    j = after[int(np.argmin(i[after]))]
    q = pk + int(np.argmax(i[pk:] < 0.5 * i[pk]))
    v50 = v[q - 1] + (0.5 * i[pk] - i[q - 1]) * (v[q] - v[q - 1]) / (i[q] - i[q - 1])
    return dict(dd=float(dd[k]), onset=v[pk], peak=i[pk], v50=float(v50), floor=i[j], vfloor=v[j],
                depth=float(np.log10(i[pk] / i[j])))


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


def plot(ax, d, col, el, log=False, z=3, lw=2.0, **kw):
    dd = d[d[:, IDVD["id_dev"]] > 0] if log else d
    ax.plot(dd[:, IDVD["vd"]], dd[:, IDVD["id_dev"]], color=col, ls=LS[el], lw=lw, zorder=z, **kw)


def legend(ax, items, **kw):
    """Colour legend of a panel: (colour, line width, name); the line style is in the figure legend."""
    h = [c if isinstance(c, Line2D) else Line2D([], [], color=c, lw=w) for c, w, _ in items]
    kw = dict(dict(fontsize=7.4, frameon=True, framealpha=0.92, edgecolor="none", handlelength=2.0, borderaxespad=0.4,
                   labelcolor=RAD_LABEL), **kw)
    return ax.legend(h, [n for _, _, n in items], **kw)


def loss(d, pre, v):
    return 100 * (1 - at(d, v) / at(pre, v))


def main(out="figures/rad/fpfix/convfol.png"):
    plt.rcParams.update(axes_rc(9, RAD_LABEL, RAD_EDGE, RAD_TICK, {"font.family": "DejaVu Sans", "hatch.linewidth": 0.6}))
    # ---- (a) SiN B at Vg -2 V: (dv, element) -> curve
    bv = {}
    for dv, run, rq in (("0.025", CC, CQ), ("0.00625", CC, CQ), ("0.003125", CF, FQ)):
        bv[(dv, "T")] = load(run, f"conv_vgm2_dv{dv}_sin_c3d_B")
        bv[(dv, "R")] = load(rq, f"q_conv_vgm2_dv{dv}_sin_c3d_B")
    # ---- (b) SiN band only 1.25e18 at Vg -2 V (p 0.0016), the Vg -2 V references (p 0.00625) and, for the numbers,
    #      the same band at Vg +1 V (p 0.0016)
    band = {"T": load(CF, "conv_vgm2_dv0.00625_sin_c3d_band1.25e18"),
            "R": load(FQ, "q_conv_vgm2_dv0.00625_sin_c3d_band1.25e18")}
    band1 = {"T": load(CC, "conv_scale_dv0.00625_sin_c3d_band1.25e18"),
             "R": load(CQ, "q_conv_scale_dv0.00625_sin_c3d_band1.25e18")}
    ref2 = {}
    for k in ("sin_pre", "sin_c3d_N0"):
        ref2[(k, "T")] = load(CC, f"conv_vgm2_dv0.025_{k}")
        ref2[(k, "R")] = load(CQ, f"q_conv_vgm2_dv0.025_{k}")
    # ---- (c) HighK band only at Vg +1 V, p 0.0016
    hks = {("1e18", "T"): load(CB, "conv_scale_dv0.00625_hk_c3d_band1e18"),
           ("1.25e18", "T"): load(CF, "conv_scale_dv0.00625_hk_c3d_band1.25e18"),
           ("1.25e18", "R"): load(FQ, "q_conv_scale_dv0.00625_hk_c3d_band1.25e18"),
           ("1.5e18", "T"): load(CB, "conv_scale_dv0.00625_hk_c3d_band1.5e18"),
           ("1.5e18", "R"): load(CQ, "q_conv_scale_dv0.00625_hk_c3d_band1.5e18")}
    hkpre = load(G1, "r3dg1_hk_pre")

    fig, axs = plt.subplots(1, 3, figsize=(16, 6.0))

    # (a) SiN B at Vg -2 V, three p
    ax = axs[0]
    window(ax)
    for dv in ("0.025", "0.00625", "0.003125"):
        for el in ("T", "R"):
            plot(ax, bv[(dv, el)], P_COL[dv], el, log=True, lw=P_LW[dv], z={"0.025": 3, "0.00625": 4}.get(dv, 5))
    ax.set_yscale("log")
    ax.set_ylim(1e-6, 1e5)
    style(ax, "(a) SiN B, Vg -2 V: p 0.00625 / 0.0016 / 0.00078", "-2", log=True, xmax=2.0)
    ax.text(0.375, 3e-5, "target onset window\n(0.4-0.5 V, Vgs -2 V)", fontsize=7.2, ha="right", va="center",
            color=RAD_LABEL, multialignment="right")
    rows = ["SiN B, Vg -2 V (T / R)",
            f"{'p':8s} {'onset (V)':13s} {'v50 (V)':13s} {'DD (mA/mm)':11s} depth (dec)"]
    for dv in ("0.025", "0.00625", "0.003125"):
        ft, fr = fall(bv[(dv, "T")]), fall(bv[(dv, "R")])
        rows.append(f"{PLAB[dv]:8s} {ft['onset']:.4f}/{fr['onset']:.4f} {ft['v50']:.4f}/{fr['v50']:.4f} "
                    f"{ft['dd']:4.1f}/{fr['dd']:4.1f}   {ft['depth']:.2f}/{fr['depth']:.2f}")
    rows += ["depth: peak to the floor within 2 V; at the finest p",
             "an upper bound. After the fall: unconverged (rises as p shrinks)"]
    note(ax, rows, 0.985, 0.985, ha="right", size=7.0)
    legend(ax, [(P_COL["0.025"], P_LW["0.025"], "B, p 0.00625"), (P_COL["0.00625"], P_LW["0.00625"], "B, p 0.0016"),
                (P_COL["0.003125"], P_LW["0.003125"], "B, p 0.00078 (D1, to 2 V)")], loc="lower right")

    # (b) SiN band only 1.25e18 against B at Vg -2 V, p 0.0016
    ax = axs[1]
    window(ax)
    unconverged(ax, (np.log10(30) + 7) / 14, va="center")
    plot(ax, ref2[("sin_pre", "T")], GREY_PRE, "T", log=True, z=2, lw=2.6)
    plot(ax, ref2[("sin_c3d_N0", "T")], GREY_REF, "T", log=True, z=2, lw=1.6)
    for el in ("T", "R"):
        plot(ax, bv[("0.00625", el)], B_COL, el, log=True, z=4, lw=2.0)
        plot(ax, band[el], BAND_COL, el, log=True, z=5, lw=2.0)
    ax.set_yscale("log")
    ax.set_ylim(1e-7, 1e7)
    style(ax, "(b) SiN band only 1.25e18 vs SiN B, Vg -2 V, p 0.0016", "-2", log=True)
    ax.text(0.375, 1e-6, "target onset\nwindow\n(Vgs -2 V)", fontsize=7.2, ha="right", va="center",
            color=RAD_LABEL, multialignment="right")
    fb, fB = ({e: fall(d[e]) for e in ("T", "R")} for d in (band, {e: bv[("0.00625", e)] for e in ("T", "R")}))
    f1 = {e: fall(band1[e]) for e in ("T", "R")}

    def cell(f, k, fmt):
        return f"{f['T'][k]:{fmt}}/{f['R'][k]:{fmt}}"
    rows = [f"{'Vg -2 V, p 0.0016':18s} {'band 1.25e18':15s} B", f"{'(T / R)':18s}"]
    for name, k, fmt in (("onset (V)", "onset", ".4f"), ("v50 (V)", "v50", ".4f"), ("DD (mA/mm)", "dd", ".1f"),
                         ("depth (dec)", "depth", ".2f")):
        rows.append(f"{name:18s} {cell(fb, k, fmt):15s} {cell(fB, k, fmt)}")
    rows += ["depths: upper bounds (band: single p)", "band 1.25e18 at Vg +1 V (p 0.0016): v50",
             f"  {cell(f1, 'v50', '.4f')}, depth {cell(f1, 'depth', '.2f')}"]
    note(ax, rows, 0.985, 0.985, ha="right", size=7.0)
    legend(ax, [(BAND_COL, 2.0, "band only 1.25e18 (E1b)"), (B_COL, 2.0, "B (band 2e17 + strike)"),
                (GREY_PRE, 2.6, "SiN pre (T, p 0.00625)"), (GREY_REF, 1.6, "SiN N0 (T, p 0.00625)")],
           loc="lower right", ncol=2, columnspacing=1.0)

    # (c) HighK band only, Vg +1 V, p 0.0016
    ax = axs[2]
    plot(ax, hkpre, GREY_PRE, "T", z=1, lw=2.4)
    for (s, el), d in hks.items():
        plot(ax, d, HK_COL[s], el, z=4 if el == "T" else 5, lw=2.0 if el == "T" else 1.7)
    lines = ["no fall in any curve (DD 0)", "loss vs HighK pre at 1 / 2 / 4 V:"]
    for (s, el), d in hks.items():
        lines.append(f"  {s:7s} {el}  " + " / ".join(f"{loss(d, hkpre, v):4.1f}" for v in (1, 2, 4)) + " %")
    dtr = max(abs(at(hks[(s, "R")], v) - at(hks[(s, "T")], v)) for s in ("1.25e18", "1.5e18") for v in (1, 2, 4))
    lines += [f"T and R within {dtr:.2f} mA/mm at 1-4 V", "R against the T pre (no R pre at",
              "Vg +1 V): an approximation"]
    note(ax, lines, 0.985, 0.03, ha="right", va="bottom")
    ax.set_ylim(0, 960)
    style(ax, "(c) HighK band only, Vg +1 V, p 0.0016", "+1")
    legend(ax, [(HK_COL["1e18"], 2.2, "band 1e18 (T only)"), (HK_COL["1.25e18"], 2.2, "band 1.25e18 (E1a)"),
                (HK_COL["1.5e18"], 2.2, "band 1.5e18"), (GREY_PRE, 2.4, "HighK pre (T, 0.25 V steps)")],
           loc="upper left")

    fig.suptitle("Dec 8 follow-ups D1 / E1: SiN B at p 0.00078, band only 1.25e18 at Vg -2 V, HighK band only 1.25e18 "
                 "(FLOOXS T solid, FANGS R dashed; 28 V stress; lean mesh)", fontsize=11.5, x=0.01, y=0.995,
                 ha="left", va="top", color=RAD_LABEL)
    handles = [Line2D([], [], color=RAD_LABEL, ls=LS[e], lw=2.0) for e in ("T", "R")]
    names = ["T: FLOOXS 2D triangles", "R: FANGS 2D rectangles (= 3D slice)"]
    handles += [plt.Rectangle((0, 0), 1, 1, fc=WIN, ec="none"),
                plt.Rectangle((0, 0), 1, 1, fc="white", ec=HATCH, hatch="////", lw=0)]
    names += ["target onset window 0.4-0.5 V (measured at Vgs -2 V)", "post-collapse current unconverged in p"]
    fig.legend(handles, names, loc="upper left", bbox_to_anchor=(0.01, 0.955), ncol=4, frameon=False, fontsize=8.3,
               handlelength=2.8, columnspacing=1.6, labelcolor=RAD_LABEL)
    fig.text(0.99, 0.955, "p = Vd step / 4 fill passes; colours per panel; model output only", fontsize=8.0,
             ha="right", va="top", color=RAD_LABEL)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")

    # the numbers behind the figure
    def row(name, d, pre=None, quote4=True):
        f = fall(d)
        fs = (f"DD {f['dd']:.4g}, onset {f['onset']:.6g} V, v50 {f['v50']:.4f} V, peak {f['peak']:.4g}, floor "
              f"{f['floor']:.3g} @ {f['vfloor']:.4f} V, depth {f['depth']:.3f} dec") if f else "no fall (DD 0)"
        hn = "; ".join(f"{a:.4g}-{b:.4g} V ({s:.1f})" for a, b, s in hyst(d)) or "none"
        hs = "; ".join(f"{a:.4g}-{b:.4g} V ({s:.1f})" for a, b, s in hyst(subgrid(d))) or "none"
        vs = [v for v in (0.25, 0.5, 1, 2, 4) if v <= d[-1, IDVD["vd"]] + 1e-9 and (quote4 or v <= 2)]
        ids = " / ".join(f"{at(d, v):.4g}" for v in vs)
        ls = ("; loss vs pre " + " / ".join(f"{loss(d, pre, v):.2f}%" for v in vs) if pre is not None else "")
        print(f"{name}: {fs}; hyst native {hn}, sub-grid {hs}; Id {'/'.join(f'{v:g}' for v in vs)} V {ids}{ls}")

    for (dv, el), d in bv.items():
        row(f"Vg -2 SiN B {el} p {PLAB[dv]}", d, ref2[("sin_pre", el)], quote4=False)
    for el, d in band.items():
        row(f"Vg -2 SiN band1.25e18 {el} p 0.0016", d, ref2[("sin_pre", el)], quote4=False)
    for el, d in band1.items():
        row(f"Vg +1 SiN band1.25e18 {el} p 0.0016", d, quote4=False)
    for (k, el), d in ref2.items():
        row(f"Vg -2 ref {k} {el} p 0.00625", d, ref2[("sin_pre", el)])
    for (s, el), d in hks.items():
        row(f"Vg +1 HighK band {s} {el} p 0.0016", d, hkpre)
    print("R losses at Vg +1 V use the T pre (approximation); post-collapse Id only to 2 V (unconverged)")


if __name__ == "__main__":
    main(*cli(__doc__, 0))
