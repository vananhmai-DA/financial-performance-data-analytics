
-- Explore available financial metrics and their year coverage

SELECT
    'Profit & Loss' AS financial_statement,
    standard_metric,
    COUNT(DISTINCT year) AS years_available,
    MIN(year) AS first_year,
    MAX(year) AS last_year
FROM financial.profit_and_loss
GROUP BY standard_metric

UNION ALL

SELECT
    'Balance Sheet',
    standard_metric,
    COUNT(DISTINCT year),
    MIN(year),
    MAX(year)
FROM financial.balance_sheet
GROUP BY standard_metric

UNION ALL

SELECT
    'Cash Flow',
    standard_metric,
    COUNT(DISTINCT year),
    MIN(year),
    MAX(year)
FROM financial.cash_flow
GROUP BY standard_metric

ORDER BY financial_statement, standard_metric;


-- Inspect profitability KPI units and sample values

SELECT
    standard_metric,
    unit,
    MIN(selected_value) AS minimum_value,
    MAX(selected_value) AS maximum_value,
    COUNT(*) AS records
FROM financial.profit_and_loss
WHERE standard_metric IN (
    'revenue',
    'ebit',
    'ebitda',
    'ebit_margin',
    'profit_before_tax',
    'consolidated_net_profit',
    'effective_tax_rate'
)
GROUP BY standard_metric, unit
ORDER BY standard_metric;
