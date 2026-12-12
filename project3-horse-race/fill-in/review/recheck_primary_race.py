"""Independent recheck of fill-in/primary-race (written 2026-12-11 for the review step in REMAINING.md).

Rebuilds the race from the committed inputs WITHOUT importing primary_race.py. Different tools on purpose:
statsmodels OLS on formula-free design matrices, start-year dummies instead of centred ones (the forecast uses the
average dummy effect), and an analytic country-clustered Clark-West t-test next to a resampling one.

Run from the repo root: python3 project3-horse-race/fill-in/review/recheck_primary_race.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
M12 = ['diversity', 'entropy', 'hhi', 'eci_hs4', 'eci_hs2', 'eci_groups18_goods', 'eci_groups17_goods',
       'eci_hs4_matched17', 'eci_continuous', 'log_fitness200', 'log_fitness500', 'eci_harvard']
lines = []


def say(s=''):
    print(s); lines.append(str(s))


m = pd.read_csv(ROOT / 'juliawang/outputs/project3/full/all_measures.csv')
cy = pd.read_csv(ROOT / 'maitreemody/eci_growth/data/derived/country_year.csv')[
    ['iso3', 'year', 'gdppc_ppp_const', 'resource_rents_pct_gdp']]
share = pd.read_csv(ROOT / 'willbetts/nightly/external-data/derived/score_panel.csv')[['iso3', 'year', 'resource_share']]
end = cy[['iso3', 'year', 'gdppc_ppp_const']].rename(columns={'gdppc_ppp_const': 'gdp10'})
end['year'] -= 10
d = (m.merge(cy, on=['iso3', 'year']).merge(end, on=['iso3', 'year']).merge(share, on=['iso3', 'year']))
d = d[d.year <= 2014]
d['y'] = 10 * np.log(d.gdp10 / d.gdppc_ppp_const)
d['linc'] = np.log(d.gdppc_ppp_const)
d['log_diversity'] = np.log(d.diversity)
d = d.dropna(subset=['y', 'linc', 'resource_rents_pct_gdp', 'resource_share'] + M12).reset_index(drop=True)


def fc(cols):
    out = []
    for T in range(2005, 2015):
        tr, te = d[d.year <= T - 10], d[d.year == T]
        D = pd.get_dummies(tr.year).astype(float)
        fit = sm.OLS(tr.y.to_numpy(), np.hstack([tr[cols].to_numpy(float), D.to_numpy()])).fit()
        b, a = fit.params[:len(cols)], fit.params[len(cols):]
        out.append(pd.Series(te[cols].to_numpy(float).dot(b) + (a * D.mean().to_numpy()).sum(), index=te.index))
    return pd.concat(out)


ARMS = {'A': ['linc', 'resource_rents_pct_gdp'], 'B': ['linc', 'resource_rents_pct_gdp', 'resource_share']}
ref = pd.read_csv(ROOT / 'project3-horse-race/fill-in/primary-race/master_table.csv')
rows, within, gran = [], [], []
for arm, c in ARMS.items():
    base = fc(c); t = d.loc[base.index]; iso = t.iso3.to_numpy()
    e0 = t.y - base
    P = {k: fc(c + [k]) for k in M12 + ['log_diversity']} | {'eci_hs4 + diversity': fc(c + ['eci_hs4', 'diversity'])}
    u, idx = np.unique(iso, return_inverse=True)
    n_c = np.bincount(idx)
    rng = np.random.default_rng(1)                       # deliberately not the SPEC seed
    draws = rng.integers(0, len(u), (5000, len(u)))

    def boot(x):
        s = np.bincount(idx, weights=np.asarray(x))
        return s[draws].sum(1) / n_c[draws].sum(1)

    for k in M12 + ['eci_hs4 + diversity']:
        e1 = t.y - P[k]
        f = e0**2 - e1**2 + (base - P[k])**2
        dev = np.bincount(idx, weights=(f - f.mean()).to_numpy())
        se = np.sqrt((dev**2).sum()) / len(f)
        rows.append({'arm': arm, 'measure': k, 'n_test': len(t), 'countries': len(u),
                     'gain': 100 * (1 - (e1**2).sum() / (e0**2).sum()), 'cw_p_analytic': norm.sf(f.mean() / se),
                     'cw_p_boot': (boot(f) - f.mean() >= f.mean()).mean()})
    dm = lambda e: e - e.groupby(t.year).transform('mean')
    w0 = dm(e0)
    for k in ['eci_hs4', 'diversity', 'log_diversity', 'eci_harvard']:
        w1 = dm(t.y - P[k]); diff = w0**2 - w1**2
        keep = ~np.isin(iso, ['GNQ'])
        contrib = diff.groupby(t.iso3).sum().abs().nlargest(5).index
        k5 = ~np.isin(iso, contrib)
        lo, hi = np.quantile(boot(diff), [.025, .975])
        per = [1 - (w1[t.year == y]**2).sum() / (w0[t.year == y]**2).sum() for y in range(2005, 2015)]
        within.append({'arm': arm, 'comparison': f'{k} vs baseline', 'gain_within_origin_pct': 100 * (1 - (w1**2).sum() / (w0**2).sum()),
                       'mse_reduction': diff.mean(), 'ci_low': lo, 'ci_high': hi, 'origins_won': int((np.array(per) > 0).sum()),
                       'gain_without_GNQ': 100 * (1 - (w1[keep]**2).sum() / (w0[keep]**2).sum()),
                       'gain_without_top5': 100 * (1 - (w1[k5]**2).sum() / (w0[k5]**2).sum()), 'top5': ' '.join(contrib)})
    for k in ['diversity', 'log_diversity']:
        r, w1 = dm(t.y - P[k]), dm(t.y - P['eci_hs4']); diff = r**2 - w1**2
        lo, hi = np.quantile(boot(diff), [.025, .975])
        within.append({'arm': arm, 'comparison': f'eci_hs4 vs {k}', 'gain_within_origin_pct': 100 * (1 - (w1**2).sum() / (r**2).sum()),
                       'mse_reduction': diff.mean(), 'ci_low': lo, 'ci_high': hi})
    for a_, b_ in [('eci_hs4', 'eci_groups18_goods'), ('eci_hs4', 'eci_groups17_goods'), ('eci_hs4', 'eci_hs2'),
                   ('eci_hs4_matched17', 'eci_groups17_goods')]:
        for kind, g in [('SPEC', lambda e: e), ('within origin', dm)]:
            diff = g(t.y - P[b_])**2 - g(t.y - P[a_])**2     # positive favours the finer index
            lo, hi = np.quantile(boot(diff), [.025, .975])
            gran.append({'arm': arm, 'finer': a_, 'coarser': b_, 'errors': kind, 'mse_reduction': diff.mean(), 'ci_low': lo, 'ci_high': hi})
R, W, G = pd.DataFrame(rows), pd.DataFrame(within), pd.DataFrame(gran)
G.round(4).to_csv(OUT / 'granularity_forecast_test.csv', index=False)
for arm in ARMS:
    k = (R.arm == arm) & R.measure.isin(M12)
    R.loc[k, 'holm_analytic'] = multipletests(R.loc[k, 'cw_p_analytic'], method='holm')[1]
    R.loc[k, 'holm_boot'] = multipletests(R.loc[k, 'cw_p_boot'], method='holm')[1]
C = R.merge(ref[['arm', 'measure', 'n_test', 'mse_gain_pct', 'cw_p', 'cw_p_holm']], on=['arm', 'measure'], suffixes=('', '_ref'))
C['gain_diff'] = C.gain - C.mse_gain_pct
C.round(4).to_csv(OUT / 'recheck_primary_race.csv', index=False)
W.round(4).to_csv(OUT / 'within_origin.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30)
say(C.round(3).to_string(index=False))
say(f'\nLargest absolute gap in gain: {C.gain_diff.abs().max():.6f} pp; same N: {(C.n_test == C.n_test_ref).all()}')
assert C.gain_diff.abs().max() < 1e-3 and (C.n_test == C.n_test_ref).all()
say('\nWITHIN-ORIGIN (each origin\'s mean error removed; added in review, post-freeze)\n' + W.round(3).to_string(index=False))
say('\nGRANULARITY: finer vs coarser index, paired country bootstrap (added in review, post-freeze)\n' + G.round(3).to_string(index=False))
(OUT / 'recheck_primary_race.txt').write_text('\n'.join(lines) + '\n')
