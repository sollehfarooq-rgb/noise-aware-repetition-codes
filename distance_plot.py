"""The earlier comparison, holding each relative profile fixed across means."""
import numpy as np

from plot_style import BLUE, MARKERS, RED, SERIES, STYLE, panel, percent, plt, save


@plt.rc_context(STYLE)
def plot(rows, path, pdf=False):
    data = np.asarray(rows)
    data = data[data[:, 2] == .12]
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.05))
    fig.subplots_adjust(left=.092, right=.974, top=.86, bottom=.23, wspace=.32)
    for ax in (left, right):
        ax.set_xticks(range(3,12,2))
        ax.set_xlim(2.6,11.4)
    panel(left, "a", "Logical error at CV = 0.75")
    left.set_ylabel("Logical error probability")
    selected = data[data[:,1] == .75]
    for col, name, color, fmt in [(3,"Majority",BLUE,"o-"), (4,"Maximum likelihood",RED,"s--")]:
        left.semilogy(selected[:,0], selected[:,col], fmt, color=color, mfc="white", label=name)
    left.legend(loc="lower left", borderpad=.1)
    panel(right, "b", "Reduction relative to majority")
    for cv, color, marker in zip((.25,.5,.75,.9), SERIES, MARKERS):
        group = data[data[:,1] == cv]
        right.errorbar(group[:,0], group[:,5], yerr=group[:,7], color=color,
                       marker=marker, mfc="white", capsize=3)
        right.text(11.45, group[-1,5], f"{cv:.2f}", va="center", color=color, fontsize=12)
    right.set(xlim=(2.6,12.95), ylim=(-.05,1.06))
    right.text(11.45, 1.012, "CV", va="center", fontsize=11.5)
    percent(right)
    fig.supxlabel("Bit-flip distance, $d$", y=.055, fontsize=14)
    save(fig, path, pdf)
