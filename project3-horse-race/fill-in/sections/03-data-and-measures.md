# 3. Data, measures and validation

## Data
Exports come from the Harvard Growth Lab's International Trade Data (HS92, version 18.0), at the four-digit product level (HS4), for 1995 to 2019. GDP per capita (purchasing power parity, constant international dollars), population and natural resource rents come from the World Bank. Harvard's published ECI is used as an outside benchmark.

The outcome is annualized growth in real GDP per capita over ten years:

growth = 100 x ln(GDPpc in year t+10 / GDPpc in year t) / 10

A country enters in a given start year if it has at least 1 million people and at least $1 billion in goods exports that year. This gives networks of 98 to 143 countries a year. The forecast comparison further requires that every measure and control is available, so that all models are judged on exactly the same countries: 1,300 forecasts covering 140 countries, with 118 to 137 per start year.

## Measures
A country has a revealed comparative advantage (RCA) in a product when the product's share of the country's exports is at least its share of world exports. All measures below are computed on this yearly country-by-product table, or directly on export shares.

| Measure | What it is |
|---|---|
| Diversity | Number of products with RCA of at least 1 |
| Entropy, HHI | How evenly exports are spread, and how concentrated they are |
| ECI, HS4 | Standard Economic Complexity Index on HS4 products |
| ECI, HS2 | The same on 97 two-digit chapters |
| ECI, 18 groups | The lab's industry groups, goods only |
| ECI, 17 groups | The same without "High-complexity Products", which overlaps other groups |
| ECI, HS4 matched | HS4 products limited to what the 17 groups cover |
| ECI, continuous | Uses log(1 + RCA) instead of a yes/no cutoff |
| Fitness (200, 500) | The Tacchella et al. (2012) index after 200 and 500 iterations |
| ECI, Harvard | As published |

The sign of an eigenvector is arbitrary, so every ECI is oriented to correlate positively with diversity. This held in all 25 years for every version without any flips.

## Validation against Harvard
Our HS4 ECI closely tracks the published one. In the six years checked in detail, the rank correlation is 0.965 to 0.985 and the Pearson correlation 0.920 to 0.970. Across all 25 years the rank correlation averages 0.98 and never falls below 0.96. Diversity matches almost exactly (0.99 or higher).

It is not an exact replication. The largest gaps are oil and resource exporters: in 2008 the United Arab Emirates ranks 82nd in ours and 54th in Harvard's, and Qatar 99th and 74th. Harvard ranks a different set of countries, which probably explains part of this.

## Two versions of "the lab's index"
The 18 groups overlap by design, so their exports add up to 117% to 120% of actual goods exports. Dropping the overlapping group fixes the double counting but leaves only 84% to 89% of goods exports covered. These are separate problems, so both versions are tested, along with an HS4 index limited to the same coverage.

## Sources
`juliawang/data/README.md`; `juliawang/outputs/project3/eci_validation.csv`, `eci_rank_disagreements.csv`; `juliawang/outputs/project3/full/all_measures.csv`, `aggregation_coverage.csv`; `maitreemody/eci_growth/README.md`; `../primary-race/per_origin.csv`.
