# Will: specification curve (SPEC section 8, paper section 6)

Packet for the Project 3 to-do "Build the specification curve" (PLAN section 3). Built 2026-12-02, after the Thu 11/19 freeze date, on the frozen `SPEC.md` with no changes to it.

## Files
| File | What it is |
|---|---|
| `spec_curve.py` | Builds every spec and the figure |
| `spec_curve.csv` | One row per spec (96): pooled MSE gain vs baseline for `eci_hs4`, `diversity` and `eci_hs4 + diversity`, the ECI-minus-diversity gap, N_test, and the `arm` flag (A, B) |
| `spec_curve_per_origin.csv` | The same gains per forecast origin, with N_train and N_test |
| `spec_curve.png` | The curve, sorted by ECI gain, with diversity in grey, Arms A and B circled, and the spec choices underneath |
| `spec_curve_output.txt` | Printed output of the run (the source of every number below) |

Reproduce from the repo root: `python3 project3-horse-race/will/spec_curve.py` (takes about 10 seconds).

## Design (SPEC sections 2, 5 and 8)
- 4 resource controls (none / rents / share / both) x 2 outcome units (PPP / const 2015 US$; log initial income uses the same units) x 3 origin sets (2005-2014 / Julia's 2005, 2008, 2014 / 2005-2014 without 2009-2012) x 2 samples (all / resource share < 25% at the start year) x 2 horizons (5 / 10 years) = 96 specs.
- Scores come from Julia's `all_measures.csv`. Outcomes and rents come from Maitree's `country_year.csv`, and resource share from `score_panel.csv`, merged on ISO3. Complete cases are taken across all 12 SPEC section-4 measures **plus resource share**, so the four control choices are scored on the same countries.
- The training set for origin T is every window with start + h <= T (expanding). Regressors are standardized on training data only, with centered training-period dummies, and fitted by OLS. The Atlas decade-change control is not used.
- Pooled gain = `100 x (1 - SSE_model / SSE_baseline)`, summed over the scored origins. "ECI minus diversity" = `100 x (SSE_diversity - SSE_eci) / SSE_baseline`, in percentage points of baseline MSE.
- Sign check: `eci_hs4` correlates positively with diversity in every year (minimum 0.71), so no flips were needed.
- **Validation:** with rents, PPP, all countries, h = 10 and Julia's 3 origins, the per-origin gains match `willbetts/forecast-reconciliation/outputs/julia_plus_resource_share.csv` to one decimal. For ECI-HS4 these are 3.5 / 4.2 / 4.8 without resource share and 3.0 / 1.8 / -1.6 with it, on the same N_test (118 / 129 / 135).

## Findings
1. **The two pre-specified arms disagree in sign.** Arm A (rents, PPP, 2005-2014, all, 10 yr; N_test = 1,300) gives ECI-HS4 **+1.60%**, diversity +1.41% and ECI + diversity +1.89%, so ECI is ahead of diversity by 0.19 pp. Arm B (adding resource share) gives ECI **-1.18%**, diversity -0.77% and ECI + diversity -1.10%. ECI wins 7 of the 10 Arm A origins, losing 2010-2012, but only 4 of 10 in Arm B, where it loses 2009-2014. Under SPEC section 7, if Julia's Clark-West results agree, the headline is **"the result depends on the resource control"**, and the specification curve carries the paper.
2. **Across all 96 specs, ECI-HS4 improves on the baseline in 42 (44%), diversity in 31 (32%).** The median ECI gain is -0.63%, and the range runs from -4.7% to +11.0%. No single robust answer comes out of this.
3. **ECI vs diversity is a coin flip.** ECI-HS4 alone beats diversity alone in 49 of 96 specs (51%), and ECI + diversity beats diversity alone in 50 of 96 (52%). The median gap is +0.10 pp.
4. **What drives the sign, from largest to smallest effect:**
   - Resource export share. With no resource control, ECI improves on the baseline in 14 of 24 specs (median +2.87%). With share only, it does so in 6 of 24 (median -0.96%). This is the same mechanism as in the reconciliation.
   - Sample. When commodity exporters are dropped, ECI improves on the baseline in only 7 of 48 specs (median -2.01%), against a median of +1.41% for all countries. Much of ECI's forecast value comes from separating commodity exporters from everyone else.
   - Horizon. ECI beats diversity in 37 of 48 five-year specs but only 12 of 48 ten-year specs.
   - Units and origins matter less. PPP helps ECI (median +0.26% vs -0.97% in constant US$), and leaving out 2009-2012 helps ECI a little.
5. **For the lab's reports:** at the 10-year horizon the lab cares about, plain diversity forecasts as well as ECI in 36 of 48 specs. Section 9 of the paper should not claim that raising ECI raises forecast growth beyond what diversification does.

## What this does not show
These are point estimates of MSE gain with no significance tests. The Clark-West p-values, Holm correction and bootstrap CIs vs diversity come from Julia's master table (SPEC section 6), and section 5 of the paper uses only those numbers. The 96 specs are not independent draws: they share countries and overlapping windows, so a "44% of specs" figure describes the spread of the results and is not a probability.
