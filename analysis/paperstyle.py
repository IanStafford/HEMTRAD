"""Shared style for the SISPAD 2027 paper figures (paper_F*.py; 2026-12-15). Model output only.

usage: imported (from paperstyle import ...); no command line.

IEEE two-column sizes: COL = 3.5 in (one column), WIDE = 7.16 in (both columns). Text is Helvetica: Nimbus Sans is
URW's metric-compatible Helvetica clone (urw-base35), with DejaVu Sans as the fallback for missing glyphs. Base size
8 pt, ticks 7 pt, panel letters 9 pt bold. PDFs embed TrueType (fonttype 42), so the text stays editable; the
Nimbus Sans faces are converted to TrueType outlines once (_helvetica_ttf), because their OpenType/CFF form embeds
under a mismatched font type.
Colours: the decks keep the repo's DECK_COL (common.py): HfO2 (HighK) blue #1B4F9C, SiN orange #C2410C (validated as
a categorical pair, CVD dE 22.2, normal 31.4, 2026-12-15). Pre-irradiation and other reference curves are neutral
grey (REF), never a deck colour. Element type: triangles (T) solid, rectangles (R) dashed. Line widths 1.0-1.3 pt.
Mathtext uses the same faces ($10^{17}$, $V_{GS}$); inside a mathtext string write HfO$_2$, not the Unicode
subscript, which the math font lacks. save(fig, name, out) writes <out>/<name>.pdf and a 600 dpi <name>.png preview; OUT is the private paper folder.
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

def _helvetica_ttf():
    """Nimbus Sans (URW's Helvetica clone) ships as OpenType/CFF, which matplotlib embeds with fonttype 42 under a
    TrueType declaration, so PDF checkers warn "Mismatch between font type and embedded font file" (and IEEE PDF
    eXpress may reject it). Convert the four faces once to TrueType outlines (fontTools cu2qu, max error 1 unit),
    under the family name "Nimbus Sans TT", in ~/.cache/hemtrad-fonts, and register them. Returns the family name, or
    "Nimbus Sans" if the conversion is not possible."""
    from matplotlib import font_manager
    src = "/usr/share/fonts/opentype/urw-base35/NimbusSans-{}.otf"
    dst = os.path.expanduser("~/.cache/hemtrad-fonts/NimbusSansTT-{}.ttf")
    fam = "Nimbus Sans TT"
    try:
        from fontTools.pens.cu2quPen import Cu2QuPen
        from fontTools.pens.ttGlyphPen import TTGlyphPen
        from fontTools.ttLib import TTFont, newTable
        for face in ("Regular", "Bold", "Italic", "BoldItalic"):
            out = dst.format(face)
            if not os.path.exists(out):
                f = TTFont(src.format(face))
                order, gs = f.getGlyphOrder(), f.getGlyphSet()
                glyphs = {}
                for g in gs.keys():
                    pen = TTGlyphPen(gs)
                    gs[g].draw(Cu2QuPen(pen, 1.0, reverse_direction=True))
                    glyphs[g] = pen.glyph()
                f["loca"] = newTable("loca")
                f["glyf"] = glyf = newTable("glyf")
                glyf.glyphOrder, glyf.glyphs = order, glyphs
                del f["CFF "]
                glyf.compile(f)
                for g, gl in glyf.glyphs.items():
                    if hasattr(gl, "xMin"):
                        f["hmtx"][g] = (f["hmtx"][g][0], gl.xMin)
                f["maxp"] = maxp = newTable("maxp")
                maxp.tableVersion = 0x00010000
                for k in ("maxZones", "maxTwilightPoints", "maxStorage", "maxFunctionDefs", "maxInstructionDefs",
                          "maxStackElements", "maxSizeOfInstructions", "maxComponentElements"):
                    setattr(maxp, k, 1 if k == "maxZones" else 0)
                post = f["post"]
                post.formatType, post.extraNames, post.mapping = 2.0, [], {}
                post.glyphOrder = order
                f.sfntVersion = "\000\001\000\000"
                style = {"Regular": "Regular", "Bold": "Bold", "Italic": "Italic", "BoldItalic": "Bold Italic"}[face]
                for rec in list(f["name"].names):
                    if rec.nameID in (1, 16):
                        rec.string = fam
                    elif rec.nameID == 4:
                        rec.string = f"{fam} {style}"
                    elif rec.nameID == 6:
                        rec.string = "NimbusSansTT-" + face
                os.makedirs(os.path.dirname(out), exist_ok=True)
                f.save(out)
            font_manager.fontManager.addfont(out)
        return fam
    except Exception as e:                                     # fall back to the OpenType faces
        print(f"paperstyle: TrueType conversion failed ({e}); using the OpenType Nimbus Sans")
        return "Nimbus Sans"


FONT = _helvetica_ttf()
plt.rcParams.update({
    "font.family": [FONT, "DejaVu Sans"], "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7, "legend.frameon": False,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 2.5,
    "ytick.major.size": 2.5, "xtick.minor.size": 1.5, "ytick.minor.size": 1.5, "lines.linewidth": 1.2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.dpi": 600, "mathtext.default": "regular",
    "mathtext.fontset": "custom", "mathtext.rm": FONT, "mathtext.sf": FONT, "mathtext.it": f"{FONT}:italic",
    "mathtext.bf": f"{FONT}:bold",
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
