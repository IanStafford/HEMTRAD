"""SISPAD 2027 figure F2: the stored 28 V stress field and the trap density placed from it, SiN against HfO2.
Model output only (no measured data).

usage: python3 analysis/paper_F2.py [outdir]
    outdir  output folder (default ~/HEMT-paper-draft/sispad2027/figs, paperstyle.OUT); writes paper_F2.pdf and a
            600 dpi paper_F2.png there

Reads the `<tag>_cuts.txt` files that drivers/radIV.tcl writes after placing the damage (print1d cuts along y of
Estress, EstressT, EstressNE, TrapN and IonAcceptor at x -0.04 / -0.01 / 0.001 / 0.016 um). Every curve uses the
x = 0.016 um row: GaN, 1 nm below the AlGaN/GaN interface (the 2DEG row). The format differs from the per-Vd
`_vdcuts.txt` files that analysis/vdcuts.py reads, so this script has its own small reader (read_cuts).
  lean mesh (the converged-protocol runs; FLOOXS 2D, triangles; damage m = 4, damEref 5e5 V/cm, damYmin 0.30 um):
    SiN  band 2e17 + strike B  pConv 54551690 task 8    results/20261207_pConv/task_8/pconv_dv0.00625_f4_sin_c3d_B_cuts.txt
    HfO2 band 2e17 + strike B  convBatch 54566907 task 17
                               results/20261207_convBatch/task_17/conv_hk_dv0.00625_hk_c3d_B_cuts.txt
    (strike B = damGaussF {0.60 0.0 0.03 3.2e18}, gaussFieldMF 4; both from the lean 28 V states cost_{sin,hk}_c3d;
     their I-V sweeps ran at p 0.0016, which does not touch the placed damage)
  library mesh (context): band 6e17 alone, fpFixScale28b 52585664 tasks 1 (SiN) and 3 (HfO2)
    results/20261124_fpFixScale28b/task_{1,3}/fpscale28_{sin,hk}_d6e17_cuts.txt (sweep p 0.025; HfO2 task 3 was
    cancelled at Vd 11 V in its sweep, after the damage and the cuts were written)
  The matching *_summary.txt files give the peakElat / peakN lines printed as a cross-check.

Draws (one column, 3.5 x 3.15 in, two stacked panels sharing y, with a schematic metal strip on top: T-gate foot
and head, field plate; the foot is shaded and the head's drain edge y 0.485 um dotted in both panels):
  (a) lateral stress field |dpsi/dy| (Estress) at Vgs -10 V, Vds 28 V from the stored states, SiN against HfO2; a thin
      line at strike B's centre (y 0.60 um) spans the two fields there;
  (b) placed trap density TrapN, band 2e17 + strike B on both decks (identical damage parameters), with the 6e17
      band alone on the library mesh as context in solid pale tints of the deck colours (no transparency in the
      PDF); strike B's centre marked.
Prints the numbers behind the figure: field peaks and their positions, the field at the head edge and at the gate
foot, the E^4 ratio, the density peaks and their SiN/HfO2 ratios, the band and strike terms rebuilt from the cut's own
field (checked against TrapN), and the integrated density along the row.
"""
import glob
import os
import re

import numpy as np
from matplotlib.gridspec import GridSpec
from matplotlib.legend_handler import HandlerTuple
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.ticker import MultipleLocator
import matplotlib.pyplot as plt
import matplotlib.transforms as mtransforms

from common import cli, GATE, FP
from paperstyle import COL, HFO2, SIN, INK2, MUTED, LS_T, OUT, letter, grid, save

XROW = 0.016          # cut row (um): GaN, 1 nm below the AlGaN/GaN interface
EREF, M = 5e5, 4.0     # damEref (V/cm) and the exponent of both terms
BAND_LEAN = 2e17       # damPeak of the band under strike B
STRIKE = (0.60, 0.0, 0.03, 3.2e18)   # damGaussF {y x sigma N}
YMIN_BAND = 0.30       # damYmin
HEAD = (-0.325, 0.485)  # T-gate head (the foot is common.GATE, the field plate common.FP)
XLIM = (-0.2, 1.2)
# solid tints instead of transparency (no /CA groups in the PDF): the deck colours at 0.32 and GRID at 0.55 on white
PALE = {"sin": "#EBC2B1", "hk": "#B6C7DF"}
FOOT_TINT = "#F0F0EC"

RUNS = {  # key: (glob, deck, description)
    "sin_B": ("results/20261207_pConv/task_8/*_cuts.txt", "sin", "pConv 8, lean, band 2e17 + B"),
    "hk_B": ("results/20261207_convBatch/task_17/*_cuts.txt", "hk", "convBatch 17, lean, band 2e17 + B"),
    "sin_6": ("results/20261124_fpFixScale28b/task_1/*_cuts.txt", "sin", "fpFixScale28b 1, library, band 6e17"),
    "hk_6": ("results/20261124_fpFixScale28b/task_3/*_cuts.txt", "hk", "fpFixScale28b 3, library, band 6e17"),
}
COLOR = {"sin": SIN, "hk": HFO2}
NAME = {"sin": "SiN", "hk": "HfO$_2$"}
PLAIN = {"sin": "SiN", "hk": "HfO2"}


def read_cuts(path):
    """{(field, x): array[[y, value], ...]} from a radIV <tag>_cuts.txt ('# <field> along y at x = <x>' blocks of
    '{ y value material }' rows)."""
    out, key, rows = {}, None, []
    for line in open(path):
        m = re.match(r"# (\S+) along y at x = (\S+)", line)
        if m:
            if key is not None and rows:
                out[key] = np.array(rows)
            key, rows = (m.group(1), round(float(m.group(2)), 4)), []
            continue
        p = line.strip().strip("{}").split()
        if len(p) >= 2:
            try:
                rows.append((float(p[0]), float(p[1])))
            except ValueError:
                pass
    if key is not None and rows:
        out[key] = np.array(rows)
    return out


def one(pattern):
    hits = sorted(glob.glob(pattern))
    if len(hits) != 1:
        raise SystemExit(f"expected one file for {pattern}, found {hits}")
    return hits[0]


def summary_lines(cutfile):
    s = cutfile.replace("_cuts.txt", "_summary.txt")
    if not os.path.exists(s):
        return []
    return [l.strip() for l in open(s) if "peakElat" in l or "peakN" in l or "gaussF damage" in l]


def peak(y, v, lo=-np.inf, hi=np.inf):
    sel = (y >= lo) & (y <= hi)
    i = np.flatnonzero(sel)[np.argmax(v[sel])]
    return v[i], y[i]


def rebuild(y, e, band):
    """Band and strike-B terms at XROW from the cut's own Estress (the law in drivers/radIV.tcl, damMax 1e20)."""
    s = (e / EREF) ** M
    b = np.where(y >= YMIN_BAND, np.minimum(1e20, band * s), 0.0)
    ys, xs, sig, n0 = STRIKE
    g = np.exp(-((y - ys) ** 2 + (XROW - xs) ** 2) / (2 * sig ** 2))
    return b, np.minimum(1e20, n0 * g * s)


def load():
    data = {}
    for k, (pat, deck, desc) in RUNS.items():
        f = one(pat)
        c = read_cuts(f)
        e, n = c[("Estress", XROW)], c[("TrapN", XROW)]
        if not np.allclose(e[:, 0], n[:, 0]):
            raise SystemExit(f"{f}: Estress and TrapN cuts are on different y points")
        data[k] = dict(file=f, deck=deck, desc=desc, y=e[:, 0], E=e[:, 1], N=n[:, 1])
    return data


def report(d):
    print("F2 numbers (cut row x = %.3f um, GaN; field at Vgs -10 V, Vds 28 V; damage m = 4)" % XROW)
    for k, r in d.items():
        print(f"  {k:6s} {r['desc']}: {r['file']}")
        for l in summary_lines(r["file"]):
            print("         summary:", l)
    print("\n(a) lateral stress field |Ey| (V/cm)")
    pk = {}
    for k in ("sin_B", "hk_B", "sin_6", "hk_6"):
        r = d[k]
        ep, yp = peak(r["y"], r["E"], 0.3, 1.5)
        ef, yf = peak(r["y"], r["E"], 0.0, 0.3)
        e485 = np.interp(0.485, r["y"], r["E"])
        e60 = np.interp(0.60, r["y"], r["E"])
        integ = np.trapezoid(r["E"], r["y"] * 1e-4)
        pk[k] = (ep, yp)
        print(f"  {k:6s} peak {ep:.3e} at y {yp:.4f}; at 0.485 {e485:.3e}; at 0.60 (B) {e60:.3e}; "
              f"gate-foot peak {ef:.3e} at {yf:.4f}; integral of |Ey| over the row {integ:.1f} V")
    for mesh, a, b in (("lean", "sin_B", "hk_B"), ("library", "sin_6", "hk_6")):
        ra = pk[a][0] / pk[b][0]
        print(f"  {mesh}: SiN/HfO2 peak field {ra:.3f}, (ratio)^4 = {ra ** 4:.2f}")
    rb = (np.interp(STRIKE[0], d["sin_B"]["y"], d["sin_B"]["E"]) /
          np.interp(STRIKE[0], d["hk_B"]["y"], d["hk_B"]["E"]))
    print(f"  lean, at strike B's centre (y {STRIKE[0]:.2f}): SiN/HfO2 field {rb:.3f}, (ratio)^4 = {rb ** 4:.2f}")
    print("  KB (kb/results/see-plan.md, fxSeeMap28 snapshots): 8.8e5 vs 5.1e5 V/cm at the head edge")
    print("\n(b) placed trap density TrapN (cm^-3)")
    for k in ("sin_B", "hk_B", "sin_6", "hk_6"):
        r = d[k]
        npk, yp = peak(r["y"], r["N"])
        tot = np.trapezoid(r["N"], r["y"] * 1e-4)
        print(f"  {k:6s} peak {npk:.3e} at y {yp:.4f}; integral along the row {tot:.3e} cm^-2")
    rs = peak(d["sin_B"]["y"], d["sin_B"]["N"])[0] / peak(d["hk_B"]["y"], d["hk_B"]["N"])[0]
    r6 = peak(d["sin_6"]["y"], d["sin_6"]["N"])[0] / peak(d["hk_6"]["y"], d["hk_6"]["N"])[0]
    i_b = np.trapezoid(d["sin_B"]["N"], d["sin_B"]["y"]) / np.trapezoid(d["hk_B"]["N"], d["hk_B"]["y"])
    i_6 = np.trapezoid(d["sin_6"]["N"], d["sin_6"]["y"]) / np.trapezoid(d["hk_6"]["N"], d["hk_6"]["y"])
    print(f"  SiN/HfO2 peak ratio: band 2e17 + B {rs:.2f}; band 6e17 alone {r6:.2f}")
    print(f"  SiN/HfO2 integrated ratio along the row: band 2e17 + B {i_b:.2f}; band 6e17 alone {i_6:.2f}")
    terms = {}
    for k in ("sin_B", "hk_B"):
        r = d[k]
        b, s = rebuild(r["y"], r["E"], BAND_LEAN)
        m = r["N"] > 1e15
        err = np.max(np.abs(b + s - r["N"])[m] / r["N"][m])
        terms[k] = (b.max(), s.max())
        print(f"  {k:6s} rebuilt from the cut field: band term peak {b.max():.3e}, strike-B term peak {s.max():.3e}; "
              f"max |rebuilt - TrapN|/TrapN {err:.1e} (where TrapN > 1e15)")
    print(f"  SiN/HfO2 term ratios: band {terms['sin_B'][0] / terms['hk_B'][0]:.2f}, "
          f"strike B {terms['sin_B'][1] / terms['hk_B'][1]:.2f}  (KB: about 9 and 5.2 from the GaN peaks)")
    return rs, r6


def geometry_strip(ax):
    """Schematic metal (not to scale in depth): foot, T-gate head, field plate."""
    fill, edge = "#d6d4cc", "#a9a69c"
    ax.add_patch(Rectangle((GATE[0], 0.0), GATE[1] - GATE[0], 0.32, fc=fill, ec=edge, lw=0.5))
    ax.add_patch(Rectangle((HEAD[0], 0.32), HEAD[1] - HEAD[0], 0.30, fc=fill, ec=edge, lw=0.5))
    ax.add_patch(Rectangle((FP[0], 0.72), FP[1] - FP[0], 0.28, fc=fill, ec=edge, lw=0.5))
    ax.text(0.0, 0.84, "gate", ha="center", va="center", fontsize=6.5, color=INK2)
    ax.text(FP[1] + 0.02, 0.86, "field plate", ha="left", va="center", fontsize=6.5, color=INK2)
    ax.plot(XLIM, [-0.04, -0.04], color=MUTED, lw=0.5)
    ax.set_ylim(-0.08, 1.02)
    ax.set_axis_off()


def guides(ax):
    ax.axvspan(*GATE, color=FOOT_TINT, lw=0, zorder=0)
    ax.axvline(HEAD[1], color=MUTED, lw=0.6, ls=(0, (1, 1.5)), zorder=1)


def draw(d, out):
    fig = plt.figure(figsize=(COL, 3.15))
    gs = GridSpec(3, 1, figure=fig, height_ratios=[0.19, 0.85, 1.12], hspace=0.19,
                  left=0.155, right=0.975, top=0.985, bottom=0.13)
    axg = fig.add_subplot(gs[0])
    axa = fig.add_subplot(gs[1], sharex=axg)
    axb = fig.add_subplot(gs[2], sharex=axg)
    geometry_strip(axg)
    axg.axvline(HEAD[1], color=MUTED, lw=0.6, ls=(0, (1, 1.5)), ymax=0.6)

    # (a) stress field
    guides(axa)
    grid(axa)
    for k in ("sin_B", "hk_B"):
        r = d[k]
        axa.plot(r["y"], r["E"] / 1e6, LS_T, color=COLOR[r["deck"]], lw=1.2, label=NAME[r["deck"]])
        ep, yp = peak(r["y"], r["E"], 0.3, 1.5)
        axa.plot([yp], [ep / 1e6], "o", ms=2.6, color=COLOR[r["deck"]], zorder=5)
        right = r["deck"] == "sin"
        axa.annotate(f"{ep / 1e6:.2f}", (yp, ep / 1e6), xytext=(5, 1) if right else (2, -6),
                     textcoords="offset points", fontsize=7, color=COLOR[r["deck"]],
                     ha="left" if right else "center", va="bottom" if right else "top")
    # strike B's centre: a thin line between the two fields there (the fields that set B's ratio)
    eb = [np.interp(STRIKE[0], d[k]["y"], d[k]["E"]) / 1e6 for k in ("hk_B", "sin_B")]
    axa.plot([STRIKE[0]] * 2, eb, color=MUTED, lw=0.6, solid_capstyle="butt", zorder=4)
    axa.text(STRIKE[0] - 0.015, sum(eb) / 2, "B", ha="right", va="center", fontsize=7, color=INK2)
    axa.set_ylim(0, 1.0)
    axa.yaxis.set_major_locator(MultipleLocator(0.2))
    axa.set_ylabel("$|E_y|$ (MV/cm)")
    axa.text(0.02, 0.96, "lateral field, stored state\nV$_{gs}$ −10 V, V$_{ds}$ 28 V; T", transform=axa.transAxes,
             ha="left", va="top", fontsize=7, color=INK2)
    axa.legend(loc="upper right", handlelength=1.6, borderaxespad=0.2)
    plt.setp(axa.get_xticklabels(), visible=False)
    letter(axa, "a", x=-0.13, y=1.0)

    # (b) placed trap density
    guides(axb)
    grid(axb)
    floor = 1e14
    for k in ("sin_6", "hk_6"):
        r = d[k]
        axb.semilogy(r["y"], np.where(r["N"] > floor, r["N"], np.nan), LS_T, color=PALE[r["deck"]], lw=1.0)
    for k in ("sin_B", "hk_B"):
        r = d[k]
        axb.semilogy(r["y"], np.where(r["N"] > floor, r["N"], np.nan), LS_T, color=COLOR[r["deck"]], lw=1.2)
    axb.set_ylim(1e15, 6e19)
    axb.set_ylabel("Trap density (cm$^{-3}$)")
    axb.set_xlabel("Position along the channel, y (µm)")
    axb.set_xlim(*XLIM)
    tr = mtransforms.blended_transform_factory(axb.transData, axb.transAxes)
    axb.plot([STRIKE[0]], [1.0], marker="v", ms=3.5, color=INK2, transform=tr, clip_on=False, zorder=6)
    axb.text(STRIKE[0] + 0.025, 0.995, "B", transform=tr, ha="left", va="top", fontsize=7, color=INK2)

    rs, r6 = (peak(d["sin_B"]["y"], d["sin_B"]["N"])[0] / peak(d["hk_B"]["y"], d["hk_B"]["N"])[0],
              peak(d["sin_6"]["y"], d["sin_6"]["N"])[0] / peak(d["hk_6"]["y"], d["hk_6"]["N"])[0])
    main = (Line2D([], [], color=SIN, lw=1.2), Line2D([], [], color=HFO2, lw=1.2))
    faint = (Line2D([], [], color=PALE["sin"], lw=1.0), Line2D([], [], color=PALE["hk"], lw=1.0))
    axb.legend([main, faint], ["2×10$^{17}$ band + B", "6×10$^{17}$ band alone"],
               handler_map={tuple: HandlerTuple(ndivide=None, pad=0)}, loc="center left", handlelength=2.4,
               borderaxespad=0.3, labelspacing=0.35, bbox_to_anchor=(0.0, 0.40))
    axb.text(0.98, 0.96, f"SiN/HfO$_2$ peak\n×{rs:.1f} band + B\n×{r6:.1f} band alone", transform=axb.transAxes,
             ha="right", va="top", fontsize=7, color=INK2)
    axb.text(0.02, 0.96, "T, m = 4", transform=axb.transAxes, ha="left", va="top", fontsize=7, color=INK2)
    letter(axb, "b", x=-0.13, y=1.0)
    for ax in (axg, axa, axb):   # the white axes backgrounds carry a stroke alpha 0 (/CA 0) in the PDF; the page is
        ax.patch.set_visible(False)   # white anyway
    return save(fig, "paper_F2", out)


def main():
    args = cli(__doc__, 0)
    out = args[0] if args else OUT
    d = load()
    report(d)
    draw(d, out)


if __name__ == "__main__":
    main()
