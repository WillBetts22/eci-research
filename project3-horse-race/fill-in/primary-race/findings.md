# Primary out-of-time horse race (fill-in for Julia's to-do)

Drafted by Claude for Will, 2026-12-10, on the frozen `SPEC.md` with no changes. Paper section 5. Numbers are from the CSVs in this folder; `output.txt` is the full printout.

## Verdict under SPEC section 7: "No forecast value"
`eci_hs4` does not significantly beat the income-plus-rents baseline in Arm A.

| Test (SPEC section 7) | Result | Pass? |
|---|---|---|
| Arm A: Holm-adjusted Clark-West p < 0.05 vs baseline | 0.432 (unadjusted 0.052) | No |
| Arm A: gain over diversity has a 95% CI above zero | 0.010 [-0.270, 0.313] | No |
| Arm B: pooled gain still positive | -1.18% | No |

**One wording question for Julia and Will.** Section 7 also says that if the arms "disagree", the headline is that the result depends on the resource control. The point estimates do change sign (+1.60% in A, -1.18% in B), but neither arm is significant, so the *conclusions* agree. I suggest "No forecast value" as the headline, with the resource control as the second finding.

## Main table (1,300 forecasts, 140 countries, origins 2005-2014)
Gain = percent reduction in mean squared forecast error vs the baseline. Won = origins with a positive gain, out of 10.

| Measure | A gain | A won | A p | A p (Holm) | B gain | B won | B p (Holm) |
|---|---|---|---|---|---|---|---|
| eci_harvard (see finding 2) | +5.57 | 8 | 0.002 | **0.024** | +3.29 | 8 | 0.078 |
| entropy | +2.84 | 8 | 0.019 | 0.209 | -2.77 | 3 | 1.000 |
| eci_hs4_matched17 | +2.28 | 8 | 0.037 | 0.375 | -0.14 | 5 | 1.000 |
| **eci_hs4** | **+1.60** | 7 | 0.052 | 0.432 | **-1.18** | 4 | 1.000 |
| eci_groups18_goods | +1.47 | 8 | 0.048 | 0.432 | -0.19 | 5 | 1.000 |
| **diversity** | **+1.41** | 7 | 0.055 | 0.432 | **-0.77** | 4 | 1.000 |
| eci_groups17_goods | +1.33 | 8 | 0.067 | 0.432 | -0.69 | 3 | 1.000 |
| hhi | +0.63 | 8 | 0.146 | 0.584 | -2.23 | 5 | 1.000 |
| eci_hs2 | +0.25 | 7 | 0.166 | 0.584 | -1.82 | 4 | 1.000 |
| log_fitness200 | -0.75 | 3 | 0.835 | 1.000 | -1.06 | 1 | 1.000 |
| log_fitness500 | -0.95 | 1 | 0.862 | 1.000 | -1.26 | 1 | 1.000 |
| eci_continuous | -1.28 | 4 | 0.052 | 0.432 | -3.81 | 3 | 1.000 |
| eci_hs4 + diversity (not in Holm family) | +1.89 | 7 | 0.040 | - | -1.10 | 4 | - |

## Findings
1. **ECI and plain diversity cannot be told apart.** In Arm A the error difference is 0.010 with a 95% CI of [-0.270, 0.313]; in Arm B it is -0.021 [-0.303, 0.287].
2. **Harvard's published ECI looks like the winner, but its gain is a time-drift artifact. Do not headline it.** It is the only measure to survive Holm in Arm A, and only just: the adjusted p ranges from 0.018 to 0.053 depending on the seed and test form (`../review/`). More important, Harvard's average score in our sample falls from 0.225 (1995) to -0.019 (2014), so adding it shifts *every* country's forecast in an origin together. Compare countries only within each origin and the gain goes from +5.57% to **-2.07%**. Standardize scores within each year and it is **-5.03%**. This also explains why Will's November reconciliation had it at -4.8%: that run standardized within year. (`scale_check.csv`, post-freeze.)
3. **HS4 ECI does not have this problem.** Its gain is +1.75% when standardized within year, close to the +1.60% above, but still negative in Arm B (-1.04%). Compared only within each origin it is positive in both arms (+3.77% and +1.67%), but the 95% intervals include zero and the gains vanish without the five most influential countries. (`../review/within_origin.csv`, post-freeze.)
4. **Log diversity, which Maitree suggested testing, has the same drift issue.** It gains +5.51% in Arm A and wins all 10 origins, but -0.97% once standardized within year. Its within-origin gain stays positive (+4.90%), so the two checks disagree and it should not be called a winner either. (Post-freeze.)
5. **The ECI gain hangs on a few countries.** Dropping Equatorial Guinea alone takes Arm A from +1.60% to -0.33%. Dropping the five most influential countries (GNQ, SDN, CHN, LBR, JPN) gives -1.06%. (`sensitivity.csv`)
6. **ECI loses in the commodity years.** In Arm A it loses the 2010, 2011 and 2012 origins; in Arm B it loses every origin from 2009 on. (`per_origin.csv`)
7. **Fitness does not help,** including on converged ranks: +0.69% in A (p = 0.117), -2.32% in B. (`post_freeze_measures.csv`)

## What this does not show
- "No forecast value" means no *reliable* gain was detected, not that the gain is zero. The unadjusted p of 0.052 is borderline.
- The ten 10-year windows overlap heavily, so there is really about two decades of independent evidence. The bootstrap resamples countries, not time, so shocks common to all countries are not reflected in the p-values.
- The bootstrap holds the fitted models fixed, so it leaves out estimation uncertainty.
- It says nothing about causation, or about in-sample fit (Maitree's section, where ECI is significant).

## Checks
- Arm A and B gains for ECI, diversity and ECI + diversity match `will/spec_curve.csv` (asserted in the script).
- The literal SPEC section 2 sample (no resource-share requirement) gives the same 1,300 observations.
- Every ECI variant correlates positively with diversity in all 25 years, so no signs were flipped.
- Clark-West p-values use a recentred country bootstrap (2,000 draws, seed 20261118). `cw_p_percentile` is the alternative percentile version: for `eci_hs4` in Arm A it is 0.036 instead of 0.052. The verdict is the same either way, because even 0.036 fails Holm and the other two tests fail regardless.

## Run
`python3 project3-horse-race/fill-in/primary-race/primary_race.py`. Uses committed files only.
