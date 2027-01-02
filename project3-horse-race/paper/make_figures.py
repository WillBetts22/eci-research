"""Figure for the Project 3 paper: forecast gain by origin. Reads committed CSVs only.
Run from the repo root: python3 project3-horse-race/paper/make_figures.py
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / 'figures'
p = pd.read_csv(ROOT / 'project3-horse-race/fill-in/primary-race/per_origin.csv')
SERIES = [('eci_hs4', 'ECI (HS4)', '#257de0', 'o'), ('diversity', 'Diversity', '#f47230', 's'),
          ('eci_harvard', 'ECI (Harvard)', '#00b894', '^')]
INK, MUTED = '#1f1f1f', '#6b6b6b'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': MUTED, 'axes.labelcolor': INK, 'xtick.color': MUTED, 'ytick.color': MUTED})
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True)
for ax, arm, title in zip(axes, 'AB', ['Arm A: income + resource rents', 'Arm B: adds resource export share']):
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.grid(axis='y', color='#e6e6e6', lw=0.6)
    for k, label, col, mk in SERIES:
        s = p[(p.arm == arm) & (p.measure == k)].sort_values('origin')
        ax.plot(s.origin, s.gain_pct, color=col, lw=2, marker=mk, ms=4.5, mec='white', mew=0.8)
        y, other = s.gain_pct.iloc[-1], {'A': {'diversity': 4, 'eci_hs4': -4}}.get(arm, {}).get(k, 0)
        ax.annotate(label, (s.origin.iloc[-1], y), xytext=(6, other), textcoords='offset points',
                    va='center', fontsize=8, color=INK)
    ax.set_title(title, fontsize=9, color=INK, loc='left')
    ax.set_xticks(range(2005, 2015, 1)); ax.set_xticklabels([f"'{str(y)[2:]}" for y in range(2005, 2015)])
    ax.set_xlim(2004.5, 2016.6)
    ax.set_xlabel('Forecast origin')
    for sp in ('top', 'right'):
        ax.spines[sp].set_visible(False)
axes[0].set_ylabel('Forecast gain vs baseline (%)')
fig.tight_layout()
fig.savefig(OUT / 'gain_by_origin.pdf'); fig.savefig(OUT / 'gain_by_origin.png', dpi=200)
