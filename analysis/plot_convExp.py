"""Exponent scan of the damage law (convExp 54642442, 2026-12-08; the SISPAD 2027 plan): Id-Vd at Vg +1 V for the damage
law N = base (E/5e5)^m at m = 2 / 4 / 6, for the band (damM) and the field-scaled strike B (gaussFieldMF; y 0.60 um,
sigma 0.03 um). At each m the bases are refitted so the SiN placed-damage peaks stay at their m = 4 values
(band 1.817e18, B 1.339e19 cm^-3 in GaN); HighK then gets (E_HighK / E_SiN)^m times SiN (kb/model/damage-model.md,
"Exponent scan"; the B refit is approximate, so the run summaries' placed peaks are printed against m = 4).
FLOOXS 2D, triangles, lean c3d mesh, 28 V stress states, p 0.0016 (0.00625 V steps x 4 fill passes), to 4 V.
m = 4 rows are existing runs: SiN B pConv 54551690 task 8, HighK B convBatch 54566907 task 17 (same protocol); the
band-only rows costLeanLoad 54341307 tasks 0 and 6 (0.1 V steps, p 0.025; the no-strike band does not depend on p,
kb/results/p-convergence.md). Pre-irradiation: r3dG1 54379369 tasks 0 (SiN) and 1 (HighK), 0.25 V steps.
Panels: SiN band + B (linear and log), HighK band + B, each band alone, and the loss vs pre at 2 V against m.
Colour runs light (m 2) to dark (m 6) in every panel; the dashed grey curve is the deck's pre curve. Dots mark the
start and end of each drop by the 8 mA/mm hyst rule on the native grid. Model output only.
usage: python3 analysis/plot_convExp.py [out.png]
    (default figures/rad/fpfix/convexp.png)"""
import glob
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, "analysis")
from common import (DECK_COL, GREY_REF, GRID_LIGHT, RAD_EDGE, RAD_LABEL, RAD_TICK, axes_rc, cli, drop_episodes,  # noqa: E402
                    read_csv, seq_cmap)

CE, PCV, CB, LEAN, G1 = ("results/20261208_convExp", "results/20261207_pConv", "results/20261207_convBatch",
                         "results/20261205_costLeanLoad", "results/20261205_r3dG1")
VMAX = 4.0
MS = (2, 4, 6)
# (deck, damage) -> {m: (run dir, label)}
RUNS = {
    ("sin", "B"): {2: (CE, "conv_exp_m2_sin_c3d_B"), 4: (PCV, "pconv_dv0.00625_f4_sin_c3d_B"),
                   6: (CE, "conv_exp_m6_sin_c3d_B")},
    ("hk", "B"): {2: (CE, "conv_exp_m2_hk_c3d_B"), 4: (CB, "conv_hk_dv0.00625_hk_c3d_B"),
                  6: (CE, "conv_exp_m6_hk_c3d_B")},
    ("sin", "N0"): {2: (CE, "conv_exp_m2_sin_c3d_N0"), 4: (LEAN, "cost_lean_sin_c3d_d2e17_b8e17_N0"),
                    6: (CE, "conv_exp_m6_sin_c3d_N0")},
    ("hk", "N0"): {2: (CE, "conv_exp_m2_hk_c3d_N0"), 4: (LEAN, "cost_lean_hk_c3d_d2e17_b8e17_N0"),
                   6: (CE, "conv_exp_m6_hk_c3d_N0")},
}
PRE = {"sin": (G1, "r3dg1_sin_pre"), "hk": (G1, "r3dg1_hk_pre")}
DECK = {"sin": "SiN", "hk": "HfO2 (HighK)"}


def load(run, label):
    g = sorted(glob.glob(f"{run}/task_*/{label}_IdVd.csv"))
    if not g:
        return None
    d = read_csv(g[0])
    return d[d[:, 0] <= VMAX + 1e-9]


def colour(m):
    """Light (m 2) to dark (m 6) on the shared one-hue blue ramp, skipping its palest steps."""
    return seq_cmap()(0.4 + 0.3 * MS.index(m))


def fall(d):
    """Drawdown (largest fall from the running maximum), onset (Vd of the peak before it), peak, floor, Vd of the
    floor and depth log10(peak / floor); None if the curve never falls."""
    v, i = d[:, 0], d[:, 1]
    dd = np.maximum.accumulate(i) - i
    k = int(np.argmax(dd))
    if dd[k] <= 0:
        return None
    pk = int(np.argmax(i[:k + 1]))
    return dict(dd=float(dd[k]), onset=v[pk], peak=i[pk], floor=i[k], vfloor=v[k], depth=float(np.log10(i[pk] / i[k])))


def subgrid(d):
    """The points on the 0.1 V grid (for the hyst rule, whose per-step thresholds scale with the step)."""
    return d[np.isclose(d[:, 0] * 10, np.round(d[:, 0] * 10), atol=1e-6)]


def hyst(d):
    return [(d[a, 0], d[b, 0], d[a, 1], d[b, 1]) for a, b in drop_episodes(d[:, 0], d[:, 1], 8.0, "hyst")]


def peaks(run, label):
    """Placed-damage peaks from the run summary (cm^-3): the field-scaled strike alone ("gaussF damage ... peak"), the
    total in GaN (peakN(GaN)) and the total in the AlGaN barrier (peakN(AlGaN); the refit does not hold it, and below
    5e17 it shows the uniform dam2 site under the gate instead); None where the summary has no such line."""
    g = sorted(glob.glob(f"{run}/task_*/{label}_summary.txt"))
    if not g:
        return None, None, None
    txt = open(g[0]).read()
    gf = re.search(r"gaussF damage times .*?peak ([0-9.eE+-]+)", txt)
    pn = re.search(r"peakN\(GaN\)=([0-9.eE+-]+)", txt)
    pa = re.search(r"peakN\(AlGaN\)=([0-9.eE+-]+)", txt)
    return tuple(float(x.group(1)) if x else None for x in (gf, pn, pa))


def at(d, v, col=1):
    return float(np.interp(v, d[:, 0], d[:, col]))


def style(ax, title, log=False):
    ax.set_title(title, fontsize=10, loc="left", color=RAD_LABEL)
    ax.set_xlim(0, VMAX)
    ax.grid(color=GRID_LIGHT, lw=0.8)
    ax.set_xlabel("Vd (V)")
    ax.set_ylabel("Id at Vg +1 V (mA/mm)" + ("  (log)" if log else ""))
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def note(ax, lines, x0=0.03, y0=0.97, ha="left", dy=0.068):
    """Per-m text lines (monospace, so the columns line up), coloured by m (0: header or footnote), from (x0, y0)
    in axes fractions downward."""
    for k, (m, txt) in enumerate(lines):
        ax.text(x0, y0 - dy * k, txt, transform=ax.transAxes, fontsize=7.6, va="top", ha=ha,
                family="DejaVu Sans Mono", color=colour(m) if m else RAD_LABEL)


def main(out="figures/rad/fpfix/convexp.png"):
    plt.rcParams.update(axes_rc(9, RAD_LABEL, RAD_EDGE, RAD_TICK, {"font.family": "DejaVu Sans"}))
    pre = {k: load(*v) for k, v in PRE.items()}
    cur = {key: {m: load(*src) for m, src in ms.items()} for key, ms in RUNS.items()}
    for key, ms in cur.items():
        for m, d in ms.items():
            if d is None:
                print(f"missing: {RUNS[key][m]}")
    fig, axs = plt.subplots(2, 3, figsize=(15.5, 8.8))

    def curves(ax, key, log=False):
        """The deck's pre curve (dashed) and the three m; on a log axis the zero-current points are left out."""
        deck = key[0]
        ymax = 0.0
        for m, d in [(None, pre[deck])] + [(m, cur[key][m]) for m in MS]:
            if d is None:
                continue
            ymax = max(ymax, d[:, 1].max())
            dd = d[d[:, 1] > 0] if log else d
            if m is None:
                ax.plot(dd[:, 0], dd[:, 1], color=GREY_REF, lw=1.7, ls=(0, (4, 2.5)), zorder=1)
                continue
            ax.plot(dd[:, 0], dd[:, 1], color=colour(m), lw=2.0, zorder=3)
            for a, b, ia, ib in hyst(d):
                ax.plot([a, b], [ia, ib], "o", ms=4.5, color=colour(m), mec="white", mew=0.8, zorder=5)
        if not log:
            ax.set_ylim(0, ymax * 1.08)

    def loss_lines(deck, dam, te=False):
        """Header plus one line per m: drop or none, loss vs pre at 1 / 2 / 4 V (and peak Te at 2 V)."""
        out = [(0, "m  drop  loss vs pre, 1 / 2 / 4 V" + ("   Te 2 V" if te else ""))]
        for m in MS:
            d, p = cur[(deck, dam)][m], pre[deck]
            loss = " / ".join(f"{100 * (1 - at(d, v) / at(p, v)):4.1f}" for v in (1, 2, 4))
            out.append((m, f"{m}  {'none' if fall(d) is None else 'yes '}  {loss} %" +
                        (f"   {at(d, 2.0, 3):4.0f} K" if te else "")))
        return out

    # (a) SiN band + B, linear; the numbers sit below the pre curve, above the collapsed currents
    ax = axs[0, 0]
    curves(ax, ("sin", "B"))
    style(ax, "SiN, band + strike B")
    lines = [(0, "m  onset    fall    depth*    Id 2 V   Te 2 V")]
    for m in MS:
        d = cur[("sin", "B")][m]
        f = fall(d)
        lines.append((m, f"{m}  {f['onset']:.3f} V  {f['dd']:5.1f}  {f['depth']:.2f} dec  {at(d, 2):6.3g}   "
                         f"{at(d, 2.0, 3):4.0f} K"))
    lines += [(0, "fall = drawdown (mA/mm); onset = peak before it"),
              (0, "* depth at p 0.0016 is an upper bound"),
              (0, "Id and Te at 2 V (after the fall): not converged in p")]
    note(ax, lines, x0=0.98, y0=0.44, ha="right", dy=0.058)
    # (b) HfO2 band + B, linear; numbers under the m 2 plateau
    ax = axs[0, 1]
    curves(ax, ("hk", "B"))
    style(ax, "HfO2, band + strike B")
    note(ax, loss_lines("hk", "B", te=True) +
         [(0, "m 2 is the only hot HfO2 curve: its p and element-type"), (0, "dependence is untested")],
         x0=0.98, y0=0.34, ha="right", dy=0.058)
    # (c) SiN band + B, log
    ax = axs[0, 2]
    curves(ax, ("sin", "B"), log=True)
    ax.set_yscale("log")
    ax.set_ylim(5e-4, 3e3)
    style(ax, "SiN, band + strike B (log scale)", log=True)
    # (d), (e) the bands alone
    for ax, deck in ((axs[1, 0], "sin"), (axs[1, 1], "hk")):
        curves(ax, (deck, "N0"))
        style(ax, f"{DECK[deck].split(' ')[0]}, band only (no strike)")
        note(ax, loss_lines(deck, "N0"))
        ax.text(0.98, 0.04, "m 4: 0.1 V steps (the band\nalone does not depend on p)", transform=ax.transAxes,
                fontsize=7.6, ha="right", va="bottom", color=RAD_LABEL)
    # (f) loss at 2 V against m (the current after a full collapse is quoted only to 2 V)
    ax = axs[1, 2]
    for (deck, dam), ls, mk in ((("sin", "B"), "-", "o"), (("hk", "B"), "-", "s"), (("sin", "N0"), (0, (4, 2.2)), "o"),
                                (("hk", "N0"), (0, (4, 2.2)), "s")):
        col = DECK_COL["highk" if deck == "hk" else "sin"]
        pts = [(m, 100 * (1 - at(cur[(deck, dam)][m], 2.0) / at(pre[deck], 2.0))) for m in MS
               if cur[(deck, dam)][m] is not None]
        x, y = zip(*pts)
        lab = f"{DECK[deck].split(' ')[0]} {'band + B' if dam == 'B' else 'band only'}"
        # band + B on top: at m 4 and 6 the HfO2 band + B points sit between the two band-only points
        z = 4 if dam == "B" else 3
        ax.plot(x, y, ls=ls, color=col, lw=1.8, label=lab, zorder=z)
        ax.plot(x, y, mk, ms=5.5, color=col, mfc=col if dam == "B" else "white", mec=col, mew=1.3, zorder=z + 2)
        for xi, yi in pts if dam == "B" else []:   # the band-only values are in panels (d) and (e)
            if yi < 20:   # HfO2 band + B at m 4 / 6: raised with a leader, clear of the band-only points
                ax.annotate(f"{yi:.1f}", (xi, yi), textcoords="offset points", xytext=(0, 26), ha="center",
                            fontsize=7.2, color=col, arrowprops=dict(arrowstyle="-", color=col, lw=0.7))
            else:
                ax.annotate(f"{yi:.1f}", (xi, yi), textcoords="offset points", xytext=(0, 7), ha="center",
                            fontsize=7.2, color=col)
    ax.set_ylim(0, 108)
    ax.set_xlim(1.5, 6.5)
    ax.set_xticks(MS)
    ax.set_xticklabels(["2", "4 (existing runs)", "6"])
    ax.set_xlabel("damage-law exponent m")
    ax.set_ylabel("loss vs pre at Vd 2 V (%)")
    ax.set_title("Current loss at 2 V against m", fontsize=10, loc="left", color=RAD_LABEL)
    ax.text(0.98, 0.40, "open markers: band only\n(values in the two panels at left)", transform=ax.transAxes,
            fontsize=7.6, ha="right", va="bottom", color=RAD_LABEL)
    ax.grid(color=GRID_LIGHT, lw=0.8)
    ax.legend(fontsize=7.8, frameon=False, loc="center right", bbox_to_anchor=(1.0, 0.62))
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    fig.suptitle("Damage-law exponent m = 2 / 4 / 6 (FLOOXS 2D, triangles, lean mesh, 28 V stress, p 0.0016, Vg +1 V; "
                 "convExp 54642442). Bases refitted to the m = 4 SiN peaks in GaN:\nband held exactly, strike B "
                 "missed by -8% (m 2) / +14% (m 6); the AlGaN barrier peaks are not held (SiN band + B -20% / +34%)",
                 fontsize=10.5, x=0.01, y=0.995, ha="left", va="top", color=RAD_LABEL)
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], color=colour(m), lw=2.4) for m in MS]
    names = ["m 2", "m 4 (pConv 8, convBatch 17, costLeanLoad 0 / 6)", "m 6"]
    handles.append(Line2D([], [], color=GREY_REF, lw=1.8, ls=(0, (4, 2.5))))
    names.append("pre-irradiation (r3dG1 0 / 1)")
    handles.append(Line2D([], [], ls="none", marker="o", ms=4.5, color=RAD_LABEL, mec="white"))
    names.append("start / end of a drop (8 mA/mm hyst rule, native grid)")
    fig.legend(handles, names, loc="upper left", bbox_to_anchor=(0.01, 0.945), ncol=5, frameon=False, fontsize=8.5,
               handlelength=2.6, columnspacing=1.6)
    fig.tight_layout(rect=(0, 0, 1, 0.925))
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")

    # the placed peaks (the refit check: SiN held at m = 4) and the SiN/HighK ratios
    for dam in ("B", "N0"):
        pk = {(deck, m): peaks(*RUNS[(deck, dam)][m]) for deck in ("sin", "hk") for m in MS}
        for m in MS:
            (sg, sn, sa), (hg, hn, ha) = pk[("sin", m)], pk[("hk", m)]
            ref = pk[("sin", 4)]
            txt = f"m{m} {dam}: SiN peakN(GaN) {sn:.4g} ({100 * (sn / ref[1] - 1):+.1f}% vs m 4)"
            if sg is not None:
                txt += f", SiN strike peak {sg:.4g} ({100 * (sg / ref[0] - 1):+.1f}%), SiN/HighK strike {sg / hg:.2f}"
            print(txt + f"; HighK peakN(GaN) {hn:.4g}, SiN/HighK peakN {sn / hn:.2f}; peakN(AlGaN) SiN {sa:.4g} "
                        f"({100 * (sa / ref[2] - 1):+.1f}% vs m 4), HighK {ha:.4g}" +
                  (" (the dam2 site; the field damage is lower)" if abs(ha - 5e17) < 1e12 else ""))
    # the numbers behind the figure
    for (deck, dam), ms in cur.items():
        for m, d in ms.items():
            if d is None:
                continue
            p = pre[deck]
            f = fall(d)
            fs = (f"DD {f['dd']:.1f}, onset {f['onset']:.4f} V, peak {f['peak']:.4g}, floor {f['floor']:.3g} @ "
                  f"{f['vfloor']:.3f} V, depth {f['depth']:.2f} dec") if f else "no fall (DD 0)"
            hn = "; ".join(f"{a:.4g}-{b:.4g} V ({ia - ib:.1f})" for a, b, ia, ib in hyst(d)) or "none"
            hs = "; ".join(f"{a:.4g}-{b:.4g} V ({ia - ib:.1f})" for a, b, ia, ib in hyst(subgrid(d))) or "none"
            ids = " / ".join(f"{at(d, v):.4g}" for v in (0.5, 1, 2, 4))
            loss = " / ".join(f"{100 * (1 - at(d, v) / at(p, v)):.1f}%" for v in (1, 2, 4))
            te = " / ".join(f"{at(d, v, 3):.0f}" for v in (2, 4))
            print(f"m{m} {deck} {dam}: {fs}; hyst native {hn}, sub-grid {hs}; Id 0.5/1/2/4 V {ids}; "
                  f"loss vs pre 1/2/4 V {loss}; peak Te 2/4 V {te} K")


if __name__ == "__main__":
    main(*cli(__doc__, 0))
