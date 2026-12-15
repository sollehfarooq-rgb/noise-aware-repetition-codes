import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


def plot(root):
    data = np.genfromtxt(root/'sweep.csv', delimiter=',', names=True)
    x = data['cv']
    y = data['majority']
    z = data['aware']
    ink, blue, green = '#152d44', '#3d5ca9', '#007b69'
    fig = plt.figure(figsize=(10, 6.3))
    ax = fig.add_axes([.095, .28, .71, .49])
    fig.text(.095,.915,'When does noise-aware decoding help?', size=22, weight='bold', color=ink)
    fig.text(.095,.848,'Three-qubit repetition code   /   Mean bit-flip probability fixed at 12%   /   Ideal checks', size=12, color=ink)
    ax.set(xlim=(0,x[-1]), ylim=(0,.044), yticks=np.arange(5)/100, xticks=np.arange(0,.71,.1))
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.set_xlabel('Variation across qubits (standard deviation / mean)', labelpad=9, color=ink, fontsize=11)
    ax.set_title('Logical error probability', loc='left', size=11, color=ink)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=7, colors=ink)
    ax.grid(axis='y', color='#dce4eb')
    ax.fill_between(x,y,z,color='#e3f4ef')
    ax.plot(x,y,color=blue,lw=3)
    ax.plot(x,z,color=green,lw=2.6,ls='--')
    for rate, color, name in [(y[-1],blue,'Majority'),(z[-1],green,'Noise-aware')]:
        ax.scatter(x[-1],rate,c=color,s=38,clip_on=False,zorder=4)
        ax.text(x[-1]+.015, rate, f'{name}\n{rate:.2%}', color=color, va='center', weight='bold',size=11)
    ax.annotate('Same correction for\nevery syndrome', (.28,.039), (.19,.022),
                ha='center',color=ink,fontsize=11,arrowprops=dict(arrowstyle='->',color=ink))
    fig.text(.095,.09,'Rates move linearly from (12%, 12%, 12%) to (1%, 15%, 20%).',weight='bold',color=ink, size=11)
    fig.text(.095,.047,'Exact enumeration of all eight error patterns. The noise-aware decoder knows the true rates.',color=ink,size=10)
    for ext in ['png','pdf']:
        metadata = {'CreationDate': None} if ext == 'pdf' else {}
        fig.savefig(root / ('comparison.' + ext), dpi=180, metadata=metadata)
    plt.close(fig)
