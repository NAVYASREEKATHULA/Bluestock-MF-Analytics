# Bluestock Mutual Fund Analytics

## 1. Project Overview

Bluestock Mutual Fund Analytics is a data analytics project focused on analyzing mutual fund performance, historical Net Asset Value (NAV) trends, Assets Under Management (AUM), investor transactions, and benchmark indices.

The project combines Python, SQL, SQLite, Jupyter Notebook, and Microsoft Power BI to transform financial datasets into meaningful insights and interactive visualizations.

## 2. Project Objectives

- Analyze mutual fund schemes and fund house distribution.
- Evaluate historical NAV trends and AUM.
- Measure fund returns and risk indicators.
- Analyze investor transactions and SIP investment patterns.
- Compare mutual fund performance against benchmark indices.
- Perform advanced risk and portfolio concentration analysis.
- Develop a mutual fund recommendation system.
- Build an interactive Power BI dashboard.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and analysis |
| Pandas, NumPy | Data manipulation |
| Matplotlib, Seaborn | Data visualization |
| SQLAlchemy | Database integration |
| SQLite | Data storage |
| Jupyter Notebook | Analysis and experimentation |
| Microsoft Power BI | Dashboard development |
| Git and GitHub | Version control |

## 4. Dataset Descriptions

The project uses 10 datasets:

1. **Fund Master:** Contains mutual fund scheme information, fund houses, categories, plans, expense ratios and fund managers.
2. **NAV History:** Contains historical daily Net Asset Values for mutual fund schemes.
3. **AUM by Fund House:** Provides Assets Under Management information for different fund houses.
4. **Monthly SIP Inflows:** Contains monthly Systematic Investment Plan inflow information.
5. **Category Inflows:** Provides investment inflow information across mutual fund categories.
6. **Industry Folio Count:** Contains mutual fund industry folio trends.
7. **Scheme Performance:** Provides performance information for individual mutual fund schemes.
8. **Investor Transactions:** Contains investor SIP, lumpsum and redemption transaction information.
9. **Portfolio Holdings:** Contains fund portfolio holdings and sector allocation information.
10. **Benchmark Indices:** Contains historical benchmark index values for performance comparison.

Original datasets are stored in `data/raw/`. Cleaned and transformed datasets are stored in `data/processed/`.

## 5. Project Structure

```text
Bluestock_MF_Analytics/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── db/
│       └── bluestock_mf.db
│
├── notebooks/
│   ├── 01_data_ingestion.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_eda_analysis.ipynb
│   ├── 04_performance_analytics.ipynb
│   └── 05_advanced_analytics.ipynb
│
├── scripts/
│   ├── etl_pipeline.py
│   ├── live_nav_fetch.py
│   ├── compute_metrics.py
│   ├── recommender.py
│   ├── run_scheduled_etl.py
│   └── run_scheduled_etl.bat
│
├── sql/
│   ├── schema.sql
│   └── queries.sql
│
├── dashboard/
│   └── bluestock_mf.pbix
│
├── outputs/
│   ├── alpha_beta.csv
│   ├── fund_scorecard.csv
│   ├── fund_sharpe_report.csv
│   ├── var_cvar_report.csv
│   ├── sector_hhi_report.csv
│   └── eda_charts/
│
├── reports/
│   ├── Final_Report.pdf
│   └── Presentation.pptx
│
├── requirements.txt
├── .gitignore
└── README.md
```

## 6. Setup Instructions

### Prerequisites

- Python 3.10 or later
- Jupyter Notebook
- Microsoft Power BI Desktop
- Git

### Step 1: Clone the repository

```bash
git clone https://github.com/NAVYASREEKATHULA/Bluestock-MF-Analytics.git
cd Bluestock-MF-Analytics
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate it using Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Open Jupyter Notebook

```bash
jupyter notebook
```

Open the notebooks in the `notebooks/` folder in numerical order.

## 7. How to Run the ETL Pipeline

The ETL pipeline performs data extraction, cleaning, transformation, validation and database loading.

From the project root directory, activate the virtual environment and execute:

```bash
python scripts/etl_pipeline.py
```

The pipeline processes the available datasets and loads the transformed data into the SQLite database.

### Live NAV Fetch

To fetch the latest available NAV information:

```bash
python scripts/live_nav_fetch.py
```

### Scheduled ETL – Bonus B1

The scheduled ETL workflow combines live NAV fetching, NAV merging, duplicate removal and ETL execution.

Run the workflow manually for testing:

```bash
python scripts/run_scheduled_etl.py
```

Alternatively, execute the Windows batch file:

```powershell
.\scripts\run_scheduled_etl.bat
```

The Windows Task Scheduler is configured to run the workflow on weekdays at 8 PM.

## 8. Performance and Advanced Analytics

The project includes:

- Alpha and Beta analysis.
- Fund Sharpe ratio analysis.
- Value at Risk (VaR) and Conditional Value at Risk (CVaR).
- Rolling Sharpe ratio analysis.
- Sector concentration analysis using Herfindahl-Hirschman Index (HHI).
- Benchmark performance comparison.
- Risk-based mutual fund recommendations.
- SIP investor continuity analysis.

Generate advanced metrics using:

```bash
python scripts/compute_metrics.py
```

Generated reports and charts are saved in the `outputs/` folder.

## 9. How to Open the Power BI Dashboard

1. Install Microsoft Power BI Desktop.
2. Open the `dashboard/` folder.
3. Double-click `bluestock_mf.pbix`.
4. If prompted, configure the appropriate data source location.
5. Refresh the data if required.
6. Explore the interactive dashboard using its slicers and visualizations.

### Dashboard Pages

The dashboard contains four analytical pages:

1. Industry Overview
2. Fund Performance
3. Investor Analytics
4. SIP & Market Trends

The dashboard includes KPI cards, performance comparisons, investor insights, risk analysis, slicers and interactive navigation.

## 10. SQL Database

The project uses SQLite for structured data storage.

Database file: `bluestock_mf.db`

SQL files:

- `sql/schema.sql` – Database schema definitions.
- `sql/queries.sql` – Analytical SQL queries.

The database contains fund, date, NAV, transaction and performance information.

## 11. Analytical Workflow

1. Data ingestion and inspection.
2. Data cleaning and validation.
3. SQLite database design and integration.
4. Exploratory data analysis.
5. Fund performance and risk analysis.
6. Investor and benchmark analysis.
7. Advanced analytics and recommendation development.
8. Power BI dashboard development.
9. Final report and presentation preparation.

## 12. Project Deliverables

- Python ETL pipeline.
- SQLite database and SQL scripts.
- Five Jupyter notebooks.
- Exploratory data analysis charts.
- Mutual fund performance and risk reports.
- Advanced analytics and recommendation system.
- Interactive Power BI dashboard.
- Final project report in PDF format.
- Project presentation in PPTX format.
- Automated NAV ETL workflow.

## 13. Project Status

The Bluestock Mutual Fund Analytics capstone project includes data ingestion, data cleaning, SQLite database integration, exploratory data analysis, performance analytics, advanced analytics, automated NAV ETL workflow and an interactive Power BI dashboard.

The final report and presentation have also been prepared.

## 14. Author

**Navya Sree Kathula**

Developed as part of the Bluestock Mutual Fund Analytics Capstone Project.