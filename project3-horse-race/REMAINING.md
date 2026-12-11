# Project 3: what is left before the paper

As of 2026-12-10. The project is **not finished**: two of five packets (Will, Maitree) were delivered. No trace of the other three was found on any branch or PR. Stand-ins are now in [`fill-in/`](fill-in/README.md), so what remains is mostly review and decisions.

## Status by person

| Who | Assigned (PLAN section 3) | Delivered | Stand-in | Still needed from them |
|---|---|---|---|---|
| Will | Specification curve | Yes, PR #28 | - | Decisions 1-3 below |
| Maitree | In-sample race | Yes, PR #32 | - | Granularity text (paper section 8) |
| Julia | Primary out-of-time race | No. Earlier Project 3 work is in `juliawang/` | `fill-in/primary-race/` | Review the script and verdict; sign off on SPEC |
| Aiden | Converged Fitness | No. Not listed as a collaborator on the GitHub repo, so may have had no way to push | `fill-in/fitness/` | Review, or replace with own version |
| Towa | Prior horse races table, section 2 draft | No commits or PRs in the repo | `fill-in/previous-horse-races/` | Check two sources (step 4) |

## Decisions needed before writing
1. **Headline.** SPEC section 7 gives "No forecast value", but a second clause could point to "depends on the resource control". See `fill-in/primary-race/findings.md`. *Suggested: "No forecast value", with the resource control second.* (Will + Julia)
2. **SPEC sign-off.** Julia's sign-off box in the SPEC change log is still empty. Tick it, or say in the paper that the spec was frozen by one author. (Julia)
3. **How to present the post-freeze checks.** The within-year standardization check overturns Harvard's ECI as a winner, so it has to be in the paper, labelled as added after the freeze. *Suggested: main text, next to the main table.* (Will + Julia)
4. **Authorship and credit** for sections built on stand-ins. (everyone)

## Steps left
- [ ] 1. Ask Julia, Aiden and Towa whether they have unpushed work. If so, it replaces the stand-in.
- [ ] 2. Give Aiden access to the GitHub repo.
- [ ] 3. Julia reviews `fill-in/primary-race/`. Aiden reviews `fill-in/fitness/`.
- [ ] 4. Towa gets the full text of Tacchella et al. (2018) and checks the Atlas 2013 edition, Table 3.1.1.
- [ ] 5. Will and Julia settle decisions 1-3.
- [ ] 6. Write the paper, using the map below.

## Paper section map

| Section | Lead | Material ready? | Source |
|---|---|---|---|
| 1 Introduction | Will | Needs writing | `willbetts/ECI_growth_prediction.md` |
| 2 Literature | Towa | Draft | `fill-in/previous-horse-races/` |
| 3 Data, measures, validation | Julia | Results ready, needs writing | `juliawang/outputs/project3/` |
| 4 In-sample race | Maitree | Ready | `maitree/findings.md` |
| 5 Out-of-time race | Julia | Results ready, needs review | `fill-in/primary-race/` |
| 6 Specification curve | Will | Ready | `will/findings.md` |
| 7 Alternative measures | Aiden | Results ready, needs review | `fill-in/fitness/`, Julia's `stability.csv` |
| 8 Granularity, 18-group index | Maitree | Results ready, needs writing | Julia's `granularity_comparison.png`, `maitree/` finding 3, nightly Q04 |
| 9 Implications for the lab | Will | Needs writing | `docs/2026-fall-semester-summary.md` |
| 10 Limitations | Julia | Needs writing | "What this does not show" in each packet |
