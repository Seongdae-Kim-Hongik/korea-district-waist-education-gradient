#!/bin/bash
# Order of steps. Requires the environment variables in env.example.sh and the non-public inputs.
set -e
cd "$(dirname "$0")"
mkdir -p "$PROJECT_ROOT/data" "$PROJECT_ROOT/spec" "$PROJECT_ROOT/kit_input" "$FIG_DIR"
python3 code/00_audit_source.py
python3 code/01_outcome_denominator_expected.py
python3 code/02_covariate_check.py
python3 code/03_panel_and_model_list.py
python3 code/04_check_district_codes.py      # optional check
python3 code/05_check_N139_source.py         # optional check
python3 code/06_yearbook_search.py           # optional check
python3 code/07_kit_input.py
# Fitting folder: kit inputs plus the fixed settings, model list and grading rule from this repository
mkdir -p "$FIT_DIR/lists"
cp "$PROJECT_ROOT"/kit_input/{panel.csv,area_map_229.csv,graph_593.graph,not_run.csv} "$FIT_DIR"/
cp settings/config.json settings/grade.py model_lists/models.csv "$FIT_DIR"/
cmp "$PROJECT_ROOT/kit_input/models.csv" model_lists/models.csv
python3 -I kit/kit_prepare.py "$FIT_DIR"
# Authorisation: fitting starts only after the pre-fit hash is written to lists/allow.txt
H=$(shasum -a 256 "$FIT_DIR/00_SHA256_prefit.txt" | cut -d' ' -f1)
echo "first $H" >> "$FIT_DIR/lists/allow.txt"
python3 -I kit/kit_drive.py "$FIT_DIR" first
python3 -I kit/kit_check.py "$FIT_DIR" shape
NH=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['n_hyper'])" "$FIT_DIR/results/M01_main/shape.json")
python3 -I kit/kit_check.py "$FIT_DIR" freeze "$NH"
echo "all $H $(shasum -a 256 "$FIT_DIR/lists/output_shape_frozen.json" | cut -d' ' -f1)" >> "$FIT_DIR/lists/allow.txt"
python3 -I kit/kit_drive.py "$FIT_DIR" all
python3 -I kit/kit_check.py "$FIT_DIR" complete
echo "summary $(shasum -a 256 "$FIT_DIR/logs/complete.json" | cut -d' ' -f1)" >> "$FIT_DIR/lists/allow.txt"
python3 -I kit/kit_summary.py "$FIT_DIR"
python3 "$FIT_DIR/grade.py" "$FIT_DIR/summary/robustness_counts.csv" "$FIT_DIR/summary/grade_A.csv"
Rscript --vanilla code/08_observed_fitted_by_year.R
python3 figures/09_figures.py
