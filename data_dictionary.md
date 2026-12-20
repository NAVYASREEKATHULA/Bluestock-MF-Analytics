

# Bluestock Mutual Fund Analytics

## Data Dictionary

### Project Overview

This document describes the database tables, column names, data types, business definitions, and source datasets used in the Bluestock Mutual Fund Analytics project.


Database: SQLite (`bluestock_mf.db`)



Total Tables: 10



---

## 1. dim_fund

**Description:** Stores mutual fund scheme master information.

**Source:** `01_fund_master.csv`


| Column | Data Type | Business Definition |

|---|---|---|

| fund_key | INTEGER | Unique identifier for each fund |

| amfi_code | INTEGER | AMFI scheme identification code |

| fund_house | TEXT | Mutual fund company name |

| scheme_name | TEXT | Full mutual fund scheme name |

| category | TEXT | Main fund category |

| sub_category | TEXT | Specific fund sub-category |

| plan | TEXT | Investment plan type |

| launch_date | TEXT | Fund launch date |

| benchmark | TEXT | Benchmark index |

| expense_ratio_pct | REAL | Annual expense ratio percentage |

| exit_load_pct | REAL | Exit load percentage |

| min_sip_amount | REAL | Minimum SIP investment amount |

| min_lumpsum_amount | REAL | Minimum lump-sum investment |

| fund_manager | TEXT | Fund manager name |

| risk_category | TEXT | Fund risk classification |

| sebi_category_code | TEXT | SEBI category code |



Primary Key: `fund_key`



---



## 2. dim_date



**Description:** Stores calendar information for time-based analysis.



**Source:** Generated from dataset dates.



| Column | Data Type | Business Definition |

|---|---|---|

| date_key | INTEGER | Unique date identifier in YYYYMMDD format |

| full_date | TEXT | Complete calendar date |

| year | INTEGER | Calendar year |

| month | INTEGER | Month number |

| day | INTEGER | Day of the month |

| quarter | INTEGER | Calendar quarter |

| month_name | TEXT | Name of the month |



Primary Key: `date_key`



---



## 3. fact_nav



**Description:** Stores historical Net Asset Value (NAV) records for mutual funds.



**Source:** `02_nav_history.csv`



| Column | Data Type | Business Definition |

|---|---|---|

| nav_id | INTEGER | Unique NAV record identifier |

| fund_key | INTEGER | Reference to the fund |

| date_key | INTEGER | Reference to the date |

| nav | REAL | Net Asset Value of the scheme |

| daily_return_pct | REAL | Daily NAV return percentage |



Primary Key: `nav_id`



Foreign Keys: `fund_key`, `date_key`



---



## 4. fact_transactions



**Description:** Stores investor mutual fund transactions.



**Source:** `08_investor_transactions.csv`



| Column | Data Type | Business Definition |

|---|---|---|

| transaction_id | INTEGER | Unique transaction identifier |

| investor_id | TEXT | Investor identification number |

| fund_key | INTEGER | Reference to the fund |

| date_key | INTEGER | Reference to the transaction date |

| transaction_type | TEXT | SIP, Lumpsum, or Redemption |

| amount_inr | REAL | Transaction amount in Indian Rupees |

| state | TEXT | Investor's state |

| city | TEXT | Investor's city |

| city_tier | TEXT | Classification of city |

| age_group | TEXT | Investor age group |

| gender | TEXT | Investor gender |

| annual_income_lakh | REAL | Annual income in lakh rupees |

| payment_mode | TEXT | Transaction payment method |

| kyc_status | TEXT | Investor KYC verification status |



Primary Key: `transaction_id`



Foreign Keys: `fund_key`, `date_key`



---



## 5. fact_performance



**Description:** Stores mutual fund performance and risk metrics.



**Source:** `07_scheme_performance.csv`



| Column | Data Type | Business Definition |

|---|---|---|

| performance_id | INTEGER | Unique performance record identifier |

| fund_key | INTEGER | Reference to the fund |

| date_key | INTEGER | Reference to the reporting date |

| return_1yr_pct | REAL | One-year return percentage |

| return_3yr_pct | REAL | Three-year return percentage |

| return_5yr_pct | REAL | Five-year return percentage |

| benchmark_3yr_pct | REAL | Three-year benchmark return |

| alpha | REAL | Excess return relative to benchmark |

| beta | REAL | Sensitivity to benchmark movements |

| sharpe_ratio | REAL | Risk-adjusted return measure |

| sortino_ratio | REAL | Downside-risk-adjusted return |

| std_dev_ann_pct | REAL | Annualized standard deviation |

| max_drawdown_pct | REAL | Maximum peak-to-trough decline |

| aum_crore | REAL | Assets under management in crore |

| expense_ratio_pct | REAL | Annual expense ratio percentage |

| morningstar_rating | REAL | Morningstar fund rating |

| risk_grade | TEXT | Fund risk grade |



Primary Key: `performance_id`



Foreign Keys: `fund_key`, `date_key`



---



## 6. aum_by_fund_house



**Description:** Stores assets under management for each fund house.



**Source:** `03_aum_by_fund_house.csv`



| Column | Data Type | Business Definition |

|---|---|---|

| date | TEXT | Reporting date |

| fund_house | TEXT | Mutual fund company |

| aum_lakh_crore | REAL | AUM in lakh crore |

| aum_crore | INTEGER | AUM in crore |

| num_schemes | INTEGER | Number of schemes managed |



---



## 7. monthly_sip_inflows



**Description:** Stores monthly Systematic Investment Plan (SIP) statistics.



**Source:** `04_monthly_sip_inflows.csv`



| Column | Data Type | Business Definition |

|---|---|---|

| month | TEXT | Reporting month |

| sip_inflow_crore | INTEGER | Monthly SIP inflow in crore |

| active_sip_accounts_crore | REAL | Active SIP accounts in crore |

| new_sip_accounts_lakh | REAL | New SIP accounts in lakh |

| sip_aum_lakh_crore | REAL | SIP AUM in lakh crore |

| yoy_growth_pct | REAL | Year-on-year SIP growth percentage |



---



## 8. category_inflows



**Description:** Stores monthly net investment inflows by mutual fund category.



**Source:** `05_category_inflows.csv`



| Column | Data Type | Business Definition |

|---|---|---|

| month | TEXT | Reporting month |

| category | TEXT | Mutual fund category |

| net_inflow_crore | REAL | Net investment inflow in crore |



---



## 9. industry_folio_count



**Description:** Stores monthly mutual fund industry folio statistics.



**Source:** `06_industry_folio_count.csv`



| Column | Data Type | Business Definition |

|---|---|---|

| month | TEXT | Reporting month |

| total_folios_crore | REAL | Total folios in crore |

| equity_folios_crore | REAL | Equity folios in crore |

| debt_folios_crore | REAL | Debt folios in crore |

| hybrid_folios_crore | REAL | Hybrid folios in crore |

| others_folios_crore | REAL | Other category folios in crore |



---



## 10. portfolio_holdings



**Description:** Stores individual stock holdings within mutual fund portfolios.



**Source:** `09_portfolio_holdings.csv`



| Column | Data Type | Business Definition |

|---|---|---|

| amfi_code | INTEGER | AMFI scheme identification code |

| stock_symbol | TEXT | Stock market trading symbol |

| stock_name | TEXT | Company or stock name |

| sector | TEXT | Industry sector |

| weight_pct | REAL | Stock weight in portfolio percentage |

| market_value_cr | REAL | Market value in crore |

| current_price_inr | REAL | Current stock price in INR |

| portfolio_date | TEXT | Portfolio reporting date |



---



## Database Summary



| Metric | Value |

|---|---:|

| Total tables | 10 |

| Total records | 80,779 |

| Fund schemes | 40 |

| NAV records | 46,000 |

| Transaction records | 32,778 |



## Relationships



- `dim_fund` connects to `fact_nav` through `fund_key`.

- `dim_date` connects to `fact_nav` through `date_key`.

- `dim_fund` connects to `fact_transactions` through `fund_key`.

- `dim_date` connects to `fact_transactions` through `date_key`.

- `dim_fund` connects to `fact_performance` through `fund_key`.

- `dim_date` connects to `fact_performance` through `date_key`.

- `portfolio_holdings` can be associated with `dim_fund` using `amfi_code`.



---



**End of Data Dictionary**



