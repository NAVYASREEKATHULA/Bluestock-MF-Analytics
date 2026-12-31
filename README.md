# Bluestock Mutual Fund Analytics

## Project Overview

Bluestock Mutual Fund Analytics is a data analytics project focused on analyzing mutual fund performance, historical NAV trends, Assets Under Management (AUM), investor transactions, and benchmark indices.

The project combines Python, SQL, and Microsoft Power BI to transform financial datasets into meaningful insights and interactive visualizations.

## Project Objectives

- Analyze mutual fund schemes and fund house distribution.
- Evaluate historical NAV trends and AUM.
- Measure fund returns and risk indicators.
- Analyze investor transactions and SIP investment patterns.
- Compare mutual fund performance against benchmark indices.
- Build an interactive Power BI dashboard.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and analysis |
| Pandas, NumPy | Data manipulation |
| Matplotlib, Seaborn | Data visualization |
| SQLAlchemy | Database integration |
| SQLite | Data storage |
| Jupyter Notebook | Analysis and experimentation |
| Microsoft Power BI | Dashboard development |
| Git, GitHub | Version control |

## Dataset Overview

The project uses 10 datasets:

1. Fund Master
2. NAV History
3. AUM by Fund House
4. Monthly SIP Inflows
5. Category Inflows
6. Industry Folio Count
7. Scheme Performance
8. Investor Transactions
9. Portfolio Holdings
10. Benchmark Indices

## Analytical Workflow

1. Data ingestion and inspection.
2. Data cleaning and validation.
3. Database design and integration.
4. Exploratory data analysis.
5. Fund performance and risk analysis.
6. Investor and benchmark analysis.
7. Power BI dashboard development.

## Power BI Dashboard

The interactive Power BI dashboard contains four analytical pages:

1. Industry Overview
2. Fund Performance
3. Investor Insights
4. SIP & Market Trends

The dashboard includes KPI cards, performance comparisons,
risk analysis, investor insights, slicers, and interactive navigation.

## Project Structure

Bluestock_MF_Analytics/
├── data/
│   ├── raw/
│   ├── processed/
│   └── db/
├── dashboard/
│   └── bluestock_mf_dashboard.pbix
├── db/
├── notebooks/
│   ├── data_ingestion.ipynb
│   ├── data_cleaning.ipynb
│   ├── EDA_Analysis.ipynb
│   ├── Performance_Analytics.ipynb
│   └── Advanced_Analytics.ipynb
├── outputs/
├── reports/
├── scripts/
├── sql/
├── check_database.py
├── data_ingestion.py
├── live_nav_fetch.py
├── requirements.txt
├── README.md
└── .gitignore


## Project Status

The project includes data ingestion, data cleaning, SQLite database
integration, exploratory data analysis, performance analytics,
advanced analytics, and an interactive Power BI dashboard.

Final report and presentation documentation are pending.

## Author

**Navya Sree Kathula**

Developed as part of the Bluestock Mutual Fund Analytics Capstone Project.
