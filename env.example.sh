# Set these before running. Paths are examples.
export PROJECT_ROOT=/path/to/project            # outputs: data/, spec/, kit_input/
export FIT_DIR=/path/to/project/fit             # model fitting folder (kit root): panel, settings, model list, results
export FIG_DIR=/path/to/project/figures         # figure outputs
export SOURCE_DIR=/path/to/source               # DT_35007_N138.csv, DT_35007_N139_national_long.csv, DT_35007_N137_official_data.json
export DISTRICT_CODES=/path/to/district_codes_229.csv    # 229 analysis district codes (columns sigungu_cd, key, fbd_region)
export AGE_SEX_POP=/path/to/population_sex_age_229.csv   # resident population by district, year, sex and age band
export COVARIATES=/path/to/district_covariates.csv       # district covariates by year
export COVARIATE_FLAGS=/path/to/district_covariate_flags.csv  # cell status of each covariate (observed, interpolated, ...)
export AREA_MAP=/path/to/area_map_229.csv       # sigungu_cd -> area index 1..229 in the order of kit/graph_593.graph
export BOUNDARY_SHP=/path/to/districts.shp      # district boundaries with sigungu_cd (figures only)
# Optional, used only by checks
export CODE_MAP_REVIEW=/path/to/code_crosswalk_review.csv  # code-name crosswalk produced with the region rules (04 only)
export NHIS_SOURCE_DIR=/path/to/nhis_tables     # DT_35007_N001_1.csv (04 only)
export N139_JSON_DIR=/path/to/n139_json         # N139 source JSON per year, 2019.json ... 2024.json (05 only)
export YEARBOOK_TEXT_DIR=/path/to/yearbook_text # text of the national health screening yearbooks, 2019.txt ... 2024.txt (06 only)
export REFERENCE_E=                             # optional earlier expected-count file for comparison (01)
