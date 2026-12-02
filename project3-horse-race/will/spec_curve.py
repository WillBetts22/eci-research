"""Project 3, SPEC section 8: specification curve for eci_hs4 and diversity.

96 specs per measure = resource control (4) x outcome units (2) x origins (3) x sample (2) x horizon (2).
Everything else follows SPEC sections 2 and 5: Julia's scores (all_measures.csv), ISO3 merge, complete cases
across all section-4 measures plus resource share (so every control choice is scored on the same countries),
expanding training window (start >= 1995, start + h <= T), regressors standardized on training data only,
centered training-period dummies, OLS. The Atlas decade-change resource control is not used.

Pooled MSE gain (%) = 100 * (1 - SSE_model / SSE_baseline), summed over all scored origins.

Run from the repo root: python3 project3-horse-race/will/spec_curve.py
Writes spec_curve.csv, spec_curve_per_origin.csv and spec_curve.png next to this file.
"""
from itertools import product
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
MEASURES = ['diversity', 'entropy', 'hhi', 'eci_hs4', 'eci_hs2', 'eci_groups18_goods', 'eci_groups17_goods',
            'eci_hs4_matched17', 'eci_continuous', 'log_fitness200', 'log_fitness500', 'eci_harvard']

scores = pd.read_csv(ROOT / 'juliawang/outputs/project3/full/all_measures.csv')
cy = pd.read_csv(ROOT / 'maitreemody/eci_growth/data/derived/country_year.csv')
rs = pd.read_csv(ROOT / 'willbetts/nightly/external-data/derived/score_panel.csv', usecols=['iso3', 'year', 'resource_share'])

# Sign check (SPEC section 4): ECI must correlate positively with diversity every year.
sign = scores.groupby('year')[['eci_hs4', 'diversity']].corr().xs('eci_hs4', level=1)['diversity']
assert (sign > 0).all(), sign[sign <= 0]

UNITS = {'ppp': 'gdppc_ppp_const', 'const_usd': 'gdppc_const_usd'}
CONTROLS = {'none': [], 'rents': ['rents'], 'share': ['resource_share'], 'both': ['rents', 'resource_share']}
ORIGINS = {'all_2005_2014': list(range(2005, 2015)), 'julia_3': [2005, 2008, 2014],
           'excl_2009_2012': [2005, 2006, 2007, 2008, 2013, 2014]}
SAMPLES = ['all', 'excl_commodity']
HORIZONS = [5, 10]
MODELS = {'baseline': [], 'eci_hs4': ['eci_hs4'], 'diversity': ['diversity'], 'eci_plus_diversity': ['eci_hs4', 'diversity']}


def window(start, h, unit):
    a = cy[cy.year == start].set_index('iso3')
    b = cy[cy.year == start + h].set_index('iso3')
    s = scores[scores.year == start].set_index('iso3').copy()
    y0, y1 = a[UNITS[unit]].reindex(s.index), b[UNITS[unit]].reindex(s.index)
    s['growth'] = 100 * np.log(y1.where(y1 > 0) / y0.where(y0 > 0)) / h
    s['income'] = np.log(y0.where(y0 > 0))
    s['rents'] = a.resource_rents_pct_gdp.reindex(s.index)
    s['start'] = start
    s = s.reset_index().merge(rs.rename(columns={'year': 'start'}), on=['iso3', 'start'], how='left')
    return s.dropna(subset=['growth', 'income', 'rents', 'resource_share'] + MEASURES)


PANEL = {(h, u): pd.concat([window(s, h, u) for s in range(1995, 2025 - h)]) for h in HORIZONS for u in UNITS}


def predict(tr, te, cols):
    Xtr, Xte = tr[cols].astype(float), te[cols].astype(float)
    m, sd = Xtr.mean(), Xtr.std(ddof=0)
    Xtr, Xte = (Xtr - m) / sd, (Xte - m) / sd
    for y in sorted(tr.start.unique())[1:]:
        ind = (tr.start == y).astype(float)
        Xtr[f'p{y}'] = ind - ind.mean()
        Xte[f'p{y}'] = 0.
    A = np.c_[np.ones(len(Xtr)), Xtr.to_numpy()]
    b, *_ = np.linalg.lstsq(A, tr.growth.to_numpy(float), rcond=None)
    # numpy 2.0 + macOS Accelerate emits spurious matmul RuntimeWarnings; check the result instead.
    with np.errstate(all='ignore'):
        pred = np.c_[np.ones(len(Xte)), Xte.to_numpy()] @ b
    assert np.isfinite(pred).all()
    return pred


rows, per_origin = [], []
for ctrl, unit, oset, sample, h in product(CONTROLS, UNITS, ORIGINS, SAMPLES, HORIZONS):
    D = PANEL[h, unit]
    if sample == 'excl_commodity':
        D = D[D.resource_share < 0.25]
    sse = dict.fromkeys(MODELS, 0.)
    n_test = 0
    for T in ORIGINS[oset]:
        tr, te = D[D.start + h <= T], D[D.start == T]
        e = {k: float(((te.growth - predict(tr, te, ['income'] + CONTROLS[ctrl] + v)) ** 2).sum()) for k, v in MODELS.items()}
        for k in MODELS:
            sse[k] += e[k]
        n_test += len(te)
        per_origin.append({'control': ctrl, 'units': unit, 'origins': oset, 'sample': sample, 'horizon': h, 'origin': T,
                           'n_train': len(tr), 'n_test': len(te),
                           **{f'gain_{k}': 100 * (1 - e[k] / e['baseline']) for k in MODELS if k != 'baseline'}})
    rows.append({'control': ctrl, 'units': unit, 'origins': oset, 'sample': sample, 'horizon': h, 'n_test': n_test,
                 **{f'gain_{k}': 100 * (1 - sse[k] / sse['baseline']) for k in MODELS if k != 'baseline'},
                 'eci_minus_diversity': 100 * (sse['diversity'] - sse['eci_hs4']) / sse['baseline']})

R = pd.DataFrame(rows)
base = (R.units == 'ppp') & (R.origins == 'all_2005_2014') & (R['sample'] == 'all') & (R.horizon == 10)
R['arm'] = np.where(base & (R.control == 'rents'), 'A', np.where(base & (R.control == 'both'), 'B', ''))
R.round(3).to_csv(OUT / 'spec_curve.csv', index=False)
pd.DataFrame(per_origin).round(3).to_csv(OUT / 'spec_curve_per_origin.csv', index=False)

# Summary printed for findings.md
pd.set_option('display.width', 200)
print('Arm A / Arm B:'); print(R[R.arm != ''].round(2).to_string(index=False))
print(f"\nShare of 96 specs with gain > 0: eci_hs4 {(R.gain_eci_hs4 > 0).mean():.3f}, diversity {(R.gain_diversity > 0).mean():.3f}, "
      f"eci+diversity {(R.gain_eci_plus_diversity > 0).mean():.3f}")
print(f"Share where eci_hs4 beats diversity: {(R.eci_minus_diversity > 0).mean():.3f}")
print(f"Share where eci+diversity beats diversity alone: {(R.gain_eci_plus_diversity > R.gain_diversity).mean():.3f}")
print('Median gains:', R[['gain_eci_hs4', 'gain_diversity', 'gain_eci_plus_diversity', 'eci_minus_diversity']].median().round(2).to_dict())
for dim in ['control', 'units', 'origins', 'sample', 'horizon']:
    print(f'\nBy {dim}:'); print(R.groupby(dim)[['gain_eci_hs4', 'gain_diversity', 'eci_minus_diversity']]
                                  .agg(['median', lambda s: (s > 0).mean()]).round(2).to_string())

# Specification-curve figure: sorted gains on top, spec choices underneath.
fig, (ax, axd) = plt.subplots(2, 1, figsize=(12, 8.5), sharex=True, gridspec_kw={'height_ratios': [2.2, 1.6]})
S = R.sort_values('gain_eci_hs4').reset_index(drop=True)
x = np.arange(len(S))
ax.axhline(0, color='0.4', lw=0.8)
ax.scatter(x, S.gain_diversity, s=14, color='#9aa5b1', label='diversity (same spec)', zorder=2)
ax.scatter(x, S.gain_eci_hs4, s=18, color='#1f4e79', label='eci_hs4', zorder=3)
for arm, c in [('A', '#c0392b'), ('B', '#e08e0b')]:
    i = S.index[S.arm == arm]
    ax.scatter(i, S.gain_eci_hs4[i], s=110, facecolor='none', edgecolor=c, lw=2, zorder=4, label=f'Arm {arm} (SPEC section 3)')
ax.set_ylabel('Pooled out-of-time MSE gain vs baseline (%)')
ax.set_title('Project 3 specification curve: does adding ECI (HS4) improve growth forecasts? 96 specs, sorted by ECI gain')
ax.legend(loc='upper left', frameon=False, fontsize=9)
labels, ypos = [], 0
for dim, levels in [('control', list(CONTROLS)), ('units', list(UNITS)), ('origins', list(ORIGINS)),
                    ('sample', SAMPLES), ('horizon', HORIZONS)]:
    for lv in levels:
        on = S[dim] == lv
        axd.scatter(x[on], np.full(on.sum(), ypos), marker='|', s=60, color='#1f4e79')
        labels.append(f'{dim}: {lv}'); ypos -= 1
    ypos -= 0.5
ticks, y = [], 0
for dim, levels in [('control', CONTROLS), ('units', UNITS), ('origins', ORIGINS), ('sample', SAMPLES), ('horizon', HORIZONS)]:
    for _ in levels:
        ticks.append(y); y -= 1
    y -= 0.5
axd.set_yticks(ticks); axd.set_yticklabels(labels, fontsize=8)
axd.set_xlabel('Specification (rank by ECI gain)')
for a in (ax, axd):
    a.spines[['top', 'right']].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / 'spec_curve.png', dpi=150)
