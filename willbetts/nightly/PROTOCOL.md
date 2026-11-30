# Nightly ECI Research Protocol

This is the procedure the nightly cloud agent follows. Edit it on `main` to change how the agent behaves. The agent reads the version on `main` each night.

**Goal:** answer **one** small, well-scoped question each night about how to improve the lab's ECI. Split the night's work into **N pull requests, where N is drawn at random from 2–5 at the start of the run** (see §1b). Each PR is one self-contained part with its own executed notebook, for Will to review in the morning.

> This section overrides any wording in the scheduled routine's prompt that says to open a single pull request.

Background, which the agent must read every night:
- `willbetts/research-agenda.md`: the full map of questions
- `willbetts/ECI_growth_prediction.md`: the growth-prediction projects
- `docs/methodology.md`: the lab's ECI exactly as implemented
- `docs/KNOWN-ISSUES.md`: data and notebook bugs (D1–D6, N1–N9)
- `maitreemody/outputs/findings.md` and `juliawang/outputs/findings.md`: teammates' results. Build on them; don't redo them.
- Every past run in `willbetts/nightly/runs/` on `main` (read each notebook's summary cell)

---

## 1. Pick tonight's question

1. Run `git fetch origin '+refs/heads/claude/nightly-*:refs/remotes/origin/claude/nightly-*'`. Then list the run folders on `main` and on every open `claude/nightly-*` branch. A question is **taken** if any run folder names its ID.
2. Take the **highest untaken question in `QUEUE.md`** (the order is the priority).
3. If the top question is blocked by missing data (it is marked `needs-data`, or you find it is), skip it and say so in the PR.
4. If the queue is exhausted, pick the most valuable idea from `proposals/` and use ID `P-<date>-<n>`.
5. Scope it so it fits in about **90 minutes of compute and work**. If it is bigger, do a first slice tonight and propose the rest.

## 1b. Draw N and split the question into N parts

1. **First thing after picking the question**, draw N with `python3 -c "import random; print(random.randint(2, 5))"` (2–5 inclusive, uniform). Don't re-draw, and don't pick N by hand. Record the command output; it goes in every PR body.
2. Split tonight's question into **N parts**. Each part is a natural, self-contained slice, for example: (1) setup, reproduction or validation; (2) the primary metric; (3) variants or robustness; (4) the report-impact or lab-facing implication; (5) a follow-up check. Each part must:
   - have its own pre-stated sub-question and metric (state them in part 1's notebook and repeat each in its own notebook),
   - produce at least one real result from a cell output (no empty or placeholder parts),
   - be readable and mergeable on its own, in any order.
3. The whole night still fits about **90 minutes**. With a larger N, make each part smaller rather than doing more work. If the question can't honestly be split into N meaningful parts, make the extra parts a robustness check or sensitivity window of an earlier part, and say so in that PR.
4. Shared code: each part's notebook must run on its own. Copy the helper cells you need into each notebook (or import `lib/`), rather than importing from another part's folder.

## 2. Branch

- Always branch each part from `origin/main` (not from another part): `claude/nightly-YYYY-MM-DD-pK-of-N` (e.g. `claude/nightly-2026-12-01-p2-of-4`), using the **current** America/New_York date (`TZ=America/New_York date +%F`). If a branch name already exists on origin, append `-2`, `-3`, and so on. Use the same date in the run folder names.
- Each part writes to its **own** run folder: `runs/YYYY-MM-DD_<QID>-pK-<slug>/`. Parts never touch each other's files, so the N PRs never conflict.
- Every night writes **only new files** under `willbetts/nightly/` so PRs never conflict with each other:
  - `runs/YYYY-MM-DD_<QID>-pK-<slug>/notebook.ipynb` (required, one per part)
  - `runs/YYYY-MM-DD_<QID>-pK-<slug>/figures/*.png` and small `*.csv` outputs (optional, under 2 MB total)
  - `proposals/YYYY-MM-DD.md`: new research avenues found tonight (optional; put it in the **last** part's PR only)
  - `data-requests/YYYY-MM-DD-<slug>.md`: data problems or external data needed (optional; in the PR of the part that found the problem)
- **Do not edit** `QUEUE.md`, `PROTOCOL.md`, or any existing file. Will owns them. Never touch anything outside `willbetts/nightly/`, any `archive/` folder, or other members' folders.
- Shared helpers: if `willbetts/nightly/lib/eci.py` exists on `main`, import it. Otherwise define helpers inside the notebook. Create or modify `lib/` only when the question is specifically about it (Q01 creates it).

## 3. Do the research

- Data in the repo: `data/raw/<year>_mega.csv` (HS6 by exporter code, 2019–2023), `data/cleaned/<year>clean.csv` (the lab's 18 groups; note the `"Precious Stones\t"` header), `data/archive/2024-fall/GDP_2023.csv` (nominal total GDP), and `maitreemody/outputs/worldbank_gdp_per_capita_2019_2023.csv` (GDP per capita, PPP and USD, with ISO3).
- Set up with `pip install -q -r requirements.txt pycountry tabulate jupyter nbconvert`.
- **No external data downloads.** If a question needs outside data (Atlas ECI, Penn World Table, BACI, WDI controls, population), do what you can without it. Then write a `data-requests/` file with the exact dataset, source URL, variables, years, and why it's needed. Will gets it.
- Always orient the ECI sign so that it correlates positively with diversity (the lab's `compute_eci` can flip; see Maitree's findings).
- Merge on ISO3 where possible, not on names (KNOWN-ISSUES D6).
- Treat 2023 as suspect (D1). Use 2019 as the primary year unless the question is about time.
- Pre-state the metric and the baseline before you try variants (research-agenda section 5). Report **every** variant you tried, not just the winner.
- Don't run the greedy optimizer (15–30 min per budget level). Propose it instead if it's needed.

## 4. Write the notebook

It must be executed in place with outputs saved: `jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1800 <path>`. Keep it under about 3 MB: no giant tables, and save figures at a modest DPI.

Required structure (markdown cells):
1. **Header**: question ID and text, date, data files and years used, run time.
2. **TL;DR** (3–5 bullets): what we learned, with the key numbers.
3. **Why this matters for the lab**: which link it tests (ECI predicts growth / is causal / the optimizer's target is sound), or which part of our implementation it improves.
4. **Method**: pre-stated metric and baseline, then the variants.
5. **Results**: code, tables, figures. Each one gets a one-line takeaway.
6. **Caveats**: sample size, short windows, nominal values, D1–D6 issues that touch this result.
7. **Helpful to know**: gotchas or facts about the data and code that future work should know.
8. **New research avenues**: concrete follow-ups, each scoped to one night. Copy them into `proposals/YYYY-MM-DD.md` too.
9. **Data issues / data needed**: anything found, linked to the `data-requests/` file.

Every number in prose must come from a cell output in the same notebook. Never estimate or invent values. If something failed, say so plainly.

## 5. Open the N PRs

- For each part: commit on its own branch with a message like `Nightly research Q03 (part 2/4): fixed-panel rank stability`, then push the branch.
- Open one PR per part **into `main`**, titled `Nightly research YYYY-MM-DD — <QID> (part K/N): <short sub-question>`. Open them in part order.
  - Try `gh pr create` first. If `gh` isn't available or authenticated, use the GitHub REST API with whatever token the environment provides. If neither works, push the branch and put the compare URL `https://github.com/WillBetts22/eci-research/compare/main...<branch>?expand=1` in your final message.
- PR body (one per part). Start every body with a **Series** line: `Part K of N (N drawn at random: <command output>). Other parts: <links or branch names>`. The first part's PR also carries the overall question and a one-line plan of all N parts.
  ```
  ## Series
  ## Question
  ## TL;DR
  ## Key numbers (table)
  ## Helpful to know
  ## New avenues proposed
  ## ⚠️ Needs your input — data issues / external data requests   (write "None" if none)
  ## Files
  ```
- Don't merge. Will reviews and merges, in any order.
- In the final message and any notification, list all N PR URLs and N itself.

## Hard rules
- No PII, and no secrets or API keys.
- Don't edit `archive/` folders or other members' work.
- One question per night, split into N = 2–5 PRs (drawn at random). Being honest about a null result beats overclaiming.
