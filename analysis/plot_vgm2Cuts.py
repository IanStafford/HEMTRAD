"""F1 diagnostic (Ian's decision 2026-12-08, no physics change): what releases the current after the Vg -2 V collapse
of SiN strike B. One run with channel cuts at every Vd point:
  convFol 54680029 task 3 (T = FLOOXS 2D triangles, results/20261208_convFol/task_3):
      conv_vgm2cuts_dv0.00625_sin_c3d_B_IdVd.csv and _vdcuts.txt. SiN deck, band 2e17 + strike B (y 0.60 um, sigma
      0.03 um, base 3.2e18, field-scaled), 28 V stress state, lean mesh, Vg -2 V, Vd 0-2 V in 0.00625 V steps x 4 fill
      passes (p 0.0016), vdCuts 1. Logs clean (no RETRY, RADIV DONE, no core).
  Its Id equals the no-cuts run convChk 54639674 task 6 (conv_vgm2_dv0.00625_sin_c3d_B, results/20261208_convChk) at
      every point (checked and printed). Grey curve in (a): convChk 54639674 task 3, the same case at p 0.00625
      (conv_vgm2_dv0.025_sin_c3d_B, 0.025 V steps, no cuts).
The cuts (drivers/radIV.tcl vdCuts, read with analysis/vdcuts.py) run along y at x 0.016 um, 1 nm below the AlGaN/GaN
interface (the 2DEG row): IonAcceptor (filled acceptor traps), Elec, Ey (lateral field) and TeTrap; and IonAcceptor
mid-barrier at x 0.008 um.
Panels: (a) Id-Vd (log) with the 8 Vd points of the profiles; (b) filled traps along y: mid-barrier (x 0.008) at the
8 points and the 2DEG row (x 0.016), the same at every Vd; (c) electrons in the 2DEG row (log); (d) lateral field;
(e) TeTrap; each of (b)-(e) with a zoom on the pocket (y 0.585-0.675 um). (f) against Vd: the mid-barrier filled
traps integrated over the pocket (y 0.45-0.75 um), the lowest electron density in the 2DEG row (y 0.3-1.0 um) and
the voltage across the pocket (integral of Ey over y 0.45-0.75 um; it includes the pocket's built-in drop).
Thin vertical lines in (a) and (f): each Vd at which the barrier fill front (the largest y at which the x 0.008
filled traps have risen by more than 1e17 cm^-3 since the first Vd point) moves one 5 nm mesh cell toward the drain.
Shaded in (b)-(e): gate (y -0.125..0.125 um) and field plate (0.285..0.725 um); dashed: strike centre (0.60 um).
Geometry from kb/device/device-structure.md (common.GATE, common.FP). Shaded 0.4-0.5 V in (a): the target onset
window (measured at Vgs -2 V; words only). The current after the collapse is unconverged in p and quoted only to
2 V (kb/results/p-convergence.md, section 12). The numbers behind the figure are printed. Model output only.
usage: python3 analysis/plot_vgm2Cuts.py [out.png]
    (default figures/rad/fpfix/vgm2_cuts.png)"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import LogLocator, NullLocator

sys.path.insert(0, "analysis")
import vdcuts  # noqa: E402
from common import (FP, GATE, GREY_DARK, GREY_PRE, GREY_REF, GRID_LIGHT, IDVD, RAD_EDGE, RAD_LABEL,  # noqa: E402
                    RAD_TICK, axes_rc, cli, read_csv, seq_cmap)

RUN = "results/20261208_convFol/task_3/conv_vgm2cuts_dv0.00625_sin_c3d_B"
SAME = "results/20261208_convChk/task_6/conv_vgm2_dv0.00625_sin_c3d_B_IdVd.csv"     # no cuts, p 0.0016
COARSE = "results/20261208_convChk/task_3/conv_vgm2_dv0.025_sin_c3d_B_IdVd.csv"     # no cuts, p 0.00625
VPTS = (0.300, 0.450, 0.475, 0.48125, 0.500, 0.7375, 1.250, 2.000)   # before, onset, roll-off, mid-fall, after, floor,
COLS = [seq_cmap()(f) for f in np.linspace(0.3, 1.0, len(VPTS))]     # recovery, end
POCKET = (0.45, 0.75)      # y range (um) of the pocket integrals: stress band under the FP plus strike B
NMIN_Y = (0.3, 1.0)        # y range (um) searched for the lowest electron density
ZOOM = (0.585, 0.675)      # inset range (um)
YLIM = (-0.2, 1.2)
FRONT_DN = 1e17            # cm^-3: a barrier cell counts as filled once it has risen this much
STRIKE_Y = 0.60
WIN = "#e4e9f1"            # target onset window (as plot_convChk)
SPAN = "#eef1f6"           # gate and field-plate spans
FRONT = "#b5bac2"          # fill-front advance lines


def style(ax, title, ylabel, xlabel):
    ax.set_title(title, fontsize=10, loc="left", color=RAD_LABEL)
    ax.grid(color=GRID_LIGHT, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_ylabel(ylabel)
    if xlabel:
        ax.set_xlabel(xlabel)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def geometry(ax, labels=False):
    for (a, b), name in ((GATE, "gate"), (FP, "field plate")):
        ax.axvspan(a, b, color=SPAN, lw=0, zorder=0)
        if labels:
            ax.text(0.5 * (a + b) if name == "gate" else a + 0.01, 0.985, name, transform=ax.get_xaxis_transform(),
                    fontsize=7.2, ha="center" if name == "gate" else "left", va="top", color=RAD_LABEL)
    ax.axvline(STRIKE_Y, color=GREY_REF, lw=0.8, ls=(0, (3, 2)), zorder=1)
    ax.set_xlim(*YLIM)


def note(ax, lines, x0, y0, ha="left", va="top", size=7.3):
    ax.text(x0, y0, "\n".join(lines), transform=ax.transAxes, fontsize=size, ha=ha, va=va, family="DejaVu Sans Mono",
            multialignment="left", color=RAD_LABEL, linespacing=1.35,
            bbox=dict(boxstyle="square,pad=0.3", fc="white", ec="none", alpha=0.88))


def inset(ax, rect, log=False, ylim=None, ylabel=None):
    ia = ax.inset_axes(rect)
    ia.set_xlim(*ZOOM)
    if log:
        ia.set_yscale("log")
    if ylim:
        ia.set_ylim(*ylim)
    ia.axvline(STRIKE_Y, color=GREY_REF, lw=0.8, ls=(0, (3, 2)), zorder=1)
    ia.grid(color=GRID_LIGHT, lw=0.6)
    ia.set_axisbelow(True)
    ia.tick_params(labelsize=6.8)
    ia.set_title(f"zoom y {ZOOM[0]:g}-{ZOOM[1]:g} µm" + (f", {ylabel}" if ylabel else ""), fontsize=7.0,
                 color=RAD_LABEL, loc="left", pad=2)
    for s in ia.spines.values():
        s.set_color(RAD_EDGE)
        s.set_linewidth(0.7)
    return ia


def fall(v, i):
    """Onset (running peak before the largest drawdown), peak, v50 (Id crosses half the peak, linear), floor (Id at
    the largest drawdown) and its Vd."""
    dd = np.maximum.accumulate(i) - i
    k = int(np.argmax(dd))
    pk = int(np.argmax(i[:k + 1]))
    j = pk + int(np.argmax(i[pk:] < 0.5 * i[pk]))
    v50 = v[j - 1] + (i[j - 1] - 0.5 * i[pk]) / (i[j - 1] - i[j]) * (v[j] - v[j - 1])
    return dict(onset=v[pk], peak=i[pk], v50=v50, floor=i[k], vfloor=v[k])


def main(out="figures/rad/fpfix/vgm2_cuts.png"):
    plt.rcParams.update(axes_rc(9, RAD_LABEL, RAD_EDGE, RAD_TICK, {"font.family": "DejaVu Sans"}))
    d = read_csv(f"{RUN}_IdVd.csv")
    v, i = d[:, IDVD["vd"]], d[:, IDVD["id_dev"]]
    same = read_csv(SAME)
    same = same[same[:, 0] <= v[-1] + 1e-9]
    coarse = read_csv(COARSE)
    coarse = coarse[coarse[:, 0] <= 2.0 + 1e-9]
    c = vdcuts.load(f"{RUN}_vdcuts.txt")
    keys = sorted(c)
    y = c[keys[0]]["Elec"][0]
    if not all(np.array_equal(c[k][lab][0], y) for k in keys for lab in c[k]):
        raise SystemExit("cuts are not on one y grid")
    key = {round(vv, 6): min(keys, key=lambda q: abs(q - vv)) for vv in v[1:]}   # Vd -> cut key (cuts start at Vd 1 step)
    kv = np.array([vv for vv in v[1:]])

    def cut(vv, lab):
        return c[key[round(vv, 6)]][lab][1]

    def id_at(vv):
        return i[int(np.argmin(abs(v - vv)))]

    # ---- quantities against Vd
    pw = (y >= POCKET[0]) & (y <= POCKET[1])
    nw = (y >= NMIN_Y[0]) & (y <= NMIN_Y[1])
    a8_0 = cut(kv[0], "IonAcceptor_x0.008")
    int8 = np.array([np.trapezoid(cut(vv, "IonAcceptor_x0.008")[pw], y[pw]) for vv in kv])
    int16 = np.array([np.trapezoid(cut(vv, "IonAcceptor")[pw], y[pw]) for vv in kv])
    nmin = np.array([cut(vv, "Elec")[nw].min() for vv in kv])
    ynmin = np.array([y[nw][np.argmin(cut(vv, "Elec")[nw])] for vv in kv])
    vpock = np.array([np.trapezoid(cut(vv, "Ey")[pw], y[pw]) * 1e-4 for vv in kv])
    front = np.array([(y[(cut(vv, "IonAcceptor_x0.008") - a8_0) > FRONT_DN].max()
                       if np.any((cut(vv, "IonAcceptor_x0.008") - a8_0) > FRONT_DN) else np.nan) for vv in kv])
    # the fill-only ratchet: largest step-to-step fall of any filled-trap value (relative)
    rat = {}
    for lab in ("IonAcceptor", "IonAcceptor_x0.008"):
        a = np.array([cut(vv, lab) for vv in kv])
        rat[lab] = float(np.max((a[:-1] - a[1:]) / np.maximum(a[:-1], 1e10)))
    f = fall(v, i)
    adv = [k for k in range(1, len(kv)) if front[k] > front[k - 1] + 1e-6 and kv[k] > f["v50"] + 0.05]

    fig = plt.figure(figsize=(15, 9.2))
    gs = fig.add_gridspec(2, 3)
    axa, axb, axc = (fig.add_subplot(gs[0, k]) for k in range(3))
    axd, axe = fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])
    sub = gs[1, 2].subgridspec(3, 1, hspace=0.12)
    axf = [fig.add_subplot(sub[0])]
    axf += [fig.add_subplot(sub[k], sharex=axf[0]) for k in (1, 2)]

    # (a) Id-Vd
    ax = axa
    ax.axvspan(0.4, 0.5, color=WIN, lw=0, zorder=0)
    for k in adv:
        ax.axvline(kv[k], color=FRONT, lw=0.8, zorder=1)
    ax.plot(coarse[:, 0], coarse[:, 1], color=GREY_PRE, lw=2.2, zorder=2)
    ax.plot(v[i > 0], i[i > 0], color=GREY_DARK, lw=1.5, zorder=3)
    for vv, col in zip(VPTS, COLS):
        ax.plot([vv], [id_at(vv)], "o", ms=7.5, color=col, mec="white", mew=1.0, zorder=5)
    ax.set_yscale("log")
    ax.set_xlim(0, 2.0)
    ax.set_ylim(1e-4, 1e4)
    ic2 = float(np.interp(2.0, coarse[:, 0], coarse[:, 1]))
    sag = np.log10(float(np.interp(f["v50"] + 0.05, v, i)) / f["floor"])
    rec = np.log10(i[-1] / f["floor"])
    note(ax, [f"onset {f['onset']:.3f} V, v50 {f['v50']:.4f} V",
              f"peak {f['peak']:.2f} mA/mm",
              f"floor {f['floor']:.3g} at {f['vfloor']:.4f} V",
              f"depth {np.log10(f['peak'] / f['floor']):.3f} dec (upper bound)",
              f"sag after v50 + 0.05 V: {sag:.2f} dec",
              f"floor to 2 V: +{rec:.2f} dec",
              f"Id at 2 V: {i[-1]:.4g}; p 0.00625: {ic2:.3g}"], 0.985, 0.985, ha="right")
    ax.text(0.385, 1.5e3, "target onset\nwindow\n(Vgs -2 V)", fontsize=7.2, ha="right", va="center",
            color=RAD_LABEL)
    style(ax, "(a) SiN strike B, Vg -2 V: Id with the 8 profile points", "Id at Vg -2 V (mA/mm)  (log)", "Vd (V)")
    h = [Line2D([], [], color=GREY_DARK, lw=1.5), Line2D([], [], color=GREY_PRE, lw=2.2),
         Line2D([], [], color=FRONT, lw=0.8)]
    ax.legend(h, ["p 0.0016, this run (= convChk task 6)", "p 0.00625 (convChk task 3)",
                  "barrier fill front +5 nm"], loc="lower right", fontsize=7.3, frameon=True, framealpha=0.92,
              edgecolor="none", labelcolor=RAD_LABEL, bbox_to_anchor=(1.0, 0.36))

    yl = "y along the channel (µm); gate centre 0, drain at +y"
    # (b) filled traps
    ax = axb
    geometry(ax, labels=True)
    ax.plot(y, cut(kv[0], "IonAcceptor"), color=GREY_REF, lw=2.4, zorder=2)
    for vv, col in zip(VPTS, COLS):
        ax.plot(y, cut(vv, "IonAcceptor_x0.008"), color=col, lw=1.5, zorder=3)
    ax.set_yscale("log")
    ax.set_ylim(1e15, 1e20)
    style(ax, "(b) filled acceptor traps (IonAcceptor) along y", "filled traps (cm⁻³)  (log)", yl)
    ax.legend([Line2D([], [], color=GREY_REF, lw=2.4), Line2D([], [], color=COLS[-1], lw=1.5)],
              ["2DEG row x 0.016 µm: the same at every Vd", "mid-barrier x 0.008 µm, coloured by Vd"],
              loc="lower left", fontsize=7.2, frameon=True, framealpha=0.92, edgecolor="none", labelcolor=RAD_LABEL)
    ia = inset(ax, [0.71, 0.50, 0.28, 0.36], ylabel="x 0.008,\n1e18 cm⁻³ (linear)")
    for vv, col in zip(VPTS, COLS):
        ia.plot(y, cut(vv, "IonAcceptor_x0.008") / 1e18, color=col, lw=1.3, marker=".", ms=2.5)
    ia.set_ylim(0, 7)

    # (c) electrons
    ax = axc
    geometry(ax)
    for vv, col in zip(VPTS, COLS):
        ax.plot(y, cut(vv, "Elec"), color=col, lw=1.5, zorder=3)
    ax.set_yscale("log")
    ax.set_ylim(1e10, 1e20)
    style(ax, "(c) electrons in the 2DEG row (x 0.016 µm)", "electron density (cm⁻³)  (log)", yl)
    ia = inset(ax, [0.17, 0.06, 0.34, 0.42], log=True, ylim=(1e10, 1e20))
    ia.yaxis.set_major_locator(LogLocator(numticks=4))
    ia.yaxis.set_minor_locator(NullLocator())
    for vv, col in zip(VPTS, COLS):
        ia.plot(y, cut(vv, "Elec"), color=col, lw=1.3, marker=".", ms=2.5)

    # (d) lateral field
    ax = axd
    geometry(ax)
    for vv, col in zip(VPTS, COLS):
        ax.plot(y, cut(vv, "Ey") / 1e5, color=col, lw=1.5, zorder=3)
    ax.set_ylim(-0.3, 7.5)
    style(ax, "(d) lateral field in the 2DEG row (x 0.016 µm)", "Ey (1e5 V/cm)", yl)
    ia = inset(ax, [0.12, 0.42, 0.36, 0.42], ylim=(-0.3, 7.5))
    for vv, col in zip(VPTS, COLS):
        ia.plot(y, cut(vv, "Ey") / 1e5, color=col, lw=1.3, marker=".", ms=2.5)

    # (e) TeTrap
    ax = axe
    geometry(ax)
    for vv, col in zip(VPTS, COLS):
        ax.plot(y, cut(vv, "TeTrap"), color=col, lw=1.5, zorder=3)
    ax.set_ylim(250, 1500)
    style(ax, "(e) trap electron temperature TeTrap (x 0.016 µm)", "TeTrap (K)", yl)
    ia = inset(ax, [0.12, 0.42, 0.36, 0.42], ylim=(250, 1500))
    for vv, col in zip(VPTS, COLS):
        ia.plot(y, cut(vv, "TeTrap"), color=col, lw=1.3, marker=".", ms=2.5)

    # (f) against Vd
    lab = f"y {POCKET[0]:g}-{POCKET[1]:g} µm"
    for ax in axf:
        ax.axvspan(0.4, 0.5, color=WIN, lw=0, zorder=0)
        for k in adv:
            ax.axvline(kv[k], color=FRONT, lw=0.8, zorder=1)
        ax.grid(color=GRID_LIGHT, lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.set_xlim(0, 2.0)
    ax = axf[0]
    ax.plot(kv, int8 / 1e17, color=GREY_DARK, lw=1.6)
    ax.set_ylabel("barrier fill\n(1e17 cm⁻³·µm)", fontsize=8)
    ax.set_title(f"(f) against Vd, pocket {lab}",
                 fontsize=10, loc="left", color=RAD_LABEL)
    note(ax, [f"x 0.008, integral over {lab}",
              f"x 0.016: {int16[0]:.4g} cm⁻³·µm at every Vd"], 0.985, 0.06, ha="right", va="bottom", size=6.9)
    ax = axf[1]
    ax.plot(kv, nmin, color=GREY_DARK, lw=1.4)
    ax.set_yscale("log")
    ax.set_ylim(3e10, 1e18)
    ax.set_ylabel("n_min, 2DEG row\n(cm⁻³, log)", fontsize=8)
    note(ax, [f"lowest Elec, x 0.016, y {NMIN_Y[0]:g}-{NMIN_Y[1]:g} µm",
              "jumps up at each fill-front advance"], 0.985, 0.95, ha="right", size=6.9)
    ax = axf[2]
    ax.plot(kv, vpock, color=GREY_DARK, lw=1.6)
    ax.set_ylabel("pocket voltage\n(V)", fontsize=8)
    ax.set_xlabel("Vd (V)")
    note(ax, [f"integral of Ey over {lab}"], 0.985, 0.08, ha="right", va="bottom", size=6.9)
    for ax in axf[:2]:
        ax.tick_params(labelbottom=False)

    fig.suptitle("F1: what releases the current after the Vg -2 V collapse (SiN strike B, FLOOXS 2D triangles, p 0.0016,"
                 " convFol 54680029 task 3; 28 V stress, lean mesh)", fontsize=11.5, x=0.01, y=0.995, ha="left",
                 va="top", color=RAD_LABEL)
    hv = [Line2D([], [], color=col, lw=2.2, marker="o", ms=5.5, mec="white") for col in COLS]
    nv = [f"Vd {vv:g} V: Id {id_at(vv):#.3g}" for vv in VPTS]
    fig.legend(hv, nv, loc="upper left", bbox_to_anchor=(0.01, 0.963), ncol=8, frameon=False, fontsize=8.0,
               handlelength=2.2, columnspacing=1.3, labelcolor=RAD_LABEL)
    fig.text(0.99, 0.935, "Id in mA/mm; shaded in (b)-(e): gate, field plate; dashed: strike centre y 0.60 µm; "
             "model output only, post-collapse current unconverged in p", fontsize=7.8, ha="right", va="top",
             color=RAD_LABEL)
    fig.tight_layout(rect=(0, 0, 1, 0.935))
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")

    # ---- the numbers behind the figure
    eq = np.array_equal(same[:, :2], d[:, :2])
    print(f"Id vs convChk 54639674 task 6 (no cuts): {len(same)} / {len(d)} points, identical: {eq}, "
          f"max |dId| {np.max(np.abs(same[:, 1] - d[:, 1])):.3g} mA/mm")
    print(f"fall: onset {f['onset']:.4f} V, peak {f['peak']:.4g}, v50 {f['v50']:.4f} V, floor {f['floor']:.4g} at "
          f"{f['vfloor']:.4f} V, depth {np.log10(f['peak'] / f['floor']):.4f} dec; sag {sag:.3f} dec; "
          f"floor -> 2 V +{rec:.3f} dec; Id(2 V) {i[-1]:.4g} vs p 0.00625 {ic2:.4g} (x{i[-1] / ic2:.2f})")
    print(f"fill-only ratchet, largest step-to-step relative fall: x0.016 {rat['IonAcceptor']:.3g}, "
          f"x0.008 {rat['IonAcceptor_x0.008']:.3g}")
    print(f"pocket integrals ({lab}): x0.016 {int16.min():.4g}-{int16.max():.4g}; x0.008 {int8[0]:.4g} -> "
          f"{int8[-1]:.4g} cm^-3 um")
    print("Vd(V)    Id        x0.008 int  n_min (y)          |Ey|max (y)        TeTrap max (y)   front  V_pocket")
    for vv in VPTS:
        k = int(np.argmin(abs(kv - vv)))
        e, t = cut(vv, "Ey"), cut(vv, "TeTrap")
        je, jt = int(np.argmax(np.where(nw, np.abs(e), 0))), int(np.argmax(np.where(nw, t, 0)))
        print(f"{vv:<8.5g} {id_at(vv):<9.4g} {int8[k]:<11.4g} {nmin[k]:.3g} ({ynmin[k]:.3f})   "
              f"{abs(e[je]):.3g} ({y[je]:.3f})   {t[jt]:6.0f} ({y[jt]:.3f})    {front[k]:.3f}  {vpock[k]:.3f}")
    print(f"peak Te column of the IdVd file at 2 V: {d[-1, IDVD['te']]:.0f} K (whole device); TeTrap max of the "
          f"x 0.016 / x 0.008 cuts at 2 V: {cut(kv[-1], 'TeTrap').max():.0f} / {cut(kv[-1], 'TeTrap_x0.008').max():.0f} K")
    k0 = int(np.argmin(abs(kv - f["vfloor"])))
    print(f"pocket voltage slope floor -> 2 V: {(vpock[-1] - vpock[k0]) / (kv[-1] - kv[k0]):.3f} V/V")
    print("fill-front advances after v50 + 0.05 V (Vd: front y, Id step before -> at -> lowest Id in the next 0.1 V, "
          "n_min before -> after):")
    for k in adv:
        w = (kv >= kv[k]) & (kv <= kv[k] + 0.1)
        print(f"  {kv[k]:.5f} V: y {front[k - 1]:.3f} -> {front[k]:.3f}; Id {i[k]:.4g} -> {i[k + 1]:.4g} -> "
              f"{i[1:][w].min():.4g}; n_min {nmin[k - 1]:.3g} -> {nmin[k]:.3g}")
    falls = int(np.sum(np.diff(i[v >= f["vfloor"]]) < 0))
    print(f"steps that fall after the floor: {falls} of {int(np.sum(v >= f['vfloor'])) - 1}")


if __name__ == "__main__":
    main(*cli(__doc__, 0))
