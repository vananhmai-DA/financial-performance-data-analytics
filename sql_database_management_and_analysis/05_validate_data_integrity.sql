
-- Check financial data integrity

WITH financial_checks AS (
    SELECT
        'profit_and_loss' AS statement,
        COUNT(*) AS total_records,
        COUNT(*) - COUNT(DISTINCT (year, standard_metric)) AS duplicate_keys,
        COUNT(*) FILTER (WHERE selected_value IS NULL) AS missing_values
    FROM financial.profit_and_loss

    UNION ALL

    SELECT
        'balance_sheet',
        COUNT(*),
        COUNT(*) - COUNT(DISTINCT (year, standard_metric)),
        COUNT(*) FILTER (WHERE selected_value IS NULL)
    FROM financial.balance_sheet

    UNION ALL

    SELECT
        'cash_flow',
        COUNT(*),
        COUNT(*) - COUNT(DISTINCT (year, standard_metric)),
        COUNT(*) FILTER (WHERE selected_value IS NULL)
    FROM financial.cash_flow
)
SELECT
    *,
    (duplicate_keys = 0 AND missing_values = 0) AS validation_passed
FROM financial_checks;


-- Check financial KPI coverage in metadata

SELECT
    'profit_and_loss' AS statement,
    COUNT(DISTINCT f.standard_metric) AS total_kpis,
    COUNT(DISTINCT f.standard_metric) FILTER (
        WHERE m.standard_metric IS NULL
    ) AS missing_metadata_kpis
FROM financial.profit_and_loss f
LEFT JOIN metadata.pl_data_dictionary m
    ON f.standard_metric = m.standard_metric

UNION ALL

SELECT
    'balance_sheet',
    COUNT(DISTINCT f.standard_metric),
    COUNT(DISTINCT f.standard_metric) FILTER (
        WHERE m.standard_metric IS NULL
    )
FROM financial.balance_sheet f
LEFT JOIN metadata.bs_data_dictionary m
    ON f.standard_metric = m.standard_metric

UNION ALL

SELECT
    'cash_flow',
    COUNT(DISTINCT f.standard_metric),
    COUNT(DISTINCT f.standard_metric) FILTER (
        WHERE m.standard_metric IS NULL
    )
FROM financial.cash_flow f
LEFT JOIN metadata.cf_data_dictionary m
    ON f.standard_metric = m.standard_metric;

-- Summarize financial verification statuses

SELECT
    'profit_and_loss' AS statement,
    COALESCE(verification_status, 'NOT_SPECIFIED') AS verification_status,
    COUNT(*) AS record_count
FROM financial.profit_and_loss
GROUP BY COALESCE(verification_status, 'NOT_SPECIFIED')

UNION ALL

SELECT
    'balance_sheet',
    COALESCE(verification_status, 'NOT_SPECIFIED'),
    COUNT(*)
FROM financial.balance_sheet
GROUP BY COALESCE(verification_status, 'NOT_SPECIFIED')

UNION ALL

SELECT
    'cash_flow',
    COALESCE(verification_status, 'NOT_SPECIFIED'),
    COUNT(*)
FROM financial.cash_flow
GROUP BY COALESCE(verification_status, 'NOT_SPECIFIED')

ORDER BY statement, verification_status;


-- Review unresolved financial observations

SELECT
    'balance_sheet' AS statement,
    year,
    standard_metric,
    selected_value,
    verification_status,
    reason_detail
FROM financial.balance_sheet
WHERE verification_status = 'PENDING_CAUSE_CONFIRMATION'

UNION ALL

SELECT
    'cash_flow',
    year,
    standard_metric,
    selected_value,
    verification_status,
    reason_detail
FROM financial.cash_flow
WHERE verification_status = 'PENDING_CAUSE_CONFIRMATION'

ORDER BY statement, year, standard_metric;


-- Summarize cross-statement comparison outcomes

SELECT
    comparison_status,
    COUNT(*) AS total_comparisons,
    COUNT(*) FILTER (WHERE validation_passed IS TRUE) AS passed_checks,
    COUNT(*) FILTER (WHERE validation_passed IS NULL) AS not_concluded_checks
FROM audit.cross_statement_validation_2020_2025
GROUP BY comparison_status
ORDER BY comparison_status;


-- Investigate unresolved Profit & Loss observations

SELECT
    year,
    standard_metric,
    metric_original,
    selected_value,
    unit,
    selected_source,
    source_year,
    verification_status,
    difference_type
FROM financial.profit_and_loss
WHERE verification_status = 'PENDING_CAUSE_CONFIRMATION'
ORDER BY year, standard_metric;
