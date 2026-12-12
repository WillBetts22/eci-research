"""Converged Fitness (PLAN section 3, Aiden's to-do), filled in 2026-12-10 because no packet was delivered.

Same yearly networks as juliawang/project3_horse_race.py (population >= 1M, goods exports >= $1B, HS4, RCA >= 1).
Tacchella et al. (2012) map, normalized to mean 1 every iteration, run in LOG space so nothing underflows
and no floor is needed (Julia's run used a 1e-250 floor).

Two different notions of convergence are recorded per year:
  rank  : the country ordering did not change for STABLE consecutive iterations, AND extrapolating every country's
          current log-growth rate, no neighbouring pair would cross within the next HORIZON iterations
          (the crossing-time idea of Pugliese, Zaccaria & Pietronero 2016).
  level : max |change in log10 F| < 1e-8 in one iteration (Julia's criterion).

Run from the repo root: python3 project3-horse-race/fill-in/fitness/fitness_converged.py
Needs the HS4 trade file (gitignored; juliawang/data/README.md has the download command and MD5).
"""
from pathlib import Path
import hashlib
import sys
import numpy as np
import pandas as pd
from scipy.stats import norm, rankdata

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
MD5 = '5d87b2ac45517bf4e0e50600140672e5'
CANDIDATES = [ROOT / 'juliawang/data/raw/atlas_hs92_country_product_year_4.csv',
              ROOT / 'willbetts/nightly/external-data/raw/atlas_hs92_country_product_year_4.csv']
STABLE, HORIZON, MAX_ITER = 200, 10_000, 20_000


def lse(a, M):
    """log(sum_j M_ij exp(a_j)) for a 0/1 matrix M."""
    k = a.max()
    with np.errstate(all='ignore'):          # numpy 2 + Accelerate emits spurious matmul warnings
        s = M @ np.exp(a - k)
    if (s > 1e-280).all():                   # below ~1e-308 doubles go subnormal and lose precision before reaching 0
        return k + np.log(s)
    A = np.where(M > 0, a, -np.inf)          # so redo every row with its own offset
    k = A.max(axis=1)
    return k + np.log(np.exp(A - k[:, None]).sum(axis=1))


def lmean(a):
    return a.max() + np.log(np.exp(a - a.max()).mean())


def fitness(M, names):
    Mt = M.T
    block = ''
    f, q = np.zeros(M.shape[0]), np.zeros(M.shape[1])
    order, since, level_iter, rank_iter = None, 0, None, None
    for it in range(1, MAX_ITER + 1):
        fn, qn = lse(q, M), -lse(-f, Mt)     # simultaneous update, as in Tacchella et al. and Julia's code
        fn, qn = fn - lmean(fn), qn - lmean(qn)
        step = fn - f
        new = np.argsort(-fn, kind='stable')
        since = since + 1 if order is not None and (new == order).all() else 0
        order, f, q = new, fn, qn
        delta = np.abs(step).max() / np.log(10)
        if level_iter is None and delta < 1e-8:
            level_iter = it
        if since >= STABLE and it % 50 == 0:
            gap, closing = -np.diff(f[order]), np.diff(step[order])     # gap >= 0; closing > 0 means converging pair
            t = np.where(closing > 1e-14, gap / np.maximum(closing, 1e-300), np.inf)
            i = int(t.argmin())
            block = '' if t[i] > HORIZON else f'{names[order[i]]}/{names[order[i + 1]]} (ranks {i + 1}-{i + 2})'
            if t.min() > HORIZON:
                rank_iter = it
                break
    return f, {'iterations': it, 'rank_converged': rank_iter is not None, 'last_rank_change_iter': it - since, 'blocking_pair': block,
               'level_converged_1e_8': level_iter is not None, 'max_log10_update': delta,
               'countries_still_decaying': int((step / np.log(10) < -1e-6).sum())}


def main():
    src = next((p for p in CANDIDATES if p.exists()), None)
    if src is None:
        sys.exit('HS4 trade file missing: see juliawang/data/README.md')
    h = hashlib.md5()
    with open(src, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 22), b''):
            h.update(b)
    assert h.hexdigest() == MD5, 'trade file is not the release Julia used'
    cy = pd.read_csv(ROOT / 'maitreemody/eci_growth/data/derived/country_year.csv')
    parts = [c.loc[c.year.between(1995, 2019) & c.product_hs92_code.str.fullmatch(r'\d{4}')] for c in
             pd.read_csv(src, usecols=['country_iso3_code', 'product_hs92_code', 'year', 'export_value'],
                         dtype={'product_hs92_code': str}, chunksize=500_000)]
    trade = pd.concat(parts, ignore_index=True)
    julia = pd.read_csv(ROOT / 'juliawang/outputs/project3/full/all_measures.csv')
    rows, log = [], []
    for year, d in trade.groupby('year'):
        X = d.pivot(index='country_iso3_code', columns='product_hs92_code', values='export_value')
        pop = cy[cy.year == year].set_index('iso3').population.reindex(X.index)
        X = X.loc[X.sum(axis=1).ge(1e9) & pop.ge(1e6)].fillna(0.)
        X = X.loc[:, X.sum(axis=0) > 0]
        rca = X.div(X.sum(axis=1), axis=0) / (X.sum(axis=0) / X.to_numpy().sum())
        M = (rca >= 1).astype(float)
        M = M.loc[M.sum(axis=1) > 0, M.sum(axis=0) > 0]
        f, dg = fitness(M.to_numpy(), list(M.index))
        s = pd.DataFrame({'iso3': M.index, 'year': int(year), 'log_fitness_conv': f / np.log(10)})
        # Levels depend on the stopping iteration when a country decays; ranks do not. Normal scores of the ranks:
        s['fitness_rank_z'] = norm.ppf((rankdata(f) - .5) / len(f))
        j = julia[julia.year == year].merge(s, on='iso3')
        assert len(j) == len(M) and set(j.iso3) == set(M.index)            # same network as Julia
        assert np.allclose(j.diversity, M.sum(axis=1).reindex(j.iso3))     # same RCA matrix
        log.append({'year': int(year), 'countries': len(M), 'products': M.shape[1], **dg,
                    'spearman_vs_fitness200': j.log_fitness_conv.corr(j.log_fitness200, method='spearman'),
                    'spearman_vs_eci_hs4': j.log_fitness_conv.corr(j.eci_hs4, method='spearman'),
                    'spearman_vs_diversity': j.log_fitness_conv.corr(j.diversity, method='spearman')})
        rows.append(s)
        print(log[-1], flush=True)
    pd.concat(rows).to_csv(OUT / 'fitness_converged.csv', index=False)
    pd.DataFrame(log).to_csv(OUT / 'convergence_log.csv', index=False)


if __name__ == '__main__':
    main()
