# Data request: provenance of the GDP growth numbers in the Spring 2026 reports

Raised by nightly run `runs/2026-12-09_P-2026-12-09-1-overall-quality-r5/` (Section E). Extends `data-requests/2026-11-11-report-eci-provenance.md` (which covers the ECI numbers).

## Problem
1. **The notebook as is measures GDP growth over 2020–2023**, not `begin_year`–`end_year`: cell #9 (`find_missing_data`) takes `df.iloc[:, -4:]`, the last 4 columns of `GDP_2023.csv`. Starting at the 2020 trough inflates growth (Canada 7.05% vs 4.61% for 2019–2023; UAE 10.63% vs 5.20%).
2. **The printed Spring 2026 rates match neither definition for 6 of 7 countries.** Printed vs repo (2020–2023 as is / 2019–2023 as is / 2019–2023 CAGR): Canada 4.6 (7.05 / 4.61 / 5.31), Germany 3.0 (4.09 / 3.27 / 3.88), Poland 7.5 (8.07 / 6.55 / 7.94), Singapore 7.0 (9.82 / 6.31 / 7.37), UAE 4.9 (10.63 / 5.20 / 5.30), UK 4.5 (6.01 / 3.69 / 4.26), Vietnam 6.2 (5.59 / 5.25 / 6.52).
3. **The printed GDP words don't follow notebook #23.** Germany, the UAE and Vietnam are printed as "medium" (the notebook says "moderate"), and the UAE (4.9%) and Vietnam (6.2%) are above the notebook's 3% "high" cut.

## What's needed
- The GDP file each Spring 2026 member used (does it include 2024, as the reports' "2019 to 2024" suggests?), with its World Bank download date.
- The notebook outputs `comparable_countries_gdp.txt` and `<Country>.json` (`[GDP growth rate]`, `[GDP growth quality]`) for each Spring 2026 report.
- Whether the GDP words/thresholds were edited by hand (e.g. category-specific cut-offs).

## Why it matters
QA can't check `[GDP growth rate]`, `[GDP growth quality]` or `[Overall quality]` against notebook output (CLAUDE.md rule 5). Tonight's conclusion (R5 changes no Spring 2026 `[Overall quality]`) does not depend on this, because no printed GDP word is "low".
