
-- Analyze DHL Group annual revenue growth

WITH annual_revenue AS (
    SELECT
        year,
        selected_value AS revenue_eur_million,
        LAG(selected_value) OVER (
            ORDER BY year
        ) AS previous_year_revenue
    FROM financial.profit_and_loss
    WHERE standard_metric = 'revenue'
),
revenue_growth AS (
    SELECT
        year,
        revenue_eur_million,
        previous_year_revenue,
        ROUND(
            100.0 * (
                revenue_eur_million - previous_year_revenue
            ) / NULLIF(previous_year_revenue, 0),
            2
        ) AS revenue_yoy_growth_pct
    FROM annual_revenue
)
SELECT
    year,
    revenue_eur_million,
    revenue_yoy_growth_pct
FROM revenue_growth
ORDER BY year;


-- Calculate revenue CAGR from 2020 to 2025

WITH revenue_endpoints AS (
    SELECT
        MAX(selected_value) FILTER (
            WHERE year = 2020
        ) AS beginning_revenue,
        MAX(selected_value) FILTER (
            WHERE year = 2025
        ) AS ending_revenue
    FROM financial.profit_and_loss
    WHERE standard_metric = 'revenue'
)
SELECT
    beginning_revenue,
    ending_revenue,
    ROUND(
        100.0 * (
            POWER(ending_revenue / beginning_revenue, 1.0 / 5) - 1
        ),
        2
    ) AS revenue_cagr_pct
FROM revenue_endpoints;
