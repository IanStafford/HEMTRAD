"""Node-by-node comparison of two FLOOXS struct states on the same mesh (e.g. one stress solved along two Vd paths).
Reads the .str or .str.gz text format: `c x y z` coordinates, the `s` line of solution names, `r` region headers and
`n <node> <values...>` rows. Fields are matched by name, so states written with different solution sets compare on
the fields both have. Refuses states whose coordinates differ (different meshes).
For every field and region (AlGaN, GaN, Nitride): the largest absolute difference and where it is, the largest and
rms relative difference (relative to max(|b|, 1e-3 x the field's largest |b| in that region)). With --window, the
damage window instead (AlGaN and GaN, x <= 0.05 um, y >= 0.30 um, the damXmax / damY defaults of radIV), with the
relative difference floored at 10% of the window maximum and the largest |(a/b)^4 - 1| where b >= half the maximum,
which is what the E^4 field-scaled damage sees.
Model output only.
usage: python3 analysis/cmpState.py <state_a> <state_b> [fields] [--window]
    fields: comma-separated (default DevPsi,Qfn,Estress,EstressT)"""
import gzip
import math
import sys

sys.path.insert(0, "analysis")
from common import cli  # noqa: E402


def load(fn):
    """(solution names, {(region, node): values}, [(x, y) in cm per node])."""
    names, reg, data, coords = None, None, {}, []
    opener = gzip.open if fn.endswith(".gz") else open
    with opener(fn, "rt") as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            k = t[0]
            if k == "c":
                coords.append((float(t[1]), float(t[2])))
            elif k == "s":
                names = t[1:]
            elif k == "r":
                reg = t[2]
            elif k == "i":
                reg = None  # interface blocks: not compared
            elif k == "n" and reg is not None:
                data[(reg, int(t[1]))] = [float(v) for v in t[2:]]
    return names, data, coords


def main(args):
    window = "--window" in args
    pos = [a for a in args if a != "--window"]
    fa, fb = pos[0], pos[1]
    fields = (pos[2] if len(pos) > 2 else "DevPsi,Qfn,Estress,EstressT").split(",")
    na, da, ca = load(fa)
    nb, db, cb = load(fb)
    if ca != cb:
        sys.exit("the two states have different coordinates (different meshes); refusing to compare")
    if set(da) != set(db):
        sys.exit("the two states have different region/node sets; refusing to compare")
    print(f"{len(da)} region nodes; a = {fa}; b = {fb}")
    regions = ("AlGaN", "GaN") if window else ("AlGaN", "GaN", "Nitride")
    for fld in fields:
        if fld not in na or fld not in nb:
            print(f"{fld}: not in both states, skipped")
            continue
        ja, jb = na.index(fld), nb.index(fld)
        for reg in regions:
            keys = [k for k in da if k[0] == reg]
            if window:
                keys = [k for k in keys if ca[k[1]][0] * 1e4 <= 0.05 and ca[k[1]][1] * 1e4 >= 0.30]
            if not keys:
                continue
            vals = [(da[k][ja], db[k][jb]) for k in keys]
            scale = max(abs(b) for _, b in vals) or 1.0
            floor = (0.1 if window else 1e-3) * scale
            rel = [abs(a - b) / max(abs(b), floor) for a, b in vals]
            i = max(range(len(rel)), key=lambda m: rel[m])
            x, y = ca[keys[i][1]]
            rms = math.sqrt(sum(r * r for r in rel) / len(rel))
            line = (f"{fld:10s} {reg:8s} n={len(vals):6d} max|a-b|={max(abs(a - b) for a, b in vals):.3e} "
                    f"(max |b| {scale:.3e}) max rel={rel[i]:.2e} at x={x * 1e4:.4f} y={y * 1e4:.4f} um, rms rel={rms:.2e}")
            if window:
                e4 = [abs((a / b) ** 4 - 1.0) for a, b in vals if b >= 0.5 * scale]
                line += f", max |(a/b)^4-1| (b >= half max)={max(e4):.2e}"
            print(line)


if __name__ == "__main__":
    main(cli(__doc__, 2))
