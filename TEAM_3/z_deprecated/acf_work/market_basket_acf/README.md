
# Construction Check ACF Analysis

This project analyzes factors that affect construction cost to create an area cost factor by metro area 

---

## 📁 Project Structure

```
.
├── data_sources/                # CSV files (raw & processed)
├── final_scripts/              # Notebooks for modeling, preprocessing, EDA
├── sql/                        # SQL scripts (optional)
├── .env                        # Environment variables (excluded from Git)
├── dashboard.py                # Main Streamlit app
├── requirements.txt            # Python dependencies
├── README.md                   # This file
```

---
## Data sources
1. `all_data_M_2024.csv`
- Bureau of Labor Statistics wage data
2. `construction_check_project_data.csv`
- Export from construction check database of project cost, type
3. `cpi_1982.csv`
- consumer price index for inflation scaling
4. `final_dataset.csv`
- final dataset generated from data pre-processing for modeling use
5. `final_prefilter.csv`
- final dataset before filtering out invalid data, used for eda
6. `hd_fullscale_final_output.csv`
- Home depot materials data
7. `hd_market_basket_products.json`
- Home depot market materials
8. `home-depot-stores-us.json`
- Home depot stores
9. `master_costs_labor_merged.csv`
- Intermediate dataset generated from data pre-procesing with labor and materials data
10. `metro_area_features_pivot.csv`
- Intermediate dataset generated from data pre-processing with labor, materials, and noaa adjustments
11. `Metro_Areas.csv`
- Wage data for 8 labor crafts by metro area
12. `census_region.csv`
- Crosswalk used to map states to their USACE region
13. `state_abbreviations.csv`
- Crosswalk to map state names to state abbreviations
14. `metro_areas_and_cities.csv`
- Crosswalk to match cities with their metro area CBSA Code/Title
15. `climate_features.csv`
- Climate data from PRISM for adjustment matrix features
16. `labor_productivity_features.csv`
- Labor productivity features from BLS for adjustment matrix features
17. `noaa_weather_features_mean_2020_2025.csv`
- Adverse weather events from NOAA for adjustment matrix features
18. `nri_state_features.csv`
- Natural hazard risks for adjustment matrix features 
19. `transportation_and_logistics_features_by_region.csv`
- Local area factors from the USACE Engineering Pamphlet

**FALL 2025 COHORT:**

20. `labor_productivity_features_by_year.csv`, `noaa_features_by_year.csv`, `transportation_and_logistics_features_by_region_and_year.csv`
- Historical labor productivity, NOAA, and transportation/logistics data
21. `gdp_features_by_state_and_year.csv`
- State-level GDP from BEA spanning 1997-2024
22. `unemployment_features_by_state_and_year.csv`
- State-level unemployment rate from BLS spanning 1976-2024
23. `USACE_May2025_ACFs_and_S25_ACFs.csv`
- USACE-published ACFs from the PAX Newsletter 3.2.1: Army Area Cost Factors (https://www.usace.army.mil/Missions/Cost-Engineering/) and predicted ACFs from Summer 2025 cohort
24. `metro_area_features_pivot_by_year.csv`
- Intermediate dataset generated from data pre-processing with labor, materials, and noaa adjustments; updated aftering incorporating historical data for key features
25. `final_dataset_on_year.csv`
- final dataset generated from data pre-processing for modeling use; updated aftering incorporating historical data for key features


Let me know if you’d like these described, loaded, or combined in any particular way.


## Output
1. `normalized_acfs_by_year.csv`
- ACF predictions from the final models for 95 different metro areas

## ⚙️ Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/kartik-sundaram/construction-dashboard.git
cd construction-dashboard
```

### 2. Create and Activate a Virtual Environment (recommended)

```bash
python -m venv .venv
source .venv/bin/activate     # On Windows: .venv\Scripts\activate
```

### 3. Install Required Packages

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

update the .env file with your serp api login and construction check database access information

### 5. Run the Streamlit App

```bash
streamlit run dashboard.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 📊 Features

* 📦 Data loading and filtering
* 📈 Visualize `price_per_sq_ft` distributions and outliers
* 📊 Interactive scatter and box plots by feature
* 🫮 Works with SQL-derived data via `.env` configs

---

## 🥪 Notebooks

* `Data_preprocessing.ipynb`: Clean and merge raw inputs
* `eda.ipynb`: Exploratory data analysis
* `final_model.ipynb`: Modeling and evaluation

---

## 🛠 Requirements

* Python 3.12.1
(see `requirements.txt` for rest)


# External data sources
## Bureau of Labor Statistics dataset
**SUMMER 2025 COHORT:** "all_data_M_2024.csv" pulled directly from bls.gov contains labor data for all professions captured by bls by metro area
preprocessing done in "Data_preprocessing.ipynb". 

**FALL 2025 COHORT:** Individual annual files were manually downloaded from bls.gov into the 'data_sources/bls_oews' folder path and then read in and processed within "Data_preprocessing.ipynb".

“Occupational Employment and Wage Statistics (OEWS) tables,” U.S. Bureau of Labor Statistics, 
Retrieved from https://www.bls.gov/oes/tables.htm.

## Home Depot Materials Gathering using SerpAPI

Features
- Scrapes product pricing from Home Depot using the SerpApi Home Depot engine
- Covers 10 material categories (hd_market_basket_products.json) with 3 representative products per category
- Gathers prices across the 3 nearest Home Depot stores in 97 U.S. metro areas
- Outputs structured data to CSV for downstream modeling


SerpApi Access
This scraper uses SerpApi to access Home Depot product listings via their home_depot engine.
- Sign up for a SerpApi account: https://serpapi.com/users/sign_up
- Get your API key from your account dashboard
- Add it to your script:

NOTE: Free tier allows 100 searches/month. 2,650+ calls are required for this notebook
 - Output data is hd_fullscale_final_output.csv


Usage
1. Inputs
Ensure Metro_Areas.csv, home-depot-stores-us.json, and market_basket.json are in your working directory.

Add your SerpApi key to the notebook or script.

2. Run the Notebook
Open HD_CODE.ipynb and run each cell in order. This will:

Identify the 3 closest HD stores per metro

Query product prices

Store all results in results/hd_scraping_results_YYYYMMDD_HHMMSS.csv

## Adjustment Factors
We incorporated various weather, natural hazard, labor productivity, and logistics and mobilization factors at the local, state, and regional level.

### Weather: 

**SUMMER 2025 COHORT:** Adverse weather events were collected from the NOAA’s Storm Events Database. This dataset includes information for individual episodes of significant weather events starting in 1950, such as storms of enough intensity to cause loss of life, property damage, or disruption to commerce, rare phenomena, and other significant meteorological events. For each type of weather event, the mean number of episodes from 2020-2024 was aggregated at the city level, resulting in 16 features. 

National Centers for Environmental Information, National Oceanic and Atmospheric Administration. (2025.) Storm Events Database [Dataset]. Retrieved from https://www.ncdc.noaa.gov/stormevents/.

**FALL 2025 COHORT:** Annual adverse weather event data was taken from the same source, imported in an automated manner, and then processed within "Data_preprocessing.ipynb". Instead of finding the mean number of episodes from 2020-2024 aggregated at the city level, annual episodes were counted at the city-level. The number of adverse weather event features increased from 16 to 31.

### Natural Hazards: 

We collected information at the state level for 18 natural hazards from FEMA’s National Risk Index dataset. For each hazard, we collected the Expected Annual Loss Score and Expected Annual Loss Rate – Building fields, as well as the Expected Annual Loss Rate composite score. These scores represent the average percentage losses to buildings, population, and agriculture each year due to the natural hazard. 

Federal Emergency Management Agency (FEMA). (2023.) National Risk Index [Dataset]. Retrieved from https://hazards.fema.gov/nri/data-resources#csvDownload.

### Labor Productivity: 

**SUMMER 2025 COHORT:** 11 measures of labor productivity were taken from the U.S. Bureau of Labor Statistics’ Private Nonfarm Labor Productivity and Costs by State and Region dataset. 

U.S. Bureau of Labor Statistics. (2025.)  Private Nonfarm Labor Productivity and Costs by State and Region [Dataset]. Retrieved from https://www.bls.gov/productivity/tables/labor-productivity-by-state-and-region.xlsx. 

**FALL 2025 COHORT:** Labor productivity data was taken from the same source, but was extended back to 2007 and read in/processed within Data_preprocessing.ipynb. 

### Transportation and Logistics: 

**SUMMER 2025 COHORT:** 20 features were provided by the local area factors in the US Army Corps of Engineers Engineering Pamphlet (EP) 1110-1-8. Local area factors provided transportation and logistics costs for 12 regions such as gasoline cost per gallon, diesel cost per gallon, and freight rates. 

U.S. Army Corps of Engineers, Walla Walla District. (2024.) EP 1110-1-8 Construction Equipment Ownership and Operating Expense Schedule (EP 1110-1-8). U.S. Army Corps of Engineers. Retrieved from https://www.nww.usace.army.mil/Missions/Cost-Engineering/EP1110-1-8/ 

**FALL 2025 COHORT:** Transportation and logistics data was taken from the same source, but was extended back to 2009. Individual annual files were manually downloaded from the EP into 'data_sources/usace_ep/' folder path and then read in and processed within "Data_preprocessing.ipynb". 4 of the 20 previously collected features (cost_of_money_full_rate, cost_of_money_rate_adjusted, diesel emissions_fluid, and def_usage_rate) did not have data that extended that far, so were not included.

## FALL 2025 COHORT: Economics data
In addition to the sources identfied by the summer 2025 cohort, we incorporated economic indicators in an attempt to capture the broader economic context and cyclical nature of the construction industry.

### Gross Domestive Product (GDP):
We collected state-level GDP data from the Bureau of Economic Analysis (BEA) Regional Economic Accounts, covering the period from 1997-2024. Individual state-level files were manually downloaded from bea.gov into the 'data_sources/sagdp/' folder path and then read in and processed within "Data_preprocessing.ipynb". We imported both SAGDP2 (nominal GDP) and SAGDP9 (real GDP) files, filtered them to states only, and pivoted the data to create features for GDP for all industries (both nominal and real) as well as GDP for the construction sector only (both nominal and real).

"Regional Economic Accounts: Download ZIP Files - Gross domestic product (GDP)," BEA, 
Retrieved from https://apps.bea.gov/regional/downloadzip.htm.

### Unemployment:
We sourced state-level employment information from the BLS Local Area Unemployment Statistics (LAUS) program, extending back to 1976. Individual state-level files were manually downloaded from bls.gov into the 'data_sources/bls_laus/' folder path and then read in and processed within "Data_preprocessing.ipynb". We imported the state files from the LAUS database, filtered for statewide data only, and extracted the unemployment rate and total employment metrics.

"/pub/time.series/LA/," U.S. Bureau of Labor Statistics, Retrieved from https://download.bls.gov/pub/time.series/la/.