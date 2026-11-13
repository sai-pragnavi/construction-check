# z_deprecated/

This folder contains files that are **not part of the active TEAM_3 pipeline** but are preserved here for reproducibility, historical context, or future reference. Nothing in this folder should be imported, executed, or relied on by the active notebooks in `../notebooks/` or modules in `../src/`.

If you are looking for the current pipeline, see the top-level `TEAM_3/README.md`.

## Contents

### `acf_work/`
A snapshot of upstream ACF-related data and exploratory notebooks as they existed during Spring 2026. This folder originally lived at the project root (`acf/`) and was copied into TEAM_3 during the semester for our exploratory work. It is preserved here so that our results remain reproducible even if the upstream `acf/` folder is restructured or removed by future cohorts.

Key subfolders:
- `inflation_acf/` — inflation-adjusted ACF analysis from a prior cohort
- `market_basket_acf/` — market basket ACF approach from a prior cohort
- `feature_selection/` — early feature selection experiments
- `docs/` — feature consolidation notes

### `newparamteric.ipynb`
An earlier version of the parametric cost estimation notebook. Superseded by the current parametric work in `../notebooks/`.

### `parametric_retraining_team3.ipynb`
Exploratory parametric model retraining notebook. Superseded by the current parametric pipeline and final model artifacts in `../artifacts/`.

### `projects_eda.ipynb`
Early exploratory data analysis notebook inherited from the prior cohort's folder structure. Kept here for reference but not used in the final pipeline.

## Note for future cohorts

If you are continuing this project and need to understand what TEAM_3 actually built, ignore everything in this folder and start with the top-level `README.md` and the notebooks in `../notebooks/`. This folder is purely archival.