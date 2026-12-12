# 7. Alternative measures

## Fitness
Fitness (Tacchella et al. 2012) is the main rival to ECI. It repeats a nonlinear calculation in which a product made by any weak exporter counts for little. The calculation is supposed to settle down, but in Julia's first run it did not do so in any year. We therefore ask whether it settles at all.

**The ranking settles; the values do not.** Over 1995 to 2019, the ordering of countries meets our convergence rule in 23 of 25 years. In the other two, 2011 and 2019, the rule projects a swap between Chad and Angola, near the bottom of the list, that never happens in 20,000 iterations. The values never settle: in every year, between one and nine countries keep sliding toward zero. This is a known property of the method (Pugliese, Zaccaria and Pietronero 2016). A regression that uses log Fitness therefore partly depends on when the calculation was stopped.

**Fitness is close to diversity.** Its rank correlation with diversity is 0.96 to 0.98 in every year, against 0.81 to 0.91 with ECI. Albeaik et al. (2017) also noted this closeness.

**It does not improve forecasts.** Log Fitness at 200 and 500 iterations does slightly worse than the baseline in both arms (-0.75% and -0.95% in Arm A). Using converged ranks instead gives +0.69% in Arm A (unadjusted p = 0.117) and -2.32% in Arm B. This says log Fitness is a poor fit for this regression, not that the idea behind it is wrong: its authors use it in a different forecasting method (section 2), which we did not test.

## Continuous RCA
Replacing the yes/no RCA cutoff with log(1 + RCA) gives the best in-sample fit of any measure (it adds 0.090 to R², against 0.032 for standard ECI), yet it makes the forecasts worse: -1.28% in Arm A and -3.81% in Arm B. This is the clearest case in the paper of in-sample fit failing to carry over.

## Stability
A measure used in reports should not jump around from one year to the next. Year-to-year rank correlations:

| Measure | Average | Lowest |
|---|---|---|
| ECI, Harvard | 0.991 | 0.980 |
| ECI, continuous | 0.991 | 0.980 |
| Diversity | 0.990 | 0.963 |
| Fitness (200) | 0.990 | 0.974 |
| Entropy | 0.988 | 0.964 |
| ECI, HS4 | 0.982 | 0.964 |
| HHI | 0.975 | 0.950 |
| ECI, HS2 | 0.957 | 0.868 |
| ECI, 18 groups | 0.943 | 0.844 |
| ECI, 17 groups | 0.924 | 0.478 |

Every product-level measure is stable. The grouped ones are less so, which section 8 takes up.

ECI+ (Albeaik et al. 2017) was planned but not tested.

## Sources
`../fitness/convergence_log.csv`; `../primary-race/master_table.csv`, `post_freeze_measures.csv`; `../../maitree/in_sample_table.csv`; `juliawang/outputs/project3/full/stability.csv`, `fitness_diagnostics.csv`.
