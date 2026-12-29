"""Plot the fixed digital comparisons across the six-second chart window."""
import matplotlib.pyplot as plt
import numpy as np
from verify_motion import OUT, read, array

rows = read(OUT, 'scores')
fig, ax = plt.subplots(figsize=(10.4, 4.6))
fig.subplots_adjust(left=.08, bottom=.21, right=.83, top=.74)
fig.text(.06, .88, 'Neutral fitting helped Epic and hurt Alexa on this shot',
         fontsize=17, weight='bold', color='#192637')
fig.text(.06, .80, 'Change in mean absolute RGB error on 18 colored patches  /  10-bit codes',
         fontsize=11, color='#455770')
for name, color in [('Alexa', '#AC451D'), ('Epic', '#006C73')]:
    group = [r for r in rows if r['source'].startswith(name.lower())]
    y = np.full(144, np.nan)
    y[array(group, 'frame').astype(int)-96] = array(group, 'change')
    ax.plot(np.arange(96, 240), y, color=color, linewidth=1.15)
    m = np.nanmean(y)
    ax.text(242, m, f'{name}   {m:+.2f}', va='center', color=color, weight='bold')
ax.axvline(152, color='#9AABB5', lw=1, ls='--')
ax.axhline(0, color='#57687D', lw=1)
ax.set_xlim(96, 239)
ax.set_xticks([96, 120, 144, 168, 192, 216, 239])
ax.set_yticks([-6, -4, -2, 0, 2, 4, 6])
ax.set_ylim(-6.2, 6.2)
ax.spines[:].set_visible(False)
ax.grid(axis='y', color='#E5E9EE')
ax.set_axisbelow(True)
ax.tick_params(length=0, colors='#425269', pad=5)
fig.text(.06, .06, 'CML Válvula  /  5219 frames 96–239  /  Frame 152 used for calibration only  /  Lower is better',
         color='#455770', fontsize=10)
fig.savefig(OUT/'change.png', dpi=155)
