# Data request: Spring 2026 RID outputs and the notebook version members ran

Raised by nightly run `runs/2026-12-03_P-2026-12-03-1-proximity-denominator/` (Section F). This extends `2026-11-11-report-eci-provenance.md` and `2026-11-18-sensitivity-2024.md`, which ask for the 2024 cleaned CSV.

## Problem
- `compute_proximity` (#30, #60) divides by each group's total **export value**. `docs/methodology.md` §3 and `sdv_and_sids` divide by **ubiquity**. On repo data, switching changes the positive-RID count for 4–6 of the 7 report countries and the progressed/regressed word for 0–1 of them per window.
- The 7 Spring 2026 PDFs print RID verdicts for **2019 → 2024**, and the repo has no 2024 data, so we can't tell which denominator the printed counts used.
- The printed "a decrease/increase from N improving groups" number doesn't match the committed code's `[X] = 18 − [Y]` in 6 of 7 reports (only Singapore matches). So members ran a notebook that differs from `code/current/Spring2026.ipynb`.

## What's needed (from the Spring 2026 members' Drive folders)
1. For each of Canada, Germany, Poland, Singapore, UAE, United Kingdom and Vietnam: `<Country>_RID.xlsx`, `more_countries_RID3.xlsx` and, if present, `sdv_leading_countries_RID1.xlsx` / `sdv_emerging_countries_RID2.xlsx`.
2. The `.ipynb` each member actually ran (or a link to the Colab copy), so the `[X]`/`[Y]` code and the proximity call can be read.
3. The 2024 cleaned CSV (already requested in `2026-11-18-sensitivity-2024.md`).

None of these contain PII. Put them under `willbetts/nightly/external-data/` (or `data/cleaned/2024clean.csv` via the `data-update` skill for the CSV).

## Why it matters
Without these, rule 5 (numbers trace to notebook output) can't be checked for Table 3 and the RID executive-summary sentence. We also can't tell whether fixing the proximity denominator would change any published verdict.
