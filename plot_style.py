"""Common typography and export settings for the paper figures."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

INK = "#202625"
BLUE = "#155872"
RED = "#a63d24"
SERIES = ["#424549", "#a54722", "#007663", "#714383", "#164f88"]
MARKERS = ["o", "s", "^", "D", "v"]
STYLE = {
    "font.family": "STIXGeneral", "mathtext.fontset": "stix",
    "font.size": 13, "axes.labelsize": 14, "legend.fontsize": 12,
    "text.color": INK, "axes.edgecolor": INK, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.linewidth": .8,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.direction": "in", "ytick.direction": "in",
    "xtick.major.pad": 6, "ytick.major.pad": 6, "legend.frameon": False,
    "lines.linewidth": 1.65, "lines.markersize": 5, "pdf.fonttype": 42,
}


def panel(ax, letter, label):
    ax.set_title(r"$\mathbf{(" + letter + ")}$  " + label, loc="left",
                 pad=10, fontsize=14)


def percent(ax):
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))


def save(fig, path, pdf=False):
    path = Path(path)
    fig.savefig(path, dpi=180, facecolor="white", pil_kwargs={"optimize": True})
    if pdf:
        fig.savefig(path.with_suffix(".pdf"), metadata={"CreationDate": None})
    plt.close(fig)
