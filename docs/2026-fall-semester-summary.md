# Fall 2026 semester summary

Prepared 2026-12-10 by Claude for Will Betts, from the repo, its pull requests, and each member's write-ups. It covers October 17 to December 10, 2026. Work that never reached the repo is not included.

## The short version

The lab's reports tell countries to raise their Economic Complexity Index (ECI). This semester we tested whether that advice holds up.

1. **ECI goes with growth in hindsight.** Over five decades, one standard deviation more ECI goes with about 1.25 points more growth per year. We replicated Harvard's published result.
2. **It does not reliably forecast growth.** On forecasts using only information available at the time, ECI does not significantly beat income plus resource rents, and it ties with simply counting a country's exports. *(Draft result, waiting for Julia's review.)*
3. **There is little evidence that raising ECI causes growth.** Comparing each country with itself over time halves the effect, and it is no longer clearly significant.
4. **The lab's 18-group ECI is a weak version of the index.** It explains about 16% of income differences between countries, against 58% for the product-level (HS4) version.
5. **The report notebook has bugs that change what reports say.** The most serious flips the sign of ECI in some years, so the budget optimizer can recommend the *least* complex industries.

**Project 3, the one with assigned parts, is not finished.** Two of five parts were delivered by the people assigned. Stand-ins now cover the rest, and the paper still has to be written: see [`project3-horse-race/REMAINING.md`](../project3-horse-race/REMAINING.md).

## Who did what

| Member | Work in the repo |
|---|---|
| Will Betts | Set up the repo and agent workflow; research agenda and four-project plan; Project 1 follow-up; reconciliation of the conflicting forecast results; Project 3 spec and specification curve; runs and reviews the nightly research |
| Maitree Mody | ECI vs income study; Projects 1 and 2; Project 3 in-sample race |
| Julia Wang | Diversification vs ECI study; Project 3 measures, validation against Harvard, and first forecast comparison |
| Towa, Aiden | Assigned Project 3 parts; nothing in the repo yet |

## Timeline

| Date | Milestone |
|---|---|
| Oct 17 | Repo created from the lab's Drive folder |
| Oct 20-23 | First explorations (Will, Julia, Maitree); research agenda and four-project plan |
| Nov 11-12 | Nightly research starts; all 16 queued questions answered, with a working paper |
| Nov 13 | Projects 1 and 2 merged (Maitree); Project 1 follow-up (Will); first Project 3 results (Julia) |
| Nov 18 | Project 3 spec frozen, parts assigned, due Nov 19 |
| Nov 24 | Maitree's Project 3 part written (merged Dec 6) |
| Dec 2 | Will's Project 3 part merged |
| Dec 10 | Stand-ins drafted for the three missing parts |

## The four projects

| # | Question | Status | Answer |
|---|---|---|---|
| 1 | Does ECI predict 10-year growth? | Done | Yes, in hindsight |
| 2 | Did Harvard's forecasts come true? | Done | Partly; small edge over simple rules |
| 3 | Does ECI beat simpler measures? | **Not finished** | Draft: no reliable forecast gain, and level with diversity |
| 4 | Does raising ECI cause growth? | Not started as a project | Early evidence is weak |

### Project 1: does ECI predict growth? (Maitree, Will)
- Over 1974-2024 (652 country-decades), one standard deviation more ECI goes with 1.25 points per year faster growth, controlling for income and resources. The coefficient is positive in all five decades.
- With the Atlas's own resource control, the coefficient is 1.92 (published: 1.9) and the R² gain is +0.191 (published: +0.181).
- The weak decade, 2004-2014, was mostly the commodity boom.
- The effect is not larger for poorer countries, contrary to the Atlas.
- With country fixed effects, the coefficient halves to 0.61 (p = 0.09).

Sources: `maitreemody/eci_growth/SUMMARY.md`, `willbetts/project1/README.md`

### Project 2: did the forecasts come true? (Maitree)
- Harvard's June 2019 forecasts correlate 0.49 with actual 2017-2024 growth across 132 countries.
- They had the smallest average error, but only 2 of 15 paired tests against simple rules are significant. "Repeat last decade" ranks countries at least as well.
- Harvard does not say whether the forecasts are for total or per-person GDP. Read as per person, they are the least accurate of all those tested.
- In a 1984-2014 "time machine" test, ECI improved forecasts in 3 of 4 decades, but mostly not significantly (main p = 0.065). About 90% of the gain came from 8 country-decades.

Source: `maitreemody/eci_growth/SUMMARY.md`

### Project 3: horse race of measures (everyone)

| Part | Who | Status | Main result |
|---|---|---|---|
| Measures and validation | Julia | Done Nov 13 | Our HS4 ECI matches Harvard's (rank correlation 0.968 to 0.982) |
| In-sample race | Maitree | Done | HS4 ECI adds 0.032 to R² (p = 0.006). It beats raw diversity but only ties with log diversity |
| Specification curve | Will | Done | ECI improves forecasts in 42 of 96 reasonable setups and beats diversity in 49 of 96 |
| Primary forecast race | Julia | **Stand-in drafted** | "No forecast value" under the rule fixed in advance: gain +1.60%, adjusted p = 0.43. With the resource export share added: -1.18% |
| Converged Fitness | Aiden | **Stand-in drafted** | Country rankings converge, Fitness values never do. Fitness does not improve forecasts |
| Prior literature | Towa | **Stand-in drafted** | None of the papers we could read reports out-of-sample growth errors for ECI against diversity |

**A trap to avoid:** Harvard's published ECI looks like the winner of the forecast race (+5.6%). That gain comes from its average drifting over time, not from telling countries apart. With the drift removed it turns negative (-2.1%).

### Project 4: causation
Not assigned. Two early results bear on it: the fixed-effects estimate above, and a nightly run in which the ECI coefficient fell 41% once human capital was controlled for.

## Early explorations (October)
- **Maitree:** product-level ECI has a 0.77 to 0.81 rank correlation with income per person. The lab's grouped ECI manages only about 0.36 to 0.51.
- **Julia:** diversified countries do not always have higher ECI. Diversification explains only about 16% of grouped ECI.

## Nightly research
An automated agent answers one question a night, and Will reviews each as a pull request. There are 36 runs on `main` and 8 more in open PRs. Project 1 later showed that the working paper's claim that the ECI effect is "fading" came from one control variable, so that claim should be dropped.

### Bugs in the report notebook

| Bug | Effect |
|---|---|
| **ECI sign flips** in 2021-2023 | Reversed ECI changes in reports. Fixing it changes 24 of 35 ECI words across the seven Spring 2026 countries (2019 to 2022) |
| **The optimizer inherits the flip** (2022 is hardcoded) | Following the 5% budget advice *lowers* true ECI for 6 of 7 countries; with the sign and spending bugs fixed, 1 of 7 |
| **The optimizer overspends** | At the 5% level it adds a median 3.3 times the stated budget |
| **"Services and Utilities" is not services** | It is code 999999, unspecified goods |
| **"High-complexity Products" double counts** | Inflates the 2019 world total by 37% |
| **2023 exports are inflated** | 64 of 154 reporters are more than 1.5 times their Growth Lab totals. Needs a new data pull |
| **GDP growth window starts at the 2020 COVID low** (open PR #38) | Overstates growth; changes 10 of 56 printed words |

We could not confirm how far this affected the published Spring 2026 PDFs: they cite 2024 data that is not in the repo.

### What the runs recommend for future reports
1. Fix the sign of ECI everywhere, including inside the optimizer and the sensitivity section.
2. Move to HS4 ECI. If the lab keeps the 18 groups, the best-tested change is to cap RCA at 2 and drop the rule that excludes countries with a zero in any group (open PRs #31, #33, #34).
3. Print ECI changes in standard deviations, not percent. Percent changes blow up when the starting value is near zero.
4. Re-pull the 2023 trade data.
5. Present ECI as a description of what a country exports, not as a growth target.

None of these has been applied to `code/current/` yet.

## Still open
- Finish Project 3 and write the paper: [`REMAINING.md`](../project3-horse-race/REMAINING.md)
- Review 8 open nightly PRs: #30, #31, #33 to #38
- Apply the notebook fixes
- Drop the "fading" claim from `willbetts/nightly/paper/`
- Fall 2026 country reports: there is no `reports/2026-fall/` folder in the repo
- Project 4
