-- DHL Group Financial Analytics 2020-2025
-- 14_build_consolidated_financial_kpi_framework.sql
-- Consolidated KPI source, annual financial KPIs, FY-over-FY EBIT/FCF bridges,
-- KPI lineage, quality flags, and validation for Power BI.
-- Re-runnable; no UPDATE/DELETE/INSERT on financial, metadata or audit tables.
-- KPI percentages are stored as percentage values (e.g., 8.5 means 8.5%).
-- FY2020 YoY, bridge and average-balance metrics are NULL by design.
-- Revenue CAGR for 2020-2025 is a separate period-level KPI, not annual.
-- Precision fix: round only the two symmetric margin effects to 12 decimal places.
-- All other KPI formulas, source data, lineage and output column types remain unchanged.

BEGIN;

CREATE SCHEMA IF NOT EXISTS analytics;

CREATE OR REPLACE VIEW analytics.v_financial_metric_source AS
SELECT
    year AS fiscal_year,
    'profit_and_loss'::text AS statement,
    standard_metric AS metric_code,
    metric_original,
    selected_value AS metric_value,
    unit,
    selected_source,
    source_year,
    verification_status,
    NULL::text AS comparability_status,
    NULL::text AS comparability_note,
    NULL::text AS evidence_source,
    NULL::text AS evidence_url
FROM financial.profit_and_loss
UNION ALL
SELECT
    year AS fiscal_year,
    'balance_sheet'::text AS statement,
    standard_metric AS metric_code,
    metric_original,
    selected_value AS metric_value,
    unit,
    selected_source,
    source_year,
    verification_status,
    comparability_status,
    comparability_note,
    evidence_source,
    evidence_url
FROM financial.balance_sheet
UNION ALL
SELECT
    year AS fiscal_year,
    'cash_flow'::text AS statement,
    standard_metric AS metric_code,
    metric_original,
    selected_value AS metric_value,
    unit,
    selected_source,
    source_year,
    verification_status,
    comparability_status,
    comparability_note,
    evidence_source,
    evidence_url
FROM financial.cash_flow;

CREATE OR REPLACE VIEW analytics.v_financial_metric_quality AS
SELECT
    fiscal_year,
    statement,
    metric_code,
    metric_value,
    unit,
    selected_source,
    source_year,
    verification_status,
    CASE
        WHEN verification_status = 'PENDING_CAUSE_CONFIRMATION'
            THEN 'PENDING_REVIEW'
        WHEN verification_status = 'PRELIMINARY'
            THEN 'PRELIMINARY_SOURCE'
        WHEN NULLIF(BTRIM(verification_status), '') IS NULL
            THEN 'STATUS_NOT_RECORDED'
        WHEN verification_status = 'SINGLE_SOURCE_AVAILABLE'
            THEN 'SINGLE_SOURCE'
        ELSE 'STATUS_RECORDED'
    END AS quality_flag,
    comparability_status,
    comparability_note,
    evidence_source,
    evidence_url
FROM analytics.v_financial_metric_source;

-- Explicitly guard source cardinality: no MAX() masks duplicate year/metric keys.
CREATE OR REPLACE VIEW analytics.v_financial_metric_unique AS
SELECT
    fiscal_year, statement, metric_code,
    CASE WHEN COUNT(*) = 1 THEN MIN(metric_value) END AS metric_value,
    COUNT(*) AS source_record_count
FROM analytics.v_financial_metric_source
GROUP BY fiscal_year, statement, metric_code;

CREATE OR REPLACE VIEW analytics.v_kpi_annual_inputs AS
WITH annual AS (
    SELECT
        fiscal_year,
    MAX(metric_value) FILTER (WHERE statement = 'balance_sheet' AND metric_code = 'cash_and_cash_equivalents' AND source_record_count = 1) AS b_cash_and_cash_equivalents,
    MAX(metric_value) FILTER (WHERE statement = 'balance_sheet' AND metric_code = 'current_assets' AND source_record_count = 1) AS b_current_assets,
    MAX(metric_value) FILTER (WHERE statement = 'balance_sheet' AND metric_code = 'current_provisions_and_liabilities' AND source_record_count = 1) AS b_current_provisions_and_liabilities,
    MAX(metric_value) FILTER (WHERE statement = 'balance_sheet' AND metric_code = 'equity' AND source_record_count = 1) AS b_equity,
    MAX(metric_value) FILTER (WHERE statement = 'balance_sheet' AND metric_code = 'equity_ratio' AND source_record_count = 1) AS b_equity_ratio,
    MAX(metric_value) FILTER (WHERE statement = 'balance_sheet' AND metric_code = 'inventories' AND source_record_count = 1) AS b_inventories,
    MAX(metric_value) FILTER (WHERE statement = 'balance_sheet' AND metric_code = 'net_debt_to_ebitda' AND source_record_count = 1) AS b_net_debt_to_ebitda,
    MAX(metric_value) FILTER (WHERE statement = 'balance_sheet' AND metric_code = 'net_gearing' AND source_record_count = 1) AS b_net_gearing,
    MAX(metric_value) FILTER (WHERE statement = 'balance_sheet' AND metric_code = 'total_assets' AND source_record_count = 1) AS b_total_assets,
    MAX(metric_value) FILTER (WHERE statement = 'balance_sheet' AND metric_code = 'trade_payables' AND source_record_count = 1) AS b_trade_payables,
    MAX(metric_value) FILTER (WHERE statement = 'balance_sheet' AND metric_code = 'trade_receivables' AND source_record_count = 1) AS b_trade_receivables,
    MAX(metric_value) FILTER (WHERE statement = 'cash_flow' AND metric_code = 'changes_in_working_capital' AND source_record_count = 1) AS c_changes_in_working_capital,
    MAX(metric_value) FILTER (WHERE statement = 'cash_flow' AND metric_code = 'ebit' AND source_record_count = 1) AS c_ebit,
    MAX(metric_value) FILTER (WHERE statement = 'cash_flow' AND metric_code = 'free_cash_flow' AND source_record_count = 1) AS c_free_cash_flow,
    MAX(metric_value) FILTER (WHERE statement = 'cash_flow' AND metric_code = 'net_capex' AND source_record_count = 1) AS c_net_capex,
    MAX(metric_value) FILTER (WHERE statement = 'cash_flow' AND metric_code = 'net_cash_for_leases' AND source_record_count = 1) AS c_net_cash_for_leases,
    MAX(metric_value) FILTER (WHERE statement = 'cash_flow' AND metric_code = 'net_interest' AND source_record_count = 1) AS c_net_interest,
    MAX(metric_value) FILTER (WHERE statement = 'cash_flow' AND metric_code = 'net_ma' AND source_record_count = 1) AS c_net_ma,
    MAX(metric_value) FILTER (WHERE statement = 'cash_flow' AND metric_code = 'operating_cf_after_wc' AND source_record_count = 1) AS c_operating_cf_after_wc,
    MAX(metric_value) FILTER (WHERE statement = 'profit_and_loss' AND metric_code = 'consolidated_net_profit' AND source_record_count = 1) AS p_consolidated_net_profit,
    MAX(metric_value) FILTER (WHERE statement = 'profit_and_loss' AND metric_code = 'depreciation_amortization_impairment' AND source_record_count = 1) AS p_depreciation_amortization_impairment,
    MAX(metric_value) FILTER (WHERE statement = 'profit_and_loss' AND metric_code = 'ebit' AND source_record_count = 1) AS p_ebit,
    MAX(metric_value) FILTER (WHERE statement = 'profit_and_loss' AND metric_code = 'ebit_margin' AND source_record_count = 1) AS p_ebit_margin,
    MAX(metric_value) FILTER (WHERE statement = 'profit_and_loss' AND metric_code = 'ebitda' AND source_record_count = 1) AS p_ebitda,
    MAX(metric_value) FILTER (WHERE statement = 'profit_and_loss' AND metric_code = 'equity_method_income' AND source_record_count = 1) AS p_equity_method_income,
    MAX(metric_value) FILTER (WHERE statement = 'profit_and_loss' AND metric_code = 'inventory_changes_capitalised_work' AND source_record_count = 1) AS p_inventory_changes_capitalised_work,
    MAX(metric_value) FILTER (WHERE statement = 'profit_and_loss' AND metric_code = 'other_operating_expenses' AND source_record_count = 1) AS p_other_operating_expenses,
    MAX(metric_value) FILTER (WHERE statement = 'profit_and_loss' AND metric_code = 'other_operating_income' AND source_record_count = 1) AS p_other_operating_income,
    MAX(metric_value) FILTER (WHERE statement = 'profit_and_loss' AND metric_code = 'purchased_goods_services' AND source_record_count = 1) AS p_purchased_goods_services,
    MAX(metric_value) FILTER (WHERE statement = 'profit_and_loss' AND metric_code = 'revenue' AND source_record_count = 1) AS p_revenue,
    MAX(metric_value) FILTER (WHERE statement = 'profit_and_loss' AND metric_code = 'staff_costs' AND source_record_count = 1) AS p_staff_costs
    FROM analytics.v_financial_metric_unique
    GROUP BY fiscal_year
)
SELECT
    a.*,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.b_equity) OVER (ORDER BY a.fiscal_year) END AS prev_equity,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.b_inventories) OVER (ORDER BY a.fiscal_year) END AS prev_inventories,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.b_total_assets) OVER (ORDER BY a.fiscal_year) END AS prev_total_assets,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.b_trade_payables) OVER (ORDER BY a.fiscal_year) END AS prev_trade_payables,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.b_trade_receivables) OVER (ORDER BY a.fiscal_year) END AS prev_trade_receivables,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.c_free_cash_flow) OVER (ORDER BY a.fiscal_year) END AS prev_free_cash_flow,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.c_net_capex) OVER (ORDER BY a.fiscal_year) END AS prev_net_capex,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.c_net_cash_for_leases) OVER (ORDER BY a.fiscal_year) END AS prev_net_cash_for_leases,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.c_net_interest) OVER (ORDER BY a.fiscal_year) END AS prev_net_interest,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.c_net_ma) OVER (ORDER BY a.fiscal_year) END AS prev_net_ma,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.c_operating_cf_after_wc) OVER (ORDER BY a.fiscal_year) END AS prev_operating_cf_after_wc,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.p_depreciation_amortization_impairment) OVER (ORDER BY a.fiscal_year) END AS prev_depreciation_amortization_impairment,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.p_ebit) OVER (ORDER BY a.fiscal_year) END AS prev_ebit,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.p_equity_method_income) OVER (ORDER BY a.fiscal_year) END AS prev_equity_method_income,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.p_inventory_changes_capitalised_work) OVER (ORDER BY a.fiscal_year) END AS prev_inventory_changes_capitalised_work,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.p_other_operating_expenses) OVER (ORDER BY a.fiscal_year) END AS prev_other_operating_expenses,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.p_other_operating_income) OVER (ORDER BY a.fiscal_year) END AS prev_other_operating_income,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.p_purchased_goods_services) OVER (ORDER BY a.fiscal_year) END AS prev_purchased_goods_services,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.p_revenue) OVER (ORDER BY a.fiscal_year) END AS prev_revenue,
    CASE WHEN a.fiscal_year - LAG(a.fiscal_year) OVER (ORDER BY a.fiscal_year) = 1 THEN LAG(a.p_staff_costs) OVER (ORDER BY a.fiscal_year) END AS prev_staff_costs
FROM annual a;

CREATE OR REPLACE VIEW analytics.v_kpi_catalog AS
SELECT * FROM (VALUES
    ('revenue', 'Revenue', 'REVENUE', 'EUR million'),
    ('revenue_yoy_growth_pct', 'Revenue YoY Growth', 'REVENUE', '%'),
    ('ebit', 'EBIT', 'PROFITABILITY', 'EUR million'),
    ('ebitda', 'EBITDA', 'PROFITABILITY', 'EUR million'),
    ('consolidated_net_profit', 'Consolidated Net Profit', 'PROFITABILITY', 'EUR million'),
    ('ebit_margin_pct', 'Calculated EBIT Margin', 'PROFITABILITY', '%'),
    ('reported_ebit_margin_pct', 'Reported EBIT Margin', 'PROFITABILITY', '%'),
    ('ebit_margin_difference_pp', 'EBIT Margin Difference (Calculated - Reported)', 'PROFITABILITY', 'pp'),
    ('ebitda_margin_pct', 'EBITDA Margin', 'PROFITABILITY', '%'),
    ('net_profit_margin_pct', 'Net Profit Margin', 'PROFITABILITY', '%'),
    ('ebit_yoy_growth_pct', 'EBIT YoY Growth', 'PROFITABILITY', '%'),
    ('ebit_margin_yoy_change_pp', 'EBIT Margin YoY Change', 'PROFITABILITY', 'pp'),
    ('ebit_margin_ebit_effect_pp', 'EBIT Margin: EBIT Effect', 'PROFITABILITY', 'pp'),
    ('ebit_margin_revenue_effect_pp', 'EBIT Margin: Revenue Effect', 'PROFITABILITY', 'pp'),
    ('profit_conversion_ratio_pct', 'Net Profit / EBIT', 'PROFITABILITY', '%'),
    ('purchased_goods_services_cost', 'Cost: Purchased Goods & Services', 'COST_STRUCTURE', 'EUR million'),
    ('purchased_goods_services_cost_ratio_pct', 'Purchased Goods & Services / Revenue', 'COST_STRUCTURE', '%'),
    ('purchased_goods_services_cost_yoy_pct', 'Purchased Goods & Services Cost YoY', 'COST_STRUCTURE', '%'),
    ('purchased_goods_services_cost_change_eur_m', 'Purchased Goods & Services Cost Change', 'COST_STRUCTURE', 'EUR million'),
    ('purchased_goods_services_cost_vs_revenue_growth_pp', 'Purchased Goods & Services Cost Growth - Revenue Growth', 'COST_STRUCTURE', 'pp'),
    ('purchased_goods_services_cost_ratio_change_pp', 'Purchased Goods & Services Cost Ratio Change', 'COST_STRUCTURE', 'pp'),
    ('staff_costs_cost', 'Cost: Staff Costs', 'COST_STRUCTURE', 'EUR million'),
    ('staff_costs_cost_ratio_pct', 'Staff Costs / Revenue', 'COST_STRUCTURE', '%'),
    ('staff_costs_cost_yoy_pct', 'Staff Costs Cost YoY', 'COST_STRUCTURE', '%'),
    ('staff_costs_cost_change_eur_m', 'Staff Costs Cost Change', 'COST_STRUCTURE', 'EUR million'),
    ('staff_costs_cost_vs_revenue_growth_pp', 'Staff Costs Cost Growth - Revenue Growth', 'COST_STRUCTURE', 'pp'),
    ('staff_costs_cost_ratio_change_pp', 'Staff Costs Cost Ratio Change', 'COST_STRUCTURE', 'pp'),
    ('other_operating_expenses_cost', 'Cost: Other Operating Expenses', 'COST_STRUCTURE', 'EUR million'),
    ('other_operating_expenses_cost_ratio_pct', 'Other Operating Expenses / Revenue', 'COST_STRUCTURE', '%'),
    ('other_operating_expenses_cost_yoy_pct', 'Other Operating Expenses Cost YoY', 'COST_STRUCTURE', '%'),
    ('other_operating_expenses_cost_change_eur_m', 'Other Operating Expenses Cost Change', 'COST_STRUCTURE', 'EUR million'),
    ('other_operating_expenses_cost_vs_revenue_growth_pp', 'Other Operating Expenses Cost Growth - Revenue Growth', 'COST_STRUCTURE', 'pp'),
    ('other_operating_expenses_cost_ratio_change_pp', 'Other Operating Expenses Cost Ratio Change', 'COST_STRUCTURE', 'pp'),
    ('depreciation_amortization_impairment_cost', 'Cost: Depreciation, Amortization & Impairment', 'COST_STRUCTURE', 'EUR million'),
    ('depreciation_amortization_impairment_cost_ratio_pct', 'Depreciation, Amortization & Impairment / Revenue', 'COST_STRUCTURE', '%'),
    ('depreciation_amortization_impairment_cost_yoy_pct', 'Depreciation, Amortization & Impairment Cost YoY', 'COST_STRUCTURE', '%'),
    ('depreciation_amortization_impairment_cost_change_eur_m', 'Depreciation, Amortization & Impairment Cost Change', 'COST_STRUCTURE', 'EUR million'),
    ('depreciation_amortization_impairment_cost_vs_revenue_growth_pp', 'Depreciation, Amortization & Impairment Cost Growth - Revenue Growth', 'COST_STRUCTURE', 'pp'),
    ('depreciation_amortization_impairment_cost_ratio_change_pp', 'Depreciation, Amortization & Impairment Cost Ratio Change', 'COST_STRUCTURE', 'pp'),
    ('selected_cost_ratio_pct', 'Selected 3-Cost Ratio', 'COST_STRUCTURE', '%'),
    ('ebit_bridge_revenue_change', 'EBIT Bridge: Revenue', 'EBIT_BRIDGE', 'EUR million'),
    ('ebit_bridge_inventory_changes_capitalised_work_change', 'EBIT Bridge: Inventory Changes Capitalised Work', 'EBIT_BRIDGE', 'EUR million'),
    ('ebit_bridge_other_operating_income_change', 'EBIT Bridge: Other Operating Income', 'EBIT_BRIDGE', 'EUR million'),
    ('ebit_bridge_purchased_goods_services_change', 'EBIT Bridge: Purchased Goods Services', 'EBIT_BRIDGE', 'EUR million'),
    ('ebit_bridge_staff_costs_change', 'EBIT Bridge: Staff Costs', 'EBIT_BRIDGE', 'EUR million'),
    ('ebit_bridge_depreciation_amortization_impairment_change', 'EBIT Bridge: Depreciation Amortization Impairment', 'EBIT_BRIDGE', 'EUR million'),
    ('ebit_bridge_other_operating_expenses_change', 'EBIT Bridge: Other Operating Expenses', 'EBIT_BRIDGE', 'EUR million'),
    ('ebit_bridge_equity_method_income_change', 'EBIT Bridge: Equity Method Income', 'EBIT_BRIDGE', 'EUR million'),
    ('ebit_bridge_reconciliation_difference', 'EBIT Bridge Change - Reported EBIT Change', 'EBIT_BRIDGE', 'EUR million'),
    ('operating_cf_after_wc', 'Operating Cash Flow After Working Capital', 'CASH_FLOW', 'EUR million'),
    ('free_cash_flow', 'Free Cash Flow', 'CASH_FLOW', 'EUR million'),
    ('net_capex', 'Net CapEx', 'CASH_FLOW', 'EUR million'),
    ('net_cash_for_leases', 'Net Cash for Leases', 'CASH_FLOW', 'EUR million'),
    ('net_interest', 'Net Interest', 'CASH_FLOW', 'EUR million'),
    ('net_ma', 'Net M&A', 'CASH_FLOW', 'EUR million'),
    ('fcf_margin_pct', 'Free Cash Flow Margin', 'CASH_FLOW', '%'),
    ('fcf_to_ebit_pct', 'FCF / EBIT', 'CASH_FLOW', '%'),
    ('fcf_yoy_growth_pct', 'FCF YoY Growth', 'CASH_FLOW', '%'),
    ('fcf_bridge_operating_cf_after_wc_change', 'FCF Bridge: Operating Cf After Wc', 'FCF_BRIDGE', 'EUR million'),
    ('fcf_bridge_net_capex_change', 'FCF Bridge: Net Capex', 'FCF_BRIDGE', 'EUR million'),
    ('fcf_bridge_net_cash_for_leases_change', 'FCF Bridge: Net Cash For Leases', 'FCF_BRIDGE', 'EUR million'),
    ('fcf_bridge_net_interest_change', 'FCF Bridge: Net Interest', 'FCF_BRIDGE', 'EUR million'),
    ('fcf_bridge_net_ma_change', 'FCF Bridge: Net Ma', 'FCF_BRIDGE', 'EUR million'),
    ('fcf_reconciliation_difference', 'FCF Reconciliation Difference', 'CASH_FLOW', 'EUR million'),
    ('fcf_bridge_reconciliation_difference', 'FCF Bridge Change - Reported FCF Change', 'FCF_BRIDGE', 'EUR million'),
    ('current_assets', 'Current Assets', 'WORKING_CAPITAL', 'EUR million'),
    ('current_provisions_and_liabilities', 'Current Provisions And Liabilities', 'WORKING_CAPITAL', 'EUR million'),
    ('cash_and_cash_equivalents', 'Cash And Cash Equivalents', 'WORKING_CAPITAL', 'EUR million'),
    ('trade_receivables', 'Trade Receivables', 'WORKING_CAPITAL', 'EUR million'),
    ('inventories', 'Inventories', 'WORKING_CAPITAL', 'EUR million'),
    ('trade_payables', 'Trade Payables', 'WORKING_CAPITAL', 'EUR million'),
    ('net_working_capital', 'Net Working Capital', 'WORKING_CAPITAL', 'EUR million'),
    ('current_ratio', 'Current Ratio', 'WORKING_CAPITAL', 'x'),
    ('cash_ratio', 'Cash Ratio', 'WORKING_CAPITAL', 'x'),
    ('trade_working_capital', 'Trade Working Capital', 'WORKING_CAPITAL', 'EUR million'),
    ('trade_working_capital_change', 'Trade Working Capital Change', 'WORKING_CAPITAL', 'EUR million'),
    ('working_capital_cash_flow_impact', 'Working Capital Cash Flow Impact', 'WORKING_CAPITAL', 'EUR million'),
    ('working_capital_inverse_difference', 'Cash Flow WC + Change in Trade WC (Diagnostic Only)', 'WORKING_CAPITAL', 'EUR million'),
    ('total_assets', 'Total Assets', 'CAPITAL_RISK', 'EUR million'),
    ('equity', 'Equity', 'CAPITAL_RISK', 'EUR million'),
    ('average_total_assets', 'Average Total Assets', 'CAPITAL_RISK', 'EUR million'),
    ('average_total_equity', 'Average Total Equity', 'CAPITAL_RISK', 'EUR million'),
    ('asset_turnover', 'Asset Turnover', 'CAPITAL_RISK', 'x'),
    ('roa_pct', 'Return on Assets', 'CAPITAL_RISK', '%'),
    ('roe_pct', 'Return on Equity', 'CAPITAL_RISK', '%'),
    ('calculated_equity_ratio_pct', 'Calculated Equity Ratio', 'CAPITAL_RISK', '%'),
    ('reported_equity_ratio_pct', 'Reported Equity Ratio', 'CAPITAL_RISK', '%'),
    ('equity_ratio_difference_pp', 'Equity Ratio Difference', 'CAPITAL_RISK', 'pp'),
    ('net_gearing_pct', 'Net Gearing', 'CAPITAL_RISK', '%'),
    ('net_debt_to_ebitda_x', 'Net Debt / EBITDA', 'CAPITAL_RISK', 'x')
) AS v(kpi_code, kpi_name, kpi_category, unit);

CREATE OR REPLACE VIEW analytics.v_kpi_annual_values AS
SELECT
    w.fiscal_year,
    x.kpi_code,
    x.kpi_value
FROM analytics.v_kpi_annual_inputs w
CROSS JOIN LATERAL (VALUES
        ('revenue', (w.p_revenue)::numeric),
        ('revenue_yoy_growth_pct', (100.0 * (w.p_revenue - w.prev_revenue) / NULLIF(w.prev_revenue,0))::numeric),
        ('ebit', (w.p_ebit)::numeric),
        ('ebitda', (w.p_ebitda)::numeric),
        ('consolidated_net_profit', (w.p_consolidated_net_profit)::numeric),
        ('ebit_margin_pct', (100.0 * w.p_ebit / NULLIF(w.p_revenue,0))::numeric),
        ('reported_ebit_margin_pct', (100.0 * w.p_ebit_margin)::numeric),
        ('ebit_margin_difference_pp', (100.0 * w.p_ebit / NULLIF(w.p_revenue,0) - 100.0 * w.p_ebit_margin)::numeric),
        ('ebitda_margin_pct', (100.0 * w.p_ebitda / NULLIF(w.p_revenue,0))::numeric),
        ('net_profit_margin_pct', (100.0 * w.p_consolidated_net_profit / NULLIF(w.p_revenue,0))::numeric),
        ('ebit_yoy_growth_pct', (100.0 * (w.p_ebit-w.prev_ebit)/NULLIF(w.prev_ebit,0))::numeric),
        ('ebit_margin_yoy_change_pp', (100.0 * (w.p_ebit/NULLIF(w.p_revenue,0)-w.prev_ebit/NULLIF(w.prev_revenue,0)))::numeric),
        ('ebit_margin_ebit_effect_pp', ROUND((50.0 * (w.p_ebit-w.prev_ebit)*(1.0/NULLIF(w.p_revenue,0)+1.0/NULLIF(w.prev_revenue,0)))::numeric, 12)),
        ('ebit_margin_revenue_effect_pp', ROUND((50.0 * (w.p_ebit+w.prev_ebit)*(1.0/NULLIF(w.p_revenue,0)-1.0/NULLIF(w.prev_revenue,0)))::numeric, 12)),
        ('profit_conversion_ratio_pct', (100.0*w.p_consolidated_net_profit/NULLIF(w.p_ebit,0))::numeric),
        ('purchased_goods_services_cost', (-w.p_purchased_goods_services)::numeric),
        ('purchased_goods_services_cost_ratio_pct', (-100.0 * w.p_purchased_goods_services / NULLIF(w.p_revenue,0))::numeric),
        ('purchased_goods_services_cost_yoy_pct', (100.0 * (w.p_purchased_goods_services - w.prev_purchased_goods_services) / NULLIF(w.prev_purchased_goods_services,0))::numeric),
        ('purchased_goods_services_cost_change_eur_m', (-w.p_purchased_goods_services + w.prev_purchased_goods_services)::numeric),
        ('purchased_goods_services_cost_vs_revenue_growth_pp', (100.0 * (w.p_purchased_goods_services-w.prev_purchased_goods_services) / NULLIF(w.prev_purchased_goods_services,0) - 100.0 * (w.p_revenue - w.prev_revenue) / NULLIF(w.prev_revenue,0))::numeric),
        ('purchased_goods_services_cost_ratio_change_pp', (-100.0 * w.p_purchased_goods_services / NULLIF(w.p_revenue,0) + 100.0 * w.prev_purchased_goods_services / NULLIF(w.prev_revenue,0))::numeric),
        ('staff_costs_cost', (-w.p_staff_costs)::numeric),
        ('staff_costs_cost_ratio_pct', (-100.0 * w.p_staff_costs / NULLIF(w.p_revenue,0))::numeric),
        ('staff_costs_cost_yoy_pct', (100.0 * (w.p_staff_costs - w.prev_staff_costs) / NULLIF(w.prev_staff_costs,0))::numeric),
        ('staff_costs_cost_change_eur_m', (-w.p_staff_costs + w.prev_staff_costs)::numeric),
        ('staff_costs_cost_vs_revenue_growth_pp', (100.0 * (w.p_staff_costs-w.prev_staff_costs) / NULLIF(w.prev_staff_costs,0) - 100.0 * (w.p_revenue - w.prev_revenue) / NULLIF(w.prev_revenue,0))::numeric),
        ('staff_costs_cost_ratio_change_pp', (-100.0 * w.p_staff_costs / NULLIF(w.p_revenue,0) + 100.0 * w.prev_staff_costs / NULLIF(w.prev_revenue,0))::numeric),
        ('other_operating_expenses_cost', (-w.p_other_operating_expenses)::numeric),
        ('other_operating_expenses_cost_ratio_pct', (-100.0 * w.p_other_operating_expenses / NULLIF(w.p_revenue,0))::numeric),
        ('other_operating_expenses_cost_yoy_pct', (100.0 * (w.p_other_operating_expenses - w.prev_other_operating_expenses) / NULLIF(w.prev_other_operating_expenses,0))::numeric),
        ('other_operating_expenses_cost_change_eur_m', (-w.p_other_operating_expenses + w.prev_other_operating_expenses)::numeric),
        ('other_operating_expenses_cost_vs_revenue_growth_pp', (100.0 * (w.p_other_operating_expenses-w.prev_other_operating_expenses) / NULLIF(w.prev_other_operating_expenses,0) - 100.0 * (w.p_revenue - w.prev_revenue) / NULLIF(w.prev_revenue,0))::numeric),
        ('other_operating_expenses_cost_ratio_change_pp', (-100.0 * w.p_other_operating_expenses / NULLIF(w.p_revenue,0) + 100.0 * w.prev_other_operating_expenses / NULLIF(w.prev_revenue,0))::numeric),
        ('depreciation_amortization_impairment_cost', (-w.p_depreciation_amortization_impairment)::numeric),
        ('depreciation_amortization_impairment_cost_ratio_pct', (-100.0 * w.p_depreciation_amortization_impairment / NULLIF(w.p_revenue,0))::numeric),
        ('depreciation_amortization_impairment_cost_yoy_pct', (100.0 * (w.p_depreciation_amortization_impairment - w.prev_depreciation_amortization_impairment) / NULLIF(w.prev_depreciation_amortization_impairment,0))::numeric),
        ('depreciation_amortization_impairment_cost_change_eur_m', (-w.p_depreciation_amortization_impairment + w.prev_depreciation_amortization_impairment)::numeric),
        ('depreciation_amortization_impairment_cost_vs_revenue_growth_pp', (100.0 * (w.p_depreciation_amortization_impairment-w.prev_depreciation_amortization_impairment) / NULLIF(w.prev_depreciation_amortization_impairment,0) - 100.0 * (w.p_revenue - w.prev_revenue) / NULLIF(w.prev_revenue,0))::numeric),
        ('depreciation_amortization_impairment_cost_ratio_change_pp', (-100.0 * w.p_depreciation_amortization_impairment / NULLIF(w.p_revenue,0) + 100.0 * w.prev_depreciation_amortization_impairment / NULLIF(w.prev_revenue,0))::numeric),
        ('selected_cost_ratio_pct', (-100.0 * (w.p_purchased_goods_services + w.p_staff_costs + w.p_other_operating_expenses) / NULLIF(w.p_revenue,0))::numeric),
        ('ebit_bridge_revenue_change', (w.p_revenue - w.prev_revenue)::numeric),
        ('ebit_bridge_inventory_changes_capitalised_work_change', (w.p_inventory_changes_capitalised_work - w.prev_inventory_changes_capitalised_work)::numeric),
        ('ebit_bridge_other_operating_income_change', (w.p_other_operating_income - w.prev_other_operating_income)::numeric),
        ('ebit_bridge_purchased_goods_services_change', (w.p_purchased_goods_services - w.prev_purchased_goods_services)::numeric),
        ('ebit_bridge_staff_costs_change', (w.p_staff_costs - w.prev_staff_costs)::numeric),
        ('ebit_bridge_depreciation_amortization_impairment_change', (w.p_depreciation_amortization_impairment - w.prev_depreciation_amortization_impairment)::numeric),
        ('ebit_bridge_other_operating_expenses_change', (w.p_other_operating_expenses - w.prev_other_operating_expenses)::numeric),
        ('ebit_bridge_equity_method_income_change', (w.p_equity_method_income - w.prev_equity_method_income)::numeric),
        ('ebit_bridge_reconciliation_difference', (((w.p_revenue - w.prev_revenue) + (w.p_inventory_changes_capitalised_work - w.prev_inventory_changes_capitalised_work) + (w.p_other_operating_income - w.prev_other_operating_income) + (w.p_purchased_goods_services - w.prev_purchased_goods_services) + (w.p_staff_costs - w.prev_staff_costs) + (w.p_depreciation_amortization_impairment - w.prev_depreciation_amortization_impairment) + (w.p_other_operating_expenses - w.prev_other_operating_expenses) + (w.p_equity_method_income - w.prev_equity_method_income)) - (w.p_ebit - w.prev_ebit))::numeric),
        ('operating_cf_after_wc', (w.c_operating_cf_after_wc)::numeric),
        ('free_cash_flow', (w.c_free_cash_flow)::numeric),
        ('net_capex', (w.c_net_capex)::numeric),
        ('net_cash_for_leases', (w.c_net_cash_for_leases)::numeric),
        ('net_interest', (w.c_net_interest)::numeric),
        ('net_ma', (w.c_net_ma)::numeric),
        ('fcf_margin_pct', (100.0 * w.c_free_cash_flow / NULLIF(w.p_revenue,0))::numeric),
        ('fcf_to_ebit_pct', (100.0 * w.c_free_cash_flow / NULLIF(w.c_ebit,0))::numeric),
        ('fcf_yoy_growth_pct', (100.0 * (w.c_free_cash_flow - w.prev_free_cash_flow) / NULLIF(w.prev_free_cash_flow,0))::numeric),
        ('fcf_bridge_operating_cf_after_wc_change', (w.c_operating_cf_after_wc - w.prev_operating_cf_after_wc)::numeric),
        ('fcf_bridge_net_capex_change', (w.c_net_capex - w.prev_net_capex)::numeric),
        ('fcf_bridge_net_cash_for_leases_change', (w.c_net_cash_for_leases - w.prev_net_cash_for_leases)::numeric),
        ('fcf_bridge_net_interest_change', (w.c_net_interest - w.prev_net_interest)::numeric),
        ('fcf_bridge_net_ma_change', (w.c_net_ma - w.prev_net_ma)::numeric),
        ('fcf_reconciliation_difference', ((w.c_operating_cf_after_wc + w.c_net_capex + w.c_net_cash_for_leases + w.c_net_interest + w.c_net_ma) - w.c_free_cash_flow)::numeric),
        ('fcf_bridge_reconciliation_difference', (((w.c_operating_cf_after_wc - w.prev_operating_cf_after_wc) + (w.c_net_capex - w.prev_net_capex) + (w.c_net_cash_for_leases - w.prev_net_cash_for_leases) + (w.c_net_interest - w.prev_net_interest) + (w.c_net_ma - w.prev_net_ma)) - (w.c_free_cash_flow - w.prev_free_cash_flow))::numeric),
        ('current_assets', (w.b_current_assets)::numeric),
        ('current_provisions_and_liabilities', (w.b_current_provisions_and_liabilities)::numeric),
        ('cash_and_cash_equivalents', (w.b_cash_and_cash_equivalents)::numeric),
        ('trade_receivables', (w.b_trade_receivables)::numeric),
        ('inventories', (w.b_inventories)::numeric),
        ('trade_payables', (w.b_trade_payables)::numeric),
        ('net_working_capital', (w.b_current_assets - w.b_current_provisions_and_liabilities)::numeric),
        ('current_ratio', (w.b_current_assets / NULLIF(w.b_current_provisions_and_liabilities,0))::numeric),
        ('cash_ratio', (w.b_cash_and_cash_equivalents / NULLIF(w.b_current_provisions_and_liabilities,0))::numeric),
        ('trade_working_capital', (w.b_trade_receivables + w.b_inventories - w.b_trade_payables)::numeric),
        ('trade_working_capital_change', ((w.b_trade_receivables + w.b_inventories - w.b_trade_payables) - (w.prev_trade_receivables + w.prev_inventories - w.prev_trade_payables))::numeric),
        ('working_capital_cash_flow_impact', (w.c_changes_in_working_capital)::numeric),
        ('working_capital_inverse_difference', (w.c_changes_in_working_capital + (w.b_trade_receivables + w.b_inventories - w.b_trade_payables) - (w.prev_trade_receivables + w.prev_inventories - w.prev_trade_payables))::numeric),
        ('total_assets', (w.b_total_assets)::numeric),
        ('equity', (w.b_equity)::numeric),
        ('average_total_assets', ((w.b_total_assets + w.prev_total_assets)/2.0)::numeric),
        ('average_total_equity', ((w.b_equity + w.prev_equity)/2.0)::numeric),
        ('asset_turnover', (w.p_revenue / NULLIF((w.b_total_assets+w.prev_total_assets)/2.0,0))::numeric),
        ('roa_pct', (100.0 * w.p_consolidated_net_profit / NULLIF((w.b_total_assets+w.prev_total_assets)/2.0,0))::numeric),
        ('roe_pct', (100.0 * w.p_consolidated_net_profit / NULLIF((w.b_equity+w.prev_equity)/2.0,0))::numeric),
        ('calculated_equity_ratio_pct', (100.0 * w.b_equity / NULLIF(w.b_total_assets,0))::numeric),
        ('reported_equity_ratio_pct', (100.0 * w.b_equity_ratio)::numeric),
        ('equity_ratio_difference_pp', (100.0 * w.b_equity / NULLIF(w.b_total_assets,0) - 100.0 * w.b_equity_ratio)::numeric),
        ('net_gearing_pct', (100.0 * w.b_net_gearing)::numeric),
        ('net_debt_to_ebitda_x', (w.b_net_debt_to_ebitda)::numeric)
) AS x(kpi_code, kpi_value);

CREATE OR REPLACE VIEW analytics.v_kpi_dependencies AS
SELECT * FROM (VALUES
    ('revenue', 'profit_and_loss', 'revenue', 0),
    ('revenue_yoy_growth_pct', 'profit_and_loss', 'revenue', 0),
    ('revenue_yoy_growth_pct', 'profit_and_loss', 'revenue', -1),
    ('ebit', 'profit_and_loss', 'ebit', 0),
    ('ebitda', 'profit_and_loss', 'ebitda', 0),
    ('consolidated_net_profit', 'profit_and_loss', 'consolidated_net_profit', 0),
    ('ebit_margin_pct', 'profit_and_loss', 'ebit', 0),
    ('ebit_margin_pct', 'profit_and_loss', 'revenue', 0),
    ('reported_ebit_margin_pct', 'profit_and_loss', 'ebit_margin', 0),
    ('ebit_margin_difference_pp', 'profit_and_loss', 'ebit', 0),
    ('ebit_margin_difference_pp', 'profit_and_loss', 'ebit_margin', 0),
    ('ebit_margin_difference_pp', 'profit_and_loss', 'revenue', 0),
    ('ebitda_margin_pct', 'profit_and_loss', 'ebitda', 0),
    ('ebitda_margin_pct', 'profit_and_loss', 'revenue', 0),
    ('net_profit_margin_pct', 'profit_and_loss', 'consolidated_net_profit', 0),
    ('net_profit_margin_pct', 'profit_and_loss', 'revenue', 0),
    ('ebit_yoy_growth_pct', 'profit_and_loss', 'ebit', 0),
    ('ebit_yoy_growth_pct', 'profit_and_loss', 'ebit', -1),
    ('ebit_margin_yoy_change_pp', 'profit_and_loss', 'ebit', 0),
    ('ebit_margin_yoy_change_pp', 'profit_and_loss', 'ebit', -1),
    ('ebit_margin_yoy_change_pp', 'profit_and_loss', 'revenue', 0),
    ('ebit_margin_yoy_change_pp', 'profit_and_loss', 'revenue', -1),
    ('ebit_margin_ebit_effect_pp', 'profit_and_loss', 'ebit', 0),
    ('ebit_margin_ebit_effect_pp', 'profit_and_loss', 'ebit', -1),
    ('ebit_margin_ebit_effect_pp', 'profit_and_loss', 'revenue', 0),
    ('ebit_margin_ebit_effect_pp', 'profit_and_loss', 'revenue', -1),
    ('ebit_margin_revenue_effect_pp', 'profit_and_loss', 'ebit', 0),
    ('ebit_margin_revenue_effect_pp', 'profit_and_loss', 'ebit', -1),
    ('ebit_margin_revenue_effect_pp', 'profit_and_loss', 'revenue', 0),
    ('ebit_margin_revenue_effect_pp', 'profit_and_loss', 'revenue', -1),
    ('profit_conversion_ratio_pct', 'profit_and_loss', 'consolidated_net_profit', 0),
    ('profit_conversion_ratio_pct', 'profit_and_loss', 'ebit', 0),
    ('purchased_goods_services_cost', 'profit_and_loss', 'purchased_goods_services', 0),
    ('purchased_goods_services_cost_ratio_pct', 'profit_and_loss', 'purchased_goods_services', 0),
    ('purchased_goods_services_cost_ratio_pct', 'profit_and_loss', 'revenue', 0),
    ('purchased_goods_services_cost_yoy_pct', 'profit_and_loss', 'purchased_goods_services', 0),
    ('purchased_goods_services_cost_yoy_pct', 'profit_and_loss', 'purchased_goods_services', -1),
    ('purchased_goods_services_cost_change_eur_m', 'profit_and_loss', 'purchased_goods_services', 0),
    ('purchased_goods_services_cost_change_eur_m', 'profit_and_loss', 'purchased_goods_services', -1),
    ('purchased_goods_services_cost_vs_revenue_growth_pp', 'profit_and_loss', 'purchased_goods_services', 0),
    ('purchased_goods_services_cost_vs_revenue_growth_pp', 'profit_and_loss', 'revenue', 0),
    ('purchased_goods_services_cost_vs_revenue_growth_pp', 'profit_and_loss', 'purchased_goods_services', -1),
    ('purchased_goods_services_cost_vs_revenue_growth_pp', 'profit_and_loss', 'revenue', -1),
    ('purchased_goods_services_cost_ratio_change_pp', 'profit_and_loss', 'purchased_goods_services', 0),
    ('purchased_goods_services_cost_ratio_change_pp', 'profit_and_loss', 'revenue', 0),
    ('purchased_goods_services_cost_ratio_change_pp', 'profit_and_loss', 'purchased_goods_services', -1),
    ('purchased_goods_services_cost_ratio_change_pp', 'profit_and_loss', 'revenue', -1),
    ('staff_costs_cost', 'profit_and_loss', 'staff_costs', 0),
    ('staff_costs_cost_ratio_pct', 'profit_and_loss', 'revenue', 0),
    ('staff_costs_cost_ratio_pct', 'profit_and_loss', 'staff_costs', 0),
    ('staff_costs_cost_yoy_pct', 'profit_and_loss', 'staff_costs', 0),
    ('staff_costs_cost_yoy_pct', 'profit_and_loss', 'staff_costs', -1),
    ('staff_costs_cost_change_eur_m', 'profit_and_loss', 'staff_costs', 0),
    ('staff_costs_cost_change_eur_m', 'profit_and_loss', 'staff_costs', -1),
    ('staff_costs_cost_vs_revenue_growth_pp', 'profit_and_loss', 'revenue', 0),
    ('staff_costs_cost_vs_revenue_growth_pp', 'profit_and_loss', 'staff_costs', 0),
    ('staff_costs_cost_vs_revenue_growth_pp', 'profit_and_loss', 'revenue', -1),
    ('staff_costs_cost_vs_revenue_growth_pp', 'profit_and_loss', 'staff_costs', -1),
    ('staff_costs_cost_ratio_change_pp', 'profit_and_loss', 'revenue', 0),
    ('staff_costs_cost_ratio_change_pp', 'profit_and_loss', 'staff_costs', 0),
    ('staff_costs_cost_ratio_change_pp', 'profit_and_loss', 'revenue', -1),
    ('staff_costs_cost_ratio_change_pp', 'profit_and_loss', 'staff_costs', -1),
    ('other_operating_expenses_cost', 'profit_and_loss', 'other_operating_expenses', 0),
    ('other_operating_expenses_cost_ratio_pct', 'profit_and_loss', 'other_operating_expenses', 0),
    ('other_operating_expenses_cost_ratio_pct', 'profit_and_loss', 'revenue', 0),
    ('other_operating_expenses_cost_yoy_pct', 'profit_and_loss', 'other_operating_expenses', 0),
    ('other_operating_expenses_cost_yoy_pct', 'profit_and_loss', 'other_operating_expenses', -1),
    ('other_operating_expenses_cost_change_eur_m', 'profit_and_loss', 'other_operating_expenses', 0),
    ('other_operating_expenses_cost_change_eur_m', 'profit_and_loss', 'other_operating_expenses', -1),
    ('other_operating_expenses_cost_vs_revenue_growth_pp', 'profit_and_loss', 'other_operating_expenses', 0),
    ('other_operating_expenses_cost_vs_revenue_growth_pp', 'profit_and_loss', 'revenue', 0),
    ('other_operating_expenses_cost_vs_revenue_growth_pp', 'profit_and_loss', 'other_operating_expenses', -1),
    ('other_operating_expenses_cost_vs_revenue_growth_pp', 'profit_and_loss', 'revenue', -1),
    ('other_operating_expenses_cost_ratio_change_pp', 'profit_and_loss', 'other_operating_expenses', 0),
    ('other_operating_expenses_cost_ratio_change_pp', 'profit_and_loss', 'revenue', 0),
    ('other_operating_expenses_cost_ratio_change_pp', 'profit_and_loss', 'other_operating_expenses', -1),
    ('other_operating_expenses_cost_ratio_change_pp', 'profit_and_loss', 'revenue', -1),
    ('depreciation_amortization_impairment_cost', 'profit_and_loss', 'depreciation_amortization_impairment', 0),
    ('depreciation_amortization_impairment_cost_ratio_pct', 'profit_and_loss', 'depreciation_amortization_impairment', 0),
    ('depreciation_amortization_impairment_cost_ratio_pct', 'profit_and_loss', 'revenue', 0),
    ('depreciation_amortization_impairment_cost_yoy_pct', 'profit_and_loss', 'depreciation_amortization_impairment', 0),
    ('depreciation_amortization_impairment_cost_yoy_pct', 'profit_and_loss', 'depreciation_amortization_impairment', -1),
    ('depreciation_amortization_impairment_cost_change_eur_m', 'profit_and_loss', 'depreciation_amortization_impairment', 0),
    ('depreciation_amortization_impairment_cost_change_eur_m', 'profit_and_loss', 'depreciation_amortization_impairment', -1),
    ('depreciation_amortization_impairment_cost_vs_revenue_growth_pp', 'profit_and_loss', 'depreciation_amortization_impairment', 0),
    ('depreciation_amortization_impairment_cost_vs_revenue_growth_pp', 'profit_and_loss', 'revenue', 0),
    ('depreciation_amortization_impairment_cost_vs_revenue_growth_pp', 'profit_and_loss', 'depreciation_amortization_impairment', -1),
    ('depreciation_amortization_impairment_cost_vs_revenue_growth_pp', 'profit_and_loss', 'revenue', -1),
    ('depreciation_amortization_impairment_cost_ratio_change_pp', 'profit_and_loss', 'depreciation_amortization_impairment', 0),
    ('depreciation_amortization_impairment_cost_ratio_change_pp', 'profit_and_loss', 'revenue', 0),
    ('depreciation_amortization_impairment_cost_ratio_change_pp', 'profit_and_loss', 'depreciation_amortization_impairment', -1),
    ('depreciation_amortization_impairment_cost_ratio_change_pp', 'profit_and_loss', 'revenue', -1),
    ('selected_cost_ratio_pct', 'profit_and_loss', 'other_operating_expenses', 0),
    ('selected_cost_ratio_pct', 'profit_and_loss', 'purchased_goods_services', 0),
    ('selected_cost_ratio_pct', 'profit_and_loss', 'revenue', 0),
    ('selected_cost_ratio_pct', 'profit_and_loss', 'staff_costs', 0),
    ('ebit_bridge_revenue_change', 'profit_and_loss', 'revenue', 0),
    ('ebit_bridge_revenue_change', 'profit_and_loss', 'revenue', -1),
    ('ebit_bridge_inventory_changes_capitalised_work_change', 'profit_and_loss', 'inventory_changes_capitalised_work', 0),
    ('ebit_bridge_inventory_changes_capitalised_work_change', 'profit_and_loss', 'inventory_changes_capitalised_work', -1),
    ('ebit_bridge_other_operating_income_change', 'profit_and_loss', 'other_operating_income', 0),
    ('ebit_bridge_other_operating_income_change', 'profit_and_loss', 'other_operating_income', -1),
    ('ebit_bridge_purchased_goods_services_change', 'profit_and_loss', 'purchased_goods_services', 0),
    ('ebit_bridge_purchased_goods_services_change', 'profit_and_loss', 'purchased_goods_services', -1),
    ('ebit_bridge_staff_costs_change', 'profit_and_loss', 'staff_costs', 0),
    ('ebit_bridge_staff_costs_change', 'profit_and_loss', 'staff_costs', -1),
    ('ebit_bridge_depreciation_amortization_impairment_change', 'profit_and_loss', 'depreciation_amortization_impairment', 0),
    ('ebit_bridge_depreciation_amortization_impairment_change', 'profit_and_loss', 'depreciation_amortization_impairment', -1),
    ('ebit_bridge_other_operating_expenses_change', 'profit_and_loss', 'other_operating_expenses', 0),
    ('ebit_bridge_other_operating_expenses_change', 'profit_and_loss', 'other_operating_expenses', -1),
    ('ebit_bridge_equity_method_income_change', 'profit_and_loss', 'equity_method_income', 0),
    ('ebit_bridge_equity_method_income_change', 'profit_and_loss', 'equity_method_income', -1),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'depreciation_amortization_impairment', 0),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'ebit', 0),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'equity_method_income', 0),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'inventory_changes_capitalised_work', 0),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'other_operating_expenses', 0),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'other_operating_income', 0),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'purchased_goods_services', 0),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'revenue', 0),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'staff_costs', 0),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'depreciation_amortization_impairment', -1),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'ebit', -1),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'equity_method_income', -1),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'inventory_changes_capitalised_work', -1),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'other_operating_expenses', -1),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'other_operating_income', -1),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'purchased_goods_services', -1),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'revenue', -1),
    ('ebit_bridge_reconciliation_difference', 'profit_and_loss', 'staff_costs', -1),
    ('operating_cf_after_wc', 'cash_flow', 'operating_cf_after_wc', 0),
    ('free_cash_flow', 'cash_flow', 'free_cash_flow', 0),
    ('net_capex', 'cash_flow', 'net_capex', 0),
    ('net_cash_for_leases', 'cash_flow', 'net_cash_for_leases', 0),
    ('net_interest', 'cash_flow', 'net_interest', 0),
    ('net_ma', 'cash_flow', 'net_ma', 0),
    ('fcf_margin_pct', 'cash_flow', 'free_cash_flow', 0),
    ('fcf_margin_pct', 'profit_and_loss', 'revenue', 0),
    ('fcf_to_ebit_pct', 'cash_flow', 'ebit', 0),
    ('fcf_to_ebit_pct', 'cash_flow', 'free_cash_flow', 0),
    ('fcf_yoy_growth_pct', 'cash_flow', 'free_cash_flow', 0),
    ('fcf_yoy_growth_pct', 'cash_flow', 'free_cash_flow', -1),
    ('fcf_bridge_operating_cf_after_wc_change', 'cash_flow', 'operating_cf_after_wc', 0),
    ('fcf_bridge_operating_cf_after_wc_change', 'cash_flow', 'operating_cf_after_wc', -1),
    ('fcf_bridge_net_capex_change', 'cash_flow', 'net_capex', 0),
    ('fcf_bridge_net_capex_change', 'cash_flow', 'net_capex', -1),
    ('fcf_bridge_net_cash_for_leases_change', 'cash_flow', 'net_cash_for_leases', 0),
    ('fcf_bridge_net_cash_for_leases_change', 'cash_flow', 'net_cash_for_leases', -1),
    ('fcf_bridge_net_interest_change', 'cash_flow', 'net_interest', 0),
    ('fcf_bridge_net_interest_change', 'cash_flow', 'net_interest', -1),
    ('fcf_bridge_net_ma_change', 'cash_flow', 'net_ma', 0),
    ('fcf_bridge_net_ma_change', 'cash_flow', 'net_ma', -1),
    ('fcf_reconciliation_difference', 'cash_flow', 'free_cash_flow', 0),
    ('fcf_reconciliation_difference', 'cash_flow', 'net_capex', 0),
    ('fcf_reconciliation_difference', 'cash_flow', 'net_cash_for_leases', 0),
    ('fcf_reconciliation_difference', 'cash_flow', 'net_interest', 0),
    ('fcf_reconciliation_difference', 'cash_flow', 'net_ma', 0),
    ('fcf_reconciliation_difference', 'cash_flow', 'operating_cf_after_wc', 0),
    ('fcf_bridge_reconciliation_difference', 'cash_flow', 'free_cash_flow', 0),
    ('fcf_bridge_reconciliation_difference', 'cash_flow', 'net_capex', 0),
    ('fcf_bridge_reconciliation_difference', 'cash_flow', 'net_cash_for_leases', 0),
    ('fcf_bridge_reconciliation_difference', 'cash_flow', 'net_interest', 0),
    ('fcf_bridge_reconciliation_difference', 'cash_flow', 'net_ma', 0),
    ('fcf_bridge_reconciliation_difference', 'cash_flow', 'operating_cf_after_wc', 0),
    ('fcf_bridge_reconciliation_difference', 'cash_flow', 'free_cash_flow', -1),
    ('fcf_bridge_reconciliation_difference', 'cash_flow', 'net_capex', -1),
    ('fcf_bridge_reconciliation_difference', 'cash_flow', 'net_cash_for_leases', -1),
    ('fcf_bridge_reconciliation_difference', 'cash_flow', 'net_interest', -1),
    ('fcf_bridge_reconciliation_difference', 'cash_flow', 'net_ma', -1),
    ('fcf_bridge_reconciliation_difference', 'cash_flow', 'operating_cf_after_wc', -1),
    ('current_assets', 'balance_sheet', 'current_assets', 0),
    ('current_provisions_and_liabilities', 'balance_sheet', 'current_provisions_and_liabilities', 0),
    ('cash_and_cash_equivalents', 'balance_sheet', 'cash_and_cash_equivalents', 0),
    ('trade_receivables', 'balance_sheet', 'trade_receivables', 0),
    ('inventories', 'balance_sheet', 'inventories', 0),
    ('trade_payables', 'balance_sheet', 'trade_payables', 0),
    ('net_working_capital', 'balance_sheet', 'current_assets', 0),
    ('net_working_capital', 'balance_sheet', 'current_provisions_and_liabilities', 0),
    ('current_ratio', 'balance_sheet', 'current_assets', 0),
    ('current_ratio', 'balance_sheet', 'current_provisions_and_liabilities', 0),
    ('cash_ratio', 'balance_sheet', 'cash_and_cash_equivalents', 0),
    ('cash_ratio', 'balance_sheet', 'current_provisions_and_liabilities', 0),
    ('trade_working_capital', 'balance_sheet', 'inventories', 0),
    ('trade_working_capital', 'balance_sheet', 'trade_payables', 0),
    ('trade_working_capital', 'balance_sheet', 'trade_receivables', 0),
    ('trade_working_capital_change', 'balance_sheet', 'inventories', 0),
    ('trade_working_capital_change', 'balance_sheet', 'trade_payables', 0),
    ('trade_working_capital_change', 'balance_sheet', 'trade_receivables', 0),
    ('trade_working_capital_change', 'balance_sheet', 'inventories', -1),
    ('trade_working_capital_change', 'balance_sheet', 'trade_payables', -1),
    ('trade_working_capital_change', 'balance_sheet', 'trade_receivables', -1),
    ('working_capital_cash_flow_impact', 'cash_flow', 'changes_in_working_capital', 0),
    ('working_capital_inverse_difference', 'balance_sheet', 'inventories', 0),
    ('working_capital_inverse_difference', 'balance_sheet', 'trade_payables', 0),
    ('working_capital_inverse_difference', 'balance_sheet', 'trade_receivables', 0),
    ('working_capital_inverse_difference', 'cash_flow', 'changes_in_working_capital', 0),
    ('working_capital_inverse_difference', 'balance_sheet', 'inventories', -1),
    ('working_capital_inverse_difference', 'balance_sheet', 'trade_payables', -1),
    ('working_capital_inverse_difference', 'balance_sheet', 'trade_receivables', -1),
    ('total_assets', 'balance_sheet', 'total_assets', 0),
    ('equity', 'balance_sheet', 'equity', 0),
    ('average_total_assets', 'balance_sheet', 'total_assets', 0),
    ('average_total_assets', 'balance_sheet', 'total_assets', -1),
    ('average_total_equity', 'balance_sheet', 'equity', 0),
    ('average_total_equity', 'balance_sheet', 'equity', -1),
    ('asset_turnover', 'balance_sheet', 'total_assets', 0),
    ('asset_turnover', 'profit_and_loss', 'revenue', 0),
    ('asset_turnover', 'balance_sheet', 'total_assets', -1),
    ('roa_pct', 'balance_sheet', 'total_assets', 0),
    ('roa_pct', 'profit_and_loss', 'consolidated_net_profit', 0),
    ('roa_pct', 'balance_sheet', 'total_assets', -1),
    ('roe_pct', 'balance_sheet', 'equity', 0),
    ('roe_pct', 'profit_and_loss', 'consolidated_net_profit', 0),
    ('roe_pct', 'balance_sheet', 'equity', -1),
    ('calculated_equity_ratio_pct', 'balance_sheet', 'equity', 0),
    ('calculated_equity_ratio_pct', 'balance_sheet', 'total_assets', 0),
    ('reported_equity_ratio_pct', 'balance_sheet', 'equity_ratio', 0),
    ('equity_ratio_difference_pp', 'balance_sheet', 'equity', 0),
    ('equity_ratio_difference_pp', 'balance_sheet', 'equity_ratio', 0),
    ('equity_ratio_difference_pp', 'balance_sheet', 'total_assets', 0),
    ('net_gearing_pct', 'balance_sheet', 'net_gearing', 0),
    ('net_debt_to_ebitda_x', 'balance_sheet', 'net_debt_to_ebitda', 0)
) AS v(kpi_code, statement, metric_code, year_offset);

CREATE OR REPLACE VIEW analytics.v_kpi_lineage AS
SELECT
    v.fiscal_year,
    v.kpi_code,
    COUNT(d.metric_code) AS expected_dependency_count,
    COUNT(s.metric_code) AS found_dependency_count,
    COUNT(*) FILTER (WHERE s.metric_code IS NOT NULL AND s.source_record_count <> 1) AS duplicate_dependency_count,
    COUNT(*) FILTER (WHERE s.metric_code IS NOT NULL AND s.metric_value IS NULL) AS null_dependency_count,
    COUNT(*) FILTER (WHERE q.verification_status = 'PENDING_CAUSE_CONFIRMATION') AS pending_dependency_count,
    COUNT(*) FILTER (WHERE q.verification_status = 'PRELIMINARY') AS preliminary_dependency_count,
    COUNT(*) FILTER (WHERE q.verification_status = 'SINGLE_SOURCE_AVAILABLE') AS single_source_dependency_count,
    COUNT(*) FILTER (WHERE q.metric_code IS NOT NULL AND NULLIF(BTRIM(q.verification_status),'') IS NULL) AS unrecorded_status_dependency_count,
    STRING_AGG(DISTINCT d.statement || ':' || d.metric_code || '@' || (v.fiscal_year + d.year_offset)::text, ', '
               ORDER BY d.statement || ':' || d.metric_code || '@' || (v.fiscal_year + d.year_offset)::text) AS dependency_keys,
    STRING_AGG(DISTINCT q.verification_status, ', ' ORDER BY q.verification_status) AS recorded_verification_statuses,
    STRING_AGG(DISTINCT q.selected_source, '; ' ORDER BY q.selected_source) AS selected_sources
FROM analytics.v_kpi_annual_values v
JOIN analytics.v_kpi_dependencies d ON d.kpi_code = v.kpi_code
LEFT JOIN analytics.v_financial_metric_unique s
    ON s.fiscal_year = v.fiscal_year + d.year_offset
   AND s.statement = d.statement AND s.metric_code = d.metric_code
LEFT JOIN analytics.v_financial_metric_quality q
    ON q.fiscal_year = s.fiscal_year AND q.statement = s.statement AND q.metric_code = s.metric_code
GROUP BY v.fiscal_year, v.kpi_code;

CREATE OR REPLACE VIEW analytics.v_financial_kpi_annual AS
SELECT
    v.fiscal_year, v.kpi_code, c.kpi_name, c.kpi_category, c.unit,
    v.kpi_value,
    CASE
        WHEN l.duplicate_dependency_count > 0 THEN 'DUPLICATE_SOURCE'
        WHEN v.fiscal_year = 2020 AND EXISTS (
            SELECT 1 FROM analytics.v_kpi_dependencies d
            WHERE d.kpi_code = v.kpi_code AND d.year_offset = -1
        ) THEN 'NOT_APPLICABLE_NO_FY2019_BASELINE'
        WHEN l.found_dependency_count < l.expected_dependency_count OR l.null_dependency_count > 0 THEN 'MISSING_INPUT'
        WHEN l.pending_dependency_count > 0 THEN 'PENDING_REVIEW'
        WHEN l.preliminary_dependency_count > 0 THEN 'PRELIMINARY_SOURCE'
        WHEN l.unrecorded_status_dependency_count > 0 THEN 'STATUS_NOT_RECORDED'
        WHEN l.single_source_dependency_count > 0 THEN 'SINGLE_SOURCE'
        ELSE 'STATUS_RECORDED'
    END AS data_quality_flag,
    -- A reconciliation can pass even when a source has unresolved issues.
    l.recorded_verification_statuses, l.selected_sources, l.dependency_keys,
    l.expected_dependency_count, l.found_dependency_count,
    l.duplicate_dependency_count, l.pending_dependency_count,
    l.preliminary_dependency_count, l.unrecorded_status_dependency_count
FROM analytics.v_kpi_annual_values v
JOIN analytics.v_kpi_catalog c ON c.kpi_code = v.kpi_code
JOIN analytics.v_kpi_lineage l
    ON l.fiscal_year = v.fiscal_year
   AND l.kpi_code = v.kpi_code;

-- Five-year CAGR: endpoint ratio (2025 / 2020)^(1/5) - 1.
-- Never sum or average this period-level measure across fiscal years.
CREATE OR REPLACE VIEW analytics.v_financial_kpi_period AS
WITH endpoints AS (
    SELECT
        MAX(metric_value) FILTER (WHERE fiscal_year = 2020) AS start_revenue,
        MAX(metric_value) FILTER (WHERE fiscal_year = 2025) AS end_revenue
    FROM analytics.v_financial_metric_unique
    WHERE statement = 'profit_and_loss' AND metric_code = 'revenue'
      AND source_record_count = 1
), quality AS (
    SELECT
        COUNT(*) FILTER (WHERE fiscal_year IN (2020,2025)) AS endpoint_rows,
        COUNT(*) FILTER (WHERE fiscal_year IN (2020,2025) AND verification_status = 'PENDING_CAUSE_CONFIRMATION') AS pending_count,
        COUNT(*) FILTER (WHERE fiscal_year IN (2020,2025) AND NULLIF(BTRIM(verification_status),'') IS NULL) AS unrecorded_count,
        COUNT(*) FILTER (WHERE fiscal_year IN (2020,2025) AND verification_status = 'SINGLE_SOURCE_AVAILABLE') AS single_source_count
    FROM analytics.v_financial_metric_source
    WHERE statement = 'profit_and_loss' AND metric_code = 'revenue'
)
SELECT
    2020 AS start_year, 2025 AS end_year,
    'revenue_cagr_pct'::text AS kpi_code,
    'Revenue CAGR 2020-2025'::text AS kpi_name,
    '%'::text AS unit,
    CASE WHEN e.start_revenue > 0 AND e.end_revenue > 0 AND q.endpoint_rows = 2
        THEN 100.0 * (POWER(e.end_revenue / e.start_revenue, 1.0 / 5) - 1)
    END AS kpi_value,
    CASE WHEN q.endpoint_rows <> 2 THEN 'MISSING_INPUT'
         WHEN q.pending_count > 0 THEN 'PENDING_REVIEW'
         WHEN q.unrecorded_count > 0 THEN 'STATUS_NOT_RECORDED'
         WHEN q.single_source_count > 0 THEN 'SINGLE_SOURCE'
         ELSE 'STATUS_RECORDED' END AS data_quality_flag
FROM endpoints e CROSS JOIN quality q;


-- Extension validation (transactional). Existing baseline is optional for clean builds.
DO $$
DECLARE n integer;
BEGIN
    IF (SELECT count(*) FROM analytics.v_financial_kpi_annual) <> 540
       OR (SELECT count(DISTINCT kpi_code) FROM analytics.v_financial_kpi_annual) <> 90
       OR EXISTS (SELECT 1 FROM analytics.v_financial_kpi_annual GROUP BY fiscal_year,kpi_code HAVING count(*) <> 1) THEN
        RAISE EXCEPTION 'KPI framework cardinality check failed';
    END IF;
    IF to_regclass('pg_temp.kpi_baseline_before_extension') IS NOT NULL THEN
        SELECT count(*) INTO n FROM (
            (SELECT * FROM pg_temp.kpi_baseline_before_extension
             EXCEPT ALL SELECT * FROM analytics.v_financial_kpi_annual WHERE kpi_code NOT IN ('ebit_yoy_growth_pct', 'ebit_margin_yoy_change_pp', 'ebit_margin_ebit_effect_pp', 'ebit_margin_revenue_effect_pp', 'profit_conversion_ratio_pct'))
            UNION ALL
            (SELECT * FROM analytics.v_financial_kpi_annual WHERE kpi_code NOT IN ('ebit_yoy_growth_pct', 'ebit_margin_yoy_change_pp', 'ebit_margin_ebit_effect_pp', 'ebit_margin_revenue_effect_pp', 'profit_conversion_ratio_pct')
             EXCEPT ALL SELECT * FROM pg_temp.kpi_baseline_before_extension)
        ) differences;
        IF n <> 0 THEN RAISE EXCEPTION 'Regression failed: % differing rows', n; END IF;
        RAISE NOTICE 'Regression passed: 0 differing legacy rows';
    ELSE
        RAISE NOTICE 'No baseline in this session: regression comparison skipped';
    END IF;
    IF (SELECT count(*) FROM analytics.v_financial_kpi_annual WHERE kpi_code IN ('ebit_yoy_growth_pct', 'ebit_margin_yoy_change_pp', 'ebit_margin_ebit_effect_pp', 'ebit_margin_revenue_effect_pp', 'profit_conversion_ratio_pct')) <> 30
       OR EXISTS (SELECT 1 FROM analytics.v_financial_kpi_annual WHERE kpi_code IN ('ebit_yoy_growth_pct', 'ebit_margin_yoy_change_pp', 'ebit_margin_ebit_effect_pp', 'ebit_margin_revenue_effect_pp', 'profit_conversion_ratio_pct') AND (
            (fiscal_year=2020 AND kpi_code <> 'profit_conversion_ratio_pct' AND (kpi_value IS NOT NULL OR data_quality_flag <> 'NOT_APPLICABLE_NO_FY2019_BASELINE'))
            OR ((fiscal_year>2020 OR kpi_code='profit_conversion_ratio_pct') AND (kpi_value IS NULL OR expected_dependency_count <> found_dependency_count OR duplicate_dependency_count <> 0)))) THEN
        RAISE EXCEPTION 'New KPI completeness check failed';
    END IF;
    IF EXISTS (SELECT 1 FROM analytics.v_financial_kpi_annual WHERE kpi_code IN ('ebit_margin_yoy_change_pp','ebit_margin_ebit_effect_pp','ebit_margin_revenue_effect_pp') AND fiscal_year>2020 GROUP BY fiscal_year HAVING abs(sum(CASE WHEN kpi_code='ebit_margin_yoy_change_pp' THEN -kpi_value ELSE kpi_value END)) > 0.000001) THEN
        RAISE EXCEPTION 'Margin decomposition reconciliation failed';
    END IF;
    -- Connector precision guard for the two symmetric decomposition outputs.
    IF EXISTS (
        SELECT 1 FROM analytics.v_financial_kpi_annual
        WHERE kpi_code IN ('ebit_margin_ebit_effect_pp', 'ebit_margin_revenue_effect_pp')
          AND kpi_value IS NOT NULL
          AND (scale(kpi_value) > 12 OR abs(kpi_value) >= 10000000000000000::numeric)
    ) THEN
        RAISE EXCEPTION 'Margin decomposition connector precision check failed';
    END IF;
    RAISE NOTICE 'Connector precision checks passed';
    RAISE NOTICE 'New KPI checks passed';
END $$;

COMMIT;

-- ------------------------------- VALIDATION --------------------------------
-- Checks return diagnostic findings; no source rows are updated or suppressed.

-- V1: Source key duplicates (expected zero rows).
SELECT statement, fiscal_year, metric_code, COUNT(*) AS rows_per_key
FROM analytics.v_financial_metric_source
GROUP BY statement, fiscal_year, metric_code
HAVING COUNT(*) <> 1
ORDER BY statement, fiscal_year, metric_code;

-- V2: Annual KPI output counts and missing results by category.
SELECT fiscal_year, kpi_category, COUNT(*) AS kpi_rows,
       COUNT(*) FILTER (WHERE kpi_value IS NULL) AS null_kpi_values,
       COUNT(*) FILTER (WHERE data_quality_flag = 'PENDING_REVIEW') AS pending_review_kpis
FROM analytics.v_financial_kpi_annual
GROUP BY fiscal_year, kpi_category
ORDER BY fiscal_year, kpi_category;

-- V3: Source exception preservation (expected seven FY2024 rows).
SELECT statement, fiscal_year, metric_code, metric_value,
       verification_status, selected_source
FROM analytics.v_financial_metric_quality
WHERE fiscal_year = 2024 AND verification_status = 'PENDING_CAUSE_CONFIRMATION'
ORDER BY statement, metric_code;

-- V4: Source quality propagation for KPI inputs (including FY2024 in FY2025 YoY).
SELECT fiscal_year, kpi_code, data_quality_flag,
       pending_dependency_count, recorded_verification_statuses, dependency_keys
FROM analytics.v_financial_kpi_annual
WHERE pending_dependency_count > 0
ORDER BY fiscal_year, kpi_code;

-- V5: Financial reconciliation checks. Zero difference is arithmetic validation
-- only; it does not resolve outstanding source verification statuses.
SELECT fiscal_year, kpi_code, ROUND(kpi_value,4) AS difference_eur_m_or_pp,
       CASE WHEN kpi_value IS NULL THEN 'NOT_TESTABLE'
            WHEN ABS(kpi_value) <= CASE
                WHEN kpi_code = 'equity_ratio_difference_pp' THEN 0.05
                WHEN kpi_code = 'ebit_margin_difference_pp' THEN 0.05
                ELSE 0.01 END THEN 'WITHIN_TOLERANCE'
            ELSE 'REVIEW_DIFFERENCE' END AS reconciliation_status,
       data_quality_flag
FROM analytics.v_financial_kpi_annual
WHERE kpi_code IN (
    'ebit_margin_difference_pp', 'equity_ratio_difference_pp',
    'ebit_bridge_reconciliation_difference', 'fcf_reconciliation_difference',
    'fcf_bridge_reconciliation_difference'
)
ORDER BY kpi_code, fiscal_year;

-- V6: No annual pre-2020 baseline: previous-year KPIs should be NULL in FY2020.
SELECT fiscal_year, kpi_code, kpi_value, data_quality_flag
FROM analytics.v_financial_kpi_annual
WHERE fiscal_year = 2020 AND (
    kpi_code LIKE '%_yoy_%' OR kpi_code LIKE 'ebit_bridge_%'
    OR kpi_code LIKE 'fcf_bridge_%'
    OR kpi_code IN ('average_total_assets','average_total_equity',
                   'asset_turnover','roa_pct','roe_pct',
                   'trade_working_capital_change', 'working_capital_inverse_difference')
)
ORDER BY kpi_code;

-- V7: Source-level missing values or units.
SELECT statement, fiscal_year, metric_code, metric_value, unit
FROM analytics.v_financial_metric_source
WHERE metric_value IS NULL OR NULLIF(BTRIM(unit),'') IS NULL
ORDER BY statement, fiscal_year, metric_code;

-- V8: Portfolio reporting sample and period CAGR.
SELECT fiscal_year, kpi_code, ROUND(kpi_value, 2) AS kpi_value,
       unit, data_quality_flag
FROM analytics.v_financial_kpi_annual
WHERE kpi_code IN ('revenue','ebit','ebit_margin_pct','selected_cost_ratio_pct',
                   'free_cash_flow','current_ratio','roa_pct','net_gearing_pct')
ORDER BY fiscal_year, kpi_code;

SELECT * FROM analytics.v_financial_kpi_period;

-- V9: New profitability metrics.
SELECT fiscal_year,kpi_code,round(kpi_value,4) AS kpi_value,unit,data_quality_flag,expected_dependency_count,found_dependency_count
FROM analytics.v_financial_kpi_annual WHERE kpi_code IN ('ebit_yoy_growth_pct', 'ebit_margin_yoy_change_pp', 'ebit_margin_ebit_effect_pp', 'ebit_margin_revenue_effect_pp', 'profit_conversion_ratio_pct') ORDER BY fiscal_year,kpi_code;

-- V10: Margin decomposition diagnostic.
SELECT fiscal_year,round(sum(CASE WHEN kpi_code='ebit_margin_yoy_change_pp' THEN -kpi_value ELSE kpi_value END),8) AS difference_pp
FROM analytics.v_financial_kpi_annual WHERE kpi_code IN ('ebit_margin_yoy_change_pp','ebit_margin_ebit_effect_pp','ebit_margin_revenue_effect_pp') GROUP BY fiscal_year ORDER BY fiscal_year;

-- V11: EBITDA margin reconciliation diagnostic (not a source correction).
SELECT fiscal_year, round(sum(CASE WHEN kpi_code='ebitda_margin_pct' THEN -kpi_value ELSE kpi_value END),8) AS difference_pp
FROM analytics.v_financial_kpi_annual WHERE kpi_code IN ('ebit_margin_pct','ebitda_margin_pct','depreciation_amortization_impairment_cost_ratio_pct') GROUP BY fiscal_year ORDER BY fiscal_year;

-- V12: Output cardinality.
SELECT count(*) AS total_rows,count(DISTINCT kpi_code) AS total_kpis,count(DISTINCT fiscal_year) AS total_years,count(*)-count(DISTINCT (fiscal_year,kpi_code)) AS duplicate_rows FROM analytics.v_financial_kpi_annual;
