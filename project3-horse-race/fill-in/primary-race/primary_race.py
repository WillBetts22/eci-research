"""Project 3 primary out-of-time horse race (SPEC sections 1-7; PLAN section 3, Julia's to-do).

Filled in 2026-12-10 because no master table had been delivered. SPEC.md is unchanged.
Scores, sample rule and forecast design are Julia's (juliawang/project3_horse_race.py); the resource-share
merge is the one in willbetts/forecast-reconciliation/julia_plus_resource_share.py.

Run from the repo root: python3 project3-horse-race/fill-in/primary-race/primary_race.py
Reads only committed files. Writes the CSVs and output.txt next to this file.
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
MEASURES = ['diversity', 'entropy', 'hhi', 'eci_hs4', 'eci_hs2', 'eci_groups18_goods', 'eci_groups17_goods',
            'eci_hs4_matched17', 'eci_continuous', 'log_fitness200', 'log_fitness500', 'eci_harvard']
ARMS = {'A': ['income', 'rents'], 'B': ['income', 'rents', 'resource_share']}
ORIGINS = list(range(2005, 2015))
H, DRAWS, SEED = 10, 2000, 20261118

# SPEC section 4 models, then models added after the freeze (never part of the Holm family or the verdict).
SPEC_MODELS = {m: [m] for m in MEASURES} | {'eci_hs4 + diversity': ['eci_hs4', 'diversity']}
POST = {'log_diversity': ['log_diversity'], 'eci_hs4 + log_diversity': ['eci_hs4', 'log_diversity'],
        'fitness_rank_z (converged ranks)': ['fitness_rank_z'],
        'diversity_rank_z': ['diversity_rank_z'], 'eci_rank_z': ['eci_rank_z']}

log = open(OUT / 'output.txt', 'w')


def say(*a):
    print(*a); print(*a, file=log)


scores = pd.read_csv(ROOT / 'juliawang/outputs/project3/full/all_measures.csv')
conv = pd.read_csv(ROOT / 'project3-horse-race/fill-in/fitness/fitness_converged.csv')
scores = scores.merge(conv, on=['iso3', 'year'], how='left', validate='one_to_one')
scores['log_diversity'] = np.log(scores.diversity.where(scores.diversity > 0))


def normal_scores(s):
    from scipy.stats import norm
    return pd.Series(norm.ppf((s.rank() - .5) / s.notna().sum()), index=s.index)


for a, b in [('diversity', 'diversity_rank_z'), ('eci_hs4', 'eci_rank_z')]:
    scores[b] = scores.groupby('year')[a].transform(normal_scores)
cy = pd.read_csv(ROOT / 'maitreemody/eci_growth/data/derived/country_year.csv')
rs = pd.read_csv(ROOT / 'willbetts/nightly/external-data/derived/score_panel.csv',
                 usecols=['iso3', 'year', 'resource_share'])

# SPEC section 4 sign check
for e in [m for m in MEASURES if m.startswith('eci')]:
    r = scores.groupby('year').apply(lambda d: d[e].corr(d.diversity), include_groups=False)
    assert (r > 0).all(), (e, r[r <= 0])
say('Sign check: every ECI variant correlates positively with diversity in all 25 years; no flips.')


def window(s0):
    a, b = (cy[cy.year == y].set_index('iso3') for y in (s0, s0 + H))
    s = scores[scores.year == s0].set_index('iso3').copy()
    y0, y1 = a.gdppc_ppp_const.reindex(s.index), b.gdppc_ppp_const.reindex(s.index)
    s['growth'] = 100 * np.log(y1.where(y1 > 0) / y0.where(y0 > 0)) / H
    s['income'] = np.log(y0.where(y0 > 0))
    s['rents'] = a.resource_rents_pct_gdp.reindex(s.index)
    s['resource_share'] = rs[rs.year == s0].set_index('iso3').resource_share.reindex(s.index)
    s['start'] = s0
    return s.reset_index()


RAW = pd.concat([window(s) for s in range(1995, 2015)], ignore_index=True)
NEED = ['growth', 'income', 'rents'] + MEASURES
PANEL = RAW.dropna(subset=NEED + ['resource_share'])      # same countries in both arms (matches will/spec_curve.py)
PANEL_A_ONLY = RAW.dropna(subset=NEED)                    # sensitivity: literal SPEC section 2 sample for Arm A


def predict(tr, te, cols):
    Z, V = tr[cols].astype(float), te[cols].astype(float)
    m, sd = Z.mean(), Z.std(ddof=0)
    Z, V = (Z - m) / sd, (V - m) / sd
    for y in sorted(tr.start.unique())[1:]:
        ind = (tr.start == y).astype(float)
        Z[f'p{y}'] = ind - ind.mean(); V[f'p{y}'] = 0.
    A = np.c_[np.ones(len(Z)), Z.to_numpy()]
    b, *_ = np.linalg.lstsq(A, tr.growth.to_numpy(float), rcond=None)
    with np.errstate(all='ignore'):                       # numpy 2 + Accelerate spurious matmul warnings
        p = np.c_[np.ones(len(V)), V.to_numpy()] @ b
    assert np.isfinite(p).all()
    return p


def forecasts(D, ctrl, models, origins=ORIGINS, train=None):
    out = []
    for T in origins:
        tr = D[D.start + H <= T] if train is None else D[D.start.isin(train)]
        te = D[D.start == T]
        f = te[['iso3', 'start', 'growth']].copy()
        f['n_train'] = len(tr)
        for k, v in ({'baseline': []} | models).items():
            f[k] = predict(tr, te, ctrl + v)
        out.append(f)
    return pd.concat(out, ignore_index=True)


def boot_counts(iso):
    """Country-cluster bootstrap weights: DRAWS x countries. Resampled countries keep all their origins."""
    u = np.unique(iso)
    rng = np.random.default_rng(SEED)
    return u, rng.multinomial(len(u), np.full(len(u), 1 / len(u)), size=DRAWS)


def boot_mean(x, iso):
    u, W = boot_counts(iso)
    S = pd.Series(x).groupby(np.asarray(iso)).agg(['sum', 'count']).reindex(u)
    # einsum, not @: numpy 2 + Accelerate raises spurious overflow warnings in matmul.
    out = np.einsum('ij,j', W, S['sum'].to_numpy()) / np.einsum('ij,j', W, S['count'].to_numpy())
    assert np.isfinite(out).all()
    return out


def clark_west(F, small, big):
    """One-sided Clark-West: H0 the bigger (nesting) model does not forecast better."""
    e0, e1 = F.growth - F[small], F.growth - F[big]
    f = (e0**2 - (e1**2 - (F[small] - F[big])**2)).to_numpy()
    bm = boot_mean(f, F.iso3)
    return f.mean(), (1 + (bm - f.mean() >= f.mean()).sum()) / (DRAWS + 1), (bm <= 0).mean()


def mse_diff_ci(F, ref, new):
    """MSE(ref) - MSE(new): positive favours `new`. Paired country-cluster bootstrap 95% CI."""
    d = ((F.growth - F[ref])**2 - (F.growth - F[new])**2).to_numpy()
    return (d.mean(), *np.quantile(boot_mean(d, F.iso3), [.025, .975]))


def gain(F, m, ref='baseline'):
    return 100 * (1 - ((F.growth - F[m])**2).sum() / ((F.growth - F[ref])**2).sum())


def holm(p):
    o = np.argsort(p); n = len(p); adj = np.empty(n); run = 0.
    for i, j in enumerate(o):
        run = max(run, (n - i) * p[j]); adj[j] = min(1., run)
    return adj


insample = pd.read_csv(ROOT / 'project3-horse-race/maitree/in_sample_table.csv')
stab = pd.read_csv(ROOT / 'juliawang/outputs/project3/full/stability.csv').groupby('measure').spearman.agg(['mean', 'min'])
rows, per, vs, post, FC = [], [], [], [], {}
for arm, ctrl in ARMS.items():
    F = FC[arm] = forecasts(PANEL, ctrl, SPEC_MODELS | POST)
    n_c = F.iso3.nunique()
    for name in SPEC_MODELS | POST:
        po = F.groupby('start').apply(lambda g: gain(g, name), include_groups=False)
        for T, v in po.items():
            g = F[F.start == T]
            per.append({'arm': arm, 'measure': name, 'origin': T, 'n_train': g.n_train.iloc[0], 'n_test': len(g), 'gain_pct': v})
        cw, p, p_pct = clark_west(F, 'baseline', name)
        r = {'arm': arm, 'measure': name, 'n_test': len(F), 'countries': n_c, 'origins': len(po),
             'mse_gain_pct': gain(F, name), 'origins_won': int((po > 0).sum()), 'cw_stat': cw, 'cw_p': p, 'cw_p_percentile': p_pct}
        if name in SPEC_MODELS:
            i = insample[(insample.design == f'{arm}_main') & (insample.model == name)]
            r['insample_delta_r2'] = i.delta_r2.iloc[0]
            if name in stab.index:
                r['rank_stability_mean'], r['rank_stability_min'] = stab.loc[name]
            rows.append(r)
        else:
            post.append(r)
    for ref, new in [('diversity', 'eci_hs4'), ('diversity', 'eci_hs4 + diversity'), ('log_diversity', 'eci_hs4'),
                     ('log_diversity', 'eci_hs4 + log_diversity')]:
        d, lo, hi = mse_diff_ci(F, ref, new)
        nested = ref in new.split(' + ')
        vs.append({'arm': arm, 'reference': ref, 'model': new, 'status': 'SPEC' if ref == 'diversity' else 'post-hoc',
                   'mse_reduction': d, 'ci_low': lo, 'ci_high': hi, 'gain_pct_vs_reference': gain(F, new, ref),
                   'cw_p': clark_west(F, ref, new)[1] if nested else np.nan})

M = pd.DataFrame(rows)
M['cw_p_holm'] = np.nan
for arm in ARMS:                                            # Holm across the 12 single measures, within arm
    k = (M.arm == arm) & M.measure.isin(MEASURES)
    M.loc[k, 'cw_p_holm'] = holm(M.loc[k, 'cw_p'].to_numpy())
V, P, PO = pd.DataFrame(vs), pd.DataFrame(post), pd.DataFrame(per)

# Secondary designs (SPEC section 5): reported, never decide the answer.
sec = []
for arm, ctrl in ARMS.items():
    for lab, kw in {'primary_1998_2008': dict(origins=[2008], train=[1998]), 'julia_3_origins': dict(origins=[2005, 2008, 2014])}.items():
        F = forecasts(PANEL, ctrl, SPEC_MODELS, **kw)
        for m in SPEC_MODELS:
            sec.append({'design': lab, 'arm': arm, 'measure': m, 'n_test': len(F), 'mse_gain_pct': gain(F, m)})
S = pd.DataFrame(sec)

# Post-freeze scale check. Raw scores whose sample mean drifts over time (Harvard's published ECI, diversity) can move
# every forecast in an origin up or down together. Two ways to isolate the cross-country content:
#   gain_zscored   : standardize every measure within its start year, then rerun the SPEC design
#   gain_within    : keep the SPEC forecasts but remove each origin's mean error before computing MSE
ZMODELS = {m: [m] for m in MEASURES + ['log_diversity']} | {'eci_hs4 + diversity': ['eci_hs4', 'diversity'],
                                                             'eci_hs4 + log_diversity': ['eci_hs4', 'log_diversity']}
Zp = PANEL.copy()
zc = MEASURES + ['log_diversity']
Zp[zc] = Zp.groupby('start')[zc].transform(lambda x: (x - x.mean()) / x.std(ddof=0))
sc, ZF = [], {}
for arm, ctrl in ARMS.items():
    F, Z = FC[arm], forecasts(Zp, ctrl, ZMODELS)
    ZF[arm] = Z
    err = lambda m: (F.growth - F[m]) - (F.growth - F[m]).groupby(F.start).transform('mean')
    for m in ZMODELS:
        sc.append({'arm': arm, 'measure': m, 'gain_spec_raw': gain(F, m), 'gain_within_origin': 100 * (1 - (err(m)**2).sum() / (err('baseline')**2).sum()),
                   'gain_zscored': gain(Z, m), 'origins_won_zscored': int((Z.groupby('start').apply(lambda g: gain(g, m), include_groups=False) > 0).sum()),
                   'cw_p_zscored': clark_west(Z, 'baseline', m)[1]})
SC = pd.DataFrame(sc)
zv = []
for arm in ARMS:
    for ref, new in [('diversity', 'eci_hs4'), ('log_diversity', 'eci_hs4')]:
        d = mse_diff_ci(ZF[arm], ref, new)
        zv.append({'arm': arm, 'reference': ref, 'model': new, 'mse_reduction': d[0], 'ci_low': d[1], 'ci_high': d[2]})
ZV = pd.DataFrame(zv)
drift = PANEL.groupby('start')[['eci_hs4', 'eci_harvard', 'diversity', 'log_diversity']].mean()

# Sensitivities for the decision cell: sample, influential countries, SPEC sample.
sens = []
for arm in ARMS:
    F = FC[arm]
    loo = pd.Series({c: gain(F[F.iso3 != c], 'eci_hs4') for c in F.iso3.unique()})
    contrib = ((F.growth - F.baseline)**2 - (F.growth - F.eci_hs4)**2).groupby(F.iso3).sum()
    top = contrib.abs().nlargest(5).index
    sens.append({'arm': arm, 'check': 'leave-one-country-out gain, min', 'value': loo.min(), 'detail': loo.idxmin()})
    sens.append({'arm': arm, 'check': 'leave-one-country-out gain, max', 'value': loo.max(), 'detail': loo.idxmax()})
    sens.append({'arm': arm, 'check': 'gain without the 5 most influential countries', 'value': gain(F[~F.iso3.isin(top)], 'eci_hs4'), 'detail': ' '.join(top)})
F = forecasts(PANEL_A_ONLY, ARMS['A'], SPEC_MODELS)
cw = clark_west(F, 'baseline', 'eci_hs4')
d = mse_diff_ci(F, 'diversity', 'eci_hs4')
sens += [{'arm': 'A', 'check': 'SPEC section 2 sample (no resource-share requirement): gain', 'value': gain(F, 'eci_hs4'), 'detail': f'N={len(F)}'},
         {'arm': 'A', 'check': 'same: unadjusted Clark-West p', 'value': cw[1], 'detail': ''},
         {'arm': 'A', 'check': 'same: MSE reduction vs diversity', 'value': d[0], 'detail': f'95% CI [{d[1]:.3f}, {d[2]:.3f}]'}]
E = pd.DataFrame(sens)

for df, f in [(M, 'master_table'), (V, 'eci_vs_diversity'), (P, 'post_freeze_measures'), (PO, 'per_origin'),
              (S, 'secondary_designs'), (E, 'sensitivity'), (SC, 'scale_check'), (ZV, 'eci_vs_diversity_zscored'),
              (drift.reset_index(), 'sample_mean_by_year')]:
    df.round(4).to_csv(OUT / f'{f}.csv', index=False)

# Cross-check: the two committed runs on the same design must agree with this one.
w = pd.read_csv(ROOT / 'project3-horse-race/will/spec_curve.csv')
for arm in ARMS:
    a = w[w.arm == arm].iloc[0]
    for col, m in [('gain_eci_hs4', 'eci_hs4'), ('gain_diversity', 'diversity'), ('gain_eci_plus_diversity', 'eci_hs4 + diversity')]:
        mine = M[(M.arm == arm) & (M.measure == m)].mse_gain_pct.iloc[0]
        assert abs(mine - a[col]) < 0.002, (arm, m, mine, a[col])
say('Cross-check: Arm A and Arm B gains equal will/spec_curve.csv to 3 decimals.')

# SPEC section 7 decision rule, applied mechanically.
def cell(arm, m='eci_hs4'):
    return M[(M.arm == arm) & (M.measure == m)].iloc[0]


A, B = cell('A'), cell('B')
ci = V[(V.arm == 'A') & (V.reference == 'diversity') & (V.model == 'eci_hs4')].iloc[0]
beats = A.cw_p_holm < .05
earns = beats and ci.ci_low > 0 and B.mse_gain_pct > 0
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30)
say('\nMASTER TABLE\n' + M.round(3).to_string(index=False))
say('\nECI vs DIVERSITY\n' + V.round(3).to_string(index=False))
say('\nPOST-FREEZE (not in verdict)\n' + P.round(3).to_string(index=False))
say('\nSECONDARY DESIGNS (gain %)\n' + S.pivot(index='measure', columns=['design', 'arm'], values='mse_gain_pct').round(2).to_string())
say('\nPER ORIGIN, eci_hs4 (gain %)\n' + PO[PO.measure == 'eci_hs4'].pivot(index=['origin', 'n_test'], columns='arm', values='gain_pct').round(2).to_string())
say('\nSENSITIVITY\n' + E.round(3).to_string(index=False))
say('\nSCALE CHECK (post-freeze)\n' + SC.round(3).to_string(index=False))
say('\nECI vs DIVERSITY, scores standardized within year (post-freeze)\n' + ZV.round(3).to_string(index=False))
say('\nSAMPLE MEAN OF RAW SCORES BY START YEAR\n' + drift.round(3).to_string())
say('\nSPEC SECTION 7')
say(f'  Arm A: eci_hs4 Holm-adjusted Clark-West p = {A.cw_p_holm:.3f} (unadjusted {A.cw_p:.3f}) -> beats baseline: {beats}')
say(f'  Arm A: MSE reduction vs diversity {ci.mse_reduction:.3f}, 95% CI [{ci.ci_low:.3f}, {ci.ci_high:.3f}] -> above zero: {ci.ci_low > 0}')
say(f'  Arm B: pooled gain {B.mse_gain_pct:.2f}% -> positive: {B.mse_gain_pct > 0}')
say('  VERDICT: ' + ('ECI earns its keep' if earns else 'ECI ~ diversity' if beats and ci.ci_low <= 0 <= ci.ci_high else 'No forecast value' if not beats else 'beats baseline and diversity in A only'))
say(f'  Arms disagree in the sign of the gain: {(A.mse_gain_pct > 0) != (B.mse_gain_pct > 0)}')
log.close()
