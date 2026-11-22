# SI-6. Programs for the figures

Each program draws one figure of the article or of SI-B from the published stratum table, `ESS_tabla_estratos_n_casos.csv` (SI/SI-7_Data), with the number of individuals and the number of cases in each stratum. The figures are written next to the programs. The figures of the article and of SI-B need no argument; those of SI-C take the outcome as argument, and their file names end with it.

| Figure | Program | Note |
|---|---|---|
| Fig 1. Participation flow | `fig1_flow.py` | the counts are in the program and match Table A of SI-A |
| Fig 2. How an observed prevalence splits into four absolute differences | `fig2_didactic_decomposition.py` | |
| Fig 3a. Prevalences | `fig3a_prevalences.py` | |
| Fig 3b. Deviations from the EAR of the country, heat map, with the shared ARD components | `fig3b_deviations_heatmap.py` | the EAR is the composition-standardised prevalence |
| Fig 3c. Modification, heat map | `fig3c_modification_heatmap.py` | |
| Fig S9 (SI-D). Observed proportions and shrunken predictions | `fig4_shrinkage_SM_vs_RE.py` | the random-effects model is fitted by `SI-4b_compare_re_R.R` (SI-4), so R with the lme4 package is needed |
| Fig S1 (SI-B). Deviations from the crude prevalence of the country, heat map | `figS1_deviations_crude_heatmap.py` | |
| Fig S2 (SI-B). Modification by the country | `figS2_radar_modification.py` | |
| Figs S3 to S5 (SI-C). Figures 3a to 3c for fair, poor or very poor SRH | `fig3a_prevalences.py`, `fig3b_deviations_heatmap.py` and `fig3c_modification_heatmap.py` | the argument `salud_regular_mala` |
| Figs S6 to S8 (SI-C). Figures 3a to 3c for activity limitation | the same three programs | the argument `limitacion` |

`fig3b_deviations_heatmap.py`, `fig3c_modification_heatmap.py` and `figS1_deviations_crude_heatmap.py` share `_mapa_comun.py`, the grid of 24 countries by 16 sociodemographic strata. `labels_sd_A.csv` gives the labels of the 16 strata.

The Python programs need numpy, pandas and matplotlib.
