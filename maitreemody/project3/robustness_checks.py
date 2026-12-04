"""Extra checks for findings.md: data match, dropped countries, single decades, outliers, Frisch-Waugh.

Run from the repo root:  python3 maitreemody/project3/robustness_checks.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import in_sample_horse_race as h  # noqa: E402

m, cy, share = h.load()
mc = pd.read_csv(h.ROOT / 'maitreemody/eci_growth/data/derived/country_year.csv')
j = cy.merge(mc, on=['iso3', 'year'], suffixes=('', '_m'))
for c in ['gdppc_ppp_const', 'gdppc_const_usd', 'resource_rents_pct_gdp']:
    print(f'{c}: max abs diff vs Maitree country_year.csv = {(j[c] - j[c + "_m"]).abs().max()}')

W, _ = h.windows(m, cy, share, h.MAIN_STARTS)
raw = pd.concat([m[m.year == s][['iso3']].assign(start=s) for s in h.MAIN_STARTS])
k = raw.merge(W[['iso3', 'start']], how='left', indicator=True)
print('dropped by complete cases:', k[k._merge == 'left_only'][['iso3', 'start']].values.tolist())

D = W.assign(growth=W.growth_ppp, lny0=W.lny0_ppp)
cl = lambda d: {'groups': pd.factorize(d.iso3)[0]}
ctrl = 'lny0 + rents + C(start)'

joint = smf.ols(f'growth ~ {ctrl} + eci_hs4 + diversity', D).fit()
rx = smf.ols(f'eci_hs4 ~ {ctrl} + diversity', D).fit().resid
ry = smf.ols(f'growth ~ {ctrl} + diversity', D).fit().resid
print(f'Frisch-Waugh: joint ECI coef {joint.params.eci_hs4:.4f}, partialled {np.polyfit(rx, ry, 1)[0]:.4f}')

print('Single start years (HC1):')
for s in h.MAIN_STARTS:
    d = D[D.start == s]
    for v in ['eci_hs4', 'diversity', 'log_diversity']:
        r = smf.ols(f'growth ~ lny0 + rents + {v}', d).fit(cov_type='HC1')
        print(f'  {s} {v}: {r.params[v]:.2f} (p {r.pvalues[v]:.3f}), n {int(r.nobs)}')

f = smf.ols(f'growth ~ {ctrl} + eci_hs4', D).fit()
stud = f.get_influence().resid_studentized_external
print('outliers |stud| >= 3:', D[np.abs(stud) >= 3][['iso3', 'start']].values.tolist())
Dk = D[np.abs(stud) < 3]
b = smf.ols(f'growth ~ {ctrl}', Dk).fit()
for v in ['eci_hs4', 'diversity', 'log_diversity', 'eci_continuous']:
    r = smf.ols(f'growth ~ {ctrl} + {v}', Dk).fit(cov_type='cluster', cov_kwds=cl(Dk))
    print(f'  without outliers {v}: {r.params[v]:.3f} (p {r.pvalues[v]:.3f}), '
          f'dR2 {r.rsquared - b.rsquared:.3f}, n {int(r.nobs)}')
