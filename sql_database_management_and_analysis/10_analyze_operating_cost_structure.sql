
-- Inspect operating cost values and sign conventions

SELECT
    year,
    standard_metric,
    selected_value,
    unit,
    verification_status
FROM financial.profit_and_loss
WHERE standard_metric IN (
    'revenue',
    'purchased_goods_services',
    'staff_costs',
    'other_operating_expenses',
    'other_operating_income',
    'ebit'
)
ORDER BY year, standard_metric;

-- Analyze operating cost ratios and year-over-year changes

WITH annual_costs AS (
    SELECT
        year,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'revenue'
        ) AS revenue,
        -MAX(selected_value) FILTER (
            WHERE standard_metric = 'purchased_goods_services'
        ) AS purchased_services_cost,
        -MAX(selected_value) FILTER (
            WHERE standard_metric = 'staff_costs'
        ) AS staff_cost,
        -MAX(selected_value) FILTER (
            WHERE standard_metric = 'other_operating_expenses'
        ) AS other_operating_cost
    FROM financial.profit_and_loss
    GROUP BY year
),
cost_ratios AS (
    SELECT
        year,
        revenue,
        purchased_services_cost,
        staff_cost,
        other_operating_cost,
        ROUND(
            100 * purchased_services_cost / NULLIF(revenue, 0), 2
        ) AS purchased_services_ratio_pct,
        ROUND(
            100 * staff_cost / NULLIF(revenue, 0), 2
        ) AS staff_cost_ratio_pct,
        ROUND(
            100 * other_operating_cost / NULLIF(revenue, 0), 2
        ) AS other_operating_cost_ratio_pct,
        ROUND(
            100 * (
                purchased_services_cost + staff_cost + other_operating_cost
            ) / NULLIF(revenue, 0), 2
        ) AS selected_cost_ratio_pct,
        ROUND(
            100 * (
                purchased_services_cost
                - LAG(purchased_services_cost) OVER (ORDER BY year)
            ) / NULLIF(
                LAG(purchased_services_cost) OVER (ORDER BY year), 0
            ),
            2
        ) AS purchased_services_yoy_pct
    FROM annual_costs
)
SELECT *
FROM cost_ratios
ORDER BY year;

-- Compare all Profit & Loss components between FY2024 and FY2025

WITH annual_components AS (
    SELECT
        standard_metric,
        MAX(selected_value) FILTER (
            WHERE year = 2024
        ) AS value_2024,
        MAX(selected_value) FILTER (
            WHERE year = 2025
        ) AS value_2025
    FROM financial.profit_and_loss
    WHERE year IN (2024, 2025)
      AND standard_metric IN (
          'revenue',
          'inventory_changes_capitalised_work',
          'other_operating_income',
          'purchased_goods_services',
          'staff_costs',
          'depreciation_amortization_impairment',
          'other_operating_expenses',
          'equity_method_income',
          'ebit'
      )
    GROUP BY standard_metric
)
SELECT
    standard_metric,
    ROUND(value_2024, 2) AS value_2024_eur_m,
    ROUND(value_2025, 2) AS value_2025_eur_m,
    ROUND(value_2025 - value_2024, 2) AS change_eur_m
FROM annual_components
ORDER BY standard_metric;

-- Reconcile the FY2024-FY2025 EBIT movement

WITH annual_components AS (
    SELECT
        year,
        SUM(selected_value) FILTER (
            WHERE standard_metric IN (
                'revenue',
                'inventory_changes_capitalised_work',
                'other_operating_income',
                'purchased_goods_services',
                'staff_costs',
                'depreciation_amortization_impairment',
                'other_operating_expenses',
                'equity_method_income'
            )
        ) AS reconstructed_ebit,
        MAX(selected_value) FILTER (
            WHERE standard_metric = 'ebit'
        ) AS reported_ebit
    FROM financial.profit_and_loss
    WHERE year IN (2024, 2025)
    GROUP BY year
),
ebit_bridge AS (
    SELECT
        MAX(reconstructed_ebit) FILTER (
            WHERE year = 2025
        ) - MAX(reconstructed_ebit) FILTER (
            WHERE year = 2024
        ) AS reconstructed_ebit_change,
        MAX(reported_ebit) FILTER (
            WHERE year = 2025
        ) - MAX(reported_ebit) FILTER (
            WHERE year = 2024
        ) AS reported_ebit_change
    FROM annual_components
)
SELECT
    ROUND(reconstructed_ebit_change, 4)
        AS reconstructed_ebit_change,
    ROUND(reported_ebit_change, 4)
        AS reported_ebit_change,
    ROUND(
        reconstructed_ebit_change - reported_ebit_change, 4
    ) AS reconciliation_difference,
    ABS(reconstructed_ebit_change - reported_ebit_change) <= 0.01
        AS validation_passed
FROM ebit_bridge;
