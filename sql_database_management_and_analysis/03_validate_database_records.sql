
-- Check record counts before and after loading financial data

SELECT
    'profit_and_loss' AS table_name,
    COUNT(*) AS record_count
FROM financial.profit_and_loss

UNION ALL

SELECT
    'balance_sheet' AS table_name,
    COUNT(*) AS record_count
FROM financial.balance_sheet

UNION ALL

SELECT
    'cash_flow' AS table_name,
    COUNT(*) AS record_count
FROM financial.cash_flow;


-- Validate metadata record counts

SELECT
    'pl_data_dictionary' AS table_name,
    COUNT(*) AS actual_records,
    21 AS expected_records,
    COUNT(*) = 21 AS validation_passed
FROM metadata.pl_data_dictionary

UNION ALL

SELECT 'bs_data_dictionary', COUNT(*), 48, COUNT(*) = 48
FROM metadata.bs_data_dictionary

UNION ALL

SELECT 'cf_data_dictionary', COUNT(*), 13, COUNT(*) = 13
FROM metadata.cf_data_dictionary;


-- Validate audit record counts

SELECT
    'bs_financial_validation_results' AS table_name,
    COUNT(*) AS actual_records,
    24 AS expected_records,
    COUNT(*) = 24 AS validation_passed
FROM audit.bs_financial_validation_results

UNION ALL

SELECT 'bs_fy2022_adjustment_audit', COUNT(*), 25, COUNT(*) = 25
FROM audit.bs_fy2022_adjustment_audit

UNION ALL

SELECT 'bs_source_reconciliation_2020_2025', COUNT(*), 172, COUNT(*) = 172
FROM audit.bs_source_reconciliation_2020_2025

UNION ALL

SELECT 'cf_financial_validation_results', COUNT(*), 18, COUNT(*) = 18
FROM audit.cf_financial_validation_results

UNION ALL

SELECT 'cf_source_reconciliation_2020_2025', COUNT(*), 56, COUNT(*) = 56
FROM audit.cf_source_reconciliation_2020_2025

UNION ALL

SELECT 'cross_statement_validation_2020_2025', COUNT(*), 18, COUNT(*) = 18
FROM audit.cross_statement_validation_2020_2025

UNION ALL

SELECT 'financial_validation_results', COUNT(*), 6, COUNT(*) = 6
FROM audit.financial_validation_results

UNION ALL

SELECT 'pl_metric_naming_audit', COUNT(*), 10, COUNT(*) = 10
FROM audit.pl_metric_naming_audit

UNION ALL

SELECT 'pl_source_reconciliation', COUNT(*), 83, COUNT(*) = 83
FROM audit.pl_source_reconciliation;
