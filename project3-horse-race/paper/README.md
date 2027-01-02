# Project 3 paper

*Does the Eigenvector Earn Its Keep? A Horse Race of Economic Complexity Measures for Growth Forecasting.* Will Betts, Aiden Kim, Maitree Mody, Towa Uejima and Julia Wang. Fall 2026 final project.

| File | What it is |
|---|---|
| `horse_race.pdf` | The paper (11 pages) |
| `horse_race.tex` | Source |
| `make_figures.py` | Builds `figures/gain_by_origin.*` from `../fill-in/primary-race/per_origin.csv` |
| `figures/spec_curve.png` | Copy of `../will/spec_curve.png` |

Headline: "No forecast value", under the decision rule in `../SPEC.md` section 7 (chosen by Will, 2026-12-12). Every number comes from a CSV named in the paper's Reproducibility section. The text was assembled by Claude from the section drafts in `../fill-in/sections/` and the packets in `../will/` and `../maitree/`.

Rebuild from the repo root:
```
python3 project3-horse-race/paper/make_figures.py
cd project3-horse-race/paper && tectonic horse_race.tex
```
