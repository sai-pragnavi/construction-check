# Parametric Modeling and Area Cost Factor Integration for Construction Check
 
ConceptCheck is a platform that produces early-stage construction cost estimates (Class 5) from limited project information. This repo contains two machine learning engines and the pipeline that ties them together.
 
---
 
## Overview
 
**The problem:** Estimate what a construction project will cost when all you know is the project type, rough scope, and location.
 
**The solution:** Two engines working together.
 
- **Parametric Engine** - predicts a baseline cost in Atlanta dollars from project attributes (type, category, complexity, user-provided budget range)
- **ACF Engine** - produces a location multiplier so the Atlanta baseline can be adjusted for any city (Atlanta = 1.0, more expensive cities > 1.0, cheaper cities < 1.0)
- **Final estimate** = Parametric Baseline × ACF
 
Both engines are wrapped behind a **Microsoft Foundry agent** (GPT-4o) that handles project intake and produces a ConceptCheck report.
 
---
 
## Prerequisites
 
Before any of the setup steps below will work, you need:
 
- **Python 3.11**
- **Access to the Construction Check Foundry sandbox** (Azure workspace) - required to run the agent.
- **Azure CLI authenticated** (`az login`) - the agent uses your Azure credentials to connect to the sandbox.
- **Construction Check database credentials** - only needed if you're rerunning the data-pull notebook or retraining models. Not needed just to run the agent.
 
---
## Setup
 
Two paths depending on your comfort level:
 
- **Experienced users:** [Quick Start](#quick-start) - four commands and you're running.
- **New to the repo or to Python environments?** [Detailed Setup](#detailed-setup) - same steps, more explanation.
 
 
## Quick Start
Quick Start covers running the agent only. For retraining or pulling fresh data, see Steps 4–5 in Detailed Setup.
 
If the trained models in `artifacts/` are current and you just want to run the agent:
 
```bash
conda create -n cc_analytics python=3.11 && conda activate cc_analytics
pip install -r requirements.txt
az login
python foundry/run_agent.py
```
 
If anything in the four lines above is unfamiliar, use the detailed setup below.
 
---
 
## Detailed Setup
 
### Step 1: Clone and enter the repo
 
```bash
git clone https://github.com/ab-dataml/cc_analytics.git # download the repo to your machine
cd cc_analytics/regression/spring_2026/TEAM_3 # move into the team folder
```
 
All commands below assume you're in the `TEAM_3/` directory.
 
### Step 2: Set up your Python environment
 
This project uses **Python 3.11**. Pick whichever option you're more comfortable with:
 
**Option A - Conda (recommended if you have Anaconda/Miniconda installed):**
```bash
conda create -n cc_analytics python=3.11 # create a fresh Python 3.11 environment named cc_analytics
conda activate cc_analytics # switch into that environment
pip install -r requirements.txt # install all the project's dependencies
```
 
**Option B - Plain Python with venv:**
```bash
python3.11 -m venv .venv # create a virtual environment in a folder called .venv
source .venv/bin/activate  # activate it (Windows: .venv\Scripts\activate)
pip install -r requirements.txt # install all the project's dependencies
```
 
You'll need to activate the environment (`conda activate cc_analytics` or `source .venv/bin/activate`) every time you open a new terminal.
 
### Step 3: Authenticate to Azure
 
The Foundry agent connects to the Construction Check sandbox using your Azure credentials. Before this will work:
 
1. Confirm you've been added to the sandbox workspace.
2. Complete Microsoft account registration through the link provided by Construction Check - this sets up multi-factor authentication via the Microsoft Authenticator app.
3. Once registered, run:
 
```bash
az login  # opens a browser to sign in to your Azure account
```
 
Once you're authenticated, the agent can connect.
 
### Step 4: Set up database credentials *(only if running notebooks)*
 
**Skip this step if you're only running the agent against the existing trained models.** The agent doesn't hit the database directly - only the data-pull notebook does.
 
If you do need it:
 
```bash
cd notebooks  # move into the notebooks folder
cp db_config_template.py db_config.py # copy the template to a new file you'll edit
```
 
Open `notebooks/db_config.py` in your editor and fill in your username and password:
 
```python
DB_CONFIG = {
    'host': 'ccdl-gold.postgres.database.azure.com',
    'port': '5432',
    'database': 'cc_gold',
    'username': 'YOUR_USERNAME',
    'password': 'YOUR_PASSWORD'
}
```
 
> **Safety check:** Run `git check-ignore notebooks/db_config.py` from the repo root. If it prints the path, you're protected. If it prints nothing, the file is NOT gitignored - stop and add this file back to the gitignore file before adding credentials.
 
### Step 5: Run the notebooks *(only if retraining)*
 
The trained models are already saved in `artifacts/`, so the agent works without rerunning anything. Only run the notebooks if you're updating models or exploring the data. Run from `notebooks/` in this order:
 
1. `db_data.ipynb` - pulls and aggregates raw data
2. `acf_rf_baseline.ipynb` - trains the ACF engine
3. `newparamteric_v2.ipynb` - trains the parametric engine
4. `historic_data_final_cost_test.ipynb` - end-to-end pipeline test
 
See `notebooks/README.md` for details.
 
### Step 6: Run the agent
 
The agent is already registered in the Construction Check Foundry sandbox, so just start a session:
 
```bash
python foundry/run_agent.py # starts an interactive chat session with the agent
```
 
**Re-registering the agent** You will only need to run this if you've changed the system prompt, tool schemas, or model config. If you are creating a new agent you'll need to uncomment some sections of the registration script before running it. See `foundry/README.md` for what to change and why.
 
```bash
python foundry/register_agent.py # pushes your latest prompt/tool changes to Foundry
python foundry/run_agent.py  # then start a session as normal
```
 
---
 
# About the Engines
 
A high-level look at what we built. For methodology details and code, see the notebooks.
 
## ACF Engine
 
**What it is.** A Random Forest model that predicts a city's cost multiplier relative to Atlanta. A city with ACF = 1.15 is roughly 15% more expensive to build in than Atlanta.
 
**How we built it.** Started with 179 features describing each city - natural hazard risk, materials prices, labor, GDP, weather. Trimmed to the 29 features that carried 90% of the predictive signal (almost all of them turned out to be hazard risk and materials prices). Trained on 43 cities and validated by holding out one city at a time and predicting it from the others.
 
**Results.** **12.55% MAPE** measured against USACE-published benchmarks, down from the prior cohort's 33.18%. At inference time, the engine uses a tiered fallback: model prediction if the city is in our training set, state-level average if not, and 1.0 as a last resort.
 
For full methodology and validation details, see `notebooks/acf_rf_baseline.ipynb`.
 
## Parametric Engine
 
**What it is.** A Random Forest model that predicts total project cost from Class 5 project attributes - type, category, complexity counts, cost intensity metrics, project description, and a user-provided budget range.
 
**How we built it.** Trained on 198 Atlanta projects from the Construction Check database. Used repeated stratified cross-validation (15 folds total) since the dataset is small. The biggest single improvement came from adding a user-provided budget range as a feature - clients don't usually know an exact budget at Class 5, but they know whether it's a $1M project or a $50M project, and that scale information dropped error dramatically.
 
**Results.** **21.64% MAPE with R² of 0.95**, compared to a dummy median baseline at 230% MAPE and a project-type heuristic at 171%.
 
For full methodology, feature importance, and the cost_bin story, see `notebooks/newparamteric_v2.ipynb`.
 
## End-to-End Pipeline
 
The Foundry agent calls both engines through two registered tools (`get_parametric_estimate` and `get_acf_factor`), multiplies the results, and produces a ConceptCheck report with low/mid/high cost bounds.
 
End-to-end accuracy validation is constrained because the Atlanta training data and the multi-city historical data only share 4 project types - so we can validate each engine independently and confirm the pipeline mechanics (cheaper cities get lower estimates, etc.) but full multi-city dollar accuracy needs more data. See `notebooks/historic_data_final_cost_test.ipynb`.
 
---
# Data Sources

**A note on why there are so many datasets.** When the project started, the Construction Check database held a larger pool of projects across multiple cities. Mid-semester, CC narrowed it to ~200 validated Atlanta projects from a single provider - better data quality and a more realistic Class 5 use case, but it left the team with no geographic diversity. To train and validate the ACF engine, the team pulled in two historical datasets left by prior cohorts in the repo, plus external benchmarks from USACE and CC's state-level ACF table.

| Dataset | File | Features | Rows |
|---|---|---|---|
| **Aggregated Projects** (primary) | `data/aggregated_projects_data.csv` | 24 | 203 (198 after outlier removal) |
| **ACF Training** | `data/final_dataset_on_year.csv` | 179 | 932 (347 after year filtering) |
| **Pipeline Validation** | `data/projects_preprocessed.csv` | 5 shared | 1,819 |
| **ACF Target** | `data/ACF_all.xlsx` | 3 | 244 |
| **State-Level ACF** | CC database (pulled at runtime) | 2 | 51 |
| **USACE Benchmark** | `data/USACE_May2025_ACFs_and_S25_ACFs.csv` | 2 | 23 |

### Where each dataset comes from and what uses it

- **Aggregated Projects** - built in `db_data.ipynb` from the `cc_gold` Postgres database (joins of `projects`, `project_line_items`, `project_types`, `city_area_cost_factors`). Used by the Parametric Engine (`newparamteric_v2.ipynb`).
- **ACF Training** - prior cohort dataset combining BLS, Home Depot/SerpAPI, FEMA NRI, NOAA storm events, and USACE transportation data. Used for ACF Engine training (`acf_rf_baseline.ipynb`) and the parametric secondary analysis.
- **Pipeline Validation** - prior cohort dataset spanning 50 states and 242 cities. Used for end-to-end pipeline testing (`historic_data_final_cost_test.ipynb`).
- **ACF Target** - prior cohort dataset providing the labor-adjusted ACF target variable (`acf_db_labor_adj_mean`). Used as the training target in `acf_rf_baseline.ipynb`.
- **State-Level ACF** - pulled from the Construction Check database (state-level ACFs for all 50 states + DC). Used as the Tier 2 fallback in `src/acf_engine.py` when a city isn't in the training set.
- **USACE Benchmark** - published by the U.S. Army Corps of Engineers, originally from the prior cohort's `acf/market_basket_acf/data_sources/` folder. Used as an independent benchmark for evaluating ACF Engine predictions.

For full preprocessing details (unit normalization, outlier removal, schema definitions), see `notebooks/db_data.ipynb` and the project report.

---

## Repository Structure
 
```
TEAM_3/
├── artifacts/         Saved models and feature lists
├── data/              Datasets (see Data Sources above)
├── foundry/         * Azure Foundry agent scripts
├── notebooks/       * Model training and testing
├── src/               Engine modules
├── z_deprecated/      Archived code
├── requirements.txt   Python dependencies
└── README.md          You are here

* has its own README with more detail
```