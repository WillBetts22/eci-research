# Data request: 2023 Comtrade pull looks partial for 8 reporters

**Found by:** nightly run `runs/2026-12-20_P-2026-12-20-1-entry-persistence/` (Section G), while checking why UK "Services and Utilities" RCA fell from 1.079 (2022) to 0.003 (2023).

**What we see (raw `data/raw/2023_mega.csv` vs `2022_mega.csv`, total HS6 exports, US$bn):** of the 100 reporters with more than US$5bn in 2022, the median reporter's 2023/2022 ratio is 1.102. These 8 fall below 0.7×:

| M49 | ISO3 | 2022 | 2023 | ratio |
|---|---|---|---|---|
| 792 | TUR | 254.17 | 20.62 | 0.08 |
| 414 | KWT | 325.84 | 83.98 | 0.26 |
| 764 | THA | 283.82 | 106.49 | 0.38 |
| 826 | GBR | 532.34 | 205.33 | 0.39 |
| 724 | ESP | 424.29 | 182.63 | 0.43 |
| 48 | BHR | 22.25 | 12.41 | 0.56 |
| 642 | ROU | 96.83 | 61.41 | 0.63 |
| 780 | TTO | 11.53 | 7.82 | 0.68 |

In the cleaned file, the UK row falls from US$641.5bn to US$220.6bn, and its Services and Utilities from US$22.04bn to US$0.02bn. None of these countries had a real export collapse of that size in 2023, so the pull is most likely incomplete for them (a row/page cap, a partial-period or provisional release, or a timeout). This is a different problem from D1, where the 2023 totals are inflated.

**What we need:**
- **Dataset:** UN Comtrade+ goods trade, annual, HS (as reported), flow = Export (X), partner = World (0), all HS6 commodities.
- **Source:** https://comtradeplus.un.org/ (API `get/C/A/HS`), using the lab's existing `COMTRADE_API_KEY` workflow (`docs/onboarding/07-annual-data-update.md`).
- **Reporters:** 792, 414, 764, 826, 724, 48, 642, 780 (and ideally re-run the 2022/2023 ratio screen on every reporter after the re-pull).
- **Year:** 2023. Also please note the Comtrade "last released" date for each reporter.
- **Check:** the sum of HS6 rows should be close to the reporter's TOTAL-commodity export value for 2023.

**Why it matters:** any 2023 ECI, RCA, entry/exit or report value for these countries is unreliable. That includes the UK (a Spring 2026 report country) and Thailand (it has a past lab report). It also affects every other country's RCA through the world totals.
