
-- Inspect annual cash flow components and audit status

SELECT
    year,
    standard_metric,
    selected_value,
    unit,
    verification_status
FROM financial.cash_flow
WHERE standard_metric IN (
    'ebit',
    'operating_cf_before_wc',
    'changes_in_working_capital',
    'operating_cf_after_wc',
    'net_capex',
    'net_cash_for_leases',
    'net_interest',
    'net_ma',
    'free_cash_flow'
)
ORDER BY year, standard_metric;

-- Test the free cash flow reconciliation formula

WITH annual_cash_flow AS (
    SELECT
        year,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'operating_cf_after_wc'
        ) AS operating_cf_after_wc,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'net_capex'
        ) AS net_capex,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'net_cash_for_leases'
        ) AS net_cash_for_leases,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'net_interest'
        ) AS net_interest,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'net_ma'
        ) AS net_ma,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'free_cash_flow'
        ) AS reported_fcf
    FROM financial.cash_flow
    GROUP BY year
),
fcf_reconciliation AS (
    SELECT
        year,
        reported_fcf,
        operating_cf_after_wc
            + net_capex
            + net_cash_for_leases
            + net_interest
            + net_ma AS reconstructed_fcf
    FROM annual_cash_flow
)
SELECT
    year,
    ROUND(reported_fcf, 4) AS reported_fcf,
    ROUND(reconstructed_fcf, 4) AS reconstructed_fcf,
    ROUND(
        reconstructed_fcf - reported_fcf, 4
    ) AS reconciliation_difference,
    ABS(reconstructed_fcf - reported_fcf) <= 0.01
        AS validation_passed
FROM fcf_reconciliation
ORDER BY year;

-- Analyze cash flow performance and cash conversion

WITH annual_cash_flow AS (
    SELECT
        year,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'operating_cf_after_wc'
        ) AS operating_cf_after_wc,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'free_cash_flow'
        ) AS free_cash_flow,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'net_capex'
        ) AS net_capex,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'ebit'
        ) AS ebit
    FROM financial.cash_flow
    GROUP BY year
),
annual_revenue AS (
    SELECT
        year,
        selected_value AS revenue
    FROM financial.profit_and_loss
    WHERE standard_metric = 'revenue'
),
cash_flow_metrics AS (
    SELECT
        c.year,
        c.free_cash_flow,
        c.operating_cf_after_wc,
        c.net_capex,
        c.ebit,
        r.revenue,
        LAG(c.free_cash_flow) OVER (
            ORDER BY c.year
        ) AS previous_year_fcf
    FROM annual_cash_flow c
    JOIN annual_revenue r
        ON c.year = r.year
)
SELECT
    year,
    ROUND(free_cash_flow, 2) AS fcf_eur_m,
    ROUND(operating_cf_after_wc, 2) AS operating_cf_eur_m,
    ROUND(100 * free_cash_flow / NULLIF(revenue, 0), 2)
        AS fcf_margin_pct,
    ROUND(100 * free_cash_flow / NULLIF(ebit, 0), 2)
        AS fcf_to_ebit_pct,
    ROUND(
        100 * (free_cash_flow - previous_year_fcf)
        / NULLIF(previous_year_fcf, 0), 2
    ) AS fcf_yoy_growth_pct
FROM cash_flow_metrics
ORDER BY year;

-- Analyze FY2024-FY2025 Free Cash Flow movements

WITH cash_flow_components AS (
    SELECT
        standard_metric,
        MAX(selected_value) FILTER (
            WHERE year = 2024
        ) AS value_2024,
        MAX(selected_value) FILTER (
            WHERE year = 2025
        ) AS value_2025,
        MAX(verification_status) FILTER (
            WHERE year = 2024
        ) AS audit_status_2024
    FROM financial.cash_flow
    WHERE year IN (2024, 2025)
      AND standard_metric IN (
          'operating_cf_after_wc',
          'net_capex',
          'net_cash_for_leases',
          'net_interest',
          'net_ma',
          'free_cash_flow'
      )
    GROUP BY standard_metric
)
SELECT
    standard_metric,
    ROUND(value_2024, 2) AS value_2024_eur_m,
    ROUND(value_2025, 2) AS value_2025_eur_m,
    ROUND(value_2025 - value_2024, 2) AS change_eur_m,
    audit_status_2024
FROM cash_flow_components
ORDER BY standard_metric;

-- Reconcile FY2024-FY2025 Free Cash Flow movement

WITH annual_cash_flow AS (
    SELECT
        year,
        SUM(selected_value) FILTER (
            WHERE standard_metric IN (
                'operating_cf_after_wc',
                'net_capex',
                'net_cash_for_leases',
                'net_interest',
                'net_ma'
            )
        ) AS reconstructed_fcf,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'free_cash_flow'
        ) AS reported_fcf
    FROM financial.cash_flow
    WHERE year IN (2024, 2025)
    GROUP BY year
),
fcf_bridge AS (
    SELECT
        MAX(reconstructed_fcf) FILTER (
            WHERE year = 2025
        ) - MAX(reconstructed_fcf) FILTER (
            WHERE year = 2024
        ) AS reconstructed_fcf_change,
        MAX(reported_fcf) FILTER (
            WHERE year = 2025
        ) - MAX(reported_fcf) FILTER (
            WHERE year = 2024
        ) AS reported_fcf_change
    FROM annual_cash_flow
)
SELECT
    ROUND(reconstructed_fcf_change, 4)
        AS reconstructed_fcf_change,
    ROUND(reported_fcf_change, 4)
        AS reported_fcf_change,
    ROUND(
        reconstructed_fcf_change - reported_fcf_change, 4
    ) AS reconciliation_difference,
    ABS(reconstructed_fcf_change - reported_fcf_change) <= 0.01
        AS validation_passed
FROM fcf_bridge;
