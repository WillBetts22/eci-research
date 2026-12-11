"""Independent recheck of fill-in/fitness: rebuild each yearly network and iterate Fitness without importing
fitness_converged.py. Uses scipy.special.logsumexp, a plain pandas groupby RCA, and a fixed 5,000 iterations.

Run from the repo root: python3 project3-horse-race/fill-in/review/recheck_fitness.py   (needs the gitignored HS4 trade file)
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import logsumexp
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
src = next(p for p in (ROOT / 'juliawang/data/raw/atlas_hs92_country_product_year_4.csv',
                       ROOT / 'willbetts/nightly/external-data/raw/atlas_hs92_country_product_year_4.csv') if p.exists())
t = pd.read_csv(src, usecols=['country_iso3_code', 'product_hs92_code', 'year', 'export_value'], dtype={'product_hs92_code': str})
t.columns = [{'country_iso3_code': 'c', 'product_hs92_code': 'p', 'export_value': 'x'}.get(k, k) for k in t.columns]
t = t[t.p.str.len().eq(4) & t.p.str.isdigit() & t.year.between(1995, 2019) & (t.x > 0)]
pop = pd.read_csv(ROOT / 'maitreemody/eci_growth/data/derived/country_year.csv').set_index(['iso3', 'year']).population
ref = pd.read_csv(ROOT / 'project3-horse-race/fill-in/fitness/fitness_converged.csv')
rows = []
for y, g in t.groupby('year'):
    tot = g.groupby('c').x.sum()
    ok = [c for c in tot.index if tot[c] >= 1e9 and pop.get((c, y), 0) >= 1e6]
    g = g[g.c.isin(ok)]
    rca = (g.x / g.groupby('c').x.transform('sum')) / (g.groupby('p').x.transform('sum') / g.x.sum())
    e = g[rca >= 1]
    M = pd.crosstab(e.c, e.p).to_numpy().astype(bool); names = sorted(e.c.unique())
    LM = np.where(M, 0., -np.inf)
    f, q = np.zeros(M.shape[0]), np.zeros(M.shape[1])
    for _ in range(5000):
        # the normalization constant cancels in ranks, so only centre the logs to keep them bounded
        f2 = logsumexp(LM + q, axis=1); q2 = -logsumexp(LM.T - f, axis=1)
        step, f, q = (f2 - f2.max()) - f, f2 - f2.max(), q2 - q2.max()
    r = ref[ref.year == y].set_index('iso3').reindex(names).log_fitness_conv
    # round first: some neighbours converge to an exact tie, and without rounding the last digit decides their order
    a, b = pd.Series(f, names).round(6).rank(), r.rank()
    rows.append({'year': y, 'countries': len(names), 'same_countries': len(names) == (ref.year == y).sum() and r.notna().all(),
                 'spearman': spearmanr(f, r)[0], 'countries_in_exact_ties': int(a.duplicated(keep=False).sum()), 'countries_reordered': int(((a - b).abs() > .5).sum()),
                 'tied': ' '.join(a.index[a.duplicated(keep=False)]), 'max_log10_step_at_5000': np.abs(step).max() / np.log(10)})
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv(OUT / 'recheck_fitness.csv', index=False)
