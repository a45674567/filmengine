"""Visualize published repeat measurements without loading third-party images."""
import matplotlib.pyplot as plt
import numpy as np
from verify import rows, SCAN

data = rows(SCAN, "levels", 36)
fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.3), sharey=True)
fig.subplots_adjust(left=.10, right=.96, wspace=.12, top=.75, bottom=.20)
fig.suptitle("Film B changed brightness between scans", x=.10, ha='left',
             fontsize=17, fontweight='bold', y=.96)
fig.text(.10, .815, "Each dot represents one color channel in one region of a radiochromic film.",
         color='#475568', fontsize=10)
for ax, field, title in zip(axes, ('rms_DN', 'drift_range_DN'),
                            ('Spatial RMS after mean removal', 'Range of scan means')):
    for i, (group, color) in enumerate(zip(dict.fromkeys(r['group'] for r in data),
                                            ['#20599a', '#168379', '#b6431f'])):
        points = [float(r[field]) for r in data if r['group']==group]
        y = 2-i+np.linspace(-.22, .22, len(points))
        ax.scatter(points, y, s=32, alpha=.88, color=color, linewidth=.45, edgecolors='white')
    ax.set_xlim(0, 400)
    ax.set_ylim(-.5, 2.5)
    ax.set_yticks([0, 1, 2], ['Film B', 'Film A', 'Strips'])
    ax.set_xticks([0, 100, 200, 300, 400])
    ax.set_title(title, fontsize=11, loc='left', pad=10)
    ax.grid(axis='x', color='#e2e7ec')
    ax.set_axisbelow(True)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, labelsize=9, colors='#364154', pad=6)
fig.text(.10, .045, "Delivered 16-bit counts (DN)    /    75 dpi    /    Dosepy calibration strips and dose maps A and B",
         color='#475568', fontsize=9)
fig.savefig(SCAN/'repeatability.png', dpi=150)
