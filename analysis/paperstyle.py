"""Shared style for the SISPAD 2027 paper figures (paper_F*.py; 2026-12-15). Model output only.

usage: imported (from paperstyle import ...); no command line.

IEEE two-column sizes: COL = 3.5 in (one column), WIDE = 7.16 in (both columns). Text is Helvetica: Nimbus Sans is
URW's metric-compatible Helvetica clone (urw-base35), with DejaVu Sans as the fallback for missing glyphs. Base size
8 pt, ticks 7 pt, panel letters 9 pt bold. PDFs embed TrueType (fonttype 42), so the text stays editable.
Colours: the decks keep the repo's DECK_COL (common.py): HfO2 (HighK) blue #1B4F9C, SiN orange #C2410C (validated as
a categorical pair, CVD dE 22.2, normal 31.4, 2026-12-15). Pre-irradiation and other reference curves are neutral
grey (REF), never a deck colour. Element type: triangles (T) solid, rectangles (R) dashed. Line widths 1.0-1.3 pt.
save(fig, name, out) writes <out>/<name>.pdf and a 600 dpi <name>.png preview; OUT is the private paper folder.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

COL, WIDE = 3.5, 7.16
HFO2, SIN = "#1B4F9C", "#C2410C"
DECK = {"highk": HFO2, "hfo2": HFO2, "sin": SIN}
REF = "#898781"                 # pre-irradiation and other references
INK, INK2, MUTED, GRID, AXIS = "#0b0b0b", "#3d3c39", "#6f6d68", "#e4e3dd", "#9a988f"
LS_T, LS_R = "-", (0, (4, 2))   # triangles, rectangles
OUT = os.path.expanduser("~/HEMT-paper-draft/sispad2027/figs")

plt.rcParams.update({
    "font.family": ["Nimbus Sans", "DejaVu Sans"], "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7, "legend.frameon": False,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 2.5,
    "ytick.major.size": 2.5, "xtick.minor.size": 1.5, "ytick.minor.size": 1.5, "lines.linewidth": 1.2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.dpi": 600, "mathtext.default": "regular",
})


def letter(ax, s, x=-0.02, y=1.02):
    """Panel letter, e.g. letter(ax, "a"), bold, above the axes' top-left corner."""
    ax.text(x, y, f"({s})", transform=ax.transAxes, fontsize=9, fontweight="bold", color=INK, ha="right",
            va="bottom")


def grid(ax):
    ax.grid(True, color=GRID, lw=0.4)
    ax.set_axisbelow(True)


def save(fig, name, out=OUT):
    os.makedirs(out, exist_ok=True)
    pdf, png = os.path.join(out, name + ".pdf"), os.path.join(out, name + ".png")
    fig.savefig(pdf)
    fig.savefig(png, dpi=600)
    print("wrote", pdf, "and", png)
    return pdf, png
