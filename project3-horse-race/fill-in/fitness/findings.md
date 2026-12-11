# Converged Fitness (fill-in for Aiden's to-do)

Drafted by Claude for Will, 2026-12-10. Task: `PLAN.md` section 3. Every number is from `convergence_log.csv`.

**Short answer: the country ranking converges, the Fitness values never do.** So "converged Fitness" has to mean converged ranks.

## Findings
1. **Ranks settle in 22 of 25 years** (1995-2019): no change in the ordering for 200 iterations, and no pair of neighbours projected to swap within the next 10,000.
2. **The other three years are stuck on one pair at the very bottom.** Algeria/Gabon in 1997 (ranks 99-100 of 104) and Chad/Angola in 2011 and 2019 (ranks 136-137). The ordering last changed at iteration 824, 2,447 and 4,167, then held to the 20,000 cap. They are still marked `rank_converged = False`, because the rule was set before the run.
3. **Values converge in 0 of 25 years.** In every year, 1 to 9 countries have a Fitness still shrinking toward zero. This is a known property of the algorithm (Pugliese, Zaccaria and Pietronero, arXiv:1410.0249): when the matrix has an "inward belly", some Fitness values go to zero while the ranking stays fixed. Julia's run failed its test because it asked for converged values.
4. **Julia's 200-iteration Fitness already had the right ranking.** Its Spearman correlation with the converged ranking is above 0.99999 in every year.
5. **Fitness ranks countries much like diversity does:** Spearman 0.964 to 0.977 with diversity, 0.811 to 0.914 with HS4 ECI.

## Which column to use
- `fitness_rank_z`: normal scores of the converged ranks. **Use this one in regressions.**
- `log_fitness_conv`: log10 Fitness at the stopping iteration, included because PLAN asks for it. For the shrinking countries the value depends on when the loop stopped, so do not pool it across years.

## What this does not show
That Fitness is a bad measure. It shows that log Fitness is not a well-defined regressor on these yearly networks. Variants built to converge were not tested.

## Run
`python3 project3-horse-race/fill-in/fitness/fitness_converged.py` (about 4 minutes). Needs the 452 MB Atlas trade file, which is gitignored; see `juliawang/data/README.md`. The script checks its MD5, and checks that its networks match Julia's country by country.
