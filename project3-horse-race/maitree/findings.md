# Project 3, §4: in-sample horse race of complexity measures

Maitree Mody, 2026-11-24. Spec: `project3-horse-race/SPEC.md`. Task: `project3-horse-race/PLAN.md` §3.

**Question.** Using the Project 1 growth regression, which complexity measure explains 10-year growth best
once income and resources are held fixed? And does ECI add anything beyond plain diversity?

**Short answer.** In-sample, HS4 ECI adds about 3 points of R² on top of income and rents (0.75 pp/yr per SD,
p = 0.006). **Whether ECI beats plain diversity depends on how diversity is measured.** Against the raw product
count (the SPEC measure), ECI clearly wins: raw diversity is not significant, and in a joint model it drops to
zero. Against *log* diversity, which is a post-hoc check, the two are about equal. Log diversity alone does slightly better
than ECI (ΔR² 0.039 vs 0.032), and in the joint model neither clearly dominates. The gains are about 40% of the
Project 1 SITC-era size, and they shrink once the start-year resource export share is added (Arm B).

## Design
| Choice | Value | Why |
|---|---|---|
| Outcome | `100·ln(GDPpc_{t+10}/GDPpc_t)/10`, PPP (`gdppc_ppp_const`) | SPEC §1. Constant 2015 US$ is a robustness design |
| Windows | Start years 1995, 2004, 2014 (main) | The Project 1 decades. 1995 replaces 1994 because the HS measures begin in 1995. Windows overlap by 1 year |
| Sample | Julia's: pop ≥ 1M and goods exports ≥ $1B at start; complete cases across all 12 measures and all controls | Every model in a design uses the same 348 country-windows (136 countries; 97 / 116 / 135 per start) |
| Controls | Arm A: log GDPpc_t + resource rents_t (start year) | SPEC §3. Project 1 used the decade-average rents, which uses future information |
| | Arm B: A + resource export share_t | SPEC §3, pre-specified robustness |
| | In-sample only: A + Atlas decade increase in NR exports | Will's Project 1 control (`willbetts/project1/run.py:49-51`). **Uses future information: in-sample only** |
| Estimation | OLS with start-year FE. Each measure z-scored within start year, so coefficients are pp/yr per SD. SEs clustered by country | Same as Project 1 |
| Residualized ECI | `eci_hs4` minus its within-year linear fit on diversity, then z-scored | The Mealy et al. (2019) question |

## Main table (Arm A, N = 348, baseline R² = 0.152)
| Measure | Coef (pp/yr per SD) | SE | p | ΔR² | Arm B ΔR² | In-sample-only ΔR² |
|---|---|---|---|---|---|---|
| eci_continuous | 1.29 | 0.28 | <0.001 | 0.090 | 0.074 | 0.074 |
| eci_harvard | 1.08 | 0.29 | <0.001 | 0.061 | 0.045 | 0.050 |
| eci_hs4_matched17 | 0.83 | 0.28 | 0.003 | 0.039 | 0.024 | 0.029 |
| entropy | 0.73 | 0.26 | 0.004 | 0.033 | 0.016 | 0.027 |
| **eci_hs4** | **0.75** | 0.27 | 0.006 | **0.032** | 0.019 | 0.025 |
| eci_hs2 | 0.46 | 0.18 | 0.008 | 0.019 | 0.009 | 0.006 |
| hhi | −0.51 | 0.20 | 0.010 | 0.019 | 0.006 | 0.017 |
| eci_groups17_goods | 0.39 | 0.18 | 0.033 | 0.017 | 0.007 | 0.006 |
| eci_groups18_goods | 0.37 | 0.16 | 0.022 | 0.015 | 0.005 | 0.005 |
| **diversity** | **0.35** | 0.24 | 0.147 | **0.011** | 0.004 | 0.010 |
| log_diversity (post-hoc) | 0.79 | 0.27 | 0.003 | 0.039 | 0.023 | 0.043 |
| eci_hs4 resid. on diversity | 0.24 | 0.18 | 0.181 | 0.007 | 0.005 | 0.005 |
| log_fitness200 † | 0.22 | 0.22 | 0.321 | 0.007 | 0.004 | 0.029 |
| log_fitness500 † | 0.18 | 0.21 | 0.377 | 0.005 | 0.003 | 0.026 |

† Finite-iteration Fitness, not converged in any year (`juliawang/outputs/project3/full/fitness_diagnostics.csv`).
Aiden's converged Fitness (`log_fitness_conv`) was not delivered, so Fitness is "unresolved" as SPEC §4 says.

## Findings
1. **Every ECI variant is positive and most are significant, but the gains are modest.** HS4 ECI: +0.75 pp/yr
   per SD (p = 0.006), ΔR² = +0.032. That is about 40% of the Project 1 SITC gain over 1974–2024 with rents as the control
   (+0.078, `willbetts/project1/README.md` finding 2). The HS era includes the commodity-boom decade, where ECI was weakest in Project 1.
   Source: `in_sample_table.csv`, design `A_main`.
2. **ECI vs diversity is not settled in-sample: it depends on raw vs log diversity.**
   - *Raw diversity (the SPEC measure):* with both in the model, ECI is 0.72 (p = 0.013) and diversity is
     0.05 (p = 0.85). ECI adds ΔR² +0.021 over a diversity-only model. This holds in all five designs
     (ECI p ≤ 0.03, diversity p ≥ 0.76).
   - *Log diversity (post-hoc, added after seeing the raw result):* log diversity alone is 0.79 (p = 0.003,
     ΔR² 0.039), slightly above ECI. In the joint model ECI is 0.42 (p = 0.10) and log diversity 0.56
     (p = 0.04). ECI adds only ΔR² +0.007 over log diversity. Across designs ECI's joint p ranges from 0.03 to 0.31,
     significant only with every start year or the constant-US$ outcome.
   - So "ECI beats diversity" mostly reflects raw counts being a badly scaled proxy: going from 50 to 100
     products matters more than going from 900 to 950. Julia's out-of-time race also uses raw diversity, so
     **the §5 ECI-vs-diversity test should probably add log diversity** (a SPEC change needs Julia + Will).
   - Residualizing ECI on raw diversity alone gives a weak term (0.24 per SD, p = 0.18). That residual is
     cleaned of diversity but not of income. The joint model is the proper test (Frisch–Waugh; checked: the
     coefficients match exactly).
   Source: rows `eci_hs4 + diversity`, `log_diversity (post-hoc)`, `eci_hs4 + log_diversity (post-hoc)`.
3. **The lab's grouped indexes lose most of the signal.** The 18-group ECI's ΔR² is 0.015, half of HS4's.
   In Arm B the grouped indexes are no longer significant (p = 0.14–0.16). This matches Will's Q04 and Julia's
   out-of-time results. HS4 ECI restricted to the products the 17 groups cover (`eci_hs4_matched17`, ΔR² 0.039) does
   *as well as* HS4, so the loss comes from grouping, not from the product coverage.
4. **Continuous-RCA ECI and Harvard's published ECI fit best in-sample** (ΔR² 0.090 and 0.061). This is the
   opposite of the out-of-time ranking, where continuous ECI did worse than binary (Julia: RMSE 2.220 vs 2.115).
   In-sample fit doesn't guarantee forecast value, which is the reason for §5.
5. **The resource control matters, as in the forecast reconciliation.** Adding start-year resource export
   share (Arm B) cuts HS4 ECI's ΔR² from 0.032 to 0.019. ECI stays significant (0.64, p = 0.024). The Atlas
   decade-change control raises the baseline R² from 0.15 to 0.26, but ECI's coefficient barely moves
   (0.66, p = 0.009). It also turns Fitness significant (0.48, p = 0.003), because the non-converged Fitness
   scores are extreme for oil exporters (AGO, GNQ, IRQ, LBY…), whose commodity shock this control absorbs.

**Robustness.** Every start year 1995–2014 (N = 2,314, overlapping windows, clustered SEs): HS4 ECI 0.84
(p = 0.001), ΔR² 0.036. Diversity 0.34 (p = 0.17). Constant-US$ outcome: ECI 0.83, ΔR² 0.039. The ranking of
measures is essentially the same in all five designs.

**Other checks** (`robustness_checks.py`, printed to the terminal, not saved):
- *Single decades are weak.* Fitting each start year on its own (HC1 SEs), ECI is 0.55 (p = 0.21) in 1995,
  0.51 (p = 0.14) in 2004 and 0.93 (p = 0.012) in 2014. The pooled result depends on pooling.
- *Outliers.* Dropping the 7 windows with |studentized residual| ≥ 3 (ZWE and COD 1995; AZE, TKM and SYR 2004;
  SDN and GNQ 2014) lowers ECI to 0.58 (p = 0.011, ΔR² 0.023). Continuous ECI stays at 1.05 (p < 0.001).
  Raw diversity stays insignificant, and log diversity is 0.60 (p = 0.012, ΔR² 0.027), about level with ECI.
- *Missing countries.* Venezuela, Cuba, Yemen and North Korea (and South Sudan in 2014) pass Julia's filter
  but have no PPP GDP for the window, so they drop out. Venezuela's collapse is one of the largest
  low-ECI growth misses in Project 1, so leaving it out probably *understates* ECI slightly.
- *Data.* PPP GDP, constant-US$ GDP and rents in Will's `country_year_p1.csv` match Maitree's
  `country_year.csv` exactly (the file SPEC §1 names).

## What this does not show
In-sample fit is not forecasting skill: these regressions use the whole period to estimate the coefficients.
Whether ECI improves *out-of-time* forecasts is §5 (Julia's master table under SPEC §7). These are also
associations, not causal effects (Project 4).

## Files and how to run
- `maitreemody/project3/in_sample_horse_race.py`: the whole analysis. Writes the two CSVs below into this folder. Reads only committed repo files.
- `in_sample_table.csv`: one row per design × model, with columns coef, se, p, r2, adj_r2, baseline_r2,
  delta_r2, delta_adj_r2, n, countries, and for the joint model div_coef/div_p/delta_r2_vs_diversity. Rank
  stability (mean and min year-to-year Spearman) comes from Julia's `stability.csv`.
- `maitreemody/project3/robustness_checks.py`: the extra checks above (single decades, outliers, dropped countries, data match).
- `sample_coverage.csv`: N per design and start year, before and after complete cases.

```
python3 maitreemody/project3/in_sample_horse_race.py
```

Inputs: `juliawang/outputs/project3/full/all_measures.csv`, `juliawang/outputs/project3/full/stability.csv`,
`willbetts/project1/data/derived/country_year_p1.csv`, `willbetts/nightly/external-data/derived/score_panel.csv`.
