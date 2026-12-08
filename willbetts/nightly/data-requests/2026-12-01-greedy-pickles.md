# Data request: Spring 2026 greedy output pickles (2026-12-01)

**Requested by:** nightly run P-2026-12-01-1 (`runs/2026-12-01_P-2026-12-01-1-greedy-sign/`)

**What:** for each Spring 2026 country (Canada, Germany, Poland, Singapore, UAE, United Kingdom, Vietnam), the greedy output pickles the notebook writes in cells #67–#71:
`<Country>_<year>_percentage<5|10|15|20>_part[30, 60, 90, 120].p` (in each member's `New_result_update/` folder on Drive), plus the `year` and `country` string they actually ran with.

**Contents:** each one is a tuple `(allocation dict, improvement_percentage, eci_increment, total_export, improvement_index)`, i.e. numbers only. No PII. Each is a few KB. Put them in `willbetts/nightly/external-data/raw/greedy_pickles_2026spring/`.

**Why:** tonight found that on the repo's 2022 data (the year cells #67–#71 hardcode), the greedy's objective is the *negative* of oriented ECI, and its first step lowers true ECI for 7 of 7 report countries. The pickles show whether the printed pie charts and ECI-increment charts came from a flipped run (their `eci_increment` path and first `improvement_index` can be checked against tonight's NB and OC first steps). They would also show whether members ran the greedy with `'Viet Nam'` / `'United Arab Emirates'` / `'United Kingdom'`, since the notebook names crash.

**If unavailable:** a note of which members ran the greedy, with which year, is still useful.
