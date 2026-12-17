"""Calibration sensitivity for the earlier uniform-derived profiles."""
import numpy as np

from plot_style import MARKERS, SERIES, STYLE, panel, percent, plt, save


@plt.rc_context(STYLE)
def plot(rows, path, pdf=False):
    data = np.asarray(rows)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), sharey=True)
    fig.subplots_adjust(left=.105, right=.975, top=.79, bottom=.22, wspace=.095)
    for ax, cv, letter in zip(axes, (.50, .75), "ab"):
        panel(ax, letter, f"CV = {cv:.2f}")
        ax.axhline(0, color=".35", lw=.9, ls=(0, (3, 3)))
        for d, color, marker in zip((3, 5, 7, 9, 11), SERIES, MARKERS):
            group = data[(data[:, 0] == d) & (data[:, 1] == cv)]
            x, y, se = group[:, 2], group[:, 5], group[:, 6]
            ax.errorbar(x*100, y, yerr=se, color=color, marker=marker,
                        markevery=2, ms=4.6, capsize=2, elinewidth=.9,
                        mfc="white", label=f"$d = {d}$")
        ax.set(xlim=(-1.8,101), ylim=(-.63,.9), xticks=[0,25,50,75,99],
               yticks=np.arange(-60,81,20)/100)
        percent(ax)
    axes[0].set_ylabel("Reduction in mean logical error")
    axes[1].text(50, -.15, "Majority performs better below zero", ha="center",
                 fontsize=11.5, color=".32")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center",
               ncol=5, bbox_to_anchor=(.54,1.015), columnspacing=1.8)
    fig.supxlabel("Maximum relative error in the estimated rates (%)", y=.048, fontsize=14)
    save(fig, path, pdf)
