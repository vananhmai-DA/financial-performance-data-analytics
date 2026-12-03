
-- Inspect capital efficiency and leverage metrics

SELECT
    year,
    standard_metric,
    selected_value,
    unit,
    verification_status
FROM financial.balance_sheet
WHERE standard_metric IN (
    'total_assets',
    'equity',
    'equity_attributable_to_dpag_shareholders',
    'equity_ratio',
    'net_gearing',
    'net_debt_to_ebitda'
)
ORDER BY year, standard_metric;

-- Calculate asset turnover, ROA and ROE using
-- average beginning-of-year and end-of-year balances

WITH annual_balance_sheet AS (
    SELECT
        year,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'total_assets'
        ) AS total_assets,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'equity'
        ) AS total_equity
    FROM financial.balance_sheet
    GROUP BY year
),
average_balances AS (
    SELECT
        year,
        total_assets,
        total_equity,
        (
            total_assets
            + LAG(total_assets) OVER (ORDER BY year)
        ) / 2.0 AS average_total_assets,
        (
            total_equity
            + LAG(total_equity) OVER (ORDER BY year)
        ) / 2.0 AS average_total_equity
    FROM annual_balance_sheet
),
annual_profit_and_loss AS (
    SELECT
        year,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'revenue'
        ) AS revenue,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'consolidated_net_profit'
        ) AS consolidated_net_profit
    FROM financial.profit_and_loss
    GROUP BY year
)
SELECT
    b.year,
    ROUND(b.average_total_assets, 2)
        AS average_assets_eur_m,
    ROUND(b.average_total_equity, 2)
        AS average_equity_eur_m,
    ROUND(
        p.revenue / NULLIF(b.average_total_assets, 0),
        3
    ) AS asset_turnover,
    ROUND(
        100 * p.consolidated_net_profit
        / NULLIF(b.average_total_assets, 0),
        2
    ) AS roa_pct,
    ROUND(
        100 * p.consolidated_net_profit
        / NULLIF(b.average_total_equity, 0),
        2
    ) AS roe_pct
FROM average_balances b
JOIN annual_profit_and_loss p
    ON b.year = p.year
ORDER BY b.year;

-- Analyze capital structure and financial leverage
-- Validate reported equity ratio against balance sheet values

WITH annual_capital_structure AS (
    SELECT
        year,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'total_assets'
        ) AS total_assets,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'equity'
        ) AS total_equity,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'equity_ratio'
        ) AS reported_equity_ratio,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'net_gearing'
        ) AS net_gearing,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'net_debt_to_ebitda'
        ) AS net_debt_to_ebitda
    FROM financial.balance_sheet
    GROUP BY year
),
capital_structure_ratios AS (
    SELECT
        year,
        100.0 * total_equity / NULLIF(total_assets, 0)
            AS calculated_equity_ratio_pct,
        100.0 * reported_equity_ratio
            AS reported_equity_ratio_pct,
        100.0 * net_gearing AS net_gearing_pct,
        net_debt_to_ebitda
    FROM annual_capital_structure
)
SELECT
    year,
    ROUND(calculated_equity_ratio_pct, 2)
        AS calculated_equity_ratio_pct,
    ROUND(reported_equity_ratio_pct, 2)
        AS reported_equity_ratio_pct,
    ROUND(
        calculated_equity_ratio_pct
        - reported_equity_ratio_pct, 4
    ) AS equity_ratio_difference_pp,
    ROUND(net_gearing_pct, 2)
        AS net_gearing_pct,
    ROUND(net_debt_to_ebitda, 2)
        AS net_debt_to_ebitda_x
FROM capital_structure_ratios
ORDER BY year;
