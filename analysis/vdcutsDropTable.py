"""Table of the drops of vdCuts runs (drivers/radIV.tcl vdCuts=1) and what switches at each one: for every drop
(a run of falling Id of at least 8 mA/mm, mode 'hyst' of common.drop_episodes) the y position and size of the
largest rise of the filled traps mid-barrier (IonAcceptor at x 0.008 um, if cut; otherwise the largest fall of the
2DEG density), the barrier/2DEG electron temperature there, and the 2DEG density and lateral field at that spot
before and after.
usage: python3 analysis/vdcutsDropTable.py <task dir> [<task dir> ...]"""
import glob
import json
import sys

import numpy as np

import vdcuts
from common import DROP_MIN_TABLE, cli, drop_episodes


def at(c, vd, lab, y0):
    y, val = c[vd][lab]
    return val[np.argmin(np.abs(y - y0))]


def table(task):
    lab = json.load(open(f"{task}/params.json"))["label"]
    c = vdcuts.load(glob.glob(f"{task}/*_vdcuts.txt")[0])
    iv = np.loadtxt(glob.glob(f"{task}/*_IdVd.csv")[0], delimiter=",", usecols=(0, 1))
    v, i = iv[:, 0], iv[:, 1]
    rows = []
    for s, k in drop_episodes(v, i, DROP_MIN_TABLE, "hyst"):
        a, b = round(v[s], 3), round(v[k], 3)
        bar = "IonAcceptor_x0.008" in c[a]
        if bar:
            y, fa = c[a]["IonAcceptor_x0.008"]
            _, fb = c[b]["IonAcceptor_x0.008"]
        else:                                   # no barrier cut: locate by the largest fall of the 2DEG density
            y, fa = c[a]["Elec"]
            _, fb = c[b]["Elec"]
            fa, fb = -np.log10(np.maximum(fa, 1)), -np.log10(np.maximum(fb, 1))
        m = (y > 0.2) & (y < 2.8)
        d = fb - fa
        j = np.argmax(np.where(m, d, -np.inf))
        y0 = y[j]
        r = dict(label=lab, vd=f"{a:g}-{b:g}", id=f"{i[s]:.0f}->{i[k]:.0f}", y=round(float(y0), 3),
                 n=f"{at(c, a, 'Elec', y0):.1e}->{at(c, b, 'Elec', y0):.1e}",
                 E=f"{at(c, a, 'Ey', y0):.1e}->{at(c, b, 'Ey', y0):.1e}",
                 Te=f"{at(c, a, 'TeTrap', y0):.0f}->{at(c, b, 'TeTrap', y0):.0f}")
        if bar:
            r["fill"] = f"{fa[j]:.1e}->{fb[j]:.1e}"
            r["TeBar"] = f"{at(c, a, 'TeTrap_x0.008', y0):.0f}->{at(c, b, 'TeTrap_x0.008', y0):.0f}"
        rows.append(r)
    return lab, v[-1], rows


if __name__ == "__main__":
    cli(__doc__)
    for t in sys.argv[1:]:
        lab, vend, rows = table(t)
        print(f"== {lab} (to {vend:g} V)")
        for r in rows:
            extra = f" barrier fill {r['fill']} TeBar {r['TeBar']} K" if "fill" in r else ""
            print(f"  {r['vd']:>9} V  Id {r['id']:>9}  at y {r['y']:.3f}: n {r['n']}  E {r['E']}  Te {r['Te']} K{extra}")
