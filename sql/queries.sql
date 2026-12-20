
-- ============================================================
-- BLUESTOCK MUTUAL FUND ANALYTICS
-- DAY 2: 10 ANALYTICAL SQL QUERIES
-- ============================================================


-- 1. TOP 5 FUNDS BY AUM
-- Uses the latest performance record for each fund.

WITH latest_performance AS (
    SELECT *,
           ROW_NUMBER() OVER (
               PARTITION BY fund_key
               ORDER BY date_key DESC
           ) AS rn
    FROM fact_performance
)
SELECT
    f.scheme_name,
    f.fund_house,
    p.aum_crore
FROM latest_performance p
JOIN dim_fund f
    ON p.fund_key = f.fund_key
WHERE p.rn = 1
ORDER BY p.aum_crore DESC
LIMIT 5;


-- 2. AVERAGE NAV PER MONTH

SELECT
    d.year,
    d.month,
    d.month_name,
    ROUND(AVG(n.nav), 2) AS average_nav
FROM fact_nav n
JOIN dim_date d
    ON n.date_key = d.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;


-- 3. SIP YEAR-ON-YEAR GROWTH

SELECT
    month,
    sip_inflow_crore,
    yoy_growth_pct
FROM monthly_sip_inflows
ORDER BY month;


-- 4. TOTAL TRANSACTIONS BY STATE

SELECT
    state,
    COUNT(*) AS total_transactions,
    ROUND(SUM(amount_inr), 2) AS total_amount_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_transactions DESC;


-- 5. FUNDS WITH EXPENSE RATIO BELOW 1%

SELECT
    scheme_name,
    fund_house,
    category,
    expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1
ORDER BY expense_ratio_pct ASC;


-- 6. TRANSACTIONS BY TYPE

SELECT
    transaction_type,
    COUNT(*) AS transaction_count,
    ROUND(SUM(amount_inr), 2) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_amount_inr
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount_inr DESC;


-- 7. MONTHLY CATEGORY-WISE INFLOWS

SELECT
    month,
    category,
    ROUND(net_inflow_crore, 2) AS net_inflow_crore
FROM category_inflows
ORDER BY month, net_inflow_crore DESC;


-- 8. LATEST AUM BY FUND HOUSE

WITH latest_aum AS (
    SELECT *,
           ROW_NUMBER() OVER (
               PARTITION BY fund_house
               ORDER BY date DESC
           ) AS rn
    FROM aum_by_fund_house
)
SELECT
    fund_house,
    date,
    aum_crore,
    aum_lakh_crore,
    num_schemes
FROM latest_aum
WHERE rn = 1
ORDER BY aum_crore DESC;


-- 9. TOP 10 STOCK HOLDINGS BY MARKET VALUE

SELECT
    stock_name,
    stock_symbol,
    sector,
    ROUND(SUM(market_value_cr), 2) AS total_market_value_cr
FROM portfolio_holdings
GROUP BY stock_name, stock_symbol, sector
ORDER BY total_market_value_cr DESC
LIMIT 10;


-- 10. CATEGORY-WISE FUND PERFORMANCE

WITH latest_performance AS (
    SELECT *,
           ROW_NUMBER() OVER (
               PARTITION BY fund_key
               ORDER BY date_key DESC
           ) AS rn
    FROM fact_performance
)
SELECT
    f.category,
    COUNT(*) AS total_funds,
    ROUND(AVG(p.return_1yr_pct), 2) AS avg_1yr_return_pct,
    ROUND(AVG(p.return_3yr_pct), 2) AS avg_3yr_return_pct,
    ROUND(AVG(p.sharpe_ratio), 2) AS avg_sharpe_ratio
FROM latest_performance p
JOIN dim_fund f
    ON p.fund_key = f.fund_key
WHERE p.rn = 1
GROUP BY f.category
ORDER BY avg_3yr_return_pct DESC;
