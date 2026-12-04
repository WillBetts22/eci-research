"""Project 3, paper section 4: in-sample horse race of complexity measures for 10-year growth.

Takes the Project 1 regression (maitreemody/eci_growth) and swaps in each SPEC section 4 measure one at
a time. It also fits ECI plus diversity together and ECI residualized on diversity.

Run from the repo root:  python3 maitreemody/project3/in_sample_horse_race.py

Design (see findings.md for the reasons):
  * Outcome: 100 * ln(GDPpc_{t+10} / GDPpc_t) / 10, PPP constant international $ (SPEC section 1).
  * Windows: start years 1995, 2004, 2014 (main). These are the Project 1 decades, with 1995 standing in
    for 1994 because the HS measures begin in 1995. Robustness: every start year 1995-2014.
  * Sample: Julia's (population >= 1M and goods exports >= $1B in the start year, already applied in
    all_measures.csv). Complete cases across all measures and all controls, so every row of a design
    uses the same countries.
  * Controls: Arm A = log GDPpc_t + resource rents_t (start year, not the decade average).
    Arm B = A + resource export share_t. "In-sample only" = A + Atlas decade increase in
    natural-resource exports (Will's Project 1 control; it uses future information).
  * Start-year fixed effects. Each measure is z-scored within start year on the final sample, so
    coefficients are pp/yr per 1 SD. SEs are clustered by country.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'project3-horse-race/maitree'  # section packet (PLAN.md §3)

MEASURES = ['diversity', 'entropy', 'hhi', 'eci_hs4', 'eci_hs2', 'eci_groups18_goods',
            'eci_groups17_goods', 'eci_hs4_matched17', 'eci_continuous', 'log_fitness200',
            'log_fitness500', 'eci_harvard']
MAIN_STARTS = [1995, 2004, 2014]
ALL_STARTS = list(range(1995, 2015))
H = 10


def load():
    m = pd.read_csv(ROOT / 'juliawang/outputs/project3/full/all_measures.csv')
    cy = pd.read_csv(ROOT / 'willbetts/project1/data/derived/country_year_p1.csv')
    share = pd.read_csv(ROOT / 'willbetts/nightly/external-data/derived/score_panel.csv',
                        usecols=['iso3', 'year', 'resource_share'])
    return m, cy, share


def windows(m, cy, share, starts):
    """One row per country x window, with start-year regressors."""
    idx = cy.set_index(['iso3', 'year'])
    rows = []
    for s in starts:
        w = m[m.year == s].set_index('iso3').drop(columns='year')
        a = idx.xs(s, level='year').reindex(w.index)
        b = idx.xs(s + H, level='year').reindex(w.index)
        w['start'] = s
        for tag, col in [('ppp', 'gdppc_ppp_const'), ('usd', 'gdppc_const_usd')]:
            w[f'growth_{tag}'] = 100 * (np.log(b[col]) - np.log(a[col])) / H
            w[f'lny0_{tag}'] = np.log(a[col])
        w['rents'] = a.resource_rents_pct_gdp
        # Atlas control (willbetts/project1/run.py:49-51): decade change in NR exports, deflated to
        # start-year dollars, as % of start-year nominal GDP.
        nr_end_real = b.nr_core * a.us_deflator / b.us_deflator
        w['nr_increase'] = 100 * (nr_end_real - a.nr_core) / a.gdp_current_usd
        rows.append(w.reset_index())
    W = pd.concat(rows, ignore_index=True)
    W = W.merge(share.rename(columns={'year': 'start'}), on=['iso3', 'start'], how='left')
    need = ['growth_ppp', 'lny0_ppp', 'growth_usd', 'lny0_usd', 'rents', 'resource_share',
            'nr_increase'] + MEASURES
    n0 = len(W)
    W = W.dropna(subset=need).copy()
    # Residualize eci_hs4 on diversity within each start year (the Mealy et al. 2019 question:
    # what does the eigenvector add beyond the count of products?).
    W['eci_resid_div'] = np.nan
    for s, g in W.groupby('start'):
        X = np.column_stack([np.ones(len(g)), g.diversity])
        beta, *_ = np.linalg.lstsq(X, g.eci_hs4, rcond=None)
        W.loc[g.index, 'eci_resid_div'] = g.eci_hs4 - X @ beta
    # Log diversity (post-hoc robustness, added 2026-11-24): raw product counts are right-skewed, and the
    # ECI-vs-diversity comparison turns out to depend on this choice.
    W['log_diversity'] = np.log(W.diversity)
    for c in MEASURES + ['eci_resid_div', 'log_diversity']:
        grp = W.groupby('start')[c]
        W[c] = (W[c] - grp.transform('mean')) / grp.transform('std')
    return W, n0


def fit(D, rhs):
    return smf.ols(f'growth ~ {rhs}', D).fit(cov_type='cluster',
                                             cov_kwds={'groups': pd.factorize(D.iso3)[0]})


DESIGNS = {
    # name: (starts, outcome units, controls, label)
    'A_main': (MAIN_STARTS, 'ppp', 'lny0 + rents', 'Arm A (primary)'),
    'B_main': (MAIN_STARTS, 'ppp', 'lny0 + rents + resource_share', 'Arm B (+ resource export share)'),
    'atlas_main': (MAIN_STARTS, 'ppp', 'lny0 + rents + nr_increase',
                   'In-sample only: Arm A + Atlas decade change in NR exports'),
    'A_all_starts': (ALL_STARTS, 'ppp', 'lny0 + rents', 'Arm A, every start 1995-2014 (overlapping)'),
    'A_const_usd': (MAIN_STARTS, 'usd', 'lny0 + rents', 'Arm A, constant 2015 US$ outcome'),
}

MODELS = [(m, m, m) for m in MEASURES] + [
    ('eci_hs4 + diversity', 'eci_hs4 + diversity', 'eci_hs4'),
    ('eci_hs4 residualized on diversity', 'eci_resid_div', 'eci_resid_div'),
    ('log_diversity (post-hoc)', 'log_diversity', 'log_diversity'),
    ('eci_hs4 + log_diversity (post-hoc)', 'eci_hs4 + log_diversity', 'eci_hs4'),
]


def run():
    m, cy, share = load()
    stab = pd.read_csv(ROOT / 'juliawang/outputs/project3/full/stability.csv')
    stab = stab.groupby('measure').spearman.agg(rank_stability_mean='mean', rank_stability_min='min')
    cache, out, coverage = {}, [], []
    for name, (starts, unit, ctrl, label) in DESIGNS.items():
        key = tuple(starts)
        if key not in cache:
            cache[key] = windows(m, cy, share, starts)
        W, n0 = cache[key]
        D = W.assign(growth=W[f'growth_{unit}'], lny0=W[f'lny0_{unit}'])
        fe = ' + C(start)' if len(starts) > 1 else ''
        base = fit(D, ctrl + fe)
        div_only = {'diversity': fit(D, f'{ctrl} + diversity{fe}'),
                    'log_diversity': fit(D, f'{ctrl} + log_diversity{fe}')}
        coverage.append({'design': name, 'windows_before_complete_cases': n0, 'n': int(base.nobs),
                         'countries': D.iso3.nunique(),
                         **{f'n_{s}': int((D.start == s).sum()) for s in starts if len(starts) <= 3}})
        for model, rhs, focal in MODELS:
            r = fit(D, f'{ctrl} + {rhs}{fe}')
            row = {'design': name, 'design_label': label, 'model': model,
                   'coef': r.params[focal], 'se': r.bse[focal], 'p': r.pvalues[focal],
                   'r2': r.rsquared, 'adj_r2': r.rsquared_adj,
                   'baseline_r2': base.rsquared, 'baseline_adj_r2': base.rsquared_adj,
                   'delta_r2': r.rsquared - base.rsquared,
                   'delta_adj_r2': r.rsquared_adj - base.rsquared_adj,
                   'n': int(r.nobs), 'countries': D.iso3.nunique()}
            if model.startswith('eci_hs4 + '):
                dv = 'log_diversity' if 'log_' in model else 'diversity'
                row.update(div_coef=r.params[dv], div_se=r.bse[dv], div_p=r.pvalues[dv],
                           delta_r2_vs_diversity=r.rsquared - div_only[dv].rsquared)
            out.append(row)
    T = pd.DataFrame(out)
    T = T.merge(stab, left_on='model', right_index=True, how='left')
    T.to_csv(OUT / 'in_sample_table.csv', index=False, float_format='%.4f')
    pd.DataFrame(coverage).to_csv(OUT / 'sample_coverage.csv', index=False)
    return T, pd.DataFrame(coverage)


if __name__ == '__main__':
    T, C = run()
    pd.set_option('display.width', 200)
    print(C.to_string(index=False))
    for d, g in T.groupby('design', sort=False):
        print(f'\n== {d}  (baseline R2 {g.baseline_r2.iloc[0]:.3f}, N {g.n.iloc[0]})')
        print(g[['model', 'coef', 'se', 'p', 'delta_r2', 'delta_adj_r2']]
              .sort_values('delta_r2', ascending=False).to_string(index=False, float_format='%.3f'))
    e = T[T.model.str.startswith('eci_hs4 + ')]
    print('\nECI + diversity (raw and log):')
    print(e[['design', 'model', 'coef', 'p', 'div_coef', 'div_p', 'delta_r2_vs_diversity']]
          .to_string(index=False, float_format='%.3f'))
