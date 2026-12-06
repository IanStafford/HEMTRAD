"""3D strike runs (kb/model/3d-strike-sweep.md, item C3): the effective struck fraction f_eff, the drop onsets, the
parallel-column curve, the stripe currents against Vd and the z profiles of one 3D case written by FANGS, with figures
in figures/rad3d/. Model output only.

usage: python3 analysis/rad3d.py <case_IdVd.csv> --n0 <IdVd.csv> --full <IdVd.csv> [--f F] [--strike ZLO ZHI]
                                 [--vmax V] [--from-onset] [--out PREFIX]
       python3 analysis/rad3d.py --selftest
  case_IdVd.csv     the 3D curve <dir>/<label>_IdVd.csv; <dir>/<label>_stripes.csv and <dir>/<label>_zprof_Vd*.csv
                    are read when they are there
  --n0 FILE         Id_N0: the same deck, stress, damage band and mesh with no strike (2D), a radIV IdVd.csv; a glob
                    takes its first match in sorted order (e.g. 'results/<run>/task_*/<label>_IdVd.csv')
  --full FILE       Id_X: the same strike over the full width (2D), as --n0
  --f F             nominal struck fraction (the strike's z span / W, from the z = 0 wall): adds the parallel-column
                    curve at f and f_eff / f (default: none)
  --strike ZLO ZHI  the struck z span (um), shaded in the stripe and z-profile figures and used to colour the stripes
                    (default 0 .. f*W with --f, W from the stripes file or the z profiles)
  --vmax V          last Vd used (default: the last Vd that all three curves reach)
  --from-onset      f_eff only after the onset of X (its first drop), not from where the 20 mA/mm floor is first met
  --out PREFIX      output prefix (default figures/rad3d/<label>)
  --selftest        synthetic curves and files in a temporary folder: f_eff must recover the f they were built with
                    within 1e-3, the readers and every figure must run, and radparams.c3d3 must give the plane counts
                    of the 3D plan; exit 1 on a failure
Outputs: <PREFIX>_IdVd.png (the 3D curve, N0, X and the parallel-column curves above, f_eff(Vd) below);
<PREFIX>_stripes.png (with a stripes file); <PREFIX>_zprof.png (with z-profile files; at most ZPROF_MAX = 6 Vd are
drawn: the first, the start and end of the first 3D drop, evenly spaced others, the last); <PREFIX>_summary.json; the same
numbers on stdout. Only the stripes file and the z profiles named below are read (not the port spec's optional
<label>_stripes_y<y>.csv or <label>_zprof_y<y0>_Vd<vd>.csv extras).

File format contract (the FANGS port spec uses the same):
  <label>_IdVd.csv          as FLOOXS radIV writes it: Vd, Id_dev, Id_ext, peak Te (V, mA/mm, K), Id already divided by
                            the slice width W3d (mA per mm of gate width)
  <label>_stripes.csv       first line '# z_edges_um: z0 z1 ... zK', then rows 'Vd, I_1, ..., I_K': I_k is the current
                            through stripe k (z_(k-1) .. z_k) in mA per mm of the TOTAL width, so the I_k sum to the Id
                            column
  <label>_zprof_Vd<vd>.csv  header 'z_um, n2deg_cm3, trapfill_x0.008_cm3, Te_K, Ey_Vcm', one row per z plane, the
                            values at the y of the strike centre; <vd> is the Vd as a number (Vd1.5, Vd1.50, ...)

Definitions. Id is Id_dev (column 1). The references are interpolated onto the Vd of the 3D curve, over the Vd range
all three reach (up to --vmax).
  D(Vd) = Id_N0 - Id_X, the current the full-width strike switches off. The switched region R is the Vd where
  D >= FEFF_DMIN = 20 mA/mm (the plan's floor). A strike already lowers Id before it switches (on the lean SiN state
  N1 is 20 mA/mm below N0 from about 0.5 V, its drop starts at 1.0 V), so R can start before the drop; --from-onset
  keeps only the Vd after X's onset. Drops and onsets are counted over the same Vd range for every curve, and the
  stripe rows are cut to it too.
  f_eff(Vd) = (Id_N0 - Id_3D) / D on R: the effective switched fraction of the plan, point by point.
  f_eff = the f for which the parallel-column curve PC_f = (1 - f) Id_N0 + f Id_X best matches the 3D curve over R, in
  least squares: f_eff = sum_R D (Id_N0 - Id_3D) / sum_R D^2, the D^2-weighted mean of f_eff(Vd). The rms of
  Id_3D - PC_f_eff over R says how well one parallel-column curve describes the 3D curve. Readings (the plan's table):
  H1 parallel columns, f_eff ~ f and f_eff(Vd) flat; H2 current spreading, f_eff < f; H3 sideways collapse, f_eff > f.
  Onsets: drop episodes by the table rule (common.drop_episodes, DROP_MIN_TABLE 8 mA/mm, 'hyst'); the onset is the Vd at
  the start of the first episode (the last point before the fall), as in analysis/costCompare.py.
  Stripe currents are shown per mm of the stripe's own width, j_k = I_k * W / (z_k - z_(k-1)), so an undamaged stripe
  reads like Id_N0 and a struck one, in the parallel-column picture, like Id_X; each stripe gets its own onset. In the
  figures struck stripes (centre inside the struck span) are orange and the others blue, darker away from the edge.
  Multi-strike cases (S1-4, S1-5, S2-6): f_eff with one X is not the measure; read the stripe currents (--full then
  only gives the figures a reference).
"""
import contextlib
import glob
import io
import json
import os
import re
import sys
import tempfile

import numpy as np

sys.path.insert(0, "analysis")
from common import (CAT, DROP_MIN_TABLE, GREY_DARK, GREY_REF, GRID_LIGHT, SEQ_COLORS, STRIKE_HK_28,  # noqa: E402
                    STRIKE_SIN_28, cli, drop_episodes, read_csv)

FEFF_DMIN = 20.0        # mA/mm: smallest Id_N0 - Id_X at which f_eff(Vd) is used (3d-strike-sweep.md, "Measure")
ZPROF_NAMES = ["z_um", "n2deg_cm3", "trapfill_x0.008_cm3", "Te_K", "Ey_Vcm"]
ZPROF_MAX = 6          # z profiles drawn per figure (FANGS may write one per Vd point)
ZPROF_RE = re.compile(r"_zprof_Vd([-+0-9.eE]+)\.csv$")
ZPROF_LABELS = {"n2deg_cm3": "2DEG electron density (cm$^{-3}$)", "trapfill_x0.008_cm3": "filled traps at x 8 nm (cm$^{-3}$)",
                "Te_K": "electron temperature Te (K)", "Ey_Vcm": "lateral field Ey (V/cm)"}


# ============================================================================ readers
def resolve(pattern):
    """The file a path or glob names (first match in sorted order)."""
    g = sorted(glob.glob(pattern))
    if not g:
        raise SystemExit(f"no file matches {pattern}")
    if len(g) > 1:
        print(f"note: {pattern} matches {len(g)} files; using {g[0]}", file=sys.stderr)
    return g[0]


def read_idvd(path):
    """(Vd, Id_dev) of a radIV-format Id-Vd CSV."""
    d = read_csv(path)
    if d.ndim != 2 or len(d) < 2:
        raise SystemExit(f"{path}: fewer than 2 rows")
    return d[:, 0], d[:, 1]


def read_stripes(path):
    """(z edges, Vd, I) of a stripes file: I[:, k] is stripe k's current in mA per mm of the total width."""
    with open(path) as fh:
        first = fh.readline()
        m = re.match(r"\s*#\s*z_edges_um:\s*(.*)", first)
        if not m:
            raise SystemExit(f"{path}: first line must be '# z_edges_um: z0 z1 ... zK', not {first.strip()!r}")
        edges = np.array([float(t) for t in m.group(1).replace(",", " ").split()])
        rows = [[float(v) for v in l.split(",") if v.strip()] for l in fh if l.strip() and not l.lstrip().startswith("#")]
    d = np.array(rows)
    if len(edges) < 2 or np.any(np.diff(edges) <= 0):
        raise SystemExit(f"{path}: z edges must rise: {edges}")
    if d.ndim != 2 or d.shape[1] != len(edges):
        raise SystemExit(f"{path}: {len(edges) - 1} stripes in the header, rows of {d.shape[-1] if d.size else 0} columns")
    return edges, d[:, 0], d[:, 1:]


def read_zprof(path):
    """(Vd, column names, data) of a z-profile file; the Vd comes from the file name."""
    m = ZPROF_RE.search(path)
    if not m:
        raise SystemExit(f"{path}: name must end in _zprof_Vd<vd>.csv")
    names, rows = None, []
    with open(path) as fh:
        for l in fh:
            s = l.strip().lstrip("#").strip()
            if not s:
                continue
            f = [t.strip() for t in s.split(",") if t.strip()]
            try:
                rows.append([float(t) for t in f])
            except ValueError:
                if names is None and not rows:
                    names = f
    d = np.array(rows)
    if d.ndim != 2 or len(d) < 2:
        raise SystemExit(f"{path}: fewer than 2 z planes")
    names = names or ZPROF_NAMES[:d.shape[1]]
    if len(names) != d.shape[1]:
        raise SystemExit(f"{path}: {len(names)} header names, {d.shape[1]} columns")
    o = np.argsort(d[:, 0])
    return float(m.group(1)), names, d[o]


# ============================================================================ measures
def drops(v, i):
    """Drop episodes by the table rule as (Vd start, Vd end, Id before, Id after)."""
    return [(float(v[a]), float(v[b]), float(i[a]), float(i[b])) for a, b in drop_episodes(v, i, DROP_MIN_TABLE, "hyst")]


def onset(v, i):
    e = drops(v, i)
    return e[0][0] if e else None


def upto(c, vmax):
    """The points of curve c = (Vd, Id) at Vd <= vmax."""
    k = c[0] <= vmax + 1e-9
    return c[0][k], c[1][k]


def feff(v, y, ref_n, ref_x, vmax=None, dmin=FEFF_DMIN, from_onset=False):
    """f_eff of the 3D curve (v, y) against Id_N0 = ref_n and Id_X = ref_x ((Vd, Id) pairs); see the docstring."""
    (vn, n), (vx, x) = ref_n, ref_x
    lo, hi = max(vn[0], vx[0], v[0]), min(vn[-1], vx[-1], v[-1])
    if vmax is not None:
        hi = min(hi, vmax)
    m = (v >= lo - 1e-9) & (v <= hi + 1e-9)
    vv, yy = v[m], y[m]
    nn, xx = np.interp(vv, vn, n), np.interp(vv, vx, x)
    dd = nn - xx
    r = dd >= dmin
    if from_onset:
        ox = onset(*upto((vx, x), hi))
        r &= vv > (ox + 1e-9 if ox is not None else np.inf)
    out = dict(v=vv, y=yy, n=nn, x=xx, region=r, vmax=float(hi), f_eff=None, rms=None, fv=np.array([]))
    if r.any():
        f = float(np.sum(dd[r] * (nn[r] - yy[r])) / np.sum(dd[r] ** 2))
        pc = (1.0 - f) * nn + f * xx
        out.update(f_eff=f, rms=float(np.sqrt(np.mean((yy[r] - pc[r]) ** 2))), fv=(nn[r] - yy[r]) / dd[r])
    return out


def stripe_view(edges, sv, si, v3, y3, strike):
    """Per-stripe currents per mm of own width, the sum check against the Id column, and each stripe's drops."""
    w = edges[-1] - edges[0]
    dz = np.diff(edges)
    j = si * w / dz
    tot = si.sum(axis=1)
    k = (sv >= v3[0] - 1e-9) & (sv <= v3[-1] + 1e-9)
    idv = np.interp(sv[k], v3, y3)
    err = np.abs(tot[k] - idv)
    big = np.abs(idv) > 1.0
    mid = 0.5 * (edges[1:] + edges[:-1])
    struck = (mid >= strike[0] - 1e-9) & (mid <= strike[1] + 1e-9) if strike else np.zeros(len(mid), bool)
    per = [dict(zlo=float(edges[q]), zhi=float(edges[q + 1]), struck=bool(struck[q]), drops=drops(sv, j[:, q]),
                j_last=float(j[-1, q])) for q in range(len(mid))]
    return dict(w=float(w), j=j, mid=mid, struck=struck, sum_abs=float(err.max()) if err.size else None,
                sum_rel=float((err[big] / np.abs(idv[big])).max()) if big.any() else None, stripes=per)


# ============================================================================ figures
def _style(ax):
    ax.grid(color=GRID_LIGHT, lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)


def _ramp(colors, t):
    from matplotlib.colors import LinearSegmentedColormap
    return LinearSegmentedColormap.from_list("r", colors)(t)


def stripe_colours(mid, struck, strike):
    """Orange ramp for struck stripes, blue for the others, darker away from the nearest strike edge."""
    out = []
    edge = [z for z in (strike or ()) if z is not None]
    span = max(mid.max() - mid.min(), 1e-9)
    for z, s in zip(mid, struck):
        dist = min((abs(z - e) for e in edge), default=0.0) / span
        out.append(_ramp((STRIKE_SIN_28 if s else STRIKE_HK_28)[:3], min(1.0, 0.15 + 1.7 * dist)))
    return out


def fig_idvd(path, label, fe, f, curves):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (a, b) = plt.subplots(2, 1, figsize=(8.2, 7.4), sharex=True, gridspec_kw=dict(height_ratios=[3, 1.35]))
    v, y, n, x, r = fe["v"], fe["y"], fe["n"], fe["x"], fe["region"]
    top = fe["vmax"]
    for c, lab, col, ls, lw in ((curves["n0"], "N0: no strike (2D)", GREY_REF, "-", 1.8),
                                (curves["full"], "X: full-width strike (2D)", GREY_DARK, "-", 1.6)):
        a.plot(*upto(c, top), color=col, ls=ls, lw=lw, label=lab)
    if fe["f_eff"] is not None:
        pc = (1 - fe["f_eff"]) * n + fe["f_eff"] * x
        a.plot(v, pc, color=CAT[0], ls="--", lw=1.5, label=f"parallel columns at f_eff {fe['f_eff']:.3f}")
    if f is not None:
        a.plot(v, (1 - f) * n + f * x, color=CAT[2], ls=":", lw=1.8, label=f"parallel columns at f {f:g}")
    v3, y3 = upto(curves["case"], top)
    a.plot(v3, y3, color=CAT[1], lw=2.4, label="3D", zorder=3)
    for s, e, ib, ia in drops(v3, y3):
        a.plot([s, e], [ib, ia], "o", ms=4.5, color=CAT[1], mec="white", mew=0.8, zorder=4)
    a.set_ylabel("Id at Vg +1 V (mA/mm)")
    a.set_ylim(bottom=0)
    a.legend(frameon=False, fontsize=8.5, loc="lower right")
    a.set_title(f"{label}: 3D against the 2D references (dots: start and end of each drop of {DROP_MIN_TABLE:g} mA/mm "
                "or more)", fontsize=10, loc="left")
    if fe["f_eff"] is not None:
        b.plot(v[r], fe["fv"], "o-", ms=3, lw=1.0, color=CAT[1], label="f_eff(Vd) = (Id_N0 - Id_3D) / (Id_N0 - Id_X)")
        b.axhline(fe["f_eff"], color=CAT[0], ls="--", lw=1.3, label=f"f_eff {fe['f_eff']:.3f} (rms {fe['rms']:.1f} mA/mm)")
        lo, hi = min(0.0, float(fe["fv"].min())), max(1.0, float(fe["fv"].max()))
        b.set_ylim(lo - 0.05, hi + 0.05)
    else:
        b.text(0.02, 0.5, f"no Vd with Id_N0 - Id_X >= {FEFF_DMIN:g} mA/mm: f_eff not defined", transform=b.transAxes)
    if f is not None:
        b.axhline(f, color=CAT[2], ls=":", lw=1.5, label=f"f {f:g}")
    b.set_ylabel("struck fraction")
    b.set_xlabel("Vd (V)")
    b.set_xlim(0, top * 1.02)
    b.legend(frameon=False, fontsize=8, loc="best")
    for ax in (a, b):
        _style(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def _picks(v3, y3, sv):
    """Up to three Vd for the profile panels: before and after the first 3D drop and the last Vd (or 1/3, 2/3, last)."""
    e = drops(v3, y3)
    want = [e[0][0], e[0][1], sv[-1]] if e else [sv[len(sv) // 3], sv[2 * len(sv) // 3], sv[-1]]
    out = []
    for w in want:
        q = float(sv[int(np.argmin(np.abs(sv - w)))])
        if q not in out:
            out.append(q)
    return out


def fig_stripes(path, label, edges, sv, st, strike, curves, top):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw=dict(width_ratios=[1.25, 1]))
    cols = stripe_colours(st["mid"], st["struck"], strike)
    for c, lab, col in ((curves["n0"], "N0 (2D)", GREY_REF), (curves["full"], "X, full width (2D)", GREY_DARK)):
        a.plot(*upto(c, max(top, sv[-1])), color=col, lw=3.0, alpha=0.55, label=lab, zorder=1)
    for q, s in enumerate(st["stripes"]):
        a.plot(sv, st["j"][:, q], color=cols[q], lw=1.5, zorder=2,
               label=f"z {s['zlo']:.3g}-{s['zhi']:.3g}" + (" (struck)" if s["struck"] else ""))
    a.set_xlabel("Vd (V)")
    a.set_ylabel("stripe current per mm of its own width (mA/mm)")
    a.set_ylim(bottom=0)
    a.legend(frameon=False, fontsize=7, ncol=2 if len(cols) > 8 else 1, loc="lower right")
    a.set_title(f"{label}: current through each z stripe", fontsize=10, loc="left")
    picks = _picks(*upto(curves["case"], top), sv)
    seq = SEQ_COLORS[-len(picks):]
    for p, col in zip(picks, seq):
        k = int(np.argmin(np.abs(sv - p)))
        b.stairs(st["j"][k], edges, baseline=None, color=col, lw=1.8, label=f"Vd {sv[k]:g} V")
        for (vv, ii), ls in ((curves["n0"], "--"), (curves["full"], ":")):
            if vv[0] <= sv[k] <= vv[-1]:
                b.axhline(np.interp(sv[k], vv, ii), color=col, ls=ls, lw=0.9)
    if strike:
        b.axvspan(strike[0], strike[1], color=STRIKE_SIN_28[0], alpha=0.18, lw=0, label="struck span")
    b.set_xlabel("z (um)")
    b.set_ylabel("stripe current per mm of its own width (mA/mm)")
    b.set_ylim(bottom=0)
    b.set_xlim(edges[0], edges[-1])
    b.legend(frameon=False, fontsize=8, loc="best")
    b.set_title("along z (dashed N0, dotted X at the same Vd)", fontsize=10, loc="left")
    for ax in (a, b):
        _style(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def zprof_pick(profs, v3, y3, nmax=ZPROF_MAX):
    """At most nmax of the z profiles for the figure: those nearest the first Vd, the start and end of the first 3D
    drop and evenly spaced Vd up to the last (all of them when there are no more than nmax)."""
    if len(profs) <= nmax:
        return profs
    vds = np.array([p[0] for p in profs])
    e = drops(v3, y3)
    want = [vds[0], vds[-1]] + ([e[0][0], e[0][1]] if e else [])
    want += list(np.linspace(vds[0], vds[-1], nmax - len(want) + 2)[1:-1])
    keep = sorted({int(np.argmin(np.abs(vds - w))) for w in want})
    return [profs[k] for k in keep[:nmax]]


def fig_zprof(path, label, profs, strike):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    names = profs[0][1]
    nc = len(names) - 1
    ncol = 2 if nc > 2 else nc
    nrow = (nc + ncol - 1) // ncol
    fig, axs = plt.subplots(nrow, ncol, figsize=(6.2 * ncol, 3.8 * nrow), squeeze=False)
    seq = SEQ_COLORS[1:] if len(profs) <= 4 else [_ramp(SEQ_COLORS[1:], t) for t in np.linspace(0, 1, len(profs))]
    for c in range(nc):
        ax = axs.flat[c]
        for (vd, _, d), col in zip(profs, seq[-len(profs):]):
            ax.plot(d[:, 0], d[:, c + 1], "o-", ms=2.5, lw=1.4, color=col, label=f"Vd {vd:g} V")
        if all(np.all(d[:, c + 1] > 0) for _, _, d in profs) and "cm3" in names[c + 1]:
            ax.set_yscale("log")
        if strike:
            ax.axvspan(strike[0], strike[1], color=STRIKE_SIN_28[0], alpha=0.18, lw=0)
        ax.set_xlabel("z (um)")
        ax.set_ylabel(ZPROF_LABELS.get(names[c + 1], names[c + 1]))
        _style(ax)
    for ax in list(axs.flat)[nc:]:
        ax.axis("off")
    axs.flat[0].legend(frameon=False, fontsize=8)
    fig.suptitle(f"{label}: z profiles at the y of the strike centre (shaded: struck span)", x=0.01, ha="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ============================================================================ one case
def _fmt_drops(e):
    return "; ".join(f"{ib:.0f}->{ia:.0f} at {s:.2f}-{t:.2f} V" for s, t, ib, ia in e) or "none"


def run(case, n0, full, f=None, strike=None, vmax=None, out=None, quiet=False, from_onset=False):
    """Analyse one 3D case; write the figures and the summary JSON; return the summary."""
    case = resolve(case)
    if not case.endswith("_IdVd.csv"):
        raise SystemExit(f"{case}: the 3D curve must be <label>_IdVd.csv")
    d, label = os.path.dirname(case), os.path.basename(case)[:-len("_IdVd.csv")]
    out = out or os.path.join("figures", "rad3d", label)
    curves = {"case": read_idvd(case), "n0": read_idvd(resolve(n0)), "full": read_idvd(resolve(full))}
    v3, y3 = curves["case"]
    fe = feff(v3, y3, curves["n0"], curves["full"], vmax, from_onset=from_onset)
    sp = os.path.join(d, f"{label}_stripes.csv")
    stripes = read_stripes(sp) if os.path.exists(sp) else None
    profs = sorted((read_zprof(p) for p in glob.glob(os.path.join(d, f"{label}_zprof_Vd*.csv"))), key=lambda t: t[0])
    w = None
    if stripes is not None:
        w = stripes[0][-1] - stripes[0][0]
    elif profs:
        w = float(profs[0][2][-1, 0] - profs[0][2][0, 0])
    if strike is None and f is not None and w is not None:
        strike = (0.0, f * w)
    strike = tuple(float(z) for z in strike) if strike else None
    w = float(w) if w is not None else None
    summ = dict(label=label, case=case, n0=resolve(n0), full=resolve(full), f=f, strike=strike, W=w,
                f_eff=fe["f_eff"], rms=fe["rms"], feff_dmin=FEFF_DMIN, from_onset=from_onset, vmax=fe["vmax"])
    if fe["f_eff"] is not None:
        vr = fe["v"][fe["region"]]
        summ.update(region_vd=[float(vr[0]), float(vr[-1])], region_points=int(len(vr)),
                    feff_vd=dict(min=float(fe["fv"].min()), median=float(np.median(fe["fv"])), max=float(fe["fv"].max())),
                    ratio=(fe["f_eff"] / f) if f else None)
    named = [(k, upto(curves[c], fe["vmax"])) for k, c in (("3D", "case"), ("N0", "n0"), ("X", "full"))]
    if fe["f_eff"] is not None:
        named.append(("PC f_eff", (fe["v"], (1 - fe["f_eff"]) * fe["n"] + fe["f_eff"] * fe["x"])))
    if f is not None:
        named.append(("PC f", (fe["v"], (1 - f) * fe["n"] + f * fe["x"])))
    summ["drops"] = {k: drops(*c) for k, c in named}
    summ["onset"] = {k: onset(*c) for k, c in named}
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    fig_idvd(f"{out}_IdVd.png", label, fe, f, curves)
    files = [f"{out}_IdVd.png"]
    if stripes is not None:
        edges, sv, si = stripes
        keep = sv <= fe["vmax"] + 1e-9                  # the same Vd range as the curves (upto)
        sv, si = sv[keep], si[keep]
        summ["stripes"] = dict(edges=[float(z) for z in edges], rows=int(len(sv)), sum_check_abs=None,
                               sum_check_rel=None, per=[])
        if len(sv):
            st = stripe_view(edges, sv, si, v3, y3, strike)
            summ["stripes"].update(sum_check_abs=st["sum_abs"], sum_check_rel=st["sum_rel"], per=st["stripes"])
            fig_stripes(f"{out}_stripes.png", label, edges, sv, st, strike, curves, fe["vmax"])
            files.append(f"{out}_stripes.png")
    if profs:
        summ["zprof_vd"] = [p[0] for p in profs]
        shown = zprof_pick(profs, *upto(curves["case"], fe["vmax"]))
        summ["zprof_vd_shown"] = [p[0] for p in shown]
        fig_zprof(f"{out}_zprof.png", label, shown, strike)
        files.append(f"{out}_zprof.png")
    with open(f"{out}_summary.json", "w") as fh:
        json.dump(summ, fh, indent=1)
    files.append(f"{out}_summary.json")
    summ["files"] = files
    if not quiet:
        report(summ)
    return summ


def report(s):
    print(f"{s['label']}: W {s['W']} um, f {s['f']}, struck span {s['strike']}")
    if s["f_eff"] is None:
        print(f"  f_eff: not defined (no Vd up to {s['vmax']:g} V with Id_N0 - Id_X >= {FEFF_DMIN:g} mA/mm"
              + (" after the onset of X)" if s["from_onset"] else ")"))
    else:
        r = s["feff_vd"]
        print(f"  f_eff {s['f_eff']:.4f}" + (f" (f_eff / f {s['ratio']:.3f})" if s.get("ratio") else "") +
              f", rms {s['rms']:.2f} mA/mm over Vd {s['region_vd'][0]:g}-{s['region_vd'][1]:g} V ({s['region_points']} points"
              + (", after the onset of X" if s["from_onset"] else "") + ");"
              f" f_eff(Vd) {r['min']:.3f} / {r['median']:.3f} / {r['max']:.3f} (min / median / max)")
    for k, e in s["drops"].items():
        print(f"  {k:9s} onset {s['onset'][k]} V; drops: {_fmt_drops(e)}")
    if "stripes" in s:
        st = s["stripes"]
        ab, rel = st["sum_check_abs"], st["sum_check_rel"]
        if not st["rows"]:
            print(f"  stripes: {len(st['edges']) - 1}; no stripe rows at Vd <= {s['vmax']:g} V (the Vd range of the "
                  "curves): nothing to show or check")
        elif ab is None:
            print(f"  stripes: {len(st['edges']) - 1}; sum of I_k against Id: n/a (no stripe row lies in the Vd range of "
                  "the 3D Id-Vd curve)")
        else:
            print(f"  stripes: {len(st['per'])}; sum of I_k against Id: max {ab:.3g} mA/mm, "
                  + (f"{rel:.2g} relative where Id > 1 mA/mm" if rel is not None else "relative n/a (|Id| <= 1 mA/mm)")
                  + (" (OVER the port spec's 1e-3: check the stripe integrator)" if rel is not None and rel > 1e-3
                     else ""))
        for p in st["per"]:
            e = p["drops"]
            print(f"    z {p['zlo']:.3g}-{p['zhi']:.3g}{' struck' if p['struck'] else '       '}  j at the last Vd "
                  f"{p['j_last']:.1f} mA/mm; onset {e[0][0] if e else None} V; drops: {_fmt_drops(e)}")
    if "zprof_vd" in s:
        print(f"  z profiles at {len(s['zprof_vd'])} Vd; drawn at Vd {', '.join(f'{v:g}' for v in s['zprof_vd_shown'])}")
    print("  wrote " + ", ".join(s["files"]))


# ============================================================================ self-test
def _write_idvd(path, v, i):
    with open(path, "w") as fh:
        for a, b in zip(v, i):
            fh.write(f"{a:.4f}, {b:.10g}, {b:.10g}, 300.0\n")


def selftest():
    """Synthetic checks; returns the number of failures."""
    fails = []

    def check(ok, what):
        print(("PASS " if ok else "FAIL ") + what)
        if not ok:
            fails.append(what)

    rng = np.random.default_rng(5)
    v = np.round(np.arange(0.0, 4.0001, 0.1), 4)
    n = 900.0 * np.tanh(v / 1.2) + 15.0 * v                                     # no-strike curve
    x = n * (1.0 - 0.85 / (1.0 + np.exp(-(v - 0.8) / 0.03))) + 4.0 * np.clip(v - 0.8, 0, None)   # drop at 0.8 V, creep
    for f_true, noise in ((0.37, 0.0), (0.37, 0.3), (0.5, 0.3), (0.12, 0.2), (0.9, 0.3)):
        y = (1 - f_true) * n + f_true * x + noise * rng.standard_normal(len(v))
        fe = feff(v, y, (v, n), (v, x))
        check(fe["f_eff"] is not None and abs(fe["f_eff"] - f_true) < 1e-3,
              f"f_eff {fe['f_eff']:.5f} recovers f {f_true} (noise {noise} mA/mm)")
    # the 3D curve on a finer grid and a shorter range than the references, f_eff only up to vmax
    vf = np.round(np.arange(0.0, 3.5001, 0.05), 4)
    nf, xf = np.interp(vf, v, n), np.interp(vf, v, x)
    fe = feff(vf, 0.63 * nf + 0.37 * xf, (v, n), (v, x), vmax=2.5)
    check(abs(fe["f_eff"] - 0.37) < 1e-3 and abs(fe["vmax"] - 2.5) < 1e-9 and fe["v"][-1] <= 2.5 + 1e-9,
          f"f_eff {fe['f_eff']:.5f} on a 0.05 V grid with vmax 2.5")
    # points before the full-width drop (D < 20 mA/mm) are left out, whatever the 3D curve does there
    y = 0.63 * n + 0.37 * x
    y[v < 0.6] += 50.0
    fe = feff(v, y, (v, n), (v, x))
    check(abs(fe["f_eff"] - 0.37) < 1e-3 and fe["v"][fe["region"]][0] >= 0.7 - 1e-9,
          f"f_eff {fe['f_eff']:.5f} ignores Vd before the switched region (starts {fe['v'][fe['region']][0]:g} V)")
    fe = feff(v, n, (v, n), (v, n - 5.0))
    check(fe["f_eff"] is None, "f_eff undefined when the full-width strike switches less than 20 mA/mm")
    fe = feff(v, y, (v, n), (v, x), from_onset=True)
    check(abs(fe["f_eff"] - 0.37) < 1e-3 and abs(fe["v"][fe["region"]][0] - 0.8) < 1e-9,
          f"--from-onset: f_eff {fe['f_eff']:.5f} from the Vd after X's onset ({fe['v'][fe['region']][0]:g} V)")
    # onsets by the table rule
    check(abs(onset(v, x) - 0.7) < 1e-9, f"onset of X {onset(v, x)} V (synthetic drop centred at 0.8 V)")
    # the c3d plane counts of the 3D plan (one strike edge at W/2)
    from radparams import c3d3, c3d3_planes
    counts = [len(c3d3_planes(w, [w / 2])) for w in (0.25, 0.5, 1.0, 2.0, 4.0)]
    check(counts == [9, 13, 15, 19, 21], f"c3d z planes {counts} at W 0.25-4 (plan: 9 13 15 19 21)")
    check(c3d3(1.0, [0.5]).endswith("W3d=1;zSpac0=1;zSpac1=1;meshZ={0.5 0.015}"), "c3d3 lever string, W 1, edge 0.5")
    check(c3d3(1.0, [0.0, 0.5]) == c3d3(1.0, ["*", 0.5]) == c3d3(1.0, [0.5]) and len(c3d3_planes(1.0, [0.0, 0.5])) == 15,
          "c3d3: a strike limit on a wall (0 or *) is not an edge (strike z 0..0.5 in W 1: 15 planes)")
    check(c3d3(1.0, spots=[0.0]).endswith("zSpac0=0.015;zSpac1=1") and len(c3d3_planes(1.0, spots=[0.3])) == 15,
          "c3d3: a spot on the wall refines that wall, a spot inside gets its own 15 nm line")
    # files in the contract format through run(): f 0.5, W 1, stripes 0..1 with the strike over 0..0.5
    with tempfile.TemporaryDirectory() as t:
        edges = np.array([0.0, 0.177, 0.295, 0.4262, 0.5, 0.5738, 0.705, 0.823, 1.0])
        mid = 0.5 * (edges[1:] + edges[:-1])
        jk = np.where(mid[None, :] < 0.5, x[:, None], n[:, None])               # struck stripes carry X, the others N0
        ik = jk * np.diff(edges)[None, :] / (edges[-1] - edges[0])
        _write_idvd(os.path.join(t, "syn_IdVd.csv"), v, ik.sum(axis=1))
        _write_idvd(os.path.join(t, "n0_IdVd.csv"), v, n)
        _write_idvd(os.path.join(t, "x_IdVd.csv"), v, x)
        with open(os.path.join(t, "syn_stripes.csv"), "w") as fh:
            fh.write("# z_edges_um: " + " ".join(f"{z:g}" for z in edges) + "\n")
            for a, row in zip(v, ik):
                fh.write(f"{a:.4f}, " + ", ".join(f"{q:.10g}" for q in row) + "\n")
        zp = np.linspace(0.0, 1.0, 15)
        for vd, depth in [(0.5, 1.0), (1.5, 0.02)] + [(q, 0.02) for q in (1.0, 2.0, 2.5, 3.0, 3.5, 4.0)]:
            with open(os.path.join(t, f"syn_zprof_Vd{vd:.2f}.csv"), "w") as fh:
                fh.write(", ".join(ZPROF_NAMES) + "\n")
                for z in zp:
                    inside = z < 0.5
                    fh.write(f"{z:.4f}, {1e19 * (depth if inside else 1.0):.4g}, {(5e17 if inside else 1e15):.4g}, "
                             f"{400 + 300 * inside:.4g}, {-1e5 * (1 + inside):.4g}\n")
        s = run(os.path.join(t, "syn_IdVd.csv"), os.path.join(t, "n0_IdVd.csv"), os.path.join(t, "x_IdVd.csv"),
                f=0.5, out=os.path.join(t, "out", "syn"), quiet=True)
        check(abs(s["f_eff"] - 0.5) < 1e-3, f"run(): f_eff {s['f_eff']:.5f} of the stripe-built case (f 0.5)")
        check(s["stripes"]["sum_check_abs"] < 1e-6, f"stripe currents sum to Id ({s['stripes']['sum_check_abs']:.2g} mA/mm)")
        per = s["stripes"]["per"]
        check([p["struck"] for p in per] == list(mid < 0.5), "struck stripes from --f 0.5 and W 1")
        check(all((p["drops"][0][0] if p["drops"] else None) == (onset(v, x) if p["struck"] else None) for p in per),
              "struck stripes drop at X's onset, the others do not drop")
        sh = s["zprof_vd_shown"]
        check(len(s["zprof_vd"]) == 8 and 2 <= len(sh) <= ZPROF_MAX and sh[0] == 0.5 and sh[-1] == 4.0,
              f"z profiles read at {len(s['zprof_vd'])} Vd, drawn at {sh} (first and last kept)")
        check(all(os.path.getsize(p) > 0 for p in s["files"]) and len(s["files"]) == 4,
              "figures and summary written: " + ", ".join(os.path.basename(p) for p in s["files"]))
        s = run(os.path.join(t, "syn_IdVd.csv"), os.path.join(t, "n0_IdVd.csv"), os.path.join(t, "x_IdVd.csv"),
                f=0.5, vmax=0.5, out=os.path.join(t, "out", "syn_v05"), quiet=True)
        check(s["stripes"]["rows"] == 6 and all(not p["drops"] for p in s["stripes"]["per"]),
              f"--vmax 0.5 (before X's onset at 0.7 V) cuts the stripe rows to {s['stripes']['rows']} and leaves no "
              "stripe drop")
        with open(os.path.join(t, "late_stripes.csv"), "w") as fh:          # stripe rows only past the curves' Vd
            fh.write("# z_edges_um: " + " ".join(f"{z:g}" for z in edges) + "\n")
            for a, row in zip(v + 5.0, ik):
                fh.write(f"{a:.4f}, " + ", ".join(f"{q:.10g}" for q in row) + "\n")
        _write_idvd(os.path.join(t, "late_IdVd.csv"), v, ik.sum(axis=1))
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                s = run(os.path.join(t, "late_IdVd.csv"), os.path.join(t, "n0_IdVd.csv"), os.path.join(t, "x_IdVd.csv"),
                        f=0.5, out=os.path.join(t, "out", "late"))
                s2 = dict(s, stripes=dict(s["stripes"], rows=3, sum_check_abs=None, sum_check_rel=None))
                report(s2)
                report(dict(s, stripes=dict(s["stripes"], rows=3, sum_check_abs=2e-7, sum_check_rel=None)))
            ok = s["stripes"]["rows"] == 0 and "no stripe rows" in buf.getvalue() and "n/a" in buf.getvalue()
        except Exception as e:                                                   # noqa: BLE001
            ok = False
            buf.write(f"{type(e).__name__}: {e}")
        check(ok, "stripe rows outside the curves' Vd, or no rows to check the sum on: reported, no crash"
              + ("" if ok else f" ({buf.getvalue().strip().splitlines()[-1]})"))
    print(f"selftest: {len(fails)} failure(s)")
    return len(fails)


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("case", nargs="?")
    ap.add_argument("--n0")
    ap.add_argument("--full")
    ap.add_argument("--f", type=float)
    ap.add_argument("--strike", nargs=2, type=float, metavar=("ZLO", "ZHI"))
    ap.add_argument("--vmax", type=float)
    ap.add_argument("--out")
    ap.add_argument("--from-onset", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return 1 if selftest() else 0
    if not (a.case and a.n0 and a.full):
        ap.error("need <case_IdVd.csv>, --n0 and --full (or --selftest)")
    run(a.case, a.n0, a.full, f=a.f, strike=tuple(a.strike) if a.strike else None, vmax=a.vmax, out=a.out,
        from_onset=a.from_onset)
    return 0


if __name__ == "__main__":
    sys.exit(main(cli(__doc__, 1)))
