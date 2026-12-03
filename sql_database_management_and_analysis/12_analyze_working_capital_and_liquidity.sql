
-- Inspect working capital and liquidity components

SELECT
    year,
    standard_metric,
    selected_value,
    unit,
    verification_status
FROM financial.balance_sheet
WHERE standard_metric IN (
    'current_assets',
    'current_provisions_and_liabilities',
    'cash_and_cash_equivalents',
    'trade_receivables',
    'trade_payables',
    'inventories',
    'total_assets',
    'equity'
)
ORDER BY year, standard_metric;

-- Calculate working capital and liquidity ratios

WITH annual_balance_sheet AS (
    SELECT
        year,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'current_assets'
        ) AS current_assets,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'current_provisions_and_liabilities'
        ) AS current_liabilities,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'cash_and_cash_equivalents'
        ) AS cash_and_cash_equivalents,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'trade_receivables'
        ) AS trade_receivables,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'trade_payables'
        ) AS trade_payables,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'inventories'
        ) AS inventories
    FROM financial.balance_sheet
    GROUP BY year
)
SELECT
    year,
    ROUND(current_assets - current_liabilities, 2)
        AS net_working_capital_eur_m,
    ROUND(
        current_assets / NULLIF(current_liabilities, 0), 2
    ) AS current_ratio,
    ROUND(
        cash_and_cash_equivalents / NULLIF(current_liabilities, 0), 2
    ) AS cash_ratio,
    ROUND(
        trade_receivables + inventories - trade_payables, 2
    ) AS trade_working_capital_eur_m
FROM annual_balance_sheet
ORDER BY year;

-- Compare trade working capital movements with cash flow impact

WITH balance_sheet_wc AS (
    SELECT
        year,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'trade_receivables'
        )
        + MAX(selected_value) FILTER (
            WHERE standard_metric = 'inventories'
        )
        - MAX(selected_value) FILTER (
            WHERE standard_metric = 'trade_payables'
        ) AS trade_working_capital
    FROM financial.balance_sheet
    GROUP BY year
),
cash_flow_wc AS (
    SELECT
        year,
        selected_value AS working_capital_cash_flow
    FROM financial.cash_flow
    WHERE standard_metric = 'changes_in_working_capital'
),
working_capital_comparison AS (
    SELECT
        b.year,
        b.trade_working_capital,
        b.trade_working_capital - LAG(b.trade_working_capital)
            OVER (ORDER BY b.year) AS change_in_trade_wc,
        c.working_capital_cash_flow
    FROM balance_sheet_wc b
    JOIN cash_flow_wc c
        ON b.year = c.year
)
SELECT
    year,
    ROUND(trade_working_capital, 2)
        AS trade_wc_eur_m,
    ROUND(change_in_trade_wc, 2)
        AS trade_wc_change_eur_m,
    ROUND(working_capital_cash_flow, 2)
        AS wc_cash_flow_impact_eur_m,
    ROUND(
        working_capital_cash_flow + change_in_trade_wc,
        2
    ) AS difference_from_simple_inverse_eur_m
FROM working_capital_comparison
ORDER BY year;
