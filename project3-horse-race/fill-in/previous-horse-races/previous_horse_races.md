# Previous horse races (fill-in for Towa's to-do)

Drafted by Claude for Will, 2026-12-10. Paper section 2. Checked against the papers themselves unless the "Checked" column says otherwise.

## Table

| Paper | Measures compared | Sample and years | Horizon | In- or out-of-sample | Resource control | Winner | Checked |
|---|---|---|---|---|---|---|---|
| Hidalgo and Hausmann 2009, *PNAS* 106:10570 | Successive "reflections", starting from diversity; also vs HHI and entropy | 1985-2005 | 20, 10 and 5 years | In-sample | None mentioned in the main text. Controls: initial income, country dummies | The higher reflections (the forerunner of ECI): "increasingly good predictors of growth", and better than HHI and entropy | Main text (arXiv:0909.3890). Regression tables are in the supplement, not read |
| Hausmann, Hidalgo et al. 2013, *Atlas of Economic Complexity* | ECI vs income alone; also vs export concentration (HHI), EXPY, governance, education, competitiveness and finance indicators | 3 decades: 1978-88, 1988-98, 1998-2008; 301 observations | 10 years | In-sample. Publishes forecasts, does not score them | Yes: *increase* in resource exports over the decade, which uses future information | ECI. Adjusted R² rises from 0.291 to 0.472 (Table 3.1.1) | 2013 edition, Part 1, read directly. Matches the figures the lab quotes. The 2011 edition has R² 0.285 to 0.434, N = 291 |
| Tacchella et al. 2012, *Sci. Rep.* 2:723 | Fitness vs Hidalgo-Hausmann method of reflections | Export data, 1995-2010 in the country rankings | None | No growth test. Argues from rankings (China, the BRICs) | None | Fitness, on conceptual grounds | Full text |
| Cristelli et al. 2017, World Bank WPS 8117 (companion to the 2018 paper) | Fitness + GDPpc ("SPS") vs IMF, persistence and two AR(1) models | Six windows, 2005-10 to 2010-15; 758 forecasts (IMF: three windows, 384) | 5 years | Out-of-sample style | None in the model | About level with the IMF: MAE 2.01 / 1.97 vs 2.03; RMSE 2.64 / 2.60 vs 3.05. Better than persistence (MAE 2.71) | Full text |
| Tacchella, Mazzilli and Pietronero 2018, *Nature Physics* 14:861 | Fitness + GDPpc vs IMF | Not stated in the abstract | 5 years | Not stated in the abstract | Not stated in the abstract | Fitness: "more than 25%" more accurate than the IMF's five-year forecast | **Abstract only. Paywalled; no open copy found** |
| Albeaik et al. 2017, arXiv:1707.05826 | ECI+, ECI, Fitness | 1973-2013 balanced panel; 121 countries in the 2010 sample | 5, 10 and 20 years, plus a 40-year cross-section | In-sample. 2013-33 forecasts published, not scored | None. Controls: income, human capital, capital per worker, population | ECI+, "only marginally better than ECI"; Fitness "a far third" | Full text (regression tables are images, so coefficients not read) |
| Mealy, Farmer and Teytelboym 2019, *Science Advances* | ECI vs diversity, as concepts | Country exports, UK local authorities, US states | None | No growth regression | None | Not a race: ECI and diversity are mathematically orthogonal and carry different information | arXiv v3 full text |
| Hidalgo and Stojkoski 2025, arXiv:2506.18829 | ECI vs diversity, in theory | Model and simulations | None | No growth test of its own. Cites Hidalgo and Hausmann (2009) that diversity, entropy and HHI "failed to explain future economic growth as ECI did" | None | ECI | arXiv full text |
| **This project** | 12 measures plus ECI + diversity | 140 countries, origins 2005-2014, training from 1995 | 10 years | **Out-of-time** | Two arms: resource rents; rents + export share, both known at the start year | None reliable (`../primary-race/`) | - |

**What stands out:** none of the papers we could read reports out-of-sample growth errors for ECI against plain diversity. Hidalgo and Hausmann (2009) comes closest, but in-sample. (We had only the abstract of Tacchella et al. 2018, which mentions neither.)

## Section 2 draft: related literature

The idea that a country's export basket predicts its growth goes back to Hidalgo and Hausmann (2009). They start from diversity, refine it step by step using the products' ubiquity, and report that the later steps predict growth between 1985 and 2005 increasingly well, and better than concentration or entropy. The idea was made famous by the *Atlas of Economic Complexity* (Hausmann, Hidalgo et al. 2011, 2013). The Atlas regresses ten-year growth in GDP per capita on initial income, the increase in natural resource exports, and initial ECI, over three decades from 1978 to 2008. In the 2013 edition, adding ECI raises adjusted R² from 0.291 to 0.472. The authors also find ECI more informative than governance, education and competitiveness indicators, and report that export concentration adds nothing once complexity is included. Raw diversity is not entered as a rival. Two features of that design matter here. The comparison is in-sample: the same decades are used to fit the model and to judge it. And the resource control is the change in resource exports *during* the decade being explained, which a forecaster would not have known.

A second line of work proposes rival indices. Tacchella et al. (2012) replace the linear averaging behind ECI with a nonlinear iteration, Fitness, in which a product counts as complex only if no weak exporter makes it. Their case rests on the rankings it produces rather than on growth regressions. Later work turned Fitness into a forecasting tool: countries are placed on a plane of Fitness and income, and their growth is predicted from what earlier countries did from the same position. Cristelli et al. (2017) test this over six five-year windows and find errors close to the IMF's (mean absolute error 2.01 or 1.97, depending on the specification, against 2.03), with smaller extreme errors. The IMF figures cover only three of the six windows, so the samples differ. Tacchella, Mazzilli and Pietronero (2018) report a gain of more than 25 percent over the IMF. The working paper argues that countries move more regularly on the Fitness plane than on one built from ECI or raw diversification, but describes this in words and reports no forecast errors for either. The 2018 abstract mentions neither.

Albeaik et al. (2017) come closest to a horse race. They compare ECI, Fitness and a new index, ECI+, over 5, 10 and 20 years between 1973 and 2013. ECI+ comes first, only marginally ahead of ECI, and Fitness is "a far third". They also note that Fitness follows raw diversity closely, which we confirm: the rank correlation between the two is 0.96 to 0.98 in every year of our data. Again the comparison is in-sample, there is no natural resource control, and diversity itself is not entered as a competitor.

That omission matters, because what ECI adds beyond diversity is disputed. Mealy, Farmer and Teytelboym (2019) show that ECI is equivalent to a spectral clustering of countries by the similarity of their exports and is mathematically orthogonal to diversity, so the two can carry different information. Hidalgo and Stojkoski (2025) derive conditions under which ECI recovers an economy's capabilities while diversity does not, and cite the 2009 finding that diversity, entropy and concentration failed to explain growth as ECI did. Neither paper tests this on forecasts.

This paper fills that gap. We compare twelve measures, including plain diversity and the lab's own 18-group index, on forecasts that use only information available at the time, under two resource controls and a decision rule fixed in advance.

## Checked 2026-12-11
- Atlas 2013 edition, Table 3.1.1: confirmed.
- Hidalgo and Hausmann (2009), main text: confirmed, and added to the table.

## Still to check
- The full text of Tacchella et al. (2018). It is closed access and no open copy turned up. It needs a Columbia Library login. If nobody gets it, the draft is safe as written, since it claims only what the abstract says.

## Sources
- Hidalgo and Hausmann 2009: <https://arxiv.org/abs/0909.3890>
- Atlas 2013, Part 1: <https://growthlab.hks.harvard.edu/files/growthlab/files/atlas_2013_part1.pdf>
- Atlas 2011: <https://growthlab.hks.harvard.edu/files/growthlab/files/harvardmit_atlasofeconomiccomplexity.pdf>
- Tacchella et al. 2012: <https://www.nature.com/articles/srep00723>
- Cristelli et al. 2017: <https://openknowledge.worldbank.org/server/api/core/bitstreams/b4a274b3-7d57-5477-aa88-fc76f4c4cf1f/content>
- Tacchella et al. 2018: <https://doi.org/10.1038/s41567-018-0204-y>; abstract as reproduced at <https://phys.org/news/2018-07-physics-gdp.html>
- Albeaik et al. 2017: <https://arxiv.org/abs/1707.05826>
- Mealy et al. 2019: <https://arxiv.org/abs/1711.08245>
- Hidalgo and Stojkoski 2025: <https://arxiv.org/abs/2506.18829>
- Pugliese et al. (Fitness convergence): <https://arxiv.org/abs/1410.0249>
