"""28 V strike rounds A-K remade on the corrected FP contact (fx* runs, 2026-11-24, jobs 52610348-52610358): the
fixed-geometry versions of figures/rad/step28/series_*.png, step_best3.png and step_highlights.png. Model output only.

Inputs: results/20261124_fxRadStep{A..K}/task_*/ (params.json label, <label>_IdVd.csv), the fixed-contact
pre-irradiation curves (fpFixPre 52134553) and the refit Nov 11 model (fpFixScaleEB1 52223190, SiN biased, 1.5e18).

Drops are counted with the table rule, common.drop_episodes(v, i, DROP_MIN_TABLE, "hyst") (episodes falling at least
8 mA/mm); the arrows in every panel mark the same episodes. A curve that stopped before 12 V ends with an x.

Labels keep the pre-fix names: the stress scale in a label (p1.5, p1.6, p1.7, p1.8, p2e18, p2.8) and the density of a
field-scaled strike (rounds H-J, K's near-gate damGaussF strike) are the old values; the runs used 0.4 times them
(radparams.R_28V; p1.5 = 6e17). Plain strike densities are as labelled.

Writes:
  <dir>/series_<round>.png   one grid per round: a panel per setting, coloured by strike count, the stress-only curve
                             of the same deck and trap level dotted grey
  <dir>/series_overview.png  drops per strike count for every setting of every round, SiN and HighK side by side
  <dir>/series_best3.png     the three curves of the old step_best3.png (A_N1 6e18, E_lev0.4_N2, C_n8e18_N2)
and prints the drop table.
usage: python3 analysis/plot_fxSeries28.py [out dir, default figures/rad/fpfix]

The helpers fx_curves, ndrops, drops, mark_drops, PRE, NOV11 are imported by the other plot_fx*28 scripts.
"""
import glob
import json
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

sys.path.insert(0, "analysis")
from common import DROP_MIN_TABLE, STRIKE_SIN_STEP, drop_episodes, read_csv, read_glob  # noqa: E402

ROUNDS = "ABCDEFGHIJK"
RUN = "results/20261124_fxRadStep{}"
PRE = {"sin": "results/20261120_fpFixPre/task_*/fpfix_sin_ref_IdVd.csv",     # fixed contact, Vg +1 V, to 10 V
       "hk": "results/20261120_fpFixPre/task_*/fpfix_hk_ref_IdVd.csv"}
NOV11 = "results/20261121_fpFixScaleEB1/task_*/fpscale_sin_b_eb1_d1.5e18_IdVd.csv"   # refit Nov 11 model, SiN biased
RAMP = {"sin": STRIKE_SIN_STEP, "hk": ["#9aa0a8", "#6f9fd8", "#2f62a8", "#12305e"]}  # by strike count
VEND = 12.0


def fx_curves(patterns):
    """{label: Id-Vd array} over the task dirs matching the globs; curves of at least 3 points; last task wins."""
    out = {}
    for pat in patterns:
        for t in sorted(glob.glob(pat)):
            g = glob.glob(f"{t}/*_IdVd.csv")
            if not g or not os.path.exists(f"{t}/params.json"):
                continue
            d = read_csv(g[0], min_rows=3)
            if d is not None:
                out[json.load(open(f"{t}/params.json"))["label"]] = d
    return out


def drops(d):
    """Drop episodes (start, end) indices by the table rule."""
    return drop_episodes(d[:, 0], d[:, 1], DROP_MIN_TABLE, "hyst")


def ndrops(d):
    return len(drops(d))


def mark_drops(ax, d, col, lw=1.0, numbers=False, vend=VEND):
    """Arrow from the start to the end of each table-rule drop; an x at the last point if the curve stopped early."""
    for k, (s, e) in enumerate(drops(d), 1):
        ax.annotate("", xy=(d[e, 0], d[e, 1]), xytext=(d[s, 0], d[s, 1]),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=lw, shrinkA=0, shrinkB=0))
        if numbers:
            ax.text(d[e, 0] + 0.15, d[e, 1] - 22, str(k), color=col, fontsize=10, fontweight="bold")
    if d[-1, 0] < vend - 0.05:
        ax.plot([d[-1, 0]], [d[-1, 1]], marker="x", ms=7, mew=1.8, color=col, zorder=5)


def split(lab):
    """(group, deck, strikes) of a fx round label; knock-out labels (two of three strikes) count as 2 strikes."""
    m = re.match(r"fx_(.*)_N(\d)(_.*)?$", lab)
    if m:
        g, n = m.group(1) + (m.group(3) or ""), int(m.group(2))
    else:
        g, n = lab[3:], 2 if "_ko" in lab else 0
    deck = "hk" if "_hk_" in f"_{g}_" else "sin"
    return g, deck, n


def stress_ref(g, deck):
    """Label of the stress-only curve (same deck and trap level, scale 6e17) drawn under each panel, and its trap
    level; (None, None) for settings with no matching stress-only run (trap 0.35 / 0.45 eV, other hotTau)."""
    m = re.search(r"lev(0\.\d+)", g)
    lev = m.group(1) if m else "0.30"
    if lev not in ("0.30", "0.4") or "tau" in g:
        return None, None
    if deck == "hk":
        return ("fx_F_hk_lev0.4_n6e18_N0" if lev == "0.4" else "fx_C_hk_p1.5_n6e18_N0"), lev
    return ("fx_F_lev0.4_N0" if lev == "0.4" else "fx_C_p1.5_N0"), lev


def groups(C, rnd):
    out = {}
    for lab in C:
        if lab.startswith(f"fx_{rnd}_"):
            g, deck, n = split(lab)
            out.setdefault(g, {"deck": deck, "n": {}})["n"][n] = lab
    return dict(sorted(out.items(), key=lambda kv: (kv[1]["deck"] == "hk", kv[0])))


def style(ax):
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, None)
    ax.grid(color="#e3e5e8", lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)


def round_grid(C, rnd, out):
    G = groups(C, rnd)
    nc = 4 if len(G) > 6 else 3
    nr = -(-len(G) // nc)
    fig, axs = plt.subplots(nr, nc, figsize=(4.4 * nc, 3.4 * nr + 0.7), sharex=True, squeeze=False)
    for ax, (g, info) in zip(axs.flat, G.items()):
        deck = info["deck"]
        rlab, lev = stress_ref(g, deck)
        ref = C.get(rlab) if rlab else None
        if ref is not None and 0 not in info["n"]:
            ax.plot(ref[:, 0], ref[:, 1], color="#9aa0a8", lw=1.2, ls=":",
                    label=f"stress only, 6e17, {'0.40' if lev == '0.4' else lev} eV")
        for n, lab in sorted(info["n"].items()):
            d = C[lab]
            col = RAMP[deck][n]
            ax.plot(d[:, 0], d[:, 1], color=col, lw=1.8, ls="--" if n == 0 else "-",
                    label=f"{n} strike{'s' if n != 1 else ''}: {ndrops(d)} drop{'s' if ndrops(d) != 1 else ''}")
            mark_drops(ax, d, col)
        ax.set_title(g, fontsize=9.5, loc="left", color="#1B4F9C" if deck == "hk" else "#2b2f36")
        style(ax)
        top = max(C[lab][:, 1].max() for n, lab in info["n"].items() if n > 0) if any(info["n"]) else 1e9
        ax.legend(frameon=False, fontsize=7.5, loc="center right" if top < 0.55 * ax.get_ylim()[1] else "lower right")
    for ax in axs.flat[len(G):]:
        ax.set_visible(False)
    for ax in axs.flat[:len(G)]:
        ax.tick_params(labelbottom=True)
    for ax in list(axs[-1]) + list(axs.flat[len(G) - nc:len(G)]):
        ax.set_xlabel("Vd (V)")
    for ax in axs[:, 0]:
        ax.set_ylabel("Id (mA/mm), Vg +1 V")
    fig.suptitle(f"Round {rnd} remade (fxRadStep{rnd}): 28 V stress, corrected FP contact, stress scale 6e17 (label p1.5 = "
                 "old name).\nArrows: drops >= 8 mA/mm (table rule, hyst); x: stopped before 12 V. HighK titles blue.",
                 fontsize=10.5, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.6 / (3.4 * nr + 0.7)))
    fig.savefig(out, dpi=110)
    plt.close(fig)
    print("wrote", out)


def overview(C, out):
    rows = {"sin": [], "hk": []}
    for rnd in ROUNDS:
        for g, info in groups(C, rnd).items():
            cells = {}
            for n, lab in info["n"].items():
                d = C[lab]
                cells[n] = (ndrops(d), d[-1, 0] < VEND - 0.05, d[-1, 0])
            rows[info["deck"]].append((g, cells))
    print("\n== drops per strike count (table rule); * = stopped early")
    for deck in rows:
        for g, cells in rows[deck]:
            print(f"{deck:3s} {g:32s} " + "  ".join(
                f"N{n}:{cells[n][0]}{'*' if cells[n][1] else ''}" for n in sorted(cells)))
    nmax = max(len(rows["sin"]), len(rows["hk"]))
    fig, axs = plt.subplots(1, 2, figsize=(13.5, 0.24 * nmax + 1.6), gridspec_kw=dict(wspace=0.75))
    cmap = ListedColormap(["#f4f5f7", "#fbe3cf", "#f3b07e", "#dc7433", "#a8440f"])
    for ax, deck, name in zip(axs, ("sin", "hk"), ("SiN", "HighK")):
        R = rows[deck]
        for r, (g, cells) in enumerate(R):
            for n in range(4):
                if n not in cells:
                    ax.add_patch(plt.Rectangle((n, r), 1, 1, fc="white", ec="#e3e5e8", lw=0.6))
                    continue
                k, early, vlast = cells[n]
                ax.add_patch(plt.Rectangle((n, r), 1, 1, fc=cmap(min(k, 4)), ec="white", lw=1.2))
                ax.text(n + 0.5, r + 0.52, f"{k}" + ("*" if early else ""), ha="center", va="center", fontsize=8.5,
                        color="white" if k >= 3 else "#14171F")
        ax.set_xlim(0, 4)
        ax.set_ylim(nmax, 0)          # the same row height in both panels
        ax.set_xticks([0.5, 1.5, 2.5, 3.5], ["0", "1", "2", "3"])
        ax.xaxis.tick_top()
        ax.set_xlabel("strikes", fontsize=10)
        ax.xaxis.set_label_position("top")
        ax.set_yticks([r + 0.5 for r in range(len(R))], [g for g, _ in R], fontsize=7.8)
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        prev = None
        for r, (g, _) in enumerate(R):
            if prev is not None and g[0] != prev:
                ax.axhline(r, color="#646B78", lw=0.9)
            prev = g[0]
        ax.set_title(f"{name}: drops per curve", fontsize=11, loc="left", pad=26)
    axs[1].text(0.0, len(rows["hk"]) + 1.5,
                "Rounds A-G: plain Gaussian strikes (sigma 40 nm,\ny 0.8 / 1.6 / 2.4 um unless the label says otherwise).\n"
                "H-J: field-scaled strikes near the gate,\ndamage x (E/5e5 V/cm)^m (except the 'nofm' rows).\n"
                "K: one field-scaled strike at y 0.65 plus 1-3 plain\nfar strikes (K_hk_n4e18: plain far strikes only).",
                fontsize=8.5, va="top", color="#394150")
    fig.suptitle("28 V rounds A-K on the corrected contact (fx*, scale 6e17): number of drops >= 8 mA/mm per curve "
                 "(common.drop_episodes, table rule 'hyst').\nBlank = not run; * = curve stopped before 12 V. Stress "
                 "alone: SiN 1 drop (0.30 and 0.40 eV), HighK 0. Labels keep the old scale names (p1.5 = 6e17).",
                 fontsize=9.5, x=0.01, ha="left", y=0.998)
    fig.subplots_adjust(left=0.2, right=0.97, top=1 - 1.25 / (0.24 * nmax + 1.6), bottom=0.01)
    fig.savefig(out, dpi=130)
    plt.close(fig)
    print("wrote", out)


BEST = [("fx_A_p1.5e+18_n6e+18_N1", "1 strike, 6e18 at y 0.8; trap 0.30 eV"),
        ("fx_E_lev0.4_n6e18_N2", "2 strikes, 6e18; trap 0.40 eV"),
        ("fx_C_p1.5_n8e18_N2", "2 strikes, 8e18; trap 0.30 eV")]


def best3(C, out):
    pre, nov = read_glob(PRE["sin"], min_rows=3), read_glob(NOV11, min_rows=3)
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.9), sharey=True)
    for a, (lab, title) in zip(axs, BEST):
        d = C[lab]
        a.plot(pre[:, 0], pre[:, 1], color="#c5c9ce", lw=1.2, ls="--", label="pre-irradiation (fixed contact)")
        a.plot(nov[:, 0], nov[:, 1], color="#7a808a", lw=1.2, ls=":", label="Nov 11 model, refit (1.5e18)")
        ref = C["fx_F_lev0.4_N0" if "lev0.4" in lab else "fx_C_p1.5_N0"]
        a.plot(ref[:, 0], ref[:, 1], color="#c8a27f", lw=1.2, ls="-.", label="28 V stress only")
        a.plot(d[:, 0], d[:, 1], color="#b8460f", lw=2.4, label="28 V stress + strikes")
        mark_drops(a, d, "#1d5fa8", lw=1.5, numbers=True)
        a.set_title(f"{title}: {ndrops(d)} drops", fontsize=11.5, loc="left")
        style(a)
        a.set_ylim(0, 1080)
        a.set_xlabel("Vd (V)")
    axs[0].set_ylabel("Id (mA/mm), Vg +1 V")
    axs[0].legend(frameon=False, fontsize=9.5, loc="upper left")
    fig.suptitle("SiN, corrected contact, 28 V stress (scale 6e17) + plain strikes; numbered arrows: drops >= 8 mA/mm "
                 "(table rule)", fontsize=11.5, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(out, dpi=170)
    plt.close(fig)
    print("wrote", out)


def main(outdir="figures/rad/fpfix"):
    C = fx_curves([RUN.format(r) + "/task_*" for r in ROUNDS])
    for rnd in ROUNDS:
        round_grid(C, rnd, f"{outdir}/series_{rnd}.png")
    overview(C, f"{outdir}/series_overview.png")
    best3(C, f"{outdir}/series_best3.png")


if __name__ == "__main__":
    main(*sys.argv[1:])
