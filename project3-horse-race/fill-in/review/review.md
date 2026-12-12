# Review of the two analysis stand-ins

Done by Claude for Will, 2026-12-11, in place of the reviews `REMAINING.md` assigned to Julia and Aiden. **This is not their sign-off.** Claude also wrote the stand-ins, so the recheck is independent code, not an independent person. A read by a teammate is still worth having.

## Primary race: verdict holds
`recheck_primary_race.py` rebuilds the race from the committed inputs with separate code and a different random seed.

| Check | Result |
|---|---|
| Sample | Same: 1,300 forecasts, 140 countries |
| All 26 gains (13 models, 2 arms) | Match to within 0.0001 points |
| `eci_hs4`, Arm A, Holm p | 0.432 in the stand-in; 0.457 with a new seed; 0.380 with a formula-based test. All fail |
| SPEC section 7 verdict | Unchanged: "No forecast value" |

Three things to change in how it is written up:
1. **Harvard's ECI passing Holm is fragile.** Adjusted p is 0.024 in the stand-in, 0.018 with the formula-based test, but 0.053 with the new seed. Call it borderline. It fails the drift check either way.
2. **The stand-in left out a result that favours ECI.** Comparing countries only within the same origin, HS4 ECI gains +3.77% in Arm A (10 of 10 origins) and +1.67% in Arm B (8 of 10). Neither is reliable: the 95% intervals for the error reduction are [-0.109, 0.477] and [-0.167, 0.354], and without the five most influential countries the gains become -0.97% and -2.58%. The verdict stands, but the paper should report this. (`within_origin.csv`)
3. **"ECI and diversity forecast equally well" was too strong.** The data cannot tell them apart, which is not the same as showing they are equal.

## Fitness: rankings right, convergence count was wrong
`recheck_fitness.py` rebuilds all 25 networks and runs 5,000 iterations.

- **Rankings match in all 25 years.** Some pairs of countries end in exact ties (for example Libya and Qatar in 2008); no other country changes place.
- **Error found and fixed.** In very long runs the stand-in lost numerical precision. It reported 1997 as not converged and showed late rank changes in 1997, 2011, 2012 and 2019 that were only rounding noise. Corrected: **23 of 25 years converge, not 22.**
- **2011 and 2019 are still flagged**, because the stopping rule projects that Chad and Angola will swap. They never do in 20,000 iterations, and no ranking changes after iteration 50. The flag stays, since the rule was set in advance.
- No country's rank changed, so no forecast result changed.

## Added for section 8
`granularity_forecast_test.csv` compares HS4 with the grouped indexes on forecast errors. Every 95% interval includes zero.

## Run
From the repo root: `recheck_primary_race.py` (seconds) and `recheck_fitness.py` (about 2 minutes; needs the gitignored trade file).
