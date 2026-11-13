# notebooks/

Run notebooks in this order. See the main `TEAM_3/README.md` for setup and dependencies.

## Database setup (first time only)

Before running `db_data.ipynb`, you need to create a local credentials file:

1. Copy the template by running `cp db_config_template.py db_config.py` in this folder.
2. Open `db_config.py` and replace `USERNAME` and `PASSWORD` with your Construction Check database credentials.

`db_config.py` is gitignored, so your credentials stay local and won't be pushed to the repo.

## Run order

Each notebook saves its outputs so the next one can load them. If you're just exploring or updating a single engine, you can re-run that notebook on its own - just make sure the inputs it depends on are current.

1. **`db_data.ipynb`** - Pulls raw project data from the `cc_gold` database, normalizes line-item units, aggregates to one row per project, and writes the primary aggregated dataset to `../data/aggregated_projects_data.csv`. Re-run when the database is updated.

2. **`acf_rf_baseline.ipynb`** - Trains the Random Forest ACF engine. Exports `acf_rf_pipeline.joblib`, `acf_selected_features.json`, and `acf_training_cities.json` to `../artifacts/`. Re-run when ACF training data changes or to update the model.

3. **`newparamteric_v2.ipynb`** - Trains the parametric cost model. Exports `parametric_rf_pipeline.joblib`, `parametric_features.json`, and `parametric_feature_importances.json` to `../artifacts/`. Re-run when the aggregated dataset changes.

4. **`historic_data_final_cost_test.ipynb`** - End-to-end pipeline test (Parametric × ACF) on the 1,819-project historical dataset. Validates the full flow and runs the onboarding scenario suite. Run after retraining either engine to confirm the pipeline still produces sensible results.

## Files

- `db_config_template.py` - template for database credentials (in repo)
- `db_config.py` - your local credentials (gitignored, not in repo)