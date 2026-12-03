
-- Analyze annual profitability and operating margins

WITH annual_profitability AS (
    SELECT
        year,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'revenue'
        ) AS revenue,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'ebit'
        ) AS ebit,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'ebitda'
        ) AS ebitda,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'ebit_margin'
        ) AS reported_ebit_margin,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'consolidated_net_profit'
        ) AS net_profit
    FROM financial.profit_and_loss
    GROUP BY year
),
profitability_ratios AS (
    SELECT
        year,
        revenue,
        ebit,
        ebitda,
        net_profit,
        ROUND(100 * ebit / NULLIF(revenue, 0), 2)
            AS calculated_ebit_margin_pct,
        ROUND(100 * reported_ebit_margin, 2)
            AS reported_ebit_margin_pct,
        ROUND(100 * ebitda / NULLIF(revenue, 0), 2)
            AS ebitda_margin_pct,
        ROUND(100 * net_profit / NULLIF(revenue, 0), 2)
            AS net_profit_margin_pct
    FROM annual_profitability
)
SELECT *
FROM profitability_ratios
ORDER BY year;


-- Compare reported and calculated EBIT margins

WITH annual_metrics AS (
    SELECT
        year,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'revenue'
        ) AS revenue,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'ebit'
        ) AS ebit,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'ebit_margin'
        ) AS reported_margin
    FROM financial.profit_and_loss
    GROUP BY year
),
margin_comparison AS (
    SELECT
        year,
        100 * ebit / NULLIF(revenue, 0)
            AS calculated_margin_pct,
        100 * reported_margin
            AS reported_margin_pct
    FROM annual_metrics
)
SELECT
    year,
    ROUND(calculated_margin_pct, 4)
        AS calculated_margin_pct,
    ROUND(reported_margin_pct, 4)
        AS reported_margin_pct,
    ROUND(
        reported_margin_pct - calculated_margin_pct, 4
    ) AS difference_pp,
    ABS(reported_margin_pct - calculated_margin_pct) <= 0.05
        AS within_005pp_tolerance
FROM margin_comparison
ORDER BY year;
