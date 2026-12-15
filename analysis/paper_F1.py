"""SISPAD 2027 F1: the device cross-section and the method pipeline (a drawing; no simulation output is read).

usage: python3 analysis/paper_F1.py [out_dir]     (out_dir defaults to paperstyle.OUT, ~/HEMT-paper-draft/sispad2027/figs)

Reads no run or data file. The geometry is the coordinate table of model/rfdevice.tcl as written up in
kb/device/device-structure.md (x = depth, 0 at the AlGaN top, negative in the passivation; y = position along the
channel, 0 at the gate centre). The method steps and their numbers come from kb/model/damage-model.md (stored stress
fields, band and field-scaled strike laws, ramp-in), kb/results/rad-model.md (the collapse model: band 2e17 + strike B at
y 0.60 um, base 3.2e18; the field-independent dam2 5e17 acceptors in the AlGaN under the gate foot and surfCharge
-4e11, in every collapse-model params line, e.g. sweeps/params_pConv.txt line 9), kb/results/p-convergence.md
(p = Vd_step / fillIters), kb/model/trap-model.md (fill-only memory, 4 capture passes per Vd point),
kb/model/fangs-port-spec.md and kb/model/3d-strike-sweep.md (stored 2D fields copied by node matching onto every z
plane, z-limited strikes with erf edges, mirror side walls).

Draws (a) a schematic cross-section: source and drain contacts, the T-gate (G; stem on 5 nm SiN, head), the field plate
on the passivation ("SiN or HfO2": the two devices differ only there), the 50 nm gate SiN, 15 nm AlGaN, the 2DEG, the
GaN buffer (cut), the zone of the weak damage band (top 50 nm, y >= 0.30 um), strike site B (y 0.60 um, sigma 30 nm;
in 2D uniform along the gate width) between the head's drain edge (0.485) and the plate's drain edge (0.725), and the
field-independent acceptors in the AlGaN under the gate foot (hatched). The window y -0.45..1.00 um is drawn to scale,
with equal depth and lateral scales; the source and drain access regions are compressed (break marks).
(b) the method as five steps, left to right, plus the 3D variant set apart (it starts from the stored fields of step
2, not from the I-V), with the element type of each stage under them.
Writes <out>/paper_F1.pdf and <out>/paper_F1.png, and prints the numbers the figure shows.
"""
import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.offsetbox import AnnotationBbox, HPacker, TextArea
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

from common import cli
from paperstyle import WIDE, HFO2, SIN, INK, INK2, MUTED, OUT, save
import matplotlib.pyplot as plt

# Mathtext uses the paperstyle faces (embedded as TrueType); only the hatch line width is set here.
plt.rcParams["hatch.linewidth"] = 0.45

# ---- geometry (um), kb/device/device-structure.md -------------------------------------------------------------------
Y_S, Y_D = -1.25, 3.41            # device ends = S and D contacts
Y_SDOP, Y_DDOP = -1.125, 3.285    # source / drain doping edges (Lgs 1, Lgd 3.16 from the gate foot)
FOOT = (-0.125, 0.125)            # gate foot (stem), 0.25 um
STEM_X = (-0.05, -0.005)          # stem, on 5 nm of SiN
HEAD = (-0.325, 0.485)
HEAD_X = (-0.20, -0.05)
FP = (0.285, 0.725)
FP_X = (-0.57, -0.30)             # 0.27 um thick, on the passivation
PASS_X = (-0.30, -0.05)           # device-dependent passivation (HighK or Nitride), 250 nm beside the head, 100 nm over it
SIN_X = (-0.05, 0.0)              # 50 nm gate SiN (both devices)
ALGAN_X = (0.0, 0.015)            # Al0.22Ga0.78N
X_2DEG = 0.015
GAN_CUT = 0.13                    # GaN buffer drawn to this depth (it is 7.5 um)
BAND_X, BAND_Y = 0.05, 0.30       # damage band zone: 0 <= x <= 0.05, y >= 0.30
Y_B, SIG_B = 0.60, 0.030          # strike B
DAM2 = (FOOT, (0.0, 0.014))       # field-independent acceptors (dam2, 5e17, dam2M 0): y under the foot, x 0..0.014
STRESS = (-10.0, 28.0, 0.0)       # Vgs, Vds, V_FP at the irradiation bias

# ---- lateral map: to scale over y -0.45..1.00, access regions compressed --------------------------------------------
WIN = (-0.45, 1.00)
L_SRC, L_DRN = 0.30, 1.75         # drawn lengths of the compressed source (0.80 um) and drain (2.41 um) access regions
KN_Y = [Y_S, WIN[0], WIN[1], Y_D]
KN_U = [WIN[0] - L_SRC, WIN[0], WIN[1], WIN[1] + L_DRN]


def U(y):
    return np.interp(y, KN_Y, KN_U)


# ---- colours (greys for structure; deck colours only on the words SiN / HfO2) ---------------------------------------
C_METAL = "#6a6862"
C_PASS = "#f1efe9"
C_SIN = "#d9d6cc"
C_ALGAN = "#aeb5b9"
C_GAN = "#e2e5e7"
C_EDGE = "#8f8d86"
C_DAM = "#151412"
FS = 7.0                          # all labels, key, box bodies and brackets
FS_STEM = 6.5                     # only the labels inside thin layers: "stem" (45 nm) and "SiN, 50 nm"
FS_T = 7.5                        # box titles
BAND_A = 0.16                     # tint of the band zone
HATCH = "//////"


def rect(ax, y0, y1, x0, x1, fc, z=1, ec=C_EDGE, lw=0.4, **kw):
    """A rectangle given in device coordinates (y along the channel, x depth); drawn at u = U(y), v = -x."""
    u0, u1 = U(y0), U(y1)
    p = Rectangle((u0, -x1), u1 - u0, x1 - x0, fc=fc, ec=ec, lw=lw, zorder=z, **kw)
    ax.add_patch(p)
    return p


def rect_u(ax, u0, u1, x0, x1, fc, z=1, ec=C_EDGE, lw=0.4, **kw):
    p = Rectangle((u0, -x1), u1 - u0, x1 - x0, fc=fc, ec=ec, lw=lw, zorder=z, **kw)
    ax.add_patch(p)
    return p


def break_mark(ax, u, v0, v1, w=0.028, slant=0.035):
    """Two slanted lines with a white gap between them across v0..v1 (a 'cut' through the stack)."""
    pts = [(u - w / 2 - slant / 2, v0), (u + w / 2 - slant / 2, v0), (u + w / 2 + slant / 2, v1),
           (u - w / 2 + slant / 2, v1)]
    ax.add_patch(Polygon(pts, closed=True, fc="white", ec="none", zorder=8))
    for s in (-1, 1):
        ax.plot([u + s * w / 2 - slant / 2, u + s * w / 2 + slant / 2], [v0, v1], color=INK2, lw=0.6, zorder=9,
                solid_capstyle="butt")


def dim_line(ax, u0, u1, v, label, tick=0.025):
    ax.annotate("", xy=(u0, v), xytext=(u1, v), arrowprops=dict(arrowstyle="<|-|>", color=INK2, lw=0.6,
                                                                  mutation_scale=5, shrinkA=0, shrinkB=0), zorder=9)
    for u in (u0, u1):
        ax.plot([u, u], [v - tick, v + tick], color=INK2, lw=0.6, zorder=9)
    ax.text((u0 + u1) / 2, v + 0.012, label, ha="center", va="bottom", fontsize=FS, color=INK2, zorder=10,
            bbox=dict(fc="white", ec="none", pad=0.6))


def gauss_img(ax, u0, u1, v0, v1, uc, vc, sig, n=(221, 111), z=6):
    """An ink spot exp(-r^2 / 2 sig^2) drawn as an RGBA image over u0..u1, v0..v1 (alpha carries the Gaussian)."""
    gu, gv = np.linspace(u0, u1, n[0]), np.linspace(v0, v1, n[1])
    GU, GV = np.meshgrid(gu, gv)
    rgba = np.zeros(GU.shape + (4,))
    rgba[..., :3] = to_rgb(C_DAM)
    rgba[..., 3] = 0.95 * np.exp(-((GU - uc) ** 2 + (GV - vc) ** 2) / (2 * sig ** 2))
    ax.imshow(rgba, extent=(u0, u1, v0, v1), origin="lower", interpolation="bilinear", zorder=z, aspect="auto")


def cross_section(ax):
    uS, uD = U(Y_S), U(Y_D)
    pad_w = 0.07
    # semiconductor
    rect(ax, Y_S, Y_D, ALGAN_X[1], GAN_CUT, C_GAN, z=1, ec="none")
    rect(ax, Y_S, Y_D, *ALGAN_X, C_ALGAN, z=2)
    # wavy cut at the GaN bottom (the buffer is 7.5 um)
    uu = np.linspace(uS, uD, 400)
    vv = -GAN_CUT + 0.006 * np.sin(2 * np.pi * (uu - uS) / 0.09)
    ax.fill_between(uu, vv, -GAN_CUT - 0.03, color="white", zorder=3, lw=0)
    ax.plot(uu, vv, color=C_EDGE, lw=0.5, zorder=3)
    ax.plot([uS, uS], [-GAN_CUT, 0], color=C_EDGE, lw=0.4, zorder=3)
    ax.plot([uD, uD], [-GAN_CUT, 0], color=C_EDGE, lw=0.4, zorder=3)
    # dielectrics
    rect(ax, Y_S, Y_D, *SIN_X, C_SIN, z=2)
    rect(ax, Y_S, Y_D, *PASS_X, C_PASS, z=2)
    # metals
    rect(ax, *FOOT, *STEM_X, C_METAL, z=4, ec="none")
    rect(ax, *HEAD, *HEAD_X, C_METAL, z=4, ec="none")
    rect(ax, *FP, *FP_X, C_METAL, z=4, ec="none")
    rect_u(ax, uS, uS + pad_w, -0.34, 0.0, C_METAL, z=4, ec="none")
    rect_u(ax, uD - pad_w, uD, -0.34, 0.0, C_METAL, z=4, ec="none")
    # damage: band zone (light tint, dashed edges), strike B (Gaussian, sigma 30 nm, x >= 0 only) and the
    # field-independent acceptors in the AlGaN under the gate foot (hatched)
    u_b0, u_b1 = U(BAND_Y), uD
    ax.add_patch(Rectangle((u_b0, -BAND_X), u_b1 - u_b0, BAND_X, fc=C_DAM, alpha=BAND_A, ec="none", zorder=5))
    ax.plot([u_b0, u_b1], [-BAND_X, -BAND_X], color=C_DAM, lw=0.5, ls=(0, (2, 1.5)), zorder=5)
    ax.plot([u_b0, u_b0], [-BAND_X, 0], color=C_DAM, lw=0.5, ls=(0, (2, 1.5)), zorder=5)
    uB = U(Y_B)
    gauss_img(ax, uB - 0.11, uB + 0.11, -0.11, 0.0, uB, 0.0, SIG_B)
    rect(ax, *DAM2[0], *DAM2[1], "none", z=5.2, ec=C_DAM, lw=0.4, hatch=HATCH)
    # 2DEG
    ax.plot([uS, uD], [-X_2DEG - 0.004] * 2, color=INK, lw=0.8, ls=(0, (3, 1.5)), zorder=5.5)
    # breaks in the compressed access regions (from the GaN cut to just above the passivation)
    for u in ((KN_U[0] + KN_U[1]) / 2, (KN_U[2] + KN_U[3]) / 2):
        break_mark(ax, u, -GAN_CUT, -PASS_X[0] + 0.012)

    # labels on the metals
    wt = dict(color="white", ha="center", va="center", zorder=10)
    ax.text(uS + pad_w / 2, 0.17, "S", fontsize=FS, fontweight="bold", **wt)
    ax.text(uD - pad_w / 2, 0.17, "D", fontsize=FS, fontweight="bold", **wt)
    ax.text(U(0.08), -(HEAD_X[0] + HEAD_X[1]) / 2, "T-gate (G)", fontsize=FS, **wt)
    ax.text(U(0.0), -(STEM_X[0] + STEM_X[1]) / 2 - 0.001, "stem", fontsize=FS_STEM, **wt)
    ax.text(U((FP[0] + FP[1]) / 2), -(FP_X[0] + FP_X[1]) / 2, "field\nplate\n(FP)", fontsize=FS, linespacing=1.1, **wt)

    # passivation label, deck words in deck colours (the two devices differ only in this layer)
    u_brk_d = (KN_U[2] + KN_U[3]) / 2
    u_mid = (u_brk_d + uD - pad_w) / 2
    parts = [TextArea("passivation: ", textprops=dict(color=INK2, size=FS)),
             TextArea("SiN", textprops=dict(color=SIN, size=FS + 0.5, weight="bold")),
             TextArea(" or ", textprops=dict(color=INK2, size=FS)),
             TextArea("HfO$_2$", textprops=dict(color=HFO2, size=FS + 0.5, weight="bold"))]
    ab = AnnotationBbox(HPacker(children=parts, align="baseline", pad=0, sep=0),
                        ((U(FP[1]) + u_brk_d) / 2, -(PASS_X[0] + PASS_X[1]) / 2),
                        frameon=False, box_alignment=(0.5, 0.5), zorder=10)
    ax.add_artist(ab)
    ax.text(u_mid, -(SIN_X[0] + SIN_X[1]) / 2, "SiN, 50 nm", fontsize=FS_STEM, color=INK2, ha="center", va="center",
            zorder=10)
    ax.text((U(FP[1]) + uD) / 2, 0.45, "to scale between the breaks (equal depth and lateral scales)", fontsize=FS,
            color=MUTED, style="italic", ha="center", va="center")

    # right-hand labels for the thin layers
    u_l = uD + 0.05
    for v_lab, v_to, s in ((0.05, -0.0075, "AlGaN, 15 nm"), (-0.03, -X_2DEG - 0.004, "2DEG"),
                           (-0.105, -0.09, "GaN (7.5 µm, cut)")):
        ax.annotate(s, xy=(uD, v_to), xytext=(u_l, v_lab), fontsize=FS, color=INK2, ha="left", va="center",
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.5, shrinkA=1, shrinkB=0, relpos=(0, 0.5)),
                    zorder=10)

    # guides at the head's and the plate's drain edges and at B, down to the ruler
    v_rul = -0.20
    for y, v_top in ((HEAD[1], -HEAD_X[1]), (FP[1], -FP_X[1])):
        ax.plot([U(y), U(y)], [v_top, v_rul], color=MUTED, lw=0.5, ls=(0, (1, 1.5)), zorder=7)
    ax.plot([uB, uB], [-0.06, v_rul], color=C_DAM, lw=0.6, ls=(0, (1, 1.5)), zorder=7)
    # ruler (to-scale window)
    ax.plot([U(WIN[0]), U(WIN[1])], [v_rul, v_rul], color=INK2, lw=0.6, zorder=7)
    for y in np.arange(-0.4, 1.0001, 0.1):
        ax.plot([U(y)] * 2, [v_rul, v_rul + 0.012], color=INK2, lw=0.5, zorder=7)
    for y, s, w, ha, du in ((0.0, "0", "normal", "center", 0), (HEAD[1], "0.485", "normal", "right", 0.012),
                            (Y_B, "0.60", "bold", "center", 0), (FP[1], "0.725", "normal", "left", -0.012)):
        ax.plot([U(y)] * 2, [v_rul, v_rul + 0.022], color=INK2, lw=0.7, zorder=7)
        ax.text(U(y) + du, v_rul - 0.012, s, ha=ha, va="top", fontsize=FS, color=INK2, fontweight=w)
    ax.text(U(WIN[0]) - 0.03, v_rul, "y (µm)", ha="right", va="center", fontsize=FS, color=INK2)

    # strike B marker above the gate SiN
    ax.annotate("B", xy=(uB, 0.004), xytext=(uB, 0.115), fontsize=FS + 1.5, fontweight="bold", color=C_DAM,
                ha="center", va="center", zorder=10,
                arrowprops=dict(arrowstyle="-|>", color=C_DAM, lw=0.7, mutation_scale=5, shrinkA=4, shrinkB=0))
    # key for the damage, two columns below the GaN cut, right of the ruler
    rows = (-0.182, -0.250)
    hw, hh = 0.036, 0.02                                   # swatch half-width / half-height (um)
    u_k1 = U(WIN[1]) + 0.12
    gauss_img(ax, u_k1 - hw, u_k1 + hw, rows[0] - hw, rows[0] + hw, u_k1, rows[0], 0.35 * hw, n=(41, 41), z=7)
    ax.text(u_k1 + 0.055, rows[0], "strike B: Gaussian, σ 30 nm;", fontsize=FS, color=INK, ha="left", va="center")
    ax.text(u_k1 + 0.055, rows[1], "in 2D uniform along the gate width", fontsize=FS, color=INK, ha="left",
            va="center")
    u_k2 = u_k1 + 1.10
    ax.add_patch(Rectangle((u_k2 - hw, rows[0] - hh), 2 * hw, 2 * hh, fc=to_rgb(C_DAM) + (BAND_A,), ec=C_DAM, lw=0.5,
                           ls=(0, (2, 1.5)), zorder=7))
    ax.text(u_k2 + 0.055, rows[0], "band zone: top 50 nm, y ≥ 0.30 µm", fontsize=FS, color=INK, ha="left",
            va="center")
    ax.add_patch(Rectangle((u_k2 - hw, rows[1] - hh), 2 * hw, 2 * hh, fc="none", ec=C_DAM, lw=0.4, hatch=HATCH,
                           zorder=7))
    ax.text(u_k2 + 0.055, rows[1], "field-independent acceptors", fontsize=FS, color=INK, ha="left", va="center")
    # dimensions (real lengths) above the stack
    v_dim = 0.598
    dim_line(ax, U(Y_SDOP), U(FOOT[0]), v_dim, "1 µm")
    dim_line(ax, U(FOOT[1]), U(Y_DDOP), v_dim, "3.16 µm")


# (number, title, body); the 3D variant has no number: it starts from the stored fields of step 2
BOXES = [
    ("1", "Stress solve", "irradiation bias:\n$V_{GS}$ −10 V, $V_{DS}$ 28 V,\n   FP 0 V\nbisection\n   continuation\n"
                          "once per device,\n   stored and reused"),
    ("2", "Stored fields", "at that bias:\nlateral $E = |\\partial\\psi/\\partial y|$\n(also $|\\nabla\\psi|$, $n$)\n"
                           "copied to R and 3D\n   by node matching"),
    ("3", "Damage law", "both devices alike\nband: $N_0(E/E_0)^m$\nstrikes: Gaussian\n   × $(E/E_0)^m$, $m$ = 4\n"
                        "$E_0$ = 0.5 MV/cm\n+ field-independent\n   $V_{th}$ terms"),
    ("4", "Ramp-in", "at rest:\n   $V_{GS}$ = $V_{DS}$ = 0\ndamage $N$ × $s$,\n   one solve per $s$:\n"
                     "$s$ = 0, 0.01, 0.03, 0.1,\n   0.3, 0.6, 1"),
    ("5", "Pulsed I–V", "quasi-static sweep\nfixed $V_{GS}$: +1 or −2 V\nfill-only trap memory\nhot-electron capture\n"
                        "4 capture passes per\n   $V_{DS}$ step: fill step\n   $p$ = Δ$V_{DS}$ / 4"),
    ("", "3D variant", "fields of step 2\n   on every z plane\npart-width strikes\n   (erf edges)\n"
                       "mirror side walls\nthen steps 3–5"),
]
ARROWS = [(0, 1), (1, 2), (2, 3), (3, 4)]
SPANS = [((0, 1), "FLOOXS 2D, triangles (T)"),
         ((2, 4), "2D: triangles (T, FLOOXS) or rectangles (R, a second implementation)"),
         ((5, 5), "bricks (as R)")]


def pipeline(ax, x0, x1, y_bot, h, gap=0.12):
    n = len(BOXES)
    w = (x1 - x0 - (n - 1) * gap) / n
    xs = [x0 + i * (w + gap) for i in range(n)]
    for i, (x, (num, title, body)) in enumerate(zip(xs, BOXES)):
        ax.add_patch(FancyBboxPatch((x, y_bot), w, h, boxstyle="round,pad=0,rounding_size=0.045", fc="white",
                                    ec=C_EDGE, lw=0.6, zorder=2))
        if num:
            ax.text(x + 0.05, y_bot + h - 0.05, num, fontsize=FS_T, fontweight="bold", color=MUTED, ha="left",
                    va="top", zorder=3)
        ax.text(x + (0.15 if num else 0.05), y_bot + h - 0.05, title, fontsize=FS_T, fontweight="bold", color=INK,
                ha="left", va="top", zorder=3)
        ax.text(x + 0.05, y_bot + h - 0.17, body, fontsize=FS, color=INK2, ha="left", va="top", linespacing=1.12,
                zorder=3)
    for i, j in ARROWS:
        ax.add_patch(FancyArrowPatch((xs[i] + w + 0.015, y_bot + h / 2), (xs[j] - 0.015, y_bot + h / 2),
                                     arrowstyle="-|>", mutation_scale=7, color=MUTED, lw=0.9, zorder=3,
                                     shrinkA=0, shrinkB=0))
    # the 3D variant is set apart: a dashed rule instead of an arrow
    u_rule = xs[5] - gap / 2
    ax.plot([u_rule, u_rule], [y_bot - 0.07, y_bot + h], color=MUTED, lw=0.6, ls=(0, (2.5, 2)), zorder=2)
    yb = y_bot - 0.05
    for (i0, i1), s in SPANS:
        a, b = xs[i0] + 0.03, xs[i1] + w - 0.03
        ax.plot([a, a, b, b], [yb + 0.03, yb, yb, yb + 0.03], color=MUTED, lw=0.6, zorder=2)
        ax.text((a + b) / 2, yb - 0.03, s, fontsize=FS, color=INK2, ha="center", va="top", zorder=3)
    return xs, w


def main():
    args = cli(__doc__, 0)
    out = args[0] if args else OUT
    fig_w, fig_h = WIDE, 2.80
    fig = plt.figure(figsize=(fig_w, fig_h))

    # (b) pipeline, in inch coordinates along the bottom
    y_bot, h_box = 0.21, 0.97
    h_flow = y_bot + h_box + 0.01
    axf = fig.add_axes([0, 0, 1, h_flow / fig_h])
    axf.set_xlim(0, fig_w)
    axf.set_ylim(0, h_flow)
    axf.axis("off")
    x0 = 0.27
    xs, w = pipeline(axf, x0, fig_w - 0.06, y_bot, h_box)
    axf.text(0.02, y_bot + h_box, "(b)", fontsize=9, fontweight="bold", color=INK, ha="left", va="top")

    # (a) cross-section, equal scales, in um
    v_lo, v_hi = -0.278, 0.675
    u_lo, u_hi = U(Y_S) - 0.02, U(Y_D) + 0.76
    top_room = fig_h - h_flow - 0.065 - 0.02
    s = min(top_room / (v_hi - v_lo), (fig_w - 0.24) / (u_hi - u_lo))   # inch per um
    w_in, h_in = (u_hi - u_lo) * s, (v_hi - v_lo) * s
    axs = fig.add_axes([0.22 / fig_w, (fig_h - 0.02 - h_in) / fig_h, w_in / fig_w, h_in / fig_h])
    axs.set_xlim(u_lo, u_hi)
    axs.set_ylim(v_lo, v_hi)
    axs.axis("off")
    cross_section(axs)
    fig.text(0.02 / fig_w, 1 - 0.02 / fig_h, "(a)", fontsize=9, fontweight="bold", color=INK, ha="left", va="top")

    save(fig, "paper_F1", out)
    print(f"figure {fig_w:.2f} x {fig_h:.2f} in; text {FS} pt (titles {FS_T}, 'stem' and 'SiN, 50 nm' {FS_STEM}, letters 9); "
          f"boxes {w:.3f} x {h_box:.2f} in; cross-section scale {s:.3f} in/um ({s * 25.4:.1f} mm/um) in the window "
          f"y {WIN[0]}..{WIN[1]} um; source access {Y_S}..{WIN[0]} drawn {L_SRC} um "
          f"({(WIN[0] - Y_S) / L_SRC:.2f}x compressed), drain access {WIN[1]}..{Y_D} drawn {L_DRN} um "
          f"({(Y_D - WIN[1]) / L_DRN:.2f}x compressed)")
    print(f"gate foot {FOOT} (Lg {FOOT[1] - FOOT[0]:.3f}), stem x {STEM_X}; head y {HEAD} x {HEAD_X}; "
          f"FP y {FP} x {FP_X} ({FP_X[1] - FP_X[0]:.2f} thick); passivation x {PASS_X} (SiN or HfO2); gate SiN x {SIN_X}; "
          f"AlGaN x {ALGAN_X}; 2DEG x {X_2DEG}; Lgs {FOOT[0] - Y_SDOP:.3f} um, Lgd {Y_DDOP - FOOT[1]:.3f} um")
    print(f"strike B y {Y_B} um (head drain edge {HEAD[1]}, FP drain edge {FP[1]}), sigma {SIG_B * 1e3:.0f} nm, "
          f"base 3.2e18 cm^-3 at E0, in 2D uniform along the gate width; band zone 0 <= x <= {BAND_X} um, "
          f"y >= {BAND_Y} um, N0 2e17 cm^-3; field-independent acceptors 5e17 cm^-3 at y {DAM2[0]}, x {DAM2[1]} um "
          f"(hatched) and surface charge -4e11 cm^-2 (not drawn)")
    print(f"stress Vgs {STRESS[0]} V, Vds {STRESS[1]} V, FP {STRESS[2]} V; E0 5e5 V/cm (0.5 MV/cm), m = 4; "
          f"ramp-in s = 0, 0.01, 0.03, 0.1, 0.3, 0.6, 1; I-V at fixed Vgs +1 or -2 V; 4 capture passes per Vd step, "
          f"p = Vd_step / 4; 3D variant from the step-2 fields, then steps 3-5")


if __name__ == "__main__":
    main()
