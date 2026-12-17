"""Two paths with identical mean and CV at every point."""
import numpy as np

from decoder import exact
from plot_style import BLUE, RED, STYLE, panel, percent, plt, save


def reflect(p):
    """Change the sign of each deviation from the mean."""
    return 2*p.mean(axis=-1, keepdims=True) - p


@plt.rc_context(STYLE)
def plot(root, pdf=True):
    data = np.genfromtxt(root/'sweep.csv', delimiter=',', names=True)
    p = np.column_stack([data[key] for key in ('p1', 'p2', 'p3')])
    original = np.column_stack([data['majority'], data['aware']])
    reflected = np.array([exact(row) for row in reflect(p)])
    x = data['cv']
    fig, axes = plt.subplots(1, 2, figsize=(9.7, 3.95), sharey=True)
    fig.subplots_adjust(left=.095, right=.974, top=.85, bottom=.25, wspace=.10)
    for ax, values, letter, title in zip(
            axes, (original, reflected), "ab", ("1%, 15%, 20%", "23%, 9%, 4%")):
        panel(ax, letter, "Final rates of " + title)
        ax.plot(x, values[:, 0], color=BLUE, lw=2.3, label="Majority")
        ax.plot(x, values[:, 1], color=RED, ls=(0, (4, 3)), marker="o",
                markevery=10, mfc="white", ms=4.2, label="Maximum likelihood")
        ax.set(xlim=(-.012, .70), ylim=(.006, .0425),
               xticks=np.arange(0,.7,.1), yticks=[.01,.02,.03,.04])
        percent(ax)
    axes[0].set_ylabel("Logical error probability")
    axes[0].legend(loc="lower left", handlelength=2.8, borderpad=.25)
    axes[1].text(.33, .021, "Both decoders make the same\ncorrection for each syndrome.",
                 ha="center", va="center", fontsize=12)
    # At this point the two patterns for syndrome 10 exchange likelihoods.
    a,b,c = p.T
    difference = (1-a)*b*c - a*(1-b)*(1-c)
    cross = np.interp(0., difference, x)
    axes[0].plot([cross, cross], [.006, np.interp(cross, x, original[:,0])],
                 color=".35", ls=":", lw=1.1)
    axes[0].annotate(f"CV ≈ {cross:.3f}", (cross, .029),
                     xytext=(-8, 0), textcoords="offset points", ha="right")
    fig.supxlabel("Coefficient of variation of the physical flip rates", y=.055, fontsize=14)
    save(fig, root/"comparison.png", pdf)
