# 5. Out-of-time horse race

## Design
We ask what a forecaster would have gained from each measure using only information available at the time. For each start year from 2005 to 2014, models are fitted on ten-year growth windows that had already finished, then used to forecast growth over the next ten years. The first forecast trains on 97 observations and the last on 1,014.

Each measure is added, one at a time, to a baseline. **Arm A**, the primary test, uses log income and natural resource rents. **Arm B** adds the share of exports that are ores, fuels, and precious stones and metals. All controls are measured at the start year. The Atlas control, the *increase* in resource exports during the decade, is excluded because a forecaster could not have known it.

The gain is the percent reduction in mean squared forecast error relative to the baseline. Significance uses the Clark-West test, which suits a model that nests its baseline, with p-values from resampling countries. Because twelve measures are tested, p-values are Holm-adjusted. The sample, tests and decision rule were written down on 18 November 2026, before these tests were run.

## Results

| Measure | Arm A gain | Origins won | Holm p | Arm B gain | Origins won | Holm p |
|---|---|---|---|---|---|---|
| ECI, Harvard | +5.57 | 8 | 0.024 | +3.29 | 8 | 0.078 |
| Entropy | +2.84 | 8 | 0.209 | -2.77 | 3 | 1.000 |
| ECI, HS4 matched | +2.28 | 8 | 0.375 | -0.14 | 5 | 1.000 |
| **ECI, HS4** | **+1.60** | 7 | 0.432 | **-1.18** | 4 | 1.000 |
| ECI, 18 groups | +1.47 | 8 | 0.432 | -0.19 | 5 | 1.000 |
| **Diversity** | **+1.41** | 7 | 0.432 | **-0.77** | 4 | 1.000 |
| ECI, 17 groups | +1.33 | 8 | 0.432 | -0.69 | 3 | 1.000 |
| HHI | +0.63 | 8 | 0.584 | -2.23 | 5 | 1.000 |
| ECI, HS2 | +0.25 | 7 | 0.584 | -1.82 | 4 | 1.000 |
| Fitness (200) | -0.75 | 3 | 1.000 | -1.06 | 1 | 1.000 |
| Fitness (500) | -0.95 | 1 | 1.000 | -1.26 | 1 | 1.000 |
| ECI, continuous | -1.28 | 4 | 0.432 | -3.81 | 3 | 1.000 |

*1,300 forecasts, 140 countries, ten origins.*

**ECI does not reliably improve the forecasts.** In Arm A it lowers squared error by 1.60%, which is not significant after adjustment (p = 0.43; 0.052 before). In Arm B the gain becomes a loss of 1.18%. Under the rule fixed in advance, the verdict is "no forecast value".

**ECI and diversity cannot be told apart.** The difference in mean squared error is 0.010 in Arm A, with a 95% interval of [-0.270, 0.313].

**The apparent winner is not one.** Harvard's published ECI shows the largest gain, +5.57%. But its average in our sample drifts down, from 0.225 in 1995 to -0.019 in 2014, so adding it moves every country's forecast together. To see whether it separates countries from each other, we removed each origin's average error. The gain becomes a loss of 2.07%. Its significance is also borderline: the adjusted p moves between 0.018 and 0.053 depending on the random seed and the form of the test.

**The same check is kinder to our HS4 ECI, but not conclusive.** Within origins it gains 3.77% in Arm A and 1.67% in Arm B, winning 10 and 8 of the 10 origins. Both 95% intervals for the error reduction still include zero, and leaving out the five most influential countries turns the gains into losses (-0.97% and -2.58%). ECI may carry some information about which countries outgrow others, but this sample cannot establish it.

**The result rests on few countries and some decades.** Without Equatorial Guinea alone, the Arm A gain of 1.60% becomes -0.33%. ECI loses in the 2010, 2011 and 2012 origins in Arm A, and in every origin from 2009 on in Arm B.

The drift and within-origin checks were added after the specification was frozen. They do not enter the verdict.

## Sources
`../primary-race/master_table.csv`, `eci_vs_diversity.csv`, `per_origin.csv`, `scale_check.csv`, `sensitivity.csv`, `sample_mean_by_year.csv`; `../review/recheck_primary_race.csv`, `within_origin.csv`; `../../SPEC.md`.
