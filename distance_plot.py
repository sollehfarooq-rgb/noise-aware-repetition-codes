"""Plot relative and absolute performance at the original 12% mean."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def plot(rows, path):
    data = np.asarray(rows)
    data = data[data[:, 2] == 0.12]
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.6, 4.8))
    fig.subplots_adjust(left=.09, right=.97, top=.77, bottom=.23, wspace=.34)
    fig.suptitle("Decoding at a fixed 12% mean bit-flip rate", x=.07, ha="left",
                 fontsize=17, weight="bold", color="#18314c")
    for ax in (left, right):
        ax.set_xticks(range(3, 12, 2))
        ax.set_xlabel("Bit-flip distance")
        ax.spines[["right", "top"]].set_visible(False)
        ax.grid(axis="y", alpha=.22)
    left.set_title("Logical error rate at CV = 0.75", loc="left")
    selected = data[data[:, 1] == .75]
    for col, name, color in [(3, "Majority", "#435ba4"), (4, "Noise-aware", "#007763")]:
        left.semilogy(selected[:, 0], selected[:, col], "o-", label=name, color=color)
    left.legend(frameon=False)
    right.set_title("Relative reduction by CV", loc="left")
    for cv, color in zip([.25, .5, .75, .9], ["#778598", "#435ba4", "#007763", "#ad4c15"]):
        group = data[data[:, 1] == cv]
        right.errorbar(group[:, 0], 100*group[:, 5], yerr=100*group[:, 7],
                       label=f"{cv:.2f}", color=color, marker="o", capsize=3)
    right.set_ylim(-4, 100)
    right.yaxis.set_major_formatter("{x:.0f}%")
    right.legend(frameon=False, loc="lower right", ncol=2, fontsize=9)
    fig.text(.07, .047, "300 synthetic profiles per point. Bars show one standard error across profiles. Ideal checks and known rates.", fontsize=10)
    fig.savefig(path, dpi=150)
    plt.close(fig)
