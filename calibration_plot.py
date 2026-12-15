"""Compare the same relative miscalibration at two levels of physical variation."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np


def plot(rows, path):
    data = np.asarray(rows)
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.6), sharey=True)
    fig.subplots_adjust(left=.09, right=.97, top=.74, bottom=.22, wspace=.1)
    fig.text(.09, .915, "How accurate do the estimated flip rates have to be?",
             fontsize=17, weight="bold", color="#152d44")
    fig.text(.09, .85, "Relative reduction in logical error compared with majority decoding at a 12% mean flip rate", fontsize=11)
    for ax, cv in zip(axes, (.50, .75)):
        ax.set_title(f"Physical error rates with CV = {cv:.2f}", loc="left", fontsize=11)
        ax.axhline(0, color="#303845", lw=1)
        for d, color in zip((3, 5, 7, 9, 11), ("#aa481b", "#c88b16", "#168171", "#4267b5", "#423567")):
            group = data[(data[:, 0] == d) & (data[:, 1] == cv)]
            x, y, se = group[:, 2], group[:, 5], group[:, 6]
            ax.plot(x, y, lw=2, color=color, label=f"d = {d}")
            ax.fill_between(x, y-se, y+se, alpha=.13, color=color)
        ax.set(xlim=(0, .99), ylim=(-.62, .9), xticks=[0,.25,.5,.75,.99])
        ax.set_xlabel("Maximum relative error in each estimate", labelpad=7)
        ax.spines[["right", "top"]].set_visible(False)
        ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.grid(axis="y", alpha=.15)
    axes[1].legend(ncol=3, loc="lower left", frameon=False, fontsize=9)
    fig.text(.09,.055,"Negative values favour majority decoding. Shading shows one standard error across profiles.", fontsize=10)
    fig.savefig(path, dpi=155)
    plt.close(fig)
