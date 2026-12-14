"""Field-plate slide (2026-12-14): GIFs of the electric-field cross-section of the unirradiated (trap-free) device
at one off-state bias as the field plate (FP) slides from source to drain, grounded and floating, a side-by-side
GIF, a floating-minus-grounded difference GIF and a static difference figure. Model output only.

usage: ~/venvs/render/bin/python analysis/plot_fpSlide.py <runs dir> <out dir> [--fps 3] [--blend 0]

--fps: simulated positions per second (each position is held 1/fps s). --blend N: N cross-fade frames between
neighbouring positions (BLEND_MS each, smoothstep weights), so the GIFs move fluidly. The in-between frames are
pixel blends of two simulated frames, not solutions at in-between plate positions; the held frames are the
simulated ones. 0 (default) = no blending.

<runs dir> holds one directory per run of drivers/fpSlide.tcl, named gr_y<fpY0> (grounded) and fl_y<fpY0>
(floating), each with <name>_map.vtk and <name>_summary.txt (e.g. results/fpslide/gr_y+0.300/gr_y+0.300_map.vtk).
Writes to <out dir>: fpslide_grounded.gif, fpslide_floating.gif, fpslide_side_by_side.gif, fpslide_diff.gif,
fpslide_diff.png and fpslide_frames.csv (per position: peak channel field, floating FP potential).

|E| = |grad DevPsi| per triangle (piecewise linear potential, so constant on each triangle), in V/cm. FLOOXS writes
XML VTK under a .vtk name (vtkXMLUnstructuredGridReader); coordinates are cm, x = depth (down), y = along the
channel. The channel profile is the lateral field |E_y| at the GaN node row nearest x = 0.016 um (1 nm below the
AlGaN/GaN interface), area-weighted from the GaN triangles; its peak is searched between the gate foot's drain edge
(y 0.125 um, less 0.05) and y 3.2 um (the drain doping edge is 3.285), away from the contact regions. DevPsi is the negative of the electrostatic potential in this deck (the gate
at Vg -10 V sits 10 above the grounded FP), so E = +grad DevPsi and the floating FP potential in volts is DevPsi on
the grounded FP (0 V) minus DevPsi on the floating FP at the same position.
A run that did not reach the bias (summary "ok 0") is drawn as a grey placeholder panel naming the Vd it reached;
its field is not shown or compared (fpSlide 2026-12-14: grounded plates whose left edge is at y >= 1.5 um stop at
Vd ~13.1 V, where the plate pinches off the 2DEG under it and the 2DEG between gate and plate is cut off from both
contacts).
"""
import csv
import glob
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
import numpy as np
import vtk
from matplotlib.cm import ScalarMappable
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize, TwoSlopeNorm
from PIL import Image
from vtk.util.numpy_support import vtk_to_numpy as v2n

from common import cli

# chart ink and colours (dataviz reference palette; the line pair validated: CVD dE 24.7, normal 33.6)
SURF, INK, INK2, MUTED, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
C_GR, C_FL = "#2a78d6", "#eb6834"
METAL = "#b9b7ad"
BLANK = "#f0efec"        # placeholder fill for a run without a converged solution
SEQ = LinearSegmentedColormap.from_list("blue_seq", [SURF, "#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf",
                                                     "#184f95", "#0d366b"])
DIV = LinearSegmentedColormap.from_list("blue_red", ["#0d366b", "#3987e5", "#9ec5f4", "#f0efec", "#f2a3a2",
                                                     "#e34948", "#8f1d1c"])
XROW = 0.016            # um, channel row
YR = (-1.30, 3.46)      # um, plotted channel range (device -1.25 .. 3.41)
XR = (-0.62, 0.45)      # um, plotted depth range (FP top -0.57; 2DEG at 0.015)
LOGE = (4.0, 6.8)       # log10 |E| (V/cm) colour range
GATE_FOOT = (-0.125, 0.125)
PEAK_WIN = (0.075, 3.2)  # um, window of the channel-peak search
BLEND_MS = 45           # ms per cross-fade frame (--blend)
END_HOLD_MS = 1500      # ms on the last position before the loop restarts
PICK = (0.3, 0.7, 1.1)  # um, FP left edges in the static figure: the device's own position, and two over the drift
                        # region (1.1: the grounded plate's lowest peak); evenly spaced positions if any is missing
# Helvetica: Nimbus Sans is URW's metric-compatible Helvetica clone (urw-base35, the font fontconfig serves for
# "Helvetica" on Linux); matplotlib has no raster Helvetica. DejaVu Sans covers any glyph Nimbus lacks.
TITLE_PT, TITLE_PNG_PT, SUB_PT = 18, 20, 11
plt.rcParams.update({"font.family": ["Nimbus Sans", "DejaVu Sans"], "font.size": 10, "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.titlecolor": INK, "figure.facecolor": SURF,
                     "axes.facecolor": SURF, "savefig.facecolor": SURF})


def read_map(path):
    r = vtk.vtkXMLUnstructuredGridReader()
    r.SetFileName(path)
    r.Update()
    g = r.GetOutput()
    P = v2n(g.GetPoints().GetData())[:, :2] * 1.0e4          # um: [:,0] = x depth, [:,1] = y channel
    conn = v2n(g.GetCells().GetConnectivityArray())
    off = v2n(g.GetCells().GetOffsetsArray())
    assert np.all(np.diff(off) == 3), "expected a triangle mesh"
    tri = conn.reshape(-1, 3)
    mat = v2n(g.GetPointData().GetArray("MatID")).astype(int)
    psi = v2n(g.GetPointData().GetArray("DevPsi")).astype(float)
    return P, tri, mat, psi


def tri_field(P, tri, psi):
    """Per-triangle gradient of psi (V/cm): returns (Ex, Ey, |E|, signed area in um^2)."""
    x, y, s = P[tri][:, :, 0], P[tri][:, :, 1], psi[tri]
    det = (x[:, 1] - x[:, 0]) * (y[:, 2] - y[:, 0]) - (x[:, 2] - x[:, 0]) * (y[:, 1] - y[:, 0])
    det = np.where(np.abs(det) < 1e-14, np.nan, det)
    gx = ((s[:, 1] - s[:, 0]) * (y[:, 2] - y[:, 0]) - (s[:, 2] - s[:, 0]) * (y[:, 1] - y[:, 0])) / det
    gy = ((x[:, 1] - x[:, 0]) * (s[:, 2] - s[:, 0]) - (x[:, 2] - x[:, 0]) * (s[:, 1] - s[:, 0])) / det
    gx, gy = gx * 1e4, gy * 1e4                               # V/um -> V/cm
    return gx, gy, np.hypot(gx, gy), det                      # DevPsi = -V, so E = +grad DevPsi


class Frame:
    def __init__(self, path):
        self.path = path
        name = os.path.basename(path)[:-len("_map.vtk")]
        m = re.match(r"(gr|fl)_y([+-]\d+\.\d+)$", name)
        assert m, f"unexpected run name {name}"
        self.mode, self.y0 = m.group(1), float(m.group(2))
        summ = open(path[:-len("_map.vtk")] + "_summary.txt").read()
        kv = dict(zip(summ.split()[::2], summ.split()[1::2]))
        self.ok = kv.get("ok") == "1"
        self.vd, self.vg = float(kv["Vd_reached"]), float(kv["Vg_reached"])
        self.fplen = 0.44 if kv.get("fpLen", "default") == "default" else float(kv["fpLen"])
        self.P, self.tri, self.mat, self.psi = read_map(path)
        self.tmat = self.mat[self.tri[:, 0]]
        assert np.all(self.mat[self.tri] == self.tmat[:, None]), "a triangle spans two materials"
        self.ex, self.ey, self.e, self.det = tri_field(self.P, self.tri, self.psi)
        self.metal_id = self._metal_id()
        self.gan_id = self.tmat.max()
        assert self.P[self.mat == self.gan_id][:, 0].max() > 1.0, "highest MatID is not the GaN buffer"
        cx = self.P[self.tri][:, :, 0].mean(1)
        self.fp_tris = (self.tmat == self.metal_id) & (cx < -0.30 + 1e-6)
        self.psi_fp = float(np.mean(self.psi[np.unique(self.tri[self.fp_tris])]))
        self.yc, self.ec = self._channel()

    def _metal_id(self):
        """The Metal MatID: the material of the FP layer (x < -0.30 um), the only one above the passivation."""
        cx = self.P[self.tri][:, :, 0].mean(1)
        ids = np.unique(self.tmat[cx < -0.305])
        assert len(ids) == 1, f"more than one material above the passivation: {ids}"
        return int(ids[0])

    def _channel(self):
        g = self.tmat == self.gan_id
        t, w = self.tri[g], np.abs(np.nan_to_num(self.det[g]))
        W, G = np.zeros(len(self.P)), np.zeros(len(self.P))
        for k in range(3):
            np.add.at(W, t[:, k], w)
            np.add.at(G, t[:, k], w * np.abs(np.nan_to_num(self.ey[g])))
        xs = np.unique(np.round(self.P[self.mat == self.gan_id][:, 0], 6))
        x0 = xs[np.argmin(np.abs(xs - XROW))]
        m = (self.mat == self.gan_id) & (np.abs(self.P[:, 0] - x0) < 1e-6) & (W > 0)
        o = np.argsort(self.P[m][:, 1])
        return self.P[m][o, 1], (G[m] / W[m])[o]

    def outline(self):
        """Region boundary edges: every edge that belongs to one triangle only (FLOOXS duplicates interface nodes
        per region, so each region's boundary is a free edge)."""
        e = np.sort(np.concatenate([self.tri[:, [0, 1]], self.tri[:, [1, 2]], self.tri[:, [2, 0]]]), axis=1)
        u, c = np.unique(e, axis=0, return_counts=True)
        seg = self.P[u[c == 1]][:, :, ::-1]                    # (y, x)
        return seg


def no_solution_note(fr):
    return (f"No converged solution at Vds 28 V: the ramp stopped at {fr.vd:.1f} V,\n"
            "where the grounded plate pinches off the 2DEG under it. The 2DEG between the gate\n"
            "and the plate is then cut off from both contacts, and the DC solve does not converge.")


def draw_map(ax, fr, values, cmap, norm, title=None, note=None):
    """values: per-triangle data (metal triangles are drawn as metal). values None: a grey placeholder with the
    outline, the metal and `note` (default: the no-solution note), for a run that did not reach the bias."""
    keep = fr.tmat != fr.metal_id
    pc = None
    if values is None:
        ax.set_facecolor(BLANK)
        ax.text(0.5, 0.36, note or no_solution_note(fr), transform=ax.transAxes, ha="center", va="center",
                fontsize=9.5, color=INK2, linespacing=1.5,
                bbox=dict(boxstyle="round,pad=0.6", fc=SURF, ec=AXIS, lw=0.8), zorder=5)
    else:
        T = mtri.Triangulation(fr.P[:, 1], fr.P[:, 0], fr.tri)
        T.set_mask(~keep)
        pc = ax.tripcolor(T, facecolors=np.where(keep, values, np.nan), cmap=cmap, norm=norm, shading="flat",
                          rasterized=True)
    Tm = mtri.Triangulation(fr.P[:, 1], fr.P[:, 0], fr.tri)
    Tm.set_mask(keep)
    ax.tripcolor(Tm, facecolors=np.zeros(len(fr.tri)), cmap=LinearSegmentedColormap.from_list("m", [METAL, METAL]),
                 shading="flat", rasterized=True)
    ax.add_collection(LineCollection(fr.outline(), colors=INK2, linewidths=0.4, alpha=0.6))
    ax.set_xlim(*YR)
    ax.set_ylim(XR[1], XR[0])
    ax.set_ylabel("depth x (µm)")
    ax.tick_params(labelbottom=False)
    ax.text(fr.y0 + fr.fplen / 2, -0.585, "FP", ha="center", va="bottom", color=INK2, fontsize=9)
    ax.text(0.0, -0.215, "gate", ha="center", va="bottom", color=INK2, fontsize=9)
    ax.text(YR[0] + 0.03, 0.43, "S", color=INK2, fontsize=9, va="bottom")
    ax.text(YR[1] - 0.03, 0.43, "D", color=INK2, fontsize=9, va="bottom", ha="right")
    if title:
        ax.set_title(title, loc="left", fontsize=10, color=INK)
    return pc


def chan_peak(fr):
    m = (fr.yc >= PEAK_WIN[0]) & (fr.yc <= PEAK_WIN[1])
    i = np.argmax(np.where(m, fr.ec, -1.0))
    return fr.ec[i], fr.yc[i]


def draw_profile(ax, fr, color, ymax, label=None, ref=None):
    """Channel |E_y| of fr; ref (if given and converged): the grounded run, dashed. An unconverged fr gets a note."""
    ax.axvspan(fr.y0, fr.y0 + fr.fplen, color="#eef1f6", lw=0)
    ax.axvspan(*GATE_FOOT, color="#e9e7e1", lw=0)
    if ref is not None and ref.ok:
        ax.plot(ref.yc, ref.ec / 1e6, color=C_GR, lw=1.2, ls="--", alpha=0.8)
    ax.set_xlim(*YR)
    ax.set_ylim(0, ymax)
    ax.set_xlabel("position along the channel y (µm)")
    ax.set_ylabel("lateral |E_y| at the 2DEG (MV/cm)")
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if not fr.ok:
        ax.text(0.5, 0.55, f"no solution past Vds {fr.vd:.1f} V", transform=ax.transAxes, ha="center",
                va="center", fontsize=10, color=MUTED)
        return
    ax.plot(fr.yc, fr.ec / 1e6, color=color, lw=2, label=label)
    pk, yp = chan_peak(fr)
    ax.plot([yp], [pk / 1e6], "o", ms=5, color=color, mec=SURF, mew=1.2)
    ax.text(0.01, 0.97, f"peak {pk / 1e6:.2f} MV/cm at y = {yp:.2f} µm", transform=ax.transAxes, fontsize=9,
            color=INK2, va="top")


def fp_label(fr, v_float=None):
    s = f"FP at y = {fr.y0:+.2f} to {fr.y0 + fr.fplen:+.2f} µm"
    if v_float is not None and np.isfinite(v_float):
        s += f"   ·   floats at {v_float:+.1f} V"
    if not fr.ok:
        s += f"   ·   no solution past Vds {fr.vd:.1f} V"
    return s


def colorbar(fig, pc, cax, label, log=True):
    if pc is None:                                             # placeholder frame: same scale, no data
        pc = ScalarMappable(norm=Normalize(*LOGE), cmap=SEQ)
    cb = fig.colorbar(pc, cax=cax)
    cb.outline.set_visible(False)
    cb.set_label(label, color=INK2)
    if log:
        ticks = np.arange(np.ceil(LOGE[0]), LOGE[1] + 1e-9)
        cb.set_ticks(ticks)
        cb.set_ticklabels([f"1e{int(t)}" for t in ticks])
    return cb


def save_gif(fig, upd, n, path, fps, blend):
    """Render frames 0..n-1 with upd(k) and write a looping GIF: each frame held 1/fps s, with `blend` cross-fade
    frames (smoothstep weights, BLEND_MS each) between neighbours; the last frame is held END_HOLD_MS. Only the
    plot areas are blended; text (titles, labels, values) switches to the nearer frame, so it stays sharp."""
    frames, masks = [], []
    for k in range(n):
        upd(k)
        fig.canvas.draw()
        a = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].astype(np.float32)
        H, W = a.shape[:2]
        m = np.zeros((H, W), bool)

        def box(bb, val):
            x0, x1 = int(np.floor(max(bb.x0, 0))), int(np.ceil(min(bb.x1, W)))
            y0, y1 = int(np.floor(max(H - bb.y1, 0))), int(np.ceil(min(H - bb.y0, H)))
            m[y0:y1, x0:x1] = val
        for ax in fig.axes:
            box(ax.get_window_extent(), True)
        r = fig.canvas.get_renderer()
        for ax in fig.axes:
            for t in ax.texts + ([ax.get_legend()] if ax.get_legend() else []):
                if t.get_visible() and (not hasattr(t, "get_text") or t.get_text()):
                    box(t.get_window_extent(r).expanded(1.15, 1.3), False)
        frames.append(a)
        masks.append(m)
    hold = int(round(1000.0 / fps))
    seq, dur = [], []
    for k in range(n):
        seq.append(frames[k])
        dur.append(hold if k < n - 1 else max(hold, END_HOLD_MS))
        if k < n - 1:
            for j in range(1, blend + 1):
                t = j / (blend + 1.0)
                t = t * t * (3.0 - 2.0 * t)
                near = frames[k] if t < 0.5 else frames[k + 1]
                mix = (1.0 - t) * frames[k] + t * frames[k + 1]
                seq.append(np.where((masks[k] & masks[k + 1])[:, :, None], mix, near))
                dur.append(BLEND_MS)
    ims = [Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8)).quantize(
        colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for a in seq]
    ims[0].save(path, save_all=True, append_images=ims[1:], duration=dur, loop=0, optimize=True, disposal=1)


def main(argv):
    args = cli(__doc__, 2, argv)
    runs, out = args[0], args[1]
    fps = float(args[args.index("--fps") + 1]) if "--fps" in args else 3.0
    blend = int(args[args.index("--blend") + 1]) if "--blend" in args else 0
    os.makedirs(out, exist_ok=True)
    frames = {"gr": {}, "fl": {}}
    for p in sorted(glob.glob(os.path.join(runs, "*", "*_map.vtk"))):
        if re.search(r"/(gr|fl)_y[+-]\d", p):
            f = Frame(p)
            frames[f.mode][f.y0] = f
    ys = sorted(set(frames["gr"]) & set(frames["fl"]))
    assert ys, f"no matching grounded/floating pairs in {runs}"
    missing = sorted(set(frames["gr"]) ^ set(frames["fl"]))
    if missing:
        print(f"positions without a pair (left out): {missing}", file=sys.stderr)
    bad = [(m, y) for m in frames for y in ys if not frames[m][y].ok]
    if bad:
        print(f"WARNING: unconverged runs (marked in the frames): {bad}", file=sys.stderr)
    gr, fl = [frames["gr"][y] for y in ys], [frames["fl"][y] for y in ys]
    for a, b in zip(gr, fl):
        assert a.P.shape == b.P.shape and np.allclose(a.P, b.P), f"meshes differ at y0 {a.y0}"
    # floating plate potential (V): DevPsi = -V, and the grounded plate's DevPsi is its contact value (0 V) whether
    # or not that run converged
    vfl = [a.psi_fp - b.psi_fp if b.ok else np.nan for a, b in zip(gr, fl)]
    ymax = 1.08 * max(f.ec.max() for f in gr + fl if f.ok) / 1e6
    logE = lambda f: np.log10(np.clip(f.e, 1.0, None)) if f.ok else None
    norm = Normalize(*LOGE)
    sub = "Vgs −10 V, Vds 28 V"
    # per-position table
    with open(os.path.join(out, "fpslide_frames.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["fp_left_um", "fp_right_um", "peak_Ey_grounded_MVcm", "y_peak_grounded_um",
                    "peak_Ey_floating_MVcm", "y_peak_floating_um", "V_fp_floating_V", "ok_grounded", "ok_floating"])
        for a, b, v in zip(gr, fl, vfl):
            pk = lambda f: [f"{chan_peak(f)[0] / 1e6:.4f}", f"{chan_peak(f)[1]:.4f}"] if f.ok else ["", ""]
            w.writerow([f"{a.y0:.3f}", f"{a.y0 + a.fplen:.3f}"] + pk(a) + pk(b) +
                       ["" if np.isnan(v) else f"{v:.3f}", int(a.ok), int(b.ok)])

    # 1. the two single GIFs
    for mode, seq, col, name in (("gr", gr, C_GR, "Grounded"), ("fl", fl, C_FL, "Floating")):
        fig = plt.figure(figsize=(12, 6.2), dpi=90)
        gs = fig.add_gridspec(2, 2, width_ratios=[1, 0.018], height_ratios=[1.25, 1], hspace=0.08, wspace=0.02,
                              left=0.07, right=0.93, top=0.845, bottom=0.1)
        ax, axp, cax = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[0, 1])
        fig.text(0.07, 0.945, f"{name} field plate sliding from source to drain: |E| cross-section",
                 fontsize=TITLE_PT, color=INK, weight="bold")
        fig.text(0.07, 0.9, sub, fontsize=SUB_PT, color=INK2)

        def upd(k, seq=seq, col=col, mode=mode, ax=ax, axp=axp, cax=cax, fig=fig):
            fr = seq[k]
            ax.clear(), axp.clear(), cax.clear()
            pc = draw_map(ax, fr, logE(fr), SEQ, norm, fp_label(fr, vfl[k] if mode == "fl" else None))
            colorbar(fig, pc, cax, "|E| (V/cm)")
            draw_profile(axp, fr, col, ymax)
            return []
        save_gif(fig, upd, len(seq), os.path.join(out, f"fpslide_{'grounded' if mode == 'gr' else 'floating'}.gif"),
                 fps, blend)
        plt.close(fig)

    # 2. side by side
    fig = plt.figure(figsize=(17, 6.2), dpi=80)
    gs = fig.add_gridspec(2, 3, width_ratios=[1, 1, 0.025], height_ratios=[1.25, 1], hspace=0.08, wspace=0.08,
                          left=0.05, right=0.95, top=0.835, bottom=0.1)
    axs = [fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])]
    axq = [fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])]
    cax = fig.add_subplot(gs[0, 2])
    fig.text(0.05, 0.945, "Field plate sliding from source to drain: grounded (left) and floating (right)",
             fontsize=TITLE_PT, color=INK, weight="bold")
    fig.text(0.05, 0.9, sub + "; same colour scale; dashed = grounded at the same position", fontsize=SUB_PT,
             color=INK2)

    def upd2(k):
        for a in axs + axq + [cax]:
            a.clear()
        pc = draw_map(axs[0], gr[k], logE(gr[k]), SEQ, norm, "Grounded · " + fp_label(gr[k]))
        pc = draw_map(axs[1], fl[k], logE(fl[k]), SEQ, norm, "Floating · " + fp_label(fl[k], vfl[k])) or pc
        axs[1].set_ylabel("")
        colorbar(fig, pc, cax, "|E| (V/cm)")
        draw_profile(axq[0], gr[k], C_GR, ymax)
        draw_profile(axq[1], fl[k], C_FL, ymax, ref=gr[k])
        axq[1].set_ylabel("")
        return []
    save_gif(fig, upd2, len(ys), os.path.join(out, "fpslide_side_by_side.gif"), fps, blend)
    plt.close(fig)

    # 3. difference: log10(|E| floating / |E| grounded), per triangle (the two meshes are identical)
    dl = [logE(b) - logE(a) if a.ok and b.ok else None for a, b in zip(gr, fl)]
    both = [y for y, d in zip(ys, dl) if d is not None]
    dnorm = TwoSlopeNorm(0.0, -0.5, 0.5)
    fig = plt.figure(figsize=(12, 6.2), dpi=90)
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 0.018], height_ratios=[1.25, 1], hspace=0.08, wspace=0.02,
                          left=0.07, right=0.93, top=0.845, bottom=0.1)
    ax, axp, cax = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[0, 1])
    fig.text(0.07, 0.945, "Floating against grounded field plate: change in |E| as the plate slides",
             fontsize=TITLE_PT, color=INK, weight="bold")
    fig.text(0.07, 0.9, sub + "; red = floating plate gives a higher field", fontsize=SUB_PT, color=INK2)

    def upd3(k):
        ax.clear(), axp.clear(), cax.clear()
        bad = gr[k] if not gr[k].ok else fl[k]
        pc = draw_map(ax, gr[k], dl[k], DIV, dnorm, fp_label(fl[k], vfl[k]),
                      note=None if dl[k] is not None else
                      f"No comparison at this position: the {'grounded' if not gr[k].ok else 'floating'} run has "
                      f"no converged\nsolution past Vds {bad.vd:.1f} V (see the grounded GIF).")
        cb = fig.colorbar(pc or ScalarMappable(norm=dnorm, cmap=DIV), cax=cax)
        cb.outline.set_visible(False)
        cb.set_ticks([-0.5, -0.25, 0, 0.25, 0.5])
        cb.set_ticklabels(["÷3.2", "÷1.8", "same", "×1.8", "×3.2"])
        cb.set_label("|E| floating / |E| grounded", color=INK2)
        draw_profile(axp, fl[k], C_FL, ymax, ref=gr[k])
        axp.plot([], [], color=C_GR, ls="--", label="grounded")
        axp.plot([], [], color=C_FL, label="floating")
        axp.legend(loc="upper right", frameon=False, fontsize=9)
        return []
    save_gif(fig, upd3, len(ys), os.path.join(out, "fpslide_diff.gif"), fps, blend)
    plt.close(fig)

    # 4. static difference figure: three positions + the summary against position
    pick = list(PICK) if all(any(abs(y - q) < 1e-6 for y in both) for q in PICK) else \
        [both[int(round(i))] for i in np.linspace(0, len(both) - 1, 5)[[1, 2, 3]]]
    pick = [min(both, key=lambda y: abs(y - q)) for q in pick]
    fig = plt.figure(figsize=(16, 12), dpi=110)
    gs = fig.add_gridspec(3, 4, width_ratios=[1, 1, 1, 0.03], height_ratios=[1, 0.9, 1.05], hspace=0.42,
                          wspace=0.14, left=0.06, right=0.95, top=0.875, bottom=0.06)
    fig.text(0.06, 0.962, "How a floating field plate changes the field compared with a grounded one",
             fontsize=TITLE_PNG_PT, color=INK, weight="bold")
    fig.text(0.06, 0.937, sub + ".", fontsize=SUB_PT, color=INK2)
    fig.text(0.06, 0.917, "Top: |E| floating / |E| grounded at three plate positions (red = higher with the plate "
             "floating). Middle: lateral |E_y| along the 2DEG. Bottom: against plate position.", fontsize=SUB_PT,
             color=INK2)
    for j, y0 in enumerate(pick):
        k = ys.index(y0)
        a = fig.add_subplot(gs[0, j])
        pc = draw_map(a, gr[k], dl[k], DIV, dnorm, fp_label(fl[k], vfl[k]).replace("   ·   ", "\n"))
        if j:
            a.set_ylabel("")
        a.tick_params(labelbottom=True)
        b = fig.add_subplot(gs[1, j])
        draw_profile(b, fl[k], C_FL, ymax, ref=gr[k])
        if j:
            b.set_ylabel("")
        if j == 0:
            b.plot([], [], color=C_GR, ls="--", label="grounded")
            b.plot([], [], color=C_FL, label="floating")
            b.legend(loc="upper right", frameon=False, fontsize=9)
    cax = fig.add_subplot(gs[0, 3])
    cb = fig.colorbar(pc, cax=cax)
    cb.outline.set_visible(False)
    cb.set_ticks([-0.5, -0.25, 0, 0.25, 0.5])
    cb.set_ticklabels(["÷3.2", "÷1.8", "same", "×1.8", "×3.2"])
    cb.set_label("|E| floating / |E| grounded", color=INK2)
    # bottom row: peak channel field and its position against plate position; floating plate potential
    pg = np.array([chan_peak(f)[0] if f.ok else np.nan for f in gr]) / 1e6
    pf = np.array([chan_peak(f)[0] if f.ok else np.nan for f in fl]) / 1e6
    mid = np.array([y + f.fplen / 2 for y, f in zip(ys, gr)])
    a1 = fig.add_subplot(gs[2, 0:2])
    a1.plot(mid, pg, color=C_GR, lw=2, marker="o", ms=4, label="grounded plate")
    a1.plot(mid, pf, color=C_FL, lw=2, marker="s", ms=4, label="floating plate")
    nog = [m for m, f in zip(mid, gr) if not f.ok]
    if nog:                                                    # grounded positions without a solution
        a1.axvspan(min(nog) - 0.1, max(nog) + 0.1, color=BLANK, lw=0)
        a1.text((min(nog) + max(nog)) / 2, 0.04, f"grounded: no solution past\nVds {min(f.vd for f in gr if not f.ok):.1f} V",
                transform=a1.get_xaxis_transform(), ha="center", va="bottom", fontsize=9, color=MUTED)
    a1.legend(loc="best", frameon=False, fontsize=9)
    a1.axvspan(*GATE_FOOT, color="#e9e7e1", lw=0)
    a1.set_xlim(YR[0], YR[1] + 0.5)
    a1.set_xlabel("field-plate centre y (µm)")
    a1.set_ylabel("peak lateral |E_y| at the 2DEG (MV/cm)")
    a1.set_title("Peak channel field (gate to drain) against plate position", loc="left", fontsize=10)
    a2 = fig.add_subplot(gs[2, 2:4])
    a2.plot(mid, vfl, color=C_FL, lw=2, marker="s", ms=4, label="floating plate")
    a2.axhline(0, color=C_GR, lw=1.2, ls="--", label="grounded plate (0 V)")
    a2.legend(loc="best", frameon=False, fontsize=9)
    a2.axvspan(*GATE_FOOT, color="#e9e7e1", lw=0)
    a2.set_xlim(*YR)
    a2.set_xlabel("field-plate centre y (µm)")
    a2.set_ylabel("floating plate potential (V)")
    a2.set_title("Where the floating plate settles (source 0 V, gate −10 V, drain 28 V)", loc="left", fontsize=10)
    for a in (a1, a2):
        a.grid(True, color=GRID, lw=0.6)
        a.set_axisbelow(True)
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
    fig.savefig(os.path.join(out, "fpslide_diff.png"))
    plt.close(fig)
    print(f"{len(ys)} positions; wrote {out}/fpslide_{{grounded,floating,side_by_side,diff}}.gif, "
          f"fpslide_diff.png, fpslide_frames.csv")


if __name__ == "__main__":
    main(sys.argv[1:])
