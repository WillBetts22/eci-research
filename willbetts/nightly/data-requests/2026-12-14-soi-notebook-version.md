# Data request: which notebook version produced the Spring 2026 SOI section?

**Raised by:** nightly run 2026-12-14 (`runs/2026-12-14_P-2026-12-14-1-lookup-audit/`).

**What's needed:** the exact notebook (Colab copy or `.ipynb`) that the Spring 2026 members ran to fill the SOI section of their reports (§5.1–5.2, the executive summary's SOI sentence, `[SOI quartile]`, over/under-invested groups, Figure 9/10). Ideally one per member, or confirmation that they all used the same copy.

**Why:** all 7 Spring 2026 PDFs print the SOI quartile as "Q2/Q3/Q4" and list several over/under-invested groups. The committed `code/current/Spring2026.ipynb` can only write "bottom/second/third/top" (cell #86) and one group each (#82). Run top to bottom, the committed notebook also computes every SOI against the wrong country's opportunity gain, because `country_list` is reused (see the run notebook, Section C; it reproduces KNOWN-ISSUES N3). Without the version that was actually used, we can't tell whether the printed SOI fields have the same bug. This extends `data-requests/2026-11-11-report-eci-provenance.md` (data) to code.

**Also for Will (template, not data):** 4 of 7 PDFs (Canada, Germany, Singapore, UAE) print a literal "None" in the SOI over/under-invested sentence ("channeled resources toward None", "underinvesting in None"). Whatever fills that sentence needs an empty-list case.

**Where to put it:** the notebook(s) in `willbetts/nightly/external-data/raw/` (no outputs containing personal data), or a link to the Drive copy.
