
-- Consolidate unresolved financial observations

WITH unresolved_observations AS (
    SELECT
        'Profit & Loss' AS financial_statement,
        year,
        standard_metric,
        selected_value,
        unit,
        selected_source,
        source_year,
        verification_status,
        difference_type AS issue_type
    FROM financial.profit_and_loss
    WHERE verification_status = 'PENDING_CAUSE_CONFIRMATION'

    UNION ALL

    SELECT
        'Balance Sheet',
        year,
        standard_metric,
        selected_value,
        unit,
        selected_source,
        source_year,
        verification_status,
        reason AS issue_type
    FROM financial.balance_sheet
    WHERE verification_status = 'PENDING_CAUSE_CONFIRMATION'

    UNION ALL

    SELECT
        'Cash Flow',
        year,
        standard_metric,
        selected_value,
        unit,
        selected_source,
        source_year,
        verification_status,
        reason AS issue_type
    FROM financial.cash_flow
    WHERE verification_status = 'PENDING_CAUSE_CONFIRMATION'
)
SELECT
    financial_statement,
    year,
    standard_metric,
    selected_value,
    unit,
    source_year,
    verification_status,
    issue_type
FROM unresolved_observations
ORDER BY financial_statement, year, standard_metric;


-- Validate source traceability across financial statements

WITH source_checks AS (
    SELECT
        'Profit & Loss' AS financial_statement,
        COUNT(*) AS total_records,
        COUNT(*) FILTER (
            WHERE selected_source IS NULL OR TRIM(selected_source) = ''
        ) AS missing_source,
        COUNT(*) FILTER (
            WHERE source_year IS NULL
        ) AS missing_source_year,
        COUNT(*) FILTER (
            WHERE verification_status IS NULL
        ) AS missing_verification_status
    FROM financial.profit_and_loss

    UNION ALL

    SELECT
        'Balance Sheet',
        COUNT(*),
        COUNT(*) FILTER (
            WHERE selected_source IS NULL OR TRIM(selected_source) = ''
        ),
        COUNT(*) FILTER (
            WHERE source_year IS NULL
        ),
        COUNT(*) FILTER (
            WHERE verification_status IS NULL
        )
    FROM financial.balance_sheet

    UNION ALL

    SELECT
        'Cash Flow',
        COUNT(*),
        COUNT(*) FILTER (
            WHERE selected_source IS NULL OR TRIM(selected_source) = ''
        ),
        COUNT(*) FILTER (
            WHERE source_year IS NULL
        ),
        COUNT(*) FILTER (
            WHERE verification_status IS NULL
        )
    FROM financial.cash_flow
)
SELECT
    *,
    missing_source = 0
    AND missing_source_year = 0 AS source_traceability_passed
FROM source_checks;
