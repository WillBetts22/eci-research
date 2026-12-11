# 8. Granularity and the lab's 18-group index

The lab's reports compute ECI on 18 broad industry groups rather than about 1,240 HS4 products. What does that cost?

| | HS4 | 18 groups | 17 groups (no overlap) | HS4, same coverage as the 17 |
|---|---|---|---|---|
| Added to R², in-sample growth | 0.032 | 0.015 | 0.017 | 0.039 |
| Forecast gain, Arm A | +1.60% | +1.47% | +1.33% | +2.28% |
| Forecast gain, Arm B | -1.18% | -0.19% | -0.69% | -0.14% |
| Lowest year-to-year rank correlation | 0.964 | 0.844 | 0.478 | 0.966 |
| Average rank correlation with HS4 ECI | - | 0.71 | 0.65 | 0.995 |

**Grouping loses information about countries today.** In the lab's Comtrade data for 2019, HS4 ECI explains 58% of the variation in log income, HS2 33%, and the 18 groups 15% to 17%. In 2021 the figures are 56%, 31% and 20% to 24%. Finer is not always better: at six digits the 2019 figure collapses to 0.2%, because a handful of countries with unusual exports dominate the index. In 2021 it was 28%.

**It also halves the in-sample link with growth** (0.015 against 0.032). The cause is the grouping, not the products left out: an HS4 index limited to the same products as the 17 groups does as well as the full one (0.039).

**It does not clearly hurt forecasts.** This differs from what our plan expected. The 18-group index gains +1.47% in Arm A, almost the same as HS4, and loses less in Arm B. No difference in forecast error between HS4 and either grouped index is distinguishable from zero. Since neither forecasts reliably, this is no defence of the groups.

**It makes individual rankings unreliable.** With only 18 categories, each one carries a lot of weight. When the categories are resampled, the 90% range for a typical country's 2019 rank covers 68% of the list, against 20% when HS4 products are resampled. Germany ranks 2nd under the groups, with a 90% range of 1.5 to 55; under HS4 it ranks 6th, with a range of 4 to 7. Dropping the overlapping group does not help: the 17-group index has the least stable ranking of all, with a year-to-year correlation of just 0.48 between 1995 and 1996.

**For the lab, the case for HS4 is reliability, not forecasting.** A report tells a reader where one country stands and how it has changed, and the grouped index cannot support that.

Figure: `juliawang/outputs/project3/full/granularity_comparison.png`. It shows the single 1998-2008 design, not the ten-origin race in the table.

The grouped indexes in the table cover goods only. The income comparison uses the lab's own data and a slightly different country sample.

## Sources
`../../maitree/in_sample_table.csv`; `../primary-race/master_table.csv`; `../review/granularity_forecast_test.csv`; `juliawang/outputs/project3/full/stability.csv`, `all_measures.csv`; `willbetts/nightly/runs/2026-11-12_Q04-granularity-ladder/results.json`, `2026-11-12_Q09-rank-fragility/results.json`.
