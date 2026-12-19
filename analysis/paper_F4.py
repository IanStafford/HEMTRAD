"""SISPAD 2027 figure F4: the strike model at the converged protocol. Id-Vd after the 28 V stress, SiN band 2e17 + B
(collapses near 0.4 V) against HfO2 with the same damage (no drop), with the band alone (N0) and the pre-irradiation
curves as references, at Vgs -2 V (a, the measured-collapse bias; Ian 2026-12-15) and Vgs +1 V (b). Log Id axis, 0-2 V. Model output only (no measured data).

usage: python3 analysis/paper_F4.py [outdir]
    outdir  output folder (default ~/HEMT-paper-draft/sispad2027/figs, paperstyle.OUT); writes paper_F4.pdf and a
            600 dpi paper_F4.png there

p = Vd_step / fillIters (4 fill passes in every run here, so a label "dvX" is p X/4). T = triangles (FLOOXS 2D,
`init`); R = rectangles (the second implementation, 2D init_2d=quad; labels "q_" + the T label). Lean c3d mesh, 28 V
stress states, field-scaled damage m = 4 (kb/results/p-convergence.md sections 3, 7, 12; kb/model/damage-model.md).
Files are <label>_IdVd.csv (columns Vd, Id_dev, Id_ext, peak Te), found by glob through plot_convFol.load.
  Vgs +1 V
    SiN B   p 0.00078  T convBatch 54566907 task 3   results/20261207_convBatch       conv_lim_dv0.003125_sin_c3d_B
                       R r3dBatchQ 54567288 task 3   results/fangs_r3d/20261207_r3dBatchQ  q_conv_lim_dv0.003125_sin_c3d_B
    HfO2 B  p 0.0016   T convBatch task 17 (conv_hk_dv0.00625_hk_c3d_B); R r3dBatchQ task 8 (q_ copy)
    SiN N0  T p 0.00625  vdStep 54545785 task 5 (results/20261207_vdStep, vdstep_dv025_sin_c3d_d2e17_b8e17_N0; the
                       costLeanLoad 0 levers with Vd_step 0.025, to 6 V); checked against costLeanLoad 54341307 task 0
                       (T, p 0.025, cost_lean_sin_c3d_d2e17_b8e17_N0); R p 0.0016: r3dPquad 54551704 task 14
                       (results/fangs_r3d/20261207_r3dPquad, pq_dv0.00625_f4_N0; numbers only)
    HfO2 N0 T p 0.0016: hkN0p 56037862 task 0 (results/20261219_hkN0p, hkN0_vg1_dv0.00625; convChk's HighK c3d
                       N0 levers at +1 V, to 4 V); equal to the fixed-pass costLeanLoad 54341307 task 6 (p 0.025,
                       cost_lean_hk_c3d_d2e17_b8e17_N0) on its 0.1 V points; no R
    pre     T only, 0.25 V steps: r3dG1 54379369 tasks 0-1 (results/20261205_r3dG1, r3dg1_{sin,hk}_pre); no R pre
  Vgs -2 V
    SiN B   p 0.00078  T convFol 54680029 task 0 (results/20261208_convFol, conv_vgm2_dv0.003125_sin_c3d_B; to 2 V)
                       R r3dFolQ 54680074 task 0 (results/fangs_r3d/20261208_r3dFolQ, q_ copy; to 2 V)
    HfO2 B  p 0.0016   T convChk 54639674 task 8 (results/20261208_convChk, conv_vgm2_dv0.00625_hk_c3d_B)
                       R r3dChkQ 54639706 task 11 (results/fangs_r3d/20261208_r3dChkQ, q_ copy)
    N0, pre p 0.00625  T convChk tasks 11 / 13 (SiN / HfO2 N0) and 9 / 10 (SiN / HfO2 pre)
                       R r3dChkQ tasks 14 / 16 and 12 / 13 (numbers only)
Damage: N0 = band 2e17 (field-scaled, damPeak at 5e5 V/cm), no strike; B = N0 + strike at y 0.60 um (sigma 0.03 um,
base 3.2e18); every damaged case also carries the dam2 gate site (5e17), surfCharge -4e11 and the 28 V stress state.
In 2D the strike is uniform along the gate width: it stands for damage that crosses the width at near-full strength
(width-spanning, or overlapping strikes), not one ion track (plan decision 1, L3).

Draws two log-Id panels sharing y, 0-2 V: SiN B and HfO2 B on T (solid) and R (dashed); the references on T only, in
neutral grey (REF), drawn over the HfO2 B line so they stay visible where they overlap it: N0 (SiN and HfO2) as
dotted lines, pre (SiN and HfO2) as open circles at the 0.25 V points (the +1 V pre runs were computed only there; at
-2 V the same 0.25 V points of the finer run are marked). Direct labels for SiN + B and for the bundle that never
drops (HfO2 + B, N0 of both decks, pre). The region after the SiN fall (from the first point below 1% of the peak on
either element type, below 10 mA/mm) is shaded, and each SiN B curve is faded below 1% of its own peak: the depth,
the floor and the current after the fall are not converged in p and differ between T and R (bounds only); the fall
voltage and fall size are converged. Prints the numbers the figure and caption use: onset, v50, DD, floor and depth
(to the floor within 2 V, and at 1 V) for SiN B on T and R at each bias; SiN B against SiN N0 before the fall;
HfO2 B drawdown to 4 V and loss against HfO2 pre at 1, 2 and 4 V; the spread of the no-drop bundle in decades; N0
against pre; T-R agreement of the references; the vdStep N0 against costLeanLoad 0; each checked against
p-convergence.md.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.ticker import LogLocator, LogFormatterMathtext, NullLocator

from common import cli, IDVD
from paperstyle import WIDE, HFO2, SIN, REF, INK, INK2, GRID, LS_T, LS_R, OUT, letter, grid, save
from plot_convFol import load, fall, at

CB, QB = "results/20261207_convBatch", "results/fangs_r3d/20261207_r3dBatchQ"
LEAN, QUAD, G1 = "results/20261205_costLeanLoad", "results/fangs_r3d/20261207_r3dPquad", "results/20261205_r3dG1"
VDS = "results/20261207_vdStep"
HKN0P = "results/20261219_hkN0p"
CF, FQ = "results/20261208_convFol", "results/fangs_r3d/20261208_r3dFolQ"
CC, CQ = "results/20261208_convChk", "results/fangs_r3d/20261208_r3dChkQ"

# bias -> case -> element -> (run dir, label)
RUNS = {
    "+1": dict(
        sinB={"T": (CB, "conv_lim_dv0.003125_sin_c3d_B"), "R": (QB, "q_conv_lim_dv0.003125_sin_c3d_B")},
        hkB={"T": (CB, "conv_hk_dv0.00625_hk_c3d_B"), "R": (QB, "q_conv_hk_dv0.00625_hk_c3d_B")},
        sinN0={"T": (VDS, "vdstep_dv025_sin_c3d_d2e17_b8e17_N0"), "R": (QUAD, "pq_dv0.00625_f4_N0")},
        hkN0={"T": (HKN0P, "hkN0_vg1_dv0.00625")},
        sinPre={"T": (G1, "r3dg1_sin_pre")}, hkPre={"T": (G1, "r3dg1_hk_pre")}),
    "-2": dict(
        sinB={"T": (CF, "conv_vgm2_dv0.003125_sin_c3d_B"), "R": (FQ, "q_conv_vgm2_dv0.003125_sin_c3d_B")},
        hkB={"T": (CC, "conv_vgm2_dv0.00625_hk_c3d_B"), "R": (CQ, "q_conv_vgm2_dv0.00625_hk_c3d_B")},
        sinN0={"T": (CC, "conv_vgm2_dv0.025_sin_c3d_N0"), "R": (CQ, "q_conv_vgm2_dv0.025_sin_c3d_N0")},
        hkN0={"T": (CC, "conv_vgm2_dv0.025_hk_c3d_N0"), "R": (CQ, "q_conv_vgm2_dv0.025_hk_c3d_N0")},
        sinPre={"T": (CC, "conv_vgm2_dv0.025_sin_pre"), "R": (CQ, "q_conv_vgm2_dv0.025_sin_pre")},
        hkPre={"T": (CC, "conv_vgm2_dv0.025_hk_pre"), "R": (CQ, "q_conv_vgm2_dv0.025_hk_pre")}),
}
# values in kb/results/p-convergence.md (sections 3, 7 and 12) for the check: bias -> element -> quantity
KB = {
    "+1": {"T": dict(dd=92.6, onset=0.397, depth=2.96), "R": dict(dd=91.1, onset=0.378, depth=4.42),
           "hk_loss": {1.0: 9.4, 2.0: 9.1, 4.0: 13.9}},
    "-2": {"T": dict(dd=79.61, onset=0.4531, v50=0.4763, depth=3.724),
           "R": dict(dd=78.75, onset=0.4406, v50=0.4575, depth=5.253),
           "hk_loss": {1.0: 10.95, 2.0: 11.00, 4.0: 10.82}},
}
XMAX = 2.0                 # the current after a full collapse is quoted only to 2 V
YLIM = (1e-4, 3e3)         # mA/mm
SHADE_TOP = 10.0           # mA/mm: top of the not-converged box
LW_B, LW_REF = 1.3, 1.0
LS_N0 = (0, (1, 1.6))      # band alone: grey dotted
PRE_MK = dict(ls="none", marker="o", ms=2.6, mfc="none", mew=0.7, color=REF)   # pre: grey open circles
FADE = 0.6                 # alpha of the SiN B curves below 1% of their peak (not converged)


def curves(bias):
    return {case: {el: load(*src) for el, src in els.items()} for case, els in RUNS[bias].items()}


def vi(d):
    """Vd, Id up to XMAX with Id > 0 (log axis)."""
    v, i = d[:, IDVD["vd"]], d[:, IDVD["id_dev"]]
    k = (v <= XMAX + 1e-9) & (i > 0)
    return v[k], i[k]


def below(d, frac=0.01):
    """First Vd after the peak where Id falls below frac x peak (the start of the shaded region)."""
    v, i = d[:, IDVD["vd"]], d[:, IDVD["id_dev"]]
    pk = int(np.argmax(i[v <= 1.0]))
    k = pk + int(np.argmax(i[pk:] < frac * i[pk]))
    return float(v[k])


def check(name, got, want, tol):
    flag = "ok" if abs(got - want) <= tol else "MISMATCH"
    return f"{name} {got:.4g} (KB {want:g}, {flag})"


def numbers(bias, c):
    """Print the numbers behind panel (a) or (b) and return the SiN B metrics by element."""
    print(f"\n=== Vgs {bias} V ===")
    out = {}
    for el in ("T", "R"):
        d = c["sinB"][el]
        f = fall(d)
        id1 = at(d, 1.0)
        f["depth1"] = float(np.log10(f["peak"] / id1))
        f["below"] = below(d)
        out[el] = f
        kb = KB[bias][el]
        parts = [check("onset", f["onset"], kb["onset"], 0.0006), check("DD", f["dd"], kb["dd"], 0.06),
                 check("depth", f["depth"], kb["depth"], 0.006)]
        if "v50" in kb:
            parts.append(check("v50", f["v50"], kb["v50"], 0.0006))
        print(f"SiN B {el} (p 0.00078): peak {f['peak']:.2f} mA/mm at onset {f['onset']:.4f} V, v50 {f['v50']:.4f} V, "
              f"DD {f['dd']:.2f}, floor {f['floor']:.3g} @ {f['vfloor']:.4f} V, depth to floor {f['depth']:.3f} dec "
              f"(upper bound), Id(1 V) {id1:.3g} -> depth at 1 V {f['depth1']:.3f} dec, Id(2 V) {at(d, 2.0):.3g}; "
              f"< 1% of peak from {f['below']:.4f} V")
        print("   check: " + "; ".join(parts))
    print(f"SiN B T-R: onset {out['T']['onset']:.4f} / {out['R']['onset']:.4f} V, DD {out['T']['dd']:.1f} / "
          f"{out['R']['dd']:.1f}, depth bracket {out['T']['depth']:.2f}-{out['R']['depth']:.2f} dec (to floor), "
          f"{out['T']['depth1']:.2f}-{out['R']['depth1']:.2f} dec at 1 V")
    for el in ("T", "R"):
        n0 = c["sinN0"][el]
        print(f"SiN B / SiN N0 {el} before the fall at 0.1 / 0.2 / 0.3 V: " +
              " / ".join(f"{at(c['sinB'][el], v) / at(n0, v):.3f}" for v in (0.1, 0.2, 0.3)))
    hpre = c["hkPre"]
    for el in ("T", "R"):
        d = c["hkB"][el]
        pre = hpre.get(el, hpre["T"])
        f = fall(d)
        dd = 0.0 if f is None else f["dd"]
        loss = {v: 100 * (1 - at(d, v) / at(pre, v)) for v in (1.0, 2.0, 4.0)}
        tag = "own pre" if el in hpre else "T pre (no R pre)"
        print(f"HfO2 B {el} (p 0.0016): DD {dd:.3g} mA/mm to {d[-1, IDVD['vd']]:g} V; "
              f"Id 1/2/4 V {at(d, 1):.1f} / {at(d, 2):.1f} / "
              f"{at(d, 4):.1f}; loss vs HfO2 pre ({tag}) " + ", ".join(
                  check(f"{v:g} V", loss[v], KB[bias]["hk_loss"][v], 0.06 if el == "T" else 0.15) for v in loss))
    t, r = c["hkB"]["T"], c["hkB"]["R"]
    vv = np.linspace(0.25, 4.0, 16)
    print(f"HfO2 B R vs T: max |R - T| over 0.25-4 V {max(abs(at(r, v) - at(t, v)) for v in vv):.2f} mA/mm, "
          f"max |R/T - 1| {100 * max(abs(at(r, v) / at(t, v) - 1) for v in vv):.2f}%")
    t, r = c["sinB"]["T"], c["sinB"]["R"]
    vv = np.linspace(0.05, 0.35, 7)
    print(f"SiN B R vs T before the fall (0.05-0.35 V): max |R/T - 1| "
          f"{100 * max(abs(at(r, v) / at(t, v) - 1) for v in vv):.2f}%")
    for deck in ("sin", "hk"):
        for el, d in c[f"{deck}N0"].items():
            pre = c[f"{deck}Pre"].get(el, c[f"{deck}Pre"]["T"])
            f = fall(d)
            print(f"{deck} N0 {el}: DD {0.0 if f is None else f['dd']:.3g}; loss vs {deck} pre at 1 / 2 / 4 V " +
                  " / ".join(f"{100 * (1 - at(d, v) / at(pre, v)):.2f}%" for v in (1.0, 2.0, 4.0)))
    for k in ("sinPre", "hkPre", "sinN0", "hkN0"):
        if "R" in c[k]:
            t, r = c[k]["T"], c[k]["R"]
            vv = np.linspace(0.25, 4.0, 16)
            dev = max(abs(at(r, v) / at(t, v) - 1) for v in vv)
            print(f"{k} R vs T: max |R/T - 1| over 0.25-4 V {100 * dev:.2f}%")
    bundle = [c["hkB"]["T"], c["hkB"]["R"], c["sinN0"]["T"], c["hkN0"]["T"], c["sinPre"]["T"], c["hkPre"]["T"]]
    vv = np.arange(0.25, XMAX + 1e-9, 0.25)
    spread = [np.log10(max(at(d, v) for d in bundle) / min(at(d, v) for d in bundle)) for v in vv]
    print("no-drop bundle (HfO2 B T+R, SiN N0, HfO2 N0, SiN pre, HfO2 pre; T) spread at the 0.25 V points to 2 V: "
          f"max {max(spread):.3f} dec (at {vv[int(np.argmax(spread))]:g} V)")
    sp, hp = c["sinPre"]["T"], c["hkPre"]["T"]
    print("SiN pre vs HfO2 pre (T) at 1 / 2 / 4 V: " +
          " / ".join(f"{at(sp, v):.1f} vs {at(hp, v):.1f}" for v in (1.0, 2.0, 4.0)))
    return out


def pre_points(d):
    """The pre curve's computed points on the 0.25 V grid (the +1 V runs have only these)."""
    v, i = vi(d)
    k = np.isclose(v / 0.25, np.round(v / 0.25), atol=1e-6) & (v > 0)
    return v[k], i[k]


def panel(ax, bias, c, m, first):
    x0 = min(m["T"]["below"], m["R"]["below"])
    for key, col in (("hkB", HFO2), ("sinB", SIN)):
        for el, ls in (("T", LS_T), ("R", LS_R)):
            v, i = vi(c[key][el])
            z = 4 if key == "sinB" else 3
            if key == "hkB":
                ax.plot(v, i, color=col, lw=LW_B, ls=ls, zorder=z)
                continue
            j = int(np.searchsorted(v, m[el]["below"]))   # dark down to 1% of the peak, faded below it
            ax.plot(v[:j + 1], i[:j + 1], color=col, lw=LW_B, ls=ls, zorder=z)
            ax.plot(v[j:], i[j:], color=col, lw=LW_B, ls=ls, zorder=z, alpha=FADE)
    # references (T only, grey), over the HfO2 B line so they show where they overlap it
    for key in ("sinN0", "hkN0"):
        v, i = vi(c[key]["T"])
        ax.plot(v, i, color=REF, lw=LW_REF, ls=LS_N0, zorder=5, dash_capstyle="round")
    for key in ("sinPre", "hkPre"):
        ax.plot(*pre_points(c[key]["T"]), zorder=5, clip_on=False, **PRE_MK)
    # the region where the SiN depth and current after the fall are not converged
    ax.add_patch(Rectangle((x0, YLIM[0]), XMAX - x0, SHADE_TOP - YLIM[0], facecolor=GRID, edgecolor="none",
                           alpha=0.75, zorder=1))
    ax.text(max(m["T"]["below"], m["R"]["below"]) + 0.035, SHADE_TOP * 0.62,
            "after the fall: depth and current\nnot converged (bounds only)", ha="left", va="top", fontsize=7,
            color=INK2, zorder=6, linespacing=1.15)
    # direct labels: the falling SiN curve, and the bundle of curves that never drop
    on = min(m["T"]["onset"], m["R"]["onset"])
    ax.text(on - 0.025, 3.0, "SiN + B", ha="right", va="center", fontsize=7.5, color=SIN, zorder=6)
    ax.text(XMAX - 0.04, 40, "HfO$_2$ + B, band alone N0 (SiN and HfO$_2$)\nand pre-irradiation overlap: no drop",
            ha="right", va="center", fontsize=7, color=INK2, zorder=6, linespacing=1.15)
    ax.set_yscale("log")
    ax.set_xlim(0, XMAX)
    ax.set_ylim(*YLIM)
    ax.yaxis.set_major_locator(LogLocator(base=10, numticks=12))
    ax.yaxis.set_major_formatter(LogFormatterMathtext())
    ax.yaxis.set_minor_locator(NullLocator())
    ax.tick_params(axis="y", labelsize=8)           # the decade exponents at about 5.6 pt
    ax.set_xticks([0, 0.5, 1.0, 1.5, 2.0], ["0", "0.5", "1", "1.5", "2"])
    grid(ax)
    ax.set_xlabel("Drain voltage $V_{DS}$ (V)")
    if first:
        ax.set_ylabel("Drain current $I_D$ (mA/mm)")
    else:
        ax.tick_params(labelleft=False)
    letter(ax, "a" if first else "b", x=-0.01, y=1.015)
    ax.text(0.0, 1.015, f"  $V_{{GS}}$ = {bias.replace('-', '−')} V", transform=ax.transAxes, ha="left",
            va="bottom", fontsize=8, color=INK)


def main(out=OUT):
    data = {b: curves(b) for b in RUNS}
    missing = [(b, k, e) for b, c in data.items() for k, els in c.items() for e, d in els.items() if d is None]
    if missing:
        raise SystemExit(f"missing curves: {missing}")
    met = {b: numbers(b, data[b]) for b in RUNS}
    # SiN N0 at +1 V: vdStep (p 0.00625) against the fixed-pass costLeanLoad 0 (p 0.025) on its 0.1 V points
    a, b = data["+1"]["sinN0"]["T"], load(LEAN, "cost_lean_sin_c3d_d2e17_b8e17_N0")
    vb = b[:, IDVD["vd"]]
    print(f"\nSiN N0 +1 V, vdStep (p 0.00625) vs costLeanLoad 0 (p 0.025), T, on the 0.1 V points to 4 V: max |diff| "
          f"{max(abs(at(a, v) - at(b, v)) for v in vb):.3f} mA/mm, max |ratio - 1| "
          f"{100 * max(abs(at(a, v) / at(b, v) - 1) for v in vb if v > 0):.3f}%")
    fig, axs = plt.subplots(1, 2, figsize=(WIDE, 2.9), sharey=True)
    for ax, b, first in zip(axs, ("-2", "+1"), (True, False)):     # Ian (2026-12-15): -2 V leads
        panel(ax, b, data[b], met[b], first)
    h = [Line2D([], [], color=SIN, lw=LW_B), Line2D([], [], color=HFO2, lw=LW_B),
         Line2D([], [], color=REF, lw=LW_REF, ls=LS_N0, dash_capstyle="round"), Line2D([], [], **PRE_MK),
         Line2D([], [], color=INK2, lw=LW_B, ls=LS_T), Line2D([], [], color=INK2, lw=LW_B, ls=LS_R)]
    names = ["SiN, band + strike B (p 0.78 mV)", "HfO$_2$, band + strike B (p 1.6 mV)",
             "band alone, N0 (SiN and HfO$_2$; T)", "pre-irradiation (SiN and HfO$_2$; T)", "T: triangles",
             "R: rectangles"]
    fig.legend(h, names, loc="upper center", ncol=3, handlelength=2.4, columnspacing=2.0, bbox_to_anchor=(0.5, 1.0))
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.145, top=0.80, wspace=0.07)
    save(fig, "paper_F4", out)

if __name__ == "__main__":
    main(*cli(__doc__, 0))
