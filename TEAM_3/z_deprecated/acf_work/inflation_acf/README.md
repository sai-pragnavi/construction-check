Team CCheck3's repository for OMSA Practicum Summer 2025 semester, focusing on Area Cost Factors.

# Setup
1. Setup local environment with `environment.yml`
2. Create a `.env` file and set an environment variable to store your database password: `CCHECK_PWD=your_password`
3. Use the environment.yml file to create a conda environment `conda env create -f environment.yml`
4. Activate the conda environment `conda activate ccheck`

The following describes the general order that the code files where used in and the purpose
1. preprocessing.ipynb performs data preprocessing and transformations
    
    *preprocessing is done only in Python due to the need perform geospatial joins to merge points and polygon, to our knowledge this operation would require special extension to run in SQL.
2. clustering_density_based.ipynb generates geospatial clusters from DBSCAN and HDBSCAN
3. ACF_inflation_adjusted.ipynb calculates different variants of ACF estimations
4. Material_forecasting.ipynb applies forecasting models (Holt-Winters, ARIMA, SARIMA, Prophet) to predict future material prices

# Data
* **US Census** - 2020 Shapefiles and zip code data used to enhance the dataset for city and zip code. Manual download and save to the data_sources directory. [https://www.census.gov/cgi-bin/geo/shapefiles/index.php?year=2020&layergroup=ZIP%20Code%20Tabulation%20Areas](https://www.census.gov/cgi-bin/geo/shapefiles/index.php?year=2020&layergroup=ZIP%20Code%20Tabulation%20Areas)

* **US Bureau of Labor Statistics (BLS)** - 2023 Hourly Wages by Industry and State, and 2023 Hourly Wages by Industry and Metropolitan Area. Manually download and save to the data_sources directory. [https://www.bls.gov/oes/tables.htm](https://www.bls.gov/oes/tables.htm)

* **Yahoo Finance API** - via the YFinance package timeseries data for a particular list of tickers is downloaded. Pulled via API, no API key is required. [https://pypi.org/project/yfinance/](https://pypi.org/project/yfinance/)

* **Fred API** - the Federal Reserve Bank of St Louis (Fred) sources Producer Price Index (PPI) information from the US Bureau of Labor Statistics. Using the PandasDatareader package, timeseries data of the monthly PPI for Commodities and Materials can be downloaded. More information about each PPI timeseries can be found at [https://fred.stlouisfed.org/release/tables?rid=46&eid=118426#snid=118428](https://fred.stlouisfed.org/release/tables?rid=46&eid=118426#snid=118428)

# Model
## 1. Clustering
### Density-Based Clustering (DBSCAN & HDBSCAN)
**Input**: Geographic coordinates from construction projects  
**Output**: Project clusters with validation metrics and interactive maps  
**Evaluation**: Silhouette coefficient analysis and visual coherence assessment

### Partition-Based Clustering (K-Means)
**Input**: Project features (costs, square footage, population, wages, coordinates)  
**Output**: Feature-based clusters and interactive visualizations  
**Evaluation**: WCSS minimization and cluster coherence analysis

## 2. Area Cost Factor (ACF) Calculation
**Input**: Project costs, cluster assignments, labor adjustments, project types  
**Output**: ACF_all.xlsx with multiple ACF variants and choropleth maps  
**Validation**: Comparison with DoD ACF 2024 values and statistical analysis

## 3. Materials Forecasting
**Input**: Commodity futures data (Yahoo Finance) and economic indicators (FRED API)  
**Output**: Price forecasts with model comparison (RMSE evaluation)  
**Validation**: Time series validation and correlation analysis