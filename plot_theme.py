# plot_theme.py - colours and matplotlib defaults shared by every figure
#
# Categorical colours come from one fixed, colour-blind-checked order and are
# never cycled: slot 1 teal, slot 2 rose, slot 3 violet, slot 4 saffron.
# (Checked with a palette validator: all four inside the lightness band and
# above the chroma floor; worst neighbouring-pair difference under simulated
# colour blindness dE 8.7, normal vision dE 22.1.  Saffron is below 3:1
# contrast on white, so every chart that uses it also carries direct labels.)
#
#   pointer-based / scattered layouts -> slot 2 (rose)
#   contiguous / local layouts        -> slot 1 (teal)
#   theoretical prediction            -> slot 3 (violet), dashed
#   second contiguous variant         -> slot 4 (saffron)

SLOT = ["#00897b", "#d1495b", "#7b61c9", "#e09f1f"]

TINT = {"contiguous": "#d4eeea", "pointer": "#f8dde2", "highlight": "#fbe9c6"}

PALETTE = {
    "pointer": SLOT[1],
    "contiguous": SLOT[0],
    "theory": SLOT[2],
    "alt": SLOT[3],
}

SURFACE = "#ffffff"   # white, so figures sit cleanly on the page
INK = "#0b0b0b"
INK_SOFT = "#52514e"
RULE = "#e4e3df"
AXIS = "#9a9893"


def apply(plt):
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
        "font.size": 9,
        "text.color": INK,
        "figure.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "axes.edgecolor": AXIS,
        "axes.linewidth": 0.7,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.labelcolor": INK_SOFT,
        "axes.labelsize": 8.5,
        "axes.titlesize": 9.5,
        "axes.titleweight": "semibold",
        "axes.titlelocation": "left",
        "axes.titlecolor": INK,
        "axes.titlepad": 10,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "axes.axisbelow": True,
        "grid.color": RULE,
        "grid.linewidth": 0.7,
        "xtick.color": INK_SOFT,
        "ytick.color": INK_SOFT,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "xtick.major.size": 3,
        "ytick.major.size": 0,
        "xtick.minor.size": 0,
        "ytick.minor.size": 0,
        "legend.frameon": False,
        "legend.fontsize": 7.5,
        "legend.labelcolor": INK_SOFT,
        "legend.handlelength": 2.8,
        "lines.linewidth": 1.6,
        "lines.markersize": 4.5,
        "lines.markeredgewidth": 0.9,
        "lines.markeredgecolor": SURFACE,
        "patch.linewidth": 0,
    })


def end_label(ax, x, y, text, dx=5, dy=0):
    """Direct label at the end of a line, in ink colour (the mark carries the hue)."""
    ax.annotate(text, (x, y), textcoords="offset points", xytext=(dx, dy),
                va="center", fontsize=7.5, color=INK_SOFT)
