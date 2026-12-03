# DHL Group — Working Capital & Liquidity Analysis (2020–2025)

## 1. Business Questions

- How did DHL Group's short-term liquidity position evolve between 2020 and 2025?
- Did working capital management improve or deteriorate?
- How do changes in trade working capital relate to the working capital cash flow impact?

## 2. Liquidity and Working Capital Results

All monetary values are expressed in EUR million unless otherwise stated.

| Year | Net Working Capital | Current Ratio | Cash Ratio | Trade Working Capital |
|---|---:|---:|---:|---:|
| 2020 | 872.00 | 1.05 | 0.26 | 2,115.00 |
| 2021 | 1,827.00 | 1.09 | 0.17 | 2,720.00 |
| 2022 | 68.00 | 1.00 | 0.17 | 3,247.00 |
| 2023 | -1,109.00 | 0.95 | 0.18 | 3,119.00 |
| 2024 | -1,024.16 | 0.95 | 0.17 | 3,708.75 |
| 2025 | -463.73 | 0.98 | 0.16 | 4,425.39 |

### Financial Ratio Definitions

**Net Working Capital**

Current Assets − Current Provisions and Liabilities

**Current Ratio**

Current Assets / Current Provisions and Liabilities

**Cash Ratio**

Cash and Cash Equivalents / Current Provisions and Liabilities

**Trade Working Capital**

Trade Receivables + Inventories − Trade Payables

The selected current liability denominator includes current provisions and liabilities. Trade working capital represents a simplified measure and does not include all operating working capital components.

## 3. Key Financial Findings

### Finding 1 — Liquidity Weakened After 2021

Net working capital declined from EUR 1,827 million in 2021 to EUR -1,109 million in 2023.

The current ratio decreased from 1.09 to 0.95 over the same period.

Under the selected definition, current provisions and liabilities exceeded current assets from 2023 onward.

### Finding 2 — Short-Term Liquidity Partially Recovered in 2025

Net working capital improved from EUR -1,024.16 million in 2024 to EUR -463.73 million in 2025.

The current ratio increased from approximately 0.95 to 0.98.

Although the liquidity position improved, the current ratio remained below 1.00.

A current ratio below 1.00 does not independently establish an inability to meet short-term obligations.

### Finding 3 — Cash Coverage Declined

The cash ratio decreased from approximately 0.17 in 2024 to 0.16 in 2025.

Cash and cash equivalents declined from EUR 3,618.89 million to EUR 3,375.67 million.

Consequently, the improvement in net working capital did not translate into stronger immediate cash coverage of current obligations.

### Finding 4 — Trade Working Capital Continued to Increase

Trade working capital increased from EUR 3,708.75 million in 2024 to EUR 4,425.39 million in 2025.

This represents an increase of approximately EUR 716.63 million.

The movement indicates that a larger net amount was tied up in trade receivables and inventories after accounting for trade payables, based on the simplified definition.

## 4. Working Capital and Cash Flow Comparison

### Annual Comparison

| Year | Trade WC | Change in Trade WC | WC Cash Flow Impact | Difference from Simple Inverse |
|---|---:|---:|---:|---:|
| 2020 | 2,115.00 | N/A | -404.00 | N/A |
| 2021 | 2,720.00 | +605.00 | -430.00 | +175.00 |
| 2022 | 3,247.00 | +527.00 | +215.00 | +742.00 |
| 2023 | 3,119.00 | -128.00 | +536.00 | +408.00 |
| 2024 | 3,708.75 | +589.75 | -204.69 | +385.07 |
| 2025 | 4,425.39 | +716.63 | -367.80 | +348.84 |

### Comparison Methodology

The simplified comparison uses:

**Difference = Working Capital Cash Flow Impact + Change in Trade Working Capital**

The calculation tests how closely the reported working capital cash flow movement corresponds to the inverse change in simplified trade working capital.

It is a diagnostic comparison, not a complete accounting reconciliation.

### Finding 5 — Balance Sheet and Cash Flow Working Capital Measures Differ

In 2025, trade working capital increased by EUR 716.63 million while working capital contributed EUR -367.80 million to cash flow.

The difference from the simplified inverse relationship was EUR 348.84 million.

A similar difference was observed in other years, including 2022, when trade working capital increased but the reported cash flow impact was positive.

These differences demonstrate that the selected balance sheet and cash flow measures cannot be treated as interchangeable.

## 5. Data Quality and Limitations

### Data Coverage

All selected balance sheet metrics have observations for FY2020–FY2025.

The analysis uses standardized data stored in PostgreSQL, with source provenance and verification statuses retained.

### Financial Definition Limitations

- Current liabilities are represented by the standardized metric `current_provisions_and_liabilities`.
- Trade working capital includes only trade receivables, inventories and trade payables.
- The balance sheet measure and the cash flow metric `changes_in_working_capital` may differ in scope.
- The unexplained differences from the simplified inverse comparison must not automatically be treated as accounting errors.
- The calculation does not identify the specific sources of those differences.

### Outstanding Audit Issues

The broader financial dataset contains unresolved FY2024 source reconciliation observations and cross-statement definition reviews.

The working capital calculations do not change or resolve those statuses.

Some selected FY2024 balance sheet observations are classified as `ROUNDING_COMPATIBLE`, while FY2025 observations are classified as `SINGLE_SOURCE_AVAILABLE`.

These classifications must not be interpreted as equivalent levels of independent verification.

## 6. Business Implications

DHL Group's short-term liquidity position weakened after 2021 but improved partially in 2025.

At the same time, trade working capital continued to increase, suggesting greater capital tied up in the selected operating balance sheet accounts.

The simultaneous improvement in net working capital and decline in the cash ratio illustrates why liquidity must be assessed using multiple indicators.

The differences between balance sheet working capital movements and cash flow impacts also highlight the importance of respecting financial statement definitions when performing cross-statement analysis.

A more complete assessment would require detailed working capital disclosures, cash management information, financing arrangements and relevant management commentary.

## 7. SQL Reference

`sql_database_management_and_analysis/12_analyze_working_capital_and_liquidity.sql`

## 8. Next Analysis

**Capital Efficiency and Financial Risk Analysis (2020–2025)**

Evaluate asset turnover, return on assets, return on equity, capital structure and leverage indicators.