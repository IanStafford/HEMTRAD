"""Voltage across each damaged spot ("pocket") when it first switches, old FP contact box against the fixed one
(2026-12-03, step-mechanism re-check). One row per pocket that switches in a pair of vdCuts runs (same case, old
and fixed box). The voltage is the integral of |Ey| over the pocket (plot_pocketVolts.pocket_volts): at the start
of the drop (common.drop_episodes 'hyst', >= 8 mA/mm) when the switch is a drop, otherwise at the switch onset of
pocketSwitches (slope >= 0.7 V/V on two steps); a first switch only (a drop at a pocket already above 3 V is a
second stage and left out). Right-hand text: Vd of the switch and the Id drop, old -> fixed.
usage: python3 analysis/plot_pocketThreshold.py <out.png> <title>=<old task dir>,<new task dir> [...]"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pocketSwitches import NAMES, analyse

OLD, NEW = "#9a9a9a", "#1f4e79"


def switches(task):
    """{pocket index: (Vp, Vd, Id drop or None)} for the first switch of each pocket."""
    _, pockets, drops = analyse(task)
    out = {}
    for d in drops:
        if d["vp"] < 3.0 and d["who"] not in out:
            out[d["who"]] = (d["vp"], d["a"], d["ia"] - d["ib"])
    for p in pockets:
        if p["k"] not in out and "on" in p:
            out[p["k"]] = (p["von"], p["on"], None)
    return out


def main(out, *pairs):
    rows = []
    for arg in pairs:
        title, dirs = arg.split("=", 1)
        old, new = dirs.split(",")
        so, sn = switches(old), switches(new)
        for k in sorted(set(so) | set(sn), key=lambda k: min(so.get(k, (0, 99))[1], sn.get(k, (0, 99))[1])):
            rows.append((f"{title}: {NAMES[k]}", so.get(k), sn.get(k)))
    fig, ax = plt.subplots(figsize=(9.6, 0.36 * len(rows) + 1.6))
    ax.axvspan(0.46, 0.59, color="#e8e8e8", lw=0, zorder=0)
    ax.text(0.525, len(rows) - 0.35, "old-box range\n0.46-0.59 V", ha="center", va="bottom", fontsize=8, color="#555")
    for r, (lab, o, n) in enumerate(rows[::-1]):
        for s, col, fill, dy in ((o, OLD, False, 0.12), (n, NEW, True, -0.12)):
            if s is None:
                continue
            mk = "o" if s[2] is not None else "D"
            ax.plot(s[0], r + dy, mk, ms=8 if mk == "o" else 7, mfc=col if fill else "white", mec=col, mew=1.6)

        def txt(s):
            if s is None:
                return "none"
            return f"{s[1]:.1f} V, " + (f"{s[2]:.0f}" if s[2] is not None else "<8")
        ax.text(0.81, r, f"{txt(o)}  ->  {txt(n)}", va="center", fontsize=8.5, color="#333")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=9)
    ax.set_xlim(0.3, 1.12)
    ax.set_ylim(-0.6, len(rows) + 0.4)
    ax.set_xticks([0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
    ax.set_xlabel("voltage across the pocket when it first switches (V)")
    ax.text(0.81, len(rows) - 0.35, "Vd at switch, Id drop (mA/mm)\nold -> fixed", fontsize=8, va="bottom",
            color="#555")
    ax.grid(axis="x", alpha=0.3)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    h = [plt.Line2D([], [], ls="", marker="o", ms=8, mfc="white", mec=OLD, mew=1.6),
         plt.Line2D([], [], ls="", marker="o", ms=8, mfc=NEW, mec=NEW, mew=1.6),
         plt.Line2D([], [], ls="", marker="D", ms=7, mfc="white", mec="#555", mew=1.6)]
    labs = ["old FP box (Nov 19)", "fixed FP box (Nov 24)", "switch without a drop >= 8 mA/mm (at onset)"]
    ax.legend(h, labs,
              loc="upper center", bbox_to_anchor=(0.45, -0.09 * 14 / max(len(rows), 1) - 0.05), ncol=3,
              frameon=False, fontsize=8.5)
    ax.set_title("Each pocket switches at about 0.5 V on both geometries (SiN, 28 V stress damage + strikes)",
                 fontsize=10.5)
    fig.tight_layout()
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print("wrote", out)


if __name__ == "__main__":
    main(*sys.argv[1:])
