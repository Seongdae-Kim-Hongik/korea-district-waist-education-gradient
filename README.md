# Analysis code for district-level measured abdominal obesity in Korea, 2019-2024

This repository contains the code, model settings, model list and district adjacency graph for a district-level analysis of abdominal obesity measured at the national general health screening in the 229 districts (si-gun-gu) of the Republic of Korea, 2019-2024. The outcome is the number of screened adults with abdominal obesity (waist circumference of at least 90 cm in men and 85 cm in women) among all screened adults. Counts were modelled with Bayesian negative binomial models with BYM2 spatial, first-order random walk and year random effects (R-INLA), using expected counts from indirect standardisation by sex and age. The main exposure of interest is the district share of university graduates; the other terms are listed in `settings/config.json`.

The repository contains no source data, analysis panels, expected counts, model results, boundary files, figures or manuscript text.

## Data sources
All inputs are public statistics and have to be obtained from the publishers.
- Statistics Korea, KOSIS (https://kosis.kr), National Health Insurance Service health screening statistics:
  - DT_35007_N138: screened adults and adults with abdominal obesity by district, sex and item, used for the outcome (item C0011) and the denominator (item C001).
  - DT_35007_N139: national screened adults and adults with abdominal obesity by sex and age, used for the national sex-by-age rates in the expected counts.
  - DT_35007_N137: national totals, used as a check.
  - DT_35007_N001_1: screening uptake by district, used as a check of the denominator (optional).
- District population by sex and age (resident registration population, Statistics Korea) for the expected counts.
- District covariates by year from public statistics: university graduate share (Population and Housing Census, Statistics Korea), basic livelihood security recipients, walking, moderate physical activity, current smoking and high-risk drinking (Korea Community Health Survey, Korea Disease Control and Prevention Agency), public and village sports facilities, screening uptake, urban population share, physicians per 1,000, sex ratio, fiscal autonomy and share aged 80 years or older, and three negative-control variables (hit-and-run rate, fires per 10,000 and traffic culture index). The covariate file and its cell-status file were assembled separately from these statistics; their construction code is not part of this repository.
- The district code table, the area order (`AREA_MAP`) and the boundary file used for the figures are not included.

## District codes
Districts are identified by five-digit codes (`sigungu_cd`, 229 districts). `code/region_rules.py` links the region codes of the KOSIS screening tables (`15350AC400` followed by a province letter and a number) to these codes using code rules: province from the code letter, sub-city districts (gu) of cities that have them added to the city, renamed or merged districts mapped to their current district, and Sejong as one district. Region names are used only to recognise these rule cases, and every linked row is checked against national totals. `kit/graph_593.graph` is the adjacency graph of the 229 districts in the order of the area index 1..229 (INLA graph format: number of areas, then for each area its index, number of neighbours and neighbours). It contains no coordinates.

## What the code does
1. `code/00_audit_source.py` lists the items, codes, revision dates and special districts in the source tables.
2. `code/01_outcome_denominator_expected.py` aggregates the outcome and denominator to the 229 districts with `code/region_rules.py`, checks them against province and national totals and the published national rates, and computes expected counts by indirect standardisation with national rates by sex and 15 age bands (`E_std`), a variant with ages 15-19 only in the youngest band, and crude expected counts (`E_crude`).
3. `code/02_covariate_check.py` checks the covariate file (hash, missing cells, cell status) and computes variance inflation factors. It does not read the outcome.
4. `code/03_panel_and_model_list.py` builds the analysis panel (covariates standardised over all 1,374 district-years, lagged and within/between terms) and the model list with row rules, row hashes and the maximum variance inflation factor of each model. It fits no model.
5. `code/04_check_district_codes.py`, `code/05_check_N139_source.py` and `code/06_yearbook_search.py` are optional checks of the code linkage, of the national table against its source JSON, and of the abdominal obesity cutoffs in the screening yearbooks.
6. `code/07_kit_input.py` converts the panel and model list to the fitting kit format (`kit_input/panel.csv`, `models.csv`, `config.json`, `not_run.csv`). Two listed models that the kit cannot fit as specified are recorded in `model_lists/not_run.csv` and were not fitted.
7. `kit/` fits the models with R-INLA one model at a time: `kit_prepare.py` freezes the model list, input signatures and group denominators and writes a pre-fit hash list; `kit_drive.py` calls `kit_fit.R` for each model (`kit_kh.R` builds the Knorr-Held interaction constraints); `kit_check.py` checks each fit; `kit_summary.py` writes the coefficients, robustness counts, fit statistics and predictive checks. `settings/grade.py` applies the fixed robustness grading rule to group A.
8. `code/08_observed_fitted_by_year.R` compares observed and fitted totals by year for the main model, and `figures/09_figures.py` draws the figures.

`run_all.sh` lists the order of the steps. Set the environment variables in `env.example.sh` first.

## Settings
`settings/config.json` fixes the main model: `main_set` is the role of the main model in the model list (`main`) and `main_id` is its id (`M01_main`). The kit stops unless exactly one model has this role and its id equals `main_id`. Robustness groups and their denominators are in `group_denominators`, and the decision rule (credible in the same direction in at least 75% of the models of a group) is in `criteria`.

The fitting code runs only when the pre-fit hash is written to `lists/allow.txt` in the fitting folder (`run_all.sh` writes these lines). In the original analysis these lines were written only after the inputs had been checked.

## Reproduction
From a clean copy of this repository (`git archive` of the tagged commit), steps 1-6 were rerun with the non-public inputs given through the environment variables. The kit input panel, model list and settings were byte-identical to those used for the original fits. The main model (`M01_main`) was refitted with the public `kit/` code; the posterior means and 95% credible limits of all fixed effects agreed with the original fit to at least four decimal places. Reproduction criteria: identical panel SHA-256, identical model list, and fixed effects of the main model within 0.0001 on the log scale with no change in which credible intervals exclude zero. Small differences can arise between INLA versions and platforms.

Comments were removed from the Python and R code, run messages and output file names were translated to English, and local paths were replaced by environment variables; the calculations are unchanged.

## Timing and decisions
An earlier analysis of the same outcome with partly different covariates had been carried out before this analysis, and some of its results were known. The model list, robustness groups and decision rules in this repository were written and hashed before the models of this analysis were fitted. They should not be read as pre-registered. The comparison of observed and fitted totals by year (`code/08_observed_fitted_by_year.R`) was listed before fitting, but its code was written after the fits.

## Use of AI
AI tools, including Claude (Anthropic), were used to write, adapt and run the code and to record the model settings.

## Software
R 4.6 with INLA 25.10.19 (one thread per model, `num.threads = "1:1"`), Matrix, jsonlite and digest; Python 3.9 with pandas 2.3, NumPy 2.0, GeoPandas 1.0 and Matplotlib 3.9 (the kit itself uses only the Python standard library). The fitting driver checks the number of running R processes and the system load before each model and uses `caffeinate` (macOS) to keep the machine awake.

## Korean identifiers
Korean text is kept only where it identifies data: values of the KOSIS source tables (sex, item and age-band labels, and national/total rows), province, city and district names used by the code rules in `code/region_rules.py` and in the checks of special districts, names of panel columns that come from the source tables (outcome and denominator counts by sex), covariate cell-status labels (observed, interpolated), and search patterns for the Korean text of the screening yearbooks (`code/06_yearbook_search.py`). Translating these would stop the code from matching the source data. Files with such identifiers: `code/00_audit_source.py`, `code/01_outcome_denominator_expected.py`, `code/02_covariate_check.py`, `code/03_panel_and_model_list.py`, `code/04_check_district_codes.py`, `code/05_check_N139_source.py`, `code/06_yearbook_search.py`, `code/region_rules.py`.

## Archive
This version is archived at Zenodo, https://doi.org/10.5281/zenodo.25000718. Source code: https://github.com/Seongdae-Kim-Hongik/korea-district-waist-education-gradient

## Licence
MIT (code only). The source statistics are published by Statistics Korea and the other publishers under their own terms of use.
