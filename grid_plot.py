"""Plot every cell, including the analytically excluded region."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

from grid import OUT, LENGTHS, CVS, MEANS


def edges(values):
    mid = (values[1:]+values[:-1])/2
    return np.r_[values[0], mid, values[-1]]


def plot():
    fig, axes = plt.subplots(2, 5, figsize=(14, 7.8), sharex=True, sharey=True)
    fig.subplots_adjust(left=.065, right=.916, top=.807, bottom=.16, wspace=.12, hspace=.31)
    ink = "#172f45"
    fig.text(.065, .935, "When do individual flip rates improve decoding?",
             weight="bold", fontsize=19, color=ink)
    fig.text(.065, .887, "Ideal parity checks and known rates   /   1,000 profiles per feasible nonuniform cell   /   One uniform control at CV = 0",
             color=ink, fontsize=12)
    cmap = matplotlib.colormaps["viridis"].with_extremes(bad="#e5eaf0")
    for j, d in enumerate(LENGTHS):
        data = np.genfromtxt(OUT/f"d{d}.csv", names=True, delimiter=",")
        for i, field in enumerate(("relative", "improved")):
            ax = axes[i,j]
            values = data[field].reshape(len(MEANS), len(CVS)).T
            mesh = ax.pcolormesh(edges(MEANS), edges(CVS), values, cmap=cmap,
                                 vmin=0, vmax=1, shading="flat")
            ax.set_title(f"d = {d}", fontsize=12, color=ink)
            ax.set_yticks(np.arange(0, 2.41, .6))
            ax.set_xticks([.001,.15,.30,.45], ["0.1", "15", "30", "45"])
            ax.tick_params(length=0, pad=5, labelsize=10, colors=ink)
            ax.spines[:].set_visible(False)
            if j == 0:
                ax.set_ylabel("Population CV", color=ink)
    for i, label in enumerate(("Relative decrease in mean logical error",
                               "Fraction of profiles improved")):
        axes[i,0].text(0, 1.16, label, transform=axes[i,0].transAxes,
                       fontsize=13, color=ink, weight="bold")
    fig.colorbar(mesh, cax=fig.add_axes([.934, .16, .012, .647]), format=PercentFormatter(1))
    fig.text(.49, .092, "Mean physical bit-flip probability (%)", ha="center", fontsize=12, color=ink)
    fig.text(.065, .035, "Grey indicates mathematically infeasible combinations. A dark purple cell is feasible with little or no gain.", color=ink, fontsize=11)
    fig.savefig(OUT/"heatmaps.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    plot()
