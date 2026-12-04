"""Which damaged spot ("pocket") switches when, and is every switch a drop? (2026-12-03, step-mechanism re-check on
the fixed field-plate contact box.) For each vdCuts run (drivers/radIV.tcl vdCuts=1) and each pocket of
plot_pocketVolts.POCKETS (stress band + the first N strikes, N from --nstr or the label's _N<k> suffix):
  - the voltage across it (integral of |Ey| over its y range, 1 nm below the AlGaN/GaN interface) at Vd 0.1 and
    where it first reaches 0.5 V;
  - its switch: the first Vd at which the pocket voltage rises by at least SLOPE V per V of drain voltage on two
    consecutive 0.1 V steps (the pocket starts taking most of the extra drain voltage), with the pocket voltage
    there, the peak barrier fill (IonAcceptor at x 0.008 um, if cut) before and after, and the Id dip over the
    switch (Id at the onset minus the lowest Id up to the end of the steep rise);
  - where the peak barrier fill first reaches FULL (3.3e18 cm^-3, the low end of the full occupancy of
    step-mechanism.md);
then every drop (mode 'hyst' of common.drop_episodes, at least DROP_MIN_TABLE = 8 mA/mm), attributed as in
plot_pocketVolts to the pocket whose voltage jumps most across it, with that pocket's voltage at the drop start.
Cut resolution: print1d resamples to 500 points along y (kb/numerics/flooxs-gotchas.md); the integrals are robust.
usage: python3 analysis/pocketSwitches.py [--nstr k] <task dir> [<task dir> ...]"""
import glob
import json
import re
import sys

import numpy as np

import vdcuts
from common import DROP_MIN_TABLE, drop_episodes
from plot_pocketVolts import POCKETS, pocket_volts

SLOPE = 0.7       # V/V on two consecutive steps: switch onset
FULL = 3.3e18     # cm^-3, peak barrier fill at full occupancy
NAMES = ["stress band", "y 0.8", "y 1.6", "y 2.4"]


def peak_fill(c, vds, k):
    a, b = POCKETS[k][1]
    out = []
    for vd in vds:
        y, f = c[vd]["IonAcceptor_x0.008"]
        out.append(f[(y >= a) & (y < b)].max())
    return np.array(out)


def analyse(task, nstr=None):
    lab = json.load(open(f"{task}/params.json"))["label"]
    if nstr is None:
        m = re.search(r"_N(\d)$", lab)
        nstr = int(m.group(1)) if m else 0
    c = vdcuts.load(glob.glob(f"{task}/*_vdcuts.txt")[0])
    iv = np.loadtxt(glob.glob(f"{task}/*_IdVd.csv")[0], delimiter=",", usecols=(0, 1))
    v, i = iv[:, 0], iv[:, 1]
    vds, pv = pocket_volts(c)
    idv = np.interp(vds, v, i)
    bar = "IonAcceptor_x0.008" in c[vds[0]]
    have = list(range(1 + nstr))
    pockets = []
    for k in have:
        p = dict(k=k, name=NAMES[k], v01=pv[0, k], vmax=pv[:, k].max())
        hit = np.nonzero(pv[:, k] >= 0.5)[0]
        p["vd05"] = vds[hit[0]] if len(hit) else None
        mf = peak_fill(c, vds, k) if bar else None
        if bar:
            p["fill0"] = mf[0]
            full = np.nonzero(mf >= FULL)[0]
            p["vdfull"] = vds[full[0]] if len(full) else None
        sl = np.diff(pv[:, k]) / np.diff(vds)
        on = next((r for r in range(len(sl) - 1) if sl[r] >= SLOPE and sl[r + 1] >= SLOPE), None)
        if on is not None:
            e = on
            while e < len(sl) and sl[e] >= SLOPE:
                e += 1
            p.update(on=vds[on], von=pv[on, k], end=vds[e], vend=pv[e, k], id_on=idv[on],
                     dip=idv[on] - idv[on:e + 1].min())
            if bar:
                p["fill"] = (mf[on], mf[e])
        pockets.append(p)
    drops = []
    for s, k in drop_episodes(v, i, DROP_MIN_TABLE, "hyst"):
        r0, r = int(np.argmin(np.abs(vds - v[s]))), int(np.argmin(np.abs(vds - v[k])))
        who = have[int(np.argmax((pv[r] - pv[r0])[have]))]
        drops.append(dict(a=v[s], b=v[k], ia=i[s], ib=i[k], who=who, vp=pv[r0, who], vpb=pv[r, who],
                          others=pv[r0, have]))
    return lab, pockets, drops


def main(argv):
    nstr = None
    if argv[:1] == ["--nstr"]:
        nstr, argv = int(argv[1]), argv[2:]
    for t in argv:
        lab, pockets, drops = analyse(t, nstr)
        print(f"== {lab}")
        for p in pockets:
            s = f"  {p['name']:11s} V(0.1) {p['v01']:.2f}  max {p['vmax']:.2f}  0.5 V at " + \
                (f"{p['vd05']:.1f}" if p['vd05'] is not None else "-")
            if "fill0" in p:
                s += f"  fill rest {p['fill0']:.1e}, full at " + (f"{p['vdfull']:.1f}" if p['vdfull'] else "-")
            if "on" in p:
                s += (f"\n              switch {p['on']:.1f}-{p['end']:.1f} V: {p['von']:.2f} -> {p['vend']:.2f} V,"
                      f" Id {p['id_on']:.0f} dip {p['dip']:.1f}")
                if "fill" in p:
                    s += f", fill {p['fill'][0]:.1e} -> {p['fill'][1]:.1e}"
            else:
                s += "\n              no switch"
            print(s)
        for d in drops:
            print(f"  drop {d['a']:.1f}-{d['b']:.1f} V  {d['ia']:.0f} -> {d['ib']:.0f} ({d['ia'] - d['ib']:.0f})"
                  f"  {NAMES[d['who']]}: {d['vp']:.2f} -> {d['vpb']:.2f} V   all at start "
                  + " ".join(f"{x:.2f}" for x in d["others"]))


if __name__ == "__main__":
    main(sys.argv[1:])
