"""Figures for the Gaussian-derived profiles."""
import numpy as np
from matplotlib.patches import Patch
from matplotlib.ticker import PercentFormatter

from grid import OUT, LENGTHS, CVS, MEANS
from plot_style import BLUE, RED, STYLE, panel, plt, save


def edges(values):
    mid = (values[1:] + values[:-1]) / 2
    return np.r_[values[0], mid, values[-1]]


@plt.rc_context(STYLE)
def plot(pdf=False):
    fig, axes = plt.subplots(2, 5, figsize=(12, 6.3), sharex=True, sharey=True)
    fig.subplots_adjust(left=.078, right=.913, top=.842, bottom=.16,
                        wspace=.13, hspace=.33)
    cmap = plt.get_cmap("YlGnBu").with_extremes(bad="none")
    excluded = dict(facecolor="#eeeef0", edgecolor="#bbbcc1", hatch="////", lw=0)
    for j, d in enumerate(LENGTHS):
        data = np.genfromtxt(OUT/f"d{d}.csv", names=True, delimiter=",")
        axes[0, j].set_title(f"$d = {d}$", fontsize=13)
        for i, field in enumerate(("relative", "improved")):
            ax = axes[i, j]
            values = data[field].reshape(len(MEANS), len(CVS)).T
            # Leave the hatching visible only where no set of rates exists.
            ax.patch.set(**excluded)
            mesh = ax.pcolormesh(edges(MEANS), edges(CVS), values, cmap=cmap,
                                 vmin=0, vmax=1, shading="flat", rasterized=True)
            ax.set_yticks(np.arange(0, 2.41, .6))
            ax.set_xticks([.001,.15,.30,.45], ["0.1", "15", "30", "45"])
            ax.tick_params(direction="out", length=2.5, pad=4, labelsize=11)
            if j == 0:
                ax.set_ylabel("Population CV")
    fig.text(.078, .936, r"$\mathbf{(a)}$  Relative decrease in mean logical error", fontsize=15)
    fig.text(.078, .484, r"$\mathbf{(b)}$  Fraction of profiles improved", fontsize=15)
    fig.colorbar(mesh, cax=fig.add_axes([.932, .16, .012, .682]),
                 format=PercentFormatter(1, decimals=0))
    fig.legend([Patch(**excluded)], ["Infeasible mean and CV"],
               bbox_to_anchor=(.93,.985), loc="upper right")
    fig.supxlabel("Mean physical bit-flip probability (%)", y=.04, fontsize=14)
    save(fig, OUT/"heatmaps.png", pdf)


@plt.rc_context(STYLE)
def spread(pdf=False):
    """The spread here is across profiles, even with exact likelihoods."""
    data = np.genfromtxt(OUT/"convergence.csv", names=True, delimiter=",")
    rows = data[(data["n"] == 10000) & (data["cv"] == .75) & (data["mean"] == .12)]
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 3.95))
    fig.subplots_adjust(left=.095, right=.97, top=.84, bottom=.21, wspace=.31)
    panel(left, "a", "Mean logical error probability")
    left.semilogy(rows["d"], rows["majority"], "o-", color=BLUE,
                  mfc="white", label="Majority")
    left.semilogy(rows["d"], rows["aware"], "s--", color=RED,
                  mfc="white", label="Maximum likelihood")
    left.set(xticks=LENGTHS, xlabel="Bit-flip distance, $d$", ylim=(5e-5,.05))
    left.legend(loc="lower left", borderpad=.1)
    panel(right, "b", "Median and 10th–90th percentiles")
    for row in rows:
        low, mid, high = (row[k] for k in ("p10_gain","median_gain","p90_gain"))
        d = row["d"]
        right.plot([low,high], [d,d], "|-", ms=9, color=BLUE)
        right.plot(mid, d, "o", ms=7, color=BLUE)
        right.annotate(f"{mid:.1%}", (mid,d), xytext=(0,7),
                       textcoords="offset points", ha="center", fontsize=11)
    right.set(xlim=(-.02,1), ylim=(12,1.5), yticks=LENGTHS, ylabel="Bit-flip distance, $d$",
              xlabel="Relative decrease for individual profiles")
    right.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    save(fig, OUT/"spread.png", pdf)


if __name__ == "__main__":
    plot()
    spread()
